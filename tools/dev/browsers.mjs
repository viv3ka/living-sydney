/**
 * The same page in WebKit, Firefox and Chromium, one against another:
 *   node tools/dev/browsers.mjs [http://localhost:8822/] [--browsers=chromium,webkit,firefox] [--perf=""] [--net=full|4g] [--late=height4] [--stops=3] [--hours=13,21] [--out=folder] [--json=file]
 * --perf is a list of ?perf values parted by spaces ("none start,early"; "default" is the page as it is). Each browser starts afresh with an empty cache and reaches the server over HTTPS and HTTP/2
 * (relay.mjs), as visitors do: over plain HTTP some do not ask for Brotli. For each it reports errors and warnings, requests that failed, how the tiles and heights came (encoding), tiles that failed in
 * the workers, and, against the first browser, whether the same tiles are drawn, the land is the same, and how far the pictures differ (?bench=pictures: clocks stopped, tier high).
 * Then it flies through three of the city's views on the ordinary page (tier as it guesses), so that downloads are stopped and workers used as they would be, and reports the same.
 * On this Mac Playwright's WebKit falls from 60 frames a second to 5 some 30 s after it starts, on any page, a bare WebGL one too: its frame rate, and the tier the page then picks, say nothing after that.
 * --late holds back by 1.5 s every file whose address matches, so that things arrive in another order; what is drawn in the end must not change.
 * WebKit is Playwright's (or any earlier Playwright's here), which is not Safari itself but its engine. Firefox is Playwright's, or else the ordinary one in /Applications, spoken to over WebDriver
 * BiDi in a profile of its own that is deleted after. Start the server with TRUST_PROXY=proxy.
 */
import { spawn } from 'node:child_process'; import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'; import { homedir, tmpdir } from 'node:os'; import { join } from 'node:path'; import { chromium, firefox, webkit } from 'playwright'; import { relay } from './relay.mjs'; import { turn } from './turn.mjs';
const opt = { browsers: 'chromium,webkit,firefox', perf: 'default', net: 'full', late: '', stops: '3', hours: '13,21', out: '', json: '' }, args = process.argv.slice(2), base = args.find((a) => !a.startsWith('--')) ?? 'http://localhost:8822/'; for (const a of args) { const m = /^--(\w+)=(.*)$/.exec(a); if (m) opt[m[1]] = m[2]; }
const W = 1600, H = 900, cache = join(homedir(), 'Library/Caches/ms-playwright'), sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** Playwright's own build, else the newest one an earlier Playwright left. */
const build = (type, name, rest) => { if (existsSync(type.executablePath())) return undefined; const d = existsSync(cache) ? readdirSync(cache).filter((d) => new RegExp(`^${name}-\\d+$`).test(d) && existsSync(join(cache, d, rest))).sort((a, b) => +b.split('-')[1] - +a.split('-')[1])[0] : null; return d ? join(cache, d, rest) : null; };
async function viaPlaywright(type, o) {
  const b = await type.launch({ headless: false, ...o }), p = await (await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, ignoreHTTPSErrors: true })).newPage(), said = []; p.on('pageerror', (e) => said.push('error: ' + (e.stack ?? e))); p.on('console', (m) => { if (['error', 'warning'].includes(m.type())) said.push(m.type() + ': ' + m.text()); }); p.on('crash', () => said.push('error: THE PAGE CRASHED'));
  return { version: b.version(), said, goto: (u) => p.goto(u, { waitUntil: 'commit' }), run: (f, a) => p.evaluate(f, a), close: () => b.close() };
}
/** Just enough WebDriver BiDi for an ordinary Firefox. */
async function viaBidi(exe) {
  const dir = mkdtempSync(join(tmpdir(), 'lb-ff-')); writeFileSync(join(dir, 'user.js'), Object.entries({ 'browser.shell.checkDefaultBrowser': false, 'browser.aboutwelcome.enabled': false, 'browser.startup.homepage_override.mstone': 'ignore', 'datareporting.policy.dataSubmissionEnabled': false, 'toolkit.telemetry.reportingpolicy.firstRun': false, 'app.update.disabledForTesting': true, 'app.normandy.enabled': false, 'browser.sessionstore.resume_from_crash': false, 'termsofuse.bypassNotification': true, 'widget.macos.native-context-menus': false }).map(([k, v]) => `user_pref(${JSON.stringify(k)}, ${JSON.stringify(v)});`).join('\n'));
  const home = join(dir, 'home'); mkdirSync(join(home, 'Library/Application Support'), { recursive: true }); // macOS keeps other programs out of the user's own Firefox folder, and Firefox stops at a dialog if it cannot read it: it gets a home of its own
  const proc = spawn(exe, ['--profile', dir, '--no-remote', '--new-instance', '--remote-debugging-port', '0', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, HOME: home, CFFIXED_USER_HOME: home } }), said = []; let err = ''; const quit = () => { proc.kill(); }; process.on('exit', quit);
  const at = await new Promise((ok, no) => { proc.stderr.on('data', (d) => { err += d; const m = /BiDi listening on (ws:\/\/\S+)/.exec(err); if (m) ok(m[1]); }); proc.on('exit', () => no(new Error('Firefox ended: ' + err.slice(-400)))); setTimeout(() => no(new Error('Firefox never listened: ' + err.slice(-400))), 30000); });
  const ws = new WebSocket(at + '/session'), wait = new Map(); let id = 0; await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = (e) => no(new Error('BiDi refused: ' + (e.message ?? ''))); });
  ws.onclose = () => { for (const j of wait.values()) j.no(new Error('Firefox closed the session')); wait.clear(); };
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { const j = wait.get(m.id); wait.delete(m.id); if (m.type === 'error') j?.no(new Error(m.error + ': ' + m.message)); else j?.ok(m.result); } else if (m.method === 'log.entryAdded' && ['error', 'warn'].includes(m.params.level)) said.push(`${m.params.level === 'warn' ? 'warning' : m.params.level}: ${m.params.text}${m.params.stackTrace?.callFrames?.length ? ' at ' + m.params.stackTrace.callFrames.slice(0, 3).map((f) => f.functionName + ' ' + f.url.split('/').pop() + ':' + f.lineNumber + ':' + f.columnNumber).join(' < ') : ''}`); };
  const send = (method, params = {}) => new Promise((ok, no) => { wait.set(++id, { ok, no }); ws.send(JSON.stringify({ id, method, params })); });
  const s = await send('session.new', { capabilities: { alwaysMatch: { acceptInsecureCerts: true } } }); await send('session.subscribe', { events: ['log.entryAdded'] }); const context = (await send('browsingContext.getTree')).contexts[0].context; await send('browsingContext.setViewport', { context, viewport: { width: W, height: H }, devicePixelRatio: 1 });
  return { version: s.capabilities.browserVersion, said, goto: (url) => send('browsingContext.navigate', { context, url, wait: 'none' }),
    run: async (f, a) => { const r = await send('script.evaluate', { expression: `(async()=>JSON.stringify(await (${f})(${JSON.stringify(a ?? null)})))()`, target: { context }, awaitPromise: true }); if (r.type === 'exception') throw new Error(r.exceptionDetails.text); return r.result.value === undefined ? undefined : JSON.parse(r.result.value); },
    close: async () => { const gone = new Promise((ok) => proc.once('exit', ok)); await Promise.race([send('browser.close').catch(() => {}), sleep(5000)]); await Promise.race([gone, sleep(5000)]); quit(); process.off('exit', quit); rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }); } };
}
const open = { chromium: () => viaPlaywright(chromium, { executablePath: process.env.LB_CHROME ?? build(chromium, 'chromium', 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing') ?? undefined, args: [...(process.platform === 'darwin' ? ['--use-angle=metal'] : []), '--disable-backgrounding-occluded-windows'] }),
  webkit: () => { const e = build(webkit, 'webkit', 'pw_run.sh'); if (e === null) throw new Error('no WebKit here: npx playwright install webkit'); return viaPlaywright(webkit, { executablePath: e }); },
  firefox: () => { if (existsSync(firefox.executablePath())) return viaPlaywright(firefox, {}); const e = process.env.LB_FIREFOX ?? '/Applications/Firefox.app/Contents/MacOS/firefox'; if (!existsSync(e)) throw new Error('no Firefox here: npx playwright install firefox'); return viaBidi(e); } };
const until = async (p, f, a, s, what) => { for (const end = Date.now() + s * 1000; Date.now() < end; await sleep(250)) if (await p.run(f, a).catch(() => false)) return; throw new Error(`${what}: not within ${s} s`); };
/** What the page says of itself. */
const state = () => { const e = window.lb.e, c = e.city, g = e.r.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'); return { diag: e.diag(), gpu: g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER), parallel: !!g.getExtension('KHR_parallel_shader_compile'), workers: c.workers.length, stopped: c.stopped, failed: [...c.tiles.values()].filter((t) => t.fails).map((t) => t.key), built: c.built, parts: !!c.parts, lines: Object.keys(window.lb.fleet.rail).length + Object.keys(window.lb.fleet.bus).length, boot: !document.querySelector('.boot') || document.querySelector('.boot').classList.contains('out'), glError: g.getError(), lost: g.isContextLost() }; };
const calm = (p, s = 60) => until(p, () => { const c = window.lb?.e?.city; if (!c) return false; const quiet = c.loadedOnce && !c.parts && c.pending === 0 && !c.queue.length && !c.inflight; window.__q = quiet ? (window.__q ?? 0) + 1 : 0; return window.__q > 4; }, null, s, 'the view never settled');
async function one(name, perf) {
  const R = await relay(new URL(base).origin, opt.net, opt.late ? new RegExp(opt.late) : null), q = perf === 'default' ? '' : 'perf=' + perf, at = `https://localhost:${R.port}/`, out = { name, perf, pictures: [], trouble: [] }; let p;
  try {
    p = await open[name](); out.version = p.version; const t0 = Date.now();
    try {
      await p.goto(at + (q ? '?' + q : '')); await until(p, () => !!window.lb?.e?.city?.loadedOnce, null, 90, 'the first view was never whole'); out.first = Date.now() - t0; await calm(p); out.state = await p.run(state);
      const V = readdirSync(new URL('../../shared/cities/', import.meta.url)).filter((f) => f.endsWith('.json')).map((f) => JSON.parse(readFileSync(new URL('../../shared/cities/' + f, import.meta.url), 'utf8'))), m = await p.run(() => { const m = window.lb.e.city.meta; return { lat0: m.lat0, lon0: m.lon0, mLat: m.mLat, mLon: m.mLon }; }), mine = V.find((c) => c.views && Math.hypot(c.opening.lat - m.lat0, c.opening.lon - m.lon0) < 1);
      for (const v of [mine.views[1], mine.views[Math.min(9, mine.views.length - 1)], mine.views[2]]) { await p.run((v) => { window.lb.e.rig.flyTo(v, 1.2); }, { x: (v.lon - m.lon0) * m.mLon, z: -(v.lat - m.lat0) * m.mLat, dist: v.dist, az: v.az, tilt: v.tilt }); await sleep(1800); }
      await calm(p); out.after = await p.run(state);
    } catch (e) { out.trouble.push(String(e)); out.state ??= await p.run(state).catch(() => null); }
    out.said = [...p.said]; out.log = R.log.map((r) => ({ url: r.url, status: r.status, enc: r.enc, bytes: r.bytes, aborted: r.aborted })); p.said.length = 0;
    try {
      await p.goto(`${at}?${q ? q + '&' : ''}bench=pictures,stops:${opt.stops},tier:high,fleet:300`); await until(p, () => window.lb?.bench?.phase === 'done', null, 120, 'the pictures never began'); await until(p, () => !window.lb.e.city.meta.tiles.p?.length || !!window.lb.people?.schools, null, 20, 'people or place names'); await until(p, () => !window.lb.e.city.parts, null, 40, 'the whole land');
      const names = await p.run(() => window.lb.bench.stops.map((s) => s.name));
      for (let i = 0; i < names.length; i++) for (const hour of opt.hours.split(',').map(Number)) { const r = await p.run(async ([i, hour]) => { const r = await window.lb.bench.picture(i, hour); let s = ''; for (let k = 0; k < r.px.length; k += 32768) s += String.fromCharCode(...r.px.subarray(k, k + 32768)); return { ...r, px: btoa(s) }; }, [i, hour]); out.pictures.push({ ...r, view: `${names[i]}, ${hour}:00`, px: Buffer.from(r.px, 'base64') }); }
    } catch (e) { out.trouble.push('pictures: ' + e); }
    out.saidPictures = [...p.said];
  } catch (e) { out.trouble.push('launch: ' + e); } finally { await p?.close().catch(() => {}); R.close(); }
  return out;
}
const tally = (a) => Object.entries(a.reduce((m, x) => ((m[x] = (m[x] ?? 0) + 1), m), {})).map(([k, n]) => `${n > 1 ? n + 'x ' : ''}${k.replace(/https:\/\/localhost:\d+/g, '').slice(0, 420)}`), kind = (u) => /city\/([^/]+)\/-?\d+_/.exec(u)?.[1] ?? /city\/([\w.]+)/.exec(u)?.[1];
await turn();
const all = []; for (const perf of opt.perf.split(' ')) {
  const rs = []; for (const name of opt.browsers.split(',')) { const r = await one(name, perf); rs.push(r); all.push(r);
    console.log(`\n${name} ${r.version ?? ''}, perf=${perf}: first view whole ${r.first ?? 'NEVER'} ms\n  ${r.state?.diag ?? ''} | ${r.state?.gpu} | parallel compile ${r.state?.parallel} | ${r.state?.workers} workers | lines ${r.state?.lines}`);
    if (r.after) console.log(`  after three views: ${r.after.built} tiles built, ${r.after.stopped} downloads stopped, failed ${r.after.failed.join(' ') || 'none'}, GL error ${r.after.glError}, lost ${r.after.lost}, ${r.after.diag}`);
    const L = (r.log ?? []).filter((l) => l.url.startsWith('/city/')), by = {}; for (const l of L) { const k = `${kind(l.url.split('?')[0])}:${l.enc || 'plain'}`; by[k] = (by[k] ?? 0) + 1; } console.log('  came as ' + Object.entries(by).map(([k, n]) => `${k} ${n}`).join(', ')); const bad = (r.log ?? []).filter((l) => l.status >= 400 || (l.status === 0 && !l.aborted)); if (bad.length) console.log('  refused: ' + tally(bad.map((l) => `${l.status} ${l.url.split('?')[0]}`)).slice(0, 8).join('; '));
    for (const x of r.trouble) console.log('  TROUBLE ' + x); for (const x of tally([...(r.said ?? []), ...(r.saidPictures ?? []).map((s) => 'pictures: ' + s)]).slice(0, 14)) console.log('  ' + x);
    if (r !== rs[0]) r.pictures.forEach((b, i) => { const a = rs[0].pictures[i]; if (!a) return; let n8 = 0, n32 = 0, sum = 0; for (let k = 0; k < a.px.length; k += 4) { const d = Math.max(Math.abs(a.px[k] - b.px[k]), Math.abs(a.px[k + 1] - b.px[k + 1]), Math.abs(a.px[k + 2] - b.px[k + 2])); sum += d; if (d > 8) n8++; if (d > 32) n32++; } const f = 400 / a.px.length, A = new Set(a.tiles.split(' ')), B = new Set(b.tiles.split(' ')), odd = [...A].filter((t) => !B.has(t)).length + [...B].filter((t) => !A.has(t)).length;
      r.compare = [...(r.compare ?? []), { view: b.view, over8: n8 * f, over32: n32 * f, odd }]; console.log(`  ${b.view.padEnd(32)} ${odd ? odd + ' TILES DIFFER' : `the same ${A.size} tiles`}, ${a.land === b.land ? 'the same land' : 'LAND DIFFERS'}, ${a.vehicles === b.vehicles ? `${a.vehicles} vehicles` : `VEHICLES ${a.vehicles}, ${b.vehicles}`}${a.w === b.w && a.h === b.h ? '' : ` SIZE ${b.w}x${b.h}`}${a.whole && b.whole ? '' : ' NOT COMPLETE'}; pixels >8: ${(n8 * f).toFixed(2)}%, >32: ${(n32 * f).toFixed(2)}%, mean ${((sum * 4) / a.px.length).toFixed(2)}`); });
    if (opt.out) { mkdirSync(opt.out, { recursive: true }); for (const b of r.pictures) writeFileSync(join(opt.out, `${b.view.replace(/\W+/g, '-')}-${perf.split(',').length > 1 ? 'on' : perf}-${name}.png`), Buffer.from(b.png.split(',')[1], 'base64')); }
  }
}
if (opt.json) writeFileSync(opt.json, JSON.stringify(all.map(({ pictures, ...r }) => r))); process.exit(0);
