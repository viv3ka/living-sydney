/** Run the present hour (server/src/movement/hour.ts) over a recorded hour of vehicles, as the server would run it, and say
 *  what the reading carried: its pulses, its field, its size, and whether it kept the contract.
 *
 *    CITY=sydney npx tsx tools/movement/reading_replay.ts <history.json.gz> [--every 1] [--show 5]
 *
 *  A recording (core/db.ts frames) keeps each vehicle's place, kind, label and speed, and no props: no stop names, no status,
 *  no fullness, no report time. So the vehicles here give arrivals and pulses from their places alone, and the field from
 *  vehicles stays empty (it needs fullness); each vehicle's report time is taken as the first frame its place appeared in.
 *  Nothing here asks any provider. */
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import type { Entity } from '../../shared/model.ts';
import type { FrameRow } from '../../server/src/core/db.ts';
import { Store } from '../../server/src/core/store.ts';
import { speedSources } from '../../server/src/movement/arrivals.ts';
import { loadTables, PresentHour } from '../../server/src/movement/hour.ts';

const args = process.argv.slice(2), opt = (k: string, d: string) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const frames: { t: number; rows: FrameRow[] }[] = JSON.parse(gunzipSync(readFileSync(args[0])).toString());
const tables = loadTables(); if (!tables) throw new Error('no stations.json for this city');
const store = new Store(), hour = new PresentHour(store, null, tables), speeds = speedSources(frames);
const placed = new Map<string, { lat: number; lon: number; t: number }>();
/** a row as the live entity would be: speed only from a source that gives one, the report time when its place last changed */
export function entityOf(r: FrameRow, t: number): Entity {
  const p = placed.get(r[0]); if (!p || p.lat !== r[2] || p.lon !== r[3]) placed.set(r[0], { lat: r[2], lon: r[3], t });
  const source = r[0].slice(0, r[0].indexOf(':'));
  return { id: r[0], kind: r[1] as Entity['kind'], source, lat: r[2], lon: r[3], alt: r[4] || undefined, heading: r[5] >= 0 ? r[5] : undefined, speed: speeds.has(source) ? r[6] : undefined, label: r[7], t: placed.get(r[0])!.t, basis: 'observed', props: {} } as Entity;
}
const every = +opt('every', '1'), seen = new Set<string>();
let ticks = 0, bytes = 0, most = 0, pulsesNow = 0, invalid = 0, fields = 0;
const kinds = new Map<string, number>();
for (const [i, f] of frames.entries()) {
  store.setEntities('replay', 'all', f.rows.map((r) => entityOf(r, f.t)));
  if (i % every) continue;
  const r = hour.tick(f.t); ticks++;
  if (!r) { invalid++; continue; }
  const size = JSON.stringify(r).length; bytes += size; most = Math.max(most, size); pulsesNow += r.pulses.length; if (Object.keys(r.field).length) fields++;
  for (const p of r.pulses) { const k = `${p.station}|${p.t}`; if (seen.has(k)) continue; seen.add(k); const m = p.why.match(/(Metro train|light rail vehicle|train|tram|bus|ferry) (stopped at|at rest at|held still at|past) /), w = m ? `${m[1]} ${m[2]}` : 'other'; kinds.set(w, (kinds.get(w) ?? 0) + 1); }
}
const r = hour.last!;
console.log(`${frames.length} frames, ${ticks} readings (${invalid} broke the contract); pulses: ${seen.size} in all, ${(pulsesNow / ticks).toFixed(0)} a reading on average; reading ${(bytes / ticks / 1024).toFixed(0)} KB on average, ${(most / 1024).toFixed(0)} KB at most; a field in ${fields}`);
console.log('pulses by vehicle and how:', [...kinds].sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} ${n}`).join(', '));
console.log('last reading:', JSON.stringify({ ...r, pulses: r.pulses.length, field: Object.fromEntries(Object.entries(r.field).map(([m, f]) => [m, `${f!.w}×${f!.h}`])) }));
for (const p of r.pulses.slice(0, +opt('show', '5'))) console.log('  pulse', JSON.stringify(p));
if (hour.watch.unmatched.size) console.log('stop names no station carries:', [...hour.watch.unmatched].map(([k, n]) => `${k} (${n})`).join('; '));
