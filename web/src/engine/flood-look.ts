/** How the risen sea looks (flood.ts), as kept in flood-look.json and changed by its configurator (?sea, ui/flood-fit.ts). */
export interface FloodLook {
  /** metres of water seen through before one twentieth of the light is left */ clear: number; /** the most the water may hide, 0 to 1 */ solid: number; /** the least it hides, however shallow, so that a flooded street can be told from a dry one */ film: number; /** how much sooner the water takes the red out of what lies under it */ tint: number;
  /** the water's own colour near the surface, and in the depths */ shallow: string; deep: string; /** the depth, in metres, by which it is the second */ deepAt: number;
  /** the drowned city's brightness, and how much of its lights' by night */ under: number; lights: number; caustics: number; bend: number;
  mirror: number; waves: number; /** times the waves' own length */ waveSize: number; glint: number;
  /** a line where the water meets what stands in it: how strong, and metres deep */ edge: number; edgeWidth: number; foam: number;
  /** lines of equal depth: how strong, and metres between them */ lines: number; step: number;
}
export type Num = Exclude<keyof FloodLook, 'shallow' | 'deep'>;
export const RANGES: Record<Num, [number, number]> = {
  clear: [2, 200], solid: [0, 1], film: [0, 1], tint: [0, 1], deepAt: [1, 100], under: [0, 2], lights: [0, 1], caustics: [0, 2], bend: [0, 2],
  mirror: [0, 2], waves: [0, 3], waveSize: [0.2, 4], glint: [0, 2], edge: [0, 1], edgeWidth: [0.1, 6], foam: [0, 1], lines: [0, 1], step: [1, 20],
};
/** The furthest the sea may rise: all the ice of Antarctica and Greenland is about 65 m (docs/FLOOD_PLAN.md). */
export const MOST_RISE = 70;
/** A look read from a file or a draft; throws, saying where, on anything that is not one. */
export function parseFlood(v: any): FloodLook {
  const o = {} as FloodLook;
  for (const k of ['shallow', 'deep'] as const) { if (!/^#[0-9a-f]{6}$/i.test(v?.[k])) throw new Error(`${k} is not a colour`); o[k] = v[k].toLowerCase(); }
  for (const k of Object.keys(RANGES) as Num[]) { const n = v[k], [a, b] = RANGES[k]; if (typeof n !== 'number' || !(n >= a && n <= b)) throw new Error(`${k} is not a number from ${a} to ${b}`); o[k] = n; }
  return o;
}
/** The rise a page's address asks for with ?sea or ?sea=20: null when it does not ask. */
export function askedRise(search: string): number | null {
  const v = new URLSearchParams(search).get('sea'); if (v === null) return null; const n = v.trim() === '' ? NaN : Number(v); return Number.isFinite(n) ? Math.min(MOST_RISE, Math.max(0, n)) : 65;
}
