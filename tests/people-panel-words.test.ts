// A link's panel says what is drawn and names its sources as a citation (the orchestrating session's round of 8 December
// 2026, before the walking sheets go to Viveka). A mode whose layer is off is not described: on a walking-only sheet a
// shared path's panel speaks of the people on foot alone, as the map shows them. A count is a sentence and its source a
// citation after it, with the month in words, never a name set into the sentence ("as City of Sydney, walking count
// surveys counted here (2026-03)"): "About 568 people an hour on foot on a weekday at 12:30 pm. Counted here: City of
// Sydney, walking count surveys, March 2026."
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { decodeTile } from '../web/src/engine/codec.ts';
import { readPTile, type PLink, type Week } from '../shared/movement/ptile.ts';
import { asofWords, describeLink } from '../web/src/engine/people-plan.ts';
import { People, init, linkWords } from '../web/src/engine/people.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../web/src/engine/env.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const S = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as Record<string, any>;
const tile = readPTile(S as never, 0, 0), base = tile.link(0);
const week = (basis: Week['basis'], source: number): Week => ({ volume: 100, class: 0, tide: 128, basis, source });
const SOURCES = [null,
  { id: 'model', kind: 'model', name: 'the model', asof: '2026-07' },
  { id: 'cos-walking-count-surveys', kind: 'count', name: 'City of Sydney, walking count surveys', asof: '2026-03' },
  { id: 'model:walks-for-their-own-sake', kind: 'model', name: 'walks for their own sake', asof: '2026-07', fit: { sites: 7, withinTwo: 3, withinThree: 4, median: 0.397 } },
  { id: 'com-pedestrian-hourly', kind: 'count', name: 'City of Melbourne, pedestrian counters' }];
const FIT = { sites: 119, withinTwo: 80, withinThree: 101, bands: [{ under: 1e6, sites: 119, withinTwo: 80 }], how: '' };
const movement = { sources: SOURCES, classes: [null], fit: { walk: FIT, ride: FIT } } as never;
const shared = (walk: Week | null, ride: Week | null) => ({ ...base, kind: 'shared', walk: !!walk, ride: !!ride, walkWeek: walk, rideWeek: ride }) as PLink;
const all = (w: { lines: string[]; more: string[] }) => [...w.lines, ...w.more].join(' ');

describe('the panel follows the layers', () => {
  // Manly Beach's promenade, a shared path whose walkers are those walking for their own sake and whose riders the model's
  const promenade = shared(week('estimated', 3), week('estimated', 1)), flows = { walk: 160, ride: 16 };
  const at = (shown?: { walk: boolean; ride: boolean }, crowds: string[] = []) => describeLink(promenade, flows, movement, 'weekday', '12:30 pm', crowds, shown);

  it('describes both modes where both layers are on, as before', () => {
    expect(all(at())).toMatch(/on foot/); expect(all(at())).toMatch(/riding/);
    expect(all(at({ walk: true, ride: true }))).toBe(all(at()));
  });

  it('says nothing of riders with the riding layer off', () => {
    const w = at({ walk: true, ride: false });
    expect(w.lines[1]).toBe('People come here to walk. The model draws too few.');
    expect(w.lines).toHaveLength(2);
    expect(all(w)).not.toMatch(/rid|bicycle|scooter/i);
    expect(w.more[0]).toMatch(/^The model gives \S+ to \S+ people an hour on foot/);
    expect(w.basis).toBe('estimated');
  });

  it('says nothing of the people on foot with the walking layer off', () => {
    const w = at({ walk: false, ride: true });
    expect(all(w)).not.toMatch(/on foot|come here to walk|walks for recreation|counted paths/);
    expect(w.lines[1]).toMatch(/^(Busy|Steady|Quiet) riding at this hour\. Estimated by the model\.$/);
  });

  it('a crowd is people on foot: not described with the walking layer off', () => {
    expect(at({ walk: true, ride: true }, ['leaving the ground']).lines).toContain('A crowd here now: leaving the ground.');
    expect(at({ walk: false, ride: true }, ['leaving the ground']).lines).not.toContain('A crowd here now: leaving the ground.');
  });

  it('with neither layer on, says nobody is drawn here', () => {
    const w = at({ walk: false, ride: false });
    expect(w.lines.slice(1)).toEqual(['Nobody is drawn here.']); expect(w.more).toEqual([]);
  });

  it('the basis at the foot is that of what is described', () => {
    const counted = shared(week('observed', 2), week('estimated', 1));
    expect(describeLink(counted, flows, movement, 'weekday', '12:30 pm', [], { walk: false, ride: true }).basis).toBe('estimated');
    expect(describeLink(counted, flows, movement, 'weekday', '12:30 pm', [], { walk: true, ride: false }).basis).toBe('observed');
  });

  it('the page asks the panel for the layers that are on', () => {
    init({ T: THREE, U, COMMON_FRAG, COMMON_VERT, a2c: { value: 1 }, hourIn: () => 12.5, timeZone: 'Australia/Sydney' });
    const p = new People({ movement, stations: [] }) as any; p.at = Date.parse('2026-12-10T12:30:00+11:00'); p.add('p:0_0', 0, 0, S);
    // fixture link 10: a shared path with people on foot and riding
    const words = () => all(linkWords(p, 'p:0_0', 10, '12:30 pm')!);
    expect(words()).toMatch(/on foot/); expect(words()).toMatch(/riding/);
    p.on.ride = false; expect(words()).toMatch(/on foot/); expect(words()).not.toMatch(/riding|riders/);
    p.on.ride = true; p.on.walk = false; expect(words()).not.toMatch(/on foot/); expect(words()).toMatch(/riding/);
    // the flow layer colours a link by everyone on it, walking and riding, so with it on both are described
    p.on.walk = false; p.on.ride = false; p.on.flow = true; expect(words()).toMatch(/on foot/); expect(words()).toMatch(/riding/);
  });
});

describe('a count is a sentence, and its source a citation after it', () => {
  const walk = (basis: Week['basis'], source: number, q: number) => describeLink({ ...base, walk: true, ride: false, walkWeek: week(basis, source) } as PLink, { walk: q, ride: 0 }, movement, 'weekday', '12:30 pm');

  it('on a counted link', () => {
    expect(walk('observed', 2, 568).lines[1]).toBe('About 568 people an hour on foot on a weekday at 12:30 pm. Counted here: City of Sydney, walking count surveys, March 2026.');
    // a source without a date, and a count without a source
    expect(walk('observed', 4, 750).lines[1]).toBe('About 750 people an hour on foot on a weekday at 12:30 pm. Counted here: City of Melbourne, pedestrian counters.');
    expect(walk('observed', 9, 750).lines[1]).toBe('About 750 people an hour on foot on a weekday at 12:30 pm, counted here.');
  });

  it('on a link tied to a count', () => {
    expect(walk('tied', 2, 7000).lines[1]).toBe('Between 4,900 and 9,900 people an hour on foot on a weekday at 12:30 pm: the model, corrected to the counts. Counted nearby: City of Sydney, walking count surveys, March 2026. At 80 of 119 counted streets the model comes within a factor of two.');
    expect(walk('tied', 9, 7000).lines[1]).toBe('Between 4,900 and 9,900 people an hour on foot on a weekday at 12:30 pm: the model, corrected to counts nearby. At 80 of 119 counted streets the model comes within a factor of two.');
  });

  it('never sets a source\'s name into a sentence', () => {
    for (const [basis, source] of [['observed', 2], ['tied', 2], ['observed', 4], ['tied', 4], ['estimated', 1], ['estimated', 3]] as const) {
      const w = walk(basis, source, 400), name = SOURCES[source]!.name;
      for (const l of [...w.lines, ...w.more]) expect(l, `${basis} ${source}`).not.toMatch(new RegExp(`(as|to|\\() ${name}`));
    }
  });

  it('gives the month in words', () => {
    expect(['2026-03', '2025-07', '2017-03', '2026-12-05', '2026', 'March 2025', ''].map(asofWords)).toEqual(['March 2026', 'July 2025', 'March 2017', 'December 2026', '2026', 'March 2025', '']);
  });
});

// The width a tile holds may be the one mapped or the room a forecourt or a square gives a path across it, worked out when
// the map is built (the network's plaza rule), and a tile cannot say which: so the panel says the width it is drawn, which
// is true either way (the orchestrating session's word of 9 December 2026). Where the line already says the link is drawn
// by this map, "drawn" is said once.
describe('a link\'s width is the width it is drawn', () => {
  const link = (o: Partial<PLink>) => ({ ...base, kind: 'path', walk: false, ride: false, walkWeek: null, rideWeek: null, width: null, lit: false, bridge: false, tunnel: false, grade: 0, ...o }) as PLink;
  const about = (o: Partial<PLink>) => describeLink(link(o), { walk: 0, ride: 0 }, movement, 'weekday', '12:30 pm').lines[0];

  it('on a mapped path across a forecourt, with the rest of the line as before', () => {
    expect(about({ mapped: 2, width: 15.5, lit: true, grade: 5 })).toBe('Mapped in OpenStreetMap, drawn 15.5 m wide, lit, 5% grade.');
    expect(about({ mapped: 2, width: 20 })).toBe('Mapped in OpenStreetMap, drawn 20.0 m wide.');
  });

  it('on a path from a tag on the street', () => {
    expect(about({ mapped: 1, width: 1.5, bridge: true })).toBe('From a tag on the street in OpenStreetMap, drawn 1.5 m wide, on a bridge.');
  });

  it('says "drawn" once where the map draws the link itself', () => {
    expect(about({ mapped: 0, width: 2 })).toBe('Not mapped: drawn along the street by this map, 2.0 m wide.');
  });

  it('says nothing of a width the tile does not hold', () => {
    expect(about({ mapped: 2, width: null, lit: true })).toBe('Mapped in OpenStreetMap, lit.');
  });
});
