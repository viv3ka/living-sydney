/** What the present hour costs the server, measured under production's limits (docs/ACTIVE_TRAVEL_PLAN.md, "Rules for every
 *  workstream", "Production is smaller than this Mac": node 22, `--max-old-space-size=640`, a watchdog at 60 s blocked).
 *
 *    CITY=<id> npx tsx tools/movement/hour_cost.ts --split <history.json.gz> <frames.jsonl.gz>     once, with no heap limit
 *    CITY=<id> /opt/homebrew/opt/node@22/bin/node --max-old-space-size=640 --expose-gc --import tsx tools/movement/hour_cost.ts <frames.jsonl.gz>
 *        [--counters <com-pedestrian-hourly.csv> --date 2026-09-25 --hour 9]  a recorded hour of Melbourne's counters in the store
 *        [--occupancy]  made-up fullness on Sydney's buses, Metro and light rail, where the recording has none
 *        [--fill-book]  then every cell of the usual fullness touched once, as after weeks of live reports
 *
 *  It reads the shared tables (`readTables`: the baked city only gates the reading and names the stations drawn), builds
 *  `PresentHour`, and streams the recording a frame at a time into a store (a frame a line: snapshots as recorded, history
 *  split by `--split`), ticking once a frame at the frame's time as the server's 15 s timer would. It reports the heap (used;
 *  "retained" after a full collection), each tick's time (the tick is synchronous, so its time is how long it holds the event
 *  loop), the bytes the history's env table keeps of the reading, and the kv the usual fullness keeps. The history
 *  is a stand-in that serialises as core/db.ts does, since better-sqlite3 here is built for this Mac's node and not for 22.
 *  Nothing here asks any provider. */
import { readFileSync } from 'node:fs';
import { performance } from 'node:perf_hooks';
import { getHeapStatistics } from 'node:v8';
import { CITY } from '../../shared/city.ts';
import type { Entity, Observation } from '../../shared/model.ts';
import type { CountSite, CountsFile } from '../../shared/movement/shapes.ts';
import { quality } from '../../server/src/adapters/roads/_quality.ts';
import { PEDESTRIANS } from '../../server/src/adapters/roads/melbourne-sensors.ts';
import type { Db } from '../../server/src/core/db.ts';
import { Store } from '../../server/src/core/store.ts';
import { darkShares, local } from '../../server/src/movement/day.ts';
import { FullnessBook } from '../../server/src/movement/fullness.ts';
import { HISTORY_EVERY, PresentHour, readTables } from '../../server/src/movement/hour.ts';
import { splitHistory, streamRecorded } from './_recorded.ts';

const args = process.argv.slice(2), opt = (k: string, d?: string) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
if (args[0] === '--split') { splitHistory(args[1], args[2]); console.log(`wrote ${args[2]}`); process.exit(0); }

const gc = (globalThis as { gc?: () => void }).gc; if (!gc) console.warn('run with --expose-gc: "retained" is then after a full collection');
const MB = (b: number) => `${(b / 1048576).toFixed(1)} MB`, ms = (v: number) => `${v.toFixed(1)} ms`;
const used = () => getHeapStatistics().used_heap_size, retained = () => { gc?.(); gc?.(); return used(); };
let peak = 0; const sample = () => { peak = Math.max(peak, used()); };

// a stand-in for core/db.ts's kv and observations: the JSON it would write, kept in a map
const kv = new Map<string, string>(); let obsBytes = 0;
const db = {
  kvGet: (k: string) => { const v = kv.get(k); return v === undefined ? undefined : JSON.parse(v); },
  kvSet: (k: string, v: unknown) => { kv.set(k, JSON.stringify(v ?? null)); },
  writeObs: (o: Observation) => { obsBytes += JSON.stringify(o).length; },
} as unknown as Db;

const h0 = retained();
let t = performance.now(); const tables = readTables(); const loadMs = performance.now() - t; if (!tables) throw new Error(`no stations.json for ${CITY.id}`);
const h1 = retained();
const store = new Store();
t = performance.now(); const hour = new PresentHour(store, db, tables); const buildMs = performance.now() - t;
const h2 = retained();

// Melbourne's counters as the live adapter makes them, counted, from a recorded hour of the City's counts
let counters: Entity[] = [];
const csv = opt('counters');
if (csv) {
  const lines = readFileSync(csv, 'utf8').replace(/^﻿/, '').split(/\r?\n/), head = lines[0].split(','), col = (k: string) => head.indexOf(k);
  const sites = new Map<string, CountSite>((JSON.parse(readFileSync(`shared/movement/${CITY.id}/counts.json`, 'utf8')) as CountsFile).sites.map((s) => [s.id, s]));
  const date = opt('date'), h = +opt('hour', '9')!;
  for (const l of lines.slice(1)) {
    const r = l.split(','); if (r[col('sensing_date')] !== date || +r[col('hourday')] !== h) continue;
    const id = r[col('location_id')], site = sites.get(`com-pedestrian-hourly:${id}`), u = site?.weekday?.[8]; if (!site || u == null) continue;
    counters.push({ id: `com-pedestrian-past-hour:${id}`, kind: 'sensor', source: PEDESTRIANS.id, basis: 'observed', label: site.name, lat: site.lat, lon: site.lon, t: 0,
      props: { quality: quality({ state: 'counted', run: 0 }, { id: PEDESTRIANS.id, name: PEDESTRIANS.name }, Date.now(), { walk: [+r[col('pedestriancount')], u] }) } } as Entity);
  }
}

// made-up fullness for Sydney's vehicles that the table has lines for: a bus's route number to the first route id carrying it
const OCC = ['MANY_SEATS_AVAILABLE', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY'];
const routeOf = new Map<string, string>(); for (const l of tables.stations.fullness?.lines ?? []) { const k = l.line.replace(/^\d+_/, ''); if (!routeOf.has(k)) routeOf.set(k, l.line); }
const occupied = (e: Entity): Entity => {
  if (!['bus', 'metro', 'lightrail'].includes(e.kind) || e.props.occupancy) return e;
  const route = e.kind === 'bus' ? routeOf.get(e.label.replace(/^route /i, '')) : e.label; if (!route) return e;
  let hsh = 0; for (const c of e.id) hsh = (hsh * 31 + c.charCodeAt(0)) | 0;
  return { ...e, props: { ...e.props, route, occupancy: OCC[Math.abs(hsh) % OCC.length] } };
};

const ticks: number[] = [], envBytes: number[] = [], pulseBytes: number[] = [];
let frames = 0, first = 0, last = 0, most = 0, lastBlock = -1, pulses = 0, fields = 0;
for await (const f of streamRecorded(args[0])) {
  first ||= f.t; last = f.t; frames++;
  store.setEntities('replay', 'all', args.includes('--occupancy') ? f.entities.map(occupied) : f.entities);
  if (counters.length) store.setEntities(PEDESTRIANS.id, 'all', counters.map((c) => ({ ...c, t: f.t - 20 * 60e3 })));
  most = Math.max(most, store.entities.size); sample();
  const s = performance.now(), r = hour.tick(f.t); ticks.push(performance.now() - s); sample();
  if (r) { pulses = Math.max(pulses, r.pulses.length); if (Object.keys(r.field).length) fields++; }
  // core/db.ts writeEvents: the reading's first in each five-minute block, without its pulses (hour.ts historyOf), a row of
  // the history's env table kept EVENT_DAYS
  const block = Math.floor(f.t / HISTORY_EVERY);
  if (block !== lastBlock) { lastBlock = block; const e = store.envs.get('movement'); if (e) { const v = e.value as { pulses: unknown[] }; envBytes.push(JSON.stringify({ ...e, value: { ...v, pulses: [] } }).length); pulseBytes.push(JSON.stringify(v.pulses).length); } }
}
const h3 = retained();
store.setEntities('replay', 'all', []); store.setEntities(PEDESTRIANS.id, 'all', []);
const h4 = retained();

const sorted = [...ticks].sort((a, b) => a - b), q = (p: number) => sorted[Math.min(sorted.length - 1, Math.floor(p * sorted.length))];
const env = envBytes.reduce((a, b) => a + b, 0) / Math.max(1, envBytes.length), ofPulses = pulseBytes.reduce((a, b) => a + b, 0) / Math.max(1, envBytes.length);
// what the first tick does once a year (and at start): how often each clock hour is dark, from the sun on every day of the year
t = performance.now(); darkShares(new Date(last).getUTCFullYear(), { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone }); const darkMs = performance.now() - t;
console.log(`${CITY.name}: node ${process.version}, heap limit ${MB(getHeapStatistics().heap_size_limit)}; ${frames} frames, ${new Date(first).toISOString()} to ${new Date(last).toISOString()}, at most ${most} entities in the store${counters.length ? ` (${counters.length} of them counters)` : ''}`);
console.log(`  readTables: ${ms(loadMs)}, retaining ${MB(h1 - h0)}; PresentHour built in ${ms(buildMs)}, retaining ${MB(h2 - h1)} more`);
console.log(`  a tick (every 15 s): median ${ms(q(0.5))}, 95th percentile ${ms(q(0.95))}, longest ${ms(sorted.at(-1)!)}, longest after the first ${ms(Math.max(...ticks.slice(1)))} (the first: ${ms(ticks[0])}, of which ${ms(darkMs)} the year's darkness by clock hour, made once a year; it also saves the kv)`);
console.log(`  heap: ${MB(peak)} at most while running, all of it counted; after the hour ${MB(h3)} retained, ${MB(h4)} with the store emptied (the hour's running added ${MB(h4 - h2)} to the tables and PresentHour)`);
console.log(`  the reading: up to ${pulses} pulses, a field in ${fields} of ${frames} readings; ${(env / 1024).toFixed(1)} KB a row to the history's env table every five minutes (the live reading's pulses, ${(ofPulses / 1024).toFixed(0)} KB, left out): ${MB(env * 288)} a day, ${MB(env * 288 * 30)} over 30 days as JSON`);
console.log(`  kv kept: ${[...kv].map(([k, v]) => `${k} ${(v.length / 1024).toFixed(0)} KB`).join(', ')}; observations written ${(obsBytes / 1024).toFixed(0)} KB`);

if (args.includes('--fill-book')) {
  // every cell of S's table touched once: what the kv holds after weeks of live reports on every line
  const F = tables.stations.fullness, day = local(last, CITY.timeZone);
  let cells = 0; t = performance.now();
  for (const l of F?.lines ?? []) for (const d of ['weekday', 'saturday', 'sunday'] as const) for (let h = 0; h < 24; h++) if (l[d]?.[h]) { hour.book.observe(l.line, d, h, 'MANY_SEATS_AVAILABLE', last); cells++; }
  const fillMs = performance.now() - t, h5 = retained();
  t = performance.now(); const json = JSON.stringify(hour.book.kept()); const strMs = performance.now() - t;
  t = performance.now(); new FullnessBook(F, JSON.parse(json)); const readMs = performance.now() - t;
  console.log(`  every cell touched (${cells}, ${ms(fillMs)}): the book retains ${MB(h5 - h4)} more; its kv ${MB(json.length)}, written in ${ms(strMs)} every 5 minutes and read back at start in ${ms(readMs)} (${day.date})`);
}
