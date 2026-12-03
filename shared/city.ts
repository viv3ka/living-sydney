/** The one place a city is defined. Values live in city.json so the Python bake reads the same file. */
import city from './city.json' with { type: 'json' };

export interface LatLon { lat: number; lon: number }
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
  center: LatLon;
  bounds: { south: number; west: number; north: number; east: number };
  timeZone: string;
  locale: string;
  units: 'metric' | 'imperial';
  airport: LatLon & { name: string };
  /** Where harbour and tide observations are placed; `inner` is the sheltered water big ships are worth noticing in. */
  harbour: LatLon & { name: string; inner: { name: string; south: number; west: number; north: number; east: number } };
  /** Public transport operator, as people would name it. */
  transit: string;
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

const metric = CITY.units === 'metric';
/** Air temperature, no unit letter: "21°". */
export const fTemp = (c: number) => `${Math.round(metric ? c : c * 1.8 + 32)}°`;
/** A temperature difference: "6°". */
export const fTempDiff = (c: number) => `${Math.round(metric ? c : c * 1.8)}°`;
/** Wind and vehicle speeds for the public: km/h or mph. */
export const fSpeed = (mps: number) => (metric ? `${Math.round(mps * 3.6)} km/h` : `${Math.round(mps * 2.237)} mph`);
/** Building and ground heights. */
export const fHeight = (m: number) => (metric ? `${Math.round(m)} m` : `${Math.round(m * 3.281)} ft`);
/** Water levels and tide heights. */
export const fWater = (m: number) => (metric ? `${m.toFixed(2)} m` : `${(m / 0.3048).toFixed(1)} ft`);
/** A small water-level margin in words. */
export const nearWater = metric ? 'within 15 cm of' : 'within half a foot of';
