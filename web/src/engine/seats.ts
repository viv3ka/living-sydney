import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { hourIn } from '../ui/dom.ts';
import { CLOTHES } from './people-gl.ts';
import type { City } from './tiles.ts';
import { CITY } from '../../../shared/city.ts';
import type { Folk, Seat } from './folk/city.ts';
import { CARD, CARDS } from './folk/deck-gl.ts';

/** Benches, café tables and the people sitting at them. seats.json (tools/bake/seats.py) says where the seats are: a tile holds seven
 *  whole numbers a bench or table, centimetres east and north of its south-west corner, the height it stands at in centimetres
 *  (-1: the ground here, -2: the deck here), its kind, bearing, trade, and its place in the list of opening hours (-1: not known).
 *
 *  Nobody here is observed: the sitters are simulated. A place has no memory. Its time is cut into sittings, each as long as people
 *  stay at such a place, and a hash of the place and the sitting's number says whether it is taken, by how many and by whom, so
 *  every visitor sees the same people in the same seats, and playback shows them come and go. How likely a place is to be taken
 *  follows its trade's day (TAKEN), its opening hours, and the weather. */
export interface SeatFile { /** opens and closes on a weekday, a Saturday, a Sunday; over 24 past midnight, -1 closed */ hours: number[][]; tiles: Record<string, number[]> }
export const KINDS = ['bench', 'picnic', 'table', 'drawn', 'metal', 'flat', 'metalflat'] as const, TRADES = ['public', 'cafe', 'meal', 'bar'] as const;
type Trade = (typeof TRADES)[number];
export interface Place { id: number; kind: number; trade: number; hours: number[] | null; x: number; y: number; z: number; /** the way the bench faces, or the table's long way, clockwise from north */ turn: number }
export interface Sitter { seat: number; /** seconds from now: when they sat down, and when they go */ from: number; to: number; seed: number }
/** The hour in the city, whether it is a weekday (0), a Saturday (1) or a Sunday (2), what the day before was, and how the weather is. */
export interface When { t: number; hour: number; day: number; before: number; weather: number }

/** The share of a trade's places taken at each hour of a weekday and of a weekend day. No count of people sitting is open for either
 *  city, so these are this module's assumptions, shaped like the hours such places keep. */
export const TAKEN: Record<Trade, [number[], number[]]> = {
  public: [[0, 0, 0, 0, 0, .01, .04, .08, .1, .12, .15, .2, .3, .28, .2, .18, .18, .18, .15, .1, .06, .04, .02, .01], [.01, 0, 0, 0, 0, .01, .03, .06, .1, .16, .22, .28, .32, .34, .34, .32, .28, .24, .2, .14, .08, .05, .03, .02]],
  cafe: [[0, 0, 0, 0, 0, 0, .1, .35, .45, .45, .5, .5, .65, .6, .45, .35, .2, .08, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, .05, .25, .5, .7, .8, .75, .7, .65, .5, .35, .18, .05, 0, 0, 0, 0, 0, 0]],
  meal: [[.02, 0, 0, 0, 0, 0, 0, 0, 0, .02, .05, .2, .6, .6, .3, .15, .12, .25, .5, .7, .65, .45, .2, .06], [.05, 0, 0, 0, 0, 0, 0, 0, .02, .05, .1, .25, .6, .65, .45, .25, .2, .35, .6, .8, .75, .55, .3, .12]],
  bar: [[.15, .05, 0, 0, 0, 0, 0, 0, 0, 0, .02, .1, .3, .3, .2, .25, .4, .65, .75, .75, .75, .7, .55, .35], [.4, .2, .05, 0, 0, 0, 0, 0, 0, 0, .05, .2, .45, .55, .55, .55, .6, .7, .8, .85, .85, .8, .7, .55]],
};
/** Seconds people stay, on average. */
const STAY: Record<Trade, number> = { public: 900, cafe: 2700, meal: 4200, bar: 5400 };
/** Each kind's seats: metres along it, metres toward the way it faces, and the way the sitter faces, clockwise from that. */
export const SEATS: [number, number, number][][] = (() => {
  const four: [number, number, number][] = [[-.4, .72, 180], [-.4, -.72, 0], [.4, -.72, 0], [.4, .72, 180]];
  const six = [-.6, 0, .6].flatMap((x): [number, number, number][] => [[x, .72, 180], [x, -.72, 0]]), bench: [number, number, number][] = [[-.5, 0, 0], [.5, 0, 0], [0, 0, 0]];
  return [bench, four, [[-.68, 0, 90], [.68, 0, -90], [0, -.68, 0], [0, .68, 180]], six, bench, bench, bench];
})();

/** Whether a kind is a bench, on which people sit side by side, and not a table. */
const isBench = (kind: number) => kind === 0 || kind > 3;
const hash = (a: number, b: number, c: number) => { let h = Math.imul(a ^ 0x9e3779b9, 0x7feb352d); h ^= h >>> 15; h = Math.imul(h ^ b, 0x846ca68b); h ^= h >>> 16; h = Math.imul(h ^ (c * 0x5bd1e995), 0x7feb352d); h ^= h >>> 15; return (h >>> 0) / 4294967296; };
const at24 = (v: number[], hour: number) => { const u = hour - 0.5, i = Math.floor(u), f = u - i, w = (k: number) => v[((k % 24) + 24) % 24]; return w(i) + (w(i + 1) - w(i)) * f; };
/** Whether a place with these hours is open at an hour of a day, counting the night before's late closing. */
export function open(h: number[] | null, hour: number, day: number, before: number): boolean { return !h || (hour >= h[day * 2] && hour < h[day * 2 + 1]) || hour + 24 < h[before * 2 + 1]; }
/** The share of people who still sit outside in this weather: few in rain, fewer the colder it is, and fewer in great heat. */
export function weatherShare(w: { precipMmH?: number; snowMmH?: number; tempC?: number; wx?: string } | null | undefined): number {
  const wet = Math.max(w?.precipMmH ?? 0, w?.snowMmH ?? 0, w?.wx === 'rain' || w?.wx === 'thunder' || w?.wx === 'snow' ? 0.5 : 0), c = w?.tempC ?? 20, S = (a: number, b: number, x: number) => Math.min(1, Math.max(0, (x - a) / (b - a)));
  return (1 - 0.9 * Math.min(1, wet)) * (0.2 + 0.8 * S(2, 16, c)) * (1 - 0.6 * S(32, 40, c));
}
/** Who sits at a place now (and who will within a second or two), by its sitting's number. */
export function sitters(p: Place, w: When): Sitter[] {
  const trade = TRADES[p.trade], stay = STAY[trade] * (0.7 + 0.6 * hash(p.id, 0, 1)), now = w.t / 1000 + stay * hash(p.id, 0, 2), n = Math.floor(now / stay), into = now - n * stay;
  // judged at the hour the sitting began, so that no one goes because the hour turned
  let hour = w.hour - into / 3600, day = w.day; if (hour < 0) { hour += 24; day = w.before; }
  if (!open(p.hours, w.hour, w.day, w.before) || !open(p.hours, hour, day, w.before)) return [];
  if (hash(p.id, n, 3) >= at24(TAKEN[trade][day ? 1 : 0], hour) * w.weather) return [];
  const seats = SEATS[p.kind], h = hash(p.id, n, 4), many = isBench(p.kind) ? (h < 0.6 ? 1 : h < 0.93 ? 2 : 3) : h < 0.15 ? 1 : h < 0.6 ? 2 : h < 0.8 ? 3 : h < 0.93 || seats.length < 6 ? 4 : h < 0.97 ? 5 : 6, first = isBench(p.kind) && many > 1 ? 0 : Math.floor(hash(p.id, n, 5) * seats.length) & ~1;
  const come = stay * 0.08 * hash(p.id, n, 6), go = stay * (0.86 + 0.1 * hash(p.id, n, 7)), out: Sitter[] = [];
  for (let k = 0; k < many; k++) { const from = come + k * 3 - into, to = go + k * 2 - into; if (from < 2 && to > 0) out.push({ seat: (first + k) % seats.length, from, to, seed: hash(p.id, n, 10 + k) }); }
  return out;
}

/** how far they are drawn, in metres, at full quality through a lens a metre high a metre off (as City.update's distances) */
const REACH = 620, ROOM = 12000, /** beyond this share of it, a sitter is drawn as a few plain blocks */ PLAIN = 0.3;
type Box = [x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, part: number, /** metres its top leans back */ lean?: number];
/** Boxes as one shape, x to the right, y up and the front toward −z; each vertex keeps its part's number. */
function boxes(list: Box[]): THREE.BufferGeometry {
  const pos: number[] = [], nor: number[] = [], part: number[] = [];
  for (const [x0, x1, y0, y1, z0, z1, p, lean = 0] of list) {
    const b = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).toNonIndexed(), a = b.getAttribute('position'), n = b.getAttribute('normal');
    for (let i = 0; i < a.count; i++) { const y = a.getY(i); pos.push(a.getX(i) + (x0 + x1) / 2, y + (y0 + y1) / 2, a.getZ(i) + (z0 + z1) / 2 + (y > 0 ? lean : 0)); nor.push(n.getX(i), n.getY(i), n.getZ(i)); part.push(p); }
    b.dispose();
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('part', new THREE.Float32BufferAttribute(part, 1)); return g;
}
const chair = (x: number, z: number, back: 'x' | 'z'): Box[] => { const s = Math.sign(back === 'x' ? x : z); return [[x - .2, x + .2, .43, .46, z - .2, z + .2, 2], back === 'x' ? [x + s * .2 - .02, x + s * .2 + .02, .46, .82, z - .2, z + .2, 2] : [x - .2, x + .2, .46, .82, z + s * .2 - .02, z + s * .2 + .02, 2], [x - .17, x + .17, 0, .43, z - .02, z + .02, 1], [x - .02, x + .02, 0, .43, z - .17, z + .17, 1]]; };
/** The furniture: a slatted bench with a back, a table with a bench each side, a café table with four chairs. Parts: 0 timber, 1 iron, 2 the
 *  chairs' colour, 3 a table top, 4 metal. */
export const furniture = (k: number) => boxes(k > 3 ? [[-.85, .85, .42, .47, -.22, .22, k === 5 ? 0 : 4], ...(k === 4 ? [[-.85, .85, .56, .86, .2, .24, 4, .07] as Box] : []), [-.7, -.62, 0, k === 4 ? .56 : .42, -.18, .22, 1], [.62, .7, 0, k === 4 ? .56 : .42, -.18, .22, 1]] : k === 0 ? [[-.85, .85, .42, .47, -.22, .2, 0], [-.85, .85, .56, .86, .2, .24, 0, .07], [-.7, -.62, 0, .56, -.18, .22, 1], [.62, .7, 0, .56, -.18, .22, 1]]
  : k === 1 ? [[-.85, .85, .7, .76, -.38, .38, 0], [-.85, .85, .42, .47, -.86, -.58, 0], [-.85, .85, .42, .47, .58, .86, 0], [-.6, -.52, 0, .7, -.3, .3, 1], [.52, .6, 0, .7, -.3, .3, 1], [-.6, -.52, .36, .42, -.8, .8, 1], [.52, .6, .36, .42, -.8, .8, 1]]
  : [[-.34, .34, .71, .745, -.34, .34, 3], [-.03, .03, .03, .71, -.03, .03, 1], [-.22, .22, 0, .03, -.22, .22, 1], ...chair(-.68, 0, 'x'), ...chair(.68, 0, 'x'), ...chair(0, -.68, 'z'), ...chair(0, .68, 'z')]);
/** Someone sitting, the seat at 0.46 m. Parts: 0 top, 1 lap, 2 skin, 3 hair, 4 shins, 5 forearms. */
export const sitterGeometry = () => boxes([[-.18, .18, .46, 1.0, -.1, .12, 0, .05], [-.09, .09, 1.04, 1.18, -.08, .12, 2], [-.1, .1, 1.18, 1.3, -.1, .14, 3], [-.17, -.03, .44, .58, -.5, .08, 1], [.03, .17, .44, .58, -.5, .08, 1],
  [-.15, -.05, .02, .46, -.5, -.39, 4], [.05, .15, .02, .46, -.5, -.39, 4], [-.25, -.17, .68, .96, -.12, .02, 0], [.17, .25, .68, .96, -.12, .02, 0], [-.24, -.16, .64, .72, -.4, .0, 5], [.16, .24, .64, .72, -.4, .0, 5]]);

/** The same from far off. */
export const plainSitter = () => boxes([[-.21, .21, .46, 1.0, -.14, .12, 0, .05], [-.1, .1, 1.04, 1.28, -.09, .13, 3], [-.16, .16, .44, .58, -.5, .08, 1], [-.15, .15, .02, .46, -.5, -.39, 4]]);

/** x to the right and the front toward −z, turned clockwise from north about the place */
const TURN = /* glsl */ `vec3 turn(vec3 p,float a){ float c=cos(a), s=sin(a); return vec3(p.x*c-p.z*s,p.y,p.x*s+p.z*c); }`;
const mats = () => {
  const uniforms = { ...U, uReach: { value: REACH }, uT: { value: 0 } };
  return { uniforms,
    furniture: new THREE.ShaderMaterial({ uniforms, vertexShader: COMMON_VERT + TURN + /* glsl */ `
attribute vec4 at; attribute float tone, part; uniform float uReach; varying vec3 vW,vN,vC;
void main(){
  vec3 o=(modelMatrix*vec4(at.xyz,1.)).xyz; float k=1.-smoothstep(uReach*.85,uReach,distance(o,cameraPosition));
  vC=part<.5?mix(vec3(.2,.12,.06),vec3(.3,.22,.14),tone):part<1.5?vec3(.03,.032,.035):part<2.5?(tone<.35?vec3(.035,.037,.04):tone<.6?vec3(.32,.33,.34):tone<.8?vec3(.3,.17,.08):vec3(.07,.13,.1)):part>3.5?mix(vec3(.2,.21,.22),vec3(.34,.35,.36),tone):(tone<.5?vec3(.42,.42,.4):vec3(.24,.14,.07));
  vN=turn(normal,at.w); vW=o+turn(position*vec3(1.,k,1.),at.w); gl_Position=k<=0.?vec4(0.,0.,2.,1.):projectionMatrix*viewMatrix*vec4(vW,1.); }`,
      fragmentShader: COMMON_FRAG + /* glsl */ `
varying vec3 vW,vN,vC;
void main(){ vec3 N=normalize(vN), a=mix(vC,vec3(.86,.88,.92),uSnow*smoothstep(.5,.9,N.y)); gl_FragColor=vec4(fog(lit(a,N,vW,.9),vW,cameraPosition),1.); }` }),
    sitter: new THREE.ShaderMaterial({ defines: CITY.wardrobe === 'dark' ? { DARK: 1 } : {}, uniforms, vertexShader: COMMON_VERT + TURN + CLOTHES + /* glsl */ `
#ifdef FOLK
${CARD}#endif
attribute vec4 at, who; attribute float part; uniform float uReach,uT; varying vec3 vW,vN,vC; varying float vA,vL;
float h1(float k){ return fract(sin(who.x*917.3+k*12.9898)*43758.5453); }
void main(){
  float d=distance(at.xyz,cameraPosition); vA=clamp(min(uT-who.y,who.z-uT)/1.5,0.,1.)*(1.-smoothstep(uReach*.85,uReach,d)); vL=fract(who.w);
  float s=.93+.13*h1(1.), a=at.w+(h1(2.)-.5)*.5; vec3 sk=skin(h1(3.)), p=position;
  ${'' /* they are never quite still: a slow lean, and the head turning */}
  if(part>1.5&&part<3.5&&p.y>1.02){ p-=vec3(0.,0.,.02); p=turn(p,.45*sin(uTime*.31+who.x*40.)*step(.4,h1(5.)))+vec3(0.,0.,.02); }
  p.z-=max(p.y-.5,0.)*(.05+.07*sin(uTime*.17+who.x*70.)); p.xz*=s; p.y=.46+(p.y-.46)*(p.y>.46?s:1.);
  ${'' /* dressed as those on foot are (people-gl.ts): a shin is bare, in tights, or covered as the lap is */}
  float k=h1(6.), w=wearLegs(k,false,false); vec3 top=cloth(h1(4.)), low=oneDress(w,k)?top:legs(k,sk);
  vC=part<.5?top:part<1.5?low:part<2.5?sk:part<3.5?hair(h1(7.),sk):part<4.5?(w<.5||(w>3.5&&w<4.5)?low:w>2.5&&w<3.5?TIGHTS:sk):h1(8.)<SLEEVE.y?sk:top;
#ifdef FOLK
  ${'' /* the card they will be when drawn whole (folk/city.ts `sits`), whose deck is the whole part of who.w, from 1 */}
  if(who.w>=1.){ ivec2 c=cardAt(int(who.w)-1,min(int(who.x*${CARDS}.),${CARDS - 1})); if(cardOf(c,0).a>.1) vC=part<.5?cardOf(c,2).rgb:part<1.5?cardOf(c,7).rgb:part<2.5?cardOf(c,0).rgb:part<3.5?mix(cardOf(c,0).rgb,cardOf(c,1).rgb,.6):part<4.5?cardOf(c,8).rgb:cardOf(c,6).rgb; }
#endif
  vN=turn(normal,a); vW=at.xyz+turn(p,a); gl_Position=vA<=0.?vec4(0.,0.,2.,1.):projectionMatrix*viewMatrix*vec4(vW,1.); }`,
      fragmentShader: COMMON_FRAG + /* glsl */ `
varying vec3 vW,vN,vC; varying float vA,vL;
void main(){ if(vA<fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))) discard;
  vec3 c=lit(vC,normalize(vN),vW,1.)+vC*vec3(1.,.72,.45)*vL*uLamps*.6; gl_FragColor=vec4(fog(c,vW,cameraPosition),1.); }` }),
    /** the soft dark a table or bench keeps under it, multiplied into the ground */
    under: new THREE.ShaderMaterial({ uniforms, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor,
      vertexShader: COMMON_VERT + TURN + /* glsl */ `
attribute vec4 at; attribute float tone; uniform float uReach; varying vec2 vU; varying float vK;
void main(){ vec3 o=(modelMatrix*vec4(at.xyz,1.)).xyz; vK=1.-smoothstep(uReach*.4,uReach*.7,distance(o,cameraPosition)); vU=position.xz; vec3 p=o+turn(position*vec3(1.15,1.,1.05),at.w); p.y+=.05; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
      fragmentShader: COMMON_FRAG + /* glsl */ `varying vec2 vU; varying float vK; void main(){ gl_FragColor=vec4(vec3(1.-.42*vK*smoothstep(1.,.25,length(vU))),1.); }` }),
  };
};
const instanced = (base: THREE.BufferGeometry) => { const g = new THREE.InstancedBufferGeometry(); for (const k of Object.keys(base.attributes)) g.setAttribute(k, base.getAttribute(k)); g.setIndex(base.getIndex()); return g; };

/** The city's outdoor seats, drawn near the eye, and the people on them. */
export class Seats {
  group = new THREE.Group(); /** ?perf=folk: who draws the sitters near the eye instead, once it can */ folk: Folk | null = null; /** people sitting now, as last worked out */ seated = 0;
  private M = mats(); private made = new Map<string, { places: Place[]; meshes: THREE.Mesh[] }>(); private geo: THREE.BufferGeometry[] = [];
  private people = [sitterGeometry, plainSitter].map((make) => {
    const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(ROOM * 8), 8), g = instanced(make()); buf.setUsage(THREE.DynamicDrawUsage); g.setAttribute('at', new THREE.InterleavedBufferAttribute(buf, 4, 0)); g.setAttribute('who', new THREE.InterleavedBufferAttribute(buf, 4, 4)); g.instanceCount = 0;
    const mesh = new THREE.Mesh(g, this.M.sitter); mesh.frustumCulled = false; mesh.renderOrder = 8; this.group.add(mesh); return { mesh, g, buf, a: buf.array as Float32Array, n: 0 };
  });
  private last = { t: -1e18, wall: 0, eye: new THREE.Vector3(1e9, 0, 0), sig: '' };
  private dayAt = -1; private days: [number, number] = [0, 0];
  constructor(private city: City, private file: SeatFile, private timeZone: string) {}
  private day(t: number): number { const d = new Date(t).toLocaleDateString('en-US', { timeZone: this.timeZone, weekday: 'short' }); return d === 'Sat' ? 1 : d === 'Sun' ? 2 : 0; }
  /** Call each frame, after the city's own update: the eye, the clock's time (ms), the weather, and whether people on foot are shown. */
  update(cam: THREE.PerspectiveCamera, t: number, weather: Parameters<typeof weatherShare>[0], show: boolean) {
    const reach = (REACH * this.city.quality) / (Math.tan((cam.fov * Math.PI) / 360) * 2), e = cam.position; this.M.uniforms.uReach.value = reach; let sig = '';
    for (const l of this.made.values()) for (const m of l.meshes) m.visible = false;
    const near: Place[][] = [];
    if (e.y < reach + 400) for (let ty = Math.floor((-e.z - reach) / 1000); ty <= Math.floor((-e.z + reach) / 1000); ty++) for (let tx = Math.floor((e.x - reach) / 1000); tx <= Math.floor((e.x + reach) / 1000); tx++) {
      const k = `${tx}_${ty}`, T = this.file.tiles[k]; if (!T) continue;
      let l = this.made.get(k); if (!l) { if (!this.city.groundLoaded(tx * 1000 + 500, -(ty * 1000 + 500))) continue; this.made.set(k, l = this.build(tx, ty, T)); }
      for (const m of l.meshes) m.visible = true; near.push(l.places); sig += k + ',';
    }
    const on = show && near.length > 0, folk = this.folk?.on ? this.folk : null, S = this.M.sitter; if (folk && !S.defines.FOLK) { S.defines = { ...S.defines, FOLK: 1 }; S.uniforms = { ...S.uniforms, uDeck: { value: folk.decks.tex } }; S.needsUpdate = true; } if (folk && !on) folk.seated = []; for (const m of this.people) m.mesh.visible = on; if (!on) { this.last.t = -1e18; this.seated = 0; return; }
    const L = this.last, wall = performance.now(); this.M.uniforms.uT.value = (t - L.t) / 1000; if (folk) { folk.seatNow = (t - L.t) / 1000; sig += 'f'; }
    if (sig === L.sig && Math.abs(t - L.t) < 1000 && t >= L.t && e.distanceToSquared(L.eye) < (reach * 0.02) ** 2) return;
    if (sig === L.sig && wall - L.wall < 100 && Math.abs(t - L.t) < 60e3) return;
    if (Math.abs(t - this.dayAt) > 60e3) { this.dayAt = t; this.days = [this.day(t), this.day(t - 864e5)]; }
    const w: When = { t, hour: hourIn(t), day: this.days[0], before: this.days[1], weather: weatherShare(weather) }; for (const m of this.people) m.n = 0; const sat: Seat[] = [];
    for (const places of near) for (const p of places) {
      const far = (p.x - e.x) ** 2 + (p.y - e.y) ** 2 + (p.z - e.z) ** 2; if (far > reach * reach) continue;
      const m = this.people[far > (PLAIN * reach) ** 2 ? 1 : 0], c = Math.cos(p.turn), s = Math.sin(p.turn);
      for (const q of sitters(p, w)) {
        if (m.n >= ROOM) break; const [x, f, face] = SEATS[p.kind][q.seat];
        if (folk && m === this.people[0]) { const a = p.turn + (face * Math.PI) / 180 + (q.seed - 0.5) * 0.3; sat.push({ x: p.x + x * c + f * s, y: p.y, z: p.z + x * s - f * c, way: Math.atan2(-Math.cos(a), Math.sin(a)), table: !isBench(p.kind), trade: p.trade, lamp: p.trade ? 0.7 : 0.2, from: q.from, to: q.to, seed: q.seed }); continue; }
        m.a.set([p.x + x * c + f * s, p.y, p.z + x * s - f * c, p.turn + (face * Math.PI) / 180, q.seed, q.from, q.to, (folk ? 1 + folk.decks.seat(p.trade, p.x + x * c + f * s, p.z + x * s - f * c) : 0) + (p.trade ? 0.7 : 0.2)], m.n++ * 8);
      }
    }
    if (folk) { folk.seated = sat; folk.seatNow = 0; }
    this.seated = sat.length; for (const m of this.people) { this.seated += m.n; m.g.instanceCount = m.n; m.buf.clearUpdateRanges(); m.buf.addUpdateRange(0, m.n * 8); m.buf.needsUpdate = true; } this.M.uniforms.uT.value = 0; L.t = t; L.wall = wall; L.eye.copy(e); L.sig = sig;
  }
  private build(tx: number, ty: number, T: number[]) {
    const ox = tx * 1000, oz = -ty * 1000, by: number[][] = KINDS.map(() => []), under: number[] = [], places: Place[] = [], meshes: THREE.Mesh[] = [];
    for (let i = 0; i + 6 < T.length; i += 7) {
      const x = ox + T[i] / 100, z = oz - T[i + 1] / 100, kind = T[i + 3]; let y = T[i + 2] / 100;
      if (T[i + 2] < 0) { y = T[i + 2] < -1 ? -1 : this.city.height(x, z); if (y < 0.3) { const d = this.city.deck(x, z); if (d == null) continue; y = d; } }
      // a table's long way is to its right, so it faces a quarter turn from there
      const p: Place = { id: Math.imul(Math.round(x * 100), 73856093) ^ Math.imul(Math.round(z * 100), 19349663), kind, trade: T[i + 5], hours: T[i + 6] < 0 ? null : this.file.hours[T[i + 6]], x, y, z, turn: ((T[i + 4] - (isBench(kind) ? 0 : 90)) * Math.PI) / 180 };
      places.push(p); if (kind === 3) continue; const row = [x - ox, y, z - oz, p.turn, hash(kind === 2 ? T[i + 6] * 31 + Math.round(x / 12) * 7 + Math.round(z / 12) : p.id, 0, 8)]; by[kind].push(...row); under.push(...row);
    }
    const add = (a: number[], base: THREE.BufferGeometry, mat: THREE.Material, order: number) => {
      if (!a.length) return; const g = instanced(base), b = new THREE.InstancedInterleavedBuffer(new Float32Array(a), 5), box = new THREE.Box3(), v = new THREE.Vector3(); g.instanceCount = a.length / 5;
      g.setAttribute('at', new THREE.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('tone', new THREE.InterleavedBufferAttribute(b, 1, 4)); for (let i = 0; i < a.length; i += 5) box.expandByPoint(v.set(a[i], a[i + 1], a[i + 2])); g.boundingSphere = box.expandByScalar(2).getBoundingSphere(new THREE.Sphere());
      const m = new THREE.Mesh(g, mat); m.position.set(ox, 0, oz); m.renderOrder = order; m.matrixAutoUpdate = false; m.updateMatrix(); this.group.add(m); m.updateMatrixWorld(true); meshes.push(m);
    };
    by.forEach((a, k) => add(a, (this.geo[k] ??= furniture(k)), this.M.furniture, 7)); add(under, (this.geo[KINDS.length] ??= new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2)), this.M.under, 3); return { places, meshes };
  }
}
/** The baked city's seats.json, asked for only when its meta.json says it has one. */
export async function loadSeats(city: City, timeZone: string): Promise<Seats | null> {
  const v = city.meta.seats; if (!v) return null;
  const r = await fetch('city/seats.json?v=' + v, { priority: 'low' } as RequestInit); return r.ok ? new Seats(city, (await r.json()) as SeatFile, timeZone) : null;
}
