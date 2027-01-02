// The modelled people (?perf=folk) stand where the walking model puts its walkers: the same places the marks' shader finds
// (people-plan.ts placeAt), each dealt once and kept, with only the children somebody is minding beside them.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, PU, init } from '../web/src/engine/people.ts';
import { hk, placeAt } from '../web/src/engine/people-plan.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';
import { Folk, street, type Seat } from '../web/src/engine/folk/city.ts';
import { LEVELS, MODELS, WIDE, thingAt } from '../web/src/engine/folk/models.ts';
import { CAST } from '../web/src/engine/folk/people.ts';
import { centreAt, party, ready } from '../web/src/engine/folk/mix.ts';
import { K } from '../web/src/engine/folk/poses.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, unknown>;
const T0 = Date.parse('2026-11-18T13:05:00+11:00');

describe('the modelled people in a city', () => {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null }), cam = new THREE.PerspectiveCamera(100, 1, 0.5, 5000), P = p as any; let wall = T0, frame = 0;
  p.now = () => wall; p.wall = () => wall; p.on = { walk: true, ride: true, flow: false }; p.add('p:a', 0, 0, S);
  const t = p.tileOf('p:a')!, busy = t.plan.pieces.filter((q) => !q.rider).sort((a, b) => b.n - a.n)[0];
  cam.position.set((busy.x0 + busy.x1) / 2, busy.y + 70, (busy.z0 + busy.z1) / 2); cam.up.set(0, 0, -1); cam.lookAt(cam.position.x, 0, cam.position.z); cam.updateMatrixWorld(); U.uPx.value = (2 * Math.tan((50 * Math.PI) / 180)) / 900;
  const F = new Folk({ T: THREE as never, U: U as never, vert: COMMON_VERT, frag: COMMON_FRAG, city: 'sydney', dark: false }); p.near.folk = F; p.near.roads = street;
  const draw = (dt: number) => { wall += dt; frame++; p.see('p:a', frame, true, 0); p.update(cam, frame, 1, 1); };
  for (let i = 0; i < MODELS + 3; i++) draw(16);
  const at = () => Array.from({ length: F.poses.n }, (_, i) => { const a = (F.poses as any).table as Float32Array; return [a[i * 16], a[i * 16 + 3], a[i * 16 + 1]]; });
  const due = () => {
    const R = PU.uNear.value, e = PU.uNearEye.value, out: number[][] = [];
    for (const s of t.plan.slots[1]) { const q = placeAt(t.plan, 1, s, PU.uPT.value, PU.uSince.value, [t.cx, t.cz]); if (!q.on) continue; const st = t.plan.pieces[s >> 5].stream, seed = Math.floor(t.plan.data[st * 8 + 3] * 16777216); if (Math.hypot(q.p[0] - e.x, q.p[1] - e.y, q.p[2] - e.z) < R.x - R.y * hk(q.km, seed, 5)) out.push([...q.p, q.kind]); } return out;
  };
  it('are drawn once all are modelled, in place of every near walker and of no other', () => {
    expect(F.on).toBe(true); const seen = at(), want = due(), V = new THREE.Vector3(); expect(want.length).toBeGreaterThan(20);
    const inView = want.filter((q) => { V.set(q[0], q[1] + 0.9, q[2]).project(cam); return Math.max(Math.abs(V.x), Math.abs(V.y)) < 0.95; }), near = (q: number[], list: number[][], d: number) => list.some((r) => Math.hypot(r[0] - q[0], r[1] - q[1], r[2] - q[2]) < d);
    // one walking a bicycle stands beside it, and the bicycle has the place
    for (const q of inView) expect(near(q, seen, 0.02)).toBe(true); for (const q of seen) expect(near(q, want, 1.5)).toBe(true);
    expect(seen.length).toBeGreaterThanOrEqual(inView.length); expect(seen.length).toBeLessThan(want.length * 1.35 + want.filter((q) => q[3] > 1.5).length);
  });
  it('give every rider something to ride, and a helmet or a scooter', () => {
    const c = F.poses.count, models = (m: number) => { let n = 0; for (let l = 0; l < LEVELS; l++) n += c[m * LEVELS + l]; return n; };
// the fixture has no riders near its busiest street: its walkers are made riders for a frame, a fifth of them on scooters
    const was = F.runs; (F as any).known.clear(); F.runs = was.map((r) => ({ ...r, dyn: Float32Array.from(r.dyn, (v, i) => (i === 2 ? 2.2 : v)) })); F.frame(cam, PU.uPT.value, PU.uSince.value, PU.uNear.value, PU.uNearEye.value);
    const things = models(thingAt('road')) + models(thingAt('town')) + models(thingAt('scooter')); expect(things).toBeGreaterThan(0); let clad = 0; CAST.forEach((k, i) => { if (k.ride) clad += models(i); }); expect(clad).toBeGreaterThan(0); expect(clad).toBeLessThanOrEqual(things); expect(F.drawn - models(thingAt('kaffiyeh'))).toBe(things * 2); F.runs = was; (F as any).known.clear(); draw(16);
  });
  it('sit where the seats are, each the same person until they go, and nobody with a pack on or a bicycle', () => {
    const e = cam.position, seat = (i: number): Seat => ({ x: e.x + (i % 20) - 10, y: e.y - 60, z: e.z + Math.floor(i / 20) - 5, way: 0.3, table: i % 2 === 0, trade: i % 4, lamp: 0.5, from: -100, to: i === 0 ? 0.0001 : 500, seed: (i + 0.5) / 200 });
    F.runs = []; F.seated = Array.from({ length: 200 }, (_, i) => seat(i)); F.seatNow = 1; const go = () => F.frame(cam, 10, 0, PU.uNear.value, PU.uNearEye.value); const worn = () => { let n = 0; for (let l = 0; l < LEVELS; l++) n += F.poses.count[thingAt('kaffiyeh') * LEVELS + l]; return n; }; go(); expect(F.drawn - worn()).toBe(199); // the one who has gone is not drawn
    const sat = () => [...(F as any).known].filter(([k]: any) => k < 0).map(([k, v]: any) => [k, v.list[0].c]); const was = sat(); go(); expect(sat()).toEqual(was); expect(new Set(was.map(([, c]: any) => c)).size).toBeGreaterThan(12);
    for (const [, c] of was) { const k = CAST[c]; expect(k.ride || k.aid || k.runner || k.child || k.bag === 'pack', k.name).toBeFalsy(); }
  });
  it('has kaffiyehs here and there, most in inner Melbourne, on any background, and never where something else is at the neck', () => {
    const many = (city: 'sydney' | 'melbourne', km: number) => { const s = ready({ city, centre: centreAt(city, km), km, place: { shops: 0.5, homes: 0.5 }, weekend: true, hour: 13, access: 0.8 }), all = Array.from({ length: 30000 }, (_, i) => party(s, (k) => hk(i, 77, k))).flat().filter((p) => p.band > 0), on = all.filter((p) => p.worn); for (const p of on) { const k = CAST[p.c]; expect(!!k.neck || k.hat === 'scarf' || !!k.ride).toBe(false); } return { share: (100 * on.length) / all.length, from: new Set(on.map((p) => p.from)).size }; };
    const inner = many('melbourne', 4), outer = many('melbourne', 25), syd = many('sydney', 2); expect(inner.share).toBeGreaterThan(2.5); expect(inner.share).toBeLessThan(5.5); for (const x of [outer, syd]) { expect(x.share).toBeGreaterThan(0.4); expect(x.share).toBeLessThan(1.4); } expect(inner.from).toBeGreaterThan(5);
  });
  it('are drawn in one call, each with the mesh of their own model at their own level', () => {
    const mesh = F.group.children[0] as any, g = mesh.geometry as THREE.BufferGeometry, n = F.drawn; expect(F.group.children.length).toBe(1); expect(mesh._multiDrawCount).toBe(n); expect(n).toBeGreaterThan(0);
    const index = g.getIndex()!, a = g.getAttribute('a'), bands = mesh.material.uniforms.uModels.value.image.data as Float32Array, T = (F.poses as any).table as Float32Array, cast = (F as any).cast;
    for (let i = 0; i < n; i++) { const m = T[i * 16 + 13], l = T[i * 16 + 14], L = cast[m].levels[l], at = mesh._multiDrawStarts[i] / 4; expect(mesh._multiDrawCounts[i]).toBe(L.index.length); for (const j of [0, L.index.length - 1]) { const v = index.getX(at + j), w = L.index[j]; for (let c = 0; c < 4; c++) expect(a.getComponent(v, c)).toBe(L.a[w * 4 + c]); } expect(bands[(m * WIDE + l) * 4]).toBe(Math.fround(cast[m].bands[l][0])); }
  });
  it('keep who they are as they walk', () => {
    const who = new Map([...P.near.folk.known].map(([k, v]: any) => [k, v.list])); for (let i = 0; i < 30; i++) draw(33); let kept = 0; for (const [k, v] of P.near.folk.known) if (who.has(k)) { expect(v.list).toBe(who.get(k)); kept++; } expect(kept).toBeGreaterThan(10);
  });
  it('take three.js\'s constants as numbers, which are three\'s', () => { for (const [k, v] of Object.entries(K)) expect((THREE as any)[k], k).toBe(v); });
});
