// Workstream R, the drawing of people on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 4). The shaders
// cannot run here; people-plan.ts `placeAt` is their lattice in double precision, and these tests hold it to the plan's rules.
import { describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { readPTile, volumeCode, type PLink, type Week } from '../shared/movement/ptile.ts';
import { parameters } from '../shared/movement/parameters.ts';
import { CHILDREN, GROUP, GROUPS, NUMBERS_EVERYWHERE, SCOOTERS, WIDTH, bell, childShare, classRhythm, defaultRhythms, density, describeLink, flowNow, forward, hk, placeAt, plan, rhythmOf, writeDensity, type Moment } from '../web/src/engine/people-plan.ts';
import { GL, People, init } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';
import { LAYERS } from '../web/src/live/layers.ts';
import { validate } from '../shared/movement/validate.ts';
import { PEOPLE_LAYERS, hasPeople, offerPeopleLayers } from '../web/src/live/people-layers.ts';

const F = new URL('./fixtures/movement/', import.meta.url);
const raw = gunzipSync(readFileSync(new URL('p/0_0.bin.gz', F))), dec = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer);
const tile = readPTile(dec.s, 0, 0), P = parameters(JSON.parse(readFileSync(new URL('../shared/movement/parameters.json', import.meta.url), 'utf8'))), D = defaultRhythms(P), STRIDES = [1, 4, 16];
const pl = plan({ tile, P, D, movement: null, strides: STRIDES });
const lunch: Moment = { day: 'weekday', hour: 13, reading: null, field: {}, school: true, bell: 0 };
writeDensity(pl, () => lunch);
// every place at full density, so that every place on the lattice is tested, not only those a person stands on now
const full = { ...pl, dyn: pl.dyn.slice() }; for (const st of full.streams) { full.dyn[st.i * 8] = 1; full.dyn[st.i * 8 + 1] = 0; }
const origin = tile.origin as [number, number];

/** The link's centre line in the map's frame, as the tile stores it. */
function line(i: number): [number, number, number][] {
  const out: [number, number, number][] = []; for (let r = tile.first[i]; r < tile.first[i + 1]; r++) out.push([origin[0] + tile.s.v[r * 4] / 16, tile.s.v[r * 4 + 1] / 16, origin[1] + tile.s.v[r * 4 + 2] / 16]); return out;
}
/** The distance across from a point to a line, and the line's height there. */
function across(p: [number, number, number], L: [number, number, number][]): { d: number; y: number } {
  let best = { d: Infinity, y: 0 };
  for (let k = 0; k + 1 < L.length; k++) {
    const [ax, ay, az] = L[k], [bx, by, bz] = L[k + 1], ex = bx - ax, ez = bz - az, t = Math.min(1, Math.max(0, ((p[0] - ax) * ex + (p[2] - az) * ez) / (ex * ex + ez * ez || 1)));
    const d = Math.hypot(p[0] - ax - ex * t, p[2] - az - ez * t); if (d < best.d) best = { d, y: ay + (by - ay) * t };
  }
  return best;
}
const onPlaces = (Q: typeof pl, M: number, pt: number) => {
  const out: { stream: number; km: number; p: [number, number, number] }[] = [];
  for (const s of Q.slots[M]) { const r = placeAt(Q, M, s, pt, 0, origin); if (r.on) out.push({ stream: Q.data[(Q.off[0] + (s >> 5)) * 4 + 2], km: r.km, p: r.p }); }
  return out;
};

describe('people on the lattice', () => {
  it('lay out slots for the fixture, at every stride, each a piece and a place on it', () => {
    expect(pl.n).toBeGreaterThan(100);
    for (const M of STRIDES) { expect(pl.slots[M].length).toBeGreaterThan(0); for (const s of pl.slots[M]) { expect(s >> 5).toBeLessThan(pl.pieces.length); expect(s & 31).toBeLessThan(32); } }
    expect(pl.slots[4].length).toBeLessThan(pl.slots[1].length); expect(pl.slots[16].length).toBeLessThan(pl.slots[4].length);
    // texels a stream, a piece, a stretch: the layout people-gl.ts reads
    expect(pl.off[0]).toBe(pl.streams.length * 2); expect(pl.off[1]).toBe(pl.off[0] + pl.pieces.length);
    for (const st of pl.streams) { expect(Number.isInteger(st.gap * 0) && st.gap).toBeGreaterThan(0); const N = (st.speed * 3600) / st.gap; expect(Math.abs(N - Math.round(N))).toBeLessThan(1e-6); expect(Math.round(N) % 16).toBe(0); }
  });

  it('draw no one on a link in a tunnel (the contract\'s amendments from wave 1)', () => {
    const used = [...new Set(pl.streams.map((st) => st.link))], under = new Set(used.filter((_, k) => k % 3 === 0));
    const d = (dec.s.d as Uint8Array).slice(); for (const i of under) d[i * 8 + 1] |= 1 << 6;
    const t2 = readPTile({ ...dec.s, d }, 0, 0); expect(t2.link(used[0]).tunnel).toBe(true);
    const p2 = plan({ tile: t2, P, D, movement: null, strides: STRIDES });
    expect(p2.streams.some((st) => under.has(st.link))).toBe(false);
    expect(new Set(p2.streams.map((st) => st.link))).toEqual(new Set(used.filter((i) => !under.has(i))));
  });

  it('stand no one off their link by more than half a metre, at any moment in the hour', () => {
    let n = 0, worst = 0;
    for (const pt of [0, 7.3, 600, 1799.5, 3599.9]) for (const M of STRIDES) for (const s of full.slots[M]) {
      const r = placeAt(full, M, s, pt, 0, origin); if (!r.on) continue;
      const st = full.streams[full.data[(full.off[0] + (s >> 5)) * 4 + 2]], link = tile.link(st.link), half = (link.width ?? WIDTH[link.kind]) / 2;
      const { d, y } = across(r.p, line(st.link)); worst = Math.max(worst, d - half);
      expect(d, `link ${link.id} ${link.kind}, slot ${s}`).toBeLessThanOrEqual(half + 0.5); expect(Math.abs(r.p[1] - y)).toBeLessThan(0.01); n++;
    }
    expect(n).toBeGreaterThan(1000); expect(worst).toBeLessThanOrEqual(0.5);
  });

  it('keep people on a long, winding link: 400 vertices, 133 stretches, as N\'s links up to 500 m may have', () => {
    const n = 400, v = new Int16Array(n * 4); let along = 0, px = 0, pz = 0;
    for (let k = 0; k < n; k++) { const x = Math.round((-240 + k * 1.2) * 16) / 16, z = Math.round(20 * Math.sin(k / 9) * 16) / 16; if (k) along += Math.hypot(x - px, z - pz); px = x; pz = z; v.set([x * 16, 0, z * 16, Math.round(along * 4)], k * 4); }
    const T1 = readPTile({ v, n: new Uint16Array([n]), d: new Uint8Array([1, 1, 0, 0, 8, 0, 0, 0]), e: new Uint32Array([1, 2]), u: new Uint32Array([77]), w: new Uint8Array([volumeCode(3000), 0, 128, 0]) }, 0, 0);
    const Q = plan({ tile: T1, P, D, movement: null, strides: STRIDES }); for (const st of Q.streams) { Q.dyn[st.i * 8] = 1; Q.dyn[st.i * 8 + 1] = 0; }
    expect(Q.data[7]).toBeGreaterThan(64);
    const L: [number, number, number][] = []; for (let k = 0; k < n; k++) L.push([origin[0] + v[k * 4] / 16, 0, origin[1] + v[k * 4 + 2] / 16]);
    let m = 0;
    for (const pt of [0, 1800.25]) for (const s of Q.slots[1]) { const r = placeAt(Q, 1, s, pt, 0, origin); if (!r.on) continue; expect(across(r.p, L).d).toBeLessThanOrEqual(1 + 0.5); m++; }
    expect(m).toBeGreaterThan(200);
  });

  it('cover every place on a link, once', () => {
    for (const pt of [0, 1234.5]) {
      const seen = new Map<number, Set<number>>();
      for (const o of onPlaces(full, 1, pt)) { const k = seen.get(o.stream) ?? new Set(); expect(k.has(o.km), `stream ${o.stream} place ${o.km} twice`).toBe(false); k.add(o.km); seen.set(o.stream, k); }
      // as many places as fit on each stream's link at its gap
      for (const st of full.streams) { const L = tile.link(st.link).line.at(-1)![3], got = seen.get(st.i)?.size ?? 0; expect(Math.abs(got - L / st.gap), `stream ${st.i}`).toBeLessThanOrEqual(2); }
    }
  });

  it('go round the hour without a jump: the last moment of one hour is the first of the next', () => {
    const key = (o: { stream: number; km: number }) => `${o.stream}:${o.km}`;
    const a = new Map(onPlaces(pl, 1, 3600 - 1e-4).map((o) => [key(o), o.p])), b = new Map(onPlaces(pl, 1, 1e-4).map((o) => [key(o), o.p]));
    expect(a.size).toBeGreaterThan(10);
    // a place at a link's very end may come on or go off in that instant; every other is in both, where it was
    let both = 0; for (const [k, p] of a) { const q = b.get(k); if (!q) continue; both++; expect(Math.hypot(p[0] - q[0], p[2] - q[2])).toBeLessThan(0.01); }
    expect(both).toBeGreaterThanOrEqual(Math.min(a.size, b.size) - 2);
  });

  it('draw at stride 4 and 16 exactly the places stride 1 draws as marks for 4 and 16 (decision 3)', () => {
    for (const pt of [0, 2000.25]) {
      const one = onPlaces(pl, 1, pt);
      for (const M of [4, 16]) {
        const coarse = new Set(onPlaces(pl, M, pt).map((o) => `${o.stream}:${o.km}`)), fine = new Set(one.filter((o) => o.km % M === 0).map((o) => `${o.stream}:${o.km}`));
        expect(coarse).toEqual(fine);
      }
    }
  });

  it('hold each link-direction to its flow now: the streams\' densities add up to its people an hour', () => {
    for (const st of pl.streams) {
      const sibs = pl.streams.filter((x) => x.link === st.link && x.mode === st.mode && x.dir === st.dir); if (sibs[0] !== st) continue;
      const r = st.rhythm, q = flowNow(st.week, r, lunch.day, lunch.hour), fw = forward(st.week!.tide, r, lunch.day, lunch.hour), way = st.ways === 1 ? 1 : st.dir > 0 ? fw : 1 - fw;
      const sum = sibs.reduce((t, x) => t + (density(x, lunch) * 3600 * x.speed) / x.gap, 0);
      if (sibs.every((x) => density(x, lunch) < 1)) expect(sum).toBeCloseTo(q * way, 6);
      for (const x of sibs) expect(pl.dyn[x.i * 8]).toBeCloseTo(density(x, lunch), 6);
    }
  });

  it('put children near a school only at the bell (decision 4), and keep riders\' scooters to the class\'s share (decision 5)', () => {
    const Q = plan({ tile, P, D, movement: null }); for (const st of Q.streams) st.school = st.kind === 0 ? 1 : 0;
    writeDensity(Q, () => ({ ...lunch, hour: 8.6, bell: 1 }));
    const walkers = Q.streams.filter((s) => s.kind === 0), riders = Q.streams.filter((s) => s.kind === 2);
    expect(walkers.length).toBeGreaterThan(0);
    // on a link with two walking speeds they are all in the slower stream (childShare)
    for (const s of walkers) expect(Q.dyn[s.i * 8 + 2] % 1).toBeCloseTo(CHILDREN ? ((s.pace ?? 0) > 0 ? 0 : (s.pace ?? 0) < 0 ? 0.9 : 0.45) : 0, 6);
    writeDensity(Q, () => lunch); for (const s of walkers) expect(Q.dyn[s.i * 8 + 2] % 1).toBe(0);
    for (const s of riders) expect(Q.dyn[s.i * 8 + 2] % 1).toBeCloseTo(Math.min(0.99, s.rhythm.scooter), 6);
    expect(typeof SCOOTERS).toBe('boolean');
  });

  it('hash as the shader does: 24-bit seeds, the same on every machine', () => {
    for (const st of pl.streams) { const seed = pl.data[st.i * 8 + 3]; expect(Math.fround(seed)).toBe(seed); expect(Number.isInteger(seed * 16777216)).toBe(true); }
    expect(hk(0, 0, 0)).toBeCloseTo(hk(0, 0, 0), 12); expect(hk(5, 123, 1)).not.toBe(hk(5, 123, 2));
    // hu(1) of the lowbias32 hash, as GLSL computes it in uint
    const vals = [hk(1, 0, 0), hk(17, 99, 3)]; for (const v of vals) { expect(v).toBeGreaterThanOrEqual(0); expect(v).toBeLessThan(1); }
  });
});

describe('pulses', () => {
  it('send a vehicle\'s people out along the links that leave its station\'s nodes, for 90 seconds (more for a crowd) from 40 after it stops', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const T0 = Date.parse('2026-12-08T13:05:00+11:00'), p = new People({ movement: null, stations: [{ id: 'S1', nodes: [211] }] }); p.at = T0;
    // densities already shown for T0 (as after the first frame), so that add() works the new tile's out for that moment
    (p as any).denAt = T0; (p as any).denWall = 1; p.reading = { pulses: [{ station: 'S1', t: T0 + 5000, n: 300, why: 'test' }] };
    p.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
    const t = p.tileOf('p:0_0')!, Q = t.plan, link = tile.links().findIndex((l) => l.id === 17);
    const out = Q.streams.filter((st) => st.link === link && st.mode === 'walk' && st.dir === -1), back = Q.streams.filter((st) => st.link === link && st.dir === 1), other = Q.streams.filter((st) => st.link !== link);
    expect(out.length).toBeGreaterThan(0);
    // link 17 is the only one leaving the station's node: all 300 people go out along it, shared by its streams
    let people = 0; for (const st of out) { expect(Q.dyn[st.i * 8 + 4]).toBeCloseTo(45, 6); const den = Q.dyn[st.i * 8 + 5]; expect(den).toBeGreaterThan(0); const span = Q.dyn[st.i * 8 + 6]; expect(span).toBeGreaterThanOrEqual(90); expect(den).toBeLessThanOrEqual(0.85 + 1e-6); people += (den * span * st.speed) / st.gap; }
    expect(people).toBeCloseTo(300, 3);
    for (const st of [...back, ...other]) expect(Q.dyn[st.i * 8 + 5]).toBe(0);
    // and on the lattice: more people on the link while the pulse walks it than before it starts
    const full = (since: number) => { let n = 0; for (const s of Q.slots[1]) { const r = placeAt(Q, 1, s, 600, since, origin); if (r.on && out.some((st) => st.i === Q.data[(Q.off[0] + (s >> 5)) * 4 + 2])) n++; } return n; };
    expect(full(45 + 60)).toBeGreaterThan(full(30) + 3);
    // the panel names the crowd while its people are on the link, and not before or after (decision 6)
    expect(p.crowdsOn('p:0_0', link, T0 + 5000 + 60e3)).toEqual(['test']); expect(p.crowdsOn('p:0_0', link, T0)).toEqual([]); expect(p.crowdsOn('p:0_0', link, T0 + 3600e3)).toEqual([]);
    expect(p.crowdsOn('p:0_0', (link + 1) % tile.count, T0 + 5000 + 60e3)).toEqual([]);
    // no stations' nodes, no pulses
    const q = new People({ movement: null }); (q as any).denAt = T0; (q as any).denWall = 1; q.reading = p.reading; q.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
    for (const st of q.tileOf('p:0_0')!.plan.streams) expect(q.tileOf('p:0_0')!.plan.dyn[st.i * 8 + 5]).toBe(0);
  });
});

describe('densities', () => {
  it('work out none while nothing is drawn, and show the next only when every tile has them, a tile a frame', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const T0 = Date.parse('2026-12-08T13:05:00+11:00'), p = new People({ movement: null }); let wall = T0, clock = T0; p.now = () => clock; p.wall = () => wall;
    const cam = new THREE.PerspectiveCamera(); cam.position.set(400, 300, -400);
    p.add('p:a', 0, 0, dec.s as Record<string, unknown>); p.add('p:b', 0, 0, dec.s as Record<string, unknown>);
    const dyn = (k: string) => p.tileOf(k)!.plan.dyn, mark = () => { dyn('p:a')[0] = dyn('p:b')[0] = 12345; }, P2 = p as any;
    // nothing drawn: nothing worked out
    p.on = { walk: false, ride: false, flow: false }; mark(); p.update(cam, 1, 0.2, 1); expect(dyn('p:a')[0]).toBe(12345); expect(P2.denWall).toBe(0);
    // drawn: every tile at once
    p.on = { walk: true, ride: false, flow: false }; p.update(cam, 2, 0.2, 1); expect(dyn('p:a')[0]).not.toBe(12345); expect(dyn('p:b')[0]).not.toBe(12345); expect(P2.denAt).toBe(T0);
    // 31 s on by the clock as it runs, a millisecond's work a tile: the first frame works one out into a copy and shows nothing new
    let ms = 0; const now = vi.spyOn(performance, 'now').mockImplementation(() => (ms += 2));
    try {
      wall += 31e3; clock += 31e3; mark(); p.update(cam, 3, 0.2, 1);
      expect(P2.next?.done.length).toBe(1); expect(dyn('p:a')[0]).toBe(12345); expect(dyn('p:b')[0]).toBe(12345); expect(P2.denAt).toBe(T0);
      // the second frame, the other; then both are shown, for the one moment
      p.update(cam, 4, 0.2, 1);
      expect(P2.next).toBeNull(); expect(dyn('p:a')[0]).not.toBe(12345); expect(dyn('p:b')[0]).not.toBe(12345); expect(P2.denAt).toBe(T0 + 31e3);
    } finally { now.mockRestore(); }
  });
});

describe('figures up close', () => {
  it('stand where the marks they replace would stand: the near set\'s places are the tile\'s', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const p = new People({ movement: null }); p.at = Date.parse('2026-12-08T13:05:00+11:00'); p.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
    const t = p.tileOf('p:0_0')!, near = (p as any).near;
    // everyone on, so that every place is compared
    for (const st of t.plan.streams) { t.plan.dyn[st.i * 8] = 1; t.plan.dyn[st.i * 8 + 1] = 0; }
    near.reach = 1e5; near.update([t], new THREE.Vector3(origin[0], 30, origin[1]), 100000, true);
    const N = { data: near.b.data.image.data as Float32Array, dyn: near.b.dyn.image.data as Float32Array, off: [2, 3] as [number, number] };
    const key = (o: { p: [number, number, number] }) => o.p.map((x) => x.toFixed(3)).join(',');
    for (const pt of [0, 1234.5, 3599.5]) {
      const tilePlaces = new Set(onPlaces(t.plan, 1, pt).map(key)), nearPlaces = new Set<string>();
      for (const part of near.parts) for (let i = 0; i < part.g.instanceCount; i++) { const r = placeAt({ ...t.plan, ...N } as typeof pl, 1, part.slot[i], pt, 0, [0, 0]); if (r.on) nearPlaces.add(r.p.map((x: number) => x.toFixed(3)).join(',')); }
      expect(nearPlaces.size).toBeGreaterThan(100); expect(nearPlaces).toEqual(tilePlaces);
    }
  });
});

describe('the flow layer', () => {
  it('lays every ribbon face up, so that it is drawn from above, and colours each link with volume on the scale', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const p = new People({ movement: null }); p.at = Date.parse('2026-12-08T13:05:00+11:00'); p.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
    const t = p.tileOf('p:0_0')! as any; (p as any).makeFlow(t);
    const g = t.flow.mesh.geometry as THREE.BufferGeometry, pos = g.getAttribute('position').array as Float32Array, rib = g.getAttribute('rib').array as Float32Array, idx = g.getIndex()!.array;
    // each corner as the vertex shader puts it, at the ribbon's own half width
    const at = (v: number) => new THREE.Vector3(pos[v * 3] + rib[v * 4] * rib[v * 4 + 2] * rib[v * 4 + 3], pos[v * 3 + 1], pos[v * 3 + 2] + rib[v * 4 + 1] * rib[v * 4 + 2] * rib[v * 4 + 3]);
    let up = 0, flat = 0;
    for (let k = 0; k < idx.length; k += 3) {
      const a = at(idx[k]), n = at(idx[k + 1]).sub(a).cross(at(idx[k + 2]).sub(a));
      if (n.length() < 1e-6) { flat++; continue; } expect(n.y).toBeGreaterThan(0); up++;
    }
    expect(up).toBeGreaterThan(40); expect(flat).toBe(0);
    const f = t.flow.attr.array as Float32Array; expect(f.length).toBe(pos.length / 3);
    for (const v of f) { expect(v === -1 || (v >= 0 && v < 1)).toBe(true); } expect(f.some((v) => v > 0)).toBe(true);
  });
});

describe('cells', () => {
  it('hold every slot of a tile once, at every stride, each in the cell its piece lies in, within that cell\'s bounds; and the whole tile at 4 and 16', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 13, timeZone: 'Australia/Sydney' });
    const p = new People({ movement: null }); p.add('p:0_0', 0, 0, dec.s as Record<string, unknown>);
    const t = p.tileOf('p:0_0')! as any; expect(t.cells.length).toBeGreaterThan(1);
    for (const m of [1, 4, 16]) {
      const got: number[] = [];
      for (const c of t.cells) for (const L of c.layers) if (L.m === m) {
        const a = L.mark.geometry.getAttribute('slot').array as Float32Array; got.push(...a);
        if (L.shadow) expect(L.shadow.geometry.getAttribute('slot').array).toBe(a);
        for (const v of a) { const pc = t.plan.pieces[v >> 5]; expect(pc.x0).toBeGreaterThanOrEqual(c.x0); expect(pc.x1).toBeLessThanOrEqual(c.x1); expect(pc.z0).toBeGreaterThanOrEqual(c.z0); expect(pc.z1).toBeLessThanOrEqual(c.z1); }
      }
      expect(got.sort((a, b) => a - b)).toEqual([...t.plan.slots[m]].sort((a, b) => a - b));
      // and a far tile's one mesh at the coarser strides holds them all
      const w = t.whole.find((L: any) => L.m === m); if (m === 1) expect(w).toBeUndefined(); else expect([...w.mark.geometry.getAttribute('slot').array]).toEqual([...t.plan.slots[m]]);
    }
  });
});

describe('the drawing and the page', () => {
  it('use three.js\'s own blending and texture constants', () => {
    expect(GL).toEqual({ CustomBlending: THREE.CustomBlending, AddEquation: THREE.AddEquation, ZeroFactor: THREE.ZeroFactor, DstColorFactor: THREE.DstColorFactor, RGBAFormat: THREE.RGBAFormat, FloatType: THREE.FloatType });
  });
  it('offer walking, riding and active flow only in a city whose meta.json lists p tiles', () => {
    expect(hasPeople({ tiles: { p: [[0, 0]] } } as never)).toBe(true); expect(hasPeople({ tiles: {} } as never)).toBe(false); expect(hasPeople({ tiles: { p: [] } } as never)).toBe(false);
    expect(offerPeopleLayers({ tiles: { p: [[0, 0]] } } as never)).toBe(true); for (const id of PEOPLE_LAYERS) expect(LAYERS.some((l) => l.id === id)).toBe(true);
    expect(offerPeopleLayers({ tiles: {} } as never)).toBe(false); for (const id of PEOPLE_LAYERS) expect(LAYERS.some((l) => l.id === id)).toBe(false);
  });
  it('keep each of Viveka\'s open decisions to one line (2, 3, 4, 5, 11)', () => {
    expect([GROUP, CHILDREN, SCOOTERS, NUMBERS_EVERYWHERE].every((x) => typeof x === 'boolean')).toBe(true); expect([...GROUPS]).toEqual([1, 4, 16]);
    const src = readFileSync(new URL('../web/src/engine/people-plan.ts', import.meta.url), 'utf8');
    for (const [d, name] of [[3, 'GROUP'], [4, 'CHILDREN'], [5, 'SCOOTERS'], [11, 'NUMBERS_EVERYWHERE']]) expect(src, `decision ${d}`).toMatch(new RegExp(`/\\*\\* Decision ${d}:[^/]*\\*/\\nexport const ${name} = (true|false);\\n`));
  });
});

describe('children at the bell (decision 4)', () => {
  const walker = (children: number[] | null, school = 0) => ({ kind: 0, school, rhythm: { children } }) as unknown as Parameters<typeof childShare>[0];
  const at = (hour: number, school = true) => ({ ...lunch, hour, school, bell: bell(hour) });
  const kids = [0, 0, 0, 0, 0, 0, 0, 0, 0.35, 0.1, 0, 0, 0, 0, 0, 0.3, 0.12, 0, 0, 0, 0, 0, 0, 0];
  it('draw the class\'s share of children at the hour, and none when the reading says school is out', () => {
    expect(childShare(walker(kids), at(8))).toBeCloseTo(0.35, 6); expect(childShare(walker(kids), at(8.5))).toBeCloseTo(0.225, 6); expect(childShare(walker(kids), at(12))).toBe(0);
    expect(childShare(walker(kids), at(8, false))).toBe(0);
    // a rider is never a child
    expect(childShare({ ...walker(kids), kind: 2 } as never, at(8))).toBe(0);
  });
  it('until the model gives a share, draw children only near a school at the bell', () => {
    expect(childShare(walker(null, 1), at(8.6))).toBeCloseTo(0.45, 6); expect(childShare(walker(null, 0), at(8.6))).toBe(0); expect(childShare(walker(null, 1), at(12))).toBe(0);
  });
  it('take the share from movement.json\'s walking class, and the scooters\' basis from its riding class', () => {
    const f = JSON.parse(readFileSync(new URL('samples/movement.optional.valid.json', F), 'utf8'));
    const walk = classRhythm(f.classes[1]), ride = classRhythm(f.classes[4]);
    expect(walk.children).toEqual(f.classes[1].children); expect([ride.scooter, ride.scooterBasis, ride.children]).toEqual([0.038, 'representative', null]);
  });
});

describe('the validator, for what her answers add to a class', () => {
  const read = (f: string) => JSON.parse(readFileSync(new URL(`samples/${f}`, F), 'utf8'));
  it('passes children on a walking class and a scooter share with its basis', () => expect(validate('movement', read('movement.optional.valid.json'))).toEqual([]));
  it('finds what is wrong with children and scooters\' bases', () =>
    expect(validate('movement', read('movement.optional.invalid.json'))).toEqual([
      'classes[1].children: 23 items, not 24',
      'classes[2].children[0]: 1.2 is not 0 to 1',
      'classes[3].children: children belong to a walking class only',
      'classes[4].scooter: no scooterBasis: the panel must say whether the share is counted, estimated or a guess',
      'classes[5].scooterBasis: "guess" is not one of observed, estimated, representative',
      'classes[6].scooterBasis: a basis with no scooter share',
    ]));
});

describe('the panel\'s words', () => {
  const base = tile.link(0), week = (basis: Week['basis'], source = 0): Week => ({ volume: 140, class: 0, tide: 128, basis, source });
  const movement = { sources: [{ name: 'the City of Sydney\'s count', asof: 'March 2025' }], fit: { walk: { sites: 40, withinTwo: 31 }, ride: { sites: 0 } } } as never;
  const say = (basis: Week['basis'], q = 420) => describeLink({ ...base, walk: true, ride: false, walkWeek: week(basis) } as PLink, { walk: q, ride: 0 }, movement, 'weekday', '1:05 pm');
  it('give a count as a count, only where one was made', () => {
    const w = say('observed'); expect(w.basis).toBe('observed'); expect(w.lines[1]).toBe('About 420 people an hour on foot on a weekday at 1:05 pm. Counted here: the City of Sydney\'s count, March 2025.');
  });
  it('give a model corrected to a count as a range, with how well it fits', () => {
    const w = say('tied'); expect(w.lines[1]).toMatch(/^Between 300 and 590 people an hour on foot .*: the model, corrected to the counts\. Counted nearby: the City of Sydney's count, March 2025\. At 31 of 40 counted streets the model comes within a factor of two\.$/);
  });
  it('give an estimate as a word, never a number (unless decision 11 says otherwise)', () => {
    const w = say('estimated'); expect(w.lines[1]).toMatch(/\. Estimated by the model\.$/); if (!NUMBERS_EVERYWHERE) expect(w.lines[1]).not.toMatch(/\d/);
  });
  it('unfold, for an estimate, the model\'s figure and range, what it rests on, and its record in this band of volume (decision 11)', () => {
    const fit = { walk: { sites: 40, withinTwo: 31, withinThree: 37, bands: [{ under: 1000, sites: 12, withinTwo: 7 }, { under: 100000, sites: 28, withinTwo: 24 }], how: '' }, ride: {} };
    const w = describeLink({ ...base, walk: true, ride: false, walkWeek: week('estimated') } as PLink, { walk: 420, ride: 0 }, { ...(movement as object), fit } as never, 'weekday', '1:05 pm');
    expect(w.more).toEqual([
      'The model gives 300 to 590 people an hour on foot on a weekday at 1:05 pm, and about 1,000 across an average weekday.',
      'It rests on the homes, jobs, shops, stations and places people visit within reach, and on how the network leads people past this footpath. Counted nearby: the City of Sydney\'s count, March 2025.',
      'At 24 of 28 counted streets carrying 1,000 to 100,000 people a day, kept out of its fit, the model came within a factor of two.',
    ]);
    // the word stays in the panel, and the numbers only in what unfolds
    if (!NUMBERS_EVERYWHERE) expect(w.lines[1]).not.toMatch(/\d/);
    // a count or a default has nothing to unfold; a model not yet tested says so
    expect(say('observed').more).toEqual([]); expect(say('representative').more).toEqual([]);
    expect(describeLink({ ...base, walk: true, ride: false, walkWeek: week('estimated') } as PLink, { walk: 420, ride: 0 }, null, 'weekday', '1:05 pm').more[2]).toBe('The model is not yet tested against counts of people on foot.');
  });
  it('say how a share of riders on scooters is known: counted, from the survey, or a guess (decision 5)', () => {
    const cls = (scooter: number, scooterBasis?: string) => ({ key: 'r', mode: 'ride', scooter, scooterBasis });
    const m = { sources: [null], classes: [null, cls(0.038, 'observed'), cls(0.07, 'estimated'), cls(0.038, 'representative'), cls(0.005)], fit: { walk: {}, ride: {} } } as never;
    const ride = (c: number) => describeLink({ ...base, walk: false, ride: true, rideWeek: { ...week('estimated'), class: c } } as PLink, { walk: 0, ride: 60 }, m, 'weekday', '8:15 am').lines.at(-1);
    expect([1, 2, 3, 4].map(ride)).toEqual([
      'About 4% of the riders here are on scooters, counted by the city on links of this kind.',
      'About 7% of the riders here are on scooters, from the travel survey.',
      'About 4% of the riders here are on scooters, a guess from another city\'s counts.',
      'Under 1% of the riders here are on scooters.',
    ]);
  });
  it('name a crowd in the words its pulse gives; the panel\'s Simulated covers it (decision 6)', () => {
    const w = describeLink({ ...base, walk: true, ride: false, walkWeek: week('estimated') } as PLink, { walk: 420, ride: 0 }, movement, 'saturday', '7:10 pm', ['Swans v Giants at the SCG, from the fixture and the ground\'s capacity']);
    expect(w.lines.at(-1)).toBe('A crowd here now: Swans v Giants at the SCG, from the fixture and the ground\'s capacity.');
  });
  it('say a representative link follows a default', () => {
    const w = say('representative'); expect(w.basis).toBe('representative'); expect(w.lines[1]).toMatch(/^Not yet modelled: the people on foot follow a default for a footpath\.$/); expect(w.lines[1]).not.toMatch(/\d/);
  });
});
void rhythmOf;

describe('the figures\' shapes', () => {
  it('cost no more vertices than before they had knees and the bicycle its fittings, and hold every part the shader draws', async () => {
    const { walkerGeometry, riderGeometry, WALKER_PARTS, RIDER_PARTS, WHEEL, LAMP } = await import('../web/src/engine/figures.ts');
    for (const [g, parts, most] of [[walkerGeometry(THREE), WALKER_PARTS, 48], [riderGeometry(THREE), RIDER_PARTS, 142]] as const) {
      const fig = g.getAttribute('fig'), idx = g.getIndex()!, seen = new Set<number>();
      expect(fig.count).toBeLessThanOrEqual(most);
      for (let i = 0; i < fig.count; i++) { seen.add(fig.getX(i)); if (fig.getX(i) === 1 || fig.getX(i) >= WHEEL) expect(fig.getY(i)).toBe(2); else expect(fig.getY(i)).toBeLessThanOrEqual(1); }
      expect([...seen].sort((a, b) => a - b)).toEqual(Array.from({ length: parts }, (_, i) => i));
      // every triangle of one part, and every vertex in a triangle
      const used = new Set<number>();
      for (let k = 0; k < idx.count; k += 3) { const [a, b, c] = [idx.getX(k), idx.getX(k + 1), idx.getX(k + 2)]; expect(fig.getX(a)).toBe(fig.getX(b)); expect(fig.getX(a)).toBe(fig.getX(c)); used.add(a).add(b).add(c); }
      expect(used.size).toBe(fig.count);
    }
    expect(LAMP).toBe(WHEEL + 2);
  });
  it('carry the bicycle already stood in place, under a rider leaning, one upright and on a scooter, and the walkers none', async () => {
    const { walkerGeometry, riderGeometry, CRANK, WHEEL } = await import('../web/src/engine/figures.ts');
    expect(walkerGeometry(THREE).getAttribute('bk0')).toBeUndefined();
    const g = riderGeometry(THREE), fig = g.getAttribute('fig'), [b0, b1, b2] = ['bk0', 'bk1', 'bk2'].map((k) => g.getAttribute(k));
    for (let i = 0; i < fig.count; i++) {
      const p = fig.getX(i);
      if (p < 6) { expect([b0.getX(i), b0.getY(i), b0.getZ(i)]).toEqual([0, 0, 0]); continue; }
      // the wheels on the ground, 1.04 m apart; the cranks about the bottom bracket; nothing of the bicycle higher than the bars
      if (p === WHEEL || p === WHEEL + 1) { expect(b0.getY(i)).toBeGreaterThanOrEqual(0); expect(b0.getY(i)).toBeLessThanOrEqual(0.68 + 1e-6); expect(Math.abs(Math.abs(b0.getX(i)) - 0.52)).toBeLessThanOrEqual(0.34 + 1e-6); }
      if (p === 14) expect(Math.hypot(b0.getX(i) - CRANK[0], b0.getY(i) - CRANK[1])).toBeLessThan(0.2);
      if (p >= 6 && p <= 14) for (const b of [b0, b1, b2]) { expect(b.getY(i)).toBeGreaterThan(0.05); expect(b.getY(i)).toBeLessThan(1.2); }
      // the handlebar rises and comes back as the rider sits up
      if (p === 13) { expect(b1.getY(i)).toBeGreaterThan(b0.getY(i)); expect(b1.getX(i)).toBeLessThan(b0.getX(i)); }
    }
  });
  it('hand the fragment shader ten numbers, no more than before they had faces: each one more is paid at every vertex', async () => {
    const { FIG_BODY, FIG_F } = await import('../web/src/engine/people-gl.ts');
    const count = (src: string) => [...src.matchAll(/varying (float|vec2|vec3|vec4) ([^;]+);/g)].reduce((n, m) => n + ({ float: 1, vec2: 2, vec3: 3, vec4: 4 } as Record<string, number>)[m[1]] * m[2].split(',').length, 0);
    expect(count(FIG_BODY)).toBe(10); expect(count(FIG_F)).toBe(10);
  });
  it('are drawn by the shader part for part: the parts it names are the shapes\' own', async () => {
    const { FIG_V } = await import('../web/src/engine/people-gl.ts'), { WHEEL, LAMP } = await import('../web/src/engine/figures.ts');
    expect(FIG_V).toContain(`else if(part>${WHEEL - 1}&&part<${WHEEL + 2}){ float c=`); expect(FIG_V).toContain(`bool fr=part==${LAMP};`);
  });
});

describe('the figures\' faces', () => {
  it('turn outward: every side of a tube faces away from its axis, as the shader stands it', async () => {
    const { riderGeometry } = await import('../web/src/engine/figures.ts');
    const g = riderGeometry(THREE), fig = g.getAttribute('fig'), idx = g.getIndex()!;
    // a tube up the figure's own height: the shader's n is then straight ahead, and the frame (ahead, up, left) is left-handed
    const at = (i: number) => new THREE.Vector3(fig.getZ(i), fig.getY(i) * 4, -fig.getW(i));
    let sides = 0;
    for (let k = 0; k < idx.count; k += 3) {
      const [a, b, c] = [idx.getX(k), idx.getX(k + 1), idx.getX(k + 2)]; if (fig.getY(a) === 2) continue;
      const A = at(a), n = at(b).sub(A).cross(at(c).sub(A)), mid = at(a).add(at(b)).add(at(c)).divideScalar(3);
      if (Math.abs(n.y) > 1e-6 && Math.hypot(n.x, n.z) < 1e-6) { expect(n.y * (mid.y - 2)).toBeGreaterThan(0); continue; } // an end
      expect(n.x * mid.x + n.z * mid.z).toBeGreaterThan(0); sides++;
    }
    expect(sides).toBeGreaterThan(100);
  });
});

describe('children on a busy link', () => {
  it('all walk in the slower of its two streams, as many as the two would have held, and none in the faster', () => {
    const kids = Array.from({ length: 24 }, (_, h) => (h === 8 ? 0.3 : 0)), m = { day: 'weekday', hour: 8, reading: null, field: {}, school: true, bell: 1 } as unknown as Moment;
    const st = (pace: -1 | 0 | 1) => ({ kind: 0, school: 0, pace, rhythm: { children: kids } }) as unknown as Parameters<typeof childShare>[0];
    expect(childShare(st(0), m)).toBeCloseTo(0.3, 6); expect(childShare(st(-1), m)).toBeCloseTo(0.6, 6); expect(childShare(st(1), m)).toBe(0);
  });
});

describe('a link children walk', () => {
  it('is walked at a child\'s pace where it has one walking speed and a school is near, and as before where none is', () => {
    const Q0 = plan({ tile, P, D, movement: null }), far = plan({ tile, P, D, movement: null, schools: new Float32Array([1e7, 1e7]) });
    expect(far.streams.map((s) => s.speed)).toEqual(Q0.streams.map((s) => s.speed));
    const one = Q0.streams.find((s) => s.mode === 'walk' && s.kind === 0 && !s.pace && s.speed > 1.25)!; expect(one).toBeTruthy();
    const Q1 = plan({ tile, P, D, movement: null, schools: new Float32Array([one.mx, one.mz]) }), same = Q1.streams.find((s) => s.link === one.link && s.dir === one.dir && s.kind === 0 && s.mode === 'walk')!;
    if (CHILDREN) { expect(same.speed).toBeLessThan(one.speed); expect(same.speed).toBeLessThan(1.25); } else expect(same.speed).toBe(one.speed);
    // a link with two speeds keeps both
    const two = Q0.streams.filter((s) => s.pace), two1 = Q1.streams.filter((s) => s.pace); expect(two1.map((s) => s.speed)).toEqual(two.map((s) => s.speed));
  });
});

describe('what people wear', () => {
  it('is the city\'s own: Melbourne\'s darker and longer in the sleeve and leg, Sydney\'s as it was', async () => {
    const { CLOTHES } = await import('../web/src/engine/people-gl.ts'), [dark, pale] = CLOTHES.split('#ifdef DARK')[1].split('#endif')[0].split('#else');
    const list = (src: string, name: string) => [...src.split(`vec3 ${name}_C[`)[1].split(';')[0].matchAll(/vec3\(([\d.]+),([\d.]+),([\d.]+)\)/g)].map((m) => 0.2126 * +m[1] + 0.7152 * +m[2] + 0.0722 * +m[3]);
    const cuts = (src: string, name: string) => [...src.split(`vec3 ${name}(`)[1].split('\n')[0].matchAll(/step\(vec4\(([^)]+)\)/g)].flatMap((m) => m[1].split(',').map(Number)).filter((v) => v < 2);
    const share = (src: string, name: string, under: number) => { const c = [0, ...cuts(src, name), 1], l = list(src, name); expect(l.length).toBe(c.length - 1); return l.reduce((n, v, i) => n + (v < under ? c[i + 1] - c[i] : 0), 0); };
    expect(share(dark, 'cloth', 0.1)).toBeGreaterThan(0.5); expect(share(pale, 'cloth', 0.1)).toBeLessThan(0.35); expect(share(dark, 'legs', 0.1)).toBeGreaterThan(share(pale, 'legs', 0.1));
    const long = (src: string) => 1 - +/SLEEVE=vec2\(([\d.]+),([\d.]+)\)/.exec(src)![2]; expect(long(dark)).toBeCloseTo(0.5); expect(long(pale)).toBeCloseTo(0.18);
    // below the waist, in the shares Viveka set on 2 January 2027
    const worn = (src: string) => { const n = Array(6).fill(0); let from = 0; const body = /float w=fract\(h\*16\.\); return (.*?); }/.exec(src)![1]; for (const m of body.matchAll(/w<([\d.]+)\?(\d)\./g)) { n[+m[2]] += +m[1] - from; from = +m[1]; } n[+/:(\d)\.$/.exec(body)![1]] += 1 - from; return n; };
    const [trousers, shorts, short, tights, long1] = worn(dark); expect(trousers / (trousers + shorts)).toBeCloseTo(0.8); expect(short + tights + long1).toBeCloseTo(0.5); expect(long1).toBeCloseTo(short + tights); expect(tights).toBeCloseTo(short);
    const p = worn(pale); expect(p[4] / (p[0] + p[4])).toBeCloseTo(0.2); expect((p[2] + p[3]) / (p[1] + p[2] + p[3])).toBeCloseTo(0.5); expect(p[3] / (p[2] + p[3])).toBeCloseTo(0.2);
    // hats: half caps, dark to light 80/20 in Melbourne and 60/40 in Sydney; straw to felt 20/80 and 80/20; white shoes to black 20/80 and 60/40
    expect(CLOTHES).toContain('bool capped(float h2){ return fract(h2*43.)<.5; }'); const num = (src: string, name: string) => +new RegExp(name + '=([\\d.]+)').exec(src)![1];
    expect(share(dark, 'capCol', 0.1)).toBeCloseTo(0.8); expect(share(pale, 'capCol', 0.1)).toBeCloseTo(0.6); expect([num(dark, 'STRAW'), num(pale, 'STRAW')]).toEqual([0.2, 0.8]); expect([num(dark, 'WHITE_SHOES'), num(pale, 'WHITE_SHOES')]).toEqual([0.2, 0.6]);
    const of = (id: string) => JSON.parse(readFileSync(new URL(`../shared/cities/${id}.json`, import.meta.url), 'utf8')).wardrobe; expect(of('melbourne')).toBe('dark'); expect(of('sydney')).toBeUndefined();
  });
});
