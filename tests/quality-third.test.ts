import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { HERE } from '../server/src/core/adapter.ts';
import { pollLines } from '../server/src/adapters/roads/melbourne-counts.ts';
import { sound, type Kept } from '../server/src/adapters/roads/_quality.ts';
import { fewer, judgeFeed, replay, RULE, staleFeed, standingWords, step, type Standing, type Verdict } from '../shared/movement/quality.ts';
import type { Entity } from '../shared/model.ts';

/** The mending of what the third review of 8 December found in workstream Q (docs/active-travel/handoff-quality.md, "The
 *  third review of 8 December"), one finding at a time. Fixtures marked "from the portal" are cut from the real portals
 *  (tests/fixtures/melbourne/README.md). */
const MEL = HERE.has('melbourne');
const H = 3600e3, MIN = 60e3, DAY = 24 * H;
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));
const text = (f: string) => readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8');
/** The count lines' fixtures from the API keep 7 or 8 of an hour's 186 rows: judged as the feed they stand for (RULE.feedCounters). */
const FEW = { ...RULE, feedCounters: 1 };

/** The City's per-minute pedestrian table, played from `com-pedestrian-silent-56.json` (from the hourly table): each hour's
 *  count spread over its minutes, the newest minute `lag` behind `now` (36 minutes), sixteen hours held. From `stop` the table
 *  makes no progress until `back`, and with `lost` the minutes between are never filled in. Answers the adapter's queries as
 *  the portal does, and counts them. */
function pedestrianTable(o: { stop?: number; back?: number; lost?: boolean; lag?: number; empty?: (now: number) => boolean; present?: (id: string, now: number) => boolean } = {}) {
  const cut = fx('com-pedestrian-silent-56.json') as { from: string; sensors: Record<string, (number | null)[]>; locations: any[] };
  const from = Date.parse(cut.from), M = 60e3, stop = o.stop ?? Infinity, back = o.back ?? Infinity, asked: string[] = [];
  const newest = (now: number) => { const n = Math.floor((now - (o.lag ?? 36) * M) / M) * M; return n >= stop && n < back ? stop : n; };
  const shown = (t: number, now: number) => t < newest(now) && t >= newest(now) - 16 * H && !(o.lost && t >= stop && t < back);
  const json = (now: number) => async (url: string) => {
    const u = decodeURIComponent(url); asked.push(u);
    if (u.includes('sensor-locations')) return cut.locations;
    if (u.includes('monthly-counts-per-hour')) return [];
    if (o.empty?.(now)) return [];
    const sensors = Object.entries(cut.sensors).filter(([id]) => o.present?.(id, now) ?? true);
    if (u.includes('max(sensing_datetime)')) {
      return sensors.flatMap(([id, v]) => {
        for (let i = v.length - 1; i >= 0; i--) {
          const t = from + i * H; if (!v[i]) continue;
          let last = Math.min(t + 59 * M, newest(now) - M); while (last >= t && !shown(last, now)) last -= M;
          if (last >= t) return [{ location_id: id, last: new Date(last).toISOString() }];
        }
        return [];
      });
    }
    const m = /sensing_datetime >= date'([^']+)' and sensing_datetime < date'([^']+)'/.exec(u);
    if (!m) throw new Error(`unexpected ${u}`);
    const a = Date.parse(m[1]), b = Date.parse(m[2]);
    return sensors.flatMap(([id, v]) => {
      let total = 0;
      for (let i = 0; i < v.length; i++) {
        if (!v[i]) continue;
        let minutes = 0; for (let t = from + i * H; t < from + (i + 1) * H; t += M) if (t >= a && t < b && shown(t, now)) minutes++;
        total += (v[i]! * minutes) / 60;
      }
      return total > 0 ? [{ location_id: id, total_of_directions: Math.round(total), direction_1: 0, direction_2: 0 }] : [];
    });
  };
  return { json, asked };
}
/** The pedestrian adapter, fresh, polled at each of `times` on `table` with one store; what the store and the entities said
 *  after each. A poll that fails on an empty answer keeps the list and the words a visitor had, as the runtime does, and
 *  `failed` says so; any other failure throws. */
async function pollPedestrians(table: ReturnType<typeof pedestrianTable>, times: number[], store = new Map<string, unknown>()) {
  vi.resetModules();
  vi.useFakeTimers({ toFake: ['Date'] });
  const ped = ((await import('../server/src/adapters/roads/melbourne-sensors.ts')).default as any[]).find((x) => x.id === 'com-pedestrian-past-hour');
  const seen: { at: number; feed?: Standing; observed: number; shown: number; down: number; note?: string; asked: string[]; failed?: string }[] = [];
  let list: Entity[] = [], note: string | undefined, json: (u: string) => Promise<any> = async () => undefined;
  // one context for the process, as the runtime gives an adapter
  const ctx = { json: (u: string) => json(u), setEntities: (l: Entity[]) => { list = l; }, log: () => {}, note: (x?: string) => { note = x; },
    cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) };
  for (const t of times) {
    vi.setSystemTime(t);
    const n = table.asked.length;
    let failed: string | undefined;
    json = table.json(t);
    try {
      await ped.poll(ctx);
    } catch (e) { failed = (e as Error).message; if (!/answered empty/.test(failed)) throw e; }
    const k = (store.get('quality') ?? { counters: {} }) as Kept;
    seen.push({ at: t, feed: k.feed, observed: list.filter((e) => e.basis === 'observed').length, shown: list.length, note, asked: table.asked.slice(n),
      down: Object.values(k.counters).filter((c) => c.st && c.st.state !== 'counted').length, ...(failed ? { failed } : {}) });
  }
  vi.useRealTimers();
  return seen;
}
const july = (d: number, h: number, m = 40) => Date.parse(`2026-07-${d}T${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:00+10:00`);

/** The count lines' API, answering from the API fixtures: the newest hour `newest`, each hour's rows by `rowsAt`, the lines
 *  alive by `alive`; the archive for the places. */
function linesApi(o: { rowsAt: (t: number) => any[]; newest: number; alive: any[]; store: Map<string, unknown> }) {
  const seen = { set: [] as Entity[][], notes: [] as (string | undefined)[], urls: [] as string[] };
  const ctx = {
    json: async (url: string) => {
      const u = decodeURIComponent(url); seen.urls.push(u);
      if (u.includes('order_by=datetime')) return { results: [{ datetime: new Date(o.newest).toISOString() }] };
      if (u.includes('group_by=countlineid')) return o.alive;
      return o.rowsAt(Date.parse(/datetime = date'([^']+)'/.exec(u)![1]));
    },
    buffer: async () => Buffer.from(text('com-transport-activity-counts-archive.csv')),
    setEntities: (l: Entity[]) => seen.set.push(l), log: () => {}, note: (t?: string) => seen.notes.push(t),
    cacheGet: (k: string) => o.store.get(k), cacheSet: (k: string, v: unknown) => o.store.set(k, JSON.parse(JSON.stringify(v))),
  } as any;
  return { ctx, seen };
}
const good = () => fx('com-transport-activity-counts-before.json') as any[];
const at = (rows: any[], t: number) => rows.map((r) => ({ ...r, datetime: new Date(t).toISOString() }));
const alive = (t: number) => good().map((r) => ({ countlineid: r.countlineid, last: new Date(t - H).toISOString() }));

/** Casey's adapter, fresh, with a store and a portal answering `rows()` for the hours asked for, empty for the usual and the
 *  channels' last Active rows. */
async function caseyAdapter(store: Map<string, unknown>, rows: () => unknown, last: () => unknown = () => []) {
  vi.resetModules();
  vi.useFakeTimers({ toFake: ['Date'] });
  const casey = ((await import('../server/src/adapters/roads/melbourne-counts.ts')).default as any[]).find((x) => x.id === 'casey-pedestrian-hourly');
  const out = { list: [] as Entity[], note: undefined as string | undefined, asked: [] as string[] };
  const ctx = {
    json: async (url: string) => {
      const u = decodeURIComponent(url); out.asked.push(u);
      return JSON.parse(JSON.stringify(u.includes('avg(val_calibrated)') ? [] : u.includes('max(date)') ? last() : rows()));
    },
    setEntities: (l: Entity[]) => { out.list = l; }, log: () => {}, note: (x?: string) => { out.note = x; },
    cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))),
  };
  return { poll: async (t: number) => { vi.setSystemTime(t); await casey.poll(ctx); return out; }, out };
}

describe.runIf(MEL)('III.1. Casey after two days without a poll', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Casey's channels are off Sydney's map
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const night = fx('casey-pedestrian-night.json'), T0 = Date.parse('2026-08-24T01:20:00Z');
  const shift = (d: number) => night.map((r: any) => ({ ...r, date: new Date(Date.parse(r.date) + d).toISOString() }));

  it('polls on, judging its channels, whatever the hour it judged before (casey-pedestrian-night.json, from the portal)', async () => {
    const base = new Map<string, unknown>();
    await (await caseyAdapter(base, () => night)).poll(T0);
    expect((base.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at: Date.parse('2026-08-24T00:00:00Z') });
    for (const gap of [3, 30, 47, 50, 72, 21 * 24]) {
      // the store as it was, read by a process started afresh `gap` hours on; the portal's rows the same pattern, later
      const store = new Map(JSON.parse(JSON.stringify([...base]))) as Map<string, unknown>;
      let d = gap * H;
      const a = await caseyAdapter(store, () => shift(d));
      for (const later of [0, 15 * MIN, DAY]) {
        d = gap * H + later;
        const out = await a.poll(T0 + d);
        const k = store.get('quality') as Kept;
        expect(k.feed, `${gap} h on, then ${later / MIN} min`).toMatchObject({ state: 'counted', at: Date.parse('2026-08-24T00:00:00Z') + d });
        // the channels are judged on the hours asked for: those counting are shown as counts
        expect(out.list.filter((e) => e.basis === 'observed').length, `${gap} h on`).toBeGreaterThan(0);
      }
    }
  });
});

describe('III.2. a later look that holds less than the one before it changes nothing', () => {
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const t = Date.parse('2026-11-16T08:00:00Z');

  it('sets aside a look at the same hour holding fewer rows, and takes one holding as many or more', () => {
    const first = step({ state: 'counted', run: 0, at: t - H }, judgeFeed({ at: t, counted: 900, usual: 1000, n: 20, held: 20 }));
    expect(first.was).toMatchObject({ says: 'qualifies', held: 20 });
    // the hour asked again answers empty: the portal failing, not an hour that held nothing
    const empty = judgeFeed({ at: t, counted: 0, usual: 1000, n: 20, held: 0 });
    expect(fewer(first, empty)).toBe(true);
    expect(step(first, empty)).toBe(first);
    // as many rows, or more: the later look is the fuller, whatever it says
    expect(step(first, judgeFeed({ at: t, counted: 50, usual: 1000, n: 20, held: 20 }))).toMatchObject({ state: 'impaired' });
    expect(step(first, judgeFeed({ at: t, counted: 950, usual: 1000, n: 20, held: 22 }))).toMatchObject({ state: 'counted', was: { held: 22 } });
    // kept and read back
    expect(sound({ feed: first, counters: {} }).feed).toEqual(first);
  });

  it.runIf(MEL)('pedestrian counters: polls stop twenty hours while the table runs on; the hour judged before has left it, is not asked again, and nothing steps down (com-pedestrian-silent-56.json, from the hourly table)', async () => {
    const table = pedestrianTable(), times = [july(10, 16), july(11, 12), july(11, 12, 45), july(11, 13), july(11, 14), july(11, 15)];
    const seen = await pollPedestrians(table, times);
    for (const s of seen) {
      expect(s.feed, new Date(s.at).toISOString()).toMatchObject({ state: 'counted' });
      expect(s.down).toBeLessThanOrEqual(2);
      expect(s.observed).toBeGreaterThan(90);
    }
    // the hour judged at 4:40 pm on the 10th, 3 to 4 pm, is not asked for again at 12:40 pm on the 11th
    expect(seen[1].asked.some((u) => u.includes("sensing_datetime >= date'2026-07-10T05:00:00Z'"))).toBe(false);
  });

  it.runIf(MEL)('count lines: the hour judged before, asked again, answers empty once: the feed stays counted, every line shown (from the API)', async () => {
    const X = t, store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: X - H, was: { says: 'qualifies', from: { state: 'counted', run: 0, at: X - 2 * H } } }, counters: {} }]]);
    let c = linesApi({ rowsAt: (h) => at(good(), h), newest: X, alive: alive(X), store });
    await pollLines(c.ctx, X + H + 20 * MIN, FEW);
    // (two hours on: the fixture's rows, the same each hour, would read as stuck counts by the fifth)
    for (let i = 1; i <= 2; i++) {
      const Y = X + i * H;
      c = linesApi({ rowsAt: (h) => (i === 1 && h === X ? [] : at(good(), h)), newest: Y, alive: alive(Y), store });
      await pollLines(c.ctx, Y + H + 20 * MIN, FEW);
      expect((store.get('quality') as Kept).feed, `X+${i}`).toMatchObject({ state: 'counted', at: Y });
      expect(c.seen.notes[0]).toBeUndefined();
      expect(c.seen.set[0].filter((e) => e.basis === 'observed')).toHaveLength(8);
    }
  });

  it.runIf(MEL)('count lines: a store judged forty days ago does not ask for that hour again (from the API)', async () => {
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: t - 960 * H, was: { says: 'qualifies', from: { state: 'counted', run: 0, at: t - 961 * H } } }, counters: {} }]]);
    const c = linesApi({ rowsAt: (h) => (h === t ? at(good(), t) : []), newest: t, alive: alive(t), store });
    await pollLines(c.ctx, t + H + 12 * MIN, FEW);
    expect(c.seen.urls.filter((u) => u.includes("datetime = date'"))).toHaveLength(1);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at: t });
    expect(c.seen.set[0].filter((e) => e.basis === 'observed')).toHaveLength(8);
  });
});

describe('III.3. a feed that was only late is back only when the counters it had are', () => {
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const t = Date.parse('2026-12-07T08:00:00Z');
  const late: Standing = { state: 'missing', since: t - 216 * H, run: 0, at: t - 217 * H, late: true, reason: { code: 'stale', since: t - 216 * H } };

  it('stays late on an hour of too few counters to tell, and steps up on one too quiet to tell', () => {
    expect(judgeFeed({ at: t, counted: 600, usual: 700, n: 5 })).toEqual({ at: t, says: 'holds', few: true });
    expect(step(late, judgeFeed({ at: t, counted: 600, usual: 700, n: 5 }))).toMatchObject({ state: 'missing', late: true, at: t });
    expect(step(late, judgeFeed({ at: t, counted: 60, usual: 70, n: 50 }))).toMatchObject({ state: 'counted', at: t });
    // a feed not late is left as it was by either
    const down: Standing = { state: 'impaired', since: t - 5 * H, run: 0, at: t - H, reason: { code: 'low', at: t - H, share: 0.05 } };
    expect(step(down, judgeFeed({ at: t, counted: 600, usual: 700, n: 5 }))).toMatchObject({ state: 'impaired', at: t });
  });

  it.runIf(MEL)('count lines: nine days unpublished, back at a twelfth, the first look two lines: never counted, the lines it had asked for (from the API)', async () => {
    const rule = { ...RULE, feedCounters: 3 }, bad = fx('com-transport-activity-counts-hour.json') as any[];
    const ids = good().map((r) => r.countlineid), part = bad.filter((r) => r.countlineid === '45038' || r.countlineid === '45039');
    // the API answers the lines alive over the span asked: each sent its last row nine days ago
    const aliveOver = (u: string) => { const a = Date.parse(/datetime >= date'([^']+)'/.exec(u)![1]); return a <= t - 217 * H ? ids.map((id) => ({ countlineid: id, last: new Date(t - 217 * H).toISOString() })) : []; };
    for (const answers of ['by span', 'empty'] as const) {
      const store = new Map<string, unknown>([['quality', { feed: late, counters: {} }]]);
      const a = linesApi({ rowsAt: () => part, newest: t, alive: [], store });
      const asked: string[] = [], json = a.ctx.json;
      a.ctx.json = async (url: string) => { const u = decodeURIComponent(url); if (!u.includes('group_by=countlineid')) return json(url); asked.push(u); return answers === 'by span' ? aliveOver(u) : []; };
      await pollLines(a.ctx, t + H + 12 * MIN, rule);
      expect((store.get('quality') as Kept).feed, answers).toMatchObject({ state: 'missing', late: true });
      expect(a.seen.set[0].filter((e) => e.basis === 'observed'), answers).toHaveLength(0);
      // the lines alive asked for from a day before the newest count
      expect(asked[0]).toContain(`datetime >= date'${new Date(t - 240 * H).toISOString().replace('.000', '')}'`);
      // fifteen minutes on, every line: at a twelfth, impaired
      const b = linesApi({ rowsAt: () => bad, newest: t, alive: [], store });
      const jb = b.ctx.json; b.ctx.json = async (url: string) => (decodeURIComponent(url).includes('group_by=countlineid') ? (answers === 'by span' ? aliveOver(decodeURIComponent(url)) : []) : jb(url));
      await pollLines(b.ctx, t + H + 27 * MIN, rule);
      expect((store.get('quality') as Kept).feed, answers).toMatchObject({ state: 'impaired', reason: { code: 'low' } });
    }
  });

  it.runIf(MEL)('pedestrian counters: the table drained, then filling again a few counters at a time: late until the counters it had are back (com-pedestrian-silent-56.json, from the hourly table)', async () => {
    const ids = Object.keys(fx('com-pedestrian-silent-56.json').sensors).sort((a, b) => +a - +b);
    const refill = july(11, 14, 0), back = (k: number) => refill + k * 10 * MIN;
    const table = pedestrianTable({ empty: (now) => now >= july(11, 13, 0) && now < refill, present: (id, now) => now < july(11, 13, 0) || ids.indexOf(id) < (now >= back(3) ? ids.length : now >= back(2) ? 20 : now >= back(1) ? 5 : 0) });
    const seen = await pollPedestrians(table, [july(11, 12), july(11, 13, 20), july(11, 13, 25), july(11, 13, 30), back(1), back(2), back(3)]);
    expect(seen[0].feed).toMatchObject({ state: 'counted' });
    // drained: failed polls for ten minutes, the list as it was (the fourth review of 8 December, finding 2); then late
    for (const s of [seen[1], seen[2]]) {
      expect(s.failed).toMatch(/answered empty/);
      expect(s.feed).toMatchObject({ state: 'counted' });
      expect(s.observed).toBe(seen[0].observed);
    }
    expect(seen[3].feed).toMatchObject({ state: 'missing', late: true });
    // five counters back: too few to tell; twenty of 99: those not back may still come
    for (const s of [seen[4], seen[5]]) {
      expect(s.feed, new Date(s.at).toISOString()).toMatchObject({ state: 'missing', late: true });
      expect(s.observed).toBe(0);
    }
    expect(seen[6].feed).toMatchObject({ state: 'counted' });
    expect(seen[6].observed).toBeGreaterThan(90);
  });
});

describe('III.4. an hour that holds nothing, later hours coming, is a gap in what was published', () => {
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const t = Date.parse('2026-12-07T08:00:00Z');

  it('makes a counted feed only late, so that its first hour with counts steps it up', () => {
    const none = judgeFeed({ at: t, counted: 0, usual: 1000, n: 50 }) as Verdict;
    expect(none).toMatchObject({ says: 'fails', state: 'missing', reason: { code: 'none' } });
    const s = step({ state: 'counted', run: 0, at: t - H }, none);
    expect(s).toMatchObject({ state: 'missing', late: true, since: t });
    expect(step(s, judgeFeed({ at: t + H, counted: 700, usual: 1000, n: 50 }))).toMatchObject({ state: 'counted' });
    // a feed down for wrong counts keeps its run of three
    const down: Standing = { state: 'impaired', since: t - 5 * H, run: 0, at: t - H, reason: { code: 'low', at: t - H, share: 0.05 } };
    expect(step(down, none).late).toBeUndefined();
  });

  it.runIf(MEL)('pedestrian counters: the table away eighty minutes by day, never two hours behind, its minutes between lost: counted again on the first hour after (com-pedestrian-silent-56.json, from the hourly table)', async () => {
    const times: number[] = []; for (let x = july(11, 11, 40); x <= july(11, 16, 40); x += 5 * MIN) times.push(x);
    for (const lost of [true, false]) {
      const seen = await pollPedestrians(pedestrianTable({ stop: july(11, 12, 0), back: july(11, 13, 20), lost }), times);
      for (const s of seen) {
        // never down for its counts: at most late, on the hour that held nothing
        if (s.feed!.state !== 'counted') expect(s.feed, new Date(s.at).toISOString()).toMatchObject({ state: 'missing', late: true });
        // 1 to 2 pm, whole in the table from 2:36 pm, holds the minutes from 1:20: counted
        if (s.at >= july(11, 14, 40)) expect(s.feed, new Date(s.at).toISOString()).toMatchObject({ state: 'counted' });
      }
      if (!lost) expect(seen.every((s) => s.feed!.state === 'counted')).toBe(true);
    }
  });
});

describe('III.5. the lower findings', () => {
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const t = Date.parse('2026-12-07T08:00:00Z');

  it('a. a feed down since a time not known, or only late, that fails for its counts steps down from that hour, and recovers in those words', () => {
    const low = judgeFeed({ at: t, counted: 50, usual: 1000, n: 50 }), ok = (h: number) => judgeFeed({ at: t + h * H, counted: 900, usual: 1000, n: 50 });
    // a server that has never seen a count, asking a table that answers empty
    const cold = step(undefined, staleFeed(t - H));
    expect(cold.since).toBeUndefined();
    const s = replay([low, ok(1)], cold)!;
    expect(s).toMatchObject({ state: 'impaired', since: t, run: 1, back: t + H });
    expect(standingWords(s, t + 2 * H)).toBe('Impaired from 7 pm; recovering since 8 pm.');
    // only late since a day before: the counts went wrong at this hour, not when it went quiet
    const late = step({ state: 'counted', run: 0, at: t - 26 * H }, staleFeed(t - 23 * H, t - 24 * H));
    expect(step(late, low)).toMatchObject({ state: 'impaired', since: t, reason: { code: 'low', at: t } });
  });

  it.runIf(MEL)('b. count lines: a server started without its store, the API answering empty: missing since the archive\'s newest hour, and its lines dated by it (from the archive)', async () => {
    const now = Date.parse('2026-12-07T10:12:00Z'), store = new Map<string, unknown>();
    const c = linesApi({ rowsAt: () => [], newest: now, alive: [], store });
    const json = c.ctx.json; c.ctx.json = async (url: string) => (decodeURIComponent(url).includes('order_by=datetime') ? { results: [] } : json(url));
    // a failed poll, the API answering empty, until it has done so for ten minutes
    await expect(pollLines(c.ctx, now)).rejects.toThrow(/answered empty/);
    expect(c.seen.set).toHaveLength(0);
    await pollLines(c.ctx, now + 10 * MIN);
    // the archive fixture's newest hour starts at 1 am on 7 December (+11:00)
    const since = Date.parse('2026-12-07T02:00:00+11:00');
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale', since } });
    expect(c.seen.set[0].length).toBeGreaterThan(0);
    expect(c.seen.set[0].every((e) => e.t <= since)).toBe(true);
  });

  it.runIf(MEL)("b, c. Casey: a server started without its store, the portal answering empty: missing since the newest row marked Active; the channels' last rows, answered empty, asked again (from the portal)", async () => {
    const lastActive = fx('casey-pedestrian-last-active.json') as any[], newest = Math.max(...lastActive.map((r) => Date.parse(r.last)));
    let last: unknown = [];
    const store = new Map<string, unknown>(), a = await caseyAdapter(store, () => [], () => last);
    const now = newest + 3 * DAY;
    // a failed poll, the portal answering empty, until it has done so for ten minutes
    await expect(a.poll(now)).rejects.toThrow(/answered empty/);
    expect(a.out.list).toHaveLength(0);
    await a.poll(now + 10 * MIN);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale' } });
    expect((store.get('quality') as Kept).feed!.reason).toEqual({ code: 'stale' });
    // asked again at the next poll, and answered
    last = lastActive; a.out.asked.length = 0;
    await a.poll(now + 15 * MIN);
    expect(a.out.asked.filter((u) => u.includes('max(date)'))).toHaveLength(1);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale', since: newest + H } });
    expect(a.out.list.length).toBeGreaterThan(0);
    expect(a.out.list.every((e) => e.t <= newest + H)).toBe(true);
    // answered once, not asked again that day
    a.out.asked.length = 0;
    await a.poll(now + 30 * MIN);
    expect(a.out.asked.filter((u) => u.includes('max(date)'))).toHaveLength(0);
  });
});

describe('III.6. the words say each thing once', () => {
  const t = Date.parse('2026-12-07T14:05:00Z'), now = t + 90 * MIN, fall = Date.parse('2026-11-18T03:00:00Z'), name = "The City of Melbourne's pedestrian counters";
  it('a feed with nothing new: missing since its newest count, or missing; impaired before, and silent since', () => {
    const late = step({ state: 'counted', run: 0, at: t - 2 * H }, staleFeed(t, t));
    expect(standingWords(late, now)).toBe('Missing since 1:05 am.');
    expect(standingWords(late, now, undefined, name)).toBe(`${name} have been missing since 1:05 am.`);
    const cold = step(undefined, staleFeed(t));
    expect(standingWords(cold, now)).toBe('Missing.');
    expect(standingWords(cold, now, undefined, name)).toBe(`${name} are missing.`);
    const impaired: Standing = { state: 'impaired', since: fall, run: 0, at: t - 2 * H, reason: { code: 'low', at: t - 2 * H, share: 0.08 } };
    const quiet = step(impaired, staleFeed(t, Date.parse('2026-12-07T16:00:00Z')));
    expect(standingWords(quiet, Date.parse('2026-12-07T17:00:00Z'))).toBe('Impaired since 2 pm on 18 November, and silent since 3 am.');
  });
  it('the hour that failed, where it is when the feed stepped down, is said once', () => {
    const low = step({ state: 'counted', run: 0, at: t - H }, judgeFeed({ at: t, counted: 90, usual: 1000, n: 50 }));
    expect(standingWords(low, now)).toBe('Impaired: the hour from 1:05 am held 9% of the usual count.');
    const none = step({ state: 'counted', run: 0, at: t - H }, judgeFeed({ at: t, counted: 0, usual: 1000, n: 50 }));
    expect(standingWords(none, now)).toBe('Missing since 1:05 am.');
    // a later hour that fails says which
    expect(standingWords(step(low, judgeFeed({ at: t + H, counted: 0, usual: 1000, n: 50 })), now + H)).toBe('Missing since 1:05 am: the hour from 2:05 am was empty.');
  });
});
