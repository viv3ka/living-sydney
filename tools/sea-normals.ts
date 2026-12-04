/**
 * Sea-temperature normals for the water off the city CITY names (`ocean.near` in shared/cities/<id>.json), from BRAN2020, the CSIRO
 * Bluelink ocean reanalysis (CC BY 4.0). For each 0.1° cell and each day of the year: the mean and the 90th
 * percentile of the top 5 m, by the marine-heatwave method of Hobday et al. (2016): an 11-day window across all
 * complete years, then a 31-day running mean. The live feed reads NOAA's blended satellite SST instead, which runs a
 * few tenths of a degree warmer near the coast, so each cell also carries the mean satellite-minus-BRAN difference
 * over the last five BRAN years. Writes shared/sea-normals/<id>.json.
 *
 *   npx tsx tools/sea-normals.ts            (CITY=melbourne npx tsx tools/sea-normals.ts)
 *
 * NCI reads about two daily tiles a second, so each monthly file takes 20–60 s and a full run (372 files, two at a
 * time) one to two hours, and each satellite year about three minutes. Downloads are cached in .geo/<id>/bran/ and
 * .geo/<id>/blended/, and a rerun resumes where it stopped.
 */
import { execFile } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { CITY, setting } from '../shared/city.ts';
import { SEA_NORMALS } from '../server/src/core/paths.ts';

const ROOT = join(import.meta.dirname, '..'), CACHE = join(ROOT, '.geo', CITY.id, 'bran'), SATDIR = join(ROOT, '.geo', CITY.id, 'blended'), OUT = SEA_NORMALS;
const SAT = 'https://coastwatch.noaa.gov/erddap/griddap/noaacwBLENDEDsstDaily.csv';
const THREDDS = 'https://thredds.nci.org.au/thredds', DIR = 'gb6/BRAN/BRAN2020/daily', PARALLEL = 2;
const OCEAN = setting('ocean'), B = OCEAN.near;
// BRAN's tracer grid: 0.1° cells centred on x.x5°, rows counted from 74.95°S, columns from 0.05°E.
const row = (lat: number) => (lat + 74.95) / 0.1, col = (lon: number) => (lon - 0.05) / 0.1;
const I0 = Math.ceil(row(B.south) - 1e-6), I1 = Math.floor(row(B.north) + 1e-6), J0 = Math.ceil(col(B.west) - 1e-6), J1 = Math.floor(col(B.east) + 1e-6);
const NY = I1 - I0 + 1, NX = J1 - J0 + 1;

/** One month of daily top-layer temperature, °C, `t[day][row][col]`; null over land. */
interface Month { time: number[]; lat: number[]; lon: number[]; t: (number | null)[][][] }

const pad = (m: number) => String(m).padStart(2, '0');
const sleep = (ms: number) => new Promise((f) => setTimeout(f, ms));
// curl, not fetch: when NCI is busy it takes 15–30 s to accept a connection, past fetch's fixed 10 s connect timeout.
const curl = (url: string, timeoutMs: number) => new Promise<string>((ok, fail) =>
  execFile('curl', ['-sSf', '--max-time', String(timeoutMs / 1000), url], { maxBuffer: 64 << 20 }, (e, out, err) => (e ? fail(new Error(err.trim() || e.message)) : ok(out))));
async function get(url: string, tries = 6, timeoutMs = 180e3): Promise<string> {
  for (let i = 1; ; i++) {
    try { return await curl(url, timeoutMs); } catch (e) {
      if (i >= tries) throw new Error(`${url}: ${(e as Error).message}`);
      await sleep(15e3 * i);
    }
  }
}

async function month(y: number, m: number): Promise<Month> {
  const file = join(CACHE, `temp_${y}_${pad(m)}.json`);
  if (existsSync(file)) return JSON.parse(readFileSync(file, 'utf8'));
  const url = `${THREDDS}/dodsC/${DIR}/ocean_temp_${y}_${pad(m)}.nc`;
  const [das, dds] = [await get(url + '.das'), await get(url + '.dds')];
  const block = das.match(/\n\s*temp \{([^}]*)\}/)?.[1] ?? '', attr = (k: string) => Number(block.match(new RegExp(`\\b${k} (\\S+);`))?.[1]);
  const scale = attr('scale_factor'), offset = attr('add_offset'), missing = attr('missing_value'), n = Number(dds.match(/Time\[Time = (\d+)\]/)?.[1]);
  if (![scale, offset, missing, n].every(Number.isFinite)) throw new Error(`${url}: unexpected attributes`);
  const txt = await get(`${url}.ascii?${enc(`temp[0:1:${n - 1}][0:1:0][${I0}:1:${I1}][${J0}:1:${J1}]`)}`);
  const t: (number | null)[][][] = Array.from({ length: n }, () => []);
  for (const r of txt.matchAll(/^\[(\d+)\]\[0\]\[(\d+)\], (.+)$/gm)) t[+r[1]][+r[2]] = r[3].split(', ').map((v) => (+v === missing ? null : Math.round((+v * scale + offset) * 100) / 100));
  const map = (name: string) => (txt.match(new RegExp(`^temp\\.${name}\\[\\d+\\]\\n(.+)$`, 'm'))?.[1] ?? '').split(', ').map(Number);
  const out: Month = { time: map('Time'), lat: map('yt_ocean').map((v) => Math.round(v * 100) / 100), lon: map('xt_ocean').map((v) => Math.round(v * 100) / 100), t };
  // Guard the grid arithmetic and the unpacking: wrong cells or a changed packing would poison every normal.
  const ok = out.time.length === n && out.lat.length === NY && out.lon.length === NX && out.lat[0] >= B.south - 1e-6 && out.lat[NY - 1] <= B.north + 1e-6 && out.lon[0] >= B.west - 1e-6 && out.lon[NX - 1] <= B.east + 1e-6
    && t.every((d) => d.length === NY && d.every((r) => r.length === NX && r.every((v) => v === null || (v > -2.5 && v < 36))));
  if (!ok) throw new Error(`${url}: unexpected grid or values`);
  writeFileSync(file, JSON.stringify(out));
  return out;
}

const enc = (q: string) => q.replace(/\[/g, '%5B').replace(/\]/g, '%5D');
const dayOf = (tm: number) => new Date(Date.UTC(1979, 0, 1) + Math.floor(tm) * 864e5);

/** Mean satellite-minus-BRAN difference per cell, °C, over the `cal` years; null where the satellite rarely sees the cell. */
async function satOffsets(cal: number[], months: Map<string, Month>, lat: number[], lon: number[]) {
  mkdirSync(SATDIR, { recursive: true });
  const sum = new Array<number>(NY * NX).fill(0), n = new Array<number>(NY * NX).fill(0), byMonth = Array.from({ length: 12 }, () => [0, 0]);
  for (const y of cal) {
    const file = join(SATDIR, `${y}.csv`);
    if (!existsSync(file)) {
      const q = `analysed_sst[(${y}-01-01T12:00:00Z):1:(${y}-12-31T12:00:00Z)][(${(lat[0] - 0.025).toFixed(3)}):1:(${(lat[NY - 1] + 0.025).toFixed(3)})][(${(lon[0] - 0.025).toFixed(3)}):1:(${(lon[NX - 1] + 0.025).toFixed(3)})]`;
      writeFileSync(file, await get(`${SAT}?${enc(q)}`, 4, 600e3));
      console.log(`satellite ${y}`);
    }
    // Four 0.05° satellite cells make up each 0.1° BRAN cell; a day counts only when all four have a value.
    const sat = new Map<string, number[]>();
    for (const line of readFileSync(file, 'utf8').split('\n').slice(2)) {
      const [t, la, lo, v] = line.split(','); if (!v || v === 'NaN') continue;
      const i = Math.round((+la - lat[0]) / 0.1), j = Math.round((+lo - lon[0]) / 0.1), k = `${t.slice(0, 10)}|${i * NX + j}`;
      if (i >= 0 && i < NY && j >= 0 && j < NX) (sat.get(k) ?? sat.set(k, []).get(k)!).push(+v - 273.15);
    }
    for (let m = 1; m <= 12; m++) { const mo = months.get(`${y}-${m}`)!; mo.time.forEach((tm, d) => {
      const day = dayOf(tm).toISOString().slice(0, 10);
      for (let c = 0; c < NY * NX; c++) {
        const b = mo.t[d][Math.floor(c / NX)][c % NX], s = sat.get(`${day}|${c}`); if (b === null || s?.length !== 4) continue;
        const x = s.reduce((a, v) => a + v, 0) / 4 - b; sum[c] += x; n[c]++; byMonth[m - 1][0] += x; byMonth[m - 1][1]++;
      }
    }); }
  }
  console.log('satellite minus BRAN by month, °C:', byMonth.map(([s, k]) => (s / k).toFixed(2)).join(' '));
  return sum.map((s, c) => (n[c] >= 365 ? s / n[c] : null));
}

/** Day index in a 366-day year: 0 is 1 January, 59 is 29 February, 365 is 31 December. */
function day366(d: Date) {
  const y = d.getUTCFullYear(), leap = (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0, doy = Math.round((Date.UTC(y, d.getUTCMonth(), d.getUTCDate()) - Date.UTC(y, 0, 1)) / 864e5);
  return !leap && doy >= 59 ? doy + 1 : doy;
}
const p90 = (v: number[]) => { const s = [...v].sort((a, b) => a - b), x = 0.9 * (s.length - 1), i = Math.floor(x); return s[i] + (s[Math.min(i + 1, s.length - 1)] - s[i]) * (x - i); };
const smooth = (v: number[], w = 31) => v.map((_, d) => { let s = 0; for (let k = -(w >> 1); k <= w >> 1; k++) s += v[(d + k + 366) % 366]; return s / w; });

async function main() {
  mkdirSync(CACHE, { recursive: true });
  const cat = await get(`${THREDDS}/catalog/${DIR}/catalog.xml`), count = new Map<number, number>();
  for (const m of cat.matchAll(/name="ocean_temp_(\d{4})_(\d{2})\.nc"/g)) count.set(+m[1], (count.get(+m[1]) ?? 0) + 1);
  const years = [...count].filter(([, n]) => n === 12).map(([y]) => y).sort((a, b) => a - b);
  if (years.length < 30) throw new Error(`only ${years.length} complete years in the BRAN catalogue`);
  console.log(`BRAN2020 ${years[0]}–${years.at(-1)}, rows ${I0}–${I1}, columns ${J0}–${J1} (${NY}×${NX} cells)`);

  // Newest first, so a partial run already covers the years the satellite record overlaps.
  const jobs = years.toReversed().flatMap((y) => Array.from({ length: 12 }, (_, i) => [y, i + 1] as const));
  const months = new Map<string, Month>(); let done = 0;
  await Promise.all(Array.from({ length: PARALLEL }, async () => {
    for (let j = jobs.shift(); j; j = jobs.shift()) {
      months.set(`${j[0]}-${j[1]}`, await month(...j));
      if (++done % 12 === 0) console.log(`${done}/${years.length * 12} months`);
    }
  }));

  // samples[cell][day366]: every daily value that fell on that day of the year.
  const samples = Array.from({ length: NY * NX }, () => Array.from({ length: 366 }, () => [] as number[])), land = new Set<number>();
  for (const m of months.values()) m.time.forEach((tm, d) => {
    const k = day366(dayOf(tm));
    for (let i = 0; i < NY; i++) for (let j = 0; j < NX; j++) { const v = m.t[d][i][j]; if (v === null) land.add(i * NX + j); else samples[i * NX + j][k].push(v); }
  });
  const any = months.values().next().value!, cal = years.slice(-5), off = await satOffsets(cal, months, any.lat, any.lon), cells = [];
  for (let c = 0; c < NY * NX; c++) {
    if (land.has(c)) continue;
    const win = (d: number) => Array.from({ length: 11 }, (_, k) => samples[c][(d + k - 5 + 366) % 366]).flat();
    const mean = smooth(Array.from({ length: 366 }, (_, d) => { const v = win(d); return v.reduce((a, b) => a + b, 0) / v.length; }));
    const hi = smooth(Array.from({ length: 366 }, (_, d) => p90(win(d))));
    cells.push({ lat: any.lat[Math.floor(c / NX)], lon: any.lon[c % NX], mean: mean.map((v) => Math.round(v * 100)), p90: hi.map((v) => Math.round(v * 100)), offset: off[c] === null ? null : Math.round(off[c]! * 100) });
  }

  const head = {
    city: CITY.id, area: OCEAN.name,
    source: 'BRAN2020, the CSIRO Bluelink ocean reanalysis (CC BY 4.0): daily temperature of the top 5 m',
    url: 'https://research.csiro.au/bluelink/global/reanalysis/',
    method: 'Hobday et al. (2016): day-of-year mean and 90th percentile over an 11-day window, smoothed by a 31-day running mean',
    years: [years[0], years.at(-1)], days: '366 per cell: index 0 is 1 January, 59 is 29 February, 365 is 31 December',
    units: 'hundredths of a degree Celsius',
    offset: `mean daily difference, NOAA blended night-time satellite SST (what the live feed reads) minus BRAN, ${cal[0]}–${cal.at(-1)}; add it to mean and p90 before comparing with the feed`,
  };
  const json = JSON.stringify(head, null, 2).replace(/\n}$/, ',\n  "cells": [\n' + cells.map((c) => '    ' + JSON.stringify(c)).join(',\n') + '\n  ]\n}\n');
  writeFileSync(OUT, json);
  console.log(`wrote ${OUT}: ${cells.length} sea cells, ${land.size} land cells left out, ${(json.length / 1024).toFixed(0)} KB`);
}

main().catch((e) => { console.error(e); process.exit(1); });
