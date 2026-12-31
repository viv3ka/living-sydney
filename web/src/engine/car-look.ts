/** How the simulated street cars look, and their meshes: read from car-look.json, which the car configurator (ui/car-fit.ts,
 *  opened with ?cars) writes. Nothing here needs three.js or a page, since the dev server checks what it is sent with it. */

/** Each number's range, for the configurator's sliders and for parseLook. */
export const RANGES = {
  /** how solid a car is, seen square on */ solid: [0, 1], /** how much more so where its faces turn away */ edgeSolid: [0, 1], /** how bright those edges are */ edgeGlow: [0, 4], /** how far in from them it reaches */ edgeWidth: [0.1, 1],
  /** how strongly the edges of its blocks are drawn as lines */ line: [0, 1], /** light of its own */ glow: [0, 1.5], /** drawn this many times life size */ size: [0.5, 3], /** how dark its shadow is */ shadow: [0, 0.8], /** how bright its lamps are at night */ lamps: [0, 2],
  /** how many pixels long a car is where paint takes over from models */ far: [3, 24], /** how solid the painted ones are */ painted: [0, 1],
} as const;
export type Num = keyof typeof RANGES;
export type Look = Record<Num, number> & { tone: string; glass: string; wheel: string; /** its far side, and what is behind it, show through */ inside: boolean; /** its body hides its own lamps, and what they throw on the road, from an eye on its other side */ hideLamps: boolean };
/** A block: its foot at height y0 from z0 to z1, w0 wide at the front and v0 at the back; its top from t0, at
 *  height y1 and w1 wide, back to t1, at height u1 and v1 wide. Forward is -z, in metres. */
export interface Block { y0: number; y1: number; u1: number; z0: number; z1: number; t0: number; t1: number; w0: number; w1: number; v0: number; v1: number; /** its sides are windows */ glass: boolean }
export interface Body { blocks: Block[]; wheels: { z: number[]; r: number; x: number }; lamps: { x: number; y: number } }
export interface CarLook { look: Look; car: Body; truck: Body }
export const BLOCK_KEYS = ['y0', 'y1', 'u1', 'z0', 'z1', 't0', 't1', 'w0', 'w1', 'v0', 'v1'] as const;
/** The most blocks and axles a body may have: every car on screen is drawn with all of them. */
export const MOST = { blocks: 8, axles: 5 };

/** What was given, checked field by field and nothing else kept; throws, saying which, on anything missing or out of range. */
export function parseLook(v: any): CarLook {
  const num = (x: unknown, a: number, b: number, at: string) => { if (typeof x !== 'number' || !(x >= a && x <= b)) throw new Error(`${at} must be a number from ${a} to ${b}`); return Math.round(x * 1000) / 1000; };
  const hex = (x: unknown, at: string) => { if (typeof x !== 'string' || !/^#[0-9a-f]{6}$/i.test(x)) throw new Error(`${at} must be a colour like #cbd2d9`); return x.toLowerCase(); };
  const flag = (x: unknown, at: string) => { if (typeof x !== 'boolean') throw new Error(`${at} must be true or false`); return x; };
  const list = (x: unknown, most: number, at: string): any[] => { if (!Array.isArray(x) || !x.length || x.length > most) throw new Error(`${at} must have 1 to ${most}`); return x; };
  const body = (b: any, at: string): Body => ({
    blocks: list(b?.blocks, MOST.blocks, at + '.blocks').map((q, i) => {
      const o = { glass: flag(q?.glass, `${at}.blocks[${i}].glass`) } as Block; // one saved when a block was as wide and as high at the back as at the front says only its front's
      for (const k of BLOCK_KEYS) o[k] = num(k === 'v0' ? q.v0 ?? q.w0 : k === 'v1' ? q.v1 ?? q.w1 : k === 'u1' ? q.u1 ?? q.y1 : q[k], 'yuwv'.includes(k[0]) ? 0 : -8, 'wv'.includes(k[0]) ? 4 : 'yu'.includes(k[0]) ? 6 : 8, `${at}.blocks[${i}].${k}`);
      if (o.y1 <= o.y0 || o.u1 <= o.y0 || o.z1 <= o.z0 || o.t1 < o.t0) throw new Error(`${at}.blocks[${i}] is inside out`); return o;
    }),
    wheels: { z: list(b?.wheels?.z, MOST.axles, at + '.wheels.z').map((z, i) => num(z, -8, 8, `${at}.wheels.z[${i}]`)), r: num(b.wheels.r, 0, 1.5, at + '.wheels.r'), x: num(b.wheels.x, 0, 2.5, at + '.wheels.x') },
    lamps: { x: num(b?.lamps?.x, 0, 2, at + '.lamps.x'), y: num(b.lamps.y, 0, 4, at + '.lamps.y') },
  });
  const l = v?.look ?? {}, look = { tone: hex(l.tone, 'look.tone'), glass: hex(l.glass, 'look.glass'), wheel: hex(l.wheel, 'look.wheel'), inside: flag(l.inside, 'look.inside'), hideLamps: flag(l.hideLamps ?? false, 'look.hideLamps') } as Look;
  for (const k of Object.keys(RANGES) as Num[]) look[k] = num(l[k], RANGES[k][0], RANGES[k][1], 'look.' + k);
  return { look, car: body(v.car, 'car'), truck: body(v.truck, 'truck') };
}
/** Half a body's length. */
export const halfOf = (b: Body) => Math.max(...b.blocks.flatMap((q) => [-q.z0, q.z1, -q.t0, q.t1]));
/** Half its width. */
export const wideOf = (b: Body) => Math.max(...b.blocks.flatMap((q) => [q.w0, q.w1, q.v0, q.v1])) / 2;
/** The plane of a block's side, as half its width at height y and z along it: a + b·y + c·z. Where the foot and the top taper
 *  differently the side is a little twisted, and this is the plane through its middle. */
export function sideOf(q: Block): [number, number, number] {
  const e = [q.v1 - q.w0, q.u1 - q.y0, q.t1 - q.z0], g = [q.w1 - q.v0, q.y1 - q.y0, q.t0 - q.z1]; e[0] /= 2; g[0] /= 2;
  const nx = e[1] * g[2] - e[2] * g[1], b = -(e[2] * g[0] - e[0] * g[2]) / nx, c = -(e[0] * g[1] - e[1] * g[0]) / nx;
  return [(q.w0 + q.w1 + q.v0 + q.v1) / 8 - b * (2 * q.y0 + q.y1 + q.u1) / 4 - c * (q.z0 + q.z1 + q.t0 + q.t1) / 4, b, c];
}

/** Where a body's lamps are: on whichever blocks reach furthest forward and back at their height, and no further out than that end
 *  is wide. Each is how far out, how far along, and half its width; null where the body has nothing at that height. */
export function lampsOf(b: Body): { front: [number, number, number]; back: [number, number, number] } | null {
  const y = b.lamps.y, end = (top: 'y1' | 'u1', z: 'z0' | 'z1', t: 't0' | 't1', w: 'w0' | 'v0', u: 'w1' | 'v1') => b.blocks.filter((q) => q.y0 <= y && q[top] >= y).map((q) => { const k = (y - q.y0) / (q[top] - q.y0); return [q[z] + (q[t] - q[z]) * k, (q[w] + (q[u] - q[w]) * k) / 2]; });
  const fs = end('y1', 'z0', 't0', 'w0', 'w1'), bs = end('u1', 'z1', 't1', 'v0', 'v1'); if (!fs.length || !bs.length) return null; const F = fs.reduce((p, q) => (q[0] < p[0] ? q : p)), B = bs.reduce((p, q) => (q[0] > p[0] ? q : p));
  const on = (z: number, half: number): [number, number, number] => { const r = Math.min(0.2, half / 2); return [Math.min(b.lamps.x, half - r), z, r]; }; return { front: on(F[0] - 0.03, F[1]), back: on(B[0] + 0.03, B[1]) };
}

/** A body's triangles: per corner a place, a normal, where it is on its
 *  face (0 to 1 each way, for the lines along a block's edges; 0.5 on what has none) and a part, 0 body, 1 glass, 2 wheel, 3 headlamp, 4 tail lamp. */
export function carMesh(b: Body): { p: number[]; n: number[]; e: number[]; k: number[] } {
  const P: number[] = [], N: number[] = [], E: number[] = [], K: number[] = [];
  const UV = [[0, 0], [1, 0], [1, 1], [0, 1]], face = (v: number[][], part: number) => {
    const [a, , c, d] = v, e = v[1], g = d ?? c, u = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], w = d ? [g[0] - e[0], g[1] - e[1], g[2] - e[2]] : [e[0] - a[0], e[1] - a[1], e[2] - a[2]], s = d ? 1 : -1;
    const n = [s * (u[1] * w[2] - u[2] * w[1]), s * (u[2] * w[0] - u[0] * w[2]), s * (u[0] * w[1] - u[1] * w[0])], l = Math.hypot(...n); if (l < 1e-6) return;
    for (let i = 1; i < v.length - 1; i++) for (const j of [0, i, i + 1]) { P.push(...v[j]); E.push(...(part < 2 ? UV[j] : [0.5, 0.5])); N.push(n[0] / l, n[1] / l, n[2] / l); K.push(part); }
  };
  for (const q of b.blocks) {
    const f = (w: number, v: number, y: number, u: number, s: number, t: number) => [[-w / 2, y, s], [w / 2, y, s], [v / 2, u, t], [-v / 2, u, t]], [a, e, c, d] = f(q.w0, q.v0, q.y0, q.y0, q.z0, q.z1), [A, E, C, D] = f(q.w1, q.v1, q.y1, q.u1, q.t0, q.t1), side = q.glass ? 1 : 0;
    face([D, C, E, A], 0); face([a, A, E, e], side); face([e, E, C, c], side); face([c, C, D, d], side); face([d, D, A, a], side);
  }
  const { r, x } = b.wheels; if (r > 0) for (const z of b.wheels.z) for (const s of [-1, 1]) face(Array.from({ length: 8 }, (_, i) => { const a = ((i + 0.5) / 8) * Math.PI * 2; return [s * x, r + Math.sin(a) * r, z - s * Math.cos(a) * r]; }), 2);
  const l = lampsOf(b), y = b.lamps.y, h = 0.08; if (l) for (const s of [-1, 1]) for (const [[x, z, r], d, part] of [[l.front, 1, 3], [l.back, -1, 4]] as const) { const m = s * x, e = r * d; face([[m - e, y - h, z], [m - e, y + h, z], [m + e, y + h, z], [m + e, y - h, z]], part); }
  return { p: P, n: N, e: E, k: K };
}
