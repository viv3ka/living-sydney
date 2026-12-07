/** Cut the present hour's test fixtures (tests/fixtures/hour/README.md) from the recordings and downloads they come from:
 *
 *    npx tsx tools/movement/hour_fixtures.ts <recorded dir> [<com-pedestrian-hourly csv>]
 *
 *  Nothing here asks any provider. */
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { join } from 'node:path';

const [rec, csv] = process.argv.slice(2), out = 'tests/fixtures/hour';
const near = (lat: number, lon: number, la: number, lo: number, m: number) => Math.hypot((lat - la) * 111e3, (lon - lo) * 111e3 * Math.cos((la * Math.PI) / 180)) <= m;
/** The rows of `sources` within `m` metres of any of `at` ([lat, lon]), in the first `frames` frames. */
function cut(file: string, to: string, sources: string[], at: [number, number][], m: number, frames = Infinity) {
  const all: { t: number; rows: unknown[][] }[] = JSON.parse(gunzipSync(readFileSync(join(rec, file))).toString());
  const kept = all.slice(0, frames).map((f) => ({ t: f.t, rows: f.rows.filter((r) => sources.includes(String(r[0]).split(':')[0]) && at.some(([la, lo]) => near(r[2] as number, r[3] as number, la, lo, m))) }));
  writeFileSync(join(out, to), gzipSync(JSON.stringify(kept)));
  console.log(to, kept.length, 'frames', kept.reduce((a, f) => a + f.rows.length, 0), 'rows');
}
cut('sydney-history-2026-12-07-0800.json.gz', 'sydney-rail-0800.json.gz', ['tfnsw-trains', 'tfnsw-metro', 'tfnsw-lightrail'], [[-33.8732, 151.2069]], 2500, 60);
cut('melbourne-history-2026-12-07-0800.json.gz', 'melbourne-rail-tram-0800.json.gz', ['tv-gtfsr-metro-train', 'tv-gtfsr-tram'], [[-37.8183, 144.9671]], 2000, 60);
// Central, Bondi Junction and Cronulla (stations.json's places), where Sydney Trains gives a train a new id
const ends: [number, number][] = [[-33.883882, 151.205829], [-33.891202, 151.248384], [-34.056252, 151.151542]];
for (const h of ['0800', '1700']) cut(`sydney-history-2026-12-07-${h}.json.gz`, `sydney-trains-ends-${h}.json.gz`, ['tfnsw-trains', 'tfnsw-metro'], ends, 4000);
if (!csv) process.exit(0);
const lines = readFileSync(csv, 'utf8').replace(/^﻿/, '').split(/\r?\n/), day = '2026-09-25';
writeFileSync(join(out, `com-pedestrian-hourly-${day}.csv`), [lines[0], ...lines.filter((l) => l.split(',')[1] === day)].join('\n') + '\n');
console.log(`com-pedestrian-hourly-${day}.csv`);
