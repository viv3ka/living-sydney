/** The weather's multipliers for people on foot and on wheels now (docs/ACTIVE_TRAVEL_PLAN.md, part 3, "Weather"): each row of
 *  shared/movement/parameters.json's `weather` whose condition holds, multiplied together by row, from the weather the server
 *  already holds (the env reading `weather`). Pure.
 *
 *  What the parameters are set against, and so what the page's usual is multiplied by:
 *  - Rain, heat, wind, the hour after rain and riding's apparent temperature are each against a dry, mild hour
 *    (research-methods.md §3). The page's usual is a year's mean, wet and dry together, so each row is divided by its mean over
 *    the year's hours at the same clock hour (`Normal`, shared/movement/<id>/weather-normal.json, made by
 *    tools/movement/weather_normal.ts from a year of the city's hourly weather). Until that file exists the divisors are one,
 *    and a dry hour is drawn a little under the true usual of a dry hour (handoff-hour.md).
 *  - Darkness is set against how often this clock hour is dark across the year (day.ts, `darkShares`), which needs no data: a
 *    dark 6 pm in June is drawn against a usual that is already half dark.
 *  - Riding on a holiday is not applied: the page takes a holiday's usual from Sunday's, and the parameters' 0.25 and 1.37 are
 *    against a working weekday. */
import type { Multiplier, Parameters, WeatherRow } from '../../../shared/movement/parameters.ts';
import { use } from '../../../shared/movement/parameters.ts';
import type { ModeNow } from '../../../shared/movement/shapes.ts';

/** What conditions.ts reads of the env reading `weather` (server/src/adapters/env/weather.ts). */
export interface WeatherNow { tempC?: number; feelsC?: number; windMps?: number; gustMps?: number; precipMmH?: number; rainMmH?: number }

export interface Conditions {
  weather?: WeatherNow;
  /** millimetres fallen in the last two hours, from the readings the present hour has kept; undefined where it has not kept two
   *  hours yet */
  rain2h?: number;
  /** the local hour */
  hour: number;
  dark: boolean;
  /** the share of the year's days on which this clock hour is dark */
  darkShare: number;
  /** the divisors that set the weather against its yearly mean; none, all one */
  normal?: Normal | null;
}

/** For each mode and row, 24 divisors by clock hour: the mean of the row's weather multiplier over a year's hours at that clock
 *  hour, darkness left out (it is set against its own share). shared/movement/<id>/weather-normal.json. */
export interface Normal { about?: string; src?: string; walk: Record<WeatherRow, number[]>; ride: Record<WeatherRow, number[]> }

const ROWS: WeatherRow[] = ['commute', 'utility', 'recreation'];
/** Under this, millimetres an hour, an hour is dry: the lowest band any parameter starts at. */
export const DRY = 0.1;

const num = (p: Multiplier) => { const v = use(p); return typeof v === 'number' ? v : Array.isArray(v) ? (v[0] + v[1]) / 2 : null; };
const inBand = (v: number | undefined, over?: [number, number | null]) => v !== undefined && !!over && v >= over[0] && (over[1] === null || v < over[1]);
const rowWords: Record<string, string> = { commute: 'commuting', utility: 'errands', recreation: 'leisure' };
const fmt = (v: number) => (v < 1 ? `${Math.round((1 - v) * 100)}% fewer` : `${Math.round((v - 1) * 100)}% more`);
/** Millimetres as a visitor reads them: one decimal under ten, dropped where it is nought ("3", "0.4", "12"). */
export const mm = (v: number) => String(v >= 10 ? Math.round(v) : Math.round(v * 10) / 10);

/** One mode's multipliers and the words for them: what holds, then what it does ("rain, 3 mm an hour: 35% fewer for
 *  commuting and errands"), each said once (the site's words, docs/ACTIVE_TRAVEL_PLAN.md). */
function modeNow(P: Parameters, mode: 'walk' | 'ride', c: Conditions): ModeNow {
  // each condition once, with what it does to each row: "rain, 3 mm an hour: 35% fewer for commuting and errands, 59% fewer for leisure"
  const m: Record<WeatherRow, number> = { commute: 1, utility: 1, recreation: 1 }, said = new Map<string, string[]>();
  const w = c.weather, rain = w?.precipMmH ?? w?.rainMmH, dry = rain !== undefined && rain < DRY;
  const apply = (rows: WeatherRow[], v: number, words: string) => {
    if (v === 1 || !Number.isFinite(v)) return;
    for (const r of rows) m[r] *= v;
    (said.get(words) ?? said.set(words, []).get(words)!).push(`${fmt(v)} ${rows.length === 3 ? 'for every purpose' : 'for ' + rows.map((r) => rowWords[r]).join(' and ')}`);
  };
  for (const p of P.weather) {
    if (p.mode !== mode) continue;
    const v = num(p); if (v === null) continue;
    switch (p.when) {
      case 'rain': if (inBand(rain, p.over)) apply(p.rows, v, `rain, ${mm(rain!)} mm an hour`); break;
      case 'after-rain': if (dry && inBand(c.rain2h, p.over)) apply(p.rows, v, `after rain, ${mm(c.rain2h!)} mm in two hours`); break;
      case 'heat': if (dry && c.hour >= 10 && c.hour < 19 && inBand(w?.tempC, p.over)) apply(p.rows, v, `heat, ${Math.round(w!.tempC!)} °C`); break;
      case 'wind': {
        // walking's band is in gusts; riding's in the wind's mean speed
        const kmh = (mode === 'walk' ? w?.gustMps : w?.windMps); if (kmh !== undefined && inBand(kmh * 3.6, p.over)) apply(p.rows, v, `${mode === 'walk' ? 'gusts' : 'wind'}, ${Math.round(kmh * 3.6)} km/h`); break;
      }
      case 'dark': {
        // against this clock hour's own mix of dark and light days
        const mean = c.darkShare * v + (1 - c.darkShare), rel = (c.dark ? v : 1) / mean;
        // what it is now, and what this hour is on the other days its usual is the mean of
        if (Math.abs(rel - 1) > 0.005) apply(p.rows, rel, c.dark ? `dark, where this hour is light on ${Math.round((1 - c.darkShare) * 100)}% of days` : `light, where this hour is dark on ${Math.round(c.darkShare * 100)}% of days`);
        break;
      }
      case 'rain-light': case 'rain-heavy': {
        const light = Number(use(P.rideRainBands.lightFrom) ?? DRY), heavy = Number(use(P.rideRainBands.heavyFrom) ?? 2);
        if (rain !== undefined && (p.when === 'rain-light' ? rain >= light && rain < heavy : rain >= heavy)) apply(p.rows, v, `${p.when === 'rain-light' ? 'light' : 'heavy'} rain, ${mm(rain)} mm an hour`);
        break;
      }
      case 'holiday': break; // the page's Sunday usual is the holiday's (see above)
    }
  }
  if (mode === 'ride' && w?.feelsC !== undefined) {
    const k = Number(use(P.rideTemperature.k)), best = Number(use(P.rideTemperature.best)), s = use(P.rideTemperature.recreationSensitivity);
    const sens = Array.isArray(s) ? (s[0] + s[1]) / 2 : Number(s ?? 1), d2 = (w.feelsC - best) ** 2;
    if (Number.isFinite(k) && Number.isFinite(best) && d2 > 0) {
      const commute = Math.exp(-k * d2), rec = Math.exp(-k * sens * d2);
      if (commute < 0.995) { m.commute *= commute; m.utility *= commute; m.recreation *= rec; said.set(`feels like ${Math.round(w.feelsC)} °C`, [`${fmt(commute)} for commuting and errands`, `${fmt(rec)} for leisure`]); }
    }
  }
  const out: ModeNow = {};
  const h = Math.min(23, Math.max(0, Math.floor(c.hour)));
  for (const r of ROWS) { const v = m[r] / (c.normal?.[mode]?.[r]?.[h] || 1); if (Math.abs(v - 1) >= 0.005) out[r] = Math.round(v * 1000) / 1000; }
  if (said.size) out.why = [...said].map(([k, v]) => `${k}: ${v.join(', ')}`).join('; ');
  return out;
}

/** The multipliers for walking and riding now. */
export function conditionsNow(P: Parameters, c: Conditions): { walk: ModeNow; ride: ModeNow } {
  return { walk: modeNow(P, 'walk', c), ride: modeNow(P, 'ride', c) };
}

/** Rain kept between readings, so that "the last two hours" can be read: one sample a minute at most, taken while the weather
 *  is the present. A sample stands for at most `HOLD` after it, so a stretch with no sample (the server stopped, or the
 *  weather fell silent) is not known, and the two hours are said only where nearly all of them are. */
export class RainMemory {
  static readonly HOLD = 5 * 60e3;
  private s: { t: number; mmh: number }[] = [];
  add(t: number, mmh: number | undefined) {
    if (mmh === undefined) return; const last = this.s.at(-1); if (last && t - last.t < 60e3) return;
    this.s.push({ t, mmh }); while (this.s.length && t - this.s[0].t > 2.5 * 3600e3) this.s.shift();
  }
  /** millimetres in the two hours to `now`, or undefined where less than two hours less five minutes of them is known */
  last2h(now: number): number | undefined {
    const from = now - 2 * 3600e3; let mm = 0, known = 0;
    for (let i = 0; i < this.s.length; i++) {
      const a = Math.max(this.s[i].t, from), b = Math.min(this.s[i + 1]?.t ?? now, now, this.s[i].t + RainMemory.HOLD);
      if (b > a) { mm += (this.s[i].mmh * (b - a)) / 3600e3; known += b - a; }
    }
    if (known < 2 * 3600e3 - 5 * 60e3) return undefined;
    return Math.round(mm * 100) / 100;
  }
  toJSON() { return this.s; }
  static from(x: unknown) { const r = new RainMemory(); if (Array.isArray(x)) r.s = x.filter((v) => typeof v?.t === 'number' && typeof v?.mmh === 'number'); return r; }
}

/** The divisors (`Normal`) from a year of hourly weather: for each clock hour, the mean of each row's multiplier over the
 *  year's hours at that clock hour, darkness left out. `hours` is the year, each with its local clock hour and the millimetres
 *  of the two hours before it. */
export function normalFrom(P: Parameters, hours: { hour: number; weather: WeatherNow; rain2h?: number }[]): Normal {
  const sum = { walk: rowsOf(), ride: rowsOf() }, n = new Array(24).fill(0);
  for (const h of hours) {
    const c = conditionsNow(P, { weather: h.weather, rain2h: h.rain2h, hour: h.hour, dark: false, darkShare: 0 }), k = Math.floor(h.hour); n[k]++;
    for (const mode of ['walk', 'ride'] as const) for (const r of ROWS) sum[mode][r][k] += c[mode][r] ?? 1;
  }
  const mean = (a: number[]) => a.map((v, k) => (n[k] ? Math.round((v / n[k]) * 1000) / 1000 : 1));
  return { walk: { commute: mean(sum.walk.commute), utility: mean(sum.walk.utility), recreation: mean(sum.walk.recreation) }, ride: { commute: mean(sum.ride.commute), utility: mean(sum.ride.utility), recreation: mean(sum.ride.recreation) } };
}
const rowsOf = (): Record<WeatherRow, number[]> => ({ commute: new Array(24).fill(0), utility: new Array(24).fill(0), recreation: new Array(24).fill(0) });
