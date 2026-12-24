// How long codec_trial.ts's forms take to decode in a worker of a real browser, and its compressors to unpack on one quiet thread of Node.
//   [LB_CHROME=<Chrome's program>] node tools/bake/decode_trial.mjs <meshoptimizer's npm package, unpacked> <codec_trial's out folder> [another ...]
// Every tile is decoded PASSES times over and the quickest pass of a kind counts, the forms taking turns; the first is thrown away, for the JIT.
import { createServer } from 'node:http'; import { readFileSync, readdirSync } from 'node:fs'; import { resolve } from 'node:path'; import * as z from 'node:zlib'; import { build } from 'esbuild'; import { chromium } from 'playwright';
const [pkg, ...dirs] = process.argv.slice(2), PASSES = 12, here = import.meta.dirname, C = z.constants;
const { outputFiles: [js] } = await build({ stdin: { resolveDir: here, loader: 'ts', contents: `
  import { decodeTile } from '../../web/src/engine/codec.ts'; import { decodeTrial } from './codec_trial_decode.ts'; import { MeshoptDecoder as D } from ${JSON.stringify(resolve(pkg, 'meshopt_decoder.mjs'))};
  onmessage = async (e) => { await D.ready; const { sets } = e.data, best = sets.map(() => Infinity);
    for (let r = 0; r <= ${PASSES}; r++) for (let i = 0; i < sets.length; i++) { const { form, tiles } = sets[i], own = tiles.map((b) => b.slice(0)); let t = performance.now(); for (const b of own) form === 'now' || form === 'first' ? decodeTile(b) : decodeTrial(b, D); t = performance.now() - t; if (r) best[i] = Math.min(best[i], t); }
    postMessage(best); };` }, bundle: true, format: 'esm', write: false, target: 'es2022' });
const read = (d, f, k) => readdirSync(`${d}/${f}/${k}`).sort().map((n) => readFileSync(`${d}/${f}/${k}/${n}`));
const pack = (bs) => { let o = 0; const out = Buffer.alloc(bs.reduce((s, b) => s + 4 + b.length, 0)); for (const b of bs) { out.writeUInt32LE(b.length, o); b.copy(out, o + 4); o += 4 + b.length; } return out; };
const server = createServer((q, r) => { const u = new URL(q.url, 'http://x'); r.setHeader('cross-origin-opener-policy', 'same-origin'); r.setHeader('cross-origin-embedder-policy', 'require-corp');   // isolated, for a finer clock
  if (u.pathname === '/w.js') { r.setHeader('content-type', 'text/javascript'); r.end(js.contents); } else if (u.pathname === '/t') r.end(pack(read(dirs[+u.searchParams.get('d')], u.searchParams.get('f'), u.searchParams.get('k')))); else { r.setHeader('content-type', 'text/html'); r.end('<!doctype html>'); } });
await new Promise((ok) => server.listen(0, '127.0.0.1', ok)); const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ executablePath: process.env.LB_CHROME || undefined }), page = await browser.newPage(); await page.goto(base);
try {
  for (const [d, dir] of dirs.entries()) for (const k of 'gfbmlt') {
    const forms = readdirSync(dir).filter((f) => { try { return readdirSync(`${dir}/${f}/${k}`).length; } catch { return false; } }).sort((a, b) => (b === 'now') - (a === 'now'));
    const ms = await page.evaluate(async ({ d, k, forms }) => {
      const sets = await Promise.all(forms.map(async (form) => { const b = await (await fetch(`/t?d=${d}&f=${form}&k=${k}`)).arrayBuffer(), v = new DataView(b), tiles = []; for (let o = 0; o < b.byteLength;) { const n = v.getUint32(o, true); tiles.push(b.slice(o + 4, o + 4 + n)); o += 4 + n; } return { form, tiles }; }));
      const w = new Worker('/w.js', { type: 'module' }); return await new Promise((ok, no) => { w.onerror = (e) => no(new Error(e.message)); w.onmessage = (e) => { ok(e.data); w.terminate(); }; w.postMessage({ sets }); });
    }, { d, k, forms });
    const un = {}; for (const f of forms) { const raw = read(dir, f, k), row = {}; for (const [c, zip, unzip] of [['gzip', (b) => z.gzipSync(b, { level: 9 }), z.gunzipSync], ['brotli', (b) => z.brotliCompressSync(b, { params: { [C.BROTLI_PARAM_QUALITY]: 9 } }), z.brotliDecompressSync], ['zstd', (b) => z.zstdCompressSync(b, { params: { [C.ZSTD_c_compressionLevel]: 19 } }), z.zstdDecompressSync]]) { if (f !== 'now' && f !== 'mesh') break; const p = raw.map(zip); let best = Infinity; for (let r = 0; r < 5; r++) { const t = performance.now(); p.forEach((b) => unzip(b)); best = Math.min(best, performance.now() - t); } row[c] = best; } un[f] = row; }
    forms.forEach((f, i) => console.log(`${dir.split(/[/-]/).pop().padEnd(7)} ${k} ${f.padEnd(9)} decode in the worker ${ms[i].toFixed(1).padStart(6)} ms${Object.keys(un[f]).length ? '   unpack ' + Object.entries(un[f]).map(([c, v]) => `${c} ${v.toFixed(1)}`).join('  ') : ''}`));
  }
} finally { await browser.close(); server.close(); }
