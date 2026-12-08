/**
 * Whether a count may be shown as a count: one judgement for every live counter and every feed of counters
 * (docs/ACTIVE_TRAVEL_PLAN.md, workstream Q; the measurements behind each number are in docs/active-travel/handoff-quality.md
 * and are printed again by `python3 -I tools/movement/quality_measure.py`).
 *
 * A counter or a feed is *counted* (its numbers may be shown as counts), *impaired* (it reports numbers that cannot be true:
 * a feed at a twelfth of its usual, a counter that counts nobody through a busy day or the same number hour after hour) or
 * *missing* (it reports nothing: a counter gone silent, a feed gone stale). It steps down at the first hour that fails and
 * steps up only after a run of hours that qualify, so that one good hour in a faulty week changes nothing.
 *
 * Pure: no clock, no network, no store. The adapters pass the hours, the usual and the time; they keep the standing between
 * runs (ctx.cacheSet) and put it on each entity as `props.quality`, where the present hour (workstream L) reads it through
 * `forField`. Nothing here knows which city it is in, nor what is counted: the same rule takes a feed of vehicles that report
 * how full they are (Sydney, later) as `counted` vehicles reporting against the `usual` number that report.
 */
import { CITY } from '../city.ts';
import type { Entity } from '../model.ts';
import type { Mode } from './shapes.ts';

const HOUR = 3600e3;

export type Quality = 'counted' | 'impaired' | 'missing';

/** The numbers of the rule, each measured on the City of Melbourne's own archives (handoff-quality.md, "The rule"). */
export const RULE = {
  /** A counter that has counted nobody, or sent nothing, through hours whose usual adds to this many people has stopped, not
   *  the street. Silences this deep came 9.4 times a counter-year to the City's pedestrian counters over two years, two
   *  thirds of them on five counters with nightly gaps, and 11.5 times a line-year to the count lines before their fall; a
   *  street that truly empties stays far below it. (At 200 people: 6.6 and 7.4.) */
  silent: 100,
  /** The same number counted in this many hours running, each usually seeing at least `stuckUsual` people, is a stuck sensor.
   *  The pedestrian counters' longest such run in two years was 4 (eleven times, as a count by chance can repeat); the
   *  count lines' three runs of 5 and 6 were each unlikely by chance: 44 in each of five evening hours, 1 an hour for six. */
  stuck: 5,
  stuckUsual: 10,
  /** A feed whose hour holds less than this share of its usual, summed over its counters, cannot be true. The count lines'
   *  hours on ordinary days never fell below 0.236 in the year before their fall, on public holidays below 0.140; the
   *  pedestrian counters' never below 0.271 and 0.163 in two years. Since the fall the lines' hours sit at a median of 0.077,
   *  the first at 0.089. */
  low: 0.125,
  /** An hour of a feed holding at least this share of its usual qualifies it to step up; one between `low` and this falls
   *  short, breaking the run. Since the fall no hour of the count lines reached it but two whole hours a fortnight apart (1.053,
   *  1.043); the highest of the rest was 0.326. Before it, 99.2% of hours on ordinary days did. */
  up: 0.4,
  /** A feed hour whose usual adds to fewer people than this says nothing either way. */
  feedUsual: 100,
  /** Nor does a feed hour summing fewer counters than this: the share of a few is a counter's share, and a counter is never
   *  judged by its share. Feeds of k of the City's pedestrian counters, chosen at random, every one of them counting, fell
   *  under `low` by chance in 0.33% of hours at k = 2, 0.066% at 3, 0.0057% at 10 and 0.0017% at 20. (Casey's street
   *  channels, ten in all, are not judged as a feed by their share at whatever count: `judgeCasey`.) */
  feedCounters: 10,
  /** Hours that qualify, one after another, before a counter or a feed steps up. The fall's whole hours came one at a time.
   *  Of 1,034 times a pedestrian counter counted again within a day of a silence and then fell silent again, 110 counted for
   *  under three hours: three keeps those down without holding back the many that count half the day between nightly gaps. */
  run: 3,
  /** Hours that qualify before a feed down only because nothing new came (stale) steps up: lateness is not a fault in the
   *  counts, so its first whole hour is enough. The archives hold what was published, not when, so how often each portal ran
   *  late they cannot tell; the only whole-feed gap longer than an hour in them is the count lines' 33 hours of February
   *  2026, never filled. */
  afterLate: 1,
} as const;
/** The rule's numbers as a type, any of them changeable (a test may judge a fixture of a few lines as the feed they stand for). */
export type Rule = { [K in keyof typeof RULE]: number };

/** What was seen, in numbers; `whyWords` says it in words. */
export type Reason =
  /** a counter that sent nothing since `since`, while about `expected` people usually pass; `atLeast` when the silence may have
   *  begun before the hours that were seen */
  | { code: 'silent'; since: number; expected: number; atLeast?: boolean }
  /** a counter that sent zeros since `since`, while about `expected` people usually pass */
  | { code: 'nobody'; since: number; expected: number; atLeast?: boolean }
  /** a counter that counted `value` in each of `hours` hours from `since` */
  | { code: 'stuck'; since: number; value: number; hours: number }
  /** a feed whose hour starting `at` held `share` of its usual */
  | { code: 'low'; at: number; share: number }
  /** a feed down already whose newest hour, starting `at`, held `share` of its usual: more than `low`, less than `up` */
  | { code: 'short'; at: number; share: number }
  /** a feed that reported nothing in the hour starting `at` (a feed of vehicles that reports no fullness): what was published
   *  has a gap, and a feed counted before is only late */
  | { code: 'none'; at: number }
  /** a feed with nothing newer than `since` */
  | { code: 'stale'; since?: number };

/** What one hour says. `fails` steps a counted counter down; `qualifies` counts toward the run that steps it up; `short` (an
 *  hour of a feed between the two thresholds, holding `share` of its usual) does neither but breaks the run; `holds` (an hour
 *  too quiet to tell) leaves everything as it was. `open` marks a look at an hour whose rows still come in, which more rows
 *  could worsen: it steps nothing up. `few`, an hour that holds too few counters to tell: a feed that was only late is not
 *  back on it. `held`, how much the look held (rows, or people counted), where the adapter says: a
 *  later look at the same hour that holds less is set aside (`fewer`). */
export type Verdict = (
  | { at: number; says: 'fails'; state: 'impaired' | 'missing'; since?: number; reason: Reason }
  | { at: number; says: 'short'; share?: number }
  | { at: number; says: 'qualifies' | 'holds'; open?: true; few?: true }
) & { held?: number };

/** A counter's or a feed's standing between hours: what is kept between runs, and survives a restart. */
export interface Standing {
  state: Quality;
  /** when it stepped down: the start of the first hour that failed, or the counter's last count before a silence */
  since?: number;
  /** the newest reason it is not counted */
  reason?: Reason;
  /** hours that have qualified one after another since the last that failed */
  run: number;
  /** the start of the newest hour judged, so that an hour judged again is not counted twice */
  at?: number;
  /** down only because nothing new came: it steps up at its first whole hour (`RULE.afterLate`), not after a run */
  late?: true;
  /** the start of the first hour of the run that is stepping it up, while `run` is above 0: since when it has counted again */
  back?: number;
  /** what the newest hour was judged, how much that look held, and the standing before it: the hour judged again while its
   *  rows still come in is judged afresh from that standing, so that a row landing late is not lost */
  was?: { says: Verdict['says']; from?: Omit<Standing, 'was'>; held?: number };
}

/**
 * One step: the standing after the hour `v`. A counter or feed first seen is counted unless its first hour fails. The newest
 * hour judged again (a poll that comes back before the next hour, its late rows landed, or the adapter's look at it whole once
 * a newer hour has come) is judged afresh from the standing before it, whatever the later look says: rows only come in, so
 * the later look is the fuller one, and more rows can turn an hour too quiet to tell into one that fails. A later look that
 * holds less than the one before it is the portal failing, not a fuller hour, and changes nothing (`fewer`).
 */
export function step(prev: Standing | undefined, v: Verdict, rule: Pick<Rule, 'run' | 'afterLate'> = RULE): Standing {
  // a feed with nothing new: the newest hour it has sent stays the newest judged, so that the hours it sends on coming back,
  // older than the one that should have come, are judged; and nothing more will come for that hour
  if (v.says === 'fails' && v.reason.code === 'stale') {
    const { was: _, at: __, ...s } = stepOnce(prev, v, rule);
    return prev?.at != null ? { ...s, at: prev.at } : s;
  }
  if (prev?.was && prev.at === v.at) return fewer(prev, v) ? prev : once(prev.was.from, v, rule);
  return once(prev, v, rule);
}
/** Whether `v` looks again at the hour `prev` judged last and holds less than that look did (fewer lines or channels,
 *  fewer people): rows only come in, so it is set aside. An adapter asks before judging the hour's counters, which are set
 *  aside with it. */
export const fewer = (prev: Standing | undefined, v: Verdict): boolean =>
  prev?.was?.held != null && v.held != null && prev.at === v.at && v.held < prev.was.held;
function once(prev: Standing | undefined, v: Verdict, rule: Pick<Rule, 'run' | 'afterLate'>): Standing {
  const s = stepOnce(prev, v, rule);
  if (s === prev) return prev;
  // an older hour that fails steps down, and the newest can no longer be judged again
  if (prev?.at != null && v.at < prev.at) { const { was: _, ...rest } = s; return rest; }
  const from = prev && (({ was: _, ...rest }) => rest)(prev);
  return { ...s, was: { says: v.says, ...(from ? { from } : {}), ...(v.held != null ? { held: v.held } : {}) } };
}
function stepOnce(prev: Standing | undefined, v: Verdict, rule: Pick<Rule, 'run' | 'afterLate'>): Standing {
  const at = Math.max(prev?.at ?? -Infinity, v.at);
  const base = prev && (({ was: _, ...rest }) => rest)(prev);
  if (v.says === 'fails') {
    // a late feed's hour that holds nothing at all is the outage still: a table back after hours away whose lost minutes are
    // never filled in; it stays late, and steps up at its first hour that holds counts
    if (base?.late && v.reason.code === 'none') return { ...base, at };
    // only late while every hour that failed since it stepped down failed for want of anything new: nothing newer than it
    // should be (stale), or an hour that holds nothing at all though later ones come (none), a gap in what was published, as a
    // table away under two hours whose minutes between are lost, not a fault in the counts
    const late = (v.reason.code === 'stale' || v.reason.code === 'none') && (!base || base.state === 'counted' || base.late) ? { late: true as const } : {};
    // a failing hour steps down at once, even one judged before; down already, it keeps the time it stepped down
    if (!base || base.state === 'counted') return { state: v.state, ...(v.since != null ? { since: v.since } : {}), reason: v.reason, run: 0, at, ...late };
    const { late: _, back: __, ...rest } = base;
    // down for counts that were wrong, and now with nothing new as well: still what it was since it stepped down, the quiet its
    // newest word ("Impaired since 2 pm on 18 November, and silent since 3 am.")
    if (v.reason.code === 'stale' && !base.late) return { ...rest, reason: v.reason, run: 0, at };
    // down only for want of anything new, or since a time not known (a server that never saw a count), and now failing for
    // its counts: it steps down from this hour, as a feed counted would
    const fault = v.reason.code !== 'stale' && v.reason.code !== 'none';
    const since = ((base.late && fault) || rest.since == null) && v.since != null ? { since: v.since } : {};
    // failing again with no hour counted between: the same spell, said with one since
    return { ...rest, ...since, state: v.state, reason: base.run === 0 ? still(base.reason, v.reason) : v.reason, run: 0, at, ...late };
  }
  if (!base) return { state: 'counted', run: 0, at };
  // an hour judged before is not counted twice; but a feed down only for want of anything new steps up at its first sound
  // look, whichever hour that look is of (the hour it had judged before going quiet, as like as a newer one)
  if (base.at != null && v.at <= base.at && !base.late) return prev!;
  if (base.state === 'counted') return { ...base, at };
  // a look that more rows could still worsen steps nothing up: the hour is judged again as its rows come in, and whole
  if ((v.says === 'holds' || v.says === 'qualifies') && v.open) return { ...base, at };
  // a feed down only for want of anything new, whose hours come again too quiet to tell: nothing says its counts are wrong.
  // An hour of too few counters is not the feed back: a table filling again a counter at a time
  if (v.says === 'holds') return base.late && !v.few ? { state: 'counted', run: 0, at } : { ...base, at };
  const { back, ...rest } = base;
  // an hour that falls short breaks the run, and is the newest word on the feed: its share, impaired (counts came, too few).
  // A feed down only for want of anything new is impaired from its first hour back that falls short, and stays late: the
  // hour may hold only what came after a portal's gap, and its first hour that qualifies steps it up
  if (v.says === 'short') {
    if (v.share == null) return { ...rest, run: 0, at };
    const from = rest.since == null || (rest.late && rest.state === 'missing') ? { since: v.at } : {};
    return { ...rest, ...from, state: 'impaired', reason: { code: 'short', at: v.at, share: v.share }, run: 0, at };
  }
  const run = base.run + 1;
  return run >= (base.late ? rule.afterLate : rule.run) ? { state: 'counted', run: 0, at } : { ...rest, run, at, back: back ?? v.at };
}

/**
 * The reason of a standing down already that fails again with no hour counted between: the spell it is in, from its start,
 * where the newer look sees less of it (a silence older than the hours a source holds, one number counted longer than the
 * hours kept), so that its words name one since. A newer look that sees as far back, or further, is taken as it is.
 */
function still(prev: Reason | undefined, next: Reason): Reason {
  const quiet = (r: Reason): r is Extract<Reason, { code: 'silent' | 'nobody' }> => r.code === 'silent' || r.code === 'nobody';
  // a look that begins where the spell began sees no further back: the start known before stands
  if (prev && quiet(prev) && quiet(next) && prev.since <= next.since) {
    return { code: next.code, since: prev.since, expected: Math.max(prev.expected, next.expected), ...(prev.atLeast && (prev.since < next.since || next.atLeast) ? { atLeast: true as const } : {}) };
  }
  if (prev?.code === 'stuck' && next.code === 'stuck' && prev.value === next.value && prev.since < next.since) {
    return { ...next, since: prev.since, hours: next.hours + Math.round((next.since - prev.since) / HOUR) };
  }
  return next;
}

/** Every verdict in turn, oldest first. */
export const replay = (verdicts: Iterable<Verdict>, from?: Standing, rule: Pick<Rule, 'run' | 'afterLate'> = RULE) => {
  let s = from;
  for (const v of verdicts) s = step(s, v, rule);
  return s;
};

// ---- a counter ----------------------------------------------------------------------------------------------------------

/** One hour of a counter: its start, the people counted in it (null where the source sent nothing for this counter, 0 where
 *  it sent zero), and its usual where one is known. `open` on the first hour seen: the counter may have counted nothing
 *  before it too, for all anyone here knows. */
export interface CounterHour { at: number; n: number | null; usual?: number; open?: boolean }

/**
 * The newest of `hours` (consecutive, oldest first, as far back as is known) judged against the usual. Fails when the counter
 * has counted nobody since some hour while the usual since adds to `rule.silent` people (missing if it sent nothing, impaired
 * if it sent zeros), or has counted the same number `rule.stuck` hours running at hours that usually see `rule.stuckUsual`.
 * Qualifies when it counted someone; holds otherwise. A single counter is never judged by how far below its usual it is: the
 * busiest hours of event places (Birrarung Marr, the river's bridges) swing too far to tell a fault from a quiet day.
 */
export function judgeCounter(hours: CounterHour[], rule: Pick<Rule, 'silent' | 'stuck' | 'stuckUsual'> = RULE): Verdict {
  const last = hours[hours.length - 1];
  if (!last) throw new Error('judgeCounter: no hour');
  let i = hours.length, expected = 0;
  while (i > 0 && !hours[i - 1].n) { i--; expected += hours[i].usual ?? 0; }
  // zeros are a counter counting nobody, nothing is a counter gone silent: the newest hour says which it is now
  const wrote = last.n === 0;
  if (i < hours.length && expected >= rule.silent) {
    const since = hours[i].at, more = i === 0 && hours[0].open ? { atLeast: true } : {};
    return wrote
      ? { at: last.at, says: 'fails', state: 'impaired', since, reason: { code: 'nobody', since, expected: Math.round(expected), ...more } }
      : { at: last.at, says: 'fails', state: 'missing', since, reason: { code: 'silent', since, expected: Math.round(expected), ...more } };
  }
  let j = hours.length;
  while (j > 0 && hours[j - 1].n != null && hours[j - 1].n! > 0 && hours[j - 1].n === last.n && (hours[j - 1].usual ?? 0) >= rule.stuckUsual) j--;
  if (hours.length - j >= rule.stuck) {
    const since = hours[j].at;
    return { at: last.at, says: 'fails', state: 'impaired', since, reason: { code: 'stuck', since, value: last.n!, hours: hours.length - j } };
  }
  return { at: last.at, says: last.n ? 'qualifies' : 'holds' };
}

/**
 * The hours a counter has sent nothing in, from the hour after its last count (or, where no count is known, from `seenFrom`,
 * the first hour the source's window shows) to the hour starting `at`, each with its usual: what `judgeCounter` needs to see a
 * silence that began before the hours it remembers. At most `max` hours, the newest kept.
 */
export function quietHours(lastCount: number | undefined, at: number, usual: (t: number) => number | undefined, seenFrom = at, max = 24 * 8): CounterHour[] {
  // a count newer than `at` (a store or a window a little ahead of the hour judged) leaves the one hour `at` quiet
  const from = Math.min(at, lastCount == null ? Math.ceil(seenFrom / HOUR) * HOUR : Math.floor(lastCount / HOUR) * HOUR + HOUR), out: CounterHour[] = [];
  const start = Math.max(from, at - (max - 1) * HOUR);
  for (let t = start; t <= at; t += HOUR) out.push({ at: t, n: null, usual: usual(t), ...(t === start && (lastCount == null || start > from) ? { open: true } : {}) });
  return out;
}

// ---- a feed -------------------------------------------------------------------------------------------------------------

/** One hour of a feed: what all its counters counted that have a usual, their usual summed, and how many they are (`n`). For a
 *  feed of vehicles that report fullness, `counted` is the vehicles reporting and `usual` the number that usually do. `more`
 *  and `moreN`, where counters not in the sum may still join it with a row for the hour: their usual summed, and how many.
 *  `held`, how much the look held, passed on to the verdict. */
export interface FeedHour { at: number; counted: number; usual: number; n?: number; more?: number; moreN?: number; held?: number }

/** Fails when the hour holds less than `rule.low` of the usual (missing when it holds nothing), qualifies at `rule.up` or
 *  more, falls short between, and holds when the usual is too small to tell, or the counters too few (`few`). A verdict that
 *  the counters still to come could worsen, were each to count nobody, is `open`: an hour too few to tell that they would
 *  make one to judge, or one that qualifies only while they are left out. */
export function judgeFeed(h: FeedHour, rule: Pick<Rule, 'low' | 'up' | 'feedUsual' | 'feedCounters'> = RULE): Verdict {
  const v = judgeFeedHour(h, rule);
  return h.held != null ? { ...v, held: h.held } : v;
}
function judgeFeedHour(h: FeedHour, rule: Pick<Rule, 'low' | 'up' | 'feedUsual' | 'feedCounters'>): Verdict {
  const more = h.more ?? 0, moreN = h.moreN ?? 0, open = more > 0 ? { open: true as const } : {};
  const judged = (usual: number, n?: number) => usual >= rule.feedUsual && !(n != null && n < rule.feedCounters);
  if (!judged(h.usual, h.n)) {
    const few = h.n != null && h.n < rule.feedCounters ? { few: true as const } : {};
    return { at: h.at, says: 'holds', ...(judged(h.usual + more, h.n != null ? h.n + moreN : undefined) ? open : {}), ...few };
  }
  const share = h.counted / h.usual;
  if (share <= 0) return { at: h.at, says: 'fails', state: 'missing', since: h.at, reason: { code: 'none', at: h.at } };
  if (share < rule.low) return { at: h.at, says: 'fails', state: 'impaired', since: h.at, reason: { code: 'low', at: h.at, share } };
  if (share < rule.up) return { at: h.at, says: 'short', share };
  return { at: h.at, says: 'qualifies', ...(h.counted / (h.usual + more) < rule.up ? open : {}) };
}

/** A feed with nothing newer than `since` when the hour starting `at` should have come: missing from `since`, or, where when
 *  its newest count came is not known (a server that has never seen one, asking a table that answers empty), missing. */
export const staleFeed = (at: number, since?: number): Verdict =>
  ({ at, says: 'fails', state: 'missing', ...(since != null ? { since } : {}), reason: { code: 'stale', ...(since != null ? { since } : {}) } });

// ---- words --------------------------------------------------------------------------------------------------------------

/** The city's clock, made once: a DateTimeFormat is slow to make, and the words are written for many counters an hour. */
let fmt: Intl.DateTimeFormat | undefined;
const parts = (t: number) => {
  const p: Record<string, string> = {};
  for (const x of (fmt ??= new Intl.DateTimeFormat('en-AU', { timeZone: CITY.timeZone, hourCycle: 'h23', year: 'numeric', month: 'long', day: 'numeric', hour: 'numeric', minute: '2-digit' })).formatToParts(new Date(t))) p[x.type] = x.value;
  return p;
};
/** "2 pm on 18 November 2026", "2:14 pm" on the day of `now`, "2 pm on 18 November" in the year of `now`. */
export function when(t: number, now?: number): string {
  const p = parts(t), h = +p.hour, clock = `${h % 12 || 12}${p.minute !== '00' ? ':' + p.minute : ''} ${h < 12 ? 'am' : 'pm'}`;
  if (now != null) { const q = parts(now); if (q.year === p.year && q.month === p.month && q.day === p.day) return clock; if (q.year === p.year) return `${clock} on ${p.day} ${p.month}`; }
  return `${clock} on ${p.day} ${p.month} ${p.year}`;
}

const pct = (x: number) => (x < 0.01 ? 'less than 1%' : `${Math.round(x * 100)}%`);
/** How many would usually have passed in a silence, while that says something: within a day of its start. A silence of weeks
 *  is said by its since alone. */
/** The people a span of silence or zeros usually sees, named only within sixteen hours of its start: the reach of the
 *  shortest window a source gives (the pedestrian table's), past which a spell is seen in part and its people are not known
 *  whole, though its start is (`still`). */
const passed = (r: { since: number; expected: number }, now?: number) =>
  now != null && now - r.since > 16 * HOUR ? '' : `, a span that usually sees about ${r.expected.toLocaleString('en-AU')} people`;

/** What was seen, as the clause after a colon: "no count since 2:14 pm, a span that usually sees about 640 people". `unit`
 *  names what a feed's numbers are of (people; vehicles reporting how full they are). The public site's words say a thing
 *  once (docs/ACTIVE_TRAVEL_PLAN.md, "The site's words"): "Impaired" needs no "too little to be true" after it. */
export function whyWords(r: Reason, now?: number, unit = 'count'): string {
  switch (r.code) {
    case 'silent': return `no count since ${r.atLeast ? 'at least ' : ''}${when(r.since, now)}${passed(r, now)}`;
    case 'nobody': return `only zeros since ${r.atLeast ? 'at least ' : ''}${when(r.since, now)}${passed(r, now)}`;
    case 'stuck': return `${r.value.toLocaleString('en-AU')} counted in each of ${r.hours} hours since ${when(r.since, now)}`;
    case 'low': case 'short': return `the hour from ${when(r.at, now)} held ${pct(r.share)} of the usual ${unit}`;
    case 'none': return `the hour from ${when(r.at, now)} was empty`;
    case 'stale': return r.since != null ? `silent since ${when(r.since, now)}` : 'silent';
  }
}

/**
 * The standing as one sentence, or, given `subject` (a feed's name, plural), as a sentence about it, saying each thing once.
 * Down: "Impaired since 2 pm on 18 November 2026: the hour from 7 pm held 8% of the usual count." / "The City of Melbourne's
 * count lines have been impaired since 2 pm on 18 November: …"; where the hour that failed is when it stepped down, "Impaired:
 * the hour from 7 pm held 9% of the usual count." Nothing new: "Missing since 1:05 am." / "Missing." / "Impaired since 2 pm on
 * 18 November, and silent since 3 am." Stepping up again, a run of hours qualifying: "Missing from 11 am; counting again since
 * 9 pm." / "The City of Melbourne's count lines were impaired from 2 pm on 18 November and have been recovering since 10 am."
 * Empty for a counted standing.
 */
export function standingWords(s: Standing | undefined, now?: number, unit?: string, subject?: string): string {
  if (!s || s.state === 'counted' || !s.reason) return '';
  const word = s.state === 'missing' ? 'Missing' : 'Impaired', r = s.reason;
  if (s.run > 0 && s.back != null && s.since != null) {
    // what was impaired recovers; what was missing counts again
    const again = s.state === 'impaired' ? 'recovering' : 'counting again';
    return subject
      ? `${subject} were ${word.toLowerCase()} from ${when(s.since, now)} and have been ${again} since ${when(s.back, now)}.`
      : `${word} from ${when(s.since, now)}; ${again} since ${when(s.back, now)}.`;
  }
  let since = s.since != null ? ` since ${when(s.since, now)}` : '', tail = '';
  if (r.code === 'stale') {
    // nothing new: missing says it, since its newest count; impaired before, the quiet is added to it
    if (!since && r.since != null) since = ` since ${when(r.since, now)}`;
    else if (s.state === 'impaired') tail = r.since != null && r.since !== s.since ? `, and silent since ${when(r.since, now)}` : ', and now silent';
  } else if (r.code === 'none' && r.at === s.since) {
    // the empty hour is when it went missing: said by its since
  } else if (((r.code === 'low' || r.code === 'short' || r.code === 'none') && r.at === s.since) || ((r.code === 'silent' || r.code === 'nobody' || r.code === 'stuck') && r.since === s.since)) {
    // the reason says since when itself
    since = ''; tail = `: ${whyWords(r, now, unit)}`;
  } else tail = `: ${whyWords(r, now, unit)}`;
  if (!subject) return `${word}${since}${tail}.`;
  return `${subject} ${since ? 'have been' : 'are'} ${word.toLowerCase()}${since}${tail}.`;
}

// ---- on an entity, and for the present hour (L) -------------------------------------------------------------------------

/** What a counter's entity carries as `props.quality` (an object, so the panel does not print it). */
export interface CounterQuality {
  /** what this counter is shown as: its own standing, or its feed's where the feed is not counted */
  state: Quality;
  since?: number;
  /** why in words, for the panel and the reading; absent when counted */
  why?: string;
  /** the people counted in the hour and the usual for it from counts.json, by mode: what the field compares. The count is
   *  null when the counter is not counted (nothing it reports may be taken as a count) */
  walk?: [number | null, number | null];
  ride?: [number | null, number | null];
  /** the feed the counter belongs to, and its own standing */
  feed: { id: string; name: string; state: Quality; since?: number; why?: string };
}

/** What a counter is shown as: its feed's standing where the feed has stepped down, its own otherwise. */
export function shownAs(counter: Standing | undefined, feed: Standing | undefined): Standing {
  if (feed && feed.state !== 'counted') return feed;
  return counter ?? { state: 'counted', run: 0 };
}

/** A counter that may bend the field: its place, the mode it counts, what it counted against its usual, and the trust the
 *  field may put in it before distance and age (1 counted, 0 not). */
export interface FieldCounter { id: string; source: string; lat: number; lon: number; mode: Mode; count: number | null; usual: number | null; trust: number }
/** A feed that has stepped down, for the reading to name. */
export interface FeedDown { id: string; name: string; state: 'impaired' | 'missing'; since?: number; why: string }

/**
 * For the present hour (workstream L): from the counters' entities in the store, which may bend the field now and with what
 * trust, and which feeds have stepped down. Only a counted counter with a count and a usual bends the field (trust 1); one that
 * is impaired or missing is listed with trust 0 and no count, so that a cell near it can say the counts nearby are impaired.
 * Entities without `props.quality` are not counters and are left out.
 */
export function forField(entities: Iterable<Entity>): { counters: FieldCounter[]; down: FeedDown[] } {
  const counters: FieldCounter[] = [], down = new Map<string, FeedDown>();
  for (const e of entities) {
    const q = e.props?.quality as CounterQuality | undefined; if (!q?.feed) continue;
    const ok = q.state === 'counted';
    for (const mode of ['walk', 'ride'] as const) {
      const v = q[mode]; if (!v) continue;
      counters.push({ id: e.id, source: e.source, lat: e.lat, lon: e.lon, mode, count: ok ? v[0] : null, usual: v[1], trust: ok && v[0] != null && v[1] != null && v[1] > 0 ? 1 : 0 });
    }
    if (q.feed.state !== 'counted' && !down.has(q.feed.id)) down.set(q.feed.id, { id: q.feed.id, name: q.feed.name, state: q.feed.state, since: q.feed.since, why: q.feed.why ?? '' });
  }
  return { counters, down: [...down.values()] };
}
