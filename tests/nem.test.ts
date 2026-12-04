import { describe, expect, it } from 'vitest';
import { fuel, mms, nemTime, newest, reading, type Unit } from '../server/src/adapters/env/nem.ts';
import { Intelligence } from '../server/src/intel/engine.ts';
import { Store } from '../server/src/core/store.ts';

// AEMO's files as they come: a comment row, then for each table an I row of column names and D rows of values
const DISPATCH = `C,NEMP.WORLD,DISPATCHIS,AEMO,PUBLIC,2026/12/04,00:10:10,0000000552025935,DISPATCHIS,0000000552025934
I,DISPATCH,PRICE,5,SETTLEMENTDATE,RUNNO,REGIONID,DISPATCHINTERVAL,INTERVENTION,RRP,EEP
D,DISPATCH,PRICE,5,"2026/12/04 00:15:00",1,NSW1,20261203243,0,105.99,0
D,DISPATCH,PRICE,5,"2026/12/04 00:15:00",1,QLD1,20261203243,0,98.20,0
I,DISPATCH,REGIONSUM,9,SETTLEMENTDATE,RUNNO,REGIONID,DISPATCHINTERVAL,INTERVENTION,TOTALDEMAND,AVAILABLEGENERATION,AVAILABLELOAD,DEMANDFORECAST,DISPATCHABLEGENERATION,DISPATCHABLELOAD,NETINTERCHANGE
D,DISPATCH,REGIONSUM,9,"2026/12/04 00:15:00",1,NSW1,20261203243,0,8554.71,13825.58713,2994,-42,7348.7,99,-1305.01
D,DISPATCH,REGIONSUM,9,"2026/12/04 00:15:00",1,QLD1,20261203243,0,6100.5,9000,0,3,6600,0,480
I,DISPATCH,INTERCONNECTION,1,SETTLEMENTDATE,RUNNO,INTERVENTION,FROM_REGIONID,TO_REGIONID,DISPATCHINTERVAL,IRLF,MWFLOW,METEREDMWFLOW
D,DISPATCH,INTERCONNECTION,1,"2026/12/04 00:15:00",1,0,NSW1,QLD1,20261203243,0.979,-442,-464.69
D,DISPATCH,INTERCONNECTION,1,"2026/12/04 00:15:00",1,0,NSW1,SA1,20261203243,0.940,-264.02718,-280.49
D,DISPATCH,INTERCONNECTION,1,"2026/12/04 00:15:00",1,0,TAS1,VIC1,20261203243,1.055,341.81,348.5
D,DISPATCH,INTERCONNECTION,1,"2026/12/04 00:15:00",1,0,VIC1,NSW1,20261203243,1.089,632.38681,733.91
C,"END OF REPORT",12`;
const SCADA = `C,NEMP.WORLD,DISPATCHSCADA,AEMO,PUBLIC,2026/12/04,00:05:10,0000000552025368,DISPATCHSCADA,0000000552025362
I,DISPATCH,UNIT_SCADA,1,SETTLEMENTDATE,DUID,SCADAVALUE,LASTCHANGED
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",ER01,600,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",BW01,400,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",SAPHWF1,150,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",TUMUT3,50,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",BWTR1,24.5,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",ERB01,-94.3,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",CAPBES1,5.5,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",AVLSF1,0.2,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",KAREEYA4,21.34,"2026/12/04 00:05:09"
D,DISPATCH,UNIT_SCADA,1,"2026/12/04 00:10:00",GSTONE1,280,"2026/12/04 00:05:09"
C,"END OF REPORT",13`;
const GENS = `C,SETP.WORLD,CO2EII_AVAILABLE_GENERATORS_WEB,AEMO,PUBLIC,2026/12/02,09:43:30,0000000551740081,,0000000551740062
I,CO2EII,PUBLISHING,1,STATIONNAME,DUID,GENSETID,REGIONID,CO2E_EMISSIONS_FACTOR,CO2E_ENERGY_SOURCE,CO2E_DATA_SOURCE
D,CO2EII,PUBLISHING,1,"Eraring Power Station",ER01,ER01,NSW1,0.88,"Black coal","NGA 2024"
D,CO2EII,PUBLISHING,1,"Broadwater Power Station, Units 1 and 2",BWTR1,BWTR1,NSW1,0.00000000,Bagasse,"NGA 2024"`;
const unit = (source: string, factor = 0, region = 'NSW1'): Unit => ({ region, source, factor });
const UNITS: Record<string, Unit> = { ER01: unit('Black coal', 0.88), BW01: unit('Black coal', 0.92), SAPHWF1: unit('Wind'), TUMUT3: unit('Hydro'), BWTR1: unit('Bagasse'), ERB01: unit('Battery Storage'), CAPBES1: unit('Battery Storage'), AVLSF1: unit('Solar'), GSTONE1: unit('Black coal', 0.95, 'QLD1') };

describe('AEMO market files', () => {
  it('reads a table by its I and D rows, commas inside quotes and all', () => {
    const g = mms(GENS, 'CO2EII,PUBLISHING'); expect(g.length).toBe(2);
    expect(g[1]).toMatchObject({ STATIONNAME: 'Broadwater Power Station, Units 1 and 2', DUID: 'BWTR1', REGIONID: 'NSW1', CO2E_ENERGY_SOURCE: 'Bagasse' });
    expect(mms(DISPATCH, 'DISPATCH,PRICE').map((x) => [x.REGIONID, x.RRP])).toEqual([['NSW1', '105.99'], ['QLD1', '98.20']]); expect(mms(DISPATCH, 'DISPATCH,NOSUCH')).toEqual([]);
  });
  it('keeps the market\'s clock, which never moves for summer', () => expect(nemTime('2026/12/04 00:15:00')).toBe(Date.UTC(2026, 11, 3, 14, 15)));
  it('finds the newest file by the time in its name, wherever the listing puts it', () => {
    const a = (n: string) => `<br> Friday, December 4, 2026 12:06 AM 3914 <A HREF="/Reports/CURRENT/X/${n}.zip">${n}.zip</A>`;
    const list = [a('PUBLIC_DISPATCHSCADA_202612040010_0000000552025368'), a('PUBLIC_DISPATCHSCADA_202508211920_0000000477298246'), a('PUBLIC_DISPATCHSCADA_202612040005_0000000552024784'), a('PUBLIC_ROOFTOP_PV_ACTUAL_SATELLITE_20261204000000_0000000552024752'), a('PUBLIC_ROOFTOP_PV_ACTUAL_MEASUREMENT_20261203233000_0000000552021209')].join('\n');
    expect(newest(list, 'PUBLIC_DISPATCHSCADA')).toBe('/Reports/CURRENT/X/PUBLIC_DISPATCHSCADA_202612040010_0000000552025368.zip');
    expect(newest(list, 'PUBLIC_ROOFTOP_PV_ACTUAL_MEASUREMENT')).toMatch(/MEASUREMENT_20261203233000/); expect(newest(list, 'PUBLIC_NOSUCH')).toBeUndefined();
  });
  it('sorts AEMO\'s energy sources into fuels, and is not fooled by the gas in bagasse', () => {
    expect(['Black coal', 'Brown coal', 'Natural Gas (Pipeline)', 'Coal seam methane', 'Coal mine waste gas', 'Bagasse', 'Landfill biogas methane', 'Diesel oil', 'Kerosene - non aviation', 'Battery Storage', 'Hydro', 'Wind', 'Solar', 'Tidal'].map(fuel))
      .toEqual(['Coal', 'Coal', 'Gas', 'Gas', 'Gas', 'Bioenergy', 'Bioenergy', 'Liquid fuel', 'Liquid fuel', 'Batteries', 'Hydro', 'Wind', 'Solar farms', 'Other']);
  });
});

describe('the state\'s electricity', () => {
  const g = reading('NSW1', DISPATCH, SCADA, UNITS, 2000), v = g.value;
  it('takes price and demand from the dispatch run and dates them to the start of its five minutes', () => { expect(v.priceAudMwh).toBe(105.99); expect(v.demandMw).toBe(8555); expect(v.region).toBe('New South Wales'); expect(g.t).toBe(Date.UTC(2026, 11, 3, 14, 10)); expect(v.interval).toBe('00:15 AEST'); });
  it('adds up what the state\'s own units are putting out, by fuel', () => {
    // Queensland's Gladstone and a unit missing from the list are not New South Wales's; a solar farm at 0.2 MW rounds away
    expect(v.fuelsMw).toEqual({ 'Rooftop solar': 2000, Coal: 1000, Wind: 150, Hydro: 50, Bioenergy: 25, Batteries: 6 }); expect(v.generationMw).toBe(3230);
    expect(v.batteryMw).toBe(-89); // one battery charging hard, one discharging a little
  });
  it('turns flows between pairs of states into flows into this one', () => { expect(v.flowsMw).toEqual({ Queensland: 442, 'South Australia': 264, Victoria: 632 }); expect(v.importMw).toBe(1305); });
  it('works out the renewable share and the carbon intensity of what is generated here', () => {
    expect(v.renewableShare).toBeCloseTo((2000 + 150 + 50 + 24.5 + 0.2) / 3230.2, 3); expect(v.carbonFreeShare).toBeCloseTo((2000 + 150 + 50 + 0.2) / 3230.2, 3); expect(v.coalShare).toBeCloseTo(1000 / 3230.2, 3);
    expect(v.intensityKgMwh).toBe(Math.round(((600 * 0.88 + 400 * 0.92) / 3230.2) * 1000));
  });
  it('leaves rooftop solar out when there is no estimate, and says so by omission', () => { const n = reading('NSW1', DISPATCH, SCADA, UNITS).value; expect(n.rooftopMw).toBeUndefined(); expect(n.fuelsMw['Rooftop solar']).toBeUndefined(); expect(n.generationMw).toBe(1230); });
  it('refuses a region the run does not hold', () => expect(() => reading('WA1', DISPATCH, SCADA, UNITS)).toThrow(/no rows for WA1/));
});

describe('power in the activity feed', () => {
  const now = Date.now(), grid = (o: Record<string, unknown>) => { const s = new Store(); s.setEnv({ key: 'grid', value: { region: 'New South Wales', priceAudMwh: 106, generationMw: 9000, fuelsMw: { Coal: 6000, Wind: 1500 }, renewableShare: 0.25, ...o }, t: now - 3 * 60e3, source: 'aemo-grid', basis: 'observed' }); new Intelligence(s, null).tick(now); return [...s.observations.values()].filter((x) => x.kind === 'power'); };
  it('is silent on an ordinary night', () => expect(grid({})).toEqual([]));
  it('reports a high price as a fact', () => { const [o] = grid({ priceAudMwh: 2450.4 }); expect(o.text).toBe('Wholesale electricity in New South Wales is at A$2,450 a megawatt-hour.'); expect(o.certainty).toBe('observed'); expect(o.sources).toEqual(['aemo-grid']); });
  it('reports a price below zero, with the sun\'s share when the sun is why', () => expect(grid({ priceAudMwh: -32.1, generationMw: 10000, fuelsMw: { 'Rooftop solar': 4200, 'Solar farms': 1900, Coal: 3000 }, renewableShare: 0.66 }).map((o) => o.text)).toEqual(['Wholesale electricity in New South Wales is priced below zero, at minus A$32 a megawatt-hour, with the sun supplying 61% of the state’s power.', 'Sun, wind and water are supplying 66% of the electricity generated in New South Wales.']));
  it('says nothing from a stale reading', () => { const s = new Store(); s.setEnv({ key: 'grid', value: { region: 'New South Wales', priceAudMwh: 5000 }, t: now - 45 * 60e3, source: 'aemo-grid', basis: 'observed' }); new Intelligence(s, null).tick(now); expect([...s.observations.values()]).toEqual([]); });
});
