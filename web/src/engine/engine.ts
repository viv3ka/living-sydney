import * as THREE from 'three';
import { loadPictures } from './pictures.ts';
import { CITY } from '../../../shared/city.ts';
import { CLOUD_TILE, U, makeCloudTile, makeNoise } from './env.ts';
import { City } from './tiles.ts';
import { CameraRig } from './camera.ts';
import { Post } from './post.ts';
import { depthMaterial } from './buildings.ts';
import { SETTINGS, TIERS, guessTier, type Tier } from './device.ts';
import { lampMaterial, treeDepth, treeMaterial, treeShape, treeUniforms } from './trees.ts';
import { MODES, MODE_FADE, type ModeId, type RenderMode } from './modes.ts';
import type { MaskList } from './select.ts';
import { BENCH, gpuScope } from './bench.ts';
import { FLAGS, flag } from './flags.ts';
import { Heat, Loop, Meter, Refresh, Share, Steer, rungs, type Act } from './pace.ts';
import { REGION, Region } from './region.ts';

/** whether the shaders were built to read as many shadow taps as they are told */ const SHADOW_BY_TIER = Number(FLAGS.get('shadowTaps')?.value) === 0;

/** Every shader built at once, before the first frame. */
const WARM = flag('warm', true, 'shader programs compiled together before the first frame, not each when first drawn');
/** The longest the first frame waits for the shaders. */
const WARM_MS = 6000;
/** Metres to a shadow texel from which trees cast their far shapes' shadows. */
const COARSE = 0.35;
export class SoftwareOnly extends Error {}
/** Renderer, shadow pass and frame loop. Knows nothing about data. */
export class Engine {
  r: THREE.WebGLRenderer; scene = new THREE.Scene(); city = new City(); rig: CameraRig; post: Post;
  private sCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 2); private sRT!: THREE.WebGLRenderTarget; private sScene = new THREE.Scene();
  onFrame: ((dt: number, t: number) => void)[] = []; casters: THREE.Object3D[] = []; /** what gives light and casts no shadow, for the water to reflect */ glows: THREE.Object3D[] = []; fps = 60; frameMs = 16; night = 0; /** 0 full day … 1 sun at or below the horizon: the grade eases its contrast */ soft = 0; exposure = 1; time = 0; tier: Tier = 'high'; gpu = ''; scale = 1; private auto = true; private slow = 0; private fast = 0; private ceiling = 3; private settle = 0; private rCam = new THREE.PerspectiveCamera(); get quality() { return this.tier; } flash = 0; paused = false;
  frustum = new THREE.Frustum();
  /** display mode: see modes.ts. Listeners hear every change, including a fall back to the default. */
  mode: ModeId = 'default'; onMode: ((m: RenderMode) => void)[] = []; private modeK = 0;
  private modeTick = this.onFrame.push((dt) => this.fadeMode(dt));
  setMode(id: ModeId): RenderMode {
    try { const m = MODES[id]; if (!m) throw new Error('unknown mode ' + id); if (m.edges) { this.post.edges = m.edges; this.post.edgeFailed = false; } this.mode = id; }
    catch (e) { console.warn('display mode:', e); this.mode = 'default'; }
    const m = MODES[this.mode]; for (const f of this.onMode) { try { f(m); } catch { /* a listener must not break the switch */ } } return m;
  }
  private fadeMode(dt: number) {
    if (this.post.edgeFailed) { this.post.edgeFailed = false; this.modeK = 0; if (this.mode !== 'default') this.setMode('default'); return; }
    const to = MODES[this.mode].edges ? 1 : 0; if (this.modeK === to) return;
    this.modeK = to ? Math.min(1, this.modeK + dt / MODE_FADE.in) : Math.max(0, this.modeK - dt / MODE_FADE.out); this.post.edgeK = this.modeK; if (this.modeK === 0) this.post.dropEdges();
  }
  constructor(public canvas: HTMLCanvasElement, allowSoftware = false) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false }); this.r.autoClear = false; this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.toneMapping = THREE.NoToneMapping; this.r.info.autoReset = false; this.r.sortObjects = true;
    const gl = this.r.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info'); this.gpu = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER) ?? ''); if (guessTier(this.gpu) === 'software' && !allowSoftware) { this.r.dispose(); throw new SoftwareOnly(this.gpu); }
    this.post = new Post(this.r); U.uNoise.value = makeNoise(); loadPictures(CITY.id, Math.min(8, this.r.capabilities.getMaxAnisotropy())); if (CLOUD_TILE) this.cloudTile(); this.rig = new CameraRig(canvas, (ray, o) => this.city.ground(ray, o), (x, z) => (this.city.heightData ? this.city.height(x, z) : 5)); this.rig.streets = this.city; this.city.group.userData.land = true; this.scene.add(this.city.group); this.scene.matrixAutoUpdate = false;
    const bg = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { ...U, ip: { value: new THREE.Matrix4() } }, depthTest: false, depthWrite: false, vertexShader: 'varying vec3 vD; uniform mat4 ip; void main(){ vec4 a=ip*vec4(position.xy,1.,1.); vD=a.xyz/a.w-cameraPosition; gl_Position=vec4(position.xy,1.,1.); }', fragmentShader: `precision highp float; varying vec3 vD; uniform vec3 uHorizon,uZenith,uFogCol,uSunDir,uSunCol,uMoonDir; uniform float uNight,uMoon,uCloud; float h(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);} void main(){ vec3 d=normalize(vD); vec3 c=mix(uFogCol,mix(uHorizon,uZenith,1.-exp(-max(d.y,0.)*4.)),smoothstep(-.02,.10,d.y)); float s=max(dot(d,uSunDir),0.); c+=uSunCol*(pow(s,1800.)*8.+pow(s,24.)*.12)*(1.-uCloud*.8); vec3 q=floor(d*420.); float st=step(.9975,h(q)); c+=st*uNight*(1.-uCloud)*.5*smoothstep(0.,.2,d.y); c+=vec3(.8,.85,1.)*smoothstep(.99985,.9999,dot(d,uMoonDir))*uNight*2.*uMoon; gl_FragColor=vec4(c,1.); }` }));
    bg.userData.land = true; bg.frustumCulled = false; bg.renderOrder = -100; bg.onBeforeRender = (_r, _s, cam) => { (bg.material as THREE.ShaderMaterial).uniforms.ip.value.multiplyMatrices(cam.matrixWorld, (cam as THREE.PerspectiveCamera).projectionMatrixInverse); }; this.scene.add(bg);
    addEventListener('resize', () => this.resize()); new ResizeObserver(() => this.resize()).observe(canvas.parentElement!); this.warmCity();
  }
  /**
   * Have the graphics card build shaders now, side by side and without waiting for them. Left to the first frames, each is
   * built while the page stands still, one after another, and together that is seconds. The city's own start before its files
   * have arrived; `warm` does the same for whatever is in a scene, seen or not.
   */
  private warming: Promise<unknown>[] = [];
  warm(scene: THREE.Object3D = this.scene) { if (!WARM) return; try { this.warming.push(this.r.compileAsync(scene, this.rig.cam).catch(() => {})); } catch { /* then the first frames build them */ } }
  private warmCity() {
    // three.js builds a shader again for a shape with other attributes, so each material is given a shape like its own; get
    // one wrong and nothing breaks, but that shader is built while the page waits
    const s = new THREE.Scene(), one = (...names: string[]) => { const g = new THREE.BufferGeometry(); for (const n of names) g.setAttribute(n, new THREE.Float32BufferAttribute(new Float32Array(12), 4)); return g; }, { tiles, sea, casters } = this.city.materials();
    for (const [g, mats] of [[new THREE.PlaneGeometry(2, 2), this.post.materials()], [new THREE.PlaneGeometry(2, 2).setAttribute('pos4', new THREE.Float32BufferAttribute(new Float32Array(16), 4)), [sea]], [one('pos4', 'attr'), tiles], [one('pos4', 'attr'), casters], [one('position', 'part', 'inst', 'kind'), [treeMaterial, treeDepth]]] as [THREE.BufferGeometry, THREE.Material[]][]) for (const m of mats) s.add(new THREE.Mesh(g, m));
    s.add(new THREE.Points(one('position'), lampMaterial)); for (const m of this.city.near.warmers()) s.add(m); this.warm(s);
  }
  private depthShadow = flag('depthShadow', true, 'shadow map drawn with depth alone, without the colour texture nothing reads');
  private setShadow(n: number) { this.sRT?.dispose(); this.sRT = new THREE.WebGLRenderTarget(n, n, { depthBuffer: true }); const d = new THREE.DepthTexture(n, n, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; this.sRT.depthTexture = d; U.uShadowMap.value = d; U.uShadowTexel.value = 1 / n; /* allocate now: at night the shadow pass may never run, and an unallocated depth texture makes every draw invalid */ this.r.setRenderTarget(this.sRT); if (this.depthShadow) this.dropColour(this.sRT); this.r.clear(); this.r.setRenderTarget(null); }
  /** Take the colour texture three gives every target off the one that is bound, and free it: the fragments still run where they discard, and write depth alone. */
  private dropColour(rt: THREE.WebGLRenderTarget) { const gl = this.r.getContext() as WebGL2RenderingContext; gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, null, 0); gl.deleteTexture((this.r.properties.get(rt.texture) as any).__webglTexture); }
  setQuality(q: Tier | 'auto') { this.msaa = this.msaa0; if (this.tree0) { [this.city.treePx, this.city.treeShade] = this.tree0; if ('merged' in this.city) (this.city as any).merged = true; } this.steerAt = ''; if (this.steer) this.steer.ceiling = 3; this.auto = q === 'auto'; const g = q === 'auto' ? guessTier(this.gpu) : q; this.ceiling = 3; this.apply(g === 'software' ? 'mini' : g); }
  private apply(t: Tier) { const c = SETTINGS[t]; this.tier = t; this.post.aoOn = c.ao; this.post.reflOn = c.refl; this.post.dofMax = c.dof; U.uShadowTaps.value = c.taps; this.city.quality = c.city; this.city.budget = c.budget; if (this.sRT?.width !== c.shadow) this.setShadow(c.shadow); this.scale = 1; this.slow = this.fast = 0; this.settle = performance.now() + 2500; this.sDirty = true; this.resize(); }
  /** the clouds' shadow pattern, for ?perf=cloudTile */ private cloudTile() { U.uCloudTile.value ??= makeCloudTile(this.r).texture; }
  private msaa: number = flag<number>('msaa', -1, 'samples a pixel in the scene: 0, 2 or 4; -1 for the tier’s own (high and medium 4, or 2 above 3.3 million pixels; low 2; mini 0)');
  private maxPx: number = flag<number>('maxPx', 0, 'millions of pixels the scene is drawn at before it is enlarged to the display, such as 1.5; 0 for the tier’s own (high 4.2, medium 3, low 2.1, mini 1.5)');
  private keepSamples = flag('keepSamples', false, 'samples a pixel chosen by the tier’s full size, so that a fall in scale does not raise them from 2 to 4 and add work');
  private sizeAt = '';
  /** overrides the tier's pixel budget, for stills */ pxBudget: number | null = null;
  /** The canvas always matches the display. The scene renders inside a pixel budget and is sharpened up to it. */
  resize() {
    const p = this.canvas.parentElement!, w = Math.max(1, p.clientWidth), h = Math.max(1, p.clientHeight), c = SETTINGS[this.tier], dpr = Math.min(devicePixelRatio, c.dpr);
    const ow = Math.round(w * dpr), oh = Math.round(h * dpr), s = Math.min(1, Math.sqrt((this.pxBudget ?? (this.maxPx > 0 ? this.maxPx * 1e6 : c.maxPx)) / (ow * oh))) * this.scale, iw = Math.max(2, Math.round(ow * s)), ih = Math.max(2, Math.round(oh * s));
    this.post.samples = this.msaa >= 0 ? this.msaa : c.samples > 2 && (iw * ih) / (this.keepSamples ? this.scale ** 2 : 1) > 3.3e6 ? 2 : c.samples; /* dense displays need less multisampling */ treeUniforms.uA2C.value = this.post.samples ? 1 : 0; const at = `${w},${h},${dpr}`; if (!this.post.keepSize || at !== this.sizeAt) { this.sizeAt = at; this.r.setPixelRatio(dpr); this.r.setSize(w, h, false); } this.post.sharp = s < 0.99 ? 0.75 : 0.4; this.post.size(iw, ih, ow, oh); this.rig.resize(w, h);
    this.lens = 0; this.focal(); U.uRes.value.set(iw, ih); U.uReflTex.value = this.post.refl.texture; this.post.css = ih / h; this.cssH = this.canvas.clientHeight;
  }
  /** Radians to a pixel, which go with the lens: a long one from above, a wide one in the street. */
  private lens = 0; private focal() { const f = this.rig.cam.fov; if (f !== this.lens) { this.lens = f; U.uPx.value = (2 * Math.tan((f * Math.PI) / 360)) / this.post.h; } }
  /** One line for the settings panel and bug reports. */
  diag() { return `${this.gpu.replace(/^ANGLE \((.*)\)$/, '$1').replace(/ \(0x[0-9A-Fa-f]+\)/g, '').replace(/Direct3D11 vs_\S+ ps_\S+,?\s*/, 'D3D11 ').slice(0, 90)} · ${this.tier}${this.auto ? ' (auto)' : ''} · ${this.post.w}×${this.post.h} → ${this.post.ow}×${this.post.oh} · ${Math.round(this.fps)} fps${this.paced ? ` · ${this.refresh.hz} Hz${this.every > 1 ? `, every ${this.every}` : ''}` : ''}${this.steer?.why ? ` · ${this.steer.why}` : ''}${this.guard ? ` · ${this.heat.hot ? 'hot' : 'cool'}, ${this.heat.slower.toFixed(2)}` : ''}${this.cloudDiag?.() ?? ''}`; }
  /** a clause for diag() from the volumetric clouds, while they are on */
  cloudDiag: (() => string) | null = null;
  /** the canvas's height in CSS pixels, kept by resize(): asked for by several things each frame, and reading it can make the page lay itself out */ private cssH = 0;
  /** metres per CSS pixel at the focus */
  get mpp() { return (this.rig.pose.dist * 2 * Math.tan((this.rig.cam.fov * Math.PI) / 360)) / (this.cssH || this.canvas.clientHeight); }
  sDirty = true; private sKey = ''; private sAge = 0; private rTick = 0;
  private shadow() {
    const on = (U.uSunCol.value.x + U.uSunCol.value.y) * 0.5 > 0.06; U.uShadowOn.value = on ? 1 : 0; if (!on) return;
    // The map is fixed in the world, so it is redrawn only when the view, the sun or the loaded city changes, and now and then for moving vehicles.
    const p = this.rig.pose, f = this.rig.focus, L = U.uSunDir.value, key = `${Math.round(f.y / 25)},${Math.round(p.x / (p.dist * 0.02))},${Math.round(p.z / (p.dist * 0.02))},${Math.round(Math.log(p.dist) * 30)},${Math.round(p.az / 3)},${Math.round(p.tilt / 3)},${L.x.toFixed(3)},${L.y.toFixed(3)},${this.city.casters.length},${this.city.built},${this.city.treeVer}`;
    if (key === this.sKey && !this.sDirty && ++this.sAge < 24) return; this.sKey = key; this.sDirty = false; this.sAge = 0;
    const R = Math.min(Math.max(Math.min(420, Math.max(160, p.dist * 1.9)), p.dist * 0.44), 14000) * Math.max(1, this.rig.cam.aspect * 0.62), c = this.sCam;
    // bias coverage away from the camera, where a tilted view sees more ground
    const a = (p.az * Math.PI) / 180, k = Math.cos((p.tilt * Math.PI) / 180) * R * 0.3, cx = f.x + Math.sin(a) * k, cz = f.z - Math.cos(a) * k; c.left = c.bottom = -R; c.right = c.top = R; c.near = 10; c.far = R * 6 + 4000; /* aimed at the ground looked at, which may be 1,000 m up */ c.position.set(cx + L.x * (R * 3 + 1000), f.y + L.y * (R * 3 + 1000), cz + L.z * (R * 3 + 1000)); c.up.set(0, 1, 0); c.lookAt(cx, f.y, cz); c.updateMatrixWorld(true); c.updateProjectionMatrix();
    const tx = (2 * R) / this.sRT.width, o = new THREE.Vector3(0, 0, 0).applyMatrix4(c.matrixWorldInverse), dx = o.x - Math.round(o.x / tx) * tx, dy = o.y - Math.round(o.y / tx) * tx, right = new THREE.Vector3().setFromMatrixColumn(c.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(c.matrixWorld, 1); c.position.addScaledVector(right, dx).addScaledVector(up, dy); c.updateMatrixWorld(true); U.uShadowMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); U.uShadowWorld.value = tx;
    // where a texel is coarse, a tree's shadow is a few of them, and its far shape casts the same
    const plain = tx > COARSE ? this.city.casters.filter((o) => o.userData.coarse).map((o) => [(o as THREE.Mesh).geometry, treeShape((o as THREE.Mesh).geometry, o.userData.coarse)] as const) : [];
    this.drawList([...this.city.casters, ...this.casters.filter((o) => o.visible && this.stays(o))], c, this.sRT, true); for (const [g, was] of plain.reverse()) treeShape(g, was);
  }
  /** The selected thing (select.ts): what draws it this frame, each with the material that keeps it alone; null when nothing is
   *  selected or what is selected is not drawn in the city. It fades in when it changes. */
  private selection: (() => MaskList) | null = null; private selK = 0; private vivid = 0;
  /** `vivid`: how much stronger the picture makes its colour; 0 for what its own shader does that to, as a vehicle's does */
  select(what: (() => MaskList) | null, vivid = 0) { this.selection = what; this.vivid = vivid; this.selK = 0; }
  private drawMask(list: MaskList, cam: THREE.Camera, to: THREE.WebGLRenderTarget) {
    const saved = list.map(([o]) => (o as any).material); for (const [o, m] of list) (o as any).material = m;
    this.sScene.children = list.map(([o]) => o); this.sScene.matrixWorldAutoUpdate = false; this.r.setRenderTarget(to); this.r.render(this.sScene, cam); this.sScene.children = []; list.forEach(([o], i) => { (o as any).material = saved[i]; });
  }
  private pCam = new THREE.PerspectiveCamera(); private pRT: THREE.WebGLRenderTarget | null = null; private pBuf = new Uint8Array(4);
  /** What `list` (objects, each with a material that writes a colour) shows at a point given in client pixels, read back from
   *  the GPU: a stall, for a click and not for a frame. Null if none of it is there. */
  probe(cx: number, cy: number, list: MaskList): Uint8Array | null {
    if (!list.length) return null; const b = this.canvas.getBoundingClientRect(), cam = this.pCam.copy(this.rig.cam); cam.setViewOffset(b.width, b.height, cx - b.left, cy - b.top, 1, 1); cam.updateProjectionMatrix();
    this.pRT ??= new THREE.WebGLRenderTarget(1, 1, { type: THREE.UnsignedByteType, depthBuffer: true });
    const col = this.r.getClearColor(new THREE.Color()), al = this.r.getClearAlpha(); this.r.setClearColor(0x000000, 0); this.r.setRenderTarget(this.pRT); this.r.clear(); this.r.setClearColor(col, al);
    this.drawMask(list, cam, this.pRT); this.r.readRenderTargetPixels(this.pRT, 0, 0, 1, 1, this.pBuf); this.r.setRenderTarget(null);
    return this.pBuf[3] ? this.pBuf.slice() : null;
  }
  /** How far from the eye (metres along its axis) the last picture is at a point given in CSS pixels from the canvas's top left. */
  depthAt(x: number, y: number): number {
    const c = this.rig.cam, z = this.post.depthAt(x / this.canvas.clientWidth, 1 - y / this.canvas.clientHeight); return z >= 1 ? Infinity : (c.near * c.far) / (c.far - z * (c.far - c.near));
  }
  /** Render a hand-picked list of objects, whatever their current visibility. */
  private drawList(list: THREE.Object3D[], cam: THREE.Camera, rt: THREE.WebGLRenderTarget, depthOnly: boolean) {
    const saved: [any, any, boolean][] = []; for (const o of list as any[]) { saved.push([o, o.material, o.visible]); if (depthOnly) o.material = (this.city.focus.on && o.userData.sink) || (o.userData.depth ?? depthMaterial); o.visible = true; }
    this.sScene.children = list as any; this.sScene.matrixWorldAutoUpdate = false; this.r.setRenderTarget(rt); this.r.clear(); this.r.render(this.sScene, cam); this.sScene.children = []; for (const [o, m, v] of saved) { o.material = m; o.visible = v; }
  }
  /** The city mirrored about the waterline, for the water to reflect. Vertical flip in clip space keeps triangle winding. */
  private reflect() {
    const on = this.post.reflOn && this.rig.pose.dist < 30000 && this.city.waterInView; U.uReflOn.value = on ? 1 : 0; if (!on || ++this.rTick % 2) return; /* every other frame: a frame of lag is invisible on moving water */
    const cam = this.rig.cam, rc = this.rCam, h = U.uLevel.value; rc.matrixAutoUpdate = false; rc.matrixWorldAutoUpdate = false;
    rc.matrixWorld.set(1, 0, 0, 0, 0, -1, 0, 2 * h, 0, 0, 1, 0, 0, 0, 0, 1).multiply(cam.matrixWorld); rc.matrixWorldInverse.copy(rc.matrixWorld).invert();
    rc.projectionMatrix.set(1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1).multiply(cam.projectionMatrix); rc.projectionMatrixInverse.copy(rc.projectionMatrix).invert();
    const seen = new Set<THREE.Object3D>(), list = [...this.city.casters, ...this.city.lights, ...this.casters.filter((o) => o.visible && this.stays(o)), ...this.glows.filter((o) => o.visible && this.stays(o))].filter((o) => !o.userData.n && !seen.has(o) && seen.add(o));
    const col = this.r.getClearColor(new THREE.Color()), al = this.r.getClearAlpha(); this.r.setClearColor(0x000000, 0); U.uRefl.value = 1; this.drawList(list, rc, this.post.refl, false); if (this.post.invalidate) this.post.drop('DEPTH_ATTACHMENT'); U.uRefl.value = 0; this.r.setClearColor(col, al);
  }
  /** Choose what the camera sees of the city, and fetch what it lacks. */
  private see() { const cam = this.rig.cam; this.frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); this.city.update(cam, this.frustum, this.rig.focus); }
  /** While a building is looked at with the land alone (focus.ts), what is still drawn: the land, the water, the weather, and a bridge's own lamps with the bridge. */
  stays(o: THREE.Object3D) { const f = this.city.focus; return !f.bare || !!o.userData.land || (f.deck && !!o.userData.span); }
  /** Takes everything else out of the scene for a frame; returns what puts it back. */
  private clear(): () => void { if (!this.city.focus.bare) return () => {}; const out = this.scene.children.filter((o) => o.visible && !this.stays(o)); for (const o of out) o.visible = false; return () => { for (const o of out) o.visible = true; }; }
  /** Advance and draw one frame. `manual` is used by the media recorder for deterministic capture. */
  frame(dt: number, now: number) { BENCH?.frameStart(); /* bench hooks: BENCH is null and gpuScope does nothing without ?bench */ this.time += dt; U.uTime.value = this.time % 3600; this.r.info.reset(); this.rig.update(dt); const cam = this.rig.cam; this.focal(); U.uFocusDist.value = this.rig.sight; this.see(); this.city.focusOn(dt, cam); if (this.city.focus.stirred) this.sDirty = true; BENCH?.tilesDone(); for (const f of this.onFrame) f(dt, now); BENCH?.liveDone(); this.meter?.begin(); let gpu = gpuScope('shadow'); this.shadow(); gpu(); gpu = gpuScope('reflection'); this.reflect(); gpu(); BENCH?.shadowDone();
    const sel = this.selection?.() ?? null; this.selK = sel?.length ? Math.min(1, this.selK + dt / 0.25) : 0; this.post.sel = this.selK;
    gpu = gpuScope('picture'); const back = this.clear(); this.post.render(this.scene, cam, { night: this.night, soft: this.soft, dist: this.rig.pose.dist, near: 1 - this.rig.standing, time: now / 1000, expo: this.exposure, flash: this.flash, vivid: this.vivid, mask: sel?.length ? (to) => this.drawMask(sel, cam, to) : null }); back(); gpu(); BENCH?.frameEnd(); }
  manual = false;
  /** pacing and quality by measurement (pace.ts, docs/performance/Q-quality.md); each off leaves the loop and `adapt` as they were */
  private paceBy = flag('pace', 'off', 'frames paced by the display’s own refresh rate, not 60 Hz; on 90 Hz and more every second refresh before any picture is given up; pace:60 for no more than 60 a second', 'off');
  private steering = flag('steer', false, 'what is given up chosen by measured CPU and GPU time: samples, shadow reads (with shadowTaps:0) and pixels for the GPU, the detailed city’s reach for the CPU, nothing for neither; the region’s merged level (with region:2) for either, and trees in the far form once pixels are not enough');
  private guard = flag('heat', false, 'with steer: a device found to be slowing with heat is held to three quarters of its budget and to 60 frames a second, before frames turn late') && this.steering; private heat = new Heat(); private loop = new Loop(); private loopAt = 0; private gpuN = 0;
  private rest = ((n) => (n > 0 ? Math.max(10, n) : 0))(flag<number>('rest', 0, 'frames a second, 10 or more, while the camera is still and nothing moves a pixel between two of them; 0 for no limit'));
  private paced = this.paceBy !== 'off' && this.paceBy !== 'false'; private meter: Meter | null = null; private refresh = new Refresh(); private share: Share | null = null; private steer: Steer | null = null; private steerAt = ''; private viewN = 0; private viewM = new THREE.Matrix4(); private restM = new THREE.Matrix4(); private stirred = 0;
  /** the display's rate as measured, how many refreshes a frame is given, and frames drawn since the start */ get hz() { return this.refresh.hz; } get every() { return this.share?.n ?? 1; } drawn = 0; resting = false;
  /** the greatest speed of anything in view, metres a second, or Infinity where frames must not be left out; none set, a fast train's */ speed: (() => number) | null = null;
  /** milliseconds a frame may take */ private budget() { return this.paced ? (1000 / this.refresh.hz) * this.every : 1000 / 60; }
  /** Nothing to see between two frames `1/rest` s apart: no hand on it, the camera where it was and going nowhere, nothing arriving or fading, and the fastest thing in view short of a CSS pixel on. */
  private still(now: number) {
    const g = this.rig.goal, p = this.rig.pose; if (now - this.stirred < 1000 || this.city.pending > 0 || !this.city.loadedOnce || this.flash > 0 || this.city.focus.stirred || this.rig.drift || (this.selection && this.selK < 1) || this.modeK !== (MODES[this.mode].edges ? 1 : 0)) return false;
    if (Math.abs(g.x - p.x) + Math.abs(g.z - p.z) > p.dist * 1e-4 || Math.abs(g.dist / p.dist - 1) > 1e-4 || Math.abs(g.az - p.az) + Math.abs(g.tilt - p.tilt) > 0.01) return false;
    return (this.speed?.() ?? 35) / this.mpp / this.rest < 1;
  }
  start() {
    if (this.paced || this.steering) this.meter = new Meter(this.r.getContext() as WebGL2RenderingContext); if (this.paced) this.share = new Share(Number(this.paceBy) || 0);
    if (this.rest) for (const e of ['pointerdown', 'pointermove', 'pointerup', 'wheel', 'keydown', 'resize'] as const) addEventListener(e, () => { this.stirred = performance.now(); }, { capture: true, passive: true });
    let last = performance.now(), acc = 0, n = 0, called = 0, count = 0, eased = false; const loop = () => {
      requestAnimationFrame(loop); if (document.hidden || this.manual) { last = performance.now(); acc = n = called = 0; return; } const now = performance.now();
      if (BENCH?.flooding) { const dt = Math.min(0.1, (now - last) / 1000); last = now; acc = n = called = 0; this.frame(dt, now); return; } /* the benchmark's frames back to back: drawn, or its stop never ends, but kept from the controller */
      if (this.meter) { if (called) this.refresh.add(now - called, this.meter.gpu === null ? null : Math.max(this.meter.cpu, this.meter.gpu)); called = now; }
      // a frame left out: this refresh is not the one it is due at, or the picture is at rest and its next is not due yet
      count++; if (this.share && count % this.share.n) return;
      const calm = this.rest > 0 && this.still(now); if (calm && !this.resting) this.restM.copy(this.rig.cam.matrixWorld); this.resting = calm; if (calm && now - last < 1000 / this.rest - 500 / this.refresh.hz) return;
      const raw = now - last; last = now; const dt = Math.min(0.1, raw / 1000); acc += raw; n++; if (calm) eased = true; if (acc > 500) { this.fps = (n * 1000) / acc; this.frameMs = acc / n; acc = 0; n = 0; this.adapt(now, eased); eased = false; } this.frame(dt, now); this.drawn++;
      if (this.meter) this.meter.end(performance.now() - now); if (calm && !this.restM.equals(this.rig.cam.matrixWorld)) this.stirred = now; /* what the camera follows has set off */
    };
    // Until the shaders are built, or WARM_MS at most, choose and fetch the first view's tiles but draw nothing: a frame drawn
    // sooner would stand still until its own were done.
    let warm = false; void Promise.race([Promise.all(this.warming), new Promise((ok) => setTimeout(ok, WARM_MS))]).then(() => { warm = true; });
    const wait = () => { if (warm) { last = performance.now(); loop(); return; } requestAnimationFrame(wait); if (!this.manual) { this.rig.update(0); this.see(); } }; wait();
  }
  /**
   * Every half second. The target is the display's own rhythm: below ~50 fps a frame straddles two refreshes and motion judders,
   * so resolution gives way first, in small steps, and the sharpening pass hides most of it. A whole tier goes only when that is
   * not enough. After a calm spell it tries one step back up, and remembers for a while if that did not hold.
   */
  private cap = 1; private capUntil = 0; private raisedAt = 0; private dire = 0;
  private adapt(now: number, eased = false) {
    if (this.meter) { const want = this.steering && this.auto; if (this.measured(now, eased) || want) return; }
    if (eased) return; /* frames were left out at rest: the time between them says nothing of the device */
    if (!this.auto || now < this.settle || this.city.pending > 6) return; const c = SETTINGS[this.tier], i = TIERS.indexOf(this.tier);
    const by = this.paced ? this.budget() / (1000 / 60) : 1; if (this.frameMs > 20 * by) { this.slow += this.frameMs > 45 * by ? 2 : 1; this.fast = 0; } else if (this.frameMs < 17.6 * by) { this.fast++; this.slow = Math.max(0, this.slow - 1); } else { this.slow = Math.max(0, this.slow - 1); this.fast = 0; }
    if (now > this.capUntil) this.cap = 1;
    if (this.slow >= 5) {
      this.slow = 0; if (now - this.raisedAt < 9000) { this.cap = this.scale - 0.1; this.capUntil = now + 180e3; }
      if (this.scale > c.minScale + 0.01) { this.scale = Math.max(c.minScale, this.scale - 0.1); this.settle = now + 1500; this.resize(); }
      else if (i > 0 && this.frameMs > 36 * by && ++this.dire >= 3) { this.dire = 0; this.ceiling = i - 1; this.apply(TIERS[i - 1]); }
    } else if (this.fast >= 24) {
      this.fast = 0; this.dire = 0; if (this.scale < Math.min(1, this.cap) - 0.01) { this.scale = Math.min(1, this.scale + 0.1); this.raisedAt = now; this.settle = now + 1500; this.resize(); } else if (this.scale >= 0.99 && i < this.ceiling) this.apply(TIERS[i + 1]);
    }
  }
  /** The same half second by measurement: how many refreshes a frame is given, then what to give up. True when it did something, or is waiting for figures. `eased`: frames were left out at rest, so the time between them says nothing. */
  private measured(now: number, eased: boolean): boolean {
    const m = this.meter!, v = this.rig.cam.matrixWorld; if (!this.viewM.equals(v)) { this.viewM.copy(v); this.viewN++; }
    if (now < this.settle || this.city.pending > 6) { m.clear(); return true; } const busy = this.frameMs > this.budget() * 1.15; if (now - m.at > (busy || m.gpu === null ? 400 : 1900)) m.ask(now);
    const gap = eased ? this.budget() : this.frameMs; if (this.share?.step(now, this.refresh.hz, gap, m.cpu, m.gpu, this.heat.hot)) { m.clear(); this.settle = now + 1000; return true; }
    if (!this.auto || !this.steering) return false;
    const c = SETTINGS[this.tier], i = TIERS.indexOf(this.tier), own = this.fullSize(), key = `${this.tier},${own}`; if (!this.steer) this.steer = new Steer([], { region: 0, trees: 0, reach: 0 });
    if (key !== this.steerAt) { this.steerAt = key; const s = this.msaa0 >= 0 ? this.msaa0 : c.samples > 2 && own > 3.3e6 ? 2 : c.samples; this.steer.reset(rungs(c.minScale, s, SHADOW_BY_TIER ? c.taps : 0), { region: REGION > 0 && 'merged' in this.city && this.city.meta?.tiles.r?.length ? 1 : 0, trees: 2, reach: i }); this.give(); return true; }
    if (this.guard) this.feel(now, m); const q = this.rig.pose.dist, wide = 2 * Math.tan((this.rig.cam.fov * Math.PI) / 360);
    const act = this.steer.step(now, { far: REGION > 0 && q * 1.4 > Region.from(wide), leafy: q < (2700 * this.city.quality) / wide, hot: this.heat.hot, frame: gap, cpu: m.cpu, gpu: m.gpu, tail: m.tail, budget: this.budget(), view: this.viewN, tier: i }); if (act) this.do(act, now, i); return true;
  }
  /** Give the heat guard its readings: the GPU's, for one view at one quality, and the loop's, once a second and only where the frame leaves room for it. */
  private feel(now: number, m: Meter) {
    if (m.gpu !== null && m.sampled !== this.gpuN) { this.gpuN = m.sampled; this.heat.add('gpu', `${this.viewN},${this.tier},${Object.values(this.steer!.at)},${this.every}`, m.gpu); }
    if (now - this.loopAt > 950 && m.cpu < this.budget() * 0.6) { this.loopAt = now; const ms = this.loop.time(); if (ms !== null) this.heat.add('cpu', String(Math.round((m.cpu / this.budget()) * 5)), ms); } this.heat.step(now);
  }
  private msaa0 = this.msaa; private tree0: [number, boolean] | null = null;
  /** pixels the scene has with nothing given up */ private fullSize() { const p = this.post, c = SETTINGS[this.tier]; return Math.round(Math.min(p.ow * p.oh, this.pxBudget ?? (this.maxPx > 0 ? this.maxPx * 1e6 : c.maxPx))); }
  private do(act: NonNullable<Act>, now: number, i: number) {
    this.meter!.clear(); if (act === 'tier up' || act === 'tier down') { this.apply(TIERS[i + (act === 'tier up' ? 1 : -1)]); return; } this.settle = now + 1500; this.give();
  }
  /** Put into effect what the controller has given up. */
  private give() {
    const s = this.steer!, r = s.ladder[s.at.rung], i = TIERS.indexOf(this.tier), c = SETTINGS[this.tier], far = SETTINGS[TIERS[Math.max(0, i - s.at.reach)]];
    const C = this.city, k = s.at.trees; this.tree0 ??= [C.treePx, C.treeShade]; C.treePx = k ? Math.max(this.tree0[0], k > 1 ? 40 : 24) : this.tree0[0]; C.treeShade = k > 0 || this.tree0[1]; if ('merged' in C) C.merged = !s.most.region || s.at.region > 0; this.sDirty = true;
    this.city.quality = far.city; this.post.reflOn = c.refl && far.refl; U.uShadowTaps.value = r.taps ? Math.min(r.taps, c.taps) : c.taps; this.msaa = r.samples ?? this.msaa0; this.scale = r.scale; this.resize();
  }
}
