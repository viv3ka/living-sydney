// Circling a point (web/src/engine/camera.ts): what a selection and your location do to the camera's controls.
import { beforeAll, describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import type { CameraRig as Rig } from '../web/src/engine/camera.ts';

let CameraRig: typeof Rig;
beforeAll(async () => { vi.stubGlobal('addEventListener', () => {}); ({ CameraRig } = await import('../web/src/engine/camera.ts')); });

function rig() {
  const on: Record<string, (e: any) => void> = {}, el = { addEventListener: (n: string, f: any) => { on[n] = f; }, setPointerCapture() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }) } as any;
  const r = new CameraRig(el, (ray, o) => ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), o ?? new THREE.Vector3()), () => 0); r.resize(800, 600); r.snap({ x: 0, z: 0, dist: 2000, az: 0, tilt: 45 });
  const run = (s: number) => { for (let i = 0; i < s * 60; i++) r.update(1 / 60); }; run(3);
  const drag = (x0: number, y0: number, x1: number, y1: number) => { const e = (clientX: number, clientY: number) => ({ clientX, clientY, pointerId: 1, button: 0 }); on.pointerdown(e(x0, y0)); for (let i = 1; i <= 10; i++) on.pointermove(e(x0 + ((x1 - x0) * i) / 10, y0 + ((y1 - y0) * i) / 10)); on.pointerup(e(x1, y1)); };
  const middle = (v: THREE.Vector3) => { const s = v.clone().project(r.cam); return Math.hypot(s.x, s.y); };
  return { r, run, drag, middle, wheel: (deltaY: number, clientX: number, clientY: number) => on.wheel({ deltaY, deltaMode: 0, clientX, clientY, preventDefault() {} }) };
}

describe('circling a point', () => {
  it('pans on a drag with nothing circled', () => { const { r, run, drag } = rig(); drag(400, 200, 500, 200); run(3); expect(r.pose.az).toBeCloseTo(0); expect(Math.abs(r.pose.x)).toBeGreaterThan(20); });
  it('brings the point to the middle, its height included, and keeps it there as a drag turns and the wheel zooms', () => {
    const { r, run, drag, middle, wheel } = rig(), p = new THREE.Vector3(300, 120, -200); r.orbit(() => p); run(6); expect(middle(p)).toBeLessThan(0.01);
    drag(400, 200, 500, 200); run(3); expect(Math.abs(r.pose.az)).toBeGreaterThan(15); expect(middle(p)).toBeLessThan(0.01); expect(r.orbiting).toBe(true);
    wheel(-240, 700, 500); run(3); expect(r.pose.dist).toBeLessThan(1500); expect(middle(p)).toBeLessThan(0.01);
  });
  it('lands a flight on a point that moves meanwhile', () => {
    const { r, run, middle } = rig(), p = new THREE.Vector3(3000, 0, 0); r.flyTo({ x: 3000, z: 0, dist: 1000 }, 2); r.orbit(() => p); let last = r.pose.x, jump = 0;
    for (let i = 0; i < 121; i++) { p.z += 1; r.update(1 / 60); jump = Math.max(jump, Math.abs(r.pose.x - last)); last = r.pose.x; } expect(r.pose.dist).toBeCloseTo(1000, -1); expect(Math.hypot(r.pose.x - p.x, r.pose.z - p.z)).toBeLessThan(5); expect(jump).toBeLessThan(100); run(1); expect(middle(p)).toBeLessThan(0.05);
  });
  it('stops a flight bound elsewhere without a jump', () => {
    const { r, run, middle } = rig(), p = new THREE.Vector3(-500, 0, 0); r.flyTo({ x: 3000, z: 0 }, 2); run(1); const x = r.pose.x; r.orbit(() => p, true); r.update(1 / 60); expect(Math.abs(r.pose.x - x)).toBeLessThan(200); run(8); expect(middle(p)).toBeLessThan(0.01);
  });
  it('ends when the camera is taken elsewhere, and a drag pans again', () => {
    const { r, run, drag } = rig(); r.orbit(() => new THREE.Vector3()); r.flyTo({ x: 500 }, 1); expect(r.orbiting).toBe(false); run(3); const az = r.pose.az; drag(400, 200, 500, 200); run(2); expect(r.pose.az).toBeCloseTo(az);
  });
});
