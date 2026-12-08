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
 *    reach of a station on its line for `hold` or more (Sydney's trains: its place stands in the feed `SEEN_HOLD` from the look
 *    that first showed it). Observed, from its place alone.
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
  /** its line's full name, where the feed gives one ("T1 Western Line", "Blue Mountains Line") */
  line?: string;
  /** the stop the feed names, and its status (INCOMING_AT, STOPPED_AT, IN_TRANSIT_TO), where it gives them */
  stop?: string; status?: string;
  occupancy?: string;
  /** a bus's body, where the feed's model says (articulated, double-decker) */
  body?: string;
  /** how many cars a train has, where the feed gives it */
  cars?: number;
}

export type How = 'status' | 'speed' | 'hold' | 'pass';
export interface Arrival { vehicle: string; station: string; t: number; how: How; fix: Fix }

/** Vehicles the present hour watches: those that set people down at stations, stops and wharves. */
export const VEHICLES = new Set(['suburban', 'intercity', 'metro', 'lightrail', 'tram', 'bus', 'ferry']);

const str = (v: unknown) => (typeof v === 'string' && v ? v : undefined);
export function fixOf(e: Entity): Fix {
  const p = e.props ?? {};
  return { id: e.id, kind: e.kind, source: e.source, lat: e.lat, lon: e.lon, speed: typeof e.speed === 'number' && Number.isFinite(e.speed) ? e.speed : undefined, t: Number.isFinite(e.t) ? e.t : undefined, label: str(e.label) ?? '',
    route: str(p.route), line: str(p.line), to: str(p.to), stop: str(p.stop), status: str(p.status), occupancy: str(p.occupancy), body: str(p.body), cars: typeof p.cars === 'number' && p.cars > 0 ? p.cars : undefined };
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
  /** A trip's id changes where the trip ends: Sydney Trains gives a train a new id at Central and at a line's end, often as it
   *  comes in, so a new id first seen at rest at a station is usually a train arriving there unseen, and is counted. Where
   *  another id's arrival there was counted no more than `twinBefore` ms before the new id was first seen, and that id was
   *  last seen between `twinEnded` ms before and `twinAfter` ms after it (it ended there as the new one began), the two are
   *  one train: the new id is not counted again. While such an id still reports there, the new one's arrival waits, up to
   *  `twinAfter`. Measured on the recorded hours of 7 December (handoff-hour.md, "Arrivals"):
   *  the old id is last seen from 45 s after to four minutes before the new one appears, and a train may stand ten minutes at
   *  a platform before its trip ends. A train's reports at a station are signalling places along its platform, not the
   *  platform, so the new id is seldom where the old one last stood (3 of 118 within a metre, most 50 to 230 m off, on the
   *  morning of 8 December): where the feed gives both their cars, two of another length are two trains. */
  twinBefore: 15 * 60e3, twinEnded: 120e3, twinAfter: 60e3,
};
/** The feeds whose places come too seldom to see a vehicle stand at a stop (Victoria's: a tram's place once a minute, a train's
 *  every 30 s), with how near the stretch between two places a stop must lie, metres, to be passed. A station's place is its
 *  middle, and the track may run 50 m from it. */
export const PASS: Record<string, number> = { 'tv-gtfsr-tram': 30, 'tv-gtfsr-bus': 30, 'tv-gtfsr-metro-train': 80, 'tv-gtfsr-vline': 80 };
/** How often, seconds, the feeds without a speed give a vehicle a new place (the median on the recorded hours). A vehicle has
 *  held its place only when a later report finds it still there, so `hold` is at least this and one look (15 s) more. */
export const CADENCE: Record<string, number> = { 'tv-gtfsr-tram': 60, 'tv-gtfsr-vline': 60, 'tv-gtfsr-metro-train': 30, 'tv-gtfsr-bus': 30, 'tfnsw-trains': 30 };
const LOOK = 15e3;
/** The feeds whose hold is timed from the look that first showed the vehicle's place, not from its report's own time, with
 *  how long, ms: every train feed of both cities. Sydney's trains: a train's report is 50 s old at the median when the watch
 *  first sees it (24 s at the tenth, 144 s at the ninetieth), so a hold timed from the report met 45 s on the second look at
 *  one report, and a train passing a station was counted there. A train at a platform seldom gives two reports there (its next
 *  report lay within 10 m of the last in 798 of 17,454), so two reports cannot be asked of it. A place standing in the feed
 *  45 s from the first look is met at 45 s where the server looks every 15 s, and at 60 s where a recording looks every 20:
 *  one stale report cannot meet it. On the recorded hours of 7 December (looks every 15 s) it finds 0.91 and 0.90 of the
 *  timetable at the stations trains alone serve in Sydney, 0.92 and 0.91 in Melbourne, with 2 to 8 stations at 1.5 times
 *  or more, where 30 s left 12 in each of Sydney's: a tenth missed, none invented. The tail that stays (Homebush; Malvern,
 *  West and Middle Footscray) is trains held by stations they run through, which wants the trip's stop pattern
 *  (handoff-hour.md, round 5). Pinned on all three recordings of each city, the interval between looks stated in each
 *  (tests/hour-round5.test.ts). */
export const SEEN_HOLD: Record<string, number> = { 'tfnsw-trains': 45e3, 'tv-gtfsr-metro-train': 45e3, 'tv-gtfsr-vline': 45e3 };

interface Seen {
  x: number; z: number; since: number; at: number; last?: Place; away: boolean; fix: Fix;
  /** the look that first showed its place */
  look: number;
  /** first seen, ms */
  first: number;
  /** at rest where first seen on its feed's first look (a start or restart): it came there unseen, and its station there is
   *  not counted; cleared when it moves */
  held: boolean;
  /** first seen after its feed's first look and not yet seen to move: a new id, perhaps a train's next trip (RULE.twinBefore) */
  fresh: boolean;
  /** its arrival counted at its last station, and whether a new id has since been taken for the same train */
  counted?: { t: number; twin: boolean };
  /** a new id's arrival, waiting while an id it may follow still reports there (`settle`) */
  pending?: { p: Place; t: number; how: How };
}

export class ArrivalWatch {
  private seen = new Map<string, Seen>();
  /** the new ids whose arrival waits (`Seen.pending`) */
  private waiting = new Set<string>();
  /** stop names a feed gave that no station in stations.json carries, with how often: for the hand-over */
  readonly unmatched = new Map<string, number>();
  /** vehicles left out because what the feed gave of them could not be read (no place, an id that is not words): each costs
   *  itself, not the look; counted since the last time it was said */
  bad = 0;
  constructor(private stations: Stations, private rule = RULE, private pass: Record<string, number> = PASS, private seenHold: Record<string, number> = SEEN_HOLD) {}

  /** The vehicles as they stand at `now`; returns the arrivals this moment completes. */
  observe(now: number, fixes: Iterable<Fix>): Arrival[] {
    const out: Arrival[] = [], all = [...fixes].filter((f) => f && VEHICLES.has(f.kind));
    const list = all.filter((f) => typeof f.id === 'string' && typeof f.source === 'string' && Number.isFinite(f.lat) && Number.isFinite(f.lon) && typeof f.label === 'string');
    this.bad += all.length - list.length;
    const here = new Set(list.map((f) => f.id));
    // the feeds this watch has seen before: a feed it has not (at a start or restart, or back after a long silence) is on its
    // first look, and every vehicle of it at a stop or platform came there unseen
    const known = new Set([...this.seen.values()].map((v) => v.fix.source));
    // each vehicle on its own: one that cannot be read costs itself
    for (const f of list) try {
      const x = toX(f.lon), z = toZ(f.lat), s = this.seen.get(f.id);
      const moved = !s || Math.hypot(s.x - x, s.z - z) > this.rule.same;
      const first = !known.has(f.source);
      const v: Seen = s ?? { x, z, since: f.t ?? now, look: now, at: now, away: true, fix: f, first: now, held: first, fresh: !first };
      if (s && moved) { v.held = false; v.fresh = false; if (v.pending) this.settle(f.id, v, here, out); }
      // a vehicle that has gone well beyond its last station may arrive there again
      if (v.last && Math.hypot(v.last.x - x, v.last.z - z) > 1.5 * reachOf(f.kind, v.last)) { v.away = true; v.counted = undefined; }
      const arrive = (p: Place, t: number, how: How) => {
        if (v.last === p && !v.away) return;
        v.last = p; v.away = false;
        // held: at a stop or platform on its feed's first look, it came there unseen; its station is where it is, and it
        // arrives at the next
        if (v.held) return;
        // a new id at rest: counted, unless the id it follows was counted here (`settle`)
        if (v.fresh) { v.pending = { p, t, how }; this.waiting.add(f.id); return; }
        v.counted = { t, twin: false };
        out.push({ vehicle: f.id, station: p.station.id, t: Math.round(t), how, fix: f });
      };
      if (f.status !== undefined) {
        // the feed names its stop: STOPPED_AT there is an arrival, wherever the stop's place is written
        if (f.status === 'STOPPED_AT') {
          // a name S wrote under another feed (a light rail stop reporting its railway station's name): the vehicle's own
          // stop is the nearest of its kind
          const elsewhere = !this.stations.named(f.source, f.stop, x, z) && this.stations.namedAnywhere(f.stop);
          const p = elsewhere ? this.stations.near(f.source, f.kind, x, z, this.stations.linesOf(f))?.p : this.stations.named(f.source, f.stop, x, z);
          if (p) arrive(p, f.t ?? now, 'status');
          else if (f.stop) { const k = `${f.source}|${f.stop}${elsewhere ? ' (another feed\'s name, no stop of this feed near)' : ''}`; this.unmatched.set(k, (this.unmatched.get(k) ?? 0) + 1); }
        }
      }
      if (f.speed !== undefined) {
        if (f.speed < this.rule.still) { const n = this.stations.near(f.source, f.kind, x, z, this.stations.linesOf(f)); if (n) arrive(n.p, f.t ?? now, 'speed'); }
      } else if (f.status === undefined) {
        if (!moved && s) {
          const seen = this.seenHold[f.source];
          if (seen !== undefined ? now - s.look >= seen : now - s.since >= Math.max(this.rule.hold, (CADENCE[f.source] ?? 0) * 1e3 + LOOK)) { const n = this.stations.near(f.source, f.kind, x, z, this.stations.linesOf(f)); if (n) arrive(n.p, s.since, 'hold'); }
        } else if (s && this.pass[f.source] && now - s.at <= this.rule.passGap && Math.hypot(s.x - x, s.z - z) <= this.rule.passMax
          && Math.hypot(s.x - x, s.z - z) / Math.max(1, gapOf(s, f, now) / 1000) <= this.rule.passSpeed) {
          // the stops on its line between its last place and this one, each reached at the time its share of the stretch gives
          for (const { p, f: share } of this.stations.along(f.source, f.kind, s.x, s.z, x, z, this.pass[f.source], this.stations.linesOf(f))) arrive(p, s.since + (now - s.since) * share, 'pass');
        }
      }
      if (moved) { v.x = x; v.z = z; v.since = f.t ?? now; v.look = now; }
      v.at = now; v.fix = f; this.seen.set(f.id, v);
    } catch { this.bad++; }
    // the new ids waiting: settled once no id they may follow still reports at their station, or they have waited
    // `twinAfter`, or they are gone
    for (const id of this.waiting) {
      const v = this.seen.get(id); if (!v?.pending) { this.waiting.delete(id); continue; }
      if (!here.has(id) || now - v.first >= this.rule.twinAfter || !this.awaited(id, v, v.pending.p, here)) this.settle(id, v, here, out);
    }
    for (const [id, v] of this.seen) if (now - v.at > this.rule.forget) { this.seen.delete(id); this.waiting.delete(id); }
    return out;
  }

  /** A new id's waiting arrival: not counted where it is a twin, else counted at the time it came to rest. */
  private settle(id: string, v: Seen, here: ReadonlySet<string>, out: Arrival[]) {
    const { p, t, how } = v.pending!; v.pending = undefined; this.waiting.delete(id);
    if (this.twin(id, v, p, here)) return;
    v.counted = { t, twin: false };
    out.push({ vehicle: id, station: p.station.id, t: Math.round(t), how, fix: v.fix });
  }

  /** Whether an id that a new id at `p` may follow still reports there: counted at `p` within `twinBefore` of the new one's
   *  first sight, not yet taken, and in this look. */
  private awaited(id: string, v: Seen, p: Place, here: ReadonlySet<string>): boolean {
    for (const [o, s] of this.seen) if (o !== id && here.has(o) && s.last === p && !s.away && s.counted && !s.counted.twin && s.counted.t >= v.first - this.rule.twinBefore) return true;
    return false;
  }

  /** Whether the new id `id`, at rest at `p`, is a train whose arrival there was counted under the id it ran in on: another id
   *  counted at `p` within `twinBefore` of the new one's first sight, no longer reporting (absent from this look, `here`), and
   *  last seen from `twinEnded` before to `twinAfter` after that sight; the nearest in time, which is then taken. */
  private twin(id: string, v: Seen, p: Place, here: ReadonlySet<string>): boolean {
    let best: Seen | undefined, gap = Infinity;
    for (const [o, s] of this.seen) {
      if (o === id || here.has(o) || s.last !== p || s.away || !s.counted || s.counted.twin || s.counted.t < v.first - this.rule.twinBefore) continue;
      if (s.at < v.first - this.rule.twinEnded || s.at > v.first + this.rule.twinAfter) continue;
      // a train of another length is another train
      if (s.fix.cars !== undefined && v.fix.cars !== undefined && s.fix.cars !== v.fix.cars) continue;
      if (Math.abs(s.at - v.first) < gap) { gap = Math.abs(s.at - v.first); best = s; }
    }
    if (best) best.counted!.twin = true;
    return !!best;
  }
}

/** The time between a vehicle's last two places: from their report times where the feed gives them, else from when this watch
 *  first saw the earlier place (a recording, which keeps no report time). */
const gapOf = (s: Seen, f: Fix, now: number) => (f.t !== undefined && s.fix.t !== undefined && f.t > s.fix.t ? f.t - s.fix.t : now - s.since);

/** The line a vehicle runs on as stations.json's `lines` name it: a Melbourne tram's or bus's route number ("86", "Route 892"
 *  → "892"), a Melbourne train's line ("Frankston"), Sydney's light rail and ferries ("L1", "F3"). */
export const lineOf = (f: Fix) => f.label.replace(/^Route /, '') || undefined;
