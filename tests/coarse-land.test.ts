import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs'; import { gunzipSync } from 'node:zlib';
import { decodeTile, settle } from '../web/src/engine/codec.ts';
import { coarseHeights, half16, landHeights, square, squaresUnder } from '../web/src/engine/heights.ts';

const F = new URL('fixtures/slim/', import.meta.url), un = (f: string) => { const b = gunzipSync(readFileSync(new URL(f, F))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; };
const m = JSON.parse(readFileSync(new URL('meta.json', F), 'utf8')), whole = landHeights(un('height.bin.gz'), m.gw, m.gh);
const raw = (w: number, h: number, at: (c: number, r: number) => number) => { const a = new Int16Array(w * h); for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) a[r * w + c] = Math.round(at(c, r) * 16); return a.buffer; };   // decodeHeight takes plain int16 too
const coarse = () => coarseHeights(raw((m.gw - 1) / 4 + 1, (m.gh - 1) / 4 + 1, (c, r) => whole.metres[r * 4 * m.gw + c * 4]), m.gw, m.gh, 4);
const tile = (k: string, land: Float32Array) => { const S = k === 'f' ? 4000 : 1000, { head, s } = decodeTile(un(`new/${k}/0_0.bin.gz`)); settle(head, s, S / 2, -S / 2, land, m); return s; };

describe('the land in parts (coarseLand)', () => {
  it('keeps every fourth height as it is, and lays the rest on the coarse cells\' triangles', () => {
    const { metres, tex } = coarse(); let bad = 0; for (let r = 0; r < m.gh; r += 4) for (let c = 0; c < m.gw; c += 4) if (metres[r * m.gw + c] !== whole.metres[r * m.gw + c]) bad++; expect(bad).toBe(0);
    const f = coarseHeights(new Int16Array([0, 160, 320, 800]).buffer, 5, 5, 4); expect([...f.metres.slice(0, 5)]).toEqual([0, 2.5, 5, 7.5, 10]); expect(f.metres[2 * 5 + 2]).toBe(15); expect(f.metres[4 * 5 + 2]).toBe(35); expect(f.metres[3 * 5 + 3]).toBe(32.5);   // the diagonal runs from the south-east corner to the north-west
    expect(f.tex[0]).toBe(half16(320)); expect(f.tex[4 * 5 + 4]).toBe(half16(160)); expect(tex.length).toBe(whole.tex.length);
  });
  it('stands a far tile exactly where all the heights do', () => { const a = tile('f', coarse().metres), b = tile('f', whole.metres); for (const k of Object.keys(b)) expect(a[k], k).toEqual(b[k]); });
  it('stands near ground and trees exactly, once the squares under them are in', () => {
    for (const k of ['g', 't']) {
      const { head, s } = decodeTile(un(`new/${k}/0_0.bin.gz`)), land = coarse().metres, under = squaresUnder(m, head, s, 500, -500); expect(under).toContain('0_0');
      for (const q of under) { const [c, r, w, h] = square(m, ...(q.split('_').map(Number) as [number, number]))!; for (let j = r; j < r + h; j++) land.set(whole.metres.subarray(j * m.gw + c, j * m.gw + c + w), j * m.gw + c); }
      const a = tile(k, land), b = tile(k, whole.metres); for (const n of Object.keys(b)) expect(a[n], k + n).toEqual(b[n]);
    }
  });
  it('cuts squares at the edge of the grid', () => {
    const g = { gx0: -87000, gn0: -26000, gw: 3361, gh: 1793, cell: 31.25 };
    expect(square(g, -22, -7)).toEqual([0, 0, 97, 65]); expect(square(g, 0, 0)).toEqual([2784, 832, 129, 129]); expect(square(g, 4, 0)).toEqual([3296, 832, 65, 129]); expect(square(g, 5, 0)).toBeNull(); expect(square(g, -23, 0)).toBeNull();
  });
  it('asks for a neighbour\'s square where something laid in a tile reaches past its edge', () => {
    const g = { gx0: -8000, gn0: -8000, gw: 513, gh: 513, cell: 31.25 }, p = new Int16Array([8000, 0, 0, 0, 8010, 0, 0, 0]);
    expect(squaresUnder(g, {}, {}, 3500, -500)).toEqual(['0_0']); expect(squaresUnder(g, { y: { op: [1, 0] } }, { op: p }, 3500, -500)).toEqual(['0_0', '1_0']);
  });
});
