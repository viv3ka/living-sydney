/** The stations, stops and wharves of shared/movement/<id>/stations.json (workstream S) as the present hour uses them: found by
 *  place and by the names the vehicle feeds give, and read for what one vehicle usually sets down. Pure: nothing here reads a
 *  file or the clock; `hour.ts` loads the file. */
import type { Station, StationsFile } from '../../../shared/movement/shapes.ts';
import { toX, toZ } from '../../../shared/geo.ts';

export type DayKind = 'weekday' | 'saturday' | 'sunday';

/** What S's stations.json carries beyond the contract's Station (handoff-stations.md): the lines that call, the share of its
 *  people who reach the street, and the grounds it serves with how far. Read where present, never required. */
export type StationMore = Station & { lines?: string[]; streetShare?: number; venues?: { id: string; m: number }[] };

/** How far from a station's place a vehicle may stand and be at it, metres, by the vehicle's kind. Measured on the recorded
 *  hours (tools/movement/hour_replay.ts): Sydney's trains report their place at the platform within about 50 m of the
 *  station's place, Central's and the big interchanges' platforms spread further; a tram or bus stop is a point on the street. */
export const REACH: Record<string, number> = { suburban: 250, intercity: 250, metro: 250, lightrail: 80, tram: 40, bus: 80, ferry: 150 };
/** A bus stop group of several stops (an interchange's stands, both sides of a street) is a median place among stops that may lie
 *  200 m apart, and stations.json keeps no place for each: it is given this reach. */
export const GROUP_REACH = 200;
export const reachOf = (kind: string, p?: Place) => Math.max(REACH[kind] ?? 100, p && p.stops > 2 ? GROUP_REACH : 0);

/** A name as two feeds might spell it differently: lower case, without punctuation, "station" and "wharf" and the stop's
 *  number kept apart. */
export const nameKey = (s: string) => s.toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

export interface Place {
  station: Station;
  x: number; z: number;
  /** adapter id → names as nameKey gives them */
  names: Map<string, Set<string>>;
  adapters: Set<string>;
  modes: Set<string>;
  lines: Set<string>;
  /** how many of the feeds' stop ids it gathers */
  stops: number;
}

/** The stations of one city, indexed by place (a grid of 500 m cells) and by each feed's names. */
export class Stations {
  readonly byId = new Map<string, Place>();
  private grid = new Map<string, Place[]>();
  private byName = new Map<string, Place[]>();
  /** every feed's names together, for a name one feed gives that S wrote under another */
  private anyName = new Set<string>();
  /** every line any station lists, and `linesOf`'s answers by the vehicle's feed, label and line */
  private allLines = new Set<string>();
  private linesFor = new Map<string, ReadonlySet<string> | undefined>();
  constructor(readonly file: StationsFile) {
    for (const s of file.stations) {
      const p: Place = { station: s, x: toX(s.lon), z: toZ(s.lat), names: new Map(), adapters: new Set(), modes: new Set(s.modes), lines: new Set((s as StationMore).lines ?? []), stops: Math.max(0, ...s.feeds.map((f) => f.ids.length)) };
      for (const f of s.feeds) {
        p.adapters.add(f.adapter); const set = p.names.get(f.adapter) ?? new Set<string>(); p.names.set(f.adapter, set);
        for (const n of f.names) { const k = nameKey(n); set.add(k); this.anyName.add(k); const key = f.adapter + '|' + k, l = this.byName.get(key) ?? []; if (!l.includes(p)) l.push(p); this.byName.set(key, l); }
      }
      for (const l of p.lines) this.allLines.add(l);
      this.byId.set(s.id, p);
      const k = cellKey(p.x, p.z); (this.grid.get(k) ?? this.grid.set(k, []).get(k)!).push(p);
    }
  }
  /** The station a feed names, if its name is one S wrote for that feed; among several, the nearest to (x, z). */
  named(adapter: string, name: string | undefined, x: number, z: number): Place | undefined {
    if (!name) return undefined; const l = this.byName.get(adapter + '|' + nameKey(name)); if (!l?.length) return undefined;
    return l.length === 1 ? l[0] : l.reduce((a, b) => (Math.hypot(a.x - x, a.z - z) <= Math.hypot(b.x - x, b.z - z) ? a : b));
  }
  /** Whether any feed's names in stations.json carry this one. A light rail vehicle at a stop whose timetable parent is a
   *  railway station gives the station's name ("Town Hall Station"), which S wrote under the trains' feed. */
  namedAnywhere(name: string | undefined): boolean { return !!name && this.anyName.has(nameKey(name)); }
  /** The lines of stations.json a vehicle may be running on, as a station's `lines` name them; undefined where it is not matched
   *  by line (see BY_LINE).
   *  - a bus's or tram's route, light rail's and ferries' L1 and F3, Metro Trains Melbourne's line: its label, less "Route ";
   *  - Sydney's trains and Metro, labelled T1, BMT or M1 where a station names the line in full: the lines that are its line's
   *    full name (the feed's `line`: "Blue Mountains Line"), that name less its label ("M1 Metro North West & Bankstown Line"
   *    is listed as "Metro North West & Bankstown Line"), or that begin with its label ("T1 Western Line", "T1 North Shore Line":
   *    a T1 train runs through from one to the other). Where no station lists any, its line cannot be told (a recording keeps
   *    no `line`, and BMT begins no line) and it is not matched by line. */
  linesOf(f: { source: string; kind: string; label: string; line?: string }): ReadonlySet<string> | undefined {
    if (BY_LINE.has(f.kind) || BY_LINE_FEEDS.has(f.source)) { const l = f.label.replace(/^Route /, ''); return l ? new Set([l]) : undefined; }
    if (!BY_NAME_FEEDS.has(f.source) || !f.label) return undefined;
    const k = `${f.source}|${f.label}|${f.line ?? ''}`; if (this.linesFor.has(k)) return this.linesFor.get(k);
    const full = f.line?.trim(), less = full?.startsWith(f.label + ' ') ? full.slice(f.label.length + 1) : undefined;
    const out = new Set([...this.allLines].filter((l) => l === full || l === less || l.startsWith(f.label + ' ')));
    this.linesFor.set(k, out.size ? out : undefined); return this.linesFor.get(k);
  }
  /** The nearest station that this feed's vehicles of this kind serve, within its reach of (x, z); where the station names its
   *  lines and the vehicle's are given (`linesOf`), only a station on one of them. */
  near(adapter: string, kind: string, x: number, z: number, lines?: ReadonlySet<string>): { p: Place; d: number } | undefined {
    let best: Place | undefined, bd = Infinity;
    for (const p of this.around(x, z)) {
      if (!p.adapters.has(adapter) || !p.modes.has(kind) || !onLine(p, lines)) continue;
      const d = Math.hypot(p.x - x, p.z - z); if (d <= reachOf(kind, p) && d < bd) { bd = d; best = p; }
    }
    return best ? { p: best, d: bd } : undefined;
  }
  /** Stations this feed's vehicles of this kind serve within `reach` of the straight stretch from a to b, ordered along it,
   *  with how far along (0 to 1) each lies. A station within reach of a belongs to the stretch that ended there, not to this
   *  one; one just beyond b belongs to this one. */
  along(adapter: string, kind: string, ax: number, az: number, bx: number, bz: number, reach: number, lines?: ReadonlySet<string>): { p: Place; f: number }[] {
    const out: { p: Place; f: number }[] = [], dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz; if (!L2) return out;
    const seen = new Set<Place>(), steps = Math.max(1, Math.ceil(Math.sqrt(L2) / 400));
    for (let i = 0; i <= steps; i++) for (const p of this.around(ax + (dx * i) / steps, az + (dz * i) / steps)) {
      if (seen.has(p) || !p.adapters.has(adapter) || !p.modes.has(kind) || !onLine(p, lines)) continue; seen.add(p);
      const f = Math.min(1, Math.max(0, ((p.x - ax) * dx + (p.z - az) * dz) / L2));
      if (Math.hypot(ax + dx * f - p.x, az + dz * f - p.z) <= reach && Math.hypot(p.x - ax, p.z - az) > reach) out.push({ p, f });
    }
    return out.sort((a, b) => a.f - b.f);
  }
  private *around(x: number, z: number) {
    const i = Math.floor(x / CELL), j = Math.floor(z / CELL);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const l = this.grid.get(`${i + a},${j + b}`); if (l) yield* l; }
  }
}
const CELL = 500;
/** Lines are matched for the vehicles whose label is the line as stations.json names it: a bus's or tram's route, light rail's
 *  and ferries' L1 and F3, Metro Trains Melbourne's line ("Frankston"); and for Sydney's trains and Metro, whose label is the
 *  line's short name, by the line's full name (`Stations.linesOf`). V/Line's trains are labelled by their run ("Traralgon")
 *  where the station names the corridor ("Eastern"); they are not matched by line. */
const BY_LINE = new Set(['bus', 'tram', 'lightrail', 'ferry']), BY_LINE_FEEDS = new Set(['tv-gtfsr-metro-train']), BY_NAME_FEEDS = new Set(['tfnsw-trains', 'tfnsw-metro']);
/** A station that lists no lines takes any vehicle. */
const onLine = (p: Place, lines?: ReadonlySet<string>) => !lines || !p.lines.size || [...lines].some((l) => p.lines.has(l));
const cellKey = (x: number, z: number) => `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`;

/** What one vehicle usually sets down at a station in this hour of this kind of day (`perService`, S's estimate), or null where
 *  the table has none. */
export function perService(s: Station, day: DayKind, hour: number): number | null {
  const v = s.perService?.[day]?.[hour]; return typeof v === 'number' && v > 0 ? v : null;
}

/** How many vehicles usually call in the hour: the hour's alightings over what one sets down. Null where either is missing.
 *  Used only to check the arrivals found against the timetable's shape (tools/movement/hour_replay.ts). */
export function servicesIn(s: Station, day: DayKind, hour: number): number | null {
  const a = s.alight?.[day]?.[hour], p = perService(s, day, hour); return typeof a === 'number' && p ? a / p : null;
}
