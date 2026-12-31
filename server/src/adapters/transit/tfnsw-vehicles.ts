import { defineAdapter } from '../../core/adapter.ts';
import { inBounds, type Entity } from '../../../../shared/model.ts';
import { transitDraws } from '../sea/_ais.ts';
import {
  BUS_COLOR, FEEDS, OCCUPANCY, STATUS, busBody, busLine, busRoutesHere, fleetName, kindOf, lineName, readVehicles, schedule, stopName, tfnsw,
  type Mode, type Schedule, type Vehicle,
} from './_tfnsw.ts';

/** A position older than this is a vehicle that has stopped reporting (Sydney Trains keeps some for days). */
const MAX_AGE = 10 * 60e3;

/** One TfNSW vehicle as a map entity, or null when it is out of service, too old, or outside the city. */
export function vehicleEntity(source: string, mode: Mode, v: Vehicle, s: Schedule | undefined, now = Date.now()): Entity | null {
  if (!v.route || !v.t || now - v.t > MAX_AGE || !inBounds(v.lat, v.lon, 0.03)) return null;
  const r = mode === 'buses' ? undefined : s?.routes.get(v.route), kind = kindOf(mode, r);
  if (!kind || (mode !== 'buses' && !r)) return null;
  const bus = mode === 'buses', line = bus ? busLine(v.route) : r!.line;
  // a bus's descriptor id names its trip; its depot prefix and fleet number name the bus itself
  const id = bus && v.label ? `${v.id.split('_')[0]}-${v.label}` : v.id || `${v.route}-${v.trip}`;
  const train = mode === 'trains', vessel = mode === 'ferries' ? v.id : undefined;
  return {
    id: `${source}:${id}`, kind, source, basis: 'observed',
    label: bus ? `Route ${line}` : line,
    lat: v.lat, lon: v.lon, heading: v.bearing, speed: v.speed, t: v.t, expires: now + 5 * 60e3,
    props: {
      // the key that city/shapes.json uses for this line's track (rail and ferries) or route shapes (buses)
      route: bus ? v.route : line, line: r ? lineName(r) : undefined, color: r?.color ?? BUS_COLOR, textColor: r?.textColor ?? '#FFFFFF',
      to: (v.trip && s?.headsign.get(v.trip)) || undefined,
      // Sydney Trains reports signalling locations here, not stations
      stop: train ? undefined : stopName(s, v.stop), status: v.status == null ? undefined : STATUS[v.status],
      occupancy: v.occupancy == null ? undefined : OCCUPANCY[v.occupancy],
      vehicle: vessel ?? (train ? undefined : v.label), fleet: fleetName(v.model, s?.fleet), body: bus ? busBody(v.model) : undefined,
      // which of the line's tracks it runs on (city/shapes.json keeps each direction's); Sydney Trains leaves it to the timetable
      cars: v.cars || undefined, dir: v.dir ?? (v.trip != null ? s?.dir.get(v.trip) : undefined),
    },
  };
}

const MODES: { id: string; mode: Mode; intervalMs: number }[] = [
  // feeds refresh every 5-15 s; a train reports every 30-60 s, a bus or metro train about every 10 s
  { id: 'tfnsw-trains', mode: 'trains', intervalMs: 20e3 },
  { id: 'tfnsw-metro', mode: 'metro', intervalMs: 15e3 },
  { id: 'tfnsw-lightrail', mode: 'lightrail', intervalMs: 20e3 },
  { id: 'tfnsw-buses', mode: 'buses', intervalMs: 15e3 },
  { id: 'tfnsw-ferries', mode: 'ferries', intervalMs: 20e3 },
];

/** Sydney Trains and NSW TrainLink intercity, Sydney Metro, light rail, buses and Sydney Ferries, one adapter per mode. */
export default defineAdapter(MODES.map(({ id, mode, intervalMs }) => ({
  id, where: 'AU-NSW', intervalMs, requires: ['TFNSW_API_KEY'],
  async poll(ctx) {
    const s = mode === 'buses' ? undefined : await schedule(ctx, mode), now = Date.now();
    let ok = 0, err: unknown;
    for (const path of FEEDS[mode].vehicles) {
      // each feed is its own scope, so one that fails keeps its last vehicles until they expire
      let vs: Vehicle[]; try { vs = readVehicles(await tfnsw(ctx, path)).vehicles; ok++; } catch (e) { err = e; ctx.log(`${path}: ${e}`); continue; }
      const out: Entity[] = [], seen = new Set<string>();
      for (const v of vs) {
        const e = vehicleEntity(id, mode, v, s, now); if (!e || seen.has(e.id)) continue;
        seen.add(e.id); out.push(e);
        if (mode === 'buses') busRoutesHere.set(v.route!, now);
      }
      ctx.setEntities(out, path);
      if (mode === 'ferries') transitDraws(path, out.map((e) => e.props.vehicle), now + 5 * 60e3);
    }
    if (!ok) throw err;
  },
})));
