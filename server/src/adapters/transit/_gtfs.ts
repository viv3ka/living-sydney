import { inflateRawSync } from 'node:zlib';
import { csv, plain } from '../../core/adapter.ts';
import type { CityEvent } from '../../../../shared/model.ts';

/** Just enough protobuf for GTFS-realtime: fields by number, each a list of varints, 32/64-bit values or byte slices. */
type Field = number | Buffer;
export function pb(buf: Buffer): Map<number, Field[]> {
  const out = new Map<number, Field[]>(); let i = 0;
  const varint = () => { let r = 0, m = 1, b; do { if (i >= buf.length) throw new Error('truncated protobuf'); b = buf[i++]; r += (b & 127) * m; m *= 128; } while (b & 128); return r; };
  while (i < buf.length) {
    const tag = varint(), no = Math.floor(tag / 8), wt = tag & 7; let v: Field;
    if (wt === 0) v = varint();
    else if (wt === 1) { v = buf.subarray(i, i + 8); i += 8; }
    else if (wt === 2) { const n = varint(); if (i + n > buf.length) throw new Error('truncated protobuf'); v = buf.subarray(i, i + n); i += n; }
    else if (wt === 5) { v = buf.readFloatLE(i); i += 4; }
    else throw new Error('bad protobuf wire type ' + wt);
    (out.get(no) ?? out.set(no, []).get(no)!).push(v);
  }
  return out;
}
export type Msg = Map<number, Field[]>;
export const msg = (m: Msg | undefined, n: number) => { const v = m?.get(n)?.[0]; return Buffer.isBuffer(v) ? pb(v) : undefined; };
export const msgs = (m: Msg | undefined, n: number) => (m?.get(n) ?? []).filter(Buffer.isBuffer).map((v) => pb(v as Buffer));
export const str = (m: Msg | undefined, n: number) => { const v = m?.get(n)?.[0]; return Buffer.isBuffer(v) ? v.toString('utf8') : undefined; };
export const num = (m: Msg | undefined, n: number) => { const v = m?.get(n)?.[0]; return typeof v === 'number' ? v : undefined; };

// GTFS-realtime Alert enums
export const EFFECT = ['', 'no service', 'reduced service', 'significant delays', 'detour', 'additional service', 'modified service', 'other effect', 'unknown effect', 'stop moved', 'no effect', 'accessibility issue'];
export const CAUSE = ['', 'unknown cause', 'other cause', 'technical problem', 'industrial action', 'demonstration', 'accident', 'holiday', 'weather', 'maintenance', 'construction', 'police activity', 'medical emergency'];

/** English text of a TranslatedString (the plain one, not en/html). */
export const text = (m: Msg | undefined) => { const t = msgs(m, 1); return str(t.find((x) => (str(x, 2) ?? 'en') === 'en') ?? t[0], 1); };
/** Long notices are cut at the end of their first sentence. */
export const headline = (h: string) => { const s = plain(h, 400); return s.length <= 140 ? s : plain(/^.{30,160}?[.!?](?=\s)/.exec(s)?.[0] ?? s, 160).replace(/\.$/, ''); };

/** For feeds that give no severity (TfNSW's; Transport Victoria's, as far as anyone has seen): fixed-guideway trouble outranks bus trouble, and planned work matters only once it has begun. */
export function severity(effect: number, rail: boolean, title: string, start: number | undefined, now = Date.now()): CityEvent['severity'] {
  const fresh = start == null || now - start < 3 * 86400e3;
  switch (effect) {
    case 1: return rail ? (fresh ? 3 : 2) : 1;
    case 2: case 3: return rail ? 2 : 1;
    case 6: return rail ? (/buses replace|do not run|no (trains|services)/i.test(title) ? (fresh ? 2 : 1) : 1) : 0;
    case 11: return 1;
    default: return 0;
  }
}

export interface RtVehicle { id: string; label?: string; trip?: string; route?: string; dir?: number; lat: number; lon: number; bearing?: number; speed?: number; t?: number; status?: number; stop?: string; occupancy?: number }
/** GTFS-realtime VehiclePositions. */
export function vehiclePositions(buf: Buffer): { t?: number; vehicles: RtVehicle[] } {
  const feed = pb(buf), head = msg(feed, 1), vehicles: RtVehicle[] = [];
  for (const e of feed.get(2) ?? []) {
    if (!Buffer.isBuffer(e)) continue;
    const ent = pb(e), v = msg(ent, 4), pos = msg(v, 2), trip = msg(v, 1), desc = msg(v, 8);
    const lat = num(pos, 1), lon = num(pos, 2); if (lat == null || lon == null || (!lat && !lon)) continue;
    const t = num(v, 5);
    vehicles.push({
      id: str(desc, 1) ?? str(ent, 1) ?? '', label: str(desc, 2), trip: str(trip, 1), route: str(trip, 5), dir: num(trip, 6), lat, lon, bearing: num(pos, 3), speed: num(pos, 5),
      t: t ? t * 1000 : undefined, status: num(v, 4), stop: str(v, 7), occupancy: num(v, 9),
    });
  }
  const t = num(head, 3);
  return { t: t ? t * 1000 : undefined, vehicles };
}

/** Read selected files from a GTFS zip (central directory, stored or deflated; no zip64). */
export function unzip(buf: Buffer, names: string[]): Record<string, string> {
  const out: Record<string, string> = {};
  let e = buf.length - 22; while (e >= 0 && buf.readUInt32LE(e) !== 0x06054b50) e--;
  if (e < 0) throw new Error('not a zip file');
  let p = buf.readUInt32LE(e + 16); const n = buf.readUInt16LE(e + 10);
  for (let k = 0; k < n && buf.readUInt32LE(p) === 0x02014b50; k++) {
    const method = buf.readUInt16LE(p + 10), size = buf.readUInt32LE(p + 20), nl = buf.readUInt16LE(p + 28), xl = buf.readUInt16LE(p + 30), cl = buf.readUInt16LE(p + 32), off = buf.readUInt32LE(p + 42);
    const name = buf.toString('utf8', p + 46, p + 46 + nl);
    if (names.includes(name)) {
      const data = off + 30 + buf.readUInt16LE(off + 26) + buf.readUInt16LE(off + 28), body = buf.subarray(data, data + size);
      out[name] = (method === 8 ? inflateRawSync(body, { maxOutputLength: 50e6 }) : body).toString('utf8');
    }
    p += 46 + nl + xl + cl;
  }
  return out;
}

export interface GtfsRoute { name: string; color?: string }
export function gtfsRoutes(zip: Buffer): Record<string, GtfsRoute> {
  const f = unzip(zip, ['routes.txt']), out: Record<string, GtfsRoute> = {};
  for (const r of csv(f['routes.txt'] ?? '')) out[r.route_id] = { name: r.route_long_name || r.route_short_name, color: /^[0-9a-f]{6}$/i.test(r.route_color) ? '#' + r.route_color : undefined };
  return out;
}
