// Render the city served at PORT from fixed cameras, headless on the real GPU (the in-app browser throttles to ~1 fps).
//   node tools/look/shoot.mjs OUT HASH...      OUT-0.png, OUT-1.png, … one per camera
// HASH is the page's camera, x,z,dist,azimuth,tilt (x metres east of the origin, z metres south). T fixes the clock:
// 2026-12-12T02:30:00Z (the default) is 1:30 pm in Sydney, 2026-12-11T14:00:00Z is 1 am. PORT defaults to 5231; serve with
//   npx vite --config web/vite.config.ts --port 5231 --strictPort
import { chromium } from 'playwright';
import { readdirSync } from 'node:fs';
import { homedir } from 'node:os';
const base = `${homedir()}/Library/Caches/ms-playwright/`;
const dir = base + readdirSync(base).filter((d) => /^chromium-\d+$/.test(d)).sort().pop() + '/';
const exe = dir + readdirSync(dir).find((d) => d.startsWith('chrome')), app = readdirSync(exe).find((f) => f.endsWith('.app'));
const [, , out, ...hashes] = process.argv, port = process.env.PORT || 5231;
const b = await chromium.launch({ executablePath: `${exe}/${app}/Contents/MacOS/Google Chrome for Testing`, args: ['--headless=new', '--use-angle=metal', '--enable-gpu'], headless: true });
for (const [i, h] of hashes.entries()) {
  const p = await b.newPage({ viewport: { width: 1500, height: 950 } });   // a new page each: a hash change alone does not move the camera
  await p.clock.setFixedTime(new Date(process.env.T || '2026-12-12T02:30:00Z'));
  await p.goto(`http://localhost:${port}/#${h}`); await p.waitForTimeout(16000);
  await p.screenshot({ path: `${out}-${i}.png` }); await p.close();
}
await b.close();
