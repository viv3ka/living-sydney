import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { HERE } from '../server/src/core/adapter.ts';
import { AFTER, COMING, EMPTY_FOR, emptyAnswer, failsBack, FELL, RETRY_AT_MOST, SHOWN_FOR } from '../server/src/adapters/roads/_quality.ts';
import { when } from '../shared/movement/quality.ts';
import type { Entity } from '../shared/model.ts';
import { caseyWorld, DAY, H, MIN, linesWorld, pedWorld, type CaseyWorld } from './portals.ts';

/**
 * The pedestrian adapter as the server runs it (the fifth review of 8 December, docs/active-travel/handoff-quality.md): the
 * runtime's Runner, with its schedule and its retries after a failed poll, and its Store, whose sweep drops what has expired,
 * on a clock moved a minute at a time. What a visitor's map holds is read every minute, so that a failed poll is seen for as
 * long as it lasts: the list it keeps expires, and the runtime asks again 2, 4, 8 and 15 minutes after a failure.
 */
const MEL = HERE.has('melbourne');
const ID = 'com-pedestrian-past-hour';
const iso = (t: number) => new Date(t).toISOString().slice(0, 16);

/**
 * Where each of `ids` is on a map that holds anything: nowhere (`off`), or on its usual with words other than "No count for
 * this hour.", what the table is still loading, or missing (`words`). A counter with nothing in the table is on its usual,
 * named as the usual, with the plain fact for its words, until the rule for missing is met (the seventh review).
 */
function placed(list: Entity[], ids: Iterable<string>, at: number, off: string[], words: string[]) {
  if (!list.length) return;
  const byId = new Map(list.map((e) => [e.id.split(':')[1], e]));
  for (const id of ids) {
    const e = byId.get(id);
    if (!e) { off.push(`${iso(at)} ${id}`); continue; }
    if (e.basis === 'observed') continue;
    const q = e.props.quality as any, status = String(e.props.status);
    if (!status.startsWith('The usual for this hour') || !/^Usual, /.test(String((e.props.readings as any)?.[0]?.name ?? ''))) words.push(`${iso(at)} ${id}: not named as the usual: ${status}`);
    if (q?.feed?.state === 'counted' && !(q.why === 'No count for this hour.' || q.why === COMING || /^Missing: no count since/.test(q.why))) words.push(`${iso(at)} ${id}: ${q.why}`);
  }
}

/** The database as the runtime uses it (core/db.ts): a key's value until its time to live runs out. */
class Db {
  kv = new Map<string, { v: string; exp: number | null }>();
  kvGet(k: string) { const r = this.kv.get(k); return !r || (r.exp != null && r.exp < Date.now()) ? undefined : JSON.parse(r.v); }
  kvSet(k: string, v: unknown, ttl?: number) { this.kv.set(k, { v: JSON.stringify(v ?? null), exp: ttl ? Date.now() + ttl : null }); }
  writeHealth() { /* history is optional */ }
}

interface Minute { at: number; list: Entity[]; state: string; error?: string; note?: string }
type World = { json: (now: number) => (u: string) => Promise<any>; buffer?: (now: number) => (u: string) => Promise<Buffer> };
const LINES_ID = 'com-transport-activity-counts', CASEY_ID = 'casey-pedestrian-hourly';

/**
 * Run the pedestrian adapter (or the count lines', `lines`, or Casey's, `casey`) from `from` to `to` against `world`, a process
 * started afresh on the same database at each of `restarts`, none running through each of `down`; `each` sees the map every
 * minute.
 */
async function serve(world: World, from: number, to: number, each: (m: Minute) => void, o: { down?: [number, number][]; restarts?: number[]; lines?: boolean; casey?: boolean } = {}) {
  const id = o.lines ? LINES_ID : o.casey ? CASEY_ID : ID;
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'], now: from });
  vi.spyOn(Math, 'random').mockReturnValue(0.5);
  vi.spyOn(console, 'warn').mockImplementation(() => {});
  const db = new Db();
  let runner: any, store: any, inflight: Promise<void> | undefined;
  const boot = async () => {
    vi.resetModules();
    const { Runner } = await import('../server/src/core/runtime.ts'), { Store } = await import('../server/src/core/store.ts');
    const mod = o.lines || o.casey ? await import('../server/src/adapters/roads/melbourne-counts.ts') : await import('../server/src/adapters/roads/melbourne-sensors.ts');
    const a = (mod.default as any[]).find((x) => x.id === id);
    store = new Store(); runner = new Runner(a, store, db as any, {});
    runner.ctx.json = async (u: string) => world.json(Date.now())(u);
    if (world.buffer) runner.ctx.buffer = async (u: string) => world.buffer!(Date.now())(u);
    runner.ctx.log = () => {};
    const tick = runner.tick.bind(runner); runner.tick = () => (inflight = tick());
    runner.start(0);
  };
  await boot();
  let wasDown = false;
  for (let t = from; t <= to; t += MIN) {
    const down = (o.down ?? []).some(([a, b]) => t >= a && t < b);
    if (down && !wasDown) runner.stop();
    if (down) { vi.setSystemTime(t); wasDown = true; continue; }
    if (wasDown) { wasDown = false; vi.setSystemTime(t); await boot(); }
    else if (o.restarts?.includes(t)) {
      // the process ends just before `t`, and a new one starts on the same database at it
      await vi.advanceTimersByTimeAsync(t - 1 - Date.now());
      while (inflight) { const p = inflight; await p; if (inflight === p) inflight = undefined; }
      runner.stop(); vi.setSystemTime(t); await boot();
    }
    await vi.advanceTimersByTimeAsync(t - Date.now());
    while (inflight) { const p = inflight; await p; if (inflight === p) inflight = undefined; }
    store.sweep(t); runner.checkStale(t);
    const h = runner.health;
    each({ at: t, list: [...store.entities.values()].filter((e: Entity) => e.source === id), state: h.state, error: h.error, note: h.note });
  }
  runner.stop();
  vi.useRealTimers(); vi.restoreAllMocks();
}

/** A Monday, 8 am in Melbourne (AEDT), and 2 pm. */
const T = Date.parse('2026-11-16T08:00:00+11:00'), F = T + 6 * H;

describe.runIf(MEL)('the pedestrian adapter as the server runs it', () => {
  afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });

  // The night of 8 December, as the day's log saw the table (.geo/quality-log): it emptied from 1:58 to 2:43 am and came back
  // holding only the minutes since 1:10 am, and thirteen sound counters had nothing in it until their first minute of the day.
  // Played on Tuesday 17 November: those thirteen count nobody from 1 am until the hour of that minute (minutes after
  // midnight), and one more counter has counted nobody since 8 pm on the 16th.
  const NIGHT = Date.parse('2026-11-17T00:00:00+11:00');
  const FIRST: Record<string, number> = { 12: 334, 85: 215, 123: 325, 136: 210, 140: 335, 188: 345, 87: 210, 124: 530, 137: 285, 138: 380, 180: 290, 76: 270, 130: 350 };
  const night = (down?: [number, number][]) => async () => {
    const D = NIGHT, base = pedWorld({});
    // the silent counter: the one with most people at 8 pm, so that it is down on its own before the table empties
    const dead = base.ids.filter((id) => !(id in FIRST)).sort((a, b) => (base.hour(D - 4 * H).get(b) ?? 0) - (base.hour(D - 4 * H).get(a) ?? 0))[0];
    const w = pedWorld({
      nobody: (id, h) => (id in FIRST && h >= D + H && h < Math.floor((D + FIRST[id] * MIN) / H) * H) || (id === dead && h >= D - 4 * H),
      drain: [{ from: D + 118 * MIN, to: D + 163 * MIN }],
      oldest: (now) => (now >= D + 163 * MIN ? D + 70 * MIN : -Infinity),
    });
    const early: string[] = [], deadWords = new Set<string>(), downIds = new Set<string>(), off: string[] = [], words: string[] = [];
    let deadBefore = false;
    await serve(w, D - 7 * H, D + 10 * H, (m) => {
      // from the table's return, the thirteen and the silent counter are on the map whenever it holds anything
      if (m.at >= D + 163 * MIN) placed(m.list, [...Object.keys(FIRST), dead], m.at, off, words);
      for (const e of m.list) {
        const id = e.id.split(':')[1], q = e.props.quality as any;
        // down on its own: not counted, its feed counted, and not only without a count for the hour shown
        if (!q || q.feed?.state !== 'counted' || q.state === 'counted' || q.why === 'No count for this hour.' || q.why === COMING) continue;
        if (m.at < D + 118 * MIN) { if (id === dead) deadBefore = true; continue; }
        if (id === dead) { deadWords.add(q.why); continue; }
        downIds.add(id);
        // down on its own after the table came back: its silence dated from 1 am at the earliest (the table's oldest minute is
        // 1:10 am, and the server saw each of them count after midnight)
        if (!(q.since >= D + H)) early.push(`${iso(m.at)} ${id}: ${q.why}`);
      }
    }, { down });
    expect.soft(deadBefore, 'the counter silent since 8 pm down on its own before the table emptied').toBe(true);
    expect.soft(early.slice(0, 5), 'counters down on their own since an hour the table no longer holds').toEqual([]);
    // the span grows by each hour judged, from 8 pm
    expect.soft(deadWords.size, 'the counter silent since 8 pm shown down on its own after the table came back').toBeGreaterThan(0);
    for (const x of deadWords) expect.soft(x).toMatch(/^Missing: no count since 8 pm on 16 November, a span that usually sees about [\d,]+ people\.$/);
    expect.soft(off.length, `counter-minutes off the map from the table's return, as ${off.slice(0, 3).join(', ')}`).toBe(0);
    expect.soft(words.slice(0, 5), 'counters on their usual not named as the usual, or with other words').toEqual([]);
  };

  it('the table empties from 1:58 to 2:43 am and comes back holding only the minutes since 1:10 am: a silence is dated from what the table holds or the server saw, not from hours the table no longer holds (the sixth review, A)', night(), 300_000);

  it('the same night, the server stopped from 2:30 to 3 am and started on its store (the sixth review, A)', night([[NIGHT + 150 * MIN, NIGHT + 3 * H]]), 300_000);

  // a counter the server never saw count, called missing since at least the table's oldest hour: when the server loses sight
  // of the table (it comes back beginning after the newest minute the last look before it saw, or the server is stopped across
  // the emptying), its since is dated again, and it stays missing (the seventh review, 3)
  for (const [say, back, down] of [
    ['the table comes back at 2:43 am holding only the minutes from 2:07 am', 127, undefined],
    ['the server stopped from 1:30 to 3:10 am and started on its store, the table back holding the minutes from 1:10 am', 70, [[NIGHT + 90 * MIN, NIGHT + 190 * MIN]]],
  ] as [string, number, [number, number][] | undefined][]) {
    it(`the same night, ${say}: a counter dead before any look stays missing, its since dated again, and never reads 'No count for this hour.' (the seventh review, 3)`, async () => {
      const D = NIGHT, base = pedWorld({});
      const never = base.ids.filter((id) => !(id in FIRST)).sort((a, b) => (base.hour(D - 4 * H).get(b) ?? 0) - (base.hour(D - 4 * H).get(a) ?? 0))[1];
      const w = pedWorld({ nobody: (id) => id === never, drain: [{ from: D + 118 * MIN, to: D + 163 * MIN }], oldest: (now) => (now >= D + 163 * MIN ? D + back * MIN : -Infinity) });
      const says = new Map<string, string>(), wrong: string[] = [];
      let before = false;
      await serve(w, D - 7 * H, D + 10 * H, (m) => {
        const e = m.list.find((x) => x.id.endsWith(`:${never}`)), q = e?.props.quality as any;
        if (!m.list.length || q?.feed?.state !== 'counted') return;
        const why = e ? String(q.why ?? '') : 'off the map';
        if (m.at < D + 118 * MIN) { before ||= /^Missing: /.test(why); return; }
        if (!says.has(why)) says.set(why, iso(m.at));
        if (!/^Missing: no count since at least /.test(why)) wrong.push(`${iso(m.at)}: ${why}`);
      }, down ? { down } : {});
      expect.soft(before, 'the dead counter called missing before the table emptied').toBe(true);
      expect.soft(says.size, 'minutes with the map after the table came back').toBeGreaterThan(0);
      expect.soft(wrong.slice(0, 3), `${wrong.length} minutes with the dead counter not missing: ${[...says].map(([k, v]) => `"${k}" from ${v}`).join('; ')}`).toEqual([]);
    }, 300_000);
  }

  it('the same night, the server started with no store at 3 am: the thirteen and a counter silent since 8 pm on their usual from the first look, and the silent one missing only by the rule, since at least the first whole hour the table holds (the seventh review)', async () => {
    const D = NIGHT, base = pedWorld({});
    const dead = base.ids.filter((id) => !(id in FIRST)).sort((a, b) => (base.hour(D - 4 * H).get(b) ?? 0) - (base.hour(D - 4 * H).get(a) ?? 0))[0];
    const w = pedWorld({
      nobody: (id, h) => (id in FIRST && h >= D + H && h < Math.floor((D + FIRST[id] * MIN) / H) * H) || (id === dead && h >= D - 4 * H),
      drain: [{ from: D + 118 * MIN, to: D + 163 * MIN }],
      oldest: (now) => (now >= D + 163 * MIN ? D + 70 * MIN : -Infinity),
    });
    const off: string[] = [], words: string[] = [], deadSays = new Set<string>();
    let shown = 0;
    await serve(w, D + 3 * H, D + 10 * H, (m) => {
      placed(m.list, [...Object.keys(FIRST), dead], m.at, off, words);
      const e = m.list.find((x) => x.id.endsWith(`:${dead}`)), q = e?.props.quality as any;
      if (e) shown++;
      if (q?.feed?.state === 'counted' && q.state !== 'counted') deadSays.add(q.why);
    });
    expect.soft(shown, 'minutes with the silent counter on the map').toBeGreaterThan(0);
    expect.soft(off.length, `counter-minutes off the map, as ${off.slice(0, 3).join(', ')}`).toBe(0);
    expect.soft(words.slice(0, 5), 'counters on their usual not named as the usual, or with other words').toEqual([]);
    expect.soft(deadSays.has('No count for this hour.'), 'the silent counter on its usual with the plain fact before the rule is met').toBe(true);
    for (const x of deadSays) expect.soft(x).toMatch(/^(No count for this hour\.|Missing: no count since at least 2 am, a span that usually sees about [\d,]+ people\.)$/);
  }, 300_000);

  it('the take-over of the morning after: until 9:40 am the table answers no oldest minute, as round 4 asked it, and a counter dead for three days and one silent since 8 pm are called missing since at least fourteen hours before the newest minute; from the restart at 9:40, the table saying it holds from 1:10 am, each since the table cannot show is dated again, from 8 pm where the server saw the counter stop, else from 2 am, and the counters that have counted since are counted (the seventh review, 3)', async () => {
    const D = NIGHT, base = pedWorld({}), over = D + 9 * H + 40 * MIN;
    const dead = base.ids.filter((id) => !(id in FIRST)).sort((a, b) => (base.hour(D - 4 * H).get(b) ?? 0) - (base.hour(D - 4 * H).get(a) ?? 0))[0];
    const gone = base.ids.filter((id) => !(id in FIRST) && id !== dead)[0];
    const w0 = pedWorld({
      nobody: (id, h) => (id in FIRST && h >= D + H && h < Math.floor((D + FIRST[id] * MIN) / H) * H) || (id === dead && h >= D - 4 * H) || (id === gone && h >= D - 3 * DAY),
      drain: [{ from: D + 118 * MIN, to: D + 163 * MIN }],
      oldest: (now) => (now >= D + 163 * MIN ? D + 70 * MIN : -Infinity),
    });
    // round 4 asked the table for each counter's newest minute only
    const w = { json: (now: number) => async (u: string) => { const r = await w0.json(now)(u); return now < over && Array.isArray(r) ? r.map(({ first: _, ...x }: any) => x) : r; } };
    const before = new Set<string>(), after: string[] = [], goneSays = new Set<string>(), deadSays = new Set<string>(), back: string[] = [];
    await serve(w, D - 7 * H, D + 12 * H, (m) => {
      for (const e of m.list) {
        const id = e.id.split(':')[1], q = e.props.quality as any;
        if (!q || q.feed?.state !== 'counted' || q.state === 'counted') continue;
        // a since the table, holding from 1:10 am, cannot show: an "at least" before 2 am
        const early = /at least/.test(q.why) && (q.since < D + 2 * H || /November/.test(q.why) && !/since 8 pm on 16 November/.test(q.why) || /at least [^,]* 16 November/.test(q.why));
        if (m.at < over) { if (early) before.add(id); continue; }
        if (early) after.push(`${iso(m.at)} ${id}: ${q.why}`);
        if (id === gone) goneSays.add(q.why);
        if (id === dead) deadSays.add(q.why);
        if (id in FIRST && m.at >= D + FIRST[id] * MIN + 2 * H) back.push(`${iso(m.at)} ${id}: ${q.why}`);
      }
    }, { down: [[over - MIN, over]] });
    expect.soft([...before].sort(), 'counters with an "at least" since before the table reaches, before the take-over').toEqual(expect.arrayContaining([gone]));
    expect.soft(after.slice(0, 5), `${after.length} counter-minutes with such a since after it`).toEqual([]);
    expect.soft(goneSays.size, 'the counter dead three days shown down after the take-over').toBeGreaterThan(0);
    for (const x of goneSays) expect.soft(x).toMatch(/^Missing: no count since at least 2 am(, a span that usually sees about [\d,]+ people)?\.$/);
    // the since the server saw before the table emptied stands
    expect.soft(deadSays.size, 'the counter silent since 8 pm shown down after the take-over').toBeGreaterThan(0);
    for (const x of deadSays) expect.soft(x).toMatch(/^Missing: no count since 8 pm on 16 November(, a span that usually sees about [\d,]+ people)?\.$/);
    expect.soft(back.slice(0, 5), 'the thirteen shown down two hours after their first minute').toEqual([]);
  }, 300_000);

  for (const [stray, first] of [['1 January 1970', () => '1970-01-01T00:00:00+00:00'], ['a year back', (now: number) => new Date(now - 365 * DAY).toISOString()], ['three days back', (now: number) => new Date(now - 3 * DAY).toISOString()]] as [string, (now: number) => string][]) {
    it(`the server started with no store at 3 am, one counter's oldest minute answered as ${stray}: a counter dead for three days is silent since at least 2 am, where the table begins, not eight days back (the seventh review, 3)`, async () => {
      const D = NIGHT, base = pedWorld({}), gone = base.ids.filter((id) => !(id in FIRST))[0], odd = base.ids.filter((id) => !(id in FIRST))[3];
      const w0 = pedWorld({
        nobody: (id, h) => (id in FIRST && h >= D + H && h < Math.floor((D + FIRST[id] * MIN) / H) * H) || (id === gone && h >= D - 3 * DAY),
        drain: [{ from: D + 118 * MIN, to: D + 163 * MIN }],
        oldest: (now) => (now >= D + 163 * MIN ? D + 70 * MIN : -Infinity),
      });
      const w = { json: (now: number) => async (u: string) => { const r = await w0.json(now)(u); return Array.isArray(r) ? r.map((x: any) => (String(x.location_id) === odd && x.first ? { ...x, first: first(now) } : x)) : r; } };
      const says = new Set<string>();
      await serve(w, D + 3 * H, D + 10 * H, (m) => {
        const q = m.list.find((x) => x.id.endsWith(`:${gone}`))?.props.quality as any;
        if (q?.feed?.state === 'counted' && q.state !== 'counted') says.add(q.why);
      });
      expect.soft(says.size, 'the dead counter shown down').toBeGreaterThan(0);
      expect.soft([...says].some((x) => x.startsWith('Missing')), 'the dead counter called missing').toBe(true);
      for (const x of says) expect.soft(x).toMatch(/^(No count for this hour\.|Missing: no count since at least 2 am(, a span that usually sees about [\d,]+ people)?\.)$/);
    }, 300_000);
  }

  it('the table stopped for 30 hours and its minutes lost, a third of the counters dead from an hour before: each dead counter on the map throughout, on its usual until the rule for missing is met (the seventh review)', async () => {
    const S = F, B = S + 30 * H, base = pedWorld({}), dead = new Set(base.ids.filter((_, i) => i % 3 === 0));
    const w = pedWorld({ nobody: (id, h) => dead.has(id) && h >= S - H, away: [{ from: S, to: B, lost: true }] });
    const off: string[] = [], words: string[] = [];
    let missing = 0;
    await serve(w, S - 3 * H, B + 8 * H, (m) => {
      if (m.at < S) return;
      placed(m.list, dead, m.at, off, words);
      if (m.at === B + 8 * H) missing = m.list.filter((e) => dead.has(e.id.split(':')[1]) && /^Missing: no count since/.test((e.props.quality as any)?.why ?? '')).length;
    });
    expect.soft(off.length, `counter-minutes off the map, as ${off.slice(0, 3).join(', ')}`).toBe(0);
    expect.soft(words.slice(0, 5), 'counters on their usual not named as the usual, or with other words').toEqual([]);
    expect.soft(missing, 'dead counters called missing eight hours after the table is back').toBeGreaterThan(dead.size / 2);
  }, 300_000);

  const at4 = (m: number) => T + 8 * H + m * MIN;
  for (const [say, o] of [['', {}], [', the server stopped from 4:20 to 4:25 and started on its store', { down: [[at4(20), at4(25)]] }],
    [', the server restarted on its store at 4:05, inside the ten minutes (the seventh review, 1)', { restarts: [at4(5)] }],
    [', the server restarted on its store at 4:13, a minute before the look is taken (the seventh review, 1)', { restarts: [at4(13)] }]] as [string, { down?: [number, number][]; restarts?: number[] }][]) {
    it(`every sum of the table at 30% from 4 pm to 4:30${say}: the polls fail for ten minutes, then the fallen hour is shown by every counter's usual, never as counts, and the feed keeps its standing (the sixth review, B)`, async () => {
      // the hour shown turns at 4:36: an hour first read short is shown as counts, as before, and is not this test's
      const cut = { from: T + 8 * H, to: T + 8 * H + 30 * MIN, share: 0.3 }, w = pedWorld({ cut: [cut] });
      const short: string[] = [], impaired: string[] = [], failing: string[] = [];
      let usualOnly = 0, after = 0;
      await serve(w, T + 6 * H, T + 10 * H, (m) => {
        if (m.state !== 'ok') failing.push(iso(m.at));
        if (m.list.some((e) => (e.props.quality as any)?.feed?.state === 'impaired')) impaired.push(iso(m.at));
        if (m.at >= cut.from + 15 * MIN && m.at < cut.to && m.list.length && !m.list.some((e) => e.basis === 'observed')) usualOnly++;
        if (m.at >= cut.to + 15 * MIN && m.list.some((e) => e.basis === 'observed')) after++;
        // the hour shown: the newest the table holds whole, its minutes 36 behind; a count under half of that hour's, or of the
        // hour before's, is a sum cut short
        const X = Math.floor((m.at - 36 * MIN) / H) * H - H, a = w.final(X), b = w.final(X - H);
        for (const e of m.list) {
          const id = e.id.split(':')[1], n = (e.props.quality as any)?.walk?.[0];
          if (e.basis === 'observed' && n != null && n < 0.5 * Math.min(a.get(id) ?? 0, b.get(id) ?? 0)) short.push(`${iso(m.at)} ${id}`);
        }
      }, o);
      expect(short.slice(0, 5), `${short.length} counts shown under half the hour's`).toEqual([]);
      expect(impaired.slice(0, 3), 'minutes with the feed shown impaired').toEqual([]);
      expect(usualOnly, 'minutes of the cut with every counter on its usual').toBeGreaterThan(0);
      expect(after, 'minutes with counts on the map after the sums come back').toBeGreaterThan(0);
      // a poll fails from 4 pm, and the runtime asks again 2, 4 and 8 minutes after: the look taken by 4:14, a restart
      // inside the ten minutes not beginning them again (when the failing began is kept in the store)
      expect(failing.filter((t) => t >= iso(cut.from + 15 * MIN)).slice(0, 3), 'the map stale after the look is taken').toEqual([]);
    }, 300_000);
  }

  for (const m of [34, 30, 27]) {
    it(`every sum of the table at 30% for 100 minutes from 4:${m} pm, ${36 - m} minutes before the hour shown turns at 4:36: the hour shown, its look again holding fewer once the next has come, is marked as fallen whatever the failing run's age, and the hours after it are held to its test (the eighth review, 1)`, async () => {
      const cut = { from: at4(m), to: at4(m + 100), share: 0.3 }, w = pedWorld({ cut: [cut] });
      const short: string[] = [], impaired: string[] = [];
      let usualOnly = 0, after = 0;
      await serve(w, T + 6 * H, T + 11 * H, (x) => {
        if (x.list.some((e) => (e.props.quality as any)?.feed?.state === 'impaired')) impaired.push(iso(x.at));
        if (x.at >= cut.from && x.at < cut.to && x.list.length && !x.list.some((e) => e.basis === 'observed')) usualOnly++;
        if (x.at >= cut.to + 30 * MIN && x.list.some((e) => e.basis === 'observed')) after++;
        const X = Math.floor((x.at - 36 * MIN) / H) * H - H, a = w.final(X), b = w.final(X - H);
        for (const e of x.list) {
          const id = e.id.split(':')[1], n = (e.props.quality as any)?.walk?.[0];
          if (e.basis === 'observed' && n != null && n < 0.5 * Math.min(a.get(id) ?? 0, b.get(id) ?? 0)) { short.push(`${iso(x.at)} ${id}`); break; }
        }
      });
      expect(short.slice(0, 5), `${short.length} minutes with counts shown under half the hour's`).toEqual([]);
      expect(impaired.slice(0, 3), 'minutes with the feed shown impaired').toEqual([]);
      expect(usualOnly, 'minutes of the cut with every counter on its usual').toBeGreaterThan(0);
      expect(after, 'minutes with counts on the map after the sums come back').toBeGreaterThan(0);
    }, 300_000);
  }

  for (const restart of [undefined, T + 9 * H]) {
    it(`count lines, one of 40 taken out of the API for good at 2 pm (a line retired and its rows purged)${restart ? ', the server restarted on its store at 5 pm' : ''}: the polls fail while it has been left out under ten minutes, and the hour it is gone from under ten more; then it is that line's absence, and nothing fails again${restart ? ', the restart included' : ''} (the seventh review, 1)`, async () => {
      const P = T + 6 * H, w0 = linesWorld(T - 3 * DAY, {}), gone = w0.ids[5];
      const out = (r: any[]) => r.filter((x: any) => String(x.countlineid) !== gone);
      const w = { ...w0, json: (now: number) => async (u: string) => { const r = await w0.json(now)(u); return now >= P && Array.isArray(r) ? out(r) : r; } };
      const failing: string[] = [], down: string[] = [];
      let shown = 0;
      await serve(w, T, T + 12 * H, (m) => {
        if (m.at < P) return;
        if (m.state !== 'ok') failing.push(`${iso(m.at)} ${m.error ?? ''}`);
        for (const e of m.list) {
          const id = e.id.split(':')[1], q = e.props.quality as any;
          if (q?.feed?.state !== 'counted') down.push(`${iso(m.at)}: the feed shown ${q?.feed?.state}`);
          else if (id !== gone && q.state !== 'counted' && q.why !== 'No count for this hour.') down.push(`${iso(m.at)} ${e.label}: ${q.why}`);
        }
        if (m.list.some((e) => e.basis === 'observed')) shown++;
      }, { lines: true, ...(restart ? { restarts: [restart] } : {}) });
      expect(down.slice(0, 3), 'the feed or another line shown down').toEqual([]);
      expect(shown, 'minutes with counts on the map').toBeGreaterThan(0);
      // left out from 2 pm: failing until 2:10 and the runtime's next ask, then the hour shown without its row, ten minutes more
      expect(failing.filter((t) => t >= iso(P + 45 * MIN)).slice(0, 3), 'the map stale after both are taken').toEqual([]);
    }, 300_000);
  }

  it('the table draining by degrees before it empties (70% from 1:18 am, 40% from 1:28, 15% from 1:38, 5% from 1:48; empty from 1:58 to 2:43, back holding the minutes from 1:10 am): no count shown under half its hour\'s (the seventh review, 4)', async () => {
    const D = NIGHT, N = D + 78 * MIN, step10 = (i: number) => ({ from: N + i * 10 * MIN, to: N + (i + 1) * 10 * MIN });
    const w = pedWorld({ cut: [{ ...step10(0), share: 0.7 }, { ...step10(1), share: 0.4 }, { ...step10(2), share: 0.15 }, { ...step10(3), share: 0.05 }], drain: [{ from: D + 118 * MIN, to: D + 163 * MIN }], oldest: (now) => (now >= D + 163 * MIN ? D + 70 * MIN : -Infinity) });
    const short: string[] = [];
    let after = 0;
    await serve(w, D - 4 * H, D + 9 * H, (m) => {
      for (const e of m.list) {
        // a count's hour is the hour its quarter ends; the table back holds the minutes from 1:10, so the hour from 1 am, whole,
        // holds five sixths of its people
        const n = (e.props.quality as any)?.walk?.[0], all = w.final(e.t - H).get(e.id.split(':')[1]);
        if (e.basis === 'observed' && n != null && all != null && all >= 20 && n < all / 2) { short.push(`${iso(m.at)} ${e.label}: ${n} of ${all}`); break; }
      }
      if (m.at >= D + 5 * H && m.list.some((e) => e.basis === 'observed')) after++;
    });
    expect(short.slice(0, 3), `${short.length} minutes showing counts under half the hour's`).toEqual([]);
    expect(after, 'minutes with counts on the map from 5 am').toBeGreaterThan(0);
  }, 300_000);

  it('one empty answer at 2 pm, the server down from 2:01 to 5 pm and started on its store into one more: the feed never taken as gone quiet (finding 3)', async () => {
    const w = pedWorld({}), empty = (now: number) => (now >= F && now < F + 3 * MIN) || (now >= F + 3 * H && now < F + 3 * H + 3 * MIN);
    const world: World = { json: (now) => async (u) => (empty(now) && !/sensor-locations|monthly-counts/.test(decodeURIComponent(u)) ? [] : w.json(now)(u)) };
    const quiet: string[] = [];
    let after = 0;
    await serve(world, T, F + 4 * H, (m) => {
      if (/Missing/.test(m.note ?? '') || m.list.some((e) => (e.props.quality as any)?.feed?.state === 'missing')) quiet.push(`${iso(m.at)}: ${m.note}`);
      if (m.at > F + 3 * H + 10 * MIN && m.list.some((e) => e.basis === 'observed')) after++;
    }, { down: [[F + MIN, F + 3 * H]] });
    expect(quiet, 'minutes with the feed shown gone quiet').toEqual([]);
    expect(after, 'minutes with counts on the map after the second empty answer').toBeGreaterThan(0);
  }, 120_000);

  it('the words a visitor reads of a failed poll: the hour by the clock, the people with a comma, one minute as one; the caveats name no file and say how long the map keeps what it had (finding 4)', async () => {
    const w = pedWorld({});
    const world: World = { json: (now) => async (u) => {
      const r = await w.json(now)(u);
      return now >= F && now < F + H && decodeURIComponent(u).includes('sum(total_of_directions)') && Array.isArray(r) ? r.map((x: any) => ({ ...x, total_of_directions: 2 * x.total_of_directions })) : r;
    } };
    const errors = new Set<string>();
    await serve(world, F - H, F + 2 * H, (m) => { if (m.error) errors.add(m.error); });
    expect([...errors].length).toBeGreaterThan(0);
    for (const e of errors) expect(e).toMatch(/^pedestrian counts: the hour from \d{1,2} (am|pm) holds \d{1,3}(,\d{3})+ people, fewer than when it was last read$/);
    const store = new Map<string, unknown>(), ctx = { cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => { store.set(k, v); } } as any;
    expect(() => emptyAnswer(ctx, F, 'the table')).toThrow(/^the table answered empty$/);
    expect(() => emptyAnswer(ctx, F + 70e3, 'the table')).toThrow(/^the table answered empty again, 1 minute after the first time$/);
    expect(() => emptyAnswer(ctx, F + 2 * MIN, 'the table')).toThrow(/^the table answered empty again, 2 minutes after the first time$/);
    const roads = JSON.parse(readFileSync(new URL('../registry/melbourne/roads.json', import.meta.url), 'utf8'));
    const sources: any[] = Array.isArray(roads) ? roads : roads.sources;
    for (const id of [ID, 'com-transport-activity-counts', 'casey-pedestrian-hourly']) expect(sources.find((x) => x.id === id).limitations, id).not.toMatch(/[\w-]+\/[\w./-]+\.(json|ts|py)/);
    expect(sources.find((x) => x.id === ID).limitations).toMatch(/the map keeps what it had for forty minutes/);
    // the hour that fell, and the hours after it (the seventh review, 4 and 5); its words only of counts shown (the ninth review, 3)
    expect(sources.find((x) => x.id === ID).limitations).toContain(`nine tenths of the most the hour held. If not, every counter shows its usual, saying, if the hour's counts had been shown, '${FELL}'`);
    // the look again once a newer hour has come (the eighth review, 1), the hours held after (5), and the count lines' fall
    expect(sources.find((x) => x.id === ID).limitations).toContain('once a newer hour has come');
    expect(sources.find((x) => x.id === ID).limitations).toContain(`saying '${AFTER}'`);
    const lines = sources.find((x) => x.id === 'com-transport-activity-counts').limitations;
    for (const w of ['once a newer hour has come', `every line shows its usual, saying, if the hour's counts had been shown, '${FELL}'`, `saying '${AFTER}'`]) expect(lines).toContain(w);
    expect(lines).not.toContain('nine tenths');
  }, 120_000);
});

/**
 * Casey's portal publishing each hour `lag` after it began: as soon as it has ended (an hour), so that a poll on the hour reads
 * the hour just ended and the list it sets stands no longer after that hour's end than `SHOWN_FOR` (on the day's log the newest
 * hour came within a quarter of an hour of its end); or before it has ended, its rows part-counted. The usual shown (eight
 * weeks) is answered empty, as `caseyWorld` answers it.
 */
function caseyAt(w: CaseyWorld, lag = H): World {
  return { json: (now) => async (url) => {
    const u = decodeURIComponent(url);
    if (u.includes('avg(val_calibrated)')) return [];
    if (u.includes('max(date)')) return w.ids.map((dev_netid) => ({ dev_netid, last: new Date(Math.floor((now - lag) / H) * H).toISOString() }));
    const a = Date.parse(/date >= date'([^']+)'/.exec(u)![1]), out: any[] = [];
    for (let h = Math.ceil(a / H) * H; h + lag <= now; h += H) out.push(...w.rows(h));
    return out;
  } };
}

describe.runIf(MEL)('a newest reading older than one already read, as the server runs it (the twelfth review, 1)', () => {
  afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });
  const JULY = Date.parse('2026-07-21T07:00:00Z');

  // Each feed's portal, from a minute after 2 pm and for four hours, answering an older newest reading: the count lines' API
  // naming the hour from 5 pm on 21 July its newest, Casey's portal and the pedestrian table answering as they stood six and
  // five hours before. The count lines and Casey's counters publish each hour as it ends and are polled on the hour, so that
  // the list a visitor has was set the minute its newest hour ended, the least time it can stand: the polls fail on the older
  // answer only while that list would stand until the next poll, and then the feed has nothing newer than the newest reading
  // read, dated from it. Something of each feed is on the map every minute.
  it('the bound: the list a count line or a Casey channel sets stands three hours, the runtime polls a failed fifteen-minute feed again 18 minutes later at most, and an older answer fails the poll while the newest hour read ended under 2 hours 42 minutes before', async () => {
    expect(SHOWN_FOR).toBe(3 * H);
    expect(failsBack(F + 2 * H + 42 * MIN - 1, F)).toBe(true);
    expect(failsBack(F + 2 * H + 42 * MIN, F)).toBe(false);
    // the runtime's waits after one failed poll after another, its jitter at the most it adds
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'], now: F });
    vi.spyOn(Math, 'random').mockReturnValue(1 - 1e-9);
    vi.spyOn(console, 'warn').mockImplementation(() => {});
    const { Runner } = await import('../server/src/core/runtime.ts'), { Store } = await import('../server/src/core/store.ts');
    const waits: number[] = [], timeout = globalThis.setTimeout;
    vi.spyOn(globalThis, 'setTimeout').mockImplementation(((f: () => void, ms?: number) => { waits.push(ms ?? 0); return timeout(() => {}, 0); }) as any);
    const r = new Runner({ id: CASEY_ID, intervalMs: 15 * MIN, poll: async () => { throw new Error('the portal failing'); } } as any, new Store(), null, {});
    for (let i = 0; i < 12; i++) await r.tick();
    r.stop();
    expect(Math.max(...waits)).toBeLessThanOrEqual(RETRY_AT_MOST);
    expect(Math.max(...waits)).toBeGreaterThan(RETRY_AT_MOST - MIN);
  });

  const X = F + MIN, spell = (t: number) => t >= X && t < X + 4 * H;
  const lines = linesWorld(T - 3 * DAY, {}), casey = caseyAt(caseyWorld(T - 3 * DAY, {})), ped = pedWorld({});
  // the table's newest minute, as the last answer before the spell gave it
  let pedLast = 0;
  const pedJson = (now: number) => async (u: string) => {
    const r = await ped.json(spell(now) ? now - 5 * H : now)(u);
    if (now < X && Array.isArray(r) && decodeURIComponent(u).includes('max(sensing_datetime)')) pedLast = Math.max(0, ...r.map((x: any) => Date.parse(x.last)).filter(Number.isFinite));
    return r;
  };
  for (const [kind, world, last, label] of [
    ['lines', { buffer: lines.buffer, json: (now: number) => async (u: string) => (spell(now) && decodeURIComponent(u).includes('order_by=datetime') ? { results: [{ datetime: new Date(JULY).toISOString() }] } : lines.json(now + 75 * MIN)(u)) }, () => F, "the count lines, the API naming the hour from 5 pm on 21 July its newest"],
    ['casey', { json: (now: number) => casey.json(spell(now) ? now - 6 * H : now) }, () => F, "Casey's counters, the portal answering as it stood six hours before"],
    ['ped', { json: pedJson }, () => pedLast, 'the pedestrian counters, the table answering as it stood five hours before'],
  ] as [string, World, () => number, string][]) {
    it(`${label}, from 2:01 pm for four hours: the polls fail for no longer than the list a visitor has stands, then the feed is missing since the newest reading read; something of the feed on the map every minute`, async () => {
      const bare: string[] = [], wrong: string[] = [];
      let first: number | undefined, taken: number | undefined;
      await serve(world, T, X + 5 * H, (m) => {
        if (!m.list.length) { bare.push(iso(m.at)); return; }
        const notes = [m.note ?? '', ...m.list.map((e) => `${e.props.status ?? ''} ${(e.props.quality as any)?.why ?? ''}`)].join(' ');
        if (/ July/.test(notes)) wrong.push(`${iso(m.at)}: July named`);
        if (!spell(m.at)) return;
        if (m.state !== 'ok') first ??= m.at;
        else if (first != null && taken == null) taken = m.at;
        if (taken != null && m.state === 'ok' && !(m.note ?? '').startsWith(`Missing since ${when(last(), m.at)}.`)) wrong.push(`${iso(m.at)}: ${m.note}`);
      }, { lines: kind === 'lines', casey: kind === 'casey' });
      expect(bare, 'minutes with nothing of the feed on the map').toEqual([]);
      expect(wrong).toEqual([]);
      expect(first, 'a poll failed on the older answer').toBeDefined();
      expect(taken, 'the feed taken as missing within the spell').toBeDefined();
      // the poll that first takes it, after the last that failed
      if (kind === 'ped') expect(taken! - first!).toBeGreaterThanOrEqual(EMPTY_FOR);
      else {
        expect(taken! - last(), 'the newest hour read, when the feed is first taken as missing').toBeGreaterThanOrEqual(SHOWN_FOR - RETRY_AT_MOST);
        expect(taken! - last()).toBeLessThanOrEqual(SHOWN_FOR);
      }
    }, 300_000);
  }

  // Casey's portal publishing each hour's rows twenty minutes into it, before it has ended, and from 2:31 pm for six hours
  // answering as it stood six hours before (the thirteenth review, 1). The adapter takes no row of an hour that has not ended,
  // as the count lines ask for none: the poll at 2:30 reads the hour from 1 pm, not the hour from 2 pm part-counted, and the
  // list it sets stands three hours from 2:30, past the bound reckoned from 2 pm. With the hour from 2 pm taken, its end, 3 pm,
  // bounded the failing polls, and the counters were off the map from 5:31 to 5:43 pm. Never seen: on the day's log Casey's
  // newest hour had ended 15 to 60 minutes before every poll.
  it("Casey's counters, the portal publishing each hour twenty minutes into it and from 2:31 pm for six hours answering as it stood six hours before: no count of an hour that has not ended, something of the feed on the map every minute, and missing since 2 pm", async () => {
    const Y = F + 31 * MIN, inSpell = (t: number) => t >= Y && t < Y + 6 * H, early = caseyAt(caseyWorld(T - 3 * DAY, {}), 20 * MIN);
    const bare: string[] = [], unended: string[] = [], wrong: string[] = [];
    let first: number | undefined, taken: number | undefined;
    await serve({ json: (now) => early.json(inSpell(now) ? now - 6 * H : now) }, T, Y + 7 * H, (m) => {
      if (!m.list.length) { bare.push(iso(m.at)); return; }
      for (const e of m.list) if (e.basis === 'observed' && e.t! > m.at) unended.push(`${iso(m.at)}: ${e.id} as of ${iso(e.t!)}`);
      if (!inSpell(m.at)) return;
      if (m.state !== 'ok') first ??= m.at;
      else if (first != null && taken == null) taken = m.at;
      if (taken != null && m.state === 'ok' && !(m.note ?? '').startsWith(`Missing since ${when(F, m.at)}.`)) wrong.push(`${iso(m.at)}: ${m.note}`);
    }, { casey: true });
    expect.soft(unended.slice(0, 3), 'counts of an hour that had not ended').toEqual([]);
    expect.soft(bare, 'minutes with nothing of the feed on the map').toEqual([]);
    expect(wrong).toEqual([]);
    expect(first, 'a poll failed on the older answer').toBeDefined();
    expect(taken! - F).toBeGreaterThanOrEqual(SHOWN_FOR - RETRY_AT_MOST);
    expect(taken! - F).toBeLessThanOrEqual(SHOWN_FOR);
  }, 300_000);
});
