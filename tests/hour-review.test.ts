/** The present hour (server/src/movement/, workstream L) against the review of 8 December 2026, a finding to a describe: each
 *  test failed before its mend. Where a test says "made up", its entities, files or events are written here in the shapes the
 *  adapters and the bake give; where it says "recorded", they are real (tests/fixtures/hour/README.md). */
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import { toX, toZ } from '../shared/geo.ts';
import type { Entity } from '../shared/model.ts';
import type { Station } from '../shared/movement/shapes.ts';
import { Store } from '../server/src/core/store.ts';
import { VEHICLES } from '../server/src/movement/arrivals.ts';
import { at } from '../server/src/movement/day.ts';
import { loadTables, PresentHour, readTables, type Tables } from '../server/src/movement/hour.ts';

const tables = readTables()!;
const HERE = { lat: CITY.center.lat, lon: CITY.center.lon, timeZone: CITY.timeZone };
const quiet = () => {};
/** A made-up baked city: its meta.json and the files it names, in a fresh directory. */
function baked(meta: object | null, files: Record<string, string> = {}) {
  const d = mkdtempSync(join(tmpdir(), 'hour-baked-'));
  if (meta) writeFileSync(join(d, 'meta.json'), JSON.stringify(meta));
  for (const [f, v] of Object.entries(files)) writeFileSync(join(d, f), v);
  return d;
}

/** A station the feeds name, with what one vehicle usually sets down there at 8 am on a weekday: a vehicle of its feed can be
 *  made to stop there by name. */
const named = tables.stations.stations.find((s) => s.feeds.some((f) => f.names.length) && VEHICLES.has(s.modes[0]) && (s.perService?.weekday?.[8] ?? 0) > 0)!;
/** A made-up vehicle of that station's feed: first seen a kilometre off and moving, then stopped at the station by name, as
 *  tfnsw-vehicles.ts or tv-vehicles.ts give a status and a stop. */
function stopAt(s: Station, store: Store, hour: PresentHour, t: number, id = 'made-up:1') {
  const f = s.feeds.find((f) => f.names.length)!, v = (lat: number, status: string, at: number): Entity =>
    ({ id, kind: s.modes[0], source: f.adapter, lat, lon: s.lon, speed: status === 'STOPPED_AT' ? 0 : 8, label: '', t: at, basis: 'observed', props: { stop: f.names[0], status } }) as Entity;
  store.setEntities(f.adapter, 'all', [v(s.lat + 0.01, 'IN_TRANSIT_TO', t - 60e3)]); hour.tick(t - 60e3);
  store.setEntities(f.adapter, 'all', [v(s.lat, 'STOPPED_AT', t)]); return hour.tick(t + 1)!;
}
const present = (t: Partial<Tables> = {}) => { const store = new Store(); return { store, hour: new PresentHour(store, null, { ...tables, drawn: null, ...t }, HERE) }; };

describe('finding 1: the reading lies dormant unless the baked city names its typical week', () => {
  it("makes no tables where the baked city's meta.json names no movement.json, as neither pinned city's does", () => {
    const told: string[] = [], say = (m: string) => told.push(m);
    expect(loadTables(undefined, baked(null), say)).toBeNull();
    // the pinned cities' meta.json: tiles and the frame, and since N's merge the stations, but no movement
    expect(loadTables(undefined, baked({ tile: 500, tiles: {}, stations: 'stations.json' }, { 'stations.json': '[]' }), say)).toBeNull();
    // named, but not there
    expect(loadTables(undefined, baked({ movement: 'movement.json' }), say)).toBeNull();
    expect(told.length).toBe(3); for (const m of told) expect(m).toMatch(/meta\.json\) names no movement\.json.*dormant$/);
  });
  it('carries no pulses where the baked city names movement and not stations', () => {
    const t = loadTables(undefined, baked({ movement: 'movement.json' }, { 'movement.json': '{}' }), quiet)!;
    expect(t.drawn).toEqual(new Set());
    const { store, hour } = present({ drawn: t.drawn }), r = stopAt(named, store, hour, at('2026-12-08', 8.5, CITY.timeZone));
    expect(r.pulses).toEqual([]);
  });
  it('sends pulses only to the stations the baked city has nodes for, where it names both', () => {
    const t = loadTables(undefined, baked({ movement: 'movement.json', stations: 'stations.json' }, { 'movement.json': '{}', 'stations.json': JSON.stringify([{ id: named.id, nodes: [1, 2] }, { id: 'elsewhere', nodes: [] }]) }), quiet)!;
    expect(t.drawn).toEqual(new Set([named.id]));
    const t0 = at('2026-12-08', 8.5, CITY.timeZone);
    { const { store, hour } = present({ drawn: t.drawn }); expect(stopAt(named, store, hour, t0).pulses.map((p) => p.station)).toEqual([named.id]); }
    { const { store, hour } = present({ drawn: new Set(['elsewhere']) }); expect(stopAt(named, store, hour, t0).pulses).toEqual([]); }
  });
});
