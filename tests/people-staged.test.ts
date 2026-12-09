// The people's densities are worked out a tile a frame, into copies shown together once every tile has them, whenever the
// moment moves on as it should: a new reading (the present hour's, every 15 s), a reading's end, playback at up to 60×.
// Only the first draw and a real jump of the clock (a seek, going live, the still's time changing) work out every tile in
// one frame.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, unknown>;
const T0 = Date.parse('2026-12-08T13:05:00+11:00'), KEYS = ['p:a', 'p:b', 'p:c', 'p:d'];
const reading = (k: number, until?: number) => ({ t: T0, ...(until === undefined ? {} : { until }), day: 'weekday' as const, school: true, sun: [5.7, 20.1] as [number, number], walk: { commute: k, utility: k, recreation: k, why: 'test' }, ride: {}, field: {}, pulses: [] });

/** People on four copies of the fixture's tile, drawn once, on a clock and a wall of the test's own; `frame` advances both and
 *  draws, and gives how many tiles were worked out all at once and how many into copies in that frame. */
function setup() {
  init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
  const p = new People({ movement: null }), cam = new THREE.PerspectiveCamera(), c = { clock: T0, wall: T0, frame: 0 };
  cam.position.set(400, 300, -400); p.now = () => c.clock; p.wall = () => c.wall; p.on = { walk: true, ride: true, flow: false };
  for (const k of KEYS) p.add(k, 0, 0, S);
  const P = p as any, write = P.writeTile.bind(p); let whole = 0, copies = 0;
  P.writeTile = (t: unknown, at: number, into?: Float32Array) => { if (into) copies++; else whole++; return write(t, at, into); };
  const frame = (dWall: number, dClock = dWall) => { c.wall += dWall; c.clock += dClock; whole = copies = 0; p.update(cam, ++c.frame, 0.2, 1); return { whole, copies }; };
  frame(0);
  return { p, P, c, frame, shown: () => KEYS.map((k) => Array.from(p.tileOf(k)!.plan.dyn.subarray(0, 8))) };
}

// a tile's work costs 2 ms by performance.now, so a frame's millisecond of it holds one tile
let ms = 0;
beforeEach(() => { vi.spyOn(performance, 'now').mockImplementation(() => (ms += 2)); });
afterEach(() => vi.restoreAllMocks());

describe('the densities, a tile a frame', () => {
  it('take a new reading a tile a frame, shown together when every tile has it', () => {
    const { p, P, frame, shown } = setup(); p.reading = reading(1);
    const first = frame(16); expect(first.whole).toBe(0); expect(first.copies).toBe(1);
    const before = shown();
    p.reading = reading(3); const passes: { whole: number; copies: number }[] = [];
    for (let i = 0; i < 4; i++) { passes.push(frame(16)); if (i < 3) expect(shown()).toEqual(before); }
    expect(passes).toEqual(Array(4).fill({ whole: 0, copies: 1 })); expect(P.next).toBeNull();
    expect(shown()).not.toEqual(before);
  });

  it('take a reading\'s end the same way', () => {
    const { p, P, c, frame } = setup(); p.reading = reading(3, T0 + 1000);
    for (let i = 0; i < 6; i++) frame(16); const shownAt = P.denAt;
    // to its end and four frames on: a tile a frame, and the typical week shown once the four are done
    const n: { whole: number; copies: number }[] = []; while (c.clock < T0 + 1000 + 4 * 16) n.push(frame(16));
    expect(n.every((x) => x.whole === 0 && x.copies <= 1)).toBe(true);
    expect(P.denAt).toBeGreaterThan(shownAt); expect(P.denAt).toBeGreaterThanOrEqual(T0 + 1000);
  });

  it('follow playback at 60× a tile a frame, and keep within half a minute and one pass of the clock', () => {
    const { P, c, frame } = setup();
    for (let i = 0; i < 400; i++) {
      const f = frame(100, 6000); expect(f.whole, `frame ${i}`).toBe(0); expect(f.copies).toBeLessThanOrEqual(1);
      expect(c.clock - P.denAt).toBeLessThanOrEqual(30e3 + 4 * 6000 + 6000);
    }
  });

  it('work out every tile at once on a real jump: a seek, going live, the still\'s time', () => {
    const { p, P, c, frame } = setup();
    expect(frame(16, 3600e3)).toEqual({ whole: 4, copies: 0 }); expect(P.denAt).toBe(c.clock);
    expect(frame(16, -90e3)).toEqual({ whole: 4, copies: 0 });
    p.at = T0 + 7200e3; expect(frame(16)).toEqual({ whole: 4, copies: 0 }); expect(P.denAt).toBe(T0 + 7200e3);
    expect(frame(16)).toEqual({ whole: 0, copies: 0 });
  });
});
