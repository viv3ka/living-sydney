// What the quality controller and the pacing do (docs/performance/Q-quality.md), watched in headed Chromium with the benchmark's fleet:
//   node tools/dev/quality.mjs "http://localhost:8821/?perf=pace,steer" [more addresses] [--seconds 60] [--cpu 4] [--gpu 4] [--w 1600] [--h 900] [--dpr 2] [--tier high] [--fleet 500] [--view 0] [--move] [--night] [--every 0] [--lift 0] [--warm 0 --warmTo 0]
// It prints each change with the seconds, the CPU and GPU time and the reason, then what the last two thirds of the time were like: frames
// drawn a second, script and GPU time a second, changes made. --cpu slows the page's script so many times over (DevTools). --move swings the
// camera to and fro. --tier starts from that tier with the controller left on. --every prints the state each so many seconds. --lift ends the slowing after so many; --warm changes it to --warmTo after so many, as heat might. One address at a time.
import { chromium } from 'playwright';
import { existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
const o = { seconds: 60, cpu: 1, gpu: 1, w: 1600, h: 900, dpr: 2, fleet: 500, view: 0, tier: '', every: 0, lift: 0, warm: 0, warmTo: 0 }, urls = [], av = process.argv.slice(2);
for (let i = 0; i < av.length; i++) { const k = av[i]; if (!k.startsWith('--')) urls.push(k); else if (['--move', '--night'].includes(k)) o[k.slice(2)] = true; else o[k.slice(2)] = k === '--tier' ? av[++i] : +av[++i]; }
const cache = join(homedir(), 'Library/Caches/ms-playwright'), app = 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', LOCK = '/tmp/living-bench.lock';
const left = process.platform === 'darwin' && !existsSync(chromium.executablePath()) && existsSync(cache) ? readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d) && existsSync(join(cache, d, app))).sort((a, b) => +b.slice(9) - +a.slice(9))[0] : null;
let held = false; process.on('exit', () => { if (held) rmSync(LOCK, { force: true }); }); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(1));
while (!held) { try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); held = true; } catch (e) { if (e.code !== 'EEXIST') throw e; let pid = 0; try { pid = +readFileSync(LOCK, 'utf8'); } catch { continue; } let alive = true; try { process.kill(pid, 0); } catch { alive = false; } if (pid && !alive) rmSync(LOCK, { force: true }); else await new Promise((r) => setTimeout(r, 1000)); } }
for (const url of urls) {
  const u = new URL(url); u.searchParams.set('bench', `auto,still,stops:${Math.max(3, o.view + 1)},hold:100000,fleet:${o.fleet},hour:${o.night ? 21 : 13}`);
  const b = await chromium.launch({ ...(left ? { executablePath: join(cache, left, app) } : { channel: 'chromium' }), headless: false, args: ['--ignore-gpu-blocklist', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', `--window-size=${o.w},${o.h}`, ...(process.platform === 'darwin' ? ['--use-angle=metal'] : [])] });
  try {
    const p = await (await b.newContext({ viewport: { width: o.w, height: o.h }, deviceScaleFactor: o.dpr })).newPage(), errors = []; p.on('pageerror', (e) => errors.push(String(e))); p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    await p.goto(u.href, { waitUntil: 'commit' }); await p.waitForFunction(() => window.lb?.bench?.phase === 'hold', null, { timeout: 120e3 });
    const cdp = await p.context().newCDPSession(p); await cdp.send('Performance.enable'); if (o.cpu > 1) await cdp.send('Emulation.setCPUThrottlingRate', { rate: o.cpu });
    const task = async () => (await cdp.send('Performance.getMetrics')).metrics.find((m) => m.name === 'TaskDuration').value;
    await p.evaluate(({ tier, view, move, every, gpu }) => {
      const e = lb.e, f = e.frame.bind(e), S = (window.__s = { cpu: 0, n: 0, log: [], t0: performance.now(), px: 0 }), t = () => ((performance.now() - S.t0) / 1000).toFixed(1).padStart(6);
      if (gpu > 1 && e.meter) { // a slower GPU by its figures alone: the measured time is multiplied and frames are called as late as that would make them
        const m = e.meter, own = (k) => Object.getOwnPropertyDescriptor(Object.getPrototypeOf(m), k).get.bind(m), g = own('gpu'), l = own('tail'), by = (v) => (v === null ? null : v * gpu); let real = e.frameMs, late = 0;
        Object.defineProperty(m, 'gpu', { get: () => by(g()) }); Object.defineProperty(m, 'tail', { get: () => by(l()) });
        Object.defineProperty(e, 'frameMs', { get: () => { const r = 1000 / (e.hz || 60), a = m.gpus; if (a.length) late = a[a.length - 1] * gpu; /* the newest sample: the median is empty for a while after each step */ return Math.max(real, late > r ? late : 0); }, set: (v) => { real = v; } });
      }
      if (tier) e.apply(tier); e.rig.snap(lb.bench.stops[view].pose); const az = e.rig.pose.az; if (move) setInterval(() => { e.rig.goal.az = az + 40 * Math.sin((performance.now() - S.t0) / 3000); }, 30);
      const now = () => `${e.tier} scale ${e.scale.toFixed(2)} samples ${e.post.samples} taps ${lb.U.uShadowTaps.value} reach ${e.city.quality} trees ${e.city.treePx}${e.city.treeShade ? '+shadow' : ''}${e.city.region && e.city.merged !== false ? ' region' : ''} every ${e.every ?? 1}, ${e.post.w}x${e.post.h}`, say = (why) => { S.last = now(); S.log.push(`${t()} s  ${S.last}  ${e.heat?.hot ? 'HOT ' : ''}${e.heat ? e.heat.slower.toFixed(2) + ' ' : ''}CPU ${(e.meter?.cpu ?? 0).toFixed(1)} GPU ${(e.meter?.gpu ?? 0).toFixed(1)}, ${(e.meter?.tail ?? 0).toFixed(1)} after the script, frame ${e.frameMs.toFixed(1)}  ${why ?? ''}`); };
      e.frame = (dt, n) => { const a = performance.now(); f(dt, n); S.cpu += performance.now() - a; S.n++; if (now() !== S.last) say(e.steer?.why ?? ''); }; if (every) setInterval(() => say('-'), every * 1000);
    }, o);
    if (o.lift) setTimeout(() => { cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 }).catch(() => {}); }, o.lift * 1000); if (o.warm) setTimeout(() => { cdp.send('Emulation.setCPUThrottlingRate', { rate: o.warmTo }).catch(() => {}); }, o.warm * 1000); const third = o.seconds / 3; await p.waitForTimeout(third * 1000); const at = await p.evaluate(() => ({ ...__s, log: __s.log.length })), a = await task(); await p.waitForTimeout(third * 2000); const z = await p.evaluate(() => ({ ...__s, hz: lb.e.hz, rest: lb.e.resting })), bt = await task(), s = third * 2;
    // the GPU's time for a frame as it is now drawn, by the benchmark's way: frames back to back, the queue emptied about them
    if (o.cpu > 1) await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 }); const gpu = await p.evaluate(async () => { const e = lb.e, B = lb.bench; delete e.frame; const az = e.rig.pose.az; B.flats[B.i] = []; for (let k = 0; k < 7; k++) { B.flatOut(); await new Promise((r) => setTimeout(r, 60)); } e.rig.snap({ az }); return B.flats[B.i].sort((x, y) => x - y)[3]; });
    console.log(`\n${url}  view ${o.view}, ${o.w}x${o.h} at ${o.dpr}, CPU slowed ${o.cpu}x${o.gpu > 1 ? `, GPU's figures ${o.gpu}x` : ''}${o.move ? ', moving' : ''}\n` + z.log.map((l) => '  ' + l).join('\n'));
    console.log(`  last ${s.toFixed(0)} s: ${((z.n - at.n) / s).toFixed(1)} frames a second on ${z.hz ?? '?'} Hz, script ${((z.cpu - at.cpu) / s).toFixed(0)} ms a second in frames and ${(((bt - a) * 1000) / s).toFixed(0)} in all, full speed ${gpu.toFixed(1)} ms a frame unslowed, ${z.log.slice(at.log).filter((l) => !l.endsWith('  -')).length} changes${z.rest ? ', at rest' : ''}`);
    if (errors.length) console.log('  errors: ' + [...new Set(errors)].slice(0, 4).join(' | '));
  } finally { await b.close(); }
}
