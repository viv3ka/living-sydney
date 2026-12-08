/** The present hour (server/src/movement/, workstream L): the day, the weather's multipliers, the field, fullness, arrivals and
 *  pulses, and the reading they make. Where a test says "recorded", its vehicles or counts are real (tests/fixtures/hour/README.md
 *  says what each fixture was cut from); where it says "made up", the entities are written here in the shapes the adapters give,
 *  because no recording keeps a vehicle's props (stop, status, fullness) and no event source runs in either city. */
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import { toLat, toLon, toX, toZ } from '../shared/geo.ts';
import type { CityEvent, Entity } from '../shared/model.ts';
import { parameters } from '../shared/movement/parameters.ts';
import { ratioOf, trustOf, type CountsFile, type Fullness, type MovementReading } from '../shared/movement/shapes.ts';
import { validateReading } from '../shared/movement/validate.ts';
import { quality } from '../server/src/adapters/roads/_quality.ts';
import { forField } from '../shared/movement/quality.ts';
import { PEDESTRIANS } from '../server/src/adapters/roads/melbourne-sensors.ts';
import type { FrameRow } from '../server/src/core/db.ts';
import { Store } from '../server/src/core/store.ts';
import { ArrivalWatch, fixOfRow, speedSources, type Arrival, type Fix } from '../server/src/movement/arrivals.ts';
import { conditionsNow, normalFrom, RainMemory } from '../server/src/movement/conditions.ts';
import { at, darkShareAt, darkYear, dayOf, local, schoolDay, sunHours, today, type HolidaysFile, type SchoolDaysFile } from '../server/src/movement/day.ts';
import { buildField, counterRatio, densest } from '../server/src/movement/field.ts';
import { FullnessBook, MIN_ARRIVALS, YOUNG } from '../server/src/movement/fullness.ts';
import { PresentHour, readTables, type Tables } from '../server/src/movement/hour.ts';
import { madeUpFullness, madeUpWeek, said1 } from './_week.ts';
import { groundPulses } from '../server/src/movement/pulses.ts';
import { perService, servicesIn, Stations } from '../server/src/movement/stations.ts';

const fx = (f: string) => new URL(`./fixtures/hour/${f}`, import.meta.url);
const P = parameters(JSON.parse(readFileSync(new URL('../shared/movement/parameters.json', import.meta.url), 'utf8')));
const read = <T>(id: string, f: string) => JSON.parse(readFileSync(new URL(`../shared/movement/${id}/${f}`, import.meta.url), 'utf8')) as T;
const SYD = { lat: -33.8688, lon: 151.2093, timeZone: 'Australia/Sydney' }, MEL = { lat: -37.8136, lon: 144.9631, timeZone: 'Australia/Melbourne' };
const HERE = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone };
const tables = existsSync(new URL(`../shared/movement/${CITY.id}/stations.json`, import.meta.url)) ? readTables() : null;

describe('the day', () => {
  const nsw = read<HolidaysFile>('sydney', 'holidays.json'), vic = read<HolidaysFile>('melbourne', 'holidays.json');
  const nswSchool = read<SchoolDaysFile>('sydney', 'school-days.json'), vicSchool = read<SchoolDaysFile>('melbourne', 'school-days.json');
  it('takes a public holiday for a holiday, and a holiday for a Sunday in the tables', () => {
    expect(dayOf('2026-12-25', 5, nsw)).toEqual({ day: 'holiday', holiday: 'Christmas Day' });
    expect(dayOf('2026-11-03', 2, vic).day).toBe('holiday'); // Melbourne Cup, Victoria's only
    expect(dayOf('2026-11-03', 2, nsw).day).toBe('weekday');
    expect(dayOf('2026-08-03', 1, nsw).day).toBe('weekday'); // NSW's Bank Holiday is not a public holiday
    expect(dayOf('2026-12-12', 6, nsw).day).toBe('saturday');
    expect(today(Date.UTC(2026, 11, 24, 23), SYD, nsw, nswSchool, []).kind).toBe('sunday');
  });
  it('has school on a term weekday, and not on a weekend, a holiday or between terms', () => {
    expect(schoolDay('2026-12-08', 2, nsw, nswSchool)).toBe(true);
    expect(schoolDay('2026-12-12', 6, nsw, nswSchool)).toBe(false);
    expect(schoolDay('2026-12-25', 5, nsw, nswSchool)).toBe(false);
    expect(schoolDay('2027-01-12', 2, nsw, nswSchool)).toBe(false);
    expect(schoolDay('2026-07-01', 3, nsw, nswSchool)).toBe(true); // NSW's term 2 runs to 3 July
    expect(schoolDay('2026-07-01', 3, vic, vicSchool)).toBe(false); // Victoria's ended on 26 June
  });
  it('reads the local clock, and finds sunrise and sunset', () => {
    expect(local(Date.UTC(2026, 11, 7, 21, 30), 'Australia/Sydney')).toMatchObject({ date: '2026-12-08', hour: 8.5, weekday: 2 });
    expect(local(at('2026-12-08', 17.25, 'Australia/Melbourne'), 'Australia/Melbourne').hour).toBe(17.25);
    const [rise, set] = sunHours('2026-12-08', SYD);
    // Sydney on 8 December: about 5:37 am and 7:56 pm
    expect(rise).toBeCloseTo(5.62, 1); expect(set).toBeCloseTo(19.95, 1);
    const [wr, ws] = sunHours('2026-06-21', MEL); expect(wr).toBeGreaterThan(7.4); expect(ws).toBeLessThan(17.3);
  });
  it('knows how dark the hour around each time of day is across the year', () => {
    const y = darkYear(2026, MEL);
    expect(darkShareAt(12, y)).toBe(0); expect(darkShareAt(1, y)).toBe(1);
    expect(darkShareAt(18.5, y)).toBeGreaterThan(0.3); expect(darkShareAt(18.5, y)).toBeLessThan(0.6); // 6 to 7 pm is dark in winter only
  });
});

describe('the weather', () => {
  const base = { hour: 14, dark: 0, darkShare: 0 };
  it('is one in a dry mild hour', () => {
    const c = conditionsNow(P, { ...base, weather: { tempC: 22, feelsC: 20, precipMmH: 0, gustMps: 5, windMps: 3 } });
    expect(c.walk).toEqual({}); expect(c.ride).toEqual({});
  });
  it('takes rain by row and by band', () => {
    const c = conditionsNow(P, { ...base, weather: { tempC: 18, feelsC: 20, precipMmH: 3 } });
    expect(c.walk.commute).toBeCloseTo(0.65); expect(c.walk.utility).toBeCloseTo(0.65); expect(c.walk.recreation).toBeCloseTo(0.41);
    expect(c.ride.commute).toBeCloseTo(0.54); expect(c.walk.why).toBe('rain, 3 mm an hour: 35% fewer for commuting and errands, 59% fewer for leisure');
    const light = conditionsNow(P, { ...base, weather: { tempC: 18, feelsC: 20, precipMmH: 0.3 } });
    expect(light.walk.commute).toBeCloseTo(0.93); expect(light.ride.commute).toBeCloseTo(0.79);
  });
  it('takes heat only in dry hours from 10 am to 7 pm, and the hour after rain only when dry now', () => {
    expect(conditionsNow(P, { ...base, weather: { tempC: 30, precipMmH: 0 } }).walk.commute).toBeCloseTo(0.93);
    expect(conditionsNow(P, { ...base, hour: 8, weather: { tempC: 30, precipMmH: 0 } }).walk).toEqual({});
    expect(conditionsNow(P, { ...base, weather: { tempC: 37, precipMmH: 0 } }).walk.commute).toBeCloseTo(0.87); // the fallback
    expect(conditionsNow(P, { ...base, rain2h: 1.2, weather: { tempC: 20, precipMmH: 0 } }).walk.commute).toBeCloseTo(0.91);
    expect(conditionsNow(P, { ...base, rain2h: 1.2, weather: { tempC: 20, precipMmH: 1 } }).walk.commute).toBeCloseTo(0.77);
  });
  it('sets darkness against how often the hour is dark', () => {
    // the hour around 6 pm in Melbourne is 42% dark across the year: a dark one is under its usual, a light one over
    const dark = conditionsNow(P, { hour: 18, dark: 1, darkShare: 0.42, weather: { tempC: 15, precipMmH: 0 } }), light = conditionsNow(P, { hour: 18, dark: 0, darkShare: 0.42, weather: { tempC: 15, precipMmH: 0 } });
    expect(dark.walk.commute).toBeCloseTo(0.62 / (0.42 * 0.62 + 0.58), 2); expect(light.walk.commute).toBeCloseTo(1 / (0.42 * 0.62 + 0.58), 2);
    expect(dark.walk.why).toMatch(/^darker than usual at this time of day: \d+% fewer/); expect(light.walk.why).toMatch(/^lighter than usual at this time of day: \d+% more/);
    // half dark, as at dusk, half way
    expect(conditionsNow(P, { hour: 18, dark: 0.5, darkShare: 0.42, weather: { tempC: 15, precipMmH: 0 } }).walk.commute).toBeCloseTo((0.5 * 0.62 + 0.5) / (0.42 * 0.62 + 0.58), 2);
    // midnight is always dark: nothing to set against
    expect(conditionsNow(P, { hour: 0, dark: 1, darkShare: 1, weather: { tempC: 15, precipMmH: 0 } }).walk).toEqual({});
  });
  it('takes riding wind and apparent temperature', () => {
    const c = conditionsNow(P, { ...base, weather: { tempC: 20, feelsC: 20, precipMmH: 0, windMps: 50 / 3.6 } });
    expect(c.ride.commute).toBeCloseTo(0.84); expect(c.ride.recreation).toBeCloseTo(0.775);
    const cold = conditionsNow(P, { ...base, weather: { tempC: 6, feelsC: 5, precipMmH: 0 } });
    expect(cold.ride.commute).toBeCloseTo(Math.exp(-0.0013 * 225), 2); expect(cold.ride.recreation!).toBeLessThan(cold.ride.commute!);
  });
  it('sets each row against its yearly mean at the clock hour, where the divisors are made', () => {
    // a made-up year: every 2 pm wet at 3 mm an hour on one day in five, dry and mild otherwise
    const year = Array.from({ length: 365 * 24 }, (_, i) => ({ hour: i % 24, weather: { tempC: 20, feelsC: 20, precipMmH: i % 24 === 14 && Math.floor(i / 24) % 5 === 0 ? 3 : 0 } }));
    const n = normalFrom(P, year);
    expect(n.walk.commute[14]).toBeCloseTo(0.8 + 0.2 * 0.65, 3); expect(n.walk.commute[3]).toBe(1);
    const dry = conditionsNow(P, { ...base, weather: { tempC: 20, feelsC: 20, precipMmH: 0 }, normal: n });
    expect(dry.walk.commute).toBeCloseTo(1 / 0.93, 2); // a dry 2 pm is over the year's mean 2 pm
    expect(conditionsNow(P, { ...base, hour: 3, weather: { tempC: 20, feelsC: 20, precipMmH: 0 }, normal: n }).walk).toEqual({});
  });
  it('remembers the last two hours of rain', () => {
    const m = new RainMemory(), t0 = Date.UTC(2026, 11, 8);
    for (let t = t0; t <= t0 + 2 * 3600e3; t += 60e3) m.add(t, t < t0 + 3600e3 ? 1 : 0);
    expect(m.last2h(t0 + 2 * 3600e3)).toBeCloseTo(1, 1);
    expect(new RainMemory().last2h(t0)).toBeUndefined();
  });
});

describe('the field', () => {
  it('spreads points over cells, trusts them less with distance, and lets counters win', () => {
    const f = buildField([
      { x: 0, z: 0, ratio: 2, trust: 1, reach: 300, from: 1 },
      { x: 3000, z: 0, ratio: 0.5, trust: 1, reach: 300, from: 2 },
      { x: 100, z: 0, ratio: 0.25, trust: 1, reach: 300, from: 2 },
    ])!;
    const R = Buffer.from(f.ratio, 'base64'), T = Buffer.from(f.trust, 'base64'), F = Buffer.from(f.from, 'base64');
    expect(R.length).toBe(f.w * f.h); expect(T.length).toBe(f.w * f.h);
    const cell = (x: number, z: number) => Math.floor((z - f.z0) / f.cell) * f.w + Math.floor((x - f.x0) / f.cell);
    expect(F[cell(0, 0)]).toBe(1); expect(ratioOf(R[cell(0, 0)])).toBeCloseTo(2, 0); expect(trustOf(T[cell(0, 0)])).toBeGreaterThan(0.6); // the cell's middle is 177 m from the point
    expect(F[cell(3000, 0)]).toBe(2); expect(trustOf(T[cell(3000, 0)])).toBeLessThanOrEqual(0.4); expect(ratioOf(R[cell(3000, 0)])).toBeCloseTo(0.5, 1);
    expect(F[cell(1500, 0)]).toBe(0); expect(T[cell(1500, 0)]).toBe(0); expect(R[cell(1500, 0)]).toBe(128);
    expect(buildField([])).toBeUndefined();
  });
  it('keeps to the densest 10 km, leaving a far counter out', () => {
    const near = Array.from({ length: 20 }, (_, i) => ({ x: i * 100, z: 0, ratio: 1.2, trust: 1, reach: 300, from: 1 as const })), far = { x: 40_000, z: 15_000, ratio: 0.5, trust: 1, reach: 300, from: 1 as const };
    const { kept, left } = densest([...near, far]); expect(kept.length).toBe(20); expect(left).toEqual([far]);
    const f = buildField(kept)!; expect(f.w * f.h).toBeLessThan(200);
  });
  it('shrinks a quiet counter toward one', () => {
    expect(counterRatio(3, 1)).toBeCloseTo(13 / 11); expect(counterRatio(600, 300)).toBeCloseTo(610 / 310);
  });
});

describe('fullness', () => {
  const file = (arrivals?: number): Fullness => ({
    categories: ['EMPTY', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY', 'CRUSHED_STANDING_ROOM_ONLY', 'FULL', 'NOT_ACCEPTING_PASSENGERS'],
    people: { bus: { range: [null, [0, 23], [24, 46], [47, null], null, null, null], src: 0 }, suburban: { range: [null, null, null, null, null, null, null], src: 0 } },
    lines: [{ line: '2509_333', mode: 'bus', weekday: Array.from({ length: 24 }, (_, h) => (h === 8 ? [0, 0.55, 0.33, 0.12, 0, 0, 0] : null)), saturday: [], sunday: [], reports: 74917, src: 0, ...(arrivals ? { arrivals: { weekday: Array.from({ length: 24 }, (_, h) => (h === 8 ? arrivals : null)), saturday: [], sunday: [] } } : {}) } as never],
  });
  const now = Date.UTC(2026, 11, 8);
  it('sets a report against the line usual, in people the provider defines', () => {
    const b = new FullnessBook(file(120)), a = b.against('bus', '2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now)!;
    // 47 or more aboard, against 0.55 × 11.5 + 0.33 × 35 + 0.12 × 47 people
    expect(a.ratio).toBeCloseTo(47 / (0.55 * 11.5 + 0.33 * 35 + 0.12 * 47), 2); expect(a.asFull).toBeCloseTo(0.12); expect(a.n).toBe(120);
    expect(b.against('bus', '2509_333', 'weekday', 8, 'MANY_SEATS_AVAILABLE', now)!.ratio).toBeLessThan(1);
  });
  it('says nothing under 40 arrivals, nor for categories with no meaning in people', () => {
    const b = new FullnessBook(file());
    expect(b.against('bus', '2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now)).toBeUndefined();
    for (let i = 0; i < MIN_ARRIVALS; i++) b.observe('2509_333', 'weekday', 8, 'FEW_SEATS_AVAILABLE', now);
    expect(b.against('bus', '2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now)).toBeDefined();
    expect(b.peopleOf('suburban', 'STANDING_ROOM_ONLY')).toBeUndefined();
    expect(b.against('suburban', '2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now)).toBeUndefined();
  });
  it('gives a line with no seed no usual until its first report is four weeks old', () => {
    const b = new FullnessBook(file());
    b.observe('T1', 'weekday', 8, 'FEW_SEATS_AVAILABLE', now);
    expect(b.usual('T1', 'weekday', 8, now + 7 * 86400e3)).toBeUndefined();
    expect(b.usual('T1', 'weekday', 8, now + YOUNG)).toBeDefined();
    expect(b.kept().map(([k]) => k)).toEqual(['T1|weekday|8']);
  });
});

/** Run the watch over a recorded fixture: arrivals by station name. */
function replay(file: string, S: Stations): { arrivals: Arrival[]; by: Map<string, Arrival[]>; frames: { t: number; rows: FrameRow[] }[] } {
  const frames: { t: number; rows: FrameRow[] }[] = JSON.parse(gunzipSync(readFileSync(fx(file))).toString()), sp = speedSources(frames), w = new ArrivalWatch(S), arrivals: Arrival[] = [];
  for (const f of frames) arrivals.push(...w.observe(f.t, f.rows.map((r) => fixOfRow(r, sp))));
  const by = new Map<string, Arrival[]>(); for (const a of arrivals) { const n = S.byId.get(a.station)!.station.name; (by.get(n) ?? by.set(n, []).get(n)!).push(a); }
  return { arrivals, by, frames };
}
const usualIn = (S: Stations, name: string, minutes: number) => (servicesIn([...S.byId.values()].find((p) => p.station.name === name)!.station, 'weekday', 8) ?? 0) * (minutes / 60);

describe.runIf(CITY.id === 'sydney' && tables)('arrivals in Sydney (recorded: 15 minutes from 8 am on 7 December 2026 within 2.5 km of Town Hall)', () => {
  const S = new Stations(tables!.stations), { by } = replay('sydney-rail-0800.json.gz', S);
  it('finds trains coming to rest from their places alone, about as often as the timetable has them where they run through', () => {
    for (const name of ['Town Hall Station', 'Wynyard Station', 'Central Station', 'Redfern Station']) {
      const trains = by.get(name)!.filter((a) => a.how === 'hold'), u = usualIn(S, name, 15);
      expect(trains.length / u, name).toBeGreaterThan(0.6); expect(trains.length / u, name).toBeLessThan(1.3);
    }
  });
  it('finds Metro and light rail at rest by their speed', () => {
    expect(by.get('Barangaroo Station')!.every((a) => a.how === 'speed' && a.fix.kind === 'metro')).toBe(true);
    expect(by.get('Barangaroo Station')!.length / usualIn(S, 'Barangaroo Station', 15)).toBeGreaterThan(0.6);
    expect(by.get('Chinatown Light Rail')!.length).toBeGreaterThan(4);
  });
});

describe.runIf(CITY.id === 'sydney' && tables)('trains where Sydney Trains gives them a new id (recorded: the hours from 8 am and 5 pm on 7 December 2026, within 4 km of Central, Bondi Junction and Cronulla)', () => {
  const S = new Stations(tables!.stations);
  for (const [file, hour] of [['sydney-trains-ends-0800.json.gz', 8], ['sydney-trains-ends-1700.json.gz', 17]] as const) {
    const { by } = replay(file, S), u = (name: string) => servicesIn([...S.byId.values()].find((p) => p.station.name === name && p.modes.has('suburban'))!.station, 'weekday', hour)!;
    it(`finds Central's arrivals as the timetable has them, a train that runs in under one id and stands under the next counted once (from ${hour})`, () => {
      // a train's id ends at Central, most often as it comes in, and the next trip's id is first seen at the platform: that
      // new id is the train arriving, unless the old one was seen to arrive (before the review of b459dba, 0.60 and 0.59)
      const r = by.get('Central Station')!.length / u('Central Station');
      expect(r).toBeGreaterThan(0.85); expect(r).toBeLessThanOrEqual(1);
    });
    it(`finds trains arriving at the ends of the line at Bondi Junction and Cronulla (from ${hour})`, () => {
      for (const name of ['Bondi Junction Station', 'Cronulla Station']) expect(by.get(name)?.length ?? 0, name).toBeGreaterThan(0);
    });
  }
});

describe.runIf(CITY.id === 'melbourne' && tables)('arrivals in Melbourne (recorded: 15 minutes from 8 am on 7 December 2026 within 2 km of Flinders Street)', () => {
  const S = new Stations(tables!.stations), { by } = replay('melbourne-rail-tram-0800.json.gz', S);
  it('finds trains by their held places and by the stations their places pass', () => {
    const fs = by.get('Flinders Street Station')!; expect(fs.length).toBeGreaterThan(25);
    expect(fs.some((a) => a.how === 'hold')).toBe(true); expect(fs.some((a) => a.how === 'pass')).toBe(true);
  });
  it('finds trams passing the Collins Street stops about as often as the timetable has them', () => {
    for (const name of ['Southern Cross Station/Collins St (stop 1)', 'Melbourne Town Hall/Collins St (stop 6)', 'Elizabeth St/Collins St (stop 5)']) {
      const r = by.get(name)!.length / usualIn(S, name, 15); expect(r, name).toBeGreaterThan(0.6); expect(r, name).toBeLessThan(1.4);
    }
  });
});

/** A made-up vehicle in the shape tfnsw-vehicles.ts or tv-vehicles.ts gives. */
const vehicle = (o: Partial<Fix> & { id: string; kind: string; source: string; lat: number; lon: number; label: string }, t: number, props: Record<string, unknown> = {}): Entity =>
  ({ id: o.id, kind: o.kind, source: o.source, lat: o.lat, lon: o.lon, speed: o.speed, label: o.label, t, basis: 'observed', props }) as Entity;

describe('arrivals from made-up vehicles', () => {
  const st = { id: 'X', kind: 'station', name: 'Here Station', modes: ['suburban', 'metro'], feeds: [{ adapter: 'tfnsw-metro', ids: ['1'], names: ['Here Station'] }, { adapter: 'tv-gtfsr-metro-train', ids: ['2'], names: ['Here Station'] }], lat: toLat(0), lon: toLon(0), nodes: [],
    alight: { weekday: [], saturday: [], sunday: [], src: 0, basis: 'spread' }, perService: { weekday: Array(24).fill(100), saturday: [], sunday: [], src: 0, basis: 'spread' } };
  const S = new Stations({ asof: '', sources: [], stations: [st as never] });
  const fix = (x: number, z: number, more: Partial<Fix> = {}): Fix => ({ id: 'tv-gtfsr-metro-train:1', kind: 'suburban', source: 'tv-gtfsr-metro-train', lat: toLat(z), lon: toLon(x), label: 'Frankston', ...more });
  it('takes STOPPED_AT with a stop name S carries, and counts a name it does not', () => {
    const w = new ArrivalWatch(S);
    // first seen on its way (a vehicle first seen at rest came there unseen: tests/hour-review.test.ts, finding 9)
    expect(w.observe(-15e3, [{ ...fix(3000, 0), id: 'tfnsw-metro:1', kind: 'metro', source: 'tfnsw-metro', status: 'IN_TRANSIT_TO', stop: 'Here Station', speed: 10, label: 'M1' }])).toEqual([]);
    expect(w.observe(0, [{ ...fix(500, 0), id: 'tfnsw-metro:1', kind: 'metro', source: 'tfnsw-metro', status: 'STOPPED_AT', stop: 'Here Station', speed: 0, label: 'M1' }])[0]).toMatchObject({ station: 'X', how: 'status' });
    w.observe(15e3, [{ ...fix(500, 0), id: 'tfnsw-metro:2', kind: 'metro', source: 'tfnsw-metro', status: 'STOPPED_AT', stop: 'Nowhere Station', speed: 0, label: 'M1' }]);
    expect([...w.unmatched]).toEqual([['tfnsw-metro|Nowhere Station', 1]]);
  });
  it.runIf(CITY.id === 'sydney' && !!tables)("takes a light rail stop that gives its railway station's name as the nearest light rail stop (made up, as the live feed was seen on 8 December 2026)", () => {
    const S = new Stations(tables!.stations), th = tables!.stations.stations.find((s) => s.name === 'Town Hall Light Rail')!, w = new ArrivalWatch(S);
    w.observe(-30e3, [{ id: 'tfnsw-lightrail:1', kind: 'lightrail', source: 'tfnsw-lightrail', lat: th.lat + 0.01, lon: th.lon, speed: 6, label: 'L2', status: 'IN_TRANSIT_TO', stop: 'Town Hall Station' }]);
    const a = w.observe(0, [{ id: 'tfnsw-lightrail:1', kind: 'lightrail', source: 'tfnsw-lightrail', lat: th.lat, lon: th.lon, speed: 3, label: 'L2', status: 'STOPPED_AT', stop: 'Town Hall Station' }]);
    expect(a).toMatchObject([{ station: th.id, how: 'status' }]); expect(w.unmatched.size).toBe(0);
  });
  it('takes a train holding its place for two reports, and not one running through between them', () => {
    const w = new ArrivalWatch(S), got: Arrival[] = [];
    // a stopping train: reports every 30 s, two of them at the platform
    for (const [t, x] of [[0, -900], [30e3, -300], [45e3, -300], [60e3, 20], [75e3, 20], [90e3, 20], [105e3, 20], [120e3, 400]] as const) got.push(...w.observe(t, [fix(x, 0)]));
    expect(got.map((a) => a.how)).toEqual(['hold']);
    // an express: 30 s from 400 m before to 400 m after, 27 m a second
    const e = new ArrivalWatch(S), ex: Arrival[] = [];
    for (const [t, x] of [[0, -1200], [30e3, -400], [45e3, -400], [60e3, 400], [75e3, 400], [90e3, 1200]] as const) ex.push(...e.observe(t, [{ ...fix(x, 0), id: 'tv-gtfsr-metro-train:2' }]));
    expect(ex).toEqual([]);
    // a slow one whose reports straddle the station: passed it, inferred
    const p = new ArrivalWatch(S), pa: Arrival[] = [];
    for (const [t, x] of [[0, -150], [30e3, -150], [45e3, 150], [60e3, 150]] as const) pa.push(...p.observe(t, [{ ...fix(x, 0), id: 'tv-gtfsr-metro-train:3' }]));
    expect(pa.map((a) => a.how)).toEqual(['pass']);
  });
});

/** Store + present hour for a test: the city's tables with what the test changes. */
function present(t: Partial<Tables> = {}) {
  const store = new Store(); return { store, hour: new PresentHour(store, null, { ...tables!, drawn: null, ...t }, HERE) };
}
/** Viveka's rules for the site's words (docs/ACTIVE_TRAVEL_PLAN.md, 8 December 2026), over every string the reading writes:
 *  no disclaimer after a statement, no "no X has Y" or "nothing does X", no needless "own"; and a pulse, an estimate, states no
 *  number of people. */
const UNSAID = /not counted|not a count|no count|nothing|\bno \w+ (?:has|have|is|are|does|do)\b|\bown\b|a simulation|rather than|not tickets|\(a correlation\)|shown as/i;
const plain = (r: MovementReading, store?: Store) => {
  for (const p of r.pulses) { expect(p.why, p.why).not.toMatch(UNSAID); expect(p.why, p.why).not.toMatch(/\d[\d,.]* (?:people|person)\b/); }
  for (const w of [r.walk.why, r.ride.why]) if (w) expect(w, w).not.toMatch(UNSAID);
  for (const o of store?.observations.values() ?? []) if (o.id.startsWith('movement:')) expect(o.text, o.text).not.toMatch(UNSAID);
};

describe.runIf(CITY.id === 'melbourne' && tables)('the reading in Melbourne: the field from counters alone (recorded: the City of Melbourne\'s counts on 25 September 2026)', () => {
  const lines = readFileSync(fx('com-pedestrian-hourly-2026-09-25.csv'), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','));
  const counts = read<CountsFile>('melbourne', 'counts.json'), sites = new Map(counts.sites.map((s) => [s.id, s]));
  /** the counters' entities for the hour from `hour`, timed as the adapter times them, at the hour's end */
  const counters = (hour: number, now: number, feed?: { st: { state: 'impaired'; run: number; since: number } }) => lines.filter((r) => +r[2] === hour).flatMap((r) => {
    const s = sites.get(`com-pedestrian-hourly:${r[0]}`), u = s?.sunday?.[hour]; if (!s || u == null || s.days[2] < 6) return [];
    return [{ id: `com-pedestrian-past-hour:${r[0]}`, kind: 'sensor', source: PEDESTRIANS.id, basis: 'observed', label: s.name, lat: s.lat, lon: s.lon, t: now - (now - at('2026-09-25', hour + 1, MEL.timeZone)) % 86400e3,
      props: { quality: quality(feed ? { state: 'impaired', run: 3, since: feed.st.since } : { state: 'counted', run: 0 }, { id: PEDESTRIANS.id, name: PEDESTRIANS.name, ...(feed ?? {}) }, now, { walk: [+r[5], u] }) } } as Entity];
  });
  it('bends the field where the counters counted more than usual, and says it is from counters alone', () => {
    // the counts of the Friday before the AFL Grand Final, the parade through the city in the morning, set two days later on
    // a Sunday against Sunday's usual (on the holiday itself the counters stay out: tests/hour-review.test.ts, finding 4)
    // made up: the week the counts table will carry (tests/_week.ts), with a spread of 5% at every hour
    const { store, hour } = present({ week: madeUpWeek(0.05) }), now = at('2026-09-27', 10.25, MEL.timeZone), list = counters(9, now);
    store.setEntities(PEDESTRIANS.id, 'all', list);
    const r = hour.tick(now)!, f = r.field.walk!;
    expect(validateReading(r)).toEqual([]);
    expect(r.day).toBe('sunday'); expect(r.field.ride).toBeUndefined();
    expect(new Set(Buffer.from(f.from, 'base64'))).toEqual(new Set([0, 1]));
    const mall = list.find((e) => /Bourke Street Mall/.test(e.label))!, R = Buffer.from(f.ratio, 'base64');
    expect(ratioOf(R[Math.floor((toZ(mall.lat) - f.z0) / f.cell) * f.w + Math.floor((toX(mall.lon) - f.x0) / f.cell)])).toBeGreaterThan(1.2);
    expect(r.walk.why).toMatch(/^field from \d+ counters$/);
    const said = said1(store, 'movement:counters:walk:')!;
    expect(said.certainty).toBe('observed'); expect(said.text).toMatch(/^\d+ pedestrian counters counted [\d,]+ people from 9 to 10 am, \d+% more than the usual [\d,]+ for that hour on a Sunday\.$/);
    plain(r, store);
  });
  it('takes only the counters forField trusts, and names a feed that has stepped down with since when', () => {
    // the standing is given, not judged from hours; which counters keep trust while their feed is down is quality.ts's to say
    // (workstream Q, whose judgement is being mended), so the test asks forField rather than holding a copy of its rule
    const since = Date.UTC(2026, 10, 18, 3), { store, hour } = present(), now = at('2026-11-25', 10.25, MEL.timeZone);
    store.setEntities(PEDESTRIANS.id, 'all', counters(9, now, { st: { state: 'impaired', run: 3, since } }));
    const r = hour.tick(now)!, trusted = forField(store.entities.values()).counters.filter((c) => c.trust && c.count !== null && c.usual !== null);
    expect(!!r.field.walk).toBe(trusted.length > 0);
    expect(r.walk.why).toMatch(/(?:^|; )the City of Melbourne's pedestrian counters impaired since 2 pm on 18 November$/);
    expect(store.observations.get(`movement:down:${PEDESTRIANS.id}`)!.text).toBe("The City of Melbourne's pedestrian counters impaired since 2 pm on 18 November.");
    plain(r, store);
  });
});

describe.runIf(CITY.id === 'sydney' && tables)("the usual fullness on S's table: each seed weighs its cell's arrivals (the provider's week of 23 to 29 November 2026)", () => {
  const F = tables!.stations.fullness!, now = Date.UTC(2026, 11, 8), DAYS = ['weekday', 'saturday', 'sunday'] as const;
  it('seeds every filled cell with its arrivals, and sets a report against no line and hour under 40', () => {
    const b = new FullnessBook(F); let filled = 0, under = 0, against = 0;
    for (const l of F.lines) for (const day of DAYS) for (let h = 0; h < 24; h++) {
      const n = l.arrivals![day][h]; if (n == null) continue;
      filled++; expect(b.usual(l.line, day, h, now)!.seed).toBe(n);
      const a = b.against(l.mode, l.line, day, h, 'STANDING_ROOM_ONLY', now);
      if (n < MIN_ARRIVALS) { under++; expect(a, `${l.line} ${day} ${h}`).toBeUndefined(); } else if (a) against++;
    }
    // S's hand-over: 2,717 of 23,450 filled cells, 11.6%, rest on fewer than 40
    expect(under / filled).toBeGreaterThan(0.1); expect(under / filled).toBeLessThan(0.13); expect(against).toBeGreaterThan(filled * 0.8);
  });
  it('keeps the route ids of one route number apart, adding no arrivals across them', () => {
    const ids = new Map<string, string[]>(); for (const l of F.lines) { const k = l.line.replace(/^\d+_/, ''); ids.set(k, [...(ids.get(k) ?? []), l.line]); }
    const [a, b2] = [...ids.values()].find((v) => v.length > 1 && F.lines.find((l) => l.line === v[0])!.arrivals!.weekday[8] != null)!;
    const b = new FullnessBook(F), seed = F.lines.find((l) => l.line === b2)!.arrivals!.weekday[8]!;
    for (let i = 0; i < 30; i++) b.observe(a, 'weekday', 8, 'STANDING_ROOM_ONLY', now);
    expect(b.usual(b2, 'weekday', 8, now)!.n).toBe(seed); expect(b.usual(a, 'weekday', 8, now)!.n).toBe(F.lines.find((l) => l.line === a)!.arrivals!.weekday[8]! + 30);
  });
});

describe.runIf(CITY.id === 'sydney' && tables)('the reading in Sydney: the field from vehicles alone (made up: buses at Bondi Beach in the shape tfnsw-vehicles.ts gives, on the usual of S\'s table)', () => {
  const bondi = tables!.stations.stations.find((s) => s.id === 'bus:202622')!;
  /** A bus seen on its way, half a minute before it stands at the stop: one arrival (a bus first seen at rest came unseen). */
  const call = (store: Store, hour: PresentHour, e: Entity, t: number) => {
    store.setEntities('tfnsw-buses', 'all', [{ ...e, lat: e.lat + 0.02, speed: 8, t: t - 30e3 }]); hour.tick(t - 30e3);
    store.setEntities('tfnsw-buses', 'all', [e]); return hour.tick(t + 1)!;
  };
  it('sets a standing-room bus against its line, draws its crowd fuller, and lays its fullness round the stop', () => {
    const { store, hour } = present({ feedFullness: madeUpFullness }), t0 = at('2026-12-08', 8.5, SYD.timeZone);
    // the seed weighs the 3,184 arrivals behind 333's weekday 8 am in S's table
    expect(hour.book.usual('2509_333', 'weekday', 8, t0)!.seed).toBe(tables!.stations.fullness!.lines.find((l) => l.line === '2509_333')!.arrivals!.weekday[8]);
    const bus = (n: number, occupancy: string, t: number) => vehicle({ id: `tfnsw-buses:${n}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat, lon: bondi.lon, speed: 0, label: 'Route 333' }, t, { route: '2509_333', occupancy, status: undefined });
    let r: MovementReading | null = null;
    for (let i = 0; i < 8; i++) { r = call(store, hour, bus(i, 'STANDING_ROOM_ONLY', t0 + i * 60e3), t0 + i * 60e3); store.setEntities('tfnsw-buses', 'all', []); hour.tick(t0 + i * 60e3 + 30e3); }
    r = hour.last!;
    expect(validateReading(r)).toEqual([]);
    const p = r.pulses.find((p) => p.station === 'bus:202622')!;
    // about twice the usual: 47 against 23.6, each standing report one arrival against the seed's 3,184
    expect(p.full).toBeGreaterThan(1.95); expect(p.full).toBeLessThanOrEqual(2.01);
    expect(p.n).toBeCloseTo(perService(bondi, 'weekday', 8)! * p.full!, 1);
    expect(p.why).toMatch(/^off the \d+:\d\d [ap]m route 333 bus at Bondi Beach, which reported standing room only$/);
    expect(new Set(Buffer.from(r.field.walk!.from, 'base64'))).toEqual(new Set([0, 2]));
    expect(trustOf(Math.max(...Buffer.from(r.field.walk!.trust, 'base64')))).toBeLessThanOrEqual(0.4);
    expect(r.walk.why).toMatch(/^field from the fullness of \d+ bus arrivals?$/);
    expect(said1(store, 'movement:full:Route-333:')?.text).toBe('Route 333: in the last 20 minutes, 8 of 8 buses reported standing room only; usually 12% do at this hour on a weekday.');
    plain(r, store);
  });
  it('sets no report against a line and hour under 40 arrivals (the 380 at 5 am on a Saturday, 33 in S\'s table) until live reports bring it to 40', () => {
    const { store, hour } = present(), t0 = at('2026-12-12', 5.25, SYD.timeZone), seed = tables!.stations.fullness!.lines.find((l) => l.line === '2509_380')!.arrivals!.saturday[5]!;
    expect(seed).toBeLessThan(MIN_ARRIVALS);
    const fuller: boolean[] = [];
    for (let i = 0; i <= MIN_ARRIVALS - seed; i++) {
      const t = t0 + i * 60e3;
      const p = call(store, hour, vehicle({ id: `tfnsw-buses:${i}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat, lon: bondi.lon, speed: 0, label: 'Route 380' }, t, { route: '2509_380', occupancy: 'STANDING_ROOM_ONLY' }), t).pulses.filter((p) => p.station === 'bus:202622').at(-1)!;
      fuller.push(p.full !== undefined); expect(p.why).toMatch(/, which reported standing room only$/); store.setEntities('tfnsw-buses', 'all', []); hour.tick(t + 30e3);
    }
    // every report under 40 arrivals is set against no usual (its words give the report all the same); the one that finds 40
    // behind the usual is
    expect(fuller).toEqual([...Array(MIN_ARRIVALS - seed).fill(false), true]);
    plain(hour.last!, store);
  });
  it('gives a bus that reports no fullness its usual crowd, and no fullness', () => {
    const { store, hour } = present(), t = at('2026-12-08', 8.5, SYD.timeZone);
    const r = call(store, hour, vehicle({ id: 'tfnsw-buses:9', kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat, lon: bondi.lon, speed: 0, label: 'Route 333' }, t, { route: '2509_333' }), t), p = r.pulses.find((p) => p.station === 'bus:202622')!;
    expect(p.full).toBeUndefined(); expect(p.n).toBe(Math.round(perService(bondi, 'weekday', 8)! * 100) / 100); expect(r.field.walk).toBeUndefined(); expect(r.walk.why ?? '').not.toMatch(/field/);
    expect(p.why).toMatch(/^off the \d+:\d\d [ap]m route 333 bus at Bondi Beach$/);
  });
});

describe.runIf(!!tables)(`a ground's crowd in ${CITY.name} (made up: a fixture, since no event source runs here)`, () => {
  const g = (tables!.stations.venues ?? []).find((v) => v.capacity), none = (tables!.stations.venues ?? []).find((v) => v.capacity === null);
  const event = (v: { name: string; lat: number; lon: number }, start: number): CityEvent => ({ id: 'e1', kind: 'sports', source: 'test', title: 'A made-up match', lat: v.lat, lon: v.lon, place: v.name, t: start - 86400e3, start, severity: 1, basis: 'scheduled', props: {} });
  it.runIf(!!g)('is the ground capacity shared among its stations, and says it is a simulation', () => {
    const now = Date.UTC(2026, 11, 8, 8), ps = groundPulses(tables!.stations, [event(g!, now + 30 * 60e3)], now, CITY.timeZone, (lat, lon) => [toX(lon), toZ(lat)]);
    expect(ps.length).toBeGreaterThan(0);
    expect(ps.reduce((a, p) => a + p.pulse.n, 0)).toBeCloseTo(g!.capacity!, -1);
    for (const { pulse: p, fixture } of ps) { expect(fixture).toMatch(/^A made-up match at .+, \d+:\d\d [ap]m$/); expect(p.why).toBe(`going to ${fixture}, from the ground's capacity`); }
    expect(groundPulses(tables!.stations, [event(g!, now + 3 * 3600e3)], now, CITY.timeZone, (lat, lon) => [toX(lon), toZ(lat)])).toEqual([]);
    // through the present hour: the pulses, and a sentence marked inferred that says what the crowd is
    const { store, hour } = present(); store.events.set('e1', event(g!, now + 30 * 60e3));
    const r = hour.tick(now)!; expect(validateReading(r)).toEqual([]); expect(r.pulses.filter((p) => /capacity/.test(p.why)).length).toBe(ps.length);
    const said = [...store.observations.values()].find((o) => o.id.startsWith('movement:ground:'))!;
    expect(said.certainty).toBe('inferred'); expect(said.text).toMatch(/^A made-up match at .+, \d+:\d\d [ap]m: crowds simulated from the ground's capacity, arriving at (?:the station|\d+ stations) nearby\.$/);
    plain(r, store);
  });
  it.runIf(!!none)('is nothing at a ground with no capacity', () => {
    const now = Date.UTC(2026, 11, 8, 8);
    expect(groundPulses(tables!.stations, [event(none!, now + 30 * 60e3)], now, CITY.timeZone, (lat, lon) => [toX(lon), toZ(lat)])).toEqual([]);
  });
});

describe.runIf(!!tables)(`the reading in ${CITY.name} from a recorded quarter hour of rail${CITY.id === 'melbourne' ? ' and trams' : ''}`, () => {
  it('keeps the contract, sends pulses oldest first with the newest two at each station, and calls none a count', () => {
    const file = CITY.id === 'sydney' ? 'sydney-rail-0800.json.gz' : 'melbourne-rail-tram-0800.json.gz';
    const frames: { t: number; rows: FrameRow[] }[] = JSON.parse(gunzipSync(readFileSync(fx(file))).toString()), sp = speedSources(frames), { store, hour } = present(), placed = new Map<string, [number, number, number]>();
    for (const f of frames) {
      store.setEntities('replay', 'all', f.rows.map((r) => { const p = placed.get(r[0]); if (!p || p[0] !== r[2] || p[1] !== r[3]) placed.set(r[0], [r[2], r[3], f.t]); const src = r[0].split(':')[0];
        return { id: r[0], kind: r[1], source: src, lat: r[2], lon: r[3], speed: sp.has(src) ? r[6] : undefined, label: r[7], t: placed.get(r[0])![2], basis: 'observed', props: {} } as Entity; }));
      const r = hour.tick(f.t)!; expect(validateReading(r)).toEqual([]);
    }
    const r = hour.last!;
    expect(r.pulses.length).toBeGreaterThan(10);
    expect(r.pulses.map((p) => p.t)).toEqual([...r.pulses.map((p) => p.t)].sort((a, b) => a - b));
    const per = new Map<string, number>(); for (const p of r.pulses) per.set(p.station, (per.get(p.station) ?? 0) + 1);
    expect(Math.max(...per.values())).toBeLessThanOrEqual(2);
    expect(r.pulses.every((p) => p.t < 1e11 && p.full === undefined)).toBe(true);
    plain(r, store);
    for (const p of r.pulses) expect(p.why).toMatch(/^off the (?:\d+:\d\d [ap]m )?.+ (?:train|Metro|light rail|tram|bus|ferry) at .+/);
    if (CITY.id === 'melbourne') expect(r.pulses.some((p) => /, about \d+:\d\d [ap]m$/.test(p.why))).toBe(true);
    expect(store.envs.get('movement')?.value).toBe(r);
  });
});

describe.runIf(CITY.id === 'melbourne')("the sentences of a real hour: Melbourne's counters and weather at 12:42 am on 8 December (docs/active-travel/sentences.html)", () => {
  const s = JSON.parse(gunzipSync(readFileSync(fx('melbourne-2026-12-07-2300.json.gz'))).toString()) as { now: number; up: Entity[]; env: { key: string; value: unknown; t: number }[] };
  const run = (t: Tables) => {
    const store = new Store(), hour = new PresentHour(store, null, t);
    for (const source of new Set(s.up.map((e) => e.source))) store.setEntities(source, 'all', s.up.filter((e) => e.source === source));
    for (const e of s.env) store.setEnv({ ...e, source: 'weather-now', basis: 'observed' });
    return { r: hour.tick(s.now)!, said: [...store.observations.values()].filter((o) => o.id.startsWith('movement:')) };
  };
  const { r, said } = run(tables!);
  it("says that the count lines' feed is impaired, and nothing of the counters' count until the counts table carries its week", () => {
    expect(said.map((o) => [o.certainty, o.text])).toEqual([['observed', "The City of Melbourne's count lines impaired since 2 pm on 18 November."]]);
  });
  it('says what the pedestrian counters counted in the hour from 11 pm on Monday 7 December, given a week (made up: a weekday\'s mean for a Monday\'s, a spread of 5%)', () => {
    expect(run({ ...tables!, week: madeUpWeek(0.05) }).said.map((o) => [o.certainty, o.text])).toEqual([
      ['observed', '76 pedestrian counters counted 10,242 people from 11 pm to midnight, 28% fewer than the usual 14,303 for that hour on a Monday.'],
      ['observed', "The City of Melbourne's count lines impaired since 2 pm on 18 November."],
    ]);
  });
  it('gives each mode its why: the field from the counters, those beyond 10 km, the feed stepped down, and a cool night for riding', () => {
    expect(r.walk.why).toBe("field from 98 counters; 2 counters beyond 10 km left out; the City of Melbourne's count lines impaired since 2 pm on 18 November");
    expect(r.ride.why).toBe("feels like 13 °C: 6% fewer for commuting and errands, 10% fewer for leisure; the City of Melbourne's count lines impaired since 2 pm on 18 November");
  });
});
