/** The tables the present hour reads (hour.ts), read so that no file can stop the server: each is parsed and checked for the
 *  shape the present hour uses and for values within the bounds below (`BOUNDS`), and one that is missing, cut short, of
 *  another shape or holding a value out of bounds is said once in the server's log, in words that name the file, and then
 *  either the reading lies dormant (stations.json, parameters.json, or a baked city that names no typical week) or it goes
 *  without that table (the rest). Within stations.json a station, ground, line or kind of vehicle that fails costs itself
 *  alone. Nothing here asks any provider.
 *
 *  - shared/movement/<id>/stations.json (S): the stations, their feeds' names, what one vehicle sets down, the grounds and the
 *    lines' usual fullness. A station, ground or line the present hour cannot read is dropped and counted.
 *  - shared/movement/parameters.json: the weather's multipliers among the rest (parameters.ts checks it whole).
 *  - shared/movement/<id>/holidays.json, school-days.json (C), weather-normal.json (tools/movement/weather_normal.ts).
 *  - shared/movement/<id>/counts.json (C): the counters' week. feed-fullness.json: the feed's own usual fullness by line,
 *    the tally of its reports over a week or more (`FeedFullness`). Without either, its sentence is not said.
 *  - the baked city's meta.json, and the stations.json it names (N): which stations have nodes to send people along. */
import { existsSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { CITY } from '../../../shared/city.ts';
import { parameters, use, type Parameters } from '../../../shared/movement/parameters.ts';
import type { Mode, StationsFile } from '../../../shared/movement/shapes.ts';
import { validateMovement } from '../../../shared/movement/validate.ts';
import { BAKED, ROOT } from '../core/paths.ts';
import type { Normal } from './conditions.ts';
import type { HolidaysFile, SchoolDaysFile } from './day.ts';
import type { Ground } from './pulses.ts';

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
  /** the counts table's week, by the day of the week: what the counters' sentence sets a count against (counts.json's
   *  `byWeekday` and `spread`, C's amendment of 8 December 2026). Null where the table carries none (Sydney's, which has no
   *  live counter), and while it is null the counters' sentence is not said */
  week?: CountsWeek | null;
  /** what the feed itself ordinarily reports of each line's fullness (feed-fullness.json): what the fuller sentence sets a
   *  count against. Null where there is none, and while it is null the fuller sentence is not said */
  feedFullness?: FeedFullness | null;
}

/** feed-fullness.json, the tally of the feed's own reports of fullness over a week or more (handoff-hour.md, round 5), as the
 *  fuller sentence reads it. Each row is one line at one hour of one kind of day, counted as the sentence counts:
 *  - `kind`: the vehicle's kind in the store (bus, suburban, intercity, metro, lightrail, tram, ferry);
 *  - `line`: a bus's route number, its route id after the operator's prefix (2504_616X is 616X), any other's route id (T2);
 *  - `day`: weekday, saturday or sunday, by the city's clock, a public holiday left out; `hour`: 0 to 23, by the city's clock;
 *  - `seen`: in each block of 20 minutes from the hour (:00, :20, :40), every vehicle the feed showed on the line with a word
 *    of its fullness, once; summed over the hour's three blocks on every day of that kind in the tally;
 *  - `standing`: those of `seen` whose latest word in the block was STANDING_ROOM_ONLY;
 *  - `days`: the days of that kind on which the line was seen at that hour. */
export interface FeedFullness {
  of(kind: string, line: string, day: (typeof DAYS)[number], hour: number): FeedUsual | undefined;
}
export interface FeedUsual { seen: number; standing: number; days: number }

/** feed-fullness.json as the fuller sentence reads it: a row that is not as `FeedFullness` has it is left out, said. */
export function soundFeedFullness(x: unknown, name: string, say: Say): FeedFullness | null {
  if (!isObj(x) || !Array.isArray(x.rows)) return null;
  const rows = new Map<string, FeedUsual>(), count = (v: unknown): v is number => Number.isInteger(v) && within(v, BOUNDS.arrivals);
  let bad = 0;
  for (const r of x.rows) {
    if (!isObj(r) || !isStr(r.kind) || !isStr(r.line) || !DAYS.includes(r.day as never) || !Number.isInteger(r.hour) || !within(r.hour, [0, 23])
      || !count(r.seen) || !count(r.standing) || !count(r.days) || r.standing > r.seen) { bad++; continue; }
    rows.set(`${r.kind}|${r.line}|${r.day}|${r.hour}`, { seen: r.seen, standing: r.standing, days: r.days });
  }
  if (bad) say(`${name}: ${bad} row${bad > 1 ? 's' : ''} the present hour cannot read, left out`);
  return { of: (kind, line, day, hour) => rows.get(`${kind}|${line}|${day}|${hour}`) };
}

/** The counts table's week, as the counters' sentence reads it (hour.ts). */
export interface CountsWeek {
  /** a counter's mean for one hour of one day of the week (`weekday` 0 Sunday, by the city's clock), by the id of its entity in
   *  the store, where the table has one */
  mean(id: string, mode: Mode, weekday: number, hour: number): number | undefined;
  /** how much a feed's total ordinarily varies at that hour of the week: its standard deviation over the weeks behind the
   *  means, as a share of its mean, where the table has one */
  spread(feed: string, mode: Mode, weekday: number, hour: number): number | undefined;
}

const WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'] as const;
/** A live feed whose counts table source has another id: the City of Melbourne's pedestrian counters are read live from its
 *  past hour's counts and their usual made from its hourly counts (melbourne-sensors.ts looks a counter up so). */
const LIVE_FEED: Record<string, string> = { 'com-pedestrian-past-hour': 'com-pedestrian-hourly' };
/** counts.json's week, as the counters' sentence reads it. A counter's mean is its site's for that day of the week and hour:
 *  Monday to Friday its `byWeekday`, the weekend its `saturday` and `sunday`; the site's id is its live counter's entity's. A
 *  feed's spread is its `sd` for the mode and hour of the week (rows Monday to Sunday), read from `sources` as C's hand-over
 *  says. It is the feed's whole, over every site, where the sentence takes counters with a usual of 20 or more: for the
 *  City's pedestrian counters and the count lines' walking the same to 0.001, for the count lines' riding 0.016 wider at the
 *  median, for Casey's up to 0.23 (C's hand-over, 8 December 2026); taken as it is. A counter or a feed's mode whose numbers
 *  are not means or spreads is left out, said; a table with no `byWeekday` on any site, or no `spread` on any source, gives
 *  none, and says nothing (Sydney's has no live counter). */
function soundWeek(x: unknown, name: string, say: Say): { week: CountsWeek | null } | null {
  if (!isObj(x) || !Array.isArray(x.sites) || !Array.isArray(x.sources)) return null;
  const hours = (h: unknown, b: readonly [number, number]): (number | null)[] | undefined => (Array.isArray(h) && h.length === 24 && h.every((v) => v === null || within(v, b)) ? h : undefined);
  const means = new Map<string, { mode: Mode; days: ((number | null)[] | undefined)[] }>(), spreads = new Map<string, Partial<Record<Mode, (number | null)[][]>>>();
  let badSites = 0, any = false;
  for (const s of x.sites) {
    if (!isObj(s) || s.byWeekday === undefined) continue; any = true;
    const b = s.byWeekday, mode = s.mode, five = isObj(b) ? WEEKDAYS.map((d) => hours(b[d], BOUNDS.countMean)) : [];
    const sat = s.saturday === null || s.saturday === undefined ? undefined : hours(s.saturday, BOUNDS.countMean), sun = s.sunday === null || s.sunday === undefined ? undefined : hours(s.sunday, BOUNDS.countMean);
    if (!isStr(s.id) || (mode !== 'walk' && mode !== 'ride') || five.length !== 5 || five.some((h) => !h) || (s.saturday != null && !sat) || (s.sunday != null && !sun)) { badSites++; continue; }
    means.set(s.id, { mode, days: [sun, ...five, sat] });
  }
  if (badSites) say(`${name}: ${badSites} counter${badSites > 1 ? 's\'' : '\'s'} means by day of the week cannot be read, left out`);
  for (const src of x.sources) {
    if (!isObj(src) || !isObj(src.spread)) continue;
    for (const mode of ['walk', 'ride'] as const) {
      const f = src.spread[mode]; if (f === undefined) continue;
      const sd = isObj(f) && Array.isArray(f.sd) && f.sd.length === 7 ? f.sd.map((r) => hours(r, BOUNDS.spread)) : [];
      if (!isStr(src.id) || sd.length !== 7 || sd.some((r) => !r)) { say(`${name}: ${isStr(src.id) ? src.id : 'a source'}'s spread for ${mode === 'walk' ? 'walking' : 'riding'} cannot be read, left out`); continue; }
      (spreads.get(src.id) ?? spreads.set(src.id, {}).get(src.id)!)[mode] = sd as (number | null)[][];
    }
  }
  if (!any || !means.size || !spreads.size) return { week: null };
  // a live counter's site as the adapters find it (melbourne-sensors.ts, melbourne-counts.ts): its entity's id with the table's
  // source in place of the live feed's, and where the table keeps a site for each mode (the count lines), the mode after it
  const table = (feed: string) => LIVE_FEED[feed] ?? feed, site = (id: string, mode: Mode) => {
    const i = id.indexOf(':'), t = i < 0 ? id : table(id.slice(0, i)) + id.slice(i); return means.get(`${t}:${mode}`) ?? means.get(t);
  };
  return { week: {
    mean: (id, mode, weekday, hour) => { const m = site(id, mode); return m && m.mode === mode ? (m.days[weekday]?.[hour] ?? undefined) : undefined; },
    spread: (feed, mode, weekday, hour) => spreads.get(table(feed))?.[mode]?.[(weekday + 6) % 7]?.[hour] ?? undefined,
  } };
}

/** What a value the present hour reads may be: a number outside its bounds is a table's error (or a hand's), never a city's.
 *  Each bound lies well beyond the tables of 8 December 2026 (in brackets, the largest in either city). */
export const BOUNDS = {
  /** people one vehicle sets down at a station in an hour, S's `perService` (331) */
  perService: [0, 2000],
  /** people alighting at a station in an hour, S's `alight` (30,831) */
  alight: [0, 1e6],
  /** the share of a station's people who come up to the street (0.33 to 1) */
  streetShare: [0, 1],
  /** metres from a station to a ground it serves (1,499) */
  venueM: [0, 10000],
  /** the people a ground holds (the MCG's 100,024) */
  capacity: [0, 200000],
  /** the people one category of fullness means in one vehicle (379) */
  people: [0, 1000],
  /** a line's share of reports in one category, and the arrivals behind a cell (5,087) */
  share: [0, 1], arrivals: [0, 1e7],
  /** the weather's yearly divisors, the mean of a multiplier over the year at an hour */
  normal: [0.2, 5],
  /** a counter's mean people an hour (3,645), and a feed's spread, the standard deviation of its hour about its usual (2.2) */
  countMean: [0, 1e5], spread: [0, 50],
  /** a weather multiplier, and riding's apparent temperature: its k, best temperature and leisure's sensitivity; a rain band */
  multiplier: [0, 5], k: [0, 1], best: [-10, 45], sensitivity: [0, 10], band: [0, 100],
} as const;
const within = (v: unknown, [lo, hi]: readonly [number, number]) => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;

export type Say = (m: string) => void;
const tell: Say = (m) => console.warn(`movement: ${m}`);

type Obj = Record<string, unknown>;
const isObj = (x: unknown): x is Obj => !!x && typeof x === 'object' && !Array.isArray(x);
const isNum = (x: unknown): x is number => typeof x === 'number' && Number.isFinite(x);
const isStr = (x: unknown): x is string => typeof x === 'string';
const strs = (x: unknown): x is string[] => Array.isArray(x) && x.every(isStr);
/** A file's name as the log gives it: from the repository's root, where it lies within it. */
const nameOf = (path: string) => (path.startsWith(ROOT) ? relative(ROOT, path) : path);

/** A file as JSON, or null: missing (said only where `needed`), unreadable, or not of the shape `sound` makes of it (said;
 *  `sound` may give the reason as a string). */
function table<T>(path: string, sound: (x: unknown) => T | string | null, without: string, say: Say, needed = false): T | null {
  const name = nameOf(path);
  if (!existsSync(path)) { if (needed) say(`${name} is missing: ${without}`); return null; }
  let x: unknown;
  try { x = JSON.parse(readFileSync(path, 'utf8')); } catch (e) { say(`${name} cannot be read (${String((e as Error).message).slice(0, 80)}): ${without}`); return null; }
  const t = sound(x);
  if (t === null) say(`${name} is not in the shape the present hour reads: ${without}`);
  else if (typeof t === 'string') { say(`${name} holds ${t}: ${without}`); return null; }
  return t as T;
}

const DAYS = ['weekday', 'saturday', 'sunday'] as const;
/** A profile by kind of day, each 24 hours of a number within `b` or null, where given. */
const profile = (p: unknown, b: readonly [number, number]) => p === undefined || p === null || (isObj(p) && DAYS.every((d) => p[d] === undefined || p[d] === null || (Array.isArray(p[d]) && (p[d] as unknown[]).every((v) => v === null || within(v, b)))));
/** stations.json as far as the present hour can read it, with what it had to drop said; null where nothing is left. */
function soundStations(x: unknown, name: string, say: Say): Tables['stations'] | null {
  if (!isObj(x) || !Array.isArray(x.stations)) return null;
  const feedOk = (f: unknown) => isObj(f) && isStr(f.adapter) && Array.isArray(f.ids) && strs(f.names);
  const venueOk = (v: unknown) => isObj(v) && isStr(v.id) && within(v.m, BOUNDS.venueM);
  const stations = x.stations.filter((s): s is Obj => isObj(s) && isStr(s.id) && isStr(s.name) && within(s.lat, [-90, 90]) && within(s.lon, [-180, 180]) && strs(s.modes) && Array.isArray(s.feeds) && s.feeds.every(feedOk)
    && profile(s.perService, BOUNDS.perService) && profile(s.alight, BOUNDS.alight) && (s.streetShare === undefined || s.streetShare === null || within(s.streetShare, BOUNDS.streetShare))
    && (s.venues === undefined || (Array.isArray(s.venues) && s.venues.every(venueOk))))
    .map((s) => ({ ...s, ...(s.lines !== undefined && !strs(s.lines) ? { lines: undefined } : {}) }));
  const venues = Array.isArray(x.venues) ? x.venues.filter((g) => isObj(g) && isStr(g.id) && isStr(g.name) && within(g.lat, [-90, 90]) && within(g.lon, [-180, 180]) && (g.capacity === null || g.capacity === undefined || within(g.capacity, BOUNDS.capacity))) : [];
  let fullness = x.fullness as StationsFile['fullness'] | undefined, lines = 0, kinds: string[] = [];
  if (fullness !== undefined) {
    const f = fullness as unknown as Obj;
    if (!isObj(f) || !strs(f.categories) || !isObj(f.people) || !Array.isArray(f.lines)) { say(`${name}: its usual fullness is not in the shape the present hour reads, so no vehicle is set against a usual`); fullness = undefined; }
    else {
      const n = (f.categories as string[]).length;
      // what each category means in people, by kind of vehicle: a kind whose ranges cannot be read means nothing in people
      const pair = (r: unknown) => r === null || (Array.isArray(r) && r.length === 2 && r.every((v) => v === null || within(v, BOUNDS.people)) && (r[0] === null || r[1] === null || (r[0] as number) <= (r[1] as number)));
      const people = Object.fromEntries(Object.entries(f.people as Obj).filter(([k, p]) => { const ok = isObj(p) && Array.isArray(p.range) && p.range.length === n && p.range.every(pair); if (!ok) kinds.push(k); return ok; }));
      const cell = (c: unknown) => c === null || c === undefined || (Array.isArray(c) && c.length === n && c.every((v) => within(v, BOUNDS.share)));
      const ok = f.lines.filter((l) => isObj(l) && isStr(l.line) && isStr(l.mode) && DAYS.every((d) => l[d] === undefined || (Array.isArray(l[d]) && (l[d] as unknown[]).every(cell))) && profile(l.arrivals, BOUNDS.arrivals));
      lines = f.lines.length - ok.length; fullness = { ...(f as unknown as NonNullable<StationsFile['fullness']>), people: people as never, lines: ok as never };
    }
  }
  // the sources, each with its name only where it is words
  const sources = Array.isArray(x.sources) ? x.sources.map((s) => (isObj(s) ? { ...s, name: isStr(s.name) ? s.name : undefined } : {})) : [];
  const dropped = [[x.stations.length - stations.length, 'station', 'stations'], [(Array.isArray(x.venues) ? x.venues.length : 0) - venues.length, 'ground', 'grounds'], [lines, 'line of the usual fullness', 'lines of the usual fullness']] as const;
  for (const [k, one, many] of dropped) if (k > 0) say(`${name}: ${k} ${k > 1 ? many : one} the present hour cannot read, left out`);
  if (kinds.length) say(`${name}: what the fullness of ${kinds.join(', ')} means in people cannot be read, so no such vehicle is set against a usual`);
  if (!stations.length) return null;
  return { ...(x as unknown as StationsFile), sources: sources as never, stations: stations as never, venues: venues as never, fullness };
}

/** holidays.json; the years it covers are those it names, or where it names none, the years its dates fall in. */
const soundHolidays = (x: unknown): HolidaysFile | null =>
  isObj(x) && isObj(x.dates) && Object.values(x.dates).every(isStr) ? { sources: strs(x.sources) ? x.sources : [], missing: strs(x.missing) ? x.missing : [], dates: x.dates as Record<string, string>,
    years: Array.isArray(x.years) ? x.years.filter(isNum) : [...new Set(Object.keys(x.dates).map((d) => +d.slice(0, 4)).filter(Number.isInteger))].sort() } : null;
function soundSchool(x: unknown): SchoolDaysFile | null {
  if (!isObj(x) || !Array.isArray(x.terms)) return null;
  const terms = x.terms.filter((t) => isObj(t) && isStr(t.first) && isStr(t.last)).map((t) => ({ ...t, closed: strs(t.closed) ? t.closed : undefined }));
  return terms.length || !x.terms.length ? { terms: terms as SchoolDaysFile['terms'] } : null;
}
function soundNormal(x: unknown): Normal | string | null {
  if (!isObj(x) || !isObj(x.walk) || !isObj(x.ride)) return null;
  for (const m of ['walk', 'ride'] as const) for (const r of ['commute', 'utility', 'recreation']) {
    const v = (x[m] as Obj)[r]; if (!Array.isArray(v) || v.length !== 24) return null;
    const bad = v.find((d) => !within(d, BOUNDS.normal)); if (bad !== undefined) return `a divisor of ${JSON.stringify(bad)} for ${m === 'walk' ? 'walking' : 'riding'}, ${r}, outside ${BOUNDS.normal.join(' to ')}`;
  }
  return x as unknown as Normal;
}
/** parameters.json, checked whole (parameters.ts), and the values the present hour reads within their bounds. */
function soundParameters(x: unknown): Parameters | string | null {
  let P: Parameters; try { P = parameters(x); } catch { return null; }
  const val = (p: unknown) => { const v = use(p as never); return Array.isArray(v) ? (v[0] + v[1]) / 2 : v; };
  for (const [i, w] of P.weather.entries()) { const v = val(w); if (v !== null && v !== undefined && !within(v, BOUNDS.multiplier)) return `a weather multiplier of ${JSON.stringify(v)} (weather[${i}], ${w.mode} ${w.when}), outside ${BOUNDS.multiplier.join(' to ')}`; }
  const checks: [string, unknown, readonly [number, number]][] = [['rideTemperature.k', val(P.rideTemperature.k), BOUNDS.k], ['rideTemperature.best', val(P.rideTemperature.best), BOUNDS.best],
    ['rideTemperature.recreationSensitivity', val(P.rideTemperature.recreationSensitivity), BOUNDS.sensitivity], ['rideRainBands.lightFrom', val(P.rideRainBands.lightFrom), BOUNDS.band], ['rideRainBands.heavyFrom', val(P.rideRainBands.heavyFrom), BOUNDS.band]];
  for (const [k, v, b] of checks) if (v !== null && v !== undefined && !within(v, b)) return `${k} of ${JSON.stringify(v)}, outside ${b.join(' to ')}`;
  return P;
}

/** The city's shared tables (shared/movement/<id>/ and parameters.json), with no baked city behind them: what the tests and
 *  the replays read, every station drawn. Null where stations.json or parameters.json cannot be read. */
export function readTables(dir = join(ROOT, 'shared/movement', CITY.id), say: Say = tell): Tables | null {
  const at = join(dir, 'stations.json'), name = nameOf(at);
  const stations = table(at, (x) => soundStations(x, name, say), 'the present hour lies dormant', say, true); if (!stations) return null;
  const P = table(join(dir, '..', 'parameters.json'), soundParameters, 'the present hour lies dormant', say, true); if (!P) return null;
  return {
    stations, P,
    holidays: table(join(dir, 'holidays.json'), soundHolidays, 'every day is taken by its weekday, with no public holidays', say, true),
    school: table(join(dir, 'school-days.json'), soundSchool, 'no day is taken for a school day', say, true),
    normal: table(join(dir, 'weather-normal.json'), soundNormal, 'the weather is set against a dry, mild hour', say),
    week: table(join(dir, 'counts.json'), (x) => soundWeek(x, nameOf(join(dir, 'counts.json')), say), "the counters' sentence is not said", say)?.week ?? null,
    feedFullness: table(join(dir, 'feed-fullness.json'), (x) => soundFeedFullness(x, nameOf(join(dir, 'feed-fullness.json')), say), 'the fuller sentence is not said', say),
    drawn: null,
  };
}

/** The tables as the server takes them. The reading is a difference from the typical week, so it is made only where the baked
 *  city names that week in its meta.json (`movement`, M's movement.json) and the file is there; anywhere else this is null,
 *  and the present hour lies dormant: no timer, no reading, no history, no sentence. Pulses go only to the stations the baked
 *  city has nodes for, where it names `stations` too (N's city/stations.json); where it does not, there are none. */
export function loadTables(dir = join(ROOT, 'shared/movement', CITY.id), baked = BAKED, say: Say = tell): Tables | null {
  const at = join(baked, 'meta.json'), meta = table(at, (x) => (isObj(x) ? x : null), 'the present hour lies dormant', say);
  if (!meta) { if (!existsSync(at)) say(`there is no baked city (${at}): the present hour lies dormant`); return null; }
  if (!isStr(meta.movement) || !meta.movement.trim()) { say(`the baked city's meta.json (${at}) names no movement.json, the typical week the reading differs from: the present hour lies dormant`); return null; }
  // the typical week it names: there, read, and as the contract has it (shared/movement/validate.ts), or nothing wakes
  const week = table(join(baked, meta.movement), (x) => { const e = validateMovement(x); return e.length ? `${e.length} value${e.length > 1 ? 's' : ''} the contract does not allow (${e[0]}${e.length > 1 ? ', …' : ''})` : true; }, 'the present hour lies dormant', say, true);
  if (!week) return null;
  const t = readTables(dir, say); if (!t) return null;
  if (!isStr(meta.stations)) { say('the baked city names no stations.json: the reading carries no pulses'); return { ...t, drawn: new Set() }; }
  const nodes = table(join(baked, meta.stations), (x) => (Array.isArray(x) ? x : null), 'the reading carries no pulses', say, true) ?? [];
  const ok = nodes.filter((s): s is Obj => isObj(s) && isStr(s.id) && Array.isArray(s.nodes));
  if (ok.length < nodes.length) say(`${nameOf(join(baked, meta.stations))}: ${nodes.length - ok.length} of its entries are not a station's nodes, left out`);
  return { ...t, drawn: new Set(ok.filter((s) => (s.nodes as unknown[]).length > 0).map((s) => s.id as string)) };
}
