import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from '../engine/env.ts';
import { SEL_DROP, SEL_FRAG, maskMaterial } from '../engine/select.ts';

/** Procedural miniatures. Forward is -Z, origin on the ground at the centre, metres.
 *  Vertex colour alpha = how much the instance livery tints that part; `glow`: 0 none, 1 cabin windows, 2 headlamp, 3 tail, 4/5 red/green nav, 6 strobe, 7 deck lights */
class B {
  p: number[] = []; n: number[] = []; c: number[] = []; g: number[] = [];
  private tri(a: number[], b: number[], c: number[], col: number[], tint: number, glow: number) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(n[0], n[1], n[2]) || 1;
    for (const q of [a, b, c]) { this.p.push(...q); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.c.push(...col, tint); this.g.push(glow); }
  }
  quad(a: number[], b: number[], c: number[], d: number[], col: number[], tint = 0, glow = 0) { this.tri(a, b, c, col, tint, glow); this.tri(a, c, d, col, tint, glow); return this; }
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
/** A Freshwater-class Manly ferry: 70 m, double-ended, green hull and cream decks, a wheelhouse at each end. */
function manly() {
  const b = new B(), hullHex = '#1f4a33', cream = '#efe5c4'; b.box(0, -1.6, 0, 12.4, 3, 70, hullHex, { tz: -2 }); b.box(0, 1.4, 0, 12.6, 0.5, 69, '#1f4a33');
  b.box(0, 1.9, 0, 12, 2.6, 62, cream); b.box(0, 2.5, 0, 12.1, 1.2, 58, glass, { glow: 1 }); b.box(0, 4.5, 0, 10.6, 2.4, 44, cream); b.box(0, 5.0, 0, 10.7, 1.1, 42, glass, { glow: 1 }); b.box(0, 6.9, 0, 9.6, 0.3, 40, '#ffffff', { tint: 1 });
  for (const z of [-19, 19]) b.box(0, 6.9, z, 6, 2.1, 4.5, cream).box(0, 7.5, z, 6.1, 0.9, 4.3, glass, { glow: 1 }); b.box(0, 6.9, 0, 2.4, 3.6, 3.4, cream, { tx: 0.2, tz: 0.2 }).box(0, 10.5, 0, 2.1, 0.8, 3, '#1f4a33');
  b.box(-6.4, 2.2, -33, 0.4, 0.4, 0.6, '#f00', { glow: 4 }).box(6.4, 2.2, -33, 0.4, 0.4, 0.6, '#0f0', { glow: 5 }); b.box(0, 9.4, -19, 0.25, 2.5, 0.25, '#ddd').box(0, 11.9, -19, 0.5, 0.4, 0.5, '#fff', { glow: 6 }); return b;
}
function container() { const b = new B(), L = 100; hull(b, L, 15, 5, '#27374a', 0.5); const pal = ['#9a4434', '#35627f', '#c08a3a', '#4b7256', '#7d8387', '#a8a294', '#5d3f55']; let k = 0; for (let z = -34; z < 34; z += 6.2) for (let x = -5.2; x <= 5.3; x += 2.6) { const h = 2 + ((k * 7) % 4); for (let y = 0; y < h; y++) b.box(x, 5 + y * 1.35, z, 2.4, 1.25, 5.6, pal[(k * 5 + y * 3) % pal.length]); k++; } b.box(0, 5, 40, 13, 12, 5, '#efeadf').box(0, 14, 39.6, 14.5, 1.6, 5, glass, { glow: 7 }); b.box(0, 17, 41, 2.6, 4, 2.6, '#27374a', { tint: 1 }); b.box(0, 8, -46, 0.4, 4, 0.4, '#ddd').box(0, 12, -46, 0.8, 0.8, 0.8, '#fff', { glow: 6 }); return b; }
function tanker() { const b = new B(); hull(b, 100, 16, 5, '#5c2b26', 0.4); b.box(0, 5.3, -6, 13, 0.6, 72, '#7c4a3d'); b.box(0, 5.9, -6, 1.2, 1, 70, '#8d8d86'); for (let z = -38; z < 28; z += 11) b.box(0, 5.8, z, 11, 0.5, 0.7, '#8d8d86'); b.box(0, 5, 38, 13.5, 10, 8, '#efeadf').box(0, 12.6, 37.4, 15, 1.6, 8, glass, { glow: 7 }); b.box(0, 15, 41, 2.6, 3.4, 2.6, '#333', { tint: 0.7 }); b.box(0, 6, -44, 0.4, 5, 0.4, '#ddd').box(0, 11, -44, 0.8, 0.8, 0.8, '#fff', { glow: 6 }); return b; }
function cruise() { const b = new B(); hull(b, 100, 13, 5, '#f4f3ee'); for (let i = 0; i < 6; i++) { b.box(0, 5 + i * 1.9, 2 + i * 0.6, 12.2 - i * 0.25, 1.9, 80 - i * 3.5, '#f7f5ef'); b.box(0, 5.6 + i * 1.9, 2 + i * 0.6, 12.4 - i * 0.25, 0.75, 78 - i * 3.5, glass, { glow: 7 }); } b.box(0, 16.4, 18, 4, 4.6, 7, '#2f5d8c', { tint: 1, tz: 1 }); b.box(0, 16.4, -20, 8, 0.4, 26, '#5fb2c2'); return b; }
function tug() { const b = new B(); hull(b, 28, 10, 3.2, '#23262b', 0.2); b.box(0, 3.2, 0, 7, 3, 12, '#a33f2c', { tint: 0.5 }).box(0, 6.2, -2, 5, 2.8, 5.5, '#efe9dc').box(0, 7, -2, 5.1, 1.1, 5.2, glass, { glow: 1 }).box(0, 6, 4, 2, 4, 2, '#23262b'); b.box(0, 9, -1, 0.3, 4, 0.3, '#ddd').box(0, 13, -1, 0.6, 0.6, 0.6, '#fff', { glow: 6 }); return b; }
function sail() { const b = new B(); hull(b, 14, 4, 1.3, '#f2efe6'); b.box(0, 1.3, 1, 2.4, 0.8, 5, '#d8c9a8'); b.box(0, 1.3, -0.6, 0.25, 17, 0.25, '#ddd'); b.fin([[0.05, 2.6, 0], [0.05, 17.5, -0.4], [0.5, 2.6, 6.2]], '#f7f4ea', 0); b.fin([[-0.05, 16, -0.8], [-0.4, 1.8, -6.4], [-0.1, 2.2, -0.8]], '#f1ede0', 0.25); return b; }
function boat() { const b = new B(); hull(b, 20, 6, 2, '#f0ede4', 0.35); b.box(0, 2, 1, 4.2, 2.2, 8, '#f4f1e9').box(0, 2.7, 0.8, 4.3, 0.9, 7.6, glass, { glow: 1 }).box(0, 4.2, 1.6, 3, 1.2, 4, '#e6e2d6'); b.box(0, 5.4, 1, 0.2, 2.2, 0.2, '#ddd').box(0, 7.5, 1, 0.5, 0.5, 0.5, '#fff', { glow: 6 }); return b; }
function fishing() { const b = new B(); hull(b, 24, 7, 2.6, '#2d5f6e', 0.3); b.box(0, 2.6, -4, 4.6, 3.4, 6, '#efe9dc').box(0, 4.2, -4.2, 4.7, 1.1, 5.7, glass, { glow: 1 }); for (const s of [-2.4, 2.4]) b.box(s, 2.6, 6, 0.3, 8, 0.3, '#c9b27a'); b.box(0, 10.2, 6, 5.2, 0.3, 0.3, '#c9b27a'); b.box(0, 6, -4, 0.25, 6, 0.25, '#ddd').box(0, 12, -4, 0.6, 0.6, 0.6, '#fff', { glow: 6 }); return b; }
/** Guard rails down both sides, x out from the centreline, from z0 to z1: a top bar on posts. */
function rail(b: B, x: number, y: number, z0: number, z1: number, h: number) { const n = Math.max(2, Math.round((z1 - z0) / 1.2)); for (const s of [-1, 1]) { b.box(s * x, y + h - 0.05, (z0 + z1) / 2, 0.05, 0.05, z1 - z0, steel); for (let i = 0; i <= n; i++) b.box(s * x, y, z0 + ((z1 - z0) * i) / n, 0.05, h, 0.05, steel); } }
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
export const MODELS: Record<string, { geo: THREE.BufferGeometry; len: number }> = Object.fromEntries(Object.entries({
  subway: [railcar(20, 3, 3.7, '#c9cccd', 'stripe'), 20], trolley: [railcar(21, 2.65, 3.6, '#ffffff', 'full', '#dfe0dc'), 21], coach: [railcar(25.5, 3.1, 4.7, '#b4b8ba', 'stripe'), 25.5],
  // Sydney: a 20 m double-deck car, a 22 m Metropolis car, one 33 m half of a light rail vehicle
  doubledeck: [doubledeck(20), 20], metro: [railcar(22, 3.0, 3.8, '#d6d9db', 'stripe', '#a3a7aa'), 22], tram: [railcar(33, 2.65, 3.4, '#f4f4f2', 'stripe', '#dfe0dc'), 33],
  loco: [(() => { const b = new B(); b.box(0, 0.4, 0, 2.7, 1, 17.5, dark); b.box(0, 1.3, 0.8, 3.05, 3.1, 16, '#b9b6c2', { tint: 0.55 }); b.box(0, 1.3, -8.2, 3.05, 2.4, 2.4, '#80276C', { tint: 0.6, tz: 0.5, dz: 0.5 }); b.box(0, 3, -7.2, 2.8, 0.9, 1.2, glass); b.box(0, 4.4, 2, 1.8, 0.4, 8, '#6f6f73'); for (const s of [-0.9, 0.9]) b.box(s, 1.6, -9.4, 0.4, 0.3, 0.2, '#fff', { glow: 2 }); return b; })(), 18.5],
  bus: [bus(12.2, false, 1), 12.2], artic: [bus(18.3, true, 1), 18.3], shuttle: [bus(8, false, 0.9), 8], ferry: [ferry(), 30], decker: [decker(), 12.5], sferry: [ferry('#1f4a33', '#efe5c4'), 30], manly: [manly(), 70],
  narrow: [airliner(39, 35, 1.95, 2), 39], wide: [airliner(64, 60, 3, 2), 64], quad: [airliner(71, 66, 3.1, 4, { hump: true }), 71], regional: [airliner(32, 27, 1.4, 2, { tTail: true }), 32], prop: [airliner(22, 27, 1.2, 2, { tProp: true }), 22], bizjet: [airliner(20, 19, 1.05, 2, { tTail: true }), 20], ga: [ga(), 9], heli: [heli(), 13],
  container: [container(), 100], tanker: [tanker(), 100], cruise: [cruise(), 100], tug: [tug(), 28], sail: [sail(), 14], boat: [boat(), 20], fishing: [fishing(), 24], police: [police(), 19], policeboat: [policeboat(), 9],
} as Record<string, [B, number]>).map(([k, [b, l]]) => [k, { geo: b.build(), len: l }]));

const VS = COMMON_VERT + /* glsl */ `attribute vec4 col; attribute float glow; attribute vec3 iTint; attribute vec2 iState; varying vec3 vW; varying vec3 vN; varying vec4 vC; varying float vG; varying vec3 vT; varying vec2 vS;
void main(){ vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(instanceMatrix)*normal); vC=col; vG=glow; vT=iTint; vS=iState; gl_Position=projectionMatrix*viewMatrix*w; }`;
const FS = COMMON_FRAG + /* glsl */ `varying vec3 vW; varying vec3 vN; varying vec4 vC; varying float vG; varying vec3 vT; varying vec2 vS; uniform float uGhost;
void main(){ vec3 N=normalize(vN); vec3 alb=mix(vC.rgb,vC.rgb*vT,vC.a); float g=floor(vG+.5); vec3 c=lit(alb,N,vW,mix(.7,1.,N.y*.5+.5)); vec3 V=normalize(cameraPosition-vW); vec3 R=reflect(-V,N); c+=sky(vec3(R.x,abs(R.y),R.z))*(g==1.?.28:.05)*pow(1.-max(dot(N,V),0.),2.)+uSunCol*pow(max(dot(R,uSunDir),0.),40.)*.12;
  c+=vT*vC.a*.10*(uSkyCol+.05); float L=uLamps; if(g==1.) c+=vec3(1.,.80,.50)*L*1.35; else if(g==7.) c+=vec3(1.,.78,.48)*L*1.5; else if(g==2.) c+=vec3(1.,.95,.82)*(L*7.+.25); else if(g==3.) c+=vec3(1.,.05,.02)*(L*3.+.1); else if(g==4.) c+=vec3(1.,.05,.04)*(L*6.+.3); else if(g==5.) c+=vec3(.1,1.,.3)*(L*5.+.3); else if(g==6.){ float s=smoothstep(.9,1.,sin(uTime*5.+vS.x*40.)); c+=vec3(1.,.9,.85)*s*(L*14.+2.); }
  c+=alb*L*.10*vC.a*vT; c+=(vec3(1.,.90,.62)*.9+c*.25)*vS.y*pow(1.-max(dot(N,V),0.),2.2);
  if(uGhost>.5){ float f=pow(1.-max(dot(N,V),0.),1.4); gl_FragColor=vec4(vT*(.40+.7*f)*(1.+uLamps*.35+uXray*1.4),(.26+.4*f)*(1.+uXray)); return; }
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.); }`;
export const vehicleMat = new THREE.ShaderMaterial({ uniforms: { ...U, uGhost: { value: 0 } }, vertexShader: VS, fragmentShader: FS });
export const ghostMat = new THREE.ShaderMaterial({ uniforms: { ...U, uGhost: { value: 1 } }, vertexShader: VS, fragmentShader: FS, transparent: true, depthTest: false, depthWrite: false, blending: THREE.NormalBlending });
/* the selected vehicle alone, for the selection mask (select.ts): the fleet marks it in its instance's state (sel 1; 0.6 is a hover) */
const SEL_VS = `attribute vec2 iState; void main(){ vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); gl_Position=projectionMatrix*viewMatrix*w; if(iState.y<.95) ${SEL_DROP} }`;
export const vehicleSel = maskMaterial({ vertexShader: SEL_VS, fragmentShader: SEL_FRAG + 'void main(){ selOut(false); }' });
/** one underground, drawn over everything */
export const ghostSel = maskMaterial({ vertexShader: SEL_VS, fragmentShader: SEL_FRAG + 'void main(){ selOut(true); }' });
export const vehicleDepth = new THREE.ShaderMaterial({ vertexShader: 'void main(){ gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.); }', fragmentShader: 'void main(){}', colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 });

/** One GPU-instanced batch per miniature. */
export class Batch {
  mesh: THREE.InstancedMesh; n = 0; private tint: THREE.InstancedBufferAttribute; private state: THREE.InstancedBufferAttribute; cap: number;
  constructor(private geo: THREE.BufferGeometry, private ghost: boolean, private parent: THREE.Group, private reg: (o: THREE.Object3D, old: THREE.Object3D | null) => void, cap = 32) { this.cap = cap; this.mesh = null!; this.tint = null!; this.state = null!; this.make(); }
  private make() {
    const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'col', 'glow']) g.setAttribute(k, this.geo.getAttribute(k)); this.tint = new THREE.InstancedBufferAttribute(new Float32Array(this.cap * 3), 3); this.state = new THREE.InstancedBufferAttribute(new Float32Array(this.cap * 2), 2); g.setAttribute('iTint', this.tint); g.setAttribute('iState', this.state);
    const m = new THREE.InstancedMesh(g, this.ghost ? ghostMat : vehicleMat, this.cap); m.frustumCulled = false; m.renderOrder = this.ghost ? 40 : 10; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.userData.depth = vehicleDepth; m.matrixAutoUpdate = false; const old = this.mesh; if (this.mesh) { (m.instanceMatrix.array as Float32Array).set(this.mesh.instanceMatrix.array as Float32Array); this.parent.remove(this.mesh); this.mesh.dispose(); this.mesh.visible = false; } this.mesh = m; this.parent.add(m); /* the outgrown mesh leaves the shadow pass too, or it casts its last frame's vehicles there for good */ if (!this.ghost) this.reg(m, old);
  }
  /** whether the selected vehicle was among those drawn last */
  held = false; private selN = 0;
  add(m: THREE.Matrix4, c: THREE.Color, seed: number, sel: number) {
    if (this.n >= this.cap) { const t = this.tint.array.slice(0), s = this.state.array.slice(0); this.cap *= 2; this.make(); (this.tint.array as Float32Array).set(t); (this.state.array as Float32Array).set(s); }
    m.toArray(this.mesh.instanceMatrix.array as Float32Array, this.n * 16); const i = this.n++; if (sel === 1) this.selN++; this.tint.setXYZ(i, c.r, c.g, c.b); this.state.setXY(i, seed, sel);
  }
  flush() { this.held = this.selN > 0; this.selN = 0; const m = this.mesh; m.count = this.n; m.visible = this.n > 0; if (this.n) { for (const a of [m.instanceMatrix, this.tint, this.state]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } } this.n = 0; }
}
