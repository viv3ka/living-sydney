import { describe, expect, it } from 'vitest';
import { DataUtils } from 'three';
import { cityStart, half16, landHeights } from '../web/src/engine/heights.ts';

describe('heights decoded in the worker', () => {
  it('gives every int16 the half float three.js gives it', () => { let bad = 0; for (let h = -32768; h < 32768; h++) if (half16(h) !== DataUtils.toHalfFloat(h / 16)) bad++; expect(bad).toBe(0); });
  it('keeps the metres south row first and turns the texture north row first', () => {
    const { metres, tex } = landHeights(new Int16Array([16, 32, 48, 64, -80, 0]).buffer, 3, 2);
    expect([...metres]).toEqual([1, 2, 3, 4, -5, 0]); expect([...tex]).toEqual([4, -5, 0, 1, 2, 3].map((v) => DataUtils.toHalfFloat(v)));
  });
  it('reads what the server writes, and nothing from an unfilled page', () => {
    expect(cityStart('37b4dc7c9f,3457,1921,1')).toEqual({ v: '37b4dc7c9f', gw: 3457, gh: 1921, trees: true, heights: 0 });
    expect(cityStart(encodeURIComponent('2026-12-24, 01:51') + ',10,20,0')).toEqual({ v: '2026-12-24, 01:51', gw: 10, gh: 20, trees: false, heights: 0 });
    for (const s of ['%CITY_START%', '', null, undefined]) expect(cityStart(s)).toBeNull();
  });
});
