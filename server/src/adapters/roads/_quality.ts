import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { cityOffsetMs, type AdapterContext } from '../../core/adapter.ts';
import { ROOT } from '../../core/paths.ts';
import type { Entity } from '../../../../shared/model.ts';
import type { CountSite, CountsFile } from '../../../../shared/movement/shapes.ts';
import { readings } from '../env/_readings.ts';
import { fewer, RULE, standingWords, type CounterHour, type CounterQuality, type Quality, type Reason, type Standing, type Verdict } from '../../../../shared/movement/quality.ts';

/**
 * What the three count adapters share in falling back and stepping up (workstream Q of docs/ACTIVE_TRAVEL_PLAN.md): the usual
 * from the counts table, the standings kept between runs, and the entity a counter becomes while it is not counted. The
 * judgement itself is shared/movement/quality.ts.
 */
const MIN = 60e3, HOUR = 60 * MIN, DAY = 24 * HOUR;

export type Kind = 'weekday' | 'saturday' | 'sunday';
/** The kind of day and the hour by the city's clock, for the clock hour holding `t`: asked of the time zone once an hour and
 *  remembered, since a replay asks it millions of times. */
const clock = new Map<number, [Kind, number]>();
function clockOf(t: number): [Kind, number] {
  const k = Math.floor(t / HOUR);
  let c = clock.get(k);
  if (!c) {
    if (clock.size > 50000) clock.clear();
    const d = new Date(k * HOUR + cityOffsetMs(k * HOUR)), w = d.getUTCDay();
    clock.set(k, (c = [w === 0 ? 'sunday' : w === 6 ? 'saturday' : 'weekday', d.getUTCHours()]));
  }
  return c;
}
/** The kind of day the counts table keeps an hour under. Public holidays are left out of the table and not known here: a
 *  holiday is compared with a working day (handoff-quality.md says what that costs). */
export const kindOfDay = (t: number): Kind => clockOf(t)[0];
export const KIND_LABEL: Record<Kind, string> = { weekday: 'weekdays', saturday: 'Saturdays', sunday: 'Sundays' };

/** The usual from the counts table: the site's mean for this kind of day and hour, when at least six such days lie behind it. */
export function tableUsual(site: CountSite | undefined, t: number): number | undefined {
  if (!site) return undefined;
  const [k, h] = clockOf(t), i = k === 'weekday' ? 0 : k === 'saturday' ? 1 : 2, v = site[k]?.[h];
  return site.days[i] >= 6 && v != null ? v : undefined;
}

/** How many days of this kind lie behind the site's usual for the hour holding `t`, where it has one. */
export function tableDays(site: CountSite | undefined, t: number): number | undefined {
  if (tableUsual(site, t) == null) return undefined;
  const k = clockOf(t)[0];
  return site!.days[k === 'weekday' ? 0 : k === 'saturday' ? 1 : 2];
}
/** What a usual is the mean of, from the days behind it: "the mean of 41 weekdays", "the mean of 12 to 19 Saturdays". The
 *  counts table's weekday means rest on 7 to 251 days (Casey's on 28 to 85), so the days are named, not a span of time. */
export function meanWords(days: (number | undefined)[], t: number): string {
  const d = days.filter((x): x is number => x != null); if (!d.length) return '';
  const lo = Math.min(...d), hi = Math.max(...d);
  return `the mean of ${lo === hi ? lo : `${lo} to ${hi}`} ${KIND_LABEL[kindOfDay(t)]}`;
}

let table: Map<string, CountSite> | undefined;
/** Melbourne's counts table, read once: the usual for every counter it keeps (shared/movement/melbourne/counts.json). One that
 *  cannot be read fails the poll, and says so, rather than leaving every counter without a usual (and so never judged). */
export function countsTable(): Map<string, CountSite> {
  if (table) return table;
  let f: CountsFile;
  try { f = JSON.parse(readFileSync(join(ROOT, 'shared/movement/melbourne/counts.json'), 'utf8')) as CountsFile; } catch (e) { throw new Error(`counts table unreadable: ${(e as Error).message}`.slice(0, 200)); }
  if (!Array.isArray(f?.sites) || !f.sites.length) throw new Error('counts table unreadable: no sites');
  return (table = new Map(f.sites.map((s) => [s.id, s])));
}

/** What an adapter keeps between runs: its feed's standing and each counter's, with the counter's newest judged hours and,
 *  where the adapter follows it, the counter's newest minute as the table last showed it (`seen`); when the feed's newest
 *  count came (`newest`), for the words of a table that answers empty; how far back the server has followed the table
 *  without a gap, where the table says where it begins (`reach`); the hour whose look was taken after it fell (`fell`), what
 *  it held before it fell (`fellFrom`), and the newest hour after it held to its test (`hold`), for `fell`. While the looks at the hour shown hold less than the look before,
 *  when they began to (`lesser`), and while the count lines' list of lines alive leaves out a line whose row is held, when it
 *  began to, by line (`left`): kept in the store, so that a restart does not begin their ten minutes again (each is forgotten
 *  at the first answer without it). While the portal answers empty where it holds counts, when it began to (`empty`): kept in
 *  memory only, for a run of empty answers begun before a stop is not this process's. */
export interface Kept { feed?: Standing; counters: Record<string, { st?: Standing; hours?: CounterHour[]; seen?: number }>; newest?: number; reach?: number; empty?: number; lesser?: number; fell?: number; fellFrom?: number; fellPassed?: boolean; hold?: number; holdFailed?: number; ended?: { at: number; since: number }; shown?: number; left?: Record<string, number> }

/**
 * The standings each adapter holds for the life of the process, by its context (one per adapter): the store is read only when
 * a process starts, and where history is disabled (no SQLite, `history disabled` in the log) these are all there is, so that
 * a restart is the only thing that starts an adapter cold. Copies go in and out, so a poll that fails part way changes nothing.
 */
const memory = new WeakMap<object, Kept>(), told = new WeakSet<object>();
/** The standings kept: from memory, or from the adapter's own store (SQLite, so they survive a restart); empty the first time.
 *  What the store gives is checked (`sound`): a standing that is not one is dropped, and one judged in the future forgets when. */
export function kept(ctx: Pick<AdapterContext, 'cacheGet'>, now = Date.now()): Kept {
  const m = memory.get(ctx); if (m) return structuredClone(m);
  try { return sound(ctx.cacheGet?.('quality'), now); } catch { /* a store that cannot be read keeps nothing */ }
  return { counters: {} };
}
const QUALITY = new Set(['counted', 'impaired', 'missing']);
const num = (x: unknown): x is number => typeof x === 'number' && Number.isFinite(x);
/** A reason as kept, with the numbers its words need, or undefined (`standingWords` would throw on one without them). */
function reason(r: any): Reason | undefined {
  if (!r || typeof r !== 'object') return undefined;
  switch (r.code) {
    case 'silent': case 'nobody': return num(r.since) && num(r.expected) ? { code: r.code, since: r.since, expected: r.expected, ...(r.atLeast === true ? { atLeast: true } : {}) } : undefined;
    case 'stuck': return num(r.since) && num(r.value) && num(r.hours) ? { code: 'stuck', since: r.since, value: r.value, hours: r.hours } : undefined;
    case 'low': case 'short': return num(r.at) && num(r.share) ? { code: r.code, at: r.at, share: r.share } : undefined;
    case 'none': return num(r.at) ? { code: 'none', at: r.at } : undefined;
    case 'stale': return r.since == null || num(r.since) ? { code: 'stale', ...(num(r.since) ? { since: r.since } : {}) } : undefined;
    default: return undefined;
  }
}
/** A standing as kept, or undefined when it is not one; an `at` past `now` (a row dated in the future) is forgotten, so that the
 *  hours that come after are judged. */
function standing(x: any, now: number, deep = true): Standing | undefined {
  if (!x || typeof x !== 'object' || !QUALITY.has(x.state)) return undefined;
  const s: Standing = { state: x.state, run: num(x.run) && x.run >= 0 ? Math.floor(x.run) : 0 };
  if (num(x.since)) s.since = x.since;
  // a reason without the numbers it needs is no reason, and its standing starts afresh
  if (x.reason != null) { const r = reason(x.reason); if (!r) return undefined; s.reason = r; }
  if (s.state !== 'counted' && !s.reason) return undefined;
  if (num(x.at) && x.at <= now + HOUR) s.at = x.at;
  if (x.late === true) s.late = true;
  if (num(x.back) && s.run > 0) s.back = x.back;
  if (deep && s.at != null && x.was && typeof x.was === 'object' && ['fails', 'short', 'holds', 'qualifies'].includes(x.was.says)) {
    const from = x.was.from == null ? undefined : standing(x.was.from, now, false);
    if (x.was.from == null || from) s.was = { says: x.was.says, ...(from ? { from } : {}), ...(num(x.was.held) ? { held: x.was.held } : {}) };
  }
  return s;
}
/** The standings kept, as far as they are sound. */
export function sound(k: any, now = Date.now()): Kept {
  const out: Kept = { counters: {} };
  if (!k || typeof k !== 'object') return out;
  const f = standing(k.feed, now); if (f) out.feed = f;
  if (num(k.newest) && k.newest <= now + HOUR) out.newest = k.newest;
  if (num(k.fell) && k.fell <= now + HOUR) {
    out.fell = k.fell;
    if (num(k.fellFrom) && k.fellFrom >= 0) out.fellFrom = k.fellFrom;
    if (k.fellPassed === true) out.fellPassed = true;
    if (num(k.hold) && k.hold > k.fell && k.hold <= now + HOUR) out.hold = k.hold;
    if (num(k.holdFailed) && k.holdFailed > k.fell && k.holdFailed <= now + HOUR) out.holdFailed = k.holdFailed;
  }
  const e = k.ended; if (e && typeof e === 'object' && num(e.at) && num(e.since) && e.since < e.at && e.at <= now + HOUR) out.ended = { at: e.at, since: e.since };
  if (num(k.shown) && k.shown <= now + HOUR) out.shown = k.shown;
  // when a run of failed polls began is never after now
  if (num(k.lesser) && k.lesser <= now) out.lesser = k.lesser;
  if (k.left && typeof k.left === 'object' && !Array.isArray(k.left)) {
    const left = Object.entries<unknown>(k.left).filter((x): x is [string, number] => num(x[1]) && x[1] <= now);
    if (left.length) out.left = Object.fromEntries(left);
  }
  if (num(k.reach) && k.reach <= now + HOUR) out.reach = k.reach;
  if (k.counters && typeof k.counters === 'object' && !Array.isArray(k.counters)) {
    for (const [id, c] of Object.entries<any>(k.counters)) {
      if (!c || typeof c !== 'object') continue;
      const st = standing(c.st, now);
      const hours = Array.isArray(c.hours) ? c.hours.filter((h: any) => h && num(h.at) && h.at <= now + HOUR && (h.n === null || num(h.n)) && (h.usual == null || num(h.usual))) : undefined;
      out.counters[id] = { ...(st ? { st } : {}), ...(hours?.length ? { hours } : {}), ...(num(c.seen) && c.seen <= now + HOUR ? { seen: c.seen } : {}) };
    }
  }
  return out;
}
/** Keep them for the next run: in memory, and in the store for a month, without when a run of empty answers began. */
export function keep(ctx: Pick<AdapterContext, 'cacheSet'> & Partial<Pick<AdapterContext, 'cacheGet' | 'log'>>, k: Kept): void {
  memory.set(ctx, structuredClone(k));
  const { empty: _, ...stored } = k;
  try { ctx.cacheSet?.('quality', stored, 30 * DAY); } catch { /* optional */ }
  if (!told.has(ctx)) {
    told.add(ctx);
    let stored = false; try { stored = ctx.cacheGet?.('quality') != null; } catch { /* none */ }
    if (!stored) ctx.log?.('no store: the standings are kept in memory, and a restart judges the counts afresh');
  }
}
/** How long a portal may answer empty where it holds counts before its feed is taken as having nothing new: ten minutes. At
 *  the pedestrian counters' five-minute polls the third empty answer running, ten minutes after the first, takes the feed as
 *  gone quiet; after a failed poll the runtime asks again about 2, 4 and 8 minutes later, so in service it is the fourth, about
 *  fourteen minutes after the first. The City's pedestrian table drained to empty for 45 minutes on 8 December. */
export const EMPTY_FOR = 10 * MIN;
/**
 * The portal answered empty where it holds counts (`what` names the answer): a failed poll, the list a visitor has staying as
 * it was, until the answers have been empty for `EMPTY_FOR` running. Then the standings as kept are returned, for the poll to
 * take the feed as having nothing newer than its newest count (`staleFeed`). When the empty answers began is kept in memory
 * between polls, and a process starting has none (`Kept`); a poll whose answers are sound forgets it. The pedestrian table
 * with a newest minute older than one already read and two hours old (`wentBack`) is failing the same way, and the poll
 * fails in the words `said` gives.
 */
export function emptyAnswer(ctx: Pick<AdapterContext, 'cacheGet' | 'cacheSet'> & Partial<Pick<AdapterContext, 'log'>>, now: number, what: string, said?: string): Kept {
  const k = kept(ctx, now);
  k.empty ??= now;
  const mins = Math.round((now - k.empty) / MIN);
  if (now - k.empty < EMPTY_FOR) { keep(ctx, k); throw new Error(said ?? `${what} answered empty${mins ? ` again, ${mins} minute${mins === 1 ? '' : 's'} after the first time` : ''}`); }
  return k;
}
/** Whether a portal's newest reading (`newest`, the end of its newest hour, or the table's newest minute) is older than the
 *  newest already read (`k.newest`, kept in the store). Rows only come in, so it is the portal failing: on 9 December at 3:14
 *  am the count lines' API, its dataset being rebuilt, named the hour from 5 pm on 21 July its newest, and the feed was taken
 *  as silent since 6 pm on 21 July. Nothing is taken from such an answer: the poll fails, saying what the portal gave, for no
 *  longer than what a visitor has stands (`failsBack`; for the pedestrian table, whose counters last forty minutes, as an
 *  empty answer does, `emptyAnswer`, and only where the answer would be taken as its silence); then the feed has nothing
 *  newer than the newest reading read, and is dated from it. */
export const wentBack = (k: Kept, newest: number): boolean => Number.isFinite(newest) && newest > 0 && k.newest != null && newest < k.newest;
/** How long what a poll of the count lines or of Casey's counters sets stands on a visitor's map: each entity expires this
 *  long after the poll that made it. */
export const SHOWN_FOR = 3 * HOUR;
/** The longest the runtime waits after a failed poll of a feed polled every fifteen minutes before it polls again: fifteen
 *  minutes, and a fifth more at most (core/runtime.ts). */
export const RETRY_AT_MOST = 18 * MIN;
/** Whether a poll of the count lines or of Casey's counters at `now`, given a newest hour older than the one read, which ended
 *  at `last` (`wentBack`), fails: while what a visitor has would still stand at the next poll. It was set by a poll no earlier
 *  than `last`, for neither feed takes an hour that has not ended (the count lines ask for none, Casey's adapter drops its
 *  rows), and it stands `SHOWN_FOR`. On the day's log Casey's newest hour came within fifteen minutes of its end, and a list
 *  set so stands no more than a quarter of an hour longer. */
export const failsBack = (now: number, last: number): boolean => now - last < SHOWN_FOR - RETRY_AT_MOST;

/** A counter's newest judged hours with `h` added in its place, consecutive and at most `max`. */
export function remember(hours: CounterHour[] | undefined, h: CounterHour, max = RULE.stuck + 3): CounterHour[] {
  const prev = (hours ?? []).filter((x) => x.at < h.at), last = prev[prev.length - 1];
  return [...(last && last.at === h.at - HOUR ? prev : []), h].slice(-max);
}

/** The feed's words for the Sources panel while it is not counted, or undefined while it is: why, and what its counters show
 *  until when (`rest`; `late` for a feed down only because nothing new came, which steps up at its first whole hour; `short`
 *  for such a feed whose hour back fell short, which steps up at its first hour that qualifies). */
export function feedNote(feed: Standing | undefined, now: number, words: string | { rest: string; late?: string; short?: string }): string | undefined {
  if (!feed || feed.state === 'counted') return undefined;
  const w = typeof words === 'string' ? { rest: words } : words;
  return `${standingWords(feed, now)} ${feed.late ? (feed.state === 'impaired' ? w.short : w.late) ?? w.rest : w.rest}`;
}

/** What `props.quality` says of a counter shown as `shown`, its feed being `feed`. */
export function quality(shown: Standing, feed: { id: string; name: string; st?: Standing }, now: number, modes: Pick<CounterQuality, 'walk' | 'ride'>): CounterQuality {
  const f = feed.st ?? { state: 'counted' as Quality, run: 0 }, ok = shown.state === 'counted';
  const blank = (v?: [number | null, number | null]) => (v ? [ok ? v[0] : null, v[1]] as [number | null, number | null] : undefined);
  return {
    state: shown.state, ...(ok ? {} : { since: shown.since, why: standingWords(shown, now) }),
    ...(modes.walk ? { walk: blank(modes.walk) } : {}), ...(modes.ride ? { ride: blank(modes.ride) } : {}),
    feed: { id: feed.id, name: feed.name, state: f.state, ...(f.state === 'counted' ? {} : { since: f.since, why: standingWords(f, now) }) },
  };
}

/** An answer that cannot be right: a look at an hour that holds less than the look before it (rows, or people counted, only
 *  come in). The poll fails, so that nothing is judged or shown from it, and the list a visitor has stays as it was. */
export class Unsound extends Error {}

/**
 * A look at the hour judged last that holds less than the look before it (`fewer`): rows only come in, so it is the portal
 * failing, and fails the poll (`Unsound`, `lesserFailed`), until such looks have stood for `EMPTY_FOR`. Then the look is taken
 * so that the polls stop failing, what it holds the measure of the next, and the hour is marked as fallen (`k.fell`), with the
 * most it held before it fell (`k.fellFrom`): it and the hours after it are held to a test (`fell`). The look again at the
 * hour, whole, once a newer hour has come (`whole`), is taken at once, however long such looks have stood: it is the last, and
 * set aside (`fell`), and a cut that begins in the ten minutes before the hour shown turns is held as one that begins sooner
 * (the eighth review, 1). A look that holds no less forgets when they began (`k.lesser`). `now` undefined (a replay, each
 * hour looked at once) never takes one.
 */
export function lesser(k: Kept, v: Verdict, now: number | undefined, what: () => string, whole = false): void {
  if (!fewer(k.feed, v)) { delete k.lesser; return; }
  if (now == null || (!whole && (k.lesser == null || now - k.lesser < EMPTY_FOR))) throw new Unsound(what());
  delete k.lesser;
  const was = k.feed!.was!;
  k.fellFrom = Math.max(k.fell === v.at ? k.fellFrom ?? 0 : 0, was.held ?? 0);
  k.feed = { ...k.feed!, was: { ...was, held: v.held } };
  // a second take of the hour already fallen (its look again, whole, holding fewer while the hours after it are held) keeps
  // those hours and the first of them that failed, so that the hold's end is dated as before (the tenth review)
  if (k.fell !== v.at) { delete k.hold; delete k.holdFailed; }
  k.fell = v.at; delete k.fellPassed; delete k.ended;
}
/** How much of what it held before it fell a fallen hour's look must hold to be shown as counts: nine tenths. A revision by a
 *  few people is the portal's; an hour shown at 40% of what it held is not (the seventh review, 4). */
export const KEEPS = 0.9;
/**
 * Whether a first look at the hour from `at` is held back: every counter shows its usual for the hour, and no standing moves.
 * The hour whose look was taken after it fell (`lesser`) is held back unless, as it stands, it qualifies against the usual and,
 * where the adapter says what a look holds (`held`, people), holds nine tenths of the most it held before it fell (`fellFrom`):
 * 'fell'. Its look again, whole, once a newer hour has come, is held to the same test, and then set aside (`Unsound`), for what
 * it lost would be judged as counted nobody. Whether its last look, first or whole, passed is kept (`fellPassed`): one that
 * passed is a revision, and the hours after it are judged as with no fall before them (the eighth review, 2). Else the hours
 * after it, first read while every hour since it that was read has been held back, are held back unless they qualify (`hold`,
 * the newest so held): 'after'; for at most two hours after it, the span after which a table with nothing newer has gone
 * quiet. A gap, the server away, does not end them: an hour never read was never seen to qualify (the eighth review, 4). An hour
 * after it that is not held back ends them, and is judged as it stands: where it fails, from the first hour held that failed
 * (`holdFailed`, `since`; `dated`), which the server read failing and held back (the eighth review, 3), at each look at it
 * while it is the newest judged (`ended`); only where it is the hour next after the last held, for across an hour never read
 * the server cannot say the failure ran on (the ninth review, 1).
 * The hours held back after it are never looked at whole, the feed's last hour judged staying the one that fell. The marks
 * are kept in the store, so that a server started again does not show the hours as counts.
 */
export function fell(k: Kept, at: number, o: { whole?: boolean; stale?: boolean; qualifies: () => boolean; fails?: () => boolean; held?: number }, what: () => string): { held?: 'fell' | 'after'; since?: number } {
  if (o.stale) return {};
  if (k.ended && at !== k.ended.at && !o.whole) delete k.ended;
  if (k.fell == null) return k.ended?.at === at ? { since: k.ended.since } : {};
  if (at === k.fell) {
    const passes = o.qualifies() && (o.held == null || k.fellFrom == null || o.held >= KEEPS * k.fellFrom);
    if (passes) k.fellPassed = true; else delete k.fellPassed;
    if (o.whole) throw new Unsound(what());
    return passes ? {} : { held: 'fell' };
  }
  if (o.whole || at < k.fell) return {};
  const last = k.hold ?? k.fell;
  if (!k.fellPassed && at <= k.fell + 2 * HOUR && !o.qualifies()) {
    k.hold = Math.max(at, last);
    if (k.holdFailed == null && o.fails?.()) k.holdFailed = at;
    return { held: 'after' };
  }
  const since = at <= last + HOUR ? k.holdFailed : undefined;
  delete k.fell; delete k.fellFrom; delete k.fellPassed; delete k.hold; delete k.holdFailed;
  if (since == null) return {};
  k.ended = { at, since };
  return { since };
}
/** The verdict of the hour that ends the hours held after a fallen hour (`fell`): one that fails is dated from the first of
 *  them that failed, `since`. */
export const dated = (v: Verdict, since?: number): Verdict => (since != null && v.says === 'fails' && v.reason.code !== 'stale' && since < v.at ? { ...v, since } : v);
/** A poll that fails on a look at the hour shown that holds less than the one before (`lesser`): when such looks began is
 *  kept, and nothing else the poll did; written only at the first. */
export function lesserFailed(ctx: Pick<AdapterContext, 'cacheGet' | 'cacheSet'> & Partial<Pick<AdapterContext, 'log'>>, now: number): void {
  const k = kept(ctx, now); if (k.lesser != null) return;
  k.lesser = now; keep(ctx, k);
}

/** What a counter shows while its feed's hour, as it stands, would fail were it whole: what the look holds. */
export const COMING = 'The counts for this hour so far are too few to show.';
/** What a counter shows while the hour shown is one whose look was taken after it fell, and is held back (`fell`), where a
 *  look at it was shown as counts (`shown`). */
export const FELL = 'The counts for this hour fell after they were first shown.';
/** What a counter shows while the hour shown is one held back after a fallen hour (`fell`), read whole (the eighth review, 5). */
export const AFTER = 'The counts for this hour are too few to show, after an hour whose counts fell.';
/**
 * What every counter on its usual says while the hour from `at` is held back (`fell`) or not yet the feed's to show: that its
 * counts fell after they were first shown only where a look at it was shown as counts (`k.shown`, the newest hour so shown,
 * kept in the store); an hour that fell before any look at it was shown says its counts are too few to show (the ninth review, 3).
 */
export const heldWords = (k: Kept, at: number, held?: 'fell' | 'after'): string => (held === 'fell' && k.shown === at ? FELL : held === 'after' ? AFTER : COMING);
/** What `props.quality` says of a counter that is counted but sent nothing for the hour shown: missing for this hour, its
 *  counts null, so that nothing on it is taken as a count. */
export function noCount(q: CounterQuality): CounterQuality {
  const n = (v?: [number | null, number | null]) => (v ? [null, v[1]] as [number | null, number | null] : undefined);
  return { ...q, state: 'missing', why: 'No count for this hour.', ...(q.walk ? { walk: n(q.walk) } : {}), ...(q.ride ? { ride: n(q.ride) } : {}) };
}

/**
 * The entity a counter becomes while it is not counted: the same id, place and label, its basis `estimated`, and in place of
 * its counts the usual for the hour from the counts table, named as the usual, with why and since when. Nothing on it reads
 * as a count, and its words need not say so: the readings are named "Usual" and the basis is estimated. `usual` is [name, value] pairs; a counter with no usual for the hour keeps its place with the words alone.
 */
export function usualEntity(base: Entity, usual: [string, number | undefined, number | undefined][], q: CounterQuality, feed: { name: string; st?: Standing }, now: number, at: number): Entity {
  // "The City of Melbourne's count lines have been impaired since 2 pm on 18 November: the hour from 7 pm held 9% of the usual count."
  const why = q.feed.state !== 'counted' ? standingWords(feed.st, now, undefined, feed.name) : q.why ?? '';
  const known = usual.filter(([, v]) => v != null), mean = meanWords(known.map(([, , d]) => d), at);
  // a feed that has nothing new: the entity is as of its newest count, so that the source's newest observation does not move
  const r = feed.st?.state !== 'counted' ? feed.st?.reason : undefined, t = r?.code === 'stale' && r.since != null ? Math.min(base.t, r.since) : base.t;
  return {
    ...base, basis: 'estimated', t,
    props: {
      readings: readings(known.map(([name, value]) => [name, value, 'people'])),
      ...(base.props.on ? { on: base.props.on } : {}),
      // without a usual, the words alone: the readings show none, and the panel names one thing it lacks
      status: known.length ? `The usual for this hour${mean ? `, ${mean}` : ''}. ${why}`.trim() : why || 'The usual for this hour is unknown.',
      quality: q,
      attribution: base.props.attribution,
    },
  };
}
