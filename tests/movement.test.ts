// People on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md): the groundwork every later workstream builds on.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../web/src/engine/codec.ts';
import { BASES, KEY_LIMIT, KINDS, people, readPTile, volumeCode, type PLink } from '../shared/movement/ptile.ts';

// The fixture tile was written by the bake's own codec (tools/bake/ptile_fixture.py) from hand-made links; expected.json is
// what tools/bake/ptile.py reads back from it, and tools/bake/tests/test_ptile.py checks the same file against the same tile.
const F = new URL('./fixtures/movement/', import.meta.url);
const raw = gunzipSync(readFileSync(new URL('p/0_0.bin.gz', F))), tile = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer);
const expected = JSON.parse(readFileSync(new URL('expected.json', F), 'utf8')) as { tile: [number, number]; links: PLink[] };

describe('p tiles', () => {
  const p = readPTile(tile.s, ...expected.tile), links = p.links();
  it('decode through the page\'s own decoder into the links the bake wrote, field by field', () => {
    expect(links.length).toBe(expected.links.length);
    for (let i = 0; i < links.length; i++) for (const k of Object.keys(expected.links[i]) as (keyof PLink)[]) expect(links[i][k], `link ${expected.links[i].id}: ${k}`).toEqual(expected.links[i][k]);
    expect(links).toEqual(expected.links);
  });
  it('carry every kind, crossing, node and basis of the contract', () => {
    expect(new Set(links.map((l) => l.kind))).toEqual(new Set(KINDS.slice(1)));
    expect(new Set(links.map((l) => l.crossing).filter(Boolean))).toEqual(new Set(['signalised', 'marked', 'unmarked']));
    expect(new Set(links.flatMap((l) => l.nodes))).toEqual(new Set([null, 'station', 'stop', 'wharf']));
    expect(new Set(links.flatMap((l) => [l.walkWeek!.basis, l.rideWeek!.basis]))).toEqual(new Set(BASES));
    expect(links.some((l) => l.ends.includes(KEY_LIMIT - 1)) && links.some((l) => l.id === KEY_LIMIT - 1)).toBe(true);
    expect(p.first[p.count]).toBe(tile.s.v.length / 4);
  });
  it('keep the head empty and the letters of a mesh unused', () => { expect(tile.head).toEqual({}); for (const k of ['p', 'a', 'i']) expect(tile.s[k]).toBeUndefined(); });
  it('refuse sections that are not a p tile', () => {
    expect(() => readPTile({ ...tile.s, e: new Uint16Array(4) }, 0, 0)).toThrow(/section e/);
    expect(() => readPTile({ ...tile.s, d: (tile.s.d as Uint8Array).subarray(8) }, 0, 0)).toThrow(/disagree/);
    const d = (tile.s.d as Uint8Array).slice(); d[0] = 0; expect(() => readPTile({ ...tile.s, d }, 0, 0)).toThrow(/kind 0/);
  });
  it('read volumes as the contract says: 5% a step, 255 about 300,000', () => {
    expect(people(0)).toBe(0); expect(people(255)).toBeGreaterThan(300_000); expect(people(255)).toBeLessThan(306_000);
    expect(people(101) / people(100)).toBeCloseTo(1.0507, 3);
    for (const l of expected.links) if (l.walkWeek) expect(volumeCode(people(l.walkWeek.volume))).toBe(l.walkWeek.volume);
  });
});
