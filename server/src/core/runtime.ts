import { MOVING, type Entity, type SourceHealth } from '../../../shared/model.ts';
import { HttpError, type Adapter, type AdapterContext } from './adapter.ts';
import { OUTAGE_MS, type Db } from './db.ts';
import { Http } from './http.ts';
import type { Store } from './store.ts';

/** How often a fast source's last result is written down; a slow one's is written at every success. */
const SAVE_MS = 5 * 60e3;
/** How long an expired reference value is lent before its source is asked for a new one again. */
const LEND_MS = 30 * 60e3;
/** How long a source's last result may stand in for it across restarts: the faster it changes, the sooner it is worth nothing. */
export const holdMs = (intervalMs: number) => Math.min(Math.max(48 * intervalMs, 864e5), OUTAGE_MS);

/** Whether an entity is still where it was once the server has been away. */
const staysPut = (e: Entity) => !MOVING.has(e.kind) && e.kind !== 'satellite' && !e.speed;

/**
 * A copy that owns its strings. A title cut out of a downloaded feed can share the whole download's memory, so whatever is
 * kept of an answer for the next start would hold every byte of it. The copy goes through JSON, the form it is saved in anyway.
 */
const own = <T>(v: T): T => JSON.parse(JSON.stringify(v));

/** Whether a poll failed because the connection did: it could not be made, was dropped, or timed out. An answer that says no is
 *  not that, even where an adapter words it as an error of its own (TomTom's over-quota 429). */
const dropped = (e: any) => e?.name === 'TimeoutError' || (e instanceof TypeError && /^(fetch failed|terminated)$/.test(e.message));

/** Owns the life of one adapter: schedule, backoff, health. Nothing here may throw outward. */
export class Runner {
  private abort = new AbortController();
  private timer?: NodeJS.Timeout;
  private http: Http;
  health: SourceHealth;
  ctx: AdapterContext;
  /** last good output of a polled source, so a restart neither blanks the city nor re-polls everyone, even while the source is
   *  down. Of a fast source, nothing that moves: a bus is not where it was before the restart. */
  private keep: { at: number; newest?: number; note?: string; ent: Record<string, any[]>; ev: Record<string, any[]>; env: Record<string, any> } = { at: 0, ent: {}, ev: {}, env: {} };
  private savedAt = 0;
  /** what the adapter itself says is wrong with its data (ctx.note) */
  private said?: string;
  /** expired reference values in use because their source is down (cacheGet) */
  private lent = new Map<string, { v: any; exp: number; until: number }>();
  private get slow() { return !!this.adapter.poll && this.adapter.intervalMs >= 5 * 60e3; }

  constructor(public adapter: Adapter, private store: Store, private db: Db | null, private env = process.env) {
    const a = adapter, id = a.id;
    this.http = new Http(this.abort.signal);
    this.health = { id, state: 'starting', failures: 0, entities: 0, events: 0, intervalMs: a.intervalMs };
    const allowed = new Set([...(a.requires ?? []), ...(a.optional ?? [])]);
    const note = (t?: number) => { if (t && t <= Date.now() + 60e3 && t > (this.health.newestObservation ?? 0)) this.health.newestObservation = t; };
    this.ctx = {
      json: (u, o) => this.http.json(u, o), text: (u, o) => this.http.text(u, o), buffer: (u, o) => this.http.buffer(u, o),
      setEntities: (l, s = '') => { l.forEach((e) => note(e.t)); if (this.slow) this.keep.ent[s] = l = own(l); else this.keep.ent[s] = own(l.filter(staysPut)); store.setEntities(id, s, l); },
      upsertEntities: (l) => { for (const e of l) { note(e.t); store.putEntity(e); } },
      setEvents: (l, s = '') => { l.forEach((e) => note(e.t)); this.keep.ev[s] = l = own(l); store.setEvents(id, s, l); },
      upsertEvents: (l) => { for (const e of l) { note(e.t); store.putEvent(e); } },
      env: (key, value, t = Date.now(), basis = 'observed') => { note(t); const r = own({ key, value, t, source: id, basis }); store.setEnv(r); this.keep.env[key] = r; },
      getEnv: (k) => store.envs.get(k),
      cacheGet: (k) => this.cacheGet(k), cacheSet: (k, v, ttl) => { this.lent.delete(k); db?.kvSet(id + ':' + k, v, ttl); },
      secret: (n) => (allowed.has(n) ? env[n] || undefined : undefined),
      note: (t) => { this.said = this.keep.note = t || undefined; this.health.note = this.noteNow(); },
      alive: () => this.ok(),
      log: (m) => console.log(`[${id}] ${m}`),
      signal: this.abort.signal,
    };
  }

  /** A kept value. One past its time is withheld, so that the adapter fetches it anew; but once a poll has failed it is lent for
   *  LEND_MS, so that a source whose reference table cannot be renewed carries on with the old one. */
  private cacheGet(k: string) {
    const key = this.adapter.id + ':' + k, v = this.db?.kvGet(key); if (v !== undefined) return v;
    const now = Date.now(), had = this.lent.get(k); if (had && now < had.until) return structuredClone(had.v);
    this.lent.delete(k); if (!this.health.failures) return undefined;
    const late = this.db?.kvLate?.(key); if (!late) return undefined;
    this.lent.set(k, { ...late, until: now + LEND_MS }); return structuredClone(late.v);
  }
  private noteNow() {
    const now = Date.now(), lent = [...this.lent.values()].filter((l) => l.until > now); if (!lent.length) return this.said;
    const due = new Date(Math.min(...lent.map((l) => l.exp))).toISOString().slice(0, 10);
    return [this.said?.replace(/[.\s]+$/, ''), `Using saved reference data that was due for renewal on ${due} and could not be fetched`].filter(Boolean).join('. ');
  }
  private save(now = Date.now()) {
    this.keep.at = now; this.keep.newest = this.health.newestObservation;
    if (!this.adapter.poll || (!this.slow && now - this.savedAt < SAVE_MS)) return;
    const { ent, ev, env } = this.keep, any = [ent, ev].some((o) => Object.values(o).some((l) => l.length)) || Object.keys(env).length > 0;
    if (!this.slow && !any && !this.savedAt) return; // only things that move: nothing to keep
    this.savedAt = now;
    try { this.db?.kvSet('state:' + this.adapter.id, this.keep, holdMs(this.adapter.intervalMs)); } catch { /* optional */ }
  }

  start(delay = 0) {
    const missing = (this.adapter.requires ?? []).filter((k) => !this.env[k]);
    if (missing.length) { Object.assign(this.health, { state: 'dormant', missing }); this.store.setHealth({ ...this.health }); return; }
    const wait = this.restore(); this.store.setHealth({ ...this.health });
    this.timer = setTimeout(() => this.tick(), Math.max(delay, wait));
  }
  /** Reload the last good result; returns how long until this source is due again. */
  private restore(): number {
    if (!this.adapter.poll || !this.db) return 0;
    try {
      const k = this.db.kvGet('state:' + this.adapter.id); if (!k?.at) return 0; const now = Date.now(), live = (x: any) => !x.expires || x.expires > now; this.keep = k; this.savedAt = k.at; this.said = k.note;
      for (const [s, l] of Object.entries<any[]>(k.ent)) this.store.setEntities(this.adapter.id, s, l.filter(live)); for (const [s, l] of Object.entries<any[]>(k.ev)) this.store.setEvents(this.adapter.id, s, l.filter(live)); for (const r of Object.values<any>(k.env)) this.store.setEnv(r);
      Object.assign(this.health, this.store.countBy(this.adapter.id), { lastSuccess: k.at, newestObservation: k.newest, note: k.note, state: now - k.at < this.staleAfter ? 'ok' : 'stale' }); return Math.max(0, k.at + this.adapter.intervalMs - now);
    } catch { return 0; }
  }
  stop() { clearTimeout(this.timer); this.abort.abort(); }

  private ok() {
    const h = this.health; h.lastSuccess = Date.now(); h.failures = 0; h.state = 'ok'; delete h.error;
  }
  async tick() {
    const a = this.adapter, h = this.health;
    if (this.abort.signal.aborted) return;
    h.lastAttempt = Date.now();
    let wait = a.intervalMs * (0.95 + Math.random() * 0.1), good = true;
    try {
      if (a.poll) await a.poll(this.ctx); else if (a.stream) { await a.stream(this.ctx); wait = 1000; }
      this.ok(); this.save();
    } catch (e: any) {
      good = false; h.failures++;
      h.error = String(e?.message ?? e).slice(0, 220);
      h.state = h.lastSuccess && Date.now() - h.lastSuccess < this.staleAfter ? 'stale' : 'error';
      // start from at most a minute so a slow daily source recovers from a blip long before tomorrow
      const base = Math.min(Math.min(Math.max(a.intervalMs, 5000), 60e3) * 2 ** Math.min(h.failures, 8), Math.max(Math.min(a.intervalMs, 3 * 3600e3), 15 * 60e3));
      // a connection that failed once usually works the next time, and after a restart there may be nothing to show until it does
      const soon = h.failures === 1 && dropped(e) ? Math.min(base, 15e3) : base;
      wait = Math.max(soon * (0.8 + Math.random() * 0.4), e instanceof HttpError ? (e.retryAfterMs ?? 0) : 0);
      if (!this.abort.signal.aborted && (h.failures & (h.failures - 1)) === 0) console.warn(`[${a.id}] ${h.error} (failure ${h.failures}, retry in ${Math.round(wait / 1000)}s)`);
    }
    h.latencyMs = Math.round(this.http.lastLatency) || undefined;
    h.note = this.noteNow();
    Object.assign(h, this.store.countBy(a.id));
    this.store.setHealth({ ...h });
    try { this.db?.writeHealth(h, good); } catch { /* history is optional */ }
    if (!this.abort.signal.aborted) this.timer = setTimeout(() => this.tick(), wait);
  }
  get staleAfter() { return this.adapter.staleAfterMs ?? this.adapter.intervalMs * 4; }
  /** Called periodically: a source that silently stopped succeeding must not look healthy. */
  checkStale(now = Date.now()) {
    const h = this.health;
    if (h.state === 'ok' && h.lastSuccess && now - h.lastSuccess > this.staleAfter) { h.state = 'stale'; this.store.setHealth({ ...h }); }
  }
}
