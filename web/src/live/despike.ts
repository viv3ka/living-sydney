/** A route's shape from a timetable sometimes steps aside at one point and back at the next, a few metres out and back over a
 *  few tens of metres: drawn through a station's or a stop's point, not along the track or the road. No track does that,
 *  and a train drawn along it broke apart at the step, a car turned across it apart from the cars either side (Metro at Martin
 *  Place, 7 m out over 24 m). despike drops each such point: one that turns sharply against the turns at the points either
 *  side of it, standing more than MIN metres off the line between them, which is shorter than CHORD metres. A corner, where
 *  each point turns the same way, is kept, however tight (a tram's at a street corner). Points are `stride` numbers apiece,
 *  x and z first. */
const MIN = 1.5, MAX = 30, CHORD = 120, SHARP = 0.35;
/** The points of a track despike keeps, by their place in it; null if it keeps them all. */
export function spikeless(p: Float32Array, stride = 4): number[] | null {
  let idx = Array.from({ length: p.length / stride }, (_, i) => i), dropped = false;
  // a spike bends its neighbours' turns too, so each pass drops only the sharpest of neighbouring spikes, then looks again
  for (let pass = 0; pass < 6; pass++) {
    const n = idx.length; if (n < 4) break;
    const x = (i: number) => p[idx[i] * stride], z = (i: number) => p[idx[i] * stride + 1];
    const turn = (i: number) => { if (i < 1 || i > n - 2) return 0; const a = Math.atan2(x(i) - x(i - 1), z(i) - z(i - 1)), b = Math.atan2(x(i + 1) - x(i), z(i + 1) - z(i)); return ((b - a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; };
    const sharp = new Float32Array(n);
    for (let i = 1; i < n - 1; i++) {
      const t = turn(i), a = turn(i - 1), b = turn(i + 1), cx = x(i + 1) - x(i - 1), cz = z(i + 1) - z(i - 1), chord = Math.hypot(cx, cz);
      const off = chord > 0 ? Math.abs((x(i) - x(i - 1)) * cz - (z(i) - z(i - 1)) * cx) / chord : Infinity;
      if (Math.abs(t) > SHARP && Math.sign(a) !== Math.sign(t) && Math.sign(b) !== Math.sign(t) && chord < CHORD && off > MIN && off < MAX) sharp[i] = Math.abs(t);
    }
    const keep = idx.filter((_, i) => !sharp[i] || sharp[i] < sharp[i - 1] || sharp[i] <= sharp[i + 1]);
    if (keep.length === n) break;
    idx = keep; dropped = true;
  }
  return dropped ? idx : null;
}
/** The points of `p` at `keep`, `stride` numbers apiece. */
export function pick(p: Float32Array, keep: number[], stride = 4): Float32Array { const out = new Float32Array(keep.length * stride); keep.forEach((i, k) => out.set(p.subarray(i * stride, i * stride + stride), k * stride)); return out; }
export function despike(p: Float32Array, stride = 4): Float32Array { const k = spikeless(p, stride); return k ? pick(p, k, stride) : p; }

/** A bus route's line with each corner rounded, and for each of its points the distance along the line it came from that it
 *  stands for (to carry values given per point, such as shapes.json's kerb). A timetable's shape turns at a point, and a bus
 *  drawn along it swung straight across the junction there, its body a chord of the turn, so each corner turning more than
 *  10° becomes a curve (a quadratic one, close to an arc) of radius up to R metres, less where a leg is short: it starts and
 *  ends no further from the corner than 45% of either leg. Heights are carried where both ends have one; -1 (on the ground)
 *  where either has none. */
export function rounded(p: Float32Array, R = 14, stride = 4): { p: Float32Array; at: Float32Array } {
  const n = p.length / stride, s = new Float32Array(n); for (let i = 1; i < n; i++) s[i] = s[i - 1] + Math.hypot(p[i * stride] - p[i * stride - stride], p[i * stride + 1] - p[i * stride - stride + 1]);
  const out: number[] = [], at: number[] = [], put = (x: number, z: number, y: number, u: number, a: number) => { out.push(x, z, y, u); for (let k = 4; k < stride; k++) out.push(0); at.push(a); };
  const V = (i: number, k: number) => p[i * stride + k];
  put(V(0, 0), V(0, 1), V(0, 2), V(0, 3), 0);
  for (let i = 1; i < n - 1; i++) {
    const ax = V(i, 0) - V(i - 1, 0), az = V(i, 1) - V(i - 1, 1), bx = V(i + 1, 0) - V(i, 0), bz = V(i + 1, 1) - V(i, 1), la = Math.hypot(ax, az), lb = Math.hypot(bx, bz);
    const th = la > 0.5 && lb > 0.5 ? Math.acos(Math.max(-1, Math.min(1, (ax * bx + az * bz) / (la * lb)))) : 0;
    if (th < 0.17 || th > 2.8) { put(V(i, 0), V(i, 1), V(i, 2), V(i, 3), s[i]); continue; }
    const T = Math.min(R * Math.tan(th / 2), 0.45 * la, 0.45 * lb), sx = V(i, 0) - (ax / la) * T, sz = V(i, 1) - (az / la) * T, ex = V(i, 0) + (bx / lb) * T, ez = V(i, 1) + (bz / lb) * T;
    const y0 = V(i - 1, 2), y1 = V(i, 2), y2 = V(i + 1, 2), ground = y0 === -1 || y1 === -1 || y2 === -1, ys = ground ? -1 : y1 + ((y0 - y1) * T) / la, ye = ground ? -1 : y1 + ((y2 - y1) * T) / lb;
    const m = Math.max(2, Math.ceil(th / 0.15));
    for (let k = 0; k <= m; k++) {
      const t = k / m, a = (1 - t) * (1 - t), b = 2 * (1 - t) * t, c = t * t;
      put(a * sx + b * V(i, 0) + c * ex, a * sz + b * V(i, 1) + c * ez, ground ? -1 : a * ys + b * y1 + c * ye, V(i, 3), s[i] - T + 2 * T * t);
    }
  }
  put(V(n - 1, 0), V(n - 1, 1), V(n - 1, 2), V(n - 1, 3), s[n - 1]);
  return { p: Float32Array.from(out), at: Float32Array.from(at) };
}
/** Values given at each point of a line, read at distances along it (rounded()'s `at`). */
export function along(p: Float32Array, v: ArrayLike<number>, at: Float32Array, stride = 4): Float32Array {
  const n = p.length / stride, s = new Float32Array(n); for (let i = 1; i < n; i++) s[i] = s[i - 1] + Math.hypot(p[i * stride] - p[i * stride - stride], p[i * stride + 1] - p[i * stride - stride + 1]);
  const out = new Float32Array(at.length); let j = 0;
  for (let k = 0; k < at.length; k++) { const q = at[k]; while (j < n - 2 && s[j + 1] < q) j++; const L = s[j + 1] - s[j] || 1, t = Math.max(0, Math.min(1, (q - s[j]) / L)); out[k] = v[j] + (v[j + 1] - v[j]) * t; }
  return out;
}
