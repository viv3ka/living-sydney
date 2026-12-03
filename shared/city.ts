/** The one place a city is defined. Values live in city.json so the Python bake reads the same file. */
import city from './city.json' with { type: 'json' };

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
  /** ISO 3166 country code; US-only services check it. */
  country: string;
  /** State or province, as people name it. */
  state: string;
  /** IODA (Georgia Tech) region code for internet reachability. */
  iodaRegion: number;
  /** Local networks whose routing is worth watching, e.g. { "AS3": "MIT" }. Empty turns the routing feed off. */
  networks: Record<string, string>;
  center: LatLon;
  bounds: Box;
  timeZone: string;
  locale: string;
  units: 'metric' | 'imperial';
  /** `runways`: opposite threshold pairs [id, lat, lon, id, lat, lon] (OurAirports); empty turns runway inference off. */
  airport: LatLon & { name: string; icao: string; elevationM: number; runways: [string, number, number, string, number, number][] };
  /** GPS height minus sea-level height here (geoid undulation, metres), for aircraft that report only GPS altitude. */
  geoidM: number;
  /** Maidenhead grid square for amateur-radio propagation. */
  radioGrid: string;
  /** Open water nearby: `near` for sea-surface temperature, `ships` for AIS, `region` for drifting ocean floats. */
  ocean: { name: string; near: Box; ships: Box; region: Box };
  /** Where harbour and tide observations are placed; `inner` is the sheltered water big ships are worth noticing in. */
  harbour: LatLon & { name: string; inner: { name: string; south: number; west: number; north: number; east: number } };
  /** Public transport operator, as people would name it. */
  transit: string;
  /** Ids of adapters written for another city: they stay in the code but are not loaded here. */
  retired?: string[];
  /** Placeholder for the search box. */
  searchHint: string;
  /** Data credits for the About panel: plain text, or [text, url] for a link. */
  credits: (string | [string, string])[];
  /** Provenance lines for buildings: `official` is shown inside the area of an official 3D model, `other` elsewhere. */
  buildingCredits: { official: string | null; other: string };
  opening: Omit<CityView, 'name'>;
  views: CityView[];
  waters: (LatLon & { name: string; hi: number })[];
}

export const CITY = city as City;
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
