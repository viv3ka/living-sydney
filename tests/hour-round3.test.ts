/** The present hour (server/src/movement/, workstream L) against the third round of review, of b459dba on 8 December 2026: a
 *  finding to a describe, each test failing before its mend. "Made up" and "recorded" as in tests/hour-review.test.ts. */
import { describe, expect, it } from 'vitest';
import { CITY } from '../shared/city.ts';
import { ArrivalWatch, VEHICLES, type Fix } from '../server/src/movement/arrivals.ts';
import { Stations } from '../server/src/movement/stations.ts';
import { readTables } from '../server/src/movement/hour.ts';

const tables = readTables()!;
/** A station the feeds name, a vehicle of whose feed can be made to stop there by name. */
const named = tables.stations.stations.find((s) => s.feeds.some((f) => f.names.length) && VEHICLES.has(s.modes[0]))!;

describe(`finding 1: a new id first seen at rest is a vehicle arriving unseen, unless the id it follows was counted there (${CITY.name})`, () => {
  const feed = named.feeds.find((f) => f.names.length)!, t0 = Date.UTC(2026, 11, 7, 21);
  /** A made-up vehicle of the station's feed, a kilometre off and on its way, or stopped there by name. */
  const fix = (id: string, stopped: boolean): Fix => ({ id, kind: named.modes[0], source: feed.adapter, lat: named.lat + (stopped ? 0 : 0.01), lon: named.lon, label: '', stop: feed.names[0], status: stopped ? 'STOPPED_AT' : 'IN_TRANSIT_TO' });
  const other: Fix = { ...fix('made-up:elsewhere', false), lat: named.lat + 0.05 };
  /** The watch's looks, 15 s apart, each the vehicles then; the arrivals at the station, by vehicle. */
  const looks = (...l: Fix[][]) => { const w = new ArrivalWatch(new Stations(tables.stations)); return l.flatMap((fs, i) => w.observe(t0 + i * 15e3, fs)).filter((a) => a.station === named.id).map((a) => a.vehicle); };
  it('holds back only the vehicles at rest on its first look after a start', () => {
    expect(looks([fix('a', true), other], [fix('a', true), other])).toEqual([]);
  });
  it('counts a new id at rest, first seen after the first look, as a vehicle arriving', () => {
    // the id it ran in on ended on its way, before it was seen to arrive (54 of Central's 68 new ids at 8 am)
    expect(looks([fix('a', false), other], [other], [fix('b', true), other])).toEqual(['b']);
  });
  it('does not count it where the id it follows was counted there and ended as it began', () => {
    expect(looks([fix('a', false), other], [fix('a', true), other], [fix('a', true), other], [fix('b', true), other])).toEqual(['a']);
    // nor where the old id is last seen a look after the new one first is
    expect(looks([fix('a', false), other], [fix('a', true), other], [fix('a', true), fix('b', true), other], [fix('b', true), other])).toEqual(['a']);
  });
  it('counts it where the id counted there is still reporting (another vehicle), or ended long before it began', () => {
    const a = [fix('a', false), other], aHere = [fix('a', true), other];
    // the new id waits a minute for the old to end, and is then counted
    const both = (n: number) => Array.from({ length: n }, () => [fix('a', true), fix('b', true), other]);
    expect(looks(a, aHere, ...both(4))).toEqual(['a']);
    expect(looks(a, aHere, ...both(5))).toEqual(['a', 'b']);
    // or sooner, when it leaves
    expect(looks(a, aHere, ...both(2), [fix('a', true), fix('b', false), other])).toEqual(['a', 'b']);
    const gap = Array.from({ length: 9 }, () => [other]);
    expect(looks(a, aHere, ...gap, [fix('b', true), other])).toEqual(['a', 'b']);
  });
});
