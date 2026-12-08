import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { HERE } from '../server/src/core/adapter.ts';
import { emptyAnswer } from '../server/src/adapters/roads/_quality.ts';
import type { Entity } from '../shared/model.ts';
import { H, MIN, pedWorld } from './portals.ts';

/**
 * The pedestrian adapter as the server runs it (the fifth review of 8 December, docs/active-travel/handoff-quality.md): the
 * runtime's Runner, with its schedule and its retries after a failed poll, and its Store, whose sweep drops what has expired,
 * on a clock moved a minute at a time. What a visitor's map holds is read every minute, so that a failed poll is seen for as
 * long as it lasts: the list it keeps expires, and the runtime asks again 2, 4, 8 and 15 minutes after a failure.
 */
const MEL = HERE.has('melbourne');
const ID = 'com-pedestrian-past-hour';
const iso = (t: number) => new Date(t).toISOString().slice(0, 16);

/** The database as the runtime uses it (core/db.ts): a key's value until its time to live runs out. */
class Db {
  kv = new Map<string, { v: string; exp: number | null }>();
  kvGet(k: string) { const r = this.kv.get(k); return !r || (r.exp != null && r.exp < Date.now()) ? undefined : JSON.parse(r.v); }
  kvSet(k: string, v: unknown, ttl?: number) { this.kv.set(k, { v: JSON.stringify(v ?? null), exp: ttl ? Date.now() + ttl : null }); }
  writeHealth() { /* history is optional */ }
}

interface Minute { at: number; list: Entity[]; state: string; error?: string; note?: string }
type World = { json: (now: number) => (u: string) => Promise<any> };

/**
 * Run the pedestrian adapter from `from` to `to` against `world`, a process started afresh on the same database at each of
 * `starts`, none running through each of `down`; `each` sees the map every minute.
 */
async function serve(world: World, from: number, to: number, each: (m: Minute) => void, o: { down?: [number, number][] } = {}) {
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'], now: from });
  vi.spyOn(Math, 'random').mockReturnValue(0.5);
  vi.spyOn(console, 'warn').mockImplementation(() => {});
  const db = new Db();
  let runner: any, store: any, inflight: Promise<void> | undefined;
  const boot = async () => {
    vi.resetModules();
    const { Runner } = await import('../server/src/core/runtime.ts'), { Store } = await import('../server/src/core/store.ts');
    const a = ((await import('../server/src/adapters/roads/melbourne-sensors.ts')).default as any[]).find((x) => x.id === ID);
    store = new Store(); runner = new Runner(a, store, db as any, {});
    runner.ctx.json = async (u: string) => world.json(Date.now())(u);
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
    await vi.advanceTimersByTimeAsync(t - Date.now());
    while (inflight) { const p = inflight; await p; if (inflight === p) inflight = undefined; }
    store.sweep(t); runner.checkStale(t);
    const h = runner.health;
    each({ at: t, list: [...store.entities.values()].filter((e: Entity) => e.source === ID), state: h.state, error: h.error, note: h.note });
  }
  runner.stop();
  vi.useRealTimers(); vi.restoreAllMocks();
}

/** A Monday, 8 am in Melbourne (AEDT), and 2 pm. */
const T = Date.parse('2026-11-16T08:00:00+11:00'), F = T + 6 * H;

describe.runIf(MEL)('the pedestrian adapter as the server runs it', () => {
  afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });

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
  }, 120_000);
});
