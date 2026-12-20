import { describe, expect, it } from 'vitest';
import { THIN_TABLE, thinFor } from '../web/src/engine/clouds/clouds.ts';

describe('volumetric clouds: thinning the deck to the observed cover', () => {
  it('covers the whole range, from no cloud to a closed deck', () => {
    expect(THIN_TABLE[0][0]).toBe(0);
    expect(THIN_TABLE[THIN_TABLE.length - 1][0]).toBe(1);
    expect(thinFor(0)).toBeCloseTo(THIN_TABLE[0][1]);
    expect(thinFor(1)).toBeCloseTo(THIN_TABLE[THIN_TABLE.length - 1][1]);
  });
  it('thins less as the cover grows, and holds outside 0..1', () => {
    for (let i = 1; i < THIN_TABLE.length; i++) { expect(THIN_TABLE[i][0]).toBeGreaterThan(THIN_TABLE[i - 1][0]); expect(THIN_TABLE[i][1]).toBeLessThan(THIN_TABLE[i - 1][1]); }
    let last = Infinity; for (let c = 0; c <= 1.0001; c += 0.01) { const b = thinFor(c); expect(b).toBeLessThanOrEqual(last); last = b; }
    expect(thinFor(-1)).toBe(thinFor(0)); expect(thinFor(2)).toBe(thinFor(1));
  });
  it('passes through the table', () => { for (const [c, b] of THIN_TABLE) expect(thinFor(c)).toBeCloseTo(b); });
});
