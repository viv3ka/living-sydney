/** Where on the drawn road a bus drives. A bus's place comes from its GPS fix, or from its route's shape in the timetable:
 *  both run down the middle of the street or a few metres off it, so buses going opposite ways met head on and some drove
 *  along the footpath. The ground tiles draw each road as a ribbon whose vertices carry its width, its lanes, whether it is
 *  one way, and how far across it they are (tools/bake/bake.py ribbon). RoadIndex keeps a ground tile's road ribbons for
 *  lookup; kerbLane says how far to move across one to stand in the lane by the kerb on the left of travel, where buses
 *  drive and stop in Australia. */

/** The materials of the ribbons a bus may drive on: service, street, avenue, highway, busway (meta.json mats). */
export const ROAD_MATS = new Set([29, 30, 31, 32, 39]);

/** A road ribbon at a point. */
export interface RoadHit {
  /** metres from the ribbon's middle toward its +across edge */ d: number;
  /** the +across direction, a unit vector */ gx: number; gz: number;
  /** the ribbon's width in metres: 0 for a junction's surface or the stretch before a stop line, which say nothing of lanes */ w: number;
  lanes: number; oneway: boolean; mat: number; y: number;
}

const CELL = 16;
/** ROAD_MATS as a table, by a material's byte */
const IS_ROAD = new Uint8Array(256); for (const m of ROAD_MATS) IS_ROAD[m] = 1;

export class RoadIndex {
  /** per triangle: x, z, y, across for each corner (metres from the tile's centre; across -1 to 1), then width */
  private t: Float32Array;
  /** per triangle: material, info (lanes | 16 one way) */
  private k: Uint8Array;
  private x0 = 0; private z0 = 0; private gw = 0; private gh = 0;
  private start: Int32Array | null = null; private list = new Int32Array(0);
  /** Index the road triangles of a tile's meshes: each its int16 positions (1/16 m from the centre; x, y, z, along),
   *  uint8 attributes (material, across, width in quarter metres, info) and triangle indices. The triangles are copied out now, for
   *  the meshes' arrays go once the card has them; they are sorted into cells when a place is first asked about. */
  constructor(public cx: number, public cz: number, meshes: [Int16Array, Uint8Array, Uint16Array | Uint32Array][]) {
    let n = 0; for (const [, A, I] of meshes) for (let i = 0; i < I.length; i += 3) n += IS_ROAD[A[I[i] * 4]];
    const T = (this.t = new Float32Array(n * 13)), K = (this.k = new Uint8Array(n * 2)); let o = 0, j = 0;
    for (const [P, A, I] of meshes) for (let i = 0; i < I.length; i += 3) {
      const v0 = I[i] * 4, m = A[v0]; if (!IS_ROAD[m]) continue;
      for (let c = 0; c < 3; c++, o += 4) { const v = I[i + c] * 4; T[o] = P[v] / 16; T[o + 1] = P[v + 2] / 16; T[o + 2] = P[v + 1] / 16; T[o + 3] = A[v + 1] / 127.5 - 1; }
      T[o++] = A[v0 + 2] / 4; K[j++] = m; K[j++] = A[v0 + 3];
    }
  }
  /** The triangles listed by the cells their bounding boxes cover. */
  private sort(): Int32Array {
    const T = this.t, n = this.k.length / 2; if (!n) return (this.start = new Int32Array(1)); let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (let o = 0; o < T.length; o += 13) for (let c = o; c < o + 12; c += 4) { const x = T[c], z = T[c + 1]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    this.x0 = x0; this.z0 = z0; const w = (this.gw = Math.floor((x1 - x0) / CELL) + 1); this.gh = Math.floor((z1 - z0) / CELL) + 1; const G = w * this.gh, cnt = new Int32Array(G + 1), B = new Int32Array(n * 4);
    // the cells each covers, counted, then filled
    for (let i = 0, o = 0, q = 0; i < n; i++, o += 13, q += 4) {
      const ax = T[o], az = T[o + 1], bx = T[o + 4], bz = T[o + 5], cx = T[o + 8], cz = T[o + 9], a = (B[q] = Math.floor((Math.min(ax, bx, cx) - x0) / CELL)), b = (B[q + 1] = Math.floor((Math.max(ax, bx, cx) - x0) / CELL)), c = (B[q + 2] = Math.floor((Math.min(az, bz, cz) - z0) / CELL)), d = (B[q + 3] = Math.floor((Math.max(az, bz, cz) - z0) / CELL));
      for (let r = c; r <= d; r++) for (let k = r * w + a, e = r * w + b; k <= e; k++) cnt[k + 1]++;
    }
    for (let c = 0; c < G; c++) cnt[c + 1] += cnt[c]; const fill = cnt.slice(0, G), list = new Int32Array(cnt[G]);
    for (let i = 0, q = 0; i < n; i++, q += 4) for (let r = B[q + 2]; r <= B[q + 3]; r++) for (let k = r * w + B[q], e = r * w + B[q + 1]; k <= e; k++) list[fill[k]++] = i;
    this.list = list; return (this.start = cnt);
  }
  get size() { return this.k.length / 2; }
  /** The road ribbon drawn at (x, z) whose surface is nearest the height y, if any is within `reach` metres of it. */
  at(x: number, z: number, y: number, out: RoadHit, reach = 6): boolean {
    const S = this.start ?? this.sort(), lx = x - this.cx, lz = z - this.cz, q = Math.floor((lx - this.x0) / CELL), r = Math.floor((lz - this.z0) / CELL);
    if (q < 0 || r < 0 || q >= this.gw || r >= this.gh) return false;
    const T = this.t, c = r * this.gw + q; let best = reach, hit = false;
    for (let k = S[c]; k < S[c + 1]; k++) {
      const i = this.list[k], o = i * 13, ax = T[o], az = T[o + 1], bx = T[o + 4], bz = T[o + 5], qx = T[o + 8], qz = T[o + 9];
      const D = (bz - qz) * (ax - qx) + (qx - bx) * (az - qz); if (!D) continue;
      const u = ((bz - qz) * (lx - qx) + (qx - bx) * (lz - qz)) / D, v = ((qz - az) * (lx - qx) + (ax - qx) * (lz - qz)) / D, w = 1 - u - v;
      if (u < -1e-6 || v < -1e-6 || w < -1e-6) continue;
      const ty = u * T[o + 2] + v * T[o + 6] + w * T[o + 10], dy = Math.abs(ty - y); if (dy >= best) continue;
      // across's slope over the triangle: which way is across, here
      const aa = T[o + 3], ab = T[o + 7], ac = T[o + 11], gx = ((ab - ac) * (az - qz) - (aa - ac) * (bz - qz)) / -D, gz = ((ab - ac) * (ax - qx) - (aa - ac) * (bx - qx)) / D, gl = Math.hypot(gx, gz);
      const width = T[o + 12], info = this.k[i * 2 + 1];
      best = dy; hit = true; out.y = ty; out.mat = this.k[i * 2]; out.lanes = info & 15; out.oneway = (info & 16) !== 0;
      // a triangle all at one across (a cap's) says nothing of which way across runs
      if (gl < 1e-4 || !width) { out.w = 0; out.d = 0; out.gx = out.gz = 0; continue; }
      out.w = width; out.gx = gx / gl; out.gz = gz / gl; out.d = ((u * aa + v * ab + w * ac) * width) / 2;
    }
    return hit;
  }
}

/** The lanes running the way of travel (dx, dz) on a ribbon. */
export interface Lanes {
  /** how far to move along the ribbon's +across direction to stand in the lane by the left kerb */ shift: number;
  /** how many lanes run this way, and how far apart their middles are */ n: number; width: number;
}
/** The lanes of a ribbon that run the way of travel (dx, dz), as the ground shader paints them (ground.ts): the width less a
 *  margin, shared evenly among the lanes, half of them each way on a two-way road. False where the ribbon says nothing of
 *  lanes (a junction's surface) or runs across the way of travel (a side street). A two-way street of one lane gives each way
 *  its half. */
export function lanesOf(h: RoadHit, dx: number, dz: number, out: Lanes): boolean {
  if (h.w <= 0) return false;
  const side = dz * h.gx - dx * h.gz; if (Math.abs(side) < 0.8) return false;
  const n = Math.max(1, h.lanes || (h.oneway ? 1 : 2)), usable = Math.max(h.w - (h.mat === 32 ? 2.4 : h.mat === 31 ? 1.6 : 2), h.w * 0.6);
  const lw = n === 1 ? (h.oneway ? usable : usable / 2) : usable / n, c = n === 1 ? (h.oneway ? 0 : usable / 4) : (usable - lw) / 2;
  out.shift = Math.sign(side) * c - h.d; out.n = h.oneway ? n : Math.max(1, Math.floor(n / 2)); out.width = lw; return true;
}
const LN: Lanes = { shift: 0, n: 0, width: 0 };
/** How far to move along the ribbon's +across direction to stand in the lane by the left kerb, travelling (dx, dz) (lanesOf),
 *  where buses drive and stop in Australia: null where the ribbon says nothing of lanes or runs across the way of travel. */
export function kerbLane(h: RoadHit, dx: number, dz: number): number | null { return lanesOf(h, dx, dz, LN) ? LN.shift : null; }

/** Where a vehicle that was heading h0 (degrees) at (x0, z0) and reports h1 at (x1, z1) turned: where the line it was on
 *  meets the line it is on, if it turned enough and the two meet between the fixes. Off its route's shape, a bus going
 *  straight from one fix to the next cut each corner through the buildings on it. */
/** The way along the road `h` that lies nearest the heading (hx, hz), a unit vector: where the road runs within `cos`'s angle of
 *  it (60 degrees) and says which way it runs (not a junction's surface); else null. A standing bus's reported heading is its GPS's
 *  noise, and a line laid along it stood the bus across its road, out of its lane; a route's shape can run askew of the road too. */
export function roadWay(h: RoadHit, hx: number, hz: number, cos = 0.5): [number, number] | null {
  if (h.w <= 0) return null; let rx = h.gz, rz = -h.gx; const c = rx * hx + rz * hz; if (c < 0) { rx = -rx; rz = -rz; }
  return Math.abs(c) >= cos ? [rx, rz] : null;
}
export function corner(x0: number, z0: number, h0: number, x1: number, z1: number, h1: number): [number, number] | null {
  const ex = x1 - x0, ez = z1 - z0, L = Math.hypot(ex, ez); if (L < 15) return null;
  const a0 = (h0 * Math.PI) / 180, a1 = (h1 * Math.PI) / 180, ux = Math.sin(a0), uz = -Math.cos(a0), vx = Math.sin(a1), vz = -Math.cos(a1), cr = ux * vz - uz * vx;
  if (Math.abs(cr) < 0.42) return null;
  const a = (ex * vz - vx * ez) / cr, b = (ux * ez - uz * ex) / cr; if (a < 2 || b < 2 || a > L * 1.5 || b > L * 1.5) return null;
  return [x0 + a * ux, z0 + a * uz];
}

/** A bus on a road, for arrange(): where its route or fixes put it, which way it heads, and its lanes there. */
export interface Car {
  /** where it is before arrange() moves it */ x: number; z: number;
  /** the way it heads, a unit vector */ dx: number; dz: number;
  /** metres left of (x, z) to the middle of the lane by the left kerb, its lanes' spacing, and how many run its way */ kerb: number; lw: number; nl: number;
  len: number; /** stopped since this time, or 0 while moving */ stopAt: number;
  /** arrange()'s answer: metres in from the kerb lane, and metres back along its heading (negative: forward) */ inward: number; back: number;
}
const GAP = 2, LOOK = 14, CELL_A = 40;
/** Keep buses on a road out of each other's way, as traffic does. A stopped bus stands in the lane by the kerb, and one that
 *  stops at the same place after it stands behind it, in the order they stopped. A moving bus keeps to the kerb lane until a
 *  bus is in it within LOOK metres ahead or alongside; then it takes the first inner lane that is clear, and with none it
 *  pulls out a lane's width to pass a stopped bus, or falls in behind a moving one. Buses heading other ways are no matter. */
export function arrange(cars: Car[]): void {
  const order = cars.slice().sort((a, b) => (a.stopAt ? 0 : 1) - (b.stopAt ? 0 : 1) || a.stopAt - b.stopAt);
  const grid = new Map<number, { c: Car; x: number; z: number }[]>(), key = (q: number, r: number) => q * 100003 + r;
  const near = (x: number, z: number, f: (p: { c: Car; x: number; z: number }) => void) => { const q = Math.floor(x / CELL_A), r = Math.floor(z / CELL_A); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) grid.get(key(q + i, r + j))?.forEach(f); };
  for (const c of order) {
    const lx = c.dz, lz = -c.dx, at = (inward: number, back: number) => [c.x + lx * (c.kerb - inward) - c.dx * back, c.z + lz * (c.kerb - inward) - c.dz * back];
    // the placed buses in the way of this one, at a lane and a place back
    const clash = (inward: number, back: number, ahead: number) => {
      const [x, z] = at(inward, back), out: { c: Car; a: number }[] = [];
      near(x, z, (p) => {
        if (p.c.dx * c.dx + p.c.dz * c.dz < 0.7) return;
        const rx = p.x - x, rz = p.z - z, a = rx * c.dx + rz * c.dz, s = rx * lx + rz * lz, need = (c.len + p.c.len) / 2 + GAP;
        if (Math.abs(s) < 2.7 && a > -need && a < need + (a > 0 ? ahead : 0)) out.push({ c: p.c, a });
      });
      return out;
    };
    // behind (or, for a stopped bus that is well ahead of one that stopped first, in front of) whatever is in its lane
    const queue = (inward: number, frontOk: boolean) => {
      let back = 0;
      for (let k = 0; k < 8; k++) {
        const hit = clash(inward, back, 0); if (!hit.length) break;
        const { c: p, a } = hit[0], need = (c.len + p.len) / 2 + GAP; back += frontOk && a < -need / 2 ? -(need + a) : need - a;
      }
      return Math.max(-30, Math.min(80, back));
    };
    let inward = 0, back = 0;
    if (c.stopAt) back = queue(0, true);
    else {
      const k0 = clash(0, 0, LOOK);
      if (k0.length) {
        let j = 1; while (j < c.nl && clash(j * c.lw, 0, LOOK).length) j++;
        if (j < c.nl) inward = j * c.lw;
        else if (c.nl === 1 && k0.every((h) => h.c.stopAt)) inward = Math.min(c.lw, 3.2);
        else back = queue(0, false);
      }
    }
    c.inward = inward; c.back = back;
    const [x, z] = at(inward, back), q = Math.floor(x / CELL_A), r = Math.floor(z / CELL_A), k = key(q, r); (grid.get(k) ?? grid.set(k, []).get(k)!).push({ c, x, z });
  }
}

/** A line a vehicle runs along, as fleet.ts's Path gives it: its length, and its point and direction at a distance along it. */
export interface Line { len: number; at(s: number, o: { x: number; y: number; z: number; tx: number; tz: number; u: number }): unknown }
/** What a LaneLine reads of the city: whether the ground at a place has loaded, its height, and its roads (Tiles.road). */
export interface Ground { loaded(x: number, z: number): boolean; height(x: number, z: number): number; road(x: number, z: number, y: number, out: RoadHit, reach: number): boolean }
/** Where on a road a bus is, as LaneLine.at gives it: metres left of its line to the middle of the kerb lane, its lanes' spacing
 *  and how many run its way. */
export interface LaneAt { kerb: number; lw: number; nl: number }
/** How far apart a LaneLine looks, and over how far either side of a place it averages what it found. */
export const LANE_STEP = 10, LANE_SPAN = 30;
const NOT_YET = 0, FOUND = 1, NONE = 2;
/** A bus line's kerb lane along its length, each way, from the roads drawn under it: a bus follows the lane, moving from its
 *  line by what at() gives as it goes, rather than being pushed sideways to it from moment to moment. Read every LANE_STEP
 *  metres, the first time a bus asks about a stretch whose ground has loaded, and kept: at each place the road there, or the
 *  nearest one alongside within 12 m running the same way, at the line's height or, failing that, any within 40 m of it (a ramp
 *  or deck its line does not climb to). A junction's surface, or no road, gives nothing there. at() averages what was found
 *  within LANE_SPAN metres either side, nearer counting more, so the lane moves across only as fast as a lane does, widening
 *  or narrowing over tens of metres, and runs straight on through a junction. */
export class LaneLine {
  private st: [Uint8Array, Uint8Array]; private kerb: [Float32Array, Float32Array]; private lw: [Float32Array, Float32Array]; private nl: [Uint8Array, Uint8Array];
  private o = { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }; private hit: RoadHit = { d: 0, gx: 0, gz: 0, w: 0, lanes: 0, oneway: false, mat: 0, y: 0 }; private ln: Lanes = { shift: 0, n: 0, width: 0 };
  constructor(private line: Line, private ground: Ground) {
    const n = Math.floor(line.len / LANE_STEP) + 1, two = <T>(f: () => T): [T, T] => [f(), f()];
    this.st = two(() => new Uint8Array(n)); this.kerb = two(() => new Float32Array(n)); this.lw = two(() => new Float32Array(n)); this.nl = two(() => new Uint8Array(n));
  }
  /** The kerb lane at s along the line, travelling the way sgn says (1 along its order, -1 against it): false where nothing was
   *  found within LANE_SPAN metres, or its ground has not loaded. */
  at(s: number, sgn: number, out: LaneAt): boolean {
    const d = sgn < 0 ? 1 : 0, n = this.st[d].length, c = s / LANE_STEP, w = LANE_SPAN / LANE_STEP;
    let W = 0, K = 0, Lw = 0, Nl = 0, near = Infinity;
    for (let i = Math.max(0, Math.ceil(c - w)); i <= Math.min(n - 1, Math.floor(c + w)); i++) {
      if (this.st[d][i] === NOT_YET) this.look(i, d);
      if (this.st[d][i] !== FOUND) continue;
      const f = 1 - Math.abs(i - c) / (w + 1); W += f; K += f * this.kerb[d][i]; Lw += f * this.lw[d][i];
      if (Math.abs(i - c) < near) { near = Math.abs(i - c); Nl = this.nl[d][i]; }
    }
    if (!W) return false;
    out.kerb = K / W; out.lw = Lw / W; out.nl = Nl; return true;
  }
  private look(i: number, d: number) {
    const o = this.o; this.line.at(Math.min(i * LANE_STEP, this.line.len), o); const x = o.x, z = o.z, sg = d ? -1 : 1, dx = o.tx * sg, dz = o.tz * sg, lx = dz, lz = -dx;
    if (!this.ground.loaded(x, z)) return;
    const y = o.y === -1 ? this.ground.height(x, z) + 0.25 : o.y, R = this.hit, N = this.ln;
    this.st[d][i] = NONE;
    for (const reach of [6, 40]) for (const k of [0, 2, -2, 4, -4, 6, -6, 9, -9, 12, -12]) {
      if (!this.ground.road(x + lx * k, z + lz * k, y, R, reach)) continue;
      if (!lanesOf(R, dx, dz, N)) { if (k === 0 && R.w === 0) return; continue; }
      this.st[d][i] = FOUND; this.kerb[d][i] = Math.max(-12, Math.min(12, k + N.shift * (R.gx * lx + R.gz * lz))); this.lw[d][i] = N.width; this.nl[d][i] = N.n; return;
    }
  }
}
