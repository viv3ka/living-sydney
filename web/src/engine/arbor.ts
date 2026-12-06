import * as THREE from 'three';
import { FORM_KEYS } from './species.ts';

/**
 * Trees grown from a seed: for each form a few drawings (variants), each a trunk that forks into limbs, branches and twigs,
 * with a clump of foliage at the end of each twig. The habits follow EUCLID's (Eucalypts of Australia, "Learn about
 * eucalypts": habit): a tree is single-stemmed, its crown on a trunk; a mallee or a shrub is many-stemmed from the ground;
 * a mallet's branches rise steeply, a marlock's spread and are leafy almost to the ground. The conifers and the palm carry a
 * leader to the top.
 *
 * A variant is grown at height 1 and then drawn to fit: across, its foliage's furthest reach from the trunk is 1; up, its top
 * is 1. A tree of the city stretches it to its own height and crown. Up close the nearest trees draw a variant whole
 * (`arborGeometry`). Further off a tree is drawn as four clumps on three limbs (trees.ts), and those four clumps are the
 * variant's foliage gathered into four (`summary`), so that a tree keeps its masses where they were as it passes from one
 * level to the other. Which variant a tree is, `variantOf`, comes of the same sum in the page and in the shader.
 */
export type V3 = [number, number, number];
/** a branch: its points from base to tip and its radius at each */
export interface Limb { pts: V3[]; rad: number[] }
/** a clump of foliage: its centre, its radii (across, up, across) and how far its rim hangs */
export interface Clump { c: V3; r: V3; hang: number; bell?: boolean }
/** `aspect`: the variant's height over its foliage's reach across, as grown, by which a height in it is a width */
export interface Grown { wood: Limb[]; fronds: Limb[]; clumps: Clump[]; fork: number; base: number; aspect: number }

interface Habit {
  /** the crown's radius over the tree's height, as grown */
  aspect: number;
  /** stems from the ground: 1 a tree; more a mallee's or a shrub's, which spread at limbAngle */
  stems: number;
  /** where the trunk ends in limbs; for a leader, where its whorls begin */
  fork: number; leader?: boolean;
  /** limbs at the fork: how many, their angle from upright (degrees), and how far their ends reach (share of the crown's radius) */
  limbs: [number, number]; limbAngle: [number, number]; reach: number;
  /** each branch's children: how many, their angle from it, their length over its, and how many levels below the limbs */
  kids: [number, number]; kidAngle: [number, number]; ratio: number; depth: number;
  /** how a branch turns as it grows, per unit of length: up (+) or down (-); the twigs' own */
  bend: number; twigBend: number;
  /** a clump: radius (share of the crown's radius), height over width, how far its rim hangs, extra clumps along each twig,
   *  how many clumps gather at a twig's end into one mass, and how far below the end the mass hangs (in its radii) */
  leaf: number; flat: number; hang: number; along: number; tuft: [number, number]; drop: number;
  /** how much a branch wanders from straight at each of its joints (radians) */
  kink: number;
  /** clumps along the stems and limbs too, not only the twigs (a shrub's, leafy almost to the ground) */
  leafy?: boolean;
  /** each clump a bell, a low cap over a skirt that hangs open below it (a weeping tree's) */
  bell?: boolean;
  /** a crown that leaves sky between its masses (a gum's, a weeping tree's), whose clumps further off are drawn smaller */
  sparse?: boolean;
  /** the trunk's radius at its foot, a share of the tree's height */
  trunk: number;
  /** a leader's whorls: how many, branches in each, how much shorter they grow toward the top (1 a cone, 0 a column) */
  whorls?: number; whorlN?: [number, number]; cone?: number;
  /** a palm's fronds */
  fronds?: number;
}
const H = (h: Partial<Habit>): Habit => ({
  aspect: 0.35, stems: 1, fork: 0.35, limbs: [3, 4], limbAngle: [25, 40], reach: 0.6, kids: [2, 3], kidAngle: [25, 40], ratio: 0.62, depth: 2,
  bend: 0.3, twigBend: 0.2, leaf: 0.2, flat: 0.75, hang: 0, along: 0, tuft: [1, 1], drop: 0, kink: 0.18, trunk: 0.03, ...h,
});
/**
 * The habits. `open`, a gum: a tall trunk forking into three or four limbs that rise and spread, each dividing twice, the
 * clumps at the twigs' ends apart with sky between, the crown uneven and widest near its top. `spreading`, a fig or an
 * angophora: a short thick trunk, five or six limbs low and wide, dense clumps that close into a dome. `weeping`: limbs that
 * arch out and twigs that hang, the clumps long and hanging. `round` and `oval`: a full crown of many limbs and clumps.
 * `vase`: limbs rising steeply from a low fork and spreading at the top. `conical`, `columnar`, `tiered`: a leader with
 * whorls of short branches, shorter toward the top for a cone, flat tiers for a Norfolk Island pine. `palm`: a trunk and a
 * head of arching fronds. `shrub`: a mallee's or a shrub's stems from the ground, leafy almost to it.
 */
export const HABITS: Record<string, Habit> = {
  open: H({ sparse: true, aspect: 0.42, fork: 0.4, limbs: [3, 5], limbAngle: [42, 68], reach: 0.66, kids: [2, 3], kidAngle: [24, 44], ratio: 0.56, depth: 2, bend: 0.55, twigBend: -0.25, kink: 0.3, leaf: 0.16, flat: 0.72, hang: 0.45, tuft: [2, 3], along: 1, trunk: 0.034 }),
  spreading: H({ aspect: 0.5, fork: 0.22, limbs: [4, 6], limbAngle: [55, 76], reach: 0.75, kids: [2, 3], kidAngle: [25, 40], ratio: 0.6, bend: 0.4, twigBend: 0.2, kink: 0.25, leaf: 0.22, flat: 0.7, tuft: [1, 2], along: 1, trunk: 0.055 }),
  weeping: H({ sparse: true, aspect: 0.42, fork: 0.3, limbs: [3, 5], limbAngle: [40, 62], reach: 0.7, kids: [2, 3], kidAngle: [30, 50], ratio: 0.6, bend: 0.5, twigBend: -1.6, leaf: 0.17, flat: 1, hang: 0, bell: true, drop: 0.2, tuft: [1, 2], along: 1, trunk: 0.03 }),
  round: H({ aspect: 0.37, fork: 0.3, limbs: [4, 5], limbAngle: [28, 48], reach: 0.55, kids: [2, 3], kidAngle: [28, 45], ratio: 0.62, bend: 0.3, leaf: 0.27, flat: 0.85, along: 1, trunk: 0.03 }),
  oval: H({ aspect: 0.29, fork: 0.28, limbs: [3, 5], limbAngle: [18, 32], reach: 0.5, kids: [2, 3], kidAngle: [22, 36], ratio: 0.64, bend: 0.3, leaf: 0.3, flat: 1, along: 1, trunk: 0.03 }),
  vase: H({ aspect: 0.4, fork: 0.24, limbs: [3, 5], limbAngle: [22, 32], reach: 0.6, kids: [2, 3], kidAngle: [18, 30], ratio: 0.6, bend: 0.05, leaf: 0.27, flat: 0.75, trunk: 0.03 }),
  conical: H({ aspect: 0.3, fork: 0.12, leader: true, whorls: 8, whorlN: [3, 4], cone: 1, limbAngle: [70, 82], bend: 0.4, leaf: 0.22, flat: 0.75, trunk: 0.028 }),
  columnar: H({ aspect: 0.16, fork: 0.08, leader: true, whorls: 8, whorlN: [3, 4], cone: 0.25, limbAngle: [30, 45], bend: 0.6, leaf: 0.32, flat: 1.1, trunk: 0.03 }),
  tiered: H({ aspect: 0.3, fork: 0.15, leader: true, whorls: 7, whorlN: [5, 6], cone: 0.85, limbAngle: [80, 88], bend: 0.15, leaf: 0.17, flat: 0.32, trunk: 0.022 }),
  palm: H({ aspect: 0.26, fork: 0.84, leader: true, fronds: 14, trunk: 0.022 }),
  shrub: H({ aspect: 0.55, stems: 5, fork: 0, limbs: [3, 5], limbAngle: [12, 42], reach: 0.6, kids: [2, 3], kidAngle: [25, 45], ratio: 0.62, depth: 1, bend: 0.2, leaf: 0.26, flat: 0.85, along: 1, leafy: true, trunk: 0.03 }),
};
HABITS.ball = HABITS.round;
/** whether a form's clumps are gathered in order up its trunk (a conifer's) rather than round it */
export const stackedForm = (k: string) => !!HABITS[k]?.leader && !HABITS[k]?.fronds;
/** Drawings of each form. */
export const VARIANTS = 4;

// ---- a seeded generator ----
function rng(seed: number) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
/** two directions square to d and to each other */
function basis(d: V3): [V3, V3] { const u = norm(cross(Math.abs(d[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0], d)); return [u, cross(d, u)]; }
/** d turned by `a` radians away from itself, toward azimuth `phi` about it */
function turn(d: V3, a: number, phi: number): V3 { const [u, v] = basis(d); return norm(add(add([0, 0, 0], d, Math.cos(a)), add(add([0, 0, 0], u, Math.cos(phi)), v, Math.sin(phi)), Math.sin(a))); }
const DEG = Math.PI / 180;

/** Grow variant `v` of form `key`. */
export function grow(key: string, v: number): Grown {
  const h = HABITS[key] ?? HABITS.round, R = rng(0x9e3779b9 ^ Math.imul(FORM_KEYS.indexOf(key) + 1, 0x85ebca6b) ^ Math.imul(v + 1, 0xc2b2ae35));
  const rand = (a: number, b: number) => a + (b - a) * R(), irand = (a: number, b: number) => Math.floor(rand(a, b + 0.999));
  const g: Grown = { wood: [], fronds: [], clumps: [], fork: h.fork, base: 1, aspect: 1 };
  const Rt = h.aspect;
  const clump = (c: V3, s: number) => g.clumps.push({ c, r: [s * Rt * rand(0.85, 1.15), s * Rt * h.flat * rand(0.85, 1.15), s * Rt * rand(0.85, 1.15)], hang: h.hang, bell: h.bell });
  /** a branch from p along d, `l` long, `r` thick at its foot; `lev` levels below the limbs */
  const branch = (p: V3, d: V3, l: number, r: number, lev: number) => {
    const n = lev === 0 ? 3 : lev < h.depth ? 2 : 1, pts: V3[] = [p], rad = [r]; let q = p, dir = d;
    const bend = lev >= h.depth ? h.twigBend : h.bend;
    for (let s = 1; s <= n; s++) {
      dir = norm(add(turn(dir, rand(0, h.kink), rand(0, 6.283)), [0, bend * (l / n), 0]));
      q = add(q, dir, l / n); pts.push(q); rad.push(r * (1 - (0.4 * s) / n));
    }
    g.wood.push({ pts, rad });
    const tip = rad[rad.length - 1];
    if (lev >= h.depth) {
      // the twig's end: a mass of one or more clumps, hanging below it as far as `drop`
      const nt = irand(...h.tuft), r1 = h.leaf * Rt;
      for (let t = 0; t < nt; t++) {
        const s1 = h.leaf * (t ? rand(0.6, 0.9) : rand(0.8, 1.2)), a = rand(0, 6.283), off: V3 = t ? [Math.cos(a) * r1 * rand(0.5, 0.9), rand(-0.6, 0.2) * r1 * h.flat, Math.sin(a) * r1 * rand(0.5, 0.9)] : [0, 0, 0];
        clump(add(add(q, off), [0, -h.drop * s1 * Rt * h.flat, 0]), s1);
      }
      for (let a = 0; a < h.along; a++) { const t = h.along > 1 ? rand(0.12, 0.75) : rand(0.35, 0.7), m = add(p, add(q, p, -1), t); clump(m, h.leaf * rand(0.65, 0.85)); }
      return;
    }
    if (h.leafy) for (let a = 0; a < 2; a++) { const t = rand(0.3, 0.9), m = add(p, add(q, p, -1), t); clump(m, h.leaf * rand(0.7, 0.95)); }
    const k = irand(...h.kids), phi0 = rand(0, 6.283);
    for (let i = 0; i < k; i++) {
      const phi = phi0 + (i / k) * 6.283 + rand(-0.4, 0.4), from = i === 0 ? q : pts[Math.max(1, pts.length - 2)];
      branch(from, turn(dir, rand(...h.kidAngle) * DEG, phi), l * h.ratio * rand(0.85, 1.15), tip / Math.sqrt(k) * 1.1, lev + 1);
    }
  };
  if (h.fronds) {
    // a palm: a trunk leaning a little, and a head of fronds that arch out and down
    const top: V3 = [rand(-0.03, 0.03), h.fork, rand(-0.03, 0.03)], mid: V3 = [top[0] * 0.4 + rand(-0.01, 0.01), h.fork * 0.5, top[2] * 0.4];
    g.wood.push({ pts: [[0, 0, 0], mid, top], rad: [h.trunk, h.trunk * 0.85, h.trunk * 0.8] });
    for (let i = 0; i < h.fronds; i++) {
      const phi = (i / h.fronds) * 6.283 * 2.618, el = rand(15, 105) * DEG, L = Rt * rand(0.95, 1.15), pts: V3[] = [top], rad = [0.06 * Rt];
      let q = top, dir: V3 = [Math.sin(el) * Math.cos(phi), Math.cos(el), Math.sin(el) * Math.sin(phi)];
      for (let s = 1; s <= 4; s++) { dir = norm(add(dir, [0, -0.55, 0])); q = add(q, dir, L / 4); pts.push(q); rad.push(0.06 * Rt * (1 - s / 5)); }
      g.fronds.push({ pts, rad });
    }
    g.base = h.fork - 0.1;
  } else if (h.leader) {
    // a leader to the top, with whorls of branches, shorter toward the top for a cone
    const top: V3 = [rand(-0.01, 0.01), 1, rand(-0.01, 0.01)];
    g.wood.push({ pts: [[0, 0, 0], [0, 0.5, 0], top], rad: [h.trunk, h.trunk * 0.6, h.trunk * 0.15] });
    const W = h.whorls ?? 6;
    for (let w = 0; w < W; w++) {
      const y = h.fork + ((1 - h.fork) * (w + 0.5)) / W * 0.95, t = (y - h.fork) / (1 - h.fork), n = irand(...(h.whorlN ?? [3, 4])), phi0 = rand(0, 6.283);
      const L = Rt * (1 - (h.cone ?? 1) * t) * rand(0.9, 1.1) + Rt * 0.08;
      for (let i = 0; i < n; i++) {
        const el = rand(...h.limbAngle) * DEG, phi = phi0 + (i / n) * 6.283 + rand(-0.3, 0.3), d: V3 = [Math.sin(el) * Math.cos(phi), Math.cos(el), Math.sin(el) * Math.sin(phi)];
        const p: V3 = [top[0] * y, y, top[2] * y], q = add(add(p, d, L), [0, h.bend * L * 0.3, 0]);
        g.wood.push({ pts: [p, q], rad: [h.trunk * 0.35 * (1 - t * 0.6), h.trunk * 0.1] });
        clump(add(p, add(q, p, -1), 0.75), h.leaf * (1 - (h.cone ?? 1) * t * 0.5) * rand(0.9, 1.1));
        if (L > Rt * 0.45) clump(add(p, add(q, p, -1), 0.35), h.leaf * 0.8 * (1 - (h.cone ?? 1) * t * 0.5));
      }
    }
    clump([top[0], 1 - h.leaf * Rt * 0.6, top[2]], h.leaf * 0.7);
  } else {
    // a tree's trunk, or a mallee's stems, and the limbs
    const stems = h.stems;
    for (let st = 0; st < stems; st++) {
      let foot: V3 = [0, 0, 0], up: V3 = [0, 1, 0], fork = h.fork;
      if (stems > 1) { const phi = (st / stems) * 6.283 + rand(-0.4, 0.4), a = rand(...h.limbAngle) * DEG; up = [Math.sin(a) * Math.cos(phi), Math.cos(a), Math.sin(a) * Math.sin(phi)]; foot = [up[0] * 0.02, 0, up[2] * 0.02]; }
      if (fork > 0.01) {
        // the trunk, a little out of true, in three pieces
        const lean = turn([0, 1, 0], rand(0, 4) * DEG, rand(0, 6.283)), pts: V3[] = [foot], rad = [h.trunk];
        let q = foot; for (let s = 1; s <= 3; s++) { q = add(q, turn(lean, rand(0, 3) * DEG, rand(0, 6.283)), fork / 3); pts.push(q); rad.push(h.trunk * (1 - 0.25 * (s / 3))); }
        g.wood.push({ pts, rad }); foot = q;
      }
      const n = stems > 1 ? 1 : irand(...h.limbs), phi0 = rand(0, 6.283), r0 = stems > 1 ? h.trunk * 0.7 : (h.trunk * 0.75) / Math.sqrt(n) * 1.2;
      for (let i = 0; i < n; i++) {
        const a = stems > 1 ? 0 : rand(...h.limbAngle) * DEG, phi = phi0 + (i / n) * 6.283 + rand(-0.35, 0.35);
        const d: V3 = stems > 1 ? up : [Math.sin(a) * Math.cos(phi), Math.cos(a), Math.sin(a) * Math.sin(phi)];
        const horiz = Math.max(0.25, Math.hypot(d[0], d[2])), L = Math.min((h.reach * Rt) / horiz, ((1 - foot[1]) * 0.75) / Math.max(0.3, d[1]));
        branch(foot, d, L, r0, 0);
      }
    }
  }
  // fit: the foliage's reach across is 1, the top is 1
  // (across, the reach of most of the foliage: nine clumps in ten, or the furthest's 0.85 if that is more)
  let top = 0, across = 0; const reach = g.clumps.map((c) => Math.hypot(c.c[0], c.c[2]) + Math.max(c.r[0], c.r[2])).sort((a, b) => a - b);
  if (reach.length) across = Math.max(reach[Math.floor(reach.length * 0.9)] ?? 0, reach[reach.length - 1] * 0.85);
  for (const c of g.clumps) top = Math.max(top, c.c[1] + c.r[1]);
  for (const f of g.fronds) for (const p of f.pts) { top = Math.max(top, p[1] + 0.02); across = Math.max(across, Math.hypot(p[0], p[2]) + 0.03); }
  for (const w of g.wood) for (const p of w.pts) top = Math.max(top, p[1]);
  const sx = 1 / across, sy = 1 / top, fit = (p: V3): V3 => [p[0] * sx, p[1] * sy, p[2] * sx];
  for (const w of [...g.wood, ...g.fronds]) { w.pts = w.pts.map(fit); w.rad = w.rad.map((r) => r * sx); }
  for (const c of g.clumps) { c.c = fit(c.c); c.r = [c.r[0] * sx, c.r[1] * sy, c.r[2] * sx]; }
  g.fork = Math.min(1, g.fork * sy); g.aspect = top / across; g.base = g.clumps.length ? Math.max(0, Math.min(...g.clumps.map((c) => c.c[1] - c.r[1]))) : g.base * sy;
  return g;
}

/** A tree's own number: a sum over its place in its tile (the raw int16s of `inst`), in integers, so that the page and the
 *  shader (TREE_HASH_GLSL) agree to the bit. Bits 8 up give its variant, bits 20 up whether a tree of row 0 is a conifer,
 *  the low ten its bearing. */
export function treeHash(x: number, y: number, z: number): number {
  const h = (Math.imul(x + 32768, 73856093) ^ Math.imul(y + 32768, 19349663) ^ Math.imul(z + 32768, 83492791)) >>> 0;
  return Math.imul(h ^ (h >>> 15), 0x2c1b3c6d) >>> 0;
}
export const variantOf = (h: number) => (h >>> 8) % VARIANTS;
export const coneOf = (h: number) => (h >>> 20) % 7 === 0;
export const TREE_HASH_GLSL = /* glsl */ `
uint treeHash(vec3 I){ uvec3 u=uvec3(ivec3(I)+32768); uint h=(u.x*73856093u)^(u.y*19349663u)^(u.z*83492791u); return (h^(h>>15u))*0x2c1b3c6du; }`;

/**
 * The four clumps a tree is drawn as from further off: the variant's clumps gathered into four by where they stand (k-means),
 * the highest group last, the other three in order round the trunk; a conifer's piled up it in order. Each is its centre, its
 * radius across (to the edge of its furthest clump, or of four in five for a sparse crown) and its half-height. Laid out for
 * the texture `arborTexture` reads.
 */
export function summary(g: Grown, stacked: boolean, sparse = false): number[] { return gather(g, stacked, sparse).T; }
/** The summary, and which of its four clumps each of the variant's clumps and then each of its fronds went into. */
export function gather(g: Grown, stacked: boolean, sparse = false): { T: number[]; of: number[] } {
  const pts = g.clumps.map((c) => ({ c: c.c, w: c.r[0] * c.r[1] * c.r[2], r: c.r }));
  for (const f of g.fronds) { const m = f.pts[2]; pts.push({ c: m, w: 0.001, r: [0.25, 0.12, 0.25] }); }
  const K = 4; let cen: V3[] = [];
  if (stacked) { const ys = pts.map((p) => p.c[1]).sort((a, b) => a - b); cen = [0, 1, 2, 3].map((i) => [0, ys[Math.min(ys.length - 1, Math.floor(((i + 0.5) / 4) * ys.length))], 0] as V3); }
  else {
    const topP = pts.reduce((a, b) => (b.c[1] > a.c[1] ? b : a), pts[0]);
    for (let i = 0; i < 3; i++) { const a = (i / 3) * 6.283; cen.push([Math.cos(a) * 0.6, 0.6, Math.sin(a) * 0.6]); }
    cen.push([topP.c[0] * 0.3, topP.c[1], topP.c[2] * 0.3]);
  }
  let grp = pts.map(() => 0);
  for (let it = 0; it < 12; it++) {
    grp = pts.map((p) => { let b = 0, bd = Infinity; cen.forEach((c, j) => { const d = stacked ? Math.abs(p.c[1] - c[1]) : Math.hypot(p.c[0] - c[0], (p.c[1] - c[1]) * 1.5, p.c[2] - c[2]); if (d < bd) { bd = d; b = j; } }); return b; });
    cen = cen.map((c, j) => { const m = pts.filter((_, i) => grp[i] === j); if (!m.length) return c; const W = m.reduce((a, p) => a + p.w, 0) || 1; return [0, 1, 2].map((k) => m.reduce((a, p) => a + p.c[k] * p.w, 0) / W) as V3; });
  }
  const out = cen.map((c, j) => {
    const m = pts.filter((_, i) => grp[i] === j);
    if (!m.length) return { c, s: 0.05, e: 0.03 };
    // to the edge of its furthest clump; a sparse crown's, which leaves sky between its clumps, to the edge of four in five,
    // since one drawn to the furthest would be fuller than they are
    const q = (v: number[]) => { v.sort((a, b) => a - b); return v[Math.min(v.length - 1, Math.floor(v.length * (sparse ? 0.8 : 1)))]; };
    const s = q(m.map((p) => Math.hypot(p.c[0] - c[0], p.c[2] - c[2]) * 0.8 + p.r[0]));
    const e = q(m.map((p) => Math.abs(p.c[1] - c[1]) * 0.8 + p.r[1]));
    return { c, s, e };
  });
  let order: number[];
  if (stacked) order = [0, 1, 2, 3].sort((a, b) => out[a].c[1] - out[b].c[1]);
  else { const top = [0, 1, 2, 3].reduce((a, b) => (out[b].c[1] > out[a].c[1] ? b : a), 0), rest = [0, 1, 2, 3].filter((j) => j !== top).sort((a, b) => Math.atan2(out[a].c[2], out[a].c[0]) - Math.atan2(out[b].c[2], out[b].c[0])); order = [...rest, top]; }
  const T = [g.fork, g.base, g.wood[0]?.rad[0] ?? 0.02, g.aspect];
  for (const j of order) T.push(out[j].c[0], out[j].c[1], out[j].c[2], out[j].s);
  for (const j of order) T.push(out[j].e, 0, 0, 0);
  return { T, of: grp.map((j) => order.indexOf(j)) };
}

/** Every variant of every form, grown once. */
export const GROWN: Grown[][] = FORM_KEYS.map((k) => Array.from({ length: VARIANTS }, (_, v) => grow(k, v)));
/** Each variant's summary, one row of nine texels per variant: (fork, base, trunk's radius, aspect), then four clumps'
 *  (x, y, z, radius), then their half-heights. Row form × VARIANTS + variant. */
export const arborTexture = (() => {
  const W = 9, d = new Float32Array(W * FORM_KEYS.length * VARIANTS * 4);
  FORM_KEYS.forEach((k, f) => GROWN[f].forEach((g, v) => d.set(summary(g, stackedForm(k), !!HABITS[k]?.sparse), (f * VARIANTS + v) * W * 4)));
  const t = new THREE.DataTexture(d, W, FORM_KEYS.length * VARIANTS, THREE.RGBAFormat, THREE.FloatType); t.magFilter = t.minFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
})();

/**
 * A variant drawn whole: each branch a tube of four sides (three for the twigs), each clump an icosahedron with its corners
 * jittered and its rim hanging, each frond a tube of three. Attributes: position (fitted, as above), normal (in fitted space,
 * which the shader takes to the tree's own proportions), `part` (0 wood, 1 foliage), `shade` (how far up its clump a
 * foliage vertex is, 0 to 1; up the tree for wood), `ctr` (a foliage vertex's clump's centre, about which a young tree's
 * clumps grow; for wood the vertex itself) and `grp`, which of the four clumps of the summary it belongs to (4 the trunk):
 * the piece of the tree that gives way to that clump, as a whole, when the tree passes from one level to the other.
 */
export function arborGeometry(g: Grown, seed: number, stacked = false, sparse = false): THREE.BufferGeometry {
  const pos: number[] = [], nor: number[] = [], part: number[] = [], shade: number[] = [], ctr: number[] = [], grp: number[] = [], idx: number[] = []; const R = rng(seed);
  const { of } = gather(g, stacked, sparse), nc = g.clumps.length;
  // a branch belongs with the clump nearest its tip; the trunk (and a shrub's stems, which start at the ground) to itself
  const near = (p: V3) => { let b = 0, bd = Infinity; g.clumps.forEach((c, i) => { const d = Math.hypot(c.c[0] - p[0], c.c[1] - p[1], c.c[2] - p[2]); if (d < bd) { bd = d; b = i; } }); return nc ? of[b] : 4; };
  let gi = 4;
  const tube = (l: Limb, sides: number, p: number) => {
    const b = pos.length / 3, rot = R() * 6.283;
    for (let i = 0; i < l.pts.length; i++) {
      const a = l.pts[i], d = norm(add(l.pts[Math.min(i + 1, l.pts.length - 1)], l.pts[Math.max(i - 1, 0)], -1)), [u, v] = basis(d);
      for (let s = 0; s < sides; s++) { const t = rot + (s / sides) * 6.283, n = add(add([0, 0, 0], u, Math.cos(t)), v, Math.sin(t)); const q = add(a, n, l.rad[i]); pos.push(...q); ctr.push(...q); nor.push(...n); part.push(p); shade.push(a[1]); grp.push(gi); }
    }
    for (let i = 0; i + 1 < l.pts.length; i++) for (let s = 0; s < sides; s++) { const a0 = b + i * sides + s, a1 = b + i * sides + ((s + 1) % sides), b0 = a0 + sides, b1 = a1 + sides; idx.push(a0, b0, a1, a1, b0, b1); }
  };
  g.wood.forEach((w, i) => { gi = i === 0 || w.pts[0][1] < 0.001 ? 4 : near(w.pts[w.pts.length - 1]); tube(w, w.rad[0] > 0.012 ? 4 : 3, 0); });
  g.fronds.forEach((f, i) => { gi = of[nc + i] ?? 4; tube(f, 3, 1); });
  // crown's centre and extent, for the clumps' normals
  const cs = g.clumps, cc: V3 = cs.length ? [0, cs.reduce((a, c) => a + c.c[1], 0) / cs.length, 0] : [0, 0.6, 0], ce: V3 = [1, Math.max(0.2, 1 - g.base) * 0.5, 1];
  const c5 = 1 / Math.sqrt(5), s5 = 2 / Math.sqrt(5), ico: V3[] = [[0, 1, 0]];
  for (let k = 0; k < 5; k++) ico.push([Math.cos((k * 2 * Math.PI) / 5) * s5, c5, Math.sin((k * 2 * Math.PI) / 5) * s5]);
  for (let k = 0; k < 5; k++) ico.push([Math.cos(((k + 0.5) * 2 * Math.PI) / 5) * s5, -c5, Math.sin(((k + 0.5) * 2 * Math.PI) / 5) * s5]);
  ico.push([0, -1, 0]);
  const tris: number[][] = []; for (let k = 0; k < 5; k++) { const u = 1 + k, u1 = 1 + ((k + 1) % 5), l = 6 + k, l1 = 6 + ((k + 1) % 5); tris.push([0, u1, u], [u, u1, l], [u1, l1, l], [11, l, l1]); }
  for (const t of tris) { const [a, b, d] = t.map((i) => ico[i]), n = cross(add(b, a, -1), add(d, a, -1)); if (n[0] * (a[0] + b[0] + d[0]) + n[1] * (a[1] + b[1] + d[1]) + n[2] * (a[2] + b[2] + d[2]) < 0) [t[1], t[2]] = [t[2], t[1]]; }
  cs.forEach((c, ci) => {
    const b = pos.length / 3, rot = R() * 6.283, nc = norm([(c.c[0] - cc[0]) / ce[0], (c.c[1] - cc[1]) / ce[1], (c.c[2] - cc[2]) / ce[2]]);
    for (const p of ico) {
      const j = 0.8 + 0.4 * R(), x = (p[0] * Math.cos(rot) - p[2] * Math.sin(rot)) * j, z = (p[0] * Math.sin(rot) + p[2] * Math.cos(rot)) * j, ring = Math.hypot(p[0], p[2]) * 1.118;
      let y = p[1] * j; if (c.hang) y -= ring * c.hang * (p[1] < 0 ? 1.4 : 0.6);
      // a bell: a low cap, the upper ring just below it, the lower ring hanging far down and out, the foot drawn up inside
      if (c.bell) y = p[1] > 0.9 ? 0.45 : p[1] > 0 ? 0.2 * j : p[1] > -0.9 ? -1.15 * j : -0.55;
      const wx = c.bell ? (p[1] > 0.9 ? 0 : p[1] > 0 ? 0.85 : p[1] > -0.9 ? 1.15 : 0.45) : 1;
      const o: V3 = [x * c.r[0] * wx, y * c.r[1], z * c.r[2] * wx], n = norm(add(norm([o[0] / (c.r[0] * c.r[0]), o[1] / (c.r[1] * c.r[1]), o[2] / (c.r[2] * c.r[2])]), nc, 0.7));
      pos.push(...add(c.c, o)); ctr.push(...c.c); nor.push(...n); part.push(1); shade.push(Math.max(0, Math.min(1, p[1] * 0.5 + 0.5))); grp.push(of[ci]);
    }
    for (const t of tris) idx.push(b + t[0], b + t[1], b + t[2]);
  });
  const r = new THREE.BufferGeometry();
  r.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); r.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  r.setAttribute('part', new THREE.Float32BufferAttribute(part, 1)); r.setAttribute('shade', new THREE.Float32BufferAttribute(shade, 1)); r.setAttribute('ctr', new THREE.Float32BufferAttribute(ctr, 3)); r.setAttribute('grp', new THREE.Float32BufferAttribute(grp, 1)); r.setIndex(idx);
  return r;
}
/** Every variant's mesh, built when first asked for. */
let meshes: THREE.BufferGeometry[][] | null = null;
export const arborMeshes = () => (meshes ??= GROWN.map((vs, f) => vs.map((g, v) => arborGeometry(g, f * 97 + v * 13 + 1, stackedForm(FORM_KEYS[f]), !!HABITS[FORM_KEYS[f]]?.sparse))));
