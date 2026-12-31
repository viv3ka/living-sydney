import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it } from 'vitest';
import { decodeHeight, decodeTile, settle, settles, shuffle } from '../web/src/engine/codec.ts';

// The fixture holds the same tiles as LBT2 (old) and LBT3 (new, shuffled), written by the bake's code (tools/bake/slim_fixture.py)
const F = new URL('./fixtures/slim/', import.meta.url), un = (f: string) => { const b = gunzipSync(readFileSync(new URL(f, F))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; };
const m = JSON.parse(readFileSync(new URL('meta.json', F), 'utf8')), metres = Float32Array.from(decodeHeight(un('height.bin.gz'), m.gw, m.gh), (v) => v / 16);
const read = (d: string, k: string) => { const { head, s } = decodeTile(un(`${d}/${k}/0_0.bin.gz`)), S = k === 'f' ? 4000 : 1000; settle(head, s, S / 2, -S / 2, metres, m); return s; };
const corners = (s: any, n: string) => { const out: string[] = []; for (let t = 0; t < s[n + 'i'].length; t += 3) out.push([0, 1, 2].map((k) => { const v = s[n + 'i'][t + k] * 4; return [...s[n + 'p'].slice(v, v + 4), ...s[n + 'a'].slice(v, v + 4)].join(); }).join(' ')); return out; };

describe('tiles that leave out what the page can work out (LBT3)', () => {
  it.each(['g', 'f'])('puts the ground back to the bit: %s', (k) => {
    const a = read('old', k), b = read('new', k);
    expect(corners(b, 'o')).toEqual(corners(a, 'o')); expect(corners(b, 'b').sort()).toEqual(corners(a, 'b').sort()); if (k === 'g') expect(corners(b, 's')).toEqual(corners(a, 's'));
    expect(b.bp.length).toBeLessThan(a.bp.length / 3);
  });
  // the page reads the simulated cars' lanes from the road ribbons, in the worker unless their heights are still to be put back (tile.worker.ts)
  it('says when the roads must wait for settle()', () => { expect(settles(decodeTile(un('new/g/0_0.bin.gz')).head)).toBe(true); expect(settles(decodeTile(un('old/g/0_0.bin.gz')).head)).toBe(false); });
  it('puts the trees back in their order, with all that is known of each', () => { const a = read('old', 't'), b = read('new', 't'); for (const k of ['t', 'k', 'q', 'c', 'l']) expect(b[k], k).toEqual(a[k]); expect(Object.keys(b).sort()).toEqual(Object.keys(a).sort()); });
  it('shuffles trees that come without an order, and loses none', () => {
    const row = (s: any) => Array.from(s.k as Uint16Array, (_, i) => [...s.t.slice(i * 4, i * 4 + 4), s.k[i], s.q[i], s.c[i]].join()), a = row(read('old', 't')), b = row(read('shuffled', 't'));
    expect(b).not.toEqual(a); expect(b.sort()).toEqual(a.sort()); expect([...shuffle(5200)].sort((x, y) => x - y)).toEqual(Array.from({ length: 5200 }, (_, i) => i));
  });
  it('leaves an LBT2 tile alone and refuses one it does not know', () => {
    const buf = un('old/g/0_0.bin.gz'), { head, s } = decodeTile(buf), was = s.op.slice(); settle(head, s, 500, -500, metres, m); expect(s.op).toEqual(was);
    new Uint8Array(buf)[3] = 0x34; expect(() => decodeTile(buf)).toThrow('unknown tile format');
  });
});
