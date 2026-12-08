/** The present hour (server/src/movement/, workstream L) against the third round of review, of b459dba on 8 December 2026: a
 *  finding to a describe, each test failing before its mend. "Made up" and "recorded" as in tests/hour-review.test.ts. */
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import type { CityEvent, Entity } from '../shared/model.ts';
import { validateReading } from '../shared/movement/validate.ts';
import { Store } from '../server/src/core/store.ts';
import { Db } from '../server/src/core/db.ts';
import { ArrivalWatch, VEHICLES, type Fix } from '../server/src/movement/arrivals.ts';
import { Stations } from '../server/src/movement/stations.ts';
import { conditionsNow } from '../server/src/movement/conditions.ts';
import { at, darkYear, today } from '../server/src/movement/day.ts';
import { hourSpan, loadTables, PERIOD, PresentHour, readTables, type Tables } from '../server/src/movement/hour.ts';
import { FullnessBook } from '../server/src/movement/fullness.ts';
import type { CountsWeek } from '../server/src/movement/tables.ts';
import { madeUpFullness, madeUpMovement, madeUpWeek, said1 } from './_week.ts';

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
  it('says nothing where the tables carry no week (a counts table without a mean by day of the week and a spread by hour of the week)', () => {
    expect(night(0, 0, null).said).toEqual([]);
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
    // its figures are what the map draws, the light in them (tests/hour-round4.test.ts, the words)
    const pc = (v?: number) => Math.round((1 - (v ?? 1)) * 100);
    expect(a.text).toBe(`The map draws ${pc(a.r.walk.commute)}% fewer people walking for commuting and errands, and ${pc(a.r.walk.recreation)}% fewer for leisure. Rain, 1 mm an hour; lighter than usual at this time of day.`);
    expect(a.sources).toEqual(['weather-now']);
    // 5:30 am, 0.5 mm an hour: the light outweighs the rain for commuting and errands
    const b = said(5.5, 0.5);
    expect([b.r.walk.commute! > 1, b.r.walk.recreation! < 1]).toEqual([true, true]);
    expect(b.text).toBe(`The map draws ${pc(b.r.walk.recreation)}% fewer people walking for leisure. Rain, 0.5 mm an hour; lighter than usual at this time of day.`);
  });
});

describe(`finding 5: what cannot be read costs itself, and a reading that cannot be made is withdrawn at the last one's end (${CITY.name})`, () => {
  const feed = named.feeds.find((f) => f.names.length)!, t0 = at('2026-12-08', 8.5, CITY.timeZone);
  /** Made up: a vehicle of the station's feed a kilometre off and on its way, then stopped there by name. */
  const vehicle = (id: string, stopped: boolean, t: number, label: unknown = ''): Entity => ({ id, kind: named.modes[0], source: feed.adapter, lat: named.lat + (stopped ? 0 : 0.01), lon: named.lon, speed: stopped ? 0 : 8, label, t, basis: 'observed', props: { stop: feed.names[0], status: stopped ? 'STOPPED_AT' : 'IN_TRANSIT_TO' } }) as Entity;
  it('makes the reading, and finds the other vehicles arriving, with a vehicle that has no label among them', () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE), bad = { ...vehicle('made-up:bad', true, t0), label: undefined } as unknown as Entity;
    store.setEntities(feed.adapter, 'all', [vehicle('made-up:1', false, t0 - 60e3), bad]); const a = hour.tick(t0 - 60e3);
    store.setEntities(feed.adapter, 'all', [vehicle('made-up:1', true, t0), bad]); const b = hour.tick(t0 + 1);
    expect(a).not.toBeNull(); expect(b!.pulses.some((p) => p.station === named.id)).toBe(true);
  });

  /** The city's own tables copied, one spoilt; what readTables says, and whether a present hour on them makes its reading. */
  const real = new URL(`../shared/movement/${CITY.id}/`, import.meta.url).pathname, P = new URL('../shared/movement/parameters.json', import.meta.url).pathname;
  const spoilt = (spoil: (stations: any, params: any) => { normal?: unknown } | void) => {
    const root = mkdtempSync(join(tmpdir(), 'hour-values-')), d = join(root, 'shared', CITY.id); mkdirSync(d, { recursive: true });
    for (const f of ['holidays.json', 'school-days.json']) cpSync(join(real, f), join(d, f));
    const st = JSON.parse(readFileSync(join(real, 'stations.json'), 'utf8')), params = JSON.parse(readFileSync(P, 'utf8')), more = spoil(st, params);
    // "1e999" is JSON, and reads as Infinity
    writeFileSync(join(d, 'stations.json'), JSON.stringify(st).replace('"1e999"', '1e999')); writeFileSync(join(root, 'shared', 'parameters.json'), JSON.stringify(params));
    if (more?.normal) writeFileSync(join(d, 'weather-normal.json'), JSON.stringify(more.normal));
    const told: string[] = [], t = readTables(d, (m) => told.push(m));
    let made = true;
    if (t) { const store = new Store(), hour = new PresentHour(store, null, { ...t, drawn: null }, HERE), ground = (t.stations.venues ?? []).find((g) => g.capacity);
      if (ground) store.setEvents('fixtures', 'all', [{ id: 'm', kind: 'sports', source: 'fixtures', title: 'Home v Away', place: ground.name, lat: ground.lat, lon: ground.lon, t: t0, start: t0 + 20 * 60e3, severity: 1 } as CityEvent]);
      store.setEnv({ key: 'weather', value: { tempC: 12, feelsC: 10, precipMmH: 3, gustMps: 6, windMps: 4 }, t: t0 - 60e3, source: 'weather-now', basis: 'observed' });
      store.setEntities(feed.adapter, 'all', [vehicle('made-up:1', false, t0 - 60e3)]); made &&= !!hour.tick(t0 - 60e3);
      store.setEntities(feed.adapter, 'all', [vehicle('made-up:1', true, t0)]); const r = hour.tick(t0 + 1); made &&= !!r && validateReading(r).length === 0; }
    return { t, told, made };
  };
  const normal = (v: number) => Object.fromEntries(['walk', 'ride'].map((m) => [m, Object.fromEntries(['commute', 'utility', 'recreation'].map((r) => [r, new Array(24).fill(v)]))]));
  const first = (st: any) => st.stations.find((s: any) => s.id === named.id);
  const cases: [string, (st: any, params: any) => { normal?: unknown } | void, RegExp][] = [
    ["a station's venues [null]", (st) => { first(st).venues = [null]; }, /stations\.json: 1 station the present hour cannot read, left out$/],
    ["a station's perService of 1e308", (st) => { first(st).perService.weekday[8] = 1e308; }, /stations\.json: 1 station the present hour cannot read, left out$/],
    ["a station's streetShare of -1", (st) => { first(st).streetShare = -1; }, /stations\.json: 1 station the present hour cannot read, left out$/],
    ["a ground's capacity of 1e999 (Infinity once read)", (st) => { st.venues.find((g: any) => g.capacity).capacity = '1e999'; }, /stations\.json: 1 ground the present hour cannot read, left out$/],
    ['weather-normal.json divisors of -1', () => ({ normal: normal(-1) }), /weather-normal\.json holds a divisor of -1 for walking, commute, outside 0\.2 to 5: the weather is set against a dry, mild hour$/],
    ['weather-normal.json divisors of 1e-9', () => ({ normal: normal(1e-9) }), /weather-normal\.json holds a divisor of 1e-9 for walking, commute, outside 0\.2 to 5: /],
  ];
  if (CITY.id === 'sydney') cases.push(['fullness.people.bus with no range', (st) => { st.fullness.people.bus = {}; }, /stations\.json: what the fullness of bus means in people cannot be read, so no such vehicle is set against a usual$/]);
  for (const [name, spoil, said] of cases) it(`goes without what fails, says so once naming the file, and makes its reading: ${name}`, () => {
    const { t, told, made } = spoilt((st, p) => { const r = spoil(st, p); return r; });
    expect(t).not.toBeNull(); expect(made).toBe(true);
    expect(told.filter((m) => said.test(m))).toHaveLength(1);
  });
  it.runIf(CITY.id === 'sydney')("makes its reading, and says a line's fuller sentence, with the sources' names numbers (made up: buses on route 333 at Bondi Beach)", () => {
    const { t } = spoilt((st) => { for (const s of st.sources) s.name = 7; }), store = new Store(), hour = new PresentHour(store, null, { ...t!, drawn: null, feedFullness: madeUpFullness }, HERE);
    const bondi = t!.stations.stations.find((x) => x.id === 'bus:202622')!, at0 = at('2026-12-08', 8.5, CITY.timeZone);
    const bus = (id: string, tt: number, away = false) => ({ id: `tfnsw-buses:${id}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat + (away ? 0.02 : 0), lon: bondi.lon, speed: away ? 8 : 0, label: 'Route 333', t: tt, basis: 'observed', props: { route: '2509_333', occupancy: 'STANDING_ROOM_ONLY' } }) as Entity;
    let made = 0;
    ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'].forEach((id, i) => { const tt = at0 + i * 60e3; store.setEntities('tfnsw-buses', 'all', [bus(id, tt - 30e3, true)]); made += +!!hour.tick(tt - 30e3); store.setEntities('tfnsw-buses', 'all', [bus(id, tt)]); made += +!!hour.tick(tt + 1); });
    expect(made).toBe(16);
    expect(said1(store, 'movement:full:Route-333:')?.text).toBe('Route 333: in the last 20 minutes, 8 of 8 buses reported standing room only; usually 12% do at this hour on a weekday.');
  });
  it('lies dormant on a weather multiplier of -3 in parameters.json, saying so once', () => {
    const { t, told } = spoilt((_, p) => { p.weather.find((w: any) => w.when === 'rain' && typeof w.value === 'number').value = -3; });
    expect(t).toBeNull(); expect(told.filter((m) => /parameters\.json holds a weather multiplier of -3 \(weather\[\d+\], walk rain\), outside 0 to 5: the present hour lies dormant$/.test(m))).toHaveLength(1);
  });

  it('carries when it stops being true, two periods on', () => {
    const r = new PresentHour(new Store(), null, { ...tables, drawn: null }, HERE).tick(t0)!;
    expect(r.until).toBe(t0 + 2 * PERIOD); expect(PERIOD).toBe(15e3); expect(validateReading(r)).toEqual([]);
  });
  it('withdraws the last reading at its end where none can be made since, and serves it again once one can', () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE), env = () => store.envs.get('movement')!.value as any;
    store.setEnv({ key: 'weather', value: { tempC: 12, feelsC: 10, precipMmH: 3, gustMps: 6, windMps: 4 }, t: t0 - 60e3, source: 'weather-now', basis: 'observed' });
    expect(hour.tick(t0)!.walk.why).toMatch(/^rain/);
    const real = (hour as any).read; (hour as any).read = () => { throw new Error('made up: a reading that cannot be made'); };
    const err = console.error; console.error = () => {};
    try {
      expect(hour.tick(t0 + PERIOD)).toBeNull(); expect(env().t).toBe(t0); expect(env().walk.why).toMatch(/^rain/);
      expect(hour.tick(t0 + 2 * PERIOD)).toBeNull();
      expect(env()).toMatchObject({ t: t0 + 2 * PERIOD, until: t0 + 2 * PERIOD, walk: {}, ride: {}, field: {}, pulses: [] }); expect(validateReading(env())).toEqual([]);
    } finally { console.error = err; }
    (hour as any).read = real; expect(hour.tick(t0 + 3 * PERIOD)).not.toBeNull(); expect(env().walk.why).toMatch(/^rain/);
  });
});

describe("finding 6: a sentence about a counted hour is that hour's, about a fixture that fixture's, and about a line that block's", () => {
  /** The sentences history holds whose ids begin so, oldest first: [id, t, text]. */
  const rows = (db: Db, prefix: string) => db.obsBetween(0, 9e15).filter((o: { id: string }) => o.id.startsWith(prefix)).map((o: { id: string; t: number; text: string }) => [o.id, o.t, o.text] as const).sort((a, b) => a[1] - b[1]);
  it.runIf(CITY.id === 'melbourne')('gives each hour counted its own sentence, timed when first said, with its own row in history (recorded: 11 pm on Monday 7 December, moved an hour at a time; the week made up)', () => {
    const s = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/melbourne-2026-12-07-2300.json.gz', import.meta.url))).toString()) as { now: number; up: Entity[] };
    const store = new Store(), db = new Db(':memory:'), hour = new PresentHour(store, db, { ...tables, drawn: null, week: madeUpWeek(0.05) }, HERE);
    for (let i = 0; i < 6; i++) for (const m of [0, 5, 30]) {
      const d = i * 3600e3, up = s.up.map((e) => ({ ...e, t: e.t + d }));
      for (const source of new Set(up.map((e) => e.source))) store.setEntities(source, 'all', up.filter((e) => e.source === source));
      hour.tick(s.now + d + m * 60e3); store.sweep(s.now + d + m * 60e3);
    }
    const h = rows(db, 'movement:counters:walk');
    expect(h.map(([id]) => id)).toEqual(['2026-12-07T23:00', '2026-12-08T00:00', '2026-12-08T01:00', '2026-12-08T02:00', '2026-12-08T03:00', '2026-12-08T04:00'].map((x) => `movement:counters:walk:${x}`));
    expect(h.map(([, t]) => t)).toEqual([0, 1, 2, 3, 4, 5].map((i) => s.now + i * 3600e3));
    expect(h.map(([, , text]) => text.match(/ (from .+?), /)![1])).toEqual(['from 11 pm to midnight', 'from midnight to 1 am', 'from 1 to 2 am', 'from 2 to 3 am', 'from 3 to 4 am', 'from 4 to 5 am']);
    // the feed holds the latest hour's alone, timed when it was first said
    expect([...store.observations.values()].filter((o) => o.id.startsWith('movement:counters')).map((o) => [o.id, o.t])).toEqual([['movement:counters:walk:2026-12-08T04:00', s.now + 5 * 3600e3]]);
  });

  const ground = (tables.stations.venues ?? []).find((g) => g.capacity && tables.stations.stations.some((x) => (x as { venues?: { id: string }[] }).venues?.some((v) => v.id === g.id)));
  it.runIf(!!ground)("gives a fixture's crowd its own sentence and row, apart from the same fixture's a week later (made up: Home v Away at 7:30 pm on two Saturdays)", () => {
    const store = new Store(), db = new Db(':memory:'), hour = new PresentHour(store, db, { ...tables, drawn: null }, HERE);
    for (const date of ['2026-12-12', '2026-12-19']) {
      const start = at(date, 19.5, CITY.timeZone), now = start - 30 * 60e3;
      store.setEvents('fixtures', 'all', [{ id: `m-${date}`, kind: 'sports', source: 'fixtures', title: 'Home v Away', place: ground!.name, lat: ground!.lat, lon: ground!.lon, t: now - 3600e3, start, severity: 1 } as CityEvent]);
      hour.tick(now); hour.tick(now + 60e3); store.sweep(now + 60e3);
    }
    const h = rows(db, 'movement:ground:');
    expect(h.map(([id]) => id.replace(/^.*:(?=\d{4}-)/, ''))).toEqual(['2026-12-12T19:30', '2026-12-19T19:30']);
    expect(h.map(([, t]) => t)).toEqual(['2026-12-12', '2026-12-19'].map((d) => at(d, 19, CITY.timeZone)));
  });

  it.runIf(CITY.id === 'sydney')("gives each block of 20 minutes a line's own fuller sentence and row (made up: buses on route 333 at Bondi Beach, standing room only, from 8:30 and from 8:50 am)", () => {
    const store = new Store(), db = new Db(':memory:'), hour = new PresentHour(store, db, { ...tables, drawn: null, feedFullness: madeUpFullness }, HERE);
    const bondi = tables.stations.stations.find((x) => x.id === 'bus:202622')!;
    const bus = (id: string, t: number, away = false) => ({ id: `tfnsw-buses:${id}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat + (away ? 0.02 : 0), lon: bondi.lon, speed: away ? 8 : 0, label: 'Route 333', t, basis: 'observed', props: { route: '2509_333', occupancy: 'STANDING_ROOM_ONLY' } }) as Entity;
    for (const [from, ids] of [[8.5, ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']], [8 + 50 / 60, ['i', 'j', 'k', 'l', 'm', 'n', 'o', 'p']]] as const) ids.forEach((id, i) => {
      const t = at('2026-12-08', from, CITY.timeZone) + i * 60e3;
      store.setEntities('tfnsw-buses', 'all', [bus(id, t - 30e3, true)]); hour.tick(t - 30e3); store.setEntities('tfnsw-buses', 'all', [bus(id, t)]); hour.tick(t + 1); store.sweep(t + 1);
    });
    const h = rows(db, 'movement:full:Route-333:');
    expect(h.map(([id]) => id)).toEqual(['movement:full:Route-333:2026-12-08T08:20', 'movement:full:Route-333:2026-12-08T08:40']);
    // each first said at the first look in its block that bears it out (the row keeps that time and the words last said): the
    // first at 8:36:30, as the eighth bus is seen on its way; the second at 8:49:30, of the eight from 8:30 and the first from
    // 8:50, and by 8:57 of the eight from 8:50 alone, those from 8:30 more than 20 minutes past
    expect(h.map(([, t, text]) => [t, text.match(/(\d+) of (\d+)/)![0]])).toEqual([[at('2026-12-08', 8.5, CITY.timeZone) + 7 * 60e3 - 30e3, '8 of 8'], [at('2026-12-08', 8 + 50 / 60, CITY.timeZone) - 30e3, '8 of 8']]);
  });
});

describe("finding 7: a ground's sentence is said while, and only while, the reading sends its crowd", () => {
  const ground = (tables.stations.venues ?? []).find((g) => g.capacity && tables.stations.stations.some((x) => (x as { venues?: { id: string }[] }).venues?.some((v) => v.id === g.id)));
  const start = at('2026-12-12', 19.5, CITY.timeZone);
  const fixture = { id: 'm', kind: 'sports', source: 'fixtures', title: 'Home v Away', place: ground?.name, lat: ground?.lat, lon: ground?.lon, t: start - 86400e3, start, severity: 1 } as CityEvent;
  /** Each minute from an hour before the start to 20 minutes after: whether the reading sent the crowd's pulses, and whether
   *  the ground's sentence was said. */
  const minutes = (drawn: Set<string> | null) => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn }, HERE), out: { m: number; sent: boolean; said: boolean }[] = [];
    store.setEvents('fixtures', 'all', [fixture]);
    const put = store.putObservation.bind(store); let said = false; store.putObservation = (o) => { said ||= o.id.startsWith('movement:ground:'); put(o); };
    for (let m = -60; m <= 20; m++) { said = false; const r = hour.tick(start + m * 60e3)!; out.push({ m, sent: r.pulses.some((p) => /^going to /.test(p.why)), said }); }
    return out;
  };
  it.runIf(!!ground)('says it from 45 minutes before the start to 5, the minutes its pulses are in the reading (made up: Home v Away at 7:30 pm; to 19 before the span, tests/hour-round4.test.ts)', () => {
    const l = minutes(null), sent = l.filter((x) => x.sent).map((x) => x.m);
    expect(l.filter((x) => x.said).map((x) => x.m)).toEqual(sent);
    expect([sent[0], sent.at(-1), sent.length]).toEqual([-45, -5, 41]);
  });
  it.runIf(!!ground)('says nothing where the baked city draws none of the stations that serve the ground', () => {
    expect(minutes(new Set(['made-up:nowhere'])).filter((x) => x.said || x.sent)).toEqual([]);
  });
  it.runIf(!!ground)("ends the crowd's words with what it is simulated from, which the panel's foot calls simulated", () => {
    const r = new PresentHour(new Store(), null, { ...tables, drawn: null }, HERE); const store = (r as any).store as Store;
    store.setEvents('fixtures', 'all', [fixture]);
    const why = [...new Set(r.tick(start - 30 * 60e3)!.pulses.map((p) => p.why))];
    expect(why).toEqual([`going to Home v Away at ${ground!.name}, 7:30 pm, from the ground's capacity`]);
  });
});

describe('finding 8: the lesser findings', () => {
  const real = new URL(`../shared/movement/${CITY.id}/`, import.meta.url).pathname, P = new URL('../shared/movement/parameters.json', import.meta.url).pathname, quiet = () => {};
  /** The city's own tables copied into a fresh directory, parameters.json beside them as in shared/movement/. */
  const copy = () => {
    const root = mkdtempSync(join(tmpdir(), 'hour-lesser-')), d = join(root, 'shared', CITY.id); mkdirSync(d, { recursive: true });
    for (const f of ['stations.json', 'holidays.json', 'school-days.json']) cpSync(join(real, f), join(d, f));
    cpSync(P, join(root, 'shared', 'parameters.json')); return d;
  };
  it('says once that stations.json is missing, and lies dormant', () => {
    const d = copy(), told: string[] = []; rmSync(join(d, 'stations.json'));
    expect(readTables(d, (m) => told.push(m))).toBeNull();
    expect(told).toEqual([expect.stringMatching(/stations\.json is missing: the present hour lies dormant$/)]);
  });

  /** A made-up baked city whose meta.json names `movement`, with movement.json written, made a directory, or left out. */
  const baked = (movement: string, file?: string) => {
    const b = mkdtempSync(join(tmpdir(), 'hour-baked-')); writeFileSync(join(b, 'meta.json'), JSON.stringify({ movement }));
    if (file === 'a directory') mkdirSync(join(b, 'movement.json')); else if (file !== undefined) writeFileSync(join(b, 'movement.json'), file);
    return b;
  };
  const cases: [string, string, string | undefined, RegExp][] = [
    ['names it as ""', '', undefined, /names no movement\.json, the typical week the reading differs from: the present hour lies dormant$/],
    ['names a directory', 'movement.json', 'a directory', /movement\.json cannot be read \(EISDIR.*\): the present hour lies dormant$/],
    ['names a file half written', 'movement.json', madeUpMovement.slice(0, 30), /movement\.json cannot be read \(.+\): the present hour lies dormant$/],
    ['names a file the contract does not allow ({})', 'movement.json', '{}', /movement\.json holds \d+ values the contract does not allow \(asof: not a word, …\): the present hour lies dormant$/],
    ['names a file that is not there', 'movement.json', undefined, /hour-baked-\w+\/movement\.json is missing: the present hour lies dormant$/],
  ];
  for (const [name, movement, file, said] of cases) it(`lies dormant where the baked city's meta.json ${name}, saying so once`, () => {
    const told: string[] = [];
    expect(loadTables(undefined, baked(movement, file), (m) => told.push(m))).toBeNull();
    expect(told).toEqual([expect.stringMatching(said)]);
  });
  it('wakes on a typical week the contract allows', () => {
    expect(loadTables(undefined, baked('movement.json', madeUpMovement), quiet)).not.toBeNull();
  });

  it("takes the years holidays.json covers from its dates where it names none, and says so only of a year it does not cover", () => {
    const d = copy(), h = JSON.parse(readFileSync(join(d, 'holidays.json'), 'utf8')); delete h.years; writeFileSync(join(d, 'holidays.json'), JSON.stringify(h));
    const t = readTables(d, quiet)!, told: string[] = [], warn = console.warn; console.warn = (m: unknown) => told.push(String(m));
    try { for (const y of ['2026', '2027', '2031']) new PresentHour(new Store(), null, { ...t, drawn: null }, HERE).tick(at(`${y}-12-08`, 8.5, CITY.timeZone)); } finally { console.warn = warn; }
    expect(t.holidays!.years).toEqual([2026, 2027]);
    expect(told.filter((m) => /holidays\.json covers/.test(m))).toEqual([expect.stringMatching(/holidays\.json covers 2026, 2027: 2031's public holidays are taken as ordinary days$/)]);
  });

  /** Made up: buses on route 333 at Bondi Beach, each seen away and then at the stop a minute apart, reporting `occupancy`;
   *  the line's fuller sentences said. */
  const route333 = (t: Tables, date: string, occupancy = 'STANDING_ROOM_ONLY') => {
    const store = new Store(), hour = new PresentHour(store, null, { ...t, drawn: null, feedFullness: madeUpFullness }, HERE), bondi = t.stations.stations.find((x) => x.id === 'bus:202622')!;
    const bus = (id: string, tt: number, away = false) => ({ id: `tfnsw-buses:${id}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat + (away ? 0.02 : 0), lon: bondi.lon, speed: away ? 8 : 0, label: 'Route 333', t: tt, basis: 'observed', props: { route: '2509_333', occupancy } }) as Entity;
    ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'].forEach((id, i) => { const tt = at(date, 8.5, CITY.timeZone) + i * 60e3; store.setEntities('tfnsw-buses', 'all', [bus(id, tt - 30e3, true)]); hour.tick(tt - 30e3); store.setEntities('tfnsw-buses', 'all', [bus(id, tt)]); hour.tick(tt + 1); });
    return [...store.observations.values()].filter((o) => o.id.startsWith('movement:full:')).map((o) => o.text);
  };
  it.runIf(CITY.id === 'sydney')("says no line's fuller sentence on a public holiday, whose usual is Sunday's (made up: route 333 on Christmas Day, a Friday, and on the Sunday after)", () => {
    expect(route333(tables, '2026-12-25')).toEqual([]);
    expect(route333(tables, '2026-12-27')).toEqual(['Route 333: in the last 20 minutes, 8 of 8 buses reported standing room only; usually 3% do at this hour on a Sunday.']);
  });
  it.runIf(CITY.id === 'sydney')('counts standing room only, the one category it has words for, whatever fuller one the table may give people for (made up: crushed standing room meaning 70 or more on a bus)', () => {
    const st = structuredClone(tables.stations); st.fullness!.people.bus.range[st.fullness!.categories.indexOf('CRUSHED_STANDING_ROOM_ONLY')] = [70, null];
    expect(route333({ ...tables, stations: st }, '2026-12-08', 'CRUSHED_STANDING_ROOM_ONLY')).toEqual([]);
  });

  it("leaves out each cell kept in history that is not a cell, and takes one that is (made up: line L's usual at 8 am on a weekday)", () => {
    const file = { categories: ['MANY', 'FEW', 'STANDING'], people: { bus: { range: [[0, 10], [11, 20], [21, null]] } },
      lines: [{ line: 'L', mode: 'bus', src: 0, weekday: Array.from({ length: 24 }, (_, h) => (h === 8 ? [0.5, 0.3, 0.2] : null)), arrivals: { weekday: Array.from({ length: 24 }, (_, h) => (h === 8 ? 100 : 0)) } }] } as never;
    const k = 'L|weekday|8', now = Date.UTC(2026, 11, 8), usual = (kept?: unknown) => new FullnessBook(file, kept).against('bus', 'L', 'weekday', 8, 'STANDING', now);
    const bad: unknown[] = [{ shares: [1], n: 100, seed: 100 }, { shares: [NaN, 0.5, 0.5], n: 100, seed: 100 }, { shares: [-1, 1, 1], n: 100, seed: 100 }, { shares: ['1', 0, 0], n: 100, seed: 100 },
      { shares: [0, 0, 1], n: -1, seed: 100 }, { shares: [0, 0, 1], n: '100', seed: 100 }, { shares: [0, 0, 1], n: 100 }, { shares: [0, 0, 1], n: 100, seed: 100, first: 'x' }, { n: 100, seed: 100 }, null];
    for (const c of bad) expect(usual([[k, c]]), JSON.stringify(c)).toEqual(usual());
    for (const e of [[7, { shares: [0, 0, 1], n: 200, seed: 100 }], 'L|weekday|8', null]) expect(usual([e]), JSON.stringify(e)).toEqual(usual());
    expect(usual([[k, { shares: [0, 0, 1], n: 200, seed: 100 }]])).not.toEqual(usual());
  });
});

describe('the replays of 8 December: a sentence ends as the one that follows it is first said', () => {
  const feed = (store: Store, prefix: string) => [...store.observations.values()].filter((o) => o.id.startsWith(prefix)).map((o) => o.id);
  it.runIf(CITY.id === 'sydney')("holds one fuller sentence for a line across a change of block, the new block's (made up: eight buses on route 333 at Bondi Beach, standing room only, from 8:30 am; seen on route 616X at 8:40 am in the recording of 7:45)", () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null, feedFullness: madeUpFullness }, HERE), bondi = tables.stations.stations.find((x) => x.id === 'bus:202622')!;
    const bus = (id: string, t: number, away = false) => ({ id: `tfnsw-buses:${id}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat + (away ? 0.02 : 0), lon: bondi.lon, speed: away ? 8 : 0, label: 'Route 333', t, basis: 'observed', props: { route: '2509_333', occupancy: 'STANDING_ROOM_ONLY' } }) as Entity;
    ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'].forEach((id, i) => { const t = at('2026-12-08', 8 + 30 / 60, CITY.timeZone) + i * 60e3; store.setEntities('tfnsw-buses', 'all', [bus(id, t - 30e3, true)]); hour.tick(t - 30e3); store.setEntities('tfnsw-buses', 'all', [bus(id, t)]); hour.tick(t + 1); });
    const block = at('2026-12-08', 8 + 40 / 60, CITY.timeZone);
    hour.tick(block - 10e3); store.sweep(block - 10e3);
    expect(feed(store, 'movement:full:')).toEqual(['movement:full:Route-333:2026-12-08T08:20']);
    hour.tick(block + 5e3); store.sweep(block + 5e3);
    expect(feed(store, 'movement:full:')).toEqual(['movement:full:Route-333:2026-12-08T08:40']);
  });
  it.runIf(CITY.id === 'melbourne')("holds one counters' sentence for a mode as the next hour's counts arrive, the new hour's (recorded: 11 pm on Monday 7 December, then the same counts moved an hour on; the week made up)", () => {
    const s = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/melbourne-2026-12-07-2300.json.gz', import.meta.url))).toString()) as { now: number; up: Entity[] };
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null, week: madeUpWeek(0.05) }, HERE);
    const put = (d: number) => { const up = s.up.map((e) => ({ ...e, t: e.t + d })); for (const source of new Set(up.map((e) => e.source))) store.setEntities(source, 'all', up.filter((e) => e.source === source)); };
    const one = at('2026-12-08', 1, CITY.timeZone);
    put(0); hour.tick(one - 15e3); store.sweep(one - 15e3);
    expect(feed(store, 'movement:counters:walk')).toEqual(['movement:counters:walk:2026-12-07T23:00']);
    put(3600e3); hour.tick(one + 15e3); store.sweep(one + 15e3);
    expect(feed(store, 'movement:counters:walk')).toEqual(['movement:counters:walk:2026-12-08T00:00']);
  });
  it.runIf(CITY.id === 'sydney')("names the kinds of vehicle the field is from most first, however they came (made up: an M1 Metro at Gadigal Station, then three buses on route 333 at Bondi Beach, all reporting a fullness at 8:35 am; the order flipped in the recording of 7:45)", () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE), bondi = tables.stations.stations.find((x) => x.id === 'bus:202622')!;
    const gadigal = tables.stations.stations.find((x) => x.feeds.some((f) => f.adapter === 'tfnsw-metro' && f.names.includes('Gadigal Station')))!;
    const t0 = at('2026-12-08', 8 + 35 / 60, CITY.timeZone);
    const metro = (t: number, stopped: boolean) => ({ id: 'tfnsw-metro:RS001', kind: 'metro', source: 'tfnsw-metro', lat: gadigal.lat + (stopped ? 0 : 0.02), lon: gadigal.lon, speed: stopped ? 0 : 20, label: 'M1', t, basis: 'observed', props: { route: 'M1', stop: 'Gadigal Station', status: stopped ? 'STOPPED_AT' : 'IN_TRANSIT_TO', occupancy: 'STANDING_ROOM_ONLY' } }) as Entity;
    const bus = (id: string, t: number, away = false) => ({ id: `tfnsw-buses:${id}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat + (away ? 0.02 : 0), lon: bondi.lon, speed: away ? 8 : 0, label: 'Route 333', t, basis: 'observed', props: { route: '2509_333', occupancy: 'STANDING_ROOM_ONLY' } }) as Entity;
    store.setEntities('tfnsw-metro', 'all', [metro(t0 - 60e3, false)]); hour.tick(t0 - 60e3); store.setEntities('tfnsw-metro', 'all', [metro(t0 - 30e3, true)]); hour.tick(t0 - 30e3);
    let r: ReturnType<PresentHour['tick']> = null;
    ['a', 'b', 'c'].forEach((id, i) => { const t = t0 + i * 60e3; store.setEntities('tfnsw-buses', 'all', [bus(id, t - 30e3, true)]); hour.tick(t - 30e3); store.setEntities('tfnsw-buses', 'all', [bus(id, t)]); r = hour.tick(t + 1); });
    expect(r!.walk.why).toBe('field from the fullness of 4 bus and Metro arrivals');
  });
});

describe("finding 3, finished: the counters' week read from C's counts table (byWeekday and spread, merged 8 December)", () => {
  const real = new URL(`../shared/movement/${CITY.id}/`, import.meta.url).pathname, P = new URL('../shared/movement/parameters.json', import.meta.url).pathname;
  const counts = JSON.parse(readFileSync(join(real, 'counts.json'), 'utf8'));
  /** The city's own tables copied, counts.json as `edit` leaves it: the tables readTables makes of them, and what it says. */
  const withCounts = (edit: (c: any) => void = () => {}) => {
    const root = mkdtempSync(join(tmpdir(), 'hour-week-')), d = join(root, 'shared', CITY.id); mkdirSync(d, { recursive: true });
    for (const f of ['stations.json', 'holidays.json', 'school-days.json']) cpSync(join(real, f), join(d, f));
    cpSync(P, join(root, 'shared', 'parameters.json'));
    const c = structuredClone(counts); edit(c); writeFileSync(join(d, 'counts.json'), JSON.stringify(c));
    const told: string[] = [], t = readTables(d, (m) => told.push(m)); rmSync(root, { recursive: true, force: true });
    return { week: t!.week, told };
  };
  const site = counts.sites.find((s: any) => s.byWeekday && s.byWeekday.monday[23] !== null && s.saturday?.[23] != null && s.sunday?.[23] != null);
  const feed = counts.sources.find((s: any) => s.spread?.walk);

  it.runIf(CITY.id === 'sydney')('carries none in Sydney, whose counts table has no live counter, and says nothing of it', () => {
    const { week, told } = withCounts();
    expect(week).toBeNull(); expect(told).toEqual([]);
  });
  it.runIf(CITY.id === 'melbourne')("gives each live counter's mean for its day of the week and hour, and each feed's spread for the hour of the week, as the table writes them", () => {
    const w = tables.week!;
    expect(w).toBeTruthy();
    // Sunday 0 to Saturday 6, by the city's clock: Monday to Friday from byWeekday, the weekend its own
    expect([1, 2, 3, 4, 5, 6, 0].map((d) => w.mean(site.id, site.mode, d, 23))).toEqual([...['monday', 'tuesday', 'wednesday', 'thursday', 'friday'].map((k) => site.byWeekday[k][23] ?? undefined), site.saturday[23], site.sunday[23]]);
    expect(w.mean(site.id, site.mode === 'walk' ? 'ride' : 'walk', 1, 23)).toBeUndefined();
    expect(w.mean('made-up:nowhere', 'walk', 1, 23)).toBeUndefined();
    // the spread's rows run Monday to Sunday
    expect([1, 2, 3, 4, 5, 6, 0].map((d) => w.spread(feed.id, 'walk', d, 20))).toEqual(feed.spread.walk.sd.map((r: (number | null)[]) => r[20] ?? undefined));
    expect(w.spread('made-up:nowhere', 'walk', 1, 20)).toBeUndefined();
    // C's line for the page: 8 pm on Fridays, the City's counters, 0.16
    expect(w.spread('com-pedestrian-hourly', 'walk', 5, 20)).toBeCloseTo(0.16, 2);
  });
  it.runIf(CITY.id === 'melbourne')("finds the table's site and spread for every live counter the adapters give, by the ids they give it (recorded: the store at 12:42 am on 8 December)", () => {
    const s = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/melbourne-2026-12-07-2300.json.gz', import.meta.url))).toString()) as { up: Entity[] };
    const w = tables.week!, missing: string[] = [];
    for (const e of s.up) for (const mode of ['walk', 'ride'] as const) {
      const q = (e.props as { quality?: Record<string, unknown> }).quality; if (!q || !Array.isArray(q[mode]) || (q[mode] as unknown[])[1] == null) continue;
      if (w.mean(e.id, mode, 1, 12) === undefined) missing.push(`${e.id} ${mode} mean`);
      if (w.spread(e.source, mode, 1, 12) === undefined) missing.push(`${e.source} ${mode} spread`);
    }
    expect([...new Set(missing)]).toEqual([]);
    // and a counter's mean is its own site's: the City's counter 3 is the table's com-pedestrian-hourly:3
    expect(w.mean('com-pedestrian-past-hour:3', 'walk', 1, 23)).toBe(counts.sites.find((x: any) => x.id === 'com-pedestrian-hourly:3').byWeekday.monday[23]);
  });
  it.runIf(CITY.id === 'melbourne')("leaves out a counter whose means are not means, and a feed's spread that is not one, saying so once each, and keeps the rest", () => {
    const other = counts.sites.find((s: any) => s.byWeekday && s.id !== site.id && s.byWeekday.monday[12] !== null);
    const { week, told } = withCounts((c) => { c.sites.find((s: any) => s.id === site.id).byWeekday.monday[3] = -1; c.sources.find((s: any) => s.id === feed.id).spread.walk.sd[0][5] = 'x'; });
    expect(week!.mean(site.id, site.mode, 1, 23)).toBeUndefined();
    expect(week!.mean(other.id, other.mode, 1, 12)).toBe(other.byWeekday.monday[12]);
    expect(week!.spread(feed.id, 'walk', 2, 20)).toBeUndefined();
    expect(told).toEqual([expect.stringMatching(/counts\.json: 1 counter's means by day of the week cannot be read, left out$/), expect.stringMatching(new RegExp(`counts\\.json: ${feed.id}'s spread for walking cannot be read, left out$`))]);
  });
  it.runIf(CITY.id === 'melbourne')("says nothing of 11 pm on Monday 7 December against the Monday's own mean, and says it of the same counts on a Friday (recorded, and moved four days on)", () => {
    // 67 counters with a Monday mean of 20 or more counted 9,996 against 7,746, 29% more: within twice that hour's spread, 0.355
    expect(night(0, 0, tables.week).said).toEqual([]);
    expect(night(4, 0, tables.week).said).toEqual(['76 pedestrian counters counted 10,242 people from 11 pm to midnight, 62% fewer than the usual 27,073 for that hour on a Friday.']);
  });
  it.runIf(CITY.id === 'melbourne')('carries none where no counter has a mean by day of the week, and says nothing of it', () => {
    const { week, told } = withCounts((c) => { for (const s of c.sites) delete s.byWeekday; });
    expect(week).toBeNull(); expect(told).toEqual([]);
  });
});
