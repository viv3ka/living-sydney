import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { Fleet, Path } from '../web/src/live/fleet.ts';
import { MODELS } from '../web/src/live/models.ts';
import { NearTrees } from '../web/src/engine/trees.ts';
import { DeckIndex } from '../web/src/engine/decks.ts';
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
  it('laid out over several frames, are the tile laid out at once; dropped half way, they leave nothing', () => {
    const p = people(['p:whole']), P = p as any, cam = new THREE.PerspectiveCamera(); let frame = 0, told = 0; const go = () => p.update(cam, ++frame, 0.2, 1);
    let clock = 0; const now = vi.spyOn(performance, 'now').mockImplementation(() => (clock += 3)); // two steps a frame
    try {
      const guess = p.add('p:slow', 0, 0, tile, (b) => { told = b; }); expect(guess).toBeGreaterThan(0); expect(p.tileOf('p:slow')).toBeNull(); go(); expect(p.tileOf('p:slow')).toBeNull();
      let n = 1; while (!p.tileOf('p:slow') && n < 1000) { go(); n++; } expect(n).toBeGreaterThan(3); go();
      const a = p.tileOf('p:whole')! as any, b = p.tileOf('p:slow')! as any; expect(told).toBe(a.bytes); expect(b.bytes).toBe(a.bytes); expect(b.plan.data).toEqual(a.plan.data); expect(b.plan.dyn).toEqual(a.plan.dyn); expect(b.plan.slots).toEqual(a.plan.slots); expect(b.plan.pieces).toEqual(a.plan.pieces); expect([...b.outs.keys()]).toEqual([...a.outs.keys()]);
      const slots = (t: any) => t.cells.map((c: any) => c.layers.map((L: any) => [L.m, !!L.shadow, [...L.mark.geometry.getAttribute('slot').array]])); expect(slots(b)).toEqual(slots(a));
      const held = P.pages.reduce((k: number, g: any) => k + g.held.length, 0); p.add('p:gone', 0, 0, tile, () => { throw new Error('told of a tile dropped'); }); go(); go(); p.drop('p:gone'); for (let i = 0; i < 200; i++) go(); expect(p.tileOf('p:gone')).toBeNull(); expect(P.jobs.length).toBe(0); expect(P.pages.reduce((k: number, g: any) => k + g.held.length, 0)).toBe(held);
    } finally { now.mockRestore(); }
  });
  it('find each walking stream its nearest school within 400 m, as a search of them all does', () => {
    const p = people(['p:a']), t = p.tileOf('p:a')!, S = new Float32Array(600); let s = 3; const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
    for (let i = 0; i < S.length; i += 2) { S[i] = t.cx + (rnd() - 0.5) * 6000; S[i + 1] = t.cz + (rnd() - 0.5) * 6000; }
    p.schools = S; (p as any).schoolOf(t.plan.streams); let near = 0;
    for (const st of t.plan.streams) { if (st.mode !== 'walk' || st.kind !== 0) continue; let best = 1e9; for (let i = 0; i < S.length; i += 2) best = Math.min(best, Math.hypot(S[i] - st.mx, S[i + 1] - st.mz)); const want = Math.max(0, 1 - best / 400); expect(st.school).toBeCloseTo(want, 9); if (want) near++; }
    expect(near).toBeGreaterThan(10);
  });
});

describe('a deck looked up by where its triangles lie', () => {
  it('is the deck a search of them all finds, highest and lowest, and none where there is none', () => {
    let s = 11; const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, V = 900, T = 700, p = new Int16Array(V * 4), i = new Uint16Array(T * 3);
    for (let v = 0; v < V; v += 3) { const x = (rnd() - 0.5) * 16000, z = (rnd() - 0.5) * 16000, r = rnd() < 0.1 ? 6000 : 900; for (let c = 0; c < 3; c++) { p[(v + c) * 4] = Math.max(-16000, Math.min(16000, x + (rnd() - 0.5) * r)); p[(v + c) * 4 + 1] = rnd() * 900; p[(v + c) * 4 + 2] = Math.max(-16000, Math.min(16000, z + (rnd() - 0.5) * r)); } }
    for (let t = 0; t < T; t++) { const v = Math.floor(rnd() * (V / 3)) * 3; i.set([v, v + 1, v + 2], t * 3); }
    const plain = (lx: number, lz: number, lowest: boolean) => { let top = -Infinity; for (let k = 0; k < i.length; k += 3) { const a = i[k] * 4, b = i[k + 1] * 4, c = i[k + 2] * 4, ax = p[a], az = p[a + 2], bx = p[b], bz = p[b + 2], cx = p[c], cz = p[c + 2], d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (!d) continue; const u = ((bz - cz) * (lx - cx) + (cx - bx) * (lz - cz)) / d, v = ((cz - az) * (lx - cx) + (ax - cx) * (lz - cz)) / d; if (u < 0 || v < 0 || u + v > 1) continue; const y = (u * p[a + 1] + v * p[b + 1] + (1 - u - v) * p[c + 1]) / 16; top = top === -Infinity ? y : lowest ? Math.min(top, y) : Math.max(top, y); } return top > -Infinity ? top : null; };
    const D = new DeckIndex(p, i); let found = 0; for (let q = 0; q < 4000; q++) { const k = q % 5 ? null : Math.floor(rnd() * V) * 4, x = k === null ? (rnd() - 0.5) * 20000 : p[k], z = k === null ? (rnd() - 0.5) * 20000 : p[k + 2]; for (const low of [true, false]) { const a = plain(x, z, low); expect(D.at(x, z, low)).toBe(a); if (a !== null) found++; } }
    expect(found).toBeGreaterThan(500); expect(new DeckIndex(p, new Uint16Array(0)).at(0, 0, true)).toBeNull();
  });
});
describe('the route ribbons raised in place', () => {
  it('stand where ribbons made afresh would', () => {
    const line = (n: number, under: (i: number) => number) => { const p = new Float32Array(n * 4); for (let i = 0; i < n; i++) p.set([i * 20, Math.sin(i) * 30, 5, under(i)], i * 4); return new Path(p, 0); };
    const f: any = Object.create(Fleet.prototype), a = line(30, (i) => (i > 20 ? 1 : i > 8 && i < 15 ? 2 : 0)), b = line(12, (i) => (i < 4 ? 1 : 0)), ferry = line(6, () => 0);
    Object.assign(f, { lines: new THREE.Group(), ribbon: new Map(), raised: new Map(), rail: { A: { color: '#123456', type: 'suburban', lines: [a, b] }, F: { color: '#223344', type: 'ferry', lines: [ferry] } } }); f.buildLines();
    const heights = () => f.lines.children.map((m: THREE.Mesh) => Array.from(m.geometry.getAttribute('position').array)); const before = heights();
    for (const [l, i0, i1] of [[a, 9, 14], [a, 19, 23], [b, 0, 0], [b, 11, 11]] as [Path, number, number][]) { for (let i = i0; i <= i1; i++) l.p[i * 4 + 2] = 20 + i; const R = f.raised.get(l); f.raised.set(l, R ? [Math.min(R[0], i0), Math.max(R[1], i1)] : [i0, i1]); }
    f.raiseLines(); const raised = heights(); expect(raised).not.toEqual(before); f.buildLines(); expect(raised).toEqual(heights());
  });
});
describe('every vehicle model', () => {
  it('makes a shape when asked, and the same one again', () => { for (const [k, m] of Object.entries(MODELS)) { expect(m.geo.getAttribute('position').count, k).toBeGreaterThan(20); expect(m.geo).toBe(m.geo); expect(m.len, k).toBeGreaterThan(5); } });
});

describe('the nearest trees\' reach', () => {
  it('is halfway between the last tree kept and the first not, as sorting them all gives', () => {
    let s = 5; const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, near = new NearTrees(4) as any;
    for (let k = 0; k < 300; k++) { const n = 2 + Math.floor(rnd() * 400), cap = 1 + Math.floor(rnd() * (n - 1)), d = Float32Array.from({ length: n }, () => (k % 3 ? rnd() * 300 : Math.floor(rnd() * 6))), o = d.slice().sort(); near.d = d; expect(near.middle(n, cap)).toBe((o[cap - 1] + o[cap]) / 2); }
  });
});
