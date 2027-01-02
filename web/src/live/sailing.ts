import { B, hull, lights, loft, rgb, type V3 } from './shape.ts';

/** Sailing vessels, as models.ts draws the rest: forward is -Z, the water at y 0, metres, x = 0 down the middle. The origin is the
 *  middle of the length overall, bowsprit and all, which is what AIS measures and the server places. */
/** A round spar or rope from a to c, r0 thick at a and r1 at c. */
function spar(b: B, a: V3, c: V3, r0: number, r1: number, hex: string, seg = 5) {
  const d = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], l = Math.hypot(...d) || 1, u = Math.abs(d[1]) / l > 0.9 ? [1, 0, 0] : [0, 1, 0];
  const cross = (p: V3, q: V3) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]], p = cross(d, u), pl = Math.hypot(...p), P = p.map((v) => v / pl), Q = cross(d, P).map((v) => v / l);
  const ring = (o: V3, r: number) => Array.from({ length: seg }, (_, i) => { const t = (i / seg) * Math.PI * 2, x = Math.cos(t) * r, y = Math.sin(t) * r; return [0, 1, 2].map((k) => o[k] + P[k] * x + Q[k] * y); });
  loft(b, [ring(a, r0), ring(c, r1)], () => hex, seg > 3 ? { cap0: hex, cap1: hex } : {});
}
const ROPE = '#3b342c', rope = (b: B, a: V3, c: V3, r = 0.045) => spar(b, a, c, r, r, ROPE, 3);

/** A mast: its z at the deck; `truck`, its top above the water; `low`, where the lower mast gives way to the topmast and the top
 *  (a platform) is; its yards from the lowest up, [height, length], or none for a mast rigged fore and aft with a gaff and a boom. */
interface Mast { z: number; truck: number; low: number; yards?: [number, number][] }
interface Ship {
  /** the hull at the rail: the stem's z and the taffrail's, its beam, its rail above the water amidships and how much higher it is at the stem and the stern */
  stem: number; tail: number; W: number; F: number; up: number; aft: number;
  /** the end of the bowsprit and jib boom: z, y */
  sprit: [number, number]; masts: Mast[];
  /** the waist, the open deck between the forecastle and the poop, a bulwark below the rail: z from, z to, and how deep */
  waist: [number, number, number];
  hull: string; boot: string; lowmast: string; topmast: string;
}
/** An iron or wooden sailing ship's hull: a clipper bow raked out over the water, fine lines drawn in to a narrow stern that hangs over it, and
 *  the sheer of its rail. Gives back half its width, the height of its rail and that of its deck
 *  at any z. */
function shiphull(b: B, s: Ship) {
  const L = s.tail - s.stem, rake = L * 0.055, over = L * 0.075, clamp = (v: number) => Math.max(0, Math.min(1, v));
  const wide = (u: number, k: number) => Math.sin((Math.PI / 2) * clamp(u / (0.36 - 0.14 * k))) ** 0.85 * (1 - clamp((u - 0.68) / 0.32) ** 2 * (0.95 - 0.55 * k));
  const sheer = (u: number) => s.F + s.up * (1 - clamp(u / 0.6)) ** 2 + s.aft * clamp((u - 0.5) / 0.5) ** 2;
  // levels up the side as a share of its height, and how wide each is for its fineness: the keel, the bilge, the water, the paint's edge, a white line, the rail
  const lv: [number, number, string][] = [[-1, 0.12, s.boot], [-0.55, 0.9, s.boot], [0, 1, s.boot], [0.2, 1, s.hull], [0.8, 1, '#d9d5c8'], [0.835, 1, s.hull], [1, 1, '#8a6a45']];
  const at = (z: number) => clamp((z - s.stem) / L), [w0, w1, dip] = s.waist, a0 = at(w0), a1 = at(w1), low = (u: number) => (u > a0 && u < a1 ? dip : 0);
  const U = [0, 0.02, 0.05, 0.1, 0.16, 0.24, 0.36, 0.5, 0.66, 0.76, 0.85, 0.92, 0.97, 1, a0, a0 + 0.002, a1 - 0.002, a1].sort((p, q) => p - q);
  const rings = U.map((u) => { const side = lv.map(([k, w]) => { const q = Math.max(0, k), y = k < 0 ? k * 3 : k * sheer(u); return [(s.W / 2) * w * wide(u, q), y, s.stem + rake * (1 - q) ** 1.4 + u * (L - rake * (1 - q) ** 1.4 - over * (1 - q) ** 0.8)]; }), e = side[side.length - 1]; side.push([e[0] * 0.98, e[1] - low(u), e[2]]); return [...side, ...side.slice().reverse().map(([x, y, z]) => [-x, y, z])]; });
  const n = lv.length + 1, tone = (j: number) => (j >= n - 2 ? s.hull : lv[j][2]); loft(b, rings, (j) => (j === n - 1 || j === 2 * n - 1 ? '#b59a70' : tone(j < n ? j : 2 * n - 2 - j)), { cap1: s.hull });
  // inside the waist: the bulwarks, seen from the deck, and the faces of the forecastle and the poop
  rings.forEach((A, i) => { const C = rings[i + 1]; if (!C || !low(U[i]) || !low(U[i + 1])) return; for (const [p, q, x] of [[n - 2, n - 1, 99], [n + 1, n, -99]]) b.out([A[p], C[p], C[q], A[q]], rgb('#c9a865'), [x, A[p][1], A[p][2]]); });
  for (const [z, d] of [[w0, 1], [w1, -1]]) b.box(0, sheer(at(z)) - dip, z + d * 0.06, s.W * wide(at(z), 1) * 0.97, dip, 0.1, '#e9e4d6');
  return { half: (z: number) => (s.W / 2) * wide(at(z), 1), top: (z: number) => sheer(at(z)), deck: (z: number) => sheer(at(z)) - low(at(z)) };
}
const CANVAS = '#e6dfcd', BUFF = '#cfa652', VARNISH = '#6f4023';
/** The bowsprit, masts, yards, sails and standing rigging. `set`: under sail; otherwise every sail furled on its yard, as in port. */
function rig(b: B, s: Ship, h: ReturnType<typeof shiphull>, set: boolean) {
  const [sz, sy] = s.sprit, foot = [0, h.top(s.stem) - 0.1, s.stem + 2.5]; spar(b, foot, [0, sy, sz], 0.38, 0.13, VARNISH); // the bowsprit, black forward in some
  for (const x of [-1, 1]) rope(b, [0, sy, sz], [x * h.half(s.stem + 4), h.top(s.stem + 4) - 1, s.stem + 4]); rope(b, [0, sy - 0.2, sz + 1], [0, 0.8, s.stem + 3]);
  const way = (f: number) => [0, foot[1] + (sy - foot[1]) * f, foot[2] + (sz - foot[2]) * f], main = s.masts.reduce((a, m) => (m.truck > a.truck ? m : a));
  s.masts.forEach((m, i) => {
    const lean = (y: number) => m.z + y * 0.02, top = m.low, deck = h.deck(m.z) - 0.2, P = (y: number, x = 0) => [x, y, lean(y)], w = h.half(m.z), sq = m.yards, prev = s.masts[i - 1];
    spar(b, P(deck), P(top + 1.6), 0.34, 0.27, sq ? s.lowmast : s.topmast, 6); spar(b, P(top), P(m.truck), 0.2, 0.07, s.topmast); b.box(0, top, lean(top), sq ? 2.6 : 1.2, 0.16, 1.5, sq ? '#e8e3d6' : VARNISH);
    b.box(0, m.truck, lean(m.truck), 0.22, 0.22, 0.22, '#fff', { glow: m === main ? 6 : 0 });
    for (const x of [-1, 1]) { // the shrouds to the top, and the backstays to the heads of the masts above it
      for (let k = 0; k < 4; k++) rope(b, [x * w, h.top(m.z), lean(0) + 0.2 + k * 1.1], P(top, x * 0.9), 0.05);
      for (const [f, z] of [[0.55, 5], [0.95, 6.2]]) rope(b, [x * h.half(m.z + z), h.top(m.z + z), m.z + z], P(top + (m.truck - top) * f));
    }
    // the stays, forward and down: the fore mast's to the bowsprit, each other's to the foot of the one before
    for (const [f, t] of [[0, 0.15], [0.35, 0.6], [0.7, 0.85], [0.95, 1]]) { const y = top + (m.truck - top) * f, to = prev ? [0, prev.low * (0.35 + f * 0.9), prev.z + 0.4] : way(t); rope(b, P(y), to); }
    if (!prev) for (const [f, t] of [[0.35, 0.6], [0.7, 0.85], [0.95, 1]]) { // the headsails, hoisted on the stays or bundled on the boom
      const a = way(t), y = top + (m.truck - top) * f; if (set) b.fin([a, [0, a[1] + (y - a[1]) * 0.82, a[2] + (lean(y) - a[2]) * 0.82], [0.5 + t * 0.7, foot[1] + 1.2 + t, a[2] + (m.z - a[2]) * (0.9 - t * 0.5)]], CANVAS); else spar(b, [0, a[1] + 0.35, a[2] + 0.3], [0, a[1] + 0.1, a[2] + 2.6], 0.34, 0.16, CANVAS);
    }
    if (sq) sq.forEach(([y, l], k) => {
      const z = lean(y) - 0.45, X = l / 2, hex = k === 0 ? s.lowmast : s.topmast, r = k === 0 ? 0.24 : 0.17; spar(b, [-X, y, z], [0, y, z], r * 0.5, r, hex); spar(b, [0, y, z], [X, y, z], r, r * 0.5, hex);
      rope(b, [-X, y, z], P(y + Math.min(3, l * 0.16)), 0.035); rope(b, [X, y, z], P(y + Math.min(3, l * 0.16)), 0.035);
      if (!set) { spar(b, [-X * 0.9, y + 0.26, z], [X * 0.9, y + 0.26, z], 0.2, 0.2, CANVAS); return; }
      const [y0, l0] = k ? sq[k - 1] : [deck + 2.4, l], m0 = (y0 + 0.3 + y) / 2, x0 = k ? l0 / 2 : X, z0 = lean(y0) - 0.45, belly = -Math.min(1.4, (y - y0) * 0.25); // each square sail, from its yard down to the next, full of wind
      b.fin([[-X * 0.92, y, z], [X * 0.92, y, z], [(X + x0) * 0.46, m0, (z + z0) / 2 + belly], [-(X + x0) * 0.46, m0, (z + z0) / 2 + belly]], CANVAS).fin([[-(X + x0) * 0.46, m0, (z + z0) / 2 + belly], [(X + x0) * 0.46, m0, (z + z0) / 2 + belly], [x0 * 0.92, y0 + 0.35, z0], [-x0 * 0.92, y0 + 0.35, z0]], CANVAS);
    });
    else { // a fore-and-aft mast: its gaff peaked up, its boom out over what is behind it, the sail between brailed in to the mast in port
      const next = s.masts[i + 1]?.z ?? s.tail + 1.5, reach = Math.min(next - m.z - 1, (m.truck - deck) * 0.5), g = [0, top + reach * 0.42, lean(top) + reach * 0.9], e = [0, deck + 3.1, m.z + reach]; spar(b, P(top - 0.4), g, 0.17, 0.09, VARNISH); spar(b, P(deck + 2.6), e, 0.19, 0.12, VARNISH); rope(b, g, P(top + (m.truck - top) * 0.6));
      if (set) { b.fin([P(deck + 3), P(top - 0.6), g, e], CANVAS).fin([P(top + 0.3), P(m.truck - 1), g], CANVAS); } else spar(b, P(deck + 3.2), P(top - 0.8), 0.34, 0.24, CANVAS);
    }
  });
}
const named = (b: B, s: Ship, set: boolean) => { const h = shiphull(b, s); rig(b, s, h, set); const z = s.masts[0].z; lights(b, h.half(z) + 0.1, h.top(z) + 0.4, z); return h; };

/** The barque James Craig (Sunderland, 1874), Sydney Heritage Fleet: 70 m overall, 54.8 m of registered hull, 9.5 m in beam, her main mast 33 m high.
 *  The masts, yards and deck stand where a photograph of her broadside on shows them (Commons, RAN-IFR 2013 D3 120), scaled to
 *  those; the yards' lengths are read off others from her bow. A black hull, red below; buff lower masts and courses; five yards on
 *  the fore and main masts, the mizzen fore and aft; a white deckhouse abaft the fore mast, awnings to the main, white boats on
 *  skids abaft it, and varnished skylights and hatches on the poop under white rails. */
export function jamescraig(set = false) {
  const b = new B(), yards = (y: number[]): [number, number][] => y.map((v, i) => [v, [19.5, 16.6, 15.4, 12, 9.2][i]]);
  const s: Ship = {
    stem: -22, tail: 35, W: 9.54, F: 3.2, up: 1.1, aft: 1, sprit: [-35, 6.9], waist: [-15, 17.8, 1.1], hull: '#1b1e24', boot: '#b3362c', lowmast: BUFF, topmast: VARNISH,
    masts: [{ z: -9.3, truck: 30.4, low: 11.8, yards: yards([10.2, 14.6, 15.8, 23, 26.4]) }, { z: 8, truck: 33, low: 13.3, yards: yards([11.7, 16, 17.2, 24.4, 27.9]) }, { z: 22.3, truck: 28.5, low: 13.4 }],
  }, h = named(b, s, set), d = (z: number) => h.deck(z) - 0.05;
  b.box(0, d(-3), -3.5, 4.4, 2.3, 7.5, '#eeeae0').box(0, d(-3) + 2.3, -3.5, 4.8, 0.15, 7.9, '#d9d2c0'); for (const x of [-2.22, 2.22]) b.box(x, d(-3) + 1.1, -3.5, 0.06, 0.7, 5.6, '#20262c', { glow: 1 }); // the house the crew had, abaft the fore mast
  if (!set) for (const [z, l] of [[-3.5, 9], [3.6, 5]]) for (const x of [-1, 1]) { const y = d(z) + 3.1; b.flat(x < 0 ? [[-3.9, y, z - l / 2], [-3.9, y, z + l / 2], [0, y + 0.9, z + l / 2], [0, y + 0.9, z - l / 2]] : [[0, y + 0.9, z - l / 2], [0, y + 0.9, z + l / 2], [3.9, y, z + l / 2], [3.9, y, z - l / 2]], 0.06, '#ddd2b8'); } // awnings
  b.box(0, d(2.6), 2.6, 3, 0.7, 4.3, '#8a5a34').box(0, d(13.5), 13.5, 2.3, 0.6, 2.3, '#8a5a34'); // the hatches
  for (const x of [-1, 1]) { // boats on their skids, between white davits
    const X = x * 2.9, y = d(14.5) + 2; loft(b, [-3.2, -2.2, 0, 2.2, 3.2].map((z, i) => { const w = [0.1, 0.75, 1, 0.8, 0.35][i]; return [[X - w, y + 1, 14.5 + z], [X + w, y + 1, 14.5 + z], [X + w * 0.5, y, 14.5 + z], [X - w * 0.5, y, 14.5 + z]]; }), () => '#f1efe9', { cap0: '#f1efe9', cap1: '#f1efe9' });
    for (const z of [11.6, 17.4]) spar(b, [x * 4.2, h.top(z) - 0.1, z], [x * 4.2, d(z) + 3.4, z], 0.09, 0.07, '#f1efe9', 4), spar(b, [x * 4.2, d(z) + 3.4, z], [X, d(z) + 3.9, z], 0.07, 0.05, '#f1efe9', 4);
    const R: number[] = []; for (let z = 18.6; z <= 34.4; z += 1.58) R.push(z); R.forEach((z, i) => { const p = [x * (h.half(z) - 0.1), d(z), z]; spar(b, p, [p[0], p[1] + 1, z], 0.04, 0.04, '#f1efe9', 3); const q = R[i + 1]; if (q) spar(b, [p[0], p[1] + 1, z], [x * (h.half(q) - 0.1), d(q) + 1, q], 0.05, 0.05, '#f1efe9', 3); });
    b.box(x * (h.half(-20.5) + 0.05), 1.6, -19.6, 0.16, 1.7, 0.5, '#14161a'); // an anchor at each bow
    b.box(x * (h.half(-20.4) + 0.02), h.top(-20.4) - 0.75, -20.2, 0.06, 0.16, 2.2, '#d9b04a'); // the gilt scroll
  }
  for (const [z, w, l, y] of [[24.6, 1.5, 1.6, 1.5], [27.6, 1.7, 2.4, 1.3], [30.4, 1.6, 2, 0.9], [32.3, 1, 1, 1.3]]) b.box(0, d(z), z, w, y, l, '#7a3a1e', { tx: 0.15 });
  b.box(0, h.top(-22) - 1.5, -21.3, 0.5, 1.4, 0.7, '#efece4', { dz: -0.7 }); // the woman under the bowsprit
  spar(b, [0, d(34), 34.6], [0, d(34) + 4.4, 36], 0.05, 0.04, '#f1efe9', 3); b.fin([[0, d(34) + 4.3, 35.9], [0, d(34) + 2.9, 35.5], [0.3, d(34) + 2.5, 37], [0.3, d(34) + 3.9, 37.4]], '#b3262c'); // the red ensign
  return b;
}

/** Any other big sailing vessel, 50 m overall, by its rig: which of its masts carry yards (s) and which are fore and aft (f), from the bow. */
const RIGS: Record<string, string> = { ship: 'sss', barque: 'ssf', barquentine: 'sff', brig: 'ss', brigantine: 'sf', schooner: 'ff' };
export const TALL = 50;
function rigged(kind: string, set: boolean) {
  const b = new B(), n = RIGS[kind].length, at = n === 3 ? [-7, 5, 15.5] : [-5, 9], tall = n === 3 ? [22, 24, 20] : [23, 25];
  const masts = [...RIGS[kind]].map((c, i): Mast => { const t = tall[i], low = t * 0.42; return { z: at[i], truck: t, low: c === 's' ? low : t * 0.55, yards: c === 's' ? [[low * 0.85, 13.6], [t * 0.5, 11.4], [t * 0.66, 9.6], [t * 0.83, 7]] : undefined }; });
  const s: Ship = { stem: -16, tail: 25, W: 8, F: 2.5, up: 1, aft: 0.7, sprit: [-25, 5.6], waist: [-11, 12, 0.8], hull: '#20242b', boot: '#8d3a30', lowmast: BUFF, topmast: VARNISH, masts }, h = named(b, s, set);
  b.box(0, h.deck(0) - 0.05, -0.5, 3.4, 1.7, 5, '#eeeae0').box(0, h.top(18), 19.5, 2.8, 1.4, 4, '#8a5a34'); return b;
}

/** A yacht's sails down: the mainsail stowed along its boom under a cover, the jib rolled round its stay. */
function stowed(b: B, mz: number, deck: number, head: number, boom: number, bow: number, cover: string, foot = deck + 0.5) {
  spar(b, [0, deck + 1.35, mz], [0, deck + 1.25, mz + boom], 0.08, 0.07, '#cfd2d3', 4); spar(b, [0, deck + 1.62, mz + 0.1], [0, deck + 1.48, mz + boom * 0.96], 0.24, 0.12, cover); spar(b, [0, foot, bow], [0, head * 0.93, mz - 0.15], 0.1, 0.05, '#e9e6dc', 4);
}
const mastOf = (b: B, z: number, deck: number, head: number, w: number) => { spar(b, [0, deck, z], [0, head, z + 0.25], 0.1, 0.07, '#d8dadb', 5); for (const f of [0.45, 0.72]) b.box(0, deck + (head - deck) * f, z + 0.12, w * 0.55 * (1.3 - f), 0.05, 0.12, '#d8dadb'); for (const x of [-1, 1]) { spar(b, [x * w * 0.46, deck, z + 0.3], [x * w * 0.2, deck + (head - deck) * 0.45, z + 0.12], 0.02, 0.02, '#8f9496', 3); spar(b, [x * w * 0.2, deck + (head - deck) * 0.45, z + 0.12], [0, head * 0.95, z + 0.2], 0.02, 0.02, '#8f9496', 3); } };
/** A yacht of 14 m with its sails down, as it lies on a mooring or in a pen. */
export function yachtDown() {
  const b = new B(), H = 1.3; hull(b, 14, 4, H, '#f2efe6'); b.box(0, H, 0.6, 2.3, 0.55, 5.4, '#ebe7dc', { tx: 0.2, tz: 0.7 }).box(0, H + 0.14, 0.6, 2.14, 0.2, 4, '#20262c', { glow: 1, tx: 0.06 }); b.box(0, H + 0.55, 2.6, 2.1, 0.75, 1.5, '#2f4561', { tx: 0.25, tz: 0.35, dz: 0.2 }).box(0, H - 0.05, 4.9, 2, 0.1, 2.6, '#a98a5c'); mastOf(b, -1, H, 18, 4); stowed(b, -1, H, 18, 5.2, -6.7, '#2f4561'); rope(b, [0, 18, -0.75], [0, H, 6.8], 0.02); return b;
}
/** A cruising catamaran of 13 m, 7 in beam: two fine hulls, a saloon glazed all round between them, a hard top over the cockpit, nets forward. */
export function catamaran(set = true) {
  const b = new B(), H = 1.5, W = '#f2efe8';
  for (const x of [-2.75, 2.75]) loft(b, [[-6.5, 0.12, 0.3], [-5, 0.55, 0.08], [-2, 0.75, 0], [3, 0.8, 0], [5.6, 0.7, -0.35], [6.5, 0.6, -1]].map(([z, w, u]) => [[x - w, H + u, z], [x + w, H + u, z], [x + w * 0.75, -0.6, z], [x - w * 0.75, -0.6, z]]), () => W, { cap0: W, cap1: W });
  b.box(0, 0.75, 0.9, 4.6, 0.75, 8, W).box(0, H, 0.2, 5.4, 1.1, 5, W, { tx: 0.5, tz: 0.9, dz: 0.2 }).box(0, H + 0.3, 0.1, 5.3, 0.5, 4.3, '#20262c', { glow: 1, tx: 0.2, tz: 0.35, dz: 0.1 }).box(0, H + 1.9, 2.6, 4.8, 0.12, 4.6, W); for (const x of [-2.2, 2.2]) b.box(x, H, 4.6, 0.1, 1.9, 0.1, '#cfd2d3'); b.flat([[-2.2, H - 0.1, -5.6], [-2.2, H - 0.1, -3], [2.2, H - 0.1, -3], [2.2, H - 0.1, -5.6]], 0.03, '#5a5f61'); spar(b, [-2.75, H + 0.2, -5.7], [2.75, H + 0.2, -5.7], 0.1, 0.1, '#cfd2d3', 4);
  mastOf(b, -1.6, H + 0.9, 18.5, 6.4); if (set) b.fin([[0.05, H + 2.4, -1.5], [0.05, 18.2, -1.5], [0.4, 16.6, 0.6], [0.5, H + 2.5, 4.4]], '#f7f4ea').fin([[0, 15.5, -1.7], [-0.4, H + 1, -5.6], [-0.5, H + 1.3, -1.4]], '#f1ede0', 0.25); else stowed(b, -1.6, H + 1, 18, 5.6, -5.7, '#e9e6dc', H + 0.25); return b;
}

/** What models.ts lists from here. The barque's length is what she broadcasts, so that she is drawn at the 70 m she is. */
export const SAILING: Record<string, [() => B, number]> = {
  jamescraig: [() => jamescraig(), 72], jamescraig_set: [() => jamescraig(true), 72], sail_down: [yachtDown, 14], cat: [() => catamaran(), 13], cat_down: [() => catamaran(false), 13],
  ...Object.fromEntries(Object.keys(RIGS).flatMap((k): [string, [() => B, number]][] => [[`rig_${k}`, [() => rigged(k, false), TALL]], [`rig_${k}_set`, [() => rigged(k, true), TALL]]])),
};
/** The beam each small craft is drawn with, for the fleet to widen or narrow it to its own. */
export const BEAM: Record<string, number> = { sail: 4, sail_down: 4, cat: 7, cat_down: 7 };
/** A sailing vessel's model: the James Craig and the museums' old ships by name, a big one by the rig its record gives, and a yacht or a
 *  catamaran (half as wide as it is long) otherwise. A yacht has its sails up only under way; a ship, when its crew says it is under sail. */
export function sailModel(name: unknown, p: { length?: unknown; beam?: unknown; rig?: unknown; status?: unknown }, speed = 0): string {
  const s = String(name ?? '').toLowerCase().trim(), L = Number(p.length) || 0, set = p.status === 'Under sail' && speed > 0.5;
  if (/^(sv |s\/v )?james craig$/.test(s)) return set ? 'jamescraig_set' : 'jamescraig';
  if (/^(duyfken|hmb? (bark )?endeavour)$/.test(s)) return 'barque';
  if (L >= 18 && typeof p.rig === 'string' && RIGS[p.rig]) return `rig_${p.rig}${set ? '_set' : ''}`;
  return (L && L < 30 && Number(p.beam) / L >= 0.5 ? 'cat' : 'sail') + (speed > 1 ? '' : '_down');
}
