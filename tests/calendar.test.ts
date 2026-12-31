import { describe, expect, it } from 'vitest';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { WEEKS, curves, usual, weekAt, weekWords, type Calendar } from '../web/src/ui/calendar.ts';

const DIR = new URL('../shared/nature/calendar/', import.meta.url), CITIES = readdirSync(new URL('../shared/cities/', import.meta.url)).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5));
const read = (id: string) => JSON.parse(readFileSync(new URL(id + '.json', DIR), 'utf8')) as Calendar;
const at = (iso: string) => weekAt(Date.parse(iso), 'Australia/Sydney');

describe('the weeks of the year', () => {
  it('counts from 1 January in the city\'s own time', () => { expect(at('2026-12-31T13:30:00Z')).toBe(0); expect(at('2026-12-31T12:30:00Z')).toBe(51); expect(at('2026-01-07T12:00:00+11:00')).toBe(0); expect(at('2026-01-08T00:30:00+11:00')).toBe(1); });
  it('keeps the last days of a leap year in the last week', () => expect(at('2028-12-31T12:00:00+11:00')).toBe(51));
  it('names a week by its days', () => { expect(weekWords(50, 2026, 'en-AU')).toBe('17–23 December'); expect(weekWords(51, 2026, 'en-AU')).toBe('24–31 December'); expect(weekWords(4, 2026, 'en-AU')).toBe('29 January – 4 February'); });
});

describe('what is usual', () => {
  const flat = Array(WEEKS).fill(100), spring = flat.map((_, w) => (w >= 40 && w < 44 ? 300 : 0)), rare = flat.map((_, w) => (w === 41 ? 9 : 0));
  // twice the birdwatching in week 10, and every resident counted twice as often for it
  const busy = flat.map((n, w) => (w === 10 ? 2 * n : n));
  const c: Calendar = { city: 'x', years: [2006, 2025], records: 0, effort: flat.map((_, w) => 9000 * (w === 10 ? 2 : 1)), species: [{ name: 'Resident', species: 'a', weeks: busy }, { name: 'Visitor', species: 'b', weeks: spring }, { name: 'Straggler', species: 'c', weeks: rare }] };
  const birds = curves(c);
  it('is not fooled by a busy week of birdwatching', () => { for (const v of birds[0].curve) expect(v).toBeCloseTo(1, 1); });
  it('puts a visitor in season in its weeks and away in the others', () => { expect(usual(birds, 41).season.map((b) => b.name)).toEqual(['Visitor']); expect(usual(birds, 10).away.map((b) => b.name)).toContain('Visitor'); });
  it('leaves out a rise made of a few records', () => expect(usual(birds, 41).season.map((b) => b.name)).not.toContain('Straggler'));
});

describe.each(CITIES)('%s\'s bird calendar', (id) => {
  it('is there', () => expect(existsSync(new URL(id + '.json', DIR))).toBe(true));
  const c = read(id), birds = curves(c), koel = birds.find((b) => b.species === 'Eudynamys orientalis')!;
  it('holds 52 weeks of each bird, each within the week\'s effort', () => { expect(c.city).toBe(id); expect(c.effort).toHaveLength(WEEKS); expect(c.records).toBe(c.effort.reduce((s, x) => s + x, 0)); expect(c.species.length).toBeGreaterThan(150); expect(c.species.filter((s) => s.weeks.length !== WEEKS || !s.name || s.weeks.some((n, w) => n > c.effort[w])).map((s) => s.name)).toEqual([]); expect(new Set(c.species.map((s) => s.species)).size).toBe(c.species.length); });
  it('brings the koel in spring and has it away in July', () => { expect(koel.curve[44]).toBeGreaterThan(1.5); expect(koel.curve[28]).toBeLessThan(0.25); });
  it('has something in season every week of the year', () => { for (let w = 0; w < WEEKS; w++) { const u = usual(birds, w); expect(u.season.length, `week ${w}`).toBeGreaterThan(2); expect(u.common).toHaveLength(6); } });
});
