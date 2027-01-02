import { createHash, randomBytes } from 'node:crypto';
import { MPS_PER_KNOT, type AdapterContext } from '../../core/adapter.ts';
import type { Entity } from '../../../../shared/model.ts';
import { CITY } from '../../../../shared/city.ts';
import { lying, middle, resting, type Reach } from './_berths.ts';
import { rigOf, ships, validImo } from './_ships.ts';
import { toLat, toLon, toX, toZ } from '../../../../shared/geo.ts';

/** Harbour, bays and the approaches (shared/cities/<id>.json `ocean.ships`): [south, west, north, east].
 *  Boston's was [42.0, -71.15, 42.68, -70.2]. A city that names no ocean has none, and its AIS feeds stop before they ask. */
const B = CITY.ocean?.ships;
export const SEA = (B ? [B.south, B.west, B.north, B.east] : [NaN, NaN, NaN, NaN]) as readonly [number, number, number, number];

export interface Static { name?: string; type?: number; length?: number; beam?: number; dest?: string; call?: string; imo?: number; draught?: number; t?: number; /** metres from the antenna to the bow, stern and sides */ bow?: number; stern?: number; port?: number; starboard?: number }
export interface Fix { mmsi: string; lat: number; lon: number; sog?: number; cog?: number; hdg?: number; nav?: number; t: number }

const NAV: Record<number, string> = {
  0: 'Under way', 1: 'At anchor', 2: 'Not under command', 3: 'Restricted maneuverability', 4: 'Constrained by draft', 5: 'Moored',
  6: 'Aground', 7: 'Fishing', 8: 'Under sail', 11: 'Towing astern', 12: 'Pushing ahead or towing alongside', 14: 'Distress beacon active',
};
/** Container lines' own names (Maersk's ex-Hamburg Süd ships put Maersk last). Hapag-Lloyd's "[city] Express" is safe only on a
 *  big cargo ship: ferries are called Express too. */
const BOXES = /^(MSC|MAERSK|COSCO|EVER |OOCL|CMA CGM|ZIM|ONE |YM |YANG MING|HAPAG|APL |ANL |CNC |HMM|HYUNDAI |KOTA |WAN HAI)| MAERSK$/;

/** NSW Police Marine Area Command boats broadcast their designation (WP41, WP 26) as their name, whatever type they report. */
const WATER_POLICE = /^WP ?\d{1,3}$/i;
/** Warships by name, whatever type they report (often none, or "unknown"): a navy's prefix (HMAS, NUSHIP for one not yet
 *  commissioned, HMNZS, USS, JS…) or the words its master may put instead ("WARSHIP CANBERRA", "AUSTRALIAN WARSHIP", "US WARSHIP 65"). */
const NAVY = /^(HMAS|NUSHIP|HMNZS|HMS|HMCS|USS|USNS|JS|ROKS|KRI|RSS) |\bWARSHIP\b/;

/** Ship-and-cargo type (ITU-R M.1371) to the renderer's classes. */
export function shipClass(s: Static): { class: string; kindName: string } {
  const t = s.type ?? 0, len = s.length ?? 0, n = s.name ?? '';
  if (WATER_POLICE.test(n.trim())) return { class: 'police', kindName: 'Water Police' };
  if (NAVY.test(n.trim().toUpperCase())) return { class: 'navy', kindName: 'Warship' };
  if (t === 30) return { class: 'fishing', kindName: 'Fishing vessel' };
  if (t === 31 || t === 32) return { class: 'tug', kindName: 'Towing vessel' };
  if (t === 33) return { class: 'other', kindName: 'Dredger' };
  if (t === 34) return { class: 'other', kindName: 'Dive vessel' };
  if (t === 35) return { class: 'navy', kindName: 'Naval vessel' };
  if (t === 36) return { class: 'sailing', kindName: 'Sailing vessel' };
  if (t === 37) return { class: 'pleasure', kindName: 'Pleasure craft' };
  if (t >= 40 && t <= 49) return { class: 'ferry', kindName: 'High-speed craft' };
  if (t === 50) return { class: 'pilot', kindName: 'Pilot boat' };
  if (t === 51) return { class: 'other', kindName: 'Search and rescue vessel' };
  if (t === 52) return { class: 'tug', kindName: 'Tug' };
  if (t === 55) return { class: 'other', kindName: 'Law enforcement vessel' };
  if (t === 58) return { class: 'other', kindName: 'Medical transport' };
  if (t >= 60 && t <= 69) return len >= 150 ? { class: 'cruise', kindName: 'Cruise ship' } : { class: 'passenger', kindName: 'Passenger vessel' };
  if (t >= 70 && t <= 79) return len >= 130 && (BOXES.test(n) || (len >= 200 && / EXPRESS$/.test(n))) ? { class: 'container', kindName: 'Container ship' } : { class: 'cargo', kindName: 'Cargo ship' };
  if (t >= 80 && t <= 89) return { class: 'tanker', kindName: 'Tanker' };
  return { class: /^(R\/?V|RV) /.test(n) ? 'research' : 'other', kindName: t >= 90 ? 'Vessel' : 'Vessel (type not reported)' };
}

/** The length to believe. A crew keys in its own boat's size, and some drop the decimal point: a yacht of 14.9 m says 149.
 *  A valid IMO number vouches for a ship's size, and so do a naval, cargo or tanker type. Any other vessel is doubted when it claims
 *  60 m and gives no beam, or is too slender for its beam. It is taken for a tenth of its claim if that makes a small boat, else its length is unknown. */
export function saneLength(s: Static): number | undefined {
  const L = s.length, B = s.beam, t = s.type ?? 0;
  if (!L || L < 24 || validImo(s.imo) || (t >= 70 && t <= 89) || shipClass(s).class === 'navy') return L;
  if (B ? L / B <= (t === 36 || t === 37 ? 8 : 12) : L < 60) return L;
  const m = L / 10;
  return m >= 4 && m < 24 && (!B || m / B >= 1.3) ? m : undefined;
}

/** Where the antenna stands in a hull `length` and `beam` metres: as broadcast, scaled to the length believed (saneLength()), or
 *  amidships when the crew gave only its size (AIS then leaves the bow and the port side 0) or nothing. */
export function reach(s: Static, length = 12, beam = length >= 24 ? length / 6 : length / 3): Reach {
  const L = (s.bow ?? 0) + (s.stern ?? 0), B = (s.port ?? 0) + (s.starboard ?? 0), known = !!L && !!B && !(!s.bow && !s.port);
  return known ? { bow: ((s.bow ?? 0) * length) / L, stern: ((s.stern ?? 0) * length) / L, port: ((s.port ?? 0) * beam) / B, starboard: ((s.starboard ?? 0) * beam) / B } : { bow: length / 2, stern: length / 2, port: beam / 2, starboard: beam / 2 };
}

/** Position + static → entity. Small private boats are shown, but neither named nor numbered. */
export class Fleet {
  private salt: string;
  readonly statics: Map<string, Static>;
  private dirty = false; private saved = Date.now();
  constructor(private source: string, private ctx: AdapterContext) {
    this.salt = ctx.cacheGet<string>('salt') ?? randomBytes(12).toString('hex');
    ctx.cacheSet('salt', this.salt);
    this.statics = new Map(ctx.cacheGet<[string, Static][]>('static') ?? []);
  }
  learn(mmsi: string, s: Static) {
    const old = this.statics.get(mmsi) ?? {}, next: Static = { ...old, t: Date.now() };
    for (const [k, v] of Object.entries(s)) if (v !== undefined && v !== '' && v !== 0) (next as any)[k] = v;
    this.statics.delete(mmsi); this.statics.set(mmsi, next); this.dirty = true;
    if (this.statics.size > 3000) this.statics.delete(this.statics.keys().next().value!);
  }
  save(force = false) {
    if (!this.dirty || (!force && Date.now() - this.saved < 120e3)) return;
    this.ctx.cacheSet('static', [...this.statics], 30 * 864e5); this.dirty = false; this.saved = Date.now();
  }
  entity(f: Fix): Entity | undefined {
    if (!/^[2-7]\d{8}$/.test(f.mmsi)) return; // ships only: no shore stations, aids, SAR aircraft or beacons
    const [s, w, n, e] = SEA;
    if (!(f.lat >= s && f.lat <= n && f.lon >= w && f.lon <= e)) return;
    const said = this.statics.get(f.mmsi) ?? {}, st: Static = { ...said, length: saneLength(said) }, c = shipClass(st);
    const priv = c.class !== 'police' && (c.class === 'pleasure' || c.class === 'sailing' || !st.type) && !((st.length ?? 0) >= 24);
    const still = f.nav === 1 || f.nav === 5 || (f.sog ?? 0) < 0.3, knots = f.sog != null && f.sog < 102 ? f.sog : undefined;
    const under = (knots ?? 0) > (resting(f.mmsi, f) ? 1.5 : 0.5);
    let hdg = f.hdg != null && f.hdg < 360 ? f.hdg : f.cog != null && f.cog < 360 && under ? f.cog : undefined, { lat, lon } = f, lies: string | undefined;
    // the fix is the antenna's, which on a big ship may be far from its middle; one lying still without a heading is turned as it must lie
    const r = reach(st, st.length, st.beam);
    if (hdg != null) { if (st.length) { const [x, z] = middle(toX(lon), toZ(lat), hdg, r); lat = toLat(z); lon = toLon(x); } }
    else if (still || !under) {
      const w = this.ctx.getEnv?.('weather')?.value as { windDir?: number; windMps?: number } | undefined, l = lying(f.mmsi, f, r, { from: w?.windDir, mps: w?.windMps });
      if (l) { hdg = l.heading; lat = l.lat; lon = l.lon; lies = l.how; }
    }
    const q = priv ? undefined : ships.ask(st.imo, f.mmsi, st.name);
    return {
      id: `${this.source}:${createHash('sha1').update(this.salt + f.mmsi).digest('hex').slice(0, 12)}`,
      kind: 'vessel', source: this.source, basis: 'observed', label: priv || !st.name ? c.kindName : nice(st.name),
      lat, lon, heading: hdg, speed: knots == null ? undefined : knots * MPS_PER_KNOT, t: f.t,
      expires: f.t + (still ? 60 : 12) * 60e3,
      props: {
        class: c.class, type: c.kindName, status: f.nav != null ? NAV[f.nav] : undefined, length: st.length, beam: st.beam, /* its heading is worked out, not reported */ lies,
        ...(priv ? {} : { mmsi: f.mmsi, imo: st.imo, call: st.call, dest: st.dest ? nice(st.dest) : undefined, draft: st.draught, wikidata: q, rig: c.class === 'sailing' && q ? rigOf(ships.get(q)) : undefined }),
      },
    };
  }
}
/** AIS text is upper case, @-padded and free-form. */
export const clean = (s: unknown) => String(s ?? '').replace(/@+.*$/, '').replace(/[^\x20-\x7e]/g, '').replace(/\s+/g, ' ').trim() || undefined;
export const nice = (s: string) => s.toLowerCase().replace(/(^|[\s.(/>-])([a-z])/g, (_, a, b) => a + b.toUpperCase()).replace(/\b(Msc|Cma|Cgm|Hmas|Nuship|Hmnzs|Hms|Hmcs|Uss|Usns|Uscgc|Js|Roks|Kri|Rss|Rv|Ii|Iii|Iv|Us)\b/g, (x) => x.toUpperCase()).replace(/^Wp(?= ?\d)/, 'WP').replace(/^(Sv|Mv|Stv|Ssv)(?= )/, (x) => x.toUpperCase());

/** Boats the transit feed already draws (MBTA ferries report their own position, route and destination), by name.
 *  An AIS feed skips them, so a ferry is one boat on the water and not two. */
const transitBoats = new Map<string, { feed: string; until: number }>();
export const boatKey = (s: unknown) => String(s ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');
/** The boats a transit feed draws now, and until when they stay if it falls silent. One it has dropped (a ferry at its wharf between
 *  services) is given back to AIS at once, or it would be on neither. */
export function transitDraws(feed: string, names: unknown[], until: number) {
  for (const [k, b] of transitBoats) if (b.feed === feed) transitBoats.delete(k);
  for (const n of names) { const k = boatKey(n); if (k) transitBoats.set(k, { feed, until }); }
}
export const isTransitBoat = (name: unknown, now = Date.now()) => (transitBoats.get(boatKey(name))?.until ?? 0) > now;

/** Which vessels each feed saw last, so two feeds never draw the same ship twice. */
export const seen = new Map<string, { source: string; t: number }>();
export function claim(mmsi: string, source: string, t: number): boolean {
  const o = seen.get(mmsi);
  if (o && o.source !== source && t < o.t + 180e3) return false;
  seen.set(mmsi, { source, t });
  if (seen.size > 5000) seen.delete(seen.keys().next().value!);
  return true;
}
