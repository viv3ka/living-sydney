import { describe, expect, it } from 'vitest';
import { bends } from '../server/src/adapters/roads/_util.ts';
import { Drape, type Land } from '../web/src/live/drape.ts';
import { toLat, toLon } from '../shared/geo.ts';

type P = [number, number];
const M = 111320, off = (p: P, a: P, b: P) => { const k = Math.cos((p[0] * Math.PI) / 180), x = (q: P) => q[1] * k * M, y = (q: P) => q[0] * 110950, dx = x(b) - x(a), dy = y(b) - y(a), t = Math.min(1, Math.max(0, ((x(p) - x(a)) * dx + (y(p) - y(a)) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(x(p) - x(a) - t * dx, y(p) - y(a) - t * dy); };
const away = (road: P[], line: P[]) => Math.max(...road.map((p) => Math.min(...line.slice(1).map((b, i) => off(p, line[i], b)))));
describe('lines along roads', () => {
  // ten kilometres with a bend of 300 m every two, a point every 10 m
  const road = Array.from({ length: 1000 }, (_, i): P => [-33.85 + (i * 10) / 110950, 151.2 + (300 * Math.sin((i * 10 * Math.PI) / 1000)) / (M * 0.83)]);
  it('keep their bends, and the ends they had', () => {
    const line = bends(road); expect(line.length).toBeLessThan(120); expect(away(road, line)).toBeLessThan(5); expect(off(road[0], line[0], line[0])).toBeLessThan(1); expect(off(road.at(-1)!, line.at(-1)!, line.at(-1)!)).toBeLessThan(1);
    const nth = road.filter((_, i) => i % 50 === 0 || i === 999); expect(away(road, nth)).toBeGreaterThan(20);      // as they were kept before
  });
  it('a straight road needs its two ends, and a wild one is held to its most', () => {
    expect(bends(road.map(([a], i): P => [a, 151.2 + i * 1e-5]))).toHaveLength(2); expect(bends(road.map(([a], i): P => [a, 151.2 + (i % 2) * 0.01]), 4, 50).length).toBeLessThanOrEqual(50);
    expect(bends([])).toEqual([]); expect(bends([[1, 2]])).toEqual([[1, 2]]);
  });
  const at = (x: number, z: number): P => [toLat(z), toLon(x)];
  // flat land at 2 m with water from 300 to 700, a bridge at 20 m over it with ramps from 100 and 900, and a viaduct at 12 m over the road at 1500
  const deck = (x: number) => (x >= 100 && x <= 900 ? (x < 300 ? 2 + (x - 100) * 0.09 : x > 700 ? 2 + (900 - x) * 0.09 : 20) : x > 1480 && x < 1520 ? 12 : null);
  let loaded = true; const land: Land = { height: (x) => (x > 300 && x < 700 ? -8 : 2), deck: (x) => (loaded ? deck(x) : undefined), groundLoaded: () => loaded };
  const y = (a: Float32Array, x: number) => { let b = 0; for (let i = 0; i < a.length; i += 3) if (Math.abs(a[i] - x) < Math.abs(a[b] - x)) b = i; return a[b + 1]; };
  it('run over a bridge on its deck, and under a viaduct on the ground', () => {
    const a = new Drape(land).lay([at(10, -50), at(1900, -50)]); expect(y(a, 500)).toBeCloseTo(20, 0); expect(y(a, 1500)).toBe(2); expect(y(a, 1200)).toBe(2);
    // begun on a viaduct that goes on to the bridge, and ended on one
    const high: Land = { ...land, deck: (x) => (x < 300 || x > 700 ? 14 : 20) }, h = new Drape(high).lay([at(10, -50), at(950, -50)]); expect(y(h, 500)).toBeCloseTo(20, 0); expect(y(h, 100)).toBe(14);
    const joint: Land = { ...land, deck: (x) => (x > 380 && x < 615 ? null : deck(x)) }; expect(y(new Drape(joint).lay([at(10, -50), at(1900, -50)]), 500)).toBeCloseTo(20, 0);
    const half = new Drape(land).lay([at(500, -50), at(1900, -50)]); expect(y(half, 500)).toBeCloseTo(20, 0);
  });
  it('are laid again once the tiles under them come', () => {
    loaded = false; const d = new Drape(land), p: P[] = [at(10, -50), at(1900, -50)], first = d.lay(p); expect(y(first, 500)).toBe(-8); expect(d.stale(p)).toBe(false); expect(d.lay(p)).toBe(first);
    loaded = true; expect(d.stale(p)).toBe(true); expect(y(d.lay(p), 500)).toBeCloseTo(20, 0); expect(d.stale(p)).toBe(false);
  });
});
