/** CPU time per frame by section, with a seeded synthetic fleet, and a check that a switch draws the same picture.
 *
 *    node tools/dev/cpu.mjs time  url [perf=none,defaults] [views=opening,street,city] [fleet=500,2000,8000] [rounds=1] [out=file.json]
 *    node tools/dev/cpu.mjs prof  url ...        the same, with V8's CPU profile and allocation sample by function
 *    node tools/dev/cpu.mjs diff  url perf=none,none,defaults ...   the picture under each ?perf against the first's, frame for frame
 *
 *  Separate ?perf values with `,`, and switches within one with `+` (perf=none,none+fleetCull);
 *  `+nopeople` draws no one, to show how much of a picture they are. The page's clock is the tool's
 *  from the moment the city has loaded: each frame advances it a sixtieth of a second, the random numbers are seeded and the
 *  feed is cut, so two runs of the same code see the same vehicles at the same places. */
import { writeFileSync, mkdirSync, readFileSync, rmSync } from 'node:fs';
import { chromium } from 'playwright';
/** LB_CHROMIUM names a Chromium to run where Playwright's own is not installed */
const launch = (w, h, extra) => chromium.launch({ ...(process.env.LB_CHROMIUM ? { executablePath: process.env.LB_CHROMIUM } : { channel: 'chromium' }), headless: false, args: ['--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', `--window-size=${w},${h}`, ...extra] });
const [mode = 'time', url = 'http://localhost:8824/', ...rest] = process.argv.slice(2), opt = Object.fromEntries(rest.map((s) => { const i = s.indexOf('='); return [s.slice(0, i), s.slice(i + 1)]; }));
const list = (s) => s.split(',').filter(Boolean), PERF = list(opt.perf ?? 'none'), FLEETS = list(opt.fleet ?? '500,2000,8000').map(Number), ROUNDS = +(opt.rounds ?? 1), FRAMES = +(opt.frames ?? 240), W = +(opt.w ?? 1600), H = +(opt.h ?? 900), HOUR = +(opt.hour ?? 13.2);
const T0 = Date.UTC(2026, 11, 21, 2, 12, 0); // a Monday, 1.12 pm in Sydney
const VIEWS = list(opt.views ?? 'opening,street,city'), out = {}, shots = opt.shots; if (shots) mkdirSync(shots, { recursive: true });

/** one timing at a time on a machine: the lock tools/dev/bench.mjs takes, naming the process that holds it */
const LOCK = '/tmp/living-bench.lock'; let held = false; process.on('exit', () => { if (held) rmSync(LOCK, { force: true }); }); for (const x of ['SIGINT', 'SIGTERM']) process.on(x, () => process.exit(1));
if (mode !== 'diff') while (!held) { try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); held = true; } catch (e) { if (e.code !== 'EEXIST') throw e; let pid = 0; try { pid = +readFileSync(LOCK, 'utf8'); } catch { continue; } let alive = true; try { process.kill(pid, 0); } catch { alive = false; } if (pid && !alive) rmSync(LOCK, { force: true }); else await new Promise((r) => setTimeout(r, 1000)); } }
/** in the page, before anything runs: the clock and the random numbers */
const early = () => {
  const real = performance.now.bind(performance), date = Date.now.bind(Date); window.__real = real; window.__fake = null; window.__epoch = 0;
  performance.now = () => (window.__fake === null ? real() : window.__fake); Date.now = () => (window.__fake === null ? date() : window.__epoch + window.__fake);
  let s = 1; const rnd = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; Math.random = rnd; window.__seed = (n) => { s = n; };
  localStorage.setItem('lb.met', 'true'); localStorage.setItem('lb.quality', '"high"'); localStorage.setItem('lb.birdsong', 'false');
};
/** in the page: the harness */
const harness = ([T0, HOUR]) => {
  const { e, fleet, live, world, labels, clock } = lb, city = e.city, h = (window.__h = { sec: {}, n: 0 });
  e.manual = true; live.es?.close(); live.es = null; live.start = () => {}; live.skew = 0; live.clock = () => {}; live.entities.clear(); live.events.clear(); live.env.clear(); fleet.clear(); world.invalidate(); clock.setLight(HOUR);
  window.__fake = 1e6; window.__epoch = T0 - 1e6; e.auto = false;
  // sections: each a method timed on its own, inclusive
  h.wrap = (name, o, k) => { const f = o[k]; if (!f || f.__w) return; const w = function (...a) { const t = __real(); try { return f.apply(this, a); } finally { h.sec[name] = (h.sec[name] ?? 0) + __real() - t; } }; w.__w = f; o[k] = w; };
  h.wrapAll = () => { h.wrap('fleet.update', fleet, 'update'); h.wrap('world.update', world, 'update'); h.wrap('labels.update', labels, 'update'); h.wrap('city.update (with people and trees)', city, 'update'); if (city.people) { h.wrap('people.update', city.people, 'update'); } h.wrap('trees near.update', city.near, 'update'); h.wrap('shadow pass', e, 'shadow'); h.wrap('reflection pass', e, 'reflect'); h.wrap('main passes', e.post, 'render');
    // each draw three.js makes, by whose it is
    const own = new Map(), whose = (o) => { let w = own.get(o); if (w) return w; for (let q = o; q; q = q.parent) { if (q === fleet.group || q === fleet.lines) w = 'fleet'; else if (q === world.group) w = 'marks'; else if (city.people && q === city.people.group) w = 'people'; else if (q === city.near.group) w = 'near trees'; else if (q === city.group) w = 'city'; if (w) break; } if (w || o.parent) own.set(o, w ?? 'other'); return w ?? 'other'; };
    h.objects = () => { const n = (g) => { let c = 0; g?.traverse(() => c++); return c; }; return { people: n(city.people?.group), city: n(city.group), all: n(e.scene) }; }; const f = e.r.renderBufferDirect; e.r.renderBufferDirect = (c, sc, g, m, o, gr) => { const t = __real(); f(c, sc, g, m, o, gr); const k = 'draw: ' + whose(o); h.sec[k] = (h.sec[k] ?? 0) + __real() - t; h.sec[k + ' (draws)'] = (h.sec[k + ' (draws)'] ?? 0) + 1; }; };
  /** a moving eye: a slow turn and drift about the view, the same for every run */
  h.move = null; h.moving = (on) => { h.move = on ? { p: { ...e.rig.pose }, i: 0 } : null; };
  // the scene's own groups, for what each costs to draw: three's renderObjects is not reachable, so hidden and shown in turn by the caller
  h.step = (dt = 1 / 60) => { if (h.move) { const { p } = h.move, i = ++h.move.i, a = i * 0.004; e.rig.snap({ ...p, az: p.az + i * 0.06, x: p.x + Math.sin(a) * p.dist * 0.25, z: p.z + (1 - Math.cos(a)) * p.dist * 0.1 }); } window.__fake += dt * 1000; h.feed?.(); e.frame(dt, performance.now()); };
  h.settle = async () => { for (let i = 0, calm = 0; i < 1500 && calm < 20; i++) { h.step(i < 400 ? 0.1 : 1 / 60); calm = city.pending === 0 && city.stats().queue === 0 ? calm + 1 : 0; await new Promise((r) => requestAnimationFrame(r)); } };
  /** N vehicles on the city's own lines: nine in ten on bus lines, the rest trains, ferries, ships and aircraft, each reporting every 15 s */
  h.fleet = (N) => {
    __seed(4242); fleet.clear(); live.entities.clear(); const buses = Object.entries(fleet.bus).flatMap(([r, ls]) => ls.filter((l) => l.len > 800).map((l) => [r, l])), rails = Object.entries(fleet.rail).filter(([, r]) => r.type !== 'ferry').flatMap(([r, x]) => x.lines.filter((l) => l.len > 800).map((l) => [r, l, x.type])), ferries = Object.entries(fleet.rail).filter(([, r]) => r.type === 'ferry').flatMap(([r, x]) => x.lines.map((l) => [r, l]));
    // a city with no routes baked: its buses start on its streets and go straight on, off every line
    const streets = lb.app.streets.length ? lb.app.streets : [['', 0, 0]]; const D = lb.__geo, at = { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }, pick = (l) => l[Math.floor(Math.random() * l.length)], cars = [];
    for (let i = 0; i < N; i++) {
      const u = Math.random(), kind = u < 0.9 || !rails.length ? 'bus' : u < 0.96 ? 'rail' : u < 0.97 && ferries.length ? 'ferry' : u < 0.985 ? 'vessel' : 'aircraft', src = kind === 'bus' ? (buses.length ? pick(buses) : null) : kind === 'rail' ? pick(rails) : kind === 'ferry' ? pick(ferries) : null;
      const c = { i, kind, src, s: src ? Math.random() * src[1].len : 0, v: kind === 'bus' ? 4 + Math.random() * 9 : kind === 'rail' ? 10 + Math.random() * 12 : kind === 'aircraft' ? 80 + Math.random() * 60 : 3 + Math.random() * 5, sg: Math.random() < 0.5 || (src && src[1].dir >= 0) ? 1 : -1, next: Math.random() * 15000, stop: 0, x: (Math.random() - 0.5) * 60000, z: (Math.random() - 0.5) * 40000, h: Math.random() * 360 };
      if (kind === 'bus' && !buses.length) { const q = pick(streets); c.src = null; c.x = q[1]; c.z = q[2]; } if (kind === 'vessel') { c.x = 3000 + Math.random() * 14000; c.z = -2500 + (Math.random() - 0.5) * 3000; } cars.push(c);
    }
    const tell = (c, first) => {
      const dt = first ? 0 : 15; let x, z, hd, sp = c.v;
      if (c.src) { const P = c.src[1]; c.stop = !first && Math.random() < 0.2; if (c.stop) sp = 0; else c.s += c.sg * c.v * dt; if (c.s > P.len || c.s < 0) { if (P.dir >= 0) c.s = c.s < 0 ? P.len : 0; else { c.sg = -c.sg; c.s = Math.max(0, Math.min(P.len, c.s)); } } P.at(c.s, at); x = at.x + (Math.random() - 0.5) * 6; z = at.z + (Math.random() - 0.5) * 6; hd = ((Math.atan2(at.tx * c.sg, -at.tz * c.sg) * 180) / Math.PI + 360) % 360; }
      else { const a = (c.h * Math.PI) / 180; c.x += Math.sin(a) * c.v * dt; c.z -= Math.cos(a) * c.v * dt; if (Math.abs(c.x) > 40000 || Math.abs(c.z) > 30000) c.h = (c.h + 180) % 360; x = c.x; z = c.z; hd = c.h; }
      const k = c.kind === 'rail' ? { commuter: 'commuter', suburban: 'suburban', intercity: 'intercity', metro: 'metro', lightrail: 'lightrail', tram: 'tram', subway: 'metro' }[c.src[2]] ?? 'suburban' : c.kind;
      const E = { id: 'bench:' + c.i, kind: k, source: c.kind === 'bus' || c.src ? 'tfnsw-bench' : 'bench', label: 'Bench ' + c.i, lat: D.lat(z), lon: D.lon(x), heading: hd, speed: sp, t: Date.now(), basis: 'observed', props: { route: c.src?.[0], ...(c.src && c.src[1].dir >= 0 ? { dir: c.src[1].dir } : {}), ...(c.kind === 'vessel' ? { class: ['cargo', 'tug', 'sailing', 'passenger', 'fishing'][c.i % 5], length: 20 + (c.i % 7) * 25 } : {}), ...(c.kind === 'aircraft' ? { type: ['B738', 'A320', 'DH8D', 'B789', 'C172'][c.i % 5] } : {}) } };
      if (c.kind === 'aircraft') E.alt = 300 + (c.i % 40) * 200; live.entities.set(E.id, E); fleet.set(E);
    };
    for (const c of cars) tell(c, true); const t0 = performance.now(); for (const c of cars) c.next += t0;
    h.feed = () => { const now = performance.now(), t = __real(); for (const c of cars) if (now >= c.next) { c.next += 15000; tell(c, false); } h.sec['(feeding the fleet)'] = (h.sec['(feeding the fleet)'] ?? 0) + __real() - t; };
  };
  h.run = async (n) => { h.sec = {}; const all = []; for (let i = 0; i < n; i++) { await new Promise((r) => requestAnimationFrame(r)); const t = __real(); h.step(); all.push(__real() - t); } const s = all.slice().sort((a, b) => a - b); return { mean: all.reduce((a, b) => a + b, 0) / n, p50: s[n >> 1], p95: s[Math.floor(n * 0.95)], sec: Object.fromEntries(Object.entries(h.sec).map(([k, v]) => [k, v / n])), visible: fleet.visible.length, tracks: fleet.tracks.size, calls: e.r.info.render.calls, tris: e.r.info.render.triangles, people: city.people && { ...city.people.stats(), pages: city.people.pages?.length }, labels: labels.cur.size, objects: h.objects?.(), list: labels.list.length, mpp: e.mpp }; };
  // what the page asks of WebGL in a frame
  h.count = async (n) => {
    const gl = e.r.getContext(), c = {}, saved = {}; const add = (k, v = 1) => { c[k] = (c[k] ?? 0) + v; };
    for (const k in gl) { if (typeof gl[k] !== 'function' || !/^(uniform[1-4M]|bufferSubData|bufferData|texSubImage|texImage|draw(Arrays|Elements)|useProgram|bindTexture|bindVertexArray)/.test(k)) continue; saved[k] = 1; const f = gl[k].bind(gl); gl[k] = (...a) => { if (k.startsWith('uniform')) add('uniform calls'); else if (k.startsWith('draw') && k !== 'drawBuffers') add('draws'); else add(k); if (k === 'bufferSubData') add('buffer bytes', a[4] !== undefined ? a[4] * a[2].BYTES_PER_ELEMENT : a[2].byteLength); if (k === 'texSubImage2D') add('texture bytes', a[4] * a[5] * 16); return f(...a); }; }
    let mut = 0; const mo = new MutationObserver((l) => { mut += l.length; }); mo.observe(labels.el, { subtree: true, attributes: true, attributeFilter: ['style'] });
    for (let i = 0; i < n; i++) { await new Promise((r) => requestAnimationFrame(r)); h.step(); } await new Promise((r) => setTimeout(r, 0)); mut += mo.takeRecords().length; mo.disconnect(); for (const k in saved) delete gl[k];
    return Object.fromEntries([...Object.entries(c), ['label style writes', mut]].map(([k, v]) => [k, Math.round((v / n) * 10) / 10]));
  };
};
const POSE = (v) => { const O = lb.app && lb.__city.opening, X = lb.__geo.x, Z = lb.__geo.z; if (v === 'opening') return { x: X(O.lon), z: Z(O.lat), dist: O.dist, az: O.az, tilt: O.tilt }; if (v === 'street') { const q = lb.__city.views[0]; return { x: X(q.lon), z: Z(q.lat), dist: 420, az: 20, tilt: 24 }; } if (v === 'city') { const q = lb.__city.views[1]; return { x: X(q.lon), z: Z(q.lat), dist: q.dist, az: q.az, tilt: q.tilt }; } const [x, z, dist, az, tilt] = v.split('/').map(Number); return { x, z, dist, az, tilt }; };
const def = JSON.parse(readFileSync(new URL(`../../shared/cities/${opt.city ?? 'sydney'}.json`, import.meta.url), 'utf8'));
/** a page, and another try after a wait: the server holds one address to so many files a second, which several runs at once reach */
async function open(perf) { try { return await open1(perf); } catch (e) { if (!/Timeout/.test(String(e))) throw e; console.log('(the page did not load; once more)'); await new Promise((r) => setTimeout(r, 8000)); return open1(perf); } }
async function open1(perf) {
  const b = await launch(W, H, ['--js-flags=--expose-gc', '--enable-precise-memory-info']), p = await (await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 })).newPage();
  const errs = []; p.on('pageerror', (x) => errs.push('PAGE ' + x.message)); p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text().slice(0, 300)); }); await p.addInitScript(early);
  const hide = perf.endsWith('+nopeople'); perf = perf.replace('+nopeople', ''); const u = new URL(url); if (perf !== 'defaults') u.search = '?perf=' + perf.replaceAll('+', ','); await p.goto(u.href, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.app && lb.fleet.lines.children.length > 0, null, { timeout: 30000 });
  if (opt.people !== '0') await p.waitForFunction(() => !lb.e.city.meta.tiles.p?.length || lb.people, null, { timeout: 30000 }); await p.waitForFunction(() => lb.labels.list.length > 0, null, { timeout: 30000 }).catch(() => {});
  // the page's degrees to metres (shared/geo.ts), which it does not hand out
  await p.evaluate((C) => { lb.__city = C; const p = (C.center.lat * Math.PI) / 180, La = 111132.954 - 559.822 * Math.cos(2 * p) + 1.175 * Math.cos(4 * p), Lo = 111412.84 * Math.cos(p) - 93.5 * Math.cos(3 * p) + 0.118 * Math.cos(5 * p); lb.__geo = { x: (lon) => (lon - C.center.lon) * Lo, z: (lat) => -(lat - C.center.lat) * La, lon: (x) => x / Lo + C.center.lon, lat: (z) => -z / La + C.center.lat }; }, def);
  await p.evaluate(harness, [T0, HOUR]); await p.evaluate((hide) => { document.querySelector('.boot')?.remove(); if (hide && lb.people) { lb.people.group.visible = false; lb.people.update = () => {}; } }, hide); return { b, p, errs };
}
const go = async (p, v) => { await p.evaluate(`(${POSE})(${JSON.stringify(v)})`).then((q) => p.evaluate(async (q) => { lb.e.rig.snap(q); await __h.settle(); /* the page's own opening flight starts once the city is in */ if (Math.hypot(lb.e.rig.pose.x - q.x, lb.e.rig.pose.z - q.z) > 1 || Math.abs(lb.e.rig.pose.dist - q.dist) > 1) { lb.e.rig.snap(q); await __h.settle(); } const g = lb.e.rig.pose; if (Math.abs(g.dist - q.dist) > 1) throw new Error('the camera is not where it was put: ' + JSON.stringify(g)); }, q)); };
const f2 = (x) => x.toFixed(2).padStart(7);
if (mode === 'diff') {
  let first = null; for (const perf of PERF) {
    const { b, p, errs } = await open(perf), pics = {};
    for (const v of VIEWS) for (const N of FLEETS) {
      await go(p, v); await p.evaluate((N) => { __h.fleet(N); }, N);
      // the same clock for every run however long the city took to load, and what the server's weather left worn off; two moments, two and twenty seconds in
      const got = await p.evaluate(async ([N, CUT]) => {
        const e = lb.e, F = lb.fleet, g = Object.assign(document.createElement('canvas'), { width: e.canvas.width, height: e.canvas.height }).getContext('2d', { willReadFrequently: true }), r = [];
        for (let i = 0; i < 300; i++) { __h.step(0.1); if (i % 30 === 0) await new Promise((r) => requestAnimationFrame(r)); }
        __fake = 5e6; e.time = 0; lb.U.uCloudOff.value.set(0, 0); F.trafficAt = 0; __h.fleet(N);
        for (let i = 1; i <= 1200; i++) {
          if (CUT && i === 1195) { e.rig.snap(CUT); } const near = i <= 120 ? i > 114 : i > 1194;
          if (near) { e.rTick = 0; e.sDirty = true; __h.step(); } else { __fake += 1000 / 60; __h.feed(); e.time += 1 / 60; F.update(performance.now(), 1 / 60, 0); }
          if (i === 120 || i === 1200) { g.drawImage(e.canvas, 0, 0); const rows = []; for (const [k, b] of F.batch) { if (!b.mesh.visible) continue; const m = b.mesh.instanceMatrix.array, st = b.state.array, ti = b.tint.array; for (let j = 0; j < b.mesh.count; j++) rows.push([k, st[j * 3], j, ...m.subarray(j * 16, j * 16 + 16), st[j * 3 + 1], st[j * 3 + 2], ti[j * 3]]); }
            rows.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : a[1] - b[1] || a[2] - b[2])); r.push({ png: g.canvas.toDataURL('image/png'), rows, words: [...lb.labels.cur].filter(([, d]) => d.classList.contains('in')).map(([id, d]) => id + ' ' + d.style.transform).sort() }); }
        }
        return r; }, [N, opt.cut === '1' ? await p.evaluate(`(${POSE})('9/-421/900/200/30')`) : null]);
      got.forEach((x, i) => { pics[`${v} ${N} t${i ? 20 : 2}`] = x; if (shots) writeFileSync(`${shots}/${perf}-${v.replaceAll("/", "_")}-${N}-${i}.png`, Buffer.from(x.png.split(',')[1], 'base64')); });
    }
    if (!first) first = pics; else for (const [k, x] of Object.entries(pics)) {
      const A = first[k].rows, B = x.rows; let far = 0, turn = 0, odd = 0; const id = (r, m) => { const q = r[0] + r[1], n = (m.get(q) ?? 0) + 1; m.set(q, n); return q + '/' + n; }; const m1 = new Map(), m2 = new Map(), at = new Map(A.map((r) => [id(r, m1), r])); let both = 0; const ds = [];
      for (const r of B) { const q = at.get(id(r, m2)); if (!q) { odd++; continue; } both++; const d = Math.hypot(r[15] - q[15], r[16] - q[16], r[17] - q[17]); ds.push(d); far = Math.max(far, d); turn = Math.max(turn, Math.abs(r[3] - q[3]), Math.abs(r[5] - q[5])); } ds.sort((a, b) => a - b);
      console.log(`${perf.padEnd(28)} ${k.padEnd(22)} vehicles and cars drawn ${A.length} and ${B.length}, ${odd} without their like; the same ones apart by at most ${far.toFixed(4)} m (99 in 100 within ${(ds[Math.floor(ds.length * 0.99)] ?? 0).toFixed(4)} m), turned by at most ${turn.toFixed(5)}`);
      const wa = new Set(first[k].words), un = x.words.filter((w) => !wa.has(w)).length; console.log(`${perf.padEnd(28)} ${k.padEnd(22)} labels ${wa.size} and ${x.words.length}, ${un} of them placed otherwise`);
      const d = await p.evaluate(async ([a, b, W]) => { const im = async (s) => { const i = new Image(); i.src = s; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); return g.getImageData(0, 0, i.width, i.height).data; }; const A = await im(a), B = await im(b); let n = 0, over = 0, max = 0, x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;  for (let i = 0; i < A.length; i += 4) { const d = Math.max(Math.abs(A[i] - B[i]), Math.abs(A[i + 1] - B[i + 1]), Math.abs(A[i + 2] - B[i + 2])); if (d) n++; if (d > 8) { over++; const x = (i / 4) % W, y = Math.floor(i / 4 / W); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } if (d > max) max = d; } return { n, over, max, of: A.length / 4, box: over ? [x0, y0, x1, y1] : [] }; }, [first[k].png, x.png, W]); console.log(`${perf.padEnd(28)} ${k.padEnd(22)} pixels differing ${String(d.n).padStart(8)} of ${d.of}, by more than 8/255: ${d.over}, most ${d.max} ${d.box}`); }
    if (errs.length) console.log('ERRORS', perf, [...new Set(errs)].slice(0, 5)); await b.close();
  }
} else for (let round = 0; round < ROUNDS; round++) for (const perf of round % 2 ? PERF.slice().reverse() : PERF) {
  const { b, p, errs } = await open(perf), cdp = await p.context().newCDPSession(p); if (opt.throttle) await cdp.send('Emulation.setCPUThrottlingRate', { rate: +opt.throttle }); if (mode === 'time') await p.evaluate(() => __h.wrapAll());
  for (const v of VIEWS) { await go(p, v); for (const N of FLEETS) {
    await p.evaluate(async (N) => { __h.fleet(N); /* twenty-five seconds of the fleet alone: lanes looked up, decks lifted, trails grown, once and kept */ const t = __real(); for (let i = 0; i < 400; i++) { __fake += 1000 / 16; __h.feed(); lb.fleet.update(performance.now(), 1 / 16, 0); if (i % 100 === 0) await new Promise((r) => requestAnimationFrame(r)); } __h.warm = __real() - t; for (let i = 0; i < 60; i++) { __h.step(); if (i % 10 === 0) await new Promise((r) => requestAnimationFrame(r)); } gc(); }, N); const key = `${v} ${N}`, slot = ((out[perf] ??= {})[key] ??= []);
    if (mode === 'prof') { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 100 }); await cdp.send('Profiler.start'); }
    await p.evaluate((m) => __h.moving(m), opt.move === '1'); const r = await p.evaluate((n) => __h.run(n), FRAMES);
    if (mode === 'prof') {
      const { profile } = await cdp.send('Profiler.stop'), self = new Map(), dt = profile.timeDeltas, by = new Map(profile.nodes.map((n) => [n.id, n])); profile.samples.forEach((id, i) => { const c = by.get(id).callFrame, k = `${c.functionName || '(anon)'} ${c.url.split('/').pop()}:${c.lineNumber + 1}:${c.columnNumber}`; self.set(k, (self.get(k) ?? 0) + dt[i] / 1000 / FRAMES); }); r.self = [...self].sort((a, b) => b[1] - a[1]).slice(0, 26);
      await cdp.send('HeapProfiler.enable'); await cdp.send('HeapProfiler.startSampling', { samplingInterval: 2048, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true }); await p.evaluate((n) => __h.run(n), FRAMES); const { profile: h } = await cdp.send('HeapProfiler.stopSampling'), al = new Map(); let total = 0; const walk = (n) => { const c = n.callFrame, k = `${c.functionName || '(anon)'} ${c.url.split('/').pop()}:${c.lineNumber + 1}:${c.columnNumber}`, z = n.selfSize / FRAMES / 1024; al.set(k, (al.get(k) ?? 0) + z); total += z; n.children.forEach(walk); }; walk(h.head); r.allocKB = total; r.alloc = [...al].sort((a, b) => b[1] - a[1]).slice(0, 16);
    }
    r.gl = await p.evaluate(() => __h.count(60)); await p.evaluate(() => { if (__h.move) lb.e.rig.snap(__h.move.p); __h.moving(false); }); slot.push(r);
    console.log(`\n${perf} | ${key} | ${r.visible} of ${r.tracks} in view | frame ${f2(r.mean)} ms mean ${f2(r.p50)} p50 ${f2(r.p95)} p95 | three.js draws ${r.calls} | ${JSON.stringify(r.gl)}${round === 0 && N === FLEETS[0] ? ' | people ' + JSON.stringify(r.people) + ` objects ${JSON.stringify(r.objects)} labels ${r.labels} of ${r.list} at ${r.mpp.toFixed(2)} m/px` : ''}`); console.log('   ' + Object.entries(r.sec).map(([k, x]) => `${k} ${x.toFixed(3)}`).join(' · '));
    if (mode === 'prof') { console.log('   self ms a frame:'); for (const [k, x] of r.self) console.log('    ' + x.toFixed(3).padStart(7), k); console.log(`   allocated ${r.allocKB.toFixed(0)} KB a frame:`); for (const [k, x] of r.alloc) console.log('    ' + x.toFixed(1).padStart(7), k); }
  } }
  // what a people tile costs once, when it arrives and the schools are known: its streams' nearest schools
  const sch = await p.evaluate(() => { const P = lb.people; if (!P?.schools) return null; const T = [...P.tiles.values()].map((t) => { for (const s of t.plan.streams) s.schoolDone = false; const a = __real(); P.schoolOf(t.plan.streams); return __real() - a; }).sort((a, b) => b - a); return { tiles: T.length, worst: T[0], mean: T.reduce((a, b) => a + b, 0) / T.length }; }); if (sch) { console.log(`${perf} | schools: ${sch.mean.toFixed(2)} ms a people tile, ${sch.worst.toFixed(2)} at worst, of ${sch.tiles}`); (out[perf] ??= {}).schools = sch; }
  if (errs.length) console.log('ERRORS', perf, [...new Set(errs)].slice(0, 5)); await b.close();
}
if (opt.out) writeFileSync(opt.out, JSON.stringify(out));
