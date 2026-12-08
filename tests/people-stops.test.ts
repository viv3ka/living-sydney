// A pulse may start at any node city/stations.json lists that the bake marks in byte 6, a stop's and a wharf's as well as a
// station's (the contract's amendments from wave 2, "A station's nodes are marked"). The fixture's link 17 ends at a station's
// node, link 18 starts at a stop's and link 19 ends at a wharf's.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { readPTile } from '../shared/movement/ptile.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const dec = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer), tile = readPTile(dec.s, 0, 0);

describe('pulses at every marked node a station, stop or wharf lists', () => {
  it('send people out from a stop\'s node and a wharf\'s as from a station\'s', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const links = tile.links(), at = (id: number) => links.findIndex((l) => l.id === id);
    const [s17, s18, s19] = [at(17), at(18), at(19)].map((i) => tile.link(i));
    expect([s17.nodes[1], s18.nodes[0], s19.nodes[1]]).toEqual(['station', 'stop', 'wharf']);
    const stations = [{ id: 'station', nodes: [s17.ends[1]] }, { id: 'stop', nodes: [s18.ends[0]] }, { id: 'wharf', nodes: [s19.ends[1]] }];
    const T0 = Date.parse('2026-12-08T13:05:00+11:00');
    for (const [k, link, dir] of [['station', at(17), -1], ['stop', at(18), 1], ['wharf', at(19), -1]] as const) {
      const p = new People({ movement: null, stations }); p.at = T0;
      (p as any).denAt = T0; (p as any).denWall = 1; p.reading = { pulses: [{ station: k, t: T0 + 5000, n: 200, why: `off at the ${k}` }] };
      p.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
      const Q = p.tileOf('p:0_0')!.plan, out = Q.streams.filter((st) => st.link === link && st.mode === 'walk' && st.dir === dir);
      expect(out.length, k).toBeGreaterThan(0);
      let people = 0; for (const st of out) people += (Q.dyn[st.i * 8 + 5] * Q.dyn[st.i * 8 + 6] * st.speed) / st.gap;
      expect(people, k).toBeCloseTo(200, 3);
      expect(p.crowdsOn('p:0_0', link, T0 + 5000 + 60e3), k).toEqual([`off at the ${k}`]);
    }
  });

  it('start none at a node no entry lists, marked or not', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const T0 = Date.parse('2026-12-08T13:05:00+11:00'), p = new People({ movement: null, stations: [{ id: 'elsewhere', nodes: [123456789] }] }); p.at = T0;
    (p as any).denAt = T0; (p as any).denWall = 1; p.reading = { pulses: [{ station: 'elsewhere', t: T0 + 5000, n: 200, why: 'x' }] };
    p.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
    const Q = p.tileOf('p:0_0')!.plan; for (const st of Q.streams) expect(Q.dyn[st.i * 8 + 5]).toBe(0);
  });
});
