import { describe, expect, it } from 'vitest';
import { schoolNear } from '../web/src/engine/people-plan.ts';

describe('how near a school a place is', () => {
  it('is what measuring every school gives, on either side of the map\'s middle and of a square\'s edge', () => {
    let seed = 7; const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), S = new Float32Array(600).map(() => (r() - 0.5) * 12000), near = (x: number, z: number) => schoolNear(S, x, z);
    const every = (x: number, z: number) => { let best = 1e9; for (let i = 0; i < S.length; i += 2) best = Math.min(best, Math.hypot(S[i] - x, S[i + 1] - z)); return Math.max(0, 1 - best / 400); };
    let some = 0; for (let k = 0; k < 4000; k++) { const x = k % 9 ? (r() - 0.5) * 13000 : Math.round((r() - 0.5) * 30) * 400, z = (r() - 0.5) * 13000; expect(near(x, z)).toBe(every(x, z)); if (near(x, z) > 0) some++; }
    expect(some).toBeGreaterThan(200); expect(near(S[0], S[1])).toBe(1);
  });
  it('is nothing in a city whose places name no school', () => { expect(schoolNear(new Float32Array(0), 0, 0)).toBe(0); });
});
