/** Replays the archives through the adapters' own judgement (workstream Q of docs/ACTIVE_TRAVEL_PLAN.md), says when each feed
 *  and how many counters stepped down and up, checks what Q was asked to show, and with --write cuts the test fixtures:
 *
 *    CITY=melbourne npx tsx tools/movement/quality_replay.ts .geo/melbourne/counts/dl/tac \
 *      .geo/melbourne/counts/dl/q/com-pedestrian-hourly-all.csv .geo/melbourne/counts/dl/com-pedestrian-sensor-locations.json [--write]
 *
 *  The first argument is a folder of the City of Melbourne's count lines' monthly archive files (YYYY-MM.csv.gz); the second
 *  the City's hourly pedestrian counts (com-pedestrian-hourly as CSV); the third its sensor list (JSON). The usual is the
 *  counts table's (shared/movement/melbourne/counts.json). Prints a line marked FAIL for anything that does not hold, and
 *  exits 1 if any does. The archives are read as data and nothing in them is run. */
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { csv, HERE } from '../../server/src/core/adapter.ts';
import { ArchiveRows, feedHour, lineHours, replayLines, type LinePlace } from '../../server/src/adapters/roads/melbourne-counts.ts';
import { CsvRows } from '../../server/src/adapters/roads/_csvrows.ts';
import { countsTable } from '../../server/src/adapters/roads/_quality.ts';
import { RULE, standingWords, when, type Quality } from '../../shared/movement/quality.ts';

const HOUR = 3600e3, DAY = 24 * HOUR;
const args = process.argv.slice(2), write = args.includes('--write'), [dir, pedCsv, pedLocations] = args.filter((a) => !a.startsWith('--'));
if (!HERE.has('melbourne')) { console.error('run with CITY=melbourne: the lines are placed inside the city on the map'); process.exit(2); }
if (!dir) { console.error('usage: npx tsx tools/movement/quality_replay.ts <archive folder> [<pedestrian hourly csv> <sensor list json>] [--write]'); process.exit(2); }
const FX = new URL('../../tests/fixtures/melbourne/', import.meta.url);
let failed = false;
const check = (ok: boolean, what: string) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) failed = true; };
const day = (t: number) => when(t);

// ---- the count lines ----------------------------------------------------------------------------------------------------

const files = readdirSync(dir).filter((f) => /^\d{4}-\d{2}\.csv\.gz$/.test(f)).sort();
const FALL = Date.parse('2026-11-18T14:00:00+11:00'), STUCK = { line: '58256', from: Date.parse('2026-10-10T14:00:00+11:00') };
const places = new Map<string, LinePlace>(), hours = new Map<number, Map<string, [number, number]>>();
/** the rows the fixtures are cut from: every line through the five hours around the fall, and line 58256 one evening */
const fallRows: Record<string, string>[] = [], stuckRows: Record<string, string>[] = [];
for (const f of files) {
  // a row at a time, as the server reads it; only the rows the fixtures are cut from are kept as rows
  const a = new ArchiveRows(true);
  const r = new CsvRows((fl, col) => {
    a.row(fl, col);
    const t = Date.parse(fl[col.get('datetime')!]), id = fl[col.get('CountLineId')!];
    const fall = t >= FALL - 3 * HOUR && t < FALL + 2 * HOUR, stuck = id === STUCK.line && t >= STUCK.from && t < STUCK.from + 9 * HOUR;
    if (fall || stuck) { const o = Object.fromEntries([...col].map(([k, i]) => [k, fl[i] ?? ''])); if (fall) fallRows.push(o); if (stuck) stuckRows.push(o); }
  });
  r.push(gunzipSync(readFileSync(join(dir, f))).toString('utf8')); r.end();
  for (const [id, p] of a.linePlaces()) places.set(id, p);
  for (const [t, m] of a.hours!) hours.set(t, m);
}
const table = countsTable(), ts = [...hours.keys()].sort((a, b) => a - b);
console.log(`count lines: ${files.length} months, ${hours.size} hours, ${places.size} lines placed; ${day(ts[0])} to ${day(ts[ts.length - 1])}`);

/** One replay from `from` (fresh, as a server starting without its store would have been on that day) to `until`. */
function run(from: number, until = Infinity) {
  const part = new Map([...hours].filter(([t]) => t >= from && t <= until));
  const feed: { at: number; state: Quality; since?: number; run: number; share?: number; counted?: number; usual?: number; n?: number }[] = [];
  const downs: Record<string, number> = {}, ups = { n: 0 };
  const prev = new Map<string, Quality>();
  const k = replayLines(part, places, table, undefined, until, (at, k, input) => {
    const f = input ? feedHour(lineHours(input), at, true) : undefined;
    feed.push({ at, state: k.feed!.state, since: k.feed!.since, run: k.feed!.run, ...(f ? { share: f.usual ? f.counted / f.usual : undefined, counted: f.counted, usual: f.usual, n: f.n } : {}) });
    if (at >= FALL) return;
    for (const [id, c] of Object.entries(k.counters)) {
      const s = c.st?.state ?? 'counted', was = prev.get(id) ?? 'counted';
      if (s !== 'counted' && was === 'counted') downs[c.st!.reason!.code] = (downs[c.st!.reason!.code] ?? 0) + 1;
      if (s === 'counted' && was !== 'counted') ups.n++;
      prev.set(id, s);
    }
  });
  return { feed, downs, ups, k };
}
const changes = (feed: ReturnType<typeof run>['feed']) => feed.filter((h, i) => i === 0 || h.state !== feed[i - 1].state);

// the whole archive, from its first hour
const all = run(ts[0]);
console.log('the feed, every step:');
for (const h of changes(all.feed)) console.log(`  ${day(h.at)}: ${h.state}${h.since != null && h.state !== 'counted' ? ` since ${day(h.since)}` : ''}${h.share != null ? ` (that hour ${h.share.toFixed(3)})` : ''}`);
const years = [...hours.values()].reduce((n, m) => n + m.size, 0) / 8760;
console.log(`each line before the fall: ${Object.entries(all.downs).map(([k, v]) => `${v} ${k}`).join(', ')} step-downs, ${all.ups.n} step-ups, over about ${years.toFixed(0)} line-years of rows`);

// October to December 2026, as Q was asked
const oct = run(Date.parse('2026-10-01T00:00:00+10:00'));
const first = oct.feed.find((h) => h.state !== 'counted');
check(first?.at === FALL && first.since === FALL, `October to December 2026: the feed first steps down on the hour from 2 pm on 18 November (${first ? day(first.at) : 'never'}), judged at the first poll after it`);
check(oct.feed.filter((h) => h.at >= FALL).every((h) => h.state !== 'counted' && h.since === FALL), `and has not stepped up since, to ${day(oct.feed[oct.feed.length - 1].at)}; it is ${oct.feed[oct.feed.length - 1].state} since ${day(FALL)}`);
check(oct.feed.filter((h) => h.at < FALL).every((h) => h.state === 'counted'), 'and before the fall it never stepped down');

// the 33 hours of February with no row from any line, and the first whole hour after them with lines enough to judge (the
// first, 8 am on the 23rd, holds four: too few to tell, which keeps a late feed late since the third review's finding 3)
const gapFrom = Date.parse('2026-02-21T23:00:00+11:00'), gapTo = gapFrom + 33 * HOUR;
const feb = run(Date.parse('2026-02-20T00:00:00+11:00'), Date.parse('2026-02-25T00:00:00+11:00'));
const down = feb.feed.find((h) => h.state !== 'counted'), up = feb.feed.find((h) => h.at > (down?.at ?? Infinity) && h.state === 'counted');
const after = feb.feed.filter((h) => h.at >= gapTo && h.share != null), judged = after.find((h) => (h.n ?? 0) >= RULE.feedCounters && (h.usual ?? 0) >= RULE.feedUsual);
check(down?.at === gapFrom + HOUR && down.since === gapFrom && down.state === 'missing', `February 2026: the feed is missing at the second hour with no row, as the poll would find it, since the first, ${down?.since != null ? day(down.since) : 'never'}`);
check(!!up && up.at === judged?.at && judged.share! >= RULE.up, `and, having been only late, counted again on the first whole hour after with lines enough to judge, ${up ? day(up.at) : 'never'} (${after.slice(0, 3).map((h) => `${h.n} lines at ${h.share!.toFixed(2)}`).join(', ')})`);
console.log(`the Sources panel after the newest hour: "${standingWords(oct.k.feed, ts[ts.length - 1] + 2 * HOUR)}"`);
const lines = Object.values(oct.k.counters).map((c) => c.st?.state ?? 'counted');
console.log(`the lines then: ${lines.filter((s) => s === 'counted').length} counted on their own, ${lines.filter((s) => s !== 'counted').length} down on their own; all shown as their usual while the feed is down`);

// ---- the pedestrian counters --------------------------------------------------------------------------------------------

const SILENT = { sensor: 56, from: '2026-07-10T14:00:00+10:00', to: '2026-07-12T04:00:00+10:00' };
let ped: { sensors: Record<string, (number | null)[]>; from: number } | undefined;
if (pedCsv && pedLocations) {
  const from = Date.parse(SILENT.from), to = Date.parse(SILENT.to), n = (to - from) / HOUR;
  const list = (JSON.parse(readFileSync(pedLocations, 'utf8')).results ?? JSON.parse(readFileSync(pedLocations, 'utf8'))) as any[];
  const active = new Set(list.filter((l) => l.status === 'A' && table.has(`com-pedestrian-hourly:${l.location_id}`)).map((l) => +l.location_id));
  const sensors: Record<string, (number | null)[]> = {};
  const local = (d: string, h: number) => Date.parse(`${d}T${String(h).padStart(2, '0')}:00:00+10:00`); // July: standard time throughout
  for (const r of csv(readFileSync(pedCsv, 'utf8').replace(/^﻿/, ''))) {
    const id = +r.location_id; if (!active.has(id) || !/^2026-07-1[012]$/.test(r.sensing_date)) continue;
    const t = local(r.sensing_date, +r.hourday), i = (t - from) / HOUR; if (i < 0 || i >= n) continue;
    (sensors[id] ??= Array(n).fill(null))[i] = +r.pedestriancount;
  }
  ped = { sensors, from };
  const s = sensors[SILENT.sensor], quiet = s.map((v, i) => (v == null ? i : -1)).filter((i) => i >= 0);
  console.log(`pedestrian counter ${SILENT.sensor}: nothing from ${day(from + quiet[0] * HOUR)} to ${day(from + quiet[quiet.length - 1] * HOUR)} (${quiet.length} hours); ${Object.keys(sensors).length} counters in the cut`);
}

if (write) {
  const round = (v: number) => Math.round(v * 10) / 10;
  const series = (feed: ReturnType<typeof run>['feed'], from: number, to: number) => {
    const by = new Map(feed.map((h) => [h.at, h]));
    const out: ([number, number] | null)[] = [];
    for (let t = from; t <= to; t += HOUR) { const h = by.get(t); out.push(h?.usual != null ? [round(h.counted!), round(h.usual)] : null); }
    return { from: new Date(from).toISOString(), hours: out };
  };
  writeFileSync(new URL('count-lines-feed.json', FX), JSON.stringify({
    fall: series(oct.feed, Date.parse('2026-10-01T00:00:00+10:00'), ts[ts.length - 1]),
    gap: series(feb.feed, Date.parse('2026-02-20T00:00:00+11:00'), Date.parse('2026-02-25T00:00:00+11:00') - HOUR),
  }) + '\n');
  // the rows of every line through the five hours around the fall, as the archive writes them, and where each line is
  const keep = ['CountLineId', 'datetime', 'CountLineName', 'pedestrian', 'cyclist', 'escooter'];
  const cut = fallRows;
  const q = (v: string) => (/[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v);
  writeFileSync(new URL('count-lines-fall.csv', FX), [keep.join(','), ...cut.map((r) => keep.map((k) => q(r[k] ?? '')).join(','))].join('\n') + '\n');
  const ids = new Set(cut.map((r) => String(r.CountLineId)));
  writeFileSync(new URL('count-lines-places.json', FX), JSON.stringify(Object.fromEntries([...places].filter(([id]) => ids.has(id)).map(([id, p]) => [id, [+p.lat.toFixed(6), +p.lon.toFixed(6), p.name]]))) + '\n');
  // line 58256 through the evening it counted 44 five hours running
  const stuck = stuckRows.sort((a, b) => Date.parse(a.datetime) - Date.parse(b.datetime)).map((r) => keep.map((k) => q(r[k] ?? '')).join(','));
  writeFileSync(new URL('count-line-58256-stuck.csv', FX), [keep.join(','), ...stuck].join('\n') + '\n');
  if (ped && pedLocations) {
    const raw = JSON.parse(readFileSync(pedLocations, 'utf8')), list = (raw.results ?? raw) as any[];
    const fields = ['location_id', 'sensor_description', 'sensor_name', 'location_type', 'status', 'direction_1', 'direction_2', 'latitude', 'longitude'];
    writeFileSync(new URL('com-pedestrian-silent-56.json', FX), JSON.stringify({
      from: new Date(ped.from).toISOString(), sensors: ped.sensors,
      locations: list.filter((l) => ped!.sensors[l.location_id]).map((l) => Object.fromEntries(fields.map((f) => [f, l[f]]))),
    }) + '\n');
  }
  console.log('wrote count-lines-feed.json, count-lines-fall.csv, count-lines-places.json, count-line-58256-stuck.csv' + (ped ? ', com-pedestrian-silent-56.json' : '') + ' in tests/fixtures/melbourne');
}
process.exit(failed ? 1 : 0);
