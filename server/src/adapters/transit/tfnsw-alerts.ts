import { defineAdapter, plain } from '../../core/adapter.ts';
import { inBounds, type CityEvent } from '../../../../shared/model.ts';
import { BUS_COLOR, busLine, busRoutesHere, lineName, schedule, stopName, tfnsw, type Mode, type Route, type Schedule } from './_tfnsw.ts';
import { msg, msgs, num, pb, str, type Msg } from './_gtfs.ts';

// GTFS-realtime Alert enums
const EFFECT = ['', 'no service', 'reduced service', 'significant delays', 'detour', 'additional service', 'modified service', 'other effect', 'unknown effect', 'stop moved', 'no effect', 'accessibility issue'];
const CAUSE = ['', 'unknown cause', 'other cause', 'technical problem', 'industrial action', 'demonstration', 'accident', 'holiday', 'weather', 'maintenance', 'construction', 'police activity', 'medical emergency'];

/** English text of a TranslatedString (the plain one, not en/html). */
const text = (m: Msg | undefined) => { const t = msgs(m, 1); return str(t.find((x) => (str(x, 2) ?? 'en') === 'en') ?? t[0], 1); };
/** Long notices are cut at the end of their first sentence. */
const headline = (h: string) => { const s = plain(h, 400); return s.length <= 140 ? s : plain(/^.{30,160}?[.!?](?=\s)/.exec(s)?.[0] ?? s, 160).replace(/\.$/, ''); };

/** TfNSW gives no severity: fixed-guideway trouble outranks bus trouble, and planned work matters only once it has begun. */
export function severity(effect: number, rail: boolean, title: string, start: number | undefined, now = Date.now()): CityEvent['severity'] {
  const fresh = start == null || now - start < 3 * 86400e3;
  switch (effect) {
    case 1: return rail ? (fresh ? 3 : 2) : 1;
    case 2: case 3: return rail ? 2 : 1;
    case 6: return rail ? (/buses replace|do not run|no (trains|services)/i.test(title) ? (fresh ? 2 : 1) : 1) : 0;
    case 11: return 1;
    default: return 0;
  }
}

const MODES: Mode[] = ['trains', 'metro', 'lightrail', 'ferries'];

/** Service alerts for every mode, kept to the lines and bus routes that run in the city and to what is in effect now. */
export default defineAdapter({
  id: 'tfnsw-alerts', where: 'AU-NSW',
  intervalMs: 3 * 60e3,
  requires: ['TFNSW_API_KEY'],
  async poll(ctx) {
    const sch: Schedule[] = [];
    for (const m of MODES) try { sch.push(await schedule(ctx, m)); } catch (e) { ctx.log(`${m} timetable: ${e}`); }
    const route = (id: string) => sch.map((s) => s.routes.get(id)).find(Boolean) as Route | undefined, now = Date.now();
    const stop = (id: string) => { for (const s of sch) { const x = s.stops.get(id); if (x) return { lat: x.lat, lon: x.lon, place: stopName(s, id) }; } };
    for (const [r, t] of busRoutesHere) if (now - t > 6 * 3600e3) busRoutesHere.delete(r);
    const feed = pb(await tfnsw(ctx, '/v2/gtfs/alerts/all')), feedT = (num(msg(feed, 1), 3) ?? 0) * 1000 || now, out: CityEvent[] = [];
    for (const ent of msgs(feed, 2)) {
      const a = msg(ent, 5), id = str(ent, 1); if (!a || !id) continue;
      const periods = msgs(a, 1).map((p) => ({ start: (num(p, 1) ?? 0) * 1000 || undefined, end: (num(p, 2) ?? 0) * 1000 || undefined }));
      const on = periods.find((p) => (p.start ?? 0) <= now && (p.end ?? Infinity) >= now); if (periods.length && !on) continue;
      const sel = msgs(a, 5).map((e) => ({ route: str(e, 2), stop: str(e, 5) }));
      const rail = sel.map((e) => e.route && route(e.route)).filter(Boolean) as Route[], bus = sel.map((e) => e.route).filter((r) => r && busRoutesHere.has(r)) as string[];
      const at = sel.map((e) => e.stop && stop(e.stop)).find(Boolean);
      if (!rail.length && !bus.length && !at) continue; // elsewhere in NSW
      if (at && !inBounds(at.lat, at.lon, 0.05)) continue;
      const effect = num(a, 7) ?? 8, cause = num(a, 6) ?? 1, title = headline(text(msg(a, 10)) ?? ''); if (!title) continue;
      const desc = plain(text(msg(a, 11)) ?? '', 220), lines = [...new Set([...rail.map((r) => r.line), ...bus.map(busLine)])];
      out.push({
        id: 'tfnsw-alerts:' + id, kind: effect === 11 ? 'elevator-outage' : 'transit-alert', source: 'tfnsw-alerts', title,
        detail: [desc && desc !== title ? desc : '', cause > 2 && CAUSE[cause] ? `Cause: ${CAUSE[cause]}` : ''].filter(Boolean).join(' · ') || undefined,
        ...(at ?? {}), t: on?.start ?? feedT, start: on?.start, end: on?.end, severity: severity(effect, rail.length > 0, title, on?.start, now), basis: 'observed',
        url: text(msg(a, 8)) || undefined, expires: now + 10 * 60e3,
        props: { effect: EFFECT[effect] || undefined, routes: lines.length ? lines.slice(0, 12) : undefined, lines: rail.length ? [...new Set(rail.map(lineName))].slice(0, 6) : undefined, color: rail[0]?.color ?? (bus.length ? BUS_COLOR : undefined), accessibility: effect === 11 || undefined },
      });
    }
    ctx.setEvents(out);
  },
});
