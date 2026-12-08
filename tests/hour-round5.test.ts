/** The review of the present hour's fourth round (8 December 2026): a finding to a describe, each test failing before its mend.
 *  Runs in either city (CITY=sydney or CITY=melbourne); what one city alone can show is skipped in the other. */
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import { Store } from '../server/src/core/store.ts';
import { at } from '../server/src/movement/day.ts';
import { PresentHour, readTables } from '../server/src/movement/hour.ts';
import type { MovementReading } from '../shared/movement/shapes.ts';

const tables = readTables()!;
const HERE = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone };

describe("the weather's sentence: its 15% is taken on what the map draws, not on the weather alone", () => {
  /** Made up: rain of `mm` an hour at `h` on `date` in this city, 18 °C and still. */
  const said = (date: string, h: number, mm: number) => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE), now = at(date, h, CITY.timeZone);
    store.setEnv({ key: 'weather', value: { tempC: 18, feelsC: 18, precipMmH: mm, gustMps: 3, windMps: 2 }, t: now - 5 * 60e3, source: 'weather-now', basis: 'observed' });
    const r = hour.tick(now)!; return { r, text: store.observations.get('movement:weather')?.text };
  };
  const least = (r: MovementReading) => Math.min(...(['commute', 'utility', 'recreation'] as const).map((k) => r.walk[k] ?? 1));
  it('says drizzle at 5:30 pm on a June evening, where the rain alone takes 7 and 13% and the dark brings what the map draws past 15% (made up: 0.2 mm an hour on 16 June 2027)', () => {
    const { r, text } = said('2027-06-16', 17.5, 0.2);
    expect(r.walk.why).toMatch(/^rain, 0\.2 mm an hour: 7% fewer for commuting and errands, 13% fewer for leisure; darker than usual at this time of day: \d+% fewer for every purpose$/);
    expect(least(r)).toBeLessThan(0.85);
    expect(text).toMatch(/^The map draws \d+% fewer people walking for commuting and errands, and \d+% fewer for leisure\. Rain, 0\.2 mm an hour; darker than usual at this time of day\.$/);
  });
  it('says nothing of the same drizzle at 8:30 am, in the light, where the map draws what the rain alone takes', () => {
    const { r, text } = said('2027-06-16', 8.5, 0.2);
    expect(least(r)).toBeGreaterThanOrEqual(0.85);
    expect(text).toBeUndefined();
  });
});
