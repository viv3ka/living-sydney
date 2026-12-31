import { describe, expect, it, vi } from 'vitest';
import { readView, spent, viewUrl, type View } from '../web/src/ui/share.ts';
import { Clock } from '../web/src/ui/clock.ts';

const cam = { x: 157.26, z: -754.1, dist: 4300, az: -60, tilt: 24.5 }, back = (v: Partial<View>) => { const u = new URL(viewUrl('https://city.test/living/sydney/', { cam, ...v })); return { u, v: readView(u.search)! }; };

describe('a shared view', () => {
  it('keeps the page’s path, and its camera where the page has always read it', () => { const { u } = back({}); expect(u.pathname).toBe('/living/sydney/'); expect(u.hash).toBe('#157.3,-754.1,4300,300,24.5'); expect(u.hash).toMatch(/^#([-\d.]+),([-\d.]+),([\d.]+),([-\d.]+),([\d.]+)/); });
  it('says nothing of the time, or the weather, in real time', () => { const { u, v } = back({ wx: { cloud: 1, wx: 'rain' } }); expect(u.search).toBe('?share=1'); expect(v.light).toBeUndefined(); expect(v.at).toBeUndefined(); expect(v.wx).toBeUndefined(); });
  it('carries another moment to the second, with the weather it had', () => { const light = Date.UTC(2026, 5, 3, 7, 12, 40), { v } = back({ light, wx: { wx: 'rain', cloud: 0.92, precipMmH: 3.25, tempC: -2, station: 'YSSY' } as any }); expect(v.light).toBe(light); expect(v.wx).toEqual({ wx: 'rain', cloud: 0.92, precipMmH: 3.25, tempC: -2 }); });
  it('carries a playback: when, how fast, and whether stopped', () => { const at = Date.UTC(2026, 11, 31, 13, 0, 0); expect(back({ at, speed: 60, paused: true }).v).toMatchObject({ at, speed: 60, paused: true }); });
  it('carries every setting', () => { const s = { preview: 'fog', fireworks: true, sea: 20, look: { clear: 80, deep: '#0d3b4c' }, layers: { bus: false, radar: true }, flags: ['underground', 'nonames'] } as const; expect(back(s as any).v).toMatchObject(s); });
  it('passes over what makes no sense', () => { const v = readView('?share=1&light=yesterday&at=20269999T000000Z&preview=lava&sea=900&look=clear:x,evil:1,deep:zzz&layers=&view=root&wx=cloud:9')!; expect(v).toMatchObject({ light: undefined, at: undefined, sea: undefined, flags: [], layers: {}, fireworks: false }); expect(v.preview).toBeUndefined(); expect(v.look).toBeUndefined(); expect(v.wx).toBeUndefined(); });
  it('is only a link that says it is', () => { expect(readView('?sea=20')).toBeNull(); expect(readView('')).toBeNull(); });
  it('leaves the address to the page once followed', () => { expect(spent('?share=1&light=20260101T000000Z&sea=20&view=plain')).toBe('?sea=20'); expect(spent('?share=1')).toBe(''); });
});

describe('the clock on a shared moment', () => {
  vi.stubGlobal('fetch', () => Promise.reject(new Error('offline'))); const clock = () => new Clock({ now: () => Date.UTC(2027, 0, 1), get: () => ({ cloud: 0.1 }) } as any, {} as any, {} as any), t = Date.UTC(2026, 5, 3, 7, 12);
  it('lights the city by that very moment and not today’s', () => { const c = clock(); c.lightOf(t, { cloud: 0.9 }); expect(c.lightTime()).toBe(t); expect(c.sharedWx).toEqual({ cloud: 0.9 }); expect(c.isLive).toBe(true); });
  it('goes back to the real light and weather', () => { const c = clock(); c.lightOf(t, { cloud: 0.9 }); c.setLight(null); expect(c.lightTime()).toBe(c.now()); expect(c.sharedWx).toBeNull(); });
  it('keeps the light when fireworks stop', () => { const c = clock(); c.lightOf(t, null); c.setFireworks(true, true); c.setFireworks(false, true); expect(c.lightTime()).toBe(t); });
  it('gives fireworks midnight, whatever moment was shared', () => { const c = clock(); c.lightOf(t, null); c.setFireworks(true, false); expect(c.lightHour()).toBe(0); expect(c.lightTime()).not.toBe(t); });
});
