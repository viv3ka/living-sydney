/**
 * The rules of the quality controller (docs/performance/Q-quality.md): the display's rate, what a frame costs, and what to give
 * up. Nothing here touches the page or the engine but Meter, which reads fences, so tests/pace.test.ts can run the rest
 * against simulated devices. Engine.start and Engine.adapt use them under ?perf=pace, steer and rest.
 */
const quantile = (a: number[], q: number) => a[Math.min(a.length - 1, Math.floor(a.length * q))];
const median = (a: number[]) => quantile([...a].sort((x, y) => x - y), 0.5);
const USUAL = [30, 48, 50, 60, 72, 75, 90, 100, 120, 144, 165, 180, 240];
const usual = (hz: number) => USUAL.reduce((b, k) => (Math.abs(k / hz - 1) < Math.abs(b / hz - 1) ? k : b));

/** The display's refresh rate, from the time between the browser's animation calls. A busy page is called less often than the
 *  display refreshes, so a faster rate is believed when seen, and a slower one only when the page's own work cannot explain it. */
export class Refresh {
  hz = 60; private a: number[] = []; private vote = 0; private votes = 0;
  /** `busy`: the longer of a frame's CPU and GPU time in milliseconds, or null when not known */
  add(ms: number, busy: number | null) {
    if (!(ms > 1 && ms < 200)) return; this.a.push(ms); if (this.a.length < 40) return;
    const s = this.a.sort((x, y) => x - y), lo = quantile(s, 0.25), even = quantile(s, 0.8) < lo * 1.12, some = quantile(s, 0.45) < lo * 1.12; this.a = [];
    const hz = usual(1000 / lo), up = hz > this.hz && some, down = hz < this.hz && even && busy !== null && busy < 700 / this.hz;
    if (!up && !down) { this.votes = 0; return; } this.votes = hz === this.vote ? this.votes + 1 : 1; this.vote = hz; if (this.votes >= 2) { this.hz = hz; this.votes = 0; }
  }
}

/** A frame's CPU time, and its GPU time by fences: from when its drawing began, or the frame before it was finished if that was
 *  later, to when it was finished. It is exact when the GPU is what holds the page up, and otherwise reads high by no more than the
 *  script that sends the drawing. Timer queries are missing in Safari and wrong on a Mac; this wants neither. */
export class Meter {
  private cpus: number[] = []; private gpus: number[] = []; private tails: number[] = []; private ch: MessageChannel | null = null; private left = 0; private from = 0; private done = 0; private syncs: { s: WebGLSync; from: number; sent: number; /** when it was last seen not to be passed */ not: number }[] = []; /** when the last sample was begun */ at = 0;
  constructor(private gl: WebGL2RenderingContext) { try { this.ch = new MessageChannel(); this.ch.port1.onmessage = () => this.poll(); } catch { /* CPU time alone */ } }
  /** Sample the next two frames: the first says when the second could begin. */
  ask(now: number) { if (this.ch && !this.syncs.length && !this.left) { this.left = 2; this.at = now; this.done = 0; } }
  /** a frame's drawing is about to begin */ begin() { if (this.left) this.from = performance.now(); }
  /** the frame is sent; its script took `cpu` */
  end(cpu: number) {
    this.cpus.push(cpu); if (this.cpus.length > 60) this.cpus.shift(); if (!this.left || !this.from) return;
    const s = this.gl.fenceSync(this.gl.SYNC_GPU_COMMANDS_COMPLETE, 0); this.gl.flush(); if (!s) { this.left = 0; return; } this.left--; this.syncs.push({ s, from: this.from, sent: performance.now(), not: 0 }); this.from = 0; if (this.syncs.length === 1) this.ch!.port2.postMessage(0);
  }
  /** A fence is only seen to be passed between two tasks, so it is asked again in a task of its own until it is. */
  private poll() {
    const gl = this.gl, now = performance.now(), f = this.syncs[0]; if (!f) return;
    if (gl.getSyncParameter(f.s, gl.SYNC_STATUS) !== gl.SIGNALED && now - f.from < 250) { f.not = now; this.ch!.port2.postMessage(0); return; }
    gl.deleteSync(f.s); this.syncs.shift(); if (this.done) { this.gpus.push(now - Math.max(f.from, this.done)); /* where the script is what is slow, the next frame's keeps the fence from being asked after, so the tail runs only to when it was last asked */ this.tails.push(Math.max(0, f.not - Math.max(f.sent, this.done))); if (this.gpus.length > 5) { this.gpus.shift(); this.tails.shift(); } } this.done = now; if (this.syncs.length) this.ch!.port2.postMessage(0);
  }
  get cpu() { return this.cpus.length ? median(this.cpus) : 0; }
  /** null until three frames have been sampled */ get gpu() { return this.gpus.length >= 3 ? median(this.gpus) : null; }
  /** as much of the GPU's time as came after the script had sent the frame: long where the page waits for the GPU, short where the GPU waits for the page */ get tail() { return this.tails.length >= 3 ? median(this.tails) : null; }
  /** What was measured no longer holds: something was just given up or taken back. */
  clear() { this.cpus = []; this.gpus = []; this.tails = []; }
}

/** One rung of what a tier can give up on the GPU, and how much work the scene is there against the tier's whole. */
export interface Rung { scale: number; /** the most samples a pixel, or null for the tier's own */ samples: number | null; /** the most shadow reads a fragment, or null */ taps: number | null; work: number }
/** `full`: pixels at the tier's own size; `samples`: a pixel there; `taps`: shadow reads a fragment, or 0 where the shaders were built with a fixed number.
 *  Samples go before pixels, and stay down: resize() would otherwise give more of them back as the pixels fall. */
export function rungs(minScale: number, samples: number, taps: number): Rung[] {
  const out: Rung[] = [{ scale: 1, samples: null, taps: null, work: 1 }]; let work = 1, s: number | null = samples >= 2 ? 2 : null, t: number | null = null;
  if (samples > 2) out.push({ scale: 1, samples: 2, taps: null, work: (work /= 1.25) });
  if (taps > 4) out.push({ scale: 1, samples: s, taps: (t = 4), work: (work /= 1.08) });
  for (let k = 0.9; ; k = Math.round((k - 0.1) * 10) / 10) { const scale = Math.max(minScale, k); out.push({ scale, samples: s, taps: t, work: work * scale * scale }); if (scale <= minScale + 0.01) break; }
  return out;
}
/** How far the detailed city reaches, against the high tier's: the tiers' own steps. */
export const REACH = [1, 0.72, 0.5, 0.36];

export interface Look { /** milliseconds between frames drawn, mean */ frame: number; cpu: number; gpu: number | null; /** GPU time after the script was done */ tail: number | null; /** the frame's budget */ budget: number; /** a number that changes when the camera has moved */ view: number; tier: number }
export type Act = 'rung' | 'reach' | 'tier down' | 'tier up' | null;
/**
 * What to give up and what to take back, asked every half second. It acts on late frames only, by whichever of CPU and GPU time
 * explains them, and takes back only what the measured time has room for.
 */
export class Steer {
  rung = 0; reach = 0; /** the tier it may rise to */ ceiling = 3; private slow = 0; private calm = 0; private dire = 0; private trial: { axis: 'rung' | 'reach'; from: number; was: number; view: number; n: number } | null = null;
  private dead = { rung: 0, reach: 0 }; /** how long a step that saved nothing is left alone, twice as long each time */ private rest = { rung: 60e3, reach: 60e3 }; private raised: { axis: 'rung' | 'reach'; from: number; at: number } | null = null; private hold = 0; private wait = 180e3; /** the last reason, for the settings panel */ why = '';
  constructor(public ladder: Rung[], public reaches: number) {}
  /** A new tier, or a new size: everything given back. */
  reset(ladder: Rung[], reaches: number) { this.ladder = ladder; this.reaches = reaches; this.rung = this.reach = 0; this.slow = this.calm = 0; this.trial = this.raised = null; this.dead = { rung: 0, reach: 0 }; this.rest = { rung: 60e3, reach: 60e3 }; }
  private move(axis: 'rung' | 'reach', to: number, why: string): Act { this[axis] = to; this.slow = this.calm = 0; this.why = why; return axis; }
  step(now: number, l: Look): Act {
    const T = l.budget, late = l.frame > T * 1.08; /* one refresh in twelve missed */ if (late) { this.slow += l.frame > T * 2.7 ? 2 : 1; this.calm = 0; } else { this.slow = Math.max(0, this.slow - 1); this.calm++; }
    // without fences, what the script does not explain is put down to the GPU
    const gpu = l.gpu !== null ? Math.min(l.gpu, l.frame) /* no steady frame takes longer than the time between frames */ : l.cpu > T * 0.85 ? 0 : late ? l.frame : 0, known = l.gpu !== null, t = this.trial;
    if (t && l.view !== t.view) this.trial = null;
    else if (t && (known || t.axis === 'reach') && ++t.n >= 3) {
      // a step that saved less than a twentieth of what it was to save is taken back, and not tried again for a minute, then two, then four
      const is = this.bound(l, T) === 'cpu' || !known ? l.cpu : Math.max(l.cpu, gpu); this.trial = null;
      if (late && is > t.was * 0.95 && this[t.axis] > t.from) { this.dead[t.axis] = now + this.rest[t.axis]; this.rest[t.axis] = Math.min(this.rest[t.axis] * 2, 960e3); return this.move(t.axis, t.from, `${t.axis} saved nothing`); }
    }
    if (this.slow >= 4) {
      const r = this.raised; this.raised = null; if (r && now - r.at < 30e3 && this[r.axis] === r.from - 1) { this.hold = now + this.wait; this.wait = Math.min(this.wait * 2, 960e3); return this.move(r.axis, r.from, `${r.axis} did not hold`); }
      const by = this.bound(l, T); this.slow = 0; if (!by) { this.why = 'late, and neither CPU nor GPU explains it'; return null; }
      if (by === 'gpu' && this.rung < this.ladder.length - 1 && now > this.dead.rung) {
        const need = (this.ladder[this.rung].work * T * 0.8) / gpu; let to = this.rung + 1; while (to < this.ladder.length - 1 && this.ladder[to].work > need) to++;
        this.trial = { axis: 'rung', from: this.rung, was: gpu, view: l.view, n: 0 }; return this.move('rung', to, `GPU ${gpu.toFixed(1)} of ${T.toFixed(1)} ms`);
      }
      if (this.reach < this.reaches - 1 && now > this.dead.reach) { const was = by === 'gpu' ? gpu : l.cpu; this.trial = { axis: 'reach', from: this.reach, was, view: l.view, n: 0 }; return this.move('reach', this.reach + 1, `${by === 'gpu' ? 'GPU' : 'CPU'} ${was.toFixed(1)} of ${T.toFixed(1)} ms`); }
      if (by === 'gpu' && l.tier > 0 && l.frame > T * 2.16 && ++this.dire >= 3) { this.dire = 0; this.ceiling = l.tier - 1; this.why = 'GPU, and nothing left to give up'; return 'tier down'; }
      this.why = `${by === 'gpu' ? 'GPU' : 'CPU'}, and nothing left to give up`; return null;
    }
    if (this.calm < 12 || this.trial || now < this.hold) return null; this.dire = 0; const room = T * 0.8, long = this.calm >= 120 && now > this.hold + this.wait;
    // what a rise would cost at the most: a GPU at rest lowers its clock and reads slow, so after a long calm one is tried all the same
    const fits = (k: number, c: number) => (known ? gpu * k < room : this.calm >= 24) && l.cpu * c < room;
    const rise = (axis: 'rung' | 'reach'): Act => { if (long) { this.hold = now; this.wait = Math.min(this.wait * 2, 960e3); } /* each try on trust waits twice as long as the last, whether or not it held */ this.raised = { axis, from: this[axis], at: now }; return this.move(axis, this[axis] - 1, `room for more ${axis}`); };
    if (this.reach > 0 && (fits(1.2, 1.4) || long)) return rise('reach');
    if (this.rung > 0 && (fits(this.ladder[this.rung - 1].work / this.ladder[this.rung].work, 1) || long)) return rise('rung');
    if (this.rung === 0 && this.reach === 0 && l.tier < this.ceiling && this.calm >= 24 && fits(1.8, 1.4)) { this.calm = 0; this.why = 'room for the next tier'; return 'tier up'; }
    return null;
  }
  private bound(l: Look, T: number): 'cpu' | 'gpu' | null { const g = l.gpu !== null ? Math.min(l.gpu, l.frame) : (l.cpu > T * 0.85 ? 0 : l.frame), most = Math.max(l.cpu, g); return most > T * 0.85 || l.cpu + g > T * 1.05 ? ((l.tail ?? g) >= l.cpu ? 'gpu' : 'cpu') : null; }
}

/** How many refreshes a frame is given: more than one on a fast display that the device cannot keep up with, before any of the picture
 *  goes, or to stay within `cap` frames a second. Never fewer than 50 frames a second but by `cap`. */
export class Share {
  n = 1; private slow = 0; private calm = 0; private hold = 0; private wait = 30e3; private raised = -1e9;
  constructor(private cap: number) {}
  private least(hz: number) { return this.cap > 0 ? Math.max(1, Math.ceil(hz / (this.cap * 1.03))) : 1; }
  /** True when the number changed. `frame`: mean milliseconds between frames drawn. */
  step(now: number, hz: number, frame: number, cpu: number, gpu: number | null): boolean {
    const R = 1000 / hz, was = this.n, least = this.least(hz), most = Math.max(least, Math.floor(hz / 50)); this.n = Math.min(most, Math.max(least, this.n)); if (this.n !== was) return true;
    if (frame > this.n * R * 1.15) { this.slow++; this.calm = 0; } else { this.slow = Math.max(0, this.slow - 1); this.calm++; }
    const busy = Math.max(cpu, gpu ?? 0);
    if (this.slow >= 4 && this.n < most) { this.slow = this.calm = 0; if (now - this.raised < 9000) { this.hold = now + this.wait; this.wait = Math.min(this.wait * 2, 960e3); } while (++this.n < most && busy > this.n * R * 0.85); return true; }
    if (this.calm >= 12 && this.n > least && gpu !== null && busy < (this.n - 1) * R * 0.7 && now > this.hold) { this.n--; this.slow = this.calm = 0; this.raised = now; return true; }
    return false;
  }
}
