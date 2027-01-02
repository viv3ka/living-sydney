/**
 * Tiles made ready to draw, in the tile worker. A tile is drawn whole or not at all, and that is dear for two kinds. A few near ones
 * hold hand-built landmarks, up to 1.3 million triangles to the square kilometre, each drawn for the picture, the shadow map and the water's
 * mirror. And a far tile, 4 km across, lies under the near ones, its shader throwing away what they cover. Such a tile's triangles are
 * put in order here so that each run of them is one chunk, a compact piece of it, which can be left out of each picture by itself (runs.ts).
 * Within a chunk they keep the order the bake gave them, by which faces in one plane are settled.
 *
 * Unless ?perf=detail:0, the chunks of landmarks also have reduced meshes (`reduce`), to be drawn from further back: the same vertices under
 * fewer triangles, each level's surface within so many metres of the true one. A level's chunks lie one after another, so that a tile far off is one draw.
 */
import { splitClear } from './glass.ts';
import { lotsOf, type Lots } from './lots.ts';
import { simplify } from './simplify.ts';
import { markTall } from './tall.ts';

type Index = Uint16Array | Uint32Array;
/** A chunk: its run of the index, and a ball round it in metres from the tile's centre, heights above the sea. */
export interface Chunk { from: number; count: number; x: number; y: number; z: number; r: number }
export interface Laid { solid: Index; clear: Index | null; /** null for a tile drawn whole */ chunks: Chunk[] | null; lots?: Lots }
/** The reduced meshes of a tile: their triangles, and where part c's begin at level l, runs[l * parts + c], up to where the next begins. */
export interface Reduced { index: Index; runs: Uint32Array }
/** A tile of fewer triangles than this is drawn whole; one of more is parted until a part has no more than PART, or is under SMALL metres across. */
export const HEAVY = 60_000, PART = 40_000, SMALL = 40;
/** How far in metres each level's surface may lie from the true one. */
export const ERRORS = [0.2, 0.4, 0.8, 1.6];
/** A middle tile is drawn from where a pixel is a metre and more, and its first levels are left empty: this is the first it has. */
export const MIDDLE = 1;

/** The level to draw where an error of `size` metres cannot be seen: an index into ERRORS, or -1 for the full mesh. */
export function levelFor(size: number): number { let l = -1; while (l + 1 < ERRORS.length && ERRORS[l + 1] <= size) l++; return l; }

/** Parts the triangles of `idx` (p: x, height, z in sixteenths of a metre, and a fourth), in place. Null if there are too few to be worth it. */
export function chunksOf(p: Int16Array, idx: Index): Chunk[] | null {
  const T = idx.length / 3, n = p.length / 4; if (T < HEAVY) return null;
  // the solids: triangles that share corners
  const up = new Uint32Array(n); for (let i = 0; i < n; i++) up[i] = i;
  const find = (v: number) => { while (up[v] !== v) { up[v] = up[up[v]]; v = up[v]; } return v; };
  for (let k = 0; k < idx.length; k += 3) { const q = find(idx[k]), r = find(idx[k + 1]), s = find(idx[k + 2]); up[q] = up[r] = up[s] = Math.min(q, r, s); }
  const id = new Int32Array(n).fill(-1), own = new Uint32Array(T); let many = 0;
  for (let t = 0; t < T; t++) { const root = find(idx[t * 3]); let s = id[root]; if (s < 0) s = id[root] = many++; own[t] = s; }
  const tris = new Uint32Array(many), box = new Float64Array(many * 6); for (let s = 0; s < many; s++) { box.fill(Infinity, s * 6, s * 6 + 3); box.fill(-Infinity, s * 6 + 3, s * 6 + 6); } for (let t = 0; t < T; t++) tris[own[t]]++;
  for (let v = 0; v < n; v++) { const s = id[find(v)] * 6; if (s < 0) continue; const o = v * 4; for (let j = 0; j < 3; j++) { const w = p[o + j] / 16; if (w < box[s + j]) box[s + j] = w; if (w > box[s + 3 + j]) box[s + 3 + j] = w; } }
  // the tile halved across its longer side, each half having as many triangles as the other, until the parts are small
  const part = new Uint32Array(many), mid = (s: number, j: number) => box[s * 6 + j] + box[s * 6 + 3 + j]; let parts = 0;
  const bins = new Float64Array(256), halve = (list: number[]) => {
    let sum = 0, x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const s of list) { sum += tris[s]; const x = mid(s, 0), z = mid(s, 2); if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    const across = Math.max(x1 - x0, z1 - z0) / 2; if (sum <= PART || across < SMALL || list.length < 2) { for (const s of list) part[s] = parts; parts++; return; }
    // where half the triangles are behind: to one part in 256 of the way, and never at either end, so that neither half is empty
    const j = x1 - x0 > z1 - z0 ? 0 : 2, from = j ? z0 : x0, k = 255.999 / (j ? z1 - z0 : x1 - x0), bin = (s: number) => Math.floor((mid(s, j) - from) * k); bins.fill(0); for (const s of list) bins[bin(s)] += tris[s];
    let cut = 1, half = bins[0]; while (cut < 255 && half < sum / 2) half += bins[cut++]; const a: number[] = [], b: number[] = []; for (const s of list) (bin(s) < cut ? a : b).push(s); halve(a); halve(b);
  };
  halve(Array.from(tris, (_, s) => s));
  // and drawn in the order the bake wrote them, near enough: of two faces in one plane the later is seen
  const mean = new Float64Array(parts), held = new Uint32Array(parts); for (let t = 0; t < T; t++) { const c = part[own[t]]; mean[c] += t; held[c]++; }
  const turn = Array.from(mean, (_, c) => c).sort((q, r) => mean[q] / held[q] - mean[r] / held[r]), place = new Uint32Array(parts); turn.forEach((c, k) => { place[c] = k; }); for (let s = 0; s < part.length; s++) part[s] = place[part[s]];
  for (let t = 0; t < T; t++) own[t] = part[own[t]]; return ordered(p, idx, own, parts);
}

/** Puts the triangles of `idx` in the order of their chunks, `of` for each triangle, and measures those. */
function ordered(p: Int16Array, idx: Index, of: Uint32Array | Uint8Array, n: number): Chunk[] {
  const T = of.length, at = new Uint32Array(n + 1); for (let t = 0; t < T; t++) at[of[t] + 1] += 3; for (let k = 0; k < n; k++) at[k + 1] += at[k];
  const was = idx.slice(), to = at.slice(), B = new Float64Array(n * 6); for (let c = 0; c < n; c++) { B.fill(Infinity, c * 6, c * 6 + 3); B.fill(-Infinity, c * 6 + 3, c * 6 + 6); }
  for (let t = 0; t < T; t++) {
    const c = of[t], b = c * 6; let x0 = B[b], y0 = B[b + 1], z0 = B[b + 2], x1 = B[b + 3], y1 = B[b + 4], z1 = B[b + 5], o = to[c];
    for (let k = t * 3; k < t * 3 + 3; k++) { const v = (idx[o++] = was[k]) * 4, x = p[v], y = p[v + 1], z = p[v + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    to[c] = o; B[b] = x0; B[b + 1] = y0; B[b + 2] = z0; B[b + 3] = x1; B[b + 4] = y1; B[b + 5] = z1;
  }
  for (let k = 0; k < B.length; k++) B[k] /= 16;
  return Array.from({ length: n }, (_, c) => { const o = c * 6, count = at[c + 1] - at[c]; return count ? { from: at[c], count, x: (B[o] + B[o + 3]) / 2, y: (B[o + 1] + B[o + 4]) / 2, z: (B[o + 2] + B[o + 5]) / 2, r: Math.hypot(B[o + 3] - B[o], B[o + 4] - B[o + 1], B[o + 5] - B[o + 2]) / 2 + 2 } : { from: at[c], count, x: 0, y: 0, z: 0, r: 0 }; });
}

/** A far tile of fewer triangles than this is drawn whole. */
export const FAR_HEAVY = 6000;
/** Parts a far tile's triangles by the kilometre they lie in, in place: 16 chunks in the order of the shader's mask (env.ts farMasked), and a last of those that
 *  lie across a line, which no near tile covers wholly. Null if there are too few to be worth it, or, for `layers`
 *  painted one over another in one plane, as the ground's are, if any lies across a line, for its turn among its neighbours would be lost. */
export function kilometres(p: Int16Array, idx: Index, layers = false): Chunk[] | null {
  const T = idx.length / 3; if (T < FAR_HEAVY) return null; const of = new Uint8Array(T);
  // in sixteenths of a metre from the tile's south-west corner; a kilometre is 16,000
  const cell = (a: number, b: number, c: number) => { const lo = Math.min(a, b, c), hi = Math.max(a, b, c), k = Math.min(3, Math.max(0, Math.floor((lo + hi) / 32000))); return (k === 0 || lo >= k * 16000) && (k === 3 || hi <= (k + 1) * 16000) ? k : -1; };
  for (let t = 0; t < T; t++) { const a = idx[t * 3] * 4, b = idx[t * 3 + 1] * 4, c = idx[t * 3 + 2] * 4, i = cell(p[a] + 32000, p[b] + 32000, p[c] + 32000), j = cell(32000 - p[a + 2], 32000 - p[b + 2], 32000 - p[c + 2]); if (layers && (i < 0 || j < 0)) return null; of[t] = i < 0 || j < 0 ? 16 : j * 4 + i; }
  return ordered(p, idx, of, 17);
}

/** All that a near or middle building tile needs doing before it is drawn. `near`: with its lots (lots.ts). */
export function layBuildings(s: { p: Int16Array; a: Uint8Array; info?: Int16Array; hit?: Int16Array }, idx: Index, near: boolean, parted: boolean): Laid {
  markTall(s.p, s.a); const lots = near ? lotsOf(s.p, s.a, s.info, s.hit) : undefined, split = splitClear(s.a, idx), solid = split ? split[0] : idx;
  return { solid, clear: split ? split[1] : null, chunks: parted ? chunksOf(s.p, solid) : null, lots };
}

/** The reduced meshes of a parted tile, a part at a time, so that whoever drives this can see to something else between. */
export function* reduce(p: Int16Array, solid: Index, chunks: Chunk[], first = 0): Generator<void, Reduced> {
  const N = chunks.length, L = ERRORS.length, made: Uint32Array[] = new Array(L * N).fill(new Uint32Array(0)), errors = ERRORS.slice(first);
  for (let c = 0; c < N; c++) { simplify(solid.subarray(chunks[c].from, chunks[c].from + chunks[c].count), p, errors).forEach((m, l) => { made[(first + l) * N + c] = m; }); yield; }
  const runs = new Uint32Array(L * N + 1); made.forEach((m, k) => { runs[k + 1] = runs[k] + m.length; }); const index = new (solid.constructor as Uint32ArrayConstructor)(runs[L * N]); made.forEach((m, k) => index.set(m, runs[k])); return { index, runs };
}
