import { describe, expect, it } from 'vitest';
import { RoadIndex, corner, kerbLane, type RoadHit } from '../web/src/engine/lanes.ts';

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
