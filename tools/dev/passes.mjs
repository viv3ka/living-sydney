// GPU time of each pass, and picture differences between switches (docs/performance/P-pixels.md). Headed Chromium, real GPU.
//   node tools/dev/passes.mjs time [url] [--perf=…] [--tier=high,medium] [--px=4.2e6] [--views=…] [--frames=120] [--size=1600x900] [--gl=metal]
//   node tools/dev/passes.mjs cost [url] …             each pass drawn alone and repeated, with the queue drained about it: use this on a Mac
//   node tools/dev/passes.mjs ab   [url] --set=a:b      frame time and GPU time with each named Post/Engine property off and on, interleaved on one page
//                                                     (frame: frames back to back, each overlapping the next; lone: one at a time, as a paced display has them; --short times these two only)
//   node tools/dev/passes.mjs diff [url] --set=…        the picture with each off and on: pixels that differ, and by how much
//   node tools/dev/passes.mjs mem  [url] [--perf=…]     what the page allocates in textures and renderbuffers, by size and format
// LB_CHROME names a Chromium to use in place of the one Playwright expects.
import { launch } from './browser.mjs'; import { chromium } from 'playwright'; import { readFileSync, rmSync, writeFileSync } from 'node:fs';
// timings take turns with tools/dev/bench.mjs and each other, by the same lock
const LOCK = '/tmp/living-bench.lock', alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } }; let held = false;
async function lock() { for (;;) { try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); held = true; return; } catch (e) { if (e.code !== 'EEXIST') throw e; } let pid = 0; try { pid = +readFileSync(LOCK, 'utf8'); } catch { continue; } if (pid && !alive(pid)) { rmSync(LOCK, { force: true }); continue; } await new Promise((r) => setTimeout(r, 1000)); } }
process.on('exit', () => { if (held) rmSync(LOCK, { force: true }); }); for (const k of ['SIGINT', 'SIGTERM']) process.on(k, () => process.exit(1));
const [mode = 'time', ...rest] = process.argv.slice(2), opt = Object.fromEntries(rest.filter((a) => a.startsWith('--')).map((a) => { const i = a.indexOf('='); return i < 0 ? [a.slice(2), 'true'] : [a.slice(2, i), a.slice(i + 1)]; }));
const base = rest.find((a) => !a.startsWith('--')) ?? 'http://localhost:8823/', [w, h] = (opt.size ?? '1600x900').split('x').map(Number), tiers = (opt.tier ?? 'high').split(','), N = +(opt.frames ?? 120), sets = (opt.set ?? '').split(',').filter(Boolean);
const url = base + (opt.perf ? (base.includes('?') ? '&' : '?') + 'perf=' + opt.perf : '');
if (['time', 'cost', 'ab'].includes(mode)) await lock();
const args = [`--use-angle=${opt.gl ?? (process.platform === 'darwin' ? 'metal' : 'gl')}`, '--disable-frame-rate-limit', '--disable-gpu-vsync', '--enable-webgl-developer-extensions', '--enable-webgl-draft-extensions', '--mute-audio'], b = process.env.LB_CHROME ? await chromium.launch({ executablePath: process.env.LB_CHROME, headless: false, args: ['--ignore-gpu-blocklist', `--window-size=${w},${h + 90}`, ...args] }) : await launch(w, h + 90, args);
const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +(opt.dpr ?? 2) })).newPage(), errs = new Set();
p.on('console', (m) => { if (['error', 'warning'].includes(m.type())) errs.add(m.text().slice(0, 400)); }); p.on('pageerror', (e) => errs.add('PAGE ' + e.message));
await p.addInitScript(([mem, tier]) => {
  localStorage.setItem('lb.met', 'true'); localStorage.setItem('lb.quality', JSON.stringify(tier)); if (!mem) return;
  // every allocation that has no data behind it (a render target), and the running total of those that do
  const P = WebGL2RenderingContext.prototype, A = (window.__alloc = []), T2 = P.texImage2D, RS = P.renderbufferStorage, RM = P.renderbufferStorageMultisample, G = {}; for (const k in P) { try { if (typeof P[k] === 'number' && !(P[k] in G)) G[P[k]] = k; } catch { /* a getter */ } }
  for (const k of ['RGBA16F', 'RGBA8', 'DEPTH_COMPONENT24', 'DEPTH_COMPONENT32F', 'DEPTH_COMPONENT16', 'R11F_G11F_B10F']) G[P[k]] = k;
  const of = new Map(), DT = P.deleteTexture; P.texImage2D = function (...a) { if (a.length === 9 && a[8] === null) { const e = ['texture', a[3], a[4], G[a[2]] ?? a[2], 1, true]; A.push(e); of.set(this.getParameter(this.TEXTURE_BINDING_2D), e); } return T2.apply(this, a); };
  P.deleteTexture = function (t) { const e = of.get(t); if (e) e[5] = false; return DT.call(this, t); };
  P.renderbufferStorage = function (...a) { A.push(['renderbuffer', a[2], a[3], G[a[1]] ?? a[1], 1]); return RS.apply(this, a); }; P.renderbufferStorageMultisample = function (...a) { A.push(['renderbuffer', a[3], a[4], G[a[2]] ?? a[2], a[1]]); return RM.apply(this, a); };
}, [mode === 'mem', tiers[0]]);
await p.goto(url, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.app && !document.querySelector('.boot'), null, { timeout: 90000 });
await p.evaluate(() => {
  const E = lb.e, gl = E.r.getContext(), ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'), post = E.post, Q = (window.__q = { on: false, live: [], got: {}, frame: {}, ext: !!ext });
  const scope = (name, f) => { if (!Q.on || !ext || Q.open) return f(); const q = gl.createQuery(); Q.open = true; gl.beginQuery(ext.TIME_ELAPSED_EXT, q); try { return f(); } finally { gl.endQuery(ext.TIME_ELAPSED_EXT); Q.open = false; Q.live.push([name, q, Q.n]); } };
  Q.poll = () => { const bad = gl.getParameter(ext.GPU_DISJOINT_EXT); Q.live = Q.live.filter(([name, q, n]) => { if (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) return true; if (!bad) ((Q.got[name] ??= {})[n] = (Q.got[name][n] ?? 0) + gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6); gl.deleteQuery(q); return false; }); };
  const name = new Map(); for (const k of Object.keys(post)) if (/^m[A-Z]/.test(k) && post[k]) name.set(post[k], k.slice(1).toLowerCase());
  const wrap = (o, k, n) => { const f = o[k].bind(o); o[k] = (...a) => (Q.whole ? f(...a) : scope(typeof n === 'function' ? n(...a) : n, () => f(...a))); };
  wrap(E, 'shadow', 'shadow'); wrap(E, 'reflect', 'reflect'); wrap(post, 'pass', (m) => name.get(m) ?? 'edge');
  const R = E.r.render.bind(E.r); E.r.render = (s, c) => (s === E.scene && !Q.whole ? scope('scene', () => R(s, c)) : R(s, c));
  const F = E.frame.bind(E); Q.cpu = []; E.frame = (dt, now) => { Q.n = (Q.n ?? 0) + 1; const t = performance.now(); Q.whole ? scope('frame', () => F(dt, now)) : F(dt, now); if (Q.on) Q.cpu.push(performance.now() - t); };
  // Each pass by itself. On ANGLE's Metal back end a timer query spans the command buffer's life, other passes and all, so the
  // queries above only serve for whole frames; here the queue is drained, the pass is drawn K times with a tiny target between
  // (or the repeats would be merged into one render pass and hidden from each other), and the queue drained again.
  const tiny = [0, 1].map(() => { const t = gl.createTexture(), f = gl.createFramebuffer(); E.r.state.activeTexture(gl.TEXTURE0); E.r.state.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, 4, 4); E.r.state.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return f; }), px4 = new Uint8Array(4);
  const touch = (i) => { E.r.state.bindFramebuffer(gl.FRAMEBUFFER, tiny[i]); gl.clear(gl.COLOR_BUFFER_BIT); }, drain = () => { touch(0); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px4); };
  const cost = (K, f) => { drain(); const t = performance.now(); for (let i = 0; i < K; i++) { f(); touch(i & 1); } drain(); return performance.now() - t; };
  Q.cost = async (n, K = 48) => {
    E.manual = true; const got = {}, put = (k, v) => (got[k] ??= []).push(v), slope = (k, k1, f) => { const back = E.r.getRenderTarget(); const one = cost(1, f), many = cost(1 + k1, f); put(k, Math.max(0, (many - one) / k1)); E.r.setRenderTarget(back); };
    const pass0 = post.pass, render0 = E.r.render, count = {}; let seen = {};
    post.pass = (m, to) => { const k = name.get(m) ?? 'edge', i = (seen[k] = (seen[k] ?? 0) + 1), id = /^(down|up)$/.test(k) ? k + i : k; slope(id, K, () => pass0(m, to)); pass0(m, to); };
    E.r.render = (s, c) => { if (s !== E.scene) return R(s, c); const f = () => { E.r.setRenderTarget(post.rt); E.r.clear(); R(s, c); }; slope('scene', 4, f); f(); };
    for (let i = 0; i < n; i++) { await new Promise(requestAnimationFrame); seen = {}; E.frame(1 / 60, performance.now()); slope('empty', 96, () => touch(1));
      if (U_on()) { slope('shadow', 6, () => { E.sDirty = true; E.shadow(); }); } if (post.reflOn && lb.U.uReflOn.value) slope('reflect', 6, () => { E.rTick = 1; E.reflect(); }); }
    post.pass = pass0; E.r.render = render0; for (let i = 0; i < n; i++) { await new Promise(requestAnimationFrame); slope('frame', 6, () => { E.rTick = i & 1 ? E.rTick : E.rTick; E.frame(1 / 60, performance.now()); }); }
    E.manual = false; const out = {}; for (const [k, v] of Object.entries(got)) { v.sort((x, y) => x - y); out[k] = [v[v.length >> 2], v[v.length >> 1]]; } return { pass: out, size: [post.w, post.h, post.ow, post.oh], samples: post.samples, calls: E.r.info.render.calls, tris: E.r.info.render.triangles };
  }; const U_on = () => lb.U.uShadowOn.value > 0.5;
  // `n` frames one after another on the browser's own clock; each pass's median over the frames that drew it, and its mean over all
  Q.run = async (n, whole) => {
    E.manual = true; Q.whole = whole; Q.got = {}; Q.cpu = []; const P0 = post.render, pc = []; post.render = function (...a) { const t = performance.now(); P0.apply(this, a); pc.push(performance.now() - t); }; Q.on = true; const from = (Q.n ?? 0) + 1, t0 = performance.now();
    for (let i = 0; i < n; i++) { await new Promise(requestAnimationFrame); E.frame(1 / 60, performance.now()); Q.poll(); }
    const wall = (performance.now() - t0) / n; Q.on = false; delete post.render; for (let i = 0; i < 200 && Q.live.length; i++) { await new Promise((r) => setTimeout(r, 10)); Q.poll(); }
    const med = (a) => a.sort((x, y) => x - y)[a.length >> 1] ?? 0, out = {}; for (const [k, v] of Object.entries(Q.got)) { const a = Object.values(v).filter((x) => x > 0.0005), all = Object.values(v); out[k] = { median: med(a), mean: all.reduce((x, y) => x + y, 0) / n, drew: a.length / n }; }
    E.manual = false; return { wall, cpu: med(Q.cpu.slice()), postCpu: med(pc), pass: out, size: [post.w, post.h, post.ow, post.oh], samples: post.samples, tier: E.tier, calls: E.r.info.render.calls, tris: E.r.info.render.triangles, from };
  };
  // a switch off and on by turns: whole frames, the passes after the scene, the shadow map and the reflection, each drained; and the script's own time in the passes
  Q.ab = async (s, rounds, short) => {
    E.manual = true; const T = [{}, {}], put = (i, k, v) => (T[i][k] ??= []).push(v), slope = (k, f) => (cost(1 + k, f) - cost(1, f)) / k, args = []; const pr = post.render; post.render = function (...a) { args[0] = a; pr.apply(this, a); }; E.frame(1 / 60, performance.now()); delete post.render;
    const noScene = (f) => { const rr = E.r.render, rc = E.r.clear; E.r.render = (x, c) => (x === E.scene ? undefined : R(x, c)); E.r.clear = () => {}; try { return f(); } finally { E.r.render = rr; E.r.clear = rc; } };
    for (let r = 0; r < rounds; r++) for (const i of r % 2 ? [1, 0] : [0, 1]) {
      Q.set(s, !!i); await new Promise(requestAnimationFrame); for (let k = 0; k < (/Taps|Ign|Tile|bloomL|msaa|ao[TR]|fxaa|maxPx|small|fsr|water|rain/.test(s) ? 8 : 2); k++) E.frame(1 / 60, performance.now());
      drain(); if (!short) put(i, 'scene', slope(6, () => { E.r.setRenderTarget(post.rt); E.r.clear(); R(E.scene, E.rig.cam); })); put(i, 'frame', slope(6, () => E.frame(1 / 60, performance.now()))); { let t = 0; for (let k = 0; k < 8; k++) t += cost(1, () => E.frame(1 / 60, performance.now())); put(i, 'lone', t / 8); } if (short) continue; put(i, 'passes', noScene(() => slope(12, () => post.render(...args[0])))); drain(); { const t = performance.now(); noScene(() => { for (let k = 0; k < 40; k++) post.render(...args[0]); }); put(i, 'script', (performance.now() - t) / 40); drain(); }
      if (U_on()) put(i, 'shadow', slope(6, () => { E.sDirty = true; E.shadow(); })); if (post.reflOn && lb.U.uReflOn.value) put(i, 'reflect', slope(6, () => { E.rTick = 1; E.reflect(); }));
    }
    E.manual = false; const med = (a) => a.sort((x, y) => x - y)[a.length >> 1]; // the change is taken round by round, since off and on were drawn a moment apart, with a 95% interval on its median from resampling
    return Object.fromEntries(Object.keys(T[0]).map((k) => { const d = T[0][k].map((x, i) => T[1][k][i] - x), bs = Array.from({ length: 800 }, () => med(d.map(() => d[(Math.random() * d.length) | 0]))).sort((x, y) => x - y); return [k, [med(T[0][k].slice()), med(T[1][k].slice()), med(d.slice()), bs[20], bs[779]]]; }));
  };
  // GL calls the page makes for one frame's full-screen passes, by name
  Q.calls = () => { const c = {}, P = WebGL2RenderingContext.prototype, own = [], p0 = post.pass; let on = false, n = 0; for (const k in P) { let f; try { f = P[k]; } catch { continue; } if (typeof f !== 'function') continue; own.push(k); gl[k] = function (...a) { if (on) { c[k] = (c[k] ?? 0) + 1; } return f.apply(gl, a); }; }
    post.pass = (...a) => { on = true; n++; try { p0(...a); } finally { on = false; } }; E.manual = true; E.frame(0, 5e6); post.pass = p0; for (const k of own) delete gl[k]; E.manual = false; return { passes: n, calls: Object.values(c).reduce((x, y) => x + y, 0), by: c }; };
  // the picture at a fixed instant, read back in the same task as it is drawn
  Q.shot = () => { const D = Date.now; window.__t ??= D(); Date.now = () => __t; const PN = performance.now, MR = Math.random; let sd = 7; performance.now = () => 5e6; Math.random = () => (sd = (sd * 16807) % 2147483647) / 2147483647; E.manual = true; E.sDirty = true; E.rTick = 1; E.frame(0, 5e6); Date.now = D; delete performance.now; Math.random = MR; void PN; const c = gl.canvas, d = new Uint8Array(c.width * c.height * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, c.width, c.height, gl.RGBA, gl.UNSIGNED_BYTE, d); E.r.resetState(); return d; };
  Q.diff = (x, y) => { let n = 0, max = 0, over = 0; for (let i = 0; i < x.length; i += 4) { const m = Math.max(Math.abs(x[i] - y[i]), Math.abs(x[i + 1] - y[i + 1]), Math.abs(x[i + 2] - y[i + 2])); if (m) { n++; if (m > max) max = m; if (m > 2) over++; } } return { of: x.length / 4, differ: n, max, over2: over, over8: (() => { let k = 0; for (let i = 0; i < x.length; i += 4) if (Math.max(Math.abs(x[i] - y[i]), Math.abs(x[i + 1] - y[i + 1]), Math.abs(x[i + 2] - y[i + 2])) > 8) k++; return k; })() }; };
  Q.png = (d) => { const g = gl.canvas, c = document.createElement('canvas'); c.width = g.width; c.height = g.height; const x = c.getContext('2d'), m = x.createImageData(c.width, c.height), W = c.width * 4; for (let y = 0; y < c.height; y++) m.data.set(d.subarray((c.height - 1 - y) * W, (c.height - y) * W), y * W); for (let i = 3; i < m.data.length; i += 4) m.data[i] = 255; x.putImageData(m, 0, 0); return c.toDataURL('image/png').split(',')[1]; };
  // A switch is `name`, or `name:value` for one with a number (off is then what the page began with), or several joined by +.
  // Those compiled into the shaders are turned over by rewriting their #define in every material seen drawn.
  const mats = new Set(), direct = E.r.renderBufferDirect; E.r.renderBufferDirect = (c, s, g, m, o, k) => { mats.add(m); return direct(c, s, g, m, o, k); };
  const DEF = { shadowTaps: 'SHADOW_TAPS', shadowIgn: 'SHADOW_IGN', cloudTile: 'CLOUD_TILE', waterSkip: 'WATER_SKIP', waterFar: 'WATER_FAR', rainClamp: 'RAIN_CLAMP' }, first = {}; let defs = null;
  const readDefs = () => { if (defs) return defs; defs = {}; for (const m of mats) for (const [k, d] of Object.entries(DEF)) { const x = new RegExp(`#define ${d} (\\d+)`).exec(m.fragmentShader ?? ''); if (x) defs[k] = +x[1]; } return defs; };
  const one = (k, v) => {
    if (k in DEF) { readDefs(); if (!(k in defs)) throw new Error('this page has no switch ' + k + ': an old build?'); defs[k] = +v; if (k === 'cloudTile' && +v) E.cloudTile(); let n = 0; for (const m of mats) { const f = m.fragmentShader?.replace(new RegExp(`#define ${DEF[k]} \\d+`), `#define ${DEF[k]} ${+v}`); if (f && f !== m.fragmentShader) { m.fragmentShader = f; m.needsUpdate = true; n++; } } return n; }
    if (k === 'noWater') { for (const m of Object.values(E.city.mats)) if (m.fragmentShader?.includes('WATER_SKIP')) m.visible = !v; return; } // not a switch of the page: what all the water costs
    const o = k in post ? post : E; if (!(k in o)) throw new Error('this page has no switch ' + k + ': an old build?'); o[k] = v;
    if (k === 'invalidate') post.rt.storeMultisampledDepthBuffer = !v; if (k === 'depthShadow') { E.setShadow(E.sRT.width); E.sDirty = true; } if (['bloomLevels', 'msaa', 'aoRes', 'maxPx', 'smallFloat', 'fsr'].includes(k)) { post.made = ''; E.resize(); }
    if (k === 'aoTaps') { const m = post.mAo; m.fragmentShader = m.fragmentShader.replace(/#define AO_TAPS \d+/, '#define AO_TAPS ' + v); m.needsUpdate = true; post.cover.progs.delete(m); }
  };
  Q.get = (s) => s.split('+').map((q) => { const k = q.split(':')[0]; return k in DEF ? readDefs()[k] : k in post ? post[k] : k === 'noWater' ? false : E[k]; });
  Q.set = (s, v) => s.split('+').forEach((q, i) => { const [k, x] = q.split(':'); first[k] ??= Q.get(k)[0]; one(k, Array.isArray(v) ? v[i] : x === undefined ? !!v : v ? +x : first[k]); });
});
const V = { opening: null, wide: { dist: 24000, az: 0, tilt: 42 }, close: { dist: 900, az: 20, tilt: 30 }, harbour: { dist: 9000, az: 70, tilt: 16 }, inland: { x: -14000, z: 6000, dist: 2500, az: 60, tilt: 36 } }, views = (opt.views ?? 'opening,wide').split(','), lights = (opt.light ?? '13,21').split(',').map(Number);
const place = async (v, light) => {
  await p.evaluate(([v, light, rain]) => { const O = lb.app.views?.[0], r = lb.e.rig; lb.e.manual = false; r.follow = null; r.drift = 0; window.__open ??= { ...r.goal }; r.snap({ ...window.__open, ...(v ?? {}) }); if (rain) lb.clock.preview = 'rain'; lb.clock.setLight(light); void O; }, [V[v], light, opt.weather === 'rain']);
  await p.waitForTimeout(2000); await p.waitForFunction(() => lb.e.city.pending === 0 && lb.e.city.stats().queue === 0, null, { timeout: 90000 }).catch(() => errs.add('tiles pending')); await p.waitForTimeout(1500);
};
const f3 = (x) => x.toFixed(3).padStart(8); await p.waitForTimeout(2500); await p.waitForFunction(() => lb.e.city.pending === 0, null, { timeout: 60000 }).catch(() => {}); console.log(await p.evaluate(() => [lb.e.gpu, 'timer ' + __q.ext, lb.e.diag()].join(' | ')));
if (mode === 'mem') {
  const tab = await p.evaluate(() => { const c = {}; for (const [t, w, h, f, s, live] of __alloc) { if (live === false) continue; const k = `${t} ${w}x${h} ${f} x${s}`; c[k] = (c[k] ?? 0) + 1; } return c; }); const by = { RGBA16F: 8, RGBA8: 4, DEPTH_COMPONENT24: 4 }; let sum = 0;
  for (const [k, n] of Object.entries(tab)) { const m = /(\d+)x(\d+) (\S+) x(\d)/.exec(k), mb = (+m[1] * +m[2] * (by[m[3]] ?? 4) * +m[4] * n) / 1048576; sum += mb; console.log(k.padEnd(56), 'made', n, ' ', mb.toFixed(1), 'MB'); } console.log('total held', sum.toFixed(1), 'MB');
  const again = await p.evaluate(() => { const e = lb.e; e.manual = true; e.frame(0, 5e6); const n = __alloc.length, t = performance.now(); for (let i = 0; i < 10; i++) { e.resize(); e.frame(0, 5e6); } const px = new Uint8Array(4), gl = e.r.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const a = performance.now() - t, m = __alloc.length - n, t2 = performance.now(); for (let i = 0; i < 10; i++) e.frame(0, 5e6); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return [m / 10, (a - (performance.now() - t2)) / 10]; });
  console.log(`a resize() that changes nothing: ${again[0]} allocations, ${again[1].toFixed(2)} ms`);
}
if (mode !== 'mem') for (const tier of tiers) {
  await p.evaluate(([t, px]) => { lb.e.pxBudget = px; lb.e.setQuality(t); }, [tier, opt.px ? +opt.px : null]);
  for (const v of views) for (const light of lights) {
    await place(v, light); const at = `${tier} ${v} ${light}h`;
    if (mode === 'cost') {
      const r = await p.evaluate((n) => __q.cost(n), Math.min(N, 10)), sum = {}; for (const [k, v] of Object.entries(r.pass)) { const g = k.replace(/\d+$/, ''); sum[g] = (sum[g] ?? 0) + Math.max(0, v[0] - (r.pass.empty?.[0] ?? 0)); }
      console.log(`\n${at}  ${r.size[0]}x${r.size[1]} -> ${r.size[2]}x${r.size[3]} msaa ${r.samples}  calls ${r.calls} tris ${(r.tris / 1e6).toFixed(2)}M  (ms a time drawn, lower quartile, empty pass ${r.pass.empty[0].toFixed(3)} taken off)`); console.log('  ' + Object.entries(sum).filter(([k]) => k !== 'empty').map(([k, v]) => `${k} ${v.toFixed(2)}`).join('  ')); continue;
    }
    if (mode === 'time') {
      const r = await p.evaluate((n) => __q.run(n, false), N), g = await p.evaluate((n) => __q.run(n, true), N), order = ['shadow', 'reflect', 'scene', 'ao', 'blur', 'spread', 'down', 'up', 'grade', 'edge', 'fxaa', 'easu', 'rcas', 'final'], sum = Object.values(r.pass).reduce((a, x) => a + x.mean, 0);
      console.log(`\n${at}  ${r.size[0]}x${r.size[1]} -> ${r.size[2]}x${r.size[3]} msaa ${r.samples}  calls ${r.calls} tris ${(r.tris / 1e6).toFixed(2)}M  frame() cpu ${r.cpu.toFixed(2)} ms (post.render ${r.postCpu.toFixed(2)})  wall ${g.wall.toFixed(2)} ms  whole-frame gpu ${g.pass.frame?.median.toFixed(2)} ms  sum of passes ${sum.toFixed(2)}`);
      for (const k of [...order, ...Object.keys(r.pass).filter((k) => !order.includes(k))]) if (r.pass[k]) console.log(' ', k.padEnd(9), 'when drawn', f3(r.pass[k].median), ' per frame', f3(r.pass[k].mean), ' drawn in', Math.round(r.pass[k].drew * 100) + '%');
    } else for (const s of sets) {
      // the stages that run only sometimes: --state=select clicks what is at the middle of the window, --state=wire is the wireframe mode
      if (opt.state === 'select') { for (const [x, y] of [[0.5, 0.55], [0.4, 0.6], [0.6, 0.6], [0.5, 0.7], [0.3, 0.5]]) { await p.mouse.click(w * x, h * y); await p.waitForTimeout(900); if (await p.evaluate(() => lb.e.post.sel >= 1)) break; } console.log('  selected:', await p.evaluate(() => [lb.app.sel?.t, lb.e.post.sel, !!lb.e.post.sm].join(' '))); }
      if (opt.state === 'wire') { await p.evaluate(() => lb.e.setMode('wireframe')); await p.waitForTimeout(1500); console.log('  edge stage at', await p.evaluate(() => lb.e.post.edgeK)); }
      if (mode === 'ab') {
        const was = await p.evaluate((s) => __q.get(s), s), r = await p.evaluate(([s, n, short]) => __q.ab(s, n, short), [s, +(opt.rounds ?? 24), !!opt.short]); await p.evaluate(([s, v]) => __q.set(s, v), [s, was]);
        console.log(at, s.padEnd(12), Object.entries(r).map(([k, [x, y, d, lo, hi]]) => `\n    ${k.padEnd(8)} ${x.toFixed(3)} -> ${y.toFixed(3)}  change ${d.toFixed(3)} [${lo.toFixed(3)}, ${hi.toFixed(3)}]${lo > 0 || hi < 0 ? ' *' : ''}`).join(''));
      } else {
        if (s === 'triPass') for (const on of [false, true]) console.log('  gl calls in the full-screen passes,', s, on, JSON.stringify(await p.evaluate(([s, on]) => { __q.set(s, on); return __q.calls(); }, [s, on])));
        // the passes alone, over one drawing of the scene held still (the scene itself varies by a few pixels from draw to draw)
        if (/^(triPass|oneTri|skipZero|fxaa|aoTaps:\d+)$/.test(s)) for (const bloom of s === 'skipZero' ? [true, false] : [true]) for (const dof of bloom ? [1] : [1, 0]) {
          const r = await p.evaluate(([s, bloom, dof]) => { const e = lb.e, o = e.post, was = [__q.get(s), o.bloomOn, o.dof], cb = e.onFrame, rr = e.r.render, rc = e.r.clear; __q.shot(); e.onFrame = []; o.bloomOn = bloom; o.dof = dof; const own = [Object.hasOwn(e, 'shadow') && e.shadow, Object.hasOwn(e, 'reflect') && e.reflect]; e.shadow = e.reflect = () => {}; e.r.render = (x, c) => (x === e.scene ? undefined : rr(x, c)); e.r.clear = () => {};
            __q.set(s, false); const a = __q.shot(), a2 = __q.shot(); __q.set(s, true); const b = __q.shot(); e.r.render = rr; e.r.clear = rc; [e.shadow, e.reflect] = own; e.onFrame = cb; o.bloomOn = was[1]; o.dof = was[2]; __q.set(s, was[0]); lb.e.manual = false; return [__q.diff(a, a2), __q.diff(a2, b)]; }, [s, bloom, dof]);
          console.log(at, s.padEnd(10), `held scene${bloom ? '' : `, bloom off, dof ${dof}`}: control ${r[0].differ} px, off/on ${r[1].differ} px, max ${r[1].max}/255`);
        }
        if (!/:|Tile|Ign|water|rain/.test(s)) console.log('  depth under the pointer, off then on:', await p.evaluate((s) => { const o = lb.e.post, was = __q.get(s), at = [[0.5, 0.5], [0.2, 0.3], [0.8, 0.6], [0.5, 0.98]], g = () => at.map(([x, y]) => o.depthAt(x, y)).join(' '); lb.e.manual = true; lb.e.frame(0, 5e6); __q.set(s, false); const a = g(); __q.set(s, true); const b = g(); __q.set(s, was); lb.e.manual = false; return `${a === b ? 'the same' : 'DIFFERENT ' + b} (${a})`; }, s));
        const d = await p.evaluate((s) => { const was = __q.get(s), cb = lb.e.onFrame; __q.shot(); lb.e.onFrame = []; __q.set(s, false); const a = __q.shot(), a2 = __q.shot(); __q.set(s, true); const b = __q.shot(), b2 = __q.shot(); __q.set(s, was); lb.e.onFrame = cb; lb.e.manual = false; window.__pair = [a2, b]; return { same: __q.diff(a, a2), change: __q.diff(a2, b), after: __q.diff(b, b2), gl: lb.e.r.getContext().getError() }; }, s);
        console.log(at, s.padEnd(10), 'control', d.same.differ, 'px  off/on', `${d.change.differ} of ${d.change.of} px, max ${d.change.max}/255, over 2: ${d.change.over2}, over 8: ${d.change.over8}`, ' control after', d.after.differ, d.gl ? 'GL ERROR ' + d.gl : ''); if (opt.save) for (const i of [0, 1]) writeFileSync(`${opt.save}/${tier}-${v}-${light}-${s.replace(/:/g, '')}-${i ? 'on' : 'off'}.png`, Buffer.from(await p.evaluate((i) => __q.png(__pair[i]), i), 'base64'));
      }
    }
  }
}
if (errs.size) console.log('console:', [...errs].slice(0, 8).join('\n')); await b.close();
