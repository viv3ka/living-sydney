import type * as THREE from 'three';
type Three = Pick<typeof import('three'), 'BufferGeometry' | 'BufferAttribute'>;

/** The shapes people are drawn with (people.ts places and moves them; three.js is handed in, as people.ts explains).
 *
 *  A figure is a handful of boxes, each running between two points the vertex shader works out for its part (a leg from the
 *  hip to the foot as the stride swings it, a shin from the knee to the pedal as the crank turns), and for a rider two wheels,
 *  each a disc the fragment shader hollows into a tyre. Every vertex carries `fig`: its part, then for a box which end it is at
 *  (0 or 1) and which corner of the box's section (±1, ±1), and for a disc 2 and the corner's cosine and sine. The figures are
 *  drawn a few metres tall at most and never nearer than the camera allows (220 m), about twenty pixels from head to foot, so
 *  they need no more.
 *
 *  Parts, walkers: 0 torso, 1 head, 2 and 3 legs, 4 and 5 arms, and 6 to 10 an under-five with them, collapsed to nothing for a
 *  walker with none (people-gl.ts FIG_V: a pram's bar, body, hood and two wheel pairs; a carried child's torso, head and legs; a
 *  walking child's torso, head, two legs and the arm up to the adult's hand). Riders: 0 torso, 1 head, 2 and 3 thighs, 4 and 5 shins, 6 and
 *  7 arms, 8 to 12 the frame (chainstay, seat tube, down tube, top tube, fork), 13 and 14 the wheels, 15 the front lamp, 16 the
 *  rear one. */
export const WALKER_PARTS = 11, RIDER_PARTS = 17, WHEEL = 13, LAMP = 15;

function build(T: Three, boxes: number[], discs: number[]): THREE.BufferGeometry {
  const fig: number[] = [], index: number[] = [];
  for (const p of boxes) {
    const b = fig.length / 4;
    for (let t = 0; t < 2; t++) for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) fig.push(p, t, x, z);
    // the four sides and both ends, wound outward (the shader lights each face flat, from its own slope, so winding only matters
    // for culling, which is off)
    for (let s = 0; s < 4; s++) { const a = b + s, c = b + ((s + 1) % 4); index.push(a, c, c + 4, a, c + 4, a + 4); }
    index.push(b, b + 2, b + 1, b, b + 3, b + 2, b + 4, b + 5, b + 6, b + 4, b + 6, b + 7);
  }
  for (const p of discs) {
    const b = fig.length / 4, n = 10; fig.push(p, 2, 0, 0);
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; fig.push(p, 2, Math.cos(a), Math.sin(a)); }
    for (let i = 0; i < n; i++) index.push(b, b + 1 + i, b + 1 + ((i + 1) % n));
  }
  const g = new T.BufferGeometry(), f = new Float32Array(fig);
  // three.js wants a position to count vertices by; the shader reads `fig`
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(f.length / 4 * 3), 3)); g.setAttribute('fig', new T.BufferAttribute(f, 4)); g.setIndex(index);
  return g;
}

/** A walker or runner: six boxes, and five for an under-five with them, 88 vertices. */
export const walkerGeometry = (T: Three) => build(T, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], []);
/** A rider and the bicycle or scooter: thirteen boxes, two lamps and two wheels, 158 vertices. */
export const riderGeometry = (T: Three) => build(T, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16], [13, 14]);
/** A mark from afar, and a shadow: one quad, x across from −1 to 1, y up from 0 to 1. */
export function quadGeometry(T: Three): THREE.BufferGeometry {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g;
}

/** A body standing, as shares of its height: what every person's figure is built from, the walkers' here (people-gl.ts FIG_V)
 *  and the people at rest (rest-gl.ts), so that the map draws one kind of adult and one kind of child. A part is a box between
 *  two joints; lengths and half-thicknesses are shares of the standing height, so a body of height h has a thigh h × thigh long.
 *
 *  Standing, from the ground up: foot (the sole to the ankle), shin, thigh to the hip joint; torso to its top (the neck's foot);
 *  neck; head to the crown. These add to one. Sitting on the ground the hip joint is h × seat above it, and the rest of the body
 *  above the hips is as it stands: a pose keeps each part's length and turns it about its joint.
 *
 *  The adult is the walker as it has been drawn since the first figures (1.72 m: hip 0.9 m, torso top 1.43 m, crown 1.71 m).
 *  The children are measured against it: heights from WHO's growth standards and references (the medians at each age, both
 *  sexes), the head against the height as artists' and anatomists' tables give it (about four heads tall at birth, five at two
 *  to three, six at six, seven at twelve, seven and a half grown), the legs a little shorter for the height the younger the
 *  child; then drawn and checked against photographs (handoff-drawing.md, "The bodies"). */
export interface Body {
  /** the standing height drawn, metres: the least and the most (a figure's own height is a hash between them) */
  tall: readonly [number, number];
  foot: number; shin: number; thigh: number; torso: number; neck: number; head: number;
  /** sitting on the ground, the hip joint above it */
  seat: number;
  /** the shoulder joint below the torso's top and out from the middle; the hip joint out from the middle */
  shoulderDrop: number; shoulderOut: number; hipOut: number;
  /** the upper arm, shoulder to elbow; the forearm with the hand, elbow to the fingers' ends */
  upperArm: number; forearm: number;
  /** half-thicknesses: [front to back, side to side at the hips, side to side at the shoulders] */
  torsoHw: readonly [number, number, number];
  /** half-thicknesses: [front to back, side to side] */
  headHw: readonly [number, number];
  /** half-thicknesses: [front to back at the top, at the bottom, side to side] */
  thighHw: readonly [number, number, number]; shinHw: readonly [number, number, number];
  /** half-thickness of the upper arm and the forearm */
  armHw: readonly [number, number];
}
const share = (h: number, b: Omit<Body, 'tall'>, tall: readonly [number, number]): Body => {
  const s = (v: number) => +(v / h).toFixed(4), t = <T extends readonly number[]>(v: T) => v.map(s) as unknown as T;
  return { tall, foot: s(b.foot), shin: s(b.shin), thigh: s(b.thigh), torso: s(b.torso), neck: s(b.neck), head: s(b.head), seat: s(b.seat),
    shoulderDrop: s(b.shoulderDrop), shoulderOut: s(b.shoulderOut), hipOut: s(b.hipOut), upperArm: s(b.upperArm), forearm: s(b.forearm),
    torsoHw: t(b.torsoHw), headHw: t(b.headHw), thighHw: t(b.thighHw), shinHw: t(b.shinHw), armHw: t(b.armHw) };
};
/** The bodies, each given in metres at a height of its own and kept as shares of it. Under five: from about one year, when a
 *  child walks (0.76 m), to five (1.10 m); the walking under-fives' mean is 0.92 m, the head a fifth of it (crown to chin 0.2 m
 *  with a little neck). A baby: carried, lying or in a pram, birth (0.50 m) to about fifteen months, the head nearly a quarter.
 *  School age: five to twelve (1.10 to 1.50 m), about six and a half heads. */
export const BODIES = {
  adult: share(1.72, { foot: 0.04, shin: 0.44, thigh: 0.42, torso: 0.53, neck: 0.03, head: 0.25, seat: 0.12, shoulderDrop: 0.03, shoulderOut: 0.2,
    hipOut: 0.085, upperArm: 0.31, forearm: 0.31, torsoHw: [0.105, 0.15, 0.18], headHw: [0.1, 0.085], thighHw: [0.075, 0.062, 0.065], shinHw: [0.058, 0.05, 0.065], armHw: [0.045, 0.04] }, [1.62, 1.84]),
  school: share(1.3, { foot: 0.03, shin: 0.32, thigh: 0.31, torso: 0.4, neck: 0.02, head: 0.22, seat: 0.085, shoulderDrop: 0.022, shoulderOut: 0.145,
    hipOut: 0.062, upperArm: 0.23, forearm: 0.23, torsoHw: [0.072, 0.105, 0.125], headHw: [0.094, 0.081], thighHw: [0.059, 0.048, 0.051], shinHw: [0.045, 0.038, 0.048], armHw: [0.034, 0.03] }, [1.1, 1.5]),
  underFive: share(0.92, { foot: 0.02, shin: 0.2, thigh: 0.195, torso: 0.3, neck: 0.01, head: 0.195, seat: 0.05, shoulderDrop: 0.018, shoulderOut: 0.1,
    hipOut: 0.045, upperArm: 0.15, forearm: 0.15, torsoHw: [0.07, 0.092, 0.1], headHw: [0.083, 0.075], thighHw: [0.05, 0.043, 0.045], shinHw: [0.042, 0.037, 0.042], armHw: [0.035, 0.032] }, [0.76, 1.08]),
  baby: share(0.66, { foot: 0.012, shin: 0.12, thigh: 0.12, torso: 0.245, neck: 0.005, head: 0.158, seat: 0.035, shoulderDrop: 0.014, shoulderOut: 0.08,
    hipOut: 0.036, upperArm: 0.1, forearm: 0.1, torsoHw: [0.066, 0.08, 0.083], headHw: [0.073, 0.062], thighHw: [0.046, 0.036, 0.04], shinHw: [0.033, 0.028, 0.03], armHw: [0.03, 0.026] }, [0.5, 0.8]),
} as const satisfies Record<string, Body>;
/** The bodies' numbers in the shaders (people-gl.ts BODY `body(k)`); the same as rest-gl.ts's kinds, with the baby after. */
export const BODY_KIND = { adult: 0, underFive: 1, school: 2, baby: 3 } as const;

/** A box of a figure: from a to b, metres, and its half-thicknesses [across the line a–b in the plane of its turn, side to side]. */
export interface Box { a: readonly [number, number, number]; b: readonly [number, number, number]; hw: readonly [number, number] }
/** A pram (a pushchair), in its own frame: x forward, the way it is pushed, from its handle; y up from the ground; z to its left;
 *  metres. Measured from a photograph of a man pushing one (Wikimedia Commons, West Hollywood, July 2024) against his height:
 *  the handle 1 m up, 0.4 m ahead of the one pushing, the rear wheels 0.7 m ahead, the hood over the back of the seat. Parked,
 *  it stands as pushed, its handle toward the adult beside it. Five boxes: the frame (handle down to the rear axle, as wide as
 *  the handle), the seat's body, the hood, the rear wheels, the front wheels; each pair of wheels is one box as wide as the
 *  pram. `ahead` is how far ahead of the one pushing its handle is. */
export const PRAM = {
  ahead: 0.42,
  frame: { a: [0, 1, 0], b: [0.25, 0.22, 0], hw: [0.018, 0.24] },
  body: { a: [0.16, 0.5, 0], b: [0.7, 0.5, 0], hw: [0.17, 0.24] },
  hood: { a: [0.08, 0.97, 0], b: [0.46, 0.84, 0], hw: [0.09, 0.26] },
  rear: { a: [0.2, 0.1, 0], b: [0.32, 0.1, 0], hw: [0.1, 0.27] },
  front: { a: [0.58, 0.08, 0], b: [0.68, 0.08, 0], hw: [0.08, 0.25] },
} as const satisfies { ahead: number } & Record<'frame' | 'body' | 'hood' | 'rear' | 'front', Box>;
