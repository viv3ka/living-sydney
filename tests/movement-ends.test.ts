// Trip ends for people on foot and on wheels (workstream G, docs/ACTIVE_TRAVEL_PLAN.md): the committed manifests, the
// surveys' totals and the school days of both cities, whichever city the tests run as. The arrays themselves are not
// committed (tools/movement/ends.py rebuilds them into .geo/<id>/movement/); their totals and checks are in the manifests.
import { describe, expect, it } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { loadParameters } from '../shared/movement/parameters.ts';

const root = new URL('../', import.meta.url);
const read = (path: string) => JSON.parse(readFileSync(new URL(path, root), 'utf8'));
const CITIES = ['sydney', 'melbourne'] as const;
const NOT_OPEN = /\bNC\b|non-?commercial|\bND\b|no-?deriv/i;

type Check = { published: number; what: string; difference?: string; shareInBox?: string; note?: string };
type Arr = { file: string; grid: string; shape?: number[]; unit: string; what: string; standing: string; sources: string[]; year: number | string; licence: string; total: number; check?: Check; model?: Record<string, number> };
type Manifest = { city: string; command: string; grid: { cell: number; x0: number; n0: number; w: number; h: number }; arrays: Record<string, Arr>; sources: Record<string, { registry: string; licence: string; url?: string; file: string }> };
type Term = { year: number; term: number; first: string; last: string; days: number; closed: string[] };

const registry = (city: string) => new Set(readdirSync(new URL(`registry/${city}/`, root)).filter((f) => f.endsWith('.json') && !f.startsWith('_'))
  .flatMap((f) => (read(`registry/${city}/${f}`) as { id: string }[]).map((r) => r.id)));
const weekdays = (a: string, b: string) => { let n = 0; for (let t = Date.parse(a); t <= Date.parse(b); t += 864e5) { const d = new Date(t).getUTCDay(); if (d > 0 && d < 6) n++; } return n; };

const python = ['python3', 'python'].find((p) => spawnSync(p, ['-c', 'import numpy']).status === 0);
describe('trip ends (Python)', () => {
  it.skipIf(!python)('pass their unit tests', () => {
    const r = spawnSync(python!, ['-m', 'unittest', 'discover', '-s', 'tools/movement/tests', '-p', 'test_*.py'], { encoding: 'utf8' });
    expect(r.status, r.stderr + r.stdout).toBe(0);
  });
});

for (const city of CITIES) describe(`trip ends for ${city}`, () => {
  const m = read(`shared/movement/${city}/ends.manifest.json`) as Manifest, ids = registry(city);
  it('rebuild by one command, on the 100 m grid aligned to the bake\'s tiles', () => {
    expect(m.city).toBe(city); expect(m.command).toBe(`CITY=${city} .geo/venv/bin/python tools/movement/ends.py`);
    expect(m.grid.cell).toBe(100); expect(Math.abs(m.grid.x0 % 1000)).toBe(0); expect(Math.abs(m.grid.n0 % 1000)).toBe(0);
  });
  it('give every array its unit, standing, sources, year and licence', () => {
    expect(Object.keys(m.arrays).length).toBeGreaterThan(25);
    for (const [k, a] of Object.entries(m.arrays)) {
      expect(a.file, k).toMatch(new RegExp(`^${k}\\.(npy|npz|json)$`)); expect(a.unit, k).toBeTruthy(); expect(a.what.length, k).toBeGreaterThan(30);
      expect(a.standing, k).toMatch(/^(observed|estimated|simulated)\b/); expect(a.year, k).toBeTruthy(); expect(a.licence, k).toBeTruthy();
      expect(Number.isFinite(a.total) && a.total >= 0, k).toBe(true);
      if (a.grid === '100 m') expect(a.shape, k).toEqual([m.grid.h, m.grid.w]);
      for (const s of a.sources) expect(m.sources[s], `${k}: ${s}`).toBeDefined();
    }
  });
  it('name a record in the city\'s registry for every source, and take nothing non-commercial or without derivatives', () => {
    for (const [k, s] of Object.entries(m.sources)) { expect(ids.has(s.registry), `${k}: ${s.registry}`).toBe(true); expect(s.licence, k).not.toMatch(NOT_OPEN); }
    for (const [k, a] of Object.entries(m.arrays)) expect(a.licence, k).not.toMatch(NOT_OPEN);
  });
  it('come within 1% of the Census\'s residents in the box, and of every published total they are checked against', () => {
    const r = m.arrays.residents;
    expect(r.standing).toBe('observed'); expect(Math.abs(r.total - r.check!.published) / r.check!.published).toBeLessThan(0.01);
    expect(r.total).toBeGreaterThan(city === 'sydney' ? 4.7e6 : 4.2e6);
    const checked = Object.entries(m.arrays).filter(([, a]) => a.check?.difference !== undefined);
    expect(checked.map(([k]) => k)).toEqual(expect.arrayContaining(['residents', 'jobs', 'walk_home', 'walk_work', 'ride_home', 'ride_work']));
    for (const [k, a] of checked) expect(Math.abs(parseFloat(a.check!.difference!)), k).toBeLessThan(1);
  });
  it('say the origin and destination of walks and rides to work are a gravity model\'s, which meets both sides', () => {
    for (const k of ['od_walk_500m', 'od_ride_1000m']) {
      const a = m.arrays[k], i = a.model!;
      expect(a.standing).toBe('simulated'); expect(a.what).toMatch(/gravity model/); expect(a.what).toMatch(/TableBuilder/);
      expect(i.rowMissShare).toBeLessThan(0.01); expect(Math.abs(i.flowTotal - i.homeTotal) / i.homeTotal).toBeLessThan(1e-6);
    }
    expect(m.arrays.od_walk_500m.model!.meanKm).toBeLessThan(m.arrays.od_ride_1000m.model!.meanKm);
  });
  it('count rides only where five or more pass', () => {
    const a = m.arrays.riderlog_total;
    expect(a.what).toMatch(/fewer than five|under five|five or more/i); expect(a.standing).toBe('observed');
  });

  const T = read(`shared/movement/${city}/totals.json`);
  it('write the surveys\' totals an area to a line, with the survey\'s own stars and nothing smaller than it publishes', () => {
    expect(T.city).toBe(city); expect(T.shape).toBeTruthy();
    const text = readFileSync(new URL(`shared/movement/${city}/totals.json`, root), 'utf8');
    for (const a of T.areas) {
      expect(a.residents2021, a.name).toBeGreaterThan(0); expect(a.inBox).toBeGreaterThanOrEqual(0); expect(a.inBox).toBeLessThanOrEqual(1);
      expect(text).toContain(JSON.stringify(a.code));
    }
    const stars = [...text.matchAll(/"stars":"([^"]*)"/g)].map((x) => x[1]);
    for (const s of stars) expect(['*', '**']).toContain(s);
    if (city === 'sydney') expect(new Set(T.areas.map((a: { kind: string }) => a.kind))).toEqual(new Set(['gccsa', 'lga', 'sa3']));
    else for (const a of T.areas) for (const d of ['weekday', 'weekend']) for (const [mode, t] of Object.entries((a[d]?.trips ?? {}) as Record<string, { perPerson: number | null; n: number }>))
      expect(t.perPerson === null || t.n >= 30, `${a.name} ${d} ${mode}`).toBe(true);
  });

  const D = read(`shared/movement/${city}/school-days.json`) as { licence: string; terms: Term[] };
  it('give each term\'s student days, weekdays less the days it is closed', () => {
    expect(D.licence).toMatch(/^CC BY 4\.0/);
    const key = (t: Term) => t.year * 10 + t.term;
    expect(D.terms.map(key)).toEqual([...D.terms.map(key)].sort((a, b) => a - b));
    for (const t of D.terms) {
      expect(t.first <= t.last).toBe(true); expect(t.first.startsWith(String(t.year))).toBe(true);
      for (const c of t.closed) { expect(c >= t.first && c <= t.last).toBe(true); expect(weekdays(c, c)).toBe(1); }
      expect(t.days).toBe(weekdays(t.first, t.last) - t.closed.length);
    }
    const first = D.terms.find((t) => t.year === 2026 && t.term === 1)!;
    if (city === 'sydney') expect(first).toMatchObject({ first: '2026-02-02', last: '2026-04-02', days: 44 });
    else expect(first).toMatchObject({ first: '2026-01-28', last: '2026-04-02' });
  });
});

describe('the decays G fitted', async () => {
  const P = await loadParameters(), T = read('shared/movement/melbourne/totals.json');
  it('are the fits in Melbourne\'s totals, inside their own intervals', () => {
    for (const k of ['school', 'visitors'] as const) {
      const fit = T.decays[k], p = P.reach.walkDecay[k];
      expect(p.value).toBe(Math.round(fit.beta * 100) / 100); expect(fit.ci95[0]).toBeLessThan(fit.beta); expect(fit.ci95[1]).toBeGreaterThan(fit.beta);
      expect(p.src).toMatch(new RegExp(`${fit.n} walking trips`));
    }
  });
});
