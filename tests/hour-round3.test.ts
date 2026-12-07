/** The present hour (server/src/movement/, workstream L) against the third round of review, of b459dba on 8 December 2026: a
 *  finding to a describe, each test failing before its mend. "Made up" and "recorded" as in tests/hour-review.test.ts. */
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import type { Entity } from '../shared/model.ts';
import { Store } from '../server/src/core/store.ts';
import { ArrivalWatch, VEHICLES, type Fix } from '../server/src/movement/arrivals.ts';
import { Stations } from '../server/src/movement/stations.ts';
import { conditionsNow } from '../server/src/movement/conditions.ts';
import { at, darkYear, today } from '../server/src/movement/day.ts';
import { hourSpan, PresentHour, readTables } from '../server/src/movement/hour.ts';
import type { CountsWeek } from '../server/src/movement/tables.ts';
import { madeUpWeek } from './_week.ts';

const tables = readTables()!;
const HERE = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone };
/** Recorded: Melbourne's counters as the store held them at 12:42 am on Tuesday 8 December 2026, the hour counted from 11 pm on
 *  the Monday (tests/fixtures/hour/README.md), moved `days` and `ms` later: each entity, its hour counted and now alike. */
function night(days = 0, ms = 0, week: CountsWeek | null = madeUpWeek(0.05)) {
  const s = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/melbourne-2026-12-07-2300.json.gz', import.meta.url))).toString()) as { now: number; up: Entity[] };
  const d = days * 86400e3 + ms, store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null, week }, HERE), up = s.up.map((e) => ({ ...e, t: e.t + d }));
  for (const source of new Set(up.map((e) => e.source))) store.setEntities(source, 'all', up.filter((e) => e.source === source));
  const r = hour.tick(s.now + d)!;
  return { r, said: [...store.observations.values()].filter((o) => o.id.startsWith('movement:counters')).map((o) => o.text) };
}
/** A station the feeds name, a vehicle of whose feed can be made to stop there by name. */
const named = tables.stations.stations.find((s) => s.feeds.some((f) => f.names.length) && VEHICLES.has(s.modes[0]))!;

describe(`finding 1: a new id first seen at rest is a vehicle arriving unseen, unless the id it follows was counted there (${CITY.name})`, () => {
  const feed = named.feeds.find((f) => f.names.length)!, t0 = Date.UTC(2026, 11, 7, 21);
  /** A made-up vehicle of the station's feed, a kilometre off and on its way, or stopped there by name. */
  const fix = (id: string, stopped: boolean): Fix => ({ id, kind: named.modes[0], source: feed.adapter, lat: named.lat + (stopped ? 0 : 0.01), lon: named.lon, label: '', stop: feed.names[0], status: stopped ? 'STOPPED_AT' : 'IN_TRANSIT_TO' });
  const other: Fix = { ...fix('made-up:elsewhere', false), lat: named.lat + 0.05 };
  /** The watch's looks, 15 s apart, each the vehicles then; the arrivals at the station, by vehicle. */
  const looks = (...l: Fix[][]) => { const w = new ArrivalWatch(new Stations(tables.stations)); return l.flatMap((fs, i) => w.observe(t0 + i * 15e3, fs)).filter((a) => a.station === named.id).map((a) => a.vehicle); };
  it('holds back only the vehicles at rest on its first look after a start', () => {
    expect(looks([fix('a', true), other], [fix('a', true), other])).toEqual([]);
  });
  it('counts a new id at rest, first seen after the first look, as a vehicle arriving', () => {
    // the id it ran in on ended on its way, before it was seen to arrive (54 of Central's 68 new ids at 8 am)
    expect(looks([fix('a', false), other], [other], [fix('b', true), other])).toEqual(['b']);
  });
  it('does not count it where the id it follows was counted there and ended as it began', () => {
    expect(looks([fix('a', false), other], [fix('a', true), other], [fix('a', true), other], [fix('b', true), other])).toEqual(['a']);
    // nor where the old id is last seen a look after the new one first is
    expect(looks([fix('a', false), other], [fix('a', true), other], [fix('a', true), fix('b', true), other], [fix('b', true), other])).toEqual(['a']);
  });
  it('counts it where the id counted there is still reporting (another vehicle), or ended long before it began', () => {
    const a = [fix('a', false), other], aHere = [fix('a', true), other];
    // the new id waits a minute for the old to end, and is then counted
    const both = (n: number) => Array.from({ length: n }, () => [fix('a', true), fix('b', true), other]);
    expect(looks(a, aHere, ...both(4))).toEqual(['a']);
    expect(looks(a, aHere, ...both(5))).toEqual(['a', 'b']);
    // or sooner, when it leaves
    expect(looks(a, aHere, ...both(2), [fix('a', true), fix('b', false), other])).toEqual(['a', 'b']);
    const gap = Array.from({ length: 9 }, () => [other]);
    expect(looks(a, aHere, ...gap, [fix('b', true), other])).toEqual(['a', 'b']);
  });
});

describe.runIf(CITY.id === 'melbourne')('finding 2: the counters\' sentence takes its day, and the holiday, from the hour counted (recorded, moved; the week made up, tests/_week.ts)', () => {
  it('sets an hour counted on Friday night against a Friday at 12:42 am on Saturday, naming the hour', () => {
    // moved four days: the hour from 11 pm on Friday 11 December, read at 12:42 am on the Saturday
    expect(night(4).said).toEqual(['76 pedestrian counters counted 10,242 people from 11 pm to midnight, 28% fewer than the usual 14,303 for that hour on a Friday.']);
  });
  it('leaves out counters whose hour counted fell on a public holiday, read after midnight on an ordinary day', () => {
    // moved three weeks: the hour from 11 pm on Monday 28 December (Boxing Day, observed), read at 12:42 am on the Tuesday
    const { r, said } = night(21);
    expect(said).toEqual([]);
    expect(r.walk.why).toMatch(/^\d+ counters left out, their hour counted a public holiday's and their usual a working day's/);
    expect(r.field.walk).toBeUndefined();
  });
  it('names the hour counted, not "the last hour", when it is read later', () => {
    // the counts of the hour from 7 to 8 am, read at 8:42
    expect(night(0, 8 * 3600e3).said[0]).toMatch(/ counted 10,242 people from 7 to 8 am, /);
  });
});

describe('finding 2: an hour named by the city\'s clock', () => {
  it('says "from 7 to 8 am", "from 11 pm to midnight", "from midnight to 1 am", "from 11 am to noon" and "from noon to 1 pm"', () => {
    const tz = 'Australia/Melbourne', on = (h: number) => Date.UTC(2026, 11, 7, h) - 11 * 3600e3;
    expect([7, 23, 0, 11, 12, 17].map((h) => hourSpan(on(h), tz))).toEqual(['from 7 to 8 am', 'from 11 pm to midnight', 'from midnight to 1 am', 'from 11 am to noon', 'from noon to 1 pm', 'from 5 to 6 pm']);
  });
});

describe.runIf(CITY.id === 'melbourne')("finding 3: the counters' sentence sets them against that hour of that day of the week, and only beyond what it ordinarily varies by (recorded: 11 pm to midnight on Monday 7 December; the week made up, tests/_week.ts)", () => {
  it('says nothing until the counts table carries a mean by day of the week and a spread by hour of the week', () => {
    expect(night(0, 0, null).said).toEqual([]);
    expect(tables.week).toBeNull();
  });
  it('says it where the count is 15% or more from the mean and beyond twice the spread', () => {
    // 28% fewer: beyond twice a spread of 5% and of 13%, within twice one of 15%
    expect(night(0, 0, madeUpWeek(0.05)).said).toEqual(['76 pedestrian counters counted 10,242 people from 11 pm to midnight, 28% fewer than the usual 14,303 for that hour on a Monday.']);
    expect(night(0, 0, madeUpWeek(0.13)).said).toHaveLength(1);
    expect(night(0, 0, madeUpWeek(0.15)).said).toEqual([]);
  });
  it('says nothing under 15%, however little the hour varies', () => {
    // the same counts against a mean 10% below the recorded hour's
    const m = madeUpWeek(0.001), near: CountsWeek = { mean: (id, mode, wd, h) => { const v = m.mean(id, mode, wd, h); return v === undefined ? v : v * 0.8; }, spread: m.spread };
    expect(night(0, 0, near).said).toEqual([]);
  });
  it('says nothing where a feed of its counters has no spread for the hour', () => {
    const m = madeUpWeek(0.05);
    expect(night(0, 0, { mean: m.mean, spread: () => undefined }).said).toEqual([]);
  });
});

describe("finding 4: the weather's sentence is the weather's, and light steps nowhere", () => {
  const places = { sydney: { lat: -33.8688, lon: 151.2093, timeZone: 'Australia/Sydney' }, melbourne: { lat: -37.8136, lon: 144.9631, timeZone: 'Australia/Melbourne' } };
  /** The walking multipliers at `t` from light alone, no weather. */
  const lightAt = (t: number, place: typeof places.sydney, year: [number, number][]) => { const T = today(t, place, null, null, year); return conditionsNow(tables.P, { hour: T.hour, dark: T.dark, darkShare: T.darkShare }).walk; };
  for (const [city, place] of Object.entries(places)) it(`changes by no more than 10% in five minutes from light alone, through the solstices and the days the clocks change (${city})`, () => {
    for (const date of ['2026-12-22', '2027-06-21', '2026-10-04', '2027-04-04']) {
      const year = darkYear(+date.slice(0, 4), place), t0 = at(date, 0, place.timeZone);
      let prev = lightAt(t0, place, year), worst = 1;
      for (let t = t0 + 5 * 60e3; t <= t0 + 24 * 3600e3; t += 5 * 60e3) {
        const now = lightAt(t, place, year);
        for (const k of ['commute', 'utility', 'recreation'] as const) { const r = (now[k] ?? 1) / (prev[k] ?? 1); worst = Math.max(worst, r, 1 / r); }
        prev = now;
      }
      expect(worst, `${city} ${date}`).toBeLessThanOrEqual(1.1);
    }
  });
  it('says nothing of the weather where the store holds no weather reading, and nothing of a dark hour as light (made up: 7 am on 25 March 2027 in Melbourne, 9:01 pm on 8 December 2026)', () => {
    for (const [date, h] of [['2027-03-25', 7], ['2026-12-08', 21 + 1 / 60], ['2027-06-15', 17.9]] as const) {
      const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, places.melbourne), r = hour.tick(at(date, h, 'Australia/Melbourne'))!;
      expect(store.observations.get('movement:weather'), `${date} ${h}`).toBeUndefined();
      expect(r.walk.why ?? '').not.toMatch(/% of days/);
    }
  });
  it('says fewer only of the purposes the map draws fewer for, sourced to the weather reading (made up: rain at dawn on 8 December 2026 in Sydney, light where the hour is often dark)', () => {
    const said = (h: number, mm: number) => {
      const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, places.sydney), now = at('2026-12-08', h, 'Australia/Sydney');
      store.setEnv({ key: 'weather', value: { tempC: 18, feelsC: 18, precipMmH: mm, gustMps: 3, windMps: 2 }, t: now - 5 * 60e3, source: 'weather-now', basis: 'observed' });
      const r = hour.tick(now)!, o = store.observations.get('movement:weather'); return { r, text: o?.text, sources: o?.sources };
    };
    // 5:55 am, 1 mm an hour: fewer for every purpose (before, commuting and errands were drawn x1.074, more, and it said fewer)
    const a = said(5 + 55 / 60, 1);
    expect([a.r.walk.commute! < 1, a.r.walk.recreation! < 1]).toEqual([true, true]);
    expect(a.text).toBe('The map draws fewer people walking. Rain, 1 mm an hour: 23% fewer for commuting and errands, 42% fewer for leisure.');
    expect(a.sources).toEqual(['weather-now']);
    // 5:30 am, 0.5 mm an hour: the light outweighs the rain for commuting and errands
    const b = said(5.5, 0.5);
    expect([b.r.walk.commute! > 1, b.r.walk.recreation! < 1]).toEqual([true, true]);
    expect(b.text).toBe('The map draws fewer people walking for leisure. Rain, 0.5 mm an hour: 23% fewer for commuting and errands, 42% fewer for leisure.');
  });
});
