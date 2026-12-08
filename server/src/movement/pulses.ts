/** Pulses: the people a vehicle sets down when it comes to rest, and a ground's crowd before a fixture (docs/ACTIVE_TRAVEL_PLAN.md,
 *  part 3, "Pulses"). Pure.
 *
 *  A vehicle's pulse is S's `perService` for the station at this hour of this kind of day (what one vehicle usually sets down),
 *  times the vehicle's fullness against its line's usual where the feed gives one (fullness.ts), times `streetShare` (the share
 *  of the station's people who reach the street: below one at Melbourne's stations, where people change trains inside).
 *
 *  A ground's pulse is a simulation from the ground's capacity (Wikidata's, in stations.json `venues`), shared among the
 *  stations that serve it, released before the fixture starts; a ground with no capacity has none.
 *
 *  A pulse's `why` is what the panel quotes after "A crowd here now:", under a foot that says "Simulated", so it says what
 *  the crowd is in few words and once (Viveka's rules for the site's words, 8 December 2026, in docs/ACTIVE_TRAVEL_PLAN.md):
 *  "off the 8:42 am route 379 bus at Bondi Junction, which reported standing room only" (the vehicle's own report of its
 *  fullness, in a visitor's words: observed), "off the Frankston train at Flinders Street Station, about 8:14 am" (about: an
 *  arrival inferred from places a minute apart), "going to Collingwood v Carlton at the MCG, 7:30 pm, from the ground's
 *  capacity". It states no number of people; `n` carries the estimate, and `full` the report set against the line's usual. */
import type { CityEvent } from '../../../shared/model.ts';
import type { Pulse, Station, StationsFile } from '../../../shared/movement/shapes.ts';
import type { Arrival } from './arrivals.ts';
import { perService, type DayKind, type StationMore } from './stations.ts';

/** How long a pulse is kept in the reading after its arrival, ms. The page starts a crowd 40 s after its vehicle came to rest
 *  and lets it walk out along the first link over 90 s or more (web/src/engine/people.ts), so a pulse four minutes old has
 *  finished on all but the longest links. */
export const KEEP = 4 * 60e3;
/** The most pulses kept for one station: the page draws only the last pulse on each of a station's streams, so older ones would
 *  be drawn over; the one before the newest is kept while the newest has not started. */
export const PER_STATION = 2;
/** The most pulses one reading carries, the newest: the reading goes to every page on every change. */
export const MOST = 400;

const KIND_WORDS: Record<string, string> = { suburban: 'train', intercity: 'train', metro: 'Metro', lightrail: 'light rail', tram: 'tram', bus: 'bus', ferry: 'ferry' };
/** Sydney's intercity lines, which the feed labels by code. */
const INTERCITY: Record<string, string> = { BMT: 'Blue Mountains', CCN: 'Central Coast and Newcastle', SCO: 'South Coast', SHL: 'Southern Highlands', HUN: 'Hunter' };
/** A vehicle's report of its fullness (GTFS realtime's occupancy status) in a visitor's words, after "which reported". Said as
 *  the vehicle reported it, and never set against the usual: on the morning of 8 December "fuller than usual" or "emptier than
 *  usual" was on 4,185 of the 5,805 pulses with a fullness, 72%, so it was not the unusual it claimed. */
export const REPORTED: Record<string, string> = {
  EMPTY: 'almost no one aboard', MANY_SEATS_AVAILABLE: 'many seats free', FEW_SEATS_AVAILABLE: 'few seats free', STANDING_ROOM_ONLY: 'standing room only',
  CRUSHED_STANDING_ROOM_ONLY: 'little standing room left', FULL: 'being full', NOT_ACCEPTING_PASSENGERS: 'taking no passengers',
};

export const clock = (ms: number, timeZone: string) => new Intl.DateTimeFormat('en-AU', { timeZone, hour: 'numeric', minute: '2-digit', hour12: true }).format(new Date(ms)).replace(/\s+/g, ' ').toLowerCase();

/** The vehicle as a visitor names it: "T1 train", "Frankston train", "route 333 bus", "route 86 tram", "L2 light rail". */
export function vehicleWords(kind: string, label: string): string {
  const one = KIND_WORDS[kind] ?? 'vehicle', l = label.replace(/^route /i, '').trim(), line = INTERCITY[l] ?? l;
  if (!line) return one;
  return (kind === 'bus' || kind === 'tram') && /^\d/.test(line) ? `route ${line} ${one}` : `${line} ${one}`;
}

/** A vehicle's pulse, or null where the station has no `perService` for the hour, or one too small to carry anyone. */
export function vehiclePulse(s: Station, a: Arrival, day: DayKind, hour: number, timeZone: string, full?: { ratio: number }): Pulse | null {
  const per = perService(s, day, Math.floor(hour)); if (per === null) return null;
  const ss = (s as StationMore).streetShare, share = typeof ss === 'number' && ss > 0 ? ss : 1;
  const n = per * (full?.ratio ?? 1) * share, what = vehicleWords(a.fix.kind, a.fix.label), time = clock(a.t, timeZone);
  const occ = a.fix.occupancy, report = occ && Object.hasOwn(REPORTED, occ) ? `, which reported ${REPORTED[occ]}` : '';
  const why = a.how === 'pass' ? `off the ${what} at ${s.name}, about ${time}${report}` : `off the ${time} ${what} at ${s.name}${report}`;
  // people to the hundredth, not rounded up to one: the page lays a pulse's people along its streams as a rate, so a stop
  // where one bus sets down a fifth of a person on the hour's average draws a fifth (Melbourne's bus stops drew 3.4 times
  // the table's people when each pulse was at least one)
  const people = Math.round(n * 100) / 100; if (!(people > 0)) return null;
  return { station: s.id, t: Math.round(a.t / 1000), n: people, ...(full ? { full: Math.round(full.ratio * 100) / 100 } : {}), why };
}

/** A ground in stations.json's `venues`. */
export interface Ground { id: string; name: string; lat: number; lon: number; capacity: number | null; kind?: string }
/** Event kinds a ground's crowd comes to. */
export const FIXTURES = new Set(['sports', 'concert', 'festival', 'theater']);
/** A fixture matches a ground within this, metres, or by name. */
export const GROUND_REACH = 400;
/** A ground's crowd arrives from this long before the start, ms, until `ARRIVED` before it: its pulse's time and `span`. */
export const BEFORE = 45 * 60e3;
export const ARRIVED = 10 * 60e3;
/** A ground's pulse is kept this long after its span ends, ms, for the walk off the first link, which the reading cannot know. */
export const AFTER = 5 * 60e3;

/** A ground's pulse, with the fixture it is for ("Collingwood v Carlton at the MCG, 7:30 pm"), for the feed's sentence. */
export interface GroundPulse { pulse: Pulse; fixture: string }

/** Pulses for fixtures at grounds, one at each station serving the ground, sharing its capacity: timed `BEFORE` the start,
 *  their people arriving over the span to `ARRIVED` before it (35 minutes), and given from their time until `AFTER` past the
 *  span's end (5 minutes before the start). A fixture is at the ground its place names, else the nearest within
 *  `GROUND_REACH`, among all the grounds; one with no capacity has no crowd, and lends it to no neighbour (Allianz Stadium is
 *  300 m from the Sydney Cricket Ground). */
export function groundPulses(file: StationsFile & { venues?: Ground[] }, events: Iterable<CityEvent>, now: number, timeZone: string, toXZ: (lat: number, lon: number) => [number, number]): GroundPulse[] {
  const grounds = file.venues ?? [], out: GroundPulse[] = [];
  if (!grounds.some((g) => typeof g.capacity === 'number' && g.capacity > 0)) return out;
  const serving = new Map<string, Station[]>();
  for (const s of file.stations) for (const v of (s as StationMore).venues ?? []) (serving.get(v.id) ?? serving.set(v.id, []).get(v.id)!).push(s);
  for (const e of events) {
    if (!FIXTURES.has(e.kind) || e.start === undefined || now < e.start - BEFORE || now > e.start - ARRIVED + AFTER) continue;
    const g = groundOf(grounds, e, toXZ);
    const st = g && typeof g.capacity === 'number' && g.capacity > 0 && serving.get(g.id); if (!g || !st || !st.length) continue;
    const n = g.capacity! / st.length, fixture = `${e.title} at ${g.name}, ${clock(e.start, timeZone)}`;
    for (const s of st) out.push({ fixture, pulse: { station: s.id, t: Math.round((e.start - BEFORE) / 1000), n: Math.round(n), span: (BEFORE - ARRIVED) / 1000, why: `going to ${fixture}, from the ground's capacity` } });
  }
  return out;
}
const dist = (a: [number, number], b: [number, number]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
/** The ground a fixture is at: the one its place names, else the nearest within GROUND_REACH. */
function groundOf(grounds: Ground[], e: CityEvent, toXZ: (lat: number, lon: number) => [number, number]): Ground | undefined {
  const place = e.place?.toLowerCase(), named = place ? grounds.find((g) => g.name.toLowerCase() === place) : undefined; if (named) return named;
  if (e.lat === undefined || e.lon === undefined) return undefined;
  const here = toXZ(e.lat, e.lon); let best: Ground | undefined, bd = GROUND_REACH;
  for (const g of grounds) { const d = dist(here, toXZ(g.lat, g.lon)); if (d <= bd) { bd = d; best = g; } }
  return best;
}
