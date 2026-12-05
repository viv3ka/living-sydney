import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../web/src/engine/codec.ts';
import { BLOSSOM, FOLIAGE_PULL, SEMI_THIN, Species, foliage, heightWords, keyOf, loadSpecies, look, monthPos, monthsOf, within, type TraitRow, type TraitTable, type TreesFile } from '../web/src/engine/species.ts';
import { season } from '../web/src/engine/sky.ts';
import { pageTable } from '../web/src/engine/trait-table.ts';
import { CITY } from '../shared/city.ts';
import * as THREE from 'three';
import { treeGeometry, treeMaterial } from '../web/src/engine/trees.ts';

// The fixture tile was written by the bake's own codec (tools/bake/test_trees.py --write) from the fixture of the tree hook
// (tools/bake/trees_fixture.py); expected.json is what the bake put in, trees.json the lists it wrote beside it.
const F = new URL('./fixtures/trees/', import.meta.url);
const bytes = gunzipSync(readFileSync(new URL('t.bin.gz', F))), tile = decodeTile(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) as ArrayBuffer);
const expected = JSON.parse(readFileSync(new URL('expected.json', F), 'utf8')) as Record<string, number[]>;
const file = JSON.parse(readFileSync(new URL('trees.json', F), 'utf8')) as TreesFile;
const table = JSON.parse(readFileSync(new URL('../shared/nature/trees.json', import.meta.url), 'utf8')) as TraitTable;
const row = (k: string) => table.rows!.find((r) => r?.key === k)!;
const at = (m: number, d: number) => monthPos(Date.UTC(2026, m - 1, d));

describe('tree tiles', () => {
  it('decode what the bake wrote: place and height, taxon, source and basis, crown', () => {
    for (const k of ['t', 'l', 'k', 'q', 'c']) expect(Array.from(tile.s[k]), k).toEqual(expected[k]);
    expect(tile.s.k).toBeInstanceOf(Uint16Array); expect(tile.s.q).toBeInstanceOf(Uint16Array); expect(tile.s.c).toBeInstanceOf(Uint8Array);
    const q = Array.from(tile.s.q as Uint16Array); expect(new Set(q.map((v) => (v >> 12) & 3))).toEqual(new Set([0, 1, 2]));
    // how each height is known, by taxon as the fixture gives it: the planes' measured, the gums' from the air, the elms' estimated
    const k = Array.from(tile.s.k as Uint16Array), by = (n: string) => new Set(q.filter((_, i) => file.taxa[k[i]]?.n === n).map((v) => (v >> 10) & 3));
    expect(by('Platanus × hispanica')).toEqual(new Set([0])); expect(by('Eucalyptus camaldulensis')).toEqual(new Set([1])); expect(by('Ulmus procera')).toEqual(new Set([2]));
  });
  it('draw each tree from its row, its genus\'s row or the city\'s mix, and tell the panel what it is', () => {
    const sp = new Species(true); sp.set(table, file);
    const kind = sp.instances(tile.s.t, tile.s.k, tile.s.q, tile.s.c), k = tile.s.k as Uint16Array, c = tile.s.c as Uint8Array, n = k.length;
    const has = new Set(table.rows!.map((r) => r?.key));
    for (let i = 0; i < n; i++) {
      const tx = file.taxa[k[i]], r = sp.rows[kind[i * 2]], own = keyOf(tx?.n ?? '');
      // its species' row, though the fixture was baked against a table that had only its genus's; else the row the bake gave
      if (tx && has.has(own)) expect(r.key, tx.n).toBe(own); else if (tx?.k) expect(r.key, tx.n).toBe(tx.k);
      else expect(kind[i * 2], tx?.n ?? 'no taxon').toBeGreaterThan(0);   // the mix, never Boston's row
      expect(kind[i * 2 + 1]).toBe(c[i] * 50);
    }
    const plane = file.taxa.findIndex((t) => t?.k === 'platanus-x-hispanica'), elm = file.taxa.findIndex((t) => t?.n === 'Ulmus procera'), box = file.taxa.findIndex((t) => t?.n === 'Eucalyptus melliodora');
    const obs = (src: number) => src | (2 << 12), est = (src: number) => src | (1 << 12);
    expect(sp.describe(plane, obs(1), 21, 15)).toMatchObject({ title: 'London plane', sci: 'Platanus × hispanica', basis: 'observed', detail: 'From Fixture Council’s tree inventory, as of 2026.', height: 21, crown: 15 });
    expect(sp.describe(elm, obs(1), 22, 0).title).toBe('English elm');   // named, though the table has no row for it
    expect(sp.describe(0, obs(1), 9, 0)).toMatchObject({ title: 'Tree', detail: 'Listed in Fixture Council’s tree inventory, as of 2026, which does not give its species.' });
    expect(sp.describe(box, est(2), 17, 0)).toMatchObject({ title: 'Yellow box', basis: 'estimated', detail: 'Probably a yellow box, estimated from the fixture vegetation map; not surveyed.' });
    const rep = sp.describe(0, 3 << 14, 11, 0); expect(rep).toMatchObject({ title: 'Tree', basis: 'representative', source: null, height: null }); expect(rep.detail).toMatch(/not a surveyed tree/);
    // the height line: the council's measurement as it is, another survey's as from the air, an estimate never as a measurement
    const gum = file.taxa.findIndex((t) => t?.n === 'Eucalyptus camaldulensis');
    expect(heightWords(sp.describe(plane, obs(1), 21, 15))).toBe('about 21 m');
    expect(heightWords(sp.describe(gum, obs(1) | (1 << 10), 24, 16))).toBe('about 24 m, measured from the air');
    expect(heightWords(sp.describe(elm, obs(1) | (2 << 10), 22, 0))).toBe('not measured; drawn at about 22 m');
    expect(heightWords(sp.describe(box, est(2) | (2 << 10), 17, 0))).toBe('not measured; drawn at about 17 m');
    expect(heightWords(rep)).toBeNull(); expect(heightWords(sp.describe(0, 3 << 14 | (2 << 10), 11, 0))).toBeNull();
    expect(sp.describe(plane, obs(1), 21, 15).heightBy, 'a tile baked before hsrc: the source\'s own').toBe('source');
  });
  it('draw a city baked before trees had kinds as it always was, and a city without a season as Boston\'s trees', () => {
    const t = Int16Array.from(expected.t), sp = new Species(true); sp.set(table, null);
    expect(Array.from(sp.instances(t)).every((v) => v === 0), 'a tile with no q: every tree row 0').toBe(true);
    const boston = new Species(false); boston.set(table, file); expect(Array.from(boston.instances(t, tile.s.k, tile.s.q)).every((v) => v === 0)).toBe(true);
  });
  it.runIf(!!CITY.season)('draw a tree no row names from the mix for where it stands, the same at every load', () => {
    const t = Int16Array.from(expected.t), n = t.length / 4, q = Uint16Array.from({ length: n }, (_, i) => ((i % 3) + 1) << 14), sp = new Species(true); sp.set(table, null);
    const kind = sp.instances(t, undefined, q), mix = CITY.season!.mix, rows = new Set<number>();
    const allowed = (s: 'bush' | 'park' | 'street') => new Set(Object.keys(mix[s] ?? mix.any).map((k) => sp.find(k) || 1));
    for (let i = 0; i < n; i++) { const s = (['bush', 'park', 'street'] as const)[i % 3]; expect(allowed(s).has(kind[i * 2]), s).toBe(true); rows.add(kind[i * 2]); }
    expect(rows.size).toBeGreaterThan(1);
    expect(Array.from(sp.instances(t, undefined, q))).toEqual(Array.from(kind));
  });
  // decided 5 December 2026: one council's planes and jacarandas are not lent to the whole region (shared/cities/sydney.json)
  it.runIf(CITY.id === 'sydney')('draws Sydney\'s unsurveyed street and park trees in leaf all year and never a mass of blossom', () => {
    const mix = CITY.season!.mix;
    for (const s of ['any', 'park'] as const) for (const k of Object.keys(mix[s] ?? {})) {
      const r = row(k); expect(r, k).toBeTruthy(); expect(r.evergreen, k).toBe(true);
      for (let m = 1; m <= 12; m++) { const l = look(r, at(m, 15), 'sydney'); expect(l.leaf, `${k} in month ${m}`).toBe(1); expect(l.mass, `${k} in month ${m}`).toBe(false); }
    }
  });
});

// The hooks' fixture tile (tools/bake/test_trees.py --write): a council's planes, crowns found from the air (those under the
// bake's mask dropped, those within 3 m of a plane replaced by it) and the bake's own, some taking a species from a pool
// of a vegetation map's community.
const HF = new URL('./fixtures/trees-hooks/', import.meta.url);
const hbytes = gunzipSync(readFileSync(new URL('t.bin.gz', HF))), htile = decodeTile(hbytes.buffer.slice(hbytes.byteOffset, hbytes.byteOffset + hbytes.byteLength) as ArrayBuffer);
const hexp = JSON.parse(readFileSync(new URL('expected.json', HF), 'utf8')) as Record<string, number[]>;
const hfile = JSON.parse(readFileSync(new URL('trees.json', HF), 'utf8')) as TreesFile;

describe('trees found from the air, and species a vegetation map suggests', () => {
  it('decode what the bake wrote, and say each kind of source in trees.json', () => {
    for (const k of ['t', 'k', 'q', 'c']) expect(Array.from(htile.s[k]), k).toEqual(hexp[k]);
    expect(hfile.sources.map((s) => s?.kind ?? null)).toEqual([null, null, 'aerial', 'map', 'map']);
    const q = Array.from(htile.s.q as Uint16Array), k = Array.from(htile.s.k as Uint16Array), src = (v: number) => v & 1023;
    for (let i = 0; i < q.length; i++) {
      const s = hfile.sources[src(q[i])];
      if (s?.kind === 'aerial') { expect(k[i]).toBe(0); expect((q[i] >> 12) & 3).toBe(2); expect((q[i] >> 10) & 3).toBe(0); }
      if (s?.kind === 'map') { expect(k[i]).toBeGreaterThan(0); expect((q[i] >> 12) & 3).toBe(1); expect((q[i] >> 10) & 3).toBe(2); }
    }
  });
  it('draw a tree from the air from the city\'s mix at its own height and crown, and one from a pool from its species\' row', () => {
    const sp = new Species(true); sp.set(table, hfile);
    const kind = sp.instances(htile.s.t, htile.s.k, htile.s.q, htile.s.c), k = htile.s.k as Uint16Array, q = htile.s.q as Uint16Array, c = htile.s.c as Uint8Array;
    let air = 0, pool = 0;
    for (let i = 0; i < k.length; i++) {
      const s = hfile.sources[q[i] & 1023];
      if (s?.kind === 'aerial') { air++; expect(kind[i * 2]).toBeGreaterThan(1); expect(kind[i * 2 + 1]).toBe(c[i] * 50); expect(c[i]).toBeGreaterThan(0); }
      if (s?.kind === 'map') { pool++; const t = hfile.taxa[k[i]]!, r = sp.rows[kind[i * 2]]; if (t.k || table.rows!.some((x) => x?.key === keyOf(t.n))) expect(r.key.split('-')[0], t.n).toBe(keyOf(t.n).split('-')[0]); }
    }
    expect(air).toBeGreaterThan(100); expect(pool).toBeGreaterThan(100);
  });
  it('tell the panel how each is known: mapped from the air, or probably a species of the community a map puts there', () => {
    const sp = new Species(true); sp.set(table, hfile);
    const aerial = (s = 2) => s | (2 << 12) | (2 << 14), est = (s: number) => s | (2 << 10) | (1 << 12) | (1 << 14);
    const a = sp.describe(0, aerial(), 11.4, 7);
    expect(a).toMatchObject({ title: 'Tree', sci: null, basis: 'observed', source: 'fixture aerial survey', height: 11.4, crown: 7, heightBy: 'survey' });
    expect(a.detail).toBe('Mapped from the air in 2018. Its species is not recorded, so it is drawn as one of the city’s common trees.');
    expect(heightWords(a)).toBe('about 11 m, measured from the air');
    const pep = hfile.taxa.findIndex((t) => t?.n === 'Eucalyptus piperita'), p = sp.describe(pep, est(3), 14, 0);
    expect(p).toMatchObject({ title: 'Sydney peppermint', sci: 'Eucalyptus piperita', basis: 'estimated', source: 'fixture vegetation map', height: null, crown: null });
    expect(p.detail).toBe('Probably a Sydney peppermint, estimated from the fixture vegetation map (Fixture Sandstone Gully Forest); not surveyed.');
    expect(heightWords(p)).toBeNull();
    // the contract's own sentence, from a source as F names it
    const f: TreesFile = { sources: [null, { id: 'nsw-svtm-extant-pct', name: 'State Vegetation Type Map', asof: '2025', licence: 'CC BY 4.0', kind: 'map', community: 'Sydney Coastal Sandstone Gully Forest' }], taxa: [null, { n: 'Eucalyptus piperita', c: 'Sydney peppermint' }] };
    const fs = new Species(true); fs.set(table, f);
    expect(fs.describe(1, est(1), 14, 9).detail).toBe('Probably a Sydney peppermint, estimated from the State Vegetation Type Map (Sydney Coastal Sandstone Gully Forest); not surveyed.');
    expect(fs.describe(1, est(1), 14, 9)).toMatchObject({ height: null, crown: null });
    // an inventory's estimated tree, with no kind, says what it did before, height and all
    const box = sp.describe(pep, est(1) & ~(2 << 10), 17, 0); expect(box.detail).toBe('Probably a Sydney peppermint, estimated from Fixture Council; not surveyed.'); expect(box.height).toBe(17);
    // a council's tree and an unnamed one, beside the survey, read as before
    const plane = hfile.taxa.findIndex((t) => t?.n === 'Platanus × hispanica');
    expect(sp.describe(plane, 1 | (2 << 12), 21, 15).detail).toBe('From Fixture Council’s tree inventory, as of 2026.');
    expect(sp.describe(0, 1 | (2 << 12), 9, 0).detail).toBe('Listed in Fixture Council’s tree inventory, as of 2026, which does not give its species.');
  });
});

describe('seasons of each tree', () => {
  it('reads months tolerantly', () => {
    expect(monthsOf([6, 7, 8])).toEqual([6, 7, 8]); expect(monthsOf(null)).toEqual([]); expect(monthsOf({ months: [10], cities: { melbourne: [11, 12] } }, 'melbourne')).toEqual([11, 12]);
    expect(monthsOf({ months: [10], cities: { melbourne: [11, 12] } }, 'sydney')).toEqual([10]); expect(within([7], at(7, 16))).toBeGreaterThan(0.95); expect(within([7], at(9, 16))).toBe(0); expect(within([12, 1], at(1, 1))).toBe(1);
  });
  for (const city of ['sydney', 'melbourne']) it(`keeps ${city}'s gums in leaf in July, its planes bare, and its jacarandas purple in November`, () => {
    const july = at(7, 15), nov = at(11, 15);
    expect(look(row('eucalyptus'), july, city).leaf).toBe(1); expect(look(row('ficus'), july, city).leaf).toBe(1);
    expect(look(row('platanus-x-hispanica'), july, city).leaf).toBe(0); expect(look(row('platanus-x-hispanica'), at(1, 15), city).leaf).toBe(1);
    expect(look(row('platanus-x-hispanica'), at(5, 25), city).turn).toBeGreaterThan(0.8);   // the table has Sydney's planes turning in May and June, Melbourne's from April
    const j = look(row('jacaranda-mimosifolia'), nov, city); expect(j.bloom).toBe(1); expect(j.flower[2]).toBeGreaterThan(j.flower[1] * 2);   // blue over green: purple
    expect(look(row('jacaranda-mimosifolia'), july, city).bloom).toBe(0);
  });
  it('colours a whole crown with blossom only where the table calls it a mass', () => {
    const gum = row('eucalyptus-camaldulensis'), g = look(gum, at(12, 15), 'melbourne'); expect(g.bloom).toBe(1); expect(g.mass).toBe(false);   // white, at full bloom
    const j = row('jacaranda-mimosifolia'), jac: TraitRow = { ...j, flower: { ...j.flower, show: 'mass' } };
    expect(look(jac, at(11, 15)).mass).toBe(true); expect(look({ ...j, flower: { ...j.flower, show: 'some' } }, at(11, 15)).mass).toBe(false);
    expect(BLOSSOM.some.far, 'a tree in flower from afar: a tint, never another colour').toBeLessThanOrEqual(0.1); expect(BLOSSOM.mass.far).toBeGreaterThan(0.8);
    const sp = new Species(true); sp.set({ rows: [gum, jac] }, null); const d = sp.tex.image.data as Float32Array;
    expect([d[(2 * 5 + 3) * 4 + 3], d[(3 * 5 + 3) * 4 + 3]], 'the texture says which rows are a mass').toEqual([0, 1]);
  });
  it('tints a tree in flower from afar a tenth of the way as the eye sees it, and thins its dots to that light as they blur', () => {
    const fs = treeMaterial.fragmentShader, lin = (h: string) => [16, 8, 0].map((s) => Math.pow(((parseInt(h.slice(1), 16) >> s) & 255) / 255, 2.2));
    expect(fs, 'a mass (a jacaranda, a flame tree) is drawn as it was').toContain('on=step(h21(floor(vLp.xy*13.+vLp.z*7.)+vR*53.),nr);\n      g=mix(g,vFlower.rgb,mix(on*.92,fr,smoothstep(.04,.2,px)));');
    // any other: a dot is a ball of radius √.14 in each lit cell, mixed .92 to the flower's colour; on the crown's faces it
    // covers the share of its cell the ball fills, so the dots' light is BLOSSOM.dot of the flower's for each unit of p
    expect(fs).toContain('step(dot(cf,cf),.14)'); expect(fs).toContain('mix(g,vFlower.rgb,on*.92)');
    expect((4 / 3) * Math.PI * 0.14 ** 1.5 * 0.92).toBeCloseTo(BLOSSOM.dot, 2);
    const near = BLOSSOM.some.near * 3 * BLOSSOM.dot;   // the dots' light up close at full bloom: about a tenth of the flower's
    expect(near).toBeGreaterThan(0.08); expect(near).toBeLessThan(0.12);
    // the tint from afar, a tenth of the way in display values, and k, the share of the flower's light it adds, as trees.ts has
    // them: for a cream flower over a crown's green, a tenth as seen is 3 to 7% of the light, not 10%
    const ks: number[] = [];
    for (const r of table.rows!) {
      if (!r?.flower?.colour || r.flower.show === 'mass') continue;
      const g = foliage(r.foliage), f = lin(r.flower.colour), d = f.map((x, i) => x - g[i]);
      const far = g.map((x, i) => Math.pow(x ** (1 / 2.2) + (f[i] ** (1 / 2.2) - x ** (1 / 2.2)) * BLOSSOM.some.far, 2.2));
      const k = Math.max(0, far.reduce((s, x, i) => s + (x - g[i]) * d[i], 0) / Math.max(d.reduce((s, x) => s + x * x, 0), 1e-6));
      ks.push(k); if (r.flower.colour.toLowerCase() === '#f4f1e8') { expect(k, r.key).toBeGreaterThan(0.025); expect(k, r.key).toBeLessThan(0.07); }
    }
    expect(ks.length).toBeGreaterThan(30);
    // and the dots up close carry at least that light (the shader holds k to it in any case), so as they thin toward a pixel and
    // the tint takes over, the crown never reads paler in the middle distance than from afar
    expect(ks.filter((k) => k > near)).toEqual([]);
  });
  it('thins a semi-deciduous crown in its months without baring it, after its autumn turn', () => {
    // a row of our own, in the shape S proposed for the Chinese elm, until the table has such rows
    const semi: TraitRow = { key: 'test-semi', form: 'spreading', evergreen: null, bare: [], semi: { months: [6, 7, 8] }, autumn: { months: [4, 5, 6], colour: '#d8b13a' }, foliage: '#4b6b2f' };
    expect(SEMI_THIN).toBeGreaterThan(0.2); expect(SEMI_THIN).toBeLessThan(0.8);
    for (const city of ['sydney', 'melbourne']) {
      const july = look(semi, at(7, 15), city); expect(july.leaf).toBeCloseTo(1 - SEMI_THIN, 5); expect(july.semi).toBe(true);
      expect(july.turn, 'the leaves left keep their green').toBeLessThan(0.05);
      expect(look(semi, at(5, 15), city).turn).toBeCloseTo(0.9, 5); expect(look(semi, at(5, 15), city).leaf).toBe(1);   // turned, not yet thinned
      expect(look(semi, at(1, 15), city).leaf).toBe(1);
      expect(look({ ...semi, semi: [6, 7, 8] }, at(7, 15), city).leaf, 'a plain list reads too').toBeCloseTo(1 - SEMI_THIN, 5);
    }
    // its new leaves in September: a flush, smaller than a deciduous tree's whole new crown
    const flush = (r: TraitRow) => Math.abs(look(r, at(9, 15), 'melbourne').col[1] - look(r, at(1, 15), 'melbourne').col[1]);
    expect(flush(semi)).toBeGreaterThan(0); expect(flush(semi)).toBeLessThan(flush({ ...semi, semi: null, bare: [6, 7, 8], evergreen: false }));
    // months by city, as the other month cells give them
    const by: TraitRow = { ...semi, semi: { months: [6, 7, 8], cities: { sydney: [7] } } };
    expect(look(by, at(6, 15), 'sydney').leaf).toBe(1); expect(look(by, at(6, 15), 'melbourne').leaf).toBeCloseTo(1 - SEMI_THIN, 1);
    // a row with bare months follows them; an evergreen row keeps its leaves; no autumn colour, a faint dull turn
    const both = look({ ...semi, evergreen: false, bare: [6, 7, 8], semi: { months: [5, 6, 7, 8, 9] } }, at(7, 15), 'melbourne');
    expect(both.leaf).toBe(0); expect(both.semi).toBe(false); expect(look({ ...semi, bare: [6, 7, 8], semi: [5, 6, 7, 8, 9] }, at(5, 15), 'melbourne').leaf).toBe(1);
    expect(look({ ...semi, evergreen: true }, at(7, 15), 'melbourne')).toMatchObject({ leaf: 1, semi: false });
    expect(look({ ...semi, autumn: null }, at(6, 1), 'melbourne').turn).toBeLessThanOrEqual(0.3);
    // the texture: 2 for a semi row, beside 1 for a mass of blossom
    const j = row('jacaranda-mimosifolia'), sp = new Species(true);
    sp.set({ rows: [semi, row('platanus-x-hispanica'), { ...j, flower: { ...j.flower, show: 'mass' } }, { ...semi, key: 'test-semi-mass', flower: { months: [3], colour: '#ffffff', show: 'mass' } }] }, null);
    const d = sp.tex.image.data as Float32Array;
    expect([2, 3, 4, 5].map((i) => d[(i * 5 + 3) * 4 + 3])).toEqual([2, 0, 1, 3]);
  });
  it('pulls the table\'s foliage toward the old trees\' palette, keeping the rows apart', () => {
    const sat = (c: number[]) => { const [r, g, b] = c.map((u) => Math.pow(u, 1 / 2.2)), hi = Math.max(r, g, b), lo = Math.min(r, g, b), l = (hi + lo) / 2; return hi === lo ? 0 : (hi - lo) / (1 - Math.abs(2 * l - 1)); };
    expect(FOLIAGE_PULL).toBeGreaterThan(0); expect(FOLIAGE_PULL).toBeLessThanOrEqual(1);
    const green = foliage('#4b6b2f'), dark = foliage('#2f4a24'), grey = foliage('#718169'), plain = foliage(null);
    expect(sat(foliage('#4b6b2f', 0))).toBeCloseTo(0.39, 1);   // as the table gives it
    for (const c of [green, dark, plain]) { expect(sat(c)).toBeGreaterThanOrEqual(0.2); expect(sat(c)).toBeLessThan(0.3); }
    expect(sat(grey)).toBeLessThan(sat(plain) - 0.08);   // a yellow box greyer than a fig, which has no colour of its own
    expect(dark[1]).toBeLessThan(green[1]);   // dark green still darker
    expect(look(row('eucalyptus-camaldulensis'), at(1, 15)).col).toEqual(green);
  });
  it('falls back for what a row leaves out', () => {
    const l = look({ key: 'x', form: 'nothing-known', evergreen: null, bare: null, flower: { months: [3], colour: null }, autumn: null, foliage: null }, at(3, 15));
    expect(l.leaf).toBe(1); expect(l.bloom).toBe(0); expect(l.col.every((v) => v > 0 && v < 1)).toBe(true);
  });
  it.runIf(!!CITY.season)('holds every leaf in winter and keeps the grass on the city\'s own curve', () => {
    const w = season(Date.UTC(2026, 6, 15)), s = season(Date.UTC(2026, 0, 15)); expect(w.leaf).toBe(1); expect(w.autumn).toBe(0);
    expect(s.grass).toBeCloseTo(CITY.season!.grass[0], 2); expect(w.grass).toBeCloseTo(CITY.season!.grass[6], 2);
  });
});

describe('what the page carries', () => {
  it('draws every row of the table alike without its citations, at a tenth of the size', () => {
    const page = pageTable(table) as TraitTable, text = JSON.stringify(page);
    expect(text).not.toMatch(/"src"/); expect(text.length).toBeLessThan(JSON.stringify(table).length / 10);
    const a = new Species(true), b = new Species(true); a.set(table, file); b.set(page, file);
    for (let m = 0; m < 12; m++) for (const d of [3, 17]) {
      const t = Date.UTC(2026, m, d); a.update(t); b.update(t);
      expect(Array.from(b.tex.image.data as Float32Array)).toEqual(Array.from(a.tex.image.data as Float32Array));
      for (const city of ['sydney', 'melbourne']) for (const [i, r] of page.rows!.entries()) expect(look(r!, monthPos(t), city)).toEqual(look(table.rows![i]!, monthPos(t), city));
    }
  });
  it('asks for the city\'s trees.json only when its meta.json says there is one', async () => {
    const f = vi.fn(() => Promise.resolve({ ok: false, json: () => Promise.resolve(null) }));
    vi.stubGlobal('fetch', f);
    try {
      await loadSpecies('v1', false); expect(f).not.toHaveBeenCalled();
      await loadSpecies('v1', true); expect(f).toHaveBeenCalledWith('city/trees.json?v=v1');
    } finally { vi.unstubAllGlobals(); }
  });
  it('draws a tree\'s mesh indexed, the same triangles from a fifth of the vertices', () => {
    // the mesh as it was drawn before it was indexed: three's icosahedron, each corner repeated in every face, and the trunk after it
    const flat = (detail: number) => {
      const g = new THREE.IcosahedronGeometry(detail ? 0.62 : 0.68, detail), p = g.getAttribute('position');
      for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setXYZ(i, p.getX(i) * 1.55, 0.58 + y * 0.68, p.getZ(i) * 1.55); }
      const t = new THREE.CylinderGeometry(0.07, 0.11, 0.34, 5, 1, true).toNonIndexed(); t.translate(0, 0.1, 0);
      return [...p.array, ...(detail ? t.getAttribute('position').array : [])];
    };
    for (const [detail, verts, crown] of [[1, 54, 42], [0, 12, 12]]) {   // 42 corners of the crown and 12 of the trunk, whose seam differs in the last bit
      const g = treeGeometry(detail), pos = g.getAttribute('position').array, idx = Array.from(g.getIndex()!.array);
      expect(g.getAttribute('position').count).toBe(verts);
      expect(idx.flatMap((i) => [pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]])).toEqual(Array.from(new Float32Array(flat(detail))));
      // the trunk is told apart by its vertex number, so the crown's corners must come first
      if (detail) { expect(Math.max(...idx.slice(0, 240))).toBe(crown - 1); expect(Math.min(...idx.slice(240))).toBe(crown); }
    }
  });
});
