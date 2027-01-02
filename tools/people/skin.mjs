/** Finds the paint (folk-gl.ts SKIN) that the prototype page shows as SKIN_SEEN: reads a face back from the screen, corrects, and
 *  goes round again. Run with the dev server up:  node tools/people/skin.mjs <path of a Chromium> [http://localhost:5391] */
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright';
const file = new URL('../../web/src/engine/folk/folk-gl.ts', import.meta.url), [exe, host = 'http://localhost:5391'] = process.argv.slice(2);
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), hex = (c) => '#' + c.map((v) => Math.round(Math.min(255, Math.max(0, v))).toString(16).padStart(2, '0')).join('');
const b = await chromium.launch({ executablePath: exe, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
for (let round = 0; round < 7; round++) {
  const p = await b.newPage({ viewport: { width: 480, height: 480 } }); await p.goto(`${host}/folk.html?bare&t=2&view=face&who=20&az=78`); await p.waitForTimeout(1500);
  const seen = await p.evaluate(() => folk.skins.map(([a]) => folk.skin(a))), want = await p.evaluate(() => folk.skins); await p.close();
  const s = readFileSync(file, 'utf8'), line = /const SKIN: \[number, string\]\[\] = \[(.*)\];/, paint = [...s.match(line)[1].matchAll(/'(#\w+)'/g)].map((m) => rgb(m[1])); let worst = 0;
  const next = want.map(([a, w], i) => { const W = rgb(w), got = seen[i].map(([c]) => rgb(c)).filter((c) => c[0] - c[2] > 25).sort((x, y) => Math.hypot(...x.map((v, k) => v - W[k])) - Math.hypot(...y.map((v, k) => v - W[k])))[0]; worst = Math.max(worst, ...got.map((v, k) => Math.abs(v - W[k]))); return `[${a}, '${hex(paint[i].map((v, k) => v * (W[k] / got[k]) ** 0.9))}']`; });
  console.log(`round ${round}: out by at most ${worst} of 255`); if (worst <= 2) break; writeFileSync(file, s.replace(line, `const SKIN: [number, string][] = [${next.join(', ')}];`));
}
await b.close();
