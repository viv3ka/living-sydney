// Whether two baked cities' tiles draw the same picture, pixel for pixel, and what a frame of each costs. One page is
// opened on the old city and stopped at each view; the frame is drawn and read back, the tiles in use (KINDS, bmlgft unless
// given) are exchanged for the new city's through the page's own code, the same frame is drawn again, and the old ones are put back and
// drawn once more: that third picture is the control, and says that nothing but the tiles came between the first two.
//   CITY=sydney npm run build
//   node tools/bake/same_picture.mjs sydney <old city folder> <new city folder> [out folder] [port]
// ONLY=opera|bridge takes the views so named; FULL=1 draws every tree a tile holds; TREES=0 leaves the trees out, whose own flicker by day shows in the control; PART=1/3 takes every third view, so that parts can run side by side, each on its own port; TIME=1 times frames as well (run it
// alone); LB_CHROME names a browser where Playwright's own is not installed; LOOKS="name:x,z,dist,az,tilt;…" gives other views.
process.removeAllListeners('warning'); // Node's note that it strips types
import { createServer } from 'node:http'; import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { extname, join } from 'node:path'; import { stripTypeScriptTypes } from 'node:module';
import { chromium } from 'playwright';
const [id, A, B, out = '', port = '8825'] = process.argv.slice(2), W = 1600, H = 900, def = JSON.parse(readFileSync(`shared/cities/${id}.json`, 'utf8')), [part, parts] = (process.env.PART ?? '1/1').split('/').map(Number);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.json': 'application/json', '.wasm': 'application/wasm' };
const srv = createServer((q, r) => {
  const rel = decodeURIComponent(new URL(q.url, 'http://x').pathname).slice(1) || 'index.html';
  if (rel === 'codec.js') { r.writeHead(200, { 'content-type': 'text/javascript' }).end(stripTypeScriptTypes(readFileSync('web/src/engine/codec.ts', 'utf8'))); return; }
  const f = rel.startsWith('city/') ? join(A, rel.slice(5)) : rel.startsWith('new/') ? join(B, rel.slice(4)) : join('dist', id, rel);
  for (const enc of ['.gz', '']) if (!rel.includes('..') && !rel.startsWith('api/') && existsSync(f + enc)) { r.writeHead(200, { 'content-type': MIME[extname(f)] ?? 'application/octet-stream', ...(enc ? { 'content-encoding': 'gzip' } : {}) }).end(readFileSync(f + enc)); return; }
  r.writeHead(404).end();
}).listen(+port, '127.0.0.1');
const meta = JSON.parse(readFileSync(join(A, 'meta.json'), 'utf8')), have = new Set(meta.tiles.b.map((t) => t.join()));
const views = (process.env.LOOKS ? process.env.LOOKS.split(';').map((s) => { const [n, p] = s.split(':'); return [n, ...p.split(',').map(Number)]; })
  : [{ ...def.opening, name: 'Opening' }, ...def.views].map((v) => [v.name, (v.lon - meta.lon0) * meta.mLon, -(v.lat - meta.lat0) * meta.mLat, v.dist, v.az, v.tilt]).filter(([, x, z, d]) => d < 30000 && have.has(`${Math.floor(x / 1000)},${Math.floor(-z / 1000)}`))).filter(([n]) => new RegExp(process.env.ONLY ?? '', 'i').test(n)).filter((_, i) => i % parts === part - 1);
const b = await chromium.launch({ ...(process.env.LB_CHROME ? { executablePath: process.env.LB_CHROME } : { channel: 'chromium' }), headless: false, args: ['--ignore-gpu-blocklist', `--window-size=${W},${H}`, '--disable-frame-rate-limit', '--disable-gpu-vsync', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling'] });
const errs = new Set(), p = await (await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 })).newPage();
p.on('pageerror', (e) => errs.add(e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/404|EventSource|api\//.test(m.text())) errs.add(m.text().slice(0, 300)); });
await p.addInitScript(() => { localStorage.setItem('lb.met', 'true'); localStorage.setItem('lb.quality', '"high"');
  // while a view is being drawn every clock stands and the random numbers start again at each frame
  const now = performance.now.bind(performance), D = Date, R = Math.random, F = (globalThis.F = { on: false, now, at: 0, day: D.now(), s: 0 }); performance.now = () => (F.on ? F.at : now());
  globalThis.Date = class extends D { constructor(...a) { if (a.length || !F.on) super(...a); else super(F.day); } static now() { return F.on ? F.day : D.now(); } };
  Math.random = () => (F.on ? (F.s = (F.s * 16807 + 11) % 2147483647) / 2147483647 : R()); });
await p.goto(`http://127.0.0.1:${port}/?perf=none${process.env.TREES === '0' ? '&bare' : ''}`, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.app && !document.querySelector('.boot'), null, { timeout: 60000 });
await p.evaluate(async ([KINDS, full]) => {
  const { decodeTile } = await import(new URL('codec.js', location.href).href), e = lb.e, C = e.city, gl = e.r.getContext(), px = new Uint8Array(4);
  // the frame as it stands, again and again the same: no time passes, and the mirror and the shadow are drawn in each
  const draw = () => { F.s = 7; e.time = 100; e.sDirty = true; e.rTick = 1; e.frame(0, F.at); };
  const read = () => { const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, u = new Uint8Array(w * h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, u); return u; };
  // FULL=1: every tree a tile holds is drawn, not the first part of them the page draws further off
  if (full) { const was = C.update.bind(C); C.update = (...a) => { was(...a); for (const t of C.tiles.values()) for (const o of t.objs) if (o.userData.n) o.geometry.instanceCount = o.userData.n; }; }
  const T = (globalThis.T = { shots: [] });
  T.swap = async (from) => { let n = 0; await Promise.all([...C.tiles.values()].filter((t) => t.state === 2 && KINDS.includes(t.kind)).map(async (t) => {
    const r = await fetch(`${from}/${t.kind}/${t.tx}_${t.ty}.bin`); if (!r.ok) throw new Error(`${from} lacks ${t.key}`); const { head, s } = decodeTile(await r.arrayBuffer()), was = t.objs, bytes = t.bytes;
    t.objs = []; C.build(t, { head, s, bytes });
    // the page's objects stay, so that tiles are drawn in the order they were; only what they draw is exchanged
    t.objs.forEach((o, i) => { C.group.remove(o); was[i].geometry.dispose(); was[i].geometry = o.geometry; if (t.trees?.mesh === o) t.trees.mesh = was[i]; }); t.objs = was; n++; })); C.near.last.set(1e9, 0, 0); return n; };
  T.take = () => { for (let i = 0; i < (T.shots.length ? 6 : 60); i++) draw(); T.shots.push(read()); return e.r.info.render.triangles; };
  T.diff = (i, j) => { const m = T.shots[i], n = T.shots[j]; let d = 0, most = 0; for (let k = 0; k < m.length; k += 4) { const q = Math.max(Math.abs(m[k] - n[k]), Math.abs(m[k + 1] - n[k + 1]), Math.abs(m[k + 2] - n[k + 2])); if (q) { d++; if (q > most) most = q; } } return [d, most]; };
  T.png = () => { draw(); return e.r.domElement.toDataURL(); };
  // the building tiles alone, depth only, into a target of 16 x 16: next to no pixels, so what is left is the vertices' cost
  let rt = null; T.verts = () => { rt ??= e.sRT.clone(); if (rt.width !== 16) rt.setSize(16, 16); const list = [...C.tiles.values()].filter((t) => 'bml'.includes(t.kind)).flatMap((t) => t.objs).filter((o) => o.visible), run = (n) => { for (let i = 0; i < n; i++) e.drawList(list, e.rig.cam, rt, true); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); e.r.setRenderTarget(null); }; run(10); const t = F.now(); run(100); return (F.now() - t) / 100; };
  // n frames one after another, and a pixel read back so that the GPU has finished them
  T.time = () => { const run = (n) => { for (let i = 0; i < n; i++) draw(); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; run(4); const t = F.now(); run(30); return (F.now() - t) / 30; };
}, [process.env.KINDS ?? 'bmlgft', process.env.FULL === '1']);
if (out) mkdirSync(out, { recursive: true }); let bad = 0; const med = (v) => v.sort((x, y) => x - y)[v.length >> 1].toFixed(2), save = async (n) => { if (out) writeFileSync(join(out, n + '.png'), Buffer.from((await p.evaluate(() => T.png())).split(',')[1], 'base64')); };
for (const [name, x, z, dist, az, tilt] of views) {
  const pose = { x, z, dist, az, tilt };
  await p.evaluate((pose) => { F.on = false; lb.e.manual = false; lb.e.rig.follow = null; lb.e.rig.snap(pose); lb.labels.on = false; if (location.search.includes('bare')) lb.e.city.showTrees = false; }, pose);
  await p.waitForTimeout(500); await p.waitForFunction(() => lb.e.city.pending === 0 && lb.e.city.stats().queue === 0 && lb.e.city.ready.length === 0, null, { timeout: 45000 }).catch(() => errs.add(name + ': tiles still coming'));
  for (const light of [13, 21.5]) {
    await p.evaluate((l) => { F.on = false; lb.e.manual = false; lb.clock.setLight(l); }, light); await p.waitForTimeout(400); await p.evaluate(() => { lb.e.manual = true; T.shots = []; F.at = F.now(); F.on = true; }); await p.waitForTimeout(50);
    const n = `${name.replace(/\W+/g, '-').toLowerCase()}-${light > 19 ? 'night' : 'day'}`, t0 = await p.evaluate(() => T.take()); await save(n + '-old');
    const tiles = await p.evaluate(() => T.swap('new')), t1 = await p.evaluate(() => T.take()); await save(n + '-new');
    let ms = ''; if (process.env.TIME === '1' && light < 19) { const a = [], c = [], q = [], r = []; for (let i = 0; i < 9; i++) { c.push(await p.evaluate(() => T.time())); r.push(await p.evaluate(() => T.verts())); await p.evaluate(() => T.swap('city')); a.push(await p.evaluate(() => T.time())); q.push(await p.evaluate(() => T.verts())); if (i < 8) await p.evaluate(() => T.swap('new')); }
      ms = `; ms a frame ${med(a)} -> ${med(c)}, least ${Math.min(...a).toFixed(2)} -> ${Math.min(...c).toFixed(2)}; buildings' vertices ${med(q)} -> ${med(r)}, least ${Math.min(...q).toFixed(2)} -> ${Math.min(...r).toFixed(2)}`; } else await p.evaluate(() => T.swap('city'));
    await p.evaluate(() => T.take()); const [[d, most], [c]] = await p.evaluate(() => [T.diff(0, 1), T.diff(0, 2)]); bad += d > 0 || c > 0;
    console.log(`${n.padEnd(30)} ${tiles} tiles; ${d} pixels differ${d ? `, by at most ${most} of 255` : ''}; control ${c}; triangles ${t0} -> ${t1}${ms}`);
  }
}
if (errs.size) console.log([...errs].slice(0, 8).join('\n')); console.log(bad || errs.size ? `${bad} pictures differ` : 'every picture the same'); await b.close(); srv.close(); process.exit(bad || errs.size ? 1 : 0);
