// Stations, stops and wharves as sources of people on foot (workstream S of docs/ACTIVE_TRAVEL_PLAN.md): the committed tables
// shared/movement/<city>/stations.json and ends.stops.manifest.json, which tools/movement/stops.py writes from open downloads.
import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { CITY } from '../shared/city.ts';
import { validate } from '../shared/movement/validate.ts';
import { OCCUPANCY, type Station, type StationsFile } from '../shared/movement/shapes.ts';
import { emptySchedule, stopName as nswStopName } from '../server/src/adapters/transit/_tfnsw.ts';
import { splitCsv, stopLabel } from '../server/src/adapters/transit/_ptv.ts';
import { vehiclePositions } from '../server/src/adapters/transit/_gtfs.ts';

/** what stops.py adds beside the contract's fields: entrances as places (their node keys are N's to give), the lines that call,
 *  the share of a station's people who pass its gates, where each kind of day's hours came from, and the large grounds it serves */
type S = Station & { entrances: { lat: number; lon: number; src: string; name: string }[]; lines: string[]; streetShare?: number | null; shape?: Record<string, Record<string, string>>; venues?: { id: string; m: number }[] };
/** a large ground: its Wikidata id, its place from OpenStreetMap (or Wikidata's point), and its capacity where Wikidata states one */
type Venue = { id: string; name: string; kind: string; lat: number; lon: number; capacity: number | null; capacitySrc: number | null; osm: string | null; src: number };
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
