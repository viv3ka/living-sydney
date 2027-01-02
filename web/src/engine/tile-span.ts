/**
 * Where a tile really lies: from what height to what height. Much of Sydney's west and Melbourne's hills is hundreds of metres up (Katoomba 1,000 m), so a
 * tile taken to lie at the sea's level is left out of a near view it fills.
 */
import type { Sphere } from 'three';

export interface Grid { gx0: number; gn0: number; gw: number; gh: number; cell: number }
/** The least and greatest height of the land in a square `size` m wide about (cx, cz), its edges included; or of every `step`th height, for a guide. */
export function landSpan(H: Float32Array, m: Grid, cx: number, cz: number, size: number, step = 1): [number, number] {
  const at = (v: number, n: number) => Math.min(n - 1, Math.max(0, v)), i0 = at(Math.floor((cx - size / 2 - m.gx0) / m.cell), m.gw), i1 = at(Math.ceil((cx + size / 2 - m.gx0) / m.cell), m.gw), j0 = at(Math.floor((-cz - size / 2 - m.gn0) / m.cell), m.gh), j1 = at(Math.ceil((-cz + size / 2 - m.gn0) / m.cell), m.gh);
  let lo = Infinity, hi = -Infinity; for (let j = j0; j <= j1; j += step) for (let o = j * m.gw + i0, e = j * m.gw + i1; o <= e; o += step) { const v = H[o]; if (v < lo) lo = v; if (v > hi) hi = v; }
  return [lo, hi];
}
/** The ball a tile is looked for by before it is loaded, `r` its size on flat land: 800 for one a kilometre wide leaves 370 m above the highest ground at
 *  its corners, and more elsewhere, for what stands there. */
export function tileBall(s: Sphere, cx: number, cz: number, [lo, hi]: [number, number], r: number): Sphere { s.center.set(cx, (lo + hi) / 2 + 60, cz); s.radius = r + (hi - lo) / 2; return s; }
/** The ball round points held as four numbers each, x, y, z in sixteenths of a metre and one more: `tall`, that one is how far the thing stands above its
 *  point, in tenths of a metre. In metres; `pad` is for what the shader adds (a crown's width, sway). */
export function ballOf(s: Sphere, p: ArrayLike<number>, pad: number, tall = false): Sphere {
  let x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < p.length; i += 4) { const x = p[i], y = p[i + 1], z = p[i + 2], t = tall ? y + p[i + 3] * 1.6 : y; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (t > y1) y1 = t; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  if (!(x1 >= x0)) { s.center.set(0, 0, 0); s.radius = 0; return s; }
  s.center.set((x0 + x1) / 32, (y0 + y1) / 32, (z0 + z1) / 32); s.radius = Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 32 + pad; return s;
}
