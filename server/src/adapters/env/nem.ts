import { defineAdapter, type AdapterContext } from '../../core/adapter.ts';
import { unzip } from '../transit/_gtfs.ts';
import { CITY } from '../../../../shared/city.ts';

const WEB = 'https://nemweb.com.au', CURRENT = WEB + '/Reports/Current/', MIN = 60e3;
const STATES: Record<string, string> = { NSW1: 'New South Wales', QLD1: 'Queensland', VIC1: 'Victoria', SA1: 'South Australia', TAS1: 'Tasmania' };
/** AEMO's energy sources (its emissions list's own words), gathered into the handful a reader thinks in. */
const FUEL: [RegExp, string][] = [[/bagasse|biomass|biofuel|biogas|landfill/i, 'Bioenergy'], [/coal$/i, 'Coal'], [/\bgas\b|methane|ethane/i, 'Gas'], [/hydro/i, 'Hydro'], [/wind/i, 'Wind'], [/solar/i, 'Solar farms'], [/battery/i, 'Batteries'], [/diesel|kerosene|\boil\b/i, 'Liquid fuel']];
/** Bioenergy is asked first: "bagasse" has "gas" in it, and landfill gas is methane. */
export const fuel = (source: string) => FUEL.find(([re]) => re.test(source))?.[1] ?? 'Other';
const RENEWABLE = ['Hydro', 'Wind', 'Solar farms', 'Rooftop solar', 'Bioenergy'];
const r = (v: number, n = 0) => Math.round(v * 10 ** n) / 10 ** n;

/** One table from an AEMO market-systems CSV: the `I` row names the columns, each `D` row is a record. */
export function mms(text: string, table: string): Record<string, string>[] {
  const cells = (l: string) => [...l.matchAll(/(?:"([^"]*)"|([^,]*))(?:,|$)/g)].map((m) => m[1] ?? m[2] ?? ''), out: Record<string, string>[] = []; let head: string[] | undefined;
  for (const l of text.split(/\r?\n/)) {
    if (l.startsWith(`I,${table},`)) head = cells(l).slice(4);
    else if (head && l.startsWith(`D,${table},`)) { const c = cells(l).slice(4); out.push(Object.fromEntries(head.map((h, i) => [h, c[i] ?? '']))); }
  }
  return out;
}
/** The market keeps Australian Eastern Standard Time all year: "2026/12/04 00:15:00" is UTC+10. */
export const nemTime = (s: string) => Date.parse(s.trim().replace(/\//g, '-').replace(' ', 'T') + '+10:00');
/** The newest file in a NEMweb directory listing whose name starts with `prefix`, by the time in its name. */
export function newest(listing: string, prefix: string): string | undefined {
  let best: [string, string] | undefined;
  for (const m of listing.matchAll(/HREF="([^"]*\/((?:PUBLIC_)?[A-Z0-9_]+?)_(\d{12,14})_\d+\.zip)"/gi)) if (m[2].toUpperCase().startsWith(prefix) && (!best || m[3].padEnd(14, '0') > best[1])) best = [m[1], m[3].padEnd(14, '0')];
  return best?.[0];
}

export interface Unit { region: string; source: string; factor: number }
/** A region's electricity at one moment, from the dispatch run, the units' metered output and the rooftop estimate. */
export function reading(region: string, dispatch: string, scada: string, units: Record<string, Unit>, rooftopMw?: number) {
  const row = (t: string) => mms(dispatch, t).find((x) => x.REGIONID === region && x.INTERVENTION === '0') ?? mms(dispatch, t).find((x) => x.REGIONID === region);
  const price = row('DISPATCH,PRICE'), sum = row('DISPATCH,REGIONSUM'); if (!price || !sum) throw new Error(`AEMO dispatch: no rows for ${region}`);
  const fuels: Record<string, number> = {}; let battery = 0, emitted = 0;
  for (const u of mms(scada, 'DISPATCH,UNIT_SCADA')) {
    const k = units[u.DUID], mw = +u.SCADAVALUE; if (!k || k.region !== region || !Number.isFinite(mw)) continue;
    const f = fuel(k.source); if (f === 'Batteries') battery += mw;
    if (mw > 0) { fuels[f] = (fuels[f] ?? 0) + mw; emitted += mw * k.factor; }
  }
  if (rooftopMw != null && rooftopMw > 0) fuels['Rooftop solar'] = rooftopMw;
  const total = Object.values(fuels).reduce((a, b) => a + b, 0), share = (keys: string[]) => (total ? r(keys.reduce((a, k) => a + (fuels[k] ?? 0), 0) / total, 3) : undefined);
  // flows are published between pairs of regions, positive from the first to the second: turn them to "into this region"
  const flows: Record<string, number> = {};
  for (const x of mms(dispatch, 'DISPATCH,INTERCONNECTION')) { const mw = +x.MWFLOW; if (x.FROM_REGIONID === region) flows[STATES[x.TO_REGIONID] ?? x.TO_REGIONID] = r(-mw); else if (x.TO_REGIONID === region) flows[STATES[x.FROM_REGIONID] ?? x.FROM_REGIONID] = r(mw); }
  const end = nemTime(price.SETTLEMENTDATE);
  return {
    t: end - 5 * MIN, // the run is named for the end of its five minutes; the price holds from their start
    value: {
      region: STATES[region] ?? region, priceAudMwh: r(+price.RRP, 2), demandMw: r(+sum.TOTALDEMAND), rooftopMw: rooftopMw == null ? undefined : r(rooftopMw), generationMw: r(total), fuelsMw: Object.fromEntries(Object.entries(fuels).sort((a, b) => b[1] - a[1]).map(([k, v]): [string, number] => [k, r(v)]).filter(([, v]) => v > 0)),
      batteryMw: r(battery), importMw: r(-+sum.NETINTERCHANGE), flowsMw: flows, renewableShare: share(RENEWABLE), carbonFreeShare: share(RENEWABLE.filter((k) => k !== 'Bioenergy')), coalShare: share(['Coal']), intensityKgMwh: total ? r((emitted / total) * 1000) : undefined,
      interval: price.SETTLEMENTDATE.slice(11, 16) + ' AEST', sources: ['AEMO NEMweb: dispatch, unit SCADA, rooftop PV'],
    },
  };
}

async function latest(ctx: AdapterContext, dir: string, prefix: string): Promise<string> {
  const href = newest(await ctx.text(CURRENT + dir, { conditional: false, timeoutMs: 30000 }), prefix); if (!href) throw new Error(`NEMweb ${dir}: no ${prefix} file listed`);
  const name = href.split('/').pop()!.replace(/\.zip$/i, ''), files = unzip(await ctx.buffer(WEB + href, { conditional: false, timeoutMs: 30000 }), [name + '.CSV', name + '.csv']), text = files[name + '.CSV'] ?? files[name + '.csv'];
  if (!text) throw new Error(`NEMweb ${name}: empty zip`); return text;
}

/**
 * The electricity market's own account of the city's state, every five minutes (AEMO NEMweb): the wholesale price, demand,
 * what each kind of generator is putting out, rooftop solar (a half-hourly estimate) and the flows across the borders.
 * Units are sorted into fuels with AEMO's emissions list, which also gives the carbon intensity of what is generated in
 * the state. The state is `nemRegion` in shared/cities/<id>.json. A reading for the rules and the record: the city itself holds
 * almost none of the generators, so nothing is placed on the map.
 */
export default defineAdapter({
  id: 'aemo-grid', where: 'AU',
  intervalMs: 5 * MIN,
  staleAfterMs: 25 * MIN,
  async poll(ctx) {
    const region = CITY.nemRegion; if (!region) throw new Error('no electricity market region is named for this city');
    let units = ctx.cacheGet<Record<string, Unit>>('units');
    if (!units) {
      units = {};
      for (const g of mms(await ctx.text(CURRENT + 'CDEII/CO2EII_AVAILABLE_GENERATORS.CSV', { timeoutMs: 30000 }), 'CO2EII,PUBLISHING')) if (g.REGIONID === region) units[g.DUID] ??= { region: g.REGIONID, source: g.CO2E_ENERGY_SOURCE, factor: +g.CO2E_EMISSIONS_FACTOR || 0 };
      if (!Object.keys(units).length) throw new Error(`AEMO generator list: no units in ${region}`);
      ctx.cacheSet('units', units, 24 * 3600e3);
    }
    // rooftop solar is estimated each half hour, twice over (from inverters and from satellite): take whichever is newer
    let roof = ctx.cacheGet<{ mw: number; t: number }>('roof');
    if (!roof) {
      const list = await ctx.text(CURRENT + 'ROOFTOP_PV/ACTUAL/', { conditional: false, timeoutMs: 30000 }), found: { mw: number; t: number; qi: number }[] = [];
      for (const kind of ['PUBLIC_ROOFTOP_PV_ACTUAL_MEASUREMENT', 'PUBLIC_ROOFTOP_PV_ACTUAL_SATELLITE']) {
        const href = newest(list, kind); if (!href) continue;
        const name = href.split('/').pop()!.replace(/\.zip$/i, ''), files = unzip(await ctx.buffer(WEB + href, { conditional: false, timeoutMs: 30000 }), [name + '.CSV', name + '.csv']);
        const x = mms(files[name + '.CSV'] ?? files[name + '.csv'] ?? '', 'ROOFTOP,ACTUAL').find((q) => q.REGIONID === region); if (x && Number.isFinite(+x.POWER)) found.push({ mw: +x.POWER, t: nemTime(x.INTERVAL_DATETIME), qi: +x.QI || 0 });
      }
      roof = found.sort((a, b) => b.t - a.t || b.qi - a.qi)[0];
      if (roof) ctx.cacheSet('roof', roof, 20 * MIN);
    }
    const [dispatch, scada] = await Promise.all([latest(ctx, 'DispatchIS_Reports/', 'PUBLIC_DISPATCHIS'), latest(ctx, 'Dispatch_SCADA/', 'PUBLIC_DISPATCHSCADA')]);
    const g = reading(region, dispatch, scada, units, roof && Date.now() - roof.t < 90 * MIN ? roof.mw : undefined);
    if (Date.now() - g.t > 30 * MIN) throw new Error(`AEMO dispatch is ${Math.round((Date.now() - g.t) / MIN)} min old`);
    ctx.env('grid', JSON.parse(JSON.stringify(g.value)), g.t);
  },
});
