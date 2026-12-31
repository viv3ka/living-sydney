// The page's own benchmark and pictures (?bench, web/src/engine/bench.ts) in headed Chromium, against any number of addresses:
//   node tools/dev/bench.mjs "http://localhost:8821/?bench=stops:3,hold:5" [more addresses] [--n 3] [--w 1600] [--h 900] [--dpr 2] [--uncapped] [--angle metal] [--text] [--shot page.png] [--out file.jsonl]
//   node tools/dev/bench.mjs --pictures "http://localhost:8821/?perf=none" "http://localhost:8821/?perf=name" [--stops 3] [--hours 13,21] [--tier high] [--fleet 300] [--dpr 1] [--out folder]
// The runs go round the addresses in turn, --n times. Each is a new browser with an empty cache, and waits for any other run of this
// script or of passes.mjs on the machine. The medians are printed with their spread (greatest less least); with two addresses, their
// difference too. --uncapped lifts the display's refresh limit. --text prints each whole report; --out appends them as lines of JSON.
// --pictures says whether two addresses draw the same: the views of the flight (the city's first --stops of them), by day and by night,
// with every clock stopped, pixel by pixel. The first address is loaded twice, for the control: the scene flickers by some pixels of its
// own. It also compares the tiles drawn, the vehicles in view and the land's heights. --out keeps the pictures. It exits with 1 when
// they differ by more than twice the control and 20 pixels.
import { appendFileSync, existsSync, readdirSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { launch as usual } from './browser.mjs';
/** browser.mjs's Chromium; on a Mac without the build this Playwright asks for, the newest one an earlier Playwright left. */
const cache = join(homedir(), 'Library/Caches/ms-playwright'), app = 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing';
const left = process.platform === 'darwin' && !existsSync(chromium.executablePath()) && existsSync(cache) ? readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d) && existsSync(join(cache, d, app))).sort((a, b) => +b.slice(9) - +a.slice(9))[0] : null;
const launch = (w, h, extra) => (left ? chromium.launch({ executablePath: join(cache, left, app), headless: false, args: ['--ignore-gpu-blocklist', `--window-size=${w},${h}`, ...extra] }) : usual(w, h, extra));
const urls = [], o = { n: 1, w: 1600, h: 900, dpr: 0, angle: process.platform === 'darwin' ? 'metal' : '', stops: 3, hours: '13,21', tier: 'high', fleet: 300 }, av = process.argv.slice(2);
for (let i = 0; i < av.length; i++) { const k = av[i]; if (!k.startsWith('--')) urls.push(k); else if (['--uncapped', '--text', '--pictures'].includes(k)) o[k.slice(2)] = true; else o[k.slice(2)] = av[++i]; }
if (!urls.length || (o.pictures && urls.length !== 2)) { console.error(o.pictures ? '--pictures takes two addresses' : 'give an address'); process.exit(2); } o.dpr = +o.dpr || (o.pictures ? 1 : 2);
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
const NET = /ERR_|Failed to load resource/;
async function open(url, bench) {
  const u = new URL(url); if (bench || !u.searchParams.has('bench')) u.searchParams.set('bench', bench ?? '');
  const b = await launch(+o.w, +o.h, ['--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', ...(o.angle ? [`--use-angle=${o.angle}`] : []), ...(o.uncapped ? ['--disable-frame-rate-limit', '--disable-gpu-vsync'] : [])]), errors = [];
  try {
    const p = await (await b.newContext({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: +o.dpr })).newPage();
    p.on('pageerror', (e) => errors.push(String(e))); p.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !/UniformsUtils: Textures of render targets/.test(m.text())) errors.push(m.text()); });
    await p.goto(u.href, { waitUntil: 'commit' }); return { b, p, errors };
  } catch (e) { await b.close(); throw e; }
}
const complain = (errors) => { if (errors.length) console.log(`${errors.length} errors or warnings on the page:\n  ` + [...new Set(errors)].slice(0, 8).join('\n  ')); };
if (o.pictures) { await pictures(); process.exit(); }

/** The pictures of one address, one after another on one page. */
async function take(url) {
  const { b, p, errors } = await open(url, `pictures,stops:${o.stops},tier:${o.tier},fleet:${o.fleet}`);
  try {
    await p.waitForFunction(() => window.lb?.bench?.phase === 'done', null, { timeout: 120e3 }); const odd = await p.evaluate(() => lb.bench.strangers()); if (odd.length) throw new Error(`${url} has no switch ${odd.join(', ')}: is the server serving an old build?`);
    // what a switch such as hold puts off until the first view is whole: the lines (in before the phase is done), then the place names and people, in a city with people's tiles
    await p.waitForFunction(() => !lb.e.city.meta.tiles.p?.length || lb.people?.schools, null, { timeout: 15e3 }).catch(() => { throw new Error(`${url}: the people or the place names never came`); });
    // and under coarseLand the whole of the land's heights, which light the far ground
    await p.waitForFunction(() => !lb.e.city.parts, null, { timeout: 60e3 }).catch(() => { throw new Error(`${url}: the whole of the land's heights never came`); });
    const names = await p.evaluate(() => lb.bench.stops.map((s) => s.name)), out = [];
    for (let i = 0; i < names.length; i++) for (const hour of o.hours.split(',').map(Number)) {
      const r = await p.evaluate(async ([i, hour]) => { const r = await lb.bench.picture(i, hour); let s = ''; for (let k = 0; k < r.px.length; k += 32768) s += String.fromCharCode(...r.px.subarray(k, k + 32768)); return { ...r, px: btoa(s) }; }, [i, hour]);
      out.push({ ...r, name: `${names[i]}, ${hour}:00`, px: Buffer.from(r.px, 'base64') });
    }
    return { out, errors };
  } finally { await b.close(); }
}
async function pictures() {
  await lock(); let A, A2, B; try { [A, A2, B] = await Promise.all([take(urls[0]), take(urls[0]), take(urls[1])]); } finally { unlock(); }
  const diff = (x, y) => { if (x.length !== y.length) return [Infinity, 255]; let n = 0, most = 0; for (let i = 0; i < x.length; i += 4) { const d = Math.max(Math.abs(x[i] - y[i]), Math.abs(x[i + 1] - y[i + 1]), Math.abs(x[i + 2] - y[i + 2])); if (d) { n++; if (d > most) most = d; } } return [n, most]; };
  if (o.out) mkdirSync(o.out, { recursive: true }); let bad = 0; console.log(`Pixels of ${A.out[0].w * A.out[0].h} that differ, and the greatest difference of 255\n${'view'.padEnd(36)}${'A to B'.padStart(16)}${'A to A again'.padStart(16)}   else`);
  A.out.forEach((a, i) => { const a2 = A2.out[i], b = B.out[i], [n, most] = diff(a.px, b.px), [c, cm] = diff(a.px, a2.px), why = []; if (n > 2 * c + 20 || (n > 20 && most > 2 * cm + 8)) why.push('PICTURE DIFFERS'); if (a.tiles !== b.tiles) why.push(`TILES DIFFER${a.tiles !== a2.tiles ? ' (and in the control)' : ''}`); if (a.land !== b.land) why.push('LAND DIFFERS'); if (a.vehicles !== b.vehicles) why.push(`vehicles ${a.vehicles}, ${b.vehicles}`); if (!a.whole || !a2.whole || !b.whole) why.push('A VIEW WAS NOT COMPLETE');
    if (why.some((w) => w === w.toUpperCase() || w.startsWith('TILES'))) bad++; console.log(a.name.padEnd(36).slice(0, 36) + `${n}, ${most}`.padStart(16) + `${c}, ${cm}`.padStart(16) + '   ' + (why.join('; ') || `the same ${a.tiles.split(' ').length} tiles, ${a.vehicles} vehicles in view`));
    if (o.out) for (const [k, s] of [['a', a], ['a-again', a2], ['b', b]]) writeFileSync(join(o.out, `${a.name.replace(/\W+/g, '-').toLowerCase()}-${k}.png`), Buffer.from(s.png.split(',')[1], 'base64')); });
  complain([...A.errors, ...A2.errors, ...B.errors].filter((e) => !NET.test(e))); console.log(bad ? `${bad} of ${A.out.length} pictures differ` : 'the same pictures'); process.exitCode = bad ? 1 : 0;
}

const runs = urls.map(() => []);
async function fly(url) {
  await lock(); let b;
  try {
    const x = await open(url), { p, errors } = x; b = x.b; await p.waitForFunction(() => window.lb?.bench?.report && document.querySelector('.bm'), null, { timeout: 15 * 60e3, polling: 500 });
    const r = await p.evaluate(() => lb.bench.report), text = await p.evaluate(() => lb.bench.text); if (o.shot) await p.screenshot({ path: o.shot });
    if (o.text) console.log('\n' + text + '\n'); complain(errors); for (const n of r.notes) console.log('note: ' + n); if (o.out) appendFileSync(o.out, JSON.stringify({ url, ...r }) + '\n'); return r;
  } finally { await b?.close(); unlock(); }
}
for (let i = 0; i < +o.n; i++) for (let k = 0; k < urls.length; k++) { runs[k].push(await fly(urls[k])); console.error(`run ${i + 1} of ${o.n}, ${urls[k]}`); }
const med = (a) => { const s = a.filter((v) => v != null).sort((x, y) => x - y); return s.length ? (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2 : null; }, sum = (x, j) => Object.values(x).reduce((s, v) => s + v[j], 0);
const lines = [['first frame, ms', (r) => r.load.firstFrame], ['loading screen lifted, ms', (r) => r.load.lifted], ['first view complete, ms', (r) => r.load.complete], ['longest task while loading, ms', (r) => r.load.longest], ['blocked while loading, ms', (r) => r.load.blocked], ['in shader calls, ms', (r) => r.load.shaderMs], ['shader programs', (r) => r.load.programs], ['requests to first view', (r) => sum(r.load.first, 0)], ['MB sent to first view', (r) => sum(r.load.first, 2) / 1000], ['MB sent in all', (r) => sum(r.load.all, 2) / 1000]];
const stop = (name, of) => [['interval p50', (s) => s.frame[0]], ['interval p95', (s) => s.frame[1]], ['interval p99', (s) => s.frame[2]], ['full speed', (s) => s.flat], ['CPU p50', (s) => s.cpu[0]], ['CPU p95', (s) => s.cpu[1]], ['GPU p50', (s) => s.gpu?.[0]], ['GPU p95', (s) => s.gpu?.[1]], ['draws', (s) => s.draws], ['thousand triangles', (s) => s.ktris]].map(([k, f]) => [`${name}: ${k}`, (r) => f(of(r))]);
lines.push(...stop('all stops', (r) => r.overall), ...stop('in flight', (r) => r.between), ...runs[0][0].stops.flatMap((s, i) => stop(s.name, (r) => r.stops[i])));
const f = (v) => (v == null ? '–' : Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(2)).padStart(9);
const two = urls.length === 2; if (urls.length > 2) urls.forEach((u, i) => console.log(`${'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i]}  ${u}`));
console.log(`\nmedian of ${o.n}${o.uncapped ? ', uncapped' : ''}`.padEnd(45) + urls.map((_, i) => 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i].padStart(9) + '   spread').join('') + (two ? '   B less A        %' : ''));
for (const [name, get] of lines) { const v = runs.map((R) => R.map(get)), m = v.map(med), range = v.map((x) => { const s = x.filter((y) => y != null); return s.length ? Math.max(...s) - Math.min(...s) : null; }); console.log(name.padEnd(44).slice(0, 44) + m.map((x, i) => f(x) + f(range[i])).join('') + (two ? '  ' + f(m[0] == null || m[1] == null ? null : m[1] - m[0]) + (m[0] && m[1] != null ? (((m[1] - m[0]) / m[0]) * 100).toFixed(0) + '%' : '–').padStart(9) : '')); }
