import { createWriteStream, mkdirSync, renameSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { crc32, deflateRawSync } from 'node:zlib';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { csv, distM } from '../../core/adapter.ts';
import { CITY } from '../../../../shared/city.ts';
import { inBounds } from '../../../../shared/model.ts';
import { ROOT, SHAPES } from '../../core/paths.ts';
import { decodePolyline, network, type Getter } from './_mbta.ts';
import { unzip } from './_gtfs.ts';
import { FEEDS, TFNSW, kindOf, lineName, tfnsw, type Getter as TfGetter, type Mode, type Route } from './_tfnsw.ts';
import * as ptv from './_ptv.ts';

/** One alignment of a line. `type` is the kind of vehicle that runs on it (subway, suburban, metro, lightrail, ferry…). `dir`, where
 *  given, is the timetable's direction_id of the trips that run along it, in their order: the two directions of a double track are
 *  laid apart (TfNSW's light rail shapes run 3-4 m apart, and up to 100 m at a terminus loop), so each keeps its own. */
export interface TransitShape { route: string; color: string; name: string; type: string; dir?: number; path: [number, number][] }
/** One line's alignments from its candidate runs (busiest first, each with its trips' direction_id or ''), apart from near-duplicates
 *  within `tol` metres. Where the timetable lays each direction on its own track (TfNSW's light rail and Metro, 3-12 m apart) each
 *  direction keeps its own, tagged with it; where it lays both on one centreline (Sydney Trains: each the other reversed), and for
 *  ferries, which share a course, the line is drawn once for both, as it always was, and the client sets each train on its left. */
export function laid(kind: string, cand: { d: string; path: [number, number][] }[], tol: number): { dir?: number; path: [number, number][] }[] {
  const once = () => distinct(cand.map((c) => c.path), tol).map((path) => ({ path }));
  const dirs = [...new Set(cand.map((c) => c.d))].filter((d) => d === '0' || d === '1').sort();
  if (kind === 'ferry' || dirs.length < 2 || cand.some((c) => c.d !== '0' && c.d !== '1')) return once();
  const each = dirs.map((d) => distinct(cand.filter((c) => c.d === d).map((c) => c.path), tol));
  // a direction that runs (94 %) within 1.5 m of the other's lines is on the same centreline
  if (each[1].some((p) => distinct([...each[0], p], 1.5).length === each[0].length)) return once();
  return each.flatMap((ps, i) => ps.map((path) => ({ dir: +dirs[i], path })));
}

const length = (p: [number, number][]) => p.reduce((s, q, i) => (i ? s + distM(p[i - 1][0], p[i - 1][1], q[0], q[1]) : 0), 0);
function segDist(p: [number, number], a: [number, number], b: [number, number]) {
  const kx = 111320 * Math.cos((p[0] * Math.PI) / 180), ky = 110574, ax = (a[1] - p[1]) * kx, ay = (a[0] - p[0]) * ky, dx = (b[1] - a[1]) * kx, dy = (b[0] - a[0]) * ky;
  const l = dx * dx + dy * dy, t = l ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / l)) : 0;
  return Math.hypot(ax + t * dx, ay + t * dy);
}
const near = (p: [number, number], path: [number, number][], tol: number) => path.some((b, i) => i > 0 && segDist(p, path[i - 1], b) < tol);
/** Candidates in order of preference, minus any that an earlier one already covers within `tol` metres. */
export function distinct(cand: [number, number][][], tol: number) {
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

/** A shape without the kinks it takes to pass through each platform's own coordinate: TfNSW's light rail shapes step about 2 m
 *  aside at every stop, one point long, and a tram waiting there stood askew across its track. A point is dropped where it lies
 *  within 1.5 m of a platform (`near`) and more than 0.3 m off the line between its neighbours; a curve keeps its points. */
export function unkink(path: [number, number][], near: (p: [number, number]) => boolean): [number, number][] {
  const out: [number, number][] = [];
  for (let i = 0; i < path.length; i++) {
    const p = path[i], a = out[out.length - 1], b = path[i + 1];
    if (a && b && near(p) && segDist(p, a, b) > 0.3) continue;
    out.push(p);
  }
  return out;
}
/** Whether a point is within `tol` metres of any of the given points, by a grid of about 11 m cells. */
export function nearAny(pts: [number, number][], tol = 1.5) {
  const cell = 1e-4, key = (a: number, b: number) => `${Math.floor(a / cell)},${Math.floor(b / cell)}`, grid = new Map<string, [number, number][]>();
  for (const q of pts) (grid.get(key(q[0], q[1])) ?? grid.set(key(q[0], q[1]), []).get(key(q[0], q[1]))!).push(q);
  return (p: [number, number]) => {
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const q of grid.get(`${Math.floor(p[0] / cell) + i},${Math.floor(p[1] / cell) + j}`) ?? []) if (distM(p[0], p[1], q[0], q[1]) < tol) return true;
    return false;
  };
}

/** Alignments of each public line in one mode's GTFS bundles, keyed by line ("T1", "M1", "L2", "F3"), busiest shapes first. */
export function gtfsShapes(mode: Mode, zips: Buffer[]): TransitShape[] {
  // trips per route, counted by direction and shape ("1\nshape")
  const routes = new Map<string, Route>(), trips = new Map<string, Map<string, number>>(), pts = new Map<string, [number, number, number][]>(), plat: [number, number][] = [];
  for (const zip of zips) {
    const f = unzip(zip, ['routes.txt', 'trips.txt', 'shapes.txt', 'stops.txt']);
    for (const s of csv(f['stops.txt'] ?? '')) if (!+(s.location_type || 0) && +s.stop_lat) plat.push([+s.stop_lat, +s.stop_lon]);
    for (const r of csv(f['routes.txt'] ?? '')) routes.set(r.route_id, { id: r.route_id, line: r.route_short_name.trim(), long: r.route_long_name.trim(), desc: (r.route_desc ?? '').trim(), color: /^[0-9a-f]{6}$/i.test(r.route_color) ? '#' + r.route_color.toUpperCase() : '#888888', type: +r.route_type, agency: r.agency_id });
    for (const t of csv(f['trips.txt'] ?? '')) { if (!t.shape_id) continue; const m = trips.get(t.route_id) ?? trips.set(t.route_id, new Map()).get(t.route_id)!, k = (t.direction_id ?? '').trim() + '\n' + t.shape_id; m.set(k, (m.get(k) ?? 0) + 1); }
    for (const s of csv(f['shapes.txt'] ?? '')) (pts.get(s.shape_id) ?? pts.set(s.shape_id, []).get(s.shape_id)!).push([+s.shape_pt_sequence, +s.shape_pt_lat, +s.shape_pt_lon]);
  }
  const lines = new Map<string, { r: Route; n: number; shapes: Map<string, number> }>();
  for (const [rid, shapes] of trips) {
    const r = routes.get(rid), kind = kindOf(mode, r); if (!r || !kind) continue;
    const L = lines.get(r.line) ?? lines.set(r.line, { r, n: 0, shapes: new Map() }).get(r.line)!, n = [...shapes.values()].reduce((a, b) => a + b, 0);
    if (n > L.n) { L.r = r; L.n = n; } // the line's busiest route variant names it
    for (const [sh, k] of shapes) L.shapes.set(sh, (L.shapes.get(sh) ?? 0) + k);
  }
  const out: TransitShape[] = [], near = nearAny(plat);
  for (const [line, { r, shapes }] of [...lines].sort((a, b) => a[0].localeCompare(b[0], 'en', { numeric: true }))) {
    const kind = kindOf(mode, r)!, byDir = [...shapes].sort((a, b) => b[1] - a[1]).map(([k, n]) => { const [d, sh] = k.split('\n'); return { d, sh, n }; });
    const cand = byDir.flatMap((s) => { const p = (pts.get(s.sh) ?? []).sort((a, b) => a[0] - b[0]).map((q) => [q[1], q[2]] as [number, number]); return clip(kind === 'ferry' ? p : unkink(p, near)).map((path) => ({ d: s.d, path })); });
    for (const a of laid(kind, cand, kind === 'ferry' ? 250 : 70)) out.push({ route: line, color: r.color, name: lineName(r), type: kind, ...a });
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

/** Melbourne's rail and tram shapes keep their tram tunnels and bridges apart from the City Loop's: tools/bake/shapes.py reads
 *  'lightrail' alignments against OSM's tram and light-rail track, 'suburban' and 'intercity' against its railways. */
const PTV_TYPE: Record<string, string> = { '1': 'intercity', '2': 'suburban', '3': 'lightrail' };
/** The route types tools/bake/shapes.py draws as buses. */
const BUS_TYPES = new Set(['3', '700', '701', '702', '704', '714', '715']);
const q = (v: string) => `"${v.replace(/"/g, '""')}"`;

/** One zip of files, deflated (no zip64: the bus file is tens of megabytes). */
export function zipFiles(files: Record<string, string | Buffer>): Buffer {
  const parts: Buffer[] = [], dir: Buffer[] = []; let at = 0;
  for (const [name, text] of Object.entries(files)) {
    const data = Buffer.from(text), body = deflateRawSync(data, { level: 6 }), nm = Buffer.from(name), crc = crc32(data);
    const h = Buffer.alloc(30); h.writeUInt32LE(0x04034b50, 0); h.writeUInt16LE(20, 4); h.writeUInt16LE(0x0800, 6); h.writeUInt16LE(8, 8);
    h.writeUInt32LE(crc, 14); h.writeUInt32LE(body.length, 18); h.writeUInt32LE(data.length, 22); h.writeUInt16LE(nm.length, 26);
    const c = Buffer.alloc(46); c.writeUInt32LE(0x02014b50, 0); c.writeUInt16LE(20, 4); c.writeUInt16LE(20, 6); c.writeUInt16LE(0x0800, 8); c.writeUInt16LE(8, 10);
    c.writeUInt32LE(crc, 16); c.writeUInt32LE(body.length, 20); c.writeUInt32LE(data.length, 24); c.writeUInt16LE(nm.length, 28); c.writeUInt32LE(at, 42);
    parts.push(h, nm, body); dir.push(c, nm); at += 30 + nm.length + body.length;
  }
  const cd = Buffer.concat(dir), e = Buffer.alloc(22); e.writeUInt32LE(0x06054b50, 0); e.writeUInt16LE(dir.length / 2, 8); e.writeUInt16LE(dir.length / 2, 10);
  e.writeUInt32LE(cd.length, 12); e.writeUInt32LE(at, 16);
  return Buffer.concat([...parts, cd, e]);
}

/** Melbourne, from Transport Victoria's open timetable (a zip of one GTFS zip per mode, no key): the alignments of every Metro
 *  Trains line, V/Line corridor and tram route, keyed as the vehicles label them ("Frankston", "Ballarat", "96"), busiest shapes
 *  first. With `bus`, also writes there a flat GTFS of the bus routes that enter the city (metropolitan and town buses, SkyBus),
 *  for tools/bake/shapes.py, which reads a city's buses from misc/gtfs.zip but cannot open a zip of zips. */
export async function ptvShapes(outer: string, bus?: string): Promise<TransitShape[]> {
  const out: TransitShape[] = [], B = { routes: [] as string[], trips: [] as string[], shapes: [] as string[] };
  await ptv.eachFolder(outer, bus ? ['1', '2', '3', '4', '6', '11'] : ['1', '2', '3'], join(dirname(outer), 'ptv-work'), async (f, file, entries) => {
    const read = (n: string, row: (g: (c: string) => string) => void) => ptv.eachRow(ptv.entryStream(file, ptv.member(entries, n, file)), row);
    const lines = new Map<string, ptv.Line>(), raw = new Map<string, string[]>();
    await read('routes.txt', (g) => {
      const r = { route_id: g('route_id'), route_short_name: g('route_short_name'), route_long_name: g('route_long_name'), route_color: g('route_color'), route_text_color: g('route_text_color'), route_type: g('route_type') };
      lines.set(r.route_id, ptv.lineOf(r, f)); raw.set(r.route_id, [r.route_id, g('agency_id'), r.route_short_name, r.route_long_name, r.route_type, r.route_color, r.route_text_color]);
    });
    if (PTV_TYPE[f]) {
      // trips per shape for each line, and the line's busiest route to name and colour it
      const use = new Map<string, Map<string, number>>(), best = new Map<string, { l: ptv.Line; n: number }>(), per = new Map<string, number>(), plat: [number, number][] = [];
      await read('stops.txt', (g) => { if (!+(g('location_type') || 0) && +g('stop_lat')) plat.push([+g('stop_lat'), +g('stop_lon')]); });
      const near = nearAny(plat);
      await read('trips.txt', (g) => {
        const l = lines.get(g('route_id')), sh = g('shape_id'); if (!l || !sh || ptv.isReplacement(l)) return;
        const k = ptv.lineKey(l), m = use.get(k) ?? use.set(k, new Map()).get(k)!, ds = g('direction_id').trim() + '\n' + sh; m.set(ds, (m.get(ds) ?? 0) + 1);
        const n = (per.get(l.id) ?? 0) + 1; per.set(l.id, n); if (n > (best.get(k)?.n ?? 0)) best.set(k, { l, n });
      });
      const want = new Set([...use.values()].flatMap((m) => [...m.keys()].map((ds) => ds.split('\n')[1]))), pts = new Map<string, number[]>();
      await read('shapes.txt', (g) => { const sh = g('shape_id'); if (want.has(sh)) (pts.get(sh) ?? pts.set(sh, []).get(sh)!).push(+g('shape_pt_sequence'), +g('shape_pt_lat'), +g('shape_pt_lon')); });
      const path = (sh: string) => { const a = pts.get(sh) ?? [], ix = [...Array(a.length / 3).keys()].sort((x, y) => a[x * 3] - a[y * 3]); return ix.map((i) => [a[i * 3 + 1], a[i * 3 + 2]] as [number, number]); };
      for (const [k, m] of [...use].sort((a, b) => a[0].localeCompare(b[0], 'en', { numeric: true }))) {
        const l = best.get(k)!.l, byDir = [...m].sort((a, b) => b[1] - a[1]).map(([ds]) => ds.split('\n'));
        const seen = new Set<string>(), cand = byDir.flatMap(([d, sh]) => clip(unkink(path(sh), near)).map((p) => ({ d, path: p })))
          .filter(({ d, path: r }) => { const id = `${d}:${r.length}:${r[0]}:${r[r.length >> 1]}:${r[r.length - 1]}`; return !seen.has(id) && !!seen.add(id); });
        for (const a of laid(PTV_TYPE[f], cand, 70)) out.push({ route: k, color: l.color, name: ptv.lineName(l), type: PTV_TYPE[f], ...a });
      }
      return;
    }
    // buses: each route and direction's four busiest shapes, as shapes.py chooses them, where they enter the city
    const isBus = (id: string) => BUS_TYPES.has(raw.get(id)?.[4] ?? ''), trips: string[][] = [], use = new Map<string, Map<string, number>>();
    await read('trips.txt', (g) => {
      const r = g('route_id'), sh = g('shape_id'), d = g('direction_id') || '0'; if (!sh || !isBus(r)) return;
      trips.push([r, g('service_id'), g('trip_id'), sh, g('trip_headsign'), d]);
      const k = r + '\n' + d, m = use.get(k) ?? use.set(k, new Map()).get(k)!; m.set(sh, (m.get(sh) ?? 0) + 1);
    });
    const top = new Set([...use.values()].flatMap((m) => [...m].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([sh]) => sh)));
    const rows = new Map<string, string[]>(), here = new Set<string>();
    await read('shapes.txt', (g) => {
      const sh = g('shape_id'); if (!top.has(sh)) return;
      const lat = g('shape_pt_lat'), lon = g('shape_pt_lon'); if (inBounds(+lat, +lon, 0.03)) here.add(sh);
      (rows.get(sh) ?? rows.set(sh, []).get(sh)!).push([sh, lat, lon, g('shape_pt_sequence'), g('shape_dist_traveled')].map(q).join(','));
    });
    const kept = trips.filter((t) => here.has(t[3])), routes = new Set(kept.map((t) => t[0]));
    for (const t of kept) B.trips.push(t.map(q).join(','));
    for (const sh of here) B.shapes.push(...rows.get(sh)!);
    for (const r of routes) B.routes.push(raw.get(r)!.map(q).join(','));
    console.log(`folder ${f}: ${routes.size} bus routes, ${here.size} shapes and ${kept.length} trips enter the city`);
  });
  if (bus) {
    const z = zipFiles({
      'routes.txt': ['route_id,agency_id,route_short_name,route_long_name,route_type,route_color,route_text_color', ...B.routes].join('\n') + '\n',
      'trips.txt': ['route_id,service_id,trip_id,shape_id,trip_headsign,direction_id', ...B.trips].join('\n') + '\n',
      'shapes.txt': ['shape_id,shape_pt_lat,shape_pt_lon,shape_pt_sequence,shape_dist_traveled', ...B.shapes].join('\n') + '\n',
    });
    mkdirSync(dirname(bus), { recursive: true }); writeFileSync(bus + '.part', z); renameSync(bus + '.part', bus);
    console.log(`wrote ${bus}: ${B.routes.length} bus routes, ${(z.length / 1e6).toFixed(1)} MB`);
  }
  return out;
}

// `npx tsx server/src/adapters/transit/_shapes.ts [bus-gtfs.zip]` refreshes data/<id>/transit-shapes.json for the city CITY names.
// In Sydney (TFNSW_API_KEY in .env) a path also saves TfNSW's bus timetable there, for tools/bake/shapes.py's bus routes.
// In Melbourne no key is needed: Transport Victoria's timetable is kept in .geo/melbourne/misc/ptv-gtfs.zip (asked for again with
// If-Modified-Since each run), and a path gets a bus timetable cut from it (ptvShapes).
if (process.argv[1]?.endsWith('_shapes.ts')) {
  const { loadEnv } = await import('../../core/env.ts'); loadEnv();
  const ua = process.env.USER_AGENT || 'open-data-client/1.0', tf = CITY.transit === 'Transport for NSW';
  const get = async (url: string, o: { headers?: Record<string, string>; timeoutMs?: number } = {}) => { const r = await fetch(url, { headers: { 'user-agent': ua, ...o.headers }, signal: AbortSignal.timeout(o.timeoutMs ?? 120e3) }); if (!r.ok) throw new Error(`HTTP ${r.status} ${new URL(url).pathname}`); return r; };
  const buffer = async (url: string, o?: { headers?: Record<string, string>; timeoutMs?: number }) => Buffer.from(await (await get(url, o)).arrayBuffer());
  const json = async (url: string) => (await get(url)).json() as any;
  const vic = CITY.stateCode === 'AU-VIC', timetable = join(ROOT, '.geo', CITY.id, 'misc', 'ptv-gtfs.zip');
  if (vic && await ptv.fetchFile(ptv.TIMETABLE_URL, timetable, { timeoutMs: 30 * 60e3 })) console.log('downloaded', timetable);
  const shapes = vic ? await ptvShapes(timetable, process.argv[2]) : tf ? await tfnswShapes({ buffer, secret: (k) => process.env[k] }) : await transitShapes({ json }), file = SHAPES;
  mkdirSync(dirname(file), { recursive: true }); writeFileSync(file, JSON.stringify(shapes));
  for (const s of shapes) console.log(s.type.padEnd(10), s.route.padEnd(18), String(s.dir ?? '-'), String(s.path.length).padStart(5), 'pts', (length(s.path) / 1000).toFixed(1), 'km');
  console.log('wrote', file);
  const bus = process.argv[2];
  if (tf && bus) {
    const key = process.env.TFNSW_API_KEY; if (!key) throw new Error('TFNSW_API_KEY is not set');
    const r = await get(TFNSW + '/v1/gtfs/schedule/buses', { headers: { authorization: 'apikey ' + key }, timeoutMs: 900e3 });
    mkdirSync(dirname(bus), { recursive: true }); await pipeline(Readable.fromWeb(r.body as any), createWriteStream(bus + '.part')); renameSync(bus + '.part', bus);
    console.log('saved the bus timetable to', bus);
  }
}
