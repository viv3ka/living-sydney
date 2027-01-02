import { describe, expect, it } from 'vitest';
import { GAP, SHOWS, pulled, settled, within } from '../web/src/ui/floats.ts';

const W = 1200, H = 800, b = { x: 100, y: 100, w: 300, h: 200 }, least: [number, number] = [240, 130];
describe('panels moved and resized (ui/floats.ts)', () => {
  it('moves whole, and stops at the window', () => {
    expect(pulled(b, '', 50, -20, W, H, least)).toEqual({ x: 150, y: 80, w: 300, h: 200 });
    expect(pulled(b, '', 5000, 5000, W, H, least)).toEqual({ x: W - GAP - 300, y: H - GAP - SHOWS, w: 300, h: SHOWS }); expect(pulled(b, '', -5000, -5000, W, H, least)).toMatchObject({ x: GAP, y: GAP });
  });
  it('is pulled by the sides held, the others staying where they are', () => {
    expect(pulled(b, 'se', 40, 30, W, H, least)).toEqual({ x: 100, y: 100, w: 340, h: 230 }); expect(pulled(b, 'nw', -40, -30, W, H, least)).toEqual({ x: 60, y: 70, w: 340, h: 230 });
    expect(pulled(b, 'w', 5000, 9, W, H, least)).toEqual({ x: 160, y: 100, w: 240, h: 200 }); expect(pulled(b, 's', 9, -5000, W, H, least)).toEqual({ x: 100, y: 100, w: 300, h: 130 });
    expect(pulled(b, 'e', 5000, 0, W, H, least).w).toBe(W - GAP - 100);
  });
  it('one already smaller than the least does not jump when an edge is touched', () => { const s = { x: 10, y: 10, w: 200, h: 60 }; expect(pulled(s, 'se', 0, 0, W, H, least)).toEqual(s); });
  it('keeps to the corner it was left nearest, in a window of another size', () => {
    const p = settled({ x: 880, y: 20, w: 300, h: 200 }, W, H); expect(p).toEqual({ side: 'r', dx: 20, end: 't', dy: 20 });
    expect(within({ ...p, dx: 700, dy: 500 }, 300, 200, 800, 600)).toEqual({ dx: 800 - GAP - 300, dy: 600 - GAP - SHOWS }); expect(within(p, 900, 900, 800, 600)).toEqual({ dx: GAP, dy: 20 });
  });
});
