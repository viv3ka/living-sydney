import { describe, expect, it } from 'vitest';
import { TALL_FROM, TALL_STYLE, markTall } from '../web/src/engine/tall.ts';

/** vertices as [height above ground in metres, style, chance, height byte, tint] */
const mesh = (v: number[][]) => ({ p: Int16Array.from(v.flatMap(([h]) => [0, 0, 0, h * 8])), a: Uint8Array.from(v.flatMap(([, s, r, z, t]) => [s, r, z, t])) });

describe('towers over 255 m', () => {
  it('carry their true height, each its own', () => {
    const m = mesh([[-4, 5, 109, 255, 2], [297.5, 5, 109, 255, 2], [0, 5, 100, 255, 2], [316.5, 5, 100, 255, 2]]); markTall(m.p, m.a);
    expect([...m.a]).toEqual([298, 298, 317, 317].flatMap((h, i) => [5 + TALL_STYLE, i < 2 ? 109 : 100, h - TALL_FROM, 2]));
  });
  it('leave every other building, a tower of 255 m and painted colours as they are', () => {
    const m = mesh([[60, 5, 9, 60, 0], [255, 5, 8, 255, 2], [280, 200, 190, 255, 15], [280, 20, 30, 255, 18], [280, 20, 30, 255, 19], [280, 20, 30, 255, 24], [280, 20, 30, 255, 31], [280, 20, 30, 255, 32], [280, 20, 30, 255, 37]]), was = [...m.a]; markTall(m.p, m.a);
    expect([...m.a]).toEqual(was);
  });
  it('are marked once', () => { const m = mesh([[300, 5, 1, 255, 0]]); markTall(m.p, m.a); const one = [...m.a]; markTall(m.p, m.a); expect([...m.a]).toEqual(one); });
});
