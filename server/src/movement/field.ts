/** The field: the present against the usual, spread over a coarse grid (docs/ACTIVE_TRAVEL_PLAN.md, part 3, "Field"). Each
 *  source of evidence is a point with a ratio, a trust and a reach; a cell takes the points near it, weighted by trust that
 *  falls with distance. Counters win where they reach: a cell is the counters' where their trust there is at least the
 *  vehicles'. Pure.
 *
 *  - A counter (Melbourne's and Sydney's live counters, through quality.ts `forField`): its count in the hour against the
 *    usual counts.json gives it, trusted fully where it is counted and its count is fresh, less as the count ages.
 *  - A vehicle's fullness (Sydney's buses, Metro and light rail, where stations.json gives a usual): laid on the stop it came to
 *    rest at, trusted at most `VEHICLE_TRUST`: a fuller bus says more people are about the stop it sets down at, which is a
 *    correlation, never a count. */
import { ratioByte, trustByte, type Field } from '../../../shared/movement/shapes.ts';

export interface Point {
  x: number; z: number;
  /** the present against the usual */
  ratio: number;
  /** 0 to 1, before distance */
  trust: number;
  /** metres: the trust falls to e⁻¹ of itself at this distance, and is cut at twice it */
  reach: number;
  from: 1 | 2;
}

/** The grid's cell, metres. */
export const CELL = 250;
/** A field is cut to this many cells a side, as a last guard: `densest` keeps it to the busiest 20 km first. */
export const MAX_SIDE = 100;
/** The field covers the evidence within this of its densest place, metres: the reading goes to every page every 15 s, and a
 *  grid stretched from the city's centre to a counter 40 km out (the City of Casey's) would be mostly empty cells. */
export const RADIUS = 10_000;
/** Vehicles' fullness is trusted at most this, against a counter's one. */
export const VEHICLE_TRUST = 0.4;
/** Below this, a cell is nothing (from 0, trust 0). */
const NOTHING = 1 / 255;

/** The field over the points, or undefined where there are none. */
export function buildField(points: Point[], cell = CELL): Field | undefined {
  const ps = points.filter((p) => p.trust > 0 && p.ratio > 0 && Number.isFinite(p.ratio));
  if (!ps.length) return undefined;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const p of ps) { x0 = Math.min(x0, p.x - 2 * p.reach); z0 = Math.min(z0, p.z - 2 * p.reach); x1 = Math.max(x1, p.x + 2 * p.reach); z1 = Math.max(z1, p.z + 2 * p.reach); }
  x0 = Math.floor(x0 / cell) * cell; z0 = Math.floor(z0 / cell) * cell;
  let w = Math.ceil((x1 - x0) / cell), h = Math.ceil((z1 - z0) / cell);
  if (w > MAX_SIDE) { x0 += Math.floor((w - MAX_SIDE) / 2) * cell; w = MAX_SIDE; }
  if (h > MAX_SIDE) { z0 += Math.floor((h - MAX_SIDE) / 2) * cell; h = MAX_SIDE; }
  // per cell and per source: Π(1 − w) for the trust, Σ w and Σ w·ln r for the ratio
  const keep = [new Float64Array(w * h).fill(1), new Float64Array(w * h).fill(1)], sw = [new Float64Array(w * h), new Float64Array(w * h)], sl = [new Float64Array(w * h), new Float64Array(w * h)];
  for (const p of ps) {
    const k = p.from - 1, lr = Math.log(p.ratio), r2 = 2 * p.reach;
    const i0 = Math.max(0, Math.floor((p.x - r2 - x0) / cell)), i1 = Math.min(w - 1, Math.floor((p.x + r2 - x0) / cell));
    const j0 = Math.max(0, Math.floor((p.z - r2 - z0) / cell)), j1 = Math.min(h - 1, Math.floor((p.z + r2 - z0) / cell));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const d = Math.hypot(x0 + (i + 0.5) * cell - p.x, z0 + (j + 0.5) * cell - p.z); if (d > r2) continue;
      const wt = p.trust * Math.exp(-((d / p.reach) ** 2)), c = j * w + i;
      keep[k][c] *= 1 - Math.min(0.999, wt); sw[k][c] += wt; sl[k][c] += wt * lr;
    }
  }
  const ratio = new Uint8Array(w * h), trust = new Uint8Array(w * h), from = new Uint8Array(w * h);
  for (let c = 0; c < w * h; c++) {
    const tc = 1 - keep[0][c], tv = VEHICLE_TRUST * (1 - keep[1][c]), k = tc >= tv ? 0 : 1, t = k ? tv : tc;
    if (t < NOTHING || !sw[k][c]) { ratio[c] = 128; continue; }
    ratio[c] = ratioByte(Math.exp(sl[k][c] / sw[k][c])); trust[c] = trustByte(t); from[c] = k + 1;
  }
  const b64 = (a: Uint8Array) => Buffer.from(a).toString('base64');
  return { x0, z0, cell, w, h, ratio: b64(ratio), trust: b64(trust), from: b64(from) };
}

/** How far a counter's trust reaches, metres, by mode: a walking counter speaks for its street and the streets beside it, a
 *  riding counter for the route it lies on. */
export const COUNTER_REACH = { walk: 300, ride: 700 } as const;
/** A count is of an hour, timed from its start (the adapters' entity t), and is published after the hour ends: it keeps full trust for
 *  two hours from its start, and loses half each `COUNT_HALF` after. */
export const COUNT_FRESH = 2 * 3600e3, COUNT_HALF = 3600e3;
/** Added to a count and its usual alike, so that a quiet counter's few people cannot bend the field: 3 against a usual of 1 is
 *  (3 + 10) / (1 + 10), not 3. */
export const SHRINK = 10;

export const ageTrust = (age: number) => (age <= COUNT_FRESH ? 1 : 0.5 ** ((age - COUNT_FRESH) / COUNT_HALF));
export const counterRatio = (count: number, usual: number) => (count + SHRINK) / (usual + SHRINK);

/** A vehicle's fullness reaches this far round the stop it set down at, metres, and keeps its trust this long, ms, losing half
 *  each `VEHICLE_HALF` after. */
export const VEHICLE_REACH = 300, VEHICLE_FRESH = 10 * 60e3, VEHICLE_HALF = 15 * 60e3;
export const vehicleAgeTrust = (age: number) => (age <= VEHICLE_FRESH ? 1 : 0.5 ** ((age - VEHICLE_FRESH) / VEHICLE_HALF));

/** The points within RADIUS of the place where the most trust gathers (found on a 2 km lattice), and how many lie beyond. */
export function densest(points: Point[], radius = RADIUS): { kept: Point[]; left: Point[] } {
  if (!points.length) return { kept: [], left: [] };
  const B = 2000, R = Math.ceil(radius / B), sum = new Map<string, number>();
  for (const p of points) { const k = `${Math.floor(p.x / B)},${Math.floor(p.z / B)}`; sum.set(k, (sum.get(k) ?? 0) + p.trust); }
  let best = '', most = -1;
  for (const k of sum.keys()) {
    const [i, j] = k.split(',').map(Number); let t = 0;
    for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) if (a * a + b * b <= R * R) t += sum.get(`${i + a},${j + b}`) ?? 0;
    if (t > most) { most = t; best = k; }
  }
  const [bi, bj] = best.split(',').map(Number), cx = (bi + 0.5) * B, cz = (bj + 0.5) * B, kept: Point[] = [], left: Point[] = [];
  for (const p of points) (Math.hypot(p.x - cx, p.z - cz) <= radius ? kept : left).push(p);
  return { kept, left };
}
