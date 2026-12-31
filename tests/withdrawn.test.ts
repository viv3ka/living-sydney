import { afterEach, describe, expect, it, vi } from 'vitest';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Db } from '../server/src/core/db.ts';
import { loadAdapters } from '../server/src/core/load.ts';
import { Runner } from '../server/src/core/runtime.ts';
import { Store } from '../server/src/core/store.ts';
import { withdrawnSources } from '../server/src/core/withdrawn.ts';
import type { Adapter } from '../server/src/core/adapter.ts';
import type { Entity, Observation } from '../shared/model.ts';

// The trams here are made up, under the id of the source this was built for (server/src/adapters/transit/tramtracker.ts). What is
// tested is that whatever is stored under a source's id can be withheld, whichever source it is.
const PIDS = 'tramtracker-web', TV = 'tv-gtfsr-tram', MIN = 60e3;
const tram = (source: string, no: number, t: number, o: Partial<Entity> = {}): Entity =>
  ({ id: `${source}:${no}`, kind: 'tram', source, label: '96', lat: -37.81, lon: 144.96, t, basis: source === PIDS ? 'estimated' : 'observed', props: {}, ...o });
const said = (id: string, t: number, sources: string[]): Observation => ({ id, t, text: id, certainty: 'observed', kind: 'transit', weight: 0.5, evidence: [], sources });

const dirs: string[] = [], file = () => { const d = mkdtempSync(join(tmpdir(), 'withdrawn-')); dirs.push(d); return join(d, 'living.db'); };
afterEach(() => { vi.unstubAllEnvs(); vi.restoreAllMocks(); for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true }); });

/** A slow source, whose last result the server keeps on disk; `down` makes its provider fail. */
const source = (id: string, list: () => Entity[], state = { down: false, calls: 0 }) => ({ state, adapter: { id, intervalMs: 10 * MIN, async poll(ctx) { state.calls++; if (state.down) throw new Error('down'); ctx.cacheSet('guid', 'g-1'); ctx.setEntities(list()); } } satisfies Adapter });

/** A history with both sources in every part of it. */
async function filled(path: string, now: number) {
  const db = new Db(path), store = new Store(), list = [tram(PIDS, 3020, now - MIN, { expires: now + 30 * MIN }), tram(PIDS, 6001, now - MIN, { expires: now + 30 * MIN })];
  const p = source(PIDS, () => list), v = source(TV, () => [tram(TV, 199, now, { expires: now + 30 * MIN })]);
  for (const s of [p, v]) { const r = new Runner(s.adapter, store, db); await r.tick(); r.stop(); }
  db.writeFrame(store, now);
  const seen = new Map<string, string>();
  for (const [s, t, value] of [[TV, now - 2 * MIN, 1], [PIDS, now - MIN, 2]] as const) store.setEnv({ key: 'trams', value, t, source: s, basis: 'estimated' }), db.writeEvents(store, seen);
  store.setEnv({ key: 'only', value: 3, t: now - MIN, source: PIDS, basis: 'estimated' });
  for (const s of [PIDS, TV]) store.putEvent({ id: s + ':e', kind: 'transit-alert', source: s, title: s, t: now, severity: 0, basis: 'observed', props: {} });
  db.writeEvents(store, seen);
  db.writeObs(said('theirs', now, [PIDS])); db.writeObs(said('both', now, [TV, PIDS])); db.writeObs(said('ours', now, [TV]));
  db.close();
}
/** All that the server gives out of a history, as main.ts asks for it. */
const served = (db: Db, now: number) => ({
  frames: db.frames(now - MIN, now + MIN).flatMap((f) => f.rows.map((r) => r[0])).sort(),
  block: db.block(Math.floor(now / 300e3)).flatMap((f) => (JSON.parse(f.rows) as string[][]).map((r) => r[0])).sort(),
  density: db.density().map((d) => d.n),
  env: Object.fromEntries((db.envAt(now) as { key: string; value: unknown }[]).map((r) => [r.key, r.value])),
  events: db.eventsBetween(now - MIN, now + MIN).map((e) => e.id).sort(),
  obs: (db.obsBetween(now - MIN, now + MIN) as Observation[]).map((o) => o.id).sort(),
  cache: [db.kvGet(`state:${PIDS}`) !== undefined, db.kvGet(`${PIDS}:guid`), db.kvGet(`state:${TV}`) !== undefined, db.kvGet(`${TV}:guid`)],
});
const ALL = {
  frames: [`${PIDS}:3020`, `${PIDS}:6001`, `${TV}:199`], block: [`${PIDS}:3020`, `${PIDS}:6001`, `${TV}:199`], density: [3], env: { trams: 2, only: 3 },
  events: [`${PIDS}:e`, `${TV}:e`], obs: ['both', 'ours', 'theirs'], cache: [true, 'g-1', true, 'g-1'],
}, WITHOUT = { frames: [`${TV}:199`], block: [`${TV}:199`], density: [1], env: { trams: 1 }, events: [`${TV}:e`], obs: ['ours'], cache: [false, undefined, true, 'g-1'] };

describe('a withdrawn source (WITHDRAW_SOURCES)', () => {
  it('reads exact ids, and none by default', () => {
    expect([...withdrawnSources({})]).toEqual([]); expect([...withdrawnSources({ WITHDRAW_SOURCES: ` ${PIDS}, ioda,` })]).toEqual([PIDS, 'ioda']);
  });

  it('is never loaded, so never called, while the others are', async () => {
    const all = (await loadAdapters(undefined, { all: true })).map((a) => a.id); expect(all).toContain(TV);
    vi.stubEnv('WITHDRAW_SOURCES', TV); expect((await loadAdapters(undefined, { all: true })).map((a) => a.id)).toEqual(all.filter((id) => id !== TV));
  });

  it('is left out of all that is stored, and comes back whole when the setting goes', async () => {
    const path = file(), now = Date.now(); await filled(path, now);
    for (const [set, want] of [[new Set<string>(), ALL], [new Set([PIDS]), WITHOUT], [new Set<string>(), ALL]] as const) { const db = new Db(path, set); expect(served(db, now)).toEqual(want); db.close(); }
  });

  it('is not taken for another whose id begins the same', async () => {
    const path = file(), now = Date.now(); await filled(path, now); const db = new Db(path, new Set(['tramtracker'])); expect(served(db, now)).toEqual(ALL); db.close();
  });

  it('is not brought back from its cache by a restart, where a plain outage is', async () => {
    const path = file(), now = Date.now(); await filled(path, now);
    // down across a restart: its trams come back from disk with their true age, still estimated, and go when they expire
    const db = new Db(path), store = new Store(), s = source(PIDS, () => []); s.state.down = true;
    const r = new Runner(s.adapter, store, db); r.start(); r.stop();
    const back = [...store.entities.values()]; expect(back.map((e) => [e.id, e.t, e.basis])).toEqual([[`${PIDS}:3020`, now - MIN, 'estimated'], [`${PIDS}:6001`, now - MIN, 'estimated']]);
    store.sweep(now + 31 * MIN); expect(store.entities.size).toBe(0); expect(served(db, now)).toEqual(ALL); db.close();
    // withdrawn: even if its adapter were run, there is nothing for it to bring back
    const db2 = new Db(path, new Set([PIDS])), store2 = new Store(), r2 = new Runner(source(PIDS, () => []).adapter, store2, db2); r2.start(); r2.stop();
    expect(store2.entities.size).toBe(0); db2.close();
  });

  it('is not what an outage does: however long it fails, its history is served and it is asked again', async () => {
    vi.spyOn(console, 'warn').mockImplementation(() => {});
    const path = file(), now = Date.now(); await filled(path, now); const db = new Db(path), store = new Store(), s = source(PIDS, () => [tram(PIDS, 3020, now)]), r = new Runner(s.adapter, store, db);
    s.state.down = true; for (let i = 0; i < 40; i++) await r.tick(); expect(r.health.failures).toBe(40); expect(served(db, now)).toEqual(ALL);
    s.state.down = false; await r.tick(); r.stop(); expect(s.state.calls).toBe(41); expect(store.entities.size).toBe(1); db.close();
  });
});

describe('purging a source (server/src/purge.ts)', () => {
  it('counts without touching, then deletes that source alone', async () => {
    const path = file(), now = Date.now(), n = { frames: 1, vehicles: 2, events: 1, env: 2, obs: 2, kv: 2 }; await filled(path, now);
    const db = new Db(path); expect(db.purge(PIDS, false)).toEqual(n); expect(served(db, now)).toEqual(ALL);
    expect(db.purge(PIDS, true)).toEqual(n); expect(served(db, now)).toEqual(WITHOUT); expect(db.purge(PIDS, true)).toEqual({ frames: 0, vehicles: 0, events: 0, env: 0, obs: 0, kv: 0 }); db.close();
  });
});
