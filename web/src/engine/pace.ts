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
  private cpus: number[] = []; private gpus: number[] = []; private tails: number[] = []; private ch: MessageChannel | null = null; private left = 0; /** GPU times taken since the start */ sampled = 0; private from = 0; private done = 0; private syncs: { s: WebGLSync; from: number; sent: number; /** when it was last seen not to be passed */ not: number }[] = []; /** when the last sample was begun */ at = 0;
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
    gl.deleteSync(f.s); this.syncs.shift(); if (this.done) { this.sampled++; this.gpus.push(now - Math.max(f.from, this.done)); /* where the script is what is slow, the next frame's keeps the fence from being asked after, so the tail runs only to when it was last asked */ this.tails.push(Math.max(0, f.not - Math.max(f.sent, this.done))); if (this.gpus.length > 5) { this.gpus.shift(); this.tails.shift(); } } this.done = now; if (this.syncs.length) this.ch!.port2.postMessage(0);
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

/** What can be given up, each a number from 0. `region`: whole-region views from one map and merged buildings. `rung`: the ladder above. `trees`: the far form of a
 *  tree in the shadow map and nearer the eye. `reach`: how far the detailed city goes. */
export type Axis = 'region' | 'rung' | 'trees' | 'reach';
/** In the order each is tried, by what is late: pixels do nothing for the script, nor do trees, whose draws stay as many. */
const FOR = { gpu: ['region', 'rung', 'trees', 'reach'], cpu: ['region', 'reach'] } as const satisfies Record<string, Axis[]>;
/** The most a step back costs, GPU and CPU: D-detail.md for the region and the trees. */
const BACK: Record<Exclude<Axis, 'rung'>, [number, number]> = { region: [2.2, 3.2], trees: [1.4, 1.05], reach: [1.2, 1.4] };

export interface Look { /** milliseconds between frames drawn, mean */ frame: number; cpu: number; gpu: number | null; /** GPU time after the script was done */ tail: number | null; /** the frame's budget */ budget: number; /** a number that changes when the camera has moved */ view: number; tier: number;
  /** whether the view has anything that the region or the trees would change */ far?: boolean; leafy?: boolean; /** the device is slowing with heat (Heat) */ hot?: boolean }
export type Act = Axis | 'tier down' | 'tier up' | null;
/** The part of its budget a device slowing with heat is held to. */ const EASE = 0.75;
/**
 * What to give up and what to take back, asked every half second. It acts on late frames only, by whichever of CPU and GPU time
 * explains them, and takes back only what the measured time has room for. While the device is hot, a frame that takes more than
 * three quarters of its budget counts as late, for one step a minute.
 */
export class Steer {
  at: Record<Axis, number> = { region: 0, rung: 0, trees: 0, reach: 0 }; /** the tier it may rise to */ ceiling = 3; private slow = 0; private calm = 0; private dire = 0; private trial: { axis: Axis; from: number; was: number; view: number; n: number } | null = null;
  private dead!: Record<Axis, number>; /** how long a step that saved nothing is left alone, twice as long each time */ private rest!: Record<Axis, number>; private raised: { axis: Axis; from: number; at: number } | null = null; private hold = 0; private wait = 180e3; private eased = -1e9; /** the last reason, for the settings panel */ why = '';
  /** `most`: how far each of the others goes, 0 where it cannot be had */ constructor(public ladder: Rung[], public most: Record<Exclude<Axis, 'rung'>, number>) { this.reset(ladder, most); }
  /** A new tier, or a new size: everything given back. */
  reset(ladder: Rung[], most: Record<Exclude<Axis, 'rung'>, number>) { this.ladder = ladder; this.most = most; this.at = { region: 0, rung: 0, trees: 0, reach: 0 }; this.slow = this.calm = 0; this.trial = this.raised = null; this.dead = { region: 0, rung: 0, trees: 0, reach: 0 }; this.rest = { region: 60e3, rung: 60e3, trees: 60e3, reach: 60e3 }; }
  private end(a: Axis) { return a === 'rung' ? this.ladder.length - 1 : this.most[a]; }
  private sees(a: Axis, l: Look) { return a === 'region' ? !!l.far : a === 'trees' ? !!l.leafy : true; }
  private move(axis: Axis, to: number, why: string): Act { this.at[axis] = to; this.slow = this.calm = 0; this.why = why; return axis; }
  step(now: number, l: Look): Act {
    const B = l.budget, T = l.hot ? B * EASE : B, at = this.at;
    // no steady frame takes longer than the time between frames; without fences, what the script does not explain is put down to the GPU
    const known = l.gpu !== null, missed = l.frame > B * 1.08; /* one refresh in twelve */ const gpu = l.gpu !== null ? Math.min(l.gpu, l.frame) : l.cpu > B * 0.85 ? 0 : missed ? l.frame : 0, busy = Math.max(l.cpu, gpu);
    const warm = !missed && !!l.hot && busy > T && now - this.eased > 60e3, late = missed || warm; if (late) { this.slow += l.frame > B * 2.7 ? 2 : 1; this.calm = 0; } else { this.slow = Math.max(0, this.slow - 1); this.calm++; }
    const by: 'cpu' | 'gpu' | null = busy > T * 0.85 || l.cpu + gpu > T * 1.05 ? ((l.tail ?? gpu) >= l.cpu ? 'gpu' : 'cpu') : null, t = this.trial;
    if (t && l.view !== t.view) this.trial = null;
    else if (t && (known || t.axis === 'reach') && ++t.n >= 3) {
      // a step that saved less than a twentieth of what it was to save is taken back, and not tried again for a minute, then two, then four
      const is = by === 'cpu' || !known ? l.cpu : busy; this.trial = null;
      if (missed && is > t.was * 0.95 && at[t.axis] > t.from) { this.dead[t.axis] = now + this.rest[t.axis]; this.rest[t.axis] = Math.min(this.rest[t.axis] * 2, 960e3); return this.move(t.axis, t.from, `${t.axis} saved nothing`); }
    }
    if (this.slow >= 4) {
      const r = this.raised; this.raised = null; if (r && now - r.at < 30e3 && at[r.axis] === r.from - 1) { this.hold = now + this.wait; this.wait = Math.min(this.wait * 2, 960e3); return this.move(r.axis, r.from, `${r.axis} did not hold`); }
      this.slow = 0; if (!by) { this.why = 'late, and neither CPU nor GPU explains it'; return null; } const was = by === 'gpu' ? gpu : l.cpu, name = by === 'gpu' ? 'GPU' : 'CPU';
      for (const a of FOR[by]) {
        if (at[a] >= this.end(a) || now <= this.dead[a] || !this.sees(a, l)) continue; let to = at[a] + 1; if (warm) this.eased = now;
        // on the ladder, straight to the rung that should fit; one only for heat
        if (a === 'rung' && !warm) { const need = (this.ladder[at.rung].work * T * 0.8) / gpu; while (to < this.ladder.length - 1 && this.ladder[to].work > need) to++; }
        this.trial = { axis: a, from: at[a], was, view: l.view, n: 0 }; return this.move(a, to, `${name} ${was.toFixed(1)} of ${B.toFixed(1)} ms${warm ? ', warm' : ''}: ${a}`);
      }
      if (by === 'gpu' && missed && l.tier > 0 && l.frame > B * 2.16 && ++this.dire >= 3) { this.dire = 0; this.ceiling = l.tier - 1; this.why = 'GPU, and nothing left to give up'; return 'tier down'; }
      this.why = `${name}, and nothing left to give up`; return null;
    }
    if (this.calm < 12 || this.trial || l.hot || now < this.hold) return null; this.dire = 0; const room = T * 0.8, long = this.calm >= 120 && now > this.hold + this.wait;
    // what a rise would cost at the most: a GPU at rest lowers its clock and reads slow, so after a long calm one is tried all the same
    const fits = (k: number, c: number) => (known ? gpu * k < room : this.calm >= 24) && l.cpu * c < room;
    for (const a of ['reach', 'trees', 'rung', 'region'] as const) {
      if (!at[a] || !this.sees(a, l)) continue; const [k, c] = a === 'rung' ? [this.ladder[at.rung - 1].work / this.ladder[at.rung].work, 1] : BACK[a]; if (!fits(k, c) && !long) continue;
      if (long) { this.hold = now; this.wait = Math.min(this.wait * 2, 960e3); } /* each try on trust waits twice as long as the last, whether or not it held */ this.raised = { axis: a, from: at[a], at: now }; return this.move(a, at[a] - 1, `room for more ${a}`);
    }
    if (at.rung === 0 && at.reach === 0 && l.tier < this.ceiling && this.calm >= 24 && fits(1.8, 1.4)) { this.calm = 0; this.why = 'room for the next tier'; return 'tier up'; }
    return null;
  }
}

/**
 * Whether the device is slowing with heat, from how long the same work takes: the GPU's time for one view at one quality, and a fixed
 * loop of script, each against the best it has done. A chip lightly used lowers its clock too, so the loop is compared only with
 * itself at the same load or a lighter one, where it can be no faster. Hot after half a minute of an eighth or more slower; cool after two minutes back, or five with nothing to go by.
 */
export class Heat {
  hot = false; /** how many times slower than at best, as last found */ slower = 1; private best = new Map<string, number>(); private seen = new Map<string, number[]>(); private from = 0; private up = 0; private down = 0; private blank = 0;
  /** One reading of the time that the same work took. `same` names the work: for the GPU the view and quality, whose old ones are forgotten; for the loop the thread's load in fifths of the budget. */
  add(kind: 'gpu' | 'cpu', same: string, ms: number) { const k = kind + same; if (kind === 'gpu' && !this.seen.has(k)) for (const m of [this.best, this.seen]) for (const q of m.keys()) if (q.startsWith('gpu')) m.delete(q); let a = this.seen.get(k); if (!a) this.seen.set(k, (a = [])); a.push(ms); }
  /** Every half second; it judges each ten. True when it changed its mind. */
  step(now: number): boolean {
    if (!this.from) this.from = now; if (now - this.from < 10e3) return false; this.from = now; let r = 0;
    for (const [k, a] of this.seen) { if (a.length < 4) continue; const m = median(a), b = this.best.get(k); a.length = 0; let base = b ?? Infinity; if (k.startsWith('cpu')) for (let i = 0; i < +k.slice(3); i++) base = Math.min(base, this.best.get('cpu' + i) ?? Infinity); if (base < Infinity) r = Math.max(r, m / base); if (b === undefined || m < b) this.best.set(k, m); }
    const was = this.hot; if (!r) { this.up = 0; if (++this.blank >= 30) { this.hot = false; this.blank = 0; } return was !== this.hot; } this.blank = 0; this.slower = r;
    this.up = r > 1.125 ? this.up + 1 : 0; this.down = r < 1.06 ? this.down + 1 : 0; if (!this.hot && this.up >= 3) { this.hot = true; this.down = 0; } else if (this.hot && this.down >= 12) this.hot = false; return was !== this.hot;
  }
}
/** The fixed loop: about a millisecond of arithmetic, its length found once it has been compiled. Returns its time; once a second is a thousandth of the thread. */
export class Loop {
  private n = 0; private x = 1; private go(n: number) { let x = this.x; for (let i = 0; i < n; i++) x = (Math.imul(x, 1103515245) + 12345) | 0; this.x = x; }
  time(): number | null {
    if (!this.n) { for (let k = 0; k < 50; k++) this.go(2000); const t = performance.now(); let n = 0; while (performance.now() - t < 2) { this.go(5000); n += 5000; } this.n = Math.max(5000, n / 2); return null; }
    const t = performance.now(); this.go(this.n); return performance.now() - t;
  }
}

/** How many refreshes a frame is given: more than one on a fast display that the device cannot keep up with, before any of the picture
 *  goes, or to stay within `cap` frames a second. Never fewer than 50 frames a second but by `cap`. */
export class Share {
  n = 1; private slow = 0; private calm = 0; private hold = 0; private wait = 30e3; private raised = -1e9;
  constructor(private cap: number) {}
  private least(hz: number, hot: boolean) { const cap = hot ? Math.min(this.cap || 60, 60) : this.cap; return cap > 0 ? Math.max(1, Math.ceil(hz / (cap * 1.03))) : 1; }
  /** True when the number changed. `frame`: mean milliseconds between frames drawn. */
  step(now: number, hz: number, frame: number, cpu: number, gpu: number | null, hot = false): boolean {
    const R = 1000 / hz, was = this.n, least = this.least(hz, hot), most = Math.max(least, Math.floor(hz / 50)); this.n = Math.min(most, Math.max(least, this.n)); if (this.n !== was) return true;
    if (frame > this.n * R * 1.15) { this.slow++; this.calm = 0; } else { this.slow = Math.max(0, this.slow - 1); this.calm++; }
    const busy = Math.max(cpu, gpu ?? 0);
    if (this.slow >= 4 && this.n < most) { this.slow = this.calm = 0; if (now - this.raised < 9000) { this.hold = now + this.wait; this.wait = Math.min(this.wait * 2, 960e3); } while (++this.n < most && busy > this.n * R * 0.85); return true; }
    if (this.calm >= 12 && this.n > least && gpu !== null && busy < (this.n - 1) * R * 0.7 && now > this.hold) { this.n--; this.slow = this.calm = 0; this.raised = now; return true; }
    return false;
  }
}
