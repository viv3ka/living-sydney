import { describe, expect, it } from 'vitest';
import { Vector3 } from 'three';
import { axes, paintAt, readPieces, type Art } from '../shared/graffiti.ts';
import { GraffitiSource } from '../server/src/core/graffiti.ts';
import { toLat, toLon } from '../shared/geo.ts';
import { WallIndex } from '../web/src/engine/walls.ts';
import { surface } from '../web/src/live/graffiti.ts';

const art: Art = { lon: toLon(100), lat: toLat(-200), foot: 2, faces: 0, w: 4, h: 2, strokes: [{ c: '#d8321f', w: 90, k: 'spray', p: [0, 0, 4000, 2000] }] }, piece = { id: 'g-0123456789ab', title: ' Bolt ', artist: null, by: 'Ann', t: 5, known: 'seen', art };
/** A wall along z = -200 facing north, from x 90 to 110, with a window let in 0.25 m from x 100.5 to 101.5: each face two triangles. */
function wall() { const P: number[] = [], I: number[] = [], face = (x0: number, x1: number, z: number) => { const n = P.length / 4; for (const [x, y] of [[x0, 0], [x1, 0], [x1, 8], [x0, 8]]) P.push((x - 100) * 16, y * 16, (z + 200) * 16, 0); I.push(n, n + 2, n + 1, n, n + 3, n + 2); }; face(90, 100.5, -200); face(100.5, 101.5, -199.75); face(101.5, 110, -200); return new WallIndex(Int16Array.from(P), Uint16Array.from(I), 100, -200); }

describe('graffiti', () => {
  it('takes from the wiki only what it can draw', () => {
    expect(readPieces({ graffiti: [piece] })).toEqual([{ ...piece, title: 'Bolt' }]);
    for (const bad of [null, {}, { ...piece, id: '../x' }, { ...piece, art: { ...art, w: 1e9 } }, { ...piece, art: { ...art, strokes: [{ ...art.strokes[0], c: 'url(x)' }] } }, { ...piece, art: { ...art, strokes: [{ ...art.strokes[0], p: [1, 2, null, 4] }] } }]) expect(readPieces({ graffiti: [bad] })).toEqual([]); expect(readPieces('x')).toEqual([]);
  });
  it('knows which way is right for someone facing the wall', () => { const near = (a: number[], b: number[]) => a.forEach((v, i) => expect(v).toBeCloseTo(b[i])); near(axes(0).out, [0, -1]); near(axes(0).right, [-1, 0]); near(axes(90).out, [1, 0]); near(axes(90).right, [0, -1]); });
  it('finds a wall along a ray, and which way it faces', () => { const w = wall(), h = w.ray(new Vector3(95, 3, -230), new Vector3(0, 0, 1), 60)!; expect(h.d).toBeCloseTo(30); expect(Math.abs(h.n.z)).toBeCloseTo(1); expect(w.ray(new Vector3(95, 3, -230), new Vector3(0, 0, 1), 20)).toBeNull(); expect(w.ray(new Vector3(95, 30, -230), new Vector3(0, 0, 1), 60)).toBeNull(); });
  it('lays paint on the wall and not across the window', () => {
    const w = wall(), s = surface(art, (o, d, f) => w.ray(o, d, f))!; expect(s.out).toBeCloseTo(0, 1); const at = (x: number) => s.on[Math.floor(s.rows / 2) * s.cols + Math.floor(((102 - x) / 4) * s.cols)]; expect([at(98.5), at(100.2), at(101), at(101.8)]).toEqual([1, 1, 0, 1]);
    expect(surface({ ...art, lat: toLat(-205) }, (o, d, f) => w.ray(o, d, f))).toBeNull();
  });
  it('asks the wiki once a minute, and keeps what it had while there is no answer', async () => {
    let n = 0, ok = true; const s = new GraffitiSource('melbourne', 'http://wiki:8820/', 'https://wiki.example', (async (u: string) => { n++; expect(u).toBe('http://wiki:8820/api/melbourne/graffiti'); return ok ? Response.json({ graffiti: [piece] }) : new Response('', { status: 500 }); }) as any);
    expect((await s.walls(1e6)).pieces).toHaveLength(1); await s.walls(1e6 + 5e4); expect(n).toBe(1); ok = false; expect((await s.walls(1e6 + 7e4)).pieces).toHaveLength(1); expect(n).toBe(2); expect((await new GraffitiSource('melbourne', undefined, undefined).walls())).toEqual({ wiki: null, pieces: [] });
  });
  it('sends the painter to the wiki with the place', () => expect(paintAt('https://wiki.example', 'melbourne', { ...art, lon: 144.97, lat: -37.81 })).toBe('https://wiki.example/melbourne/graffiti/new?at=144.9700000,-37.8100000,2.00,0.0&size=4,2'));
});
