// Sheets for people at rest: node tools/dev/rest-sheet.mjs <url> <out dir> '<json>'
// json: [{ id, name (a regex for the park's name), at: [x, z], az }]. For each park, at set moments (a Sunday at 2 pm, a
// weekday at 12:30, 7:30 pm and 9:15 pm, with no reading, so a typical day): the people at rest from 400 m, centred on them,
// and the same view with them off (as the live city draws it). Then, forced for the look, every place the bake laid filled
// (about 1.6 times the model's busiest typical hour): from 400 m, from 150 m and from 45 m where they are thickest.
// PNGs at twice the size.
import { chromium } from 'playwright'; import { mkdirSync, writeFileSync } from 'node:fs';
// LB_CHROME names a Chromium when Playwright's own is not installed
const launch = (w, h) => chromium.launch({ headless: false, executablePath: process.env.LB_CHROME || undefined, args: ['--use-angle=metal', '--ignore-gpu-blocklist', `--window-size=${w},${h}`] });
const [url, out, spec] = process.argv.slice(2), parks = JSON.parse(spec), W = 1000, H = 625;
mkdirSync(out, { recursive: true });
// 13 December 2026 is a Sunday, the 15th a Tuesday in term in both states; both cities keep +11:00 in December
const T = { sun: '2026-12-13T14:00:00+11:00', noon: '2026-12-15T12:30:00+11:00', eve: '2026-12-15T19:30:00+11:00', dusk: '2026-12-15T21:15:00+11:00' };
const b = await launch(W, H), ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 }), p = await ctx.newPage(), errs = new Set();
p.on('console', (m) => m.type() === 'error' && errs.add(m.text().slice(0, 200))); p.on('pageerror', (e) => errs.add('PAGE ' + e.message.slice(0, 200)));
await p.addInitScript(() => localStorage.setItem('lb.met', 'true'));
await p.goto(url, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.app && window.lb?.rest && !document.querySelector('.boot'), null, { timeout: 120000 }); await p.waitForTimeout(4000);
await p.evaluate(() => {
  const r = lb.rest; let on = true;
  Object.defineProperty(r, 'reading', { get: () => null, set() {}, configurable: true });
  Object.defineProperty(r, 'on', { get: () => on && !!document.body, set() {}, configurable: true });
  const mo = r.moment.bind(r); window.force = false; r.moment = (c) => { const m = mo(c); if (window.force) m.rec *= 100; return m; };
  window.restOn = (v, f) => { on = v; window.force = !!f; r.m = null; };
  document.getElementById('ui').style.opacity = 0; lb.labels.on = false; lb.world.group.visible = false;
});
const settle = async () => { await p.waitForTimeout(1500); await p.waitForFunction(() => lb.e.city.pending === 0 && lb.e.city.stats().queue === 0, null, { timeout: 60000 }).catch(() => errs.add('tiles pending')); await p.waitForTimeout(2500); };
const set = (pose, when, on, force = false) => p.evaluate(({ pose, when, on, force }) => {
  const [x, z, dist, az, tilt] = pose, t = Date.parse(when), h = new Date(t).getUTCHours() + 11 + new Date(t).getUTCMinutes() / 60;
  lb.e.rig.follow = null; lb.e.rig.snap({ x, z, dist, az, tilt }); lb.rest.at = t; if (lb.people) lb.people.at = t; lb.clock.setLight(h % 24); window.restOn(on, force);
}, { pose, when, on, force });
const report = [];
for (const k of parks) {
  await set([k.at[0], k.at[1], 400, k.az ?? 20, 40], T.sun, true); await settle();
  // where this park's people are thickest now, within 500 m of its place
  const c = await p.evaluate(({ name, at }) => {
    const re = new RegExp(name), pts = [], per = {}; let N = 0;
    for (const t of lb.rest.tiles.values()) for (let i = 0; i < t.shown; i++) {
      const pk = t.t.parks[t.park[i]]; if (!re.test(pk.name ?? '')) continue;
      const x = t.at[i * 3], z = t.at[i * 3 + 2]; if (Math.hypot(x - at[0], z - at[1]) > 500) continue; pts.push([x, z]);
    }
    // a park with places in several tiles is in each of them, with the same figure
    for (const t of lb.rest.tiles.values()) t.t.parks.forEach((pk, i) => { if (re.test(pk.name ?? '')) { per[pk.name] = Math.max(per[pk.name] ?? 0, t.now?.[i] ?? 0); } });
    for (const v of Object.values(per)) N += v;
    let best = null; for (const [x, z] of pts) { const n = pts.filter(([a, b]) => Math.hypot(a - x, b - z) < 25).length; if (!best || n > best[2]) best = [x, z, n]; }
    const mid = (i) => pts.map((q) => q[i]).sort((a, b) => a - b)[pts.length >> 1];
    return { shown: pts.length, best, mid: pts.length ? [mid(0), mid(1)] : null, model: Math.round(N), parks: Object.keys(per) };
  }, { name: k.name, at: k.at });
  const shot = async (f) => { await p.screenshot({ path: `${out}/${k.id}-${f}.png` }); };
  const far = [...(c.mid ?? k.at), 400, k.az ?? 20, 40];
  for (const [f, when, on, force] of [['sun', T.sun, true], ['before', T.sun, false], ['noon', T.noon, true], ['eve', T.eve, true], ['dusk', T.dusk, true], ['full', T.sun, true, true]]) { await set(far, when, on, force); await settle(); await shot(f); }
  // where the full park is thickest
  const best = await p.evaluate(({ name, at }) => { const re = new RegExp(name), pts = []; for (const t of lb.rest.tiles.values()) for (let i = 0; i < t.shown; i++) { if (!re.test(t.t.parks[t.park[i]].name ?? '')) continue; const x = t.at[i * 3], z = t.at[i * 3 + 2]; if (Math.hypot(x - at[0], z - at[1]) < 500) pts.push([x, z]); } let b = null; for (const [x, z] of pts) { const n = pts.filter(([a, q]) => Math.hypot(a - x, q - z) < 30).length; if (!b || n > b[2]) b = [x, z, n]; } return { b, all: pts.length }; }, { name: k.name, at: k.at });
  c.full = best.all;
  if (best.b) { await set([best.b[0], best.b[1], 150, k.az ?? 20, 42], T.sun, true, true); await settle(); await shot('full-mid'); await set([best.b[0], best.b[1], 45, (k.az ?? 20) + 25, 55], T.sun, true, true); await settle(); await shot('full-near'); }
  report.push({ id: k.id, ...c }); console.log(k.id, JSON.stringify(c));
}
writeFileSync(`${out}/report.json`, JSON.stringify(report, null, 1));
if (errs.size) console.log([...errs].slice(0, 8).join('\n')); await b.close();
