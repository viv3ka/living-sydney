import { plain, type AdapterContext } from '../../core/adapter.ts';
import type { ShipInfo } from '../../../../shared/model.ts';

export type { ShipInfo };

/** A ship an AIS feed named. The key is the IMO number when there is a valid one, else the MMSI with the name. */
export interface Want { key: string; imo?: number; mmsi?: string; name?: string }

/** An IMO ship number is seven digits, the last a check digit (weights 7 to 2 on the first six). */
export function validImo(n: unknown): boolean {
  const s = String(n ?? ''); if (!/^[1-9]\d{6}$/.test(s)) return false;
  let t = 0; for (let i = 0; i < 6; i++) t += +s[i] * (7 - i);
  return t % 10 === +s[6];
}
const PREFIX = /^(?:m\/?[vsty]|s\/?[svy]|m\/?ts|r\/?v|f\/?v|p\/?v|t\/?s|sts|hsc|hmas|hmnzs|hms|usns|uscgc|adv|nuship)\s+/;
/** A ship's name reduced for comparison: no prefix (MV, SY, HMAS…), no trailing "(ship, 1949)", no accents, case or punctuation. */
export const norm = (s: unknown) => String(s ?? '').toLowerCase().replace(/ø/g, 'o').replace(/æ/g, 'ae').replace(/ß/g, 'ss').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
  .replace(/\s*\([^)]*\)\s*$/, '').trim().replace(PREFIX, '').replace(/[^a-z0-9]/g, '');
/** A valid IMO number names a hull for life. An MMSI is reassigned when a ship changes flag, so it counts only with the name. */
export function shipKey(imo: unknown, mmsi: unknown, name: unknown): string | undefined {
  if (validImo(imo)) return 'imo:' + imo;
  const m = String(mmsi ?? ''), n = norm(name);
  return /^[2-7]\d{8}$/.test(m) && n.length >= 3 ? `mmsi:${m}:${n}` : undefined;
}

// ---- Wikidata records ------------------------------------------------------------------------

interface Snak { datavalue?: { value: any } }
interface Claim { mainsnak: Snak; rank?: 'preferred' | 'normal' | 'deprecated'; qualifiers?: Record<string, Snak[]> }
export interface WdItem {
  id: string;
  labels?: Record<string, { value: string }>;
  descriptions?: Record<string, { value: string }>;
  aliases?: Record<string, { value: string }[]>;
  claims?: Record<string, Claim[]>;
  sitelinks?: Record<string, { title: string; url?: string }>;
}
const live = (e: WdItem, p: string) => (e.claims?.[p] ?? []).filter((c) => c.rank !== 'deprecated' && c.mainsnak?.datavalue?.value != null);
/** Every value a record states for a property, deprecated ones left out. */
export const values = (e: WdItem, p: string): any[] => live(e, p).map((c) => c.mainsnak.datavalue!.value);
const year = (v: any) => /^[+-]?(\d{1,4})-/.exec(String(v?.time ?? ''))?.[1];
/** The value to believe: preferred over normal, current over ended, the latest start. */
export function best(e: WdItem, p: string): any {
  const l = live(e, p), pref = l.filter((c) => c.rank === 'preferred'), pool = pref.length ? pref : l, open = pool.filter((c) => !c.qualifiers?.P582?.length);
  const start = (c: Claim) => +(year(c.qualifiers?.P580?.[0]?.datavalue?.value) ?? 0);
  return (open.length ? open : pool).map((c, i) => [c, i] as const).sort((a, b) => start(a[0]) - start(b[0]) || a[1] - b[1]).at(-1)?.[0].mainsnak.datavalue!.value;
}
/** The English label, or the label for every language. */
export const label = (e: WdItem) => e.labels?.en?.value ?? e.labels?.mul?.value;
const names = (e: WdItem) => [label(e), ...['en', 'mul'].flatMap((l) => (e.aliases?.[l] ?? []).map((a) => a.value)), ...values(e, 'P1448').map((v) => v?.text)].filter(Boolean) as string[];

/** The record for a ship: the one carrying its IMO number, or failing that its MMSI and its name (and no other IMO number).
 *  Where several qualify, the one with an English article, then the fullest. */
export function match(w: Want, items: WdItem[]): WdItem | undefined {
  const imo = w.imo && validImo(w.imo) ? String(w.imo) : '', n = norm(w.name);
  const byImo = imo ? items.filter((e) => values(e, 'P458').map(String).includes(imo)) : [];
  const byMmsi = w.mmsi && n ? items.filter((e) => values(e, 'P587').map(String).includes(w.mmsi!) && names(e).some((x) => norm(x) === n)
    && !(imo && values(e, 'P458').length && !values(e, 'P458').map(String).includes(imo))) : [];
  const weight = (e: WdItem) => (e.sitelinks?.enwiki ? 1000 : 0) + Object.keys(e.claims ?? {}).length;
  return (byImo.length ? byImo : byMmsi).sort((a, b) => weight(b) - weight(a))[0];
}

/** Items named by the facts below, whose labels the panel needs. */
const ITEMS = ['P31', 'P289', 'P176', 'P1071', 'P8047', 'P17', 'P532', 'P504', 'P137', 'P127', 'P138'];
export const refs = (e: WdItem): string[] => ITEMS.map((p) => best(e, p)?.id).filter((q): q is string => /^Q\d+$/.test(q ?? ''));
/** Too general to be worth a row: ship, watercraft, vessel, boat. */
const PLAIN = new Set(['Q11446', 'Q1229765', 'Q35872', 'Q2235308']);
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const n0 = new Intl.NumberFormat('en'), n1 = new Intl.NumberFormat('en', { maximumFractionDigits: 1 });
const UNIT = 'http://www.wikidata.org/entity/';
/** A quantity in metres or tonnes, from whichever of those units (or feet) the record uses; nothing for any other unit. */
function measure(e: WdItem, p: string, units: Record<string, number>): number | undefined {
  const v = best(e, p), f = units[String(v?.unit ?? '').replace(UNIT, '')], n = Number(v?.amount) * (f ?? NaN);
  return n > 0 ? n : undefined;
}
const METRES = { Q11573: 1, Q3710: 0.3048 }, TONNES = { Q191118: 1 };

/** The rows of the panel, in the order a reader wants them. */
export function facts(e: WdItem, labels: Map<string, string>, w: Want): [string, string][] {
  const out: [string, string][] = [], add = (k: string, v: unknown) => { if (v != null && v !== '' && !out.some(([a]) => a === k)) out.push([k, String(v)]); };
  const lab = (p: string) => { const q = best(e, p)?.id; return q ? labels.get(q) : undefined; };
  const listed = label(e), renamed = !!listed && !!norm(w.name) && !/^(IMO \d{7}|Q\d+)$/.test(listed) && norm(listed) !== norm(w.name);
  if (renamed) add('Listed as', listed);
  const type = best(e, 'P31')?.id; if (type && !PLAIN.has(type) && labels.get(type)) add('Type', cap(labels.get(type)!));
  add('Class', lab('P289'));
  const built = year(best(e, 'P571')), service = year(best(e, 'P729'));
  add('Built', built); if (service && service !== built) add(built ? 'In service' : 'In service from', service);
  add('Builder', lab('P176') ?? lab('P1071'));
  // a record under an earlier name may predate a sale: its flag, ports and owners could be another owner's, so only the hull's facts stay
  if (!renamed) {
    add('Flag', lab('P8047')); if (!lab('P8047')) add('Country', lab('P17'));
    const reg = lab('P532'), home = lab('P504');
    add('Port of registry', reg); if (home !== reg) add('Home port', home);
    const op = lab('P137'), own = lab('P127');
    add('Operator', op); if (own !== op) add('Owner', own);
  }
  const gt = Number(best(e, 'P1093')?.amount); if (gt > 0) add('Gross tonnage', n0.format(gt));
  const dwt = measure(e, 'P4519', TONNES); if (dwt) add('Deadweight', `${n0.format(Math.round(dwt))} t`);
  const len = measure(e, 'P2043', METRES), beam = measure(e, 'P2049', METRES), draught = measure(e, 'P2262', METRES);
  add('Size', [len && `${n1.format(len)} m long`, beam && `${n1.format(beam)} m beam`, draught && `${n1.format(draught)} m draught`].filter(Boolean).join(', '));
  if (!renamed) add('Named after', lab('P138'));
  const imo = w.imo && validImo(w.imo) ? w.imo : values(e, 'P458').map(String).find(validImo);
  add('IMO', imo); add('MMSI', w.mmsi);
  // a call sign goes with the flag, so a record under an earlier name may hold an old one
  const call = best(e, 'P2317'); if (!renamed && typeof call === 'string' && /^[A-Z0-9]{3,8}$/.test(call)) add('Call sign', call);
  return out;
}

/** The opening of an article, cut at a sentence. */
export function opening(s: unknown, max = 600): string | undefined {
  const t = String(s ?? '').replace(/\s+/g, ' ').trim(); if (!t) return;
  if (t.length <= max) return t;
  const cut = t.slice(0, max), end = Math.max(cut.lastIndexOf('. '), cut.lastIndexOf('.” '));
  return end > 80 ? cut.slice(0, end + 1) : cut.trimEnd() + '…';
}
/** Who made a photo, from a Commons field: the text as given when it is short, as a name is; else the name inside the credit
 *  template some photographers fill the field with (a vCard's name, or the first link to a user page, Flickr profile or Wikidata
 *  person), with the © the template asks for; failing those, its first sentence. */
export function author(html: unknown): string | undefined {
  const all = plain(html, 2000).replace(/&copy;/g, '©'); if (!all) return;
  if (all.length <= 60) return all;
  const h = String(html), inner = /class="[^"]*\bfn\b[^"]*"[^>]*>([\s\S]*?)<\/(?:span|bdi|div|td)>/i.exec(h)?.[1]
    ?? /<a\b[^>]*href="[^"]*(?:\/wiki\/User:|flickr\.com\/(?:people|photos)\/|wikidata\.org\/wiki\/Q\d)[^"]*"[^>]*>([\s\S]*?)<\/a>/i.exec(h)?.[1], name = plain(inner, 60);
  if (name) return all.includes('© ' + name) ? '© ' + name : name;
  return /^(.{3,60}?)[.;]\s/.exec(all)?.[1] ?? plain(all, 60);
}
/** A Commons file's author and licence for its caption; nothing for a file without a licence. */
export function credit(meta: Record<string, { value?: unknown }> | undefined): string | undefined {
  const lic = plain(meta?.LicenseShortName?.value, 40); if (!lic) return;
  const who = author(meta?.Artist?.value) || author(meta?.Credit?.value) || 'Wikimedia Commons';
  return `${who}, ${lic}`;
}

/** A sailing ship's rig, from what its record calls it ("three-masted iron-hulled barque"): one of those models.ts can draw. */
export function rigOf(s: ShipInfo | undefined): string | undefined {
  const t = `${s?.facts.find(([k]) => k === 'Type')?.[1] ?? ''} ${s?.about ?? ''} ${s?.topic ? '' : s?.summary ?? ''}`.toLowerCase();
  return /\b(barquentine|barque|brigantine|brig|schooner|full-rigged ship)\b/.exec(t)?.[1]?.replace('full-rigged ship', 'ship');
}

/** Whether a record says more than the panel already does: a photo, an article, or two facts beyond the ship's own numbers. */
export const worth = (s: ShipInfo) => !!(s.photo || s.summary || s.facts.filter(([k]) => !['IMO', 'MMSI', 'Call sign', 'Listed as'].includes(k)).length >= 2);

export function infoFor(e: WdItem, labels: Map<string, string>, w: Want, wiki?: { summary?: string; topic?: string }, photo?: ShipInfo['photo'], t = Date.now()): ShipInfo {
  const title = e.sitelinks?.enwiki?.title, cat = values(e, 'P373')[0], dnv = values(e, 'P5006').map(String).find((x) => /^\d{1,9}$/.test(x));
  return {
    q: e.id, name: label(e) && !/^(IMO \d{7}|Q\d+)$/.test(label(e)!) ? label(e)! : String(w.name ?? ''),
    about: e.descriptions?.en?.value ? cap(e.descriptions.en.value) : undefined, summary: opening(wiki?.summary), topic: wiki?.summary ? wiki.topic : undefined,
    article: title ? e.sitelinks!.enwiki.url ?? 'https://en.wikipedia.org/wiki/' + encodeURIComponent(title.replace(/ /g, '_')) : undefined,
    photo, commons: typeof cat === 'string' ? 'https://commons.wikimedia.org/wiki/Category:' + encodeURIComponent(cat.replace(/ /g, '_')) : undefined,
    register: dnv ? 'https://vesselregister.dnv.com/vesselregister/details/' + dnv : undefined,
    facts: facts(e, labels, w), t,
  };
}

// ---- lookups ---------------------------------------------------------------------------------

const WD = 'https://www.wikidata.org/w/api.php?format=json&formatversion=2&';
const WP = 'https://en.wikipedia.org/w/api.php?format=json&formatversion=2&';
const WC = 'https://commons.wikimedia.org/w/api.php?format=json&formatversion=2&';
const enc = encodeURIComponent;
const chunk = <T>(l: T[], n: number) => Array.from({ length: Math.ceil(l.length / n) }, (_, i) => l.slice(i * n, i * n + n));
const pause = (ms: number, signal: AbortSignal) => new Promise<void>((r) => { const t = setTimeout(r, ms); signal.addEventListener('abort', () => { clearTimeout(t); r(); }, { once: true }); });
/** Wikimedia allows a client that gives no contact details 10 requests a minute from one address, across all its sites, and one
 *  that does (USER_AGENT with a URL or an email address) 200. Both cities share the server's address, and wikipedia-edits spends
 *  one a minute in each, so without contact details this asks once every 20 s: 8 a minute in all. */
export const spacing = (ua = process.env.USER_AGENT ?? '') => (/https?:\/\/|@/.test(ua) ? 1e3 : 20e3);
let last = 0;
async function call(ctx: AdapterContext, url: string): Promise<any> {
  await pause(Math.max(0, last + spacing() - Date.now()), ctx.signal); last = Date.now();
  const d = await ctx.json(url, { timeoutMs: 20e3, maxBytes: 4e6 });
  if (d?.error) throw new Error(`${new URL(url).host}: ${String(d.error.code ?? d.error.info ?? 'error').slice(0, 80)}`);
  return d;
}
async function items(ctx: AdapterContext, ids: string[], props: string): Promise<WdItem[]> {
  const out: WdItem[] = [];
  for (const c of chunk([...new Set(ids)], 50)) {
    const d = await call(ctx, `${WD}action=wbgetentities&ids=${c.join('|')}&props=${props}&languages=en|mul&sitefilter=enwiki`);
    for (const e of Object.values<any>(d.entities ?? {})) if (e && !('missing' in e) && /^Q\d+$/.test(e.id)) out.push(e);
  }
  return out;
}
/** Search terms for a batch, as few requests as the search's 300-character limit allows: the IMO number where there is one,
 *  else the MMSI (which counts only with the name). */
export function searches(wants: Want[]): string[] {
  const terms = [...new Set(wants.map((w) => (w.imo && validImo(w.imo) ? `P458=${w.imo}` : w.mmsi && norm(w.name) ? `P587=${w.mmsi}` : '')).filter(Boolean))];
  const out: string[] = []; let cur: string[] = [];
  for (const t of terms) { if (cur.length && `haswbstatement:${[...cur, t].join('|')}`.length > 290) { out.push(`haswbstatement:${cur.join('|')}`); cur = []; } cur.push(t); }
  if (cur.length) out.push(`haswbstatement:${cur.join('|')}`);
  return out;
}
const fileKey = (s: string) => { const t = s.replace(/^File:/i, '').replace(/_/g, ' ').trim(); return 'File:' + t.charAt(0).toUpperCase() + t.slice(1); };

/** A photo from a ship's Commons category when its record names none: the first in the category, or in the ship's own
 *  subcategory (an IMO category usually holds one per name the ship has borne). */
async function fromCategory(ctx: AdapterContext, cat: string, ...called: (string | undefined)[]): Promise<string | undefined> {
  const want = called.map(norm).filter(Boolean); let c = cat;
  for (let depth = 0; depth < 2; depth++) {
    let d: any; try { d = await call(ctx, `${WC}action=query&list=categorymembers&cmtype=file|subcat&cmlimit=40&cmtitle=${enc('Category:' + c)}`); } catch (x) { if (ctx.signal.aborted) throw x; return; } // a photo is optional
    const m: { ns: number; title: string }[] = d.query?.categorymembers ?? [];
    const f = m.find((x) => x.ns === 6 && /\.(jpe?g|png|webp)$/i.test(x.title)); if (f) return f.title;
    const subs = m.filter((x) => x.ns === 14), s = subs.find((x) => want.includes(norm(x.title.replace(/^Category:/, '')))) ?? (subs.length === 1 ? subs[0] : undefined);
    if (!s) return; c = s.title.replace(/^Category:/, '');
  }
}

/** Look a batch of ships up: about six requests for forty ships, and one or two more for each photo found by browsing Commons. */
export async function lookup(ctx: AdapterContext, wants: Want[]): Promise<Map<string, ShipInfo>> {
  const out = new Map<string, ShipInfo>(), qs = new Set<string>();
  for (const s of searches(wants)) for (const r of (await call(ctx, `${WD}action=query&list=search&srlimit=50&srprop=&srsearch=${enc(s)}`)).query?.search ?? []) if (/^Q\d+$/.test(r.title)) qs.add(r.title);
  if (!qs.size) return out;
  const found = await items(ctx, [...qs], 'labels|descriptions|aliases|claims|sitelinks/urls'), chosen = new Map<string, WdItem>();
  for (const w of wants) { const e = match(w, found); if (e) chosen.set(w.key, e); }
  if (!chosen.size) return out;
  const ships = [...new Map([...chosen.values()].map((e) => [e.id, e])).values()];
  const labels = new Map((await items(ctx, ships.flatMap(refs), 'labels')).map((e) => [e.id, label(e) ?? ''] as const).filter(([, l]) => l));

  // English Wikipedia: opening sentences and the article's own (free) image
  const wiki = new Map<string, { summary?: string; image?: string; topic?: string }>();
  for (const c of chunk([...new Set(ships.map((e) => e.sitelinks?.enwiki?.title).filter(Boolean) as string[])], 20)) {
    const d = await call(ctx, `${WP}action=query&redirects=1&prop=extracts|pageimages&exintro=1&explaintext=1&exsentences=3&exlimit=20&piprop=name&titles=${enc(c.join('|'))}`), q = d.query ?? {};
    const norms = new Map<string, string>((q.normalized ?? []).map((x: any) => [x.from, x.to])), redirs = new Map<string, string>((q.redirects ?? []).map((x: any) => [x.from, x.to]));
    const pages = new Map<string, any>((q.pages ?? []).map((p: any) => [p.title, p]));
    for (const t of c) {
      let k = norms.get(t) ?? t; const own = k; for (let i = 0; i < 3 && redirs.has(k); i++) k = redirs.get(k)!;
      // a ship without an article of its own redirects to its class's or its owner's: say which article the text is from
      const p = pages.get(k); if (p && !p.missing) wiki.set(t, { summary: p.extract, image: p.pageimage, topic: k !== own ? k : undefined });
    }
  }

  // photos: the record's image, else its own article's (an article about its class shows a sister ship), else one from the
  // ship's Commons category
  const file = new Map<string, string>();
  for (const e of ships) {
    const w = e.sitelinks?.enwiki ? wiki.get(e.sitelinks.enwiki.title) : undefined, named = values(e, 'P18')[0] ?? (w?.topic ? undefined : w?.image);
    const cat = values(e, 'P373')[0], f = named ?? (typeof cat === 'string' ? await fromCategory(ctx, cat, label(e), ...wants.filter((x) => chosen.get(x.key) === e).map((x) => x.name)) : undefined);
    if (typeof f === 'string') file.set(e.id, fileKey(f));
  }
  const photos = new Map<string, ShipInfo['photo']>();
  for (const c of chunk([...new Set(file.values())], 50)) {
    const d = await call(ctx, `${WC}action=query&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=640&iiextmetadatafilter=Artist|Credit|LicenseShortName&titles=${enc(c.join('|'))}`);
    for (const p of d.query?.pages ?? []) {
      const ii = p.imageinfo?.[0], src = String(ii?.thumburl ?? '').replace(/\?.*$/, ''), who = credit(ii?.extmetadata);
      if (/^https:\/\/[\w.-]+\.wikimedia\.org\//.test(src) && who && ii?.descriptionurl) photos.set(fileKey(p.title), { src, page: String(ii.descriptionurl), credit: who });
    }
  }

  const now = Date.now();
  for (const w of wants) {
    const e = chosen.get(w.key); if (!e) continue;
    try { const s = infoFor(e, labels, w, e.sitelinks?.enwiki ? wiki.get(e.sitelinks.enwiki.title) : undefined, photos.get(file.get(e.id) ?? ''), now); if (worth(s)) out.set(w.key, s); }
    catch (x) { ctx.log(`${e.id}: ${(x as Error).message}`); }
  }
  return out;
}

// ---- the register ----------------------------------------------------------------------------

const HIT = 21 * 864e5, MISS = 4 * 864e5, KEEP = 150 * 864e5;
/** Records made before this revision are looked up again (still served meanwhile). 2: photo credits name the photographer. */
const REV = 2;
interface Seen { q?: string; t: number; v?: number }
const due = (f: Seen | undefined, now = Date.now()) => !f || now - f.t > (f.q ? HIT : MISS) || (!!f.q && f.v !== REV);
/** Which ships have a record, shared by the AIS feeds (which ask) and the lookup adapter (which answers). Kept in the
 *  adapter's cache, so a restart neither forgets nor asks again. */
export class Register {
  private index = new Map<string, Seen>();
  private info = new Map<string, ShipInfo>();
  private srcs = new Set<string>();
  private wanted = new Map<string, Want>();
  private ctx?: AdapterContext;

  /** The ship's Wikidata item if it has one; otherwise it is queued to be looked up. */
  ask(imo: unknown, mmsi: unknown, name: unknown): string | undefined {
    const key = shipKey(imo, mmsi, name); if (!key) return;
    const f = this.index.get(key);
    if (due(f) && !this.wanted.has(key)) {
      this.wanted.set(key, { key, imo: validImo(imo) ? Number(imo) : undefined, mmsi: /^\d{9}$/.test(String(mmsi ?? '')) ? String(mmsi) : undefined, name: name ? String(name) : undefined });
      if (this.wanted.size > 600) this.wanted.delete(this.wanted.keys().next().value!);
    }
    return f?.q;
  }
  attach(ctx: AdapterContext) {
    if (this.ctx) return; this.ctx = ctx; const now = Date.now();
    for (const [k, v] of ctx.cacheGet<[string, Seen][]>('index') ?? []) if (now - v.t < KEEP) this.index.set(k, v);
    // a viewer may still hold a record from before a restart, so its photo must stay servable
    for (const q of new Set([...this.index.values()].map((v) => v.q).filter(Boolean) as string[])) this.get(q);
  }
  /** Up to `n` ships due a lookup. */
  next(n: number): Want[] {
    const out: Want[] = [], now = Date.now();
    for (const [k, w] of this.wanted) {
      if (!due(this.index.get(k), now)) { this.wanted.delete(k); continue; }
      out.push(w); if (out.length >= n) break;
    }
    return out;
  }
  record(batch: Want[], found: Map<string, ShipInfo>) {
    const now = Date.now();
    for (const w of batch) { const s = found.get(w.key); this.index.set(w.key, { q: s?.q, t: now, v: REV }); this.wanted.delete(w.key); if (s) { this.keep(s); this.ctx?.cacheSet('q:' + s.q, s, KEEP); } }
    for (const [k, v] of this.index) if (now - v.t > KEEP) this.index.delete(k);
    this.ctx?.cacheSet('index', [...this.index], KEEP);
  }
  private keep(s: ShipInfo) {
    this.info.delete(s.q); this.info.set(s.q, s); if (s.photo) this.srcs.add(s.photo.src);
    if (this.info.size > 1500) { const old = this.info.keys().next().value!; this.info.delete(old); }
  }
  /** A ship's record, from memory or the cache. */
  get(q: string): ShipInfo | undefined {
    let s = this.info.get(q); if (s) return s;
    s = this.ctx?.cacheGet<ShipInfo>('q:' + q); if (s?.q === q) { this.keep(s); return s; }
  }
  /** Whether a photo address came from a record (the image relay serves only those). */
  isPhoto(url: string) { return this.srcs.has(url); }
  get pending() { return this.wanted.size; }
}
export const ships = new Register();
