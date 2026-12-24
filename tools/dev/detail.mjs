// What each view of the benchmark's flight draws, by kind of tile, by pass and by distance (docs/performance/D-detail.md).
//   node tools/dev/detail.mjs <url> [--stops=8] [--tier=high] [--hour=13] [--time] [--json=out.json] [--looks="name:lat,lon,dist,az,tilt;…"]
// Every draw is counted as three.js makes it, the shadow map and the reflection included, whether or not that frame would have drawn them.
// `px a triangle` is the ground a kind's tiles cover on the screen, over the triangles they spend on it: under one, no display can show them.
// --looks takes these views in place of the flight's. --sets="name:key=value,key=value;…" sets fields of the City on the one page, turn about with it as it is, and gives each one's
// triangles, draws and milliseconds; with --shots=folder, its picture at --hours=13 too.
// --time also gives a frame's milliseconds one at a time with the queue drained, all as it is and with each kind hidden in turn.
import { chromium } from 'playwright'; import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
const [url, ...rest] = process.argv.slice(2), opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return i < 0 ? [a.slice(2), true] : [a.slice(2, i), a.slice(i + 1)]; })), u = new URL(url), tiers = String(opt.tier ?? 'high').split(',');
const LOCK = '/tmp/living-bench.lock', alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } }; let held = false; const drop = () => { if (held) rmSync(LOCK, { force: true }); held = false; }; process.on('exit', drop); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(1));
if (opt.time || opt.sets) for (;;) { try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); held = true; break; } catch (e) { if (e.code !== 'EEXIST') throw e; } const pid = +(existsSync(LOCK) ? readFileSync(LOCK, 'utf8') : 0); if (pid && !alive(pid)) rmSync(LOCK, { force: true }); else await new Promise((r) => setTimeout(r, 1000)); }
const all = []; for (const tier of tiers) {
  u.searchParams.set('bench', `pictures,stops:${opt.stops ?? 8},tier:${tier},fleet:0`);
  const b = await chromium.launch({ executablePath: process.env.LB_CHROME || undefined, headless: false, args: ['--ignore-gpu-blocklist', '--window-size=1600,990', '--use-angle=' + (process.platform === 'darwin' ? 'metal' : 'gl'), '--disable-frame-rate-limit', '--disable-gpu-vsync', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
  try {
    const p = await (await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 })).newPage(); p.on('pageerror', (e) => console.error('page:', e.message)); await p.goto(u.href, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.bench?.phase === 'done', null, { timeout: 120e3 });
    if (opt.looks) await p.evaluate((L) => { const m = lb.e.city.meta; lb.bench.stops = L.split(';').map((s) => { const [name, v] = s.split(':'), [lat, lon, dist, az, tilt] = v.split(',').map(Number); return { name, pose: { x: (lon - m.lon0) * m.mLon, z: -(lat - m.lat0) * m.mLat, dist, az, tilt } }; }); }, opt.looks);
    const n = await p.evaluate(() => lb.bench.stops.length); if (opt.sets) { await sets(p, n, tier); continue; }
    for (let i = 0; i < n; i++) {
      const v = await p.evaluate(async ([i, hour, time]) => {
        const e = lb.e, C = e.city, s = lb.bench.stops[i], sleep = (ms) => new Promise((r) => setTimeout(r, ms)); e.manual = false; lb.clock.setLight(hour); e.rig.snap(s.pose); await sleep(800); for (let k = 0, calm = 0; k < 400 && calm < 6; k++) { calm = C.pending === 0 ? calm + 1 : 0; await sleep(100); }
        const NAME = { g: ['near ground', { 0: 'land', 1: 'overlay', 4: 'water', 6: 'bridges' }], f: ['far ground', { 0: 'land', 1: 'overlay', 4: 'water' }], b: ['buildings, full', {}], m: ['buildings, middle', {}], l: ['buildings, far', {}], t: ['trees', { 30: 'lamps' }] }, who = new Map(); for (const t of C.tiles.values()) for (const o of t.objs) who.set(o, t);
        const near = new Set(C.near.group.children), rows = {}, cam = e.rig.cam, r = e.r, was = r.renderBufferDirect, W = e.post.w, H = e.post.h; let pass = 'eye';
        r.renderBufferDirect = function (c, sc, g, m, o, gr) { const t = who.get(o), nt = near.has(o), N = t && NAME[t.kind], kind = nt ? 'trees drawn whole' : N ? N[0] + (N[1][o.renderOrder] ? ': ' + N[1][o.renderOrder] : t.kind === 't' ? (g.index.count > 100 ? ', near form' : ', far form') : '') : 'else', tri = o.isPoints ? 0 : ((g.index?.count ?? g.getAttribute('position')?.count ?? 0) / 3) * (g.isInstancedBufferGeometry ? g.instanceCount : 1); const x = ((rows[kind] ??= {})[pass] ??= { draws: 0, tris: 0, verts: 0, trees: 0 }); x.draws++; x.tris += tri; x.trees += g.isInstancedBufferGeometry ? g.instanceCount : 0; was.call(this, c, sc, g, m, o, gr); };
        const shadow = e.shadow.bind(e), reflect = e.reflect.bind(e); e.shadow = () => { pass = 'shadow'; e.sDirty = true; shadow(); pass = 'eye'; }; e.reflect = () => { pass = 'mirror'; e.rTick = 1; reflect(); pass = 'eye'; }; e.manual = true; await sleep(50); e.frame(0, performance.now());
        delete r.renderBufferDirect; if (r.renderBufferDirect !== was) r.renderBufferDirect = was; delete e.shadow; delete e.reflect;
        // the screen each kind's shown tiles cover, from their footprints on the sea, cut at the screen's edges by sampling
        const cover = {}, V = lb.e.rig.cam.position.constructor, q = new V(), count = {}; for (const t of C.tiles.values()) { if (!t.objs.some((o) => o.visible)) continue; const S = 'fl'.includes(t.kind) ? 4000 : 1000, K = 16; let a = 0; for (let j = 0; j < K; j++) for (let k = 0; k < K; k++) { const P = [[0, 0], [1, 0], [0, 1]].map(([dx, dz]) => { q.set(t.cx - S / 2 + ((k + dx) * S) / K, 5, t.cz - S / 2 + ((j + dz) * S) / K).applyMatrix4(cam.matrixWorldInverse); if (q.z > -1) return null; q.applyMatrix4(cam.projectionMatrix); return [q.x, q.y]; }); if (P.some((x) => !x) || Math.abs(P[0][0]) > 1 || Math.abs(P[0][1]) > 1) continue; a += (Math.abs((P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[2][0] - P[0][0]) * (P[1][1] - P[0][1])) * W * H) / 4; } cover[t.kind] = (cover[t.kind] ?? 0) + a; count[t.kind] = (count[t.kind] ?? 0) + 1; }
        let ms = null; if (time) {
          const gl = r.getContext(), px = new Uint8Array(4), one = () => { const t = performance.now(); e.sDirty = true; e.rTick = 1; e.frame(0, t); const c = performance.now() - t; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return [performance.now() - t, c]; };
          const med = (a) => a.sort((x, y) => x - y)[a.length >> 1], upd = C.update.bind(C), sets = { all: () => false, 'no trees': (t) => t.kind === 't', 'no near ground': (t) => t.kind === 'g', 'no far ground': (t) => t.kind === 'f', 'no buildings': (t) => 'bml'.includes(t.kind) }, got = {};
          for (let round = 0; round < 12; round++) for (const [k, hide] of Object.entries(sets)) { C.update = (...a) => { upd(...a); const gone = (o) => { const t = who.get(o); return (t && hide(t)) || (k === 'no trees' && near.has(o)); }; C.casters = C.casters.filter((o) => !gone(o)); for (const o of who.keys()) if (o.visible && gone(o)) o.visible = false; if (k === 'no trees') for (const o of near) o.visible = false; C.near.sig = ''; }; one(); const x = one(); (got[k] ??= []).push(x); }
          delete C.update; C.near.last.set(1e9, 0, 0); ms = Object.fromEntries(Object.entries(got).map(([k, a]) => [k, [med(a.map((x) => x[0])), med(a.map((x) => x[1]))]])); }
        e.manual = false; return { view: s.name, dist: Math.round(s.pose.dist), W, H, rows, cover, count, ms };
      }, [i, +(opt.hour ?? 13), !!opt.time]);
      all.push({ tier, ...v }); const sum = (k) => Object.values(v.rows).reduce((s, r) => s + Object.values(r).reduce((x, y) => x + y[k], 0), 0), T = sum('tris');
      console.log(`\n${tier} · ${v.view}, ${(v.dist / 1000).toFixed(1)} km · ${v.W}x${v.H} · ${sum('draws')} draws, ${(T / 1e6).toFixed(2)} M triangles`);
      for (const [k, r] of Object.entries(v.rows).sort((a, b) => Object.values(b[1]).reduce((s, x) => s + x.tris, 0) - Object.values(a[1]).reduce((s, x) => s + x.tris, 0))) console.log('  ' + k.padEnd(24) + ['eye', 'shadow', 'mirror'].map((q) => (r[q] ? `${q} ${String(r[q].draws).padStart(4)} ${(r[q].tris / 1000).toFixed(0).padStart(6)}k` : '').padEnd(22)).join(''));
      const ey = (re) => Object.entries(v.rows).filter(([k]) => re.test(k)).reduce((s, [, r]) => s + (r.eye?.tris ?? 0), 0); console.log('  px a triangle: ' + [['g', /^near ground/], ['f', /^far ground/], ['b', /, full/], ['m', /, middle/], ['l', /ings, far/], ['t', /^trees,/]].filter(([k, re]) => v.cover[k] && ey(re)).map(([k, re]) => `${k} ${(v.cover[k] / ey(re)).toFixed(1)} (${v.count[k]} tiles)`).join('  '));
      if (v.ms) console.log('  ms, whole (CPU): ' + Object.entries(v.ms).map(([k, [a, c]]) => `${k} ${a.toFixed(1)} (${c.toFixed(1)})`).join('  '));
    }
  } finally { await b.close(); }
}
if (opt.json) writeFileSync(opt.json, JSON.stringify(all, null, 1));

/** Each view as it is and under each of --sets: what a frame draws and costs, one at a time with the queue drained, shadow and reflection drawn in each, and frames back to back. */
async function sets(p, n, tier) {
  const S = [['as it is', {}], ...String(opt.sets).split(';').map((s) => { const [name, v] = s.split(':'); return [name, Object.fromEntries(v.split(',').map((e) => { const [k, x] = e.split('='); return [k, x === 'true' ? true : x === 'false' ? false : Number(x)]; }))]; })];
  if (opt.shots) mkdirSync(opt.shots, { recursive: true });
  for (let i = 0; i < n; i++) {
    const r = await p.evaluate(async ([i, S, hour]) => {
      const e = lb.e, C = e.city, s = lb.bench.stops[i], sleep = (ms) => new Promise((r) => setTimeout(r, ms)), was = Object.fromEntries(S.flatMap(([, v]) => Object.keys(v)).map((k) => { if (!(k in C)) throw new Error('the City has no ' + k); return [k, C[k]]; })), put = (v) => Object.assign(C, was, v);
      e.manual = false; lb.clock.setLight(hour); e.rig.snap(s.pose); await sleep(800); for (let k = 0, calm = 0; k < 400 && calm < 6; k++) { calm = C.pending === 0 ? calm + 1 : 0; await sleep(100); } e.manual = true; await sleep(50);
      const gl = e.r.getContext(), px = new Uint8Array(4), drain = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }, frame = (shadow) => { e.sDirty = shadow; if (!shadow) e.sAge = 0; e.frame(0, performance.now()); }, med = (a) => a.sort((x, y) => x - y)[a.length >> 1], got = S.map(() => ({ one: [], run: [], still: [] }));
      for (let round = 0; round < 15; round++) for (let j = 0; j < S.length; j++) {
        put(S[j][1]); frame(true); e.rTick = 1; frame(true); const g = got[j], I = e.r.info.render; g.draws = I.calls; g.tris = I.triangles; drain(); let t = performance.now(); e.rTick = 1; frame(true); drain(); g.one.push(performance.now() - t);
        for (const [k, shadow] of [['run', true], ['still', false]]) { t = performance.now(); for (let q = 0; q < 8; q++) frame(shadow); drain(); g[k].push((performance.now() - t) / 8); }
      }
      put({}); e.manual = false; return { name: s.name, got: got.map((g) => ({ ...g, one: med(g.one), run: med(g.run), still: med(g.still) })) };
    }, [i, S, +(opt.hour ?? 13)]);
    console.log(`\n${tier} · ${r.name}`); r.got.forEach((g, j) => console.log('  ' + S[j][0].padEnd(28) + `${String(g.draws).padStart(5)} draws ${(g.tris / 1e6).toFixed(2).padStart(6)} M triangles   one frame ${g.one.toFixed(2).padStart(6)} ms   back to back, moving ${g.run.toFixed(2).padStart(6)}   still ${g.still.toFixed(2).padStart(6)}`)); all.push({ tier, view: r.name, sets: r.got.map((g, j) => ({ set: S[j][0], ...g })) });
    if (opt.shots) for (const hour of String(opt.hours ?? 13).split(',').map(Number)) for (const [name, v] of S) { const png = await p.evaluate(async ([i, hour, v]) => { const C = lb.e.city, was = Object.fromEntries(Object.keys(v).map((k) => [k, C[k]])); Object.assign(C, v); lb.e.sDirty = true; const r = await lb.bench.picture(i, hour); Object.assign(C, was); return r.png; }, [i, hour, v]); writeFileSync(`${opt.shots}/${tier}-${r.name}-${hour}-${name}.png`.replace(/ /g, '_'), Buffer.from(png.split(',')[1], 'base64')); }
  }
}
