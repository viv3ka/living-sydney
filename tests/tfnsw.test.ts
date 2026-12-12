import { describe, expect, it } from 'vitest';
import { BUS_COLOR, busBody, busLine, emptySchedule, fleetName, kindOf, lineName, readVehicles, stopName, type Mode, type Route, type Vehicle } from '../server/src/adapters/transit/_tfnsw.ts';
import { vehicleEntity } from '../server/src/adapters/transit/tfnsw-vehicles.ts';
import { severity } from '../server/src/adapters/transit/tfnsw-alerts.ts';
import { clip, laid, nearAny, unkink } from '../server/src/adapters/transit/_shapes.ts';
import { MOVING, RAIL, type Entity } from '../shared/model.ts';
import { CITY } from '../shared/city.ts';
import { layerOfEntity } from '../web/src/live/layers.ts';
import { HERE } from '../server/src/core/adapter.ts';

/** Transport for NSW's feeds, tested where their adapters load. */
const NSW = HERE.has('AU-NSW');

// a few bytes of protobuf, enough to write a GTFS-realtime feed with TfNSW's extensions
const varint = (n: number) => { const b: number[] = []; do { let x = n % 128; n = Math.floor(n / 128); if (n) x |= 128; b.push(x); } while (n); return Buffer.from(b); };
const V = (f: number, n: number) => Buffer.concat([varint(f * 8), varint(n)]);
const F = (f: number, x: number) => { const b = Buffer.alloc(4); b.writeFloatLE(x); return Buffer.concat([varint(f * 8 + 5), b]); };
const L = (f: number, ...parts: (Buffer | string)[]) => { const body = Buffer.concat(parts.map((p) => (typeof p === 'string' ? Buffer.from(p) : p))); return Buffer.concat([varint(f * 8 + 2), varint(body.length), body]); };

const route = (o: Partial<Route>): Route => ({ id: 'r', line: '', long: '', desc: '', color: '#888888', type: 2, agency: 'SydneyTrains', ...o });
const { lat, lon } = CITY.center, now = Date.UTC(2026, 11, 3, 8);
const vehicle = (o: Partial<Vehicle>): Vehicle => ({ id: 'v1', lat, lon, t: now - 20e3, cars: 0, ...o });

describe.runIf(NSW)('TfNSW modes', () => {
  it('maps each feed to a kind of vehicle', () => {
    const cases: [Mode, Partial<Route> | undefined, string | null][] = [
      ['trains', { line: 'T1', agency: 'SydneyTrains' }, 'suburban'],
      ['trains', { line: 'CCN', agency: 'NSWTrains' }, 'intercity'],
      ['trains', { line: 'BMT', agency: 'NSWTrains' }, 'intercity'],
      ['trains', { line: 'WST', agency: 'NSWTrains' }, null], // regional: runs far outside the city
      ['trains', undefined, null], // empty runs carry no public route
      ['metro', { line: 'M1', agency: 'SMNW' }, 'metro'],
      ['lightrail', { line: 'L2', agency: 'SLR' }, 'lightrail'],
      ['ferries', { line: 'F1', agency: 'SF' }, 'ferry'],
      ['buses', undefined, 'bus'],
    ];
    for (const [mode, r, kind] of cases) expect([mode, r?.line, kindOf(mode, r && route(r))]).toEqual([mode, r?.line, kind]);
  });
  it('gives every kind a place on the map', () => {
    for (const k of ['suburban', 'intercity', 'metro', 'lightrail', 'bus', 'ferry'] as const) {
      expect(MOVING.has(k)).toBe(true);
      expect(layerOfEntity({ kind: k, source: 'tfnsw-trains' } as Entity)?.id).toBeTruthy();
    }
    for (const k of ['suburban', 'intercity', 'metro']) expect(RAIL.has(k as never)).toBe(true);
  });
  it('names lines the way the network does', () => {
    expect(lineName(route({ line: 'T1', long: 'Emu Plains or Richmond to City', desc: 'T1 North Shore & Western Line' }))).toBe('T1 North Shore & Western Line');
    expect(lineName(route({ line: 'CCN', long: 'Central to Newcastle', desc: 'Central Coast & Newcastle Line', agency: 'NSWTrains' }))).toBe('Central Coast & Newcastle Line');
    expect(lineName(route({ line: 'F1', long: 'Manly', desc: 'Sydney Ferries Network', agency: 'SF' }))).toBe('F1 Manly');
    expect(busLine('2508_161')).toBe('161');
    expect(busLine('2436_M30')).toBe('M30');
  });
  it('reads fleet names and bus bodies', () => {
    expect(fleetName('A', new Map([['A', 'Waratah']]))).toBe('Waratah');
    expect(fleetName('Q', new Map())).toBeUndefined();
    expect(fleetName('Volvo~B12BLEA~Volgren~CR228L')).toBe('Volvo B12BLEA');
    expect(fleetName('CitadisX05')).toBe('Alstom Citadis X05');
    expect(fleetName('USet-Urbos3')).toBe('CAF Urbos 3');
    expect(fleetName('CAF Urbos 100 Light Rail Vehicle')).toBe('CAF Urbos 100');
    expect(fleetName('Alstom Metropolis')).toBe('Alstom Metropolis');
    expect(busBody('Volvo~B12BLEA~Volgren~CR228L')).toBe('articulated');
    expect(busBody('Bustech~CDi~Bustech~CDi')).toBe('double-decker');
    expect(busBody('Scania~K310UB~Volgren~Optimus')).toBeUndefined();
  });
  it('names a platform by its station', () => {
    const s = emptySchedule(); s.stops.set('2000', { name: 'Central Station', lat, lon, parent: '' }); s.stops.set('200011', { name: 'Central Station, Platform 11', lat, lon, parent: '2000' }); s.stops.set('9', { name: 'Circular Quay, Wharf 3, Side A', lat, lon, parent: '' });
    expect(stopName(s, '200011')).toBe('Central Station');
    expect(stopName(s, '9')).toBe('Circular Quay');
    expect(stopName(s, 'nope')).toBeUndefined();
  });
});

describe.runIf(NSW)('TfNSW realtime', () => {
  it('decodes vehicle positions with the fleet model and carriage extensions', () => {
    const car = L(1007, V(1, 1)), feed = Buffer.concat([
      L(1, L(1, '2.0'), V(3, now / 1000)),
      L(2, L(1, 'e1'), L(4,
        L(1, L(1, 'trip-1'), L(5, 'APS_1a'), V(6, 1)),
        L(2, F(1, lat), F(2, lon), F(3, 90), F(5, 12.5)),
        V(4, 2), V(5, now / 1000 - 20), L(7, '2000011'),
        L(8, L(1, 'set-A12'), L(2, 'A12'), L(1007, L(3, 'A'))),
        V(9, 3), car, car, car, car, car, car, car, car,
      )),
      L(2, L(1, 'e2'), L(4, L(2, F(1, 0), F(2, 0)))), // no position: skipped
    ]);
    const { t, vehicles } = readVehicles(feed);
    expect(t).toBe(now);
    expect(vehicles).toHaveLength(1);
    const v = vehicles[0];
    expect({ ...v, lat: undefined, lon: undefined }).toEqual({ id: 'set-A12', label: 'A12', trip: 'trip-1', route: 'APS_1a', dir: 1, lat: undefined, lon: undefined, bearing: 90, speed: 12.5, t: now - 20e3, status: 2, stop: '2000011', occupancy: 3, model: 'A', cars: 8 });
    expect(v.lat).toBeCloseTo(lat, 4);
  });

  it('turns trains, buses and ferries into map entities', () => {
    const s = emptySchedule();
    s.routes.set('APS_1a', route({ id: 'APS_1a', line: 'T8', desc: 'T8 Airport & South Line', color: '#00954C' }));
    s.routes.set('WST_1', route({ id: 'WST_1', line: 'WST', desc: 'Western Region', agency: 'NSWTrains' }));
    s.headsign.set('trip-1', 'Macarthur'); s.fleet.set('A', 'Waratah');
    const tr = vehicleEntity('tfnsw-trains', 'trains', vehicle({ route: 'APS_1a', trip: 'trip-1', model: 'A', cars: 8, stop: 'signal-1234' }), s, now)!;
    expect(tr).toMatchObject({ id: 'tfnsw-trains:v1', kind: 'suburban', label: 'T8', basis: 'observed', props: { route: 'T8', line: 'T8 Airport & South Line', color: '#00954C', to: 'Macarthur', fleet: 'Waratah', cars: 8 } });
    expect(tr.props.stop).toBeUndefined(); // Sydney Trains' stop ids are signalling locations

    const bus = vehicleEntity('tfnsw-buses', 'buses', vehicle({ id: '2436_8812_trip', label: '1234', route: '2508_161', model: 'Volvo~B12BLEA~Volgren~CR228L' }), undefined, now)!;
    expect(bus).toMatchObject({ id: 'tfnsw-buses:2436-1234', kind: 'bus', label: 'Route 161', props: { route: '2508_161', color: BUS_COLOR, fleet: 'Volvo B12BLEA', body: 'articulated', vehicle: '1234' } });

    const fs = emptySchedule(); fs.routes.set('9-F1-sj2-1', route({ id: '9-F1-sj2-1', line: 'F1', long: 'Manly', desc: 'Sydney Ferries Network', color: '#00774B', agency: 'SF' }));
    const ferry = vehicleEntity('tfnsw-ferries', 'ferries', vehicle({ id: 'Freshwater', route: '9-F1-sj2-1', model: 'Freshwater' }), fs, now)!;
    expect(ferry).toMatchObject({ kind: 'ferry', label: 'F1', props: { route: 'F1', line: 'F1 Manly', vehicle: 'Freshwater', fleet: 'Freshwater' } });
  });

  it('leaves out what is stale, elsewhere, regional or out of service', () => {
    const s = emptySchedule(); s.routes.set('APS_1a', route({ id: 'APS_1a', line: 'T8' })); s.routes.set('WST_1', route({ id: 'WST_1', line: 'WST', agency: 'NSWTrains' }));
    const e = (o: Partial<Vehicle>) => vehicleEntity('tfnsw-trains', 'trains', vehicle({ route: 'APS_1a', ...o }), s, now);
    expect(e({})).not.toBeNull();
    expect(e({ t: now - 11 * 60e3 })).toBeNull();
    expect(e({ t: undefined })).toBeNull();
    expect(e({ lat: -32.9, lon: 151.8 })).toBeNull(); // Newcastle
    expect(e({ route: 'WST_1' })).toBeNull();
    expect(e({ route: 'RTTA_DEF' })).toBeNull();
    expect(e({ route: undefined })).toBeNull();
  });
});

describe.runIf(NSW)('TfNSW alerts', () => {
  it('ranks rail trouble above bus trouble, and old planned work lower', () => {
    expect(severity(1, true, 'No trains', undefined, now)).toBe(3);
    expect(severity(1, true, 'No trains', now - 5 * 86400e3, now)).toBe(2);
    expect(severity(1, false, 'Stop closed', now, now)).toBe(1);
    expect(severity(3, true, 'Delays', now, now)).toBe(2);
    expect(severity(6, true, 'Buses replace trains between Lidcombe and Bankstown', now, now)).toBe(2);
    expect(severity(6, true, 'Timetable changes', now, now)).toBe(1);
    expect(severity(6, false, 'Route 333 detours', now, now)).toBe(0);
    expect(severity(11, false, 'Lift out of service', now, now)).toBe(1);
  });
});

describe.runIf(NSW)('TfNSW shapes', () => {
  it('keeps only the parts of a line inside the city', () => {
    const { south, north, west, east } = CITY.bounds, mid = (west + east) / 2;
    const runs = clip([[south - 1, mid], [south + 0.1, mid], [south + 0.2, mid], [north + 1, mid], [north - 0.1, mid], [north - 0.2, mid]]);
    expect(runs).toHaveLength(2);
    expect(runs.map((r) => r.length)).toEqual([2, 2]);
  });
});

describe('each direction on its own track', () => {
  // a 2 km track running north, and its pair 3.4 m to the west (37e-6 degrees of longitude here)
  const line = (dx: number) => Array.from({ length: 50 }, (_, i) => [-33.9 + i * 4e-4, 151.2 + dx] as [number, number]);
  const up = line(0), down = line(-37e-6).reverse(), same = [...up].reverse();
  it('keeps both directions where the timetable lays them a few metres apart (light rail, Metro)', () => {
    expect(laid('lightrail', [{ d: '0', path: up }, { d: '1', path: down }], 70).map((a) => a.dir)).toEqual([0, 1]);
  });
  it('draws a line once where both directions share a centreline (Sydney Trains), or for ferries', () => {
    expect(laid('suburban', [{ d: '0', path: up }, { d: '1', path: same }], 70)).toEqual([{ path: up }]);
    expect(laid('ferry', [{ d: '0', path: up }, { d: '1', path: down }], 250)).toEqual([{ path: up }]);
  });
  it('draws a line once where the timetable gives no direction', () => {
    expect(laid('lightrail', [{ d: '', path: up }, { d: '', path: down }], 70)).toEqual([{ path: up }]);
  });
});

describe('a line passes its stops straight', () => {
  // QVB, as TfNSW's L2 shape draws it: points 10 m apart running north, and one 2 m aside on the platform's coordinate
  const m = 1 / 110574, e = 1 / (111320 * Math.cos((33.87 * Math.PI) / 180)), at = (x: number, y: number) => [-33.8716 + y * m, 151.207 + x * e] as [number, number];
  const line = [at(-1.3, -18), at(-1.5, -8.1), at(-3.6, -0.3), at(-1.8, 11.9), at(-2, 21.9)], platform = at(-3.6, -0.3);
  it('drops the step aside to the platform', () => {
    expect(unkink(line, nearAny([platform]))).toEqual([line[0], line[1], line[3], line[4]]);
  });
  it('keeps a point on a platform that lies on the line, and a curve away from any platform', () => {
    const straight = [at(0, -10), at(0, 0), at(0, 10)];
    expect(unkink(straight, nearAny([at(0, 0)]))).toEqual(straight);
    expect(unkink(line, nearAny([at(50, 50)]))).toEqual(line);
  });
});
