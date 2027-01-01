import * as THREE from 'three';
import { U } from './env.ts';
import type { Lots } from './lots.ts';

/**
 * A building looked at by itself. At level 1 whatever stands between the eye and it goes: a building sinks into the ground and
 * rises again once it is out of the way, a tree shrinks to nothing. At 2 every other building goes too, and at 3 everything but
 * the land and the water: trees, bridges, lamps and all that moves (Engine.stays).
 *
 * What is in the way is found on the screen, in outlines of eight sides (`sides`): one goes that overlaps the building's and is
 * nearer. Near tiles know their buildings apart (lots.ts) and sink each by its own vertices' `gone`; trees are tried in their
 * vertex shader; a middle or far tile's buildings go only all together, but for the one kept, which the shader knows by its box.
 */
export type Level = 0 | 1 | 2 | 3;
export interface Target { /** x0, z0, x1, z1 */ box: readonly number[]; base: number; top: number }
/** What a near tile lends: its lots, its centre, and the meshes that draw them. */
export interface FocusTile { key: string; cx: number; cz: number; lots?: Lots; objs: THREE.Object3D[]; /** records of its buildings (tiles.ts Tile) */ info?: Int16Array; hit?: Int16Array; sink?: Sink }
/** How far each of a tile's lots has sunk, and where it is bound; `mark` its bytes for the shader. */
interface Sink { at: Float32Array; to: Uint8Array; mark: THREE.BufferAttribute; /** the lots the target is, 1 each */ own: Uint8Array; serial: number; busy: boolean; /** each record's lot, for a click */ of?: Int32Array }

const SINK_S = 0.5, GONE = 0.99;
/** GLSL: how far a building's vertex has sunk, 0 to 1. `gone` is 0 for a building the page has not told apart, which is then kept or not by its box; 255 for the one kept; else 1 to 254. */
export const SINK_VERT = /* glsl */ `
attribute float gone; uniform float uLone; uniform vec4 uKeepBox; uniform vec2 uKeepBy;
float sunk(vec2 xz,vec4 A){
  float g=floor(gone*255.+.5), s=g>.5?(g-1.)/253.:0.; if(g>254.5) return 0.; if(uLone<=0.) return s;
  bool made=A.w>9.5&&A.w<21.5; float by=uKeepBy.y;
  if(g<.5&&xz.x>uKeepBox.x&&xz.y>uKeepBox.y&&xz.x<uKeepBox.z&&xz.y<uKeepBox.w&&(by>1.5||(by>.5?made:!made&&abs(A.y-uKeepBy.x)<.5))) return s;
  return max(s,uLone); }
`;
/** GLSL: after `w` (the vertex in the world), its height above the ground `vH` and its bytes `vA`: sink it; and after gl_Position, drop one wholly sunk. */
export const SINK = 'float sk=sunk(w.xz,vA); w.y-=sk*max(vH,0.);', SUNK = `if(sk>${GONE}) gl_Position=vec4(0.,0.,2.,1.);`;
/** GLSL: how far a tree has shrunk, by its foot, height and crown's half-width. */
export const SHRINK_VERT = /* glsl */ `
uniform mat4 uAimView; uniform vec4 uAim,uAimLo,uAimHi; uniform float uBare;
float shrunk(vec3 foot,float H,float R){ float s=uBare; if(uAim.x<=0.) return s;
  vec4 c=uAimView*vec4(foot+vec3(0.,H*.5,0.),1.); if(c.w<1.||c.w>uAim.y) return s;
  vec2 p=c.xy/c.w; p.x*=uAim.z; vec4 q=vec4(p,p.x+p.y,p.x-p.y), o=max(uAimLo-q,q-uAimHi); o.zw*=.7071;
  float r=max(H*.5,R)*uAim.w/c.w; return max(s,uAim.x*(1.-smoothstep(r*.7,r*1.3,max(max(o.x,o.y),max(o.z,o.w))))); }
`;
/** GLSL: in a bridge's fragment while only the land is kept: gone unless it is part of what is looked at. */
export const KEPT_FRAG = /* glsl */ `uniform vec4 uPlanLo,uPlanHi;
bool kept(vec2 p){ vec4 q=vec4(p,p.x+p.y,p.x-p.y); return all(greaterThan(q,uPlanLo))&&all(lessThan(q,uPlanHi)); }
`;

/** The least and most of a set of points along four directions, across, up and the two diagonals: an outline of eight sides. */
export const sides = () => new Float64Array([Infinity, Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity, -Infinity]);
export function widen(d: Float64Array, x: number, y: number): void {
  const s = x + y, t = x - y; if (x < d[0]) d[0] = x; if (y < d[1]) d[1] = y; if (s < d[2]) d[2] = s; if (t < d[3]) d[3] = t; if (x > d[4]) d[4] = x; if (y > d[5]) d[5] = y; if (s > d[6]) d[6] = s; if (t > d[7]) d[7] = t;
}
/** Whether two outlines overlap by more than `by`. */
export const overlap = (a: Float64Array, b: Float64Array, by: number): boolean => { for (let i = 0; i < 4; i++) if (Math.min(a[i + 4], b[i + 4]) - Math.max(a[i], b[i]) <= by) return false; return true; };

/**
 * Whether box a (x0, y0, z0, x1, y1, z1) may stand between the eye and box b, by the gap between them on the ground: it may if the
 * eye is on its side of it, and not if on the other's. Boxes square to the map round buildings that are not do overlap a little,
 * and a third of the narrower counts as a gap still. 0 where there is none, and how far off their middles are must tell.
 */
export function before(a: ArrayLike<number>, o: number, dx: number, dz: number, b: ArrayLike<number>, ex: number, ez: number): -1 | 0 | 1 {
  let front: 0 | 1 = 0; for (const i of [0, 2]) {
    const d = i ? dz : dx, e = i ? ez : ex, a0 = a[o + i] + d, a1 = a[o + i + 3] + d, b0 = b[i], b1 = b[i + 3], slack = Math.min(a1 - a0, b1 - b0) / 3; let side = 0;
    if (a1 - b0 < slack && a0 < b0) side = e < (a1 + b0) / 2 ? 1 : -1; else if (b1 - a0 < slack && a1 > b1) side = e > (a0 + b1) / 2 ? 1 : -1;
    if (side < 0) return -1; if (side) front = 1;
  }
  return front;
}

/** The eye: a point's place on the screen, in half-heights from the middle, and how far off it is. */
class Eye {
  m = new THREE.Matrix4(); aspect = 1; x = 0; y = 0; w = 0;
  see(X: number, Y: number, Z: number) { const e = this.m.elements; this.w = e[3] * X + e[7] * Y + e[11] * Z + e[15]; this.x = ((e[0] * X + e[4] * Y + e[8] * Z + e[12]) / this.w) * this.aspect; this.y = (e[1] * X + e[5] * Y + e[9] * Z + e[13]) / this.w; }
  /** the outline of a box (x0, y0, z0, x1, y1, z1); false if any of it is behind the eye */
  box(b: ArrayLike<number>, o: number, dx: number, dz: number, out: Float64Array): boolean {
    out.fill(Infinity, 0, 4); out.fill(-Infinity, 4); for (let i = 0; i < 8; i++) { this.see(b[o + (i & 1 ? 3 : 0)] + dx, b[o + (i & 2 ? 4 : 1)], b[o + (i & 4 ? 5 : 2)] + dz); if (this.w <= 1) return false; widen(out, this.x, this.y); } return true;
  }
}
/** The most pieces a landmark's outline is taken in. */
const PARTS = 48;
/** Neighbouring boxes joined two by two until no more than `most` are left. */
export function joined(b: number[][], most = PARTS): number[][] {
  let l = b.slice().sort((p, q) => p[0] + p[3] + p[2] + p[5] - (q[0] + q[3] + q[2] + q[5]));
  while (l.length > most) { const n: number[][] = []; for (let i = 0; i < l.length; i += 2) n.push(i + 1 < l.length ? l[i].map((v, k) => (k < 3 ? Math.min : Math.max)(v, l[i + 1][k])) : l[i]); l = n; } return l;
}

export class Focus {
  level: Level = 0; target: Target | null = null;
  /** counts changes that the shadow map must follow */ stirred = false;
  /** whether the building looked at carries a deck, as a bridge does, which then stays with it */ deck = false;
  private parts: number[][] = []; private found = false; private serial = 0; private eye = new Eye(); private was = new THREE.Matrix4(); private sig = '';
  private pd: Float64Array[] = []; private pw: number[] = []; private pb: number[][] = []; private all = sides(); private far = 0; private one = sides(); private dirty = true;
  /** sunk or sinking, so that shadows are drawn with what follows it */ get on() { return this.level > 0 || U.uLone.value > 0 || U.uAim.value.x > 0 || this.live; }
  /** every other building is gone or going */ get lone() { return U.uLone.value > 0; }
  /** only the land is kept */ get bare() { return this.level === 3; }
  private live = false;

  /** Look at a building, or at none. */
  aim(t: Target | null, level: Level) {
    const same = t && this.target && t.box.every((v, i) => v === this.target!.box[i]); this.level = t ? level : 0; this.dirty = true;
    if (!t || same) return; this.target = t; this.found = false; this.serial++; this.deck = false; const b = t.box; this.parts = [[b[0], t.base, b[1], b[2], t.top, b[3]]]; this.keep(2, 0, 1); this.plan();
  }
  private keep(by: number, chance: number, grow: number) { const b = this.target!.box; U.uKeepBox.value.set(b[0] - grow, b[1] - grow, b[2] + grow, b[3] + grow); U.uKeepBy.value.set(chance, by); }
  private plan() { const d = sides(); for (const p of this.parts) for (let i = 0; i < 4; i++) widen(d, p[i & 1 ? 3 : 0], p[i & 2 ? 5 : 2]); U.uPlanLo.value.set(d[0], d[1], d[2], d[3]).subScalar(6); U.uPlanHi.value.set(d[4], d[5], d[6], d[7]).addScalar(6); }

  /** Which of a tile's lots the target is: a landmark's by its record's box, another by how nearly it fills the same box. */
  private ownIn(t: FocusTile): number[] {
    const L = t.lots!, [x0, z0, x1, z1] = this.target!.box, a = x0 - t.cx, b = z0 - t.cz, c = x1 - t.cx, d = z1 - t.cz, W = L.whole; if (c < -900 || a > 900 || d < -900 || b > 900) return [];
    const out: number[] = []; let best = -1, most = 0.25;
    for (let l = 0; l < L.n; l++) {
      const o = l * 4; if (L.chance[l] < 0) { if (Math.abs(W[o] - a) < 1 && Math.abs(W[o + 1] - b) < 1 && Math.abs(W[o + 2] - c) < 1 && Math.abs(W[o + 3] - d) < 1) out.push(l); continue; }
      const w = Math.min(c, W[o + 2]) - Math.max(a, W[o]), h = Math.min(d, W[o + 3]) - Math.max(b, W[o + 1]); if (w <= 0 || h <= 0) continue;
      // a building of several parts is clicked by one of them, whose box lies within the whole's
      const in_ = (w * h) / ((c - a) * (d - b)), k = in_ > 0.9 ? 0.5 + 0.5 * ((w * h) / ((W[o + 2] - W[o]) * (W[o + 3] - W[o + 1]))) : (w * h) / ((c - a) * (d - b) + (W[o + 2] - W[o]) * (W[o + 3] - W[o + 1]) - w * h); if (k > most) { most = k; best = l; }
    }
    return out.length ? out : best >= 0 ? [best] : [];
  }
  /** Once its tile is in: the lots the target is, and its shape. */
  private find(tiles: FocusTile[]) {
    const boxes: number[][] = []; let chance = -2; const [x0, z0, x1, z1] = this.target!.box;
    for (const t of tiles) {
      if (!t.lots) continue; const own = this.ownIn(t); if (!own.length) continue; const L = t.lots; chance = L.chance[own[0]];
      if (chance >= 0) { const b = [...L.box.subarray(own[0] * 6, own[0] * 6 + 6)]; boxes.length = 0; boxes.push([b[0] + t.cx, Math.max(b[1], this.target!.base), b[2] + t.cz, b[3] + t.cx, b[4], b[5] + t.cz]); break; }
      const I = t.info, H = t.hit; if (I && H) for (let k = 0; k < H.length; k += 7) { const r = H[k] * 7; if (Math.abs(t.cx + I[r] / 4 - x0) < 1 && Math.abs(t.cz - I[r + 3] / 4 - z0) < 1 && Math.abs(t.cx + I[r + 2] / 4 - x1) < 1 && Math.abs(t.cz - I[r + 1] / 4 - z1) < 1) boxes.push([t.cx + H[k + 1] / 4, H[k + 5] / 4, t.cz - H[k + 4] / 4, t.cx + H[k + 3] / 4, H[k + 6] / 4, t.cz - H[k + 2] / 4]); }
      for (const l of own) if (!boxes.length) { const b = L.box.subarray(l * 6, l * 6 + 6); boxes.push([b[0] + t.cx, b[1], b[2] + t.cz, b[3] + t.cx, b[4], b[5] + t.cz]); }
    }
    if (!boxes.length) return; this.found = true; this.parts = joined(boxes); this.plan(); if (chance < 0) this.keep(1, 0, 1); else { const b = boxes[0]; U.uKeepBox.value.set(b[0] - 4, b[2] - 4, b[3] + 4, b[5] + 4); U.uKeepBy.value.set(chance, 0); }
  }
  /** A tile's lots made ready to sink. */
  private ready(t: FocusTile): Sink {
    const L = t.lots!; let s = t.sink; if (!s) { let n = 0; for (let r = 2; r < L.runs.length; r += 3) n = Math.max(n, L.runs[r]); s = t.sink = { at: new Float32Array(L.n), to: new Uint8Array(L.n), own: new Uint8Array(L.n), mark: new THREE.BufferAttribute(new Uint8Array(n), 1, true), serial: -1, busy: true }; s.mark.setUsage(THREE.DynamicDrawUsage); for (const o of t.objs) (o as THREE.Mesh).geometry.setAttribute('gone', s.mark); }
    if (s.serial !== this.serial) { s.serial = this.serial; s.own.fill(0); if (this.target) for (const l of this.ownIn(t)) { s.own[l] = 1; s.to[l] = 0; } s.busy = true; } return s;
  }
  private write(t: FocusTile) { const L = t.lots!, s = t.sink!, A = s.mark.array as Uint8Array; for (let r = 0; r < L.runs.length; r += 3) { const l = L.runs[r], k = s.at[l]; A.fill(s.own[l] && this.level ? 255 : 1 + Math.round(253 * k * k * (3 - 2 * k)), L.runs[r + 1], L.runs[r + 2]); } s.mark.needsUpdate = true; }

  /** Each frame: choose what is in the way from `cam`, among the near tiles being drawn, and move it. `deckAt`: whether a deck is drawn over a place between two heights. */
  update(dt: number, cam: THREE.PerspectiveCamera, tiles: FocusTile[], deckAt: (x: number, z: number, lo: number, hi: number) => boolean) {
    this.stirred = false; if (!this.on) return; const go = (v: number, to: number) => (v < to ? Math.min(to, v + dt / SINK_S) : Math.max(to, v - dt / SINK_S)), T = this.target!;
    const set = (u: { value: number }, to: number) => { const v = go(u.value, to); if (v !== u.value) { u.value = v; this.stirred = true; } }; set(U.uLone, this.level > 1 ? 1 : 0); set(U.uBare, this.level > 2 ? 1 : 0);
    const A = U.uAim.value, a = go(A.x, this.level ? 1 : 0); if (a !== A.x) { A.x = a; this.stirred = true; }
    if (this.level && !this.found) { this.find(tiles); if (this.found) { this.serial++; this.dirty = true; } }
    if (this.level && !this.deck) this.deck = deckAt((T.box[0] + T.box[2]) / 2, (T.box[1] + T.box[3]) / 2, T.base - 2, T.top);
    const E = this.eye; E.m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); E.aspect = cam.aspect; let sig = ''; for (const t of tiles) sig += t.key;
    if (this.dirty || sig !== this.sig || !this.was.equals(E.m)) { this.dirty = false; this.sig = sig; this.was.copy(E.m); this.choose(cam, tiles); }
    this.live = false; for (const t of tiles) { const s = t.sink; if (!s?.busy) continue; s.busy = false; for (let l = 0; l < s.at.length; l++) if (s.at[l] !== s.to[l]) { s.at[l] = go(s.at[l], s.to[l]); if (s.at[l] !== s.to[l]) s.busy = true; } this.write(t); this.stirred = true; if (s.busy) this.live = true; }
  }
  /** Put a tile out of sight back whole once nothing is looked at: it would not be seen to rise, and is not followed until it does. */
  restore(t: FocusTile) { const s = t.sink; if (!s || this.level || !(s.busy || s.at.some((v) => v > 0) || s.to.some((v) => v > 0))) return; s.at.fill(0); s.to.fill(0); s.busy = false; this.write(t); }
  private choose(cam: THREE.PerspectiveCamera, tiles: FocusTile[]) {
    const E = this.eye, P = this.parts, all = this.all; all.fill(Infinity, 0, 4); all.fill(-Infinity, 4); this.far = 0; let n = 0;
    if (this.level) for (const p of P) { const d = (this.pd[n] ??= sides()); if (!E.box(p, 0, 0, 0, d)) continue; E.see((p[0] + p[3]) / 2, (p[1] + p[4]) / 2, (p[2] + p[5]) / 2); this.pb[n] = p; this.pw[n++] = E.w; this.far = Math.max(this.far, E.w); for (let i = 0; i < 4; i++) { all[i] = Math.min(all[i], d[i]); all[i + 4] = Math.max(all[i + 4], d[i + 4]); } }
    if (n) { let mid = 0; for (let i = 0; i < n; i++) mid += this.pw[i] / n; U.uAimView.value.copy(E.m); U.uAimLo.value.set(all[0], all[1], all[2], all[3]); U.uAimHi.value.set(all[4], all[5], all[6], all[7]); U.uAim.value.set(U.uAim.value.x, mid, E.aspect, cam.projectionMatrix.elements[5]); }
    const cot = cam.projectionMatrix.elements[5], one = this.one, { x: ex, z: ez } = cam.position;
    for (const t of tiles) {
      const L = t.lots; if (!L) continue; let s = t.sink; const near = this.level > 0 && this.ownIn(t).length > 0; if (near) s = this.ready(t); else if (s) this.ready(t);
      const B = L.box; for (let l = 0; l < L.n; l++) {
        let hide = 0; if (n && !s?.own[l]) {
          const o = l * 6; E.see((B[o] + B[o + 3]) / 2 + t.cx, (B[o + 1] + B[o + 4]) / 2, (B[o + 2] + B[o + 5]) / 2 + t.cz); const w = E.w;
          const size = Math.hypot(B[o + 3] - B[o], B[o + 4] - B[o + 1], B[o + 5] - B[o + 2]) / 2;
          if (w > 1 && w < this.far + size) {
            const r = (size / w) * cot * 1.3;
            // one already gone comes back only when it is a little further clear, so that it does not waver at the edge
            if (E.x + r > all[0] && E.x - r < all[4] && E.y + r > all[1] && E.y - r < all[5] && E.box(B, o, t.cx, t.cz, one)) { const by = s?.to[l] ? -0.012 : 0.004; if (overlap(one, all, by)) for (let i = 0; i < n; i++) if (overlap(one, this.pd[i], by) && (before(B, o, t.cx, t.cz, this.pb[i], ex, ez) || this.pw[i] - w) > 0) { hide = 1; break; } }
          }
        }
        if (hide && !s) s = this.ready(t); if (s && s.to[l] !== hide) { s.to[l] = hide; s.busy = true; this.live = true; }
      }
    }
  }
  /** Whether record k of a tile is out of sight, and so not to be clicked. */
  hides(t: FocusTile, k: number): boolean {
    if (!this.level || !t.lots || !t.info) return false; const s = t.sink; if (!s) return this.level > 1; const L = t.lots, I = t.info;
    if (!s.of) { s.of = new Int32Array(I.length / 7).fill(-1); for (let r = 0; r < s.of.length; r++) {
      const x0 = I[r * 7] / 4, z0 = -I[r * 7 + 3] / 4, x1 = I[r * 7 + 2] / 4, z1 = -I[r * 7 + 1] / 4; let most = 0; for (let l = 0; l < L.n; l++) { const o = l * 4, W = L.whole, w = Math.min(x1, W[o + 2]) - Math.max(x0, W[o]), h = Math.min(z1, W[o + 3]) - Math.max(z0, W[o + 1]); if (w <= 0 || h <= 0) continue; const q = (w * h) / ((x1 - x0) * (z1 - z0)) + (w * h) / ((W[o + 2] - W[o]) * (W[o + 3] - W[o + 1])); if (q > most) { most = q; s.of[r] = l; } }
    } }
    const l = s.of[k]; return l < 0 ? this.level > 1 : !s.own[l] && (this.level > 1 || s.to[l] > 0);
  }
  /** Whether a tree is out of sight, as its shader has it. */
  hidesTree(x: number, y: number, z: number, h: number, r: number): boolean {
    if (!this.level) return false; if (this.level > 2) return true; const E = this.eye, A = this.all; E.see(x, y + h / 2, z); if (E.w < 1 || E.w > U.uAim.value.y) return false;
    const q = [E.x, E.y, E.x + E.y, E.x - E.y]; let d = -Infinity; for (let i = 0; i < 4; i++) d = Math.max(d, Math.max(A[i] - q[i], q[i] - A[i + 4]) * (i > 1 ? 0.7071 : 1)); return d < (Math.max(h / 2, r) * U.uAim.value.w) / E.w;
  }
}
