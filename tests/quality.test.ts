import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { HERE } from '../server/src/core/adapter.ts';
import { archiveHours, CASEY_FEED, caseyCounters, caseyLastActive, judgeCasey, judgeLines, LINES, replayLines, type CountLinesInput, type LinePlace } from '../server/src/adapters/roads/melbourne-counts.ts';
import { judgePedestrians, PEDESTRIANS } from '../server/src/adapters/roads/melbourne-sensors.ts';
import { AFTER, COMING, countsTable, emptyAnswer, FELL, feedNote, keep, kept, remember, tableUsual, usualEntity, type Kept } from '../server/src/adapters/roads/_quality.ts';
import {
  forField, judgeCounter, judgeFeed, quietHours, replay, RULE, shownAs, standingWords, staleFeed, step, when, whyWords,
  type CounterHour, type CounterQuality, type Standing, type Verdict,
} from '../shared/movement/quality.ts';
import type { Entity } from '../shared/model.ts';

/** Workstream Q of docs/ACTIVE_TRAVEL_PLAN.md: falling back to the usual while counts are missing or impaired, and stepping up
 *  again (shared/movement/quality.ts). The fixtures are cut from the real archives by tools/movement/quality_replay.ts
 *  (tests/fixtures/melbourne/README.md says which, and how). */
const MEL = HERE.has('melbourne');
const H = 3600e3;
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));
const text = (f: string) => readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8');
const T0 = Date.parse('2026-12-07T00:00:00Z');
const fails = (at: number, since = at): Verdict => ({ at, says: 'fails', state: 'impaired', since, reason: { code: 'low', at, share: 0.05 } });
const ok = (at: number): Verdict => ({ at, says: 'qualifies' });

describe('stepping down and up', () => {
  it('counts a counter first seen, unless its first hour fails', () => {
    expect(step(undefined, ok(T0))).toEqual({ state: 'counted', run: 0, at: T0, was: { says: 'qualifies' } });
    expect(step(undefined, { at: T0, says: 'holds' })).toEqual({ state: 'counted', run: 0, at: T0, was: { says: 'holds' } });
    expect(step(undefined, fails(T0))).toMatchObject({ state: 'impaired', since: T0, run: 0 });
  });
  it('steps down at the first failing hour, and keeps the time it stepped down while it fails again', () => {
    const s = replay([ok(T0), ok(T0 + H), fails(T0 + 2 * H), fails(T0 + 3 * H)])!;
    expect(s).toMatchObject({ state: 'impaired', since: T0 + 2 * H, reason: { at: T0 + 3 * H }, at: T0 + 3 * H });
    // impaired, then nothing new as well: still impaired since it stepped down, the quiet its newest word (the second review, 5a)
    const quiet = step(s, staleFeed(T0 + 4 * H, T0 + 4 * H));
    expect(quiet).toMatchObject({ state: 'impaired', since: T0 + 2 * H, reason: { code: 'stale' } });
    expect(standingWords(quiet, T0 + 5 * H)).toBe(`Impaired since ${when(T0 + 2 * H, T0 + 5 * H)}, and silent since ${when(T0 + 4 * H, T0 + 5 * H)}.`);
  });
  it(`steps up only after ${RULE.run} qualifying hours running, and not before`, () => {
    const down = step(undefined, fails(T0));
    const one = step(down, ok(T0 + H)), two = step(one, ok(T0 + 2 * H)), three = step(two, ok(T0 + 3 * H));
    expect([one.state, one.run, two.state, two.run, three.state]).toEqual(['impaired', 1, 'impaired', 2, 'counted']);
    expect(three.since).toBeUndefined();
  });
  it('lets an hour too quiet to tell leave the run as it was, and an hour that falls short break it', () => {
    const two = replay([ok(T0 + H), ok(T0 + 2 * H)], step(undefined, fails(T0)))!;
    expect(step(two, { at: T0 + 3 * H, says: 'holds' })).toMatchObject({ state: 'impaired', run: 2 });
    expect(step(two, { at: T0 + 3 * H, says: 'short' })).toMatchObject({ state: 'impaired', run: 0 });
    expect(step(step(two, { at: T0 + 3 * H, says: 'holds' }), ok(T0 + 4 * H)).state).toBe('counted');
    // a counted feed's short hour is no matter
    expect(step({ state: 'counted', run: 0, at: T0 }, { at: T0 + H, says: 'short' })).toMatchObject({ state: 'counted', run: 0, at: T0 + H });
  });
  it('steps a feed that was only late up at its first sound look, whichever hour that look is of (the fourth review of 8 December, finding 2)', () => {
    const late = step(step(undefined, ok(T0)), staleFeed(T0 + H, T0 + H));
    expect(late).toMatchObject({ state: 'missing', late: true, at: T0 });
    // the hour it had judged before it went quiet, or an older one
    expect(step(late, ok(T0))).toMatchObject({ state: 'counted', at: T0 });
    expect(step(late, ok(T0 - H))).toMatchObject({ state: 'counted', at: T0 });
    // not on a look that more rows could still worsen
    expect(step(late, { at: T0, says: 'qualifies', open: true })).toMatchObject({ state: 'missing', late: true });
    // a feed down for its counts is not stepped up by an hour judged before
    const down = step(step(undefined, ok(T0)), fails(T0 + H));
    expect(step(down, ok(T0))).toBe(down);
  });
  it('does not count an hour judged again twice', () => {
    const one = step(step(undefined, fails(T0)), ok(T0 + H));
    expect(step(step(one, ok(T0 + H)), ok(T0 + H))).toEqual(one);
  });
  it('shows a counter as its feed while the feed is down, and as itself otherwise', () => {
    const down = step(undefined, fails(T0)), up: Standing = { state: 'counted', run: 0 };
    expect(shownAs(up, down)).toBe(down);
    expect(shownAs(down, up)).toBe(down);
    expect(shownAs(undefined, undefined)).toEqual(up);
  });
});

describe('a counter', () => {
  const hours = (ns: (number | null)[], usual = 30, from = T0): CounterHour[] => ns.map((n, i) => ({ at: from + i * H, n, usual }));
  it(`goes missing once it has sent nothing through hours that usually see ${RULE.silent} people`, () => {
    expect(judgeCounter(hours([50, null, null, null]))).toEqual({ at: T0 + 3 * H, says: 'holds' });
    expect(judgeCounter(hours([50, null, null, null, null]))).toEqual({
      at: T0 + 4 * H, says: 'fails', state: 'missing', since: T0 + H, reason: { code: 'silent', since: T0 + H, expected: 120 },
    });
  });
  it('is impaired when it writes zeros instead, the newest hour saying which', () => {
    expect(judgeCounter(hours([50, 0, 0, 0, 0]))).toMatchObject({ state: 'impaired', reason: { code: 'nobody', since: T0 + H } });
    expect(judgeCounter(hours([50, 0, 0, 0, null]))).toMatchObject({ state: 'missing', reason: { code: 'silent', since: T0 + H } });
  });
  it('says "at least" when the silence may have begun before the hours it was shown', () => {
    expect(judgeCounter([{ ...hours([null])[0], open: true }, ...hours([null, null, null], 30, T0 + H)])).toMatchObject({ reason: { atLeast: true, since: T0 } });
  });
  it(`is stuck after the same count ${RULE.stuck} hours running where ${RULE.stuckUsual} or more usually pass`, () => {
    expect(judgeCounter(hours([44, 44, 44, 44]))).toEqual({ at: T0 + 3 * H, says: 'qualifies' });
    expect(judgeCounter(hours([12, 44, 44, 44, 44, 44]))).toMatchObject({ state: 'impaired', since: T0 + H, reason: { code: 'stuck', value: 44, hours: 5 } });
    expect(judgeCounter(hours([1, 1, 1, 1, 1], RULE.stuckUsual - 1)).says).toBe('qualifies');
  });
  it('lists the hours since its last count, and only the hour judged for a count newer than it', () => {
    const u = () => 10;
    expect(quietHours(T0 + 30 * 60e3, T0 + 3 * H, u).map((h) => [h.at, h.open])).toEqual([[T0 + H, undefined], [T0 + 2 * H, undefined], [T0 + 3 * H, undefined]]);
    expect(quietHours(undefined, T0 + 2 * H, u, T0)[0]).toMatchObject({ at: T0, open: true });
    expect(quietHours(T0 + 5 * H, T0 + 2 * H, u)).toEqual([{ at: T0 + 2 * H, n: null, usual: 10 }]);
    expect(quietHours(T0 - 400 * H, T0, u, T0 - 400 * H)).toHaveLength(192);
  });
  it('remembers its newest hours, consecutive, at most eight', () => {
    let k: CounterHour[] | undefined;
    for (let i = 0; i < 12; i++) k = remember(k, { at: T0 + i * H, n: i });
    expect(k!.map((h) => h.n)).toEqual([4, 5, 6, 7, 8, 9, 10, 11]);
    expect(remember(k, { at: T0 + 20 * H, n: 1 })).toEqual([{ at: T0 + 20 * H, n: 1 }]);
    expect(remember(k, { at: T0 + 11 * H, n: 99 }).map((h) => h.n)).toEqual([4, 5, 6, 7, 8, 9, 10, 99]);
  });
});

describe('a feed', () => {
  it(`fails under ${RULE.low} of its usual, qualifies at ${RULE.up}, falls short between, and holds when the usual is too small`, () => {
    expect(judgeFeed({ at: T0, counted: 89, usual: 1000 })).toMatchObject({ says: 'fails', state: 'impaired', reason: { code: 'low', share: 0.089 } });
    expect(judgeFeed({ at: T0, counted: 0, usual: 1000 })).toMatchObject({ says: 'fails', state: 'missing', reason: { code: 'none' } });
    expect(judgeFeed({ at: T0, counted: 300, usual: 1000 }).says).toBe('short');
    expect(judgeFeed({ at: T0, counted: 400, usual: 1000 }).says).toBe('qualifies');
    expect(judgeFeed({ at: T0, counted: 0, usual: 99 }).says).toBe('holds');
  });
  it('is missing when it has nothing since it should', () => {
    expect(staleFeed(T0, T0 - 2 * H)).toEqual({ at: T0, says: 'fails', state: 'missing', since: T0 - 2 * H, reason: { code: 'stale', since: T0 - 2 * H } });
    // when the feed's newest count came is not known: missing, since no time
    expect(staleFeed(T0)).toEqual({ at: T0, says: 'fails', state: 'missing', reason: { code: 'stale' } });
  });
});

describe('in words', () => {
  const fall = Date.parse('2026-11-18T03:00:00Z');
  it('says when in the city\'s clock, shorter the nearer it is', () => {
    expect(when(fall)).toBe('2 pm on 18 November 2026');
    expect(when(fall, fall + 30 * 24 * H)).toBe('2 pm on 18 November');
    expect(when(fall + 30 * 60e3, fall + H)).toBe('2:30 pm');
  });
  it('says why for each reason', () => {
    expect(whyWords({ code: 'silent', since: fall, expected: 1234, atLeast: true })).toBe('no count since at least 2 pm on 18 November 2026, a span that usually sees about 1,234 people');
    expect(whyWords({ code: 'nobody', since: fall, expected: 120 })).toBe('only zeros since 2 pm on 18 November 2026, a span that usually sees about 120 people');
    expect(whyWords({ code: 'stuck', since: fall, value: 44, hours: 5 })).toBe('44 counted in each of 5 hours since 2 pm on 18 November 2026');
    expect(whyWords({ code: 'low', at: fall, share: 0.089 })).toBe('the hour from 2 pm on 18 November 2026 held 9% of the usual count');
    expect(whyWords({ code: 'none', at: fall })).toBe('the hour from 2 pm on 18 November 2026 was empty');
    expect(whyWords({ code: 'stale', since: fall })).toBe('silent since 2 pm on 18 November 2026');
  });
  it('says how many would usually have passed only within sixteen hours of a silence beginning, the pedestrian table\'s reach', () => {
    const r = { code: 'silent' as const, since: fall, expected: 222263 };
    expect(whyWords(r, fall + 15 * H)).toBe('no count since 2 pm on 18 November, a span that usually sees about 222,263 people');
    expect(whyWords(r, fall + 17 * H)).toBe('no count since 2 pm on 18 November');
  });
  it('says since when once', () => {
    expect(standingWords({ state: 'missing', since: fall, run: 0, reason: { code: 'silent', since: fall, expected: 300 } }, fall + 2 * H))
      .toBe('Missing: no count since 2 pm, a span that usually sees about 300 people.');
    expect(standingWords({ state: 'impaired', since: fall, run: 0, reason: { code: 'low', at: fall + 5 * H, share: 0.077 } }, fall + 24 * H))
      .toBe('Impaired since 2 pm on 18 November: the hour from 7 pm on 18 November held 8% of the usual count.');
    expect(standingWords({ state: 'counted', run: 0 })).toBe('');
  });
});

describe('kept between runs', () => {
  it('keeps the standings in the adapter\'s store, for a month, and starts afresh from a store it cannot read', () => {
    const store = new Map<string, [unknown, number | undefined]>();
    const ctx = { cacheGet: (k: string) => store.get(k)?.[0], cacheSet: (k: string, v: unknown, ttl?: number) => store.set(k, [JSON.parse(JSON.stringify(v)), ttl]) } as any;
    const k: Kept = { feed: step(undefined, fails(T0)), counters: { 56: { st: { state: 'counted', run: 0 } } } };
    keep(ctx, k);
    expect(kept(ctx)).toEqual(k);
    expect(store.get('quality')![1]).toBe(30 * 24 * H);
    expect(kept({ cacheGet: () => { throw new Error('locked'); } } as any)).toEqual({ counters: {} });
    expect(kept({} as any)).toEqual({ counters: {} });
    expect(kept({ cacheGet: () => 'garbage' } as any)).toEqual({ counters: {} });
  });
  it('words the Sources panel only while the feed is down', () => {
    expect(feedNote(undefined, T0, LINES.rest)).toBeUndefined();
    expect(feedNote({ state: 'counted', run: 0 }, T0, LINES.rest)).toBeUndefined();
    expect(feedNote(step(undefined, staleFeed(T0, T0)), T0 + H, LINES.rest)).toBe(`Missing since 11 am. ${LINES.rest}`);
  });
});

// ---- real archives ------------------------------------------------------------------------------------------------------

/** A feed's hours as the fixture keeps them: [counted, usual], or null for an hour no line sent a row in. The poll finds the
 *  feed quiet at the second such hour running, since the first. */
function feedVerdicts(f: { from: string; hours: ([number, number] | null)[] }): Verdict[] {
  const from = Date.parse(f.from), out: Verdict[] = [];
  let seen = from - H;
  f.hours.forEach((h, i) => {
    const at = from + i * H;
    if (h) { seen = at; out.push(judgeFeed({ at, counted: h[0], usual: h[1] })); } else if (at - seen >= 2 * H) out.push(staleFeed(at, seen + H));
  });
  return out;
}
const standings = (vs: Verdict[]) => { const out: [number, Standing][] = []; let s: Standing | undefined; for (const v of vs) out.push([v.at, (s = step(s, v))]); return out; };

describe.runIf(MEL)('the count lines from October to December 2026, hour by hour (count-lines-feed.json, from the archive)', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const FALL = Date.parse('2026-11-18T14:00:00+11:00');
  const f = fx('count-lines-feed.json').fall, from = Date.parse(f.from);
  const shares = (f.hours as ([number, number] | null)[]).map((h, i) => [from + i * H, h ? h[0] / h[1] : null] as const);
  const s = standings(feedVerdicts(f));

  it('steps down on the hour from 2 pm on 18 November, the first poll after it judging that hour, impaired since then', () => {
    const first = s.find(([, x]) => x.state !== 'counted')!;
    expect(first[0]).toBe(FALL);
    expect(first[1]).toMatchObject({ state: 'impaired', since: FALL, reason: { code: 'low' } });
    expect(first[1].reason).toMatchObject({ share: expect.closeTo(0.089, 3) });
  });
  it('has not stepped up since, to the archive\'s newest hour', () => {
    const after = s.filter(([t]) => t >= FALL);
    expect(after.length).toBeGreaterThan(400);
    for (const [, x] of after) expect(x).toMatchObject({ state: 'impaired', since: FALL });
  });
  it('is not brought back by the three hours since the fall that held 30% or more, two of them whole', () => {
    const high = shares.filter(([t, x]) => t >= FALL && x != null && x >= 0.3);
    expect(high.map(([, x]) => +x!.toFixed(3))).toEqual([1.053, 0.326, 1.043]);
    for (const [t] of high) expect(s.find(([u]) => u === t)![1].state).toBe('impaired');
  });
  it('is not stepped down by the quiet hours before the fall, the lowest 0.236 and on Melbourne Cup Day', () => {
    const before = s.filter(([t]) => t < FALL);
    for (const [, x] of before) expect(x.state).toBe('counted');
    const low = shares.filter(([t, x]) => t < FALL && x != null && x < 0.3);
    expect(low.length).toBeGreaterThan(0);
    for (const [, x] of low) expect(x).toBeGreaterThanOrEqual(RULE.low);
  });
});

describe.runIf(MEL)('the count lines after 33 hours without a row, February 2026 (count-lines-feed.json, from the archive)', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const g = fx('count-lines-feed.json').gap, from = Date.parse(g.from), gapFrom = Date.parse('2026-02-21T23:00:00+11:00');
  const s = standings(feedVerdicts(g));
  it('goes missing at the second hour without a row, since the first', () => {
    const first = s.find(([, x]) => x.state !== 'counted')!;
    expect(first).toEqual([gapFrom + H, expect.objectContaining({ state: 'missing', since: gapFrom, reason: { code: 'stale', since: gapFrom } })]);
  });
  it('counts again on the first whole hour after, the feed having been only late (review of 8 December, finding 6)', () => {
    const back = (g.hours as unknown[]).findIndex((h, i) => h && from + i * H > gapFrom);
    const t = from + back * H;
    expect(s.find(([u]) => u === t - H)![1]).toMatchObject({ state: 'missing', late: true });
    expect(s.find(([u]) => u === t)![1]).toMatchObject({ state: 'counted', run: 0 });
    expect(t).toBe(Date.parse('2026-02-23T08:00:00+11:00'));
  });
});

describe.runIf(MEL)('the count lines on the afternoon of the fall, through the adapter (count-lines-fall.csv, from the archive)', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const FALL = Date.parse('2026-11-18T14:00:00+11:00');
  const places = new Map<string, LinePlace>(Object.entries(fx('count-lines-places.json') as Record<string, [number, number, string]>).map(([id, [lat, lon, name]]) => [id, { lat, lon, name }]));
  const hours = archiveHours(text('count-lines-fall.csv')), table = countsTable();
  /** the standings after the hour starting `until`, and that hour's entities as the poll would show them */
  const at = (until: number) => {
    let input: Omit<CountLinesInput, 'now'> | undefined;
    const k = replayLines(hours, places, table, undefined, until, (t, _, i) => { if (t === until) input = i; });
    return { k, list: judgeLines({ ...input!, now: until + H + 78 * 60e3, k }) };
  };

  it('holds about two hundred lines an hour, all placed', () => {
    for (const m of hours.values()) expect(m.size).toBeGreaterThan(170);
    expect(places.size).toBeGreaterThan(190);
  });
  it('shows every line counted at 1 pm, and every line that may bends the field', () => {
    const { k, list } = at(FALL - H);
    expect(k.feed!.state).toBe('counted');
    const observed = list.filter((e) => e.basis === 'observed');
    expect(observed.length).toBeGreaterThan(170);
    // each sentence of a line's Status ends with a full stop (the fourth review of 8 December, finding 4)
    for (const e of observed) expect(String(e.props.status)).toMatch(/\.$/);
    const field = forField(list);
    expect(field.down).toEqual([]);
    expect(field.counters.filter((c) => c.trust === 1).length).toBeGreaterThan(150);
    for (const c of field.counters) if (c.trust === 1) expect(c.count).not.toBeNull();
  });
  it('steps the feed down at 2 pm and shows every line as its usual, labelled, with why and since when', () => {
    const { k, list } = at(FALL);
    expect(k.feed).toMatchObject({ state: 'impaired', since: FALL, reason: { code: 'low', at: FALL } });
    for (const e of list) {
      expect(e.basis).toBe('estimated');
      for (const r of e.props.readings as { name: string }[]) expect(r.name).toMatch(/^Usual (walking|riding), weekdays 2–3 pm$/);
      expect(e.props.status).toMatch(/^(The usual for this hour, the mean of [\d]+( to [\d]+)? weekdays\. )?The City of Melbourne's count lines are impaired: the hour from 2 pm held 9% of the usual count\.$/);
    }
  });
  it('says of a fallen hour, held back, that its counts fell where a look at it was shown as counts, else that its counts are too few to show, and of an hour held after it that its counts are too few to show after it; the feed counted (the eighth review, 5; the ninth review, 3)', () => {
    let before: Omit<CountLinesInput, 'now'> | undefined, input: Omit<CountLinesInput, 'now'> | undefined;
    const k = replayLines(hours, places, table, undefined, FALL - H, (t, _, i) => { if (t === FALL - H) before = i; });
    replayLines(hours, places, table, undefined, FALL, (t, _, i) => { if (t === FALL) input = i; });
    expect(before && input).toBeTruthy();
    for (const [fell, shown, says] of [[FALL, FALL, FELL], [FALL, FALL - H, COMING], [FALL - H, FALL - H, AFTER]] as const) {
      const kk: Kept = { ...structuredClone(k), fell, shown };
      const list = judgeLines({ ...input!, now: FALL + H + 78 * 60e3, k: kk });
      expect(kk.feed!.state).toBe('counted');
      expect(list.length).toBeGreaterThan(150);
      for (const e of list) {
        expect(e.basis).toBe('estimated');
        expect((e.props.quality as any).why).toBe(says);
        expect(String(e.props.status).endsWith(says)).toBe(true);
      }
    }
  });
  it('shows every line as its usual when the feed has gone quiet, the lines keeping their standings', () => {
    let input: Omit<CountLinesInput, 'now'> | undefined;
    const k = replayLines(hours, places, table, undefined, FALL - H, (t, _, i) => { if (t === FALL - H) input = i; });
    const before = JSON.stringify(k.counters);
    const list = judgeLines({ ...input!, hour: [FALL + 2 * H, FALL + 3 * H], rows: [], alive: [], now: FALL + 6 * H, k, stale: FALL });
    expect(k.feed).toMatchObject({ state: 'missing', since: FALL, reason: { code: 'stale' } });
    expect(JSON.stringify(k.counters)).toBe(before);
    for (const e of list) expect(e.basis).toBe('estimated');
  });
  it('keeps every line out of the field while its feed is down, and names the feed for the reading', () => {
    const { list } = at(FALL);
    const field = forField(list);
    for (const c of field.counters) expect(c).toMatchObject({ trust: 0, count: null });
    expect(field.down).toEqual([{ id: LINES.id, name: LINES.name, state: 'impaired', since: FALL, why: 'Impaired: the hour from 2 pm held 9% of the usual count.' }]);
  });
});

describe.runIf(MEL)('a count line stuck at 44, 10 October 2026, through the adapter (count-line-58256-stuck.csv, from the archive)', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const hours = archiveHours(text('count-line-58256-stuck.csv')), fivePm = Date.parse('2026-10-10T17:00:00+11:00');
  const places = new Map<string, LinePlace>(Object.entries(fx('count-lines-places.json') as Record<string, [number, number, string]>).filter(([id]) => id === '58256').map(([id, [lat, lon, name]]) => [id, { lat, lon, name }]));
  const states: [number, Standing][] = [];
  const k = replayLines(hours, places, countsTable(), undefined, Infinity, (at, kk) => states.push([at, { ...kk.counters['58256'].st! }]));
  it('judges the road line by its riders, the mode it has a usual for, while its walkers vary', () => {
    expect(places.size).toBe(1);
    expect([...hours.values()].map((m) => m.get('58256'))).toContainEqual([23, 44]);
  });
  it('steps down on the fifth hour of 44, impaired, stuck since 5 pm, and not before', () => {
    expect(states.find(([, x]) => x.state !== 'counted')![0]).toBe(fivePm + 4 * H);
    expect(k.counters['58256'].st).toMatchObject({ state: 'impaired', since: fivePm, reason: { code: 'stuck', value: 44, hours: 5 } });
    expect(standingWords(states.find(([, x]) => x.state !== 'counted')![1], fivePm + 6 * H)).toBe('Impaired: 44 counted in each of 5 hours since 5 pm.');
    // the line counted otherwise from 10 pm: stepping up again (the review of 8 December, finding 4)
    expect(standingWords(k.counters['58256'].st, fivePm + 6 * H)).toBe('Impaired from 5 pm; recovering since 10 pm.');
  });
});

describe.runIf(MEL)('one pedestrian counter falls silent while the others go on, 11 July 2026 (com-pedestrian-silent-56.json, from the hourly table)', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const cut = fx('com-pedestrian-silent-56.json') as { from: string; sensors: Record<string, (number | null)[]>; locations: any[] };
  const from = Date.parse(cut.from), n = cut.sensors['56'].length, table = countsTable();
  const k: Kept = { counters: {} };
  const shown: Record<number, Entity[]> = {}, states: Record<number, Record<string, string>> = {}, feed: Record<number, string> = {};
  for (let i = 0; i < n; i++) {
    const at = from + i * H, hour = new Map<number, { total: number; one: number; two: number }>(), alive: { location_id: string; last: string }[] = [];
    for (const [id, v] of Object.entries(cut.sensors)) {
      if (v[i] != null) hour.set(+id, { total: v[i]!, one: 0, two: 0 });
      // the newest minute each counter wrote in the table's sixteen hours or so
      let j = i; while (j >= 0 && j > i - 16 && v[j] == null) j--;
      if (j >= 0 && j > i - 16) alive.push({ location_id: id, last: new Date(from + j * H + 59 * 60e3).toISOString() });
    }
    if (i < 10) continue;   // the first ten hours are what the table already held
    // each hour whole, as the hourly table holds it (a first look leaves a counter with no minute yet unjudged)
    shown[at] = judgePedestrians({ locations: cut.locations, alive, quarter: new Map(), hour, q: [at + 45 * 60e3, at + H], h: [at, at + H], now: at + H + 35 * 60e3, k, table, seenFrom: Math.max(from, at - 14 * H), whole: true });
    states[at] = Object.fromEntries(Object.entries(k.counters).map(([id, c]) => [id, c.st?.state ?? 'counted']));
    feed[at] = k.feed!.state;
  }
  const t = (h: number, d = 11) => Date.parse(`2026-07-${d}T${String(h).padStart(2, '0')}:00:00+10:00`);
  const e56 = (at: number) => shown[at].find((e) => e.id === 'com-pedestrian-past-hour:56')!;

  it('cuts a real silence: nothing from 11 am to 9 pm, the others writing on', () => {
    expect(cut.sensors['56'].slice((t(11) - from) / H, (t(21) - from) / H).every((v) => v == null)).toBe(true);
    expect(cut.sensors['56'][(t(21) - from) / H]).toBeGreaterThan(0);
    expect(Object.keys(cut.sensors).length).toBeGreaterThan(80);
  });
  it('steps counter 56 down at 11 am, missing, alone', () => {
    expect(states[t(10)]['56']).toBe('counted');
    expect(states[t(11)]['56']).toBe('missing');
    expect(k.counters['56'].st).toMatchObject({ state: 'counted' });
    for (let h = 11; h <= 20; h++) {
      const down = Object.entries(states[t(h)]).filter(([, s]) => s !== 'counted').map(([id]) => id);
      const wrote = (id: string) => cut.sensors[id].slice((t(10) - from) / H, (t(h) - from) / H + 1).every((v) => v != null && v > 0);
      expect(down).toContain('56');
      for (const id of down) expect(wrote(id)).toBe(false);
      expect(feed[t(h)]).toBe('counted');
    }
  });
  it('shows it as its usual for the hour, labelled, with why and since when, while the others show their counts', () => {
    const e = e56(t(15));
    expect(e).toMatchObject({ basis: 'estimated', label: 'Pedestrian counter, Lonsdale St - Elizabeth St (North)', t: t(16) });
    expect((e.props.readings as { name: string }[]).map((r) => r.name)).toEqual(['Usual, Saturdays 3–4 pm']);
    expect(e.props.status).toMatch(/^The usual for this hour, the mean of \d+ Saturdays\. Missing: no count since 11 am, a span that usually sees about [\d,]+ people\.$/);
    expect((e.props.quality as CounterQuality)).toMatchObject({ state: 'missing', since: t(11), walk: [null, expect.any(Number)], feed: { id: PEDESTRIANS.id, state: 'counted' } });
    const others = shown[t(15)].filter((x) => x.id !== e.id && x.basis === 'observed');
    expect(others.length).toBeGreaterThan(70);
    const field = forField(shown[t(15)]);
    expect(field.counters.find((c) => c.id === e.id)).toMatchObject({ trust: 0, count: null });
    expect(field.counters.filter((c) => c.trust === 1).length).toBe(others.length);
    expect(field.down).toEqual([]);
  });
  it('shows every counter as its usual, and goes on, when the table has gone quiet', () => {
    const kk: Kept = JSON.parse(JSON.stringify(k)), at = t(2, 12);
    const list = judgePedestrians({ locations: cut.locations, alive: [], quarter: new Map(), hour: new Map(), q: [at + 45 * 60e3, at + H], h: [at, at + H], now: at + 3 * H, k: kk, table, seenFrom: at - 14 * H, stale: at - H });
    expect(kk.feed).toMatchObject({ state: 'missing', since: at - H, reason: { code: 'stale', since: at - H } });
    expect(list.length).toBeGreaterThan(80);
    for (const e of list) expect(e.basis).toBe('estimated');
    expect(list[0].props.status).toMatch(/^(The usual for this hour, the mean of [\d]+( to [\d]+)? Sundays\. )?The City of Melbourne's pedestrian counters have been missing since 1 am\.$/);
    // the counters keep their own standings while nothing is judged
    expect(kk.counters).toEqual(k.counters);
  });
  it(`steps it up on the ${RULE.run}rd hour it counts again, 11 pm, and not before`, () => {
    expect(states[t(21)]['56']).toBe('missing');
    expect(states[t(22)]['56']).toBe('missing');
    expect(states[t(23)]['56']).toBe('counted');
    expect(e56(t(22)).basis).toBe('estimated');
    expect(e56(t(23)).basis).toBe('observed');
  });
});

describe.runIf(MEL)("Casey's street counters, judged (casey-pedestrian-streets.json, the live reply of 7 December)", () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const rows = fx('casey-pedestrian-streets.json'), hour = Date.parse('2026-12-07T09:00:00Z'), now = Date.parse('2026-12-07T10:13:00Z');
  // the hour whole, as the poll judges it once a newer one has come (a first look leaves a channel with no row yet unjudged)
  const k: Kept = { counters: {} };
  const list = judgeCasey({ rows, hour, from: Date.parse('2026-12-07T05:00:00Z'), now, k, table: countsTable(), whole: true });
  it('counts the two channels marked Active, as before, and leaves the Deactivated off the map', () => {
    const counted = list.filter((e) => e.basis === 'observed').map((e) => e.id).sort();
    expect(counted).toEqual(caseyCounters({ rows, now }).map((e) => e.id).sort());
    expect(list.some((e) => /807D3A947978|807D3A947FB0/.test(e.id))).toBe(false);
    expect(k.feed!.state).toBe('counted');
  });
  it('keeps a channel the table knows in its place, as its usual, while it sends nothing', () => {
    for (const e of list.filter((x) => x.basis !== 'observed')) {
      expect(e.basis).toBe('estimated');
      expect(e.props.status).toMatch(/^The usual for this hour/);
      expect((e.props.quality as CounterQuality).state).not.toBe('counted');
    }
  });
  it("says since when a channel silent for weeks has been, from its last row marked Active (casey-pedestrian-last-active.json)", () => {
    const last = caseyLastActive(fx('casey-pedestrian-last-active.json')), kk: Kept = { counters: {} };
    const judged = judgeCasey({ rows, hour, from: Date.parse('2026-12-07T05:00:00Z'), now, k: kk, table: countsTable(), lastActive: last, whole: true });
    // Narre Warren Village, Web Street South: last Active in the hour from 4 am on 10 November (17:00 UTC on the 9th)
    expect(kk.counters['807D3A9487CC'].st).toMatchObject({ state: 'missing', since: Date.parse('2026-11-09T18:00:00Z'), reason: { code: 'silent' } });
    expect((kk.counters['807D3A9487CC'].st!.reason as { atLeast?: boolean }).atLeast).toBeUndefined();
    const e = judged.find((x) => x.id.endsWith('807D3A9487CC'))!;
    expect(e.props.status).toMatch(/Missing: no count since 5 am on 10 November\.$/);
    // without it, the same channel's silence is said to have begun at least as far back as the hours asked for
    expect(k.counters['807D3A9487CC'].st).toMatchObject({ state: 'missing', since: Date.parse('2026-12-07T05:00:00Z'), reason: { atLeast: true } });
  });
  // the third review's rules (tests/quality-portal.test.ts): a channel's rows land up to half an hour apart, so one with no row
  // yet is judged on the hour only once it is whole; until then it keeps its standing, and shows its usual
  it('leaves a channel with no row yet unjudged on a first look at the hour', () => {
    const kk: Kept = { counters: {} }, first = judgeCasey({ rows, hour, from: Date.parse('2026-12-07T05:00:00Z'), now, k: kk, table: countsTable(), lastActive: caseyLastActive(fx('casey-pedestrian-last-active.json')) });
    expect(kk.counters['807D3A9487CC'].st).toBeUndefined();
    // one form for one state, as the other counters say it (the fourth review of 8 December, finding 4)
    expect(first.find((x) => x.id.endsWith('807D3A9487CC'))!.props.status).toMatch(/^The usual for this hour[^.]*\. No count for this hour\.$/);
    expect(first.filter((x) => /unknown/.test(String(x.props.status)))).toEqual([]);
  });
});

describe('the fourth review of 8 December, finding 4: the words a visitor reads', () => {
  const S = Date.parse('2026-11-16T03:00:00Z');   // 2 pm in Melbourne
  const quiet = (from: number, to: number, n: number | null, usual = 10, open = false): CounterHour[] => {
    const out: CounterHour[] = [];
    for (let t = from; t <= to; t += H) out.push({ at: t, n, usual, ...(open && t === from ? { open: true } : {}) });
    return out;
  };
  it('names one since for a silence older than the hours a source holds, for zeros as long, and for one number counted longer than the hours kept', () => {
    // silent from 2 pm, found at midnight; a day on, the table's hours begin at 4 am, and its silence is "since at least" then
    const silent = step(step({ state: 'counted', run: 0 }, judgeCounter(quiet(S, S + 10 * H, null))), judgeCounter(quiet(S + 14 * H, S + 30 * H, null, 10, true)));
    expect(silent).toMatchObject({ state: 'missing', since: S, reason: { code: 'silent', since: S, expected: 170 } });
    expect((silent.reason as { atLeast?: boolean }).atLeast).toBeUndefined();
    expect(standingWords(silent, S + 31 * H)).toBe('Missing: no count since 2 pm on 16 November.');
    // zeros, Casey's channels two days on
    const zeros = step(step({ state: 'counted', run: 0 }, judgeCounter(quiet(S, S + 12 * H, 0, 10, true))), judgeCounter(quiet(S + 26 * H, S + 47 * H, 0, 10, true)));
    expect(zeros).toMatchObject({ state: 'impaired', since: S, reason: { code: 'nobody', since: S, atLeast: true } });
    expect(standingWords(zeros, S + 48 * H)).toBe('Impaired: only zeros since at least 2 pm on 16 November.');
    // zeros known from their start; two days on, the hours asked for begin at that start, and see no further back
    const known = step(step({ state: 'counted', run: 0 }, judgeCounter([{ at: S - H, n: 5, usual: 10 }, ...quiet(S, S + 12 * H, 0)])), judgeCounter(quiet(S, S + 47 * H, 0, 10, true)));
    expect(known.reason).toMatchObject({ code: 'nobody', since: S });
    expect(standingWords(known, S + 48 * H)).toBe('Impaired: only zeros since 2 pm on 16 November.');
    // 444 in each of five hours from 2 pm; nine hours on, the eight kept begin at 3 pm
    const stuck = step(step({ state: 'counted', run: 0 }, judgeCounter(quiet(S, S + 4 * H, 444, 50))), judgeCounter(quiet(S + H, S + 8 * H, 444, 50)));
    expect(stuck).toMatchObject({ state: 'impaired', since: S, reason: { code: 'stuck', since: S, hours: 9 } });
    expect(standingWords(stuck, S + 9 * H)).toBe('Impaired: 444 counted in each of 9 hours since 2 pm.');
    // a counter that counted between is a spell afresh
    const again = replay([ok(S + 11 * H), judgeCounter(quiet(S + 12 * H, S + 22 * H, null))], step({ state: 'counted', run: 0 }, judgeCounter(quiet(S, S + 10 * H, null))))!;
    expect(again.reason).toMatchObject({ code: 'silent', since: S + 12 * H });
  });
  it('says a feed only late whose hour back falls short is impaired from that hour, and steps up at its first hour that qualifies', () => {
    const late = step(step(undefined, ok(T0)), staleFeed(T0 + H, T0 + H)), at = T0 + 3 * H, now = at + H + 78 * 60e3;
    const short = step(late, judgeFeed({ at, counted: 220, usual: 1000, n: 50 }));
    expect(short).toMatchObject({ state: 'impaired', since: at, late: true, reason: { code: 'short', at, share: 0.22 } });
    expect(feedNote(short, now, LINES)).toBe(`Impaired: the hour from ${when(at, now)} held 22% of the usual count. ${LINES.short}`);
    expect(LINES.short).toMatch(/until an hour in which the lines together count 40% of their usual\.$/);
    // a second hour short keeps since when; the first that qualifies steps it up
    expect(step(short, judgeFeed({ at: at + H, counted: 250, usual: 1000, n: 50 }))).toMatchObject({ state: 'impaired', since: at, late: true });
    expect(step(short, judgeFeed({ at: at + H, counted: 900, usual: 1000, n: 50 }))).toMatchObject({ state: 'counted' });
  });
  it('says what a look holds, the rule as the feed\'s sum, and Casey\'s feed by what it is down for', () => {
    expect(COMING).not.toMatch(/\b(still|yet|will|coming)\b/);
    // an hour shown whole that then fell is not one still arriving (the seventh review, 5)
    expect(FELL).not.toMatch(/\b(still|yet|will|coming|so far)\b/);
    expect(FELL).not.toBe(COMING);
    // nor are the hours held after it, read whole (the eighth review, 5)
    expect(AFTER).not.toMatch(/\b(still|yet|will|coming|so far)\b/);
    expect(new Set([AFTER, FELL, COMING]).size).toBe(3);
    for (const w of [LINES.rest, PEDESTRIANS.rest]) expect(w).toMatch(/together count 40% of their usual three hours running\.$/);
    expect(Object.keys(CASEY_FEED)).not.toContain('rest');
  });
  it('says plainly, in the Sources panel, that a portal answered empty, and since when', () => {
    const store = new Map<string, unknown>(), ctx = { cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => { store.set(k, JSON.parse(JSON.stringify(v))); } } as any;
    expect(() => emptyAnswer(ctx, T0, 'pedestrian counts: the table')).toThrow(/^pedestrian counts: the table answered empty$/);
    expect(() => emptyAnswer(ctx, T0 + 5 * 60e3, 'pedestrian counts: the table')).toThrow(/^pedestrian counts: the table answered empty again, 5 minutes after the first time$/);
    expect(emptyAnswer(ctx, T0 + 10 * 60e3, 'pedestrian counts: the table')).toMatchObject({ empty: T0 });
  });
  it('names one thing a counter lacks: with no usual for the hour, its words alone', () => {
    const base: Entity = { id: 'x:1', kind: 'counter', t: T0, lat: -37.8, lon: 144.9, basis: 'observed', props: { status: '', attribution: 'a' } } as any;
    const q: CounterQuality = { state: 'missing', why: 'No count for this hour.', walk: [null, null], feed: { id: 'f', name: 'F', state: 'counted' } };
    expect(usualEntity(base, [['Usual', undefined, undefined]], q, { name: 'F', st: { state: 'counted', run: 0 } }, T0, T0).props.status).toBe('No count for this hour.');
  });
  it.runIf(MEL)("Casey: a channel whose last row marked Active is the hour before the hours asked for is silent from the first of them, and says so with one since", () => {
    const from = Date.parse('2026-12-05T05:00:00Z'), hour = from + 47 * H, table = countsTable();
    // the channel that usually sees the most people over the hours asked for
    const sum = (key: string) => { let u = 0; for (let t = from; t <= hour; t += H) u += tableUsual(table.get(key), t) ?? 0; return u; };
    const id = [...table.keys()].filter((x) => x.startsWith('casey-pedestrian-hourly:')).sort((a, b) => sum(b) - sum(a))[0].split(':')[1];
    const k: Kept = { counters: {} };
    judgeCasey({ rows: [], hour, from, now: hour + 2 * H, k, table, lastActive: new Map([[id, from - H]]), whole: true });
    expect(k.counters[id].st).toMatchObject({ state: 'missing', since: from, reason: { code: 'silent', since: from } });
    expect((k.counters[id].st!.reason as { atLeast?: boolean }).atLeast).toBeUndefined();
  });
});
