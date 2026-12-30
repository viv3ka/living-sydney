import Database from 'better-sqlite3';
import { gunzipSync, gzipSync } from 'node:zlib';
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { MOVING, type EnvReading, type Observation, type SourceHealth } from '../../../shared/model.ts';
import type { Store } from './store.ts';

/** [id, kind, lat, lon, alt, heading, speed, label, color] */
export type FrameRow = [string, string, number, number, number, number, number, string, string];

/** How an env reading goes to history, where whatever makes it asks (`historyOf`): at most one row in each `every` ms block
 *  of the reading's own time, in the form `form` gives. Every other reading is written whole each time writeEvents runs. */
export interface EnvHistory { every?: number; form?: (r: EnvReading) => EnvReading }

/** How long a kept value outlives its time to live, to stand in while its source is down (Runner's cacheGet, kvLate). */
export const OUTAGE_MS = 14 * 86400e3;

export class Db {
  db: Database.Database;
  private envHistory = new Map<string, EnvHistory & { block?: number }>();
  constructor(path: string) {
    if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true });
    this.db = new Database(path);
    this.db.pragma('journal_mode = WAL'); this.db.pragma('synchronous = NORMAL'); this.db.pragma('journal_size_limit = 16777216'); this.db.pragma('cache_size = -8000');
    this.db.exec(`
      create table if not exists frames(t integer primary key, n integer, body blob);
      create table if not exists events(id text primary key, kind text, source text, t integer, start integer, stop integer, lat real, lon real, first_seen integer, last_seen integer, body text);
      create index if not exists events_seen on events(last_seen);
      create table if not exists env(key text, t integer, body text, primary key(key, t)) without rowid;
      create table if not exists obs(id text, t integer, body text, primary key(id, t)) without rowid;
      create table if not exists kv(k text primary key, v text, exp integer);
      create table if not exists health(id text primary key, last_success integer, latency real, newest integer, ok integer default 0, fail integer default 0);
    `);
  }
  writeFrame(store: Store, t = Date.now()) {
    const rows: FrameRow[] = [];
    for (const e of store.entities.values()) if (MOVING.has(e.kind) && t - e.t < 15 * 60e3)
      rows.push([e.id, e.kind, +e.lat.toFixed(5), +e.lon.toFixed(5), Math.round(e.alt ?? 0), Math.round(e.heading ?? -1), +(e.speed ?? 0).toFixed(1), e.label, String(e.props.color ?? '')]);
    if (rows.length) this.db.prepare('insert or replace into frames values(?,?,?)').run(Math.round(t / 1000), rows.length, gzipSync(JSON.stringify(rows), { level: 6 }));
    return rows.length;
  }
  frames(from: number, to: number, maxN = 400): { t: number; rows: FrameRow[] }[] {
    const r = this.db.prepare('select t, body from frames where t between ? and ? order by t limit ?').all(Math.floor(from / 1000), Math.ceil(to / 1000), maxN) as any[];
    return r.map((x) => ({ t: x.t * 1000, rows: JSON.parse(gunzipSync(x.body).toString()) }));
  }
  /** Raw gzipped frames of one five-minute block, oldest first. */
  block(b: number, n = 24) { return this.db.prepare('select t, body from frames where t >= ? and t < ? order by t limit ?').all(b * 300, b * 300 + 300, n) as { t: number; body: Buffer }[]; }
  range() {
    const r = this.db.prepare('select min(t) a, max(t) b, count(*) n from frames').get() as any;
    return { from: (r.a ?? 0) * 1000, to: (r.b ?? 0) * 1000, frames: r.n as number };
  }
  density(buckets = 96) {
    const { from, to } = this.range(); if (!to) return [];
    const w = Math.max(1, Math.ceil((to - from) / 1000 / buckets));
    return this.db.prepare('select (t/?)*? as t, cast(avg(n) as int) as n from frames group by 1 order by 1').all(w, w) as { t: number; n: number }[];
  }
  /** Give the env reading `key` its own form and cadence in history (EnvHistory). The present hour's `movement` changes every
   *  15 s and is read back only by /api/history/context, a five-minute block at a time. */
  historyOf(key: string, h: EnvHistory) {
    // the block of the newest row already written, so that a server started again within a block writes no second row for it
    const last = h.every ? (this.db.prepare('select max(t) t from env where key = ?').get(key) as { t: number | null } | undefined)?.t : null;
    this.envHistory.set(key, { ...h, ...(typeof last === 'number' && h.every ? { block: Math.floor(last / h.every) } : {}) });
  }
  writeEvents(store: Store, seen: Map<string, string>) {
    const now = Date.now(), up = this.db.prepare(`insert into events values(@id,@kind,@source,@t,@start,@stop,@lat,@lon,@now,@now,@body)
      on conflict(id) do update set last_seen=@now, body=@body, start=@start, stop=@stop`);
    const touch = this.db.prepare('update events set last_seen=? where id=?'), blocks: [{ block?: number }, number][] = [];
    this.db.transaction(() => {
      for (const e of store.events.values()) {
        const body = JSON.stringify(e);
        if (seen.get(e.id) === body) { touch.run(now, e.id); continue; }
        seen.set(e.id, body);
        up.run({ id: e.id, kind: e.kind, source: e.source, t: e.t, start: e.start ?? null, stop: e.end ?? null, lat: e.lat ?? null, lon: e.lon ?? null, now, body });
      }
      for (const id of seen.keys()) if (!store.events.has(id)) seen.delete(id);
      for (const r of store.envs.values()) {
        const h = this.envHistory.get(r.key);
        if (h?.every) { const b = Math.floor(r.t / h.every); if (b === h.block) continue; blocks.push([h, b]); }
        this.db.prepare('insert or ignore into env values(?,?,?)').run(r.key, r.t, JSON.stringify(h?.form ? h.form(r) : r));
      }
    })();
    for (const [h, b] of blocks) h.block = b;
  }
  eventsBetween(from: number, to: number, limit = 1500) {
    return (this.db.prepare('select body from events where first_seen <= ? and last_seen >= ? order by first_seen desc limit ?').all(to, from, limit) as any[]).map((r) => JSON.parse(r.body));
  }
  envAt(t: number) {
    return (this.db.prepare('select e.body from env e join (select key, max(t) t from env where t <= ? group by key) m on e.key=m.key and e.t=m.t').all(t) as any[]).map((r) => JSON.parse(r.body));
  }
  writeObs(o: Observation) { this.db.prepare('insert or replace into obs values(?,?,?)').run(o.id, o.t, JSON.stringify(o)); }
  obsBetween(from: number, to: number) { return (this.db.prepare('select body from obs where t between ? and ? order by t desc limit 300').all(from, to) as any[]).map((r) => JSON.parse(r.body)); }
  kvGet(k: string) {
    const r = this.db.prepare('select v, exp from kv where k=?').get(k) as any;
    return !r || (r.exp && r.exp < Date.now()) ? undefined : JSON.parse(r.v);
  }
  /** A value past its time to live but not yet pruned, and when its time ran out: for a source that cannot renew it. */
  kvLate(k: string): { v: any; exp: number } | undefined {
    const r = this.db.prepare('select v, exp from kv where k=?').get(k) as any;
    return r?.exp && r.exp < Date.now() ? { v: JSON.parse(r.v), exp: r.exp } : undefined;
  }
  /** History belongs to one city. Marks this database as `city`'s, or throws if it is another's. A database from before cities
   *  were marked holds `legacy`'s history (Sydney's) unless it is empty. */
  claim(city: string, legacy: string) {
    const had = this.kvGet('#city') as string | undefined;
    if (had === undefined && city !== legacy && (this.db.prepare('select count(*) n from frames').get() as { n: number }).n) throw new Error(`this history is ${legacy}'s, not ${city}'s: give each city its own DATA_DIR`);
    if (had !== undefined && had !== city) throw new Error(`this history is ${had}'s, not ${city}'s: give each city its own DATA_DIR`);
    if (had === undefined) this.kvSet('#city', city);
  }
  kvSet(k: string, v: unknown, ttl?: number) { this.db.prepare('insert or replace into kv values(?,?,?)').run(k, JSON.stringify(v ?? null), ttl ? Date.now() + ttl : null); }
  writeHealth(h: SourceHealth, ok: boolean) {
    this.db.prepare(`insert into health(id,last_success,latency,newest,ok,fail) values(@id,@s,@l,@n,@ok,@f)
      on conflict(id) do update set last_success=coalesce(@s,last_success), latency=coalesce(@l,latency), newest=coalesce(@n,newest), ok=ok+@ok, fail=fail+@f`)
      .run({ id: h.id, s: h.lastSuccess ?? null, l: h.latencyMs ?? null, n: h.newestObservation ?? null, ok: ok ? 1 : 0, f: ok ? 0 : 1 });
  }
  health() { return this.db.prepare('select * from health').all() as any[]; }
  prune(frameHours: number, eventDays: number) {
    const now = Date.now();
    this.db.prepare('delete from frames where t < ?').run(Math.floor((now - frameHours * 3600e3) / 1000));
    this.db.prepare('delete from events where last_seen < ?').run(now - eventDays * 86400e3);
    this.db.prepare('delete from env where t < ?').run(now - eventDays * 86400e3);
    this.db.prepare('delete from obs where t < ?').run(now - eventDays * 86400e3);
    this.db.prepare('delete from kv where exp is not null and exp < ?').run(now - OUTAGE_MS);
  }
  close() { this.db.close(); }
}
