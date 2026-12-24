// Whether two packed cities hold the same thing in every tile, read by the page's own decoder (web/src/engine/codec.ts).
//   npx tsx tools/bake/same_tiles.ts <old city folder> <new city folder> [part/parts]
// A mesh is the same when its triangles have the same corners, all twelve bytes of each, in the same order; the land of a ground
// tile may come in another order (tools/bake/slim.py), as may a far building tile's or the trees', which are compared as sets.
import { readFileSync, readdirSync } from 'node:fs'; import { gunzipSync } from 'node:zlib'; import { decodeHeight, decodeTile, settle } from '../../web/src/engine/codec.ts';
const [A, B, part = '1/1'] = process.argv.slice(2), [at, parts] = part.split('/').map(Number);
const un = (f: string) => { const b = gunzipSync(readFileSync(f)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length) as ArrayBuffer; };
const city = (d: string) => { const m = JSON.parse(readFileSync(d + '/meta.json', 'utf8')), h = decodeHeight(un(d + '/height.bin.gz'), m.gw, m.gh); return { d, m, H: Float32Array.from(h, (v) => v / 16) }; }, a = city(A), b = city(B);
const ms = [0, 0]; const read = (c: typeof a, k: string, f: string, w: number) => { const [tx, ty] = f.split('.')[0].split('_').map(Number), S = k === 'f' || k === 'l' ? 4000 : 1000, raw = un(`${c.d}/${k}/${f}`), t = performance.now(), { head, s } = decodeTile(raw); settle(head, s, tx * S + S / 2, -(ty * S + S / 2), c.H, c.m); ms[w] += performance.now() - t; return s; };
/** two hashes of rows of whole numbers, one that hears their order and one that does not */
const hash = (n: number, w: number, get: (i: number, j: number) => number) => { let o = 0, u = 0, v = 0; for (let i = 0; i < n; i++) { let x = 0x811c9dc5, y = 0x12345; for (let j = 0; j < w; j++) { const g = get(i, j); x = Math.imul(x ^ g, 0x01000193) ^ (x >>> 13); y = Math.imul(y + g, 0x9e3779b1) ^ (y >>> 15); } o = Math.imul(o ^ x, 0x01000193) + y | 0; u = (u + x) | 0; v = (v + Math.imul(y ^ x, 0x85ebca6b)) | 0; } return { ordered: `${n} ${o}`, set: `${n} ${u} ${v}` }; };
const mesh = (s: any, m: string) => { const p = s[m + 'p'], q = s[m + 'a'], I = s[m + 'i'], keep: number[] = [], key = (v: number) => `${p[v * 4]},${p[v * 4 + 1]},${p[v * 4 + 2]},${p[v * 4 + 3]},${q[v * 4]},${q[v * 4 + 1]},${q[v * 4 + 2]},${q[v * 4 + 3]}`, same = (x: number, y: number) => x === y || p[x * 4] === p[y * 4] && p[x * 4 + 2] === p[y * 4 + 2] && key(x) === key(y);
  for (let t = 0; t < I.length; t += 3) if (!same(I[t], I[t + 1]) && !same(I[t + 1], I[t + 2]) && !same(I[t], I[t + 2])) keep.push(t);
  return hash(keep.length, 24, (i, j) => { const v = I[keep[i] + ((j / 8) | 0)], c = j % 8; return c < 4 ? p[v * 4 + c] : q[v * 4 + c - 4]; }); };
let n = 0, bad = 0; for (const k of 'gfbmlt') for (const [i, f] of readdirSync(`${A}/${k}`).filter((f) => f.endsWith('.gz')).sort().entries()) {
  if (i % parts !== at - 1) continue; const x = read(a, k, f, 0), y = read(b, k, f, 1), wrong: string[] = []; n++;
  for (const m of ['b', 'o', 's', 'w', '']) if (x[m + 'i']) { const u = mesh(x, m), v = y[m + 'i'] ? mesh(y, m) : { ordered: '0 0', set: '0 0 0' }, loose = k === 'l' || m === 'b'; if (loose ? u.set !== v.set : u.ordered !== v.ordered) wrong.push('mesh ' + (m || 'whole')); }
  if (x.t) { const T = (s: any) => hash(s.t.length / 4, 7, (i, j) => j < 4 ? s.t[i * 4 + j] : (s['kqc'[j - 4]!]?.[i] ?? -1)).set; if (T(x) !== T(y)) wrong.push('trees'); }
  for (const e of ['l', 'info', 'hit']) if (x[e] && (!y[e] || Buffer.compare(Buffer.from(x[e].buffer), Buffer.from(y[e].buffer)))) wrong.push(e);
  if (wrong.length) { bad++; if (bad < 9) console.log(`${k}/${f}: ${wrong.join(', ')}`); }
}
console.log(`part ${part}: ${n} tiles, ${bad} differ; decoding ${ms.map((v) => v.toFixed(0)).join(' -> ')} ms`); process.exit(bad ? 1 : 0);
