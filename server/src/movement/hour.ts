/** The present hour (docs/ACTIVE_TRAVEL_PLAN.md, part 3; workstream L): every 15 s, the env reading `movement` the page reads as
 *  it reads the weather (shared/movement/shapes.ts MovementReading), and the few sentences it supports.
 *
 *  It reads the store and the tables, and nothing else: no provider, no key. The vehicles and counters are the entities other
 *  adapters put in the store; the weather is the env reading `weather`; the tables are shared/movement/<id>/ (stations.json,
 *  school-days.json, holidays.json) and shared/movement/parameters.json. What it keeps between runs (the lines' running
 *  fullness, the last hours' rain) is in the history's kv table. It runs only where the baked city names its typical week
 *  (`loadTables`). */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { CITY } from '../../../shared/city.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import type { Observation } from '../../../shared/model.ts';
import { parameters, type Parameters } from '../../../shared/movement/parameters.ts';
import { forField, when, type FeedDown } from '../../../shared/movement/quality.ts';
import type { Field, Mode, MovementReading, Pulse, StationsFile } from '../../../shared/movement/shapes.ts';
import { validateReading } from '../../../shared/movement/validate.ts';
import type { Db } from '../core/db.ts';
import { BAKED, ROOT } from '../core/paths.ts';
import type { Store } from '../core/store.ts';
import { ArrivalWatch, VEHICLES, fixOf, type Arrival } from './arrivals.ts';
import { conditionsNow, DRY, mm, RainMemory, type Normal, type WeatherNow } from './conditions.ts';
import { darkShares, today, type HolidaysFile, type SchoolDaysFile, type Today } from './day.ts';
import { ageTrust, buildField, COUNTER_REACH, counterRatio, densest, VEHICLE_REACH, vehicleAgeTrust, type Point } from './field.ts';
import { FullnessBook, type Against } from './fullness.ts';
import { groundPulses, KEEP, MOST, PER_STATION, vehiclePulse, type Ground } from './pulses.ts';
import { Stations, type DayKind } from './stations.ts';

/** One vehicle's fullness at one stop is weak evidence: many make a cell's trust (field.ts). */
export const ARRIVAL_TRUST = 0.2;
/** A vehicle's fullness is kept for the field this long, ms. */
const VEHICLE_KEEP = 45 * 60e3;
const KV = { fullness: 'movement:fullness', rain: 'movement:rain' };

export interface Tables {
  stations: StationsFile & { venues?: Ground[] };
  P: Parameters;
  holidays: HolidaysFile | null;
  school: SchoolDaysFile | null;
  /** the station ids the baked city has nodes for (city/stations.json, named in its meta.json): only these get pulses. Null
   *  for every station, in the tables `readTables` gives with no baked city */
  drawn: Set<string> | null;
  /** the weather's yearly divisors (tools/movement/weather_normal.ts), where made */
  normal?: Normal | null;
}

const readJson = <T>(p: string): T | null => (existsSync(p) ? (JSON.parse(readFileSync(p, 'utf8')) as T) : null);
/** The city's shared tables (shared/movement/<id>/ and parameters.json), with no baked city behind them: what the tests and
 *  the replays read, every station drawn. Null where the city has no stations.json. */
export function readTables(dir = join(ROOT, 'shared/movement', CITY.id)): Tables | null {
  const stations = readJson<Tables['stations']>(join(dir, 'stations.json')); if (!stations) return null;
  return { stations, P: parameters(readJson(join(dir, '..', 'parameters.json'))), holidays: readJson(join(dir, 'holidays.json')), school: readJson(join(dir, 'school-days.json')), normal: readJson(join(dir, 'weather-normal.json')), drawn: null };
}

/** The tables as the server takes them. The reading is a difference from the typical week, so it is made only where the baked
 *  city names that week in its meta.json (`movement`, M's movement.json) and the file is there; anywhere else this is null,
 *  and the present hour lies dormant: no timer, no reading, no history, no sentence. Pulses go only to the stations the baked
 *  city has nodes for, where it names `stations` too (N's city/stations.json); where it does not, there are none. */
export function loadTables(dir = join(ROOT, 'shared/movement', CITY.id), baked = BAKED, say = (m: string) => console.log(`movement: ${m}`)): Tables | null {
  const meta = readJson<{ movement?: unknown; stations?: unknown }>(join(baked, 'meta.json'));
  if (typeof meta?.movement !== 'string' || !existsSync(join(baked, meta.movement))) { say(`the baked city (${join(baked, 'meta.json')}) names no movement.json, the typical week the reading differs from: the present hour lies dormant`); return null; }
  const t = readTables(dir); if (!t) return null;
  const nodes = typeof meta.stations === 'string' ? readJson<{ id: string; nodes: number[] }[]>(join(baked, meta.stations)) : null;
  if (typeof meta.stations !== 'string') say(`the baked city names no stations.json: the reading carries no pulses`);
  return { ...t, drawn: new Set(Array.isArray(nodes) ? nodes.filter((s) => s.nodes?.length).map((s) => s.id) : []) };
}

interface Held { pulse: Pulse; at: number; /** a ground's pulse: the fixture it is for */ fixture?: string }
interface VehiclePoint { x: number; z: number; ratio: number; t: number; line: string; kind: string; against: Against; category: string; station: string }

export class PresentHour {
  readonly stations: Stations;
  readonly watch: ArrivalWatch;
  readonly book: FullnessBook;
  private rain: RainMemory;
  private shares: { year: number; v: number[] } = { year: 0, v: [] };
  private pulses: Held[] = [];
  private vehicles: VehiclePoint[] = [];
  private written = new Map<string, string>();
  private keptAt = 0;
  private toldAt = Date.now();
  private problems = '';
  /** the last reading made, for tests and the hand-over's checks */
  last: MovementReading | null = null;
  constructor(private store: Store, private db: Db | null, readonly tables: Tables, private place = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone }) {
    this.stations = new Stations(tables.stations);
    this.watch = new ArrivalWatch(this.stations);
    this.book = new FullnessBook(tables.stations.fullness, kv(db, KV.fullness) as never);
    this.rain = RainMemory.from(kv(db, KV.rain));
  }

  tick(now = Date.now()): MovementReading | null {
    if (this.shares.year !== new Date(now).getUTCFullYear()) this.shares = { year: new Date(now).getUTCFullYear(), v: darkShares(new Date(now).getUTCFullYear(), this.place) };
    const T = today(now, this.place, this.tables.holidays, this.tables.school, this.shares.v), hour = Math.floor(T.hour);
    const weather = this.store.envs.get('weather')?.value as WeatherNow | undefined;
    this.rain.add(now, weather?.precipMmH ?? weather?.rainMmH);
    const { walk, ride } = conditionsNow(this.tables.P, { weather, rain2h: this.rain.last2h(now), hour: T.hour, dark: T.dark, darkShare: T.darkShare, normal: this.tables.normal });

    // vehicles: arrivals, their fullness, their pulses
    const ents = [...this.store.entities.values()];
    const arrivals = this.watch.observe(now, ents.filter((e) => VEHICLES.has(e.kind)).map(fixOf));
    for (const a of arrivals) this.arrive(a, T.kind, hour, now);
    for (const g of groundPulses(this.tables.stations, this.store.events.values(), now, this.place.timeZone, (lat, lon) => [toX(lon), toZ(lat)]))
      if (!this.pulses.some((h) => h.pulse.station === g.pulse.station && h.fixture === g.fixture)) this.pulses.push({ pulse: g.pulse, at: g.pulse.t * 1000, fixture: g.fixture });
    this.pulses = this.pulses.filter((h) => now - h.at <= KEEP && h.at - now <= 60 * 60e3);
    this.vehicles = this.vehicles.filter((v) => now - v.t <= VEHICLE_KEEP);
    // the newest few at each station, oldest first: the page draws the last pulse it reads on each of a station's streams
    const drawn = this.tables.drawn, each = new Map<string, Held[]>();
    for (const h of this.pulses) if (!drawn || drawn.has(h.pulse.station)) (each.get(h.pulse.station) ?? each.set(h.pulse.station, []).get(h.pulse.station)!).push(h);
    const pulses = [...each.values()].flatMap((l) => l.sort((a, b) => a.at - b.at).slice(-PER_STATION)).sort((a, b) => a.at - b.at).slice(-MOST).map((h) => h.pulse);

    // the field: counters (quality.ts forField) and vehicles' fullness
    const { counters, down } = forField(ents), field: Partial<Record<Mode, Field>> = {}, from: Record<Mode, string[]> = { walk: [], ride: [] }, aside: Partial<Record<Mode, string>> = {};
    for (const mode of ['walk', 'ride'] as const) {
      const pts: Point[] = [];
      let n = 0;
      for (const c of counters) {
        if (c.mode !== mode || !c.trust || c.count === null || c.usual === null) continue;
        const e = this.store.entities.get(c.id), trust = c.trust * ageTrust(now - (e?.t ?? now)); if (trust <= 0.01) continue;
        pts.push({ x: toX(c.lon), z: toZ(c.lat), ratio: counterRatio(c.count, c.usual), trust, reach: COUNTER_REACH[mode], from: 1 }); n++;
      }
      if (n) from[mode].push(`${n} counter${n > 1 ? 's' : ''}`);
      if (mode === 'walk' && this.vehicles.length) {
        for (const v of this.vehicles) pts.push({ x: v.x, z: v.z, ratio: v.ratio, trust: ARRIVAL_TRUST * vehicleAgeTrust(now - v.t), reach: VEHICLE_REACH, from: 2 });
        const kinds = [...new Set(this.vehicles.map((v) => KIND_ONE[v.kind] ?? v.kind))];
        from.walk.push(`the fullness of ${this.vehicles.length} ${kinds.length > 1 ? kinds.slice(0, -1).join(', ') + ' and ' + kinds.at(-1) : kinds[0]} arrival${this.vehicles.length > 1 ? 's' : ''} (a correlation)`);
      }
      const { kept, left } = densest(pts), f = buildField(kept); if (f) field[mode] = f;
      const far = left.filter((p) => p.from === 1).length; if (far) aside[mode] = `${far} counter${far > 1 ? 's' : ''} beyond 10 km left out`;
    }
    // each mode's why: the weather's, then the field's sources, then the feeds stepped down, each said once
    const downs = this.downWords(down, counters, T, now);
    const say = (m: Mode, now: { why?: string }) => {
      const words = [now.why, field[m] ? `field from ${from[m].join(' and ')}` : '', aside[m], downs[m]].filter(Boolean).join('; ');
      return words ? { ...now, why: words } : now;
    };
    const reading: MovementReading = { t: now, day: T.day, school: T.school, sun: T.sun, walk: say('walk', walk), ride: say('ride', ride), field, pulses };

    const problems = validateReading(reading).join('; ');
    if (problems) { if (problems !== this.problems) console.error(`movement: the reading breaks the contract and is not sent: ${problems}`); this.problems = problems; return null; }
    this.store.setEnv({ key: 'movement', value: reading, t: now, source: 'movement', basis: 'estimated' });
    this.sentences(reading, T, counters, down, now, { rain: weather?.precipMmH ?? weather?.rainMmH, walk: walk.why });
    // stop names the feeds gave that stations.json does not carry: said once an hour in the server's log, for S to add
    if (now - this.toldAt >= 3600e3) { this.toldAt = now; if (this.watch.unmatched.size) { console.log(`movement: stop names no station carries in the last hour: ${[...this.watch.unmatched].sort((a, b) => b[1] - a[1]).slice(0, 30).map(([k, n]) => `${k} (${n})`).join('; ')}`); this.watch.unmatched.clear(); } }
    if (now - this.keptAt > 5 * 60e3) { this.keptAt = now; try { this.db?.kvSet(KV.fullness, this.book.kept()); this.db?.kvSet(KV.rain, this.rain); } catch { /* history optional */ } }
    return (this.last = reading);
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
        if (ag) {
          full = { ratio: ag.ratio };
          this.vehicles.push({ x: p.x, z: p.z, ratio: ag.ratio, t: a.t, line, kind: a.fix.kind, against: ag, category: occ, station: p.station.id });
        }
      }
    }
    const pulse = vehiclePulse(p.station, a, day, hour, this.place.timeZone, full);
    if (pulse) this.pulses.push({ pulse, at: a.t });
  }

  /** The feeds of counters that have stepped down, by the mode their counters count: named with since when, and what the map
   *  shows instead ("the City of Melbourne's pedestrian counters impaired since 2 pm on 18 November, shown as a usual weekday"). */
  private downWords(down: FeedDown[], counters: { source: string; mode: Mode }[], T: Today, now: number): Partial<Record<Mode, string>> {
    const out: Partial<Record<Mode, string[]>> = {};
    for (const d of down) {
      const modes = [...new Set(counters.filter((c) => c.source === d.id).map((c) => c.mode))];
      for (const m of modes.length ? modes : (['walk', 'ride'] as Mode[])) (out[m] ??= []).push(`${d.name.replace(/^The /, 'the ')} ${downState(d, now)}, shown as ${usualDay(T)}`);
    }
    return Object.fromEntries(Object.entries(out).map(([m, l]) => [m, l!.join('; ')]));
  }

  /** The sentences the reading supports (Observations), each marked as what it is. The feed shows the mark ("Coincidence in
   *  the data", "Inferred"), so the words say what is so, once, and add no disclaimer (the site's words, docs/ACTIVE_TRAVEL_PLAN.md). */
  private sentences(r: MovementReading, T: Today, counters: ReturnType<typeof forField>['counters'], down: FeedDown[], now: number, weather: { rain?: number; walk?: string }) {
    const out: Observation[] = [], base = { t: now, lat: undefined, lon: undefined, expires: now + 90e3 };
    // counters against their usual: observed, and only where they are counted
    for (const mode of ['walk', 'ride'] as const) {
      const cs = counters.filter((c) => c.mode === mode && c.trust && c.count !== null && c.usual !== null && c.usual >= 20 && ageTrust(now - (this.store.entities.get(c.id)?.t ?? now)) >= 1);
      if (cs.length < 3) continue;
      const sum = cs.reduce((a, c) => a + c.count!, 0), usual = cs.reduce((a, c) => a + c.usual!, 0), ratio = sum / usual;
      // in rain: the counters set beside what the multiplier predicts, two facts that coincide
      const m = mode === 'walk' ? r.walk : r.ride, rain = weather.rain;
      if (rain !== undefined && rain >= DRY && m.commute !== undefined) out.push({ ...base, id: `movement:counters-rain:${mode}`, kind: 'movement', certainty: 'correlation', weight: 0.35,
        text: `Rain, ${mm(rain)} mm an hour: ${cs.length} ${mode === 'walk' ? 'pedestrian' : 'bicycle'} counters counted ${Math.round(Math.abs(ratio - 1) * 100)}% ${ratio < 1 ? 'fewer' : 'more'} people than usual; the model expects ${Math.round(Math.abs(1 - m.commute) * 100)}% ${m.commute < 1 ? 'fewer' : 'more'} for commuting and errands.`,
        evidence: cs.slice(0, 12).map((c) => c.id), sources: [...new Set([...cs.map((c) => c.source), 'weather'])] });
      if (Math.abs(ratio - 1) < 0.15) continue;
      out.push({ ...base, id: `movement:counters:${mode}`, kind: 'movement', certainty: 'observed', weight: Math.min(0.6, 0.25 + Math.abs(Math.log(ratio))),
        text: `${cs.length} ${mode === 'walk' ? 'pedestrian' : 'bicycle'} counters counted ${sum.toLocaleString('en-AU')} ${mode === 'walk' ? 'people' : 'riders'} in the last hour, ${Math.round(Math.abs(ratio - 1) * 100)}% ${ratio < 1 ? 'fewer' : 'more'} than the usual ${Math.round(usual).toLocaleString('en-AU')} for ${DAY_WORDS[T.kind]}.`,
        evidence: cs.slice(0, 12).map((c) => c.id), sources: [...new Set(cs.map((c) => c.source))] });
    }
    // a feed of counters stepped down: observed
    for (const d of down) out.push({ ...base, id: `movement:down:${d.id}`, kind: 'movement', certainty: 'observed', weight: 0.15,
      text: `${d.name} ${downState(d, now)}; shown as ${usualDay(T)}.`, evidence: [], sources: [d.id] });
    // the weather's multipliers: inferred, from the research the parameters rest on
    const w = r.walk, worst = Math.min(w.commute ?? 1, w.utility ?? 1, w.recreation ?? 1);
    if (worst < 0.85 && weather.walk) out.push({ ...base, id: 'movement:weather', kind: 'movement', certainty: 'inferred', weight: 0.2,
      text: `Fewer people walking than usual for this hour. ${weather.walk[0].toUpperCase()}${weather.walk.slice(1)}.`, evidence: [], sources: ['weather'] });
    // lines fuller than usual: the category is observed, the usual is the provider's model and the server's running mean
    // by the line a visitor knows: the bus route ids of one route number (S's table repeats their figures) are one route here
    const nameOf = (v: VehiclePoint) => (v.kind === 'bus' ? `Route ${v.line.replace(/^\d+_/, '')}` : v.line);
    const byLine = new Map<string, VehiclePoint[]>(); for (const v of this.vehicles) if (now - v.t <= 20 * 60e3) (byLine.get(nameOf(v)) ?? byLine.set(nameOf(v), []).get(nameOf(v))!).push(v);
    for (const [label, vs] of byLine) {
      const full = vs.filter((v) => v.against.asFull <= 0.15 && v.against.ratio > 1.3); if (full.length < 3 || full.length < vs.length / 2) continue;
      const v = full[0];
      out.push({ ...base, id: `movement:full:${label.replace(/\W+/g, '-')}`, kind: 'movement', certainty: 'observed', weight: 0.3,
        text: `${label}: ${full.length} of the last ${vs.length} ${KIND_PLURAL[v.kind] ?? 'services'} reported ${CATEGORY_WORDS[v.category] ?? v.category.toLowerCase()}, where about ${Math.round(v.against.asFull * 100)}% usually do at this hour on ${DAY_WORDS[T.kind]}.`,
        evidence: [], sources: [] });
    }
    // a ground's crowd before a fixture: inferred, a simulation from its capacity
    const grounds = new Map<string, number>();
    for (const h of this.pulses) if (h.fixture) grounds.set(h.fixture, (grounds.get(h.fixture) ?? 0) + 1);
    for (const [k, n] of grounds) out.push({ ...base, id: `movement:ground:${k.replace(/\W+/g, '-').slice(0, 60)}`, kind: 'movement', certainty: 'inferred', weight: 0.3,
      text: `${k}: crowds simulated from the ground's capacity, arriving at ${n === 1 ? 'the station' : `${n} stations`} nearby.`, evidence: [], sources: [] });
    for (const o of out) { this.store.putObservation(o); if (this.written.get(o.id) !== o.text) { this.written.set(o.id, o.text); try { this.db?.writeObs(this.store.observations.get(o.id)!); } catch { /* history optional */ } } }
  }
}

const KIND_ONE: Record<string, string> = { bus: 'bus', metro: 'Metro', lightrail: 'light rail', suburban: 'train', intercity: 'train', tram: 'tram', ferry: 'ferry' };
const KIND_PLURAL: Record<string, string> = { bus: 'buses', metro: 'Metro trains', lightrail: 'light rail vehicles', suburban: 'trains', intercity: 'trains', tram: 'trams', ferry: 'ferries' };
const DAY_WORDS: Record<DayKind, string> = { weekday: 'a weekday', saturday: 'a Saturday', sunday: 'a Sunday or holiday' };
const CATEGORY_WORDS: Record<string, string> = { MANY_SEATS_AVAILABLE: 'many seats free', FEW_SEATS_AVAILABLE: 'few seats free', STANDING_ROOM_ONLY: 'standing room only' };

/** A feed of counters stepped down, and since when: "impaired since 2 pm on 18 November", "silent since 9 am". */
const downState = (d: FeedDown, now: number) => `${d.state === 'missing' ? 'silent' : 'impaired'}${d.since ? ' since ' + when(d.since, now) : ''}`;
/** What the map shows where a feed has stepped down: the usual for the kind of day. */
const usualDay = (T: Today) => (T.day === 'holiday' ? 'a usual holiday' : `a usual ${T.kind === 'weekday' ? 'weekday' : T.kind === 'saturday' ? 'Saturday' : 'Sunday'}`);

const kv = (db: Db | null, k: string) => { try { return db?.kvGet(k); } catch { return undefined; } };

/** The present hour for this city, or null where it lies dormant (`loadTables`; main.ts). */
export function presentHour(store: Store, db: Db | null): PresentHour | null {
  const t = loadTables(); return t ? new PresentHour(store, db, t) : null;
}
