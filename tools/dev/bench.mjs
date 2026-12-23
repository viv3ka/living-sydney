// The page's own benchmark (?bench, web/src/engine/bench.ts) in headed Chromium, against one address or two:
//   node tools/dev/bench.mjs "http://localhost:8821/?bench" [another address] [--n 3] [--w 1600] [--h 900] [--dpr 2] [--uncapped] [--angle metal] [--text] [--shot page.png] [--out file.jsonl]
// With two addresses the runs alternate, and the medians of each and their difference are printed. --uncapped lifts the display's
// refresh limit, so a frame's interval is its cost; without it an interval is never shorter than the display's. Every run is a new
// browser with an empty cache, and waits its turn for any other run of this script on the machine. --text prints each run's whole report; --out appends the reports as lines of JSON.
import { appendFileSync, existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { launch as usual } from './browser.mjs';
/** browser.mjs's Chromium; on a Mac without the build this Playwright asks for, the newest one an earlier Playwright left. */
const cache = join(homedir(), 'Library/Caches/ms-playwright'), app = 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing';
const left = process.platform === 'darwin' && !existsSync(chromium.executablePath()) && existsSync(cache) ? readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d) && existsSync(join(cache, d, app))).sort((a, b) => +b.slice(9) - +a.slice(9))[0] : null;
const launch = (w, h, extra) => (left ? chromium.launch({ executablePath: join(cache, left, app), headless: false, args: ['--ignore-gpu-blocklist', `--window-size=${w},${h}`, ...extra] }) : usual(w, h, extra));
const urls = [], o = { n: 1, w: 1600, h: 900, dpr: 2, angle: process.platform === 'darwin' ? 'metal' : '' }, av = process.argv.slice(2);
for (let i = 0; i < av.length; i++) { const k = av[i]; if (!k.startsWith('--')) urls.push(k); else if (k === '--uncapped' || k === '--text') o[k.slice(2)] = true; else o[k.slice(2)] = av[++i]; }
if (!urls.length || urls.length > 2) { console.error('one address or two, each with ?bench'); process.exit(1); }
// One flight at a time on a machine: two at once would time each other. The lock names the process that holds it, and one left by a dead process is taken.
const LOCK = '/tmp/living-bench.lock', alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } }; let held = false;
async function lock() {
  for (let said = false; ; ) {
    try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); held = true; return; } catch (e) { if (e.code !== 'EEXIST') throw e; }
    let pid = 0; try { pid = +readFileSync(LOCK, 'utf8'); } catch { continue; } if (pid && !alive(pid)) { rmSync(LOCK, { force: true }); continue; }
    if (!said) { console.error(`waiting for another benchmark (process ${pid})`); said = true; } await new Promise((r) => setTimeout(r, 1000));
  }
}
const unlock = () => { if (held) { held = false; rmSync(LOCK, { force: true }); } }; process.on('exit', unlock); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(1));
const runs = urls.map(() => []);
async function fly(url) {
  await lock();
  const u = new URL(url); if (!u.searchParams.has('bench')) u.searchParams.set('bench', '');
  const b = await launch(+o.w, +o.h, [...(o.angle ? [`--use-angle=${o.angle}`] : []), ...(o.uncapped ? ['--disable-frame-rate-limit', '--disable-gpu-vsync'] : [])]);
  try {
    const p = await (await b.newContext({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: +o.dpr })).newPage(), errors = [];
    p.on('pageerror', (e) => errors.push(String(e))); p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); });
    await p.goto(u.href, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.bench?.report && document.querySelector('.bm'), null, { timeout: 15 * 60e3, polling: 500 });
    const r = await p.evaluate(() => lb.bench.report), text = await p.evaluate(() => lb.bench.text); if (o.shot) await p.screenshot({ path: o.shot });
    if (o.text) console.log('\n' + text + '\n'); if (errors.length) console.log(`${errors.length} errors or warnings on the page:\n  ` + [...new Set(errors)].slice(0, 8).join('\n  ')); if (o.out) appendFileSync(o.out, JSON.stringify(r) + '\n'); return r;
  } finally { await b.close(); unlock(); }
}
for (let i = 0; i < +o.n; i++) for (let k = 0; k < urls.length; k++) { runs[k].push(await fly(urls[k])); console.error(`run ${i + 1} of ${o.n}, ${urls[k]}`); }
const med = (a) => { const s = a.filter((v) => v != null).sort((x, y) => x - y); return s.length ? (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2 : null; }, sum = (x, j) => Object.values(x).reduce((s, v) => s + v[j], 0);
const lines = [['first frame, ms', (r) => r.load.firstFrame], ['loading screen lifted, ms', (r) => r.load.lifted], ['first view complete, ms', (r) => r.load.complete], ['longest task while loading, ms', (r) => r.load.longest], ['blocked while loading, ms', (r) => r.load.blocked], ['in shader calls, ms', (r) => r.load.shaderMs], ['shader programs', (r) => r.load.programs], ['requests to first view', (r) => sum(r.load.first, 0)], ['MB sent to first view', (r) => sum(r.load.first, 2) / 1000], ['MB sent in all', (r) => sum(r.load.all, 2) / 1000]];
const stop = (name, of) => [['frame p50', (s) => s.frame[0]], ['frame p95', (s) => s.frame[1]], ['frame p99', (s) => s.frame[2]], ['CPU p50', (s) => s.cpu[0]], ['CPU p95', (s) => s.cpu[1]], ['GPU p50', (s) => s.gpu?.[0]], ['GPU p95', (s) => s.gpu?.[1]], ['draws', (s) => s.draws], ['thousand triangles', (s) => s.ktris]].map(([k, f]) => [`${name}: ${k}`, (r) => f(of(r))]);
lines.push(...stop('all stops', (r) => r.overall), ...stop('in flight', (r) => r.between), ...runs[0][0].stops.flatMap((s, i) => stop(s.name, (r) => r.stops[i])));
const f = (v) => (v == null ? '–' : Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(2)).padStart(9);
console.log(`\nmedian of ${o.n}${o.uncapped ? ', uncapped' : ''}`.padEnd(46) + urls.map((_, i) => (i ? 'B' : 'A').padStart(9)).join('') + (urls[1] ? '   B less A       %   spread of A' : '     spread'));
for (const [name, get] of lines) { const v = runs.map((R) => R.map(get)), a = med(v[0]), b = v[1] && med(v[1]), s = v[0].filter((x) => x != null), range = s.length ? Math.max(...s) - Math.min(...s) : null; console.log(name.padEnd(44).slice(0, 44) + f(a) + (v[1] ? f(b) + '  ' + f(a == null || b == null ? null : b - a) + (a && b != null ? (((b - a) / a) * 100).toFixed(0) + '%' : '–').padStart(8) : '') + '  ' + f(range)); }
