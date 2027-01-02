/** Everybody about to be drawn, in one table on the graphics card, and their poses (folk-gl.ts POSE_F) worked out there from it once a
 *  frame. A mesh of some of the cast at some level draws a run of the table, and its vertices look up whose they are and the limb they
 *  are on; so however many meshes there are, a frame sends one texture. */
import type * as THREE from 'three';
import { HEIGHT } from './people.ts';
import { ACROSS, CELLS, POSES, POSES_MAX, POSE_F, POSE_V } from './folk-gl.ts';

/** the parts of three.js used here: handed over, as engine/people.ts explains */
export type PoseKit = Pick<typeof import('three'), 'WebGLRenderTarget' | 'InstancedBufferGeometry' | 'BufferAttribute' | 'DataTexture' | 'Mesh' | 'RawShaderMaterial' | 'Scene' | 'Camera' | 'Vector2' | 'Vector4'>;
/** three.js's constants as numbers (tests/folk-city.test.ts holds them equal to three's) */
export const K = { FloatType: 1015, HalfFloatType: 1016, RGBAFormat: 1023, NearestFilter: 1003, GLSL3: '300 es', DoubleSide: 2, NoBlending: 0 } as const;
/** numbers a person: where (east, south, their way, the ground's height); who (three, and their pose with their face); how far
 *  faded in with the lamps' light on them, the slope they ride on, how far they had walked at time 0 and how fast they go; their body (bodyOf), and three spare */
const WIDE = 16;
export class Poses {
  n = 0; readonly uniforms: Record<'uPose0' | 'uPose1' | 'uPose2' | 'uPose3' | 'uFolk', { value: THREE.Texture }>;
  /** of each mesh: the first of the table it draws, and how many */ readonly first: Int32Array; readonly count: Int32Array;
  private readonly rough: Float32Array; private readonly of: Int32Array; private readonly table: Float32Array; private readonly tex: THREE.DataTexture;
  private readonly target: THREE.WebGLRenderTarget; private readonly mesh: THREE.Mesh; private readonly g: THREE.InstancedBufferGeometry; private readonly cam: THREE.Camera; private readonly scene: THREE.Scene; private readonly uT = { value: 0 };
  constructor(T: PoseKit, room: number, meshes: number, whole = true) {
    const rows = Math.ceil(room / ACROSS), w = ACROSS * CELLS; this.room = rows * ACROSS; this.g = new T.InstancedBufferGeometry(); this.cam = new T.Camera(); this.scene = new T.Scene();
    this.first = new Int32Array(meshes); this.count = new Int32Array(meshes); this.rough = new Float32Array(this.room * WIDE); this.table = new Float32Array(this.room * WIDE); this.of = new Int32Array(this.room);
    this.tex = new T.DataTexture(this.table, ACROSS * 4, rows, K.RGBAFormat as THREE.PixelFormat, K.FloatType as THREE.TextureDataType); this.tex.needsUpdate = true;
    this.target = new T.WebGLRenderTarget(w, rows, { count: POSES, type: whole ? K.FloatType : K.HalfFloatType, format: K.RGBAFormat, minFilter: K.NearestFilter, magFilter: K.NearestFilter, depthBuffer: false, generateMipmaps: false });
    const [a, b, c, d] = this.target.textures; this.uniforms = { uPose0: { value: a }, uPose1: { value: b }, uPose2: { value: c }, uPose3: { value: d }, uFolk: { value: this.tex } };
    this.g.setAttribute('position', new T.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]), 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]);
    this.mesh = new T.Mesh(this.g, new T.RawShaderMaterial({ glslVersion: K.GLSL3, vertexShader: POSE_V, fragmentShader: POSE_F, depthTest: false, depthWrite: false, side: K.DoubleSide, blending: K.NoBlending, uniforms: { uT: this.uT, uFolk: this.uniforms.uFolk, uSize: { value: new T.Vector2(w, rows) }, uTalls: { value: new T.Vector4(...HEIGHT.woman, ...HEIGHT.man) } } }));
    this.mesh.frustumCulled = false; this.scene.add(this.mesh);
  }
  readonly room: number;
  clear() { this.n = 0; }
  /** Put somebody in, to be drawn by mesh `m`; false when there is no more room. */
  add(m: number, x: number, z: number, way: number, y: number, who: readonly number[], pose: number, face: number, fade: number, lamp: number, s: number, v: number, body: number, slope = 0): boolean {
    if (this.n >= this.room) return false; const A = this.rough; let o = this.n * WIDE; this.of[this.n++] = m;
    A[o++] = x; A[o++] = z; A[o++] = way; A[o++] = y; A[o++] = who[0]; A[o++] = who[1]; A[o++] = who[2]; A[o++] = pose + POSES_MAX * face; A[o++] = Math.round(Math.min(1, Math.max(0, lamp)) * 63) + 0.98 * Math.min(1, Math.max(0, fade)); A[o++] = slope; A[o++] = s; A[o++] = v; A[o] = body; return true;
  }
  /** They are all in: sorted by mesh, and sent. */
  sort() {
    const { first, count, of, n, rough, table } = this; count.fill(0); for (let i = 0; i < n; i++) count[of[i]]++; let at = 0; for (let m = 0; m < count.length; m++) { first[m] = at; at += count[m]; }
    const next = first.slice(); for (let i = 0; i < n; i++) { const o = i * WIDE, t = next[of[i]]++ * WIDE; for (let k = 0; k < 13; k++) table[t + k] = rough[o + k]; }
    this.g.instanceCount = n; this.tex.clearUpdateRanges(); const row = ACROSS * WIDE; for (let y = 0; y * ACROSS < n; y++) this.tex.addUpdateRange(y * row, row); if (n) this.tex.needsUpdate = true;
  }
  render(r: THREE.WebGLRenderer, t: number) { this.uT.value = t; const was = r.getRenderTarget(), auto = r.autoClear; r.autoClear = false; r.setRenderTarget(this.target); r.render(this.scene, this.cam); r.setRenderTarget(was); r.autoClear = auto; }
}
