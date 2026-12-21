import { describe, expect, it } from 'vitest';
import { CARRIERS, carrierFlight, notAircraft } from '../server/src/adapters/air/_privacy.ts';
import { REACH, lolEvery } from '../server/src/adapters/air/aircraft.ts';
import { distM } from '../server/src/core/adapter.ts';
import { BOUNDS } from '../shared/model.ts';
import { CITY } from '../shared/city.ts';

/** An aircraft as the providers send it: the callsign padded to eight characters. */
const ac = (flight: string) => ({ hex: '7c6b2f', flight: flight.padEnd(8) });

describe('aircraft from a source with no owner or privacy data', () => {
  it.runIf(CITY.id === 'sydney')('shows the airlines that fly through Sydney', () => { expect(CARRIERS.size).toBeGreaterThan(40); for (const c of ['QFA432', 'JST501', 'VOZ815', 'QLK204D', 'RXA6117', 'ANZ102', 'UAE414', 'FDX5071']) expect(carrierFlight(ac(c)), c).toBe(true); });
  it('hides air ambulances, police, the air force and their contractors', () => { for (const c of ['AM262', 'POL30', 'RSCU201', 'ASY442', 'ENVY11', 'FD286', 'PFY7410', 'TFR21']) expect(carrierFlight(ac(c)), c).toBe(false); });
  it('hides anything flying under its registration', () => { for (const c of ['VHZXQ', 'ZKOKA', 'N628TS', '']) expect(carrierFlight(ac(c)), c).toBe(false); });
  it('lists each carrier once, by ICAO code, and none of Boston’s own', () => {
    const l = CITY.carriers ?? []; expect(new Set(l).size).toBe(l.length);
    for (const c of l) expect(c).toMatch(/^[A-Z]{3}$/);
    for (const c of ['JBU', 'SWA', 'RPA']) expect(CARRIERS.has(c), c).toBe(false);
  });
});

describe('the aircraft search', () => {
  it('reaches every corner of the map with at least 20 nautical miles to spare', () => {
    for (const [lat, lon] of [[BOUNDS.north, BOUNDS.west], [BOUNDS.north, BOUNDS.east], [BOUNDS.south, BOUNDS.west], [BOUNDS.south, BOUNDS.east]]) expect(REACH.nm - distM(REACH.lat, REACH.lon, lat, lon) / 1852).toBeGreaterThanOrEqual(20);
    expect(REACH.nm).toBeLessThanOrEqual(250);
  });
});

describe('adsb.lol\'s daily allowance', () => {
  const day = 86400e3, calls = (every: number) => day / every;
  it('keeps a city within it, with a key or without', () => { expect(calls(lolEvery(false))).toBeLessThanOrEqual(500); expect(calls(lolEvery(true))).toBeLessThanOrEqual(1000); });
  it('keeps the cities that share a server within it together', () => {
    for (const n of [2, 3]) { expect(n * calls(lolEvery(false, String(n)))).toBeLessThanOrEqual(500); expect(n * calls(lolEvery(true, String(n)))).toBeLessThanOrEqual(1000); }
    expect(lolEvery(true, 'two')).toBe(lolEvery(true)); expect(lolEvery(true, '0')).toBe(lolEvery(true)); // a setting it cannot read counts as one city
  });
});

describe('what is not an aircraft', () => {
  it('leaves out transmitters on towers and vehicles on the ground, and keeps aircraft', () => {
    expect(notAircraft({ hex: '7cf7cc', flight: 'SSM1    ', t: 'TWR' })).toBe(true);
    for (const category of ['C1', 'C2', 'C3']) expect(notAircraft({ hex: '7c0001', category }), category).toBe(true);
    for (const a of [{ hex: '7c6b2f', t: 'B738', category: 'A3' }, { hex: '7c0002', t: 'EC35', category: 'A7' }, { hex: '7c0003', category: 'B1' }]) expect(notAircraft(a), a.t ?? a.category).toBe(false);
  });
});
