/** The ground's finer cells along railways' cuttings and banks: tools/bake/cuttings.py writes them, and says why and how. */
export type Cuts = { k: number; at: Map<number, number>; z: Float32Array };
export function decodeCuts(buf: ArrayBuffer): Cuts {
  const dv = new DataView(buf); if (dv.getUint32(0) !== 0x4c424331) throw new Error('unknown cuttings format'); // "LBC1"
  const k = dv.getUint32(4, true), n = dv.getUint32(8, true), at = new Map<number, number>(), z = new Float32Array(n * (k + 1) ** 2), o = 12 + 4 * n;
  for (let i = 0; i < n; i++) at.set(dv.getUint32(12 + 4 * i, true), i);
  for (let i = 0; i < z.length; i++) z[i] = dv.getInt16(o + 2 * i, true) / 16;
  return { k, at, z };
}
/** The ground's height in the grid cell whose south-west node is `cell`, a and b of the way across it east and north, or null where that cell is not a finer one. */
export function cutHeight(c: Cuts, cell: number, a: number, b: number): number | null {
  const n = c.at.get(cell); if (n === undefined) return null;
  const k = c.k, u = Math.min(Math.floor(a * k), k - 1), v = Math.min(Math.floor(b * k), k - 1), p = a * k - u, q = b * k - v, o = (n * (k + 1) + v) * (k + 1) + u;
  const h00 = c.z[o], h10 = c.z[o + 1], h01 = c.z[o + k + 1], h11 = c.z[o + k + 2];
  return p + q > 1 ? h11 + (p - 1) * (h11 - h01) + (q - 1) * (h11 - h10) : h00 + p * (h10 - h00) + q * (h01 - h00);
}
