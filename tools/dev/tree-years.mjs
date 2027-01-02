// What the trees cost on the years slider, and pictures of them by year, in Chrome on this machine's own graphics card:
//   node tools/dev/tree-years.mjs http://localhost:8973/ [--dpr 2] [--tier high] [--city sydney] [--only 'Hyde'] [--still 1, pictures alone] [--shots folder --years 1900,1950,1980,2000,2015,2027,2042]
// Each view is drawn with the trees following the slider and, on a second page, standing as they are today (index.json says it has no trees' years).
// A time is the mean of a run of frames drawn one after another and waited for, so it is the processor's and the card's together; the least of twelve runs, the pages turn about, in milliseconds.
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
const av = process.argv.slice(2), url = av[0], o = { dpr: 2, tier: 'high', shots: '', years: '1900,1950,1980,2000,2015,2027,2042' }; for (let i = 1; i < av.length; i += 2) o[av[i].slice(2)] = av[i + 1];
const SYDNEY = { 'Hyde Park and the city': [-33.8725, 151.2112, 800, 0, 30], 'Domain and the Gardens': [-33.8670, 151.2165, 1400, 20, 30], 'Centennial Park': [-33.8985, 151.2345, 1700, 0, 32], 'Lane Cove bush': [-33.79, 151.15, 3000, 0, 35] };
const MELBOURNE = { 'Fitzroy Gardens, close': [-37.8125, 144.9800, 260, 30, 22], 'Carlton Gardens and the city': [-37.8055, 144.9712, 900, 200, 28], 'inner suburbs, wide': [-37.795, 144.99, 3000, 200, 35], 'Royal Park, far': [-37.79, 144.95, 7000, 180, 40] };
const VIEWS = o.city === 'sydney' ? SYDNEY : MELBOURNE;
const b = await chromium.launch({ channel: 'chrome', headless: !o.headed, args: ['--use-angle=metal', '--ignore-gpu-blocklist', '--disable-frame-rate-limit', '--disable-gpu-vsync'] });
async function open(trees) {
  const c = await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: +o.dpr, serviceWorkers: 'block' }), p = await c.newPage(); p.on('console', (m) => { if (/years|trees|shader|WebGL/i.test(m.text())) console.log('page:', m.text().slice(0, 600)); }); p.on('pageerror', (e) => console.log('error:', String(e)));
  if (!trees) await p.route(/city\/y\/index\.json/, async (r) => { const x = await r.fetch(), j = await x.json(); delete j.trees; await r.fulfill({ json: j }); });
  await p.goto(url, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.e?.city?.meta && !document.getElementById('b-years')?.hidden, null, { timeout: 90e3 });
  await p.evaluate((t) => { lb.e.setQuality(t); lb.clock.lightOffset = 0; lb.clock.setLight?.(13); }, o.tier); return p;
}
const go = async (p, [lat, lon, dist, az, tilt]) => {
  await p.evaluate(([lat, lon, dist, az, tilt]) => { const m = lb.e.city.meta; lb.e.rig.snap({ x: (lon - m.lon0) * m.mLon, z: -(lat - m.lat0) * m.mLat, dist, az, tilt }); }, [lat, lon, dist, az, tilt]);
  await p.waitForTimeout(1500); await p.waitForFunction(() => lb.e.city.pending === 0, null, { timeout: 90e3 }); await p.waitForTimeout(1500);
};
const year = async (p, y) => { await p.evaluate((y) => lb.years.setYear(y), y); await p.waitForTimeout(2500); };
/** `move`: the year goes on by a little in every frame, as it does while the slider plays. */
const time = (p, y, move) => p.evaluate(async ([y, move]) => {
  const e = lb.e, gl = e.r.getContext(), px = new Uint8Array(4); let t = performance.now(), best = Infinity; const wait = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  for (let k = 0; k < 3; k++) { wait(); const a = performance.now(); for (let i = 0; i < 40; i++) { t += 16; if (move) lb.years.setYear(y + i * 0.02); e.frame(0.016, t); } wait(); if (k) best = Math.min(best, (performance.now() - a) / 40); await new Promise((r) => setTimeout(r, 60)); }
  if (y !== null) lb.years.setYear(y); return best;
}, [y, move]);
/** The two pages turn about, since the machine's other work comes and goes: the least of each. */
const both = async (y, move) => { const m = [Infinity, Infinity]; for (let k = 0; k < 6; k++) { m[0] = Math.min(m[0], await time(A, y, move)); m[1] = Math.min(m[1], await time(B, y, move)); } return m; };
const A = await open(false), B = await open(true); for (const p of [A, B]) { await p.evaluate(() => document.getElementById('b-years').click()); await p.waitForFunction(() => window.lb?.years, null, { timeout: 30e3 }); await p.evaluate(() => document.querySelector('.yearsbar .done').click()); }
const stall = (p) => p.evaluate(async () => { const gl = lb.e.r.getContext(), px = new Uint8Array(4), w = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); w(); const a = performance.now(); lb.years.setYear(2000); lb.e.frame(0.016, a); w(); return performance.now() - a; });
let first = true;
for (const [name, v] of o.only ? Object.entries(VIEWS).filter(([k]) => k.startsWith(o.only)) : Object.entries(VIEWS)) {
  await go(A, v); await go(B, v); if (first) { first = false; console.log(`first frame with a slider out: ${(await stall(A)).toFixed(0)} ms before, ${(await stall(B)).toFixed(0)} ms with the trees`); await year(A, null); await year(B, null); }
  if (!o.still) {
    const row = {}; row.today = await both(null, false);
    for (const y of [2026.5, 1985, 1900]) { await year(A, y); await year(B, y); row[`${y} still`] = await both(y, false); row[`${y} playing`] = await both(y, true); }
    console.log(name); for (const [k, [a, c]] of Object.entries(row)) console.log(`  ${k.padEnd(16)} trees as today ${a.toFixed(2).padStart(6)}   trees growing ${c.toFixed(2).padStart(6)}   ${(c - a >= 0 ? '+' : '') + (c - a).toFixed(2)}`);
  }
  if (o.shots) { mkdirSync(o.shots, { recursive: true }); for (const y of o.years.split(',').map(Number)) { await year(B, y); await B.waitForTimeout(1500); await B.screenshot({ path: join(o.shots, `${name.replace(/\W+/g, '-').toLowerCase()}-${y}.png`) }); } }
  await year(A, null); await year(B, null);
}
await b.close();
