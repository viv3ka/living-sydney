/** The present hour (server/src/movement/, workstream L) against the review of 8 December 2026, a finding to a describe: each
 *  test failed before its mend. Where a test says "made up", its entities, files or events are written here in the shapes the
 *  adapters and the bake give; where it says "recorded", they are real (tests/fixtures/hour/README.md). */
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import { toX, toZ } from '../shared/geo.ts';
import type { CityEvent, Entity } from '../shared/model.ts';
import type { MovementReading, Station } from '../shared/movement/shapes.ts';
import { forField } from '../shared/movement/quality.ts';
import { validateReading } from '../shared/movement/validate.ts';
import { countsTable, quality, tableUsual } from '../server/src/adapters/roads/_quality.ts';
import { PEDESTRIANS } from '../server/src/adapters/roads/melbourne-sensors.ts';
import { Db, type FrameRow } from '../server/src/core/db.ts';
import { Store } from '../server/src/core/store.ts';
import { ArrivalWatch, fixOfRow, speedSources, VEHICLES, type Arrival } from '../server/src/movement/arrivals.ts';
import { RainMemory } from '../server/src/movement/conditions.ts';
import { FullnessBook } from '../server/src/movement/fullness.ts';
import { groundPulses, vehiclePulse } from '../server/src/movement/pulses.ts';
import { perService, servicesIn, Stations, type StationMore } from '../server/src/movement/stations.ts';
import { at, sunHours } from '../server/src/movement/day.ts';
import { HISTORY_EVERY, loadTables, PresentHour, readTables, type Tables } from '../server/src/movement/hour.ts';
import { madeUpMovement, madeUpWeek, said1 } from './_week.ts';

const tables = readTables()!;
const HERE = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone };
const quiet = () => {};
/** A made-up baked city: its meta.json and the files it names, in a fresh directory. */
function baked(meta: object | null, files: Record<string, string> = {}) {
  const d = mkdtempSync(join(tmpdir(), 'hour-baked-'));
  if (meta) writeFileSync(join(d, 'meta.json'), JSON.stringify(meta));
  for (const [f, v] of Object.entries(files)) writeFileSync(join(d, f), v);
  return d;
}

/** A station the feeds name, with what one vehicle usually sets down there at 8 am on a weekday: a vehicle of its feed can be
 *  made to stop there by name. */
const named = tables.stations.stations.find((s) => s.feeds.some((f) => f.names.length) && VEHICLES.has(s.modes[0]) && (s.perService?.weekday?.[8] ?? 0) > 0)!;
/** A made-up vehicle of that station's feed: first seen a kilometre off and moving, then stopped at the station by name, as
 *  tfnsw-vehicles.ts or tv-vehicles.ts give a status and a stop. */
function stopAt(s: Station, store: Store, hour: PresentHour, t: number, id = 'made-up:1') {
  const f = s.feeds.find((f) => f.names.length)!, v = (lat: number, status: string, at: number): Entity =>
    ({ id, kind: s.modes[0], source: f.adapter, lat, lon: s.lon, speed: status === 'STOPPED_AT' ? 0 : 8, label: '', t: at, basis: 'observed', props: { stop: f.names[0], status } }) as Entity;
  store.setEntities(f.adapter, 'all', [v(s.lat + 0.01, 'IN_TRANSIT_TO', t - 60e3)]); hour.tick(t - 60e3);
  store.setEntities(f.adapter, 'all', [v(s.lat, 'STOPPED_AT', t)]); return hour.tick(t + 1)!;
}
const present = (t: Partial<Tables> = {}) => { const store = new Store(); return { store, hour: new PresentHour(store, null, { ...tables, drawn: null, ...t }, HERE) }; };

describe('finding 1: the reading lies dormant unless the baked city names its typical week', () => {
  it("makes no tables where the baked city's meta.json names no movement.json, as neither pinned city's does", () => {
    const told: string[] = [], say = (m: string) => told.push(m);
    expect(loadTables(undefined, baked(null), say)).toBeNull();
    // the pinned cities' meta.json: tiles and the frame, and since N's merge the stations, but no movement
    expect(loadTables(undefined, baked({ tile: 500, tiles: {}, stations: 'stations.json' }, { 'stations.json': '[]' }), say)).toBeNull();
    // named, but not there
    expect(loadTables(undefined, baked({ movement: 'movement.json' }), say)).toBeNull();
    expect(told[0]).toMatch(/^there is no baked city \(.+meta\.json\): the present hour lies dormant$/);
    expect(told.slice(1)).toEqual([expect.stringMatching(/^the baked city's meta\.json \(.+\) names no movement\.json, the typical week the reading differs from: the present hour lies dormant$/), expect.stringMatching(/hour-baked-\w+\/movement\.json is missing: the present hour lies dormant$/)]);
  });
  it('carries no pulses where the baked city names movement and not stations', () => {
    const t = loadTables(undefined, baked({ movement: 'movement.json' }, { 'movement.json': madeUpMovement }), quiet)!;
    expect(t.drawn).toEqual(new Set());
    const { store, hour } = present({ drawn: t.drawn }), r = stopAt(named, store, hour, at('2026-12-08', 8.5, CITY.timeZone));
    expect(r.pulses).toEqual([]);
  });
  it('sends pulses only to the stations the baked city has nodes for, where it names both', () => {
    const t = loadTables(undefined, baked({ movement: 'movement.json', stations: 'stations.json' }, { 'movement.json': madeUpMovement, 'stations.json': JSON.stringify([{ id: named.id, nodes: [1, 2] }, { id: 'elsewhere', nodes: [] }]) }), quiet)!;
    expect(t.drawn).toEqual(new Set([named.id]));
    const t0 = at('2026-12-08', 8.5, CITY.timeZone);
    { const { store, hour } = present({ drawn: t.drawn }); expect(stopAt(named, store, hour, t0).pulses.map((p) => p.station)).toEqual([named.id]); }
    { const { store, hour } = present({ drawn: new Set(['elsewhere']) }); expect(stopAt(named, store, hour, t0).pulses).toEqual([]); }
  });
});

describe('finding 2: no table, cut short, empty or of another shape, stops the server', () => {
  // made up: the city's own tables copied, then one spoilt; and a kv as the history might hold it after a bad write
  const real = new URL(`../shared/movement/${CITY.id}/`, import.meta.url).pathname, shared = new URL('../shared/movement/parameters.json', import.meta.url).pathname;
  const cases: [string, (d: string, b: string) => void, RegExp | null, 'dormant' | 'reads', Record<string, unknown>?][] = [
    ['the baked stations.json cut short', (_, b) => writeFileSync(join(b, 'stations.json'), '[{"id":"a","nodes":[1,2'), /city-baked\/stations\.json cannot be read .*: the reading carries no pulses$/, 'reads'],
    ['the baked stations.json empty', (_, b) => writeFileSync(join(b, 'stations.json'), ''), /city-baked\/stations\.json cannot be read .*: the reading carries no pulses$/, 'reads'],
    ['the baked stations.json [null]', (_, b) => writeFileSync(join(b, 'stations.json'), '[null]'), /city-baked\/stations\.json: 1 of its entries are not a station's nodes, left out$/, 'reads'],
    ['the baked stations.json {}', (_, b) => writeFileSync(join(b, 'stations.json'), '{}'), /city-baked\/stations\.json is not in the shape the present hour reads: the reading carries no pulses$/, 'reads'],
    ['the baked stations.json [] (the bake placed none)', (_, b) => writeFileSync(join(b, 'stations.json'), '[]'), null, 'reads'],
    ['holidays.json cut short', (d) => writeFileSync(join(d, 'holidays.json'), '{"dates":{'), /holidays\.json cannot be read .*: every day is taken by its weekday, with no public holidays$/, 'reads'],
    ['holidays.json {}', (d) => writeFileSync(join(d, 'holidays.json'), '{}'), /holidays\.json is not in the shape the present hour reads: every day is taken by its weekday, with no public holidays$/, 'reads'],
    ['school-days.json {}', (d) => writeFileSync(join(d, 'school-days.json'), '{}'), /school-days\.json is not in the shape the present hour reads: no day is taken for a school day$/, 'reads'],
    ['holidays.json and school-days.json missing', (d) => { rmSync(join(d, 'holidays.json')); rmSync(join(d, 'school-days.json')); }, /(?:holidays|school-days)\.json is missing: /, 'reads'],
    ['parameters.json missing', (d) => rmSync(join(d, '..', 'parameters.json')), /parameters\.json is missing: the present hour lies dormant$/, 'dormant'],
    ['parameters.json {}', (d) => writeFileSync(join(d, '..', 'parameters.json'), '{}'), /parameters\.json is not in the shape the present hour reads: the present hour lies dormant$/, 'dormant'],
    ['stations.json {}', (d) => writeFileSync(join(d, 'stations.json'), '{}'), /stations\.json is not in the shape the present hour reads: the present hour lies dormant$/, 'dormant'],
    ['stations.json cut short', (d) => writeFileSync(join(d, 'stations.json'), '{"stations":[{"id":'), /stations\.json cannot be read .*: the present hour lies dormant$/, 'dormant'],
    ['stations.json with a null station', (d) => { const f = JSON.parse(readFileSync(join(d, 'stations.json'), 'utf8')); f.stations.push(null); f.fullness?.lines.push({ line: 7 }); writeFileSync(join(d, 'stations.json'), JSON.stringify(f)); }, /stations\.json: 1 (?:station|line of the usual fullness) the present hour cannot read, left out$/, 'reads'],
    ['weather-normal.json cut short', (d) => writeFileSync(join(d, 'weather-normal.json'), '{"walk":'), /weather-normal\.json cannot be read .*: the weather is set against a dry, mild hour$/, 'reads'],
    ['weather-normal.json {}', (d) => writeFileSync(join(d, 'weather-normal.json'), '{}'), /weather-normal\.json is not in the shape the present hour reads: the weather is set against a dry, mild hour$/, 'reads'],
    ['the kv movement:fullness an object', () => {}, null, 'reads', { 'movement:fullness': { a: 1 }, 'movement:rain': [] }],
    ['the kv movement:fullness with a null cell', () => {}, null, 'reads', { 'movement:fullness': [['x|weekday|8', null], 'y'], 'movement:rain': 'x' }],
    ['the kv movement:rain with nulls', () => {}, null, 'reads', { 'movement:fullness': [], 'movement:rain': [null, { t: 1, mmh: 2 }] }],
  ];
  for (const [name, spoil, said, end, kv] of cases) it(`starts and ticks with ${name}, ${end === 'dormant' ? 'lying dormant' : 'going without it'}${said ? ', and says so once naming the file' : ''}`, () => {
    const root = mkdtempSync(join(tmpdir(), 'hour-tables-')), d = join(root, 'shared', CITY.id), b = join(root, 'city-baked');
    mkdirSync(d, { recursive: true }); mkdirSync(b);
    for (const f of ['stations.json', 'holidays.json', 'school-days.json']) cpSync(join(real, f), join(d, f));
    cpSync(shared, join(root, 'shared', 'parameters.json'));
    writeFileSync(join(b, 'meta.json'), JSON.stringify({ movement: 'movement.json', stations: 'stations.json' })); writeFileSync(join(b, 'movement.json'), madeUpMovement);
    writeFileSync(join(b, 'stations.json'), JSON.stringify([{ id: named.id, nodes: [1] }]));
    spoil(d, b);
    const told: string[] = [], t = loadTables(d, b, (m) => told.push(m));
    if (said) { expect(told.length, told.join(' | ')).toBeGreaterThan(0); for (const m of told) expect(m).toMatch(said); } else expect(told).toEqual([]);
    if (end === 'dormant') { expect(t).toBeNull(); return; }
    const db = { kvGet: (k: string) => kv?.[k], kvSet() {}, writeObs() {} } as never, store = new Store(), hour = new PresentHour(store, db, t!, HERE);
    const t0 = at('2026-12-08', 8.5, CITY.timeZone); for (let i = 0; i < 3; i++) expect(hour.tick(t0 + i * 15e3)).not.toBeNull();
  });
  it('says a reading that fails once, and sends none, rather than throwing at every tick', () => {
    const { store, hour } = present(), errors: string[] = [], was = console.error;
    console.error = (m: string) => errors.push(m);
    try {
      store.setEnv({ key: 'weather', value: { get precipMmH(): number { throw new Error('a getter that throws'); } }, t: Date.now(), source: 'weather-now', basis: 'observed' });
      for (let i = 0; i < 4; i++) expect(hour.tick(Date.now() + i * 15e3)).toBeNull();
    } finally { console.error = was; }
    expect(errors.length).toBe(1); expect(errors[0]).toMatch(/^movement: the reading failed and is not sent: Error: a getter that throws/);
  });
});

describe('finding 3: the reading goes to history once a five-minute block, without its pulses', () => {
  // made up: two other env readings that change every minute, and the reading with a pulse in it, over twelve minutes
  const run = (db: Db, withHour: boolean) => {
    const store = new Store(), hour = withHour ? new PresentHour(store, db, { ...tables, drawn: null }, HERE) : null, seen = new Map<string, string>();
    const t0 = at('2026-12-08', 8 + 3 / 60, CITY.timeZone), live: MovementReading[] = [];
    if (hour) stopAt(named, store, hour, t0 - 30e3);
    for (let i = 0; i < 12; i++) {
      const t = t0 + i * 60e3;
      store.setEnv({ key: 'weather', value: { tempC: 20 + i / 10 }, t: t - 7e3, source: 'weather-now', basis: 'observed' });
      store.setEnv({ key: 'tide', value: { m: 1 + i / 100 }, t: t - 11e3, source: 'tide', basis: 'estimated' });
      if (hour) { for (let k = 0; k < 4; k++) hour.tick(t + k * 15e3); live.push(store.envs.get('movement')!.value as MovementReading); }
      else store.setEnv({ key: 'movement', value: { pulses: [{ station: 'x', t: 1, n: 1, why: 'w' }] }, t, source: 'movement', basis: 'estimated' });
      db.writeEvents(store, seen);
    }
    return { rows: db.db.prepare('select key, t, body from env order by key, t').all() as { key: string; t: number; body: string }[], live };
  };
  it('writes one row of the reading in each five-minute block it ran in, with no pulses, where the live reading carried them', () => {
    const { rows, live } = run(new Db(':memory:'), true), mine = rows.filter((r) => r.key === 'movement');
    expect(live.some((r) => r.pulses.length > 0)).toBe(true);
    expect(mine.map((r) => Math.floor(r.t / HISTORY_EVERY))).toEqual([...new Set(mine.map((r) => Math.floor(r.t / HISTORY_EVERY)))]);
    expect(mine.length).toBe(new Set(live.map((r) => Math.floor(r.t / HISTORY_EVERY))).size);
    for (const r of mine) { const e = JSON.parse(r.body); expect(e.value.pulses).toEqual([]); expect(validateReading(e.value)).toEqual([]); }
  });
  it("writes every other env reading's rows as before: each reading whole, each minute", () => {
    const a = run(new Db(':memory:'), true).rows.filter((r) => r.key !== 'movement'), b = run(new Db(':memory:'), false).rows.filter((r) => r.key !== 'movement');
    expect(a).toEqual(b); expect(a.length).toBe(24);
    for (const r of a) expect(JSON.parse(r.body)).toMatchObject({ key: r.key, t: r.t, source: expect.any(String), basis: expect.any(String) });
  });
  it('writes a reading whose maker asks nothing of history as before, whole each minute', () => {
    const rows = run(new Db(':memory:'), false).rows.filter((r) => r.key === 'movement');
    expect(rows.length).toBe(12); for (const r of rows) expect(JSON.parse(r.body).value.pulses.length).toBe(1);
  });
});

describe.runIf(CITY.id === 'melbourne')("finding 4: on a public holiday the counters' usual is a working day's, so they stay out (recorded: the City of Melbourne's counts at 9 am on 25 September 2026, Grand Final Friday)", () => {
  // as the live adapter gives each counter: its count and the usual tableUsual takes, by the weekday, holidays unknown, timed
  // at the end of the hour counted
  const lines = readFileSync(new URL('./fixtures/hour/com-pedestrian-hourly-2026-09-25.csv', import.meta.url), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','));
  const sites = countsTable(), counters = (date: string, now: number) => lines.filter((r) => +r[2] === 9).flatMap((r) => {
    const s = sites.get(`com-pedestrian-hourly:${r[0]}`), u = tableUsual(s, at(date, 9, CITY.timeZone)); if (!s || u == null) return [];
    return [{ id: `com-pedestrian-past-hour:${r[0]}`, kind: 'sensor', source: PEDESTRIANS.id, basis: 'observed', label: s.name, lat: s.lat, lon: s.lon, t: at(date, 10, CITY.timeZone),
      props: { quality: quality({ state: 'counted', run: 0 }, { id: PEDESTRIANS.id, name: PEDESTRIANS.name }, now, { walk: [+r[5], u] }) } } as Entity];
  });
  it('draws no field from them and says nothing of them against a usual, and says once that they are left out', () => {
    const { store, hour } = present(), now = at('2026-09-25', 10.25, CITY.timeZone), list = counters('2026-09-25', now);
    store.setEntities(PEDESTRIANS.id, 'all', list);
    const r = hour.tick(now)!;
    expect(r.day).toBe('holiday'); expect(r.field.walk).toBeUndefined();
    expect([...store.observations.keys()].filter((k) => k.startsWith('movement:counters'))).toEqual([]);
    const n = forField(store.entities.values()).counters.filter((c) => c.trust && c.count !== null && c.usual !== null).length;
    expect(n).toBeGreaterThan(50); expect(r.walk.why).toBe(`${n} counters left out, their hour counted a public holiday's and their usual a working day's`);
  });
  it('sets the same counts against the usual they carry on any other day, and names that day in the sentence', () => {
    // on an ordinary Friday, against the weekday's: 44,820 against 41,200, within 15%, so a field and no sentence
    { const { store, hour } = present(), now = at('2026-10-02', 10.25, CITY.timeZone); store.setEntities(PEDESTRIANS.id, 'all', counters('2026-10-02', now));
      const r = hour.tick(now)!; expect(r.day).toBe('weekday'); expect(r.field.walk).toBeDefined(); expect(said1(store, 'movement:counters:walk:')).toBeUndefined(); }
    // on a Sunday, against Sunday's (made up: the week the counts table will carry, tests/_week.ts)
    const { store, hour } = present({ week: madeUpWeek(0.05) }), now = at('2026-09-27', 10.25, CITY.timeZone); store.setEntities(PEDESTRIANS.id, 'all', counters('2026-09-27', now));
    const r = hour.tick(now)!, cs = forField(store.entities.values()).counters.filter((c) => c.trust && c.count !== null && c.usual !== null && c.usual >= 20);
    const usual = cs.reduce((a, c) => a + c.usual!, 0);
    expect(r.day).toBe('sunday'); expect(r.field.walk).toBeDefined();
    expect(said1(store, 'movement:counters:walk:')!.text).toMatch(new RegExp(` than the usual ${Math.round(usual).toLocaleString('en-AU')} for that hour on a Sunday\\.$`));
  });
});

describe.runIf(CITY.id === 'sydney')("finding 5: a line's fuller sentence counts each vehicle once and says the number it counts (made up: buses on route 333 at Bondi Beach, in the shape tfnsw-vehicles.ts gives, on S's table as merged)", () => {
  const bondi = tables.stations.stations.find((s) => s.id === 'bus:202622')!, t0 = at('2026-12-08', 8.5, CITY.timeZone);
  const bus = (id: string, occupancy: string, t: number, away = false): Entity => ({ id: `tfnsw-buses:${id}`, kind: 'bus', source: 'tfnsw-buses', lat: bondi.lat + (away ? 0.02 : 0), lon: bondi.lon, speed: away ? 8 : 0, label: 'Route 333', t, basis: 'observed', props: { route: '2509_333', occupancy } }) as Entity;
  /** Each bus seen away and moving, then at the stop: one arrival each, a minute apart. */
  const run = (calls: [string, string][]) => {
    const { store, hour } = present();
    calls.forEach(([id, occ], i) => { const t = t0 + i * 60e3; store.setEntities('tfnsw-buses', 'all', [bus(id, occ, t - 30e3, true)]); hour.tick(t - 30e3); store.setEntities('tfnsw-buses', 'all', [bus(id, occ, t)]); hour.tick(t + 1); });
    store.setEntities('tfnsw-buses', 'all', []); hour.tick(t0 + calls.length * 60e3);
    return said1(store, 'movement:full:Route-333:');
  };
  const share = tables.stations.fullness?.lines.find((l) => l.line === '2509_333')?.weekday[8]?.[3] ?? 0;
  it('says eight of eight where eight standing-room buses called, with the share the provider gives, set side by side', () => {
    const said = run(Array.from({ length: 8 }, (_, i) => [String(i), 'STANDING_ROOM_ONLY']))!;
    expect(said.text).toBe(`Route 333: in the last 20 minutes, 8 of 8 buses reported standing room only; Transport for NSW's model has ${Math.round(share * 100)}% at this hour on a weekday.`);
    expect(said.certainty).toBe('correlation');
  });
  it('counts only the category it names, and says nothing of fewer than eight buses, or of a share less than 30 points above the model\'s', () => {
    const of = (standing: number, n: number) => run(Array.from({ length: n }, (_, i) => [String(i), i < standing ? 'STANDING_ROOM_ONLY' : 'FEW_SEATS_AVAILABLE']));
    expect(of(5, 7)).toBeUndefined();
    expect(share).toBeCloseTo(0.12, 2);
    // 3 of 8 is 38%, 26 points above the model's 12%; 4 of 8 is 50%, 38 above
    expect(of(3, 8)).toBeUndefined();
    expect(of(4, 8)!.text).toMatch(/^Route 333: in the last 20 minutes, 4 of 8 buses reported standing room only; /);
  });
  it('counts a bus that calls again once, by its latest report', () => {
    expect(run([['a', 'STANDING_ROOM_ONLY'], ['a', 'STANDING_ROOM_ONLY'], ['a', 'STANDING_ROOM_ONLY'], ['b', 'STANDING_ROOM_ONLY']])).toBeUndefined();
    expect(run([['a', 'STANDING_ROOM_ONLY'], ['b', 'STANDING_ROOM_ONLY'], ['a', 'MANY_SEATS_AVAILABLE'], ['c', 'STANDING_ROOM_ONLY']])).toBeUndefined();
  });
  it("keeps the seed's weight: a morning of standing-room reports barely moves a usual of 3,184 arrivals", () => {
    const b = new FullnessBook(tables.stations.fullness), now = Date.UTC(2026, 11, 8), at0 = b.against('bus', '2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now)!;
    for (let i = 0; i < 60; i++) b.observe('2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now);
    const after = b.against('bus', '2509_333', 'weekday', 8, 'STANDING_ROOM_ONLY', now)!;
    expect(at0.n).toBe(3184); expect(after.n).toBe(3244); expect(after.ratio / at0.ratio).toBeGreaterThan(0.97);
  });
});

describe('finding 6: a weather feed that has fallen silent is not the present', () => {
  const rainy = (t: number) => ({ key: 'weather', value: { tempC: 19, feelsC: 18, precipMmH: 3, gustMps: 6, windMps: 4 }, t, source: 'weather-now', basis: 'observed' as const });
  it('reads weather last given 20 hours ago as no weather: no multiplier, no rain, no sentence', () => {
    const { store, hour } = present(), now = at('2026-12-08', 10, CITY.timeZone);
    store.setEnv(rainy(at('2026-12-07', 14, CITY.timeZone)));
    const r = hour.tick(now)!;
    expect(r.walk).toEqual({}); expect(r.ride).toEqual({});
    expect([...store.observations.keys()].filter((k) => /weather|rain/.test(k))).toEqual([]);
  });
  it('reads weather given half an hour ago, as weather-now gives an observation, as the present', () => {
    const { store, hour } = present(), now = at('2026-12-08', 10, CITY.timeZone);
    store.setEnv(rainy(now - 30 * 60e3));
    expect(hour.tick(now)!.walk.commute).toBeLessThan(1);
  });
  it('knows no two hours of rain across a stop: ten minutes of rain at 4 mm an hour, then 100 minutes with no sample', () => {
    const m = new RainMemory(), stop = at('2026-12-08', 13, CITY.timeZone), start = stop + 100 * 60e3;
    for (let t = stop - 2.4 * 3600e3; t <= stop; t += 60e3) m.add(t, t > stop - 10 * 60e3 ? 4 : 0);
    const back = RainMemory.from(JSON.parse(JSON.stringify(m))); back.add(start, 0);
    expect(back.last2h(start)).toBeUndefined();
    // and once two hours of samples follow the stop, what fell in them
    for (let t = start + 60e3; t <= start + 2 * 3600e3; t += 60e3) back.add(t, t < start + 30 * 60e3 ? 2 : 0);
    expect(back.last2h(start + 2 * 3600e3)).toBeCloseTo(1, 1);
  });
});

describe.runIf(CITY.id === 'melbourne')("finding 7: the field's why counts what it is from after the 10 km cut (recorded: the City of Melbourne's counts at 9 am on 25 September 2026, set on a Sunday; made up: three counters in Casey)", () => {
  const lines = readFileSync(new URL('./fixtures/hour/com-pedestrian-hourly-2026-09-25.csv', import.meta.url), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','));
  it('says the counters it kept, and the far ones once', () => {
    const sites = countsTable(), now = at('2026-09-27', 10.25, CITY.timeZone);
    const list = lines.filter((r) => +r[2] === 9).flatMap((r) => {
      const s = sites.get(`com-pedestrian-hourly:${r[0]}`), u = tableUsual(s, now - 75 * 60e3); if (!s || u == null) return [];
      return [{ id: `com-pedestrian-past-hour:${r[0]}`, kind: 'sensor', source: PEDESTRIANS.id, basis: 'observed', label: s.name, lat: s.lat, lon: s.lon, t: now - 15 * 60e3,
        props: { quality: quality({ state: 'counted', run: 0 }, { id: PEDESTRIANS.id, name: PEDESTRIANS.name }, now, { walk: [+r[5], u] }) } } as Entity];
    });
    const far = list.slice(0, 3).map((e, i) => ({ ...e, id: `far:${i}`, lat: -38.11, lon: 145.28 + i * 0.001 }));
    const { store, hour } = present(); store.setEntities(PEDESTRIANS.id, 'all', [...list, ...far]);
    const r = hour.tick(now)!, kept = forField(store.entities.values()).counters.filter((c) => c.trust && c.count !== null && c.usual !== null).length - 3;
    expect(r.walk.why).toBe(`field from ${kept} counters; 3 counters beyond 10 km left out`);
  });
});

describe("finding 8: a fixture's crowd is its own ground's, or none (made up: a fixture at each ground in stations.json, since no event source runs here)", () => {
  const grounds = (tables.stations.venues ?? []) as { id: string; name: string; lat: number; lon: number; capacity: number | null }[], now = Date.UTC(2026, 11, 12, 8);
  const fixture = (g: { name: string; lat: number; lon: number }, place?: string): CityEvent => ({ id: 'e', kind: 'sports', source: 'test', title: 'A match', lat: g.lat, lon: g.lon, place, t: now - 86400e3, start: now + 30 * 60e3, severity: 1, basis: 'scheduled', props: {} });
  const xz = (lat: number, lon: number): [number, number] => [toX(lon), toZ(lat)];
  it('sends the crowd of the ground the fixture names, and of the nearest ground where it names none', () => {
    expect(grounds.length).toBeGreaterThan(0);
    for (const g of grounds) for (const place of [g.name, undefined]) {
      const ps = groundPulses(tables.stations, [fixture(g, place)], now, CITY.timeZone, xz);
      if (!g.capacity) { expect(ps, g.name).toEqual([]); continue; }
      if (!ps.length) continue; // a ground no station serves
      expect(ps.every((p) => p.fixture.startsWith(`A match at ${g.name}, `)), g.name).toBe(true);
      expect(Math.abs(ps.reduce((a, p) => a + p.pulse.n, 0) - g.capacity), g.name).toBeLessThanOrEqual(ps.length);
    }
  });
  it.runIf(CITY.id === 'sydney')('sends no crowd to a fixture at Allianz Stadium, which has no capacity, though the Sydney Cricket Ground is 300 m off', () => {
    const allianz = grounds.find((g) => g.name === 'Allianz Stadium')!; expect(allianz.capacity).toBeNull();
    expect(groundPulses(tables.stations, [fixture(allianz, allianz.name)], now, CITY.timeZone, xz)).toEqual([]);
    expect(groundPulses(tables.stations, [fixture(allianz)], now, CITY.timeZone, xz)).toEqual([]);
  });
});

describe(`finding 9: the lesser findings (${CITY.name})`, () => {
  it('finds no arrival on a watch\'s first look, as after a restart, and then the steady rate (recorded: a quarter hour of rail from 8 am on 7 December 2026)', () => {
    const file = CITY.id === 'sydney' ? 'sydney-rail-0800.json.gz' : 'melbourne-rail-tram-0800.json.gz';
    const frames: { t: number; rows: FrameRow[] }[] = JSON.parse(gunzipSync(readFileSync(new URL(`./fixtures/hour/${file}`, import.meta.url))).toString()), sp = speedSources(frames), S = new Stations(tables.stations);
    const look = (w: ArrivalWatch, f: { t: number; rows: FrameRow[] }) => w.observe(f.t, f.rows.map((r) => fixOfRow(r, sp))).length;
    const all = new ArrivalWatch(S), steady = frames.map((f) => look(all, f)), mid = new ArrivalWatch(S), k = 20, after = frames.slice(k).map((f) => look(mid, f));
    // a watch that starts late can only miss arrivals: none on its first look, and over its first two minutes (trains held
    // at a platform since it began are no burst three looks on) no more than the steady watch found
    const sum = (x: number[]) => x.reduce((a, b) => a + b, 0);
    expect(after[0]).toBe(0);
    expect(sum(after.slice(0, 8))).toBeLessThanOrEqual(sum(steady.slice(k, k + 8)));
    expect(sum(after.slice(8)) / sum(steady.slice(k + 8))).toBeGreaterThan(0.9);
  });
  it("draws each station's people as the table has them over an hour, not each pulse rounded up to one person", () => {
    let table = 0, drawn = 0;
    for (const st of tables.stations.stations) for (const day of ['weekday', 'saturday', 'sunday'] as const) for (let h = 0; h < 24; h++) {
      const services = servicesIn(st, day, h), per = perService(st, day, h); if (!services || !per) continue;
      const share = typeof (st as StationMore).streetShare === 'number' && (st as StationMore).streetShare! > 0 ? (st as StationMore).streetShare! : 1;
      const a = { vehicle: 'v', station: st.id, t: 0, how: 'speed', fix: { id: 'v', kind: st.modes[0], source: 's', lat: st.lat, lon: st.lon, label: '' } } as Arrival;
      table += per * share * services; drawn += (vehiclePulse(st, a, day, h, CITY.timeZone)?.n ?? 0) * services;
    }
    expect(drawn / table).toBeGreaterThan(0.99); expect(drawn / table).toBeLessThan(1.01);
  });
});

describe('finding 9: sunrise and sunset on the days the clocks change, by the local clock', () => {
  it('gives them within minutes of the days either side, on the day summer time starts and the day it ends', () => {
    for (const d of ['2026-10-04', '2027-04-04']) {
      const [y, m, dd] = d.split('-').map(Number), near = (k: number) => new Date(Date.UTC(y, m - 1, dd + k)).toISOString().slice(0, 10);
      // the clocks change before dawn, so sunrise and sunset fall on the clock of the day after
      const on = sunHours(d, HERE), after = sunHours(near(1), HERE);
      for (const i of [0, 1]) expect(Math.abs(on[i] - after[i]), `${d} ${i ? 'sunset' : 'sunrise'}`).toBeLessThan(0.1);
    }
  });
});

describe('finding 9: a year past the tables is said, not passed over', () => {
  it("says once in the log that a year's holidays and school terms are not in the tables, and nothing within them", () => {
    const { hour } = present(), warned: string[] = [], was = console.warn;
    console.warn = (m: string) => warned.push(m);
    try {
      for (let i = 0; i < 3; i++) hour.tick(at('2027-06-15', 9 + i, CITY.timeZone));
      expect(warned).toEqual([]);
      for (let i = 0; i < 3; i++) hour.tick(at('2031-06-17', 9 + i, CITY.timeZone));
    } finally { console.warn = was; }
    expect(warned).toEqual([
      `movement: shared/movement/${CITY.id}/holidays.json covers 2026, 2027: 2031's public holidays are taken as ordinary days`,
      `movement: shared/movement/${CITY.id}/school-days.json has no term in 2031: none of its days is taken for a school day`,
    ]);
  });
});

describe(`finding 10: each thing said once, counted things as counts, modelled things labelled once (${CITY.name}; made up: rain at 6 pm on a June weekday)`, () => {
  const rain = (t: number) => ({ key: 'weather', value: { tempC: 12, feelsC: 10, precipMmH: 3.2, gustMps: 6, windMps: 4 }, t, source: 'weather-now', basis: 'observed' as const });
  it('says the weather once, as what the map draws, under its label, and nothing of the dark (tests/hour-round3.test.ts, finding 4)', () => {
    const { store, hour } = present(), now = at('2027-06-15', 18.2, CITY.timeZone); store.setEnv(rain(now - 10 * 60e3));
    const r = hour.tick(now)!, said = [...store.observations.values()].filter((o) => o.id.startsWith('movement:'));
    const weather = said.filter((o) => /rain/i.test(o.text));
    expect(weather.map((o) => [o.id, o.certainty])).toEqual([['movement:weather', 'inferred']]);
    const pc = (v?: number) => Math.round((1 - (v ?? 1)) * 100);
    expect(weather[0].text).toBe(`The map draws ${pc(r.walk.commute)}% fewer people walking for commuting and errands, and ${pc(r.walk.recreation)}% fewer for leisure. Rain, 3.2 mm an hour; darker than usual at this time of day.`);
    for (const w of [r.walk.why, r.ride.why]) expect(w ?? '').not.toMatch(/\(a correlation\)|shown as|as this hour is on/);
  });
  it.runIf(CITY.id === 'melbourne')("gives the counters' count in one sentence, and the rain in another, never both in one (recorded: the City of Melbourne's counts at 9 am on 25 September 2026, set on a Sunday)", () => {
    const lines = readFileSync(new URL('./fixtures/hour/com-pedestrian-hourly-2026-09-25.csv', import.meta.url), 'utf8').trim().split(/\r?\n/).slice(1).map((l) => l.split(','));
    const sites = countsTable(), now = at('2026-09-27', 10.25, CITY.timeZone);
    const list = lines.filter((r) => +r[2] === 9).flatMap((r) => {
      const s = sites.get(`com-pedestrian-hourly:${r[0]}`), u = tableUsual(s, now - 75 * 60e3); if (!s || u == null) return [];
      return [{ id: `com-pedestrian-past-hour:${r[0]}`, kind: 'sensor', source: PEDESTRIANS.id, basis: 'observed', label: s.name, lat: s.lat, lon: s.lon, t: now - 15 * 60e3,
        props: { quality: quality({ state: 'counted', run: 0 }, { id: PEDESTRIANS.id, name: PEDESTRIANS.name }, now, { walk: [+r[5], u] }) } } as Entity];
    });
    const { store, hour } = present({ week: madeUpWeek(0.05) }); store.setEntities(PEDESTRIANS.id, 'all', list); store.setEnv(rain(now - 10 * 60e3));
    hour.tick(now);
    const said = [...store.observations.values()].filter((o) => o.id.startsWith('movement:'));
    expect(said.filter((o) => /counted/.test(o.text)).map((o) => o.id)).toEqual([expect.stringMatching(/^movement:counters:walk:2026-09-27T09:00$/)]);
    expect(said.filter((o) => /rain/i.test(o.text)).map((o) => o.id)).toEqual(['movement:weather']);
    expect(said.find((o) => o.id.startsWith('movement:counters:walk:'))!.text).not.toMatch(/rain|model/i);
  });
});
