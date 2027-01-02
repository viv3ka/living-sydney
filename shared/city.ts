/** The one place code gets its city from. Each city is defined in shared/cities/<id>.json, which the Python bake reads too;
 *  CITY in the environment picks one, sydney when unset (docs/CITIES.md). */
import city from './cities/chosen.ts';
export { CITY_ID, DEFAULT_CITY } from './cities/chosen.ts';

export interface LatLon { lat: number; lon: number }
export interface Box { south: number; west: number; north: number; east: number }
export interface CityView extends LatLon { name: string; dist: number; az: number; tilt: number }
export interface City {
  id: string;
  /** Product name, e.g. "Living Sydney". */
  name: string;
  /** The city's own name, as OpenStreetMap labels it. */
  place: string;
  /** The area the miniature covers, e.g. "Greater Sydney". */
  region: string;
  /** Words that mark a news or hazard item as local (earthquake titles, for instance). */
  regionWords: string[];
  /** ISO 3166 country code; US-only services check it, and adapters that name it (`where`) load here. */
  country: string;
  /** State or province, as people name it. */
  state: string;
  /** The state's ISO 3166-2 code ("AU-NSW"): adapters that name it (`where`) load here. */
  stateCode: string;
  /** IODA (Georgia Tech) region code for internet reachability. Unset, the IODA feed says so and retries (`setting`). */
  iodaRegion?: number;
  /** Local networks whose routing is worth watching, e.g. { "AS3": "MIT" }. Empty turns the routing feed off. */
  networks: Record<string, string>;
  center: LatLon;
  bounds: Box;
  timeZone: string;
  locale: string;
  units: 'metric' | 'imperial';
  /** Which side of the road traffic keeps to; unset, the right (Boston's). The ground's street cars keep to it. */
  drive?: 'left' | 'right';
  /** `runways`: opposite threshold pairs [id, lat, lon, id, lat, lon] (OurAirports); empty turns runway inference off. */
  airport: LatLon & { name: string; icao: string; elevationM: number; runways: [string, number, number, string, number, number][] };
  /** GPS height minus sea-level height here (geoid undulation, metres), for aircraft that report only GPS altitude; unset, none
   *  is taken off. */
  geoidM?: number;
  /** Planetary K index from which aurora may reach this city's horizon: about 6 at Boston's geomagnetic latitude, 7 at Sydney's. Default 6. */
  auroraKp?: number;
  /** Maidenhead grid square for amateur-radio propagation. */
  radioGrid: string;
  /** Open water nearby: `near` for sea-surface temperature, `ships` for AIS, `region` for drifting ocean floats. Unset, the
   *  sea feeds say so and retry, and the sea's own stories are left out. */
  ocean?: { name: string; near: Box; ships: Box; region: Box };
  /** Where harbour and tide observations are placed; `inner` is the sheltered water big ships are worth noticing in. */
  /** `tideLagMin`: how long after the open sea outside the harbour's gauge turns (see the sea-state adapter). Where the tide
   *  comes through a narrow entrance into a bay: `tideAt`, the open-sea point the model is read at (unset: the harbour's latitude
   *  on the west edge of `ocean.near`); `tideLagLowMin`, the lag of low water when it differs from high water's (`tideLagMin`);
   *  and `tideRange`, the gauge's range as a share of the model's (unset: 1). */
  harbour?: LatLon & {
    name: string; tideLagMin?: number; tideAt?: LatLon; tideLagLowMin?: number; tideRange?: number;
    inner: { name: string; south: number; west: number; north: number; east: number };
  };
  /** The city's region in Australia's National Electricity Market ("NSW1"), for the grid reading. */
  nemRegion?: string;
  /** The fire authority's district for this city, as its fire danger feed names it (NSW Rural Fire Service: "Greater Sydney Region"). */
  fireDistrict?: string;
  /** Regions whose pasture growth is followed (the aussiegrass adapter): `file` is AussieGRASS's path for one, `where` how a
   *  sentence places it ("in Wyndham"), and the position open grassland inside it, where the story is shown. */
  pasture?: (LatLon & { name: string; where: string; file: string })[];
  /** Public transport operator, as people would name it. */
  transit?: string;
  /** What a link preview says after "A living, real-time miniature of <region>:". Say only what is live. */
  blurb?: string;
  /** Airlines and cargo carriers with services through the airport, by ICAO code: the only aircraft shown when a source says
   *  nothing of owners or privacy flags (adsb.lol). Leave out any operator that also flies ambulance, police or military work
   *  (Pel-Air and Toll Aviation, for two). */
  carriers?: string[];
  /** Cargo ports, with IMF PortWatch's id and position for each; none turns the port-call feed off. */
  ports?: (LatLon & { name: string; portwatch: string })[];
  /** Ships that sail no more, moored as museums: drawn where they lie (the centre of their outline in OpenStreetMap, where it
   *  maps them as `building=ship`) with their bow to `heading`, as web/src/live/models.ts's `model`, `length` metres long. */
  hulks?: (LatLon & { id: string; name: string; model: string; type: string; heading: number; length: number; wikidata?: string })[];
  /** Swimming pools and ocean baths drawn whole (web/src/engine/pools.ts): the ground cut away round them and water with a
   *  floor under it. Outlines are OpenStreetMap's ways; levels, depths and floors are estimated from photographs. */
  pools?: PoolSite[];
  /** Stretches of the map's edge where low ground runs on, off the map, down to the sea: a rising sea comes in over them
   *  (web/src/engine/reach.ts). `from` and `to` are longitudes on the north and south edges, latitudes on the east and west. */
  seaBeyond?: { edge: 'north' | 'south' | 'east' | 'west'; from: number; to: number; sea: string }[];
  /** Where the city's form comes from, as one clause for the About panel. */
  form?: string;
  /** This city's own code repository; the About panel links it and its issues when set. */
  repo?: string;
  /** Squares worth a label, by the start of their names, where a city has far more squares than anyone knows. Unset labels them all. */
  squares?: string[];
  /** Placeholder for the search box. */
  searchHint?: string;
  /** Data credits for the About panel: plain text, or [text, url] for a link. */
  credits: (string | [string, string])[];
  /** Provenance lines for buildings: `official` is shown inside the area of an official 3D model, `other` elsewhere. */
  buildingCredits?: { official: string | null; other: string };
  opening: Omit<CityView, 'name'>;
  views: CityView[];
  waters: (LatLon & { name: string; hi: number })[];
  /** The fireworks in the Light panel; unset, the panel does not offer them. `sites` are where shells go up from: barges, or a
   *  structure whose top is `up` metres above the sea. `bridge` is an arch dressed for the night, with fountains of flame along its
   *  top, a curtain of sparks falling from its deck and a peace sign hung under its crown: the middle of its span, the bearing it runs along, and in metres its `span`, how
   *  high its `crown` stands, how far its top chord would `fall` from there to the ends, the crown's `under` side, its `deck`, and
   *  the `gap` between its two trusses, the deck's `width`; `pylons`, if it has them, stand `from` metres either
   *  way along it, `gap` apart across it and `top` high, and are lit amber by night, those on the far side red for the show. `view` is where to watch from; unset, the opening view. */
  fireworks?: { sites: (LatLon & { up?: number })[]; bridge?: LatLon & { bearing: number; span: number; crown: number; fall: number; under: number; deck: number; gap: number; width: number; pylons?: { from: number; top: number; gap: number } }; view?: Omit<CityView, 'name'> };
  /** Rivers of still, silty water: brown looked down on, the sky's colour looked along, with stones in the upper shallows; drawn apart from the bay's blue-green (web/src/engine/water.ts).
   *  `line` runs [lon, lat] from the mouth upstream (OpenStreetMap's, thinned to 12 m); `widths` gives [metres from the mouth, width],
   *  joined smoothly and the last kept to the end, and water within half of it is the river's, and over the first `mouth` metres it gives way to the bay's.
   *  Unset, it does not: the river's branches and docks, which are listed each with a line of its own, meet the river and not the bay. */
  rivers?: { name: string; widths: [number, number][]; mouth?: number; line: [number, number][] }[];
  /** The city's own season (docs/NATURAL_WORLD_PLAN.md, door 3). Each tree keeps its leaves unless its row in the trait table
   *  (shared/nature/trees.json) says it is deciduous, and then it is bare in that row's months; it flowers and turns in that
   *  row's months too. Unset, the city keeps Boston's season: all but a hashed seventh of its trees deciduous on one northern
   *  curve (`phenology` in web/src/engine/sky.ts), and its grass on the same. */
  season?: {
    /** How green the grass is in each month, January first, from 1 (green) to 0 (dormant), read at mid-month and joined smoothly. */
    grass: number[];
    /** The trees no row names are drawn from these: trait keys (a species' key, or a genus's) and their weights, by where the
     *  tree stands. A key the table lacks falls back to its genus's row, then to a plain evergreen. */
    mix: TreeMix;
    /** Where the grass curve and the weights come from. */
    note?: string;
  };
  /** How the people drawn are dressed (web/src/engine/people-gl.ts): `dark` in black and charcoal with long sleeves and trousers on many;
   *  unset, in pale summer clothes, short sleeves and shorts on most. */
  wardrobe?: 'dark';
}
/** One place to swim: `deck` is its level in metres above the sea, `pad` how far its deck runs out from the water, `ocean` one
 *  filled by the sea, in a reef the tide covers; `rail` a rail along its seaward wall, steel or a chain between posts; `bank`
 *  how many metres the rock takes to climb to the ground behind it; `rocks` boulders: metres east and north of the pool's middle,
 *  length, width, height, and bearing of the length anticlockwise from east; `boardwalk` Wylie's timber one, and `stand` the outline (front
 *  edge first) of a grandstand to build in place of the block the bake raised there. */
export interface PoolSite {
  id: string; name: string; deck: number; pad: number; ocean?: boolean; rail?: 'steel' | 'chain'; bank?: number; rocks?: [number, number, number, number, number, number][]; boardwalk?: boolean; stand?: [number, number][];
  basins: PoolBasin[];
}
/** `way` is OpenStreetMap's; `ring` its outline (longitude, latitude), left open; `deep` the depth at the shallow end and the deep. */
export interface PoolBasin { way: number; floor: 'tiles' | 'white' | 'rock' | 'sand'; deep: [number, number]; lanes?: number; ropes?: boolean; blocks?: boolean; boom?: boolean; ring: [number, number][] }
/** Default mixes of trees by where a tree stands, as the bake records it (tools/bake/tree_hook.py): `any` for a setting without a
 *  list of its own, and where the bake recorded none. (A city baked before the bake recorded settings draws as it always did.) */
export interface TreeMix { any: Record<string, number>; bush?: Record<string, number>; park?: Record<string, number>; street?: Record<string, number> }

export const CITY = city as City;
/** A setting a city may not have yet (shared/cities/<id>.json): its value, or an error naming it, for a source that needs it. */
export function setting<K extends keyof City>(k: K): NonNullable<City[K]> {
  const v = CITY[k]; if (v == null) throw new Error(`no ${k} in shared/cities/${CITY.id}.json`); return v as NonNullable<City[K]>;
}
export const SOUTHERN = CITY.center.lat < 0;
/** Several sources (NWS, RCC-ACIS, AirNow, FAA) cover the United States only. */
export const IN_US = CITY.country === 'US';

const metric = CITY.units === 'metric';
/** Air temperature, no unit letter: "21°". */
export const fTemp = (c: number) => `${Math.round(metric ? c : c * 1.8 + 32)}°`;
/** A temperature difference: "6°". */
export const fTempDiff = (c: number) => `${Math.round(metric ? c : c * 1.8)}°`;
/** Sea temperatures move slowly, so to a tenth of a degree: "21.4°", and differences: "1.8°". */
export const fSea = (c: number) => `${(metric ? c : c * 1.8 + 32).toFixed(1)}°`;
export const fSeaDiff = (c: number) => `${(metric ? c : c * 1.8).toFixed(1)}°`;
/** Wind and vehicle speeds for the public: km/h or mph. */
export const fSpeed = (mps: number) => (metric ? `${Math.round(mps * 3.6)} km/h` : `${Math.round(mps * 2.237)} mph`);
/** Building and ground heights. */
export const fHeight = (m: number) => (metric ? `${Math.round(m)} m` : `${Math.round(m * 3.281)} ft`);
/** Water levels and tide heights. */
export const fWater = (m: number) => (metric ? `${m.toFixed(2)} m` : `${(m / 0.3048).toFixed(1)} ft`);
/** A small water-level margin in words. */
export const nearWater = metric ? 'within 15 cm of' : 'within half a foot of';
