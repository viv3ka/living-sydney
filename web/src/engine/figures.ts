import type * as THREE from 'three';
type Three = Pick<typeof import('three'), 'BufferGeometry' | 'BufferAttribute'>;

/** The shapes people are drawn with (people.ts places and moves them; three.js is handed in, as people.ts explains).
 *
 *  A figure is a handful of tubes, each running along points the vertex shader works out for its part (a leg from the hip by
 *  the knee to the foot as the stride carries it, an arm from the shoulder to the hand), and a head, and for a rider two wheels and two lamps, each a square
 *  the fragment shader cuts round: the head into a ball that faces the eye, a lamp into a dot, a wheel into a tyre and spokes. Every vertex carries `fig`: its part, then for a tube how far along it is
 *  (0 to 1; a leg has a ring at 0.5 for the knee) and its corner of the tube's section, and for a wheel 2 and its corner of the
 *  square. The torso and what a rider carries are four-sided; limbs and tubes are three-sided, which
 *  at this size reads the same and leaves the vertices a knee and a bicycle's fittings need. The figures are drawn a few metres
 *  tall at most and never nearer than the camera allows (220 m), about twenty pixels from head to foot, so they need no more.
 *
 *  Parts, walkers: 0 torso, 1 head, 2 and 3 legs, 4 and 5 arms, 6 a skirt. Riders the same but for the skirt, then 6 to 11 the frame (chainstay, seat tube,
 *  down tube, top tube, fork, seatstay), 12 the saddle, 13 the handlebar, 14 the cranks, 15 a backpack, 16 a basket, 17 and 18
 *  the wheels, 19 the front lamp, 20 the rear one.
 *
 *  The bicycle is the same under every rider but for how upright they sit, so its vertices are placed here and not by the
 *  shader, which would otherwise work every tube out again at every vertex of every rider: each of its vertices carries where it
 *  stands under a rider leaning to the bars (`bk0`), under one sitting upright (`bk1`), and on a scooter (`bk2`), in the
 *  figure's frame (ahead, up, left), and the shader has only to pick between them. */
export const WALKER_PARTS = 7, RIDER_PARTS = 21, WHEEL = 17, LAMP = 19;
/** where the bottom bracket is, which the cranks turn about, and where a scooter's missing parts are folded away, inside its deck */
export const CRANK: V = [0, 0.28, 0], AWAY: V = [0, 0.11, 0];
/** how upright the rider of a town bicycle sits whose top tube is dropped to step through: `bk2` holds that tube, at this posture */
export const STEP = 0.8;

type V = [number, number, number];
const mix = (a: V, b: V, t: number): V => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
/** A vertex of the bicycle or the scooter and what rides with it, as people-gl.ts FIG_BODY would have stood it: part, how far
 *  along its tube, its corner, and `up` from 0 (leaning to the bars) to 1 (upright). The shader keeps what turns or is each
 *  rider's own: the cranks' angle, a broad back's push on the backpack, whether anything is carried. */
function bike(part: number, t: number, o: number[], up: number, scoot: boolean, step = false): V {
  const bar: V = scoot ? [0.4, 1.05, 0] : mix([0.47, 0.98, 0], [0.4, 1.08, 0], up), R: V = [-0.52, 0.34, 0], F: V = [0.52, 0.34, 0], S: V = [-0.15, 0.86, 0];
  const Ht: V = [bar[0] - 0.09, bar[1], 0], H = mix(F, Ht, 0.56 / (Ht[1] - 0.34)), Bb = CRANK;
  if (part >= WHEEL && part < LAMP) { const r = scoot ? 0.11 : 0.34; return [(part === WHEEL ? -1 : 1) * (scoot ? 0.42 : 0.52) + o[0] * r, r + o[1] * r, 0]; }
  if (part === LAMP) return scoot ? add(bar, [0.075, -0.09, 0]) : add(mix(F, Ht, 0.62), [0.05, 0, 0]);
  if (part === LAMP + 1) return scoot ? [-0.4, 0.2, 0] : [-0.265, 0.87, 0];
  let a: V | undefined, b: V | undefined, hw = [0.027, 0.027], across = false;
  if (scoot) {
    if (part === 6) { a = [-0.42, 0.11, 0]; b = [0.34, 0.11, 0]; hw = [0.035, 0.085]; }
    else if (part === 10) { a = [0.42, 0.12, 0]; b = bar; hw = [0.03, 0.03]; }
    else if (part === 13 || part === 15) { a = b = bar; } else return AWAY;
  }
  if (part === 6) { a ??= R; b ??= Bb; }
  else if (part === 7) { a = Bb; b = add(S, [-0.02, 0.07, 0]); }
  else if (part === 8) { a = Bb; b = H; }
  else if (part === 9) { a = step ? mix(Bb, S, 0.4) : S; b = H; }
  else if (part === 10) { a ??= F; b ??= Ht; }
  else if (part === 11) { a = R; b = S; hw = [0.02, 0.02]; }
  else if (part === 12) { a = [-0.28, 0.925, 0]; b = [-0.02, 0.915, 0]; hw = [0.022, 0.06 + (0.02 - 0.06) * t]; }
  else if (part === 13) { a = add(bar, [0, 0, -0.23]); b = add(bar, [0, 0, 0.23]); hw = [0.022, 0.022]; across = true; }
  else if (part === 14) { a = add(Bb, [0.17, 0, 0.09]); b = add(Bb, [-0.17, 0, -0.09]); hw = [0.02, 0.02]; }
  else if (part === 15) {
    // the backpack, clear of the back of a rider of middling build
    const hip: V = scoot ? [0, 1, 0] : [-0.12, 0.95, 0], sh: V = scoot ? [0.06, 1.5, 0] : mix([0.24, 1.36, 0], [0.13, 1.44, 0], up), d: V = [(sh[0] - hip[0]) * 1.85, (sh[1] - hip[1]) * 1.85, 0];
    const k = 0.105 + 0.085, bk: V = [-d[1] * k, d[0] * k, 0]; a = add(add(hip, [d[0] * 0.17, d[1] * 0.17, 0]), bk); b = add(add(hip, [d[0] * 0.48, d[1] * 0.48, 0]), bk); hw = [0.075, 0.13 + (0.115 - 0.13) * t];
  }
  else { const k = 0.8 + 0.2 * t; a = add(bar, [0.17, -0.2, 0]); b = add(bar, [0.17, 0.03, 0]); hw = [0.1 * k, 0.15 * k]; }
  const c = mix(a!, b!, t), ax = [b![0] - a![0], b![1] - a![1]], len = Math.sqrt(ax[0] * ax[0] + ax[1] * ax[1] + 1e-9);
  return across ? [c[0] + o[1] * hw[0], c[1] + o[0] * hw[1], c[2]] : [c[0] + (ax[1] / len) * o[0] * hw[0], c[1] - (ax[0] / len) * o[0] * hw[0], c[2] + o[1] * hw[1]];
}

const BOX = [[-1, -1], [1, -1], [1, 1], [-1, 1]], TRI = [[1, 0], [-1, 1], [-1, -1]];
/** a tube: its part, its section's corners, its rings */
type Tube = [part: number, section: number[][], rings: number];

function build(T: Three, tubes: Tube[], discs: number[], rider = false): THREE.BufferGeometry {
  const fig: number[] = [], index: number[] = [];
  for (const [p, sec, rings] of tubes) {
    const b = fig.length / 4, n = sec.length;
    for (let r = 0; r < rings; r++) for (const [x, z] of sec) fig.push(p, r / (rings - 1), x, z);
    // the sides and both ends, wound to face outward once the shader has stood the figure in the street (its frame there is
    // left-handed: ahead, up, left), since only faces turned to the eye are drawn; tests/people.test.ts holds them so
    for (let r = 0; r < rings - 1; r++) for (let s = 0; s < n; s++) { const a = b + r * n + s, c = b + r * n + ((s + 1) % n); index.push(a, c, c + n, a, c + n, a + n); }
    const e0 = b, e1 = b + (rings - 1) * n; for (let s = 1; s < n - 1; s++) index.push(e0, e0 + s + 1, e0 + s, e1, e1 + s, e1 + s + 1);
  }
  for (const p of discs) {
    const b = fig.length / 4; for (const [x, y] of BOX) fig.push(p, 2, x, y);
    // a wheel has both faces, to be seen from either side; a head's or a lamp's square always faces the eye
    index.push(b, b + 1, b + 2, b, b + 2, b + 3); if (p === WHEEL || p === WHEEL + 1) index.push(b, b + 2, b + 1, b, b + 3, b + 2);
  }
  const g = new T.BufferGeometry(), f = new Float32Array(fig);
  // three.js wants a position to count vertices by; the shader reads `fig`
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(f.length / 4 * 3), 3)); g.setAttribute('fig', new T.BufferAttribute(f, 4)); g.setIndex(index);
  if (rider) {
    const n = f.length / 4, bk = [0, 1, 2].map(() => new Float32Array(n * 3));
    for (let i = 0; i < n; i++) {
      const p = f[i * 4], t = f[i * 4 + 1], o = [f[i * 4 + 2], f[i * 4 + 3]]; if (p < 6) continue;
      // the top tube has no scooter to stand on, and keeps its dropped shape there
      bk[0].set(bike(p, t, o, 0, false), i * 3); bk[1].set(bike(p, t, o, 1, false), i * 3); bk[2].set(p === 9 ? bike(p, t, o, STEP, false, true) : bike(p, t, o, 0, true), i * 3);
    }
    bk.forEach((a, k) => g.setAttribute('bk' + k, new T.BufferAttribute(a, 3)));
  }
  return g;
}

const BODY: Tube[] = [[0, BOX, 2], [2, TRI, 3], [3, TRI, 3], [4, TRI, 2], [5, TRI, 2]];
/** A walker or runner: 48 vertices, as many as before the legs had knees and the head was round. */
export const walkerGeometry = (T: Three) => build(T, [...BODY, [6, TRI, 2]], [1]);
/** A rider and the bicycle or scooter: 128 vertices (142 before the bicycle had a saddle, a handlebar, cranks and seatstays and
 *  the rider something to carry: the wheels, once ten-sided, are squares cut round, and so are the head and the lamps). */
export const riderGeometry = (T: Three) => build(T, [...BODY, ...[6, 7, 8, 9, 10, 11, 12, 13, 14].map((p): Tube => [p, TRI, 2]), [15, BOX, 2], [16, BOX, 2]], [1, WHEEL, WHEEL + 1, LAMP, LAMP + 1], true);
/** A mark from afar, and a shadow: one quad, x across from −1 to 1, y up from 0 to 1. */
export function quadGeometry(T: Three): THREE.BufferGeometry {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g;
}
