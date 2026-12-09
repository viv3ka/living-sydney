// Riders on a path, a cycleway or a shared path keep a quarter of its width left of its line, but no further than on a link
// 6 m wide: the network's plaza rule gives a shared path across a square up to 20 m, and riders 5 m off its line would ride
// beside the path and not on it.
import { describe, expect, it } from 'vitest';
import { band } from '../web/src/engine/people-plan.ts';

describe("riders' band on a wide link", () => {
  it('keeps riders within 1.5 m of the line, however wide the link', () => {
    for (const w of [6, 8, 12.25, 20]) expect(band('shared', w, 'ride', false).lat, `${w} m`).toBe(1.5);
    expect(band('cycleway', 20, 'ride', true).lat).toBe(1.5);
    expect(band('path', 14.25, 'ride', false).lat).toBe(1.5);
  });
  it('leaves a narrower link, riders in traffic and walkers as they were', () => {
    expect(band('shared', 2.5, 'ride', false)).toEqual({ lat: 0.625, spread: 0.5 });
    expect(band('street', 20, 'ride', false)).toEqual({ lat: 1, spread: 0.5 });
    expect(band('shared', 20, 'walk', false).lat).toBeCloseTo(2.4);
    expect(band('shared', 20, 'walk', false).spread).toBeCloseTo(14);
  });
});
