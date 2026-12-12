/** Geowiki records and the alternative bakes made of them (docs/geowiki-tool/RECORDS.md).
 *
 *  The same rules as tools/bake/records.py, which the bake reads records with: tests/fixtures/records/ holds cases both
 *  must agree on, ids included. Records are files, <root>/<city>/<id>.json, written once; an alternative bake is a folder
 *  tools/bake/overlay.py writes, <public>/bakes/<id>/, holding the ground tiles it changed, served over the base city. */
import { createHash } from 'node:crypto';
import { mkdirSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

export type Rec = Record<string, unknown> & { id?: string; posted?: string; kind?: string; city?: string };

const FIELDS = new Set(['city', 'base', 'kind', 'junction', 'set', 'source', 'title', 'why', 'author', 'licence', 'id', 'posted']);
const STORED = new Set(['id', 'posted']);
const ARM = '[a-z]{1,3}[0-9]?';
const KEY = new RegExp(`^(?:(${ARM})\\.(bearing|left|right|at|length)|(${ARM})-(${ARM})\\.radius|(${ARM})\\.island[1-9]\\.(from|to|width|offset))$`);
const RANGE: Record<string, [number, number]> = { bearing: [0, 360], left: [0.5, 30], right: [0.5, 30], at: [-100, 100], length: [1, 500], radius: [0, 100], from: [-200, 200], to: [-200, 200], width: [0.2, 20], offset: [-20, 20] };
const LICENCE = /^(CC0 1\.0|CC BY [1-4]\.0|CC BY-SA [1-4]\.0|own)$/;

const obj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const text = (v: unknown, lo: number, hi: number) => typeof v === 'string' && v.trim().length >= lo && v.length <= hi;
const finite = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v) && (v === 0 || (Math.abs(v) >= 1e-4 && Math.abs(v) < 1e6));
const sortKeys = (o: Record<string, unknown>) => Object.keys(o).sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));

/** The bytes a record's id is the hash of: keys sorted, no spaces. */
export function canonical(x: unknown): string {
  if (Array.isArray(x)) return '[' + x.map(canonical).join(',') + ']';
  if (obj(x)) return '{' + sortKeys(x).map((k) => JSON.stringify(k) + ':' + canonical(x[k])).join(',') + '}';
  return JSON.stringify(x);
}
export const recordId = (r: Rec) => createHash('sha256').update(canonical(Object.fromEntries(Object.entries(r).filter(([k]) => !STORED.has(k))))).digest('hex').slice(0, 12);

/** What is wrong with a record, as sentences; [] if nothing. */
export function problems(r: unknown, city?: string): string[] {
  if (!obj(r)) return ['a record is a JSON object'];
  const out = sortKeys(r).filter((k) => !FIELDS.has(k)).map((k) => `unknown field "${k}"`);
  if (!(typeof r.city === 'string' && /^[a-z][a-z0-9-]{0,31}$/.test(r.city))) out.push('city: a city id such as "sydney"');
  else if (city && r.city !== city) out.push(`city: this is ${city}, not ${r.city}`);
  if (!(typeof r.base === 'string' && /^[0-9a-f]{10}$/.test(r.base))) out.push('base: the pin of the bake the record was made on, ten hex digits');
  if (r.kind !== 'correction' && r.kind !== 'proposal') out.push('kind: "correction" or "proposal"');
  const j = r.junction; let arms: Record<string, unknown> = {};
  if (!obj(j)) out.push('junction: {name, at, arms}');
  else {
    for (const k of sortKeys(j)) if (!['name', 'at', 'osm', 'arms'].includes(k)) out.push(`junction: unknown field "${k}"`);
    if (!text(j.name, 1, 200)) out.push("junction.name: the junction's name, as people know it");
    const at = j.at;
    if (!(Array.isArray(at) && at.length === 2 && at.every(finite) && Math.abs(at[0]) <= 180 && Math.abs(at[1]) <= 90)) out.push("junction.at: [longitude, latitude] of the junction's node");
    const osm = j.osm ?? {};
    if (!(obj(osm) && Object.keys(osm).every((k) => k === 'node' || k === 'ways') && (osm.node == null || (Number.isInteger(osm.node) && (osm.node as number) > 0))
      && ((osm.ways ?? []) as unknown[]).every((w) => Number.isInteger(w) && (w as number) > 0) && Array.isArray(osm.ways ?? []))) out.push('junction.osm: {node: an OpenStreetMap node id, ways: [way ids]}');
    const a = j.arms;
    if (obj(a) && Object.keys(a).length && Object.keys(a).every((k) => new RegExp(`^${ARM}$`).test(k))
      && Object.values(a).every((x) => obj(x) && Object.keys(x).length === 2 && text(x.street, 1, 200) && finite(x.bearing) && x.bearing >= 0 && x.bearing <= 360)) arms = a;
    else out.push('junction.arms: {id: {street, bearing}} for each arm the record names');
  }
  const s = r.set;
  if (!(obj(s) && Object.keys(s).length >= 1 && Object.keys(s).length <= 200)) out.push('set: {parameter: value}, at least one');
  else for (const [k, v] of Object.entries(s)) {
    const m = KEY.exec(k); if (!m) { out.push(`set: "${k}" is not a parameter`); continue; }
    const p = m[2] ?? m[6] ?? 'radius', named = [m[1], m[3], m[4], m[5]].filter(Boolean) as string[];
    if (Object.keys(arms).length && named.some((x) => !(x in arms))) out.push(`set: "${k}" names an arm that junction.arms does not`);
    if (m[3] && m[3] === m[4]) out.push(`set: "${k}" is a corner between an arm and itself`);
    const [lo, hi] = RANGE[p];
    if (!(finite(v) && v >= lo && v <= hi)) out.push(`set: "${k}" must be a number from ${lo} to ${hi}`);
  }
  if (r.kind === 'correction') {
    const src = r.source;
    if (!(obj(src) && Object.keys(src).every((k) => ['what', 'licence', 'attribution', 'url'].includes(k)) && text(src.what, 3, 300))) out.push('source: {what, licence}: what the correction was measured on');
    else if (!(typeof src.licence === 'string' && LICENCE.test(src.licence))) out.push('source.licence: CC0 1.0, CC BY or CC BY-SA (any version), or "own" for the author\'s own measurement');
    else if (src.url != null && !(typeof src.url === 'string' && src.url.startsWith('https://') && src.url.length <= 500)) out.push('source.url: an https address');
    else if (src.attribution != null && !text(src.attribution, 1, 300)) out.push('source.attribution: text');
    if ('title' in r || 'why' in r) out.push('a correction has a source, not a title or a reason');
  }
  if (r.kind === 'proposal') {
    if (!text(r.title, 3, 120)) out.push('title: what the proposal is, in a few words');
    if (!text(r.why, 3, 4000)) out.push('why: the reason for it');
    if ('source' in r) out.push('a proposal has a title and a reason, not a source');
  }
  if (r.author != null && !text(r.author, 1, 200)) out.push('author: text');
  if ('licence' in r && r.licence != null && !text(r.licence, 1, 100)) out.push('licence: text, or null');
  if ('id' in r && r.id !== recordId(r)) out.push("id: not this record's id");
  return out;
}

/** A record as a list shows it: enough to choose one, not its numbers. */
export const summary = (r: Rec) => {
  const j = r.junction as { name: string; at: number[] };
  return { id: r.id, kind: r.kind, base: r.base, posted: r.posted, junction: j.name, at: j.at, title: r.title ?? null, keys: Object.keys(r.set as object).length };
};

export class Records {
  constructor(readonly root: string, readonly city: string) {}
  private dir() { return join(this.root, this.city); }
  get(id: string): Rec | null {
    if (!/^[0-9a-f]{12}$/.test(id)) return null;
    try { return JSON.parse(readFileSync(join(this.dir(), id + '.json'), 'utf8')); } catch { return null; }
  }
  list(): Rec[] {
    let names: string[] = []; try { names = readdirSync(this.dir()); } catch { return []; }
    return names.filter((n) => /^[0-9a-f]{12}\.json$/.test(n)).map((n) => this.get(n.slice(0, 12))).filter((r): r is Rec => r !== null)
      .sort((a, b) => String(a.posted).localeCompare(String(b.posted)) || String(a.id).localeCompare(String(b.id)));
  }
  /** Check a record and keep it: [record as kept, problems]. The same record posted twice is kept once. */
  post(input: unknown, posted = new Date().toISOString()): [Rec | null, string[]] {
    if (!obj(input)) return [null, ['a record is a JSON object']];
    const r: Rec = Object.fromEntries(Object.entries(input).filter(([k]) => !STORED.has(k)));
    const bad = problems(r, this.city); if (bad.length) return [null, bad];
    const id = recordId(r), old = this.get(id); if (old) return [old, []];
    const kept = { ...r, id, posted }; mkdirSync(this.dir(), { recursive: true });
    const f = join(this.dir(), id + '.json'), tmp = f + '.' + process.pid + '.part';
    writeFileSync(tmp, JSON.stringify(kept, null, 1) + '\n'); renameSync(tmp, f);
    return [kept, []];
  }
}

/** The alternative bakes overlay.py has written for this city, over the base city served at city/. */
export class Bakes {
  private seen = new Map<string, { at: number; man: Record<string, unknown> | null }>();
  constructor(readonly root: string, readonly base: string) {}
  /** The base city's pin: its meta.json's v. */
  pin(): string | null { try { return JSON.parse(readFileSync(join(this.base, 'meta.json'), 'utf8')).v ?? null; } catch { return null; } }
  /** A bake's manifest, if it exists and is over the city served now. */
  manifest(id: string): Record<string, unknown> | null {
    if (!/^[0-9a-f]{10}$/.test(id)) return null;
    const hit = this.seen.get(id); if (hit && Date.now() - hit.at < 10000) return hit.man;
    let man: Record<string, unknown> | null = null;
    try { man = JSON.parse(readFileSync(join(this.root, id, 'manifest.json'), 'utf8')); } catch { man = null; }
    if (man && man.base !== this.pin()) man = null;   // made over another bake of the city: its tiles would not fit this one
    if (this.seen.size > 200) this.seen.clear(); this.seen.set(id, { at: Date.now(), man }); return man;
  }
  list() {
    let names: string[] = []; try { names = readdirSync(this.root).filter((n) => /^[0-9a-f]{10}$/.test(n) && statSync(join(this.root, n)).isDirectory()); } catch { return []; }
    return names.map((n) => this.manifest(n)).filter((m): m is Record<string, unknown> => m !== null)
      .map((m) => ({ bake: m.bake, base: m.base, made: m.made, records: m.records, tiles: m.tiles }));
  }
  /** Where a file of bake `id` is: `rel` under the city (g/1_2.bin, meta.json), its own if it has one, else the base's.
   *  null if there is no such bake over this city. */
  where(id: string, rel: string): string[] | null {
    if (!this.manifest(id)) return null;
    return [join(this.root, id, rel), join(this.base, rel)];
  }
}
