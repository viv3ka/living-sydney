import { LAYERS } from './layers.ts';

/** The layers of people on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, "Layers"), defined in layers.ts. */
export const PEOPLE_LAYERS: readonly string[] = ['walking', 'riding', 'active-flow'];

/** Whether a city's meta.json lists p tiles. */
export const hasPeople = (meta: { tiles?: Record<string, unknown> }) => Array.isArray(meta.tiles?.p) && (meta.tiles!.p as unknown[]).length > 0;

/** Offers the three layers where the city has p tiles, read from the city itself; in any other city takes them out of the
 *  list before anything shows it, so the page offers, draws and costs what it did. Returns whether it offered them. */
export function offerPeopleLayers(meta: { tiles?: Record<string, unknown> }): boolean {
  const has = hasPeople(meta);
  if (!has) for (let i = LAYERS.length - 1; i >= 0; i--) if (PEOPLE_LAYERS.includes(LAYERS[i].id)) LAYERS.splice(i, 1);
  return has;
}
