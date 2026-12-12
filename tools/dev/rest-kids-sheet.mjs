// The children's and shade sheet for people at rest: node tools/dev/rest-kids-sheet.mjs <url> <out dir> '<parks>' ['<moments>']
// parks: [{ id, name (a regex for the park's name), at: [x, z], az?, shade?: [distance, tilt] for the shot toward the sun,
// shadeAt?: [x, z, distance, az, tilt] for that shot where a bridge or a crown hides the shade from the sun's side }]. moments: { key: { when (ISO, with the offset), sky?:
// { tempC, cloud } (the weather people at rest go by; without it the month's typical, rest-climate.json), shots?: ['park',
// 'top', 'wide', 'shade', 'family'], fixed? (aim where the first moment aimed, so two moments compare shot for shot), shady? (aim
// where most people sit in a large tree's shade, else where they are thickest) } }; by default a
// weekend hour (Sunday 13 December 2026, 2 pm) and after school on a school day (Tuesday 15 December, 3:30 pm, in term in
// both states). With no reading, so a typical day. For each park and moment: the park from 70 m where its people are
// thickest ('park'), from 90 m above ('top'), from 170 m ('wide'), from 50 m at 42 degrees and toward the sun, under the crowns
// ('shade'), and from 12 m the family nearest there with the most kinds of body in it ('family'). Counts each park's adults and children shown, by kind and pose, and those in a large lone tree's shade. PNGs at
// twice the size.
import { chromium } from 'playwright'; import { mkdirSync, writeFileSync } from 'node:fs';
// LB_CHROME names a Chromium when Playwright's own is not installed
const launch = (w, h) => chromium.launch({ headless: false, executablePath: process.env.LB_CHROME || undefined, args: ['--use-angle=metal', '--ignore-gpu-blocklist', `--window-size=${w},${h}`] });
const [url, out, spec, ms] = process.argv.slice(2), parks = JSON.parse(spec), W = 1000, H = 625;
mkdirSync(out, { recursive: true });
const T = ms ? JSON.parse(ms) : { sun: { when: '2026-12-13T14:00:00+11:00' }, after: { when: '2026-12-15T15:30:00+11:00' } };
const b = await launch(W, H), ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 }), p = await ctx.newPage(), errs = new Set();
p.on('console', (m) => m.type() === 'error' && errs.add(m.text().slice(0, 200))); p.on('pageerror', (e) => errs.add('PAGE ' + e.message.slice(0, 200)));
await p.addInitScript(() => localStorage.setItem('lb.met', 'true'));
await p.goto(url, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.app && window.lb?.rest && !document.querySelector('.boot'), null, { timeout: 120000 }); await p.waitForTimeout(4000);
await p.evaluate(() => {
  const r = lb.rest;
  Object.defineProperty(r, 'reading', { get: () => null, set() {}, configurable: true });
  Object.defineProperty(r, 'on', { get: () => !!document.body, set() {}, configurable: true });
  lb.clock.lightTime0 = lb.clock.lightTime;
  document.getElementById('ui').style.opacity = 0; lb.labels.on = false; lb.world.group.visible = false;
  // the window is on someone's screen: no key, wheel or pointer moves the camera between a shot's set and its picture
  for (const ev of ['keydown', 'keyup', 'wheel', 'pointerdown', 'pointermove', 'pointerup', 'dblclick']) window.addEventListener(ev, (e) => e.stopImmediatePropagation(), { capture: true });
  lb.e.rig.keys.clear(); lb.e.rig.drift = 0;
  // every tree drawn, so the shade a group sits in is a drawn tree's (a weak device draws some of a tile's trees)
  lb.e.auto = false; lb.e.city.quality = 1; lb.e.tier = 'high';
});
const settle = async () => { await p.waitForTimeout(1500); await p.waitForFunction(() => lb.e.city.pending === 0 && lb.e.city.stats().queue === 0, null, { timeout: 60000 }).catch(() => errs.add('tiles pending')); await p.waitForTimeout(2500); };
// the moment: the sun and the season for that day and hour, the weather drawn (the moment's, else a fair sky), and the
// weather people at rest go by (the moment's, else the month's typical)
const set = (pose, mo) => p.evaluate(({ pose, mo }) => {
  const [x, z, dist, az, tilt] = pose, t = Date.parse(mo.when), h = +mo.when.slice(11, 13) + +mo.when.slice(14, 16) / 60, w = mo.sky ?? { tempC: 22, cloud: 0.3 };
  lb.e.rig.follow = null; lb.e.rig.snap({ x, z, dist, az, tilt }); lb.rest.at = t; if (lb.people) lb.people.at = t;
  lb.clock.lightTime = () => t; lb.clock.seasonAt = t; lb.clock.weather = () => ({ wx: w.cloud > 0.8 ? 'cloudy' : 'clear', isDay: true, ...w }); lb.rest.sky = mo.sky ?? null;
  lb.clock.setLight(h); lb.rest.m = null;
}, { pose, mo });
// the park's people now: counts by kind and pose, where they are thickest, and the family there with the most kinds of body
const look = (name, at) => p.evaluate(({ name, at }) => {
  const re = new RegExp(name), all = [], kinds = [0, 0, 0, 0], prams = { n: 0 }, play = { n: 0 }, stand = { n: 0 }, shade = { n: 0, all: 0 };
  for (const t of lb.rest.tiles.values()) {
    const [, A, B] = t.people.a;
    for (let i = 0; i < t.shown; i++) {
      if (!re.test(t.t.parks[t.park[i]].name ?? '')) continue;
      const x = t.at[i * 3], z = t.at[i * 3 + 2]; if (Math.hypot(x - at[0], z - at[1]) > 600) continue;
      const k = Math.round(B[i * 4 + 2]), pose = Math.round(A[i * 4]); all.push([x, z, k, pose, t.shade[i]]);
      if (pose === 7) prams.n++; else kinds[k]++;
      if (pose === 6) play.n++; if (pose === 5 && k === 1) stand.n++; if (pose !== 7) { shade.all++; shade.n += t.shade[i]; }
    }
  }
  let best = null; for (const [x, z] of all) { const n = all.filter(([a, b]) => Math.hypot(a - x, b - z) < 25).length; if (!best || n > best[2]) best = [x, z, n]; }
  let shady = null; for (const [x, z, , , s] of all) { if (!s) continue; const n = all.filter(([a, b, , , q]) => q && Math.hypot(a - x, b - z) < 20).length; if (!shady || n > shady[2]) shady = [x, z, n]; }
  // a family: everyone within 3.5 m of a child sitting, lying, standing or in a pram, scored by its kinds and its nearness
  let fam = null;
  for (const [x, z, k, pose] of all) {
    if (k === 0 || pose === 6) continue;
    const m = all.filter(([a, b]) => Math.hypot(a - x, b - z) < 3.5), ks = new Set(m.map((q) => (q[3] === 7 ? 9 : q[2])));
    if (!ks.has(0)) continue;
    const near = best ? Math.hypot(x - best[0], z - best[1]) : 0, score = ks.size * 100 + m.length * 10 - near / 10;
    if (!fam || score > fam.score) fam = { score, at: [m.reduce((s, q) => s + q[0], 0) / m.length, m.reduce((s, q) => s + q[1], 0) / m.length], who: m.map((q) => [q[2], q[3]]) };
  }
  const m = lb.rest.m;
  return { adults: kinds[0], under5: kinds[1], school: kinds[2], babies: kinds[3], prams: prams.n, playing: play.n, standingUnder5: stand.n, inShade: shade.n, people: shade.all,
    seek: m?.shade ?? null, sunUp: m?.sunDir ? Math.round((Math.asin(m.sunDir[1]) * 1800) / Math.PI) / 10 : null,
    sunAz: m?.sunDir ? Math.round((Math.atan2(m.sunDir[0], -m.sunDir[2]) * 180) / Math.PI) : null, best, shady, fam };
}, { name, at });
const report = [];
for (const k of parks) {
  const row = { id: k.id }; let first = null, firstAz = null;
  for (const [w, mo] of Object.entries(T)) {
    const shots = mo.shots ?? ['park', 'family'];
    await set([k.at[0], k.at[1], 300, 20, 40], mo); await settle();
    const c = await look(k.name, k.at); row[w] = c;
    const mid = (mo.fixed && first) || (mo.shady && c.shady) || (c.best ?? k.at); first ??= mid; c.aim = mid;
    const toSun = (mo.fixed && firstAz != null ? firstAz : c.sunAz) ?? (k.az ?? 20); firstAz ??= c.sunAz;
    if (shots.includes('park')) { await set([mid[0], mid[1], 70, k.az ?? 20, 34], mo); await settle(); await set([mid[0], mid[1], 70, k.az ?? 20, 34], mo); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-park.png` }); }
    if (shots.includes('top')) { await set([mid[0], mid[1], 90, k.az ?? 20, 62], mo); await settle(); await set([mid[0], mid[1], 90, k.az ?? 20, 62], mo); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-top.png` }); }
    if (shots.includes('shade')) { await set(k.shadeAt ?? [mid[0], mid[1], ...(k.shade ?? [50, 42]).slice(0, 1), toSun, (k.shade ?? [50, 42])[1]], mo); await settle(); await set(k.shadeAt ?? [mid[0], mid[1], ...(k.shade ?? [50, 42]).slice(0, 1), toSun, (k.shade ?? [50, 42])[1]], mo); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-shade.png` }); }
    if (shots.includes('wide')) { await set([mid[0], mid[1], 170, k.az ?? 20, 50], mo); await settle(); await set([mid[0], mid[1], 170, k.az ?? 20, 50], mo); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-wide.png` }); }
    if (shots.includes('family') && c.fam) { await set([c.fam.at[0], c.fam.at[1], 12, (k.az ?? 20) + 35, 24], mo); await settle(); await set([c.fam.at[0], c.fam.at[1], 12, (k.az ?? 20) + 35, 24], mo); await settle(); await p.screenshot({ path: `${out}/${k.id}-${w}-family.png` }); }
    console.log(k.id, w, JSON.stringify({ ...c, best: undefined, shady: undefined, fam: undefined }));
  }
  report.push(row);
}
writeFileSync(`${out}/report.json`, JSON.stringify(report, null, 1));
if (errs.size) console.log([...errs].slice(0, 8).join('\n')); await b.close();
