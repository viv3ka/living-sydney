// A ground's crowd (workstream L, 33ba407): a pulse with a `span`, people leaving the station from its time for that many
// seconds. The page adds them to the density of each stream leaving the station's nodes while the span lasts, as many as the
// stream holds at 0.85 to a place and no more; it keeps them past 900 s while the span lasts; it gives them no pulse of
// their own, so a train's people still come out among them; and the panel names the crowd while its people are on the link.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, unknown>;
const T0 = Date.parse('2026-12-08T19:05:00+11:00'), SPAN = 35 * 60;
type P = { station: string; t: number; n: number; span?: number; why: string };
const ground = (ago: number, n: number): P => ({ station: 'S1', t: Math.round((T0 - ago * 1000) / 1000), n, span: SPAN, why: 'going to the match, from the ground\'s capacity' });
const train = (n: number): P => ({ station: 'S1', t: T0 - 20e3, n, why: 'off a train' });
const people = (pulses: P[]) => {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 19, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null, stations: [{ id: 'S1', nodes: [211] }] }); p.at = T0;
  p.reading = { t: T0, day: 'weekday', school: true, sun: [5.7, 20.1], walk: {}, ride: {}, field: {}, pulses } as any;
  (p as any).denAt = T0; (p as any).denWall = 1; p.add('p:0_0', 0, 0, S); return p;
};
/** the streams leaving node 211, with their density, slope and pulse slot */
const out = (p: People) => {
  const Q = p.tileOf('p:0_0')!.plan, nodes = new Set([211]);
  return ((p as any).leaving(p.tileOf('p:0_0'), nodes) as { i: number; link: number; gap: number; speed: number; share: number }[])
    .map((st) => ({ st, den: Q.dyn[st.i * 8], slope: Q.dyn[st.i * 8 + 1], slot: Array.from(Q.dyn.subarray(st.i * 8 + 4, st.i * 8 + 7)) }));
};

describe('a ground\'s crowd', () => {
  it('is drawn 20 minutes into its span, spread over the span, as part of the streams\' density', () => {
    const none = out(people([])), now = out(people([ground(20 * 60, 300)]));
    expect(now.length).toBeGreaterThan(0);
    const links = new Set(now.map((x) => x.st.link)).size;
    now.forEach((x, k) => {
      const n = (300 / links) * x.st.share, c = (n * x.st.gap) / (SPAN * x.st.speed);
      expect(x.den - none[k].den).toBeCloseTo(c, 6); expect(x.slope).toBeCloseTo(none[k].slope, 9);
      // no pulse of its own
      expect(x.slot[0]).toBe(-1e4);
    });
  });

  it('holds what the links hold: a crowd too big for them is not stretched past its span', () => {
    const none = out(people([])), big = out(people([ground(10 * 60, 1e6)]));
    big.forEach((x, k) => expect(x.den).toBeCloseTo(Math.max(none[k].den, 0.85), 6));
  });

  it('comes and goes at its span\'s ends: a minute before it the slope rises; at its end it is gone', () => {
    const none = out(people([])), soon = out(people([ground(-30, 300)])), done = out(people([ground(SPAN + 1, 300)]));
    soon.forEach((x, k) => { expect(x.den).toBeCloseTo(none[k].den, 9); expect(x.slope).toBeGreaterThan(none[k].slope); });
    done.forEach((x, k) => { expect(x.den).toBeCloseTo(none[k].den, 9); expect(x.slope).toBeCloseTo(none[k].slope, 9); });
  });

  it('leaves the pulse slot to a train, whose people come out among the crowd', () => {
    const both = out(people([ground(20 * 60, 300), train(120)])), crowd = out(people([ground(20 * 60, 300)]));
    both.forEach((x, k) => { expect(x.slot[1]).toBeGreaterThan(0); expect(x.den).toBeCloseTo(crowd[k].den, 9); });
  });

  it('is named on a link it leaves by while its span lasts and its people walk the link', () => {
    const p = people([ground(20 * 60, 300)]), link = out(p)[0].st.link;
    expect(p.crowdsOn('p:0_0', link, T0)).toEqual(['going to the match, from the ground\'s capacity']);
    expect(p.crowdsOn('p:0_0', link, T0 + (SPAN - 20 * 60 + 3600) * 1000)).toEqual([]);
  });
});
