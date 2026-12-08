/** Runs one poll of the count lines (`pollLines` in server/src/adapters/roads/melbourne-counts.ts) on local copies of the
 *  archive, as production would at `now`, and reports the peak heap the poll added, how long it took, and the longest time the
 *  event loop was blocked. No network: the archive's files are read from a folder, and the API's answers are cut from them.
 *  Workstream Q's review, findings 1 and 3. Run it under production's heap:
 *
 *    NODE_OPTIONS='--max-old-space-size=640 --expose-gc' CITY=melbourne npx tsx tools/movement/quality_cold.ts \
 *      .geo/melbourne/counts/dl/tac <scenario>
 *
 *  Scenarios: `cold-dec` (no store, 3:30 am on 7 December 2026, as the archive's newest hour is judged: December so far and November), `cold-oct` (no store, 11 pm on
 *  31 October 2026: October and September, the two largest months), `daily-oct` (a store, the first poll of 31 October: the
 *  lines' places from October alone). Prints one line of JSON. The archives are read as data and nothing in them is run. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { monitorEventLoopDelay } from 'node:perf_hooks';
import { HERE, type AdapterContext } from '../../server/src/core/adapter.ts';
import { CsvRows } from '../../server/src/adapters/roads/_csvrows.ts';
import { pollLines } from '../../server/src/adapters/roads/melbourne-counts.ts';
import { gunzipSync } from 'node:zlib';

const HOUR = 3600e3, DAY = 24 * HOUR;
const [dir, scenario] = process.argv.slice(2);
if (!HERE.has('melbourne')) { console.error('run with CITY=melbourne'); process.exit(2); }
const S: Record<string, { now: string; months: string[]; store: boolean }> = {
  'cold-dec': { now: '2026-12-07T03:30:00+11:00', months: ['2026-12', '2026-11'], store: false },
  'cold-oct': { now: '2026-10-31T23:12:00+11:00', months: ['2026-10', '2026-09'], store: false },
  'daily-oct': { now: '2026-10-31T23:12:00+11:00', months: ['2026-10'], store: true },
};
const sc = S[scenario]; if (!dir || !sc) { console.error(`usage: quality_cold.ts <archive folder> ${Object.keys(S).join('|')}`); process.exit(2); }
const now = Date.parse(sc.now);

// The API's answers, cut from the archive before anything is measured: the newest hour, its rows, and each line's newest
// hour in the eight days before it. Only these few hundred rows are kept. Each line's two newest hours are kept, so that a
// line with a row in the newest hour is answered with its hour before it, as the API's `datetime <` the newest hour does.
let newest = 0;
const byHour = new Map<number, any[]>(), last = new Map<string, [number, number]>();
for (const m of sc.months) {
  const r = new CsvRows((f, col) => {
    const t = Date.parse(f[col.get('datetime')!]); if (!(t <= now - 78 * 60e3 - HOUR)) return;
    newest = Math.max(newest, t);
    if (t >= now - 3 * HOUR - 8 * DAY) {
      const id = f[col.get('CountLineId')!], [a, b] = last.get(id) ?? [0, 0];
      last.set(id, t > a ? [t, a] : t < a && t > b ? [a, t] : [a, b]);
    }
    if (t >= now - 4 * HOUR) {
      let l = byHour.get(t); if (!l) byHour.set(t, (l = []));
      l.push({ countlineid: +f[col.get('CountLineId')!], countlinename: f[col.get('CountLineName')!], datetime: new Date(t).toISOString(), classcounts_pedestrian: +f[col.get('pedestrian')!] || null, classcounts_cyclist: +f[col.get('cyclist')!] || null, classcounts_escooter: +f[col.get('escooter')!] || null });
    }
  });
  r.push(gunzipSync(readFileSync(join(dir, `${m}.csv.gz`))).toString('utf8')); r.end();
}
const rows = byHour.get(newest) ?? [];
const alive = [...last].map(([id, [a, b]]) => [id, a < newest ? a : b] as const)
  .filter(([, t]) => t >= newest - 8 * DAY && t < newest).map(([id, t]) => ({ countlineid: +id, last: new Date(t).toISOString() }));

const store = new Map<string, unknown>();
if (sc.store) store.set('quality', { feed: { state: 'counted', run: 0, at: newest - HOUR }, counters: {} });
let set = 0, note: string | undefined, downloaded = 0;
const ctx = {
  json: async (url: string) => (url.includes('order_by=datetime') ? { results: [{ datetime: new Date(newest).toISOString() }] } : url.includes('group_by=countlineid') ? alive : rows),
  buffer: async (url: string) => { const m = /(\d{4}-\d{2})\.csv\.gz$/.exec(url)![1], b = readFileSync(join(dir, `${m}.csv.gz`)); downloaded += b.length; return b; },
  setEntities: (l: unknown[]) => { set = l.length; }, log: () => {},
  cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))), note: (t?: string) => { note = t; },
} as unknown as AdapterContext;

(globalThis as any).gc?.(); (globalThis as any).gc?.();
const base = process.memoryUsage().heapUsed;
let peak = base;
const sample = setInterval(() => { peak = Math.max(peak, process.memoryUsage().heapUsed); }, 2);
const loop = monitorEventLoopDelay({ resolution: 5 }); loop.enable();
const t0 = performance.now();
await pollLines(ctx, now);
const ms = performance.now() - t0;
loop.disable(); clearInterval(sample); peak = Math.max(peak, process.memoryUsage().heapUsed);
const k = store.get('quality') as any;
console.log(JSON.stringify({
  scenario, now: sc.now, heapLimitMB: Math.round(((await import('node:v8')).getHeapStatistics().heap_size_limit) / 1e6),
  baseHeapMB: Math.round(base / 1e6), peakAddedMB: Math.round((peak - base) / 1e6), ms: Math.round(ms), longestBlockMs: Math.round(loop.max / 1e6),
  downloadedMB: +(downloaded / 1e6).toFixed(1), entities: set, feed: k?.feed && { state: k.feed.state, since: k.feed.since && new Date(k.feed.since).toISOString() }, counters: Object.keys(k?.counters ?? {}).length,
  keptKB: Math.round(JSON.stringify(k ?? {}).length / 1e3), note,
}));
