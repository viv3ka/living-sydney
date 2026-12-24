/** The local server reached as the live site is, for startup.mjs and browsers.mjs: over HTTPS and HTTP/2, on a certificate of its own, at the speed asked for ('full', or '4g': 9 Mbit/s,
 *  170 ms round trip). `log` lists every request: url, when, bytes, status, encoding. Requests that match `late` are held back 1.5 s, to try what the page does when files come in another order. Start the server with TRUST_PROXY=proxy, so that each relay counts as a visitor of its own. */
import http from 'node:http'; import http2 from 'node:http2'; import net from 'node:net'; import { execFileSync } from 'node:child_process'; import { mkdtempSync, readFileSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const dir = mkdtempSync(join(tmpdir(), 'lb-start-')); execFileSync('openssl', ['req', '-x509', '-newkey', 'ec', '-pkeyopt', 'ec_paramgen_curve:prime256v1', '-nodes', '-days', '2', '-subj', '/CN=localhost', '-keyout', join(dir, 'k'), '-out', join(dir, 'c')], { stdio: 'ignore' });
const tls = { key: readFileSync(join(dir, 'k')), cert: readFileSync(join(dir, 'c')) }; rmSync(dir, { recursive: true });
/** An HTTP/2 front for the origin behind a shaped TCP relay. */
export async function relay(origin, speed = 'full', late = null) {
  const NET = { full: null, '4g': { rate: 9e6 / 8, rtt: 170 } }[speed]; if (NET === undefined) throw new Error('full or 4g');
  const visitor = Array.from({ length: 4 }, () => 1 + Math.floor(Math.random() * 250)).join('.'); // each run its own
  const agent = new http.Agent({ keepAlive: true, maxSockets: 64 }), log = [];
  const front = http2.createSecureServer({ ...tls, allowHTTP1: false }, async (q, s) => {
    const headers = Object.fromEntries(Object.entries(q.headers).filter(([k]) => !k.startsWith(':')).concat([['x-forwarded-for', visitor]])), rec = { url: q.url, t0: performance.now(), bytes: 0, status: 0, enc: '', done: 0, aborted: false }; log.push(rec);
    if (late?.test(q.url)) await new Promise((ok) => setTimeout(ok, 1500)); if (s.stream.destroyed) { rec.aborted = true; return; }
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
