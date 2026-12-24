// What a city's tiles would weigh in other forms and under other compressors, and how long each takes to decode (docs/performance/B-bake.md, item 4).
//   UV_THREADPOOL_SIZE=16 npx tsx tools/bake/codec_trial.ts <meshoptimizer's npm package, unpacked> <city folder> [transport] [out=<folder>]
// The city is one packed by slim.py. Forms: `now` as it is; `first` with the buildings' vertices in the order of first use and their indices
// written as LBT3 writes the ground's (the same triangles in the same order); `index` with meshoptimizer's index codec in place of that; `sequence`,
// its codec that keeps a triangle's corners as they were; `mesh` with its vertex codec (version 1, level 3) as well. All that the codecs do not take stays in planes.
// `transport` weighs only `now`, for a whole city. `out` writes some of each form's tiles, unzipped, for decode_trial.mjs to time in a browser.
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { promisify } from 'node:util'; import * as z from 'node:zlib';
import { decodeTile } from '../../web/src/engine/codec.ts'; import { decodeTrial } from './codec_trial_decode.ts';
const [pkg, city, ...opt] = process.argv.slice(2), transport = opt.includes('transport'), out = opt.find((o) => o.startsWith('out='))?.slice(4);
const { MeshoptEncoder: E } = await import(resolve(pkg, 'meshopt_encoder.js')), { MeshoptDecoder: D } = await import(resolve(pkg, 'meshopt_decoder.mjs')); await E.ready; await D.ready;
const gz = promisify(z.gzip), br = promisify(z.brotliCompress) as any, zs = promisify((z as any).zstdCompress) as any, C = z.constants as any;
const PACK: Record<string, (b: Buffer) => Promise<Buffer>> = {
  gzip: (b) => gz(b, { level: 9 }) as Promise<Buffer>, brotli: (b) => br(b, { params: { [C.BROTLI_PARAM_QUALITY]: 11, [C.BROTLI_PARAM_LGWIN]: 24, [C.BROTLI_PARAM_SIZE_HINT]: b.length } }), zstd: (b) => zs(b, { params: { [C.ZSTD_c_compressionLevel]: 19 } }),
};
const UN: Record<string, (b: Buffer) => Buffer> = { gzip: z.gunzipSync, brotli: z.brotliDecompressSync, zstd: (z as any).zstdDecompressSync };
type Sec = { t: string; n: number; c: number; b: Uint8Array }; const SIZE = (t: string) => +t[1];
const bytes = (a: any) => new Uint8Array(a.buffer, a.byteOffset, a.byteLength);
/** a tile's sections as the file holds them */
function open(b: Buffer) { const hl = b.readUInt32LE(4), head = JSON.parse(b.toString('utf8', 8, 8 + hl)), s: Record<string, Sec> = {}; for (const [k, [o, n, t, c]] of Object.entries<any>(head.s)) s[k] = { t, n, c, b: b.subarray(8 + hl + o, 8 + hl + o + n * SIZE(t)) }; delete head.s; return { head, s }; }
function shut(head: any, s: Record<string, Sec>): Buffer {
  const parts: Buffer[] = [], tab: any = {}; let at = 0; for (const [k, v] of Object.entries(s)) { tab[k] = [at, v.n, v.t, v.c]; const pad = -v.b.length & 3; parts.push(Buffer.from(v.b), Buffer.alloc(pad)); at += v.b.length + pad; }
  let h = Buffer.from(JSON.stringify({ ...head, s: tab })); h = Buffer.concat([h, Buffer.alloc(-h.length & 3, 32)]); const l = Buffer.alloc(8); l.write('LBT3', 0, 'latin1'); l.writeUInt32LE(h.length, 4); return Buffer.concat([l, h, ...parts]);
}
/* the planes codec.py writes */
const encI2 = (a: Int16Array, c: number) => { const n = a.length / c, o = new Uint8Array(a.length * 2); for (let j = 0; j < c; j++) for (let i = 0, p = 0; i < n; i++) { const v = a[i * c + j], d = ((v - p) << 16) >> 16, q = (d << 1) ^ (d >> 31); p = v; o[j * 2 * n + i] = q; o[(j * 2 + 1) * n + i] = q >> 8; } return o; };
const encU1 = (a: Uint8Array, c: number) => { const n = a.length / c, o = new Uint8Array(a.length); for (let j = 0; j < c; j++) for (let i = 0, p = 0; i < n; i++) { const v = a[i * c + j]; o[j * n + i] = v - p; p = v; } return o; };
const encH = (a: Uint32Array, w: number) => { const n = a.length, o = new Uint8Array(n * w); let next = 0; for (let i = 0; i < n; i++) { const d = next - a[i]; if (!d) next++; for (let k = 0; k < w; k++) o[k * n + i] = d >>> (8 * k); } return o; };
const PAIRS: Record<string, [string, string, string][]> = { g: [['bp', 'ba', 'bi'], ['op', 'oa', 'oi'], ['sp', 'sa', 'si']], f: [['bp', 'ba', 'bi'], ['op', 'oa', 'oi']], b: [['p', 'a', 'i']], m: [['p', 'a', 'i']], l: [['p', 'a', 'i']], t: [] };
/** vertices in the order the triangles first use them */
function first(p: Int16Array, a: Uint8Array, i: ArrayLike<number>) {
  const n = p.length / 4, to = new Int32Array(n).fill(-1), P = new Int16Array(p.length), A = new Uint8Array(a.length), I = new Uint32Array(i.length); let next = 0;
  for (let k = 0; k < I.length; k++) { let v = to[i[k]]; if (v < 0) { v = to[i[k]] = next++; for (let c = 0; c < 4; c++) { P[v * 4 + c] = p[i[k] * 4 + c]; A[v * 4 + c] = a[i[k] * 4 + c]; } } I[k] = v; }
  return { p: P.subarray(0, next * 4), a: A.subarray(0, next * 4), i: I, n: next };
}
function forms(k: string, raw: Buffer): Record<string, Buffer> {
  const { head, s } = open(raw), now = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length) as ArrayBuffer).s, F = { ...s }, X = { ...s }, Q = { ...s }, M = { ...s }, res: Record<string, Buffer> = { now: raw };
  for (const [p, a, i] of PAIRS[k] ?? []) {
    if (!now[i]?.length) continue; const v = first(now[p], now[a], now[i]), w = v.n < 65536 ? 2 : 4, n = v.i.length;
    F[p] = X[p] = Q[p] = { t: 'i2', n: v.p.length, c: 4, b: encI2(v.p, 4) }; F[a] = X[a] = Q[a] = { t: 'u1', n: v.a.length, c: 4, b: encU1(v.a, 4) }; F[i] = { t: 'h' + w, n, c: 1, b: encH(v.i, w) };
    const ix = E.encodeIndexBuffer(bytes(v.i), n, 4) as Uint8Array, sq = E.encodeIndexSequence(bytes(v.i), n, 4) as Uint8Array; X[i] = M[i] = { t: 'x' + w, n, c: ix.length, b: ix }; Q[i] = { t: 's' + w, n, c: sq.length, b: sq };
    const vp = E.encodeVertexBufferLevel(bytes(v.p), v.n, 8, 3, 1) as Uint8Array, va = E.encodeVertexBufferLevel(v.a, v.n, 4, 3, 1) as Uint8Array; M[p] = { t: 'v8', n: v.n, c: vp.length, b: vp }; M[a] = { t: 'v4', n: v.n, c: va.length, b: va };
  }
  if (k === 't' && s.tn) {   // trees in their strips, each a row of twelve bytes with its kind and chance, and its place and community beside
    const T = now.t as Int16Array, n = T.length / 4, o = Array.from({ length: n }, (_, i) => i).sort((x, y) => ((T[x * 4 + 2] + 32768) >> 8) - ((T[y * 4 + 2] + 32768) >> 8) || T[x * 4] - T[y * 4]), A = new Int16Array(n * 4), B = new Uint16Array(n * 2), R = new Uint16Array(n * 2);
    for (let i = 0; i < n; i++) { for (let c = 0; c < 4; c++) A[i * 4 + c] = T[o[i] * 4 + c]; B[i * 2] = now.k?.[o[i]] ?? 0; B[i * 2 + 1] = now.q?.[o[i]] ?? 0; R[i * 2] = o[i]; R[i * 2 + 1] = now.c?.[o[i]] ?? 0; }
    for (const d of ['tn', 'tx', 'tz', 'ty', 'th', 'tr', 'k', 'q', 'c']) delete M[d];
    for (const [q, a, size] of [['t', A, 8], ['kq', B, 4], ['rc', R, 4]] as const) { const e = E.encodeVertexBufferLevel(bytes(a), n, size, 3, 1) as Uint8Array; M[q] = { t: 'v' + size, n, c: e.length, b: e }; }
  }
  if (PAIRS[k]?.length) { if ('bml'.includes(k)) res.first = shut(head, F); res.index = shut(head, X); res.sequence = shut(head, Q); }
  if (PAIRS[k]) res.mesh = shut(head, M);
  return res;
}
/** each form read back: the same corners of the same triangles, a triangle's corners turned round at most (counted) */
let turned = 0, tris = 0;
function check(k: string, raw: Buffer, form: string, b: Buffer) {
  const ab = (x: Buffer) => x.buffer.slice(x.byteOffset, x.byteOffset + x.length) as ArrayBuffer, a = decodeTile(ab(raw)).s, c = decodeTrial(ab(b), D).s;
  for (const [p, q, i] of PAIRS[k]) {
    if (!a[i]?.length) continue; if (a[i].length !== c[i].length) throw new Error(`${form}: another number of triangles`); const key = (s: any, v: number) => `${s[p][v * 4]},${s[p][v * 4 + 1]},${s[p][v * 4 + 2]},${s[p][v * 4 + 3]},${s[q][v * 4]},${s[q][v * 4 + 1]},${s[q][v * 4 + 2]},${s[q][v * 4 + 3]}`;
    for (let t = 0; t < a[i].length; t += 3) {
      const x = [0, 1, 2].map((j) => key(a, a[i][t + j])), y = [0, 1, 2].map((j) => key(c, c[i][t + j])), same = x[0] === y[0] && x[1] === y[1] && x[2] === y[2]; if (form === 'mesh') tris++;
      if (!same) { if (form !== 'mesh' && form !== 'index' || ![1, 2].some((r) => x[0] === y[r] && x[1] === y[(r + 1) % 3] && x[2] === y[(r + 2) % 3])) throw new Error(`${k} ${form}: triangle ${t / 3} differs`); if (form === 'mesh') turned++; }
    }
  }
  if (k === 't' && a.t) { for (let i = 0; i < a.t.length; i++) if (a.t[i] !== c.t[i]) throw new Error('trees differ'); for (const q of ['k', 'q', 'c']) if (a[q]) for (let i = 0; i < a[q].length; i++) if (a[q][i] !== c[q][i]) throw new Error('trees differ'); }
}
const mb = (n: number) => (n / 1e6).toFixed(2).padStart(8), all: Record<string, Record<string, number>> = {};
for (const k of 'gfbmltp') {
  let names: string[]; try { names = readdirSync(`${city}/${k}`).filter((f) => f.endsWith('.gz')).sort(); } catch { continue; } const sum: Record<string, Record<string, number>> = {}, un: Record<string, number> = {}; let i = 0;
  await Promise.all(Array.from({ length: 24 }, async () => {
    while (i < names.length) {
      const at = i++, raw = z.gunzipSync(readFileSync(`${city}/${k}/${names[at]}`)), F = transport ? { now: raw } : forms(k, raw);
      for (const [f, b] of Object.entries(F)) {
        if (f !== 'now') check(k, raw, f, b); if (out) { mkdirSync(`${out}/${f}/${k}`, { recursive: true }); writeFileSync(`${out}/${f}/${k}/${names[at].replace('.gz', '')}`, b); }
        const S = (sum[f] ??= { raw: 0, gzip: 0, brotli: 0, zstd: 0 }); S.raw += b.length;
        await Promise.all(Object.entries(PACK).map(async ([c, pack]) => { const p = await pack(b); S[c] += p.length; if (!transport) { let best = Infinity; for (let r = 0; r < 3; r++) { const t = performance.now(); UN[c](p); best = Math.min(best, performance.now() - t); } un[`${f} ${c}`] = (un[`${f} ${c}`] ?? 0) + best; } }));
      }
    }
  }));
  for (const [f, S] of Object.entries(sum)) { console.log(`${k} ${String(names.length).padStart(5)} ${f.padEnd(9)} raw${mb(S.raw)}  gzip${mb(S.gzip)}  brotli${mb(S.brotli)}  zstd${mb(S.zstd)} MB${transport ? '' : `   unpack ms ${Object.keys(PACK).map((c) => un[`${f} ${c}`].toFixed(1).padStart(6)).join(' ')}`}`); for (const [c, v] of Object.entries(S)) (all[f] ??= {})[c] = (all[f][c] ?? 0) + v; }
}
if (transport) console.log('all', Object.entries(all.now).map(([c, v]) => `${c}${mb(v)}`).join('  '));
if (tris) console.log(`mesh, index: ${turned} of ${tris} triangles come back with their corners turned round`);
