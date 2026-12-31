import * as THREE from 'three';
import { flag } from '../engine/flags.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../engine/env.ts';
import { SEL_DROP, SEL_FRAG, maskMaterial } from '../engine/select.ts';
import { GLASS, UNDER } from './depth.ts';

/** Procedural miniatures. Forward is -Z, origin on the ground at the centre, metres.
 *  Vertex colour alpha = how much the instance livery tints that part; `glow`: 0 none, 1 cabin windows, 2 headlamp, 3 tail, 4/5 red/green nav, 6 strobe, 7 deck lights */
class B {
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
const glass = '#20262c', dark = '#2b2d30', steel = '#b9bec2', white = '#f1efe9';
function railcar(l: number, w: number, h: number, body: string, band: 'full' | 'stripe', roof = '#8d9194') {
  const b = new B(); b.box(0, 0.3, 0, w * 0.8, 0.8, l * 0.94, dark); b.box(0, 1.0, 0, w, h - 1.25, l, body, { tint: band === 'full' ? 0.85 : 0 }); b.box(0, h - 0.25, 0, w, 0.45, l, roof, { tx: 0.45, tz: 0.2 });
  b.box(0, h * 0.5, 0, w + 0.06, h * 0.24, l * 0.95, glass, { glow: 1 }); if (band === 'stripe') b.box(0, 1.15, 0, w + 0.08, 0.5, l * 0.995, '#ffffff', { tint: 1 });
  b.box(0, h * 0.46, -l / 2 - 0.04, w * 0.8, h * 0.3, 0.1, glass); b.box(-w * 0.3, 1.2, -l / 2 - 0.06, 0.4, 0.3, 0.14, '#fff', { glow: 2 }).box(w * 0.3, 1.2, -l / 2 - 0.06, 0.4, 0.3, 0.14, '#fff', { glow: 2 }); b.box(-w * 0.3, 1.2, l / 2 + 0.06, 0.4, 0.3, 0.14, '#a00', { glow: 3 }).box(w * 0.3, 1.2, l / 2 + 0.06, 0.4, 0.3, 0.14, '#a00', { glow: 3 });
  for (const z of [-0.28, 0, 0.28]) b.box(0, h + 0.12, z * l, w * 0.5, 0.28, l * 0.12, '#73777a'); return b;
}
/** Sydney's double-deck electric car: stainless body, two window bands, the livery as a stripe under the upper deck. */
function doubledeck(l: number) {
  const w = 3.0, h = 4.4, b = new B(); b.box(0, 0.3, 0, w * 0.8, 0.6, l * 0.94, dark); b.box(0, 0.6, 0, w, h - 0.85, l, '#c4c8ca'); b.box(0, h - 0.25, 0, w, 0.45, l, '#8d9194', { tx: 0.5, tz: 0.2 });
  b.box(0, 1.2, 0, w + 0.06, 0.8, l * 0.6, glass, { glow: 1 }).box(0, 2.75, 0, w + 0.06, 0.8, l * 0.6, glass, { glow: 1 }); b.box(0, 2.2, 0, w + 0.08, 0.35, l * 0.995, '#ffffff', { tint: 1 });
  for (const z of [-0.4, 0.4]) b.box(0, 1.9, z * l, w + 0.06, 0.5, l * 0.09, glass, { glow: 1 });
  b.box(0, h * 0.5, -l / 2 - 0.04, w * 0.8, h * 0.26, 0.1, glass); b.box(0, 0.7, -l / 2 - 0.05, w * 0.9, 1.1, 0.08, '#f2c200'); for (const s of [-1, 1]) b.box(s * w * 0.3, 1.1, -l / 2 - 0.08, 0.4, 0.3, 0.14, '#fff', { glow: 2 }).box(s * w * 0.3, 1.1, l / 2 + 0.06, 0.4, 0.3, 0.14, '#a00', { glow: 3 });
  for (const z of [-0.3, 0.3]) b.box(0, h + 0.15, z * l, 0.5, 0.5, 1.6, '#555'); return b;
}
function bus(l: number, artic: boolean, tint: number) {
  const b = new B(), seg = artic ? [[-l * 0.21, l * 0.56], [l * 0.295, l * 0.39]] : [[0, l]]; if (artic) b.box(0, 0.6, l * 0.085, 2.3, 2.4, 1.2, '#333');
  for (const [z, L] of seg) { b.box(0, 0.25, z, 2.45, 0.75, L * 0.98, dark); b.box(0, 0.7, z, 2.55, 2.25, L, white, { tint: 0 }); b.box(0, 0.75, z, 2.6, 0.62, L * 1.002, '#ffffff', { tint }); b.box(0, 1.55, z, 2.6, 0.95, L * 0.96, glass, { glow: 1 }); b.box(0, 2.95, z, 2.4, 0.22, L * 0.94, '#ffffff', { tint: tint * 0.8, tx: 0.15 }); b.box(0, 3.15, z + L * 0.12, 1.5, 0.28, L * 0.2, '#8a8d8f'); }
  b.box(0, 1.35, -l / 2 - 0.03, 2.3, 1.35, 0.08, glass); b.box(0, 2.6, -l / 2 - 0.05, 1.7, 0.28, 0.08, '#f5a623', { glow: 1 }); for (const s of [-0.9, 0.9]) b.box(s, 0.75, -l / 2 - 0.05, 0.35, 0.25, 0.1, '#fff', { glow: 2 }).box(s, 0.9, l / 2 + 0.05, 0.3, 0.35, 0.1, '#a00', { glow: 3 }); return b;
}
function airliner(L: number, span: number, r: number, engines: number, o: { tProp?: boolean; tTail?: boolean; hump?: boolean } = {}) {
  const b = new B(), y = r + 1.2; b.tube(0, [[-L / 2, r * 0.08, y - r * 0.18], [-L * 0.47, r * 0.55, y - r * 0.08], [-L * 0.42, r * 0.88, y], [-L * 0.36, r, y], [L * 0.22, r, y], [L * 0.38, r * 0.62, y + r * 0.25], [L / 2, r * 0.12, y + r * 0.55]], 10, (i, j) => (i === 1 && (j === 0 || j === 9) ? glass : j >= 4 && j <= 5 ? '#c9cdd0' : white), { tint: (i) => (i >= 5 ? 0.9 : 0), glow: (i, j) => ((j === 2 || j === 7) && i >= 2 && i <= 4 ? 1 : 0) });
  const rc = L * 0.17, tc = rc * 0.3, sw = span * 0.23, z0 = -L * 0.1; for (const s of [-1, 1]) { b.flat(s > 0 ? [[0, y - r * 0.5, z0], [0, y - r * 0.5, z0 + rc], [s * span / 2, y + r * 0.15, z0 + sw + tc], [s * span / 2, y + r * 0.15, z0 + sw]] : [[0, y - r * 0.5, z0], [s * span / 2, y + r * 0.15, z0 + sw], [s * span / 2, y + r * 0.15, z0 + sw + tc], [0, y - r * 0.5, z0 + rc]], r * 0.14, '#cdd1d4'); b.box(s * span / 2, y + r * 0.1, z0 + sw + tc * 0.4, 0.5, 0.5, 0.8, '#fff', { glow: s < 0 ? 4 : 5 });
    const ty = o.tTail ? y + r * 3.1 : y + r * 0.5, ts = span * 0.17, tz = L * 0.37; b.flat(s > 0 ? [[0, ty, tz], [0, ty, tz + rc * 0.5], [s * ts, ty, tz + rc * 0.7], [s * ts, ty, tz + rc * 0.45]] : [[0, ty, tz], [s * ts, ty, tz + rc * 0.45], [s * ts, ty, tz + rc * 0.7], [0, ty, tz + rc * 0.5]], r * 0.1, '#cdd1d4');
    if (o.tProp) { b.tube(s * span * 0.2, [[z0 - 2.2, 0.15, y + r * 0.2], [z0 - 1.6, r * 0.42, y + r * 0.2], [z0 + rc * 0.5, r * 0.36, y + r * 0.2]], 8, '#d9dcde'); b.tube(s * span * 0.2, [[z0 - 1.9, 1.9, y + r * 0.2], [z0 - 1.85, 0.1, y + r * 0.2]], 10, '#7c8084'); }
    else if (o.tTail) b.tube(s * r * 1.5, [[L * 0.2, r * 0.4, y + r * 0.5], [L * 0.26, r * 0.48, y + r * 0.5], [L * 0.36, r * 0.3, y + r * 0.5]], 8, '#d4d7d9', { tint: 0.4 });
    else for (let e = 0; e < engines / 2; e++) { const ex = s * span * (0.17 + e * 0.13), ez = z0 + sw * (0.36 + e * 0.26) - L * 0.03; b.tube(ex, [[ez - r * 0.95, r * 0.5, y - r * 0.85], [ez - r * 0.5, r * 0.58, y - r * 0.85], [ez + r * 0.6, r * 0.46, y - r * 0.85], [ez + r * 1.1, r * 0.2, y - r * 0.85]], 9, '#d9dcdf', { tint: 0.35 }); } }
  b.fin([[0, y + r * 0.5, L * 0.28], [0, y + r * 3.3, L * 0.44], [0, y + r * 3.3, L * 0.5], [0, y + r * 0.6, L * 0.45]], white, 1); b.box(0, y - r - 0.15, 0, 0.5, 0.3, 0.8, '#f33', { glow: 6 }).box(0, y + r, -L * 0.05, 0.4, 0.3, 0.6, '#fff', { glow: 6 }); b.box(0, y - r * 0.3, -L * 0.49, r * 0.5, 0.3, 0.4, '#fff', { glow: 2 }); if (o.hump) b.box(0, y + r * 0.55, -L * 0.3, r * 1.2, r * 0.75, L * 0.26, white, { tx: r * 0.3, tz: 2.5 }); return b;
}
function hull(b: B, L: number, W: number, H: number, hex: string, tint = 0, bow = 0.28) { const k = new THREE.Color(hex), c = [k.r, k.g, k.b], st = L / 2, n = 6, rail: number[][] = []; for (let i = 0; i <= n; i++) { const t = i / n; rail.push([(W / 2) * Math.sqrt(1 - (1 - t) ** 2), H * (1 + 0.28 * (1 - t) ** 2), -L / 2 + t * L * bow]); } rail.push([W / 2, H, st]); for (let i = 0; i < rail.length - 1; i++) { const [a, d] = [rail[i], rail[i + 1]], lo = (q: number[]) => [q[0] * 0.8, -1.5, q[2] + (q[2] < -L / 2 + L * bow ? L * 0.02 : 0)]; b.quad(a, d, lo(d), lo(a), c, tint); const m = (q: number[]) => [-q[0], q[1], q[2]]; b.quad(m(d), m(a), m(lo(a)), m(lo(d)), c, tint); b.quad(a, m(a), m(d), d, [0.42, 0.38, 0.33], 0); } b.quad([W / 2, H, st], [-W / 2, H, st], [-W * 0.4, -1.5, st], [W * 0.4, -1.5, st], c, tint); }
function decker() { const b = bus(12.5, false, 1); b.box(0, 3.0, 0, 2.55, 1.3, 12.3, white); b.box(0, 3.25, 0, 2.6, 0.85, 11.9, glass, { glow: 1 }); b.box(0, 4.25, 0, 2.4, 0.2, 12.1, '#ffffff', { tint: 0.8, tx: 0.15 }); return b; }
function ferry(hullHex = '#1f3d63', deck = '#f3f1ea') { const b = new B(); for (const s of [-2.9, 2.9]) b.box(s, -1, 0, 2, 2.6, 30, hullHex, { tz: 0.6 }); b.box(0, 1.2, 0.5, 8.6, 0.7, 29, '#e9e7e0', { tz: -0.4 }); b.box(0, 1.9, 1.5, 7.8, 2.5, 22, deck, { tint: 0.0 }); b.box(0, 2.5, 1.5, 7.9, 1.1, 20.5, glass, { glow: 1 }); b.box(0, 4.4, 3, 6.8, 0.3, 18, '#ffffff', { tint: 1 }); b.box(0, 4.7, -3.2, 5.2, 2.1, 6, deck, { tz: 0.5, tx: 0.2 }); b.box(0, 5.3, -3.4, 5.3, 1, 5.6, glass, { glow: 1 }); b.box(0, 6.8, -2.5, 0.25, 3, 0.25, '#ddd').box(0, 9.6, -2.5, 0.5, 0.4, 0.5, '#fff', { glow: 6 }); b.box(-4.2, 2.6, -10, 0.4, 0.4, 0.6, '#f00', { glow: 4 }).box(4.2, 2.6, -10, 0.4, 0.4, 0.6, '#0f0', { glow: 5 }); return b; }
/** Sydney Ferries' livery, shared by every class: green hulls, cream (buff) decks and deckhouses, a yellow band, green-roofed wheelhouses. */
const SF = { green: '#1e6b3c', dark: '#173f2a', cream: '#efdda6', sand: '#e8cc55', yellow: '#f2c200', roof: '#1e6b3c', deck: '#6c6a62', red: '#8e2b22' };
type V3 = number[]; type P2 = [number, number];
const rgb = (hex: string) => { const k = new THREE.Color(hex); return [k.r, k.g, k.b]; };
const centre = (ps: V3[]) => ps.reduce((m, p) => [m[0] + p[0] / ps.length, m[1] + p[1] / ps.length, m[2] + p[2] / ps.length], [0, 0, 0]);
/** Rings of points (closed, each as many) skinned in turn, every face wound away from the middle of its two rings; the first and
 *  last rings capped in cap0 and cap1 when given. */
function loft(b: B, rings: V3[][], hex: (j: number) => string, o: { cap0?: string; cap1?: string; glow?: number } = {}) {
  for (let i = 0; i < rings.length - 1; i++) { const A = rings[i], C = rings[i + 1], m = centre([...A, ...C]), n = A.length; for (let j = 0; j < n; j++) { const k = (j + 1) % n; b.out([A[j], A[k], C[k], C[j]], rgb(hex(j)), m, o.glow); } }
  const cap = (R: V3[], other: V3[], hex?: string) => { if (!hex) return; const c = centre(R), m = centre(other), k = rgb(hex); for (let j = 0; j < R.length; j++) b.out([c, R[j], R[(j + 1) % R.length]], k, m); };
  cap(rings[0], rings[1], o.cap0); cap(rings[rings.length - 1], rings[rings.length - 2], o.cap1);
}
/** A plan outline (x across, z along, forward -z) w by l about the origin, its forward corners rounded rf across and rf * ef along,
 *  its aft corners ra and ra * ea; n points to a corner. */
function plan(w: number, l: number, rf: number, ra: number, ef = 1, ea = 1, n = 5): P2[] {
  const o: P2[] = [], X = w / 2, Z = l / 2, arc = (cx: number, cz: number, rx: number, rz: number, a0: number) => { for (let i = 0; i < n; i++) { const a = a0 + (i / (n - 1)) * (Math.PI / 2); o.push([cx + Math.cos(a) * rx, cz + Math.sin(a) * rz]); } };
  arc(X - rf, -Z + rf * ef, rf, rf * ef, -Math.PI / 2); arc(X - ra, Z - ra * ea, ra, ra * ea, 0); arc(-X + ra, Z - ra * ea, ra, ra * ea, Math.PI / 2); arc(-X + rf, -Z + rf * ef, rf, rf * ef, Math.PI); return o;
}
const ring = (P: P2[], y: number, z: number): V3[] => P.map(([x, zz]) => [x, y, zz + z]);
/** Outline A at y0 skinned to outline T at y1, centred at z; capped on top in `top`, underneath in `bottom`, when given. */
function prism(b: B, A: P2[], T: P2[], y0: number, y1: number, z: number, hex: string, top?: string, glow = 0, bottom?: string) { loft(b, [ring(A, y0, z), ring(T, y1, z)], () => hex, { cap0: bottom, cap1: top, glow }); }
interface Cab { rf?: number; ra?: number; ef?: number; ea?: number; rake?: number; rakeA?: number; tx?: number; hex?: string; glass?: [number, number]; roof?: [string, number, number]; x?: number }
/** A deckhouse w by l and h high on a deck at y, centred at z (and x across, if given): rounded in plan (rf forward, ra aft), its
 *  front raked `rake` aft at the top and its back rakeA forward, its sides drawn in tx; a band of glazing glass[1] high from
 *  glass[0] up; a roof in roof[0] overhanging roof[1], roof[2] thick. */
function cabin(b: B, y: number, z: number, w: number, h: number, l: number, o: Cab = {}) {
  const { rf = 0.5, ra = 0.3, ef = 1, ea = 1, rake = 0, rakeA = 0, tx = 0, hex = SF.cream, x: x0 = 0 } = o, dz = (rake - rakeA) / 2;
  const prism = (A: P2[], T: P2[], y0: number, y1: number, zz: number, hex: string, top?: string, glow = 0) => loft(b, [ring(A, y0, zz), ring(T, y1, zz)].map((r) => r.map(([x, yy, z]) => [x + x0, yy, z])), () => hex, { cap1: top, glow });
  const A = plan(w, l, rf, ra, ef, ea), T = plan(w - 2 * tx, l - rake - rakeA, Math.max(0.01, rf - tx), Math.max(0.01, ra - tx), ef, ea).map(([x, zz]): P2 => [x, zz + dz]);
  const at = (s: number, d: number): P2[] => A.map(([x, zz], i) => { const X = x + (T[i][0] - x) * s, Z = zz + (T[i][1] - zz) * s, c = dz * s; return [X * (1 + d / (w / 2)), c + (Z - c) * (1 + d / (l / 2))]; });
  prism(A, T, y, y + h, z, hex, hex);
  if (o.glass) prism(at(o.glass[0] / h, 0.04), at((o.glass[0] + o.glass[1]) / h, 0.04), y + o.glass[0], y + o.glass[0] + o.glass[1], z, glass, undefined, 1);
  if (o.roof) { const [rh, ov, th] = o.roof, R = plan(w - 2 * tx + 2 * ov, l - rake - rakeA + 2 * ov, Math.max(0.01, rf - tx + ov), Math.max(0.01, ra - tx + ov), ef, ea).map(([x, zz]): P2 => [x, zz + dz]); prism(R, R, y + h, y + h + th, z, rh, rh); }
}
/** An upper deck t thick, w by l at z, rounded rf forward and ra aft (along, e times as far): its edge in `edge`, walked on top. */
function deck(b: B, y: number, z: number, w: number, l: number, rf: number, ra: number, edge: string, t = 0.35, e = 1) { const P = plan(w, l, rf, ra, e, e); prism(b, P, P, y, y + t, z, edge, SF.deck); }
/** Bulwarks: a wall, both its faces showing, along outline P at z, from y (or a point's own third value) up h(x, z) high (x, z in
 *  the outline's own terms). */
function wall(b: B, P: number[][], z: number, y: number, h: (x: number, zz: number) => number, hex: string) {
  const k = rgb(hex); for (let j = 0; j < P.length; j++) { const [x0, z0, y0 = y] = P[j], [x1, z1, y1 = y] = P[(j + 1) % P.length], q = [[x0, y0, z0 + z], [x1, y1, z1 + z], [x1, y1 + h(x1, z1), z1 + z], [x0, y0 + h(x0, z0), z0 + z]]; b.quad(q[0], q[1], q[2], q[3], k).quad(q[0], q[3], q[2], q[1], k); }
}
/** How full a demihull is, as a share of its width, t of the way aft from its stem: fine over its first bowT. */
const fine = (t: number, bowT: number) => Math.min(1, t / bowT) ** 0.6;
const BOW = [0, 0.1, 0.23, 0.4, 0.6, 0.8, 1];
/** One hull of a catamaran centred at x0 and z, L long and hw wide, its deck H above the water and its keel d below: fine over the
 *  first bowT of its length, its stem raked `rake` aft from deck to keel (less than 0 for a wave-piercer's); a flat transom. Dark
 *  green below the waterline, green above, walked on top. */
function demi(b: B, x0: number, z: number, L: number, hw: number, H: number, d: number, bowT = 0.3, rake = 2) {
  const S = [[0, -d], [0.7, -0.5 * d], [1, 0], [1, H], [-1, H], [-1, 0], [-0.7, -0.5 * d]], T = BOW.map((t) => t * bowT).concat([(bowT + 1) / 2, 1]);
  loft(b, T.map((t) => { const u = Math.min(1, t / bowT), f = fine(t, bowT); return S.map(([sx, sy]) => [x0 + sx * (hw / 2) * f, sy, z - L / 2 + t * L + rake * (1 - u) * ((H - sy) / (H + d))]); }),
    (j) => (j === 3 ? SF.deck : j <= 1 || j >= 5 ? SF.dark : SF.green), { cap1: SF.green });
}
interface Cat { set?: number; bh?: number; low?: number; cut?: number; bul?: string; bowT?: number; rake?: number }
/** A Sydney Ferries catamaran's hulls, hw wide, and the deck that spans them, L by W and H above the water. The deck runs out along
 *  the hulls' sides to `set` aft of the bows, so the hulls' line runs on unbroken to the stems. The bulwarks, in `bul`, follow the
 *  hulls round the bows and across the deck's forward edge bh high, and step down at z = cut to run aft along the sides `low` high. */
function catamaran(b: B, L: number, W: number, hw: number, H: number, o: Cat = {}) {
  const { set = 1.5, bowT = 0.3, bh = 1.1, low = 0.5, cut = -L * (0.5 - bowT), bul = SF.green, rake = 2 } = o, x0 = W / 2 - hw / 2, tf = set / L;
  const half = (t: number, inset = 0) => Math.max(0, (hw / 2) * fine(t, bowT) - inset), zt = (t: number) => -L / 2 + t * L;
  for (const s of [-1, 1]) demi(b, s * x0, 0, L, hw, H - 0.04, 1.3, bowT, rake); // the hulls' tops just under the deck's
  const ahead = BOW.map((t) => t * bowT).filter((t) => t > tf), side = [tf, ...ahead];
  const right: P2[] = [...side.map((t): P2 => [x0 + half(t, 0.1), zt(t)]), [W / 2 - 0.1, L / 2]], // inside the hulls' sides, clear of them
    P = [...right, ...right.map(([x, z]): P2 => [-x, z]).reverse()];
  prism(b, P, P, H - 0.9, H, 0, SF.green, SF.deck, 0, SF.dark);
  const T = [...BOW.map((t) => t * bowT), (cut + L / 2) / L, (cut + 1.5 + L / 2) / L].sort((a, b) => a - b), out = (t: number): P2 => [x0 + half(t), zt(t)], inn = (t: number): P2 => [x0 - half(t), zt(t)]; // flush with the hulls' sides
  const R: P2[] = [[W / 2, L / 2], ...[...T].reverse().map(out), ...[...T.slice(1).filter((t) => t < tf), tf].map(inn)];
  const h = (_x: number, z: number) => low + (bh - low) * Math.min(1, Math.max(0, (cut + 1.5 - z) / 1.5)); // sloping down over 1.5 m
  wall(b, [...R, ...R.map(([x, z]): P2 => [-x, z]).reverse()], 0, H - 0.04, h, bul);
}
/** A wheelhouse w by l on a deck at y: rounded forward, its windows raked and glazed all round under an overhanging green roof; its
 *  sidelights, and a mast with its light on the roof. */
function wheel(b: B, y: number, z: number, w: number, l: number, mast = 2.4, hex = SF.cream) {
  const rf = Math.min(1.2, w / 4); cabin(b, y, z, w, 1.9, l, { rf, ra: 0.3, rake: 0.45, tx: 0.08, hex, glass: [0.7, 1.05], roof: [SF.roof, 0.1, 0.2] });
  lights(b, w / 2 - 0.05, y + 1.2, z - l / 2 + rf + 0.3); b.box(0, y + 2.1, z + 0.5, 0.22, mast, 0.22, '#ddd').box(0, y + 2.1 + mast, z + 0.5, 0.4, 0.35, 0.4, '#fff', { glow: 6 });
}
function lights(b: B, x: number, y: number, z: number) { b.box(-x, y, z, 0.3, 0.3, 0.4, '#f00', { glow: 4 }).box(x, y, z, 0.3, 0.3, 0.4, '#0f0', { glow: 5 }); }
/** First Fleet class (1984-86), 25.4 m (its beam, unpublished, is read off photographs): a catamaran with a saloon on the main deck
 *  under a yellow band, a saloon forward on the upper deck and an open deck aft of it, a raised wheelhouse over the upper saloon and a
 *  cream funnel behind it. */
function firstFleet() {
  const b = new B(), L = 25.4, W = 9.4, H = 1.5; catamaran(b, L, W, 2.4, H, { set: 2, cut: -10.4 });
  cabin(b, H, 0.6, W - 1.2, 2.3, L - 4.6, { rf: 2, ra: 0.5, glass: [1, 1] });
  deck(b, H + 2.3, 0.4, W - 0.8, L - 4, 2.2, 0.5, SF.yellow, 0.25);
  cabin(b, H + 2.55, -3.7, W - 1.6, 2.1, 13, { rf: 1.6, ra: 0.3, rake: 0.3, glass: [0.7, 1] }); rail(b, W / 2 - 0.6, H + 2.55, 2.8, L / 2 - 2, 1, SF.yellow); b.box(0, H + 3.5, L / 2 - 2, W - 1.2, 0.05, 0.05, SF.yellow);
  wheel(b, H + 4.65, -5.6, 6.4, 6.4); cabin(b, H + 4.65, -1.2, 1.4, 3.1, 1.6, { rf: 0.5, ra: 0.5, tx: 0.1 }); cabin(b, H + 7.75, -1.2, 1.3, 0.35, 1.5, { rf: 0.45, ra: 0.45, hex: '#2a2a2a' });
  return b;
}
/** Emerald class, 35 m by 10 m: a full-length saloon on the main deck behind an open bow, a saloon on the upper deck amidships
 *  with an open deck aft, and the wheelhouse on the saloon's forward end. Generation 2 (2021, the Manly route's Fairlight,
 *  Balmoral and Clontarf) has wave-piercing bows, a centre bow between the hulls, and green bulwarks swept up at the bow. */
function emerald(gen2 = false) {
  const b = new B(), L = 35, W = 10, H = 1.6;
  catamaran(b, L, W, 2.5, H, gen2 ? { set: 3, bowT: 0.36, rake: -1.2, bh: 1.9, cut: -12.8 } : { set: 2.5, rake: 2.4, cut: -12.8 });
  if (gen2) demi(b, 0, -L / 2 + 3 + 3.6, 8, 1.6, H - 0.3, 0.4, 0.6, -0.8); // the centre bow, under the deck's forward edge
  cabin(b, H, 2.2, W - 1, 2.5, L - 6.4, { rf: 2.6, ra: 0.6, glass: [0.9, 1.2] });
  deck(b, H + 2.5, 2, W - 0.7, L - 6, 2.6, 0.6, SF.yellow, 0.25);
  cabin(b, H + 2.75, -2.1, W - 1.8, 2.3, 11.2, { rf: 2.2, ra: 0.4, rake: 0.4, glass: [0.8, 1.1] }); rail(b, W / 2 - 0.6, H + 2.75, 3.5, L / 2 - 2.2, 1.1); b.box(0, H + 3.8, L / 2 - 2.2, W - 1.2, 0.05, 0.05, steel);
  wheel(b, H + 5.05, -5.4, 5.8, 4.6, 3.2); return b;
}
/** River class (2021-22), 25 m by 7 m: one deck, a saloon behind tall dark glazing, an open deck with seats on its roof, and a raised
 *  wheelhouse at the roof's forward end. */
function river() {
  const b = new B(), L = 25, W = 7, H = 1.4; catamaran(b, L, W, 1.9, H, { set: 1.8, bul: SF.sand, rake: 1.8, cut: -9 });
  cabin(b, H, 1.2, W - 0.8, 2.5, L - 6, { rf: 1.8, ra: 0.5, rake: 0.3, hex: SF.sand, glass: [0.5, 1.8] }); deck(b, H + 2.5, 1.2, W - 0.7, L - 5.8, 1.9, 0.5, SF.sand, 0.2); rail(b, W / 2 - 0.35, H + 2.7, -3.6, L / 2 - 2.2, 1.1);
  for (let z = -2.4; z < L / 2 - 3; z += 2) b.box(0, H + 2.7, z, W - 2.4, 0.45, 0.6, '#3f5a48');
  wheel(b, H + 2.73, -L / 2 + 5.6, 4.4, 3.2, 2.4, SF.sand); return b;
}
/** Parramatta River class (2024-25), 25 m by 7.2 m: a low catamaran for the upper river, a saloon behind dark glazing and a raised
 *  wheelhouse nearly amidships, an open foredeck. */
function parramatta() {
  const b = new B(), L = 24.95, W = 7.2, H = 1.3; catamaran(b, L, W, 1.9, H, { set: 1.6, bul: SF.sand, bh: 1, rake: 1.6, cut: -4.8 });
  cabin(b, H, 3.4, W - 0.8, 2.3, L * 0.6, { rf: 1.6, ra: 0.6, rake: 0.4, hex: SF.sand, glass: [0.4, 1.7] }); deck(b, H + 2.3, 3.4, W - 0.7, L * 0.6 + 0.1, 1.7, 0.7, SF.sand, 0.18);
  wheel(b, H + 2.48, -1, 4.6, 4.2, 3, SF.sand); return b;
}
/** A double-ended monohull L by W, its deck H above the water and keel d below: fine over `end` of its length at each end, its stems
 *  raked `rake` in from sheer to keel, its sheer rising `rise` to each stem; red anti-fouling to 0.25 m above the waterline, green above.
 *  Returns its sheer line, round from the bow, as [x, z, y]. */
function mono(b: B, L: number, W: number, H: number, d: number, end = 0.18, rake = 2.5, rise = 1.2): number[][] {
  const S = [[0, -d], [0.55, -d], [0.9, -0.45 * d], [1, 0.25], [1.02, H], [-1.02, H], [-1, 0.25], [-0.9, -0.45 * d], [-0.55, -d]], T = [0, 0.015, 0.04, 0.075, 0.12, 0.18, 0.3, 0.5, 0.7, 0.82, 0.88, 0.925, 0.96, 0.985, 1];
  loft(b, T.map((t) => { const e = 1 - Math.min(1, Math.min(t, 1 - t) / end), f = (1 - e) ** 0.45, up = rise * e ** 2, sg = t < 0.5 ? 1 : -1; return S.map(([sx, sy]) => { const y = sy === H ? sy + up : sy, k = (H + up - y) / (H + up + d); return [sx * (W / 2) * f, y, -L / 2 + t * L + sg * rake * e * k]; }); }),
    (j) => (j === 3 || j === 5 ? SF.green : j === 4 ? SF.deck : SF.red));
  const side = T.map((t) => { const e = 1 - Math.min(1, Math.min(t, 1 - t) / end); return [1.02 * (W / 2) * (1 - e) ** 0.45, -L / 2 + t * L, H + rise * e ** 2]; });
  return [...side, ...side.slice(1, -1).reverse().map(([x, z, y]) => [-x, z, y])];
}
/** A Freshwater-class Manly ferry: 70 m, a double-ended monohull, green over red anti-fouling; saloons with rounded ends on both decks,
 *  the upper deck edged yellow, a wheelhouse at each end and a funnel amidships. */
function manly() {
  const b = new B(), H = 1.9; wall(b, mono(b, 70, 12.6, H, 1.6), 0, H, () => 1, SF.green); // bulwarks carrying the hull's sides up
  cabin(b, H, 0, 12, 2.4, 54, { rf: 5.4, ra: 5.4, ef: 1.5, ea: 1.5, glass: [0.6, 1.2] }); deck(b, H + 2.4, 0, 12.1, 57, 5.4, 5.4, SF.yellow, 0.2, 1.6); // the saloon's roof under the deck, not level with its top
  cabin(b, H + 2.6, 0, 10.6, 2.4, 44, { rf: 4.4, ra: 4.4, ef: 1.3, ea: 1.3, glass: [0.5, 1.1] });
  for (const s of [-1, 1]) { const z = s * 19, end = { rake: 0.45, tx: 0.08, glass: [0.6, 1] as [number, number], roof: [SF.roof, 0.1, 0.2] as [string, number, number] };
    cabin(b, H + 5, z, 6, 2.1, 4.5, s < 0 ? { ...end, rf: 1.6, ra: 0.4 } : { ...end, rake: 0, rakeA: 0.5, rf: 0.4, ra: 1.6 }); b.box(0, H + 7.4, z, 0.25, 2.5, 0.25, '#ddd').box(0, H + 9.9, z, 0.5, 0.4, 0.5, '#fff', { glow: 6 }); }
  cabin(b, H + 5, 0, 2.4, 3.6, 3.4, { rf: 1, ra: 1, tx: 0.2 }); cabin(b, H + 8.6, 0, 2.05, 0.8, 3, { rf: 0.9, ra: 0.9, hex: '#2a2a2a' }); lights(b, 3.05, H + 6.3, -20.6); return b;
}
/** A container line's livery: hull, boot topping, superstructure, the funnel's bands bottom up, and its own boxes' colours (about
 *  half of what a ship carries; the rest are other lines' and the lessors'). */
interface BoxLiv { hull: string; boot?: string; sup?: string; funnel: [number, string][]; boxes: string[] }
const BOXMIX = ['#8e4a36', '#7a3a2e', '#35627f', '#c08a3a', '#4b7256', '#7d8387', '#a8a294', '#5d3f55', '#2f5f9a', '#d9d8d2', '#b3482c', '#3f6b8a'];
/** Which of n, for the box at bay i, row j, tier k: a fixed shuffle, so every ship of a line is loaded the same. */
const pick = (i: number, j: number, k: number, n: number) => ((((i * 73856093) ^ (j * 19349663) ^ (k * 83492791)) >>> 0) % 9973) % n;
/** A container ship, drawn L long and W wide, its deck H above the water: a hull with a raked, flared bow, a forecastle with a
 *  breakwater, and a flat transom; hatch covers and stacks of containers bay by bay, fewer tiers forward and lowest where the
 *  hull narrows; the deckhouse `house` of the way aft from the bow, its bridge's wings out to the ship's sides, and the funnel
 *  `funnel` of the way aft on its own (the biggest ships) or just aft of the deckhouse. */
function boxship(v: BoxLiv, L: number, W: number, tiers: number, house: number, funnel?: number) {
  const b = new B(), H = W * 0.27, d = W * 0.28, bow = 0.17, rake = L * 0.022, { boot = '#8a2b24', sup = white } = v;
  const fine = (t: number, sy: number) => Math.min(1, t / bow) ** (0.9 - (0.45 * Math.max(0, sy)) / H);
  const S = [[0, -d], [0.85, -d], [1, -0.4 * d], [1, 0], [1, 2.4], [1, H]]; S.push(...S.slice(1).reverse().map(([x, y]) => [-x, y]));
  const T = [0, 0.04, 0.1, 0.2, 0.35, 0.55, 0.75, 1].map((t) => t * bow).concat([0.5, 0.95, 1]), col = new Map([[3, boot], [4, v.hull], [5, '#6b6e70']]);
  const zAt = (t: number, sy: number) => -L / 2 + t * L + rake * (1 - Math.min(1, t / bow)) * ((H - sy) / (H + d));
  const rise = (t: number) => 3 * (1 - Math.min(1, t / 0.08)) ** 2; // the forecastle's sheer
  loft(b, T.map((t) => { const up = rise(t); return S.map(([sx, sy]) => { const stern = t > 0.95 && sy < 0 ? 1 - ((t - 0.95) / 0.05) * 0.3 * (-sy / d) : 1;
    return [sx * (W / 2) * fine(t, sy) * stern, sy === H ? sy + up : sy, zAt(t, sy)]; }); }), (j) => col.get(j <= 5 ? j : 10 - j) ?? '#7a2b25', { cap1: v.hull });
  // the forecastle's bulwark, round the bow, and the breakwater aft of it
  const fo = [0, 0.01, 0.025, 0.045, 0.07], edge = (t: number, s: number) => [s * ((W / 2) * fine(t, H) - 0.05), -L / 2 + t * L, H + rise(t)];
  wall(b, [...fo.map((t) => edge(t, 1)), ...fo.slice(1).reverse().map((t) => edge(t, -1))], 0, H, () => 2.6, v.hull);
  const zb = -L / 2 + 0.07 * L + 3, hw = (W / 2) * fine(0.07 + 3 / L, H) - 0.4; wall(b, [[-hw, zb + 2], [0, zb - 1.5], [hw, zb + 2]], 0, H, () => 4.5, '#8c8f91');
  // the deckhouse and funnel
  const zh = -L / 2 + house * L, zf = funnel != null ? -L / 2 + funnel * L : zh + 13, hh = 1.5 + tiers * 2.6 + 9, lh = 14;
  cabin(b, H, zh, W * 0.62, hh, lh, { rf: 0.6, ra: 0.6, hex: sup }); for (let y = H + 3; y < H + hh - 4; y += 2.8) prism(b, plan(W * 0.62 + 0.3, lh + 0.3, 0.7, 0.7), plan(W * 0.62 + 0.3, lh + 0.3, 0.7, 0.7), y, y + 0.9, zh, glass, undefined, 1);
  b.box(0, H + hh - 3.4, zh - 2, W + 0.6, 2, 6, glass, { glow: 1 }).box(0, H + hh - 1.4, zh - 2, W + 0.8, 0.5, 6.4, sup); lights(b, W / 2 + 0.5, H + hh - 2.4, zh - 2);
  b.box(0, H + hh, zh + 2, 0.6, 7, 0.6, '#ddd').box(0, H + hh + 7, zh + 2, 1, 0.6, 1, '#fff', { glow: 6 });
  const fh = funnel != null ? hh - 4 : hh + 4; cabin(b, H, zf, W * 0.32, fh - 4.5, 11, { rf: 0.8, ra: 0.8, hex: sup });
  let at = H + fh - 4.5; const ft = v.funnel.reduce((s, [k]) => s + k, 0); for (const [k, hex] of v.funnel) { cabin(b, at, zf, W * 0.32 - 0.6, k * (4.5 / ft), 10, { rf: 0.6, ra: 0.6, hex }); at += k * (4.5 / ft); }
  // bays of 40-foot boxes, 13.2 m apart, from the breakwater aft, round the deckhouse and funnel to the stern
  const z0 = zb + 3, z1 = L / 2 - 4, pitch = 13.2, rows = Math.floor((W - 2) / 2.5), own = v.boxes;
  for (let i = 0, z = z0 + 6.3; z + 6.3 < z1; i++, z += pitch) {
    if (Math.abs(z - zh) < lh / 2 + 6.6 || Math.abs(z - zf) < 5.5 + 6.6) continue;
    const t = (z + L / 2) / L, half = (W / 2) * Math.min(fine((z - 6.3 + L / 2) / L, H), fine((z + 6.3 + L / 2) / L, H)) - 0.8, nb = Math.max(2, tiers - (t < 0.25 ? 2 : t < 0.33 ? 1 : 0) - (t > 0.9 ? 1 : 0));
    const n = Math.min(rows, Math.floor((2 * half) / 2.5)); if (n < 2) continue;
    b.box(0, H, z, n * 2.5 + 0.4, 1.5, 12.6, '#5f6a6e');
    for (let j = 0; j < n; j++) {
      const x = (j - (n - 1) / 2) * 2.5, k = nb - (pick(i, j, 7, 5) === 0 ? 1 : 0) - (j === 0 || j === n - 1 ? pick(i, j, 3, 2) : 0), outer = j === 0 || j === n - 1;
      const hue = (q: number) => (pick(i, j, q, 2) === 0 ? own[pick(i, j, q + 11, own.length)] : BOXMIX[pick(i, j, q + 5, BOXMIX.length)]);
      if (outer) for (let q = 0; q < k; q++) b.box(x, H + 1.5 + q * 2.6, z, 2.42, 2.55, 12.2, hue(q)); // the sides show every box
      else b.box(x, H + 1.5, z, 2.42, k * 2.6 - 0.05, 12.2, hue(k)); // the middle shows its top
    }
  }
  return b;
}
const BOXLINES: Record<string, BoxLiv> = {
  generic: { hull: '#27374a', funnel: [[3, white], [1.5, '#1d1d1f']], boxes: BOXMIX }, // chartered ships, and lines we have no livery for
  maersk: { hull: '#5aa7cf', boot: '#a3272a', funnel: [[4.5, '#3d8fc6']], boxes: ['#8c9196', '#8c9196', '#5aa7cf', '#d9d8d2'] }, // light blue; boxes grey, turning blue
  msc: { hull: '#18191b', funnel: [[3, '#d6a53a'], [1.5, '#18191b']], boxes: ['#d9b23a', '#d9b23a', '#d9d8d2'] },
  cma: { hull: '#1a2a4f', funnel: [[3, white], [1.5, '#1a2a4f']], boxes: ['#1f3f7a', '#1f3f7a', '#d9d8d2'] }, // CMA CGM, APL, ANL, CNC
  hapag: { hull: '#e0631f', boot: '#5c2620', funnel: [[4.5, '#e0631f']], boxes: ['#e0631f', '#e0631f', '#d9d8d2'] },
  one: { hull: '#c4147a', funnel: [[4.5, '#c4147a']], boxes: ['#c4147a', '#c4147a', '#d9d8d2'] },
  evergreen: { hull: '#1f6b3a', funnel: [[4.5, '#1f6b3a']], boxes: ['#2f7d4a', '#2f7d4a', '#d9d8d2'] },
  cosco: { hull: '#1d2c55', funnel: [[3, white], [1.5, '#1d3f8a']], boxes: ['#2a5aa0', '#e2e2de'] },
};
/** Three builds, drawn to each ship's own length: 300 m and over, the bridge forward and the funnel aft on its own; 200 to 300 m,
 *  one block three-quarters aft with a bay or two behind it; feeders under 200 m, everything aft. */
const BOXSIZES: Record<string, [number, number, number, number, number?]> = { big: [330, 46, 7, 0.37, 0.82], mid: [270, 40, 6, 0.74], feeder: [175, 27, 5, 0.83] };
/** A container ship's model, from its name as AIS gives it (any case) and its length. */
export function boxModel(name: unknown, length: unknown): string {
  const s = String(name ?? '').toLowerCase().trim(), len = Number(length) || 260;
  const line = /\bmaersk\b/.test(s) ? 'maersk' : /^msc\b/.test(s) ? 'msc' : /^(cma cgm|apl|anl|cnc)\b/.test(s) ? 'cma' : /^one\b/.test(s) ? 'one' : /^ever\b/.test(s) ? 'evergreen'
    : /^(cosco|oocl)\b/.test(s) ? 'cosco' : /^hapag\b|\bexpress$/.test(s) ? 'hapag' : 'generic';
  return `box_${line}_${len >= 300 ? 'big' : len >= 200 ? 'mid' : 'feeder'}`;
}
/** A cruise line's livery and the build of its ships: the hull's colour, its boot topping up to bootH above the waterline and a
 *  stripe near its top; the superstructure's colour; art on the bow (from t0 to t1 of the length, y0 to y1 up); lifeboats; n balcony
 *  decks, each stepping back `step` forward and `aft` astern; a funnel's bands, bottom up, and anything else on the top deck. */
interface Liv {
  hull: string; boot: string; bootH?: number; stripe?: string; sup?: string; art?: [number, number, number, number, string]; boats?: string;
  n?: number; step?: number; aft?: number; funnel?: [number, string][]; lean?: number; extra?: (b: B, y: number, zt: number, zE: number) => void;
}
const POOL = '#3aa6c4', TEAK = '#a88a62', BALC = '#3a4552', RED = '#c8202e', NAVY = '#1b2a4c';
/** A funnel w by l on a deck at y, centred at z and leaning aft `lean` over its height: bands of [height, colour], bottom up. */
function stack(b: B, y: number, z: number, w: number, l: number, bands: [number, string][], lean = 2.5) {
  const h = bands.reduce((s, [k]) => s + k, 0), r = Math.min(w, l) / 2 - 0.01; let at = 0;
  for (const [k, hex] of bands) { const sh = lean * (k / h); cabin(b, y + at, z + lean * (at / h), w, k, l, { rf: r, ra: r, rake: sh, rakeA: -sh, hex }); at += k; }
}
/** A cruise ship, 300 m by 38 m (drawn to each ship's own length): a hull with a flared, raked bow and a flat transom; lifeboats in
 *  a recess down both sides; balcony decks over them, white bands over dark glazing, rounded and stepped back at the bow, the
 *  bridge's wings across the front; an open pool deck on top between a glazed lounge forward and the funnel and buffet aft. */
function liner(v: Liv) {
  const b = new B(), L = 300, W = 38, Hh = 13, d = 8.5, bow = 0.2, rake = 9;
  const { sup = white, boats = '#ef8a1e', n = 10, step = 0.7, aft = 0.4, bootH = 1.6, stripe = v.hull, funnel = [[9, white], [1.5, '#1d1d1f']] } = v;
  const fine = (t: number, sy: number) => Math.min(1, t / bow) ** (0.85 - (0.4 * Math.max(0, sy)) / Hh);
  const S = [[0, -d], [0.8, -d], [1, -0.45 * d], [1, 0], [1, bootH], [1, Hh - 2.6], [1, Hh - 1.6], [1, Hh]]; S.push(...S.slice(1).reverse().map(([x, y]) => [-x, y]));
  const T = [0, 0.04, 0.1, 0.2, 0.35, 0.55, 0.75, 1].map((t) => t * bow).concat([0.5, 0.94, 1]), side = new Map([[3, v.boot], [4, v.hull], [5, stripe], [6, v.hull], [7, '#9b9b95']]);
  loft(b, T.map((t) => { const u = Math.min(1, t / bow), up = 2.2 * (1 - u) ** 2; return S.map(([sx, sy]) => { const y = sy === Hh ? sy + up : sy, k = (Hh - sy) / (Hh + d), stern = t > 0.94 && sy < 0 ? 1 - ((t - 0.94) / 0.06) * 0.25 * (-sy / d) : 1;
    return [sx * (W / 2) * fine(t, sy) * stern, y, -L / 2 + t * L + rake * (1 - u) * k]; }); }),
    (j) => side.get(j <= 7 ? j : 14 - j) ?? '#5a2a24', { cap1: v.hull });
  if (v.art) { const [t0, t1, y0, y1, hex] = v.art, k = rgb(hex), at = (t: number, y: number, s: number) => [s * ((W / 2) * fine(t, y) + 0.15), y, -L / 2 + t * L + rake * (1 - Math.min(1, t / bow)) * ((Hh - y) / (Hh + d))];
    const lo = (i: number) => y0 + (y1 - y0) * 0.25 * (i / 4), hi = (i: number) => y1 - (y1 - y0) * 0.6 * (i / 4); // a sweep, tapering aft
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const a = t0 + ((t1 - t0) * i) / 4, c = t0 + ((t1 - t0) * (i + 1)) / 4; b.out([at(a, lo(i), s), at(c, lo(i + 1), s), at(c, hi(i + 1), s), at(a, hi(i), s)], k, [0, Hh / 2, -L / 2 + a * L]); } }
  // the lifeboat deck, set in from the hull's sides, and its boats
  const z0 = -L / 2 + 0.14 * L, z1 = L / 2 - 4, yb = Hh + 5.2, P = (w: number, l: number, f = 0) => plan(w, l, w * 0.42, 2, 1.25 + f, 1);
  prism(b, P(W - 7, z1 - z0), P(W - 7, z1 - z0), Hh, yb, (z0 + z1) / 2, sup);
  prism(b, P(W - 6.6, z1 - z0 - 0.5), P(W - 6.6, z1 - z0 - 0.5), Hh + 1.6, Hh + 3.6, (z0 + z1) / 2, glass, undefined, 7);
  for (let z = -0.15 * L; z < 0.2 * L; z += 13.5) for (const s of [-1, 1]) b.box(s * (W / 2 - 2.4), Hh + 0.9, z, 4.2, 3.6, 11, boats, { tx: 0.9, tz: 0.8 });
  // the balcony decks: a white band at each deck's rail, recessed glazing above it
  let y = yb, top = 0;
  for (let i = 0; i < n; i++) {
    const a = z0 + i * step, e = z1 - i * aft, c = (a + e) / 2, Q = P(W - 0.6, e - a, i * 0.02), G = P(W - 1.3, e - a - 0.7, i * 0.02);
    prism(b, Q, Q, y, y + 1.05, c, sup, sup, 0, sup); loft(b, [ring(G, y + 1.05, c), ring(G, y + 2.9, c)], () => BALC, { glow: 7, cap1: sup });
    y += 2.9; top = a;
  }
  const zA = z1 - (n - 1) * aft, R = P(W - 0.6, zA - top, n * 0.02); prism(b, R, R, y, y + 1.05, (top + zA) / 2, sup); y += 1.05;
  // the bridge, its wings out to the ship's sides, near the top of the front
  const yB = yb + (n - 3) * 2.9, zB = z0 + (n - 3) * step + 2;
  b.box(0, yB + 1.05, zB + 2.5, W + 1.2, 1.85, 5, glass, { glow: 1 }).box(0, yB + 2.9, zB + 2.5, W + 1.4, 0.5, 5.4, sup);
  // the pool deck, and what stands on it
  const zt = top + 6, zE = zA - 3, Dk = P(W - 2.4, zE - zt); prism(b, Dk, Dk, y, y + 0.25, (zt + zE) / 2, sup, TEAK);
  const yd = y + 0.25;
  cabin(b, yd, zt + 14, W - 6, 5.6, 28, { rf: (W - 6) * 0.42, ra: 1, ef: 0.9, rake: 1.2, hex: sup, glass: [0.8, 4.2] }); // the lounge forward
  cabin(b, yd, zE - 36, W - 5, 5.6, 72, { rf: 3, ra: 1, hex: sup, glass: [0.8, 4] }); // the buffet aft
  for (const [z, w, l] of [[-0.06 * L, 10, 22], [0.04 * L, 8, 14]]) b.box(0, yd, z, w, 0.3, l, POOL).box(0, yd, z, w + 1.6, 0.18, l + 1.6, '#e9e6df');
  stack(b, yd + 5.6, zE - 58, 10, 20, funnel, v.lean); v.extra?.(b, yd, zt, zE);
  lights(b, W / 2 + 0.4, yB + 1.8, zB + 2.5); b.box(0, yd + 5.6, zt + 16, 0.6, 9, 0.6, '#ddd').box(0, yd + 14.6, zt + 16, 0.9, 0.6, 0.9, '#fff', { glow: 6 });
  return b;
}
/** Carnival's whale-tail funnel: a red fin raked hard aft, its tail's two blue wings spread at the top, edged white. */
function whaleTail(b: B, y: number, _zt: number, zE: number) {
  const z = zE - 58; stack(b, y + 5.6, z, 4.5, 16, [[13, RED]], 7);
  for (const s of [-1, 1]) { b.fin([[0, y + 16, z + 3], [s * 9, y + 20.5, z + 9], [s * 9, y + 19.5, z + 13], [0, y + 17.5, z + 10]], '#1f3b8a'); b.fin([[0, y + 17.5, z + 10], [s * 9, y + 19.5, z + 13], [s * 9, y + 19.2, z + 13.6], [0, y + 17.6, z + 11]], white); }
}
/** Royal Caribbean's Quantum class: the North Star, a glass capsule on an arm, folded down at the forward end of the top deck. */
function northStar(b: B, y: number, zt: number) { b.box(0, y, zt + 34, 3, 8, 3, steel); b.tube(0, [[zt + 34, 1.6, y + 8], [zt + 7, 1.6, y + 16]], 6, white); b.tube(0, [[zt + 2.5, 0.01, y + 16], [zt + 3, 3.6, y + 16], [zt + 9, 3.6, y + 16], [zt + 9.5, 0.01, y + 16]], 8, glass, { glow: () => 1 }); }
/** The Grand class's "shopping-trolley handle": a glazed nightclub high over the stern, carried on legs from the top deck. */
function handle(b: B, y: number, _zt: number, zE: number) { for (const s of [-1, 1]) b.box(s * 15, y, zE - 4, 3, 13, 5, white, { tx: 0.6 }); b.box(0, y + 13, zE - 4, 34, 4.2, 6, white).box(0, y + 13.8, zE - 4.1, 34.2, 2.4, 6.2, glass, { glow: 1 }); }
/** Celebrity's Edge class: the Magic Carpet, an orange platform cantilevered off the starboard side. */
function carpet(b: B, y: number) { b.box(21.5, y - 22, 30, 5.5, 3.2, 26, '#e8762b').box(21.5, y - 21.2, 30, 5.6, 1.4, 25, glass, { glow: 1 }); }
const LINES: Record<string, Liv> = {
  cruise: { hull: white, boot: '#22324d', funnel: [[9, '#2f5d8c'], [1.5, '#1d1d1f']] },
  carnival: { hull: NAVY, boot: RED, stripe: RED, funnel: [], extra: whaleTail }, // Splendor's 2024 livery: navy, red and white, the whale tail
  carnivalgrand: { hull: white, boot: NAVY, stripe: '#1ba3b8', n: 9, funnel: [[7, white], [1.3, RED], [1.3, '#1f3b8a']], extra: handle }, // Adventure and Encounter, ex P&O, ex Princess
  royal: { hull: white, boot: '#1f3a6e', n: 11, funnel: [[4.5, white], [2.5, '#1f4d9a'], [3, white]], extra: northStar },
  princess: { hull: white, boot: NAVY, art: [0.015, 0.14, 2.5, 12.5, '#2a5ca8'], funnel: [[9, white], [1.4, '#2a2d33']] }, // the sea witch on the bow
  celebrity: { hull: white, boot: NAVY, bootH: 7, funnel: [[10, '#1c2433']] }, // the 2018 livery's dark lower hull
  edge: { hull: white, boot: NAVY, bootH: 7, funnel: [[10, '#1c2433']], extra: carpet },
  cunard: { hull: '#16171a', boot: RED, n: 9, funnel: [[6.5, '#c42a1e'], [0.5, '#16171a'], [0.8, '#c42a1e'], [2.2, '#16171a']] },
  hal: { hull: NAVY, boot: RED, n: 9, funnel: [[9, '#1b1b1d']] },
  costa: { hull: white, boot: NAVY, funnel: [[7.5, '#f2c200'], [2.5, '#1d3f8a']] },
  aida: { hull: white, boot: NAVY, art: [0.01, 0.08, 4, 11, '#d42a3a'], funnel: [[9, '#2f6db3']] }, // the lips on the bow
  small: { hull: white, boot: '#22324d', n: 8, funnel: [[6, white], [1.2, '#2a2d33']] }, // Viking, Oceania, Regent, Silversea
  azamara: { hull: NAVY, boot: NAVY, n: 8, funnel: [[6, NAVY]] },
};
/** A cruise ship's model, from its name as AIS gives it (any case). */
export function cruiseModel(name: unknown): string {
  const s = String(name ?? '').toLowerCase().trim();
  const k = /^carnival (adventure|encounter)$/.test(s) ? 'carnivalgrand' : /^carnival /.test(s) ? 'carnival' : / of the seas$/.test(s) ? 'royal' : / princess$/.test(s) ? 'princess'
    : /^celebrity (edge|apex|beyond|ascent|xcel)$/.test(s) ? 'edge' : /^celebrity /.test(s) ? 'celebrity' : /^queen (mary 2|victoria|elizabeth|anne)$/.test(s) ? 'cunard'
    : /dam$/.test(s) ? 'hal' : /^costa /.test(s) ? 'costa' : /^aida/.test(s) ? 'aida' : /^azamara /.test(s) ? 'azamara'
    : /^(viking |seven seas |silver |europa|riviera$|vista$|marina$|insignia$|nautica$|sirena$|regatta$)/.test(s) ? 'small' : '';
  return k ? 'cruise_' + k : 'cruise';
}
// ---- Navies -----------------------------------------------------------------------------------------------------------------
/** The RAN's greys: Haze Grey on today's surface fleet, the Storm Grey it replaced (from 1954) on the museum ships; decks in
 *  Pewter; black boot topping; red antifouling; dark radar faces; the red kangaroo on a funnel. */
const HAZE = '#9ea4a6', STORM = '#868e89', PEWTER = '#585c5e', BOOT = '#1d1e20', PANEL = '#3d4447', KANGA = '#c8102e';
interface WH { L: number; W: number; H: number; d: number; bow?: number; rake?: number; rise?: number; riseT?: number; tw?: number; wl?: number; full?: number; hull: string; bootH?: number; deck?: string; step?: [number, number]; stemW?: number; boot?: string }
/** A warship's hull, L by W, its deck H above the water at midships and its keel d below: a fine bow, raked `rake` at the
 *  forefoot; the deck's sheer rising `rise` to the stem over the forward riseT of the length; flared sides (the waterline wl of
 *  the beam); a transom tw of the beam wide; the deck stepping down step[1] from step[0] of the way aft (to a flight deck a level
 *  lower); stemW of the beam left at the stem's deck, flaring out over a fine forefoot (a carrier's bow). Gives back the deck: half
 *  its width, its height and z, t of the way aft. */
function warHull(b: B, o: WH) {
  const { L, W, H, d, bow = 0.3, rake = L * 0.04, rise = 1.5, riseT = 0.3, tw = 0.8, wl = 0.94, full = 0.75, hull, bootH = 0.9, deck = PEWTER, step, stemW = 0, boot = BOOT } = o;
  const fine = (t: number, sy: number) => { const k = Math.max(0, sy) / H, f0 = Math.min(1, t / bow) ** (full + 0.35 * (1 - k)), f = f0 + (1 - f0) * stemW * k * k; return f * (t > 0.7 ? 1 - ((t - 0.7) / 0.3) ** 1.5 * (1 - tw) * (sy < 0 ? 1.6 : 1) : 1); };
  const up = (t: number) => rise * (1 - Math.min(1, t / riseT)) ** 2 - (step && t > step[0] ? step[1] : 0), z = (t: number) => -L / 2 + t * L;
  const S = [[0, -d], [0.4 * wl, -d], [0.9 * wl, -0.45 * d], [wl, 0], [wl + (1 - wl) * (bootH / H), bootH], [1, H]]; S.push(...S.slice(1).reverse().map(([x, y]) => [-x, y]));
  const T = [0, 0.03, 0.08, 0.15, 0.25, 0.4, 0.6, 0.8, 1].map((t) => t * bow).concat([0.5, 0.7, 0.8, 0.9, 0.96, 1], step ? [step[0], step[0] + 0.002] : []).sort((a, b) => a - b), col = new Map([[3, boot], [4, hull], [5, deck]]);
  loft(b, T.map((t) => S.map(([sx, sy]) => [sx * (W / 2) * fine(t, sy), sy === H ? H + up(t) : sy, z(t) + rake * (1 - Math.min(1, t / bow)) * ((H - sy) / (H + d))])), (j) => col.get(j <= 5 ? j : 10 - j) ?? '#6b2b26', { cap0: stemW ? hull : undefined, cap1: hull });
  const half = (t: number) => (W / 2) * fine(t, H), top = (t: number) => H + up(t);
  /** A deckhouse that is part of the hull: from t0 to t1 of the way aft, its sides `inset` in from the deck's edge all along, so it
   *  narrows where the hull does, drawn in tx by its top; standing on the deck, down its sheer, and hgt high over the deck at its
   *  middle; its front raked aft `rake` at the top and its back forward rakeA; a band of glazing glass[1] high from glass[0] above
   *  its lowest foot. Gives back the height of its roof. */
  const house = (t0: number, t1: number, hgt: number, o: { inset?: number; tx?: number; rake?: number; rakeA?: number; hex: string; glass?: [number, number]; roof?: string }) => {
    const { inset = 0, tx = 0, rake = 0, rakeA = 0, hex } = o, n = Math.max(2, Math.ceil((t1 - t0) * 40)), ts = Array.from({ length: n + 1 }, (_, i) => t0 + ((t1 - t0) * i) / n);
    const yb = Math.min(...ts.map(top)), level = top((t0 + t1) / 2) + hgt;
    const ring = (y: number | null, out = 0): V3[] => { const k = y == null ? 0 : (y - yb) / (level - yb), side = ts.map((t, i) => [Math.max(0.3, half(t) - inset - tx * k + out), y ?? top(t) - 0.3, z(t) + (i === 0 ? rake * k - out : i === n ? out - rakeA * k : 0)]);
      return [...side, ...side.slice().reverse().map(([x, yy, zz]) => [-x, yy, zz])]; };
    loft(b, [ring(null), ring(level)], () => hex, { cap1: o.roof ?? hex });
    if (o.glass) loft(b, [ring(yb + o.glass[0], 0.05), ring(yb + o.glass[0] + o.glass[1], 0.05)], () => glass, { glow: 1 });
    return level;
  };
  return { half, top, z, house };
}
/** A gun on a deck at y, z: a faceted shield w by l and h high, and n barrels len long; `aft`, it trains astern. */
function gun(b: B, y: number, z: number, w: number, h: number, l: number, n: number, len: number, hex: string, aft = false) {
  cabin(b, y, z, w, h, l, { rf: aft ? 0.2 : w * 0.35, ra: aft ? w * 0.35 : 0.2, tx: w * 0.1, rake: aft ? 0 : h * 0.6, rakeA: aft ? h * 0.6 : 0, hex });
  const s = aft ? 1 : -1, yb = y + h * 0.45, z0 = z + s * (l / 2 - 0.6), z1 = z0 + s * len;
  for (let i = 0; i < n; i++) b.tube(n === 1 ? 0 : (i - (n - 1) / 2) * w * 0.38, [[Math.min(z0, z1), aft ? 0.16 : 0.1, yb], [Math.max(z0, z1), aft ? 0.1 : 0.16, yb]], 6, hex);
}
/** A mast at x, z from y: a tapering lattice h high and w across, its yards at fractions of its height, a pole and a masthead light. */
function mast(b: B, x: number, y: number, z: number, h: number, w: number, hex: string, yards = [0.7]) {
  b.box(x, y, z, w, h, w, hex, { tx: w * 0.3, tz: w * 0.3 }); for (const f of yards) b.box(x, y + h * f, z, w * 2.5 + h * 0.15, 0.18, 0.25, hex);
  b.box(x, y + h, z, 0.2, h * 0.2, 0.2, hex).box(x, y + h * 1.2, z, 0.4, 0.4, 0.4, '#fff', { glow: 6 });
}
/** A sphere r across at x, y, z: a radome. */
const ball = (b: B, x: number, y: number, z: number, r: number, hex: string) => b.tube(x, [[z - r, 0.01, y], [z - r * 0.7, r * 0.71, y], [z, r, y], [z + r * 0.7, r * 0.71, y], [z + r, 0.01, y]], 8, hex);
/** A flat polygon of n sides, r round, centred on c in the plane of unit vectors u and v: an array face. */
function face(b: B, c: number[], u: number[], v: number[], r: number, hex: string, n = 8) {
  const P = Array.from({ length: n }, (_, i) => { const a = ((i + 0.5) / n) * Math.PI * 2, p = Math.cos(a) * r, q = Math.sin(a) * r; return [c[0] + u[0] * p + v[0] * q, c[1] + u[1] * p + v[1] * q, c[2] + u[2] * p + v[2] * q]; });
  b.fin(P, hex);
}
/** The red kangaroo of the Roundel of Australia (Wikimedia Commons, File:Roundel_of_Australia.svg), as the RAN paints it on its
 *  ships: the file's outline flattened from its curves, facing left, nose at 0 and feet at 0, 100 high. */
const ROO = [
  40, 75, 42.1, 76.3, 48, 86.9, 55, 93.4, 64.4, 98.4, 74.2, 100, 81.9, 99, 92.4, 93.7, 117.6, 72.8, 125.8, 67.1, 134.5, 62.5, 138.1, 61.6, 143.3,
  61.5, 147.2, 62.6, 152.2, 66.5, 155.2, 74.8, 156.2, 75.6, 156.8, 75, 157.5, 68.3, 155.4, 62.1, 149.7, 56.6, 142.6, 54.5, 135.1, 54.6, 126.7, 56.2,
  115.9, 60.7, 103.6, 67.9, 101.1, 68.5, 99.6, 67.8, 87.4, 58.2, 75.7, 52.3, 72.4, 41.3, 71.9, 23.1, 70.8, 20.5, 54.5, 11.2, 42.3, 1.5, 41.5, 3.2,
  38.2, 1.5, 37.3, 3.1, 33.6, 0, 34.3, 3.2, 40.3, 10.7, 52.4, 16.4, 58.9, 21.3, 61.5, 24.7, 64, 32, 65.5, 51.8, 61.3, 55.7, 54.1, 55.6, 53.2, 54.5,
  56.2, 42.8, 57.8, 40.2, 59.4, 40.5, 60.3, 42.9, 61.3, 41.4, 61.2, 37.5, 56.1, 36.3, 54.1, 37.6, 45.1, 49, 33.5, 52.9, 20, 63.7, 4.3, 63.6, 1.1,
  65.3, 0, 68.1, 0.9, 70.3, 9.7, 74.7, 14.4, 78.2, 19.5, 80.1, 26.9, 86.5, 34, 89, 35, 88.8, 34.9, 87.9, 31.5, 82.6, 24.7, 77.8, 31.1, 73.1
];
let rooTris: number[][] | undefined;
/** The kangaroo, s high, on a funnel's or deckhouse's side at x, facing forward on either side, its feet at y and its middle at z. */
function roo(b: B, x: number, y: number, z: number, s: number) {
  const P = Array.from({ length: ROO.length / 2 }, (_, i) => new THREE.Vector2(ROO[2 * i], ROO[2 * i + 1]));
  rooTris ??= THREE.ShapeUtils.triangulateShape(P, []);
  const at = (i: number) => [x, y + (P[i].y / 100) * s, z - ((78.75 - P[i].x) / 100) * s];
  for (const [p, q, r] of rooTris) b.fin([at(p), at(q), at(r)], KANGA);
}
/** HMAS Vampire (D11), a Daring-class destroyer of 1959, at the Maritime Museum since 1997: flush-decked, her sheer rising to the
 *  bow; A and B turrets forward, the second raised; the bridge her 1970s refit enclosed; the forward funnel inside the lattice
 *  foremast (the "mack") under a white radome, a second funnel amidships; the after superstructure with its Bofors; X turret
 *  trained astern, and the Limbo mortar's well to port. Storm Grey, a black boot topping, black funnel caps. */
function vampire() {
  const b = new B(), L = 118.6, W = 13.1, g = STORM, h = warHull(b, { L, W, H: 4.6, d: 4.2, bow: 0.3, rake: 5, rise: 2.4, riseT: 0.45, tw: 0.75, hull: g, bootH: 1 }), y = h.top, at = h.z;
  gun(b, y(0.17), at(0.17), 4.2, 2.4, 5.6, 2, 5.5, g);
  cabin(b, y(0.25), at(0.25), 5, 1.9, 5.5, { rf: 2, ra: 0.5, hex: g }); gun(b, y(0.25) + 1.9, at(0.25), 4.2, 2.4, 5.6, 2, 5.5, g);
  const yb = y(0.33); cabin(b, yb, at(0.45), 8.6, 2.6, 36, { rf: 3, ra: 0.8, tx: 0.3, hex: g }); // the deckhouse from the bridge to the second funnel
  cabin(b, yb + 2.6, at(0.32), 7.4, 2.8, 7, { rf: 2.5, ra: 0.4, rake: 0.6, hex: g, glass: [0.9, 1.1] }); b.box(0, yb + 5.4, at(0.32), 6, 0.6, 4.5, g);
  for (const s of [-1, 1]) b.box(s * 3.4, yb + 2.6, at(0.35), 1.4, 1.2, 1.6, g).box(s * 3.4, yb + 3.4, at(0.35) - 1.6, 0.12, 0.12, 2.2, g); // single Bofors on the wings
  lights(b, 4.4, yb + 3.4, at(0.32));
  stack(b, yb + 2.6, at(0.41), 3.6, 5, [[4, g], [1, BOOT]], 1); mast(b, 0, yb + 2.6, at(0.41) - 3.2, 13, 1.6, g, [0.55, 0.8]); ball(b, 0, yb + 17, at(0.41) - 3.2, 1.3, '#e9e8e3');
  stack(b, yb + 2.6, at(0.53), 3.4, 4.6, [[3.4, g], [1, BOOT]], 1);
  const ya = y(0.65); cabin(b, ya, at(0.65), 7.6, 2.6, 15, { rf: 1, ra: 2, tx: 0.2, hex: g }); mast(b, 0, ya + 2.6, at(0.61), 7, 0.9, g);
  gun(b, ya + 2.6, at(0.68), 1.6, 1, 1.8, 2, 2, g); // the twin Bofors aft
  gun(b, y(0.79), at(0.79), 4.2, 2.4, 5.6, 2, 5.5, g, true); b.box(-2.2, y(0.88), at(0.88), 2.2, 1.3, 2.6, g);
  return b;
}
/** HMAS Onslow (SSG 60), an Oberon-class submarine of 1969, beside Vampire: a round hull awash, the bulbous sonar dome at the bow
 *  her 1980s refit gave her, the flat-topped casing along her back, the tall fin forward of amidships with its periscopes and
 *  masts, a rudder at the stern. Matt black. */
function onslow() {
  const b = new B(), L = 89.9, R = 4.05, k = '#1b1c1e', yc = 1 - R;
  b.tube(0, [[-L / 2, 0.05, yc - 0.8], [-L / 2 + 0.8, 2.1, yc - 0.6], [-L / 2 + 2.8, 3.5, yc - 0.3], [-L / 2 + 7, R, yc], [L * 0.15, R, yc], [L * 0.3, 3.3, yc + 0.1], [L * 0.42, 1.8, yc + 0.3], [L / 2 - 1, 0.5, yc + 0.4], [L / 2, 0.05, yc + 0.4]], 14, k);
  cabin(b, yc + R - 1, -L / 2 + 6 + (L * 0.88 - 6) / 2, 3.4, 2.2, L * 0.88 - 6, { rf: 1.7, ra: 1.7, ef: 3, ea: 4, tx: 0.3, hex: k }); // the casing, its top 2.2 m above the water
  const zf = -L / 2 + 0.39 * L; cabin(b, 2.2, zf, 2.4, 5.5, 11.5, { rf: 1.2, ra: 1.2, ef: 2, ea: 3, tx: 0.2, hex: k });
  b.box(0, 7.7, zf - 2.5, 0.3, 2.4, 0.3, k).box(0, 7.7, zf - 1, 0.35, 1.8, 0.35, k).box(0, 7.7, zf + 1.4, 0.5, 1.3, 0.9, k).box(0, 10.3, zf - 2.5, 0.3, 0.3, 0.3, '#fff', { glow: 6 });
  b.fin([[0, yc + 0.4, L / 2 - 6], [0, yc + 4.2, L / 2 - 4.6], [0, yc + 4.2, L / 2 - 3], [0, yc + 0.4, L / 2 - 2.4]], k);
  lights(b, 1.3, 6.8, zf - 3);
  return b;
}
/** HMAS Advance (P 83), an Attack-class patrol boat of 1968 and the museum's still-working ship: a 40 mm Bofors on the foredeck,
 *  the bridge 40% aft with an open flying bridge, a pole mast with its radar, and the awning her after deck carries for visitors.
 *  The same boat in Haze Grey stands for a navy's patrol boats when nothing more is known. */
function advance(g = STORM) {
  const b = new B(), L = 32.8, W = 6.1, h = warHull(b, { L, W, H: 2.3, d: 1.9, bow: 0.38, rake: 2.2, rise: 0.8, riseT: 0.4, tw: 0.85, hull: g, bootH: 0.4 }), y = h.top, at = h.z;
  b.box(0, y(0.16), at(0.16), 1.6, 0.6, 1.6, g); gun(b, y(0.16) + 0.6, at(0.16), 1.4, 1.1, 1.8, 1, 2.6, g);
  const yb = y(0.4); cabin(b, yb, at(0.4), 4.6, 2.3, 7.5, { rf: 1.4, ra: 0.3, rake: 0.5, hex: g, glass: [1.2, 0.8] }); cabin(b, yb + 2.3, at(0.42), 3.8, 1, 4.5, { rf: 1, ra: 0.3, hex: g });
  b.box(0, yb + 3.3, at(0.45), 0.25, 4, 0.25, g).box(0, yb + 6.4, at(0.45), 2.2, 0.2, 0.4, PANEL).box(0, yb + 7.3, at(0.45), 0.3, 0.3, 0.3, '#fff', { glow: 6 }); lights(b, 2.4, yb + 1.6, at(0.38));
  const z0 = at(0.58), z1 = at(0.95); for (const z of [z0, (z0 + z1) / 2, z1]) for (const s of [-1, 1]) b.box(s * 2.2, y(0.8), z, 0.08, 2.1, 0.08, steel);
  b.box(0, y(0.8) + 2.1, (z0 + z1) / 2, 4.8, 0.1, z1 - z0 + 0.6, '#d9d6cc');
  return b;
}
/** The Hobart-class destroyers (Hobart, Brisbane, Sydney; 2017-20), Navantia's F100 enlarged, as she looks side on: a high, flared
 *  bow and a long forecastle with the 5-inch gun; the launcher's raised deck before the tall, narrow forward deckhouse, the bridge
 *  windows across its front and the octagonal SPY-1D faces high up, the kangaroo beside them, a lattice mast of platforms on top;
 *  a long block amidships flush with the hull's sides, stepped up aft with a pole mast, the uptakes and a satcom dome; then the
 *  deck a level down for the hangar, with the Phalanx on its roof, and the flight deck over the stern. */
function hobart() {
  const b = new B(), L = 147.2, W = 18.6, g = HAZE, h = warHull(b, { L, W, H: 7.2, d: 5, bow: 0.3, rake: 7, rise: 3.6, riseT: 0.42, tw: 0.86, hull: g, step: [0.64, 2.8] }), y = h.top, at = h.z;
  const wide = (t: number) => 2 * h.half(t) - 0.3;
  gun(b, y(0.14), at(0.14), 3.4, 2.2, 5.4, 1, 7.5, g);
  const yv = h.house(0.19, 0.28, 4.5, { inset: 0.5, tx: 0.4, rake: 1.5, hex: g }); b.box(0, yv, at(0.235) + 1, wide(0.2) - 6, 0.25, 8, '#7f8587'); // the 48 cells
  // the forward deckhouse: 22 m from the deck, its front sloping back and its sides in
  const yt = y(0.34), zt = at(0.3375), lt = 18.4, ht = 18, wt = W - 2.4, rk = 2.5, tx = 1.5; cabin(b, yt, zt, wt, ht, lt, { rf: 4, ra: 4, tx, rake: rk, rakeA: 0.5, hex: g });
  const front = (k: number) => zt - lt / 2 + rk * (k / ht), half = (k: number) => wt / 2 - tx * (k / ht);
  b.out([[-half(7.5) + 1, yt + 7.5, front(7.5) - 0.06], [half(7.5) - 1, yt + 7.5, front(7.5) - 0.06], [half(9) - 1, yt + 9, front(9) - 0.06], [-half(9) + 1, yt + 9, front(9) - 0.06]], rgb(glass), [0, yt + 8, zt], 1);
  b.box(0, yt + 7, front(7) + 1.6, wt + 2.2, 1.6, 3.2, g); lights(b, wt / 2 + 1.1, yt + 7.8, front(7) + 1.6);
  // the four SPY faces on the deckhouse's chamfered corners, looking out at 45 degrees fore and aft to either side
  const k = 12.5, c = 4 * (1 - Math.SQRT1_2) - 0.15, back = (q: number) => zt + lt / 2 - 0.5 * (q / ht);
  for (const s of [-1, 1]) {
    for (const [zc, f] of [[front(k) + c, -1], [back(k) - c, 1]]) face(b, [s * (half(k) - c), yt + k, zc], [Math.SQRT1_2, 0, -s * f * Math.SQRT1_2], [0, 1, 0], 2.3, PANEL);
    roo(b, s * (half(11) + 0.1), yt + 10.6, front(11) + 6, 2.2); ball(b, s * (half(ht) - 1.4), yt + ht + 0.9, front(ht) + 1.8, 1.1, '#dcdedd');
  }
  // the lattice mast: a tapering tower of platforms, a topmast over it
  const mc = '#767c7f', ym0 = yt + ht, zM = zt + 2.5; b.box(0, ym0, zM, 5, 20, 5, mc, { tx: 1.6, tz: 1.6 });
  for (const [k, w] of [[4, 12], [9.5, 13], [15, 8], [19, 5]]) b.box(0, ym0 + k, zM, w, 0.6, 3, mc);
  ball(b, 0, ym0 + 16.6, zM - 1.6, 1, '#dcdedd'); b.box(0, ym0 + 20, zM, 0.6, 10, 0.6, mc).box(0, ym0 + 25, zM, 4, 0.25, 0.3, mc).box(0, ym0 + 30, zM, 0.4, 0.4, 0.4, '#fff', { glow: 6 });
  // amidships, flush with the hull's sides, stepped up aft
  const ym = y(0.52); h.house(0.4, 0.64, 8, { tx: 0.3, hex: g });
  const zu = at(0.565); cabin(b, ym + 8, zu, W - 6, 4.5, 0.13 * L, { rf: 0.5, ra: 0.5, tx: 0.3, hex: g });
  b.box(0, ym + 12.5, at(0.535), 0.5, 10, 0.5, g).box(0, ym + 19.5, at(0.535), 4, 0.2, 0.3, g).box(0, ym + 22.5, at(0.535), 0.4, 0.4, 0.4, '#fff', { glow: 6 });
  stack(b, ym + 12.5, at(0.585), 3.5, 5, [[2, g], [0.5, BOOT]], 0.5); b.box(0, ym + 12.5, at(0.62), 2, 1.5, 2, g); ball(b, 0, ym + 15.6, at(0.62), 1.8, '#e2e3e1');
  // a level down: the hangar, the Phalanx on its roof, the flight deck
  const yh = y(0.7); h.house(0.645, 0.79, 8.3, { tx: 0.4, hex: g }); b.box(0, yh + 8.3, at(0.66), 1.8, 1.4, 1.8, g); ball(b, 0, yh + 10.5, at(0.66), 0.9, '#dcdedd');
  b.box(0, y(0.9) + 0.03, at(0.9), 0.25, 0.04, 24, white);
  return b;
}
/** The Anzac-class frigates (Arunta to Perth), MEKO 200s, as their 2010s upgrades left them: a raked, flared bow; the 5-inch gun;
 *  the superstructure from just behind it nearly to the stern, the bridge a deck higher than the rest; the old lattice foremast with
 *  its domes; amidships the new radar mast, a tapering pylon under a head of CEAFAR panels with a lattice topmast and its antenna;
 *  the squat funnel raked aft with the kangaroo, satcom domes, the hangar, a short flight deck. Without the kangaroo it stands for
 *  any navy's frigate. */
function anzac(ran = true) {
  const b = new B(), L = 118, W = 14.8, g = HAZE, mc = '#767c7f', h = warHull(b, { L, W, H: 7, d: 4.3, bow: 0.3, rake: 6, rise: 1.8, riseT: 0.4, tw: 0.82, hull: g }), y = h.top, at = h.z;
  gun(b, y(0.2), at(0.2), 3.4, 2.2, 5.2, 1, 6.5, g);
  h.house(0.26, 0.32, 4, { inset: 1, tx: 0.3, rake: 0.8, hex: g }); // a step before the bridge
  const yb = y(0.36); h.house(0.3, 0.42, 10, { inset: 1, tx: 0.5, rake: 1.4, hex: g, glass: [7.4, 1.4] }); lights(b, h.half(0.3) - 0.9, yb + 8, at(0.3));
  const ym = y(0.65), roof = h.house(0.42, 0.88, 7.5, { inset: 1, tx: 0.3, hex: g });
  mast(b, 0, roof, at(0.47), 13, 2.4, mc, [0.45, 0.7, 0.88]); for (const s of [-1, 1]) ball(b, s * 2, roof + 6, at(0.47) + 0.8, 1.1, '#dcdedd');
  for (const s of [-1, 1]) b.box(s * (W / 2 - 0.95), ym + 0.4, at(0.62), 0.1, 3.8, 0.14 * L, '#3a3f42'); // the boat bays
  // the radar mast: a pylon tapering to a head of CEAFAR faces, a lattice topmast with its antenna
  const zt = at(0.575); cabin(b, roof, zt, 8, 11, 8, { rf: 2, ra: 2, tx: 1.8, rake: 1.8, rakeA: 1.8, hex: g });
  const yh = roof + 11; cabin(b, yh, zt, 4.6, 6.5, 4.6, { rf: 1.2, ra: 1.2, tx: -0.9, rake: -0.9, rakeA: -0.9, hex: g }); cabin(b, yh + 6.5, zt, 6.2, 1.2, 6.2, { rf: 1.6, ra: 1.6, tx: 1, rake: 1, rakeA: 1, hex: g });
  for (const s of [-1, 1]) { face(b, [0, yh + 3.6, zt + s * 3.1], [1, 0, 0], [0, 1, 0], 1.7, PANEL, 4); face(b, [s * 3.1, yh + 3.6, zt], [0, 0, 1], [0, 1, 0], 1.7, PANEL, 4); }
  b.box(0, yh + 7.7, zt, 1.4, 10, 1.4, mc, { tx: 0.45, tz: 0.45 }).box(0, yh + 11, zt, 6.5, 2.2, 0.4, PANEL).box(0, yh + 17.7, zt, 0.4, 0.4, 0.4, '#fff', { glow: 6 });
  cabin(b, roof, at(0.665), 4.6, 6, 6.5, { rf: 0.6, ra: 0.6, tx: 0.4, rake: 2.2, rakeA: -2.2, hex: g }); if (ran) for (const s of [-1, 1]) roo(b, s * 2.2, roof + 2, at(0.665) + 1.1, 2);
  ball(b, 3, roof + 1.3, at(0.72), 1.3, '#dcdedd'); ball(b, -3, roof + 1.3, at(0.78), 1.3, '#dcdedd');
  b.box(0, y(0.94) + 0.03, at(0.94), 0.25, 0.04, 12, white);
  return b;
}
/** The Canberra-class landing helicopter docks (Canberra, Adelaide; 2014-15): a flight deck the length of the ship, 27.5 m up, its
 *  ski-jump rising 13 degrees at a broad bow that flares out over a fine forefoot; the long island flush with the starboard side,
 *  two towers on it under their lattice masts, the bridge in the forward one; side ports, and the well deck's gate in the transom. */
function lhd() {
  const b = new B(), L = 230.8, W = 32, H = 27.5, g = HAZE, mc = '#767c7f', h = warHull(b, { L, W, H, d: 7, bow: 0.2, rake: 10, rise: 5.8, riseT: 0.11, tw: 0.95, wl: 0.86, full: 0.3, hull: g, bootH: 1.5, stemW: 0.38 }), at = h.z;
  const xi = W / 2 - 6.5; cabin(b, H, at(0.61), 13, 10, 0.31 * L, { rf: 1.5, ra: 1.5, tx: 0.4, hex: g, x: xi });
  const z1 = at(0.51), z2 = at(0.68);
  cabin(b, H + 10, z1, 12, 12, 22, { rf: 2, ra: 1, tx: 1.2, rake: 2, rakeA: 1, hex: g, glass: [8.4, 1.8], x: xi }); mast(b, xi, H + 22, z1 + 2, 14, 2.6, mc, [0.4, 0.65, 0.85]);
  cabin(b, H + 10, z2, 11, 10, 18, { rf: 1, ra: 1, tx: 1.2, rake: 1, rakeA: 1.5, hex: g, x: xi }); mast(b, xi, H + 20, z2, 13, 2.2, mc, [0.5, 0.8]);
  b.box(xi, H + 10, at(0.6), 6, 6, 8, g, { tx: 0.8, tz: 0.8 }); ball(b, xi - 3, H + 11.5, at(0.75), 1.6, '#e2e3e1'); lights(b, xi + 6.2, H + 18, z1 - 9);
  for (let t = 0.13; t < 0.95; t += 0.03) b.box(0, h.top(t) + 0.03, at(t), 0.4, 0.04, 3.5, white); // the centreline
  for (let t = 0.3; t < 0.92; t += 0.12) b.box(-W / 2 + 7, H + 0.03, at(t), 5, 0.04, 0.35, white); // landing spots to port
  // the sides: the catwalk's shadow under the deck edge, and the side ports into the hangar and the vehicle decks
  const side = (y: number) => (W / 2) * (0.87 + 0.13 * ((y - 1.5) / (H - 1.5))) + 0.06;
  for (const s of [-1, 1]) { b.box(s * side(H - 1.6), H - 2.1, at(0.55), 0.12, 1.1, L * 0.8, '#5d6365'); for (const [t, y0, w, hh] of [[0.62, 12, 14, 7], [0.78, 7, 10, 6], [0.32, 14, 8, 4]]) b.box(s * side(y0 + hh / 2), y0, at(t), 0.12, hh, w, '#2a2d2f'); }
  b.box(0, 1, L / 2 + 0.05, 16.8, 10, 0.12, '#2a2d2f');
  return b;
}
/** HMAS Choules (L100), ex-RFA Largs Bay, a Bay-class landing ship docked at Fleet Base East: a short forecastle under a tall block
 *  of five decks, the bridge windows round its top and masts and a dome on its roof; the crane behind it, its jib reaching up past
 *  the block; a low deckhouse the length of the dock aft, windows along it, the flight deck on its roof; the stern gate. */
function choules() {
  const b = new B(), L = 176.6, W = 26.4, g = HAZE, mc = '#767c7f', h = warHull(b, { L, W, H: 9, d: 5, bow: 0.2, rake: 5, rise: 1, riseT: 0.2, tw: 0.95, hull: g, stemW: 0.15 }), y = h.top, at = h.z;
  const ya = y(0.25); h.house(0.08, 0.42, 19, { inset: 0.3, tx: 0.2, hex: g, glass: [16.2, 1.7] }); lights(b, h.half(0.1) - 0.3, ya + 17, at(0.1));
  cabin(b, ya + 19, at(0.2), W - 8, 3, 18, { rf: 2, ra: 0.5, hex: g }); mast(b, 0, ya + 22, at(0.18), 15, 2.2, mc, [0.45, 0.75]); mast(b, 4, ya + 22, at(0.26), 12, 1.6, mc); mast(b, -4, ya + 22, at(0.27), 10, 1.4, mc); ball(b, 0, ya + 23.6, at(0.24), 1.8, '#e2e3e1');
  const zc = at(0.455), yc = y(0.455); b.box(-7, yc, zc, 3, 9, 3, g); b.tube(-7, [[zc - 22, 0.5, yc + 32], [zc, 0.7, yc + 9]], 6, '#c9cbc8');
  const yl = y(0.72); h.house(0.47, 0.96, 3, { inset: 0.4, hex: g, glass: [1, 1] }); b.box(0, yl + 3.03, at(0.8), 0.35, 0.04, 30, white);
  b.box(0, 1, L / 2 + 0.05, 14, 7, 0.12, '#2a2d2f');
  return b;
}
/** The Supply-class replenishment oilers (Supply, Stalwart; 2021), Navantia's Cantabria design: a high, near-plumb bow; the bridge
 *  block forward, stepped down aft, under a lattice mast; two replenishment gantries over the tank deck's pipes; the after block
 *  with the tall sloped tower of the funnel and main mast, the kangaroo on it; the hangar and the flight deck over the stern. */
function supply() {
  const b = new B(), L = 173.9, W = 23, g = HAZE, mc = '#767c7f', h = warHull(b, { L, W, H: 10, d: 6, bow: 0.22, rake: 4, rise: 0.8, riseT: 0.2, tw: 0.9, hull: g }), y = h.top, at = h.z;
  const yb = y(0.17); h.house(0.09, 0.25, 11, { inset: 0.6, tx: 0.4, hex: g, glass: [8.8, 1.6] }); h.house(0.245, 0.325, 6, { inset: 1.5, tx: 0.3, hex: g });
  mast(b, 0, yb + 11, at(0.22), 16, 1.6, mc, [0.45, 0.7, 0.85]); lights(b, (W - 1.5) / 2 + 0.2, yb + 9.5, at(0.12));
  for (const t of [0.375, 0.585]) { const z = at(t), yy = y(t); for (const s of [-1, 1]) b.box(s * 5, yy, z, 1.4, 17, 1.6, '#3a3e40'); b.box(0, yy + 17, z, 12, 1.2, 1.6, g).box(0, yy, z + 3, 1.4, 14, 1.4, g); }
  for (const s of [-1, 1]) b.box(s * 3, y(0.48), at(0.48), 0.8, 0.8, L * 0.3, '#7a8082');
  const ya = y(0.74); h.house(0.62, 0.86, 11, { inset: 0.6, tx: 0.4, hex: g });
  const zT = at(0.665); cabin(b, ya + 11, zT, W - 9, 11, 12, { rf: 0.6, ra: 0.6, tx: 1, rake: 4, hex: g }); mast(b, 0, ya + 22, zT + 1.5, 14, 1.8, mc, [0.4, 0.7]);
  for (const s of [-1, 1]) roo(b, s * ((W - 9) / 2 - 0.3), ya + 14, zT + 1, 2.4);
  b.box(0, y(0.93) + 0.03, at(0.93), 0.3, 0.04, 14, white);
  return b;
}
/** The Arafura-class offshore patrol vessels (Arafura, Eyre; 2022-): a high-sided hull, windows along it aft; a low step, then the
 *  bridge block amidships under an enclosed, tapering mast and a radome; the exhaust tower behind it, the boat and its crane, the
 *  long open utility deck aft. */
function arafura() {
  const b = new B(), L = 80, W = 13, g = HAZE, mc = '#767c7f', h = warHull(b, { L, W, H: 7.5, d: 4, bow: 0.3, rake: 5, rise: 1, riseT: 0.3, tw: 0.9, hull: g }), y = h.top, at = h.z;
  for (const t of [0.76, 0.82, 0.88, 0.94]) for (const s of [-1, 1]) b.box(s * (h.half(t) * 0.985 + 0.05), 7.5 - 2.6, at(t), 0.08, 1.1, 3.6, glass, { glow: 1 });
  h.house(0.25, 0.42, 2, { inset: 1, hex: g });
  const ys = y(0.5); h.house(0.42, 0.58, 7, { inset: 0.6, tx: 0.4, rake: 1.6, hex: g, glass: [5, 1.4] }); lights(b, (W - 1.5) / 2, ys + 5.5, at(0.45));
  cabin(b, ys + 7, at(0.53), 3, 8, 3, { rf: 0.7, ra: 0.7, tx: 0.8, rake: 0.8, rakeA: 0.8, hex: g }); b.box(0, ys + 15, at(0.53), 0.9, 4, 0.9, mc, { tx: 0.3, tz: 0.3 }).box(0, ys + 17, at(0.53), 3.4, 0.3, 0.5, PANEL).box(0, ys + 19.2, at(0.53), 0.4, 0.4, 0.4, '#fff', { glow: 6 });
  ball(b, 2.4, ys + 8, at(0.49), 1.1, '#e2e3e1');
  cabin(b, y(0.62), at(0.62), 5.5, 11, 6.4, { rf: 0.8, ra: 0.8, tx: 0.6, rakeA: 2.5, hex: g });
  const zc = at(0.69); b.box(3.5, y(0.69), zc, 1, 4, 1, g); b.tube(3.5, [[zc - 0.4, 0.25, y(0.69) + 4], [zc + 6, 0.2, y(0.69) + 6]], 5, g); b.box(-3.2, y(0.69) + 0.5, zc, 2.6, 1.2, 8, '#2b2e30');
  rail(b, W / 2 - 0.9, y(0.86), at(0.74), at(0.99), 1.1);
  return b;
}
/** A square-rigged sailing ship, the Endeavour replica or the barque James Craig: a dark hull with a bluff bow, a wooden deck and
 *  a raised quarterdeck, three masts with their sails furled on the yards (the mizzen a gaff), a bowsprit and the stays to it. */
function barque() {
  const b = new B(), L = 40, W = 9, wood = '#8a6a45', spar = '#5e4730', h = warHull(b, { L, W, H: 3.4, d: 3.5, bow: 0.3, rake: 1.5, rise: 1.3, riseT: 0.5, tw: 0.78, full: 0.25, hull: '#2a2522', bootH: 0.3, deck: '#9a8466' }), y = h.top, at = h.z;
  cabin(b, y(0.86), at(0.86), W * 0.75, 1.2, 9, { rf: 1, ra: 1.8, hex: '#2a2522' });
  const top = (t: number, mh: number) => y(t) + mh;
  for (const [t, mh, yards] of [[0.2, 26, 3], [0.45, 30, 3], [0.72, 20, 0]] as const) {
    const z = at(t); b.box(0, y(t), z, 0.6, mh, 0.6, wood, { tx: 0.2, tz: 0.2 }); b.box(0, top(t, mh), z, 0.3, 0.3, 0.3, '#fff', { glow: t === 0.45 ? 6 : 0 });
    for (let i = 0; i < yards; i++) { const yy = y(t) + mh * (0.42 + i * 0.2), w = 15 - i * 3.5; b.box(0, yy, z, w, 0.25, 0.25, spar).box(0, yy + 0.25, z, w * 0.9, 0.4, 0.45, '#e9e3d2'); }
    if (!yards) { b.box(0, y(t) + 2, z + 4, 0.2, 0.2, 8, spar).box(0, y(t) + 2.25, z + 4, 0.35, 0.35, 7.4, '#e9e3d2'); b.tube(0, [[z + 0.2, 0.1, y(t) + mh * 0.6], [z + 7, 0.1, y(t) + mh * 0.75]], 4, spar); }
    b.tube(0, [[-L / 2 - 9, 0.05, y(0) + 5], [z, 0.05, top(t, mh) * 0.97]], 3, '#2a2522'); // the stay forward
  }
  b.tube(0, [[-L / 2 - 10, 0.12, y(0) + 5.2], [-L / 2 + 2, 0.32, y(0) + 0.9]], 6, spar); lights(b, W / 2, y(0.5) + 1, at(0.5));
  return b;
}
/** The RAN's ships by name, as AIS gives it after HMAS, NUSHIP or WARSHIP, and by MMSI where its name says nothing
 *  ("AUSTRALIAN WARSHIP"; the MMSIs from tracking sites, December 2026). */
const RAN: Record<string, string> = {
  hobart: 'hobart', brisbane: 'hobart', sydney: 'hobart', arunta: 'anzac', warramunga: 'anzac', stuart: 'anzac', parramatta: 'anzac', ballarat: 'anzac',
  toowoomba: 'anzac', perth: 'anzac', canberra: 'lhd', adelaide: 'lhd', choules: 'choules', supply: 'supply', stalwart: 'supply', arafura: 'arafura',
  eyre: 'arafura', pilbara: 'arafura', vampire: 'vampire', onslow: 'onslow', advance: 'advance',
};
const RAN_MMSI: Record<string, string> = {
  '503778000': 'lhd', '503000021': 'lhd', '503688000': 'choules', '503172000': 'supply', '503171000': 'supply', '503134000': 'arafura',
  '503115000': 'anzac', '503113000': 'anzac', '503000122': 'hobart', '503000127': 'hobart',
};
/** A warship's model: an RAN ship's own class, known by its name or MMSI; anyone else's by its size. */
export function navyModel(name: unknown, mmsi: unknown, length: unknown): string {
  const s = String(name ?? '').toLowerCase().trim(), m = String(mmsi ?? ''), n = s.replace(/^(hmas|nuship|warship|australian warship)\b\s*/, '');
  if (RAN_MMSI[m]) return RAN_MMSI[m];
  if ((/^503/.test(m) || /^(hmas|nuship) /.test(s)) && RAN[n]) return RAN[n];
  const len = Number(length) || 120;
  return len >= 190 ? 'lhd' : len >= 100 ? 'warship' : len >= 45 ? 'arafura' : 'patrol';
}
// ---- Tankers ------------------------------------------------------------------------------------------------------------------
/** A tanker operator's livery: hull, the red (or other) bottom that shows above the water in ballast, the cargo deck, the
 *  deckhouse, and the funnel's bands bottom up. */
interface TankLiv { hull: string; boot?: string; deck?: string; sup?: string; funnel: [number, string][] }
/** A tanker's build: length, beam, freeboard and draught; the deckhouse's tiers; and what it carries, which sets its deck. */
interface TankKind { L: number; W: number; H: number; d: number; tiers: number; kind: 'oil' | 'chem' | 'lpg' | 'bunker' }
/** A tanker, from the photographs of the ships that call at Kurnell, Gore Bay and Port Botany: a full hull, red below the ballast
 *  waterline; a raised forecastle with the foremast; the cargo deck's pipes the length of it under a raised catwalk, a manifold
 *  amidships with its hose crane; the deckhouse aft, its bridge wings out to the ship's sides, the funnel behind it, the
 *  lifeboat at the stern. A chemical tanker adds its cluster of vent posts forward; an LPG carrier its deck tank, domes and
 *  compressor house; a bunker tanker is low, with a tall yellow hose crane. */
function tankship(v: TankLiv, k: TankKind) {
  const { L, W, H, d, tiers, kind } = k, b = new B(), sup = v.sup ?? white, deck = v.deck ?? '#4a6b50', pipe = '#b8b5ac';
  const h = warHull(b, { L, W, H, d, bow: 0.2, rake: L * 0.035, rise: H * 0.22, riseT: 0.3, tw: 0.86, full: 0.45, hull: v.hull, boot: v.boot ?? v.hull, bootH: H * 0.28, deck }), y = h.top, at = h.z;
  // the forecastle, the hull's sides carried up round it, and the foremast
  const yf = h.house(0, 0.085, kind === 'bunker' ? 1.8 : 2.6, { hex: v.hull, roof: deck }); b.box(0, yf, at(0.045), 0.5, 7, 0.5, sup).box(0, yf + 7, at(0.045), 0.5, 0.5, 0.5, '#fff', { glow: 6 });
  // the cargo deck: pipes the length of it, crossovers, the catwalk over them on posts, the manifold and its hose crane
  const z0 = at(0.09), z1 = at(0.79), zm = (z0 + z1) / 2, yd = y(0.5);
  for (const f of [-0.18, -0.08, 0.08, 0.18]) b.box(f * W, yd, zm, 0.6, 0.6, z1 - z0, pipe);
  for (let z = z0 + 6; z < z1 - 3; z += 9) b.box(0, yd, z, W * 0.46, 0.45, 0.45, pipe);
  if (kind !== 'bunker') { b.box(0, yd + 2, zm, 1.4, 0.3, z1 - z0, '#d8d5cc'); for (let z = z0 + 3; z < z1; z += 10) b.box(0, yd, z, 0.35, 2, 0.35, pipe); }
  const zn = at(0.47); b.box(0, yd, zn, W - 4, 1.6, 2.6, pipe);
  const crane = (x: number, z: number, hgt: number, reach: number, hex: string) => { b.box(x, yd, z, 1.2, hgt, 1.2, hex); b.tube(x, [[z - reach * 0.6, 0.22, yd + hgt + reach * 0.8], [z, 0.35, yd + hgt - 0.3]], 5, hex); };
  if (kind === 'bunker') crane(W * 0.22, at(0.45), 5, 16, '#e8b417'); else crane(W * 0.3, zn + 3, 4.5, W * 0.4, white);
  if (kind === 'chem') for (let i = 0; i < 8; i++) b.box((i % 4 - 1.5) * 1.6, yd, at(0.12) + Math.floor(i / 4) * 2, 0.6, H * 2.1 + (i % 3), 0.6, pipe); // the vent posts, taller than the deckhouse
  if (kind === 'lpg') {
    const r = W * 0.2, za = at(0.2), zb = at(0.36), yc = yd + r + 0.9; b.tube(0, [[za, 0.1, yc], [za + 1, r, yc], [zb - 1, r, yc], [zb, 0.1, yc]], 12, '#e8e6e0');
    for (const z of [za + 3, zb - 3]) b.box(0, yd, z, r * 1.6, r * 0.9, 1.2, '#8b8f91');
    for (const t of [0.46, 0.6]) b.box(0, yd, at(t), 3.2, 2.4, 3.2, '#d8d5cc');
    b.box(0, yd, at(0.73), W * 0.7, 6.5, 0.1 * L, '#8b8f91'); // the compressor house
  }
  // the deckhouse aft, tier on tier, the bridge's wings out to the sides; the funnel, the mast, the lifeboat at the stern
  const th = 2.9, hh = 1.2 + tiers * th, zA = at(0.8), inset = Math.max(1.2, W * 0.07), ya = h.house(0.8, 0.95, hh, { inset, hex: sup }), yb = ya - hh;
  const hw = h.half(0.85) - inset;
  for (let i = 0; i < tiers; i++) { const yy = yb + 1.6 + i * th; b.box(0, yy, zA - 0.06, hw * 1.6, 0.9, 0.14, glass, { glow: 1 }); for (const s of [-1, 1]) b.box(s * (hw + 0.05), yy, at(0.85), 0.1, 0.9, 0.07 * L, glass, { glow: 1 }); }
  b.box(0, ya - 2.6, zA + 2.4, W + 1, 2.6, 4.8, sup).box(0, ya - 2.1, zA + 2.4, W + 1.1, 1.1, 4.9, glass, { glow: 1 }); lights(b, W / 2 + 0.6, ya - 1.6, zA + 2.4);
  // the funnel: a casing at the after end of the deckhouse, rising from its lower tiers to well above its roof, in the operator's bands
  const fk = (hh * 0.75) / v.funnel.reduce((a, [k]) => a + k, 0); stack(b, ya - hh * 0.45, at(0.935), Math.max(3, W * 0.3), Math.max(4, W * 0.26), v.funnel.map(([k, c]): [number, string] => [k * fk, c]), 0.8);
  b.box(0, ya, zA + 3, 0.5, 6, 0.5, sup).box(0, ya + 4.5, zA + 3, 4, 0.25, 0.3, sup).box(0, ya + 6, zA + 3, 0.5, 0.5, 0.5, '#fff', { glow: 6 });
  if (kind !== 'bunker') b.box(0, yb + hh * 0.35, at(0.975), 3, 2.8, 0.045 * L, '#ef7a1e', { tx: 0.5 });
  return b;
}
const TANKLINES: Record<string, TankLiv> = {
  generic: { hull: '#1d1f24', boot: '#8a2b24', funnel: [[4, white], [1.2, '#1d1d1f']] }, // black over red, the commonest
  sti: { hull: '#a3302c', deck: '#7a3b30', funnel: [[4, white], [1.2, '#2a2d33']] }, // Scorpio: red all over, no boot topping
  hafnia: { hull: '#1f2d4a', boot: '#8a2b24', funnel: [[3, white], [1.2, '#2d5aa0'], [0.8, white]] },
  torm: { hull: '#18191b', boot: '#8a2b24', deck: '#7a3b30', sup: '#e2742a', funnel: [[2, '#18191b'], [0.8, RED], [0.8, white], [0.8, RED]] }, // orange deckhouse
  ardmore: { hull: '#1c2130', boot: '#8a2b24', funnel: [[4.5, '#2c5aa8']] },
  maersk: { hull: '#1c2130', boot: '#8a2b24', funnel: [[4, white], [1.2, '#1d1d1f']] },
  golden: { hull: '#2a5aa8', boot: '#8a2b24', funnel: [[4, white], [1.2, '#1d1d1f']] },
};
/** The builds, by length: an LR2 (Aframax), an LR1 (Panamax), an MR, a small chemical tanker, an LPG carrier as at Port Botany's
 *  Elgas berth, and a bunker tanker. */
const TANKSIZES: Record<string, TankKind> = {
  lr2: { L: 250, W: 44, H: 15, d: 8, tiers: 6, kind: 'oil' }, lr1: { L: 228, W: 32.2, H: 13.5, d: 7, tiers: 5, kind: 'oil' },
  mr: { L: 183, W: 32.2, H: 12, d: 6, tiers: 5, kind: 'oil' }, chem: { L: 127, W: 21, H: 9.5, d: 4.5, tiers: 5, kind: 'chem' },
  lpg: { L: 100, W: 18, H: 8.5, d: 4, tiers: 4, kind: 'lpg' }, bunker: { L: 92, W: 18, H: 6.5, d: 3, tiers: 3, kind: 'bunker' },
};
/** A tanker's model, from its name as AIS gives it (any case) and its length: its operator by name, its build by length, and an
 *  LPG carrier by its name (GasChem, Gas …, Clipper …). */
export function tankerModel(name: unknown, length: unknown): string {
  const s = String(name ?? '').toLowerCase().trim(), len = Number(length) || 183;
  const line = /^sti /.test(s) ? 'sti' : /^hafnia /.test(s) ? 'hafnia' : /^torm /.test(s) ? 'torm' : /^ardmore /.test(s) ? 'ardmore' : /^maersk /.test(s) ? 'maersk' : /^golden /.test(s) ? 'golden' : 'generic';
  const size = /^(gaschem|gas |clipper |lpg )/.test(s) || /\blpg\b/.test(s) ? 'lpg' : len >= 235 ? 'lr2' : len >= 205 ? 'lr1' : len >= 140 ? 'mr' : len >= 105 ? 'chem' : 'bunker';
  return `tank_${line}_${size}`;
}
function tug() { const b = new B(); hull(b, 28, 10, 3.2, '#23262b', 0.2); b.box(0, 3.2, 0, 7, 3, 12, '#a33f2c', { tint: 0.5 }).box(0, 6.2, -2, 5, 2.8, 5.5, '#efe9dc').box(0, 7, -2, 5.1, 1.1, 5.2, glass, { glow: 1 }).box(0, 6, 4, 2, 4, 2, '#23262b'); b.box(0, 9, -1, 0.3, 4, 0.3, '#ddd').box(0, 13, -1, 0.6, 0.6, 0.6, '#fff', { glow: 6 }); return b; }
function sail() { const b = new B(); hull(b, 14, 4, 1.3, '#f2efe6'); b.box(0, 1.3, 1, 2.4, 0.8, 5, '#d8c9a8'); b.box(0, 1.3, -0.6, 0.25, 17, 0.25, '#ddd'); b.fin([[0.05, 2.6, 0], [0.05, 17.5, -0.4], [0.5, 2.6, 6.2]], '#f7f4ea', 0); b.fin([[-0.05, 16, -0.8], [-0.4, 1.8, -6.4], [-0.1, 2.2, -0.8]], '#f1ede0', 0.25); return b; }
function boat() { const b = new B(); hull(b, 20, 6, 2, '#f0ede4', 0.35); b.box(0, 2, 1, 4.2, 2.2, 8, '#f4f1e9').box(0, 2.7, 0.8, 4.3, 0.9, 7.6, glass, { glow: 1 }).box(0, 4.2, 1.6, 3, 1.2, 4, '#e6e2d6'); b.box(0, 5.4, 1, 0.2, 2.2, 0.2, '#ddd').box(0, 7.5, 1, 0.5, 0.5, 0.5, '#fff', { glow: 6 }); return b; }
function fishing() { const b = new B(); hull(b, 24, 7, 2.6, '#2d5f6e', 0.3); b.box(0, 2.6, -4, 4.6, 3.4, 6, '#efe9dc').box(0, 4.2, -4.2, 4.7, 1.1, 5.7, glass, { glow: 1 }); for (const s of [-2.4, 2.4]) b.box(s, 2.6, 6, 0.3, 8, 0.3, '#c9b27a'); b.box(0, 10.2, 6, 5.2, 0.3, 0.3, '#c9b27a'); b.box(0, 6, -4, 0.25, 6, 0.25, '#ddd').box(0, 12, -4, 0.6, 0.6, 0.6, '#fff', { glow: 6 }); return b; }
/** Guard rails down both sides, x out from the centreline, from z0 to z1: a top bar on posts. */
function rail(b: B, x: number, y: number, z0: number, z1: number, h: number, hex = steel) { const n = Math.max(2, Math.round((z1 - z0) / 1.2)); for (const s of [-1, 1]) { b.box(s * x, y + h - 0.05, (z0 + z1) / 2, 0.05, 0.05, z1 - z0, hex); for (let i = 0; i <= n; i++) b.box(s * x, y, z0 + ((z1 - z0) * i) / n, 0.05, h, 0.05, hex); } }
/** NSW Water Police. The Class 2 patrol boat (Birdon, 2018-19): white hull, a blue sheer band over a black rubbing strake, a
 *  blue-and-white check band aft and on the deckhouse, dark wheelhouse glazing and roof, a white mast aft of the roof. */
function police() {
  const b = new B(), L = 19, W = 5.4, H = 2, blue = '#1e3c9c', bk = '#15171a', bow = 0.32, z0 = -L / 2 + L * bow, zm = (z0 + L / 2) / 2, ln = L / 2 - z0;
  const side = (y: number) => 0.4 * W + 0.1 * W * (y + 1.5) / (H + 1.5) + 0.03; // the hull's flank, as hull() draws it
  hull(b, L, W, H, white, 0, bow);
  for (const s of [-1, 1]) {
    b.box(s * side(H - 0.45), H - 0.75, zm, 0.06, 0.6, ln, blue).box(s * (W / 2 + 0.05), H - 0.18, zm, 0.14, 0.22, ln + 0.2, bk).box(s * side(-0.45), -0.6, zm, 0.06, 0.3, ln, blue);
    for (let i = 0; i < 14; i++) for (let r = 0; r < 2; r++) if ((i + r) % 2 === 0) { const y = H - 1.15 - r * 0.38; b.box(s * side(y + 0.19), y, L / 2 - 0.4 - i * 0.38, 0.06, 0.38, 0.38, blue); }
  }
  const wz = 0.5, wl = 6.6, ww = W * 0.78;
  b.box(0, H, wz, ww, 1.25, wl, white); for (const s of [-1, 1]) for (let i = 0; i < 10; i++) for (let r = 0; r < 2; r++) if ((i + r) % 2 === 0) b.box(s * (ww / 2 + 0.02), H + 0.5 + r * 0.34, wz - wl / 2 + 0.6 + i * 0.34, 0.05, 0.34, 0.34, blue);
  b.box(0, H + 1.25, wz, ww, 1.2, wl, glass, { glow: 1, tx: 0.12, tz: 0.35, dz: 0.2 }).box(0, H + 2.3, wz + 0.15, ww + 0.1, 0.16, wl, blue).box(0, H + 2.45, wz + 0.15, ww + 0.1, 0.2, wl + 0.2, bk);
  rail(b, W / 2 - 0.25, H, wz + wl / 2 + 0.2, L / 2 - 0.2, 0.95);
  const mz = wz + 2; b.box(0, H + 2.65, mz, 0.9, 2.3, 1.2, white, { tx: 0.25, tz: 0.35, dz: -0.3 }).box(0, H + 4.7, mz - 0.3, 2.6, 0.15, 0.4, white).box(0, H + 2.65, wz - 1.6, 0.9, 0.5, 0.9, white).box(-0.9, H + 2.65, wz - 2.6, 0.5, 0.3, 0.4, '#2c5bd6').box(0.9, H + 2.65, wz - 2.6, 0.5, 0.3, 0.4, '#2c5bd6');
  b.box(0, H + 5.1, mz - 0.3, 0.3, 0.3, 0.3, '#fff', { glow: 6 }); b.box(-ww / 2 - 0.08, H + 1.9, wz - wl / 2 + 0.6, 0.2, 0.25, 0.3, '#f00', { glow: 4 }).box(ww / 2 + 0.08, H + 1.9, wz - wl / 2 + 0.6, 0.2, 0.25, 0.3, '#0f0', { glow: 5 });
  return b;
}
/** The smaller Water Police boat (WP41 on Sydney Harbour in 2008): a white twin-outboard cabin boat, a blue POLICE band along its side, a hardtop. */
function policeboat() {
  const b = new B(), L = 9, W = 2.9, H = 1.1, blue = '#1e3c9c', bow = 0.38, side = (y: number) => 0.4 * W + 0.1 * W * (y + 1.5) / (H + 1.5) + 0.02;
  hull(b, L, W, H, white, 0, bow);
  for (const s of [-1, 1]) { for (const y of [0.35, 0.8]) b.box(s * side(y), y, 1.4, 0.04, 0.07, 5, blue); for (let i = 0; i < 6; i++) b.box(s * side(0.57), 0.45, 3.4 - i * 0.8, 0.04, 0.28, 0.32, blue); }
  rail(b, W / 2 - 0.12, H, -L / 2 + 1.3, -0.9, 0.5);
  b.box(0, H, 0, W * 0.7, 1, 2.6, white).box(0, H + 1, -0.75, W * 0.68, 0.55, 1, glass, { tz: 0.25, dz: 0.2 }); for (const x of [-1, 1]) for (const z of [-0.4, 1.6]) b.box(x * 1.05, H + 1, z, 0.06, 1.15, 0.06, steel);
  b.box(0, H + 2.1, 0.6, W * 0.8, 0.12, 2.6, white).box(0, H + 2.22, 0.5, 0.6, 0.25, 0.6, white).box(0.4, H + 2.22, 1.2, 0.05, 2, 0.05, '#ddd').box(0.4, H + 4.2, 1.2, 0.2, 0.2, 0.2, '#fff', { glow: 6 });
  for (const x of [-0.55, 0.55]) b.box(x, -0.7, L / 2 + 0.3, 0.42, 1.7, 0.55, '#2a2d31'); b.box(-1.05, H + 1.95, -0.4, 0.15, 0.15, 0.2, '#f00', { glow: 4 }).box(1.05, H + 1.95, -0.4, 0.15, 0.15, 0.2, '#0f0', { glow: 5 });
  return b;
}
function heli() { const b = new B(); b.tube(0, [[-5, 0.2, 2], [-4, 1.1, 2.1], [-1.5, 1.5, 2.4], [1.5, 1.3, 2.5], [3, 0.5, 2.9], [8, 0.18, 3.2]], 8, (i) => (i === 1 ? glass : '#e7e4dc'), { tint: (i) => (i > 2 ? 0.8 : 0.2) }); b.fin([[0, 3.1, 6.8], [0, 4.8, 8], [0, 4.8, 8.6], [0, 2.8, 8.2]], '#ddd', 1); b.box(0, 3.8, 0, 0.4, 0.8, 0.4, dark); b.box(0, 4.5, 0, 0.35, 0.1, 13.5, '#50555a').box(0, 4.5, 0, 13.5, 0.1, 0.35, '#50555a'); for (const s of [-1.1, 1.1]) b.box(s, 0.2, -0.5, 0.2, 0.2, 5.5, dark).box(s, 0.3, -1.5, 0.15, 0.9, 0.15, dark).box(s, 0.3, 1, 0.15, 0.9, 0.15, dark); b.box(0, 1.1, 0, 0.5, 0.3, 0.5, '#f33', { glow: 6 }); return b; }
function ga() { const b = new B(); b.tube(0, [[-4, 0.25, 1.4], [-3.6, 0.6, 1.5], [-1, 0.75, 1.8], [1, 0.55, 1.8], [4.2, 0.14, 1.9]], 7, white, { tint: (i) => (i > 1 ? 0.5 : 0) }); for (const s of [-1, 1]) b.flat(s > 0 ? [[0, 2.5, -1.3], [0, 2.5, 0.3], [5.4, 2.7, 0.2], [5.4, 2.7, -1]] : [[0, 2.5, -1.3], [-5.4, 2.7, -1], [-5.4, 2.7, 0.2], [0, 2.5, 0.3]], 0.15, '#e8e6df'); b.flat([[-1.7, 2, 3.4], [-1.7, 2, 4.2], [1.7, 2, 4.2], [1.7, 2, 3.4]], 0.1, '#e8e6df'); b.fin([[0, 1.9, 3], [0, 3.4, 4], [0, 3.4, 4.4], [0, 1.9, 4.3]], white, 1); b.box(0, 1.35, -4.1, 1.9, 0.1, 0.1, dark); b.box(0, 2.8, 0, 0.3, 0.2, 0.3, '#f33', { glow: 6 }); return b; }
const LATE = flag('modelsLate', true, 'a vehicle\'s model built when the first of its kind is drawn, not all of them while the page loads');
/** Every model by name, its shape made when first asked for. */
export const MODELS: Record<string, { geo: THREE.BufferGeometry; len: number }> = Object.fromEntries(Object.entries({
  subway: [() => railcar(20, 3, 3.7, '#c9cccd', 'stripe'), 20], trolley: [() => railcar(21, 2.65, 3.6, '#ffffff', 'full', '#dfe0dc'), 21], coach: [() => railcar(25.5, 3.1, 4.7, '#b4b8ba', 'stripe'), 25.5],
  // Sydney: a 20 m double-deck car, a 22 m Metropolis car, one 33 m half of a light rail vehicle
  doubledeck: [() => doubledeck(20), 20], metro: [() => railcar(22, 3.0, 3.8, '#d6d9db', 'stripe', '#a3a7aa'), 22], tram: [() => railcar(33, 2.65, 3.4, '#f4f4f2', 'stripe', '#dfe0dc'), 33],
  loco: [() => (() => { const b = new B(); b.box(0, 0.4, 0, 2.7, 1, 17.5, dark); b.box(0, 1.3, 0.8, 3.05, 3.1, 16, '#b9b6c2', { tint: 0.55 }); b.box(0, 1.3, -8.2, 3.05, 2.4, 2.4, '#80276C', { tint: 0.6, tz: 0.5, dz: 0.5 }); b.box(0, 3, -7.2, 2.8, 0.9, 1.2, glass); b.box(0, 4.4, 2, 1.8, 0.4, 8, '#6f6f73'); for (const s of [-0.9, 0.9]) b.box(s, 1.6, -9.4, 0.4, 0.3, 0.2, '#fff', { glow: 2 }); return b; })(), 18.5],
  bus: [() => bus(12.2, false, 1), 12.2], artic: [() => bus(18.3, true, 1), 18.3], shuttle: [() => bus(8, false, 0.9), 8], ferry: [() => ferry(), 30], decker: [() => decker(), 12.5], sferry: [() => ferry(SF.green, SF.cream), 30], manly: [() => manly(), 70],
  firstfleet: [() => firstFleet(), 25.4], emerald: [() => emerald(), 35], emerald2: [() => emerald(true), 35], river: [() => river(), 25], parramatta: [() => parramatta(), 24.95],
  narrow: [() => airliner(39, 35, 1.95, 2), 39], wide: [() => airliner(64, 60, 3, 2), 64], quad: [() => airliner(71, 66, 3.1, 4, { hump: true }), 71], regional: [() => airliner(32, 27, 1.4, 2, { tTail: true }), 32], prop: [() => airliner(22, 27, 1.2, 2, { tProp: true }), 22], bizjet: [() => airliner(20, 19, 1.05, 2, { tTail: true }), 20], ga: [() => ga(), 9], heli: [() => heli(), 13],
  container: [() => boxship(BOXLINES.generic, ...BOXSIZES.mid), 270], ...Object.fromEntries(Object.entries(BOXLINES).flatMap(([k, v]) => Object.entries(BOXSIZES).map(([z, a]) => [`box_${k}_${z}`, [() => boxship(v, ...a), a[0]]]))), tanker: [() => tankship(TANKLINES.generic, TANKSIZES.mr), 183], ...Object.fromEntries(Object.entries(TANKLINES).flatMap(([k, v]) => Object.entries(TANKSIZES).map(([z, a]) => [`tank_${k}_${z}`, [() => tankship(v, a), a.L]]))), ...Object.fromEntries(Object.entries(LINES).map(([k, v]) => [k === 'cruise' ? k : 'cruise_' + k, [() => liner(v), 300]])), tug: [() => tug(), 28], sail: [() => sail(), 14], boat: [() => boat(), 20], fishing: [() => fishing(), 24], police: [() => police(), 19], policeboat: [() => policeboat(), 9],
  // navies: the museum's ships, the RAN's classes, and anyone's frigate or patrol boat; Endeavour and James Craig
  vampire: [() => vampire(), 118.6], onslow: [() => onslow(), 89.9], advance: [() => advance(), 32.8], patrol: [() => advance(HAZE), 32.8], hobart: [() => hobart(), 147.2], anzac: [() => anzac(), 118], warship: [() => anzac(false), 118],
  lhd: [() => lhd(), 230.8], choules: [() => choules(), 176.6], supply: [() => supply(), 173.9], arafura: [() => arafura(), 80], barque: [() => barque(), 50],
} as Record<string, [() => B, number]>).map(([k, [b, l]]) => { let geo = LATE ? null : b().build(); return [k, { get geo() { return (geo ??= b().build()); }, len: l }]; }));

const VS = COMMON_VERT + /* glsl */ `attribute vec4 col; attribute float glow; attribute vec3 iTint; attribute vec3 iState; varying vec3 vW; varying vec3 vN; varying vec4 vC; varying float vG; varying vec3 vT; varying vec3 vS;
void main(){ vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(instanceMatrix)*normal); vC=col; vG=glow; vT=iTint; vS=iState; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FS = COMMON_FRAG + /* glsl */ `varying vec3 vW; varying vec3 vN; varying vec4 vC; varying float vG; varying vec3 vT; varying vec3 vS; uniform float uGhost; uniform float uFaint;
void main(){ vec3 N=normalize(vN); vec3 alb=mix(vC.rgb,vC.rgb*vT,vC.a); float g=floor(vG+.5);
  ${'' /* selected or hovered: its paint is stronger in colour and no lighter, so white and grey stay as they are */}
  alb=max(mix(vec3(dot(alb,vec3(.2126,.7152,.0722))),alb,1.+.7*vS.y),0.); vec3 c=lit(alb,N,vW,mix(.7,1.,N.y*.5+.5)); vec3 V=normalize(cameraPosition-vW); vec3 R=reflect(-V,N); c+=sky(vec3(R.x,abs(R.y),R.z))*(g==1.?.28:.05)*pow(1.-max(dot(N,V),0.),2.)+uSunCol*pow(max(dot(R,uSunDir),0.),40.)*.12;
  c+=vT*vC.a*.10*(uSkyCol+.05); float L=uLamps; if(g==1.) c+=vec3(1.,.80,.50)*L*1.35; else if(g==7.) c+=vec3(1.,.78,.48)*L*1.5; else if(g==2.) c+=vec3(1.,.95,.82)*(L*7.+.25); else if(g==3.) c+=vec3(1.,.05,.02)*(L*3.+.1); else if(g==4.) c+=vec3(1.,.05,.04)*(L*6.+.3); else if(g==5.) c+=vec3(.1,1.,.3)*(L*5.+.3); else if(g==6.){ float s=smoothstep(.9,1.,sin(uTime*5.+vS.x*40.)); c+=vec3(1.,.9,.85)*s*(L*14.+2.); }
  c+=alb*L*.10*vC.a*vT;
  if(uGhost>.5){ float f=pow(1.-max(dot(N,V),0.),1.4); gl_FragColor=vec4(vT*(.40+.7*f)*(1.+uLamps*.35+uXray*1.4),(.2+.32*f)*(1.+uXray*1.6)); return; }
  gl_FragColor=vec4(fog(c,vW,cameraPosition),uFaint>.5?vS.z:1.); }`;
export const vehicleMat = new THREE.ShaderMaterial({ uniforms: { ...U, uGhost: { value: 0 }, uFaint: { value: 0 } }, vertexShader: VS, fragmentShader: FS });
export const ghostMat = new THREE.ShaderMaterial({ uniforms: { ...U, uGhost: { value: 1 }, uFaint: { value: 0 } }, vertexShader: VS, fragmentShader: FS, ...GLASS });
/** A vehicle drawn see-through, as solid as its instance's state says (its third part): behind what stands in front of it, unlike
 *  a ghost, and casting no shadow. A bus racing to catch up with where it really is (fleet.ts drive()) is drawn so. */
export const faintMat = new THREE.ShaderMaterial({ uniforms: { ...U, uGhost: { value: 0 }, uFaint: { value: 1 } }, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, blending: THREE.NormalBlending });
/** How a batch draws its vehicles: solid; a ghost, underground and seen through the ground but not through what stands on it (depth.ts); or faint, see-through in place. */
export type Look = 'solid' | 'ghost' | 'faint';
/* the selected vehicle alone, for the selection mask (select.ts): the fleet marks it in its instance's state (sel 1; 0.6 is a hover) */
const SEL_VS = `attribute vec2 iState; void main(){ vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); gl_Position=projectionMatrix*viewMatrix*w; if(iState.y<.95) ${SEL_DROP} }`;
export const vehicleSel = maskMaterial({ vertexShader: SEL_VS, fragmentShader: SEL_FRAG + 'void main(){ selOut(false); }' });
/** one underground: as near as the ground it is seen through, where the line from the eye to it goes in, so that what hides that
 *  hides its outline; in the underground view, drawn over everything */
export const ghostSel = maskMaterial({ uniforms: { uHeight: U.uHeight, uHeightBox: U.uHeightBox, uXray: U.uXray }, vertexShader: SEL_VS.replace('void main(){', 'varying vec3 vW; void main(){').replace('gl_Position=', 'vW=w.xyz; gl_Position='), fragmentShader: SEL_FRAG + `varying vec3 vW; uniform sampler2D uHeight; uniform vec4 uHeightBox; uniform float uXray;
void main(){ if(uXray>.5){ selOut(true); return; } vec3 d=cameraPosition-vW; float t=0.; if(d.y>1.) for(int i=0;i<4;i++) t=clamp((texture2D(uHeight,(vW.xz+d.xz*t-uHeightBox.xy)/uHeightBox.zw).r-vW.y)/d.y,0.,.98); gl_FragColor=vec4(1.,64./(selLz(gl_FragCoord.z)*(1.-t)),0.,1.); }` });
export const vehicleDepth = new THREE.ShaderMaterial({ vertexShader: 'void main(){ gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: 'void main(){}', colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 });

/** One GPU-instanced batch per miniature. */
export class Batch {
  mesh: THREE.InstancedMesh; n = 0; private tint: THREE.InstancedBufferAttribute; private state: THREE.InstancedBufferAttribute; cap: number;
  constructor(private geo: THREE.BufferGeometry, private look: Look, private parent: THREE.Group, private reg: (o: THREE.Object3D, old: THREE.Object3D | null) => void, cap = 32) { this.cap = cap; this.mesh = null!; this.tint = null!; this.state = null!; this.make(); }
  private make() {
    const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'col', 'glow']) g.setAttribute(k, this.geo.getAttribute(k)); this.tint = new THREE.InstancedBufferAttribute(new Float32Array(this.cap * 3), 3); this.state = new THREE.InstancedBufferAttribute(new Float32Array(this.cap * 3), 3); g.setAttribute('iTint', this.tint); g.setAttribute('iState', this.state);
    const m = new THREE.InstancedMesh(g, this.look === 'ghost' ? ghostMat : this.look === 'faint' ? faintMat : vehicleMat, this.cap); m.frustumCulled = false; m.renderOrder = this.look === 'ghost' ? UNDER.train[0] : this.look === 'faint' ? 30 : 10; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.userData.depth = vehicleDepth; m.matrixAutoUpdate = false; const old = this.mesh; if (this.mesh) { (m.instanceMatrix.array as Float32Array).set(this.mesh.instanceMatrix.array as Float32Array); this.parent.remove(this.mesh); this.mesh.dispose(); this.mesh.visible = false; } this.mesh = m; this.parent.add(m); /* the outgrown mesh leaves the shadow pass too, or it casts its last frame's vehicles there for good */ if (this.look === 'solid') this.reg(m, old);
  }
  /** whether the selected vehicle was among those drawn last */
  held = false; private selN = 0;
  /** one vehicle: where, its tint, its seed, whether selected (1) or hovered (0.6), and how solid it is drawn (a faint batch's) */
  add(m: THREE.Matrix4, c: THREE.Color, seed: number, sel: number, a = 1) {
    if (this.n >= this.cap) { const t = this.tint.array.slice(0), s = this.state.array.slice(0); this.cap *= 2; this.make(); (this.tint.array as Float32Array).set(t); (this.state.array as Float32Array).set(s); }
    m.toArray(this.mesh.instanceMatrix.array as Float32Array, this.n * 16); const i = this.n++; if (sel === 1) this.selN++; this.tint.setXYZ(i, c.r, c.g, c.b); this.state.setXYZ(i, seed, sel, a);
  }
  flush() { this.held = this.selN > 0; this.selN = 0; const m = this.mesh; m.count = this.n; m.visible = this.n > 0; if (this.n) { for (const a of [m.instanceMatrix, this.tint, this.state]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } } this.n = 0; }
}
