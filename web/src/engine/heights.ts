/** The land's heights as the page keeps them, from height.bin. Run in tile.worker.ts, so that the page itself never walks the cells. */
import { decodeHeight } from './codec.ts';
/** A height in sixteenths of a metre as a half float in metres: the same bits as THREE.DataUtils.toHalfFloat(h / 16), which cuts rather
 *  than rounds, without its tables (every int16 is a normal half float once divided). */
export function half16(h: number): number { if (!h) return 0; const m = h < 0 ? -h : h, e = 31 - Math.clz32(m); return (h < 0 ? 0x8000 : 0) | ((e + 11) << 10) | ((e > 10 ? m >> (e - 10) : m << (10 - e)) & 1023); }
/** `metres` south row first, as City.height reads it; `tex` the same as half floats, north row first, as the ground's shader does. */
export function landHeights(buf: ArrayBuffer, w: number, h: number): Heights {
  const d = decodeHeight(buf, w, h), metres = new Float32Array(d.length), tex = new Uint16Array(w * h);
  for (let r = 0; r < h; r++) for (let i = r * w, e = i + w, o = (h - 1 - r) * w; i < e; i++, o++) { const v = d[i]; metres[i] = v / 16; tex[o] = half16(v); }
  return { metres, tex };
}
/** The whole grid, w by h, from every `n`th height of it each way (height4.bin, tools/bake/heights.py): those as they are, and the ones between
 *  on the coarse cells' two flat triangles, as City.height and the far tiles lay them. */
export function coarseHeights(buf: ArrayBuffer, w: number, h: number, n: number): Heights {
  const cw = (w - 1) / n + 1, d = decodeHeight(buf, cw, (h - 1) / n + 1), metres = new Float32Array(w * h), tex = new Uint16Array(w * h);
  for (let r = 0; r < h; r++) {
    const j = Math.min((r / n) | 0, (h - 1) / n - 1), b = r / n - j, o = (h - 1 - r) * w;
    for (let i = 0, c = 0; i < cw - 1; i++) {
      const at = j * cw + i, h00 = d[at], h10 = d[at + 1], h01 = d[at + cw], h11 = d[at + cw + 1], e = i === cw - 2 ? n : n - 1;
      for (let k = 0; k <= e; k++, c++) { const a = k / n, v = a + b > 1 ? h11 + (a - 1) * (h11 - h01) + (b - 1) * (h11 - h10) : h00 + a * (h10 - h00) + b * (h01 - h00); metres[r * w + c] = v / 16; tex[o + c] = half16(Math.round(v)); }
    }
  }
  return { metres, tex };
}
export type Heights = { metres: Float32Array<ArrayBuffer>; tex: Uint16Array<ArrayBuffer> };
export type Grid = { gx0: number; gn0: number; gw: number; gh: number; cell: number };
/** Where the 4 km square x, y lies on the grid (tools/bake/heights.py `squares`): its first column and row, south row first, and how many of
 *  each, its far edges among them; null if it is off the grid. */
export function square(m: Grid, x: number, y: number): [number, number, number, number] | null {
  const n = 4000 / m.cell, c = (x * 4000 - m.gx0) / m.cell, r = (y * 4000 - m.gn0) / m.cell, c0 = Math.max(c, 0), r0 = Math.max(r, 0), w = Math.min(c + n, m.gw - 1) - c0 + 1, h = Math.min(r + n, m.gh - 1) - r0 + 1; return w > 1 && h > 1 ? [c0, r0, w, h] : null;
}
/** The squares whose heights a tile centred on cx, cz stands on, by the corners of what `settle` (codec.ts) is to lay on the ground; the tile's
 *  own square always. Something laid in a tile can reach past its edge. */
export function squaresUnder(m: Grid, head: any, s: Record<string, any>, cx: number, cz: number): string[] {
  let x0 = 0, x1 = 0, z0 = 0, z1 = 0; for (const k of Object.keys(head.y ?? {})) { const p: Int16Array = s[k]; for (let o = 0; o < p.length; o += 4) { const x = p[o], z = p[o + 2]; if (x < x0) x0 = x; else if (x > x1) x1 = x; if (z < z0) z0 = z; else if (z > z1) z1 = z; } }
  const out: string[] = [], from = (v: number) => Math.floor(v / 4000), to = (v: number) => Math.ceil(v / 4000) - 1; /* the edge itself is in both squares */ for (let y = from(-cz - z1 / 16); y <= to(-cz - z0 / 16); y++) for (let x = from(cx + x0 / 16); x <= to(cx + x1 / 16); x++) if (square(m, x, y)) out.push(`${x}_${y}`); return out;
}
/** What the server writes into the page about the baked city (server/src/main.ts, index): its version, the height grid, whether it has
 *  trees.json, and how coarse its first heights are if it has them in parts, so that the start-up files can be asked for without waiting for
 *  meta.json. Null where nothing wrote it (the dev server). */
export function cityStart(s: string | null | undefined): { v: string; gw: number; gh: number; trees: boolean; heights: number } | null { const m = /^([^,%][^,]*),(\d+),(\d+),([01])(?:,(\d+))?$/.exec(s ?? ''); return m && { v: decodeURIComponent(m[1]), gw: +m[2], gh: +m[3], trees: m[4] === '1', heights: +(m[5] ?? 0) }; }
