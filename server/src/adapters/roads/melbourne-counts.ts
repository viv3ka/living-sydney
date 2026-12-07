import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { cityDate, cityOffsetMs, csv, defineAdapter } from '../../core/adapter.ts';
import { ROOT } from '../../core/paths.ts';
import { inBounds, type Entity } from '../../../../shared/model.ts';
import type { CountSite, CountsFile } from '../../../../shared/movement/shapes.ts';
import { readings } from '../env/_readings.ts';
import { span } from './melbourne-sensors.ts';

/**
 * People walking and riding past two kinds of counter, hour by hour: the City of Melbourne's count lines (AIRS, computer vision
 * counting road users across a line drawn on a path, a crossing, a cycle lane or a road) and the City of Casey's pedestrian
 * counters on three suburban main streets. Both are Opendatasoft portals, asked without a key. Workstream C of
 * docs/ACTIVE_TRAVEL_PLAN.md; the counts tables it built (shared/movement/<city>/counts.json) carry the same ids.
 */
const MIN = 60e3, HOUR = 60 * MIN, DAY = 24 * HOUR;
const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const local = (t: number) => new Date(t + cityOffsetMs(t));
const iso = (t: number) => new Date(t).toISOString().replace(/\.\d+Z$/, 'Z');
const q = (base: string, params: Record<string, string>) => `${base}?${Object.entries(params).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&')}`;
const num = (v: unknown) => (v == null || v === '' ? 0 : Number(v) || 0);

// ---------------------------------------------------------------------------------------------------------------------------
// The City of Melbourne's count lines

const TAC = 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/transport-activity-counts';
const ARCHIVE = 'https://archive-au2.peclet.com.au/ods-melbourne/data/transport-activity-counts/downloads';
const COM = '© City of Melbourne, CC BY 4.0';

export type LineKind = 'crossing' | 'cycle lane' | 'road' | 'path' | 'other';
/** What a count line is drawn across, from the name the City gave it (tools/movement/counts_melbourne.py reads it the same way). */
export function lineKind(name: string): LineKind {
  const s = name.toLowerCase();
  if (/cross|corss/.test(s)) return 'crossing';
  if (/cycle|bike|bicycle/.test(s)) return 'cycle lane';
  if (/road/.test(s)) return 'road';
  if (/path|promenade|trail|steps|entrance|walk|ramp|bridge/.test(s)) return 'path';
  return 'other';
}
/** 'S07_LaTrobeSt_East_Crossing_bn003' -> 'La Trobe St, East, Crossing' */
export function lineName(name: string): string {
  const s = name.trim().replace(/^[Ss]\d+_/, '').replace(/_(bn|clm|com)\d+$/, '').replace(/(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])/g, ' ');
  return s.split('_').map((p) => p.trim()).filter(Boolean).join(', ') || name;
}

export interface LinePlace { lat: number; lon: number; name: string }
/**
 * Where each line is, from a month of the dataset's archive (CSV): its geometry is a GeometryCollection of the line's two ends
 * and a point beside it, written with doubled braces, so not JSON until `{{` and `}}` are made single. The place is the
 * middle of the line, where people cross it. The API's own rows have carried no geometry since November 2026.
 */
export function linePlaces(text: string): Map<string, LinePlace> {
  const out = new Map<string, LinePlace>();
  for (const r of csv(text)) {
    const id = String(r.CountLineId ?? '').trim(); if (!id || !r.geometry) continue;
    try {
      const g = JSON.parse(r.geometry.replace(/\{\{/g, '{').replace(/\}\}/g, '}'));
      const c = (g.geometries ?? []).find((x: any) => x.type === 'LineString')?.coordinates;
      if (!Array.isArray(c) || c.length < 2) continue;
      const [[lo1, la1], [lo2, la2]] = c, lat = (la1 + la2) / 2, lon = (lo1 + lo2) / 2;
      if (Number.isFinite(lat) && Number.isFinite(lon)) out.set(id, { lat, lon, name: String(r.CountLineName ?? '') });
    } catch { /* a row whose geometry does not parse places nothing */ }
  }
  return out;
}

type Kind = 'weekday' | 'saturday' | 'sunday';
/** The kind of day the counts table keeps an hour under. Public holidays are left out of the table and not known here. */
export const kindOfDay = (t: number): Kind => { const d = local(t).getUTCDay(); return d === 0 ? 'sunday' : d === 6 ? 'saturday' : 'weekday'; };
const KIND_LABEL: Record<Kind, string> = { weekday: 'weekdays', saturday: 'Saturdays', sunday: 'Sundays' };

/** The usual from the counts table: the site's mean for this kind of day and hour, when at least six such days lie behind it. */
export function tableUsual(site: CountSite | undefined, t: number): number | undefined {
  if (!site) return undefined;
  const k = kindOfDay(t), i = k === 'weekday' ? 0 : k === 'saturday' ? 1 : 2, v = site[k]?.[local(t).getUTCHours()];
  return site.days[i] >= 6 && v != null ? v : undefined;
}

export interface CountLinesInput {
  /** the API's rows for one hour: countlineid, countlinename, datetime, classcounts_pedestrian, _cyclist, _escooter */
  rows: any[];
  /** lines with a row in the last day (countlineid, last): a line among them with no row this hour counted nobody */
  alive: any[];
  places: Map<string, LinePlace>;
  /** the counts table's sites by id (`com-transport-activity-counts:<line>:walk|ride`) */
  table?: Map<string, CountSite>;
  /** the hour, [start, end) */
  hour: [number, number];
  now: number;
}
/**
 * One entity per count line the archive places: the people walking, cycling and on e-scooters across it in the newest hour,
 * and beside them what the counts table says that hour usually sees on this kind of day. Riding in the table is cyclists and
 * e-scooters together. Only those three classes are read; the vehicle and emergency classes are not.
 */
export function countLines({ rows, alive, places, table, hour, now }: CountLinesInput): Entity[] {
  const by = new Map<string, any>();
  for (const r of rows ?? []) by.set(String(r.countlineid), r);
  const ids = new Set([...by.keys(), ...(alive ?? []).map((a) => String(a.countlineid))]);
  const hours = span(hour[0], hour[1]), usualName = `${KIND_LABEL[kindOfDay(hour[0])]} ${hours}`, out: Entity[] = [];
  for (const id of ids) {
    const p = places.get(id), r = by.get(id); if (!p || !inBounds(p.lat, p.lon)) continue;
    const name = String(r?.countlinename ?? p.name), kind = lineKind(name);
    const walk = num(r?.classcounts_pedestrian), cycle = num(r?.classcounts_cyclist), scoot = num(r?.classcounts_escooter);
    const uw = tableUsual(table?.get(`com-transport-activity-counts:${id}:walk`), hour[0]), ur = tableUsual(table?.get(`com-transport-activity-counts:${id}:ride`), hour[0]);
    out.push({
      id: `com-transport-activity-counts:${id}`, kind: 'sensor', source: 'com-transport-activity-counts', basis: 'observed', label: `Count line, ${lineName(name)}`,
      lat: +p.lat.toFixed(5), lon: +p.lon.toFixed(5), t: hour[1], expires: now + 3 * HOUR,
      props: {
        readings: readings([
          [`Walking, ${hours}`, walk, 'people'],
          [`Cycling, ${hours}`, cycle, 'people'],
          [`E-scooters, ${hours}`, scoot, 'people'],
          [`Usual walking, ${usualName}`, uw, 'people'],
          [`Usual riding, ${usualName}`, ur, 'people'],
        ]),
        on: kind,
        status: `Counted by computer vision across a line on a ${kind === 'other' ? 'path or square' : kind}, by the hour, an hour or so behind; no images are kept. The usual is the past year's mean`,
        attribution: COM,
      },
    });
  }
  return out;
}

/** The share of the usual this hour holds, over the lines that have a usual: far below one on every line is the feed, not the city. */
export function shareOfUsual(entities: Entity[]): number | undefined {
  let n = 0, u = 0;
  for (const e of entities) {
    const r = (e.props.readings ?? []) as { name: string; value: number }[], v = (s: string) => r.find((x) => x.name.startsWith(s))?.value;
    const uw = v('Usual walking'), ur = v('Usual riding'); if (uw == null && ur == null) continue;
    n += (uw != null ? v('Walking,') ?? 0 : 0) + (ur != null ? (v('Cycling,') ?? 0) + (v('E-scooters,') ?? 0) : 0); u += (uw ?? 0) + (ur ?? 0);
  }
  return u > 0 ? n / u : undefined;
}

/**
 * When the count lines are held back, and what the Sources panel says: the one place for both. Since 2 pm on 18 November 2026
 * every line has reported about a twelfth of its counts (docs/active-travel/handoff-counts.md), and a count known to be a
 * twelfth of the truth is not shown as observed, scaled up, or greyed: while the newest hour holds less than `below` of the
 * usual, summed over the lines that have one, no line is shown and the poll fails with `why`, and the lines come back by
 * themselves with the first hour above it. The sum is steadier than the median line's share: over the archived year before
 * the fall it was under 0.3 in 7 of 8,810 ordinary hours (the median line's in 48), and after it in 441 of 444 hours. A public
 * holiday is compared with a working day, as every day is, and held back only if it too falls under `below` (21 of 336
 * holiday hours did in the year, mostly early mornings); so would a day the whole centre stayed home.
 */
export const HOLD = {
  below: 0.3,
  why: (share: number) => `The City of Melbourne's count lines have reported about a twelfth of their usual counts since 18 November 2026 and are held back until they recover (this hour: ${Math.round(share * 100)}% of usual).`,
  unchecked: "The City of Melbourne's count lines are held back: no line this hour has a usual to check its counts against.",
};
/** Why this hour's lines must not be shown, or undefined when they may be. Nothing to show is not a reason to hold back. */
export function holdBack(list: Entity[]): string | undefined {
  if (!list.length) return undefined;
  const share = shareOfUsual(list);
  return share == null ? HOLD.unchecked : share < HOLD.below ? HOLD.why(share) : undefined;
}

let table: Map<string, CountSite> | undefined;
/** The counts table, read once: the usual for every line it keeps. */
function countsTable(): Map<string, CountSite> {
  if (table) return table;
  try {
    const f = JSON.parse(readFileSync(join(ROOT, 'shared/movement/melbourne/counts.json'), 'utf8')) as CountsFile;
    table = new Map(f.sites.map((s) => [s.id, s]));
  } catch { table = new Map(); }
  return table;
}

let lineDay = { day: '', places: new Map<string, LinePlace>() };
/** This month's archive file, or last month's early in a month before this one is written. */
async function archivePlaces(ctx: { buffer(url: string, o?: any): Promise<Buffer> }, now: number): Promise<Map<string, LinePlace>> {
  const d = local(now);
  for (const back of [0, 1]) {
    const m = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() - back, 1)), y = m.getUTCFullYear(), mm = String(m.getUTCMonth() + 1).padStart(2, '0');
    try {
      let b = await ctx.buffer(`${ARCHIVE}/${y}/${y}-${mm}.csv.gz`, { timeoutMs: 120000, maxBytes: 20e6 });
      if (b[0] === 0x1f && b[1] === 0x8b) b = gunzipSync(b);
      const places = linePlaces(b.toString('utf8'));
      if (places.size) return places;
    } catch (e) { if (back) throw e; }
  }
  return new Map();
}

// ---------------------------------------------------------------------------------------------------------------------------
// The City of Casey's pedestrian counters

const CASEY = 'https://data.casey.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian';
const CASEY_ATTR = '© City of Casey, CC BY 3.0';
/** The street channels: the council's buildings' doors, occupancy and dwell channels are not people passing on a street. */
export const STREETS = ['Berwick Village', 'Narre Warren Village', 'Cranbourne High Street'];
const streets = `dev_site in (${STREETS.map((s) => `'${s}'`).join(',')})`;

/** The usual per channel for one hour: the mean over the same weekday and hour in the last eight weeks, and on how many it counted. */
export function caseyUsual(rows: any[]): Map<string, { mean: number; days: number }> {
  return new Map((rows ?? []).filter((r) => Number.isFinite(+r.n)).map((r) => [String(r.dev_netid), { mean: +r.n, days: +r.days || 0 }]));
}
/** The eight hours a week, two weeks ... eight weeks before `t`, as an ODSQL condition on `date`. */
export const weeksBefore = (t: number) => Array.from({ length: 8 }, (_, i) => `date = date'${iso(t - (i + 1) * 7 * DAY)}'`).join(' or ');

export interface CaseyInput { rows: any[]; usual?: Map<string, { mean: number; days: number }>; usualHour?: number; now: number }
/**
 * One entity per street channel whose newest row is marked Active and is from the last three hours: the people it counted in
 * its newest hour, and the usual for that hour on that weekday where the channel counted on six of the last eight. A channel
 * whose newest row is Offline or Deactivated is left off the map (one Cranbourne channel marked Deactivated still writes
 * counts; they are not shown). Each row's `date` is taken as the start of its hour.
 */
export function caseyCounters({ rows, usual, usualHour, now }: CaseyInput): Entity[] {
  const newest = new Map<string, any>();
  for (const r of rows ?? []) {
    const t = Date.parse(r.date), k = String(r.dev_netid ?? ''); if (!k || !Number.isFinite(t) || !STREETS.includes(r.dev_site)) continue;
    if (!newest.has(k) || t > Date.parse(newest.get(k).date)) newest.set(k, r);
  }
  const out: Entity[] = [];
  for (const [k, r] of newest) {
    const t = Date.parse(r.date), lat = +r.loc_lat, lon = +r.loc_lng;
    if (r.dev_label !== 'Active' || r.val_calibrated == null || now - t > 3 * HOUR || !inBounds(lat, lon)) continue;
    const name = String(r.devicename ?? '').trim(), what = String(r.location_desc ?? '').split(' - ').slice(1).join(' - ').trim();
    const hours = span(t, t + HOUR), u = t === usualHour ? usual?.get(k) : undefined;
    out.push({
      id: `casey-pedestrian-hourly:${k}`, kind: 'sensor', source: 'casey-pedestrian-hourly', basis: 'observed', label: `Pedestrian counter, ${name}, ${r.dev_site}`,
      lat: +lat.toFixed(5), lon: +lon.toFixed(5), t: t + HOUR, expires: now + 3 * HOUR,
      props: {
        readings: readings([
          [hours, num(r.val_calibrated), 'people'],
          [`Usual, ${WEEK[local(t).getUTCDay()]}s ${hours}`, u && u.days >= 6 ? Math.round(u.mean * 10) / 10 : undefined, 'people'],
        ]),
        status: `Counted by the hour${what && what !== name ? `: ${what}` : ''}; published an hour or so later`,
        attribution: CASEY_ATTR,
      },
    });
  }
  return out;
}

let caseyBase = { hour: 0, usual: new Map<string, { mean: number; days: number }>() };

export default defineAdapter([
  {
    /**
     * About two hundred count lines in the City of Melbourne, each counting people walking, cycling and on e-scooters (and
     * vehicles, not read here) by the hour, an hour or so behind. Positions from the dataset's monthly archive, once a day;
     * the usual from the counts table. Held back, with nothing shown, while the feed is far below its usual (`HOLD`).
     */
    id: 'com-transport-activity-counts', intervalMs: 15 * MIN, staleAfterMs: 4 * HOUR,
    async poll(ctx) {
      const now = Date.now(), today = cityDate(now);
      // the portal answers max() over this dataset once per row, so the newest hour is asked for by order
      const top = await ctx.json(q(`${TAC}/records`, { select: 'datetime', order_by: 'datetime desc', limit: '1' }), { timeoutMs: 30000 });
      const newest = Date.parse(top?.results?.[0]?.datetime);
      if (!Number.isFinite(newest) || now - newest > 6 * HOUR) throw new Error(`count lines: newest hour ${Number.isFinite(newest) ? Math.round((now - newest) / MIN) + ' min old' : 'missing'}`);
      if (lineDay.day !== today || !lineDay.places.size) lineDay = { day: today, places: await archivePlaces(ctx, now) };
      if (!lineDay.places.size) throw new Error('count lines: the archive placed no line');
      const [rows, alive] = await Promise.all([
        ctx.json(q(`${TAC}/exports/json`, { select: 'countlineid,countlinename,datetime,classcounts_pedestrian,classcounts_cyclist,classcounts_escooter', where: `datetime = date'${iso(newest)}'` }), { timeoutMs: 60000 }),
        ctx.json(q(`${TAC}/exports/json`, { select: 'countlineid,max(datetime) as last', where: `datetime >= date'${iso(newest - DAY)}'`, group_by: 'countlineid' }), { timeoutMs: 60000 }),
      ]);
      const list = countLines({ rows, alive, places: lineDay.places, table: countsTable(), hour: [newest, newest + HOUR], now });
      const why = holdBack(list);
      if (why) { ctx.setEntities([]); throw new Error(why); }
      ctx.setEntities(list);
    },
  },
  {
    /**
     * The City of Casey's pedestrian counters on Berwick Village's, Narre Warren Village's and Cranbourne's high streets, by
     * the hour. The portal keeps a rolling window of about four months; the usual is the same weekday's hour over eight weeks.
     */
    id: 'casey-pedestrian-hourly', intervalMs: 15 * MIN, staleAfterMs: 4 * HOUR,
    async poll(ctx) {
      const now = Date.now();
      const rows: any[] = await ctx.json(q(`${CASEY}/exports/json`, {
        select: 'date,dev_site,devicename,location_desc,dev_netid,dev_label,val_calibrated,loc_lat,loc_lng', where: `${streets} and date >= date'${iso(now - 4 * HOUR)}'`,
      }), { timeoutMs: 30000 });
      const active = rows.filter((r) => r.dev_label === 'Active').map((r) => Date.parse(r.date)).filter(Number.isFinite);
      if (!active.length) throw new Error('Casey counters: no street channel marked Active in the last four hours');
      const hour = Math.max(...active);
      if (caseyBase.hour !== hour) {
        const base = await ctx.json(q(`${CASEY}/exports/json`, {
          select: 'dev_netid,avg(val_calibrated) as n,count(*) as days', where: `dev_label = 'Active' and ${streets} and (${weeksBefore(hour)})`, group_by: 'dev_netid',
        }), { timeoutMs: 30000 });
        caseyBase = { hour, usual: caseyUsual(base) };
      }
      ctx.setEntities(caseyCounters({ rows, usual: caseyBase.usual, usualHour: caseyBase.hour, now }));
    },
  },
], 'melbourne');
