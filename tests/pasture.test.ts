import { describe, expect, it } from 'vitest';
import pasture, { months, rank, type Month } from '../server/src/adapters/env/pasture.ts';
import { Intelligence } from '../server/src/intel/engine.ts';
import { Store } from '../server/src/core/store.ts';
import { CITY } from '../shared/city.ts';

// AussieGRASS's file for Wyndham as it came on 30 December 2026: names, units, then a row a month
const HEAD = `Year Mth Day  yyyymmdd     Date Class     NPix      Rain        Tmax        Tmin        Evap        Growth      TSDM        Util        TotCover    Eaten       Domestic    Synpan     
~   ~   ~         ~          ~     ~       ~          mm          C           C           mm          kgha-1      kgha-1      %           %           kgha-1      kgha-1      mm         `;
const OCT = '2026 10 31  20261031  2026.8334  2919       22      126.1        21.2        10.6         4.3       993.4      1665.5         3.0        86.0        25.5        15.9         4.1';
const NOV = '2026 11 30  20261130  2026.9166  2919       22      110.6        21.0        11.2         4.4      1422.4      2204.5         2.9        88.4        24.7        15.4         4.6';
const year = (y: number, growth: number, month = 11): Month => ({ year: y, month, growth, standing: 1000, cover: 80 });
/** Novembers growing 1, 2, 3 ... kg from `from` to 2025. */
const steady = (from: number) => Array.from({ length: 2026 - from }, (_, i) => year(from + i, i + 1));

describe('AussieGRASS', () => {
  it('reads growth, standing grass and cover by column name', () => expect(months([HEAD, OCT, NOV, '\u001a'].join('\n'))).toEqual([
    { year: 2026, month: 10, growth: 993.4, standing: 1665.5, cover: 86 }, { year: 2026, month: 11, growth: 1422.4, standing: 2204.5, cover: 88.4 }]));
  it('leaves out a month still running and a broken row', () => expect(months([HEAD, OCT, NOV.replace('2026 11 30', '2026 11 12'), NOV.slice(0, 60)].join('\r\n')).map((m) => m.month)).toEqual([10]));
  it('refuses a file whose columns have changed, or a page in its place', () => { expect(() => months(HEAD.replace('Growth', 'Grown'))).toThrow(/Growth/); expect(() => months('<!DOCTYPE html><html></html>')).toThrow(/Year/); });
  it('ranks a month among the same months since 1957 only', () => {
    const r = rank([...Array.from({ length: 67 }, (_, i) => year(1890 + i, 5000)), ...steady(1957).flatMap((m) => [year(m.year, 9999, 10), m]), year(2026, 1422.4)])!;
    expect(r).toMatchObject({ growthKgHa: 1422, usualKgHa: 35, fromMost: 1, fromLeast: 70, years: 70, since: 1957 });
  });
  it('gives months that tie the better place at both ends', () => { const r = rank([...Array.from({ length: 40 }, (_, i) => year(1986 + i, 10)), year(2026, 10)])!; expect([r.fromLeast, r.fromMost]).toEqual([1, 1]); });
  it('does not rank among too few years', () => { expect(rank([...steady(2010), year(2026, 5)])).toBeNull(); expect(rank([])).toBeNull(); });

  const file = (last: string) => [HEAD, ...steady(1957).map((m) => `${m.year} 11 30 ${m.year}1130 0 1 22 1 1 1 1 ${m.growth} 100 1 80 1 1 1`), last].join('\n');
  const poll = async (text: (url: string) => string) => { const env: any[] = [], notes: any[] = []; await pasture.poll!({ text: async (u: string) => text(u), env: (...a: any[]) => env.push(a), note: (s?: string) => notes.push(s) } as any); return { env, notes }; };
  it('gives each of the city\'s regions, dated the end of the month', async () => {
    const { env: [[key, value, t, basis]], notes } = await poll(() => file(NOV));
    expect([key, basis, notes]).toEqual(['pasture', 'estimated', [undefined]]); expect(value.regions.map((r: any) => r.name)).toEqual(CITY.pasture!.map((p) => p.name));
    expect(new Date(t).toLocaleDateString('en-AU', { timeZone: CITY.timeZone })).toBe('30/11/2026');
  });
  it('fails when no region can be read', async () => { await expect(poll(() => { throw new Error('HTTP 404'); })).rejects.toThrow(/404/); });
  it.runIf((CITY.pasture?.length ?? 0) > 1)('keeps the regions it could read and notes the rest', async () => {
    const bad = CITY.pasture![0], { env, notes } = await poll((u) => { if (u.includes(bad.file)) throw new Error('HTTP 404'); return file(NOV); });
    expect(env[0][1].regions).toHaveLength(CITY.pasture!.length - 1); expect(notes[0]).toContain(bad.name);
  });
  it('watches regions inside the map', () => { const b = CITY.bounds; for (const p of CITY.pasture!) expect(p.lat > b.south && p.lat < b.north && p.lon > b.west && p.lon < b.east, p.name).toBe(true); });
});

describe('the pasture story', () => {
  const END = Date.parse('2026-11-30T12:59:00Z'), wyndham = { name: 'Wyndham', where: 'in Wyndham', lat: -37.88, lon: 144.66, year: 2026, month: 11, growthKgHa: 1422, standingKgHa: 2205, coverPct: 88, usualKgHa: 364, fromLeast: 67, fromMost: 4, years: 70, since: 1957 };
  const tell = (regions: object[], days = 30) => { const s = new Store(); s.setEnv({ key: 'pasture', value: { regions }, t: END, source: 'aussiegrass', basis: 'estimated' }); new Intelligence(s, null).tick(END + days * 864e5); return [...s.observations.values()]; };
  it('tells a remarkable month as a model\'s estimate', () => { const [o] = tell([wyndham]); expect(o.text).toBe('Grass in Wyndham grew an estimated 1,422 kg a hectare in November, against a usual 364: the fourth-most for any November since 1957, by the AussieGRASS model.'); expect(o).toMatchObject({ certainty: 'estimated', sources: ['aussiegrass'] }); });
  it('tells a poor month, and only the region furthest out', () => { const o = tell([wyndham, { ...wyndham, name: 'Melton', where: 'in Melton', growthKgHa: 12, fromLeast: 1, fromMost: 70 }]); expect(o).toHaveLength(1); expect(o[0].text).toMatch(/^Grass in Melton grew an estimated 12 kg .* the least for any November since 1957/); });
  it('says nothing of an ordinary month, a small difference or an old month', () => { expect(tell([{ ...wyndham, fromMost: 6 }])).toEqual([]); expect(tell([{ ...wyndham, growthKgHa: 420 }])).toEqual([]); expect(tell([wyndham], 50)).toEqual([]); });
});
