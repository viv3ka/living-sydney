// Stations, stops and wharves as sources of people on foot (workstream S of docs/ACTIVE_TRAVEL_PLAN.md): the committed tables
// shared/movement/<city>/stations.json and ends.stops.manifest.json, which tools/movement/stops.py writes from open downloads.
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { CITY } from '../shared/city.ts';
import { validate } from '../shared/movement/validate.ts';
import { OCCUPANCY, type Station, type StationsFile, type Venue } from '../shared/movement/shapes.ts';
import { emptySchedule, stopName as nswStopName } from '../server/src/adapters/transit/_tfnsw.ts';
import { splitCsv, stopLabel } from '../server/src/adapters/transit/_ptv.ts';
import { vehiclePositions } from '../server/src/adapters/transit/_gtfs.ts';

/** what stops.py writes beside the contract's first fields is the contract's since the amendments from wave 1, optional there;
 *  this file gives every station its entrances and lines, and the file its grounds */
type S = Station & Required<Pick<Station, 'entrances' | 'lines'>>;
type File = Omit<StationsFile, 'stations'> & { stations: S[]; venues: Venue[] };

const DIR = new URL(`../shared/movement/${CITY.id}/`, import.meta.url);
const FILE = new URL('stations.json', DIR), MANIFEST = new URL('ends.stops.manifest.json', DIR);
const FX = new URL('./fixtures/melbourne/', import.meta.url);
const OPEN = /\b(NC|ND)\b|non-?commercial|no-?derivatives|all rights reserved/i;

/** the stations that vehicle feed `adapter` knows by `name`, and by `id` where given */
const named = (x: File, adapter: string, name: string, id?: string) =>
  x.stations.filter((s) => s.feeds.some((f) => f.adapter === adapter && f.names.includes(name) && (!id || f.ids.includes(id))));
const rows = (f: string) => {
  const [h, ...ls] = readFileSync(new URL(f, FX), 'utf8').replace(/^﻿/, '').trim().split('\n').map(splitCsv);
  return ls.map((l) => Object.fromEntries(h.map((k, i) => [k, l[i] ?? '']))) as Record<string, string>[];
};
const inside = (lat: number, lon: number) => lat >= CITY.bounds.south && lat <= CITY.bounds.north && lon >= CITY.bounds.west && lon <= CITY.bounds.east;

describe.runIf(existsSync(FILE))(`stations.json of ${CITY.id}`, () => {
  const x = JSON.parse(readFileSync(FILE, 'utf8')) as File;

  it('keeps the contract, inside the city', () => expect(validate('stations', x, CITY.bounds)).toEqual([]));

  it('is small enough for a page to load', () => expect(statSync(FILE).size).toBeLessThan(2.5e6));

  it("says of every profile whether it is the provider's count, the provider's model or our spreading, from an open source", () => {
    for (const s of x.stations) for (const p of [s.alight, s.board, s.perService]) if (p) {
      expect(['count', 'model', 'spread']).toContain(p.basis);
      expect(x.sources[p.src].licence).not.toMatch(OPEN);
    }
    // nothing at a stop is called a count: Sydney's are gate counts spread over hours, Melbourne's the department's model or our spreading
    expect(x.stations.filter((s) => s.alight.basis === 'count')).toEqual([]);
  });

  it('finds every station and stop group the vehicle feeds\' fixtures name', () => {
    if (CITY.id === 'sydney') {
      // the schedule tests/tfnsw.test.ts builds, named as the adapter names a stop
      const s = emptySchedule(), at = { lat: -33.88, lon: 151.2 };
      s.stops.set('2000', { name: 'Central Station', ...at, parent: '' });
      s.stops.set('200011', { name: 'Central Station, Platform 11', ...at, parent: '2000' });
      s.stops.set('9', { name: 'Circular Quay, Wharf 3, Side A', ...at, parent: '' });
      expect(named(x, 'tfnsw-trains', nswStopName(s, '200011')!).map((t) => t.kind)).toEqual(['station']);
      expect(named(x, 'tfnsw-ferries', nswStopName(s, '9')!).map((t) => t.kind)).toEqual(['wharf']);
    }
    if (CITY.id === 'melbourne') {
      // the timetable's real rows (tests/fixtures/melbourne), named as _ptv.ts stopName names them
      const metro = rows('ptv-gtfs.2-metro-train.stops.txt'), parent = new Map(metro.filter((r) => r.location_type === '1').map((r) => [r.stop_id, r.stop_name]));
      for (const r of metro.filter((r) => r.parent_station)) expect(named(x, 'tv-gtfsr-metro-train', stopLabel(parent.get(r.parent_station)!), r.stop_id), r.stop_id).toHaveLength(1);
      for (const r of rows('ptv-gtfs.3-tram.stops.txt').filter((r) => inside(+r.stop_lat, +r.stop_lon)))
        expect(named(x, 'tv-gtfsr-tram', stopLabel(r.stop_name), r.stop_id), r.stop_id).toHaveLength(1);
      // the stops in the constructed feed and in the real tram reply
      const fx = JSON.parse(readFileSync(new URL('tv-gtfsr.CONSTRUCTED.json', FX), 'utf8')) as { vehiclePositions: Record<string, { stop?: string }[] | { stop?: string }> };
      const ids = (a: string) => x.stations.flatMap((s) => s.feeds.filter((f) => f.adapter === a).flatMap((f) => f.ids));
      const constructed = Object.entries(fx.vehiclePositions).flatMap(([mode, v]) => (Array.isArray(v) ? v : [v]).map((y) => [mode, y.stop] as const)).filter(([, s]) => s);
      expect(constructed.length).toBeGreaterThan(0);
      for (const [mode, stop] of constructed) expect(ids(mode === 'metro' ? 'tv-gtfsr-metro-train' : 'tv-gtfsr-' + mode), `${mode} ${stop}`).toContain(stop);
      // the real tram reply of 6 December 2026 gives no stop for any of its eight trams; any stop a later reply gives must be here
      const real = vehiclePositions(readFileSync(new URL('tv-gtfsr-tram.vehicle-positions.pb', FX))).vehicles.map((v) => v.stop).filter(Boolean) as string[];
      const tram = new Set(ids('tv-gtfsr-tram'));
      for (const stop of real) expect(tram.has(stop), `tram stop ${stop}`).toBe(true);
    }
  });

  it.runIf(CITY.id === 'sydney')('knows each stop by every name the live feeds gave it on the morning of 8 December 2026', () => {
    // tests/fixtures/movement: every name Sydney's light rail, metro and ferry feeds gave a vehicle from 7:45 to 9:05 am, and the
    // entry each name the table lacked was placed at by its vehicles' places
    const fx = JSON.parse(readFileSync(new URL('./fixtures/movement/feed-stop-names-2026-12-08.json', import.meta.url), 'utf8')) as {
      reported: Record<string, Record<string, number>>; joins: Record<string, Record<string, string>>; noEntry: Record<string, string[]>;
    };
    for (const [adapter, names] of Object.entries(fx.reported)) for (const name of Object.keys(names)) {
      const at = named(x, adapter, name).map((s) => s.id);
      if (fx.noEntry[adapter]?.includes(name)) { expect(at, `${adapter} ${name}`).toEqual([]); continue; }
      expect(at, `${adapter} ${name}`).toEqual(fx.joins[adapter]?.[name] ? [fx.joins[adapter][name]] : [expect.any(String)]);
    }
  });

  it('gives a category a meaning in people only where the provider defines one', () => {
    const f = x.fullness!;
    expect(f.categories).toEqual([...OCCUPANCY]);
    const meant = Object.entries(f.people).filter(([, p]) => p.range.some((r) => r !== null)).map(([k]) => k).sort();
    // TfNSW defines three categories for buses, Metro and the L2, L3 and L4 light rail; Sydney Trains, the ferries and Victoria define none
    expect(meant).toEqual(CITY.id === 'sydney' ? ['bus', 'lightrail', 'metro'] : []);
    for (const k of meant) {
      const r = f.people[k].range;
      expect([r[0], r[4], r[5], r[6]]).toEqual([null, null, null, null]);
      expect(r[1]![0]).toBe(0); expect(r[2]![0]).toBe(r[1]![1]! + 1); expect(r[3]![0]).toBe(r[2]![1]! + 1); expect(r[3]![1]).toBeNull();
    }
    // a line's shares are only for a kind whose categories mean something
    for (const l of f.lines) expect(meant).toContain(l.mode);
    if (CITY.id === 'sydney') expect(new Set(f.lines.map((l) => l.mode))).toEqual(new Set(['bus', 'metro', 'lightrail']));
  });

  it('says how many arrivals each cell of the usual fullness rests on', () => {
    const cells: number[] = [];
    for (const l of x.fullness!.lines) {
      expect(l.arrivals, l.line).toBeDefined();
      let sum = 0;
      for (const d of ['weekday', 'saturday', 'sunday'] as const) l[d].forEach((c, h) => {
        const n = l.arrivals![d][h];
        if (c === null) expect(n, `${l.line} ${d} ${h}`).toBeNull();
        else { expect(Number.isInteger(n) && n! >= 1, `${l.line} ${d} ${h}`).toBe(true); sum += n!; cells.push(n!); }
      });
      expect(sum, l.line).toBe(l.reports);
    }
    // L says "fuller than usual" of no cell under 40: on 7 December 2026 that was 11.6% of Sydney's filled cells
    if (cells.length) expect(cells.filter((n) => n < 40).length / cells.length).toBeLessThan(0.2);
  });

  it('lists entrances as places and leaves the network\'s node keys to N', () => {
    for (const s of x.stations) { expect(s.nodes).toEqual([]); expect(Array.isArray(s.entrances)).toBe(true); }
    const st = x.stations.filter((s) => s.kind === 'station');
    expect(st.filter((s) => s.entrances.length).length / st.length).toBeGreaterThan(0.8);
  });

  it('marks the stations and stops that serve the large grounds, with a capacity only where Wikidata states one', () => {
    const ids = new Set(x.venues.map((v) => v.id));
    for (const v of x.venues) {
      expect(v.id).toMatch(/^Q\d+$/);
      expect(inside(v.lat, v.lon), v.name).toBe(true);
      if (v.capacity === null) expect(v.capacitySrc).toBeNull();
      else { expect(Number.isInteger(v.capacity)).toBe(true); expect(v.capacity).toBeGreaterThanOrEqual(10000); expect(x.sources[v.capacitySrc!].licence).toBe('CC0 1.0'); }
    }
    for (const s of x.stations) for (const [i, v] of (s.venues ?? []).entries()) {
      expect(ids.has(v.id), `${s.name}: ${v.id}`).toBe(true);
      expect(v.m).toBeGreaterThanOrEqual(0); expect(v.m).toBeLessThanOrEqual(1500);
      if (i) expect(v.m).toBeGreaterThanOrEqual(s.venues![i - 1].m);
    }
    // the grounds the plan names, each served by the station its crowds use
    const serves = (venue: string, station: string) => x.stations.find((s) => s.name === station)?.venues?.some((v) => v.id === venue);
    if (CITY.id === 'sydney') {
      expect(serves('Q295886', 'Olympic Park Station')).toBe(true);      // Accor Stadium
      expect(serves('Q856393', 'Moore Park Light Rail')).toBe(true);     // the SCG
      expect(serves('Q65091153', 'Moore Park Light Rail')).toBe(true);   // Allianz Stadium
    }
    if (CITY.id === 'melbourne') {
      expect(serves('Q330136', 'Jolimont-MCG Station')).toBe(true);      // the MCG
      expect(serves('Q917998', 'Southern Cross Station')).toBe(true);    // Marvel Stadium
      expect(serves('Q2228393', 'Richmond Station')).toBe(true);         // Melbourne Park
    }
  });

  it('gives each station the share of its people who pass the gates', () => {
    for (const s of x.stations.filter((s) => s.kind === 'station')) if (s.streetShare != null) { expect(s.streetShare).toBeGreaterThan(0); expect(s.streetShare).toBeLessThanOrEqual(1); }
  });
});

describe.runIf(existsSync(MANIFEST))(`the stops' trip-end manifest of ${CITY.id}`, () => {
  const m = JSON.parse(readFileSync(MANIFEST, 'utf8')) as { rows: number; byKind: Record<string, number>; days: string[]; arrays: Record<string, string>; sources: { id: string; licence: string; asof: string }[]; file: string };
  it('names its arrays, days and sources, every source open', () => {
    expect(m.file).toBe(`.geo/${CITY.id}/movement/stops.npz`);
    expect(m.days).toEqual(['weekday', 'saturday', 'sunday']);
    for (const k of ['alight', 'board', 'src', 'basis', 'services', 'streetShare']) expect(m.arrays[k], k).toBeTruthy();
    expect(Object.values(m.byKind).reduce((a, b) => a + b, 0)).toBe(m.rows);
    for (const s of m.sources) { expect(s.licence).not.toMatch(OPEN); expect(s.asof).toMatch(/^\d{4}-\d{2}$/); }
  });
});

describe("the validator's checks on the fields beside the contract's first ones", () => {
  const hours = Array.from({ length: 24 }, (_, h) => (h > 5 ? 10 : 0));
  const prof = { weekday: hours, saturday: hours, sunday: hours, src: 0, basis: 'spread' };
  const share = [0, 0.5, 0.3, 0.2, 0, 0, 0], none = Array(24).fill(null);
  const good = () => ({
    asof: '2026-12',
    sources: [{ id: 'example', name: 'An example', licence: 'CC BY 4.0', asof: '2026-11' }, { id: 'wikidata:venues', name: 'Wikidata', licence: 'CC0 1.0', asof: '2026-12' }],
    stations: [{
      id: '2000', kind: 'station', name: 'An example station', modes: ['suburban'], feeds: [], lat: -33.88, lon: 151.21, nodes: [],
      alight: prof, board: prof, perService: prof,
      entrances: [{ lat: -33.881, lon: 151.211, src: 'tfnsw', name: '' }], lines: ['T1'], streetShare: 1,
      shape: { alight: { weekday: 'model', saturday: 'sample 2020-02-24', sunday: 'nearest Central Station' } },
      venues: [{ id: 'Q1', m: 200 }, { id: 'Q2', m: 900.5 }],
    }],
    venues: [
      { id: 'Q1', name: 'A ground', kind: 'stadium', lat: -33.89, lon: 151.22, capacity: 40000, capacitySrc: 1, osm: 'w1', src: 0 },
      { id: 'Q2', name: 'Another', wikidataName: 'Its label', kind: 'ground', lat: -33.89, lon: 151.23, capacity: null, capacitySrc: null, osm: null, src: 1 },
    ],
    fullness: {
      categories: [...OCCUPANCY], people: {},
      lines: [{ line: 'L1', mode: 'bus', weekday: [share, ...none.slice(1)], saturday: none, sunday: none, reports: 30, src: 0,
                arrivals: { weekday: [30, ...none.slice(1)], saturday: none, sunday: none } }],
    },
  });
  const box = CITY.id === 'sydney' ? CITY.bounds : { south: -34, north: -33.5, west: 150.9, east: 151.5 };

  it('passes a good file', () => expect(validate('stations', good(), box)).toEqual([]));

  it('finds what is wrong with each', () => {
    const x = good() as any, s = x.stations[0];
    s.entrances[0].lat = -40; s.entrances.push({ lat: -33.88, lon: 151.21, src: '', name: 3 });
    s.lines = ['T1', ''];
    s.streetShare = 1.2;
    s.shape = { perService: {}, alight: { weekday: 'guessed', saturday: 'model' } };
    s.venues = [{ id: 'Q2', m: 900 }, { id: 'Q1', m: 200 }, { id: 'Q3', m: -1 }, { id: 'Q2', m: 901 }];
    x.venues[0].capacitySrc = 9; x.venues[1].capacitySrc = 1; x.venues[1].osm = 'way/1'; x.venues.push({ ...x.venues[0], id: 'Mcg', capacity: 9.5 });
    x.fullness.lines[0].arrivals = { weekday: [null, 4, ...none.slice(2)], saturday: none, sunday: none };
    expect(validate('stations', x, box)).toEqual([
      'venues[0].capacitySrc: 9 points at nothing: the list has 2',
      'venues[1].capacitySrc: a source for a capacity that is null',
      'venues[1].osm: way/1 is not an OpenStreetMap node, way or relation',
      'venues[2].id: Mcg is not a Wikidata id',
      'venues[2].capacity: 9.5 is not a whole number',
      'stations[0].entrances[0]: -40, 151.211 is outside the city\'s bounds',
      'stations[0].entrances[1].src: not a word',
      'stations[0].entrances[1].name: not text',
      'stations[0].lines[1]: not a word',
      'stations[0].streetShare: 1.2 is not 0 to 1',
      'stations[0].shape.perService: "perService" is not one of alight, board',
      'stations[0].shape.alight.weekday: "guessed" is not model, sample YYYY-MM-DD or nearest <station>',
      'stations[0].shape.alight.sunday: not a word',
      'stations[0].venues[1].m: nearer than the one before: the grounds go nearest first',
      'stations[0].venues[2].id: Q3 is not among the file\'s venues',
      'stations[0].venues[2].m: -1 is not 0 or more',
      'stations[0].venues: Q2 twice',
      'fullness.lines[0].arrivals.weekday[0]: null where the cell has shares',
      'fullness.lines[0].arrivals.weekday[1]: arrivals where the cell is null',
      'fullness.lines[0].arrivals: add to 4, not the 30 reports',
    ]);
  });
});
