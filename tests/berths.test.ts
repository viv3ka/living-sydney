import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { Harbour, lying, middle, resting, type Reach } from '../server/src/adapters/sea/_berths.ts';
import { Fleet, nice, reach, SEA } from '../server/src/adapters/sea/_ais.ts';
import { rigOf } from '../server/src/adapters/sea/_ships.ts';
import { toLat, toLon, toX, toZ } from '../shared/geo.ts';
import { MODELS } from '../web/src/live/models.ts';
import { sailModel } from '../web/src/live/sailing.ts';

const yacht: Reach = { bow: 6, stern: 6, port: 2, starboard: 2 }, turn = (a: number, b: number) => Math.abs((((a - b) % 180) + 270) % 180 - 90);
/** A walkway 100 m long running east along z 0, in decimetres, each point a step from the last. */
const walk = new Harbour({ pontoons: [[0, 0, 1000, 0, 0, 20, -1000, 0, 0, -20]] });

describe('how a still vessel lies', () => {
  it('points into the wind where it can swing', () => {
    expect(walk.lie(50, 60, yacht, 130)).toMatchObject({ heading: 130, how: 'swinging' });
    expect(walk.lie(50, 60, yacht)).toBeUndefined();
  });
  it('is made fast where it would strike something as it swung, whatever the wind', () => {
    for (const from of [0, 45, 200, undefined]) expect(walk.lie(50, 9, yacht, from)!.how).toBe('berthed');
  });
  it('lies end-on to a long walkway if small, along it if a ship', () => {
    expect(turn(walk.lie(50, 9.5, yacht, 45)!.heading, 0)).toBeLessThan(1);
    expect(turn(walk.lie(50, 8, { bow: 30, stern: 30, port: 5, starboard: 5 }, 45)!.heading, 90)).toBeLessThan(1);
  });
  it('tells the bow from the stern by where the antenna is', () => {
    const r = { bow: 11, stern: 1, port: 2, starboard: 2 }; // the antenna is right aft: 14 m off the walkway, its bow is in; 3.5 m off, its stern is
    expect(Math.cos((walk.lie(50, 14, r, 45)!.heading * Math.PI) / 180)).toBeGreaterThan(0.99); expect(Math.cos((walk.lie(50, 3.5, r, 45)!.heading * Math.PI) / 180)).toBeLessThan(-0.99);
  });
  it('puts the hull, not the antenna, at the fix', () => {
    const [x, z] = middle(0, 0, 90, { bow: 61, stern: 11, port: 8, starboard: 2 }); expect(x).toBeCloseTo(25); expect(z).toBeCloseTo(-3);
  });
  it('holds a berth while the fixes wander, and a heading in a calm', () => {
    const at = (x: number, z: number) => ({ lat: toLat(z), lon: toLon(x) }), a = lying('b', at(50, 9.5), yacht, { from: 45, mps: 5 }, walk)!, b = lying('b', at(53, 7), yacht, { from: 200, mps: 5 }, walk)!;
    expect(b).toEqual(a); expect(resting('b', at(53, 7))).toBe(true); expect(resting('b', at(90, 7))).toBe(false);
    lying('s', at(50, 90), yacht, { from: 45, mps: 5 }, walk); expect(lying('s', at(50, 91), yacht, { from: 200, mps: 0.5 }, walk)!.heading).toBe(45); expect(lying('s', at(50, 91), yacht, { from: 200, mps: 6 }, walk)!.heading).toBe(200);
  });
});

describe.skipIf(!existsSync('shared/berths/sydney.json') || SEA[0] > -33 || SEA[1] < 150)('in Sydney', () => {
  const ctx: any = { cacheGet: () => undefined, cacheSet() {}, getEnv: () => ({ value: { windDir: 50, windMps: 9 } }) };
  it('lays the James Craig along the museum\'s pier, bow in, port side to, as she is photographed there', () => {
    const f = new Fleet('test', ctx), at = { mmsi: '503493000', sog: 0.1, cog: 165.8, nav: 5, t: Date.now() };
    f.learn(at.mmsi, { name: 'SV JAMES CRAIG', type: 36, imo: 8676788, length: 72, beam: 10, bow: 61, stern: 11, port: 8, starboard: 2 });
    for (const [lat, lon] of [[-33.8681867, 151.19971], [-33.8681733, 151.1997117]]) {
      const e = f.entity({ ...at, lat, lon })!; expect(e.label).toBe('SV James Craig'); expect(e.props.lies).toBe('berthed'); expect(Math.abs(e.heading! - 225)).toBeLessThan(2);
      expect(Math.hypot(toX(e.lon) - toX(lon), toZ(e.lat) - toZ(lat))).toBeGreaterThan(20); expect(sailModel(e.label, e.props, e.speed)).toBe('jamescraig');
    }
  });
  it('leaves a heading that is reported alone', () => {
    const f = new Fleet('test', ctx); expect(f.entity({ mmsi: '503000999', lat: -33.85, lon: 151.24, sog: 0, hdg: 310, t: Date.now() })).toMatchObject({ heading: 310 });
  });
});

describe('what AIS says of a hull', () => {
  it('reads where the antenna is, and puts it amidships when only the size is given', () => {
    expect(reach({ bow: 61, stern: 11, port: 8, starboard: 2 }, 72, 10)).toEqual({ bow: 61, stern: 11, port: 8, starboard: 2 });
    expect(reach({ stern: 12, starboard: 4 }, 12, 4)).toEqual({ bow: 6, stern: 6, port: 2, starboard: 2 });
    expect(reach({ bow: 100, stern: 49, port: 2, starboard: 2 }, 14.9, 4).bow).toBeCloseTo(10);
  });
  it('keeps SV and MV in capitals', () => { expect(nice('SV JAMES CRAIG')).toBe('SV James Craig'); expect(nice('MV CLEARVIEW')).toBe('MV Clearview'); });
  it('takes a ship\'s rig from her record', () => {
    const s = (about: string): any => ({ q: 'Q1', name: '', facts: [], about, t: 0 });
    expect(rigOf(s('Three-masted barque built in 1874'))).toBe('barque'); expect(rigOf(s('Australian barquentine'))).toBe('barquentine'); expect(rigOf(s('Cruise ship'))).toBeUndefined(); expect(rigOf(undefined)).toBeUndefined();
  });
});

describe('sailing vessels\' models', () => {
  it('chooses by name, rig, beam and whether it is under way', () => {
    expect(sailModel('SV James Craig', { length: 72, status: 'Under sail' }, 3)).toBe('jamescraig_set');
    expect(sailModel('Soren Larsen', { length: 44, rig: 'brigantine' })).toBe('rig_brigantine');
    expect(sailModel('Sailing vessel', { length: 14, beam: 4 }, 0.1)).toBe('sail_down'); expect(sailModel('Sailing vessel', { length: 14, beam: 4 }, 3)).toBe('sail');
    expect(sailModel('Sailing vessel', { length: 12, beam: 7 })).toBe('cat_down'); expect(sailModel('Sailing vessel', {})).toBe('sail_down');
  });
  it('builds each of them sound, and the James Craig to her measurements', () => {
    for (const k of Object.keys(MODELS).filter((k) => /^(jamescraig|rig_|cat|sail)/.test(k))) { const g = MODELS[k].geo, p = g.getAttribute('position').array; expect(p.every(Number.isFinite), k).toBe(true); expect(g.getAttribute('normal').array.every(Number.isFinite), k).toBe(true); expect(p.length / 9, k).toBeLessThan(6000); }
    const b = MODELS.jamescraig.geo.boundingBox!; expect(b.min.z).toBeCloseTo(-35, 0); expect(b.max.y).toBeCloseTo(33, 0);
  });
});
