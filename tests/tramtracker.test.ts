import { beforeEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { CITY } from '../shared/city.ts';
import { distM } from '../server/src/core/adapter.ts';
import { alongChain, chainOf, msDate, onChain, placeStops, placeTrams, rowsOf, stopsToAsk, type Chain, type Row } from '../server/src/adapters/transit/_tramtracker.ts';
import { ID, Round, tramEntity } from '../server/src/adapters/transit/tramtracker.ts';
import { hearTrams, onTrams, reportedTrams, TRAM_STAYS } from '../server/src/adapters/transit/_ptv.ts';

// A made-up reply in the shape of the site's, its stops for three routes, and the timetable's tram stops.
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));
const places = (fx('ptv-gtfs.3-tram.places.json') as [string, number, number][]).map(([name, lat, lon]) => ({ name, lat, lon }));
const lists = fx('tramtracker.stops.json') as Record<string, [number, string][]>;
const used = new Map<number, number>(); for (const l of Object.values(lists)) for (const [no] of l) used.set(no, (used.get(no) ?? 0) + 1);
const chain = (k: string, to: string): Chain => ({ route: parseInt(k), up: k.endsWith('true'), to, stops: placeStops(lists[k].map(([no, name]) => ({ no, name })), places, (no) => used.get(no)!), line: { key: String(parseInt(k)), name: 'Route ' + parseInt(k), color: '#00AB8E', textColor: '#FFFFFF' } });
const r1 = chain('1-true', 'South Melbourne Beach'), r72 = chain('72-true', 'Camberwell'), r5 = chain('5-true', 'Malvern');
const VIC = CITY.id === 'melbourne', MIN = 60e3, NOW = Date.parse('2026-12-31T12:48:00+11:00');

describe('tramTRACKER stops', () => {
  it('finds every stop of a route in the timetable, in order', () => {
    expect(r1.stops).toHaveLength(lists['1-true'].length);
    for (let i = 1; i < r1.stops.length; i++) { const d = r1.stops[i].s - r1.stops[i - 1].s; expect(d).toBeGreaterThan(50); expect(d).toBeLessThan(700); }
    const uni = r1.stops.find((s) => s.no === 3001)!; expect(distM(uni.lat, uni.lon, -37.799, 144.9642)).toBeLessThan(60);
  });
  it('leaves out the stops of a diversion listed in among the usual ones', () => {
    const no = new Set(r72.stops.map((s) => s.no)); for (const usual of [3001, 3003, 3007, 3008]) expect(no.has(usual)).toBe(true);
    for (const diverted of [2227, 2228, 2229, 2230]) expect(no.has(diverted)).toBe(false);
  });
  it('goes along a route and back to the same place', () => {
    for (const s of [0, 1234, 6000]) { const p = alongChain(r1, s), q = onChain(r1, p.lat, p.lon); expect(q.off).toBeLessThan(1); expect(q.s).toBeCloseTo(s, -1); }
  });
  it('asks each route at a stop in every stretch, and at one near its end', () => {
    const ask = new Set(stopsToAsk([r1, r5, r72])); expect(ask.size).toBeLessThan(15);
    for (const c of [r1, r5, r72]) { const at = c.stops.filter((s) => ask.has(s.no)).map((s) => s.s), len = c.stops.at(-1)!.s; expect(len - at.at(-1)!).toBeLessThanOrEqual(900); let was = 0; for (const s of at) { expect(s - was).toBeLessThan(9500); was = s; } }
  });
});

describe('tramTRACKER trams', () => {
  const row = (o: Partial<Row>): Row => ({ car: 5021, stop: r5.stops[20].no, route: 5, board: '5', to: 'Malvern', eta: NOW + 10 * MIN, got: NOW, ...o });
  it('reads a date as the milliseconds it gives, whatever offset follows', () => expect(new Date(msDate('/Date(1798681908000+1100)/')!).toISOString()).toBe('2026-12-31T01:51:48.000Z'));
  it('places a tram without a place as far short of its stop as the time left', () => {
    const [t] = placeTrams([row({})], [r5], NOW); expect(t.estimated).toBe(true); expect(r5.stops[20].s - t.s!).toBeCloseTo(600 * 4.4, 0);
    expect(t.t).toBe(NOW); // the reply's time, not the arrival's
    const [u] = placeTrams([row({})], [r5], NOW + MIN); expect(u.s! - t.s!).toBeCloseTo(60 * 4.4, 0); expect(u.t).toBe(NOW);
  });
  it('goes by the next stop of several, and by the newest place', () => {
    const [t] = placeTrams([row({}), row({ stop: r5.stops[12].no, eta: NOW + MIN })], [r5], NOW); expect(r5.stops[12].s - t.s!).toBeCloseTo(264, 0);
    const at = alongChain(r5, 3000), [seen] = placeTrams([row({ lat: -37.8, lon: 144.96, at: NOW - 3 * MIN }), row({ lat: at.lat, lon: at.lon, at: NOW - 10e3 })], [r5], NOW);
    expect(seen).toMatchObject({ estimated: false, lat: at.lat, lon: at.lon, t: NOW - 10e3 });
  });
  it('stands a tram about to leave at its terminus, and leaves out one that leaves later', () => {
    const near = { stop: r5.stops[1].no, eta: NOW + 4 * MIN }; expect(placeTrams([row(near)], [r5], NOW)[0].s).toBe(0);
    expect(placeTrams([row({ ...near, eta: NOW + 15 * MIN })], [r5], NOW)).toEqual([]);
    expect(placeTrams([row(near)], [{ ...r5, cut: true }], NOW)).toEqual([]);
  });
  it('does not run a tram backwards when its arrival slips', () => {
    const was = new Map(), [a] = placeTrams([row({})], [r5], NOW, was), [b] = placeTrams([row({ eta: NOW + 11 * MIN })], [r5], NOW, was); expect(b.s).toBe(a.s);
  });
  it('drops what it heard more than five minutes ago', () => expect(placeTrams([row({})], [r5], NOW + 5 * MIN + 1)).toEqual([]));
  it('takes the direction that goes where the tram does', () => {
    const back = { ...r5, up: false, to: 'Melbourne University', stops: [...r5.stops].reverse().map((s) => ({ ...s, s: r5.stops.at(-1)!.s - s.s })) };
    expect(chainOf([back, r5], row({}))!.chain).toBe(r5); expect(chainOf([r5, back], row({ to: 'Melbourne University' }))!.chain).toBe(back);
  });
  it('gives no crowding, and ids of its own', () => {
    const e = tramEntity(placeTrams([row({ cls: 'D2' })], [r5], NOW)[0]);
    expect(e).toMatchObject({ id: ID + ':5021', source: ID, kind: 'tram', basis: 'estimated', label: '5', expires: NOW + 5 * MIN, props: { route: '5', vehicle: '5021', fleet: 'D2 class', to: 'Malvern' } }); expect(e.props.occupancy).toBeUndefined();
  });
  it.runIf(VIC)('reads a reply: a tram with a place, one at 0, 0, and a timetabled one nothing has been heard of', () => {
    const rows = rowsOf(fx('tramtracker.next-3001.json').responseObject, 3001, NOW); expect(rows.map((r) => r.car)).toEqual([9001, 9002]);
    expect(rows[0]).toMatchObject({ lat: -37.7952, lon: 144.9679, at: Date.parse('2026-12-31T12:47:44+11:00'), eta: 1798681908000 }); expect(rows[1].lat).toBeUndefined();
  });
});

describe('tramTRACKER beside Transport Victoria’s feed', () => {
  const round = () => { const r = new Round(); r.hear(1, [3020, 5021].map((car) => ({ car, stop: r5.stops[20].no, route: 5, board: '5', to: 'Malvern', eta: NOW + 10 * MIN, got: NOW }))); return r; };
  beforeEach(() => { vi.restoreAllMocks(); });
  it('shows a tram once: the feed’s, while the feed has it', () => {
    hearTrams(['3020'], NOW); expect(round().trams([r5], NOW, reportedTrams(NOW)).map((e) => e.id)).toEqual([ID + ':5021']);
    hearTrams([], NOW); expect(round().trams([r5], NOW, reportedTrams(NOW))).toHaveLength(2);
  });
  it('takes over all of them once the feed’s have left the map', () => { hearTrams(['3020'], NOW); expect(reportedTrams(NOW + TRAM_STAYS - 1).size).toBe(1); expect(reportedTrams(NOW + TRAM_STAYS).size).toBe(0); });
  it('hears at once of a new list', () => { const f = vi.fn(); onTrams(f); hearTrams(['1']); expect(f).toHaveBeenCalledOnce(); });
  it('goes round every stop, and asks little while no tram runs', () => {
    const r = new Round(), stops = Array.from({ length: 120 }, (_, i) => i), seen = new Set<number>();
    for (let i = 0; i < 6; i++) { const t = r.turn(stops); expect(t).toHaveLength(20); for (const s of t) { seen.add(s); r.hear(s, []); } }
    expect(seen.size).toBe(120); expect(r.turn(stops)).toHaveLength(2);
  });
});
