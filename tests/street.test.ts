// Standing in the street (web/src/engine/camera.ts, walls.ts): down to it, about in it, up to its walls, and back up.
import { beforeAll, describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import type { CameraRig as Rig, Streets } from '../web/src/engine/camera.ts';
import { BERTH, RISER, WallIndex, outlook, sight, walk } from '../web/src/engine/walls.ts';

const on: Record<string, (e: any) => void> = {}; let CameraRig: typeof Rig, NEAREST: number;
beforeAll(async () => { vi.stubGlobal('addEventListener', (n: string, f: any) => { on['w' + n] = f; }); ({ CameraRig, NEAREST } = await import('../web/src/engine/camera.ts')); });

/** Upright walls from corner to corner, in metres, y0 to y1, two triangles each. */
function walls(list: [number, number, number, number, number?, number?][]) {
  const p: number[] = [], i: number[] = []; for (const [ax, az, bx, bz, y0 = 0, y1 = 20] of list) { const o = p.length / 4; for (const [x, y, z] of [[ax, y0, az], [bx, y0, bz], [bx, y1, bz], [ax, y1, az]]) p.push(x * 16, y * 16, z * 16, 0); i.push(o, o + 1, o + 2, o, o + 2, o + 3); }
  return new WallIndex(Int16Array.from(p), Uint16Array.from(i), 0, 0);
}
function rig(more: Partial<Streets> = {}) {
  const el = { addEventListener: (n: string, f: any) => { on[n] = f; }, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }) } as any;
  const r = new CameraRig(el, (ray, o) => ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), o ?? new THREE.Vector3()), () => 0);
  r.streets = { groundLoaded: () => true, floor: () => 0, walk: (_a, _b, x, z) => [x, z], standAt: (x, z) => ({ x, z }), outlook: (_x, _z, az) => az, ...more }; r.resize(800, 600); r.snap({ x: 100, z: 50, dist: 2000, az: 30, tilt: 45 });
  const run = (s: number, each?: () => void) => { for (let i = 0; i < s * 60; i++) { r.update(1 / 60); each?.(); } }; const ev = (clientX: number, clientY: number) => ({ clientX, clientY, pointerId: 1, button: 0 });
  const drag = (x0: number, y0: number, x1: number, y1: number) => { on.pointerdown(ev(x0, y0)); for (let i = 1; i <= 10; i++) on.pointermove(ev(x0 + ((x1 - x0) * i) / 10, y0 + ((y1 - y0) * i) / 10)); on.pointerup(ev(x1, y1)); };
  const hold = (key: string, s: number) => { on.wkeydown({ key, target: {} }); run(s); on.wkeyup({ key }); run(1); };
  return { r, run, drag, hold, wheel: (deltaY: number) => on.wheel({ deltaY, deltaMode: 0, clientX: 400, clientY: 300, preventDefault() {} }) };
}

describe('zooming', () => { it('comes as near as it may and no nearer', () => { const { r, run, wheel } = rig(); for (let i = 0; i < 60; i++) wheel(-240); run(3); expect(r.pose.dist).toBeCloseTo(NEAREST, 0); expect(r.cam.near).toBeLessThan(NEAREST / 4); }); });

describe('in the street', () => {
  it('comes down without a jump, never under the ground, to eye height with a wide lens', () => {
    const { r, run } = rig(); run(0.1); r.enter(100, 50); const was = r.cam.position.clone(); let jump = 0, least = Infinity; run(3, () => { jump = Math.max(jump, r.cam.position.distanceTo(was)); was.copy(r.cam.position); least = Math.min(least, was.y); });
    expect(jump).toBeLessThan(200); expect(least).toBeGreaterThan(1); expect(r.cam.position.toArray().map((v) => +v.toFixed(1))).toEqual([100, 1.7, 50]); expect(r.cam.fov).toBeCloseTo(62); expect(r.pose.az).toBeCloseTo(30);
  });
  it('looks about on a drag, and walks the way it looks', () => {
    const { r, run, drag, hold } = rig(); r.enter(0, 0, 0, 0, 0); drag(400, 300, 300, 300); run(1); expect(r.view.az).toBeGreaterThan(5); expect(r.cam.position.x).toBeCloseTo(0); r.face(90); run(1); hold('w', 2); expect(r.cam.position.x).toBeGreaterThan(5); expect(Math.abs(r.cam.position.z)).toBeLessThan(0.5);
  });
  it('goes back up to where the city was seen from, over where it stood', () => { const { r, run } = rig(); r.enter(400, 0); run(3); expect(r.street).toBe(true); r.leave(); run(4); expect(r.street).toBe(false); expect(r.pose.dist).toBeCloseTo(2000); expect(r.pose.tilt).toBeCloseTo(45); expect(r.pose.x).toBeCloseTo(400); expect(r.cam.fov).toBe(20); });
  it('is kept in a view, and a view opens there', () => { const { r, run } = rig(); r.enter(10, 20, 75, -12, 0); const v = r.view; expect(v).toEqual({ x: 10, z: 20, dist: 0, az: 75, tilt: -12 }); const b = rig(); b.r.snap(v); b.run(1); expect(b.r.view).toEqual(v); b.r.flyTo({ x: 0, z: 0, dist: 900, az: 0, tilt: 40 }); b.run(5); expect(b.r.pose.dist).toBeCloseTo(900); run(0); });
  it('looks along the street if it had to find one, the way the camera looked', () => { const { r, run } = rig({ standAt: () => ({ x: 7, z: 8, along: 200 }) }); r.enter(0, 0); run(3); expect(r.view).toMatchObject({ x: 7, z: 8 }); expect(r.view.az).toBeCloseTo(20); });
});

describe('walls', () => {
  it('stop a walk straight into them and are slid along at a slant', () => {
    const w = [walls([[-20, -5, 20, -5]])]; expect(walk(w, 0, 0, 0, -30, 1)[1]).toBeCloseTo(-5 + BERTH, 1); const [x, z] = walk(w, 0, 0, 10, -10, 1); expect(x).toBeGreaterThan(8); expect(z).toBeGreaterThan(-5 + BERTH - 0.1);
  });
  it('hold in a corner, and let an awning overhead pass', () => {
    const [x, z] = walk([walls([[-20, -5, 5, -5], [5, -5, 5, 20]])], 0, 0, 30, -30, 1); expect(x).toBeLessThan(5); expect(z).toBeGreaterThan(-5); expect(walk([walls([[-20, -5, 20, -5, 3, 6]])], 0, 0, 0, -30, 1)[1]).toBeCloseTo(-30);
  });
  it('know a point on them from one in the air beside them', () => { const w = walls([[-20, -5, 20, -5]]); expect(w.on(3, 8, -5.1, 0.3)).toBe(true); expect(w.on(3, 8, -4, 0.3)).toBe(false); expect(w.on(3, 25, -5, 0.3)).toBe(false); });
  it('tell indoors from out', () => {
    const roof = new WallIndex(Int16Array.from([0, 160, 0, 0, 160, 160, 0, 0, 160, 160, 160, 0, 0, 160, 160, 0]), Uint16Array.from([0, 1, 2, 0, 2, 3]), 0, 0); expect(roof.covered(5, 4, 2)).toBe(true); expect(roof.covered(5, 4, 11)).toBe(false); expect(roof.covered(12, 4, 2)).toBe(false);
  });
  it('turn an arrival that faces one to the open', () => {
    const w = [walls([[-50, -5, 50, -5]])]; expect(sight(w, 0, 0, 0, 1)).toBeCloseTo(5, 0); expect(sight(w, 0, 0, 180, 1)).toBe(120);
    const see = (az: number) => sight(w, 0, 0, az, 1); expect(outlook(see, 180)).toBe(180); expect(see(outlook(see, 0))).toBeGreaterThan(40);
  });
});

/** A flight of `n` steps across the way north, each `rise` up and `going` on from z = -5, to a landing 10 m deep. */
function flight(n: number, rise: number, going: number) {
  const p: number[] = [], i: number[] = [], quad = (...c: [number, number, number][]) => { const o = p.length / 4; for (const [x, y, z] of c) p.push(Math.round(x * 16), Math.round(y * 16), Math.round(z * 16), 0); i.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (let k = 0; k < n; k++) { const z = -5 - k * going, y = k * rise, far = k === n - 1 ? z - 10 : z - going; quad([-20, y, z], [20, y, z], [20, y + rise, z], [-20, y + rise, z]); quad([-20, y + rise, z], [20, y + rise, z], [20, y + rise, far], [-20, y + rise, far]); }
  return new WallIndex(Int16Array.from(p), Uint16Array.from(i), 0, 0);
}
/** The street as tiles.ts makes it of walls: level ground, and what stands on it. */
const built = (w: WallIndex): Partial<Streets> => ({ floor: (x, z, foot, step = RISER) => Math.max(0, (foot === undefined ? null : w.top(x, z, foot + step)) ?? 0), walk: (a, b, c, d, foot) => walk([w], a, b, c, d, foot + 1) });

describe('stairs and ledges', () => {
  it('a flight is climbed tread by tread, walking or running, and come down again', () => {
    for (const keys of [['w'], ['w', 'shift']]) {
      const { r, run } = rig(built(flight(12, 0.1875, 0.3125))); r.enter(0, 0, 0, 0, 0); for (const key of keys) on.wkeydown({ key, target: {} }); let most = 0, was = r.cam.position.y; for (let i = 0; i < 300 && r.view.z > -12; i++) { run(1 / 60); most = Math.max(most, Math.abs(r.cam.position.y - was)); was = r.cam.position.y; }
      for (const key of keys) on.wkeyup({ key }); run(1.5); expect(r.view.z).toBeLessThan(-9); expect(r.cam.position.y).toBeCloseTo(12 * 0.1875 + 1.7, 1); expect(most).toBeLessThan(0.3);
      r.face(180); run(1); on.wkeydown({ key: 'w', target: {} }); run(4); on.wkeyup({ key: 'w' }); run(1); expect(r.cam.position.y).toBeCloseTo(1.7, 2);
    }
  });
  it('a ledge as high as a stair lifts by its height, and one too high does not', () => { for (const [rise, up] of [[0.25, 0.25], [0.75, 0]]) { const { r, hold } = rig(built(flight(1, rise, 1))); r.enter(0, 0, 0, 0, 0); hold('w', 2); expect(r.view.z).toBeLessThan(-6); expect(r.cam.position.y).toBeCloseTo(1.7 + up, 2); } });
  it('a drop is fallen, not floated down', () => { const w = flight(12, 0.25, 0.3125), { r, run } = rig(built(w)); r.enter(0, 0, 0, 0, 0); on.wkeydown({ key: 'w', target: {} }); let top = 0, y = 0, n = 0; run(5, () => { y = r.cam.position.y; top = Math.max(top, y); if (r.view.z < -18.6 && y > 1.8) n++; }); on.wkeyup({ key: 'w' }); expect(top).toBeGreaterThan(4.5); expect(y).toBeLessThan(1.75); expect(n / 60).toBeGreaterThan(0.4); expect(n / 60).toBeLessThan(0.9); });
  it('no slope too steep for feet is stood on', () => { const s = (rise: number) => new WallIndex(Int16Array.from([0, 0, 0, 0, 160, 0, 0, 0, 160, rise * 160, 160, 0, 0, rise * 160, 160, 0]), Uint16Array.from([0, 1, 2, 0, 2, 3]), 0, 0); expect(s(0.5).top(5, 5, 9)).toBeCloseTo(2.5); expect(s(1.5).top(5, 5, 9)).toBe(null); expect(s(0.5).top(5, 5, 2)).toBe(null); });
});

describe('a jump and the walk', () => {
  const space = (more = {}) => { let kept = true; on.wkeydown({ key: ' ', target: {}, preventDefault() { kept = false; }, ...more }); return kept; };
  it('Space goes nearly two metres up and comes back to where it was, once for each press', () => {
    const { r, run } = rig(); r.enter(0, 0, 0, 0, 0); run(1); expect(space()).toBe(false); let top = 0, air = 0; run(1.5, () => { const y = r.cam.position.y; top = Math.max(top, y); if (y > 1.72) air++; });
    expect(top - 1.7).toBeGreaterThan(1.8); expect(top - 1.7).toBeLessThan(2); expect(air / 60).toBeGreaterThan(0.9); expect(air / 60).toBeLessThan(1.15); expect(r.cam.position.y).toBeCloseTo(1.7, 2); space({ repeat: true }); run(0.3); expect(r.cam.position.y).toBeCloseTo(1.7, 2);
  });
  it('clears a wall lower than the jump, and none taller', () => {
    for (const [tall, over] of [[1.3, true], [2.2, false], [2.8, false]] as const) { const { r, run } = rig(built(walls([[-20, -5, 20, -5, 0, tall]]))); r.enter(0, -3, 0, 0, 0); on.wkeydown({ key: 'w', target: {} }); run(1); expect(r.view.z).toBeGreaterThan(-5); for (let i = 0; i < 4; i++) { space(); run(1.2); } on.wkeyup({ key: 'w' }); expect(r.view.z < -5, `${tall} m`).toBe(over); }
  });
  it('is heard once as it leaves the ground, and during the key press', () => { const { r, run } = rig(); let n = 0; r.onLeap = () => n++; space(); expect(n).toBe(0); r.enter(0, 0, 0, 0, 0); run(1); space(); expect(n).toBe(1); run(0.3); space(); run(0.3); expect(n).toBe(1); run(1); space(); expect(n).toBe(2); });
  it('leaves Space alone over the map, and on a button chosen with the keyboard', () => { const { r, run } = rig(); expect(space()).toBe(true); r.enter(0, 0, 0, 0, 0); run(1); expect(space({ target: { closest: (q: string) => (q.startsWith('button') ? { matches: () => true } : null) } })).toBe(true); run(0.2); expect(r.cam.position.y).toBeCloseTo(1.7); });
  it('the head bobs with the steps, keeps still at rest, and moves neither the place nor the view kept', () => {
    const { r, run } = rig(); r.enter(0, 0, 0, 0, 0); run(1); expect(r.cam.position.y).toBeCloseTo(1.7, 4); on.wkeydown({ key: 'w', target: {} }); run(1); let lo = 9, hi = 0, side = 0; run(2, () => { lo = Math.min(lo, r.cam.position.y); hi = Math.max(hi, r.cam.position.y); side = Math.max(side, Math.abs(r.cam.position.x)); });
    on.wkeyup({ key: 'w' }); expect(hi - lo).toBeGreaterThan(0.03); expect(hi - lo).toBeLessThan(0.06); expect(side).toBeLessThan(0.03); expect(r.view.x).toBe(0); run(2); expect(r.cam.position.y).toBeCloseTo(1.7, 3); expect(r.cam.position.x).toBeCloseTo(0, 3);
  });
  it('and not at all for those who ask for less motion', () => { vi.stubGlobal('matchMedia', () => ({ matches: true })); const { r, run } = rig(); vi.stubGlobal('matchMedia', undefined); r.enter(0, 0, 0, 0, 0); on.wkeydown({ key: 'w', target: {} }); run(2, () => expect(r.cam.position.y).toBeCloseTo(1.7, 5)); on.wkeyup({ key: 'w' }); });
});
