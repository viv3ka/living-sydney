/** A made-up week for the counters' sentence (server/src/movement/tables.ts CountsWeek), until the counts table carries each
 *  counter's mean by day of the week and each feed's spread by hour of the week: each weekday's mean is the table's mean for
 *  its kind of day (Monday's the weekday's), and every feed's spread at every hour is `spread`. For tests alone. */
import { readFileSync } from 'node:fs';
import type { CountsFile, Mode } from '../shared/movement/shapes.ts';
import { soundFeedFullness, type CountsWeek, type FeedFullness } from '../server/src/movement/tables.ts';
import type { Store } from '../server/src/core/store.ts';

export function madeUpWeek(spread: number, city = 'melbourne'): CountsWeek {
  const f = JSON.parse(readFileSync(new URL(`../shared/movement/${city}/counts.json`, import.meta.url), 'utf8')) as CountsFile;
  const sites = new Map(f.sites.map((s) => [`${s.id}|${s.mode}`, s]));
  // a pedestrian counter's entity (melbourne-sensors.ts) is com-pedestrian-past-hour:N, its site com-pedestrian-hourly:N
  const site = (id: string, mode: Mode) => sites.get(`${id.replace(/^com-pedestrian-past-hour:/, 'com-pedestrian-hourly:')}|${mode}`);
  return {
    mean: (id, mode, weekday, hour) => { const s = site(id, mode), k = weekday === 0 ? 'sunday' : weekday === 6 ? 'saturday' : 'weekday'; return s?.[k]?.[hour] ?? undefined; },
    spread: () => spread,
  };
}

/** The one sentence in the store whose id begins so: a sentence about a counted hour, a fixture or a block of minutes carries
 *  it in its id (server/src/movement/hour.ts). */
export function said1(store: Store, prefix: string) {
  const l = [...store.observations.values()].filter((o) => o.id.startsWith(prefix));
  if (l.length > 1) throw new Error(`${l.length} sentences begin ${prefix}`);
  return l[0];
}

/** A made-up typical week (M's movement.json) as small as the contract allows: what loadTables needs to wake. For tests alone. */
export const madeUpMovement = JSON.stringify({ asof: '2026-12-08', volume: { per: 14 }, sources: [null], classes: [null], fit: { walk: {}, ride: {} } });

/** A made-up usual for the fuller sentence, as the tally of the feed's own words would give it (feed-fullness.json): at 8 am,
 *  route 333's buses at standing room 12 of 100 on a weekday over 5 days and 3 of 100 on a Sunday over 3, route 616X's 9 of
 *  150 on a weekday over 5 (S's model's 12%, 3% and 6%, which the sentence was set against before). For tests alone. */
export const madeUpFullness: FeedFullness = soundFeedFullness({ rows: [
  { kind: 'bus', line: '333', day: 'weekday', hour: 8, seen: 100, standing: 12, days: 5 },
  { kind: 'bus', line: '333', day: 'sunday', hour: 8, seen: 100, standing: 3, days: 3 },
  { kind: 'bus', line: '616X', day: 'weekday', hour: 8, seen: 150, standing: 9, days: 5 },
] }, 'made up', () => {})!;
