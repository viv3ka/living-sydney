/** The tables the present hour reads (hour.ts), read so that no file can stop the server: each is parsed and checked for the
 *  shape the present hour uses, and one that is missing, cut short or of another shape is said once in the server's log, in
 *  words that name the file, and then either the reading lies dormant (stations.json, parameters.json, or a baked city that
 *  names no typical week) or it goes without that table (the rest). Nothing here asks any provider.
 *
 *  - shared/movement/<id>/stations.json (S): the stations, their feeds' names, what one vehicle sets down, the grounds and the
 *    lines' usual fullness. A station, ground or line the present hour cannot read is dropped and counted.
 *  - shared/movement/parameters.json: the weather's multipliers among the rest (parameters.ts checks it whole).
 *  - shared/movement/<id>/holidays.json, school-days.json (C), weather-normal.json (tools/movement/weather_normal.ts).
 *  - the baked city's meta.json, and the stations.json it names (N): which stations have nodes to send people along. */
import { existsSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { CITY } from '../../../shared/city.ts';
import { parameters, type Parameters } from '../../../shared/movement/parameters.ts';
import type { Mode, StationsFile } from '../../../shared/movement/shapes.ts';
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
  /** the counts table's week, by the day of the week: what the counters' sentence sets a count against. Null until the counts
   *  table carries each counter's mean by day of the week and each feed's spread by hour of the week (C's fields, asked for on
   *  8 December), and while it is null the counters' sentence is not said */
  week?: CountsWeek | null;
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

export type Say = (m: string) => void;
const tell: Say = (m) => console.warn(`movement: ${m}`);

type Obj = Record<string, unknown>;
const isObj = (x: unknown): x is Obj => !!x && typeof x === 'object' && !Array.isArray(x);
const isNum = (x: unknown): x is number => typeof x === 'number' && Number.isFinite(x);
const isStr = (x: unknown): x is string => typeof x === 'string';
const strs = (x: unknown): x is string[] => Array.isArray(x) && x.every(isStr);
/** A file's name as the log gives it: from the repository's root, where it lies within it. */
const nameOf = (path: string) => (path.startsWith(ROOT) ? relative(ROOT, path) : path);

/** A file as JSON, or null: missing (said only where `needed`), unreadable, or not of the shape `sound` makes of it (said). */
function table<T>(path: string, sound: (x: unknown) => T | null, without: string, say: Say, needed = false): T | null {
  const name = nameOf(path);
  if (!existsSync(path)) { if (needed) say(`${name} is missing: ${without}`); return null; }
  let x: unknown;
  try { x = JSON.parse(readFileSync(path, 'utf8')); } catch (e) { say(`${name} cannot be read (${String((e as Error).message).slice(0, 80)}): ${without}`); return null; }
  const t = sound(x); if (t === null) say(`${name} is not in the shape the present hour reads: ${without}`);
  return t;
}

const DAYS = ['weekday', 'saturday', 'sunday'] as const;
/** stations.json as far as the present hour can read it, with what it had to drop said; null where nothing is left. */
function soundStations(x: unknown, name: string, say: Say): Tables['stations'] | null {
  if (!isObj(x) || !Array.isArray(x.stations)) return null;
  const feedOk = (f: unknown) => isObj(f) && isStr(f.adapter) && Array.isArray(f.ids) && strs(f.names);
  const stations = x.stations.filter((s): s is Obj => isObj(s) && isStr(s.id) && isStr(s.name) && isNum(s.lat) && isNum(s.lon) && strs(s.modes) && Array.isArray(s.feeds) && s.feeds.every(feedOk))
    .map((s) => ({ ...s, ...(s.lines !== undefined && !strs(s.lines) ? { lines: undefined } : {}), ...(s.venues !== undefined && !Array.isArray(s.venues) ? { venues: undefined } : {}) }));
  const venues = Array.isArray(x.venues) ? x.venues.filter((g) => isObj(g) && isStr(g.id) && isStr(g.name) && isNum(g.lat) && isNum(g.lon)) : [];
  let fullness = x.fullness as StationsFile['fullness'] | undefined, lines = 0;
  if (fullness !== undefined) {
    const f = fullness as unknown as Obj;
    if (!isObj(f) || !strs(f.categories) || !isObj(f.people) || !Array.isArray(f.lines)) { say(`${name}: its usual fullness is not in the shape the present hour reads, so no vehicle is set against a usual`); fullness = undefined; }
    else {
      const cell = (c: unknown) => c === null || c === undefined || (Array.isArray(c) && c.length === (f.categories as string[]).length && c.every(isNum));
      const ok = f.lines.filter((l) => isObj(l) && isStr(l.line) && isStr(l.mode) && DAYS.every((d) => l[d] === undefined || (Array.isArray(l[d]) && (l[d] as unknown[]).every(cell))));
      lines = f.lines.length - ok.length; fullness = { ...(f as unknown as NonNullable<StationsFile['fullness']>), lines: ok as never };
    }
  }
  const dropped = [[x.stations.length - stations.length, 'station'], [(Array.isArray(x.venues) ? x.venues.length : 0) - venues.length, 'ground'], [lines, 'line of the usual fullness']] as const;
  for (const [n, what] of dropped) if (n > 0) say(`${name}: ${n} ${what}${n > 1 ? 's' : ''} the present hour cannot read, left out`);
  if (!stations.length) return null;
  return { ...(x as unknown as StationsFile), stations: stations as never, venues: venues as never, fullness };
}

const soundHolidays = (x: unknown): HolidaysFile | null =>
  isObj(x) && isObj(x.dates) && Object.values(x.dates).every(isStr) ? { sources: strs(x.sources) ? x.sources : [], missing: strs(x.missing) ? x.missing : [], years: Array.isArray(x.years) ? x.years.filter(isNum) : [], dates: x.dates as Record<string, string> } : null;
function soundSchool(x: unknown): SchoolDaysFile | null {
  if (!isObj(x) || !Array.isArray(x.terms)) return null;
  const terms = x.terms.filter((t) => isObj(t) && isStr(t.first) && isStr(t.last)).map((t) => ({ ...t, closed: strs(t.closed) ? t.closed : undefined }));
  return terms.length || !x.terms.length ? { terms: terms as SchoolDaysFile['terms'] } : null;
}
const soundNormal = (x: unknown): Normal | null => (isObj(x) && isObj(x.walk) && isObj(x.ride) ? (x as unknown as Normal) : null);
function soundParameters(x: unknown): Parameters | null { try { return parameters(x); } catch { return null; } }

/** The city's shared tables (shared/movement/<id>/ and parameters.json), with no baked city behind them: what the tests and
 *  the replays read, every station drawn. Null where stations.json or parameters.json cannot be read. */
export function readTables(dir = join(ROOT, 'shared/movement', CITY.id), say: Say = tell): Tables | null {
  const at = join(dir, 'stations.json'), name = nameOf(at);
  const stations = table(at, (x) => soundStations(x, name, say), 'the present hour lies dormant', say); if (!stations) return null;
  const P = table(join(dir, '..', 'parameters.json'), soundParameters, 'the present hour lies dormant', say, true); if (!P) return null;
  return {
    stations, P,
    holidays: table(join(dir, 'holidays.json'), soundHolidays, 'every day is taken by its weekday, with no public holidays', say, true),
    school: table(join(dir, 'school-days.json'), soundSchool, 'no day is taken for a school day', say, true),
    normal: table(join(dir, 'weather-normal.json'), soundNormal, 'the weather is set against a dry, mild hour', say),
    // no counts table carries a mean by day of the week nor a spread by hour of the week yet
    week: null,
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
  if (!isStr(meta.movement) || !existsSync(join(baked, meta.movement))) { say(`the baked city's meta.json (${at}) names no movement.json, the typical week the reading differs from: the present hour lies dormant`); return null; }
  const t = readTables(dir, say); if (!t) return null;
  if (!isStr(meta.stations)) { say('the baked city names no stations.json: the reading carries no pulses'); return { ...t, drawn: new Set() }; }
  const nodes = table(join(baked, meta.stations), (x) => (Array.isArray(x) ? x : null), 'the reading carries no pulses', say, true) ?? [];
  const ok = nodes.filter((s): s is Obj => isObj(s) && isStr(s.id) && Array.isArray(s.nodes));
  if (ok.length < nodes.length) say(`${nameOf(join(baked, meta.stations))}: ${nodes.length - ok.length} of its entries are not a station's nodes, left out`);
  return { ...t, drawn: new Set(ok.filter((s) => (s.nodes as unknown[]).length > 0).map((s) => s.id as string)) };
}
