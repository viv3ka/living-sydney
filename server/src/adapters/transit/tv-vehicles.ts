import { defineAdapter } from '../../core/adapter.ts';
import { inBounds, type Entity } from '../../../../shared/model.ts';
import { vehiclePositions, type RtVehicle } from './_gtfs.ts';
import {
  COLOR, FOLDERS, OCCUPANCY, STATUS, findLine, headsign, hearTrams, idKey, isReplacement, kindOf, lineKey, lineName, serviceOf, stopName, timetable, TRAM_STAYS, tv,
  type Line, type Mode, type Timetable,
} from './_ptv.ts';

/** A position older than this is a vehicle that has stopped reporting. */
const MAX_AGE = 10 * 60e3;

/** The line a vehicle runs on when the timetable cannot name it: the feed's mode and whatever code its ids carry. Rare, one
 *  hopes; the adapter logs how often it happens, because the live feeds' ids have not yet been checked against the timetable. */
export function unknownLine(mode: Mode, route?: string, trip?: string): Line {
  const folder = FOLDERS[mode][0], k = idKey(route) ?? idKey(trip), code = k?.includes(':') ? k.split(':')[1] : undefined;
  return { id: route ?? '', folder, short: mode === 'bus' ? '' : (code ?? route ?? ''), long: '', color: COLOR[folder], textColor: '#FFFFFF', type: -1 };
}

/** One Victorian vehicle as a map entity, or null when it is too old or outside the city. `t` is the vehicle's own report time,
 *  or failing that the feed's. */
export function vehicleEntity(source: string, mode: Mode, v: RtVehicle, tt: Timetable | undefined, feedT?: number, now = Date.now()): { e: Entity; known: boolean } | null {
  const t = v.t ?? feedT;
  if (!t || now - t > MAX_AGE || !inBounds(v.lat, v.lon, 0.03)) return null;
  const found = tt && findLine(tt, mode, v.route, v.trip), l = found || unknownLine(mode, v.route, v.trip), kind = kindOf(l);
  const bus = kind === 'bus', name = l.short || l.long ? lineName(l) : undefined;
  const id = v.id || v.label || `${v.route ?? ''}-${v.trip ?? ''}`;
  // the tram feed's label is the tram's class ("C1", "Z3", "E") and its id the fleet number (3020, 199, 6076)
  const cls = mode === 'tram' && /^[A-Z]\d?$/.test(v.label ?? '') ? v.label : undefined;
  return {
    known: !!found,
    e: {
      id: `${source}:${id}`, kind, source, basis: 'observed',
      // trains and trams are labelled by their line ("Frankston", "Ballarat", "96"): the key of its track in the route shapes,
      // which playback reads back from the history; buses by route ("Route 200"), as on the front of the bus
      label: bus ? (l.short && !isReplacement(l) ? `Route ${l.short}` : (name ?? 'Bus')) : (l.short || l.long || (mode === 'tram' ? 'Tram' : 'Train')),
      lat: v.lat, lon: v.lon, heading: v.bearing, speed: v.speed, t, expires: now + TRAM_STAYS,
      props: {
        route: l.id ? lineKey(l) : undefined, line: name, color: l.color, textColor: l.textColor, service: serviceOf(l),
        to: headsign(tt, v.trip), stop: stopName(tt, v.stop),
        status: v.status == null ? undefined : STATUS[v.status], occupancy: v.occupancy == null ? undefined : OCCUPANCY[v.occupancy],
        vehicle: (cls ? v.id : v.label) || undefined, fleet: cls ? `${cls} class` : undefined, dir: v.dir,
      },
    },
  };
}

const MODES: { id: string; mode: Mode; intervalMs: number }[] = [
  // the portal caches each feed for 30 s and allows 20-27 calls a minute; the tram feed refreshes once a minute
  { id: 'tv-gtfsr-metro-train', mode: 'metro', intervalMs: 30e3 },
  { id: 'tv-gtfsr-tram', mode: 'tram', intervalMs: 60e3 },
  { id: 'tv-gtfsr-bus', mode: 'bus', intervalMs: 30e3 },
  { id: 'tv-gtfsr-vline', mode: 'vline', intervalMs: 30e3 },
];

/** Metropolitan trains, trams, buses (metropolitan, town and SkyBus, with the buses that replace trains) and V/Line trains,
 *  one adapter per realtime feed, named from the open timetable. */
export default defineAdapter(MODES.map(({ id, mode, intervalMs }) => ({
  id, where: 'AU-VIC', intervalMs, requires: ['TRANSPORT_VIC_KEY'],
  async poll(ctx) {
    const tt = await timetable(ctx), now = Date.now();
    const feed = vehiclePositions(await tv(ctx, `/${mode}/vehicle-positions`));
    const out: Entity[] = [], seen = new Set<string>(); let unknown = 0, eg = '';
    for (const v of feed.vehicles) {
      const r = vehicleEntity(id, mode, v, tt, feed.t, now); if (!r || seen.has(r.e.id)) continue;
      seen.add(r.e.id); out.push(r.e);
      if (!r.known) { unknown++; eg ||= `route ${v.route ?? '-'}, trip ${v.trip ?? '-'}`; }
    }
    if (unknown) ctx.log(`${unknown} of ${out.length} vehicles on no route in the timetable (e.g. ${eg})`);
    ctx.setEntities(out);
    if (mode === 'tram') hearTrams(out.map((e) => e.id.slice(id.length + 1)));
  },
})));
