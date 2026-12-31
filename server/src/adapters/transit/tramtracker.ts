import { defineAdapter, HttpError, type AdapterContext } from '../../core/adapter.ts';
import type { Entity } from '../../../../shared/model.ts';
import { findLine, lineKey, lineName, onTrams, reportedTrams, timetable, tramsHeard } from './_ptv.ts';
import { MAX_AGE, placeStops, placeTrams, rowsOf, stopsToAsk, type Chain, type Due, type Row, type Tram } from './_tramtracker.ts';

/** The trams Transport Victoria's feed leaves out (about half), from the data service behind Yarra Trams' tramTRACKER website.
 *  registry/melbourne/transit.json has the terms and docs/melbourne/handoff-tramtracker.md what was found. It answers for one
 *  stop at a time with the next three trams of each route, so the adapter goes round a set of stops that hears of nearly every
 *  tram (stopsToAsk), a sixth of them at each poll. Most trams give a place; those that give only arrival times are placed
 *  from them, marked `estimated` and drawn see-through (web/src/live/fleet.ts). Trams the feed has are never given twice.
 *
 *  An operator can withdraw it: WITHDRAW_SOURCES=tramtracker-web (docs/DEPLOY.md). So its trams have ids of their own, what it
 *  keeps goes through cacheSet, and it gives no crowding, which would go into averages that do not keep their source. */
export const ID = 'tramtracker-web';
const API = 'https://tramtracker.com.au/Controllers/';
/** Polls in a round of all the stops: three minutes at a poll every 30 s, about 40 requests a minute for its 120 stops. */
const ROUND = 6;
/** Between one request and the next. */
const PAUSE = 150;
const nap = (ms: number) => new Promise((r) => setTimeout(r, ms));

interface Answer<T> { ResponseObject?: T | null; responseObject?: T | null; HasError?: boolean; hasError?: boolean; errorMessage?: string | null }
async function ask<T>(ctx: AdapterContext, path: string): Promise<T> {
  const r = await ctx.json<Answer<T>>(API + path, { conditional: false, timeoutMs: 15e3 }), v = r.ResponseObject ?? r.responseObject;
  if (r.HasError || r.hasError || v == null) throw new Error(`tramTRACKER: ${r.errorMessage || 'an empty answer'}`);
  return v;
}

/** Every route's stops on the map, each way, in order and placed; kept for a week. */
async function chainsOf(ctx: AdapterContext): Promise<Chain[]> {
  const kept = ctx.cacheGet<Chain[]>('chains'); if (kept?.length) return kept;
  const tt = await timetable(ctx), stops = [...tt.stops.values()].filter((s) => /#\w+$/.test(s.name)), out: Chain[] = [], bad: string[] = [];
  interface Way { RouteNo: number; InternalRouteNo: number; Destination: string; IsUpDestination: boolean }
  const lists: [Way, { no: number; name: string }[]][] = [], used = new Map<number, number>();
  for (const r of await ask<Way[]>(ctx, 'GetAllRoutes.ashx')) {
    await nap(PAUSE);
    const list = (await ask<{ StopNo: number; StopName: string }[]>(ctx, `GetStopsByRouteAndDirection.ashx?r=${r.InternalRouteNo}&u=${r.IsUpDestination}`)).map((s) => ({ no: s.StopNo, name: s.StopName }));
    lists.push([r, list]); for (const { no } of list) used.set(no, (used.get(no) ?? 0) + 1);
  }
  for (const [r, list] of lists) {
    const placed = placeStops(list, stops, (no) => used.get(no) ?? 1), l = findLine(tt, 'tram', String(r.RouteNo));
    if (!l || placed.length < Math.min(10, list.length * 0.6)) { bad.push(`${r.RouteNo} to ${r.Destination}`); continue; }
    out.push({ route: r.InternalRouteNo, up: r.IsUpDestination, to: r.Destination, stops: placed, cut: placed[0].no !== list[0].no || undefined, line: { key: lineKey(l), name: lineName(l), color: l.color, textColor: l.textColor } });
  }
  if (!out.length) throw new Error('tramTRACKER: no route’s stops could be placed');
  if (bad.length) ctx.log(`left out, their stops not found in the timetable: ${bad.join(', ')}`);
  // with a route missing, look again tomorrow
  ctx.cacheSet('chains', out, (bad.length ? 1 : 7) * 864e5); return out;
}

export function tramEntity(t: Tram): Entity {
  const l = t.chain?.line, r = t.row, route = l?.key ?? r.board;
  return {
    id: `${ID}:${t.car}`, kind: 'tram', source: ID, basis: t.estimated ? 'estimated' : 'observed', label: route,
    lat: +t.lat.toFixed(6), lon: +t.lon.toFixed(6), heading: t.heading == null ? undefined : Math.round(t.heading), t: t.t, expires: r.got + MAX_AGE,
    props: { route, line: l?.name ?? `Route ${route}`, color: l?.color ?? '#78BE20', textColor: l?.textColor ?? '#FFFFFF', service: 'Tram', to: r.to || undefined, vehicle: String(t.car), fleet: r.cls ? `${r.cls} class` : undefined },
  };
}

/** The adapter's state between polls: what each stop last answered. */
export class Round {
  heard = new Map<number, Row[]>(); private at = 0; private quiet = 0; private was = new Map<number, { chain: string; s: number }>();
  /** The stops to ask now, a part of the round. While no stop has a tram to tell of (most nights), two at a time. */
  turn(stops: number[]): number[] {
    const n = Math.min(stops.length, this.quiet >= stops.length ? 2 : Math.ceil(stops.length / ROUND)), out = Array.from({ length: n }, (_, i) => stops[(this.at + i) % stops.length]);
    this.at = (this.at + n) % stops.length; return out;
  }
  hear(stop: number, rows: Row[]) { this.heard.set(stop, rows); this.quiet = rows.length ? 0 : this.quiet + 1; }
  /** The trams now, less those `have` holds. */
  trams(chains: Chain[], now: number, have: ReadonlySet<string>): Entity[] {
    return placeTrams([...this.heard.values()].flat(), chains, now, this.was).filter((t) => !have.has(String(t.car))).map(tramEntity);
  }
}

const round = new Round(), started = Date.now(); let show: (() => void) | undefined;
// a tram that Transport Victoria's feed takes up or drops changes hands as that feed is read, so it is never on the map twice
onTrams(() => show?.());

export default defineAdapter({
  id: ID, where: 'AU-VIC', intervalMs: 30e3, optional: ['TRANSPORT_VIC_KEY'], staleAfterMs: MAX_AGE,
  async poll(ctx) {
    const chains = await chainsOf(ctx), stops = stopsToAsk(chains); let failed: unknown, ok = 0, n = 0;
    show = () => {
      const now = Date.now();
      // after a start, wait for the feed's own first list, or every tram would be shown as this source's and then change hands
      if (ctx.secret('TRANSPORT_VIC_KEY') && !tramsHeard() && now - started < 90e3) return;
      ctx.setEntities(round.trams(chains, now, reportedTrams(now)));
    };
    for (const stop of round.turn(stops)) {
      if (ctx.signal.aborted) return; if (n++) await nap(PAUSE);
      try { round.hear(stop, rowsOf(await ask<Due[]>(ctx, `GetNextPredictionsForStop.ashx?stopNo=${stop}&routeNo=0&isLowFloor=false`), stop, Date.now())); ok++; }
      catch (e) { failed = e; if (e instanceof HttpError && [401, 403, 429, 503].includes(e.status)) throw e; if (n - ok >= 3) throw e; }
    }
    if (!ok && failed) throw failed;
    show();
  },
});
