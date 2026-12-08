// A link's way out of a node the bake marks (a station's, a stop's, a wharf's: byte 6) has room for the people off a vehicle
// and a ground's crowd whatever its week. Out of a station or a wharf: places as close as the smallest gap along it and
// across the band its people keep in, shared between the streams of one kind. Out of a stop, where a tram's or a bus's
// people fit a lane: one lane at twice the smallest gap, so that the figures up close reach as far as they did. The way in,
// and every other link, keep the gap their week gives them.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { MIN_GAP, KIND, WIDTH, band } from '../web/src/engine/people-plan.ts';
import { readPTile } from '../shared/movement/ptile.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, any>;
const T0 = Date.parse('2026-12-08T13:05:00+11:00');
const people = (stations: { id: string; nodes: number[] }[] = []) => {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null, stations }); p.at = T0; p.add('p:0_0', 0, 0, S); return p;
};
const tile = readPTile(S as any, 0, 0);
/** the mark of the node a stream's way starts at: 0 none, 1 a station, 2 a stop, 3 a wharf */
const mark = (link: number, dir: number) => (S.d[link * 8 + 6] >> ((dir > 0 ? 0 : 1) * 2)) & 3;
const out = (link: number, dir: number) => mark(link, dir) !== 0;

describe('the way out of a marked node', () => {
  it('out of a station or a wharf has places as close as the smallest gap, along and across, whatever its week', () => {
    const Q = people().tileOf('p:0_0')!.plan; let n = 0;
    for (const st of Q.streams) {
      if (st.mode !== 'walk' || !out(st.link, st.dir) || mark(st.link, st.dir) === 2) continue;
      const kind = tile.kind(st.link), width = S.d[st.link * 8 + 4] ? S.d[st.link * 8 + 4] / 4 : WIDTH[kind], oneway = ((S.d[st.link * 8 + 1] >> 2) & 1) === 1;
      const lanes = Math.floor(band(kind, width, 'walk', oneway).spread / MIN_GAP[KIND.walker]) + 1;
      const same = Q.streams.filter((x) => x.link === st.link && x.dir === st.dir && x.mode === 'walk' && x.kind === st.kind).length;
      // the gap is held to a whole number of places an hour, a multiple of sixteen: within a few per cent of the room's
      expect(st.gap, `link ${st.link} ${st.dir}`).toBeLessThanOrEqual(((MIN_GAP[st.kind] * same) / lanes) * 1.05); n++;
    }
    // the fixture's station (link 16) and wharf (18) each have a way out
    expect(n).toBeGreaterThanOrEqual(3);
  });

  it('out of a stop has one lane at twice the smallest gap, whatever its week and however wide the way', () => {
    const Q = people().tileOf('p:0_0')!.plan; let n = 0;
    for (const st of Q.streams) {
      if (st.mode !== 'walk' || mark(st.link, st.dir) !== 2) continue;
      const same = Q.streams.filter((x) => x.link === st.link && x.dir === st.dir && x.mode === 'walk' && x.kind === st.kind).length;
      // as close as that (a busy way's week may space its places closer still; the fixture's stop is on a quiet way)
      const r = st.gap / (2 * MIN_GAP[st.kind] * same);
      expect(r, `link ${st.link} ${st.dir}`).toBeGreaterThan(0.95); expect(r).toBeLessThan(1.05); n++;
    }
    // the fixture's stop (link 17) has a way out
    expect(n).toBeGreaterThanOrEqual(1);
  });

  it('only the way out: the way in to the wharf keeps the gap its week gives it', () => {
    const Q = people().tileOf('p:0_0')!.plan, into = Q.streams.filter((st) => st.link === 18 && st.dir > 0 && st.kind === KIND.walker);
    expect(out(18, 1)).toBe(false); expect(out(18, -1)).toBe(true);
    for (const st of into) expect(st.gap).toBeGreaterThan(MIN_GAP[KIND.walker] * 4);
  });

  it('holds a bus\'s 30 people in the page\'s 90 s and a tram\'s 60 in under three minutes, where the week alone stretched 60 over 26', () => {
    const spanOf = (n: number) => {
      const p = people([{ id: 'stop', nodes: [220] }]);
      p.reading = { t: T0, day: 'weekday', school: true, sun: [5.7, 20.1], walk: {}, ride: {}, field: {}, pulses: [{ station: 'stop', t: T0, n, why: 'off a tram' }] } as any;
      (p as any).denAt = T0; (p as any).denWall = 1; p.drop('p:0_0'); p.add('p:0_0', 0, 0, S);
      const Q = p.tileOf('p:0_0')!.plan, way = Q.streams.filter((st) => st.link === 17 && st.dir > 0 && st.mode === 'walk');
      expect(way.length).toBeGreaterThan(0);
      for (const st of way) expect(Q.dyn[st.i * 8 + 5]).toBeGreaterThan(0);
      return Math.max(...way.map((st) => Q.dyn[st.i * 8 + 6]));
    };
    expect(spanOf(30)).toBe(90); expect(spanOf(60)).toBeLessThan(180);
  });
});
