import { GraffitiSource } from './core/graffiti.ts';
import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { createReadStream, readFileSync, statSync, type Stats } from 'node:fs';
import { appendFile, readFile, stat as fileStat } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import { brotliCompress, brotliCompressSync, constants, gunzip, gzip, gzipSync } from 'node:zlib';
import { promisify } from 'node:util';
import type { Entity } from '../../shared/model.ts';
import { Busy, BodyCache, clientKey, Gate, RateLimiter } from './core/guard.ts';
import { installLog } from './core/log.ts';
import { startWatchdog } from './core/watchdog.ts';
import { Streams } from './core/stream.ts';
import { Db } from './core/db.ts';
import { Corrections } from './core/corrections.ts';
import { loadEnv } from './core/env.ts';
import { licenseLink, licenseNotice } from './core/license.ts';
import { loadAdapters, loadRegistry, registries } from './core/load.ts';
import { DIST, PUBLIC, dataDir } from './core/paths.ts';
import { Runner } from './core/runtime.ts';
import { Store } from './core/store.ts';
import { userAgent } from './core/http.ts';
import { withdrawnSources } from './core/withdrawn.ts';
import { Intelligence } from './intel/engine.ts';
import { PERIOD, presentHour } from './movement/hour.ts';
import { ships } from './adapters/sea/_ships.ts';
import { CITY, DEFAULT_CITY } from '../../shared/city.ts';

loadEnv(); installLog(); startWatchdog();
const gz = promisify(gzip), ungz = promisify(gunzip), br = promisify(brotliCompress);
const PORT = +(process.env.PORT ?? 8787), HOST = process.env.HOST ?? '0.0.0.0';
const DATA = dataDir();
const FRAME_HOURS = +(process.env.FRAME_HOURS ?? 48), EVENT_DAYS = +(process.env.EVENT_DAYS ?? 30), FRAME_MS = 15000;

const store = new Store(), withdrawn = withdrawnSources();
let db: Db | null = null;
try { const d = new Db(join(DATA, 'living.db'), withdrawn); try { d.claim(CITY.id, DEFAULT_CITY); } catch (e) { d.close(); throw e; } db = d; } catch (e) { console.error('history disabled:', e); }
// corrections (docs/CORRECTIONS.md): the one thing visitors may write, and only when asked for
let corrections: Corrections | null = null;
if (process.env.CORRECTIONS === 'on') try { corrections = new Corrections(join(DATA, 'corrections.db'), CITY.bounds); console.log('corrections are open: /api/corrections'); } catch (e) { console.error('corrections disabled:', e); }
const registry = loadRegistry();
const skip = (process.env.DISABLE_ADAPTERS ?? '').split(',').filter(Boolean).map((s) => new RegExp(s.trim()));
// a misspelt id would leave a source showing that was asked to go; .env is shared, so another city's source is no mistake
if (withdrawn.size) { const known = new Set(registries().flatMap((c) => loadRegistry(c)).map((r) => r.id)); for (const id of withdrawn) if (known.has(id)) console.log(`withdrawn: ${id} is neither called nor served, live or from history`); else console.error(`WITHDRAW_SOURCES names ${id}, which is no source in any registry: nothing was withdrawn by it`); }
const adapters = (await loadAdapters()).filter((a) => !skip.some((r) => r.test(a.id)));
const runners = adapters.map((a) => new Runner(a, store, db));
console.log(`${CITY.name}: ${adapters.length} adapters, ${registry.length} registry records`);
// moving things first, everything else staggered so start-up is gentle on everyone
const startPolling = () => runners.sort((a, b) => a.adapter.intervalMs - b.adapter.intervalMs).forEach((r, i) => r.start(Math.min(i * 220, 20000)));
for (const a of adapters) if (!registry.some((r) => r.id === a.id)) console.warn(`adapter ${a.id} has no registry record`);

const intel = new Intelligence(store, db);
const present = presentHour(store, db); // the env reading `movement` (server/src/movement/hour.ts, workstream L)
const seen = new Map<string, string>();
const safe = (name: string, fn: () => void) => () => { try { fn(); } catch (e) { console.error(`${name}:`, e); } };
const timers = [
  setInterval(safe('flush', () => store.flush()), 1000),
  setInterval(safe('sweep', () => { store.sweep(); runners.forEach((r) => r.checkStale()); }), 10000),
  setInterval(safe('frame', () => db?.writeFrame(store)), FRAME_MS),
  setInterval(safe('events', () => db?.writeEvents(store, seen)), 60000),
  setInterval(safe('prune', () => db?.prune(FRAME_HOURS, EVENT_DAYS)), 15 * 60e3),
  setInterval(safe('intel', () => intel.tick()), 20000),
  ...(present ? [setInterval(safe('movement', () => present.tick()), PERIOD)] : []),
];
setTimeout(safe('intel', () => intel.tick()), 15000);

// ---------------------------------------------------------------- protection
const TRUST = process.env.TRUST_PROXY ?? '';
const limiter = new RateLimiter(), heavy = new Gate(2, 12), relay = new Gate(4, 24), blocks = new BodyCache(24e6);
setInterval(() => limiter.prune(), 60000);
const streams = new Streams(store, +(process.env.MAX_CLIENTS ?? 400), +(process.env.MAX_STREAMS_PER_IP ?? 8));
const tally = { req: 0, limited: 0, err: 0 };
/** [tokens per second, burst] per visitor. Sized so an enthusiastic person never notices. */
const LIMITS = { tiles: [60, 2500], /* the page's own scripts, apart from the tiles, so that a visitor who has flown far is never refused them */ assets: [20, 400], page: [5, 60], api: [3, 40], history: [2, 30], lookup: [0.5, 12], stream: [0.2, 12], corrections: [0.5, 20], bench: [0.05, 6] } as const;
const allow = (k: string, c: keyof typeof LIMITS) => limiter.take(c + k, LIMITS[c][0], LIMITS[c][1]);
const tooMany = (res: ServerResponse, s = 10) => { tally.limited++; res.writeHead(429, { 'retry-after': String(s), 'cache-control': 'no-store', 'content-type': 'application/json' }).end('{"error":"slow down"}'); };
setInterval(() => { const ok = runners.filter((r) => r.health.state === 'ok').length; console.log(`status viewers=${streams.size} peak=${streams.peak} sources=${ok}/${runners.filter((r) => r.health.state !== 'dormant').length} entities=${store.entities.size} events=${store.events.size} req=${tally.req} limited=${tally.limited} err=${tally.err} streamMB=${(streams.sent / 1e6).toFixed(1)} rss=${Math.round(process.memoryUsage().rss / 1e6)}MB`); tally.req = tally.limited = tally.err = 0; streams.sent = 0; streams.peak = streams.size; }, 10 * 60e3);

// ---------------------------------------------------------------- http
const MIME: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.m4a': 'audio/mp4', '.woff2': 'font/woff2', '.bin': 'application/octet-stream', '.ico': 'image/x-icon', '.webmanifest': 'application/manifest+json',
};
const graffiti = new GraffitiSource(CITY.id, process.env.WIKI_URL || undefined, process.env.WIKI_PUBLIC_URL || undefined);
function send(req: IncomingMessage, res: ServerResponse, body: unknown, status = 200, cache = 'no-store') {
  const s = Buffer.from(JSON.stringify(body)), gz = s.length > 1200 && /\bgzip\b/.test(String(req.headers['accept-encoding'] ?? ''));
  res.writeHead(status, { 'content-type': 'application/json', 'cache-control': cache, 'x-content-type-options': 'nosniff', ...(gz ? { 'content-encoding': 'gzip' } : {}) });
  res.end(gz ? gzipSync(s, { level: 5 }) : s);
}
const PUB = PUBLIC;
/** Files never change under a running server, so their stats (and brotli of small text) are cached. */
const stats = new Map<string, Stats | null>(); const brs = new Map<string, Buffer>(); const tiles = new BodyCache(+(process.env.TILE_CACHE_MB ?? 96) * 1e6);
const stat = (p: string) => { let x = stats.get(p); if (x === undefined) { try { x = statSync(p); if (!x.isFile()) x = null; } catch { x = null; } if (stats.size > 80000) stats.clear(); stats.set(p, x); } return x; };
const SECURITY = { 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin', 'permissions-policy': 'camera=(), microphone=(), geolocation=(self)', 'x-frame-options': 'SAMEORIGIN' };
const CSP = "default-src 'self'; script-src 'self' https://static.cloudflareinsights.com; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; font-src 'self' data:; connect-src 'self' https://cloudflareinsights.com; frame-ancestors 'self'; base-uri 'none'; form-action 'none'";
/** Absolute URLs for link previews need the public address. */
const PUBLIC_URL = (process.env.PUBLIC_URL ?? '').replace(/\/+$/, '');
/** Brotli of a city's file, for a browser that takes it: the .br that tools/brotli-city.mjs left beside the .gz and as old as it; or, for the few large files the
 *  page starts with in a city that has none, one made here the first time it is asked for (that request goes out as gzip). */
const made = new Map<string, Buffer | null>(), START = /^city\/(\w+\.json|shore\.bin)$/;
function brotli(f: string, rel: string, st: Stats): { path?: string; body?: Buffer; size: number } | null {
  const b = stat(f + '.br'); if (b && Math.floor(b.mtimeMs / 1000) === Math.floor(st.mtimeMs / 1000)) return { path: f + '.br', size: b.size };
  if (!START.test(rel)) return null; const m = made.get(f); if (m) return { body: m, size: m.length };
  if (m === undefined) { made.set(f, null); void readFile(f + '.gz').then((x) => ungz(x)).then((x) => br(x, { params: { [constants.BROTLI_PARAM_QUALITY]: 10, [constants.BROTLI_PARAM_SIZE_HINT]: x.length } })).then((x) => { if (x.length < st.size) made.set(f, x); }).catch((e) => console.warn('brotli', rel, e)); }
  return null;
}
/** The baked city's version, height grid, whether it has trees.json and, if its heights are in parts too, how coarse the first are, for the page to ask for its start-up files at once (web/src/engine/heights.ts, cityStart). */
function cityStart() { try { const m = JSON.parse(readFileSync(join(PUB, 'city/meta.json'), 'utf8')); return `${encodeURIComponent(m.v ?? m.built)},${m.gw},${m.gh},${m.trees === true ? 1 : 0}${m.heights ? ',' + m.heights : ''}`; } catch { return ''; } }
/** The baked city's version as it goes into an address, once asked for. */
let cityV: string | null = null;
/** The page's switches (web/src/engine/flags.ts) that change what it asks for first, and their defaults there: the page's head names those files, so that they are on their way before any script has come. */
const PAGE = { start: false, metav: true, brotli: true, coarseLand: false } as const;
const pages = new Map<string, Buffer>();
function index(req: IncomingMessage, res: ServerResponse, u: URL) {
  const perf = (u.searchParams.get('perf') ?? '').split(',').map((s) => s.trim()), on = (k: keyof typeof PAGE) => (perf.includes('-' + k) || perf.includes(k + ':false') ? false : perf.some((p) => p === k || p.startsWith(k + ':')) ? true : perf.includes('none') ? false : PAGE[k]);
  const key = [on('start'), on('metav'), on('brotli'), on('coarseLand')].join(); let indexHtml = pages.get(key);
  if (!indexHtml) {
    const c = cityStart(), v = c.split(',')[0], pre = (f: string) => `<link rel="preload" href="city/${f}" as="fetch">`, e = on('brotli') ? '' : '&amp;e=gzip';
    let html = readFileSync(join(DIST, 'index.html'), 'utf8').replaceAll('%PUBLIC_URL%', PUBLIC_URL).replaceAll('%CITY_START%', c);
    if (c) html = html.replace(pre('meta.json'), (on('metav') ? pre('meta.json?v=' + v) : pre('meta.json')) + (on('start') ? pre(`${on('coarseLand') && c.split(',')[4] ? 'height4' : 'height'}.bin?v=${v}${e}`) + pre(`shore.bin?v=${v}${e}`) : ''));
    pages.set(key, (indexHtml = Buffer.from(html)));
  }
  res.writeHead(200, { ...SECURITY, 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache', 'content-security-policy': CSP, 'content-length': String(indexHtml.length) }); res.end(req.method === 'HEAD' ? undefined : indexHtml);
}
function file(req: IncomingMessage, res: ServerResponse, u: URL) {
  let rel = ''; try { rel = normalize(decodeURIComponent(u.pathname)).replace(/^([/\\])+/, ''); } catch { res.writeHead(400).end(); return; }
  if (rel.includes('\0') || rel.split(/[/\\]/).includes('..')) { res.writeHead(400).end(); return; }
  const city = rel.startsWith('city/'), key = clientKey(req, TRUST); if (!allow(key, city ? 'tiles' : rel.startsWith('assets/') ? 'assets' : 'page')) return tooMany(res);
  if (rel === '' || rel === 'index.html') return stat(join(DIST, 'index.html')) ? index(req, res, u) : void res.writeHead(503, { 'content-type': 'text/plain' }).end('not built yet: npm run build');
  for (const root of city ? [PUB] : [DIST]) for (const enc of ['gzip', ''] as const) {
    const f = join(root, rel), z = enc ? f + '.gz' : f; if (!z.startsWith(root)) continue; const gzs = stat(z); if (!gzs) continue;
    const takes = enc && city && u.searchParams.get('e') !== 'gzip' && /\bbr\b/.test(String(req.headers['accept-encoding'] ?? '')), b = takes ? brotli(f, rel, gzs) : null, p = b?.path ?? z, st = b ? { size: b.size, mtimeMs: gzs.mtimeMs } : gzs;
    const tag = `"${st.size.toString(36)}-${Math.round(st.mtimeMs).toString(36)}${b ? '-br' : ''}"`, versioned = rel.startsWith('assets/') || (city && u.searchParams.has('v') && (rel !== 'city/meta.json' || u.searchParams.get('v') === decodeURIComponent((cityV ??= cityStart().split(',')[0]))));
    const head: Record<string, string> = { ...SECURITY, 'content-type': MIME[extname(f)] ?? 'application/octet-stream', etag: tag, 'accept-ranges': 'none', 'cache-control': versioned ? 'public, max-age=31536000, immutable' : rel === 'city/meta.json' ? 'public, max-age=60, must-revalidate' : 'public, max-age=3600' };
    if (req.headers['if-none-match'] === tag) { res.writeHead(304, head).end(); return; }
    if (!enc && /\.(js|css|svg|json|webmanifest)$/.test(f) && st.size < 3e6 && /\bbr\b/.test(String(req.headers['accept-encoding'] ?? ''))) { let b = brs.get(p); if (!b) brs.set(p, (b = brotliCompressSync(readFileSync(p), { params: { [constants.BROTLI_PARAM_QUALITY]: 9 } }))); res.writeHead(200, { ...head, 'content-encoding': 'br', vary: 'accept-encoding', 'content-length': String(b.length) }); res.end(req.method === 'HEAD' ? undefined : b); return; }
    // video needs ranges for Safari
    const m = /^bytes=(\d+)-(\d*)$/.exec(String(req.headers.range ?? '')); if (!enc && m && extname(f) === '.mp4') { const a = +m[1], z = Math.min(m[2] ? +m[2] : st.size - 1, st.size - 1); if (a > z) { res.writeHead(416, { 'content-range': `bytes */${st.size}` }).end(); return; } res.writeHead(206, { ...head, 'accept-ranges': 'bytes', 'content-range': `bytes ${a}-${z}/${st.size}`, 'content-length': String(z - a + 1) }); if (req.method === 'HEAD') res.end(); else pipe(createReadStream(p, { start: a, end: z }), res); return; }
    res.writeHead(200, { ...head, ...(extname(f) === '.mp4' ? { 'accept-ranges': 'bytes' } : {}), ...(enc ? { 'content-encoding': b ? 'br' : 'gzip' } : {}), ...(enc && city ? { vary: 'accept-encoding' } : {}), 'content-length': String(st.size) }); if (req.method === 'HEAD') { res.end(); return; }
    if (b?.body) { res.end(b.body); return; }
    // small files go out from memory in one write, which is several times cheaper than a file stream under load
    if (st.size <= 400e3) { let b = tiles.get(p); if (b) { res.end(b); return; } const slot = p; readFile(slot).then((x) => { tiles.set(slot, x); res.end(x); }, () => res.destroy()); return; }
    pipe(createReadStream(p), res); return;
  }
  res.writeHead(404, { ...SECURITY, 'content-type': 'text/plain', 'cache-control': city ? 'public, max-age=60' : 'no-store' }).end('not found');
}
function pipe(s: ReturnType<typeof createReadStream>, res: ServerResponse) { s.on('error', () => res.destroy()); res.on('close', () => s.destroy()); s.pipe(res); }

/** Small response cache shared by every client so on-demand lookups never multiply upstream traffic. */
const memo = new Map<string, { at: number; v: Promise<unknown> }>();
function cached<T>(key: string, ttl: number, fn: () => Promise<T>): Promise<T> {
  const m = memo.get(key); if (m && Date.now() - m.at < ttl) return m.v as Promise<T>;
  const v = fn(); memo.delete(key); memo.set(key, { at: Date.now(), v }); v.catch(() => memo.delete(key));
  while (memo.size > 160) memo.delete(memo.keys().next().value!);
  return v;
}
let predictBudget = 3; setInterval(() => { predictBudget = Math.min(3, predictBudget + 1); }, 20000);

const num = (v: string | null, d: number) => { const n = Number(v); return v && Number.isFinite(n) ? n : d; };
async function api(req: IncomingMessage, res: ServerResponse, u: URL) {
  const q = u.searchParams;
  const key = clientKey(req, TRUST), P = u.pathname, cls = P === '/api/stream' ? 'stream' : P.startsWith('/api/history/') || P === '/api/snapshot' ? 'history' : P === '/api/predictions' || P === '/api/img' ? 'lookup' : 'api';
  if (P !== '/api/health' && !allow(key, cls)) return tooMany(res);
  if (P === '/api/corrections') {
    if (!corrections) return send(req, res, { error: 'not found' }, 404);
    if (req.method === 'POST' && !allow(key, 'corrections')) return tooMany(res);
    return corrections.handle(req, res, u);
  }
  if (P === '/api/bench') return bench(req, res, key);
  const license = licenseLink(P); if (license) res.setHeader('link', license);
  switch (u.pathname) {
    case '/api/license': res.writeHead(200, { ...SECURITY, 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'public, max-age=3600' }).end(licenseNotice(CITY.name, process.env.AIRCRAFT_PROVIDER, FRAME_HOURS)); return;
    case '/api/stream': if (streams.open(req, res, key) === 'full') tooMany(res, 30); return;
    case '/api/snapshot': { const raw = streams.snapshot().raw; return body(res, await cachedBody('snap', 2000, () => gz(raw, { level: 4 })), 'no-store'); }
    case '/api/health': {
      const up = runners.filter((r) => r.health.state === 'ok').length;
      return send(req, res, { ok: up > 0, sources: { ok: up, total: runners.length }, entities: store.entities.size, events: store.events.size, viewers: streams.size, uptimeS: Math.round(process.uptime()), rssMb: Math.round(process.memoryUsage().rss / 1e6) });
    }
    case '/api/sources': {
      return body(res, await cachedBody('sources', 10000, () => {
        const past = new Map((db?.health() ?? []).map((h) => [h.id, h]));
        return gz(JSON.stringify(registry.map((r) => { const h = store.health.get(r.id), p = past.get(r.id); return { ...r, health: h ?? null, lastSuccess: h?.lastSuccess ?? p?.last_success ?? null, reliability: p && p.ok + p.fail ? p.ok / (p.ok + p.fail) : null }; })));
      }), 'public, max-age=10');
    }
    case '/api/graffiti': return send(req, res, await graffiti.walls(), 200, 'public, max-age=60');
    case '/api/near': {
      const lat = num(q.get('lat'), NaN), lon = num(q.get('lon'), NaN), r = Math.min(num(q.get('r'), 800), 5000);
      if (!Number.isFinite(lat) || !Number.isFinite(lon)) return send(req, res, { error: 'lat, lon required' }, 400);
      return send(req, res, { entities: store.entityIndex.near(lat, lon, r).slice(0, 60).map((x) => ({ ...x.v, d: Math.round(x.d) })), events: store.eventIndex.near(lat, lon, r).slice(0, 60).map((x) => ({ ...x.v, d: Math.round(x.d) })) });
    }
    case '/api/history/range': return send(req, res, db ? { ...db.range(), ...(withdrawn.size ? { without: [...withdrawn].sort().join('.') } : {}), density: await cached('density', 60000, async () => db!.density()) } : { from: 0, to: 0, frames: 0, density: [] });
    case '/api/history/block': {
      // whole five-minute blocks: identical for everyone, so the CDN and a small cache absorb replays
      const b = num(q.get('b'), NaN), end = (b + 1) * 300e3; if (!db || !Number.isInteger(b) || b < 5e6 || b > 2e7) return send(req, res, { error: 'bad block' }, 400);
      const closed = end < Date.now() - 20e3, k = `b${b}${closed ? '' : ':' + Math.floor(Date.now() / 15000)}`; let out = blocks.get(k);
      if (!out) { out = await heavy.run(async () => { const hit = blocks.get(k); if (hit) return hit; const f = db!.block(b); return gz('[' + f.map((x) => `{"t":${x.t * 1000},"rows":${x.rows}}`).join(',') + ']', { level: 5 }); }); blocks.set(k, out); }
      return body(res, out, closed ? 'public, max-age=86400' : 'public, max-age=10');
    }
    case '/api/history/context': {
      const t = Math.floor(num(q.get('t'), Date.now()) / 300e3) * 300e3;
      return body(res, await cachedBody('ctx' + t, 60000, () => heavy.run(() => gz(JSON.stringify({ env: db?.envAt(t) ?? [], events: [], obs: db?.obsBetween(t - 3600e3, t + 300e3) ?? [] })))), 'public, max-age=60');
    }
    case '/api/predictions': {
      const id = q.get('stop') ?? '';
      if (!/^[\w.-]{1,40}$/.test(id)) return send(req, res, { error: 'bad stop' }, 400);
      const r = runners.find((x) => x.adapter.id === 'mbta-vehicles'); if (!r) return send(req, res, []);
      const hit = memo.get('p:' + id);
      if (!(hit && Date.now() - hit.at < 25000) && predictBudget <= 0) return send(req, res, { error: 'busy' }, 429);
      const { stopPredictions } = await import('./adapters/transit/_predictions.ts');
      return send(req, res, await cached('p:' + id, 25000, () => { predictBudget--; return stopPredictions(r.ctx, id); }));
    }
    case '/api/img': return image(req, res, q);
    case '/api/ship': {
      // answered from what the lookup adapter already holds: a viewer's click never reaches Wikimedia
      const id = q.get('q') ?? ''; if (!/^Q\d{1,12}$/.test(id)) return send(req, res, { error: 'bad id' }, 400);
      const s = ships.get(id); return s ? send(req, res, s, 200, 'public, max-age=3600') : send(req, res, { error: 'not found' }, 404, 'public, max-age=60');
    }
  }
  send(req, res, { error: 'not found' }, 404);
}

// Reports of the benchmark (web/src/engine/bench.ts), kept only where BENCH=on: a line of JSON each in bench.jsonl, until that is full.
const BENCH = process.env.BENCH === 'on', BENCH_FILE = join(DATA, 'bench.jsonl'), BENCH_BODY = 16e3, BENCH_MAX = 4e6;
async function bench(req: IncomingMessage, res: ServerResponse, key: string) {
  if (!BENCH) return send(req, res, { error: 'not found' }, 404);
  const size = await fileStat(BENCH_FILE).then((s) => s.size, () => 0);
  if (req.method !== 'POST') { res.writeHead(200, { ...SECURITY, 'content-type': 'application/x-ndjson; charset=utf-8', 'cache-control': 'no-store' }).end(size ? await readFile(BENCH_FILE) : ''); return; }
  if (!allow(key, 'bench')) return tooMany(res, 20);
  // as corrections do, so that no page on another site can write here
  if (!/^application\/json\b/i.test(String(req.headers['content-type'] ?? ''))) return send(req, res, { error: 'send application/json' }, 415);
  if (Number(req.headers['content-length'] ?? 0) > BENCH_BODY) { req.resume(); return send(req, res, { error: 'too large' }, 413); }
  const parts: Buffer[] = []; let n = 0; for await (const c of req) { n += (c as Buffer).length; if (n > BENCH_BODY) { res.writeHead(413, { connection: 'close' }).end(); return; } parts.push(c as Buffer); }
  let sent: any; try { sent = JSON.parse(Buffer.concat(parts).toString('utf8')); } catch { return send(req, res, { error: 'not JSON' }, 400); }
  if (sent?.v !== 1 || !Array.isArray(sent.stops) || !sent.load || typeof sent.load !== 'object') return send(req, res, { error: 'not a report' }, 400);
  if (size + n > BENCH_MAX) return send(req, res, { error: 'full' }, 507);
  await appendFile(BENCH_FILE, JSON.stringify({ received: new Date().toISOString(), ...sent }) + '\n'); send(req, res, { ok: true });
}

const cachedBody = (k: string, ttl: number, fn: () => Promise<Buffer>) => cached('body:' + k, ttl, fn);
const body = (res: ServerResponse, b: Buffer, cache: string) => { res.writeHead(200, { ...SECURITY, 'content-type': 'application/json', 'content-encoding': 'gzip', 'content-length': String(b.length), 'cache-control': cache }); res.end(b); };

/** Image relay for radar frames, cameras and ships' photos. Only URLs that live data or a ship's record already references are allowed. */
async function image(req: IncomingMessage, res: ServerResponse, q: URLSearchParams) {
  const url = q.get('u') ?? '';
  if (!allowedImage(url)) return send(req, res, { error: 'not allowed' }, 403);
  try {
    const { type, body } = await cached('i:' + url, 60000, () => relay.run(async () => {
      const r = await fetch(url, { signal: AbortSignal.timeout(15000), headers: { 'user-agent': userAgent() }, redirect: 'error' });
      const type = r.headers.get('content-type') ?? '';
      if (!r.ok || !/^image\/(png|jpe?g|gif|webp)/.test(type)) throw new Error('upstream ' + r.status);
      const body = Buffer.from(await r.arrayBuffer()); if (body.length > 6e6) throw new Error('too large');
      return { type, body };
    }));
    res.writeHead(200, { 'content-type': type, 'cache-control': 'public, max-age=60', 'x-content-type-options': 'nosniff' }).end(body);
  } catch { res.writeHead(502).end(); }
}
let imgAt = 0, imgSet = new Set<string>(), imgPrefix: string[] = [];
function allowedImage(url: string) {
  if (!url.startsWith('https://')) return false;
  if (Date.now() - imgAt > 15000) {
    imgAt = Date.now(); imgSet = new Set(); imgPrefix = [];
    for (const e of store.entities.values() as Iterable<Entity>) if (typeof e.props.image === 'string') imgSet.add(e.props.image);
    const r: any = store.envs.get('radar')?.value;
    if (r) { if (r.url) imgSet.add(r.url); for (const f of r.frames ?? []) if (f.url) imgSet.add(f.url); for (const u of [r.template, r.url, ...(r.frames ?? []).map((f: any) => f.url)]) { const i = typeof u === 'string' ? u.indexOf('{') : -1; if (i > 12) imgPrefix.push(u.slice(0, i)); } }
  }
  return imgSet.has(url) || ships.isPhoto(url) || imgPrefix.some((p) => url.startsWith(p) && !url.includes('..'));
}

const server = createServer({ keepAliveTimeout: 65000, headersTimeout: 15000, requestTimeout: 20000, maxHeaderSize: 16384 }, (req, res) => {
  tally.req++; let u: URL; try { u = new URL(req.url ?? '/', 'http://x'); } catch { res.writeHead(400).end(); return; }
  // everything is read-only but corrections, when they are open, and the benchmark's reports, where they are kept
  const writes = req.method === 'POST' && ((corrections !== null && u.pathname === '/api/corrections') || (BENCH && u.pathname === '/api/bench'));
  if (req.method !== 'GET' && req.method !== 'HEAD' && !writes) { res.writeHead(405).end(); return; }
  const fail = (e: unknown) => { if (e instanceof Busy) return res.headersSent ? void res.destroy() : tooMany(res, 5); tally.err++; console.error(u.pathname, e); if (!res.headersSent) send(req, res, { error: 'internal' }, 500); else res.destroy(); };
  if (u.pathname.startsWith('/api/')) api(req, res, u).catch(fail); else try { file(req, res, u); } catch (e) { fail(e); }
});
server.maxConnections = +(process.env.MAX_CONNECTIONS ?? 2000); server.on('clientError', (_e, sock) => { if (sock.writable) sock.end('HTTP/1.1 400 Bad Request\r\nconnection: close\r\n\r\n'); });
// own the port before polling: a second copy must never query every source twice
server.on('error', (e) => { console.error('cannot serve:', e); process.exit(1); });
server.listen(PORT, HOST, () => { console.log(`${CITY.name} server on http://localhost:${PORT}`); startPolling(); });

process.on('unhandledRejection', (e) => console.error('unhandled', e));
let faults = 0; setInterval(() => { faults = 0; }, 60000).unref();
process.on('uncaughtException', (e) => { console.error('uncaught', e); if (++faults > 20) process.exit(1); }); // repeated faults: let the supervisor start clean
let closing = false;
for (const s of ['SIGINT', 'SIGTERM'] as const) process.on(s, () => {
  if (closing) process.exit(0); closing = true;
  runners.forEach((r) => r.stop()); timers.forEach(clearInterval);
  safe('final', () => { db?.writeEvents(store, seen); db?.close(); corrections?.close(); })();
  streams.closeAll(); server.closeIdleConnections(); server.close(() => process.exit(0)); setTimeout(() => process.exit(0), 1500);
});
