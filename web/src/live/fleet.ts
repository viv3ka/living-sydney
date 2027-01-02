import * as THREE from 'three';
import { MOVING, type Entity, type EntityKind } from '../../../shared/model.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import { U } from '../engine/env.ts';
import type { Engine } from '../engine/engine.ts';
import { BEAM, sailModel } from './sailing.ts';
import { Batch, MODELS, boxModel, cruiseModel, ghostSel, navyModel, tankerModel, vehicleSel, type Look } from './models.ts';
import { DepthLines, GLASS, UNDER, depthMark } from './depth.ts';
import type { MaskList } from '../engine/select.ts';
import { COMMON_FRAG, COMMON_VERT } from '../engine/env.ts';
import type { ReadyLine } from '../engine/shapes.ts';
import { flag } from '../engine/flags.ts';
import { along, despike, pick, rounded, spikeless } from './despike.ts';
import { Bodies } from './hit.ts';
import type { Live } from '../engine/car-plan.ts';
import { LANE_SPAN, LANE_STEP, LaneLine, arrange, corner, roadWay, type Car, type Ground, type LaneAt, type RoadHit } from '../engine/lanes.ts';

/** The fleet's switches (docs/performance/C-cpu.md). */
const LEAN = flag('fleetLean', true, 'the fleet moved and drawn by the same sums with the repeated work kept: a lane not known is not looked for again until its ground loads, a line is walked from where the vehicle was, a trail out of view is not written');
const CULL = LEAN ? Math.max(1, Math.round(flag('fleetCull', 1, 'a vehicle out of view is moved every this many frames, by all the time since; 1 is off. Not the same picture: one turning or changing lane as it comes into view starts a little out of place', 1))) : 1;
const SHAPES = flag('shapesReady', true, 'route lines fetched, parsed and rounded in a tile worker, and taken up over several turns of the page');
const RAISE = flag('ribbonsRaised', true, 'when a bridge deck is found under a route, that stretch of its ribbon is raised, not every ribbon in the city made again');
const FAR = LEAN ? Math.max(1, Math.round(flag('fleetFar', 1, 'a vehicle in view that moves less than half a pixel in this many frames is moved only that often; 1 is off. Not the same picture', 1))) : 1;
/** What a pass of a line running against the way a vehicle goes adds to its distance from it, squared metres: about 25 m. */
const AGAINST = 600;
/** Whether a bus can run `ds` metres along its line between two places `chord` metres apart, `sec` seconds apart: no more than
 *  two and a half times as far as straight, or else no faster than 25 m/s (90 km/h). A run longer and faster than both is the
 *  wrong line, or the wrong pass of it, for this fix. */
export const runnable = (ds: number, chord: number, sec: number) => ds <= chord * 2.5 + 100 || ds <= 25 * sec;
/** How solid a bus is drawn while it runs `run` m/s along its line, reporting `speed`: wholly, up to a speed a bus could go
 *  there (1.3 times its reported speed, or 20 m/s if that is more); fainter the faster it goes past that, down to a quarter.
 *  After a gap in its feed a bus stood at its last fix, then raced a kilometre or more to where it really is in 18 s: it still
 *  goes there as fast, as faint as it is implausible, and is drawn wholly again once it arrives. */
export const faintness = (run: number, speed: number) => { const can = Math.max(20, 1.3 * speed); return run > can ? Math.max(0.25, can / run) : 1; };
export class Path {
  s: Float32Array; len: number; n: number;
  /** A bus line's kerbside lane: at each point, how far left of the line it lies (shapes.json's kerb), or none. */
  kerb: Float32Array | null = null;
  /** A bus line's kerb lane along it, read from the drawn roads as buses come to it (lanes.ts), made the first time one does. */
  lanes: LaneLine | null = null;
  /** Laid for one bus between two of its fixes, off every route's line (Fleet.glide): none of the city's lines. */
  temp = false;
  kerbAt(s: number) { const k = this.kerb; if (!k) return -1; let a = 0, b = this.n - 1; while (b - a > 1) { const m = (a + b) >> 1; if (this.s[m] <= s) a = m; else b = m; } const L = this.s[b] - this.s[a] || 1, t = Math.min(1, Math.max(0, (s - this.s[a]) / L)); return k[a] + (k[b] - k[a]) * t; }
  constructor(public p: Float32Array, public dir = -1, public closed = false) { this.n = p.length / 4; this.s = new Float32Array(this.n); for (let i = 1; i < this.n; i++) this.s[i] = this.s[i - 1] + Math.hypot(p[i * 4] - p[i * 4 - 4], p[i * 4 + 1] - p[i * 4 - 3]); this.len = this.s[this.n - 1]; }
  at(s: number, o: { x: number; y: number; z: number; tx: number; tz: number; u: number }) {
    s = Math.min(this.len, Math.max(0, s)); let a = 0, b = this.n - 1; while (b - a > 1) { const m = (a + b) >> 1; if (this.s[m] <= s) a = m; else b = m; }
    const L = this.s[b] - this.s[a] || 1, t = (s - this.s[a]) / L, p = this.p, i = a * 4, j = b * 4; o.x = p[i] + (p[j] - p[i]) * t; o.z = p[i + 1] + (p[j + 1] - p[i + 1]) * t; o.y = p[i + 2] < 0 && p[i + 2] === -1 ? -1 : p[j + 2] === -1 ? -1 : p[i + 2] + (p[j + 2] - p[i + 2]) * t; o.tx = (p[j] - p[i]) / L; o.tz = (p[j + 1] - p[i + 1]) / L; o.u = t < 0.5 ? p[i + 3] : p[j + 3]; return o;
  }
  /** at(), looking first at point `i` of the line and walking from there, for a vehicle that was there a frame ago: the point the
   *  place found follows, which at() would have found by halving. */
  from(i: number, s: number, o: { x: number; y: number; z: number; tx: number; tz: number; u: number }): number {
    s = Math.min(this.len, Math.max(0, s)); const S = this.s, e = this.n - 2, p = this.p; let a = i > e ? e : i; if (a < 0) a = 0;
    if (a < e && S[a + 1] <= s) { let k = 0; while (a < e && S[a + 1] <= s && ++k < 12) a++; if (a < e && S[a + 1] <= s) { let b = e + 1; while (b - a > 1) { const m = (a + b) >> 1; if (S[m] <= s) a = m; else b = m; } } }
    else if (a > 0 && S[a] > s) { let k = 0; while (a > 0 && S[a] > s && ++k < 12) a--; if (a > 0 && S[a] > s) { let b = a; a = 0; while (b - a > 1) { const m = (a + b) >> 1; if (S[m] <= s) a = m; else b = m; } } }
    const L = S[a + 1] - S[a] || 1, t = (s - S[a]) / L, q = a * 4, j = q + 4; o.x = p[q] + (p[j] - p[q]) * t; o.z = p[q + 1] + (p[j + 1] - p[q + 1]) * t; o.y = p[q + 2] === -1 || p[j + 2] === -1 ? -1 : p[q + 2] + (p[j + 2] - p[q + 2]) * t; o.tx = (p[j] - p[q]) / L; o.tz = (p[j + 1] - p[q + 1]) / L; o.u = t < 0.5 ? p[q + 3] : p[j + 3]; return a;
  }
  /** kerbAt(s), given the point from() found for s; 1.8 where the line has none, as drive() has it. */
  kerbFrom(a: number, s: number): number { const k = this.kerb!, S = this.s, L = S[a + 1] - S[a] || 1, t = Math.min(1, Math.max(0, (s - S[a]) / L)), v = k[a] + (k[a + 1] - k[a]) * t; return v < 0 ? 1.8 : v; }
  /** whether any ground under it has been found loaded by its lanes' search (Fleet.lane) */ seen = false;
  /** The nearest place along the line to (x, z), and how far off it that is: nearer `hint` along it where the line passes by more
   *  than once, and, given a way (wx, wz) to go, on a pass that runs that way. A bus line that goes up a street to its terminus and
   *  back down it passes the same places twice, a few metres apart and kilometres along; matched to the wrong pass, a bus was sent
   *  round the whole of it before its next fix. */
  project(x: number, z: number, hint = -1, wx = 0, wz = 0): [number, number] { let bd = Infinity, bs = 0; const p = this.p, way = wx !== 0 || wz !== 0; for (let i = 0; i < this.n - 1; i++) { const ax = p[i * 4], az = p[i * 4 + 1], dx = p[i * 4 + 4] - ax, dz = p[i * 4 + 5] - az, l2 = dx * dx + dz * dz || 1, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / l2)), ex = ax + dx * t - x, ez = az + dz * t - z, s = this.s[i] + Math.sqrt(l2) * t; let d = ex * ex + ez * ez; if (hint >= 0) d += Math.min(400, Math.abs(s - hint)) * 4; if (way && (dx * wx + dz * wz) < -0.3 * Math.sqrt(l2)) d += AGAINST; if (d < bd) { bd = d; bs = s; } } return [bs, Math.sqrt(bd)]; }
}
export interface RailRoute { color: string; name: string; type: string; lines: Path[] }
/** Rendered state of one moving thing. Displayed position chases observed fixes; it never invents new ones. */
export interface Track { e: Entity; kind: EntityKind; x: number; y: number; z: number; hd: number; path: Path | null; s: number; s0: number; s1: number; x0: number; z0: number; y0: number; x1: number; z1: number; y1: number; t0: number; T: number; sgn: number; lastFix: number; gap: number; u: number; vx: number; vz: number; vy: number; seed: number; color: THREE.Color; model: string; born: number; trail: Float32Array; tn: number; ti: number; tt: number; fade: number; speed: number; fixes: number;
  /** where on its line it is, before drive() moves it into its lane */ bx: number; bz: number;
  /** metres left of its line it is drawn, and aimed at: its lane, as its LaneLine gives it, less the lanes in traffic puts it */ lat: number; latT: number;
  /** its lane where it is: metres left of its line to the kerb lane's middle, its lanes' spacing, how many run its way, and when last known */ kerb: number; lw: number; nl: number; roadAt: number;
  /** where traffic puts it (arrange()): metres in from the kerb lane; metres back along its heading, drawn and aimed at; stopped since (its fix's time), or 0 */ inward: number; back: number; backT: number; stopAt: number;
  /** how solid it is drawn, 0 to 1: less while it races faster than a bus can to catch up with where it really is (drive()), or its place is estimated */ alpha: number;
  /** standing, the way along the road under it that it faces (standWay()), or null; and when that was last read */ along: [number, number] | null; alongAt: number;
  /** what style() works out for it once a fix: its length and pixels for scaleOf(), whether it flies, moves by its own speed (DR), drives on roads, follows a drawn rail route, and is moved every frame whether in view or not (it leaves a trail) */ len: number; px: number; air: boolean; dr: boolean; road: boolean; rl: boolean; every: boolean;
  /** the fleet's time (Fleet.total) it was last moved at; its turn among the frames; the point of its line it follows; metres a second it runs between its fixes */ tot: number; turn: number; ci: number; vel: number; /** a fix has come since it was last moved, and may have set it down elsewhere */ due: boolean;
  /** the stretch of its line no lane is known on, as first and last of LaneLine's places, and the city's count of tiles built when that was found */ no0: number; no1: number; noAt: number; noP: Path | null; noS: number;
  /** its trail's bounds: x, z and y, least and most */ tb: Float64Array | null }
/** Vehicles taken on so far: each new one's turn is the next. */
let turns = 0;
/** The kinds that drive on the roads, in the lane by the left kerb (drive()). */
const DRIVE = new Set<EntityKind>(['bus', 'shuttle']);
/** A bus reporting less than this speed, metres a second, is standing (at a stop, mostly). */
const STILL = 0.6;
/** Sydney Ferries' classes, as the TfNSW feed names a vessel's fleet, to their models. */
const SF_CLASS: Record<string, string> = { Freshwater: 'manly', 'First Fleet': 'firstfleet', Emerald: 'emerald', River: 'river', Parramatta: 'parramatta' };
/** The feed calls both generations Emerald; the second (2021) is these three, on the Manly route. */
const EMERALD_2 = new Set(['Fairlight', 'Balmoral', 'Clontarf']);
/** How solid a vehicle is drawn whose place is worked out (`estimated`), not reported: see-through, like the simulated cars,
 *  but a little more solid than they, having no bright edges. */
const GUESSED = 0.5;
/** How long it takes to its next place, milliseconds: as long as the server takes to work out another (tramtracker.ts). */
const GUESS_MS = 32e3;
/** A bus route's number, from its id: Sydney's 2509_333 is route 333. */
const busNo = (id: string) => id.slice(id.lastIndexOf('_') + 1);
const WHITE = new THREE.Color(1, 1, 1);
/** A 60 m cell of the map, for borrow()'s index of bus lines. */
const cellOf = (x: number, z: number) => Math.floor(x / 60) * 100003 + Math.floor(z / 60);
const DR = new Set<EntityKind>(['aircraft', 'helicopter', 'vessel']);
/** How fast a vessel lying still comes round when the wind shifts (a second): most of the way in a minute, and it does not heel to it. */
const SWING = 0.03;
/** How much wider than its model a small craft is drawn, lengths equal: its own beam over the model's, within reason. */
const broad = (t: Track) => { const w = BEAM[t.model], b = Number(t.e.props.beam), l = Number(t.e.props.length); return w && b && l ? Math.max(0.75, Math.min(1.4, (b / l) * (MODELS[t.model].len / w))) : 1; };
const ICAO_W = /^(B76|B77|B78|A33|A34|A35|A30|A31[0]|MD11|DC10|B74|A38|IL96)/, ICAO_R = /^(E1[0-9]|E7|E9[0]|CRJ|E45|E135|E145|E170|E75)/, ICAO_P = /^(DH8|AT[4-7]|DHC|SF34|C402|TECN|P212|PC12|C208|B190|BE[129]|SW4|JS|E120)/, ICAO_B = /^(GL|CL[36]|C25|C5[0-9]|C6[0-9]|C7[0-9]|LJ|F2T|F9|FA|E5|H25|G[A1-9]|GA|ASTR|BE40|HDJT|PRM|PC24|SF50|EA50)/;
export function aircraftModel(type = '', cat = ''): string { if (/^B74|A38|A34/.test(type)) return 'quad'; if (ICAO_W.test(type) || cat === 'A5') return 'wide'; if (ICAO_R.test(type)) return 'regional'; if (ICAO_P.test(type)) return 'prop'; if (ICAO_B.test(type)) return 'bizjet'; if (cat === 'A7' || /^(H60|EC|AS3|B40|B06|R44|R22|S76|A109|A139|B429)/.test(type)) return 'heli'; if (cat === 'A1' || /^(C1|P28|SR2|DA|BE3|M20|PA|C82)/.test(type)) return 'ga'; return cat === 'A2' ? 'bizjet' : 'narrow'; }
/** Compress altitude so cruising traffic stays inside the diorama while approaches remain true. */
export const skyY = (alt: number) => (alt < 250 ? alt : 250 + (alt - 250) * 0.22);
const AIRLINE: [RegExp, string][] = [[/^JBU/, '#1b4f9c'], [/^DAL|^EDV/, '#a3132f'], [/^AAL|^RPA|^ENY|^JIA|^PDT/, '#2f66a8'], [/^UAL/, '#12418c'], [/^SWA/, '#e0a526'], [/^NKS/, '#e5c419'], [/^FFT/, '#2c7a4b'], [/^KAP/, '#2a6ca0'], [/^BAW/, '#1f3c7d'], [/^DLH/, '#1b2f5f'], [/^AFR/, '#2a3f8f'], [/^EIN/, '#1d8a6b'], [/^ICE/, '#173a72'], [/^UAE/, '#b4232c'], [/^QTR/, '#6b2140'], [/^THY/, '#b3202b'], [/^FDX/, '#5b2c86'], [/^UPS/, '#5c3b1e'], [/^ACA|^JZA/, '#b3202b'], [/^VIR/, '#a8182f'], [/^KLM/, '#2f9fd0'], [/^TAP/, '#2e8a4e'], [/^SAS/, '#23357a'], [/^IBE/, '#c8872a'], [/^HAL/, '#5b2a7a'], [/^ASA/, '#1d4f72']];

export class Fleet {
  tracks = new Map<string, Track>(); rail: Record<string, RailRoute> = {}; bus: Record<string, Path[]> = {}; private busNo: Record<string, Path[]> = {}; private road: RoadHit = { d: 0, gx: 0, gz: 0, w: 0, lanes: 0, oneway: false, mat: 0, y: 0 }; private laneAt: LaneAt = { kerb: 0, lw: 0, nl: 0 };
  private ground: Ground = { loaded: (x, z) => (LEAN ? this.loaded(x, z) && (this.saw = true) : this.en.city.groundLoaded(x, z)), height: (x, z) => this.en.city.height(x, z), road: (x, z, y, out, reach) => this.en.city.road(x, z, y, out, reach) }; private trafficAt = 0; private streets = new Map<number, Path[]>(); group = new THREE.Group(); private batch = new Map<string, Batch>(); hidden = new Set<string>(); selected: string | null = null; hover: string | null = null; trails = true; xray = 0; playback = 1; lines: THREE.Group = new THREE.Group(); private dots: THREE.Points; private dotN = 0; private trailMesh: THREE.LineSegments; private wake: THREE.InstancedMesh; private wakeN = 0; private drops = new DepthLines(); private dropC = new THREE.Color(); visible: Track[] = []; show: (t: Track) => boolean = () => true; stationsY = new Map<string, number>();
  private M = new THREE.Matrix4(); private Q = new THREE.Quaternion(); private E = new THREE.Euler(0, 0, 0, 'YXZ'); private V = new THREE.Vector3(); private S = new THREE.Vector3(); private o = { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }; private F = { x: 0, y: 0, z: 0 }; private B = { x: 0, y: 0, z: 0 };
  constructor(private en: Engine) {
    this.group.matrixAutoUpdate = false; en.scene.add(this.group); const N = 3000, g = new THREE.BufferGeometry(); for (const [k, n] of [['position', 3], ['col', 4]] as const) { const a = new THREE.BufferAttribute(new Float32Array(N * n), n); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); }
    this.dots = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: true, uniforms: { ...U }, vertexShader: 'attribute vec4 col; varying vec4 vC; void main(){ vC=col; vec4 mv=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mv; gl_Position.z-=.0006*gl_Position.w; gl_PointSize=8.; }', fragmentShader: 'precision highp float; uniform float uLamps; varying vec4 vC; void main(){ vec2 p=gl_PointCoord*2.-1.; float d=length(p); if(d>1.) discard; float a=smoothstep(1.,.6,d); float r=smoothstep(.62,.5,d); vec3 c=mix(vec3(.98,.97,.94),vC.rgb,r); gl_FragColor=vec4(c*(1.+uLamps*1.6*r),a*vC.a); }' })); this.dots.frustumCulled = false; this.dots.renderOrder = 45; this.group.add(this.dots);
    const tg = new THREE.BufferGeometry(), TN = 40000; for (const [k, n] of [['position', 3], ['col', 4]] as const) { const a = new THREE.BufferAttribute(new Float32Array(TN * n), n); a.setUsage(THREE.DynamicDrawUsage); tg.setAttribute(k, a); }
    this.trailMesh = new THREE.LineSegments(tg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U }, vertexShader: 'attribute vec4 col; varying vec4 vC; void main(){ vC=col; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'precision highp float; uniform float uLamps; varying vec4 vC; void main(){ gl_FragColor=vec4(vC.rgb*(1.+uLamps*.8),vC.a); }' })); this.trailMesh.frustumCulled = false; this.trailMesh.renderOrder = 44; this.group.add(this.trailMesh);
    const wg = new THREE.PlaneGeometry(1, 1); wg.rotateX(-Math.PI / 2); wg.translate(0, 0, 0.5); this.wake = new THREE.InstancedMesh(wg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U }, vertexShader: 'varying vec2 vU; varying vec3 vW; void main(){ vU=vec2(position.x*2.,position.z); vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; gl_Position.z-=.0002*gl_Position.w; }', fragmentShader: COMMON_FRAG + 'varying vec2 vU; varying vec3 vW; void main(){ float x=abs(vU.x),t=vU.y; float arm=exp(-pow((x-.12-t*.8)/(.05+t*.12),2.))*(1.-t); float core=exp(-pow(x/(.16+t*.2),2.))*exp(-t*3.); float n=.45+.8*noise(vW.xz*.05); float a=(arm*.5+core*.65)*n*smoothstep(0.,.03,t); gl_FragColor=vec4(vec3(.85,.9,.92)*(uSunCol*.28+uSkyCol*.9+uLamps*.02),a*.62); }' }), 128); this.wake.frustumCulled = false; this.wake.renderOrder = 6; this.group.add(this.wake); this.group.add(this.drops.mesh); en.scene.add(this.lines);
  }
  /** shapes.json's lines as load() made them before the tile worker did (engine/shapes.ts, City.shapes); tests/shapes.test.ts holds the two together. */
  linesOf(d: any): { rail: Record<string, RailRoute>; bus: Record<string, Path[]> } {
    const rail: Record<string, RailRoute> = {}, bus: Record<string, Path[]> = {};
    // dirs: the timetable direction whose trips run along each line, in its order (-1, or no dirs from an older bake: both ways)
    for (const [id, r] of Object.entries<any>(d.rail)) rail[id] = { ...r, lines: r.lines.map((l: number[], i: number) => new Path(r.type === 'ferry' ? Float32Array.from(l) : despike(Float32Array.from(l)), r.dirs?.[i] ?? -1)) };
    for (const [id, ls] of Object.entries<any>(d.bus)) bus[id] = ls.map((l: number[], j: number) => this.busLine(l, d.kerb?.[id]?.[j]));
    return { rail, bus };
  }
  async load() {
    // a turn of the page between stretches of work, so that no frame waits for all of it
    let t = performance.now(); const turn = async () => { if (SHAPES && performance.now() - t > 5) { await new Promise((r) => setTimeout(r)); t = performance.now(); } };
    const { rail, bus } = SHAPES ? await this.en.city.shapes().then(async (d) => {
      t = performance.now(); const rail: Fleet['rail'] = {}, bus: Fleet['bus'] = {}, path = (l: ReadyLine) => { const P = new Path(l.p, l.dir); P.kerb = l.kerb; return P; };
      for (const [id, r] of Object.entries(d.rail)) { rail[id] = { ...r, lines: r.lines.map(path) }; await turn(); } for (const [id, ls] of Object.entries(d.bus)) { bus[id] = ls.map(path); await turn(); } return { rail, bus };
    }) : this.linesOf(await (await fetch('city/shapes.json?v=' + this.en.city.version)).json());
    // every bus line, by the cells its points fall in: the streets buses drive, for a bus off its own route's (borrow())
    const streets: Fleet['streets'] = new Map(), busNos: Fleet['busNo'] = {}, unDecked: Fleet['unDecked'] = [];
    for (const ls of Object.values(bus)) { await turn(); for (const P of ls) { const seen = new Set<number>(); for (let i = 0; i < P.n; i++) { const c = cellOf(P.p[i * 4], P.p[i * 4 + 1]); if (!seen.has(c)) { seen.add(c); (streets.get(c) ?? streets.set(c, []).get(c)!).push(P); } } } }
    // a route's number names it whatever operator runs it (Sydney's 2509_333 and 2441_333), so a bus whose route id the bake
    // has not seen (a newer timetable's) follows its number's shapes
    for (const [id, ls] of Object.entries(bus)) (busNos[busNo(id)] ??= []).push(...ls);
    const runs = (l: Path, on: (i: number) => boolean) => { for (let i = 0; i < l.n; i++) if (on(i)) { let j = i; while (j + 1 < l.n && on(j + 1)) j++; unDecked.push([l, i, j]); i = j; } };
    await turn(); for (const r of Object.values(rail)) if (r.type !== 'ferry') for (const l of r.lines) runs(l, (i) => l.p[i * 4 + 3] === 2);
    for (const ls of Object.values(bus)) { await turn(); for (const l of ls) runs(l, (i) => l.p[i * 4 + 2] !== -1); }
    // all of it taken up in one turn: a vehicle finds every line or none
    if (SHAPES) await new Promise((r) => setTimeout(r)); this.rail = rail; this.bus = bus; this.streets = streets; this.busNo = busNos; this.unDecked = unDecked;
    this.buildLines(); for (const t of this.tracks.values()) { this.sort(t); this.snap(t, t.x1, t.z1); t.due = true; } this.deckBuilt = -1;
  }
  /** A route's run of points on a bridge or viaduct stands on the deck drawn there. The bake lifts them by LiDAR's height
   *  above the ground, and in a city without LiDAR (Sydney) leaves them on the ground while it draws the decks at guessed
   *  heights: trains crossed the Harbour Bridge on the water under its 53 m deck. So once the ground tiles under a run have
   *  loaded, each of its points below the deck drawn there rises to it: the lowest deck drawn at it, or a few metres to either
   *  side (a timetable's shape strays from the mapped track); the lowest, so a road deck crossing over the line does not lift
   *  it. A point with no deck found takes the height between its run's neighbours that have one. */
  private unDecked: [Path, number, number][] = []; private deckSweep = 0; private deckedAt = 0; private decked = false; private deckBuilt = -1;
  private liftDecks(now: number) {
    if (!this.unDecked.length || now - this.deckSweep < 250) { if (this.decked && now - this.deckedAt > 1500) { this.decked = false; this.deckedAt = now; if (RAISE) this.raiseLines(); else this.buildLines(); } return; }
    this.deckSweep = now; const city = this.en.city; let budget = 300;
    // with no tile built since a sweep that reached the end, no more of the runs' ground has loaded
    if (LEAN) { if (city.built === this.deckBuilt) return; this.deckBuilt = city.built; }
    for (let r = 0; r < this.unDecked.length && budget > 0; r++) {
      const [l, i0, i1] = this.unDecked[r], p = l.p; let ready = true;
      for (let i = i0; i <= i1 && ready; i++) ready = LEAN ? this.loaded(p[i * 4], p[i * 4 + 1]) : city.groundLoaded(p[i * 4], p[i * 4 + 1]);
      if (!ready) continue;
      this.unDecked[r--] = this.unDecked[this.unDecked.length - 1]; this.unDecked.pop(); budget -= i1 - i0 + 1;
      const ys: (number | null)[] = [];
      for (let i = i0; i <= i1; i++) {
        const x = p[i * 4], z = p[i * 4 + 1], j = Math.min(i + 1, l.n - 1), h = Math.max(i - 1, 0), dx = p[j * 4] - p[h * 4], dz = p[j * 4 + 1] - p[h * 4 + 1], L = Math.hypot(dx, dz) || 1;
        let y: number | null | undefined = null;
        for (const off of [0, 3, -3, 6, -6, 10, -10]) { y = city.deck(x - (dz / L) * off, z + (dx / L) * off, true); if (y != null) break; }
        ys.push(y ?? null);
      }
      for (let k = 0; k < ys.length; k++) {
        const i = i0 + k; let y = ys[k];
        if (y === null) { let a = k - 1, b = k + 1; while (a >= 0 && ys[a] === null) a--; while (b < ys.length && ys[b] === null) b++; if (a >= 0 && b < ys.length) y = ys[a]! + ((ys[b]! - ys[a]!) * (k - a)) / (b - a); }
        if (y !== null && y > p[i * 4 + 2] + 1) { p[i * 4 + 2] = y + 0.25; this.decked = true; const R = RAISE ? this.raised.get(l) : undefined; if (R) { R[0] = Math.min(R[0], i); R[1] = Math.max(R[1], i); } else if (RAISE) this.raised.set(l, [i, i]); }
      }
    }
    if (budget <= 0) this.deckBuilt = -1;
  }
  /** Lines whose points have risen since the ribbons were last drawn, and the first and last of those points; and for each rail line
   *  where its ribbon starts: each stretch's first vertex, in the surface's mesh, or the underground's as -1 less it. */
  private raised = new Map<Path, [number, number]>(); private ribbon = new Map<Path, Int32Array>();
  /** The ribbons' heights where decks have been found, in place: everything else about them is as it was. A bus line has none. */
  private raiseLines() {
    const A = (this.lines.children as THREE.Mesh[]).map((m) => m.geometry.getAttribute('position') as THREE.BufferAttribute), over = A[0], under = A[1];
    for (const [l, [i0, i1]] of this.raised) {
      const V = this.ribbon.get(l); if (!V || !over) continue; const p = l.p;
      for (let i = Math.max(0, i0 - 1); i <= Math.min(l.n - 2, i1); i++) { const v = V[i], T = v < 0 ? under : over, k = v < 0 ? -1 - v : v, Y = T.array as Float32Array, a = p[i * 4 + 2] + 1.2, b = p[i * 4 + 6] + 1.2; Y[k * 3 + 1] = Y[k * 3 + 4] = Y[k * 3 + 13] = a; Y[k * 3 + 7] = Y[k * 3 + 10] = Y[k * 3 + 16] = b; T.addUpdateRange(k * 3, 18); T.needsUpdate = true; }
    }
    this.raised.clear();
  }
  /** Route ribbons: quiet on the surface, dashed and seen through the ground where they run underground (depth.ts). */
  private buildLines() {
    this.ribbon.clear(); this.raised.clear();
    for (const m of this.lines.children.slice() as THREE.Mesh[]) { this.lines.remove(m); m.geometry.dispose(); (m.material as THREE.Material).dispose(); }
    const P: number[] = [], C: number[] = [], A: number[] = [], Pu: number[] = [], Cu: number[] = [], Au: number[] = []; const W = 1;
    for (const r of Object.values(this.rail)) { const k = new THREE.Color(r.color), sv = r.type === 'ferry'; for (const l of r.lines) { const p = l.p, V = new Int32Array(Math.max(0, l.n - 1)); this.ribbon.set(l, V); for (let i = 0; i < l.n - 1; i++) { const a = i * 4, b = a + 4, dx = p[b] - p[a], dz = p[b + 1] - p[a + 1], L = Math.hypot(dx, dz) || 1, nx = -dz / L, nz = dx / L, u = p[a + 3] === 1 || p[b + 3] === 1, O = u ? Pu : P, K = u ? Cu : C, Q = u ? Au : A; V[i] = u ? -1 - O.length / 3 : O.length / 3; const q = (e: number, sd: number, s: number) => { O.push(p[e], p[e + 2] + (sv ? 0.8 : 1.2), p[e + 1]); K.push(k.r, k.g, k.b); Q.push(nx * sd * W, nz * sd * W, s, sv ? 1 : r.type === 'commuter' || r.type === 'intercity' ? 2 : r.type === 'silverline' ? 3 : 0); }; q(a, 1, l.s[i]); q(a, -1, l.s[i]); q(b, 1, l.s[i + 1]); q(b, 1, l.s[i + 1]); q(a, -1, l.s[i]); q(b, -1, l.s[i + 1]); } } }
    const mk = (p: number[], c: number[], a: number[], under: boolean) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('col', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('ex', new THREE.Float32BufferAttribute(a, 4)); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, ...(under ? GLASS : { transparent: true, depthWrite: false }), uniforms: { ...U, uMpp: { value: 1 }, uUnder: { value: under ? 1 : 0 } }, vertexShader: 'attribute vec3 col; attribute vec4 ex; uniform float uMpp; varying vec3 vC; varying float vS,vK; void main(){ float w=max(ex.w==1.?1.:1.6,uMpp*(ex.w==1.?.5:ex.w==2.?.9:ex.w==3.?.8:1.25)); vC=col; vS=ex.z; vK=ex.w; vec3 p=position; p.xz+=ex.xy*w; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); gl_Position.z-=.0007*gl_Position.w; }', fragmentShader: 'precision highp float; uniform float uMpp,uUnder,uLamps,uXray; varying vec3 vC; varying float vS,vK; void main(){ float a=smoothstep(.35,2.6,uMpp)*.55; if(uUnder>.5){ float d=step(.45,fract(vS/(uMpp*9.))); a=mix(a*.30*mix(.12,1.,d),.95,uXray); } else a=max(a,uXray*.9); if(vK==1.){ float d=step(.5,fract(vS/(uMpp*10.))); a*=.1*d*(1.-.6*uLamps); } if(vK==2.) a*=.75; vec3 col=vK==1.?mix(vC,vec3(.72,.86,.92),.55):vC; gl_FragColor=vec4(col*(1.+uLamps*(vK==1.?-.5:.12)+uXray*.6),a); }' })); m.frustumCulled = false; m.userData.under = under; m.renderOrder = under ? UNDER.line[0] : 20; this.lines.add(m); };
    mk(P, C, A, false); mk(Pu, Cu, Au, true);
  }
  set(e: Entity, dur?: number) {
    if (!MOVING.has(e.kind)) return; const now = performance.now(), x = toX(e.lon), z = toZ(e.lat), air = e.kind === 'aircraft' || e.kind === 'helicopter'; let t = this.tracks.get(e.id); const ground = air && e.props.onGround === true, y = air ? (ground ? -2 : Math.max(0, e.alt ?? 0)) : -1;
    if (!t) { t = { e, kind: e.kind, x, y: 0, z, hd: e.heading ?? 0, path: null, s: 0, s0: 0, s1: 0, x0: x, z0: z, y0: y, x1: x, z1: z, y1: y, t0: now, T: 1, sgn: 1, lastFix: e.t, gap: 8000, u: 0, vx: 0, vz: 0, vy: 0, seed: Math.random(), color: new THREE.Color(), model: '', born: now, trail: new Float32Array(0), tn: 0, ti: 0, tt: 0, fade: 0, speed: e.speed ?? 0, fixes: 1, bx: x, bz: z, lat: 0, latT: 0, kerb: 0, lw: 0, nl: 0, roadAt: 0, inward: 0, back: 0, backT: 0, stopAt: (e.speed ?? 1) < STILL ? e.t : 0, alpha: e.basis === 'estimated' ? GUESSED : 1, along: null, alongAt: 0, len: 1, px: 1, air: false, dr: false, road: false, rl: false, every: true, tot: this.total, turn: turns++, ci: 0, vel: 0, due: true, no0: 1, no1: 0, noAt: -1, noP: null, noS: 0, tb: null }; this.tracks.set(e.id, t); this.style(t); this.snap(t, x, z); t.s = t.s0 = t.s1; if (air && y >= 0) t.y = skyY(y); return; }
    if (this.cull > 1 || FAR > 1) this.fresh(t); t.due = true; t.e = e; this.style(t); t.speed = e.speed ?? t.speed; if (e.t === t.lastFix && x === t.x1 && z === t.z1) return; const g = Math.max(800, e.t - t.lastFix); t.gap = t.gap * 0.6 + Math.min(g, 30000) * 0.4; t.lastFix = e.t; t.fixes++;
    if (DR.has(e.kind)) { const v = e.speed ?? 0, h = ((e.heading ?? t.hd) * Math.PI) / 180; t.vx = Math.sin(h) * v; t.vz = -Math.cos(h) * v; t.vy = Number(e.props.vr ?? 0) || 0; t.x1 = x; t.z1 = z; t.y1 = y; t.t0 = now; t.T = dur ?? Math.min(2500, t.gap); t.x0 = t.x; t.z0 = t.z; t.y0 = t.y; return; }
    const ox = t.bx, oz = t.bz; t.x0 = ox; t.z0 = oz; t.x1 = x; t.z1 = z; t.t0 = now; t.T = dur ?? (e.basis === 'estimated' ? GUESS_MS : Math.min(22000, Math.max(3000, t.gap * 1.08))); const op = t.path, w = DRIVE.has(t.kind) ? this.wayOf(t, x, z) : null; this.snap(t, x, z, w);
    // on a new line it starts from where it is drawn, matched to the pass of the line its fix is on, the way it goes
    if (t.path && t.path === op) t.s0 = t.s; else if (t.path) { const [s, d] = t.path.project(ox, oz, t.s1, w?.[0] ?? 0, w?.[1] ?? 0); t.s0 = d < 260 ? s : t.s1; t.s = t.s0; }
    // a bus its line would send further and faster than it can go is on the wrong line, or the wrong pass of it: it goes off it (borrow(), glide())
    if (t.path && DRIVE.has(t.kind) && !runnable(Math.abs(t.s1 - t.s0), Math.hypot(x - ox, z - oz), Math.max(t.T, g) / 1000)) t.path = null;
    if (t.path) { const ds = t.s1 - t.s0; if (Math.abs(ds) > 2500) t.s0 = t.s1; else if (Math.abs(ds) > (t.path === op ? 12 : 6)) t.sgn = Math.sign(ds); }
    if (DRIVE.has(t.kind)) { const still = e.speed != null ? e.speed < STILL : Math.hypot(x - ox, z - oz) < 3; t.stopAt = still ? t.stopAt || e.t : 0; }
    if (!t.path && DRIVE.has(t.kind) && !this.borrow(t, ox, oz, x, z, e.heading)) this.glide(t, ox, oz, x, z, e);
    // on a new line, it starts from where it is drawn, and takes up the new line's lane from there
    if (DRIVE.has(t.kind) && t.path && t.path !== op) { const o = t.path.at(t.s0, this.o), sg = t.sgn; t.lat = Math.max(-15, Math.min(15, (t.x - o.x) * o.tz * sg - (t.z - o.z) * o.tx * sg)); }
    t.vel = (Math.max(t.path ? Math.abs(t.s1 - t.s0) : 0, Math.hypot(x - ox, z - oz)) / t.T) * 1000;
    this.ownWay(t); this.hold(t); if (Math.hypot(x - ox, z - oz) > 4000) { t.x = t.x0 = t.bx = x; t.z = t.z0 = t.bz = z; }
  }
  /** A vehicle's direction of travel: the feed's direction_id, or else -1. */
  private dirOf(t: Track) { const d = t.e.props.dir; return typeof d === 'number' && d >= 0 ? d : -1; }
  /** On a line drawn for its own direction a vehicle of that direction runs forwards along it, whatever its fixes jitter. */
  private ownWay(t: Track) { const d = this.dirOf(t); if (t.path && t.path.dir >= 0 && d >= 0) t.sgn = t.path.dir === d ? 1 : -1; }
  /** A train or tram waits at its stop where it is, and never backs along its own track: a fix that says it is stopped, within
   *  25 m, or one a little behind it on a line drawn for its direction (a fix's error, up to 40 m), leaves it standing. */
  private hold(t: Track) {
    if (!t.path || t.kind === 'ferry' || !this.rail[String(t.e.props.route)]) return;
    const ds = (t.s1 - t.s0) * t.sgn;
    if ((t.e.props.status === 'STOPPED_AT' && Math.abs(ds) < 25) || (t.path.dir >= 0 && this.dirOf(t) === t.path.dir && ds < 0 && ds > -40)) t.s1 = t.s0;
  }
  /** How far a rail vehicle stands to the left of its line's drawn centre, in metres: Sydney's and Melbourne's trains and trams
   *  keep left. A line drawn once for both directions has its two tracks about 3.6 m (light rail, trams) or 4 m (trains) apart, so
   *  each runs half that to the left; a line drawn for one direction is its track already. Drawn larger than life (scaleOf), two
   *  vehicles stand apart by as much more as they are wider, so they pass each other rather than through. Ferries share a course. */
  keepLeft(t: Track, sc: number) {
    if (!t.path || t.kind === 'ferry' || t.kind === 'silverline' || !this.rail[String(t.e.props.route)]) return 0;
    const h = t.kind === 'lightrail' || t.kind === 'tram' || t.kind === 'subway' ? 1.8 : 2;
    return t.path.dir >= 0 ? h * (sc - 1) : h * sc;
  }
  /** A bus line from shapes.json (its direction, then x, z, y a point) and its kerb (tenths of a metre a point), with the
   *  timetable's spikes dropped and its corners rounded (despike.ts), the kerb carried along with its points. */
  private busLine(l: number[], kerb: number[] | undefined): Path {
    const n = (l.length - 1) / 3, p = new Float32Array(n * 4); for (let i = 0; i < n; i++) { p[i * 4] = l[1 + i * 3]; p[i * 4 + 1] = l[2 + i * 3]; p[i * 4 + 2] = l[3 + i * 3]; }
    const keep = spikeless(p), q = keep ? pick(p, keep) : p, r = rounded(q), P = new Path(r.p, l[0]);
    if (kerb?.length === n) { const k = Float32Array.from(keep ? keep.map((i) => kerb[i]) : kerb, (v) => v / 10); P.kerb = along(q, k, r.at); }
    return P;
  }
  /** Off its own route's shapes, a bus follows any bus line that runs by both its last place and its new fix, the way it
   *  heads, no more than twice as far as straight between them: the lines of every route together map the streets buses drive,
   *  where a straight glide from fix to fix (up to 300 m apart) crossed Hyde Park and cut through blocks. */
  private borrow(t: Track, x0: number, z0: number, x1: number, z1: number, h: number | undefined): boolean {
    const chord = Math.hypot(x1 - x0, z1 - z0); if (chord < 8 || chord > 2000) return false;
    const hx = h != null ? Math.sin((h * Math.PI) / 180) : 0, hz = h != null ? -Math.cos((h * Math.PI) / 180) : 0;
    let best: Path | null = null, bk = Infinity, b0 = 0, b1 = 0; const seen = new Set<Path>();
    const near: Path[] = []; for (const ox of [-25, 25]) for (const oz of [-25, 25]) for (const P of this.streets.get(cellOf(x1 + ox, z1 + oz)) ?? []) if (!seen.has(P)) { seen.add(P); near.push(P); }
    for (const P of near) {
      const [s1, d1] = P.project(x1, z1); if (d1 > 25) continue;
      const [s0, d0] = P.project(x0, z0); if (d0 > 30) continue;
      const ds = s1 - s0; if (Math.abs(ds) < chord * 0.5 || Math.abs(ds) > Math.max(chord * 2, chord + 150)) continue;
      if (h != null) { const o = P.at(s1, this.o); if ((o.tx * hx + o.tz * hz) * Math.sign(ds) < 0.5) continue; }
      const k = d0 + d1 + 0.2 * Math.abs(ds); if (k < bk) { bk = k; best = P; b0 = s0; b1 = s1; }
    }
    if (!best) return false;
    t.path = best; t.s = t.s0 = b0; t.s1 = b1; t.sgn = Math.sign(b1 - b0) || 1; return true;
  }
  /** The way a bus is going, a unit vector, to match it to the pass of its line that runs that way: its heading while it moves;
   *  else the way from where it is drawn to its fix, if that is far enough to tell; else the way it runs along its line. */
  private wayOf(t: Track, x: number, z: number): [number, number] | null {
    const e = t.e, moving = e.speed != null ? e.speed >= STILL : true;
    if (e.heading != null && moving && (e.heading !== 0 || (e.speed ?? 0) > 0)) { const h = (e.heading * Math.PI) / 180; return [Math.sin(h), -Math.cos(h)]; }
    const dx = x - t.bx, dz = z - t.bz, d = Math.hypot(dx, dz); if (t.fixes > 1 && d > 15) return [dx / d, dz / d];
    if (t.path) { const o = t.path.at(t.s, this.o); return [o.tx * t.sgn, o.tz * t.sgn]; }
    return null;
  }
  private snap(t: Track, x: number, z: number, w?: [number, number] | null) {
    const r = String(t.e.props.route ?? ''), rr = this.rail[r], list = rr ? rr.lines : this.bus[r] ?? (DRIVE.has(t.kind) ? this.busNo[busNo(r)] : undefined); if (!list || t.kind === 'shuttle') { t.path = null; return; } const lim = rr ? (rr.type === 'ferry' ? 500 : 130) : 42, dir = t.e.props.dir as number; let best: Path | null = null, bd = Infinity, bs = 0;
    // a rail line's two directions lie a few metres apart, closer than a fix's error, so the direction picks the track: the feed's,
    // or failing that the way the vehicle points (its heading, or its travel along the line it is on), against each line's order
    const known = typeof dir === 'number' && dir >= 0, cur = t.path ? t.path.at(t.s, { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }) : null, h = ((t.e.heading ?? 0) * Math.PI) / 180;
    const way: [number, number] | null = known ? null : t.e.heading != null ? [Math.sin(h), -Math.cos(h)] : cur && t.fixes > 1 ? [cur.tx * t.sgn, cur.tz * t.sgn] : null;
    const bw = rr ? null : w === undefined ? (DRIVE.has(t.kind) ? this.wayOf(t, x, z) : null) : w;
    for (const p of list) {
      const [s, d] = p.project(x, z, p === t.path ? t.s : -1, bw?.[0] ?? 0, bw?.[1] ?? 0); let k = d + (p === t.path ? -14 : 0);
      if (p.dir >= 0 && known && p.dir !== dir) k += rr ? 60 : 9;
      else if (p.dir >= 0 && rr && way) { const o = p.at(s, this.o); if (o.tx * way[0] + o.tz * way[1] < 0) k += 40; }
      if (k < bd) { bd = k; best = p; bs = s; }
    } if (!best || bd > lim) { t.path = null; return; }
    const fresh = t.path !== best; t.path = best; t.s1 = bs; if (fresh) { const o = best.at(bs, this.o); if (t.fixes <= 1 || !t.sgn || best.dir >= 0) { if (best.dir >= 0 && known) t.sgn = best.dir === dir ? 1 : -1; else { const h = ((t.e.heading ?? t.hd) * Math.PI) / 180; t.sgn = o.tx * Math.sin(h) - o.tz * Math.cos(h) >= 0 ? 1 : -1; } } }
  }
  /** A bus off every route's line follows one laid between its last place and its new fix, so it still runs along a line, its
   *  lane read off the roads under it as on any other: round the corner it turned at, where its heading then and now meet
   *  between them (corner()); along the road under its fix where it stands, or where the fix lies across the way it heads
   *  (sideways error in a fix; its reported heading, noise when it stands, turned it across the road: alongRoad()); else straight. The fix itself is moved onto the
   *  nearest road within 30 m where none is drawn under it (a fix in a park). */
  private glide(t: Track, x0: number, z0: number, x1: number, z1: number, e: Entity) {
    [x1, z1] = this.onRoad(x1, z1);
    const known = e.heading != null && (e.heading !== 0 || (e.speed ?? 0) > 0), h = (((known ? e.heading! : t.hd) * Math.PI) / 180), hx = Math.sin(h), hz = -Math.cos(h);
    const ex = x1 - x0, ez = z1 - z0, chord = Math.hypot(ex, ez), ahead = ex * hx + ez * hz;
    let pts: [number, number][], s0 = 0;
    const via = known && !t.stopAt && chord >= 15 ? corner(x0, z0, t.hd, x1, z1, e.heading!) : null;
    if (via) pts = [[x0, z0], via, [x1, z1]];
    else if (t.stopAt || chord < 3 || ahead < chord * 0.5) { const [ax, az] = this.alongRoad(x1, z1, hx, hz), a = ex * ax + ez * az, L = Math.max(4, a); pts = [[x1 - ax * L, z1 - az * L], [x1, z1]]; s0 = L - Math.max(0, a); }
    else pts = [[x0, z0], [x1, z1]];
    const P = new Path(rounded(Float32Array.from(pts.flatMap(([x, z]) => [x, z, -1, 0]))).p); P.temp = true;
    t.path = P; t.sgn = 1; t.s = t.s0 = Math.max(0, Math.min(P.len, s0)); t.s1 = P.len;
  }
  /** The way a bus standing at (x, z), reported heading (hx, hz), stands: along the road under it, the way nearer its heading
   *  (roadWay()); its heading where no road that runs near it is drawn there, or its ground has not loaded. */
  private alongRoad(x: number, z: number, hx: number, hz: number): [number, number] {
    const city = this.en.city, R = this.road; if (!city.groundLoaded(x, z) || !city.road(x, z, city.height(x, z) + 0.25, R, 40)) return [hx, hz];
    return roadWay(R, hx, hz) ?? [hx, hz];
  }
  /** The way along the road under a standing bus at (x, z) that runs within 30 degrees of its line's way (wx, wz), or null. */
  private standWay(x: number, z: number, wx: number, wz: number): [number, number] | null {
    const city = this.en.city, R = this.road; if (!city.groundLoaded(x, z) || !city.road(x, z, city.height(x, z) + 0.25, R, 40)) return null;
    return roadWay(R, wx, wz, 0.87);
  }
  /** The nearest place on a drawn road to (x, z), within 30 m: (x, z) itself where a road is under it, or its ground has not loaded. */
  private onRoad(x: number, z: number): [number, number] {
    const city = this.en.city, R = this.road; if (!city.groundLoaded(x, z)) return [x, z]; const y = city.height(x, z) + 0.25;
    if (city.road(x, z, y, R, 40)) return [x, z];
    for (const r of [4, 8, 12, 18, 24, 30]) for (let a = 0; a < 8; a++) { const px = x + Math.cos((a * Math.PI) / 4) * r, pz = z + Math.sin((a * Math.PI) / 4) * r; if (city.road(px, pz, y, R, 40) && R.w > 0) return [px, pz]; }
    return [x, z];
  }
  /** A bus is where its line puts it, how far along that the fixes say (their sideways error is no matter), moved left of the
   *  line into its lane: the kerb lane its line's LaneLine reads off the drawn roads there, or else shapes.json's kerb, or half a
   *  lane (none on a line laid between fixes), less the lanes in that traffic puts it (traffic()). It changes lane, or takes up a
   *  new line's lane, over a second or two; it stands back in a queue along its line. Drawn larger than life (scaleOf), it keeps
   *  half its width or more to the left, so it passes the other way's. */
  private drive(t: Track, k: number, now: number, dt: number, sc: number) {
    const p = t.path!, o = this.o, city = this.en.city, L = this.laneAt;
    t.s = t.s0 + (t.s1 - t.s0) * k; p.at(t.s, o); t.bx = o.x; t.bz = o.z;
    const run = k < 1 && this.playback > 0 ? Math.abs(t.s1 - t.s0) / (t.T / 1000) / this.playback : 0; t.alpha += (faintness(run, t.e.speed ?? 0) - t.alpha) * (1 - Math.exp(-dt * 4));
    const e = 1 - Math.exp(-dt * 2.5); t.back += (t.backT - t.back) * e;
    const s = Math.max(0, Math.min(p.len, t.s - t.sgn * t.back)); p.at(s, o);
    if ((p.lanes ??= new LaneLine(p, this.ground)).at(s, t.sgn, L)) { t.kerb = L.kerb; t.lw = L.lw; t.nl = L.nl; t.roadAt = now; }
    else { const b = p.kerbAt(s); t.kerb = p.temp ? 0 : b < 0 ? 1.8 : b; t.nl = 0; }
    t.latT = t.kerb - t.inward; t.lat += (t.latT - t.lat) * e;
    const kl = (sc > 1 ? Math.max(t.lat, 1.4 * sc) : t.lat) * t.sgn; t.x = o.x + o.tz * kl; t.z = o.z - o.tx * kl; t.y = o.y === -1 ? city.height(o.x, o.z) + 0.25 : o.y; t.u = o.u;
    // standing, it faces along the road under it, as a bus at a stop stands by the kerb, where its line runs a little askew of it
    let wx = o.tx * t.sgn, wz = o.tz * t.sgn; if (!t.stopAt) t.along = null; else { if (now - t.alongAt > 1000) { t.alongAt = now; t.along = this.standWay(t.x, t.z, wx, wz); } if (t.along) [wx, wz] = t.along; }
    const hd = Math.atan2(wx, -wz) * 57.2958, dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; t.hd += dh * (1 - Math.exp(-dt * 7));
  }
  /** Buses near enough to have their road found keep out of each other's way (arrange()), five times a second. */
  private traffic(now: number) {
    if (now - this.trafficAt < 200) return; this.trafficAt = now; const cars: Car[] = [], of: Track[] = [];
    for (const t of this.tracks.values()) {
      if (!DRIVE.has(t.kind)) continue; if (t.nl && t.tot !== this.total) this.fresh(t);
      if (!t.nl || now - t.roadAt > 3000) { t.inward = 0; t.backT = 0; continue; }
      const h = (t.hd * Math.PI) / 180; cars.push({ x: t.bx, z: t.bz, dx: Math.sin(h), dz: -Math.cos(h), kerb: t.kerb, lw: t.lw, nl: t.nl, len: MODELS[t.model].len, stopAt: t.stopAt, inward: 0, back: 0 }); of.push(t);
    }
    arrange(cars); for (let i = 0; i < cars.length; i++) { of[i].inward = cars[i].inward; of[i].backT = cars[i].back; }
  }
  /** The buses and trams on the roads in view, as large as they are drawn, for the simulated cars to make way for (engine/cars.ts). */
  onRoads(): Live[] {
    const mpp = this.en.mpp, out: Live[] = []; for (const t of this.visible) { if (t.u === 1 || !(DRIVE.has(t.kind) || t.kind === 'tram' || t.kind === 'lightrail')) continue; const sc = this.scaleOf(t, mpp), h = (t.hd * Math.PI) / 180; out.push({ x: t.x, z: t.z, dx: Math.sin(h), dz: -Math.cos(h), half: (MODELS[t.model].len * sc) / 2, wide: 1.3 * sc }); } return out;
  }
  private style(t: Track) {
    const e = t.e, p = e.props, cs = String(p.callsign ?? ''), nsw = e.source.startsWith('tfnsw'), vic = e.source.startsWith('tv-'); let c = String(p.color ?? '');
    switch (e.kind) { case 'subway': t.model = 'subway'; break; case 'lightrail': t.model = nsw ? 'tram' : 'trolley'; break;
      // Sydney: every Sydney Trains and NSW TrainLink electric train is double-deck; Metro trains are single-deck
      // Melbourne: Metro Trains and V/Line run single-deck trains; its trams are a kind of their own
      case 'suburban': case 'intercity': t.model = vic ? 'metro' : 'doubledeck'; c ||= '#F6891F'; break; case 'tram': t.model = 'tram'; c ||= '#78BE20'; break; case 'metro': t.model = 'metro'; c ||= '#168388'; break; case 'commuter': t.model = 'coach'; c ||= '#80276C'; break; case 'amtrak': t.model = 'coach'; c ||= '#1c5c8c'; break; case 'bus': t.model = p.body === 'articulated' ? 'artic' : p.body === 'double-decker' ? 'decker' : 'bus'; c ||= '#FFC72C'; break; case 'silverline': t.model = 'artic'; c = '#8a959c'; break; case 'shuttle': t.model = 'shuttle'; c ||= '#b5653a'; break; case 'ferry': if (nsw) { t.model = p.fleet === 'Emerald' && EMERALD_2.has(String(p.vehicle)) ? 'emerald2' : SF_CLASS[String(p.fleet)] ?? (p.fleet ? 'sferry' : 'ferry'); c ||= '#00774B'; } else { t.model = 'ferry'; c = '#2f86a6'; } break; case 'helicopter': t.model = 'heli'; c ||= '#c25b3a'; break; case 'aircraft': t.model = aircraftModel(String(p.type ?? ''), String(p.category ?? '')); c = AIRLINE.find(([r]) => r.test(cs))?.[1] ?? c; c ||= '#7d8a94'; break;
      case 'vessel': t.model = typeof p.model === 'string' && MODELS[p.model] ? p.model : p.class === 'navy' ? navyModel(t.e.label, p.mmsi, p.length) : p.class === 'sailing' || /^(sv )?james craig$/i.test(t.e.label) ? sailModel(t.e.label, p, e.speed) : p.class === 'police' ? ((Number(p.length) || 19) < 13 ? 'policeboat' : 'police') : p.class === 'cruise' ? cruiseModel(t.e.label) : p.class === 'container' ? boxModel(t.e.label, p.length) : p.class === 'tanker' ? tankerModel(t.e.label, p.length) : ({ cargo: 'container', container: 'container', tanker: 'tanker', tug: 'tug', pilot: 'boat', passenger: 'ferry', ferry: 'ferry', cruise: 'cruise', fishing: 'fishing', research: 'fishing' } as any)[String(p.class)] ?? 'boat'; c ||= ({ cargo: '#3a5a7a', container: '#3a5a7a', tanker: '#9a4a38', tug: '#c98a2b', cruise: '#2f6da8', navy: '#9ea4a6', museum: '#868e89', sailing: '#e8dcc0', fishing: '#3d7d78', police: '#1e3c9c' } as any)[String(p.class)] ?? '#56707f'; break; }
    if (c) t.color.set(c); this.sort(t);
  }
  /** What of a vehicle's kind, model and route each frame asks, kept on it. */
  private sort(t: Track) {
    t.air = t.kind === 'aircraft' || t.kind === 'helicopter'; t.dr = DR.has(t.kind); t.road = DRIVE.has(t.kind); t.rl = !!this.rail[String(t.e.props.route)]; t.every = t.dr || t.kind === 'ferry';
    t.len = t.kind === 'vessel' ? Math.max(8, Number(t.e.props.length) || 20) : MODELS[t.model].len; t.px = this.pxOf(t);
  }
  drop(id: string) { this.tracks.delete(id); if (this.selected === id) this.selected = null; }
  clear() { this.tracks.clear(); }
  pos(id: string): THREE.Vector3 | null { const t = this.tracks.get(id); return t ? new THREE.Vector3(t.x, t.y, t.z) : null; }
  private b(k: string, look: Look) { const key = k + (look === 'ghost' ? '!' : look === 'faint' ? '~' : ''); let b = this.batch.get(key); if (!b) this.batch.set(key, (b = new Batch(MODELS[k].geo, look, this.group, (o, old) => { const c = this.en.casters, i = old ? c.indexOf(old) : -1; if (i >= 0) c[i] = o; else c.push(o); }))); return b; }
  /** visual exaggeration so miniatures stay legible as the view widens */
  scaleOf(t: Track, mpp: number): number { const L = t.kind === 'vessel' ? Math.max(8, Number(t.e.props.length) || 20) : MODELS[t.model].len, air = t.kind === 'aircraft' || t.kind === 'helicopter'; const px = air ? (t.model === 'ga' || t.model === 'heli' ? 14 : 22) : t.kind === 'ferry' ? 20 : t.kind === 'vessel' ? 15 : t.kind === 'bus' || t.kind === 'shuttle' ? 9.5 : t.kind === 'commuter' || t.kind === 'amtrak' || t.kind === 'suburban' || t.kind === 'intercity' ? 11 : 10; return Math.max(1, Math.min((px * mpp) / L, air ? 46 : 16)); }
  private pxOf(t: Track): number { const air = t.kind === 'aircraft' || t.kind === 'helicopter'; return air ? (t.model === 'ga' || t.model === 'heli' ? 14 : 22) : t.kind === 'ferry' ? 20 : t.kind === 'vessel' ? 15 : t.kind === 'bus' || t.kind === 'shuttle' ? 9.5 : t.kind === 'commuter' || t.kind === 'amtrak' || t.kind === 'suburban' || t.kind === 'intercity' ? 11 : 10; }
  private scale(t: Track, mpp: number): number { return Math.max(1, Math.min((t.px * mpp) / t.len, t.air ? 46 : 16)); }
  /** update() as it was before the switches above: every vehicle, every frame. */
  private updateOld(now: number, dt: number, skew: number) {
    const mpp = this.en.mpp, city = this.en.city, o = this.o, fr = this.en.frustum, sph = new THREE.Sphere(); this.visible.length = 0; this.bodies.clear(); this.dotN = 0; this.wakeN = 0; const dp = this.dots.geometry.getAttribute('position') as THREE.BufferAttribute, dc = this.dots.geometry.getAttribute('col') as THREE.BufferAttribute, dotA = Math.min(1, Math.max(0, (mpp - 4.5) / 6)), srv = Date.now() + skew, tide = U.uLevel.value;
    const tp = this.trailMesh.geometry.getAttribute('position') as THREE.BufferAttribute, tc = this.trailMesh.geometry.getAttribute('col') as THREE.BufferAttribute; let tn = 0;
    this.liftDecks(now); this.traffic(now);
    const over = this.xray ? 1 : 0; this.drops.mesh.renderOrder = UNDER.drop[over]; for (const [k, b] of this.batch) if (k.endsWith('!')) b.mesh.renderOrder = UNDER.train[over];
    for (const m of this.lines.children as THREE.Mesh[]) { (m.material as THREE.ShaderMaterial).uniforms.uMpp.value = mpp; if (m.userData.under) m.renderOrder = UNDER.line[over]; }
    for (const t of this.tracks.values()) {
      const k = Math.min(1, (now - t.t0) / t.T), px = t.x, pz = t.z; let pitch = 0, bank = 0;
      if (DR.has(t.kind)) {
        const age = Math.min(25, Math.max(0, (this.playback !== 1 ? 0 : (srv - t.lastFix) / 1000))), tx = t.x1 + t.vx * age, tz = t.z1 + t.vz * age, e = 1 - Math.exp(-dt * (this.playback !== 1 ? 5 : 1.6)); if (Math.hypot(tx - t.x, tz - t.z) > 6000) { t.x = tx; t.z = tz; } if (this.playback !== 1) { t.x = t.x0 + (t.x1 - t.x0) * k; t.z = t.z0 + (t.z1 - t.z0) * k; } else { t.x += t.vx * dt; t.z += t.vz * dt; t.x += (tx - t.x) * e; t.z += (tz - t.z) * e; }
        const hd = t.e.heading ?? t.hd, dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; const lies = !!t.e.props.lies; t.hd += dh * (1 - Math.exp(-dt * (lies ? SWING : 2))); bank = lies ? 0 : Math.max(-0.4, Math.min(0.4, dh * 0.03));
        if (t.kind === 'vessel') t.y = tide + Math.sin(now * 0.001 + t.seed * 9) * 0.12; else { const alt = t.y1 === -2 ? -2 : t.y1 + t.vy * age, g = city.height(t.x, t.z), ty = alt === -2 ? g + 0.1 : Math.max(g + 0.1, skyY(alt)); t.y += (ty - t.y) * (1 - Math.exp(-dt * 1.2)); pitch = alt === -2 ? 0 : Math.max(-0.12, Math.min(0.25, t.vy * 0.016)); if (alt === -2) bank = 0; }
      } else if (t.path && DRIVE.has(t.kind)) { this.drive(t, k, now, dt, this.scaleOf(t, mpp));
      } else if (t.path) {
        t.s = t.s0 + (t.s1 - t.s0) * k; t.path.at(t.s, o); const kl = this.keepLeft(t, this.scaleOf(t, mpp)) * t.sgn; t.x = o.x + o.tz * kl; t.z = o.z - o.tx * kl; t.y = o.y === -1 ? city.height(o.x, o.z) + 0.25 : t.kind === 'ferry' ? tide : o.y; t.u = o.u; let hd = Math.atan2(o.tx * t.sgn, -o.tz * t.sgn) * 57.2958; const dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; t.hd += dh * (1 - Math.exp(-dt * 7));
      } else { t.x = t.x0 + (t.x1 - t.x0) * k; t.z = t.z0 + (t.z1 - t.z0) * k; t.u = 0; t.y = t.kind === 'ferry' ? tide : Math.max(city.height(t.x, t.z), 0) + 0.25; const mv = Math.hypot(t.x1 - t.x0, t.z1 - t.z0); const hd = mv > 8 ? Math.atan2(t.x1 - t.x0, -(t.z1 - t.z0)) * 57.2958 : (t.e.heading ?? t.hd); const dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; t.hd += dh * (1 - Math.exp(-dt * 3)); }
      if (!DR.has(t.kind) && !(t.path && DRIVE.has(t.kind))) { t.bx = t.x; t.bz = t.z; t.alpha += ((t.e.basis === 'estimated' ? GUESSED : 1) - t.alpha) * (1 - Math.exp(-dt * 2)); }
      if (!this.show(t)) continue; t.fade = Math.min(1, t.fade + dt * 1.5); const sc = this.scaleOf(t, mpp), model = MODELS[t.model]; const air = t.kind === 'aircraft' || t.kind === 'helicopter';
      if (this.trails && (air || t.kind === 'ferry' || t.kind === 'vessel')) { const dtm = air ? 700 : 2500, cap = air ? 110 : 90; if (now - t.tt > dtm / Math.max(1, this.playback)) { t.tt = now; if (Math.hypot(px - t.x, pz - t.z) < 3000 && (t.tn === 0 || Math.hypot(t.trail[((t.ti + cap - 1) % cap) * 3] - t.x, t.trail[((t.ti + cap - 1) % cap) * 3 + 2] - t.z) > (air ? 18 : 5))) { if (!t.trail.length) t.trail = new Float32Array(cap * 3); t.trail.set([t.x, t.y + (air ? 2 * sc : 0.8) - (air ? 0 : tide), t.z], t.ti * 3); t.ti = (t.ti + 1) % cap; t.tn = Math.min(cap, t.tn + 1); } } const L = t.tn; if (L > 1 && (!t.e.props.onGround || !air)) { let lx = t.x, ly = t.y + (air ? 2 * sc : 0.8), lz = t.z; for (let i = 1; i <= L && tn < 39990; i++) { const j = ((t.ti - i + cap) % cap) * 3, a = (1 - i / (L + 1)) ** 1.5 * (t.e.id === this.selected ? 0.95 : 0.42) * t.fade; if (Math.hypot(lx - t.trail[j], lz - t.trail[j + 2]) < 2500) { tp.setXYZ(tn, lx, ly, lz); tp.setXYZ(tn + 1, t.trail[j], t.trail[j + 1] + (air ? 0 : tide), t.trail[j + 2]); tc.setXYZW(tn, 0.95, 0.95, 0.92, a); tc.setXYZW(tn + 1, 0.95, 0.95, 0.92, a * 0.95); tn += 2; } lx = t.trail[j]; ly = t.trail[j + 1] + (air ? 0 : tide); lz = t.trail[j + 2]; } } }
      sph.center.set(t.x, t.y, t.z); sph.radius = model.len * sc * 6; if (!fr.intersectsSphere(sph)) continue; this.visible.push(t); const sel = t.e.id === this.selected ? 1 : t.e.id === this.hover ? 0.6 : 0, ghost = t.u === 1;
      if (dotA > 0.01 && !air && this.dotN < 3000) { dp.setXYZ(this.dotN, t.x, t.y + 4 * sc, t.z); dc.setXYZW(this.dotN++, t.color.r, t.color.g, t.color.b, dotA * t.fade * t.alpha * (t.kind === 'bus' ? 0.75 : 1) * (ghost ? 0.6 : 1)); }
      if (t.path && this.rail[String(t.e.props.route)] && t.kind !== 'ferry' && t.kind !== 'silverline') this.consist(t, sc, sel, ghost);
      else { const sx = t.kind === 'vessel' ? (Math.max(8, Number(t.e.props.length) || 20) / model.len) * sc : sc; this.E.set(pitch, (-t.hd * Math.PI) / 180, -bank); this.Q.setFromEuler(this.E); this.V.set(t.x, t.y, t.z); this.S.set(sx * t.fade * broad(t), sx * t.fade, sx * t.fade); this.M.compose(this.V, this.Q, this.S); this.bodies.add(t, model.geo, this.M, ghost); this.b(t.model, ghost ? 'ghost' : t.alpha < 0.97 ? 'faint' : 'solid').add(this.M, t.color, t.seed, sel, t.alpha); }
      if ((t.kind === 'vessel' || t.kind === 'ferry') && this.wakeN < 128) { const v = t.kind === 'ferry' ? (t.path ? Math.abs(t.s1 - t.s0) / (t.T / 1000) : Math.hypot(t.x1 - t.x0, t.z1 - t.z0) / (t.T / 1000)) : t.speed; if (v > 1 && k < 1.01) { const L = model.len * sc * (t.kind === 'vessel' ? (Math.max(8, Number(t.e.props.length) || 20) / model.len) : 1); this.E.set(0, (-t.hd * Math.PI) / 180, 0); this.Q.setFromEuler(this.E); this.V.set(t.x, tide + 0.25, t.z); this.S.set(L * 1.5, 1, L * Math.min(6, 1.5 + v * 0.45)); this.M.compose(this.V, this.Q, this.S); this.wake.setMatrixAt(this.wakeN++, this.M); } }
    }
    this.drops.flush(this.en.post.css); for (const b of this.batch.values()) b.flush(); for (const a of [dp, dc]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.dotN * a.itemSize); a.needsUpdate = this.dotN > 0; } this.dots.geometry.setDrawRange(0, this.dotN); this.dots.visible = this.dotN > 0; for (const a of [tp, tc]) { a.clearUpdateRanges(); a.addUpdateRange(0, tn * a.itemSize); a.needsUpdate = tn > 0; } this.trailMesh.geometry.setDrawRange(0, tn); this.trailMesh.visible = tn > 0; this.wake.count = this.wakeN; this.wake.visible = this.wakeN > 0; this.wake.instanceMatrix.needsUpdate = this.wakeN > 0;
  }
  // ------------------------------------------------------------------------------------------ the frame, by the same sums
  /** Seconds of frames so far, and the last frame's time: a vehicle out of view is moved by the seconds since it last was. */
  /** fleetCull, on this fleet: tools/dev/cpu.mjs runs one with it beside one without */ cull = CULL;
  private total = 0; private frameN = 0; private lastNow = 0; private lastSrv = 0; private saw = false;
  /** the view's six planes, and whether each square kilometre's ground has loaded, asked once a frame */
  private pl = new Float64Array(24); private kms = new Map<number, boolean>();
  private loaded(x: number, z: number): boolean {
    const k = Math.floor(x / 1000) * 100003 + Math.floor(-z / 1000); let v = this.kms.get(k); if (v === undefined) this.kms.set(k, (v = this.en.city.groundLoaded(x, z))); return v;
  }
  private inView(x: number, y: number, z: number, r: number): boolean { const P = this.pl; for (let i = 0; i < 24; i += 4) if (P[i] * x + P[i + 1] * y + P[i + 2] * z + P[i + 3] < -r) return false; return true; }
  /** 1 - exp(-dt k): how far a value that closes on its aim at rate k goes in dt. One frame's worth is worked out once. */
  private eDt = -1; private ePb = 1; private e4 = 0; private e25 = 0; private e7 = 0; private e3 = 0; private e16 = 0; private e2 = 0; private e12 = 0;
  private rates(dt: number) { if (dt === this.eDt && this.playback === this.ePb) return; this.eDt = dt; this.ePb = this.playback; this.e4 = 1 - Math.exp(-dt * 4); this.e25 = 1 - Math.exp(-dt * 2.5); this.e7 = 1 - Math.exp(-dt * 7); this.e3 = 1 - Math.exp(-dt * 3); this.e16 = 1 - Math.exp(-dt * (this.playback !== 1 ? 5 : 1.6)); this.e2 = 1 - Math.exp(-dt * 2); this.e12 = 1 - Math.exp(-dt * 1.2); }
  /** Moves a vehicle left where it was for some frames to where the last frame would have had it. */
  private fresh(t: Track) { const dt = this.total - t.tot; if (dt > 0) { this.advance(t, this.lastNow, dt, this.scale(t, this.en.mpp)); t.fade = this.show(t) ? Math.min(1, t.fade + dt * 1.5) : t.fade; } }
  /** The kerb lane at s along its line, as LaneLine.at gives it; no search where none can be found. A search finds nothing on
   *  ground that has not loaded, and was made again for each of a line's places near the vehicle every frame: over a whole
   *  city, where all but a few buses are on such ground, it was most of the fleet's time. */
  private lane(t: Track, p: Path, s: number): boolean {
    const n = Math.floor(p.len / LANE_STEP), c = s / LANE_STEP, w = LANE_SPAN / LANE_STEP, a = Math.max(0, Math.ceil(c - w)), b = Math.min(n, Math.floor(c + w)), built = this.en.city.built;
    if (t.noP === p && t.noS === t.sgn && t.no0 === a && t.no1 === b && t.noAt === built) return false;
    // a line none of whose ground was ever found loaded has no lane known: one look at the ground about the vehicle settles it
    let hit = false;
    if (p.seen || this.near(p, a, b)) { this.saw = false; hit = (p.lanes ??= new LaneLine(p, this.ground)).at(s, t.sgn, this.laneAt); if (this.saw) p.seen = true; }
    if (hit) t.noP = null; else { t.noP = p; t.noS = t.sgn; t.no0 = a; t.no1 = b; t.noAt = built; } return hit;
  }
  /** Whether the ground under any of a line's places from a to b has loaded. */
  private near(p: Path, a: number, b: number): boolean { const o = this.F2; let i = 0; for (let k = a; k <= b; k++) { i = p.from(k === a ? Math.floor((k / Math.max(1, p.len / LANE_STEP)) * p.n) : i, Math.min(k * LANE_STEP, p.len), o); if (this.loaded(o.x, o.z)) return true; } return false; }
  private F2 = { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 };
  /** Where a vehicle is at `now`, dt seconds after it was last moved: what each kind does is said where updateOld() and drive() do it. */
  private advance(t: Track, now: number, dt: number, sc: number) {
    this.rates(dt); t.tot = this.total; t.due = false; const k = Math.min(1, (now - t.t0) / t.T), city = this.en.city, o = this.o, p = t.path;
    if (t.dr) {
      const age = Math.min(25, Math.max(0, (this.playback !== 1 ? 0 : (this.lastSrv - t.lastFix) / 1000))), tx = t.x1 + t.vx * age, tz = t.z1 + t.vz * age, e = this.e16; if (Math.hypot(tx - t.x, tz - t.z) > 6000) { t.x = tx; t.z = tz; } if (this.playback !== 1) { t.x = t.x0 + (t.x1 - t.x0) * k; t.z = t.z0 + (t.z1 - t.z0) * k; } else { t.x += t.vx * dt; t.z += t.vz * dt; t.x += (tx - t.x) * e; t.z += (tz - t.z) * e; }
      const hd = t.e.heading ?? t.hd, dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; const lies = !!t.e.props.lies; t.hd += dh * (lies ? 1 - Math.exp(-dt * SWING) : this.e2); this.bank = lies ? 0 : Math.max(-0.4, Math.min(0.4, dh * 0.03));
      if (t.kind === 'vessel') t.y = U.uLevel.value + Math.sin(now * 0.001 + t.seed * 9) * 0.12; else { const alt = t.y1 === -2 ? -2 : t.y1 + t.vy * age, g = city.height(t.x, t.z), ty = alt === -2 ? g + 0.1 : Math.max(g + 0.1, skyY(alt)); t.y += (ty - t.y) * this.e12; this.pitch = alt === -2 ? 0 : Math.max(-0.12, Math.min(0.25, t.vy * 0.016)); if (alt === -2) this.bank = 0; }
    } else if (p && t.road) {
      t.s = t.s0 + (t.s1 - t.s0) * k; t.ci = p.from(t.ci, t.s, o); t.bx = o.x; t.bz = o.z;
      const run = k < 1 && this.playback > 0 ? Math.abs(t.s1 - t.s0) / (t.T / 1000) / this.playback : 0; t.alpha += (faintness(run, t.e.speed ?? 0) - t.alpha) * this.e4;
      const e = this.e25; t.back += (t.backT - t.back) * e; const s = Math.max(0, Math.min(p.len, t.s - t.sgn * t.back)); const si = t.back ? p.from(t.ci, s, o) : t.ci;
      if (this.lane(t, p, s)) { const L = this.laneAt; t.kerb = L.kerb; t.lw = L.lw; t.nl = L.nl; t.roadAt = now; } else { t.kerb = p.temp ? 0 : p.kerb ? p.kerbFrom(si, s) : 1.8; t.nl = 0; }
      t.latT = t.kerb - t.inward; t.lat += (t.latT - t.lat) * e;
      const kl = (sc > 1 ? Math.max(t.lat, 1.4 * sc) : t.lat) * t.sgn; t.x = o.x + o.tz * kl; t.z = o.z - o.tx * kl; t.y = o.y === -1 ? city.height(o.x, o.z) + 0.25 : o.y; t.u = o.u;
      let wx = o.tx * t.sgn, wz = o.tz * t.sgn; if (!t.stopAt) t.along = null; else { if (now - t.alongAt > 1000) { t.alongAt = now; t.along = this.standWay(t.x, t.z, wx, wz); } if (t.along) { wx = t.along[0]; wz = t.along[1]; } }
      const hd = Math.atan2(wx, -wz) * 57.2958, dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; t.hd += dh * this.e7; return;
    } else if (p) {
      t.s = t.s0 + (t.s1 - t.s0) * k; t.ci = p.from(t.ci, t.s, o); const kl = this.keepLeft(t, sc) * t.sgn; t.x = o.x + o.tz * kl; t.z = o.z - o.tx * kl; t.y = o.y === -1 ? city.height(o.x, o.z) + 0.25 : t.kind === 'ferry' ? U.uLevel.value : o.y; t.u = o.u; const hd = Math.atan2(o.tx * t.sgn, -o.tz * t.sgn) * 57.2958, dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; t.hd += dh * this.e7; t.bx = t.x; t.bz = t.z; this.solid(t);
    } else { t.x = t.x0 + (t.x1 - t.x0) * k; t.z = t.z0 + (t.z1 - t.z0) * k; t.u = 0; t.y = t.kind === 'ferry' ? U.uLevel.value : Math.max(city.height(t.x, t.z), 0) + 0.25; const mv = Math.hypot(t.x1 - t.x0, t.z1 - t.z0), hd = mv > 8 ? Math.atan2(t.x1 - t.x0, -(t.z1 - t.z0)) * 57.2958 : (t.e.heading ?? t.hd), dh = ((((hd - t.hd) % 360) + 540) % 360) - 180; t.hd += dh * this.e3; t.bx = t.x; t.bz = t.z; this.solid(t); }
  }
  /** Eases one not on a road to how solid it is drawn: less if its place is estimated. */
  private solid(t: Track) { t.alpha += ((t.e.basis === 'estimated' ? GUESSED : 1) - t.alpha) * this.e2; }
  private pitch = 0; private bank = 0; /** the point of the line the train being drawn was last looked up at */ private ck = 0;
  /** A vehicle's trail: a point laid now and then, and all of it written for this frame unless it lies wholly out of view. */
  private trail(t: Track, now: number, px: number, pz: number, sc: number, tn: number, tp: Float32Array, tc: Float32Array): number {
    /* a boat's trail is kept as heights above the sea, and lies on it wherever it stands now (flood.ts) */ const sea = t.air ? 0 : U.uLevel.value;
    const air = t.air, up = air ? 2 * sc : 0.8, cap = air ? 110 : 90;
    if (now - t.tt > (air ? 700 : 2500) / Math.max(1, this.playback)) {
      t.tt = now; const j = ((t.ti + cap - 1) % cap) * 3;
      if (Math.hypot(px - t.x, pz - t.z) < 3000 && (t.tn === 0 || Math.hypot(t.trail[j] - t.x, t.trail[j + 2] - t.z) > (air ? 18 : 5))) {
        if (!t.trail.length) t.trail = new Float32Array(cap * 3); const T = t.trail, q = t.ti * 3; T[q] = t.x; T[q + 1] = t.y + up - sea; T[q + 2] = t.z; t.ti = (t.ti + 1) % cap; t.tn = Math.min(cap, t.tn + 1);
        const B = (t.tb ??= new Float64Array(6)); B[0] = B[2] = B[4] = Infinity; B[1] = B[3] = B[5] = -Infinity; for (let i = 0; i < t.tn; i++) { const x = T[i * 3], y = T[i * 3 + 1], z = T[i * 3 + 2]; if (x < B[0]) B[0] = x; if (x > B[1]) B[1] = x; if (y < B[2]) B[2] = y; if (y > B[3]) B[3] = y; if (z < B[4]) B[4] = z; if (z > B[5]) B[5] = z; }
      }
    }
    const L = t.tn, B = t.tb; if (L < 2 || !B || (air && t.e.props.onGround)) return tn;
    let lx = t.x, ly = t.y + up, lz = t.z; const x0 = Math.min(B[0], lx), x1 = Math.max(B[1], lx), y0 = Math.min(B[2] + sea, ly), y1 = Math.max(B[3] + sea, ly), z0 = Math.min(B[4], lz), z1 = Math.max(B[5], lz), P = this.pl;
    for (let i = 0; i < 24; i += 4) if (P[i] * (P[i] > 0 ? x1 : x0) + P[i + 1] * (P[i + 1] > 0 ? y1 : y0) + P[i + 2] * (P[i + 2] > 0 ? z1 : z0) + P[i + 3] < -1) return tn;
    const T = t.trail, w = (t.e.id === this.selected ? 0.95 : 0.42) * t.fade; let j = ((t.ti - 1 + cap) % cap) * 3;
    for (let i = 1; i <= L && tn < 39990; i++) {
      const jx = T[j], jy = T[j + 1] + sea, jz = T[j + 2], a = (1 - i / (L + 1)) ** 1.5 * w, ex = lx - jx, ez = lz - jz;
      if (ex * ex + ez * ez < 2500 * 2500) { const q = tn * 3, c = tn * 4; tp[q] = lx; tp[q + 1] = ly; tp[q + 2] = lz; tp[q + 3] = jx; tp[q + 4] = jy; tp[q + 5] = jz; tc[c] = tc[c + 1] = tc[c + 4] = tc[c + 5] = 0.95; tc[c + 2] = tc[c + 6] = 0.92; tc[c + 3] = a; tc[c + 7] = a * 0.95; tn += 2; }
      lx = jx; ly = jy; lz = jz; j -= 3; if (j < 0) j = (cap - 1) * 3;
    }
    return tn;
  }
  update(now: number, dt: number, skew: number) {
    if (!LEAN) return this.updateOld(now, dt, skew);
    const mpp = this.en.mpp, tide = U.uLevel.value, dotA = Math.min(1, Math.max(0, (mpp - 4.5) / 6)), dp = this.dots.geometry.getAttribute('position') as THREE.BufferAttribute, dc = this.dots.geometry.getAttribute('col') as THREE.BufferAttribute, DP = dp.array as Float32Array, DC = dc.array as Float32Array;
    const tp = this.trailMesh.geometry.getAttribute('position') as THREE.BufferAttribute, tc = this.trailMesh.geometry.getAttribute('col') as THREE.BufferAttribute, TP = tp.array as Float32Array, TC = tc.array as Float32Array; let tn = 0;
    this.visible.length = 0; this.bodies.clear(); this.dotN = 0; this.wakeN = 0; this.kms.clear(); this.en.frustum.planes.forEach((p, i) => { const P = this.pl; P[i * 4] = p.normal.x; P[i * 4 + 1] = p.normal.y; P[i * 4 + 2] = p.normal.z; P[i * 4 + 3] = p.constant; });
    this.liftDecks(now); this.traffic(now); this.total += dt; this.frameN++; this.lastNow = now; this.lastSrv = Date.now() + skew;
    const over = this.xray ? 1 : 0; this.drops.mesh.renderOrder = UNDER.drop[over]; for (const [k, b] of this.batch) if (k.endsWith('!')) b.mesh.renderOrder = UNDER.train[over];
    for (const m of this.lines.children as THREE.Mesh[]) { (m.material as THREE.ShaderMaterial).uniforms.uMpp.value = mpp; if (m.userData.under) m.renderOrder = UNDER.line[over]; }
    const eye = this.en.rig.cam.position, perM = 1 / U.uPx.value;
    for (const t of this.tracks.values()) {
      const sc = this.scale(t, mpp), L = MODELS[t.model].len, held = t.e.id === this.selected;
      // out of view where it last was, with room for how far it has run since: left there until its turn. Moved less than half a pixel by its next turn: likewise, if asked
      if (!t.every && !held && !t.due) {
        const since = this.total - t.tot;
        if (this.cull > 1 && (this.frameN + t.turn) % this.cull && !this.inView(t.x, t.y, t.z, L * sc * 6 + 60 + t.vel * since * 1.2)) continue;
        if (FAR > 1 && t.fade >= 1 && (this.frameN + t.turn) % FAR && t.vel * dt * FAR * perM < 0.5 * Math.hypot(t.x - eye.x, t.y - eye.y, t.z - eye.z)) { this.pitch = this.bank = 0; this.draw(t, sc, L, mpp, dotA, DP, DC, tide, now); continue; }
      }
      const px = t.x, pz = t.z; this.pitch = this.bank = 0; this.advance(t, now, this.total - t.tot, sc);
      // whether its layer is on matters to one out of view only while it is fading in, or leaves a trail
      const seen = this.inView(t.x, t.y, t.z, L * sc * 6); if (!seen && !t.every && t.fade >= 1) continue;
      if (!this.show(t)) continue; t.fade = Math.min(1, t.fade + this.eDt * 1.5);
      if (this.trails && t.every) tn = this.trail(t, now, px, pz, sc, tn, TP, TC);
      if (seen) this.draw(t, sc, L, mpp, dotA, DP, DC, tide, now, true);
    }
    this.drops.flush(this.en.post.css); for (const b of this.batch.values()) b.flush(); for (const a of [dp, dc]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.dotN * a.itemSize); a.needsUpdate = this.dotN > 0; } this.dots.geometry.setDrawRange(0, this.dotN); this.dots.visible = this.dotN > 0; for (const a of [tp, tc]) { a.clearUpdateRanges(); a.addUpdateRange(0, tn * a.itemSize); a.needsUpdate = tn > 0; } this.trailMesh.geometry.setDrawRange(0, tn); this.trailMesh.visible = tn > 0; this.wake.count = this.wakeN; this.wake.visible = this.wakeN > 0; if (this.wakeN) { this.wake.instanceMatrix.clearUpdateRanges(); this.wake.instanceMatrix.addUpdateRange(0, this.wakeN * 16); this.wake.instanceMatrix.needsUpdate = true; }
  }
  /** A vehicle in view, put in its batch, with its dot and its wake. `sure`: known to be in view and shown. */
  private draw(t: Track, sc: number, L: number, mpp: number, dotA: number, DP: Float32Array, DC: Float32Array, tide: number, now: number, sure = false) {
    if (!sure && (!this.inView(t.x, t.y, t.z, L * sc * 6) || !this.show(t))) return;
    this.visible.push(t); const sel = t.e.id === this.selected ? 1 : t.e.id === this.hover ? 0.6 : 0, ghost = t.u === 1, sail = t.kind === 'vessel';
    if (dotA > 0.01 && !t.air && this.dotN < 3000) { const i = this.dotN++, q = i * 3, c = i * 4; DP[q] = t.x; DP[q + 1] = t.y + 4 * sc; DP[q + 2] = t.z; DC[c] = t.color.r; DC[c + 1] = t.color.g; DC[c + 2] = t.color.b; DC[c + 3] = dotA * t.fade * t.alpha * (t.kind === 'bus' ? 0.75 : 1) * (ghost ? 0.6 : 1); }
    if (t.path && t.rl && t.kind !== 'ferry' && t.kind !== 'silverline') this.consist(t, sc, sel, ghost);
    else { const sx = sail ? (t.len / L) * sc : sc; this.E.set(this.pitch, (-t.hd * Math.PI) / 180, -this.bank); this.Q.setFromEuler(this.E); this.V.set(t.x, t.y, t.z); this.S.set(sx * t.fade * broad(t), sx * t.fade, sx * t.fade); this.M.compose(this.V, this.Q, this.S); this.bodies.add(t, MODELS[t.model].geo, this.M, ghost); this.b(t.model, ghost ? 'ghost' : t.alpha < 0.97 ? 'faint' : 'solid').add(this.M, t.color, t.seed, sel, t.alpha); }
    if ((sail || t.kind === 'ferry') && this.wakeN < 128) { const v = t.kind === 'ferry' ? (t.path ? Math.abs(t.s1 - t.s0) / (t.T / 1000) : Math.hypot(t.x1 - t.x0, t.z1 - t.z0) / (t.T / 1000)) : t.speed; if (v > 1) { const W = L * sc * (sail ? t.len / L : 1); this.E.set(0, (-t.hd * Math.PI) / 180, 0); this.Q.setFromEuler(this.E); this.V.set(t.x, tide + 0.25, t.z); this.S.set(W * 1.5, 1, W * Math.min(6, 1.5 + v * 0.45)); this.M.compose(this.V, this.Q, this.S); this.wake.setMatrixAt(this.wakeN++, this.M); } }
  }
  /** Multi-car trains bend along the track. */
  private consist(t: Track, sc: number, sel: number, ghost: boolean) {
    const p = t.path!, o = this.o, k = t.kind, r = t.e.props.route, kl = this.keepLeft(t, sc) * t.sgn, raw = Number(t.e.props.cars) || 0;
    // the feed's carriage count where it gives one; Sydney's Citadis X05 trams are two 33 m halves
    const cars = k === 'subway' ? Math.max(raw || 1, r === 'Blue' || r === 'Red' || r === 'Orange' ? 6 : 1) : k === 'lightrail' ? Math.min(2, Math.max(raw || 1, /Citadis/.test(String(t.e.props.fleet ?? '')) ? 2 : 1)) : k === 'metro' ? raw || 6 : k === 'tram' ? 1 : k === 'suburban' || k === 'intercity' ? raw || (t.e.source.startsWith('tv-') ? (k === 'suburban' ? 6 : 3) : 8) : 6, shown = sc > 3 ? Math.min(cars, t.kind === 'lightrail' ? 2 : 4) : cars, M = t.kind === 'commuter' || t.kind === 'amtrak' ? 'coach' : t.model, step = (MODELS[M].len + 0.8) * sc;
    // each car hangs between its two ends on the track (kept left as keepLeft says), so where the track bends or jogs the cars bend with it and stay coupled:
    // one turned to the track's heading at its middle stuck out across a short jog, apart from the cars before and after it
    const half = (MODELS[M].len * sc) / 2, F = this.F, B = this.B, sl = t.sgn; this.ck = t.ci;
    for (let i = 0; i < shown; i++) {
      const s = t.s - sl * step * (i - (sc > 3 ? (shown - 1) / 2 : 0)); this.trackAt(p, s + sl * half, kl, F); this.trackAt(p, s - sl * half, kl, B);
      const dx = F.x - B.x, dy = F.y - B.y, dz = F.z - B.z, h = Math.hypot(dx, dz); if (LEAN) this.ck = p.from(this.ck, s, o); else p.at(s, o);
      this.E.set(Math.atan2(dy, Math.max(h, 1e-3)), Math.atan2(-dx, -dz), 0); this.Q.setFromEuler(this.E); this.V.set((F.x + B.x) / 2, (F.y + B.y) / 2, (F.z + B.z) / 2); this.S.setScalar(sc * t.fade); this.M.compose(this.V, this.Q, this.S); this.bodies.add(t, MODELS[M].geo, this.M, ghost || o.u === 1); this.b(i === 0 && M === 'coach' ? 'loco' : M, ghost || o.u === 1 ? 'ghost' : t.alpha < 0.97 ? 'faint' : 'solid').add(this.M, t.color, t.seed, sel, t.alpha);
      if (ghost || o.u === 1) this.depth(t, sc, F, B, i === 0, i === shown - 1);
    }
  }
  /** How deep a car underground is: its outline on the ground over it, and lines dropping from that to its roof at each end. */
  private depth(t: Track, sc: number, F: { x: number; y: number; z: number }, B: { x: number; y: number; z: number }, first: boolean, last: boolean) {
    const city = this.en.city, mpp = this.en.mpp, dx = F.x - B.x, dz = F.z - B.z, L = Math.hypot(dx, dz) || 1, w = 1.5 * sc, nx = (-dz / L) * w, nz = (dx / L) * w, roof = 3.8 * sc, c = this.dropC.copy(t.color).lerp(WHITE, 0.3);
    const gf = city.height(F.x, F.z) + 0.3, gb = city.height(B.x, B.z) + 0.3, af = depthMark(gf - F.y - roof, mpp) * t.fade, ab = depthMark(gb - B.y - roof, mpp) * t.fade; if (af + ab < 0.02) return;
    for (const s of [-1, 1]) {
      this.drops.add(F.x + nx * s, gf, F.z + nz * s, af * 0.6, B.x + nx * s, gb, B.z + nz * s, ab * 0.6, c, 1);
      this.drops.add(F.x + nx * s, gf, F.z + nz * s, af * 0.55, F.x + nx * s, F.y + roof, F.z + nz * s, af * 0.12, c, 1);
      if (last) this.drops.add(B.x + nx * s, gb, B.z + nz * s, ab * 0.55, B.x + nx * s, B.y + roof, B.z + nz * s, ab * 0.12, c, 1);
    }
    if (first) this.drops.add(F.x - nx, gf, F.z - nz, af * 0.6, F.x + nx, gf, F.z + nz, af * 0.6, c, 1);
    if (last) this.drops.add(B.x - nx, gb, B.z - nz, ab * 0.6, B.x + nx, gb, B.z + nz, ab * 0.6, c, 1);
  }
  /** A point on a track, kl metres to its left, carried straight on past either end. */
  private trackAt(p: Path, s: number, kl: number, out: { x: number; y: number; z: number }) { const o = this.o; if (LEAN) this.ck = p.from(this.ck, s, o); else p.at(s, o); const over = s < 0 ? s : s > p.len ? s - p.len : 0; out.x = o.x + o.tx * over + o.tz * kl; out.y = o.y; out.z = o.z + o.tz * over - o.tx * kl; }
  /** The batches the selected vehicle was drawn in, for the selection mask (select.ts); their mask materials keep only it. */
  mask(): MaskList { const out: MaskList = []; if (this.selected) for (const [k, b] of this.batch) if (b.held && b.mesh.visible) out.push([b.mesh, k.endsWith('!') ? ghostSel : vehicleSel]); return out; }
  private bodies = new Bodies<Track>();
  /** The vehicle at a screen point: one drawn there, however large, unless a wall (its distance along the ray) stands in front;
   *  else one whose middle is within reach (and, for someone standing in the street, `near`, not behind a wall or under the ground), since from afar they are a few pixels long; else a train drawn under the ground there. */
  pick(ray: THREE.Ray, wall: () => number, px: number, py: number, cam: THREE.Camera, w: number, h: number, near = false): Track | null {
    const b = this.bodies.hit(ray, false); if (b && b.dist < wall()) return b.of; if (near) { const t = this.nearest(px, py, cam, w, h, 12, true); return t && (Math.hypot(t.x - ray.origin.x, t.y - ray.origin.y, t.z - ray.origin.z) < wall() * 1.03 + 4) ? t : this.xray ? this.bodies.hit(ray, true)?.of ?? null : null; }
    return this.nearest(px, py, cam, w, h) ?? this.bodies.hit(ray, true)?.of ?? null;
  }
  private nearest(px: number, py: number, cam: THREE.Camera, w: number, h: number, r = 18, above = false): Track | null { let best: Track | null = null, bd = r * r; const v = this.V, mpp = this.en.mpp; for (const t of this.visible) { if (above && t.u === 1 && !this.xray) continue; v.set(t.x, t.y + 1.5 * this.scaleOf(t, mpp), t.z).project(cam); const dx = ((v.x + 1) / 2) * w - px, dy = ((1 - v.y) / 2) * h - py, d = dx * dx + dy * dy; if (d < bd && v.z < 1) { bd = d; best = t; } } return best; }
}
