import { cityDate, cityOffsetMs, defineAdapter, type AdapterContext } from '../../core/adapter.ts';
import { inBounds, type Entity } from '../../../../shared/model.ts';
import type { CountSite } from '../../../../shared/movement/shapes.ts';
import { judgeCounter, judgeFeed, quietHours, RULE, shownAs, staleFeed, step, when, type CounterHour, type FeedHour, type Rule, type Standing, type Verdict } from '../../../../shared/movement/quality.ts';
import { readings } from '../env/_readings.ts';
import { span } from './melbourne-sensors.ts';
import { CsvRows, flat, readCsv, yielder } from './_csvrows.ts';
import { dated, EMPTY_FOR, emptyAnswer, fell, heldWords, lesser, lesserFailed, Unsound, countsTable, feedNote, keep, kept, KIND_LABEL, kindOfDay, meanWords, noCount, quality, remember, tableDays, tableUsual, usualEntity, wentBack, failsBack, SHOWN_FOR, type Kept } from './_quality.ts';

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
/** What a count line is drawn across, from the name the City gave it (tools/movement/counts_melbourne.py reads it the same way).
 *  Southern Cross is a place: 'S11_SouthernCrossBridge_path_bn003' is a path on the bridge, not a crossing. */
export function lineKind(name: string): LineKind {
  const s = name.toLowerCase().replace(/southern ?cross/g, '');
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
/** Where a line is from its geometry: a GeometryCollection of the line's two ends and a point beside it, written with doubled
 *  braces, so not JSON until `{{` and `}}` are made single. The place is the middle of the line, where people cross it. */
function placeOf(geometry: string): { lat: number; lon: number } | undefined {
  try {
    const g = JSON.parse(geometry.replace(/\{\{/g, '{').replace(/\}\}/g, '}'));
    const c = (g.geometries ?? []).find((x: any) => x.type === 'LineString')?.coordinates;
    if (!Array.isArray(c) || c.length < 2) return undefined;
    const [[lo1, la1], [lo2, la2]] = c, lat = (la1 + la2) / 2, lon = (lo1 + lo2) / 2;
    return Number.isFinite(lat) && Number.isFinite(lon) ? { lat, lon } : undefined;
  } catch { return undefined; /* a row whose geometry does not parse places nothing */ }
}

/** Every hour's counts by line: what each line counted walking and riding (cyclists and e-scooters). */
export type ArchiveHours = Map<number, Map<string, [number, number]>>;

/**
 * The archive's rows taken one at a time (`row`), keeping only what the judgement and the map need: each line's place from
 * its newest row that places it, its geometry parsed only when it changes, and, where `hours` is asked for, each hour's counts
 * by line. A month read this way costs a few megabytes, not the 500 MB its rows cost as objects. The API's own rows have
 * carried no geometry since November 2026, so the archive is where the lines are.
 */
export class ArchiveRows {
  readonly places = new Map<string, LinePlace & { t: number; g: string }>();
  readonly hours?: ArchiveHours;
  private ids = new Map<string, string>();
  private dt = ''; private t = NaN;
  constructor(hours: boolean) { if (hours) this.hours = new Map(); }
  row = (f: string[], col: Map<string, number>): void => {
    const raw = f[col.get('CountLineId') ?? -1]?.trim(); if (!raw) return;
    const dt = f[col.get('datetime') ?? -1] ?? '';
    if (dt !== this.dt) { this.dt = dt; this.t = Date.parse(dt); }
    const t = this.t; if (!Number.isFinite(t)) return;
    // one string per line, kept: the row's own fields are slices of the text read
    let id = this.ids.get(raw); if (id === undefined) { id = flat(raw); this.ids.set(id, id); }
    if (this.hours) {
      let m = this.hours.get(t); if (!m) this.hours.set(t, (m = new Map()));
      const n = (c: string) => num(f[col.get(c) ?? -1]);
      m.set(id, [n('pedestrian'), n('cyclist') + n('escooter')]);
    }
    const g = f[col.get('geometry') ?? -1], p = this.places.get(id);
    if (!g || (p && t < p.t)) return;
    if (p && p.g === g) { p.t = t; return; }
    const at = placeOf(g);
    if (at) this.places.set(id, { ...at, name: flat(String(f[col.get('CountLineName') ?? -1] ?? '')), t, g: flat(g) });
  };
  /** The places alone, as the adapter keeps them. */
  linePlaces(): Map<string, LinePlace> { return new Map([...this.places].map(([id, p]) => [id, { lat: p.lat, lon: p.lon, name: p.name }])); }
  /** Another month's rows added to these: places by their newest row, hours as they are. */
  add(o: ArchiveRows): void {
    for (const [id, p] of o.places) { const q = this.places.get(id); if (!q || p.t >= q.t) this.places.set(id, p); }
    if (this.hours && o.hours) for (const [t, m] of o.hours) this.hours.set(t, m);
  }
}
/** The archive's text read through `ArchiveRows`, at once: for tests and tools, never for a whole month in the server. */
function readText(text: string, hours: boolean): ArchiveRows {
  const a = new ArchiveRows(hours), r = new CsvRows(a.row); r.push(text); r.end(); return a;
}
/** Where each line is, from archive text (CSV). */
export const linePlaces = (text: string): Map<string, LinePlace> => readText(text, false).linePlaces();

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
export interface LineHour { id: string; name: string; kind: LineKind; lat: number; lon: number; row: boolean; walk: number; cycle: number; scoot: number; uw?: number; ur?: number; last?: number;
  /** the days behind each usual */
  dw?: number; dr?: number }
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
      dw: tableDays(site(id, 'walk'), hour[0]), dr: tableDays(site(id, 'ride'), hour[0]),
    });
  }
  return out;
}

/** What the lines that have a usual counted this hour, and their usual, summed: walking where a line has a usual for walking,
 *  riding (cyclists and e-scooters) where it has one for riding. `whole` where every row of the hour is in: then a line alive
 *  in the day before with no row counted nobody, and is summed as such; a line silent longer is judged on its own, and does
 *  not weigh on the feed. A first look at the hour holds the rows come so far: a line that sent a row in the days before and
 *  none yet may still send one (a feed catching up publishes an hour's first rows before the rest), and is not in the sum
 *  but still to come (`more`, `moreN`): the look cannot fail for it, and fails only for the lines it holds. */
export function feedHour(lines: LineHour[], at: number, whole = false): FeedHour {
  let counted = 0, usual = 0, n = 0, more = 0, moreN = 0;
  for (const l of lines) {
    const u = (l.uw ?? 0) + (l.ur ?? 0); if (l.uw == null && l.ur == null) continue;
    if (!l.row && !whole) { if (l.last != null) { more += u; moreN++; } continue; }
    if (!l.row && !(l.last != null && at - l.last < DAY)) continue;
    if (l.uw != null) { counted += l.walk; usual += l.uw; }
    if (l.ur != null) { counted += l.cycle + l.scoot; usual += l.ur; }
    n++;
  }
  return { at, counted, usual, n, ...(moreN ? { more, moreN } : {}) };
}

const lineLabel = (l: LineHour) => `Count line, ${lineName(l.name)}`;
/** A line's entity with its counts: observed, as of the end of the hour. */
function lineEntity(l: LineHour, hour: [number, number], now: number): Entity {
  const hours = span(hour[0], hour[1]), usualName = `${KIND_LABEL[kindOfDay(hour[0])]} ${hours}`, mean = meanWords([l.uw != null ? l.dw : undefined, l.ur != null ? l.dr : undefined], hour[0]);
  return {
    id: `com-transport-activity-counts:${l.id}`, kind: 'sensor', source: 'com-transport-activity-counts', basis: 'observed', label: lineLabel(l),
    lat: +l.lat.toFixed(5), lon: +l.lon.toFixed(5), t: hour[1], expires: now + SHOWN_FOR,
    props: {
      readings: readings([
        [`Walking, ${hours}`, l.walk, 'people'],
        [`Cycling, ${hours}`, l.cycle, 'people'],
        [`E-scooters, ${hours}`, l.scoot, 'people'],
        [`Usual walking, ${usualName}`, l.uw, 'people'],
        [`Usual riding, ${usualName}`, l.ur, 'people'],
      ]),
      on: l.kind,
      status: `Counted by computer vision across a line on a ${l.kind === 'other' ? 'path or square' : l.kind}, by the hour, an hour or so behind; no images are kept.${mean ? ` The usual is ${mean}.` : ''}`,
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
  // a line sends no row for an hour in which it counted nobody, and none when it has stopped: no row is no count
  return lineHours(input).filter((l) => l.row).map((l) => lineEntity(l, input.hour, input.now));
}

/** The count lines as a feed, for the Sources panel and the reading. */
export const LINES = { id: 'com-transport-activity-counts', name: "The City of Melbourne's count lines", rest: 'Each line shows its usual for the hour until the lines together count 40% of their usual three hours running.', late: 'Each line shows its usual for the hour until the counts come again.', short: 'Each line shows its usual for the hour until an hour in which the lines together count 40% of their usual.' };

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
export function judgeLines(input: CountLinesInput & { k: Kept; stale?: number | null; rule?: Rule }): Entity[] {
  const { hour, now, k, rule = RULE } = input, at = hour[0], lines = stepLines(input), out: Entity[] = [];
  // the feed counted, and the hour as it stands failing were it whole (a line alive in the day before with no row yet then
  // counted nobody): its rows are still coming, and it is not yet the feed's to show; every line shows its usual until they
  // come, or the hour is judged whole
  const pending = !!lines.heldBack || (input.stale === undefined && k.feed?.state === 'counted' && judgeFeed(feedHour(lines, at, true), rule).says === 'fails');
  // a look shown as counts: should the hour fall, its counts fell after they were first shown (`heldWords`)
  if (!pending && input.stale === undefined && k.feed?.state === 'counted') k.shown = at;
  for (const l of lines) {
    const c = (k.counters[l.id] ??= {});
    const shown = shownAs(c.st, k.feed), counted = shown.state === 'counted';
    const q = quality(shown, { id: LINES.id, name: LINES.name, st: k.feed }, now, {
      ...(l.uw != null ? { walk: [l.walk, l.uw] as [number, number] } : {}), ...(l.ur != null ? { ride: [l.cycle + l.scoot, l.ur] as [number, number] } : {}),
    });
    const e = lineEntity(l, hour, now);
    if (counted && l.row && !pending) { out.push({ ...e, props: { ...e.props, quality: q } }); continue; }
    // counted, with no row for this hour: a line sends none when it counts nobody, and none when it has stopped, so nothing
    // on it is a count; shown as its usual where it has one, and left off the map where it has none
    if (counted && l.uw == null && l.ur == null) continue;
    const name = `${KIND_LABEL[kindOfDay(at)]} ${span(hour[0], hour[1])}`;
    out.push(usualEntity(e, [[`Usual walking, ${name}`, l.uw, l.dw], [`Usual riding, ${name}`, l.ur, l.dr]], counted ? (pending ? { ...noCount(q), why: heldWords(k, at, lines.heldBack) } : noCount(q)) : q, { name: LINES.name, st: k.feed }, now, at));
  }
  return out;
}

/** Judge one hour of the count lines and step every standing in `k`, without making entities: what a replay needs. `rule` is
 *  the rule's (a test of a fixture that keeps a few of an hour's lines judges them as the feed they stand for). */
export function stepLines(input: Omit<CountLinesInput, 'now'> & { k: Kept; stale?: number | null; rule?: Rule; whole?: boolean; now?: number }): LineHour[] & { heldBack?: 'fell' | 'after' } {
  const { hour, k, table, rule = RULE } = input, at = hour[0], lines = lineHours(input), stale = input.stale !== undefined;
  // what the look held: the lines that sent a row for the hour, which only come in (a row answered twice is one line's)
  const held = new Set((input.rows ?? []).map((r) => String(r.countlineid))).size;
  const v = stale ? staleFeed(at, input.stale ?? undefined) : judgeFeed({ ...feedHour(lines, at, input.whole), held }, rule);
  // a later look at the hour that holds fewer lines than the one before it is the portal failing: it fails the poll, until
  // such looks have stood ten minutes, when the look is taken (`lesser`)
  lesser(k, v, input.now, () => `count lines: the hour from ${when(at, input.now)} holds rows from ${held} lines, fewer than when it was last read`, input.whole);
  // an hour whose look was taken after it fell, and the hours after it, are shown as counts only if, as they stand, they
  // qualify against the usual; else every line shows its usual for the hour, and no standing moves (`fell`). What a look
  // holds is lines, each line's row whole or none: a fallen hour shows no line's count short, and is not held to nine tenths
  const says = () => judgeFeed(feedHour(lines, at, true), rule).says;
  const back = fell(k, at, { whole: input.whole, stale, qualifies: () => says() === 'qualifies', fails: () => says() === 'fails' }, () => `count lines: the hour from ${when(at, input.now)} fell after it was first read`);
  if (back.held) return Object.assign(lines, { heldBack: back.held });
  k.feed = step(k.feed, dated(v, back.since), rule);
  // the lines are judged only on an hour the feed has counts for: not while it is stale, nor while it is late still
  if (stale || k.feed.late) return lines;
  for (const l of lines) {
    // a line with no row yet may still send one: judged on its rows, and on none only once the hour is whole
    if (!l.row && !input.whole) continue;
    const c = (k.counters[l.id] ??= {}), hours = lineCount(l, at, usualOf(table, l.id), c.hours);
    c.st = step(c.st, judgeCounter(hours, rule), rule);
    // a line with no row keeps the hours it had, so that its row landing late finds them
    if (l.row) c.hours = hours;
  }
  return lines;
}

/** Every hour archive text (CSV) holds for every line: what it counted walking and riding (cyclists and e-scooters), by hour. */
export const archiveHours = (text: string): ArchiveHours => readText(text, true).hours!;

/**
 * The standings the archive's hours lead to, judged hour by hour as the poll would have judged them: what a server starting
 * without its store takes as its past, so that it knows a fault began before it did. An hour the archive holds no row for at
 * all, the second running, is the feed gone quiet (stale), as the poll finds it; a line alive in the day before an hour and
 * sending no row in it counted nobody.
 */
export function replayLines(hours: ArchiveHours, places: Map<string, LinePlace>, table: Map<string, CountSite> | undefined, from?: Kept, until = Infinity,
  each?: (at: number, k: Kept, input?: Omit<CountLinesInput, 'now'>) => void): Kept {
  const k = from ?? { counters: {} };
  for (const _ of replaySteps(hours, places, table, k, until, each)) { /* every hour in turn */ }
  return k;
}
/** The same, handing the event loop back as it goes (`pause`, from `yielder`): what the server runs. */
export async function replayLinesAsync(hours: ArchiveHours, places: Map<string, LinePlace>, table: Map<string, CountSite> | undefined, until: number, pause: () => Promise<void> | void): Promise<Kept> {
  const k: Kept = { counters: {} };
  for (const _ of replaySteps(hours, places, table, k, until)) await pause();
  return k;
}
function* replaySteps(hours: ArchiveHours, places: Map<string, LinePlace>, table: Map<string, CountSite> | undefined, k: Kept, until: number,
  each?: (at: number, k: Kept, input?: Omit<CountLinesInput, 'now'>) => void): Generator<number> {
  const ts = [...hours.keys()].sort((a, b) => a - b), last = new Map<string, number>();
  if (!ts.length) return;
  let seen = ts[0];
  for (let at = ts[0]; at <= Math.min(ts[ts.length - 1], until); at += HOUR) {
    const m = hours.get(at);
    // the poll judges its newest hour again while one hour is late, and finds the feed quiet when two are
    if (!m) { if (at - seen >= 2 * HOUR) k.feed = step(k.feed, staleFeed(at, seen + HOUR)); each?.(at, k); yield at; continue; }
    seen = at;
    const rows = [...m].map(([id, [walk, ride]]) => ({ countlineid: id, classcounts_pedestrian: walk, classcounts_cyclist: ride }));
    for (const id of m.keys()) last.set(id, at);
    const alive = [...last].filter(([, t]) => at - t < DAY).map(([id, t]) => ({ countlineid: id, last: new Date(t).toISOString() }));
    const input = { rows, alive, places, table, hour: [at, at + HOUR] as [number, number] };
    stepLines({ ...input, k, whole: true });
    each?.(at, k, input);
    yield at;
  }
}

/** The lines' places, read from the archive once a day; `retry`, after a day's read failed, when to ask again. */
let lineDay = { day: '', places: new Map<string, LinePlace>(), retry: 0 };
/** The places kept in the store, as far as they are places: a server restarted while the archive's host is down keeps them. */
function storedPlaces(ctx: Pick<AdapterContext, 'cacheGet'>): Map<string, LinePlace> {
  let v: unknown; try { v = ctx.cacheGet?.('places'); } catch { /* none */ }
  const ok = (e: any): e is [string, LinePlace] => Array.isArray(e) && typeof e[0] === 'string' && e[1] && Number.isFinite(e[1].lat) && Number.isFinite(e[1].lon) && typeof e[1].name === 'string';
  return new Map(Array.isArray(v) ? v.filter(ok) : []);
}
/** The archive's file for a month, as it comes (gzipped): at most 40 MB, about 4.6 MB for a busy month. */
const archiveMonth = (ctx: Pick<AdapterContext, 'buffer'>, m: Date) =>
  ctx.buffer(`${ARCHIVE}/${m.getUTCFullYear()}/${m.getUTCFullYear()}-${String(m.getUTCMonth() + 1).padStart(2, '0')}.csv.gz`, { timeoutMs: 120000, maxBytes: 40e6 });
/**
 * This month's archive file, or last month's early in a month before this one is written: where each line is. With `past`,
 * both months' hours too, for a server starting without its store; then last month must be read, or the past would be
 * judged from the 1st. A month is read a row at a time (`ArchiveRows`), decompressing to at most 150 MB, and yields to the
 * event loop as it goes; one that fails part way adds nothing.
 */
export async function archive(ctx: Pick<AdapterContext, 'buffer'>, now: number, past: boolean, pause = yielder()): Promise<{ places: Map<string, LinePlace>; hours?: ArchiveHours; unread?: string }> {
  const d = local(now), months = [0, 1].map((back) => new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() - back, 1)));
  const all = new ArchiveRows(past); let err: unknown, unread: string | undefined;
  for (const [i, m] of months.entries()) {
    if (!past && all.places.size) break;
    const one = new ArchiveRows(past);
    try { await readCsv(await archiveMonth(ctx, m), one.row, { pause }); } catch (e) {
      err = e; if (past && i === 1) throw e;
      unread = `${m.toISOString().slice(0, 7)} (${String((e as Error)?.message ?? e).slice(0, 120)})`;
      continue;
    }
    all.add(one);
  }
  if (!all.places.size) throw err instanceof Error ? err : new Error('count lines: the archive placed no line');
  return { places: all.linePlaces(), hours: all.hours, ...(unread ? { unread } : {}) };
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
/** The hour that held the same clock time as `t` (the city's) `days` days before: across a change of the clock, 23 or 25
 *  hours a day apart, not 24. */
export function sameHourBefore(t: number, days: number): number {
  const wall = t + cityOffsetMs(t) - days * DAY;
  let u = wall - cityOffsetMs(wall - cityOffsetMs(t));
  if (u + cityOffsetMs(u) !== wall) u = wall - cityOffsetMs(u);
  return u;
}
/** The same clock hour a week, two weeks ... eight weeks before `t`, as an ODSQL condition on `date`. */
export const weeksBefore = (t: number) => Array.from({ length: 8 }, (_, i) => `date = date'${iso(sameHourBefore(t, (i + 1) * 7))}'`).join(' or ');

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
    lat: +lat.toFixed(5), lon: +lon.toFixed(5), t: t + HOUR, expires: now + SHOWN_FOR,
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
/** Casey's feed is never judged by its share (`judgeCasey`): it is down only when nothing new comes, and its words say so. */
export const CASEY_FEED = { id: 'casey-pedestrian-hourly', name: "The City of Casey's street counters", late: 'Each counter shows its usual for the hour until the counts come again.' };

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
export function judgeCasey({ rows, usual, usualHour, hour, from, now, k, table, stale, lastActive, whole }: { rows: any[]; usual?: Map<string, { mean: number; days: number }>; usualHour?: number; hour: number; from: number; now: number; k: Kept; table?: Map<string, CountSite>; stale?: number | null; lastActive?: Map<string, number>;
  /** every row of `hour` is in: the hour looked at again once a newer one has come */
  whole?: boolean }): Entity[] {
  const by = new Map<string, Map<number, any>>(), newest = new Map<string, any>();
  for (const r of rows ?? []) {
    const t = Date.parse(r.date), id = String(r.dev_netid ?? ''); if (!id || !Number.isFinite(t) || !STREETS.includes(r.dev_site)) continue;
    let m = by.get(id); if (!m) by.set(id, (m = new Map())); m.set(t, r);
    if (!newest.has(id) || t > Date.parse(newest.get(id).date)) newest.set(id, r);
  }
  const ids = new Set([...by.keys(), ...[...(table?.keys() ?? [])].filter((x) => x.startsWith('casey-pedestrian-hourly:')).map((x) => x.split(':')[1])]);
  const usualAt = (id: string) => (t: number) => tableUsual(table?.get(`casey-pedestrian-hourly:${id}`), t);
  // the feed steps down only when the portal has nothing new: its channels are never judged together by their share, however
  // many report. Judged so, they stepped down 32 times in 19 weeks, 26 of them between midnight and 7 am, and in every hour
  // that failed a channel had counted nobody: a fault of one channel, which the counter rule finds channel by channel
  // (handoff-quality.md, finding 5 of the review of 8 December, and 5b of the second). What the look held: the hour's rows
  // marked Active with a count; a later look at the hour holding fewer is the portal failing, and fails the poll, until such
  // looks have stood ten minutes (`lesser`).
  const held = [...by.values()].filter((m) => { const r = m.get(hour); return r?.dev_label === 'Active' && r.val_calibrated != null; }).length;
  const v: Verdict = stale !== undefined ? staleFeed(hour, stale ?? undefined) : { at: hour, says: 'holds', held };
  lesser(k, v, now, () => `Casey's counters: the hour from ${when(hour, now)} holds ${held} channels, fewer than when it was last read`, whole);
  // the channels are never judged together, so an hour whose look was taken after it fell shows each channel's rows as they
  // are; its look again, whole, is set aside, for the rows it lost would be judged as the channels gone silent
  fell(k, hour, { whole, stale: stale !== undefined, qualifies: () => true }, () => `Casey's counters: the hour from ${when(hour, now)} fell after it was first read`);
  k.feed = step(k.feed, v);
  // a channel is judged on the hours asked for, the newest included: never on none
  const judging = stale === undefined && !k.feed.late && hour >= from;
  const out: Entity[] = [];
  for (const id of ids) {
    const last = newest.get(id); if (last?.dev_label === 'Deactivated') continue;
    // the hours since its last Active row, where that was before the hour before the hours asked for (about three months at
    // most); one in that hour leaves none quiet before them, and the first of them is the first after a row
    const before = lastActive?.get(id), hours: CounterHour[] = before != null && before < from - HOUR ? quietHours(before, from - HOUR, usualAt(id), from, 24 * 92) : [];
    for (let t = from; t <= hour; t += HOUR) {
      const r = by.get(id)?.get(t);
      hours.push({ at: t, n: r?.dev_label === 'Active' && r.val_calibrated != null ? num(r.val_calibrated) : null, usual: usualAt(id)(t), ...(t === from && !hours.length && before !== from - HOUR ? { open: true } : {}) });
    }
    const c = (k.counters[id] ??= {});
    // a channel's rows land up to half an hour apart: one with no row yet for the hour is judged on it once the hour is whole
    if (judging && (whole || by.get(id)?.has(hour))) c.st = step(c.st, judgeCounter(hours));
    const shown = shownAs(c.st, k.feed), site = table?.get(`casey-pedestrian-hourly:${id}`);
    // a counted channel shows its newest row marked Active from the last three hours, as it always has
    const fresh = [...(by.get(id)?.values() ?? [])].filter((r) => r.dev_label === 'Active' && r.val_calibrated != null && now - Date.parse(r.date) <= 3 * HOUR).sort((a, b) => Date.parse(b.date) - Date.parse(a.date))[0];
    const feed = { id: CASEY_FEED.id, name: CASEY_FEED.name, st: k.feed };
    if (shown.state === 'counted' && fresh) {
      const t = Date.parse(fresh.date), e = caseyEntity(fresh, t, now, usual, usualHour ?? hour); if (!e) continue;
      out.push({ ...e, props: { ...e.props, quality: quality(shown, feed, now, { walk: [num(fresh.val_calibrated), tableUsual(site, t) ?? null] }) } });
      continue;
    }
    const tu = usualAt(id)(hour);
    // counted, with no row for this hour: no count for it, as the other counters say, so its usual where it has one; off the
    // map otherwise
    if (shown.state === 'counted' && tu == null) continue;
    const ref = last ?? (site ? { dev_netid: id, devicename: site.name.split(', ').slice(1).join(', ').split(':')[0], dev_site: site.name.split(', ')[0], loc_lat: site.lat, loc_lng: site.lon } : undefined);
    const e = ref && caseyEntity(ref, hour, now); if (!e) continue;
    const q = quality(shown, feed, now, { walk: [null, tu ?? null] });
    out.push(usualEntity(e, [[`Usual, ${KIND_LABEL[kindOfDay(hour)]} ${span(hour, hour + HOUR)}`, tu, tableDays(site, hour)]], shown.state === 'counted' ? noCount(q) : q, { name: CASEY_FEED.name, st: k.feed }, now, hour));
  }
  return out;
}

let caseyBase = { hour: 0, usual: new Map<string, { mean: number; days: number }>() };
let caseyLast = { day: '', last: new Map<string, number>() };
/** Each street channel's newest row marked Active, from the portal's whole window: since when a silent channel has been. */
export const caseyLastActive = (rows: any[]) => new Map((rows ?? []).map((r) => [String(r.dev_netid), Date.parse(r.last)] as [string, number]).filter(([, t]) => Number.isFinite(t)));

/**
 * One poll of the count lines at `now`: the newest hour from the API, judged; the lines' places from the archive once a day; and,
 * for a server starting without its store, the past from the archive, replayed (tools/movement/quality_cold.ts measures this
 * under production's heap).
 */
export async function pollLines(ctx: AdapterContext, now: number, rule: Rule = RULE): Promise<void> {
  const today = cityDate(now), table = countsTable();
  let k = kept(ctx);
  // the portal answers max() over this dataset once per row, so the newest hour is asked for by order
  // a row dated in the future is none yet: the newest hour asked for is one that has ended
  const top = await ctx.json(q(`${TAC}/records`, { select: 'datetime', where: `datetime <= date'${iso(now - HOUR)}'`, order_by: 'datetime desc', limit: '1' }), { timeoutMs: 30000 });
  // a body without a list is a failed request; an empty list, from a dataset that holds years of hours, is the API failing:
  // a failed poll, until it has answered empty for ten minutes (`emptyAnswer`)
  if (!Array.isArray(top?.results)) throw new Error('count lines: the API answered with no list');
  const newest = Date.parse(top.results[0]?.datetime);
  // a newest hour older than one already read is the API failing (`wentBack`): nothing is taken from it, and the newest hour
  // read stands for the API's newest
  const older = wentBack(k, newest + HOUR), last = older ? k.newest! : newest + HOUR;
  if (Number.isFinite(newest) && !older) k.newest = newest + HOUR;
  // the poll fails, saying what the API gave, while the lines a visitor has would stand until the next (`failsBack`)
  if (older && failsBack(now, last)) throw new Error(`count lines: the API's newest hour is the hour from ${when(newest, now)}, older than the hour from ${when(last - HOUR, now)} read before`);
  // the lines come about an hour and a quarter after their hour ends; three hours after it the feed has gone quiet. An older
  // newest hour that has failed the polls so long is the API with nothing newer than the newest hour read
  const due = Math.floor((now - 78 * MIN) / HOUR) * HOUR - HOUR, behind = older || (Number.isFinite(last) && now - last > 3 * HOUR);
  const cold = !k.feed;
  if (!lineDay.places.size) lineDay.places = storedPlaces(ctx);
  if (cold || !lineDay.places.size || (lineDay.day !== today && now >= lineDay.retry)) {
    const pause = yielder();
    let a: Awaited<ReturnType<typeof archive>> | undefined;
    try { a = await archive(ctx, now, cold, pause); } catch (e) {
      // the places it had serve while the archive's host is down, and it is asked again in an hour
      if (cold || !lineDay.places.size) throw e;
      lineDay.retry = now + HOUR;
      ctx.log?.(`archive unread, the lines' places kept from ${lineDay.day || 'the store'}: ${String((e as Error)?.message ?? e).slice(0, 160)}`);
    }
    if (a) {
      // a line the archive no longer places (silent since before the month it reads) keeps the place it had
      lineDay = { day: today, places: new Map([...lineDay.places, ...a.places]), retry: 0 };
      try { ctx.cacheSet?.('places', [...lineDay.places], 30 * DAY); } catch { /* optional */ }
      // a server starting without its store reads its past from the archive, so that it knows when a fault began
      // kept at once: a request that fails after it does not cost the replay again
      // this month's file unread, the past is last month's alone: a fault that began this month is dated from now
      if (a.unread) ctx.log?.(`archive: this month's file unread, ${a.unread}; ${cold ? "the past replayed from last month alone, so a fault that began this month is dated from this start" : "the lines placed from last month's"}`);
      if (cold) {
        Object.assign(k, await replayLinesAsync(a.hours!, a.places, table, (Number.isFinite(newest) ? newest : due) - HOUR, pause));
        // the API answering empty, the archive's newest hour is when the newest count came, for the words and the entities' time
        if (k.newest == null) { let m = -Infinity; for (const t of a.hours!.keys()) if (t > m && t < now) m = t; if (m > -Infinity) k.newest = m + HOUR; }
        keep(ctx, k);
      }
    }
  }
  if (!lineDay.places.size) throw new Error('count lines: the archive placed no line');
  let list: Entity[] | undefined, what = 'count lines: the newest hour';
  if (Number.isFinite(newest) && !behind) {
    const at = newest;
    // the hour judged before, while it was the newest, is judged again, whole, once a newer hour has come: its rows may have
    // come in after it was last seen (a feed catching up publishes an hour's first rows, then the next hour's). Within a day:
    // the lines alive are asked for the newest hour, and an hour older, a server or the API away that long, is past closing
    const again = k.feed?.was && k.feed.at != null && k.feed.at < at && k.feed.at >= at - DAY ? k.feed.at : undefined;
    const hourRows = (t: number) => ctx.json(q(`${TAC}/exports/json`, { select: 'countlineid,countlinename,datetime,classcounts_pedestrian,classcounts_cyclist,classcounts_escooter', where: `datetime = date'${iso(t)}'` }), { timeoutMs: 60000 });
    // the lines alive, asked over the week before; for a feed that was only late, from a day before its newest count too, so
    // that the lines counting when it went quiet, and still to come, are known however long it was away (forty days at most)
    const quiet = k.feed?.late && k.feed.reason?.code === 'stale' ? k.feed.reason.since : undefined;
    const aliveFrom = Math.min(at - 8 * DAY, quiet != null ? Math.max(quiet - DAY, at - 40 * DAY) : Infinity);
    const [rows, alive, before] = await Promise.all([
      hourRows(at),
      ctx.json(q(`${TAC}/exports/json`, { select: 'countlineid,max(datetime) as last', where: `datetime >= date'${iso(aliveFrom)}' and datetime < date'${iso(at)}'`, group_by: 'countlineid' }), { timeoutMs: 60000 }),
      again != null ? hourRows(again) : undefined,
    ]);
    if (!Array.isArray(rows) || !Array.isArray(alive)) throw new Error('count lines: the API answered with no list');
    const asked = `the list of lines that counted since ${when(aliveFrom, now)}`;
    what = rows.length ? `count lines: ${asked}` : `count lines: the hour from ${when(at, now)}`;
    // each line's newest row the store holds from the days asked over
    const held = new Map<string, number>();
    for (const [id, c] of Object.entries(k.counters)) for (const h of c.hours ?? []) if (h.n != null && h.at >= aliveFrom && h.at < at && h.at > (held.get(id) ?? -Infinity)) held.set(id, h.at);
    // the hour the API has just named its newest, answered with no rows, is taken as the API answering empty; so is no line
    // alive in the days asked over, where the store holds a line's row from them
    if (rows.length && (alive.length > 0 || !held.size)) {
      // a line left out of the lines alive whose row the store holds from those days is the API answering short: a failed
      // poll, the list as it was, until it has left that line out for ten minutes (when it first did is kept in the store, so
      // that a restart does not begin them again). Then it is that line's absence, the answer is taken, and the line is taken
      // as last counting in its newest row the store holds: the others keep their counts
      const named = new Set(alive.map((a) => String(a.countlineid))), left = alive.length ? [...held.keys()].filter((id) => !named.has(id)) : [];
      const marks = Object.fromEntries(left.map((id) => [id, k.left?.[id] ?? now]));
      if (left.length) k.left = marks; else delete k.left;
      const early = left.filter((id) => now - marks[id] < EMPTY_FOR);
      if (early.length) {
        keep(ctx, k);
        const mins = Math.round((now - Math.min(...early.map((id) => marks[id]))) / MIN);
        throw new Error(`count lines: ${asked} leaves out ${early.length} line${early.length === 1 ? '' : 's'} that did${mins ? `, as it has for ${mins} minute${mins === 1 ? '' : 's'}` : ''}`);
      }
      const all = left.length ? [...alive, ...left.map((id) => ({ countlineid: id, last: new Date(held.get(id)!).toISOString() }))] : alive;
      // a look again that holds fewer lines than the one before is set aside (unless such looks at the hour, as the hour
      // shown, have stood ten minutes): nothing is judged from it, and it shows nothing. One that answers no rows at all is not
      // judged: it is the API failing to answer the hour, not the hour falling (on 9 December at 3:29 am the hour from 1 am
      // answered none, between answers of 101 rows at 2:59 and at 3:44). An hour whose every row is withdrawn for good goes
      // unmarked
      if (again != null && !(Array.isArray(before) && !before.length)) {
        try { stepLines({ rows: before, alive: all, places: lineDay.places, table, hour: [again, again + HOUR], k, rule, whole: true, now }); } catch (e) { if (!(e instanceof Unsound)) throw e; }
      }
      try { list = judgeLines({ rows, alive: all, places: lineDay.places, table, hour: [at, at + HOUR], now, k, rule }); } catch (e) { if (e instanceof Unsound) lesserFailed(ctx, now); throw e; }
      delete k.empty;
    }
  }
  if (!list) {
    // nothing new: the newest hour three hours old or older than one read, or the API answering empty for ten minutes (until
    // then the poll fails here)
    if (behind) delete k.empty; else k = emptyAnswer(ctx, now, what);
    list = judgeLines({ rows: [], alive: [], places: lineDay.places, table, hour: [due, due + HOUR], now, k, rule, stale: (behind ? last : k.newest) ?? null });
  }
  ctx.note?.(feedNote(k.feed, now, LINES));
  keep(ctx, k);
  ctx.setEntities(list);
}

export default defineAdapter([
  {
    /**
     * About two hundred count lines in the City of Melbourne, each counting people walking, cycling and on e-scooters (and
     * vehicles, not read here) by the hour, an hour or so behind. Positions from the dataset's monthly archive, once a day;
     * the usual from the counts table. Each line and the feed as a whole are judged every hour (`judgeLines`).
     */
    id: 'com-transport-activity-counts', intervalMs: 15 * MIN, staleAfterMs: 4 * HOUR,
    poll: (ctx) => pollLines(ctx, Date.now()),
  },
  {
    /**
     * The City of Casey's pedestrian counters on Berwick Village's, Narre Warren Village's and Cranbourne's high streets, by
     * the hour. The portal keeps a rolling window of about four months; the usual shown is the same weekday's hour over eight
     * weeks, the usual the counters are judged by and fall back to is the counts table's.
     */
    id: 'casey-pedestrian-hourly', intervalMs: 15 * MIN, staleAfterMs: 4 * HOUR,
    async poll(ctx) {
      const now = Date.now(), from = Math.floor((now - 2 * DAY) / HOUR) * HOUR, today = cityDate(now), due = Math.floor(now / HOUR) * HOUR - 2 * HOUR;
      let k = kept(ctx);
      const rows: any[] = await ctx.json(q(`${CASEY}/exports/json`, {
        select: 'date,dev_site,devicename,location_desc,dev_netid,dev_label,val_calibrated,loc_lat,loc_lng', where: `${streets} and date >= date'${iso(from)}'`,
      }), { timeoutMs: 30000 });
      // a body that is not a list is a failed request; an empty list, from a portal that keeps every channel's last four months,
      // is the portal failing: a failed poll, until it has answered empty for ten minutes (`emptyAnswer`)
      if (!Array.isArray(rows)) throw new Error("Casey's counters: the portal answered with no list");
      // a row of an hour that has not ended is none yet, as the count lines ask for none: its count is part of the hour's, and
      // the counters' list stands from the end of the newest hour read (`failsBack`)
      for (let i = rows.length - 1; i >= 0; i--) if (!(Date.parse(rows[i].date) + HOUR <= now)) rows.splice(i, 1);
      if (caseyLast.day !== today) {
        try {
          const last = await ctx.json(q(`${CASEY}/exports/json`, { select: 'dev_netid,max(date) as last', where: `dev_label = 'Active' and ${streets}`, group_by: 'dev_netid' }), { timeoutMs: 30000 });
          // every channel has a row marked Active in the portal's window: an empty answer, or none, is asked again next poll
          if (Array.isArray(last) && last.length) caseyLast = { day: today, last: caseyLastActive(last) };
        } catch { /* without it a channel silent for days says "since at least" the hours asked for */ }
      }
      let list: Entity[];
      // a server that has never seen a count: when the newest Active row of an hour that has ended came, from the channels'
      const seed = () => { const ended = [...caseyLast.last.values()].filter((t) => t + HOUR <= now); if (k.newest == null && ended.length) k.newest = Math.max(...ended) + HOUR; };
      const active = rows.filter((r) => r.dev_label === 'Active').map((r) => Date.parse(r.date)).filter(Number.isFinite);
      // the channels come an hour or two after their hour; the newest hour any Active channel has sent is the one judged
      const newest = active.length ? Math.max(...active) : NaN;
      // a newest hour older than one already read is the portal failing (`wentBack`): nothing is taken from it, and the newest
      // hour read stands for the portal's newest. The poll fails, saying what the portal gave, while the counters a visitor has
      // would stand until the next (`failsBack`)
      const older = wentBack(k, newest + HOUR), last = older ? k.newest! : newest + HOUR;
      if (older && failsBack(now, last)) throw new Error(`Casey's counters: the portal's newest hour is the hour from ${when(newest, now)}, older than the hour from ${when(last - HOUR, now)} read before`);
      if (!rows.length) {
        // nothing in two days: the portal answering empty for ten minutes (until then the poll fails here)
        k = emptyAnswer(ctx, now, "Casey's counters: the two days asked for");
        seed();
        list = judgeCasey({ rows: [], usual: caseyBase.usual, usualHour: caseyBase.hour, hour: due, from, now, k, table: countsTable(), lastActive: caseyLast.last, stale: k.newest ?? null });
      } else {
        delete k.empty;
        // no hour newer than four hours, or an older newest hour that has failed the polls so long: the portal has nothing newer
        // than the newest hour read (`last`, which past `older` is the portal's newest, and which dates the feed below)
        const stale = older || !Number.isFinite(last) || now - last > 4 * HOUR, hour = stale ? due : newest;
        if (Number.isFinite(newest) && !older) k.newest = newest + HOUR;
        if (!stale && caseyBase.hour !== hour) {
          const base = await ctx.json(q(`${CASEY}/exports/json`, {
            select: 'dev_netid,avg(val_calibrated) as n,count(*) as days', where: `dev_label = 'Active' and ${streets} and (${weeksBefore(hour)})`, group_by: 'dev_netid',
          }), { timeoutMs: 30000 });
          caseyBase = { hour, usual: caseyUsual(base) };
        }
        // a server that has never seen a count, the portal holding none marked Active
        seed();
        // the hour judged before, judged again whole once a newer one has come (the portal's rows are all in hand), where it lies
        // in the hours asked for: one older, a server or the portal away two days, has no rows here to judge
        if (!stale && k.feed?.was && k.feed.at != null && k.feed.at < hour && k.feed.at >= from) {
          const again = k.feed.at;
          // one that holds fewer channels than the look before is set aside (unless such looks at the hour, as the hour shown,
          // have stood ten minutes): nothing is judged from it, and it shows nothing
          try {
            judgeCasey({ rows: rows.filter((r) => Date.parse(r.date) <= again), usual: caseyBase.usual, usualHour: caseyBase.hour, hour: again, from, now, k, table: countsTable(), lastActive: caseyLast.last, whole: true });
          } catch (e) { if (!(e instanceof Unsound)) throw e; }
        }
        try {
          list = judgeCasey({
            rows: stale ? rows.filter((r) => Date.parse(r.date) <= hour) : rows, usual: caseyBase.usual, usualHour: caseyBase.hour, hour, from, now, k, table: countsTable(), lastActive: caseyLast.last,
            ...(stale ? { stale: Number.isFinite(last) ? last : k.newest ?? null } : {}),
          });
        } catch (e) { if (e instanceof Unsound) lesserFailed(ctx, now); throw e; }
      }
      ctx.note?.(feedNote(k.feed, now, CASEY_FEED.late));
      keep(ctx, k);
      ctx.setEntities(list);
    },
  },
], 'melbourne');
