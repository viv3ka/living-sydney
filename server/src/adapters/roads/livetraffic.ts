import { cityOffsetMs, defineAdapter, plain, redact } from '../../core/adapter.ts';
import { inBounds, type CityEvent } from '../../../../shared/model.ts';
import type { P } from './_util.ts';

const SITE = 'https://www.livetraffic.com/traffic/hazards/', MIN = 60e3, HOUR = 60 * MIN;
const LABEL: Record<string, string> = {
  CRASH: 'Crash', BREAKDOWN: 'Breakdown', HAZARD: 'Hazard', 'HEAVY TRAFFIC': 'Heavy traffic', 'ADVERSE WEATHER': 'Adverse weather', FLOODING: 'Flooding', BUSHFIRE: 'Bush fire',
  'TRAFFIC LIGHTS BLACKED OUT': 'Traffic lights out', 'TRAFFIC LIGHTS FLASHING YELLOW': 'Traffic lights flashing yellow', 'CHANGED TRAFFIC CONDITIONS': 'Changed traffic conditions',
  'EMERGENCY ROADWORK': 'Emergency roadwork', 'SCHEDULED ROADWORK': 'Roadwork', 'SPECIAL EVENT': 'Special event', 'FERRY OUT OF SERVICE': 'Vehicle ferry out of service',
};
const one = (v: unknown) => String(v ?? '').replace(/\s+/g, ' ').trim(), real = (v: unknown) => { const s = one(v); return s && s !== 'null' ? s : ''; };
const sentence = (s: string) => { const t = one(s).toLowerCase().replace(/\b4wd\b/, '4WD'); return t ? t[0].toUpperCase() + t.slice(1) : t; };
/** Roadwork notices end with whom to ring; the map has no use for that. Australian numbers do not fit core redact()'s pattern. */
const hush = (s: string) => redact(s).replace(/(?:\+61|\b0|\b1[38]00)[\d ]{7,12}\d/g, '[phone]');

/** Google's encoded polyline, five decimal places, to [lat, lon] points. */
function decode(s: string): P[] {
  const out: P[] = []; let i = 0, lat = 0, lon = 0;
  const next = () => { let r = 0, sh = 0, b: number; do { b = s.charCodeAt(i++) - 63; r |= (b & 31) << sh; sh += 5; } while (b >= 32 && i < s.length); return r & 1 ? ~(r >> 1) : r >> 1; };
  while (i < s.length) { lat += next(); lon += next(); out.push([lat / 1e5, lon / 1e5]); }
  return out;
}
const thin = (p: P[], max = 60): P[] => { const k = Math.ceil(p.length / max); return p.filter((_, i) => i % k === 0 || i === p.length - 1).map(([a, b]): P => [+a.toFixed(5), +b.toFixed(5)]); };

const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const onDay = (from: string, d: number) => (/^Every/.test(from) ? true : /^Weekday/.test(from) ? d >= 1 && d <= 5 : /^Weekend/.test(from) ? d === 0 || d === 6 : DAYS[d] === from);
const clock = (s: string): number | null => { const m = /^(\d{1,2}):(\d\d)\s*(am|pm)$/i.exec(one(s)); return m ? (+m[1] % 12 + (/pm/i.test(m[3]) ? 12 : 0)) * 60 + +m[2] : null; };
/** The period of a weekly timetable ("Sunday, 11:30pm to 5:00am") that holds at `now`, in the city's own clock. */
export function current(periods: any[], now: number): any | undefined {
  const local = new Date(now + cityOffsetMs(now)), d = local.getUTCDay(), m = local.getUTCHours() * 60 + local.getUTCMinutes();
  return periods.find((p) => {
    const from = one(p.fromDay), a = clock(p.startTime), b = clock(p.finishTime);
    if (a == null) return onDay(from, d);
    if (b == null) return onDay(from, d) && m >= a;
    return b > a ? onDay(from, d) && m >= a && m < b : (onDay(from, d) && m >= a) || (onDay(from, (d + 6) % 7) && m < b);
  });
}
/** When the period that holds at `now` began and when it ends, as epoch ms: tonight's shift, not the months the project runs. */
export function shift(p: any, now: number): [number, number] {
  const off = cityOffsetMs(now), local = now + off, day = local - (local % 864e5), m = (local % 864e5) / MIN, a = clock(p.startTime) ?? 0, b = clock(p.finishTime) ?? 1440, late = b <= a && m < b;
  return [day + (late ? a - 1440 : a) * MIN - off, day + (b > a || late ? b : b + 1440) * MIN - off];
}
const span = (p: any) => `${one(p.fromDay).replace(/^(Every|Week).*/, (m) => m.toLowerCase())}, ${one(p.startTime)}${one(p.finishTime) ? ' to ' + one(p.finishTime) : ''}`;

/** One hazard as an event, or nothing if it is over, not yet near, or off the map. */
export function hazard(f: any, file: string, now: number): CityEvent | undefined {
  const p = f.properties ?? {}, c = f.geometry?.coordinates; if (p.ended || f.geometry?.type !== 'Point' || !inBounds(c[1], c[0])) return;
  const main = one(p.mainCategory), disp = one(p.displayName), sub = real(p.subCategoryA), planned = p.incidentKind === 'Planned', r = p.roads?.[0] ?? {};
  const start: number | undefined = p.start ?? p.created ?? undefined, end: number | undefined = typeof p.end === 'number' ? p.end : undefined;
  if ((end && end < now) || (planned && start && start > now + (file === 'majorevent' ? 7 * 24 : 36) * HOUR)) return;

  // what it is
  let name = LABEL[main] ?? sentence(main), rest = '';
  if (main === 'SPECIAL EVENT') name = `Special event: ${disp && disp.toUpperCase() !== main ? (disp === disp.toUpperCase() ? sentence(disp) : disp) : 'road changes'}`;
  else if (/^SPECIAL EVENT CLEARWAYS/i.test(disp)) { name = 'Special event clearways'; rest = disp.slice(23); }
  else if (main && disp.toUpperCase().startsWith(main)) rest = disp.slice(main.length);
  rest = rest.replace(/^[\s:–-]+/, '').trim();
  // a crash is named without its parties: "car, pedestrian" says more about a person than a map should
  if (main === 'CRASH') rest = ''; else if (!rest && sub) rest = sub;
  // "Car", "Lost load" and "Truck, Car" are descriptions and go in brackets, lower case; "Warringah Freeway Upgrade" is a name and keeps its capitals
  if (rest) name += rest.split(/,\s*/).every((w) => /^[A-Z0-9][^A-Z]*$/.test(w)) ? ` (${rest.toLowerCase()})` : `: ${rest}`;

  // where it is
  const street = real(r.mainStreet), cross = real(r.crossStreet), second = real(r.secondLocation), q = one(r.locationQualifier), suburb = real(r.suburb);
  const on = street && !name.includes(street) ? street + (cross ? (q === 'between' && second ? ` between ${cross} and ${second}` : ` ${q && q !== '-' ? q : 'at'} ${cross}`) : '') : '';
  const place = [on, suburb].filter(Boolean).join(', ');

  // how much of the road it takes, now
  const lanes: any[] = r.impactedLanes ?? [], periods: any[] = p.periods ?? [], active = periods.length ? current(periods, now) : undefined, under = planned ? (start ?? 0) <= now && (!periods.length || !!active) : true;
  const shut = lanes.some((l) => l.extent === 'Closed') || one(active?.roadextent) === 'Closed', some = lanes.find((l) => l.extent === 'Lanes closed' || real(l.closedLanes));
  const dir = one(lanes[0]?.affectedDirection ?? active?.direction).toLowerCase();
  const taken = shut ? `Road closed${dir ? ', ' + dir : ''}` : some && real(some.closedLanes) && real(some.numberOfLanes) ? `${some.closedLanes} of ${some.numberOfLanes} ${dir} lanes ${some.extent === 'Lanes closed' ? 'closed' : 'affected'}`.replace(/\s+/g, ' ') : dir && lanes.length ? sentence(dir) + ' affected' : '';
  const text = plain(p.otherAdvice, 2000), closes = file === 'majorevent' && /road closure|roads? (will be )?closed|closed to traffic/i.test(text);
  const kind: CityEvent['kind'] = shut && under ? 'road-closure' : closes ? 'road-closure' : file === 'roadwork' ? 'construction' : 'traffic';
  // a ramp shut for the night shift is routine; a carriageway shut for it is worth a line in the feed
  let severity = planned ? (shut && under && !/\bramp\b/i.test(street) ? 1 : 0) : shut ? 2 : main === 'CRASH' || some?.extent === 'Lanes closed' || /BLACKED OUT|FLOODING|BUSHFIRE/.test(main) ? 1 : 0;
  if (p.isMajor) severity = Math.min(3, severity + 1);

  const hours = active && (start ?? 0) <= now ? shift(active, now) : undefined;
  const when = periods.length ? `${active ? 'Now: ' : 'Times: '}${span(active ?? periods[0])}${periods.length > 1 ? ` (${periods.length} periods a week)` : ''}` : '';
  const advice = [p.adviceA, p.adviceB, p.adviceC].map(one).filter(Boolean).join('; '), who = (p.attendingGroups ?? []).map(one).filter(Boolean).join(' and ');
  const line = (p.encodedPolylines ?? []).map((e: any) => decode(String(e.coords ?? ''))).sort((a: P[], b: P[]) => b.length - a.length)[0] as P[] | undefined;
  const link = (p.webLinks ?? []).map((w: any) => one(w.linkURL)).find((u: string) => /^https:\/\//.test(u));
  return {
    id: `livetraffic-hazards:${Math.round(+f.id)}`, kind, source: 'livetraffic-hazards', title: plain([shut && under ? `Road closed: ${name[0].toLowerCase() + name.slice(1)}` : name, place].filter(Boolean).join(', '), 140),
    detail: plain(hush([taken, when, advice, who && `${who} attending`, text].filter(Boolean).join('. ')), 300) || undefined,
    lat: +c[1].toFixed(5), lon: +c[0].toFixed(5), place: place || undefined, t: p.lastUpdated ?? p.created ?? now, start: hours ? hours[0] : start, end: hours ? hours[1] : p.hideEndDate ? undefined : end,
    severity: severity as 0 | 1 | 2 | 3, basis: planned ? 'scheduled' : 'observed', url: link ?? 'https://www.livetraffic.com/', expires: now + (file === 'roadwork' || file === 'majorevent' ? 45 : 12) * MIN,
    props: { category: LABEL[main] ?? sentence(main), state: under ? 'live' : undefined, speedLimit: p.speedLimit > 0 ? `${p.speedLimit} km/h` : undefined, road: street || undefined, path: line && line.length > 1 ? thin(line) : undefined, attribution: '© Transport for NSW (Live Traffic NSW), CC BY 4.0' },
  };
}

/**
 * Live Traffic NSW: what Transport for NSW's traffic centre knows about the roads. Crashes, breakdowns, hazards and signal
 * faults as they are reported; roadwork with its weekly timetable; the road changes that come with special events; roads cut
 * by fire or flood. The site's own files, which carry the Creative Commons licence in a rights block and change every 30 s.
 * Incidents are read every minute, roadwork and events every ten. A crash is shown as a crash, without its parties.
 */
let slowAt = 0;
export default defineAdapter({
  id: 'livetraffic-hazards', where: 'AU-NSW',
  intervalMs: 60e3,
  staleAfterMs: 6 * MIN,
  async poll(ctx) {
    const now = Date.now(); let newest = 0;
    const read = async (file: string) => {
      const d = await ctx.json(`${SITE}${file}.json`, { timeoutMs: 30000 }); if (!Array.isArray(d?.features)) throw new Error(`Live Traffic ${file}: no features`);
      newest = Math.max(newest, d.lastPublished ?? 0);
      return (d.features as any[]).map((f) => hazard(f, file, now)).filter((e): e is CityEvent => !!e);
    };
    // fire and flood are short lists of roads cut by either; they ride with the incidents
    const quick = (await Promise.all(['incident', 'fire', 'flood'].map(read))).flat();
    ctx.setEvents(quick.sort((a, b) => b.severity - a.severity || b.t - a.t).slice(0, 200), 'now');
    if (now - slowAt >= 10 * MIN) {
      const [work, events] = await Promise.all([read('roadwork'), read('majorevent')]);
      // roadwork under way first, then what starts soonest
      ctx.setEvents(work.sort((a, b) => +(b.props.state === 'live') - +(a.props.state === 'live') || (a.start ?? 0) - (b.start ?? 0)).slice(0, 200), 'roadwork');
      ctx.setEvents(events.sort((a, b) => (a.start ?? 0) - (b.start ?? 0)).slice(0, 80), 'events');
      slowAt = now;
    }
    if (newest && now - newest > 30 * MIN) throw new Error(`Live Traffic last published ${Math.round((now - newest) / MIN)} min ago`);
  },
});
