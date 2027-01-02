import * as THREE from 'three';

/** Procedural miniatures. Forward is -Z, origin on the ground at the centre, metres.
 *  Vertex colour alpha = how much the instance livery tints that part; `glow`: 0 none, 1 cabin windows, 2 headlamp, 3 tail, 4/5 red/green nav, 6 strobe, 7 deck lights */
export class B {
  p: number[] = []; n: number[] = []; c: number[] = []; g: number[] = [];
  private tri(a: number[], b: number[], c: number[], col: number[], tint: number, glow: number) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(n[0], n[1], n[2]) || 1;
    for (const q of [a, b, c]) { this.p.push(...q); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.c.push(...col, tint); this.g.push(glow); }
  }
  quad(a: number[], b: number[], c: number[], d: number[], col: number[], tint = 0, glow = 0) { this.tri(a, b, c, col, tint, glow); this.tri(a, c, d, col, tint, glow); return this; }
  /** a quad, or a triangle, wound to face away from `inside` */
  out(p: number[][], col: number[], inside: number[], glow = 0) {
    const [a, b, c, d] = p, u = d ? [c[0] - a[0], c[1] - a[1], c[2] - a[2]] : [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = d ? [d[0] - b[0], d[1] - b[1], d[2] - b[2]] : [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], m = p.reduce((s, q) => [s[0] + q[0] / p.length, s[1] + q[1] / p.length, s[2] + q[2] / p.length], [0, 0, 0]);
    const q = n[0] * (m[0] - inside[0]) + n[1] * (m[1] - inside[1]) + n[2] * (m[2] - inside[2]) >= 0 ? p : [...p].reverse();
    this.tri(q[0], q[1], q[2], col, 0, glow); if (q.length === 4) this.tri(q[0], q[2], q[3], col, 0, glow); return this;
  }
  /** box with optional taper of the top: tx,tz shrink the top face, dz shifts it */
  box(x: number, y: number, z: number, w: number, h: number, l: number, hex: string, o: { tint?: number; glow?: number; tx?: number; tz?: number; dz?: number } = {}) {
    const k = new THREE.Color(hex), col = [k.r, k.g, k.b], { tint = 0, glow = 0, tx = 0, tz = 0, dz = 0 } = o, X = w / 2, Z = l / 2, a = [x - X, y, z - Z], b = [x + X, y, z - Z], c = [x + X, y, z + Z], d = [x - X, y, z + Z], A = [x - X + tx, y + h, z - Z + tz + dz], B_ = [x + X - tx, y + h, z - Z + tz + dz], C = [x + X - tx, y + h, z + Z - tz + dz], D = [x - X + tx, y + h, z + Z - tz + dz];
    this.quad(A, D, C, B_, col, tint, glow); this.quad(a, A, B_, b, col, tint, glow); this.quad(b, B_, C, c, col, tint, glow); this.quad(c, C, D, d, col, tint, glow); this.quad(d, D, A, a, col, tint, glow); return this;
  }
  /** lathe along Z: rings of [z, radius, yCentre, squash] */
  tube(x: number, rings: [number, number, number, number?][], seg: number, hex: string | ((i: number, j: number) => string), o: { tint?: number | ((i: number, j: number) => number); glow?: (i: number, j: number) => number } = {}) {
    for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < seg; j++) {
      const P = (r: [number, number, number, number?], k: number) => { const a = (k / seg) * Math.PI * 2; return [x + Math.sin(a) * r[1], r[2] + Math.cos(a) * r[1] * (r[3] ?? 1), r[0]]; }, k = new THREE.Color(typeof hex === 'string' ? hex : hex(i, j));
      this.quad(P(rings[i], j), P(rings[i + 1], j), P(rings[i + 1], j + 1), P(rings[i], j + 1), [k.r, k.g, k.b], typeof o.tint === 'function' ? o.tint(i, j) : (o.tint ?? 0), o.glow?.(i, j) ?? 0);
    } return this;
  }
  flat(pts: number[][], th: number, hex: string, tint = 0) { const k = new THREE.Color(hex), c = [k.r, k.g, k.b]; for (let i = 1; i < pts.length - 1; i++) { this.tri(pts[0], pts[i + 1], pts[i], c, tint, 0); const D = (q: number[]) => [q[0], q[1] - th, q[2]]; this.tri(D(pts[0]), D(pts[i]), D(pts[i + 1]), c, tint, 0); } return this; }
  fin(pts: number[][], hex: string, tint = 0) { const k = new THREE.Color(hex), c = [k.r, k.g, k.b]; for (let i = 1; i < pts.length - 1; i++) { this.tri(pts[0], pts[i], pts[i + 1], c, tint, 0); this.tri(pts[0], pts[i + 1], pts[i], c, tint, 0); } return this; }
  build() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('col', new THREE.Float32BufferAttribute(this.c, 4)); g.setAttribute('glow', new THREE.Float32BufferAttribute(this.g, 1)); g.computeBoundingBox(); return g; }
}

export type V3 = number[];
export const rgb = (hex: string) => { const k = new THREE.Color(hex); return [k.r, k.g, k.b]; };
export const centre = (ps: V3[]) => ps.reduce((m, p) => [m[0] + p[0] / ps.length, m[1] + p[1] / ps.length, m[2] + p[2] / ps.length], [0, 0, 0]);
/** Rings of points (closed, each as many) skinned in turn, every face wound away from the middle of its two rings; the first and
 *  last rings capped in cap0 and cap1 when given. */
export function loft(b: B, rings: V3[][], hex: (j: number) => string, o: { cap0?: string; cap1?: string; glow?: number } = {}) {
  for (let i = 0; i < rings.length - 1; i++) { const A = rings[i], C = rings[i + 1], m = centre([...A, ...C]), n = A.length; for (let j = 0; j < n; j++) { const k = (j + 1) % n; b.out([A[j], A[k], C[k], C[j]], rgb(hex(j)), m, o.glow); } }
  const cap = (R: V3[], other: V3[], hex?: string) => { if (!hex) return; const c = centre(R), m = centre(other), k = rgb(hex); for (let j = 0; j < R.length; j++) b.out([c, R[j], R[(j + 1) % R.length]], k, m); };
  cap(rings[0], rings[1], o.cap0); cap(rings[rings.length - 1], rings[rings.length - 2], o.cap1);
}
/** A simple hull, L by W, its rail H above the water. */
export function hull(b: B, L: number, W: number, H: number, hex: string, tint = 0, bow = 0.28) { const k = new THREE.Color(hex), c = [k.r, k.g, k.b], st = L / 2, n = 6, rail: number[][] = []; for (let i = 0; i <= n; i++) { const t = i / n; rail.push([(W / 2) * Math.sqrt(1 - (1 - t) ** 2), H * (1 + 0.28 * (1 - t) ** 2), -L / 2 + t * L * bow]); } rail.push([W / 2, H, st]); for (let i = 0; i < rail.length - 1; i++) { const [a, d] = [rail[i], rail[i + 1]], lo = (q: number[]) => [q[0] * 0.8, -1.5, q[2] + (q[2] < -L / 2 + L * bow ? L * 0.02 : 0)]; b.quad(a, d, lo(d), lo(a), c, tint); const m = (q: number[]) => [-q[0], q[1], q[2]]; b.quad(m(d), m(a), m(lo(a)), m(lo(d)), c, tint); b.quad(a, m(a), m(d), d, [0.42, 0.38, 0.33], 0); } b.quad([W / 2, H, st], [-W / 2, H, st], [-W * 0.4, -1.5, st], [W * 0.4, -1.5, st], c, tint); }
/** The side lights: red to port, green to starboard. */
export function lights(b: B, x: number, y: number, z: number) { b.box(-x, y, z, 0.3, 0.3, 0.4, '#f00', { glow: 4 }).box(x, y, z, 0.3, 0.3, 0.4, '#0f0', { glow: 5 }); }
