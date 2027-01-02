/** People modelled as an artist models them for a low-polygon picture, in code: each a dozen or so shells (a skull, hair, a
 *  jumper, two sleeves, trousers, shoes), every shell a run of rings with loops only where a joint bends or a hem turns.
 *  Proportions are an adult's, near enough: the head with its hair a fifth of the height, long legs. Who somebody is shows in
 *  what they wear and how they stand, so each of the cast is a whole outfit, haircut and build; colours are each person's own.
 *
 *  The rest pose stands at the origin facing +x, up +y, their left +z, 1.72 m tall, arms straight down. `code` is the chain that
 *  moves a vertex (folk-gl.ts) plus eight times its material. What is only colour (collars, cuffs, stripes, faces, glasses) has
 *  no geometry at all: the fragment shader paints it by where on the resting body a point lies. */
import type { Mesh } from './simplify.ts';

export const CHAIN = { torso: 0, head: 1, legL: 2, legR: 3, armL: 4, armR: 5, skirt: 6, /** what rolls along with them: a pram, a frame, a chair */ prop: 7 } as const;
export const MAT = { skin: 0, face: 1, hair: 2, top: 3, bottom: 4, shoe: 5, hat: 6, bag: 7, phone: 8, frame: 9, lens: 10, gold: 11, inner: 12, stick: 13, metal: 14, cloth: 15, tyre: 16, lamp: 17, net: 18 } as const;
/** a ring: its height, its centre ahead and to the left, its half widths ahead and across, its shade (1 is light) */
type Ring = [y: number, cx: number, cz: number, rx: number, rz: number, shade?: number, /** how far its outer edge is tipped up, in radians: a shoulder's rings turn from lying across the body to lying across the arm */ tilt?: number];

class Body implements Mesh {
  pos: number[] = []; code: number[] = []; shade: number[] = []; tri: number[] = []; care: number[] = []; hold: number[] = []; hatted = false;
  v(x: number, y: number, z: number, code: number, shade = 1, care = 1) { this.pos.push(x, y, z); this.code.push(code); this.shade.push(shade); this.care.push(care); const c = code % 8; this.hold.push((c === 2 || c === 3) && code < 40 ? 0.5 * step(0.07, 0.02, Math.abs(y - 0.475)) : (c === 4 || c === 5) && code < 64 ? 0.35 * step(0.06, 0.02, Math.abs(y - 1.04)) : 0); return this.code.length - 1; }
  /** Add a shell of rings of `n` vertices, joined in order; its faces are turned outward by the volume it holds. */
  rings(rows: number[][], close: boolean, caps: [number | null, number | null]) {
    const from = this.tri.length, P = this.pos, d = (a: number, b: number) => Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]);
    for (let r = 0; r + 1 < rows.length; r++) { const A = rows[r], B = rows[r + 1], n = A.length; for (let j = 0; j < (close ? n : n - 1); j++) { const k = (j + 1) % n; if (d(A[j], B[k]) < d(A[k], B[j])) this.tri.push(A[j], A[k], B[k], A[j], B[k], B[j]); else this.tri.push(A[j], A[k], B[j], A[k], B[k], B[j]); } }
    if (caps[0] !== null) { const A = rows[0]; for (let j = 0; j < A.length; j++) this.tri.push(A[(j + 1) % A.length], A[j], caps[0]); }
    if (caps[1] !== null) { const A = rows[rows.length - 1]; for (let j = 0; j < A.length; j++) this.tri.push(A[j], A[(j + 1) % A.length], caps[1]); }
    return from;
  }
  out(from: number, mid?: [number, number, number]) {
    const P = this.pos, T = this.tri; let vol = 0; const c = mid ?? [0, 1, 2].map((k) => { let s = 0; for (let i = from; i < T.length; i++) s += P[T[i] * 3 + k]; return s / (T.length - from); });
    for (let i = from; i < T.length; i += 3) { const [a, b, d] = [T[i], T[i + 1], T[i + 2]].map((v) => [P[v * 3] - c[0], P[v * 3 + 1] - c[1], P[v * 3 + 2] - c[2]]); vol += a[0] * (b[1] * d[2] - b[2] * d[1]) + a[1] * (b[2] * d[0] - b[0] * d[2]) + a[2] * (b[0] * d[1] - b[1] * d[0]); }
    // the frame (ahead, up, left) is left-handed in the world, so outward there is inward here
    if (vol > 0) for (let i = from; i < T.length; i += 3) { const t = T[i]; T[i] = T[i + 1]; T[i + 1] = t; }
  }
  /** A tube of rings up or down the body. `sq` squares its section; an open end gets a lip turned back inside, for thickness. */
  loft(chain: number, mat: number, n: number, rows: Ring[], o: { capA?: boolean; capB?: boolean; lipA?: boolean; lipB?: boolean; sq?: number; care?: number } = {}) {
    const code = chain + 8 * mat, sq = o.sq ?? 2.2, all: number[][] = [], rs = rows.slice();
    const lip = (r: Ring, next: Ring): Ring => [r[0] + Math.sign(next[0] - r[0]) * 0.03, r[1], r[2], r[3] - 0.012, r[4] - 0.012, 0.55];
    if (o.lipA) rs.unshift(lip(rows[0], rows[1])); if (o.lipB) rs.push(lip(rows[rows.length - 1], rows[rows.length - 2]));
    for (const [y, cx, cz, rx, rz, s, tl] of rs) {
      const ct = Math.cos(tl ?? 0), st = Math.sin(tl ?? 0) * (cz < 0 ? -1 : 1);
      const row: number[] = []; for (let j = 0; j < n; j++) { const a = ((j + 0.5) / n) * Math.PI * 2, c = Math.cos(a), d = Math.sin(a), k = Math.pow(Math.pow(Math.abs(c), sq) + Math.pow(Math.abs(d), sq), -1 / sq); row.push(this.v(cx + c * k * rx, y + d * k * rz * st, cz + d * k * rz * ct, code, s ?? 1, o.care)); }
      all.push(row);
    }
    const cap = (r: Ring, next: Ring, on?: boolean) => (on ? this.v(r[1], r[0] + Math.sign(r[0] - next[0]) * Math.min(r[3], r[4]) * 0.35, r[2], code, r[5] ?? 1, o.care) : null);
    this.out(this.rings(all, true, [cap(rows[0], rows[1], o.capA), cap(rows[rows.length - 1], rows[rows.length - 2], o.capB)]));
  }
  /** A box of sections along x, for shoes, bags and a cap's peak: each [x, bottom, top, half width, how far its top narrows]. */
  along(chain: number, mat: number, cz: number, rows: [number, number, number, number, number][], shade = 1) {
    const code = chain + 8 * mat, all = rows.map(([x, y0, y1, w, k]) => { const h = y1 - y0; return [[y0, -w * 0.88], [y0 + h * 0.3, -w], [y0 + h * 0.75, -w * (0.5 + 0.5 * k)], [y1, -w * k * 0.7], [y1, w * k * 0.7], [y0 + h * 0.75, w * (0.5 + 0.5 * k)], [y0 + h * 0.3, w], [y0, w * 0.88]].map(([y, z]) => this.v(x, y, cz + z, code, shade, mat === MAT.shoe ? 1.8 : 1)); });
    const end = (r: [number, number, number, number, number], s: number) => this.v(r[0] + s * 0.008, (r[1] + r[2]) / 2, cz, code, shade);
    this.out(this.rings(all, true, [end(rows[0], -1), end(rows[rows.length - 1], 1)]));
  }
}

// --- the head -------------------------------------------------------------------------------------------------------------
/** The skull in as few planes as hold its shape: half of each ring, chin to crown, at the middle of the face, the corner where its
 *  front turns to its side, the side, behind the ear, and the middle of the back: [ahead, up, left]. The outline does the work
 *  (a narrow chin, a clean line up to the cheekbone, a full back to the head) and nothing within it is modelled but the nose. */
type P3 = [number, number, number];
const SKULL: P3[][] = [
  [[0.09, 1.385, 0], [0.079, 1.388, 0.026], [0.018, 1.428, 0.064], [-0.055, 1.468, 0.056], [-0.088, 1.476, 0]], // the jaw
  [[0.1, 1.428, 0], [0.084, 1.432, 0.05], [0.02, 1.462, 0.08], [-0.076, 1.5, 0.066], [-0.113, 1.505, 0]], // the mouth
  [[0.103, 1.5, 0], [0.086, 1.5, 0.068], [0.02, 1.512, 0.092], [-0.09, 1.55, 0.073], [-0.131, 1.555, 0]], // the eyes
  [[0.104, 1.555, 0], [0.086, 1.557, 0.066], [0.018, 1.566, 0.092], [-0.088, 1.598, 0.07], [-0.122, 1.602, 0]], // the brow
  [[0.09, 1.612, 0], [0.07, 1.615, 0.052], [0.01, 1.625, 0.075], [-0.062, 1.64, 0.055], [-0.083, 1.643, 0]],
  [[0.054, 1.643, 0], [0.04, 1.646, 0.034], [-0.002, 1.652, 0.049], [-0.038, 1.658, 0.035], [-0.055, 1.66, 0]]];
const TOP: P3 = [-0.006, 1.668, 0], MID: P3 = [-0.012, 1.54, 0];
const rnd = (a: number, b: number) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const step = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const ab = Math.abs, lerp = (a: P3, b: P3, t: number): P3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], far = (a: P3, b: P3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** the skull's surface down one bearing (degrees round the head, 0 the face, + the left), crown to jaw */
function meridian(a: number): P3[] {
  const t = ab(((a + 540) % 360) - 180), side = ((a + 540) % 360) - 180 < 0 ? -1 : 1;
  return [TOP, ...SKULL.slice().reverse().map((row): P3 => { const at = row.map((p) => (Math.atan2(p[2], p[0] - MID[0] * 0.5) * 180) / Math.PI); at[4] = 180; let i = 1; while (i < 4 && at[i] < t) i++; const q = lerp(row[i - 1], row[i], (t - at[i - 1]) / (at[i] - at[i - 1])); return [q[0], q[1], q[2] * side]; })];
}
/** Hair (or a hat's crown, or a scarf): a shell off the skull, from a parting down to `line`, a height for each bearing. It is
 *  not a dome: it falls in `locks`, uneven clumps each thick along its middle and creased at its edges, that begin at the
 *  parting, lean as they fall and end at their own lengths. Below `drop` it hangs straight unless it must `hug` the nape. */
interface Hair { line: (a: number) => number; thick: (a: number, y: number) => number; locks?: number; bulge?: number; lump?: number; rows?: number; flare?: number; hug?: boolean; part?: number; lift?: number; swirl?: number }
function shell(b: Body, h: Hair, mat: number, seed: number) {
  if (mat === MAT.hair && b.hatted) { const t = h.thick, l = h.line; h = { ...h, lump: 0, bulge: (h.bulge ?? 0) * 0.5, lift: 0, thick: (a, y) => (y > 1.575 ? 0.004 : t(a, y)), line: (a) => Math.min(l(a), 1.594) }; }
  const L = h.locks ?? 0, n = L ? L * 2 : 12, rows = h.rows ?? 5, code = CHAIN.head + 8 * mat, all: number[][] = [], part = h.part ?? 0, lift = h.lift ?? 0;
  // where each clump begins and ends round the head: no two the same width
  const edge: number[] = []; if (L) { let sum = 0; for (let i = 0; i < L; i++) { edge.push(sum); sum += 0.7 + 0.6 * rnd(i, seed * 3.1); } for (let i = 0; i < L; i++) edge[i] = (edge[i] / sum) * 360 - 172; edge.push(188); }
  const top: P3 = [TOP[0] + 0.01, TOP[1] + h.thick(0, 1.67) + lift * 0.5, part];
  for (let r = 0; r <= rows + 1; r++) {
    const row: number[] = []; for (let j = 0; j < n; j++) {
      const c = Math.floor(j / 2), k = j % 2, a0 = L ? edge[c] + (edge[c + 1] - edge[c]) * [0, 0.45][k] : ((j + 0.5) / n) * 360 - 180, a = a0 + (L ? (h.swirl ?? 0) * (rnd(c, seed) - 0.3) * (r / rows) : 0), crease = L && k === 0;
      // the way down: over the skull, then straight on, to the rim
      const way: P3[] = [[top[0], top[1], top[2]]], rim = h.line(a) + (L ? (crease ? 0.014 : -0.008 * rnd(c, seed * 7.7)) * (ab(a) < 52 ? 0.6 : 1) : 0);
      for (const p of meridian(a).slice(1)) { const off = Math.max(0.005, h.thick(a, p[1]) + (L ? (crease ? -0.45 : 0.55 + 0.45 * rnd(c, seed * 5)) * (h.bulge ?? 0.008) : 0) + lift * step(1.6, 1.65, p[1]) * (L ? 0.5 + rnd(c, seed * 2.3) : 1)), d = far(p, MID), q = lerp(MID, p, 1 + off / d); if (!h.hug && q[1] < 1.545) break; way.push(q); }
      const e = way[way.length - 1]; if (e[1] > rim) { const d = Math.hypot(e[0], e[2]), f = 1 + ((e[1] - rim) * (h.flare ?? 0)) / d; way.push([e[0] * f, rim, e[2] * f]); }
      const cut: P3[] = [way[0]]; for (let i = 1; i < way.length; i++) { const A = way[i - 1], B = way[i]; if (B[1] <= rim) { cut.push(lerp(A, B, (A[1] - rim) / Math.max(A[1] - B[1], 1e-6))); break; } cut.push(B); }
      const long = cut.slice(1).reduce((s, p, i) => s + far(p, cut[i]), 0); let want = long * Math.min(1, (r + 0.8) / (rows + 0.8)), q = cut[cut.length - 1]; for (let i = 1; i < cut.length; i++) { const d = far(cut[i], cut[i - 1]); if (want <= d + 1e-9) { q = lerp(cut[i - 1], cut[i], d ? want / d : 0); break; } want -= d; }
      if (r > rows) { const w = Math.hypot(q[0] - MID[0], q[2]), s = Math.max(0.3, 1 - (h.thick(a, rim) + 0.012) / w); row.push(b.v(MID[0] + (q[0] - MID[0]) * s, rim + 0.014, q[2] * s, code, 0.6, 1.2)); continue; }
      const z = r < rows ? (rnd(j + seed * 17, r * 3.7) - 0.5) * 2 * (h.lump ?? 0) : 0, u = far(q, MID); q = lerp(MID, q, 1 + z / u); row.push(b.v(q[0], q[1], q[2], code, crease ? 0.9 : 1, 1.3));
    }
    all.push(row);
  }
  b.out(b.rings(all, true, [b.v(top[0], top[1], top[2], code, 1, 1.3), null]), [0, 1.5, 0]);
}
/** One lock of hair: a flat-sided wedge along a path, broad where it begins and cut to a point: [ahead, up, left, half width, half thickness] */
function lock(b: Body, path: [number, number, number, number, number][], mat: number = MAT.hair) {
  // over the face a lock lies on the forehead, and never stands off it
  path = path.map((p) => { if (p[0] < 0.045 || p[1] > 1.668 || p[1] < 1.5) return p; const m = meridian((Math.atan2(p[2], p[0] + 0.006) * 180) / Math.PI); let i = 1; while (i < m.length - 1 && m[i][1] > p[1]) i++; const f = Math.max(0, Math.min(1, (m[i - 1][1] - p[1]) / Math.max(m[i - 1][1] - m[i][1], 1e-6))), q = lerp(m[i - 1], m[i], f), have = Math.hypot(p[0], p[2]), most = Math.hypot(q[0], q[2]) + 0.008 + p[4] * 0.5; return have > most ? [(p[0] * most) / have, p[1], (p[2] * most) / have, p[3], p[4]] : p; });
  const rows = path.map((p, i) => {
    const A = path[Math.max(0, i - 1)], B = path[Math.min(path.length - 1, i + 1)], t = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], tl = Math.hypot(...t), o = [p[0] - MID[0], p[1] - MID[1], p[2]]; const d = (o[0] * t[0] + o[1] * t[1] + o[2] * t[2]) / tl / tl; for (let k = 0; k < 3; k++) o[k] -= t[k] * d; const ol = Math.hypot(...o) || 1, O = o.map((x) => x / ol), S = [(t[1] * O[2] - t[2] * O[1]) / tl, (t[2] * O[0] - t[0] * O[2]) / tl, (t[0] * O[1] - t[1] * O[0]) / tl];
    return [[-1, -0.2], [-0.35, 1], [0.55, 0.8], [1, -0.2], [0, -0.9]].map(([u, v]) => b.v(p[0] + S[0] * u * p[3] + O[0] * v * p[4], p[1] + S[1] * u * p[3] + O[1] * v * p[4], p[2] + S[2] * u * p[3] + O[2] * v * p[4], CHAIN.head + 8 * mat, i ? 1 : 0.95, 1.2));
  });
  b.out(b.rings(rows, true, [b.v(path[0][0], path[0][1], path[0][2], CHAIN.head + 8 * mat), b.v(...(path[path.length - 1].slice(0, 3) as P3), CHAIN.head + 8 * mat)]));
}
export const HAIR: Record<string, (b: Body, s: number) => void> = {
  /** a bob to the jaw, parted on one side, the fringe swept across in two locks */
  bob: (b, s) => {
    shell(b, { locks: 8, rows: 4, bulge: 0.011, lump: 0.003, flare: 0.16, part: -0.024, lift: 0.006, swirl: 14, line: (a) => (a > -54 && a < 56 ? 1.58 : ab(a) < 88 ? 1.412 : ab(a) < 120 ? 1.398 : 1.372), thick: (a, y) => 0.017 + 0.014 * step(1.62, 1.52, y) * step(50, 95, ab(a)) }, MAT.hair, s);
    if (!b.hatted) { lock(b, [[0.06, 1.672, -0.028, 0.026, 0.01], [0.112, 1.625, 0.002, 0.04, 0.014], [0.116, 1.566, 0.042, 0.029, 0.012], [0.083, 1.52, 0.09, 0.019, 0.011], [0.07, 1.44, 0.101, 0.006, 0.005]]); lock(b, [[0.06, 1.672, -0.03, 0.018, 0.009], [0.1, 1.625, -0.05, 0.024, 0.012], [0.083, 1.55, -0.086, 0.019, 0.012], [0.074, 1.46, -0.1, 0.007, 0.006]]); }
  },
  /** long, parted, over the shoulders behind, with a lock falling before each shoulder */
  long: (b, s) => {
    shell(b, { locks: 8, rows: 5, bulge: 0.01, lump: 0.004, flare: 0.05, part: 0.018, lift: 0.004, swirl: 12, line: (a) => (ab(a) < 66 ? 1.582 : ab(a) < 88 ? 1.44 : ab(a) < 112 ? 1.27 : 1.17), thick: (a, y) => 0.014 + 0.01 * step(1.6, 1.5, y) }, MAT.hair, s);
    if (!b.hatted) { lock(b, [[0.05, 1.676, 0.014, 0.022, 0.009], [0.109, 1.63, 0.026, 0.03, 0.012], [0.109, 1.568, 0.058, 0.021, 0.011], [0.09, 1.52, 0.085, 0.006, 0.006]]); lock(b, [[0.05, 1.676, 0.016, 0.022, 0.009], [0.109, 1.63, -0.014, 0.03, 0.012], [0.109, 1.568, -0.054, 0.022, 0.011], [0.09, 1.515, -0.085, 0.006, 0.006]]); } // a curtain of a fringe
    for (const d of [1, -1]) lock(b, [...(b.hatted ? [] : [[0.066, 1.662, 0.016 + 0.01 * d, 0.018, 0.009]] as [number, number, number, number, number][]), [0.093, 1.604, 0.062 * d, 0.021, 0.011], [0.066, 1.5, 0.101 * d, 0.02, 0.012], [0.068, 1.39, 0.111 * d, 0.021, 0.013], [0.088, 1.3 + 0.02 * d, 0.104 * d, 0.012, 0.008]]);
  },
  /** short at the sides, the top thrown up and over in big chunks */
  quiff: (b, s) => {
    shell(b, { locks: 7, rows: 4, hug: true, bulge: 0.006, lump: 0.002, lift: 0.012, line: (a) => (ab(a) < 50 ? 1.588 : ab(a) < 74 ? 1.55 : ab(a) < 100 ? 1.535 : 1.455), thick: (a, y) => 0.007 + 0.012 * step(1.57, 1.63, y) }, MAT.hair, s);
    lock(b, [[-0.03, 1.69, -0.04, 0.03, 0.014], [0.05, 1.7, -0.036, 0.034, 0.02], [0.1, 1.668, -0.022, 0.028, 0.02], [0.116, 1.625, 0.004, 0.01, 0.008]]); lock(b, [[-0.04, 1.694, 0.002, 0.03, 0.014], [0.045, 1.716, 0.004, 0.036, 0.022], [0.1, 1.682, 0.016, 0.032, 0.024], [0.114, 1.625, 0.044, 0.02, 0.014], [0.108, 1.572, 0.056, 0.006, 0.005]]); lock(b, [[-0.03, 1.685, 0.042, 0.026, 0.012], [0.04, 1.692, 0.05, 0.03, 0.018], [0.094, 1.66, 0.062, 0.022, 0.016], [0.1, 1.615, 0.078, 0.006, 0.006]]);
  },
  /** cropped, the fringe a few blunt chunks */
  crop: (b, s) => {
    shell(b, { locks: 7, rows: 4, hug: true, bulge: 0.006, lump: 0.003, lift: 0.005, line: (a) => (ab(a) < 50 ? 1.58 : ab(a) < 76 ? 1.55 : ab(a) < 100 ? 1.53 : 1.45), thick: (a, y) => 0.009 + 0.006 * step(1.56, 1.62, y) }, MAT.hair, s);
    if (!b.hatted) for (const [z, t, w] of [[-0.05, -0.062, 0.02], [-0.018, -0.022, 0.022], [0.016, 0.024, 0.021], [0.048, 0.064, 0.019]]) lock(b, [[0.045, 1.674, z * 0.8, w, 0.009], [0.103 - ab(z) * 0.3, 1.634, z, w, 0.012], [0.118 - ab(t) * 0.38, 1.561 + 0.2 * ab(z), t, w * 0.55, 0.007]]);
  },
  /** a mullet: cropped before and at the sides, long at the neck */
  mullet: (b, s) => {
    shell(b, { locks: 8, rows: 5, hug: true, bulge: 0.008, lump: 0.003, lift: 0.006, line: (a) => (ab(a) < 50 ? 1.58 : ab(a) < 76 ? 1.55 : ab(a) < 112 ? 1.525 : 1.335), thick: (a, y) => 0.009 + 0.006 * step(1.56, 1.62, y) + 0.016 * step(1.52, 1.44, y) }, MAT.hair, s);
    if (!b.hatted) for (const [z, t, w] of [[-0.046, -0.03, 0.022], [-0.012, 0.012, 0.024], [0.026, 0.054, 0.022]]) lock(b, [[0.045, 1.678, z * 0.8, w, 0.01], [0.104 - ab(z) * 0.3, 1.638, z, w, 0.014], [0.119 - ab(t) * 0.38, 1.56, t, w * 0.5, 0.007]]);
  },
  /** drawn back off the face into a knot on the crown, two strands escaped */
  bun: (b, s) => {
    shell(b, { locks: 9, rows: 4, hug: true, bulge: 0.004, line: (a) => (ab(a) < 50 ? 1.592 : ab(a) < 80 ? 1.56 : ab(a) < 104 ? 1.53 : 1.45), thick: () => 0.011 }, MAT.hair, s);
    const c: P3 = [-0.084, 1.69, 0], all = [[0.03, -0.034], [0.052, -0.016], [0.058, 0.01], [0.046, 0.034]].map(([r, h], k) => Array.from({ length: 9 }, (_, j) => { const a = (j / 9) * Math.PI * 2 + k * 0.33, q = r * (j % 3 ? 1.06 + 0.08 * rnd(j, s) : 0.84); return b.v(c[0] + Math.cos(a) * q - h * 0.35, c[1] + h + Math.cos(a) * q * 0.35, Math.sin(a) * q, CHAIN.head + 8 * MAT.hair, j % 3 ? 1 : 0.9, 1.2); })); // a knot, wound: its creases turn as they rise
    b.out(b.rings(all, true, [null, b.v(c[0] - 0.018, c[1] + 0.046, 0.006, CHAIN.head + 8 * MAT.hair)]));
    lock(b, [[0.07, 1.664, -0.02, 0.018, 0.007], [0.112, 1.618, 0.008, 0.026, 0.01], [0.111, 1.566, 0.046, 0.018, 0.009], [0.094, 1.528, 0.076, 0.004, 0.004]]);
    for (const d of [1, -1]) lock(b, [[0.06, 1.58, 0.08 * d, 0.009, 0.004], [0.05, 1.51, 0.096 * d, 0.009, 0.005], [0.056, 1.445 + 0.01 * d, 0.09 * d, 0.003, 0.003]]);
  },
  pony: (b, s) => {
    shell(b, { locks: 9, rows: 4, hug: true, bulge: 0.004, line: (a) => (ab(a) < 50 ? 1.59 : ab(a) < 80 ? 1.56 : ab(a) < 104 ? 1.53 : 1.455), thick: () => 0.011 }, MAT.hair, s);
    for (const d of [1, -1]) lock(b, [[0.07, 1.662, 0.006 * d, 0.016, 0.007], [0.112, 1.615, 0.022 * d, 0.022, 0.009], [0.108, 1.562, 0.052 * d, 0.014, 0.008], [0.092, 1.525, 0.078 * d, 0.004, 0.004]]);
    lock(b, [[-0.115, 1.635, 0.006, 0.02, 0.018], [-0.165, 1.63, 0.012, 0.034, 0.026], [-0.2, 1.55, 0.016, 0.038, 0.028], [-0.196, 1.43, 0.008, 0.028, 0.02], [-0.168, 1.33, 0.02, 0.005, 0.005]]); lock(b, [[-0.115, 1.625, -0.012, 0.018, 0.014], [-0.158, 1.6, -0.02, 0.026, 0.02], [-0.176, 1.5, -0.026, 0.024, 0.018], [-0.156, 1.4, -0.03, 0.005, 0.005]]);
  },
  /** curls: a cloud of uneven knots, wider than the head */
  curls: (b, s) => shell(b, { locks: 8, rows: 6, hug: true, bulge: 0.016, lump: 0.011, lift: 0.014, part: 0.012, swirl: 22, line: (a) => (ab(a) < 52 ? 1.572 + 0.008 * Math.sin(a * 0.16) : ab(a) < 78 ? 1.49 : 1.43), thick: (a, y) => (0.042 + 0.02 * step(40, 95, ab(a))) * (1 - 0.35 * step(1.5, 1.43, y)) }, MAT.hair, s),
  /** short, set in soft waves, brushed back off the brow */
  waves: (b, s) => {
    shell(b, { locks: 8, rows: 5, hug: true, bulge: 0.012, lump: 0.005, lift: 0.012, part: -0.014, swirl: 20, line: (a) => (ab(a) < 52 ? 1.59 : ab(a) < 80 ? 1.53 : ab(a) < 106 ? 1.5 : 1.45), thick: (a, y) => 0.018 + 0.01 * step(30, 90, ab(a)) * step(1.48, 1.54, y) }, MAT.hair, s);
    if (!b.hatted) { lock(b, [[0.045, 1.686, -0.026, 0.024, 0.01], [0.106, 1.642, -0.006, 0.034, 0.016], [0.114, 1.592, 0.036, 0.024, 0.013], [0.092, 1.566, 0.072, 0.006, 0.006]]); lock(b, [[0.045, 1.684, -0.03, 0.02, 0.01], [0.1, 1.636, -0.044, 0.022, 0.013], [0.088, 1.58, -0.078, 0.006, 0.006]]); }
  },
  /** what is left round the back and sides of a bald head */
  fringe: (b) => { const all: number[][] = [], c = CHAIN.head + 8 * MAT.hair, n = 16; for (let r = 0; r < 4; r++) all.push(Array.from({ length: n }, (_, j) => { const a = 82 + (196 * j) / (n - 1), y = [1.606, 1.585, 1.5, 1.452][r] + (j === 0 || j === n - 1 ? [-0.03, -0.02, 0.03, 0.06][r] : 0), m = meridian(a); let i = 1; while (i < m.length - 1 && m[i][1] > y) i++; const q = lerp(m[i - 1], m[i], Math.max(0, Math.min(1, (m[i - 1][1] - y) / (m[i - 1][1] - m[i][1])))), o = lerp(MID, q, 1 + [-0.004, (0.006 + (j % 3 ? 0.005 : 0)) * (j === 0 || j === n - 1 ? 0.2 : 1), (0.008 + (j % 3 ? 0.005 : 0)) * (j === 0 || j === n - 1 ? 0.2 : 1), -0.004][r] / far(q, MID)); return b.v(o[0], o[1], o[2], c, j % 3 ? 1 : 0.92, 1.2); })); b.out(b.rings(all, false, [null, null]), [0, 1.53, 0]); },
  /** two bunches, for a child, and a blunt fringe */
  bunches: (b, s) => {
    shell(b, { locks: 8, rows: 4, hug: true, bulge: 0.006, lift: 0.004, line: (a) => (ab(a) < 52 ? 1.578 : ab(a) < 100 ? 1.54 : 1.455), thick: () => 0.012 }, MAT.hair, s);
    for (const [z, t] of [[-0.046, -0.056], [-0.004, -0.008], [0.04, 0.052]]) lock(b, [[0.045, 1.676, z * 0.8, 0.024, 0.009], [0.106 - ab(z) * 0.3, 1.636, z, 0.027, 0.012], [0.119 - ab(t) * 0.38, 1.556 + 0.15 * ab(z), t, 0.018, 0.008]]);
    for (const d of [1, -1]) { lock(b, [[-0.03, 1.6, 0.094 * d, 0.016, 0.014], [-0.034, 1.605, 0.136 * d, 0.032, 0.024], [-0.03, 1.545, 0.168 * d, 0.032, 0.025], [-0.02, 1.47, 0.16 * d, 0.006, 0.006]]); lock(b, [[-0.04, 1.59, 0.1 * d, 0.014, 0.012], [-0.058, 1.56, 0.142 * d, 0.026, 0.02], [-0.06, 1.48, 0.15 * d, 0.005, 0.005]]); }
  },
  /** a headscarf, close round the face, folded at the neck, down to the shoulders */
  scarf: (b, s) => { shell(b, { rows: 7, hug: true, lump: 0.0015, lift: 0.004, line: (a) => (ab(a) < 58 ? 1.59 : 1.386), thick: (a, y) => 0.02 + 0.015 * step(1.47, 1.4, y) }, MAT.hat, s); b.loft(CHAIN.torso, MAT.hat, 11, [[1.262, 0.014, 0, 0.104, 0.13], [1.305, 0.016, 0.004, 0.1, 0.112], [1.345, 0.012, -0.003, 0.082, 0.084], [1.375, 0.008, 0.002, 0.078, 0.084], [1.392, -0.004, 0, 0.072, 0.084, 0.8]], { sq: 2.1 }); },
};
/** Spectacles, modelled: two rims of wire on the nose, a bridge, and arms back along the temples and down behind the ears.
 *  1 round, 2 square, 3 sunglasses (broad, with dark lenses). */
function eyewear(b: Body, kind: number) {
  const code = CHAIN.head + 8 * MAT.frame, r0 = [0, 0.0028, 0.0034, 0.0036][kind], front = (y: number, z: number): P3 => [0.1185 - 2.4 * z * z, y, z], ey = 1.502;
  const wire = (path: P3[], r: number, loop: boolean) => {
    const n = path.length, rows = path.map((p, i) => { const A = loop ? path[(i + n - 1) % n] : path[Math.max(0, i - 1)], B = loop ? path[(i + 1) % n] : path[Math.min(n - 1, i + 1)], t = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], l = Math.hypot(...t), up = ab(t[0]) / l > 0.75 ? [0, 1, 0] : [1, 0, 0]; const s = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]], sl = Math.hypot(...s), S = s.map((x) => x / sl); return [[1, 0], [-0.6, 0.9], [-0.6, -0.9]].map(([u, v]) => b.v(p[0] + (up[0] * u + S[0] * v) * r, p[1] + (up[1] * u + S[1] * v) * r, p[2] + (up[2] * u + S[2] * v) * r, code, 1, 9)); });
    if (loop) rows.push(rows[0]); b.out(b.rings(rows, true, [null, null]), loop ? undefined : undefined);
  };
  for (const d of [1, -1]) {
    const shape = kind === 1 ? Array.from({ length: 8 }, (_, i) => { const a = ((i + 0.5) / 8) * Math.PI * 2; return [Math.cos(a) * 0.031, Math.sin(a) * 0.0275]; }) : kind === 2 ? [[-0.026, -0.012], [-0.02, -0.018], [0.02, -0.018], [0.027, -0.011], [0.03, 0.014], [0.025, 0.018], [-0.024, 0.018], [-0.028, 0.013]] : [[-0.026, -0.006], [-0.014, -0.021], [0.014, -0.022], [0.027, -0.01], [0.034, 0.015], [0.028, 0.019], [-0.024, 0.017], [-0.029, 0.01]];
    const rim = shape.map(([z, y]) => front(ey + y, (0.0425 + z) * d)), hinge = front(ey + 0.008, 0.0725 * d);
    wire(rim, r0, true);
    wire([hinge, [0.075, 1.516, 0.0885 * d], [0.01, 1.523, 0.1 * d], [-0.022, 1.522, 0.1005 * d], [-0.036, 1.5, 0.096 * d]], r0, false);
    if (kind === 3) { const v = rim.map((p) => b.v(p[0] + 0.001, p[1], p[2], CHAIN.head + 8 * MAT.lens, 1, 9)), c = b.v(...front(ey, 0.0425 * d), CHAIN.head + 8 * MAT.lens, 1, 9), f = b.tri.length; v.forEach((x, i) => b.tri.push(x, v[(i + 1) % v.length], c)); b.out(f, [0, 1.5, 0]); }
  }
  wire([front(ey + 0.005, -0.014), [0.1215, ey + 0.0085, 0], front(ey + 0.005, 0.014)], r0, false);
}
function head(b: Body, hair: string | null, hat: string | null, beard: boolean, glasses: number, rings: boolean, seed: number) {
  const face = CHAIN.head + 8 * MAT.face, under = hat || (hair && hair !== 'fringe');
  // the skull, eight round; under hair or a hat its crown and back are drawn in a little, so that they never show through
  const rows = SKULL.map((row, r) => { const in_ = under && r > 3 ? 0.9 : 1, half = (d: number) => row.map(([x, y, z], c): P3 => { const k = hair && hair !== 'scarf' && c > 2 && r > 0 && !(hair === 'fringe' && r > 3) ? Math.min(in_, 0.93) : in_; return [MID[0] + (x - MID[0]) * k, MID[1] + (y - MID[1]) * (r > 3 ? in_ : 1), z * k * d]; }), R = half(1), L = half(-1); return [...R, ...L.slice(1, 4).reverse()].map(([x, y, z]) => b.v(x, y, z, face, 1, 1.5)); });
  b.out(b.rings(rows, true, [b.v(0.01, 1.43, 0, face, 0.8), b.v(TOP[0], under ? 1.645 : TOP[1], 0, face, 1, 1.5)]), [0, 1.5, 0]);
  // the nose: a shallow prism down from between the brows, hardly there but in profile
  const N = ([[0.1065, 1.53, 0.0045], [0.1065, 1.53, -0.0045], [0.1175, 1.474, 0.0065], [0.1175, 1.474, -0.0065], [0.099, 1.528, 0.008], [0.099, 1.528, -0.008], [0.098, 1.468, 0.0135], [0.098, 1.468, -0.0135]] as P3[]).map(([x, y, z]) => b.v(x, y, z, face, 1, 1.4)), f = b.tri.length;
  for (const [i, j, k, l] of [[0, 1, 3, 2], [0, 2, 6, 4], [1, 5, 7, 3], [2, 3, 7, 6], [0, 4, 5, 1], [4, 6, 7, 5]]) b.tri.push(N[i], N[j], N[k], N[i], N[k], N[l]); b.out(f);
  if (hair !== 'bob' && hair !== 'long' && hat !== 'scarf' && hair !== 'curls') for (const d of [1, -1]) b.loft(CHAIN.head, MAT.face, 6, [[1.468, 0.002, 0.088 * d, 0.01, 0.008, 0.9], [1.486, -0.003, 0.096 * d, 0.018, 0.011, 0.9], [1.518, -0.008, 0.103 * d, 0.024, 0.012, 0.9], [1.536, -0.008, 0.098 * d, 0.014, 0.008, 0.9]], { capA: true, capB: true });
  b.hatted = !!hat && hat !== 'scarf'; if (hair) HAIR[hair](b, seed);
  if (beard) { // from ear to ear, under the lips and round the jaw, standing off it
    const all: number[][] = [], c = CHAIN.head + 8 * MAT.hair, n = 13; for (let r = 0; r < 5; r++) all.push(Array.from({ length: n }, (_, j) => {
      const a = -88 + (176 * j) / (n - 1), A = ab(a), hi = A < 14 ? 1.416 : A < 30 ? 1.428 : A < 50 ? 1.458 : A < 70 ? 1.488 : 1.535, m = meridian(a), jaw = m[m.length - 1], y = r === 4 ? jaw[1] - 0.002 : hi + (jaw[1] - 0.006 - hi) * (r / 3); let i = 1; while (i < m.length - 1 && m[i][1] > y) i++; const q = lerp(m[i - 1], m[i], Math.max(0, Math.min(1, (m[i - 1][1] - y) / Math.max(m[i - 1][1] - m[i][1], 1e-6)))), l = Math.hypot(q[0] + 0.012, q[2]), off = [-0.001, 0.009, 0.014, 0.012, -0.03][r] * (A > 70 ? 0.7 : 1) + (j % 2 && r > 0 && r < 4 ? 0.003 : 0), s = 1 + off / l;
      return b.v(-0.012 + (q[0] + 0.012) * s, y - (r === 3 ? 0.012 * step(60, 0, A) : 0), q[2] * s, c, r === 4 ? 0.7 : 1, 1.3); }));
    b.out(b.rings(all, false, [null, null]), [0, 1.45, 0]);
  }
  if (glasses) eyewear(b, glasses);
  if (rings) for (const d of [1, -1]) b.loft(CHAIN.head, MAT.gold, 5, [[1.474, -0.004, 0.094 * d, 0.005, 0.005], [1.452, -0.004, 0.097 * d, 0.014, 0.006], [1.43, -0.004, 0.095 * d, 0.006, 0.005]], { capA: true, capB: true, care: 2 });
  if (hat === 'scarf') HAIR.scarf(b, seed);
  if (hat === 'cap') { shell(b, { rows: 4, line: () => 1.592, thick: (a, y) => 0.013 + 0.006 * step(1.63, 1.66, y) }, MAT.hat, seed); b.along(CHAIN.head, MAT.hat, 0, [[0.085, 1.592, 1.608, 0.082, 0.95], [0.14, 1.59, 1.604, 0.084, 0.95], [0.188, 1.58, 1.592, 0.07, 0.95], [0.214, 1.571, 1.581, 0.038, 0.95]]); }
  if (hat === 'helmet') shell(b, { rows: 5, lift: 0.01, line: (a) => (ab(a) < 62 ? 1.602 : ab(a) < 110 ? 1.58 : 1.55), thick: (a, y) => 0.02 + 0.012 * step(1.56, 1.62, y) + 0.01 * step(120, 180, ab(a)) }, MAT.hat, seed);
  if (hat === 'bucket') b.loft(CHAIN.head, MAT.hat, 13, [[1.556, -0.008, 0, 0.17, 0.152, 0.6], [1.562, -0.008, 0, 0.172, 0.154], [1.612, -0.01, 0, 0.131, 0.113], [1.618, -0.01, 0, 0.127, 0.109, 0.9], [1.69, -0.014, 0, 0.108, 0.092], [1.702, -0.014, 0, 0.094, 0.079]], { capB: true });
  if (hat === 'beanie') { shell(b, { rows: 5, lump: 0.002, lift: 0.012, line: () => 1.585, thick: () => 0.011 }, MAT.hat, seed); b.loft(CHAIN.head, MAT.hat, 13, [[1.562, -0.012, 0, 0.124, 0.104, 0.8], [1.568, -0.012, 0, 0.131, 0.111], [1.612, -0.012, 0, 0.129, 0.109], [1.622, -0.012, 0, 0.1, 0.082]], {}); }
  if (hat === 'straw') { const y = 1.6; b.loft(CHAIN.head, MAT.hat, 14, [[y - 0.016, -0.01, 0, 0.11, 0.092, 0.55], [y - 0.012, -0.01, 0, 0.225, 0.2, 0.62], [y - 0.006, -0.01, 0, 0.226, 0.201], [y + 0.012, -0.01, 0, 0.139, 0.12], [y + 0.03, -0.01, 0, 0.131, 0.112], [y + 0.1, -0.012, 0, 0.114, 0.095], [y + 0.118, -0.014, 0, 0.076, 0.06]], { capB: true }); }
}

// --- the body and its clothes -----------------------------------------------------------------------------------------------
export interface Look {
  name: string; hair: string | null; hat?: 'cap' | 'straw' | 'scarf' | 'bucket' | 'beanie' | 'helmet'; /** dressed to ride, and met only on wheels: on a road bicycle, or whatever they have */ ride?: 'road' | 'any'; beard?: boolean; /** earrings */ rings?: boolean;
  top: 'jumper' | 'tee' | 'boxy' | 'shirt' | 'singlet' | 'jacket' | 'crop' | 'blazer' | 'coat' | 'dress'; /** what stands at the neck */ neck?: 'funnel' | 'hood' | 'roll'; bottom: 'slim' | 'chinos' | 'wide' | 'baggy' | 'barrel' | 'capri' | 'shorts' | 'jorts' | 'mini' | 'midi' | 'leggings'; shoes: 'hitop' | 'sneaker' | 'chunky' | 'boot' | 'tall' | 'flat';
  bag?: 'tote' | 'pack'; /** scales: shoulders, waist, hips, belly forward in metres, limbs */ build?: [number, number, number, number, number];
  /** eyewear: 1 round, 2 square, 3 sunglasses; and paint, for the fragment shader: top: 1 a patch, 2 broad stripes, 3 a shirt open on a tee, 4 a hi-vis band, 5 buttons, 6 a print of cut leaves, 7 two blocks of colour, 8 a disc, 9 fine stripes, 10 open, with lapels, 13 spots, 14 a work jacket with pockets, open on stripes, 15 a trench coat, belted, 16 a zip, 11 dungarees over fine stripes, 12 a band across the chest; trousers: 1 torn, 2 turned up, 3 a stripe down the side, 4 a pressed crease, 5 cargo pockets, 6 a fly front with buttons */
  glasses?: number; paintTop?: number; paintLeg?: number; /** top and skirt are one piece */ dress?: boolean; /** socks worn to be seen */ socks?: boolean; child?: boolean; runner?: boolean; /** over 65: stooped a little, slower, shorter of step */ old?: boolean; /** walks with a stick, in the right hand */ stick?: boolean; /** pushes a walking frame or a pram, or sits in a wheelchair pushed by hand or powered */ aid?: 'frame' | 'pram' | 'chair' | 'power'; /** how often it is met on somebody at work, against 0.25 */ work?: number; /** how often it is met on people of 15-24, 25-44 and 45-64, against 1 */ share?: [number, number, number]; /** whose range of heights: men's rather than women's */ man?: boolean;
}
/** how far down the arm a sleeve reaches */
export const SLEEVE = { jumper: 0.93, tee: 1.15, boxy: 1.085, crop: 0.84, jacket: 0.835, blazer: 0.835, shirt: 1.06, singlet: 1.28, coat: 0.84, dress: 1.19 };

/** a bar from one point to another, square in section */
function bar(b: Body, mat: number, p: P3, q: P3, r: number, care = 2.5, chain: number = CHAIN.prop) {
  const t = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], l = Math.hypot(...t), u = ab(t[1]) / l > 0.8 ? [1, 0, 0] : [0, 1, 0], s = [t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]], sl = Math.hypot(...s), S = s.map((x) => x / sl), V = [(t[1] * S[2] - t[2] * S[1]) / l, (t[2] * S[0] - t[0] * S[2]) / l, (t[0] * S[1] - t[1] * S[0]) / l], code = chain + 8 * mat;
  const ring = (c: P3) => [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([i, j]) => b.v(c[0] + (S[0] * i + V[0] * j) * r, c[1] + (S[1] * i + V[1] * j) * r, c[2] + (S[2] * i + V[2] * j) * r, code, 1, care));
  b.out(b.rings([ring(p), ring(q)], true, [b.v(...p, code, 1, care), b.v(...q, code, 1, care)]));
}
/** a wheel standing along the way they go: a tyre, and spokes if it is big enough to see through */
function wheel(b: Body, x: number, z: number, R: number, r: number, n = 10, chain: number = CHAIN.prop, spokes = R > 0.2 ? 3 : 1) {
  const code = chain + 8 * MAT.tyre, rows = Array.from({ length: n + 1 }, (_, i) => { const a = ((i % n) / n) * Math.PI * 2; return [[0, 0], [-1.6, 1], [-1.6, -1]].map(([d, w]) => b.v(x + Math.cos(a) * (R + d * r), R + Math.sin(a) * (R + d * r), z + w * r * 0.8, code, 1, 2.5)); });
  b.out(b.rings(rows, true, [null, null])); for (let i = 0; i < spokes; i++) { const a = (i / spokes) * Math.PI + 0.3, c = Math.cos(a) * (R - r), s = Math.sin(a) * (R - r); bar(b, MAT.metal, [x - c, R - s, z], [x + c, R + s, z], 0.005, 1.5, chain); }
}
/** What goes with somebody, resting where their hands will find it (folk-gl.ts poses 12 and 14) */
function prop(b: Body, kind: NonNullable<Look['aid']>) {
  const M = MAT.metal, C = CHAIN.prop, two = (f: (d: number) => void) => { f(1); f(-1); };
  if (kind === 'frame') { two((d) => { const z = 0.25 * d; wheel(b, 0.12, z, 0.085, 0.014, 8); wheel(b, 0.52, z, 0.085, 0.014, 8); bar(b, M, [0.12, 0.1, z], [0.27, 0.85, z], 0.011); bar(b, M, [0.52, 0.1, z], [0.25, 0.68, z], 0.011); bar(b, M, [0.17, 0.865, z], [0.33, 0.865, z], 0.016); }); b.along(C, MAT.cloth, 0, [[0.2, 0.55, 0.575, 0.23, 1], [0.4, 0.55, 0.575, 0.23, 1]]); b.along(C, MAT.cloth, 0, [[0.4, 0.34, 0.54, 0.19, 1], [0.5, 0.36, 0.54, 0.18, 1]]); }
  if (kind === 'pram') {
    two((d) => { const z = 0.235 * d; wheel(b, 0.52, z, 0.13, 0.016, 9); wheel(b, 1.06, z * 0.82, 0.1, 0.016, 8); bar(b, M, [0.52, 0.13, z], [0.98, 0.5, z * 0.85], 0.011); bar(b, M, [1.06, 0.1, z * 0.82], [0.35, 0.95, z * 0.85], 0.011); }); bar(b, M, [0.35, 0.955, -0.2], [0.35, 0.955, 0.2], 0.015);
    b.along(C, MAT.cloth, 0, [[0.52, 0.5, 0.74, 0.14, 1], [0.58, 0.44, 0.75, 0.18, 1], [1.0, 0.44, 0.75, 0.18, 1], [1.1, 0.5, 0.74, 0.14, 1]]); // the cot, and a hood over its far end
    b.along(C, MAT.cloth, 0, [[0.8, 0.74, 0.99, 0.185, 0.72], [0.92, 0.74, 1.02, 0.185, 0.7], [1.05, 0.74, 0.95, 0.18, 0.7], [1.13, 0.72, 0.82, 0.15, 0.7]], 0.9);
  }
  if (kind === 'chair' || kind === 'power') {
    const pw = kind === 'power'; two((d) => { const z = (pw ? 0.27 : 0.285) * d; wheel(b, pw ? 0.06 : -0.05, z, pw ? 0.165 : 0.3, pw ? 0.032 : 0.014, 12); wheel(b, 0.36, z * 0.72, pw ? 0.1 : 0.065, pw ? 0.024 : 0.014, 8); bar(b, M, [0.24, 0.43, z * 0.7], [0.43, 0.1, z * 0.5], 0.011); if (pw) bar(b, MAT.cloth, [-0.12, 0.68, z * 0.95], [0.2, 0.68, z * 0.95], 0.022); else bar(b, M, [-0.2, 0.86, z * 0.72], [-0.3, 0.86, z * 0.72], 0.013); bar(b, M, [-0.17, 0.4, z * 0.72], [-0.2, 0.86, z * 0.72], 0.012); });
    b.along(C, MAT.cloth, 0, [[-0.17, 0.4, 0.45, 0.2, 1], [0.25, 0.4, 0.45, 0.2, 1]]); b.along(C, MAT.cloth, 0, [[-0.215, 0.45, pw ? 0.98 : 0.84, 0.19, 1], [-0.175, 0.45, pw ? 0.98 : 0.84, 0.19, 1]]); b.along(C, M, 0, [[0.38, 0.065, 0.08, 0.15, 1], [0.53, 0.065, 0.08, 0.15, 1]]);
    if (pw) { b.along(C, M, 0, [[-0.2, 0.14, 0.38, 0.19, 1], [0.24, 0.16, 0.38, 0.19, 1]]); bar(b, M, [0.2, 0.69, -0.255], [0.22, 0.76, -0.255], 0.01); }
  }
}

/** A kaffiyeh, apart from whoever wears it, so that anybody can: folded to a triangle, wound about the neck in loose folds, its point on the
 *  chest. It hangs on the trunk and goes as that goes. Its rim falls to `kaffiyehRim` at each bearing from ahead, which the paint knows too. */
export const kaffiyehRim = (c: number) => 1.262 - 0.15 * Math.max(0, c) ** 3;
function kaffiyeh(): Mesh {
  const b = new Body(), code = CHAIN.torso + 8 * MAT.net, n = 16, rows: number[][] = [];
  for (let r = 0; r < 6; r++) rows.push(Array.from({ length: n }, (_, j) => {
    const a = ((j + 0.5) / n) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), rim = kaffiyehRim(c), f = 1 + (r > 0 && r < 4 ? 0.16 * (rnd(j, r * 5.3) - 0.5) : 0);
    const [y, rx, rz] = [[1.375, 0.064, 0.064], [1.404, 0.084, 0.086], [1.372, 0.108, 0.112], [1.335, 0.114, 0.128], [(1.335 + rim) / 2 + 0.006, 0.134 + 0.03 * Math.max(0, c), 0.166], [rim, 0.15 + 0.034 * Math.max(0, c), 0.184]][r];
    return b.v(-0.008 + c * rx * f, y + (r === 2 ? 0.012 * (rnd(j, 9.1) - 0.5) : 0), s * rz * f, code, r === 0 ? 0.6 : j % 2 ? 1 : 0.93, 1.6); }));
  b.out(b.rings(rows, true, [null, null]), [0, 1.25, 0]); return b;
}
/** What is ridden, apart from whoever rides it, so that anybody can: a road bicycle, a town one to step through with a basket, a
 *  scooter; and what is worn over the rest. Its parts hang on chains of their own: 2 the rear wheel, 3 the front, 4 the cranks, 7 the rest (folk-gl.ts, uThing). */
export const THINGS = ['road', 'town', 'scooter', 'kaffiyeh'] as const;
export const BIKE = { R: 0.34, X: 0.52, bb: [0, 0.28], crank: 0.17, scooterR: 0.11, scooterX: 0.42 } as const;
export function thing(kind: (typeof THINGS)[number]): Mesh {
  const b = new Body(), C = CHAIN.prop, M = MAT.metal, F = MAT.cloth, two = (f: (d: number) => void) => { f(1); f(-1); };
  if (kind === 'kaffiyeh') return kaffiyeh();
  if (kind === 'scooter') {
    const { scooterR: R, scooterX: X } = BIKE; wheel(b, -X, 0, R - 0.02, 0.022, 9, 2); wheel(b, X, 0, R - 0.02, 0.022, 9, 3); b.along(C, M, 0, [[-0.42, 0.1, 0.125, 0.06, 0.95], [-0.36, 0.085, 0.135, 0.08, 0.95], [0.28, 0.085, 0.135, 0.08, 0.95], [0.34, 0.11, 0.16, 0.035, 0.9]]);
    bar(b, F, [0.33, 0.13, 0], [0.43, 0.22, 0], 0.022); bar(b, F, [0.43, 0.15, 0], [0.385, 1.04, 0], 0.02); bar(b, M, [0.38, 1.05, -0.24], [0.38, 1.05, 0.24], 0.015); bar(b, MAT.lamp, [0.405, 0.92, 0], [0.425, 0.92, 0], 0.022); bar(b, MAT.lamp, [-0.45, 0.19, 0], [-0.47, 0.19, 0], 0.02); return b;
  }
  const town = kind === 'town', { R, X } = BIKE, bb: P3 = [0, 0.28, 0], S: P3 = [-0.14, 0.84, 0], H: P3 = town ? [0.35, 0.94, 0] : [0.365, 0.9, 0], Ht: P3 = [0.415, 0.74, 0], r = town ? 0.017 : 0.0155;
  wheel(b, -X, 0, R - 0.014, 0.014, 26, 2, 6); wheel(b, X, 0, R - 0.014, 0.014, 26, 3, 6);
  two((d) => { bar(b, F, [-X, R, 0.05 * d], [-0.02, 0.28, 0.035 * d], 0.009); bar(b, F, [-X, R, 0.05 * d], [-0.13, 0.8, 0.02 * d], 0.008); bar(b, F, [0.42, 0.72, 0.03 * d], [X, R, 0.05 * d], 0.01); });
  bar(b, F, bb, S, r); bar(b, F, bb, [0.4, 0.78, 0], r + 0.003); bar(b, F, town ? [-0.06, 0.52, 0] : S, town ? [0.375, 0.86, 0] : [0.37, 0.88, 0], r); bar(b, F, Ht, H, 0.019); bar(b, M, S, [-0.165, 0.94, 0], 0.012);
  b.along(C, MAT.tyre, 0, [[-0.3, 0.93, 0.965, town ? 0.085 : 0.066, 0.95], [-0.2, 0.932, 0.968, 0.06, 0.95], [-0.02, 0.935, 0.96, 0.02, 0.95]]);
  if (town) { bar(b, M, H, [0.345, 1.08, 0], 0.012); bar(b, M, [0.36, 1.085, -0.1], [0.36, 1.085, 0.1], 0.012); two((d) => { bar(b, M, [0.36, 1.085, 0.1 * d], [0.3, 1.085, 0.25 * d], 0.012); bar(b, MAT.tyre, [0.3, 1.085, 0.25 * d], [0.2, 1.08, 0.265 * d], 0.016); });
    b.along(C, MAT.bag, 0, [[0.47, 0.8, 1.02, 0.15, 1], [0.49, 0.78, 1.02, 0.16, 1], [0.7, 0.8, 1.03, 0.175, 1], [0.72, 0.82, 1.03, 0.165, 1]]); }
  else { bar(b, M, [0.36, 0.93, 0], [0.44, 0.97, 0], 0.012); bar(b, M, [0.44, 0.97, -0.21], [0.44, 0.97, 0.21], 0.012); two((d) => { bar(b, MAT.tyre, [0.44, 0.97, 0.21 * d], [0.53, 0.985, 0.21 * d], 0.015); bar(b, MAT.tyre, [0.53, 0.97, 0.21 * d], [0.5, 0.84, 0.215 * d], 0.012); }); }
  wheel(b, 0, -0.055, 0.085, 0.01, 9, 4, 0); // the chain ring, lifted from the ground to its axle
  for (let i = 0; i < b.code.length; i++) if (b.code[i] === 4 + 8 * MAT.tyre) b.pos[i * 3 + 1] += 0.28 - 0.085;
  two((d) => { bar(b, M, [0, 0.28, 0.07 * d], [0.17 * d, 0.28, 0.085 * d], 0.01, 2.5, 4); bar(b, MAT.tyre, [0.17 * d, 0.28, 0.095 * d], [0.17 * d, 0.28, 0.17 * d], 0.018, 2.5, 4); });
  bar(b, MAT.lamp, [0.44, 0.8, 0], [0.47, 0.8, 0], 0.02); bar(b, MAT.lamp, [-0.17, 0.8, 0], [-0.19, 0.8, 0], 0.018); return b;
}

export function person(k: Look, seed: number): Mesh {
  const b = new Body(), [sh, wa, hi, belly, li] = k.build ?? [1, 1, 1, 0, 1], { torso, skirt } = CHAIN;
  head(b, k.hair, k.hat ?? null, !!k.beard, k.glasses ?? 0, !!k.rings, seed);
  const sg = k.top === 'singlet';
  b.loft(torso, MAT.skin, 9, [...(sg ? [[1.235, 0.004, 0, 0.088, 0.135 * sh], [1.285, 0.002, 0, 0.078, 0.118 * sh], [1.318, -0.006, 0, 0.064, 0.082 * sh]] as Ring[] : [[1.285, 0.004, 0, 0.066, 0.088], [1.325, -0.006, 0, 0.061, 0.072]] as Ring[]), [1.35, -0.014, 0, 0.053, 0.053], [1.41, -0.018, 0, 0.05, 0.048, 0.9], [1.475, -0.032, 0, 0.05, 0.046, 0.8]], { capB: true });
  // the top: hem, waist, ribs, chest, shoulders, neck
  const loose = { jumper: 0.016, tee: 0.006, boxy: 0.02, crop: 0.024, jacket: 0.024, blazer: 0.022, shirt: 0.014, singlet: 0.005, coat: 0.018, dress: 0.002 }[k.top], tuck = k.bottom === 'mini' || k.bottom === 'midi' || k.top === 'dress' || k.top === 'coat' || k.top === 'blazer', hem = tuck ? 1.005 : { jumper: 0.985, tee: 0.93, boxy: 0.97, crop: 0.985, jacket: 0.885, blazer: 1, shirt: 0.89, singlet: 0.95, coat: 1, dress: 1 }[k.top];
  const tk = tuck && k.top !== 'crop' && k.top !== 'coat' && k.top !== 'blazer' && k.top !== 'jumper' && k.top !== 'boxy' ? 0.014 : 0, blouse = k.top === 'jumper' ? 0.014 : k.top === 'crop' ? 0.012 : 0;
  b.loft(torso, MAT.top, 12, [[hem, belly * 0.7, 0, (hem < 0.96 ? 0.116 * hi : 0.1 * wa) + loose + belly * 0.5 - tk, (hem < 0.96 ? 0.16 * hi : 0.133 * wa) + loose - tk], [hem + 0.035, belly * 0.8, 0, (hem < 0.96 ? 0.113 * hi : 0.1 * wa) + loose + blouse + belly * 0.5 - tk, (hem < 0.96 ? 0.155 * hi : 0.133 * wa) + loose + blouse - tk],
    [1.06, belly * 0.7 + 0.002, 0, 0.1 * wa + loose + blouse * 0.6 + belly * 0.5, 0.129 * wa + loose + blouse * 0.6], [1.15, 0.008 + belly * 0.25, 0, 0.11 + loose * 0.7, 0.147 * sh + loose * 0.6], [1.225, 0.006, 0, 0.11 + loose * 0.5, 0.15 * sh + loose * 0.3], ...(sg ? [[1.275, 0.002, 0, 0.088, 0.112 * sh], [1.308, 0, 0, 0.074, 0.088 * sh]] as Ring[] : [[1.28, 0, 0, 0.09 + loose * 0.3, 0.13 * sh], [1.318, -0.004, 0, 0.074, 0.092 * sh], [1.332, -0.004, 0, 0.066, 0.078]] as Ring[])], { lipA: !tuck, lipB: true, sq: 2.5 });
  if (k.top === 'coat' || k.top === 'blazer') { // straight from the shoulder, and long
    const E = k.top === 'coat' ? 0.4 : 0.79, x = 0.018; b.loft(skirt, MAT.top, 12, [[1.02, 0, 0, 0.1 * wa + x, 0.133 * wa + x], [0.93, 0, 0, 0.12 * hi + x, 0.162 * hi + x], ...([0.79, 0.66, 0.53, 0.4].filter((y) => y >= E).map((y): Ring => [y, 0, 0, 0.136 * hi + x + (0.79 - y) * 0.13, 0.174 * hi + x + (0.79 - y) * 0.11]))], { lipB: true, sq: 2.6 });
  }
  if (k.neck === 'funnel' || k.neck === 'roll') { const f = k.neck === 'funnel'; b.loft(torso, f ? MAT.top : MAT.inner, 10, f ? [[1.31, -0.002, 0, 0.08, 0.1], [1.34, -0.004, 0, 0.08, 0.084], [1.402, -0.004, 0, 0.078, 0.078]] : [[1.3, 0, 0, 0.07, 0.086], [1.335, -0.008, 0, 0.066, 0.07], [1.35, -0.012, 0, 0.062, 0.062], [1.385, -0.014, 0, 0.06, 0.059]], { lipB: true }); }
  if (k.neck === 'hood') b.loft(torso, MAT.top, 10, [[1.25, -0.085, 0, 0.05, 0.095, 0.9], [1.29, -0.09, 0, 0.07, 0.118], [1.34, -0.075, 0, 0.078, 0.11], [1.375, -0.055, 0, 0.066, 0.088]], { capA: true, lipB: true });
  // below the waist
  const leg = (d: number) => (d > 0 ? CHAIN.legL : CHAIN.legR), skirts = k.bottom === 'mini' || k.bottom === 'midi', mat = k.top === 'dress' || k.dress ? MAT.top : MAT.bottom;
  if (skirts) {
    const long = k.bottom === 'midi', H = long ? 0.3 : 0.66; b.loft(skirt, mat, 14, [[1.035, belly * 0.7, 0, 0.102 * wa + belly * 0.5, 0.134 * wa], [1, belly * 0.7, 0, 0.102 * wa + belly * 0.5, 0.134 * wa], [0.92, 0, 0, 0.122 * hi, 0.166 * hi], [(0.92 + H) / 2 + 0.02, 0, 0, long ? 0.165 : 0.144, long ? 0.196 : 0.185], ...(long ? [[0.46, 0, 0, 0.19, 0.212]] as Ring[] : []), [H, 0, 0, long ? 0.205 : 0.16, long ? 0.222 : 0.197]], { lipB: true });
  } else b.loft(torso, mat, 10, [[1.035, belly * 0.6, 0, 0.096 * wa + belly * 0.5, 0.127 * wa], [0.985, belly * 0.5, 0, 0.102 * wa + belly * 0.4, 0.136 * wa], [0.92, -0.004, 0, 0.113 * hi, 0.157 * hi], [0.875, -0.005, 0, 0.1 * hi, 0.143 * hi]], {});
  const end = { slim: 0.2, chinos: 0.13, wide: 0.085, baggy: 0.1, barrel: 0.13, capri: 0.3, jorts: 0.515, shorts: 0.56, leggings: 0.17, mini: 1, midi: 1 }[k.bottom];
  for (const d of [1, -1]) {
    const L = leg(d), z = 0.079 * d, g = li, wide = k.bottom === 'wide' || k.bottom === 'baggy', jo = k.bottom === 'jorts', sho = k.bottom === 'shorts', ch = k.bottom === 'chinos', x = k.bottom === 'baggy' ? 0.023 : wide ? 0.018 : ch ? 0.008 : 0;
    if (!skirts) {
      const R: Ring[] = [[0.9, -0.004, z * hi, 0.094 * hi, 0.08 * hi], [0.8, 0, z, 0.085 * hi, 0.077 * hi], [0.67, 0.004, z, 0.071 * g + x, 0.065 * g + x]];
      if (sho) R.push([end, 0.004, z, 0.073 * g, 0.068 * g]);
      else if (jo) R.push([end, 0.004, z, 0.082 * g, 0.075 * g]);
      else if (k.bottom === 'barrel') R.push([0.6, 0.008, z * 1.06, 0.088 * g, 0.084 * g], [0.475, 0.012, z * 1.1, 0.09 * g, 0.086 * g], [0.33, 0.004, z * 1.06, 0.078 * g, 0.073 * g], [0.2, -0.004, z, 0.058, 0.055], [end, -0.006, z, 0.05, 0.048]);
      else if (k.bottom === 'capri') R.push([0.53, 0.006, z, 0.056 * g, 0.052 * g], [0.475, 0.007, z, 0.054 * g, 0.049 * g], [0.38, -0.006, z, 0.053 * g, 0.049 * g], [end, -0.01, z, 0.052 * g, 0.047 * g]);
      else R.push([0.53, 0.006, z, 0.058 * g + x, 0.054 * g + x], [0.475, 0.007, z, 0.056 * g + x, 0.051 * g + x], [0.42, 0, z, 0.054 * g + x * 1.2, 0.05 * g + x * 1.2], [0.32, -0.01, z, 0.052 * g + x * 1.5, 0.047 * g + x * 1.5], [(0.32 + end) / 2, -0.008, z, 0.044 + x * 1.7, 0.041 + x * 1.7], [end + 0.03, -0.006, z, 0.039 + x * 1.9, 0.038 + x * 1.9], [end, -0.006, z, (k.paintLeg === 2 ? 0.046 : 0.039) + x * 2, (k.paintLeg === 2 ? 0.045 : 0.038) + x * 2]);
      b.loft(L, mat, 10, R, { lipB: true });
    }
    // what of the leg is bare
    const from = skirts ? 0.86 : end + 0.05, S: Ring[] = ([[0.86, 0, z, 0.076, 0.068], [0.67, 0.003, z, 0.064, 0.059], [0.53, 0.005, z, 0.05, 0.047], [0.475, 0.007, z, 0.049, 0.045], [0.42, 0, z, 0.046, 0.044], [0.33, -0.012, z, 0.05, 0.046], [0.22, -0.01, z, 0.036, 0.034], [0.15, -0.008, z, 0.028, 0.027], [0.08, -0.006, z, 0.029, 0.027]] as Ring[]).map(([y, a, c, u, w]) => [y, a, c, u * g, w * g] as Ring), i0 = S.findIndex((r) => r[0] < from);
    const cut = (y: number): Ring => { const j = Math.max(1, S.findIndex((r) => r[0] <= y)), A = S[j - 1], B = S[j], f = (A[0] - y) / (A[0] - B[0]); return A.map((v, q) => (v ?? 1) + ((B[q] ?? 1) - (v ?? 1)) * f) as Ring; };
    b.loft(L, MAT.skin, 8, [skirts ? S[0] : cut(Math.max(from, 0.1)), ...S.slice(skirts ? 1 : i0)], {});
    // shoes: generous, for they ground the figure
    const hi2 = { hitop: 0.15, sneaker: 0.095, chunky: 0.108, boot: 0.16, tall: 0.15, flat: 0.062 }[k.shoes], fat = k.shoes === 'flat' ? 0.9 : k.shoes === 'boot' || k.shoes === 'tall' ? 1.06 : k.shoes === 'chunky' ? 1.14 : 1, toe = k.shoes === 'flat' ? 0.038 : k.shoes === 'chunky' ? 0.07 : 0.056;
    b.along(L, MAT.shoe, z + 0.004 * d, [[-0.078, 0.012, hi2 * 0.72, 0.026 * fat, 0.85], [-0.062, 0, hi2, 0.038 * fat, 0.9], [-0.015, 0, hi2 + 0.006, 0.041 * fat, 0.95], [0.034, 0, hi2 * 0.9, 0.043 * fat, 0.85], [0.075, 0, toe + 0.022, 0.046 * fat, 0.75], [0.125, 0, toe + 0.004, 0.048 * fat, 0.75], [0.165, 0.002, toe - 0.006, 0.04 * fat, 0.7], [0.184, 0.01, toe - 0.02, 0.022 * fat, 0.7]]);
    if (k.shoes === 'tall') b.loft(L, MAT.shoe, 8, [[0.09, -0.012, z, 0.05, 0.043], [0.2, -0.008, z, 0.046, 0.043], [0.33, -0.01, z, 0.06, 0.055], [0.41, -0.004, z, 0.06, 0.055]], { lipB: true, care: 1.2 });
    // the arm: a sleeve over skin, a hand like a mitten, with a thumb
    const A = d > 0 ? CHAIN.armL : CHAIN.armR, sl = SLEEVE[k.top], w = loose * 0.8, aa = 0.178 * d * (0.4 + 0.6 * sh);
    const arm = (y: number): [number, number] => { const P = [[1.3, 0.046], [1.2, 0.042], [1.1, 0.037], [1.04, 0.034], [0.97, 0.034], [0.84, 0.021]]; for (let i = 1; i < P.length; i++) if (y >= P[i][0]) { const f = (P[i - 1][0] - y) / (P[i - 1][0] - P[i][0]); const r = (P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f) * (0.55 + 0.45 * li); return [r * 1.08, r]; } return [0.021, 0.02]; };
    const ring = (y: number, e: number): Ring => { const [u, v] = arm(y); return [y, 0, aa, u + e, v + e]; };
    // over the shoulder: rings that begin lying across the body, inside the collar, and turn as they go out until they lie
    // across the arm, so that the line from the neck runs to the shoulder's corner and down without a step
    const over = (e: number): Ring[] => { const u = 0.55 + 0.45 * li, z = (v: number) => v * d * sh; return [[1.248, 0, z(0.07), 0.05 * u + e * 0.5, 0.04 * u + e * 0.2, 1, 1.25], [1.257, 0, z(0.118), 0.056 * u + e * 0.8, 0.049 * u + e * 0.5, 1, 1.1], [1.235, 0, z(0.15), 0.052 * u + e, 0.049 * u + e * 0.8, 1, 0.72], [1.195, 0, aa * 0.965, 0.046 * u + e, 0.045 * u + e, 1, 0.28]]; };
    const stops = [1.14, 1.09, 1.065, 1.035, 1.0, 0.92, 0.86];
    if (!sg) b.loft(A, MAT.top, 9, [...over(0.007 + w * 0.8), ...stops.filter((y) => y > sl + 0.035).map((y) => ring(y, 0.008 + w)), ring(sl + 0.03, 0.009 + w + blouse * 0.5), ring(sl, 0.01 + w * (k.top === 'jumper' ? 0.4 : 1))], { capA: true, lipB: true });
    b.loft(A, MAT.skin, 8, [...(sg ? over(0) : [ring(sl + 0.03, 0)]), ...stops.filter((y) => sg || y < sl + 0.01).map((y) => ring(y, 0)), [0.83, 0, aa, 0.021, 0.017], [0.79, 0.004, aa, 0.036, 0.018], [0.745, 0.004, aa, 0.039, 0.017], [0.7, 0.002, aa - 0.004 * d, 0.033, 0.014], [0.665, 0, aa - 0.008 * d, 0.02, 0.011]], { capA: true, capB: true, care: 1.4 });
    b.loft(A, MAT.skin, 5, [[0.8, 0.03, aa, 0.014, 0.011], [0.765, 0.048, aa - 0.006 * d, 0.014, 0.011], [0.725, 0.053, aa - 0.01 * d, 0.01, 0.009]], { capA: true, capB: true });
  }
  for (const d of [1, -1]) b.loft(d > 0 ? CHAIN.armL : CHAIN.armR, MAT.phone, 4, [[0.66, 0.026, 0.178 * d * (0.4 + 0.6 * sh) - 0.01 * d, 0.006, 0.034], [0.8, 0.026, 0.178 * d * (0.4 + 0.6 * sh) - 0.01 * d, 0.006, 0.034]], { capA: true, capB: true, sq: 8 });
  if (k.aid) prop(b, k.aid);
  if (k.stick) { // its height here is only how far along it a point lies: the shader stands it on the ground, in the hand
    const z = -0.178 * (0.4 + 0.6 * sh); b.loft(CHAIN.armR, MAT.stick, 4, [[0.004, 0, z, 0.011, 0.011], [0.05, 0, z, 0.009, 0.009], [0.74, 0, z, 0.0095, 0.0095]], { capA: true, capB: true, care: 4 });
    b.along(CHAIN.armR, MAT.stick, z, [[-0.055, 0.735, 0.757, 0.012, 0.9], [0.05, 0.735, 0.757, 0.012, 0.9]]);
  }
  if (k.bag === 'pack') b.loft(torso, MAT.bag, 10, [[0.98, -0.165, 0, 0.055, 0.11], [1.0, -0.17, 0, 0.072, 0.13], [1.12, -0.175, 0, 0.078, 0.135], [1.25, -0.165, 0, 0.066, 0.125], [1.31, -0.145, 0, 0.04, 0.095]], { capA: true, capB: true, sq: 3.2 });
  if (k.bag === 'tote') b.loft(torso, MAT.bag, 8, [[0.72, -0.05, -0.215 * hi, 0.1, 0.03], [0.74, -0.05, -0.217 * hi, 0.13, 0.04], [0.87, -0.05, -0.212 * hi, 0.132, 0.036], [0.97, -0.05, -0.2 * hi, 0.125, 0.012]], { capA: true, lipB: true, sq: 4 });
  return b;
}

/** How tall adults in Australia are, in metres, mean and standard deviation: the means measured by the Australian Health Survey of
 *  2011-12 (175.6 and 161.8 cm, aged 18 and over; ABS 4364.0.55.001), the spread from the tenths cut off at each end in the
 *  National Health Survey of 2007-08 (men 166 and 185 cm, women 153 and 171; ABS 4841.0), which a bell curve gives with 7.4 and 7.0. */
export const HEIGHT = { man: [1.756, 0.074], woman: [1.618, 0.07] } as const;

/** The cast. Who is met how often is for mix.ts to say, by age and sex. */
export const CAST: Look[] = [
  { name: 'bob, round glasses, torn jeans', share: [1.3, 1, 0.5], hair: 'bob', top: 'jumper', bottom: 'slim', shoes: 'hitop', glasses: 1, paintTop: 1, paintLeg: 1, build: [0.95, 0.96, 1, 0, 0.94] },
  { name: 'printed shirt, pleated trousers', work: 1.2, man: true, hair: 'quiff', beard: true, top: 'boxy', bottom: 'wide', shoes: 'flat', paintTop: 6, paintLeg: 4, build: [1.1, 1.03, 0.97, 0, 1.06] },
  { name: 'topknot, spotted slip dress', share: [1, 1, 0.5], hair: 'bun', rings: true, top: 'singlet', bottom: 'midi', shoes: 'chunky', bag: 'tote', dress: true, paintTop: 13, build: [0.94, 0.92, 1, 0, 0.92] },
  { name: 'work jacket over stripes, barrel jeans', work: 0.8, share: [0.3, 0.9, 1.6], man: true, hair: 'fringe', top: 'jacket', bottom: 'barrel', shoes: 'sneaker', glasses: 2, paintTop: 14, build: [1.04, 1.08, 1.02, 0.02, 1] },
  { name: 'curls, funnel-neck jacket, barrel jeans', hair: 'curls', rings: true, top: 'crop', neck: 'funnel', bottom: 'barrel', shoes: 'chunky', paintTop: 16, build: [0.97, 0.95, 1.02, 0, 0.98] },
  { name: 'headscarf, trench coat, wide trousers', work: 2, hair: null, hat: 'scarf', top: 'coat', bottom: 'wide', shoes: 'flat', bag: 'tote', paintTop: 15, paintLeg: 4, build: [0.98, 1, 1.02, 0, 1] },
  { name: 'bucket hat, striped singlet, long shorts', share: [1.4, 0.8, 0.2], hair: 'long', hat: 'bucket', top: 'singlet', bottom: 'jorts', shoes: 'chunky', glasses: 3, paintTop: 9, paintLeg: 6, socks: true, build: [0.93, 0.93, 1, 0, 0.94] },
  { name: 'hi-vis, mullet and cap', work: 0.6, share: [0.4, 0.5, 0.5], man: true, hair: 'mullet', hat: 'cap', top: 'shirt', bottom: 'shorts', shoes: 'boot', paintTop: 4, paintLeg: 6, socks: true, build: [1.12, 1.08, 1, 0.01, 1.12] },
  { name: 'long coat, roll neck, dark glasses', work: 1.5, share: [0.7, 1, 1.4], hair: 'long', top: 'coat', neck: 'roll', bottom: 'barrel', shoes: 'boot', glasses: 3, paintTop: 10, build: [0.99, 0.98, 1, 0, 0.94] },
  { name: 'ponytail, running', share: [0.5, 0.6, 0.4], hair: 'pony', top: 'singlet', bottom: 'leggings', shoes: 'chunky', runner: true, paintTop: 7, paintLeg: 3, build: [0.95, 0.92, 0.96, 0, 0.95] },
  { name: 'schoolboy, big tee and a pack', man: true, hair: 'crop', hat: 'cap', top: 'boxy', bottom: 'jorts', shoes: 'chunky', bag: 'pack', paintTop: 8, socks: true, child: true, build: [0.9, 1.04, 0.94, 0, 0.95] },
  { name: 'bunches and dungarees', hair: 'bunches', top: 'tee', bottom: 'baggy', shoes: 'hitop', child: true, paintTop: 11, paintLeg: 2, build: [0.88, 1.03, 0.94, 0, 0.92] },
  { name: 'beanie, hooded jumper, cargo trousers', share: [1.5, 0.9, 0.3], man: true, hair: 'crop', hat: 'beanie', top: 'jumper', neck: 'hood', bottom: 'baggy', shoes: 'sneaker', paintTop: 12, paintLeg: 5, build: [1.06, 1, 0.96, 0, 1] },
  { name: 'mullet, open jacket, button skirt, tall boots', share: [1.3, 0.8, 0.2], hair: 'mullet', rings: true, top: 'crop', bottom: 'mini', shoes: 'tall', paintTop: 10, paintLeg: 6, build: [0.95, 0.95, 1, 0, 0.95] },
  { name: 'topknot, blazer, capri trousers', work: 3, share: [0.4, 1.2, 1.6], hair: 'bun', glasses: 1, top: 'blazer', neck: 'roll', bottom: 'capri', shoes: 'flat', bag: 'tote', paintTop: 10, build: [0.98, 0.95, 1.04, 0, 0.97] },
  { name: 'quiff, zip jacket, wide trousers', share: [1.5, 1, 0.5], man: true, hair: 'quiff', top: 'crop', bottom: 'wide', shoes: 'chunky', glasses: 3, paintTop: 7, paintLeg: 3, build: [1.05, 0.98, 0.95, 0, 0.98] },
  { name: 'curly top, striped tee, long shorts', share: [1.4, 1, 0.5], man: true, hair: 'curls', top: 'boxy', bottom: 'jorts', shoes: 'sneaker', paintTop: 2, socks: true, build: [1.04, 0.98, 0.95, 0, 1] },
  { name: 'cropped hair, blazer, pressed trousers', work: 3, share: [0.4, 1.1, 1.5], man: true, hair: 'crop', glasses: 1, top: 'blazer', bottom: 'chinos', shoes: 'flat', paintTop: 10, paintLeg: 4, build: [1.08, 1.04, 0.97, 0.01, 1.02] },
  { name: 'fringe, big tee, chinos and a pack', share: [1.4, 1.1, 0.7], man: true, hair: 'crop', top: 'boxy', bottom: 'chinos', shoes: 'hitop', bag: 'pack', paintTop: 8, paintLeg: 2, build: [1.03, 0.97, 0.94, 0, 0.96] },
  { name: 'running, in shorts', share: [0.5, 0.6, 0.5], man: true, hair: 'quiff', top: 'tee', bottom: 'shorts', shoes: 'chunky', runner: true, paintTop: 7, paintLeg: 3, socks: true, build: [1.05, 0.95, 0.93, 0, 1] },
  { name: 'shirt and jumper, pressed trousers, a stick', man: true, old: true, stick: true, hair: 'fringe', glasses: 2, top: 'jacket', bottom: 'chinos', shoes: 'sneaker', paintTop: 10, paintLeg: 4, build: [0.99, 1.1, 1.02, 0.025, 0.94] },
  { name: 'set hair, quilted jacket, capri trousers', old: true, hair: 'waves', rings: true, glasses: 1, top: 'crop', neck: 'funnel', bottom: 'capri', shoes: 'chunky', bag: 'tote', paintTop: 17, build: [0.95, 1.08, 1.05, 0.015, 0.95] },
  { name: 'bucket hat, striped polo, shorts and long socks', man: true, old: true, hair: 'crop', hat: 'bucket', top: 'shirt', bottom: 'shorts', shoes: 'chunky', paintTop: 2, paintLeg: 6, socks: true, build: [1.02, 1.14, 1.03, 0.035, 0.96] },
  { name: 'silver topknot, printed shirt, wide linen', old: true, hair: 'bun', rings: true, glasses: 3, top: 'boxy', bottom: 'wide', shoes: 'flat', paintTop: 6, build: [0.95, 1.02, 1.03, 0.01, 0.94] },
  { name: 'knit, pressed trousers, a big bag', share: [0.5, 1, 1.4], work: 3, hair: 'bob', top: 'jumper', neck: 'roll', bottom: 'wide', shoes: 'flat', bag: 'tote', paintLeg: 4, build: [0.97, 0.98, 1.02, 0, 0.97] },
  { name: 'shirt, pressed trousers and a pack', share: [0.6, 1, 1], work: 3, man: true, hair: 'quiff', top: 'shirt', bottom: 'chinos', shoes: 'flat', bag: 'pack', paintTop: 5, paintLeg: 4, build: [1.04, 1.02, 0.96, 0.005, 0.98] },
  { name: 'open jacket, roll neck, a walking frame', old: true, aid: 'frame', hair: 'waves', glasses: 2, top: 'jacket', neck: 'roll', bottom: 'capri', shoes: 'sneaker', paintTop: 10, build: [0.95, 1.1, 1.06, 0.02, 0.95] },
  { name: 'striped jumper, a wheelchair', man: true, aid: 'chair', hair: 'crop', beard: true, top: 'jumper', bottom: 'slim', shoes: 'hitop', paintTop: 12, build: [1.1, 1, 0.95, 0, 1.04] },
  { name: 'zip jacket, wide trousers, a powered chair', aid: 'power', hair: 'bob', glasses: 2, rings: true, top: 'crop', neck: 'funnel', bottom: 'wide', shoes: 'flat', paintTop: 16, build: [0.98, 1.04, 1.02, 0.01, 0.97] },
  { name: 'striped shirt, barrel jeans, a pram', aid: 'pram', hair: 'pony', top: 'boxy', bottom: 'barrel', shoes: 'sneaker', paintTop: 9, build: [0.97, 1, 1.02, 0.005, 0.97] },
  { name: 'work jacket, chinos, a pram', man: true, aid: 'pram', hair: 'crop', beard: true, hat: 'cap', top: 'jacket', bottom: 'chinos', shoes: 'sneaker', paintTop: 14, build: [1.05, 1.04, 0.98, 0.015, 1] },
  { name: 'straw hat, spotted dress, canvas shoes', old: true, hair: 'bob', hat: 'straw', glasses: 1, top: 'tee', bottom: 'midi', shoes: 'sneaker', dress: true, paintTop: 13, build: [0.95, 1.08, 1.05, 0.015, 0.95] },
  { name: 'cap, zip jacket, pressed trousers', man: true, old: true, hair: 'crop', hat: 'cap', beard: true, top: 'crop', bottom: 'chinos', shoes: 'sneaker', paintTop: 16, paintLeg: 4, build: [1.02, 1.12, 1.02, 0.03, 0.97] },
  { name: 'helmet, knit, slim jeans and a pack', ride: 'any', hair: 'bob', hat: 'helmet', top: 'jumper', bottom: 'slim', shoes: 'sneaker', bag: 'pack', paintLeg: 2, build: [0.97, 0.97, 1, 0, 0.96] },
  { name: 'helmet, shirt, chinos turned up and a pack', ride: 'any', man: true, hair: 'crop', hat: 'helmet', glasses: 2, top: 'shirt', bottom: 'chinos', shoes: 'sneaker', bag: 'pack', paintTop: 5, paintLeg: 2, build: [1.05, 1.03, 0.97, 0.01, 1] },
  { name: 'helmet, racing top and shorts', ride: 'road', man: true, hair: 'crop', hat: 'helmet', glasses: 3, top: 'tee', bottom: 'shorts', shoes: 'sneaker', paintTop: 7, paintLeg: 3, socks: true, build: [1.03, 1.03, 0.94, 0.01, 1] },
  { name: 'helmet, racing top and tights', ride: 'road', hair: 'pony', hat: 'helmet', glasses: 3, top: 'tee', bottom: 'leggings', shoes: 'sneaker', paintTop: 7, paintLeg: 3, build: [0.97, 0.95, 0.97, 0, 0.97] },
  { name: 'helmet, zip jacket, shorts', ride: 'any', man: true, hair: 'crop', hat: 'helmet', beard: true, top: 'crop', bottom: 'shorts', shoes: 'sneaker', paintTop: 16, socks: true, build: [1.05, 1.1, 1, 0.025, 1] },
  { name: 'helmet, hooded jumper, cargo trousers', ride: 'any', man: true, hair: 'mullet', hat: 'helmet', top: 'jumper', neck: 'hood', bottom: 'baggy', shoes: 'chunky', paintTop: 12, paintLeg: 5, build: [1.04, 1, 0.96, 0, 1] },
];
