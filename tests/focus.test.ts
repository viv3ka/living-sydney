import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { Focus, before, joined, overlap, sides, widen, type FocusTile } from '../web/src/engine/focus.ts';
import { lotsOf } from '../web/src/engine/lots.ts';
import { U } from '../web/src/engine/env.ts';

/** A tile of box buildings, as the bake lays them: eight vertices each. [x0, z0, x1, z1, top, chance, tint, colour] */
type B = [number, number, number, number, number, number, number?, number?];
function verts(list: B[]) {
  const p: number[] = [], a: number[] = []; for (const [x0, z0, x1, z1, top, chance, tint = 0, colour = 0] of list) for (let i = 0; i < 8; i++) { const y = i & 4 ? top : 0; p.push((i & 1 ? x1 : x0) * 16, y * 16, (i & 2 ? z1 : z0) * 16, y * 8); a.push(tint > 14 ? colour : 1, chance, tint > 14 ? colour : top, tint); }
  return { p: Int16Array.from(p), a: Uint8Array.from(a) };
}
const record = ([x0, z0, x1, z1, top]: number[] | B) => [x0 * 4, -z1! * 4, x1 * 4, -z0 * 4, 0, top * 4, 0];
function tile(list: B[]): FocusTile {
  const { p, a } = verts(list), info = Int16Array.from(list.flatMap((b) => record(b as number[]))), g = new THREE.BufferGeometry(); return { key: 'b0_0', cx: 0, cz: 0, lots: lotsOf(p, a, info), objs: [new THREE.Mesh(g)], info };
}
function eye(x: number, y: number, z: number) { const c = new THREE.PerspectiveCamera(20, 1.5, 10, 20000); c.position.set(x, y, z); c.lookAt(0, 20, 0); c.updateMatrixWorld(true); c.updateProjectionMatrix(); return c; }
const reset = () => { U.uLone.value = 0; U.uAim.value.set(0, 0, 1, 1); };

describe('a tile’s buildings told apart', () => {
  it('takes a rounded thing for one, though each of its points has bytes of its own', () => { const { p, a } = verts([[0, 0, 10, 10, 20, 5, 42, 9]]); for (let i = 0; i < 8; i++) { a[i * 4] = i; a[i * 4 + 1] = i * 7; a[i * 4 + 2] = i * 31; } expect([...lotsOf(p, a).runs]).toEqual([0, 0, 8]); });
  it('takes each run of one style, chance and tint for a building, and loses no vertex', () => {
    const { p, a } = verts([[0, 0, 10, 10, 20, 5], [10, 0, 20, 10, 30, 6], [30, 0, 40, 10, 30, 7]]), L = lotsOf(p, a);
    expect(L.n).toBe(3); expect([...L.runs]).toEqual([0, 0, 8, 1, 8, 16, 2, 16, 24]); expect([...L.box.subarray(6, 12)]).toEqual([10, 0, 0, 20, 30, 10]);
  });
  it('joins the painted pieces of one landmark by its record, and leaves its neighbour out', () => {
    const list: B[] = [[0, 0, 10, 10, 20, 9, 15, 40], [2, 2, 8, 8, 40, 9, 16, 90], [50, 0, 60, 10, 20, 9, 15, 40]], { p, a } = verts(list);
    const info = Int16Array.from([...record([0, 0, 10, 10, 40]), ...record([0, 0, 10, 10, 40]), ...record([50, 0, 60, 10, 20])]), hit = Int16Array.from([0, 1, 2].flatMap((r) => [r, 0, 0, 0, 0, 0, 0]));
    const L = lotsOf(p, a, info, hit); expect(L.n).toBe(2); expect([...L.chance]).toEqual([-1, -1]); expect([...L.whole.subarray(0, 4)].map((v) => v + 0)).toEqual([0, 0, 10, 10]); expect(L.box[4]).toBe(40);
  });
});

describe('what stands before what', () => {
  const t = [0, 0, 0, 20, 30, 20];
  it('goes by the side of the gap the eye is on', () => {
    expect(before([0, 0, 25, 20, 30, 45], 0, 0, 0, t, 10, 500)).toBe(1); expect(before([0, 0, 25, 20, 30, 45], 0, 0, 0, t, 10, -500)).toBe(-1);
    // a long neighbour whose middle is further off than the building's own
    expect(before([-200, 0, 22, 15, 30, 40], 0, 0, 0, t, 400, 300)).toBe(1); expect(before([5, 0, 5, 15, 30, 15], 0, 0, 0, t, 10, 500)).toBe(0);
  });
  it('compares outlines of eight sides, so that two diamonds corner to corner do not touch though their squares do', () => {
    const at = (d: number) => { const o = sides(); for (const [x, y] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) widen(o, x + d, y + d); return o; };
    expect(overlap(at(0), at(0.7), 0)).toBe(true); expect(overlap(at(0), at(1.2), 0)).toBe(false);
  });
  it('keeps the whole of a landmark when its pieces are joined', () => { const l = joined(Array.from({ length: 200 }, (_, i) => [i, 0, i, i + 1, i % 9, i + 1]), 48); expect(l.length).toBeLessThanOrEqual(48); expect(Math.max(...l.map((b) => b[3]))).toBe(200); expect(Math.max(...l.map((b) => b[4]))).toBe(8); });
});

describe('a building looked at by itself', () => {
  const list: B[] = [[-10, -10, 10, 10, 40, 1], [-10, 30, 10, 50, 40, 2], [-10, -60, 10, -40, 40, 3], [150, 30, 170, 50, 40, 4]], target = { box: [-10, -10, 10, 10], base: 0, top: 40 }, none = () => false;
  const run = (f: Focus, t: FocusTile, c: THREE.PerspectiveCamera, n = 8) => { for (let i = 0; i < n; i++) f.update(0.1, c, [t], none); };
  it('sinks what is in the way, and raises it once the eye has gone round', () => {
    reset(); const f = new Focus(), t = tile(list); f.aim(target, 1); run(f, t, eye(0, 150, 600)); expect([...t.sink!.to]).toEqual([0, 1, 0, 0]); expect(t.sink!.at[1]).toBe(1);
    const m = t.sink!.mark.array; expect([m[0], m[8], m[16], m[24]]).toEqual([255, 254, 1, 1]); expect([0, 1, 2, 3].map((k) => f.hides(t, k))).toEqual([false, true, false, false]);
    run(f, t, eye(0, 150, -600)); expect([...t.sink!.to]).toEqual([0, 0, 1, 0]); expect(t.sink!.at[1]).toBe(0);
  });
  it('hides every other building at 2 and 3, of the trees only those in the way, and puts it all back', () => {
    reset(); const f = new Focus(), t = tile(list), c = eye(0, 150, 600); f.aim(target, 2); run(f, t, c); expect(U.uLone.value).toBe(1); expect([0, 1, 2, 3].map((k) => f.hides(t, k))).toEqual([false, true, true, true]);
    f.aim(target, 3); run(f, t, c); expect(f.bare).toBe(true); expect(f.hidesTree(500, 0, 0, 8, 3)).toBe(false); expect(f.hidesTree(0, 0, 20, 8, 3)).toBe(true);
    f.aim(null, 0); run(f, t, c, 12); expect(f.on).toBe(false); expect([U.uLone.value, U.uAim.value.x]).toEqual([0, 0]); expect([...t.sink!.at].every((v) => v === 0)).toBe(true);
  });
  it('leaves nothing sunk in a tile the camera has turned from', () => {
    reset(); const f = new Focus(), t = tile(list); f.aim(target, 1); run(f, t, eye(0, 150, 600)); f.aim(null, 0); f.restore(t); expect(t.sink!.at[1]).toBe(0); expect((t.sink!.mark.array as Uint8Array)[8]).toBe(1);
  });
});
