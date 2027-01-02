import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { City } from '../web/src/engine/tiles.ts';
import { ballOf, landSpan, tileBall } from '../web/src/engine/tile-span.ts';

/** A city 16 km square of flat land `up` metres high, with every kind of tile, that asks for tiles and is never given them. */
function city(up: number) {
  const c = new City() as any, n = 513, near: [number, number][] = [], far: [number, number][] = [];
  for (let y = -8; y < 8; y++) for (let x = -8; x < 8; x++) near.push([x, y]); for (let y = -2; y < 2; y++) for (let x = -2; x < 2; x++) far.push([x, y]);
  c.meta = { gx0: -8000, gn0: -8000, gw: n, gh: n, cell: 31.25, tiles: { g: near, b: near, m: near, t: near, f: far, l: far } }; c.have = Object.fromEntries(Object.entries(c.meta.tiles).map(([k, v]) => [k, new Set((v as number[][]).map(([x, y]) => `${x}_${y}`))]));
  c.heightData = new Float32Array(n * n).fill(up); c.landed = true; c.sea = new THREE.Mesh(); c.pump = () => {}; return c;
}
/** The camera `dist` from a place on that land, above it to the south-west, looking down at `tilt`. */
function eye(up: number, dist = 900, tilt = 35) {
  const cam = new THREE.PerspectiveCamera(20, 16 / 9, dist * 0.12, 16500), focus = new THREE.Vector3(500, up, -500), t = (tilt * Math.PI) / 180, a = Math.PI / 6;
  cam.position.set(500 - Math.sin(a) * Math.cos(t) * dist, up + Math.sin(t) * dist, -500 + Math.cos(a) * Math.cos(t) * dist); cam.lookAt(focus); cam.updateMatrixWorld(true);
  return { cam, focus, frustum: new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)) };
}
const chosen = (up: number) => { const c = city(up), { cam, focus, frustum } = eye(up); c.update(cam, frustum, focus); return [...c.tiles.values()].filter((t: any) => t.wantT < 1e5).map((t: any) => t.key).sort(); };

describe('tiles on high ground', () => {
  it('are chosen at 1,000 m, as at Katoomba, where they are at 10 m', () => {
    for (const up of [1000, 600, 230]) { const k = chosen(up); for (const kind of ['g', 'b', 't']) expect(k).toContain(kind + '0_0'); expect(k).toContain('f0_0'); }
    // the same near tiles, whatever the height: only the eye's height over the sea, which their distance is reckoned from, differs
    expect(chosen(1000).filter((k) => k[0] === 'g')).toEqual(chosen(10).filter((k) => k[0] === 'g'));
  });
  it('are drawn once built: what is in them lies within the balls three.js looks for them by', () => {
    const c = city(1000), { frustum } = eye(1000, 400, 15), q = (x: number, y: number, z: number, w = 0) => [x * 16, y * 16, z * 16, w], square = Int16Array.from([...q(-500, 1000, -500), ...q(500, 1000, -500), ...q(500, 1010, 500), ...q(-500, 1000, 500)]);
    const t = c.get('g', 0, 0); c.build(t, { bytes: 0, head: {}, s: { bp: square, ba: new Uint8Array(16), bi: Uint16Array.from([0, 1, 2, 0, 2, 3]) } });
    expect(t.objs.length).toBe(1); for (const o of t.objs) expect(frustum.intersectsObject(o)).toBe(true);
  });
});
describe('the balls', () => {
  it('take the least and greatest height of a tile, its edges included', () => {
    const m = { gx0: 0, gn0: 0, gw: 65, gh: 65, cell: 31.25 }, H = new Float32Array(65 * 65).fill(300); H[32 * 65 + 32] = 950; H[0] = 120;
    expect(landSpan(H, m, 500, -500, 1000)).toEqual([120, 950]); expect(landSpan(H, m, 1500, -1500, 1000)).toEqual([300, 950]); expect(landSpan(H, m, 1500, -500, 1000)).toEqual([300, 950]);
  });
  it('hold the tile’s corners, from its lowest ground to a tower on its highest', () => {
    const s = new THREE.Sphere(); for (const span of [[0, 20], [250, 1000], [-2, 1100]] as [number, number][]) { tileBall(s, 500, -500, span, 800); for (const y of [span[0], span[1], span[1] + 350]) expect(s.containsPoint(new THREE.Vector3(1000, y, -1000))).toBe(true); }
  });
  it('hold every point, and a tree to its top', () => {
    const p = Int16Array.from([-8000, 16000, 100, 300, 7000, 12000, -7900, 50]), s = ballOf(new THREE.Sphere(), p, 0, true);
    for (const [x, y, z] of [[-500, 1000, 6.25], [-500, 1030, 6.25], [437.5, 750, -493.75], [437.5, 755, -493.75]]) expect(s.center.distanceTo(new THREE.Vector3(x, y, z))).toBeLessThanOrEqual(s.radius + 0.01);
  });
});
