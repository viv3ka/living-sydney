/** A day's log of Melbourne's three count portals, asked what the adapters ask (server/src/adapters/roads/melbourne-sensors.ts
 *  and melbourne-counts.ts), at their pace: the pedestrian table every five minutes, the count lines and Casey's counters every
 *  fifteen. Each poll is one line of JSON appended to `<out>/log.jsonl`. No key, the runtime's generic user agent, and no
 *  retry: a request that fails waits for the next poll. Workstream Q, the fifth review: whether a first look at an hour is ever
 *  short, whether an hour's sum ever falls, how the pedestrian table empties at night, how often an answer is empty.
 *
 *    npx tsx tools/movement/quality_log.ts [--hours=24] [--until=<ISO time>] [--out=.geo/quality-log]
 *
 *  `--until` resumes a log that was stopped, to the same end. Nothing it reads is run.
 *
 *  Per poll, for the pedestrian table: each counter's newest minute, its oldest and its number of rows in the table; and for
 *  the hour shown (the newest whole clock hour, as `latestQuarter` names it), the hour before it (the look again) and the
 *  newest hour, each counter's sum both ways and each way, its rows, and its first and last minute. For the count lines: the
 *  newest hour the API names, its rows and the hour before's by line, and the lines alive over the eight days before it. For
 *  Casey: every row of the two days asked for. For every request: answered, answered empty or failed, its status and time. */
import { appendFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const MIN = 60e3, QUARTER = 15 * MIN, HOUR = 60 * MIN, DAY = 24 * HOUR;
const arg = (k: string) => process.argv.slice(2).find((a) => a.startsWith(`--${k}=`))?.slice(k.length + 3);
const start = Date.now(), until = arg('until') ? Date.parse(arg('until')!) : start + (+(arg('hours') ?? 24)) * HOUR;
const out = arg('out') ?? '.geo/quality-log';
if (!Number.isFinite(until)) { console.error('--until is not a time'); process.exit(2); }
mkdirSync(out, { recursive: true });
const file = join(out, 'log.jsonl');
const write = (o: object) => appendFileSync(file, JSON.stringify(o) + '\n');

// as the adapters ask (server/src/core/http.ts's user agent; the portals' addresses and filters from the adapters)
const UA = 'open-data-client/1.0';
const ODS = 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets';
const PED = `${ODS}/pedestrian-counting-system-past-hour-counts-per-minute`;
const TAC = `${ODS}/transport-activity-counts`;
const CASEY = 'https://data.casey.vic.gov.au/api/explore/v2.1/catalog/datasets/pedestrian';
const STREETS = ['Berwick Village', 'Narre Warren Village', 'Cranbourne High Street'];
const streets = `dev_site in (${STREETS.map((s) => `'${s}'`).join(',')})`;
const q = (base: string, params: Record<string, string>) => `${base}?${Object.entries(params).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&')}`;
const iso = (t: number) => new Date(t).toISOString().replace(/\.\d+Z$/, 'Z');
/** melbourne-sensors.ts's `latestQuarter`: the hour shown is the newest clock hour every minute of which is in the table */
const hourShown = (newest: number) => { const q1 = Math.floor((newest + MIN) / QUARTER) * QUARTER, h1 = Math.floor(q1 / HOUR) * HOUR; return h1 - HOUR; };

interface Req { name: string; ok: boolean; status?: number; ms: number; bytes?: number; n?: number; error?: string }
/** One request: what came back, how long it took, and whether it was a list (or `results`) and how long; never throws. */
async function ask(name: string, url: string, timeoutMs: number, reqs: Req[]): Promise<any> {
  const t0 = performance.now(), r: Req = { name, ok: false, ms: 0 };
  try {
    const res = await fetch(url, { headers: { 'user-agent': UA, accept: '*/*' }, signal: AbortSignal.timeout(timeoutMs) });
    r.status = res.status;
    const s = await res.text(); r.bytes = s.length; r.ms = Math.round(performance.now() - t0);
    if (!res.ok) { r.error = s.slice(0, 160).replace(/\s+/g, ' '); return undefined; }
    let body: any;
    try { body = JSON.parse(s); } catch { r.error = `not JSON: ${s.slice(0, 80).replace(/\s+/g, ' ')}`; return undefined; }
    const list = Array.isArray(body) ? body : Array.isArray(body?.results) ? body.results : undefined;
    if (!list) { r.error = 'no list'; return undefined; }
    r.ok = true; r.n = list.length;
    return body;
  } catch (e: any) {
    r.ms = Math.round(performance.now() - t0); r.error = String(e?.name === 'TimeoutError' ? `timed out after ${timeoutMs} ms` : e?.message ?? e).slice(0, 160);
    return undefined;
  } finally { reqs.push(r); }
}
const minute = (s: any, from: number) => { const t = Date.parse(s); return Number.isFinite(t) ? Math.round((t - from) / MIN) : null; };

/** The pedestrian table: alive, then the hour shown, the hour before it and the newest hour, by counter. */
async function pedestrians(now: number) {
  const reqs: Req[] = [];
  const alive = await ask('alive', q(`${PED}/exports/json`, { select: 'location_id,max(sensing_datetime) as last,min(sensing_datetime) as first,count(*) as rows', group_by: 'location_id' }), 30000, reqs);
  const rec: any = { feed: 'pedestrians', at: iso(now), t: now, reqs };
  if (!Array.isArray(alive)) return rec;
  // [counter, newest minute, oldest minute, rows]
  rec.alive = alive.map((r: any) => [+r.location_id, r.last, r.first, +r.rows]);
  const newest = Math.max(0, ...alive.map((r: any) => Date.parse(r.last)).filter((t: number) => Number.isFinite(t) && t <= now + 2 * MIN));
  rec.newest = newest ? iso(newest) : null;
  if (!newest) return rec;
  const shown = hourShown(newest);
  const sums = 'location_id,sum(total_of_directions) as total,sum(direction_1) as d1,sum(direction_2) as d2,count(*) as rows,min(sensing_datetime) as first,max(sensing_datetime) as last';
  const hours: [string, number][] = [['before', shown - HOUR], ['shown', shown], ['newest', shown + HOUR]];
  const got = await Promise.all(hours.map(([name, a]) => ask(name, q(`${PED}/exports/json`, { select: sums, where: `sensing_datetime >= date'${iso(a)}' and sensing_datetime < date'${iso(a + HOUR)}'`, group_by: 'location_id' }), 30000, reqs)));
  rec.hours = hours.map(([name, a], i) => {
    const rows = got[i];
    if (!Array.isArray(rows)) return { name, from: iso(a), failed: true };
    // [counter, people, one way, the other, rows, first minute, last minute] (minutes from the hour's start)
    const by = rows.map((r: any) => [+r.location_id, +r.total || 0, +r.d1 || 0, +r.d2 || 0, +r.rows, minute(r.first, a), minute(r.last, a)]);
    return { name, from: iso(a), sum: by.reduce((s: number, c: any[]) => s + c[1], 0), counters: by.length, by };
  });
  return rec;
}

/** The count lines: the newest hour the API names, its rows and the hour before's, and the lines alive over eight days. */
async function lines(now: number) {
  const reqs: Req[] = [];
  const top = await ask('top', q(`${TAC}/records`, { select: 'datetime', where: `datetime <= date'${iso(now - HOUR)}'`, order_by: 'datetime desc', limit: '1' }), 30000, reqs);
  const rec: any = { feed: 'lines', at: iso(now), t: now, reqs };
  const at = Date.parse(top?.results?.[0]?.datetime);
  rec.newest = Number.isFinite(at) ? iso(at) : null;
  if (!Number.isFinite(at)) return rec;
  const hourRows = (name: string, t: number) => ask(name, q(`${TAC}/exports/json`, { select: 'countlineid,datetime,classcounts_pedestrian,classcounts_cyclist,classcounts_escooter', where: `datetime = date'${iso(t)}'` }), 60000, reqs);
  const [rows, before, alive] = await Promise.all([
    hourRows('newest', at), hourRows('before', at - HOUR),
    ask('alive', q(`${TAC}/exports/json`, { select: 'countlineid,max(datetime) as last', where: `datetime >= date'${iso(at - 8 * DAY)}' and datetime < date'${iso(at)}'`, group_by: 'countlineid' }), 60000, reqs),
  ]);
  // [line, walking, cycling, on e-scooters]; a line answered twice appears twice
  const by = (rs: any) => (Array.isArray(rs) ? rs.map((r: any) => [String(r.countlineid), r.classcounts_pedestrian ?? null, r.classcounts_cyclist ?? null, r.classcounts_escooter ?? null]) : null);
  rec.hours = [{ name: 'newest', from: iso(at), rows: by(rows) }, { name: 'before', from: iso(at - HOUR), rows: by(before) }];
  // [line, its newest hour]
  rec.alive = Array.isArray(alive) ? alive.map((r: any) => [String(r.countlineid), r.last]) : null;
  return rec;
}

/** Casey's street channels: every row of the two days the adapter asks for. */
async function casey(now: number) {
  const reqs: Req[] = [], from = Math.floor((now - 2 * DAY) / HOUR) * HOUR;
  const rows = await ask('rows', q(`${CASEY}/exports/json`, { select: 'date,dev_netid,dev_label,val_calibrated', where: `${streets} and date >= date'${iso(from)}'` }), 30000, reqs);
  // [channel, hour, label, count]
  return { feed: 'casey', at: iso(now), t: now, from: iso(from), reqs, rows: Array.isArray(rows) ? rows.map((r: any) => [String(r.dev_netid), r.date, r.dev_label, r.val_calibrated ?? null]) : null };
}

let n = 0, stop = false, wake = () => {};
const halt = () => { stop = true; wake(); };
process.on('SIGTERM', halt); process.on('SIGINT', halt);
console.log(`logging to ${file} until ${new Date(until).toISOString()}`);
while (!stop && Date.now() < until) {
  const t0 = Date.now();
  const polls: Promise<object>[] = [pedestrians(t0)];
  if (n % 3 === 0) polls.push(lines(t0), casey(t0));
  for (const r of await Promise.allSettled(polls)) write(r.status === 'fulfilled' ? r.value : { feed: 'error', at: iso(t0), t: t0, error: String((r.reason as any)?.message ?? r.reason) });
  n++;
  const wait = Math.min(t0 + 5 * MIN, until) - Date.now();
  if (wait > 0 && !stop) await new Promise<void>((res) => { const h = setTimeout(res, wait); wake = () => { clearTimeout(h); res(); }; });
}
console.log(`stopped after ${n} polls`);
