/** The present hour (server/src/movement/, workstream L) against the fourth round of review, of ced776d on 8 December 2026: a
 *  finding to a describe, each test failing before its mend. "Made up" and "recorded" as in tests/hour-review.test.ts. */
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import type { CityEvent, Entity } from '../shared/model.ts';
import { ArrivalWatch, fixOf, type Arrival, type Fix } from '../server/src/movement/arrivals.ts';
import { PER_STATION, REPORTED, vehiclePulse } from '../server/src/movement/pulses.ts';
import { validateReading } from '../shared/movement/validate.ts';
import { servicesIn, Stations } from '../server/src/movement/stations.ts';
import { at, local } from '../server/src/movement/day.ts';
import { atLeast, FULLER, HISTORY_EVERY, hourSpan, PERIOD, PresentHour, readTables } from '../server/src/movement/hour.ts';
import { Store } from '../server/src/core/store.ts';
import { Db } from '../server/src/core/db.ts';
import type { MovementReading } from '../shared/movement/shapes.ts';
import { madeUpFullness } from './_week.ts';

const tables = readTables()!;
const HERE = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone };

/** Recorded: Sydney's trains from 7:45 to 9:05 am on Tuesday 8 December 2026, a frame every 20 s, each train as the store held
 *  it (tests/fixtures/hour/README.md): each report kept once with the frames it stood in, read back here frame by frame. */
function trainFrames(): { t: number; entities: Entity[] }[] {
  const x = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/sydney-trains-snapshots-0745.json.gz', import.meta.url))).toString()) as {
    t: number[]; ids: string[]; kinds: string[]; labels: string[]; lines: string[]; rows: [number, number, number, number, number, number, number, number, number, number][] };
  const frames = x.t.map((t) => ({ t, entities: [] as Entity[] }));
  for (const [id, kind, label, line, cars, lat, lon, t, a, b] of x.rows) for (let i = a; i <= b; i++)
    frames[i].entities.push({ id: x.ids[id], kind: x.kinds[kind], source: 'tfnsw-trains', lat, lon, t, label: x.labels[label], basis: 'observed', props: { line: x.lines[line] || undefined, cars: cars || undefined } } as Entity);
  return frames;
}

/** The trains' arrivals at each station against the timetable's services over the same minutes: each station's ratio, at the
 *  stations trains alone serve (`only`) or at every station trains serve, where the timetable has 4 services or more. */
function againstTimetable(S: Stations, arrivals: Arrival[], frames: { t: number }[], only: boolean) {
  const spans = new Map<number, number>();
  for (let i = 1; i < frames.length; i++) { const h = Math.floor(local(frames[i].t, CITY.timeZone).hour); spans.set(h, (spans.get(h) ?? 0) + (frames[i].t - frames[i - 1].t) / 3600e3); }
  const by = new Map<string, number>(); for (const a of arrivals) by.set(a.station, (by.get(a.station) ?? 0) + 1);
  const ratios: { name: string; n: number; u: number; r: number }[] = [];
  for (const p of S.byId.values()) {
    if (!p.adapters.has('tfnsw-trains') || (only && ![...p.modes].every((m) => m === 'suburban' || m === 'intercity'))) continue;
    let u = 0; for (const [h, w] of spans) u += (servicesIn(p.station, 'weekday', h) ?? 0) * w; if (u < 4) continue;
    const n = by.get(p.station.id) ?? 0; ratios.push({ name: p.station.name, n, u, r: n / u });
  }
  const r = ratios.map((x) => x.r).sort((a, b) => a - b), q = (p: number) => r[Math.floor(p * (r.length - 1))];
  return { ratios, n: ratios.reduce((a, x) => a + x.n, 0), u: ratios.reduce((a, x) => a + x.u, 0), q: [0.1, 0.25, 0.5, 0.75, 0.9].map(q), high: ratios.filter((x) => x.r >= 1.5) };
}

describe.runIf(CITY.id === 'sydney')("finding A: a train is counted only at a station on its line, and its hold is timed from the look that first showed its place", () => {
  const S = new Stations(tables.stations), place = (name: string) => [...S.byId.values()].find((p) => p.station.name === name && p.adapters.has('tfnsw-trains'))!;
  const mac = place('Macdonaldtown Station'), t0 = Date.UTC(2026, 11, 7, 21);
  /** Made up: a train at Macdonaldtown's place, its report `age` ms old at the first look, as the trains' feed gives it. */
  const train = (id: string, label: string, line: string, age: number): Fix => fixOf({ id: `tfnsw-trains:${id}`, kind: 'suburban', source: 'tfnsw-trains', lat: mac.station.lat, lon: mac.station.lon, t: t0 - age, label, basis: 'observed', props: { line } } as Entity);
  /** The watch's looks, 15 s apart, a train elsewhere first so that its feed is known; the arrivals at Macdonaldtown. */
  const looks = (f: Fix, n: number) => { const w = new ArrivalWatch(S), away = { ...f, lat: f.lat + 0.05 }; w.observe(t0 - 15e3, [away]); return Array.from({ length: n }, (_, i) => w.observe(t0 + i * 15e3, [f])).flat().filter((a) => a.station === mac.station.id); };

  it("names a train's lines as the stations list them: T1 by its label, the Blue Mountains by its line, Metro by its line less its label", () => {
    expect([...S.linesOf({ source: 'tfnsw-trains', kind: 'suburban', label: 'T1', line: 'T1 Western Line' })!].sort()).toEqual(['T1 North Shore Line', 'T1 Western Line']);
    expect([...S.linesOf({ source: 'tfnsw-trains', kind: 'intercity', label: 'BMT', line: 'Blue Mountains Line' })!]).toEqual(['Blue Mountains Line']);
    expect([...S.linesOf({ source: 'tfnsw-metro', kind: 'metro', label: 'M1', line: 'M1 Metro North West & Bankstown Line' })!]).toEqual(['Metro North West & Bankstown Line']);
    // a recording keeps no line, and BMT begins none: not matched by line
    expect(S.linesOf({ source: 'tfnsw-trains', kind: 'intercity', label: 'BMT' })).toBeUndefined();
  });
  it('does not count a T4 train held at Macdonaldtown, whose entry lists T1, T2 and T3; counts a T2', () => {
    expect(mac.lines.has('T4 Eastern Suburbs & Illawarra Line')).toBe(false);
    expect(looks(train('t4', 'T4', 'T4 Eastern Suburbs & Illawarra Line', 0), 4)).toEqual([]);
    expect(looks(train('t2', 'T2', 'T2 Leppington & Inner West Line', 0), 4).map((a) => a.vehicle)).toEqual(['tfnsw-trains:t2']);
  });
  it('does not count one report 60 s old on its second or third look, 15 s apart; counts it once it has stood in the feed 45 s, at its report time (30 s until round 5)', () => {
    const t2 = train('t2', 'T2', 'T2 Leppington & Inner West Line', 60e3);
    expect(looks(t2, 3)).toEqual([]);
    expect(looks(t2, 4).map((a) => [a.vehicle, a.t])).toEqual([['tfnsw-trains:t2', t0 - 60e3]]);
  });

  it('counts no train off its line at Macdonaldtown, and leaves no station at 1.5 times the timetable (recorded: Sydney\'s trains from 7:45 to 9:05 am on 8 December, a look every 20 s; the counts are pinned with the other recordings\' in tests/hour-round5.test.ts)', () => {
    const frames = trainFrames(), w = new ArrivalWatch(S), arrivals = frames.flatMap((f) => w.observe(f.t, f.entities.map(fixOf)));
    const only = againstTimetable(S, arrivals, frames, true), all = againstTimetable(S, arrivals, frames, false);
    // with the report's own time and no lines (ced776d): 3,748 of 3,447 timetabled at the 166 stations trains alone serve,
    // 0.87 / 0.97 / 1.05 / 1.20 / 1.44 by station, 15 stations at 1.5 times or more (Macdonaldtown 54 against 14.6); with the
    // lines and 30 s from the look (5b976b3), 3,452 and 2; with 45 s (round 5), met at 60 s where looks are 20 s apart, 2,715
    // and none
    expect(only.ratios.length).toBe(166);
    expect(only.n).toBeLessThanOrEqual(only.u);
    expect(only.high.length).toBe(0); expect(all.high.length).toBe(0);
    // Macdonaldtown: no train of a line it does not list
    const lines = new Set(arrivals.filter((a) => a.station === mac.station.id).map((a) => a.fix.label));
    expect([...lines].every((l) => ['T1', 'T2', 'T3'].includes(l))).toBe(true);
    console.log(`trains alone (${only.ratios.length}): ${only.n} of ${only.u.toFixed(0)} (x${(only.n / only.u).toFixed(2)}); ${only.q.map((v) => v.toFixed(2)).join(' / ')}; at 1.5 or more ${only.high.map((x) => `${x.name} ${x.n}/${x.u.toFixed(1)}`).join(', ') || 'none'}`);
    console.log(`every station trains serve (${all.ratios.length}): ${all.n} of ${all.u.toFixed(0)} (x${(all.n / all.u).toFixed(2)}); ${all.q.map((v) => v.toFixed(2)).join(' / ')}; at 1.5 or more ${all.high.map((x) => `${x.name} ${x.n}/${x.u.toFixed(1)}`).join(', ') || 'none'}`);
  });
});

describe.runIf(CITY.id === 'sydney')("finding B: a line's fuller sentence counts every bus the feed showed on the line, each once by its latest word", () => {
  const wynyard = tables.stations.stations.find((s) => s.id === 'bus:2000142')!, t0 = at('2026-12-08', 8 + 40 / 60, CITY.timeZone);
  /** Made up, in the shape tfnsw-vehicles.ts gives: route 616X's bus `i`, at Wynyard's stop (`stop`) or on its way 2 km off. */
  const bus = (i: number, occupancy: string, t: number, stop: boolean): Entity => ({ id: `tfnsw-buses:616-${i}`, kind: 'bus', source: 'tfnsw-buses', lat: wynyard.lat + (stop ? 0 : 0.02 + i * 0.001), lon: wynyard.lon, speed: stop ? 0 : 8, label: 'Route 616X', t, basis: 'observed', props: { route: '2504_616X', occupancy } }) as Entity;
  /** The buses: the first `called` seen on their way and then at the stop, the rest only on their way, at 8:40 am. */
  const said = (words: string[], called: number) => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null, feedFullness: madeUpFullness }, HERE);
    store.setEntities('tfnsw-buses', 'all', words.map((w, i) => bus(i, w, t0 - 30e3, false))); hour.tick(t0 - 30e3);
    store.setEntities('tfnsw-buses', 'all', words.map((w, i) => bus(i, w, t0, i < called))); hour.tick(t0 + 1);
    return [...store.observations.values()].filter((o) => o.id.startsWith('movement:full:Route-616X:')).map((o) => o.text);
  };
  const S = 'STANDING_ROOM_ONLY', F = 'FEW_SEATS_AVAILABLE';
  it('says 6 of 13 where 13 buses were on the line and 6 at standing room, 4 of them at a stop the table has (route 616X at 8:40 am on 8 December: "4 of 4" before)', () => {
    const words = [S, S, S, S, F, F, F, F, S, S, F, F, F];
    expect(said(words, 4)).toEqual(['Route 616X: in the last 20 minutes, 6 of 13 buses reported standing room only; usually 6% do at this hour on a weekday.']);
  });
  it('says nothing of fewer than 8 buses, however many report standing room', () => {
    expect(said([S, S, S, S, S, S, S], 7)).toEqual([]);
    expect(said([S, S, S, S, S, S, S, S], 0)).toHaveLength(1);
  });
  it("says nothing where the share is under 30 points above the usual, or chance at the usual share would give it", () => {
    // 3 of 9 is 33%, 27 points above 616X's usual 6%
    expect(said([S, S, S, F, F, F, F, F, F], 0)).toEqual([]);
    expect(said([S, S, S, F, F, F, F, F], 0)).toHaveLength(1);
    // at a usual 15%, 4 of 8 (50%) is 35 points above it, and comes by chance 2.1% of the time
    expect(atLeast(8, 4, 0.15)).toBeGreaterThan(FULLER.chance); expect(atLeast(8, 5, 0.15)).toBeLessThan(FULLER.chance);
    expect(atLeast(13, 6, 0.06)).toBeLessThan(1e-3); expect(atLeast(10, 0, 0.3)).toBeCloseTo(1, 12);
  });
});

describe.runIf(CITY.id === 'melbourne')("finding C: the counters' sentence keeps one id through its hour, the counted hour's start, as each quarter lands (recorded: 11 pm on Monday 7 December moved to the Friday, its pedestrian counters then timed a quarter, half and three quarters on)", () => {
  const s = JSON.parse(gunzipSync(readFileSync(new URL('./fixtures/hour/melbourne-2026-12-07-2300.json.gz', import.meta.url))).toString()) as { now: number; up: Entity[] };
  it('says the hour from 11 pm to midnight under one id, T23:00, at each quarter the pedestrian counters are timed at', () => {
    const d = 4 * 86400e3, store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE), ids: string[][] = [];
    for (const q of [0, 15, 30, 45]) {
      // a counted pedestrian counter is timed at its newest quarter's end, its count the clock hour whole by then
      const up = s.up.map((e) => ({ ...e, t: e.t + d + (e.source === 'com-pedestrian-past-hour' ? q * 60e3 : 0) }));
      for (const source of new Set(up.map((e) => e.source))) store.setEntities(source, 'all', up.filter((e) => e.source === source));
      hour.tick(s.now + d + q * 60e3); store.sweep(s.now + d + q * 60e3);
      ids.push([...store.observations.keys()].filter((k) => k.startsWith('movement:counters:')));
    }
    expect(ids).toEqual(Array.from({ length: 4 }, () => ['movement:counters:walk:2026-12-11T23:00']));
    expect(hour.countedHour({ id: s.up.find((e) => e.source === 'com-pedestrian-past-hour')!.id })).toMatchObject({ weekday: 5, hour: 23 });
  });
});

describe("finding D: the reading history keeps stands for its block, and ends with it and one period more", () => {
  it('gives playback a reading at every moment of two blocks, each row ending two blocks and a period after its own (one period until round 5, whose test goes through the context call; made up: a quiet morning from 8:30, read every 15 s, written to history every minute as main.ts writes it)', () => {
    const store = new Store(), db = new Db(':memory:'), hour = new PresentHour(store, db, { ...tables, drawn: null }, HERE), seen = new Map<string, string>(), t0 = at('2026-12-08', 8.5, CITY.timeZone);
    for (let t = t0; t < t0 + 10 * 60e3; t += 15e3) { hour.tick(t); if ((t - t0) % 60e3 === 0) { db.writeEvents(store, seen); } }
    const rows = (db.db.prepare("select t, body from env where key = 'movement' order by t").all() as { t: number; body: string }[]).map((r) => JSON.parse(r.body).value as MovementReading);
    expect(rows.map((r) => [r.t - t0, r.until! - t0])).toEqual([[0, 3 * HISTORY_EVERY + PERIOD], [HISTORY_EVERY, 4 * HISTORY_EVERY + PERIOD]]);
    // what playback finds at each moment of the two blocks is a reading still good then
    for (let t = t0; t < t0 + 2 * HISTORY_EVERY; t += 5e3) { const r = db.envAt(t).find((e: { key: string }) => e.key === 'movement')?.value as MovementReading; expect(r && t <= r.until!, `at ${(t - t0) / 1000} s`).toBe(true); }
    // the store's own reading still ends two periods after it is made
    expect((store.envs.get('movement')!.value as MovementReading).until! - (store.envs.get('movement')!.value as MovementReading).t).toBe(2 * PERIOD);
  });
});

describe("the words: a pulse gives the vehicle's own report of its fullness, and sets it against nothing", () => {
  const st = tables.stations.stations.find((s) => s.perService?.weekday?.[8] && s.modes.includes('bus')) ?? tables.stations.stations.find((s) => s.perService?.weekday?.[8])!;
  const t = at('2026-12-08', 8.5, CITY.timeZone);
  /** Made up: a bus at the station reporting `occupancy`, its fullness `ratio` times its line's usual. */
  const pulse = (occupancy: string | undefined, ratio?: number, how: Arrival['how'] = 'speed') => vehiclePulse(st, { vehicle: 'v', station: st.id, t, how, fix: { id: 'v', kind: 'bus', source: 'tfnsw-buses', lat: st.lat, lon: st.lon, label: 'Route 333', occupancy } }, 'weekday', 8, CITY.timeZone, ratio === undefined ? undefined : { ratio })!;
  it('says what the bus reported, in a visitor\'s words, whatever its fullness against the usual', () => {
    expect(pulse('STANDING_ROOM_ONLY', 2).why).toBe(`off the 8:30 am route 333 bus at ${st.name}, which reported standing room only`);
    expect(pulse('MANY_SEATS_AVAILABLE', 0.5).why).toBe(`off the 8:30 am route 333 bus at ${st.name}, which reported many seats free`);
    expect(pulse('FEW_SEATS_AVAILABLE').why).toBe(`off the 8:30 am route 333 bus at ${st.name}, which reported few seats free`);
    expect(pulse('STANDING_ROOM_ONLY', 2, 'pass').why).toBe(`off the route 333 bus at ${st.name}, about 8:30 am, which reported standing room only`);
    expect(pulse(undefined).why).toBe(`off the 8:30 am route 333 bus at ${st.name}`);
    expect(pulse('NO_DATA_AVAILABLE').why).toBe(`off the 8:30 am route 333 bus at ${st.name}`);
    // the people still carry the fullness against the usual
    expect(pulse('STANDING_ROOM_ONLY', 2).full).toBe(2);
  });
  it('has words for every category the tables give', () => {
    for (const c of tables.stations.fullness?.categories ?? []) expect(REPORTED[c], c).toMatch(/^[a-z ]+$/);
    for (const w of Object.values(REPORTED)) expect(w).not.toMatch(/usual/);
  });
});

describe("the words: the weather's sentence gives the figures the map draws, or is not said", () => {
  /** Made up: rain of `mm` an hour at `h` on 8 December 2026 in this city, 18 °C and still. */
  const said = (h: number, mm: number) => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE), now = at('2026-12-08', h, CITY.timeZone);
    store.setEnv({ key: 'weather', value: { tempC: 18, feelsC: 18, precipMmH: mm, gustMps: 3, windMps: 2 }, t: now - 5 * 60e3, source: 'weather-now', basis: 'observed' });
    const r = hour.tick(now)!; return { r, text: store.observations.get('movement:weather')?.text };
  };
  const drawn = (r: MovementReading) => new Set((['commute', 'utility', 'recreation'] as const).map((k) => Math.round((1 - (r.walk[k] ?? 1)) * 100)));
  it('says at 5:55 am in 1 mm an hour the share fewer the map draws, the light named in it, where before it gave the rain\'s alone (23% fewer where the map drew 4%)', () => {
    const { r, text } = said(5 + 55 / 60, 1);
    const figures = [...(text ?? '').matchAll(/(\d+)% fewer/g)].map((m) => +m[1]);
    expect(figures.length).toBeGreaterThan(0);
    for (const f of figures) expect(drawn(r).has(f), `${f}% in "${text}" against ${JSON.stringify(r.walk)}`).toBe(true);
    expect(text).toMatch(/\. Rain, 1 mm an hour; lighter than usual at this time of day\.$/);
  });
  it('says nothing where the map draws under 15% fewer for every purpose, whatever the rain alone would do', () => {
    for (const [h, mm] of [[5 + 55 / 60, 0.2], [8.5, 0.2], [13, 0.15]] as const) {
      const { r, text } = said(h, mm);
      if (Math.min(r.walk.commute ?? 1, r.walk.utility ?? 1, r.walk.recreation ?? 1) >= 0.85) expect(text, `${h} ${mm}`).toBeUndefined();
    }
    const { r, text } = said(8.5, 3);
    expect(text).toBe(`The map draws ${Math.round((1 - r.walk.commute!) * 100)}% fewer people walking for commuting and errands, and ${Math.round((1 - r.walk.recreation!) * 100)}% fewer for leisure. Rain, 3 mm an hour.`);
  });
});

describe("the words: the fuller and the ground's sentences name their sources", () => {
  it.runIf(CITY.id === 'sydney')("gives a line's fuller sentence the feed its buses are from (made up: eight buses on route 616X at 8:40 am, all at standing room)", () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null, feedFullness: madeUpFullness }, HERE), t0 = at('2026-12-08', 8 + 40 / 60, CITY.timeZone), w = tables.stations.stations.find((s) => s.id === 'bus:2000142')!;
    const buses = Array.from({ length: 8 }, (_, i) => ({ id: `tfnsw-buses:616-${i}`, kind: 'bus', source: 'tfnsw-buses', lat: w.lat + 0.02 + i * 0.001, lon: w.lon, speed: 8, label: 'Route 616X', t: t0, basis: 'observed', props: { route: '2504_616X', occupancy: 'STANDING_ROOM_ONLY' } }) as Entity);
    store.setEntities('tfnsw-buses', 'all', buses); hour.tick(t0);
    expect([...store.observations.values()].filter((o) => o.id.startsWith('movement:full:')).map((o) => o.sources)).toEqual([['tfnsw-buses']]);
  });
  const ground = (tables.stations.venues ?? []).find((g) => g.capacity && tables.stations.stations.some((x) => (x as { venues?: { id: string }[] }).venues?.some((v) => v.id === g.id)));
  it.runIf(!!ground)("gives a ground's sentence the feed that gave the fixture, and the fixture as what it is based on (made up: Home v Away at 7:30 pm)", () => {
    const start = at('2026-12-12', 19.5, CITY.timeZone), store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE);
    store.setEvents('fixtures', 'all', [{ id: 'fixtures:m', kind: 'sports', source: 'fixtures', title: 'Home v Away', place: ground!.name, lat: ground!.lat, lon: ground!.lon, t: start - 86400e3, start, severity: 1 } as CityEvent]);
    hour.tick(start - 30 * 60e3);
    expect([...store.observations.values()].filter((o) => o.id.startsWith('movement:ground:')).map((o) => [o.sources, o.evidence])).toEqual([[['fixtures'], ['fixtures:m']]]);
  });
});

describe("the words: an hour on the nights the clocks change", () => {
  const span = (date: string, h: number, more = 0) => hourSpan(at(date, h, CITY.timeZone) + more, CITY.timeZone);
  it('says the hour the clocks go forward from 1 am as one hour, where it read "from 1 to 3 am" (Sunday 4 October 2026)', () => {
    expect(span('2026-10-04', 1)).toBe('in the hour from 1 am');
    expect(span('2026-10-04', 0)).toBe('from midnight to 1 am');
    expect(span('2026-10-04', 3)).toBe('from 3 to 4 am');
  });
  it('tells the two hours from 2 am apart as the clocks go back, where the first read "from 2 to 2 am" (Sunday 4 April 2027)', () => {
    // the clock reads 2 am at 15:00 UTC (daylight saving time, UTC+11) and again at 16:00 UTC (standard time, UTC+10)
    expect(hourSpan(Date.UTC(2027, 3, 3, 15), CITY.timeZone)).toBe('in the hour from 2 am daylight saving time');
    expect(hourSpan(Date.UTC(2027, 3, 3, 16), CITY.timeZone)).toBe('in the hour from 2 am standard time');
    expect(span('2027-04-04', 1)).toBe('from 1 to 2 am');
    expect(span('2027-04-04', 3)).toBe('from 3 to 4 am');
  });
  it('says an ordinary hour as before', () => {
    expect([span('2026-12-07', 23), span('2026-12-08', 11), span('2026-12-08', 12), span('2026-12-08', 7)]).toEqual(['from 11 pm to midnight', 'from 11 am to noon', 'from noon to 1 pm', 'from 7 to 8 am']);
  });
});

describe("the lesser findings: a new train id is the train an ended one ran in as only where the two are as long", () => {
  const S = new Stations(tables.stations);
  it.runIf(CITY.id === 'sydney')('counts a new id at rest at Central where the id that ended there had another number of cars, and takes it for that id where they had the same', () => {
    const central = [...S.byId.values()].find((p) => p.station.name === 'Central Station' && p.adapters.has('tfnsw-trains'))!, t0 = Date.UTC(2026, 11, 7, 21);
    /** Made up: a T1 train of `cars` cars, on its way 3 km off or at Central's place. */
    const train = (id: string, cars: number, here: boolean, t: number): Fix => fixOf({ id: `tfnsw-trains:${id}`, kind: 'suburban', source: 'tfnsw-trains', lat: central.station.lat + (here ? 0 : 0.03), lon: central.station.lon, t, label: 'T1', basis: 'observed', props: { line: 'T1 Western Line', cars } } as Entity);
    const run = (cars: number) => {
      const w = new ArrivalWatch(S), out: string[] = []; let t = t0;
      const look = (fs: Fix[]) => { out.push(...w.observe(t, fs).filter((a) => a.station === central.station.id).map((a) => a.vehicle.split(':')[1])); t += 15e3; };
      look([train('a', 8, false, t)]);
      for (let i = 0; i < 4; i++) look([train('a', 8, true, t0 + 15e3)]);
      // a's trip ends; b, a new id, is first seen at rest there a look later
      for (let i = 0; i < 8; i++) look([train('b', cars, true, t0 + 90e3)]);
      return out;
    };
    expect(run(8)).toEqual(['a']);
    expect(run(6)).toEqual(['a', 'b']);
  });
  it.runIf(CITY.id === 'sydney')("counts at Central the new ids the cars tell apart on the morning of 8 December (recorded, a look every 20 s: 219 against 229 timetabled with the Metro, 209 without the cars; 233 and 223 under round 4's hold)", () => {
    const frames = trainFrames(), w = new ArrivalWatch(S), central = [...S.byId.values()].find((p) => p.station.name === 'Central Station' && p.adapters.has('tfnsw-trains'))!;
    const n = frames.flatMap((f) => w.observe(f.t, f.entities.map(fixOf))).filter((a) => a.station === central.station.id).length;
    // the trains alone (the fixture keeps no Metro, 40 more): 179 with the cars, 169 without
    expect(n).toBeGreaterThanOrEqual(175);
    console.log(`Central, the trains alone: ${n}`);
  });
});

describe("the lesser findings: a restart writes no second history row for its block, and no reading runs past midnight", () => {
  it('writes one row for the block from 8:30 across a restart at 8:31 (made up: a quiet morning)', () => {
    const dir = mkdtempSync(join(tmpdir(), 'hour-restart-')), path = join(dir, 'h.db'), t0 = at('2026-12-08', 8.5, CITY.timeZone);
    try {
      const run = (from: number, to: number) => {
        const db = new Db(path), store = new Store(), hour = new PresentHour(store, db, { ...tables, drawn: null }, HERE), seen = new Map<string, string>();
        for (let t = from; t <= to; t += 15e3) { hour.tick(t); if ((t - t0) % 60e3 === 0) db.writeEvents(store, seen); }
        db.close();
      };
      run(t0, t0 + 45e3); run(t0 + 60e3, t0 + 6 * 60e3);
      const db = new Db(path), rows = (db.db.prepare("select t from env where key = 'movement' order by t").all() as { t: number }[]).map((r) => (r.t - t0) / 1000); db.close();
      expect(rows).toEqual([0, 300]);
    } finally { rmSync(dir, { recursive: true, force: true }); }
  });
  it('ends the reading made at 23:59:50 at midnight, where it said Friday until 00:00:20 (made up: Friday 11 December 2026)', () => {
    const store = new Store(), db = new Db(':memory:'), hour = new PresentHour(store, db, { ...tables, drawn: null }, HERE), seen = new Map<string, string>(), midnight = at('2026-12-12', 0, CITY.timeZone);
    const r = hour.tick(midnight - 10e3)!;
    expect([r.day, r.until! - midnight]).toEqual(['weekday', 0]);
    expect(hour.tick(midnight - 40e3)!.until! - (midnight - 40e3)).toBe(2 * PERIOD);
    // the row history keeps for the block from 11:55 pm ends at midnight too
    hour.tick(midnight - 4 * 60e3); db.writeEvents(store, seen);
    const kept = JSON.parse((db.db.prepare("select body from env where key = 'movement'").get() as { body: string }).body).value as MovementReading;
    expect(kept.until).toBe(midnight);
    const next = hour.tick(midnight + 5e3)!; expect([next.day, next.until! - next.t]).toEqual(['saturday', 2 * PERIOD]);
  });
});

describe("the ground's crowd: its pulse carries the span its people arrive over, and stays in the reading through it", () => {
  const ground = (tables.stations.venues ?? []).find((g) => g.capacity && tables.stations.stations.some((x) => (x as { venues?: { id: string }[] }).venues?.some((v) => v.id === g.id)));
  const start = at('2026-12-12', 19.5, CITY.timeZone);
  const fixture = () => ({ id: 'fixtures:m', kind: 'sports', source: 'fixtures', title: 'Home v Away', place: ground!.name, lat: ground!.lat, lon: ground!.lon, t: start - 86400e3, start, severity: 1 } as CityEvent);
  it.runIf(!!ground)('times the pulse 45 minutes before the start with a span of 35, and sends it until 5 minutes before (made up: Home v Away at 7:30 pm)', () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE); store.setEvents('fixtures', 'all', [fixture()]);
    const at40 = hour.tick(start - 40 * 60e3)!.pulses.filter((p) => p.why.startsWith('going to '));
    expect(at40.length).toBeGreaterThan(0);
    for (const p of at40) { expect(p.t).toBe((start - 45 * 60e3) / 1000); expect(p.span).toBe(35 * 60); }
    expect(validateReading(hour.last!)).toEqual([]);
    expect(hour.tick(start - 5 * 60e3)!.pulses.some((p) => p.why.startsWith('going to '))).toBe(true);
    expect(hour.tick(start - 4 * 60e3)!.pulses.some((p) => p.why.startsWith('going to '))).toBe(false);
  });
  it.runIf(!!ground)("keeps the crowd's pulses outside the count at each station and the reading's cut, as trains keep arriving there (made up: a train a minute at each station serving the ground)", () => {
    const store = new Store(), hour = new PresentHour(store, null, { ...tables, drawn: null }, HERE); store.setEvents('fixtures', 'all', [fixture()]);
    const serving = tables.stations.stations.filter((x) => (x as { venues?: { id: string }[] }).venues?.some((v) => v.id === ground!.id));
    const kind = (s: typeof serving[number]) => s.modes[0], src = (s: typeof serving[number]) => s.feeds[0]?.adapter ?? 'made-up';
    let r: ReturnType<PresentHour['tick']> = null;
    for (let m = -30; m <= -20; m++) {
      const t = start + m * 60e3;
      // a vehicle on its way, then at rest at each serving station: an arrival each minute
      store.setEntities('made-up', 'all', serving.map((s, i) => ({ id: `made-up:${m}-${i}`, kind: kind(s), source: src(s), lat: s.lat + 0.02, lon: s.lon, speed: 8, label: '', t: t - 30e3, basis: 'observed', props: {} }) as Entity)); hour.tick(t - 30e3);
      store.setEntities('made-up', 'all', serving.map((s, i) => ({ id: `made-up:${m}-${i}`, kind: kind(s), source: src(s), lat: s.lat, lon: s.lon, speed: 0, label: '', t, basis: 'observed', props: {} }) as Entity)); r = hour.tick(t);
    }
    const grounds = r!.pulses.filter((p) => p.why.startsWith('going to ')), byStation = new Map<string, number>();
    for (const p of r!.pulses) if (!p.why.startsWith('going to ')) byStation.set(p.station, (byStation.get(p.station) ?? 0) + 1);
    // every serving station has its two latest trains' pulses, timed after the crowd's, and the crowd's besides
    expect(Object.fromEntries(byStation)).toEqual(Object.fromEntries(serving.map((s) => [s.id, PER_STATION])));
    expect(grounds.map((p) => p.station).sort()).toEqual(serving.map((s) => s.id).sort());
    expect(grounds.every((g) => r!.pulses.some((p) => p.station === g.station && p !== g && p.t > g.t))).toBe(true);
  });
  it('bounds the span from 1 s to two hours', () => {
    const r = { t: 0, until: 30e3, day: 'weekday', school: true, sun: [6, 18], walk: {}, ride: {}, field: {}, pulses: [{ station: 'x', t: 1, n: 1, span: 0, why: 'w' }, { station: 'x', t: 1, n: 1, span: 7201, why: 'w' }, { station: 'x', t: 1, n: 1, span: 2100, why: 'w' }] } as unknown as MovementReading;
    expect(validateReading(r)).toEqual(['pulses[0].span: 0 is not 1 to 7200', 'pulses[1].span: 7201 is not 1 to 7200']);
  });
});
