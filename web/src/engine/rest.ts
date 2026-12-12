import type * as THREE from 'three';
import type { Deps, Kit } from './people.ts';
import { GL } from './people.ts';
import { quadGeometry } from './figures.ts';
import { restGeometry } from './rest-figures.ts';
import { REST_F, REST_MARK_F, REST_MARK_V, REST_SHADOW_F, REST_SHADOW_V, REST_V, RUG_F, RUG_V } from './rest-gl.ts';
import { KIDS, describePark, localIn, readSTile, restMoment, tileNow, type RestFile, type RestMoment, type RestTile, type RestWords } from './rest-plan.ts';
import type { MovementReading } from '../../../shared/movement/shapes.ts';

/** People at rest in parks (docs/active-travel/AT_REST_PLAN.md): the first piece, drawn while "People on foot" is on. Loaded
 *  with the people module (main.ts) and only in a city whose meta.json lists `s` tiles and names rest.json; it draws the s tiles
 *  City hands it (tiles.ts). Every figure is simulated.
 *
 *  Who is at rest changes slowly: the module works out each tile's people on the CPU (rest-plan.ts tileNow) when the clock's
 *  moment has moved a minute, the reading changes or the clock jumps, and writes them into the tile's instance buffers. Each tile
 *  has four meshes over those buffers: figures (boxes) up close, marks beyond, shadows near the eye, and rugs. */
let T!: Kit, D!: Deps, U!: Deps['U'];
const makeUniforms = () => ({ uRest: { value: new T.Vector4(300, 2200, 1.5, 0) }, uA2C: D.a2c });
let RU!: ReturnType<typeof makeUniforms>, M!: ReturnType<typeof makeMats>, FIG!: THREE.BufferGeometry, QUAD!: THREE.BufferGeometry;
/** three.js's DoubleSide, which people.ts's Kit does not carry */
const TWO_SIDED = 2 as THREE.Side;
function makeMats() {
  const mat = (v: string, f: string, o: THREE.ShaderMaterialParameters = {}) => new T.ShaderMaterial({ uniforms: { ...U, ...RU }, vertexShader: D.COMMON_VERT + v, fragmentShader: D.COMMON_FRAG + f, ...o });
  const multiply: THREE.ShaderMaterialParameters = { transparent: true, depthWrite: false, blending: GL.CustomBlending as THREE.Blending, blendEquation: GL.AddEquation as THREE.BlendingEquation, blendSrc: GL.DstColorFactor as THREE.BlendingSrcFactor, blendDst: GL.ZeroFactor as THREE.BlendingDstFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 };
  return {
    // the rug and the shadows lie flat on the ground, whichever way their quads wind: two-sided, or the rugs were never seen
    fig: mat(REST_V, REST_F), mark: mat(REST_MARK_V, REST_MARK_F, { alphaToCoverage: true }), shadow: mat(REST_SHADOW_V, REST_SHADOW_F, { ...multiply, side: TWO_SIDED }),
    rug: mat(RUG_V, RUG_F, { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, side: TWO_SIDED }),
  };
}
/** Hands the module what it takes from the page, as people.ts's init; once, before the first Rest. */
export function init(d: Deps) { if (T) return; D = d; T = d.T; U = d.U; RU = makeUniforms(); M = makeMats(); FIG = restGeometry(T); QUAD = quadGeometry(T); }

interface Buf { a: Float32Array[]; attrs: THREE.InstancedBufferAttribute[]; geos: THREE.InstancedBufferGeometry[] }
interface Tile {
  key: string; t: RestTile; meshes: { fig: THREE.Mesh; mark: THREE.Mesh; shadow: THREE.Mesh; rug: THREE.Mesh };
  people: Buf; rugs: Buf; shown: number; rugsShown: number;
  /** each shown person's place in the map's frame and park, for a click, and whether their group is in a large lone tree's
   *  shade (for the sheets) */ at: Float32Array; park: Uint8Array; shade: Uint8Array;
  /** each park's people now */ now: number[]; seen: number; vis: boolean; near: number; bytes: number;
}
/** What a click finds: the tile, the park, where. */
export interface RestHit { key: string; i: number; dist: number; point: THREE.Vector3 }

/** Instance buffers of `n` rows: one vec4 attribute per name, shared by every mesh made over `bases`. */
function buffers(n: number, names: string[], bases: THREE.BufferGeometry[]): Buf {
  const a = names.map(() => new Float32Array(Math.max(1, n) * 4)), attrs = a.map((x) => { const t = new T.InstancedBufferAttribute(x, 4); t.setUsage(T.DynamicDrawUsage); return t; });
  const geos = bases.map((base) => {
    const g = new T.InstancedBufferGeometry(); for (const k of Object.keys(base.attributes)) g.setAttribute(k, base.getAttribute(k)); g.setIndex(base.getIndex());
    names.forEach((nm, i) => g.setAttribute(nm, attrs[i])); g.instanceCount = 0; g.boundingSphere = new T.Sphere(new T.Vector3(0, 40, 0), 760); return g;
  });
  return { a, attrs, geos };
}

export interface RestOptions { file: RestFile; lat: number; lon: number; ground?: ((x: number, z: number) => number) | null }
export class Rest {
  readonly group = new T.Group();
  readonly tiles = new Map<string, Tile>();
  readonly file: RestFile;
  /** drawn while "People on foot" is on (main.ts sets it) */
  on = true;
  /** children (rest-plan.ts KIDS), drawn from R's bodies */
  kids = KIDS;
  /** the env reading `movement` now, or null (people.ts's) */
  reading: Partial<MovementReading> | null = null;
  /** the clock's time; a still moment for the sheets, whatever the clock says */
  now = () => Date.now(); at: number | null = null;
  /** the clock's weather (the live reading, or the recorded one in playback; main.ts sets it), and the sheets' own in place of it */
  weather: () => { tempC?: number; cloud?: number } | null | undefined = () => null; sky: { tempC: number; cloud: number } | null = null;
  private lat: number; private lon: number; private ground: ((x: number, z: number) => number) | null;
  private shownAt = 0; private readingSeen: unknown = undefined; private kidsSeen = KIDS; private skySeen = ''; private m: RestMoment | null = null;
  constructor(o: RestOptions) { this.file = o.file; this.lat = o.lat; this.lon = o.lon; this.ground = o.ground ?? null; this.group.matrixAutoUpdate = false; }

  /** The moment the numbers are for. */
  moment(at = this.at ?? this.now()): RestMoment {
    const r = this.reading, until = (r as { until?: unknown } | null)?.until, live = r && !(typeof until === 'number' && at >= until) ? r : null;
    const d = U.uSunDir.value;
    return restMoment(this.file, localIn(at, D.timeZone), live, this.lat, this.lon, { dir: [d.x, d.y, d.z], weather: this.weatherNow() });
  }
  /** The weather that decides shade or sun: the sheets', else the clock's when it has a temperature, else none (the month's). */
  private weatherNow(): { tempC: number; cloud: number } | null {
    if (this.sky) return this.sky;
    const w = this.at == null ? this.weather() : null;
    return w && typeof w.tempC === 'number' ? { tempC: w.tempC, cloud: typeof w.cloud === 'number' ? w.cloud : 0 } : null;
  }

  /** An s tile's sections and head, as the worker decoded them: its meshes made and its people for now. Returns its bytes. */
  add(key: string, tx: number, ty: number, s: Record<string, unknown>, head: { names?: (string | null)[] } | null): number {
    const t = readSTile(s, head, tx, ty); let n = 0, rugs = 0;
    for (let i = 0; i < t.n; i++) { const g = t.k[i * 4] & 7; n += g; if (t.k[i * 4 + 3] & 1) rugs++; }
    const people = buffers(n, ['iP', 'iA', 'iB'], [FIG, QUAD, QUAD]), rb = buffers(rugs, ['iP', 'iA'], [QUAD]);
    const mk = (g: THREE.InstancedBufferGeometry, m: THREE.ShaderMaterial, order: number) => { const o = new T.Mesh(g, m); o.position.set(t.cx, 0, t.cz); o.renderOrder = order; o.visible = false; o.matrixAutoUpdate = false; o.updateMatrix(); o.frustumCulled = true; this.group.add(o); o.updateMatrixWorld(true); return o; };
    const meshes = { fig: mk(people.geos[0], M.fig, 8), mark: mk(people.geos[1], M.mark, 8), shadow: mk(people.geos[2], M.shadow, 3), rug: mk(rb.geos[0], M.rug, 2) };
    const tile: Tile = { key, t, meshes, people, rugs: rb, shown: 0, rugsShown: 0, at: new Float32Array(n * 3), park: new Uint8Array(n), shade: new Uint8Array(n), now: [], seen: -1, vis: false, near: Infinity, bytes: (n * 12 + rugs * 8) * 4 + t.n * 12 };
    this.tiles.set(key, tile); if (this.m) this.write(tile, this.m); return tile.bytes;
  }
  drop(key: string) {
    const t = this.tiles.get(key); if (!t) return; this.tiles.delete(key);
    for (const o of Object.values(t.meshes)) { this.group.remove(o); o.geometry.dispose(); }
  }
  /** City says an s tile is wanted this frame: whether it is in view and how far its nearest point is from the eye. */
  see(key: string, frame: number, vis: boolean, near: number) { const t = this.tiles.get(key); if (t) { t.seen = frame; t.vis = vis; t.near = near; } }

  /** A tile's people for the moment m, into its buffers. */
  private write(t: Tile, m: RestMoment) {
    const { people, rugs, now } = tileNow(t.t, this.file, m, this.kids, this.ground), [P, A, B] = t.people.a, [RP, RA] = t.rugs.a; t.now = now;
    const n = Math.min(people.length, P.length / 4), cx = t.t.cx, cz = t.t.cz;
    for (let i = 0; i < n; i++) {
      const p = people[i], o = i * 4;
      P[o] = p.x - cx; P[o + 1] = p.y; P[o + 2] = p.z - cz; P[o + 3] = p.a;
      A[o] = p.pose; A[o + 1] = p.tall; A[o + 2] = p.h1; A[o + 3] = p.h2;
      B[o] = p.h3; B[o + 1] = (p.h1 * 7.31) % 1; B[o + 2] = p.kind; B[o + 3] = p.lamp;
      t.at[i * 3] = p.x; t.at[i * 3 + 1] = p.y + 0.2 * p.tall; t.at[i * 3 + 2] = p.z; t.park[i] = p.park; t.shade[i] = p.shade ? 1 : 0;
    }
    const r = Math.min(rugs.length, RP.length / 4);
    for (let i = 0; i < r; i++) { const g = rugs[i], o = i * 4; RP[o] = g.x - cx; RP[o + 1] = g.y; RP[o + 2] = g.z - cz; RP[o + 3] = g.a; RA[o] = g.len; RA[o + 1] = g.wid; RA[o + 2] = g.h; RA[o + 3] = g.lamp; }
    t.shown = n; t.rugsShown = r;
    for (const g of t.people.geos) g.instanceCount = n; t.rugs.geos[0].instanceCount = r;
    for (const at of t.people.attrs) { at.clearUpdateRanges(); at.addUpdateRange(0, Math.max(1, n) * 4); at.needsUpdate = true; }
    for (const at of t.rugs.attrs) { at.clearUpdateRanges(); at.addUpdateRange(0, Math.max(1, r) * 4); at.needsUpdate = true; }
  }

  /** Every frame, after City.update: the people for the moment when due, which meshes draw. */
  update(cam: THREE.PerspectiveCamera, frame: number, quality: number, pxScale: number) {
    this.group.visible = this.on; if (!this.on) { this.m = null; return; }
    const clock = this.at ?? this.now(), r = this.reading;
    // the sun's way to a degree and the weather's tenth of a degree: the shade changes with them
    const d = U.uSunDir.value, w = this.weatherNow(), sky = `${Math.round(d.x * 60)},${Math.round(d.y * 60)},${Math.round(d.z * 60)},${w ? `${w.tempC.toFixed(1)},${w.cloud.toFixed(2)}` : ''}`;
    if (!this.m || r !== this.readingSeen || this.kids !== this.kidsSeen || sky !== this.skySeen || Math.abs(clock - this.shownAt) > 60e3) {
      this.readingSeen = r; this.kidsSeen = this.kids; this.skySeen = sky; this.shownAt = clock; this.m = this.moment(clock);
      for (const t of this.tiles.values()) this.write(t, this.m);
    }
    const reach = (300 * quality) / pxScale, far = (2200 * quality) / pxScale, sun = U.uSunDir.value.y > 0.03 && U.uShadowOn.value > 0.5, shadowTo = 3 * U.uFocusDist.value;
    RU.uRest.value.set(reach, far, 1.5, 0);
    for (const t of this.tiles.values()) {
      const want = t.seen === frame && t.vis && t.shown > 0, near = t.near;
      t.meshes.fig.visible = want && near < reach; t.meshes.mark.visible = want && near < far && quality > 0.2;
      t.meshes.shadow.visible = want && sun && near < Math.min(shadowTo, reach * 2); t.meshes.rug.visible = want && t.rugsShown > 0 && near < far;
    }
    void cam;
  }

  /** The person nearest a ray, within a few pixels: their park, never the person. `maxDist` stops at whatever the ray met first. */
  pick(ray: THREE.Ray, mpp: number, maxDist = Infinity): RestHit | null {
    if (!this.on) return null; let best: RestHit | null = null, bd = Infinity; const p = new T.Vector3(), sph = new T.Sphere();
    for (const t of this.tiles.values()) {
      if (!t.vis || !t.shown) continue; sph.center.set(t.t.cx, 40, t.t.cz); sph.radius = 760; if (!ray.intersectsSphere(sph)) continue;
      for (let i = 0; i < t.shown; i++) {
        p.set(t.at[i * 3], t.at[i * 3 + 1], t.at[i * 3 + 2]); const along = p.clone().sub(ray.origin).dot(ray.direction); if (along <= 0 || along > maxDist) continue;
        const d2 = ray.distanceSqToPoint(p), tol = Math.max(0.9, 6 * mpp * (along / Math.max(1, ray.origin.distanceTo(p)))); if (d2 > tol * tol) continue;
        const score = Math.sqrt(d2) / tol + along * 1e-6; if (score < bd) { bd = score; best = { key: t.key, i: t.park[i], dist: along, point: p.clone() }; }
      }
    }
    return best;
  }
  /** The panel's words for park i of tile `key` now (main.ts hands them to the app as a link's). */
  words(key: string, i: number, when: string): RestWords | null {
    const t = this.tiles.get(key), p = t?.t.parks[i]; if (!t || !p) return null; return describePark(p, this.file, this.m ?? this.moment(), when);
  }
  stats() { let shown = 0, places = 0, bytes = 0; for (const t of this.tiles.values()) { shown += t.shown; places += t.t.n; bytes += t.bytes; } return { tiles: this.tiles.size, places, shown, mb: Math.round(bytes / 1e5) / 10 }; }
}
