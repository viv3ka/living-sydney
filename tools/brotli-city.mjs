/**
 * Brotli beside the gzip of a baked city's files:   CITY=byron node tools/brotli-city.mjs [folder] [--threads=8]
 * Writes x.br next to every x.gz of web/public/<id>/city (or the folder given) at quality 11, where it is at least 2% smaller, and gives it the
 * .gz's own time. The server (server/src/main.ts, file) sends it to a browser that takes Brotli, and only while the two times agree: a bake that
 * writes a .gz anew leaves an old .br that is not used. The .gz files are not touched, so nothing else changes and the city's version stays. Files already done are passed over.
 */
import { readFileSync, readdirSync, renameSync, rmSync, statSync, utimesSync, writeFileSync } from 'node:fs'; import { join } from 'node:path'; import { fileURLToPath } from 'node:url'; import { availableParallelism } from 'node:os'; import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { brotliCompressSync, constants as z, gunzipSync } from 'node:zlib';
const sec = (f) => { try { return Math.floor(statSync(f).mtimeMs / 1000); } catch { return -1; } };
if (isMainThread) {
  const args = process.argv.slice(2), dir = args.find((a) => !a.startsWith('--')) ?? join(fileURLToPath(new URL('../web/public/', import.meta.url)), process.env.CITY || 'sydney', 'city'), n = +(args.find((a) => a.startsWith('--threads='))?.slice(10) ?? Math.max(1, availableParallelism() >> 1));
  const all = readdirSync(dir, { recursive: true }).filter((f) => f.endsWith('.gz')).map((f) => join(dir, f)), todo = all.filter((f) => sec(f.slice(0, -3) + '.br') !== sec(f)).sort((a, b) => statSync(b).size - statSync(a).size);
  const next = new Int32Array(new SharedArrayBuffer(4)), sum = { done: 0, kept: 0 }, t = Date.now(); console.log(`${dir}: ${all.length} files, ${todo.length} to do, ${n} threads`);
  await Promise.all(Array.from({ length: Math.min(n, todo.length) }, () => new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url), { workerData: { todo, next } }); w.on('message', (m) => { sum.done += m[0]; sum.kept += m[1]; }); w.on('error', no); w.on('exit', ok); })));
  let gz = 0, sent = 0, brs = 0; for (const f of all) { const g = statSync(f).size, b = f.slice(0, -3) + '.br'; gz += g; if (sec(b) === sec(f)) { sent += statSync(b).size; brs++; } else sent += g; }
  console.log(`${sum.done} compressed in ${((Date.now() - t) / 1000).toFixed(0)} s, ${sum.kept} worth keeping; ${brs} of ${all.length} have Brotli: ${(gz / 1e6).toFixed(1)} MB as gzip, ${(sent / 1e6).toFixed(1)} as sent (${((1 - sent / gz) * 100).toFixed(1)}% less)`);
} else {
  const { todo, next } = workerData; let done = 0, kept = 0;
  for (;;) {
    const i = Atomics.add(next, 0, 1); if (i >= todo.length) break; const f = todo[i], out = f.slice(0, -3) + '.br', g = readFileSync(f), raw = gunzipSync(g), at = statSync(f);
    const b = brotliCompressSync(raw, { params: { [z.BROTLI_PARAM_QUALITY]: 11, [z.BROTLI_PARAM_LGWIN]: 24, [z.BROTLI_PARAM_SIZE_HINT]: raw.length } }); done++;
    if (b.length < g.length * 0.98) { writeFileSync(out + '.part', b); utimesSync(out + '.part', Math.floor(at.atimeMs / 1000), Math.floor(at.mtimeMs / 1000)); renameSync(out + '.part', out); kept++; } else rmSync(out, { force: true });
  }
  parentPort.postMessage([done, kept]);
}
