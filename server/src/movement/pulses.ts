/** Pulses: the people a vehicle sets down when it comes to rest, and a ground's crowd before a fixture (docs/ACTIVE_TRAVEL_PLAN.md,
 *  part 3, "Pulses"). Pure.
 *
 *  A vehicle's pulse is S's `perService` for the station at this hour of this kind of day (what one vehicle usually sets down),
 *  times the vehicle's fullness against its line's usual where the feed gives one (fullness.ts), times `streetShare` (the share
 *  of the station's people who reach the street: below one at Melbourne's stations, where people change trains inside). Every
 *  pulse's size is an estimate, and its `why` says from what; none is a count.
 *
 *  A ground's pulse is a simulation from the ground's capacity (Wikidata's, in stations.json `venues`), shared among the
 *  stations that serve it, released before the fixture starts; a ground with no capacity has none. Its `why` names the
 *  fixture and says the size is the ground's capacity. */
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

const KIND_WORDS: Record<string, string> = { suburban: 'train', intercity: 'train', metro: 'Metro train', lightrail: 'light rail vehicle', tram: 'tram', bus: 'bus', ferry: 'ferry' };
/** How it came to rest, put before the station's name. */
const HOW_WORDS: Record<Arrival['how'], string> = { status: 'stopped at', speed: 'at rest at', hold: 'held still at', pass: 'past' };
const DAY_WORDS: Record<DayKind, string> = { weekday: 'a weekday', saturday: 'a Saturday', sunday: 'a Sunday' };

export const clock = (ms: number, timeZone: string) => new Intl.DateTimeFormat('en-AU', { timeZone, hour: 'numeric', minute: '2-digit', hour12: true }).format(new Date(ms)).replace(' ', '').toLowerCase();
const about = (n: number) => (n >= 100 ? Math.round(n / 10) * 10 : n >= 10 ? Math.round(n) : Math.round(n * 10) / 10);

/** Where the station's figures come from: the provider named in its alightings' source in stations.json. Where those are a
 *  network's riders shared among its stops by the timetable (Melbourne's trams and buses), the figure says nothing about the stop
 *  itself and is not spoken of as if it did (handoff-stations.md, "The feed sentence the data supports"). */
const sourceOf = (file: StationsFile, s: Station) => {
  const name = file.sources[s.alight.src]?.name ?? '';
  return { who: name.split(':')[0] || 'the provider', spread: /spread over the stops/.test(name) };
};

/** A vehicle's pulse, or null where the station has no `perService` for the hour. */
export function vehiclePulse(file: StationsFile, s: Station, a: Arrival, day: DayKind, hour: number, timeZone: string, full?: { ratio: number; words?: string }): Pulse | null {
  const per = perService(s, day, Math.floor(hour)); if (per === null) return null;
  const ss = (s as StationMore).streetShare, share = typeof ss === 'number' && ss > 0 ? ss : 1;
  const n = per * (full?.ratio ?? 1) * share, one = KIND_WORDS[a.fix.kind] ?? 'vehicle', src = sourceOf(file, s), line = a.fix.label.replace(/^route /i, '');
  const why = [
    `the ${clock(a.t, timeZone)} ${line ? line + ' ' : ''}${one} ${HOW_WORDS[a.how]} ${s.name}${a.how === 'pass' ? ', inferred from its places a minute apart' : ''}`,
    src.spread
      ? `its crowd is the network's riders shared among the stops by the timetable, not counted here`
      : `${per < 1 ? 'fewer than one person usually leaves' : `about ${about(per)} people usually leave`} each one here at this hour on ${DAY_WORDS[day]}, from ${src.who}'s figures`,
    share < 1 ? `${Math.round(share * 100)}% of them reach the street` : '',
    full?.words ?? '',
  ].filter(Boolean).join('; ');
  return { station: s.id, t: Math.round(a.t / 1000), n: Math.max(1, Math.round(n)), ...(full ? { full: Math.round(full.ratio * 100) / 100 } : {}), why };
}

/** A ground in stations.json's `venues`. */
export interface Ground { id: string; name: string; lat: number; lon: number; capacity: number | null; kind?: string }
/** Event kinds a ground's crowd comes to. */
export const FIXTURES = new Set(['sports', 'concert', 'festival', 'theater']);
/** A fixture matches a ground within this, metres, or by name. */
export const GROUND_REACH = 400;
/** The crowd comes this long before the start, ms. */
export const BEFORE = 45 * 60e3;

/** Pulses for fixtures at grounds that start within `BEFORE` of now: one at each station serving the ground, sharing its
 *  capacity. */
export function groundPulses(file: StationsFile & { venues?: Ground[] }, events: Iterable<CityEvent>, now: number, timeZone: string, toXZ: (lat: number, lon: number) => [number, number]): Pulse[] {
  const grounds = (file.venues ?? []).filter((g) => typeof g.capacity === 'number' && g.capacity > 0), out: Pulse[] = [];
  if (!grounds.length) return out;
  const serving = new Map<string, Station[]>();
  for (const s of file.stations) for (const v of (s as StationMore).venues ?? []) (serving.get(v.id) ?? serving.set(v.id, []).get(v.id)!).push(s);
  for (const e of events) {
    if (!FIXTURES.has(e.kind) || e.start === undefined || now < e.start - BEFORE || now > e.start + 15 * 60e3) continue;
    const g = grounds.find((g) => (e.place && g.name.toLowerCase() === e.place.toLowerCase()) || (e.lat !== undefined && e.lon !== undefined && dist(toXZ(e.lat, e.lon), toXZ(g.lat, g.lon)) <= GROUND_REACH));
    const st = g && serving.get(g.id); if (!g || !st?.length) continue;
    const n = g.capacity! / st.length;
    for (const s of st) out.push({
      station: s.id, t: Math.round((e.start - BEFORE / 2) / 1000), n: Math.round(n),
      why: `${e.title} at ${g.name} starts at ${clock(e.start, timeZone)}; the crowd is the ground's capacity (${g.capacity!.toLocaleString('en-AU')}, Wikidata) shared among the ${st.length} station${st.length > 1 ? 's' : ''} serving it, a simulation, not tickets sold or people counted`,
    });
  }
  return out;
}
const dist = (a: [number, number], b: [number, number]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
