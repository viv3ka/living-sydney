// The present hour's reading carries `until`, when it stops being true (workstream L, docs/active-travel/handoff-hour.md):
// past it the page draws the typical week, as if there were no reading. A reading without the field (made before
// 8 December) is drawn as before.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, unknown>;
// a Tuesday at 1:05 pm; the reading says Sunday, school out, three times the usual walking and riding, and a crowd off a train
const T0 = Date.parse('2026-12-08T13:05:00+11:00'), three = { commute: 3, utility: 3, recreation: 3, why: 'test' };
const reading = (until?: number) => ({ t: T0 - 6 * 3600e3, ...(until === undefined ? {} : { until }), day: 'sunday' as const, school: false, sun: [5.7, 20.1] as [number, number], walk: three, ride: three, field: {}, pulses: [{ station: 'S1', t: T0 + 5000, n: 300, why: 'off a train' }] });
const people = (r: ReturnType<typeof reading> | null, at = T0) => {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null, stations: [{ id: 'S1', nodes: [211] }] }); p.at = at; p.reading = r; return p;
};
const densities = (p: People) => { const Q = p.tileOf('p:0_0')!.plan; return Q.streams.map((st) => Q.dyn[st.i * 8]); };
const pulses = (p: People) => { const Q = p.tileOf('p:0_0')!.plan; return Q.streams.map((st) => Q.dyn[st.i * 8 + 5]); };

describe('a reading past its end', () => {
  it('is no reading: the day, school, the multipliers and the pulses are the typical week\'s', () => {
    const none = people(null), past = people(reading(T0 - 1)), now = people(reading(T0 + 60e3)), old = people(reading());
    for (const p of [none, past, now, old]) { (p as any).denAt = T0; (p as any).denWall = 1; p.add('p:0_0', 0, 0, S); }
    expect(past.moment().reading).toBeNull(); expect(past.moment().day).toBe('weekday'); expect(past.moment().school).toBe(true);
    expect(densities(past)).toEqual(densities(none)); expect(pulses(past).every((x) => x === 0)).toBe(true);
    const link = past.tileOf('p:0_0')!.plan.streams.find((st) => st.mode === 'walk')!.link;
    expect(past.flowOf(past.tileOf('p:0_0')!, link)).toEqual(none.flowOf(none.tileOf('p:0_0')!, link));
    expect(past.crowdsOn('p:0_0', 0, T0 + 65e3)).toEqual([]);
    // before its end, and with no end at all (as before 8 December), it is the present
    for (const p of [now, old]) {
      expect(p.moment().day).toBe('sunday'); expect(p.moment().school).toBe(false);
      expect(densities(p)).not.toEqual(densities(none)); expect(pulses(p).some((x) => x > 0)).toBe(true);
    }
  });

  it('still stands for the slope that looks a minute ahead, as L\'s readings end 30 s after they are made', () => {
    const ending = people(reading(T0 + 30e3)), open = people(reading());
    for (const p of [ending, open]) { (p as any).denAt = T0; (p as any).denWall = 1; p.add('p:0_0', 0, 0, S); }
    const dyn = (p: People) => Array.from(p.tileOf('p:0_0')!.plan.dyn);
    expect(dyn(ending)).toEqual(dyn(open));
  });

  it('is dropped the moment it ends: the densities are worked out again then, not at the next half minute', () => {
    const cam = new THREE.PerspectiveCamera(); cam.position.set(400, 300, -400);
    let wall = T0, clock = T0; const p = people(reading(T0 + 10e3)); p.at = null; p.now = () => clock; p.wall = () => wall; p.on = { walk: true, ride: true, flow: false };
    p.add('p:0_0', 0, 0, S); p.update(cam, 1, 0.2, 1);
    const during = densities(p);
    wall += 15e3; clock += 15e3; p.update(cam, 2, 0.2, 1);
    const none = people(null, T0 + 15e3); none.wall = () => wall; none.on = p.on; none.add('p:0_0', 0, 0, S); none.update(cam, 1, 0.2, 1);
    expect(densities(p)).not.toEqual(during); expect(densities(p)).toEqual(densities(none));
  });
});
