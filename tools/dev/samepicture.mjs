/**
 * Does a loading switch end in the same picture?   node tools/dev/samepicture.mjs [url] [query a] [query b] ["x,z,dist,az,tilt" ...]
 * Loads the page both ways, and a second time the first way for the noise floor; waits until each view is whole, stops the clock, and
 * compares the land's heights, the shore, the tiles drawn, and the canvas pixel by pixel.
 */
import { chromium } from 'playwright'; import { createHash } from 'node:crypto'; import { existsSync, readdirSync } from 'node:fs'; import { homedir } from 'node:os'; import { join } from 'node:path';
const [url = 'http://localhost:8822/', a = 'perf=none', b = '', ...at] = process.argv.slice(2), views = at.length ? at : ['0,0,4300,40,30', '0,-600,1100,120,24', '0,0,60000,0,50'];
const cache = join(homedir(), 'Library/Caches/ms-playwright'), other = existsSync(chromium.executablePath()) || !existsSync(cache) ? undefined : readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d)).map((d) => join(cache, d, 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing')).find(existsSync);
async function take(q) {
  const br = await chromium.launch({ headless: false, executablePath: process.env.LB_CHROME ?? other, args: ['--window-size=1280,800', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling'] }), p = await br.newPage({ viewport: { width: 1280, height: 720 } }), errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.addInitScript(() => { localStorage.setItem('lb.met', 'true'); localStorage.setItem('lb.quality', '"high"'); let s = 1; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; });
  await p.goto(url + (q ? '?' + q : '') + '#' + views[0], { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.e?.city?.loadedOnce && !document.querySelector('.boot'), null, { timeout: 120000 });
  await p.waitForFunction(() => Object.keys(lb.fleet.rail).length && (!lb.e.city.meta.tiles.p?.length || lb.people?.schools), null, { timeout: 15000 }).catch(() => {}); // what may come after the first view: lines, names, people
  const data = await p.evaluate(async () => { const h = async (x) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', x))].slice(0, 8).map((v) => v.toString(16).padStart(2, '0')).join(''), c = lb.e.city, t = lb.U.uHeight.value; return { metres: await h(c.heightData), texture: await h(t.image.data), size: [t.image.width, t.image.height], box: lb.U.uHeightBox.value.toArray(), shore: await h(c.shoreData), version: c.version }; });
  const shots = []; for (const v of views) {
    await p.evaluate((v) => { const [x, z, dist, az, tilt] = v.split(',').map(Number); lb.e.rig.snap({ x, z, dist, az, tilt }); lb.clock.setLight(13.2); }, v); await p.waitForTimeout(2500);
    await p.waitForFunction(() => lb.e.city.pending === 0 && lb.e.city.stats().queue === 0, null, { timeout: 120000 }); await p.waitForTimeout(1500);
    const r = await p.evaluate(() => { const e = lb.e; e.manual = true; Date.now = () => 1766538000000; lb.live.skew = 0; for (let i = 0; i < 400; i++) { e.rig.update(0.1); } for (let i = 0; i < 80; i++) e.frame(0.1, 1e6 + i * 100); e.time = 1000; lb.U.uCloudOff.value.set(0.3, 0.7); /* else as far as the clouds have drifted since the page opened */ e.sDirty = true; e.frame(0, 2e6); e.frame(0, 2e6); e.sDirty = true; e.frame(0, 2e6);
      const k = document.createElement('canvas'); k.width = e.canvas.width; k.height = e.canvas.height; const g = k.getContext('2d', { willReadFrequently: true }); g.drawImage(e.canvas, 0, 0); const d = g.getImageData(0, 0, k.width, k.height).data, drawn = [...e.city.tiles.values()].filter((t) => t.objs.some((o) => o.visible)).map((t) => t.key).sort().join(' '); let s = ''; for (let i = 0; i < d.length; i += 32768) s += String.fromCharCode(...d.subarray(i, i + 32768)); e.manual = false; return { px: btoa(s), drawn }; });
    shots.push({ px: Buffer.from(r.px, 'base64'), drawn: r.drawn });
  } await br.close(); return { data, shots, errs };
}
const [A, A2, B] = await Promise.all([take(a), take(a), take(b)]), diff = (p, q) => { let n = 0, most = 0; for (let i = 0; i < p.length; i += 4) { const d = Math.max(Math.abs(p[i] - q[i]), Math.abs(p[i + 1] - q[i + 1]), Math.abs(p[i + 2] - q[i + 2])); if (d) n++; if (d > most) most = d; } return `${n} of ${p.length / 4} pixels differ, by at most ${most}`; };
console.log('data', JSON.stringify(A.data) === JSON.stringify(B.data) ? 'identical' : 'DIFFERENT', JSON.stringify(A.data), JSON.stringify(B.data)); console.log('errors', A.errs, B.errs);
views.forEach((v, i) => { const lit = new Set(); for (let k = 0; k < A.shots[i].px.length; k += 4004) lit.add(A.shots[i].px.readUInt32LE(k - (k % 4))); console.log(v, `| tiles drawn ${A.shots[i].drawn === B.shots[i].drawn ? 'the same' : 'DIFFERENT'} (${A.shots[i].drawn.split(' ').length}) | a against b: ${diff(A.shots[i].px, B.shots[i].px)} | a against itself: ${diff(A.shots[i].px, A2.shots[i].px)} | ${lit.size} colours sampled, ${createHash('sha1').update(A.shots[i].px).digest('hex').slice(0, 8)}`); });
process.exit(0);
