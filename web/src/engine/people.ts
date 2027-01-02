import type * as THREE from 'three';
import type { U as EnvU } from './env.ts';
import { flag } from './flags.ts';
import { quadGeometry, riderGeometry, walkerGeometry } from './figures.ts';
import { FIG_F, FIG_V, FLOW_F, FLOW_V, MARK_F, MARK_V, SHADOW_F, SHADOW_PX, SHADOW_V } from './people-gl.ts';
import { CHILD_LINK, GROUP, GROUPS, PEOPLE_ADD, ROW, bell, schoolNear, describeLink, decodeField, defaultRhythms, density, flowNow, multiplier, fieldAt, planning, rhythmOf, sunHour, writeDensity, type DayKind, type Moment, type Piece, type Plan, type Stream } from './people-plan.ts';
import { TILE as TILE_M, readPTile, type PTile } from '../../../shared/movement/ptile.ts';
import type { MovementFile, MovementReading } from '../../../shared/movement/shapes.ts';
import { ballOf } from './tile-span.ts';
import { parameters, type Parameters } from '../../../shared/movement/parameters.ts';
import PARAMETERS from '../../../shared/movement/parameters.json';
import type { Folk, FolkKit, Run } from './folk/city.ts';

/** What this module takes from the page rather than importing it: three.js, the shared uniforms and shader code, the city's
 *  time. Imported, they would be shared between the page's own bundle and this module's, and the bundler would split the page
 *  into more files for every city, people or none; handed over, they leave the page's bundle exactly as it was. */
/** the parts of three.js this module uses, all of which the page already bundles */
export type Kit = Pick<typeof import('three'), 'BufferGeometry' | 'BufferAttribute' | 'Float32BufferAttribute' | 'InstancedBufferGeometry' | 'InstancedBufferAttribute' | 'ShaderMaterial' | 'Mesh' | 'Group' | 'Vector2' | 'Vector3' | 'Vector4' | 'Color' | 'Sphere' | 'DynamicDrawUsage' | 'DataTexture'>;
/** three.js's blending constants for a multiplying pass, as numbers, since the page bundles none of them (tests/people.test.ts
 *  holds them equal to three's) */
export const GL = { CustomBlending: 5, AddEquation: 100, ZeroFactor: 200, DstColorFactor: 208, RGBAFormat: 1023, FloatType: 1015 } as const;
export interface Deps { T: Kit; U: typeof EnvU; COMMON_FRAG: string; COMMON_VERT: string; a2c: { value: number }; hourIn: (t: number) => number; timeZone: string; /** the city's wardrobe (shared/city.ts) */ wardrobe?: 'dark'; /** which city, for who lives in it (engine/folk/mix.ts) */ city?: 'sydney' | 'melbourne' }
let T!: Kit, U!: typeof EnvU, D!: Deps;
/** People on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 4). This module is loaded only in a city whose
 *  meta.json lists `p` tiles (main.ts), and draws only the p tiles City hands it (tiles.ts): a city without them loads, draws
 *  and costs exactly what it did. Every figure is simulated.
 *
 *  For each p tile People lays out slots (people-plan.ts) at three strides: every lattice place, every fourth and every
 *  sixteenth. A tile up close draws every place, as figures near the eye and as marks beyond; once a person anywhere in the tile
 *  would be under uLv.x pixels tall, the tile draws only every fourth place, as marks that stand for four people (decision 3),
 *  and further still every sixteenth. A place at a coarser stride is one of the finer stride's own places, drawn the same, so a
 *  tile changing stride changes nothing on the screen; it only costs less. Shadows are drawn for the nearest tiles only.
 *
 *  Each tile's slots are kept in cells (CELLS by CELLS, by where each piece lies), each cell a mesh of its own at each stride
 *  with its own bounds: a cell out of view is not drawn, and a cell far off draws its coarser stride while a near one draws
 *  every place. What a frame costs is the number of places it runs the lattice for (most of them empty, or out of view), so
 *  this is the saving that counts on a phone. */
const makeUniforms = () => ({
  /** the tile's textures being drawn (people-plan.ts Plan), set before each draw */
  uData: { value: null as THREE.DataTexture | null }, uDyn: { value: null as THREE.DataTexture | null }, uOff: { value: new T.Vector2() },
  uPT: { value: 0 }, uSince: { value: 0 }, uGroup: { value: GROUP ? 1 : 0 }, uFar: { value: 6000 },
  uShow: { value: new T.Vector2(1, 1) }, uNear: { value: new T.Vector2(0, 30) }, uNearEye: { value: new T.Vector3() },
  /** pixels: below x a mark stands for four, below y for sixteen; z the smallest a mark is drawn */
  uLv: { value: new T.Vector4(3, 1.5, 1.5, 0) }, uA2C: D.a2c,
  /** the flow layer's colours, from fewest people an hour to most: one blue, light to dark over the day's pale ground and dark to
   *  light over the night's (the dataviz skill's sequential ramp, steps 150, 300, 400, 550, 700, and 650, 500, 400, 250, 100) */
  uRamp: { value: RAMP_DAY.map((h) => new T.Color(h)) }, uRampN: { value: RAMP_NIGHT.map((h) => new T.Color(h)) },
  /** who everybody is, near and far (folk/deck.ts) */ ...(FOLK ? { uDeck: { value: null as THREE.DataTexture | null } } : {}),
});
const STRIDES = GROUP ? [1, 4, 16] : [1];
const FOLK = flag('folk', true, 'people drawn as the modelled people of engine/folk, near and far, chosen by the street and the hour; off, the plain figures (docs/PEOPLE_FIGURES.md)');
const STAGED = flag('peopleStaged', true, 'a people tile laid out a few milliseconds a frame, and drawn once it is done, not all in the frame it arrives');
/** Milliseconds a frame for it. */
const SLICE = 4;
const LEAN = flag('peopleLean', true, 'people drawn from textures many tiles share, so that no draw sets its uniforms again; three.js handed only the meshes being drawn');
const RAMP_DAY = [0xb6d5f8, 0x6aabf1, 0x338ced, 0x1b64be, 0x0e3d7e], RAMP_NIGHT = [0x0f4a96, 0x2370cd, 0x338ced, 0x84b9f3, 0xcce3fd];
function makeMats() {
  const mat = (v: string, f: string, defines: Record<string, number>, o: THREE.ShaderMaterialParameters = {}, own: Partial<typeof PU> = {}) =>
    new T.ShaderMaterial({ uniforms: { ...U, ...PU, ...own }, vertexShader: D.COMMON_VERT + v, fragmentShader: D.COMMON_FRAG + f, defines: { ...defines, ...(D.wardrobe === 'dark' ? { DARK: 1 } : {}), ...(FOLK ? { FOLK: 1 } : {}) }, ...o });
  const multiply: THREE.ShaderMaterialParameters = { transparent: true, depthWrite: false, blending: GL.CustomBlending as THREE.Blending, blendEquation: GL.AddEquation as THREE.BlendingEquation, blendSrc: GL.DstColorFactor as THREE.BlendingSrcFactor, blendDst: GL.ZeroFactor as THREE.BlendingDstFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 };
  const paged = (own: Partial<typeof PU>) => ({
    mark: Object.fromEntries(STRIDES.map((m) => [m, mat(MARK_V, MARK_F, { STRIDE: m, PAGED: 1 }, { alphaToCoverage: true }, own)])) as Record<number, THREE.ShaderMaterial>,
    shadow: mat(SHADOW_V, SHADOW_F, { STRIDE: 1, PAGED: 1 }, multiply, own),
  });
  return {
    /** the marks' and shadows' materials for a page, reading its textures (peopleLean) */ paged,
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


const texture = (a: Float32Array) => { const t = new T.DataTexture(a, ROW, a.length / 4 / ROW, GL.RGBAFormat as THREE.PixelFormat, GL.FloatType as THREE.TextureDataType); t.needsUpdate = true; return t; };
/** Rows of a run of texels of a texture, to upload at its next use. */
const rowsOf = (t: THREE.DataTexture, r0: number, rows: number) => { for (let y = r0; y < r0 + rows; y++) t.addUpdateRange(y * ROW * 4, ROW * 4); t.needsUpdate = true; };
/** Rows of a page's data and of its densities, of ROW texels of 16 bytes: 8 MB and 2 MB. A tile too big for them has a page its size. */
const PAGE = 512, PAGE_DYN = 128;
/** Many tiles' data in one pair of textures, each tile in rows of its own, first fit (peopleLean). */
class Page {
  readonly data: THREE.DataTexture; readonly dyn: THREE.DataTexture; readonly mats: ReturnType<ReturnType<typeof makeMats>['paged']>; private held: { d0: number; dn: number; y0: number; yn: number }[] = [];
  constructor(private rd: number, private ry: number) { this.data = texture(new Float32Array(rd * ROW * 4)); this.dyn = texture(new Float32Array(ry * ROW * 4)); this.mats = M.paged({ uData: { value: this.data }, uDyn: { value: this.dyn } }); }
  private gap(n: number, all: number, at: 'd0' | 'y0', len: 'dn' | 'yn'): number { let y = 0; for (const h of this.held.slice().sort((a, b) => a[at] - b[at])) { if (h[at] - y >= n) return y; y = h[at] + h[len]; } return all - y >= n ? y : -1; }
  /** Room for a tile's textures, filled; null if there is none. */
  take(data: Float32Array, dyn: Float32Array): Slab | null {
    const dn = data.length / 4 / ROW, yn = dyn.length / 4 / ROW, d0 = this.gap(dn, this.rd, 'd0', 'dn'), y0 = this.gap(yn, this.ry, 'y0', 'yn'); if (d0 < 0 || y0 < 0) return null;
    const h = { d0, dn, y0, yn }; this.held.push(h); (this.data.image.data as Float32Array).set(data, d0 * ROW * 4); rowsOf(this.data, d0, dn); const s: Slab = { page: this, base: d0 * ROW, dyn: y0 * ROW, held: h }; this.write(s, dyn); return s;
  }
  write(s: Slab, dyn: Float32Array) { const Y = this.dyn.image.data as Float32Array; if (dyn.buffer !== Y.buffer) Y.set(dyn, s.dyn * 4); rowsOf(this.dyn, s.held.y0, s.held.yn); }
  free(s: Slab) { this.held.splice(this.held.indexOf(s.held), 1); return !this.held.length; }
  dispose() { this.data.dispose(); this.dyn.dispose(); for (const m of [...Object.values(this.mats.mark), this.mats.shadow]) m.dispose(); }
}
/** A tile's place in a page: its first texel in each texture */
interface Slab { page: Page; base: number; dyn: number; held: { d0: number; dn: number; y0: number; yn: number } }
/** The data a mesh of people reads, bound to the shared uniforms just before it draws. */
interface Bound { data: THREE.DataTexture; dyn: THREE.DataTexture; off: [number, number] }
function bind(mesh: THREE.Mesh, b: Bound) {
  mesh.onBeforeRender = (_r, _s, _c, _g, mat) => { PU.uData.value = b.data; PU.uDyn.value = b.dyn; PU.uOff.value.set(b.off[0], b.off[1]); (mat as THREE.ShaderMaterial).uniformsNeedUpdate = true; };
}
function instanced(base: THREE.BufferGeometry, slot: THREE.InstancedBufferAttribute, r = 760): THREE.InstancedBufferGeometry {
  const g = new T.InstancedBufferGeometry();
  for (const k of Object.keys(base.attributes)) g.setAttribute(k, base.getAttribute(k)); g.setIndex(base.getIndex());
  g.setAttribute('slot', slot); g.instanceCount = slot.count; g.boundingSphere = new T.Sphere(new T.Vector3(0, 40, 0), r); return g;
}

interface Layer { m: number; mark: THREE.Mesh; shadow?: THREE.Mesh }
/** Which of some layers draws stride m: its own, or the next finer there is, or the finest. */
const layerFor = (Ls: Layer[], m: number): Layer | undefined => { const L = Ls.find((x) => x.m === m) ?? Ls.find((x) => x.m < m && Ls.every((y) => y.m <= x.m || y.m > m)) ?? Ls[0]; return L && L.m > m ? Ls[0] : L; };
/** A cell of a tile: its pieces' bounds, in the map's frame, and its meshes at each stride */
interface Cell { x0: number; z0: number; x1: number; z1: number; y: number; layers: Layer[];
  /** peopleLean: the layer for strides 1, 4 and 16; the sphere three.js would cull it by; this frame's stride, whether it is in view, and whether it casts shadows */ by: (Layer | undefined)[]; r: number; m: number; vis: boolean; cast: boolean }
/** Cells a side in a tile */
const CELLS = 4;
/** no textures of its own (peopleLean): the tile's are in its page */
const NONE = {} as { data: THREE.DataTexture; dyn: THREE.DataTexture };
interface Tile extends Bound {
  key: string; tile: PTile; cx: number; cz: number; plan: Plan; cells: Cell[];
  /** the whole tile at the coarser strides, one mesh each, drawn when every cell would draw that stride (a far tile) */
  whole: Layer[]; /** peopleLean: its place in a page */ slab?: Slab; bytes: number;
  /** this frame: wanted, in view, the eye's distance to its nearest point */ seen: number; vis: boolean; near: number;
  flow?: { mesh: THREE.Mesh; link: Int32Array; mode: Uint8Array; attr: THREE.BufferAttribute };
  /** what its links fit in, about its middle, for clicks */ ball?: THREE.Sphere;
  /** laid out knowing where the schools are (plan's `schools`) */ schooled: boolean;
  /** its walking streams that start at a node the bake marks (byte 6), by the node: where a pulse's people leave */
  outs: Map<number, Stream[]>;
}
/** What a click on a link finds: the tile, the link, where along the ray. */
export interface LinkHit { key: string; tx: number; ty: number; i: number; dist: number; point: THREE.Vector3 }

/** The nearest places drawn as figures: a walkers' mesh and a riders' mesh, each with room for `room` slots, filled from the
 *  pieces nearest the eye whenever it has moved a fiftieth of the radius, as the trees' NearTrees does. A tile's piece may
 *  reach over several stretches; here it is cut where they meet, each part with as many slots as its length needs, and the
 *  places it covers are the same. Their textures hold each part in eight texels, in the tiles' layout (people-plan.ts Plan) with the strides changed: piece k's stream is
 *  4k (its texels 8k and 8k + 1), the piece itself is texel 8k + 2 (offset 2, piece number 8k), its stretch 2k (texels 8k + 3
 *  to 8k + 6, offset 3), in the map's frame rather than a tile's. */
class Near {
  readonly parts: { g: THREE.InstancedBufferGeometry; m: THREE.Mesh; slot: Float32Array; attr: THREE.InstancedBufferAttribute }[] = [];
  readonly b: Bound; private used = 0; /** the modelled people who stand in for the walkers' figures (FOLK), once they are made */ folk: Folk | null = null; roads: typeof import('./folk/city.ts').street | null = null;
  private last = new T.Vector3(1e9, 0, 0); private sig = ''; reach = 500; band = 60; drawn = 0;
  constructor(readonly room: number, group: THREE.Group) {
    const rows = Math.ceil((2 * room * 8) / ROW);
    this.b = { data: texture(new Float32Array(rows * ROW * 4)), dyn: texture(new Float32Array(rows * ROW * 4)), off: [2, 3] };
    for (const [geo, material] of [[walkerGeometry(T), M.walker], [riderGeometry(T), M.rider]] as const) {
      const slot = new Float32Array(room), attr = new T.InstancedBufferAttribute(slot, 1); attr.setUsage(T.DynamicDrawUsage);
      const g = instanced(geo, attr); g.instanceCount = 0;
      const m = new T.Mesh(g, material); m.frustumCulled = false; m.renderOrder = 8; m.visible = false; m.matrixAutoUpdate = false; group.add(m);
      // these materials draw nothing else, so their textures stay theirs
      if (LEAN) Object.assign(material.uniforms, { uData: { value: this.b.data }, uDyn: { value: this.b.dyn }, uOff: { value: new T.Vector2(this.b.off[0], this.b.off[1]) } }); else bind(m, this.b);
      this.parts.push({ g, m, slot, attr });
    }
  }
  private was = { cap: 0, reach: 0, keys: [] as string[], n: 0 };
  /** Choose the nearest pieces again if the eye has moved or the tiles have; `force` after the densities change. */
  update(tiles: Tile[], eye: THREE.Vector3, cap: number, force: boolean): void {
    let sig = '';
    if (LEAN) { const W = this.was; let same = W.cap === cap && W.reach === (this.reach | 0) && W.keys.length === tiles.length; for (let i = 0; same && i < tiles.length; i++) same = W.keys[i] === tiles[i].key; if (!same) { W.cap = cap; W.reach = this.reach | 0; W.keys = tiles.map((t) => t.key); W.n++; } sig = 'n' + W.n; }
    else { sig = `${cap},${this.reach | 0}`; for (const t of tiles) sig += ',' + t.key; }
    const r = PU.uNear.value.x || this.reach;
    if (!force && sig === this.sig && eye.distanceToSquared(this.last) < Math.max(1, (r * 0.02) ** 2)) return;
    this.sig = sig; this.last.copy(eye);
    const found: { d: number; t: Tile; pc: Piece }[] = [];
    for (const t of tiles) for (const pc of t.plan.pieces) {
      const dx = Math.max(pc.x0 - eye.x, 0, eye.x - pc.x1), dz = Math.max(pc.z0 - eye.z, 0, eye.z - pc.z1), dy = Math.max(Math.abs(pc.y - eye.y) - 25, 0), d = Math.hypot(dx, dy, dz);
      if (d < this.reach) found.push({ d, t, pc });
    }
    found.sort((a, b) => a.d - b.d);
    // each piece cut where its link's stretches meet, so that a near piece has one stretch (the layout above): the nearest
    // pieces of either kind until `cap` slots are taken, which sets the radius
    const room = Math.min(cap, this.room), used = [0, 0], subs: { t: Tile; pc: Piece; q: number; b0: number; b1: number; n: number }[] = []; let R0 = this.reach;
    for (const f of found) {
      const P = f.t.plan, pc = f.pc, si = pc.stream, gap = P.data[si * 8 + 1], dir = Math.sign(P.data[si * 8]), L = P.data[si * 8 + 4], J = P.data[si * 8 + 5], w = pc.rider ? 1 : 0, mine: typeof subs = []; let n = 0;
      for (let q = pc.stretch; q < pc.stretch + pc.ns; q++) {
        const o = (P.off[1] + q * 4) * 4, A0 = P.data[o + 3], A1 = P.data[o + 15], x0 = dir > 0 ? A0 : L - A1, x1 = dir > 0 ? A1 : L - A0, b0 = Math.max(x0, pc.a0), b1 = Math.min(x1, pc.a1);
        if (b1 <= b0) continue;
        const m = Math.floor((b1 - b0) / gap + J) + 1; mine.push({ t: f.t, pc, q, b0, b1, n: m }); n += m;
      }
      if (used[w] + n > room || subs.length + mine.length > 2 * this.room) { R0 = f.d; break; }
      used[w] += n; subs.push(...mine);
    }
    const folk = this.folk?.on ? this.folk : null, runs: Run[] = [];
    const at = [0, 0], D_ = this.b.data.image.data as Float32Array, Y = this.b.dyn.image.data as Float32Array; let k = 0;
    for (const u of subs) {
      const P = u.t.plan, si = u.pc.stream, o = k * 32, w = u.pc.rider ? 1 : 0, p = this.parts[w];
      D_.set(P.data.subarray(si * 8, si * 8 + 8), o); D_[o + 7] = 1; Y.set(P.dyn.subarray(si * 8, si * 8 + 8), o);
      D_[o + 8] = u.b0; D_[o + 9] = u.b1; D_[o + 10] = 4 * k; D_[o + 11] = 2 * k;
      const r0 = (P.off[1] + u.q * 4) * 4;
      for (let c = 0; c < 4; c++) { const q = o + 12 + c * 4, r = r0 + c * 4; D_[q] = P.data[r] + u.t.cx; D_[q + 1] = P.data[r + 1]; D_[q + 2] = P.data[r + 2] + u.t.cz; D_[q + 3] = P.data[r + 3]; }
      if (folk) runs.push({ st: P.streams[si], data: D_.slice(o, o + 8), dyn: Y.slice(o, o + 8), b0: u.b0, b1: u.b1, n: u.n, v: D_.slice(o + 12, o + 28), at: this.streetOf(u.t, P.streams[si]) });
      else for (let j = 0; j < u.n; j++) p.slot[at[w]++] = 8 * k * 32 + j;
      k++;
    }
    // upload the rows used, now or before
    const rows = Math.ceil(Math.max(k, this.used) * 8 / ROW); this.used = k;
    for (const t of [this.b.data, this.b.dyn]) { t.clearUpdateRanges(); for (let y = 0; y < rows; y++) t.addUpdateRange(y * ROW * 4, ROW * 4); if (rows) t.needsUpdate = true; }
    this.drawn = 0; if (folk) folk.runs = runs;
    this.parts.forEach((p, w) => {
      p.g.instanceCount = at[w]; p.m.visible = at[w] > 0; this.drawn += at[w]; if (!at[w]) return;
      p.attr.clearUpdateRanges(); p.attr.addUpdateRange(0, at[w]); p.attr.needsUpdate = true;
    });
    PU.uNearEye.value.copy(eye); PU.uNear.value.set(R0, Math.min(this.band, R0 * 0.3));
  }
  private streets = new WeakMap<Stream, ReturnType<NonNullable<Near['roads']>>>();
  streetOf(t: Tile, st: Stream) { let s = this.streets.get(st); if (!s) this.streets.set(st, (s = this.roads!(st, t.tile.kind(st.link), ((t.tile.s.d[st.link * 8 + 5] << 24) >> 24) * st.dir, D.city ?? 'sydney'))); return s; }
  hide() { this.folk?.hide(); for (const p of this.parts) p.m.visible = false; this.drawn = 0; PU.uNear.value.set(0, this.band); this.sig = ''; }
}

/** `P` defaults to shared/movement/parameters.json, bundled with this module (a dynamic import of its own would split the page's
 *  bundle, as Deps explains) */
export interface PeopleOptions { movement: MovementFile | null; P?: Parameters; stations?: StationNodes[] | null }
/** A station's, stop's or wharf's nodes on the network, which the page starts a pulse from: the bake writes these alone, as
 *  `city/stations.json`, named in meta.json's `stations`, and marks each in byte 6 with its entry's kind. */
export interface StationNodes { id: string; nodes: number[] }
/** Seconds from a vehicle coming to rest to its first people reaching the street (the plan, "Pulses"), and over which they
 *  leave. */
const PULSE_DELAY = 40, PULSE_SPAN = 90;
/** Seconds: the densities' slope looks this far ahead (writeDensity's dt), and a ground's crowd is added at both ends of it. */
const DENSITY_AHEAD = 60;
/** The seconds over which a pulse's people leave, where the reading gives them (`span`, workstream L: a ground's crowd before
 *  a fixture, 35 minutes from 45 before the start), else 0. Read as `until` was, before the contract's type has it. */
const spanOf = (pu: unknown) => { const s = (pu as { span?: unknown }).span; return typeof s === 'number' && s > 0 ? Math.min(7200, s) : 0; };
/** ms: a frame whose clock moves this much more (or less) than its wall is a jump, and every tile is worked out at once.
 *  Playback at 60× moves a minute in a second's frame. */
const JUMP = 60e3;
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
  /** the env reading `movement` now, or null: then every multiplier is one, and there is no field and no pulse (NO_READING).
   *  Past its end (`until`) it is no reading (readingAt). */
  reading: Partial<MovementReading> | null = null;
  /** schools, [x, z] pairs in the map's frame, from places.json; null until it loads */
  schools: Float32Array | null = null;
  /** the clock's time (ms), which the number of people follows; the wall's time, which their walking follows */
  now = () => Date.now(); wall = () => Date.now();
  /** a still moment for the sheets: the time the numbers are worked out for, whatever the clock says */
  at: number | null = null;
  /** figures up close: on the device tiers' quality, as many as `cap` × quality */
  near: Near; cap = 6000;
  private denAt = 0; private denWall = 0;
  /** the next densities, worked out a tile a frame into copies and shown together once every tile has them */
  private next: { at: number; wall: number; todo: Tile[]; done: [Tile, Float32Array][] } | null = null;
  /** a new reading, or a reading's end, not yet worked out: the next frame starts a pass for it */
  private stale = false;
  /** the clock, the wall and the still's time at the last frame, to tell a jump from the clock's steady advance */
  private seen: { clock: number; wall: number; at: number | null } = { clock: 0, wall: 0, at: null };
  private readingSeen: unknown = null; private fieldOf: unknown = null; private schoolsSeen: unknown = null; private nearDirty = false;
  private stations: Map<string, Set<number>> | null = null;
  /** tiles to lay out again now that the schools are known */ private again: string[] = [];
  constructor(o: PeopleOptions) {
    this.movement = o.movement; this.P = o.P ?? parameters(PARAMETERS); this.D = defaultRhythms(this.P); this.group.matrixAutoUpdate = false; this.near = new Near(this.cap, this.group);
    if (o.stations) this.useStations(o.stations);
    if (FOLK) void import('./folk/city.ts').then((m) => { if (this.near.folk) return; const f = new m.Folk({ T: T as FolkKit, U: U as never, vert: D.COMMON_VERT, frag: D.COMMON_FRAG, city: D.city ?? 'sydney', dark: D.wardrobe === 'dark' }); this.near.folk = f; this.near.roads = m.street; });
  }
  /** Stations' nodes, for pulses. */
  useStations(list: StationNodes[]) { this.stations = new Map(list.map((s) => [s.id, new Set(s.nodes)])); this.denWall = 0; }

  /** A p tile's sections, as the worker decoded them: slots laid out and meshes made. Returns the bytes it keeps on the card. */
  add(key: string, tx: number, ty: number, s: Record<string, unknown>, later?: (bytes: number) => void): number {
    if (!later || !STAGED) return this.build(key, readPTile(s, tx, ty));
    // City gives `later` to be told the bytes when it is done; until then it counts what the tile's sections take, and the tile is not drawn
    this.jobs.push({ key, g: this.laying(key, readPTile(s, tx, ty)), later }); let n = 0; for (const a of Object.values(s)) n += (a as Uint8Array | undefined)?.byteLength ?? 0; return n;
  }
  /** Have a tile laid out again if that was done before the schools were known and a link of it is near one. */
  private school(t: Tile) { const S = this.schools; if (S && !t.schooled && t.plan.streams.some((st) => st.mode === 'walk' && st.kind === 0 && !st.pace && schoolNear(S, st.mx, st.mz) >= CHILD_LINK)) this.again.push(t.key); }
  private build(key: string, tile: PTile): number { const g = this.laying(key, tile); for (;;) { const r = g.next(); if (r.done) return r.value; } }
  /** Tiles being laid out, a few milliseconds a frame between them, in the order they came. */
  private jobs: { key: string; g: Generator<void, number>; later: (bytes: number) => void }[] = [];
  private lay() { if (!this.jobs.length) return; const end = performance.now() + SLICE; do { const r = this.jobs[0].g.next(); if (r.done) this.jobs.shift()!.later(r.value); } while (this.jobs.length && performance.now() < end); }
  /** add() in steps. Everything it leaves on the card or in this.tiles is done in the last one, so one dropped half way leaves nothing. */
  private *laying(key: string, tile: PTile): Generator<void, number> {
    const [cx, cz] = tile.origin, schools = this.schools, p = yield* planning({ tile, P: this.P, D: this.D, movement: this.movement, strides: STRIDES, schools });
    const t: Tile = { key, tile, cx, cz, plan: p, schooled: !!schools, ...(LEAN ? NONE : { data: texture(p.data), dyn: texture(p.dyn) }), off: p.off, cells: [], whole: [], bytes: (p.data.length + p.dyn.length) * 4, seen: -1, vis: false, near: Infinity, outs: new Map() };
    for (const st of p.streams) {
      if (st.mode !== 'walk') continue; const end = st.dir > 0 ? 0 : 1; if (((tile.s.d[st.link * 8 + 6] >> (end * 2)) & 3) === 0) continue;
      const node = tile.s.e[st.link * 2 + end]; (t.outs.get(node) ?? t.outs.set(node, []).get(node)!).push(st);
    }
    yield;
    // each piece's cell, by the middle of its bounds; each cell's bounds, the union of its pieces'
    const size = TILE_M / CELLS, of = new Uint8Array(p.pieces.length), box = Array.from({ length: CELLS * CELLS }, () => ({ x0: Infinity, z0: Infinity, x1: -Infinity, z1: -Infinity, y: 0, y0: Infinity, y1: -Infinity, n: 0 }));
    p.pieces.forEach((pc, k) => {
      const i = Math.min(CELLS - 1, Math.max(0, Math.floor(((pc.x0 + pc.x1) / 2 - cx + TILE_M / 2) / size))), j = Math.min(CELLS - 1, Math.max(0, Math.floor(((pc.z0 + pc.z1) / 2 - cz + TILE_M / 2) / size))), b = box[(of[k] = j * CELLS + i)];
      b.x0 = Math.min(b.x0, pc.x0); b.z0 = Math.min(b.z0, pc.z0); b.x1 = Math.max(b.x1, pc.x1); b.z1 = Math.max(b.z1, pc.z1); b.y0 = Math.min(b.y0, pc.y); b.y1 = Math.max(b.y1, pc.y); b.y += pc.y; b.n++;
    });
    const mesh = (slot: THREE.InstancedBufferAttribute, mat: THREE.ShaderMaterial, order: number, b: (typeof box)[number]) => {
      const g = instanced(QUAD, slot), r = Math.hypot(b.x1 - b.x0, b.y1 - b.y0, b.z1 - b.z0) / 2 + 30; g.boundingSphere = new T.Sphere(new T.Vector3((b.x0 + b.x1) / 2 - cx, (b.y0 + b.y1) / 2 + 1, (b.z0 + b.z1) / 2 - cz), r);
      if (t.slab) {
        // its bounds kept for update() to cull by; three.js sorts it by the tile's middle. Its matrix is not its parent's to change
        g.boundingSphere.center.set(0, 0, 0); const o = new T.Mesh(g, order === 3 ? t.slab.page.mats.shadow : t.slab.page.mats.mark[(mat.defines as { STRIDE: number }).STRIDE]), S = t.slab;
        o.renderOrder = order; o.frustumCulled = false; o.matrixAutoUpdate = o.matrixWorldAutoUpdate = false; o.matrixWorld.set(S.base, S.base + p.off[0], 0, cx, S.dyn, S.base + p.off[1], 0, 0, 0, 0, 0, cz, 0, 0, 0, 1); o.parent = this.group; return o;
      }
      const o = new T.Mesh(g, mat); o.position.set(cx, 0, cz); o.renderOrder = order; o.visible = false; o.matrixAutoUpdate = false; o.updateMatrix(); bind(o, t); this.group.add(o); o.updateMatrixWorld(true); return o;
    };
    yield;
    // each stride's slots by cell, in their order, in one pass
    const byCell = !PEOPLE_ADD ? null : new Map(STRIDES.map((m) => { const all = p.slots[m], at = new Int32Array(CELLS * CELLS + 1); if (!all) return [m, [] as Float32Array[]] as const; for (let i = 0; i < all.length; i++) at[of[all[i] >> 5] + 1]++; for (let c = 0; c < CELLS * CELLS; c++) at[c + 1] += at[c]; const out = new Float32Array(all.length), to = at.slice(); for (let i = 0; i < all.length; i++) out[to[of[all[i] >> 5]]++] = all[i]; return [m, Array.from({ length: CELLS * CELLS }, (_, c) => out.slice(at[c], at[c + 1]))] as const; }));
    yield; if (LEAN && p.n) { const S = (t.slab = this.room(p.data, p.dyn)), D = S.page.data.image.data as Float32Array, Y = S.page.dyn.image.data as Float32Array; /* the plan reads its page's copy, and its own goes */ p.data = D.subarray(S.base * 4, S.base * 4 + p.data.length); p.dyn = Y.subarray(S.dyn * 4, S.dyn * 4 + p.dyn.length); }
    if (p.n) box.forEach((b, c) => {
      if (!b.n) return; const cell: Cell = { x0: b.x0, z0: b.z0, x1: b.x1, z1: b.z1, y: b.y / b.n, layers: [], by: [], r: Math.hypot(b.x1 - b.x0, 2 * Math.max(b.y1 - b.y / b.n, b.y / b.n - b.y0), b.z1 - b.z0) / 2 + 30, m: 0, vis: false, cast: false };
      for (const m of STRIDES) {
        const all = p.slots[m]; if (!all?.length) continue; const slots = byCell ? byCell.get(m)![c]! : all.filter((v) => of[v >> 5] === c); if (!slots.length) continue;
        const slot = new T.InstancedBufferAttribute(slots, 1), L: Layer = { m, mark: mesh(slot, M.mark[m], 8, b) };
        if (m === 1) L.shadow = mesh(slot, M.shadow, 3, b);
        cell.layers.push(L); t.bytes += slots.length * 4;
      }
      cell.by = [1, 4, 16].map((m) => layerFor(cell.layers, m)); if (cell.layers.length) t.cells.push(cell);
    });
    // and the whole tile, at every fourth and every sixteenth place: sixteen meshes cost a far tile more than one does
    const all = box.filter((b) => b.n).reduce((u, b) => ({ x0: Math.min(u.x0, b.x0), z0: Math.min(u.z0, b.z0), x1: Math.max(u.x1, b.x1), z1: Math.max(u.z1, b.z1), y: u.y + b.y, y0: Math.min(u.y0, b.y0), y1: Math.max(u.y1, b.y1), n: u.n + b.n }), { x0: Infinity, z0: Infinity, x1: -Infinity, z1: -Infinity, y: 0, y0: Infinity, y1: -Infinity, n: 0 });
    if (p.n) for (const m of STRIDES) { const slots = p.slots[m]; if (m === 1 || !slots?.length) continue; t.whole.push({ m, mark: mesh(new T.InstancedBufferAttribute(slots, 1), M.mark[m], 8, all) }); t.bytes += slots.length * 4; }
    // its densities for the moment the others show, and for the next if that is being worked out (none while nothing is drawn)
    this.tiles.set(key, t); this.school(t); /* the schools may have come while it was being laid out */ if (this.denWall) this.writeTile(t, this.denAt); this.next?.todo.push(t); return t.bytes;
  }
  private pages: Page[] = [];
  private room(data: Float32Array, dyn: Float32Array): Slab {
    for (const g of this.pages) { const s = g.take(data, dyn); if (s) return s; }
    const g = new Page(Math.max(PAGE, data.length / 4 / ROW), Math.max(PAGE_DYN, dyn.length / 4 / ROW)); this.pages.push(g); return g.take(data, dyn)!;
  }
  /** A tile's densities, changed: to be sent to the card. */
  private sent(t: Tile) { if (t.slab) t.slab.page.write(t.slab, t.plan.dyn); else if (!LEAN) t.dyn.needsUpdate = true; }
  drop(key: string) {
    const j = this.jobs.findIndex((x) => x.key === key); if (j >= 0) this.jobs.splice(j, 1);
    const t = this.tiles.get(key); if (!t) return; this.tiles.delete(key);
    for (const L of [...t.cells.flatMap((c) => c.layers), ...t.whole]) for (const o of [L.mark, L.shadow]) if (o) { this.group.remove(o); o.geometry.dispose(); }
    if (t.slab) { const g = t.slab.page; if (g.free(t.slab)) { g.dispose(); this.pages.splice(this.pages.indexOf(g), 1); } } else if (!LEAN) { t.data.dispose(); t.dyn.dispose(); }
    if (t.flow) { this.group.remove(t.flow.mesh); t.flow.mesh.geometry.dispose(); }
    this.nearDirty = true;
  }
  /** City says a p tile is wanted this frame: whether it is in view and how far its nearest point is from the eye. */
  see(key: string, frame: number, vis: boolean, near: number) { const t = this.tiles.get(key); if (t) { t.seen = frame; t.vis = vis; t.near = near; } }

  /** The moment the numbers are for: the clock's (or the still's), its kind of day and hour, the reading. */
  moment(dt = 0): Moment { return this.momentAt(this.at ?? this.now(), dt); }
  private momentAt(base: number, dt = 0): Moment {
    // the reading's end is judged at the moment itself, not at the moment the slope looks ahead to: L's readings end 30 s after
    // they are made, and the next takes their place
    const t = base + dt * 1000, r = this.readingAt(base), day = dayKind(t, r), hour = D.hourIn(t);
    return { day, hour, reading: r, field: r ? this.field : {}, school: r?.school ?? day === 'weekday', bell: bell(hour) };
  }
  /** The reading at time t (ms): none from its end (`until`, workstream L), so that the typical week is drawn and nothing old is
   *  drawn as now. A reading with no end, made before L gave readings one, stands as it is. */
  readingAt(t: number): Partial<MovementReading> | null {
    const r = this.reading, until = (r as { until?: unknown } | null)?.until; return r && !(typeof until === 'number' && t >= until) ? r : null;
  }
  private field: Moment['field'] = {};
  /** A tile's densities and pulses for the clock's time `at` (ms): into its texture, or into `into`, a copy of its `dyn`. */
  private writeTile(t: Tile, at: number, into?: Float32Array) {
    const p = t.plan, live = p.dyn, m0 = this.momentAt(at); if (into) p.dyn = into;
    try { this.schoolOf(p.streams); writeDensity(p, (dt) => (dt ? this.momentAt(at, dt) : m0), DENSITY_AHEAD); this.pulses(t, p, at); const F = this.near.folk; if (F?.on) for (const st of p.streams) p.dyn[st.i * 8 + 7] = F.code(st, this.near.streetOf(t, st)); } finally { p.dyn = live; }
    if (!into) { this.sent(t); this.flowColours(t); }
  }
  /** How near a school each walking stream is, once places.json has given the schools: 1 at the gate, 0 from 400 m. */
  private schoolOf(streams: Stream[]) {
    const S = this.schools; if (!S) return;
    for (const st of streams) { if (st.schoolDone) continue; st.schoolDone = true; if (st.mode !== 'walk' || st.kind !== 0) continue; st.school = schoolNear(S, st.mx, st.mz); }
  }
  /** Pulses: people off a train, tram, bus or ferry, walking out along the links that leave its station's nodes (the reading's
   *  `pulses`; useStations gives the nodes), shared equally between those links and, on each, between its ways out and its
   *  streams. Each
   *  stream holds one pulse, the last; its people are the places that come onto the link in the PULSE_SPAN seconds (or more,
   *  for a crowd) from PULSE_DELAY after the vehicle came to rest. They walk that first link only, and fade at its end as everyone does.
   *  A pulse with a span (a ground's crowd) is people leaving from its time for that many seconds: added to each stream's
   *  density while it lasts, from the moment the densities are worked out for and the minute their slope looks ahead to, as
   *  many as the stream holds at 0.85 to a place with its own people and no more. It has no pulse of its own on the stream,
   *  so a train's people may come out among it.
   *  Without the stations' nodes the page has nowhere to start them, and draws none. */
  private pulses(t: Tile, p: Plan, at: number) {
    for (const st of p.streams) p.dyn.set([-1e4, 0, 0], st.i * 8 + 4);
    const R = this.readingAt(at)?.pulses, S = this.stations; if (!R?.length || !S) return;
    for (const pu of R) {
      const nodes = S.get(pu.station), span = spanOf(pu), t0 = ((pu.t > 1e11 ? pu.t : pu.t * 1000) - at) / 1000 + (span ? 0 : PULSE_DELAY);
      if (!nodes || (span ? t0 > DENSITY_AHEAD || t0 + span <= 0 : t0 < -900 || t0 > 600)) continue;
      // none of this station's ways out in this tile: nothing to draw here
      const mine = this.leaving(t, nodes); if (!mine.length) continue;
      // the links that leave this station's nodes, in every loaded tile: how many, to share the people between them
      let links = 0;
      for (const u of this.tiles.values()) { const seen = new Set<number>(); for (const st of u === t ? mine : this.leaving(u, nodes)) if (!seen.has(st.link)) { seen.add(st.link); links++; } }
      // a link both of whose ends are this station's nodes is left by both ways: its share is split between them, not taken by
      // each; a stream's people are then its way's share of its link's, by its kind
      const ways = new Map<number, number>(); for (const st of mine) ways.set(st.link, (ways.get(st.link) ?? 0) | (st.dir > 0 ? 1 : 2));
      const each = (st: Stream) => ((pu.n / links) * st.share) / (ways.get(st.link) === 3 ? 2 : 1);
      if (span) {
        for (const st of mine) {
          const o = st.i * 8, n = each(st), c = Math.min((n * st.gap) / (span * st.speed), Math.max(0, 0.85 - p.dyn[o]));
          const on = (s: number) => (s >= t0 && s < t0 + span ? c : 0), c0 = on(0), c1 = on(DENSITY_AHEAD);
          p.dyn[o] += c0; p.dyn[o + 1] += (c1 - c0) / DENSITY_AHEAD;
        }
        continue;
      }
      // people a place can hold: a crowd too big for PULSE_SPAN seconds takes longer to leave, at most 0.85 to a place
      for (const st of mine) { const n = each(st), span = Math.max(PULSE_SPAN, (n * st.gap) / (0.85 * st.speed)); p.dyn.set([t0, (n * st.gap) / (span * st.speed), span], st.i * 8 + 4); }
    }
  }
  /** The words of each crowd drawn on link i of a tile now: a pulse whose people are on the link at this moment (decision 6: the
   *  panel says the crowd is simulated; the pulse's own `why` says from what). */
  crowdsOn(key: string, i: number, at = this.at ?? this.now()): string[] {
    const t = this.tiles.get(key), R = this.readingAt(at)?.pulses, S = this.stations, out: string[] = []; if (!t || !R?.length || !S) return out;
    for (const pu of R) {
      const nodes = S.get(pu.station); if (!nodes) continue; const sp = spanOf(pu), t0 = (pu.t > 1e11 ? pu.t : pu.t * 1000) + (sp ? 0 : PULSE_DELAY * 1000);
      for (const st of this.leaving(t, nodes)) {
        if (st.link !== i) continue; const span = sp || Math.max(PULSE_SPAN, t.plan.dyn[st.i * 8 + 6] || 0), len = t.plan.data[st.i * 8 + 4];
        if (at >= t0 && at <= t0 + (span + len / st.speed) * 1000) { out.push(pu.why); break; }
      }
    }
    return out;
  }
  /** A tile's walking streams that start at one of these nodes: any the bake marks in byte 6 (a station's, a stop's or a
   *  wharf's; the contract's amendments from wave 2) that the entry lists. */
  private leaving(t: Tile, nodes: Set<number>): Stream[] {
    const out: Stream[] = []; for (const n of nodes) { const s = t.outs.get(n); if (s) for (const st of s) out.push(st); }
    return out;
  }

  /** Every frame, after City.update: the clock, the densities when due, which tiles draw at which stride, the nearest figures. */
  update(cam: THREE.PerspectiveCamera, frame: number, quality: number, pxScale: number) {
    this.lay(); const clock = this.at ?? this.now(), wall = this.wall();
    // the lattice's clock: the wall's seconds in the hour, the same for every visitor
    PU.uPT.value = (wall / 1000) % 3600;
    const reading = this.reading, live = this.readingAt(clock), schools = this.schools;
    if (reading !== this.fieldOf) { this.fieldOf = reading; this.field = { walk: decodeField(reading?.field?.walk), ride: decodeField(reading?.field?.ride) }; }
    // a new reading, or this one's end: a pass for it, a tile a frame
    if (live !== this.readingSeen) { this.readingSeen = live; this.stale = true; }
    if (schools !== this.schoolsSeen) {
      this.schoolsSeen = schools; this.denWall = 0; for (const t of this.tiles.values()) for (const st of t.plan.streams) st.schoolDone = false;
      // tiles laid out before the schools were known: those with a link near one are laid out again, one a frame, so that
      // the link is walked at a child's pace (people-plan.ts childLink)
      for (const t of this.tiles.values()) this.school(t);
    }
    const redo = this.again.pop(), old = redo ? this.tiles.get(redo) : undefined;
    if (old && !old.schooled && this.schools) { this.drop(old.key); this.build(old.key, old.tile); const t = this.tiles.get(old.key)!; t.seen = old.seen; t.vis = old.vis; t.near = old.near; }
    // the densities, for the clock's moment. None while nothing is drawn. Every tile's at once when first drawn and when the
    // clock jumps: a seek, going live, the still's time changing (a frame whose clock moves JUMP more than its wall). Otherwise
    // in passes, a tile a frame (more if they fit in a millisecond) into copies, shown together when all are done, so that
    // every tile's people follow one moment and no frame works out all of them (12 to 16 ms for 20 of N's tiles on an M1
    // Ultra, more on a phone): one for a new reading or a reading's end, which restarts a pass under way, and one whenever the
    // clock is half a minute past the moment shown, live or in playback at up to 60×
    const jumped = this.at !== this.seen.at || Math.abs(clock - this.seen.clock - (wall - this.seen.wall)) > JUMP;
    this.seen = { clock, wall, at: this.at };
    if (!(this.on.walk || this.on.ride || this.on.flow)) { this.denWall = 0; this.next = null; }
    else if (!this.denWall || jumped) {
      this.next = null; this.stale = false; this.denAt = clock; this.denWall = wall; for (const t of this.tiles.values()) this.writeTile(t, clock); this.nearDirty = true;
    } else {
      if (this.stale || (!this.next && Math.abs(clock - this.denAt) > 30e3)) { this.stale = false; this.next = { at: clock, wall, todo: [...this.tiles.values()], done: [] }; }
      const n = this.next, t0 = performance.now();
      while (n?.todo.length) {
        const t = n.todo.pop()!; if (this.tiles.get(t.key) === t) { const into = t.plan.dyn.slice(); this.writeTile(t, n.at, into); n.done.push([t, into]); }
        if (performance.now() - t0 > 1) break;
      }
      if (n && !n.todo.length) {
        for (const [t, into] of n.done) if (this.tiles.get(t.key) === t) { t.plan.dyn.set(into); this.sent(t); this.flowColours(t); }
        this.denAt = n.at; this.denWall = n.wall; this.next = null; this.nearDirty = true;
      }
    }
    PU.uSince.value = (clock - this.denAt) / 1000;
    PU.uShow.value.set(this.on.walk ? 1 : 0, this.on.ride ? 1 : 0);
    // nothing drawn: the group hidden whole, so that three.js does not visit its meshes, and nothing more done
    this.group.visible = this.on.walk || this.on.ride || this.on.flow;
    if (!this.group.visible) { if (this.near.drawn || PU.uNear.value.x) this.near.hide(); this.nearDirty = false; return; }
    const any = this.on.walk || this.on.ride, sun = U.uSunDir.value.y > 0.03 && U.uShadowOn.value > 0.5;
    // a cell draws every place while anyone in it may be over uLv.x pixels tall, then every fourth, then every sixteenth
    // shadows fade out between 1.2 and 3 times the focus distance (people-gl.ts SHADOW_V), and are cast by no one under
    // SHADOW_PX pixels tall: none drawn for a cell beyond either
    const px = U.uPx.value, lv = PU.uLv.value, shown: Tile[] = [], shadowTo = 3 * U.uFocusDist.value, e = cam.position;
    PU.uFar.value = (2200 * quality) / pxScale;
    if (LEAN) this.choose(cam, frame, any, sun, shadowTo, shown); else
    for (const t of this.tiles.values()) {
      const want = t.seen === frame && t.vis && any; let fine = false, one = -1;
      const pick = (Ls: Layer[], m: number) => { const L = Ls.find((x) => x.m === m) ?? Ls.find((x) => x.m < m && Ls.every((y) => y.m <= x.m || y.m > m)) ?? Ls[0]; return L && L.m > m ? Ls[0] : L; };
      const how = t.cells.map((c) => {
        const d = Math.hypot(Math.max(c.x0 - e.x, 0, e.x - c.x1), Math.max(Math.abs(c.y - e.y) - 25, 0), Math.max(c.z0 - e.z, 0, e.z - c.z1)), ph = 1.85 / (Math.max(1, d) * px);
        const m = !GROUP ? 1 : ph >= lv.x ? 1 : ph >= lv.y ? 4 : 16; one = one === -1 || one === m ? m : 0; if (m === 1) fine = true; return { d, ph, m };
      });
      // every cell at the same coarser stride: the whole tile in one mesh
      const whole = want && one > 1 ? pick(t.whole, one) : undefined;
      for (const x of t.whole) x.mark.visible = !!whole && x === whole;
      t.cells.forEach((c, k) => {
        const { d, ph, m } = how[k], L = whole ? undefined : pick(c.layers, m);
        for (const x of c.layers) { x.mark.visible = want && x === L; if (x.shadow) x.shadow.visible = want && sun && x === L && m === 1 && d < shadowTo && ph >= SHADOW_PX; }
      });
      if (t.flow) t.flow.mesh.visible = t.seen === frame && t.vis && this.on.flow;
      else if (this.on.flow && t.seen === frame) this.makeFlow(t);
      if (want && fine) shown.push(t);
    }
    // the nearest figures: reach and number by quality, as the trees'
    this.near.reach = (170 * quality) / pxScale;
    if (any && shown.length && quality > 0.3) this.near.update(shown, cam.position, Math.round(this.cap * Math.min(1, quality)), this.nearDirty); else if (this.near.drawn || PU.uNear.value.x) this.near.hide();
    this.nearDirty = false;
    const F = this.near.folk;
    if (F && !F.on) { if (F.grow()) { this.nearDirty = this.stale = true; const u = (PU as { uDeck?: { value: unknown } }).uDeck; if (u) u.value = F.decks.tex; } }
    else if (F) { const m = this.moment(); F.decks.tend(m.hour, m.day !== 'weekday'); if (F.seated.length || F.runs.length && PU.uNear.value.x) F.frame(cam, PU.uPT.value, PU.uSince.value, PU.uNear.value, PU.uNearEye.value); else F.hide(); }
  }

  /** Which meshes draw, as the loop in update() chooses them, and three.js handed those alone: it visits every child of the group,
   *  drawn or not, twice a frame, and a few dozen tiles have thousands. Cells are culled here, as three.js culls a mesh by its
   *  sphere: a paged mesh's matrix is not one three.js could move a sphere by. */
  private choose(cam: THREE.PerspectiveCamera, frame: number, any: boolean, sun: boolean, shadowTo: number, shown: Tile[]) {
    const px = U.uPx.value, lv = PU.uLv.value, e = cam.position, P = this.planes, A = cam.projectionMatrix.elements, B = cam.matrixWorldInverse.elements, C = this.group.children as THREE.Object3D[]; C.length = 0;
    // the view's six planes: the fourth row of the projection times the view, plus and minus each of the others
    for (let c = 0; c < 4; c++) { const at = (r: number) => A[r] * B[c * 4] + A[r + 4] * B[c * 4 + 1] + A[r + 8] * B[c * 4 + 2] + A[r + 12] * B[c * 4 + 3], w = at(3); for (let k = 0; k < 3; k++) { const v = at(k); P[k * 8 + c] = w + v; P[k * 8 + 4 + c] = w - v; } }
    for (let i = 0; i < 24; i += 4) { const l = 1 / Math.hypot(P[i], P[i + 1], P[i + 2]); P[i] *= l; P[i + 1] *= l; P[i + 2] *= l; P[i + 3] *= l; }
    const put = (o: THREE.Mesh | undefined) => { if (o) { o.visible = true; C.push(o); } };
    for (const t of this.tiles.values()) {
      const here = t.seen === frame && t.vis;
      if (here && any) {
        let one = -1, fine = false;
        for (const c of t.cells) {
          const d = Math.hypot(Math.max(c.x0 - e.x, 0, e.x - c.x1), Math.max(Math.abs(c.y - e.y) - 25, 0), Math.max(c.z0 - e.z, 0, e.z - c.z1)), ph = 1.85 / (Math.max(1, d) * px), m = !GROUP ? 1 : ph >= lv.x ? 1 : ph >= lv.y ? 4 : 16;
          one = one === -1 || one === m ? m : 0; if (m === 1) fine = true; c.m = m; c.cast = sun && m === 1 && d < shadowTo && ph >= SHADOW_PX;
          const x = (c.x0 + c.x1) / 2, y = c.y + 1, z = (c.z0 + c.z1) / 2; c.vis = true; for (let i = 0; i < 24; i += 4) if (P[i] * x + P[i + 1] * y + P[i + 2] * z + P[i + 3] < -c.r) { c.vis = false; break; }
        }
        const whole = one > 1 ? layerFor(t.whole, one) : undefined;
        if (whole) put(whole.mark);
        else for (const c of t.cells) { if (!c.vis) continue; const L = c.by[c.m === 1 ? 0 : c.m === 4 ? 1 : 2]; put(L?.mark); if (c.cast) put(L?.shadow); }
        if (fine) shown.push(t);
      }
      if (t.flow) { t.flow.mesh.visible = here && this.on.flow; if (t.flow.mesh.visible) C.push(t.flow.mesh); } else if (this.on.flow && t.seen === frame) this.makeFlow(t);
    }
    for (const p of this.near.parts) C.push(p.m); if (this.near.folk) C.push(this.near.folk.group);
  }
  private planes = new Float64Array(24);

  // ------------------------------------------------------------------------------------------------------- the flow layer
  /** Ribbons along every link of a tile, coloured by the people an hour on it now. Made when the layer is first turned on. */
  private makeFlow(t: Tile) {
    const Q = t.tile, s = Q.s, pos: number[] = [], rib: number[] = [], idx: number[] = [], link: number[] = [], mode: number[] = [];
    for (let i = 0; i < Q.count; i++) {
      const d = s.d, a = i * 8, walk = (d[a + 1] & 1) === 1, ride = (d[a + 1] & 2) === 2, w = d[a + 4] ? d[a + 4] / 4 : 2, m = walk ? 0 : ride ? 1 : 2; if (m === 2 || (d[a + 1] & 64) === 64) continue; // none in a tunnel
      for (let r = Q.first[i]; r < Q.first[i + 1] - 1; r++) {
        const x0 = s.v[r * 4] / 16, y0 = s.v[r * 4 + 1] / 16, z0 = s.v[r * 4 + 2] / 16, x1 = s.v[r * 4 + 4] / 16, y1 = s.v[r * 4 + 5] / 16, z1 = s.v[r * 4 + 6] / 16, L = Math.hypot(x1 - x0, z1 - z0) || 1, ax = (z1 - z0) / L, az = -(x1 - x0) / L, b = pos.length / 3;
        for (const [x, y, z] of [[x0, y0, z0], [x1, y1, z1]]) for (const side of [-1, 1]) { pos.push(x, y, z); rib.push(ax, az, Math.min(w, 6) * 0.35, side); link.push(i); mode.push(m); }
        idx.push(b, b + 3, b + 1, b, b + 2, b + 3); // counter-clockwise seen from above, or the ribbon is culled as a back face
      }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('rib', new T.Float32BufferAttribute(rib, 4));
    const attr = new T.BufferAttribute(new Float32Array(pos.length / 3), 1); attr.setUsage(T.DynamicDrawUsage); g.setAttribute('flow', attr); g.setIndex(idx); g.boundingSphere = ballOf(new T.Sphere(), s.v, 30);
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
      if (!t.vis) continue; const Q = t.tile, s = Q.s; sph.copy((t.ball ??= ballOf(new T.Sphere(), s.v, 30))); sph.center.x += t.cx; sph.center.z += t.cz; if (!ray.intersectsSphere(sph)) continue;
      for (let i = 0; i < Q.count; i++) {
        // a link riders walk across (bit 7) is the riding layer's only where its week has riders on it
        const walk = (s.d[i * 8 + 1] & 1) === 1, ride = (s.d[i * 8 + 1] & 2) === 2 && ((s.d[i * 8 + 1] & 128) === 0 || !!s.r?.[i * 4]); if ((s.d[i * 8 + 1] & 64) === 64 || !((walk && (this.on.walk || this.on.flow)) || (ride && (this.on.ride || this.on.flow)))) continue;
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
  stats() { let slots = 0, bytes = 0; for (const t of this.tiles.values()) { bytes += t.bytes; slots += t.plan.n; } return { tiles: this.tiles.size, slots, mb: Math.round(bytes / 1e5) / 10, near: this.near.drawn, R: Math.round(PU.uNear.value.x) }; }
}
export { GROUPS, density };
/** The line the layers drawer shows under "People on foot" and "People riding" (decision 3 sets it with GROUP). */
export const LAYER_HINT = GROUP ? `Far off, a mark stands for ${GROUPS[1]} people; farther, for ${GROUPS[2]}.` : '';

/** The panel's words for link `i` of tile `key` now (app.ts shows them). */
export function linkWords(p: People, key: string, i: number, when: string): { title: string; lines: string[]; basis: string; more: string[] } | null {
  const t = p.tileOf(key); if (!t || i >= t.tile.count) return null; const m = p.moment(), f = p.flowOf(t, i, m);
  // the panel describes the modes the map draws: a layer's own, or both under the flow layer, which colours a link by everyone on it
  return describeLink(t.tile.link(i), f, p.movement, m.day, when, p.crowdsOn(key, i), { walk: p.on.walk || p.on.flow, ride: p.on.ride || p.on.flow });
}
