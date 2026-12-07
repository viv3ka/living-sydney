// One mark to a layer in each 6 m cell (`World.put` in web/src/live/world.ts, through `Cells`): a sensor that counts keeps
// its layer's mark over one shown as its usual, in whichever order they come; among equals the first keeps it, as before.
import { describe, expect, it } from 'vitest';
import { Cells } from '../web/src/live/cells.ts';
import { layerOfEntity } from '../web/src/live/layers.ts';
import { toX, toZ } from '../shared/geo.ts';
import { CITY } from '../shared/city.ts';
import type { Basis, Entity } from '../shared/model.ts';

// in the shape the three adapters make (server/src/adapters/roads/melbourne-sensors.ts and melbourne-counts.ts; a counter
// shown as its usual is `usualEntity` in _quality.ts: the same id, place and label, its basis estimated)
const sensor = (source: string, id: string, label: string, lat: number, lon: number, basis: Basis): Entity =>
  ({ id: `${source}:${id}`, kind: 'sensor', source, basis, label, lat, lon, t: 0, props: {} });
const ped = (id: string, name: string, lat: number, lon: number, basis: Basis = 'observed') => sensor('com-pedestrian-past-hour', id, `Pedestrian counter, ${name}`, lat, lon, basis);
const line = (id: string, name: string, lat: number, lon: number, basis: Basis = 'estimated') => sensor('com-transport-activity-counts', id, `Count line, ${name}`, lat, lon, basis);
const casey = (id: string, name: string, lat: number, lon: number, basis: Basis = 'observed') => sensor('casey-pedestrian-hourly', id, `Pedestrian counter, ${name}`, lat, lon, basis);

/** what `World.put` keeps of these, in this order: each drawn mark's id and lift */
function draw(es: (Entity & { layer?: string })[], selected: string | null = null): Map<string, number> {
  const c = new Cells(), marks = new Map<string, number>();
  for (const e of es) {
    const p = c.place(e.id, toX(e.lon), toZ(e.lat), e.layer ?? 'people', e.basis === 'observed', selected);
    if (!p) continue;
    if (p.drop) marks.delete(p.drop);
    marks.set(e.id, p.lift);
  }
  return marks;
}

/** `World.put` as it was before: one mark to a layer in a cell, the first, besides the selected one's */
function drawBefore(es: (Entity & { layer?: string })[], selected: string | null = null): Map<string, number> {
  const spots = new Map<string, number>(), marks = new Map<string, number>();
  for (const e of es) {
    const x = toX(e.lon), z = toZ(e.lat), k = `${Math.round(x / 6)},${Math.round(z / 6)}`, lk = k + (e.layer ?? 'people'), n = spots.get(k) ?? 0;
    if (n && e.id !== selected && spots.has(lk)) continue;
    spots.set(lk, 1); spots.set(k, n + 1); marks.set(e.id, 1 + n * 0.9);
  }
  return marks;
}

const AT = [-37.81304, 144.95156] as const;

describe('one mark to a layer in a cell', () => {
  it('goes to a counter that counts over a count line shown as its usual, whichever comes first', () => {
    const p = ped('167', 'La Trobe St (Crossing)', ...AT), l = line('58254', 'La Trobe St, crossing', ...AT);
    expect([...draw([p, l])]).toEqual([[p.id, 1]]);
    expect([...draw([l, p])]).toEqual([[p.id, 1]]);
  });
  it('goes to a count line that counts over a pedestrian counter shown as its usual', () => {
    const p = ped('167', 'La Trobe St (Crossing)', ...AT, 'estimated'), l = line('58254', 'La Trobe St, crossing', ...AT, 'observed');
    expect([...draw([p, l]).keys()]).toEqual([l.id]);
    expect([...draw([l, p]).keys()]).toEqual([l.id]);
  });
  it('stays with the first among equals, as before', () => {
    const a = line('60975', 'Flinders Ln, crossing', ...AT), b = line('60977', 'Flinders Ln, road', ...AT);
    expect([...draw([a, b]).keys()]).toEqual([a.id]);
    const c = casey('1', 'Lynbrook Blvd', ...AT), d = casey('2', 'Lynbrook Blvd', ...AT);
    expect([...draw([c, d]).keys()]).toEqual([c.id]);
  });
  it('keeps the place in the stack of the mark it takes, so other layers\' marks are lifted as before', () => {
    const bikes = { ...ped('b', 'bike share', ...AT), kind: 'bikeshare' as const, layer: 'bikeshare' }, p = ped('167', 'x', ...AT), l = line('58254', 'y', ...AT), ev = { ...ped('e', 'charger', ...AT), layer: 'ev' };
    expect(draw([bikes, l, p, ev])).toEqual(new Map([[bikes.id, 1], [p.id, 1.9], [ev.id, 2.8]]));
    expect(draw([bikes, p, l, ev])).toEqual(draw([bikes, l, p, ev]));
  });
  it('draws the selected mark whatever holds the cell, and one that counts beside it', () => {
    const p = ped('167', 'x', ...AT), l = line('58254', 'y', ...AT), l2 = line('58255', 'z', ...AT);
    expect(draw([l, p], l.id)).toEqual(new Map([[l.id, 1], [p.id, 1.9]]));
    expect(draw([p, l], l.id)).toEqual(new Map([[p.id, 1], [l.id, 1.9]]));
    expect([...draw([l2, p, l], l.id).keys()]).toEqual([p.id, l.id]);
  });
  it('is what it was wherever no sensor that counts meets one that does not', () => {
    // random marks of three layers, a few to a cell, every basis the same: the marks and lifts are the old ones
    let s = 7; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (const basis of ['observed', 'estimated', 'scheduled'] as Basis[]) for (let run = 0; run < 20; run++) {
      const es = Array.from({ length: 60 }, (_, i) => ({ ...ped(String(i), 'x', AT[0] + r() * 2e-4, AT[1] + r() * 2e-4, basis), layer: ['people', 'bikeshare', 'ev'][Math.floor(r() * 3)] }));
      const sel = r() < 0.5 ? es[Math.floor(r() * es.length)].id : null;
      expect(draw(es, sel)).toEqual(drawBefore(es, sel));
    }
  });
  it.runIf(CITY.id === 'melbourne')('in Melbourne, puts the three feeds in one layer, and at La Trobe St and at Flinders Ln and Degraves St a counter that counts keeps its mark', () => {
    // places as in shared/movement/melbourne/counts.json; the lines' as the adapter rounds them
    const here = [
      ped('167', 'I-Hub 526 La Trobe Street (Crossing)', -37.813041, 144.95156), line('58254', 'La Trobe St, crossing', -37.81308, 144.95158),
      ped('68', 'Flinders Ln -Degraves St (North)', -37.816848, 144.965598), ped('69', 'Flinders Ln -Degraves St (Crossing)', -37.816872, 144.965591),
      line('60975', 'Flinders Ln, crossing', -37.81683, 144.96565), line('60977', 'Flinders Ln, road', -37.81684, 144.96565), line('60978', 'Flinders Ln, path', -37.81682, 144.96561),
      casey('x', 'a street in Casey', -38.03, 145.30),
    ];
    for (const e of here) expect(layerOfEntity(e)?.id).toBe('people');
    const cell = (e: Entity) => `${Math.round(toX(e.lon) / 6)},${Math.round(toZ(e.lat) / 6)}`;
    for (const order of [here, [...here].reverse()]) {
      const drawn = [...draw(order).keys()].map((id) => here.find((e) => e.id === id)!);
      for (const p of here.filter((e) => e.basis === 'observed')) expect(drawn.find((d) => cell(d) === cell(p))?.basis).toBe('observed');
    }
    // before, a line shown as its usual could take the cell from a counter that counts when it came first
    const before = [...drawBefore([...here].reverse()).keys()].map((id) => here.find((e) => e.id === id)!);
    expect(before.some((d) => d.basis !== 'observed' && here.some((p) => p.basis === 'observed' && cell(p) === cell(d)))).toBe(true);
  });
});
