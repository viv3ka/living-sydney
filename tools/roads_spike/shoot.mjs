// node shoot.mjs PORT  -> shots/*.png, one plan and one oblique per case, plus the overlays
import { chromium } from '/Users/viveka/living-sydney/node_modules/playwright/index.mjs';
import fs from 'node:fs';
const port = process.argv[2] || 5244; fs.mkdirSync('shots', { recursive: true });
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-angle=metal', '--enable-gpu'] }); const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 });
const shots = [];
for (let c = 0; c < 10; c++) shots.push([`${c}-oblique`, `case=${c}`], [`${c}-plan`, `case=${c}&view=top&zoom=0.8`], [`${c}-aerial`, `case=${c}&view=top&zoom=0.8&aerial=1`], [`${c}-triangles`, `case=${c}&view=top&zoom=0.8&wire=1`]);
if (process.env.EXTRA) shots.push(...process.env.EXTRA.split(';').map(x => x.split('|')));
shots.push(['2-close', 'case=2&zoom=0.45'], ['1-close', 'case=1&zoom=0.5'], ['7-close', 'case=7&zoom=0.4'], ['8-close', 'case=8&zoom=0.5']);
for (const [name, qs] of process.env.ONLY ? shots.filter(s => s[0].includes(process.env.ONLY)) : shots) {
  await p.goto(`http://localhost:${port}/index.html?bare=1&${qs}`); await p.waitForFunction('window.ready'); await p.waitForTimeout(qs.includes('aerial') ? 1500 : 600);
  await p.screenshot({ path: `shots/${name}.png` }); console.log(name);
}
await b.close();
