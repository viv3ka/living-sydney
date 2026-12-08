/** Cut the present hour's test fixtures (tests/fixtures/hour/README.md) from the recordings and downloads they come from:
 *
 *    npx tsx tools/movement/hour_fixtures.ts <recorded dir> [<com-pedestrian-hourly csv>]
 *
 *  Nothing here asks any provider. */
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { join } from 'node:path';
import { loadRecorded } from './_recorded.ts';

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
// Sydney's trains on the morning of 8 December, with their report times and lines: every frame, every train, and of each only
// what the arrivals read of a train (its cars among them; no stop, status or occupancy: Sydney Trains gives none). A report stands in the feed for
// several frames, so each is kept once, with the frames it stood in (`trainFrames` in tests/hour-round4.test.ts reads it back).
{
  const file = 'sydney-snapshots-2026-12-08-0745.jsonl.gz', to = 'sydney-trains-snapshots-0745.json.gz';
  const frames = gunzipSync(readFileSync(join(rec, file))).toString().split('\n').filter((l) => l.trim()).map((l) => JSON.parse(l) as { t: number; up: Record<string, any>[] });
  const ids: string[] = [], kinds: string[] = [], labels: string[] = [], lines: string[] = [], index = (l: string[], v: string) => { const i = l.indexOf(v); return i >= 0 ? i : l.push(v) - 1; };
  // [id, kind, label, line, cars (0 where not given), lat, lon, report time, first frame, last frame]: a report seen again in the next frame lengthens its row
  const rows: (string | number)[][] = [], open = new Map<string, (string | number)[]>();
  frames.forEach((f, i) => { for (const e of f.up) { if (e.source !== 'tfnsw-trains') continue;
    const key = `${e.id}|${e.kind}|${e.lat}|${e.lon}|${e.t}|${e.label}|${e.props?.line}|${e.props?.cars}`, o = open.get(key);
    if (o && o[9] === i - 1) { o[9] = i; continue; }
    const r = [index(ids, e.id), index(kinds, e.kind), index(labels, e.label), index(lines, e.props?.line ?? ''), e.props?.cars ?? 0, e.lat, e.lon, e.t, i, i]; rows.push(r); open.set(key, r); } });
  writeFileSync(join(out, to), gzipSync(JSON.stringify({ t: frames.map((f) => f.t), ids, kinds, labels, lines, rows }), { level: 9 }));
  console.log(to, frames.length, 'frames', rows.length, 'reports');
}
// Each city's trains in each recording, for the hold's test (tests/hour-round5.test.ts): every frame, every train of the city's
// train feeds, of each only what the arrivals read of a train, as `loadRecorded` gives it (a history row's report time is the
// first frame its place appeared in, as the server's store would have it; its line and cars are not kept there). Each report
// once, with the frames it stood in, and its feed.
for (const [city, feeds] of [['sydney', ['tfnsw-trains']], ['melbourne', ['tv-gtfsr-metro-train', 'tv-gtfsr-vline']]] as const)
  for (const [file, to] of [[`${city}-history-2026-12-07-0800.json.gz`, `${city}-trains-2026-12-07-0800.json.gz`], [`${city}-history-2026-12-07-1700.json.gz`, `${city}-trains-2026-12-07-1700.json.gz`],
    ...(city === 'melbourne' ? [[`${city}-snapshots-2026-12-08-0745.jsonl.gz`, `${city}-trains-snapshots-0745.json.gz`]] : [])]) {
    const frames = loadRecorded(join(rec, file)).frames, sources: string[] = [], ids: string[] = [], kinds: string[] = [], labels: string[] = [], lines: string[] = [];
    const index = (l: string[], v: string) => { const i = l.indexOf(v); return i >= 0 ? i : l.push(v) - 1; };
    // [source, id, kind, label, line, cars (0 where not given), lat, lon, report time, first frame, last frame]
    const rows: (string | number)[][] = [], open = new Map<string, (string | number)[]>();
    frames.forEach((f, i) => { for (const e of f.entities) { if (!(feeds as readonly string[]).includes(e.source)) continue;
      const line = String(e.props?.line ?? ''), cars = Number(e.props?.cars ?? 0), key = `${e.id}|${e.kind}|${e.lat}|${e.lon}|${e.t}|${e.label}|${line}|${cars}`, o = open.get(key);
      if (o && o[10] === i - 1) { o[10] = i; continue; }
      const r = [index(sources, e.source), index(ids, e.id), index(kinds, e.kind), index(labels, e.label), index(lines, line), cars, e.lat, e.lon, e.t, i, i]; rows.push(r); open.set(key, r); } });
    writeFileSync(join(out, to), gzipSync(JSON.stringify({ t: frames.map((f) => f.t), sources, ids, kinds, labels, lines, rows }), { level: 9 }));
    console.log(to, frames.length, 'frames', rows.length, 'reports');
  }
if (!csv) process.exit(0);
const lines = readFileSync(csv, 'utf8').replace(/^﻿/, '').split(/\r?\n/), day = '2026-09-25';
writeFileSync(join(out, `com-pedestrian-hourly-${day}.csv`), [lines[0], ...lines.filter((l) => l.split(',')[1] === day)].join('\n') + '\n');
console.log(`com-pedestrian-hourly-${day}.csv`);
