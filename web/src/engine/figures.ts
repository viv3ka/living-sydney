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
