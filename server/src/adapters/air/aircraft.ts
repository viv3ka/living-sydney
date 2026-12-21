import { defineAdapter, distM, FT, HttpError, MPS_PER_KNOT, ts, type AdapterContext } from '../../core/adapter.ts';
import { BOUNDS, inBounds, type Entity } from '../../../../shared/model.ts';
import { AIRLINE, carrierFlight, isHeli, notAircraft, privateId, withhold, type Ac } from './_privacy.ts';
import { airlineName, route, warm } from './_routes.ts';
import { AIRPORT, classify, RunwayLog } from './_runways.ts';
import { CITY } from '../../../../shared/city.ts';

/** One circle for both providers, in their unit, nautical miles: centred on the map and reaching 25 past its corners, so traffic
 *  is picked up before it comes over the edge on any side. Both providers stop at 250. */
const MID = { lat: (BOUNDS.south + BOUNDS.north) / 2, lon: (BOUNDS.west + BOUNDS.east) / 2 };
export const REACH = { ...MID, nm: Math.min(250, Math.ceil((distM(MID.lat, MID.lon, BOUNDS.north, BOUNDS.east) / 1852 + 25) / 5) * 5) };
const AT = `${REACH.lat.toFixed(2)}/${REACH.lon.toFixed(2)}`;
const FI = `https://opendata.adsb.fi/api/v3/lat/${AT.replace('/', '/lon/')}/dist/${REACH.nm}`, LOL = `https://api.adsb.lol/v2/point/${AT}/${REACH.nm}`;
/** adsb.lol allows 500 requests a day from one address without a key (1,000 with a free one), counted from midnight UTC. The
 *  cities on one server share that allowance: ADSB_LOL_SHARED_BY says how many, and each asks that many times less often. On
 *  7 December 2026 two cities each asking every 175 s ran out at about 11 pm in Melbourne and showed no aircraft until 11 am. */
const LOL_EVERY = { keyless: 175e3, keyed: 90e3 };
export const lolEvery = (keyed: boolean, sharedBy?: string) => (keyed ? LOL_EVERY.keyed : LOL_EVERY.keyless) * Math.max(1, Math.round(+(sharedBy ?? 1)) || 1);
/** GPS height minus sea-level height around the city (geoid undulation, metres). */
const GEOID = CITY.geoidM ?? 0;

const st = { fiAfter: 0, fiFails: 0, lolAfter: 0, lolAt: 0, lolEvery: LOL_EVERY.keyless, fiError: undefined as unknown };
const log = new RunwayLog();
/** hex → last time adsb.fi (which carries owners and privacy flags) showed it may be published */
const cleared = new Map<string, number>();
const typeTitle = (s: string) => s.replace(/(?<![\w-])([A-Z])([A-Z]{2,})(?![\w-])/g, (_, a, b) => a + b.toLowerCase()).replace(/\b(Airbus A)-(\d)/, '$1$2');

async function snapshot(ctx: AdapterContext): Promise<{ list: Ac[]; now: number; via: 'adsb.fi' | 'adsb.lol' } | undefined> {
  const prefer = ctx.secret('AIRCRAFT_PROVIDER'), t = Date.now();
  if (prefer !== 'adsb.lol' && t >= st.fiAfter) {
    try {
      const d = await ctx.json<any>(FI, { timeoutMs: 8000 });
      st.fiFails = 0; st.fiError = undefined;
      return { list: d.aircraft ?? d.ac ?? [], now: ts(d.now) ?? t, via: 'adsb.fi' };
    } catch (e) {
      // errors count toward adsb.fi's limit, so step back well below one request a second
      st.fiError = e; st.fiFails++;
      st.fiAfter = t + Math.max(e instanceof HttpError ? e.retryAfterMs ?? 0 : 0, Math.min(20e3 * 2 ** st.fiFails, 600e3));
    }
  }
  if (t >= st.lolAfter) {
    const key = ctx.secret('ADSB_LOL_API_KEY');
    st.lolEvery = lolEvery(!!key, ctx.secret('ADSB_LOL_SHARED_BY')); st.lolAfter = t + st.lolEvery;
    const d = await ctx.json<any>(LOL, { timeoutMs: 25e3, headers: key ? { 'x-api-key': key } : {} });
    st.lolAt = Date.now();
    return { list: d.ac ?? d.aircraft ?? [], now: ts(d.now) ?? t, via: 'adsb.lol' };
  }
  // Between budgeted fallback polls there is nothing new to say; past that, admit the outage.
  if (t - st.lolAt < st.lolEvery + 25e3) return undefined;
  throw st.fiError ?? new Error('no aircraft provider available');
}

/** Aircraft around the city from community ADS-B receivers: adsb.fi, falling back to adsb.lol. */
export default defineAdapter({
  id: 'aircraft',
  intervalMs: 5000,
  staleAfterMs: 60e3,
  optional: ['AIRCRAFT_PROVIDER', 'ADSB_LOL_API_KEY', 'ADSB_LOL_SHARED_BY'],
  async poll(ctx) {
    const snap = await snapshot(ctx); if (!snap) return;
    const { list, now, via } = snap, t0 = Date.now();
    for (const [h, t] of cleared) if (t0 - t > 24 * 3600e3) cleared.delete(h);
    // regional pressure setting, from what crews have dialled in, turns pressure altitude into height near the ground
    const qnhs = list.map((a) => a.nav_qnh).filter((q): q is number => !!q && q > 940 && q < 1060 && Math.abs(q - 1013.25) > 0.3).sort((a, b) => a - b);
    const qnh = qnhs.length >= 5 ? qnhs[qnhs.length >> 1] : 1013.25;
    const out: Entity[] = [], calls: string[] = []; let withheld = 0;
    for (const a of list) {
      if (a.lat == null || a.lon == null || notAircraft(a)) continue;
      const ground = a.alt_baro === 'ground', age = a.seen_pos ?? 0;
      if (age > (ground ? 120 : 60)) continue;
      if (via === 'adsb.lol' ? withhold(a) || !(cleared.has(a.hex) || carrierFlight(a)) : withhold(a)) { withheld++; cleared.delete(a.hex); continue; }
      if (via === 'adsb.fi') cleared.set(a.hex, t0);
      const t = now - age * 1000, call = a.flight?.trim() || undefined, airline = call && AIRLINE.test(call) ? call : undefined;
      const alt = ground ? (distM(a.lat, a.lon, AIRPORT.lat, AIRPORT.lon) < 4000 ? AIRPORT.elevationM : undefined)
        : a.alt_geom != null ? Math.max(0, a.alt_geom * FT - GEOID)
        : typeof a.alt_baro === 'number' ? Math.max(0, a.alt_baro * FT + (qnh - 1013.25) * 8.23) : undefined;
      const vr = (a.geom_rate ?? a.baro_rate) != null ? (a.geom_rate ?? a.baro_rate)! * FT / 60 : undefined;
      const gs = a.gs != null ? a.gs * MPS_PER_KNOT : undefined, heading = a.track ?? a.true_heading;
      let rw: { op: 'arr' | 'dep'; rwy: string } | undefined;
      const heli = isHeli(a);
      if (!ground && !heli && alt != null && gs != null && a.track != null && vr != null && distM(a.lat, a.lon, AIRPORT.lat, AIRPORT.lon) < 20e3) {
        rw = classify({ lat: a.lat, lon: a.lon, alt, track: a.track, gs, vr });
        if (rw && airline) log.add(a.hex, rw.op, rw.rwy, t);
      }
      if (airline) calls.push(airline);
      const leg = airline ? route(airline, a.lat, a.lon, rw?.op) : undefined, name = airline && airlineName(airline);
      const typeName = a.desc ? typeTitle(a.desc) : undefined;
      out.push({
        id: 'aircraft:' + (airline ? a.hex : privateId(a.hex)), kind: heli ? 'helicopter' : 'aircraft', source: 'aircraft', basis: 'observed',
        // a registration used as a callsign identifies its owner, so private aircraft are described by type only
        label: airline ? (name ? `${name} ${AIRLINE.exec(airline)![2]}` : airline) : typeName ?? a.t ?? (heli ? 'Helicopter' : 'Private aircraft'),
        lat: a.lat, lon: a.lon, alt: alt == null ? undefined : Math.round(alt), heading: heading ?? undefined, speed: gs == null ? undefined : +gs.toFixed(1), t,
        expires: t0 + (via === 'adsb.fi' ? 60e3 : 200e3),
        props: {
          callsign: airline, type: a.t, typeName, category: a.category, onGround: ground || undefined, vr: vr == null ? undefined : +vr.toFixed(1),
          squawk: a.squawk, airline: name, from: leg?.from, to: leg?.to, routeBasis: leg ? 'scheduled' : undefined,
          runway: rw?.rwy, phase: rw ? (rw.op === 'arr' ? `Landing runway ${rw.rwy}` : `Departing runway ${rw.rwy}`) : undefined, via,
        },
      });
    }
    ctx.setEntities(out);
    const low = out.filter((e) => inBounds(e.lat, e.lon, 0.2) && (e.alt ?? 0) < 3000).sort((x, y) => distM(x.lat, x.lon, AIRPORT.lat, AIRPORT.lon) - distM(y.lat, y.lon, AIRPORT.lat, AIRPORT.lon));
    warm(ctx, [...low.map((e) => e.props.callsign as string | undefined).filter((c): c is string => !!c), ...calls]);
    const s = log.summary();
    if (s.last) ctx.env('runways', { airport: AIRPORT.icao, ...s, last: undefined }, s.last, 'estimated');
  },
});
