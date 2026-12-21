import Database from 'better-sqlite3';
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import type { IncomingMessage, ServerResponse } from 'node:http';

/**
 * Corrections: the one thing visitors may write. docs/CORRECTIONS.md says what they are for and what is not yet decided.
 *
 * A correction is one person's claim that the baked city has a tree or a building wrong: its species, its height, its
 * name, that it is not there, or that one stands where the city shows none. The server keeps every correction in the
 * order it arrived and hands them back after a cursor. It checks a correction's shape and that it lies in the city; it
 * never judges whether it is true, and it changes nothing in the city. What to make of two that disagree is for whoever
 * reads them: a client that draws them over the city, a person who reviews them, or one day the bake.
 *
 * Off unless the server is started with CORRECTIONS=on.
 */

export type Basis = 'seen' | 'measured' | 'record';
export type Correction = {
  id: string; author: string; t: number;
  /** the baked city the correction was made against: `v` in its meta.json */
  bake: string;
  /** where the thing stands, to seven places (a centimetre) */
  lat: number; lon: number;
  /** how the contributor knows */
  basis: Basis;
} & (
  | { thing: 'tree'; claim: 'species'; value: string; was?: string }
  | { thing: 'tree' | 'building'; claim: 'height'; value: number; was?: number }
  | { thing: 'building'; claim: 'name'; value: string; was?: string }
  | { thing: 'tree' | 'building'; claim: 'absent' }
  | { thing: 'tree'; claim: 'present' }
);

export interface Box { south: number; west: number; north: number; east: number }

export const LIMITS = {
  /** bytes in one request */
  body: 64_000,
  /** corrections in one request, and in one answer */
  batch: 200,
  /** corrections a city may hold */
  city: 500_000,
  /** a correction may be dated this far ahead of the server's clock (ms), for clocks that run fast */
  ahead: 5 * 60e3,
  /** and this far behind it, for those made out of reach of the network */
  behind: 30 * 86400e3,
  /** metres: the tallest tree a correction may claim, and the tallest building */
  tree: 120, building: 1000,
};

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const BAKE = /^[0-9A-Za-z.-]{1,24}$/;
/** A botanical name: a genus, and what may follow it (species, ×, subsp., var., a cultivar in quotes). */
const TAXON = /^\p{Lu}[\p{L}-]{1,30}(?: [\p{L}×.'’‘-]{1,30}){0,5}$/u;
/** A building's name: letters, marks, digits, spaces and the punctuation of names, in any script. No line breaks, no markup. */
const NAME = /^[\p{L}\p{M}\p{N}][\p{L}\p{M}\p{N} '’.,&()/:+-]{0,79}$/u;
const BASES = ['seen', 'measured', 'record'];

const num = (v: unknown, lo: number, hi: number): v is number => typeof v === 'number' && Number.isFinite(v) && v >= lo && v <= hi;
const text = (v: unknown, re: RegExp) => { const s = typeof v === 'string' ? v.normalize('NFC').replace(/\s+/g, ' ').trim() : ''; return re.test(s) ? s : null; };

/** The correction in `x`, with nothing in it but what a correction holds, or a sentence saying what is wrong with it. */
export function readCorrection(x: unknown, bounds: Box | null, now = Date.now()): Correction | string {
  if (!x || typeof x !== 'object' || Array.isArray(x)) return 'not a correction';
  const d = x as Record<string, unknown>;
  if (typeof d.id !== 'string' || !UUID.test(d.id)) return 'id is not a UUID';
  if (typeof d.author !== 'string' || !UUID.test(d.author)) return 'author is not a UUID';
  if (typeof d.t !== 'number' || !Number.isFinite(d.t)) return 't is not a time';
  if (d.t > now + LIMITS.ahead) return 'dated in the future';
  if (d.t < now - LIMITS.behind) return 'dated too long ago';
  if (typeof d.bake !== 'string' || !BAKE.test(d.bake)) return 'bake must name the baked city (meta.json\'s v)';
  if (!num(d.lat, -90, 90) || !num(d.lon, -180, 180)) return 'lat and lon must be a place';
  if (bounds && (d.lat < bounds.south || d.lat > bounds.north || d.lon < bounds.west || d.lon > bounds.east)) return 'outside this city';
  if (typeof d.basis !== 'string' || !BASES.includes(d.basis)) return 'basis must be seen, measured or record';
  if (d.thing !== 'tree' && d.thing !== 'building') return 'thing must be tree or building';
  const base = {
    id: d.id.toLowerCase(), author: d.author.toLowerCase(), t: Math.round(d.t), bake: d.bake,
    lat: Math.round(d.lat * 1e7) / 1e7, lon: Math.round(d.lon * 1e7) / 1e7, basis: d.basis as Basis,
  };
  const thing = d.thing;
  switch (d.claim) {
    case 'species': {
      if (thing !== 'tree') return 'only a tree has a species';
      const value = text(d.value, TAXON); if (!value) return 'value must be a botanical name, such as Ficus rubiginosa';
      const was = d.was === undefined ? undefined : text(d.was, TAXON); if (was === null) return 'was must be a botanical name';
      return { ...base, thing, claim: 'species', value, ...(was ? { was } : {}) };
    }
    case 'height': {
      const top = thing === 'tree' ? LIMITS.tree : LIMITS.building;
      if (!num(d.value, 0.5, top)) return `value must be a height in metres, from 0.5 to ${top}`;
      if (d.was !== undefined && !num(d.was, 0, 2000)) return 'was must be a height in metres';
      return { ...base, thing, claim: 'height', value: Math.round(d.value * 10) / 10, ...(d.was !== undefined ? { was: Math.round((d.was as number) * 10) / 10 } : {}) };
    }
    case 'name': {
      if (thing !== 'building') return 'only a building has a name';
      const value = text(d.value, NAME); if (!value) return 'value must be a name of 1 to 80 letters, digits or spaces';
      const was = d.was === undefined || d.was === '' ? undefined : text(d.was, NAME); if (was === null) return 'was must be a name';
      return { ...base, thing, claim: 'name', value, ...(was ? { was } : {}) };
    }
    case 'absent': return { ...base, thing, claim: 'absent' };
    case 'present':
      if (thing !== 'tree') return 'only a tree may be added';
      return { ...base, thing, claim: 'present' };
    default: return 'claim must be species, height, name, absent or present';
  }
}

export class Corrections {
  private db: Database.Database;
  /** Kept apart from the history (living.db), which is pruned and may be deleted to clear it: corrections are neither.
   *  `bounds`, the city's box: a correction outside it is refused. */
  constructor(path: string, private bounds: Box | null = null) {
    if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true });
    this.db = new Database(path);
    this.db.pragma('journal_mode = WAL'); this.db.pragma('synchronous = NORMAL');
    this.db.exec(`create table if not exists corrections(seq integer primary key autoincrement, id text not null unique,
      author text not null, t integer not null, received integer not null, body text not null);`);
  }

  /** Keeps those that are well formed and new. One sent twice is kept once and is not an error. */
  add(sent: unknown[], now = Date.now()) {
    const rejected: { id: string | null; why: string }[] = [];
    const insert = this.db.prepare('insert or ignore into corrections(id, author, t, received, body) values(?,?,?,?,?)');
    let accepted = 0;
    this.db.transaction(() => {
      let room = LIMITS.city - (this.db.prepare('select count(*) n from corrections').get() as { n: number }).n;
      for (const x of sent) {
        const c = readCorrection(x, this.bounds, now);
        const id = typeof (x as any)?.id === 'string' ? String((x as any).id).slice(0, 36) : null;
        if (typeof c === 'string') { rejected.push({ id, why: c }); continue; }
        if (room <= 0) { rejected.push({ id, why: 'no room for more corrections' }); continue; }
        const n = insert.run(c.id, c.author, c.t, now, JSON.stringify(c)).changes;
        accepted += n; room -= n;
      }
    })();
    return { accepted, rejected, cursor: this.cursor() };
  }

  /** The corrections that arrived after `cursor`, oldest first, and the cursor to ask with next. */
  after(cursor: number, limit = LIMITS.batch) {
    const rows = this.db.prepare('select seq, body from corrections where seq > ? order by seq limit ?').all(cursor, limit) as { seq: number; body: string }[];
    const last = rows.at(-1)?.seq;
    return { corrections: rows.map((r) => JSON.parse(r.body) as Correction), cursor: last ?? Math.max(cursor, 0), more: last !== undefined && last < this.cursor() };
  }

  cursor() { return (this.db.prepare('select max(seq) s from corrections').get() as { s: number | null }).s ?? 0; }

  close() { this.db.close(); }

  /**
   * GET  /api/corrections?after=<cursor>              → { corrections, cursor, more }
   * POST /api/corrections  { corrections: [...] }     → { accepted, rejected, cursor }
   *
   * A POST must say it is JSON. A page on another site cannot send that without asking first (a CORS preflight), and
   * this server never says yes, so no page can write in a visitor's name.
   */
  async handle(req: IncomingMessage, res: ServerResponse, u: URL): Promise<void> {
    const answer = (status: number, body: unknown) => {
      res.writeHead(status, { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' });
      res.end(JSON.stringify(body));
    };
    if (u.pathname !== '/api/corrections') return answer(404, { error: 'not found' });
    if (req.method === 'GET' || req.method === 'HEAD') {
      const after = Number(u.searchParams.get('after') ?? 0);
      if (!Number.isInteger(after) || after < 0) return answer(400, { error: 'after must be a whole number' });
      return answer(200, this.after(after));
    }
    if (req.method !== 'POST') return answer(405, { error: 'GET or POST' });
    if (!/^application\/json\b/i.test(String(req.headers['content-type'] ?? ''))) return answer(415, { error: 'send application/json' });

    let body: string;
    try { body = await readBody(req, LIMITS.body); } catch { return answer(413, { error: `at most ${LIMITS.body} bytes` }); }
    let sent: unknown;
    try { sent = JSON.parse(body); } catch { return answer(400, { error: 'not JSON' }); }
    const list = (sent as any)?.corrections;
    if (!Array.isArray(list) || list.length < 1 || list.length > LIMITS.batch) return answer(400, { error: `corrections must be a list of 1 to ${LIMITS.batch}` });
    return answer(200, this.add(list));
  }
}

function readBody(req: IncomingMessage, max: number): Promise<string> {
  return new Promise((resolve, reject) => {
    if (Number(req.headers['content-length'] ?? 0) > max) { req.resume(); return reject(new Error('too large')); }
    const parts: Buffer[] = []; let size = 0;
    req.on('data', (c: Buffer) => { size += c.length; if (size > max) { reject(new Error('too large')); req.destroy(); } else parts.push(c); });
    req.on('end', () => resolve(Buffer.concat(parts).toString('utf8')));
    req.on('error', reject);
  });
}
