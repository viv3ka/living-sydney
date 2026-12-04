import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { carrierFlight, CARRIERS, withhold, type Ac } from '../server/src/adapters/air/_privacy.ts';
import { gaugeTimes, tideAt } from '../server/src/adapters/env/marine.ts';
import { airSite, airWarning, reason, unit, waterSite } from '../server/src/adapters/env/epa-vic.ts';
import { ROOT } from '../server/src/core/load.ts';
import { CITY, type City } from '../shared/city.ts';

const city = (id: string) => JSON.parse(readFileSync(`${ROOT}shared/cities/${id}.json`, 'utf8')) as City;
const fixture = (f: string) => readFileSync(`${ROOT}tests/fixtures/melbourne/${f}`, 'utf8');
const MEL = city('melbourne'), SYD = city('sydney');

/** Aircraft seen over Victoria and New South Wales on 4 December 2026 (adsb.fi and adsb.lol), trimmed to the fields the rules read. */
const SEEN: [string, Partial<Ac>][] = [
  ['Ambulance Victoria helicopter', { flight: 'HM2', r: 'VH-YXK', t: 'A139', ownOp: 'BABCOCK MISSION CRITICAL SERVICES AUSTRALASIA PTY LTD' }],
  ['Ambulance Victoria helicopter', { flight: 'HM4', r: 'VH-YXG', t: 'A139', ownOp: 'BABCOCK MISSION CRITICAL SERVICES AUSTRALASIA PTY LTD' }],
  ['Victoria Police King Air', { flight: 'POL35', r: 'VH-PVE', t: 'B350', ownOp: 'SKYTRADERS PTY LTD/Victoria Police' }],
  ['Royal Flying Doctor Service', { flight: 'FD423', r: 'VH-FDD', t: 'B350', ownOp: 'ROYAL FLYING DOCTOR SERVICE OF AUSTRALIA (QUEENSLAND SECTION) LI' }],
  ['Royal Flying Doctor Service', { flight: 'FD626J', r: 'VH-NWO', t: 'PC24', ownOp: 'ROYAL FLYING DOCTOR SERVICE OF AUSTRALIA (WESTERN OPERATIONS)' }],
  ['LifeFlight rescue helicopter', { flight: 'RSCU588', r: 'VH-LF5', t: 'A139', ownOp: 'LIFEFLIGHT AUSTRALIA LIMITED' }],
  ['RAAF tanker', { flight: 'DRGN20', r: 'A39-001', t: 'A332' }],
  ['RAAF tanker, no callsign', { flight: '@@@@@@@@', r: 'A39-003', t: 'A332' }],
  ['RAAF Hercules', { flight: 'TROJ11', r: 'A97-450', t: 'C30J' }],
  ['RAAF trainer', { flight: 'VODO', r: 'A54-008', t: 'PC21' }],
];

describe('aircraft privacy in Australia', () => {
  for (const [what, a] of SEEN) {
    it(`withholds the ${what} (${a.flight}) with its owner on record, and without it`, () => {
      expect(withhold({ hex: '7c0000', ...a }), 'adsb.fi').toBeTruthy();
      const { ownOp, ...bare } = a; // adsb.lol: no owner, no privacy flags
      expect(withhold({ hex: '7c0000', ...bare }), 'adsb.lol').toBeTruthy();
    });
  }
  it('withholds the police Air Wing by registration, whatever its callsign', () => { for (const r of ['VH-PVE', 'VH-PVO', 'VH-PVQ', 'VH-PVR']) expect(withhold({ hex: '7c0000', r, flight: r.slice(3), t: 'A139' }), r).toBe('government'); });
  it('withholds the callsigns Sydney’s carrier list keeps out', () => { for (const c of ['AM262', 'POL30', 'RSCU201', 'ASY442', 'FD286', 'PFY7410']) expect(withhold({ hex: '7c0000', flight: c.padEnd(8), t: 'B350' }), c).toBeTruthy(); });
  it('still shows a flying school’s trainer whose registration starts like the police’s', () => expect(withhold({ hex: '7c0000', flight: 'PVF', r: 'VH-PVF', t: 'DA40', ownOp: 'LEARN TO FLY AUSTRALIA OPERATIONS PTY LTD' })).toBeUndefined());
  it('withholds no airline flight of either city', () => {
    for (const c of new Set([...(MEL.carriers ?? []), ...(SYD.carriers ?? [])])) expect(withhold({ hex: '7c0000', flight: `${c}123 `, t: 'A320' }), c).toBeUndefined();
  });
  it.runIf(CITY.id === 'melbourne')('shows the airlines that fly through Melbourne, and only listed ones', () => {
    expect(CARRIERS.size).toBe(68);
    for (const c of ['QFA691', 'JST442', 'VOZ863', 'QLK475D', 'ETD91N', 'TFX801', 'SIA237']) expect(carrierFlight({ hex: '7c0000', flight: c }), c).toBe(true);
    for (const c of ['HM2', 'POL35', 'TFR16', 'PFY7410', 'FD423', 'VODO', 'PVF']) expect(carrierFlight({ hex: '7c0000', flight: c }), c).toBe(false);
  });
});

describe('the tide from the marine model', () => {
  const T = [0, 1, 2, 3].map((h) => h * 3600e3), L = [0, 1, 0, -1];
  it('shifts every hour alike when highs and lows lag alike', () => expect(gaugeTimes(T, L, 36 * 60e3, 36 * 60e3)).toEqual(T.map((t) => t + 36 * 60e3)));
  it('moves highs and lows by their own lags and the hours between them in proportion', () => {
    const g = gaugeTimes([0, 1, 2, 3, 4, 5].map((h) => h * 3600e3), [0, 1, 0, -1, 0, 1], 100, 300);
    expect(g[1]).toBe(3600e3 + 100); expect(g[3]).toBe(3 * 3600e3 + 300); expect(g[2]).toBe(2 * 3600e3 + 200);
  });
  // Open-Meteo at the Heads on 4 December 2026, against the Bureau of Meteorology's predictions for Williamstown (AEDT, UTC+11)
  const BOM = [['L', '2026-12-04T06:47Z', 0.33], ['H', '2026-12-04T12:54Z', 0.81], ['L', '2026-12-04T18:25Z', 0.47], ['H', '2026-12-05T00:37Z', 0.90]] as const;
  it('times Williamstown’s turns within half an hour and keeps their heights in step', () => {
    expect(fixture('bom-tide-predictions-williamstown.table.html')).toMatch(/5:47 pm[\s\S]*0\.33 m[\s\S]*11:54 pm[\s\S]*0\.81 m/);
    const { turns } = tideAt(JSON.parse(fixture('sea-state.open-meteo-heads.json')).hourly, MEL.harbour!, Date.parse('2026-12-04T08:00Z'));
    expect(turns.map((x) => x.type)).toEqual(BOM.map((b) => b[0]));
    const off = turns.map((x, i) => BOM[i][2] - x.m), mean = off.reduce((a, b) => a + b) / off.length;
    turns.forEach((x, i) => { expect(Math.abs(x.t - Date.parse(BOM[i][1])) / 60e3, BOM[i][1]).toBeLessThan(30); expect(Math.abs(off[i] - mean)).toBeLessThan(0.1); });
  });
  it('leaves Sydney’s tide as it was: one lag, full range', () => {
    const h = { time: Array.from({ length: 30 }, (_, k) => new Date(Date.UTC(2026, 11, 4, k)).toISOString().slice(0, 16)), sea_level_height_msl: Array.from({ length: 30 }, (_, k) => Math.round(Math.sin(k / 2) * 100) / 100) };
    const now = Date.UTC(2026, 11, 4, 12), lag = SYD.harbour!.tideLagMin! * 60e3, raw = tideAt(h, { ...SYD.harbour!, tideLagMin: 0 }, now), r = tideAt(h, SYD.harbour!, now);
    expect(SYD.harbour).not.toHaveProperty('tideAt'); expect(SYD.harbour).not.toHaveProperty('tideRange'); expect(SYD.harbour).not.toHaveProperty('tideLagLowMin');
    expect(raw.turns.length).toBeGreaterThan(3); expect(r.turns).toEqual(raw.turns.map((x) => ({ ...x, t: x.t + lag })));
  });
});

describe('EPA Victoria', () => {
  const B = MEL.bounds, inMel = (lat: number, lon: number) => lat > B.south && lat < B.north && lon > B.west && lon < B.east;
  const air = JSON.parse(fixture('epa-vic-airwatch-website.json')), water = JSON.parse(fixture('epa-vic-beach-report.json')), at = Date.parse('2026-12-04T05:15Z');
  it('decodes the units EPA writes as HTML', () => { expect(unit('&micro;g/m&sup3;')).toBe('µg/m³'); expect(unit('ppb')).toBe('ppb'); });
  it('reads a monitoring station’s past hour, with EPA’s category', () => {
    const e = airSite(air.find((s: any) => s.siteName === 'Footscray'), at, inMel)!;
    expect(e.label).toBe('Air monitoring station, Footscray'); expect(e.basis).toBe('observed'); expect(e.t).toBe(Date.parse('2026-12-04T04:00:00Z'));
    expect(e.props.status).toBe('Fair, by PM10 (EPA Victoria)');
    expect(e.props.readings).toContainEqual({ name: 'PM10', value: 41.3, unit: 'µg/m³' });
    expect(e.props.readings).toContainEqual({ name: 'PM2.5, 24 hours', value: 5.5, unit: 'µg/m³' });
    expect((e.props.readings as { name: string }[]).some((r) => /8 hours|CO\|/.test(r.name))).toBe(false);
  });
  it('names a low-cost sensor as one', () => expect(airSite(air.find((s: any) => s.siteType === 'Sensor'), at, inMel)!.label).toBe('Air quality sensor, Sunbury'));
  it('drops a site three hours quiet, or off the map', () => {
    expect(airSite(air[0], at + 4 * 3600e3, inMel)).toBeNull();
    expect(airSite({ ...air[0], lat: -36.36, lng: 146.31 }, at, inMel)).toBeNull();
  });
  it('tells the feed only of air worse than fair', () => {
    const shown = air.map((s: any) => airSite(s, at, inMel)).filter(Boolean);
    expect(airWarning(air, shown)).toBeNull();
    const bad = air.map((s: any) => (s.siteName === 'Footscray' ? { ...s, healthAdvice: 'Poor' } : s)), w = airWarning(bad, shown)!;
    expect(w.title).toBe('Air quality poor at Footscray'); expect(w.severity).toBe(1); expect(w.place).toBe('Footscray');
  });
  it('gives a beach EPA’s forecast in its own words, without the paragraph that follows every one', () => {
    const e = waterSite(water.find((s: any) => s.siteName === 'Port Melbourne'), at, inMel)!;
    expect(e.label).toBe('Beach water quality, Port Melbourne'); expect(e.basis).toBe('estimated');
    expect(e.props.status).toBe('Fair for swimming (EPA Victoria’s forecast)'); expect(e.props.reason).toBe('Recent or forecast rain. Stormwater pollution possible.');
    expect(reason('Based on historical data. Our forecasts inform the community…')).toBe('Based on historical data.');
  });
  it('shows the Yarra at Kew, not Launching Place beyond the map, and nothing a day and a half old', () => {
    expect(waterSite(water.find((s: any) => s.siteName === 'Kew'), at, inMel)!.label).toBe('Yarra water quality, Kew');
    expect(waterSite(water.find((s: any) => s.siteName === 'Launching Place'), at, inMel)).toBeNull();
    expect(waterSite(water[0], at + 37 * 3600e3, inMel)).toBeNull();
  });
});
