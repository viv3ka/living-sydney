/**
 * The walls about someone standing in the street (camera.ts `street`), so that they walk along them and not through. A near tile's
 * building triangles, found by where they lie, each cut by the level plane at a walker's waist: what is left is the wall on the
 * ground plan, whatever the building's form, and an arch or an awning overhead leaves nothing.
 */
import { Ray, Triangle, Vector3 } from 'three';

const CELL = 128; // sixteenths of a metre, the tiles' unit: 8 m
/** How near the eye comes to a wall, in metres: the picture's near plane, out to its corners, stays clear of it. */
export const BERTH = 0.75;
/** How long a step is tried at once: less than BERTH, so that no step crosses a wall. */
const STEP = 0.3;
/** How high a ledge is stepped up onto, in metres: a stair's riser, or a tall one's. */
export const RISER = 0.4;
/** The steepest thing stood on, as its rise over its run: about 40 degrees. */
const STEEP = 0.85;
export class WallIndex {
  private x0 = 0; private z0 = 0; private w = 0; private h = 0; private start = new Int32Array(1); private list = new Int32Array(0);
  /** p: x, height, z in sixteenths of a metre from the tile's centre (cx, cz), and a fourth; i: triangles */
  constructor(private p: Int16Array, private i: Uint16Array | Uint32Array, readonly cx: number, readonly cz: number) {
    const keep: number[] = []; let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (let k = 0; k + 2 < i.length; k += 3) {
      const a = i[k] * 4, b = i[k + 1] * 4, c = i[k + 2] * 4; keep.push(k); for (const v of [a, b, c]) { if (p[v] < x0) x0 = p[v]; if (p[v] > x1) x1 = p[v]; if (p[v + 2] < z0) z0 = p[v + 2]; if (p[v + 2] > z1) z1 = p[v + 2]; }
    }
    if (!keep.length) return; this.x0 = x0; this.z0 = z0; this.w = Math.floor((x1 - x0) / CELL) + 1; this.h = Math.floor((z1 - z0) / CELL) + 1; const cnt = new Int32Array(this.w * this.h + 1);
    const each = (f: (cell: number, k: number) => void) => { for (const k of keep) {
      const a = i[k] * 4, b = i[k + 1] * 4, c = i[k + 2] * 4, q0 = Math.floor((Math.min(p[a], p[b], p[c]) - x0) / CELL), q1 = Math.floor((Math.max(p[a], p[b], p[c]) - x0) / CELL), r0 = Math.floor((Math.min(p[a + 2], p[b + 2], p[c + 2]) - z0) / CELL), r1 = Math.floor((Math.max(p[a + 2], p[b + 2], p[c + 2]) - z0) / CELL);
      for (let r = r0; r <= r1; r++) for (let q = q0; q <= q1; q++) f(r * this.w + q, k);
    } };
    each((c) => cnt[c + 1]++); for (let c = 0; c < cnt.length - 1; c++) cnt[c + 1] += cnt[c]; const at = cnt.slice(), list = new Int32Array(cnt[cnt.length - 1]); each((c, k) => { list[at[c]++] = k; }); this.start = cnt; this.list = list;
  }
  /** Whether the point lies on one of these triangles, give or take r metres: on a building, and not merely within the box about it. */
  on(x: number, y: number, z: number, r: number): boolean {
    const P = this.p, I = this.i, lx = (x - this.cx) * 16, ly = y * 16, lz = (z - this.cz) * 16, R = r * 16, tri = new Triangle(), at = new Vector3(lx, ly, lz), near = new Vector3();
    const q0 = Math.max(0, Math.floor((lx - R - this.x0) / CELL)), q1 = Math.min(this.w - 1, Math.floor((lx + R - this.x0) / CELL)), r0 = Math.max(0, Math.floor((lz - R - this.z0) / CELL)), r1 = Math.min(this.h - 1, Math.floor((lz + R - this.z0) / CELL));
    for (let n = r0; n <= r1; n++) for (let q = q0; q <= q1; q++) for (let j = this.start[n * this.w + q]; j < this.start[n * this.w + q + 1]; j++) {
      const k = this.list[j], a = I[k] * 4, b = I[k + 1] * 4, c = I[k + 2] * 4; if (Math.min(P[a + 1], P[b + 1], P[c + 1]) > ly + R || Math.max(P[a + 1], P[b + 1], P[c + 1]) < ly - R) continue;
      tri.a.set(P[a], P[a + 1], P[a + 2]); tri.b.set(P[b], P[b + 1], P[b + 2]); tri.c.set(P[c], P[c + 1], P[c + 2]); if (tri.closestPointToPoint(at, near).distanceToSquared(at) < R * R) return true;
    }
    return false;
  }
  /** The first triangle a ray meets within `far` metres: how far along, and which way it faces. The direction is of unit length. */
  ray(o: Vector3, d: Vector3, far: number): { d: number; n: Vector3 } | null {
    const P = this.p, I = this.i, ox = (o.x - this.cx) * 16, oy = o.y * 16, oz = (o.z - this.cz) * 16, seen = new Set<number>(), R = new Ray(new Vector3(ox, oy, oz), d), a = new Vector3(), b = new Vector3(), c = new Vector3(), at = new Vector3(); let best = far * 16, hit = -1;
    const flat = Math.hypot(d.x, d.z), step = CELL / 8 / Math.max(flat, 1e-3); let was = -1;
    for (let t = 0; t <= best + step; t += step) {
      const q = Math.floor((ox + d.x * t - this.x0) / CELL), r = Math.floor((oz + d.z * t - this.z0) / CELL), cell = r * this.w + q; if (q < 0 || r < 0 || q >= this.w || r >= this.h || cell === was) continue; was = cell;
      for (let j = this.start[cell]; j < this.start[cell + 1]; j++) { const k = this.list[j]; if (seen.has(k)) continue; seen.add(k); const e = I[k] * 4, f = I[k + 1] * 4, g = I[k + 2] * 4; if (!R.intersectTriangle(a.set(P[e], P[e + 1], P[e + 2]), b.set(P[f], P[f + 1], P[f + 2]), c.set(P[g], P[g + 1], P[g + 2]), false, at)) continue; const l = at.distanceTo(R.origin); if (l < best) { best = l; hit = k; } }
    }
    if (hit < 0) return null; const e = I[hit] * 4, f = I[hit + 1] * 4, g = I[hit + 2] * 4; a.set(P[e], P[e + 1], P[e + 2]); b.set(P[f], P[f + 1], P[f + 2]).sub(a); c.set(P[g], P[g + 1], P[g + 2]).sub(a); return { d: best / 16, n: b.cross(c).normalize() };
  }
  /** Whether anything is overhead at (x, z), above the height y: a roof, if one is indoors. */
  covered(x: number, z: number, y: number): boolean {
    const P = this.p, I = this.i, lx = (x - this.cx) * 16, lz = (z - this.cz) * 16, q = Math.floor((lx - this.x0) / CELL), r = Math.floor((lz - this.z0) / CELL); if (q < 0 || r < 0 || q >= this.w || r >= this.h) return false;
    for (let j = this.start[r * this.w + q]; j < this.start[r * this.w + q + 1]; j++) {
      const k = this.list[j], a = I[k] * 4, b = I[k + 1] * 4, c = I[k + 2] * 4, D = (P[b + 2] - P[c + 2]) * (P[a] - P[c]) + (P[c] - P[b]) * (P[a + 2] - P[c + 2]); if (!D) continue;
      const u = ((P[b + 2] - P[c + 2]) * (lx - P[c]) + (P[c] - P[b]) * (lz - P[c + 2])) / D, v = ((P[c + 2] - P[a + 2]) * (lx - P[c]) + (P[a] - P[c]) * (lz - P[c + 2])) / D; if (u >= 0 && v >= 0 && u + v <= 1 && u * P[a + 1] + v * P[b + 1] + (1 - u - v) * P[c + 1] > y * 16) return true;
    }
    return false;
  }
  /** The highest thing to stand on at (x, z) that is no higher than y: a stair's tread, a landing, a podium's top, but not a slope too steep for feet; null if there is none. */
  top(x: number, z: number, y: number): number | null {
    const P = this.p, I = this.i, lx = (x - this.cx) * 16, lz = (z - this.cz) * 16, q = Math.floor((lx - this.x0) / CELL), r = Math.floor((lz - this.z0) / CELL); if (q < 0 || r < 0 || q >= this.w || r >= this.h) return null;
    let best = -Infinity; for (let j = this.start[r * this.w + q]; j < this.start[r * this.w + q + 1]; j++) {
      const k = this.list[j], a = I[k] * 4, b = I[k + 1] * 4, c = I[k + 2] * 4, D = (P[b + 2] - P[c + 2]) * (P[a] - P[c]) + (P[c] - P[b]) * (P[a + 2] - P[c + 2]); if (!D) continue;
      const u = ((P[b + 2] - P[c + 2]) * (lx - P[c]) + (P[c] - P[b]) * (lz - P[c + 2])) / D, v = ((P[c + 2] - P[a + 2]) * (lx - P[c]) + (P[a] - P[c]) * (lz - P[c + 2])) / D; if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6) continue;
      const at = u * P[a + 1] + v * P[b + 1] + (1 - u - v) * P[c + 1]; if (at <= best || at > y * 16) continue;
      // D is twice the area on the plan; the other two parts of the cross product are the slope's
      const e = P[b] - P[a], f = P[b + 1] - P[a + 1], g = P[b + 2] - P[a + 2], l = P[c] - P[a], m = P[c + 1] - P[a + 1], n = P[c + 2] - P[a + 2]; if (Math.hypot(f * n - g * m, e * m - f * l) > Math.abs(D) * STEEP) continue; best = at;
    }
    return best > -Infinity ? best / 16 : null;
  }
  /** The nearest wall at height y within r metres of (x, z): how far, and the point on it; null if there is none. */
  nearest(x: number, z: number, y: number, r: number): { d: number; x: number; z: number } | null {
    const P = this.p, I = this.i, lx = (x - this.cx) * 16, lz = (z - this.cz) * 16, ly = y * 16, R = r * 16; let best = R * R, bx = 0, bz = 0, hit = false;
    const q0 = Math.max(0, Math.floor((lx - R - this.x0) / CELL)), q1 = Math.min(this.w - 1, Math.floor((lx + R - this.x0) / CELL)), r0 = Math.max(0, Math.floor((lz - R - this.z0) / CELL)), r1 = Math.min(this.h - 1, Math.floor((lz + R - this.z0) / CELL));
    for (let n = r0; n <= r1; n++) for (let q = q0; q <= q1; q++) for (let j = this.start[n * this.w + q]; j < this.start[n * this.w + q + 1]; j++) {
      // the two points where the triangle's sides cross the plane
      const k = this.list[j]; let ax = 0, az = 0, ex = 0, ez = 0, got = 0;
      for (let s = 0; s < 3 && got < 2; s++) { const a = I[k + s] * 4, b = I[k + ((s + 1) % 3)] * 4, ya = P[a + 1] - ly, yb = P[b + 1] - ly; if (ya > 0 === yb > 0) continue; const t = ya / (ya - yb), cx = P[a] + (P[b] - P[a]) * t, cz = P[a + 2] + (P[b + 2] - P[a + 2]) * t; if (got++) { ex = cx; ez = cz; } else { ax = cx; az = cz; } }
      if (got < 2) continue; const dx = ex - ax, dz = ez - az, l = dx * dx + dz * dz, t = l ? Math.min(1, Math.max(0, ((lx - ax) * dx + (lz - az) * dz) / l)) : 0, cx = ax + dx * t, cz = az + dz * t, d = (lx - cx) ** 2 + (lz - cz) ** 2;
      if (d < best) { best = d; bx = cx; bz = cz; hit = true; }
    }
    return hit ? { d: Math.sqrt(best) / 16, x: this.cx + bx / 16, z: this.cz + bz / 16 } : null;
  }
}
/** How far one sees along a bearing before a wall, in metres, and `far` at most; y is the height they are cut at. */
export function sight(walls: readonly WallIndex[], x: number, z: number, az: number, y: number, far = 120): number {
  const a = (az * Math.PI) / 180, dx = Math.sin(a), dz = -Math.cos(a); for (let d = 0; d < far; ) { let least = 8; for (const w of walls) { const h = w.nearest(x + dx * d, z + dz * d, y, least); if (h) least = h.d; } if (least < 0.15) return d; d += least; }
  return far;
}
/** The bearing to look along on arriving: the one wanted, unless a wall is close ahead; then the most open, and of those alike the nearest to it. */
export function outlook(see: (az: number) => number, want: number): number {
  const score = (off: number) => see(want + off) * (1 - Math.abs(off) / 400); if (see(want) >= 25) return want; let best = 0, most = score(0); for (let k = 1; k <= 12; k++) for (const off of k === 12 ? [180] : [k * 15, -k * 15]) { const s = score(off); if (s > most * 1.05) { most = s; best = off; } }
  return want + best;
}
/** Where a walk from (x0, z0) bound for (x1, z1) gets to among these walls, sliding along them; y is the height they are cut at. */
export function walk(walls: readonly WallIndex[], x0: number, z0: number, x1: number, z1: number, y: number): [number, number] {
  const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, z1 - z0) / STEP)), sx = (x1 - x0) / n, sz = (z1 - z0) / n; let x = x0, z = z0;
  const nearest = (px: number, pz: number) => { let b: { d: number; x: number; z: number } | null = null; for (const w of walls) { const h = w.nearest(px, pz, y, b ? b.d : BERTH); if (h) b = h; } return b; };
  const clear = (px: number, pz: number): [number, number, boolean] => {
    for (let k = 0; k < 5; k++) { const h = nearest(px, pz); if (!h || h.d > BERTH - 0.01) return [px, pz, true]; if (h.d < 1e-4) return [px, pz, false]; const out = (BERTH - h.d) / h.d; px += (px - h.x) * out; pz += (pz - h.z) * out; }
    const h = nearest(px, pz); return [px, pz, !h || h.d > BERTH - 0.1];
  };
  for (let k = 0; k < n; k++) { const [qx, qz, free] = clear(x + sx, z + sz); if (!free && !nearest(x, z)) break; x = qx; z = qz; } // no way on; but whoever stands too near a wall to begin with may always leave it
  return [x, z];
}
