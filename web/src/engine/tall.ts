/** A building's height rides in one byte (tools/bake/bake.py), which stops at 255 m. A taller one's true height is read here from
 *  its own vertices, whose heights above the ground go further, and written back as metres over TALL_FROM, with TALL_STYLE added
 *  to the style byte to say so; the building shader puts both right again (TALL_VERT, buildings.ts). */
export const TALL_STYLE = 64, TALL_FROM = 200;
/** After `vA=floor(attr*255.+.5)`: a painted piece (tint 15 to 21, and 23) carries its colour in these bytes, and is left alone. */
export const TALL_VERT = `if(vA.x>${TALL_STYLE - 1}.5&&vA.w<14.5){ vA.x-=${TALL_STYLE}.; vA.z+=${TALL_FROM}.; }`;
/** Marks a building tile's towers over 255 m in place. p: x, height above sea, z, height above the ground (eighths of a metre; a
 *  painted piece packs its own there, tools/bake/fine.py) for each vertex; a: style, chance, height, tint. A tower's vertices are known by its style, chance and tint. */
export function markTall(p: Int16Array, a: Uint8Array): void {
  const top = new Map<number, number>(), key = (i: number) => (a[i] << 16) | (a[i + 1] << 8) | a[i + 3], tall = (i: number) => a[i + 2] === 255 && a[i] < TALL_STYLE && (a[i + 3] < 15 || (a[i + 3] > 21 && a[i + 3] !== 23));
  for (let i = 0; i < a.length; i += 4) if (tall(i)) { const k = key(i); top.set(k, Math.max(top.get(k) ?? 0, p[i + 3])); }
  if (!top.size) return;
  for (let i = 0; i < a.length; i += 4) if (tall(i)) { const h = Math.round(top.get(key(i))! / 8); if (h > 255) { a[i] += TALL_STYLE; a[i + 2] = Math.min(255, h - TALL_FROM); } }
}
