import * as THREE from 'three';
import { CITY, type TreeMix } from '../../../shared/city.ts';

/**
 * What each tree is, and how the shader draws it as that.
 *
 * A tree tile (tools/bake/tree_hook.py) may say, tree by tree, its taxon (an index into the baked city's trees.json), its basis
 * and source, where it stands, and its crown's width. The taxon names a row of the trait table (shared/nature/trees.json) by
 * its key: the species' row, else the genus's. A tree with no row is drawn from the city's default mix (`season.mix` in
 * shared/cities/<id>.json, by where the tree stands) and stays representative. Every tree of a city baked before this (a tile
 * with no `q` section), and every tree of a city with no `season`, is row 0, which the shader draws as it always has: in a city
 * with a season of its own it then only keeps its leaves, and in one without, Boston's way, it follows the curve of sky.ts.
 *
 * The shader reads one texture: a row for each trait row, five texels wide. 0 the crown's leaf colour now and how much leaf it
 * holds, 1 the flowers' colour and how much they show, 2 the bark's colour and the form's style, 3 the form's width, crown base
 * and taper, and in its alpha 1 if its blossom colours the whole crown (BLOSSOM) plus 2 if the row is semi-deciduous (SEMI_THIN),
 * 4 the autumn colour and how far it has turned. Texels 0, 1 and 4 change with the date (update()).
 */

/** A source of the city's trees. kind: an inventory's trees were surveyed where they stand (the default); an aerial survey's
 *  crowns were found from the air, with a place, height and crown but no species; a vegetation map ('map') gives no tree, only
 *  the species likely where the bake placed one, from the plant community it maps there (`community`). */
export interface TreeSource { id: string; name: string; asof?: string | null; licence?: string | null; kind?: 'inventory' | 'aerial' | 'map'; community?: string | null }
export interface Taxon { n: string; c?: string | null; k?: string | null }
/** The baked city's trees.json: index 0 of each list is null, for "none". */
export interface TreesFile { sources: (TreeSource | null)[]; taxa: (Taxon | null)[] }
type MonthList = number[] | { months?: number[] | null; cities?: Record<string, number[]> | null } | null | undefined;
interface Phase { months?: number[] | null; cities?: Record<string, number[]> | null; colour?: string | null; show?: string | null }
export interface TraitRow {
  key: string; rank?: string; name?: string; common?: string | null; form?: string | null; evergreen?: boolean | null; bare?: MonthList;
  /** semi-deciduous: the months the crown thins without standing bare (`{ months, cities }`, or a list) */
  semi?: MonthList;
  flower?: Phase | null; autumn?: Phase | null; height?: number | null; bark?: string | null; foliage?: string | null; src?: unknown;
}
export interface TraitTable { forms?: string[]; barks?: string[]; rows?: (TraitRow | null)[] }

/** Crown forms (the contract's words) as [width, crown base, taper, style]. Width multiplies the crown's radius; the crown
 *  base is where it begins, as a share of the tree's height; taper > 0 narrows it upward, < 0 downward. Style: 0 plain, 1 open
 *  (a gum's clumped, see-through crown), 2 weeping, 3 tiered, 4 palm, 5 shrub. */
const FORMS: Record<string, [number, number, number, number]> = {
  round: [1, 0.16, 0, 0], oval: [0.78, 0.2, 0.05, 0], columnar: [0.42, 0.12, 0.1, 0], conical: [0.8, 0.08, 1, 0], tiered: [0.8, 0.14, 0.9, 3],
  spreading: [1.3, 0.3, -0.15, 0], vase: [1.1, 0.3, -0.55, 0], weeping: [1.05, 0.14, 0, 2], open: [0.95, 0.38, 0, 1], palm: [0.7, 0.8, 0, 4], shrub: [1.15, 0, 0, 5],
};
/** Bark classes (the contract's words) as the colour a trunk is drawn in. */
const BARKS: Record<string, string> = {
  'smooth-white': '#d6d0c2', 'smooth-grey': '#a09d94', 'smooth-salmon': '#c4927a', mottled: '#a69d86', fibrous: '#7a634e', stringy: '#6b5644',
  ironbark: '#302b27', papery: '#dbcfb8', 'furrowed-grey': '#6e6b64', 'furrowed-brown': '#5a4636', 'rough-dark': '#3d342e', ringed: '#8a7c68',
};
const BARK = '#6e6152', FOLIAGE = '#5d7040';
/** A leaf's first weeks: lighter and yellower than its summer green. */
const FLUSH = [0.3, 0.42, 0.1];
/** Leaves dying where no source gives the species' autumn colour: a dull brown, not a hue anyone could check. */
const DULL = [0.22, 0.17, 0.08];

const lin = (hex: string | null | undefined, d: string): [number, number, number] => {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex ?? '') ?? /^#?([0-9a-f]{6})$/i.exec(d)!, v = parseInt(m[1], 16);
  return [16, 8, 0].map((s) => Math.pow(((v >> s) & 255) / 255, 2.2)) as [number, number, number];
};
const mixv = (a: number[], b: number[], t: number) => a.map((x, i) => x + (b[i] - x) * t);

/** How far each foliage colour is pulled toward the old trees' palette, 0 to 1: 0 draws the table's colour as it is, 1 gives
 *  every row the old trees' saturation and lightness, its own hue kept. The table's colours come from the floras' words
 *  ("green", "dark green") through S's palette and, lit, read about twice as saturated as the old trees; pulled, a rebaked city
 *  reads as one with tiles baked before, while a yellow box stays greyer than a fig. Viveka judges the amount. */
export const FOLIAGE_PULL = 0.7;
/** The old trees' palette (row 0 in trees.ts) as HSL saturation and lightness in sRGB: (95,115,75) to (119,130,87). */
const OLD_LEAF = { s: 0.2, l: 0.4 };
/** A foliage colour pulled toward the old palette (FOLIAGE_PULL), as linear RGB. A row greyer than the old trees stays so. */
export function foliage(hex: string | null | undefined, k = FOLIAGE_PULL): [number, number, number] {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex ?? '') ?? /^#?([0-9a-f]{6})$/i.exec(FOLIAGE)!, v = parseInt(m[1], 16);
  const [r, g, b] = [16, 8, 0].map((sh) => ((v >> sh) & 255) / 255), hi = Math.max(r, g, b), lo = Math.min(r, g, b), l = (hi + lo) / 2, c = hi - lo;
  const s = c === 0 ? 0 : c / (1 - Math.abs(2 * l - 1)), h = c === 0 ? 0 : hi === r ? ((g - b) / c + 6) % 6 : hi === g ? (b - r) / c + 2 : (r - g) / c + 4;
  const s2 = s > OLD_LEAF.s ? s + (OLD_LEAF.s - s) * k : s, l2 = l + (OLD_LEAF.l - l) * k, c2 = (1 - Math.abs(2 * l2 - 1)) * s2, x = c2 * (1 - Math.abs((h % 2) - 1)), o = l2 - c2 / 2;
  const [r2, g2, b2] = h < 1 ? [c2, x, 0] : h < 2 ? [x, c2, 0] : h < 3 ? [0, c2, x] : h < 4 ? [0, x, c2] : h < 5 ? [x, 0, c2] : [c2, 0, x];
  return [r2, g2, b2].map((u) => Math.pow(Math.min(1, Math.max(0, u + o)), 2.2)) as [number, number, number];
}

/** The months a cell gives this city: its own list where the two cities differ, else the common one. */
export function monthsOf(cell: MonthList, city = CITY.id): number[] {
  if (!cell) return []; if (Array.isArray(cell)) return cell.filter((m) => Number.isInteger(m) && m >= 1 && m <= 12);
  return monthsOf(cell.cities?.[city] ?? cell.months ?? []);
}
/** How much of a window `w` months wide around `x` (0 = 1 January, 12 = the next) falls in the given months: 1 inside, 0
 *  outside, a straight ramp `w` wide across each edge. */
export function within(months: number[], x: number, w = 1): number {
  let s = 0; const a = x - w / 2, b = x + w / 2;
  for (const m of new Set(months)) for (const k of [-12, 0, 12]) s += Math.max(0, Math.min(b, m + k) - Math.max(a, m - 1 + k));
  return Math.min(1, s / w);
}
/** The date as a month position: 0 at the start of January, 11.5 in mid-December. */
export function monthPos(ms: number): number {
  const d = new Date(ms), y = d.getUTCFullYear(), m = d.getUTCMonth(), dim = new Date(Date.UTC(y, m + 1, 0)).getUTCDate();
  return m + (d.getUTCDate() - 1 + d.getUTCHours() / 24) / dim;
}

/** How much of a crown its blossom colours, by the contract's `flower.show`. `near` is the share of the crown's clusters in
 *  flower up close at full bloom, `far` how far the whole crown's colour moves toward the flower's from a distance. Only a
 *  `mass` (a jacaranda) turns a crown its flower's colour; any other flowering tree shows flecks up close and from afar is
 *  tinted a tenth at most, never enough to read as another tree: a gum in flower does not turn white across a park.
 *  For `some`, `near` 0.16 draws a dot in 0.48 of the crown's cells, which covers about a tenth of it, and `far` is a tenth of
 *  the way as the eye sees it, in display values, not in light (trees.ts). `dot` is the share of the flower's light a crown's
 *  dots give for each unit of that 0.48: each dot covers 0.217 of its cell's face, mixed 0.92 to the flower's colour. */
export const BLOSSOM = { mass: { near: 1, far: 0.92 }, some: { near: 0.16, far: 0.1 }, dot: 0.2 } as const;
export const isMass = (r: TraitRow) => r.flower?.show === 'mass';

/** How much of its leaf a semi-deciduous crown (the contract's `semi`) loses at the depth of its months, 0 to 1. No source gives
 *  a share; half a deciduous tree's loss is the reading S proposed. The shader draws the loss as gaps between the leaves that
 *  stay, which keep their colour, rather than as a deciduous tree's bare limbs. */
export const SEMI_THIN = 0.5;
/** The months a row stands bare, and the months it only thins: an evergreen row neither, a row with bare months not thin. */
export function leafless(r: TraitRow, city = CITY.id): { bare: number[]; semi: number[] } {
  if (r.evergreen === true) return { bare: [], semi: [] };
  const bare = monthsOf(r.bare, city);
  return { bare, semi: bare.length ? [] : monthsOf(r.semi, city) };
}

/** A row's look at a month position: leaf colour and how much leaf, flower colour and how much, autumn colour and how far. */
export function look(r: TraitRow, x: number, city = CITY.id) {
  const fol = foliage(r.foliage), { bare, semi } = leafless(r, city), off = bare.length ? bare : semi, lose = bare.length ? 1 : SEMI_THIN;
  const leaf = off.length ? 1 - within(off, x, 1) * lose : 1;
  const next = off.length ? [...new Set(off.map((m) => (m % 12) + 1))].filter((m) => !off.includes(m)) : [];
  const first = off.filter((m) => !off.includes(((m + 10) % 12) + 1)), before = first.map((m) => ((m + 10) % 12) + 1);
  const col = mixv(fol, FLUSH, within(next, x, 1) * 0.45 * lose);
  let au = [0, 0, 0], turn = 0;
  const am = monthsOf(r.autumn, city);
  // the turn runs through the row's autumn months into the first month its leaves fall or thin
  if (r.autumn?.colour && am.length) { au = lin(r.autumn.colour, FOLIAGE); turn = within([...am, ...first], x, 1) * 0.9; }
  else if (off.length) { au = mixv(fol, DULL, 0.5); turn = within([...before, ...first], x, 0.8) * 0.6 * lose; }
  const fm = r.flower?.colour ? monthsOf(r.flower, city) : [];
  return { leaf, col, flower: lin(r.flower?.colour, FOLIAGE), bloom: fm.length ? within(fm, x, 0.8) : 0, mass: isMass(r), semi: semi.length > 0, autumn: au, turn };
}

export const keyOf = (name: string) => name.replace(/×/g, 'x').normalize('NFKD').replace(/[^\x00-\x7f]/g, '').toLowerCase().split(/[^a-z0-9]+/).filter(Boolean).join('-');
const BASES = ['representative', 'estimated', 'observed'] as const;
export type TreeBasis = (typeof BASES)[number];
/** How a tree's height is known (q's bits 10-11, the hook's hsrc): its source measured it, another survey did (an aerial LiDAR
 *  point), or it is estimated. A tile baked before says nothing, which reads as the source's own. An aerial survey's own
 *  height was measured from the air too, and reads as 'survey'. */
const HEIGHT_BY = ['source', 'survey', 'estimate'] as const;
export type HeightBy = (typeof HEIGHT_BY)[number];
export interface TreeWords { title: string; sci: string | null; detail: string; basis: TreeBasis; source: string | null; height: number | null; heightBy: HeightBy; crown: number | null }
/** The panel's height line: never an estimate shown as a measurement. fmt writes metres in the page's units. */
export function heightWords(d: Pick<TreeWords, 'height' | 'heightBy'>, fmt: (m: number) => string = (m) => `${Math.round(m)} m`): string | null {
  if (!d.height) return null;
  return d.heightBy === 'estimate' ? `not measured; drawn at about ${fmt(d.height)}` : d.heightBy === 'survey' ? `about ${fmt(d.height)}, measured from the air` : `about ${fmt(d.height)}`;
}

/** Row 0 is Boston's way, drawn on the global curve; row 1 a plain evergreen for a key the table does not have. */
const GENERIC: TraitRow = { key: '', form: 'round', evergreen: true, foliage: '#5d7040', bark: null };
const SETTINGS = ['any', 'bush', 'park', 'street'] as const;

export class Species {
  rows: TraitRow[] = [GENERIC, GENERIC]; file: TreesFile = { sources: [null], taxa: [null] };
  /** row index of each taxon in trees.json, 0 where the trait table has none */
  private taxonRow = new Uint16Array(1); private keys = new Map<string, number>();
  private mix: Float64Array[] = []; private mixRow: Uint16Array[] = [];
  tex = new THREE.DataTexture(new Float32Array(5 * 4 * 2), 5, 2, THREE.RGBAFormat, THREE.FloatType);
  /** the shader's uTraits, which follows the texture when a new table replaces it */
  readonly uniform = { value: this.tex as THREE.Texture };
  private x = -1;
  /** own: the city has a season of its own; without one every tree is row 0, Boston's */
  constructor(readonly own = !!CITY.season) { this.tex.magFilter = this.tex.minFilter = THREE.NearestFilter; this.set(null, null); }

  /** Take a trait table and a baked city's trees.json; either may be missing. */
  set(table: TraitTable | null, file: TreesFile | null) {
    const rows = (table?.rows ?? []).filter((r): r is TraitRow => !!r && typeof r.key === 'string' && !!r.key);
    this.rows = [GENERIC, GENERIC, ...rows]; this.keys = new Map(rows.map((r, i) => [r.key, i + 2]));
    this.file = { sources: Array.isArray(file?.sources) ? file.sources : [null], taxa: Array.isArray(file?.taxa) ? file.taxa : [null] };
    this.taxonRow = new Uint16Array(Math.max(1, this.file.taxa.length));
    // the species' own row by name first, so a city baked against a smaller table finds rows added since; then the bake's k
    this.file.taxa.forEach((t, i) => { if (t) this.taxonRow[i] = this.keys.get(keyOf(t.n ?? '')) || (t.k && this.keys.get(t.k)) || this.find(t.n); });
    const m: TreeMix | undefined = CITY.season?.mix;
    this.mix = []; this.mixRow = [];
    for (const s of SETTINGS) {
      const l = Object.entries(m?.[s] ?? m?.any ?? {}).filter(([, w]) => w > 0), c = new Float64Array(l.length); let acc = 0;
      l.forEach(([, w], i) => (c[i] = acc += w)); this.mix.push(c.map((v) => v / (acc || 1))); this.mixRow.push(Uint16Array.from(l.map(([k]) => this.find(k) || 1)));
    }
    const n = this.rows.length, d = new Float32Array(5 * 4 * n);
    this.rows.forEach((r, i) => { const f = FORMS[r.form ?? ''] ?? FORMS.round, b = lin(BARKS[r.bark ?? ''], BARK); d.set([...b, f[3]], (i * 5 + 2) * 4); d.set([f[0], f[1], f[2], (isMass(r) ? 1 : 0) + (leafless(r).semi.length ? 2 : 0)], (i * 5 + 3) * 4); });
    this.tex.dispose(); this.tex = new THREE.DataTexture(d, 5, n, THREE.RGBAFormat, THREE.FloatType); this.tex.magFilter = this.tex.minFilter = THREE.NearestFilter; this.uniform.value = this.tex;
    this.x = -1; this.update(Date.now());
  }
  /** The row of a key or name: the species' row, else its genus's, else 0. */
  find(name: string | null | undefined): number { const k = keyOf(name ?? ''); return (k && (this.keys.get(k) ?? this.keys.get(k.split('-')[0]))) || 0; }
  row(i: number): TraitRow | undefined { return i > 1 ? this.rows[i] : undefined; }

  /** Set the rows' leaves, flowers and autumn for a date. */
  update(ms: number) {
    const x = monthPos(ms); if (Math.abs(x - this.x) < 0.004) return; this.x = x;
    const d = this.tex.image.data as Float32Array;
    for (let i = 1; i < this.rows.length; i++) { const l = look(this.rows[i], x); d.set([...l.col, l.leaf], i * 20); d.set([...l.flower, l.bloom], i * 20 + 4); d.set([...l.autumn, l.turn], i * 20 + 16); }
    this.tex.needsUpdate = true;
  }

  /** Two numbers for each tree of a tile, for the shader: its trait row, and its crown's width in centimetres (0 unknown).
   *  A tile baked before trees had kinds has no `q` (every tile baked since has one: each tree's setting is in it), and its
   *  trees are all row 0, drawn as they always were. */
  instances(t: Int16Array, k?: Uint16Array, q?: Uint16Array, c?: Uint8Array): Uint16Array {
    const n = t.length >> 2, out = new Uint16Array(n * 2); if (!this.own || !q) return out;
    for (let i = 0; i < n; i++) {
      const tx = k ? k[i] : 0; let r = tx < this.taxonRow.length ? this.taxonRow[tx] : 0;
      if (!r) { const s = q[i] >> 14, cum = this.mix[s], rows = this.mixRow[s]; if (cum?.length) { const h = (Math.imul(t[i * 4] ^ Math.imul(t[i * 4 + 2], 0x27d4eb2d), 0x165667b1) >>> 0) / 4294967296; let j = 0; while (j < cum.length - 1 && cum[j] <= h) j++; r = rows[j]; } else r = 1; }
      out[i * 2] = r; out[i * 2 + 1] = c ? c[i] * 50 : 0;
    }
    return out;
  }

  /** What a tree is and how that is known, in words, from its tile's sections and trees.json alone. A tree found from the air
   *  says so, and that its species is not recorded; one whose species a vegetation map suggests names the map's community and
   *  gives no height or crown, since both are the bake's own. */
  describe(taxon: number, q: number, h: number, crown: number): TreeWords {
    const basis = BASES[(q >> 12) & 3] ?? 'representative', src = this.file.sources[q & 1023] ?? null, tx = this.file.taxa[taxon] ?? null;
    const kind = src?.kind ?? 'inventory', map = kind === 'map', air = kind === 'aerial';
    const common = tx?.c?.trim() || null, sci = tx?.n?.trim() || null, name = common ?? sci, title = name ? name[0].toUpperCase() + name.slice(1) : 'Tree';
    const asof = src?.asof ? `, as of ${src.asof}` : '', who = src ? the(src.name) : null, an = (w: string) => (/^[aeiou]/i.test(w) ? 'an ' : 'a ') + w;
    const from = (who ?? 'a vegetation map') + (map && src?.community?.trim() ? ` (${src.community.trim()})` : '');
    let detail: string;
    if (air) detail = `Mapped from the air${src?.asof ? ` in ${src.asof}` : ''}.` + (name ? '' : ' Its species is not recorded, so it is drawn as one of the city’s common trees.');
    else if (basis === 'observed') detail = !who ? 'A surveyed tree.' : name ? `From ${who}’s tree inventory${asof}.` : `Listed in ${who}’s tree inventory${asof}, which does not give its species.`;
    else if (basis === 'estimated') detail = name ? `Probably ${common ? an(common) : sci}, estimated from ${from}; not surveyed.` : `Estimated from ${from}; its species is not known.`;
    else detail = 'Drawn to stand for the trees here. It is not a surveyed tree, so neither its kind nor its size is known.';
    const by = HEIGHT_BY[(q >> 10) & 3] ?? 'source';
    return { title: basis === 'representative' && !name ? 'Tree' : title, sci: common && sci ? sci : null, detail, basis, source: src?.name ?? null, height: basis === 'representative' || map ? null : h, heightBy: air && by === 'source' ? 'survey' : by, crown: crown > 0 && !map ? crown : null };
  }
}
/** "City of Melbourne" reads as "the City of Melbourne" in a sentence; a name that is already a phrase is left alone. */
const the = (n: string) => (/^(City|Shire|Town|Municipality|Borough|State|National|Victorian|NSW)\b/.test(n) || /\bmap$/i.test(n) ? 'the ' + n : n);

export const SPECIES = new Species();

/** Load the trait table (bundled apart, so it never delays the first frame's code; its citations are left out of the bundle,
 *  web/vite.config.ts) and the baked city's trees.json, asked for only when the city's meta.json says it has one. */
export async function loadSpecies(version: string, hasTrees: boolean) {
  const [table, file] = await Promise.all([
    import('../../../shared/nature/trees.json').then((m) => m.default as unknown as TraitTable).catch(() => null),
    hasTrees ? (fetch('city/trees.json?v=' + version).then((r) => (r.ok ? r.json() : null)).catch(() => null) as Promise<TreesFile | null>) : null,
  ]);
  SPECIES.set(table, file);
}
