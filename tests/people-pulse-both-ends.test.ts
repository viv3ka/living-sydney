// A link both of whose ends are one station's nodes (a platform's two ends, a stop's two sides) is left by both ways. The
// station's people are shared between its links once: such a link's share is split between its two ways, not taken by each
// (before, it drew twice its share: Tennis Centre 109% and Wentworth Park 102% of a ground's crowd).
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S0 = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, any>;
// the fixture's station link (16, nodes 210 and 211) marked a station's at both ends
const d = (S0.d as Uint8Array).slice(); d[16 * 8 + 6] = 1 | (1 << 2);
const S = { ...S0, d };
const T0 = Date.parse('2026-12-08T19:05:00+11:00');
const people = (pulse: { t: number; n: number; span?: number }) => {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 19, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null, stations: [{ id: 'S1', nodes: [210, 211] }] }) as any; p.at = T0;
  p.reading = { t: T0, day: 'weekday', school: true, sun: [5.7, 20.1], walk: {}, ride: {}, field: {}, pulses: [{ station: 'S1', why: 'off a train', ...pulse }] };
  p.denAt = T0; p.denWall = 1; p.add('p:0_0', 0, 0, S);
  const Q = p.tileOf('p:0_0').plan, way = Q.streams.filter((st: any) => st.link === 16 && st.mode === 'walk');
  return { Q, way };
};

describe('a link left by both ways at one station', () => {
  it('both ways are ways out', () => {
    const { way } = people({ t: T0 - 20e3, n: 100 });
    expect(new Set(way.map((st: any) => st.dir)).size).toBe(2);
  });

  it('carries a train\'s people once, split between its two ways', () => {
    const { Q, way } = people({ t: T0 - 20e3, n: 100 });
    // each stream's people: its pulse's density over its span, at its places' rate
    const n = way.reduce((t: number, st: any) => t + (Q.dyn[st.i * 8 + 5] * Q.dyn[st.i * 8 + 6] * st.speed) / st.gap, 0);
    expect(n).toBeCloseTo(100, 3);
  });

  it('carries a ground\'s crowd once, split between its two ways', () => {
    const span = 2100, none = people({ t: T0 - 20e3, n: 0 }), { Q, way } = people({ t: Math.round((T0 - 600e3) / 1000), n: 300, span });
    const n = way.reduce((t: number, st: any, k: number) => t + ((Q.dyn[st.i * 8] - none.Q.dyn[none.way[k].i * 8]) * span * st.speed) / st.gap, 0);
    expect(n).toBeCloseTo(300, 3);
  });
});
