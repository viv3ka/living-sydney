// Paths walked for their own sake (a park's, a foreshore's, a promenade's): the model's walking is thin there, and the paths
// carry a source of their own in movement.json with a `fit` of its own (M's round of 8 December: the sites, how many within
// a factor of two, the median of model over count). On a link whose walking week rests on such a source and is estimated,
// the panel gives no word of busy, steady or quiet: it says people come here to walk and the model draws too few, and
// unfolds the source's record under "How this is known" as a street's is. Under it, the `how` that applies to an estimated
// link (the source's own where the source carries a `fit`, else the mode's in movement.json's `fit`) is a line of its own.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../web/src/engine/codec.ts';
import { readPTile, type PLink, type Week } from '../shared/movement/ptile.ts';
import { describeLink, ofCount } from '../web/src/engine/people-plan.ts';

const raw = gunzipSync(readFileSync(new URL('./fixtures/movement/p/0_0.bin.gz', import.meta.url)));
const tile = readPTile(decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer).s as never, 0, 0);
const base = tile.link(0), week = (basis: Week['basis'], source: number): Week => ({ volume: 100, class: 0, tide: 128, basis, source });
const streets = { walk: { sites: 112, withinTwo: 84, withinThree: 101, bands: [{ under: 1000, sites: 30, withinTwo: 21 }, { under: 1e6, sites: 82, withinTwo: 63 }], how: '' }, ride: {} };
const movement = (fit?: object) => ({
  sources: [null, { id: 'walk:model', kind: 'model', name: 'the walking model' }, { id: 'walk:own-sake', kind: 'model', name: 'walks for their own sake', ...(fit ? { fit } : {}) }],
  classes: [null], fit: streets,
}) as never;
const SYDNEY = { sites: 6, withinTwo: 1, median: 0.13 }, MELBOURNE = { sites: 16, withinTwo: 6, median: 0.41 };
const walk = (basis: Week['basis'], source: number, m: object) => describeLink({ ...base, walk: true, ride: false, walkWeek: week(basis, source) } as PLink, { walk: 40, ride: 0 }, m as never, 'weekday', '1:05 pm');

describe('a path walked for its own sake', () => {
  it('has no word of how busy it is: people come here to walk, and the model draws too few', () => {
    const w = walk('estimated', 2, movement(SYDNEY));
    expect(w.lines[1]).toBe('People come here to walk. The model draws too few.');
    expect(w.lines.join(' ')).not.toMatch(/\b(busy|steady|quiet)\b/i);
    expect(w.basis).toBe('estimated');
  });

  it('unfolds the model\'s figure, what it rests on, and the record of its source', () => {
    expect(walk('estimated', 2, movement(SYDNEY)).more).toEqual([
      'The model gives 28 to 57 people an hour on foot on a weekday at 1:05 pm, and about 140 across an average weekday.',
      'It rests on the homes, jobs, shops, stations and places people visit within reach, on how the network leads people past this footpath, and on the travel survey\'s walks for recreation to the nearest park, foreshore or promenade path.',
      'At one of six counted paths like this one the model came within a factor of two; typically it gave about an eighth of the count.',
    ]);
    expect(walk('estimated', 2, movement(MELBOURNE)).more[2]).toBe('At six of 16 counted paths like this one the model came within a factor of two; typically it gave about two fifths of the count.');
    expect(walk('estimated', 2, movement({ sites: 1, withinTwo: 0, median: 0.2 })).more[2]).toBe('At the only counted path like this one, the model gave about a fifth of the count.');
  });

  it('says the model\'s share of the count in a few words', () => {
    expect([0.13, 0.41, 0.5, 0.66, 0.97, 0.63, 0.54, 1.6, 3.2].map(ofCount)).toEqual([
      'about an eighth of', 'about two fifths of', 'about half', 'about two thirds of', 'about', 'about three fifths of', 'about 54% of', 'about 1.6 times', 'about three times',
    ]);
    // plain fractions only: M's Sydney median of the third bake is 0.289, not "about two sevenths of"
    expect([0.289, 0.43, 0.507, 0.75].map(ofCount)).toEqual(['about three tenths of', 'about 43% of', 'about half', 'about three quarters of']);
  });

  it('reads the record as M writes it: withinThree and how beside it, the median a ratio or null', () => {
    // M's third bake, Sydney: the record of the paths' source
    const sydney = { sites: 6, withinTwo: 1, withinThree: 3, median: 0.289, how: '' };
    expect(walk('estimated', 2, movement(sydney)).more[2]).toBe('At one of six counted paths like this one the model came within a factor of two; typically it gave about three tenths of the count.');
    // a median that cannot be taken gives no word of how busy, nor of too few, and the record without it
    const w = walk('estimated', 2, movement({ ...sydney, median: null }));
    expect(w.lines[1]).toBe('People come here to walk.');
    expect(w.more[2]).toBe('At one of six counted paths like this one the model came within a factor of two.');
    // nothing counted: the line, the model's figure and what it rests on, no record
    expect(walk('estimated', 2, movement({ sites: 0, withinTwo: 0, withinThree: 0, median: null, how: '' })).more).toHaveLength(2);
  });

  it('says the model draws too few only where its record says so', () => {
    for (const median of [0.3, 0.89]) expect(walk('estimated', 2, movement({ ...SYDNEY, median })).lines[1]).toBe('People come here to walk. The model draws too few.');
    for (const median of [0.9, 1, 1.4, null]) expect(walk('estimated', 2, movement({ ...SYDNEY, median })).lines[1]).toBe('People come here to walk.');
    expect(walk('estimated', 2, movement({ ...SYDNEY, median: 1.4 })).more[2]).toBe('At one of six counted paths like this one the model came within a factor of two; typically it gave about 1.4 times the count.');
  });

  it('says each thing once: the source that is the model, or the walks for their own sake, is not named again', () => {
    const own = walk('estimated', 2, movement(SYDNEY)), street = walk('estimated', 1, movement());
    expect(own.more[1]).toBe('It rests on the homes, jobs, shops, stations and places people visit within reach, on how the network leads people past this footpath, and on the travel survey\'s walks for recreation to the nearest park, foreshore or promenade path.');
    expect(street.more[1]).toBe('It rests on the homes, jobs, shops, stations and places people visit within reach, and on how the network leads people past this footpath.');
    // the reviewer of bake13 found recreation lays about a third of the walking on these paths, the rest the same walks as
    // any street's: the path's line is the street's, with the strolls added
    expect(own.more[1].startsWith(street.more[1].replace(', and on how', ', on how').replace(/\.$/, ', and on '))).toBe(true);
    // a count is still named where the model rests on it
    const counted = { ...(movement() as object), sources: [null, { id: 'c', kind: 'count', name: 'the City\'s counters' }] } as never;
    expect(walk('estimated', 1, counted).more[1]).toMatch(/past this footpath\. Counted nearby: the City's counters\.$/);
  });

  it('gives counts under ten in words', () => {
    expect(walk('estimated', 2, movement({ sites: 7, withinTwo: 3, median: 0.4 })).more[2]).toBe('At three of seven counted paths like this one the model came within a factor of two; typically it gave about two fifths of the count.');
    expect(walk('estimated', 2, movement({ sites: 7, withinTwo: 0, median: 0.2 })).more[2]).toBe('At all seven counted paths like this one the model missed by more than a factor of two; typically it gave about a fifth of the count.');
    expect(walk('estimated', 2, movement({ sites: 1, withinTwo: 0, median: null })).more[2]).toBe('At the only counted path like this one, the model missed by more than a factor of two.');
    const few = { ...(movement() as object), fit: { walk: { sites: 9, withinTwo: 4, withinThree: 6, bands: [{ under: 300, sites: 5, withinTwo: 2 }, { under: 1e6, sites: 4, withinTwo: 2 }], how: '' }, ride: {} } } as never;
    const w = describeLink({ ...base, walk: true, ride: false, walkWeek: week('estimated', 1) } as PLink, { walk: 4, ride: 0 }, few, 'weekday', '1:05 pm');
    expect(w.more[0]).toBe('The model gives three to six people an hour on foot on a weekday at 1:05 pm, and about 140 across an average weekday.');
    expect(w.more[2]).toBe('At two of five counted streets carrying under 300 people a day, kept out of its fit, the model came within a factor of two.');
    expect(describeLink({ ...base, walk: true, ride: false, walkWeek: week('observed', 1) } as PLink, { walk: 4, ride: 0 }, few, 'weekday', '1:05 pm').lines[1]).toMatch(/^About four people an hour on foot/);
  });

  it('only where the source carries a record and the walk is estimated', () => {
    // a street's source, or a source with no record: the word, as before
    expect(walk('estimated', 1, movement(SYDNEY)).lines[1]).toMatch(/^(Busy|Steady|Quiet) on foot at this hour\. Estimated by the model\.$/);
    expect(walk('estimated', 2, movement()).lines[1]).toMatch(/^(Busy|Steady|Quiet) on foot at this hour\. Estimated by the model\.$/);
    // counted, or corrected to a count: the count says it
    expect(walk('observed', 2, movement(SYDNEY)).lines[1]).toMatch(/^About 40 people an hour on foot .*\. Counted here: walks for their own sake\.$/);
    expect(walk('tied', 2, movement(SYDNEY)).lines[1]).toMatch(/^Between \d+ and \d+ people an hour on foot .*corrected to the counts\. Counted nearby: walks for their own sake\./);
    // riders on such a path keep their word
    const ride = describeLink({ ...base, walk: false, ride: true, rideWeek: week('estimated', 2) } as PLink, { walk: 0, ride: 10 }, movement(SYDNEY), 'weekday', '1:05 pm');
    expect(ride.lines[1]).toMatch(/^(Busy|Steady|Quiet) riding at this hour\. Estimated by the model\.$/);
  });

  it('a ride estimated on the same link still says what the street model rests on', () => {
    const both = describeLink({ ...base, walk: true, ride: true, walkWeek: week('estimated', 2), rideWeek: week('estimated', 1) } as PLink, { walk: 40, ride: 10 }, movement(SYDNEY), 'weekday', '1:05 pm');
    // the riders' line once, and the walkers', with the strolls added, once
    expect(both.more.filter((s) => /^It rests on .*, and on how the network leads people past this \w+\.$/.test(s))).toHaveLength(1);
    expect(both.more.filter((s) => /walks for recreation/.test(s))).toHaveLength(1);
  });
});

describe('how it is known, unfolded', () => {
  const WALK_HOW = 'In Sydney\'s centres the model lays more walking than the New South Wales Household Travel Survey records, adding 45% to the city\'s walking by the survey\'s measure, because the street counts find more people on foot there.';
  const RIDE_HOW = 'Counted sites kept out of the fit, each with every counted site within 250 m.';
  const told = (fit?: object) => ({ ...(movement(fit) as object), fit: { walk: { ...streets.walk, how: WALK_HOW }, ride: { ...streets.walk, how: RIDE_HOW } } }) as never;

  it('gives the mode\'s how on an estimated street, as a line of its own, before the record it explains', () => {
    const w = walk('estimated', 1, told());
    expect(w.more).toHaveLength(4);
    expect(w.more[2]).toBe(WALK_HOW);
    expect(w.more[3]).toMatch(/^At 84 of 112 counted streets|^At \S+ of \S+ counted streets carrying/);
    // a ride estimated beside it gives riding's, each once
    const both = describeLink({ ...base, walk: true, ride: true, walkWeek: week('estimated', 1), rideWeek: week('estimated', 1) } as PLink, { walk: 40, ride: 10 }, told(), 'weekday', '1:05 pm');
    expect(both.more.filter((s) => s === WALK_HOW)).toHaveLength(1);
    expect(both.more.at(-2)).toBe(RIDE_HOW);
  });

  it('gives the source\'s own how on a path walked for its own sake, not the mode\'s, after what the walks rest on', () => {
    // M's sentence of bake13 says how the paths' figure is tested, and the page says what the walks rest on: both, once each,
    // then the record of that test
    const HOW = 'The counts on paths through parks and along the shore are kept apart from the model\'s fit, as a test.';
    const own = walk('estimated', 2, told({ ...SYDNEY, how: HOW }));
    expect(own.more).toHaveLength(4);
    expect(own.more[1]).toBe('It rests on the homes, jobs, shops, stations and places people visit within reach, on how the network leads people past this footpath, and on the travel survey\'s walks for recreation to the nearest park, foreshore or promenade path.');
    expect(own.more[2]).toBe(HOW);
    expect(own.more[3]).toMatch(/^At one of six counted paths like this one/);
    expect(own.more.join(' ').match(/walks for recreation/g)).toHaveLength(1);
    // bake13's Sydney record: none of the four within a factor of two
    expect(walk('estimated', 2, told({ sites: 4, withinTwo: 0, withinThree: 1, median: 0.146, how: HOW })).more[3]).toBe('At all four counted paths like this one the model missed by more than a factor of two; typically it gave about a seventh of the count.');
    // a sentence without a full stop gets one, and a capital
    expect(walk('estimated', 2, told({ ...SYDNEY, how: 'the model at the counts named for a park' })).more[2]).toBe('The model at the counts named for a park.');
    expect(own.more).not.toContain(WALK_HOW);
    // the source's record without a how: nothing in its place
    expect(walk('estimated', 2, told(SYDNEY)).more).toHaveLength(3);
  });

  it('says nothing where the how is absent or empty, or the link is counted', () => {
    expect(walk('estimated', 1, movement()).more).toHaveLength(3); // streets' how is ''
    const none = { ...(movement() as object), fit: { walk: { sites: 112, withinTwo: 84, withinThree: 101, bands: [] }, ride: {} } } as never;
    expect(walk('estimated', 1, none).more).toHaveLength(3);
    expect(walk('observed', 1, told()).more).toEqual([]);
    expect(walk('tied', 1, told()).more).toEqual([]);
  });
});
