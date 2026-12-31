import { cityTime, distM } from '../../core/adapter.ts';
import { inBounds } from '../../../../shared/model.ts';

/** What the tramTRACKER website's data service gives, and what is made of it: which stops to ask so that few trams are missed,
 *  and where a tram is that gives arrival times and no position. The adapter is tramtracker.ts. */

/** A stop of the timetable. */
export interface Place { name: string; lat: number; lon: number }
/** One of tramTRACKER's stops, `s` metres along its route's line of stops. */
export interface ChainStop { no: number; lat: number; lon: number; s: number }
/** One direction of a route: its stops in order. `cut`: it begins before the first of them, outside the map. */
export interface Chain { route: number; up: boolean; to: string; cut?: boolean; stops: ChainStop[]; line: { key: string; name: string; color: string; textColor: string } }

/** One tram due at a stop, as the site gives it (the fields used). */
export interface Due {
  InternalRouteNo: number; HeadBoardRouteNo: string; VehicleNo: number; Destination: string; TramClass?: string; AirConditioned?: boolean; IsLowFloorTram?: boolean;
  PredictedArrivalDateTime: string; Latitude: number; Longitude: number; AVMTimestamp?: string;
}
/** A tram due at stop `stop`, from the reply had at `got`. */
export interface Row { car: number; stop: number; route: number; board: string; to: string; cls?: string; eta: number; got: number; lat?: number; lon?: number; at?: number }

/** "/Date(1798681908000+1100)/": the milliseconds are UTC already, the offset only says which clock to show. */
export const msDate = (s: string | undefined) => { const m = /\((-?\d+)/.exec(s ?? ''); return m ? +m[1] : undefined; };

/** The trams due in one reply. A row without a fleet number is a timetabled tram nothing has been heard of; 0, 0 is no position. */
export function rowsOf(list: Due[] | null | undefined, stop: number, got: number): Row[] {
  const out: Row[] = [];
  for (const d of list ?? []) {
    const eta = msDate(d.PredictedArrivalDateTime), at = d.AVMTimestamp ? cityTime(d.AVMTimestamp) : undefined; if (!(d.VehicleNo > 0) || !eta) continue;
    const here = !!d.Latitude && !!d.Longitude && inBounds(d.Latitude, d.Longitude, 0.03) && at != null && at < got + 60e3;
    out.push({ car: d.VehicleNo, stop, route: d.InternalRouteNo, board: d.HeadBoardRouteNo, to: (d.Destination ?? '').trim(), cls: d.TramClass || undefined, eta, got, at, ...(here ? { lat: d.Latitude, lon: d.Longitude } : {}) });
  }
  return out;
}

// ---- the stops, placed ---------------------------------------------------------------------------

const words = (s: string) => new Set(s.toLowerCase().replace(/[^a-z0-9 ]+/g, ' ').split(' ').filter((w) => w && !/^(st|rd|ave|pde|the|and|station|railway)$/.test(w)));
/** What leaving a stop out costs, in metres of route, for each route that uses it; and one at either end, where leaving it out
 *  always makes the way shorter. */
const SKIP = 400, SKIP_END = 2500;
/** Where each stop of a route is. tramTRACKER names its stops ("15 Alexandra Pde") without a place; the timetable places them
 *  ("Alexandra Pde/Nicholson St #15"). Of the timetable's stops with the same number, one is taken that shares words of the name
 *  and lies near the stops before and after: worked out for the whole route together, as the shortest way through it, since the
 *  numbers begin again on every line out of the city. A stop that makes the way much longer is left out: some lists have the
 *  stops of a diversion in among the usual ones, a kilometre to the side. `routes`, how many routes use a stop, tells which are
 *  the usual ones. */
export function placeStops(names: { no: number; name: string }[], stops: Place[], routes: (no: number) => number = () => 1): ChainStop[] {
  const byFlag = new Map<string, Place[]>();
  for (const s of stops) { const m = /#(\w+)$/.exec(s.name); if (m) { const k = m[1].toLowerCase(); (byFlag.get(k) ?? byFlag.set(k, []).get(k)!).push(s); } }
  interface Pick { p: Place; no: number; cost: number; prev: Pick | null }
  // `skipped`: the cost of leaving out every stop before this one, in the middle of the way
  const steps: { picks: Pick[]; skipped: number; skip: number }[] = []; let skipped = 0;
  for (const n of names) {
    const m = /^(\w+)\s+(.*)$/.exec(n.name.trim()); if (!m) continue; const w = words(m[2]), picks: Pick[] = [];
    for (const p of byFlag.get(m[1].toLowerCase()) ?? []) {
      const have = words(p.name); let hit = 0; for (const x of w) if (have.has(x)) hit++; if (!hit) continue;
      let cost = steps.length * SKIP_END, prev: Pick | null = null;
      for (const q of steps) for (const o of q.picks) { const c = o.cost + (skipped - q.skipped - q.skip) + distM(o.p.lat, o.p.lon, p.lat, p.lon); if (c < cost) { cost = c; prev = o; } }
      picks.push({ p, no: n.no, cost: cost + (1 - hit / w.size) * 1500, prev });
    }
    if (picks.length) { const skip = SKIP * routes(n.no); steps.push({ picks, skipped, skip }); skipped += skip; }
  }
  let end: Pick | null = null, least = Infinity;
  for (const [i, q] of steps.entries()) for (const o of q.picks) { const c = o.cost + (steps.length - 1 - i) * SKIP_END; if (c < least) { least = c; end = o; } }
  const out: ChainStop[] = []; for (; end; end = end.prev) out.unshift({ no: end.no, lat: end.p.lat, lon: end.p.lon, s: 0 });
  for (let i = 1; i < out.length; i++) out[i].s = out[i - 1].s + distM(out[i - 1].lat, out[i - 1].lon, out[i].lat, out[i].lon);
  return out;
}

/** The place `s` metres along a route, and the way it runs there, in degrees. */
export function alongChain(c: Chain, s: number): { lat: number; lon: number; heading: number } {
  const p = c.stops; let i = 1; while (i < p.length - 1 && p[i].s < s) i++;
  const a = p[i - 1], b = p[i], t = Math.min(1, Math.max(0, (s - a.s) / (b.s - a.s || 1))), k = Math.cos((a.lat * Math.PI) / 180);
  return { lat: a.lat + (b.lat - a.lat) * t, lon: a.lon + (b.lon - a.lon) * t, heading: (Math.atan2((b.lon - a.lon) * k, b.lat - a.lat) * 180 / Math.PI + 360) % 360 };
}
/** How far along a route a place is, and how far off it. */
export function onChain(c: Chain, lat: number, lon: number): { s: number; off: number } {
  const k = 111_195, kx = k * Math.cos((lat * Math.PI) / 180); let off = Infinity, s = 0;
  for (let i = 1; i < c.stops.length; i++) {
    const a = c.stops[i - 1], b = c.stops[i], ax = (a.lon - lon) * kx, ay = (a.lat - lat) * k, dx = (b.lon - a.lon) * kx, dy = (b.lat - a.lat) * k;
    const t = Math.min(1, Math.max(0, -(ax * dx + ay * dy) / (dx * dx + dy * dy || 1))), d = Math.hypot(ax + dx * t, ay + dy * t);
    if (d < off) { off = d; s = a.s + (b.s - a.s) * t; }
  }
  return { s, off };
}

// ---- which stops to ask --------------------------------------------------------------------------

/** A stop's reply names the next three trams of each route, so a route is asked at a stop in every stretch this long (metres):
 *  three trams ten minutes apart take up about 8 km. */
export const STRETCH = 4500;
/** The last stretch before a terminus, short, since a tram past the last stop asked is heard of no more. */
const TAIL = 900;
/** The fewest stops, about, that ask every route once in each stretch: stops many routes share come first. */
export function stopsToAsk(chains: Chain[], stretch = STRETCH): number[] {
  const need = new Map<string, Set<number>>(), of = new Map<number, Set<string>>();
  chains.forEach((c, ci) => {
    const len = c.stops.at(-1)?.s ?? 0, n = Math.max(1, Math.round((len - TAIL) / stretch)), w = (len - TAIL) / n;
    c.stops.forEach((p, i) => {
      if (i === 0) return; // no tram is on its way to where it starts
      const k = `${ci}:${p.s >= len - TAIL ? 'end' : Math.floor(p.s / w)}`;
      (need.get(k) ?? need.set(k, new Set()).get(k)!).add(p.no); (of.get(p.no) ?? of.set(p.no, new Set()).get(p.no)!).add(k);
    });
  });
  const out: number[] = [], left = new Set(need.keys());
  while (left.size) {
    let best = 0, bn = 0; for (const [no, ks] of of) { let n = 0; for (const k of ks) if (left.has(k)) n++; if (n > bn) { bn = n; best = no; } }
    out.push(best); for (const k of of.get(best)!) left.delete(k);
  }
  return out;
}

// ---- where the trams are -------------------------------------------------------------------------

/** What the site knows of one tram now. `s` is how far along `chain` it is. */
export interface Tram { car: number; row: Row; chain?: Chain; s?: number; lat: number; lon: number; heading?: number; t: number; estimated: boolean }
/** A reported place, or an arrival time, older than this is not used. */
export const MAX_AGE = 5 * 60e3;
/** Metres a second along a route, stops included, where no tram tells: about 16 km/h. */
const PACE = 4.4;
const median = (l: number[]) => l.sort((a, b) => a - b)[l.length >> 1];
const plainTo = (s: string) => [...words(s)].join(' ');

/** The direction of a route a row's tram is running in: the one that has the stop, and of two (at a terminus) the one that goes
 *  where the tram does, or else the one it is not at the start of. */
export function chainOf(chains: Chain[], r: Row): { chain: Chain; s: number } | undefined {
  let best: { chain: Chain; s: number } | undefined, bk = -1;
  for (const chain of chains) {
    if (chain.route !== r.route) continue; const i = chain.stops.findIndex((p) => p.no === r.stop); if (i < 0) continue;
    const k = (plainTo(chain.to) === plainTo(r.to) ? 2 : 0) + (i > 0 ? 1 : 0); if (k > bk) { bk = k; best = { chain, s: chain.stops[i].s }; }
  }
  return best;
}

/** Every tram in `rows` once, where it is at `now`. One that reported a place is there. One that did not is as far short of the
 *  next stop it is due at as trams of its route cover in the time left, by the trams that gave both (`estimated`); standing at
 *  the start of its route if it is due to leave within four minutes, and left out if it leaves later (or is still off the map). `was`, how far along each
 *  estimated tram stood last time, keeps one from running backwards when its arrival slips. */
export function placeTrams(rows: Row[], chains: Chain[], now: number, was: Map<number, { chain: string; s: number }> = new Map()): Tram[] {
  const by = new Map<number, Row[]>(); for (const r of rows) if (now - r.got < MAX_AGE) (by.get(r.car) ?? by.set(r.car, []).get(r.car)!).push(r);
  const paces = new Map<Chain, number[]>(), all: number[] = [], out: Tram[] = [], guess: [number, Row[]][] = [], next = new Map<number, { chain: string; s: number }>();
  for (const [car, rs] of by) {
    const seen = rs.filter((r) => r.lat != null && now - r.at! < MAX_AGE).sort((a, b) => b.at! - a.at!)[0]; if (!seen) { guess.push([car, rs]); continue; }
    const due = rs.filter((r) => r.eta > now).sort((a, b) => a.eta - b.eta)[0] ?? seen, c = chainOf(chains, due), on = c && onChain(c.chain, seen.lat!, seen.lon!), near = !!on && on.off < 300;
    if (near) for (const r of rs) if (r.lat != null) {
      const q = chainOf(chains, r); if (q?.chain !== c!.chain) continue;
      const d = q.s - onChain(q.chain, r.lat, r.lon!).s, sec = (r.eta - r.at!) / 1000, v = d / sec; if (sec < 120 || sec > 1500 || v < 1.5 || v > 12) continue;
      (paces.get(q.chain) ?? paces.set(q.chain, []).get(q.chain)!).push(v); all.push(v);
    }
    out.push({ car, row: due, chain: c?.chain, s: near ? on!.s : undefined, lat: seen.lat!, lon: seen.lon!, heading: near ? alongChain(c!.chain, on!.s).heading : undefined, t: seen.at!, estimated: false });
  }
  const usual = all.length >= 5 ? median(all) : PACE;
  for (const [car, rs] of guess) {
    // the newest word of each stop only; a stop passed half a minute ago may still be the next it is heard of at
    const row = rs.filter((r) => r.eta > now - 30e3).sort((a, b) => a.eta - b.eta)[0], c = row && chainOf(chains, row); if (!row || !c) continue;
    const own = paces.get(c.chain), pace = own && own.length >= 3 ? median(own) : usual;
    let s = c.s - Math.max(0, (row.eta - now) / 1000) * pace; if (s < (c.chain.cut ? 0 : -240 * pace)) continue; s = Math.max(0, s);
    const key = `${c.chain.route}:${c.chain.up}`, w = was.get(car); if (w?.chain === key && s < w.s && w.s - s < 400) s = w.s;
    next.set(car, { chain: key, s });
    out.push({ car, row, chain: c.chain, s, ...alongChain(c.chain, s), t: row.got, estimated: true });
  }
  was.clear(); for (const [k, v] of next) was.set(k, v);
  return out;
}
