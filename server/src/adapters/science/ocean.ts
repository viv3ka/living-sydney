import { readFileSync } from 'node:fs';
import { defineAdapter, ts, csv, distM } from '../../core/adapter.ts';
import { CENTER, type Entity } from '../../../../shared/model.ts';
import { CITY, IN_US, setting } from '../../../../shared/city.ts';
import { SEA_NORMALS } from '../../core/paths.ts';


const rows = (t: string) => csv(t).slice(1); // ERDDAP puts units in the second line
const enc = (q: string) => q.replace(/>/g, '%3E').replace(/</g, '%3C').replace(/"/g, '%22');

const argo = defineAdapter({
  id: 'argo-floats',
  intervalMs: 6 * 3600e3,
  async poll(ctx) {
    const SEA = setting('ocean').region, q = enc(`platform_number,time,latitude,longitude&time>=now-15days&latitude>=${SEA.south}&latitude<=${SEA.north}&longitude>=${SEA.west}&longitude<=${SEA.east}&distinct()`);
    const latest = new Map<string, any>();
    for (const r of rows(await ctx.text('https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.csv?' + q, { timeoutMs: 60000 }))) { const p = latest.get(r.platform_number); if (!p || r.time > p.time) latest.set(r.platform_number, r); }
    ctx.setEntities([...latest.values()].map((r): Entity => ({ id: 'argo-floats:' + r.platform_number, kind: 'buoy', source: 'argo-floats', basis: 'observed', label: `Argo float ${r.platform_number}`, lat: +r.latitude, lon: +r.longitude, t: ts(r.time)!, props: { status: 'Drifting profiler, last surfaced position', km: Math.round(distM(+r.latitude, +r.longitude, CENTER.lat, CENTER.lon) / 1000), url: `https://fleetmonitoring.euro-argo.eu/float/${r.platform_number}` } })));
  },
});

const gliders = defineAdapter({
  id: 'ocean-gliders', where: 'boston',
  intervalMs: 2 * 3600e3,
  async poll(ctx) {
    if (!IN_US) throw new Error('IOOS gliders are US waters only');
    const B = 'https://gliders.ioos.us/erddap/tabledap', list = rows(await ctx.text(`${B}/allDatasets.csv?` + enc('datasetID,minTime,maxTime,minLatitude,maxLatitude,minLongitude,maxLongitude&maxTime>=now-4days&minLatitude<=44.5&maxLatitude>=40&minLongitude<=-66.5&maxLongitude>=-72.5'), { timeoutMs: 60000 }).catch((e) => { if (e.status === 404) return 'a\nb\n'; throw e; })), out: Entity[] = [];
    for (const g of list.slice(0, 6)) {
      if (!g.datasetID) continue;
      const last = rows(await ctx.text(`${B}/${g.datasetID}.csv?` + enc('time,latitude,longitude&time>=max(time)-1day&distinct()'), { timeoutMs: 60000 })).filter((r) => r.latitude && r.latitude !== 'NaN').at(-1); if (!last) continue;
      out.push({ id: 'ocean-gliders:' + g.datasetID, kind: 'buoy', source: 'ocean-gliders', basis: 'observed', label: `Ocean glider ${g.datasetID.split('-')[0]}`, lat: +last.latitude, lon: +last.longitude, t: ts(last.time)!, props: { class: 'glider', status: `Underwater robot, at sea since ${String(g.minTime).slice(0, 10)}`, km: Math.round(distM(+last.latitude, +last.longitude, CENTER.lat, CENTER.lon) / 1000), url: `https://gliders.ioos.us/map/?region=deployment:${g.datasetID}` } });
    }
    ctx.setEntities(out);
  },
});

interface Normals { city: string; years: [number, number]; cells: { lat: number; lon: number; mean: number[]; p90: number[]; offset: number | null }[] }
/** BRAN2020 sea-temperature normals made by tools/sea-normals.ts; null when missing or made for another city. */
const NORMALS: Normals | null = (() => {
  try { const n = JSON.parse(readFileSync(SEA_NORMALS, 'utf8')); return n.city === CITY.id ? n : null; } catch { return null; }
})();
/** Day index in a 366-day year, as the normals count them: 0 is 1 January, 59 is 29 February. */
const day366 = (iso: string) => { const [y, m, d] = iso.split('-').map(Number), doy = Math.round((Date.UTC(y, m - 1, d) - Date.UTC(y, 0, 1)) / 864e5); return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0 || doy < 59 ? doy : doy + 1; };
const avg = (a: number[]) => a.reduce((s, x) => s + x, 0) / a.length, r2 = (v: number) => Math.round(v * 100) / 100;
const CATEGORY = ['moderate', 'strong', 'severe', 'extreme'];

/**
 * Satellite sea-surface temperature across the nearby sea (shared/cities/<id>.json): NOAA's blended night-time analysis, about
 * three days behind. Where shared/sea-normals/<id>.json covers the city, each 0.1° cell is set against its BRAN2020 normal for
 * the date, and five or more days in a row above the 90th percentile make a marine heatwave (Hobday et al. 2016).
 */
const sst = defineAdapter({
  id: 'sea-temp',
  intervalMs: 6 * 3600e3,
  async poll(ctx) {
    const { near: NEAR, name: AREA } = setting('ocean'), N = NORMALS, la = N?.cells.map((c) => c.lat) ?? [], lo = N?.cells.map((c) => c.lon) ?? [], lat0 = Math.min(...la), lon0 = Math.min(...lo);
    // With normals, ask for exactly the four 0.05° satellite cells inside each 0.1° BRAN cell, as the calibration did.
    const box = N ? { south: lat0 - 0.025, north: Math.max(...la) + 0.025, west: lon0 - 0.025, east: Math.max(...lo) + 0.025 } : NEAR;
    const q = `analysed_sst[last-30:1:last][(${box.south.toFixed(3)}):1:(${box.north.toFixed(3)})][(${box.west.toFixed(3)}):1:(${box.east.toFixed(3)})]`.replace(/\[/g, '%5B').replace(/\]/g, '%5D');
    const r = rows(await ctx.text('https://coastwatch.noaa.gov/erddap/griddap/noaacwBLENDEDsstDaily.csv?' + q, { timeoutMs: 90000 })).filter((x) => x.analysed_sst && x.analysed_sst !== 'NaN');
    if (!r.length) throw new Error('no SST values');
    const last = r.at(-1)!.time, today = r.filter((x) => x.time === last), v = today.map((x) => +x.analysed_sst - 273.15);
    const out: Record<string, unknown> = { date: last.slice(0, 10), meanC: r2(avg(v)), minC: r2(Math.min(...v)), maxC: r2(Math.max(...v)), grid: today.map((x) => [+x.latitude, +x.longitude, r2(+x.analysed_sst - 273.15)]), source: 'NOAA Geo-polar Blended SST (night) via CoastWatch', area: AREA };
    if (N) {
      const key = (lat: number, lon: number) => `${Math.round((lat - lat0) / 0.1)},${Math.round((lon - lon0) / 0.1)}`, cell = new Map(N.cells.filter((c) => c.offset !== null).map((c) => [key(c.lat, c.lon), c]));
      const byDay = new Map<string, Map<string, number[]>>();
      for (const x of r) { const k = key(+x.latitude, +x.longitude), d = x.time.slice(0, 10); if (!cell.has(k)) continue; const m = byDay.get(d) ?? byDay.set(d, new Map()).get(d)!; (m.get(k) ?? m.set(k, []).get(k)!).push(+x.analysed_sst - 273.15); }
      // Each day: the sea, its normal and the heatwave threshold, averaged over the cells the satellite saw whole.
      const days = [...byDay].sort(([a], [b]) => a.localeCompare(b)).map(([d, m]) => {
        const i = day366(d), cells = [...m].filter(([, xs]) => xs.length === 4).map(([k, xs]) => { const c = cell.get(k)!; return { c, sea: avg(xs), normal: (c.mean[i] + c.offset!) / 100, p90: (c.p90[i] + c.offset!) / 100 }; });
        return { d, n: cells.length, cells, sea: avg(cells.map((x) => x.sea)), normal: avg(cells.map((x) => x.normal)), p90: avg(cells.map((x) => x.p90)) };
      }).filter((x) => x.n > 0 && x.n >= cell.size / 2);
      const L = days.at(-1);
      if (L && L.d === out.date) {
        let run = 0; while (run < days.length && days[days.length - 1 - run].sea > days[days.length - 1 - run].p90) run++;
        const ratio = (L.sea - L.normal) / (L.p90 - L.normal);
        Object.assign(out, {
          meanC: r2(L.sea), normalC: r2(L.normal), anomalyC: r2(L.sea - L.normal), thresholdC: r2(L.p90),
          grid: L.cells.map((x) => [x.c.lat, x.c.lon, r2(x.sea), r2(x.sea - x.normal)]),
          heatwave: run >= 5 ? { days: run, since: days[days.length - run].d, atLeast: run === days.length, category: CATEGORY[Math.min(3, Math.max(0, Math.floor(ratio) - 1))] } : null,
          normals: `BRAN2020 ${N.years[0]}–${N.years[1]} (CSIRO Bluelink, CC BY 4.0)`,
        });
      }
    }
    ctx.env('sst', out, ts(last));
  },
});

export default [argo, gliders, sst];
