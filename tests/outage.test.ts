// What stands in for a source that is down: its last result across a restart, and its reference tables past their time.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createServer, type Server } from 'node:http';
import type { Entity, EntityKind } from '../shared/model.ts';
import type { Adapter, AdapterContext } from '../server/src/core/adapter.ts';
import { Db, OUTAGE_MS } from '../server/src/core/db.ts';
import { holdMs, Runner } from '../server/src/core/runtime.ts';
import { Store } from '../server/src/core/store.ts';

const MIN = 60e3, HOUR = 60 * MIN, DAY = 24 * HOUR;
const ent = (id: string, kind: EntityKind = 'sign', o: Partial<Entity> = {}): Entity => ({ id, kind, source: 's', label: id, lat: -33.87, lon: 151.2, t: Date.now(), basis: 'observed', props: {}, ...o });

let db: Db, site: Server, base: string, up: boolean, live: Runner[];
beforeEach(async () => {
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'], now: Date.UTC(2026, 11, 29) }); vi.spyOn(console, 'warn').mockImplementation(() => {});
  db = new Db(':memory:'); up = true; live = [];
  site = createServer((q, r) => { if (up || q.url === '/main') r.end('{"n":1}'); else r.writeHead(503).end('maintenance'); });
  await new Promise<void>((f) => site.listen(0, '127.0.0.1', f)); base = `http://127.0.0.1:${(site.address() as any).port}`;
});
afterEach(() => { live.forEach((r) => r.stop()); site.close(); db.close(); vi.useRealTimers(); vi.restoreAllMocks(); });

const boot = (a: Adapter) => { const store = new Store(), r = new Runner(a, store, db, {} as any); live.push(r); r.start(HOUR * 1000); return { store, r }; };
const wait = (ms: number) => vi.setSystemTime(Date.now() + ms);

describe('the last result', () => {
  const source = (intervalMs: number, list: () => Entity[]): Adapter => ({ id: 's', intervalMs, async poll(c) { await c.json(base + '/data'); c.setEntities(list()); } });

  it('stands in across a restart, stale and with its own time, and stays while polls fail', async () => {
    const a = source(6 * HOUR, () => [ent('a')]), t = Date.now(); await boot(a).r.tick();
    up = false; wait(6 * DAY); db.prune(48, 30);
    const { store, r } = boot(a);
    expect(store.entities.get('a')?.t).toBe(t); expect(r.health).toMatchObject({ state: 'stale', lastSuccess: t });
    await r.tick(); expect(store.entities.size).toBe(1); expect(r.health.error).toContain('503');
  });
  it('is given up sooner the faster the source changes', async () => {
    expect([MIN, HOUR, 6 * HOUR, DAY].map((i) => holdMs(i) / DAY)).toEqual([1, 2, 12, 14]);
    const a = source(MIN, () => [ent('a')]); await boot(a).r.tick();
    wait(20 * HOUR); expect(boot(a).store.entities.size).toBe(1);
    wait(5 * HOUR); expect(boot(a).store.entities.size).toBe(0);
  });
  it('leaves out what has moved on or expired', async () => {
    const a = source(MIN, () => [ent('closure'), ent('bus', 'bus'), ent('sat', 'satellite'), ent('drifter', 'other', { speed: 3 }), ent('brief', 'sign', { expires: Date.now() + HOUR })]);
    const first = boot(a); await first.r.tick(); expect(first.store.entities.size).toBe(5);
    wait(2 * HOUR); expect([...boot(a).store.entities.keys()]).toEqual(['closure']);
  });
  it('writes a fast source down at most every five minutes, and one with only vehicles never', async () => {
    const set = vi.spyOn(db, 'kvSet'), { r } = boot(source(15e3, () => [ent('a')]));
    for (let i = 0; i < 21; i++) { await r.tick(); wait(15e3); } expect(set).toHaveBeenCalledTimes(2);
    set.mockClear(); const { r: v } = boot({ ...source(15e3, () => [ent('b', 'bus')]), id: 'v' }); await v.tick(); expect(set).not.toHaveBeenCalled();
  });
});

describe('a reference table that cannot be renewed', () => {
  const seen: any[] = [];
  const a: Adapter = { id: 's', intervalMs: 10 * MIN, async poll(c: AdapterContext) {
    let t = c.cacheGet('table'); if (!t) { t = await c.json(base + '/table'); c.cacheSet('table', t, DAY); }
    await c.json(base + '/main'); seen.push(t); c.setEntities([ent('a')]);
  } };
  it('is lent after a failed poll, says so, and is renewed when its source is back', async () => {
    const { r } = boot(a); await r.tick(); expect(r.health.note).toBeUndefined();
    up = false; wait(3 * DAY); db.prune(48, 30);
    await r.tick(); expect(r.health.failures).toBe(1);
    await r.tick(); expect(r.health).toMatchObject({ state: 'ok', failures: 0 }); expect(seen.at(-1)).toEqual({ n: 1 });
    expect(r.health.note).toBe('Using saved reference data that was due for renewal on 2026-12-30 and could not be fetched');
    wait(10 * MIN); await r.tick(); expect(r.health.state).toBe('ok');
    wait(31 * MIN); await r.tick(); expect(r.health.failures).toBe(1); // asked again
    up = true; await r.tick(); expect(r.health.state).toBe('ok');
    wait(31 * MIN); await r.tick(); expect(r.health.state).toBe('ok'); expect(r.health.note).toBeUndefined();
  });
  it('is not lent a fortnight past its time', async () => {
    const { r } = boot(a); await r.tick(); up = false; wait(DAY + OUTAGE_MS + HOUR); db.prune(48, 30);
    await r.tick(); await r.tick(); expect(r.health.failures).toBe(2);
  });
});
