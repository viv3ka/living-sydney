import type * as THREE from 'three';
import type { U as EnvU } from './env.ts';
import { quadGeometry, riderGeometry, walkerGeometry } from './figures.ts';
import { FIG_F, FIG_V, FLOW_F, FLOW_V, MARK_F, MARK_V, SHADOW_F, SHADOW_V } from './people-gl.ts';
import { GROUP, GROUPS, bell, describeLink, decodeField, defaultRhythms, density, flowNow, multiplier, fieldAt, plan, rhythmOf, sunHour, writeDensity, type DayKind, type Moment, type Plan, type Stream } from './people-plan.ts';
import { readPTile, type PTile } from '../../../shared/movement/ptile.ts';
import type { MovementFile, MovementReading, StationsFile } from '../../../shared/movement/shapes.ts';
import { parameters, type Parameters } from '../../../shared/movement/parameters.ts';
import PARAMETERS from '../../../shared/movement/parameters.json';

/** What this module takes from the page rather than importing it: three.js, the shared uniforms and shader code, the city's
 *  time. Imported, they would be shared between the page's own bundle and this module's, and the bundler would split the page
 *  into more files for every city, people or none; handed over, they leave the page's bundle exactly as it was. */
/** the parts of three.js this module uses, all of which the page already bundles */
export type Kit = Pick<typeof import('three'), 'BufferGeometry' | 'BufferAttribute' | 'Float32BufferAttribute' | 'InstancedBufferGeometry' | 'InstancedBufferAttribute' | 'ShaderMaterial' | 'Mesh' | 'Group' | 'Vector2' | 'Vector3' | 'Vector4' | 'Color' | 'Sphere' | 'DynamicDrawUsage'>;
/** three.js's blending constants for a multiplying pass, as numbers, since the page bundles none of them (tests/people.test.ts
 *  holds them equal to three's) */
export const GL = { CustomBlending: 5, AddEquation: 100, ZeroFactor: 200, DstColorFactor: 208 } as const;
export interface Deps { T: Kit; U: typeof EnvU; COMMON_FRAG: string; COMMON_VERT: string; a2c: { value: number }; hourIn: (t: number) => number; timeZone: string }
let T!: Kit, U!: typeof EnvU, D!: Deps;
/** People on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 4). This module is loaded only in a city whose
 *  meta.json lists `p` tiles (main.ts), and draws only the p tiles City hands it (tiles.ts): a city without them loads, draws
 *  and costs exactly what it did. Every figure is simulated.
 *
 *  For each p tile People lays out slots (people-plan.ts) at three strides: every lattice place, every fourth and every
 *  sixteenth. A tile up close draws every place, as figures near the eye and as marks beyond; once a person anywhere in the tile
 *  would be under uLv.x pixels tall, the tile draws only every fourth place, as marks that stand for four people (decision 3),
 *  and further still every sixteenth. A place at a coarser stride is one of the finer stride's own places, drawn the same, so a
 *  tile changing stride changes nothing on the screen; it only costs less. Shadows are drawn for the nearest tiles only. */
const makeUniforms = () => ({
  uPT: { value: 0 }, uSince: { value: 0 }, uGroup: { value: GROUP ? 1 : 0 }, uFar: { value: 6000 },
  uShow: { value: new T.Vector2(1, 1) }, uNear: { value: new T.Vector2(0, 30) }, uNearEye: { value: new T.Vector3() },
  /** pixels: below x a mark stands for four, below y for sixteen; z the smallest a mark is drawn */
  uLv: { value: new T.Vector4(3, 1.5, 1.5, 0) }, uA2C: D.a2c,
  /** the flow layer's colours, from fewest people an hour to most (the ramp is set where the layer is made) */
  uRamp: { value: [0, 1, 2, 3, 4].map(() => new T.Color()) },
});
const STRIDES = GROUP ? [1, 4, 16] : [1];
function makeMats() {
  const mat = (v: string, f: string, defines: Record<string, number>, o: THREE.ShaderMaterialParameters = {}) =>
    new T.ShaderMaterial({ uniforms: { ...U, ...PU }, vertexShader: D.COMMON_VERT + v, fragmentShader: D.COMMON_FRAG + f, defines, ...o });
  const multiply: THREE.ShaderMaterialParameters = { transparent: true, depthWrite: false, blending: GL.CustomBlending as THREE.Blending, blendEquation: GL.AddEquation as THREE.BlendingEquation, blendSrc: GL.DstColorFactor as THREE.BlendingSrcFactor, blendDst: GL.ZeroFactor as THREE.BlendingDstFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 };
  return {
    mark: Object.fromEntries(STRIDES.map((m) => [m, mat(MARK_V, MARK_F, { STRIDE: m }, { alphaToCoverage: true })])) as Record<number, THREE.ShaderMaterial>,
    shadow: mat(SHADOW_V, SHADOW_F, { STRIDE: 1 }, multiply),
    walker: mat(FIG_V, FIG_F, { STRIDE: 1, NEAR: 1 }, { alphaToCoverage: true }),
    rider: mat(FIG_V, FIG_F, { STRIDE: 1, NEAR: 1, RIDER: 1 }, { alphaToCoverage: true }),
    flow: new T.ShaderMaterial({ uniforms: { ...U, ...PU }, vertexShader: D.COMMON_VERT + FLOW_V, fragmentShader: D.COMMON_FRAG + FLOW_F, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }),
  };
}
export let PU!: ReturnType<typeof makeUniforms>;
let M!: ReturnType<typeof makeMats>, QUAD!: THREE.BufferGeometry;
/** Hands the module what it takes from the page (Deps); once, before the first People. */
export function init(d: Deps) { if (T) return; D = d; T = d.T; U = d.U; PU = makeUniforms(); M = makeMats(); QUAD = quadGeometry(T); }


interface Attrs { v: THREE.InstancedBufferAttribute[]; sa: THREE.InstancedBufferAttribute; sb: THREE.InstancedBufferAttribute; sc: THREE.InstancedBufferAttribute; sd: THREE.InstancedBufferAttribute }
function attrs(p: { v: Int16Array[]; sa: Float32Array; sb: Float32Array; sc: Float32Array; sd: Float32Array }): Attrs {
  const sc = new T.InstancedBufferAttribute(p.sc, 4); sc.setUsage(T.DynamicDrawUsage);
  return { v: p.v.map((V) => new T.InstancedBufferAttribute(V, 4, true)), sa: new T.InstancedBufferAttribute(p.sa, 4), sb: new T.InstancedBufferAttribute(p.sb, 4), sc, sd: new T.InstancedBufferAttribute(p.sd, 4) };
}
function instanced(base: THREE.BufferGeometry, a: Attrs, n: number, r = 760): THREE.InstancedBufferGeometry {
  const g = new T.InstancedBufferGeometry();
  for (const k of Object.keys(base.attributes)) g.setAttribute(k, base.getAttribute(k)); g.setIndex(base.getIndex());
  for (let i = 0; i < 4; i++) g.setAttribute('v' + i, a.v[i]);
  g.setAttribute('sa', a.sa); g.setAttribute('sb', a.sb); g.setAttribute('sc', a.sc); g.setAttribute('sd', a.sd);
  g.instanceCount = n; g.boundingSphere = new T.Sphere(new T.Vector3(0, 40, 0), r); return g;
}

interface Layer { m: number; plan: Plan; a: Attrs; mark: THREE.Mesh; shadow?: THREE.Mesh }
interface Tile {
  key: string; tile: PTile; cx: number; cz: number; layers: Layer[]; bytes: number;
  /** this frame: wanted, in view, the eye's distance to its nearest point */ seen: number; vis: boolean; near: number;
  flow?: { mesh: THREE.Mesh; link: Int32Array; mode: Uint8Array; attr: THREE.BufferAttribute };
}
/** What a click on a link finds: the tile, the link, where along the ray. */
export interface LinkHit { key: string; tx: number; ty: number; i: number; dist: number; point: THREE.Vector3 }

/** The nearest places drawn as figures: a walkers' mesh and a riders' mesh, each with room for `cap` slots, filled from the
 *  chunks (people-plan.ts) nearest the eye whenever it has moved a fiftieth of the radius, as the trees' NearTrees does. */
class Near {
  readonly parts: { g: THREE.InstancedBufferGeometry; m: THREE.Mesh; a: Attrs; org: Float32Array; v: Int16Array[]; sa: Float32Array; sb: Float32Array; sc: Float32Array; sd: Float32Array }[] = [];
  private last = new T.Vector3(1e9, 0, 0); private sig = ''; reach = 500; band = 60; drawn = 0;
  constructor(readonly room: number, group: THREE.Group) {
    for (const [geo, material] of [[walkerGeometry(T), M.walker], [riderGeometry(T), M.rider]] as const) {
      const n = room, p = { v: [0, 1, 2, 3].map(() => new Int16Array(n * 4)), sa: new Float32Array(n * 4), sb: new Float32Array(n * 4), sc: new Float32Array(n * 4), sd: new Float32Array(n * 4) }, a = attrs(p), org = new Float32Array(n * 2);
      const g = instanced(geo, a, 0); g.setAttribute('org', new T.InstancedBufferAttribute(org, 2));
      const m = new T.Mesh(g, material); m.frustumCulled = false; m.renderOrder = 8; m.visible = false; m.matrixAutoUpdate = false; group.add(m);
      this.parts.push({ g, m, a, org, ...p });
    }
  }
  /** Choose the nearest slots again if the eye has moved or the tiles have; `force` after the densities change. */
  update(tiles: Tile[], eye: THREE.Vector3, cap: number, force: boolean): void {
    let sig = `${cap},${this.reach | 0}`; for (const t of tiles) sig += ',' + t.key;
    const r = PU.uNear.value.x || this.reach;
    if (!force && sig === this.sig && eye.distanceToSquared(this.last) < Math.max(1, (r * 0.02) ** 2)) return;
    this.sig = sig; this.last.copy(eye);
    const found: { d: number; t: Tile; c: number }[] = [];
    for (const t of tiles) { const L = t.layers[0]; if (!L) continue; L.plan.chunks.forEach((ch, c) => {
      const dx = Math.max(ch.x0 - eye.x, 0, eye.x - ch.x1), dz = Math.max(ch.z0 - eye.z, 0, eye.z - ch.z1), dy = Math.max(Math.abs(ch.y - eye.y) - 25, 0), d = Math.hypot(dx, dy, dz);
      if (d < this.reach) found.push({ d, t, c });
    }); }
    found.sort((a, b) => a.d - b.d);
    // the radius the nearest `cap` slots of either kind reach
    const room = Math.min(cap, this.room); let R0 = this.reach; const used = [0, 0];
    for (const f of found) { const ch = f.t.layers[0].plan.chunks[f.c], k = ch.rider ? 1 : 0, n = ch.s1 - ch.s0; if (used[k] + n > room) { R0 = f.d; break; } used[k] += n; }
    const at = [0, 0];
    for (const f of found) {
      if (f.d >= R0) break; const P = f.t.layers[0].plan, ch = P.chunks[f.c], k = ch.rider ? 1 : 0, p = this.parts[k], n = ch.s1 - ch.s0, o = at[k];
      for (let q = 0; q < 4; q++) p.v[q].set(P.v[q].subarray(ch.s0 * 4, ch.s1 * 4), o * 4);
      for (const s of ['sa', 'sb', 'sc', 'sd'] as const) p[s].set(P[s].subarray(ch.s0 * 4, ch.s1 * 4), o * 4);
      for (let j = 0; j < n; j++) { p.org[(o + j) * 2] = f.t.cx; p.org[(o + j) * 2 + 1] = f.t.cz; }
      at[k] += n;
    }
    this.drawn = 0;
    this.parts.forEach((p, k) => {
      p.g.instanceCount = at[k]; p.m.visible = at[k] > 0; this.drawn += at[k]; if (!at[k]) return;
      const up = (a: THREE.InstancedBufferAttribute, size: number) => { a.clearUpdateRanges(); a.addUpdateRange(0, at[k] * size); a.needsUpdate = true; };
      for (const v of p.a.v) up(v, 4); up(p.a.sa, 4); up(p.a.sb, 4); up(p.a.sc, 4); up(p.a.sd, 4); up(p.g.getAttribute('org') as THREE.InstancedBufferAttribute, 2);
    });
    PU.uNearEye.value.copy(eye); PU.uNear.value.set(R0, Math.min(this.band, R0 * 0.3));
  }
  hide() { for (const p of this.parts) p.m.visible = false; this.drawn = 0; PU.uNear.value.set(0, this.band); this.sig = ''; }
}

/** `P` defaults to shared/movement/parameters.json, bundled with this module (a dynamic import of its own would split the page's
 *  bundle, as Deps explains) */
export interface PeopleOptions { movement: MovementFile | null; P?: Parameters; stations?: StationsFile | null }
/** The day kind in the city's own time. */
export function dayKind(t: number, reading?: Partial<MovementReading> | null): DayKind {
  if (reading?.day === 'holiday') return 'sunday'; if (reading?.day) return reading.day;
  const w = new Date(t).toLocaleDateString('en-US', { timeZone: D.timeZone, weekday: 'short' }); return w === 'Sat' ? 'saturday' : w === 'Sun' ? 'sunday' : 'weekday';
}

export class People {
  readonly group = new T.Group();
  readonly tiles = new Map<string, Tile>();
  readonly D: ReturnType<typeof defaultRhythms>;
  movement: MovementFile | null; P: Parameters;
  /** what is drawn: the layers walking, riding and active-flow */
  on = { walk: true, ride: true, flow: false };
  /** the env reading `movement` now, or null: then every multiplier is one, and there is no field and no pulse (NO_READING) */
  reading: Partial<MovementReading> | null = null;
  /** schools, [x, z] pairs in the map's frame, from places.json; null until it loads */
  schools: Float32Array | null = null;
  /** the clock's time (ms), which the number of people follows; the wall's time, which their walking follows */
  now = () => Date.now(); wall = () => Date.now();
  /** a still moment for the sheets: the time the numbers are worked out for, whatever the clock says */
  at: number | null = null;
  /** figures up close: on the device tiers' quality, as many as `cap` × quality */
  near: Near; cap = 6000;
  private denAt = 0; private denWall = 0; private readingSeen: unknown = null; private schoolsSeen: unknown = null; private nearDirty = false;
  private stations: Map<number, { x: number; z: number; n: number; foot: number }[]> | null = null;
  constructor(o: PeopleOptions) {
    this.movement = o.movement; this.P = o.P ?? parameters(PARAMETERS); this.D = defaultRhythms(this.P); this.group.matrixAutoUpdate = false; this.near = new Near(this.cap, this.group);
    if (o.stations) this.useStations(o.stations);
  }
  private useStations(f: StationsFile) { /* stations' nodes, for pulses: kept by node key, with where the station is */
    const m = new Map<number, { x: number; z: number; n: number; foot: number }[]>(); void f; this.stations = m;
  }

  /** A p tile's sections, as the worker decoded them: slots laid out and meshes made. Returns the bytes it keeps on the card. */
  add(key: string, tx: number, ty: number, s: Record<string, unknown>): number {
    const tile = readPTile(s, tx, ty), [cx, cz] = tile.origin, t: Tile = { key, tile, cx, cz, layers: [], bytes: 0, seen: -1, vis: false, near: Infinity };
    for (const m of STRIDES) {
      const p = plan({ tile, P: this.P, D: this.D, movement: this.movement, stride: m }); if (!p.n) { if (m === 1) break; continue; }
      const a = attrs(p), mark = new T.Mesh(instanced(QUAD, a, p.n), M.mark[m]);
      mark.position.set(cx, 0, cz); mark.renderOrder = 8; mark.visible = false; mark.matrixAutoUpdate = false; mark.updateMatrix(); this.group.add(mark); mark.updateMatrixWorld(true);
      const L: Layer = { m, plan: p, a, mark };
      if (m === 1) { const sh = new T.Mesh(instanced(QUAD, a, p.n), M.shadow); sh.position.copy(mark.position); sh.renderOrder = 3; sh.visible = false; sh.matrixAutoUpdate = false; sh.updateMatrix(); this.group.add(sh); sh.updateMatrixWorld(true); L.shadow = sh; }
      t.layers.push(L); t.bytes += p.n * 96;
    }
    this.tiles.set(key, t); this.writeTile(t, this.moment()); return t.bytes;
  }
  drop(key: string) {
    const t = this.tiles.get(key); if (!t) return; this.tiles.delete(key);
    for (const L of t.layers) for (const o of [L.mark, L.shadow]) if (o) { this.group.remove(o); o.geometry.dispose(); }
    if (t.flow) { this.group.remove(t.flow.mesh); t.flow.mesh.geometry.dispose(); }
    this.nearDirty = true;
  }
  /** City says a p tile is wanted this frame: whether it is in view and how far its nearest point is from the eye. */
  see(key: string, frame: number, vis: boolean, near: number) { const t = this.tiles.get(key); if (t) { t.seen = frame; t.vis = vis; t.near = near; } }

  /** The moment the numbers are for: the clock's (or the still's), its kind of day and hour, the reading. */
  moment(dt = 0): Moment {
    const t = (this.at ?? this.now()) + dt * 1000, r = this.reading, day = dayKind(t, r), hour = D.hourIn(t);
    return { day, hour, reading: r, field: this.field, school: r?.school ?? day === 'weekday', bell: bell(hour) };
  }
  private field: Moment['field'] = {};
  private writeTile(t: Tile, m0: Moment) {
    for (const L of t.layers) {
      this.schoolOf(L.plan.streams);
      writeDensity(L.plan, (dt) => (dt ? this.moment(dt) : m0));
      this.pulses(t, L.plan);
      L.a.sc.needsUpdate = true; L.a.sd.needsUpdate = true;
    }
    this.flowColours(t);
  }
  /** How near a school each walking stream is, once places.json has given the schools: 1 at the gate, 0 from 400 m. */
  private schoolOf(streams: Stream[]) {
    const S = this.schools; if (!S) return;
    for (const st of streams) { if (st.schoolDone) continue; st.schoolDone = true; if (st.mode !== 'walk' || st.kind !== 0) continue; let best = 1e9; for (let i = 0; i < S.length; i += 2) best = Math.min(best, Math.hypot(S[i] - st.mx, S[i + 1] - st.mz)); st.school = Math.max(0, 1 - best / 400); }
  }
  /** Pulses: people off a train or bus, along the links that leave its station's nodes (the reading's `pulses`; stations.json
   *  gives the nodes). Without stations.json the page has no nodes to start them from, and draws none. */
  private pulses(_t: Tile, p: Plan) { for (const st of p.streams) for (let i = st.s0; i < st.s1; i++) { p.sd[i * 4] = -1e4; p.sd[i * 4 + 1] = 0; } }

  /** Every frame, after City.update: the clock, the densities when due, which tiles draw at which stride, the nearest figures. */
  update(cam: THREE.PerspectiveCamera, frame: number, quality: number, pxScale: number) {
    const clock = this.at ?? this.now(), wall = this.wall();
    // the lattice's clock: the wall's seconds in the hour, the same for every visitor
    PU.uPT.value = (wall / 1000) % 3600;
    const reading = this.reading, schools = this.schools;
    if (reading !== this.readingSeen) { this.readingSeen = reading; this.field = { walk: decodeField(reading?.field?.walk), ride: decodeField(reading?.field?.ride) }; this.denWall = 0; }
    if (schools !== this.schoolsSeen) { this.schoolsSeen = schools; this.denWall = 0; for (const t of this.tiles.values()) for (const L of t.layers) for (const st of L.plan.streams) st.schoolDone = false; }
    // the densities, worked out for the clock's moment twice a minute, or at once when the clock jumps or the reading changes
    if (!this.denWall || wall - this.denWall > 30e3 || Math.abs(clock - this.denAt - (wall - this.denWall)) > 120e3) {
      const m0 = this.moment(); this.denAt = clock; this.denWall = wall; for (const t of this.tiles.values()) this.writeTile(t, m0); this.nearDirty = true;
    }
    PU.uSince.value = (clock - this.denAt) / 1000;
    PU.uShow.value.set(this.on.walk ? 1 : 0, this.on.ride ? 1 : 0);
    const any = this.on.walk || this.on.ride, sun = U.uSunDir.value.y > 0.03 && U.uShadowOn.value > 0.5;
    // a tile draws every place while anyone in it may be over uLv.x pixels tall, then every fourth, then every sixteenth
    const px = U.uPx.value, lv = PU.uLv.value, shown: Tile[] = [];
    PU.uFar.value = (2200 * quality) / pxScale;
    for (const t of this.tiles.values()) {
      const want = t.seen === frame && t.vis && any, ph = 1.85 / (Math.max(1, t.near) * px);
      const m = !GROUP ? 1 : ph >= lv.x ? 1 : ph >= lv.y ? 4 : 16;
      let L = t.layers.find((x) => x.m === m) ?? t.layers.find((x) => x.m < m && t.layers.every((y) => y.m <= x.m || y.m > m)) ?? t.layers[0];
      if (L && L.m > m) L = t.layers[0];
      for (const x of t.layers) { x.mark.visible = want && x === L; if (x.shadow) x.shadow.visible = want && sun && x === L && m === 1; }
      if (t.flow) t.flow.mesh.visible = t.seen === frame && t.vis && this.on.flow;
      else if (this.on.flow && t.seen === frame) this.makeFlow(t);
      if (want && m === 1) shown.push(t);
    }
    // the nearest figures: reach and number by quality, as the trees'
    this.near.reach = (170 * quality) / pxScale;
    if (any && shown.length && quality > 0.3) this.near.update(shown, cam.position, Math.round(this.cap * Math.min(1, quality)), this.nearDirty); else if (this.near.drawn || PU.uNear.value.x) this.near.hide();
    this.nearDirty = false;
  }

  // ------------------------------------------------------------------------------------------------------- the flow layer
  /** Ribbons along every link of a tile, coloured by the people an hour on it now. Made when the layer is first turned on. */
  private makeFlow(t: Tile) {
    const Q = t.tile, s = Q.s, pos: number[] = [], rib: number[] = [], idx: number[] = [], link: number[] = [], mode: number[] = [];
    for (let i = 0; i < Q.count; i++) {
      const d = s.d, a = i * 8, walk = (d[a + 1] & 1) === 1, ride = (d[a + 1] & 2) === 2, w = d[a + 4] ? d[a + 4] / 4 : 2, m = walk ? 0 : ride ? 1 : 2; if (m === 2) continue;
      for (let r = Q.first[i]; r < Q.first[i + 1] - 1; r++) {
        const x0 = s.v[r * 4] / 16, y0 = s.v[r * 4 + 1] / 16, z0 = s.v[r * 4 + 2] / 16, x1 = s.v[r * 4 + 4] / 16, y1 = s.v[r * 4 + 5] / 16, z1 = s.v[r * 4 + 6] / 16, L = Math.hypot(x1 - x0, z1 - z0) || 1, ax = (z1 - z0) / L, az = -(x1 - x0) / L, b = pos.length / 3;
        for (const [x, y, z] of [[x0, y0, z0], [x1, y1, z1]]) for (const side of [-1, 1]) { pos.push(x, y, z); rib.push(ax, az, Math.min(w, 6) * 0.35, side); link.push(i); mode.push(m); }
        idx.push(b, b + 1, b + 3, b, b + 3, b + 2);
      }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('rib', new T.Float32BufferAttribute(rib, 4));
    const attr = new T.BufferAttribute(new Float32Array(pos.length / 3), 1); attr.setUsage(T.DynamicDrawUsage); g.setAttribute('flow', attr); g.setIndex(idx); g.boundingSphere = new T.Sphere(new T.Vector3(0, 40, 0), 760);
    const mesh = new T.Mesh(g, M.flow); mesh.position.set(t.cx, 0, t.cz); mesh.renderOrder = 2; mesh.matrixAutoUpdate = false; mesh.updateMatrix(); this.group.add(mesh); mesh.updateMatrixWorld(true);
    t.flow = { mesh, link: Int32Array.from(link), mode: Uint8Array.from(mode), attr }; this.flowColours(t);
  }
  /** People an hour on link i now, by mode. */
  flowOf(t: { tile: PTile }, i: number, m = this.moment()): { walk: number; ride: number } {
    const Q = t.tile, out = { walk: 0, ride: 0 };
    for (const mode of ['walk', 'ride'] as const) {
      const week = Q.week(i, mode); if (!week || !week.volume) continue; const r = rhythmOf(week, Q.kind(i), mode, this.movement, this.D), h = sunHour(m.hour, r, m.reading?.sun as [number, number] | undefined);
      const mid = Q.first[i] + ((Q.first[i + 1] - Q.first[i]) >> 1), x = Q.origin[0] + Q.s.v[mid * 4] / 16, z = Q.origin[1] + Q.s.v[mid * 4 + 2] / 16;
      out[mode] = flowNow(week, r, m.day, h, multiplier(m.reading, mode, r.weather), fieldAt(m.field[mode] ?? null, x, z));
    }
    return out;
  }
  private flowColours(t: Tile) {
    if (!t.flow) return; const m = this.moment(), F = t.flow, a = F.attr.array as Float32Array, memo = new Map<number, number>();
    for (let k = 0; k < F.link.length; k++) {
      const i = F.link[k]; let v = memo.get(i);
      if (v === undefined) { const f = this.flowOf(t, i, m), q = f.walk + f.ride; v = q <= 0 ? -1 : Math.min(0.999, Math.log10(1 + q) / 4); memo.set(i, v); }
      a[k] = v;
    }
    F.attr.needsUpdate = true;
  }

  // ------------------------------------------------------------------------------------------------------------ choosing
  /** The link a ray passes nearest, within a few pixels of it (no figure is ever chosen as a person: a click finds the link).
   *  `maxDist` stops at whatever the ray met first (a building, a tree). */
  pick(ray: THREE.Ray, mpp: number, maxDist = Infinity): LinkHit | null {
    let best: LinkHit | null = null, bd = Infinity; const a = new T.Vector3(), b = new T.Vector3(), onRay = new T.Vector3(), onSeg = new T.Vector3(), sph = new T.Sphere();
    for (const t of this.tiles.values()) {
      if (!t.vis) continue; sph.center.set(t.cx, 40, t.cz); sph.radius = 760; if (!ray.intersectsSphere(sph)) continue;
      const Q = t.tile, s = Q.s;
      for (let i = 0; i < Q.count; i++) {
        const walk = (s.d[i * 8 + 1] & 1) === 1, ride = (s.d[i * 8 + 1] & 2) === 2; if (!((walk && (this.on.walk || this.on.flow)) || (ride && (this.on.ride || this.on.flow)))) continue;
        for (let r = Q.first[i]; r < Q.first[i + 1] - 1; r++) {
          a.set(t.cx + s.v[r * 4] / 16, s.v[r * 4 + 1] / 16 + 0.8, t.cz + s.v[r * 4 + 2] / 16); b.set(t.cx + s.v[r * 4 + 4] / 16, s.v[r * 4 + 5] / 16 + 0.8, t.cz + s.v[r * 4 + 6] / 16);
          const d2 = ray.distanceSqToSegment(a, b, onRay, onSeg), along = onRay.distanceTo(ray.origin); if (along > maxDist) continue;
          const tol = Math.max(2, 7 * mpp * (along / Math.max(1, ray.origin.distanceTo(onSeg)))) ; if (d2 > tol * tol) continue;
          const score = Math.sqrt(d2) / tol + along * 1e-6; if (score < bd) { bd = score; best = { key: t.key, tx: Q.tx, ty: Q.ty, i, dist: along, point: onSeg.clone() }; }
        }
      }
    }
    return best;
  }
  tileOf(key: string) { return this.tiles.get(key) ?? null; }
  stats() { let slots = 0, bytes = 0; for (const t of this.tiles.values()) { bytes += t.bytes; slots += t.layers[0]?.plan.n ?? 0; } return { tiles: this.tiles.size, slots, mb: Math.round(bytes / 1e6), near: this.near.drawn, R: Math.round(PU.uNear.value.x) }; }
}
export { GROUPS, density };

/** The panel's words for link `i` of tile `key` now (app.ts shows them). */
export function linkWords(p: People, key: string, i: number, when: string): { title: string; lines: string[]; basis: string } | null {
  const t = p.tileOf(key); if (!t || i >= t.tile.count) return null; const m = p.moment(), f = p.flowOf(t, i, m);
  return describeLink(t.tile.link(i), f, p.movement, m.day, when);
}
