// Each named park's people at rest at the sheets' moments, by the page's own model, over a city's s tiles:
//   esbuild tools/dev/rest-figures.ts --bundle --platform=node --format=esm --outfile=<x.mjs>
//   node <x.mjs> <city> <time zone> <lat> <lon> <name regex>... > figures.json
import { readFileSync, readdirSync } from 'node:fs'; import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../../web/src/engine/codec.ts'; import * as R from '../../web/src/engine/rest-plan.ts';
const [dir, tz, lat, lon, ...names] = process.argv.slice(2);
const file = JSON.parse(readFileSync(dir + '/rest.json', 'utf8')), best = new Map<string, any>();
for (const f of readdirSync(dir + '/s')) {
  const m = f.match(/^(-?\d+)_(-?\d+)\.bin\.gz$/); if (!m) continue;
  const b = gunzipSync(readFileSync(`${dir}/s/${f}`)), { head, s } = decodeTile(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
  const t = R.readSTile(s, head, +m[1], +m[2]);
  for (const p of t.parks) if (p.name && names.some((n) => new RegExp(n).test(p.name))) best.set(p.name + '#' + p.id, p);
}
const at = { sun: '2026-12-13T14:00:00+11:00', noon: '2026-12-15T12:30:00+11:00', eve: '2026-12-15T19:30:00+11:00', dusk: '2026-12-15T21:15:00+11:00', satpeak: '2026-12-12T15:00:00+11:00' };
const out: Record<string, any> = {};
for (const [k, p] of best) {
  const row: Record<string, any> = { area_ha: +(p.area / 1e4).toFixed(1), cap: p.cap, kr: Math.round(p.kr), kj: Math.round(p.kj), basis: p.basis };
  for (const [w, iso] of Object.entries(at)) { const L = R.localIn(Date.parse(iso), tz); const mo = R.restMoment(file, L, null, +lat, +lon); row[w] = Math.round(R.peopleIn(p, file, mo)); }
  out[k] = row;
}
console.log(JSON.stringify(out, null, 1));
