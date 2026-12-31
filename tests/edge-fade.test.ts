import { describe, expect, it } from 'vitest';
import { COMMON_FRAG } from '../web/src/engine/env.ts';

/** The fog's fade at the map's west, north and south edges, taken from the shader itself and run here: how much of the fog's
 *  colour covers a point `x`, `z` seen from `d` metres off, with the noise that makes the band ragged at `n`. */
const smoothstep = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
const line = /vec4 b=uHeightBox;(.*?)float east=/s.exec(COMMON_FRAG)![1].replace(/\bfloat /g, 'let ').replace(/\bmin\(/g, 'Math.min(').replace(/\bmax\(/g, 'Math.max(');
const run = new Function('wp', 'b', 'd', 'noise', 'smoothstep', 'clamp', `let f=0; ${line.replace(/wp\.xz\*\.00017/, '0')} return f;`);
// Melbourne's grid of heights: its corner, width and depth
const BOX = { x: -32000, y: -26000, z: 71031, w: 65000 };
const fade = (x: number, z: number, d: number, n: number) => run({ x, z }, BOX, d, () => n, smoothstep, clamp) as number;
const NOISE = [0, 0.5, 1];

describe('the fade at the map’s edge', () => {
  it('leaves Sunbury, 872 m inside the northern edge, its colours from close by', () => {
    for (const n of NOISE) { expect(fade(-21221, -25128, 600, n)).toBe(0); expect(fade(-21221, -25128, 1200, n)).toBeLessThan(0.05); }
  });
  it('is the whole band from 9 km off and more', () => {
    for (const d of [9000, 40000, 115000]) { expect(fade(-21221, -25128, d, 0.5)).toBe(1); expect(fade(0, -20400, d, 1)).toBe(0); expect(fade(0, -22500, d, 0.5)).toBeGreaterThan(0.1); }
  });
  it('still covers the line where the land ends, however near', () => {
    for (const d of [100, 600, 3000, 30000]) for (const n of [0.5, 1]) for (const [x, z] of [[0, -26000], [0, 39000], [-32000, 0]]) expect(fade(x, z, d, n)).toBeGreaterThan(0.95);
  });
  it('never covers more than it did when it was one width for all distances', () => {
    for (const d of [220, 1500, 5000, 9000]) for (const n of NOISE) for (let k = 0; k < 7000; k += 250) expect(fade(0, -26000 + k, d, n)).toBeLessThanOrEqual(fade(0, -26000 + k, 9000, n) + 1e-9);
  });
});
