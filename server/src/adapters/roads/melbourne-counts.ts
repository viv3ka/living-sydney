import { gunzipSync } from 'node:zlib';
import { cityDate, cityOffsetMs, csv, defineAdapter, type AdapterContext } from '../../core/adapter.ts';
import { inBounds, type Entity } from '../../../../shared/model.ts';
import type { CountSite } from '../../../../shared/movement/shapes.ts';
import { judgeCounter, judgeFeed, quietHours, shownAs, staleFeed, step, type CounterHour, type FeedHour, type Standing } from '../../../../shared/movement/quality.ts';
import { readings } from '../env/_readings.ts';
import { span } from './melbourne-sensors.ts';
import { countsTable, feedNote, keep, kept, KIND_LABEL, kindOfDay, quality, remember, tableUsual, usualEntity, type Kept } from './_quality.ts';

export { kindOfDay, tableUsual } from './_quality.ts';

/**
 * People walking and riding past two kinds of counter, hour by hour: the City of Melbourne's count lines (AIRS, computer vision
 * counting road users across a line drawn on a path, a crossing, a cycle lane or a road) and the City of Casey's pedestrian
 * counters on three suburban main streets. Both are Opendatasoft portals, asked without a key. Workstream C of
 * docs/ACTIVE_TRAVEL_PLAN.md; the counts tables it built (shared/movement/<city>/counts.json) carry the same ids.
 *
 * Each counter and each feed is judged every hour (shared/movement/quality.ts, workstream Q): one that is impaired or missing
 * keeps its place and shows its usual for the hour from the counts table, labelled as the usual and not a count, with why
 * and since when, until a run of hours qualifies it again. The standings are kept in the adapter's store between runs.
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
export function linePlaces(text: string | Record<string, string>[]): Map<string, LinePlace> {
  const out = new Map<string, LinePlace>(), rows = typeof text === 'string' ? csv(text) : text;
  // the newest row that places a line places it; its geometry is read once
  for (let i = rows.length - 1; i >= 0; i--) {
    const r = rows[i], id = String(r.CountLineId ?? '').trim(); if (!id || !r.geometry || out.has(id)) continue;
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

export interface CountLinesInput {
  /** the API's rows for one hour: countlineid, countlinename, datetime, classcounts_pedestrian, _cyclist, _escooter */
  rows: any[];
  /** lines with a row in the days before (countlineid, last): a line among them with no row this hour counted nobody */
  alive: any[];
  places: Map<string, LinePlace>;
  /** the counts table's sites by id (`com-transport-activity-counts:<line>:walk|ride`) */
  table?: Map<string, CountSite>;
  /** the hour, [start, end) */
  hour: [number, number];
  now: number;
}

/** One count line in one hour: what it counted (zero where it sent no row) and its usual by mode from the counts table. */
export interface LineHour { id: string; name: string; kind: LineKind; lat: number; lon: number; row: boolean; walk: number; cycle: number; scoot: number; uw?: number; ur?: number; last?: number }
/** Every line the archive places that sent a row this hour, sent one in the days before, or has a usual in the table. */
export function lineHours({ rows, alive, places, table, hour }: Omit<CountLinesInput, 'now'>): LineHour[] {
  const by = new Map<string, any>(), last = new Map<string, number>();
  for (const r of rows ?? []) by.set(String(r.countlineid), r);
  for (const a of alive ?? []) { const t = Date.parse(a.last); if (Number.isFinite(t)) last.set(String(a.countlineid), t); }
  const site = (id: string, m: string) => table?.get(`com-transport-activity-counts:${id}:${m}`);
  const ids = new Set([...by.keys(), ...last.keys(), ...[...places.keys()].filter((id) => site(id, 'walk') || site(id, 'ride'))]), out: LineHour[] = [];
  for (const id of ids) {
    const p = places.get(id), r = by.get(id); if (!p || !inBounds(p.lat, p.lon)) continue;
    const name = String(r?.countlinename ?? p.name);
    out.push({
      id, name, kind: lineKind(name), lat: p.lat, lon: p.lon, row: !!r, walk: num(r?.classcounts_pedestrian), cycle: num(r?.classcounts_cyclist), scoot: num(r?.classcounts_escooter),
      uw: tableUsual(site(id, 'walk'), hour[0]), ur: tableUsual(site(id, 'ride'), hour[0]), last: r ? hour[0] : last.get(id),
    });
  }
  return out;
}

/** What the lines that have a usual counted this hour, and their usual, summed: walking where a line has a usual for walking,
 *  riding (cyclists and e-scooters) where it has one for riding. Only lines that sent a row in the day up to this hour are
 *  summed: a line silent longer is judged on its own, and does not weigh on the feed. */
export function feedHour(lines: LineHour[], at: number): FeedHour {
  let counted = 0, usual = 0;
  for (const l of lines) {
    if (!l.row && !(l.last != null && at - l.last < DAY)) continue;
    if (l.uw != null) { counted += l.walk; usual += l.uw; }
    if (l.ur != null) { counted += l.cycle + l.scoot; usual += l.ur; }
  }
  return { at, counted, usual };
}

const lineLabel = (l: LineHour) => `Count line, ${lineName(l.name)}`;
/** A line's entity with its counts: observed, as of the end of the hour. */
function lineEntity(l: LineHour, hour: [number, number], now: number): Entity {
  const hours = span(hour[0], hour[1]), usualName = `${KIND_LABEL[kindOfDay(hour[0])]} ${hours}`;
  return {
    id: `com-transport-activity-counts:${l.id}`, kind: 'sensor', source: 'com-transport-activity-counts', basis: 'observed', label: lineLabel(l),
    lat: +l.lat.toFixed(5), lon: +l.lon.toFixed(5), t: hour[1], expires: now + 3 * HOUR,
    props: {
      readings: readings([
        [`Walking, ${hours}`, l.walk, 'people'],
        [`Cycling, ${hours}`, l.cycle, 'people'],
        [`E-scooters, ${hours}`, l.scoot, 'people'],
        [`Usual walking, ${usualName}`, l.uw, 'people'],
        [`Usual riding, ${usualName}`, l.ur, 'people'],
      ]),
      on: l.kind,
      status: `Counted by computer vision across a line on a ${l.kind === 'other' ? 'path or square' : l.kind}, by the hour, an hour or so behind; no images are kept. The usual is the past year's mean`,
      attribution: COM,
    },
  };
}

/**
 * One entity per count line the archive places: the people walking, cycling and on e-scooters across it in the newest hour,
 * and beside them what the counts table says that hour usually sees on this kind of day. Riding in the table is cyclists and
 * e-scooters together. Only those three classes are read; the vehicle and emergency classes are not. Every line is shown as
 * counted here; `judgeLines` decides which may be.
 */
export function countLines(input: CountLinesInput): Entity[] {
  return lineHours(input).filter((l) => l.row || l.last != null).map((l) => lineEntity(l, input.hour, input.now));
}

/** The count lines as a feed, for the Sources panel and the reading. */
export const LINES = { id: 'com-transport-activity-counts', name: "The City of Melbourne's count lines", rest: 'Each line shows its usual for the hour, not a count, until three hours running hold at least 40% of the usual.' };

/** A line's hour for the judgement: the people it counted in the modes it has a usual for, against that usual. A road line
 *  with a usual for riding only is judged by its riders: cyclists counted 44 an hour five hours running on La Trobe Street
 *  while its walkers varied (10 October 2026). */
const lineCount = (l: LineHour, at: number, usualAt: (t: number) => number | undefined, kept?: CounterHour[]): CounterHour[] => {
  if (!l.row) return quietHours(l.last, at, usualAt, at - 8 * DAY);
  const known = l.uw != null || l.ur != null;
  const n = known ? (l.uw != null ? l.walk : 0) + (l.ur != null ? l.cycle + l.scoot : 0) : l.walk + l.cycle + l.scoot;
  return remember(kept, { at, n, usual: (l.uw ?? 0) + (l.ur ?? 0) });
};
const usualOf = (table: Map<string, CountSite> | undefined, id: string) => (t: number) => {
  const w = tableUsual(table?.get(`com-transport-activity-counts:${id}:walk`), t), r = tableUsual(table?.get(`com-transport-activity-counts:${id}:ride`), t);
  return w == null && r == null ? undefined : (w ?? 0) + (r ?? 0);
};

/**
 * Judge one hour of the count lines, step every standing in `k`, and give each line's entity: its counts where it and its feed
 * are counted; otherwise its usual, labelled as the usual, with why and since when. `stale` is the end of the newest hour when
 * the feed has nothing newer than it should (its lines then keep their standings and show their usual).
 */
export function judgeLines(input: CountLinesInput & { k: Kept; stale?: number }): Entity[] {
  const { hour, now, k } = input, at = hour[0], lines = stepLines(input), out: Entity[] = [];
  for (const l of lines) {
    const c = (k.counters[l.id] ??= {});
    const shown = shownAs(c.st, k.feed), counted = shown.state === 'counted';
    const q = quality(shown, { id: LINES.id, name: LINES.name, st: k.feed }, now, {
      ...(l.uw != null ? { walk: [l.walk, l.uw] as [number, number] } : {}), ...(l.ur != null ? { ride: [l.cycle + l.scoot, l.ur] as [number, number] } : {}),
    });
    const e = lineEntity(l, hour, now);
    if (counted) { out.push({ ...e, props: { ...e.props, quality: q } }); continue; }
    const name = `${KIND_LABEL[kindOfDay(at)]} ${span(hour[0], hour[1])}`;
    out.push(usualEntity(e, [[`Usual walking, ${name}`, l.uw], [`Usual riding, ${name}`, l.ur]], q, LINES.name));
  }
  return out;
}

/** Judge one hour of the count lines and step every standing in `k`, without making entities: what a replay needs. */
export function stepLines(input: Omit<CountLinesInput, 'now'> & { k: Kept; stale?: number }): LineHour[] {
  const { hour, k, table } = input, at = hour[0], lines = lineHours(input);
  k.feed = step(k.feed, input.stale != null ? staleFeed(at, input.stale) : judgeFeed(feedHour(lines, at)));
  if (input.stale != null) return lines;
  for (const l of lines) {
    const c = (k.counters[l.id] ??= {}), hours = lineCount(l, at, usualOf(table, l.id), c.hours);
    c.st = step(c.st, judgeCounter(hours));
    c.hours = l.row ? hours : undefined;
  }
  return lines;
}

/** Every hour the archive holds for every line: what it counted walking and riding (cyclists and e-scooters), by hour. */
export function archiveHours(text: string | Record<string, string>[]): Map<number, Map<string, [number, number]>> {
  const out = new Map<number, Map<string, [number, number]>>();
  for (const r of typeof text === 'string' ? csv(text) : text) {
    const id = String(r.CountLineId ?? '').trim(), t = Date.parse(r.datetime); if (!id || !Number.isFinite(t)) continue;
    let m = out.get(t); if (!m) out.set(t, (m = new Map()));
    m.set(id, [num(r.pedestrian), num(r.cyclist) + num(r.escooter)]);
  }
  return out;
}

/**
 * The standings the archive's hours lead to, judged hour by hour as the poll would have judged them: what a server starting
 * without its store takes as its past, so that it knows a fault began before it did. An hour the archive holds no row for at
 * all, the second running, is the feed gone quiet (stale), as the poll finds it; a line alive in the day before an hour and
 * sending no row in it counted nobody.
 */
export function replayLines(hours: Map<number, Map<string, [number, number]>>, places: Map<string, LinePlace>, table: Map<string, CountSite> | undefined, from?: Kept, until = Infinity,
  each?: (at: number, k: Kept, input?: Omit<CountLinesInput, 'now'>) => void): Kept {
  const k: Kept = from ?? { counters: {} }, ts = [...hours.keys()].sort((a, b) => a - b), last = new Map<string, number>();
  if (!ts.length) return k;
  let seen = ts[0];
  for (let at = ts[0]; at <= Math.min(ts[ts.length - 1], until); at += HOUR) {
    const m = hours.get(at);
    // the poll judges its newest hour again while one hour is late, and finds the feed quiet when two are
    if (!m) { if (at - seen >= 2 * HOUR) k.feed = step(k.feed, staleFeed(at, seen + HOUR)); each?.(at, k); continue; }
    seen = at;
    const rows = [...m].map(([id, [walk, ride]]) => ({ countlineid: id, classcounts_pedestrian: walk, classcounts_cyclist: ride }));
    for (const id of m.keys()) last.set(id, at);
    const alive = [...last].filter(([, t]) => at - t < DAY).map(([id, t]) => ({ countlineid: id, last: new Date(t).toISOString() }));
    const input = { rows, alive, places, table, hour: [at, at + HOUR] as [number, number] };
    stepLines({ ...input, k });
    each?.(at, k, input);
  }
  return k;
}

let lineDay = { day: '', places: new Map<string, LinePlace>() };
/** The archive's file for a month, as text. */
async function archiveMonth(ctx: Pick<AdapterContext, 'buffer'>, y: number, m: number): Promise<string> {
  const mm = String(m + 1).padStart(2, '0');
  let b = await ctx.buffer(`${ARCHIVE}/${y}/${y}-${mm}.csv.gz`, { timeoutMs: 120000, maxBytes: 40e6 });
  if (b[0] === 0x1f && b[1] === 0x8b) b = gunzipSync(b);
  return b.toString('utf8');
}
/** This month's archive file, or last month's early in a month before this one is written: where each line is. With `past`,
 *  both months' hours too, for a server starting without its store. */
async function archive(ctx: Pick<AdapterContext, 'buffer'>, now: number, past: boolean) {
  const d = local(now), months = [0, 1].map((back) => new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() - back, 1)));
  let places = new Map<string, LinePlace>(), hours = new Map<number, Map<string, [number, number]>>();
  for (const [i, m] of months.entries()) {
    if (places.size && !past) break;
    let rows: Record<string, string>[];
    try { rows = csv(await archiveMonth(ctx, m.getUTCFullYear(), m.getUTCMonth())); } catch (e) { if (i === 1 && !places.size) throw e; continue; }
    if (!places.size) places = linePlaces(rows);
    if (past) for (const [t, v] of archiveHours(rows)) hours.set(t, v);
  }
  return { places, hours };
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
 * counts; they are not shown). Each row's `date` is taken as the start of its hour. Every channel is shown as counted here;
 * `judgeCasey` decides which may be.
 */
export function caseyCounters({ rows, usual, usualHour, now }: CaseyInput): Entity[] {
  const newest = new Map<string, any>();
  for (const r of rows ?? []) {
    const t = Date.parse(r.date), k = String(r.dev_netid ?? ''); if (!k || !Number.isFinite(t) || !STREETS.includes(r.dev_site)) continue;
    if (!newest.has(k) || t > Date.parse(newest.get(k).date)) newest.set(k, r);
  }
  const out: Entity[] = [];
  for (const [k, r] of newest) {
    const t = Date.parse(r.date);
    if (r.dev_label !== 'Active' || r.val_calibrated == null || now - t > 3 * HOUR) continue;
    const e = caseyEntity(r, t, now, usual, usualHour); if (e) out.push(e);
  }
  return out;
}
function caseyEntity(r: any, t: number, now: number, usual?: Map<string, { mean: number; days: number }>, usualHour?: number): Entity | undefined {
  const k = String(r.dev_netid), lat = +r.loc_lat, lon = +r.loc_lng; if (!inBounds(lat, lon)) return undefined;
  const name = String(r.devicename ?? '').trim(), what = String(r.location_desc ?? '').split(' - ').slice(1).join(' - ').trim();
  const hours = span(t, t + HOUR), u = t === usualHour ? usual?.get(k) : undefined;
  return {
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
  };
}

/** Casey's street counters as a feed. */
export const CASEY_FEED = { id: 'casey-pedestrian-hourly', name: "The City of Casey's street counters", rest: 'Each counter shows its usual for the hour, not a count, until three hours running hold at least 40% of the usual.' };

/**
 * Judge Casey's street channels on the newest hour `hour` (its start), from their rows over the hours asked for (`rows`, every
 * label, oldest to newest in any order) and the counts table, step every standing in `k`, and give each channel's entity. A
 * channel marked Active counts; one marked Offline, or sending no row, sends nothing; zeros through hours that usually see
 * people are a counter counting nobody. A channel marked Deactivated is the council's to retire and leaves the map. A channel
 * with no row in the hours asked for keeps its place where the counts table knows it, missing. `lastActive`, each channel's
 * newest row marked Active in the portal's whole window, tells since when a channel silent through all the hours asked for has
 * been silent. `stale`, when no channel has sent anything newer than it should, is the end of the newest hour sent: the feed is
 * missing, and the channels keep their standings.
 */
export function judgeCasey({ rows, usual, usualHour, hour, from, now, k, table, stale, lastActive }: { rows: any[]; usual?: Map<string, { mean: number; days: number }>; usualHour?: number; hour: number; from: number; now: number; k: Kept; table?: Map<string, CountSite>; stale?: number | null; lastActive?: Map<string, number> }): Entity[] {
  const by = new Map<string, Map<number, any>>(), newest = new Map<string, any>();
  for (const r of rows ?? []) {
    const t = Date.parse(r.date), id = String(r.dev_netid ?? ''); if (!id || !Number.isFinite(t) || !STREETS.includes(r.dev_site)) continue;
    let m = by.get(id); if (!m) by.set(id, (m = new Map())); m.set(t, r);
    if (!newest.has(id) || t > Date.parse(newest.get(id).date)) newest.set(id, r);
  }
  const ids = new Set([...by.keys(), ...[...(table?.keys() ?? [])].filter((x) => x.startsWith('casey-pedestrian-hourly:')).map((x) => x.split(':')[1])]);
  const usualAt = (id: string) => (t: number) => tableUsual(table?.get(`casey-pedestrian-hourly:${id}`), t);
  // the feed: the channels that sent a row marked Active for this hour, against their usual
  let counted = 0, sum = 0;
  for (const id of ids) {
    const u = usualAt(id)(hour), r = by.get(id)?.get(hour); if (u == null || r?.dev_label !== 'Active') continue;
    sum += u; counted += num(r.val_calibrated);
  }
  k.feed = step(k.feed, stale !== undefined ? staleFeed(hour, stale ?? undefined) : judgeFeed({ at: hour, counted, usual: sum }));
  const out: Entity[] = [];
  for (const id of ids) {
    const last = newest.get(id); if (last?.dev_label === 'Deactivated') continue;
    // the hours since its last Active row, where that was before the hours asked for (about three months at most)
    const before = lastActive?.get(id), hours: CounterHour[] = before != null && before < from ? quietHours(before, from - HOUR, usualAt(id), from, 24 * 92) : [];
    for (let t = from; t <= hour; t += HOUR) {
      const r = by.get(id)?.get(t);
      hours.push({ at: t, n: r?.dev_label === 'Active' && r.val_calibrated != null ? num(r.val_calibrated) : null, usual: usualAt(id)(t), ...(t === from && !hours.length ? { open: true } : {}) });
    }
    const c = (k.counters[id] ??= {});
    if (stale === undefined) c.st = step(c.st, judgeCounter(hours));
    const shown = shownAs(c.st, k.feed), site = table?.get(`casey-pedestrian-hourly:${id}`);
    // a counted channel shows its newest row marked Active from the last three hours, as it always has
    const fresh = [...(by.get(id)?.values() ?? [])].filter((r) => r.dev_label === 'Active' && r.val_calibrated != null && now - Date.parse(r.date) <= 3 * HOUR).sort((a, b) => Date.parse(b.date) - Date.parse(a.date))[0];
    const feed = { id: CASEY_FEED.id, name: CASEY_FEED.name, st: k.feed };
    if (shown.state === 'counted' && fresh) {
      const t = Date.parse(fresh.date), e = caseyEntity(fresh, t, now, usual, usualHour ?? hour); if (!e) continue;
      out.push({ ...e, props: { ...e.props, quality: quality(shown, feed, now, { walk: [num(fresh.val_calibrated), tableUsual(site, t) ?? null] }) } });
      continue;
    }
    const ref = last ?? (site ? { dev_netid: id, devicename: site.name.split(', ').slice(1).join(', ').split(':')[0], dev_site: site.name.split(', ')[0], loc_lat: site.lat, loc_lng: site.lon } : undefined);
    const e = ref && caseyEntity(ref, hour, now); if (!e) continue;
    const tu = usualAt(id)(hour);
    // counted, but with nothing yet for this hour: shown as the usual, and nothing on it taken as a count
    const q = shown.state === 'counted'
      ? { ...quality(shown, feed, now, { walk: [null, tu ?? null] }), state: 'missing' as const, why: 'Missing: no count for this hour yet.' }
      : quality(shown, feed, now, { walk: [null, tu ?? null] });
    out.push(usualEntity(e, [[`Usual, ${KIND_LABEL[kindOfDay(hour)]} ${span(hour, hour + HOUR)}`, tu]], q, CASEY_FEED.name));
  }
  return out;
}

let caseyBase = { hour: 0, usual: new Map<string, { mean: number; days: number }>() };
let caseyLast = { day: '', last: new Map<string, number>() };
/** Each street channel's newest row marked Active, from the portal's whole window: since when a silent channel has been. */
export const caseyLastActive = (rows: any[]) => new Map((rows ?? []).map((r) => [String(r.dev_netid), Date.parse(r.last)] as [string, number]).filter(([, t]) => Number.isFinite(t)));

export default defineAdapter([
  {
    /**
     * About two hundred count lines in the City of Melbourne, each counting people walking, cycling and on e-scooters (and
     * vehicles, not read here) by the hour, an hour or so behind. Positions from the dataset's monthly archive, once a day;
     * the usual from the counts table. Each line and the feed as a whole are judged every hour (`judgeLines`).
     */
    id: 'com-transport-activity-counts', intervalMs: 15 * MIN, staleAfterMs: 4 * HOUR,
    async poll(ctx) {
      const now = Date.now(), today = cityDate(now), k = kept(ctx), table = countsTable();
      // the portal answers max() over this dataset once per row, so the newest hour is asked for by order
      const top = await ctx.json(q(`${TAC}/records`, { select: 'datetime', order_by: 'datetime desc', limit: '1' }), { timeoutMs: 30000 });
      const newest = Date.parse(top?.results?.[0]?.datetime);
      // the lines come about an hour and a quarter after their hour ends; three hours after it the feed has gone quiet
      const due = Math.floor((now - 78 * MIN) / HOUR) * HOUR - HOUR, stale = !Number.isFinite(newest) || now - (newest + HOUR) > 3 * HOUR;
      const cold = !k.feed;
      if (cold || lineDay.day !== today || !lineDay.places.size) {
        const a = await archive(ctx, now, cold);
        lineDay = { day: today, places: a.places };
        // a server starting without its store reads its past from the archive, so that it knows when a fault began
        if (cold) Object.assign(k, replayLines(a.hours, a.places, table, undefined, (Number.isFinite(newest) ? newest : due) - HOUR));
      }
      if (!lineDay.places.size) throw new Error('count lines: the archive placed no line');
      const at = stale ? due : newest;
      const [rows, alive] = stale ? [[], []] : await Promise.all([
        ctx.json(q(`${TAC}/exports/json`, { select: 'countlineid,countlinename,datetime,classcounts_pedestrian,classcounts_cyclist,classcounts_escooter', where: `datetime = date'${iso(at)}'` }), { timeoutMs: 60000 }),
        ctx.json(q(`${TAC}/exports/json`, { select: 'countlineid,max(datetime) as last', where: `datetime >= date'${iso(at - 8 * DAY)}' and datetime < date'${iso(at)}'`, group_by: 'countlineid' }), { timeoutMs: 60000 }),
      ]);
      const list = judgeLines({ rows, alive, places: lineDay.places, table, hour: [at, at + HOUR], now, k, stale: stale ? (Number.isFinite(newest) ? newest + HOUR : due) : undefined });
      ctx.note?.(feedNote(k.feed, now, LINES.rest));
      keep(ctx, k);
      ctx.setEntities(list);
    },
  },
  {
    /**
     * The City of Casey's pedestrian counters on Berwick Village's, Narre Warren Village's and Cranbourne's high streets, by
     * the hour. The portal keeps a rolling window of about four months; the usual shown is the same weekday's hour over eight
     * weeks, the usual the counters are judged by and fall back to is the counts table's.
     */
    id: 'casey-pedestrian-hourly', intervalMs: 15 * MIN, staleAfterMs: 4 * HOUR,
    async poll(ctx) {
      const now = Date.now(), k = kept(ctx), from = Math.floor((now - 2 * DAY) / HOUR) * HOUR, today = cityDate(now);
      const rows: any[] = await ctx.json(q(`${CASEY}/exports/json`, {
        select: 'date,dev_site,devicename,location_desc,dev_netid,dev_label,val_calibrated,loc_lat,loc_lng', where: `${streets} and date >= date'${iso(from)}'`,
      }), { timeoutMs: 30000 });
      const active = rows.filter((r) => r.dev_label === 'Active').map((r) => Date.parse(r.date)).filter(Number.isFinite);
      // the channels come an hour or two after their hour; the newest hour any Active channel has sent is the one judged
      const newest = active.length ? Math.max(...active) : NaN, due = Math.floor(now / HOUR) * HOUR - 2 * HOUR;
      const stale = !Number.isFinite(newest) || now - (newest + HOUR) > 4 * HOUR, hour = stale ? due : newest;
      if (!stale && caseyBase.hour !== hour) {
        const base = await ctx.json(q(`${CASEY}/exports/json`, {
          select: 'dev_netid,avg(val_calibrated) as n,count(*) as days', where: `dev_label = 'Active' and ${streets} and (${weeksBefore(hour)})`, group_by: 'dev_netid',
        }), { timeoutMs: 30000 });
        caseyBase = { hour, usual: caseyUsual(base) };
      }
      if (caseyLast.day !== today) {
        try {
          caseyLast = { day: today, last: caseyLastActive(await ctx.json(q(`${CASEY}/exports/json`, { select: 'dev_netid,max(date) as last', where: `dev_label = 'Active' and ${streets}`, group_by: 'dev_netid' }), { timeoutMs: 30000 })) };
        } catch { /* without it a channel silent for days says "since at least" the hours asked for */ }
      }
      const list = judgeCasey({
        rows: stale ? rows.filter((r) => Date.parse(r.date) <= hour) : rows, usual: caseyBase.usual, usualHour: caseyBase.hour, hour, from, now, k, table: countsTable(), lastActive: caseyLast.last,
        ...(stale ? { stale: Number.isFinite(newest) ? newest + HOUR : null } : {}),
      });
      ctx.note?.(feedNote(k.feed, now, CASEY_FEED.rest));
      keep(ctx, k);
      ctx.setEntities(list);
    },
  },
], 'melbourne');
