import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { Path } from '../web/src/live/fleet.ts';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

/** The frame's cheaper ways of asking (docs/performance/C-cpu.md) give the answers the plain ways gave. */
describe('Path.from', () => {
  const rnd = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646; })();
  it('finds what at() finds, from any guess, on lines with repeated points and at and past both ends', () => {
    for (let k = 0; k < 40; k++) {
      const n = 2 + Math.floor(rnd() * 60), p = new Float32Array(n * 4); let x = 0, z = 0;
      for (let i = 0; i < n; i++) { if (i && rnd() > 0.15) { x += rnd() * 40 - 10; z += rnd() * 40 - 20; } p.set([x, z, rnd() < 0.2 ? -1 : rnd() * 30, Math.floor(rnd() * 3)], i * 4); }
      const P = new Path(p), a = { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }, b = { ...a }; let at = 0;
      for (let q = 0; q < 200; q++) {
        const s = q % 10 === 0 ? P.s[Math.floor(rnd() * n)]! : rnd() * (P.len + 40) - 20, from = q % 3 === 0 ? Math.floor(rnd() * (n + 4)) - 2 : at;
        P.at(s, a); at = P.from(from, s, b); expect(b).toEqual(a);
      }
    }
  });
});

describe('people in shared textures', () => {
  const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
  const tile = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, unknown>;
  const people = (keys: string[]) => { init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' }); const p = new People({ movement: null }); p.at = Date.parse('2026-12-08T13:05:00+11:00'); for (const k of keys) p.add(k, 0, 0, tile); return p; };
  it('keep each tile apart, where its meshes\' matrices say it lies, through tiles dropped and others taking their room', () => {
    const p = people(['p:a']), P = p as any, want = p.tileOf('p:a')!.plan.data.slice(); for (const k of ['p:b', 'p:c']) p.add(k, 0, 0, tile);
    const right = () => { const rows: [unknown, number, number][] = []; for (const t of p.tiles.values()) { const x = t as any, g = x.slab.page, D = g.data.image.data as Float32Array, Y = g.dyn.image.data as Float32Array, M = x.cells[0].layers[0].mark.matrixWorld.elements;
      expect(M[0]).toBe(x.slab.base); expect(M[1]).toBe(x.slab.dyn); expect(M[4]).toBe(x.slab.base + x.plan.off[0]); expect(M[5]).toBe(x.slab.base + x.plan.off[1]); expect([M[12], M[13], M[14], M[15]]).toEqual([x.cx, 0, x.cz, 1]);
      expect(D.subarray(M[0] * 4, M[0] * 4 + x.plan.data.length)).toEqual(want); expect(Y.subarray(M[1] * 4, M[1] * 4 + x.plan.dyn.length)).toEqual(x.plan.dyn);
      for (const [q, a, n] of rows) if (q === g) expect(M[0] >= a + n || a >= M[0] + x.plan.data.length / 4).toBe(true); rows.push([g, M[0], x.plan.data.length / 4]); } };
    for (const t of p.tiles.values()) P.writeTile(t, p.at); right();
    p.drop('p:b'); p.add('p:d', 0, 0, tile); p.add('p:e', 0, 0, tile); for (const t of p.tiles.values()) P.writeTile(t, p.at! + 3600e3); right();
    for (const k of [...p.tiles.keys()]) p.drop(k); expect(P.pages.length).toBe(0);
  });
  it('find each walking stream its nearest school within 400 m, as a search of them all does', () => {
    const p = people(['p:a']), t = p.tileOf('p:a')!, S = new Float32Array(600); let s = 3; const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
    for (let i = 0; i < S.length; i += 2) { S[i] = t.cx + (rnd() - 0.5) * 6000; S[i + 1] = t.cz + (rnd() - 0.5) * 6000; }
    p.schools = S; (p as any).schoolOf(t.plan.streams); let near = 0;
    for (const st of t.plan.streams) { if (st.mode !== 'walk' || st.kind !== 0) continue; let best = 1e9; for (let i = 0; i < S.length; i += 2) best = Math.min(best, Math.hypot(S[i] - st.mx, S[i + 1] - st.mz)); const want = Math.max(0, 1 - best / 400); expect(st.school).toBeCloseTo(want, 9); if (want) near++; }
    expect(near).toBeGreaterThan(10);
  });
});
