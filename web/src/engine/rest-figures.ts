import type * as THREE from 'three';
import { LATTICE } from './people-gl.ts';
type Three = Pick<typeof import('three'), 'BufferGeometry' | 'BufferAttribute'>;

/** The figures of people at rest: W's own file, so that it and workstream R's figures.ts and people-gl.ts never change the
 *  same lines (the orchestrating session, 12 December 2026). R owns a person's and a child's proportions, the pram and the
 *  palette; W adds the sitting and lying poses and a child's play on the spot (rest-gl.ts), and takes the rest from R. */

/** A person at rest (rest.ts, rest-gl.ts): ten boxes, 80 vertices. Parts: 0 torso, 1 head, 2 and 3 thighs, 4 and 5 shins, 6
 *  and 7 upper arms, 8 and 9 forearms; the shader sets each between two joints of a pose (sitting, lying, standing). Each
 *  vertex carries `fig` as figures.ts's do: its part, which end of the box it is at (0 or 1), and which corner of the box's
 *  section (±1, ±1). */
export const REST_PARTS = 10;
export function restGeometry(T: Three): THREE.BufferGeometry {
  const fig: number[] = [], index: number[] = [];
  for (let p = 0; p < REST_PARTS; p++) {
    const b = fig.length / 4;
    for (let t = 0; t < 2; t++) for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) fig.push(p, t, x, z);
    for (let s = 0; s < 4; s++) { const a = b + s, c = b + ((s + 1) % 4); index.push(a, c, c + 4, a, c + 4, a + 4); }
    index.push(b, b + 2, b + 1, b, b + 3, b + 2, b + 4, b + 5, b + 6, b + 4, b + 6, b + 7);
  }
  const g = new T.BufferGeometry(), f = new Float32Array(fig);
  g.setAttribute('position', new T.BufferAttribute(new Float32Array((f.length / 4) * 3), 3)); g.setAttribute('fig', new T.BufferAttribute(f, 4)); g.setIndex(index);
  return g;
}

/** The walkers' colours of clothes, legs, skin, hair and helmets, taken from R's shader text (people-gl.ts LATTICE), one line
 *  each, so that people at rest are dressed as the walkers are, and follow them when R changes a colour. */
export const PALETTE_FNS = ['cloth', 'legs', 'skin', 'hair', 'helmet'] as const;
export function palette(src = LATTICE): string {
  return PALETTE_FNS.map((n) => {
    const m = src.match(new RegExp(`^vec3 ${n}\\(.*$`, 'm'));
    if (!m) throw new Error(`rest-figures: people-gl.ts has no one-line ${n}()`);
    return m[0];
  }).join('\n');
}

/** Stand-ins for a child's figure until R's constants land (R names them; these keep W's names meanwhile): height as a share
 *  of an adult's 1.72 m, and the head's size against an adult's. An under-five 0.86 to 1 m (R's walking child is 0.92 m, from
 *  WHO's growth standards), a baby 0.65 m lying, a school-age child 1.15 to 1.5 m; the head a fifth of a child's height, as
 *  R's. Drawn only when rest-plan.ts KIDS is on. */
export const CHILD = { under5: [0.5, 0.58], baby: 0.38, school: [0.67, 0.87], head: 1.35 } as const;
