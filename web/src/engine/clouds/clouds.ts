import * as THREE from 'three';
import { U } from '../env.ts';
import { SPAN } from '../camera.ts';
import sharedSrc from './vendor/volume.glsl?raw';
import bakeSrc from './vendor/bake.glsl?raw';
import traceSrc from './vendor/trace.glsl?raw';
import { clouds as KINDS } from './vendor/library.mjs';
import { buildForm, grid } from './vendor/forms.mjs';

/**
 * Volumetric clouds (docs/VOLUMETRIC_CLOUDS_PLAN.md), built on Cloud Lab's renderer (./vendor). One deck of Cloud Lab's
 * stratocumulus lies over the whole city, thinned to the cloud cover observed, and drifting. Three things are made from it:
 *
 * - **The cloud map**, always while this is on: a 2D texture over the city holding, for each point at sea level, how much
 *   sunlight comes through the deck, and how much of the sky above is cloud. `cloudShadow()` and `cloudCover()` in env.ts
 *   read it, so the ground, buildings, trees, water and people are shaded by the clouds the deck holds, and the flat cloud
 *   planes seen from far out (weather.ts) are drawn from the same deck. A band of it is redrawn each frame.
 * - **Stills**: with `still` above 0 the next frame marches the deck at every pixel, `still` times with fresh jitter, and
 *   adds it to the picture. For posters and social images (tools/dev/stills.mjs), where a second a frame does not matter.
 * - **Live volumes**, an experiment (`live`): the march at a fraction of the pixels every frame. Phase 0 measured it at
 *   10 to 15 times the budget near the deck, so it is off unless asked for.
 *
 * Everything is raw WebGL 2 on Three's context, as Cloud Lab's own code is: its bakes write four 3D-texture layers a draw,
 * which Three's render targets do not offer. Three's state cache is reset after each use.
 */

const HEADER = '#version 300 es\n';
const VERT = HEADER + 'void main(){ gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.); }';
const SHAPE: [number, number, number] = [160, 112, 160], LIGHT: [number, number, number] = [96, 72, 96];
/** texture units the passes use; rebound before every pass, since Three uses the same units between them */
const UNIT = { cells: 0, form: 1, field: 2, lighting: 3, depth: 4, cloud: 5 };

/**
 * Cloud Lab's camera pass with its main() cut off and three marked changes: the march stops at the scene; it marches only the
 * slab of heights the deck can occupy; and the deck is thinned (`thin`) to the observed cover. Its fade of the deck into its
 * own horizon at distance is taken out (seen from above it is a dark lower-hemisphere colour); the city's fog belongs there.
 */
function traceBody() {
  const cut = traceSrc.lastIndexOf('void main(){'), anchor = 'vec2 bounds=intersect(eye,rd);', fade = 'if(blanket())fog=1.-(1.-fog)*(1.-smoothstep(7.,38.,travel));', k = 'float k=mask(d);', skip = 'if(d< -skirt-.016){';
  if (cut < 0 || !traceSrc.includes(anchor) || !traceSrc.includes(fade) || !traceSrc.includes(k) || !traceSrc.includes(skip)) throw new Error('trace.glsl has changed upstream: look again at clouds.ts');
  return '\nfloat sceneT=1e9; uniform vec2 slab; uniform float thin;\n' + traceSrc.slice(0, cut)
    .replace(fade, '/* living cities: no fade into Cloud Lab\'s horizon */')
    .replaceAll(k, 'float k=mask(d-thin); /* living cities: thinned to the observed cover */')
    .replace(skip, 'if(d-thin< -skirt-.016){ /* living cities: thinned (or thickened) */')
    .replace(anchor, anchor + ' /* living cities: stop at the scene; march only the slab the deck can occupy */ bounds.y=min(bounds.y,sceneT);'
      + ' if(slab.y>slab.x){ if(abs(rd.y)<1e-5){ if(eye.y<slab.x||eye.y>slab.y)bounds.y=0.; } else { float ta=(slab.x-eye.y)/rd.y, tb=(slab.y-eye.y)/rd.y; bounds.x=max(bounds.x,min(ta,tb)); bounds.y=min(bounds.y,max(ta,tb)); } }');
}

/** The march for our camera: rays from the city's camera, stopped at its depth, jittered by `seq` between still samples. */
const marchSource = () => HEADER + sharedSrc + traceBody() + /* glsl */ `
uniform highp sampler2D sceneDepth;
uniform mat4 rayMat;    // clip to world direction (metres), as the sky quad uses
uniform vec3 eyeM, camFwd;
uniform vec2 clip;      // near and far of the city's camera, metres
uniform float seq;
void main(){
  vec2 uv=gl_FragCoord.xy/resolution;
  vec4 a=rayMat*vec4(uv*2.-1.,1.,1.); vec3 rd=normalize(a.xyz/a.w-eyeM);
  float z=texture(sceneDepth,uv).r;
  sceneT=z>=.99999?1e9:clip.x*clip.y/(clip.y-z*(clip.y-clip.x))/max(dot(rd,camFwd),1e-3)*.001;
  float jitter=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+seq);
  float mu=clamp(dot(rd,sun),-1.,1.);
  vec3 air; skyLight(rd,mu,air);
  float T=1.;
  vec3 rad=integrate(rd,mu,jitter,vec3(0.),air,T);
  frag=vec4(rad,T);
}`;

/**
 * The cloud map. R: sunlight through the deck to a point at sea level, as Cloud Lab's light cache measures visibility
 * (1/(1+.24τ)); G: how much of the sky straight above is cloud. Both from the same advected, eroded and thinned density the
 * march sees, without its erosion noise.
 */
const mapSource = () => HEADER + sharedSrc + traceBody() + /* glsl */ `
uniform vec4 box;       // world x0, z0, width, depth (metres)
uniform vec3 anchor;    // the deck's frame in world metres
uniform vec2 mapRes;
// the coarse field only: at a few hundred metres a texel, the fine erosion is lost in the filtering and would cost twice as much again
float rho(vec3 p){ return mask(textureLod(field,coord(advect(p)),0.).r-.5-thin); }
void main(){
  vec2 xz=box.xy+gl_FragCoord.xy/mapRes*box.zw;
  vec3 g=vec3(xz.x-anchor.x,-anchor.y,xz.y-anchor.z)*.001;
  vec3 s=normalize(vec3(sun.x,max(sun.y,.05),sun.z));
  float ta=(slab.x-g.y)/s.y, tb=(slab.y-g.y)/s.y, ds=(tb-ta)/12., tau=0.;
  for(int i=0;i<12;i++)tau+=rho(g+s*(ta+(float(i)+.5)*ds));
  float dv=(slab.y-slab.x)/8., tv=0.;
  for(int i=0;i<8;i++)tv+=rho(vec3(g.x,slab.x+(float(i)+.5)*dv,g.z));
  frag=vec4(1./(1.+.24*tau*ds*extinction),1.-exp(-.35*tv*dv*extinction),0.,1.);
}`;

/** Bilateral upsample of the marched clouds into the full-resolution HDR picture: radiance added, the scene dimmed by T. */
const COMPOSITE = HEADER + /* glsl */ `precision highp float;
uniform highp sampler2D sceneDepth; uniform sampler2D cloud; uniform vec2 full, low, clip; out vec4 frag;
float lin(float z){ return z>=.99999?1e9:clip.x*clip.y/(clip.y-z*(clip.y-clip.x)); }
void main(){
  vec2 uv=gl_FragCoord.xy/full; float z0=lin(texture(sceneDepth,uv).r);
  vec2 p=uv*low-.5, f=fract(p); ivec2 b=ivec2(floor(p)), hi=ivec2(low)-1;
  vec4 sum=vec4(0.); float ws=0.; vec4 best=vec4(0.,0.,0.,1.); float bd=1e30;
  for(int j=0;j<2;j++)for(int i=0;i<2;i++){
    ivec2 c=clamp(b+ivec2(i,j),ivec2(0),hi); vec4 v=texelFetch(cloud,c,0);
    float zt=lin(texture(sceneDepth,(vec2(c)+.5)/low).r), dz=abs(zt-z0)/max(z0,1.);
    float w=(i==0?1.-f.x:f.x)*(j==0?1.-f.y:f.y)*exp(-dz*40.);
    sum+=v*w; ws+=w; if(dz<bd){ bd=dz; best=v; }
  }
  frag=ws>1e-4?sum/ws:best;
}`;

/**
 * How far to thin the deck for an observed cover (0..1): a bias subtracted from Cloud Lab's density field before its mask.
 * Fitted on the cloud map (web/clouds-bench.html) by sweeping the bias and reading back the share of the map under cloud
 * (cover above a half), so that it equals the cover: a quarter of the sky observed cloudy puts a quarter of the city under it.
 */
export function thinFor(cover: number) {
  const c = Math.min(1, Math.max(0, cover)), K = THIN_TABLE; let i = 0; while (i < K.length - 2 && K[i + 1][0] < c) i++;
  const [c0, b0] = K[i], [c1, b1] = K[i + 1], t = Math.min(1, Math.max(0, (c - c0) / (c1 - c0))); return b0 + (b1 - b0) * t;
}
/** [cover, bias] */
export const THIN_TABLE: [number, number][] = [[0, 0.6], [0.03, 0.4], [0.09, 0.3], [0.19, 0.2], [0.25, 0.15], [0.32, 0.1], [0.49, 0], [0.66, -0.1], [0.79, -0.2], [0.89, -0.3], [0.94, -0.4], [1, -0.6]];

type Uniforms = Record<string, number | number[] | Float32Array | Int32Array>;
export interface CloudStats { marchW: number; marchH: number; fieldMs: number; lightMs: number }

export class VolumeClouds {
  /** cloud base above sea level, metres */
  base = 1200;
  /** the heights (km, in the deck's frame) between which the deck can hold cloud; Cloud Lab's lobes reach from 0 to 1.7 km */
  slab: [number, number] = [-0.35, 2.4];
  /** the cloud map: on, its texels a side, and the bands it is redrawn in, one a frame */
  shadows = true; readonly mapSize = 512; bands = 16;
  /** the live march, an experiment: 1 marches every pixel, 2 every fourth, 4 every sixteenth; Cloud Lab's quality */
  live = false; div = 2; quality: 0 | 1 | 2 = 1;
  /** samples for the next frame's still (0: none), and their quality; the march then covers every pixel */
  still = 0; stillQuality: 0 | 1 | 2 = 1;
  /** observed cloud cover the deck is thinned to; null follows the sky (U.uCloud) */
  cover: number | null = null;
  readonly map: THREE.WebGLRenderTarget;
  /** the map's footprint in the world: the city and 20 km about it, inside the deck's 140 km */
  readonly box: THREE.Vector4;
  stats: CloudStats = { marchW: 0, marchH: 0, fieldMs: 0, lightMs: 0 };

  private gl: WebGL2RenderingContext;
  private made: (() => void)[] = [];
  private tex!: Record<'cells' | 'form' | 'field' | 'lighting', WebGLTexture>;
  private layers!: WebGLFramebuffer; private lowFb!: WebGLFramebuffer; private outFb!: WebGLFramebuffer; private lowTex!: WebGLTexture; private lowSize = '';
  private prepare!: (u: Uniforms) => void; private illuminate!: (u: Uniforms) => void; private march!: (u: Uniforms) => void; private composite!: (u: Uniforms) => void; private mapper!: (u: Uniforms) => void;
  private common!: Uniforms; private kind = KINDS.stratocumulus; private lightKey = ''; private band = 0;
  private m = new THREE.Matrix4(); private v = new THREE.Vector3();

  static async create(r: THREE.WebGLRenderer, url = 'clouds/cells.dat') {
    const res = await fetch(url); if (!res.ok) throw new Error('clouds: ' + url + ' ' + res.status);
    return new VolumeClouds(r, new Uint8Array(await res.arrayBuffer()));
  }

  private constructor(private r: THREE.WebGLRenderer, cells: Uint8Array) {
    const gl = (this.gl = r.getContext() as WebGL2RenderingContext);
    if (!gl.getExtension('EXT_color_buffer_float')) throw new Error('clouds: no float render targets');
    const side = Math.min(SPAN.size + 40000, 136000); this.box = new THREE.Vector4(SPAN.x - side / 2, SPAN.z - side / 2, side, side);
    this.map = new THREE.WebGLRenderTarget(this.mapSize, this.mapSize, { type: THREE.UnsignedByteType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
    try {
      r.initRenderTarget(this.map);
      this.prepare = this.program(HEADER + '#define BUILD_FIELD\n' + sharedSrc + bakeSrc, 'structure');
      this.illuminate = this.program(HEADER + sharedSrc + bakeSrc, 'sunlight');
      this.march = this.program(marchSource(), 'march');
      this.mapper = this.program(mapSource(), 'map');
      this.composite = this.program(COMPOSITE, 'composite');
      const V = gl.TEXTURE_3D;
      const texture = (unit: number, mips: boolean, repeat = false) => {
        const t = gl.createTexture()!; this.made.push(() => gl.deleteTexture(t)); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(V, t);
        gl.texParameteri(V, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(V, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        const wrap = repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE; for (const d of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T, gl.TEXTURE_WRAP_R]) gl.texParameteri(V, d, wrap);
        return t;
      };
      const volume = (unit: number, size: number[], format: number) => { const t = texture(unit, true); gl.texStorage3D(V, 1 + Math.floor(Math.log2(Math.max(...size))), format, size[0], size[1], size[2]); return t; };
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      const cellsT = texture(UNIT.cells, false, true); gl.texImage3D(V, 0, gl.RGBA8, 96, 96, 96, 0, gl.RGBA, gl.UNSIGNED_BYTE, cells);
      const formT = texture(UNIT.form, false); gl.texStorage3D(V, 1, gl.R8, grid[0], grid[1], grid[2]);
      const fieldT = volume(UNIT.field, SHAPE, gl.RG8), lightT = volume(UNIT.lighting, LIGHT, gl.RGBA8);
      // the deck tiles: Cloud Lab mirrors stratocumulus and sea across their wide box
      for (const [u, t] of [[UNIT.field, fieldT], [UNIT.lighting, lightT]] as const) { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(V, t); gl.texParameteri(V, gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT); gl.texParameteri(V, gl.TEXTURE_WRAP_R, gl.MIRRORED_REPEAT); }
      this.tex = { cells: cellsT, form: formT, field: fieldT, lighting: lightT };
      this.layers = this.fb(); this.lowFb = this.fb(); this.outFb = this.fb(); this.lowTex = gl.createTexture()!; this.made.push(() => gl.deleteTexture(this.lowTex));
      // the form: Cloud Lab's stratocumulus recipe and seed, unchanged
      const form = buildForm('stratocumulus', 18); gl.activeTexture(gl.TEXTURE0 + UNIT.form); gl.bindTexture(V, formT);
      gl.texSubImage3D(V, 0, 0, 0, 0, grid[0], grid[1], grid[2], gl.RED, gl.UNSIGNED_BYTE, form.data);
      const k = this.kind;
      this.common = { span: k.span, kind: k.kind, origin: [0, k.center, 0], offset: form.offset, sun: [0, 1, 0], extinction: k.extinction, erosion: 1.38, cells: UNIT.cells, form: UNIT.form, field: UNIT.field, lighting: UNIT.lighting,
        flow: [0.36, 0.55, 0.32], seconds: 0, slab: this.slab, thin: 0 };
      const t0 = performance.now(); this.bake(SHAPE, fieldT, UNIT.field, this.prepare); gl.finish(); this.stats.fieldMs = performance.now() - t0;
    } catch (e) { this.dispose(); throw e; } finally { r.resetState(); }
    U.uCloudMap.value = this.map.texture; U.uCloudMapBox.value.copy(this.box);
  }

  private fb() { const f = this.gl.createFramebuffer()!; this.made.push(() => this.gl.deleteFramebuffer(f)); return f; }
  private program(fragment: string, name: string) {
    const gl = this.gl, prog = gl.createProgram()!; this.made.push(() => gl.deleteProgram(prog));
    for (const [type, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, fragment]] as const) {
      const sh = gl.createShader(type)!; gl.shaderSource(sh, src); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(`clouds ${name}: ${gl.getShaderInfoLog(sh)}`); gl.attachShader(prog, sh); gl.deleteShader(sh);
    }
    gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(`clouds ${name}: ${gl.getProgramInfoLog(prog)}`);
    const list: [string, WebGLUniformLocation, number][] = [];
    for (let i = 0; i < gl.getProgramParameter(prog, gl.ACTIVE_UNIFORMS); i++) { const u = gl.getActiveUniform(prog, i)!; list.push([u.name, gl.getUniformLocation(prog, u.name)!, u.type]); }
    return (values: Uniforms) => {
      gl.useProgram(prog);
      for (const [key, loc, type] of list) {
        const v = values[key] as any; if (v === undefined) throw new Error(`clouds ${name}: no value for ${key}`);
        if (type === gl.FLOAT) gl.uniform1f(loc, v); else if (type === gl.FLOAT_VEC2) gl.uniform2fv(loc, v); else if (type === gl.FLOAT_VEC3) gl.uniform3fv(loc, v);
        else if (type === gl.FLOAT_VEC4) gl.uniform4fv(loc, v); else if (type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(loc, false, v); else gl.uniform1i(loc, v);
      }
    };
  }
  private reset() { const gl = this.gl; gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.DITHER); gl.colorMask(true, true, true, true); }
  private bindAll() { const gl = this.gl; for (const k of ['cells', 'form', 'field', 'lighting'] as const) { gl.activeTexture(gl.TEXTURE0 + UNIT[k]); gl.bindTexture(gl.TEXTURE_3D, this.tex[k]); } }
  /** Cloud Lab's bakeVolume: four Z layers a draw, then mips. */
  private bake(size: number[], tex: WebGLTexture, unit: number, use: (u: Uniforms) => void) {
    const gl = this.gl, F = gl.FRAMEBUFFER, at = [0, 1, 2, 3].map((i) => gl.COLOR_ATTACHMENT0 + i);
    this.bindAll(); this.reset(); gl.bindFramebuffer(F, this.layers); gl.drawBuffers(at); gl.viewport(0, 0, size[0], size[1]);
    const values = { ...this.common, texel: size.map((x) => 1 / x), slice: 0 };
    for (let z = 0; z < size[2]; z += 4) {
      for (let a = 0; a < 4; a++) gl.framebufferTextureLayer(F, at[a], tex, 0, z + a);
      if (z === 0 && gl.checkFramebufferStatus(F) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('clouds: cannot render into 3D texture layers here');
      values.slice = z; use(values); gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    for (let a = 0; a < 4; a++) gl.framebufferTextureLayer(F, at[a], null, 0, 0);
    gl.drawBuffers([gl.COLOR_ATTACHMENT0]); gl.bindFramebuffer(F, null); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_3D, tex); gl.generateMipmap(gl.TEXTURE_3D);
  }
  private raw(o: object, key: string): any { return (this.r.properties.get(o) as any)[key]; }
  /** the deck's frame: kilometres, its centre over the middle of the city, its base `base` metres up */
  private get anchor() { return [SPAN.x, this.base, SPAN.z]; }

  /** The light by which the deck is drawn: the sun by day, the moon by night, in Cloud Lab's terms from sky.ts's uniforms. */
  private light() {
    const night = U.uNight.value > 0.5, d = night ? U.uMoonDir.value : U.uSunDir.value, k = U.uMoon.value * 0.18;
    const direct = night ? [0.10 * k, 0.14 * k, 0.24 * k] : U.uSunCol.value.toArray(), g = U.uGndCol.value;
    return { sun: [d.x, Math.max(d.y, 0.02), d.z], direct, sky: U.uSkyCol.value.toArray(), zenith: U.uZenith.value.toArray(), horizon: U.uHorizon.value.toArray(), below: [g.x * 0.5, g.y * 0.5, g.z * 0.5], bounce: [g.x * 0.6, g.y * 0.6, g.z * 0.6], halo: 0.6 };
  }

  /**
   * Once a frame, before the scene is drawn: advance the deck to `seconds` and redraw one band of the cloud map (every band with
   * `all`). The map is drawn against the sun the city is shaded by, whatever lights the deck itself.
   */
  update(seconds: number, all = false) {
    this.common.thin = thinFor(this.cover ?? U.uCloud.value); this.common.seconds = seconds; this.common.slab = this.slab;
    U.uCloudMapOn.value = this.shadows ? 1 : 0; if (!this.shadows) return;
    const gl = this.gl, fb = this.raw(this.map, '__webglFramebuffer'), n = this.mapSize, h = Math.ceil(n / this.bands); if (!fb) return;
    try {
      this.bindAll(); this.reset(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, n, n); gl.enable(gl.SCISSOR_TEST);
      const s = U.uSunDir.value; this.mapper({ ...this.common, sun: [s.x, s.y, s.z], box: this.box.toArray(), anchor: this.anchor, mapRes: [n, n] });
      for (let i = 0; i < (all ? this.bands : 1); i++) { gl.scissor(0, this.band * h, n, h); gl.drawArrays(gl.TRIANGLES, 0, 3); this.band = (this.band + 1) % this.bands; }
    } finally { this.r.resetState(); }
  }

  /** After the scene is drawn into `rt` (HDR, depth): march the deck (a still, or the live experiment) and add it into `rt`. */
  draw(cam: THREE.PerspectiveCamera, rt: THREE.WebGLRenderTarget): boolean {
    const still = this.still; if (!still && !this.live) return false;
    const gl = this.gl, r = this.r, w = rt.width, h = rt.height, div = still ? 1 : this.div, lw = Math.max(1, Math.ceil(w / div)), lh = Math.max(1, Math.ceil(h / div));
    // Three's own framebuffer for rt has the depth texture attached, and sampling it while drawing there is a feedback loop that
    // WebGL drops in silence; so the clouds are added through a framebuffer of ours that holds only rt's colour texture.
    const depth: WebGLTexture | undefined = rt.depthTexture ? this.raw(rt.depthTexture, '__webglTexture') : undefined, color: WebGLTexture | undefined = this.raw(rt.texture, '__webglTexture');
    if (!depth || !color) return false;
    try {
      const L = this.light(); this.common.sun = L.sun;
      // the light cache follows the light in steps of about a quarter of a degree
      const key = L.sun.map((x) => Math.round(x * 230)).join();
      if (key !== this.lightKey) { const t0 = performance.now(); this.bake(LIGHT, this.tex.lighting, UNIT.lighting, this.illuminate); this.lightKey = key; this.stats.lightMs = performance.now() - t0; }
      const size = lw + 'x' + lh;
      if (size !== this.lowSize) {
        gl.activeTexture(gl.TEXTURE0 + UNIT.cloud); gl.bindTexture(gl.TEXTURE_2D, this.lowTex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, lw, lh, 0, gl.RGBA, gl.HALF_FLOAT, null);
        for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v);
        gl.bindFramebuffer(gl.FRAMEBUFFER, this.lowFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.lowTex, 0); this.lowSize = size; this.stats.marchW = lw; this.stats.marchH = lh;
      }
      const anchor = this.anchor, eye = cam.position.toArray().map((x, i) => (x - anchor[i]) / 1000);
      this.m.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); cam.getWorldDirection(this.v);
      this.bindAll(); this.reset(); gl.activeTexture(gl.TEXTURE0 + UNIT.depth); gl.bindTexture(gl.TEXTURE_2D, depth);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.lowFb); gl.viewport(0, 0, lw, lh);
      const values: Uniforms = { ...this.common, ...L, resolution: [lw, lh], eye, eyeM: cam.position.toArray(), camFwd: this.v.toArray(), rayMat: this.m.elements as any, rays: 0, clip: [cam.near, cam.far], sceneDepth: UNIT.depth,
        quality: still ? this.stillQuality : this.quality, scattering: 1, haze: 0, diagnostic: 0, reveal: 1, cutPlane: 0, seq: 0 };
      if (still) {
        // a still: `still` jittered samples, averaged as they are drawn
        gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE); gl.blendColor(0, 0, 0, 1 / still);
        for (let i = 0; i < still; i++) { values.seq = (i * 0.61803398875) % 1; this.march(values); gl.drawArrays(gl.TRIANGLES, 0, 3); }
        gl.disable(gl.BLEND); this.still = 0;
      } else { this.march(values); gl.drawArrays(gl.TRIANGLES, 0, 3); }
      gl.activeTexture(gl.TEXTURE0 + UNIT.cloud); gl.bindTexture(gl.TEXTURE_2D, this.lowTex);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.outFb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, color, 0); gl.viewport(0, 0, w, h);
      // radiance added; the scene, and its alpha (which the grade reads as how much of it shows through the cloud), dimmed by T
      gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFuncSeparate(gl.ONE, gl.SRC_ALPHA, gl.ZERO, gl.SRC_ALPHA);
      this.composite({ sceneDepth: UNIT.depth, cloud: UNIT.cloud, full: [w, h], low: [lw, lh], clip: [cam.near, cam.far] });
      gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.BLEND);
      return true;
    } finally { r.resetState(); }
  }
  dispose() { for (const f of this.made.splice(0)) f(); this.map.dispose(); U.uCloudMapOn.value = 0; U.uCloudMap.value = null; }
}
