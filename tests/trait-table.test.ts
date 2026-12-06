import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { ROOT } from '../server/src/core/load.ts';

/** The trait table (shared/nature/trees.json) held to the tree contract in docs/NATURAL_WORLD_PLAN.md. */

type Season = { months: number[]; colour: string; show?: string; cities?: { sydney: number[]; melbourne: number[] } };
type Row = {
  key: string; rank: 'species' | 'genus'; name: string; common: string | null; form: string | null; evergreen: boolean | null;
  bare: number[]; semi?: { months: number[]; cities?: { sydney: number[]; melbourne: number[] } };
  flower: Season | null; autumn: Season | null; height: number | null; bark: string | null; foliage: string | null;
  src: Record<string, string>;
};
const T = JSON.parse(readFileSync(`${ROOT}shared/nature/trees.json`, 'utf8')) as { forms: string[]; barks: string[]; rows: Row[] };
const RULES = JSON.parse(readFileSync(`${ROOT}tools/nature/trees/rules.json`, 'utf8')) as {
  form_verdicts: { rows: Record<string, { form: string }> };
};

const FORMS = ['round', 'oval', 'columnar', 'conical', 'tiered', 'spreading', 'vase', 'weeping', 'open', 'palm', 'shrub'];
const BARKS = ['smooth-white', 'smooth-grey', 'smooth-salmon', 'mottled', 'fibrous', 'stringy', 'ironbark', 'papery',
  'furrowed-grey', 'furrowed-brown', 'rough-dark', 'ringed'];
/** Sources the table may not draw on: non-commercial, unlicensed or all rights reserved. (The City of Sydney's ShareAlike
 *  species list may be used since 6 December 2026, each cell that rests on it naming it and its licence.) */
const FORBIDDEN = [/selectree/i, /plantnet/i, /which plant where/i, /\bGIFT\b/, /global inventory of floras/i,
  /vicflora'?s? images?/i, /vicflora\.rbg\.vic\.gov\.au\/.*\.(jpe?g|png)/i];
const CELLS = ['common', 'form', 'evergreen', 'bare', 'semi', 'flower', 'autumn', 'height', 'bark', 'foliage'] as const;
const filled = (v: unknown) => v !== null && v !== undefined && !(Array.isArray(v) && v.length === 0);
const months = (ms: unknown) => Array.isArray(ms) && ms.length > 0 && ms.every((m) => Number.isInteger(m) && m >= 1 && m <= 12)
  && new Set(ms).size === ms.length;

describe('the tree trait table', () => {
  it('lists the contract’s forms and barks', () => {
    expect(T.forms).toEqual(FORMS);
    expect(T.barks).toEqual(BARKS);
  });
  it('has a row for each of the 153 species and unique keys', () => {
    expect(T.rows.filter((r) => r.rank === 'species')).toHaveLength(153);
    expect(new Set(T.rows.map((r) => r.key)).size).toBe(T.rows.length);
  });
  it('has a row for every taxon and every genus with 2,000 trees in Melbourne’s ten council inventories', () => {
    const keys = new Set(T.rows.map((r) => r.key));
    const lines = readFileSync(`${ROOT}docs/natural-world/melbourne-tree-taxa.csv`, 'utf8').trim().split('\n').slice(1);
    const genus = new Map<string, number>();
    for (const l of lines) {
      const f = l.split(',');   // name,common,genus,rank,key,trees,councils: read from the end, where no field holds a comma
      const [g, key, trees] = [f[f.length - 5], f[f.length - 3], Number(f[f.length - 2])];
      genus.set(g, (genus.get(g) ?? 0) + trees);
      if (trees >= 2000) expect(keys.has(key), key).toBe(true);
    }
    for (const [g, n] of genus) if (n >= 2000) expect(keys.has(g.toLowerCase()), g).toBe(true);
  });
  it('has a row for every taxon of Sydney’s bush weighted over 2,000 ha, and every genus there carrying 1,000 ha', () => {
    const keys = new Set(T.rows.map((r) => r.key));
    const lines = readFileSync(`${ROOT}docs/natural-world/sydney-bush-taxa.csv`, 'utf8').trim().split('\n').slice(1);
    const genus = new Map<string, number>();
    for (const l of lines) {
      const name = l.split(',')[0];   // name,common,ha,communities,trait,key: neither name nor common holds a comma
      const ha = Number(l.split(',')[2]);
      const g = name.split(' ')[0];
      genus.set(g, (genus.get(g) ?? 0) + ha);
      const key = name.toLowerCase().replace('×', 'x').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
      if (ha >= 2000) expect(keys.has(key), key).toBe(true);
    }
    for (const [g, ha] of genus) if (ha >= 1000) expect(keys.has(g.toLowerCase()), g).toBe(true);
  });
  it('has a row for every City of Sydney taxon with 60 trees', () => {
    const keys = new Set(T.rows.map((r) => r.key));
    const lines = readFileSync(`${ROOT}docs/natural-world/sydney-tree-taxa.csv`, 'utf8').trim().split('\n').slice(1);
    for (const l of lines) {
      const f = l.split(',');   // name,common,genus,rank,key,trees,councils: read from the end, where no field holds a comma
      const [key, trees] = [f[f.length - 3], Number(f[f.length - 2])];
      if (trees >= 60) expect(keys.has(key), key).toBe(true);
    }
  });
  it('decides a genus row by what is planted only with the share rules.json asks, named in its src', () => {
    const SHARE = JSON.parse(readFileSync(`${ROOT}tools/nature/trees/rules.json`, 'utf8')).thresholds.planted_share as number;
    for (const r of T.rows.filter((x) => x.rank === 'genus' && /by what is planted/.test(x.src.evergreen ?? ''))) {
      const m = /^(Deciduous|Evergreen|Semi-deciduous) by what is planted: ([\d.]+)%/.exec(r.src.evergreen);
      expect(m, r.key).not.toBeNull();
      if (m![1] === 'Semi-deciduous') {
        expect(r.evergreen, r.key).toBeNull();
        expect(r.semi, r.key).toBeDefined();
      } else {
        expect(r.evergreen, r.key).toBe(m![1] === 'Evergreen');
        expect(r.semi, r.key).toBeUndefined();
      }
      expect(Number(m![2]) / 100, r.key).toBeGreaterThanOrEqual(SHARE);
    }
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
  it('gives the Illawarra flame tree its red, measured from photographs since no text gives it', () => {
    const r = T.rows.find((x) => x.key === 'brachychiton-acerifolius')!;
    expect(r.flower).not.toBeNull();
    const [R, G, B] = [1, 3, 5].map((i) => parseInt(r.flower!.colour.slice(i, i + 2), 16));
    expect(R > 1.5 * G && R > 1.5 * B).toBe(true);
    expect(r.src.flower).toMatch(/measured from photographs/);
  });
  it('reads a flora’s range of flowering months whole, abbreviated months and all', () => {
    const M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    let n = 0;
    for (const r of T.rows) {
      const m = /^Months [^:]*: VicFlora, [^']*'Flowers (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.?–(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'/
        .exec(r.src.flower ?? '');
      if (!m || !r.flower) continue;
      const want: number[] = [];
      for (let i = M.indexOf(m[1]) + 1; ; i = (i % 12) + 1) { want.push(i); if (i === M.indexOf(m[2]) + 1) break; }
      expect([...r.flower.months].sort((a, b) => a - b), r.key).toEqual(want.sort((a, b) => a - b));
      n++;
    }
    expect(n).toBeGreaterThan(5);
  });
  it('gives semi months only to a row that is neither evergreen nor bare, with its src', () => {
    const semi = T.rows.filter((r) => 'semi' in r);
    for (const r of semi) {
      expect(r.semi, r.key).toBeTruthy();
      expect(Object.keys(r.semi!).filter((k) => k !== 'cities'), r.key).toEqual(['months']);
      expect(months(r.semi!.months), `${r.key}.semi`).toBe(true);
      if (r.semi!.cities) expect(months(r.semi!.cities.sydney) && months(r.semi!.cities.melbourne), r.key).toBe(true);
      expect(r.evergreen, r.key).toBeNull();
      expect(r.bare, r.key).toEqual([]);
      expect(typeof r.src.semi === 'string' && r.src.semi.length > 20, `${r.key}.semi`).toBe(true);
    }
    for (const r of T.rows) if (!('semi' in r)) expect(r.src.semi, `${r.key}: a src for a semi it does not have`).toBeUndefined();
    // the Chinese elm, both floras' species pages; and the elms as planted, a third bare and two thirds thinning
    for (const k of ['ulmus-parvifolia', 'ulmus']) expect(semi.map((r) => r.key), k).toContain(k);
  });
  it('gives autumn colour only to a deciduous or semi-deciduous row', () => {
    for (const r of T.rows) if (r.autumn) expect(r.evergreen === false || r.semi !== undefined, r.key).toBe(true);
  });
  it('gives colours as hex and heights in metres', () => {
    for (const r of T.rows) {
      if (r.foliage !== null) expect(r.foliage, r.key).toMatch(/^#[0-9a-f]{6}$/);
      if (r.height !== null) expect(r.height > 0 && r.height < 100, r.key).toBe(true);
    }
  });
  it('measures foliage from at least three CC0, CC BY or CC BY-SA photographs, or reads it from a flora’s words or a genus’s species', () => {
    for (const r of T.rows) {
      if (r.foliage === null) continue;
      const s = r.src.foliage as string;
      if (s.startsWith('Measured')) {
        const photos = s.match(/Wikimedia Commons '[^']+' \((CC0|Public domain|CC BY(-SA)? \d\.\d)[ ,)]/g) ?? [];
        expect(photos.length >= 3, `${r.key}.foliage: ${photos.length} photographs`).toBe(true);
        expect(s, `${r.key}.foliage`).not.toMatch(/CC BY-NC|CC BY-ND|CC BY-SA-NC|-NC-|-ND\b/);
      } else if (r.rank === 'genus') expect(s, `${r.key}.foliage`).toMatch(/^The weighted middle, in CIELAB .*, of its \d+ species rows/);
      else expect(s, `${r.key}.foliage`).toMatch(/^'[^']+' → #[0-9a-f]{6}.*rules\.json foliage_photo\.palette, the (sclerophyll|other) palette/);
    }
  });
  it('names a source for every cell that is filled', () => {
    for (const r of T.rows) {
      expect(r.src.name, `${r.key}.name`).toBeTruthy();
      for (const c of CELLS) if (filled(r[c])) expect(typeof r.src[c] === 'string' && r.src[c].length > 20, `${r.key}.${c}`).toBe(true);
    }
  });
  it('takes from the City of Sydney’s species list only form and evergreen, where the floras leave them open, naming its licence', () => {
    const LIST = /City of Sydney Tree Species List/;
    let forms = 0, ev = 0;
    for (const r of T.rows) {
      for (const [c, s] of Object.entries(r.src)) {
        if (!LIST.test(s)) continue;
        expect(s, `${r.key}.${c}`).toMatch(/City of Sydney Tree Species List \(City of Sydney, CC BY-SA 4\.0\)/);
        expect(['form', 'evergreen', 'bare', 'semi', 'autumn'], `${r.key}.${c}`).toContain(c);
      }
      if (r.rank !== 'species') continue;
      // a form from the list is the contract's word for its F_Shape, and only where no flora passage or gum rule gave one
      if (/^\w+: the list's F_Shape '/.test(r.src.form ?? '')) {
        forms += 1;
        expect(FORMS, r.key).toContain(r.form);
        expect(r.src.form, r.key).not.toMatch(/Flora of Australia|VicFlora|form_by_genus/);
        // a conifer's cone, tier or column only for a conifer: the list's narrow shapes make a broadleaf oval
        if (['conical', 'tiered', 'columnar'].includes(r.form as string)) {
          expect(r.src.form, r.key).toMatch(/for a conifer \((Araucariaceae|Cupressaceae|Pinaceae|Podocarpaceae)\)/);
        }
      }
      // the list votes on evergreen only beside another source, with the weight of one
      if (LIST.test(r.src.evergreen ?? '')) {
        ev += 1;
        expect(r.evergreen, r.key).not.toBeNull();
        expect(r.src.evergreen, r.key).toMatch(/^(Evergreen|Deciduous) \(weight \d to \d\)/);
        if (r.evergreen === false) expect(r.src.evergreen, r.key).toMatch(/Dormancy 'Deciduous Winter'/);
        if (r.evergreen === true) expect(r.src.evergreen, r.key).toMatch(/Dormancy 'Evergreen'/);
      }
    }
    expect(forms).toBeGreaterThan(50);
    expect(ev).toBeGreaterThan(5);
    // the London plane takes the list's 'Rounded'; the river red gum keeps the rule for gums, whatever the list says
    expect(T.rows.find((r) => r.key === 'platanus-x-hispanica')?.form).toBe('round');
    // the Illawarra flame tree's 'Pyramidal' and the Christmas bush's 'Conical/Columnar/Upright' are broadleaves' upright crowns
    expect(T.rows.find((r) => r.key === 'brachychiton-acerifolius')?.form).toBe('oval');
    expect(T.rows.find((r) => r.key === 'ceratopetalum-gummiferum')?.form).toBe('oval');
    expect(T.rows.find((r) => r.key === 'eucalyptus-camaldulensis')?.src.form).not.toMatch(/Tree Species List/);
  });
  it('sets a form by her verdict only for the rows rules.json form_verdicts names, and moves no genus row with it', () => {
    const verdicts = Object.keys(RULES.form_verdicts.rows);
    expect(verdicts).toEqual(['ficus-microcarpa']);
    for (const r of T.rows) {
      const v = /^\w+: Viveka's verdict on the drawn trees \(rules\.json form_verdicts\), \d+ \w+ \d{4}, on .+ What the sources give, set aside: /;
      if (verdicts.includes(r.key)) {
        expect(r.form, r.key).toBe(RULES.form_verdicts.rows[r.key].form);
        expect(r.src.form, r.key).toMatch(v);
      } else expect(r.src.form ?? '', r.key).not.toMatch(v);
    }
    // Hill's fig is oval; the figs as a genus stay spreading, as their sources give them
    expect(T.rows.find((r) => r.key === 'ficus-microcarpa')?.form).toBe('oval');
    expect(T.rows.find((r) => r.key === 'ficus' && r.rank === 'genus')?.form).toBe('spreading');
  });
  it('draws on no forbidden source', () => {
    for (const r of T.rows) for (const [c, s] of Object.entries(r.src)) for (const f of FORBIDDEN) expect(s, `${r.key}.${c}`).not.toMatch(f);
  });
});
