/** The shapes of the files and the reading that people on foot and on wheels pass between workstreams
 *  (docs/ACTIVE_TRAVEL_PLAN.md, "The contract"). shared/movement/validate.ts checks a file against them;
 *  `npx tsx tools/movement/validate.ts <file>` runs it from the shell.
 *
 *  counts.json    C   shared/movement/<id>/counts.json: what the model is fitted to and what the field compares the present with
 *  stations.json  S   shared/movement/<id>/stations.json: stations, stops and wharves as sources of people, and the usual fullness
 *  movement.json  M   in the baked city beside trees.json, named in meta.json: the classes and sources the p tiles' weeks index
 *  movement       L   the env reading the server sends and the page reads as it reads the weather
 *
 *  A day's 24 values run from midnight, in the city's own time. An hour nobody counted is null, never zero. */

/** 24 values from midnight. */
export type Hours<T = number> = T[];
export type Mode = 'walk' | 'ride';
export type WeatherRow = 'commute' | 'utility' | 'recreation';

// ---- counts.json (C) -------------------------------------------------------------------------------------------------------

export interface CountSource {
  /** the registry id, `com-pedestrian-hourly` */
  id: string;
  name: string;
  /** how it counts: `automatic` (a counter), `manual` (a survey) or another word C names */
  method: string;
  licence: string;
  /** the newest month (`YYYY-MM`) or year behind any of its means: how old the source is */
  asof?: string;
  /** what a reader of its numbers must know, in the provider's words where it gives them: above all an hour that is a sample
   *  ("counts are carried out for 10 minutes every hour then multiplied by 6"), which bears on the error */
  note?: string;
}

/** A site's daily means where the source gives no hours: people a day of each kind, or null for a kind no day was counted. */
export interface DailyMeans {
  weekday: number | null;
  saturday: number | null;
  sunday: number | null;
  /** how many days lie behind each mean */
  days: [number, number, number];
  /** for a site that counts by direction (`dirs`), the share of each kind of day's people heading the first way, or null for a
   *  kind no day was counted: the daily form of `forward`, so a source that gives each direction a day loses nothing */
  forward?: [number | null, number | null, number | null];
}

/** The e-scooters within a riding site's means, people an hour by kind of day over the same days: a counter that tells them
 *  from cyclists keeps them here, so the share is never lost to the sum. Null where the riding hour is null. */
export interface ScooterHours {
  weekday: Hours<number | null>;
  saturday: Hours<number | null>;
  sunday: Hours<number | null>;
}

export interface CountSite {
  /** the source's own id for the site, `<source id>:<native id>`, so a live counter's entity finds its usual */
  id: string;
  /** an index into `sources` */
  src: number;
  mode: Mode;
  name: string;
  lat: number;
  lon: number;
  /** the first and last month behind the means, `YYYY-MM` */
  period: [string, string];
  /** mean people an hour, or null for an hour nobody counted */
  weekday: Hours<number | null>;
  saturday: Hours<number | null>;
  sunday: Hours<number | null>;
  /** how many days of each kind lie behind the means: weekday, Saturday, Sunday */
  days: [number, number, number];
  /** the two directions counted, the first being `forward`'s (and `daily.forward`'s); null where the site does not count by
   *  direction */
  dirs: [string, string] | null;
  /** the share heading the first way in each hour, or null */
  forward: Hours<number | null>;
  /** a source that counts a day of the weekend without saying which: its means, with `saturday` and `sunday` null and their
   *  days 0. A site has `weekend` or `saturday` and `sunday`, never both; the model reads it as Saturday or Sunday, unknown
   *  which. */
  weekend?: Hours<number | null>;
  /** how many weekend days lie behind `weekend` */
  weekendDays?: number;
  /** daily means, for a source that gives no hours (every hour then null and `days` [0, 0, 0]), or beside the hours; the
   *  model uses a daily-only site for level and rank, never for rhythm. A site has hours for some kind of day, or `weekend`,
   *  or a `daily`. */
  daily?: DailyMeans;
  /** on a riding site, the e-scooters within its means */
  scooters?: ScooterHours;
  /** what the counter stands on, in its source's words: `path`, `crossing`, `cycle lane`, `road`, `bike path` ... */
  on?: string;
  /** the provider's own word for the site's riders, `commuter` or `recreational` */
  purpose?: string;
  note?: string;
}

export interface CountsFile { sources: CountSource[]; sites: CountSite[] }

// ---- stations.json (S) -----------------------------------------------------------------------------------------------------
// The plan names what the file holds and gives no example, so this shape is groundwork's proposal: S builds to it, and a
// change goes through the orchestrating session.

/** The occupancy categories the GTFS-realtime feeds report (server/src/adapters/transit/_tfnsw.ts and _ptv.ts, OCCUPANCY). */
export const OCCUPANCY = ['EMPTY', 'MANY_SEATS_AVAILABLE', 'FEW_SEATS_AVAILABLE', 'STANDING_ROOM_ONLY', 'CRUSHED_STANDING_ROOM_ONLY', 'FULL', 'NOT_ACCEPTING_PASSENGERS'] as const;
export type Occupancy = (typeof OCCUPANCY)[number];

/** Where a number comes from: the provider's count, the provider's model (Victoria's train counts), or this project's
 *  spreading of a total over hours or stops. Every number in stations.json says which. */
export type StationBasis = 'count' | 'model' | 'spread';

export interface StationSource { id: string; name: string; licence: string; asof: string }

/** One profile of a station: people by hour of each kind of day, with its source and basis. */
export interface StationProfile {
  weekday: Hours<number | null>;
  saturday: Hours<number | null>;
  sunday: Hours<number | null>;
  /** an index into `sources` */
  src: number;
  basis: StationBasis;
}

export interface Station {
  /** stable across rebuilds: the feeds' parent stop id where there is one */
  id: string;
  kind: 'station' | 'stop' | 'wharf';
  name: string;
  /** the vehicle kinds that serve it, as the feeds' entities name them (shared/model.ts EntityKind): suburban, metro, tram, bus, ferry… */
  modes: string[];
  /** the ids and names each vehicle feed uses for it, by adapter id */
  feeds: { adapter: string; ids: string[]; names: string[] }[];
  lat: number;
  lon: number;
  /** the node keys of the p tiles' network that people leave it by (its entrances, or the platform where none is mapped) */
  nodes: number[];
  /** people leaving vehicles there, by hour */
  alight: StationProfile;
  /** people boarding there, by hour, where a source gives it */
  board?: StationProfile;
  /** what one service usually sets down there, by hour */
  perService: StationProfile;
}

/** For one line: in each hour of each kind of day, the share of its vehicles in each of OCCUPANCY's categories (null where
 *  nothing reported). */
export interface LineFullness {
  /** the line as the vehicle feed names it (an entity's props.route) */
  line: string;
  /** the vehicle kind, as the feed's entities name it */
  mode: string;
  weekday: Hours<number[] | null>;
  saturday: Hours<number[] | null>;
  sunday: Hours<number[] | null>;
  /** reports behind the shares */
  reports: number;
  src: number;
}

export interface Fullness {
  categories: readonly Occupancy[];
  /** what each category means in people, for each kind of vehicle: [fewest, most], from the provider's own definition and never a
   *  guess (null where the provider gives none) */
  people: Record<string, { range: ([number | null, number | null] | null)[]; src: number }>;
  lines: LineFullness[];
}

export interface StationsFile {
  asof: string;
  sources: StationSource[];
  stations: Station[];
  /** where a source gives one */
  fullness?: Fullness;
}

// ---- movement.json (M) -----------------------------------------------------------------------------------------------------

export interface MovementSource { id: string; kind: string; name: string; asof?: string; licence?: string }

export interface MovementClass {
  key: string;
  mode: Mode;
  /** shares of the day, each summing to one */
  weekday: Hours;
  saturday: Hours;
  sunday: Hours;
  /** the day's total against a weekday's */
  level: { saturday: number; sunday: number };
  /** how far the tide applies in each hour: 1 the morning peak, −1 the evening's, 0 midday */
  tidal: Hours;
  /** 0 to 1: how far the rhythm follows sunrise and sunset in place of the clock */
  daylight: number;
  /** the row of weather multipliers it takes (shared/movement/parameters.json) */
  weather: WeatherRow;
  /** a riding class only: the share of its riders on scooters, 0 to 1, whom the page draws so. Scooters are not a mode; nothing
   *  else in the tile or the reading knows of them (the contract's amendments of 7 December 2026). */
  scooter?: number;
  /** with `scooter`, how the share is known (Viveka's answer 5): `observed`, the city's own counters count scooters on links of
   *  this kind; `estimated`, from the travel survey; `representative`, borrowed from the other city as a guess. The panel says which. */
  scooterBasis?: ScooterBasis;
  /** a walking class only: the part of its walkers who are children at each hour of a school day, 0 to 1, from the school
   *  component's part in the class (her answer 4). The page draws that share of figures smaller, and none on a day the reading
   *  says school is out. */
  children?: Hours;
}
export type ScooterBasis = 'observed' | 'estimated' | 'representative';
export const SCOOTER_BASES: ScooterBasis[] = ['observed', 'estimated', 'representative'];

/** The test on sites the fit was not shown, by band of volume. withinTwo and withinThree are numbers of sites, so a share is
 *  withinTwo / sites (the contract's amendments of 7 December 2026). Beside the model's record, the record of a flat guess
 *  over the same sites (each site's guess the median of the other counts), and Spearman's rank correlation of the model
 *  against the counts, null where it cannot be taken (the amendments from wave 2). */
export interface Fit {
  sites: number;
  withinTwo: number;
  withinThree: number;
  bands: { under: number; sites: number; withinTwo: number }[];
  baseline: { withinTwo: number; withinThree: number };
  rank: number | null;
  how: string;
}

export interface MovementFile {
  asof: string;
  /** volume v means 2^(v/per) − 1 people a weekday: per is 14 */
  volume: { per: number };
  /** index 0 is null: a p tile's source bits 0 mean none; at most 64 (six bits) */
  sources: (MovementSource | null)[];
  /** index 0 is null: class 0 means none; at most 256 (a byte) */
  classes: (MovementClass | null)[];
  /** an empty object for a mode not yet fitted */
  fit: { walk: Fit | Record<string, never>; ride: Fit | Record<string, never> };
}

// ---- the env reading `movement` (L) ----------------------------------------------------------------------------------------

/** Multipliers by row for one mode now, and why; an empty object means every multiplier is one. */
export type ModeNow = Partial<Record<WeatherRow, number>> & { why?: string };

/** A coarse grid over the map. ratio, trust and from are base64 of w × h bytes, row by row from (x0, z0) in the map's frame
 *  (metres east and south), cell metres a side. A ratio byte is the present against the usual (`ratioOf`), a trust byte how far
 *  to believe it (`trustOf`); from: 0 nothing, 1 counters, 2 vehicles' fullness. */
export interface Field { x0: number; z0: number; cell: number; w: number; h: number; ratio: string; trust: string; from: string }

/** The present against the usual for a ratio byte b: 2^((b − 128) / 32), from a sixteenth (0) through one (128) to nearly
 *  sixteen (255), in steps of about 2% (the contract's amendments of 7 December 2026). */
export const ratioOf = (b: number) => 2 ** ((b - 128) / 32);
/** The ratio byte for a ratio, the nearest step, held to 0 to 255; zero or less is 0. */
export const ratioByte = (r: number) => (r > 0 ? Math.min(255, Math.max(0, Math.round(128 + 32 * Math.log2(r)))) : 0);
/** How far to believe a cell, 0 to 1, for a trust byte b: b / 255. */
export const trustOf = (b: number) => b / 255;
/** The trust byte for a trust from 0 to 1, held to 0 to 255. */
export const trustByte = (t: number) => Math.min(255, Math.max(0, Math.round(t * 255)));

export interface Pulse {
  /** a station's id in stations.json */
  station: string;
  t: number;
  /** people, fullness included */
  n: number;
  /** the vehicle's fullness against its usual; absent where the feed gives none */
  full?: number;
  why: string;
}

export interface MovementReading {
  t: number;
  day: 'weekday' | 'saturday' | 'sunday' | 'holiday';
  school: boolean;
  /** sunrise and sunset, hours of the local day */
  sun: [number, number];
  walk: ModeNow;
  ride: ModeNow;
  field: Partial<Record<Mode, Field>>;
  pulses: Pulse[];
}

/** What the page assumes with no reading at all: every multiplier one, no field, no pulses. */
export const NO_READING: Omit<MovementReading, 't' | 'day' | 'school' | 'sun'> = { walk: {}, ride: {}, field: {}, pulses: [] };
