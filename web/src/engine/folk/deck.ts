/** Who is who, far off as well as near. For each kind of street at each quarter of an hour CARDS people are dealt (mix.ts), and whoever
 *  stands at a place of the walking model's lattice is the card its hash picks. So a person near the eye, drawn whole, and the mark
 *  that stands for them from far off are the same card: the same coat, hair and skin, with no number passed between them.
 *
 *  What a mark needs of a card is a few flat colours, and those are measured: each of the cast is looked at from four sides on a
 *  coarse grid (`seenOf`), and what shows of each material is counted, so that a mark's top is as dark as an open jacket over a
 *  white tee comes to, and its legs are as bare as they are. */
import type * as THREE from 'three';
import { CAST, CHAIN, HEIGHT, MAT, type Look } from './people.ts';
import { HAIR_C, OUTFITS, OUTFITS_DARK, lin, toneAt } from './folk-gl.ts';
import { centreAt, party, ready, rider, sitter, unpack, type City, type Person, type Ready, type Scene } from './mix.ts';
import { K, type TableKit } from './poses.ts';
import { hk } from '../people-plan.ts';
import type { Level } from './simplify.ts';
import { CARDS, COLS, LINE, ROWS } from './deck-gl.ts';

export interface Street { /** the deck it shares with streets like it */ key: string; scene: Scene; steps: boolean; noChild: boolean }
type V3 = [number, number, number];
/** the parts a card has a colour for: head, top and legs from before and from behind, for a mark; then forearms, lap and shins, for a far sitter */
const PARTS = COLS;
/** what may show there: skin, hair, top, its darker partner, trousers, theirs, the accent, shoes, the tee within, a hat, a sole, near black, hi-vis, its navy */
const SLOTS = 14, [SKIN, HAIR, TOP, TOP_D, BOT, BOT_D, ACC, SHOE, TEE, HAT, SOLE, BLACK, VIS, NAVY] = Array.from({ length: SLOTS }, (_, i) => i);
/** which of them a point of the mesh is: folk-gl.ts FOLK_F in a few words, for all that is big enough to count from a hundred metres */
function slotAt(k: Look, mat: number, ch: number, x: number, y: number, z: number): number {
  const az = Math.abs(z), front = x > 0, arm = ch === CHAIN.armL || ch === CHAIN.armR, pt = k.paintTop ?? 0, fr = (v: number) => v - Math.floor(v);
  if (mat === MAT.face) return (x < -0.04 && y > 1.47) || y > 1.605 ? (k.hat === 'scarf' ? HAT : k.hair === 'fringe' && y > 1.58 ? SKIN : HAIR) : SKIN;
  if (mat === MAT.skin) return SKIN; if (mat === MAT.hair) return HAIR; if (mat === MAT.hat) return HAT; if (mat === MAT.bag) return ACC; if (mat === MAT.inner) return TEE;
  if (mat === MAT.bottom) return y > 0.995 ? BOT_D : BOT; if (mat === MAT.shoe) return y < (k.shoes === 'chunky' ? 0.034 : 0.019) ? SOLE : SHOE;
  if (mat !== MAT.top) return BLACK;
  if (pt === 4) return (y < 1 || y > 1.3) && !arm ? NAVY : VIS; if (pt === 7) return (arm ? z > 0 : y < 1.145) ? ACC : TOP;
  if (pt === 2) return Math.abs(fr(y * 14) - 0.5) < 0.175 ? TOP_D : TOP; if (pt === 9) return Math.abs(fr(y * 26) - 0.5) < 0.16 ? ACC : TOP; if (pt === 13) return fr(y * 24) < 0.35 && fr(az * 60) < 0.35 ? ACC : TOP;
  if (pt === 6) { const q = fr(Math.floor(y * 40) * 0.618 + Math.floor(z * 40) * 0.37); return q < 0.17 ? ACC : q < 0.31 ? TOP_D : TOP; }
  if ((pt === 10 || pt === 14) && !arm && front) { const w = 0.045; if (az < w) return y > 0.995 ? TEE : BOT_D; if (y > 1.1 && az < w + 0.025) return TOP_D; }
  if (pt === 11 && !arm && ((front && az < 0.082 && y < 1.205) || y < 1.035)) return BOT; if (pt === 12 && Math.abs(y - 1.165) < 0.03) return ACC; if (pt === 15 && !arm && front && az < 0.09 && y > 1.17) return TOP_D; if (pt === 8 && front && !arm && Math.hypot(z, y - 1.16) < 0.058) return ACC;
  return !arm && y > 1.322 ? TOP_D : TOP;
}
/** What shows of one of the cast, of each part each material's share: PARTS x SLOTS. */
export function seenOf(k: Look, L: Level): Float32Array {
  const out = new Float32Array(PARTS * SLOTS), G = 0.02, W = 40, H = 92, deep = new Float32Array(W * H), what = new Int16Array(W * H), at = new Float32Array(W * H * 3);
  for (let side = 0; side < 4; side++) { // from before, behind, the left and the right
    deep.fill(-1e9); what.fill(-1); const s = side % 2 ? -1 : 1, U = side < 2 ? 2 : 0, D = side < 2 ? 0 : 2;
    for (let i = 0; i < L.index.length; i += 3) {
      const o = [0, 1, 2].map((j) => L.index[i + j] * 4), c = L.a[o[0] + 3], mat = Math.floor(c / 8 + 0.01), ch = Math.round(c - mat * 8); if (ch === CHAIN.prop || mat === MAT.phone || mat === MAT.stick) continue;
      const u = o.map((q) => L.a[q + U] / G + W / 2), v = o.map((q) => L.a[q + 1] / G), A = (u[1] - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (v[1] - v[0]); if (Math.abs(A) < 1e-9) continue;
      for (let y = Math.max(0, Math.ceil(Math.min(...v) - 0.5)); y < H && y + 0.5 <= Math.max(...v); y++) for (let x = Math.max(0, Math.ceil(Math.min(...u) - 0.5)); x < W && x + 0.5 <= Math.max(...u); x++) {
        const px = x + 0.5, py = y + 0.5, b = ((px - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (py - v[0])) / A, g = ((u[1] - u[0]) * (py - v[0]) - (px - u[0]) * (v[1] - v[0])) / A, a = 1 - b - g; if (a < 0 || b < 0 || g < 0) continue;
        const p = [0, 1, 2].map((q) => L.a[o[0] + q] * a + L.a[o[1] + q] * b + L.a[o[2] + q] * g), d = p[D] * s, n = y * W + x; if (d <= deep[n]) continue; deep[n] = d; what[n] = mat * 8 + ch; at.set(p, n * 3);
      }
    }
    for (let n = 0; n < W * H; n++) {
      if (what[n] < 0) continue; const ch = what[n] % 8, x = at[n * 3], y = at[n * 3 + 1], z = at[n * 3 + 2], arm = ch === CHAIN.armL || ch === CHAIN.armR, slot = slotAt(k, what[n] >> 3, ch, x, y, z), put = (part: number, w: number) => { out[part * SLOTS + slot] += w; };
      const band = y > 1.41 ? 0 : arm || y > 0.83 ? 2 : 4, share = arm && y < 1.04 ? 0.3 : 1; /* a mark has no arms of its own */ if (side !== 1) put(band, side ? share / 2 : share); if (side !== 0) put(band + 1, side > 1 ? share / 2 : share);
      if (arm && y < 1.04 && y > 0.8) put(6, 1); if (!arm && y > 0.5 && y < 0.95) put(7, 1); if (!arm && y < 0.48) put(8, 1);
    }
  }
  for (let p = 0; p < PARTS; p++) { let s = 0; for (let i = 0; i < SLOTS; i++) s += out[p * SLOTS + i]; if (s) for (let i = 0; i < SLOTS; i++) out[p * SLOTS + i] /= s; else out[p * SLOTS + SKIN] = 1; } return out;
}

// the shader's own sums on colours (folk-gl.ts calm, dark), and its choices
const hex = (h: string) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16))) as V3, fr = (v: number) => v - Math.floor(v);
const calm = (c: V3): V3 => { const l = c[0] * 0.3 + c[1] * 0.55 + c[2] * 0.15; return [0.006, 0.006, 0.008].map((b, i) => (c[i] + (l - c[i]) * 0.2) * 0.95 + b) as V3; }, mean = (c: V3) => (c[0] + c[1] + c[2]) * 0.33;
const dark = (c: V3): V3 => (mean(c) < 0.03 ? (c.map((v) => v * 1.9 + 0.012) as V3) : [c[0] * 0.5, c[1] * 0.49, c[2] * 0.56]);
const wardrobe = (o: string[][]) => o.map((r) => r.map((h) => calm(hex(h))));
/** how tall somebody is, in metres, as folk-gl.ts `stance` has it */
export function tall(p: Person): number {
  const k = CAST[p.c], [a, b, c] = p.who, [m, sd] = k.man ? HEIGHT.man : HEIGHT.woman, bell = (fr(a * 57.31 + b * 13.7) + fr(b * 91.7 + c * 3.3) + fr(c * 43.9 + a * 7.1) - 1.5) * 2;
  return k.child ? (0.72 + 0.14 * b) * 1.527 : ((m + 0.02 + sd * bell) / 1.668) * (k.aid === 'chair' || k.aid === 'power' ? 1.33 : 1.668);
}
/** A card's colours, as light as the cloth is: PARTS of them. */
export function coloursOf(p: Person, seen: Float32Array, clothes: V3[][]): V3[] {
  const k = CAST[p.c], [h1, h2, h3] = p.who, [top, bot, acc, sho] = clothes[Math.floor(fr(h1 * 7.3) * 12)], f = unpack(p.face), hair = calm(HAIR_C[f.hair].map((v) => v * (0.85 + 0.3 * fr(h2 * 9.1))) as V3), he = fr(h2 * 11.3);
  const hat: V3 = k.hat === 'straw' ? [0.5, 0.37, 0.19] : k.hat === 'scarf' ? (fr(h2 * 7.7) < 0.6 || mean(bot) > 0.3 ? dark(top) : dark(bot)) : k.hat === 'helmet' ? calm(he < 0.3 ? [0.62, 0.61, 0.58] : he < 0.6 ? [0.035, 0.036, 0.04] : he < 0.8 ? acc : top) : acc;
  const S: V3[] = []; S[SKIN] = toneAt(h3); S[HAIR] = hair; S[TOP] = top; S[TOP_D] = dark(top); S[BOT] = bot; S[BOT_D] = dark(bot); S[ACC] = acc; S[SHOE] = sho; S[TEE] = mean(top) > 0.35 ? [0.03, 0.031, 0.038] : [0.75, 0.73, 0.67]; S[HAT] = hat; S[SOLE] = [0.66, 0.64, 0.58]; S[BLACK] = [0.035, 0.035, 0.04]; S[VIS] = h1 < 0.6 ? [0.8, 0.2, 0.02] : [0.58, 0.68, 0.05]; S[NAVY] = [0.03, 0.045, 0.09];
  return Array.from({ length: PARTS }, (_, q) => { let c: V3 = [0, 0, 0], all = 0; for (let i = 0; i < SLOTS; i++) { const w = seen[q * SLOTS + i] ** 1.6; /* what shows most is what they are seen to wear, and a little white does not wash it out */ all += w; if (w) for (let j = 0; j < 3; j++) c[j] += Math.sqrt(S[i][j]) * w; } c = c.map((v) => (v / all) ** 2) as V3; return p.worn && (q === 2 || q === 3) ? (c.map((v, j) => v * 0.72 + [0.5, 0.49, 0.46][j] * 0.28) as V3) : c; });
}

/** A number from 0 to 1 for card `i` and question `k`, such that the cards of a deck answer each question as evenly as they can: a
 *  shuffle of the cards for each question, so that one in a hundred is five of 512 and not none or eleven. */
export function evenly(i: number, k: number): number { const r = (s: number) => Math.floor(hk(k, 77, s) * CARDS); let x = i; x = (x * (r(1) | 1) + r(2)) % CARDS; x ^= x >> 5; x = (x * (r(3) | 1)) % CARDS; x ^= x >> 4; x = (x * (r(4) | 1) + r(5)) % CARDS; return (x + hk(i, k, 9)) / CARDS; }

interface Row { S: Street; make: (at: Ready, h: (k: number) => number, S: Street) => Person[]; cards: Person[][]; at: Ready | null; /** how many are dealt for the hour as it is */ done: number }
const SPARE = 1.2; // ms a frame for dealing
export class Decks {
  readonly tex: THREE.DataTexture; hour = 12; weekend = false; private readonly bytes = new Uint8Array(CARDS * COLS * ROWS * 4); private readonly rows: Row[] = []; private readonly byKey = new Map<string, number>(); private readonly seen: Float32Array[] = []; private readonly clothes: V3[][]; private readonly seats = new Map<string, number>();
  constructor(T: TableKit, private readonly city: City, darkly: boolean) { this.clothes = wardrobe(darkly ? OUTFITS_DARK : OUTFITS); this.tex = new T.DataTexture(this.bytes, LINE * COLS, (CARDS / LINE) * ROWS, K.RGBAFormat as THREE.PixelFormat); this.tex.needsUpdate = true; }
  /** One more of the cast is modelled. */
  learn(i: number, L: Level) { if (CAST[i]) this.seen[i] = seenOf(CAST[i], L); }
  get n() { return this.rows.length; }
  private row(key: string, S: Street, make: Row['make']): number { let r = this.byKey.get(key); if (r !== undefined) return r; r = this.rows.length; if (r >= ROWS) { const like = key.slice(0, 2); r = Math.max(0, this.rows.findIndex((_, i) => [...this.byKey].some(([k, v]) => v === i && k.startsWith(like)))); } else this.rows.push({ S, make, cards: [], at: null, done: 0 }); this.byKey.set(key, r); return r; }
  /** The deck for those of a kind (people-plan.ts KIND) on a street; `variant` the children among its walkers, or those of its riders on scooters. */
  of(S: Street, kind: number, variant: boolean, quick: boolean): number {
    if (kind > 1) { const on = variant && kind === 2 ? 'scooter' : 'bicycle'; return this.row('r' + on, S, (at, h) => [rider(at, h, on)]); }
    if (kind === 0 && variant) return this.row('c' + S.scene.centre, S, (at, h) => party(at, h, { child: true }));
    return this.row(`${kind ? 'j' : 'w'}${quick && !kind ? 'q' : '-'}${kind ? S.key.slice(0, -4) + '000' : S.key}`, S, (at, h, s) => party(at, h, { running: kind === 1, noChild: s.noChild, quick, steps: s.steps }));
  }
  /** Both decks of a stream, in one number for the marks' shader: 1 + the one + ROWS x the other. */
  code(S: Street, kind: number, quick: boolean): number { return 1 + this.of(S, kind, false, quick) + ROWS * (kind === 0 || kind === 2 ? this.of(S, kind, true, quick) : 0); }
  /** The deck of those who sit at a kind of place, so far east and south of the city's middle. */
  seat(trade: number, x: number, z: number): number {
    const km = Math.hypot(x, z) / 1000, name = `${+!!trade},${Math.round(km * 2)}`; let r = this.seats.get(name); if (r !== undefined) return r;
    const c = Math.round(centreAt(this.city, km) * 3) / 3, [inner, at] = innerAt(km); r = this.row(`s${+!!trade}${c.toFixed(2)},${inner}`, { key: '', scene: { city: this.city, centre: c, km: at, place: trade ? { shops: 1 - 0.4 * c, centre: 0.4 * c } : { park: 0.5, homes: 0.5 * (1 - c), centre: 0.5 * c }, weekend: false, hour: 12, access: 0.8 }, steps: false, noChild: true }, (w, h) => [sitter(w, h)]); this.seats.set(name, r); return r;
  }
  /** Everybody of one card: one person, or an adult and the children with them. */
  card(r: number, i: number): Person[] { const R = this.rows[r]; return R.cards[i] ?? this.deal(R, r, i); }
  private deal(R: Row, r: number, i: number): Person[] {
    R.at ??= ready({ ...R.S.scene, hour: this.hour, weekend: this.weekend }); const list = R.make(R.at, (k) => evenly(i, k), R.S); R.cards[i] = list;
    const p = list[0], seen = this.seen[p.c]; if (seen) { const o = (Math.floor(i / LINE) + r * (CARDS / LINE)) * LINE * COLS * 4 + (i % LINE) * COLS * 4; coloursOf(p, seen, this.clothes).forEach((c, q) => { for (let j = 0; j < 3; j++) this.bytes[o + q * 4 + j] = Math.round(Math.sqrt(Math.min(1, c[j])) * 255); this.bytes[o + q * 4 + 3] = Math.round((tall(p) / 2.2) * 255); }); } return list;
  }
  /** Call each frame: deals some more of what the hour has changed or new streets have asked for, and sends whole decks. */
  tend(hour: number, weekend: boolean) {
    hour = Math.round(hour * 4) / 4; if (hour !== this.hour || weekend !== this.weekend) { this.hour = hour; this.weekend = weekend; for (const R of this.rows) { R.done = 0; R.at = null; } }
    const end = performance.now() + SPARE, lines = CARDS / LINE, wide = LINE * COLS * 4; let sent = false;
    for (let r = 0; r < this.rows.length; r++) { const R = this.rows[r]; if (R.done >= CARDS) continue; do { this.deal(R, r, R.done++); } while (R.done < CARDS && ((R.done & 7) || performance.now() < end)); if (R.done === CARDS) { sent = true; for (let l = 0; l < lines; l++) this.tex.addUpdateRange((r * lines + l) * wide, wide); /* a line at a time, as three.js sends them; it forgets a range once sent, which waits until a mark is drawn */ } if (performance.now() >= end) break; }
    if (sent) this.tex.needsUpdate = true;
  }
}
/** how far into inner Melbourne, by thirds (mix.ts kaffiyehs), and a distance that is so far in */
export const innerAt = (km: number): [number, number] => { const inner = Math.round(Math.min(1, Math.max(0, (10 - km) / 3)) * 3); return [inner, 10 - inner]; };
