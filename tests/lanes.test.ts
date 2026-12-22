import { describe, expect, it } from 'vitest';
import { LaneLine, RoadIndex, arrange, corner, kerbLane, lanesOf, roadWay, type Car, type Ground, type LaneAt, type Lanes, type Line, type RoadHit } from '../web/src/engine/lanes.ts';
import { along, despike, rounded } from '../web/src/live/despike.ts';
import { Path, faintness, runnable } from '../web/src/live/fleet.ts';

/** A ribbon as the bake lays one (tools/bake/bake.py ribbon): two vertices a station, at -1 and +1 across (bytes 0 and 255),
 *  positions in 1/16 m from the tile's centre (x, y, z, along). */
function ribbon(pts: [number, number][], w: number, mat: number, info: number, flipAcross = false, stored = w) {
  const n = pts.length, P = new Int16Array(n * 2 * 4), A = new Uint8Array(n * 2 * 4), I: number[] = [];
  for (let i = 0; i < n; i++) {
    const [x, z] = pts[i], [nx, nz] = pts[Math.min(i + 1, n - 1)], [px, pz] = pts[Math.max(i - 1, 0)], dx = nx - px, dz = nz - pz, L = Math.hypot(dx, dz), ux = -dz / L, uz = dx / L;
    for (const [k, s] of [[0, -1], [1, 1]] as const) {
      const v = i * 2 + k; P.set([Math.round((x + ux * s * w / 2) * 16), 0, Math.round((z + uz * s * w / 2) * 16), 0], v * 4);
      A.set([mat, (flipAcross ? -s : s) > 0 ? 255 : 0, stored * 4, info], v * 4);
    }
    if (i) I.push((i - 1) * 2, (i - 1) * 2 + 1, i * 2, (i - 1) * 2 + 1, i * 2 + 1, i * 2);
  }
  return [P, A, Uint32Array.from(I)] as [Int16Array, Uint8Array, Uint32Array];
}
const hit = (): RoadHit => ({ d: 0, gx: 0, gz: 0, w: 0, lanes: 0, oneway: false, mat: 0, y: 0 });
const NORTH: [number, number] = [0, -1], SOUTH: [number, number] = [0, 1], EAST: [number, number] = [1, 0];

describe('the road a bus is on', () => {
  // a four-lane two-way street (material 30) 14 m wide in a tile centred at (500, -500), running north along x = 500 from z = -400 to -600
  const street = new RoadIndex(500, -500, [ribbon([[0, 100], [0, -100]], 14, 30, 4)]);

  it('finds the ribbon under a point, how far across it, and which way across runs', () => {
    const h = hit();
    expect(street.at(497, -500, 0, h)).toBe(true);
    expect(h.w).toBe(14); expect(h.lanes).toBe(4); expect(h.oneway).toBe(false); expect(h.mat).toBe(30);
    expect(Math.abs(h.d)).toBeCloseTo(3, 3);
    expect(Math.abs(h.gx)).toBeCloseTo(1, 5); expect(h.gz).toBeCloseTo(0, 5);
    expect(street.at(490, -500, 0, h)).toBe(false); // off the street, on the footpath
    expect(street.at(497, -500, 20, h)).toBe(false); // on a bridge over it
  });

  it('moves a bus into the lane by its left kerb, whichever way the ribbon was laid', () => {
    for (const flip of [false, true]) {
      const idx = new RoadIndex(500, -500, [ribbon([[0, 100], [0, -100]], 14, 30, 4, flip)]), h = hit();
      // four lanes of 3 m in 12 m (14 less 2 m of margin): the kerb lanes' middles 4.5 m either side of the middle
      for (const x0 of [500, 503, 496]) {
        idx.at(x0, -500, 0, h);
        const north = kerbLane(h, ...NORTH)!, south = kerbLane(h, ...SOUTH)!;
        expect(x0 + north * h.gx).toBeCloseTo(495.5, 3); // west of the middle, going north
        expect(x0 + south * h.gx).toBeCloseTo(504.5, 3); // east of it, going south
      }
    }
  });

  it('keeps a one-lane street\'s two ways apart, and a one-way lane in its middle', () => {
    const lane = (info: number) => { const idx = new RoadIndex(500, -500, [ribbon([[0, 100], [0, -100]], 6, 30, info)]), h = hit(); idx.at(500, -500, 0, h); return 500 + kerbLane(h, ...NORTH)! * h.gx; };
    expect(lane(1)).toBeCloseTo(499, 3); // two-way: a quarter of its 4 m left of the middle
    expect(lane(1 | 16)).toBeCloseTo(500, 3);
  });

  it('says nothing where the ribbon crosses the way of travel, or has no lanes (a junction)', () => {
    const h = hit(); street.at(500, -500, 0, h);
    expect(kerbLane(h, ...EAST)).toBeNull();
    // a junction's surface is stored with no width
    const junction = new RoadIndex(500, -500, [ribbon([[0, 100], [0, -100]], 14, 30, 0, false, 0)]);
    expect(junction.at(500, -500, 0, h)).toBe(true); expect(h.w).toBe(0); expect(kerbLane(h, ...NORTH)).toBeNull();
  });

  it('keeps only roads a bus drives on', () => {
    const idx = new RoadIndex(500, -500, [ribbon([[0, 100], [0, -100]], 3, 28, 0), ribbon([[50, 100], [50, -100]], 6, 39, 2)]), h = hit();
    expect(idx.size).toBe(2); // the busway's two triangles, not the footpath's
    expect(idx.at(500, -500, 0, h)).toBe(false);
    expect(idx.at(550, -500, 0, h)).toBe(true); expect(h.mat).toBe(39);
  });

  it('picks the surface nearest the bus where a bridge crosses a street', () => {
    const P0 = ribbon([[0, 100], [0, -100]], 14, 30, 4), P1 = ribbon([[-100, 0], [100, 0]], 10, 31, 2);
    for (let v = 0; v < P1[0].length / 4; v++) P1[0][v * 4 + 1] = 12 * 16;
    const idx = new RoadIndex(500, -500, [P0, P1]), h = hit();
    idx.at(500, -500, 0.3, h); expect(h.mat).toBe(30); expect(h.y).toBe(0);
    idx.at(500, -500, 12.3, h); expect(h.mat).toBe(31); expect(h.y).toBe(12);
  });
});

describe('the corner a bus turned between fixes', () => {
  it('meets the way it was heading with the way it now heads', () => {
    expect(corner(0, 0, 0, 60, -60, 90)).toEqual([expect.closeTo(0, 6), expect.closeTo(-60, 6)]);
    expect(corner(0, 0, 90, 40, 50, 180)).toEqual([expect.closeTo(40, 6), expect.closeTo(0, 6)]);
  });
  it('goes straight when it barely turned, the fixes are close, or the lines meet behind it', () => {
    expect(corner(0, 0, 0, 5, -80, 10)).toBeNull();
    expect(corner(0, 0, 0, 6, -6, 90)).toBeNull();
    expect(corner(0, 0, 0, 60, 60, 90)).toBeNull(); // the new fix is behind where it was heading
    expect(corner(0, 0, 0, 60, -60, 270)).toBeNull(); // it would have to drive away from the new fix
  });
});

describe('the lanes each way', () => {
  it('splits a two-way road\'s lanes between its ways, and gives a one-way road all of its own', () => {
    const lanes = (w: number, info: number) => { const idx = new RoadIndex(500, -500, [ribbon([[0, 100], [0, -100]], w, 30, info)]), h = hit(), L: Lanes = { shift: 0, n: 0, width: 0 }; idx.at(500, -500, 0, h); lanesOf(h, ...NORTH, L); return L; };
    expect(lanes(14, 4)).toMatchObject({ n: 2, width: 3 });
    expect(lanes(14, 4 | 16)).toMatchObject({ n: 4, width: 3 });
    expect(lanes(6, 1)).toMatchObject({ n: 1, width: 2 });
  });
});

describe('buses in traffic', () => {
  // all heading north (-z) up a street whose kerb lane is 4.5 m left of where they are, lanes 3 m apart
  const bus = (z: number, o: Partial<Car> = {}): Car => ({ x: 0, z, dx: 0, dz: -1, kerb: 4.5, lw: 3, nl: 2, len: 12, stopAt: 0, inward: 0, back: 0, ...o });
  const at = (c: Car) => [c.x - (c.kerb - c.inward), c.z + c.back]; // left of north is -x; back is +z

  it('queues buses at one stop in the order they stopped, the later behind', () => {
    const first = bus(0, { stopAt: 100 }), second = bus(-3, { stopAt: 200 }), third = bus(2, { stopAt: 300 });
    arrange([third, second, first]);
    expect(at(first)).toEqual([-4.5, 0]);
    for (const c of [first, second, third]) expect(c.inward).toBe(0);
    const z = [first, second, third].map((c) => at(c)[1]);
    expect(z[1] - z[0]).toBeCloseTo(14, 6); expect(z[2] - z[1]).toBeCloseTo(14, 6); // a bus length and 2 m apart, behind going north
  });

  it('lets a bus that stopped later stand ahead where its fix is well ahead', () => {
    const first = bus(0, { stopAt: 100 }), second = bus(-12, { stopAt: 200 }); arrange([first, second]);
    expect(at(second)[1]).toBeCloseTo(-14, 6);
  });

  it('passes a stopped bus in the inner lane, and keeps to the kerb once clear', () => {
    const stopped = bus(0, { stopAt: 100 }), passing = bus(10), clear = bus(-20); arrange([stopped, passing, clear]);
    expect(passing.inward).toBe(3); expect(passing.back).toBe(0);
    expect(clear.inward).toBe(0);
  });

  it('pulls out to pass a stopped bus where there is one lane its way, and falls in behind a moving one', () => {
    const stopped = bus(0, { stopAt: 100, nl: 1 }), passing = bus(10, { nl: 1 }); arrange([stopped, passing]);
    expect(passing.inward).toBe(3); expect(passing.back).toBe(0);
    const ahead = bus(0, { nl: 1 }), behind = bus(8, { nl: 1 }); arrange([ahead, behind]);
    expect(ahead.back + ahead.inward).toBe(0); expect(behind.inward).toBe(0); expect(at(behind)[1] - at(ahead)[1]).toBeCloseTo(14, 6);
  });

  it('pays no heed to buses going the other way', () => {
    const south = bus(0, { dz: 1, stopAt: 100, kerb: -4.5 }), north = bus(0, { stopAt: 200 }); arrange([south, north]);
    expect(north.back).toBe(0); expect(north.inward).toBe(0);
  });
});

describe('a track\'s spikes', () => {
  const track = (pts: [number, number][]) => Float32Array.from(pts.flatMap(([x, z]) => [x, z, 3, 1]));
  const pts = (p: Float32Array) => Array.from({ length: p.length / 4 }, (_, i) => [p[i * 4], p[i * 4 + 1]]);

  it('drops a point that steps aside and back (Metro at Martin Place)', () => {
    const p = track([[139.1, -324.9], [131.4, -253.3], [125.7, -199.5], [118.9, -187.7], [123.2, -175.9], [117.5, -122.2], [113.6, -86.4]]);
    expect(pts(despike(p))).not.toContainEqual([expect.closeTo(118.9, 3), expect.closeTo(-187.7, 3)]);
    expect(despike(p).length / 4).toBe(6);
  });

  it('keeps a tight corner, a gentle curve, and both ends', () => {
    const corner = track([[0, 100], [0, 20], [4, 4], [20, 0], [100, 0]]), curve = track(Array.from({ length: 12 }, (_, i) => [Math.sin(i / 10) * 300, -Math.cos(i / 10) * 300] as [number, number]));
    expect(despike(corner)).toBe(corner); expect(despike(curve)).toBe(curve);
    const short = track([[0, 0], [5, 10], [0, 20]]); expect(despike(short)).toBe(short);
  });
});

describe('a bus line\'s corners', () => {
  const line = (pts: [number, number, number][]) => Float32Array.from(pts.flatMap(([x, z, y]) => [x, z, y, 0]));
  it('rounds a right-angle turn into a curve that keeps clear of the corner, its ends where they were', () => {
    const { p, at } = rounded(line([[0, 100, -1], [0, 0, -1], [100, 0, -1]]));
    const n = p.length / 4, pts = Array.from({ length: n }, (_, i) => [p[i * 4], p[i * 4 + 1]]);
    expect(pts[0]).toEqual([0, 100]); expect(pts[n - 1]).toEqual([100, 0]);
    expect(n).toBeGreaterThan(8);
    // the curve's middle stands off the corner by about (√2 - 1) of a 14 m radius over √2, as a quadratic does
    const mid = pts[Math.floor(n / 2)]; expect(Math.hypot(mid[0], mid[1])).toBeGreaterThan(3); expect(Math.hypot(mid[0], mid[1])).toBeLessThan(8);
    // never cutting further in than the corner's own legs allow, and every point on the ground
    for (const [x, z] of pts) { expect(x).toBeGreaterThanOrEqual(-1e-3); expect(z).toBeGreaterThanOrEqual(-1e-3); }
    for (let i = 0; i < n; i++) expect(p[i * 4 + 2]).toBe(-1);
    expect(at[0]).toBe(0); expect(at[n - 1]).toBe(200); for (let i = 1; i < n; i++) expect(at[i]).toBeGreaterThanOrEqual(at[i - 1]);
  });
  it('rounds a turn no wider than its legs allow, and leaves a straight line and a gentle bend alone', () => {
    const { p } = rounded(line([[0, 10, -1], [0, 0, -1], [10, 0, -1]])), n = p.length / 4;
    for (let i = 0; i < n; i++) expect(Math.min(p[i * 4], p[i * 4 + 1])).toBeLessThanOrEqual(4.5 + 1e-3);
    expect(rounded(line([[0, 0, -1], [0, -50, -1], [0, -100, -1]])).p.length / 4).toBe(3);
    expect(rounded(line([[0, 0, -1], [0, -50, -1], [5, -100, -1]])).p.length / 4).toBe(3);
  });
  it('carries values given at each point to the rounded line\'s points', () => {
    const q = line([[0, 100, -1], [0, 0, -1], [100, 0, -1]]), r = rounded(q), k = along(q, [1, 2, 3], r.at);
    expect(k[0]).toBe(1); expect(k[k.length - 1]).toBe(3);
    for (let i = 0; i < k.length; i++) expect(k[i]).toBeCloseTo(1 + r.at[i] / 100, 5);
  });
});

describe('a bus line\'s lane', () => {
  // a line running north along x = 500 from z = -400 to -600, down the middle of a four-lane two-way street 14 m wide, then
  // (from z = -500) one 22 m wide with six lanes
  const narrow = ribbon([[0, 100], [0, 0]], 14, 30, 4), wide = ribbon([[0, 0], [0, -100]], 22, 31, 6);
  const idx = new RoadIndex(500, -500, [narrow, wide]);
  const ground = (loaded = true): Ground => ({ loaded: () => loaded, height: () => 0, road: (x, z, y, out, reach) => idx.at(x, z, y, out, reach) });
  const line = (x = 500): Line => ({ len: 200, at: (s, o: any) => { o.x = x; o.z = -400 - s; o.y = -1; o.tx = 0; o.tz = -1; o.u = 0; return o; } });
  const at = (L: LaneLine, s: number, sgn = 1) => { const o: LaneAt = { kerb: 0, lw: 0, nl: 0 }; return L.at(s, sgn, o) ? o : null; };

  it('gives the kerb lane on the left each way, where the road is all one width', () => {
    const L = new LaneLine(line(), ground());
    expect(at(L, 40)).toMatchObject({ kerb: expect.closeTo(4.5, 3), lw: 3, nl: 2 }); // going north, 4.5 m to the west
    expect(at(L, 40, -1)).toMatchObject({ kerb: expect.closeTo(4.5, 3), nl: 2 }); // going south, as far to its own left, the east
  });

  it('takes the same lane from a line a few metres off the middle of the road: a fix\'s sideways error is no matter', () => {
    const on = at(new LaneLine(line(500), ground()), 40)!, off = at(new LaneLine(line(497), ground()), 40)!;
    expect(500 - on.kerb).toBeCloseTo(497 - off.kerb, 3);
  });

  it('moves across gradually where the road widens, over tens of metres either side', () => {
    const L = new LaneLine(line(), ground()), k = [50, 80, 90, 100, 110, 120, 150].map((s) => at(L, s)!.kerb);
    expect(k[0]).toBeCloseTo(4.5, 3); expect(k[6]).toBeCloseTo(8.5, 3); // 20.4 m usable in six lanes of 3.4 m: 8.5 m out
    for (let i = 1; i < k.length; i++) expect(k[i]).toBeGreaterThanOrEqual(k[i - 1] - 1e-6);
    for (let i = 1; i < k.length; i++) expect(k[i] - k[i - 1]).toBeLessThan(2);
  });

  it('knows nothing where its ground has not loaded, and looks again once it has', () => {
    let loaded = false; const g = ground(); const L = new LaneLine(line(), { ...g, loaded: () => loaded });
    expect(at(L, 40)).toBeNull(); loaded = true; expect(at(L, 40)).not.toBeNull();
  });
});

describe('a bus line that passes the same street twice', () => {
  // up a street on one side to its terminus, and back down the other side 6 m over: the same places, 1 km apart along it
  const P = new Path(Float32Array.from([[0, 0], [0, -1000], [6, -1000], [6, 0]].flatMap(([x, z]) => [x, z, -1, 0])));
  it('matches a fix to the nearer pass when it knows nothing else', () => {
    expect(P.project(3.5, -500)[0]).toBeCloseTo(1506, 0); // the way back, 2.5 m off, not the way up, 3.5 m off
  });
  it('matches a fix to the pass that runs the way the bus goes', () => {
    expect(P.project(3.5, -500, -1, 0, -1)[0]).toBeCloseTo(500, 0); // going north: the way up
    expect(P.project(2.5, -500, -1, 0, 1)[0]).toBeCloseTo(1506, 0); // going south: the way back, though the way up is nearer
  });
  it('matches where a bus is drawn to the pass of the line its fix is on', () => {
    expect(P.project(3.5, -480, 500)[0]).toBeCloseTo(480, 0);
    expect(P.project(3.5, -480)[0]).toBeGreaterThan(1000);
  });
  it('knows a run along a line that no bus could make', () => {
    expect(runnable(2197, 121, 14.4)).toBe(false); // sent 2.2 km round a terminus loop in 14 s, its fix 121 m on
    expect(runnable(824, 798, 22)).toBe(true); // an express on the motorway, 37 m/s along a straight road: as far as straight
    expect(runnable(400, 50, 20)).toBe(true); // round a turning loop, 20 m/s
  });
});

describe('a bus racing to catch up with where it really is', () => {
  it('is drawn wholly at a speed a bus could go, and fainter the faster it goes past that', () => {
    expect(faintness(12, 11)).toBe(1); // an ordinary run between fixes
    expect(faintness(33, 27)).toBe(1); // an express on the motorway, a little faster than it says
    expect(faintness(40, 6)).toBeCloseTo(0.5); // twice as fast as a bus could go on the streets
    expect(faintness(60, 6)).toBeCloseTo(1 / 3); // three times as fast
    expect(faintness(84, 6)).toBe(0.25); // 1.5 km in 18 s after a gap in its feed: as faint as it gets
  });
});

describe('a standing bus on a line laid for it', () => {
  // a road running east-west: across it is north-south
  const road = (w = 9): RoadHit => ({ d: 0, gx: 0, gz: 1, w, lanes: 2, oneway: false, mat: 30, y: 0 });
  const deg = (h: number): [number, number] => [Math.sin((h * Math.PI) / 180), -Math.cos((h * Math.PI) / 180)];
  it('stands along its road, not along the heading its GPS reports while it stands', () => {
    const [x, z] = roadWay(road(), ...deg(70))!; expect(x).toBeCloseTo(1); expect(z).toBeCloseTo(0); // heading 70: east
    const [x2] = roadWay(road(), ...deg(250))!; expect(x2).toBeCloseTo(-1); // heading 250: west
  });
  it('keeps its heading where the road under it runs across it, or says nothing of its way', () => {
    expect(roadWay(road(), ...deg(10))).toBeNull(); // a cross street at a corner
    expect(roadWay(road(0), ...deg(80))).toBeNull(); // a junction's surface
  });
  it('faces along its road where its route\'s line runs a little askew of it, and no further', () => {
    const [x] = roadWay(road(), ...deg(102), 0.87)!; expect(x).toBeCloseTo(1); // its line 12 degrees off the road: along the road
    expect(roadWay(road(), ...deg(130), 0.87)).toBeNull(); // 40 degrees off: its line's way, a turn
  });
});
