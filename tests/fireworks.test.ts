import { readFileSync, readdirSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import type { City } from '../shared/city.ts';
import { SHELLS, SWELL, Show, busy, comets, curtain, fountains, gap, sign, type Site } from '../web/src/engine/fireworks.ts';
import { along, lamps, type Bridge } from '../web/src/engine/span.ts';
import { Clock } from '../web/src/ui/clock.ts';

const seeded = (n = 7) => () => (n = (n * 16807) % 2147483647) / 2147483647;
const sites: Site[] = [{ x: 0, y: 134, z: 0 }, { x: 900, y: 0, z: 0 }];
const run = (s: Show, seconds: number, each?: () => void) => { for (let t = 0; t < seconds; t += 1 / 60) { s.step(1 / 60); each?.(); } };

describe('the fireworks', () => {
  it('send nothing up until they are started', () => { const s = new Show(sites, seeded()); run(s, 5); expect(s.alive).toBe(false); });
  it('open at once, and keep the sky busy without filling it', () => {
    const s = new Show(sites, seeded()); s.start(); s.step(1 / 60); expect(s.air.filter(Boolean)).toHaveLength(1);
    let most = 0; run(s, SWELL * 3, () => { most = Math.max(most, s.air.filter(Boolean).length); }); expect(most).toBeGreaterThan(8); expect(most).toBeLessThan(SHELLS);
  });
  it('burn out once stopped', () => { const s = new Show(sites, seeded()); s.start(); run(s, 20); s.on = false; const n = s.air.filter(Boolean).length; s.step(0.01); expect(s.air.filter(Boolean).length).toBeLessThanOrEqual(n); expect(s.alive).toBe(true); run(s, 9); expect(s.alive).toBe(false); });
  it('burst above where they went up from, near it, and never below the ground', () => {
    const s = new Show(sites, seeded()); s.start(); run(s, 40, () => { for (const a of s.air) if (a) { const from = sites.find((p) => Math.abs(p.x - a.x) <= 45 && Math.abs(p.z - a.z) <= 45)!; expect(from).toBeDefined(); expect(a.y - from.y).toBeGreaterThanOrEqual(130); } });
  });
  it('build to a crowd and then draw breath', () => { expect(busy(SWELL * 0.85)).toBeGreaterThan(busy(SWELL * 0.3)); expect(busy(SWELL * 0.95)).toBe(0); expect(gap(SWELL * 0.89, 0)).toBeGreaterThan(0); });
  it('go up inside the bounds of every city that has them', () => {
    const dir = new URL('../shared/cities/', import.meta.url); for (const f of readdirSync(dir).filter((x) => x.endsWith('.json'))) { const c = JSON.parse(readFileSync(new URL(f, dir), 'utf8')) as City, b = c.bounds; for (const p of [...(c.fireworks?.sites ?? []), ...(c.fireworks?.bridge ? [c.fireworks.bridge] : [])]) expect(p.lat > b.south && p.lat < b.north && p.lon > b.west && p.lon < b.east, f).toBe(true); }
  });
});

describe('the bridge', () => {
  const b: Bridge = { lat: -33.852274, lon: 151.21067, bearing: 27.6, span: 503, crown: 134, fall: 75.8, under: 115.7, deck: 53, gap: 30, width: 49, pylons: { from: 282, top: 89, gap: 40.7 } };
  it('hangs the sign clear of the deck and of the arch over it', () => { const S = sign(b), y = S.map((p) => p[1]); expect(Math.min(...y)).toBeGreaterThan(b.deck + 3); expect(Math.max(...y)).toBeLessThan(b.under - 3); });
  it('hangs the sign upright, its arms in the lower half', () => { const S = sign(b), mid = (b.deck + b.under) / 2, inner = S.filter((p) => { const [x, , z] = along(b, 0, b.gap / 2 + 3, 0), u = Math.hypot(p[0] - x, p[2] - z); return u > 2 && Math.hypot(u, p[1] - mid) < 25; }); expect(inner.length).toBeGreaterThan(20); expect(inner.every((p) => p[1] < mid)).toBe(true); });
  it('stands lamps along both edges of the deck, at every panel of the arch', () => { const L = lamps(b); expect(L).toHaveLength(58); expect(L.every((p) => p[1] === b.deck + 1)).toBe(true); expect(Math.hypot(L[0][0] - L[56][0], L[0][2] - L[56][2])).toBeCloseTo(b.span, 0); });
  it('pours the curtain off both edges of the deck, from end to end', () => {
    const D = curtain(b), [mx, , mz] = along(b, 0, 0, 0), a = (b.bearing * Math.PI) / 180, s = D.map((p) => (p[0] - mx) * Math.sin(a) - (p[2] - mz) * Math.cos(a)), t = D.map((p) => (p[0] - mx) * Math.cos(a) + (p[2] - mz) * Math.sin(a));
    expect(Math.max(...s)).toBeGreaterThan(b.span / 2 - 12); expect(Math.min(...s)).toBeLessThan(12 - b.span / 2); expect(t.every((x, i) => (i % 2 ? x : -x) > b.width / 2)).toBe(true); expect(D.every((p) => p[1] < b.deck)).toBe(true);
  });
  it('sends comets off the arch and off all four pylons', () => { const C = comets(b); expect(C.filter((c) => c[3] === 2 && c[1] === 90)).toHaveLength(6); expect(C.filter((c) => c[3] === -2 && c[1] === 90)).toHaveLength(6); expect(C.filter((c) => Math.abs(c[3]) <= 1).every((c) => c[1] > 80 && c[1] <= b.crown + 1)).toBe(true); });
  it('stands the fountains on the top chord, highest at the crown', () => { const F = fountains(b), top = Math.max(...F.map((f) => f[1])); expect(top).toBeCloseTo(b.crown + 1); expect(F.filter((f) => f[3] === 0).every((f) => f[1] === top)).toBe(true); expect(Math.min(...F.map((f) => f[1]))).toBeGreaterThan(b.deck); });
});

describe('the light the fireworks need', () => {
  vi.stubGlobal('fetch', () => Promise.reject(new Error('offline'))); const clock = () => new Clock({ now: () => Date.now() } as any, {} as any, {} as any);
  it('is midnight by day, and the real light again after', () => { const c = clock(); c.setFireworks(true, false); expect(c.lightOffset).toBe(0); c.setFireworks(false, true); expect(c.lightOffset).toBeNull(); });
  it('is left alone by night', () => { const c = clock(); c.setFireworks(true, true); expect(c.lightOffset).toBeNull(); });
  it('stays where the viewer has put it since', () => { const c = clock(); c.setFireworks(true, false); c.setLight(21); c.setFireworks(false, true); expect(c.lightOffset).toBe(21); });
});
