import * as THREE from 'three';
import { U } from './env.ts';
import { groundMaterial } from './ground.ts';
import { buildingMaterial, buildingProbe, buildingSel, clearMaterial, depthMaterial, farDepthMaterial, keptDepth, sinkDepth } from './buildings.ts';
import { Focus, type FocusTile } from './focus.ts';
import { ERA_BASE, TREE_WIDE, setEra, treeShare } from './era.ts';
import { markTall } from './tall.ts';
import { waterMaterial, shore } from './water.ts';
import { MIDDLE, layBuildings, type Chunk, type Laid, type Reduced } from './chunks.ts';
import { holdAll, inRuns, type How, type Parted } from './runs.ts';
import { POOL_TILES, standsIn, withoutStands } from './pools.ts';
import { decodeHeight, settle, type Sections } from './codec.ts';
import { cityStart, square, squaresUnder, type Heights } from './heights.ts';
import type { ReadyShapes } from './shapes.ts';
import { RISER, WallIndex, outlook, sight, walk } from './walls.ts';
import { DECK_GRID, DeckIndex } from './decks.ts';
import { toLat, toLon } from '../../../shared/geo.ts';
import { flag } from './flags.ts';
import { REGION, Region, SQUARE } from './region.ts';
import { cutHeight, decodeCuts, type Cuts } from './cuts.ts';
import { SPAN } from './camera.ts';
import { ballOf, landSpan, tileBall } from './tile-span.ts';
import { NearTrees, arborSel, lampMaterial, treeDepth, treeGeometry, treeMeshes, treeSel, treeShape, treeUniforms, type TreeSource } from './trees.ts';
import type { MaskList } from './select.ts';
import { SPECIES, loadSpecies } from './species.ts';
import type { People } from './people.ts';
import { RoadIndex, type RoadHit } from './lanes.ts';
import { laneLines, type LaneLines } from './car-plan.ts';
import { CITY } from '../../../shared/city.ts';

export interface CityMeta {
  /** how many ground cells are drawn finer (cuts.ts) */ cuts?: number;
  lat0: number; lon0: number; tile: number; cell: number; gx0: number; gn0: number; gw: number; gh: number; built: string; v?: string;
  /** true when the bake wrote trees.json (a city that hands it its trees: tools/bake/tree_hook.py); a city baked before says nothing */
  trees?: boolean;
  /** `p`: people on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md), in a city whose bake wrote them */
  /** true when painted models' points are kept finer than the rest (tools/bake/fine.py); a city baked before says nothing */ fine?: boolean;
  /** the hash of seats.json, when the city has one (tools/bake/seats.py; seats.ts) */
  seats?: string;
  /** the heights also in parts (tools/bake/heights.py): every so many of them in height4.bin, and each 4 km square's in h/ */
  heights?: number;
  tiles: Record<'g' | 'f' | 'b' | 'm' | 'l' | 't', [number, number][]> & { p?: [number, number][]; /** 16 km squares for views of the whole region (region.ts), in a city given them */ r?: [number, number][] };
  /** movement.json beside the tiles: true for that name, or another file's name; a city baked before says nothing */
  movement?: boolean | string; /** the stations' nodes for pulses (engine/people.ts StationNodes), proposed */ stations?: string; hoods: { n: string; x: number; y: number; a: number; r: [number, number][] }[]; styles: string[];
}
type Decoded = { id?: number; head: any; s: Sections; bytes: number; lanes?: LaneLines; laid?: Laid; cells?: Record<string, Chunk[] | null>; /** more is to come for it (More) */ waits?: boolean };
/** What the worker sends of a heavy building tile after it: its triangles in the order of its chunks, then its reduced meshes. */
interface More { solid?: Uint16Array | Uint32Array; chunks?: Chunk[]; reduced?: Reduced }
interface Tile extends FocusTile { kind: string; tx: number; ty: number; state: 0 | 1 | 2 | 3; used: number; /** info: each building's record; hit: boxes that hold a hand-built model's surface: its row in info, then x0, n0, x1, n1, z0, z1 (bake.py hit_boxes) */ names?: string[]; bytes: number; wantT: number; fails: number; trees?: TileTrees[];
  /** a building tile drawn in runs (runs.ts) */ parted?: Parted; /** the job it waits for more from */ awaits?: number;
  /** a ground tile's bridges and viaducts (its structure section), kept for deck() */
  deck?: { p: Int16Array; i: Uint16Array | Uint32Array; at?: DeckIndex };
  /** a ground tile's road ribbons, on the ground and on its bridges, kept for road() */
  road?: RoadIndex;
  /** the lanes on them, for the cars near the camera (cars.ts) */ lanes?: LaneLines; /** the roads they have yet to be read from (nearLanes) */ unread?: Parameters<typeof laneLines>[0] }
/** A tree tile's own sections (tools/bake/tree_hook.py), kept for a click: place and height, taxon, source and basis, crown. */
interface TileTrees { t: Int16Array; k?: Uint16Array; q?: Uint16Array; c?: Uint8Array; /** each tree's trait row and crown width, as drawn (species.ts) */ kind: Uint16Array; mesh: THREE.Mesh; /** drawn faint: mapped from the air, species not recorded (trees.ts UNNAMED) */ faint: boolean; /** each tree's place in the tile, where the tile's are in two */ at?: number[]; /** its planting year and rate (era.ts), and how the year is known, once a slider has been out */ grow?: Uint8Array; known?: Uint8Array }
/** A tree that a click is on, with today's height and crown whatever year is shown. */
export interface TreeHit { x: number; z: number; ground: number; h: number; taxon: number; q: number; crown: number; dist: number; /** when it was planted, and how that is known (tools/years/bake_trees.py) */ planted?: { year: number; kind: number } }

/** The start-up files asked for at once, by the version the server wrote into the page, and the heights decoded in a worker. */
const TOGETHER = flag('start', false, 'start-up files fetched together, land heights decoded in a worker');
interface FarTile { k: string; tx: number; ty: number; cx: number; cz: number; t?: Tile; /** the land's least and greatest height under it */ span?: [number, number] }
const MASK_ONCE = flag('maskOnce', true, 'a far tile\'s uniforms sent again only when its mask differs from the last one\'s, not for every tile');
const FAR_LIST = flag('farList', true, 'the far tiles walked from a list made once, not by taking each one\'s name apart every frame');
/** A building tile heavy with landmarks, and a far tile, are drawn in runs (runs.ts), without what is out of view or under a near tile. */
const CHUNKS = flag('chunks', true, 'heavy building tiles and far tiles drawn in pieces, those out of view or under nearer tiles left out');
/** With `chunks`: how much of a pixel a reduced mesh may be out by where it is drawn; in the shadow map, of a texel. */
const DETAIL = flag('detail', 0.35, 'with chunks: landmarks drawn with reduced meshes from further back, out by no more than this much of a pixel (or try 0.7 or 1); 0 for the full mesh everywhere', 0);
const ONLY_SHOWN = flag('onlyShown', true, 'three.js handed the tile meshes being drawn, not every one loaded');
/** The frame loop begun before the land is in (main.ts), and tiles asked for as soon as meta.json says which there are. Nothing is built, and
 *  the loading drawing does not lift, before the land is in. */
export const EARLY = flag('early', false, 'frame loop and tile requests begun while the land is still loading');

/** Files that have Brotli taken as it, where the browser and the server both can; off, the city's tiles, heights and shore come as gzip, as they did. The server reads this switch
 *  and the two others it writes preloads for (server/src/main.ts, PAGE), so their defaults stand there too; tests/server-files.test.ts keeps them alike. */
const BROTLI = flag('brotli', true, 'tiles, heights and shore compressed with Brotli, not gzip');
/** meta.json asked for by the version the server wrote into the page, and so kept by the browser; off, asked after at every visit. */
const METAV = flag('metav', true, 'meta.json addressed by its version, so a second visit need not ask for it');
/** Every far tile in view before any near one, near ones outward from the middle of the screen, a near tile's middle level of buildings not asked for
 *  where its full level is wanted (the far tile stands in), and a tile's download stopped once nothing has wanted it for a while. */
const COARSE = flag('coarse', false, 'far tiles before near, near ones from the middle of the screen out, downloads no longer wanted stopped');
/** How wide in the scene's pixels a tree 8 m across must be, at its tile's near edge, for its tile to be drawn in the near form, 85 triangles a tree, not the far one, 5; never sooner than
 *  the tier's own distance, at which it is 12 on high and up to 20 on mini. */
const TREE_PX = flag('treePx', 0, 'pixels wide an 8 m tree must be for the 85-triangle form (try 24, 40, or 9999 for never); 0 for the tier’s own distance');
const TREE_SHADE = flag('treeShadow', false, 'trees cast their shadows in the 5-triangle form');
/** The nearest trees, drawn whole (arbor.ts, about 1,900 triangles each), cast the shadow of a cheaper form in place of their own: triangles a tree, 85 or 5. */
const WHOLE_SHADE = flag('wholeShadow', 0, 'triangles a tree in the shadows of the nearest trees, those drawn whole: 85 or 5; 0 for the whole tree');
/** The order of asking under COARSE: far ground, far buildings, then the near tiles by distance (`want`); 1e5 and over is out of view, 9e5 the rest of the city's far tiles. */
const FAR_FIRST = { f: -2e6, l: -1e6 };

/** In a city that has its heights in parts (CityMeta.heights): every fourth first, on which the far tiles stand exactly; with each near tile its 4 km square's,
 *  before it is built; and height.bin once the first view is whole. */
const COARSE_LAND = flag('coarseLand', false, 'a sixteenth of the land heights first, those under near tiles with the tiles, the rest after the first view');

/** How the files named in the page's head as preloads are fetched: Safari's engine uses such a preload only if both are asked for alike, in this mode and
 *  without `crossorigin` there, and otherwise downloads the file twice. For the page's own files the mode makes no other difference. */
const AS_PRELOADED: RequestInit = { mode: 'no-cors', credentials: 'include' };

/** for the shadow map under ?perf=wholeShadow: no tree drawn whole, whatever the eye sees */
const NOT_WHOLE = { value: new THREE.Vector2(0, 1) };
/** normalized int16 -> metres */
const SC = 32767 / 16;
/** a ball in metres, in the units of a mesh drawn at that scale */
const scaled = (b: THREE.Sphere) => { b.center.divideScalar(SC); b.radius /= SC; return b; };
/** Free the CPU copy once the GPU has it; a lost context reloads the page. */
function once<T extends THREE.BufferAttribute>(a: T): T { a.onUpload(function (this: any) { this.array = null; } as any); return a; }
function geom(p: Int16Array, a: Uint8Array, i: Uint16Array | Uint32Array): THREE.BufferGeometry {
  // normalized formats only: SSCALED/USCALED have no native D3D/Metal equivalent and get converted on the CPU
  const g = new THREE.BufferGeometry();
  g.setAttribute('pos4', once(new THREE.BufferAttribute(p, 4, true)));
  g.setAttribute('attr', once(new THREE.BufferAttribute(a, 4, true))); g.setIndex(once(new THREE.BufferAttribute(i, 1)));
  g.boundingSphere = scaled(ballOf(new THREE.Sphere(), p, 5));
  return g;
}

/** the material of a service road's ribbon (lanes.ts ROAD_MATS) */ const SERVICE = 29;
/** Streams and level-of-details the baked city. */
export class City {
  group = new THREE.Group();
  heightData!: Float32Array; meta!: CityMeta; version = '';
  private have: Record<string, Set<string>> = {};
  private tiles = new Map<string, Tile>();
  private queue: Tile[] = []; private inflight = 0; private ready: (() => void)[] = [];
  private mats = { base: groundMaterial('base'), overlay: groundMaterial('overlay'), structure: groundMaterial('structure'), far: groundMaterial('far'), farov: groundMaterial('faroverlay'), bld: buildingMaterial(false), bldFar: buildingMaterial(true), clear: clearMaterial(), water: waterMaterial('inland'), waterFar: waterMaterial('far'), sea: waterMaterial('sea') };
  /** a building looked at by itself (focus.ts): what casts shadows then, and a bridge kept where the rest go */
  focus = new Focus(); /** a near building's shadow then */ readonly sinkD = sinkDepth(false); private sinkFar = sinkDepth(true); private kept: THREE.ShaderMaterial | null = null;
  private treeGeo = [treeGeometry(1), treeGeometry(0)];
  quality = 1; showTrees = true; frame = 0; /** counts tiles built, so dependants know the city changed */ built = 0; sea!: THREE.Mesh; loadedOnce = false; pending = 0;
  casters: THREE.Object3D[] = []; /** street lamps, for the water to reflect */ lights: THREE.Object3D[] = [];
  /** the nearest trees, drawn whole (arbor.ts), if `arbor`; `treeVer` counts their changes, for the shadow; `extraTrees`, trees
   *  of someone else's (a test's) to draw whole too */
  /** ?perf=treePx and treeShadow, kept here so that a measurement can turn them on one page */ treePx: number = TREE_PX; treeShade: boolean = TREE_SHADE; /** whether the whole-region level (?perf=region) may be drawn: the quality controller holds it back until frames are late */ merged = true; wholeShade: number = WHOLE_SHADE;
  near = new NearTrees(); arbor = true; treeVer = 0; extraTrees: TreeSource[] = []; private nearSrc: TreeSource[] = [];
  /** bytes of decoded tiles kept on the GPU */
  budget = 260e6;
  /** people on foot and on wheels (people.ts), set by main.ts in a city with p tiles: only then are p tiles fetched */
  people: People | null = null;

  private seen!: () => void; /** settles when the first view is whole (loadedOnce) */ readonly whole = new Promise<void>((ok) => { this.seen = ok; });
  private workers: Worker[] = []; private flying = new Map<Tile, number>(); /** downloads stopped (COARSE) */ stopped = 0; private jobs = new Map<number, { ok: (d: any) => void; no: (e: unknown) => void }>(); private jid = 0;
  private decode(url: string, priority: RequestPriority = 'auto', lay?: { kind: string; detail: boolean }): Promise<Decoded> { return this.ask({ url: new URL(url, location.href).href, priority, lay }); }
  /** shapes.json fetched, parsed and its lines made ready in a worker, for Fleet.load */
  shapes(): Promise<ReadyShapes> { return this.ask({ url: new URL('city/shapes.json?v=' + this.version, location.href).href, priority: 'auto', shapes: true }); }
  /** the workers, begun when first wanted, or ahead of that so that nothing waits on their script */
  private crew() { if (!this.workers.length) for (let i = 0; i < Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 1)); i++) { const w = new Worker(new URL('./tile.worker.ts', import.meta.url), { type: 'module' }); w.onmessage = (e) => { if (e.data.more) { this.more(e.data.id, e.data.more, e.data.last); return; } const j = this.jobs.get(e.data.id); this.jobs.delete(e.data.id); if (e.data.waits) this.awaited.set(e.data.id, { tile: null, kept: [] }); if (e.data.error) j?.no(e.data.error); else j?.ok(e.data); }; this.workers.push(w); } }
  private ask<R>(job: { url: string; priority: RequestPriority; shapes?: boolean; lay?: { kind: string; detail: boolean } } | { url: string; priority: RequestPriority; grid: [number, number] } | { buf: ArrayBuffer; grid: [number, number]; every?: number }): Promise<R> {
    this.crew();
    return new Promise((ok, no) => { const id = ++this.jid; this.jobs.set(id, { ok, no }); this.workers[id % this.workers.length].postMessage({ id, ...job }, 'buf' in job ? [job.buf] : []); });
  }
  /** For building the shaders early: the tiles' materials, the sea's, and what casts the tiles' shadows. */
  materials() { const { sea, ...tiles } = this.mats; return { tiles: Object.values(tiles) as THREE.Material[], sea, casters: [depthMaterial, farDepthMaterial] }; }
  /** true once the heights, the shore and the trees' kinds are in: tiles are built only then */
  private landed = false;
  /** `at`: where the camera looks, whose heights are among the first */
  async init(onProgress: (s: string) => void, at = { x: 0, z: 0 }) {
    if (EARLY) this.makeSea(); if (TOGETHER || COARSE_LAND) await this.together(onProgress, at); else await this.inTurn(onProgress); this.cuts = await this.cutting; if (!EARLY) this.makeSea(); this.landed = true; if (!this.parts) this.allIn();
  }
  /** what follows ?v= in a file's address */
  private stamp = (v = this.version) => v + (BROTLI ? '' : '&e=gzip');
  private written = cityStart(typeof document === 'undefined' ? null : document.querySelector<HTMLMetaElement>('meta[name=city-start]')?.content);
  private async fetchMeta() { const s = this.written, m: CityMeta = await (await (METAV && s ? fetch('city/meta.json?v=' + s.v, AS_PRELOADED) : fetch('city/meta.json', { ...AS_PRELOADED, cache: 'no-cache' }))).json(); this.version = m.v ?? m.built; for (const [k, v] of Object.entries(m.tiles)) this.have[k] = new Set(v.map(([x, y]) => `${x}_${y}`)); U.uFine.value = m.fine ? 1 : 0; this.meta = m; if (m.cuts) { this.cutting = this.fetchCuts(); this.cutting.catch(() => { /* init says so, when it comes to wait for them */ }); } return m; }
  /** the cells drawn finer, on their way from when meta.json says the city has them */
  private cutting: Promise<Cuts | null> = Promise.resolve(null);
  private async fetchCuts() { const r = await fetch('city/cuts.bin?v=' + this.stamp()); if (!r.ok) throw new Error('cuts.bin ' + r.status); return decodeCuts(await r.arrayBuffer()); }
  private async together(onProgress: (s: string) => void, at: { x: number; z: number }) {
    this.crew();
    const files = (v: string, gw: number, gh: number, trees: boolean, every: number) => { const f = { land: this.heights(v, gw, gh, every), /* fetched here, so that it waits on no worker's script */ shore: fetch('city/shore.bin?v=' + this.stamp(v), AS_PRELOADED).then((r) => r.arrayBuffer()).catch(() => null), species: loadSpecies(v, trees) }; f.land.catch(() => {}); return f; };
    const s = TOGETHER ? this.written : null, part = (n?: number) => (COARSE_LAND ? n ?? 0 : 0), first = s && files(s.v, s.gw, s.gh, s.trees, part(s.heights)), m = await this.fetchMeta(), every = part(m.heights); if (every) this.parts = new Map(); /* before any tile is asked for (EARLY), so that each near one waits for its square */ onProgress('terrain');
    // the page may be a moment older than the city: what meta.json says is what counts
    const f = first && s.v === this.version && s.gw === m.gw && s.gh === m.gh && s.trees === (m.trees === true) && part(s.heights) === every ? first : files(this.version, m.gw, m.gh, m.trees === true, every), near = this.standing([`${Math.floor(at.x / 4000)}_${Math.floor(-at.z / 4000)}`]).catch(() => {}), [land, shoreBin] = await Promise.all([f.land, f.shore]);
    this.setLand(land.metres, land.tex); this.grounded(); await near; if (every) void this.rest(); if (shoreBin) this.setShore(shoreBin); await f.species;
  }
  private heights(v: string, gw: number, gh: number, every: number, priority: RequestPriority = 'auto') { const name = every ? 'height4.bin' : 'height.bin'; return fetch(`city/${name}?v=${this.stamp(v)}`, { ...AS_PRELOADED, priority }).then((r) => { if (!r.ok) throw new Error(name + ' ' + r.status); return r.arrayBuffer(); }).then((buf) => this.ask<Heights>({ buf, grid: [gw, gh], every })); }
  /** settles when the first heights are in, on which the squares' own are laid */ private grounded!: () => void; private land0 = new Promise<void>((ok) => { this.grounded = ok; });
  /** under COARSE_LAND, the squares whose own heights are in or on their way; null when all of the land's are in */
  private parts: Map<string, Promise<void>> | null = null; /** set by main.ts: puts a square's heights into the texture */ gl: THREE.WebGLRenderer | null = null;
  /** settles when every height is as it was baked: at once, unless they come in parts */ private allIn!: () => void; readonly exact = new Promise<void>((ok) => { this.allIn = ok; });
  private async fetchSquare(k: string) { const [x, y] = k.split('_').map(Number), at = square(this.meta, x, y); return at && { k, at, ...(await this.ask<Heights>({ url: new URL(`city/h/${k}.bin?v=${this.stamp()}`, location.href).href, priority: 'high', grid: [at[2], at[3]] })) }; }
  private lay(q: Awaited<ReturnType<City['fetchSquare']>>) {
    if (!q || !this.parts) return; const [c, r, w, h] = q.at, W = this.meta.gw, t = U.uHeight.value as THREE.DataTexture, T = t.image.data as Uint16Array, top = this.meta.gh - r - h;
    for (let j = 0; j < h; j++) { this.heightData.set(q.metres.subarray(j * w, (j + 1) * w), (r + j) * W + c); T.set(q.tex.subarray(j * w, (j + 1) * w), (top + j) * W + c); }
    this.respan(q.k); if (!this.gl) { t.needsUpdate = true; return; }
    const s = new THREE.DataTexture(q.tex, w, h, THREE.RedFormat, THREE.HalfFloatType); s.unpackAlignment = 2; s.needsUpdate = true; this.gl.copyTextureToTexture(s, t, null, new THREE.Vector2(c, top)); s.dispose();
  }
  /** Settles once the heights of these squares are in. */
  private standing(keys: string[]): Promise<unknown> { const P = this.parts; return P ? Promise.all(keys.map((k) => { let p = P.get(k); if (!p) { p = Promise.all([this.fetchSquare(k), this.land0]).then(([q]) => this.lay(q)); P.set(k, p); p.catch(() => P.delete(k)); } return p; })) : Promise.resolve(); }
  /** height.bin itself, once the first view is whole (or half a minute has gone), and again later if it does not come. */
  private async rest() {
    await Promise.race([this.whole, new Promise<void>((ok) => setTimeout(ok, 30000))]); const m = this.meta;
    for (let wait = 4000; ; wait = Math.min(wait * 2, 60000)) try {
      const h = await this.heights(this.version, m.gw, m.gh, 0, 'low'), t = U.uHeight.value as THREE.DataTexture; this.heightData = h.metres; this.respan(); t.image.data = h.tex; t.needsUpdate = true; this.parts = null; this.allIn(); return;
    } catch { await new Promise((ok) => setTimeout(ok, wait)); }
  }
  private async inTurn(onProgress: (s: string) => void) {
    const m = await this.fetchMeta(); onProgress('terrain'); const species = loadSpecies(this.version, m.trees === true);
    const h = decodeHeight(await (await fetch('city/height.bin?v=' + this.stamp())).arrayBuffer(), m.gw, m.gh), metres = new Float32Array(h.length), tex = new Uint16Array(m.gw * m.gh);
    for (let r = 0; r < m.gh; r++) for (let c = 0; c < m.gw; c++) { const v = h[r * m.gw + c] / 16; metres[r * m.gw + c] = v; tex[(m.gh - 1 - r) * m.gw + c] = THREE.DataUtils.toHalfFloat(v); }
    this.setLand(metres, tex); const b = await fetch('city/shore.bin?v=' + this.stamp()).then((r) => r.arrayBuffer()).catch(() => null); if (b) this.setShore(b); await species;
  }
  private setLand(metres: Float32Array, tex: Uint16Array<ArrayBuffer>) {
    const m = this.meta, t = new THREE.DataTexture(tex, m.gw, m.gh, THREE.RedFormat, THREE.HalfFloatType); this.heightData = metres; this.respan(); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
    U.uHeight.value = t; const z0 = -(m.gn0 + (m.gh - 1) * m.cell); U.uHeightBox.value.set(m.gx0 - m.cell / 2, z0 - m.cell / 2, m.gw * m.cell, m.gh * m.cell);
  }
  private setShore(b: ArrayBuffer) {
    try {
      const dv = new Float32Array(b, 0, 6), [x, z, w, hh, nw, nh] = dv; this.shoreData = new Uint8Array(b, 24); this.shoreBox = [x, z, w, hh, nw, nh];
      const st = new THREE.DataTexture(new Uint8Array(b, 24), nw, nh, THREE.RedFormat); st.minFilter = st.magFilter = THREE.LinearFilter; st.wrapS = st.wrapT = THREE.ClampToEdgeWrapping; st.needsUpdate = true;
      shore.uShore.value = st; shore.uShoreBox.value.set(x, z, w, hh);
    } catch { /* sea still renders, without depth tint */ }
  }
  private makeSea() {
    const sea = Math.max(260000, SPAN.size * 2.4), sg = new THREE.PlaneGeometry(sea, sea, 1, 1); sg.rotateX(-Math.PI / 2); sg.translate(SPAN.x, 0, SPAN.z); { const a = sg.getAttribute('position'), q = new Float32Array(a.count * 4); for (let i = 0; i < a.count; i++) q.set([a.getX(i), a.getY(i), a.getZ(i), 0], i * 4); sg.setAttribute('pos4', new THREE.BufferAttribute(q, 4)); }
    this.sea = new THREE.Mesh(sg, this.mats.sea); this.sea.frustumCulled = false; this.sea.renderOrder = 4; /* after the land, so hidden water costs nothing; before what lies under the harbour (live/depth.ts) */ this.group.add(this.sea); this.group.add(this.near.group);
  }
  /** the cells drawn finer, along railways' cuttings, where the city has them */
  private cuts: Cuts | null = null;
  height(x: number, z: number): number {
    // the ground as the tiles draw it: each cell two flat triangles, cut from its south-east corner to its north-west one
    const m = this.meta, fx = Math.min(Math.max((x - m.gx0) / m.cell, 0), m.gw - 1.001), fn = Math.min(Math.max((-z - m.gn0) / m.cell, 0), m.gh - 1.001), i = fx | 0, j = fn | 0, a = fx - i, b = fn - j, H = this.heightData, o = j * m.gw + i;
    const f = this.cuts && cutHeight(this.cuts, o, a, b); if (f != null) return f;
    const h00 = H[o], h10 = H[o + 1], h01 = H[o + m.gw], h11 = H[o + m.gw + 1];
    return a + b > 1 ? h11 + (a - 1) * (h11 - h01) + (b - 1) * (h11 - h10) : h00 + a * (h10 - h00) + b * (h01 - h00);
  }
  /** the least and greatest height of the land under each kilometre, found when first asked for */
  private spans = new Map<number, [number, number]>();
  span(tx: number, ty: number): [number, number] { if (!this.heightData) return [0, 0]; const k = tx * 4096 + ty; let s = this.spans.get(k); if (!s) this.spans.set(k, (s = landSpan(this.heightData, this.meta, tx * 1000 + 500, -(ty * 1000 + 500), 1000))); return s; }
  /** the same under a far tile, four kilometres wide, by every fourth height: its ball has a hundred metres and more to spare */
  private span4(F: FarTile): [number, number] { return this.heightData ? (F.span = landSpan(this.heightData, this.meta, F.cx, F.cz, 4000, 4)) : [0, 0]; }
  /** new heights are in, for the 4 km square `k` or for all */
  private respan(k?: string) {
    if (k) { const [x, y] = k.split('_').map(Number); for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) this.spans.delete((x * 4 + i) * 4096 + y * 4 + j); } else this.spans.clear();
    for (const { list } of this.fars.values()) for (const F of list) if (!k || F.k === k) F.span = undefined;
  }
  waterInView = true; private shoreData: Uint8Array | null = null; private shoreBox = [0, 0, 1, 1, 1, 1]; private ray = new THREE.Raycaster();
  /** Is the finest ground drawn at (x, z), or no ground there to draw? */
  fine(x: number, z: number) { const k = `${Math.floor(x / 1000)}_${Math.floor(-z / 1000)}`, t = this.tiles.get('g' + k); return !this.have.g?.has(k) || (t?.state === 2 && this.frame - t.used < 3); }
  /** the land of the ground tiles about the pools, kept for landMask() */
  private land = new Map<string, { p: Int16Array; i: Uint16Array | Uint32Array; cx: number; cz: number }>();
  /** Where the ground tiles draw land, on an n by n grid of points `step` apart from (x0, z0): 1 on it, 0 in the sea. */
  landMask(x0: number, z0: number, step: number, n: number): Uint8Array {
    const out = new Uint8Array(n * n);
    for (const { p, i: I, cx, cz } of this.land.values()) {
      if (cx + 520 < x0 || cx - 520 > x0 + n * step || cz + 520 < z0 || cz - 520 > z0 + n * step) continue;
      for (let t = 0; t < I.length; t += 3) {
        const q = [0, 1, 2].map((k) => [(p[I[t + k] * 4] / 16 + cx - x0) / step - 0.5, (p[I[t + k] * 4 + 2] / 16 + cz - z0) / step - 0.5]), [a, b, c] = q, det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(det) < 1e-6) continue;
        const i0 = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]))), i1 = Math.min(n - 1, Math.floor(Math.max(a[0], b[0], c[0]))), j0 = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]))), j1 = Math.min(n - 1, Math.floor(Math.max(a[1], b[1], c[1])));
        for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const u = ((i - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (j - a[1])) / det, v = ((b[0] - a[0]) * (j - a[1]) - (i - a[0]) * (b[1] - a[1])) / det; if (u >= 0 && v >= 0 && u + v <= 1) out[j * n + i] = 1; }
      }
    }
    return out;
  }
  /** Which way the sea lies from (x, z), as a unit vector, from the shore raster within 90 m: [0, 0] with sea all round, null with
   *  none near. */
  seaward(x: number, z: number): [number, number] | null {
    const d = this.shoreData; if (!d) return null; const [x0, z0, w, h, nw, nh] = this.shoreBox; let sx = 0, sz = 0, n = 0;
    for (let r = 25; r <= 90; r += 13) for (let k = 0; k < 24; k++) { const c = Math.cos((k * Math.PI) / 12), s = Math.sin((k * Math.PI) / 12), u = Math.floor(((x + c * r - x0) / w) * nw), q = Math.floor(((z + s * r - z0) / h) * nh); if (u >= 0 && q >= 0 && u < nw && q < nh && d[q * nw + u] > 0) { sx += c; sz += s; n++; } }
    const l = Math.hypot(sx, sz); return !n ? null : l < 0.2 * n ? [0, 0] : [sx / l, sz / l];
  }
  /** The cells of the height grid, south row first, that are sea on the shore raster: 1; on the map's edge with the sea beyond it (CITY.seaBeyond): 2; else 0. Null without a raster. */
  seaCells(): Uint8Array | null {
    const d = this.shoreData; if (!d) return null; const m = this.meta, [x0, z0, w, h, nw, nh] = this.shoreBox, o = new Uint8Array(m.gw * m.gh);
    for (let j = 0; j < m.gh; j++) { const q = Math.floor(((-(m.gn0 + j * m.cell) - z0) / h) * nh); if (q < 0 || q >= nh) continue; for (let i = 0; i < m.gw; i++) { const u = Math.floor(((m.gx0 + i * m.cell - x0) / w) * nw); if (u >= 0 && u < nw && d[q * nw + u] > 2) o[j * m.gw + i] = 1; } }
    for (const b of CITY.seaBeyond ?? []) {
      const across = b.edge === 'north' || b.edge === 'south', n = across ? m.gw : m.gh, at = b.edge === 'north' ? m.gh - 1 : b.edge === 'east' ? m.gw - 1 : 0;
      for (let k = 0; k < n; k++) { const v = across ? toLon(m.gx0 + k * m.cell) : toLat(-(m.gn0 + k * m.cell)), c = across ? at * m.gw + k : k * m.gw + at; if (v >= b.from && v <= b.to && !o[c]) o[c] = 2; }
    }
    return o;
  }
  /** Is open sea on screen? Tested at a few points against the shore raster. */
  private seaInView(cam: THREE.PerspectiveCamera) {
    const d = this.shoreData; if (!d) return true; const [x0, z0, w, h, nw, nh] = this.shoreBox, v = new THREE.Vector2(), p = new THREE.Vector3();
    for (let j = 0; j < 4; j++) for (let i = 0; i < 6; i++) { this.ray.setFromCamera(v.set((i + 0.5) / 3 - 1, (j + 0.5) / 2 - 1), cam); const r = this.ray.ray; if (r.direction.y > -0.02) continue; p.copy(r.origin).addScaledVector(r.direction, -r.origin.y / r.direction.y); const u = Math.floor(((p.x - x0) / w) * nw), q = Math.floor(((p.z - z0) / h) * nh); if (u < 0 || q < 0 || u >= nw || q >= nh || d[q * nw + u] > 0) return true; }
    return false;
  }
  /** Scene objects for a loaded tile, hidden until chosen. */
  private build(t: Tile, d: Decoded) {
    const { head, s } = d; t.bytes = d.bytes; settle(head, s, t.cx, t.cz, this.heightData, this.meta);
    const add = (o: THREE.Mesh, order: number, cast = false) => {
      o.position.set(t.cx, 0, t.cz); o.scale.setScalar(SC); o.renderOrder = order; o.matrixAutoUpdate = false; o.updateMatrix(); o.visible = false; if (cast) { o.userData.cast = true; o.userData.depth = depthMaterial; }
      this.group.add(o); t.objs.push(o); o.updateMatrixWorld(true);
    };
    const masked = (o: THREE.Mesh, which: 'gmask' | 'bmask', chunks?: Chunk[] | null) => {
      const tell = (mat: any) => { if (!mat.uniforms?.uMaskLo) return; const u = mat.uniforms.uMaskLo, v = (t as any)[which] ?? 0; /* the card has this value already: from the draw before, or with the rest when three.js took up the material */ if (MASK_ONCE && u.value === v) return; u.value = v; mat.uniformsNeedUpdate = true; };
      if (!chunks) { o.onBeforeRender = (_r, _s, _c, _g, mat) => tell(mat); return; }
      const how: How = { mask: 0, loose: false, far: true, out: 0, shade: 0 }; inRuns(o, { chunks, full: o.geometry.index!, less: null, runs: null, first: 0 }, t.cx, t.cz, () => { how.mask = (t as any)[which] ?? 0; how.loose = this.loose; return how; }, tell);
    };
    if (t.kind === 'g') {
      if (s.bp && POOL_TILES.has(`${t.tx}_${t.ty}`)) this.land.set(t.key, { p: s.bp.slice(), i: s.bi.slice(), cx: t.cx, cz: t.cz });
      if (s.bp) add(new THREE.Mesh(geom(s.bp, s.ba, s.bi), this.mats.base), 0);
      if (s.wp) { add(new THREE.Mesh(geom(s.wp, s.wa, s.wi), this.mats.water), 4); (t as any).wet = Math.abs(this.height(t.cx, t.cz) - 2) < 6; }
      if (s.op) add(new THREE.Mesh(geom(s.op, s.oa, s.oi), this.mats.overlay), 1);
      if (s.sp) { add(new THREE.Mesh(geom(s.sp, s.sa, s.si), this.mats.structure), 6, true); t.deck = { p: s.sp, i: s.si }; }
      const rm: [Int16Array, Uint8Array, Uint16Array | Uint32Array][] = []; if (s.op) rm.push([s.op, s.oa, s.oi]); if (s.sp) rm.push([s.sp, s.sa, s.si]); t.road = new RoadIndex(t.cx, t.cz, rm); t.lanes = d.lanes; if (!d.lanes && rm.length) t.unread = rm;
    } else if (t.kind === 'r') { for (const o of this.region!.build(s, t.cx, t.cz)) { this.group.add(o); t.objs.push(o); }
    } else if (t.kind === 'f') {
      if (s.bp) { const o = new THREE.Mesh(geom(s.bp, s.ba, s.bi), this.mats.far); masked(o, 'gmask', d.cells?.bi); add(o, 0); }
      if (s.wp) { const o = new THREE.Mesh(geom(s.wp, s.wa, s.wi), this.mats.waterFar); masked(o, 'gmask', d.cells?.wi); add(o, 4); }
      if (s.op) { const o = new THREE.Mesh(geom(s.op, s.oa, s.oi), this.mats.farov); masked(o, 'gmask', d.cells?.oi); add(o, 1); }
    } else if (t.kind === 'b' || t.kind === 'm') {
      // the worker has done this already, but for a tile one of whose stands is built here instead (pools.ts)
      const L = d.laid ?? layBuildings(s as Parameters<typeof layBuildings>[0], withoutStands(s.p, s.i, t.cx, t.cz), t.kind === 'b', CHUNKS), whole = geom(s.p, s.a, L.solid); t.lots = L.lots;
      const o = new THREE.Mesh(whole, this.mats.bld); add(o, 7, true); o.userData.sink = this.sinkD;
      if (L.chunks) this.part(t, L.chunks); const w = d.id === undefined ? undefined : this.awaited.get(d.id); if (w) { t.awaits = d.id; w.tile = t; for (const [m, last] of w.kept) this.more(d.id!, m, last); }
      // clear glass goes over all the solid things that may stand behind it: buildings 7, trees and people 8, cars 11 and 12. It casts no shadow
      if (L.clear) { const g = new THREE.BufferGeometry(); for (const k of ['pos4', 'attr']) g.setAttribute(k, whole.getAttribute(k)); g.setIndex(once(new THREE.BufferAttribute(L.clear, 1))); g.boundingSphere = whole.boundingSphere!.clone(); const c = new THREE.Mesh(g, this.mats.clear); add(c, 13); c.userData.clear = true; }
      if (t.kind === 'b') { t.info = s.info.slice(); t.hit = s.hit?.slice(); t.names = head.names; }
    } else if (t.kind === 'l') { markTall(s.p, s.a); const o = new THREE.Mesh(geom(s.p, s.a, s.i), this.mats.bldFar); masked(o, 'bmask', d.cells?.i); add(o, 7, true); o.userData.depth = farDepthMaterial; o.userData.sink = this.sinkFar; }
    else if (t.kind === 'p') { if (this.people) t.bytes = this.people.add(t.key, t.tx, t.ty, s, (bytes) => { t.bytes = bytes; }); }
    else if (t.kind === 't') {
      if (s.t) { t.trees = []; for (const { faint, s: w, at } of SPECIES.parted({ t: s.t, k: s.k, q: s.q, c: s.c })) {
        const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', this.treeGeo[0].getAttribute('position')); g.setAttribute('part', this.treeGeo[0].getAttribute('part')); g.setIndex(this.treeGeo[0].getIndex()); g.setAttribute('inst', once(new THREE.InstancedBufferAttribute(w.t, 4, true))); g.instanceCount = w.t.length / 4; g.boundingSphere = ballOf(new THREE.Sphere(), w.t, 15, true);
        const kind = SPECIES.instances(w.t, w.k, w.q, w.c); g.setAttribute('kind', once(new THREE.InstancedBufferAttribute(kind, 2, true)));   // trait row and crown width (species.ts)
        const { mesh: o, under } = treeMeshes(g, faint); for (const m of under ? [o, under] : [o]) { m.position.set(t.cx, 0, t.cz); m.visible = false; m.matrixAutoUpdate = false; m.updateMatrix(); this.group.add(m); t.objs.push(m); m.updateMatrixWorld(true); } o.userData.cast = true; o.userData.depth = treeDepth; o.userData.n = w.t.length / 4; o.userData.coarse = this.treeGeo[1];
        t.trees.push({ ...w, kind, mesh: o, faint, at });
      } }
      if (s.l) {
        const g = new THREE.BufferGeometry(); g.setAttribute('position', once(new THREE.BufferAttribute(s.l, 4, true))); g.boundingSphere = scaled(ballOf(new THREE.Sphere(), s.l, 15));
        const o = new THREE.Points(g, lampMaterial); o.position.set(t.cx, 0, t.cz); o.scale.setScalar(SC); o.renderOrder = 30; o.visible = false; o.matrixAutoUpdate = false; o.updateMatrix(); o.userData.lamp = true; this.group.add(o); t.objs.push(o); o.updateMatrixWorld(true);
      }
    }
  }
  /** tiles that more is to come for, by the job that brought each; what comes before the tile is built is kept */ private awaited = new Map<number, { tile: Tile | null; kept: [More, boolean][] }>();
  private more(id: number, m: More, last: boolean) {
    const w = this.awaited.get(id); if (!w) return; const t = w.tile; if (!t) { w.kept.push([m, last]); return; } const g = (t.objs[0] as THREE.Mesh).geometry;
    if (m.solid) { /* as many triangles in another order, into the buffer the card has */ const ix = g.index!; ix.array = m.solid; ix.needsUpdate = true; this.part(t, m.chunks!); }
    if (m.reduced && t.parted) { const P = t.parted; P.less = once(new THREE.BufferAttribute(m.reduced.index, 1)); P.runs = m.reduced.runs; t.bytes += m.reduced.index.byteLength; this.built++; }
    if (last) { this.awaited.delete(id); t.awaits = undefined; }
  }
  /** Has a building tile drawn in runs from now on. */
  private part(t: Tile, chunks: Chunk[]) {
    const o = t.objs[0] as THREE.Mesh, how: How = { mask: 0, loose: false, out: 0, shade: 0 }; t.parted = { chunks, full: o.geometry.index!, less: null, runs: null, first: t.kind === 'm' ? MIDDLE : 0 };
    inRuns(o, t.parted, t.cx, t.cz, () => { how.loose = this.loose; how.out = DETAIL * U.uPx.value * (U.uRefl.value > 0.5 ? 2 : 1) /* the mirror is half the picture's size */; how.shade = DETAIL * U.uShadowWorld.value; return how; });
  }
  /** buildings are sinking (focus.ts) or not yet risen (era.ts), and so drawn below their places: no chunk may be judged out of view by where that is */ private get loose() { return this.focus.on || !!this.mats.bld.defines?.ERA; }
  private get(kind: string, tx: number, ty: number): Tile | null {
    const k = `${tx}_${ty}`; if (!this.have[kind]?.has(k)) return null;
    const key = kind + k; let t = this.tiles.get(key);
    if (!t) { const S = kind === 'r' ? SQUARE : kind === 'f' || kind === 'l' ? 4000 : 1000; t = { key, kind, tx, ty, cx: tx * S + S / 2, cz: -(ty * S + S / 2), state: 0, objs: [], used: 0, bytes: 0, wantT: 0, fails: 0 }; this.tiles.set(key, t); }
    return t;
  }
  private want(t: Tile | null, pri: number) { if (!t) return; t.used = this.frame; t.wantT = pri; if (t.state === 0) { t.state = 1; this.queue.push(t); } }
  private pump() {
    if (COARSE) for (const [t, id] of this.flying) if (t.wantT < 9e5 && this.frame - t.used > 30) { this.flying.delete(t); this.workers[id % this.workers.length].postMessage({ id, stop: true }); }
    if (this.queue.length > 1) this.queue.sort((a, b) => a.wantT - b.wantT);
    while (this.inflight < 10 && this.queue.length) {
      const t = this.queue.shift()!;
      if (this.frame - t.used > 90) { t.state = 0; continue; }
      this.inflight++; let stopped = false;
      const got = this.decode(`city/${t.kind}/${t.tx}_${t.ty}.bin?v=${this.stamp()}`, COARSE && t.wantT >= 1e5 ? 'low' : 'auto', CHUNKS && (t.kind === 'f' || t.kind === 'l' || ((t.kind === 'b' || t.kind === 'm') && !standsIn(t.cx, t.cz))) ? { kind: t.kind, detail: DETAIL > 0 } : undefined); this.flying.set(t, this.jid);
      // a near tile's ground, and what stands on it, wait for their square's own heights (COARSE_LAND)
      const near = this.parts && (t.kind === 'g' || t.kind === 't'), under = near ? this.standing([`${t.tx >> 2}_${t.ty >> 2}`]) : null; under?.catch(() => {});
      got.catch(() => {}).finally(() => { this.inflight--; this.flying.delete(t); });
      (near ? got.then(async (d) => { await under; await this.standing(squaresUnder(this.meta, d.head, d.s, t.cx, t.cz)); return d; }) : got)
        .then((d) => this.ready.push(() => { this.build(t, d); t.state = 2; this.built++; }))
        .catch((e) => { stopped = e === 'stopped'; if (stopped) { this.stopped++; t.state = 0; return; } t.fails++; setTimeout(() => { t.state = 0; }, Math.min(30000, 1000 * 2 ** t.fails)); });
    }
  }
  private at = new THREE.Vector3();
  /** How far from the middle of the screen a place is drawn: 0 there, 1 at the edge, 2 at most (and behind the eye). */
  private offCentre(cam: THREE.PerspectiveCamera, x: number, z: number) { const v = this.at.set(x, 0, z).applyMatrix4(cam.matrixWorldInverse); if (v.z > -1) return 2; v.applyMatrix4(cam.projectionMatrix); return Math.min(2, Math.hypot(v.x, v.y)); }
  private show(t: Tile | null, on: boolean) { if (t && t.state === 2) for (const o of t.objs) o.visible = on; }

  /** Choose levels for this frame. `dist` is camera distance to each tile in metres. */
  update(cam: THREE.PerspectiveCamera, frustum: THREE.Frustum, focus: THREE.Vector3, budgetMs = 5) {
    // before the land is in: the sea alone, and once meta.json is read the first view's tiles asked for and held; `pending` keeps the quality controller waiting
    if (!this.meta) { this.pending = 99; return; }
    this.frame++;
    const end = performance.now() + budgetMs; while (this.landed && this.ready.length && performance.now() < end) this.ready.shift()!();
    const pxScale = Math.tan((cam.fov * Math.PI) / 360) * 2, q = this.quality, sph = new THREE.Sphere();
    const NEAR_G = (3300 * q) / pxScale, FULL = (2100 * q) / pxScale, MID = (6400 * q) / pxScale, TREE = (2700 * q) / pxScale, TREE1 = Math.min((1000 * q) / pxScale, this.treePx > 0 ? (8 * U.uRes.value.y) / (pxScale * this.treePx) : Infinity), PEOPLE = (2200 * q) / pxScale; let water = false;
    for (const t of this.tiles.values()) if (t.state === 2) for (const o of t.objs) o.visible = false;
    const gmask = new Map<string, number>(), bmask = new Map<string, number>(); this.casters.length = 0; this.lights.length = 0;
    const cp = cam.position; let miss = 0; this.nearSrc.length = 0; this.near.reach = (260 * q) / pxScale; this.near.cap = Math.round(600 * Math.min(1, q));
    const X0 = this.meta.gx0 / 1000, X1 = X0 + (this.meta.gw - 1) / 32, Y0 = this.meta.gn0 / 1000, Y1 = Y0 + (this.meta.gh - 1) / 32;
    // near tiles in a window around the focus
    const reach = Math.ceil(Math.min(MID, cp.distanceTo(focus) * 2.2) / 1000) + 1, fx = Math.floor(focus.x / 1000), fy = Math.floor(-focus.z / 1000), rr = Math.min(reach, 20);
    for (let ty = Math.max(Y0, fy - rr); ty <= Math.min(Y1 - 1, fy + rr); ty++) for (let tx = Math.max(X0, fx - rr); tx <= Math.min(X1 - 1, fx + rr); tx++) {
      const cx = tx * 1000 + 500, cz = -(ty * 1000 + 500), d = Math.max(1, Math.hypot(cp.x - cx, cp.y, cp.z - cz) - 500);
      if (d > MID) continue;
      tileBall(sph, cx, cz, this.span(tx, ty), 800); const vis = frustum.intersectsSphere(sph); sph.radius += 700; const nearVis = vis || frustum.intersectsSphere(sph);
      if (!nearVis) continue;
      const pk = `${Math.floor(tx / 4)}_${Math.floor(ty / 4)}`, bit = 2 ** ((((ty % 4) + 4) % 4) * 4 + (((tx % 4) + 4) % 4)), pri = (COARSE ? d * (1 + this.offCentre(cam, cx, cz)) : d) + (vis ? 0 : 1e5);
      if (d < NEAR_G) { const g = this.get('g', tx, ty); if (g) { this.want(g, pri); if (g.state === 2) { if (vis) { this.show(g, true); if ((g as any).wet) water = true; } gmask.set(pk, (gmask.get(pk) ?? 0) + bit); } else if (vis) miss++; } }
      const full = d < FULL, b = full ? this.get('b', tx, ty) : null, m = this.get('m', tx, ty); this.want(b, pri + 50); let shown: Tile | null = null;
      if (b && b.state === 2) shown = b; else { if (!COARSE || !b) this.want(m, pri + 20); if (m && m.state === 2) shown = m; else if (full === false) { const b2 = this.tiles.get(`b${tx}_${ty}`); if (b2?.state === 2) shown = b2; } if (vis && (full ? b : m && !shown)) miss++; }
      if (shown) { shown.used = this.frame; bmask.set(pk, (bmask.get(pk) ?? 0) + bit); for (const o of shown.objs) { o.visible = vis; if (!o.userData.clear) this.casters.push(o); } }
      const gt = this.tiles.get(`g${tx}_${ty}`); if (gt?.state === 2 && d < NEAR_G) for (const o of gt.objs) if (o.userData.cast) this.casters.push(o);
      if (d < TREE && this.showTrees) { const t = this.get('t', tx, ty); this.want(t, pri + 400); if (t?.state === 2) for (const o of t.objs) { if (o.userData.lamp) { o.visible = vis && U.uLamps.value > 0.02 && !this.focus.bare; if (U.uLamps.value > 0.02 && !this.focus.bare) this.lights.push(o); } else if (o.userData.under) o.visible = vis; else { o.visible = vis; const g = (o as THREE.Mesh).geometry as THREE.InstancedBufferGeometry, src = this.treeGeo[d < TREE1 ? 0 : 1]; treeShape(g, src); const k = Math.min(1, Math.max(0.22, 1.25 - d / TREE)); g.instanceCount = Math.round(o.userData.n * k * (0.4 + 0.6 * Math.min(1, q))); const holds = vis && Math.hypot(cp.x - cx, cp.z - cz) - 720 < this.near.reach;
        if (d < TREE * 0.6) { const form = holds && this.wholeShade ? (this.wholeShade > 5 ? 0 : 1) : this.treeShade ? 1 : -1; this.casters.push(form < 0 ? o : this.shade(o as THREE.Mesh, g.instanceCount, form)); }
        // a tile any of whose trees may be within the nearest trees' reach (its corner is 707 m from its centre)
        if (holds) { const T = t.trees!.find((x) => x.mesh === o)!; this.nearSrc.push({ inst: T.t, kind: T.kind, ox: cx, oz: cz, count: g.instanceCount, faint: T.faint, grow: T.grow }); } } } }
      if (this.people && d < PEOPLE) { const p = this.get('p', tx, ty); this.want(p, pri + 600); if (p?.state === 2) this.people.see(p.key, this.frame, vis, d); }
    }
    if (!this.merged) this.region?.clear(); const whole = REGION > 0 && this.merged && !this.focus.on ? this.squares(cp, frustum, sph, Math.max(MID * 1.6 + 3000, Region.from(pxScale))) : null; if (whole) miss += whole.miss;
    for (const kind of ['f', 'l'] as const) for (const F of this.far(kind)) {
      const { k, tx, ty, cx, cz } = F; if (whole?.of.has(`${tx >> 2}_${ty >> 2}`)) continue; tileBall(sph, cx, cz, F.span ?? this.span4(F), 3000);
      const full = (kind === 'f' ? gmask : bmask).get(k) ?? 0; if (!frustum.intersectsSphere(sph)) continue;
      const d = Math.hypot(cp.x - cx, cp.y, cp.z - cz), t = (F.t ??= this.get(kind, tx, ty)!); this.want(t, COARSE ? FAR_FIRST[kind] + d : d * 0.5 + (kind === 'l' ? 3000 : 0)); (t as any).gmask = (t as any).bmask = full;
      if (t.state === 2 && full < 65535) { for (const o of t.objs) { o.visible = true; if (kind === 'l' && d < MID * 1.6) this.casters.push(o); } } else if (t.state !== 2) miss++;
    }
    if (this.focus.bare || this.kept) this.spare();
    // Distant terrain and skyline are small. Once the first view is in, fetch all of it so no flight ever outruns the ground.
    if (this.loadedOnce && q >= 0.7 && this.queue.length === 0 && this.inflight < 3) for (const kind of ['f', 'l'] as const) { let n = 0; for (const F of this.far(kind)) { const t = (F.t ??= this.get(kind, F.tx, F.ty)!); if (t.state === 0 && n++ < 2) this.want(t, 9e5); else if (t.state !== 0) t.used = this.frame; } }
    this.nearSrc.push(...this.extraTrees); let near = this.near.update(this.nearSrc, cp, this.arbor); if (this.near.changed) this.treeVer++; if (this.near.cull) near = this.near.view(frustum, U.uSunDir.value, cp.distanceTo(focus), cp); if (!this.wholeShade) for (const o of near) this.casters.push(o);
    treeDepth.uniforms.uNear = this.wholeShade ? NOT_WHOLE : treeUniforms.uNear;   // the tiles' trees then leave none of theirs out of the shadow map
    this.waterInView = water || this.seaInView(cam);
    this.pending = this.landed ? miss + this.ready.length : 99; if (this.landed && !this.loadedOnce && miss === 0 && this.frame > 5) { this.loadedOnce = true; this.seen(); for (const w of this.workers) w.postMessage({ id: 0, stop: true, free: true }); }
    this.pump(); if (this.frame % 120 === 0) this.evict();
    this.sea.position.set(0, U.uTide.value, 0);
    treeUniforms.uKeep.value = 1;
    // three.js visits every child of a group each frame, drawn or not, and most of the loaded tiles are hidden: it is handed the others
    if (ONLY_SHOWN) { const C = this.group.children; C.length = 0; C.push(this.sea, this.near.group); for (const t of this.tiles.values()) if (t.state === 2) for (const o of t.objs) if (o.visible) C.push(o); if (this.region) C.push(...this.region.shown); }
    this.people?.update(cam, this.frame, q, pxScale);
  }
  /** Under ?perf=treeShadow or wholeShadow: a stand-in for a tile's trees that only the shadow map draws, the same trees in the near form (0) or the far (1), whose discs turn to face the sun there. */
  private shade(o: THREE.Mesh, n: number, form = 1): THREE.Mesh {
    let s: THREE.Mesh = o.userData.shade; if (!s) {
      const g = new THREE.InstancedBufferGeometry(), G = o.geometry; for (const k of ['inst', 'kind', 'grow']) if (G.getAttribute(k)) g.setAttribute(k, G.getAttribute(k)); g.boundingSphere = G.boundingSphere;
      s = o.userData.shade = new THREE.Mesh(g, treeDepth); s.userData = { cast: true, depth: treeDepth, n: o.userData.n }; s.renderOrder = o.renderOrder; s.matrixAutoUpdate = false; s.matrix.copy(o.matrix); s.matrixWorld.copy(o.matrixWorld);
    }
    const g = s.geometry as THREE.InstancedBufferGeometry, F = this.treeGeo[form]; if (g.getIndex() !== F.getIndex()) { for (const k of ['position', 'part']) g.setAttribute(k, F.getAttribute(k)); g.setIndex(F.getIndex()); }
    g.instanceCount = n; return s;
  }
  private region: Region | null = null;
  /** Under ?perf=region: draws the 16 km squares in view further off than `from` as one piece each (region.ts); `of` names them, for their far tiles to be left
   *  out. One whose file is still on its way shows what far tiles it has, but asks for none. */
  private squares(cp: THREE.Vector3, frustum: THREE.Frustum, sph: THREE.Sphere, from: number): { of: Set<string>; miss: number } | null {
    if (!this.have.r?.size) return null; this.region?.clear(); const of = new Set<string>(); let miss = 0;
    for (const k of this.have.r) {
      const [tx, ty] = k.split('_').map(Number), cx = (tx + 0.5) * SQUARE, cz = -(ty + 0.5) * SQUARE, d = Math.hypot(Math.max(0, Math.abs(cp.x - cx) - SQUARE / 2), cp.y, Math.max(0, Math.abs(cp.z - cz) - SQUARE / 2)); if (d < from * 0.6) continue;
      sph.center.set(cx, 300, cz); sph.radius = SQUARE * 0.75; if (!frustum.intersectsSphere(sph)) { if (d >= from) of.add(k); continue; }
      this.region ??= new Region(this.meta, 'city/region.bin?v=' + this.stamp(), this.quality < 0.6 ? 2 : 1); const t = this.get('r', tx, ty)!; if (t.fails || this.region.failed) continue;
      this.want(t, d < from ? 8e4 + d * 0.1 : d * 0.1); if (d < from) continue;   // nearer: asked for on the way out, so that it is there when wanted
      if (t.state === 2 && this.region.ready) { of.add(k); this.show(t, true); this.region.show(k, cx, cz, this.group); }
      else { miss++; of.add(k); for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) for (const q of ['f', 'l']) { const f = this.tiles.get(`${q}${tx * 4 + i}_${ty * 4 + j}`); if (f) { f.used = this.frame; (f as any).gmask = (f as any).bmask = 0; this.show(f, true); } } }
    }
    return { of, miss };
  }
  /** The far tiles there are of a kind, in meta.json's order: each one's name, place and, once asked for, tile. */
  private fars = new Map<string, { from: Set<string>; list: FarTile[] }>();
  private far(kind: 'f' | 'l'): FarTile[] {
    const from = this.have[kind]; if (!from) return []; const was = this.fars.get(kind); if (FAR_LIST && was?.from === from) return was.list;
    const list = [...from].map((k): FarTile => { const [tx, ty] = k.split('_').map(Number); return { k, tx, ty, cx: tx * 4000 + 2000, cz: -(ty * 4000 + 2000) }; }); this.fars.set(kind, { from, list }); return list;
  }
  private evict() {
    const list = [...this.tiles.values()].filter((t) => t.state === 2 && t.kind !== 'f' && t.kind !== 'l').sort((a, b) => a.used - b.used); let bytes = list.reduce((s, t) => s + t.bytes, 0); const cap = this.budget * Math.min(1, this.quality);
    for (const t of list) { if (bytes < cap || this.frame - t.used < 240) break; bytes -= t.bytes; if (t.kind === 'p') this.people?.drop(t.key); if (t.parted) { holdAll((t.objs[0] as THREE.Mesh).geometry, t.parted); t.parted = undefined; } if (t.awaits !== undefined) { this.awaited.delete(t.awaits); this.workers[t.awaits % this.workers.length].postMessage({ id: t.awaits, stop: true }); t.awaits = undefined; } for (const o of t.objs) { this.group.remove(o); (o as THREE.Mesh).geometry.dispose(); (o.userData.shade as THREE.Mesh | undefined)?.geometry.dispose(); } t.objs = []; t.state = 0; t.lots = undefined; t.sink = undefined; t.info = undefined; t.hit = undefined; t.trees = undefined; t.deck = undefined; t.road = undefined; t.lanes = undefined; t.unread = undefined; }
  }
  /** The lanes of each ground tile drawn this frame within `reach` metres of `cam`, and its centre. A tile whose heights are put
   *  back here (settle) could not have its lanes read in the worker: they are read now, some 3 ms, for one tile a frame. */
  nearLanes(cam: THREE.Vector3, reach: number, see: (t: LaneLines, cx: number, cz: number) => void) {
    let read = false; for (const t of this.tiles.values()) {
      if (!(t.lanes || t.unread) || !t.objs[0]?.visible || Math.hypot(cam.x - t.cx, cam.z - t.cz) - 720 > reach) continue;
      if (t.unread && !read) { t.lanes = laneLines(t.unread, CITY.drive === 'left'); t.unread = undefined; read = true; } if (t.lanes) see(t.lanes, t.cx, t.cz);
    }
  }
  /** Whether a building, by its tile and its place there, is up in the year shown (years.ts). */
  isUp: ((key: string, row: number) => boolean) | null = null;
  /** Whether a building's box is a landmark's that its stages are drawn in place of (years.ts): its outline would go round its neighbours alone. */
  staged: ((box: readonly number[]) => boolean) | null = null;
  /** The building tiles drawn or casting shadows lately, for years.ts to give their years to. */
  *buildingTiles() { for (const t of this.tiles.values()) if (t.state === 2 && (t.kind === 'b' || t.kind === 'm' || t.kind === 'l') && t.objs.length && this.frame - t.used < 5) yield t; }
  /** The tree tiles drawn lately whose trees' years are not in. */
  *treeTiles() { for (const t of this.tiles.values()) if (t.state === 2 && t.trees?.length && !t.trees[0].known && this.frame - t.used < 5) yield t; }
  /** Gives a tile's trees their planting years, rates and how each year is known, in the tile's order. */
  plant(t: { trees?: TileTrees[] }, year: Uint8Array, rate: Uint8Array, known: Uint8Array) {
    const all = t.trees!.reduce((n, T) => n + (T.t.length >> 2), 0); if (all !== year.length) throw new Error('years made from another bake of this tile');
    for (const T of t.trees!) {
      const n = T.t.length >> 2, g = new Uint8Array(n * 2), k = new Uint8Array(n); for (let i = 0; i < n; i++) { const j = T.at ? T.at[i] : i; g[i * 2] = year[j]; g[i * 2 + 1] = rate[j]; k[i] = known[j]; }
      T.grow = g; T.known = k; const a = new THREE.InstancedBufferAttribute(g, 2, true); T.mesh.geometry.setAttribute('grow', a); (T.mesh.userData.shade as THREE.Mesh | undefined)?.geometry.setAttribute('grow', a);
    }
  }
  private planted(T: TileTrees, i: number): TreeHit['planted'] { return T.known?.[i] ? { year: ERA_BASE + T.grow![i * 2], kind: T.known[i] } : undefined; }
  /** Every material that draws a building, a bridge's deck or their shadows, the near tiles' own first. */
  buildingMaterials(): THREE.ShaderMaterial[] { return [this.mats.bld, this.mats.bldFar, this.mats.clear, depthMaterial, farDepthMaterial, this.bldSel, this.bldFarSel, buildingProbe, this.mats.structure, this.mats.farov, this.sinkD, this.sinkFar, keptDepth, this.mats.base, this.mats.overlay, this.mats.far, ...(this.kept ? [this.kept] : [])]; }
  /** While only the land is kept, bridges go, but for one that is itself looked at; afterwards they are put back. */
  private spare() {
    const bare = this.focus.bare, stays = this.focus.deck; if (bare && stays) this.kept ??= groundMaterial('structure', true); if (this.kept) setEra([this.kept], !!this.mats.structure.defines?.ERA);
    const of = (o: THREE.Object3D) => (o as THREE.Mesh).material === this.mats.structure || (!!this.kept && (o as THREE.Mesh).material === this.kept);
    for (const t of this.tiles.values()) if (t.kind === 'g' && t.state === 2) for (const o of t.objs) if (of(o)) { if (bare && !stays) o.visible = false; (o as THREE.Mesh).material = bare && stays ? this.kept! : this.mats.structure; o.userData.sink = bare && stays ? keptDepth : undefined; }
    if (bare && !stays) this.casters = this.casters.filter((o) => !of(o)); if (!bare) this.kept = null;
  }
  /** Look at one building by itself, or at all again: each frame, after update(). */
  focusOn(dt: number, cam: THREE.PerspectiveCamera) {
    if (!this.focus.on) return; const near: Tile[] = []; for (const t of this.tiles.values()) if (t.lots && t.state === 2) { if (this.frame - t.used < 3) near.push(t); else this.focus.restore(t); }
    this.focus.update(dt, cam, near, (x, z, lo, hi) => { const y = this.deck(x, z); return y != null && y > lo && y < hi; });
  }
  /** The building drawn at a named place (x, z): one of that name close by, or with `any` whichever stands there. Null while its tile is not in. */
  buildingAt(x: number, z: number, name: string, any: boolean): { id: string; name: string; x: number; z: number; base: number; top: number; box: [number, number, number, number] } | null {
    const plain = (s: string) => s.toLowerCase().replace(/^the /, '').replace(/[^a-z0-9]+/g, ' ').trim(), want = plain(name); let best = null, most = -Infinity;
    for (const t of this.tiles.values()) {
      if (!t.info || t.state !== 2 || Math.abs(t.cx - x) > 900 || Math.abs(t.cz - z) > 900) continue; const I = t.info;
      for (let k = 0; k < I.length; k += 7) {
        const x0 = t.cx + I[k] / 4, z1 = t.cz - I[k + 1] / 4, x1 = t.cx + I[k + 2] / 4, z0 = t.cz - I[k + 3] / 4, out = Math.hypot(Math.max(0, x0 - x, x - x1), Math.max(0, z0 - z, z - z1)); if (out > 150) continue;
        const n = t.names?.[I[k + 6]] ?? '', same = !!n && plain(n) === want, area = (x1 - x0) * (z1 - z0); if (!same && !(any && out === 0)) continue;
        const score = same ? 1e9 - out * 1e4 + Math.min(area, 1e4) : -area; if (score > most) { most = score; best = { id: `${t.key}:${k / 7}`, name: n || name, x: (x0 + x1) / 2, z: (z0 + z1) / 2, base: I[k + 4] / 4, top: I[k + 5] / 4, box: [x0, z0, x1, z1] as [number, number, number, number] }; }
      }
    }
    return best;
  }
  /** March a ray through building boxes of loaded tiles. Returns the first building hit; its id is the tile and the record's place in it.
   *  A hand-built model is tried by the boxes that hold its surface (the tile's hit rows), not by the box round the whole of it:
   *  that box, which is still what the model is selected by, is mostly open water round a bridge that runs askew. */
  pick(ray: THREE.Ray): { id: string; name: string; x: number; z: number; base: number; top: number; box: [number, number, number, number]; point: THREE.Vector3 } | null {
    let best: any = null, bt = Infinity; const o = ray.origin, d = ray.direction, ball = new THREE.Sphere();
    const enter = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => {
      let lo = 0, hi = bt, a = (x0 - o.x) / d.x, b = (x1 - o.x) / d.x; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); a = (z0 - o.z) / d.z; b = (z1 - o.z) / d.z; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b)); a = (y0 - o.y) / d.y; b = (y1 - o.y) / d.y; lo = Math.max(lo, Math.min(a, b)); hi = Math.min(hi, Math.max(a, b));
      return lo <= hi && lo < bt ? lo : -1; };
    for (const t of this.tiles.values()) {
      if (!t.info || t.state !== 2 || this.frame - t.used > 5) continue;
      tileBall(ball, t.cx, t.cz, this.span(t.tx, t.ty), 820); if (!ray.intersectsSphere(ball)) continue;
      const I = t.info, H = t.hit, shaped = new Set<number>(); if (H) for (let k = 0; k < H.length; k += 7) shaped.add(H[k]);
      const take = (k: number, lo: number) => { const x0 = t.cx + I[k] / 4, z1 = t.cz - I[k + 1] / 4, x1 = t.cx + I[k + 2] / 4, z0 = t.cz - I[k + 3] / 4, y0 = I[k + 4] / 4, y1 = I[k + 5] / 4;
        bt = lo; best = { id: `${t.key}:${k / 7}`, name: t.names?.[I[k + 6]] ?? '', x: (x0 + x1) / 2, z: (z0 + z1) / 2, base: y0, top: y1, box: [x0, z0, x1, z1], point: o.clone().addScaledVector(d, lo) }; };
      for (let k = 0; k < I.length; k += 7) { if (shaped.has(k / 7) || this.isUp?.(t.key, k / 7) === false) continue; const lo = this.focus.hides(t, k / 7) ? -1 : enter(t.cx + I[k] / 4, t.cx + I[k + 2] / 4, I[k + 4] / 4, I[k + 5] / 4, t.cz - I[k + 3] / 4, t.cz - I[k + 1] / 4); if (lo >= 0) take(k, lo); }
      if (H) for (let k = 0; k < H.length; k += 7) { if (this.isUp?.(t.key, H[k]) === false) continue; const lo = this.focus.hides(t, H[k]) ? -1 : enter(t.cx + H[k + 1] / 4, t.cx + H[k + 3] / 4, H[k + 5] / 4, H[k + 6] / 4, t.cz - H[k + 4] / 4, t.cz - H[k + 2] / 4); if (lo >= 0) take(H[k] * 7, lo); }
    }
    return best;
  }
  /** The nearest drawn tree a ray passes through, its crown taken as a ball; dist is along the ray. */
  pickTree(ray: THREE.Ray, maxDist = Infinity): TreeHit | null {
    let best: TreeHit | null = null, bt = maxDist; const o = ray.origin, d = ray.direction, c = new THREE.Vector3(), sph = new THREE.Sphere();
    for (const t of this.tiles.values()) for (const T of t.trees ?? []) {
      if (t.state !== 2 || !T.mesh.visible) continue;
      tileBall(sph, t.cx, t.cz, this.span(t.tx, t.ty), 820); if (!ray.intersectsSphere(sph)) continue;
      const P = T.t, n = Math.min(P.length >> 2, (T.mesh.geometry as THREE.InstancedBufferGeometry).instanceCount);
      for (let i = 0; i < n; i++) {
        const up = treeShare(T.grow, i); if (!up) continue;   // not planted yet in the year shown
        const h = (P[i * 4 + 3] / 10) * up, cw = (T.c ? T.c[i] / 2 : 0) * up ** TREE_WIDE, r = cw > 0 ? Math.max(cw / 2, 1) : Math.min(Math.max(h * 0.36, 1.2), 7);
        c.set(t.cx + P[i * 4] / 16, P[i * 4 + 1] / 16 + h * 0.6, t.cz + P[i * 4 + 2] / 16); const ox = c.x - o.x, oy = c.y - o.y, oz = c.z - o.z, along = ox * d.x + oy * d.y + oz * d.z;
        if (along <= 0 || along - r > bt) continue; const off = ox * ox + oy * oy + oz * oz - along * along; if (off > r * r) continue;
        const hit = along - Math.sqrt(r * r - off); if (hit < bt && !this.focus.hidesTree(c.x, P[i * 4 + 1] / 16, c.z, h, r)) { bt = hit; best = { x: c.x, z: c.z, ground: P[i * 4 + 1] / 16, h: P[i * 4 + 3] / 10, taxon: T.k ? T.k[i] : 0, q: T.q ? T.q[i] : 0, crown: T.c ? T.c[i] / 2 : 0, dist: hit, planted: this.planted(T, i) }; }
      }
    }
    return best;
  }
  /** How many trees drawn stand within r metres of x,z, and one of them, any as likely as another. */
  treesAbout(x: number, z: number, r: number): { n: number; tree: { x: number; y: number; z: number } | null } {
    let n = 0, tree = null; if (this.showTrees) for (const t of this.tiles.values()) for (const T of t.trees ?? []) {
      if (t.state !== 2 || !T.mesh.visible || Math.abs(t.cx - x) > 500 + r || Math.abs(t.cz - z) > 500 + r) continue;
      const P = T.t, m = Math.min(P.length >> 2, (T.mesh.geometry as THREE.InstancedBufferGeometry).instanceCount), ux = x - t.cx, uz = z - t.cz;
      for (let i = 0; i < m; i++) { const px = P[i * 4] / 16, pz = P[i * 4 + 2] / 16; if ((px - ux) ** 2 + (pz - uz) ** 2 < r * r && Math.random() * ++n < 1) tree = { x: t.cx + px, y: (P[i * 4 + 1] / 16) + P[i * 4 + 3] / 14, z: t.cz + pz }; }
    }
    return { n, tree };
  }
  /** The selected tree, for the selection mask (select.ts): the clumps of its tile and its neighbours', and the mesh drawing it whole, if one does. */
  treeMask(x: number, z: number): MaskList {
    const out: MaskList = [], tx = Math.floor(x / 1000), ty = Math.floor(-z / 1000);
    for (let j = ty - 1; j <= ty + 1; j++) for (let i = tx - 1; i <= tx + 1; i++) for (const T of this.tiles.get(`t${i}_${j}`)?.trees ?? []) if (T.mesh.visible) out.push([T.mesh, treeSel]);
    for (const m of this.near.holding(x, z)) out.push([m, arborSel]);
    return out;
  }
  /** The drawn building meshes that may hold a building in box (x0, z0, x1, z1), near and far. */
  private buildingsIn(box: readonly number[], far: boolean): THREE.Mesh[] {
    const out: THREE.Mesh[] = [], S = far ? 4000 : 1000;
    for (let ty = Math.floor(-box[3] / S); ty <= Math.floor(-box[1] / S); ty++) for (let tx = Math.floor(box[0] / S); tx <= Math.floor(box[2] / S); tx++)
      for (const k of far ? ['l'] : ['b', 'm']) { const t = this.tiles.get(`${k}${tx}_${ty}`); if (t?.state === 2) for (const o of t.objs) if (o.visible) out.push(o as THREE.Mesh); }
    return out;
  }
  /** the planned buildings, while a year ahead is shown (ahead.ts) */ plans: THREE.Mesh[] = [];
  planMask(): MaskList { return this.plans.filter((o) => o.visible).map((o) => [o, this.bldSel] as MaskList[number]); }
  private bldSel = buildingSel(false); private bldFarSel = buildingSel(true);
  /** The selected building, for the selection mask (select.ts); its materials keep only what lies in its box and is like it. */
  buildingMask(box: readonly number[]): MaskList { if (this.staged?.(box)) return []; return [...this.buildingsIn(box, false).map((o) => [o, this.bldSel] as MaskList[number]), ...this.buildingsIn(box, true).map((o) => [o, this.bldFarSel] as MaskList[number])]; }
  /** The near building meshes about a box, each to be drawn with what tells one building from another (Engine.probe). */
  buildingProbe(box: readonly number[]): MaskList { return this.buildingsIn(box, false).map((o) => [o, buildingProbe]); }
  /** Whether the ground tile under (x, z) has loaded, and with it the decks drawn there (deck). */
  groundLoaded(x: number, z: number): boolean { return this.tiles.get(`g${Math.floor(x / 1000)}_${Math.floor(-z / 1000)}`)?.state === 2; }
  /** The top of a bridge or viaduct drawn over (x, z), or with `lowest` the lowest of those drawn there, one deck under
   *  another: null if none is, undefined if the ground tile there is not loaded. */
  deck(x: number, z: number, lowest = false): number | null | undefined {
    const t = this.tiles.get(`g${Math.floor(x / 1000)}_${Math.floor(-z / 1000)}`); if (!t || t.state !== 2) return undefined; const D = t.deck; if (!D) return null; if (DECK_GRID) return (D.at ??= new DeckIndex(D.p, D.i)).at((x - t.cx) * 16, (z - t.cz) * 16, lowest);
    const P = D.p, I = D.i, lx = (x - t.cx) * 16, lz = (z - t.cz) * 16; let top = -Infinity;
    for (let k = 0; k + 2 < I.length; k += 3) {
      const a = I[k] * 4, b = I[k + 1] * 4, c = I[k + 2] * 4, ax = P[a], az = P[a + 2], bx = P[b], bz = P[b + 2], cx = P[c], cz = P[c + 2];
      if ((lx < ax && lx < bx && lx < cx) || (lx > ax && lx > bx && lx > cx) || (lz < az && lz < bz && lz < cz) || (lz > az && lz > bz && lz > cz)) continue;
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (!d) continue;
      const u = ((bz - cz) * (lx - cx) + (cx - bx) * (lz - cz)) / d, v = ((cz - az) * (lx - cx) + (ax - cx) * (lz - cz)) / d; if (u < 0 || v < 0 || u + v > 1) continue;
      const y = (u * P[a + 1] + v * P[b + 1] + (1 - u - v) * P[c + 1]) / 16; top = top === -Infinity ? y : lowest ? Math.min(top, y) : Math.max(top, y);
    }
    return top > -Infinity ? top : null;
  }
  /** The road ribbon drawn at (x, z) nearest the height y, within `reach` metres of it (lanes.ts): false if none is there, or its
   *  ground tile is not loaded. */
  road(x: number, z: number, y: number, out: RoadHit, reach = 6): boolean {
    // a ribbon belongs to the tile it was laid in and can reach a few metres past its edge, so near an edge the next tile's are read too
    const tx = Math.floor(x / 1000), ty = Math.floor(-z / 1000), fx = x / 1000 - tx, fy = -z / 1000 - ty, E = 0.04;
    const di = fx < E ? -1 : fx > 1 - E ? 1 : 0, dj = fy < E ? -1 : fy > 1 - E ? 1 : 0;
    const tiles: [number, number][] = [[0, 0]]; if (di) tiles.push([di, 0]); if (dj) tiles.push([0, dj]); if (di && dj) tiles.push([di, dj]);
    for (const [i, j] of tiles) if (this.roadIn(tx + i, ty + j, x, z, y, out, reach)) return true;
    return false;
  }
  private roadIn(tx: number, ty: number, x: number, z: number, y: number, out: RoadHit, reach: number) { const t = this.tiles.get(`g${tx}_${ty}`); return !!t && t.state === 2 && !!t.road && t.road.at(x, z, y, out, reach); }
  /** What someone at (x, z) stands on: a building's stair or podium if it is no more than a riser above their feet, a bridge's deck if it is
   *  no more than a step above them (or either no more than `step`), else the ground, or the water. Without `foot` they are only arriving, and
   *  stand on the ground below a viaduct, but on a bridge where there is only water below. */
  floor(x: number, z: number, foot?: number, step?: number): number {
    const low = this.bare(x, z, foot, step); if (foot === undefined || !this.solid) return low; let top = low;
    for (const t of this.near4(x, z)) { const y = this.walls.get(t)?.top(x, z, foot + (step ?? RISER)); if (y != null && y > top) top = y; } return top;
  }
  /** The same, of the ground, the water and the bridges alone. */
  private bare(x: number, z: number, foot?: number, step = 1.5): number {
    const low = Math.max(this.height(x, z), U.uLevel.value), top = this.deck(x, z); if (top == null || top < low) return low;
    if (foot === undefined) return this.afloat(x, z) || top - low < 3 ? top : low; if (top < foot + step) return top; const under = this.deck(x, z, true); return under != null && under > low && under < foot + step ? under : low;
  }
  /** Whether buildings are there to walk into and stand on: not while hidden, or while those of another year are shown. */
  private get solid() { return !this.focus.on && !this.mats.structure.defines?.ERA; }
  /** Whether (x, z) is out in the sea, by the shore raster: the height grid runs on level beyond a quay. */
  private afloat(x: number, z: number): boolean { const d = this.shoreData; if (!d) return false; const [x0, z0, w, h, nw, nh] = this.shoreBox, u = Math.floor(((x - x0) / w) * nw), q = Math.floor(((z - z0) / h) * nh); return u >= 0 && q >= 0 && u < nw && q < nh && d[q * nw + u] > 2; }
  /** Where to stand to see the street at (x, z): there, or, in a building, the water or a road's own lanes, at the nearest road's side, out of its traffic, and the bearing
   *  the road runs (or its opposite). */
  standAt(x: number, z: number): { x: number; z: number; along?: number } {
    let inside = this.afloat(x, z) && !this.deck(x, z); const out = { d: 0, gx: 0, gz: 0, w: 0, lanes: 0, oneway: false, mat: 0, y: 0 } as RoadHit, road = (px: number, pz: number) => this.road(px, pz, this.floor(px, pz), out, 4);
    if (!inside) { inside = road(x, z) && !!out.w && out.w < 40 || this.indoors(x, z); } if (!inside) return { x, z };
    let lane: { x: number; z: number; along: number } | null = null, until = 240; // a back lane will do only if there is no street a little further on
    for (let r = 0; r < until; r += 3) for (let k = 0, n = Math.ceil(r * 2) || 1; k < n; k++) {
      const px = x + Math.sin((k / n) * 2 * Math.PI) * r, pz = z - Math.cos((k / n) * 2 * Math.PI) * r; if (!road(px, pz) || !out.w || (lane && out.mat === SERVICE)) continue;
      const side = (out.d < 0 ? -1 : 1) * (out.w / 2 + 0.6) - out.d, at = { x: px + out.gx * side, z: pz + out.gz * side, along: (Math.atan2(out.gz, out.gx) * 180) / Math.PI }; if (this.indoors(at.x, at.z)) continue; if (out.mat !== SERVICE) return at; lane = at; until = Math.min(until, r + 45);
    }
    return lane ?? { x, z };
  }
  /** The building, by its box, that a point is in, the smallest if several: for a point on a wall, seen from so near that a ray would
   *  start inside the box. A hand-built model goes by the boxes that hold its surface, as in `pick`. */
  boxAt(x: number, y: number, z: number, m = 0): Omit<NonNullable<ReturnType<City['pick']>>, 'point'> | null {
    let best = null, least = Infinity; for (const t of this.tiles.values()) {
      if (!t.info || t.state !== 2 || this.frame - t.used > 5 || Math.abs(t.cx - x) > 900 || Math.abs(t.cz - z) > 900) continue; const I = t.info, H = t.hit, shaped = new Set<number>(); if (H) for (let k = 0; k < H.length; k += 7) shaped.add(H[k]);
      const at = (B: Int16Array, o: number, r: number) => {   // B from o: a box; r: the record it is of
        const x0 = t.cx + B[o] / 4, z1 = t.cz - B[o + 1] / 4, x1 = t.cx + B[o + 2] / 4, z0 = t.cz - B[o + 3] / 4, area = (x1 - x0) * (z1 - z0);
        if (area >= least || x < x0 - m || x > x1 + m || z < z0 - m || z > z1 + m || y < B[o + 4] / 4 - 1 || y > B[o + 5] / 4 + 1 || this.isUp?.(t.key, r) === false || this.focus.hides(t, r)) return;
        const k = r * 7, box: [number, number, number, number] = [t.cx + I[k] / 4, t.cz - I[k + 3] / 4, t.cx + I[k + 2] / 4, t.cz - I[k + 1] / 4]; least = area; best = { id: `${t.key}:${r}`, name: t.names?.[I[k + 6]] ?? '', x: (box[0] + box[2]) / 2, z: (box[1] + box[3]) / 2, base: I[k + 4] / 4, top: I[k + 5] / 4, box };
      };
      for (let k = 0; k < I.length; k += 7) if (!shaped.has(k / 7)) at(I, k, k / 7); if (H) for (let k = 0; k < H.length; k += 7) at(H, k + 1, H[k]);
    }
    return best;
  }
  /** Whether a point in the picture is on a building: null if the walls there are not in, which are kept only for the tiles about someone in the street. */
  onBuilding(x: number, y: number, z: number, r: number): boolean | null { let known = true; for (const t of this.near4(x, z)) { const w = this.walls.get(t); if (!w) known = false; else if (w.on(x, y, z, r)) return true; } return known ? false : null; }
  /** The tree that a point in the picture is on, its crown or its trunk. */
  treeAt(x: number, y: number, z: number): TreeHit | null {
    let best: TreeHit | null = null, least = 1; for (const t of this.tiles.values()) for (const T of t.trees ?? []) {
      if (t.state !== 2 || !T.mesh.visible || Math.abs(t.cx - x) > 520 || Math.abs(t.cz - z) > 520) continue; const P = T.t, n = Math.min(P.length >> 2, (T.mesh.geometry as THREE.InstancedBufferGeometry).instanceCount);
      for (let i = 0; i < n; i++) {
        const tx = t.cx + P[i * 4] / 16, tz = t.cz + P[i * 4 + 2] / 16, d = Math.hypot(tx - x, tz - z); if (d > 20) continue; const big = treeShare(T.grow, i); if (!big) continue; const h = (P[i * 4 + 3] / 10) * big, g = P[i * 4 + 1] / 16, up = (y - g) / h; if (up < -0.05 || up > 1.15) continue;
        const cw = (T.c ? T.c[i] / 2 : 0) * big ** TREE_WIDE, r = up < 0.25 ? 0.5 + h * 0.03 : Math.max(cw > 0 ? cw / 2 : h * 0.4, 1) * 1.2 + 0.5; if (d / r < least && !this.focus.hidesTree(tx, g, tz, h, r)) { least = d / r; best = { x: tx, z: tz, ground: g, h: P[i * 4 + 3] / 10, taxon: T.k ? T.k[i] : 0, q: T.q ? T.q[i] : 0, crown: T.c ? T.c[i] / 2 : 0, dist: 0, planted: this.planted(T, i) }; }
      }
    }
    return best;
  }
  /** the walls of the tiles about someone in the street (walls.ts), by tile; null while on their way. A tile's triangles are gone from the page once the card has them, so the tile is read again. */
  private walls = new Map<string, WallIndex | null>();
  /** Where a walk from (x0, z0) bound for (x1, z1) gets to, feet at `foot`. Nothing stands in the way while buildings are hidden, or are those of another year. */
  walk(x0: number, z0: number, x1: number, z1: number, foot: number): [number, number] {
    const about: WallIndex[] = []; for (const t of this.near4(x0, z0)) { const w = this.walls.get(t); if (w) about.push(w); else if (w === undefined) this.raise(t); }
    return about.length && this.solid ? walk(about, x0, z0, x1, z1, foot + 1) : [x1, z1];
  }
  /** Which way to look on arriving at (x, z), if `az` is what was wanted (walls.ts `outlook`); null while the walls about it are on their way. */
  outlook(x: number, z: number, az: number, foot: number): number | null {
    const about: WallIndex[] = []; let all = true; for (const t of this.near4(x, z)) { const w = this.walls.get(t); if (w) about.push(w); else { all = false; if (w === undefined) this.raise(t); } } return all ? outlook((b) => sight(about, x, z, b, foot + 1), az) : null;
  }
  /** Under a building's roof, or, before the walls there are in (`wallsAbout`), within its box. */
  private indoors(x: number, z: number): boolean { const y = this.floor(x, z) + 2; let known = true; for (const t of this.near4(x, z)) { const w = this.walls.get(t); if (!w) known = false; else if (w.covered(x, z, y)) return true; } return !known && !!this.boxAt(x, y, z); }
  /** Settles once the walls about (x, z) are in, or after a second and a half. */
  async wallsAbout(x: number, z: number) { const end = performance.now() + 1500; for (;;) { let all = true; for (const t of this.near4(x, z)) { const w = this.walls.get(t); if (w === undefined) this.raise(t); if (!w) all = false; } if (all || performance.now() > end) return; await new Promise((ok) => setTimeout(ok, 30)); } }
  /** Whether the walls about a place are in; if not, they are sent for. */
  wallsIn(x: number, z: number): boolean { let all = true; for (const t of this.near4(x, z)) { const w = this.walls.get(t); if (w === undefined) this.raise(t); if (!w) all = false; } return all; }
  /** The first wall, or other face of a building, that a ray meets within `far` metres, of those whose walls are in. */
  wallRay(o: THREE.Vector3, d: THREE.Vector3, far: number): { d: number; n: THREE.Vector3 } | null { let b = null as { d: number; n: THREE.Vector3 } | null; for (const t of this.near4(o.x, o.z)) { const h: typeof b = this.walls.get(t)?.ray(o, d, b ? b.d : far) ?? null; if (h) b = h; } return b; }
  /** the building tiles within 250 m of a place: a building can reach past its own tile's edge */
  private near4(x: number, z: number): string[] { const out: string[] = []; for (let ty = Math.floor((-z - 250) / 1000); ty <= Math.floor((-z + 250) / 1000); ty++) for (let tx = Math.floor((x - 250) / 1000); tx <= Math.floor((x + 250) / 1000); tx++) if (this.have.b?.has(`${tx}_${ty}`)) out.push(`${tx}_${ty}`); return out; }
  private raise(k: string) {
    const [tx, ty] = k.split('_').map(Number), cx = tx * 1000 + 500, cz = -(ty * 1000 + 500); this.walls.set(k, null);
    for (const o of this.walls.keys()) if (this.walls.size > 9) this.walls.delete(o); else break;
    this.decode(`city/b/${k}.bin?v=${this.stamp()}`).then(async ({ head, s }) => { await this.exact; settle(head, s, cx, cz, this.heightData, this.meta); this.walls.set(k, new WallIndex(s.p, withoutStands(s.p, s.i, cx, cz), cx, cz)); }).catch(() => { setTimeout(() => this.walls.delete(k), 5000); });
  }
  /** Where a ray meets the ground (or water). */
  ground(ray: THREE.Ray, out = new THREE.Vector3()): THREE.Vector3 | null {
    if (ray.direction.y > -0.01) return null; let y = 10;
    for (let i = 0; i < 5; i++) { const t = (y - ray.origin.y) / ray.direction.y; out.copy(ray.origin).addScaledVector(ray.direction, t); y = this.height(out.x, out.z); }
    return out;
  }
  stats() { let n = 0, b = 0; for (const t of this.tiles.values()) if (t.state === 2) { n++; b += t.bytes; } return { tiles: n, mb: Math.round(b / 1e6), queue: this.queue.length, pending: this.pending }; }
}
