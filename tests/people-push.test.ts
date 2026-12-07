// Byte 1's bit 7, "riders walk their bicycles here" (docs/ACTIVE_TRAVEL_PLAN.md, "Amendments from wave 2"): the bake sets it
// with the riding bit on walk-only links within a 30 m walk of riding links, and with it the riding bit means a rider on foot.
// The fixture's link 20 is a 12.75 m path carrying it, with a riding week of none, as the third bakes have until the model
// writes one.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { readPTile, volumeCode } from '../shared/movement/ptile.ts';
import { parameters } from '../shared/movement/parameters.ts';
import { KIND, defaultRhythms, describeLink, placeAt, plan, writeDensity, type Moment } from '../web/src/engine/people-plan.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const dec = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer), S = dec.s as Record<string, unknown> & { d: Uint8Array; r: Uint8Array };
const P = parameters(JSON.parse(readFileSync(new URL('../shared/movement/parameters.json', import.meta.url), 'utf8'))), D = defaultRhythms(P);
const fixture = readPTile(S, 0, 0), i20 = fixture.links().findIndex((l) => l.id === 20);
const lunch: Moment = { day: 'weekday', hour: 13, reading: null, field: {}, school: true, bell: 0 };
/** link 20's riding week at `n` people an average weekday, by `basis` (0 representative to 3 observed), from source 1 */
const ridersOn = (n: number, basis = 1) => { const r = S.r.slice(); r.set([volumeCode(n), 0, 128, basis | (1 << 2)], i20 * 4); return r; };
/** the fixture's sections with link 20's bit 7 cleared */
const unmarked = () => { const d = S.d.slice(); d[i20 * 8 + 1] &= ~128; return d; };
const ridingOn20 = (Q: ReturnType<typeof plan>) => Q.streams.filter((st) => st.link === i20 && st.mode === 'ride');

describe('riders who walk their bicycles (bit 7)', () => {
  it('is the fixture\'s link 20: walking, riding and bit 7, with a riding week of none', () => {
    const L = fixture.link(i20); expect([L.walk, L.ride, L.push]).toEqual([true, true, true]); expect(L.rideWeek?.volume).toBe(0);
  });

  it('go at a walker\'s pace on a marked link, as riders on foot drawn with their bicycles, and ride on the same link unmarked', () => {
    const Q = plan({ tile: readPTile({ ...S, r: ridersOn(400) }, 0, 0), P, D, movement: null }), on = ridingOn20(Q);
    const walk = P.speed.walk, lo = (walk.mean.value! - 0.6 * walk.sd.value!) * 0.8, hi = (walk.mean.value! + 0.6 * walk.sd.value!) * 1.05;
    expect(on.length).toBe(2);
    for (const st of on) { expect(st.kind).toBe(KIND.pushing); expect(st.speed).toBeGreaterThan(lo); expect(st.speed).toBeLessThan(hi); }
    // drawn by the riders' figures, which carry the bicycle, and shown with the riding layer (the shader's fKind over 1.5)
    const mine = Q.pieces.filter((pc) => on.some((st) => st.i === pc.stream)); expect(mine.length).toBeGreaterThan(0); for (const pc of mine) expect(pc.rider).toBe(true);
    // walking a bicycle, never a scooter: the share the class gives scooters is not drawn here
    writeDensity(Q, () => lunch); for (const st of on) expect(Q.dyn[st.i * 8 + 2]).toBe(KIND.pushing);
    for (const st of on) Q.dyn[st.i * 8] = 1;
    const placed = [...Q.slots[1]].filter((s) => on.some((st) => st.i === Q.data[(Q.off[0] + (s >> 5)) * 4 + 2])).map((s) => placeAt(Q, 1, s, 600, 0, fixture.origin as [number, number])).filter((r) => r.on);
    expect(placed.length).toBeGreaterThan(0); for (const r of placed) { expect(r.kind).toBe(KIND.pushing); expect(r.variant).toBe(false); }
    // the same link without bit 7 is ridden, at a rider's pace
    const R = ridingOn20(plan({ tile: readPTile({ ...S, d: unmarked(), r: ridersOn(400) }, 0, 0), P, D, movement: null }));
    expect(R.length).toBeGreaterThan(0); for (const st of R) { expect(st.kind).toBe(KIND.rider); expect(st.speed).toBeGreaterThan(3); }
  });

  it('draw no rider on a marked link whose riding week is none, and invent none where a tile has no weeks', () => {
    expect(ridingOn20(plan({ tile: fixture, P, D, movement: null }))).toEqual([]);
    const { r: _, ...noWeeks } = S;
    expect(ridingOn20(plan({ tile: readPTile(noWeeks, 0, 0), P, D, movement: null }))).toEqual([]);
    // an unmarked path on a tile with no weeks keeps the default riders it had
    const { r: __, ...noWeeks2 } = { ...S, d: unmarked() };
    expect(ridingOn20(plan({ tile: readPTile(noWeeks2, 0, 0), P, D, movement: null })).length).toBeGreaterThan(0);
  });

  it('say riders walk their bicycles here only where the week has riders, and never call the link a way to ride', () => {
    const cls = { key: 'ride.recreation.01', mode: 'ride', scooter: 0.04, scooterBasis: 'observed' };
    const movement = { sources: [null, { id: 'model', kind: 'model', name: 'the model' }], classes: [null, cls], fit: { walk: {}, ride: {} } } as never;
    const words = (basis: number) => { const L = readPTile({ ...S, r: ridersOn(400, basis) }, 0, 0).link(i20); L.rideWeek!.class = 1; return describeLink(L, { walk: 300, ride: 30 }, movement, 'weekday', '8:15 am'); };
    for (const basis of [1, 2, 3]) {
      const w = words(basis), all = [...w.lines, ...w.more].join(' ');
      expect(all, `basis ${basis}`).toMatch(/walk(ing)? their bicycles/); expect(all, `basis ${basis}`).not.toMatch(/\briding\b|\bride\b|scooter/i);
    }
    expect(words(1).lines).toContain('Some riders walk their bicycles here at this hour. Estimated by the model.');
    expect(words(3).lines).toContain('About 30 people an hour walking their bicycles on a weekday at 8:15 am, as the model counted here.');
    // none on the week: nothing of riding or bicycles at all
    const none = describeLink(fixture.link(i20), { walk: 300, ride: 0 }, movement, 'weekday', '8:15 am');
    expect([...none.lines, ...none.more].join(' ')).not.toMatch(/rid|bicycle|scooter/i);
  });

  it('let a click find a marked link in the riding layer only where riders are drawn on it', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const line = fixture.link(i20).line, [x, y, z] = line[line.length >> 1], ray = new THREE.Ray(new THREE.Vector3(x, y + 100, z), new THREE.Vector3(0, -1, 0));
    const hit = (r: Uint8Array, on: People['on']) => { const p = new People({ movement: null }); p.on = on; p.add('p:0_0', 0, 0, { ...S, r }); p.see('p:0_0', 1, true, 0); return p.pick(ray, 0.1)?.i ?? null; };
    expect(hit(S.r, { walk: false, ride: true, flow: false })).not.toBe(i20);
    expect(hit(ridersOn(400), { walk: false, ride: true, flow: false })).toBe(i20);
    expect(hit(S.r, { walk: true, ride: false, flow: false })).toBe(i20);
  });
});
