import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { curves, type Calendar } from '../web/src/ui/calendar.ts';
import { BUSH, callRate, choir, closeness, draw, type Scene, type Songs } from '../web/src/live/birdsong.ts';

const NATURE = new URL('../shared/nature/', import.meta.url), songs = JSON.parse(readFileSync(new URL('birdsong/songs.json', NATURE), 'utf8')) as Songs;
const birds = (id: string) => curves(JSON.parse(readFileSync(new URL(`calendar/${id}.json`, NATURE), 'utf8')) as Calendar);
const street: Scene = { trees: 30, dist: 300, sun: 40, morning: true, rain: 0 }, wood = { ...street, trees: BUSH * 2 }, dark = { ...wood, sun: -30 };
const names = (id: string, week: number, s: Scene) => choir(birds(id), songs, week, s).map((v) => v.song.name);

describe('the recordings', () => {
  it('are credited, openly licensed and there, and no others are', () => {
    for (const [k, s] of Object.entries(songs)) { expect(s.by && !/reserved/.test(s.by), k).toBeTruthy(); expect(['CC0 1.0', 'CC BY 4.0', 'CC BY-SA 4.0'], k).toContain(s.licence); expect(s.observation, k).toBeGreaterThan(0); expect(existsSync(new URL('birdsong/clips/' + s.file, NATURE)), k).toBe(true); }
    expect(readdirSync(new URL('birdsong/clips/', NATURE)).sort()).toEqual(Object.values(songs).map((s) => s.file).sort());
  });
  it('are small', () => { for (const s of Object.values(songs)) { const n = statSync(new URL('birdsong/clips/' + s.file, NATURE)).size; expect(n, s.name).toBeGreaterThan(4e3); expect(n, s.name).toBeLessThan(90e3); } });
});

describe('who calls', () => {
  it('is nobody without trees, far away or, much, in rain', () => { expect(callRate({ ...street, trees: 0 })).toBe(0); expect(callRate({ ...street, dist: 1100 })).toBe(0); expect(closeness(220)).toBe(1); expect(callRate({ ...wood, rain: 1 })).toBeLessThan(callRate(wood) / 2); });
  it('is most at dawn in a wood and least at night', () => { const dawn = { ...wood, sun: 2 }; expect(callRate(dawn)).toBeGreaterThan(callRate(wood)); expect(callRate(wood)).toBeGreaterThan(callRate(street)); expect(callRate(dark)).toBeLessThan(callRate(wood) / 2); });
  it('keeps bush birds to the bush and owls to the night', () => {
    expect(names('sydney', 50, street)).not.toContain('Superb Lyrebird'); expect(names('sydney', 50, wood)).toContain('Superb Lyrebird');
    expect(names('sydney', 50, wood)).not.toContain('Powerful Owl'); expect(names('sydney', 50, dark)).toContain('Powerful Owl'); expect(names('sydney', 50, dark)).not.toContain('Noisy Miner');
  });
  it.each(['sydney', 'melbourne'])('has birds for every week, by day and by night, in %s', (id) => { const b = birds(id); for (let w = 0; w < 52; w++) { expect(choir(b, songs, w, street).length).toBeGreaterThan(20); expect(choir(b, songs, w, dark).length).toBeGreaterThan(2); } });
  it('has the koel in December and hardly in July', () => { const w = (week: number) => choir(birds('sydney'), songs, week, street).find((v) => v.song.name === 'Eastern Koel')?.w ?? 0; expect(w(50)).toBeGreaterThan(w(28) * 3); });
  it('draws by weight, and not the one just heard', () => { const l = choir(birds('sydney'), songs, 50, street), first = draw(l, 0)!; expect(first).toBe(l[0]); expect(draw(l, 0, [first.song.file])).toBe(l[1]); expect(draw(l, 1)).toBe(l.at(-1)); expect(draw([l[0]], 0.5, [l[0].song.file])).toBe(l[0]); expect(draw([], 0.5)).toBeNull(); });
});
