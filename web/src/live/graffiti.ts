/**
 * Graffiti on the city's walls, from the wiki (shared/graffiti.ts). A piece is laid on the wall that is there: the wall's surface is found behind each small
 * square of it, and squares where there is no wall at that depth (a window, a pipe, the sky past a corner) are left bare. Those near the camera alone are made.
 * `Chooser` is how a visitor picks a stretch of wall to paint, which they do on the wiki's own page.
 */
import * as THREE from 'three';
import { axes, type Art, type Piece, type Stroke } from '../../../shared/graffiti.ts';
import { toLat, toLon, toX, toZ } from '../../../shared/geo.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../engine/env.ts';
import type { Engine } from '../engine/engine.ts';

/** Made within NEAR metres of the camera, and let go past FAR. */
const NEAR = 220, FAR = 300;
/** How far the wall may be from where the piece was laid, in front or behind, and how level with the rest of it a square must be to take paint. */
const REACH = 0.8, LEVEL = 0.07;
type Ray = (o: THREE.Vector3, d: THREE.Vector3, far: number) => { d: number } | null;

/** The squares of a piece that have wall behind them: `on`, row by row from the lower left, and how far the wall stands out from where the piece says it is. Null where there is no wall. */
export function surface(a: Art, ray: Ray): { cols: number; rows: number; on: Uint8Array; out: number } | null {
  const cell = Math.max(0.1, Math.sqrt((a.w * a.h) / 5000)), cols = Math.ceil(a.w / cell), rows = Math.ceil(a.h / cell), { out, right } = axes(a.faces), x = toX(a.lon), z = toZ(a.lat), depth = new Float32Array(cols * rows).fill(NaN), o = new THREE.Vector3(), d = new THREE.Vector3(-out[0], 0, -out[1]), found: number[] = [];
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const u = ((i + 0.5) / cols - 0.5) * a.w; o.set(x + right[0] * u + out[0] * REACH, a.foot + ((j + 0.5) / rows) * a.h, z + right[1] * u + out[1] * REACH); const h = ray(o, d, REACH * 2); if (h) found.push((depth[j * cols + i] = REACH - h.d)); }
  if (found.length < 4) return null;
  // the wall is where most of it is: the depth with the most squares about it
  found.sort((p, q) => p - q); let best = 0, at = 0; for (let i = 0, k = 0; k < found.length; k++) { while (found[k] - found[i] > LEVEL) i++; if (k - i + 1 > best) { best = k - i + 1; at = found[(i + k) >> 1]; } }
  const on = new Uint8Array(cols * rows); for (let i = 0; i < on.length; i++) on[i] = Math.abs(depth[i] - at) <= LEVEL ? 1 : 0; return { cols, rows, on, out: at };
}
/** A sprayed line is soft at its edges: the same line four times, from wide and faint to narrow and full. The wiki's own pages have the same numbers. */
const MIST = [[1, 0.1], [0.84, 0.2], [0.69, 0.4], [0.55, 1]];
/** Strokes laid on a canvas. */
export function lay(g: CanvasRenderingContext2D, strokes: Stroke[], h: number, scale: number): void {
  g.lineCap = g.lineJoin = 'round'; const line = (p: number[], w: number) => { g.lineWidth = Math.max(0.6, w * scale); g.beginPath(); g.moveTo(p[0] * scale, (h - p[1]) * scale); if (p.length === 2) g.lineTo(p[0] * scale + 0.01, (h - p[1]) * scale); for (let i = 2; i < p.length; i += 2) g.lineTo(p[i] * scale, (h - p[i + 1]) * scale); g.stroke(); };
  for (const s of strokes) { g.strokeStyle = s.c; if (s.k === 'spray') for (const [w, o] of MIST) { g.globalAlpha = o; line(s.p, s.w * w); } else line(s.p, s.w); }
}
function mesh(a: Art, s: NonNullable<ReturnType<typeof surface>>, order: number): THREE.Mesh {
  const { out, right } = axes(a.faces), x = toX(a.lon), z = toZ(a.lat), P: number[] = [], T: number[] = [], I: number[] = [], off = s.out + 0.02;
  // each row's runs of squares, as one rectangle each
  for (let j = 0; j < s.rows; j++) for (let i = 0; i < s.cols; i++) { if (!s.on[j * s.cols + i]) continue; let e = i; while (e < s.cols && s.on[j * s.cols + e]) e++; const n = P.length / 3; for (const [q, r] of [[i, j], [e, j], [e, j + 1], [i, j + 1]]) { const u = (q / s.cols - 0.5) * a.w; P.push(right[0] * u + out[0] * off, (r / s.rows) * a.h, right[1] * u + out[1] * off); T.push(q / s.cols, r / s.rows); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); i = e; }
  const c = document.createElement('canvas'), k = Math.min(160, 2048 / a.w, 2048 / a.h); c.width = Math.round(a.w * k); c.height = Math.round(a.h * k); lay(c.getContext('2d')!, a.strokes, a.h * 1000, c.width / (a.w * 1000));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.premultiplyAlpha = true;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...U, uPaint: { value: t }, uFace: { value: new THREE.Vector3(out[0], 0, out[1]) } }, transparent: true, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 - order,
    vertexShader: COMMON_VERT + /* glsl */ `varying vec3 vW; varying vec2 vT; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vT=uv; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: COMMON_FRAG + /* glsl */ `varying vec3 vW; varying vec2 vT; uniform sampler2D uPaint; uniform vec3 uFace;
void main(){ vec4 p=texture2D(uPaint,vT); if(p.a<.004) discard; gl_FragColor=vec4(fog(lit(p.rgb/p.a,uFace,vW,.9),vW,cameraPosition)*p.a,p.a); }` }));
  m.position.set(x, a.foot, z); m.renderOrder = 20 + order; return m;
}
const letGo = (m: THREE.Mesh) => { m.removeFromParent(); m.geometry.dispose(); const t = m.material as THREE.ShaderMaterial; (t.uniforms.uPaint.value as THREE.Texture).dispose(); t.dispose(); };

export class Graffiti {
  group = new THREE.Group(); private made = new Map<string, THREE.Mesh | null>(); private wait = 0; private tried = new Map<string, number>();
  constructor(private en: Engine, /** the first painted first */ readonly pieces: Piece[]) { en.scene.add(this.group); }
  /** Makes and lets go a piece at a time, a few times a second; `show` is false in another year, or with the layer off. */
  update(now: number, show: boolean): void {
    this.group.visible = show; if (!show || now < this.wait) return; this.wait = now + 150; const c = this.en.rig.cam.position, far = (p: Piece) => Math.hypot(toX(p.art.lon) - c.x, p.art.foot - c.y, toZ(p.art.lat) - c.z); let next: Piece | null = null, least = NEAR;
    for (const p of this.pieces) { const d = far(p), m = this.made.get(p.id); if (m !== undefined) { if (d > FAR) { if (m) letGo(m); this.made.delete(p.id); } } else if (d < least && now >= (this.tried.get(p.id) ?? 0)) { least = d; next = p; } }
    if (!next) return; const a = next.art, x = toX(a.lon), z = toZ(a.lat); if (!this.en.city.wallsIn(x, z)) { this.tried.set(next.id, now + 400); return; }
    const s = surface(a, (o, d, f) => this.en.city.wallRay(o, d, f)), m = s && mesh(a, s, this.pieces.indexOf(next)); if (m) this.group.add(m); this.made.set(next.id, m);
  }
  /** The uppermost piece a ray meets within `most` metres. */
  pick(ray: THREE.Ray, most: number): { piece: Piece; dist: number } | null {
    if (!this.group.visible) return null; const r = new THREE.Raycaster(ray.origin, ray.direction, 0, most + 0.5); let best: { piece: Piece; dist: number } | null = null;
    for (const p of this.pieces) { const m = this.made.get(p.id), h = m && r.intersectObject(m, false)[0]; if (h && (!best || h.distance < best.dist + 0.1)) best = { piece: p, dist: h.distance }; } return best;
  }
}

/** The sizes a wall is offered in, metres wide and high. */
export const SIZES: [number, number][] = [[1, 0.7], [2, 1.4], [3, 2], [4, 2.5], [6, 3], [9, 4]];
/** A frame on the wall where a piece would go. */
export class Chooser {
  place: Omit<Art, 'strokes'> | null = null; size = 2; private line: THREE.LineLoop | null = null; private hit: THREE.Vector3 | null = null; private faces = 0;
  constructor(private en: Engine) {}
  /** Puts the frame on the wall a ray meets; false where that is not a wall. */
  at(ray: THREE.Ray): boolean {
    const h = this.en.city.wallRay(ray.origin, ray.direction, 60); if (!h || Math.abs(h.n.y) > 0.3) return false; const s = h.n.dot(ray.direction) > 0 ? -1 : 1; this.hit = ray.origin.clone().addScaledVector(ray.direction, h.d); this.faces = (((Math.atan2(h.n.x * s, -h.n.z * s) * 180) / Math.PI) + 360) % 360; this.draw(); return true;
  }
  grow(by: number): void { this.size = Math.max(0, Math.min(SIZES.length - 1, this.size + by)); this.draw(); }
  private draw(): void {
    const p = this.hit; if (!p) return; const [w, h] = SIZES[this.size], ground = Math.max(0, this.en.city.height(p.x, p.z)), foot = Math.max(ground + 0.15, p.y - h / 2), { out, right } = axes(this.faces); this.place = { lon: toLon(p.x), lat: toLat(p.z), foot, faces: this.faces, w, h };
    this.clear(); const q = [[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]].map(([u, v]) => new THREE.Vector3(p.x + right[0] * u + out[0] * 0.06, foot + v, p.z + right[1] * u + out[1] * 0.06));
    this.line = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(q), new THREE.LineBasicMaterial({ color: 0xffd21f, depthTest: false, transparent: true })); this.line.renderOrder = 900; this.line.frustumCulled = false; this.en.scene.add(this.line);
  }
  private clear(): void { if (!this.line) return; this.line.removeFromParent(); this.line.geometry.dispose(); (this.line.material as THREE.Material).dispose(); this.line = null; }
  end(): void { this.clear(); this.place = this.hit = null; }
}
