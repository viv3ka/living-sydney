/** The textures of poses (folk-gl.ts POSE_F): everybody about to be drawn is put in, their poses are worked out on the graphics card
 *  once, and each vertex of them then looks up the limb it is on. */
import * as THREE from 'three';
import { HEIGHT } from './people.ts';
import { CELLS, POSES, POSE_F, POSE_V } from './folk-gl.ts';

const ACROSS = 256;
export class Poses {
  n = 0; readonly uniforms: Record<'uPose0' | 'uPose1' | 'uPose2' | 'uPose3', { value: THREE.Texture }>;
  private readonly who: THREE.InstancedBufferAttribute; private readonly go: THREE.InstancedBufferAttribute; private readonly slot: THREE.InstancedBufferAttribute;
  private readonly target: THREE.WebGLRenderTarget; private readonly mesh: THREE.Mesh; private readonly g = new THREE.InstancedBufferGeometry(); private readonly cam = new THREE.Camera(); private readonly scene = new THREE.Scene(); private readonly uT = { value: 0 };
  constructor(readonly room: number, whole = true) {
    const rows = Math.ceil(room / ACROSS), w = ACROSS * CELLS, A = (s: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(room * s), s); a.setUsage(THREE.DynamicDrawUsage); return a; };
    this.target = new THREE.WebGLRenderTarget(w, rows, { count: POSES, type: whole ? THREE.FloatType : THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, generateMipmaps: false });
    const [a, b, c, d] = this.target.textures; this.uniforms = { uPose0: { value: a }, uPose1: { value: b }, uPose2: { value: c }, uPose3: { value: d } };
    this.who = A(4); this.go = A(2); this.slot = A(3); this.g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]), 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]); this.g.setAttribute('who', this.who); this.g.setAttribute('go', this.go); this.g.setAttribute('slot', this.slot);
    this.mesh = new THREE.Mesh(this.g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: POSE_V, fragmentShader: POSE_F, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.NoBlending, uniforms: { uT: this.uT, uSize: { value: new THREE.Vector2(w, rows) }, uTalls: { value: new THREE.Vector4(...HEIGHT.woman, ...HEIGHT.man) } } }));
    this.mesh.frustumCulled = false; this.scene.add(this.mesh);
  }
  /** Put somebody in, and write where they are to `slots` at `i`: how they look and what they do, how far and how fast they go, and their body */
  add(who: readonly number[], pose: number, s: number, v: number, body: number, slots: Float32Array, i: number) {
    const n = this.n++, x = (n % ACROSS) * CELLS, y = Math.floor(n / ACROSS), W = this.who.array as Float32Array, G = this.go.array as Float32Array, S = this.slot.array as Float32Array;
    W[n * 4] = who[0]; W[n * 4 + 1] = who[1]; W[n * 4 + 2] = who[2]; W[n * 4 + 3] = pose; G[n * 2] = s; G[n * 2 + 1] = v; S[n * 3] = slots[i * 2] = x; S[n * 3 + 1] = slots[i * 2 + 1] = y; S[n * 3 + 2] = body;
  }
  /** They have all been put in, and differ from last time */
  sent() { for (const a of [this.who, this.go, this.slot]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } this.g.instanceCount = this.n; }
  render(r: THREE.WebGLRenderer, t: number) { this.uT.value = t; const was = r.getRenderTarget(), auto = r.autoClear; r.autoClear = false; r.setRenderTarget(this.target); r.render(this.scene, this.cam); r.setRenderTarget(was); r.autoClear = auto; }
}
