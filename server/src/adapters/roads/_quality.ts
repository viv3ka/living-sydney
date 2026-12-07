import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { cityOffsetMs, type AdapterContext } from '../../core/adapter.ts';
import { ROOT } from '../../core/paths.ts';
import type { Entity } from '../../../../shared/model.ts';
import type { CountSite, CountsFile } from '../../../../shared/movement/shapes.ts';
import { readings } from '../env/_readings.ts';
import { RULE, standingWords, type CounterHour, type CounterQuality, type Quality, type Standing } from '../../../../shared/movement/quality.ts';

/**
 * What the three count adapters share in falling back and stepping up (workstream Q of docs/ACTIVE_TRAVEL_PLAN.md): the usual
 * from the counts table, the standings kept between runs, and the entity a counter becomes while it is not counted. The
 * judgement itself is shared/movement/quality.ts.
 */
const HOUR = 3600e3, DAY = 24 * HOUR;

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

let table: Map<string, CountSite> | undefined;
/** Melbourne's counts table, read once: the usual for every counter it keeps (shared/movement/melbourne/counts.json). */
export function countsTable(): Map<string, CountSite> {
  if (table) return table;
  try {
    const f = JSON.parse(readFileSync(join(ROOT, 'shared/movement/melbourne/counts.json'), 'utf8')) as CountsFile;
    table = new Map(f.sites.map((s) => [s.id, s]));
  } catch { table = new Map(); }
  return table;
}

/** What an adapter keeps between runs: its feed's standing and each counter's, with the counter's newest judged hours. */
export interface Kept { feed?: Standing; counters: Record<string, { st?: Standing; hours?: CounterHour[] }> }

/**
 * The standings each adapter holds for the life of the process, by its context (one per adapter): the store is read only when
 * a process starts, and where history is disabled (no SQLite, `history disabled` in the log) these are all there is, so that
 * a restart is the only thing that starts an adapter cold. Copies go in and out, so a poll that fails part way changes nothing.
 */
const memory = new WeakMap<object, Kept>(), told = new WeakSet<object>();
/** The standings kept: from memory, or from the adapter's own store (SQLite, so they survive a restart); empty the first time. */
export function kept(ctx: Pick<AdapterContext, 'cacheGet'>): Kept {
  const m = memory.get(ctx); if (m) return structuredClone(m);
  try { const k = ctx.cacheGet?.<Kept>('quality'); if (k && typeof k === 'object' && k.counters) return k; } catch { /* a store that cannot be read keeps nothing */ }
  return { counters: {} };
}
/** Keep them for the next run: in memory, and in the store for a month. */
export function keep(ctx: Pick<AdapterContext, 'cacheSet'> & Partial<Pick<AdapterContext, 'cacheGet' | 'log'>>, k: Kept): void {
  memory.set(ctx, structuredClone(k));
  try { ctx.cacheSet?.('quality', k, 30 * DAY); } catch { /* optional */ }
  if (!told.has(ctx)) {
    told.add(ctx);
    let stored = false; try { stored = ctx.cacheGet?.('quality') != null; } catch { /* none */ }
    if (!stored) ctx.log?.('no store: the standings are kept in memory, and a restart judges the counts afresh');
  }
}
/** A counter's newest judged hours with `h` added in its place, consecutive and at most `max`. */
export function remember(hours: CounterHour[] | undefined, h: CounterHour, max = RULE.stuck + 3): CounterHour[] {
  const prev = (hours ?? []).filter((x) => x.at < h.at), last = prev[prev.length - 1];
  return [...(last && last.at === h.at - HOUR ? prev : []), h].slice(-max);
}

/** The feed's words for the Sources panel while it is not counted, or undefined while it is: why, and what its counters show
 *  until when (`rest`; `late` for a feed down only because nothing new came, which steps up at its first whole hour). */
export function feedNote(feed: Standing | undefined, now: number, words: string | { rest: string; late?: string }): string | undefined {
  if (!feed || feed.state === 'counted') return undefined;
  const w = typeof words === 'string' ? { rest: words } : words;
  return `${standingWords(feed, now)} ${feed.late && w.late ? w.late : w.rest}`;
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
export function usualEntity(base: Entity, usual: [string, number | undefined][], q: CounterQuality, feed: { name: string; st?: Standing }, now: number): Entity {
  // "The City of Melbourne's count lines have been impaired since 2 pm on 18 November: the hour from 7 pm held 9% of the usual count."
  const why = q.feed.state !== 'counted' ? standingWords(feed.st, now, undefined, feed.name) : q.why ?? '';
  const known = usual.filter(([, v]) => v != null);
  return {
    ...base, basis: 'estimated',
    props: {
      readings: readings(known.map(([name, value]) => [name, value, 'people'])),
      ...(base.props.on ? { on: base.props.on } : {}),
      status: `${known.length ? "The usual for this hour, the past year's mean" : 'The usual for this hour is unknown'}. ${why}`.trim(),
      quality: q,
      attribution: base.props.attribution,
    },
  };
}
