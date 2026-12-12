// Geowiki records on the server (server/src/geowiki/records.ts): the same ids and checks as the bake's (tools/bake/records.py,
// whose tests read the same cases), the store, and an alternative bake's files served over the base city.
import { describe, expect, it } from 'vitest';
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Bakes, Records, canonical, problems, recordId, summary } from '../server/src/geowiki/records.ts';

const FIX = join(import.meta.dirname, 'fixtures/records');
const read = (n: string) => JSON.parse(readFileSync(join(FIX, n), 'utf8'));
const CASES = read('cases.json');

describe('a geowiki record', () => {
  it('is named as the bake names it', () => {
    for (const c of CASES.canonical) expect(canonical(c.value)).toBe(c.is);
    for (const [n, id] of Object.entries(CASES.valid)) { const r = read(n); expect(problems(r, 'sydney')).toEqual([]); expect(recordId(r)).toBe(id); expect(recordId({ ...r, id, posted: 'later' })).toBe(id); }
  });
  it('is refused for what the bake refuses it for', () => {
    for (const c of CASES.invalid) expect(problems(c.record, 'sydney').some((p) => p.includes(c.because)), `${c.because}: ${problems(c.record, 'sydney')}`).toBe(true);
  });
  it('is kept once, and listed without its numbers', () => {
    const st = new Records(mkdtempSync(join(tmpdir(), 'rec-')), 'sydney'), r = read('springwood-proposal.json');
    const [kept, bad] = st.post(r, '2026-12-12T01:00:00Z'); expect(bad).toEqual([]); expect(kept!.id).toBe(CASES.valid['springwood-proposal.json']);
    expect(st.post({ ...r, posted: 'x' }, '2026-12-12T02:00:00Z')[0]!.posted).toBe('2026-12-12T01:00:00Z');
    expect(st.list().map(summary)).toEqual([{ id: kept!.id, kind: 'proposal', base: '66bff25d64', posted: '2026-12-12T01:00:00Z', junction: r.junction.name, at: r.junction.at, title: r.title, keys: 1 }]);
    expect(st.get('../../x')).toBeNull(); expect(st.post({ ...r, city: 'melbourne' })[1][0]).toMatch(/this is sydney/);
  });
});

describe('an alternative bake', () => {
  const dir = mkdtempSync(join(tmpdir(), 'bake-')), base = join(dir, 'city'), root = join(dir, 'bakes');
  mkdirSync(join(base, 'g'), { recursive: true }); mkdirSync(join(root, 'abcdef0123', 'g'), { recursive: true }); mkdirSync(join(root, '0123456789'), { recursive: true });
  writeFileSync(join(base, 'meta.json'), JSON.stringify({ v: '66bff25d64' }));
  writeFileSync(join(root, 'abcdef0123', 'manifest.json'), JSON.stringify({ bake: 'abcdef0123', base: '66bff25d64', records: [], tiles: { g: [[1, 2]] } }));
  writeFileSync(join(root, '0123456789', 'manifest.json'), JSON.stringify({ bake: '0123456789', base: 'ffffffffff', records: [], tiles: { g: [] } }));
  const b = new Bakes(root, base);
  it('serves its own files, then the base city\'s', () => {
    expect(b.where('abcdef0123', 'g/1_2.bin')).toEqual([join(root, 'abcdef0123', 'g/1_2.bin'), join(base, 'g/1_2.bin')]);
    expect(b.list().map((x) => x.bake)).toEqual(['abcdef0123']);
  });
  it('is not served over a city it was not made over, nor by a name that is not a bake\'s', () => {
    expect(b.where('0123456789', 'meta.json')).toBeNull(); expect(b.where('../city/x', 'meta.json')).toBeNull(); expect(b.where('fedcba9876', 'meta.json')).toBeNull();
  });
});
