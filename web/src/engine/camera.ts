import * as THREE from 'three';
import { BOUNDS } from '../../../shared/model.ts';
import { toX, toZ } from '../../../shared/geo.ts';

/** Where the camera looks and from how far. A `dist` of 0 stands in the street at x, z, and the tilt is then below the level, or under 0 above it. */
export interface Pose { x: number; z: number; dist: number; az: number; tilt: number }
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
/** How far the camera's target may travel: the city's bounds and a little beyond. */
const EDGE = 2600;
export const LIMIT = { x0: toX(BOUNDS.west) - EDGE, x1: toX(BOUNDS.east) + EDGE, z0: toZ(BOUNDS.north) - EDGE, z1: toZ(BOUNDS.south) + EDGE };
/** The map's middle and its longer side, for whatever must cover it whole: the sea, the cloud deck, the furthest view. */
export const SPAN = { x: (LIMIT.x0 + LIMIT.x1) / 2, z: (LIMIT.z0 + LIMIT.z1) / 2, size: Math.max(LIMIT.x1 - LIMIT.x0, LIMIT.z1 - LIMIT.z0) };
/** How far the camera may pull back: 130 km showed all of a city 55 km across, and a wider one gets proportionally more. */
const REACH = Math.max(130000, SPAN.size * 2.2);
/** How near it may come: 14 m of street from the top of the picture to its foot. */
export const NEAREST = 40;
/** The long lens the city is seen through from above, and the wide one of someone standing in it, in degrees up the picture. */
const LENS = 20, WIDE = 62;
/** In the street: the eye's height; how far off what it looks at is taken to be, by what goes by that (names, shadows, the finest tiles), and by the haze; how far up and down it may look. */
const EYE = 1.7, AHEAD = 90, HAZE = 500, UP = -75, DOWN = 70;
/** Metres a second on foot, and with Shift held. */
const WALK = 4.5, RUN = 16;
/** A jump: the speed it leaves the ground at and what pulls it back, a little over the earth's own so that it does not hang: not quite two metres up, and down again in a second. */
const LEAP = 7.35, PULL = 14;
/** A drop of more than this in one pace is fallen, not stepped down. */
const DROP = 0.6;
/** How far off the ground is looked for along a move, in metres: less than a stair's tread, so that a run up a flight misses none. */
const PACE = 0.25;
/** How far the head goes down and up with each step, in metres, walking and running, and how quickly the knees take up a landing. */
const BOB = 0.05, BOB_RUN = 0.08, KNEES = 14;
/** What the street is made of, for someone standing in it (tiles.ts City). */
export interface Streets {
  /** whether the ground there is as it will be */ groundLoaded(x: number, z: number): boolean;
  outlook(x: number, z: number, az: number, foot: number): number | null; /** `step`: how far above `foot` still counts as underfoot, if not a walker's own step */ floor(x: number, z: number, foot?: number, step?: number): number; walk(x0: number, z0: number, x1: number, z1: number, foot: number): [number, number]; standAt(x: number, z: number): { x: number; z: number; along?: number };
}
/** A picture: where it is taken from, which way, through what lens, and how far off its subject is. */
interface Shot { x: number; y: number; z: number; az: number; tilt: number; dist: number; fov: number }
const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

/** Long-lens orbit camera: the narrow field of view gives the miniature, near-isometric look. */
export class CameraRig {
  cam = new THREE.PerspectiveCamera(LENS, 1, 10, 200000);
  /** az: compass bearing the camera looks toward; tilt: degrees above the horizon */
  pose: Pose = { x: 900, z: -300, dist: 6400, az: 318, tilt: 42 };
  goal: Pose = { ...this.pose };
  focus = new THREE.Vector3(); private focusY = 10;
  follow: (() => THREE.Vector3 | null) | null = null;
  onUser: (() => void) | null = null; onFollowLost: (() => void) | null = null;
  private fly: { a: Pose; b: Pose; t: number; T: number; hop: number } | null = null;
  private ptr = new Map<number, { x: number; y: number; x0: number; y0: number }>(); private mode: 'pan' | 'rot' | null = null; private grab: THREE.Vector3 | null = null; private pinch = 0; private pinchAng = 0; private vel = { x: 0, z: 0 }; private moved = 0;
  private keys = new Set<string>(); drift = 0; private followBlend = 0;
  constructor(private el: HTMLElement, private groundAt: (r: THREE.Ray, o?: THREE.Vector3) => THREE.Vector3 | null, private h: (x: number, z: number) => number) {
    el.addEventListener('pointerdown', (e) => {
      el.setPointerCapture(e.pointerId); this.ptr.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }); this.moved = 0; this.vel.x = this.vel.z = 0; this.unhold(); this.carried = false;
      if (this.ptr.size === 1) { this.mode = this.orbiting || e.button === 2 || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button === 1 ? 'rot' : 'pan'; this.grab = this.rayGround(e.clientX, e.clientY); this.spin = this.spinAt(e.clientY); if (this.orbiting && e.button === 0 && this.holdable?.(e.clientX, e.clientY)) this.hold = setTimeout(() => this.lift(), 450); } else { this.mode = null; const [a, b] = [...this.ptr.values()]; this.pinch = Math.hypot(a.x - b.x, a.y - b.y); this.pinchAng = Math.atan2(b.y - a.y, b.x - a.x); }
    });
    el.addEventListener('pointermove', (e) => {
      const p = this.ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; this.moved = Math.max(this.moved, Math.hypot(e.clientX - p.x0, e.clientY - p.y0));   // the furthest from where it went down: a hand's tremble, however many events it sends, is still a click
      if (this.carry) { p.x = e.clientX; p.y = e.clientY; if (!this.orbiting) return this.unhold(); const g = this.rayGround(e.clientX + this.carryOff[0], e.clientY + this.carryOff[1]); if (g) this.onCarry?.('move', g); return; }
      if (this.hold && this.moved > 8) { clearTimeout(this.hold); this.hold = 0; }
      if (this.ptr.size === 2) {
        p.x = e.clientX; p.y = e.clientY; const [a, b] = [...this.ptr.values()], d = Math.hypot(a.x - b.x, a.y - b.y), ang = Math.atan2(b.y - a.y, b.x - a.x); if (this.stood) { if (this.pinch > 0) this.zoom(this.pinch / Math.max(d, 1)); this.pinch = d; return; } if (this.blend) return; this.user(this.orbiting);
        if (this.pinch > 0) this.goal.dist = clamp(this.goal.dist * (this.pinch / Math.max(d, 1)), NEAREST, REACH); let da = ang - this.pinchAng; if (da > Math.PI) da -= 2 * Math.PI; if (da < -Math.PI) da += 2 * Math.PI; this.goal.az -= (da * 180) / Math.PI; this.goal.tilt = clamp(this.goal.tilt + dy * 0.06, 12, 89); this.pinch = d; this.pinchAng = ang; return;
      }
      if (this.moved < 4) return; p.x = e.clientX; p.y = e.clientY; if (this.stood) return this.look(-dx, -dy); if (this.blend) { this.grab = null; return; }
      if (this.mode === 'rot') { this.user(true); this.side(e.clientY); this.goal.az -= dx * 0.28 * this.spin; this.goal.tilt = clamp(this.goal.tilt + dy * 0.2, 12, 89); }
      else if (this.mode === 'pan') { this.user(); const g = this.rayGround(e.clientX, e.clientY); if (g && this.grab) { const mx = this.grab.x - g.x, mz = this.grab.z - g.z; this.goal.x += mx; this.goal.z += mz; this.pose.x += mx; this.pose.z += mz; this.vel.x = this.vel.x * 0.6 + mx * 0.4; this.vel.z = this.vel.z * 0.6 + mz * 0.4; this.place(); } else this.grab = g; }
    });
    const up = (e: PointerEvent) => { this.unhold(); if (this.ptr.delete(e.pointerId) && this.mode === 'pan' && this.moved > 4 && !this.blend && !this.stood) { this.goal.x += this.vel.x * 7; this.goal.z += this.vel.z * 7; } this.mode = null; if (this.ptr.size === 1) { const [p] = this.ptr.values(); this.mode = this.orbiting ? 'rot' : 'pan'; this.grab = this.rayGround(p.x, p.y); this.spin = this.spinAt(p.y); } };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', (e) => e.preventDefault());
    el.addEventListener('wheel', (e) => {
      e.preventDefault(); if (this.blend && !this.stood) return; this.user(true); const k = Math.exp(clamp(e.deltaY * (e.deltaMode ? 18 : 1), -240, 240) * (e.ctrlKey ? 0.006 : 0.0016)); if (this.stood) return this.zoom(k); const nd = clamp(this.goal.dist * k, NEAREST, REACH), f = nd / this.goal.dist;
      if (!this.follow) { const g = this.rayGround(e.clientX, e.clientY); if (g && g.distanceTo(this.focus) < this.goal.dist * 1.5) { this.goal.x += (g.x - this.goal.x) * (1 - f); this.goal.z += (g.z - this.goal.z) * (1 - f); } } this.goal.dist = nd;
    }, { passive: false });
    addEventListener('keydown', (e) => { if ((e.target as HTMLElement).closest?.('input,textarea')) return; if (e.key === ' ' && this.stood && !e.metaKey && !e.ctrlKey && !e.altKey) { if ((e.target as HTMLElement).closest?.('button,a,summary,[tabindex]')?.matches(':focus-visible')) return; /* chosen with the keyboard, so Space presses it */ e.preventDefault(); if (!e.repeat) this.jump(); return; }
      if (!e.metaKey && !e.ctrlKey) this.keys.add(e.key.toLowerCase()); }); addEventListener('keyup', (e) => this.keys.delete(e.key.toLowerCase())); addEventListener('blur', () => this.keys.clear());
  }
  get wasDrag() { return this.moved > 6 || this.carried; }
  private user(keepFollow = false) { this.fly = null; this.drift = 0; if (!keepFollow && this.follow) { this.follow = null; this.onFollowLost?.(); } this.onUser?.(); }
  ray(cx: number, cy: number) { const r = this.el.getBoundingClientRect(), v = new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1), rc = new THREE.Raycaster(); rc.setFromCamera(v, this.cam); return rc.ray; }
  private rayGround(cx: number, cy: number) { return this.groundAt(this.ray(cx, cy), new THREE.Vector3()); }
  flyTo(p: Partial<Pose>, T?: number) {
    if (p.dist === 0) return this.enter(p.x ?? this.pose.x, p.z ?? this.pose.z, p.az, p.tilt, T);
    if (this.stood || this.blend) { const was = this.goal; this.goal = { ...this.pose, ...(this.stood ? { dist: this.above.dist, tilt: this.above.tilt } : was), ...p }; this.follow = null; this.stood = null; this.turn(T ?? clamp(1.8 + Math.log10(1 + Math.hypot(this.goal.x - this.pose.x, this.goal.z - this.pose.z) / 400) * 0.9, 1.8, 4)); return; }
    const a = { ...this.pose }, b = { ...this.goal, ...p }; b.az = a.az + ((((b.az - a.az) % 360) + 540) % 360) - 180; const d = Math.hypot(b.x - a.x, b.z - a.z), hop = Math.max(0, d * 1.1 - Math.max(a.dist, b.dist)) * 0.8;
    this.follow = null; this.fly = { a, b, t: 0, T: T ?? clamp(0.9 + Math.log10(1 + d / 400) * 0.9, 0.9, 4), hop }; this.goal = { ...b };
  }
  startFollow(fn: () => THREE.Vector3 | null) { this.follow = fn; this.fly = null; this.followBlend = 0; }
  /** Circle a point (what is selected, or your location), which may move: a drag turns and tilts about it, zoom keeps it in the
   *  middle, and the movement keys turn and close in. It is a kind of following, so whatever takes the camera elsewhere ends it.
   *  A flight under way carries on and lands on the point, unless `cut` stops it where it is, for a flight that was bound elsewhere. */
  private orbitAt: (() => THREE.Vector3) | null = null;
  orbit(at: () => THREE.Vector3, cut = false) { if (cut && this.fly) { this.fly = null; this.goal = { ...this.pose }; } this.follow = this.orbitAt = at; this.followBlend = 0; }
  get orbiting() { return !!this.follow && this.follow === this.orbitAt; }
  /** Pushed across below the point being circled, the view turns the other way, as a turntable does when pushed on its near side.
   *  The side is the finger's as it moves, so a swipe that goes down past the point and then across turns as one begun below;
   *  it changes only once the finger is 16 px past the point, so a sideways swipe along its level does not flicker. */
  private spin = 1;
  private spinAt(cy: number) { return this.orbiting && cy > this.onScreen(this.orbitAt!())[1] ? -1 : 1; }
  private side(cy: number) { if (!this.orbiting) return; const d = cy - this.onScreen(this.orbitAt!())[1]; if (d > 16) this.spin = -1; else if (d < -16) this.spin = 1; }
  private onScreen(v: THREE.Vector3): [number, number] { const r = this.el.getBoundingClientRect(), s = v.clone().project(this.cam); return [r.left + ((s.x + 1) / 2) * r.width, r.top + ((1 - s.y) / 2) * r.height]; }
  /** While circling, a press held still on what marks the point (`holdable` says where the app draws it) picks it up: the camera
   *  stays put, `onCarry` hears where it is carried over the ground, and letting go, or a second finger, puts it down. */
  holdable: ((cx: number, cy: number) => boolean) | null = null; onCarry: ((phase: 'lift' | 'move' | 'drop', at: THREE.Vector3 | null) => void) | null = null;
  private hold: ReturnType<typeof setTimeout> | 0 = 0; private carry = false; private carried = false; private carryOff: [number, number] = [0, 0];
  private lift() {
    this.hold = 0; if (this.ptr.size !== 1 || !this.orbiting || this.moved > 8) return; const [p] = this.ptr.values(), q = this.onScreen(this.orbitAt!());
    this.carryOff = [q[0] - p.x, q[1] - p.y]; this.carry = this.carried = true; this.mode = null; this.onCarry?.('lift', null);
  }
  private unhold() { clearTimeout(this.hold); this.hold = 0; if (this.carry) { this.carry = false; this.onCarry?.('drop', null); } }
  snap(p: Partial<Pose>) { this.follow = null; if (p.dist === 0) { this.enter(p.x ?? this.pose.x, p.z ?? this.pose.z, p.az, p.tilt, 0); return; } if (this.stood && p.dist === undefined) p = { dist: this.above.dist, tilt: this.above.tilt, ...p }; this.stood = this.blend = null; Object.assign(this.pose, p); Object.assign(this.goal, p); this.fly = null; }
  private place() {
    const p = this.pose, t = (p.tilt * Math.PI) / 180, a = (p.az * Math.PI) / 180; this.focus.set(p.x, this.focusY, p.z);
    this.cam.position.set(p.x - Math.sin(a) * Math.cos(t) * p.dist, this.focusY + Math.sin(t) * p.dist, p.z + Math.cos(a) * Math.cos(t) * p.dist); this.cam.up.set(0, 1, 0);
    this.cam.position.y = Math.max(this.cam.position.y, this.h(this.cam.position.x, this.cam.position.z) + 2); /* so near, a hillside may rise behind */
    this.cam.lookAt(this.focus); this.cam.fov = LENS; this.sight = p.dist; this.cam.near = Math.max(p.dist < 220 ? 0.5 : 8, p.dist * 0.12); this.cam.far = Math.max(16000, p.dist * (p.tilt < 25 ? 9 : 5) + 12000); this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld(true);
  }
  // ------------------------------------------------------------ in the street
  /** set by the engine: what there is to stand on and walk into */ streets: Streets | null = null;
  /** Someone standing in the street: where, which way they look and through how long a lens, each with what it is on its way to. `foot` is undefined until the ground there is in. */
  private stood: { x: number; z: number; foot?: number; y: number; az: number; tilt: number; fov: number; toAz: number; toTilt: number; toFov: number; vx: number; vz: number; to: { x: number; z: number } | null; /** just come, and yet to see whether a wall is in the way */ fresh: boolean;
    /** off the ground, and how fast upward */ air: boolean; vy: number; /** how lately a jump was asked for, in seconds left to grant it */ leap: number;
    /** the head's bob: speed over the ground, steps taken, and the knees' give after a landing with its speed */ pace: number; steps: number; dip: number; dipV: number } | null = null;
  /** no bob for those who ask their device for less motion */ private steady = globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
  /** how the city was seen before, to go back to */ private above = { dist: 1500, tilt: 42 };
  /** the way from the picture there was to the one there is to be: down to the street or up from it */
  private blend: { a: Shot; t: number; T: number; down: boolean } | null = null; private shot: Shot = { x: 0, y: 0, z: 0, az: 0, tilt: 0, dist: 1, fov: LENS };
  /** standing in the street, or on the way down to it */ get street() { return !!this.stood; }
  /** how much of the picture is the street's, 0 to 1: the miniature's narrow focus goes as it comes */ standing = 0;
  /** how far off the haze takes the subject to be */ sight = 6400;
  /** where the camera is bound, as a link or a saved view keeps it */
  get view(): Pose { const s = this.stood; return s ? { x: s.x, z: s.z, dist: 0, az: ((s.toAz % 360) + 360) % 360, tilt: s.toTilt } : { ...this.goal }; }
  /** how far off the city is seen from, or was before the street */ get far() { return this.stood ? this.above.dist : this.goal.dist; }
  /** Go down and stand in the street at or near (x, z), looking the way the camera does, or along the street if it had to look for one. Given a bearing, the place is as it was kept, and stood on exactly; given
   *  only the way a lane runs (`along`, either way along it), it is stood on exactly, looking whichever way is nearer the camera's, or the other if that is a wall. */
  enter(x: number, z: number, az?: number, tilt = 0, T = 2.6, along?: number) {
    x = clamp(x, LIMIT.x0, LIMIT.x1); z = clamp(z, LIMIT.z0, LIMIT.z1); let b = az ?? this.pose.az;
    if (along !== undefined) b += (((along - b) % 180) + 270) % 180 - 90; else if (az === undefined && this.streets) { const s = this.streets.standAt(x, z); x = s.x; z = s.z; if (s.along !== undefined) { const off = (((s.along - b) % 180) + 270) % 180 - 90; b += off; } }
    if (!this.stood && !this.blend) { if (this.goal.dist > 0) this.above = { dist: this.goal.dist, tilt: Math.max(25, this.goal.tilt) }; this.shoot(); }
    this.user(); tilt = clamp(tilt, UP, DOWN); const y = Math.max(0, this.h(x, z)); this.stood = { x, z, y, az: b, tilt, fov: WIDE, toAz: b, toTilt: tilt, toFov: WIDE, vx: 0, vz: 0, to: null, fresh: az === undefined, air: false, vy: 0, leap: 0, pace: 0, steps: 0, dip: 0, dipV: 0 }; this.vel.x = this.vel.z = 0; this.turn(T, true); if (!T) this.stand(0);
  }
  /** Back up to where the city was seen from, over where you stood. */
  leave() { const s = this.stood; if (s) this.flyTo({ x: s.x, z: s.z, az: s.toAz }, 2.2); }
  /** Walk to a place in sight, as far as walls let you. */
  walkTo(x: number, z: number) { if (this.stood) this.stood.to = { x, z }; }
  /** Jump, if standing on something, or on landing if that is a moment away. */
  jump() { const s = this.stood; if (s && !this.blend) { this.user(); if (!s.air && s.foot !== undefined) this.spring(); else s.leap = 0.12; } }
  /** called as the feet leave the ground in a jump, during the key press if they were on it */ onLeap: (() => void) | null = null;
  private spring() { const s = this.stood!; s.air = true; s.vy = LEAP; s.leap = 0; this.onLeap?.(); }
  /** Turn to face a bearing. */
  face(az: number) { const s = this.stood; if (s) { s.fresh = false; s.toAz += ((((az - s.toAz) % 360) + 540) % 360) - 180; } }
  private look(dx: number, dy: number) { const s = this.stood!; s.fresh = false; const k = s.fov / (this.el.getBoundingClientRect().height || 1); this.user(); s.toAz += dx * k; s.toTilt = clamp(s.toTilt + dy * k, UP, DOWN); }
  private zoom(k: number) { const s = this.stood!; s.toFov = clamp(s.toFov * k, 12, 75); }
  /** Keep the picture there is, to start from. */
  private shoot() { const c = this.cam.position, p = this.pose; this.shot = { x: c.x, y: c.y, z: c.z, az: p.az, tilt: p.tilt, dist: p.dist, fov: LENS }; }
  private turn(T: number, down = false) { const b = down ? this.stood!.toAz : this.goal.az, a = { ...this.shot }, near = b + ((((a.az - b) % 360) + 540) % 360) - 180; a.az = near; this.blend = T > 0 ? { a, t: 0, T, down } : null; }
  private stand(dt: number) {
    const s = this.stood, g = this.goal; let to: Shot;
    if (s) {
      const K = (k: string) => this.keys.has(k), ro = (K('e') || K('arrowright') ? 1 : 0) - (K('q') || K('arrowleft') ? 1 : 0), ti = (K('r') ? 1 : 0) - (K('f') ? 1 : 0), zo = (K('-') || K('_') ? 1 : 0) - (K('=') || K('+') ? 1 : 0);
      if (ro) { s.fresh = false; s.toAz += ro * 75 * dt; } if (ti) s.toTilt = clamp(s.toTilt + ti * 45 * dt, UP, DOWN); if (zo) this.zoom(Math.exp(zo * dt * 1.4));
      let fw = (K('w') || K('arrowup') ? 1 : 0) - (K('s') || K('arrowdown') ? 1 : 0), rt = (K('d') ? 1 : 0) - (K('a') ? 1 : 0), v = K('shift') ? RUN : WALK, wx = 0, wz = 0; const a = (s.az * Math.PI) / 180;
      if (fw || rt) { s.to = null; s.fresh = false; const l = Math.hypot(fw, rt); wx = ((Math.sin(a) * fw + Math.cos(a) * rt) / l) * v; wz = ((-Math.cos(a) * fw + Math.sin(a) * rt) / l) * v; }
      else if (s.to) { const dx = s.to.x - s.x, dz = s.to.z - s.z, d = Math.hypot(dx, dz); if (d < 0.3) s.to = null; else { v = clamp(d * 2, 1, 45); wx = (dx / d) * v; wz = (dz / d) * v; } }
      const k = 1 - Math.exp(-dt * (s.air ? 3 : 8)), x0 = s.x, z0 = s.z; s.vx += (wx - s.vx) * k; s.vz += (wz - s.vz) * k;
      if (Math.hypot(s.vx, s.vz) > 0.02) {
        const x = clamp(s.x + s.vx * dt, LIMIT.x0, LIMIT.x1), z = clamp(s.z + s.vz * dt, LIMIT.z0, LIMIT.z1), [nx, nz] = this.streets?.walk(s.x, s.z, x, z, s.foot === undefined ? s.y : s.air ? Math.max(Math.min(s.y, s.foot), s.y - 0.95) : Math.min(s.y, s.foot)) ?? [x, z]; /* off the ground, whatever is lower than the feet is cleared, and nothing else */
        if (s.to && Math.hypot(nx - s.x, nz - s.z) < Math.hypot(s.vx, s.vz) * dt * 0.15) s.to = null; /* a wall, and no way along it */ s.x = nx; s.z = nz;
      }
      const went = Math.hypot(s.x - x0, s.z - z0), T = this.streets;
      if (s.leap > 0) { if (!s.air && s.foot !== undefined) this.spring(); else s.leap -= dt; }
      if (T?.groundLoaded(s.x, s.z)) {
        if (s.foot === undefined) { s.foot = T.floor(s.x, s.z); if (!this.blend) s.y = s.foot; }
        else if (s.air) s.foot = T.floor(s.x, s.z, s.y, 0.35);
        else {
          // each tread on the way is stood on in turn; going by the eye's own height too, so that a hair's gap between two is not fallen into
          const was = s.y; for (let i = 1, n = Math.max(1, Math.ceil(went / PACE)); i <= n; i++) { const f = T.floor(x0 + ((s.x - x0) * i) / n, z0 + ((s.z - z0) * i) / n, Math.max(s.foot, was)); if (f < s.foot - DROP) { s.air = true; s.vy = 0; } s.foot = f; if (s.air) break; }
        }
        if (s.fresh) { const way = T.outlook(s.x, s.z, s.toAz, s.foot); if (way !== null) { s.fresh = false; s.toAz = way; } }
      }
      if (s.air) {
        s.y += s.vy * dt - (PULL * dt * dt) / 2; s.vy = Math.max(-45, s.vy - PULL * dt); const f = s.foot ?? 0;
        if (s.y <= f) { s.y = f; if (s.vy <= 0) { s.dipV = Math.max(s.vy * 0.5, -4); s.air = false; s.vy = 0; } }
      } else s.y += ((s.foot ?? Math.max(0, this.h(s.x, s.z))) - s.y) * (1 - Math.exp(-dt * 10));
      if (dt > 0) s.pace += ((s.air ? 0 : went / dt) - s.pace) * (1 - Math.exp(-dt * 8)); s.steps = (s.steps + Math.min(3.4, 1.3 + s.pace * 0.33) * dt) % 2;
      { const q = s.dipV + KNEES * s.dip, d = Math.exp(-KNEES * dt); s.dip = (s.dip + q * dt) * d; s.dipV = (s.dipV - KNEES * q * dt) * d; }
      const calm = this.steady?.matches, amp = calm ? 0 : Math.min(1, s.pace / WALK) * (BOB + (BOB_RUN - BOB) * clamp((s.pace - WALK) / (RUN - WALK), 0, 1)), bob = (-amp * (1 + Math.cos(s.steps * 2 * Math.PI))) / 2 + (calm ? 0 : s.dip), sway = amp * 0.4 * Math.sin(s.steps * Math.PI);
      const e = 1 - Math.exp(-dt * 14); s.az += (s.toAz - s.az) * e; s.tilt += (s.toTilt - s.tilt) * e; s.fov += (s.toFov - s.fov) * e;
      to = { x: s.x + Math.cos(a) * sway, y: s.y + EYE + bob, z: s.z + Math.sin(a) * sway, az: s.az, tilt: s.tilt, dist: AHEAD, fov: s.fov };
    } else {
      if (this.follow) { const v = this.follow(); if (v) { g.x = v.x; g.z = v.z; } } g.x = clamp(g.x, LIMIT.x0, LIMIT.x1); g.z = clamp(g.z, LIMIT.z0, LIMIT.z1); this.focusY = this.follow?.()?.y ?? Math.max(0, this.h(g.x, g.z));
      const t = (g.tilt * Math.PI) / 180, a = (g.az * Math.PI) / 180; to = { x: g.x - Math.sin(a) * Math.cos(t) * g.dist, y: this.focusY + Math.sin(t) * g.dist, z: g.z + Math.cos(a) * Math.cos(t) * g.dist, az: g.az, tilt: g.tilt, dist: g.dist, fov: LENS };
    }
    const b = this.blend; this.standing = s ? 1 : 0;
    if (b) {
      b.t = Math.min(1, b.t + dt / b.T);
      // the way left shrinks by halves, so that the ground nears as steadily from six kilometres as from sixty metres; and it goes across first and down after, or up first, to clear the roofs
      const far = Math.max(2, Math.hypot(b.a.x - to.x, b.a.y - to.y, b.a.z - to.z)), left = (q: number) => (far ** (1 - q) - 1) / (far - 1), e = ease(b.t), first = Math.min(1, e * 1.3), last = Math.max(0, e * 1.3 - 0.3), L = (p: number, q: number) => p + (q - p) * e;
      const gone = b.down ? left : (q: number) => 1 - left(1 - q), across = gone(b.down ? first : last), up = gone(b.down ? last : first); if (b.t >= 1) this.blend = null;
      else { to = { x: to.x + (b.a.x - to.x) * across, y: to.y + (b.a.y - to.y) * up, z: to.z + (b.a.z - to.z) * across, az: L(b.a.az, to.az), tilt: L(b.a.tilt, to.tilt), dist: Math.exp(L(Math.log(b.a.dist), Math.log(to.dist))), fov: L(b.a.fov, to.fov) }; this.standing = b.down ? e : 1 - e; to.y = Math.max(to.y, this.h(to.x, to.z) + EYE); }
    }
    if (!s && !this.blend) { Object.assign(this.pose, g); this.followBlend = 1; this.place(); return; }
    // what others read of the camera: a point ahead, looked at from `dist` away
    const t = (to.tilt * Math.PI) / 180, a = (to.az * Math.PI) / 180, p = this.pose, c = this.cam, dx = Math.sin(a) * Math.cos(t), dy = -Math.sin(t), dz = -Math.cos(a) * Math.cos(t); this.shot = to;
    this.focus.set(to.x + dx * to.dist, to.y + dy * to.dist, to.z + dz * to.dist); Object.assign(p, { x: this.focus.x, z: this.focus.z, dist: to.dist, az: to.az, tilt: to.tilt }); if (s) Object.assign(g, p, { az: s.toAz, tilt: s.toTilt });
    c.position.set(to.x, to.y, to.z); c.up.set(0, 1, 0); c.lookAt(this.focus); c.fov = to.fov; this.sight = Math.exp(Math.log(to.dist) + (Math.log(HAZE) - Math.log(AHEAD)) * this.standing);
    c.near = clamp((to.y - Math.max(0, this.h(to.x, to.z), s ? s.y : 0)) * 0.24, 0.4, Math.max(0.4, to.dist * 0.12)); c.far = Math.max(16000, to.dist * 9 + 12000) + 14000 * this.standing; c.updateProjectionMatrix(); c.updateMatrixWorld(true);
  }
  update(dt: number) {
    if (this.stood || this.blend) return this.stand(dt);
    const g = this.goal, p = this.pose;
    if (this.keys.size) {
      const K = (k: string) => this.keys.has(k), s = g.dist * 0.42 * dt, a = (g.az * Math.PI) / 180, fw = (K('arrowup') || K('w') ? 1 : 0) - (K('arrowdown') || K('s') ? 1 : 0), rt = (K('arrowright') || K('d') ? 1 : 0) - (K('arrowleft') || K('a') ? 1 : 0);
      if ((fw || rt) && this.orbiting) { this.user(true); g.az -= rt * 55 * dt; g.dist = clamp(g.dist * Math.exp(-fw * dt * 1.4), NEAREST, REACH); }
      else if (fw || rt) { this.user(); g.x += (Math.sin(a) * fw + Math.cos(a) * rt) * s; g.z += (-Math.cos(a) * fw + Math.sin(a) * rt) * s; }
      const ro = (K('q') ? 1 : 0) - (K('e') ? 1 : 0); if (ro) { this.user(true); g.az += ro * 55 * dt; } const ti = (K('r') ? 1 : 0) - (K('f') ? 1 : 0); if (ti) { this.user(true); g.tilt = clamp(g.tilt + ti * 34 * dt, 12, 89); }
      const zo = (K('-') || K('_') ? 1 : 0) - (K('=') || K('+') ? 1 : 0); if (zo) { this.user(true); g.dist = clamp(g.dist * Math.exp(zo * dt * 1.4), NEAREST, REACH); }
    }
    if (this.drift) g.az += this.drift * dt;
    if (this.fly) {
      const f = this.fly, to = this.follow?.(); if (to) { f.b.x = clamp(to.x, LIMIT.x0, LIMIT.x1); f.b.z = clamp(to.z, LIMIT.z0, LIMIT.z1); } f.t = Math.min(1, f.t + dt / f.T); const e = ease(f.t), L = (a: number, b: number) => a + (b - a) * e; p.x = L(f.a.x, f.b.x); p.z = L(f.a.z, f.b.z); p.az = L(f.a.az, f.b.az); p.tilt = L(f.a.tilt, f.b.tilt); p.dist = Math.exp(L(Math.log(f.a.dist), Math.log(f.b.dist))) + Math.sin(f.t * Math.PI) ** 2 * f.hop; if (f.t >= 1) this.fly = null; else { Object.assign(g, f.b); }
    } else {
      if (this.follow) { const v = this.follow(); if (!v) { this.follow = null; this.onFollowLost?.(); } else { g.x = v.x; g.z = v.z; this.followBlend = Math.min(1, this.followBlend + dt * 0.7); } }
      g.x = clamp(g.x, LIMIT.x0, LIMIT.x1); g.z = clamp(g.z, LIMIT.z0, LIMIT.z1);
      const k = 1 - Math.exp(-dt * 9), kp = this.follow ? 1 - Math.exp(-dt * (2 + 10 * this.followBlend)) : this.mode === 'pan' ? 1 : 1 - Math.exp(-dt * 6); p.x += (g.x - p.x) * kp; p.z += (g.z - p.z) * kp; p.dist *= Math.exp((Math.log(g.dist) - Math.log(p.dist)) * k); p.az += (g.az - p.az) * k; p.tilt += (g.tilt - p.tilt) * k;
    }
    const fy = this.follow?.()?.y ?? Math.max(0, this.h(p.x, p.z)); this.focusY += (fy - this.focusY) * (1 - Math.exp(-dt * 4)); this.place();
  }
  resize(w: number, h: number) { this.cam.aspect = w / h; if (this.stood || this.blend) this.cam.updateProjectionMatrix(); else this.place(); }
}
