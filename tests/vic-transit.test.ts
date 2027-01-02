import { describe, expect, it } from 'vitest';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import {
  emptyTimetable, entryStream, findLine, headsign, idKey, isReplacement, kindOf, lineKey, lineName, lineOf, readTimetable, serviceOf,
  splitCsv, stopLabel, stopName, tv, zipEntries, type Line, type Mode, type Timetable,
} from '../server/src/adapters/transit/_ptv.ts';
import { unknownLine, vehicleEntity } from '../server/src/adapters/transit/tv-vehicles.ts';
import { alertEvents } from '../server/src/adapters/transit/tv-alerts.ts';
import { vehiclePositions } from '../server/src/adapters/transit/_gtfs.ts';
import { zipFiles } from '../server/src/adapters/transit/_shapes.ts';
import { loadAdapters, ROOT } from '../server/src/core/load.ts';
import { HERE, belongsHere } from '../server/src/core/adapter.ts';
import { LAYERS, layerOfEntity } from '../web/src/live/layers.ts';
import { MOVING, RAIL, type Entity } from '../shared/model.ts';
import { CITY } from '../shared/city.ts';

/** Transport Victoria's feeds. The timetable rows are real (tests/fixtures/melbourne, cut from data.ptv.vic.gov.au on
 *  4 December 2026); the realtime feeds are CONSTRUCTED from the GTFS-realtime reference, because no key was held when this was
 *  written, and every test that uses them says so in its name. Tests that need Melbourne's bounds run where Victoria's adapters load. */
const VIC = HERE.has('AU-VIC');
const FX = join(ROOT, 'tests/fixtures/melbourne');
const fx = (f: string) => readFileSync(join(FX, f), 'utf8');
const rows = (f: string) => { const [h, ...ls] = fx(f).replace(/^﻿/, '').trim().split('\n').map(splitCsv); return ls.map((l) => Object.fromEntries(h.map((k, i) => [k, l[i] ?? '']))); };

const FOLDER_FILES: Record<string, string> = { '1': '1-vline', '2': '2-metro-train', '3': '3-tram', '4': '4-metro-bus', '6': '6-regional-bus', '11': '11-skybus' };
const line = (folder: string, id: string): Line => { const r = rows(`ptv-gtfs.${FOLDER_FILES[folder]}.routes.txt`).find((x) => x.route_id === id); if (!r) throw new Error('no route ' + id); return lineOf(r, folder); };

/** The fixtures as a timetable shaped like Transport Victoria's: a zip holding N/google_transit.zip for each folder. */
async function fixtureTimetable(): Promise<Timetable> {
  const dir = mkdtempSync(join(tmpdir(), 'vic-tt-')), outer: Record<string, Buffer> = {};
  for (const [f, name] of Object.entries(FOLDER_FILES)) {
    const inner: Record<string, Buffer> = {};
    for (const t of ['routes', 'trips', 'stops']) if (existsSync(join(FX, `ptv-gtfs.${name}.${t}.txt`))) inner[`${t}.txt`] = readFileSync(join(FX, `ptv-gtfs.${name}.${t}.txt`));
    outer[`${f}/google_transit.zip`] = zipFiles(inner);
  }
  writeFileSync(join(dir, 'gtfs.zip'), zipFiles(outer));
  try { return await readTimetable(join(dir, 'gtfs.zip'), join(dir, 'work')); } finally { rmSync(dir, { recursive: true, force: true }); }
}

describe('Victorian timetable (real rows)', () => {
  it('splits quoted CSV the way the timetable writes it', () => {
    expect(splitCsv('"a","b, c","","say ""hi"""')).toEqual(['a', 'b, c', '', 'say "hi"']);
    expect(splitCsv('a,,c')).toEqual(['a', '', 'c']);
  });
  it('names lines as riders know them', () => {
    const cases: [string, string, string, string, string, string][] = [
      // folder, route id → name, kind, service, key of its track
      ['2', 'aus:vic:vic-02-FKN:', 'Frankston Line', 'suburban', 'Metro Trains', 'Frankston'],
      ['2', 'aus:vic:vic-02-CCL:', 'City Circle', 'suburban', 'Metro Trains', 'City Circle'],
      ['2', 'aus:vic:vic-02-FKN-R:', 'Frankston Line replacement bus', 'bus', 'Metro Trains', 'aus:vic:vic-02-FKN-R:'],
      ['1', 'aus:vic:vic-01-ABY:', 'Seymour Line', 'intercity', 'V/Line', 'Seymour'],
      ['1', 'aus:vic:vic-01-MBY:', 'Ballarat Line', 'intercity', 'V/Line', 'Ballarat'],
      ['3', 'aus:vic:vic-03-96:', 'Route 96', 'tram', 'Tram', '96'],
      ['3', 'aus:vic:vic-03-109:', 'Route 109', 'tram', 'Tram', '109'],
      ['3', 'aus:vic:vic-03-35:', 'Route 35', 'tram', 'Tram', '35'],
      ['4', '14-200-aus-1', 'Route 200', 'bus', 'Bus', '14-200-aus-1'],
      ['11', '11-SKY-vpt-1', 'SkyBus - Melbourne Airport - Melbourne City', 'bus', 'SkyBus', '11-SKY-vpt-1'],
      ['6', '6-13-vpt-1', 'Route 13', 'bus', 'Bus', '6-13-vpt-1'],
    ];
    for (const [f, id, ...want] of cases) { const l = line(f, id); expect([id, lineName(l), kindOf(l), serviceOf(l), lineKey(l)]).toEqual([id, ...want]); }
    expect(isReplacement(line('2', 'aus:vic:vic-02-ALM-R:'))).toBe(true);
    expect(line('3', 'aus:vic:vic-03-96:').color).toBe('#C6007E'); // the route's own colour, from routes.txt
  });
  it('finds each fixture trip\'s route from the trip id alone', () => {
    for (const name of Object.values(FOLDER_FILES)) for (const t of rows(`ptv-gtfs.${name}.trips.txt`)) {
      expect(idKey(t.trip_id), t.trip_id).toBeTruthy();
      expect([t.trip_id, idKey(t.trip_id)]).toEqual([t.trip_id, idKey(t.route_id)]);
    }
  });
  it('writes stop names as the signs do', () => {
    expect(stopLabel('Flinders Street Railway Station')).toBe('Flinders Street Station');
    expect(stopLabel('Glenferrie Rd/Wattletree Rd #45')).toBe('Glenferrie Rd/Wattletree Rd (stop 45)');
  });
  it('reads a zip of mode zips into one index', async () => {
    const tt = await fixtureTimetable(), n = (f: string) => rows(`ptv-gtfs.${f}.txt`).length;
    expect(tt.lines.size).toBe(Object.values(FOLDER_FILES).reduce((s, f) => s + n(`${f}.routes`), 0));
    expect(tt.trips.size).toBe(Object.values(FOLDER_FILES).reduce((s, f) => s + n(`${f}.trips`), 0));
    const name = (m: Mode, r?: string, t?: string) => { const l = findLine(tt, m, r, t); return l && lineName(l); };
    expect(name('metro', 'aus:vic:vic-02-FKN:')).toBe('Frankston Line');
    expect(name('metro', undefined, '02-FKN--1-T2-4301')).toBe('Frankston Line'); // by trip
    expect(name('metro', 'FKN')).toBe('Frankston Line'); // a bare line code
    expect(name('metro', 'Frankston')).toBe('Frankston Line'); // or the line's name
    expect(name('tram', '96')).toBe('Route 96');
    expect(name('tram', undefined, '03-96--99-T9-1')).toBe('Route 96'); // a trip the timetable lacks, by the code in its id
    expect(name('bus', undefined, '14-200--9-XX-1')).toBe('Route 200');
    expect(idKey('21-695-F-1-Sat1-10')).toBe(idKey('21-695-F-aus-1')); // a lettered variant (695F), from the whole timetable
    expect(idKey('21-695-F-1-Sat1-10')).not.toBe(idKey('21-695-aus-1'));
    expect(name('bus', '200')).toBeUndefined(); // bus numbers repeat across the state's operators
    expect(name('tram', 'aus:vic:vic-03-999:')).toBeUndefined();
    expect(headsign(tt, '03-109--43-T5-146654216')).toBe('Port Melbourne');
    expect(headsign(tt, '02-WER--1-T2-6400')).toBe('Sandringham via Altona Loop and Flinders Street');
    if (VIC) {
      expect(stopName(tt, '11212')).toBe('Flinders Street Station');
      expect(stopName(tt, '10311')).toBe('Glenferrie Rd/Wattletree Rd (stop 45)');
    }
  });
});

// ---- realtime, from constructed feeds --------------------------------------------------------------

// a few bytes of protobuf, enough to write a GTFS-realtime feed
const varint = (n: number) => { const b: number[] = []; do { let x = n % 128; n = Math.floor(n / 128); if (n) x |= 128; b.push(x); } while (n); return Buffer.from(b); };
const V = (f: number, n: number) => Buffer.concat([varint(f * 8), varint(n)]);
const F = (f: number, x: number) => { const b = Buffer.alloc(4); b.writeFloatLE(x); return Buffer.concat([varint(f * 8 + 5), b]); };
const L = (f: number, ...parts: (Buffer | string)[]) => { const body = Buffer.concat(parts.map((p) => (typeof p === 'string' ? Buffer.from(p) : p))); return Buffer.concat([varint(f * 8 + 2), varint(body.length), body]); };
const opt = <T,>(v: T | undefined, f: (v: T) => Buffer) => (v == null ? Buffer.alloc(0) : f(v));
const TS = (s: string) => L(1, L(1, s), L(2, 'en')); // TranslatedString with one English translation

const C = JSON.parse(fx('tv-gtfsr.CONSTRUCTED.json'));
const now = Date.UTC(2026, 11, 4, 0, 30), sec = (ms: number) => Math.round(ms / 1000);
/** A VehiclePositions feed encoded from the constructed fixture's fields (field numbers from the GTFS-realtime proto). */
function positionsFeed(mode: Mode): Buffer {
  const ents = (C.vehiclePositions[mode] as any[]).map((v) => L(2, L(1, v.id), L(4,
    L(1, opt(v.trip, (x) => L(1, x)), opt(v.route, (x) => L(5, x)), opt(v.dir, (x) => V(6, x))),
    L(2, F(1, v.lat), F(2, v.lon), opt(v.bearing, (x) => F(3, x)), opt(v.speed, (x) => F(5, x))),
    opt(v.status, (x) => V(4, x)), V(5, sec(now) - v.ageS), opt(v.stop, (x) => L(7, x)), L(8, L(1, v.id), opt(v.label, (x) => L(2, x))), opt(v.occupancy, (x) => V(9, x)),
  )));
  return Buffer.concat([L(1, L(1, '2.0'), V(2, 0), V(3, sec(now) - 5)), ...ents]);
}
/** An Alerts feed encoded from the constructed fixture. */
function alertsFeed(mode: Mode): Buffer {
  const ents = ((C.alerts[mode] ?? []) as any[]).map((a) => L(2, L(1, a.id), L(5,
    a.startS != null || a.endS != null ? L(1, opt(a.startS, (x: number) => V(1, sec(now) + x)), opt(a.endS, (x: number) => V(2, sec(now) + x))) : Buffer.alloc(0),
    ...(a.routes ?? []).map((r: string) => L(5, L(2, r))), ...(a.stops ?? []).map((s: string) => L(5, L(5, s))), ...(a.trips ?? []).map((t: string) => L(5, L(4, L(1, t)))),
    opt(a.cause, (x: number) => V(6, x)), V(7, a.effect), opt(a.url, (x: string) => L(8, TS(x))), L(10, TS(a.header)), opt(a.description, (x: string) => L(11, TS(x))), opt(a.severityLevel, (x: number) => V(14, x)),
  )));
  return Buffer.concat([L(1, L(1, '2.0'), V(2, 0), V(3, sec(now))), ...ents]);
}
const entities = (tt: Timetable, mode: Mode, src: string) => { const f = vehiclePositions(positionsFeed(mode)); return f.vehicles.map((v) => vehicleEntity(src, mode, v, tt, f.t, now)); };

describe.runIf(VIC)('Victorian realtime, from CONSTRUCTED feeds (not captured replies)', () => {
  it('constructed feed: turns trains, trams, buses and V/Line into map entities', async () => {
    const tt = await fixtureTimetable(), pick = (e: Entity) => [e.kind, e.label, e.props.line, e.props.service, e.props.route, e.props.to, e.props.color];
    const [train, repl, loop] = entities(tt, 'metro', 'tv-gtfsr-metro-train').map((r) => r?.e) as Entity[];
    expect(pick(train)).toEqual(['suburban', 'Frankston', 'Frankston Line', 'Metro Trains', 'Frankston', 'Frankston', '#028430']);
    expect([train.t, train.props.stop, train.props.status, train.props.occupancy, train.props.vehicle, train.id]).toEqual([now - 20e3, 'Flinders Street Station', 'IN_TRANSIT_TO', 'MANY_SEATS_AVAILABLE', '1001M-1002T-1003M', 'tv-gtfsr-metro-train:constructed-metro-1']);
    expect(pick(repl)).toEqual(['bus', 'Frankston Line replacement bus', 'Frankston Line replacement bus', 'Metro Trains', 'aus:vic:vic-02-FKN-R:', 'Moorabbin', '#FE5000']);
    expect(pick(loop).slice(0, 4)).toEqual(['suburban', 'City Circle', 'City Circle', 'Metro Trains']); // named by its trip alone
    const [t96, t109, t86] = entities(tt, 'tram', 'tv-gtfsr-tram').map((r) => r?.e) as Entity[];
    expect(pick(t96)).toEqual(['tram', '96', 'Route 96', 'Tram', '96', 'East Brunswick', '#C6007E']);
    expect([t96.props.stop, t96.props.status, t96.props.vehicle]).toEqual(['Glenferrie Rd/Wattletree Rd (stop 45)', 'STOPPED_AT', '6001']);
    expect(pick(t109).slice(0, 6)).toEqual(['tram', '109', 'Route 109', 'Tram', '109', 'Port Melbourne']);
    expect(pick(t86).slice(0, 6)).toEqual(['tram', '86', 'Route 86', 'Tram', '86', 'Waterfront City Docklands']);
    const [bus, sky] = entities(tt, 'bus', 'tv-gtfsr-bus').map((r) => r?.e);
    expect(pick(bus!)).toEqual(['bus', 'Route 200', 'Route 200', 'Bus', '14-200-aus-1', 'Bulleen Terminus', '#FF8200']);
    expect(pick(sky!).slice(0, 5)).toEqual(['bus', 'SkyBus - Melbourne Airport - Melbourne City', 'SkyBus - Melbourne Airport - Melbourne City', 'SkyBus', '11-SKY-vpt-1']);
    const [vl] = entities(tt, 'vline', 'tv-gtfsr-vline').map((r) => r?.e);
    expect(pick(vl!)).toEqual(['intercity', 'Ballarat', 'Ballarat Line', 'V/Line', 'Ballarat', 'Southern Cross', '#8F1A95']);
  });
  it('constructed feed: leaves out what is stale or outside the city', async () => {
    const tt = await fixtureTimetable();
    expect(entities(tt, 'metro', 'x')[3]).toBeNull(); // fifteen minutes old
    expect(entities(tt, 'bus', 'x')[2]).toBeNull(); // Bairnsdale
    expect(entities(tt, 'vline', 'x')[1]).toBeNull(); // Bendigo
  });
  it('constructed feed: still shows a tram on a route the timetable lacks, and says so', async () => {
    const tt = await fixtureTimetable(), r = entities(tt, 'tram', 'tv-gtfsr-tram')[3]!;
    expect([r.known, r.e.kind, r.e.label, r.e.props.color, r.e.props.line]).toEqual([false, 'tram', '999', '#78BE20', 'Route 999']);
    expect(vehicleEntity('x', 'tram', vehiclePositions(positionsFeed('tram')).vehicles[0], undefined, undefined, now)?.e.label).toBe('96'); // no timetable at all
    expect(unknownLine('metro', undefined, '02-XYZ--1-T2-1').short).toBe('XYZ');
  });
  it('constructed alerts: keeps what is in effect in the city, with its line and place', async () => {
    const tt = await fixtureTimetable(), m = alertEvents('tv-gtfsr-alerts', 'metro', alertsFeed('metro'), tt, now);
    expect(m.map((e) => e.id)).toEqual(['tv-gtfsr-alerts:metro:constructed-alert-1', 'tv-gtfsr-alerts:metro:constructed-alert-2']);
    expect(m[0].props.routes).toEqual(['Frankston']); // what the trains on it carry as props.route
    expect([m[0].title, m[0].props.lines, m[0].props.effect, m[0].severity, m[0].start, m[0].url, m[0].detail]).toEqual(['Frankston line: buses replace trains between Caulfield and Moorabbin', ['Frankston Line'], 'no service', 3, now - 3600e3, 'https://www.ptv.vic.gov.au/', 'Buses replace trains between Caulfield and Moorabbin while maintenance works take place. · Cause: maintenance']);
    expect(m[1].severity).toBe(0); // severity_level INFO, though the network-wide alert names no line
    const [t] = alertEvents('tv-gtfsr-alerts', 'tram', alertsFeed('tram'), tt, now);
    expect([t.props.lines, t.place, t.lat, t.severity, t.props.color]).toEqual([['Route 96'], 'Glenferrie Rd/Wattletree Rd (stop 45)', -37.8624552, 2, '#C6007E']);
    expect(alertEvents('tv-gtfsr-alerts', 'bus', alertsFeed('bus'), tt, now)).toEqual([]); // a town bus in Bairnsdale
  });
});

describe.runIf(VIC)('Victorian realtime, from a real reply', () => {
  // the tram feed as it answered with a key at 13:17 UTC on 6 December 2026, a quarter past midnight in Melbourne: eight trams
  const feed = vehiclePositions(readFileSync(join(FX, 'tv-gtfsr-tram.vehicle-positions.pb'))), seen = feed.t! + 30e3;
  it('real reply: names trams by route, numbers them by fleet number, and gives their class', () => {
    expect(feed.vehicles.length).toBe(8);
    const e = feed.vehicles.map((v) => vehicleEntity('tv-gtfsr-tram', 'tram', v, undefined, feed.t, seen)?.e).filter(Boolean) as Entity[];
    const c1 = e.find((x) => x.id === 'tv-gtfsr-tram:3020')!;
    expect([c1.kind, c1.label, c1.props.vehicle, c1.props.fleet]).toEqual(['tram', '48', '3020', 'C1 class']);
    expect(new Set(e.map((x) => x.props.fleet))).toEqual(new Set(['C1 class', 'Z3 class', 'A2 class', 'B2 class', 'E class']));
  });
});

describe('Victorian adapters', () => {
  it('load in Victoria and nowhere else, and wait for TRANSPORT_VIC_KEY', async () => {
    const all = (await loadAdapters(undefined, { all: true })).filter((a) => a.id.startsWith('tv-gtfsr-')), here = await loadAdapters();
    expect(all.map((a) => a.id).sort()).toEqual(['tv-gtfsr-alerts', 'tv-gtfsr-bus', 'tv-gtfsr-metro-train', 'tv-gtfsr-tram', 'tv-gtfsr-vline']);
    for (const a of all) { expect([a.id, a.where, a.requires]).toEqual([a.id, 'AU-VIC', ['TRANSPORT_VIC_KEY']]); expect(belongsHere(a)).toBe(VIC); expect(a.intervalMs).toBeGreaterThanOrEqual(30e3); }
    expect(here.filter((a) => a.id.startsWith('tv-gtfsr-')).length).toBe(VIC ? 5 : 0);
  });
  it('asks nothing of the portal without a key', async () => {
    let asked = 0;
    await expect(tv({ buffer: async () => { asked++; return Buffer.alloc(0); }, secret: () => undefined }, '/tram/vehicle-positions')).rejects.toThrow(/TRANSPORT_VIC_KEY/);
    expect(asked).toBe(0);
  });
  it('round-trips the zips it writes for the bake', async () => {
    const dir = mkdtempSync(join(tmpdir(), 'vic-zip-')), f = join(dir, 'a.zip');
    try {
      writeFileSync(f, zipFiles({ 'routes.txt': 'route_id\n"r1"\n', 'big.txt': 'x,'.repeat(50_000) }));
      const es = zipEntries(f), text = async (n: string) => { let s = ''; for await (const c of entryStream(f, es.find((e) => e.name === n)!)) s += c; return s; };
      expect(es.map((e) => [e.name, e.method, e.size])).toEqual([['routes.txt', 8, 14], ['big.txt', 8, 100_000]]);
      expect(await text('routes.txt')).toBe('route_id\n"r1"\n'); expect((await text('big.txt')).length).toBe(100_000);
    } finally { rmSync(dir, { recursive: true, force: true }); }
  });
});

describe('trams on the map', () => {
  it('are vehicles that run on rails, with a layer of their own in Victoria only', () => {
    expect(MOVING.has('tram') && RAIL.has('tram')).toBe(true);
    expect(layerOfEntity({ kind: 'tram', source: 'tv-gtfsr-tram' } as Entity)?.id).toBe(VIC ? 'trams' : undefined);
    expect(layerOfEntity({ kind: 'suburban', source: 'tv-gtfsr-metro-train' } as Entity)?.id).toBe('commuter');
  });
  it.runIf(CITY.id === 'sydney')('leave Sydney\'s layers as they were', () => expect(LAYERS.map((l) => l.id)).toEqual([
    // walking, riding and active-flow: offered at run time only where meta.json lists p tiles (live/people-layers.ts)
    'commuter', 'rail', 'bus', 'air', 'sea', 'traffic', 'walking', 'riding', 'stations', 'transitalerts', 'buoys', 'marine', 'sky', 'weatheralerts', 'radar', 'cameras', 'roads', 'speed', 'construction', 'bikes', 'ev', 'crashes', 'counters', 'active-flow',
    'sports', 'stage', 'culture', 'community', 'venues', 'art', 'graffiti', '311', 'dev', 'meetings', 'outages', 'safety', 'wildlife', 'air-sensors', 'infra',
  ]));
});

// ---- the whole timetable, where a copy is cached ---------------------------------------------------
const WHOLE = [join(ROOT, '.geo/melbourne/misc/ptv-gtfs.zip'), join(ROOT, 'data/melbourne/ptv-gtfs/gtfs.zip')].find(existsSync);
describe.runIf(!!WHOLE)('the whole Victorian timetable (cached copy)', () => {
  let tt = emptyTimetable();
  it('reads', async () => { const dir = mkdtempSync(join(tmpdir(), 'vic-whole-')); try { tt = await readTimetable(WHOLE!, join(dir, 'work')); } finally { rmSync(dir, { recursive: true, force: true }); } expect(tt.trips.size).toBeGreaterThan(400_000); }, 120e3);
  it('names every trip\'s line from the trip id alone', () => {
    const wrong: string[] = []; let n = 0;
    for (const [trip, leg] of tt.trips) { n++; const l = tt.keys.get(idKey(trip) ?? ''); if (l !== tt.legs[leg].line) wrong.push(`${trip} → ${l?.id} (not ${tt.legs[leg].line.id})`); }
    expect(n).toBe(tt.trips.size); expect(wrong.slice(0, 5)).toEqual([]);
    expect([...tt.lines.values()].filter((l) => tt.keys.get(idKey(l.id) ?? '') !== l).map((l) => l.id)).toEqual([]);
  });
  it('gives every train line and tram route a track key of its own', () => {
    const by = new Map<string, Set<string>>();
    for (const l of tt.lines.values()) if (kindOf(l) !== 'bus') (by.get(lineKey(l)) ?? by.set(lineKey(l), new Set()).get(lineKey(l))!).add(l.folder);
    expect([...by].filter(([, f]) => f.size > 1).map(([k]) => k)).toEqual([]); // V/Line's corridors share a key on purpose, within folder 1
    expect([...by.keys()].filter((k) => /^\d+$/.test(k)).length).toBe(24); // the tram routes
  });
  it('agrees with the routes checked by hand against Transport Victoria\'s published ones', () => {
    // transport.vic.gov.au route pages, read 4 December 2026: the Frankston line, tram routes 96, 109 and 1, bus route 200. The page
    // calls route 200 "City (Queen Street) - Bulleen via Kew Junction"; the timetable leaves out "(Queen Street)". The map says "Route 200".
    const at = (m: Mode, id: string) => { const l = findLine(tt, m, id)!; return [lineName(l), l.long, kindOf(l)]; };
    expect(at('metro', 'aus:vic:vic-02-FKN:')).toEqual(['Frankston Line', 'Frankston Line', 'suburban']);
    expect(at('tram', 'aus:vic:vic-03-96:')).toEqual(['Route 96', 'East Brunswick - St Kilda Beach', 'tram']);
    expect(at('tram', 'aus:vic:vic-03-109:')).toEqual(['Route 109', 'Box Hill - Port Melbourne', 'tram']);
    expect(at('tram', 'aus:vic:vic-03-1:')).toEqual(['Route 1', 'East Coburg - South Melbourne Beach', 'tram']);
    expect(at('bus', '14-200-aus-1')).toEqual(['Route 200', 'City - Bulleen via Kew Junction', 'bus']);
  });
});
