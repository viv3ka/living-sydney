// Benches, café tables and who sits at them (web/src/engine/seats.ts): the rule is a function of the place and the time alone.
import { describe, expect, it } from 'vitest';
import { KINDS, SEATS, TAKEN, TRADES, furniture, open, sitters, sitterGeometry, weatherShare, type Place, type When } from '../web/src/engine/seats.ts';

const MON = Date.UTC(2026, 10, 2), at = (hour: number, day = 0, weather = 1): When => ({ t: MON + hour * 36e5, hour, day, before: day === 2 ? 1 : 0, weather });
const places = (trade: (typeof TRADES)[number], hours: number[] | null = null, kind = 2, n = 1500): Place[] => Array.from({ length: n }, (_, i) => ({ id: Math.imul(i + 1, 2654435761), kind, trade: TRADES.indexOf(trade), hours, x: 0, y: 0, z: 0, turn: 0 }));
const share = (ps: Place[], w: When) => ps.filter((p) => sitters(p, w).some((s) => s.from <= 0)).length / ps.length;
const count = (ps: Place[], w: When) => ps.reduce((s, p) => s + sitters(p, w).length, 0);

describe('who sits where', () => {
  it('fills cafés by day and bars by night, and empties both before dawn', () => {
    const cafe = places('cafe'), bar = places('bar'), meal = places('meal');
    expect(share(cafe, at(12.5))).toBeGreaterThan(0.4); expect(share(cafe, at(21))).toBeLessThan(0.02);
    expect(share(bar, at(19.5))).toBeGreaterThan(0.5); expect(share(bar, at(10))).toBeLessThan(0.1);
    expect(share(meal, at(19))).toBeGreaterThan(share(meal, at(15.5)) * 2);
    for (const p of [cafe, bar, meal, places('public', null, 0)]) expect(share(p, at(4.5, 1))).toBeLessThan(0.08);
  });
  it('takes about the share the table gives, less the coming and going', () => { const got = share(places('cafe'), at(10.5)), want = TAKEN.cafe[0][10]; expect(got).toBeLessThan(want * 1.1); expect(got).toBeGreaterThan(want * 0.75); });
  it('leaves a closed venue empty, and keeps one open past midnight', () => {
    const h = [7, 15, -1, -1, 8, 26]; expect(open(h, 8, 0, 0)).toBe(true); expect(open(h, 15, 0, 0)).toBe(false); expect(open(h, 12, 1, 0)).toBe(false); expect(open(h, 1, 0, 2)).toBe(true); expect(open(h, 3, 0, 2)).toBe(false); expect(open(null, 3, 0, 0)).toBe(true);
    expect(count(places('cafe', h), at(15.2))).toBe(0); expect(count(places('cafe', h), at(12, 1))).toBe(0); expect(count(places('cafe', h), at(12))).toBeGreaterThan(300);
  });
  it('gives the same people at the same moment, and keeps them in their seats', () => {
    const ps = places('cafe', null, 2, 300), a = at(12), b = { ...a, t: a.t + 60e3, hour: a.hour + 1 / 60 }; expect(ps.map((p) => sitters(p, a))).toEqual(ps.map((p) => sitters(p, a)));
    let stayed = 0, all = 0; for (const p of ps) { const now = sitters(p, a), then = new Set(sitters(p, b).map((s) => `${s.seat}:${s.seed}`)); for (const s of now) { all++; if (then.has(`${s.seat}:${s.seed}`)) stayed++; else expect(s.to).toBeLessThan(61); } } expect(stayed / all).toBeGreaterThan(0.9);
  });
  it('never puts two in one seat, nor three abreast in the middle of two', () => {
    for (const k of KINDS.keys()) for (const p of places('bar', null, k, 600)) { const s = sitters(p, at(19)).map((q) => q.seat); expect(new Set(s).size).toBe(s.length); if (KINDS[k] !== 'drawn' && k !== 1 && k !== 2 && s.length === 2) expect(s).not.toContain(2); for (const q of s) expect(SEATS[k][q]).toBeDefined(); }
  });
  it('keeps people in when it rains, freezes or bakes', () => {
    expect(weatherShare({ tempC: 21 })).toBe(1); expect(weatherShare(null)).toBe(1); expect(weatherShare({ tempC: 18, precipMmH: 4 })).toBeCloseTo(0.1); expect(weatherShare({ tempC: 18, wx: 'rain' })).toBeLessThan(0.6); expect(weatherShare({ tempC: 3 })).toBeLessThan(0.3); expect(weatherShare({ tempC: 41 })).toBeCloseTo(0.4);
    const bar = places('bar'); expect(count(bar, at(19, 0, 0.1))).toBeLessThan(count(bar, at(19)) * 0.2);
  });
  it('draws furniture and sitters that stand on the ground', () => { for (const g of [0, 1, 2, 4, 5, 6].map(furniture).concat(sitterGeometry())) { g.computeBoundingBox(); expect(g.boundingBox!.min.y).toBeGreaterThanOrEqual(-1e-6); expect(g.boundingBox!.min.y).toBeLessThan(0.05); expect(g.boundingBox!.max.y).toBeLessThan(1.4); } });
});
