import { readFileSync, existsSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { readView, spent, viewUrl } from '../web/src/ui/share.ts';
import { ERA_BASE, ERA_SITES, ERA_SPANS, ERA_VERT } from '../web/src/engine/era.ts';

const cam = { x: 0, z: 0, dist: 400, az: 0, tilt: 30 }, read = (c: string) => JSON.parse(readFileSync(new URL(`../shared/history/${c}.json`, import.meta.url), 'utf8'));
describe('the years', () => {
  it('a building whose tile has no years yet is not taken for a plan', () => { expect(ERA_VERT).toContain('if(er.w>.5&&er.w<1.5) vPale=-1.;'); });     // the last byte of an attribute that is absent reads 255
  it('a shared link keeps the year, and the landmark it is of', () => {
    const q = (v: object) => readView(new URL(viewUrl('https://x.test/', { cam, ...v })).search)!;
    expect(q({ year: 1900 })).toMatchObject({ year: 1900 }); expect(q({ year: 1900 }).landmark).toBeUndefined();
    expect(q({ year: 1896, landmark: 'Flinders Street Station' })).toMatchObject({ year: 1896, landmark: 'Flinders Street Station' });
    expect(q({ landmark: 'Flinders Street Station' }).landmark).toBeUndefined(); expect(readView('?share=1&year=banana')!.year).toBeUndefined();
    expect(spent('?share=1&year=1900&landmark=a&perf=x')).toBe('?perf=x');
  });
  it.each(['sydney', 'melbourne'])('%s: every year fits its byte, and each history runs forward', (c) => {
    const h = read(c), ok = (y: number) => y > ERA_BASE && y <= ERA_BASE + 255; expect(ok(h.from)).toBe(true);
    for (const [n, y] of Object.entries<number>(h.landmarks)) expect(ok(y), n).toBe(true);
    for (const b of h.bridges) expect(h.landmarks[b], b).toBeTypeOf('number'); expect(h.bridges.length).toBeLessThanOrEqual(ERA_SPANS);
    expect(ok(h.tall.year)).toBe(true); expect(h.tall.over).toBeGreaterThan(40); for (const [n, k] of Object.entries<number[]>(h.known ?? {})) expect(ok(k[2]), n).toBe(true);
    const sites = h.sites ?? []; expect(sites.length).toBeLessThanOrEqual(ERA_SITES);
    for (const s of sites) { if (s.names) expect(new Set(s.names).size, s.name).toBe(s.names.length); expect(s.before, `${s.name}: words for the years before its first stage`).toBeTypeOf('string'); const ys = s.stages.map((x: [number]) => x[0]); expect(ys).toEqual([...new Set<number>(ys)].sort((a, b) => a - b)); expect(s.from).toBeLessThanOrEqual(ys[0]); expect(existsSync(new URL(`../tools/years/${s.model}.py`, import.meta.url)), s.model).toBe(true); }
  });
});
