import { afterEach, describe, expect, it } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import * as THREE from 'three';
import { ERA_BASE, ERA_OFF, ERA_U, TREE_WIDE, setEra, treeShare } from '../web/src/engine/era.ts';
import { NearTrees, treeMaterial, treeMaterials, type TreeSource } from '../web/src/engine/trees.ts';
import { SPECIES } from '../web/src/engine/species.ts';

const read = (p: string) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), now = ERA_BASE + ERA_U.uNow.value, show = (y: number | null) => { ERA_U.uYear.value = y === null ? ERA_OFF : y - ERA_BASE; };
afterEach(() => show(null));
describe('trees on the years slider', () => {
  const oak = new Uint8Array([now - 100 - ERA_BASE, 100]), bush = new Uint8Array([0, 90]);   // a hundred years old, its height by the square root of its age
  it('a tree is today’s size today, smaller before, and not there before it was planted', () => {
    show(now); expect(treeShare(oak, 0)).toBe(1); show(now - 75); expect(treeShare(oak, 0)).toBeCloseTo(0.5); show(now - 100); expect(treeShare(oak, 0)).toBe(0); show(now - 150); expect(treeShare(oak, 0)).toBe(0);
    show(now + 15); expect(treeShare(oak, 0)).toBeCloseTo(Math.sqrt(1.15)); show(null); expect(treeShare(oak, 0)).toBe(1);
  });
  it('the bush always stands, and so does a tree whose years are not in', () => { show(1850); expect(treeShare(bush, 0)).toBe(1); expect(treeShare(undefined, 7)).toBe(1); });
  it('the page and the fit agree on how a crown widens, and every rate fits its byte', () => {
    const g = read('tools/years/tree_growth.json'); expect(g.wide).toBe(TREE_WIDE); for (const [k, b] of Object.entries<number>(g.b)) { expect(b, k).toBeGreaterThan(0.1); expect(b, k).toBeLessThan(1); }
  });
  it('the real-time map’s shaders have nothing of it', () => {
    const has = () => treeMaterials.some((m) => m.defines?.ERA); expect(has()).toBe(false); setEra(treeMaterials, true); expect(treeMaterials.every((m) => m.defines.ERA)).toBe(true); setEra(treeMaterials, false); expect(has()).toBe(false);
    const open = treeMaterial.vertexShader.replace(/#ifdef ERA[\s\S]*?#endif/g, ''); expect(open).not.toMatch(/\bgrow\b|grown\(|uNow|H\*=tall/);
  });
  it('the nearest trees, drawn whole, keep their own years', () => {
    const N = 300, inst = new Int16Array(N * 4), kind = new Uint16Array(N * 2), grow = new Uint8Array(N * 2); for (let i = 0; i < N; i++) { inst.set([(i % 20) * 160, 0, Math.floor(i / 20) * 160, 80 + i], i * 4); grow.set([1 + (i % 200), 50 + (i % 100)], i * 2); }
    const near = new NearTrees(200, 500), src: TreeSource = { inst, kind, ox: 0, oz: 0, count: N }, eye = new THREE.Vector3(80, 40, 80); near.update([src], eye, true); const parts = (near as any).parts;
    near.update([{ ...src, grow }], eye, true); expect(near.changed, 'chosen again once the years are in').toBe(true); let n = 0;
    for (const p of parts) for (let k = 0; k < p.n; k++, n++) { const i = p.inst[k * 4 + 3] - 80; expect([...p.grow.subarray(k * 2, k * 2 + 2)]).toEqual([...grow.subarray(i * 2, i * 2 + 2)]); }
    expect(n).toBe(near.drawn); expect(n).toBeGreaterThan(100);
  });
  it('a tile in two parts, solid and faint, says where each tree was in the tile', () => {
    const was = SPECIES.unnamed; SPECIES.unnamed = (k) => k === 0; try { const k = new Uint16Array([0, 3, 0, 5]), q = new Uint16Array(4), t = new Int16Array(16).map((_, i) => i); const P = SPECIES.parted({ t, k, q }); expect(P.map((p) => p.at)).toEqual([[1, 3], [0, 2]]); for (const p of P) p.at!.forEach((i, j) => expect(p.s.t[j * 4]).toBe(i * 4)); } finally { SPECIES.unnamed = was; }
  });
  it.each(['sydney', 'melbourne'])('%s: each documented avenue has a place, a year and a source', (c) => {
    for (const p of read(`shared/history/${c}.json`).plantings) { const [s, w, n, e] = p.box; expect(s).toBeLessThan(n); expect(w).toBeLessThan(e); expect(p.year).toBeGreaterThan(1830); expect(p.source.length).toBeGreaterThan(20); expect(p.tree.length).toBeGreaterThan(0); }
  });
  it('each park has an outline, a source, and shares that make a whole, in order', () => {
    for (const p of read('shared/history/sydney.json').parks) { expect(p.around.length).toBeGreaterThan(3); expect(p.source.length).toBeGreaterThan(20); expect(p.eras.reduce((n: number, e: number[]) => n + e[2], 0), p.name).toBeCloseTo(1); p.eras.forEach((e: number[], i: number) => { expect(e[1]).toBeGreaterThanOrEqual(e[0]); if (i) expect(e[0]).toBeGreaterThanOrEqual(p.eras[i - 1][1]); }); }
  });
});
