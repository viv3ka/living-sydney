// A reading carries a pulse for every vehicle that came to rest in the last quarter hour (360 to 400 in L's readings), and
// a tile's densities are worked out with every one of them. Each tile keeps its ways out of a marked node by node, so that
// a pulse whose nodes are not in the tile costs a lookup, and one whose nodes are counts its links across the tiles by
// lookups too: never a walk over every stream of every tile for every pulse.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, unknown>;
const T0 = Date.parse('2026-12-08T13:05:00+11:00'), KEYS = ['p:a', 'p:b', 'p:c', 'p:d'];
const far = Array.from({ length: 50 }, (_, k) => ({ id: `F${k}`, nodes: [900000000 + k] }));
const setup = () => {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null, stations: [{ id: 'S1', nodes: [211] }, ...far] }) as any; p.at = T0;
  p.reading = { t: T0, day: 'weekday', school: true, sun: [5.7, 20.1], walk: {}, ride: {}, field: {}, pulses: [...far.map((f) => ({ station: f.id, t: T0 - 20e3, n: 200, why: 'elsewhere' })), { station: 'S1', t: T0 - 20e3, n: 200, why: 'off a train' }] };
  p.denAt = T0; p.denWall = 1; for (const k of KEYS) p.add(k, 0, 0, S);
  // count every visit to a stream of any tile's plan
  let visits = 0;
  for (const t of p.tiles.values()) t.plan.streams = new Proxy(t.plan.streams, { get(o, k, r) { if (typeof k === 'string' && /^\d+$/.test(k)) visits++; return Reflect.get(o, k, r); } });
  return { p, n: () => visits, reset: () => { visits = 0; } };
};

describe('pulses, found by node', () => {
  it('cost a tile\'s pass a few walks over its own streams, however many pulses there are elsewhere', () => {
    const { p, n, reset } = setup(), t = p.tileOf('p:a'), streams = t.plan.streams.length;
    reset(); p.writeTile(t, T0, t.plan.dyn.slice());
    expect(n()).toBeLessThanOrEqual(6 * streams);
  });

  it('still share a pulse between the links leaving its nodes in every loaded tile', () => {
    const { p } = setup(), t = p.tileOf('p:a'), into = t.plan.dyn.slice(); p.writeTile(t, T0, into);
    const outs = p.leaving(t, new Set([211])) as { i: number; link: number; share: number; gap: number; speed: number }[];
    expect(outs.length).toBeGreaterThan(0);
    // the same links in each of the four copies of the tile: the train's 200 shared between all of them
    const links = 4 * new Set(outs.map((st) => st.link)).size;
    for (const st of outs) {
      const n = (200 / links) * st.share, span = Math.max(90, (n * st.gap) / (0.85 * st.speed));
      expect(into[st.i * 8 + 5]).toBeCloseTo((n * st.gap) / (span * st.speed), 6); expect(into[st.i * 8 + 6]).toBeCloseTo(span, 4);
    }
  });
});
