import { defineAdapter } from '../../core/adapter.ts';
import { CITY, setting } from '../../../../shared/city.ts';

const r = (v: number, n = 2) => Math.round(v * 10 ** n) / 10 ** n;

/**
 * Tide and sea state from Open-Meteo's marine model, at the harbour's latitude on the near edge of the open sea
 * (shared/cities/<id>.json). The hourly sea level about mean sea level carries the tide; waves and surface temperature come
 * with it. A model, not a gauge: it sets the water level and the swell in the scene and is marked estimated. It knows no
 * flood stage and measures no surge.
 *
 * The harbour's gauge turns later than the model's open water, by `harbour.tideLagMin`. For Sydney that is 36 minutes:
 * across the 54 turns the Bureau of Meteorology predicted for Fort Denison from 20 November to 3 December 2026 the lag
 * averaged 35.6 minutes (s.d. 5.4, highs and lows alike), and the heights agreed to 6 cm (s.d.) once the datums were
 * matched. With the lag applied, expect the turns to fall within about ten minutes of the published ones.
 */
export default defineAdapter({
  id: 'sea-state',
  intervalMs: 10 * 60e3,
  staleAfterMs: 3 * 3600e3,
  async poll(ctx) {
    const now = Date.now(), H = setting('harbour'), lat = H.lat, lon = setting('ocean').near.west;
    let d = ctx.cacheGet<any>('marine');
    if (!d) {
      d = await ctx.json(`https://marine-api.open-meteo.com/v1/marine?latitude=${lat}&longitude=${lon}&hourly=sea_level_height_msl,wave_height,wave_period,wave_direction,sea_surface_temperature&timezone=GMT&past_days=1&forecast_days=3`);
      ctx.cacheSet('marine', d, 3 * 3600e3); // the model runs a few times a day; the tide between its hours is worked out here
    }
    const h = d.hourly, lag = (H.tideLagMin ?? 0) * 60e3, T: number[] = (h?.time ?? []).map((s: string) => Date.parse(s + ':00Z') + lag), L: (number | null)[] = h?.sea_level_height_msl ?? [];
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
    const j = T.findIndex((t) => t - lag > now), hour = (k: string): number | undefined => { const v = h[k]?.[j > 0 && now - (T[j - 1] - lag) < T[j] - lag - now ? j - 1 : j]; return typeof v === 'number' ? v : undefined; }; // waves and temperature are the open sea's, so not lagged
    const station = `Open-Meteo marine model, ${Math.abs(d.latitude).toFixed(2)}°${d.latitude < 0 ? 'S' : 'N'} ${Math.abs(d.longitude).toFixed(2)}°${d.longitude < 0 ? 'W' : 'E'}`, sst = hour('sea_surface_temperature');
    ctx.env('tide', JSON.parse(JSON.stringify({ levelMsl: r(level, 3), trend: next[0] ? (next[0].type === 'H' ? 'rising' : 'falling') : undefined, next, curve, waterTempC: sst, waterTempStation: station, datum: 'MSL', station })), now, 'estimated');
    ctx.env('sea', JSON.parse(JSON.stringify({ waveM: hour('wave_height'), periodS: hour('wave_period'), dirDeg: hour('wave_direction'), waterTempC: sst, station })), now, 'estimated');
  },
});
