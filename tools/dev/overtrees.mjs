// The page's own benchmark flown over trees: two close views of forest in place of the city's stops, the camera flying between them and circling at each
// (docs/performance/D-detail.md). Compares addresses, turn about, and also times the choosing of the nearest trees (City.near's update and view) frame by frame.
//   node tools/dev/overtrees.mjs [--n 3] [--tier high] --looks "name:lat,lon,dist,az,tilt;…" <url> <url> …
import { readFileSync } from 'node:fs'; import { chromium } from 'playwright'; import { turn } from './turn.mjs';
const av = process.argv.slice(2), o = { n: 3, tier: 'high', looks: '' }, urls = []; for (let i = 0; i < av.length; i++) if (av[i].startsWith('--')) o[av[i].slice(2)] = av[++i]; else urls.push(av[i]);
await turn(); const med = (a) => [...a].sort((x, y) => x - y)[a.length >> 1], runs = urls.map(() => []);
for (let k = 0; k < +o.n; k++) for (const [j, url] of urls.entries()) {
  const u = new URL(url); u.searchParams.set('bench', `stops:2,hold:8,fleet:0,tier:${o.tier}`);
  const b = await chromium.launch({ executablePath: process.env.LB_CHROME || undefined, headless: false, args: ['--ignore-gpu-blocklist', '--window-size=1600,990', '--use-angle=' + (process.platform === 'darwin' ? 'metal' : 'gl'), '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
  try {
    const p = await (await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 2 })).newPage(); p.on('pageerror', (e) => console.error('page:', e.message)); await p.goto(u.href, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.bench?.stops && window.lb?.e?.city?.meta, null, { timeout: 60e3 });
    await p.evaluate((L) => {
      const B = lb.bench, C = lb.e.city, m = C.meta, N = C.near; B.stops = L.split(';').map((s) => { const [name, v] = s.split(':'), [lat, lon, dist, az, tilt] = v.split(',').map(Number); return { name, pose: { x: (lon - m.lon0) * m.mLon, z: -(lat - m.lat0) * m.mLat, dist, az, tilt } }; });
      // the time of update and view together, one number a frame, with what the benchmark was doing
      const T = (window.__near = []); let t = 0; for (const k of ['update', 'view']) { const f = N[k]; if (f) N[k] = function (...a) { const t0 = performance.now(); try { return f.apply(this, a); } finally { t += performance.now() - t0; } }; }
      const up = C.update; C.update = function (...a) { t = 0; up.apply(this, a); if (N.drawn && (B.phase === 'fly' || B.phase === 'hold')) T.push([B.phase === 'fly' ? 'in flight' : B.stops[B.i].name, t, N.cull ? N.inView : N.drawn, N.cull ? N.casting : N.drawn]); };
    }, o.looks);
    await p.waitForFunction(() => lb.bench.report && document.querySelector('.bm'), null, { timeout: 300e3, polling: 500 }); runs[j].push(await p.evaluate(() => ({ r: lb.bench.report, near: window.__near })));
  } finally { await b.close(); }
}
for (const name of [...runs[0][0].r.stops.map((s) => s.name), 'in flight']) {
  console.log(`\n${o.tier} · ${name}`); urls.forEach((u, j) => {
    const S = runs[j].map(({ r }) => (name === 'in flight' ? r.between : r.stops.find((s) => s.name === name))), f = (g, d = 2) => { const a = S.map(g).filter((v) => v != null); return a.length ? `${med(a).toFixed(d)} (${Math.min(...a).toFixed(d)}-${Math.max(...a).toFixed(d)})` : '–'; }, N = runs[j].flatMap((x) => x.near.filter((n) => n[0] === name)), t = N.map((n) => n[1]).sort((a, b) => a - b);
    console.log(`  ${(new URL(u).searchParams.get('perf') ?? 'defaults').padEnd(16)} CPU p50 ${f((s) => s.cpu[0])}  p95 ${f((s) => s.cpu[1])}  full speed ${f((s) => s.flat)}  thousand triangles ${f((s) => s.ktris, 0)}  draws ${f((s) => s.draws, 0)}  | choosing: mean ${(t.reduce((a, b) => a + b, 0) / t.length).toFixed(3)} ms  p95 ${t[Math.floor(t.length * 0.95)].toFixed(2)}  most ${t.at(-1).toFixed(2)}; trees drawn ${med(N.map((n) => n[2]))}, casting ${med(N.map((n) => n[3]))}`);
  });
}
process.exit();
