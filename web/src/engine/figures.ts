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
 *  Parts, walkers: 0 torso, 1 head, 2 and 3 legs, 4 and 5 arms. Riders the same, then 6 to 11 the frame (chainstay, seat tube,
 *  down tube, top tube, fork, seatstay), 12 the saddle, 13 the handlebar, 14 the cranks, 15 what is carried (a backpack or a
 *  basket), 16 and 17 the wheels, 18 the front lamp, 19 the rear one. */
export const WALKER_PARTS = 6, RIDER_PARTS = 20, WHEEL = 16, LAMP = 18;

const BOX = [[-1, -1], [1, -1], [1, 1], [-1, 1]], TRI = [[1, 0], [-1, 1], [-1, -1]];
/** a tube: its part, its section's corners, its rings */
type Tube = [part: number, section: number[][], rings: number];

function build(T: Three, tubes: Tube[], discs: number[]): THREE.BufferGeometry {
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
  return g;
}

const BODY: Tube[] = [[0, BOX, 2], [2, TRI, 3], [3, TRI, 3], [4, TRI, 2], [5, TRI, 2]];
/** A walker or runner: 42 vertices (48 before the legs had knees and the head was round). */
export const walkerGeometry = (T: Three) => build(T, BODY, [1]);
/** A rider and the bicycle or scooter: 120 vertices (142 before the bicycle had a saddle, a handlebar, cranks and seatstays and
 *  the rider something to carry: the wheels, once ten-sided, are squares cut round, and so are the head and the lamps). */
export const riderGeometry = (T: Three) => build(T, [...BODY, ...[6, 7, 8, 9, 10, 11, 12, 13, 14].map((p): Tube => [p, TRI, 2]), [15, BOX, 2]], [1, 16, 17, 18, 19]);
/** A mark from afar, and a shadow: one quad, x across from −1 to 1, y up from 0 to 1. */
export function quadGeometry(T: Three): THREE.BufferGeometry {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g;
}
