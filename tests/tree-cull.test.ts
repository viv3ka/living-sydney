import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { NearTrees, type TreeSource } from '../web/src/engine/trees.ts';

/* a forest of 900 trees about the eye, on ground that rises and falls, some with a crown width of their own */
let s = 11; const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, N = 900, inst = new Int16Array(N * 4), kind = new Uint16Array(N * 2);
for (let i = 0; i < N; i++) { inst.set([(rnd() - 0.5) * 900 * 16, (20 + rnd() * 200) * 16, (rnd() - 0.5) * 900 * 16, 40 + rnd() * 360], i * 4); kind[i * 2 + 1] = i % 3 ? 0 : 300 + rnd() * 2500; }
const src: TreeSource = { inst, kind, ox: 0, oz: 0, count: N };
type Part = { g: THREE.InstancedBufferGeometry; m: THREE.Mesh; s?: THREE.Mesh; n: number; inst: Int16Array; kind: Uint16Array; org: Float32Array };
const partsOf = (n: NearTrees) => (n as unknown as { parts: Part[] }).parts, id = (p: Part, i: number) => [...p.inst.subarray(i * 4, i * 4 + 4), ...p.kind.subarray(i * 2, i * 2 + 2), ...p.org.subarray(i * 2, i * 2 + 2)].join();
const camera = (focus: THREE.Vector3, dist: number, az: number, tilt: number) => { const c = new THREE.PerspectiveCamera(20, 16 / 9, 10, 200000), a = (az * Math.PI) / 180, t = (tilt * Math.PI) / 180; c.position.set(focus.x - Math.sin(a) * Math.cos(t) * dist, focus.y + Math.sin(t) * dist, focus.z + Math.cos(a) * Math.cos(t) * dist); c.lookAt(focus); c.updateMatrixWorld(true); c.updateProjectionMatrix(); return { c, f: new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)) }; };

describe('whole trees out of the picture left out (trees.ts NearTrees.view, ?perf=treeCull)', () => {
  it('is off unless asked for', () => expect(new NearTrees(4).cull).toBe(false));
  it('draws every tree in the picture, and into the shadow map every one whose shadow is, also after the camera has gone as far as the map is kept for', () => {
    let seen = 0, cast = 0, left = 0, off = 0; const p = new THREE.Vector3(), q = new THREE.Vector3();
    for (let round = 0; round < 60; round++) {
      const near = new NearTrees(600, 420), focus = new THREE.Vector3((rnd() - 0.5) * 300, 60 + rnd() * 60, (rnd() - 0.5) * 300), dist = 220 + rnd() * 400, az = rnd() * 360, tilt = 12 + rnd() * 50, { c, f } = camera(focus, dist, az, tilt), high = ((2 + rnd() * 50) * Math.PI) / 180, b = rnd() * 6.28, sun = new THREE.Vector3(Math.cos(b) * Math.cos(high), Math.sin(high), Math.sin(b) * Math.cos(high));
      near.update([src], c.position, true); const was = partsOf(near).map((P) => Array.from({ length: P.n }, (_, i) => id(P, i)).sort()), list = near.view(f, sun, dist, c.position);
      expect(list.length).toBe(partsOf(near).filter((P) => P.n).length);
      // the picture as it is, and as it may be before the shadow map is drawn again (Engine.shadow)
      const later = [f, ...[1, -1].flatMap((k) => [1, -1].map((j) => camera(focus.clone().add(new THREE.Vector3(0.019 * dist * k, 0, 0.019 * dist * j)), dist * (1 + 0.03 * k), az + 2.9 * j, tilt + 2.9 * k).f))];
      partsOf(near).forEach((P, j) => {
        expect(Array.from({ length: P.n }, (_, i) => id(P, i)).sort()).toEqual(was[j]); if (!P.n) return; const a = P.g.instanceCount, d = (P.s!.geometry as THREE.InstancedBufferGeometry).instanceCount; expect(d).toBeGreaterThanOrEqual(a); expect(P.m.visible).toBe(a > 0); expect(P.s!.geometry.getAttribute('inst')).toBe(P.g.getAttribute('inst')); seen += a; cast += d - a; left += P.n - d;
        for (let i = 0; i < P.n; i++) {
          const H = P.inst[i * 4 + 3] / 10, cw = P.kind[i * 2 + 1] / 100, R = Math.min(18, cw ? cw * 0.52 : Math.min(H * 0.44, 6.4));   // points all over the tree, each followed down the sun's ray to the sea
          for (let k = 0; k < 12; k++) {
            const th = rnd() * 6.28, r = R * Math.sqrt(rnd()); p.set(P.org[i * 2] + P.inst[i * 4] / 16 + Math.cos(th) * r, P.inst[i * 4 + 1] / 16 + rnd() * H * 1.05, P.org[i * 2 + 1] + P.inst[i * 4 + 2] / 16 + Math.sin(th) * r);
            if (i >= a) expect(f.containsPoint(p)).toBe(false); if (i < d) { if (i >= a && k === 0) off++; continue; }
            for (let t = 0, T = p.y / sun.y; t <= 1; t += 1 / 24) { q.copy(p).addScaledVector(sun, -T * t); for (const g of later) if (g.containsPoint(q)) throw new Error(`a tree left out of the shadow map casts into the picture, round ${round}`); }
          }
        }
      });
    }
    expect(seen).toBeGreaterThan(100); expect(cast).toBeGreaterThan(100); expect(left).toBeGreaterThan(5000); expect(off).toBeGreaterThan(100);
  });
  it('sends the GPU nothing while the order stands, and all that is drawn when it changes', () => {
    const near = new NearTrees(600, 420), at = new THREE.Vector3(0, 80, 0), sun = new THREE.Vector3(0.6, 0.5, 0.6).normalize(), version = () => partsOf(near).map((P) => (P.g.getAttribute('inst') as THREE.InstancedBufferAttribute).version), one = camera(at, 300, 0, 30);
    near.update([src], one.c.position, true); near.view(one.f, sun, 300, one.c.position); const v = version(); near.update([src], one.c.position, true); expect(near.changed).toBe(false); near.view(one.f, sun, 300, one.c.position); expect(version()).toEqual(v);
    const two = camera(at, 300, 1e-6, 30); near.update([src], two.c.position, true); near.view(two.f, sun, 300, two.c.position); expect(near.changed).toBe(false); expect(version()).toEqual(v);   // a hair's turn moves no tree in or out
    const far = camera(at, 300, 0, 30); far.c.rotateY(0.6); far.c.updateMatrixWorld(true); const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(far.c.projectionMatrix, far.c.matrixWorldInverse)), before = partsOf(near).map((P) => (P as any).up); near.update([src], far.c.position, true); near.view(f, sun, 300, far.c.position); expect(near.changed).toBe(false);
    const w = version(); expect(w).not.toEqual(v); partsOf(near).forEach((P: any, j) => { if (!P.n) return; const d = P.s.geometry.instanceCount; expect((P as any).up).toBeGreaterThanOrEqual(d); if (w[j] !== v[j] && d) expect((P.g.getAttribute('inst') as any).updateRanges).toEqual([{ start: 0, count: d * 4 }]); else expect(P.up).toBe(before[j]); });
  });
});
