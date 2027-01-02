/**
 * Which of a near tile's vertices are which building, so that one can be taken out of the city and put back (focus.ts). The bake
 * writes a tile's buildings one after another (bake.py BMesh.add), and packing keeps them in that order (weld.py), so a building
 * is a run of vertices that carry the same style, chance and tint. A hand-built landmark is many pieces, each with a colour of its
 * own; those that lie in the box of one landmark's record are that landmark.
 */
export interface Lots {
  /** how many */ n: number;
  /** each lot's box in metres from the tile's centre, heights above the sea: x0, y0, z0, x1, y1, z1 */ box: Float32Array;
  /** x0, z0, x1, z1 of the whole of it: a landmark's record, which every tile it stands in gives alike; else its own box */ whole: Float32Array;
  /** its chance byte, or -1 for a hand-built landmark */ chance: Int16Array;
  /** runs of vertices, three numbers each: lot, first, one past the last */ runs: Uint32Array;
}
/** tints that only hand-built landmarks carry (buildings.ts) */
export const handBuilt = (tint: number) => tint >= 10 && tint <= 42;

/** p: x, height, z in sixteenths of a metre, and a fourth; a: style, chance, height, tint; info and hit: the tile's records (tiles.ts Tile). */
export function lotsOf(p: Int16Array, a: Uint8Array, info?: Int16Array, hit?: Int16Array): Lots {
  // the landmarks' boxes, smallest first
  const marks: number[][] = [], known = new Set<string>();
  if (info && hit) for (let k = 0, was = -1; k < hit.length; k += 7) { const r = hit[k]; if (r === was) continue; was = r; const b = [0, 1, 2, 3].map((i) => info[r * 7 + i] / 4), key = b.join(); if (!known.has(key)) { known.add(key); marks.push([b[0], -b[3], b[2], -b[1]]); } }
  marks.sort((q, r) => (q[2] - q[0]) * (q[3] - q[1]) - (r[2] - r[0]) * (r[3] - r[1]));
  const box: number[] = [], whole: number[] = [], chance: number[] = [], runs: number[] = [], ofMark = new Map<number, number>(), count = a.length >> 2;
  const grow = (l: number, b: number[]) => { const o = l * 6; for (let i = 0; i < 3; i++) { box[o + i] = Math.min(box[o + i], b[i]); box[o + 3 + i] = Math.max(box[o + 3 + i], b[3 + i]); } };
  for (let i = 0; i < count; ) {
    const s = a[i * 4], c = a[i * 4 + 1], t = a[i * 4 + 3], painted = t >= 15 && t <= 42, round = t === 42 /* its bytes carry each point's facing with the colour (tools/bake/fine.py) */, from = i; let x0 = 32767, y0 = 32767, z0 = 32767, x1 = -32768, y1 = -32768, z1 = -32768;
    for (; i < count && a[i * 4 + 3] === t && (round || (a[i * 4] === s && a[i * 4 + 1] === c)); i++) {
      const o = i * 4, x = p[o], y = p[o + 1], z = p[o + 2]; if (painted && !round && a[o + 2] !== a[from * 4 + 2]) break;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z;
    }
    const b = [x0, y0, z0, x1, y1, z1].map((v) => v / 16); let l = chance.length;
    if (handBuilt(t)) {
      const m = marks.findIndex((q) => b[0] > q[0] - 0.5 && b[2] > q[1] - 0.5 && b[3] < q[2] + 0.5 && b[5] < q[3] + 0.5), was = m < 0 ? undefined : ofMark.get(m);
      if (was !== undefined) { l = was; grow(l, b); } else { if (m >= 0) ofMark.set(m, l); box.push(...b); whole.push(...(m >= 0 ? marks[m] : [b[0], b[2], b[3], b[5]])); chance.push(-1); }
    } else { box.push(...b); whole.push(b[0], b[2], b[3], b[5]); chance.push(c); }
    runs.push(l, from, i);
  }
  return { n: chance.length, box: Float32Array.from(box), whole: Float32Array.from(whole), chance: Int16Array.from(chance), runs: Uint32Array.from(runs) };
}
