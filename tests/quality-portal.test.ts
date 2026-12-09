import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { HERE } from '../server/src/core/adapter.ts';
import { feedHour, lineHours, type LinePlace } from '../server/src/adapters/roads/melbourne-counts.ts';
import { AFTER, COMING, countsTable, EMPTY_FOR, FELL, RETRY_AT_MOST, SHOWN_FOR, sound, tableUsual, type Kept } from '../server/src/adapters/roads/_quality.ts';
import { judgeFeed, RULE, when, type Standing, type Verdict } from '../shared/movement/quality.ts';
import type { Entity } from '../shared/model.ts';
import { caseyWorld, DAY, H, linesWorld, MIN, pedWorld, type Moves } from './portals.ts';

/**
 * Each count adapter's poll driven through what its portal can do (tests/portals.ts), the rules of falling back and stepping
 * up checked after every poll (the third review of 8 December, docs/active-travel/handoff-quality.md):
 *
 * 1. a poll fails only on an answer that cannot be right (an empty answer, here: in these worlds no hour is rewritten), and a
 *    poll that fails leaves the list a visitor has as it was, as the runtime does;
 * 2. no counter is shown as counted in an hour whose whole look is under `low`; a fallen feed is shown impaired;
 * 3. a feed whose every hour is sound and published is shown counted at every poll, late included; where an hour is never
 *    published it is never shown impaired; and it steps down only on an hour whose whole look fails (an hour of minutes lost
 *    while the portal was away fails, the minutes it holds being a part of it);
 * 4. a feed that was only late is shown counted by its first whole sound hour;
 * 5. whatever any step stores, `sound()` reads;
 * 6. what a portal does in passing (a first look in part, an empty answer, an outage whose hours are filled in after, a
 *    server restarted on its store, counters behind the rest) shows no counter down: every counter here counts its usual,
 *    give or take 15%;
 * 7. a counted feed shows every count the portal holds for the hour shown, where its every hour is sound and published.
 *
 * The visitor's list is what each rule reads, beside what the adapter stores.
 */
const MEL = HERE.has('melbourne');
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));
const iso = (t: number) => new Date(t).toISOString().slice(0, 16);

type Kind = 'lines' | 'ped' | 'casey';
interface Poll { at: number; feed?: Standing; list: Entity[]; stored: unknown; note?: string;
  /** when the list shown was made: the poll before, where this one failed */
  made: number; threw?: string; empty: string[] }

/** A Monday, 8 am in Melbourne (AEDT): the worlds begin three days before. */
const T = Date.parse('2026-11-16T08:00:00+11:00');
const EVERY: Record<Kind, number> = { lines: 15 * MIN, ped: 5 * MIN, casey: 15 * MIN };

/** The times an adapter polls from `from` to `to`, every `step`, hourly while the portal is away more than a day (the rules
 *  hold the same; the test is quicker), with none while the server is down (`down`). */
function schedule(from: number, to: number, step: number, moves: Moves, down: { from: number; to: number }[] = []): number[] {
  const out: number[] = [];
  for (let t = from; t <= to;) {
    if (!down.some((d) => t >= d.from && t < d.to)) out.push(t);
    const long = (moves.away ?? []).some((a) => t >= a.from + 2 * H && t < a.to - 2 * H && a.to - a.from > DAY);
    t += long ? H : step;
  }
  return out;
}

/**
 * Drive `kind`'s poll at each of `times` against `world`, a process started afresh at the first and at each of `restarts`
 * (the store kept), and check the rules after each poll through `check`. A poll that fails keeps the list and the note a
 * visitor has, as the runtime does; it may fail only where an answer was empty, or where `fails` allows.
 */
async function drive(kind: Kind, world: { json: (now: number) => (u: string) => Promise<any>; buffer?: (now: number) => (u: string) => Promise<Buffer>; asked: string[] }, times: number[], restarts: number[], check: (p: Poll, store: Map<string, unknown>) => void, fails?: (at: number) => boolean) {
  const store = new Map<string, unknown>();
  let poll: ((ctx: any) => Promise<void>) | undefined, n = 0, list: Entity[] = [], note: string | undefined, made = -Infinity;
  let ctx: any, at = 0, json: (u: string) => Promise<any> = async () => undefined, empty: string[] = [];
  vi.useFakeTimers({ toFake: ['Date'] });
  for (const t of times) {
    if (!poll || restarts.some((r) => r <= t && r > (times[times.indexOf(t) - 1] ?? -Infinity))) {
      vi.resetModules();
      const mod = await import(kind === 'ped' ? '../server/src/adapters/roads/melbourne-sensors.ts' : '../server/src/adapters/roads/melbourne-counts.ts');
      const a = (mod.default as any[]).find((x) => x.id === (kind === 'lines' ? 'com-transport-activity-counts' : kind === 'ped' ? 'com-pedestrian-past-hour' : 'casey-pedestrian-hourly'));
      poll = (c) => a.poll(c);
      // one context for the life of a process, as the runtime gives an adapter: what it keeps in memory lasts until a restart
      ctx = {
        json: async (u: string) => {
          const r = await json(u);
          if ((Array.isArray(r) && !r.length) || (Array.isArray(r?.results) && !r.results.length)) empty.push(decodeURIComponent(u));
          return r;
        },
        ...(world.buffer ? { buffer: (u: string) => world.buffer!(at)(u) } : {}),
        setEntities: (l: Entity[]) => { list = l; made = at; }, log: () => {}, note: (x?: string) => { note = x; },
        cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))),
      };
    }
    at = t;
    vi.setSystemTime(at);
    json = world.json(at); empty = [];
    // 1. fails only on an answer that cannot be right, keeping the list a visitor has
    let threw: string | undefined;
    try { await poll!(ctx); } catch (e) { threw = (e as Error).message; }
    if (threw && !empty.length && !fails?.(at)) throw new Error(`${kind} at ${iso(at)}: the poll failed with no answer empty: ${threw}`);
    n++;
    const stored = store.get('quality') as Kept;
    check({ at, feed: stored?.feed, list, stored, note, made, threw, empty }, store);
  }
  vi.useRealTimers();
  return n;
}

/** 5. what is stored, read back by `sound`, is what was stored. */
function readsBack(p: Poll) {
  expect(sound(JSON.parse(JSON.stringify(p.stored)), p.at), `sound() at ${iso(p.at)}`).toEqual(p.stored);
}

// ---- each feed's whole look at an hour, as the portal will hold it, judged by the adapter's own rule ----------------------

const places = () => new Map<string, LinePlace>(Object.entries(fx('count-lines-places.json') as Record<string, [number, number, string]>).map(([id, [lat, lon, name]]) => [id, { lat, lon, name }]));
function linesWhole(w: ReturnType<typeof linesWorld>, X: number): Verdict {
  const last = new Map<string, number>();
  for (let h = X - 8 * DAY; h < X; h += H) for (const r of w.rows(h)) last.set(r.countlineid, h);
  const lines = lineHours({ rows: w.rows(X), alive: [...last].map(([countlineid, h]) => ({ countlineid, last: new Date(h).toISOString() })), places: places(), table: countsTable(), hour: [X, X + H] });
  return judgeFeed(feedHour(lines, X, true));
}
function pedWhole(w: ReturnType<typeof pedWorld>, X: number): Verdict {
  const table = countsTable(), now = w.final(X);
  let counted = 0, usual = 0, n = 0;
  for (const id of w.ids) {
    let alive = false;
    for (let h = X - 15 * H; h <= X && !alive; h += H) alive = (w.final(h).get(id) ?? 0) > 0;
    const u = tableUsual(table.get(`com-pedestrian-hourly:${id}`), X); if (!alive || u == null) continue;
    usual += u; counted += now.get(id)!; n++;
  }
  return judgeFeed({ at: X, counted, usual, n });
}
/** Casey's feed is never judged by its share (judgeCasey): an hour fails only when the portal holds nothing for it. */
const caseyWhole = (w: ReturnType<typeof caseyWorld>, X: number): Verdict => (w.rows(X).length ? { at: X, says: 'holds' } : { at: X, says: 'fails', state: 'missing', reason: { code: 'none', at: X } as any });
const whole = (kind: Kind, w: any) => (X: number) => (kind === 'lines' ? linesWhole(w, X) : kind === 'ped' ? pedWhole(w, X) : caseyWhole(w, X));

/** The feed's standing as a visitor's list shows it (every entity says the same), or undefined for no list. */
const shownFeed = (list: Entity[]): string | undefined => (list[0]?.props.quality as any)?.feed?.state;
/** 6. the counters a visitor's list shows down on their own (its feed counted, its own standing not, since a time). */
const shownDown = (list: Entity[]) => list.filter((e) => { const q = e.props.quality as any; return q && q.state !== 'counted' && q.feed?.state === 'counted' && q.since != null; });

/** Whether the portal held, when the list was made, a count for the counter `e` shows, for the hour it shows. */
function holds(kind: Kind, w: any, e: Entity, p: Poll): boolean {
  const id = e.id.slice(e.id.indexOf(':') + 1);
  if (kind === 'lines') return (w as ReturnType<typeof linesWorld>).rows(e.t - H, p.made).some((r) => r.countlineid === id);
  if (kind === 'ped') return p.feed?.at != null && ((w as ReturnType<typeof pedWorld>).held(p.feed.at, p.made).get(id) ?? 0) > 0;
  // a channel shows its newest row from the three hours before
  for (let h = Math.floor(p.made / H) * H; h >= p.made - 3 * H; h -= H) if ((w as ReturnType<typeof caseyWorld>).rows(h, p.made).some((r) => r.dev_netid === id)) return true;
  return false;
}
/** 7. each poll at which a counted feed shows a counter without its count, where the portal held one for the hour shown. */
function showsCounts(kind: Kind, w: any) {
  const wrong: string[] = [];
  return {
    wrong,
    check(p: Poll) {
      if (shownFeed(p.list) !== 'counted') return;
      const gone = p.list.filter((e) => e.basis !== 'observed' && holds(kind, w, e, p));
      if (gone.length) wrong.push(`${iso(p.at)}: ${gone.length} of ${p.list.length}, as "${String(gone[0].props.status).slice(-60)}"${p.threw ? ' (the poll failed)' : ''}`);
    },
  };
}

/** 6. each counter that steps down, and when: none, where every hour of every counter is sound. */
function countersDown() {
  const prev = new Map<string, string>(), downs: string[] = [];
  return {
    downs,
    check(p: Poll) {
      for (const [id, c] of Object.entries((p.stored as Kept | undefined)?.counters ?? {})) {
        const s = c.st?.state ?? 'counted';
        if (s !== 'counted' && (prev.get(id) ?? 'counted') === 'counted') downs.push(`${id} at ${iso(p.at)}, ${c.st!.reason?.code}`);
        prev.set(id, s);
      }
      for (const e of shownDown(p.list)) if (!downs.some((d) => d.startsWith(`shown ${e.id} `))) downs.push(`shown ${e.id} at ${iso(p.at)}: ${(e.props.quality as any).why}`);
    },
  };
}

/**
 * 3. the feed steps down (impaired, or missing for a fault: late, for want of anything new, is not a step down, and 4 holds
 * it) only on an hour whose whole look fails. Checked where it steps down, on the hour it was judged on.
 */
function stepsDownOnlyFor(kind: Kind, judge: (X: number) => Verdict, label: string) {
  let before: Standing | undefined;
  const down = (s?: Standing) => !!s && s.state !== 'counted' && !s.late;
  return (p: Poll) => {
    if (down(p.feed) && !down(before)) {
      const v = judge(p.feed!.at!);
      expect(v.says, `${kind} (${label}) stepped down at ${iso(p.at)} on ${iso(p.feed!.at!)}, whose whole look ${v.says}: ${JSON.stringify(p.feed)}`).toBe('fails');
    }
    before = p.feed;
  };
}

const MOVES: [string, Moves][] = [
  ['as it should', {}],
  ['a first look in part', { part: 0.1, partLag: 20 * MIN }],
  ['an hour never filled', { never: (h: number) => (h - T) % DAY === 13 * H }],
  ['every 37th request answered empty', { empty: (n: number) => n % 37 === 5 }],
];
/** The pedestrian table loads each counter's minutes in order, some counters behind the rest: past the hour judged. */
const PED_MOVES: [string, Moves][] = [
  ['with a tenth of its counters 70 minutes behind the rest', { part: 0.9, partLag: 70 * MIN }],
  ['with nine tenths of its counters 70 minutes behind the rest', { part: 0.1, partLag: 70 * MIN }],
];

describe.runIf(MEL)('the count adapters through what a portal can do', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's counters are off Sydney's map
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const from = T, to = T + 2 * DAY;

  for (const kind of ['lines', 'ped', 'casey'] as const) {
    const world = (moves: Moves) => (kind === 'lines' ? linesWorld(T - 3 * DAY, moves) : kind === 'ped' ? pedWorld(moves) : caseyWorld(T - 3 * DAY, moves));

    for (const [label, moves] of [...MOVES, ...(kind === 'ped' ? PED_MOVES : [])]) {
      it(`${kind}, the portal ${label}, polled two days: steps down only on an hour whose whole look fails${moves.never ? '' : ', and steps no counter down'}`, async () => {
        const w = world(moves), down = stepsDownOnlyFor(kind, whole(kind, w), label), counters = countersDown(), counts = showsCounts(kind, w), shown: string[] = [];
        await drive(kind, w, schedule(from, to, EVERY[kind], moves), [], (p) => {
          readsBack(p); down(p); counters.check(p);
          // 3. every hour sound and published: counted at every poll; an hour never published: never impaired
          const f = shownFeed(p.list) ?? 'counted';
          if (moves.never ? f === 'impaired' : f !== 'counted') shown.push(`${iso(p.at)}: ${f}${p.note ? `, "${p.note}"` : ''}${p.threw ? ' (the poll failed)' : ''}`);
          // 7. as it should, and an empty answer in passing: a counted feed shows the counts the portal holds
          if (!moves.never && moves.part == null) counts.check(p);
        });
        expect(shown, `${kind} (${label}): the feed shown not counted`).toEqual([]);
        if (!moves.never) expect(counters.downs, `${kind} (${label}): counters stepped down`).toEqual([]);
        expect(counts.wrong, `${kind} (${label}): counts held but not shown`).toEqual([]);
      }, 120_000);
    }

    for (const away of [1 * H, 3 * H, 20 * H, 3 * DAY, 9 * DAY, 40 * DAY]) {
      for (const lost of [false, true]) {
        const label = `away ${away / H} hours, its hours ${lost ? 'never filled' : 'filled in'}`;
        it(`${kind}, the portal ${label}: steps down only on an hour whose whole look fails, and is late only until its first whole sound hour${lost ? '' : '; steps no counter down'}`, async () => {
          const a = { from: T + 6 * H + 17 * MIN, to: T + 6 * H + 17 * MIN + away, lost }, moves: Moves = { away: [a] }, w = world(moves), down = stepsDownOnlyFor(kind, whole(kind, w), label), counters = countersDown();
          const late: string[] = [];
          await drive(kind, w, schedule(from, a.to + DAY, EVERY[kind], moves), [], (p) => {
            readsBack(p); down(p); counters.check(p);
            // 4. once a whole hour newer than the outage is sound and the adapter has looked at it, the feed is shown counted
            if (p.at > a.to + (kind === 'ped' ? 2 * H : 3 * H) && (shownFeed(p.list) ?? 'counted') !== 'counted') late.push(`${iso(p.at)} ${shownFeed(p.list)}${p.feed?.late ? ' late' : ''}`);
          });
          expect(late, `${kind} still late after its first whole sound hour`).toEqual([]);
          if (!lost) expect(counters.downs, `${kind} (${label}): counters stepped down`).toEqual([]);
        }, 120_000);
      }
    }

    it(`${kind}: the server down an hour to forty days, then started afresh on its store: steps down only on an hour whose whole look fails, steps no counter down, and is counted again`, async () => {
      for (const down of [1 * H, 20 * H, 3 * DAY, 9 * DAY, 40 * DAY]) {
        const label = `server down ${down / H} hours`, moves: Moves = {}, w = world(moves), d = { from: T + 5 * H, to: T + 5 * H + down }, check = stepsDownOnlyFor(kind, whole(kind, w), label), counters = countersDown();
        let last: Poll | undefined;
        await drive(kind, w, schedule(from, d.to + 6 * H, EVERY[kind], moves, [d]), [d.to], (p) => { readsBack(p); check(p); counters.check(p); last = p; });
        expect(last!.feed, `${kind} after ${label}`).toMatchObject({ state: 'counted' });
        expect(counters.downs, `${kind} (${label}): counters stepped down`).toEqual([]);
      }
    }, 120_000);
  }

  for (const [label, moves] of MOVES) {
    it(`lines and pedestrian counters, the portal ${label}, the feed falling: never shown as counted on an hour whose whole look fails`, async () => {
      const fall = T + 10 * H, m: Moves = { ...moves, health: (h) => (h >= fall ? 0.05 : 1) };
      const lw = linesWorld(T - 3 * DAY, m), named: string[] = [];
      let shown = 0;
      // 2. fallen, the feed is shown impaired once its first fallen hour is looked at whole (an hour never published: missing)
      const impaired = (kind: Kind, p: Poll, by: number) => {
        const f = shownFeed(p.list);
        if (p.at >= fall + by && f !== 'impaired' && !(moves.never && f === 'missing')) named.push(`${kind} at ${iso(p.at)}: ${f}`);
      };
      await drive('lines', lw, schedule(from, T + DAY, EVERY.lines, m), [], (p) => {
        readsBack(p); impaired('lines', p, 4 * H);
        for (const e of p.list) {
          if (e.basis !== 'observed') continue;
          const X = e.t - H, v = linesWhole(lw, X);
          expect(v.says === 'fails', `count line ${e.id} shown as counted at ${iso(p.at)} for ${iso(X)}, whose whole look fails`).toBe(false);
          shown++;
        }
      });
      expect(shown).toBeGreaterThan(0);
      const pw = pedWorld(m);
      await drive('ped', pw, schedule(from, T + DAY, EVERY.ped, m), [], (p) => {
        readsBack(p); impaired('ped', p, 3 * H);
        const X = p.feed?.at; if (X == null) return;
        if (p.list.some((e) => e.basis === 'observed')) expect(pedWhole(pw, X).says === 'fails', `pedestrian counters shown as counted at ${iso(p.at)} for ${iso(X)}, whose whole look fails`).toBe(false);
      });
      expect(named, 'a fallen feed not shown impaired').toEqual([]);
    }, 120_000);
  }

  // ---- an answer that cannot be right (the fourth review of 8 December) ------------------------------------------------

  for (const [share, mins] of [[0.3, 9], [0.08, 9], [0.3, 30], [0.08, 30], [0.125, 30], [0.2, 30], [0.35, 30], [0.42, 30], [0.6, 30], [0.95, 30]]) {
    it(`pedestrian counters, every sum of the table at ${share * 100}% for ${mins} minutes, the hour shown read whole before: the polls fail for ten minutes, the list as it was; a cut that stands ten minutes is taken, and shown as counts only if it qualifies against the usual and holds nine tenths of what the hour held, else every counter on its usual and no standing moved (finding 1, in the sixth review's both-ways form; the nine tenths, the seventh review, 4)`, async () => {
      // 4 pm: the hour from 2 pm has been shown whole since about 3:40, and is shown until about 4:36
      const cut = { from: T + 8 * H, to: T + 8 * H + mins * MIN, share }, w = pedWorld({ cut: [cut] }), short: string[] = [], impaired: string[] = [], usualOnly: string[] = [], counted: string[] = [], said = new Set<string>();
      let failed = 0;
      await drive('ped', w, schedule(T, T + 12 * H, EVERY.ped, {}), [], (p) => {
        readsBack(p); if (p.threw) failed++;
        if (shownFeed(p.list) === 'impaired') impaired.push(iso(p.at));
        if (p.list.length && !p.list.some((e) => e.basis === 'observed')) { usualOnly.push(iso(p.at)); for (const e of p.list) said.add(String((e.props.quality as any)?.why)); }
        else if (p.at >= cut.to) counted.push(iso(p.at));
        const X = p.feed?.at; if (X == null) return;
        const whole = w.final(X);
        for (const e of p.list) {
          const n = (e.props.quality as any)?.walk?.[0], all = whole.get(e.id.split(':')[1]);
          if (e.basis === 'observed' && n != null && all != null && n < all / 2) short.push(iso(p.at));
        }
      }, (at) => at >= cut.from && at < cut.to);
      // the polls at 4 and 4:05 fail; the cut taken at 4:10 while it lasts: under nine tenths of what the hour held (and so
      // under 40% of the usual, or at 42% and 60% of it) every counter shows its usual for the hour and the feed keeps its
      // standing, at 95% the counts are shown; the sums whole again at the poll after it, the hour judged afresh and its counts
      // shown
      const taken = mins >= 10 ? schedule(cut.from + 10 * MIN, cut.to - MIN, EVERY.ped, {}).map(iso) : [];
      expect(failed).toBe(2);
      expect([...new Set(short)], 'polls showing counts under half the hour\'s').toEqual([]);
      expect(impaired, 'polls showing the feed impaired').toEqual([]);
      expect(usualOnly, 'polls showing every counter on its usual').toEqual(share < 0.9 ? taken : []);
      // what each counter says of the hour that fell: not that its counts are still coming (the seventh review, 5)
      expect([...said], 'the words of every counter on its usual').toEqual(share < 0.9 && taken.length ? [FELL] : []);
      expect(counted.length, 'polls showing counts after the sums come back').toBeGreaterThan(0);
    }, 120_000);
  }

  for (const share of [0.08, 0.3]) {
    it(`pedestrian counters, every sum of the table at ${share * 100}% for 100 minutes from 4 pm, past the turn of the hour shown at 4:36: the hour from 2 pm, shown whole before it fell, is never judged on its look again, whole (the seventh review, 2); the hours after it, first read while the cut lasts, are held to its test, and none is shown as counts or judged (the seventh review, 4)`, async () => {
      const F2 = T + 6 * H, cut = { from: T + 8 * H, to: T + 8 * H + 100 * MIN, share }, w = pedWorld({ cut: [cut] }), named: string[] = [], down: string[] = [], short: string[] = [], said: string[] = [];
      let failed = 0, after = 0;
      await drive('ped', w, schedule(T, T + 14 * H, EVERY.ped, {}), [], (p) => {
        readsBack(p); if (p.threw) failed++;
        // the feed's standing, as stored: none down for the hour that fell, or since it
        const f = (p.stored as Kept).feed, r = f?.reason as any;
        if (f && f.state !== 'counted' && ((f.since ?? Infinity) <= F2 || r?.at === F2)) named.push(`${iso(p.at)} ${f.state} since ${iso(f.since!)}`);
        if (shownFeed(p.list) !== 'counted' && p.list.length) down.push(`${iso(p.at)} ${shownFeed(p.list)}`);
        for (const e of p.list) {
          const n = (e.props.quality as any)?.walk?.[0], all = w.final(e.t - H).get(e.id.split(':')[1]);
          if (e.basis === 'observed' && n != null && all != null && all >= 20 && n < all / 2) { short.push(iso(p.at)); break; }
        }
        if (p.at >= cut.to + H && p.list.some((e) => e.basis === 'observed')) after++;
        // the hour that fell says so; the hours after it, first read while the cut lasts, that their counts are too few to show
        // after it (the eighth review, 5)
        const why = new Set(p.list.filter((e) => e.basis !== 'observed').map((e) => String((e.props.quality as any)?.why)));
        if (p.list.length && !p.list.some((e) => e.basis === 'observed')) said.push(`${p.list[0].t - H === F2 ? 'fell' : 'after'}: ${[...why].join(' | ')}`);
      }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
      expect(failed, 'failed polls').toBe(2);
      expect([...new Set(said)], 'the words of every counter on its usual').toEqual([`fell: ${FELL}`, `after: ${AFTER}`]);
      expect(named.slice(0, 3), `${named.length} polls with the feed down for the hour that fell`).toEqual([]);
      expect(down.slice(0, 3), `${down.length} polls with the feed shown down`).toEqual([]);
      expect(short.slice(0, 3), `${short.length} polls showing counts under half the hour's`).toEqual([]);
      expect(after, 'polls with counts an hour after the sums come back').toBeGreaterThan(0);
    }, 120_000);
  }

  it('pedestrian counters, every sum of the table at 8% from 4 pm for good, most counters failing just after the hour shown fell: the hours after it are held to its test for two hours only, and the feed is impaired from the first hour after them (the seventh review, 4: the bound), dated from the first hour held that failed (the eighth review, 3)', async () => {
    const F2 = T + 6 * H, cut = { from: T + 8 * H, to: T + 2 * DAY, share: 0.08 }, w = pedWorld({ cut: [cut] }), named: string[] = [], notImpaired: string[] = [], short: string[] = [];
    let failed = 0, first: number | undefined;
    await drive('ped', w, schedule(T, T + 14 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p); if (p.threw) failed++;
      const f = (p.stored as Kept).feed, r = f?.reason as any;
      // never down for the hour that fell, nor judged on the two hours held after it; down, dated from the first of them, 3 pm
      if (f && f.state !== 'counted' && (f.since !== F2 + H || (r?.at != null && r.at < F2 + 3 * H))) named.push(`${iso(p.at)} ${f.state} since ${iso(f.since!)}`);
      if (shownFeed(p.list) === 'impaired') first ??= p.at;
      // the hour from 5 pm is first read about 6:36, and judged then
      else if (p.at >= T + 11 * H) notImpaired.push(`${iso(p.at)} ${shownFeed(p.list)}`);
      for (const e of p.list) {
        const n = (e.props.quality as any)?.walk?.[0], all = w.final(e.t - H).get(e.id.split(':')[1]);
        if (e.basis === 'observed' && n != null && all != null && all >= 20 && n < all / 2) { short.push(iso(p.at)); break; }
      }
    }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
    expect(failed, 'failed polls').toBe(2);
    expect(named.slice(0, 3), `${named.length} polls with the feed down for the hour that fell or the two after it, or not dated from 3 pm`).toEqual([]);
    expect(first != null && first >= F2 + 4 * H, `the feed first shown impaired at ${first == null ? 'no poll' : iso(first)}`).toBe(true);
    expect(notImpaired.slice(0, 3), `${notImpaired.length} polls from 7 pm with the feed not shown impaired`).toEqual([]);
    expect(short.slice(0, 3), `${short.length} polls showing counts under half the hour's`).toEqual([]);
  }, 120_000);

  // the hour that fell, read again whole at each poll while the hours after it are held, taken again where it holds fewer:
  // the hours held after it, and the first of them that failed, are kept (the tenth review). At 6:40 pm the look again comes
  // first in the poll that ends the hold, so the store after it holds the hour from 5 pm, and the second take shows only in
  // the date
  for (const [say, from, again] of [['5:50 pm, the hour from 4 pm shown', T + 9 * H + 50 * MIN, [T + 9 * H + 50 * MIN]], ['6:36 pm, as the hold ends', T + 10 * H + 36 * MIN, []]] as [string, number, number[]][]) {
    it(`pedestrian counters, every sum of the table at 8% from 4 pm for good, and the hour from 2 pm, fallen, read with one person fewer from ${say}: taken again, it keeps the hours held after it, and the feed is impaired at 6:40 pm, since 3 pm, the first hour held that failed (the tenth review)`, async () => {
      const F2 = T + 6 * H, cut = { from: T + 8 * H, to: T + 2 * DAY, share: 0.08 }, w = pedWorld({ cut: [cut], revise: [{ hour: F2, from, by: 1 }] });
      const taken: string[] = []; let first: Poll | undefined, held: number | undefined;
      await drive('ped', w, schedule(T, T + 12 * H, EVERY.ped, {}), [], (p) => {
        readsBack(p);
        const k = p.stored as Kept;
        if (p.at >= from && k.fell === F2 && k.feed?.at === F2 && k.feed.was?.held != null && held != null && k.feed.was.held < held) taken.push(iso(p.at));
        if (k.feed?.at === F2) held = k.feed.was?.held;
        if (p.feed?.state === 'impaired') first ??= p;
      }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
      expect(taken, 'the hour from 2 pm taken again, seen in the store').toEqual(again.map(iso));
      expect(first && iso(first.at), 'the feed first down').toBe(iso(T + 10 * H + 40 * MIN));
      expect(first?.note, 'the Sources panel').toMatch(/^Impaired since 3 pm: the hour from 5 pm held 8% of the usual count\./);
      expect(first?.feed?.since, 'since').toBe(F2 + H);
    }, 120_000);
  }

  it('pedestrian counters, every sum of the table at 30% for 100 minutes from 4 pm, past the turn, and the hours from 3 pm truly at 8% of the usual for good: the hour from 3 pm held after the one that fell, the feed impaired at the first hour judged after it, dated from 3 pm, the first hour held that failed (the eighth review, 3)', async () => {
    const F3 = T + 7 * H, cut = { from: T + 8 * H, to: T + 8 * H + 100 * MIN, share: 0.3 }, w = pedWorld({ cut: [cut], health: (h) => (h >= F3 ? 0.08 : 1) });
    const dated: string[] = []; let first: Poll | undefined;
    await drive('ped', w, schedule(T, T + 14 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p);
      const f = p.feed; if (!f || f.state === 'counted') return;
      first ??= p;
      if (f.since !== F3) dated.push(`${iso(p.at)} ${f.state} since ${iso(f.since!)}`);
    }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
    expect(first && iso(first.at), 'the feed first down').toBe(iso(T + 9 * H + 40 * MIN));
    expect(first?.note, 'the Sources panel').toMatch(/^Impaired since 3 pm: the hour from 4 pm held 8% of the usual count\./);
    expect(dated.slice(0, 3), `${dated.length} polls with the feed down, not dated from 3 pm`).toEqual([]);
  }, 120_000);

  // the hour from 3 pm read failing and held after the hour from 2 pm fell; the server then away, and a failure after it, true:
  // dated from the hour from 3 pm only over hours read one after another (the ninth review, 1)
  for (const [say, cutTo, down, failFrom, failAt, note] of [
    ['every sum at 8% from 4:00 to 5:40 pm, the server away from 5 pm to 9 am, a failure from 7 am the next day', 100, [60, 17 * 60], T + 23 * H, T + 25 * H, /^Impaired: the hour from 7 am held 8% of the usual count\./],
    ['every sum at 8% from 4:00 to 4:45 pm, the server away from 4:45 to 6:40 pm (the hour from 4 pm never read), a failure from 5 pm', 45, [45, 160], T + 9 * H, T + 10 * H + 40 * MIN, /^Impaired: the hour from 5 pm held 8% of the usual count\./],
  ] as [string, number, [number, number], number, number, RegExp][]) {
    it(`pedestrian counters, ${say}: the hour from 3 pm held failing, then an hour never read, so the failure is dated from its own hour, not from 3 pm (the ninth review, 1)`, async () => {
      const A = T + 8 * H, stop = { from: A + down[0] * MIN, to: A + down[1] * MIN }, cut = { from: A, to: A + cutTo * MIN, share: 0.08 };
      const w = pedWorld({ cut: [cut], health: (h) => (h >= failFrom ? 0.08 : 1) });
      let first: Poll | undefined, held = false;
      await drive('ped', w, schedule(T, failAt + H, EVERY.ped, {}, [stop]), [stop.to], (p) => {
        readsBack(p);
        if ((p.stored as Kept).holdFailed === T + 7 * H) held = true;
        if (p.at >= stop.to && p.feed?.state === 'impaired') first ??= p;
      }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
      expect(held, 'the hour from 3 pm held, failing').toBe(true);
      expect(first && iso(first.at), 'the feed first down').toBe(iso(failAt));
      expect(first?.note, 'the Sources panel').toMatch(note);
      expect(first?.feed?.since, 'since').toBe(failFrom);
    }, 120_000);
  }

  it('pedestrian counters, every sum of the table at 30% from 4 pm for eight minutes, then again from 5:49 to 5:54 pm: each run of failed polls has its ten minutes, the first forgotten at the first look without it, and no look is taken (the eighth review, 4)', async () => {
    const A = T + 8 * H, cuts = [{ from: A, to: A + 8 * MIN, share: 0.3 }, { from: A + 109 * MIN, to: A + 114 * MIN, share: 0.3 }], w = pedWorld({ cut: cuts });
    const threw: string[] = [], usualOnly: string[] = [];
    await drive('ped', w, schedule(T, T + 11 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p); if (p.threw) threw.push(iso(p.at));
      if (p.list.length && !p.list.some((e) => e.basis === 'observed')) usualOnly.push(iso(p.at));
    }, (at) => cuts.some((c) => at >= c.from && at < c.to));
    expect(threw, 'failed polls').toEqual([A, A + 5 * MIN, A + 110 * MIN].map(iso));
    expect(usualOnly, 'polls with every counter on its usual').toEqual([]);
  }, 120_000);

  it('pedestrian counters, the hour from 2 pm, shown from 3:36 pm, losing 4% of what it first held every 12 minutes from 3:50 pm: each look within nine tenths of the one before, the hour is held back once it holds under nine tenths of the most it held, never shown as counts so (the eighth review, 4)', async () => {
    const S = T + 7 * H + 50 * MIN, turn = T + 8 * H + 36 * MIN;
    const cut = Array.from({ length: 4 }, (_, i) => ({ from: S + i * 12 * MIN, to: Math.min(turn, S + (i + 1) * 12 * MIN), share: 1 - 0.04 * (i + 1) }));
    const w = pedWorld({ cut }), share = (at: number) => cut.find((c) => at >= c.from && at < c.to)?.share ?? 1, shown: string[] = [], said = new Set<string>();
    await drive('ped', w, schedule(T, T + 11 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p);
      if (p.at < S || p.at >= turn || p.threw) return;
      if (p.list.some((e) => e.basis === 'observed')) { if (share(p.at) < 0.9) shown.push(`${iso(p.at)} at ${share(p.at)}`); }
      else for (const e of p.list) said.add(String((e.props.quality as any)?.why));
    }, (at) => at >= S && at < turn);
    expect(shown, 'polls showing the hour as counts while it holds under nine tenths of what it first held').toEqual([]);
    expect([...said], 'the words of every counter on its usual').toEqual([FELL]);
  }, 120_000);

  it('count lines, the hour from 1 pm, shown from 3:15 pm, answered from 3:20 pm with the rows of 21 lines of its 40, for good: the look taken at the poll ten minutes on holds the lines it holds and is shown as counts, for a line\'s row is whole or none and the lines are not held to nine tenths (the eighth review, 4)', async () => {
    const C = T + 7 * H + 20 * MIN, w0 = linesWorld(T - 3 * DAY, {}), keep = new Set(w0.ids.slice(0, 21));
    const w = cutting(w0, "datetime = date'", (r) => keep.has(String(r.countlineid)), { from: C, to: T + 2 * DAY });
    const threw: string[] = [], usualOnly: string[] = [];
    let counted = 0;
    await drive('lines', w, schedule(T, T + 11 * H, EVERY.lines, {}), [], (p) => {
      readsBack(p); if (p.threw) threw.push(iso(p.at));
      if (p.at < C) return;
      if (p.list.length && !p.list.some((e) => e.basis === 'observed')) usualOnly.push(iso(p.at));
      counted = Math.max(counted, p.list.filter((e) => e.basis === 'observed').length);
    }, (at) => at >= C && at < C + 15 * MIN);
    expect(threw, 'failed polls').toEqual([iso(T + 7 * H + 30 * MIN)]);
    expect(usualOnly, 'polls with every line on its usual').toEqual([]);
    expect(counted, 'lines shown as counts').toBeGreaterThan(0);
  }, 120_000);

  it('pedestrian counters, every sum of the table at 30% from 4 pm to 7 pm, the server stopped from 4:30 to 5:40 pm and started on its store, so that the hour from 3 pm is never read: the hour from 4 pm, first read at 5:40, is held to the test of the hour from 2 pm that fell, as with no gap before it, and no count under half the hour\'s is shown before the two hours end at 6:36 (the eighth review, 4)', async () => {
    const A = T + 8 * H, F2 = T + 6 * H, cut = { from: A, to: A + 3 * H, share: 0.3 }, w = pedWorld({ cut: [cut] }), stop = { from: A + 30 * MIN, to: A + 100 * MIN };
    const short: string[] = [], counted: string[] = [];
    let failed = 0;
    await drive('ped', w, schedule(T, T + 12 * H, EVERY.ped, {}, [stop]), [stop.to], (p) => {
      readsBack(p); if (p.threw) failed++;
      if (p.at < stop.to || p.at >= F2 + 4 * H + 36 * MIN) return;
      if (p.list.some((e) => e.basis === 'observed')) counted.push(iso(p.at));
      for (const e of p.list) {
        const n = (e.props.quality as any)?.walk?.[0], all = w.final(e.t - H).get(e.id.split(':')[1]);
        if (e.basis === 'observed' && n != null && all != null && all >= 20 && n < all / 2) { short.push(iso(p.at)); break; }
      }
    }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
    expect(failed, 'failed polls').toBe(2);
    expect(short.slice(0, 3), `${short.length} polls from 5:40 to 6:35 pm showing counts under half the hour's`).toEqual([]);
    expect(counted.slice(0, 3), `${counted.length} polls from 5:40 to 6:35 pm showing counts`).toEqual([]);
  }, 120_000);

  it('pedestrian counters, every sum at 30% from 4 pm for 100 minutes, past the turn, and the hours from 4 pm truly at 8% for good: the hour from 3 pm, held short of 40% and not failing, does not date the fall; impaired at 5:40 pm since 4 pm (the ninth review, 2)', async () => {
    const A = T + 8 * H, cut = { from: A, to: A + 100 * MIN, share: 0.3 }, w = pedWorld({ cut: [cut], health: (h) => (h >= T + 8 * H ? 0.08 : 1) });
    let first: Poll | undefined, held = false;
    await drive('ped', w, schedule(T, T + 11 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p);
      if ((p.stored as Kept).hold === T + 7 * H && (p.stored as Kept).holdFailed == null) held = true;
      if (p.feed?.state === 'impaired') first ??= p;
    }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
    expect(first && iso(first.at), 'the feed first down').toBe(iso(T + 9 * H + 40 * MIN));
    expect(first?.note, 'the Sources panel').toMatch(/^Impaired: the hour from 4 pm held 8% of the usual count\./);
    expect(first?.feed?.since, 'since').toBe(T + 8 * H);
    expect(held, 'the hour from 3 pm held, not failing').toBe(true);
  }, 120_000);

  it('count lines, every hour answered with the rows of 12 lines of its 40 from 4:10 pm to 6:40 pm, so that the hour from 1 pm, read again whole at 4:15 once the hour from 2 pm has come, holds fewer: the look again taken at once, the hour from 1 pm fallen, and the hours after it held, every line on its usual saying so, none shown as counts before the two hours end at 6:15 (the ninth review, 2)', async () => {
    const C = T + 8 * H + 10 * MIN, keep = new Set<string>(), w0 = linesWorld(T - 3 * DAY, {});
    for (const id of w0.ids.slice(0, 12)) keep.add(String(id));
    const w = cutting(w0, "datetime = date'", (r) => keep.has(String(r.countlineid)), { from: C, to: T + 10 * H + 40 * MIN });
    const counts: string[] = [], said = new Set<string>();
    let threw = 0;
    await drive('lines', w, schedule(T, T + 10 * H + 30 * MIN, EVERY.lines, {}), [], (p) => {
      readsBack(p); if (p.threw) threw++;
      if (p.at < C || p.at >= T + 10 * H + 15 * MIN) return;
      if (p.list.some((e) => e.basis === 'observed')) counts.push(iso(p.at));
      else for (const e of p.list) said.add(String((e.props.quality as any)?.why));
    });
    expect(threw, 'failed polls').toBe(0);
    expect(counts, 'polls from 4:15 to 6 pm showing counts').toEqual([]);
    expect([...said], 'the words of every line on its usual').toEqual([AFTER]);
  }, 120_000);

  it('count lines, the hour from 1 pm answered with the rows of 3 lines of its 40 from 3:35 pm for good, and the lines truly at 8% of their usual from the hour of 2 pm: the hours from 2 and 3 pm held, the first failing; impaired at 6:15 pm on the hour from 4 pm, since 2 pm (the ninth review, 2); the hour from 1 pm, shown as counts from 3:15 pm, says once fallen that its counts fell after they were first shown (the ninth review, 3)', async () => {
    const C = T + 7 * H + 35 * MIN, X = T + 5 * H, keep = new Set<string>(), w0 = linesWorld(T - 3 * DAY, { health: (h) => (h >= T + 6 * H ? 0.08 : 1) });
    for (const id of w0.ids.slice(0, 3)) keep.add(String(id));
    const w = cutting(w0, "datetime = date'", (r) => Date.parse(r.datetime) !== X || keep.has(String(r.countlineid)), { from: C, to: T + 2 * DAY });
    let first: Poll | undefined, failing = false;
    const counts: string[] = [], said = new Set<string>();
    await drive('lines', w, schedule(T, T + 11 * H, EVERY.lines, {}), [], (p) => {
      readsBack(p);
      if ((p.stored as Kept).holdFailed === T + 6 * H) failing = true;
      if (p.feed?.state === 'impaired') first ??= p;
      if (p.threw) return;
      if (p.feed?.at === X && p.list.some((e) => e.basis === 'observed')) counts.push(iso(p.at));
      if (p.at === T + 8 * H) for (const e of p.list) said.add(`${e.basis}: ${(e.props.quality as any)?.why}`);
    }, (at) => at >= C && at < C + 15 * MIN);
    expect(counts, 'polls showing the hour from 1 pm as counts').toEqual([T + 7 * H + 15 * MIN, T + 7 * H + 30 * MIN].map(iso));
    expect([...said], 'the words of every line at 4 pm, the hour from 1 pm fallen').toEqual([`estimated: ${FELL}`]);
    expect(first && iso(first.at), 'the feed first down').toBe(iso(T + 10 * H + 15 * MIN));
    expect(first?.note, 'the Sources panel').toMatch(/^Impaired since 2 pm: the hour from 4 pm held \d+% of the usual count\./);
    expect(first?.feed?.since, 'since').toBe(T + 6 * H);
    expect(failing, 'the hour from 2 pm held, failing').toBe(true);
  }, 120_000);

  it('count lines, the hour from 1 pm answered with the rows of its 4 smallest lines of 40, so that it is shown from 3:15 pm with every line on its usual, its counts so far too few, then with the rows of 3 from 3:35 pm for good: the hour falls at 4 pm, never shown as counts, and says its counts are too few to show, not that they fell after they were first shown (the ninth review, 3)', async () => {
    const C = T + 7 * H + 35 * MIN, X = T + 5 * H, w0 = linesWorld(T - 3 * DAY, {});
    const small = w0.rows(X).sort((a, b) => a.classcounts_pedestrian + a.classcounts_cyclist - b.classcounts_pedestrian - b.classcounts_cyclist).map((r) => String(r.countlineid));
    const four = new Set(small.slice(0, 4)), three = new Set(small.slice(0, 3));
    const only = (ids: Set<string>) => (r: any) => Date.parse(r.datetime) !== X || ids.has(String(r.countlineid));
    const w = cutting(cutting(w0, "datetime = date'", only(four), { from: T, to: T + 2 * DAY }), "datetime = date'", only(three), { from: C, to: T + 2 * DAY });
    const said: string[] = [], counts: string[] = [];
    let fallen = false;
    await drive('lines', w, schedule(T, T + 9 * H, EVERY.lines, {}), [], (p) => {
      readsBack(p);
      if ((p.stored as Kept).fell === X) fallen = true;
      if (p.threw || p.feed?.at !== X) return;
      if (p.list.some((e) => e.basis === 'observed')) counts.push(iso(p.at));
      for (const e of p.list) if (e.basis !== 'observed') said.push(`${iso(p.at)} ${(e.props.quality as any)?.why}`);
    }, (at) => at >= C && at < C + 15 * MIN);
    expect(counts, 'polls showing the hour from 1 pm as counts').toEqual([]);
    expect(new Set(said.map((x) => x.slice(17))), 'the words of every line on its usual while the hour from 1 pm is shown').toEqual(new Set([COMING]));
    expect(fallen, 'the hour from 1 pm fallen').toBe(true);
  }, 120_000);

  it('pedestrian counters, 88 of the 99 sending nothing from 2 pm for good (their minutes, for all the server knows, still to land), the 11 still counting 2% of the usual of the hour from 2 pm, so that it is shown from 3:40 pm with every counter on its usual, its counts so far too few, then every sum at 30% from 4:00 to 4:20 pm: the hour falls, never shown as counts, and says its counts are too few to show, not that they fell after they were first shown (the ninth review, 3)', async () => {
    const A = T + 8 * H, F2 = T + 6 * H, cut = { from: A, to: A + 20 * MIN, share: 0.3 }, base = pedWorld({}).hour(F2);
    // the 11 smallest counters with a minute in each minute of the hour, so that each has the hour's last minute
    const some = new Set([...base].filter(([, n]) => n >= 60).sort((a, b) => a[1] - b[1]).slice(0, 11).map(([id]) => id));
    const w = pedWorld({ cut: [cut], nobody: (id, h) => h >= F2 && !some.has(id) });
    const counts: string[] = [], said = new Set<string>();
    let fallen = false;
    await drive('ped', w, schedule(T, T + 9 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p);
      if ((p.stored as Kept).fell === F2) fallen = true;
      if (p.at < T + 7 * H + 40 * MIN || p.at >= T + 8 * H + 36 * MIN || p.threw) return;
      if (p.list.some((e) => e.basis === 'observed')) counts.push(iso(p.at));
      for (const e of p.list) if (e.basis !== 'observed') said.add(String((e.props.quality as any)?.why));
    }, (at) => at >= cut.from && at < cut.from + 10 * MIN);
    expect([...said], 'the words of every counter on its usual, 3:40 to 4:35 pm').toEqual([COMING]);
    expect(counts, 'polls from 3:40 to 4:35 pm showing counts').toEqual([]);
    expect(fallen, 'the hour from 2 pm fallen').toBe(true);
  }, 120_000);

  // one person taken off the hour shown, a revision: its look taken and shown as counts (at 4:10), or, taken off in the ten
  // minutes before the hour shown turns at 4:36, found by the look again at the hour once the next has come; then a real
  // failure, or a true quiet hour
  for (const [say, health, failure] of [
    ['a true failure from the hour of 3 pm, 8% of the usual for good', (h: number) => (h >= T + 7 * H ? 0.08 : 1), true],
    ['the hour from 3 pm truly quiet, 30% of the usual', (h: number) => (h === T + 7 * H ? 0.3 : 1), false],
  ] as [string, (h: number) => number, boolean][]) {
    for (const from of [0, 31]) {
      it(`pedestrian counters, one person taken off the hour from 2 pm at 4:${String(from).padStart(2, '0')} pm for good, then ${say}: the hour that fell passing its test, the hours after it are judged as with no fall before them (the eighth review, 2)`, async () => {
        const F2 = T + 6 * H, R = T + 8 * H + from * MIN, failing = (at: number) => at >= R && at < R + 10 * MIN && at < T + 8 * H + 36 * MIN;
        const run = async (revise: boolean) => {
          const w = pedWorld({ health, ...(revise ? { revise: [{ hour: F2, from: R, by: 1 }] } : {}) }), out: string[] = [];
          let failed = 0;
          await drive('ped', w, schedule(T, T + 13 * H, EVERY.ped, {}), [], (p) => {
            readsBack(p); if (p.threw) failed++;
            const f = p.feed, why = new Set(p.list.filter((e) => e.basis !== 'observed').map((e) => String((e.props.quality as any)?.why)));
            if (p.at >= R) out.push(`${iso(p.at)} ${p.list.some((e) => e.basis === 'observed') ? 'counts' : 'usual'}; the feed ${f?.state}${f?.since != null ? ` since ${iso(f.since)}` : ''}; ${[...why].sort().join(' | ')}`);
          }, (at) => revise && failing(at));
          return { out, failed };
        };
        const plain = await run(false), revised = await run(true), after = (x: string) => x.slice(0, 16) >= iso(R + 10 * MIN);
        // the polls of the ten minutes fail, the list as it was (at 4:35 alone where the look again at 4:40 finds it)
        expect(revised.failed).toBe(from ? 1 : 2);
        expect(revised.out.filter(after)).toEqual(plain.out.filter(after));
        // as with no fall before it: the feed impaired from the first poll that reads the hour from 3 pm, or that hour's counts shown
        const turned = (x: string) => x.slice(0, 16) >= iso(T + 8 * H + 40 * MIN) && x.slice(0, 16) < iso(T + 9 * H + 35 * MIN);
        for (const x of revised.out.filter(turned)) expect(x).toMatch(failure ? / the feed impaired since 2026-11-16T04:00/ : /^\S+ counts; the feed counted/);
      }, 120_000);
    }
  }

  /** `world`, its answers to requests matching `match` cut to the rows of `keep`, while `cut` lasts. */
  const cutting = (world: any, match: string, keep: (r: any) => boolean, cut: { from: number; to: number }) => ({
    ...world, json: (now: number) => async (u: string) => {
      const r = await world.json(now)(u);
      return now >= cut.from && now < cut.to && decodeURIComponent(u).includes(match) && Array.isArray(r) ? r.filter(keep) : r;
    },
  });
  it('count lines and Casey\'s channels, the hour shown answered with fewer rows than before for half an hour: the first poll fails, the list as it was; the look that has stood ten minutes is the portal\'s answer until the rows come back, the lines\' third short of the usual and so every line on its usual, Casey\'s counters shown as they are (finding 1, in the sixth review\'s both-ways form)', async () => {
    const third = (id: string) => [...id].reduce((a, c) => a + c.charCodeAt(0), 0) % 3 === 0;
    // the count lines' hour from 2 pm is all in at 4:15; Casey's from 1 pm by 3:30, and the next begins at 4
    for (const [kind, w, cut, taken] of [
      ['lines', cutting(linesWorld(T - 3 * DAY, {}), "datetime = date'", (r) => third(r.countlineid), { from: T + 8 * H + 20 * MIN, to: T + 8 * H + 50 * MIN }), { from: T + 8 * H + 20 * MIN, to: T + 8 * H + 50 * MIN }, [T + 8 * H + 45 * MIN]],
      ['casey', cutting(caseyWorld(T - 3 * DAY, {}), 'date >=', (r) => third(r.dev_netid), { from: T + 7 * H + 30 * MIN, to: T + 8 * H }), { from: T + 7 * H + 30 * MIN, to: T + 8 * H }, [T + 7 * H + 45 * MIN]],
    ] as [Kind, any, { from: number; to: number }, number[]][]) {
      const counts = showsCounts(kind, w), usualOnly: string[] = []; let failed = 0;
      await drive(kind, w, schedule(T, T + 12 * H, EVERY[kind], {}), [], (p) => {
        readsBack(p); counts.check(p); if (p.threw) failed++;
        if (p.list.length && !p.list.some((e) => e.basis === 'observed')) usualOnly.push(iso(p.at));
        expect(shownFeed(p.list) ?? 'counted', `${kind} at ${iso(p.at)}`).toBe('counted');
      }, (at) => at >= cut.from && at < cut.to);
      expect(counts.wrong.map((x) => x.slice(0, 16)), `${kind}: counts held but not shown`).toEqual(taken.map(iso));
      expect(failed, kind).toBe(1);
      // Casey's counters are not judged as a share of the usual (melbourne-counts.ts, judgeCasey)
      expect(usualOnly, `${kind}: polls with every counter on its usual`).toEqual(kind === 'lines' ? taken.map(iso) : []);
    }
  }, 120_000);

  it('count lines, every row of an hour answered twice for its first quarter-hour of looks, once after: no poll fails, the counts shown (finding 1, as the review\'s odd-rows G1b drives it)', async () => {
    // a look that holds a line's row twice holds that line once: the look after it, each row once, holds as many lines
    const w0 = linesWorld(T - 3 * DAY, {});
    const w = { ...w0, json: (now: number) => async (u: string) => {
      const r = await w0.json(now)(u), m = /datetime = date'([^']+)'/.exec(decodeURIComponent(u));
      return m && Array.isArray(r) && now < Date.parse(m[1]) + H + 90 * MIN ? [...r, ...r] : r;
    } };
    const counts = showsCounts('lines', w);
    await drive('lines', w, schedule(T, T + 12 * H, EVERY.lines, {}), [], (p) => {
      readsBack(p); counts.check(p);
      expect(shownFeed(p.list) ?? 'counted', `at ${iso(p.at)}`).toBe('counted');
    });
    expect(counts.wrong, 'counts held but not shown').toEqual([]);
  }, 120_000);

  /** The request each adapter asks its newest count by. */
  const NEWEST: Record<Kind, string> = { lines: 'order_by=datetime', ped: 'max(sensing_datetime)', casey: 'date >=' };
  const empty = (kind: Kind, u: string) => (kind === 'lines' && u.includes('order_by=datetime') ? { results: [] } : []);
  for (const kind of ['lines', 'ped', 'casey'] as const) {
    it(`${kind}: one empty answer to the newest-count request, at each poll of an hour in turn: that poll fails, the list as it was, the feed shown counted (finding 2)`, async () => {
      const base = T + 5 * H;
      for (let blip = base; blip < base + H; blip += EVERY[kind]) {
        const w0: any = kind === 'lines' ? linesWorld(T - 3 * DAY, {}) : kind === 'ped' ? pedWorld({}) : caseyWorld(T - 3 * DAY, {});
        const w = { ...w0, json: (now: number) => async (u: string) => { const d = decodeURIComponent(u); return now === blip && d.includes(NEWEST[kind]) && !d.includes('avg(') ? empty(kind, d) : w0.json(now)(u); } };
        const counts = showsCounts(kind, w); let prev: Entity[] | undefined;
        await drive(kind, w, schedule(base - 2 * H, base + 3 * H, EVERY[kind], {}), [], (p) => {
          readsBack(p); counts.check(p);
          expect(shownFeed(p.list) ?? 'counted', `${kind}, the answer at ${iso(blip)} empty: at ${iso(p.at)}`).toBe('counted');
          if (p.at === blip) { expect(p.threw, iso(blip)).toBeDefined(); expect(p.list).toBe(prev); }
          prev = p.list;
        });
        expect(counts.wrong, `${kind}, the answer at ${iso(blip)} empty`).toEqual([]);
      }
    }, 120_000);
  }

  /** Polls every `step`, and after a poll that fails, again 2, 4, 8 and then 15 minutes later, as the runtime does: those
   *  in `span` fail until it has lasted `EMPTY_FOR` from the first of them. */
  function retrying(from: number, to: number, step: number, span: { from: number; to: number }): number[] {
    const out: number[] = [];
    let first: number | undefined;
    for (let t = from, n = 0; t <= to;) {
      out.push(t);
      if (t >= span.from && t < span.to) first ??= t;
      n = first != null && t < span.to && t < first + EMPTY_FOR ? n + 1 : 0;
      t += n ? Math.min(MIN * 2 ** n, 15 * MIN) : step;
    }
    return out;
  }
  for (const kind of ['ped', 'lines', 'casey'] as const) {
    it(`${kind}: the portal answering every request empty for 45 minutes (the pedestrian table drained, as on 8 December), a restart at its second poll: the polls fail for ten minutes from the restart, then every counter shows its usual and the feed is missing; counted again at the first poll after (finding 2 of the fourth review, 3 of the fifth)`, async () => {
      // 2 pm, a restart in the middle of the ten minutes: when the empty answers began is the last process's, and forgotten
      const d = { from: T + 6 * H + 3 * MIN, to: T + 6 * H + 48 * MIN };
      const w0: any = kind === 'lines' ? linesWorld(T - 3 * DAY, {}) : kind === 'ped' ? pedWorld({ drain: [d] }) : caseyWorld(T - 3 * DAY, {});
      const w = kind === 'ped' ? w0 : { ...w0, json: (now: number) => async (u: string) => (now >= d.from && now < d.to ? empty(kind, decodeURIComponent(u)) : w0.json(now)(u)) };
      for (const [label, times] of [
        ['polled at its interval', schedule(T + 4 * H, T + 9 * H, EVERY[kind], {})],
        ['polled again 2, 4 and 8 minutes after a failure', retrying(T + 4 * H, T + 9 * H, EVERY[kind], d)],
      ] as [string, number[]][]) {
        const seen: { at: number; threw: boolean; feed?: string; observed: number; n: number }[] = [];
        const restart = times.filter((t) => t >= d.from)[1];
        await drive(kind, w, times, [restart], (p) => {
          readsBack(p);
          seen.push({ at: p.at, threw: !!p.threw, feed: shownFeed(p.list), observed: p.list.filter((e) => e.basis === 'observed').length, n: p.list.length });
        });
        const at = (t: number) => seen.filter((s) => s.at >= t)[0], within = seen.filter((s) => s.at >= d.from && s.at < d.to);
        // before ten minutes from the restart are out: each poll fails, and the counts stay on show
        for (const s of within.filter((x) => x.at < restart + EMPTY_FOR)) expect(s, `${kind} (${label}) at ${iso(s.at)}`).toMatchObject({ threw: true, feed: 'counted' });
        // from then until the portal answers again: every counter shows its usual, the feed missing
        const after = within.filter((x) => x.at >= restart + EMPTY_FOR);
        expect(after.length, `${kind} (${label})`).toBeGreaterThan(0);
        for (const s of after) expect(s, `${kind} (${label}) at ${iso(s.at)}`).toMatchObject({ threw: false, feed: 'missing', observed: 0 });
        expect(after[0].n, `${kind} (${label}): the counters keep their places`).toBeGreaterThan(0);
        // the first poll after: counted, counts shown
        expect(at(d.to), `${kind} (${label}) after`).toMatchObject({ threw: false, feed: 'counted' });
        expect(at(d.to).observed, `${kind} (${label}) after`).toBeGreaterThan(0);
      }
    }, 120_000);
  }

  for (const [kind, d] of [['lines', { from: T + 6 * H + 16 * MIN, to: T + 6 * H + 46 * MIN }], ['ped', { from: T + 6 * H + 45 * MIN, to: T + 7 * H + 15 * MIN }]] as [Kind, { from: number; to: number }][]) {
    it(`${kind}: the portal answering empty for half an hour, the hour shown the same before and after: missing after ten minutes, counted at the first poll after (finding 2)`, async () => {
      const w0: any = kind === 'lines' ? linesWorld(T - 3 * DAY, {}) : pedWorld({ drain: [d] });
      const w = kind === 'ped' ? w0 : { ...w0, json: (now: number) => async (u: string) => (now >= d.from && now < d.to ? empty(kind, decodeURIComponent(u)) : w0.json(now)(u)) };
      const seen: Poll[] = [];
      await drive(kind, w, retrying(T + 4 * H, T + 9 * H, EVERY[kind], d), [], (p) => { readsBack(p); seen.push(p); });
      const before = seen.filter((p) => p.at < d.from).pop()!, within = seen.filter((p) => p.at >= d.from && p.at < d.to), after = seen.find((p) => p.at >= d.to)!;
      expect(within.some((p) => shownFeed(p.list) === 'missing' && !p.threw), kind).toBe(true);
      // the hour it judged before it went quiet is the one it looks at first after: a sound look at it steps it up
      expect(after.feed?.at, kind).toBe(before.feed?.at);
      expect(shownFeed(after.list), kind).toBe('counted');
      expect(after.list.filter((e) => e.basis === 'observed').length, kind).toBeGreaterThan(0);
    }, 120_000);
  }

  // the lines alive answered empty, or cut short: an answer that cannot be right where the store holds rows from the days asked
  // over
  const ALIVE = 'group_by=countlineid';
  /** the lines alive answered empty, or cut to its first ten lines */
  const CUTS: [string, (r: any[]) => any[]][] = [['empty', () => []], ['cut to its first ten lines', (r) => r.slice(0, 10)]];
  const SHORT = /^count lines: the list of lines that counted since \d+ (am|pm) on \d+ November (answered empty|leaves out \d+ lines that did)$/;
  it('count lines, the quiet lines counting nobody from 1 to 6 am: the lines alive answered empty, or cut to ten lines, at each poll from 2 to 7 am in turn: that poll fails, the list as it was, the feed shown counted, no line down (findings 3 of the fourth review and 2 of the fifth)', async () => {
    // a line whose usual for the hour is under 10 people counts nobody, and sends no row, from 1 to 6 am: under the rule's
    // 100 people for a silence, and as many lines do on a real night (10 November 2026: 147 rows in the hour from 2 am)
    const table = countsTable(), usual = (id: string, h: number) => (tableUsual(table.get(`com-transport-activity-counts:${id}:walk`), h) ?? 0) + (tableUsual(table.get(`com-transport-activity-counts:${id}:ride`), h) ?? 0);
    const local = (h: number) => ((((h - T) / H + 8) % 24) + 24) % 24, quiet: Moves = { nobody: (id, h) => local(h) >= 1 && local(h) < 6 && usual(id, h) < 10 };
    const night = T + 18 * H;
    for (const [how, cut] of CUTS) {
      for (let blip = night; blip < night + 5 * H; blip += EVERY.lines) {
        const w0 = linesWorld(T - 3 * DAY, quiet);
        const w = { ...w0, json: (now: number) => async (u: string) => { const r = await w0.json(now)(u); return now === blip && decodeURIComponent(u).includes(ALIVE) ? cut(r) : r; } };
        const counters = countersDown(); let threw: string | undefined, prev: Entity[] | undefined, kept = false;
        await drive('lines', w, schedule(blip - 2 * H, blip + 6 * H, EVERY.lines, quiet), [], (p) => {
          readsBack(p); counters.check(p);
          expect(shownFeed(p.list) ?? 'counted', `the lines alive ${how} at ${iso(blip)}: at ${iso(p.at)}`).toBe('counted');
          if (p.at === blip) { threw = p.threw; kept = p.list === prev; }
          prev = p.list;
        }, (at) => at === blip);
        expect(counters.downs, `the lines alive ${how} at ${iso(blip)}`).toEqual([]);
        expect(threw, `the lines alive ${how} at ${iso(blip)}`).toMatch(SHORT);
        expect(kept, `the lines alive ${how} at ${iso(blip)}`).toBe(true);
      }
    }
  }, 600_000);
  it('count lines, the feed falling, the lines alive answered empty, or cut to ten lines, at the first poll that holds the fallen hour: that poll fails, the list as it was, and no line is shown as counted on an hour whose whole look fails (findings 3 of the fourth review and 2 of the fifth)', async () => {
    const fall = T + 10 * H, m: Moves = { part: 0.1, partLag: 20 * MIN, health: (h) => (h >= fall ? 0.05 : 1) }, w0 = linesWorld(T - 3 * DAY, m);
    const times = schedule(T, T + DAY, EVERY.lines, m), blip = times.find((t) => w0.rows(fall, t).length)!;
    for (const [how, cut] of CUTS) {
      const w = { ...w0, json: (now: number) => async (u: string) => { const r = await w0.json(now)(u); return now === blip && decodeURIComponent(u).includes(ALIVE) ? cut(r) : r; } };
      let shown = 0, threw: string | undefined, prev: Entity[] | undefined, kept = false;
      const wrong: string[] = [];
      await drive('lines', w, times, [], (p) => {
        readsBack(p);
        if (p.at === blip) { threw = p.threw; kept = p.list === prev; }
        prev = p.list;
        for (const e of p.list) {
          if (e.basis !== 'observed') continue;
          const X = e.t - H;
          if (linesWhole(w0, X).says === 'fails') wrong.push(`${e.id} at ${iso(p.at)} for ${iso(X)}`);
          shown++;
        }
      }, (at) => at === blip);
      expect(wrong, `the lines alive ${how}: count lines shown as counted on an hour whose whole look fails`).toEqual([]);
      expect(shown).toBeGreaterThan(0);
      expect(threw, `the lines alive ${how} at ${iso(blip)}`).toMatch(SHORT);
      expect(kept, `the lines alive ${how} at ${iso(blip)}`).toBe(true);
    }
  }, 120_000);
  for (const n of [1, 3]) {
    it(`count lines, ${n} of 40 taken out of the API for good at 2 pm (a line retired and its rows purged), the server restarted on its store the next morning: the polls fail for ten minutes, and not again at the restart (when each line was first left out is kept in the store: the seventh review, 1); then each such line is taken as having stopped at its newest row the server holds, and the others keep their counts; the feed counted throughout (the sixth review, C)`, async () => {
      const P = T + 6 * H, w0 = linesWorld(T - 3 * DAY, {}), gone = new Set(w0.ids.slice(5, 5 + n)), last = new Map<string, number>();
      for (const id of gone) for (let h = P - DAY; h < P; h += H) if (w0.rows(h, P).some((r) => r.countlineid === id)) last.set(id, h);
      const out = (r: any[]) => r.filter((x: any) => !gone.has(String(x.countlineid)));
      const w = { ...w0, rows: (h: number, at = Infinity) => (at >= P ? out(w0.rows(h, at)) : w0.rows(h, at)), json: (now: number) => async (u: string) => { const r = await w0.json(now)(u); return now >= P && Array.isArray(r) ? out(r) : r; } };
      // every quarter hour for two days, the server restarted at 9 am on the second, then hourly to the ninth day
      const restart = P + 19 * H, times = [...schedule(T, P + 2 * DAY, EVERY.lines, {}), ...schedule(P + 2 * DAY + H, P + 9 * DAY, H, {})];
      const counts = showsCounts('lines', w), counters = countersDown(), failed: string[] = [], said: string[] = [], wrong: string[] = [];
      await drive('lines', w, times, [restart], (p) => {
        readsBack(p); counts.check(p); counters.check(p);
        if (p.threw) failed.push(`${iso(p.at)} ${p.threw}`);
        if ((shownFeed(p.list) ?? 'counted') !== 'counted') wrong.push(`${iso(p.at)}: the feed shown ${shownFeed(p.list)}`);
        for (const e of p.list) {
          const id = e.id.split(':')[1], why = String((e.props.quality as any)?.why ?? '');
          // "No count for this hour." while it is not yet due to be called missing
          if (!gone.has(id) || !/^(Missing|Impaired)/.test(why)) continue;
          if (/at least/.test(why) || !why.includes(`since ${when(last.get(id)! + H, p.at)}`)) wrong.push(`${iso(p.at)} ${e.label}: ${why}`);
          said.push(id);
        }
      }, (at) => at >= P && at < P + 10 * MIN);
      expect(wrong.length ? [wrong[0], wrong[Math.floor(wrong.length / 2)], wrong[wrong.length - 1]] : [], `${wrong.length} wrong`).toEqual([]);
      // the first poll after 2 pm: the lines left out for under ten minutes
      expect(failed.map((f) => f.slice(0, 16)), failed.join('\n')).toEqual([iso(P)]);
      expect(failed.every((f) => / count lines: the list of lines that counted since .* leaves out \d lines? that did/.test(f)), failed.join('\n')).toBe(true);
      expect(counts.wrong, 'counts held but not shown').toEqual([]);
      expect(counters.downs.filter((d) => !gone.has(d.replace(/^shown com-transport-activity-counts:/, '').split(' ')[0])), 'lines down that were not taken out').toEqual([]);
      expect(new Set(said).size, 'the lines taken out, shown down with their since').toBe(n);
    }, 600_000);
  }

  it('pedestrian counters, a fifth of them silent from 2 pm for a day: each says one since, from 2 pm, and names the people that span usually sees only while the table holds it whole (finding 4)', async () => {
    const dead = T + 6 * H, fifth = new Set(pedWorld({}).ids.filter((_, i) => i % 5 === 0)), m: Moves = { nobody: (id, h) => fifth.has(id) && h >= dead };
    const pw = pedWorld(m), table = countsTable(), wrong: string[] = [];
    let named = 0, after = 0;
    await drive('ped', pw, schedule(T, dead + 26 * H, EVERY.ped, m), [], (p) => {
      readsBack(p);
      const counters = (p.stored as Kept).counters;
      for (const [id, c] of Object.entries(counters)) {
        const st = c.st, r = st?.reason as any; if (!st || st.state === 'counted' || !fifth.has(id)) continue;
        if (st.since !== dead || r.since !== dead) wrong.push(`${iso(p.at)} ${id}: since ${iso(st.since!)}, its reason since ${iso(r.since)}`);
      }
      for (const e of p.list) {
        const why = String((e.props.quality as any)?.why ?? ''), id = e.id.split(':')[1], st = counters[id]?.st;
        if (/^(Missing|Impaired) since [^:]*: .* since /.test(why)) wrong.push(`${iso(p.at)} ${e.label}: ${why}`);
        const span = /a span that usually sees about ([\d,]+) people/.exec(why);
        if (!span || !st?.at) { if (fifth.has(id) && p.at > dead + 17 * H) after++; continue; }
        let usual = 0; for (let h = dead; h <= st.at; h += H) usual += tableUsual(table.get(`com-pedestrian-hourly:${id}`), h) ?? 0;
        if (Math.abs(+span[1].replace(/,/g, '') - usual) > 1) wrong.push(`${iso(p.at)} ${e.label}: "${why}", of ${Math.round(usual)}`);
        named++;
      }
    });
    expect(wrong.slice(0, 3), `${wrong.length} wrong`).toEqual([]);
    expect(named).toBeGreaterThan(0);
    expect(after).toBeGreaterThan(0);
  }, 120_000);

  for (const [label, moves] of PED_MOVES) {
    it(`pedestrian counters, the portal ${label}, the feed falling: never shown as counted on an hour whose whole look fails; an hour still coming in says so`, async () => {
      const m: Moves = { ...moves, health: (h) => (h >= T + 10 * H ? 0.05 : 1) }, pw = pedWorld(m), coming: string[] = [];
      await drive('ped', pw, schedule(from, T + DAY, EVERY.ped, m), [], (p) => {
        readsBack(p);
        const X = p.feed?.at; if (X == null) return;
        if (p.list.some((e) => e.basis === 'observed')) expect(pedWhole(pw, X).says === 'fails', `pedestrian counters shown as counted at ${iso(p.at)} for ${iso(X)}, whose whole look fails`).toBe(false);
        if (p.list.some((e) => String(e.props.status).endsWith(COMING))) coming.push(iso(p.at));
      });
      // most counters an hour behind: the first looks at a sound hour hold too little to show, and say why
      if (moves.part! < 0.5) expect(coming.length).toBeGreaterThan(0);
    }, 120_000);
  }
});

/**
 * A newest reading older than one already read. Rows only come in, so it is the portal failing: on 9 December at 3:14 am the
 * count lines' API, its dataset being rebuilt, named the hour from 5 pm on 21 July its newest, and the feed was taken as silent
 * since 6 pm on 21 July. It is a failed poll, as an empty answer is, and the feed is never dated from it (the log's review).
 */
describe.runIf(MEL)('a newest reading older than one already read', () => {
  const JULY = Date.parse('2026-07-21T07:00:00Z'), noJuly = (p: Poll) => [p.note ?? '', ...p.list.map((e) => `${e.props.status ?? ''} ${(e.props.quality as any)?.why ?? ''} ${(e.props.quality as any)?.feed?.why ?? ''}`)].filter((s) => / July/.test(s));
  /** `w`, answering at the polls `at` as it stood `back` earlier (the pedestrian table and Casey's portal), or with its newest
   *  hour named as the hour from 5 pm on 21 July (the count lines) */
  const older = (kind: Kind, w: any, at: (t: number) => boolean, back: number) => ({ ...w, json: (now: number) => async (url: string) => {
    if (!at(now)) return w.json(now)(url);
    if (kind === 'lines' && decodeURIComponent(url).includes('order_by=datetime')) return { results: [{ datetime: new Date(JULY).toISOString() }] };
    return w.json(kind === 'lines' ? now : now - back)(url);
  } });
  const words = (kind: Kind, was: number, is: number, now: number) => (kind === 'lines' ? `count lines: the API's newest hour is the hour from ${when(is, now)}, older than the hour from ${when(was - H, now)} read before`
    : kind === 'casey' ? `Casey's counters: the portal's newest hour is the hour from ${when(is, now)}, older than the hour from ${when(was - H, now)} read before`
    : `pedestrian counts: the table's newest minute is ${when(is, now)}, older than the ${when(was, now)} read before`);

  for (const [kind, back, label] of [['lines', 0, 'the count lines, the API naming the hour from 5 pm on 21 July its newest'], ['ped', 3 * H, 'the pedestrian counters, the table answering as it stood three hours before'], ['casey', 6 * H, "Casey's counters, the portal answering as it stood six hours before"]] as [Kind, number, string][]) {
    it(`${label}, once: the poll fails and says so, the list a visitor has stays as it was, the newest reading kept, the feed counted throughout`, async () => {
      const w = kind === 'lines' ? linesWorld(T - 3 * DAY, {}) : kind === 'ped' ? pedWorld({}) : caseyWorld(T - 3 * DAY, {});
      const X = T + 6 * H, once = (t: number) => t >= X && t < X + EVERY[kind];
      let newest: number | undefined, failed: string[] = [];
      await drive(kind, older(kind, w, once, back), schedule(T, T + 9 * H, EVERY[kind], {}), [], (p) => {
        readsBack(p);
        const k = p.stored as Kept;
        expect(noJuly(p), `${iso(p.at)}: words naming July`).toEqual([]);
        expect(p.feed?.state, `${iso(p.at)}: the feed`).toBe('counted');
        if (p.threw) {
          failed.push(iso(p.at));
          if (kind === 'lines') expect(p.threw).toBe(words(kind, newest!, JULY, p.at));
          else if (kind === 'ped') expect(p.threw).toMatch(new RegExp(`^pedestrian counts: the table's newest minute is [\\d:]+ [ap]m, older than the ${when(newest!, p.at)} read before$`));
          else expect(p.threw).toMatch(new RegExp(`^Casey's counters: the portal's newest hour is the hour from \\d+ [ap]m, older than the hour from ${when(newest! - H, p.at)} read before$`));
          expect(p.made, 'the list shown, made before').toBeLessThan(p.at);
        }
        if (newest != null) expect(k.newest, `${iso(p.at)}: the newest reading kept`).toBeGreaterThanOrEqual(newest);
        newest = k.newest;
      }, once);
      expect(failed, 'the polls that failed').toEqual([iso(X)]);
    }, 120_000);
  }

  // the newest reading stepped back by the least that is older: an hour for the count lines and Casey's counters, whose newest
  // reading is an hour's end; for the pedestrian table, past the two hours from which its older answer would be its silence
  for (const [kind, label] of [['lines', "the count lines, the API naming the hour before the newest it named at the poll before"], ['casey', "Casey's counters, the portal answering every hour but the newest it gave at the poll before"], ['ped', 'the pedestrian counters, the table answering as it stood 100 minutes before']] as [Kind, string][]) {
    it(`${label}, once: the poll fails and says so, and the newest reading kept stays (the twelfth review, 4)`, async () => {
      const w = kind === 'lines' ? linesWorld(T - 3 * DAY, {}) : kind === 'ped' ? pedWorld({}) : caseyWorld(T - 3 * DAY, {});
      const X = T + 6 * H, once = (t: number) => t >= X && t < X + EVERY[kind];
      // the newest hour the portal gave at the poll before
      let gave = NaN;
      const world = { ...w, json: (now: number) => async (url: string) => {
        const u = decodeURIComponent(url);
        if (kind === 'ped') return w.json(once(now) ? now - 100 * MIN : now)(url);
        if (kind === 'lines' && u.includes('order_by=datetime')) {
          if (once(now)) return { results: [{ datetime: new Date(gave - H).toISOString() }] };
          const r = await w.json(now)(url); gave = Date.parse(r.results[0].datetime); return r;
        }
        if (kind === 'casey' && u.includes('dev_label,val_calibrated')) {
          const r: any[] = await w.json(now)(url);
          if (once(now)) return r.filter((x) => Date.parse(x.date) < gave);
          gave = Math.max(...r.map((x) => Date.parse(x.date))); return r;
        }
        return w.json(now)(url);
      } };
      let newest: number | undefined, failed: string[] = [];
      await drive(kind, world, schedule(T, T + 9 * H, EVERY[kind], {}), [], (p) => {
        readsBack(p);
        const k = p.stored as Kept;
        if (p.threw) {
          failed.push(iso(p.at));
          if (kind === 'ped') expect(p.threw).toMatch(new RegExp(`^pedestrian counts: the table's newest minute is [\\d:]+ [ap]m, older than the ${when(newest!, p.at)} read before$`));
          else expect(p.threw).toBe(words(kind, newest!, newest! - 2 * H, p.at));
        }
        if (newest != null) expect(k.newest, `${iso(p.at)}: the newest reading kept`).toBeGreaterThanOrEqual(newest);
        newest = k.newest;
        expect(p.feed?.state, `${iso(p.at)}: the feed`).toBe('counted');
      }, once);
      expect(failed, 'the polls that failed').toEqual([iso(X)]);
    }, 120_000);
  }

  it('the pedestrian counters, the table answering as it stood forty minutes before, once: read as before, its newest minute within the two hours the table is allowed (an ordinary answer can step back, its counters published in part)', async () => {
    const X = T + 6 * H, once = (t: number) => t >= X && t < X + EVERY.ped, failed: string[] = [];
    await drive('ped', older('ped', pedWorld({}), once, 40 * MIN), schedule(T, T + 9 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p);
      expect(p.feed?.state, `${iso(p.at)}: the feed`).toBe('counted');
      if (p.threw) failed.push(iso(p.at));
    }, once);
    expect(failed, 'the polls that failed').toEqual([]);
  }, 120_000);

  for (const [kind, back, bound, label] of [
    ['lines', 0, SHOWN_FOR - RETRY_AT_MOST, 'the count lines, the API naming the hour from 5 pm on 21 July its newest, for four hours: each poll fails while the lines a visitor has would stand until the next (the newest hour read under 2 hours 42 minutes old)'],
    ['casey', 6 * H, SHOWN_FOR - RETRY_AT_MOST, "Casey's counters, the portal answering as it stood six hours before, for four hours: each poll fails while the counters a visitor has would stand until the next (the newest hour read under 2 hours 42 minutes old)"],
    ['ped', 5 * H, 0, 'the pedestrian counters, the table answering as it stood five hours before, for four hours: the polls fail for ten minutes, as on an empty answer (the counters a visitor has last forty minutes)'],
  ] as [Kind, number, number, string][]) for (const restart of [false, true]) {
    it(`${label}${restart ? ', the server restarted on its store twenty minutes into it' : ''}; then the feed has nothing newer than the newest reading kept, and is dated from it; back, counted again${restart ? ' (the twelfth review, 4)' : ''}`, async () => {
      const w = kind === 'lines' ? linesWorld(T - 3 * DAY, {}) : kind === 'ped' ? pedWorld({}) : caseyWorld(T - 3 * DAY, {});
      const X = T + 6 * H, spell = (t: number) => t >= X && t < X + 4 * H;
      let before: number | undefined, last: Poll | undefined;
      const failed: string[] = [], quiet: string[] = [], wrong: string[] = [];
      await drive(kind, older(kind, w, spell, back), schedule(T, T + 14 * H, EVERY[kind], {}), restart ? [X + 20 * MIN] : [], (p) => {
        readsBack(p);
        expect(noJuly(p), `${iso(p.at)}: words naming July`).toEqual([]);
        const k = p.stored as Kept, since = (p.feed?.reason as any)?.since;
        if (p.at < X) { before = k.newest; return; }
        last = p;
        if (!spell(p.at)) return;
        if (p.threw) failed.push(iso(p.at)); else quiet.push(iso(p.at));
        if (!p.threw && (p.feed?.state !== 'missing' || since !== before)) wrong.push(`${iso(p.at)}: the feed ${p.feed?.state} since ${since != null ? iso(since) : '-'}`);
        if (k.newest !== before) wrong.push(`${iso(p.at)}: the newest reading kept ${k.newest != null ? iso(k.newest) : '-'}`);
      }, spell);
      const polls = schedule(X, X + 4 * H - 1, EVERY[kind], {});
      // the pedestrians' ten minutes are counted in memory (`emptyAnswer`): a process started in the spell counts them afresh
      const again = restart ? polls.find((t) => t >= X + 20 * MIN)! : Infinity;
      const fails = (t: number) => (kind === 'ped' ? t - X < EMPTY_FOR || (t >= again && t - again < EMPTY_FOR) : t - before! < bound);
      expect(failed, 'the polls that failed').toEqual(polls.filter(fails).map(iso));
      expect(quiet.length, 'polls with the feed taken as having nothing newer').toBeGreaterThan(0);
      expect(wrong).toEqual([]);
      expect(last?.feed?.state, 'the feed at the last poll, the portal back for four hours').toBe('counted');
    }, 120_000);
  }

  it('the pedestrian table frozen from 2:30 pm as it stood at 1:11 pm, its newest minute 116 minutes old and so read as before (an answer may step back within two hours): the newest minute kept never goes back, and once the table is two hours behind the feed is missing since the newest minute read before it, 1:48 pm, not since its older one (the twelfth review, 3)', async () => {
    const w = pedWorld({}), F0 = T + 6.5 * H, world = { ...w, json: (now: number) => w.json(now >= F0 ? F0 - 79 * MIN : now) };
    let before: number | undefined, since: number | undefined, kept = 0;
    await drive('ped', world, schedule(T, F0 + 3 * H, EVERY.ped, {}), [], (p) => {
      readsBack(p);
      const k = p.stored as Kept;
      expect(k.newest ?? 0, `${iso(p.at)}: the newest minute kept`).toBeGreaterThanOrEqual(kept);
      kept = k.newest ?? 0;
      if (p.at < F0) { before = k.newest; return; }
      if (!p.threw && p.feed?.state === 'missing') since ??= (p.feed.reason as any)?.since;
    }, (t) => t >= F0);
    expect(when(before!, F0)).toBe('1:48 pm');
    expect(since != null ? when(since, F0) : undefined, 'the feed missing since').toBe('1:48 pm');
  }, 120_000);

  it("the count lines' API as it answered at 2:59, 3:14 and 3:29 am on 9 December (the day's log): the poll at 3:14 fails and says the API named the hour from 5 pm on 21 July, no line nor the Sources panel names July, and the hour from 1 am stays the newest read; at 3:29 its look again, answered with no rows, is not judged, and the hour is not marked as fallen (the twelfth review, 2)", async () => {
    const log = fx('count-lines-log-0314.json').polls as { t: number; newest: string; hours: { from: string; rows: [string, number | null, number | null, number | null][] }[]; alive: [string, string][] }[];
    const at = (now: number) => { let r = log[0]; for (const x of log) if (x.t <= now + 30e3) r = x; return r; };
    const sim = linesWorld(log[0].t - 10 * DAY, {}, 200);
    const world = { asked: [] as string[], buffer: sim.buffer, json: (now: number) => async (url: string) => {
      const u = decodeURIComponent(url), r = at(now);
      if (u.includes('order_by=datetime')) return { results: [{ datetime: r.newest }] };
      if (u.includes('group_by=countlineid')) return r.alive.map(([countlineid, last]) => ({ countlineid, last }));
      const m = /datetime = date'([^']+)'/.exec(u)!, a = Date.parse(m[1]), h = r.hours.find((x) => Date.parse(x.from) === a);
      return (h?.rows ?? []).map(([countlineid, p, c, e]) => ({ countlineid, datetime: new Date(a).toISOString(), classcounts_pedestrian: p, classcounts_cyclist: c, classcounts_escooter: e }));
    } };
    const t314 = log[1].t, polls: { at: string; threw?: string; newest?: string; fell?: string; held?: string }[] = [];
    await drive('lines', world, log.map((x) => x.t), [], (p) => {
      readsBack(p);
      expect(noJuly(p), `${iso(p.at)}: words naming July`).toEqual([]);
      const k = p.stored as Kept, held = p.list.map((e) => (e.props.quality as any)?.why).find((x) => x === AFTER || x === FELL);
      polls.push({ at: iso(p.at), threw: p.threw, newest: k.newest != null ? iso(k.newest) : undefined, ...(k.fell != null ? { fell: iso(k.fell) } : {}), ...(held ? { held } : {}) });
    }, (t) => t === t314);
    const two = iso(Date.parse('2026-12-09T02:00:00+11:00')), three = iso(Date.parse('2026-12-09T03:00:00+11:00'));
    expect(polls).toEqual([
      { at: iso(log[0].t), threw: undefined, newest: two },
      { at: iso(t314), threw: "count lines: the API's newest hour is the hour from 5 pm on 21 July, older than the hour from 1 am read before", newest: two },
      { at: iso(log[2].t), threw: undefined, newest: three },
    ]);
  }, 120_000);
});

describe.runIf(MEL)('a look again answering no rows (the twelfth review, 2)', () => {
  // A counted feed running thin, at 30% of its usual from 8 am (its hours under 40% of the usual), and the hour judged before
  // looked at again, once a newer one has come, answered with no rows for a quarter of an hour: the count lines' hour from 12
  // pm at the polls from 3:15 to 3:29 pm, the pedestrian table's sum over the hour from 1 pm at those from 3:36 to 3:50 pm (its
  // look again at 3:40). The look is not judged: the hour has not fallen, and the counts are shown at every poll after it.
  const thin = (h: number) => (h >= T ? 0.3 : 1), P = T + 6 * H;
  for (const [kind, label] of [['lines', 'the count lines'], ['ped', 'the pedestrian counters']] as [Kind, string][]) {
    it(`${label}, a counted feed at 30% of its usual: the look again with no rows is not judged, and the counts are shown at every poll`, async () => {
      const w = kind === 'lines' ? linesWorld(T - 3 * DAY, { health: thin }) : pedWorld({ health: thin });
      const [hour, from] = kind === 'lines' ? [P - 2 * H, P + 75 * MIN] : [P - H, P + 96 * MIN];
      const world = { ...w, json: (now: number) => async (url: string) => {
        const u = decodeURIComponent(url), m = /datetime = date'([^']+)'/.exec(u) ?? /sensing_datetime >= date'([^']+)' and sensing_datetime < date'([^']+)'/.exec(u);
        const whole = m && (kind === 'lines' || Date.parse(m[2]) - Date.parse(m[1]) === H);
        return whole && Date.parse(m![1]) === hour && now >= from && now < from + 15 * MIN ? [] : w.json(now)(url);
      } };
      const shown: string[] = [], held: string[] = [];
      await drive(kind, world, schedule(T, P + 6 * H, EVERY[kind], {}), [], (p) => {
        readsBack(p);
        if (p.at < P + H) return;
        expect(p.threw, `${iso(p.at)}: a failed poll`).toBeUndefined();
        if (!p.list.some((e) => e.basis === 'observed')) shown.push(iso(p.at));
        const why = p.list.map((e) => (e.props.quality as any)?.why).find((x) => x === AFTER || x === FELL);
        if (why || (p.stored as Kept).fell != null) held.push(`${iso(p.at)}: ${why ?? 'marked as fallen'}`);
        expect(p.feed?.state, `${iso(p.at)}: the feed`).toBe('counted');
      }, () => false);
      expect(shown, 'polls with no count shown').toEqual([]);
      expect(held, 'polls holding the counts back, or with an hour marked as fallen').toEqual([]);
    }, 120_000);

    // the edge of none (the thirteenth review, 2): the same look again answering one row, or one counter, is judged, and is the
    // hour falling, taken at once as its look again is
    it(`${label}, a counted feed at 30% of its usual: the look again holding one ${kind === 'lines' ? 'row' : 'counter'} is judged, and the hour marked as fallen`, async () => {
      const w = kind === 'lines' ? linesWorld(T - 3 * DAY, { health: thin }) : pedWorld({ health: thin });
      const [hour, from] = kind === 'lines' ? [P - 2 * H, P + 75 * MIN] : [P - H, P + 96 * MIN];
      const one = (r: any) => (Array.isArray(r) ? r.slice(0, 1) : Array.isArray(r?.results) ? { ...r, results: r.results.slice(0, 1) } : r);
      const sizes = new Set<number>();
      const world = { ...w, json: (now: number) => async (url: string) => {
        const u = decodeURIComponent(url), m = /datetime = date'([^']+)'/.exec(u) ?? /sensing_datetime >= date'([^']+)' and sensing_datetime < date'([^']+)'/.exec(u);
        const whole = m && (kind === 'lines' || Date.parse(m[2]) - Date.parse(m[1]) === H), r = await w.json(now)(url);
        if (!(whole && Date.parse(m![1]) === hour && now >= from && now < from + 15 * MIN)) return r;
        const o = one(r); sizes.add((Array.isArray(o) ? o : o.results).length);
        return o;
      } };
      const fallen: string[] = [];
      await drive(kind, world, schedule(T, P + 6 * H, EVERY[kind], {}), [], (p) => {
        readsBack(p);
        if (p.at < P + H) return;
        expect(p.threw, `${iso(p.at)}: a failed poll`).toBeUndefined();
        if ((p.stored as Kept).fell === hour) fallen.push(iso(p.at));
      }, () => false);
      expect([...sizes], 'the look again answered').toEqual([1]);
      expect(fallen.length, 'polls with the hour looked at again marked as fallen').toBeGreaterThan(0);
    }, 120_000);
  }
});
