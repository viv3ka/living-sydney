/** Where the simulated street cars are. The ground shader paints them (ground.ts), each a cell sliding along its lane, and this
 *  works out the same cars for the models drawn near the camera (cars.ts): which cells hold one, where it is, which way it
 *  faces. First the lanes' middles are read from a ground tile's road ribbons (laneLines, in the tile worker), then each frame
 *  the cars on them are placed (placeCars). Nothing here needs three.js. */

/** A ground tile's lane middles. */
export interface LaneLines {
  /** per point: x, y, z in metres from the tile's centre, and metres along the road, rising along each line */ p: Float32Array;
  /** per line, F numbers: first point, points, lane, material, info (as the shader's hash reads it), way (1 or -1), open ends
   *  (1 its start, 2 its end: the tile's edge, where the road goes on), middle x, z and radius */ l: Float32Array;
}
export const F = 10;
type Mesh = [Int16Array, Uint8Array, Uint16Array | Uint32Array];
/** How near the tile's edge (500 m from its centre) a line that stops there may stop, for the road to go on in the next tile:
 *  a ribbon ends square to its road, so an outer lane of one that crosses at a slant stops short. */
const EDGE = 490;

/** The middles of the lanes cars are painted in, as ground.ts lays them out: `across` runs -1 to 1 over a ribbon, so a lane's
 *  middle is where it takes one value, found triangle by triangle and joined through the edges the triangles share. */
export function laneLines(meshes: Mesh[], keepLeft: boolean): LaneLines {
  const P: number[] = [], L: number[] = [];
  for (const [V, A, I] of meshes) {
    const nv = V.length / 4, nodes = new Map<number, number>(), N: number[] = [], link: number[] = [], of: number[] = [];
    const cross = (a: number, b: number, t: number, ln: number) => {
      if (a > b) [a, b] = [b, a]; const key = (a * nv + b) * 16 + ln; let n = nodes.get(key); if (n !== undefined) return n;
      n = of.length / 2; nodes.set(key, n); const u = A[a * 4 + 1] / 127.5 - 1, v = A[b * 4 + 1] / 127.5 - 1, k = (t - u) / (v - u);
      for (let c = 0; c < 4; c++) N.push((V[a * 4 + c] + (V[b * 4 + c] - V[a * 4 + c]) * k) / (c === 3 ? 4 : 16));
      of.push(a, ln); link.push(-1, -1); return n;
    };
    for (let i = 0; i < I.length; i += 3) {
      const a = I[i], m = A[a * 4], w = A[a * 4 + 2] / 4; if (m < 30 || m > 32 || w <= 0.5) continue;
      const n = Math.max(1, A[a * 4 + 3] & 15), lw = (w - (m === 32 ? 2.4 : m === 31 ? 1.6 : 2)) / n; if (lw <= 0) continue;
      for (let ln = 0; ln < n; ln++) {
        const t = ((ln + 0.5 - n / 2) * lw * 2) / w; let e0 = -1, e1 = -1;
        for (let c = 0; c < 3; c++) { const p = I[i + c], q = I[i + ((c + 1) % 3)]; if (A[p * 4 + 1] / 127.5 - 1 >= t !== A[q * 4 + 1] / 127.5 - 1 >= t) { const x = cross(p, q, t, ln); if (e0 < 0) e0 = x; else e1 = x; } }
        if (e1 < 0 || e0 === e1) continue;
        // a round end's triangles are all at one distance along, and one whose distance starts again part way says nothing either
        const d = Math.hypot(N[e1 * 4] - N[e0 * 4], N[e1 * 4 + 2] - N[e0 * 4 + 2]), s = Math.abs(N[e1 * 4 + 3] - N[e0 * 4 + 3]); if (d > 0.6 && (s < d * 0.4 || s > d * 2.5 + 1)) continue;
        if (link[e0 * 2 + 1] >= 0 || link[e1 * 2 + 1] >= 0) continue;
        link[e0 * 2 + (link[e0 * 2] < 0 ? 0 : 1)] = e1; link[e1 * 2 + (link[e1 * 2] < 0 ? 0 : 1)] = e0;
      }
    }
    const seen = new Uint8Array(of.length / 2);
    for (let i = 0; i < seen.length; i++) {
      if (seen[i] || link[i * 2] < 0 || link[i * 2 + 1] >= 0) continue;
      let c: number[] = []; for (let n = i, from = -1; n >= 0 && !seen[n]; ) { seen[n] = 1; c.push(n); const x = link[n * 2] === from ? link[n * 2 + 1] : link[n * 2]; from = n; n = x; }
      if (N[c[c.length - 1] * 4 + 3] < N[c[0] * 4 + 3]) c.reverse();
      c = c.filter((n, k) => !k || N[n * 4 + 3] > N[c[k - 1] * 4 + 3]); if (c.length < 2 || N[c[c.length - 1] * 4 + 3] - N[c[0] * 4 + 3] < 4) continue;
      const v = of[i * 2], ln = of[i * 2 + 1], info = A[v * 4 + 3], n = Math.max(1, info & 15), way = info & 16 || ln >= n * 0.5 !== keepLeft ? 1 : -1;
      const start = P.length / 4; let last = 0; const put = (k: number) => { const o = c[k] * 4; P.push(N[o], N[o + 1], N[o + 2], N[o + 3]); last = k; };
      // points on a straight between two others are left out
      put(0); for (let k = 1; k < c.length - 1; k++) { const a = c[last] * 4, b = c[k + 1] * 4; let keep = k - last > 40; for (let j = last + 1; j <= k && !keep; j++) { const q = c[j] * 4, f = (N[q + 3] - N[a + 3]) / (N[b + 3] - N[a + 3]); for (let d = 0; d < 3; d++) if (Math.abs(N[a + d] + (N[b + d] - N[a + d]) * f - N[q + d]) > 0.08) keep = true; } if (keep) put(k); } put(c.length - 1);
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (let o = start * 4; o < P.length; o += 4) { x0 = Math.min(x0, P[o]); x1 = Math.max(x1, P[o]); z0 = Math.min(z0, P[o + 2]); z1 = Math.max(z1, P[o + 2]); }
      const edge = (o: number) => Math.max(Math.abs(P[o]), Math.abs(P[o + 2])) > EDGE;
      L.push(start, P.length / 4 - start, ln, A[v * 4], info & 63, way, (edge(start * 4) ? 1 : 0) | (edge(P.length - 4) ? 2 : 0), (x0 + x1) / 2, (z0 + z1) / 2, Math.hypot(x1 - x0, z1 - z0) / 2);
    }
  }
  return { p: Float32Array.from(P), l: Float32Array.from(L) };
}

// env.ts's h11 and h21, rounded to a float at each step as the GPU does, so that the same cells hold a car
const f = Math.fround, fract = (x: number) => f(x - Math.floor(x));
export function h11(p: number): number { p = fract(f(f(p) * f(0.1031))); p = f(p * f(p + f(33.33))); p = f(p * f(p + p)); return fract(p); }
export function h21(x: number, y: number): number {
  const K = f(0.1031), a = fract(f(f(x) * K)), b = fract(f(f(y) * K)), d = f(f(f(a * f(b + f(33.33))) + f(b * f(a + f(33.33)))) + f(a * f(a + f(33.33))));
  return fract(f(f(f(a + d) + f(b + d)) * f(a + d)));
}

/** One car: its middle on the road, which way it faces (a unit vector), whether it is a truck, how much of it to draw,
 *  0 to 1, and how far its brake lights are on, 0 to 1. */
export interface PlacedCar { x: number; y: number; z: number; dx: number; dy: number; dz: number; truck: boolean; k: number; brake: number }
const C: PlacedCar = { x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0, truck: false, k: 0, brake: 0 };
/** Half a car's length and a truck's, as ground.ts paints them. */
export const HALF = [2.2, 4.6];
/** Metres before a road's end (a junction, mostly) over which a car fades. */
const FADE = 10;
/** Metres before the end of a street over which a car slows, and the share of its speed it has lost by there. It falls behind the
 *  steady cell it belongs to, so it is gone, faded, SLOW * LOSS / 2 metres short of the end. The painted cars do not slow: the
 *  shader does not know where a road ends. Nor do those on motorways, whose ends are mostly where slip roads join. */
const SLOW = 30, LOSS = 0.8;

/** The cars on line i at `time` (uTime) in traffic of `volume` (uTraffic), each handed to `see` in metres from the tile's
 *  centre; the object is used again for the next. A line's end is the next one's start, so a car crossing from tile to tile is
 *  on one of them at a time. */
export function placeCars(t: LaneLines, i: number, time: number, volume: number, see: (c: PlacedCar) => void): void {
  const L = t.l, P = t.p, o = i * F, a = L[o] * 4, z = a + (L[o + 1] - 1) * 4, ln = L[o + 2], m = L[o + 3], info = L[o + 4], way = L[o + 5], open = L[o + 6], a0 = P[a + 3], a1 = P[z + 3];
  const spd = (m === 32 ? 24 : m === 31 ? 10 : 7.5) * (0.9 + 0.2 * h11(ln + 3)), gap = m === 32 ? 42 : m === 31 ? 38 : 74, den = volume * (m === 32 ? 0.95 : m === 31 ? 0.7 : 0.42);
  const s0 = Math.min(way * a0, way * a1) - time * spd, s1 = Math.max(way * a0, way * a1) - time * spd;
  for (let c = Math.floor(s0 / gap); c <= Math.floor(s1 / gap); c++) {
    const mid = way * (c * gap + gap / 2 + time * spd); if (mid < a0 - gap * 0.2 || mid > a1 + gap * 0.2) continue;
    const r = h21(c + ln * 17, info + 7); if (r >= den) continue;
    const steady = way * (c * gap + gap / 2 - (h11(f(f(c) * f(3.7)) + ln) - 0.5) * gap * 0.4 + time * spd); if (steady < a0 || steady >= a1) continue;
    const end = Math.min(open & 1 ? Infinity : steady - a0, open & 2 ? Infinity : a1 - steady), k = Math.min(1, (end - 1) / FADE, (den - r) / 0.03); if (k <= 0) continue;
    const left = way > 0 ? a1 - steady : steady - a0, slow = m === 32 || open & (way > 0 ? 2 : 1) ? 0 : Math.min(SLOW, (a1 - a0) * 0.7), late = Math.max(0, slow - left), at = steady - (late ? (way * LOSS * late * late) / (2 * slow) : 0); C.brake = Math.min(1, late / 1.5);
    // it stands on two points of the road, before and behind its middle, so it turns and tilts with the road
    C.truck = h11(c + 9) >= 0.93; const h = HALF[C.truck ? 1 : 0] * 0.65; let j = a; while (j < z - 4 && P[j + 7] <= at - h) j += 4;
    const pt = (s: number, d: number) => { while (j < z - 4 && P[j + 7] <= s) j += 4; return P[j + d] + ((P[j + 4 + d] - P[j + d]) * (s - P[j + 3])) / (P[j + 7] - P[j + 3]); };
    const bx = pt(at - h, 0), by = pt(at - h, 1), bz = pt(at - h, 2), fx = pt(at + h, 0), fy = pt(at + h, 1), fz = pt(at + h, 2), d = Math.hypot(fx - bx, fy - by, fz - bz) || 1;
    C.x = (bx + fx) / 2; C.y = (by + fy) / 2; C.z = (bz + fz) / 2; C.dx = (way * (fx - bx)) / d; C.dy = (way * (fy - by)) / d; C.dz = (way * (fz - bz)) / d; C.k = k; see(C);
  }
}

/** A live vehicle for the cars to make way for: where, its heading (a unit vector), half its length and half its width as drawn. */
export interface Live { x: number; z: number; dx: number; dz: number; half: number; wide: number }
/** How much of a car at (x, z), half its length `half`, to draw beside a live vehicle: none where they would touch. */
export function besideLive(v: Live, x: number, z: number, half: number): number {
  const ex = x - v.x, ez = z - v.z, l = Math.abs(ex * v.dx + ez * v.dz) - v.half - half, w = Math.abs(ex * v.dz - ez * v.dx) - v.wide - 0.95;
  return Math.min(1, Math.max(0, l / 6, w / 0.7));
}
