/** A figure's mesh made coarser step by step, so that it can be drawn with as many triangles as its size on the screen deserves
 *  and pass from one count to the next without a jump.
 *
 *  Edges are collapsed cheapest first, by Garland and Heckbert's quadric error, each to the point that fits the planes round it
 *  best, so that a limb keeps its thickness as it loses its sides. The chain is cut into levels. Every vertex of a level carries
 *  where it stands and where the vertex it becomes stands in the next level (`next`): slide each from the first to the second and
 *  the finer mesh turns into the coarser exactly, and only then is the coarser drawn instead (Hoppe's geomorph; Sander and
 *  Mitchell's progressive buffers, 2005). Parts of different material never share a vertex, so no colour runs. */
export interface Mesh { pos: number[]; /** chain and material, folk-gl.ts says how */ code: number[]; shade: number[]; tri: number[]; /** how much an error matters here */ care: number[]; /** how much it matters that a point stays at its height: a knee, an elbow, a sole, whose loss shows only when the body moves */ hold: number[] }
export interface Level { /** x y z code */ a: Float32Array; /** the next level's x y z, and both shades */ b: Float32Array; shade: Float32Array; index: Uint16Array; tris: number; verts: number; /** how far, in metres, the level strays from the full mesh */ err: number }

type Q = Float64Array; // the ten numbers of a symmetric 4x4
const quad = (a: number, b: number, c: number, d: number, w: number): Q => Float64Array.of(a * a * w, a * b * w, a * c * w, a * d * w, b * b * w, b * c * w, b * d * w, c * c * w, c * d * w, d * d * w);
const addTo = (p: Q, q: Q) => { for (let i = 0; i < 10; i++) p[i] += q[i]; };
const at = (q: Q, x: number, y: number, z: number) => q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9];
/** the point where a quadric is least, or null where its planes do not meet in one */
function least(q: Q): [number, number, number] | null {
  const [a, b, c, d, e, f, g, h, i] = q, A = e * h - f * f, B = c * f - b * h, C = b * f - c * e, det = a * A + b * B + c * C;
  if (Math.abs(det) < 1e-7 * Math.pow(a + e + h, 3)) return null;
  const D = a * h - c * c, E = b * c - a * f, F = a * e - b * b; return [-(A * d + B * g + C * i) / det, -(B * d + D * g + E * i) / det, -(C * d + E * g + F * i) / det];
}

export function simplify(m: Mesh, targets: number[]): Level[] {
  const n = m.code.length, P = Float64Array.from(m.pos), sh = Float64Array.from(m.shade), T: (number[] | null)[] = [], of: Set<number>[] = Array.from({ length: n }, () => new Set()), q: Q[] = Array.from({ length: n }, () => new Float64Array(10)), W = new Float64Array(n), hold = Float64Array.from(m.hold);
  const into = Int32Array.from({ length: n }, (_, i) => i), root = (i: number) => { while (into[i] !== i) i = into[i]; return i; }, ver = new Int32Array(n);
  for (let i = 0; i < m.tri.length; i += 3) { const t = m.tri.slice(i, i + 3); if (t[0] === t[1] || t[1] === t[2] || t[0] === t[2]) continue; t.forEach((v) => of[v].add(T.length)); T.push(t); }
  const nrm = (a: number[], b: number[], c: number[]) => { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]; return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; }, p = (i: number) => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]];
  const edges = new Map<number, number>(), key = (a: number, b: number) => (a < b ? a * n + b : b * n + a);
  for (const t of T as number[][]) {
    const N = nrm(p(t[0]), p(t[1]), p(t[2])), l = Math.hypot(...N); if (l < 1e-12) continue; const [a, b, c] = N.map((x) => x / l), s = p(t[0]), w = (l / 2) * m.care[t[0]] ** 2;
    for (const v of t) { addTo(q[v], quad(a, b, c, -(a * s[0] + b * s[1] + c * s[2]), w)); W[v] += l / 2; }
    for (let k = 0; k < 3; k++) { const e = key(t[k], t[(k + 1) % 3]); edges.set(e, (edges.get(e) ?? 0) + 1); }
  }
  // an open edge (a hem, a cuff) holds its line with a plane standing on it
  for (const t of T as number[][]) for (let k = 0; k < 3; k++) {
    const a = t[k], b = t[(k + 1) % 3]; if (edges.get(key(a, b)) !== 1) continue;
    const N = nrm(p(t[0]), p(t[1]), p(t[2])), A = p(a), B = p(b), d = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], c = [d[1] * N[2] - d[2] * N[1], d[2] * N[0] - d[0] * N[2], d[0] * N[1] - d[1] * N[0]], l = Math.hypot(...c) || 1, w = 4 * (d[0] ** 2 + d[1] ** 2 + d[2] ** 2);
    for (const v of [a, b]) addTo(q[v], quad(c[0] / l, c[1] / l, c[2] / l, -(c[0] * A[0] + c[1] * A[1] + c[2] * A[2]) / l, w));
  }
  interface H { e: number; u: number; v: number; vu: number; vv: number; x: number[] }
  const heap: H[] = [], push = (h: H) => { let i = heap.push(h) - 1; while (i) { const j = (i - 1) >> 1; if (heap[j].e <= h.e) break; heap[i] = heap[j]; i = j; } heap[i] = h; };
  const pop = () => { const top = heap[0], h = heap.pop()!; if (heap.length) { let i = 0; for (;;) { let j = 2 * i + 1; if (j >= heap.length) break; if (j + 1 < heap.length && heap[j + 1].e < heap[j].e) j++; if (heap[j].e >= h.e) break; heap[i] = heap[j]; i = j; } heap[i] = h; } return top; };
  const offer = (u: number, v: number) => {
    const Z = new Float64Array(10); addTo(Z, q[u]); addTo(Z, q[v]); const A = p(u), B = p(v), M = [0, 1, 2].map((k) => (A[k] + B[k]) / 2), L = Math.hypot(A[0] - B[0], A[1] - B[1], A[2] - B[2]);
    let x = least(Z) as number[] | null; if (x && Math.hypot(x[0] - M[0], x[1] - M[1], x[2] - M[2]) > L * 0.75) x = null;
    if (!x) x = [A, B, M].sort((s, t) => at(Z, s[0], s[1], s[2]) - at(Z, t[0], t[1], t[2]))[0];
    // what the planes miss, a little for the edge's length, so that flat places lose their longest slivers last
    push({ e: Math.sqrt(Math.max(at(Z, x[0], x[1], x[2]), 0) / (W[u] + W[v] + 1e-9)) + L * 0.012 + hold[u] * Math.abs(x[1] - A[1]) + hold[v] * Math.abs(x[1] - B[1]), u, v, vu: ver[u], vv: ver[v], x });
  };
  for (const e of edges.keys()) offer(Math.floor(e / n), e % n);
  let live = T.length, err = 0; const shots: { tri: number[][]; P: Float64Array; sh: Float64Array; into: Int32Array; err: number }[] = [];
  const shot = () => shots.push({ tri: (T.filter(Boolean) as number[][]).map((t) => t.slice()), P: P.slice(), sh: sh.slice(), into: into.slice(), err });
  shot(); let k = 0;
  while (k < targets.length && heap.length) {
    const h = pop(), { u, v } = h; if (into[u] !== u || into[v] !== v || ver[u] !== h.vu || ver[v] !== h.vv) continue;
    const near = (i: number) => { const s = new Set<number>(); for (const t of of[i]) for (const w of T[t]!) if (w !== i) s.add(w); return s; }, nu = near(u), nv = near(v); if (!nu.has(v)) continue;
    const shared = [...of[u]].filter((t) => T[t]!.includes(v)); let common = 0; for (const w of nu) if (nv.has(w)) common++; // a collapse that would pinch a tube shut is refused, but not where the tube is a wire, whose rims could otherwise never go
    if (common > shared.length && Math.hypot(P[u * 3] - P[v * 3], P[u * 3 + 1] - P[v * 3 + 1], P[u * 3 + 2] - P[v * 3 + 2]) > 0.03) continue;
    // no triangle may turn over
    let over = false; for (const i of [u, v]) for (const t of of[i]) { const tt = T[t]!; if (tt.includes(u) && tt.includes(v)) continue; const a = tt.map(p), b = tt.map((w) => (w === i ? h.x : p(w))), A = nrm(a[0], a[1], a[2]), B = nrm(b[0], b[1], b[2]), la = Math.hypot(...A), lb = Math.hypot(...B); if (la > 1e-9 && (A[0] * B[0] + A[1] * B[1] + A[2] * B[2]) < 0.15 * la * lb) over = true; }
    if (over) { if (of[u].size + of[v].size > 8) continue; }
    err = Math.max(err, h.e); into[v] = u; ver[u]++; for (let c = 0; c < 3; c++) P[u * 3 + c] = h.x[c]; sh[u] = (sh[u] * W[u] + sh[v] * W[v]) / (W[u] + W[v] + 1e-12); addTo(q[u], q[v]); W[u] += W[v]; hold[u] = Math.max(hold[u], hold[v]);
    for (const t of shared) { for (const w of T[t]!) of[w].delete(t); T[t] = null; live--; }
    for (const t of [...of[v]]) { T[t] = T[t]!.map((w) => (w === v ? u : w)); of[u].add(t); } of[v].clear();
    for (const w of near(u)) offer(u, w);
    while (k < targets.length && live <= targets[k]) { shot(); k++; }
  }
  return shots.map((s, i) => {
    const nx = shots[Math.min(i + 1, shots.length - 1)], id = new Map<number, number>(), index: number[] = [], a: number[] = [], b: number[] = [], shade: number[] = [];
    for (const t of s.tri) for (const v of t) {
      let j = id.get(v); if (j === undefined) { j = id.size; id.set(v, j); let r = v; while (nx.into[r] !== r) r = nx.into[r]; a.push(s.P[v * 3], s.P[v * 3 + 1], s.P[v * 3 + 2], m.code[v]); b.push(nx.P[r * 3], nx.P[r * 3 + 1], nx.P[r * 3 + 2]); shade.push(s.sh[v], nx.sh[r]); }
      index.push(j);
    }
    return { a: new Float32Array(a), b: new Float32Array(b), shade: new Float32Array(shade), index: new Uint16Array(index), tris: index.length / 3, verts: id.size, err: s.err };
  });
}
