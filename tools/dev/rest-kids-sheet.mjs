// The children's sheet for people at rest: node tools/dev/rest-kids-sheet.mjs <url> <out dir> '<json>'
// json: [{ id, name (a regex for the park's name), at: [x, z] }]. For each park, at a weekend hour (Sunday 13 December 2026,
// 2 pm) and after school on a school day (Tuesday 15 December, 3:30 pm, in term in both states), with no reading, so a
// typical day: the park from 70 m where its people are thickest, and from 12 m the family nearest there with the most kinds
// of body in it. Counts each park's adults and children shown, by kind and pose. PNGs at twice the size.
import { chromium } from 'playwright'; import { mkdirSync, writeFileSync } from 'node:fs';
// LB_CHROME names a Chromium when Playwright's own is not installed
const launch = (w, h) => chromium.launch({ headless: false, executablePath: process.env.LB_CHROME || undefined, args: ['--use-angle=metal', '--ignore-gpu-blocklist', `--window-size=${w},${h}`] });
const [url, out, spec] = process.argv.slice(2), parks = JSON.parse(spec), W = 1000, H = 625;
mkdirSync(out, { recursive: true });
const T = { sun: '2026-12-13T14:00:00+11:00', after: '2026-12-15T15:30:00+11:00' };
const b = await launch(W, H), ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 }), p = await ctx.newPage(), errs = new Set();
p.on('console', (m) => m.type() === 'error' && errs.add(m.text().slice(0, 200))); p.on('pageerror', (e) => errs.add('PAGE ' + e.message.slice(0, 200)));
await p.addInitScript(() => localStorage.setItem('lb.met', 'true'));
await p.goto(url, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.app && window.lb?.rest && !document.querySelector('.boot'), null, { timeout: 120000 }); await p.waitForTimeout(4000);
await p.evaluate(() => {
  const r = lb.rest;
  Object.defineProperty(r, 'reading', { get: () => null, set() {}, configurable: true });
  Object.defineProperty(r, 'on', { get: () => !!document.body, set() {}, configurable: true });
  document.getElementById('ui').style.opacity = 0; lb.labels.on = false; lb.world.group.visible = false;
});
const settle = async () => { await p.waitForTimeout(1500); await p.waitForFunction(() => lb.e.city.pending === 0 && lb.e.city.stats().queue === 0, null, { timeout: 60000 }).catch(() => errs.add('tiles pending')); await p.waitForTimeout(2500); };
const set = (pose, when) => p.evaluate(({ pose, when }) => {
  const [x, z, dist, az, tilt] = pose, t = Date.parse(when), h = new Date(t).getUTCHours() + 11 + new Date(t).getUTCMinutes() / 60;
  lb.e.rig.follow = null; lb.e.rig.snap({ x, z, dist, az, tilt }); lb.rest.at = t; if (lb.people) lb.people.at = t; lb.clock.setLight(h % 24); lb.rest.m = null;
}, { pose, when });
// the park's people now: counts by kind and pose, where they are thickest, and the family there with the most kinds of body
const look = (name, at) => p.evaluate(({ name, at }) => {
  const re = new RegExp(name), all = [], kinds = [0, 0, 0, 0], prams = { n: 0 }, play = { n: 0 }, stand = { n: 0 };
  for (const t of lb.rest.tiles.values()) {
    const [, A, B] = t.people.a;
    for (let i = 0; i < t.shown; i++) {
      if (!re.test(t.t.parks[t.park[i]].name ?? '')) continue;
      const x = t.at[i * 3], z = t.at[i * 3 + 2]; if (Math.hypot(x - at[0], z - at[1]) > 600) continue;
      const k = Math.round(B[i * 4 + 2]), pose = Math.round(A[i * 4]); all.push([x, z, k, pose]);
      if (pose === 7) prams.n++; else kinds[k]++;
      if (pose === 6) play.n++; if (pose === 5 && k === 1) stand.n++;
    }
  }
  let best = null; for (const [x, z] of all) { const n = all.filter(([a, b]) => Math.hypot(a - x, b - z) < 25).length; if (!best || n > best[2]) best = [x, z, n]; }
  // a family: everyone within 3.5 m of a child sitting, lying, standing or in a pram, scored by its kinds and its nearness
  let fam = null;
  for (const [x, z, k, pose] of all) {
    if (k === 0 || pose === 6) continue;
    const m = all.filter(([a, b]) => Math.hypot(a - x, b - z) < 3.5), ks = new Set(m.map((q) => (q[3] === 7 ? 9 : q[2])));
    if (!ks.has(0)) continue;
    const near = best ? Math.hypot(x - best[0], z - best[1]) : 0, score = ks.size * 100 + m.length * 10 - near / 10;
    if (!fam || score > fam.score) fam = { score, at: [m.reduce((s, q) => s + q[0], 0) / m.length, m.reduce((s, q) => s + q[1], 0) / m.length], who: m.map((q) => [q[2], q[3]]) };
  }
  return { adults: kinds[0], under5: kinds[1], school: kinds[2], babies: kinds[3], prams: prams.n, playing: play.n, standingUnder5: stand.n, best, fam };
}, { name, at });
const report = [];
for (const k of parks) {
  const row = { id: k.id };
  for (const [w, when] of Object.entries(T)) {
    await set([k.at[0], k.at[1], 300, 20, 40], when); await settle();
    const c = await look(k.name, k.at); row[w] = c;
    const mid = c.best ?? k.at;
    await set([mid[0], mid[1], 70, k.az ?? 20, 34], when); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-park.png` });
    if (c.fam) { await set([c.fam.at[0], c.fam.at[1], 12, (k.az ?? 20) + 35, 24], when); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-family.png` }); }
    console.log(k.id, w, JSON.stringify({ ...c, best: undefined }));
  }
  report.push(row);
}
writeFileSync(`${out}/report.json`, JSON.stringify(report, null, 1));
if (errs.size) console.log([...errs].slice(0, 8).join('\n')); await b.close();
