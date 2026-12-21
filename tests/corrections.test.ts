import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { createServer, type Server } from 'node:http';
import type { AddressInfo } from 'node:net';
import { Corrections, LIMITS, readCorrection } from '../server/src/core/corrections.ts';

const NOW = Date.parse('2026-12-08T02:00:00Z');
const SYDNEY = { south: -34.1, west: 150.27, north: -33.6, east: 151.4 };
const id = (n: number) => `00000000-0000-4000-8000-${String(n).padStart(12, '0')}`;
const ana = id(1);
const base = (n: number) => ({ id: id(n), author: ana, t: NOW - 1000, bake: 'acfe1dcf21', lat: -33.8731, lon: 151.2111, basis: 'seen' });
const species = (n: number, o: object = {}) => ({ ...base(n), thing: 'tree', claim: 'species', value: 'Ficus rubiginosa', was: 'Platanus × hispanica', ...o });
const height = (n: number, o: object = {}) => ({ ...base(n), thing: 'tree', claim: 'height', value: 18.5, was: 12, basis: 'measured', ...o });
const name = (n: number, o: object = {}) => ({ ...base(n), thing: 'building', claim: 'name', value: 'Queen Victoria Building', ...o });
const absent = (n: number, o: object = {}) => ({ ...base(n), thing: 'tree', claim: 'absent', ...o });
const present = (n: number, o: object = {}) => ({ ...base(n), thing: 'tree', claim: 'present', ...o });
const read = (x: unknown) => readCorrection(x, SYDNEY, NOW);

describe('a correction', () => {
  it('is read with nothing in it but what a correction holds', () => {
    expect(read({ ...species(1), admin: true, value: '  Ficus   rubiginosa ' })).toEqual(species(1));
    expect(read(height(2))).toEqual(height(2));
    expect(read(name(3))).toEqual(name(3));
    expect(read({ ...absent(4), value: 'x' })).toEqual(absent(4));
    expect(read(present(5))).toEqual(present(5));
    expect(read(height(6, { thing: 'building', value: 309.04, was: undefined }))).toMatchObject({ thing: 'building', value: 309 });
    expect(read({ ...species(7), id: id(7).toUpperCase(), lat: -33.87310004 })).toMatchObject({ id: id(7), lat: -33.8731 });
    expect(read(species(8, { was: undefined }))).not.toHaveProperty('was');
  });

  it('is refused, with the reason, when it is not well formed', () => {
    const bad: [unknown, RegExp][] = [
      [null, /not a correction/], [[species(1)], /not a correction/],
      [species(1, { id: 'x' }), /id/], [species(1, { author: 7 }), /author/],
      [species(1, { t: '2026' }), /time/], [species(1, { t: NOW + LIMITS.ahead + 1 }), /future/], [species(1, { t: NOW - LIMITS.behind - 1 }), /long ago/],
      [species(1, { bake: '' }), /bake/], [species(1, { bake: '<v>' }), /bake/],
      [species(1, { lat: '1' }), /place/], [species(1, { lat: 42.36, lon: -71.06 }), /outside this city/],
      [species(1, { basis: 'heard' }), /basis/], [species(1, { thing: 'road' }), /thing/], [species(1, { claim: 'delete' }), /claim/],
      [species(1, { value: 'ficus' }), /botanical/], [species(1, { value: 'Ficus <b>' }), /botanical/], [species(1, { value: 'See http://x.example' }), /botanical/],
      [species(1, { thing: 'building' }), /only a tree/], [species(1, { was: 'nope!' }), /was/],
      [height(2, { value: 0 }), /height/], [height(2, { value: 121 }), /height/], [height(2, { value: '18' }), /height/], [height(2, { was: -1 }), /was/],
      [name(3, { thing: 'tree' }), /only a building/], [name(3, { value: '' }), /name/], [name(3, { value: 'A'.repeat(81) }), /name/], [name(3, { value: '<script>' }), /name/],
      [present(5, { thing: 'building' }), /only a tree/],
    ];
    for (const [x, why] of bad) expect(read(x), JSON.stringify(x)).toMatch(why);
  });

  it('may name a tree as botanists do, and a building in any script', () => {
    for (const value of ['Ficus', 'Platanus × hispanica', 'Lophostemon confertus', 'Eucalyptus sp.', 'Acer palmatum var. dissectum', "Magnolia grandiflora 'Little Gem'"])
      expect(read(species(1, { value }))).toMatchObject({ value });
    for (const value of ['St Mary’s Cathedral', 'AMP Centre (Quay Quarter Tower)', '1 Bligh Street', '悉尼塔', 'Café Zoë & Co.'])
      expect(read(name(1, { value }))).toMatchObject({ value });
  });

  it('is taken anywhere when the server knows no city', () => {
    expect(readCorrection(species(1, { lat: 42.36, lon: -71.06 }), null, NOW)).toMatchObject({ lat: 42.36 });
  });
});

describe('corrections', () => {
  it('are kept in the order they came, once each', () => {
    const c = new Corrections(':memory:', SYDNEY);
    expect(c.after(0)).toEqual({ corrections: [], cursor: 0, more: false });
    expect(c.add([species(1), height(2)], NOW)).toEqual({ accepted: 2, rejected: [], cursor: 2 });
    // sent again with one new and one bad: only the new one is kept
    const second = c.add([height(2), name(3), height(4, { value: 999 })], NOW);
    expect(second.accepted).toBe(1);
    expect(second.rejected).toEqual([{ id: id(4), why: expect.stringMatching(/height/) }]);
    expect(c.after(0).corrections).toEqual([species(1), height(2), name(3)]);

    const page = c.after(0, 2);
    expect(page.corrections).toHaveLength(2); expect(page.more).toBe(true);
    const rest = c.after(page.cursor, 2);
    expect(rest.corrections).toEqual([name(3)]); expect(rest.more).toBe(false);
    expect(c.after(rest.cursor)).toEqual({ corrections: [], cursor: rest.cursor, more: false }); // a cursor is a place, not a count
    c.close();
  });

  it('two people may disagree: both are kept', () => {
    const c = new Corrections(':memory:', SYDNEY);
    c.add([species(1), species(2, { author: id(9), value: 'Ficus macrophylla' })], NOW);
    expect(c.after(0).corrections.map((x: any) => x.value)).toEqual(['Ficus rubiginosa', 'Ficus macrophylla']);
    c.close();
  });
});

describe('over HTTP', () => {
  let server: Server, url: string, c: Corrections;
  beforeAll(async () => {
    c = new Corrections(':memory:', SYDNEY);
    server = createServer((req, res) => { c.handle(req, res, new URL(req.url ?? '/', 'http://x')).catch(() => res.writeHead(500).end()); });
    await new Promise<void>((ok) => server.listen(0, '127.0.0.1', ok));
    url = `http://127.0.0.1:${(server.address() as AddressInfo).port}/api/corrections`;
  });
  afterAll(() => { server.close(); c.close(); });
  const post = (body: unknown, headers: Record<string, string> = { 'content-type': 'application/json' }) =>
    fetch(url, { method: 'POST', headers, body: typeof body === 'string' ? body : JSON.stringify(body) });
  const now = (x: any) => ({ ...x, t: Date.now() - 1000 });

  it('takes corrections and gives them back', async () => {
    const r = await post({ corrections: [now(species(1)), now(absent(2))] });
    expect(r.status).toBe(200); expect(await r.json()).toMatchObject({ accepted: 2, rejected: [], cursor: 2 });
    const g = await (await fetch(url + '?after=1')).json();
    expect(g.corrections).toHaveLength(1); expect(g.corrections[0]).toMatchObject({ claim: 'absent' }); expect(g.cursor).toBe(2);
  });

  it('refuses what is not a well-made request', async () => {
    expect((await post({ corrections: [now(species(3))] }, { 'content-type': 'text/plain' })).status).toBe(415);
    expect((await post('{not json')).status).toBe(400);
    expect((await post({ corrections: [] })).status).toBe(400);
    expect((await post({ corrections: Array(LIMITS.batch + 1).fill(now(species(3))) })).status).toBeGreaterThanOrEqual(400);
    expect((await post({ corrections: [{ ...now(species(4)), value: 'x'.repeat(LIMITS.body) }] })).status).toBe(413);
    expect((await fetch(url + '?after=-1')).status).toBe(400);
    expect((await fetch(url, { method: 'DELETE' })).status).toBe(405);
    expect((await fetch(url + '/x')).status).toBe(404);
  });
});
