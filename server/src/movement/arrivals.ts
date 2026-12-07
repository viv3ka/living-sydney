/** Arrivals: a train, tram, bus or ferry that comes to rest at a station, stop or wharf (docs/ACTIVE_TRAVEL_PLAN.md, part 3,
 *  "Pulses"). Pure: `ArrivalWatch.observe` takes the vehicles as they stand at one moment, from the live store or from a frame
 *  of recorded history, and returns the arrivals that moment completes. It keeps only what it needs of each vehicle between
 *  moments (its last place and since when, its last station), never a vehicle's path.
 *
 *  How an arrival is seen depends on what the feed reports (measured on the recorded hours of 7 December 2026, in
 *  docs/active-travel/handoff-hour.md):
 *  - `status`: the feed says STOPPED_AT and names the stop (Sydney's light rail, and Metro and ferries as far as is known).
 *    Observed. A name S wrote only under another feed (a light rail stop whose timetable parent is a railway station gives
 *    the station's name) takes the nearest stop of the vehicle's own feed.
 *  - `speed`: the feed gives a speed, and it is under half a metre a second within reach of a stop (Sydney's buses, which
 *    name no stop, and the modes above when the status is missed). Observed.
 *  - `hold`: the feed gives neither (Sydney's trains, Victoria's trains), and the vehicle's reported place stays put within
 *    reach of a station for `HOLD` or more. Observed, from its place alone.
 *  - `pass`: the feed gives its place only once a minute (Victoria's trams and buses), too seldom to see a tram stand at a
 *    stop; the stretch between two places passes a stop on the vehicle's line. Inferred, and the pulse says so. */
import { toX, toZ } from '../../../shared/geo.ts';
import type { Entity } from '../../../shared/model.ts';
import type { FrameRow } from '../core/db.ts';
import { reachOf, type Place, type Stations } from './stations.ts';

/** One vehicle at one moment, from a live entity (`fixOf`) or a row of recorded history (`fixOfRow`). */
export interface Fix {
  id: string; kind: string; source: string;
  lat: number; lon: number;
  /** metres a second, where the feed gives one; undefined where it does not (a recorded row cannot tell, `fixOfRow` says) */
  speed?: number;
  /** the vehicle's own report time, where known */
  t?: number;
  label: string;
  route?: string; to?: string;
  /** the stop the feed names, and its status (INCOMING_AT, STOPPED_AT, IN_TRANSIT_TO), where it gives them */
  stop?: string; status?: string;
  occupancy?: string;
  /** a bus's body, where the feed's model says (articulated, double-decker) */
  body?: string;
}

export type How = 'status' | 'speed' | 'hold' | 'pass';
export interface Arrival { vehicle: string; station: string; t: number; how: How; fix: Fix }

/** Vehicles the present hour watches: those that set people down at stations, stops and wharves. */
export const VEHICLES = new Set(['suburban', 'intercity', 'metro', 'lightrail', 'tram', 'bus', 'ferry']);

const str = (v: unknown) => (typeof v === 'string' && v ? v : undefined);
export function fixOf(e: Entity): Fix {
  const p = e.props ?? {};
  return { id: e.id, kind: e.kind, source: e.source, lat: e.lat, lon: e.lon, speed: typeof e.speed === 'number' ? e.speed : undefined, t: e.t, label: e.label,
    route: str(p.route), to: str(p.to), stop: str(p.stop), status: str(p.status), occupancy: str(p.occupancy), body: str(p.body) };
}
/** A row of recorded history (core/db.ts FrameRow). History keeps no props and no report time, and writes a missing speed as 0,
 *  so `speeds` says which sources give a speed at all (`speedSources`); a row from any other has none. */
export function fixOfRow(r: FrameRow, speeds: ReadonlySet<string>): Fix {
  const source = r[0].slice(0, r[0].indexOf(':'));
  return { id: r[0], kind: r[1], source, lat: r[2], lon: r[3], speed: speeds.has(source) ? r[6] : undefined, label: r[7] };
}
/** The sources in recorded frames whose vehicles ever report a speed. */
export function speedSources(frames: { rows: FrameRow[] }[]): Set<string> {
  const out = new Set<string>(); for (const f of frames) for (const r of f.rows) if (r[6] > 0) out.add(r[0].slice(0, r[0].indexOf(':'))); return out;
}

/** The rule's numbers, measured on the recorded hours (handoff-hour.md, "Arrivals"). */
export const RULE = {
  /** under this, metres a second, a vehicle that reports its speed is at rest */
  still: 0.5,
  /** a place that moves less than this, metres, between reports has not moved */
  same: 10,
  /** how long a vehicle that reports no speed must keep its place within reach of a station to have come to rest there: long
   *  enough that a train passing between two reports seldom qualifies (a report every 45 to 60 s) */
  hold: 45e3 as number,
  /** for `pass`: the longest stretch and gap between two places read */
  passMax: 2500, passGap: 180e3,
  /** for `pass`: above this mean speed between the two places, metres a second, the vehicle cannot have stood at a stop on the
   *  way (an express train running through) */
  passSpeed: 10 as number,
  /** a vehicle unseen this long is forgotten */
  forget: 15 * 60e3,
};
/** The feeds whose places come too seldom to see a vehicle stand at a stop (Victoria's: a tram's place once a minute, a train's
 *  every 30 s), with how near the stretch between two places a stop must lie, metres, to be passed. A station's place is its
 *  middle, and the track may run 50 m from it. */
export const PASS: Record<string, number> = { 'tv-gtfsr-tram': 30, 'tv-gtfsr-bus': 30, 'tv-gtfsr-metro-train': 80, 'tv-gtfsr-vline': 80 };
/** How often, seconds, the feeds without a speed give a vehicle a new place (the median on the recorded hours). A vehicle has
 *  held its place only when a later report finds it still there, so `hold` is at least this and one look (15 s) more. */
export const CADENCE: Record<string, number> = { 'tv-gtfsr-tram': 60, 'tv-gtfsr-vline': 60, 'tv-gtfsr-metro-train': 30, 'tv-gtfsr-bus': 30, 'tfnsw-trains': 30 };
const LOOK = 15e3;

interface Seen { x: number; z: number; since: number; at: number; last?: Place; away: boolean; fix: Fix; /** not seen to move since first seen */ still: boolean }

export class ArrivalWatch {
  private seen = new Map<string, Seen>();
  /** stop names a feed gave that no station in stations.json carries, with how often: for the hand-over */
  readonly unmatched = new Map<string, number>();
  constructor(private stations: Stations, private rule = RULE, private pass: Record<string, number> = PASS) {}

  /** The vehicles as they stand at `now`; returns the arrivals this moment completes. */
  observe(now: number, fixes: Iterable<Fix>): Arrival[] {
    const out: Arrival[] = [];
    for (const f of fixes) {
      if (!VEHICLES.has(f.kind)) continue;
      const x = toX(f.lon), z = toZ(f.lat), s = this.seen.get(f.id);
      const moved = !s || Math.hypot(s.x - x, s.z - z) > this.rule.same;
      const v: Seen = s ?? { x, z, since: f.t ?? now, at: now, away: true, fix: f, still: true };
      if (s && moved) v.still = false;
      // a vehicle that has gone well beyond its last station may arrive there again
      if (v.last && Math.hypot(v.last.x - x, v.last.z - z) > 1.5 * reachOf(f.kind, v.last)) v.away = true;
      // a vehicle at rest where it was first seen (every one at a stop or platform when the server starts) came there unseen:
      // its station is where it is, and it arrives at the next
      const arrive = (p: Place, t: number, how: How) => {
        if (v.last === p && !v.away) return; v.last = p; v.away = false; if (v.still) return;
        out.push({ vehicle: f.id, station: p.station.id, t: Math.round(t), how, fix: f });
      };
      if (f.status !== undefined) {
        // the feed names its stop: STOPPED_AT there is an arrival, wherever the stop's place is written
        if (f.status === 'STOPPED_AT') {
          // a name S wrote under another feed (a light rail stop reporting its railway station's name): the vehicle's own
          // stop is the nearest of its kind
          const elsewhere = !this.stations.named(f.source, f.stop, x, z) && this.stations.namedAnywhere(f.stop);
          const p = elsewhere ? this.stations.near(f.source, f.kind, x, z, lineOf(f))?.p : this.stations.named(f.source, f.stop, x, z);
          if (p) arrive(p, f.t ?? now, 'status');
          else if (f.stop) { const k = `${f.source}|${f.stop}${elsewhere ? ' (another feed\'s name, no stop of this feed near)' : ''}`; this.unmatched.set(k, (this.unmatched.get(k) ?? 0) + 1); }
        }
      }
      if (f.speed !== undefined) {
        if (f.speed < this.rule.still) { const n = this.stations.near(f.source, f.kind, x, z, lineOf(f)); if (n) arrive(n.p, f.t ?? now, 'speed'); }
      } else if (f.status === undefined) {
        if (!moved && s) {
          if (now - s.since >= Math.max(this.rule.hold, (CADENCE[f.source] ?? 0) * 1e3 + LOOK)) { const n = this.stations.near(f.source, f.kind, x, z, lineOf(f)); if (n) arrive(n.p, s.since, 'hold'); }
        } else if (s && this.pass[f.source] && now - s.at <= this.rule.passGap && Math.hypot(s.x - x, s.z - z) <= this.rule.passMax
          && Math.hypot(s.x - x, s.z - z) / Math.max(1, gapOf(s, f, now) / 1000) <= this.rule.passSpeed) {
          // the stops on its line between its last place and this one, each reached at the time its share of the stretch gives
          for (const { p, f: share } of this.stations.along(f.source, f.kind, s.x, s.z, x, z, this.pass[f.source], lineOf(f))) arrive(p, s.since + (now - s.since) * share, 'pass');
        }
      }
      if (moved) { v.x = x; v.z = z; v.since = f.t ?? now; }
      v.at = now; v.fix = f; this.seen.set(f.id, v);
    }
    for (const [id, v] of this.seen) if (now - v.at > this.rule.forget) this.seen.delete(id);
    return out;
  }
}

/** The time between a vehicle's last two places: from their report times where the feed gives them, else from when this watch
 *  first saw the earlier place (a recording, which keeps no report time). */
const gapOf = (s: Seen, f: Fix, now: number) => (f.t !== undefined && s.fix.t !== undefined && f.t > s.fix.t ? f.t - s.fix.t : now - s.since);

/** The line a vehicle runs on as stations.json's `lines` name it: a Melbourne tram's or bus's route number ("86", "Route 892"
 *  → "892"), a Melbourne train's line ("Frankston"), Sydney's light rail and ferries ("L1", "F3"). */
export const lineOf = (f: Fix) => f.label.replace(/^Route /, '') || undefined;
