import { describe, expect, it, vi } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { readyShapes } from '../web/src/engine/shapes.ts';
import { Path } from '../web/src/live/fleet.ts';
import { Fleet } from '../web/src/live/fleet.ts';

const file = new URL('../web/public/sydney/city/shapes.json', import.meta.url);
const same = (a: ArrayLike<number> | null, b: ArrayLike<number> | null) => { if (!a || !b) return a === b; if (a.length !== b.length) return false; for (let i = 0; i < a.length; i++) if (!Object.is(a[i], b[i])) return false; return true; };
describe('shapes.json made ready in the worker', () => {
  it.skipIf(!existsSync(file))('gives the lines Fleet.load makes, to the bit', async () => {
    const d = JSON.parse(readFileSync(file, 'utf8')), r = readyShapes(structuredClone(d)), f: any = Object.create(Fleet.prototype);
    Object.assign(f, { en: { city: { version: '' } }, rail: {}, bus: {}, streets: new Map(), busNo: {}, unDecked: [], tracks: new Map(), buildLines() {} });
    vi.stubGlobal('fetch', async () => ({ json: async () => d })); try { await f.load(); } finally { vi.unstubAllGlobals(); }
    let n = 0, bad = 0; const check = (P: Path, l: { p: Float32Array; dir: number; kerb: Float32Array | null }) => { n++; if (!same(P.p, l.p) || P.dir !== l.dir || !same(P.kerb, l.kerb)) bad++; };
    expect(Object.keys(r.rail)).toEqual(Object.keys(f.rail)); expect(Object.keys(r.bus)).toEqual(Object.keys(f.bus));
    for (const [id, x] of Object.entries<any>(f.rail)) x.lines.forEach((P: Path, i: number) => check(P, r.rail[id].lines[i])); for (const [id, x] of Object.entries<any>(f.bus)) x.forEach((P: Path, i: number) => check(P, r.bus[id][i]));
    expect(n).toBeGreaterThan(100); expect(bad).toBe(0); expect(new Set(Object.values(r.bus).flat().map((l) => l.p.buffer)).size).toBe(1);
  });
});
