import { describe, expect, it } from 'vitest';
import { dry, hollows, reach } from '../web/src/engine/reach.ts';
import { RANGES, askedRise, parseFlood } from '../web/src/engine/flood-look.ts';
import saved from '../web/src/engine/flood-look.json';

/** A strip of ground three cells deep, the same across: sea, a beach, a ridge 5 m high, a hollow at 2 m, high ground. */
const line = [0, 1, 3, 5, 2, 2, 9], w = line.length, h = 3, H = new Float32Array(w * h), sea = new Uint8Array(w * h);
for (let y = 0; y < h; y++) line.forEach((v, x) => { H[y * w + x] = v; if (x === 0) sea[y * w + x] = 1; });

describe('where the rising sea gets to', () => {
  const R = reach(H, sea, w, h, 20);
  it('is over open ground at its own height, and over a hollow at the height of the ridge before it', () => { expect([...R.slice(w, 2 * w)]).toEqual([0, 1, 3, 5, 5, 5, 9]); });
  it('takes the lowest way in', () => { const G = H.slice(); G[3] = 2.5; /* a gap in the ridge */ expect(reach(G, sea, w, h, 20)[w + 4]).toBe(3); });
  it('comes in over an edge of the map with the sea beyond it, once it is as high as the ground there', () => { const e = new Uint8Array(w * h); e[w + 4] = 2; const E = reach(H, e, w, h, 20); expect(E[w + 4]).toBe(2); expect(E[w + 5]).toBe(2); expect(E[w + 2]).toBe(5); });
  it('never comes to ground above the highest level asked about, or anywhere without a sea', () => { expect(reach(H, sea, w, h, 8)[w + 6]).toBe(Infinity); expect(reach(H, new Uint8Array(w * h), w, h, 20).every((v) => v === Infinity)).toBe(true); });
  it('leaves a hollow dry until the ridge is passed, and marks no ground that is under the sea', () => {
    const cells = hollows(H, R, 20), m = new Uint8Array(w * h); expect(cells.length).toBe(6);
    expect(dry(m, H, R, cells, 4, w, h)).toBe(6); expect([...m.slice(w, 2 * w)]).toEqual([0, 0, 0, 255, 255, 255, 255]);
    expect(dry(m, H, R, cells, 1.5, w, h)).toBe(0); expect(dry(m, H, R, cells, 5, w, h)).toBe(0); expect(m.every((v) => v === 0)).toBe(true);
  });
});
describe('the look of the risen sea', () => {
  it('reads the one in the project, and refuses what is not one', () => {
    expect(parseFlood(saved)).toEqual(saved); expect(Object.keys(saved).length).toBe(Object.keys(RANGES).length + 2);
    expect(() => parseFlood({ ...saved, clear: 0 })).toThrow('clear'); expect(() => parseFlood({ ...saved, deep: 'blue' })).toThrow('deep'); expect(() => parseFlood(null)).toThrow();
  });
  it('takes the rise from the address', () => { expect(askedRise('')).toBe(null); expect(askedRise('?cars')).toBe(null); expect(askedRise('?sea')).toBe(65); expect(askedRise('?sea=20')).toBe(20); expect(askedRise('?sea=0')).toBe(0); expect(askedRise('?sea=900')).toBe(70); });
});
