/**
 * Prototypes of the people (engine/folk/): open /folk.html on the dev server. Three views: the cast standing and walking; one of
 * them going from arm's length to a few pixels tall, with the mesh enlarged beside them; and a street of them to walk about in.
 *
 * Query, for stills: ?view=cast|together|wheels|face|far|street, ?t=1.5 the second, ?az=30 the eye's bearing, ?tilt=8, ?zoom=1, ?dist=12 metres (far),
 * ?wire, ?dark Melbourne's clothes, ?level=3 one level only, ?bare no controls, ?n=4000 people in the street, ?who=2 one of the
 * cast, ?pose=walk|stand, ?place=centre|shops|park|homes, ?hour=8.5, ?weekend, ?centre=1|0 the
 * council area's people or the suburbs', ?access=0..1 how easy the street is on wheels (street).
 */
import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './engine/env.ts';
import { CAST } from './engine/folk/people.ts';
import { LEVELS, MODELS, TRIS, buffersOf, levelAt, model, thingAt, uniformsOf } from './engine/folk/models.ts';
import { FOLK_F, FOLK_V, POSE, SKIN_SEEN, bodyOf, skinAt } from './engine/folk/folk-gl.ts';
import { Poses } from './engine/folk/poses.ts';
import { busyAt, outAt, pack, party, type Face, type Scene } from './engine/folk/mix.ts';

const q = new URLSearchParams(location.search), num = (k: string, d: number) => +(q.get(k) ?? d), $ = (s: string) => document.querySelector(s) as HTMLElement;
const PX = num('px', 0.55), t0 = performance.now(), cast = Array.from({ length: MODELS }, (_, i) => model(i, PX)), built = performance.now() - t0, bands = cast.map((m) => m.bands);
const canvas = $('#c') as HTMLCanvasElement, r = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true }), dpr = Math.min(2, devicePixelRatio); r.setPixelRatio(dpr); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.info.autoReset = false;
U.uShadowOn.value = 0; U.uCloud.value = 0; U.uHeightBox.value.set(-1e6, -1e6, 2e6, 2e6); U.uFogDen.value = 0; U.uHaze.value = 0; U.uLamps.value = 0; U.uSunDir.value.set(0.45, 0.72, 0.53).normalize(); U.uSunCol.value.set(0.92, 0.85, 0.74); U.uSkyCol.value.set(0.36, 0.4, 0.46); U.uGndCol.value.set(0.26, 0.24, 0.21);
/** as post.ts finishes a picture, near enough */
const TONE = /* glsl */ `vec3 finish(vec3 c){ c*=.86; c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); return pow(c,vec3(1./2.2)); }`;
const finish = (f: string) => f.replace(/void main\(\)\{/, `${TONE}\nvoid main(){`).replace(/\}\s*$/, ' gl_FragColor.rgb=finish(gl_FragColor.rgb); }');
const ROOM = Math.max(num('n', 2600), 2600) + 64, poses = new Poses(THREE, ROOM, MODELS * LEVELS, r.getContext().getExtension('EXT_color_buffer_float') && !q.has('half') ? 'whole' : 'half');
const mine = { uT: { value: 0 }, ...poses.uniforms, uPpm: { value: 1 }, uEye: { value: new THREE.Vector3() }, uWire: { value: 0 }, uMute: { value: 0 } };
interface Part { m: THREE.Mesh; g: THREE.InstancedBufferGeometry; lines: THREE.LineSegments; c: number; l: number; uFirst: { value: number } }
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 0.05, 2000), parts: Part[] = [];
for (let c = 0; c < cast.length; c++) cast[c].levels.forEach((L, l) => {
  const uFirst = { value: 0 }, g = buffersOf(THREE, L), uniforms = { ...U, ...mine, uFirst, ...uniformsOf(THREE, c, bands[c][l], l === cast[c].levels.length - 1) };
  const mat = (wire: number) => new THREE.ShaderMaterial({ uniforms: { ...uniforms, uWire: { value: wire } }, vertexShader: COMMON_VERT + FOLK_V, fragmentShader: COMMON_FRAG + finish(FOLK_F), defines: q.has('dark') ? { DARK: 1 } : {}, side: THREE.DoubleSide, polygonOffset: !wire, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const m = new THREE.Mesh(g, mat(0)); m.frustumCulled = false; scene.add(m);
  const gl = new THREE.InstancedBufferGeometry(); for (const n of Object.keys(g.attributes)) gl.setAttribute(n, g.getAttribute(n)); const e: number[] = []; for (let i = 0; i < L.index.length; i += 3) for (let j = 0; j < 3; j++) e.push(L.index[i + j], L.index[i + ((j + 1) % 3)]); gl.setIndex(e); gl.instanceCount = 0;
  const lines = new THREE.LineSegments(gl, mat(2)); lines.frustumCulled = false; lines.visible = false; scene.add(lines);
  parts.push({ m, g, lines, c, l, uFirst });
});
const BODY = CAST.map(bodyOf);
/** everybody put in the table: each mesh told its run of it */
const placed = () => { poses.sort(); for (const p of parts) { const m = p.c * LEVELS + p.l, n = poses.count[m]; p.uFirst.value = poses.first[m]; p.m.visible = n > 0; p.g.instanceCount = (p.lines.geometry as THREE.InstancedBufferGeometry).instanceCount = n; } return parts; };

// --- the people to draw ------------------------------------------------------------------------------------------------------
interface One { /** what they wear over the rest */ worn?: 'kaffiyeh'; /** for a bicycle, which of the cast rides it */ by?: number; c: number; x: number; z: number; way: number; who: [number, number, number]; pose: number; face?: number; v: number; s: number; y?: number; len?: number }
const hash = (a: number, b: number) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const look = (i: number): [number, number, number] => [hash(i, 1), hash(i, 2), hash(i, 3)];
let dark = q.has('dark'), bare = q.has('alone'), people: One[] = [], view = q.get('view') ?? 'cast', wire = q.has('wire'), only = num('level', -1), shadows: THREE.InstancedMesh, far = num('dist', 5.5), who = num('who', 0), moving = (q.get('pose') ?? 'walk') === 'walk';
/** the cast where each is shown alone: an outfit, a skin (its angle), hair (mix.ts's eight), a lean, a temper, and a face that is theirs */
type Suit = [fit: number, skin: number, hair: number, lean: number, mood: number, face?: Partial<Face>];
const SUITS: Suit[] = [[0, 27, 4, 0.6, 0], [1, 8, 1, 0.55, 1], [5, -8, 0, 0.6, 1], [2, 24, 6, 0.2, 2, { age: 2 }], [6, -36, 0, 0.7, 1], [10, 9, 0, 0.2, 1], [11, 20, 0, 0.6, 0, { fold: 3 }], [3, 14, 3, 0.9, 0], [8, 22, 0, 0.2, 0, { fold: 2 }], [9, -25, 0, 0.9, 2], [4, 0, 0, 0.7, 1], [6, 18, 2, 0.6, 1], [7, -46, 0, 0.2, 0], [3, 33, 5, 0.9, 2, { pale: true }], [9, 4, 1, 0.3, 1, { age: 2 }], [1, 16, 0, 0.7, 0, { fold: 3 }],
  [2, -30, 0, 0.3, 1], [9, 3, 1, 0.5, 0, { age: 2 }], [5, 19, 0, 0.4, 0, { fold: 3 }], [4, 12, 2, 0.6, 2], [10, 25, 7, 0.4, 0], [8, 17, 6, 0.7, 1, { fold: 2 }], [9, 22, 7, 0.3, 1, { pale: true }], [5, -5, 7, 0.8, 1],
  [8, 12, 0, 0.3, 1, { fold: 3, lanyard: true }], [9, -6, 0, 0.5, 1, { lanyard: true }], [5, 27, 7, 0.6, 1], [0, 20, 2, 0.7, 0], [6, 10, 6, 0.4, 1, { age: 2 }], [4, -22, 0, 0.5, 1], [9, 22, 3, 0.4, 0], [1, 26, 7, 0.3, 1], [7, 4, 6, 0.6, 1],
  [5, 14, 1, 0.4, 0], [9, 24, 3, 0.5, 1], [1, 12, 2, 0.5, 2], [3, 22, 4, 0.6, 2], [10, 20, 6, 0.4, 1, { age: 2 }], [7, -20, 0, 0.3, 0]];
const SUIT = SUITS.map(([fit, ita, , lean, mood], i): [number, number, number] => {
  const f = (x: number) => x - Math.floor(x), skin = skinAt(ita); let best: [number, number, number] = [0.5, 0.5, skin], least = 1e9; // numbers that dress a person so
  for (let n = 1; n < 6000; n++) { const a = f(n * 0.754877666 + i * 0.1), b = f(n * 0.569840291 + i * 0.3), m = f(a * 13.7), e = (Math.floor(f(a * 7.3) * 12) === fit ? 0 : 9) + Math.abs(a - lean) * 0.3 + ((m < 0.45 ? 0 : m < 0.8 ? 1 : 2) === mood ? 0 : 1); if (e < least) { least = e; best = [a, b, skin]; } } return best; });
const FACE = SUITS.map(([, , hair, , , f], i) => pack({ hair, fold: 0, jaw: Math.floor(hash(i, 31) * 8), nose: 1, age: CAST[i].old ? 3 : CAST[i].child ? 0 : 1, pale: false, ...f }));
const STANDS = [POSE.hip, POSE.phone, POSE.pockets, POSE.crossed, POSE.folded, POSE.behind, POSE.wide, POSE.slouch, POSE.texting, POSE.strap];
const idle: number[] = [POSE.hip, POSE.pockets, POSE.strap, POSE.folded, POSE.crossed, POSE.strap, POSE.slouch, POSE.wide, POSE.folded, POSE.wide, POSE.behind, POSE.slouch, POSE.texting, POSE.hip, POSE.phone, POSE.crossed, POSE.slouch, POSE.folded, POSE.texting, POSE.wide, POSE.pockets, POSE.strap, POSE.behind, POSE.hip, POSE.strap, POSE.phone, POSE.push, POSE.sit, POSE.sit, POSE.push, POSE.push, POSE.behind, POSE.pockets, POSE.hip, POSE.pockets, POSE.wide, POSE.hip, POSE.folded, POSE.texting];
const pace = (k: (typeof CAST)[number], u = 0.45) => (k.runner ? 2.6 + 0.6 * u : k.child ? 0.95 : k.stick ? 0.62 : k.aid ? { frame: 0.55, pram: 1.15, chair: 1.05, power: 1.3 }[k.aid] : k.old ? 0.78 + 0.22 * u : 1.08 + 0.28 * u);
/** how somebody of the cast goes along */
const gait = (k: (typeof CAST)[number]) => (k.runner ? POSE.run : k.aid === 'chair' || k.aid === 'power' ? POSE.sit : k.aid ? POSE.push : POSE.walk);
function cast_() { people = []; const row = Math.ceil(CAST.length / 2); CAST.forEach((_, i) => { const x = ((i % row) - (row - 1) / 2) * 1.02, z = i < row ? 0.9 : -1.9; people.push({ c: i, x: x + (i < row ? 0 : 0.5), z, way: Math.PI / 2, who: SUIT[i], face: FACE[i], pose: idle[i], v: 0, s: 0 }); }); }
/** where and when the street is (mix.ts) */
const scene_: Scene = { city: q.has('dark') ? 'melbourne' : 'sydney', centre: num('centre', 1), place: { [(q.get('place') ?? 'centre') as 'centre']: 1 }, weekend: q.has('weekend'), hour: num('hour', 8.5), access: num('access', 0.8) };
let tally: Record<string, number> = {};
function street() {
  const n = Math.round(num('n', 900) * Math.max(0.05, busyAt(scene_))); people = []; tally = {}; const salt = 1000 * ['centre', 'shops', 'park', 'homes'].indexOf(Object.keys(scene_.place)[0]) + 5000 * +scene_.weekend;
  for (let i = 0; people.length < n; i++) {
    const P = party(scene_, (k) => hash(i + 0.37 + salt, k)), x = (hash(i, 6) - 0.5) * 260, side = hash(i, 4) < 0.5 ? -1 : 1, left = hash(i, 5) < 0.5, h7 = hash(i, 7), v = Math.min(...P.map(({ c, who: w, kind }) => pace(CAST[c], w[1]) * (kind === 'worker' ? 1.14 : 1)));
    const k0 = CAST[P[0].c], still = P.length < 2 && !k0.runner && k0.aid !== 'pram' && hash(i, 8) < (P[0].kind === 'worker' ? 0.1 : 0.2), z0 = side * (still ? 7.4 + h7 * 0.9 : 4.4 + h7 * 2.6), way = left ? 0 : Math.PI, s = hash(i, 13) * 9;
    P.forEach(({ c, who: w, face, hand, kind, worn }, j) => {
      const k = CAST[c], at = Math.floor(hash(i, 12) * (k.bag === 'tote' ? 10 : 9)), out = j ? 0.5 + 0.45 * (j - 1) : 0; tally[kind] = (tally[kind] ?? 0) + 1; if (k.aid && k.aid !== 'pram') tally[k.aid] = (tally[k.aid] ?? 0) + 1; if (k.stick) tally.stick = (tally.stick ?? 0) + 1;
      people.push({ c, worn, x: x - (j > 1 ? 0.25 : 0), z: z0 + (way ? 1 : -1) * out, way: still ? (side > 0 ? -1 : 1) * -Math.PI / 2 + (hash(i, 11) - 0.5) * 2.4 : way, who: w, face, pose: k.aid || !still ? (hand && P.length > 1 ? POSE.hand : gait(k)) : k.old ? [POSE.pockets, POSE.behind, POSE.strap, POSE.hip][at % (k.bag === 'tote' ? 4 : 2)] : STANDS[at], v: still ? 0 : v, s: s + j * 0.4, len: 260 });
    });
  }
}
/** those who go about together, and those on wheels, walking on the spot */
function together() {
  people = []; const at = (c: number, x: number, z: number, pose: number, u?: [number, number, number], f?: Partial<Face>) => people.push({ c, x, z, way: 0, who: u ?? SUIT[c], face: pack({ hair: SUITS[c][2], fold: 0, jaw: 3, nose: 1, age: CAST[c].old ? 3 : CAST[c].child ? 0 : 1, pale: false, ...SUITS[c][5], ...f }), pose, v: pose === POSE.push ? 0.8 : pose === POSE.sit ? 1 : 0.85, s: c * 0.37 });
  at(4, -3.6, 0, POSE.hand); at(11, -3.6, -0.5, POSE.hand, [SUIT[11][0], 0.35, skinAt(-30)], { hair: 0 }); at(20, -1.9, 0, POSE.hand); at(10, -1.9, -0.5, POSE.hand, [SUIT[10][0], 0.8, skinAt(20)], { hair: 3 }); at(21, -0.5, 0, POSE.hand); at(11, -0.5, -0.5, POSE.hand, [0.3, 0.1, skinAt(16)], { hair: 1, fold: 3 });
  people.push({ c: 18, worn: 'kaffiyeh', x: 7.1, z: 0, way: 0, who: SUIT[18], face: FACE[18], pose: POSE.walk, v: 1.2, s: 0.4 }, { c: 3, worn: 'kaffiyeh', x: 8.3, z: 0, way: 0, who: [SUIT[3][0], 0.512, SUIT[3][2]], face: FACE[3], pose: POSE.walk, v: 1.2, s: 0 });
  at(30, 0.9, 0, POSE.push); at(27, 3.1, 0, POSE.sit); at(28, 4.4, 0, POSE.sit); at(26, 5.6, 0, POSE.push);
}
/** on wheels, and sitting: two bicycles, a scooter, somebody walking a bicycle, three on a bench and three at a table */
const seats_ = new THREE.Group(); { const box = (w: number, h: number, d: number, x: number, y: number, z: number, c: number) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: new THREE.Color().setHex(c, THREE.LinearSRGBColorSpace) })); m.position.set(x, y, z); seats_.add(m); };
  box(0.44, 0.05, 2, 1.2, 0.43, 0, 0xa98a63); box(0.04, 0.3, 2, 1.0, 0.72, 0, 0x9c7f5b); box(0.68, 0.035, 0.68, 4.6, 0.727, 0, 0xc9c4b8); box(0.06, 0.7, 0.06, 4.6, 0.36, 0, 0x4a4b4e); for (const [x, z] of [[3.92, 0], [5.28, 0], [4.6, -0.68]]) box(0.4, 0.04, 0.4, x, 0.44, z, 0x6a5038); scene.add(seats_); }
function wheels() {
  people = []; const put = (c: number, x: number, z: number, way: number, pose: number, v = 0, by = c, u: [number, number, number] = SUIT[by], s = 0) => people.push({ c, by, x, z, way, who: u, face: FACE[by], pose, v, s });
  const on = (who: number, kind: 'road' | 'town' | 'scooter', pose: number, x: number, z: number, v: number) => { put(thingAt(kind), x, z, 0, POSE.road, v, who); put(who, x, z, 0, pose, v); };
  on(35, 'road', POSE.road, -7.4, 0, 6); on(33, 'town', POSE.town, -5.2, 0, 4); on(38, 'scooter', POSE.scoot, -3.2, 0, 4); put(thingAt('town'), -1.3, 0, 0, POSE.road, 1.1, 34); put(34, -1.3, -0.46, 0, POSE.lead, 1.1);
  put(0, 1.2, 0.6, 0, POSE.bench, 0, 0, [0.52, 0.61, SUIT[0][2]]); put(20, 1.2, 0, 0, POSE.bench, 0, 20, [0.13, 0.13, SUIT[20][2]]); put(8, 1.2, -0.6, 0, POSE.bench, 0, 8, [0.66, 0.82, SUIT[8][2]]);
  put(4, 3.92, 0, 0, POSE.table); put(15, 5.28, 0, Math.PI, POSE.table, 0, 15, [0.3, 0.42, SUIT[15][2]]); put(14, 4.6, -0.68, -Math.PI / 2 + Math.PI, POSE.table);
}
function one() { const k = CAST[who]; people = [{ c: who, x: 0, z: 0, way: 0, who: SUIT[who], face: FACE[who], pose: moving ? gait(k) : idle[who], v: moving ? pace(k) : 0, s: 0 }]; }

const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.ShaderMaterial({ uniforms: { uStreet: { value: 0 } }, vertexShader: 'varying vec3 w; void main(){ w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }', fragmentShader: `varying vec3 w; uniform float uStreet; void main(){ vec3 c=vec3(.78,.765,.72); float d=distance(w.xz,cameraPosition.xz); if(uStreet>.5){ float a=abs(w.z); c=a<3.6?vec3(.47,.475,.48):a<3.8?vec3(.72,.71,.68):a<8.6?vec3(.75,.735,.69):vec3(.78,.765,.72); vec2 g=abs(fract(w.xz/1.2)-.5); if(a>3.8&&a<8.6) c-=.035*smoothstep(.485,.5,max(g.x,g.y))*smoothstep(40.,5.,d); if(a<.06&&fract(w.x/6.)<.5) c=vec3(.85); } gl_FragColor=vec4(mix(c,vec3(.812,.8,.76),smoothstep(30.,140.,d)),1.); }` })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
// a shadow from each: the shape of a person lying on the ground, toward where the sun is not
{ const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); shadows = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; void main(){ vec2 q=v-.5; float d=max(length(q*vec2(7.,2.05)+vec2(0.,-.12))-.78, -1.), h=length((q-vec2(0.,-.0))*vec2(2.4,7.)+vec2(0.,-3.1))-.0; float a=1.-smoothstep(-.35,.12,d); gl_FragColor=vec4(.1,.1,.16,a*.34); }' }), ROOM); shadows.frustumCulled = false; scene.add(shadows); }

let az = num('az', 24), tilt = num('tilt', 4), zoom = num('zoom', 1), cx = num('cx', 0), cy = num('cy', 0.9), cz = 0; const stats = { tris: 0, n: 0, by: [] as number[] };
const M = new THREE.Matrix4(), V = new THREE.Vector3();
function draw(t: number) {
  const w = innerWidth, h = innerHeight; r.setSize(w, h, false); cam.aspect = w / h; mine.uT.value = t; r.info.reset();
  const A = (az * Math.PI) / 180, E = (tilt * Math.PI) / 180, put = (d: number, x: number, y: number, z: number) => { cam.position.set(x + Math.sin(A) * Math.cos(E) * d, y + Math.sin(E) * d, z + Math.cos(A) * Math.cos(E) * d); cam.up.set(0, 1, 0); cam.lookAt(x, y, z); };
  if (view !== 'far') cam.clearViewOffset();
  if (view === 'cast') { cam.fov = 18; const wide = (CAST.length / 2 + 1.6) / 2 / Math.tan((cam.fov * Math.PI) / 360) / cam.aspect; put(wide / zoom, cx, cy + (zoom < 1.5 ? 0.1 : 0), -0.6 * +(zoom < 1.5)); }
  else if (view === 'together') { cam.fov = 18; put(14.6 / 2 / Math.tan((cam.fov * Math.PI) / 360) / cam.aspect / zoom, cx + 2.2, cy, 0); }
  else if (view === 'wheels') { cam.fov = 18; put(15 / 2 / Math.tan((cam.fov * Math.PI) / 360) / cam.aspect / zoom, cx - 1, cy, 0); }
  else if (view === 'far') { cam.fov = 30; put(far, 0, 0.88, 0); if (w < 760 && !bare) cam.setViewOffset(w, h, 0, h * 0.2, w, h); else if (!bare) cam.setViewOffset(w, h, w * 0.1, -h * 0.06, w, h); else cam.clearViewOffset(); }
  else if (view === 'face') { cam.fov = 20; const k = CAST[who]; put(num('dist', 1.55) / zoom / Math.min(1, cam.aspect * 1.25), 0, (k.child ? 1.06 : k.man ? 1.6 : 1.47) + num('cy', 0), 0); }
  else { cam.fov = 42; put(num('dist', 9) / zoom, cx, 1.25, 2 + cz); }
  cam.updateProjectionMatrix(); cam.updateMatrixWorld(); mine.uEye.value.copy(cam.position); const perM = (h * dpr) / 2 / Math.tan((cam.fov * Math.PI) / 360); mine.uPpm.value = perM;
  seats_.visible = view === 'wheels'; (ground.material as THREE.ShaderMaterial).uniforms.uStreet.value = view === 'street' ? 1 : 0; r.setClearColor(new THREE.Color().setRGB(.812, .8, .76, THREE.LinearSRGBColorSpace));
  poses.clear(); let s = 0; stats.tris = 0; stats.by = TRIS.map(() => 0).concat(0); const F = new THREE.Frustum().setFromProjectionMatrix(M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)), B = new THREE.Sphere(new THREE.Vector3(), 1.3), sun = U.uSunDir.value, sl = 1.75 * Math.hypot(sun.x, sun.z) / sun.y;
  for (const o of people) {
    const d = o.v * t * (o.len ? 1 : 0), L = o.len ?? 1, x = o.len ? ((((o.x + Math.cos(o.way) * d + L / 2) % L) + L) % L) - L / 2 : o.x; B.center.set(x, 0.9, o.z); if (!F.intersectsSphere(B)) continue;
    const ppm = perM / Math.max(cam.position.distanceTo(V.set(x, 1, o.z)), 0.1), l = only >= 0 ? Math.min(only, TRIS.length) : levelAt(cast[o.c], ppm);
    if (!poses.add(o.c * LEVELS + l, x, o.z, o.way, 0, o.who, o.pose, o.face ?? 0, 1, 0, o.s, o.v, BODY[o.by ?? o.c])) break;
    if (o.worn) { const w = thingAt(o.worn); poses.add(w * LEVELS + (only >= 0 ? Math.min(only, TRIS.length) : levelAt(cast[w], ppm)), x, o.z, o.way, 0, o.who, o.pose, o.face ?? 0, 1, 0, o.s, o.v, BODY[o.by ?? o.c]); }
    stats.by[l]++; stats.tris += cast[o.c].levels[l].tris;
    M.makeRotationY(Math.atan2(-sun.x, -sun.z) ); M.scale(V.set(0.95, 1, sl)); M.setPosition(x - sun.x / Math.hypot(sun.x, sun.z) * sl * 0.44, 0.004, o.z - sun.z / Math.hypot(sun.x, sun.z) * sl * 0.44); shadows.setMatrixAt(s++, M);
  }
  shadows.count = s; shadows.instanceMatrix.needsUpdate = true; stats.n = s;
  for (const p of placed()) { p.lines.visible = wire && p.g.instanceCount > 0; const u = (p.m.material as THREE.ShaderMaterial).uniforms.uBand.value as THREE.Vector3; u.z = only >= 0 || p.l === TRIS.length ? 1 : 0; (p.lines.material as THREE.ShaderMaterial).uniforms.uBand.value = u; }
  r.setScissorTest(false); poses.render(r, t); r.setViewport(0, 0, w, h); r.render(scene, cam);
  if (view === 'far' && !bare) { // the same mesh, enlarged: what is drawn at this distance, level and slide and all
    const thin = w < 760, H = thin ? h * 0.42 : h * 0.86, W = thin ? w : Math.min(w * 0.42, h * 0.62), x0 = thin ? 0 : w - W - 20, y0 = thin ? 0 : h * 0.07, c2 = cam.clone(); c2.clearViewOffset(); c2.aspect = W / H; c2.fov = (Math.atan(2.02 / 2 / far) * 360) / Math.PI; c2.position.sub(V.set(0, 0.88, 0)).add(V.set(0, 0.9, 0)); c2.updateProjectionMatrix();
    for (const p of parts) p.lines.visible = p.g.instanceCount > 0; r.setScissorTest(true); r.setScissor(x0, y0, W, H); r.setViewport(x0, y0, W, H); r.render(scene, c2); r.setScissorTest(false);
  }
}
const choose = (v: string) => { view = v; zoom = v === 'cast' ? num('zoom', 1) : num('zoom', 1); ({ cast: cast_, together, wheels, far: one, face: () => { moving = false; one(); }, street } as Record<string, () => void>)[v](); $('#far').style.display = v === 'far' ? '' : 'none'; az = q.has('az') ? num('az', 0) : v === 'far' ? 35 : v === 'face' ? 62 : v === 'street' ? 62 : v === 'together' ? 28 : v === 'wheels' ? 22 : 12; tilt = q.has('tilt') ? num('tilt', 0) : 4; panel(); };
function panel() {
  const btn = (host: string, name: string, on: boolean, f: () => void) => { const b = document.createElement('button'); b.textContent = name; b.setAttribute('aria-pressed', String(on)); b.onclick = f; $(host).append(b); };
  $('#views').replaceChildren(); $('#opts').replaceChildren();
  for (const [v, n] of [['cast', 'The cast'], ['together', 'Together'], ['wheels', 'Riding and sitting'], ['face', 'Faces'], ['far', 'Near to far'], ['street', 'A street']]) btn('#views', n, view === v, () => choose(v));
  btn('#opts', dark ? 'Melbourne' : 'Sydney', false, () => { dark = !dark; scene_.city = dark ? 'melbourne' : 'sydney'; for (const p of parts) { const m = p.m.material as THREE.ShaderMaterial; m.defines = dark ? { DARK: 1 } : {}; m.needsUpdate = true; } if (view === 'street') street(); panel(); });
  $('#when').style.display = view === 'street' ? '' : 'none';
  if (view === 'street') {
    const at = Object.keys(scene_.place)[0], again = () => { street(); panel(); };
    for (const [k, n] of [['centre', 'Near offices'], ['shops', 'Shops'], ['park', 'A park'], ['homes', 'Among homes']] as const) btn('#opts', n, at === k, () => { scene_.place = { [k]: 1 }; if (k === 'centre') scene_.centre = 1; again(); });
    btn('#opts', scene_.centre ? 'Inner city' : 'Suburbs', false, () => { scene_.centre = 1 - scene_.centre; if (!scene_.centre && at === 'centre') scene_.place = { homes: 1 }; again(); });
    btn('#opts', scene_.weekend ? 'Weekend' : 'Weekday', false, () => { scene_.weekend = !scene_.weekend; again(); });
    btn('#opts', scene_.access > 0.5 ? 'Level, with ramps' : 'Steps and hills', false, () => { scene_.access = scene_.access > 0.5 ? 0.1 : 1; again(); });
  }
  btn('#opts', 'Show the mesh', wire, () => { wire = !wire; panel(); });
  if (view === 'face') btn('#opts', 'Next person', false, () => { who = (who + 1) % CAST.length; choose('face'); });
  if (view === 'far') { btn('#opts', moving ? 'Walking' : 'Standing', false, () => { moving = !moving; one(); panel(); }); btn('#opts', 'Next person', false, () => { who = (who + 1) % CAST.length; one(); panel(); }); }
}
const clock = $('#hour') as HTMLInputElement; clock.value = String(scene_.hour); clock.oninput = () => { scene_.hour = +clock.value; street(); };
const slider = $('#dist') as HTMLInputElement; slider.value = String(Math.log(far / 3.6) / Math.log(90)); slider.oninput = () => { far = 3.6 * 90 ** +slider.value; };
canvas.onpointerdown = (e) => { canvas.setPointerCapture(e.pointerId); let x = e.clientX, y = e.clientY; canvas.onpointermove = (m) => { az -= (m.clientX - x) * 0.3; tilt = Math.max(-2, Math.min(80, tilt + (m.clientY - y) * 0.25)); x = m.clientX; y = m.clientY; }; canvas.onpointerup = () => { canvas.onpointermove = null; }; };
canvas.addEventListener('wheel', (e) => { e.preventDefault(); if (view === 'far') { far = Math.min(324, Math.max(1.5, far * Math.exp(e.deltaY * 0.001))); slider.value = String(Math.log(far / 3.6) / Math.log(90)); } else zoom = Math.min(12, Math.max(0.05, zoom * Math.exp(-e.deltaY * 0.001))); }, { passive: false });
if (q.has('bare')) $('#ui').className = 'bare';
choose(view);
/** who is on foot, in tenths of the street, for the panel */
const told = () => { const o = outAt(scene_), L: [string, number][] = [['at work', o.worker], ['children', o.childWith + o.childAlone], ['minding them', o.parent + o.grandparent], ['15 to 24', o.youth], ['25 to 44', o.adult], ['45 to 64', o.middle], ['65 and over', o.old]]; return 'Out now: ' + L.map(([n, v]) => `${Math.round(v)}% ${n}`).join(', '); };
const note = () => { const L = stats.by.map((n, i) => (n ? i : -1)).filter((i) => i >= 0); $('#note').textContent = view === 'far' ? `${CAST[who].name}\n${far.toFixed(1)} m away, ${Math.round((1.72 * mine.uPpm.value) / far)} pixels tall\n${stats.tris.toLocaleString()} triangles, level ${L[0] + 1} of ${TRIS.length + 1}` : `${view === 'face' ? CAST[who].name : stats.n.toLocaleString() + ' people'}, ${stats.tris.toLocaleString()} triangles${view === 'street' ? `\n${Math.floor(scene_.hour)}:${String(Math.round((scene_.hour % 1) * 60)).padStart(2, '0')}. ${told()}` : ''}`; };
const still = q.get('t'); if (still !== null) { draw(+still); note(); } else { const loop = (ms: number) => { draw(ms / 1000); note(); requestAnimationFrame(loop); }; requestAnimationFrame(loop); }
/** Pixels of the one person shown near to far, as bytes, at a distance; `l` one level alone, `snap` levels without the slide. */
function pixels(d: number, l = -1) { const w = canvas.width, h = canvas.height, gl = r.getContext() as WebGL2RenderingContext; far = d; only = l; const inset = view; view = 'far'; bare = true; draw(num('t', 0.4)); bare = false; view = inset; only = -1; const H = Math.min(h, Math.ceil((2.1 * mine.uPpm.value) / d)) & ~1, W = Math.min(w, Math.ceil(H * 0.8)) & ~1, px = new Uint8Array(W * H * 4); gl.readPixels((w - W) / 2, (h - H) / 2, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return { px, W, H }; }
function differ(a: Uint8Array, b: Uint8Array) { let n = 0, most = 0, sum = 0; for (let i = 0; i < a.length; i += 4) { const d = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])); if (d > 12) n++; most = Math.max(most, d); sum += d; } return { n, most, sum }; }
/** What changes on the screen as a person recedes: at each hand-over the pixels that differ between the last of one level and the
 *  first of the next, standing still, with the slide and (`cut`) if the levels were simply swapped. */
function continuity(c: number) {
  who = c; choose('far'); const perM = (canvas.height / 2) / Math.tan((15 * Math.PI) / 180), out: Record<string, number>[] = [];
  for (let i = 0; i < TRIS.length; i++) { const ppm = bands[c][i][1], d = perM / ppm, A = pixels(d * 0.99999), B = pixels(d * 1.00001), C = pixels(d, i), D = pixels(d, i + 1), full = pixels(d, 0), area = (A.W * A.H) / 4; if (d < 1.2) continue; out.push({ from: cast[c].levels[i].tris, to: cast[c].levels[i + 1].tris, metres: +d.toFixed(1), tall: Math.round(1.72 * ppm), slid: differ(A.px, B.px).n, cut: differ(C.px, D.px).n, offFull: differ(full.px, B.px).n, area: Math.round(area) }); }
  return out;
}
/** Milliseconds to draw `n` walkers at one level, as figures-sheet.ts times them: back to back, waited for once. */
async function bench(l: number, size = 2.6, draws = 60, reps = 4) {
  const n = num('n', 30000), cols = 250, rows = Math.ceil(n / cols), gl = r.getContext() as WebGL2RenderingContext, px = new Uint8Array(4); poses.clear();
  for (let i = 0; i < n; i++) { const c = i % CAST.length; poses.add(c * LEVELS + l, ((i % cols) - cols / 2) * 1.9, 0, 0, (rows / 2 - Math.floor(i / cols)) * 2.5, look(i), gait(CAST[c]), FACE[c], 1, 0, i * 0.37, 1.35, BODY[c]); }
  for (const p of placed()) { p.lines.visible = false; (p.m.material as THREE.ShaderMaterial).uniforms.uBand.value.z = 1; }
  ground.visible = shadows.visible = false; cam.fov = 2; cam.aspect = innerWidth / innerHeight; cam.near = 100; cam.far = 1e6; cam.position.set(0, 0, (1.72 * canvas.height) / size / 2 / Math.tan(Math.PI / 180)); cam.lookAt(0, 0, 0); cam.updateProjectionMatrix(); r.setViewport(0, 0, innerWidth, innerHeight);
  const ms: number[] = []; for (let k = 0; k <= reps; k++) { poses.render(r, 0); r.render(scene, cam); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = performance.now(); for (let f = 0; f < draws; f++) { mine.uT.value = f / 60; poses.render(r, f / 60); r.render(scene, cam); } gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (k) ms.push((performance.now() - t) / draws); await new Promise((ok) => setTimeout(ok, 20)); }
  return { level: l, tris: parts.reduce((s, p) => s + p.g.instanceCount * cast[p.c].levels[p.l].tris, 0) / n, ms: +Math.min(...ms).toFixed(3) };
}
(window as unknown as { folk: unknown }).folk = { at: draw, skins: SKIN_SEEN, /** the face as it is drawn, by how often each colour comes, for somebody of a given skin */ skin: (ita: number) => { who = 20; choose('face'); az = 78; people[0].who = [people[0].who[0], people[0].who[1], skinAt(ita)]; draw(2); const w = canvas.width, h = canvas.height, px = new Uint8Array(w * h * 4), gl = r.getContext(), n = new Map<number, number>(); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); for (let y = h >> 1; y < h * 0.85; y++) for (let x = Math.floor(w * 0.3); x < w * 0.6; x++) { const o = (y * w + x) * 4, c = (px[o] << 16) | (px[o + 1] << 8) | px[o + 2]; n.set(c, (n.get(c) ?? 0) + 1); } return [...n].sort((a, b) => b[1] - a[1]).slice(0, 6).map(([c, k]) => ['#' + c.toString(16).padStart(6, '0'), k]); }, continuity, bench, tally: () => tally, many: () => ({ people: stats.n, tris: stats.tris, by: stats.by }), stats, built, set: (o: { far?: number; view?: string; who?: number; only?: number; wire?: boolean; az?: number }) => { far = o.far ?? far; who = o.who ?? who; only = o.only ?? only; wire = o.wire ?? wire; if (o.view || o.who !== undefined) choose(o.view ?? view); az = o.az ?? az; }, levels: cast.map(({ levels }, c) => ({ name: CAST[c]?.name ?? 'thing', levels: levels.map((l, i) => ({ tris: l.tris, verts: l.verts, err: +(l.err * 1000).toFixed(1), px: Math.round(bands[c][i][1] * 1.72) })) })), r, gl: r.getContext() };
