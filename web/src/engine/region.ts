/** The level beyond the far tiles, for views of a whole region (tools/bake/region.py, docs/performance/D-detail.md): each 16 km square's land
 *  is one coarse mesh, coloured from a map of what the ground is, and its inland water and its buildings are one mesh each. */
import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { groundMaterial } from './ground.ts';
import { buildingMaterial } from './buildings.ts';
import { waterMaterial } from './water.ts';
import type { Sections } from './codec.ts';
import type { CityMeta } from './tiles.ts';
import { flag } from './flags.ts';

/** A square takes over from its far tiles once a cell of the map is no more than this many of the scene's pixels across, seen square on; 0, never. */
export const REGION = flag('region', 0, 'whole-region views from one map of the ground and merged buildings, where a 31 m cell is at most this many pixels (try 2); 0 off');
export const SQUARE = 16000; const CELLS = 64, SKIRT = 150;
/** corners are held to a quarter of a metre across and a sixteenth in height, normalized */
const ACROSS = 32767 / 4, UP = 32767 / 16;

/* Two textures drawn once from the baked map, and averaged down as any picture is, which its material numbers could not be. The first: the colour of
   the ground by day, times how much of the cell is land, and that. The second: how much of the cell is planted, wooded, lit road, and road that
   carries traffic. The numbers are ground.ts's for a pixel too wide for lines and lamps to show (px over 6). */
const MAKE = /* glsl */ `precision highp float; precision highp sampler2DArray; uniform sampler2DArray uMap; uniform vec3 uPal[42]; layout(location=0) out vec4 a; layout(location=1) out vec4 b;
void of(int m, out vec3 c, out vec4 k){
  c=uPal[m]; k=vec4(0.); if((m>=1&&m<=6)||m==8||m==18||m==24||m==25) k.x=1.; else if(m==10||m==13) k.x=.35;
  k.y=(m==2||m==24||m==25)?1.:0.; if(m==20) c*=.9; if(m==35) c=mix(c,vec3(.50,.46,.40),.5); if(m==39) c=mix(vec3(.52,.36,.31),vec3(.45),.35);
  k.z=m==29?.13:m==30?.56:m==31?.98:m==39?.6:m==32?1.:0.; k.w=m==32?.95:m==31?.7:m==30?.42:0.; }
void main(){ ivec2 s=textureSize(uMap,0).xy, o=ivec2(gl_FragCoord.xy)*STEP; vec4 A=vec4(0.), B=vec4(0.);
  for(int y=0;y<STEP;y++) for(int x=0;x<STEP;x++){ ivec2 p=min(o+ivec2(x,y),s-1); ivec4 t; for(int i=0;i<4;i++) t[i]=int(texelFetch(uMap,ivec3(p,i),0).r*255.+.5);
    if(t.w==0) continue; float n1=float(t.z/9+1), n2=float(t.z%9), l=float(t.w)/16.; vec3 c1,c2; vec4 k1,k2; of(t.x,c1,k1); of(t.y,c2,k2);
    A+=vec4((c1*n1+c2*n2)/(n1+n2),1.)*l; B+=(k1*n1+k2*n2)/(n1+n2)*l; }
  a=A/float(STEP*STEP); b=B/float(STEP*STEP); }`;
const VERT = COMMON_VERT + /* glsl */ `
uniform sampler2D uHeight; uniform vec4 uHeightBox; varying vec3 vW;
void main(){ vec4 w=modelMatrix*vec4(position.x,0.,position.z,1.); w.xz=clamp(w.xz,uHeightBox.xy+15.625,uHeightBox.xy+uHeightBox.zw-15.625); w.y=texture(uHeight,(w.xz-uHeightBox.xy)/uHeightBox.zw).r+position.y; vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
/* ground.ts's land, far off: the same light, noise, seasons, wet, snow and street lamps, with the shares of a cell in place of its one material. The light
   of lamps and of cars is their mean there times .5 and .2, fitted to the mean colour of Sydney's far tiles at 9 pm: a road narrower than a pixel is
   seldom under the middle of one, where they are lit, so they show less than the whole of theirs. */
const FRAG = COMMON_FRAG + /* glsl */ `
varying vec3 vW; uniform sampler2D uCol, uMix;
void main(){
  vec2 uv=(vW.xz-uHeightBox.xy-15.625)/(uHeightBox.zw-31.25); vec4 a=texture(uCol,uv); if(a.a<.5) discard;
  vec4 k=texture(uMix,uv)/a.a; vec3 alb=a.rgb/a.a, N=terrainN(vW.xz,2.1); float rough=noise(vW.xz*.011)*.6+noise(vW.xz*.0017)*.4, s=noise(vW.xz*.05), road=min(1.,k.z*1.3);
  alb=mix(alb,mix(vec3(.47,.45,.29),vec3(.40,.41,.27),s),(1.-uGrass)*.5*k.x); alb=mix(alb,mix(vec3(.44,.25,.09),vec3(.50,.36,.12),s),uAutumn*uLeaf*.4*k.y);
  alb*=mix(.93+.13*rough,.86+.26*rough,k.x);
  float sn=uSnow*mix(1.,.4,road)*smoothstep(.2,.75,N.y)*(.72+.28*smoothstep(.2,.7,rough)); alb=mix(alb,vec3(.86,.88,.92),clamp(sn,0.,1.)); alb*=1.-.34*uWet*(1.-sn)*mix(1.,.45,k.x);
  vec3 c=lit(alb,N,vW,1.);
  if(uWet>.02&&sn<.5){ vec3 V=normalize(cameraPosition-vW), R=reflect(-V,normalize(N+vec3(noise(vW.xz*.09)-.5,0.,noise(vW.zx*.09+.4)-.5)*.05)); float fr=.03+.6*pow(1.-max(V.y,0.),5.); c+=sky(R)*fr*uWet*mix(.35,1.,road)*(1.-k.x); }
  if(uLamps>.01) c+=mix(vec3(1.,.62,.30),vec3(1.,.83,.60),smoothstep(.35,.65,noise(vW.xz*.0006+.37)))*.24*.5*k.z*uLamps*.8*(alb+.12);
  if(uTrafficOn>.5) c+=vec3(.171,.133,.108)*.2*uTraffic*k.w*max(uLamps,uWet*.35);
  if(uXray>.01) c=mix(c,c*.32+vec3(.012,.018,.026),uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;

/** The coarse land every square shares: CELLS cells a side, 250 m each, and a skirt hung from its edge to close the cracks beside a finer neighbour. */
function grid(): THREE.BufferGeometry {
  const n = CELLS + 1, p: number[] = [], t: number[] = [], S = SQUARE / CELLS, h = SQUARE / 2;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) p.push(i * S - h, 0, j * S - h);
  // cut as the city's own cells are, from the south-east corner to the north-west
  for (let j = 0; j < CELLS; j++) for (let i = 0; i < CELLS; i++) { const a = j * n + i; t.push(a, a + n, a + n + 1, a, a + n + 1, a + 1); }
  const edge = [...Array(CELLS).keys()].flatMap((i) => [[i, i + 1], [(CELLS * n) + i + 1, (CELLS * n) + i], [(i + 1) * n, i * n], [i * n + CELLS, (i + 1) * n + CELLS]]);
  for (const [a, b] of edge) { const o = p.length / 3; for (const v of [a, b]) p.push(p[v * 3], -SKIRT, p[v * 3 + 2]); t.push(a, b, o, b, o + 1, o); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(t); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 300, 0), SQUARE * 0.75); return g;
}
function mesh(p: Int16Array, i: Uint16Array | Uint32Array, m: THREE.Material, order: number, x: number, z: number, a?: Uint8Array): THREE.Mesh {
  const g = new THREE.BufferGeometry(); g.setAttribute('pos4', new THREE.BufferAttribute(p, 4, true)); if (a) g.setAttribute('attr', new THREE.BufferAttribute(a, 4, true)); g.setIndex(new THREE.BufferAttribute(i, 1));
  for (const q of [...Object.values(g.attributes), g.index!]) (q as THREE.BufferAttribute).onUpload(function (this: any) { this.array = null; } as any);   // the GPU has it now
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 2); const o = new THREE.Mesh(g, m); o.position.set(x, 0, z); o.scale.set(ACROSS, UP, ACROSS); o.renderOrder = order; o.matrixAutoUpdate = false; o.updateMatrix(); o.updateMatrixWorld(true); o.visible = false; o.frustumCulled = false; return o;
}

/** The squares' materials and land, made only under the switch and in a city that has the level. */
export class Region {
  private land = new Map<string, THREE.Mesh>(); private geo = grid(); private water = waterMaterial('far'); private bld = buildingMaterial(true); private map: THREE.DataArrayTexture | null = null;
  private mat = new THREE.ShaderMaterial({ uniforms: { ...U, uCol: { value: null }, uMix: { value: null } }, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4 });
  /** the map has come, or will not */ ready = false; failed = false; /** squares drawn this frame */ readonly shown: THREE.Object3D[] = [];
  constructor(meta: CityMeta, url: string, /** cells of the map to a texel: 2 where the scene has too few pixels to show more */ private step: number) {
    // a square's corners are a quarter as fine across as a tile's: the shader works in metres
    // (and so its points' finer parts, buildings.ts uFine, are a quarter as large)
    for (const [from, to] of [['vP=p*2047.9375', 'vP=p*vec3(8191.75,2047.9375,8191.75)'], ['/131068.', '/vec3(524272.,131068.,524272.)']]) { if (!this.bld.vertexShader.includes(from)) throw new Error('region: the building shader has changed'); this.bld.vertexShader = this.bld.vertexShader.replace(from, to); }
    fetch(url).then((r) => { if (!r.ok) throw new Error('region.bin ' + r.status); return r.arrayBuffer(); }).then((b) => {
      const v = new DataView(b), w = v.getUint32(4, true), h = v.getUint32(8, true); if (v.getUint32(0) !== 0x4c425231 || w !== meta.gw - 1 || h !== meta.gh - 1) throw new Error('region.bin is not this city’s');
      const t = (this.map = new THREE.DataArrayTexture(new Uint8Array(b, 12), w, h, 4)); t.format = THREE.RedFormat; t.unpackAlignment = 1; t.needsUpdate = true; this.ready = true;
    }).catch((e) => { this.failed = true; console.warn('the region level is left out:', e); });
  }
  /** Draws the two textures from the map, at the first frame that shows a square. */
  private paint(r: THREE.WebGLRenderer) {
    const t = this.map; if (!t) return; this.map = null; const w = Math.ceil(t.image.width / this.step), h = Math.ceil(t.image.height / this.step);
    const rt = new THREE.WebGLRenderTarget(w, h, { count: 2, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 });
    const m = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, defines: { STEP: this.step }, uniforms: { uMap: { value: t }, uPal: groundMaterial('far').uniforms.uPal }, depthTest: false, depthWrite: false, vertexShader: 'in vec3 position; void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: MAKE });
    const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), s = new THREE.Scene(), back = r.getRenderTarget(); q.frustumCulled = false; s.add(q);
    r.setRenderTarget(rt); r.render(s, new THREE.Camera()); r.setRenderTarget(back); this.mat.uniforms.uCol.value = rt.textures[0]; this.mat.uniforms.uMix.value = rt.textures[1]; t.dispose(); m.dispose(); q.geometry.dispose();
  }
  /** How far off a square must be to be drawn so, from the height of the picture in pixels and of what it shows a metre away. */
  static from(pxScale: number) { return (31.25 * U.uRes.value.y) / (pxScale * REGION); }
  /** A square's inland water and buildings, for its tile. */
  build(s: Sections, x: number, z: number): THREE.Mesh[] { return [...(s.wp ? [mesh(s.wp, s.wi, this.water, 4, x, z)] : []), ...(s.p ? [mesh(s.p, s.i, this.bld, 7, x, z, s.a)] : [])]; }
  /** Draw a square's land this frame. */
  show(key: string, x: number, z: number, group: THREE.Group) {
    let o = this.land.get(key); if (!o) { o = new THREE.Mesh(this.geo, this.mat); o.position.set(x, 0, z); o.matrixAutoUpdate = false; o.updateMatrix(); o.updateMatrixWorld(true); o.onBeforeRender = (r) => this.paint(r); this.land.set(key, o); group.add(o); }
    o.visible = true; this.shown.push(o);
  }
  clear() { for (const o of this.shown) o.visible = false; this.shown.length = 0; }
}
