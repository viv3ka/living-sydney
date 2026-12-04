import { defineAdapter } from '../../core/adapter.ts';
import { setting, type City } from '../../../../shared/city.ts';

const r = (v: number, n = 2) => Math.round(v * 10 ** n) / 10 ** n;
type Harbour = NonNullable<City['harbour']>;

/** The model's hourly times moved to the gauge's: by `hi` at each hourly high of the model, by `lo` at each low, and in
 *  proportion between them. With one lag for both it is a plain shift. */
export function gaugeTimes(T: number[], L: (number | null)[], hi: number, lo: number): number[] {
  if (hi === lo) return T.map((t) => t + hi);
  const knots: [number, number][] = [];
  for (let k = 1; k < T.length - 1; k++) {
    const a = L[k - 1], b = L[k], c = L[k + 1]; if (a == null || b == null || c == null) continue;
    if (b >= a && b > c) knots.push([T[k], hi]); else if (b <= a && b < c) knots.push([T[k], lo]);
  }
  if (!knots.length) return T.map((t) => t + (hi + lo) / 2);
  return T.map((t) => {
    const j = knots.findIndex(([x]) => x >= t); if (j === 0) return t + knots[0][1]; if (j < 0) return t + knots.at(-1)![1];
    const [x0, s0] = knots[j - 1], [x1, s1] = knots[j]; return t + s0 + ((s1 - s0) * (t - x0)) / (x1 - x0);
  });
}

/** The tide at the harbour from the model's hourly sea level about mean sea level (`time` in GMT, as Open-Meteo gives it):
 *  the level now, the next turns and a curve from six hours back to 42 ahead. */
export function tideAt(hourly: { time?: string[]; sea_level_height_msl?: (number | null)[] }, H: Harbour, now: number) {
  const T0: number[] = (hourly.time ?? []).map((s: string) => Date.parse(s + ':00Z')), raw = hourly.sea_level_height_msl ?? [], k = H.tideRange ?? 1;
  const lagHi = (H.tideLagMin ?? 0) * 60e3, lagLo = (H.tideLagLowMin ?? H.tideLagMin ?? 0) * 60e3, T = gaugeTimes(T0, raw, lagHi, lagLo);
  const L: (number | null)[] = k === 1 ? raw : raw.map((v) => (v == null ? v : v * k));
  const i = T.findIndex((t) => t > now);
  if (i < 2 || i > T.length - 2 || [L[i - 2], L[i - 1], L[i], L[i + 1]].some((v) => v == null)) throw new Error('Open-Meteo marine: no sea level around now');
  // Catmull-Rom through the hourly values: smooth, and it passes through every value the model gave
  const at = (t: number): number | undefined => {
    const k = T.findIndex((x) => x > t); if (k < 2 || k > T.length - 2) return undefined;
    const [a, b, c, e] = [L[k - 2], L[k - 1], L[k], L[k + 1]]; if (a == null || b == null || c == null || e == null) return undefined;
    const u = (t - T[k - 1]) / (T[k] - T[k - 1]);
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u * u * u);
  };
  // each turn of the tide: the vertex of the parabola through an hourly extreme and its neighbours
  const turns: { t: number; type: 'H' | 'L'; m: number }[] = [];
  for (let k = 1; k < T.length - 1; k++) {
    const a = L[k - 1], b = L[k], c = L[k + 1]; if (a == null || b == null || c == null) continue;
    const hi = b >= a && b > c, lo = b <= a && b < c; if (!hi && !lo) continue;
    const den = a - 2 * b + c, off = den ? (0.5 * (a - c)) / den : 0;
    turns.push({ t: Math.round((T[k] + off * 3600e3) / 60e3) * 60e3, type: hi ? 'H' : 'L', m: r(b - 0.25 * (a - c) * off) });
  }
  const level = at(now)!, next = turns.filter((x) => x.t > now).slice(0, 5), curve: { t: number; m: number }[] = [];
  for (let x = now - 6 * 3600e3; x <= now + 42 * 3600e3; x += 1800e3) { const m = at(x); if (m !== undefined) curve.push({ t: Math.round(x / 1000) * 1000, m: r(m) }); }
  return { level, next, curve, turns, T0 };
}

/**
 * Tide and sea state from Open-Meteo's marine model, read in the open sea outside the harbour (shared/cities/<id>.json): at
 * `harbour.tideAt`, or else at the harbour's latitude on the near edge of the open sea. The hourly sea level about mean sea level
 * carries the tide; waves and surface temperature come with it. A model, not a gauge: it sets the water level and the swell in
 * the scene and is marked estimated. It knows no flood stage and measures no surge.
 *
 * The harbour's gauge turns later than the model's open water, by `harbour.tideLagMin`. For Sydney that is 36 minutes:
 * across the 54 turns the Bureau of Meteorology predicted for Fort Denison from 20 November to 3 December 2026 the lag
 * averaged 35.6 minutes (s.d. 5.4, highs and lows alike), and the heights agreed to 6 cm (s.d.) once the datums were
 * matched. With the lag applied, expect the turns to fall within about ten minutes of the published ones.
 *
 * Melbourne's gauge, Williamstown, lies at the head of Port Phillip, whose narrow entrance holds the tide back and cuts it down:
 * read at the Heads (38.29°S 144.63°E, the model's cell), the model's high water reaches Williamstown 229 minutes later, its low
 * water 260 minutes later, and Williamstown's range is 0.34 of the model's there. Fitted on the 110 turns the Bureau of
 * Meteorology predicted for Williamstown from 29 October to 26 November 2026 and tried on the 59 from 27 November to 12 December,
 * high water fell within 23 minutes of the published time (s.d., at most 38) and low water within 17 (at most 59): 53 of the 59
 * within half an hour. Heights agreed to 6 cm (s.d., at most 14) once the datums were matched. Twice as far off as Sydney's, so
 * the activity feed says "about". Read inside the bay the model is worse: in its cell beside Williamstown the tide turns about
 * four hours early, a third too large, and scattered by an hour and a half (r.m.s.) even after the best single lag.
 */
export default defineAdapter({
  id: 'sea-state',
  intervalMs: 10 * 60e3,
  staleAfterMs: 3 * 3600e3,
  async poll(ctx) {
    const now = Date.now(), H = setting('harbour'), { lat, lon } = H.tideAt ?? { lat: H.lat, lon: setting('ocean').near.west };
    let d = ctx.cacheGet<any>('marine');
    if (!d) {
      d = await ctx.json(`https://marine-api.open-meteo.com/v1/marine?latitude=${lat}&longitude=${lon}&hourly=sea_level_height_msl,wave_height,wave_period,wave_direction,sea_surface_temperature&timezone=GMT&past_days=1&forecast_days=3`);
      ctx.cacheSet('marine', d, 3 * 3600e3); // the model runs a few times a day; the tide between its hours is worked out here
    }
    const h = d.hourly ?? {}, { level, next, curve, T0 } = tideAt(h, H, now);
    const j = T0.findIndex((t) => t > now), hour = (k: string): number | undefined => { const v = h[k]?.[j > 0 && now - T0[j - 1] < T0[j] - now ? j - 1 : j]; return typeof v === 'number' ? v : undefined; }; // waves and temperature are the open sea's, so not lagged
    const model = `Open-Meteo marine model, ${Math.abs(d.latitude).toFixed(2)}°${d.latitude < 0 ? 'S' : 'N'} ${Math.abs(d.longitude).toFixed(2)}°${d.longitude < 0 ? 'W' : 'E'}`, sst = hour('sea_surface_temperature');
    const station = H.tideAt || H.tideLagLowMin != null || H.tideRange != null ? `${model}, timed and scaled for ${H.name}` : model;
    ctx.env('tide', JSON.parse(JSON.stringify({ levelMsl: r(level, 3), trend: next[0] ? (next[0].type === 'H' ? 'rising' : 'falling') : undefined, next, curve, waterTempC: sst, waterTempStation: model, datum: 'MSL', station })), now, 'estimated');
    ctx.env('sea', JSON.parse(JSON.stringify({ waveM: hour('wave_height'), periodS: hour('wave_period'), dirDeg: hour('wave_direction'), waterTempC: sst, station: model })), now, 'estimated');
  },
});
