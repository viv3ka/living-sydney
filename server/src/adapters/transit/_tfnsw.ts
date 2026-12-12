import { csv, type AdapterContext } from '../../core/adapter.ts';
import type { EntityKind } from '../../../../shared/model.ts';
import { msg, msgs, num, pb, str, unzip } from './_gtfs.ts';

/** Transport for NSW Open Data Hub: GTFS and GTFS-realtime for Sydney Trains, NSW TrainLink, Sydney Metro, light rail, buses and ferries.
 *  A free key allows 5 requests a second and 60,000 a day (Bronze plan); every adapter here shares that budget. */
export const TFNSW = 'https://api.transport.nsw.gov.au';
export type Getter = Pick<AdapterContext, 'buffer'> & Partial<Pick<AdapterContext, 'secret'>>;

let gate: Promise<unknown> = Promise.resolve(), next = 0;
/** Requests from every TfNSW adapter in the process start at most four a second. */
const turn = () => (gate = gate.then(async () => { const w = next - Date.now(); if (w > 0) await new Promise((r) => setTimeout(r, w)); next = Math.max(Date.now(), next) + 250; }));

export async function tfnsw(ctx: Getter, path: string, o: { maxBytes?: number; timeoutMs?: number } = {}): Promise<Buffer> {
  const key = ctx.secret?.('TFNSW_API_KEY'); if (!key) throw new Error('TFNSW_API_KEY is not set');
  await turn();
  // TfNSW answers a matching If-Modified-Since with HTTP 502 rather than 304, so these requests are never conditional
  return ctx.buffer(TFNSW + path, { headers: { authorization: 'apikey ' + key }, conditional: false, ...o });
}

export type Mode = 'trains' | 'metro' | 'lightrail' | 'ferries' | 'buses';
/** Realtime and timetable paths per mode, inside the city. Newcastle light rail and NSW TrainLink regional trains run elsewhere;
 *  the Manly Fast Ferry feed (/v1/gtfs/vehiclepos/ferries/MFF) had not updated since 23 November 2026 when this was written. */
export const FEEDS: Record<Mode, { vehicles: string[]; schedule: string[] }> = {
  trains: { vehicles: ['/v2/gtfs/vehiclepos/sydneytrains'], schedule: ['/v1/gtfs/schedule/sydneytrains'] },
  metro: { vehicles: ['/v2/gtfs/vehiclepos/metro'], schedule: ['/v2/gtfs/schedule/metro'] },
  lightrail: {
    vehicles: ['/v2/gtfs/vehiclepos/lightrail/innerwest', '/v1/gtfs/vehiclepos/lightrail/cbdandsoutheast', '/v1/gtfs/vehiclepos/lightrail/parramatta'],
    schedule: ['/v1/gtfs/schedule/lightrail/innerwest', '/v1/gtfs/schedule/lightrail/cbdandsoutheast', '/v1/gtfs/schedule/lightrail/parramatta'],
  },
  ferries: { vehicles: ['/v1/gtfs/vehiclepos/ferries/sydneyferries'], schedule: ['/v1/gtfs/schedule/ferries/sydneyferries'] },
  // the bus timetable is 100 MB for all of NSW: names come from the route id instead (see busLine)
  buses: { vehicles: ['/v1/gtfs/vehiclepos/buses'], schedule: [] },
};

// ---- static GTFS --------------------------------------------------------------------------------

export interface Route { id: string; line: string; long: string; desc: string; color: string; textColor?: string; type: number; agency: string }
export interface Stop { name: string; lat: number; lon: number; parent: string }
export interface Schedule { routes: Map<string, Route>; headsign: Map<string, string>; /** trip → direction_id, for feeds whose vehicles leave it out (Sydney Trains) */ dir: Map<string, number>; stops: Map<string, Stop>; /** Sydney Trains fleet letter → name */ fleet: Map<string, string>; at: number }

const hex = (s: string | undefined) => (/^[0-9a-f]{6}$/i.test(s ?? '') ? '#' + s!.toUpperCase() : undefined);
export const emptySchedule = (): Schedule => ({ routes: new Map(), headsign: new Map(), dir: new Map(), stops: new Map(), fleet: new Map(), at: Date.now() });

/** Routes, trip headsigns and directions, stops and fleet names from one GTFS zip, added to `into`. stop_times.txt is never read. */
export function readSchedule(zip: Buffer, into = emptySchedule()): Schedule {
  const f = unzip(zip, ['routes.txt', 'trips.txt', 'stops.txt', 'vehicle_categories.txt']);
  for (const r of csv(f['routes.txt'] ?? '')) into.routes.set(r.route_id, { id: r.route_id, line: r.route_short_name.trim(), long: r.route_long_name.trim(), desc: (r.route_desc ?? '').trim(), color: hex(r.route_color) ?? '#888888', textColor: hex(r.route_text_color), type: +r.route_type, agency: r.agency_id });
  for (const t of csv(f['trips.txt'] ?? '')) { if (t.trip_headsign) into.headsign.set(t.trip_id, t.trip_headsign.trim()); if (t.direction_id === '0' || t.direction_id === '1') into.dir.set(t.trip_id, +t.direction_id); }
  for (const s of csv(f['stops.txt'] ?? '')) { const lat = +s.stop_lat, lon = +s.stop_lon; if (lat && lon) into.stops.set(s.stop_id, { name: s.stop_name.trim(), lat, lon, parent: s.parent_station ?? '' }); }
  for (const c of csv(f['vehicle_categories.txt'] ?? '')) { const m = /^([A-Z])car$/.exec(c.vehicle_category_id); if (m) into.fleet.set(m[1], c.vehicle_category_name.replace(/^Individual /, '').replace(/ car$/, '')); }
  return into;
}

const have = new Map<Mode, Schedule>(), loading = new Map<Mode, Promise<Schedule>>(), failed = new Map<Mode, { at: number; e: unknown }>();
/** Timetable data for one mode, shared by every adapter in the process: one download per bundle every twelve hours. */
export async function schedule(ctx: Getter, mode: Mode): Promise<Schedule> {
  const s = have.get(mode), f = failed.get(mode);
  if (s && Date.now() - s.at < 12 * 3600e3) return s;
  if (f && Date.now() - f.at < 10 * 60e3) { if (s) return s; throw f.e; } // a failed download is not retried on every poll
  let p = loading.get(mode);
  if (!p) {
    p = (async () => { const out = emptySchedule(); for (const path of FEEDS[mode].schedule) readSchedule(await tfnsw(ctx, path, { maxBytes: 60e6, timeoutMs: 180e3 }), out); if (!out.routes.size) throw new Error(`no routes in the ${mode} timetable`); return out; })()
      .then((x) => { have.set(mode, x); failed.delete(mode); return x; }, (e) => { failed.set(mode, { at: Date.now(), e }); throw e; })
      .finally(() => loading.delete(mode));
    loading.set(mode, p);
  }
  try { return await p; } catch (e) { if (s) return s; throw e; }
}

/** A stop's public name: its station or wharf rather than the platform or side. */
export function stopName(s: Schedule | undefined, id: string | undefined): string | undefined {
  const x = id ? s?.stops.get(id) : undefined; if (!x) return undefined;
  return (x.parent && s!.stops.get(x.parent)?.name) || x.name.replace(/,\s*(Platform|Side|Wharf|Stand)\b.*$/i, '');
}

// ---- realtime -----------------------------------------------------------------------------------

export interface Vehicle {
  id: string; label?: string; trip?: string; route?: string; dir?: number; lat: number; lon: number; bearing?: number; speed?: number; t?: number;
  status?: number; stop?: string; occupancy?: number;
  /** TfNSW extensions: fleet model (a letter for Sydney Trains) and one entry per carriage */
  model?: string; cars: number;
}
/** GTFS-realtime VehiclePositions with TfNSW's extensions (field 1007 of VehicleDescriptor and of VehiclePosition). */
export function readVehicles(buf: Buffer): { t?: number; vehicles: Vehicle[] } {
  const feed = pb(buf), out: Vehicle[] = [];
  for (const ent of msgs(feed, 2)) {
    const v = msg(ent, 4), pos = msg(v, 2), trip = msg(v, 1), desc = msg(v, 8), lat = num(pos, 1), lon = num(pos, 2);
    if (!v || lat == null || lon == null || (!lat && !lon)) continue;
    const t = num(v, 5);
    out.push({
      id: str(desc, 1) || str(ent, 1) || '', label: str(desc, 2) || undefined, trip: str(trip, 1), route: str(trip, 5) || undefined, dir: num(trip, 6),
      lat, lon, bearing: num(pos, 3), speed: num(pos, 5), t: t ? t * 1000 : undefined, status: num(v, 4), stop: str(v, 7), occupancy: num(v, 9),
      model: str(msg(desc, 1007), 3) || undefined, cars: msgs(v, 1007).length,
    });
  }
  const t = num(msg(feed, 1), 3);
  return { t: t ? t * 1000 : undefined, vehicles: out };
}

export const STATUS = ['INCOMING_AT', 'STOPPED_AT', 'IN_TRANSIT_TO'];
export const OCCUPANCY = ['EMPTY', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY', 'CRUSHED_STANDING_ROOM_ONLY', 'FULL', 'NOT_ACCEPTING_PASSENGERS'];

/** NSW TrainLink lines that run electric intercity trains through Sydney; its other lines (NRC, NRW, STH, WST) are regional. */
export const INTERCITY = new Set(['BMT', 'CCN', 'HUN', 'SCO', 'SHL']);

/** What a vehicle in a mode's feed is on the map, or null when it carries no public line in the city: trains running empty or out of
 *  service, regional trains, and the odd vehicle of another mode that appears in a feed. Bus names are not in a timetable we read, so any bus counts. */
export function kindOf(mode: Mode, r: Pick<Route, 'line' | 'agency'> | undefined): EntityKind | null {
  if (mode === 'buses') return 'bus';
  if (!r?.line) return null;
  switch (mode) {
    case 'trains': return r.agency !== 'NSWTrains' ? 'suburban' : INTERCITY.has(r.line) ? 'intercity' : null;
    case 'metro': return 'metro';
    case 'lightrail': return 'lightrail';
    case 'ferries': return 'ferry';
  }
}

/** The name people use: "T1 North Shore Line", "Central Coast & Newcastle Line", "M1 Metro North West & Bankstown Line", "F1 Manly". */
export const lineName = (r: Route) => (r.desc.startsWith(r.line + ' ') || r.agency === 'NSWTrains' ? r.desc : `${r.line} ${r.long}`).trim();
/** Every TfNSW bus route id is `<operator>_<route number>`: "2508_161" is route 161. */
export const busLine = (routeId: string) => routeId.slice(routeId.indexOf('_') + 1);
/** Every bus route in TfNSW's timetable has route_color 00B5EF but one (checked 2 December 2026, 5,913 routes). */
export const BUS_COLOR = '#00B5EF';

/** Light rail models some feeds give as bare codes. */
const LRV: Record<string, string> = { CitadisX05: 'Alstom Citadis X05', 'USet-Urbos3': 'CAF Urbos 3' };
/** "Volvo~B12BLEA~Volgren~CR228L" → "Volvo B12BLEA"; "CitadisX05" → "Alstom Citadis X05"; a Sydney Trains letter → its fleet name. */
export function fleetName(model: string | undefined, fleet?: Map<string, string>): string | undefined {
  if (!model) return undefined;
  if (/^[A-Z]$/.test(model)) return fleet?.get(model);
  const p = model.split('~').map((s) => s.trim()).filter(Boolean);
  const s = p.length > 1 ? `${p[0]} ${p[1].replace(/PANTOGRAPH$/, '')}` : LRV[p[0]] ?? (p[0] ?? '').replace(/ Light Rail Vehicle$/, '');
  return s.trim() || undefined;
}
/** Bus body from its chassis code, when the code says: Volvo B12BLEA and Scania K360CA 6x2 bend in the middle, Bustech CDi and Volvo B8L are double-deckers. */
export function busBody(model: string | undefined): 'articulated' | 'double-decker' | undefined {
  const chassis = model?.split('~')[1] ?? '';
  return /BLEA$|CA6X2|^O530G/i.test(chassis) ? 'articulated' : /^CDI$|^B8L$|^E500/i.test(chassis) ? 'double-decker' : undefined;
}

/** Bus routes seen inside the city in the last hours, so alerts for the rest of NSW can be left out. */
export const busRoutesHere = new Map<string, number>();
