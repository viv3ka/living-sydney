import { cityDate, cityOffsetMs, cityTime, defineAdapter, plain } from '../../core/adapter.ts';
import { inBounds, type CityEvent } from '../../../../shared/model.ts';
import { hush } from '../civic/vicemergency.ts';
import { current, shift } from './livetraffic.ts';
import { title as capitalise, type P } from './_util.ts';

const API = 'https://api.opendata.transport.vic.gov.au', SITE = 'https://traffic.transport.vic.gov.au/';
const MIN = 60e3, HOUR = 60 * MIN, DAY = 24 * HOUR, ATTR = '© State of Victoria (Department of Transport and Planning), CC BY 4.0';
const one = (v: unknown) => String(v ?? '').replace(/\s+/g, ' ').trim();
const real = (v: unknown) => { const s = one(v); return s && !/^(null|undefined|unnamed|unknown|n\/a|-)$/i.test(s) ? s : ''; };
/** The registers write names in capitals ("FERNTREE GULLY ROAD", "BEACONSFIELD UPPER"); names already in mixed case are kept. */
const name = (v: unknown) => { const s = real(v); return s && s === s.toUpperCase() ? capitalise(s) : s; };
const sentence = (s: string) => { const t = one(s).toLowerCase(); return t ? t[0].toUpperCase() + t.slice(1) : t; };
/** ISO times with a zone as they are; a time without one is the city's own clock. */
const ms = (v: unknown): number | undefined => {
  const s = one(v); if (!s) return;
  if (/(?:Z|[+-]\d\d:?\d\d)$/i.test(s)) { const t = Date.parse(s); return Number.isFinite(t) ? t : undefined; }
  const m = /^(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d)/.exec(s); return m ? cityTime(`${m[1]} ${m[2]}`) : undefined;
};
const thin = (p: P[], max = 60): P[] => { const k = Math.ceil(p.length / max); return p.filter((_, i) => i % k === 0 || i === p.length - 1).map(([a, b]): P => [+a.toFixed(5), +b.toFixed(5)]); };

/** A feature's place: its point, or the middle of its line; GeoJSON's [lon, lat] turned round. Collections are searched in order. */
function geometry(g: any): { at?: P; line?: P[] } {
  const parts: any[] = g?.type === 'GeometryCollection' ? g.geometries ?? [] : g ? [g] : [], ok = (c: any) => Array.isArray(c) && Number.isFinite(+c[0]) && Number.isFinite(+c[1]);
  let at: P | undefined, line: P[] | undefined;
  for (const x of parts) {
    if (x?.type === 'Point' && ok(x.coordinates) && !at) at = [+x.coordinates[1], +x.coordinates[0]];
    if (x?.type === 'LineString' && Array.isArray(x.coordinates) && !line) { const l = x.coordinates.filter(ok).map((c: any): P => [+c[1], +c[0]]); if (l.length > 1) line = l; }
  }
  return { at: at ?? (line ? line[Math.floor(line.length / 2)] : undefined), line };
}

/** Words that tell who was in a crash: the map says where the crash is and what it does to the road, not who was in it. */
const PARTIES = /\b(pedestrian|cyclist|bicycle|bike|motorcycl\w*|motorbike|rider|child(ren)?|person|people|driver|passenger|occupant|fatal\w*|died|deceased|injur\w*|hospital|trapped|airlift\w*|ambulance|truck|car|cars|van|ute|bus|tram|b-double|semi[- ]?trailer|caravan|trailer)\b/i;
const sentences = (s: string) => s.split(/(?<=[.!?])\s+/).map((x) => x.trim()).filter(Boolean);

/**
 * One unplanned disruption from Transport Victoria's unplanned road disruptions API (v3) as an event, or nothing if it is over
 * or off the map. A crash is "Crash" in the title, and its description keeps only the sentences that name no party. A towing
 * job keeps only its road and suburb, at about a hundred metres, since a stopped car tells nothing more worth showing. The feed
 * keeps a record whose road has reopened, with the status Reopened (a crash from August among them on 7 December 2026); that is
 * over, and so is a crash, breakdown or the like not updated for twelve hours, whatever its status.
 */
export function unplanned(f: any, now: number): CityEvent | undefined {
  const p = f?.properties ?? {}, { at, line } = geometry(f?.geometry); if (!at || !inBounds(at[0], at[1])) return;
  if (/resolved|closed|cleared|cancel|complete|reopen/i.test(one(p.status)) || one(p.eventLocationStatus) === 'Inactive') return;
  const end = ms(p.endTime); if (end && end < now) return;
  const type = one(p.eventType), sub = one(p.eventSubType ?? p.eventSubtype), impact = one(p.impact?.impactType), dir = real(p.impact?.direction).toLowerCase();
  const tow = /^tow/i.test(one(p.source?.sourceName)) || /^tow allocation$/i.test(type), crash = /crash|collision|accident/i.test(`${type} ${sub}`);
  const passing = crash || tow || /breakdown|debris|vehicle fire|rollover|stationary/i.test(`${type} ${sub}`), updated = ms(p.lastUpdated);
  if (passing && updated && now - updated > 12 * HOUR) return;
  const ref = p.reference ?? {}, road = name(p.closedRoadName) || name(ref.localRoadName) || name(p.declaredRoadName), cross = name(ref.startIntersectionRoadName), suburb = name(ref.startIntersectionLocality);
  const shut = /^(road closed|closures?|closed)$/i.test(impact), lanes = /lanes? (closed|blocked)/i.test(impact);

  const label = crash ? 'Crash' : tow ? sentence(sub || 'Stationary vehicle') : sentence(type || sub || 'Traffic alert') + (sub && sub.toLowerCase() !== type.toLowerCase() ? ` (${sub.toLowerCase()})` : '');
  const place = [road + (cross && cross !== road && !tow ? ` at ${cross}` : ''), suburb].filter(Boolean).join(', ');
  const start = ms(p.created) ?? ms(p.lastActive), t = ms(p.lastUpdated) ?? start ?? now;
  // a fire track or a road shut for months is not news; a road shut today is
  const track = one(p.roadAccessType).toLowerCase() === 'emergency' || /\b(track|trk)\b/i.test(road), fresh = !start || now - start < 2 * DAY;
  const severity: 0 | 1 | 2 | 3 = shut ? (track ? 0 : fresh ? 2 : 1) : crash || lanes || /flood|fire|signal|traffic light/i.test(`${type} ${sub}`) ? 1 : 0;

  const text = plain(one(p.description), 2000), said = tow ? '' : crash ? sentences(text).filter((s) => !PARTIES.test(s)).join(' ') : text;
  const taken = impact && !/^no blockage$/i.test(impact) ? `${sentence(impact)}${dir ? ', ' + dir : ''}` : '';
  const link = /^https:\/\//.test(one(p.weblinkURL)) ? one(p.weblinkURL) : SITE, round = tow ? 3 : 5;
  return {
    id: `tv-unplanned-disruptions-road:${one(p.id) || one(p.eventId) + '-' + one(p.impactId)}`, kind: shut ? 'road-closure' : 'traffic', source: 'tv-unplanned-disruptions-road',
    title: plain([shut ? `Road closed: ${label[0].toLowerCase() + label.slice(1)}` : label, place].filter(Boolean).join(', '), 140),
    detail: plain(hush([taken, said].filter(Boolean).join('. ')), 300) || undefined,
    lat: +at[0].toFixed(round), lon: +at[1].toFixed(round), place: place || undefined, t, start, end, severity, basis: 'observed', url: link, expires: now + 12 * MIN,
    props: { category: label, road: road || undefined, direction: dir || undefined, lanes: real(p.numberLanesImpacted) || undefined, path: line && !tow ? thin(line) : undefined, state: 'live', attribution: ATTR },
  };
}

const WEEK = ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
/** "20:00", "20:00:00" or "8:00 PM" → minutes after midnight. */
const minutes = (v: unknown): number | undefined => { const m = /^(\d{1,2}):(\d\d)(?::\d\d)?\s*(am|pm)?$/i.exec(one(v)); return m ? (m[3] ? (+m[1] % 12) + (/pm/i.test(m[3]) ? 12 : 0) : +m[1]) * 60 + +m[2] : undefined; };
/** "09:00", "PT9H30M" or "540" → minutes. */
const length = (v: unknown): number | undefined => {
  const s = one(v); let m: RegExpExecArray | null;
  if ((m = /^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?$/i.exec(s)) && s.length > 1) return (+(m[1] ?? 0) * 24 + +(m[2] ?? 0)) * 60 + +(m[3] ?? 0);
  if ((m = /^(\d{1,3}):(\d\d)(?::\d\d)?$/.exec(s))) return +m[1] * 60 + +m[2];
  return /^\d+$/.test(s) ? +s : undefined;
};
/**
 * The window of one recurrence (`startDay`, `daysDuration`, `startTime`, `duration`, `allDay`) that holds at `now`, as epoch ms;
 * null if none holds; undefined if the recurrence cannot be read. The planned feed's documentation cannot be fetched, so the
 * fields are read by their names: from `startDay` (a weekday or a date) for `daysDuration` days, from `startTime` for `duration`.
 */
export function recurrence(r: any, now: number): [number, number] | null | undefined {
  const a = r?.allDay ? 0 : minutes(r?.startTime), len = r?.allDay ? 1440 : length(r?.duration), day = one(r?.startDay).toLowerCase(), n = Math.max(1, Math.round(+r?.daysDuration || 1));
  const wd = WEEK.findIndex((w) => day.startsWith(w.slice(0, 3))), date = /^\d{4}-\d\d-\d\d/.test(day) ? day.slice(0, 10) : '';
  if (a == null || !len || (wd < 0 && !date)) return undefined;
  const off = cityOffsetMs(now), local = now + off, midnight = local - (local % DAY);
  // windows that opened on any of the last few days may still be open now
  for (let back = 0; back <= Math.ceil((a + len) / 1440); back++) {
    const d = midnight - back * DAY, dow = new Date(d).getUTCDay(), iso = new Date(d).toISOString().slice(0, 10);
    const on = date ? iso >= date && (Date.parse(iso) - Date.parse(date)) / DAY < n : (dow - wd + 7) % 7 < n;
    const s = d + a * MIN - off, e = s + len * MIN;
    if (on && s <= now && now < e) return [s, e];
  }
  return null;
}
/** "during the following times: Weekdays 8:00 PM to 5:00 AM, Weekends 8:00 PM to 5:00 AM": the timetable the registers write into the description. */
export function timetable(text: string): { fromDay: string; startTime: string; finishTime: string }[] {
  const m = /during the following times:\s*([^.]*)/i.exec(text); if (!m) return [];
  return [...m[1].matchAll(/\b(Weekdays?|Weekends?|Every day|Daily|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+(\d{1,2}:\d\d\s*[AP]M)\s+to\s+(\d{1,2}:\d\d\s*[AP]M)/gi)]
    .map((x) => ({ fromDay: /^daily$/i.test(x[1]) ? 'Every day' : x[1][0].toUpperCase() + x[1].slice(1).toLowerCase(), startTime: x[2], finishTime: x[3] }));
}

/** Whether a planned record can become an event before the feed is read again, half an hour on: on the map, not over, starting
 *  within a day and a half, and not a permit whose window has opened without the work being started (status Pending). The rest
 *  are dropped as each page arrives, so the state's eleven thousand records are never held at once. */
export function plannedKept(f: any, now: number): boolean {
  const { at } = geometry(f?.geometry), d = f?.properties?.duration ?? {}, from = ms(d.start), to = ms(d.end);
  return !!at && inBounds(at[0], at[1]) && !(to && to < now) && !(from && from > now + 36 * HOUR + 30 * MIN) && !(pending(f?.properties) && (!from || from <= now));
}
const pending = (p: any) => /^pending$/i.test(one(p?.status));

/**
 * One planned disruption from Transport Victoria's planned road disruptions API (v1) as an event, or nothing if it is over,
 * more than 36 hours off, or off the map. The register holds permits as well as work: a record is Pending until the work is
 * started, then Active (on 7 December 2026, 10,149 Pending and 802 Active across the state; the Active ones were updated that
 * day and their night shifts were under way). So only Active work is under way, during its shift if it has one, and a Pending
 * record is shown only before its start, as work to come. Roadwork is routine: severity 0, unless it shuts a carriageway (not a
 * ramp) during the shift under way now, or, with no shifts, in its first week. While a shift is under way, its start and end are
 * that shift's, not the months the project runs.
 */
export function planned(f: any, now: number): CityEvent | undefined {
  const p = f?.properties ?? {}, { at, line } = geometry(f?.geometry); if (!at || !inBounds(at[0], at[1])) return;
  if (/resolved|closed|cleared|cancel|complete|inactive/i.test(one(p.status))) return;
  const d = p.duration ?? {}, from = ms(d.start), to = ms(d.end), started = !from || from <= now;
  if ((to && to < now) || (from && from > now + 36 * HOUR) || (started && pending(p))) return;
  // the major projects register (MTIA) writes its plain words in `information` and a list of names in `description`
  const text = plain(one(p.information) || one(p.description), 2000), periods = timetable(text), active = periods.length ? current(periods, now) : undefined;
  const wins = ((d.recurrences ?? []) as any[]).map((r) => recurrence(r, now)), known = wins.some((w) => w !== undefined), win = wins.find((w): w is [number, number] => !!w);
  const under = started && (periods.length ? !!active : known ? !!win : true);
  const hours = !under ? undefined : active ? shift(active, now) : win;
  const settled = !periods.length && !known && !!from && now - from > 7 * DAY; // shut round the clock for over a week: the way things are

  const type = one(p.eventType), sub = one(p.eventSubtype), impact = p.impact ?? {}, what = one(impact.impactType), dir = real(impact.direction).toLowerCase();
  let road = name(p.closedRoadName), suburb = name(p.startIntersectionLocality);
  const cross = name(p.startIntersectionRoadName), split = !suburb && /^(.+?)\s+-\s+([^-]+)$/.exec(road); // MTIA: "McComas Grove - Burwood"
  if (split) { road = split[1]; suburb = split[2]; }
  const works = /roadwork/i.test(`${type} ${sub}`), label = works ? 'Roadworks' : sentence(type || sub || 'Planned disruption');
  const shut = /^(road closed|closures?|closed)$/i.test(what), ramp = /\bramp\b/i.test(`${road} ${cross}`);
  const place = [road + (cross && cross !== road ? ` at ${cross}` : ''), suburb].filter(Boolean).join(', ');
  const severity: 0 | 1 = shut && under && !ramp && !settled ? 1 : 0;
  const lanes = real(impact.numberLanesImpacted), speed = real(impact.speedLimitOnSite), delay = real(impact.delay);
  const taken = what ? `${sentence(what)}${dir ? ', ' + dir : ''}${lanes && /lane/i.test(what) ? ` (${lanes})` : ''}` : '';
  return {
    id: `tv-planned-disruptions-road:${one(p.id) || one(p.source?.sourceId)}`, kind: shut && under ? 'road-closure' : works ? 'construction' : 'traffic', source: 'tv-planned-disruptions-road',
    title: plain([shut && under ? `Road closed: ${label.toLowerCase()}` : label, place].filter(Boolean).join(', '), 140),
    detail: plain(hush([taken, text].filter(Boolean).join('. ')), 300) || undefined,
    lat: +at[0].toFixed(5), lon: +at[1].toFixed(5), place: place || undefined, t: ms(p.lastUpdated) ?? now, start: hours ? hours[0] : from, end: hours ? hours[1] : to,
    severity, basis: 'scheduled', url: SITE, expires: now + 45 * MIN,
    props: {
      category: label, project: real(p.eventDueTo) || undefined, road: road || undefined, direction: dir || undefined, speedLimit: /^\d+$/.test(speed) ? `${speed} km/h` : speed || undefined,
      delay: delay || undefined, state: under ? 'live' : undefined, path: line ? thin(line) : undefined, attribution: ATTR,
    },
  };
}

/** A road's place in the register's classes: freeway, arterial highway, other arterial, local (municipal). */
const RANK: Record<string, number> = { FW: 0, AH: 1, AO: 2, MU: 3 };
/**
 * The planned records as events, at most 200: work under way first, then what starts soonest. One job is often many records, a
 * segment of road each (ten for one developer's job in Tarneit on 7 December 2026). Segments with the same words and hours show
 * once; every closed segment stays on the map, but only the job's busiest road is lifted to severity 1, so City activity names
 * the job once.
 */
export function plannedEvents(features: any[], now: number): CityEvent[] {
  const rank = (f: any) => RANK[one(f?.properties?.rmaClass)] ?? 4, seen = new Set<string>(), jobs = new Set<string>(), out: CityEvent[] = [];
  for (const f of [...features].sort((a, b) => rank(a) - rank(b))) {
    const e = planned(f, now), k = e ? `${e.title}|${e.start}|${e.end}` : ''; if (!e || seen.has(k)) continue;
    seen.add(k); out.push(e);
    const job = e.id.replace(/:LOCSEG-[^:]+$/, '');
    if (e.severity > 0) { if (jobs.has(job)) e.severity = 0; else jobs.add(job); }
  }
  return out.sort((a, b) => +(b.props.state === 'live') - +(a.props.state === 'live') || b.severity - a.severity || (a.start ?? 0) - (b.start ?? 0)).slice(0, 200);
}

const wait = (msec: number, signal: AbortSignal) => new Promise<void>((ok, no) => { const t = setTimeout(ok, msec); signal.addEventListener('abort', () => { clearTimeout(t); no(new Error('aborted')); }, { once: true }); });
let plannedAt = 0, plannedFeatures: any[] = [];

/**
 * Transport Victoria's road disruptions, from its open data API under CC BY 4.0, behind a free key sent as the header `KeyId`
 * (TRANSPORT_VIC_KEY). Without the key both adapters stay dormant. The same records also feed the VicTraffic site, which has a
 * keyless file of its own; that file comes without terms, so it is not used.
 *
 * Unplanned: crashes, hazards, breakdowns being towed, roads shut by fire, flood or damage, as the traffic centre records them;
 * read every two minutes, a page of 100 at a time. Planned: roadworks and events from the permits register; fetched every half
 * hour (the gateway caches it for ten minutes and allows ten calls a minute), and turned into events every five, so a night
 * shift shows as it starts.
 */
export default defineAdapter([
  {
    id: 'tv-unplanned-disruptions-road', requires: ['TRANSPORT_VIC_KEY'],
    intervalMs: 2 * MIN, staleAfterMs: 10 * MIN,
    async poll(ctx) {
      const KeyId = ctx.secret('TRANSPORT_VIC_KEY')!, now = Date.now(), features: any[] = [];
      for (let page = 1, pages = 1; page <= Math.min(pages, 15); page++) {
        const d = await ctx.json(`${API}/api/opendata/roads/disruptions/unplanned/v3?page=${page}&limit=100`, { headers: { KeyId }, timeoutMs: 30000, conditional: false });
        if (!Array.isArray(d?.data?.features)) throw new Error('Transport Victoria unplanned disruptions: no features');
        features.push(...d.data.features); pages = +d.meta?.total_pages || 1;
      }
      // a quiet register is not a stopped one: at midnight on a Sunday in December its newest active record was ten hours old,
      // and VicTraffic's map showed the same
      const newest = Math.max(0, ...features.map((f) => ms(f?.properties?.lastUpdated) ?? 0));
      if (features.length && now - newest > 2 * DAY) throw new Error(`Transport Victoria unplanned disruptions: newest update ${Math.round((now - newest) / HOUR)} h ago`);
      const events = features.map((f) => unplanned(f, now)).filter((e): e is CityEvent => !!e);
      ctx.setEvents(events.sort((a, b) => b.severity - a.severity || b.t - a.t).slice(0, 200));
    },
  },
  {
    id: 'tv-planned-disruptions-road', requires: ['TRANSPORT_VIC_KEY'],
    intervalMs: 5 * MIN, staleAfterMs: 2 * HOUR,
    async poll(ctx) {
      const now = Date.now();
      if (now - plannedAt >= 30 * MIN) {
        const KeyId = ctx.secret('TRANSPORT_VIC_KEY')!, features: any[] = []; let newest = 0, page = 1;
        // Pages of 500 come by a NextPageToken request header on one URL (page and limit parameters are ignored), oldest records
        // first, so the newest work is on the last pages: 22 pages for the whole state on 7 December 2026. Seven seconds apart
        // keeps under the ten calls a minute the OpenAPI file allows.
        for (let token = ''; page <= 40; page++) {
          if (page > 1) await wait(7000, ctx.signal);
          const d = await ctx.json(`${API}/opendata/roads/disruptions/planned/v1/?format=GeoJson`, { headers: token ? { KeyId, NextPageToken: token } : { KeyId }, timeoutMs: 60000, conditional: false });
          if (!Array.isArray(d?.features)) throw new Error('Transport Victoria planned disruptions: no features');
          for (const f of d.features) { newest = Math.max(newest, ms(f?.properties?.lastUpdated) ?? 0); if (plannedKept(f, now)) features.push(f); }
          token = one(d.nextPageDetails?.nextPageToken);
          if (!d.nextPageDetails?.hasMoreRecords || !token) break;
        }
        if (page > 40) ctx.log('more than 40 pages of planned disruptions: the last were not read');
        if (newest && now - newest > 3 * DAY) throw new Error(`Transport Victoria planned disruptions: newest update ${cityDate(newest)}`);
        plannedFeatures = features; plannedAt = now;
      }
      ctx.setEvents(plannedEvents(plannedFeatures, now));
    },
  },
], 'AU-VIC');
