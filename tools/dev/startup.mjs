/**
 * Cold-start timing, one or more variants of the page against each other:
 *   node tools/dev/startup.mjs [--net=full|4g] [--runs=5] [--cpu=1] [--until=complete] [--w=1600 --h=900 --dpr=1] [--url=http://localhost:8822/] [--json=file] [variant ...]
 * far: every far tile in view built, so that no hole shows; holes: how many were not when the drawing lifted; stopped: downloads given up; gap: the longest wait between two frames, once
 * they have begun, whatever caused it; after, blockedAfter, gapAfter: the longest task, the blocking and the longest wait
 * once it has lifted, for which run --until=settled.
 * lost: waits between frames of 80 ms or more, less 50 ms each, summed: unlike the long tasks it counts work done in a promise's callback. cold,
 * late: programs linked after the first frame, and after the lift; wait: ms in the calls that compile, link and ask after programs, since the first frame.
 * The server must be started with TRUST_PROXY=proxy, so that each run counts as a visitor of its own: a run asks for some 950 files, and its limit on one
 * visitor (2,500 at once, 60 a second after) otherwise refuses tiles from the third run on, which the page asks for again 2 s later.
 * A variant is a query string ("perf=none"; "" is the page as it is) or name=url for another server. Runs are interleaved, each in a
 * fresh browser with an empty cache, and medians are printed, in milliseconds from the page's first byte. The page is reached as the live site is, over HTTP/2, through a
 * relay in this process: Chromium's own throttle does not reach a worker's requests, so the relay shapes the one connection
 * (4g: 9 Mbit/s, 170 ms round trip; full: neither). Each run ends at --until: lift (the
 * loading drawing goes), complete (the first view is whole), exact (and all of the land's heights are in: later than that only under coarseLand) or settled (the opening flight is over and all is in). --cpu=4 slows the page's main thread fourfold, and not its workers.
 */
import http from 'node:http'; import http2 from 'node:http2'; import net from 'node:net'; import { execFileSync } from 'node:child_process'; import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
import { existsSync, readdirSync } from 'node:fs'; import { homedir } from 'node:os'; import { chromium } from 'playwright'; import { launch as shared } from './browser.mjs';
/** On a Mac, Chromium through Metal as Chrome itself draws (browser.mjs asks for GL), in whichever build Playwright has here if not its own (or LB_CHROME). */
const mac = process.platform === 'darwin', cache = join(homedir(), 'Library/Caches/ms-playwright'), builds = mac && existsSync(cache) ? readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d)).sort((a, b) => +b.slice(9) - +a.slice(9)).map((d) => join(cache, d, 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing')).filter(existsSync) : [];
const launch = (w, h) => (mac ? chromium.launch({ headless: false, executablePath: process.env.LB_CHROME ?? (existsSync(chromium.executablePath()) ? undefined : builds[0]), args: ['--use-angle=metal', '--disable-backgrounding-occluded-windows', `--window-size=${w},${h}`] }) : shared(w, h));
const opt = { net: 'full', runs: '5', cpu: '1', until: 'complete', w: '1600', h: '900', dpr: '1', url: 'http://localhost:8822/', json: '' }, vars = [];
for (const a of process.argv.slice(2)) { const m = /^--(\w+)=(.*)$/.exec(a); if (m) opt[m[1]] = m[2]; else vars.push(a); } if (!vars.length) vars.push('');
const NET = { full: null, '4g': { rate: 9e6 / 8, rtt: 170 } }[opt.net]; if (NET === undefined) throw new Error('--net=full or 4g');
const dir = mkdtempSync(join(tmpdir(), 'lb-start-')); execFileSync('openssl', ['req', '-x509', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:prime256v1', '-nodes', '-days', '2', '-subj', '/CN=localhost', '-keyout', join(dir, 'k'), '-out', join(dir, 'c')], { stdio: 'ignore' });
const tls = { key: readFileSync(join(dir, 'k')), cert: readFileSync(join(dir, 'c')) }; rmSync(dir, { recursive: true });
/** An HTTP/2 front for the origin behind a shaped TCP relay. */
async function relay(origin) {
  const visitor = Array.from({ length: 4 }, () => 1 + Math.floor(Math.random() * 250)).join('.'); // each run its own
  const agent = new http.Agent({ keepAlive: true, maxSockets: 64 }), log = [];
  const front = http2.createSecureServer({ ...tls, allowHTTP1: false }, (q, s) => {
    const headers = Object.fromEntries(Object.entries(q.headers).filter(([k]) => !k.startsWith(':')).concat([['x-forwarded-for', visitor]])), rec = { url: q.url, t0: performance.now(), bytes: 0, status: 0, enc: '', done: 0, aborted: false }; log.push(rec);
    const up = http.request(new URL(q.url, origin), { method: q.method, agent, headers }, (r) => { const h = { ...r.headers }; for (const k of ['connection', 'keep-alive', 'transfer-encoding']) delete h[k]; rec.enc = h['content-encoding'] ?? ''; rec.status = r.statusCode; if (s.stream.destroyed) return void r.destroy(); s.writeHead(r.statusCode, h); r.on('data', (b) => { rec.bytes += b.length; }); r.pipe(s); });
    up.on('error', () => s.stream.destroyed || s.stream.close()); s.on('close', () => { rec.done = performance.now(); rec.aborted = !s.writableFinished; up.destroy(); }); s.on('error', () => {}); q.pipe(up);
  }); front.on('sessionError', () => {}); front.on('error', () => {}); await new Promise((r) => front.listen(0, '127.0.0.1', r));
  let free = 0; // when the shared downlink is next idle
  const pipe = net.createServer({ noDelay: true }, (a) => {
    const b = net.connect({ port: front.address().port, host: '127.0.0.1', noDelay: true }), end = () => { a.destroy(); b.destroy(); }; for (const x of [a, b]) { x.on('error', end); x.on('close', end); }
    if (!NET) { a.pipe(b); b.pipe(a); return; }
    // each way a queue of [due, bytes] let out strictly in order: timers of their own could pass one another and break the stream
    const line = (to, sent) => { const q = []; let t = null; const go = () => { t = null; while (q.length && q[0][0] <= performance.now() + 0.5) { const [, c] = q.shift(); if (to.writable) to.write(c); sent?.(c.length); } if (q.length) t = setTimeout(go, Math.max(1, q[0][0] - performance.now())); }; return (due, c) => { q.push([due, c]); t ??= setTimeout(go, Math.max(0, due - performance.now())); }; };
    let held = 0; const up = line(b), down = line(a, (n) => { held -= n; if (held < room / 2) b.resume(); }), room = NET.rate * (NET.rtt / 1000) + 128e3;
    a.on('data', (d) => up(performance.now() + NET.rtt / 2, d));
    b.on('data', (d) => { held += d.length; if (held > room) b.pause(); for (let o = 0; o < d.length; o += 8192) { const c = d.subarray(o, o + 8192); free = Math.max(free, performance.now()) + (c.length / NET.rate) * 1000; down(free + NET.rtt / 2, c); } });
  }); await new Promise((r) => pipe.listen(0, '127.0.0.1', r)); return { port: pipe.address().port, log, close: () => { pipe.close(); front.close(); agent.destroy(); } };
}
/** In the page before any of its code: first draw to the canvas, loading drawing's end, long tasks, shader programs and the time spent waiting on them. */
const probe = () => {
  const S = (window.__s = { long: [], programs: 0, linkMs: 0, links: [], first: 0, lift: 0, tiles: 0, land: 0, complete: 0, settled: 0, exact: 0, far: 0, holes: 0, gone: 0, gaps: [], last: 0, wait: 0 }), P = WebGL2RenderingContext.prototype, now = () => performance.now(); let bound = null;
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) S.long.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); } catch { /* none */ }
  const bf = P.bindFramebuffer; P.bindFramebuffer = function (t, f) { if (t !== this.READ_FRAMEBUFFER) bound = f; return bf.call(this, t, f); };
  for (const k of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) { const f = P[k]; P[k] = function (...a) { if (!S.first && !bound) S.first = now(); return f.apply(this, a); }; }
  for (const k of ['linkProgram', 'getProgramParameter', 'getProgramInfoLog', 'getShaderInfoLog', 'getActiveUniform', 'getUniformLocation', 'getAttribLocation', 'compileShader']) { const f = P[k]; P[k] = function (...a) { const t = now(), r = f.apply(this, a), d = now() - t; S.linkMs += d; if (S.first) S.wait += d; if (k === 'linkProgram') { S.programs++; S.links.push(Math.round(t)); } return r; }; }
  const look = () => { const n0 = now(); if (S.first && S.last && n0 - S.last > 80) S.gaps.push([Math.round(S.last), Math.round(n0 - S.last), window.lb?.e?.city?.inflight ?? -1]); S.last = n0; const c = window.lb?.e?.city, b = document.querySelector('.boot'); if (!S.lift && document.readyState !== 'loading' && (!b || b.classList.contains('out'))) S.lift = now(); if (c) { const n = c.stats(); if (!S.land && c.built > 0) S.land = now(); S.gone = c.stopped ?? 0; const bare = [...c.tiles.values()].filter((t) => (t.kind === 'f' || t.kind === 'l') && t.state !== 2 && c.frame - t.used < 3).length; if (!S.far && c.built > 0 && !bare) S.far = now(); if (S.lift && !S.lifted) { S.lifted = 1; S.holes = bare; } if (!S.complete && c.loadedOnce) S.complete = now(); if (!S.exact && S.complete && c.landed && !c.parts) S.exact = now(); if (S.lift && !S.settled && now() - S.lift > 7500 && c.pending === 0 && n.queue === 0) S.settled = now(); S.tiles = n.tiles; } requestAnimationFrame(look); }; requestAnimationFrame(look);
};
async function run(v) {
  const m = /^\w+=(https?:.*)$/.exec(v), at = new URL(m ? m[1] : opt.url), R = await relay(at.origin), b = await launch(+opt.w, +opt.h);
  try {
    const c = await b.newContext({ viewport: { width: +opt.w, height: +opt.h }, deviceScaleFactor: +opt.dpr, ignoreHTTPSErrors: true }), p = await c.newPage(), errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (x) => x.type() === 'error' && errs.push(x.text()));
    await p.addInitScript(probe); if (+opt.cpu > 1) await (await c.newCDPSession(p)).send('Emulation.setCPUThrottlingRate', { rate: +opt.cpu }); const t0 = performance.now(); await p.goto(`https://localhost:${R.port}${at.pathname}${m ? at.search : v ? '?' + v : ''}`, { waitUntil: 'commit', timeout: 120000 });
    await p.waitForFunction((k) => window.__s?.[k], opt.until, { timeout: 90000, polling: 250 }); const s = await p.evaluate(() => ({ ...window.__s, t0: performance.getEntriesByType('navigation')[0].responseStart, diag: window.lb.e.diag() }));
    for (const k of ['first', 'land', 'far', 'lift', 'complete', 'exact', 'settled']) if (s[k]) s[k] -= s.t0; // from the page's first byte: a fresh browser's connection takes anything up to 0.6 s
    const to = s.lift + s.t0, post = s.long.filter(([t]) => t >= s.lift + s.t0), L = R.log.map((r) => ({ url: r.url, from: Math.round(r.t0 - t0), to: r.done ? Math.round(r.done - t0) : null, bytes: r.bytes, status: r.status, enc: r.enc, aborted: r.aborted })), pre = s.long.filter(([t]) => t < to);
    return { first: s.first, land: s.land, far: s.far, holes: s.holes, stopped: s.gone, lift: s.lift, complete: s.complete, exact: s.exact, settled: s.settled, gap: Math.max(0, ...s.gaps.filter(([t]) => t < to).map((x) => x[1])), gapAfter: Math.max(0, ...s.gaps.filter(([t]) => t >= to).map((x) => x[1])), gaps: s.gaps, t0: s.t0, longest: Math.max(0, ...pre.map((x) => x[1])), blocked: pre.reduce((a, x) => a + Math.max(0, x[1] - 50), 0), after: Math.max(0, ...post.map((x) => x[1])), blockedAfter: post.reduce((a, x) => a + Math.max(0, x[1] - 50), 0), programs: s.programs, late: s.links.filter((t) => t > to).length, glMs: s.linkMs, wait: s.wait, cold: s.links.filter((t) => t > s.first + s.t0).length, lost: s.gaps.reduce((a, x) => a + x[1] - 50, 0), refused: L.filter((r) => r.status === 429).length, requests: L.length, mb: L.reduce((a, r) => a + r.bytes, 0) / 1e6, tiles: s.tiles, log: L, long: s.long, diag: s.diag, errs };
  } finally { await b.close(); R.close(); }
}
const out = vars.map(() => []), med = (a) => { const s = [...a].sort((x, y) => x - y), n = s.length; return n % 2 ? s[n >> 1] : (s[n / 2 - 1] + s[n / 2]) / 2; };
for (let i = 0; i < +opt.runs; i++) for (let k = 0; k < vars.length; k++) { const j = (k + i) % vars.length; try { const r = await run(vars[j]); out[j].push(r); if (r.refused) console.log(`${r.refused} requests refused: the server takes all the runs for one visitor; start it with TRUST_PROXY=proxy`); if (r.errs.length) console.log('errors', vars[j], [...new Set(r.errs)].slice(0, 4)); } catch (e) { console.log('failed', vars[j], String(e).slice(0, 300)); } }
const K = ['first', 'land', 'far', 'lift', 'holes', 'complete', 'exact', 'settled', 'gap', 'gapAfter', 'longest', 'blocked', 'after', 'blockedAfter', 'lost', 'programs', 'cold', 'late', 'glMs', 'wait', 'stopped', 'refused', 'requests', 'mb', 'tiles'];
console.log(`${opt.net} cpu/${opt.cpu} ${opt.w}x${opt.h}@${opt.dpr}, median of ${opt.runs} (least to most)`); console.log('variant'.padEnd(34) + K.map((k) => k.padStart(17)).join(''));
for (const [j, v] of vars.entries()) if (out[j].length) console.log((v.replace(/https?:\/\//, '') || 'default').replace(/^perf=/, '').slice(0, 33).padEnd(34) + K.map((k) => { const a = out[j].map((r) => r[k]), f = (x) => (k === 'mb' ? x.toFixed(1) : String(Math.round(x))); return `${f(med(a))} (${f(Math.min(...a))}-${f(Math.max(...a))})`.padStart(17); }).join(''));
console.log(out.flat()[0]?.diag ?? ''); if (opt.json) writeFileSync(opt.json, JSON.stringify(Object.fromEntries(vars.map((v, j) => [v || 'default', out[j]]))));
process.exit(0);
