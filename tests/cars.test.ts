import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { carMesh, halfOf, lampsOf, parseLook, sideOf } from '../web/src/engine/car-look.ts';
import { F, besideLive, h11, h21, laneLines, placeCars, type LaneLines, type PlacedCar } from '../web/src/engine/car-plan.ts';

/** A straight road east from x0 to x1 at z = 0, as bake.py's ribbon() lays it: two corners each 20 m, across 0 on one side and 255 on the other. */
function road(x0: number, x1: number, o: { along0?: number; w?: number; lanes?: number; oneway?: boolean; mat?: number; rise?: number } = {}) {
  const { along0 = 0, w = 13.5, lanes = 4, oneway = false, mat = 31, rise = 0 } = o, P: number[] = [], A: number[] = [], I: number[] = []; let n = 0;
  for (let x = x0; x <= x1; x += 20, n++) for (const s of [0, 1]) { P.push(x * 16, (5 + (x - x0) * rise) * 16, (s ? 1 : -1) * (w / 2) * 16, (along0 + x - x0) * 4); A.push(mat, s * 255, w * 4, lanes | (oneway ? 16 : 0)); }
  for (let i = 0; i < n - 1; i++) { const k = i * 2; I.push(k + 1, k + 3, k, k, k + 3, k + 2); }
  return [Int16Array.from(P), Uint8Array.from(A), Uint16Array.from(I)] as [Int16Array, Uint8Array, Uint16Array];
}
const all = (t: LaneLines, time: number, volume = 1) => { const out: PlacedCar[] = []; for (let i = 0; i < t.l.length / F; i++) placeCars(t, i, time, volume, (c) => out.push({ ...c })); return out; };

describe('lanes of the street cars', () => {
  it('reads each lane of a road as one line, in its middle, straight stretches as two points', () => {
    const t = laneLines([road(-200, 200)], true); expect(t.l.length / F).toBe(4); expect(t.p.length / 4).toBe(8);
    const lw = (13.5 - 1.6) / 4; for (let i = 0; i < 4; i++) { expect(t.p[t.l[i * F] * 4 + 2]).toBeCloseTo((t.l[i * F + 2] - 1.5) * lw, 1); expect(t.l[i * F + 6]).toBe(0); }
  });
  it('sends the two halves of a road opposite ways, by the side the city drives on, and a one-way road one way', () => {
    const ways = (t: LaneLines) => Array.from({ length: t.l.length / F }, (_, i) => [t.l[i * F + 2], t.l[i * F + 5]]).sort((a, b) => a[0] - b[0]).map((x) => x[1]);
    expect(ways(laneLines([road(-200, 200)], true))).toEqual([1, 1, -1, -1]); expect(ways(laneLines([road(-200, 200)], false))).toEqual([-1, -1, 1, 1]);
    expect(ways(laneLines([road(-200, 200, { oneway: true, lanes: 2 })], true))).toEqual([1, 1]);
  });
  it('lays none on a junction, whose width is stored as 0, nor on a footpath', () => { expect(laneLines([road(-200, 200, { w: 0 })], true).l.length).toBe(0); expect(laneLines([road(-200, 200, { mat: 28 })], true).l.length).toBe(0); });
});

describe('street cars', () => {
  it('stand where the ground shader paints them', () => {
    // ground.ts, at a point: is a car painted over it?
    const painted = (along: number, ln: number, way: number, time: number, volume: number) => { const spd = 10 * (0.9 + 0.2 * h11(ln + 3)), gap = 38, s = way * along - time * spd, cell = Math.floor(s / gap); if (h21(cell + ln * 17, 4 + 7) >= volume * 0.7) return false; const o = (s / gap - cell) * gap - gap * 0.5 + (h11(Math.fround(Math.fround(cell) * Math.fround(3.7)) + ln) - 0.5) * gap * 0.4; return Math.abs(o) < 0.3; };
    const t = laneLines([road(-400, 400, { along0: 1200 })], true); let n = 0;
    for (const time of [0, 17.3, 3000.5]) for (let i = 0; i < 4; i++) placeCars(t, i, time, 0.9, (c) => { if (c.brake) return; n++; expect(painted(1200 + c.x + 400, t.l[i * F + 2], t.l[i * F + 5], time, 0.9)).toBe(true); expect(Math.sign(c.dx)).toBe(t.l[i * F + 5]); }); expect(n).toBeGreaterThan(60);
  });
  it('drive forwards, and tilt with the road', () => {
    const t = laneLines([road(-400, 400, { rise: 0.1 })], true); placeCars(t, 0, 50, 1, (c) => { expect(Math.sign(c.dy)).toBe(Math.sign(c.dx)); expect(Math.abs(c.dy / c.dx)).toBeCloseTo(0.1, 1); expect(c.y).toBeCloseTo(5 + (c.x + 400) * 0.1, 0); });
    const one = laneLines([road(-400, 400, { oneway: true, lanes: 1 })], true), a = all(one, 10), b = all(one, 10.1); expect(a.length).toBeGreaterThan(5); const k = a.findIndex((c) => Math.abs(c.x) < 100); expect(b.some((c) => c.x - a[k].x > 0.8 && c.x - a[k].x < 1.2)).toBe(true);
  });
  it('fade out toward a junction, but not at a tile\'s edge, where the next tile takes them up', () => {
    const inner = laneLines([road(-200, 200)], true), edge = laneLines([road(100, 500, { along0: 0 })], true), next = laneLines([road(-500, -100, { along0: 400 })], true);
    for (let time = 0; time < 40; time += 0.37) for (const c of all(inner, time)) if (200 - Math.abs(c.x) < 2) expect(c.k).toBeLessThan(0.11);
    let near = 0, most = 0; for (let time = 0; time < 40; time += 0.05) { const one = all(edge, time).filter((c) => c.x > 497), two = all(next, time).filter((c) => c.x < -497); for (const c of one) { near++; most = Math.max(most, c.k); expect(two.some((d) => Math.abs(d.x + 1000 - c.x) < 1 && Math.abs(d.z - c.z) < 0.5)).toBe(false); } } expect(near).toBeGreaterThan(10); expect(most).toBe(1);
  });
  it('slow toward the end of a street with their brake lights on, never backing up nor touching, and not on a motorway or at a tile\'s edge', () => {
    for (const flip of [false, true]) {
      const t = laneLines([road(-200, 200, { oneway: !flip, lanes: flip ? 2 : 1 })], true), i = flip ? Array.from({ length: t.l.length / F }, (_, k) => k).find((k) => t.l[k * F + 5] < 0)! : 0, way = t.l[i * F + 5];
      const at = (time: number) => { const o: PlacedCar[] = []; placeCars(t, i, time, 1, (c) => o.push({ ...c })); return o.sort((a, b) => way * (b.x - a.x)); }; let lit = 0, slowest = 9;
      for (let time = 0; time < 30; time += 0.1) { const a = at(time), b = at(time + 0.1); for (let k = 1; k < a.length; k++) expect(way * (a[k - 1].x - a[k].x)).toBeGreaterThan(9.2);
        for (const c of a) { const left = 200 - way * c.x; if (left > 31) expect(c.brake).toBe(0); if (left < 28) { expect(c.brake).toBe(1); lit++; } const d = b.map((q) => way * (q.x - c.x)).filter((q) => q > -0.5 && q < 1.5); if (d.length) { expect(d[0]).toBeGreaterThan(0); if (c.brake) slowest = Math.min(slowest, d[0]); else expect(d[0]).toBeGreaterThan(0.8); } } }
      expect(lit).toBeGreaterThan(50); expect(slowest).toBeLessThan(0.4);
    }
    for (let time = 0; time < 20; time += 0.5) { for (const c of all(laneLines([road(-200, 200, { mat: 32, w: 14 })], true), time)) expect(c.brake).toBe(0); for (const c of all(laneLines([road(100, 500, { oneway: true })], true), time)) expect(c.brake).toBe(0); }
  });
  it('make way for a live bus, and not in the lane beside it', () => {
    const bus = { x: 0, z: 0, dx: 1, dz: 0, half: 6, wide: 1.3 }; expect(besideLive(bus, 7, 0, 2.2)).toBe(0); expect(besideLive(bus, 30, 0, 2.2)).toBe(1); expect(besideLive(bus, 0, 3.2, 2.2)).toBe(1); expect(besideLive(bus, 0, 1.5, 2.2)).toBe(0);
  });
});

describe('the look of the street cars', () => {
  it('is saved as a look that reads back the same, and refuses one that would not draw', () => {
    const v = JSON.parse(readFileSync(new URL('../web/src/engine/car-look.json', import.meta.url), 'utf8')); const read = parseLook(v); expect(read).toMatchObject(v); expect(parseLook(JSON.parse(JSON.stringify(read)))).toEqual(read);
    for (const f of [(q: any) => { q.look.solid = 2; }, (q: any) => { q.look.tone = 'red'; }, (q: any) => { q.car.blocks[0].y1 = 0; }, (q: any) => { q.car.blocks = []; }, (q: any) => { delete q.truck; }, (q: any) => { q.look.glow = null; }]) { const q = JSON.parse(JSON.stringify(v)); f(q); expect(() => parseLook(q)).toThrow(); }
    const q = JSON.parse(JSON.stringify(v)); q.extra = 1; q.look.extra = 1; expect(parseLook(q)).toEqual(read);
  });
  it('has every face of a block turned outward', () => {
    const b = { blocks: [{ y0: 0.3, y1: 0.7, u1: 0.8, z0: -2, z1: 2, t0: -1.8, t1: 1.9, w0: 1.8, w1: 1.6, v0: 1.4, v1: 1.3, glass: false }], wheels: { z: [-1, 1], r: 0.3, x: 0.95 }, lamps: { x: 0.6, y: 0.6 } }, m = carMesh(b); expect(halfOf(b)).toBe(2); expect(m.e.length / 2).toBe(m.k.length);
    for (let i = 0; i < m.k.length; i += 3) { const c = [0, 1, 2].map((d) => (m.p[i * 3 + d] + m.p[i * 3 + 3 + d] + m.p[i * 3 + 6 + d]) / 3), n = m.n.slice(i * 3, i * 3 + 3), a = [0, 1, 2].map((d) => m.p[i * 3 + 3 + d] - m.p[i * 3 + d]), e = [0, 1, 2].map((d) => m.p[i * 3 + 6 + d] - m.p[i * 3 + d]), x = [a[1] * e[2] - a[2] * e[1], a[2] * e[0] - a[0] * e[2], a[0] * e[1] - a[1] * e[0]];
      expect(x[0] * n[0] + x[1] * n[1] + x[2] * n[2]).toBeGreaterThan(0); if (m.k[i] === 2) expect(Math.sign(n[0])).toBe(Math.sign(c[0])); else expect(c[0] * n[0] + (c[1] - 0.55) * n[1] + c[2] * n[2]).toBeGreaterThan(0); }
  });
  it('takes a block saved with one width for its front and back, and finds the plane of a tapered side', () => {
    const v = JSON.parse(readFileSync(new URL('../web/src/engine/car-look.json', import.meta.url), 'utf8')); for (const b of v.car.blocks) { delete b.v0; delete b.v1; delete b.u1; } for (const b of parseLook(v).car.blocks) { expect(b.v0).toBe(b.w0); expect(b.v1).toBe(b.w1); expect(b.u1).toBe(b.y1); }
    const q = { y0: 0.2, y1: 1, u1: 1, z0: -2, z1: 2, t0: -2, t1: 2, w0: 1, w1: 0.8, v0: 1.8, v1: 1.6, glass: false }, [a, b, c] = sideOf(q);
    for (const [y, z, w] of [[0.2, -2, 1], [1, -2, 0.8], [0.2, 2, 1.8], [1, 2, 1.6]]) expect(a + b * y + c * z).toBeCloseTo(w / 2, 6);
    // straight sides that lean: the width depends on height alone
    const [d, e, g] = sideOf({ ...q, t0: -1, t1: 1.5, w0: 1.8, w1: 1.4, v0: 1.8, v1: 1.4 }); expect(g).toBeCloseTo(0, 6); expect(d + e * 1).toBeCloseTo(0.7, 6);
  });
  it('keeps the lamps on the end they light, however narrow it is', () => {
    const b = { blocks: [{ y0: 0.3, y1: 0.9, u1: 0.9, z0: -2, z1: 2, t0: -2, t1: 2, w0: 0.8, w1: 0.8, v0: 1.8, v1: 1.8, glass: false }], wheels: { z: [], r: 0.3, x: 0.9 }, lamps: { x: 0.62, y: 0.6 } }, m = carMesh(b);
    const out = (part: number) => Math.max(...m.k.flatMap((q, i) => (q === part ? [Math.abs(m.p[i * 3])] : []))); expect(out(3)).toBeCloseTo(0.4, 6); expect(out(4)).toBeCloseTo(0.82, 6);
  });
  it('rakes a top whose front is lower than its back, and puts the headlamps where that lower front is', () => {
    const q = { y0: 0.3, y1: 0.7, u1: 0.9, z0: -2, z1: 2, t0: -1.6, t1: 2, w0: 1.6, w1: 1.6, v0: 1.6, v1: 1.6, glass: false }, b = { blocks: [q], wheels: { z: [0], r: 0.3, x: 0.9 }, lamps: { x: 0.6, y: 0.5 } }, m = carMesh(b);
    const tops = m.k.flatMap((part, i) => (part === 0 && m.p[i * 3 + 1] > 0.6 ? [[m.p[i * 3 + 2], m.p[i * 3 + 1]]] : [])); expect(tops.length).toBeGreaterThan(0); for (const [z, y] of tops) expect(y).toBe(z < 0 ? 0.7 : 0.9);
    expect(lampsOf(b)!.front[1]).toBeCloseTo(-1.8 - 0.03, 6); expect(lampsOf({ ...b, lamps: { x: 0.6, y: 0.8 } })).toBe(null); const [a, c, d] = sideOf(q); expect(a).toBeCloseTo(0.8, 6); expect(c).toBeCloseTo(0, 6); expect(d).toBeCloseTo(0, 6);
  });
});
