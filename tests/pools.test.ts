import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import type { PoolSite } from '../shared/city.js';

const sydney = JSON.parse(readFileSync(new URL('../shared/cities/sydney.json', import.meta.url), 'utf8')) as { pools: PoolSite[]; views: { name: string; lat: number; lon: number }[] };
const metres = (a: number[], b: number[]) => Math.hypot((a[0] - b[0]) * 92300, (a[1] - b[1]) * 110900);

describe("Sydney's pools", () => {
  it('gives each site its own id, one to three basins, and depths a person could swim in', () => {
    expect(new Set(sydney.pools.map((p) => p.id)).size).toBe(sydney.pools.length);
    for (const p of sydney.pools) {
      expect(p.basins.length, p.id).toBeGreaterThan(0); expect(p.basins.length, p.id).toBeLessThanOrEqual(3); // MAXB in the pools shader
      for (const b of p.basins) { expect(b.ring.length, p.id).toBeGreaterThan(2); expect(b.deep[0], p.id).toBeGreaterThan(0); expect(b.deep[1], p.id).toBeGreaterThanOrEqual(b.deep[0]); expect(b.deep[1], p.id).toBeLessThan(6); }
    }
  });
  it('sets every ocean bath low enough for a high tide and a big sea to break into it', () => {
    // the highest tides stand about a metre above mean sea level, and the shader's biggest wave some 1.8 m above that
    for (const p of sydney.pools.filter((q) => q.ocean)) { expect(p.deck, p.id).toBeGreaterThanOrEqual(1); expect(p.deck, p.id).toBeLessThan(2.2); }
  });
  it('points every pool on the tour at a pool that is modelled', () => {
    const stops = sydney.views.filter((v) => /Pool|Baths|Icebergs/.test(v.name)); expect(stops.length).toBe(11);
    for (const v of stops) expect(Math.min(...sydney.pools.flatMap((p) => p.basins.flatMap((b) => b.ring.map((q) => metres(q, [v.lon, v.lat]))))), v.name).toBeLessThan(80);
  });
});
