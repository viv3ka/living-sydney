import { beforeEach, describe, expect, it } from 'vitest';
import { isTransitBoat, transitDraws } from '../server/src/adapters/sea/_ais.ts';
import { Intelligence } from '../server/src/intel/engine.ts';
import { Store } from '../server/src/core/store.ts';
import type { Entity } from '../shared/model.ts';
import { CITY } from '../shared/city.ts';

const MIN = 60e3, t0 = Date.UTC(2026, 11, 31, 22, 16);
const ais: Entity = { id: 'openwaters:1', kind: 'vessel', source: 'openwaters', basis: 'observed', label: 'Narrabeen', lat: -33.8553, lon: 151.1887, speed: 4, t: t0, props: { class: 'passenger', length: 70 } };
const ferry: Entity = { id: 'tfnsw-ferries:Narrabeen', kind: 'ferry', source: 'tfnsw-ferries', basis: 'observed', label: 'F1', lat: -33.83, lon: 151.26, t: t0, props: { vehicle: 'Narrabeen' } };

describe('a boat both AIS and a transit feed report', () => {
  beforeEach(() => { transitDraws('a', [], 0); transitDraws('b', [], 0); });
  it('is left to the transit feed only while that feed draws it', () => {
    transitDraws('a', ['Narrabeen', undefined], t0 + 5 * MIN); transitDraws('b', ['Ocean Wave'], t0 + 5 * MIN);
    expect(isTransitBoat('NARRABEEN', t0)).toBe(true); expect(isTransitBoat(undefined, t0)).toBe(false);
    transitDraws('a', [], t0 + 5 * MIN); // at its wharf between services
    expect(isTransitBoat('NARRABEEN', t0)).toBe(false); expect(isTransitBoat('OCEAN WAVE', t0)).toBe(true);
    expect(isTransitBoat('OCEAN WAVE', t0 + 6 * MIN)).toBe(false); // the feed fell silent
  });
});

describe.runIf(CITY.id === 'sydney')('a report of a ship in the harbour', () => {          // Sydney Harbour: another city has no such report
  const id = 'inner:openwaters:1';
  const start = () => { const s = new Store(), i = new Intelligence(s, null); s.entities.set(ais.id, ais); i.tick(t0); return { s, i }; };
  it('points at the ferry the ship becomes, and back', () => {
    const { s, i } = start(); expect(s.observations.get(id)).toMatchObject({ evidence: [ais.id], t: t0 });
    s.entities.delete(ais.id); s.entities.set(ferry.id, ferry); i.tick(t0 + MIN);
    expect(s.observations.get(id)).toMatchObject({ evidence: [ferry.id], sources: ['tfnsw-ferries'], lat: ferry.lat, lon: ferry.lon, t: t0, expires: t0 + 120 * MIN });
    s.entities.delete(ferry.id); s.entities.set(ais.id, ais); i.tick(t0 + 2 * MIN);
    expect(s.observations.get(id)).toMatchObject({ evidence: [ais.id], sources: ['openwaters'] });
  });
  it('is withdrawn once no feed has the ship, but not for a moment\'s gap', () => {
    const { s, i } = start(); s.entities.delete(ais.id); i.tick(t0 + MIN); s.sweep(t0 + 2 * MIN); expect(s.observations.has(id)).toBe(true);
    s.entities.set(ais.id, ais); i.tick(t0 + 2 * MIN); s.sweep(t0 + 10 * MIN); expect(s.observations.has(id)).toBe(true);
    s.entities.delete(ais.id); i.tick(t0 + 10 * MIN); i.tick(t0 + 12 * MIN); s.sweep(t0 + 14 * MIN); expect(s.observations.has(id)).toBe(false);
  });
});
