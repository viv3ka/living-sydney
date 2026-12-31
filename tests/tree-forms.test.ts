import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { City } from '../web/src/engine/tiles.ts';
import { treeDepth, treeGeometry } from '../web/src/engine/trees.ts';

describe('trees in the cheaper form (tiles.ts treePx and treeShadow)', () => {
  it('is off unless asked for', () => { const c = new City(); expect([c.treePx, c.treeShade, c.wholeShade]).toEqual([0, false, 0]); });
  it('casts a tile’s shadows from the same trees, at the same place, in the far form', () => {
    const c = new City() as any, g = new THREE.InstancedBufferGeometry(), near = treeGeometry(1), far = treeGeometry(0); for (const k of ['position', 'part']) g.setAttribute(k, near.getAttribute(k)); g.setIndex(near.getIndex());
    g.setAttribute('inst', new THREE.InstancedBufferAttribute(new Int16Array(40), 4, true)); g.setAttribute('kind', new THREE.InstancedBufferAttribute(new Uint16Array(20), 2, true)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 9);
    const o = new THREE.Mesh(g); o.position.set(5, 0, 7); o.updateMatrixWorld(true); o.updateMatrix(); o.userData.n = 10; const s = c.shade(o, 6), G = s.geometry as THREE.InstancedBufferGeometry;
    expect([G.instanceCount, G.getIndex()!.count, near.getIndex()!.count, far.getIndex()!.count]).toEqual([6, 15, 255, 15]); expect(G.getAttribute('inst')).toBe(g.getAttribute('inst')); expect(G.getAttribute('kind')).toBe(g.getAttribute('kind'));
    expect(s.matrixWorld.elements).toEqual(o.matrixWorld.elements); expect([s.userData.depth === treeDepth, s.userData.n]).toEqual([true, 10]);   // n: left out of the water's mirror, as the trees are
    expect(c.shade(o, 9)).toBe(s); expect(G.instanceCount).toBe(9); c.shade(o, 9, 0); expect(G.getIndex()!.count).toBe(255); c.shade(o, 9); expect(G.getIndex()!.count).toBe(15);
  });
});
