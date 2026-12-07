/** The day as the present hour reads it (docs/ACTIVE_TRAVEL_PLAN.md, part 3, "The day"): a weekday, Saturday, Sunday or public
 *  holiday; school in or out; sunrise and sunset; whether it is dark now, and how often this clock hour is dark across the
 *  year, so that darkness can be set against the usual it is already part of. Pure: the files are passed in. */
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
  /** the sun is more than 6° below the horizon (civil twilight is over) */
  dark: boolean;
  /** the share of the year's days on which this clock hour's middle is dark */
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

/** Sunrise and sunset on a local date, local hours: where the sun's elevation crosses RISE, found to the second, read on the
 *  local clock (on the two days the clocks change, the hours since midnight are an hour off it). A day with no rise or no
 *  set (none in Australia) gives [0, 24]. */
export function sunHours(date: string, p: Place): [number, number] {
  const t0 = at(date, 0, p.timeZone), step = 10 * 60e3, out: number[] = [];
  let a = elevation(t0, p);
  for (let t = t0 + step; t <= t0 + 24 * 3600e3 && out.length < 2; t += step) {
    const b = elevation(t, p);
    if ((a < RISE) !== (b < RISE)) { let x = t - step, y = t; for (let i = 0; i < 12; i++) { const m = (x + y) / 2; if ((elevation(m, p) < RISE) === (a < RISE)) x = m; else y = m; } out.push(local(x, p.timeZone).hour); }
    a = b;
  }
  return out.length === 2 ? [round2(out[0]), round2(out[1])] : [0, 24];
}
const round2 = (h: number) => Math.round(h * 100) / 100;

/** For each clock hour, the share of a year's days on which the hour's middle is dark (DARK_BELOW). The usual of an hour
 *  (counts.json, the fitted week) is a mean over the year's days, dark and light alike, so a multiplier for darkness must be
 *  set against this share: dark × m / (share × m + 1 − share). */
export function darkShares(year: number, p: Place): number[] {
  const n = new Array(24).fill(0); let days = 0;
  for (let t = Date.UTC(year, 0, 1, 12); t < Date.UTC(year + 1, 0, 1); t += 86400e3) {
    const date = local(t, p.timeZone).date; days++;
    for (let h = 0; h < 24; h++) if (elevation(at(date, h + 0.5, p.timeZone), p) < DARK_BELOW) n[h]++;
  }
  return n.map((v) => Math.round((v / days) * 1000) / 1000);
}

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

/** Everything about the day at `ms`. `shares` is darkShares for the year (computed once a year by the caller). */
export function today(ms: number, p: Place, holidays: HolidaysFile | null, school: SchoolDaysFile | null, shares: number[]): Today {
  const l = local(ms, p.timeZone), d = dayOf(l.date, l.weekday, holidays);
  return {
    date: l.date, hour: l.hour, day: d.day, kind: kindOf(d.day), holiday: d.holiday,
    school: schoolDay(l.date, l.weekday, holidays, school),
    sun: sunHours(l.date, p), dark: elevation(ms, p) < DARK_BELOW, darkShare: shares[Math.min(23, Math.floor(l.hour))] ?? 0,
  };
}
