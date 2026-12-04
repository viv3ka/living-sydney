import { bearing, defineAdapter, distM, plain, redact, ts } from '../../core/adapter.ts';
import { BOUNDS, CENTER, inBounds, type CityEvent } from '../../../../shared/model.ts';
import { CITY } from '../../../../shared/city.ts';

type P = [number, number];
const MIN = 60e3, HOUR = 60 * MIN;
const SITE = 'https://emergency.vic.gov.au/respond/', ATTR = '© State of Victoria (Emergency Management Victoria), VicEmergency';
const one = (v: unknown) => String(v ?? '').replace(/\s+/g, ' ').trim();
const sentence = (s: string) => { const t = one(s).toLowerCase(); return t ? t[0].toUpperCase() + t.slice(1) : t; };
const name = (s: string) => one(s).toLowerCase().replace(/(^|[\s(/-])([a-z])/g, (_, a, b) => a + b.toUpperCase());
/** No email address and no phone number leaves this file: warnings name the staff member who issued them, and their text the hotline. */
export const hush = (s: string) => redact(s).replace(/(?:\+61\s?|\b0|\b1[38]00)(?:[\s-]?\d){6,10}\b/g, '[phone]');
const COMPASS = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
/** "62 km north-west of Melbourne", for what lies beyond the map. */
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
/** Does an area touch the map: a corner of it inside the bounds, or the city inside it. */
const touches = (r: P[]) => r.some(([la, lo]) => inBounds(la, lo)) || inside(r, CENTER.lat, CENTER.lon) || inside(r, BOUNDS.north, BOUNDS.west) || inside(r, BOUNDS.south, BOUNDS.east);
/** The mean of a ring's corners, counting the closing point (a repeat of the first) once. */
const middle = (r: P[]): P => { const q = r.length > 1 && r[0][0] === r[r.length - 1][0] && r[0][1] === r[r.length - 1][1] ? r.slice(0, -1) : r; return q.reduce((s, [a, b]) => [s[0] + a / q.length, s[1] + b / q.length], [0, 0]); };
/** How far a point lies beyond the map's nearest edge, in metres; 0 inside it. */
const beyond = (lat: number, lon: number) => distM(lat, lon, Math.min(BOUNDS.north, Math.max(BOUNDS.south, lat)), Math.min(BOUNDS.east, Math.max(BOUNDS.west, lon)));
/** A serious fire this far past the edge is still worth a line. */
const FAR = 75e3;
/** The Australian Warning System's levels, as VicEmergency names them. Community information asks nothing of anyone. */
const level = (s: string): 0 | 1 | 2 | 3 => (/emergency warning|evacuat/i.test(s) ? 3 : /watch and act/i.test(s) ? 2 : /advice/i.test(s) ? 1 : 0);
/** Fires in vegetation. House, vehicle and rubbish fires are someone's bad day, not the city's weather. */
const VEG = /bush|grass|scrub|forest|vegetation|haystack|crop|stubble|burn.?off|planned burn/i;
/** The places a triple-zero call names are where the caller is, often a home: only the suburb is kept. */
const fromCall = (p: any) => p.source === '000' || p.estaId != null || p.cfaId != null || p.sesId != null;
/** "Dennis St, Dandenong" → "Dandenong"; "3.8Km Nw Of Woods Point" → "3.8 km north-west of Woods Point". */
export function suburb(location: unknown): string {
  const s = one(location), far = /^([\d.]+)\s*km\s+([nsew]{1,3})\s+of\s+(.+)$/i.exec(s);
  if (far) { const d = far[2].toLowerCase(), word = { n: 'north', s: 'south', e: 'east', w: 'west', ne: 'north-east', nw: 'north-west', se: 'south-east', sw: 'south-west' }[d.length === 3 ? d.slice(1) : d] ?? d; return `${far[1]} km ${word} of ${name(far[3])}`; }
  return name(s.split(',').pop() ?? '');
}
/** The body of a warning's text: the header (level, dates, link) and blank lines go, the agency's own words stay. */
const body = (text: unknown) => { const s = String(text ?? ''), i = s.search(/More details at \S+/); return hush(plain(i >= 0 ? s.slice(i).replace(/^More details at \S+/, '') : s, 900)); };

/**
 * One VicEmergency incident as an event, or nothing. Kept: fires in vegetation (and planned burns) inside the map. Fires that
 * are out ("Safe"), fires in buildings, vehicles and rubbish, road accidents and rescues, and triple-zero calls of every other
 * kind are left out. A fire found by a triple-zero call is placed to about a kilometre and named by its suburb, never its street.
 */
export function incident(f: any, now: number): CityEvent | undefined {
  const p = f.properties ?? {}, at = point(f.geometry), c1 = one(p.category1), c2 = one(p.category2), status = one(p.status);
  if (p.feedType !== 'incident' || !at || !inBounds(at[0], at[1]) || /^safe$/i.test(status)) return;
  const burn = /planned burn/i.test(c1), fire = /^fire$/i.test(c1) && VEG.test(c2); if (!burn && !fire) return;
  const call = fromCall(p), dp = call ? 100 : 1000, place = suburb(p.location), kind = sentence(burn ? 'Planned burn' : c2);
  const t = ts(p.updated) ?? ts(p.created) ?? now, going = /going|not yet under control|responding/i.test(status), size = /^[\d.]+\s*ha/i.test(one(p.sizeFmt)) ? one(p.sizeFmt).replace(/\s*Ha\.?$/i, ' ha') : '';
  return {
    id: 'vicemergency:' + one(p.id), kind: 'emergency-alert', source: 'vicemergency', title: plain(`${kind}, ${place}${status && !/^unknown$/i.test(status) ? ` (${status.toLowerCase()})` : ''}`, 140),
    detail: [status, size, one(p.sourceOrg).replace(/^VIC\//, ''), p.resources > 0 ? `${p.resources} ${p.resources === 1 ? 'vehicle' : 'vehicles'} attending` : ''].filter(Boolean).join('. ') || undefined,
    lat: Math.round(at[0] * dp) / dp, lon: Math.round(at[1] * dp) / dp, place, t, start: ts(p.created), severity: !burn && going ? 1 : 0, basis: 'observed',
    url: /^https:\/\//.test(one(p.url)) ? one(p.url) : SITE, expires: now + 30 * MIN,
    props: { type: kind, status: status || undefined, size: size || undefined, agency: one(p.sourceOrg).replace(/^VIC\//, '') || undefined, state: going ? 'live' : undefined, location: call ? 'suburb only' : undefined, attribution: ATTR },
  };
}

/**
 * One VicEmergency warning as an event, or nothing. A warning is kept when its area touches the map. A bushfire or grassfire
 * warning at Watch and Act or above whose area lies within 75 km of the map's edge is mentioned without a position, as Sydney
 * mentions fires beyond its map. The words are the agency's own, shortened only by cutting; the name and address of whoever issued the
 * warning (its CAP contact) are never read.
 */
export function warning(f: any, now: number): CityEvent | undefined {
  const p = f.properties ?? {}; if (p.feedType !== 'warning') return;
  const lvl = level(`${one(p.category1)} ${one(p.name)}`), what = one(p.cap?.event) || one(p.category2), fire = /fire/i.test(`${what} ${one(p.category2)} ${one(p.cap?.category)}`), flood = /flood/i.test(what);
  const ring = rings(f.geometry).find(touches), at = point(f.geometry) ?? rings(f.geometry)[0]?.[0];
  const near = !ring && fire && VEG.test(what) && lvl >= 2 && !!at && beyond(at[0], at[1]) <= FAR; if (!ring && !near) return;
  const c = ring ? middle(ring) : undefined;
  const lname = one(p.name) || one(p.category1), act = one(p.action), where = plain(p.location, 80), t = ts(p.updated) ?? ts(p.created) ?? now;
  const title = `${sentence(lname)}: ${what.toLowerCase()}, ${where}${near ? ', ' + away(at![0], at![1]) : ''}${lvl >= 2 && act ? ` (${act.toLowerCase()})` : ''}`;
  return {
    id: 'vicemergency:warning-' + one(p.id), kind: flood ? 'flood' : fire ? 'emergency-alert' : 'weather-alert', source: 'vicemergency', title: plain(title, 160),
    detail: [act && `${sentence(act)}.`, body(p.text)].filter(Boolean).join(' ') || undefined,
    ...(c && inBounds(c[0], c[1]) ? { lat: +c[0].toFixed(4), lon: +c[1].toFixed(4) } : {}), place: where, t, start: ts(p.created), severity: lvl, basis: /observed|likely/i.test(one(p.cap?.certainty)) ? 'observed' : 'estimated',
    url: `${SITE}#!/warning/${encodeURIComponent(one(p.sourceId || p.id))}/moreinfo`, expires: now + 30 * MIN,
    props: { level: sentence(lname), event: what || undefined, action: act || undefined, issuer: one(p.cap?.senderName) || undefined, state: lvl ? 'live' : undefined, ...(ring ? { polygon: thin(ring) } : {}), attribution: ATTR },
  };
}

/**
 * One Bureau of Meteorology warning that VicEmergency carries (severe weather, thunderstorms, wind, flood watches), when its
 * area touches the map. The Bureau's own warnings are not open; these reach the map only as VicEmergency republishes them.
 */
export function bureau(f: any, now: number): CityEvent | undefined {
  const p = f.properties ?? {}; if (p.feedType !== 'incident' || !/BOM/i.test(one(p.sourceOrg))) return;
  const ring = rings(f.geometry).find(touches); if (!ring) return;
  const what = one(p.webHeadline || p.name || p.category2), sev: 0 | 1 | 2 = /severe|fire weather|tsunami|extreme heat|major flood/i.test(what) ? 2 : /gale|storm force|hurricane|damaging|flood warning|flood watch/i.test(what) ? 1 : 0;
  const c = middle(ring), url = one(p.url).replace(/^http:\/\//, 'https://');
  return {
    id: 'vicemergency:bom-' + one(p.id).replace(/[^\w.-]+/g, '-'), kind: /flood/i.test(what) ? 'flood' : 'weather-alert', source: 'vicemergency', title: plain(`${sentence(what)}: ${one(p.location)}`, 160),
    ...(inBounds(c[0], c[1]) ? { lat: +c[0].toFixed(4), lon: +c[1].toFixed(4) } : {}), place: plain(p.location, 80), t: ts(p.updated) ?? ts(p.created) ?? now, start: ts(p.created), severity: sev, basis: 'estimated',
    url: /^https:\/\/[\w.]*bom\.gov\.au\//.test(url) ? url : SITE, expires: now + 30 * MIN,
    props: { event: what, state: 'live', polygon: thin(ring), attribution: 'Bureau of Meteorology, via VicEmergency' },
  };
}

/** What the State Emergency Service is asked to help with in a storm or flood, by the words of its categories. */
const HELP: [RegExp, string, string][] = [[/tree/i, 'Fallen trees', 'tree'], [/building damage|roof/i, 'Building damage', 'building'], [/flood/i, 'Flooding', 'flood'], [/storm|wind/i, 'Storm damage', 'storm'], [/landslide/i, 'Landslide', 'landslide']];
/**
 * Calls for help to the SES in storms and floods, counted by suburb and kind: "Fallen trees: 3 calls to the SES, Brighton".
 * Each call is someone's address, so none is placed on its own; the count stands near the suburb's calls, to about a kilometre.
 * Rescues (most of them road accidents) are not counted.
 */
export function calls(features: any[], now: number): CityEvent[] {
  const by = new Map<string, { what: string; key: string; place: string; lat: number; lon: number; n: number; t: number; start: number }>();
  for (const f of features) {
    const p = f.properties ?? {}, at = point(f.geometry), c = `${one(p.category1)} ${one(p.category2)}`;
    if (p.feedType !== 'incident' || !/SES/i.test(one(p.sourceOrg)) || /rescue/i.test(c) || !at || !inBounds(at[0], at[1]) || /^(safe|complete|closed)$/i.test(one(p.status))) continue;
    const h = HELP.find(([re]) => re.test(c)); if (!h) continue;
    const place = suburb(p.location), k = `${h[2]}:${place.toLowerCase()}`, t = ts(p.updated) ?? ts(p.created) ?? now, g = by.get(k);
    if (g) { g.n++; g.lat += at[0]; g.lon += at[1]; g.t = Math.max(g.t, t); g.start = Math.min(g.start, ts(p.created) ?? t); } else by.set(k, { what: h[1], key: k, place, lat: at[0], lon: at[1], n: 1, t, start: ts(p.created) ?? t });
  }
  return [...by.values()].map((g) => ({
    id: `vicemergency:ses-${g.key.replace(/[^\w:]+/g, '-')}`, kind: 'emergency-alert', source: 'vicemergency', title: `${g.what}: ${g.n} ${g.n === 1 ? 'call' : 'calls'} to the SES, ${g.place}`,
    lat: Math.round((g.lat / g.n) * 100) / 100, lon: Math.round((g.lon / g.n) * 100) / 100, place: g.place, t: g.t, start: g.start, severity: g.n >= 5 ? 1 : 0, basis: 'observed', url: SITE, expires: now + 30 * MIN,
    props: { sesCalls: g.n, type: g.what, location: 'suburb only', attribution: ATTR },
  }));
}

/** Every event the file holds for this map. */
export function read(d: any, now: number): CityEvent[] {
  const fs: any[] = d?.features ?? [];
  return [...fs.map((f) => warning(f, now) ?? bureau(f, now) ?? incident(f, now)).filter((e): e is CityEvent => !!e), ...calls(fs, now)];
}

/**
 * VicEmergency: the State of Victoria's one file of incidents and warnings from every agency (CFA, Fire Rescue Victoria, the
 * SES, the forest fire service, the Bureau, and triple-zero calls), rewritten about once a minute. In the shapes Sydney's
 * fire, flood and storm feeds take: fires in vegetation, the warnings issued for fires, floods and storms, the Bureau's
 * weather warnings, and calls for SES help counted by suburb. House fires, car crashes, rescues and other triple-zero calls
 * are left out, and no street, email address or phone number is published. Its licence lets the content be used "as an
 * information source in relation to emergency incidents and activities", which is what this is.
 */
export default defineAdapter({
  id: 'vicemergency', where: 'AU-VIC',
  intervalMs: 2 * MIN,
  staleAfterMs: 15 * MIN,
  async poll(ctx) {
    const d = await ctx.json('https://emergency.vic.gov.au/public/osom-geojson.json', { timeoutMs: 30000 }), now = Date.now();
    if (!Array.isArray(d?.features)) throw new Error('VicEmergency: no features');
    const last = ts(d.properties?.lastUpdated); if (!last || now - last > HOUR) throw new Error(`VicEmergency last updated ${last ? Math.round((now - last) / MIN) + ' min ago' : 'at an unknown time'}`);
    ctx.setEvents(read(d, now).sort((a, b) => b.severity - a.severity || b.t - a.t).slice(0, 120));
  },
});
