import type { CityEvent, Entity, EntityKind, EventKind } from '../../../shared/model.ts';
import { CITY } from '../../../shared/city.ts';

/** What can be switched on and off. Anything not listed here still exists in search and the feed. */
export interface Layer { id: string; name: string; group: 'Moving' | 'Harbor & sky' | 'Streets' | 'City life' | 'Nature' | 'World'; on: boolean; kinds?: EntityKind[]; events?: EventKind[]; icon: string; color: string; /** hide glyphs beyond this metres/pixel */ far: number;
  /** beyond this many metres per pixel, a small dot on the ground that buildings and trees hide, in place of a medallion */ dot?: number; note?: string; sources?: RegExp; notSources?: RegExp;
  /** Cities, states or countries the layer is offered in (as an adapter's `where`); unset, everywhere. */
  where?: string[] }
const HERE = new Set([CITY.id, CITY.stateCode, CITY.country]);
export const LAYERS: Layer[] = ([
  // ids stay as they were so saved layer choices carry over; Boston's subway, trolleys, commuter rail and Amtrak fall in the same two
  { id: 'commuter', name: 'Trains', group: 'Moving', on: true, kinds: ['suburban', 'intercity', 'commuter', 'amtrak'], icon: 'train', color: '#F6891F', far: 99 },
  { id: 'trams', name: 'Trams', group: 'Moving', on: true, kinds: ['tram'], icon: 'train', color: '#78BE20', far: 99, where: ['AU-VIC'] },
  { id: 'rail', name: 'Metro & light rail', group: 'Moving', on: true, kinds: ['metro', 'subway', 'lightrail'], icon: 'train', color: '#168388', far: 99, where: ['boston', 'AU-NSW'] },
  { id: 'bus', name: 'Buses', group: 'Moving', on: true, kinds: ['bus', 'silverline', 'shuttle'], icon: 'bus', color: '#00B5EF', far: 99 },
  { id: 'air', name: 'Aircraft', group: 'Moving', on: true, kinds: ['aircraft', 'helicopter'], icon: 'plane', color: '#7d9db5', far: 99 },
  { id: 'sea', name: 'Ferries & vessels', group: 'Moving', on: true, kinds: ['ferry', 'vessel'], icon: 'boat', color: '#2f86a6', far: 99 },
  { id: 'traffic', name: 'Ambient traffic', group: 'Moving', on: true, icon: 'car', color: '#8d8a86', far: 99, note: 'simulated' },
  // People on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, "Layers"): drawn from a baked city's p tiles, so offered in a city
  // whose meta.json lists them and taken out in any other (live/people-layers.ts). Decision 2: `on` and `name` here.
  { id: 'walking', name: 'People on foot', group: 'Moving', on: true, icon: 'walk', color: '#8a7f6f', far: 99, note: 'simulated' },
  { id: 'riding', name: 'People riding', group: 'Moving', on: true, icon: 'bike', color: '#6f7f8a', far: 99, note: 'simulated' },
  { id: 'stations', name: 'Stations', group: 'Moving', on: true, kinds: ['station'], icon: 'T', color: '#3a3f45', far: 5.5 },
  { id: 'transitalerts', name: 'Transit alerts', group: 'Moving', on: true, events: ['transit-alert', 'elevator-outage'], icon: 'alert', color: '#d98a2b', far: 4 },
  { id: 'buoys', name: 'Buoys, tides & currents', group: 'Harbor & sky', on: true, kinds: ['buoy', 'gauge'], icon: 'wave', color: '#3f8fa8', far: 14 },
  { id: 'marine', name: 'Notices to mariners', group: 'Harbor & sky', on: true, events: ['marine', 'port-call', 'bridge'], icon: 'anchor', color: '#4d6f8f', far: 7 },
  { id: 'sky', name: 'Sky & satellites', group: 'Harbor & sky', on: true, events: ['astronomy', 'satellite-pass', 'launch'], icon: 'star', color: '#8f86c9', far: 99 },
  { id: 'weatheralerts', name: 'Weather alerts', group: 'Harbor & sky', on: true, events: ['weather-alert', 'flood', 'lightning', 'emergency-alert'], icon: 'alert', color: '#c9574d', far: 99 },
  { id: 'radar', name: 'Precipitation radar', group: 'Harbor & sky', on: false, icon: 'cloud', color: '#5b93c9', far: 99 },
  { id: 'cameras', name: 'Public webcams', group: 'Harbor & sky', on: true, kinds: ['camera'], icon: 'camera', color: '#4f5a63', far: 5 },
  { id: 'roads', name: 'Closures & incidents', group: 'Streets', on: true, events: ['traffic', 'road-closure', 'snow-emergency', 'flight-delay'], icon: 'cone', color: '#d9772b', far: 6 },
  { id: 'speed', name: 'Observed road speeds', group: 'Streets', on: true, kinds: ['roadsegment', 'sign'], icon: 'car', color: '#9a9a4d', far: 99 },
  { id: 'construction', name: 'Street work & construction', group: 'Streets', on: false, events: ['construction', 'public-works'], icon: 'cone', color: '#c9a23f', far: 3.2 },
  { id: 'bikes', name: 'Bike share docks', group: 'Streets', on: true, kinds: ['bikeshare'], icon: 'bike', color: '#2f7fc1', far: 1.4 },
  { id: 'ev', name: 'EV charging & parking', group: 'Streets', on: false, kinds: ['ev', 'parking'], events: ['parking', 'street-cleaning'], icon: 'bolt', color: '#4a9a6a', far: 3.5 },
  { id: 'crashes', name: 'Past crashes', group: 'Streets', on: false, events: ['crash'], icon: 'dot', color: '#a35b4d', far: 5, note: 'historical' },
  { id: 'counters', name: 'Bike & traffic counters', group: 'Streets', on: false, kinds: ['sensor'], icon: 'dot', color: '#7f8a5d', far: 5, sources: /count/, notSources: /^com-transport-activity/ },
  // Melbourne's walking and riding counters: the City's pedestrian counters and count lines, and Casey's street counters
  { id: 'people', name: 'Walking and riding counters', group: 'Streets', on: true, kinds: ['sensor'], icon: 'walk', color: '#6f8a4d', far: 2.5, dot: 0.7, note: 'delayed', sources: /^(com-pedestrian|com-transport-activity|casey-pedestrian)/, where: ['melbourne'] },
  // every link coloured by its flow now, for a reader who wants the estimate without the figures: offered where a city has p tiles
  { id: 'active-flow', name: 'Walking and riding, estimated', group: 'Streets', on: false, icon: 'walk', color: '#8a6f4d', far: 99, note: 'estimated' },
  { id: 'sports', name: 'Games & matches', group: 'City life', on: true, events: ['sports'], icon: 'ball', color: '#c9574d', far: 16 },
  { id: 'stage', name: 'Concerts, theater & film', group: 'City life', on: true, events: ['concert', 'theater', 'film', 'fireworks', 'parade', 'festival'], icon: 'note', color: '#b0568f', far: 6 },
  { id: 'culture', name: 'Museums, talks & campus', group: 'City life', on: false, events: ['museum', 'lecture', 'university'], icon: 'book', color: '#6f7fb8', far: 4 },
  { id: 'community', name: 'Neighborhood events & markets', group: 'City life', on: false, events: ['community', 'market', 'demonstration', 'news', 'other'], icon: 'flag', color: '#5f9a7a', far: 4, notSources: /osm/ },
  { id: 'venues', name: 'Venues', group: 'City life', on: true, kinds: ['venue'], icon: 'venue', color: '#8a6f5a', far: 1.5 },
  { id: 'art', name: 'Public art', group: 'City life', on: false, kinds: ['art'], icon: 'art', color: '#b88a4d', far: 3 },
  // from the wiki (live/graffiti.ts), and taken out where the city's server knows of none
  { id: 'graffiti', name: 'Graffiti', group: 'City life', on: true, icon: 'art', color: '#d8559c', far: 99 },
  { id: '311', name: '311 requests', group: 'City life', on: false, events: ['311'], icon: 'dot', color: '#4f8fb8', far: 5 },
  { id: 'dev', name: 'Development & permits', group: 'City life', on: false, events: ['development', 'permit', 'business'], icon: 'crane', color: '#b8864d', far: 5 },
  { id: 'meetings', name: 'Public meetings', group: 'City life', on: false, events: ['public-meeting'], icon: 'gavel', color: '#6d6f7a', far: 8 },
  { id: 'outages', name: 'Outages & water mains', group: 'City life', on: true, events: ['power-outage', 'water-main', 'internet-outage'], icon: 'bolt', color: '#d98a2b', far: 14 },
  { id: 'safety', name: 'Published safety reports', group: 'City life', on: false, events: ['crime-report', 'fire-report'], icon: 'dot', color: '#7a7f88', far: 30, note: 'historical' },
  { id: 'wildlife', name: 'Wildlife sightings', group: 'Nature', on: false, kinds: ['wildlife'], events: ['wildlife'], icon: 'bird', color: '#5f8f4d', far: 12 },
  { id: 'air-sensors', name: 'Weather & environment sensors', group: 'Nature', on: false, kinds: ['sensor'], events: ['water-quality', 'air-quality', 'earthquake'], icon: 'sensor', color: '#5f9a9a', far: 24, notSources: /count/ },
  { id: 'infra', name: 'Internet & radio', group: 'World', on: false, kinds: ['radio', 'satellite', 'place', 'other'], events: ['other'], icon: 'sensor', color: '#7a6fb0', far: 24, sources: /./ },
] as Layer[]).filter((l) => !l.where || l.where.some((p) => HERE.has(p)));
const eMap = new Map<string, Layer[]>(), vMap = new Map<string, Layer[]>();
for (const l of LAYERS) { for (const k of l.kinds ?? []) eMap.set(k, [...(eMap.get(k) ?? []), l]); for (const k of l.events ?? []) vMap.set(k, [...(vMap.get(k) ?? []), l]); }
const choose = (ls: Layer[] | undefined, src: string) => ls?.find((l) => (!l.sources || l.sources.test(src)) && (!l.notSources || !l.notSources.test(src)));
export const layerOfEntity = (e: Entity) => choose(eMap.get(e.kind), e.source);
export const layerOfEvent = (e: CityEvent) => choose(vMap.get(e.kind), e.source);
/** how each layer starts, before anyone's own choices */ export const STARTS: Record<string, boolean> = Object.fromEntries(LAYERS.map((l) => [l.id, l.on]));
const KEY = 'lb.layers';
try { const s = JSON.parse(localStorage.getItem(KEY) ?? '{}'); for (const l of LAYERS) if (l.id in s) l.on = !!s[l.id]; } catch { /* private mode */ }
export const layer = (id: string) => LAYERS.find((l) => l.id === id)!;
export const saveLayers = () => { try { localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(LAYERS.map((l) => [l.id, l.on])))); } catch { /* ignore */ } };
