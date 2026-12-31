/** Inverse of tools/bake/codec.py and slim.py: byte planes -> zigzag deltas -> values. */
export type Sections = Record<string, any>;
const unI2 = (src: Uint8Array, o: number, n: number, c: number) => {
  const out = new Int16Array(n * c);
  for (let j = 0; j < c; j++) { const lo = o + j * 2 * n, hi = lo + n; let v = 0; for (let i = 0, k = j; i < n; i++, k += c) { const z = src[lo + i] | (src[hi + i] << 8); v = (v + ((z >>> 1) ^ -(z & 1))) | 0; out[k] = v; } }
  return out;
};
const unU1 = (src: Uint8Array, o: number, n: number, c: number) => { const out = new Uint8Array(n * c); for (let j = 0; j < c; j++) { let v = 0, p = o + j * n; for (let i = 0, k = j; i < n; i++, k += c) { v = (v + src[p++]) & 255; out[k] = v; } } return out; };
const unU2 = (src: Uint8Array, o: number, n: number) => { const out = new Uint16Array(n); let v = 0; for (let i = 0; i < n; i++) { const z = src[o + i] | (src[o + n + i] << 8); v = (v + ((z >>> 1) ^ -(z & 1))) & 65535; out[i] = v; } return out; };
const unU4 = (src: Uint8Array, o: number, n: number) => { const out = new Uint32Array(n); let v = 0; for (let i = 0; i < n; i++) { const z = (src[o + i] | (src[o + n + i] << 8) | (src[o + 2 * n + i] << 16) | (src[o + 3 * n + i] << 24)) >>> 0; v = (v + ((z >>> 1) ^ -(z & 1))) | 0; out[i] = v; } return out; };
/* Forms only LBT3 has: r1, r2, r4 a number's planes as they are; h2, h4 indices in the order of first use, each as how far it is behind the next new one. */
const raw1 = (src: Uint8Array, o: number, n: number) => src.slice(o, o + n);
const raw2 = (src: Uint8Array, o: number, n: number) => { const out = new Uint16Array(n); for (let i = 0; i < n; i++) out[i] = src[o + i] | (src[o + n + i] << 8); return out; };
const raw4 = (src: Uint8Array, o: number, n: number) => { const out = new Uint32Array(n); for (let i = 0; i < n; i++) out[i] = src[o + i] | (src[o + n + i] << 8) | (src[o + 2 * n + i] << 16) | (src[o + 3 * n + i] << 24); return out; };
const back2 = (src: Uint8Array, o: number, n: number) => { const out = new Uint16Array(n); let next = 0; for (let i = 0; i < n; i++) { const d = src[o + i] | (src[o + n + i] << 8); out[i] = next - d; if (!d) next++; } return out; };
const back4 = (src: Uint8Array, o: number, n: number) => { const out = new Uint32Array(n); let next = 0; for (let i = 0; i < n; i++) { const d = src[o + i] | (src[o + n + i] << 8) | (src[o + 2 * n + i] << 16) | (src[o + 3 * n + i] << 24); out[i] = next - d; if (!d) next++; } return out; };
/** Which of a tile's n trees is drawn 1st, 2nd, ...: the tile holds them in strips, and the page draws a first part of them where
 *  it draws fewer, which must be an even sample (Fisher and Yates' shuffle on xorshift32; tools/bake/slim.py `shuffle`). */
export function shuffle(n: number): Uint16Array | Uint32Array {
  const q = n < 65536 ? new Uint16Array(n) : new Uint32Array(n); let s = 0x9e3779b9 | 0; for (let i = 0; i < n; i++) q[i] = i;
  for (let i = n - 1; i > 0; i--) { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; const j = (s >>> 0) % (i + 1), v = q[i]; q[i] = q[j]; q[j] = v; }
  return q;
}
/** An LBT3 tile's trees as LBT2 holds them, in the page's order; their heights still want `settle`. */
function trees(s: Sections): void {
  const { tn, tx, tz, ty, th } = s, n = tx.length, out = new Int16Array(n * 4); let at: Uint16Array | Uint32Array = s.tr;   // where in the page's order each of the tile's goes: told, or the page's own shuffle
  if (!at) { const q = shuffle(n); at = new Uint32Array(n); for (let i = 0; i < n; i++) at[q[i]] = i; }
  for (let st = 0, i = 0; st < tn.length; st++) for (let x = 0, e = i + tn[st]; i < e; i++) { x += tx[i]; const o = at[i] * 4, d = ty[i]; out[o] = x - 32768; out[o + 1] = (d >>> 1) ^ -(d & 1); out[o + 2] = tz[i] + st * 256 - 32768; out[o + 3] = th[i]; }
  for (const k of ['k', 'q', 'c']) if (s[k]) { const a = s[k], b = a.slice(); for (let i = 0; i < n; i++) b[at[i]] = a[i]; s[k] = b; }
  for (const k of ['tn', 'tx', 'tz', 'ty', 'th', 'tr']) delete s[k]; s.t = out;
}
export function decodeTile(buf: ArrayBuffer): { head: any; s: Sections } {
  const dv = new DataView(buf), v = dv.getUint32(0); if (v !== 0x4c425432 && v !== 0x4c425433) throw new Error('unknown tile format'); // "LBT2", "LBT3" (tools/bake/slim.py)
  const hl = dv.getUint32(4, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl))), src = new Uint8Array(buf), o = 8 + hl, s: Sections = {};
  for (const [k, [off, n, t, c]] of Object.entries<any>(head.s)) s[k] = t === 'i2' ? unI2(src, o + off, n / c, c) : t === 'u1' ? unU1(src, o + off, n / c, c) : t === 'u2' ? unU2(src, o + off, n) : t === 'r1' ? raw1(src, o + off, n) : t === 'r2' ? raw2(src, o + off, n) : t === 'r4' ? raw4(src, o + off, n) : t === 'h2' ? back2(src, o + off, n) : t === 'h4' ? back4(src, o + off, n) : unU4(src, o + off, n);
  if (s.tn) trees(s); delete head.s; return { head, s };
}
/** Whether settle() has heights of the roads to put back. */
export const settles = (head: any): boolean => !!(head.y?.op || head.y?.sp);
/** Puts back the heights an LBT3 tile holds only as their difference from the drawn ground (tools/bake/slim.py `ground`): `metres` is
 *  the city's height grid, south row first, and cx, cz the tile's centre. All of it is whole numbers, so it comes out to the bit. */
export function settle(head: any, s: Sections, cx: number, cz: number, metres: Float32Array, m: { gx0: number; gn0: number; gw: number; gh: number }): void {
  for (const [k, [step, up]] of Object.entries<[number, number]>(head.y ?? {})) {
    const p: Int16Array = s[k], c = 500 * step, w = Math.floor((m.gw - 1) / step), h = Math.floor((m.gh - 1) / step), ox = (cx - m.gx0) * 16, on = (-cz - m.gn0) * 16, row = m.gw * step;   // w, h: cells of the grid, or of every fourth node for a far tile
    for (let o = 0; o < p.length; o += 4) {
      const fx = Math.min(Math.max(p[o] + ox, 0), w * c), fn = Math.min(Math.max(on - p[o + 2], 0), h * c), i = Math.min((fx / c) | 0, w - 1), j = Math.min((fn / c) | 0, h - 1), a = fx - i * c, b = fn - j * c, at = j * row + i * step;
      const h00 = metres[at] * 16, h10 = metres[at + step] * 16, h01 = metres[at + row] * 16, h11 = metres[at + row + step] * 16;
      const v = a + b > c ? h11 * c + (a - c) * (h11 - h01) + (b - c) * (h11 - h10) : h00 * c + a * (h10 - h00) + b * (h01 - h00); p[o + 1] += up ? Math.ceil(v / c) : Math.floor((2 * v + c) / (2 * c));
    }
  }
}
export function decodeHeight(buf: ArrayBuffer, w: number, h: number): Int16Array {
  const src = new Uint8Array(buf); if (new DataView(buf).getUint32(0) !== 0x4c424832) return new Int16Array(buf); // "LBH2"
  const d = unI2(src, 4, w * h, 1); for (let r = 0; r < h; r++) { let v = 0; for (let i = r * w, e = i + w; i < e; i++) { v = (v + d[i]) | 0; d[i] = v; } } return d;
}
