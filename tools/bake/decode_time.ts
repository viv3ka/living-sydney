// How long a baked city's tiles take to unzip and to decode, kind by kind, with the page's own decoder (web/src/engine/codec.ts).
//   npx tsx tools/bake/decode_time.ts <city folder> [another ...]
// Each kind's tiles are gone through five times and the quickest pass is given; only one thread works.
import { readFileSync, readdirSync } from 'node:fs'; import { gunzipSync } from 'node:zlib'; import { decodeTile } from '../../web/src/engine/codec.ts';
const KINDS = 'gfbmltp', dirs = process.argv.slice(2);
for (const k of KINDS) for (const d of dirs) {
  let files: Buffer[]; try { files = readdirSync(`${d}/${k}`).filter((f) => f.endsWith('.gz')).map((f) => readFileSync(`${d}/${k}/${f}`)); } catch { continue; }
  if (!files.length) continue; let un = Infinity, de = Infinity, worst = 0, bytes = 0;
  for (let r = 0; r < 5; r++) {
    let t = performance.now(); const raw = files.map((f) => { const b = gunzipSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; }); un = Math.min(un, performance.now() - t);
    let sum = 0, top = 0; bytes = 0; for (const b of raw) { t = performance.now(); const { s } = decodeTile(b); const ms = performance.now() - t; sum += ms; top = Math.max(top, ms); for (const a of Object.values(s)) bytes += a.byteLength; } if (sum < de) { de = sum; worst = top; }
  }
  console.log(`${k} ${d.padEnd(24)} ${String(files.length).padStart(5)} tiles  ${(bytes / 1e6).toFixed(2).padStart(7)} MB decoded  unzip ${un.toFixed(1).padStart(6)} ms  decode ${de.toFixed(1).padStart(6)} ms  a tile ${(de / files.length).toFixed(3)}  worst ${worst.toFixed(2)}`);
}
