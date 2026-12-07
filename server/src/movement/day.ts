/** The day as the present hour reads it (docs/ACTIVE_TRAVEL_PLAN.md, part 3, "The day"): a weekday, Saturday, Sunday or public
 *  holiday; school in or out; sunrise and sunset; how dark the hour around now is, and how dark the hour around this time of
 *  day is across the year, so that darkness can be set against the usual it is already part of. Both are taken the same way,
 *  over the same hour by the local clock, from each day's civil dawn and dusk, so that neither steps at sunrise or sunset.
 *  Pure: the files are passed in. */
import { altaz, sun } from '../adapters/science/_astro.ts';
import type { DayKind } from './stations.ts';

export type Day = 'weekday' | 'saturday' | 'sunday' | 'holiday';

/** shared/movement/<id>/holidays.json (tools/movement/holidays_json.py) */
export interface HolidaysFile { sources: string[]; years: number[]; missing: string[]; dates: Record<string, string> }
/** shared/movement/<id>/school-days.json (workstream C): the terms, each with its first and last day and the days within it
 *  the schools are closed */
export interface SchoolDaysFile { terms: { year: number; term: number; first: string; last: string; closed?: string[] }[] }

export interface Place { lat: number; lon: number; timeZone: string }

export interface Today {
  /** the local date, YYYY-MM-DD */
  date: string;
  /** the local hour, with its fraction */
  hour: number;
  day: Day;
  /** the kind of day the tables have: a holiday is a Sunday (as the page and Victoria's tables take it) */
  kind: DayKind;
  holiday?: string;
  school: boolean;
  /** sunrise and sunset, local hours */
  sun: [number, number];
  /** the share of the hour around now (half an hour either side, by the local clock) that is dark today: the sun more than 6°
   *  below the horizon, civil twilight over */
  dark: number;
  /** the same share at this time of day, the mean over the year's days */
  darkShare: number;
}

/** The sun more than this far below the horizon is dark: the end of civil twilight, when street lighting carries the street. */
export const DARK_BELOW = -6;
/** Sunrise and sunset: the sun's upper edge on the horizon, with refraction. */
const RISE = -0.833;

const fmt = new Map<string, Intl.DateTimeFormat>();
/** The local calendar date, hour and weekday (0 Sunday) of an instant. */
export function local(ms: number, timeZone: string): { date: string; hour: number; weekday: number } {
  let f = fmt.get(timeZone);
  if (!f) fmt.set(timeZone, (f = new Intl.DateTimeFormat('en-AU', { timeZone, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', weekday: 'short' })));
  const p = Object.fromEntries(f.formatToParts(new Date(ms)).map((x) => [x.type, x.value]));
  return { date: `${p.year}-${p.month}-${p.day}`, hour: +p.hour + +p.minute / 60 + +p.second / 3600, weekday: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday) };
}
/** The instant a local date's clock reads `hour` (on the day the clocks change, the first such instant). */
export function at(date: string, hour: number, timeZone: string): number {
  const [y, m, d] = date.split('-').map(Number), want = Date.UTC(y, m - 1, d) + hour * 3600e3;
  let t = want;
  // move the instant by however far its local clock (read as if it were UTC) is from the clock wanted
  for (let i = 0; i < 3; i++) { const l = local(t, timeZone), [ly, lm, ld] = l.date.split('-').map(Number); t += want - (Date.UTC(ly, lm - 1, ld) + l.hour * 3600e3); }
  return Math.round(t);
}

const elevation = (ms: number, p: Place) => altaz(sun(ms), ms, p.lat, p.lon).el;

/** Where the sun's elevation crosses `below` on a local date, local hours, found to the second, read on the local clock (on
 *  the two days the clocks change, the hours since midnight are an hour off it). A day with no crossing either way (none in
 *  Australia) gives [0, 24]. */
function crossings(date: string, p: Place, below: number): [number, number] {
  const t0 = at(date, 0, p.timeZone), step = 10 * 60e3, out: number[] = [];
  let a = elevation(t0, p);
  for (let t = t0 + step; t <= t0 + 24 * 3600e3 && out.length < 2; t += step) {
    const b = elevation(t, p);
    if ((a < below) !== (b < below)) { let x = t - step, y = t; for (let i = 0; i < 12; i++) { const m = (x + y) / 2; if ((elevation(m, p) < below) === (a < below)) x = m; else y = m; } out.push(local(x, p.timeZone).hour); }
    a = b;
  }
  return out.length === 2 ? [out[0], out[1]] : [0, 24];
}
/** Sunrise and sunset on a local date, local hours: where the sun's upper edge meets the horizon (RISE). */
export function sunHours(date: string, p: Place): [number, number] { const [a, b] = crossings(date, p, RISE); return [round2(a), round2(b)]; }
/** Civil dawn and dusk on a local date, local hours: where the sun passes DARK_BELOW. */
export const twilight = (date: string, p: Place): [number, number] => crossings(date, p, DARK_BELOW);
const round2 = (h: number) => Math.round(h * 100) / 100;

/** Half the span, local hours, that darkness is taken over: the hour around an instant. */
const HALF = 0.5;
/** The share of the hour around `clock` (local hours) that is dark on a day with this civil dawn and dusk. A span past
 *  midnight either way is night (no Australian dawn comes before half past three). */
export function darkIn(clock: number, [dawn, dusk]: [number, number]): number {
  const a = clock - HALF, b = clock + HALF, lit = Math.max(0, Math.min(b, dusk) - Math.max(a, dawn));
  return 1 - lit / (b - a);
}

/** Each day's civil dawn and dusk over a year (twilight), from which `darkShareAt` takes the year's share at any time of day.
 *  The usual of an hour (counts.json, the fitted week) is a mean over the year's days, dark and light alike, so a multiplier
 *  for darkness is set against this share: (dark × m + 1 − dark) / (share × m + 1 − share). */
export function darkYear(year: number, p: Place): [number, number][] {
  const out: [number, number][] = [];
  for (let t = Date.UTC(year, 0, 1, 12); t < Date.UTC(year + 1, 0, 1); t += 86400e3) out.push(twilight(local(t, p.timeZone).date, p));
  return out;
}
/** The year's mean share of the hour around `clock` (local hours) that is dark. */
export const darkShareAt = (clock: number, year: [number, number][]) => (year.length ? year.reduce((a, d) => a + darkIn(clock, d), 0) / year.length : 0);

/** Within a term, a weekday that is no public holiday and no day the term closes. */
export function schoolDay(date: string, weekday: number, holidays: HolidaysFile | null, school: SchoolDaysFile | null): boolean {
  if (!school || weekday === 0 || weekday === 6 || holidays?.dates[date]) return false;
  return school.terms.some((t) => t.first <= date && date <= t.last && !t.closed?.includes(date));
}

/** The kind of day: a public holiday where holidays.json names the date, else by the weekday. */
export function dayOf(date: string, weekday: number, holidays: HolidaysFile | null): { day: Day; holiday?: string } {
  const h = holidays?.dates[date];
  if (h) return { day: 'holiday', holiday: h };
  return { day: weekday === 0 ? 'sunday' : weekday === 6 ? 'saturday' : 'weekday' };
}
export const kindOf = (d: Day): DayKind => (d === 'holiday' ? 'sunday' : d);

/** Everything about the day at `ms`. `year` is darkYear for the year (computed once a year by the caller). */
export function today(ms: number, p: Place, holidays: HolidaysFile | null, school: SchoolDaysFile | null, year: [number, number][]): Today {
  const l = local(ms, p.timeZone), d = dayOf(l.date, l.weekday, holidays);
  return {
    date: l.date, hour: l.hour, day: d.day, kind: kindOf(d.day), holiday: d.holiday,
    school: schoolDay(l.date, l.weekday, holidays, school),
    sun: sunHours(l.date, p), dark: darkIn(l.hour, twilight(l.date, p)), darkShare: darkShareAt(l.hour, year),
  };
}
