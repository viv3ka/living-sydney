/** How a vessel lies that has stopped and reports no heading, as most small craft's transponders do not (no compass is wired to them).
 *  On a swing mooring or at anchor it points into the wind. That takes clear water all round it: one that would strike a pier, a
 *  pontoon or the shore as it swung must be made fast, so it lies along the edge beside it, or end-on to it as in a marina's pens,
 *  whichever fits what is mapped there and where its antenna is. What there is to lie against is shared/berths/<id>.json
 *  (tools/bake/berths.py); a city without the file has its still vessels face the wind. */
import { existsSync, readFileSync } from 'node:fs';
import { CITY_ID } from '../../../../shared/city.ts';
import { toLat, toLon, toX, toZ } from '../../../../shared/geo.ts';

/** Metres from the antenna to the hull's ends and sides, as AIS gives them (the ITU's A, B, C, D). */
export interface Reach { bow: number; stern: number; port: number; starboard: number }
/** `how`: swinging to the wind, or made fast. `x`, `z`: the middle of the hull. */
export interface Lie { heading: number; how: 'swinging' | 'berthed'; x: number; z: number }
type Sort = 'pier' | 'pontoon' | 'shore';
interface Edge { ax: number; az: number; bx: number; bz: number; len: number; sort: Sort }

const R = Math.PI / 180, CELL = 50;
/** Below this the wind does not turn a boat (m/s); one already lying some way stays so. */
const CALM = 1.5;
/** Ships of this length take a berth's side; smaller craft lie in pens too. */
const SHIP = 24;
/** The share of a hull at its bow that strikes nothing beside it: it narrows there, and a bowsprit passes over a quay. */
const POINT = 0.2;
/** How far a fix may be out, and so how far the hull may be moved to clear what it lies against. */
const DRIFT = 4;

/** The middle of a hull whose antenna is at x, z. */
export function middle(x: number, z: number, heading: number, r: Reach): [number, number] {
  const s = Math.sin(heading * R), c = Math.cos(heading * R), fwd = (r.bow - r.stern) / 2, right = (r.starboard - r.port) / 2;
  return [x + s * fwd + c * right, z - c * fwd + s * right];
}
/** The length of the segment a-b inside a hull `len` by `beam` lying to `heading` about cx, cz. */
function inside(e: Edge, cx: number, cz: number, s: number, c: number, len: number, beam: number): number {
  let t0 = 0, t1 = 1; const dx = e.bx - e.ax, dz = e.bz - e.az, px = e.ax - cx, pz = e.az - cz;
  for (const [p, d, h] of [[px * s - pz * c, dx * s - dz * c, len / 2], [px * c + pz * s, dx * c + dz * s, beam / 2]]) {
    if (Math.abs(d) < 1e-9) { if (Math.abs(p) >= h) return 0; continue; }
    const a = (-h - p) / d, b = (h - p) / d; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); if (t0 >= t1) return 0;
  }
  return (t1 - t0) * e.len;
}
const away = (e: Edge, x: number, z: number) => { const dx = e.bx - e.ax, dz = e.bz - e.az, k = Math.max(0, Math.min(1, ((x - e.ax) * dx + (z - e.az) * dz) / (e.len * e.len))); return Math.hypot(x - e.ax - dx * k, z - e.az - dz * k); };

/** Everything a vessel may lie against in one city. */
export class Harbour {
  private cells = new Map<string, Edge[]>();
  constructor(d: { piers?: number[][]; pontoons?: number[][]; shore?: number[][] }) {
    for (const [sort, paths] of [['pier', d.piers], ['pontoon', d.pontoons], ['shore', d.shore]] as const) for (const p of paths ?? []) {
      let x = p[0], z = p[1];
      for (let i = 2; i < p.length; i += 2) {
        const e: Edge = { ax: x / 10, az: z / 10, bx: (x += p[i]) / 10, bz: (z += p[i + 1]) / 10, len: 0, sort }; e.len = Math.hypot(e.bx - e.ax, e.bz - e.az); if (!e.len) continue;
        const c = (a: number, b: number) => [Math.floor(Math.min(a, b) / CELL), Math.floor(Math.max(a, b) / CELL)], [i0, i1] = c(e.ax, e.bx), [j0, j1] = c(e.az, e.bz);
        for (let u = i0; u <= i1; u++) for (let v = j0; v <= j1; v++) { const k = u + ',' + v, l = this.cells.get(k); if (l) l.push(e); else this.cells.set(k, [e]); }
      }
    }
  }
  private near(x: number, z: number, r: number): Edge[] {
    const out = new Set<Edge>(); for (let u = Math.floor((x - r) / CELL); u <= Math.floor((x + r) / CELL); u++) for (let v = Math.floor((z - r) / CELL); v <= Math.floor((z + r) / CELL); v++) for (const e of this.cells.get(u + ',' + v) ?? []) if (away(e, x, z) < r) out.add(e);
    return [...out];
  }
  /** How a still vessel lies whose antenna is at x, z; nothing where neither the wind nor an edge says. `from`: where the wind comes from, degrees. */
  lie(x: number, z: number, r: Reach, from?: number): Lie | undefined {
    const len = r.bow + r.stern, beam = r.port + r.starboard, swing = Math.max(r.bow, r.stern), es = this.near(x, z, swing + 2);
    if (!es.length) { if (from == null) return; const [cx, cz] = middle(x, z, from, r); return { heading: from, how: 'swinging', x: cx, z: cz }; }
    const all = this.near(x, z, len + 2 * DRIFT), bow = (len * POINT) / 2; let best: Lie | undefined, cost = Infinity; const tried = new Set<string>();
    for (const e of es) {
      if (e.len < 2) continue; const way = Math.atan2(e.bx - e.ax, -(e.bz - e.az)) / R, ux = (e.bx - e.ax) / e.len, uz = (e.bz - e.az) / e.len, mx = (e.ax + e.bx) / 2, mz = (e.az + e.bz) / 2;
      for (const turn of [0, 180, 90, 270]) {
        const heading = (((way + turn) % 360) + 360) % 360, across = turn % 180 !== 0, key = `${Math.round(heading / 2)},${Math.round((mx * uz - mz * ux) / 2)},${Math.round((mx * ux + mz * uz) / 8)}`; if (tried.has(key)) continue; tried.add(key);
        const s = Math.sin(heading * R), c = Math.cos(heading * R), [hx, hz] = middle(x, z, heading, r);
        // a ship lies along its berth; a small craft beside a long walkway is likelier in a pen, end-on to it, and beside a finger along it
        const habit = len >= SHIP ? (across ? 8 : 0) : e.sort !== 'shore' && e.len > 1.5 * len ? (across ? 0 : 1.5) : across ? 1.5 : 0;
        for (let side = -DRIFT; side <= DRIFT; side++) for (let on = -DRIFT; on <= DRIFT; on += 2) {
          let k = habit + 0.35 * Math.hypot(side, on) + (heading >= 180 ? 0.01 : 0); if (k >= cost) continue;
          const cx = hx + c * side + s * on, cz = hz + s * side - c * on, off = Math.abs((cx - mx) * uz - (cz - mz) * ux) - (across ? len : beam) / 2, along = Math.abs((cx - mx) * ux + (cz - mz) * uz), wide = across ? beam : len;
          // the more of its side (or its end) has the edge beside it the better: a ship takes the long side of a pier before its head
          const bare = wide - Math.max(0, Math.min(wide, e.len, (wide + e.len) / 2 - along));
          k += (off > 1 ? 0.3 * (off - 1) : across ? -Math.min(0, off) : 0) + 0.15 * bare; for (const o of all) { if (k >= cost) break; k += inside(o, cx - s * bow, cz + c * bow, s, c, len - 2 * bow, beam); }
          if (k < cost) { cost = k; best = { heading, how: 'berthed', x: cx, z: cz }; }
        }
      }
    }
    return best;
  }
}

const FILE = new URL(`../../../../shared/berths/${CITY_ID}.json`, import.meta.url);
let harbour: Harbour | undefined;
const here = () => (harbour ??= new Harbour(existsSync(FILE) ? JSON.parse(readFileSync(FILE, 'utf8')) : {}));

/** How each still vessel was last found to lie. One made fast stays as it is while its fixes wander about one spot: its heading is
 *  worked out once, and does not flicker between two ways that fit alike. */
const held = new Map<string, { x: number; z: number; size: string; lie: Lie }>();
export function lying(id: string, at: { lat: number; lon: number }, r: Reach, wind: { from?: number; mps?: number } = {}, h = here()): { heading: number; how: Lie['how']; lat: number; lon: number } | undefined {
  const x = toX(at.lon), z = toZ(at.lat), size = [r.bow, r.stern, r.port, r.starboard].join(), was = held.get(id);
  const out = (l: Lie) => ({ heading: Math.round(l.heading * 10) / 10, how: l.how, lat: toLat(l.z), lon: toLon(l.x) });
  const same = was && was.size === size && Math.hypot(was.x - x, was.z - z) < 8; if (same && was.lie.how === 'berthed') return out(was.lie);
  const from = (wind.mps ?? 0) < CALM && same ? was.lie.heading : wind.from, lie = h.lie(x, z, r, from); if (!lie) return;
  held.delete(id); held.set(id, { x, z, size, lie }); if (held.size > 5000) held.delete(held.keys().next().value!);
  return out(lie);
}
/** Whether a vessel found lying is still about where it lay: its fixes wander, and give a slow course over the ground, while it does not move. */
export function resting(id: string, at: { lat: number; lon: number }): boolean { const w = held.get(id); return !!w && Math.hypot(w.x - toX(at.lon), w.z - toZ(at.lat)) < 15; }
