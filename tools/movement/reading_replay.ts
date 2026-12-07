/** Run the present hour (server/src/movement/hour.ts) over a recording, as the server would run it, and say what the reading
 *  carried: arrivals by how they were seen, pulses, fullness, the field, the sentences, the stop names no station carries, its
 *  size, and whether it kept the contract.
 *
 *    CITY=sydney npx tsx tools/movement/reading_replay.ts <recording> [--every 1] [--show 5] [--stations <stations.json>]
 *
 *  A recording is history or snapshots (tools/movement/_recorded.ts). History keeps no props, so from it the vehicles give
 *  arrivals and pulses from their places alone and the field from vehicles stays empty. Snapshots keep stop, status and
 *  occupancy where the feed gives them. `--stations` reads another stations.json in place of this branch's: S's branch, whose
 *  fullness carries the arrivals behind each cell (`git show <branch>:shared/movement/sydney/stations.json > <file>`).
 *  Nothing here asks any provider. */
import { readFileSync } from 'node:fs';
import { Store } from '../../server/src/core/store.ts';
import type { Arrival } from '../../server/src/movement/arrivals.ts';
import { loadTables, PresentHour } from '../../server/src/movement/hour.ts';
import { loadRecorded } from './_recorded.ts';

const args = process.argv.slice(2), opt = (k: string, d: string) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const rec = loadRecorded(args[0]);
const tables = loadTables(); if (!tables) throw new Error('no stations.json for this city');
if (args.includes('--stations')) tables.stations = JSON.parse(readFileSync(opt('stations', ''), 'utf8'));
const store = new Store(), hour = new PresentHour(store, null, tables);
// every arrival the watch finds, by kind and how
const how = new Map<string, number>(), seenOcc = new Map<string, number>(), observe = hour.watch.observe.bind(hour.watch);
hour.watch.observe = (now, fixes) => { const out: Arrival[] = observe(now, fixes); for (const a of out) { const k = `${a.fix.kind} ${a.how}`; how.set(k, (how.get(k) ?? 0) + 1); if (a.fix.occupancy) seenOcc.set(a.fix.kind, (seenOcc.get(a.fix.kind) ?? 0) + 1); } return out; };
const every = +opt('every', '1'), seen = new Set<string>(), sentences = new Map<string, string>();
let ticks = 0, bytes = 0, most = 0, pulsesNow = 0, invalid = 0, fields = 0, full = 0;
for (const [i, f] of rec.frames.entries()) {
  store.setEntities('replay', 'all', f.entities);
  if (i % every) continue;
  const r = hour.tick(f.t); ticks++;
  if (!r) { invalid++; continue; }
  const size = JSON.stringify(r).length; bytes += size; most = Math.max(most, size); pulsesNow += r.pulses.length; if (Object.keys(r.field).length) fields++;
  for (const p of r.pulses) { const k = `${p.station}|${p.t}`; if (seen.has(k)) continue; seen.add(k); if (p.full !== undefined) full++; }
  for (const o of store.observations.values()) if (o.id.startsWith('movement:')) sentences.set(o.id, `[${o.certainty}] ${o.text}`);
}
const r = hour.last!;
console.log(`${rec.frames.length} frames (${rec.kind}, every ${rec.step / 1000} s), ${ticks} readings (${invalid} broke the contract); reading ${(bytes / ticks / 1024).toFixed(0)} KB on average, ${(most / 1024).toFixed(0)} KB at most; a field in ${fields}`);
console.log('arrivals by kind and how:', [...how].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} ${n}`).join(', '));
console.log(`pulses: ${seen.size} in all, ${(pulsesNow / ticks).toFixed(0)} a reading on average, ${full} with a fullness; arrivals reporting occupancy: ${[...seenOcc].map(([k, n]) => `${k} ${n}`).join(', ') || 'none'}`);
console.log('last reading:', JSON.stringify({ ...r, pulses: r.pulses.length, field: Object.fromEntries(Object.entries(r.field).map(([m, f]) => [m, `${f!.w}×${f!.h}`])) }));
for (const p of r.pulses.slice(-+opt('show', '5'))) console.log('  pulse', JSON.stringify(p));
for (const s of sentences.values()) console.log('  said', s);
if (hour.watch.unmatched.size) console.log('stop names no station carries:', [...hour.watch.unmatched].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} (${n})`).join('; '));
