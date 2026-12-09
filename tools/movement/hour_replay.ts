/** Replays recorded history through the present hour's arrival watch and sets what it finds beside the timetable's shape.
 *
 *    CITY=sydney npx tsx tools/movement/hour_replay.ts <recording> [--day weekday] [--hour 8] [--hold 45] [--stations <file>] [--show]
 *
 *  The usual is each hour's the recording spans, by the frames' local clock, unless --hour names one.
 *
 *  A recording is history (`[{t, rows}]`, what `/api/history/block` serves, joined) or snapshots of the store's vehicles with
 *  their props (`{t, up}` a line): tools/movement/_recorded.ts reads both. The orchestrating session copied two hours of each
 *  city's history out on 7 December 2026, and the morning of 8 December as snapshots. For each station the
 *  arrivals found are set against how many vehicles usually call in that hour (stations.json: the hour's alightings over what
 *  one vehicle sets down), by the vehicle's kind; the ratio's quartiles over stations that usually see four or more say how
 *  well the rule finds arrivals. It reads the stations file and the recording, nothing else. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { CITY } from '../../shared/city.ts';
import type { StationsFile } from '../../shared/movement/shapes.ts';
import { ArrivalWatch, PASS, RULE, VEHICLES, fixOf, type Arrival } from '../../server/src/movement/arrivals.ts';
import { loadRecorded } from './_recorded.ts';
import { Stations, servicesIn, type DayKind } from '../../server/src/movement/stations.ts';
import { local } from '../../server/src/movement/day.ts';

const args = process.argv.slice(2), opt = (k: string, d: string) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const file = args.find((a, i) => !a.startsWith('--') && !args[i - 1]?.startsWith('--') && /\.jsonl?(\.gz)?$/.test(a)); if (!file) { console.error('usage: hour_replay.ts <recording> [--day weekday] [--hour 8]'); process.exit(2); }
const day = opt('day', 'weekday') as DayKind, hourGiven = args.includes('--hour') ? +opt('hour', '8') : undefined;
const rec = loadRecorded(file), frames = rec.frames;
const S = new Stations(JSON.parse(readFileSync(opt('stations', join(import.meta.dirname, '../../shared/movement', CITY.id, 'stations.json')), 'utf8')) as StationsFile);
const watch = new ArrivalWatch(S, { ...RULE, hold: +opt('hold', String(RULE.hold / 1000)) * 1000, still: +opt('still', String(RULE.still)), passSpeed: +opt('pass-speed', String(RULE.passSpeed)) }, args.includes('--no-pass') ? {} : Object.fromEntries(Object.entries(PASS).map(([k, v]) => [k, +opt('pass-' + k, String(v))]))), all: Arrival[] = [];
const speeds = new Set(frames.flatMap((f) => f.entities.filter((e) => typeof e.speed === 'number').map((e) => e.source)));
for (const fr of frames) all.push(...watch.observe(fr.t, fr.entities.filter((e) => VEHICLES.has(e.kind)).map(fixOf)));
const from = frames[0].t, to = frames.at(-1)!.t;
console.log(`${CITY.name}: ${frames.length} frames (${rec.kind}, every ${rec.step / 1000} s), ${new Date(from).toISOString()} to ${new Date(to).toISOString()}; speeds from ${[...speeds].filter((s) => /tfnsw|tv-/.test(s)).join(', ') || 'none'}`);
// by the kinds a station serves: arrivals found against the usual, summed over the station's kinds (a station two kinds serve,
// Sydney's suburban and intercity trains, is told apart only by its mix of kinds; stations.json's hours are the station's)
type Tally = { found: number; usual: number; ratios: [number, string, number, number][]; how: Map<string, number> };
const groups = new Map<string, Tally>(), at = new Map<string, number>(), how = new Map<string, Map<string, number>>();
const groupOf = (modes: Iterable<string>) => [...modes].sort().join('+');
for (const a of all) {
  at.set(a.station, (at.get(a.station) ?? 0) + 1); const g = groupOf(S.byId.get(a.station)!.modes), h = how.get(g) ?? new Map(); h.set(a.fix.kind + ' ' + a.how, (h.get(a.fix.kind + ' ' + a.how) ?? 0) + 1); how.set(g, h);
}
// the hours the recording spans, each with its share of an hour (or all of it in --hour)
const spans = new Map<number, number>(); for (const f of frames) { const h = hourGiven ?? Math.floor(local(f.t, CITY.timeZone).hour); spans.set(h, (spans.get(h) ?? 0) + rec.step / 3600e3); }
for (const p of S.byId.values()) {
  let usual = 0, known = false; for (const [h, w] of spans) { const u = servicesIn(p.station, day, h); if (u != null) { usual += u * w; known = true; } } if (!known) continue;
  const g = groupOf(p.modes), n = at.get(p.station.id) ?? 0, K: Tally = groups.get(g) ?? { found: 0, usual: 0, ratios: [], how: how.get(g) ?? new Map() };
  K.found += n; K.usual += usual; if (usual >= 4) K.ratios.push([n / usual, p.station.name, n, usual]); groups.set(g, K);
}
const q = (r: number[], p: number) => r.length ? r[Math.floor(p * (r.length - 1))].toFixed(2) : '-';
for (const [k, K] of [...groups].sort((a, b) => b[1].usual - a[1].usual)) {
  const r = K.ratios.map((x) => x[0]).sort((a, b) => a - b);
  console.log(`${k.padEnd(26)} found ${String(K.found).padStart(5)} usual ${K.usual.toFixed(0).padStart(5)} ratio ${(K.found / Math.max(1, K.usual)).toFixed(2)}; ${String(K.ratios.length).padStart(3)} usually seeing 4+: deciles 10/25/50/75/90 ${[0.1, 0.25, 0.5, 0.75, 0.9].map((p) => q(r, p)).join(' ')}; ${[...K.how].map(([h, n]) => `${h} ${n}`).join(', ')}`);
  if (args.includes('--show')) { const s = K.ratios.sort((a, b) => a[0] - b[0]); for (const x of [...s.slice(0, 5), ...s.slice(-5)]) console.log(`    ${x[0].toFixed(2)} ${x[1]} found ${x[2]} usual ${x[3].toFixed(1)}`); }
}
if (watch.unmatched.size) console.log('stop names no station carries:', [...watch.unmatched].sort((a, b) => b[1] - a[1]).slice(0, 20).map(([k, n]) => `${k} (${n})`).join('; '));
