/** Finds the paint (folk-gl.ts SKIN_CITY) that a city's own light shows as SKIN_SEEN in the sun about midday, as skin.mjs does for the
 *  prototype page: eight people, one of each skin, stand in a row before the eye in place of everybody, and their faces are read back from
 *  the screen. Then says how they look at other hours, in sun and in shade. Needs a built city served with ?perf=folk:
 *    node tools/people/skin-city.mjs <path of a Chromium> [http://localhost:8791] [--write] [folder for pictures] */
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright';
const file = new URL('../../web/src/engine/folk/folk-gl.ts', import.meta.url), args = process.argv.slice(2), write = args.includes('--write'), [exe, host = 'http://localhost:8791', out] = args.filter((a) => a !== '--write');
const src = readFileSync(file, 'utf8'), rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), hex = (c) => '#' + c.map((v) => Math.round(Math.min(255, Math.max(0, v))).toString(16).padStart(2, '0')).join('');
const list = (name) => [...src.match(new RegExp(`const ${name}: \\[number, string\\]\\[\\] = \\[(.*?)\\]\\]`))[1].matchAll(/\[(-?\d+), '(#\w+)'/g)].map((m) => [+m[1], rgb(m[2])]);
const seen = list('SKIN_SEEN'), line = /const SKIN_CITY: \[number, string\]\[\] = \[.*?\]\]/; let paint = list('SKIN_CITY').map((x) => x[1]);
const b = await chromium.launch({ executablePath: exe, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
/** a page standing at an hour, with a function that reads the eight faces */
async function at(hour) {
  const p = await b.newPage({ viewport: { width: 1500, height: 800 } }); await p.goto(`${host}/?perf=folk#-88,-147,6,30,2`); await p.waitForFunction(() => window.lb?.people?.near.folk?.on, null, { timeout: 90000 });
  await p.evaluate((h) => { lb.clock?.setLight?.(h); lb.people.at = Date.parse('2026-11-18T00:00:00+11:00') + h * 3600e3; document.getElementById('ui')?.style.setProperty('display', 'none'); }, hour); await p.waitForTimeout(5000);
  await p.evaluate(async (angles) => {
    const e = lb.e, q = lb.people, F = q.near.folk, S = F.poses, gl = e.r.getContext(), cam = e.rig.cam, W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, m = F.group.children[0].material, was = m.fragmentShader, clear = S.clear.bind(S);
    e.manual = true; window.requestAnimationFrame = () => 0; await new Promise((r) => setTimeout(r, 300)); const f = cam.getWorldDirection(cam.position.clone()), D = 4.6, c = cam.position.clone().addScaledVector(f, D), l = Math.hypot(f.x, f.z), fx = f.x / l, fz = f.z / l, y = c.y - 1.55, spot = angles.map((_, i) => [c.x - fz * (i - 3.5) * 0.34, c.z + fx * (i - 3.5) * 0.34]);
    let lamp = 0; S.clear = () => { clear(); F.runs = [{ ball: [0, -1e7, 0, 1] }]; F.seated = []; angles.forEach((a, i) => S.add(18 * 7, spot[i][0], spot[i][1], Math.atan2(-fz, -fx), y, [0.5, 0.5, (a + 50) / 95], 7, 1 + 8 * 4 * (4 + 8 * 5), 1, lamp, 0, 0, F.body[18])); };
    const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    window.faces = (paint, sun, lit = 0) => {
      lamp = lit; const pick = paint.map((c, i) => `if(h3<${((angles[i] + 51) / 95).toFixed(4)}&&h3>${((angles[i] + 49) / 95).toFixed(4)}) sk=vec3(${c.map((v) => lin(v).toFixed(5)).join(',')});`).join(' ');
      m.fragmentShader = was.replace('if(m==0||m==1) al=sk;', pick + ' if(m==0||m==1) al=sk;').replace('vec3 c=lit(al,N,vW,', `float K_=${sun ? 1 : 0}.; vec3 c=(al*uSunCol*max(dot(N,uSunDir),0.)*K_)+al*mix(uGndCol,uSkyCol,N.y*.5+.5)*(`); m.needsUpdate = true;
      q.nearDirty = true; for (let i = 0; i < 3; i++) { e.time = 100; e.frame(0, 1000); } const px = new Uint8Array(W * H * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
      return angles.map((a, i) => { // the commonest colour about the middle of the face is the face's
        const z = (a + 50) / 95, fr = (x) => x - Math.floor(x), tall = (1.776 + 0.074 * 2 * (fr(0.5 * 57.31 + 0.5 * 13.7) + fr(0.5 * 91.7 + z * 3.3) + fr(z * 43.9 + 0.5 * 7.1) - 1.5)) / 1.668, v = cam.position.clone().set(spot[i][0] - fx * 0.08, y + 1.475 * tall, spot[i][1] - fz * 0.08).project(cam), X = Math.round((v.x / 2 + 0.5) * W), Y = Math.round((v.y / 2 + 0.5) * H), n = new Map();
        for (let d = -20; d <= 20; d++) for (let u = -18; u <= 18; u++) { const k = ((Y + d) * W + X + u) * 4, key = [0, 1, 2].map((j) => px[k + j] >> 2).join(); const g = n.get(key) ?? [0, 0, 0, 0]; g[0]++; for (let j = 0; j < 3; j++) g[j + 1] += px[k + j]; n.set(key, g); }
        const g = [...n.values()].sort((x, z) => z[0] - x[0])[0]; return [1, 2, 3].map((j) => g[j] / g[0]); });
    };
  }, seen.map((s) => s[0])); return p;
}
const noon = [await at(10.5), await at(13)], mean = (A) => A[0].map((_, i) => [0, 1, 2].map((j) => A.reduce((s, x) => s + x[i][j], 0) / A.length));
for (let round = 0; round < 12; round++) {
  const got = mean(await Promise.all(noon.map((p) => p.evaluate((c) => faces(c, true), paint)))), worst = Math.max(...got.flatMap((c, i) => c.map((v, j) => Math.abs(v - seen[i][1][j])))); console.log(`round ${round}: out by at most ${worst.toFixed(1)} of 255`); if (worst < 2.5) break;
  paint = paint.map((c, i) => c.map((v, j) => Math.max(1, v * (seen[i][1][j] / Math.max(got[i][j], 1)) ** 0.9)));
}
for (const p of noon) await p.close(); const text = `const SKIN_CITY: [number, string][] = [${seen.map(([a], i) => `[${a}, '${hex(paint[i])}']`).join(', ')}]`; console.log(text); if (write) writeFileSync(file, src.replace(line, text));
console.log('wanted'.padEnd(12), seen.map((s) => hex(s[1])).join(' '));
for (const [h, sun, lamp] of [[7, 1, 0], [8, 1, 0], [13, 1, 0], [16, 1, 0], [18.5, 1, 0], [8, 0, 0], [13, 0, 0], [18.5, 0, 0], [21.5, 0, 0.7]]) { const p = await at(h), got = await p.evaluate(([c, s, l]) => faces(c, s, l), [paint, sun, lamp]); console.log(`${h} ${sun ? 'sun' : lamp ? 'lamps' : 'shade'}`.padEnd(12), got.map(hex).join(' ')); if (out) await p.screenshot({ path: `${out}/${h}-${sun ? 'sun' : 'shade'}.png` }); await p.close(); }
await b.close();
