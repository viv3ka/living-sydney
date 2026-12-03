import { createWriteStream, mkdirSync, renameSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { csv, distM } from '../../core/adapter.ts';
import { CITY } from '../../../../shared/city.ts';
import { inBounds } from '../../../../shared/model.ts';
import { decodePolyline, network, type Getter } from './_mbta.ts';
import { unzip } from './_gtfs.ts';
import { FEEDS, TFNSW, kindOf, lineName, tfnsw, type Getter as TfGetter, type Mode, type Route } from './_tfnsw.ts';

/** One alignment of a line. `type` is the kind of vehicle that runs on it (subway, suburban, metro, lightrail, ferry…). */
export interface TransitShape { route: string; color: string; name: string; type: string; path: [number, number][] }

const length = (p: [number, number][]) => p.reduce((s, q, i) => (i ? s + distM(p[i - 1][0], p[i - 1][1], q[0], q[1]) : 0), 0);
function segDist(p: [number, number], a: [number, number], b: [number, number]) {
  const kx = 111320 * Math.cos((p[0] * Math.PI) / 180), ky = 110574, ax = (a[1] - p[1]) * kx, ay = (a[0] - p[0]) * ky, dx = (b[1] - a[1]) * kx, dy = (b[0] - a[0]) * ky;
  const l = dx * dx + dy * dy, t = l ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / l)) : 0;
  return Math.hypot(ax + t * dx, ay + t * dy);
}
const near = (p: [number, number], path: [number, number][], tol: number) => path.some((b, i) => i > 0 && segDist(p, path[i - 1], b) < tol);
/** Candidates in order of preference, minus any that an earlier one already covers within `tol` metres. */
function distinct(cand: [number, number][][], tol: number) {
  const kept: [number, number][][] = [];
  for (const path of cand) {
    const step = Math.max(1, Math.floor(path.length / 150)), sample = path.filter((_, i) => i % step === 0);
    if (sample.filter((p) => kept.some((k) => near(p, k, tol))).length / sample.length > 0.94) continue;
    kept.push(path);
  }
  return kept;
}

/** Canonical alignments of every subway, trolley, commuter rail, Silver Line and ferry route, without near-duplicates. */
export async function transitShapes(ctx: Getter): Promise<TransitShape[]> {
  const n = await network(ctx), out: TransitShape[] = [];
  for (const line of Object.values(n.lines).sort((a, b) => a.sort - b.sort)) {
    // opposite tracks of a rail line are one corridor; Silver Line directions can use different streets
    const tol = line.type === 'silverline' ? 30 : line.type === 'ferry' ? 250 : 70, rail = line.type !== 'silverline' && line.type !== 'ferry';
    const cand = n.patterns.filter((p) => p.line === line.id && (p.canonical || p.typicality <= 2 || (rail && p.typicality === 3)))
      .map((p) => ({ path: decodePolyline(p.shape), pri: p.canonical ? 0 : p.typicality })).map((c) => ({ ...c, len: length(c.path) }))
      .filter((c) => c.path.length > 1).sort((a, b) => Math.min(a.pri, 2) - Math.min(b.pri, 2) || b.len - a.len);
    for (const path of distinct(cand.map((c) => c.path), tol)) out.push({ route: line.id, color: line.color, name: line.name, type: line.type, path });
  }
  return out;
}

/** The parts of a path inside the city (with a margin), as separate runs. */
export function clip(path: [number, number][], pad = 0.03): [number, number][][] {
  const runs: [number, number][][] = []; let cur: [number, number][] = [];
  for (const p of path) { if (inBounds(p[0], p[1], pad)) cur.push(p); else { if (cur.length > 1) runs.push(cur); cur = []; } }
  if (cur.length > 1) runs.push(cur);
  return runs;
}

/** Alignments of each public line in one mode's GTFS bundles, keyed by line ("T1", "M1", "L2", "F3"), busiest shapes first. */
export function gtfsShapes(mode: Mode, zips: Buffer[]): TransitShape[] {
  const routes = new Map<string, Route>(), trips = new Map<string, Map<string, number>>(), pts = new Map<string, [number, number, number][]>();
  for (const zip of zips) {
    const f = unzip(zip, ['routes.txt', 'trips.txt', 'shapes.txt']);
    for (const r of csv(f['routes.txt'] ?? '')) routes.set(r.route_id, { id: r.route_id, line: r.route_short_name.trim(), long: r.route_long_name.trim(), desc: (r.route_desc ?? '').trim(), color: /^[0-9a-f]{6}$/i.test(r.route_color) ? '#' + r.route_color.toUpperCase() : '#888888', type: +r.route_type, agency: r.agency_id });
    for (const t of csv(f['trips.txt'] ?? '')) { if (!t.shape_id) continue; const m = trips.get(t.route_id) ?? trips.set(t.route_id, new Map()).get(t.route_id)!; m.set(t.shape_id, (m.get(t.shape_id) ?? 0) + 1); }
    for (const s of csv(f['shapes.txt'] ?? '')) (pts.get(s.shape_id) ?? pts.set(s.shape_id, []).get(s.shape_id)!).push([+s.shape_pt_sequence, +s.shape_pt_lat, +s.shape_pt_lon]);
  }
  const lines = new Map<string, { r: Route; n: number; shapes: Map<string, number> }>();
  for (const [rid, shapes] of trips) {
    const r = routes.get(rid), kind = kindOf(mode, r); if (!r || !kind) continue;
    const L = lines.get(r.line) ?? lines.set(r.line, { r, n: 0, shapes: new Map() }).get(r.line)!, n = [...shapes.values()].reduce((a, b) => a + b, 0);
    if (n > L.n) { L.r = r; L.n = n; } // the line's busiest route variant names it
    for (const [sh, k] of shapes) L.shapes.set(sh, (L.shapes.get(sh) ?? 0) + k);
  }
  const out: TransitShape[] = [];
  for (const [line, { r, shapes }] of [...lines].sort((a, b) => a[0].localeCompare(b[0], 'en', { numeric: true }))) {
    const kind = kindOf(mode, r)!, cand = [...shapes].sort((a, b) => b[1] - a[1]).flatMap(([sh]) => clip((pts.get(sh) ?? []).sort((a, b) => a[0] - b[0]).map((p) => [p[1], p[2]] as [number, number])));
    for (const path of distinct(cand, kind === 'ferry' ? 250 : 70)) out.push({ route: line, color: r.color, name: lineName(r), type: kind, path });
  }
  return out;
}

/** Sydney: rail, metro, light rail and ferry alignments from TfNSW's timetables (seven downloads, 22 MB). */
export async function tfnswShapes(ctx: TfGetter): Promise<TransitShape[]> {
  const out: TransitShape[] = [];
  for (const mode of ['trains', 'metro', 'lightrail', 'ferries'] as Mode[]) {
    const zips: Buffer[] = []; for (const p of FEEDS[mode].schedule) zips.push(await tfnsw(ctx, p, { maxBytes: 60e6, timeoutMs: 180e3 }));
    out.push(...gtfsShapes(mode, zips));
  }
  return out;
}

// `npx tsx server/src/adapters/transit/_shapes.ts [bus-gtfs.zip]` refreshes data/transit-shapes.json for the city in shared/city.json.
// In Sydney (TFNSW_API_KEY in .env) a path also saves TfNSW's bus timetable there, for tools/bake/shapes.py's bus routes.
if (process.argv[1]?.endsWith('_shapes.ts')) {
  const { loadEnv } = await import('../../core/env.ts'); loadEnv();
  const ua = process.env.USER_AGENT || 'open-data-client/1.0', tf = CITY.transit === 'Transport for NSW';
  const get = async (url: string, o: { headers?: Record<string, string>; timeoutMs?: number } = {}) => { const r = await fetch(url, { headers: { 'user-agent': ua, ...o.headers }, signal: AbortSignal.timeout(o.timeoutMs ?? 120e3) }); if (!r.ok) throw new Error(`HTTP ${r.status} ${new URL(url).pathname}`); return r; };
  const buffer = async (url: string, o?: { headers?: Record<string, string>; timeoutMs?: number }) => Buffer.from(await (await get(url, o)).arrayBuffer());
  const json = async (url: string) => (await get(url)).json() as any;
  const shapes = tf ? await tfnswShapes({ buffer, secret: (k) => process.env[k] }) : await transitShapes({ json }), file = join(process.cwd(), 'data/transit-shapes.json');
  mkdirSync(dirname(file), { recursive: true }); writeFileSync(file, JSON.stringify(shapes));
  for (const s of shapes) console.log(s.type.padEnd(10), s.route.padEnd(18), String(s.path.length).padStart(5), 'pts', (length(s.path) / 1000).toFixed(1), 'km');
  console.log('wrote', file);
  const bus = process.argv[2];
  if (tf && bus) {
    const key = process.env.TFNSW_API_KEY; if (!key) throw new Error('TFNSW_API_KEY is not set');
    const r = await get(TFNSW + '/v1/gtfs/schedule/buses', { headers: { authorization: 'apikey ' + key }, timeoutMs: 900e3 });
    mkdirSync(dirname(bus), { recursive: true }); await pipeline(Readable.fromWeb(r.body as any), createWriteStream(bus + '.part')); renameSync(bus + '.part', bus);
    console.log('saved the bus timetable to', bus);
  }
}
