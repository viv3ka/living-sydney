import { flag } from './flags.ts';

/** A tile's bridge and viaduct triangles, found by where they lie (tiles.ts City.deck): a square kilometre of a city's middle has tens
 *  of thousands, and a lookup read every one. The answers are the plain search's: the same sums, over the triangles whose bounds could
 *  hold the point. */
export const DECK_GRID = flag('deckGrid', true, 'a bridge deck looked up among the triangles about the place, not among all of its tile\'s');
const CELL = 256; // sixteenths of a metre, the tiles' unit: 16 m
export class DeckIndex {
  private x0 = 0; private z0 = 0; private w = 0; private h = 0; private start: Int32Array; private list: Int32Array;
  constructor(private p: Int16Array, private i: Uint16Array | Uint32Array) {
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; const T = Math.floor(i.length / 3);
    for (let k = 0; k < T * 3; k++) { const a = i[k] * 4, x = p[a], z = p[a + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    if (!T) { this.start = new Int32Array(1); this.list = new Int32Array(0); return; }
    this.x0 = x0; this.z0 = z0; this.w = Math.floor((x1 - x0) / CELL) + 1; this.h = Math.floor((z1 - z0) / CELL) + 1; const cnt = new Int32Array(this.w * this.h + 1);
    // each triangle listed in every cell its bounds touch: counted, then filled
    const each = (f: (c: number, k: number) => void) => { for (let k = 0; k < T; k++) {
      const a = i[k * 3] * 4, b = i[k * 3 + 1] * 4, c = i[k * 3 + 2] * 4, q0 = Math.floor((Math.min(p[a], p[b], p[c]) - x0) / CELL), q1 = Math.floor((Math.max(p[a], p[b], p[c]) - x0) / CELL), r0 = Math.floor((Math.min(p[a + 2], p[b + 2], p[c + 2]) - z0) / CELL), r1 = Math.floor((Math.max(p[a + 2], p[b + 2], p[c + 2]) - z0) / CELL);
      for (let r = r0; r <= r1; r++) for (let q = q0; q <= q1; q++) f(r * this.w + q, k);
    } };
    each((c) => cnt[c + 1]++); for (let c = 0; c < cnt.length - 1; c++) cnt[c + 1] += cnt[c]; const at = cnt.slice(), list = new Int32Array(cnt[cnt.length - 1]); each((c, k) => { list[at[c]++] = k; }); this.start = cnt; this.list = list;
  }
  /** The top deck over (lx, lz), sixteenths of a metre from the tile's centre, or the lowest: null if there is none. */
  at(lx: number, lz: number, lowest: boolean): number | null {
    const q = Math.floor((lx - this.x0) / CELL), r = Math.floor((lz - this.z0) / CELL); if (q < 0 || r < 0 || q >= this.w || r >= this.h) return null;
    const P = this.p, I = this.i, n = r * this.w + q; let top = -Infinity;
    for (let j = this.start[n]; j < this.start[n + 1]; j++) {
      const k = this.list[j] * 3, a = I[k] * 4, b = I[k + 1] * 4, c = I[k + 2] * 4, ax = P[a], az = P[a + 2], bx = P[b], bz = P[b + 2], cx = P[c], cz = P[c + 2], d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (!d) continue;
      const u = ((bz - cz) * (lx - cx) + (cx - bx) * (lz - cz)) / d, v = ((cz - az) * (lx - cx) + (ax - cx) * (lz - cz)) / d; if (u < 0 || v < 0 || u + v > 1) continue;
      const y = (u * P[a + 1] + v * P[b + 1] + (1 - u - v) * P[c + 1]) / 16; top = top === -Infinity ? y : lowest ? Math.min(top, y) : Math.max(top, y);
    }
    return top > -Infinity ? top : null;
  }
}
