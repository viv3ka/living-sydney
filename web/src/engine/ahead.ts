/**
 * What is planned, for the years past today. tools/years/bake_ahead.py writes every plan as outlines with heights, and which of the
 * buildings in the tiles each would replace; here they are raised as plain shapes, coloured by how far along they are. The shaders
 * do the rest (era.ts): a plan goes up over the year before the one it is expected in, and what stood there goes over the year before that.
 */
import * as THREE from 'three';
import { ERA_BASE } from './era.ts';
import type { Engine } from './engine.ts';

export type Status = 'building' | 'approved' | 'applied';
/** A prism: metres above the sea at its foot and top, then rings of x, z in metres, the first its outline and the rest holes. */
export type Part = [number, number, ...number[][]];
export interface Plan { id: string; name: string; /** its address, where the name is not that */ at?: string; status: Status; /** how far it has got, where the status alone says too much */ stage?: string; /** the year is its builders' own */ told?: 1; /** its floors were worked out from its homes and site */ rough?: 1; /** when it is expected to be finished */ year: number; floors?: number; uses?: string[]; permit?: string; /** the year it was applied for */ since?: number; /** designs for the same ground that it would replace */ earlier?: string[]; /** its shape was made from its lot */ lot?: 1; /** where this one is described, when not by the city's source */ source?: { name: string; url: string }; parts: Part[] }
export interface Gone { /** buildings in the tile, to know it by */ n: number; /** pairs: which, and the year it has gone */ run: number[]; row: number[] }
export interface AheadFile { made: number; to: number; source: { name: string; url: string; /** how the years were come by, for a plan that has none of its own */ year: string; /** what this city's source can say of each colour, where not the usual */ words?: Partial<Record<Status, string>> }; plans: Plan[]; gone: Record<string, Gone> }
export const COLOURS: Record<Status, [number, number, number]> = { building: [188, 98, 34], approved: [62, 112, 138], applied: [122, 96, 152] };
const SC = 32767 / 16, CELL = 2000;

/** The box (x0, z0, x1, z1) round a plan, its foot and its top. */
export function extent(p: Plan) { const b = [Infinity, Infinity, -Infinity, -Infinity]; let y0 = Infinity, y1 = -Infinity; for (const [lo, hi, ring] of p.parts) { y0 = Math.min(y0, lo); y1 = Math.max(y1, hi); for (let i = 0; i < ring.length; i += 2) { b[0] = Math.min(b[0], ring[i]); b[1] = Math.min(b[1], ring[i + 1]); b[2] = Math.max(b[2], ring[i]); b[3] = Math.max(b[3], ring[i + 1]); } } return { box: b as [number, number, number, number], base: y0, top: y1 }; }
const inside = (r: number[], x: number, z: number) => { let on = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > z !== r[j + 1] > z && x < ((r[j] - r[i]) * (z - r[i + 1])) / (r[j + 1] - r[i + 1]) + r[i]) on = !on; return on; };
/** How far along a ray a prism is met, or Infinity: by its top, or by a wall. */
export function meet(part: Part, o: { x: number; y: number; z: number }, d: { x: number; y: number; z: number }): number {
  const [lo, hi, ...rings] = part; let best = Infinity;
  if (d.y) { const t = (hi - o.y) / d.y, x = o.x + d.x * t, z = o.z + d.z * t; if (t > 0 && inside(rings[0], x, z) && !rings.slice(1).some((r) => inside(r, x, z))) best = t; }
  for (const r of rings) for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) {
    const ex = r[i] - r[j], ez = r[i + 1] - r[j + 1], k = d.x * ez - d.z * ex; if (!k) continue; const wx = r[j] - o.x, wz = r[j + 1] - o.z, t = (wx * ez - wz * ex) / k, u = (wx * d.z - wz * d.x) / k, y = o.y + d.y * t;
    if (t > 0 && t < best && u >= 0 && u <= 1 && y >= lo && y <= hi) best = t;
  }
  return best;
}
/** The prisms as triangles about (cx, cz), in the form of the building tiles: points in sixteenths of a metre with a painted piece's height (tools/bake/fine.py), colours, and era bytes. */
export function raise(plans: Plan[], cx: number, cz: number) {
  const P: number[] = [], A: number[] = [], E: number[] = [], I: number[] = [], q = (v: number) => Math.round(v * 16), soon = new Date().getFullYear() + 1; // one due this year is seen to go up in the first of the years ahead
  for (const p of plans) {
    const c = COLOURS[p.status], foot = extent(p).base, put = (x: number, y: number, z: number) => { P.push(q(x - cx), q(y), q(z - cz), Math.min(511, Math.round(y - foot)) * 64 + 42); A.push(...c, 17); E.push(Math.min(255, Math.max(p.year, soon) - ERA_BASE), 2, 0, 1); return P.length / 4 - 1; };
    for (const [lo, hi, ...rings] of p.parts) {
      const V = rings.map((r) => Array.from({ length: r.length / 2 }, (_, i) => new THREE.Vector2(r[i * 2], r[i * 2 + 1]))), flat = V.flat(), at = flat.map((v) => put(v.x, hi, v.y));
      for (const [a, b, e] of THREE.ShapeUtils.triangulateShape(V[0], V.slice(1))) { const up = (flat[b].x - flat[a].x) * (flat[e].y - flat[a].y) - (flat[b].y - flat[a].y) * (flat[e].x - flat[a].x) < 0; I.push(at[a], at[up ? b : e], at[up ? e : b]); }
      // walls, wound to face outward, and carried a little into the ground, which slopes
      V.forEach((r, n) => { const out = THREE.ShapeUtils.area(r) > 0 === (n === 0), R = out ? r : [...r].reverse(); R.forEach((a, i) => { const b = R[(i + 1) % R.length], k = [put(a.x, lo - 3, a.y), put(b.x, lo - 3, b.y), put(b.x, hi, b.y), put(a.x, hi, a.y)]; I.push(k[0], k[2], k[1], k[0], k[3], k[2]); }); });
    }
  }
  return { pos: new Int16Array(P), attr: new Uint8Array(A), era: new Uint8Array(E), index: new Uint32Array(I) };
}

export class Ahead {
  /** the plans drawn, for the selection's outline too (tiles.ts) */ readonly meshes: THREE.Mesh[] = []; readonly last: number;
  private constructor(en: Engine, readonly file: AheadFile) {
    this.last = file.to; const cells = new Map<string, Plan[]>();
    for (const p of file.plans) { const { box: b } = extent(p), k = `${Math.floor((b[0] + b[2]) / 2 / CELL)},${Math.floor((b[1] + b[3]) / 2 / CELL)}`; if (!cells.get(k)?.push(p)) cells.set(k, [p]); }
    for (const [k, plans] of cells) {
      const [i, j] = k.split(',').map(Number), cx = (i + 0.5) * CELL, cz = (j + 0.5) * CELL, m = raise(plans, cx, cz), g = new THREE.BufferGeometry();
      g.setAttribute('pos4', new THREE.BufferAttribute(m.pos, 4, true)); g.setAttribute('attr', new THREE.BufferAttribute(m.attr, 4, true)); g.setAttribute('era', new THREE.BufferAttribute(m.era, 4, true)); g.setIndex(new THREE.BufferAttribute(m.index, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 100 / SC, 0), (CELL * 0.9) / SC);
      const o = new THREE.Mesh(g, en.city.buildingMaterials()[0]); o.position.set(cx, 0, cz); o.scale.setScalar(SC); o.renderOrder = 7; o.matrixAutoUpdate = false; o.updateMatrix(); o.visible = false; o.userData.sink = en.city.sinkD; o.userData.land = true;
      en.scene.add(o); en.casters.push(o); this.meshes.push(o);
    }
  }
  /** Null where a city has no plans. */
  static async open(en: Engine): Promise<Ahead | null> { const r = await fetch('city/y/ahead.json', { cache: 'no-cache' }); return r.ok ? new Ahead(en, await r.json()) : null; }
  show(on: boolean) { for (const m of this.meshes) m.visible = on; }
  readonly extent = extent;
  /** How many of each are up in a year. */
  count(year: number): Record<Status, number> { const n = { building: 0, approved: 0, applied: 0 }; for (const p of this.file.plans) if (p.year <= year) n[p.status]++; return n; }
  /** The first plan a ray meets that is up in this year, and how far along. */
  pick(ray: THREE.Ray, year: number): { plan: Plan; dist: number } | null {
    let best: { plan: Plan; dist: number } | null = null; for (const plan of this.file.plans) { if (plan.year > year + 0.5) continue; for (const part of plan.parts) { const dist = meet(part, ray.origin, ray.direction); if (dist < (best?.dist ?? Infinity)) best = { plan, dist }; } } return best;
  }
}
