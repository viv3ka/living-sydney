/** The land's heights as the page keeps them, from height.bin. Run in tile.worker.ts, so that the page itself never walks the cells. */
import { decodeHeight } from './codec.ts';
/** A height in sixteenths of a metre as a half float in metres: the same bits as THREE.DataUtils.toHalfFloat(h / 16), which cuts rather
 *  than rounds, without its tables (every int16 is a normal half float once divided). */
export function half16(h: number): number { if (!h) return 0; const m = h < 0 ? -h : h, e = 31 - Math.clz32(m); return (h < 0 ? 0x8000 : 0) | ((e + 11) << 10) | ((e > 10 ? m >> (e - 10) : m << (10 - e)) & 1023); }
/** `metres` south row first, as City.height reads it; `tex` the same as half floats, north row first, as the ground's shader does. */
export function landHeights(buf: ArrayBuffer, w: number, h: number): { metres: Float32Array<ArrayBuffer>; tex: Uint16Array<ArrayBuffer> } {
  const d = decodeHeight(buf, w, h), metres = new Float32Array(d.length), tex = new Uint16Array(w * h);
  for (let r = 0; r < h; r++) for (let i = r * w, e = i + w, o = (h - 1 - r) * w; i < e; i++, o++) { const v = d[i]; metres[i] = v / 16; tex[o] = half16(v); }
  return { metres, tex };
}
/** What the server writes into the page about the baked city (server/src/main.ts, index): its version, the height grid and whether it has
 *  trees.json, so that the start-up files can be asked for without waiting for meta.json. Null where nothing wrote it (the dev server). */
export function cityStart(s: string | null | undefined): { v: string; gw: number; gh: number; trees: boolean } | null { const m = /^([^,%][^,]*),(\d+),(\d+),([01])$/.exec(s ?? ''); return m && { v: decodeURIComponent(m[1]), gw: +m[2], gh: +m[3], trees: m[4] === '1' }; }
