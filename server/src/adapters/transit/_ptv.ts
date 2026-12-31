import { closeSync, createReadStream, createWriteStream, existsSync, fstatSync, mkdirSync, openSync, readSync, renameSync, rmSync, statSync, utimesSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { createInterface } from 'node:readline';
import { Readable, Transform } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import { createInflateRaw } from 'node:zlib';
import { HttpError, type AdapterContext } from '../../core/adapter.ts';
import { userAgent } from '../../core/http.ts';
import { dataDir } from '../../core/paths.ts';
import { inBounds, type EntityKind } from '../../../../shared/model.ts';

/** Transport Victoria. The timetable for every mode is open (data.ptv.vic.gov.au, no key; CC BY 4.0): a zip holding one
 *  google_transit.zip per mode. The live feeds are GTFS-realtime on the open data portal behind a free key, sent as the header
 *  KeyId (the portal's OpenAPI files still name Ocp-Apim-Subscription-Key, from a platform closed in September 2025: wrong).
 *  docs/MELBOURNE_SOURCES.md, "Transit", has what was checked. Shared by the tv-gtfsr-* adapters and, for the bake, _shapes.ts. */
export const TIMETABLE_URL = 'https://data.ptv.vic.gov.au/downloads/gtfs.zip';
export const TV = 'https://api.opendata.transport.vic.gov.au/opendata/public-transport/gtfs/realtime/v1';

/** The four realtime feeds, as the portal names them in its paths. */
export type Mode = 'metro' | 'tram' | 'bus' | 'vline';
/** The timetable's folders that hold each feed's routes: 1 regional (V/Line) train, 2 metropolitan train, 3 tram, 4 metropolitan
 *  and town bus, 6 regional bus, 11 SkyBus. Folders 5 (coach) and 10 (interstate) have no positions. */
export const FOLDERS: Record<Mode, readonly string[]> = { vline: ['1'], metro: ['2'], tram: ['3'], bus: ['4', '6', '11'] };
export const ALL_FOLDERS = ['1', '2', '3', '4', '6', '11'];

// ---- the network's own names ---------------------------------------------------------------------

/** One route of the timetable. `folder` says which mode's folder it came from. */
export interface Line { id: string; folder: string; short: string; long: string; color: string; textColor: string; type: number }

const hex = (s: string | undefined) => (/^[0-9a-f]{6}$/i.test(s ?? '') ? '#' + s!.toUpperCase() : undefined);
/** Transport Victoria's colours where a route gives none: V/Line purple, metropolitan blue, tram green, bus orange. */
export const COLOR: Record<string, string> = { '1': '#8F1A95', '2': '#0072CE', '3': '#78BE20', '4': '#FF8200', '6': '#FF8200', '11': '#ED1C24' };
export function lineOf(r: Record<string, string>, folder: string): Line {
  const clean = (s: string | undefined) => (s ?? '').replace(/\s+/g, ' ').trim();
  return { id: r.route_id, folder, short: clean(r.route_short_name), long: clean(r.route_long_name), color: hex(r.route_color) ?? COLOR[folder] ?? '#888888', textColor: hex(r.route_text_color) ?? '#FFFFFF', type: +r.route_type };
}

/** Buses that stand in for trains share route_type 400 with the trains; their ids end in -R ("aus:vic:vic-02-ALM-R:"). */
export const isReplacement = (l: Line) => l.folder === '2' && /-R:?$/.test(l.id);
/** What runs on a line, as the map draws it. */
export function kindOf(l: Line): EntityKind {
  if (isReplacement(l)) return 'bus';
  return l.folder === '1' ? 'intercity' : l.folder === '2' ? 'suburban' : l.folder === '3' ? 'tram' : 'bus';
}
/** The operator or service, as the item panel names it above the line. */
export function serviceOf(l: Line): string {
  if (isReplacement(l)) return 'Metro Trains';
  return ({ '1': 'V/Line', '2': 'Metro Trains', '3': 'Tram', '11': 'SkyBus' } as Record<string, string>)[l.folder] ?? 'Bus';
}
/** The name a rider uses: "Frankston Line", "Route 96", "Ballarat Line", "Route 200", "SkyBus - Melbourne Airport - Melbourne City".
 *  V/Line's routes are grouped by corridor ("Ballarat" carries the Ararat and Maryborough trains), so its lines are named by that. */
export function lineName(l: Line): string {
  if (isReplacement(l)) return l.long ? `${l.long} replacement bus` : 'Replacement bus';
  if (l.folder === '1') return l.short ? `${l.short} Line` : l.long;
  if (l.folder === '2') return l.long || l.short;
  return l.short ? `Route ${l.short}` : l.long.replace(/^Skybus\b/, 'SkyBus');
}
/** The key a line's track has in the bake's route shapes, which is also the label a train or tram keeps in the history
 *  (web/src/ui/clock.ts finds the track by it): the line ("Frankston", "Ballarat") or tram route ("96"). Buses are keyed by
 *  route id, as tools/bake/shapes.py keys their routes. */
export const lineKey = (l: Line) => (kindOf(l) === 'bus' ? l.id : l.short || l.id);

/** A key that a route id and the trip ids of its trips have in common, so a vehicle whose feed gives one and not the other can
 *  still be named. Checked against every trip in the timetable (tests/vic-transit.test.ts):
 *    route aus:vic:vic-02-ALM:  trip 02-ALM--1-T2-2302         → 2:ALM     (trains and trams; -R marks a replacement bus)
 *    route 14-200-aus-1         trip 14-200--1-MF10-200570     → bus:14-200
 *    route 21-695-F-aus-1       trip 21-695-F-1-Sat1-10        → bus:21-695-F  (a route's lettered variant)
 *    route 11-SKY-vpt-1         trip 100.T0.11-SKY-vpt-1.1.H   → 11-SKY-vpt-1 */
export function idKey(id: string | undefined): string | undefined {
  if (!id) return undefined;
  let m = /^aus:vic:vic-0?([1-3])-([A-Za-z0-9]+(?:-R)?):$/.exec(id); if (m) return `${m[1]}:${m[2]}`;
  m = /^0([1-3])-([A-Za-z0-9]+)-(R?)-/.exec(id); if (m) return `${m[1]}:${m[2]}${m[3] ? '-R' : ''}`;
  m = /^(\d+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)?)-aus-\d+$/.exec(id); if (m) return 'bus:' + m[1];
  m = /^(\d+-[A-Za-z0-9]+)-([A-Za-z0-9]*)-\d+-/.exec(id); if (m) return `bus:${m[1]}${m[2] ? '-' + m[2] : ''}`;
  m = /(?:^|\.)(\d+-[A-Za-z0-9]+-vpt-\d+)(?:\.|$)/.exec(id); if (m) return m[1];
  return undefined;
}

/** A stop's public name: "Flinders Street Station" for "Flinders Street Railway Station", and a tram stop with its number as
 *  the signs give it, "Glenferrie Rd/Wattletree Rd (stop 45)" for "Glenferrie Rd/Wattletree Rd #45". */
export function stopLabel(name: string): string {
  const m = /^(.*?)\s*#(\w+)$/.exec(name);
  return m ? `${m[1]} (stop ${m[2]})` : name.replace(/ Railway Station$/, ' Station');
}

/** GTFS-realtime VehiclePosition enums, as the item panel reads them (web/src/ui/app.ts). */
export const STATUS = ['INCOMING_AT', 'STOPPED_AT', 'IN_TRANSIT_TO'];
export const OCCUPANCY = ['EMPTY', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY', 'CRUSHED_STANDING_ROOM_ONLY', 'FULL', 'NOT_ACCEPTING_PASSENGERS'];

// ---- the timetable on disk -----------------------------------------------------------------------

/** Fetch `url` into `file` unless the copy there is as new (If-Modified-Since, from the file's time, which is set to the
 *  server's Last-Modified). Streams to disk; returns whether the file changed. */
export async function fetchFile(url: string, file: string, o: { signal?: AbortSignal; timeoutMs?: number; maxBytes?: number } = {}): Promise<boolean> {
  const headers: Record<string, string> = { 'user-agent': userAgent() };
  if (existsSync(file)) headers['if-modified-since'] = statSync(file).mtime.toUTCString();
  const signals = [AbortSignal.timeout(o.timeoutMs ?? 20 * 60e3)]; if (o.signal) signals.push(o.signal);
  const r = await fetch(url, { headers, signal: AbortSignal.any(signals) });
  if (r.status === 304) { await r.body?.cancel(); return false; }
  if (!r.ok || !r.body) { await r.body?.cancel(); throw new HttpError(r.status, url); }
  mkdirSync(dirname(file), { recursive: true });
  const max = o.maxBytes ?? 800e6; let n = 0;
  const cap = new Transform({ transform(c, _e, cb) { n += c.length; cb(n > max ? new Error(`more than ${max} bytes from ${new URL(url).host}`) : null, c); } });
  await pipeline(Readable.fromWeb(r.body as any), cap, createWriteStream(file + '.part'));
  renameSync(file + '.part', file);
  const lm = Date.parse(r.headers.get('last-modified') ?? ''); if (lm) utimesSync(file, new Date(), new Date(lm));
  return true;
}

export interface ZipEntry { name: string; method: number; csize: number; size: number; offset: number }
/** A zip file's table of contents, read from its end without loading the rest. The outer timetable zip uses zip64 records. */
export function zipEntries(file: string): ZipEntry[] {
  const fd = openSync(file, 'r');
  try {
    const len = fstatSync(fd).size, tail = Buffer.alloc(Math.min(len, 65_557)); readSync(fd, tail, 0, tail.length, len - tail.length);
    let e = tail.length - 22; while (e >= 0 && tail.readUInt32LE(e) !== 0x06054b50) e--;
    if (e < 0) throw new Error('not a zip file: ' + file);
    let n = tail.readUInt16LE(e + 10), size = tail.readUInt32LE(e + 12), at = tail.readUInt32LE(e + 16);
    if (e >= 20 && tail.readUInt32LE(e - 20) === 0x07064b50) {
      const z = Buffer.alloc(56); readSync(fd, z, 0, 56, Number(tail.readBigUInt64LE(e - 12)));
      if (z.readUInt32LE(0) === 0x06064b50) { n = Number(z.readBigUInt64LE(32)); size = Number(z.readBigUInt64LE(40)); at = Number(z.readBigUInt64LE(48)); }
    }
    const cd = Buffer.alloc(size); readSync(fd, cd, 0, size, at);
    const out: ZipEntry[] = [];
    for (let p = 0, k = 0; k < n && p + 46 <= cd.length && cd.readUInt32LE(p) === 0x02014b50; k++) {
      const method = cd.readUInt16LE(p + 10), nl = cd.readUInt16LE(p + 28), xl = cd.readUInt16LE(p + 30), cl = cd.readUInt16LE(p + 32);
      let csize = cd.readUInt32LE(p + 20), usize = cd.readUInt32LE(p + 24), off = cd.readUInt32LE(p + 42);
      // the zip64 extra field holds, in this order, those of the three that the header gives as 0xFFFFFFFF
      for (let x = p + 46 + nl; x + 4 <= p + 46 + nl + xl;) {
        const id = cd.readUInt16LE(x), l = cd.readUInt16LE(x + 2);
        if (id === 1) { let q = x + 4; const big = () => { const v = Number(cd.readBigUInt64LE(q)); q += 8; return v; }; if (usize === 0xffffffff) usize = big(); if (csize === 0xffffffff) csize = big(); if (off === 0xffffffff) off = big(); }
        x += 4 + l;
      }
      out.push({ name: cd.toString('utf8', p + 46, p + 46 + nl), method, csize, size: usize, offset: off });
      p += 46 + nl + xl + cl;
    }
    return out;
  } finally { closeSync(fd); }
}
/** One member's contents as a stream. */
export function entryStream(file: string, e: ZipEntry): Readable {
  const fd = openSync(file, 'r'), h = Buffer.alloc(30);
  try { readSync(fd, h, 0, 30, e.offset); } finally { closeSync(fd); }
  if (h.readUInt32LE(0) !== 0x04034b50) throw new Error(`bad zip entry ${e.name} in ${file}`);
  const start = e.offset + 30 + h.readUInt16LE(26) + h.readUInt16LE(28);
  const raw = createReadStream(file, { start, end: start + Math.max(0, e.csize - 1) });
  if (e.method === 0) return raw;
  if (e.method !== 8) throw new Error(`zip method ${e.method} in ${e.name}`);
  const inf = createInflateRaw(); raw.on('error', (err) => inf.destroy(err)); return raw.pipe(inf);
}
export function member(entries: ZipEntry[], name: string, file: string): ZipEntry {
  const e = entries.find((x) => x.name === name); if (!e) throw new Error(`no ${name} in ${file}`); return e;
}

/** Split one CSV line (quoted fields with "" for a quote; Transport Victoria's files put no line breaks inside a field). */
export function splitCsv(s: string): string[] {
  const out: string[] = []; let i = 0;
  while (i <= s.length) {
    if (s[i] === '"') {
      let v = ''; i++;
      for (;;) { const j = s.indexOf('"', i); if (j < 0) { v += s.slice(i); i = s.length; break; } v += s.slice(i, j); if (s[j + 1] === '"') { v += '"'; i = j + 2; } else { i = j + 1; break; } }
      out.push(v); i++;
    } else { const j = s.indexOf(',', i); if (j < 0) { out.push(s.slice(i)); break; } out.push(s.slice(i, j)); i = j + 1; }
  }
  return out;
}
/** Call `row` for each line of a CSV stream with a getter by column name, one line at a time. */
export async function eachRow(stream: Readable, row: (get: (col: string) => string) => void): Promise<number> {
  let cols: Map<string, number> | undefined, f: string[] = [], n = 0;
  const get = (c: string) => { const i = cols!.get(c); return i == null ? '' : (f[i] ?? ''); };
  for await (const line of createInterface({ input: stream, crlfDelay: Infinity })) {
    if (!line) continue;
    f = splitCsv(line);
    if (!cols) { cols = new Map(f.map((h, i) => [h.trim().replace(/^﻿/, ''), i])); continue; }
    row(get); n++;
  }
  return n;
}

/** Unpack each named folder's google_transit.zip from the timetable into `dir` (folder 2 → dir/2.zip), and call `use` with
 *  each; the unpacked copies, and `dir`, are removed afterwards. Inner zips are deflated inside the outer one, so each is read whole once. */
export async function eachFolder(outer: string, folders: readonly string[], dir: string, use: (folder: string, file: string, entries: ZipEntry[]) => Promise<void>): Promise<void> {
  const top = zipEntries(outer); mkdirSync(dir, { recursive: true });
  for (const f of folders) {
    const e = member(top, `${f}/google_transit.zip`, outer), file = join(dir, `${f}.zip`);
    await pipeline(entryStream(outer, e), createWriteStream(file));
    try { await use(f, file, zipEntries(file)); } finally { rmSync(file, { force: true }); }
  }
  rmSync(dir, { recursive: true, force: true });
}

// ---- the timetable in the server -----------------------------------------------------------------

export interface Stop { name: string; lat: number; lon: number; parent: string }
/** What the live feeds need from the timetable: every route, each trip's route and destination, and the stops in the city. */
export interface Timetable {
  lines: Map<string, Line>;
  /** trip id → index into `legs` */
  trips: Map<string, number>;
  legs: { line: Line; to: string }[];
  /** idKey → line, and "<folder>:<short name>" where that is unique */
  keys: Map<string, Line>;
  stops: Map<string, Stop>;
  /** the timetable's Last-Modified, and when it was read */
  version: string; at: number;
}
export const emptyTimetable = (): Timetable => ({ lines: new Map(), trips: new Map(), legs: [], keys: new Map(), stops: new Map(), version: '', at: Date.now() });

/** Read routes, trips and stops from the timetable's folders (stop_times.txt and shapes.txt are never read). */
export async function readTimetable(outer: string, work: string, folders: readonly string[] = ALL_FOLDERS): Promise<Timetable> {
  const tt = emptyTimetable(), legOf = new Map<string, number>(), shorts = new Map<string, Line | null>();
  await eachFolder(outer, folders, work, async (f, file, entries) => {
    await eachRow(entryStream(file, member(entries, 'routes.txt', file)), (g) => {
      const l = lineOf({ route_id: g('route_id'), route_short_name: g('route_short_name'), route_long_name: g('route_long_name'), route_color: g('route_color'), route_text_color: g('route_text_color'), route_type: g('route_type') }, f);
      if (!l.id) return; tt.lines.set(l.id, l);
      const k = idKey(l.id); if (k) tt.keys.set(k, l);
      if (l.short && !isReplacement(l)) { const s = `${f}:${l.short}`; shorts.set(s, shorts.has(s) ? null : l); }
    });
    await eachRow(entryStream(file, member(entries, 'trips.txt', file)), (g) => {
      const line = tt.lines.get(g('route_id')), id = g('trip_id'); if (!line || !id) return;
      const to = g('trip_headsign').trim(), lk = line.id + '\n' + to; let i = legOf.get(lk);
      if (i == null) { i = tt.legs.length; tt.legs.push({ line, to }); legOf.set(lk, i); }
      tt.trips.set(id, i);
    });
    if (entries.some((e) => e.name === 'stops.txt')) await eachRow(entryStream(file, member(entries, 'stops.txt', file)), (g) => {
      const lat = +g('stop_lat'), lon = +g('stop_lon'); if (!lat || !lon || !inBounds(lat, lon, 0.1)) return;
      tt.stops.set(g('stop_id'), { name: g('stop_name').trim(), lat, lon, parent: g('parent_station') });
    });
  });
  for (const [s, l] of shorts) if (l && !tt.keys.has(s)) tt.keys.set(s, l);
  if (!tt.lines.size) throw new Error('no routes in the Victorian timetable');
  tt.version = statSync(outer).mtime.toISOString(); tt.at = Date.now();
  return tt;
}

/** The line a vehicle or alert names, by its route id, its trip, or failing those the key both ids share (`idKey`); for the
 *  train and tram feeds a bare line code or route number ("ALM", "109") is tried in the feed's own folder. */
export function findLine(tt: Timetable, mode: Mode, route?: string, trip?: string): Line | undefined {
  const leg = trip != null ? tt.trips.get(trip) : undefined;
  const k = (id?: string) => { const x = idKey(id); return x ? tt.keys.get(x) : undefined; };
  const bare = (id?: string) => (id && mode !== 'bus' && /^[A-Za-z0-9]+$/.test(id) ? tt.keys.get(`${FOLDERS[mode][0]}:${id}`) : undefined);
  return (route ? tt.lines.get(route) : undefined) ?? (leg != null ? tt.legs[leg].line : undefined) ?? k(route) ?? k(trip) ?? bare(route);
}
/** Where a trip is going, as its trains, trams and buses show it. */
export const headsign = (tt: Timetable | undefined, trip?: string) => { const i = trip != null ? tt?.trips.get(trip) : undefined; return i == null ? undefined : tt!.legs[i].to || undefined; };
/** A stop's public name: its station rather than the platform. */
export function stopName(tt: Timetable | undefined, id: string | undefined): string | undefined {
  const s = id ? tt?.stops.get(id) : undefined; if (!s) return undefined;
  return stopLabel((s.parent && tt!.stops.get(s.parent)?.name) || s.name);
}

const files = () => join(dataDir(), 'ptv-gtfs');
let have: Timetable | undefined, loading: Promise<Timetable> | undefined, failed: { at: number; e: unknown } | undefined;
/** The timetable, shared by every Victorian feed in the process. The 275 MB file is kept in the history folder (data/<id>/ptv-gtfs/)
 *  and asked for again every twelve hours with If-Modified-Since, so it is downloaded only when Transport Victoria publishes a new one
 *  (weekly or so); a failed attempt is not repeated for ten minutes. Only a feed with its key polls, so without one nothing is fetched. */
export async function timetable(ctx: Pick<AdapterContext, 'log'> & Partial<Pick<AdapterContext, 'signal'>>): Promise<Timetable> {
  if (have && Date.now() - have.at < 12 * 3600e3) return have;
  if (failed && Date.now() - failed.at < 10 * 60e3) { if (have) return have; throw failed.e; }
  loading ??= (async () => {
    const dir = files(), zip = join(dir, 'gtfs.zip'), t0 = Date.now();
    const changed = await fetchFile(TIMETABLE_URL, zip, { signal: ctx.signal });
    if (have && !changed) { have.at = Date.now(); return have; }
    const tt = await readTimetable(zip, join(dir, 'work'));
    ctx.log(`timetable of ${tt.version.slice(0, 10)}${changed ? ', downloaded,' : ''} read in ${Math.round((Date.now() - t0) / 1000)} s: ${tt.lines.size} routes, ${tt.trips.size} trips, ${tt.stops.size} stops in the city`);
    return tt;
  })().then((x) => { have = x; failed = undefined; return x; }, (e) => { failed = { at: Date.now(), e }; throw e; }).finally(() => { loading = undefined; });
  try { return await loading; } catch (e) { if (have) return have; throw new Error(`timetable: ${(e as Error)?.message ?? e}`); }
}

// ---- which trams the feed has --------------------------------------------------------------------

let trams: { at: number; cars: Set<string> } | undefined; const told: (() => void)[] = [];
/** The tram feed's fleet numbers, given at each poll, for the source that fills in the rest (tramtracker.ts). */
export function hearTrams(cars: Iterable<string>, at = Date.now()) { trams = { at, cars: new Set(cars) }; for (const f of told) f(); }
/** Call `f` whenever the feed has given a new list. */
export const onTrams = (f: () => void) => { told.push(f); };
export const tramsHeard = () => !!trams;
/** The trams the feed has on the map now: its last list, for as long as those stay on the map without another. */
export const reportedTrams = (now = Date.now()): ReadonlySet<string> => (trams && now - trams.at < TRAM_STAYS ? trams.cars : new Set());
/** How long a vehicle stays on the map after the feed last gave it. */
export const TRAM_STAYS = 5 * 60e3;

// ---- the live feeds ------------------------------------------------------------------------------

export type Getter = Pick<AdapterContext, 'buffer'> & Partial<Pick<AdapterContext, 'secret'>>;
let gate: Promise<unknown> = Promise.resolve(), next = 0;
/** The portal allows 20 to 27 calls a minute per feed and caches each answer 30 s; every Victorian adapter in the process starts
 *  at most two requests a second between them. */
const turn = () => (gate = gate.then(async () => { const w = next - Date.now(); if (w > 0) await new Promise((r) => setTimeout(r, w)); next = Math.max(Date.now(), next) + 500; }));
/** One GTFS-realtime feed, e.g. tv(ctx, '/tram/vehicle-positions'). */
export async function tv(ctx: Getter, path: string): Promise<Buffer> {
  const key = ctx.secret?.('TRANSPORT_VIC_KEY'); if (!key) throw new Error('TRANSPORT_VIC_KEY is not set');
  await turn();
  return ctx.buffer(TV + path, { headers: { KeyId: key, accept: 'application/x-protobuf, application/octet-stream, */*' }, timeoutMs: 30e3 });
}
