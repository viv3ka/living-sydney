// Is the land whole, and drawn once, while the levels of detail change over? Zooms between two distances and checks every frame:
//   node tools/dev/handover.mjs http://localhost:8824/ [--perf region:2] [--against ""] [--from 40] [--to 80] [--frames 160] [--tiers high,mini] [--tilts 58,80] [--at -33.86,150.835] [--out folder] [--fault hole|twice|mask]
// For each square kilometre in view: how many of near tile, far tile and region square draw its land (one is right), and its buildings (one or none).
// For each far tile drawn: that its mask on the graphics card is the one it was given. Then the land alone is drawn on magenta with the sea left out,
// in passing and once all has come, and set against the --against page at rest: magenta where that page has land for two pixels about is a gap.
// The window is the benchmark's, 1600 by 900 at 2: where a region square takes over goes by the picture's height in pixels.
// --fault plants one, to show that the check finds it: a square's land left out, a square drawn over its far tiles, or a mask not sent.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { join } from 'node:path'; import { chromium } from 'playwright';
const o = { perf: 'region:2', against: '', from: 40, to: 80, frames: 160, tiers: 'high,mini', tilts: '58,80', at: '-33.86,150.835' }; let url = 'http://localhost:8824/';
for (let i = 2; i < process.argv.length; i++) { const a = process.argv[i]; if (a.startsWith('--')) o[a.slice(2)] = process.argv[++i]; else url = a; }
const LOCK = '/tmp/living-bench.lock', alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } }; let held = false;
for (;;) { try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); held = true; break; } catch (e) { if (e.code !== 'EEXIST') throw e; } let pid = 0; try { pid = +readFileSync(LOCK, 'utf8'); } catch { continue; } if (pid && !alive(pid)) { rmSync(LOCK, { force: true }); continue; } await new Promise((r) => setTimeout(r, 1000)); }
process.on('exit', () => { if (held) rmSync(LOCK, { force: true }); }); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(1));
const b = await chromium.launch({ headless: false, ...(process.env.LB_CHROMIUM ? { executablePath: process.env.LB_CHROMIUM } : {}), args: ['--ignore-gpu-blocklist', '--window-size=1600,900', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', ...(process.platform === 'darwin' ? ['--use-angle=metal'] : [])] });
async function open(perf, tier, fault) {
  const p = await (await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 })).newPage(); p.on('pageerror', (e) => console.log('ERROR ' + e)); const u = new URL(url); u.searchParams.set('bench', `pictures,fleet:0,tier:${tier}`); if (perf) u.searchParams.set('perf', perf);
  await p.goto(u.href, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.bench?.phase === 'done', null, { timeout: 120e3 });
  await p.evaluate(([lat, lon, fault]) => {
    const en = lb.e, C = en.city, R = en.r, gl = R.getContext(), W = 1000, H = 563; en.manual = true; lb.clock.setLight(13);
    const m = C.meta, x = (lon - m.lon0) * m.mLon, z = -(lat - m.lat0) * m.mLat, raf = () => new Promise(requestAnimationFrame), locs = new Map(); let sent = 0, wrong = 0, masks = 0;
    const V = en.rig.cam.position.constructor, RT = en.sRT.constructor, rt = new RT(W, H), px = new Uint8Array(W * H * 4), sph = { center: new V(), radius: 0 };
    const spy = (t) => { for (const q of t.objs) if (!q.userData.spy) { q.userData.spy = true; const which = t.kind === 'f' ? 'gmask' : 'bmask'; q.onAfterRender = (r, _s, _c, _g, mat) => { if (!mat.uniforms?.uMaskLo) return; const P = r.properties.get(mat).currentProgram.program; if (!locs.has(P)) locs.set(P, gl.getUniformLocation(P, 'uMaskLo')); const l = locs.get(P); if (!l) return; sent++; if (t[which]) masks++; if (gl.getUniform(P, l) !== (t[which] ?? 0)) wrong++; }; } };
    const lit = (t) => !!t && t.state === 2 && t.objs.some((q) => q.visible);
    if (fault) { const up = C.update.bind(C); C.update = (...a) => { up(...a); const sq = C.region?.shown[0], k = sq && [...C.region.land].find(([, l]) => l === sq)?.[0];
      if (fault === 'hole' && sq) sq.visible = false;
      if (fault === 'twice' && k) for (const t of C.tiles.values()) if (t.kind === 'f' && t.state === 2 && `${t.tx >> 2}_${t.ty >> 2}` === k) for (const q of t.objs) { q.visible = true; C.group.children.push(q); }
      if (fault === 'mask') for (const t of C.tiles.values()) if (t.kind === 'f' && t.gmask) for (const q of t.objs) q.onBeforeRender = () => {}; }; }
    window.__h = {
      async step(dist, tilt) { for (const t of C.tiles.values()) if (t.kind === 'f' || t.kind === 'l') spy(t); sent = wrong = masks = 0; en.rig.snap({ x, z, dist, az: 0, tilt }); en.frame(1 / 60, performance.now()); await raf();
        let once = 0, none = 0, coming = 0, twice = 0, built2 = 0, squares = 0; const bad = []; if (C.region) for (const l of C.region.land.values()) if (l.visible) squares++;
        for (const k of C.have.f) { const [tx, ty] = k.split('_').map(Number), f = C.tiles.get('f' + k), l = C.tiles.get('l' + k), sq = `${tx >> 2}_${ty >> 2}`, reg = !!C.region?.land.get(sq)?.visible;
          for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const gx = tx * 4 + i, gy = ty * 4 + j, bit = 2 ** (j * 4 + i); sph.center.set(gx * 1000 + 500, 60, -(gy * 1000 + 500)); sph.radius = 700; if (!en.frustum.intersectsSphere(sph)) continue;
            const g = C.tiles.get(`g${gx}_${gy}`), off = (t, w) => (((t?.[w] ?? 0) / bit) & 1) === 1, near = lit(g) || (g?.state === 2 && !g.objs.length), far = f?.state === 2 && (lit(f) || !f.objs.length) && !off(f, 'gmask'), n = +near + +far + +reg;
            if (n === 1) once++; else if (n > 1) { twice++; bad.push(`${gx}_${gy} twice`); } else if (f?.state !== 2) coming++; else { none++; bad.push(`${gx}_${gy} none`); }
            const h = +(lit(C.tiles.get(`b${gx}_${gy}`)) || lit(C.tiles.get(`m${gx}_${gy}`))) + +(lit(l) && !off(l, 'bmask')) + +(reg && lit(C.tiles.get('r' + sq))); if (h > 1 && l) built2++; } }
        return { once, none, coming, twice, built2, squares, sent, masks, wrong, bad: bad.slice(0, 3), draws: R.info.render.calls }; },
      async rest(dist, tilt) { let calm = 0; for (let k = 0; k < 1500 && calm < 5; k++) { await this.step(dist, tilt); calm = C.pending === 0 && C.queue.length === 0 && C.inflight === 0 && C.ready.length === 0 ? calm + 1 : 0; } return calm >= 5; },
      land() { const was = R.getRenderTarget(), old = R.getClearAlpha(), seaWas = C.sea.visible; C.sea.visible = false; R.setRenderTarget(rt); R.setClearColor(0xff00ff, 1); R.clear(); R.render(C.group, en.rig.cam); R.readRenderTargetPixels(rt, 0, 0, W, H, px); R.setClearColor(0x000000, old); C.sea.visible = seaWas; R.setRenderTarget(was); let s = ''; for (let i = 0; i < px.length; i += 4) s += px[i] === 255 && px[i + 1] === 0 && px[i + 2] === 255 ? '.' : '#'; return s; },
      shot() { en.frame(0, performance.now()); return en.canvas.toDataURL('image/png').split(',')[1]; },
    };
  }, [...o.at.split(',').map(Number), fault]); return p;
}
const W = 1000, H = 563, gap = (a, ref) => { let n = 0; for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) { if (a[y * W + x] !== '.') continue; let all = true; for (let j = -2; j <= 2 && all; j++) for (let i = -2; i <= 2; i++) if (ref[(y + j) * W + x + i] !== '#') { all = false; break; } if (all) n++; } return n; };
const F = +o.from, T = +o.to, N = +o.frames, marks = Array.from({ length: 11 }, (_, i) => F + ((T - F) * i) / 10); let fail = 0; if (o.out) mkdirSync(o.out, { recursive: true });
for (const tier of o.tiers.split(',')) for (const tilt of o.tilts.split(',').map(Number)) {
  const was = await open(o.against, tier), now = await open(o.perf, tier, o.fault), sum = { frames: 0, once: 0, none: 0, coming: 0, twice: 0, built2: 0, sent: 0, masks: 0, wrong: 0, squares: [99, 0], draws: [9999, 0] }, bad = new Set(), passing = {}, still = {}, ref = {}; let late = 0;
  for (const d of marks) { if (!(await was.evaluate(([d, t]) => __h.rest(d * 1000, t), [d, tilt]))) console.log(`the old page was not at rest at ${d} km`); ref[d] = await was.evaluate(() => __h.land()); }
  for (const way of [1, -1, 1, -1]) for (let k = 0; k <= N; k++) { const f = way > 0 ? k / N : 1 - k / N, km = F + (T - F) * f, r = await now.evaluate(([d, t]) => __h.step(d * 1000, t), [km, tilt]);
    sum.frames++; for (const q of ['once', 'none', 'coming', 'twice', 'built2', 'sent', 'masks', 'wrong']) sum[q] += r[q]; for (const q of ['squares', 'draws']) sum[q] = [Math.min(sum[q][0], r[q]), Math.max(sum[q][1], r[q])]; r.bad.forEach((v) => bad.add(`${km.toFixed(1)} km ${v}`));
    const mark = marks.find((d) => Math.abs(d - km) < (T - F) / N / 2.01); if (mark !== undefined) { if (r.coming) late++; else passing[mark] = Math.max(passing[mark] ?? 0, gap(await now.evaluate(() => __h.land()), ref[mark])); } }
  for (const d of marks) { await now.evaluate(([d, t]) => __h.rest(d * 1000, t), [d, tilt]); { const l = await now.evaluate(() => __h.land()); still[d] = gap(l, ref[d]); if (o.out) writeFileSync(join(o.out, `${tier}-${tilt}-${d}.land`), l + ref[d]); } if (o.out) writeFileSync(join(o.out, `${tier}-${tilt}-${d}.png`), Buffer.from(await now.evaluate(() => __h.shot()), 'base64')); }
  if (sum.none || sum.twice || sum.built2 || sum.wrong || Object.values(still).some((n) => n) || Object.values(passing).some((n) => n)) fail++;
  console.log(`${tier}, tilt ${tilt}: ${JSON.stringify(sum)}\n  gap pixels in passing ${JSON.stringify(passing)}${late ? ` (${late} pictures left out, far tiles still coming)` : ''}\n  at rest ${JSON.stringify(still)}${bad.size ? '\n  ' + [...bad].slice(0, 6).join('; ') : ''}`);
  await was.context().close(); await now.context().close();
}
await b.close(); process.exitCode = fail ? 1 : 0;
