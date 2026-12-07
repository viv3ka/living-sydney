/** The field from counters on a recorded day: City of Melbourne's pedestrian counts for each hour of one day, made into the
 *  entities the live adapter makes (server/src/adapters/roads/melbourne-sensors.ts: `com-pedestrian-past-hour:<id>`, with
 *  `props.quality` from quality.ts), run through the present hour (server/src/movement/hour.ts) as each hour's count would
 *  arrive, and the field set against the counts it was made from.
 *
 *    CITY=melbourne npx tsx tools/movement/field_day.ts <com-pedestrian-hourly.csv> --date 2026-09-25 [--cut tests/fixtures/hour/x.csv]
 *
 *  The counts are the City of Melbourne's open hourly counts (CC BY 4.0), as workstream C downloaded them for 7 December 2025
 *  to 6 December 2026; the usual is counts.json's, taken as the live adapter takes it (`tableUsual`). Nothing here asks any
 *  provider. */
import { readFileSync, writeFileSync } from 'node:fs';
import { CITY } from '../../shared/city.ts';
import { toX, toZ } from '../../shared/geo.ts';
import type { Entity } from '../../shared/model.ts';
import type { CountSite, CountsFile } from '../../shared/movement/shapes.ts';
import { ratioOf, trustOf } from '../../shared/movement/shapes.ts';
import { quality, tableUsual } from '../../server/src/adapters/roads/_quality.ts';
import { PEDESTRIANS } from '../../server/src/adapters/roads/melbourne-sensors.ts';
import { Store } from '../../server/src/core/store.ts';
import { at, dayOf, kindOf, local } from '../../server/src/movement/day.ts';
import { counterRatio } from '../../server/src/movement/field.ts';
import { PresentHour, readTables } from '../../server/src/movement/hour.ts';

const args = process.argv.slice(2), opt = (k: string, d?: string) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const date = opt('date')!, csv = readFileSync(args[0], 'utf8').replace(/^﻿/, '').split(/\r?\n/);
const head = csv[0].split(','), col = (k: string) => head.indexOf(k);
const rows = csv.slice(1).map((l) => l.split(',')).filter((r) => r[col('sensing_date')] === date);
if (opt('cut')) { writeFileSync(opt('cut')!, [csv[0], ...rows.map((r) => r.join(','))].join('\n') + '\n'); console.log(`cut ${rows.length} rows to ${opt('cut')}`); }
const counts = JSON.parse(readFileSync(`shared/movement/${CITY.id}/counts.json`, 'utf8')) as CountsFile;
const sites = new Map<string, CountSite>(counts.sites.map((s) => [s.id, s]));
const tables = readTables()!, TZ = CITY.timeZone;
const kind = kindOf(dayOf(date, local(at(date, 12, TZ), TZ).weekday, tables.holidays).day);
console.log(`${date}: ${rows.length} rows, a ${kind}${tables.holidays?.dates[date] ? ` (${tables.holidays.dates[date]})` : ''}`);

export interface DayHour { hour: number; counters: number; counted: number; usual: number; cells: number; agree: number; off: number; grid: string; bytes: number; why?: string }
export function runDay(rows: string[][], date: string, hours = Array.from({ length: 24 }, (_, i) => i)): DayHour[] {
  const store = new Store(), out: DayHour[] = [];
  const ph = new PresentHour(store, null, tables);
  for (const h of hours) {
    const start = at(date, h, TZ), now = start + 75 * 60e3, list: Entity[] = [];
    for (const r of rows) {
      if (+r[col('hourday')] !== h) continue;
      // the usual as the live adapter takes it: by the weekday, holidays unknown to the counts table (on a holiday the present
      // hour leaves the counters out, since its own day is a Sunday's)
      const id = r[col('location_id')], site = sites.get(`com-pedestrian-hourly:${id}`), u = tableUsual(site, start);
      if (!site || u == null) continue;
      list.push({ id: `com-pedestrian-past-hour:${id}`, kind: 'sensor', source: PEDESTRIANS.id, basis: 'observed', label: site.name, lat: site.lat, lon: site.lon, t: start,
        props: { quality: quality({ state: 'counted', run: 0 }, { id: PEDESTRIANS.id, name: PEDESTRIANS.name }, now, { walk: [+r[col('pedestriancount')], u] }) } } as Entity);
    }
    store.setEntities(PEDESTRIANS.id, 'all', list);
    const reading = ph.tick(now), f = reading?.field.walk;
    let counted = 0, usual = 0, agree = 0, n = 0, off = 0, cells = 0;
    if (f) {
      const R = Buffer.from(f.ratio, 'base64'), T = Buffer.from(f.trust, 'base64'); cells = [...T].filter((b) => trustOf(b) >= 0.5).length;
      const offs: number[] = [];
      for (const e of list) {
        const q = (e.props.quality as { walk: [number, number] }).walk; counted += q[0]; usual += q[1];
        const i = Math.floor((toX(e.lon) - f.x0) / f.cell), j = Math.floor((toZ(e.lat) - f.z0) / f.cell), c = j * f.w + i, mine = counterRatio(q[0], q[1]), cell = ratioOf(R[c]);
        n++; if ((mine >= 1) === (cell >= 1) || Math.abs(Math.log(mine)) < 0.05) agree++; offs.push(Math.abs(Math.log(cell / mine)));
      }
      offs.sort((a, b) => a - b); off = offs[Math.floor(offs.length / 2)] ?? 0;
    }
    out.push({ hour: h, counters: list.length, counted, usual, cells, agree: n ? agree / n : 0, off, grid: f ? `${f.w}×${f.h}` : '-', bytes: reading ? JSON.stringify(reading).length : 0, why: reading?.walk.why });
  }
  return out;
}

for (const r of runDay(rows, date, [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]))
  console.log(`${String(r.hour).padStart(2)}:00 ${String(r.counters).padStart(3)} counters, ${r.counted} people against a usual ${Math.round(r.usual)} (×${(r.counted / Math.max(1, r.usual)).toFixed(2)}); ${r.cells} cells trusted half or more; the field at each counter on its side of one for ${Math.round(r.agree * 100)}%, its median distance from the counter's own ratio ×${Math.exp(r.off).toFixed(2)}; grid ${r.grid}, reading ${(r.bytes / 1024).toFixed(1)} KB`);
