import * as THREE from 'three';
import { expect, it } from 'vitest';
import { simplify } from '../web/src/engine/simplify.ts';
import { ERRORS, HEAVY, chunksOf, kilometres, layBuildings, levelFor, reduce } from '../web/src/engine/chunks.ts';
import { runsOf } from '../web/src/engine/runs.ts';
import { CLEAR } from '../web/src/engine/glass.ts';

/** A tile of boxes, each twelve triangles on eight corners of its own: [x, y, z, across, high, deep, tint] in metres. */
function tile(boxes: number[][]) {
  const p = new Int16Array(boxes.length * 32), a = new Uint8Array(boxes.length * 32), i = new Uint32Array(boxes.length * 36), F = [0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5];
  boxes.forEach(([x, y, z, w, h, d, tint], b) => { for (let c = 0; c < 8; c++) { const o = (b * 8 + c) * 4; p[o] = (x + (c & 1 ? w : 0)) * 16; p[o + 1] = (y + (c & 2 ? h : 0)) * 16; p[o + 2] = (z + (c & 4 ? d : 0)) * 16; a.set([9, 9, 9, tint], o); } F.forEach((v, k) => { i[b * 36 + k] = b * 8 + v; }); });
  return { p, a, i };
}
const many = Array.from({ length: 9000 }, (_, k) => [((k * 37) % 900) - 450, k % 50, ((k * 91) % 880) - 440, 1 + (k % 5), 1 + (k % 3), [0.0625, 0.25, 0.5, 2][k % 4], k % 7 ? 15 : 3]);
const sorted = (i: ArrayLike<number>) => { const t: string[] = []; for (let k = 0; k < i.length; k += 3) t.push(`${i[k]},${i[k + 1]},${i[k + 2]}`); return t.sort(); };

it('a light tile is drawn whole', () => { const { p, i } = tile(many.slice(0, HEAVY / 12 - 1)); expect(chunksOf(p, i)).toBeNull(); });

it('a heavy tile is parted with every triangle kept, each inside its part', () => {
  const { p, i } = tile(many), was = i.slice(), C = chunksOf(p, i)!; expect(C.length).toBeGreaterThan(2); expect(sorted(i)).toEqual(sorted(was));
  let at = 0; for (const c of C) { expect(c.from).toBe(at); at += c.count; for (let k = c.from; k < c.from + c.count; k++) { const o = i[k] * 4; expect(Math.hypot(p[o] / 16 - c.x, p[o + 1] / 16 - c.y, p[o + 2] / 16 - c.z)).toBeLessThan(c.r); } } expect(at).toBe(i.length);
});

it('within a part the triangles keep the order they were baked in', () => {
  const { p, i } = tile(many); for (const c of chunksOf(p, i)!) for (let k = c.from + 3; k < c.from + c.count; k += 3) expect(Math.floor(i[k] / 8)).toBeGreaterThanOrEqual(Math.floor(i[k - 3] / 8));
});

it('the coarsest level whose error is no more than asked for', () => { expect(levelFor(0.1)).toBe(-1); expect(levelFor(0.2)).toBe(0); expect(levelFor(0.5)).toBe(1); expect(levelFor(99)).toBe(ERRORS.length - 1); });

it('each part has a reduced mesh at every level, of its own corners, lighter at each and never out of its part', () => {
  const { p, i } = tile(many), C = chunksOf(p, i)!, g = reduce(p, i, C); let r = g.next(), turns = 0; while (!r.done) { r = g.next(); turns++; } expect(turns).toBe(C.length);
  const { index, runs } = r.value, N = C.length; expect(runs.length).toBe(ERRORS.length * N + 1); expect(runs.at(-1)).toBe(index.length);
  for (let c = 0; c < N; c++) { const own = new Set(i.subarray(C[c].from, C[c].from + C[c].count)); let last = C[c].count; for (let l = 0; l < ERRORS.length; l++) { const a = runs[l * N + c], b = runs[l * N + c + 1]; expect(b - a).toBeLessThanOrEqual(last); last = b - a; for (let k = a; k < b; k++) expect(own.has(index[k])).toBe(true); } }
  // what is slighter than the error goes; what is much greater stays
  const at = (l: number) => new Set(Array.from(index.subarray(runs[l * N], runs[(l + 1) * N]), (v) => Math.floor(v / 8))); const coarse = at(2); many.forEach(([, , , w, h, d], b) => { if (Math.min(w, h, d) >= 2) expect(coarse.has(b)).toBe(true); });
});

it('a reduced surface keeps flat walls whole and folds no slab away', () => {
  // a wall cut in a grid of 40 by 20, and a slab a quarter of a metre thick: at 0.2 m the grid is a few triangles over the same ground, and the slab keeps its corners even at 1.6
  const nx = 40, ny = 20, p = new Int16Array((nx + 1) * (ny + 1) * 4), i: number[] = []; for (let y = 0; y <= ny; y++) for (let x = 0; x <= nx; x++) p.set([x * 16, y * 16, 0, 0], (y * (nx + 1) + x) * 4); for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const a = y * (nx + 1) + x; i.push(a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1); }
  const area = (q: Int16Array, t: ArrayLike<number>) => { let s = 0; for (let k = 0; k < t.length; k += 3) { const [a, b, c] = [0, 1, 2].map((j) => [0, 1, 2].map((m) => q[t[k + j] * 4 + m] / 16)), u = b.map((v, m) => v - a[m]), v = c.map((w, m) => w - a[m]); s += Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2; } return s; };
  const wall = simplify(Uint32Array.from(i), p, [0.2])[0]; expect(wall.length / 3).toBeLessThan(i.length / 3 / 10); expect(area(p, wall)).toBeCloseTo(nx * ny, 0);
  const s = tile([[0, 0, 0, 100, 20, 0.25, 15]]), slab = simplify(s.i, s.p, [0.2, 0.4, 1.6]).at(-1)!; expect(area(s.p, slab)).toBeGreaterThan(1990);
  // a bar finer than the error stays while it is long, and goes once it is short beside it
  const bar = tile([[0, 0, 0, 3, 0.125, 0.125, 15], [0, 5, 0, 0.5, 0.125, 0.125, 15]]), [fine, coarse] = simplify(bar.i, bar.p, [0.4, 1.6]); expect(new Set(Array.from(fine, (v) => Math.floor(v / 8)))).toEqual(new Set([0])); expect(coarse.length).toBe(0);
});

it('clear glass stays apart from the parts', () => {
  const { p, a, i } = tile([...many, [0, 0, 0, 4, 4, 0.25, CLEAR]]), L = layBuildings({ p, a }, i, true, true); expect(L.clear!.length).toBe(36); expect(L.solid.length).toBe(many.length * 36); expect(L.chunks!.reduce((n, c) => n + c.count, 0)).toBe(L.solid.length); expect(L.lots!.n).toBeGreaterThan(0);
});

it('a far tile is parted by the kilometres of the shader\'s mask, and what crosses a line is kept apart', () => {
  const spots = Array.from({ length: 1000 }, (_, k) => [((k * 137) % 3950) - 1990, 0, ((k * 311) % 3950) - 1990, 10, 10, 10, 3]), { p, i } = tile(spots), was = i.slice(), C = kilometres(p, i)!; expect(C.length).toBe(17); expect(sorted(i)).toEqual(sorted(was));
  let n = 0;
  C.forEach((c, k) => { n += c.count; if (k < 16) for (let t = c.from; t < c.from + c.count; t += 3) { const m = [0, 1, 2].map((j) => [p[i[t + j] * 4] / 16, -p[i[t + j] * 4 + 2] / 16]), x = (m[0][0] + m[1][0] + m[2][0]) / 3, y = (m[0][1] + m[1][1] + m[2][1]) / 3; expect(Math.floor((y + 2000) / 1000) * 4 + Math.floor((x + 2000) / 1000)).toBe(k); } }); expect(n).toBe(i.length); expect(C[16].count).toBeGreaterThan(0); expect(kilometres(p, was, true)).toBeNull();
});

it('draws what is in view and uncovered, neighbours together, each at the level its size asks for', () => {
  const C = [0, 1, 2, 3].map((k) => ({ from: k * 30000, count: 30000, x: k * 100, y: 0, z: 0, r: 40 })), P = { chunks: C, runs: null as Uint32Array | null, first: 0 }, how = { mask: 0, loose: false, out: 0, shade: 0 };
  const cam = new THREE.PerspectiveCamera(20, 1, 1, 1e5); const look = (x: number, d: number) => { cam.position.set(x, 0, d); cam.lookAt(x, 0, 0); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); };
  look(150, 5000); expect(runsOf(P, cam, 0, 0, how, [])).toEqual([-1, 0, 120000]); expect(runsOf(P, cam, 0, 0, { ...how, mask: 2 }, [])).toEqual([-1, 0, 30000, -1, 60000, 60000]);
  look(300, 300); expect(runsOf(P, cam, 0, 0, how, [])).toEqual([-1, 90000, 30000]); expect(runsOf(P, cam, 0, 0, { ...how, loose: true }, [])).toEqual([-1, 0, 120000]);
  // four levels of a tenth each
  P.runs = Uint32Array.from({ length: ERRORS.length * 4 + 1 }, (_, k) => k * 3000); look(150, 5000); expect(runsOf(P, cam, 0, 0, { ...how, out: 0.5 / 5000 }, [])).toEqual([1, 12000, 12000]); expect(runsOf(P, cam, 0, 0, { ...how, out: 0.1 / 5000 }, [])).toEqual([-1, 0, 120000]);
  expect(runsOf({ ...P, first: 2 }, cam, 0, 0, { ...how, out: 0.5 / 5000 }, [])).toEqual([-1, 0, 120000]);
});
