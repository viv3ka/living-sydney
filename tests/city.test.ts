import { describe, expect, it } from 'vitest';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { loadAdapters, loadRegistry, ROOT } from '../server/src/core/load.ts';
import { BAKED, SEA_NORMALS } from '../server/src/core/paths.ts';
import { sunMoon, phenology } from '../web/src/engine/sky.ts';
import { toLat, toLon, toX, toZ } from '../shared/geo.ts';
import { Path, aircraftModel, skyY } from '../web/src/live/fleet.ts';
import { decodeHeight, decodeTile } from '../web/src/engine/codec.ts';
import { LAYERS, layerOfEvent } from '../web/src/live/layers.ts';
import { Intelligence } from '../server/src/intel/engine.ts';
import { Store } from '../server/src/core/store.ts';
import type { CityEvent, Entity } from '../shared/model.ts';
import { CITY, CITY_ID, DEFAULT_CITY, type City } from '../shared/city.ts';
import { belongsHere, isPlace, type Adapter } from '../server/src/core/adapter.ts';

/** What Sydney loads. Change it only to add or remove a source of Sydney's on purpose. */
const SYDNEY_SOURCES = ['aemo-grid', 'air-quality', 'aircraft', 'aishub', 'aisstream', 'argo-floats', 'asos', 'astronomy', 'aussiegrass', 'celestrak', 'cloudflare-radar', 'ebird', 'here-flow', 'here-incidents', 'hulks', 'inaturalist', 'ioda', 'jpl-close-approaches', 'livetraffic-hazards', 'nsw-rfs-fire-danger', 'nsw-rfs-incidents', 'nsw-ses-warnings', 'open-charge-map', 'openaq', 'openwaters', 'osm-changesets', 'peeringdb', 'portwatch', 'predicthq', 'purpleair', 'radiosondes', 'ripe-atlas', 'ripestat-bgp', 'sea-mammals', 'sea-state', 'sea-temp', 'seismographs', 'sensor-community', 'space-weather', 'tfnsw-alerts', 'tfnsw-buses', 'tfnsw-ferries', 'tfnsw-lightrail', 'tfnsw-metro', 'tfnsw-trains', 'ticketmaster', 'tomtom-flow', 'tomtom-incidents', 'usgs-earthquakes', 'weather-forecast', 'weather-now', 'wikidata-ships', 'wikipedia-edits', 'wspr'];

describe('registry', async () => {
  // every adapter in the code, wherever it belongs: Boston's wait in the code as models, their records in registry/boston
  const reg = loadRegistry(), ad = await loadAdapters(undefined, { all: true }), here = await loadAdapters(), on = (a: Adapter) => [a.where ?? []].flat();
  // where each adapter may be described: the cities defined in shared/cities, and Boston's archive
  const homes = [...readdirSync(ROOT + 'shared/cities').filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(ROOT + 'shared/cities/' + f, 'utf8')) as City), { id: 'boston', stateCode: 'US-MA', country: 'US' }];
  const records = new Map(homes.map((c) => [c.id, new Set(loadRegistry(c.id).map((r) => r.id))]));
  it('has unique ids and required fields', () => { expect(new Set(reg.map((r) => r.id)).size).toBe(reg.length); const bad = reg.filter((r) => !r.name || !r.provider || !r.license || !['live', 'near-real-time', 'scheduled', 'historical', 'static', 'simulated'].includes(r.class) || !['integrated', 'needs-key', 'baked', 'verified', 'restricted', 'unavailable', 'rejected'].includes(r.status)); expect(bad.map((r) => r.id)).toEqual([]); });
  it('describes every adapter in the registry of a place it belongs to', () => { const fits = (a: Adapter, c: { id: string; stateCode: string; country: string }) => !on(a).length || on(a).some((p) => [c.id, c.stateCode, c.country].includes(p)); expect(ad.filter((a) => !homes.some((c) => fits(a, c) && records.get(c.id)!.has(a.id))).map((a) => a.id)).toEqual([]); });
  // A public city's registry describes every adapter it loads (the Sources panel lists the registry). A city still being built
  // is shown what is missing instead; add it to PUBLIC when it goes live.
  const PUBLIC = ['sydney'], missing = here.filter((a) => !records.get(CITY.id)!.has(a.id)).map((a) => a.id);
  if (PUBLIC.includes(CITY.id) || !missing.length) it('describes every adapter it loads', () => expect(missing).toEqual([]));
  else it.todo(`describes every adapter it loads: ${missing.length} have no record in registry/${CITY.id} yet (${missing.join(', ')})`);
  // Sydney is live: an adapter added for another city that forgets to say where it belongs would load here too
  it.runIf(CITY.id === 'sydney')('loads the sources Sydney ran on 4 December 2026, and no others', () => expect(here.map((a) => a.id).sort()).toEqual(SYDNEY_SOURCES));
  it('keeps no record of an adapter that belongs elsewhere', () => { const away = new Set(ad.filter((a) => !belongsHere(a)).map((a) => a.id)); expect(reg.filter((r) => away.has(r.id)).map((r) => r.id)).toEqual([]); });
  it('never claims an integration that has no adapter', () => { const ids = new Set(ad.map((a) => a.id)); expect(reg.filter((r) => r.status === 'integrated' && !ids.has(r.id) && !ids.has((r.adapter ?? '').split(/[\s,\n]/)[0])).map((r) => r.id)).toEqual([]); });
  it('requires keys for everything marked needs-key', () => { expect(reg.filter((r) => r.status === 'needs-key').map((r) => r.id).filter((id) => { const a = ad.find((x) => x.id === id); return a && !a.requires?.length; })).toEqual([]); });
  it('names the places adapters belong to as a city id, a state code or a country code', () => expect(ad.filter((a) => !on(a).every(isPlace)).map((a) => a.id)).toEqual([]));
  it('loads no adapter written for Boston, and New South Wales\'s only in New South Wales', () => {
    expect(here.filter((a) => on(a).includes('boston')).map((a) => a.id)).toEqual([]);
    expect(here.filter((a) => on(a).includes('AU-NSW')).length > 0).toBe(CITY.stateCode === 'AU-NSW');
  });
  it('polls no faster than every 4 seconds', () => expect(ad.filter((a) => a.poll && a.intervalMs < 4000).map((a) => a.id)).toEqual([]));
});

describe('city definitions', () => {
  const dir = ROOT + 'shared/cities/', defs = readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => [f, JSON.parse(readFileSync(dir + f, 'utf8'))] as [string, City]);
  it('include the city chosen when CITY is unset, and the one chosen now', () => expect(defs.map(([f]) => f)).toEqual(expect.arrayContaining([DEFAULT_CITY + '.json', CITY_ID + '.json'])));
  for (const [f, c] of defs) it(`${f} has what every city needs`, () => {
    expect(c.id + '.json').toBe(f); expect(c.id).toMatch(/^[a-z][a-z0-9-]*$/);
    for (const k of ['name', 'place', 'region', 'state', 'locale'] as const) expect(typeof c[k], k).toBe('string');
    expect(c.country).toMatch(/^[A-Z]{2}$/); expect(isPlace(c.stateCode) && c.stateCode.startsWith(c.country + '-')).toBe(true);
    expect(['metric', 'imperial']).toContain(c.units); expect(() => new Intl.DateTimeFormat('en', { timeZone: c.timeZone })).not.toThrow();
    const b = c.bounds, inside = (p: { lat: number; lon: number }) => p.lat > b.south && p.lat < b.north && p.lon > b.west && p.lon < b.east;
    expect(b.south < b.north && b.west < b.east && inside(c.center) && inside(c.opening)).toBe(true);
    expect(c.airport.icao).toMatch(/^[A-Z]{4}$/); expect(Array.isArray(c.airport.runways)).toBe(true); expect(c.radioGrid).toMatch(/^[A-R]{2}\d\d$/);
    for (const k of ['regionWords', 'credits', 'views', 'waters'] as const) expect(Array.isArray(c[k]), k).toBe(true);
    expect(typeof c.networks).toBe('object');
  });
});

describe('sky', () => {
  // Boston's almanac checks the ephemeris itself; the Sydney solstice checks that the city's own sky follows from the config
  it('puts the sun where the almanac says', () => { const B = [42.3554, -71.0605] as const, rise = sunMoon(Date.parse('2026-11-30T06:54:00-05:00'), ...B).sun.alt, set = sunMoon(Date.parse('2026-11-30T16:13:00-05:00'), ...B).sun.alt; expect(Math.abs(rise + 0.8)).toBeLessThan(1); expect(Math.abs(set + 0.8)).toBeLessThan(1); const noon = sunMoon(Date.parse('2026-06-21T12:46:00-04:00'), ...B).sun; expect(noon.alt).toBeCloseTo(71.1, 0); expect(noon.az).toBeGreaterThan(176); expect(noon.az).toBeLessThan(184); });
  it.runIf(CITY.id === 'sydney')('puts the midsummer noon sun high in the north over Sydney', () => { const s = sunMoon(Date.parse('2026-12-21T12:53:00+11:00')).sun; expect(s.alt).toBeCloseTo(79.6, 0); expect(Math.min(s.az, 360 - s.az)).toBeLessThan(8); });
  it('knows the moon phase', () => { expect(sunMoon(Date.parse('2026-11-24T14:54:00Z')).illum).toBeGreaterThan(0.98); expect(sunMoon(Date.parse('2026-12-09T00:52:00Z')).illum).toBeLessThan(0.03); });
  // Boston's curve, for a city with no season of its own; Sydney's and Melbourne's trees follow their trait rows (tests/trees.test.ts)
  it('turns Boston\'s leaves in autumn and drops them by winter', () => { const d = (m: number, day: number) => Date.UTC(2026, m, day); expect(phenology(d(6, 1)).leaf).toBe(1); expect(phenology(d(9, 20)).autumn).toBeGreaterThan(0.8); expect(phenology(d(11, 5)).leaf).toBeLessThan(0.05); });
});

describe('geometry', () => {
  it('round-trips coordinates', () => { expect(toLon(toX(-71.0052))).toBeCloseTo(-71.0052, 9); expect(toLat(toZ(42.3643))).toBeCloseTo(42.3643, 9); });
  it('projects onto a path and back', () => { const p = new Path(Float32Array.from([0, 0, 5, 0, 100, 0, 5, 1, 100, 100, 9, 0])); expect(p.len).toBe(200); const [s, d] = p.project(50, 4); expect(s).toBeCloseTo(50); expect(d).toBeCloseTo(4); const o = p.at(150, { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }); expect([o.x, o.z, o.y]).toEqual([100, 50, 7]); });
  it('picks plausible aircraft', () => { expect(aircraftModel('B789')).toBe('wide'); expect(aircraftModel('A321')).toBe('narrow'); expect(aircraftModel('E75L')).toBe('regional'); expect(aircraftModel('', 'A7')).toBe('heli'); expect(skyY(200)).toBe(200); expect(skyY(10000)).toBeLessThan(2500); });
  it('gives every switchable event a layer', () => { expect(layerOfEvent({ kind: 'sports', source: 'x' } as any)?.id).toBe('sports'); expect(new Set(LAYERS.map((l) => l.id)).size).toBe(LAYERS.length); });
});

const city = BAKED, baked = existsSync(city + '/meta.json'), meta = baked ? JSON.parse(readFileSync(city + '/meta.json', 'utf8')) : null;
describe.runIf(baked)('baked city', () => {
  it('lists only tiles that exist', () => { for (const k of ['g', 'b', 'm', 't', 'f', 'l']) { const have = new Set(readdirSync(`${city}/${k}`)); expect(meta.tiles[k].filter(([x, y]: number[]) => !have.has(`${x}_${y}.bin.gz`))).toEqual([]); } });
  it('decodes tiles into geometry inside their own bounds', () => { const z = gunzipSync(readFileSync(city + '/b/0_0.bin.gz')), { s } = decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer); let far = 0; for (let i = 0; i < s.p.length; i += 4) far = Math.max(far, Math.abs(s.p[i] / 16)); expect(far).toBeGreaterThan(450); expect(far).toBeLessThan(1200); expect(Math.max(...Array.from(s.i.subarray(0, 3000) as Uint16Array))).toBeLessThan(s.p.length / 4); });
});

/** Luna Park's entrance in a building tile: how high its pieces stand and how much of its tile is paint (tints 15 to 18, and 42, a face) and lit paint
 *  (16); `other` counts the paints no piece of the park wears. Null in a city baked before the park's building `has` was modelled: the test waits for the next bake. */
const lunaPark = (f: string, has: string) => {
  const z = gunzipSync(readFileSync(`${city}/b/${f}.bin.gz`)), { head, s } = decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer), k = head.names.indexOf('Luna Park'); if (k < 0 || !head.names.includes(has)) return null;
  const I = s.info as Int16Array, a = s.a as Uint8Array; let lo = Infinity, hi = -Infinity, paint = 0, lit = 0, other = 0;
  for (let i = 0; i < I.length; i += 7) if (I[i + 6] === k) { lo = Math.min(lo, I[i + 4] / 4); hi = Math.max(hi, I[i + 5] / 4); }
  for (let i = 3; i < a.length; i += 4) { if ((a[i] >= 15 && a[i] <= 18) || a[i] === 42) paint++; else if (a[i] > 18) other++; if (a[i] === 16) lit++; }
  return { rise: hi - lo, paint, lit, other };
};

// a skipped suite's body still runs to collect its tests, so a tile is read only where this city is baked
const melbourneBaked = baked && CITY.id === 'melbourne', sydneyBaked = baked && CITY.id === 'sydney';
describe.runIf(melbourneBaked)('Melbourne\'s baked city', () => {
  const luna = melbourneBaked ? lunaPark('1_-6', 'Luna Palace') : null;
  it.skipIf(!luna)('paints Luna Park: Mr Moon between his towers, their poles 26 m up, in their own colours, lit at night', () => {
    expect(luna!.rise).toBeGreaterThan(24); expect(luna!.rise).toBeLessThan(30); expect(luna!.paint).toBeGreaterThan(4000); expect(luna!.lit).toBeGreaterThan(500); expect(luna!.other).toBe(0);
  });
  it('carries the Power Street ramps over CityLink in Southbank unbroken, though a piece of each is not tagged a bridge', () => {
    // bridge decks are a ground tile's `s` mesh; this tile's centre is 500 m east and 1,500 m south of the map's origin. Each ramp's
    // untagged piece, 106 m east and 1,447 m south, and 126 m east and 1,492 m south, once lay on the ground between decks 6.5 m up
    const z = gunzipSync(readFileSync(city + '/g/0_-2.bin.gz')), { s } = decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer), p = s.sp as Int16Array;
    const hz = gunzipSync(readFileSync(city + '/height.bin.gz')), h = decodeHeight(hz.buffer.slice(hz.byteOffset, hz.byteOffset + hz.byteLength) as ArrayBuffer, meta.gw, meta.gh);
    const up = (x0: number, n0: number) => { let top = -Infinity; for (let i = 0; i < p.length; i += 4) { const x = p[i] / 16 + 500, n = -1500 - p[i + 2] / 16; if (Math.hypot(x - x0, n - n0) < 6) top = Math.max(top, p[i + 1] / 16); } return top - h[Math.round((n0 - meta.gn0) / meta.cell) * meta.gw + Math.round((x0 - meta.gx0) / meta.cell)] / 16; };
    expect(up(106, -1447)).toBeGreaterThan(5); expect(up(126, -1492)).toBeGreaterThan(5);
  });
});

describe.runIf(sydneyBaked)('Sydney\'s baked city', () => {
  it('has sane city-centre buildings with real names', () => { const b = gunzipSync(readFileSync(city + '/b/0_0.bin.gz')), n = b.readUInt32LE(4), head = JSON.parse(b.subarray(8, 8 + n).toString()); expect(b.subarray(0, 4).toString()).toBe('LBT2'); expect(head.names).toContain('Customs House'); expect(head.names).toContain('Chifley Tower'); expect(head.s.info[1] / 7).toBeGreaterThan(200); });
  it('raises towers mapped in parts to their parts\' heights, and builds the Opera House from its hand-made shells', () => {
    const tall = (f: string, ...names: string[]) => { const z = gunzipSync(readFileSync(`${city}/b/${f}.bin.gz`)), { head, s } = decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer), ks = names.map((n) => head.names.indexOf(n)), I = s.info as Int16Array; let lo = Infinity, hi = -Infinity; for (let i = 0; i < I.length; i += 7) if (ks.includes(I[i + 6])) { lo = Math.min(lo, I[i + 4] / 4); hi = Math.max(hi, I[i + 5] / 4); } return hi - lo; };
    // Sydney Tower is built by hand on the centre it stands on, each under its own name: together they are the tower from the street
    const chifley = tall('0_0', 'Chifley Tower'), tower = tall('-1_-1', 'Sydney Tower', 'Westfield Sydney'), opera = tall('0_1', 'Sydney Opera House');
    expect(chifley).toBeGreaterThan(200); expect(chifley).toBeLessThan(250); expect(tower).toBeGreaterThan(290); expect(tower).toBeLessThan(320);
    // the hand-built shells, not the heightless outline OpenStreetMap maps under them: the tallest shell is 67 m above the harbour
    expect(opera).toBeGreaterThan(60); expect(opera).toBeLessThan(75);
  });
  const luna = sydneyBaked ? lunaPark('0_2', 'Crystal Palace') : null;
  it.skipIf(!luna)('paints Luna Park: the face between its 26 m towers, with the park behind, in their own colours, lit at night', () => {
    expect(luna!.rise).toBeGreaterThan(26); expect(luna!.rise).toBeLessThan(29); expect(luna!.paint).toBeGreaterThan(4000); expect(luna!.lit).toBeGreaterThan(500); expect(luna!.other).toBe(0);
  });
  it('raises the Harbour Bridge\'s deck and leaves the paths at its foot by the water: Luna Park\'s boardwalk and the Milsons Point wharf gangways', () => {
    // bridge decks are a ground tile's `s` mesh; this tile's centre is 500 m east and 2,500 m north of the map's origin. Every
    // bridge within 620 m of the span's middle was once lifted toward the deck, which stood these paths on poles 53 m high
    const z = gunzipSync(readFileSync(city + '/g/0_2.bin.gz')), { s } = decodeTile(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer), p = s.sp as Int16Array; let foot = -Infinity, deck = -Infinity;
    for (let i = 0; i < p.length; i += 4) { const x = p[i] / 16 + 500, y = p[i + 1] / 16, n = 2500 - p[i + 2] / 16; if (n < 2100 || n > 2400) continue; if (x < 180) foot = Math.max(foot, y); else if (x > 220 && x < 400) deck = Math.max(deck, y); }
    expect(foot).toBeGreaterThan(2); expect(foot).toBeLessThan(20); expect(deck).toBeGreaterThan(48); expect(deck).toBeLessThan(58);
  });
  it('puts Observatory Hill above Darling Harbour, on bare ground', () => { const z = gunzipSync(readFileSync(city + '/height.bin.gz')), h = decodeHeight(z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength) as ArrayBuffer, meta.gw, meta.gh), at = (lat: number, lon: number) => h[Math.round((-toZ(lat) - meta.gn0) / meta.cell) * meta.gw + Math.round((toX(lon) - meta.gx0) / meta.cell)] / 16; const hill = at(-33.8593, 151.2049), park = at(-33.8760, 151.2005), martin = at(-33.8677, 151.2096); expect(hill).toBeGreaterThan(35); expect(park).toBeLessThan(8); expect(hill - park).toBeGreaterThan(30); expect(martin).toBeGreaterThan(12); expect(martin).toBeLessThan(30); });
  const shapes = existsSync(city + '/shapes.json.gz') ? JSON.parse(gunzipSync(readFileSync(city + '/shapes.json.gz')).toString()) : null;
  it.skipIf(!Object.keys(shapes?.rail ?? {}).length)('has routes for every mode Transport for NSW runs, when baked with its key', () => {
    const types = new Set(Object.values<{ type: string }>(shapes.rail).map((r) => r.type));
    for (const t of ['suburban', 'intercity', 'metro', 'lightrail', 'ferry']) expect(types).toContain(t);
    expect(Object.keys(shapes.bus).length).toBeGreaterThan(300);
  });
  it('names suburbs from the gazetted boundaries, in their usual spelling', () => { const names = new Set<string>(meta.hoods.map((d: { n: string }) => d.n)); for (const n of ['Sydney', 'The Rocks', 'Surry Hills', 'Kirribilli']) expect(names).toContain(n); expect([...names].filter((n) => n === n.toUpperCase() && /[A-Z]{3}/.test(n))).toEqual([]); });
});

describe('sea normals', () => {
  const f = SEA_NORMALS, n = existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : null;
  it.skipIf(!n)('belong to this city and have the shape the sea-temp feed reads', () => {
    expect(n.city).toBe(CITY.id); expect(n.cells.length).toBeGreaterThan(0);
    for (const c of n.cells) { expect(c.mean).toHaveLength(366); expect(c.p90).toHaveLength(366); expect(c.mean.every((v: number, i: number) => v > -250 && v < 3500 && c.p90[i] >= v && c.p90[i] - v < 500)).toBe(true); expect(Math.abs(c.offset ?? 0)).toBeLessThan(100); }
  });
});

describe('intelligence', () => {
  const now = Date.now(), ev = (id: string, o: Partial<CityEvent>): CityEvent => ({ id, kind: '311', source: 'boston-311', title: 'Fallen tree: Elm St', t: now - 6e5, severity: 0, basis: 'observed', props: {}, lat: 42.3, lon: -71.1, ...o }), v = (id: string, o: Partial<Entity>): Entity => ({ id, kind: 'lightrail', source: 'mbta-vehicles', label: 'D', lat: 42.3465, lon: -71.0971, t: now, basis: 'observed', props: {}, ...o });
  const run = (f: (s: Store) => void) => { const s = new Store(); f(s); new Intelligence(s, null).tick(now); return [...s.observations.values()]; };
  it('links a storm with fallen trees as correlation, not cause', () => { const o = run((s) => { s.setEnv({ key: 'weather', value: { gustMps: 21, text: 'Windy' }, t: now, source: 'weather-now', basis: 'observed' }); for (let i = 0; i < 4; i++) s.putEvent(ev('t' + i, { lat: 42.3 + i * 0.02 })); }).find((x) => x.id === 'storm'); expect(o?.certainty).toBe('correlation'); expect(o?.evidence.length).toBe(4); expect(o?.text).not.toMatch(/caus|because/i); });
  it.runIf(!!CITY.ocean)('names a marine heatwave, its category and the satellite day', () => { const o = run((s) => s.setEnv({ key: 'sst', value: { date: '2026-11-30', meanC: 23.42, normalC: 21.3, anomalyC: 2.12, thresholdC: 22.4, heatwave: { days: 12, since: '2026-11-19', atLeast: false, category: 'strong' } }, t: now, source: 'sea-temp', basis: 'observed' })).find((x) => x.kind === 'wave'); expect(o?.text).toBe(`${CITY.ocean!.name.replace(/^t/, 'T')} has been in a strong marine heatwave for 12 days: 23.4° on 30 November, 2.1° above normal for the date.`); expect(o?.id).toBe('mhw:2026-11-19'); });
  it('says nothing about a sea near its normal', () => expect(run((s) => s.setEnv({ key: 'sst', value: { date: '2026-11-30', meanC: 21.6, normalC: 21.3, anomalyC: 0.3, thresholdC: 22.4, heatwave: null }, t: now, source: 'sea-temp', basis: 'observed' }))).toEqual([]));
  it('says nothing about a calm day', () => expect(run((s) => s.setEnv({ key: 'weather', value: { gustMps: 3, tempC: 10 }, t: now, source: 'w', basis: 'observed' }))).toEqual([]));
  it('notices a crowd near a big game', () => { const o = run((s) => { s.putEntity({ ...v('venues:fenway-park', {}), kind: 'venue', label: 'Fenway Park', props: { venue: 'fenway-park', capacity: 37755 } }); s.putEvent(ev('g', { kind: 'sports', title: 'Yankees at Red Sox', start: now - 36e5, end: now + 72e5, place: 'Fenway Park', lat: 42.3465, lon: -71.0971, props: { venue: 'fenway-park' } })); for (let i = 0; i < 6; i++) s.putEntity(v('v' + i, { props: { occupancy: 'FULL' } })); }); expect(o.map((x) => x.certainty).sort()).toEqual(['correlation', 'observed']); });
  it('calls out a rare heavy but ignores routine jets and privacy-hidden types', () => { const A = { lat: CITY.airport.lat + 0.01, lon: CITY.airport.lon - 0.05 }, o = run((s) => { s.putEntity(v('a', { kind: 'aircraft', ...A, alt: 900, props: { type: 'A388', typeName: 'Airbus A380' } })); s.putEntity(v('b', { kind: 'aircraft', ...A, alt: 900, props: { type: 'B738', typeName: 'Boeing 737-800' } })); s.putEntity(v('c', { kind: 'aircraft', ...A, alt: 900, props: {} })); }).filter((x) => x.id.startsWith('rare:')); expect(o.length).toBe(1); expect(o[0].text).toMatch(/A380/); });
  it('does not repeat a past report as if it were happening', () => expect(run((s) => s.putEvent(ev('c', { kind: 'crime-report', basis: 'historical', severity: 0 })))).toEqual([]));
});

describe('renderer portability', () => {
  const dir = ROOT + 'web/src/', src = (readdirSync(dir, { recursive: true }) as string[]).filter((f) => f.endsWith('.ts')).map((f) => readFileSync(dir + f, 'utf8')).join('\n');
  it('avoids shader features that Direct3D emulates slowly or inexactly', () => { expect(src).not.toMatch(/flat varying/); expect(src).not.toMatch(/exp2\(/); });
  it('keeps the default display mode free of extra passes', async () => { const { MODES } = await import('../web/src/engine/modes.ts'); expect(MODES.default).toEqual({ id: 'default', edges: null, overlay: false, mono: false }); for (const [id, m] of Object.entries(MODES)) { expect(m.id).toBe(id); if (m.edges) { for (const c of [...m.edges.line, ...m.edges.back]) { expect(c).toBeGreaterThanOrEqual(0); expect(c).toBeLessThanOrEqual(1); } expect(m.edges.keep).toBeLessThan(1); } } });
  it('gives every city its own share card and dusk poster, and no city another\'s', () => {
    for (const f of readdirSync(ROOT + 'shared/cities').filter((f) => f.endsWith('.json'))) for (const m of ['social.jpg', 'poster.jpg']) expect(existsSync(`${ROOT}web/media/${f.replace('.json', '')}/${m}`), `${f}: ${m}`).toBe(true);
    expect(existsSync(ROOT + 'web/static/media'), 'media shared by every city').toBe(false);
  });
  it('gives every city its own skyline for the loading screen to draw', async () => {
    const { skyline, VIEW_BOX } = await import('../web/src/skyline.ts'), page = readFileSync(ROOT + 'web/index.html', 'utf8'), drawn = new Map<string, string>();
    for (const id of readdirSync(ROOT + 'shared/cities').filter((f) => f.endsWith('.json')).map((f) => f.replace('.json', ''))) {
      const file = `${ROOT}web/skyline/${id}.svg`; expect(existsSync(file), `web/skyline/${id}.svg`).toBe(true);
      const { line, sea } = skyline(readFileSync(file, 'utf8'));
      // path data and nothing else: the build writes it into an attribute of the page
      for (const d of [line, sea]) expect(d, id).toMatch(/^M[-\d.,\sMLHVQTCSAZmlhvqtcsaz]+$/);
      expect(drawn.has(line), `${id} waits under ${drawn.get(line)}'s skyline`).toBe(false); drawn.set(line, id);
    }
    // the page holds no drawing itself, and frames the one the build gives it as the drawings are framed
    expect(page).toContain(`<svg viewBox="${VIEW_BOX}"`); expect(page.match(/d="%CITY_SKYLINE%"/g)?.length).toBe(2); expect(page).toContain('d="%CITY_SEA%"'); expect(page).not.toMatch(/\sd="M/);
  });
  it('asks for nothing by a path from the site root, so it can be served under one', () => { expect(src + readFileSync(ROOT + 'web/index.html', 'utf8')).not.toMatch(/[\x27"`(=]\/(api|city|media|assets|icon)\b/); });
  it('orders quality tiers sensibly', async () => { const { SETTINGS, TIERS } = await import('../web/src/engine/device.ts'); for (let i = 1; i < TIERS.length; i++) { const a = SETTINGS[TIERS[i - 1]], b = SETTINGS[TIERS[i]]; expect(b.maxPx).toBeGreaterThan(a.maxPx); expect(b.city).toBeGreaterThan(a.city); expect(b.budget).toBeGreaterThan(a.budget); } expect(SETTINGS.high.refl && SETTINGS.high.ao).toBe(true); });
});
