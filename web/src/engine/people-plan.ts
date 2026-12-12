/** People on foot and on wheels, the part of the drawing that needs no graphics card (docs/ACTIVE_TRAVEL_PLAN.md, "The design",
 *  part 4): how many people a link carries now, and the slots the figures are drawn in.
 *
 *  A figure has no memory. Each link carries, for each mode and direction, one or more **streams**: a lattice of places a
 *  `gap` apart that slides along the link at the stream's speed, as the cars' cells slide along a road (ground.ts). Lattice
 *  place k holds a person when a hash of k falls under the stream's density, judged at the moment k came onto the link, so a
 *  person once on a link stays on it to the end, and the same person stands at the same spot for every visitor. The lattice
 *  repeats exactly after an hour (its gap is the hour's travel over a whole number of places), so the clock may wrap at the
 *  hour without anyone jumping. The graphics card does the rest (people.ts): it finds which lattice places lie on each slot's
 *  stretch of link now, places them, and draws them. The processor works only when a tile loads or the flow changes.
 *
 *  Nothing here is observed. The figures are simulated; their number follows the link's week (the p tile's w and r), its class
 *  (movement.json, or a default by kind until the model writes one), and the reading `movement` where there is one. */
import { BASES, people as perDay, type Basis, type PLink, type PTile, type PathKind, type Week } from '../../../shared/movement/ptile.ts';
import type { Field, Fit, MovementClass, MovementFile, MovementReading, MovementSource, Mode, ScooterBasis, SourceFit, WeatherRow } from '../../../shared/movement/shapes.ts';
import { ratioOf, trustOf } from '../../../shared/movement/shapes.ts';
import type { Parameters } from '../../../shared/movement/parameters.ts';

export type DayKind = 'weekday' | 'saturday' | 'sunday';

// ---------------------------------------------------------------------------------------------- decisions that are Viveka's
/** Decision 3: beyond the distance at which a person is a pixel or two, one mark for several people (GROUPS, each the number of
 *  people a mark stands for at 1, 2 and 4 times that distance). `false` lets people thin out and vanish with distance instead. */
export const GROUP = true;
export const GROUPS = [1, 4, 16] as const;
/** Decision 4: "Children at the bell is good." A walking class's `children` share at each hour of a school day, and until the
 *  model gives one, walkers near a school when the bell goes; none on a day the reading says school is out. `false` draws no child. */
export const CHILDREN = true;
/** Decision 5: "Scooters wherever we have the data or can guess; say which on tap." A riding class's `scooter` share, with its
 *  `scooterBasis` said in the panel. `false` draws every rider on a bicycle. */
export const SCOOTERS = true;
/** Decision 11: where no count has checked a link, the panel gives a word (busy, steady, quiet) and no number. `true` gives the
 *  number with its range everywhere. */
export const NUMBERS_EVERYWHERE = false;
/** Viveka, 12 December 2026: "Children under 5 should be in all the places children go." An under-five is drawn only with an
 *  adult walker (in a pram, carried, or walking beside), at YOUNG's share by hour and place. `false` draws none. */
export const YOUNG = true;

// -------------------------------------------------------------------------------------------------------- under-fives
/** Under-fives' share of the people on foot, per cent, at each hour, outside the central city: VISTA (the Victorian Integrated
 *  Survey of Travel and Activity, 2012-20 and 2022-25; Department of Transport and Planning, CC BY 4.0), each walking leg's
 *  minutes by the hour they fall in, weighted, for legs that neither start nor end in the City of Melbourne, the three hours
 *  about each smoothed 1:2:1 (tools: the hand-over's "Under-fives"). Weekend days take the weekend's. Sydney takes Melbourne's:
 *  the census counts as many under-fives in each state (2021: New South Wales 5.80% of its people, Victoria 5.78%). */
export const YOUNG_SHARE: Record<'weekday' | 'weekend', number[]> = {
  weekday: [0, 0, 0, 0, 0, 0.16, 0.53, 1.39, 3.85, 6.48, 7.1, 6.56, 5.29, 4.52, 4.75, 4.9, 4.77, 4.03, 3.4, 2.57, 1.46, 1.45, 1.34, 0.45],
  weekend: [0, 0, 0, 0, 0, 0, 0.27, 1.16, 2.17, 3.73, 5.37, 6.12, 6.71, 6.61, 5.7, 5.33, 5.08, 4.17, 3.56, 2.57, 1.41, 1.62, 1.8, 0.76],
};
/** The central city's share against the rest (VISTA, legs to or from the City of Melbourne): on a weekday 0.29 at the peaks
 *  (7 to 10 am and 4 to 7 pm) and 0.45 between, on a weekend 0.79. A link is central within 1.5 km of the city's middle (the
 *  map's origin), and not from 3 km, with a blend between. */
export const YOUNG_CENTRE = { peak: 0.29, offPeak: 0.45, weekend: 0.79, inner: 1500, outer: 3000 } as const;
/** Where people walk for recreation (a class whose weather row is recreation, a park's path, a path walked for its own
 *  sake), against all walking (VISTA, legs to outdoor and recreational places from 7 am to 7 pm): 1.57 on a weekday, 0.80
 *  on a weekend, when more people walk there without children. */
export const YOUNG_PARK = { weekday: 1.57, weekend: 0.8 } as const;
/** How an under-five goes with their adult, as shares that add to one: the census gives as many children at each age from
 *  nought to four; R's judgement is that a baby in its first year goes in a pram (seven in ten) or carried, a one-year-old in a
 *  pram (six in ten), carried or walking, and a child of two to four walking (six in ten), in a pram or now and then carried.
 *  The shader (people-gl.ts `lattice`) cuts at these. */
export const YOUNG_FORMS = { pram: 0.47, carried: 0.13, walking: 0.4 } as const;

// --------------------------------------------------------------------------------------------------------------- rhythms
/** How a link's people are spread over the week: a class of movement.json, or a default by kind (`own` false). */
export interface Rhythm {
  key: string; mode: Mode;
  weekday: number[]; saturday: number[]; sunday: number[];
  level: { saturday: number; sunday: number };
  tidal: number[]; daylight: number; weather: WeatherRow;
  /** a riding class's share of riders on scooters, 0 to 1, and how it is known (null: not said) */
  scooter: number; scooterBasis: ScooterBasis | null;
  /** a walking class's share of children at each hour of a school day; null where the class gives none */
  children: number[] | null;
  /** the share of walkers who run: no source gives it, so it is this workstream's assumption (see the hand-over) */
  runners: number;
  own: boolean;
}

const mid = (v: unknown, d: number) => (Array.isArray(v) ? (v[0] + v[1]) / 2 : typeof v === 'number' ? v : d);
const blend = (a: number[], b: number[]) => a.map((x, i) => (x + b[i]) / 2);
/** commuting: toward the centre in the morning, away in the evening (the tide's sign is the link's own business) */
const COMMUTE_TIDE = Array.from({ length: 24 }, (_, h) => (h >= 6 && h < 10 ? 1 : h >= 16 && h < 19 ? -1 : 0));
const FLAT = new Array(24).fill(0);
/** The share of walkers running, by the weather row of their class: assumed, R's (no source in the reports gives one). */
const RUNNERS: Record<WeatherRow, number> = { commute: 0.03, utility: 0.02, recreation: 0.12 };

/** The defaults by kind of link until movement.json gives classes: the research report's rhythms (parameters.json `rhythms`,
 *  built from Melbourne's sensors) and its ratios of a weekend day to a weekday. A footpath beside a street takes half the
 *  commuter's day and half the shops'; a mall the shops'; a path in a park or on the foreshore recreation's; riding on the
 *  carriageway and on cycleways the commuter's, at the commuter cyclist's weekend ratio. */
export function defaultRhythms(P: Parameters): Record<'street' | 'mall' | 'park' | 'rideCommute' | 'rideRecreation', Rhythm> {
  const R = P.rhythms, W = P.week.weekendOverWeekday, v = (p: { value: number[] | null; fallback?: unknown }) => (p.value ?? (p.fallback as number[]));
  const cw = v(R.commuter.weekday), ce = v(R.commuter.weekend), rw = v(R.retail.weekday), re = v(R.retail.weekend), xw = v(R.recreation.weekday), xe = v(R.recreation.weekend);
  const lv = (k: keyof typeof W, d: number) => { const x = mid(W[k].value ?? W[k].fallback, d); return { saturday: x, sunday: x }; };
  const make = (key: string, mode: Mode, wd: number[], we: number[], level: { saturday: number; sunday: number }, tidal: number[], weather: WeatherRow): Rhythm =>
    ({ key, mode, weekday: wd, saturday: we, sunday: we, level, tidal, daylight: 0, weather, scooter: 0, scooterBasis: null, children: null, runners: RUNNERS[weather], own: false });
  const street = lv('commuterStreet', 0.2), retail = lv('retail', 1.1);
  return {
    street: make('default-street', 'walk', blend(cw, rw), blend(ce, re), { saturday: (street.saturday + retail.saturday) / 2, sunday: (street.sunday + retail.sunday) / 2 }, COMMUTE_TIDE.map((x) => x * 0.5), 'utility'),
    mall: make('default-mall', 'walk', rw, re, retail, FLAT, 'utility'),
    park: make('default-park', 'walk', xw, xe, lv('recreationalPath', 1.75), FLAT, 'recreation'),
    rideCommute: make('default-ride-commute', 'ride', cw, ce, lv('commuterCycle', 0.6), COMMUTE_TIDE, 'commute'),
    rideRecreation: make('default-ride-recreation', 'ride', xw, xe, lv('recreationalPath', 1.75), FLAT, 'recreation'),
  };
}

/** A class of movement.json as a rhythm. */
export function classRhythm(c: MovementClass): Rhythm {
  return { key: c.key, mode: c.mode, weekday: c.weekday, saturday: c.saturday, sunday: c.sunday, level: c.level, tidal: c.tidal, daylight: c.daylight, weather: c.weather, scooter: SCOOTERS ? c.scooter ?? 0 : 0, scooterBasis: c.scooterBasis ?? null,
    children: c.mode === 'walk' && Array.isArray(c.children) && c.children.length === 24 ? c.children : null, runners: RUNNERS[c.weather] ?? 0.03, own: true };
}

/** The rhythm a link's week follows: its class in movement.json, or the default for its kind. */
export function rhythmOf(week: Week | undefined, kind: PathKind, mode: Mode, movement: MovementFile | null, D: ReturnType<typeof defaultRhythms>): Rhythm {
  const c = week && week.class && movement ? movement.classes[week.class] : null;
  if (c && c.mode === mode) return classRhythm(c);
  if (mode === 'ride') return kind === 'path' || kind === 'track' || kind === 'shared' ? D.rideRecreation : D.rideCommute;
  return kind === 'mall' ? D.mall : kind === 'path' || kind === 'track' || kind === 'shared' ? D.park : D.street;
}

const wrap24 = (i: number) => ((i % 24) + 24) % 24;
/** A day's 24 values read at a fractional hour, each value standing for its hour's middle. */
export function at24(v: number[], hour: number): number { const u = hour - 0.5, i = Math.floor(u), f = u - i, a = v[wrap24(i)], b = v[wrap24(i + 1)]; return a + (b - a) * f; }
/** The share of an average weekday's people passing in an hour, at this moment of this kind of day (its level included). */
export function rate(r: Rhythm, day: DayKind, hour: number): number { return at24(day === 'weekday' ? r.weekday : day === 'saturday' ? r.saturday : r.sunday, hour) * (day === 'weekday' ? 1 : r.level[day]); }
/** The share heading along the link's own direction now, from its tide (the share between 6 and 10 am on a weekday, 0 to 255)
 *  and how far the tide applies at this hour (the class's `tidal`); weekends keep a third of it. */
export function forward(tide: number, r: Rhythm, day: DayKind, hour: number): number {
  return Math.min(0.98, Math.max(0.02, 0.5 + (tide / 255 - 0.5) * at24(r.tidal, hour) * (day === 'weekday' ? 1 : 0.3)));
}
/** A rhythm that follows daylight (`daylight` 0 to 1) is read at the clock hour moved so that sunrise and sunset fall where
 *  they do in an average day (6.5 and 18.5). */
export function sunHour(hour: number, r: Rhythm, sun: [number, number] | undefined): number {
  if (!sun || !r.daylight) return hour; const [a, b] = sun, day = b - a; if (!(day > 2 && day < 22)) return hour;
  const w = hour >= a && hour <= b ? 6.5 + ((hour - a) / day) * 12 : hour > b ? 18.5 + ((hour - b) / (24 - day)) * 12 : 18.5 + ((hour + 24 - b) / (24 - day)) * 12;
  return hour + (((w % 24) - hour + 36) % 24 - 12) * r.daylight;
}

/** The multiplier the reading gives a mode's row now (1 with no reading, as the contract asks). */
export function multiplier(reading: Partial<MovementReading> | null, mode: Mode, row: WeatherRow): number {
  const m = reading?.[mode]?.[row]; return typeof m === 'number' && m >= 0 ? m : 1;
}
/** A field decoded once: ratio and trust bytes over a grid. */
export interface FieldGrid { x0: number; z0: number; cell: number; w: number; h: number; ratio: Uint8Array; trust: Uint8Array }
const b64 = (s: string) => { const bin = typeof atob === 'function' ? atob(s) : Buffer.from(s, 'base64').toString('binary'), out = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i); return out; };
export function decodeField(f: Field | undefined): FieldGrid | null {
  if (!f || !(f.w > 0) || !(f.h > 0) || !(f.cell > 0)) return null;
  const ratio = b64(f.ratio), trust = b64(f.trust); if (ratio.length !== f.w * f.h || trust.length !== f.w * f.h) return null;
  return { x0: f.x0, z0: f.z0, cell: f.cell, w: f.w, h: f.h, ratio, trust };
}
/** The field's ratio at a place, believed as far as its trust (ratio^trust): one outside the grid, where it claims nothing. */
export function fieldAt(g: FieldGrid | null, x: number, z: number): number {
  if (!g) return 1; const i = Math.floor((x - g.x0) / g.cell), j = Math.floor((z - g.z0) / g.cell); if (i < 0 || j < 0 || i >= g.w || j >= g.h) return 1;
  const k = j * g.w + i; return ratioOf(g.ratio[k]) ** trustOf(g.trust[k]);
}

/** People an hour passing a link now, both directions, for one mode. */
export function flowNow(week: Week | undefined, r: Rhythm, day: DayKind, hour: number, mult = 1, field = 1): number {
  if (!week || !week.volume) return 0; return perDay(week.volume) * rate(r, day, hour) * mult * field;
}

// ----------------------------------------------------------------------------------------------------------------- words
/** People an hour at which a link is called busy or steady: walking and riding apart, since a cycleway carrying a hundred an
 *  hour is busy and a footpath carrying a hundred is not. This workstream's choice, for decision 11 to settle. */
export const WORDS: Record<Mode, [number, number]> = { walk: [600, 60], ride: [150, 20] };
export const word = (q: number, mode: Mode) => (q >= WORDS[mode][0] ? 'busy' : q >= WORDS[mode][1] ? 'steady' : 'quiet');
/** A range a factor of two wide about an estimate, each end rounded to two figures. */
export function range(q: number): [number, number] { const r = (x: number) => { if (x < 10) return Math.max(0, Math.round(x)); const p = 10 ** (Math.floor(Math.log10(x)) - 1); return Math.round(x / p) * p; }; return [r(q / Math.SQRT2), r(q * Math.SQRT2)]; }

// ---------------------------------------------------------------------------------------------------------- the slots
/** What a figure is, as the shader reads it (the whole part of `sc.z`; the fraction is the share of children or scooters). A rider
 *  pushing walks a bicycle along a link the bake marks with bit 7 ("riders walk their bicycles here"): a rider to the riding
 *  layer and the riders' figures (over 1.5), on foot beside the bicycle to the figure shader (over 2.5). */
export const KIND = { walker: 0, runner: 1, rider: 2, pushing: 3 } as const;
/** Widths a link of each kind is taken to have where nobody mapped one, metres: this workstream's. */
export const WIDTH: Record<PathKind, number> = { footpath: 1.8, path: 2, shared: 2.5, cycleway: 2, lane: 1.5, street: 3, mall: 10, steps: 2, crossing: 3, track: 1.2 };
/** A tile with no week for a mode (the bake writes one for every link, so this is only for a tile made before): people an
 *  average weekday, both ways, by kind. This workstream's, and marked representative like the bake's defaults. */
export const NO_WEEK: Record<Mode, Partial<Record<PathKind, number>>> = {
  walk: { footpath: 300, path: 200, shared: 400, mall: 8000, crossing: 300, steps: 200, track: 60 },
  ride: { shared: 150, cycleway: 150, lane: 100, street: 30, path: 40, track: 20 },
};
/** How many people a slot is sized for at the busiest hour of the week, against what it holds: the room left for weather, the
 *  field and pulses, the more beside a station. */
const HEADROOM = 1.6, STATION_HEADROOM = 3.5;
/** The smallest gap between lattice places, metres, by kind of figure. */
export const MIN_GAP = [1.6, 3, 6, 3];
/** byte 6's mark for a stop (a tram's or a bus's), and how many smallest gaps apart the places on its way out are */
const STOP = 2, STOP_SPACING = 2;
/** Metres: the furthest left of a link's line riders off the road keep (a quarter of 6 m) */
const RIDE_LAT = 1.5;
/** Where across a link a stream's people keep: `lat` metres to their left of its middle, spread evenly over `spread` metres
 *  about that. Walkers keep to the left of the middle by a quarter of the width (on a mall, a crossing or anything 6 m wide
 *  or more, nearer the middle and over more of it); riders in traffic on the line itself (the bake lays a riding link along
 *  the carriageway's left edge), or a little left of it where the link is two-way; riders off the road a quarter of the width
 *  left of the line, but no further than on a link 6 m wide (RIDE_LAT), since a path across a plaza takes the plaza's room. */
export function band(kind: PathKind, width: number, mode: Mode, oneway: boolean): { lat: number; spread: number } {
  if (mode === 'ride') return kind === 'street' || kind === 'lane' ? { lat: oneway ? 0 : 1, spread: 0.5 } : { lat: Math.min(width * 0.25, RIDE_LAT), spread: Math.min(0.5, width * 0.2) };
  return kind === 'mall' || kind === 'crossing' || width >= 6 ? { lat: width * 0.12, spread: width * 0.7 } : { lat: width * 0.25, spread: width * 0.4 };
}
/** A link-direction expected to hold this many people at its busiest gets two walking (or riding) speeds, so that people pass. */
const BUSY = 2.5;

/** Walking speed on a slope, against the flat: Tobler's function rescaled so that the flat is one (parameters.json walkSlope). */
export const tobler = (grade: number, k = 3.5, off = 0.05) => Math.exp(-k * (Math.abs(grade / 100 + off) - off));
/** Riding speed in km/h on a grade from the report's table (parameters.json speed.ride.slope), linearly between its points. */
export function rideKmh(grade: number, t: { grade: number[]; kmh: number[] }): number {
  const g = t.grade, k = t.kmh; if (grade <= g[0]) return k[0]; for (let i = 1; i < g.length; i++) if (grade <= g[i]) return k[i - 1] + ((k[i] - k[i - 1]) * (grade - g[i - 1])) / (g[i] - g[i - 1]); return k[k.length - 1];
}

/** A small integer hash to [0, 1): seeds for streams, the same on every machine. */
export function hash01(...xs: number[]): number { let h = 0x811c9dc5; for (const x of xs) { h ^= x >>> 0; h = Math.imul(h, 0x01000193); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; } return (h >>> 0) / 4294967296; }

export interface Stream {
  /** its number in the tile: its texels are 2i and 2i + 1 in Plan.data and Plan.dyn */ i: number;
  /** the link's index in its tile */ link: number; mode: Mode; dir: 1 | -1; kind: number;
  /** 1 where everyone goes the link's own way (riders on a one-way link), else 2 */ ways: 1 | 2;
  /** the share of the link-direction's people in this stream */ share: number;
  /** metres a second; metres between lattice places; how far a place may sit behind its lattice point, as a share of the gap */
  speed: number; gap: number; J: number;
  rhythm: Rhythm; week: Week | undefined; station: boolean;
  /** how near a school a walking stream is, 1 at the gate to 0 from 400 m (people.ts works it out once the schools load) */
  school: number; schoolDone?: boolean;
  /** the link's middle, in the map's frame, for the field */ mx: number; mz: number;
  /** how central the link is for the under-fives' share, 1 in the central city to 0 beyond it; whether people walk it for its
   *  own sake (a park's or a foreshore's path) */ centre: number; park: boolean;
}
/** A piece: one stream's link, or a part of it, on which at most 32 of its places can stand at once. Its box in the
 *  map's frame is for choosing the nearest figures. */
export interface Piece { stream: number; /** its link's first stretch, and how many it has */ stretch: number; ns: number; a0: number; a1: number; /** slots at stride 1 */ n: number; rider: boolean; x0: number; z0: number; x1: number; z1: number; y: number }
/** Texels a row in the data textures. */
export const ROW = 1024;
/** A tile's people as the shaders read them (people-gl.ts `lattice`). Each slot is one float, its piece's number times 32 plus
 *  its number on the piece; everything else is in two float textures of ROW texels a row, read by number:
 *
 *  - `data`, written once: per stream two texels, (speed, signed: + along the link; gap; lateral place, metres to the walker's
 *    left; seed) and (the link's length; J; the lateral spread; how many stretches the link has); from `off[0]` one texel a
 *    piece, (from, to: metres along the stream's way; stream; the link's first stretch); from `off[1]` four texels a stretch, its vertices (east, height, south: metres from the
 *    tile's centre; along: metres).
 *  - `dyn`, rewritten as the hour goes: per stream two texels, (density at uSince 0; its change a second; kind, plus the share
 *    of children or scooters; light at night) and (a pulse's start, seconds after the densities were written; its density; how many seconds it lasts; 0).
 *
 *  Slots are laid out for each stride: every place (1), every fourth (4), every sixteenth (16). */
export interface Plan {
  /** slots at stride 1 */ n: number;
  slots: Record<number, Float32Array>;
  data: Float32Array; dyn: Float32Array; off: [number, number];
  streams: Stream[]; pieces: Piece[];
}

export interface PlanInput {
  tile: PTile; P: Parameters; D: ReturnType<typeof defaultRhythms>; movement: MovementFile | null;
  /** the strides to lay slots out for (default [1]) */
  strides?: readonly number[];
}

/** The light a link has at night, from what it is beside (as the ground shader lights its streets: arterials bright, side
 *  streets dim) or its own `lit`; parks' paths are dark. */
function lampOf(d: Uint8Array, i: number): number {
  const cls = d[i * 8 + 3], lit = (d[i * 8 + 1] >> 3) & 1;
  if (cls) { const c = cls - 1; return c <= 1 ? 1 : c <= 3 ? 0.98 : c <= 5 ? 0.56 : c === 6 ? 0.13 : lit ? 0.4 : 0.04; }
  return lit ? 0.45 : 0.04;
}

/** Lays out the slots of a tile: streams for each link, mode and direction, and each stream's slots along the link's
 *  stretches of at most four vertices. Deterministic: the same tile gives the same slots everywhere. */
export function plan({ tile, P, D, movement, strides = [1] }: PlanInput): Plan {
  const s = tile.s, [ox, oz] = tile.origin, streams: Stream[] = [], pieces: Piece[] = [];
  const W = P.speed.walk, walkMean = W.mean.value ?? 1.34, walkSd = W.sd.value ?? 0.26, run = P.speed.run.mean.value ?? 2.6, stairs = W.stairs.value ?? 0.5;
  const slope = P.speed.ride.slope.value!, shared = P.speed.ride.sharedPath.value ?? 16, flat = P.speed.ride.cycleway.value ?? 20, cap = P.speed.ride.cap.value ?? 35;
  const k = P.speed.walkSlope.k.value ?? 3.5, off = P.speed.walkSlope.offset.value ?? 0.05;
  const stretch: { link: number; r0: number; r1: number; a0: number; a1: number }[] = [];
  // the slots are counted first, then written
  type Pend = { st: Stream; st0: number; ns: number; parts: { a0: number; a1: number; n: number }[] };
  const pend: Pend[] = [];
  const peakRate = (r: Rhythm) => { let m = 0; for (const day of ['weekday', 'saturday', 'sunday'] as DayKind[]) for (let h = 0; h < 24; h += 0.5) m = Math.max(m, rate(r, day, h)); return m; };
  const peaks = new Map<Rhythm, number>(); const peakOf = (r: Rhythm) => { let p = peaks.get(r); if (p === undefined) peaks.set(r, (p = peakRate(r))); return p; };
  for (let i = 0; i < tile.count; i++) {
    const kind = tile.kind(i), a = i * 8, d = s.d, first = tile.first[i], last = tile.first[i + 1] - 1, L = s.v[last * 4 + 3] / 4;
    // a link in a tunnel lies at the height of the ground above it, and no one is drawn on it (the contract's amendments from wave 1)
    if (!(L > 0.5) || ((d[a + 1] >> 6) & 1) === 1) continue;
    const walk = ((d[a + 1] >> 0) & 1) === 1, ride = ((d[a + 1] >> 1) & 1) === 1, oneway = ((d[a + 1] >> 2) & 1) === 1, grade = (d[a + 5] << 24) >> 24;
    // bit 7: riders walk their bicycles here, so the riding bit means a rider on foot (the contract's amendments from wave 2)
    const push = ride && ((d[a + 1] >> 7) & 1) === 1;
    const width = d[a + 4] ? d[a + 4] / 4 : WIDTH[kind], station = (d[a + 6] & 15) !== 0, id = s.u[i];
    // the link's stretches: at most four vertices each, sharing their ends
    const st0 = stretch.length;
    for (let r = first; r < last; r += 3) { const r1 = Math.min(r + 3, last); stretch.push({ link: i, r0: r, r1, a0: s.v[r * 4 + 3] / 4, a1: s.v[r1 * 4 + 3] / 4 }); }
    const midR = first + ((last - first) >> 1), mx = ox + s.v[midR * 4] / 16, mz = oz + s.v[midR * 4 + 2] / 16;
    for (const mode of ['walk', 'ride'] as Mode[]) {
      if (mode === 'walk' ? !walk : !ride) continue;
      // where the bake wrote no week, a link riders walk across gets no default riders: only the model's are drawn there
      let week = tile.week(i, mode); if (!week) { const v = mode === 'ride' && push ? 0 : NO_WEEK[mode][kind]; week = v ? { volume: Math.round(14 * Math.log2(1 + v)), class: 0, tide: 128, basis: 'representative', source: 0 } : undefined; }
      if (!week || !week.volume) continue;
      const r = rhythmOf(week, kind, mode, movement, D), daily = perDay(week.volume), peak = daily * peakOf(r) * (station ? STATION_HEADROOM : HEADROOM);
      // for the under-fives: how central, and whether people walk here for recreation (a recreational class, the park's
      // rhythm, or the model's source for paths walked for their own sake)
      const centre = 1 - smooth(YOUNG_CENTRE.inner, YOUNG_CENTRE.outer, Math.hypot(mx, mz));
      const park = r.weather === 'recreation' || (week.basis === 'estimated' && !!sourceFit(movement?.sources[week.source] as MovementSource | null | undefined));
      const dirs: (1 | -1)[] = mode === 'ride' && oneway ? [1] : [1, -1];
      for (const dir of dirs) {
        // the busier way at the tide's height
        const tideMax = Math.max(week.tide, 255 - week.tide) / 255, qPeak = peak * (dirs.length === 1 ? 1 : Math.max(0.5, tideMax));
        const kinds: { kind: number; share: number; speed: number }[] = [];
        const g = grade * dir;
        if (mode === 'walk') {
          const slow = kind === 'steps' ? stairs * Math.hypot(1, grade / 100) : 0, tob = tobler(g, k, off), runners = kind === 'steps' || kind === 'crossing' ? 0 : r.runners;
          const walkers = 1 - runners, busy = (qPeak * walkers * L) / (3600 * walkMean) >= BUSY;
          if (busy) { kinds.push({ kind: KIND.walker, share: walkers / 2, speed: slow || (walkMean - 0.6 * walkSd) * tob }, { kind: KIND.walker, share: walkers / 2, speed: slow || (walkMean + 0.6 * walkSd) * tob }); }
          else kinds.push({ kind: KIND.walker, share: walkers, speed: slow || (walkMean + (hash01(id, dir, 7) - 0.5) * 1.2 * walkSd) * tob });
          if (runners > 0 && (r.weather === 'recreation' || (qPeak * runners * L) / (3600 * run) >= 0.15)) kinds.push({ kind: KIND.runner, share: runners, speed: (run + (hash01(id, dir, 11) - 0.5) * 0.8) * tob });
          else if (runners > 0) kinds[0].share = kinds.length === 1 ? 1 : kinds[0].share; // too few to be seen: walkers carry the whole
        } else if (push) {
          // on foot beside the bicycle, at a walker's pace (and a climber's on steps)
          const slow = kind === 'steps' ? stairs * Math.hypot(1, grade / 100) : 0;
          kinds.push({ kind: KIND.pushing, share: 1, speed: slow || (walkMean + (hash01(id, dir, 13) - 0.5) * 1.2 * walkSd) * tobler(g, k, off) });
        } else {
          const base = kind === 'shared' || kind === 'path' ? shared / flat : kind === 'track' ? 0.7 : 1, kmh = Math.min(cap, rideKmh(g, slope) * base);
          const busy = (qPeak * L) / (3600 * (kmh / 3.6)) >= BUSY;
          if (busy) kinds.push({ kind: KIND.rider, share: 0.5, speed: (kmh * 0.85) / 3.6 }, { kind: KIND.rider, share: 0.5, speed: (kmh * 1.12) / 3.6 });
          else kinds.push({ kind: KIND.rider, share: 1, speed: (kmh * (0.85 + 0.3 * hash01(id, dir, 13))) / 3.6 });
        }
        if (kinds.length && mode === 'walk' && kinds.reduce((t, x) => t + x.share, 0) < 0.999) { const t = kinds.reduce((u, x) => u + x.share, 0); for (const x of kinds) x.share /= t; }
        // the way out of a node the bake marks (a station's, a stop's, a wharf's): people off a vehicle, or a ground's crowd,
        // walk out along it whatever its week, so it has room for them. Out of a station or a wharf: places as close as the
        // smallest gap, along the way and across the band its people keep in (the walkers' 1.6 m), shared between the streams
        // of one kind. Out of a stop, whose tram or bus brings tens: one lane at twice the smallest gap, which keeps the slots
        // near the eye few enough for the figures up close to reach as far as they did
        const mark = mode === 'walk' ? (d[a + 6] >> ((dir > 0 ? 0 : 1) * 2)) & 3 : 0;
        const across = mark === STOP ? 1 / STOP_SPACING : Math.floor(band(kind, width, mode, oneway).spread / MIN_GAP[KIND.walker]) + 1;
        kinds.forEach((K) => {
          const speed = Math.max(0.3, K.speed), rho = (qPeak * K.share) / (3600 * speed);
          // a gap that puts half a person on each lattice place at the busiest hour, held to a whole number of places an hour,
          // and that a multiple of sixteen, so that every fourth and every sixteenth place are the same places all the hour round
          let gap = Math.max(MIN_GAP[K.kind], 1 / (2 * Math.max(rho, 1e-9)));
          if (mark) gap = Math.min(gap, (MIN_GAP[K.kind] * kinds.filter((x) => x.kind === K.kind).length) / across);
          const N = Math.max(16, 16 * Math.round((speed * 3600) / gap / 16)); gap = (speed * 3600) / N;
          const J = gap < L / 2 ? 0.6 : 0;
          const st: Stream = { i: 0, link: i, mode, dir, kind: K.kind, ways: dirs.length as 1 | 2, share: K.share, speed, gap, J, rhythm: r, week, station, school: 0, mx, mz, centre, park };
          // the link in pieces of at most 32 places at once, each reaching over every stretch it needs (the shader finds which)
          const parts: Pend['parts'] = [], need = Math.floor(L / gap + J) + 1, cut = Math.ceil(need / 32);
          for (let p = 0; p < cut; p++) { const b0 = (L * p) / cut, b1 = p === cut - 1 ? L : (L * (p + 1)) / cut; parts.push({ a0: b0, a1: b1, n: Math.floor((b1 - b0) / gap + J) + 1 }); }
          pend.push({ st, st0, ns: stretch.length - st0, parts });
        });
      }
    }
  }
  const nS = pend.length, nP = pend.reduce((t, x) => t + x.parts.length, 0), at: [number, number] = [2 * nS, 2 * nS + nP];
  const data = new Float32Array(Math.max(1, Math.ceil((at[1] + 4 * stretch.length) / ROW)) * ROW * 4), dyn = new Float32Array(Math.max(1, Math.ceil((2 * nS) / ROW)) * ROW * 4);
  stretch.forEach((S, q) => { for (let c = 0; c < 4; c++) { const r = Math.min(S.r0 + c, S.r1); data.set([s.v[r * 4] / 16, s.v[r * 4 + 1] / 16, s.v[r * 4 + 2] / 16, s.v[r * 4 + 3] / 4], (at[1] + q * 4 + c) * 4); } });
  pend.forEach(({ st, st0, ns, parts }, si) => {
    st.i = si; const i = st.link, L = s.v[(tile.first[i + 1] - 1) * 4 + 3] / 4, kind = tile.kind(i), a = i * 8, width = s.d[a + 4] ? s.d[a + 4] / 4 : WIDTH[kind];
    // a seed of 24 bits, which a float carries exactly to the shader
    const seed = Math.floor(hash01(tile.tx, tile.ty, s.u[i], st.mode === 'walk' ? 1 : 2, st.dir + 1, st.kind, Math.round(st.speed * 100)) * 16777216) / 16777216, lamp = lampOf(s.d, i), oneway = ((s.d[a + 1] >> 2) & 1) === 1;
    const { lat, spread } = band(kind, width, st.mode, oneway);
    data.set([st.speed * st.dir, st.gap, lat, seed, L, st.J, spread, ns], si * 8); dyn.set([0, 0, st.kind, lamp, -1e4, 0, 0, 0], si * 8);
    for (const p of parts) {
      // its box: the stretches its stretch of the way touches
      const pc: Piece = { stream: si, stretch: st0, ns, a0: p.a0, a1: p.a1, n: p.n, rider: st.kind >= KIND.rider, x0: Infinity, z0: Infinity, x1: -Infinity, z1: -Infinity, y: 0 }; let nv = 0;
      for (let q = st0; q < st0 + ns; q++) {
        const S = stretch[q], x0 = st.dir > 0 ? S.a0 : L - S.a1, x1 = st.dir > 0 ? S.a1 : L - S.a0; if (x1 < p.a0 || x0 > p.a1) continue;
        for (let c = 0; c < 4; c++) { const r = Math.min(S.r0 + c, S.r1); const x = ox + s.v[r * 4] / 16, z = oz + s.v[r * 4 + 2] / 16; pc.x0 = Math.min(pc.x0, x); pc.x1 = Math.max(pc.x1, x); pc.z0 = Math.min(pc.z0, z); pc.z1 = Math.max(pc.z1, z); pc.y += s.v[r * 4 + 1] / 16; nv++; }
      }
      pc.y /= Math.max(1, nv); const pad = Math.abs(lat) + spread + 2; pc.x0 -= pad; pc.z0 -= pad; pc.x1 += pad; pc.z1 += pad;
      data.set([p.a0, p.a1, si, st0], (at[0] + pieces.length) * 4); pieces.push(pc);
    }
    streams.push(st);
  });
  // the slots at each stride: on a piece, every M-th place from the first, as many as can stand on it at once
  const slots: Record<number, Float32Array> = {};
  for (const M of strides) {
    const count = (pc: Piece) => { const st = streams[pc.stream]; return M === 1 ? pc.n : Math.floor(((pc.a1 - pc.a0) / st.gap + st.J) / M) + 1; };
    const out = new Float32Array(pieces.reduce((t, pc) => t + count(pc), 0)); let o = 0;
    pieces.forEach((pc, k) => { for (let j = 0, m = count(pc); j < m; j++) out[o++] = k * 32 + j; });
    slots[M] = out;
  }
  return { n: slots[1]?.length ?? pieces.reduce((t, pc) => t + pc.n, 0), slots, data, dyn, off: at, streams, pieces };
}

/** The moment the densities are worked out for: its day, hour, the reading and the decoded field. */
export interface Moment { day: DayKind; hour: number; reading: Partial<MovementReading> | null; field: Partial<Record<Mode, FieldGrid | null>>; school: boolean; bell: number }

/** The bell, 0 to 1: children walk to school from 8:15 to 9:00 and home from 3:00 to 3:45, most at the middle of each. */
export function bell(hour: number): number { const b = (c: number) => Math.max(0, 1 - Math.abs(hour - c) / 0.4); return Math.max(b(8.6), b(15.35)); }

/** The density of a stream now: the chance that a lattice place holds a person. */
export function density(st: Stream, m: Moment): number {
  const r = st.rhythm, h = sunHour(m.hour, r, m.reading?.sun as [number, number] | undefined);
  const q = flowNow(st.week, r, m.day, h, multiplier(m.reading, st.mode, r.weather), fieldAt(m.field[st.mode] ?? null, st.mx, st.mz));
  if (!q) return 0; const fw = forward(st.week!.tide, r, m.day, h), way = st.ways === 1 ? 1 : st.dir > 0 ? fw : 1 - fw;
  return Math.min(1, ((q * way * st.share) / (3600 * st.speed)) * st.gap);
}

/** The share of a walking stream's people who are children now: none unless school is in; the class's share at this hour where
 *  the model gives one; otherwise, near a school (`st.school`), at most 0.45 at the bell. */
export function childShare(st: Stream, m: Moment): number {
  if (!CHILDREN || st.kind !== KIND.walker || !m.school) return 0; const c = st.rhythm.children;
  if (c) { const h = ((m.hour % 24) + 24) % 24, i = Math.floor(h), f = h - i; return c[i] + (c[(i + 1) % 24] - c[i]) * f; }
  return st.school > 0 ? 0.45 * st.school * m.bell : 0;
}
const smooth = (a: number, b: number, x: number) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
/** The share of a walking stream's people who are under five now (YOUNG_SHARE by the hour, less in the central city, more or
 *  fewer on a park's paths), 0 to 1. Every one of them goes with an adult. */
export function youngShare(st: Stream, m: Moment): number {
  if (!YOUNG || st.kind !== KIND.walker) return 0;
  const we = m.day !== 'weekday', h = ((m.hour % 24) + 24) % 24, at = at24(YOUNG_SHARE[we ? 'weekend' : 'weekday'], h);
  const peak = !we && ((h >= 7 && h < 10) || (h >= 16 && h < 19)), c = we ? YOUNG_CENTRE.weekend : peak ? YOUNG_CENTRE.peak : YOUNG_CENTRE.offPeak;
  return (at / 100) * (1 + (c - 1) * st.centre) * (st.park ? YOUNG_PARK[we ? 'weekend' : 'weekday'] : 1);
}
/** Writes each slot's density at time t (seconds) and its change a second, the share of children (childShare) or scooters
 *  (riders, where a class gives the share), and the share of adults with an under-five beside them. An under-five is drawn with
 *  an adult's place, so the places hold the adults: the density is the people's less the under-fives' share, and each adult
 *  takes a child at y / (1 - y), which keeps the people drawn the link's. `at` gives the moment at another time, for the slope. */
export function writeDensity(p: Plan, at: (dt: number) => Moment, dt = 60): void {
  const m0 = at(0), m1 = at(dt);
  for (const st of p.streams) {
    const y0 = youngShare(st, m0), y1 = youngShare(st, m1);
    const d0 = density(st, m0) * (1 - y0), d1 = density(st, m1) * (1 - y1), slope = (d1 - d0) / dt;
    const share = st.kind === KIND.rider ? st.rhythm.scooter : childShare(st, m0);
    const z = st.kind + Math.min(0.99, Math.max(0, share));
    const o = st.i * 8; p.dyn[o] = d0; p.dyn[o + 1] = slope; p.dyn[o + 2] = z; p.dyn[o + 7] = y0 / (1 - y0);
  }
}

// ------------------------------------------------------------------------------------------------- the shader's mirror
const hu = (x: number) => { x >>>= 0; x ^= x >>> 16; x = Math.imul(x, 0x7feb352d) >>> 0; x ^= x >>> 15; x = Math.imul(x, 0x846ca68b) >>> 0; x ^= x >>> 16; return x >>> 0; };
/** The shader's hash (people-gl.ts `hk`): a lattice place, a stream's seed as 24 bits, and a salt, to [0, 1). */
export const hk = (k: number, s: number, salt: number) => hu((k >>> 0) ^ hu((s + salt) >>> 0)) / 4294967296;
/** How an under-five goes with an adult walker (people-gl.ts `fFam`): none, in a pram, carried, walking beside. */
export const FAMILY = { none: 0, pram: 1, carried: 2, walking: 3 } as const;
export interface Placed { on: boolean; km: number; x: number; a: number; kind: number; variant: boolean; family: number; p: [number, number, number]; dir: [number, number]; den: number }
/** Where `slot` of a plan at stride M puts its person at `pt` seconds into the hour, `since` seconds after the densities were
 *  written: the vertex shader's `lattice()` (people-gl.ts) in double precision, for tests. `p` is in the map's frame. */
export function placeAt(P: Plan, M: number, slot: number, pt: number, since: number, origin: [number, number]): Placed {
  const tx = (a: Float32Array, i: number) => a.subarray(i * 4, i * 4 + 4), pi = slot >> 5, j = slot & 31;
  const pc = tx(P.data, P.off[0] + pi), si = pc[2], ri = pc[3], sa = tx(P.data, si * 2), sx = tx(P.data, si * 2 + 1), sc = tx(P.dyn, si * 2), sd = tx(P.dyn, si * 2 + 1);
  const sp = Math.abs(sa[0]), gap = sa[1], N = Math.floor((sp * 3600) / gap + 0.5), J = sx[1], sh = (N * pt) / 3600;
  const k = M * Math.ceil((pc[0] / gap - sh - J * 0.5) / M) + M * j, km = ((k % N) + N) % N, S = Math.floor(sa[3] * 16777216);
  const x = (k + sh + J * (hk(km, S, 0) - 0.5)) * gap, te = since - x / sp; let den = sc[0] + sc[1] * te; if (te >= sd[0] && te < sd[0] + sd[2]) den += sd[1];
  const kind = Math.floor(sc[2] + 0.001), variant = hk(km, S, 3) < sc[2] - kind, L = sx[0], a = sa[0] > 0 ? x : L - x;
  // an adult walker (not a school child, not a runner) with an under-five, and how the child goes
  const fu = hk(km, S, 12), family = kind === KIND.walker && !variant && hk(km, S, 11) < sd[3]
    ? (fu < YOUNG_FORMS.pram ? FAMILY.pram : fu < YOUNG_FORMS.pram + YOUNG_FORMS.carried ? FAMILY.carried : FAMILY.walking) : FAMILY.none;
  // the stretch, by halving: the first whose end is at or beyond the place (the shader's search, to 4,096 stretches)
  const r0 = P.off[1] + ri * 4; let lo = 0, hi = Math.round(sx[3]) - 1;
  for (let it = 0; it < 12 && lo < hi; it++) { const mid = (lo + hi) >> 1; if (a <= tx(P.data, r0 + mid * 4 + 3)[3]) hi = mid; else lo = mid + 1; }
  const r = r0 + lo * 4;
  const w = [0, 1, 2, 3].map((c) => tx(P.data, r + c));
  let A = w[0], B = w[1]; if (a > w[1][3] && w[2][3] > w[1][3]) { A = w[1]; B = w[2]; } if (a > w[2][3] && w[3][3] > w[2][3]) { A = w[2]; B = w[3]; }
  const f = Math.min(1, Math.max(0, (a - A[3]) / Math.max(B[3] - A[3], 0.01))), ex = B[0] - A[0], ez = B[2] - A[2], l = Math.max(Math.hypot(ex, ez), 1e-4), g = Math.sign(sa[0]), dx = (ex / l) * g, dz = (ez / l) * g;
  const lat = sa[2] + (hk(km, S, 2) - 0.5) * sx[2];
  const p: [number, number, number] = [origin[0] + A[0] + (B[0] - A[0]) * f + dz * lat, A[1] + (B[1] - A[1]) * f, origin[1] + A[2] + (B[2] - A[2]) * f - dx * lat];
  return { on: !(x < pc[0] || x >= pc[1] || hk(km, S, 1) >= den), km, x, a, kind, variant, family, p, dir: [dx, dz], den };
}

// ------------------------------------------------------------------------------------------------------------- the panel
const KIND_WORDS: Record<PathKind, string> = { footpath: 'Footpath', path: 'Path', shared: 'Shared path', cycleway: 'Cycleway', lane: 'Bicycle lane', street: 'Street, ridden in traffic', mall: 'Pedestrian street', steps: 'Steps', crossing: 'Crossing', track: 'Track' };
const CROSSING_WORDS = { signalised: 'Crossing at the lights', marked: 'Pedestrian crossing', unmarked: 'Crossing, unmarked' } as const;
const DAY_WORDS: Record<DayKind, string> = { weekday: 'a weekday', saturday: 'a Saturday', sunday: 'a Sunday' };
const MODE_WORDS: Record<Mode, string> = { walk: 'on foot', ride: 'riding' };
/** Riders on a link the bake marks with bit 7 walk their bicycles there: how many, in a word. */
const PUSH_WORDS = { busy: 'many', steady: 'some', quiet: 'a few' } as const;
const fmt = (n: number) => Math.round(n).toLocaleString('en-AU');
/** a count in the panel's words: under ten in words (Viveka's rule for the public site), else in figures */
const NUM = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];
export const say = (n: number) => { const r = Math.round(n); return r >= 0 && r < 10 ? NUM[r] : fmt(r); };
/** A figure to two significant places: a volume code is a step of about 5%, so its fourth digit means nothing. */
const fmt2 = (n: number) => { if (n < 100) return say(n); const p = 10 ** (Math.floor(Math.log10(n)) - 1); return fmt(Math.round(n / p) * p); };
export interface LinkWords { title: string; lines: string[]; basis: Basis; more: string[] }
/** How a riding class's share on scooters is known, in the panel's words (decision 5: "say which on tap"). */
const SCOOTER_WORDS: Record<ScooterBasis, string> = {
  observed: 'counted by the city on links of this kind',
  estimated: 'from the travel survey',
  representative: 'a guess from another city\'s counts',
};
const pct = (x: number) => (x < 0.01 ? 'under 1%' : `about ${Math.round(x * 100)}%`);
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
/** A source's date in words: "2026-03" is "March 2026", "2026" itself; anything else as it is written. */
export const asofWords = (s?: string | null): string => { const m = /^(\d{4})(?:-(\d{2}))?(?:-\d{2})?$/.exec(s ?? ''); return !m ? (s ?? '') : m[2] && +m[2] >= 1 && +m[2] <= 12 ? `${MONTHS[+m[2] - 1]} ${m[1]}` : m[1]; };
/** A source as a citation after the sentence it bears out: its name and its month ("City of Sydney, walking count surveys,
 *  March 2026"). A name is never set into a sentence: some carry a comma of their own. */
// what the model lays its walks from (on the Opera House forecourt the places people visit are nearly all of it)
const REACH = 'the homes, jobs, shops, stations and places people visit within reach';
const cite = (src: MovementSource | null) => [src?.name, asofWords(src?.asof)].filter(Boolean).join(', ');
/** What a click on a link says (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 2: each basis in its own words): what the link
 *  is and how it is known to be there, then for each mode on it how many people pass now, as its basis allows. `flows` are
 *  people an hour now; `when` the clock's time in words ("1:05 pm"); `crowds` the words of each crowd drawn on it now.
 *  `more` is what a tap for how this is known unfolds (decision 11): where nothing is counted, the model's figure with its
 *  range, what it rests on, and its record at counted streets of this volume. The public site's words are concise: a
 *  statement ("Estimated by the model") carries no disclaimer after it, and "Simulated" says what is drawn. */
export function describeLink(L: PLink, flows: Record<Mode, number>, movement: MovementFile | null, day: DayKind, when: string, crowds: string[] = [], shown: Partial<Record<Mode, boolean>> = {}): LinkWords {
  const title = L.kind === 'crossing' && L.crossing ? CROSSING_WORDS[L.crossing] : KIND_WORDS[L.kind];
  const noun = title.toLowerCase().replace(/,.*$/, ''); // "Street, ridden in traffic" is "this street" in a sentence
  const lines: string[] = [], about: string[] = [], more: string[] = [];
  about.push(L.mapped === 2 ? 'Mapped in OpenStreetMap' : L.mapped === 1 ? 'From a tag on the street in OpenStreetMap' : 'Not mapped: drawn along the street by this map');
  // a width may be mapped or the room a forecourt gives a path across it, and a tile cannot say which: it is the width drawn
  if (L.width) about.push(`${L.mapped ? 'drawn ' : ''}${L.width.toFixed(1)} m wide`); if (L.lit) about.push('lit'); if (L.bridge) about.push('on a bridge'); if (L.tunnel) about.push('in a tunnel');
  if (Math.abs(L.grade) >= 4) about.push(`${Math.abs(L.grade)}% grade`);
  lines.push(about.join(', ') + '.');
  let basis: Basis = 'representative', unchecked = false;
  for (const mode of ['walk', 'ride'] as Mode[]) {
    // a mode whose layer is off is not described: the panel says what the map draws
    const w = mode === 'walk' ? L.walkWeek : L.rideWeek; if (shown[mode] === false || !(mode === 'walk' ? L.walk : L.ride) || !w || !w.volume) continue;
    const q = flows[mode], src = movement?.sources[w.source] ?? null, at = `on ${DAY_WORDS[day]} at ${when}`, c = cite(src);
    // on a link the bake marks with bit 7 the riders are on foot: it is never called a way to ride
    const pushed = mode === 'ride' && L.push, how = pushed ? 'walking their bicycles' : MODE_WORDS[mode];
    // a walk estimated on a source with a record of its own (paths walked for their own sake)
    const own = w.basis === 'estimated' && mode === 'walk' ? sourceFit(src) : null;
    if (BASES.indexOf(w.basis) > BASES.indexOf(basis)) basis = w.basis;
    if (w.basis === 'observed') lines.push(`About ${say(q)} people an hour ${how} ${at}${c ? `. Counted here: ${c}` : ', counted here'}.`);
    else if (w.basis === 'tied') {
      const [a, b] = range(q), fit = movement?.fit[mode] as Fit | undefined, share = fit && 'sites' in fit && fit.sites ? ` At ${say(fit.withinTwo)} of ${say(fit.sites)} counted streets the model comes within a factor of two.` : '';
      lines.push(`Between ${say(a)} and ${say(b)} people an hour ${how} ${at}: the model, corrected to ${c ? `the counts. Counted nearby: ${c}` : 'counts nearby'}.${share}`);
    } else if (own) {
      // a path walked for its own sake (a park's, a foreshore's, a promenade's): the model draws too few there to say how busy
      // "too few" only where the record says so; then what the walks rest on (this page's line, without the source's name),
      // the source's sentence (M's of bake13 says how the paths' figure is tested), and the record of that test
      const [a, b] = range(q);
      lines.push(own.median !== null && own.median < 0.9 ? OWN_SAKE : OWN_SAKE_ONLY);
      more.push(`The model gives ${say(a)} to ${say(b)} people an hour ${how} ${at}, and about ${fmt2(perDay(w.volume))} across an average weekday.`);
      // recreation lays about a third of the walking on these paths (the reviewer of bake13), the rest the same walks as any
      // street's: the street's line, with the strolls added
      more.push(`It rests on ${REACH}, on how the network leads people past this ${noun}, and on the travel survey's walks for recreation to the nearest park, foreshore or promenade path.`);
      told(more, own.how);
      const rec = ownRecord(own); if (rec) more.push(rec);
    } else if (w.basis === 'estimated') {
      const [a, b] = range(q), word = cap(wordFor(q, mode)), daily = perDay(w.volume), said = pushed ? `${cap(PUSH_WORDS[wordFor(q, mode)])} riders walk their bicycles here at this hour` : `${word} ${how} at this hour`;
      lines.push(NUMBERS_EVERYWHERE ? `${said}: between ${say(a)} and ${say(b)} an hour, estimated by the model.` : `${said}. Estimated by the model.`);
      more.push(`The model gives ${say(a)} to ${say(b)} people an hour ${how} ${at}, and about ${fmt2(daily)} across an average weekday.`);
      // a source that is the model itself is not named again after it
      if (!unchecked) more.push(`It rests on ${REACH}, and on how the network leads people past this ${noun}.${c && src?.kind !== 'model' ? ` Counted nearby: ${c}.` : ''}`);
      const f = movement?.fit[mode]; told(more, f && 'how' in f ? f.how : undefined);
      more.push(fitWords(f, daily, pushed ? 'riders' : `people ${how}`)); unchecked = true;
    } else lines.push(`Not yet modelled: the people ${how} follow a default for a ${noun}.`);
    // decision 5: a riding class's share on scooters, and how it is known
    const k = movement?.classes?.[w.class] ?? null;
    if (mode === 'ride' && !pushed && SCOOTERS && k?.mode === 'ride' && k.scooter) lines.push(`${cap(pct(k.scooter))} of the riders here are on scooters${k.scooterBasis ? `, ${SCOOTER_WORDS[k.scooterBasis]}` : ''}.`);
  }
  // a crowd is people on foot
  if (shown.walk !== false) for (const c of crowds) lines.push(`A crowd here now: ${c}.`);
  if (lines.length === 1) lines.push('Nobody is drawn here.');
  return { title, lines, basis, more };
}
/** A source's own record, the contract's `SourceFit` (the paths walked for their own sake are a source of their own in
 *  movement.json, with a `fit` of its own): the counted sites of its paths, how many of them the model came within a factor
 *  of two of, the median of the model over the count (null where it cannot be taken), and the sentence on how it is known.
 *  Read with care: a file written before the contract had it may give a record without `withinThree` or `how`, or a
 *  median of 0; a source with a record of sites and withinTwo is one of these. */
export const sourceFit = (src: MovementSource | null | undefined): SourceFit | null => {
  const f = src?.fit as Partial<SourceFit> | undefined;
  return f && typeof f === 'object' && typeof f.sites === 'number' && typeof f.withinTwo === 'number'
    ? { withinThree: 0, how: '', ...f, median: typeof f.median === 'number' && f.median > 0 ? f.median : null } as SourceFit : null;
};
/** The record of such a source in a sentence: how many of its counted paths the model came within a factor of two of, and
 *  its share of the count where the median can be taken. None where nothing was counted. */
function ownRecord(f: SourceFit): string | null {
  if (!f.sites) return null;
  if (f.sites === 1) return f.median ? `At the only counted path like this one, the model gave ${ofCount(f.median)} the count.`
    : `At the only counted path like this one, the model ${f.withinTwo ? 'came within' : 'missed by more than'} a factor of two.`;
  const typ = f.median ? `; typically it gave ${ofCount(f.median)} the count` : '';
  return f.withinTwo ? `At ${say(f.withinTwo)} of ${say(f.sites)} counted paths like this one the model came within a factor of two${typ}.`
    : `At all ${say(f.sites)} counted paths like this one the model missed by more than a factor of two${typ}.`;
}
/** A `how` from movement.json (a mode's fit's, or a source's own) unfolded as a line of its own, once, where it says anything. */
function told(more: string[], how: string | undefined) {
  const t = how?.trim(); if (!t) return;
  const line = cap(t) + (/[.!?]$/.test(t) ? '' : '.');
  if (!more.includes(line)) more.push(line);
}
/** What the panel says on a walk resting on such a source, estimated: no word of how busy, since the model draws too few. A
 *  draft for Viveka (docs/active-travel/handoff-drawing.md). */
const OWN_SAKE = 'People come here to walk. The model draws too few.', OWN_SAKE_ONLY = 'People come here to walk.';
const ONES = ['', 'one', 'two', 'three'], PARTS = ['', '', 'half', 'a third', 'a quarter', 'a fifth', 'a sixth', 'a seventh', 'an eighth', 'a ninth', 'a tenth'];
const PARTS_N = ['', '', 'halves', 'thirds', 'quarters', 'fifths', 'sixths', 'sevenths', 'eighths', 'ninths', 'tenths'];
/** The model's figure against the count, in a few words before "the count": "about an eighth of", "about two fifths of",
 *  "about half", "about", "about 1.6 times", or a percentage where no plain fraction comes within 6% (a half down to a
 *  tenth, or two or three thirds, quarters, fifths or tenths: never "two sevenths"). */
export function ofCount(r: number): string {
  if (r >= 0.9 && r <= 1.1) return 'about';
  if (r > 1) return `about ${r < 2 ? r.toFixed(1) : say(r)} times`;
  let best: [number, number] | null = null, err = 0.06;
  for (let n = 2; n <= 10; n++) for (let k = 1; k <= 3 && k < n; k++) { if (k > 1 && ![3, 4, 5, 10].includes(n)) continue; const e = Math.abs(k / n - r) / r; if (e < err - 1e-9) { err = e; best = [k, n]; } }
  if (!best) return `about ${Math.round(r * 100)}% of`;
  const [k, n] = best;
  return n === 2 ? 'about half' : `about ${k === 1 ? PARTS[n] : `${ONES[k]} ${PARTS_N[n]}`} of`;
}
/** The model's record at counted streets in a link's band of volume (`daily`, people an average weekday), from movement.json's `fit`. */
function fitWords(f: Fit | Record<string, never> | undefined, daily: number, who: string): string {
  if (!f || !('sites' in f) || !f.sites) return `The model is not yet tested against counts of ${who}.`;
  const bands = [...(f.bands ?? [])].sort((x, y) => x.under - y.under), k = bands.findIndex((x) => daily < x.under), b = bands[k];
  const band = k > 0 ? `${fmt(bands[k - 1].under)} to ${fmt(b.under)}` : `under ${fmt(b?.under ?? 0)}`;
  const at = (k: number, n: number, where: string) => n === 1 ? `At the only counted street ${where}, the model ${k ? 'came within' : 'missed by more than'} a factor of two.`
    : k ? `At ${say(k)} of ${say(n)} counted streets ${where}, the model came within a factor of two.` : `At all ${say(n)} counted streets ${where}, the model missed by more than a factor of two.`;
  if (b && b.sites) return at(b.withinTwo, b.sites, `carrying ${band} people a day, kept out of its fit`);
  return at(f.withinTwo, f.sites, 'kept out of its fit, none of this one\'s volume');
}
const cap = (s: string) => s[0].toUpperCase() + s.slice(1);
const wordFor = (q: number, mode: Mode) => word(q, mode) as keyof typeof PUSH_WORDS;
