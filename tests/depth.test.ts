import { describe, expect, it } from 'vitest';
import { GLASS, UNDER, depthMark } from '../web/src/live/depth.ts';

describe('what runs underground', () => {
  it('is drawn over land and water (0 to 4) and before decks, buildings and trees (6 to 8), in the opaque pass', () => {
    for (const [under] of Object.values(UNDER)) { expect(under).toBeGreaterThan(4); expect(under).toBeLessThan(6); }
    expect(GLASS.transparent).toBe(false); expect(GLASS.depthTest).toBe(false);
  });
  it('is drawn after them all in the underground view', () => { for (const [, over] of Object.values(UNDER)) expect(over).toBeGreaterThan(30); });
  it('has its depth marked where there is ground over its roof, and not from far off', () => {
    expect(depthMark(-3, 1)).toBe(0); expect(depthMark(0.5, 1)).toBe(0); expect(depthMark(8, 1)).toBe(1); expect(depthMark(8, 5)).toBe(0);
    expect(depthMark(2, 1)).toBeGreaterThan(0); expect(depthMark(2, 1)).toBeLessThan(1);
  });
});
