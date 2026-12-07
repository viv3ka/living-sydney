/** The type of shared/movement/parameters.json and a small loader (docs/ACTIVE_TRAVEL_PLAN.md, "The contract"). Every value
 *  carries `src` and `standing`; one that no source the report trusts supports is null, with `why`, and `fallback` is what the
 *  code uses instead. `use` gives the one or the other, so a caller never mistakes a fallback for a measurement without
 *  asking (`isFallback`). A value a later workstream will fit from data is `pending`: null, naming that workstream in `fitBy`,
 *  with no fallback, so `use` gives null and nothing uses a guess in its place. */

/** How the research report read the source (research-methods.md, "How to read the citations"); `pending`, no source yet. */
export type Standing = 'F' | 'A' | 'S' | 'M' | 'X' | 'computed' | 'assumed' | 'pending';
export type Range = [number, number];
export type Value = number | number[] | string | { grade: number[]; kmh: number[] };

export interface Param<T extends Value = Value> {
  value: T | null;
  unit?: string;
  /** the source, and where in it */
  src: string;
  standing: Standing;
  /** why the value is null */
  why?: string;
  /** what the code uses when the value is null: a number, a list, or the name of the value to use in its place */
  fallback?: T | string;
  /** for a pending value: the workstream that fits it from data (none uses a fallback meanwhile) */
  fitBy?: string;
  note?: string;
}

export type Mode = 'walk' | 'ride';
/** The rows of weather multipliers a class of movement.json names. */
export type WeatherRow = 'commute' | 'utility' | 'recreation';
export type Condition = 'rain' | 'after-rain' | 'heat' | 'wind' | 'dark' | 'rain-light' | 'rain-heavy' | 'holiday';
export interface Multiplier extends Param<number | Range> {
  mode: Mode;
  rows: WeatherRow[];
  when: Condition;
  /** the band of the condition, [from, to); null for no upper bound */
  over?: [number, number | null];
  measure?: string;
}
type Day = { weekday: Param<number[]>; weekend: Param<number[]> };

export interface Parameters {
  about: string;
  asof: string;
  standings: Record<Standing, string>;
  speed: {
    walk: Record<'mean' | 'sd' | 'older' | 'olderSlow' | 'pram' | 'stairs', Param<number>> & { limits: Param<Range> };
    walkSlope: { k: Param<number>; offset: Param<number> };
    crowd: { free: Param<number>; gamma: Param<number>; jam: Param<number>; fruin: Param<number[]> };
    run: { mean: Param<number>; sd: Param<number>; limits: Param<Range> };
    ride: { cycleway: Param<number>; cyclewaySd: Param<number>; sharedPath: Param<number>; slope: Param<{ grade: number[]; kmh: number[] }>; cap: Param<number> };
    ebike: { flatGain: Param<number>; assistTo: Param<number>; slope: Param<{ grade: number[]; kmh: number[] }> };
    scooter: { cruise: Param<Range>; capVictoria: Param<number>; capNswSharedPath: Param<number>; capNswRoad: Param<number> };
  };
  reach: {
    /** exp(−βd), β per km, by the purpose of the trip */
    walkDecay: Record<'work' | 'shops' | 'food' | 'recreation' | 'bus' | 'lightRail' | 'school' | 'visitors', Param<number>>;
    rideDecay: Record<'work' | 'shops' | 'recreation', Param<number>>;
    betweenness: Record<'radius' | 'detour' | 'beta' | 'betaStationsJobs' | 'radiusCarParksJobs', Param<number>>;
    toTrain: Record<'scale' | 'shape' | 'median' | 'upperQuartile' | 'medianInner' | 'medianOuter' | 'limit', Param<number>>;
    toBusTram: Record<'mean' | 'median' | 'limit', Param<number>>;
    toMetroFerry: Param<number>;
    fromCentreStation: Param<number>;
  };
  /** the share of a station's or stop's passengers who arrive and leave on foot */
  onFoot: { trainFromHome: Param<number>; trainAllOrigins: Param<number>; busTram: Param<Range> };
  arrival: { delay: Param<number>; delaySd: Param<number>; lasts: Param<Range>; leave: Param<number>; throughStation: Param<number> };
  week: { weekendOverWeekday: Record<'commuterStreet' | 'retail' | 'nightlife' | 'commuterCycle' | 'recreationalPath', Param<number | Range>> };
  rhythms: Record<'commuter' | 'recreation' | 'retail' | 'nightlife', Day>;
  weather: Multiplier[];
  rideRainBands: { lightFrom: Param<number>; heavyFrom: Param<number> };
  rideTemperature: { k: Param<number>; best: Param<number>; recreationSensitivity: Param<Range> };
  signal: { cycleSydney: Param<number>; cycleMelbourne: Param<number>; clearanceAsGreen: Param<number> };
  keepLeft: Param<string>;
}

const STANDINGS = new Set<Standing>(['F', 'A', 'S', 'M', 'X', 'computed', 'assumed', 'pending']);
const isParam = (x: unknown): x is Param => !!x && typeof x === 'object' && 'src' in x && 'standing' in x;

/** Every leaf of the file with its path, `speed.walk.mean` or `weather.3`. */
export function leaves(p: unknown, at = ''): [string, Param][] {
  if (isParam(p)) return [[at, p]];
  if (Array.isArray(p)) return p.flatMap((x, i) => leaves(x, `${at}.${i}`));
  if (p && typeof p === 'object') return Object.entries(p).flatMap(([k, x]) => (k === 'standings' || k === 'about' || k === 'asof' ? [] : leaves(x, at ? `${at}.${k}` : k)));
  return [];
}

/** What is wrong with a parameters file, one line each; empty when it keeps the contract's rules. */
export function checkParameters(raw: unknown): string[] {
  const bad: string[] = [], r = raw as Partial<Parameters>;
  if (!r || typeof r !== 'object') return ['not an object'];
  for (const k of ['speed', 'reach', 'onFoot', 'arrival', 'week', 'rhythms', 'weather'] as const) if (!r[k]) bad.push(`${k}: missing`);
  for (const [at, p] of leaves(raw)) {
    if (!p.src?.trim()) bad.push(`${at}: no src`);
    if (!STANDINGS.has(p.standing)) bad.push(`${at}: standing ${p.standing}`);
    if (p.standing === 'pending') { if (p.value !== null || !p.why || !p.fitBy || p.fallback !== undefined) bad.push(`${at}: a pending value is null, with why and fitBy and no fallback`); }
    else if (p.value === null && (!p.why || p.fallback === undefined)) bad.push(`${at}: null without why and fallback`);
    if (p.value !== null && ['M', 'X', 'assumed'].includes(p.standing)) bad.push(`${at}: a value whose standing is ${p.standing} must be null`);
    if (p.value !== null && p.fallback !== undefined) bad.push(`${at}: a value with a fallback`);
  }
  for (const [name, day] of Object.entries(r.rhythms ?? {})) for (const [d, p] of Object.entries(day as Day)) {
    const v = p.value ?? (p.fallback as number[]); if (!Array.isArray(v) || v.length !== 24 || Math.abs(v.reduce((a, b) => a + b, 0) - 1) > 0.002) bad.push(`rhythms.${name}.${d}: not 24 shares summing to one`);
  }
  for (const [i, m] of (r.weather ?? []).entries()) if (!['walk', 'ride'].includes(m.mode) || !m.rows?.length || !m.when) bad.push(`weather.${i}: mode, rows and when`);
  return bad;
}

/** A parsed parameters file, checked; throws with every problem at once. */
export function parameters(raw: unknown): Parameters {
  const bad = checkParameters(raw); if (bad.length) throw new Error('shared/movement/parameters.json: ' + bad.join('; '));
  return raw as Parameters;
}

/** The file, loaded when asked for: the page bundles it apart, as it does the trait table. */
export const loadParameters = async () => parameters((await import('./parameters.json')).default);

/** The value, or the fallback where nobody can source it, or null for a pending value. A fallback that names another value
 *  is the caller's to follow. */
export const use = <T extends Value>(p: Param<T>): T | string | null => (p.value ?? p.fallback ?? null) as T | string | null;
export const isFallback = (p: Param) => p.value === null && p.fallback !== undefined;
export const isPending = (p: Param) => p.standing === 'pending';
