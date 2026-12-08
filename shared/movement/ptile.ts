/** The `p` tile, the mirror of tools/bake/ptile.py for the page and the server (docs/ACTIVE_TRAVEL_PLAN.md, "The contract";
 *  the byte layout is in ptile.py's docstring and repeated below).
 *
 *  shared/ holds no decoder. The page decodes every tile in its worker (web/src/engine/tile.worker.ts, with decodeTile from
 *  web/src/engine/codec.ts) and posts the sections to the main thread; a `p` tile goes the same way, and `readPTile` turns its
 *  sections into links. A test or a server module decodes with the same `decodeTile`. So the page loads its other tiles exactly
 *  as before, and nothing here depends on web/.
 *
 *  Sections: v int16×4 (east, height, south in sixteenths of a metre from the tile's centre; along in quarter metres), n uint16
 *  (vertices a link), d uint8×8 (attributes), e uint32×2 (end keys), u uint32 (id), w and r uint8×4 (the week for walking and
 *  for riding: volume, class, tide, basis | source << 2). d's bytes: 0 kind; 1 bits walk, ride, one way for riders, lit,
 *  sealed, bridge, tunnel, riders walk their bicycles here (only with walk and ride); 2 bits 0-1 mapped, 2-3 crossing, 4-5
 *  side; 3 the carriageway's class + 1 (0 none); 4 width in quarter metres (0 unknown); 5 grade in per cent (int8); 6 bits
 *  0-1 the start node's kind, 2-3 the end's; 7 zero.
 *
 *  Keys and ids are 31-bit hashes (KEY_LIMIT), and across a city those collide in the hundreds, so (the contract's amendments
 *  of 7 December 2026): two link ends are one node only when their keys are equal AND their end vertices are the same point, in
 *  all three coordinates (`sameNode`); and an id is unique only within its tile, so a link is known by its tile and its id
 *  together (`linkRef`). */

export const KINDS = [null, 'footpath', 'path', 'shared', 'cycleway', 'lane', 'street', 'mall', 'steps', 'crossing', 'track'] as const;
export const CROSSINGS = [null, 'signalised', 'marked', 'unmarked'] as const;
export const SIDES = [null, 'left', 'right'] as const;
export const NODES = [null, 'station', 'stop', 'wharf'] as const;
/** How a link's week is known: `tied` is estimated and tied to a count. */
export const BASES = ['representative', 'estimated', 'tied', 'observed'] as const;
export type PathKind = NonNullable<(typeof KINDS)[number]>;
export type CrossingKind = NonNullable<(typeof CROSSINGS)[number]>;
export type Side = NonNullable<(typeof SIDES)[number]>;
export type NodeKind = NonNullable<(typeof NODES)[number]>;
export type Basis = (typeof BASES)[number];

/** Tile size, sixteenths of a metre, quarter metres along, a link's longest, and the bound on keys and ids (the codec loses a
 *  uint32 delta of 2^31 or more, so the bake hashes to 31 bits and the contract keeps the codec as it is). */
export const TILE = 1000, Q = 16, QA = 4, MAX_LENGTH = 500, KEY_LIMIT = 2 ** 31;

/** A link's typical week for one mode, as stored: `volume` is a byte (see `people`), `class` an index into movement.json's
 *  classes (0 none), `tide` the share heading along the link from 6 to 10 am on a weekday (0 to 255, 128 even), `source` an
 *  index into movement.json's sources (0 none). */
export interface Week { volume: number; class: number; tide: number; basis: Basis; source: number }

export interface PLink {
  /** unique within its tile only: `linkRef` names a link across tiles */
  id: number;
  kind: PathKind;
  walk: boolean; ride: boolean;
  /** one way for riders, along the link's own direction */
  oneway: boolean;
  /** 2 its own way in OpenStreetMap; 1 from a tag on the street; 0 inferred by the bake */
  mapped: 0 | 1 | 2;
  /** metres; null where nobody mapped it */
  width: number | null;
  /** per cent, signed along the link's own direction */
  grade: number;
  lit: boolean; sealed: boolean; bridge: boolean; tunnel: boolean;
  /** riders may come this way only on foot, walking their bicycles: the link carries ride as well, so a reader that ignores this sees a link riders may use */
  push: boolean;
  /** for a footpath, lane or street: the carriageway's class (tools/bake/osm_extract.py, 0 motorway to 9 track) and side */
  beside: { class: number; side: Side } | null;
  crossing: CrossingKind | null;
  /** node keys at the start and the end, the same in every tile that meets there; an equal key is the same node only at the
   *  same point (`sameNode`) */
  ends: [number, number];
  /** what each end's node is, if it is a station (an entrance, or the platform where none is mapped), a stop or a wharf */
  nodes: [NodeKind | null, NodeKind | null];
  /** vertices in the map's frame: [east, height, south, along], metres */
  line: [number, number, number, number][];
  walkWeek?: Week;
  rideWeek?: Week;
}

/** People passing in both directions on an average weekday, for a volume byte. */
export const people = (code: number) => 2 ** (code / 14) - 1;
/** The volume byte for so many people a weekday. */
export const volumeCode = (n: number) => Math.min(255, Math.max(0, Math.round(14 * Math.log2(1 + Math.max(0, n)))));
/** A tile's origin in the map's frame, [east, south]: its centre, as for the ground and building tiles. */
export const origin = (tx: number, ty: number): [number, number] => [tx * TILE + TILE / 2, -(ty * TILE + TILE / 2)];

/** A link across tiles: its tile and its id, `3_-2:1234`. */
export const linkRef = (tx: number, ty: number, id: number) => `${tx}_${ty}:${id}`;

/** Whether end `endA` (0 the start, 1 the end) of link `a` and end `endB` of link `b` are one node: the same key and the same
 *  point, east, height and south. The links may come from different tiles: vertices are sixteenths of a metre from origins on
 *  whole metres, so the same point compares exactly. */
export function sameNode(a: PLink, endA: 0 | 1, b: PLink, endB: 0 | 1): boolean {
  if (a.ends[endA] !== b.ends[endB]) return false;
  const p = a.line[endA ? a.line.length - 1 : 0], q = b.line[endB ? b.line.length - 1 : 0];
  return p[0] === q[0] && p[1] === q[1] && p[2] === q[2];
}

export interface PSections { v: Int16Array; n: Uint16Array; d: Uint8Array; e: Uint32Array; u: Uint32Array; w?: Uint8Array; r?: Uint8Array }

/** A decoded `p` tile: the sections as the codec gives them, with each link's first vertex, and typed links on request. */
export class PTile {
  readonly count: number;
  /** each link's first row in `v` (a row is four int16), and one past the last at [count] */
  readonly first: Uint32Array;
  readonly origin: [number, number];
  constructor(readonly s: PSections, readonly tx: number, readonly ty: number) {
    this.count = s.u.length; this.origin = origin(tx, ty); this.first = new Uint32Array(this.count + 1);
    for (let i = 0; i < this.count; i++) this.first[i + 1] = this.first[i] + s.n[i];
  }
  kind(i: number): PathKind { return KINDS[this.s.d[i * 8]] as PathKind; }
  week(i: number, mode: 'walk' | 'ride'): Week | undefined {
    const w = mode === 'walk' ? this.s.w : this.s.r; if (!w) return undefined;
    return { volume: w[i * 4], class: w[i * 4 + 1], tide: w[i * 4 + 2], basis: BASES[w[i * 4 + 3] & 3], source: w[i * 4 + 3] >> 2 };
  }
  link(i: number): PLink {
    const { d, e, u, v } = this.s, a = i * 8, [ox, os] = this.origin, bit = (b: number) => ((d[a + 1] >> b) & 1) === 1, line: PLink['line'] = [];
    for (let r = this.first[i]; r < this.first[i + 1]; r++) line.push([ox + v[r * 4] / Q, v[r * 4 + 1] / Q, os + v[r * 4 + 2] / Q, v[r * 4 + 3] / QA]);
    const out: PLink = {
      id: u[i], kind: this.kind(i), walk: bit(0), ride: bit(1), oneway: bit(2), mapped: (d[a + 2] & 3) as 0 | 1 | 2,
      width: d[a + 4] ? d[a + 4] / QA : null, grade: (d[a + 5] << 24) >> 24, lit: bit(3), sealed: bit(4), bridge: bit(5), tunnel: bit(6), push: bit(7),
      beside: d[a + 3] ? { class: d[a + 3] - 1, side: SIDES[(d[a + 2] >> 4) & 3] as Side } : null,
      crossing: CROSSINGS[(d[a + 2] >> 2) & 3], ends: [e[i * 2], e[i * 2 + 1]], nodes: [NODES[d[a + 6] & 3], NODES[(d[a + 6] >> 2) & 3]], line,
    };
    const w = this.week(i, 'walk'), r = this.week(i, 'ride'); if (w) out.walkWeek = w; if (r) out.rideWeek = r;
    return out;
  }
  links(): PLink[] { return Array.from({ length: this.count }, (_, i) => this.link(i)); }
}

/** Checks a `p` tile's sections, as `decodeTile` returns them, against the contract and wraps them. Throws on a tile that is
 *  not one: a missing or mistyped section, lengths that disagree, or a byte outside its range. */
export function readPTile(s: Record<string, unknown>, tx: number, ty: number): PTile {
  const want = { v: Int16Array, n: Uint16Array, d: Uint8Array, e: Uint32Array, u: Uint32Array } as const;
  for (const [k, T] of Object.entries(want)) if (!(s[k] instanceof T)) throw new Error(`p tile ${tx}_${ty}: section ${k} is missing or not ${T.name}`);
  for (const k of ['w', 'r']) if (s[k] !== undefined && !(s[k] instanceof Uint8Array)) throw new Error(`p tile ${tx}_${ty}: section ${k} is not Uint8Array`);
  const p = s as unknown as PSections, n = p.u.length;
  let rows = 0; for (let i = 0; i < n; i++) { if (p.n[i] < 2) throw new Error(`p tile ${tx}_${ty}: link ${i} has ${p.n[i]} vertices`); rows += p.n[i]; }
  const bad = [p.n.length !== n && 'n', p.d.length !== n * 8 && 'd', p.e.length !== n * 2 && 'e', p.v.length !== rows * 4 && 'v', p.w && p.w.length !== n * 4 && 'w', p.r && p.r.length !== n * 4 && 'r'].filter(Boolean);
  if (bad.length) throw new Error(`p tile ${tx}_${ty}: sections ${bad.join(', ')} disagree with ${n} links`);
  for (let i = 0; i < n; i++) { const k = p.d[i * 8]; if (k < 1 || k >= KINDS.length) throw new Error(`p tile ${tx}_${ty}: link ${i} has kind ${k}`); }
  return new PTile(p, tx, ty);
}
