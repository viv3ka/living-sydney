import { describe, expect, it, vi } from 'vitest';
vi.mock('../web/src/ui/years-bar.css', () => ({}));
import { ERA_BASE } from '../web/src/engine/era.ts';
import { extent, meet, raise, type Part, type Plan } from '../web/src/engine/ahead.ts';
import { scale } from '../web/src/ui/years-bar.ts';

const square = (r: number): number[] => [-r, -r, r, -r, r, r, -r, r], yard: Part = [5, 45, square(10), square(4)];
const plan = (parts: Part[], year = 2035): Plan => ({ id: 'a', name: 'A', status: 'approved', year, parts });
describe('the years ahead', () => {
  it('the track gives every year a place, and each place its year', () => {
    const t = scale(1835, 2027, 2037); for (let y = 1835; y <= 2037; y++) expect(t.year(t.at(y))).toBe(y);
    expect((t.end - t.at(2027)) / t.end).toBeCloseTo(0.3); expect(scale(1854, 2027, 2027).end).toBe(173);
  });
  it('a ray meets a roof, a wall, and nothing in a courtyard', () => {
    const down = { x: 0, y: -1, z: 0 }; expect(meet(yard, { x: 7, y: 100, z: 0 }, down)).toBe(55); expect(meet(yard, { x: 0, y: 100, z: 0 }, down)).toBe(Infinity);
    expect(meet(yard, { x: -50, y: 20, z: 0 }, { x: 1, y: 0, z: 0 })).toBe(40); expect(meet(yard, { x: -50, y: 60, z: 0 }, { x: 1, y: 0, z: 0 })).toBe(Infinity);
  });
  it('a plan is raised closed and facing out, in its own year', () => {
    for (const ring of [square(10), [-10, -10, -10, 10, 10, 10, 10, -10]]) {
      const m = raise([plan([[5, 45, ring, square(4)]])], 0, 0), v = (i: number) => [0, 1, 2].map((k) => m.pos[i * 4 + k] / 16); let vol = 0, roof = 0;
      for (let i = 0; i < m.index.length; i += 3) { const [a, b, c] = [0, 1, 2].map((k) => v(m.index[i + k])), x = (p: number[], q: number[]) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]]; const n = x(b.map((w, k) => w - a[k]), c.map((w, k) => w - a[k])); vol += (a[0] * n[0] + a[1] * n[1] + a[2] * n[2]) / 6; if (a[1] === 45 && b[1] === 45 && c[1] === 45) roof += n[1] / 2; }
      expect(roof).toBeCloseTo(336); /* open below, 3 m into the ground: the floor's share is missing */ expect(vol - (2 * 336) / 3).toBeCloseTo(336 * 43, 3); expect(m.era[0]).toBe(2035 - ERA_BASE);
    }
    expect(extent(plan([yard]))).toEqual({ box: [-10, -10, 10, 10], base: 5, top: 45 });
  });
});
