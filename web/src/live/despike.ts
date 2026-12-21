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
