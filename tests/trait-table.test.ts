import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { ROOT } from '../server/src/core/load.ts';

/** The trait table (shared/nature/trees.json) held to the tree contract in docs/NATURAL_WORLD_PLAN.md. */

type Season = { months: number[]; colour: string; show?: string; cities?: { sydney: number[]; melbourne: number[] } };
type Row = {
  key: string; rank: 'species' | 'genus'; name: string; common: string | null; form: string | null; evergreen: boolean | null;
  bare: number[]; flower: Season | null; autumn: Season | null; height: number | null; bark: string | null; foliage: string | null;
  src: Record<string, string>;
};
const T = JSON.parse(readFileSync(`${ROOT}shared/nature/trees.json`, 'utf8')) as { forms: string[]; barks: string[]; rows: Row[] };

const FORMS = ['round', 'oval', 'columnar', 'conical', 'tiered', 'spreading', 'vase', 'weeping', 'open', 'palm', 'shrub'];
const BARKS = ['smooth-white', 'smooth-grey', 'smooth-salmon', 'mottled', 'fibrous', 'stringy', 'ironbark', 'papery',
  'furrowed-grey', 'furrowed-brown', 'rough-dark', 'ringed'];
/** Sources the table may not draw on: non-commercial, unlicensed or all rights reserved, and the City of Sydney's
 *  ShareAlike species list, which waits on Viveka. */
const FORBIDDEN = [/selectree/i, /plantnet/i, /which plant where/i, /\bGIFT\b/, /global inventory of floras/i, /tree species list/i,
  /vicflora'?s? images?/i, /vicflora\.rbg\.vic\.gov\.au\/.*\.(jpe?g|png)/i];
const CELLS = ['common', 'form', 'evergreen', 'bare', 'flower', 'autumn', 'height', 'bark', 'foliage'] as const;
const filled = (v: unknown) => v !== null && v !== undefined && !(Array.isArray(v) && v.length === 0);
const months = (ms: unknown) => Array.isArray(ms) && ms.length > 0 && ms.every((m) => Number.isInteger(m) && m >= 1 && m <= 12)
  && new Set(ms).size === ms.length;

describe('the tree trait table', () => {
  it('lists the contract’s forms and barks', () => {
    expect(T.forms).toEqual(FORMS);
    expect(T.barks).toEqual(BARKS);
  });
  it('has a row for each of the 78 species and unique keys', () => {
    expect(T.rows.filter((r) => r.rank === 'species')).toHaveLength(78);
    expect(new Set(T.rows.map((r) => r.key)).size).toBe(T.rows.length);
  });
  it('keys rows by the accepted name in lower-case ASCII with hyphens, the genus alone for a genus', () => {
    for (const r of T.rows) {
      expect(r.key, r.name).toMatch(/^[a-z0-9]+(-[a-z0-9]+)*$/);
      expect(['species', 'genus'], r.key).toContain(r.rank);
      if (r.rank === 'genus') expect(r.key).toBe(r.name.toLowerCase());
      else expect(r.key).toBe(r.name.toLowerCase().replace(/ × /g, ' x ').replace(/[^a-z0-9]+/g, '-'));
    }
  });
  it('has a genus row for the genus of every species row', () => {
    const genera = new Set(T.rows.filter((r) => r.rank === 'genus').map((r) => r.name));
    for (const r of T.rows.filter((x) => x.rank === 'species')) expect(genera.has(r.name.split(' ')[0]), r.name).toBe(true);
  });
  it('takes forms and barks only from the lists', () => {
    for (const r of T.rows) {
      if (r.form !== null) expect(FORMS, r.key).toContain(r.form);
      if (r.bark !== null) expect(BARKS, r.key).toContain(r.bark);
    }
  });
  it('gives months from 1 to 12, for each city too where the cities differ', () => {
    for (const r of T.rows) {
      if (r.bare.length) expect(months(r.bare), `${r.key}.bare`).toBe(true);
      for (const s of [r.flower, r.autumn]) {
        if (!s) continue;
        expect(months(s.months), r.key).toBe(true);
        expect(s.colour, r.key).toMatch(/^#[0-9a-f]{6}$/);
        if (s.cities) {
          expect(Object.keys(s.cities).sort(), r.key).toEqual(['melbourne', 'sydney']);
          expect(months(s.cities.sydney) && months(s.cities.melbourne), r.key).toBe(true);
        }
      }
    }
  });
  it('gives a deciduous row its bare months and an evergreen row none', () => {
    for (const r of T.rows) {
      if (r.evergreen === false) expect(r.bare.length, r.key).toBeGreaterThan(0);
      else expect(r.bare, r.key).toEqual([]);
    }
  });
  it('says how a flower shows only as mass or some, and only with a source', () => {
    for (const r of T.rows) {
      if (r.autumn) expect(r.autumn.show, `${r.key}.autumn`).toBeUndefined();
      const show = r.flower?.show;
      if (show === undefined) { expect(r.src.show, `${r.key}: a src for a show it does not have`).toBeUndefined(); continue; }
      expect(['mass', 'some'], r.key).toContain(show);
      expect(typeof r.src.show === 'string' && r.src.show.length > 20, `${r.key}.show`).toBe(true);
    }
  });
  it('gives autumn colour only to a deciduous row', () => {
    for (const r of T.rows) if (r.autumn) expect(r.evergreen, r.key).toBe(false);
  });
  it('gives colours as hex and heights in metres', () => {
    for (const r of T.rows) {
      if (r.foliage !== null) expect(r.foliage, r.key).toMatch(/^#[0-9a-f]{6}$/);
      if (r.height !== null) expect(r.height > 0 && r.height < 100, r.key).toBe(true);
    }
  });
  it('names a source for every cell that is filled', () => {
    for (const r of T.rows) {
      expect(r.src.name, `${r.key}.name`).toBeTruthy();
      for (const c of CELLS) if (filled(r[c])) expect(typeof r.src[c] === 'string' && r.src[c].length > 20, `${r.key}.${c}`).toBe(true);
    }
  });
  it('draws on no forbidden source', () => {
    for (const r of T.rows) for (const [c, s] of Object.entries(r.src)) for (const f of FORBIDDEN) expect(s, `${r.key}.${c}`).not.toMatch(f);
  });
});
