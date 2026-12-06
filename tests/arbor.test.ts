import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { GROWN, HABITS, VARIANTS, arborMeshes, arborTexture, coneOf, grow, summary, treeHash, variantOf } from '../web/src/engine/arbor.ts';
import { FORM_KEYS } from '../web/src/engine/species.ts';
import { NearTrees, treeUniforms, type TreeSource } from '../web/src/engine/trees.ts';

// The shader's sum (TREE_HASH_GLSL), done in exact integers: GLSL's uint arithmetic wraps at 2^32.
const M32 = (1n << 32n) - 1n;
function glslHash(x: number, y: number, z: number): number {
  const u = [x, y, z].map((v) => BigInt(v + 32768) & M32);
  let h = ((u[0] * 73856093n) & M32) ^ ((u[1] * 19349663n) & M32) ^ ((u[2] * 83492791n) & M32);
  h = ((h ^ (h >> 15n)) * 0x2c1b3c6dn) & M32;
  return Number(h);
}

describe('trees grown from a seed (arbor.ts)', () => {
  it('grows the same trees every time, each fitted: its foot at 0, its top at 1, most of its foliage within 1 across', () => {
    FORM_KEYS.forEach((k, f) => {
      for (let v = 0; v < VARIANTS; v++) {
        const g = GROWN[f][v];
        expect(grow(k, v)).toEqual(g);
        const top = Math.max(...g.clumps.map((c) => c.c[1] + c.r[1]), ...g.fronds.flatMap((w) => w.pts.map((p) => p[1] + 0.02)), ...g.wood.flatMap((w) => w.pts.map((p) => p[1])));
        expect(top).toBeCloseTo(1, 2);
        expect(g.wood[0].pts[0][1]).toBe(0);
        if (g.clumps.length > 4) {
          const reach = g.clumps.map((c) => Math.hypot(c.c[0], c.c[2]) + Math.max(c.r[0], c.r[2])).sort((a, b) => a - b);
          expect(reach[Math.floor(reach.length * 0.5)]).toBeLessThan(1);
          expect(reach[reach.length - 1]).toBeLessThan(1 / 0.85 + 1e-6);
        }
        expect(g.fork).toBeGreaterThanOrEqual(0); expect(g.fork).toBeLessThanOrEqual(1);
      }
    });
    // the habits EUCLID names: a tree single-stemmed, a shrub many-stemmed from the ground
    expect(HABITS.open.stems).toBe(1); expect(HABITS.shrub.stems).toBeGreaterThan(1);
  });

  it('gives each tree the same number in the page as in the shader', () => {
    for (const [x, y, z] of [[0, 0, 0], [-8000, 160, 7999], [32767, -32768, 1], [1234, 567, -8910], [-1, -1, -1]]) {
      expect(treeHash(x, y, z)).toBe(glslHash(x, y, z));
    }
    // variants come out evenly over a tile's trees
    const n = new Array(VARIANTS).fill(0); let cones = 0;
    for (let i = 0; i < 4000; i++) { const h = treeHash((i * 37) % 16000 - 8000, 300 + (i % 50), (i * 91) % 16000 - 8000); n[variantOf(h)]++; if (coneOf(h)) cones++; }
    for (const c of n) expect(c).toBeGreaterThan(800);
    expect(cones / 4000).toBeGreaterThan(0.1); expect(cones / 4000).toBeLessThan(0.19);
  });

  it('gathers each variant into the four clumps the further trees are drawn as: a broadleaf\'s top clump last, a conifer\'s in order up the trunk', () => {
    expect(arborTexture.image.width).toBe(9); expect(arborTexture.image.height).toBe(FORM_KEYS.length * VARIANTS);
    FORM_KEYS.forEach((k, f) => GROWN[f].forEach((g) => {
      const stacked = !!HABITS[k]?.leader && !HABITS[k]?.fronds, T = summary(g, stacked, !!HABITS[k]?.sparse), y = [0, 1, 2, 3].map((j) => T[4 + j * 4 + 1]);
      expect(T.length).toBe(36);
      if (stacked) expect([...y].sort((a, b) => a - b)).toEqual(y); else expect(y[3]).toBe(Math.max(...y));
      for (let j = 0; j < 4; j++) { expect(T[4 + j * 4 + 3]).toBeGreaterThan(0); expect(T[20 + j * 4]).toBeGreaterThan(0); }
    }));
  });

  it('draws a variant whole in under 2,000 vertices, every index in range', () => {
    arborMeshes().forEach((vs) => vs.forEach((geo) => {
      const n = geo.getAttribute('position').count, idx = geo.getIndex()!.array;
      expect(n).toBeLessThan(2000);
      for (const k of ['normal', 'part', 'shade', 'ctr']) expect(geo.getAttribute(k).count).toBe(n);
      expect(Math.max(...idx)).toBeLessThan(n);
    }));
  });
});

describe('the nearest trees drawn whole', () => {
  // a row of trees of row 0 along x, one every 10 m from 5 m, in a tile whose origin is (1000, -2000)
  const N = 100, inst = new Int16Array(N * 4), kind = new Uint16Array(N * 2);
  for (let i = 0; i < N; i++) inst.set([(5 + i * 10) * 16, 0, 0, 150], i * 4);
  const src: TreeSource = { inst, kind, ox: 1000, oz: -2000, count: N }, eye = new THREE.Vector3(1000, 0, -2000);

  it('chooses the nearest within reach, up to the cap, and hands over from them midway to the next', () => {
    const near = new NearTrees(20, 400), shown = near.update([src], eye, true);
    expect(near.drawn).toBe(20); expect(shown.length).toBeGreaterThan(0);
    expect(treeUniforms.uNear.value.x).toBeCloseTo(200, 3);   // between the 20th tree (195 m) and the 21st (205 m)
    expect(treeUniforms.uNear.value.y).toBeLessThanOrEqual(near.band);
    expect(treeUniforms.uEye.value.equals(eye)).toBe(true);
    // each drawn as its own variant of a ball, or a cone for one tree in seven
    let cones = 0; for (let i = 0; i < 20; i++) if (coneOf(treeHash(inst[i * 4], inst[i * 4 + 1], inst[i * 4 + 2]))) cones++;
    const counts = near.group.children.map((m) => ((m as THREE.Mesh).geometry as THREE.InstancedBufferGeometry).instanceCount);
    const conical = FORM_KEYS.indexOf('conical') * VARIANTS;
    expect(counts.slice(conical, conical + VARIANTS).reduce((a, b) => a + b, 0)).toBe(cones);
    expect(counts.reduce((a, b) => a + b, 0)).toBe(20);
  });

  it('takes all within reach when they are fewer than the cap, chooses again only once the eye moves, and gives them all up when off', () => {
    const near = new NearTrees(500, 102);
    near.update([src], eye, true);
    expect(near.drawn).toBe(10); expect(treeUniforms.uNear.value.x).toBe(102);
    near.update([src], eye.clone().setX(1000.5), true); expect(near.changed).toBe(false);
    near.update([src], eye.clone().setX(1010), true); expect(near.changed).toBe(true); expect(near.drawn).toBe(11);
    near.update([{ ...src, count: 5 }], eye.clone().setX(1010), true); expect(near.drawn).toBe(5);
    expect(near.update([src], eye, false)).toEqual([]);
    expect(near.drawn).toBe(0); expect(treeUniforms.uNear.value.x).toBe(0);
    expect(near.group.children.every((m) => !m.visible)).toBe(true);
  });

  it('draws every tree it chooses, though three.js fixes how many trees a part may draw when it first draws it', () => {
    // three.js sets an instanced geometry's _maxInstanceCount from its instanced attributes at its first draw, and never after
    type G = THREE.InstancedBufferGeometry & { _maxInstanceCount?: number };
    const near = new NearTrees(N, 1200), parts = near.group.children as THREE.Mesh[];
    const draw = () => { for (const m of parts) { const g = m.geometry as G; if (m.visible) g._maxInstanceCount ??= g.getAttribute('inst').count; } };
    near.update([src], eye.clone().setX(1000 - 1190), true); draw(); expect(near.drawn).toBe(1);   // the first tree alone in reach
    near.update([src], eye, true); draw(); expect(near.drawn).toBe(N);                              // then all of them
    const drawn = parts.reduce((s, m) => s + (m.visible ? Math.min((m.geometry as G).instanceCount, (m.geometry as G)._maxInstanceCount!) : 0), 0);
    expect(drawn).toBe(N);
  });
});
