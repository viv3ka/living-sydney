import { defineAdapter } from '../../core/adapter.ts';
import { inBounds, type CityEvent, type Entity } from '../../../../shared/model.ts';
import { readings } from './_readings.ts';

/**
 * EPA Victoria's air and swimming-water readings, from the routes behind its own "Check air and water quality" map. EPA puts
 * everything on its website under CC BY 4.0 (epa.vic.gov.au/copyright: "© Copyright State Government of Victoria"), its
 * disclaimer sets no limit on automated use, and robots.txt asks only for two seconds between requests, which `polite` keeps.
 * The documented route is the keyed Environment Monitoring API (EPA_VIC_API_KEY); its replies are not public, so it waits for a
 * key and a captured reply (registry/melbourne/env.json, epa-vic-environment-monitoring-api).
 */
const API = 'https://www.epa.vic.gov.au/api/environment', PAGE = 'https://www.epa.vic.gov.au/check-air-and-water-quality';

let last = 0;
/** Two seconds between requests to EPA's site, as its robots.txt asks, though both feeds start together. */
async function polite() {
  const at = Math.max(Date.now(), last + 2000); last = at;
  if (at > Date.now()) await new Promise((r) => setTimeout(r, at - Date.now()));
}

const ENT: Record<string, string> = { micro: 'µ', sup2: '²', sup3: '³', deg: '°', amp: '&', nbsp: ' ' };
/** EPA writes units as HTML entities ("&micro;g/m&sup3;"). */
export const unit = (s: string) => s.replace(/&(#\d+|[a-z]\w*);/gi, (m, k: string) => (k[0] === '#' ? String.fromCharCode(+k.slice(1)) : ENT[k] ?? m));

/** What EPA measures, in the order shown, with the unit to assume where a reading comes without one. */
const PARAM: [key: string, name: string, unit: string][] = [
  ['PM2.5', 'PM2.5', 'µg/m³'], ['PM10', 'PM10', 'µg/m³'], ['Particles', 'Fine particles', 'µg/m³'], ['O3', 'Ozone', 'ppb'],
  ['NO2', 'Nitrogen dioxide', 'ppb'], ['SO2', 'Sulphur dioxide', 'ppb'], ['CO', 'Carbon monoxide', 'ppm'], ['Visibility', 'Visibility', 'km'],
];
/** EPA's health categories, mildest first. */
export const AIR = ['Good', 'Fair', 'Poor', 'Very poor', 'Extremely poor'];
const rank = (s: unknown) => AIR.findIndex((c) => c.toLowerCase() === String(s ?? '').trim().toLowerCase());

type Reading = { since?: string; until?: string; averageValue?: string | number; unit?: string; healthAdvice?: string };
/** One of EPA's air sites as a sensor: its readings for the past hour (and the past day for particles), with EPA's category. Null
 *  when it lies outside the map, has nothing this hour, or its newest hour ended more than three hours before `now`. */
export function airSite(s: any, now: number, inside: (lat: number, lon: number) => boolean = inBounds): Entity | null {
  const lat = +s.lat, lon = +s.lng; if (!Number.isFinite(lat) || !Number.isFinite(lon) || !inside(lat, lon)) return null;
  const P: Record<string, Reading[]> = s.parameters ?? {}, rows: [string, number | undefined, string][] = [];
  let t = 0;
  const get = (k: string, span: string): Reading | undefined => P[`${k}|${span}`]?.[0];
  for (const [k, name, u] of PARAM) {
    for (const [span, label] of [['1HR_AV', name], ['24HR_AV', `${name}, 24 hours`]] as const) {
      if (span === '24HR_AV' && !/^(PM2\.5|Particles)$/.test(k)) continue;
      const r = get(k, span), v = r?.averageValue == null || r.averageValue === '' ? NaN : +r.averageValue; if (!r || !Number.isFinite(v)) continue;
      rows.push([label, v, r.unit ? unit(r.unit) : u]);
      if (span === '1HR_AV') t = Math.max(t, Date.parse(r.until ?? '') || 0);
    }
  }
  t ||= Date.parse(s.until ?? '') || 0;
  const rd = readings(rows); if (!rd.length || !t || now - t > 3 * 3600e3) return null;
  const sensor = s.siteType === 'Sensor', cat = rank(s.healthAdvice) >= 0 ? AIR[rank(s.healthAdvice)] : null, by = PARAM.find(([k]) => k === s.healthParameter)?.[1] ?? s.healthParameter;
  return {
    id: 'epa-vic-airwatch-website:' + s.id, kind: 'sensor', source: 'epa-vic-airwatch-website', basis: 'observed', lat, lon, t,
    label: `${sensor ? 'Air quality sensor' : 'Air monitoring station'}, ${s.siteName}`,
    props: { readings: rd, status: cat ? `${cat}, by ${by} (EPA Victoria)` : 'No category this hour', ...(sensor ? { network: 'EPA Victoria low-cost sensor' } : {}), url: PAGE },
  };
}

/** Air worse than fair anywhere on the map, as one item for the activity feed; null when every site is good or fair. */
export function airWarning(sites: any[], shown: Entity[]): CityEvent | null {
  const ids = new Set(shown.map((e) => e.id)), bad = sites.filter((s) => ids.has('epa-vic-airwatch-website:' + s.id) && rank(s.healthAdvice) >= 2).sort((a, b) => rank(b.healthAdvice) - rank(a.healthAdvice));
  if (!bad.length) return null;
  const worst = rank(bad[0].healthAdvice), names = bad.map((s) => s.siteName), t = Math.max(...shown.filter((e) => bad.some((s) => e.id.endsWith(s.id))).map((e) => e.t));
  const list = names.length > 3 ? `${names.slice(0, 3).join(', ')} and ${names.length - 3} more` : names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names.at(-1)}` : names[0];
  return {
    id: 'epa-vic-airwatch-website:worse-than-fair', kind: 'air-quality', source: 'epa-vic-airwatch-website', basis: 'observed', t, severity: (worst - 1) as 1 | 2 | 3,
    title: `Air quality ${AIR[worst].toLowerCase()} at ${list}`,
    detail: bad.map((s) => `${s.siteName}: ${s.healthAdvice}, by ${PARAM.find(([k]) => k === s.healthParameter)?.[1] ?? s.healthParameter}`).join('; ') + '. EPA Victoria’s categories for the past hour.',
    place: names.length === 1 ? names[0] : undefined, url: PAGE, props: {},
  };
}

const airwatch = defineAdapter({
  id: 'epa-vic-airwatch-website',
  intervalMs: 20 * 60e3, // hourly averages, published within the hour
  async poll(ctx) {
    await polite();
    const d = await ctx.json<any[]>(`${API}/air/sites`), now = Date.now();
    if (!Array.isArray(d) || !d.length) throw new Error('EPA AirWatch: no sites');
    const out = d.map((s) => airSite(s, now)).filter((e): e is Entity => !!e);
    if (!out.length) throw new Error('EPA AirWatch: no site on the map reported in the last three hours');
    ctx.setEntities(out);
    const w = airWarning(d, out); ctx.setEvents(w ? [w] : []);
  },
});

/** EPA's swimming categories, as the Beach Report and Yarra Watch give them. */
const WATER = ['Good', 'Fair', 'Poor'];
/** EPA's own reason for a forecast, without the paragraph about bird flu and the purpose of the forecasts that follows it. */
export const reason = (s: unknown) => String(s ?? '').split(/\s*Our forecasts inform\b/)[0].trim() || undefined;

/** One of EPA's swimming sites, a Port Phillip beach or a reach of the Yarra, with EPA's forecast for it. Null when it lies off the
 *  map or EPA has not updated it for a day and a half: the forecasts run only in the swimming season, November to April. */
export function waterSite(s: any, now: number, inside: (lat: number, lon: number) => boolean = inBounds): Entity | null {
  const lat = +s.lat, lon = +s.lng, t = Date.parse(s.updated ?? '');
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || !inside(lat, lon) || !t || now - t > 36 * 3600e3 || !WATER.includes(s.healthAdvice)) return null;
  const yarra = s.siteType === 'Yarra', next = WATER.includes(s.forecast) && s.forecast !== s.healthAdvice ? s.forecast : undefined;
  return {
    id: 'epa-vic-beach-report:' + String(s.id ?? s.siteName).toLowerCase().replace(/[^a-z0-9]+/g, '-'), kind: 'sensor', source: 'epa-vic-beach-report', basis: 'estimated', lat, lon, t,
    label: `${yarra ? 'Yarra' : 'Beach'} water quality, ${s.siteName}`,
    props: JSON.parse(JSON.stringify({ status: `${s.healthAdvice} for swimming (EPA Victoria’s forecast)`, reason: reason(s.healthAdviceReason), nextForecast: next, url: PAGE })),
  };
}

const beaches = defineAdapter({
  id: 'epa-vic-beach-report',
  intervalMs: 60 * 60e3, // EPA updates the forecasts at about 10 am and 3 pm
  async poll(ctx) {
    await polite();
    const d = await ctx.json<any[]>(`${API}/water/sites`), now = Date.now();
    if (!Array.isArray(d)) throw new Error('EPA Beach Report: no site list');
    // none current is a truthful answer out of season
    ctx.setEntities(d.map((s) => waterSite(s, now)).filter((e): e is Entity => !!e));
  },
});

export default defineAdapter([airwatch, beaches], 'AU-VIC');
