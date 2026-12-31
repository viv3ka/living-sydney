/** Where the sea gets to as it rises (docs/FLOOD_PLAN.md): low ground behind a ridge stays dry until the sea is over the ridge. */

/**
 * For each cell of a grid of heights, the lowest level at which the sea, coming in from the cells marked in `sea`, stands on it: its own
 * height, or that of the lowest way there where that is higher. A cell marked 2 is on the map's edge with the sea beyond it: the sea
 * comes in there as soon as it is as high as that ground. A cell is reached from any of the eight about it. Worked out in steps of
 * 1/16 m, the heights' own, up to `most` metres; a cell the sea does not reach by then has Infinity.
 */
export function reach(H: Float32Array, sea: Uint8Array, w: number, h: number, most: number): Float32Array {
  const out = new Float32Array(w * h).fill(Infinity), top = Math.ceil(most * 16), heads = new Int32Array(top + 1).fill(-1), next = new Int32Array(w * h).fill(-1), level = (v: number) => Math.max(0, Math.ceil(v * 16));
  // cells waiting at each level, as linked lists: a cell waits once, at the level it is first come to from
  for (let i = 0; i < out.length; i++) if (sea[i]) { const k = sea[i] === 2 ? level(H[i]) : 0; if (k > top) continue; out[i] = k / 16; next[i] = heads[k]; heads[k] = i; }
  for (let l = 0; l <= top; l++) while (heads[l] >= 0) {
    const i = heads[l]; heads[l] = next[i]; const x = i % w, y = (i - x) / w;
    for (let b = Math.max(0, y - 1); b <= Math.min(h - 1, y + 1); b++) for (let a = Math.max(0, x - 1); a <= Math.min(w - 1, x + 1); a++) {
      const j = b * w + a; if (out[j] !== Infinity) continue; const k = Math.max(l, level(H[j])); if (k > top) continue; out[j] = k / 16; next[j] = heads[k]; heads[k] = j;
    }
  }
  return out;
}
/** The cells that lie lower than the lowest way to them: all that can be under the sea's level and dry. */
export function hollows(H: Float32Array, R: Float32Array, most: number): Int32Array { const o: number[] = []; for (let i = 0; i < H.length; i++) if (H[i] < most && R[i] > Math.max(0, H[i]) + 0.07) o.push(i); return Int32Array.from(o); }
/** Marks in `mask` (255) the hollows still dry with the sea at `level`, and the ground about each that is not under it, so that the
 *  water stops within the ridge and not a step short of it. Gives how many hollows are dry. */
export function dry(mask: Uint8Array, H: Float32Array, R: Float32Array, cells: Int32Array, level: number, w: number, h: number): number {
  mask.fill(0); let n = 0;
  for (const i of cells) if (H[i] < level && R[i] > level) { n++; const x = i % w, y = (i - x) / w; for (let b = Math.max(0, y - 1); b <= Math.min(h - 1, y + 1); b++) for (let a = Math.max(0, x - 1); a <= Math.min(w - 1, x + 1); a++) { const j = b * w + a; if (R[j] > level) mask[j] = 255; } }
  return n;
}
