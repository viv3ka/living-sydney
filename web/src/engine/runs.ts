/**
 * A tile drawn in runs of its triangles. A tile is one mesh, and each time it is drawn (the picture, the shadow map, the water's mirror,
 * the selection's mask) only those of its chunks are that can be seen there: those in view, and of a far tile those no near tile covers.
 * Each is drawn at the level that suits how large it is there (chunks.ts). Neighbouring runs go as one draw, and so does a small gap between them.
 */
import * as THREE from 'three';
import { levelFor, type Chunk } from './chunks.ts';

export interface Parted { chunks: Chunk[]; full: THREE.BufferAttribute; /** the reduced meshes, once they have come, and the first level there is */ less: THREE.BufferAttribute | null; runs: Uint32Array | null; first: number }
/** What a tile's surroundings say of how to draw it, asked each time. */
export interface How { /** bits of the kilometres a near tile covers, by chunk; 0 for none */ mask: number; /** chunks drawn whether or not they are in view */ loose: boolean; /** a far tile, which the picture has whole where no near tile covers any of it: there are hundreds, and light */ far?: boolean; /** metres the mesh may be out by for each metre the eye is off, and in the shadow map; 0 for the full mesh */ out: number; shade: number }
/** Indices not worth a draw call to leave out. */
const GAP = 9000;
const ball = new THREE.Sphere(), view = new THREE.Frustum(), both = new THREE.Matrix4();

/** The runs to draw: [level or -1, from, count, ...], levels being an index into ERRORS. */
export function runsOf(P: Pick<Parted, 'chunks' | 'runs' | 'first'>, cam: THREE.Camera, cx: number, cz: number, how: How, out: number[]): number[] {
  out.length = 0; view.setFromProjectionMatrix(both.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const flat = (cam as THREE.OrthographicCamera).isOrthographicCamera, e = cam.matrixWorld.elements, N = P.chunks.length;
  for (let k = 0; k < N; k++) {
    const c = P.chunks[k]; if (!c.count || (k < 16 && how.mask && (how.mask >> k) & 1)) continue; const x = cx + c.x, z = cz + c.z; ball.center.set(x, c.y, z); ball.radius = c.r; if (!how.loose && !view.intersectsSphere(ball)) continue;
    let l = P.runs ? levelFor(flat ? how.shade : how.out * Math.max(0, Math.hypot(e[12] - x, e[13] - c.y, e[14] - z) - c.r)) : -1; if (l < P.first) l = -1;
    const from = l < 0 ? c.from : P.runs![l * N + k], count = l < 0 ? c.count : P.runs![l * N + k + 1] - from; if (!count) continue;
    const o = out.length - 3; if (o >= 0 && out[o] === l && from >= out[o + 1] && from - out[o + 1] - out[o + 2] <= GAP) out[o + 2] = from + count - out[o + 1]; else out.push(l, from, count);
  }
  return out;
}

/** Has `o`, a tile's mesh about (cx, cz), drawn in runs. `first`: what else is to be done before it is drawn. */
export function inRuns(o: THREE.Mesh, P: Parted, cx: number, cz: number, how: () => How, first?: (mat: THREE.Material) => void): void {
  const runs: number[] = [], take = (g: THREE.BufferGeometry, k: number) => { g.index = runs[k] < 0 ? P.full : P.less; g.setDrawRange(runs[k + 1], runs[k + 2]); };
  o.onBeforeRender = (_r, _s, cam, g, mat) => { first?.(mat); const h = how(); if (h.far && !h.mask && !(cam as THREE.OrthographicCamera).isOrthographicCamera) { runs.length = 0; g.index = P.full; g.setDrawRange(0, P.full.count); return; } runsOf(P, cam, cx, cz, h, runs); if (runs.length) take(g, 0); else { g.index = P.full; g.setDrawRange(0, 0); } };
  o.onAfterRender = (r, s, cam, g, mat) => { for (let k = 3; k < runs.length; k += 3) { take(g, k); r.renderBufferDirect(cam, s, g, mat, o, null as unknown as THREE.GeometryGroup); } };
}
/** three.js frees what a geometry holds when it is disposed of, and this one holds one index at a time: have it hold both. */
export function holdAll(g: THREE.BufferGeometry, P: Parted): void { const A = g.attributes as Record<string, unknown>; A.full = P.full; if (P.less) A.less = P.less; }
