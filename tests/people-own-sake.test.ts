// Paths walked for their own sake (a park's, a foreshore's, a promenade's): the model's walking is thin there, and the paths
// carry a source of their own in movement.json with a `fit` of its own (M's round of 8 December: the sites, how many within
// a factor of two, the median of model over count). On a link whose walking week rests on such a source and is estimated,
// the panel gives no word of busy, steady or quiet: it says people come here to walk and the model draws too few, and
// unfolds the source's record under "How this is known" as a street's is.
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
      'It rests on the travel survey\'s walks for recreation, from homes to the nearest park, foreshore or promenade path (walks for their own sake).',
      'At 1 of 6 counted paths like this one the model came within a factor of two; typically it gave about an eighth of the count.',
    ]);
    expect(walk('estimated', 2, movement(MELBOURNE)).more[2]).toBe('At 6 of 16 counted paths like this one the model came within a factor of two; typically it gave about two fifths of the count.');
    expect(walk('estimated', 2, movement({ sites: 1, withinTwo: 0, median: 0.2 })).more[2]).toBe('At the only counted path like this one, the model gave about a fifth of the count.');
  });

  it('says the model\'s share of the count in a few words', () => {
    expect([0.13, 0.41, 0.5, 0.66, 0.97, 0.63, 0.54, 1.6, 3.2].map(ofCount)).toEqual([
      'about an eighth of', 'about two fifths of', 'about half', 'about two thirds of', 'about', 'about three fifths of', 'about 54% of', 'about 1.6 times', 'about 3 times',
    ]);
  });

  it('only where the source carries a record and the walk is estimated', () => {
    // a street's source, or a source with no record: the word, as before
    expect(walk('estimated', 1, movement(SYDNEY)).lines[1]).toMatch(/^(Busy|Steady|Quiet) on foot at this hour\. Estimated by the model\.$/);
    expect(walk('estimated', 2, movement()).lines[1]).toMatch(/^(Busy|Steady|Quiet) on foot at this hour\. Estimated by the model\.$/);
    // counted, or corrected to a count: the count says it
    expect(walk('observed', 2, movement(SYDNEY)).lines[1]).toMatch(/^About 40 people an hour on foot .* counted here\.$/);
    expect(walk('tied', 2, movement(SYDNEY)).lines[1]).toMatch(/^Between \d+ and \d+ people an hour on foot .*corrected to walks for their own sake nearby\./);
    // riders on such a path keep their word
    const ride = describeLink({ ...base, walk: false, ride: true, rideWeek: week('estimated', 2) } as PLink, { walk: 0, ride: 10 }, movement(SYDNEY), 'weekday', '1:05 pm');
    expect(ride.lines[1]).toMatch(/^(Busy|Steady|Quiet) riding at this hour\. Estimated by the model\.$/);
  });

  it('a ride estimated on the same link still says what the street model rests on', () => {
    const both = describeLink({ ...base, walk: true, ride: true, walkWeek: week('estimated', 2), rideWeek: week('estimated', 1) } as PLink, { walk: 40, ride: 10 }, movement(SYDNEY), 'weekday', '1:05 pm');
    expect(both.more.filter((s) => s.startsWith('It rests on the homes, jobs, shops and stations'))).toHaveLength(1);
  });
});
