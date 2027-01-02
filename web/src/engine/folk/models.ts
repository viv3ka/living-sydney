/** Everything of this folder that has a mesh, in one list: the cast, then what they ride. Each with its levels of detail, the sizes on
 *  the screen at which they change, and what its shader is told of it. */
import type * as THREE from 'three';
import { CAST, SLEEVE, THINGS, person, thing } from './people.ts';
import { simplify, type Level } from './simplify.ts';

export const MODELS = CAST.length + THINGS.length;
/** triangles at each level after the whole mesh: of a person, and of a bicycle */
export const TRIS = [1200, 680, 380, 210, 110, 60], THING_TRIS = [620, 360, 200, 110, 54, 26], WORN_TRIS = [130, 96, 64, 40, 24, 12], LEVELS = TRIS.length + 1;
/** where in the list a thing is */
export const thingAt = (kind: (typeof THINGS)[number]) => CAST.length + THINGS.indexOf(kind);
/** pixels a metre above which a level is drawn whole, and below which it has wholly become the next: from how far the next strays from
 *  the full mesh, `px` pixels at most, and never overlapping the next band, so that a level is whole when it takes over */
export interface Model { levels: Level[]; bands: [number, number][] }
export function model(i: number, px = 0.55): Model {
  const ride = i >= CAST.length, levels = ride ? simplify(thing(THINGS[i - CAST.length]), THINGS[i - CAST.length] === 'kaffiyeh' ? WORN_TRIS : THING_TRIS) : simplify(person(CAST[i], i + 1), TRIS), bands: [number, number][] = []; let top = Infinity;
  for (let l = 0; l < levels.length - 1; l++) { const e = Math.max(levels[l + 1].err, 1e-4), hi = Math.min(top, (px / e) * 1.5), lo = Math.min(hi / 1.45, (px / e) * 1.05); bands.push([hi, lo]); top = lo; }
  bands.push([0, 0]); return { levels, bands };
}
/** the level drawn at so many pixels a metre */
export const levelAt = (m: Model, ppm: number) => { let l = 0; while (l < m.levels.length - 1 && ppm <= m.bands[l][1]) l++; return l; };
export function uniformsOf(T: Pick<typeof import('three'), 'Vector3' | 'Vector4'>, i: number, band: [number, number], last: boolean): Record<string, THREE.IUniform> {
  const k = CAST[i], t = i - CAST.length, hat = { straw: 2, scarf: 3, cap: 0, bucket: 4, beanie: 5, helmet: 6 };
  return { uBand: { value: new T.Vector3(band[0], band[1], last ? 1 : 0) }, uThing: { value: t < 0 ? 0 : THINGS[t] === 'kaffiyeh' ? -1 : THINGS[t] === 'scooter' ? 2 : 1 }, uKid: { value: k?.child ? 1 : 0 }, uBag: { value: k?.bag === 'pack' ? 2 : k?.bag ? 1 : 0 }, uRun: { value: k?.runner ? 1 : 0 }, uAged: { value: k?.stick ? 2 : k?.old ? 1 : 0 },
    uMore: { value: new T.Vector4(k?.socks ? 1 : 0, k?.shoes === 'chunky' ? 0.034 : 0.019, k ? SLEEVE[k.top] : 0, k?.hat === 'scarf' ? 2 : k?.hair === 'fringe' ? 1 : 0) }, uPaint: { value: new T.Vector4(k?.glasses ?? 0, k?.paintTop ?? 0, k?.paintLeg ?? 0, k?.hat ? hat[k.hat] : k?.dress ? 1 : 0) } };
}
/** What is otherwise uniform of each model, a row each, for when all are drawn at once (folk-gl.ts TOGETHER): its seven levels' bands with
 *  what kind of thing it is; child, old, runner, bag; what is worn to be seen; its paint. */
export const WIDE = LEVELS + 3;
export function tableOf(T: Pick<typeof import('three'), 'Vector3' | 'Vector4'>, models: Model[]): Float32Array {
  const a = new Float32Array(WIDE * models.length * 4);
  models.forEach((m, i) => { const u = uniformsOf(T, i, [0, 0], false), v = (k: string) => u[k].value, at = (c: number, x: number[]) => a.set(x, (i * WIDE + c) * 4); m.bands.forEach((b, l) => at(l, [b[0], b[1], l === m.levels.length - 1 ? 1 : 0, v('uThing')])); at(LEVELS, [v('uKid'), v('uAged'), v('uRun'), v('uBag')]); at(LEVELS + 1, v('uMore').toArray()); at(LEVELS + 2, v('uPaint').toArray()); });
  return a;
}
/** Every level of every model in one geometry, and where each (model x LEVELS + level) lies in its index: the first byte, and how many. */
export function together(T: Pick<typeof import('three'), 'BufferAttribute' | 'BufferGeometry'>, models: Model[]): { g: THREE.BufferGeometry; first: Int32Array; count: Int32Array } {
  const all = models.flatMap((m) => m.levels), nv = all.reduce((s, l) => s + l.a.length / 4, 0), ni = all.reduce((s, l) => s + l.index.length, 0), a = new Float32Array(nv * 4), b = new Float32Array(nv * 3), shade = new Float32Array(nv * 2), index = new Uint32Array(ni), first = new Int32Array(all.length), count = new Int32Array(all.length); let v = 0, i = 0;
  all.forEach((l, k) => { a.set(l.a, v * 4); b.set(l.b, v * 3); shade.set(l.shade, v * 2); first[k] = i * 4; count[k] = l.index.length; for (let j = 0; j < l.index.length; j++) index[i++] = l.index[j] + v; v += l.a.length / 4; });
  const g = new T.BufferGeometry(), at = new T.BufferAttribute(b, 3); g.setAttribute('position', at); g.setAttribute('a', new T.BufferAttribute(a, 4)); g.setAttribute('b', at); g.setAttribute('shade', new T.BufferAttribute(shade, 2)); g.setIndex(new T.BufferAttribute(index, 1)); return { g, first, count };
}
/** the buffers of a level, as the shaders name them */
export function buffersOf(T: Pick<typeof import('three'), 'BufferAttribute' | 'InstancedBufferGeometry'>, L: Level): THREE.InstancedBufferGeometry {
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(L.b, 3)); g.setAttribute('a', new T.BufferAttribute(L.a, 4)); g.setAttribute('b', new T.BufferAttribute(L.b, 3)); g.setAttribute('shade', new T.BufferAttribute(L.shade, 2)); g.setIndex(new T.BufferAttribute(L.index, 1)); g.instanceCount = 0; return g;
}
