import { bearing, cityDate, defineAdapter, distM, plain, ts, xmlAll, xmlText } from '../../core/adapter.ts';
import { BOUNDS, CENTER, inBounds, type CityEvent } from '../../../../shared/model.ts';
import { CITY } from '../../../../shared/city.ts';

type P = [number, number];
const MIN = 60e3, one = (v: unknown) => String(v ?? '').replace(/\s+/g, ' ').trim();
const COMPASS = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
/** "62 km north-west of Sydney", for what lies beyond the map. */
const away = (lat: number, lon: number) => `${Math.round(distM(CENTER.lat, CENTER.lon, lat, lon) / 1000)} km ${COMPASS[Math.round(bearing(CENTER.lat, CENTER.lon, lat, lon) / 45) % 8]} of ${CITY.place}`;
const thin = (p: P[], max = 80): P[] => { const k = Math.ceil(p.length / max); return p.filter((_, i) => i % k === 0 || i === p.length - 1).map(([a, b]): P => [+a.toFixed(4), +b.toFixed(4)]); };
/** Every outer ring in a GeoJSON geometry, as [lat, lon] points, largest first. */
function rings(g: any, out: P[][] = []): P[][] {
  if (g?.type === 'GeometryCollection') for (const x of g.geometries ?? []) rings(x, out);
  else if (g?.type === 'Polygon') out.push(g.coordinates[0].map(([x, y]: number[]): P => [y, x]));
  else if (g?.type === 'MultiPolygon') for (const p of g.coordinates) out.push(p[0].map(([x, y]: number[]): P => [y, x]));
  return out.sort((a, b) => b.length - a.length);
}
const point = (g: any): P | undefined => (g?.type === 'Point' ? [g.coordinates[1], g.coordinates[0]] : g?.type === 'GeometryCollection' ? (g.geometries ?? []).map(point).find(Boolean) : undefined);
const inside = (r: P[], lat: number, lon: number) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][0] > lat !== r[j][0] > lat && lon < ((r[j][1] - r[i][1]) * (lat - r[i][0])) / (r[j][0] - r[i][0]) + r[i][1]) c = !c; return c; };
/** Does a warning area touch the map: a corner of it inside the bounds, or the city inside it. */
const touches = (r: P[]) => r.some(([la, lo]) => inBounds(la, lo)) || inside(r, CENTER.lat, CENTER.lon) || inside(r, BOUNDS.north, BOUNDS.west) || inside(r, BOUNDS.south, BOUNDS.east);
/** How far a point lies beyond the map's nearest edge, in metres; 0 inside it. */
const beyond = (lat: number, lon: number) => distM(lat, lon, Math.min(BOUNDS.north, Math.max(BOUNDS.south, lat)), Math.min(BOUNDS.east, Math.max(BOUNDS.west, lon)));
/** A serious fire this far past the edge is still worth a line. */
const FAR = 75e3;
const LEVEL: Record<string, 0 | 1 | 2 | 3> = { 'Emergency Warning': 3, 'Watch and Act': 2, Advice: 1 };
const name = (s: string) => one(s).replace(/,?\s*(NSW)?\s*\d{4}$/, '').toLowerCase().replace(/(^|[\s(/-])([a-z])/g, (_, a, b) => a + b.toUpperCase());

/** One Fires Near Me incident as an event, or nothing if it is not a vegetation fire or is too far off to matter here. */
export function fire(f: any, now: number): CityEvent | undefined {
  const p = f.properties ?? {}, at = point(f.geometry); if (!at) return;
  const kv: Record<string, string> = {}; for (const part of String(p.description ?? '').split(/<br\s*\/?>/i)) { const m = /^\s*([A-Z ]+):\s*(.*?)\s*$/.exec(part); if (m) kv[m[1].trim()] = m[2]; }
  const type = one(kv.TYPE), level = one(kv['ALERT LEVEL'] ?? p.category), sev = LEVEL[level] ?? 0, here = inBounds(at[0], at[1]);
  if (!/bush|grass|scrub|forest|hazard reduction|burn|haystack/i.test(type) || (!here && (sev < 2 || beyond(at[0], at[1]) > FAR))) return;
  // "3/12/2026 9:44:00 AM": day first, in UTC
  const m = /^(\d{1,2})\/(\d{1,2})\/(\d{4}) (\d{1,2}):(\d\d):(\d\d) (AM|PM)$/.exec(one(p.pubDate)), t = m ? Date.UTC(+m[3], +m[2] - 1, +m[1], (+m[4] % 12) + (m[7] === 'PM' ? 12 : 0), +m[5], +m[6]) : now;
  const kind = type[0] + type.slice(1).toLowerCase(), where = name(p.title || kv.LOCATION), status = one(kv.STATUS), size = /^[1-9]/.test(one(kv.SIZE)) ? one(kv.SIZE) : '', ring = rings(f.geometry)[0];
  return {
    id: 'nsw-rfs-incidents:' + String(p.guid ?? '').split('/').pop(), kind: 'emergency-alert', source: 'nsw-rfs-incidents',
    title: plain(sev >= 2 ? `${level[0] + level.slice(1).toLowerCase()}: ${kind.toLowerCase()}, ${where}${here ? '' : ', ' + away(at[0], at[1])}` : `${kind}, ${where} (${sev ? 'advice' : status.toLowerCase() || 'no alert'})`, 140),
    detail: [status, size, one(kv['RESPONSIBLE AGENCY']), kv['COUNCIL AREA'] && `${one(kv['COUNCIL AREA'])} council area`].filter(Boolean).join('. ') || undefined,
    ...(here ? { lat: +at[0].toFixed(3), lon: +at[1].toFixed(3) } : {}), place: where, t, start: t, severity: sev, basis: 'observed', url: 'https://www.rfs.nsw.gov.au/fire-information/fires-near-me', expires: now + 30 * MIN,
    props: { level, type: kind, status: status || undefined, size: size || undefined, state: sev ? 'live' : undefined, ...(here && ring && ring.length > 3 ? { polygon: thin(ring) } : {}), attribution: '© State of New South Wales (NSW Rural Fire Service), CC BY 4.0' },
  };
}

/**
 * NSW Rural Fire Service, Fires Near Me: bush and grass fires and planned burns, with the alert level the Service gives
 * each. Only fires in vegetation are shown. The feed also lists house and vehicle fires and road accidents its crews
 * attend, by street: those are someone's bad day, not the city's weather. A fire beyond the map is mentioned, without a
 * position, when it carries a Watch and Act or an Emergency Warning within 75 km of the map's edge.
 */
const fires = defineAdapter({
  id: 'nsw-rfs-incidents',
  intervalMs: 5 * MIN,
  async poll(ctx) {
    const d = await ctx.json('https://www.rfs.nsw.gov.au/feeds/majorIncidents.json', { timeoutMs: 30000 }), now = Date.now();
    if (!Array.isArray(d?.features)) throw new Error('RFS incidents: no features');
    const ev = (d.features as any[]).map((f) => fire(f, now)).filter((e): e is CityEvent => !!e);
    ctx.setEvents(ev.sort((a, b) => b.severity - a.severity || b.t - a.t).slice(0, 80));
  },
});

const RATING: Record<string, [string, 0 | 1 | 2 | 3]> = { 'NO RATING': ['no rating', 0], NONE: ['no rating', 0], MODERATE: ['moderate', 0], HIGH: ['high', 0], EXTREME: ['extreme', 2], CATASTROPHIC: ['catastrophic', 3] };
/**
 * The Rural Fire Service's fire danger rating and total fire bans for the city's fire district, today and tomorrow. The
 * rating is always kept as a reading; it becomes an event at Extreme or Catastrophic, and so does a total fire ban. The
 * file carries no time of issue, so the time is when it was read.
 */
const danger = defineAdapter({
  id: 'nsw-rfs-fire-danger',
  intervalMs: 30 * MIN,
  async poll(ctx) {
    const district = CITY.fireDistrict; if (!district) throw new Error('no fire district is named for this city');
    const x = await ctx.text('https://www.rfs.nsw.gov.au/feeds/fdrToban.xml', { timeoutMs: 30000 }), d = xmlAll(x, 'District').find((q) => one(xmlText(q.inner, 'Name')) === district);
    if (!d) throw new Error(`RFS fire danger: district ${district} not found`);
    const g = (k: string) => one(xmlText(d.inner, k)), now = Date.now(), today = RATING[g('DangerLevelToday').toUpperCase()], tomorrow = RATING[g('DangerLevelTomorrow').toUpperCase()], banToday = /^yes$/i.test(g('FireBanToday')), banTomorrow = /^yes$/i.test(g('FireBanTomorrow'));
    ctx.env('fireDanger', { district, today: today?.[0] ?? g('DangerLevelToday').toLowerCase(), tomorrow: tomorrow?.[0] ?? g('DangerLevelTomorrow').toLowerCase(), banToday, banTomorrow }, now);
    const area = district.replace(/ Region$/, ''), day = cityDate(now), next = cityDate(now + 864e5), ev: CityEvent[] = [];
    const add = (id: string, title: string, detail: string, severity: 0 | 1 | 2 | 3, until: number) => ev.push({ id: `nsw-rfs-fire-danger:${id}`, kind: 'emergency-alert', source: 'nsw-rfs-fire-danger', title, detail, t: now, severity, basis: 'estimated', url: 'https://www.rfs.nsw.gov.au/fire-information/fdr-and-tobans', expires: until, props: { district, attribution: '© State of New South Wales (NSW Rural Fire Service), CC BY 4.0' } });
    if (banToday) add(`ban-${day}`, `Total fire ban today across ${area}`, `No fires may be lit in the open. Fire danger rating: ${today?.[0] ?? 'not given'}.`, 2, now + 60 * MIN);
    if (banTomorrow) add(`ban-${next}`, `Total fire ban declared for tomorrow across ${area}`, `No fires may be lit in the open tomorrow. Tomorrow’s fire danger rating: ${tomorrow?.[0] ?? 'not given'}.`, 1, now + 60 * MIN);
    if (today && today[1] >= 2) add(`rating-${day}`, `${today[0][0].toUpperCase() + today[0].slice(1)} fire danger today across ${area}`, 'The Rural Fire Service’s rating for the district.', today[1], now + 60 * MIN);
    if (tomorrow && tomorrow[1] >= 2) add(`rating-${next}`, `${tomorrow[0][0].toUpperCase() + tomorrow[0].slice(1)} fire danger forecast for tomorrow across ${area}`, 'The Rural Fire Service’s rating for the district.', 1, now + 60 * MIN);
    ctx.setEvents(ev);
  },
});

/** One Hazard Watch warning as an event, or nothing if it is cancelled or its area does not touch the map. */
export function warning(f: any, now: number): CityEvent | undefined {
  const p = f.properties ?? {}, ring = rings(f.geometry).find(touches); if (p.hw_status !== 'Actual' || p.hw_msgtype === 'Cancel' || !ring) return;
  const c = ring.reduce((s, q) => [s[0] + q[0] / ring.length, s[1] + q[1] / ring.length], [0, 0]);
  const level = one(p.hw_warninglevel), act = one(p.hw_calltoaction), what = one(p.hw_event), eased = /reduced|all clear|return with caution/i.test(act), where = one(p.hw_headline || p.hw_affectedlocation);
  return {
    id: 'nsw-ses-warnings:' + one(p.hw_identifier), kind: /flood/i.test(what) ? 'flood' : 'weather-alert', source: 'nsw-ses-warnings', title: plain(`${act || level}: ${what.toLowerCase()}, ${where}`, 140), detail: plain(p.hw_description, 900) || undefined,
    ...(inBounds(c[0], c[1]) ? { lat: +c[0].toFixed(4), lon: +c[1].toFixed(4) } : {}), place: plain(where, 80), t: ts(+p.hw_sent) ?? now, start: ts(+p.hw_sent), severity: eased ? 0 : LEVEL[level] ?? 1, basis: /observed|likely/i.test(one(p.hw_certainty)) ? 'observed' : 'estimated',
    url: /^https:\/\//.test(one(p.hw_id)) ? one(p.hw_id).replace(/([^:])\/\//g, '$1/') : 'https://www.hazardwatch.gov.au/', expires: now + 40 * MIN,
    props: { level, event: what, action: act || undefined, state: eased ? undefined : 'live', polygon: thin(ring), attribution: 'NSW State Emergency Service, CC BY' },
  };
}

/**
 * NSW State Emergency Service warnings (Hazard Watch) for flood, storm and tsunami, in the Australian Warning System's
 * three levels, each with its call to action. A warning is kept when its area touches the map. The Service asks that
 * warnings be republished unaltered: the words here are its own, shortened only by cutting, and every one links to the
 * full warning.
 */
const ses = defineAdapter({
  id: 'nsw-ses-warnings',
  intervalMs: 10 * MIN,
  async poll(ctx) {
    const d = await ctx.json('https://portal.data.nsw.gov.au/arcgis/rest/services/Hosted/Hazard_Watch_Feed_Public/FeatureServer/0/query?where=1%3D1&outFields=*&f=geojson', { timeoutMs: 45000 }), now = Date.now();
    if (!Array.isArray(d?.features)) throw new Error('SES Hazard Watch: ' + (d?.error?.message ?? 'no features'));
    const ev = (d.features as any[]).map((f) => warning(f, now)).filter((e): e is CityEvent => !!e);
    ctx.setEvents(ev.sort((a, b) => b.severity - a.severity || b.t - a.t).slice(0, 60));
  },
});

export default defineAdapter([fires, danger, ses], 'AU-NSW');
