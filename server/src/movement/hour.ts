/** The present hour (docs/ACTIVE_TRAVEL_PLAN.md, part 3; workstream L): every 15 s, the env reading `movement` the page reads as
 *  it reads the weather (shared/movement/shapes.ts MovementReading), and the few sentences it supports.
 *
 *  It reads the store and the tables, and nothing else: no provider, no key. The vehicles and counters are the entities other
 *  adapters put in the store; the weather is the env reading `weather`; the tables are shared/movement/<id>/ (stations.json,
 *  school-days.json, holidays.json) and shared/movement/parameters.json. What it keeps between runs (the lines' running
 *  fullness, the last hours' rain) is in the history's kv table. It runs only where the baked city names its typical week
 *  (`loadTables`). */
import { CITY } from '../../../shared/city.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import type { Observation } from '../../../shared/model.ts';
import { forField, when, type FeedDown, type FieldCounter } from '../../../shared/movement/quality.ts';
import { NO_READING, type Field, type Mode, type MovementReading, type Pulse } from '../../../shared/movement/shapes.ts';
import { validateReading } from '../../../shared/movement/validate.ts';
import type { Db } from '../core/db.ts';
import type { Store } from '../core/store.ts';
import { ArrivalWatch, VEHICLES, fixOf, type Arrival, type Fix } from './arrivals.ts';
import { conditionsNow, RainMemory, type WeatherNow, type WeatherPart } from './conditions.ts';
import type { WeatherRow } from '../../../shared/movement/parameters.ts';
import { at, darkYear, dayOf, kindOf, local, today, type Day, type Today } from './day.ts';
import { ageTrust, buildField, COUNTER_REACH, counterRatio, densest, VEHICLE_REACH, vehicleAgeTrust, type Point } from './field.ts';
import { FullnessBook } from './fullness.ts';
import { AFTER, groundPulses, KEEP, MOST, PER_STATION, vehiclePulse } from './pulses.ts';
import { Stations, type DayKind } from './stations.ts';
import { loadTables, type Tables } from './tables.ts';

/** One vehicle's fullness at one stop is weak evidence: many make a cell's trust (field.ts). */
export const ARRIVAL_TRUST = 0.2;
/** A vehicle's fullness is kept for the field this long, ms. */
const VEHICLE_KEEP = 45 * 60e3;
const KV = { fullness: 'movement:fullness', rain: 'movement:rain' };
/** The weather reading is the present for this long after its time, ms: the bound weather-now itself sets on an observation
 *  it gives as current (server/src/adapters/env/weather.ts). A feed silent longer is read as no weather. */
export const WEATHER_AGE = 100 * 60e3;
/** How often the server makes a reading, ms (main.ts); a reading is true for two of these (MovementReading.until). */
export const PERIOD = 15e3;
/** The reading goes to the history's env table at most once in each block this long, ms (core/db.ts historyOf). */
export const HISTORY_EVERY = 5 * 60e3;
/** The hour a counter counted ends at the last whole hour of the city's clock at or before its entity's time: the count lines
 *  and Casey's counters are timed at the hour's end, a counted pedestrian counter at its newest quarter's, its count the
 *  newest clock hour whole by then (melbourne-sensors.ts `latestQuarter`). The hour begins this long, ms, before its end. */
const COUNTED = 3600e3;
/** The hour a counter counted: when it began, and its day by the city's clock (after midnight, the day before's). */
export interface CountedHour { start: number; day: Day; kind: DayKind; /** 0 Sunday */ weekday: number; hour: number }

export { loadTables, readTables, type Tables } from './tables.ts';

interface Held { pulse: Pulse; at: number; /** a ground's pulse: the fixture it is for, its start, and the event and the feed that gave it */ fixture?: string; start?: number; event?: string; source?: string }
interface VehiclePoint { x: number; z: number; ratio: number; t: number; kind: string }
/** A vehicle's latest fullness on its line, as the feed (`source`) last showed it. */
interface Report { t: number; line: string; kind: string; category: string; source: string }
/** A line's reports are kept this long, ms, for its sentence. */
const REPORT_KEEP = 20 * 60e3;
/** When a line's fuller sentence is said: `least` of its vehicles in the feed in the last 20 minutes or more, the share of them
 *  at standing room only `margin` or more above the share the feed itself usually reports for the line at that hour and kind
 *  of day (feed-fullness.json), and `chance` or less the chance that so many of them would report it were each a draw at the
 *  usual share (taken as 0.5% at least); the usual counted over `days` days or more and `seen` vehicles or more. Against the
 *  provider's model's share, on the morning of 8 December (80 minutes of Sydney's feeds), the same `least`, `margin` and
 *  `chance` said 8 sentences on 5 lines (handoff-hour.md, round 4, B: the rule beside its neighbours); against the feed's own
 *  usual they wait for its tally (round 5). */
export const FULLER = { least: 8, margin: 0.3, chance: 0.01, days: 3, seen: 40 };

export class PresentHour {
  readonly stations: Stations;
  readonly watch: ArrivalWatch;
  readonly book: FullnessBook;
  private rain: RainMemory;
  private shares: { year: number; v: [number, number][] } = { year: 0, v: [] };
  private pulses: Held[] = [];
  private vehicles: VehiclePoint[] = [];
  /** by the line a visitor knows ("Route 333", "M1"), each vehicle's latest word on its fullness in the feed */
  private reports = new Map<string, Map<string, Report>>();
  private written = new Map<string, string>();
  private keptAt = 0;
  private toldAt = Date.now();
  private problems = '';
  private failed = '';
  private toldYear = 0;
  /** the reading in the store, while it is one that was made (not withdrawn) */
  private served: MovementReading | null = null;
  private toldBad = 0;
  /** the last reading made, for tests and the hand-over's checks */
  last: MovementReading | null = null;
  constructor(private store: Store, private db: Db | null, readonly tables: Tables, private place = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone }) {
    this.stations = new Stations(tables.stations);
    this.watch = new ArrivalWatch(this.stations);
    this.book = new FullnessBook(tables.stations.fullness, kv(db, KV.fullness));
    this.rain = RainMemory.from(kv(db, KV.rain));
    // to history once a five-minute block, without its pulses: a pulse lives four minutes (pulses.ts KEEP), and the row is
    // drawn for longer. /api/history/context gives the newest row at or before the block's start, which is the block before's
    // (the row is made with the server's first minute in its block, up to 45 s in), and the page asks again only once playback
    // has moved five minutes (clock.ts); so the row ends two blocks and a period after its own, and playback always has a
    // reading, at most about a quarter of an hour old (the page draws none past its `until`, people.ts `readingAt`). Never
    // past the city's midnight: the next day's first rows say their own day.
    db?.historyOf?.('movement', { every: HISTORY_EVERY, form: (r) => ({ ...r, value: { ...(r.value as MovementReading), pulses: [], until: Math.min((Math.floor(r.t / HISTORY_EVERY) + 3) * HISTORY_EVERY + PERIOD, this.midnightAfter(r.t)) } }) });
  }

  /** The reading for `now`, or null where it breaks the contract or fails: said once in the server's log, and the next tick
   *  tries again. A reading the store holds past its end (`until`) with none made since is withdrawn. */
  tick(now = Date.now()): MovementReading | null {
    let r: MovementReading | null = null;
    try { r = this.read(now); } catch (e) {
      const m = String((e as Error)?.stack ?? e).split('\n').slice(0, 3).join(' '); if (m !== this.failed) console.error(`movement: the reading failed and is not sent: ${m}`); this.failed = m;
    }
    if (!r) this.withdraw(now);
    return r;
  }

  /** Where no reading has been made since the last one's end, put in its place one with nothing in it, ending as it is made:
   *  the page draws its usual, and nothing old is drawn as now. */
  private withdraw(now: number) {
    const s = this.served; if (!s || now < (s.until ?? s.t)) return;
    this.served = null;
    console.error(`movement: no reading made since ${new Date(s.t).toISOString()}: the last is withdrawn`);
    this.store.setEnv({ key: 'movement', value: { t: now, until: now, day: s.day, school: s.school, sun: s.sun, ...structuredClone(NO_READING) }, t: now, source: 'movement', basis: 'estimated' });
  }

  private read(now: number): MovementReading | null {
    if (this.shares.year !== new Date(now).getUTCFullYear()) this.shares = { year: new Date(now).getUTCFullYear(), v: darkYear(new Date(now).getUTCFullYear(), this.place) };
    const T = today(now, this.place, this.tables.holidays, this.tables.school, this.shares.v), hour = Math.floor(T.hour);
    this.pastTables(+T.date.slice(0, 4));
    // the weather only while it is the present: a reading older than weather-now calls current is none
    const w = this.store.envs.get('weather'), weather = w && now - w.t <= WEATHER_AGE ? (w.value as WeatherNow) : undefined;
    this.rain.add(now, weather?.precipMmH ?? weather?.rainMmH);
    const { walk, ride, weather: part } = conditionsNow(this.tables.P, { weather, rain2h: this.rain.last2h(now), hour: T.hour, dark: T.dark, darkShare: T.darkShare, normal: this.tables.normal });

    // vehicles: arrivals, their fullness, their pulses
    // each entity, arrival and event on its own: one that cannot be read costs itself, not the reading
    const ents = [...this.store.entities.values()];
    const fixes: Fix[] = []; for (const e of ents) if (e && VEHICLES.has(e.kind)) try { fixes.push(fixOf(e)); } catch { this.watch.bad++; }
    const arrivals = this.watch.observe(now, fixes);
    // every vehicle on a line the feed shows with its fullness, wherever it is, by its latest word: the fuller sentence's
    for (const f of fixes) try { if (f.occupancy) { const line = this.book.lineOf(f.route, f.label); if (line) { const name = lineName(f.kind, line); (this.reports.get(name) ?? this.reports.set(name, new Map()).get(name)!).set(f.id, { t: f.t ?? now, line, kind: f.kind, category: f.occupancy, source: f.source }); } } } catch { this.watch.bad++; }
    for (const a of arrivals) try { this.arrive(a, T.kind, hour, now); } catch { this.watch.bad++; }
    // the pulses held, past their keeping dropped first, so that a fixture held from a week before stands in for none now: a
    // vehicle's KEEP after its time, a ground's until AFTER past its span's end
    const kept = (at: number, span = 0) => (span ? now - at <= span * 1000 + AFTER : now - at <= KEEP) && at - now <= 60 * 60e3;
    this.pulses = this.pulses.filter((h) => kept(h.at, h.pulse.span));
    for (const e of this.store.events.values()) {
      let gs: ReturnType<typeof groundPulses> = []; try { gs = groundPulses(this.tables.stations, [e], now, this.place.timeZone, (lat, lon) => [toX(lon), toZ(lat)]); } catch { continue; }
      for (const g of gs) if (Number.isFinite(g.pulse.n) && Number.isFinite(g.pulse.t) && kept(g.pulse.t * 1000, g.pulse.span) && !this.pulses.some((h) => h.pulse.station === g.pulse.station && h.fixture === g.fixture && h.start === e.start)) this.pulses.push({ pulse: g.pulse, at: g.pulse.t * 1000, fixture: g.fixture, start: e.start, event: e.id, source: e.source });
    }
    if (this.watch.bad && now - this.toldBad >= 3600e3) { this.toldBad = now; console.warn(`movement: ${this.watch.bad} vehicle${this.watch.bad > 1 ? 's' : ''} left out in the last hour, what the feed gave of them unreadable`); this.watch.bad = 0; }
    this.vehicles = this.vehicles.filter((v) => now - v.t <= VEHICLE_KEEP);
    for (const [k, m] of this.reports) { for (const [id, r] of m) if (now - r.t > REPORT_KEEP) m.delete(id); if (!m.size) this.reports.delete(k); }
    // the newest few vehicles' at each station, oldest first: the page draws the last pulse it reads on each of a station's
    // streams; and every ground's, outside that count and MOST's cut, so that the trains into a ground's station do not push
    // its crowd out
    const drawn = this.tables.drawn, each = new Map<string, Held[]>(), grounds: Held[] = [];
    for (const h of this.pulses) if (!drawn || drawn.has(h.pulse.station)) { if (h.fixture) grounds.push(h); else (each.get(h.pulse.station) ?? each.set(h.pulse.station, []).get(h.pulse.station)!).push(h); }
    const vehicles = [...each.values()].flatMap((l) => l.sort((a, b) => a.at - b.at).slice(-PER_STATION)).sort((a, b) => a.at - b.at).slice(-MOST);
    const sent = [...vehicles, ...grounds].sort((a, b) => a.at - b.at), pulses = sent.map((h) => h.pulse);

    // the field: counters (quality.ts forField) and vehicles' fullness
    // A counter whose hour counted fell on a public holiday stays out: its usual is the working day's (the counts table keeps
    // no holidays, _quality.ts), and the reading and the page take a holiday as a Sunday (day.ts, people.ts), so a ratio
    // against it would multiply the wrong day's usual. The day is the hour counted's, not now's: after midnight, the day before.
    const { counters: all, down } = fieldOf(ents), field: Partial<Record<Mode, Field>> = {}, from: Record<Mode, string[]> = { walk: [], ride: [] }, aside: Partial<Record<Mode, string>> = {};
    const holiday = (c: FieldCounter) => this.countedHour(c)?.day === 'holiday', counters = all.filter((c) => !holiday(c));
    for (const mode of ['walk', 'ride'] as const) {
      const pts: Point[] = [], kindOf = new Map<Point, string>();
      const out = all.filter((c) => c.mode === mode && c.trust && c.count !== null && c.usual !== null && holiday(c)).length; if (out) aside[mode] = `${out} counter${out > 1 ? 's' : ''} left out, their hour counted a public holiday's and their usual a working day's`;
      for (const c of counters) {
        if (c.mode !== mode || !c.trust || c.count === null || c.usual === null || ![c.lat, c.lon, c.count, c.usual].every(Number.isFinite)) continue;
        const e = this.store.entities.get(c.id), trust = c.trust * ageTrust(now - (e?.t ?? now)); if (trust <= 0.01) continue;
        pts.push({ x: toX(c.lon), z: toZ(c.lat), ratio: counterRatio(c.count, c.usual), trust, reach: COUNTER_REACH[mode], from: 1 });
      }
      if (mode === 'walk') for (const v of this.vehicles) { const p: Point = { x: v.x, z: v.z, ratio: v.ratio, trust: ARRIVAL_TRUST * vehicleAgeTrust(now - v.t), reach: VEHICLE_REACH, from: 2 }; pts.push(p); kindOf.set(p, KIND_ONE[v.kind] ?? v.kind); }
      // what the field is from, counted after the densest 10 km is kept
      const { kept, left } = densest(pts), f = buildField(kept); if (f) field[mode] = f;
      const n = kept.filter((p) => p.from === 1).length, vs = kept.filter((p) => p.from === 2);
      // the kinds most first (by name where as many), so the words do not change order as vehicles come and go
      const many = new Map<string, number>(); for (const p of vs) many.set(kindOf.get(p)!, (many.get(kindOf.get(p)!) ?? 0) + 1);
      const kinds = [...many].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).map(([k]) => k);
      if (n) from[mode].push(`${n} counter${n > 1 ? 's' : ''}`);
      if (vs.length) from[mode].push(`the fullness of ${vs.length} ${kinds.length > 1 ? kinds.slice(0, -1).join(', ') + ' and ' + kinds.at(-1) : kinds[0]} arrival${vs.length > 1 ? 's' : ''}`);
      const far = left.filter((p) => p.from === 1).length; if (far) aside[mode] = [aside[mode], `${far} counter${far > 1 ? 's' : ''} beyond 10 km left out`].filter(Boolean).join('; ');
    }
    // each mode's why: the weather's, then the field's sources, then the feeds stepped down, each said once
    const downs = this.downWords(down, all, now);
    const say = (m: Mode, now: { why?: string }) => {
      const words = [now.why, field[m] ? `field from ${from[m].join(' and ')}` : '', aside[m], downs[m]].filter(Boolean).join('; ');
      return words ? { ...now, why: words } : now;
    };
    // true for two periods, and never past midnight: the next day's reading says its own day and school
    const reading: MovementReading = { t: now, until: Math.min(now + 2 * PERIOD, this.midnightAfter(now)), day: T.day, school: T.school, sun: T.sun, walk: say('walk', walk), ride: say('ride', ride), field, pulses };

    const problems = validateReading(reading).join('; ');
    if (problems) { if (problems !== this.problems) console.error(`movement: the reading breaks the contract and is not sent: ${problems}`); this.problems = problems; return null; }
    this.store.setEnv({ key: 'movement', value: reading, t: now, source: 'movement', basis: 'estimated' }); this.served = reading;
    this.sentences(reading, T, counters, down, sent, now, weather && w ? { source: w.source, walk: part.walk } : undefined);
    // stop names the feeds gave that stations.json does not carry: said once an hour in the server's log, for S to add
    if (now - this.toldAt >= 3600e3) { this.toldAt = now; if (this.watch.unmatched.size) { console.log(`movement: stop names no station carries in the last hour: ${[...this.watch.unmatched].sort((a, b) => b[1] - a[1]).slice(0, 30).map(([k, n]) => `${k} (${n})`).join('; ')}`); this.watch.unmatched.clear(); } }
    if (now - this.keptAt > 5 * 60e3) { this.keptAt = now; try { this.db?.kvSet(KV.fullness, this.book.kept()); this.db?.kvSet(KV.rain, this.rain); } catch { /* history optional */ } }
    return (this.last = reading);
  }

  /** The next midnight of the city's clock after `ms`, ms: where the day, and with it the reading's day and school, changes. */
  private midnightAfter(ms: number): number {
    const d = local(ms, this.place.timeZone).date; if (this.midnight.date === d) return this.midnight.at;
    const [y, m, day] = d.split('-').map(Number), next = new Date(Date.UTC(y, m - 1, day + 1)).toISOString().slice(0, 10);
    this.midnight = { date: d, at: at(next, 0, this.place.timeZone) }; return this.midnight.at;
  }
  private midnight = { date: '', at: 0 };

  /** An instant as a sentence's id carries it, by the city's clock: 2026-12-07T23:00. */
  private stamp(ms: number): string { const l = local(ms, this.place.timeZone), m = Math.round(l.hour * 60); return `${l.date}T${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; }

  /** The hour a counter counted, from its entity's time (COUNTED); undefined where the store holds no entity for it. */
  countedHour(c: { id: string }): CountedHour | undefined {
    const e = this.store.entities.get(c.id); if (!e || !Number.isFinite(e.t)) return undefined;
    // the counters share a few times and fewer hours: each worked out once (the city's clock is the dear part)
    const seen = this.ends.get(e.t); let end = seen;
    if (end === undefined) { const h = local(e.t, this.place.timeZone).hour; end = e.t - (e.t % 1000) - Math.round((h - Math.floor(h)) * 3600) * 1000; if (this.ends.size > 200) this.ends.clear(); this.ends.set(e.t, end); }
    const start = end - COUNTED, known = this.hours.get(start); if (known) return known;
    const l = local(start, this.place.timeZone), d = dayOf(l.date, l.weekday, this.tables.holidays).day, h: CountedHour = { start, day: d, kind: kindOf(d), weekday: l.weekday, hour: Math.floor(l.hour) };
    if (this.hours.size > 200) this.hours.clear();
    this.hours.set(start, h); return h;
  }
  private hours = new Map<number, CountedHour>();
  private ends = new Map<number, number>();

  /** Say once a year, in the server's log, where the year lies past the holidays or the school terms the tables give: its
   *  public holidays are then taken as ordinary days, and none of its days as a school day. */
  private pastTables(year: number) {
    if (this.toldYear === year) return; this.toldYear = year;
    const h = this.tables.holidays, s = this.tables.school, dir = `shared/movement/${CITY.id}`;
    if (h && !h.years.includes(year)) console.warn(`movement: ${dir}/holidays.json covers ${h.years.join(', ') || 'no year'}: ${year}'s public holidays are taken as ordinary days`);
    if (s && !s.terms.some((t) => t.first.startsWith(String(year)) || t.last.startsWith(String(year)))) console.warn(`movement: ${dir}/school-days.json has no term in ${year}: none of its days is taken for a school day`);
  }

  /** One arrival: its fullness against its line's usual (and into it), its pulse, and its point for the field. */
  private arrive(a: Arrival, day: DayKind, hour: number, now: number) {
    const p = this.stations.byId.get(a.station); if (!p) return;
    let full: { ratio: number } | undefined;
    const occ = a.fix.occupancy;
    if (occ) {
      const line = this.book.lineOf(a.fix.route, a.fix.label);
      if (line) {
        const ag = this.book.against(a.fix.kind, line, day, hour, occ, now);
        this.book.observe(line, day, hour, occ, now);
        if (ag) { full = { ratio: ag.ratio }; this.vehicles.push({ x: p.x, z: p.z, ratio: ag.ratio, t: a.t, kind: a.fix.kind }); }
      }
    }
    const pulse = vehiclePulse(p.station, a, day, hour, this.place.timeZone, full);
    if (pulse) this.pulses.push({ pulse, at: a.t });
  }

  /** The feeds of counters that have stepped down, by the mode their counters count, named with since when ("the City of
   *  Melbourne's pedestrian counters impaired since 2 pm on 18 November"). */
  private downWords(down: FeedDown[], counters: { source: string; mode: Mode }[], now: number): Partial<Record<Mode, string>> {
    const out: Partial<Record<Mode, string[]>> = {};
    for (const d of down) {
      const modes = [...new Set(counters.filter((c) => c.source === d.id).map((c) => c.mode))];
      for (const m of modes.length ? modes : (['walk', 'ride'] as Mode[])) (out[m] ??= []).push(`${d.name.replace(/^The /, 'the ')} ${downState(d, now)}`);
    }
    return Object.fromEntries(Object.entries(out).map(([m, l]) => [m, l!.join('; ')]));
  }

  /** The sentences the reading supports (Observations), each marked as what it is. The feed shows the mark ("Coincidence in
   *  the data", "Inferred"), so the words say what is so, once, and add no disclaimer (the site's words, docs/ACTIVE_TRAVEL_PLAN.md). */
  private sentences(r: MovementReading, T: Today, counters: ReturnType<typeof forField>['counters'], down: FeedDown[], sent: Held[], now: number, weather?: { source: string; walk: WeatherPart }) {
    const out: Observation[] = [], base = { t: now, lat: undefined, lon: undefined, expires: now + 90e3 };
    // counters against their usual: observed, and only where they are counted; the hour most of them counted, named, against
    // the mean of that hour on that day of the week (after midnight, the day before's), and only where the difference is
    // 15% or more and beyond twice what that hour of the week ordinarily varies by. Until the counts table carries both,
    // nothing is said: set against the weekday's usual, Monday and Friday nights differ by 15% in 88 to 98% of weeks.
    const week = this.tables.week;
    for (const mode of week ? (['walk', 'ride'] as const) : []) {
      const fresh = counters.filter((c) => c.mode === mode && c.trust && c.count !== null && c.usual !== null && c.usual >= 20 && ageTrust(now - (this.store.entities.get(c.id)?.t ?? now)) >= 1);
      const by = new Map<number, { h: CountedHour; cs: FieldCounter[] }>();
      for (const c of fresh) { const h = this.countedHour(c); if (h) (by.get(h.start) ?? by.set(h.start, { h, cs: [] }).get(h.start)!).cs.push(c); }
      const { h, cs } = [...by.values()].sort((a, b) => b.cs.length - a.cs.length || b.h.start - a.h.start)[0] ?? { cs: [] };
      if (!h) continue;
      const ms = cs.map((c) => ({ c, m: week!.mean(c.id, mode, h.weekday, h.hour) })).filter((x): x is { c: FieldCounter; m: number } => x.m !== undefined && x.m >= 20);
      if (ms.length < 3) continue;
      const sum = ms.reduce((a, x) => a + x.c.count!, 0), usual = ms.reduce((a, x) => a + x.m, 0), ratio = sum / usual;
      // the spread of their total: each feed's, on its counters' share of the mean, the feeds taken as independent
      const feeds = new Map<string, number>(); for (const x of ms) feeds.set(x.c.source, (feeds.get(x.c.source) ?? 0) + x.m);
      const sds = [...feeds].map(([f, m]) => (week!.spread(f, mode, h.weekday, h.hour) ?? NaN) * m);
      if (sds.some((v) => !Number.isFinite(v))) continue;
      const spread = Math.sqrt(sds.reduce((a, v) => a + v * v, 0)) / usual;
      if (Math.abs(ratio - 1) < 0.15 || Math.abs(ratio - 1) <= 2 * spread) continue;
      // the hour's own sentence: its id carries the hour, so each hour's has its own time in the feed and its own row in history
      out.push({ ...base, id: `movement:counters:${mode}:${this.stamp(h.start)}`, kind: 'movement', certainty: 'observed', weight: Math.min(0.6, 0.25 + Math.abs(Math.log(ratio))),
        text: `${ms.length} ${mode === 'walk' ? 'pedestrian' : 'bicycle'} counters counted ${sum.toLocaleString('en-AU')} ${mode === 'walk' ? 'people' : 'riders'} ${hourSpan(h.start, this.place.timeZone)}, ${Math.round(Math.abs(ratio - 1) * 100)}% ${ratio < 1 ? 'fewer' : 'more'} than the usual ${Math.round(usual).toLocaleString('en-AU')} for that hour on a ${WEEKDAY[h.weekday]}.`,
        evidence: ms.slice(0, 12).map((x) => x.c.id), sources: [...feeds.keys()] });
    }
    // a feed of counters stepped down: observed
    for (const d of down) out.push({ ...base, id: `movement:down:${d.id}`, kind: 'movement', certainty: 'observed', weight: 0.15,
      text: `${d.name} ${downState(d, now)}.`, evidence: [], sources: [d.id] });
    // the weather's multipliers: what the map draws, inferred from the research the parameters rest on, and the one place the
    // weather is said (the counters' sentence says what they counted, and nothing of the weather). Only on a weather reading
    // that is the present; "fewer" only of the purposes the map draws fewer for and the weather is a cause of, and only where
    // it draws 15% fewer or more for one of them. Its figures are what the map draws (the reading's multipliers, the light
    // in them); what holds follows without figures, the light named where it is not the hour's usual, since it is in them.
    if (weather?.walk.why) {
      const rows = (['commute', 'utility', 'recreation'] as const).filter((k) => weather.walk.rows[k] < 0.995 && (r.walk[k] ?? 1) < 0.995);
      if (rows.length && Math.min(...rows.map((k) => r.walk[k] ?? 1)) < 0.85) {
        const by = new Map<number, WeatherRow[]>(); for (const k of rows) { const p = Math.round((1 - r.walk[k]!) * 100); (by.get(p) ?? by.set(p, []).get(p)!).push(k); }
        const drawn = [...by].map(([p, ks], i) => `${p}% fewer${i ? '' : ' people walking'}${ks.length === 3 ? '' : ' for ' + purposes(ks)}`), holds = [...weather.walk.causes, weather.walk.light].filter(Boolean).join('; ');
        out.push({ ...base, id: 'movement:weather', kind: 'movement', certainty: 'inferred', weight: 0.2,
          text: `The map draws ${drawn.join(', and ')}. ${holds[0].toUpperCase()}${holds.slice(1)}.`, evidence: [], sources: [weather.source] });
      }
    }
    // a line whose vehicles report standing room only more than the feed itself usually reports for it at this hour on this
    // kind of day: every vehicle the feed showed on the line in the last 20 minutes, each once by its latest word, counted
    // exactly, against the tally of the same feed's words over a week or more, counted the same way (feed-fullness.json);
    // said only where enough of them report it, and far enough above the usual share, that chance does not make it (FULLER).
    // Both are the feed's own words, so observed, as the counters against theirs. Without the tally nothing is said. Each
    // block of 20 minutes its own sentence, as each counted hour (the block's id, `stamp`). Not on a public holiday, which the
    // tally leaves out.
    const category = 'STANDING_ROOM_ONLY', hour = Math.floor(T.hour), block = this.stamp(Math.floor(now / REPORT_KEEP) * REPORT_KEEP), usual = this.tables.feedFullness;
    if (usual && T.day !== 'holiday') for (const [label, m] of this.reports) {
      const vs = [...m.values()]; if (vs.length < FULLER.least) continue;
      const standing = vs.filter((v) => v.category === category), k = standing.length;
      if (!k) continue;
      const v = standing[0], u = usual.of(v.kind, lineKey(v.kind, v.line), T.kind, hour);
      if (!u || u.days < FULLER.days || u.seen < FULLER.seen) continue;
      const share = u.standing / u.seen;
      if (k / vs.length - share < FULLER.margin || atLeast(vs.length, k, Math.max(share, 0.005)) > FULLER.chance) continue;
      const pct = !u.standing ? 'none' : share < 0.005 ? 'under 1%' : `${Math.round(share * 100)}%`;
      out.push({ ...base, id: `movement:full:${label.replace(/\W+/g, '-')}:${block}`, kind: 'movement', certainty: 'observed', weight: 0.3,
        text: `${label}: in the last 20 minutes, ${k} of ${vs.length} ${KIND_PLURAL[v.kind] ?? 'services'} reported standing room only; usually ${pct} do at this hour on ${DAY_WORDS[T.kind]}.`,
        evidence: [], sources: [...new Set(vs.map((x) => x.source))].sort() });
    }
    // a ground's crowd before a fixture: inferred, a simulation from its capacity, said while the reading sends its pulses (at
    // the stations the map draws; from BEFORE the start until AFTER past their span's end, five minutes before it, pulses.ts),
    // and kept no longer than they are: it leaves the feed at their end, not the 90 s after the last reading that said it
    const grounds = new Map<string, { n: number; start?: number; end: number; events: Set<string>; sources: Set<string> }>();
    for (const h of sent) if (h.fixture) {
      const g = grounds.get(h.fixture) ?? grounds.set(h.fixture, { n: 0, start: h.start, end: 0, events: new Set(), sources: new Set() }).get(h.fixture)!; g.n++;
      g.end = Math.max(g.end, h.at + (h.pulse.span ?? 0) * 1000 + AFTER);
      if (h.event) g.events.add(h.event); if (h.source) g.sources.add(h.source);
    }
    // its sources: the feed that gave the fixture (the ground's capacity is Wikidata's, in stations.json, and named in the words)
    for (const [k, { n, start, end, events, sources }] of grounds) out.push({ ...base, expires: Math.min(base.expires, end), id: `movement:ground:${k.replace(/\W+/g, '-').slice(0, 60)}:${start === undefined ? '' : this.stamp(start)}`, kind: 'movement', certainty: 'inferred', weight: 0.3,
      text: `${k}: crowds simulated from the ground's capacity, arriving at ${n === 1 ? 'the station' : `${n} stations`} nearby.`, evidence: [...events], sources: [...sources].sort() });
    // a counted hour's or a block's sentence ends as the next hour's or block's of the same mode or line is first said: the
    // two would otherwise stand together in the feed for the 90 s the earlier is kept (history keeps the row of each)
    const follows = (id: string) => /^movement:(?:counters|full):/.test(id) ? id.replace(/:\d{4}-\d\d-\d\dT\d\d:\d\d$/, '') : undefined;
    const saidNow = new Set(out.map((o) => o.id)), lines = new Set(out.map((o) => follows(o.id)).filter(Boolean));
    for (const id of [...this.store.observations.keys()]) if (!saidNow.has(id) && lines.has(follows(id))) this.store.dropObservation(id);
    for (const o of out) { this.store.putObservation(o); if (this.written.get(o.id) !== o.text) { this.written.set(o.id, o.text); try { this.db?.writeObs(this.store.observations.get(o.id)!); } catch { /* history optional */ } } }
  }
}

/** The chance of `k` or more of `n` draws at `p`. */
export function atLeast(n: number, k: number, p: number): number {
  let sum = 0, c = 1; for (let i = 0; i <= n; i++) { if (i) c = (c * (n - i + 1)) / i; if (i >= k) sum += c * p ** i * (1 - p) ** (n - i); }
  return Math.min(1, sum);
}

/** A line as a visitor knows it: the bus route ids of one route number (S's table repeats their figures) are one route. */
const lineName = (kind: string, line: string) => (kind === 'bus' ? `Route ${lineKey(kind, line)}` : line);
/** A line as the feed's tally keys it (feed-fullness.json): a bus's route number, its route id after the operator's prefix. */
const lineKey = (kind: string, line: string) => (kind === 'bus' ? line.replace(/^\d+_/, '') : line);
const KIND_ONE: Record<string, string> = { bus: 'bus', metro: 'Metro', lightrail: 'light rail', suburban: 'train', intercity: 'train', tram: 'tram', ferry: 'ferry' };
const KIND_PLURAL: Record<string, string> = { bus: 'buses', metro: 'Metro trains', lightrail: 'light rail vehicles', suburban: 'trains', intercity: 'trains', tram: 'trams', ferry: 'ferries' };
/** The kind of day a line's usual fullness is of. On a public holiday its sentence is not said. */
const DAY_WORDS: Record<DayKind, string> = { weekday: 'a weekday', saturday: 'a Saturday', sunday: 'a Sunday' };
const PURPOSE: Record<string, string> = { commute: 'commuting', utility: 'errands', recreation: 'leisure' };
const purposes = (rows: readonly string[]) => (rows.length > 1 ? rows.slice(0, -1).map((r) => PURPOSE[r]).join(', ') + ' and ' + PURPOSE[rows.at(-1)!] : PURPOSE[rows[0]]);
const WEEKDAY = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

/** An hour by the city's clock, from its start: "from 7 to 8 am", "from 11 pm to midnight", "from noon to 1 pm". On the
 *  nights the clocks change an hour of time is not one of the clock: "in the hour from 1 am" as they go forward (1 to 3 am by
 *  the clock), and as they go back "in the hour from 2 am daylight saving time", then "in the hour from 2 am standard time". */
export function hourSpan(start: number, timeZone: string): string {
  const hourOf = (t: number) => Math.floor(local(t, timeZone).hour), a = hourOf(start), next = hourOf(start + 3600e3), b = next || 24;
  const name = (h: number) => (h % 24 === 0 ? 'midnight' : h === 12 ? 'noon' : String(h % 12)), half = (h: number) => (h < 12 ? 'am' : 'pm');
  const tail = (h: number) => (h % 12 === 0 ? '' : ` ${half(h)}`);
  if ((next - a + 24) % 24 !== 1) return `in the hour from ${name(a)}${tail(a)}${next === a ? ' daylight saving time' : ''}`;
  if (hourOf(start - 3600e3) === a) return `in the hour from ${name(a)}${tail(a)} standard time`;
  return a % 12 && b % 12 && half(a) === half(b) ? `from ${name(a)} to ${name(b)} ${half(b)}` : `from ${name(a)}${tail(a)} to ${name(b)}${tail(b)}`;
}

/** A feed of counters stepped down, and since when: "impaired since 2 pm on 18 November", "silent since 9 am". */
const downState = (d: FeedDown, now: number) => `${d.state === 'missing' ? 'silent' : 'impaired'}${d.since ? ' since ' + when(d.since, now) : ''}`;

/** The counters and the feeds stepped down (quality.ts forField), an entity at a time: one whose quality cannot be read costs
 *  itself, and a feed is named only by words. */
function fieldOf(ents: unknown[]): ReturnType<typeof forField> {
  const counters: FieldCounter[] = [], down = new Map<string, FeedDown>();
  const take = (r: ReturnType<typeof forField>) => { counters.push(...r.counters); for (const d of r.down) if (typeof d.name === 'string' && typeof d.id === 'string' && !down.has(d.id)) down.set(d.id, d); };
  // all at once, and only where that throws, one at a time (forField is pure: the same counters either way)
  try { take(forField(ents as never)); } catch { counters.length = 0; down.clear(); for (const e of ents) try { take(forField([e as never])); } catch { /* costs itself */ } }
  return { counters, down: [...down.values()] };
}

const kv = (db: Db | null, k: string): unknown => { try { return db?.kvGet(k); } catch { return undefined; } };

/** The present hour for this city, or null where it lies dormant (`loadTables`; main.ts). */
export function presentHour(store: Store, db: Db | null): PresentHour | null {
  try { const t = loadTables(); return t ? new PresentHour(store, db, t) : null; } catch (e) { console.error('movement: the present hour cannot start and lies dormant:', e); return null; }
}
