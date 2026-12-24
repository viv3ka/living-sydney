/**
 * What a view lacks while the land's heights are only partly in (?perf=coarseLand; docs/performance/L-loading.md):
 *   node tools/dev/coarse-land.mjs [http://localhost:8822/] [--views=opening,Katoomba] [--out=folder]
 * The page is loaded with height.bin held back, so that it has every fourth height and the squares under its near tiles, as it is between the first view and that file's
 * arrival. Each view is then drawn twice from the same frozen moment, on those heights and on all of them (and a third time, for the scene's own flicker), and compared:
 *   exact      how much of the ground on screen has its own heights already
 *   clicks     how far the ground point under the pointer is from where it will be, over a grid of the screen, and how far that is in pixels
 *   names      how far each name that may show at this distance moves; vehicles: how far a vehicle on the ground would move, on the lines run on (Sydney's) that are on screen
 *   picture    pixels that differ by more than 2 and by more than 16 of 255, the flicker's in brackets
 * The city must have its heights in parts (tools/bake/heights.py).
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'; import { homedir } from 'node:os'; import { join } from 'node:path'; import { chromium } from 'playwright'; import { launch as shared } from './browser.mjs';
const mac = process.platform === 'darwin', cache = join(homedir(), 'Library/Caches/ms-playwright'), builds = mac && existsSync(cache) ? readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d)).sort((a, b) => +b.slice(9) - +a.slice(9)).map((d) => join(cache, d, 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing')).filter(existsSync) : [];
const opt = { views: 'opening', out: '' }, args = process.argv.slice(2), base = args.find((a) => !a.startsWith('--')) ?? 'http://localhost:8822/'; for (const a of args) { const m = /^--(\w+)=(.*)$/.exec(a); if (m) opt[m[1]] = m[2]; }
const b = mac ? await chromium.launch({ headless: false, executablePath: process.env.LB_CHROME ?? (existsSync(chromium.executablePath()) ? undefined : builds[0]), args: ['--use-angle=metal', '--disable-backgrounding-occluded-windows', '--window-size=1600,900'] }) : await shared(1600, 900);
const p = await (await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 })).newPage(); p.on('pageerror', (e) => console.log('error', String(e)));
const V = new URL('../../shared/cities/', import.meta.url), views = readdirSync(V).filter((f) => f.endsWith('.json')).flatMap((f) => JSON.parse(readFileSync(new URL(f, V), 'utf8')).views ?? []); await p.addInitScript((v) => { window.__views = v; }, views);
await p.route(/city\/height\.bin\?(?!.*whole)/, () => { /* never answered */ });
await p.goto(new URL('?perf=start,early,hold,coarse,coarseLand', base).href); await p.waitForFunction(() => window.lb?.e?.city?.loadedOnce, null, { timeout: 60000 }); await p.waitForTimeout(6000);
if (!(await p.evaluate(() => !!lb.e.city.parts))) throw new Error('this city has no heights in parts, or all of them are in');
if (opt.out) mkdirSync(opt.out, { recursive: true });
for (const name of opt.views.split(',')) {
  const r = await p.evaluate(async (name) => {
    const en = lb.e, city = en.city, m = city.meta, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    if (name !== 'opening') { const v = window.__views.find((v) => v.name === name && Math.hypot(v.lat - m.lat0, v.lon - m.lon0) < 3); if (!v) return { name, none: true }; en.rig.snap({ x: (v.lon - m.lon0) * m.mLon, z: -(v.lat - m.lat0) * m.mLat, dist: v.dist, az: v.az, tilt: v.tilt }); }
    await sleep(1500); for (let calm = 0, k = 0; calm < 5 && k < 300; k++) { await sleep(100); calm = city.pending === 0 && !city.queue.length && !city.inflight ? calm + 1 : 0; }
    window.__all ??= await fetch(`city/height.bin?v=${city.version}&whole`).then((r) => r.arrayBuffer()).then((buf) => city.ask({ buf, grid: [m.gw, m.gh] }));
    en.manual = true; await sleep(200); const D = Date.now, day = D.call(Date), t0 = performance.now(); let now = t0; const T = lb.U.uHeight.value, part = { metres: city.heightData, tex: T.image.data }, all = window.__all, put = (h) => { city.heightData = h.metres; T.image.data = h.tex; T.needsUpdate = true; };
    const gl = en.r.getContext(), W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, shot = () => { const time = en.time; for (let k = 0; k < 3; k++) { en.time = time; en.sDirty = true; en.rTick = 1; en.frame(0, now); } const a = new Uint8Array(W * H * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, a); const png = en.canvas.toDataURL('image/png'); en.r.resetState(); return { a, png }; };
    const diff = (x, y) => { let n2 = 0, n16 = 0; for (let i = 0; i < x.length; i += 4) { const d = Math.max(Math.abs(x[i] - y[i]), Math.abs(x[i + 1] - y[i + 1]), Math.abs(x[i + 2] - y[i + 2])); if (d > 2) n2++; if (d > 16) n16++; } const f = 100 / (x.length / 4); return [n2 * f, n16 * f]; };
    let A, A2, B; try { Date.now = () => day; performance.now = () => now; for (let k = 0; k < 40; k++) { now += 100; en.frame(0.1, now); } en.time = 1000; A = shot(); A2 = shot(); put(all); B = shot(); } finally { Date.now = D; delete performance.now; put(part); }
    const cam = en.rig.cam, V = cam.position.clone(), w = en.canvas.clientWidth, h = en.canvas.clientHeight, px = (x, y, z) => { V.set(x, y, z).project(cam); return V.z > 1 || Math.abs(V.x) > 1 || Math.abs(V.y) > 1 ? null : [((V.x + 1) / 2) * w, ((1 - V.y) / 2) * h]; };
    const on = (hh, f) => { const was = city.heightData; city.heightData = hh.metres; try { return f(); } finally { city.heightData = was; } }, ground = (hh, x, z) => on(hh, () => Math.max(0, city.height(x, z))), of = (a) => { a.sort((x, y) => x - y); const q = (k) => +(a[Math.min(a.length - 1, Math.floor(a.length * k))] ?? 0).toFixed(2); return { n: a.length, median: q(0.5), p95: q(0.95), most: q(1) }; };
    const shift = (x, z, pad = 0) => { const q = px(x, ground(part, x, z) + pad, z), r = px(x, ground(all, x, z) + pad, z); return q && r ? Math.hypot(q[0] - r[0], q[1] - r[1]) : null; };
    const metres = [], pixels = []; let hits = 0, exact = 0; for (let j = 0.5; j < 45; j++) for (let i = 0.5; i < 80; i++) { const X = (i / 80) * w, Y = (j / 45) * h, a = on(part, () => city.ground(en.rig.ray(X, Y))), c = on(all, () => city.ground(en.rig.ray(X, Y))); if (!a || !c || c.x < m.gx0 || -c.z < m.gn0 || c.x > m.gx0 + (m.gw - 1) * m.cell || -c.z > m.gn0 + (m.gh - 1) * m.cell || ground(all, c.x, c.z) <= 1.2) continue; hits++; if (city.parts.has(`${Math.floor(c.x / 4000)}_${Math.floor(-c.z / 4000)}`)) exact++; metres.push(Math.hypot(a.x - c.x, a.z - c.z)); const q = px(a.x, ground(all, a.x, a.z), a.z), o = px(c.x, ground(all, c.x, c.z), c.z); if (q && o) pixels.push(Math.hypot(q[0] - o[0], q[1] - o[1])); }
    const names = []; for (const q of lb.labels.list) if (en.mpp >= q.lo && en.mpp <= q.hi && Math.hypot(q.x - cam.position.x, q.z - cam.position.z) < en.rig.pose.dist * 2.1) { const s = shift(q.x, q.z, q.pad ?? 0); if (s !== null) names.push(s); }
    const cars = [], up = []; const lines = [...Object.values(lb.fleet.rail).flatMap((r) => r.lines), ...Object.values(lb.fleet.bus).flat()], seen = new Set(); for (const l of lines) for (let k = 0; k < l.n; k++) { if (l.p[k * 4 + 2] !== -1) continue; const x = l.p[k * 4], z = l.p[k * 4 + 1], id = `${Math.round(x / 10)},${Math.round(z / 10)}`; if (seen.has(id)) continue; seen.add(id); if (Math.hypot(x - cam.position.x, z - cam.position.z) > en.rig.pose.dist * 4) continue; const s = shift(x, z); if (s !== null) { cars.push(s); up.push(Math.abs(ground(part, x, z) - ground(all, x, z))); } }
    en.manual = false; return { name, squares: city.parts.size, exact: +((100 * exact) / Math.max(1, hits)).toFixed(1), clicksMetres: of(metres), clicksPixels: of(pixels), namesPixels: of(names), vehiclesPixels: of(cars), vehiclesMetres: of(up), picture: diff(A.a, B.a), flicker: diff(A.a, A2.a), pngs: [A.png, B.png] };
  }, name);
  if (r.none) { console.log(name, 'no such view'); continue; } const { pngs, ...say } = r; console.log(JSON.stringify(say)); if (opt.out) pngs.forEach((s, i) => writeFileSync(join(opt.out, `${name.replace(/\W+/g, '-')}-${i ? 'all' : 'part'}.png`), Buffer.from(s.split(',')[1], 'base64')));
}
await b.close();
