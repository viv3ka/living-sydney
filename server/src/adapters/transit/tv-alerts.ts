import { defineAdapter, plain } from '../../core/adapter.ts';
import { inBounds, type CityEvent } from '../../../../shared/model.ts';
import { CAUSE, EFFECT, headline, msg, msgs, num, pb, severity, str, text } from './_gtfs.ts';
import { findLine, kindOf, lineKey, lineName, stopName, timetable, tv, type Line, type Mode, type Timetable } from './_ptv.ts';

/** GTFS-realtime severity_level, where a feed gives it: INFO, WARNING, SEVERE. */
const LEVEL: Record<number, CityEvent['severity']> = { 2: 0, 3: 2, 4: 3 };

/** One alert feed's alerts that are in effect now and touch the city. Trains and trams run only in and around Melbourne, so their
 *  alerts are kept even when they name no line or stop; a bus or V/Line alert must name a route or a stop in the city. */
export function alertEvents(source: string, mode: Mode, buf: Buffer, tt: Timetable, now = Date.now()): CityEvent[] {
  const feed = pb(buf), feedT = (num(msg(feed, 1), 3) ?? 0) * 1000 || now, out: CityEvent[] = [];
  for (const ent of msgs(feed, 2)) {
    const a = msg(ent, 5), id = str(ent, 1); if (!a || !id) continue;
    const periods = msgs(a, 1).map((p) => ({ start: (num(p, 1) ?? 0) * 1000 || undefined, end: (num(p, 2) ?? 0) * 1000 || undefined }));
    const on = periods.find((p) => (p.start ?? 0) <= now && (p.end ?? Infinity) >= now); if (periods.length && !on) continue;
    const sel = msgs(a, 5).map((e) => ({ route: str(e, 2), trip: str(msg(e, 4), 1), stop: str(e, 5) }));
    const lines = [...new Set(sel.map((e) => (e.route || e.trip ? findLine(tt, mode, e.route, e.trip) : undefined)).filter(Boolean) as Line[])];
    const where = sel.map((e) => { const s = e.stop ? tt.stops.get(e.stop) : undefined; return s && { lat: s.lat, lon: s.lon, place: stopName(tt, e.stop) }; }).find(Boolean);
    const local = lines.filter((l) => l.folder !== '6'); // regional town buses run in the city only where a stop says so
    if (!where && !local.length && !(mode === 'metro' || mode === 'tram')) continue;
    if (where && !inBounds(where.lat, where.lon, 0.05)) continue;
    const effect = num(a, 7) ?? 8, cause = num(a, 6) ?? 1, title = headline(text(msg(a, 10)) ?? ''); if (!title) continue;
    const rail = lines.some((l) => kindOf(l) !== 'bus') || (!lines.length && mode !== 'bus');
    const desc = plain(text(msg(a, 11)) ?? '', 220), names = [...new Set(lines.map(lineName))];
    out.push({
      id: `${source}:${mode}:${id}`, kind: effect === 11 ? 'elevator-outage' : 'transit-alert', source, title,
      detail: [desc && desc !== title ? desc : '', cause > 2 && CAUSE[cause] ? `Cause: ${CAUSE[cause]}` : ''].filter(Boolean).join(' · ') || undefined,
      ...(where ?? {}), t: on?.start ?? feedT, start: on?.start, end: on?.end, basis: 'observed',
      severity: LEVEL[num(a, 14) ?? 0] ?? severity(effect, rail, title, on?.start, now),
      url: text(msg(a, 8)) || undefined, expires: now + 10 * 60e3,
      // routes: the keys vehicles carry as props.route ("Frankston", "96"), which server/src/intel/rules.ts matches alerts by
      props: { effect: EFFECT[effect] || undefined, routes: lines.length ? [...new Set(lines.map(lineKey))].slice(0, 12) : undefined, lines: names.length ? names.slice(0, 8) : undefined, color: lines[0]?.color, accessibility: effect === 11 || undefined },
    });
  }
  return out;
}

/** The portal documents alert feeds for metropolitan trains and trams. Paths of the same form for buses and V/Line answered an
 *  unkeyed request the way the documented ones do (401), so they are asked too, but a failure there only pauses them an hour. */
const FEEDS: { mode: Mode; documented: boolean }[] = [{ mode: 'metro', documented: true }, { mode: 'tram', documented: true }, { mode: 'bus', documented: false }, { mode: 'vline', documented: false }];
const resting = new Map<Mode, number>();

/** Service alerts for trains, trams, buses and V/Line, kept to what is in effect now in the city. Each feed is its own scope. */
export default defineAdapter({
  id: 'tv-gtfsr-alerts', where: 'AU-VIC',
  intervalMs: 3 * 60e3,
  requires: ['TRANSPORT_VIC_KEY'],
  async poll(ctx) {
    const tt = await timetable(ctx); let ok = 0, err: unknown;
    for (const { mode, documented } of FEEDS) {
      if ((resting.get(mode) ?? 0) > Date.now()) continue;
      let buf: Buffer;
      try { buf = await tv(ctx, `/${mode}/service-alerts`); } catch (e) {
        ctx.log(`${mode} alerts: ${e}${documented ? '' : '; not asked again for an hour'}`);
        if (documented) err = e; else resting.set(mode, Date.now() + 3600e3);
        continue;
      }
      if (documented) ok++;
      ctx.setEvents(alertEvents('tv-gtfsr-alerts', mode, buf, tt), mode);
    }
    if (!ok) throw err ?? new Error('no alert feed answered');
  },
});
