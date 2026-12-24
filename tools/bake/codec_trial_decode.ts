/** Decodes the trial forms codec_trial.ts writes: sections in meshoptimizer's codecs by its decoder, all others by the page's own. Not used by the page. */
import { decodeTile, type Sections } from '../../web/src/engine/codec.ts';
type Mesh = { decodeVertexBuffer(t: Uint8Array, n: number, size: number, b: Uint8Array): void; decodeIndexBuffer(t: Uint8Array, n: number, size: number, b: Uint8Array): void; decodeIndexSequence(t: Uint8Array, n: number, size: number, b: Uint8Array): void };
export function decodeTrial(buf: ArrayBuffer, D: Mesh): { head: any; s: Sections } {
  const hl = new DataView(buf).getUint32(4, true), src = new Uint8Array(buf), o = 8 + hl, head = JSON.parse(new TextDecoder().decode(src.subarray(8, o))), mine: [string, any][] = Object.entries<any>(head.s).filter(([, v]) => /^[vxs]/.test(v[2]));
  if (!mine.length) return decodeTile(buf);
  // the page's decoder reads the head itself, so the sections it does not know are taken out of the head it is given, written over the old one
  for (const [k] of mine) delete head.s[k]; src.fill(32, 8, o); src.set(new TextEncoder().encode(JSON.stringify(head)), 8); const { head: H, s } = decodeTile(buf);
  for (const [k, [off, n, t, len]] of mine) {
    const w = +t[1], from = src.subarray(o + off, o + off + len), to = new ArrayBuffer(n * w), u = new Uint8Array(to);
    if (t[0] === 'v') D.decodeVertexBuffer(u, n, w, from); else if (t[0] === 'x') D.decodeIndexBuffer(u, n, w, from); else D.decodeIndexSequence(u, n, w, from);
    s[k] = t[0] === 'v' ? (k === 'kq' || k === 'rc' ? new Uint16Array(to) : w === 8 ? new Int16Array(to) : u) : w === 2 ? new Uint16Array(to) : new Uint32Array(to);
  }
  if (s.kq) {   // trees, back in the page's order
    const { t, kq, rc } = s, n = kq.length / 2, T = new Int16Array(n * 4), K = new Uint16Array(n), Q = new Uint16Array(n), C = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const a = rc[i * 2]; T[a * 4] = t[i * 4]; T[a * 4 + 1] = t[i * 4 + 1]; T[a * 4 + 2] = t[i * 4 + 2]; T[a * 4 + 3] = t[i * 4 + 3]; K[a] = kq[i * 2]; Q[a] = kq[i * 2 + 1]; C[a] = rc[i * 2 + 1]; }
    s.t = T; s.k = K; s.q = Q; s.c = C; delete s.kq; delete s.rc;
  }
  return { head: H, s };
}
