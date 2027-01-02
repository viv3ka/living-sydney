/** Everybody about to be drawn, in one table on the graphics card, and, for thousands, their poses (folk-gl.ts POSE_F) worked out there
 *  from it once a frame. A mesh of some of the cast at some level draws a run of the table, and its vertices look up whose they are and the limb they
 *  are on; so however many meshes there are, a frame sends one texture. */
import type * as THREE from 'three';
import { HEIGHT } from './people.ts';
import { LEVELS } from './models.ts';
import { ACROSS, CELLS, POSES, POSES_MAX, POSE_F, POSE_V } from './folk-gl.ts';

/** the parts of three.js used here: handed over, as engine/people.ts explains */
export type TableKit = Pick<typeof import('three'), 'DataTexture' | 'Vector4'>;
export type PoseKit = TableKit & Pick<typeof import('three'), 'WebGLRenderTarget' | 'InstancedBufferGeometry' | 'BufferAttribute' | 'Mesh' | 'RawShaderMaterial' | 'Scene' | 'Camera' | 'Vector2'>;
/** three.js's constants as numbers (tests/folk-city.test.ts holds them equal to three's) */
export const K = { FloatType: 1015, HalfFloatType: 1016, RGBAFormat: 1023, NearestFilter: 1003, GLSL3: '300 es', DoubleSide: 2, NoBlending: 0 } as const;
/** numbers a person: where (east, south, their way, the ground's height); who (three, and their pose with their face); how far
 *  faded in with the lamps' light on them, the slope they ride on, how far they had walked at time 0 and how fast they go; their body (bodyOf); which model this is and at which level; one spare */
const WIDE = 16;
export class Poses {
  n = 0; readonly uniforms: Record<string, { value: unknown }>; readonly room: number;
  /** of each mesh: the first of the table it draws, and how many */ readonly first: Int32Array; readonly count: Int32Array; /** of each in the table, its mesh */ readonly mesh: Int32Array;
  private readonly rough: Float32Array; private readonly of: Int32Array; private readonly table: Float32Array; private readonly tex: THREE.DataTexture;
  private readonly pass: { target: THREE.WebGLRenderTarget; g: THREE.InstancedBufferGeometry; cam: THREE.Camera; scene: THREE.Scene; uT: { value: number } } | null = null;
  /** `posed`: with a pass that works the poses out into textures; half floats where a card can draw no others */
  constructor(T: TableKit, room: number, meshes: number);
  constructor(T: PoseKit, room: number, meshes: number, posed: 'half' | 'whole');
  constructor(kit: TableKit, room: number, meshes: number, posed: false | 'half' | 'whole' = false) {
    const T = kit as PoseKit;
    const rows = Math.ceil(room / ACROSS), w = ACROSS * CELLS; this.room = rows * ACROSS;
    this.first = new Int32Array(meshes); this.count = new Int32Array(meshes); this.rough = new Float32Array(this.room * WIDE); this.table = new Float32Array(this.room * WIDE); this.of = new Int32Array(this.room); this.mesh = new Int32Array(this.room);
    this.tex = new T.DataTexture(this.table, ACROSS * 4, rows, K.RGBAFormat as THREE.PixelFormat, K.FloatType as THREE.TextureDataType); this.tex.needsUpdate = true;
    this.uniforms = { uFolk: { value: this.tex }, uTalls: { value: new T.Vector4(...HEIGHT.woman, ...HEIGHT.man) } }; if (!posed) return;
    const target = new T.WebGLRenderTarget(w, rows, { count: POSES, type: posed === 'whole' ? K.FloatType : K.HalfFloatType, format: K.RGBAFormat, minFilter: K.NearestFilter, magFilter: K.NearestFilter, depthBuffer: false, generateMipmaps: false }), g = new T.InstancedBufferGeometry(), scene = new T.Scene(), uT = { value: 0 };
    target.textures.forEach((x, i) => { this.uniforms['uPose' + i] = { value: x }; });
    g.setAttribute('position', new T.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const quad = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: K.GLSL3, vertexShader: POSE_V, fragmentShader: POSE_F, depthTest: false, depthWrite: false, side: K.DoubleSide, blending: K.NoBlending, uniforms: { uT, uFolk: this.uniforms.uFolk, uSize: { value: new T.Vector2(w, rows) }, uTalls: this.uniforms.uTalls } }));
    quad.frustumCulled = false; scene.add(quad); this.pass = { target, g, cam: new T.Camera(), scene, uT };
  }
  clear() { this.n = 0; }
  /** Put somebody in, to be drawn by mesh `m`; false when there is no more room. */
  add(m: number, x: number, z: number, way: number, y: number, who: readonly number[], pose: number, face: number, fade: number, lamp: number, s: number, v: number, body: number, slope = 0): boolean {
    if (this.n >= this.room) return false; const A = this.rough; let o = this.n * WIDE; this.of[this.n++] = m;
    A[o++] = x; A[o++] = z; A[o++] = way; A[o++] = y; A[o++] = who[0]; A[o++] = who[1]; A[o++] = who[2]; A[o++] = pose + POSES_MAX * face; A[o++] = Math.round(Math.min(1, Math.max(0, lamp)) * 63) + 0.98 * Math.min(1, Math.max(0, fade)); A[o++] = slope; A[o++] = s; A[o++] = v; A[o++] = body; A[o++] = Math.floor(m / LEVELS); A[o] = m % LEVELS; return true;
  }
  /** They are all in: sorted by mesh, and sent. */
  sort() {
    const { first, count, of, n, rough, table } = this; count.fill(0); for (let i = 0; i < n; i++) count[of[i]]++; let at = 0; for (let m = 0; m < count.length; m++) { first[m] = at; at += count[m]; }
    const next = first.slice(); for (let i = 0; i < n; i++) { const o = i * WIDE, at = next[of[i]]++, t = at * WIDE; this.mesh[at] = of[i]; for (let k = 0; k < 15; k++) table[t + k] = rough[o + k]; }
    if (this.pass) this.pass.g.instanceCount = n; this.tex.clearUpdateRanges(); const row = ACROSS * WIDE; for (let y = 0; y * ACROSS < n; y++) this.tex.addUpdateRange(y * row, row); if (n) this.tex.needsUpdate = true;
  }
  render(r: THREE.WebGLRenderer, t: number) { const p = this.pass; if (!p) return; p.uT.value = t; const was = r.getRenderTarget(), auto = r.autoClear; r.autoClear = false; r.setRenderTarget(p.target); r.render(p.scene, p.cam); r.setRenderTarget(was); r.autoClear = auto; }
}
