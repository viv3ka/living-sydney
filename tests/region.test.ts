import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { REGION, Region } from '../web/src/engine/region.ts';

describe('the level for views of a whole region (web/src/engine/region.ts)', () => {
  it('is off unless asked for', () => expect(REGION).toBe(0));
  it('puts its buildings in metres, and leaves the city as it was where its file does not come', async () => {
    const was = globalThis.fetch, warn = console.warn; let said = 0; globalThis.fetch = (async () => new Response('', { status: 404 })) as typeof fetch; console.warn = () => { said++; };
    try {
      const r = new Region({ gw: 3, gh: 3 } as any, 'http://x/region.bin', 1); await new Promise((ok) => setTimeout(ok, 5)); expect([r.ready, r.failed, said]).toEqual([false, true, 1]);
      const [water, bld] = r.build({ wp: new Int16Array(12), wi: new Uint16Array([0, 1, 2]), p: new Int16Array([4, 16, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0]), a: new Uint8Array(12), i: new Uint16Array([0, 1, 2]) }, 100, 200), v = new THREE.Vector3(4 / 32767, 16 / 32767, 8 / 32767).applyMatrix4(bld.matrixWorld);
      expect(v.toArray().map((n) => +n.toFixed(4))).toEqual([101, 1, 202]); expect((bld.material as THREE.ShaderMaterial).vertexShader).toContain('8191.75'); expect([water.renderOrder, bld.renderOrder]).toEqual([4, 7]);
      const g = new THREE.Group(); r.show('0_0', 0, 0, g); expect([g.children.length, r.shown.length, g.children[0].visible]).toEqual([1, 1, true]); r.clear(); expect([r.shown.length, g.children[0].visible]).toEqual([0, false]);
    } finally { globalThis.fetch = was; console.warn = warn; }
  });
});
