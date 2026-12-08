/** The review of the present hour's fourth round (8 December 2026): a finding to a describe, each test failing before its mend.
 *  Runs in either city (CITY=sydney or CITY=melbourne); what one city alone can show is skipped in the other. */
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import type { Entity } from '../shared/model.ts';
import { Store } from '../server/src/core/store.ts';
import { Db } from '../server/src/core/db.ts';
import { People } from '../web/src/engine/people.ts';
import { at, local } from '../server/src/movement/day.ts';
import { ArrivalWatch, fixOf, SEEN_HOLD } from '../server/src/movement/arrivals.ts';
import { servicesIn, Stations } from '../server/src/movement/stations.ts';
import { HISTORY_EVERY, PERIOD, PresentHour, readTables } from '../server/src/movement/hour.ts';
import { soundFeedFullness } from '../server/src/movement/tables.ts';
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

/** A city's trains in a recording, cut by tools/movement/hour_fixtures.ts (tests/fixtures/hour/README.md), read back frame by
 *  frame as the store held them. */
function trainFrames(file: string): { t: number; entities: Entity[] }[] {
  const x = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/' + file, import.meta.url))).toString()) as {
    t: number[]; sources?: string[]; ids: string[]; kinds: string[]; labels: string[]; lines: string[]; rows: number[][] };
  const frames = x.t.map((t) => ({ t, entities: [] as Entity[] }));
  for (const row of x.rows) {
    // the snapshots' fixture of round 4 keeps no feed (Sydney's trains alone); the others lead with it
    const [src, id, kind, label, line, cars, lat, lon, t, a, b] = x.sources ? row : [-1, ...row];
    for (let i = a; i <= b; i++) frames[i].entities.push({ id: x.ids[id], kind: x.kinds[kind], source: x.sources?.[src] ?? 'tfnsw-trains', lat, lon, t, label: x.labels[label], basis: 'observed', props: { line: x.lines[line] || undefined, cars: cars || undefined } } as Entity);
  }
  return frames;
}

describe("the trains' hold: 45 s from the look that first showed a train's place, in both cities, at any interval between looks", () => {
  const S = new Stations(tables.stations), TRAINS = new Set(['suburban', 'intercity']);
  const feeds = CITY.id === 'sydney' ? ['tfnsw-trains'] : ['tv-gtfsr-metro-train', 'tv-gtfsr-vline'];
  /** The arrivals found at the stations trains alone serve with four or more timetabled, against the timetable over the same
   *  minutes; and the median interval between looks. */
  const replay = (file: string) => {
    const frames = trainFrames(file), w = new ArrivalWatch(S), arrivals = frames.flatMap((f) => w.observe(f.t, f.entities.map(fixOf)));
    const spans = new Map<number, number>(), gaps: number[] = [];
    for (let i = 1; i < frames.length; i++) { const h = Math.floor(local(frames[i].t, CITY.timeZone).hour); spans.set(h, (spans.get(h) ?? 0) + (frames[i].t - frames[i - 1].t) / 3600e3); gaps.push(frames[i].t - frames[i - 1].t); }
    const by = new Map<string, number>(); for (const a of arrivals) if (TRAINS.has(a.fix.kind)) by.set(a.station, (by.get(a.station) ?? 0) + 1);
    const rows = [...S.byId.values()].filter((p) => [...p.modes].every((m) => TRAINS.has(m))).map((p) => { let u = 0; for (const [h, wt] of spans) u += (servicesIn(p.station, 'weekday', h) ?? 0) * wt; return { name: p.station.name, n: by.get(p.station.id) ?? 0, u }; }).filter((r) => r.u >= 4);
    return { look: Math.round(gaps.sort((a, b) => a - b)[Math.floor(gaps.length / 2)] / 1000), n: rows.reduce((a, r) => a + r.n, 0), u: Math.round(rows.reduce((a, r) => a + r.u, 0)), high: rows.filter((r) => r.n / r.u >= 1.5).length };
  };
  it('holds every train feed of the city 45 s from the first look', () => {
    for (const f of feeds) expect(SEEN_HOLD[f], f).toBe(45e3);
  });
  // the recordings: Monday 7 December from 8 am and from 5 pm (the server's history, a look every 15 s, as the server looks)
  // and Tuesday 8 December from 7:45 am (the store's snapshots, a look every 20 s, where 45 s is met at 60)
  const pinned: Record<string, [string, number, { n: number; u: number; high: number }][]> = {
    sydney: [['sydney-trains-2026-12-07-0800.json.gz', 15, { n: 2333, u: 2564, high: 2 }], ['sydney-trains-2026-12-07-1700.json.gz', 15, { n: 2326, u: 2586, high: 6 }], ['sydney-trains-snapshots-0745.json.gz', 20, { n: 2715, u: 3447, high: 0 }]],
    melbourne: [['melbourne-trains-2026-12-07-0800.json.gz', 15, { n: 3523, u: 3833, high: 8 }], ['melbourne-trains-2026-12-07-1700.json.gz', 15, { n: 3083, u: 3390, high: 6 }], ['melbourne-trains-snapshots-0745.json.gz', 20, { n: 3295, u: 4929, high: 3 }]],
  };
  for (const [file, look, want] of pinned[CITY.id] ?? []) it(`finds ${want.n} arrivals against ${want.u} timetabled, ${want.high} stations at 1.5 times or more (recorded, a look every ${look} s: ${file})`, () => {
    const got = replay(file);
    expect(got.look).toBe(look);
    expect({ n: got.n, u: got.u, high: got.high }).toEqual(want);
    // a tenth or so missed where the server looks every 15 s, and none invented
    expect(got.n).toBeLessThanOrEqual(got.u);
    if (look === 15) expect(got.n / got.u).toBeGreaterThan(0.88);
  });
});

describe('history: playback draws a reading at every moment, through the context call as the page makes it', () => {
  const B = HISTORY_EVERY;
  /** An hour of the server from `from`: a reading every 15 s, written to history each minute `phase` s into the five-minute
   *  block (main.ts writes once a minute from whenever the server started). */
  const serve = (phase: number, from = at('2026-12-08', 10, CITY.timeZone), minutes = 60) => {
    const db = new Db(':memory:'), store = new Store(), hour = new PresentHour(store, db, { ...tables, drawn: null }, HERE), seen = new Map<string, string>();
    for (let s = 0; s <= minutes * 60; s += 5) { const t = from + s * 1000; if (s % 15 === 0) hour.tick(t); if (s % 60 === phase % 60) db.writeEvents(store, seen); }
    return db;
  };
  /** What /api/history/context gives for playback at `t` (main.ts): the newest row at or before the block's start. */
  const context = (db: Db, t: number) => (db.envAt(Math.floor(t / 300e3) * 300e3) as { key: string; value: unknown }[]).find((e) => e.key === 'movement')?.value as MovementReading | undefined;
  /** Playback from `start` for `seconds`, a second at a time: the page asks for the context again once playback has moved more
   *  than five minutes from where it last asked (web/src/ui/clock.ts), and draws the reading only before its end (the page's
   *  own People.readingAt). The share of seconds with a reading drawn, and the oldest drawn, s. */
  const play = (db: Db, start: number, seconds: number) => {
    let ctxT = -Infinity, held: MovementReading | undefined, drawn = 0, oldest = 0;
    for (let pt = start; pt < start + seconds * 1000; pt += 1000) {
      if (Math.abs(pt - ctxT) > 5 * 60e3) { ctxT = pt; held = context(db, pt); }
      const r = People.prototype.readingAt.call({ reading: held ?? null } as unknown as People, pt) as MovementReading | null;
      if (r) { drawn++; oldest = Math.max(oldest, (pt - r.t) / 1000); }
    }
    return { share: drawn / seconds, oldest };
  };
  for (const phase of [0, 5, 20, 40, 55]) it(`draws a reading at every second of half an hour, at most a quarter of an hour old, wherever playback begins (made up: a quiet morning from 10 am, the server's minute ${phase} s into each block)`, () => {
    const db = serve(phase), t0 = at('2026-12-08', 10, CITY.timeZone);
    for (const start of [0, 10, 20, 60, 150, 290]) {
      const got = play(db, t0 + 15 * 60e3 + start * 1000, 30 * 60);
      expect(got.share, `beginning ${start} s into a block`).toBe(1);
      expect(got.oldest).toBeLessThanOrEqual(15 * 60);
    }
  });
  it("keeps in history a row that ends two blocks and a period after its own block, with no pulses", () => {
    const db = serve(40, at('2026-12-08', 10, CITY.timeZone), 15);
    const rows = (db.db.prepare("select body from env where key = 'movement' order by t").all() as { body: string }[]).map((r) => JSON.parse(r.body).value as MovementReading);
    expect(rows.length).toBeGreaterThan(2);
    for (const r of rows) { expect(r.until).toBe((Math.floor(r.t / B) + 3) * B + PERIOD); expect(r.pulses).toEqual([]); }
  });
  it('ends the row of the block from 11:55 pm at midnight, as the reading does (made up: Friday 11 December)', () => {
    const db = serve(40, at('2026-12-11', 23.75, CITY.timeZone), 14);
    const rows = (db.db.prepare("select body from env where key = 'movement' order by t").all() as { body: string }[]).map((r) => JSON.parse(r.body).value as MovementReading);
    const midnight = at('2026-12-12', 0, CITY.timeZone), last = rows.filter((r) => r.t < midnight).at(-1)!;
    expect(last.until).toBe(midnight);
    expect(rows.filter((r) => r.t >= midnight).every((r) => r.until! > midnight)).toBe(true);
  });
});

describe("the fuller sentence: said against what the feed itself ordinarily reports for the line at that hour and kind of day, and not said without it", () => {
  const S = 'STANDING_ROOM_ONLY', F = 'FEW_SEATS_AVAILABLE';
  /** Made up: the feed's usual for route 616X's buses at 8 am on a weekday, `standing` of `seen` over `days`. */
  const usual = (standing: number, seen = 160, days = 5, row: Record<string, unknown> = {}) => soundFeedFullness({ rows: [{ kind: 'bus', line: '616X', day: 'weekday', hour: 8, seen, standing, days, ...row }] }, 'made up', () => {})!;
  /** Made up, as route 616X at 8:40 am on 8 December: its buses on their way, each reporting its word. */
  const said = (words: string[], feedFullness?: ReturnType<typeof usual>) => {
    const w = tables.stations.stations.find((s) => s.id === 'bus:2000142')!, t0 = at('2026-12-08', 8 + 40 / 60, CITY.timeZone);
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null, feedFullness }, HERE);
    store.setEntities('tfnsw-buses', 'all', words.map((o, i) => ({ id: `tfnsw-buses:616-${i}`, kind: 'bus', source: 'tfnsw-buses', lat: w.lat + 0.02 + i * 0.001, lon: w.lon, speed: 8, label: 'Route 616X', t: t0, basis: 'observed', props: { route: '2504_616X', occupancy: o } }) as Entity));
    hour.tick(t0);
    return [...store.observations.values()].filter((o) => o.id.startsWith('movement:full:'));
  };
  const six = [S, S, S, S, F, F, F, F, S, S, F, F, F];
  it.runIf(CITY.id === 'sydney')("says nothing without the feed's usual: 6 of 13, said before against the model's 6%", () => {
    expect(said(six)).toEqual([]);
    expect(said(Array(13).fill(S))).toEqual([]);
  });
  it.runIf(CITY.id === 'sydney')("says 6 of 13 against a usual of 10 in 160 (6%), observed, with the feed as its source", () => {
    const [o, ...more] = said(six, usual(10));
    expect(more).toEqual([]);
    expect(o.text).toBe('Route 616X: in the last 20 minutes, 6 of 13 buses reported standing room only; usually 6% do at this hour on a weekday.');
    expect(o.certainty).toBe('observed'); expect(o.sources).toEqual(['tfnsw-buses']);
  });
  it.runIf(CITY.id === 'sydney')("says it of a line whose usual is high, where enough more report it: usually 30%, 6 of 13 (46%) unsaid, 11 of 13 said", () => {
    expect(said(six, usual(48))).toEqual([]);
    expect(said([...Array(11).fill(S), F, F], usual(48)).map((o) => o.text)).toEqual(['Route 616X: in the last 20 minutes, 11 of 13 buses reported standing room only; usually 30% do at this hour on a weekday.']);
  });
  it.runIf(CITY.id === 'sydney')('says none and under 1% as they are', () => {
    expect(said(Array(8).fill(S), usual(0, 200)).map((o) => o.text)).toEqual(['Route 616X: in the last 20 minutes, 8 of 8 buses reported standing room only; usually none do at this hour on a weekday.']);
    expect(said(Array(8).fill(S), usual(1, 400)).map((o) => o.text)).toEqual(['Route 616X: in the last 20 minutes, 8 of 8 buses reported standing room only; usually under 1% do at this hour on a weekday.']);
  });
  it.runIf(CITY.id === 'sydney')('says nothing on a usual of fewer than 3 days or 40 buses seen, or of another hour, kind of day, line or kind of vehicle', () => {
    expect(said(six, usual(1, 160, 3))).toHaveLength(1);
    expect(said(six, usual(1, 160, 2))).toEqual([]);
    expect(said(six, usual(1, 39))).toEqual([]);
    for (const row of [{ hour: 9 }, { day: 'saturday' }, { line: '2504_616X' }, { kind: 'metro' }]) expect(said(six, usual(10, 160, 5, row)), JSON.stringify(row)).toEqual([]);
  });
  it("reads feed-fullness.json beside the city's tables where it is, leaving out a row it cannot read, said once; without it, says nothing of it", () => {
    const real = new URL(`../shared/movement/${CITY.id}/`, import.meta.url).pathname, root = mkdtempSync(join(tmpdir(), 'hour-feed-')), d = join(root, 'shared', CITY.id);
    try {
      mkdirSync(d, { recursive: true });
      for (const f of ['stations.json', 'holidays.json', 'school-days.json']) cpSync(join(real, f), join(d, f));
      cpSync(new URL('../shared/movement/parameters.json', import.meta.url).pathname, join(root, 'shared', 'parameters.json'));
      const told: string[] = [], read = () => readTables(d, (m) => told.push(m))!;
      expect(read().feedFullness).toBeNull(); expect(told.filter((m) => /feed-fullness/.test(m))).toEqual([]);
      const good = { kind: 'bus', line: '616X', day: 'weekday', hour: 8, seen: 160, standing: 10, days: 5 };
      writeFileSync(join(d, 'feed-fullness.json'), JSON.stringify({ from: '2026-12-08', to: '2026-12-14', rows: [good, { ...good, hour: 9, standing: 161 }, { ...good, hour: 24 }, { ...good, day: 'holiday' }, { ...good, hour: 10, seen: -1 }] }));
      const t = read();
      expect(t.feedFullness!.of('bus', '616X', 'weekday', 8)).toEqual({ seen: 160, standing: 10, days: 5 });
      expect(t.feedFullness!.of('bus', '616X', 'weekday', 9)).toBeUndefined();
      expect(told).toEqual([`${join(d, 'feed-fullness.json')}: 4 rows the present hour cannot read, left out`]);
      writeFileSync(join(d, 'feed-fullness.json'), '{"rows": 7}'); told.length = 0;
      expect(read().feedFullness).toBeNull(); expect(told).toEqual([`${join(d, 'feed-fullness.json')} is not in the shape the present hour reads: the fuller sentence is not said`]);
    } finally { rmSync(root, { recursive: true, force: true }); }
  });
});

describe("the ground's sentence: said while, and only while, the reading carries its crowd, to 5 minutes before the start", () => {
  const ground = (tables.stations.venues ?? []).find((g) => g.capacity && tables.stations.stations.some((x) => (x as { venues?: { id: string }[] }).venues?.some((v) => v.id === g.id)));
  it.runIf(!!ground)('leaves the feed with the last reading that carries the crowd, not 90 s after it (made up: Home v Away at 7:30 pm, a look every 15 s from an hour before)', () => {
    const start = at('2026-12-12', 19.5, CITY.timeZone), store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE);
    store.setEvents('fixtures', 'all', [{ id: 'fixtures:m', kind: 'sports', source: 'fixtures', title: 'Home v Away', place: ground!.name, lat: ground!.lat, lon: ground!.lon, t: start - 86400e3, start, severity: 1 } as never]);
    const crowd: number[] = [], said: number[] = [];
    for (let t = start - 60 * 60e3; t <= start + 10 * 60e3; t += 15e3) {
      const r = hour.tick(t)!; store.sweep(t);
      if (r.pulses.some((p) => p.span !== undefined)) crowd.push((t - start) / 60e3);
      if ([...store.observations.keys()].some((k) => k.startsWith('movement:ground:'))) said.push((t - start) / 60e3);
    }
    expect([crowd[0], crowd.at(-1)]).toEqual([-45, -5]);
    expect(said).toEqual(crowd);
  });
});
