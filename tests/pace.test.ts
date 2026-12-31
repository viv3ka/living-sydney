import { describe, expect, it } from 'vitest';
import { Heat, REACH, Refresh, Share, Steer, rungs } from '../web/src/engine/pace.ts';

/** A device: milliseconds of CPU and GPU a frame at a tier's whole, how much of each goes with what is given up, and its display. */
interface Device { hz: number; cpu: number; gpu: number; /** share of the GPU's time that goes with pixels and samples */ fill?: number; /** share of the CPU's time that goes with the city's reach */ city?: number; /** other time on the page's thread, that nothing measures */ else?: number; blind?: boolean; drift?: (t: number) => number; /** share of the GPU's time that goes with trees */ trees?: number; /** seconds at full load to come within a third of its hottest, and how much slower it is then */ heats?: [number, number] }
/** Ten minutes of half seconds. Returns the changes made, and where it ended. */
function run(d: Device, o: { tier?: number; seconds?: number; view?: (t: number) => number; load?: (t: number) => number; seed?: number; budget?: number; far?: boolean; guard?: boolean } = {}) {
  let seed = o.seed ?? 1; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), near = (v: number) => v * (0.95 + 0.1 * rnd());
  let tier = o.tier ?? 2; const samples = [0, 2, 4, 4], mins = [0.55, 0.65, 0.7, 0.72], spend = [0.45, 0.6, 1, 1.35], build = () => rungs(mins[tier], samples[tier], 0), most = () => ({ region: o.far ? 1 : 0, trees: 2, reach: tier }), s = new Steer(build(), most()); s.ceiling = Math.max(tier, o.tier ?? 2);
  const log: { t: number; act: string; rung: number; reach: number; tier: number; frame: number }[] = []; let settle = 0, frame = 0, heat = 0, missed = 0, hotAt = 0; const guard = new Heat(); const T = o.budget ?? 1000 / d.hz;
  for (let t = 0; t < (o.seconds ?? 600); t += 0.5) {
    const slow = d.heats ? 1 + d.heats[1] * Math.min(1, Math.max(0, heat - 0.45) / 0.55) : 1, k = (o.load?.(t) ?? 1) * (d.drift?.(t) ?? 1) * slow, wood = d.trees ?? 0, merged = s.at.region ? 0.45 : 1, f = d.fill ?? 0.8, c = d.city ?? 0.4, own = REACH[3 - tier], far = REACH[3 - tier + s.at.reach] / own;
    const gpu = near(d.gpu * k * (spend[tier] / spend[o.tier ?? 2]) * merged * (f * s.ladder[s.at.rung].work + (1 - f - wood) * (0.5 + 0.5 * far) + wood * [1, 0.5, 0.4][s.at.trees])), cpu = near(d.cpu * (o.load?.(t) ?? 1) * slow * (s.at.region ? 0.35 : 1) * (1 - c + c * far)); frame = Math.max(1000 / d.hz, gpu, cpu + (d.else ?? 0));
    if (d.heats) heat += (((gpu + cpu * 0.3) / Math.max(frame, T)) - heat) * (0.5 / d.heats[0]); /* as warm as it is busy, after a while */ if (frame > T * 1.08) missed += 0.5;
    if (o.guard) { if (gpu < 1e9) guard.add('gpu', `${o.view?.(t) ?? 0},${Object.values(s.at)}`, gpu); if (Number.isInteger(t)) guard.add('cpu', String(Math.round((cpu / T) * 5)), near(slow)); guard.step(t * 1000); if (guard.hot && !hotAt) hotAt = t; }
    if (t * 1000 < settle) continue; const act = s.step(t * 1000, { frame, cpu, /* as fences read them: some of the script overlaps */ gpu: d.blind ? null : gpu + cpu * 0.3, tail: d.blind ? null : Math.max(0, gpu - cpu * 0.3), budget: T, view: o.view?.(t) ?? 0, tier, far: o.far, leafy: !o.far && (d.trees ?? 0) > 0, hot: guard.hot });
    if (act === 'tier up' || act === 'tier down') { tier += act === 'tier up' ? 1 : -1; const top = s.ceiling; s.reset(build(), most()); s.ceiling = top; } if (act) { settle = t * 1000 + 2500; log.push({ t, act, rung: s.at.rung, reach: s.at.reach, tier, frame }); }
  }
  return { log, late: (from: number) => log.filter((l) => l.t >= from).length, rung: s.at.rung, reach: s.at.reach, at: { ...s.at }, tier, frame, missed, hotAt, heat, why: s.why, scale: s.ladder[s.at.rung].scale };
}

describe('what to give up', () => {
  it('gives nothing up where all is well', () => { const r = run({ hz: 60, cpu: 5, gpu: 9 }); expect(r.log).toEqual([]); });
  it('gives up pixels, and not the city, where the GPU is late', () => { const r = run({ hz: 60, cpu: 5, gpu: 22 }); expect(r.reach).toBe(0); expect(r.rung).toBeGreaterThan(0); expect(r.frame).toBeLessThan(17.5); expect(r.late(30)).toBeLessThanOrEqual(4); /* a rise tried after a long calm, and undone */ });
  it('gives up no pixels where the CPU is late', () => { const r = run({ hz: 60, cpu: 20, gpu: 6 }); expect(r.rung).toBe(0); expect(r.reach).toBeGreaterThan(0); expect(r.scale).toBe(1); });
  it('takes back a step that saved nothing, and seldom tries it again', () => { const r = run({ hz: 60, cpu: 24, gpu: 6, city: 0 }); expect(r.rung).toBe(0); expect(r.log.length).toBeLessThan(24); });
  it('gives up nothing for what neither CPU nor GPU explains', () => { const r = run({ hz: 60, cpu: 6, gpu: 6, else: 16 }); expect(r.log).toEqual([]); });
  it('without fences still tells a slow script from a slow GPU', () => { expect(run({ hz: 60, cpu: 20, gpu: 6, blind: true }).rung).toBe(0); expect(run({ hz: 60, cpu: 5, gpu: 22, blind: true }).rung).toBeGreaterThan(0); });
  it('drops a tier only when nothing else is left and it is far off', () => { const r = run({ hz: 60, cpu: 5, gpu: 90 }); expect(r.tier).toBeLessThan(2); expect(r.log.findIndex((l) => l.act === 'tier down')).toBeGreaterThan(1); });
  it('takes pixels back when the load lifts', () => { const r = run({ hz: 60, cpu: 5, gpu: 12 }, { load: (t) => (t < 120 ? 2 : 1) }); expect(r.log.some((l) => l.rung > 0)).toBe(true); expect(r.rung).toBe(0); });
  it('takes the trees’ far form where pixels save nothing', () => { const r = run({ hz: 60, cpu: 5, gpu: 21, fill: 0.02, trees: 0.7 }); expect(r.at.rung).toBe(0); expect(r.at.trees).toBeGreaterThan(0); expect(r.frame).toBeLessThan(17.5); });
  it('takes the merged region first where the view is of a whole region, and no pixels then', () => { for (const [cpu, gpu] of [[24, 8], [6, 24]]) { const r = run({ hz: 60, cpu, gpu }, { far: true }); expect(r.at).toMatchObject({ region: 1, rung: 0, reach: 0 }); expect(r.late(300)).toBe(0); } expect(run({ hz: 60, cpu: 24, gpu: 8 }).at.region).toBe(0); });
  it('does not hunt: over ten minutes on 400 devices, few changes after the first minute', () => {
    let worst = 0, sum = 0, n = 0, what = '';
    for (const hz of [30, 50, 60, 90]) for (const cpu of [4, 9, 14, 18, 26]) for (const gpu of [6, 11, 14, 17, 25]) for (const [fill, city] of [[0.9, 0.5], [0.6, 0.3], [0.2, 0.1], [0.8, 0]]) { const r = run({ hz, cpu, gpu, fill, city }, { seed: hz * 7919 + cpu * 131 + gpu }), k = r.late(60); sum += k; n++; if (k > worst) { worst = k; what = `${hz} Hz, CPU ${cpu}, GPU ${gpu}, ${fill}, ${city}: ${r.log.map((l) => `${l.t}:${l.act}${l.rung}${l.reach}`).join(' ')}`; } }
    console.log(`changes after a minute: mean ${(sum / n).toFixed(2)}, most ${worst} (${what})`); expect(n).toBe(400); expect(sum / n).toBeLessThan(2); expect(worst).toBeLessThan(12);
  });
});

describe('the ladder', () => {
  it('never adds work on the way down', () => { for (const [m, s, t] of [[0.72, 4, 7], [0.72, 2, 7], [0.65, 2, 4], [0.55, 0, 1]]) { const l = rungs(m, s, t); for (let i = 1; i < l.length; i++) expect(l[i].work).toBeLessThan(l[i - 1].work); expect(l.at(-1)!.scale).toBe(m); } });
  it('holds samples down once pixels go, so that fewer pixels are not given more samples', () => { for (const r of rungs(0.72, 2, 0).slice(1)) expect(r.samples).toBe(2); });
});

describe('the display’s rate', () => {
  const feed = (r: Refresh, ms: () => number, busy: number | null, n = 400) => { for (let i = 0; i < n; i++) r.add(ms(), busy); };
  it('finds the usual rates', () => { for (const hz of [30, 50, 60, 75, 90, 120, 144, 240]) { const r = new Refresh(); feed(r, () => 1000 / hz + Math.random() * 0.6 - 0.3, 2); expect(r.hz).toBe(hz); } });
  it('does not take a page’s own lateness for a slow display', () => { const r = new Refresh(); feed(r, () => 33.3, 25); expect(r.hz).toBe(60); feed(r, () => 33.3, null); expect(r.hz).toBe(60); });
  it('follows a display that slows down, as a phone saving power does', () => { const r = new Refresh(); feed(r, () => 8.33, 3); expect(r.hz).toBe(120); feed(r, () => 33.3, 3); expect(r.hz).toBe(30); });
});

describe('refreshes a frame is given', () => {
  const go = (hz: number, cap: number, cpu: number, gpu: number) => { const s = new Share(cap); let changes = 0; for (let t = 0; t < 600; t += 0.5) if (s.step(t * 1000, hz, Math.max((s.n * 1000) / hz, cpu, gpu), cpu, gpu) && t > 30) changes++; return [s.n, changes]; };
  it('one where the device keeps up', () => expect(go(120, 0, 3, 6)).toEqual([1, 0]));
  it('two at 120 Hz where it does not, and stays there', () => expect(go(120, 0, 5, 12)).toEqual([2, 0]));
  it('never fewer than 50 a second of its own accord', () => { expect(go(60, 0, 5, 30)).toEqual([1, 0]); expect(go(90, 0, 5, 30)).toEqual([1, 0]); });
  it('keeps to a cap', () => { expect(go(120, 60, 2, 2)).toEqual([2, 0]); expect(go(60, 60, 2, 2)).toEqual([1, 0]); expect(go(60, 30, 2, 2)).toEqual([2, 0]); });
});

describe('heat', () => {
  // a chip as warm as it is busy, slower by so much when hottest: made up, no phone's
  const phones: [number, number, number, number][] = [[7, 12, 180, 0.5], [6, 13.5, 300, 0.35], [9, 11, 120, 0.8], [12, 9, 240, 0.4], [5, 14, 400, 0.6]];
  it('finds a device slowing down, and not one that only varies', () => { expect(run({ hz: 60, cpu: 5, gpu: 9 }, { guard: true, seconds: 1800 }).hotAt).toBe(0); expect(run({ hz: 60, cpu: 6, gpu: 13, heats: [180, 0.5] }, { guard: true, seconds: 1800 }).hotAt).toBeGreaterThan(30); });
  it('leaves fewer late seconds than waiting for them, over half an hour, and does not hunt', () => {
    let a = 0, b = 0, most = 0; for (const [cpu, gpu, tau, by] of phones) { const d = { hz: 60, cpu, gpu, heats: [tau, by] as [number, number] }, x = run(d, { seconds: 1800 }), y = run(d, { seconds: 1800, guard: true }); a += x.missed; b += y.missed; most = Math.max(most, y.late(600)); console.log(`CPU ${cpu}, GPU ${gpu}, ${by * 100}% slower: late ${x.missed} s, guarded ${y.missed} s; ends ${JSON.stringify(x.at)} heat ${x.heat.toFixed(2)}, guarded ${JSON.stringify(y.at)} heat ${y.heat.toFixed(2)}, hot at ${y.hotAt} s, changes after ten minutes ${x.late(600)}, ${y.late(600)}`); }
    expect(b).toBeLessThan(a); expect(most).toBeLessThan(20);
  });
});
