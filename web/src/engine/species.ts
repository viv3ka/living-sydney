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
 * holds, 1 the flowers' colour and how much they show, 2 the bark's colour and the form's number (FORM_KEYS), 3 the form's width,
 * 1 if the leaves have a eucalypt's sheen (hasSheen), and in its alpha 1 if its blossom colours the whole crown (BLOSSOM) plus 2
 * if the row is semi-deciduous (SEMI_THIN), 4 the autumn colour and how far it has turned. Texels 0, 1 and 4 change with the date
 * (update()).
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

/**
 * A crown form (the contract's words) as the shader draws it (trees.ts): a trunk that forks into three limbs, and five clumps
 * of foliage, three of them at the limbs' ends and one at the top, placed by the form. Heights are shares of the
 * tree's height; sizes and distances from the trunk are shares of the crown's radius, which is half the crown's width.
 */
export interface Form {
  /** the crown's radius against the tree's height where the tile gives no crown width */
  width: number;
  /** where the trunk forks into its limbs, and where the band of clumps begins (below the ground for a shrub, so that its clumps sit on it) */
  fork: number; base: number;
  /** the trunk's half-width at its foot; whether the limbs show between the fork and the clumps (1) or are not drawn (0) */
  trunk: number; limbs: number;
  /** how far from the trunk a clump stands, inner and outer; where in the band it stands, 0 its foot and 1 its top */
  reach: [number, number]; rise: [number, number];
  /** a clump's radius, smallest and largest, and its height over its width */
  size: [number, number]; flat: number;
  /** 1 piles the clumps up the trunk in order, the first size lowest (a conifer); 0 places them about the crown */
  stack: number;
  /** how far a clump hangs at its rim (a weeping crown; a palm's fronds at their tips); 1 draws each clump as three fronds;
   *  a spire on the top clump; 1 lets the sky through a clump up close (a gum's) */
  droop: number; star: number; point: number; holes: number;
}
const form = (width: number, fork: number, base: number, trunk: number, limbs: number, reach: [number, number], rise: [number, number], size: [number, number], flat: number, more: Partial<Form> = {}): Form =>
  ({ width, fork, base, trunk, limbs, reach, rise, size, flat, stack: 0, droop: 0, star: 0, point: 0, holes: 0, ...more });
/**
 * The forms, drawn from photographs of the trees that carry them in the two cities. `open` is a gum: a tall trunk, pale where
 * the bark is smooth, bare for about two fifths of the tree before it forks into limbs that each carry a clump, the clumps
 * apart with sky between them and the crown widest near its top. `spreading` a fig or an angophora: a short trunk, limbs low
 * and wide, a crown broader than tall of clumps that run together. `weeping` a she-oak or a peppermint, its clumps hanging.
 * `round` and `oval` a plane's or an elm's full crown, `vase` an elm's or a zelkova's limbs rising out from a low fork,
 * `columnar`, `conical` and `tiered` clumps piled up the trunk (a cypress, a pine, a Norfolk Island pine's flat tiers),
 * `palm` a tall bare trunk with a head of drooping fronds, `shrub` clumps on the ground with no trunk.
 */
export const FORMS: Record<string, Form> = {
  round: form(1, 0.3, 0.2, 0.08, 1, [0.22, 0.36], [0.25, 0.6], [0.58, 0.66], 0.95),
  oval: form(0.78, 0.28, 0.2, 0.09, 1, [0.14, 0.28], [0.1, 0.5], [0.64, 0.72], 1.15),
  columnar: form(0.42, 0.2, 0.1, 0.14, 0, [0, 0.1], [0, 1], [0.95, 0.75], 1.8, { stack: 1 }),
  conical: form(0.8, 0.25, 0.05, 0.08, 0, [0, 0.05], [0, 1], [1, 0.45], 1.5, { stack: 1, point: 1 }),
  tiered: form(0.8, 0.97, 0.12, 0.06, 0, [0, 0.04], [0, 1], [1, 0.4], 0.45, { stack: 1, point: 0.6 }),
  spreading: form(1.3, 0.24, 0.24, 0.1, 1, [0.42, 0.56], [0.1, 0.45], [0.44, 0.52], 0.75),
  vase: form(1.1, 0.25, 0.38, 0.08, 1, [0.42, 0.56], [0.45, 0.85], [0.42, 0.5], 0.75),
  weeping: form(1, 0.3, 0.25, 0.07, 1, [0.45, 0.66], [0.3, 0.85], [0.3, 0.38], 0.8, { droop: 1, holes: 1 }),
  open: form(0.95, 0.44, 0.44, 0.085, 1, [0.44, 0.6], [0.2, 0.85], [0.37, 0.45], 0.75, { holes: 1 }),
  palm: form(0.7, 0.9, 0.78, 0.055, 0, [0, 0.04], [0, 0.4], [0.9, 1], 0.7, { star: 1, droop: 1 }),
  shrub: form(1.15, 0, -0.12, 0, 0, [0.25, 0.42], [0, 0.35], [0.55, 0.62], 1.25),
};
/** Boston's trees, and every tree of a tile baked before trees had kinds (row 0): one round crown, as they were always drawn,
 *  its five clumps all at its centre. Their conifers, a seventh of them, are `conical`. */
export const BALL: Form = form(1, 0.27, 0.16, 0.09, 0, [0, 0], [0.5, 0.5], [0.96, 0.96], 9);
/** The shader's number for each form: its place here, `BALL` last. */
export const FORM_KEYS = [...Object.keys(FORMS), 'ball'];
/**
 * The form a row is drawn in. Where its own cell is empty, its genus row's; where that is empty too, a deciduous row is drawn
 * `round` (the planes, elms, ashes, oaks, maples and pears of the two cities' streets are round or broad crowns) and any other
 * `oval`, a crown of clumps taller than wide on a trunk that shows below it. Neither is a ball: both are clumps on limbs.
 */
export function formOf(r: TraitRow, genus?: TraitRow | null): string {
  if (r.form && FORMS[r.form]) return r.form;
  if (genus?.form && FORMS[genus.form]) return genus.form;
  return r.evergreen === false || leafless(r).bare.length ? 'round' : 'oval';
}
/** The genera whose leaves hang edge-on and carry a waxy bloom: the eucalypts. Their crowns take more of their light from the
 *  sky and less from the sun, and glow less against it (trees.ts). */
const SHEEN = new Set(['eucalyptus', 'corymbia', 'angophora']);
export const hasSheen = (r: TraitRow) => SHEEN.has(r.key.split('-')[0]);
/** How much of the sky's light a eucalypt's crown gives back from the wax on its leaves, at its rim; a third of that facing the
 *  eye. Judged by eye against photographs. */
export const SHEEN_SKY = 0.12;
/** How much of the sky's light a eucalypt's crown gives back on its side turned from the sun, the side the sky alone lights,
 *  where photographs of eucalypts read blue-green under a clear sky (hue 120 to 150°; the trait table's handoff, "Fifth
 *  pass") and olive under cloud. The cast is the sky's colour as the page has it for the hour and the weather (sky.ts), so
 *  it is blue under a clear sky and grey under cloud. Set so that a river red gum's side turned from the sun at 2 pm on a
 *  clear 5 December measures hue 138 to 142°, the middle of the photographs' range; it adds nothing to a face the sun lights,
 *  and fades as the sun falls from 30° to 10° (trees.ts litTree): the photographs are of daylight, and the page's light at
 *  dusk already lights every shade blue. */
export const SKY_CAST = 0.3;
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

/** The page's grade by day (post.ts at night 0, soft 0): AgX with its firmer toe and its saturation, then the warm tint. Scene
 *  light in, display values out. */
export function grade(L: readonly number[]): number[] {
  const M = [[0.842479062253094, 0.0784335999999992, 0.0792237451477643], [0.0423282422610123, 0.878468636469772, 0.0791661274605434], [0.0423756549057051, 0.0784336, 0.879142973793104]];
  const I = [[1.19687900512017, -0.0980208811401368, -0.0990297440797205], [-0.0528968517574562, 1.15190312990417, -0.0989611768448433], [-0.0529716355144438, -0.0980434501171241, 1.15107367264116]];
  const mul = (m: number[][], v: number[]) => m.map((r) => r[0] * v[0] + r[1] * v[1] + r[2] * v[2]);
  let v = mul(M, [...L]).map((x) => Math.min(1, Math.max(0, (Math.log2(Math.max(x, 1e-10)) + 12.47393) / 16.5)));
  v = v.map((x) => { const x2 = x * x, x4 = x2 * x2; return 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232; });
  const l = v[0] * 0.2126 + v[1] * 0.7152 + v[2] * 0.0722; v = v.map((x) => l + (Math.pow(Math.max(x, 0), 1.44) - l) * 1.34);
  return mul(I, v.map((x) => Math.min(1, Math.max(0, x)))).map((x, i) => x * [1.025, 1, 0.965][i] + [0, 0.002, 0.005][i]);
}
/** The scene light that grade() turns into a display colour, by Newton's method on its logarithm. */
export function ungrade(D: readonly number[]): number[] {
  let x = [-2.3, -2.3, -2.3];
  for (let it = 0; it < 50; it++) {
    const f = grade(x.map(Math.exp)).map((v, i) => v - D[i]); if (Math.max(...f.map(Math.abs)) < 1e-6) break;
    const J = [0, 1, 2].map((k) => { const a = [...x], b = [...x]; a[k] += 1e-4; b[k] -= 1e-4; const ga = grade(a.map(Math.exp)), gb = grade(b.map(Math.exp)); return ga.map((v, i) => (v - gb[i]) / 2e-4); });
    // J[k][i] = d out_i / d x_k: solve (J^T) dx = f by Cramer's rule
    const m = [0, 1, 2].map((i) => [J[0][i], J[1][i], J[2][i]]), det = (q: number[][]) => q[0][0] * (q[1][1] * q[2][2] - q[1][2] * q[2][1]) - q[0][1] * (q[1][0] * q[2][2] - q[1][2] * q[2][0]) + q[0][2] * (q[1][0] * q[2][1] - q[1][1] * q[2][0]);
    const d = det(m); if (!d) break; const dx = [0, 1, 2].map((k) => det(m.map((r, i) => r.map((v, j) => (j === k ? f[i] : v)))) / d);
    x = x.map((v, k) => Math.min(3, Math.max(-14, v - dx[k])));
  }
  return x.map(Math.exp);
}
/** A crown's lit mid-tone at noon as its albedo makes it, channel by channel: albedo × E + S, in scene light (before grade()).
 *  Measured on 5 December 2026 at noon in Royal Park, Melbourne, on 48 crowns of four forms (open, round, oval, spreading)
 *  drawn in three greys: the median of the pixels of crowns that face the sun out of shadow, 300 m off at a tilt of 30°,
 *  taken back through ungrade(). `sheen` is the same crowns with a eucalypt's sheen. Measure again if the lighting (sky.ts,
 *  env.ts lit(), litTree in trees.ts) or the grade (post.ts) changes. */
export const LIT = { plain: { E: [2.489, 2.392, 2.167], S: [0.0185, 0.019, 0.0126] }, sheen: { E: [2.19, 2.128, 1.983], S: [0.0447, 0.0506, 0.0472] } } as const;
const hexRgb = (hex: string | null | undefined, d: string) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex ?? '') ?? /^#?([0-9a-f]{6})$/i.exec(d)!, v = parseInt(m[1], 16); return [16, 8, 0].map((s) => ((v >> s) & 255) / 255); };
/** How much of a eucalypt's sheen a row's crown takes, 0 to 1: all of it, unless its colour is so dark that the sky's light the
 *  sheen gives back would be more than half the mid-tone; any other row none. */
export function sheenOf(r: TraitRow): number {
  if (!hasSheen(r)) return 0; const L = ungrade(hexRgb(r.foliage, FOLIAGE));
  return Math.min(1, ...L.map((v, i) => (0.5 * v) / LIT.sheen.S[i]));
}
/** The albedo, as linear RGB, that draws a colour as a crown's lit mid-tone at noon (LIT), with sheen k (sheenOf). The table's
 *  foliage is how the leaves look in daylight, so it is drawn as it is, hue included; a colour darker than light alone can
 *  draw keeps a floor of albedo. */
export function foliage(hex: string | null | undefined, k = 0): [number, number, number] {
  const L = ungrade(hexRgb(hex, FOLIAGE)), P = LIT.plain, Q = LIT.sheen;
  return L.map((v, i) => Math.min(0.9, Math.max(0.002, (v - (P.S[i] + (Q.S[i] - P.S[i]) * k)) / (P.E[i] + (Q.E[i] - P.E[i]) * k)))) as [number, number, number];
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

/** How much of a crown its blossom colours, by the contract's `flower.show`. Only a `mass` (a jacaranda) turns a crown its
 *  flower's colour: `near` is the share of the crown's clusters in flower up close at full bloom, `far` how far the whole
 *  crown's colour moves toward the flower's from a distance. Any other flowering tree is tinted evenly, near and far, `far`
 *  of the way as the eye sees it, in display values, not in light (trees.ts): a tenth at most, never enough to read as
 *  another tree, for a gum in flower does not turn white across a park. It once showed dots up close; Viveka found them
 *  spotty (6 December 2026). */
export const BLOSSOM = { mass: { near: 1, far: 0.92 }, some: { far: 0.1 } } as const;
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
  const fol = foliage(r.foliage, sheenOf(r)), { bare, semi } = leafless(r, city), off = bare.length ? bare : semi, lose = bare.length ? 1 : SEMI_THIN;
  const leaf = off.length ? 1 - within(off, x, 1) * lose : 1;
  const next = off.length ? [...new Set(off.map((m) => (m % 12) + 1))].filter((m) => !off.includes(m)) : [];
  const first = off.filter((m) => !off.includes(((m + 10) % 12) + 1)), before = first.map((m) => ((m + 10) % 12) + 1);
  const col = mixv(fol, FLUSH, within(next, x, 1) * 0.45 * lose);
  let au = [0, 0, 0], turn = 0;
  const am = monthsOf(r.autumn, city);
  // the turn runs through the row's autumn months into the first month its leaves fall or thin
  if (r.autumn?.colour && am.length) { au = foliage(r.autumn.colour); turn = within([...am, ...first], x, 1) * 0.9; }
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

/** A tile's trees as the bake wrote them: place and height, taxon, source and basis, crown. */
export interface TreeSections { t: Int16Array; k?: Uint16Array; q?: Uint16Array; c?: Uint8Array }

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
    this.rows.forEach((r, i) => {
      const k = formOf(r, this.keys.has(r.key.split('-')[0]) ? this.rows[this.keys.get(r.key.split('-')[0])!] : null), b = lin(BARKS[r.bark ?? ''], BARK);
      d.set([...b, FORM_KEYS.indexOf(k)], (i * 5 + 2) * 4); d.set([FORMS[k].width, sheenOf(r), 0, (isMass(r) ? 1 : 0) + (leafless(r).semi.length ? 2 : 0)], (i * 5 + 3) * 4);
    });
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

  /** Whether a tree was mapped from the air and its species is not recorded: such a tree is drawn faint (trees.ts UNNAMED). */
  unnamed(taxon: number, q: number): boolean { const t = this.file.taxa[taxon]; return this.own && this.file.sources[q & 1023]?.kind === 'aerial' && !(t?.c?.trim() || t?.n?.trim()); }
  /** A tile's trees in two: those drawn solid and those drawn faint, each in the tile's order, so that any first part of either is
   *  still an even sample of it. */
  parted(s: TreeSections): { faint: boolean; s: TreeSections; /** each tree's place in the tile, where it is in two */ at?: number[] }[] {
    const n = s.t.length >> 2, q = s.q, of: number[][] = [[], []]; if (q) for (let i = 0; i < n; i++) of[this.unnamed(s.k ? s.k[i] : 0, q[i]) ? 1 : 0].push(i);
    if (!of[1].length) return [{ faint: false, s }]; if (!of[0].length) return [{ faint: true, s }];
    return of.map((l, f) => { const t = new Int16Array(l.length * 4); l.forEach((i, j) => { for (let c = 0; c < 4; c++) t[j * 4 + c] = s.t[i * 4 + c]; }); return { faint: f === 1, at: l, s: { t, k: s.k && Uint16Array.from(l, (i) => s.k![i]), q: q && Uint16Array.from(l, (i) => q[i]), c: s.c && Uint8Array.from(l, (i) => s.c![i]) } }; });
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
