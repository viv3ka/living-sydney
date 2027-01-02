/**
 * The figures people are drawn as up close (engine/figures.ts, engine/people-gl.ts), far nearer than the city's camera goes:
 * rows of walkers, children, runners, riders, scooters and riders pushing, each walking or riding on the spot with the
 * shaders the city draws them with. The lattice, which in the city says who stands where, is replaced by one that stands
 * them in rows. The city itself is not loaded.
 *
 * Open /figures-sheet.html on the dev server. Query: ?az=30 the eye's bearing off side-on, in degrees; ?tilt=10 its height;
 * ?t=1.25 a still at that second; ?slope=0.08 a hill; ?dark Melbourne's clothes; ?night=1 the lamps; ?zoom=1.5, about ?cx=0&cy=3 (metres from the middle). `sheet.at(seconds)` draws a still.
 */
import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './engine/env.ts';
import * as NOW from './engine/people-gl.ts';
import * as NOW_G from './engine/figures.ts';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => +(q.get(k) ?? d);
// ?before draws the figures as a copy of an older people-gl.ts and figures.ts in engine/_before/ has them, when there is one
const old = q.has('before') ? (import.meta as unknown as { glob: (p: string) => Record<string, () => Promise<unknown>> }).glob('./engine/_before/*.ts') : {};
const GLSL = (old['./engine/_before/people-gl.ts'] ? await old['./engine/_before/people-gl.ts']() : NOW) as typeof NOW;
const GEO = (old['./engine/_before/figures.ts'] ? await old['./engine/_before/figures.ts']() : NOW_G) as typeof NOW_G;

const COLS = Math.max(1, num('cols', 8)), DX = 1.9, DY = 2.5, ROWS = 6;
/** ?n=60000&cols=250 draws that many figures, in rows of 250, for `sheet.bench()` to time: enough to keep the graphics card busy, and
 *  small */
const N = Math.max(COLS * ROWS, num('n', 0)), ALL = Math.ceil(N / COLS);
/** rows: walkers, children, runners, bicycles, scooters, riders pushing, and round again; each going at its usual speed, a fraction of a
 *  stride apart */
const STAND = /* glsl */ `
uniform float uT, uSlope, uLit;
void lattice(float M){
  float c=mod(slot,${COLS}.), r0=floor(slot/${COLS}.), r=mod(r0,${ROWS}.);
  fKm=slot+1.; fS=7u; fOff=false; fKind=r<1.5?0.:r<2.5?1.:r<4.5?2.:3.; fVar=(r>.5&&r<1.5)||(r>3.5&&r<4.5)?1.:0.;
  float v=r<1.5?1.35:r<2.5?3.1:r<4.5?5.:1.2; fX=uT*v+slot*.37; fA=fX; fFade=1.; fLamp=uLit; ${GLSL.LATTICE.includes('fSl') ? 'fSl=fKind>1.5?uSlope:0.;' : ''}
  fD=vec3(1.,0.,0.); fL=vec3(0.,0.,-1.); fP=vec3((c-${((COLS - 1) / 2).toFixed(1)})*${DX},-(r0-${((ALL - 1) / 2).toFixed(1)})*${DY}-1.,0.);
  fH=fKind>1.5?(fVar>.5?1.85:1.72):(1.62+.22*hk(fKm,fS,6u))*(fKind<.5&&fVar>.5?.68:1.);
}`;
const body = GLSL.FIG_V.slice(GLSL.LATTICE.length),  vertex = COMMON_VERT + GLSL.LATTICE.replace('void lattice(', 'void latticeOfTiles(') + STAND + body;

const canvas = document.getElementById('c') as HTMLCanvasElement;
const r = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true }); r.setPixelRatio(devicePixelRatio); r.setClearColor(0xb9b4aa);
const night = q.has('night');
U.uShadowOn.value = 0; U.uCloud.value = 0; U.uHeightBox.value.set(-1e6, -1e6, 2e6, 2e6); U.uFogDen.value = 0; U.uLamps.value = night ? 1 : 0; U.uSunDir.value.set(0.35, 0.75, 0.55).normalize();
if (night) { U.uSunCol.value.set(0.05, 0.06, 0.1); U.uSkyCol.value.set(0.06, 0.07, 0.1); U.uGndCol.value.set(0.04, 0.04, 0.04); r.setClearColor(0x14161a); }
const mine = { uT: { value: 0 }, uLit: { value: night ? 1 : 0 }, uSlope: { value: num('slope', 0) }, uA2C: { value: 0 }, uNear: { value: new THREE.Vector2(1e6, 0) }, uNearEye: { value: new THREE.Vector3() }, uShow: { value: new THREE.Vector2(1, 1) },
  uData: { value: null }, uDyn: { value: null }, uOff: { value: new THREE.Vector2() }, uPT: { value: 0 }, uSince: { value: 0 }, uGroup: { value: 0 }, uFar: { value: 1e6 }, uLv: { value: new THREE.Vector4() } };
const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(), meshes: THREE.Mesh[] = [];
for (const [geo, rider] of [[GEO.walkerGeometry(THREE), false], [GEO.riderGeometry(THREE), true]] as const) {
  const g = new THREE.InstancedBufferGeometry(); for (const k of Object.keys(geo.attributes)) g.setAttribute(k, geo.getAttribute(k)); g.setIndex(geo.getIndex());
  const slots = Float32Array.from({ length: N }, (_, i) => i).filter((i) => (Math.floor(i / COLS) % ROWS >= 3) === rider);
  g.setAttribute('slot', new THREE.InstancedBufferAttribute(slots, 1)); g.instanceCount = slots.length;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...U, ...mine }, vertexShader: vertex, fragmentShader: COMMON_FRAG + GLSL.FIG_F, defines: { STRIDE: 1, NEAR: 1, ...(rider ? { RIDER: 1 } : {}), ...(q.has('dark') ? { DARK: 1 } : {}) } }));
  m.frustumCulled = false; scene.add(m); meshes.push(m);
}
function draw(t: number) {
  const w = innerWidth, h = innerHeight, half = (ALL * DY) / 2 / num('zoom', 1) + 0.3, az = (num('az', 0) * Math.PI) / 180, tilt = (num('tilt', 0) * Math.PI) / 180;
  if (canvas.width !== Math.floor(w * devicePixelRatio) || canvas.height !== Math.floor(h * devicePixelRatio)) r.setSize(w, h, false); cam.left = (-half * w) / h; cam.right = (half * w) / h; cam.top = half; cam.bottom = -half; cam.near = -100; cam.far = 100;
  cam.position.set(Math.sin(az) * Math.cos(tilt), Math.sin(tilt), Math.cos(az) * Math.cos(tilt)).multiplyScalar(10); cam.up.set(0, 1, 0); cam.lookAt(0, 0, 0); const c = new THREE.Vector3(num('cx', 0), num('cy', 0), 0); cam.position.add(c); cam.updateProjectionMatrix();
  mine.uT.value = t; U.uPx.value = (2 * half) / (h * devicePixelRatio); r.render(scene, cam);
}
const still = q.get('t');
if (still !== null) draw(+still); else { const loop = (ms: number) => { draw(ms / 1000); requestAnimationFrame(loop); }; requestAnimationFrame(loop); }
addEventListener('resize', () => draw(+(still ?? performance.now() / 1000)));
/** Milliseconds a frame of the walkers alone and of the riders alone takes, drawn `draws` times back to back and waited for
 *  once (the least of `reps` goes): what the figures cost a graphics card that is kept busy, as a city keeps it. The `Vertex`
 *  pair is the same with nothing rasterised: the vertex shader's share. Compare two versions at one window size, with
 *  ?n=60000&cols=250. A timer query (EXT_disjoint_timer_query_webgl2) is no use for this: on a card left idle between frames
 *  it reads the wait as well as the work, and made a slow shader out of a fast one and the reverse. */
async function bench(draws = 150, reps = 4) {
  const gl = r.getContext() as WebGL2RenderingContext, px = new Uint8Array(4), out: Record<string, number> = {};
  const wait = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  for (const [name, on, bare] of [['walkers', [true, false], false], ['riders', [false, true], false], ['walkersVertex', [true, false], true], ['ridersVertex', [false, true], true]] as const) {
    meshes.forEach((m, i) => { m.visible = on[i]; }); const ms: number[] = [];
    for (let k = 0; k <= reps; k++) {
      draw(0); wait(); const t0 = performance.now();
      if (bare) gl.enable(gl.RASTERIZER_DISCARD); for (let f = 0; f < draws; f++) draw(f / 60); gl.disable(gl.RASTERIZER_DISCARD);
      draw(0); wait(); if (k) ms.push((performance.now() - t0) / (draws + 1)); await new Promise((ok) => setTimeout(ok, 20));
    }
    out[name] = +Math.min(...ms).toFixed(3);
  }
  meshes.forEach((m) => { m.visible = true; }); return out;
}
(window as unknown as { sheet: unknown }).sheet = { at: draw, bench, vertices: [GEO.walkerGeometry(THREE), GEO.riderGeometry(THREE)].map((g) => g.getAttribute('fig').count) };
