/**
 * The benchmark (docs/PERFORMANCE_PLAN.md, workstream M). ?bench flies a fixed route through the city's views with the clock,
 * the weather and every random number pinned and a seeded fleet in place of the live feeds, times every frame, and ends on a
 * report (ui/bench.ts). Without ?bench this module exports null and the page is as it was.
 *
 *   ?bench                  the opening view and seven others spread from the nearest to the furthest; the device's guessed tier, held
 *   ?bench=tier:high        that tier, held
 *   ?bench=auto             the quality controller left on, and what it does recorded
 *   ?bench=fleet:2000       that many simulated vehicles (500 unless given, 0 for none)
 *   ?bench=stops:3          that many views; stops:all for every one of them
 *   ?bench=hold:12          seconds measured at each stop (8 unless given)
 *   ?bench=still          the camera does not circle at a stop
 *   ?bench=hour:20          the hour of day it stands at (10 unless given)
 *   ?bench=fleet:0,tier:low several at once
 *   ?bench=pictures         no flight: tools/dev/bench.mjs --pictures asks for each view's picture, every clock stopped (picture())
 *
 * This module is imported before any other of ours, so that the seed is set before anything draws a random number and the
 * observers miss nothing.
 */
import * as THREE from 'three';
import type { Engine } from './engine.ts';
import { U } from './env.ts';
import type { Pose } from './camera.ts';
import type { Live } from '../live/store.ts';
import type { Fleet, Path } from '../live/fleet.ts';
import type { Entity } from '../../../shared/model.ts';
import { TIERS, guessTier, type Tier } from './device.ts';
import { FLAGS, flagsLine } from './flags.ts';
import { CITY } from '../../../shared/city.ts';
import { toLat, toLon, toX, toZ } from '../../../shared/geo.ts';

declare const __COMMIT__: string;
/** The commit the page was built from (web/vite.config.ts), with a + when the build had uncommitted changes. */
export const COMMIT = typeof __COMMIT__ === 'undefined' ? 'unknown' : __COMMIT__;

/** p50, p95, p99 and the worst, milliseconds */
export type Spread = [number, number, number, number];
export interface StopReport {
  name: string; /** frames measured, and how many of them had tiles of the view still to come */ n: number; loading: number; /** seconds until the view was complete, or null if it never was */ wait: number | null;
  frame: Spread; /** CPU, all of a frame's script */ cpu: Spread; /** milliseconds a frame takes with frames drawn one after another as fast as they go: the longer of its script and its GPU time, or near it */ flat: number | null; /** its parts, medians: tiles, callbacks, shadow and reflection, the picture */ parts: [number, number, number, number];
  gpu: Spread | null; /** mean milliseconds a frame of each gpuScope: the shadow, say, is drawn anew only in some frames */ passes: Record<string, number>; draws: number; ktris: number; px: [number, number];
}
export interface Report {
  v: 1; at: string; city: string; cityVersion: string; commit: string; flags: string; bench: string; device: string; screen: string; ua: string; tier: string; /** the rate the browser calls for frames with nothing to draw */ hz: number; /** what the GPU figures are: 'none', no timer queries; 'frame', whole frames only, and read high; 'passes', whole frames and scopes */ gpuTimes: 'none' | 'frame' | 'passes';
  load: { firstFrame: number; lifted: number; complete: number; programsAtComplete: number; programs: number; shaderMs: number; shaderMsAtComplete: number; longest: number | null; blocked: number | null; /** kind → requests, kB over the network, kB as sent (with what the cache held), up to the first complete view */ first: Record<string, [number, number, number]>; /** the same for the whole visit */ all: Record<string, [number, number, number]> };
  stops: StopReport[]; overall: StopReport; between: StopReport; /** seconds, tier and scale at each change */ tiers: [number, string, number][]; notes: string[];
}
export interface Stop { name: string; pose: Pose }

const COLS = 13, MAX_ROWS = 60000;
const enum C { interval, tiles, live, shadow, picture, cpu, gpu, draws, tris, w, h, stop, loading }
/** seconds of flight to a stop, and of standing still before the camera circles; the longest wait for a view to complete */
const FLY = 3, STILL = 1.5, PATIENCE = 45, TURN = 8, ROUNDS = 7, DAY = Date.UTC(2026, 2, 18);
const quantile = (a: number[], q: number) => (a.length ? a[Math.min(a.length - 1, Math.floor(a.length * q))] : 0), r1 = (v: number) => Math.round(v * 10) / 10, r2 = (v: number) => Math.round(v * 100) / 100;
const spread = (a: number[]): Spread => { a.sort((x, y) => x - y); return [r1(quantile(a, 0.5)), r1(quantile(a, 0.95)), r1(quantile(a, 0.99)), r1(a.at(-1) ?? 0)]; };
const median = (a: number[]) => r2(quantile(a.sort((x, y) => x - y), 0.5));
/** The rate of frames so far apart: a usual one if near it. */
const rate = (ms: number) => { const f = 1000 / ms; return [30, 60, 72, 75, 90, 100, 120, 144, 165, 240].find((k) => Math.abs(k / f - 1) < 0.06) ?? Math.round(f); };
/** A seeded generator (mulberry32). */
export function seeded(seed: number) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/** The route: the opening view, then `n - 1` of the city's views whose distances are spread evenly, in ratio, from the nearest to
 *  the furthest, flown in the order the city lists them. n = 0 flies every view. */
export function route(n: number): Stop[] {
  const O = CITY.opening, pose = (v: { lat: number; lon: number; dist: number; az: number; tilt: number }): Pose => ({ x: toX(v.lon), z: toZ(v.lat), dist: v.dist, az: v.az, tilt: v.tilt }), all = CITY.views;
  let some = all; if (n && n - 1 < all.length) {
    const lo = Math.log(Math.min(...all.map((v) => v.dist))), hi = Math.log(Math.max(...all.map((v) => v.dist))), used = new Set<(typeof all)[number]>();
    for (let k = 0; k < n - 1; k++) { const t = lo + ((hi - lo) * k) / Math.max(1, n - 2); let b: (typeof all)[number] | null = null; for (const v of all) if (!used.has(v) && (!b || Math.abs(Math.log(v.dist) - t) < Math.abs(Math.log(b.dist) - t))) b = v; used.add(b!); }
    some = all.filter((v) => used.has(v));
  }
  return [{ name: 'Opening view', pose: pose(O) }, ...some.map((v) => ({ name: v.name, pose: pose(v) }))];
}

/** Simulated vehicles, the same ones for the same seed and number: on the city's own rail, ferry and bus lines where it has them,
 *  else on a lattice about the views; one in sixteen flies. Each is a function of the time alone, and reports a fix every ten
 *  seconds in its turn, as the feeds do. */
class SynthFleet {
  private v: ((t: number) => Entity)[] = [];
  constructor(n: number, fleet: Fleet, stops: Stop[], private t0: number) {
    const rnd = seeded(20261224), source = CITY.stateCode === 'AU-NSW' ? 'tfnsw-bench' : CITY.stateCode === 'AU-VIC' ? 'tv-bench' : 'bench';
    // a city's rail and ferries carry about a quarter of what moves, spread by length; buses the rest
    const rail: { p: Path; kind: Entity['kind']; route: string; color: string }[] = [], bus: { p: Path; route: string }[] = [];
    for (const [route, r] of Object.entries(fleet.rail)) for (const p of r.lines) if (p.len > 500) rail.push({ p, kind: r.type as Entity['kind'], route, color: r.color });
    for (const [route, ls] of Object.entries(fleet.bus)) for (const p of ls) if (p.len > 500) bus.push({ p, route });
    const pick = <T extends { p: Path }>(list: T[]) => { const cum: number[] = []; let s = 0; for (const x of list) cum.push((s += x.p.len)); return () => { const k = rnd() * s; let a = 0, b = cum.length - 1; while (a < b) { const m = (a + b) >> 1; if (cum[m] < k) a = m + 1; else b = m; } return list[a]; }; }, aRail = pick(rail), aBus = pick(bus);
    const span = { x: stops.map((s) => s.pose.x), z: stops.map((s) => s.pose.z) }, X0 = Math.min(...span.x) - 15000, X1 = Math.max(...span.x) + 15000, Z0 = Math.min(...span.z) - 15000, Z1 = Math.max(...span.z) + 15000;
    const at = (x: number, z: number) => ({ lat: toLat(z), lon: toLon(x) }), wrap = (v: number, a: number, b: number) => a + ((((v - a) % (b - a)) + (b - a)) % (b - a));
    for (let i = 0; i < n; i++) {
      const id = `${source}:${i}`, base = { id, source, label: `Simulated ${i}`, basis: 'simulated' as const };
      if (i % 16 === 15) {
        const x = X0 + rnd() * (X1 - X0), z = Z0 + rnd() * (Z1 - Z0), heading = Math.floor(rnd() * 360), speed = 70 + rnd() * 150, alt = 300 + rnd() * 6000, h = (heading * Math.PI) / 180, type = ['B738', 'A320', 'B789', 'A388', 'DH8D', 'C172'][Math.floor(rnd() * 6)];
        this.v.push((t) => { const d = (speed * (t - this.t0)) / 1000; return { ...base, kind: 'aircraft', ...at(wrap(x + Math.sin(h) * d, X0, X1), wrap(z - Math.cos(h) * d, Z0, Z1)), alt, heading, speed, t, props: { type, callsign: 'SIM' + i } }; });
      } else if (rail.length || bus.length) {
        const on = rail.length && (!bus.length || i % 4 === 0), l = on ? aRail() : aBus(), p = l.p, s0 = rnd() * p.len, speed = on ? 9 + rnd() * 9 : 6 + rnd() * 7, o = { x: 0, y: 0, z: 0, tx: 0, tz: 0, u: 0 }, kind = on ? (l as (typeof rail)[number]).kind : 'bus', props = { route: l.route, ...(p.dir >= 0 ? { dir: p.dir } : {}), ...(on ? { color: (l as (typeof rail)[number]).color } : {}) };
        this.v.push((t) => { p.at(wrap(s0 + (speed * (t - this.t0)) / 1000, 0, p.len), o); return { ...base, kind, ...at(o.x, o.z), heading: ((Math.atan2(o.tx, -o.tz) * 57.29578) + 360) % 360, speed, t, props }; });
      } else {
        // no lines: buses on a lattice 140 m apart about each view in turn, running to and fro along it
        const s = stops[i % stops.length].pose, k = Math.floor(i / stops.length), side = Math.ceil(Math.sqrt(n / stops.length)), x = s.x + ((k % side) - side / 2) * 140, z = s.z + (Math.floor(k / side) - side / 2) * 140, speed = 6 + rnd() * 7, east = rnd() < 0.5;
        this.v.push((t) => { const d = (speed * (t - this.t0)) / 1000 % 1200, out = d < 600, f = out ? d : 1200 - d; return { ...base, kind: 'bus', ...at(x + (east ? f : 0), z + (east ? 0 : f)), heading: east ? (out ? 90 : 270) : out ? 180 : 0, speed, t, props: {} }; });
      }
    }
  }
  get size() { return this.v.length; }
  all(t: number) { return this.v.map((f) => f(t)); }
  /** the tenth of them whose turn it is to report in second `s` */
  turn(s: number, t: number) { const out: Entity[] = []; for (let i = s % 10; i < this.v.length; i += 10) out.push(this.v[i](t)); return out; }
}

type Net = { url: string; end: number; sent: number; body: number };
const KIND: Record<string, string> = { g: 'ground', f: 'far ground', b: 'buildings', m: 'mid buildings', l: 'far buildings', t: 'trees', p: 'people' };
const kindOf = (url: string) => { const p = url.split('?')[0], m = /\/city\/(?:([a-z])\/|(.+))/.exec(p); return m ? (m[1] ? KIND[m[1]] ?? m[1] : m[2]) : /\/assets\//.test(p) ? 'code' : /\/api\//.test(p) ? 'api' : 'page'; };

class Bench {
  readonly opts = new Map<string, string>(); auto = false; tier: Tier | null = null; stops: Stop[]; hold: number; fleetN: number;
  /** what the panel says and shows; ui/bench.ts sets them */ onStep: ((s: string) => void) | null = null; onDone: ((r: Report) => void) | null = null; report: Report | null = null;
  private en!: Engine; private live!: Live; private fleet!: Fleet; private ready = false; private synth: SynthFleet | null = null;
  private rows = new Float32Array(COLS * MAX_ROWS); private n = 0; private t0 = 0; private last = 0; private broken = true; private a = 0; private b = 0; private c = 0; private d = 0;
  private phase: 'load' | 'fly' | 'wait' | 'hold' | 'flat' | 'done' = 'load'; private i = 0; private since = 0; private waits: (number | null)[] = []; private flats: number[][] = []; private probing = false; private pin: THREE.WebGLRenderTarget | null = null; private hz = 0; private time0 = 0; private seen = false; private gaps = 0;
  private net: Net[] = []; private tasks: [number, number][] = []; private canTask = false; private marks = { firstFrame: 0, lifted: 0, complete: 0, programs: 0, shader: 0 }; private shader = 0; private tiers: [number, string, number][] = []; private notes: string[] = [];
  constructor(q: string) {
    for (const p of q.split(',').map((s) => s.trim()).filter(Boolean)) { const [k, v] = p.split(':'); this.opts.set(k, v ?? 'true'); }
    const num = (k: string, d: number) => { const v = Number(this.opts.get(k)); return this.opts.has(k) && Number.isFinite(v) && v >= 0 ? v : d; };
    this.auto = this.opts.has('auto'); const t = this.opts.get('tier') as Tier; if (TIERS.includes(t)) this.tier = t; else if (t) this.notes.push(`no tier ${t}`);
    this.stops = route(this.opts.get('stops') === 'all' ? 0 : Math.max(1, num('stops', 8))); this.hold = Math.max(3, num('hold', 8)); this.fleetN = Math.min(20000, Math.round(num('fleet', 500)));
    Math.random = seeded(1);
    // this visit neither reads nor changes the visitor's saved choices, so every run starts from the defaults; the welcome counts as seen
    const get = Storage.prototype.getItem, set = Storage.prototype.setItem;
    Storage.prototype.getItem = function (k) { return this === localStorage && k.startsWith('lb.') ? (k === 'lb.met' ? 'true' : null) : get.call(this, k); };
    Storage.prototype.setItem = function (k, v) { if (!(this === localStorage && k.startsWith('lb.'))) set.call(this, k, v); };
    const add = (l: any[]) => { for (const [url, end, sent, body] of l) this.net.push({ url, end, sent, body }); };
    const seen = 'l=>l.getEntries().map(e=>[e.name,e.responseEnd+performance.timeOrigin,e.transferSize||0,e.encodedBodySize||0])';
    try { new PerformanceObserver((l) => add(l.getEntries().map((e: any) => [e.name, e.responseEnd + performance.timeOrigin, e.transferSize || 0, e.encodedBodySize || 0]))).observe({ type: 'resource', buffered: true }); } catch { this.notes.push('no resource timing'); }
    try { if (PerformanceObserver.supportedEntryTypes.includes('longtask')) { new PerformanceObserver((l) => { for (const e of l.getEntries()) this.tasks.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true }); this.canTask = true; } } catch { /* not offered */ }
    // the tiles are fetched by workers, whose requests the page's own timeline leaves out: each worker reports its own
    try {
      const W = self.Worker, ch = new BroadcastChannel('lb.bench' + performance.timeOrigin); ch.onmessage = (e) => add(e.data);
      self.Worker = class extends W { constructor(u: string | URL, o?: WorkerOptions) {
        if (o?.type !== 'module') { super(u, o); return; }
        const src = `import ${JSON.stringify(new URL(u, location.href).href)};const c=new BroadcastChannel(${JSON.stringify(ch.name)}),f=${seen};new PerformanceObserver(l=>c.postMessage(f(l))).observe({type:'resource',buffered:true});`;
        super(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })), o);
      } };
    } catch { this.notes.push('tile requests not counted'); }
    document.addEventListener('visibilitychange', () => { this.broken = true; if (document.hidden && this.phase !== 'done') this.gaps++; });
  }
  /** Once the engine exists: hold its tier, and time the calls that make shaders. */
  attach(en: Engine) {
    this.en = en; if (!this.auto) { const g = this.tier ?? guessTier(en.gpu); en.setQuality(g === 'software' ? 'mini' : g); }
    const gl = en.r.getContext() as any; for (const k of ['compileShader', 'linkProgram', 'getProgramParameter', 'getShaderParameter', 'getProgramInfoLog', 'getShaderInfoLog', 'getActiveUniform', 'getActiveAttrib']) { const f = gl[k].bind(gl); gl[k] = (...a: unknown[]) => { const t = performance.now(), v = f(...a); this.shader += performance.now() - t; return v; }; }
    gpu.init(en.r.getContext() as WebGL2RenderingContext, (row, ms) => { this.rows[row * COLS + C.gpu] = ms; });
  }
  /** In place of the live feeds: pinned weather, tide and time now, and the fleet once the lines it runs on (`shapes`) are in. */
  begin(live: Live, fleet: Fleet, shapes: Promise<unknown>) {
    this.live = live; this.fleet = fleet; const hour = Math.min(23.99, Number(this.opts.get('hour') ?? 10) || 0), mid = Number(new Date(DAY).toLocaleString('en-GB', { timeZone: CITY.timeZone, hour: '2-digit', hour12: false })) % 24, t = DAY + (hour - mid) * 3600e3;
    this.time0 = t; live.skew = t - Date.now(); (live as any).state(true); const env = (key: string, value: unknown) => ({ key, value, t, source: 'bench', basis: 'simulated' as const });
    this.feed({ now: live.now(), env: [env('weather', { wx: 'clear', cloud: 0.3, tempC: 20, windMps: 4, visibilityM: 16000 }), env('tide', { levelMsl: 0 })] });
    void shapes.then(() => {
      if (this.fleetN) { this.synth = new SynthFleet(this.fleetN, fleet, this.stops, t); const now = live.now(); this.feed({ now, up: this.synth.all(now) }); let s = 0; const beat = setInterval(() => { if (this.phase === 'done' || this.opts.has('pictures')) return clearInterval(beat); if (document.hidden) return; const now = live.now(), e = this.synth!.turn(s++, now); this.feed({ now, patch: e.map(({ id, lat, lon, heading, t }) => ({ id, lat, lon, heading, t })) }); }, 1000); }
      this.ready = true;
    });
    try { void (navigator as any).wakeLock?.request('screen').catch(() => {}); } catch { /* the screen may sleep */ }
  }
  /** As a message from the server would arrive, with all that it costs the page. */
  private feed(d: { now: number; up?: Entity[]; patch?: Partial<Entity>[]; env?: unknown[] }) { (this.live as any).delta(d, false); }

  /** drawing frames back to back: the time between them says nothing of the display */ get flooding() { return this.phase === 'flat'; }
  // ---- hooks in Engine.frame, in their order
  frameStart() {
    if (this.probing) return; const now = performance.now(); if (this.phase !== 'done' && this.live) this.step(now); this.a = performance.now(); const o = this.n * COLS; if (this.n < MAX_ROWS) { this.rows[o + C.interval] = this.broken || !this.last ? 0 : this.a - this.last; this.rows[o + C.gpu] = -1; } this.last = this.a; this.broken = false; gpu.frame(this.n < MAX_ROWS ? this.n : -1, this.phase === 'hold' ? this.i : -1);
  }
  tilesDone() { this.b = performance.now(); }
  liveDone() { this.c = performance.now(); }
  shadowDone() { this.d = performance.now(); }
  frameEnd() {
    if (this.probing) return; gpu.end(); const e = performance.now(), en = this.en; if (!en || this.phase === 'done') return; if (!this.marks.firstFrame) this.marks.firstFrame = e;
    if (this.phase === 'load') return; if (this.phase === 'flat') this.flatOut(); if (this.n >= MAX_ROWS) return; const r = this.rows, o = this.n++ * COLS, R = en.r.info.render;
    r[o + C.tiles] = this.b - this.a; r[o + C.live] = this.c - this.b; r[o + C.shadow] = this.d - this.c; r[o + C.picture] = e - this.d; r[o + C.cpu] = e - this.a; r[o + C.draws] = R.calls; r[o + C.tris] = R.triangles; r[o + C.w] = en.post.w; r[o + C.h] = en.post.h; r[o + C.loading] = en.city.pending > 0 ? 1 : 0;
    r[o + C.stop] = this.phase === 'hold' ? this.i : this.phase === 'fly' ? -1 : -2;
    const t = this.tiers.at(-1); if (!t || t[1] !== en.tier || t[2] !== r2(en.scale)) this.tiers.push([r1((e - this.t0) / 1000), en.tier, r2(en.scale)]);
  }
  /** Where the flight is, moved on before the camera is. */
  private step(now: number) {
    const en = this.en, city = en.city, s = (now - this.since) / 1000, go = (p: typeof this.phase) => { this.phase = p; this.since = now; }, stop = this.stops[this.i], say = (w: string) => this.onStep?.(w);
    if (this.phase === 'load') {
      const boot = document.querySelector('.boot'); if (!this.marks.lifted && (!boot || boot.classList.contains('out'))) this.marks.lifted = now;
      if (!this.seen && city.loadedOnce) { this.seen = true; this.marks.complete = now; this.marks.programs = en.r.info.programs?.length ?? 0; this.marks.shader = this.shader; }
      if (this.marks.lifted && this.ready && (this.seen || now > 90e3)) { if (this.opts.has('pictures')) { this.phase = 'done'; say('pictures'); return; } if (!this.seen) this.notes.push('the first view was not complete after 90 s'); this.t0 = now; en.rig.flyTo(stop.pose, FLY); go('fly'); say(`1 of ${this.stops.length} · ${stop.name}`); }
    } else if (this.phase === 'fly') { if (s >= FLY + 0.3) { en.rig.snap(stop.pose); go('wait'); this.seen = false; } }
    else if (this.phase === 'wait') {
      // complete once nothing in view is missing; measured once the queue is empty too, trees and people included
      if (!this.seen && city.pending === 0 && s > 0.1) { this.seen = true; this.waits[this.i] = r1(s); }
      if ((this.seen && city.stats().queue === 0 && (city as any).inflight === 0 && s > 1) || s > PATIENCE) { if (!this.seen) { this.waits[this.i] = null; this.notes.push(`${stop.name} was not complete after ${PATIENCE} s`); } go('hold'); }
    } else if (this.phase === 'hold') {
      if (s < this.hold) { if (s > STILL && !this.opts.has('still')) en.rig.snap({ az: stop.pose.az + (s - STILL) * TURN }); return; }
      go('flat');
    } else if (this.phase === 'flat') {
      if ((this.flats[this.i]?.length ?? 0) < ROUNDS && s < 12) return; this.broken = true;
      if (++this.i < this.stops.length) { en.rig.flyTo(this.stops[this.i].pose, FLY); go('fly'); say(`${this.i + 1} of ${this.stops.length} · ${this.stops[this.i].name}`); }
      else { this.i--; go('done'); void this.finish(); }
    }
  }
  /** One round of frames drawn back to back: the time of five less that of one, over four, with the GPU's queue emptied about each
   *  by reading a pixel back. Timer queries are missing from most phones and read high on a Mac; this wants neither. The camera
   *  turns as it does at the stop, so the shadow and the reflection are drawn as often as they are there. */
  private flatOut() {
    const en = this.en, px = new Uint8Array(4), az = en.rig.pose.az; this.pin ??= new THREE.WebGLRenderTarget(1, 1, { type: THREE.UnsignedByteType, depthBuffer: false });
    const drain = () => { en.r.setRenderTarget(this.pin); en.r.clear(); en.r.readRenderTargetPixels(this.pin!, 0, 0, 1, 1, px); en.r.setRenderTarget(null); }, run = (n: number) => { const t = performance.now(); for (let k = 0; k < n; k++) { en.rig.snap({ az: en.rig.pose.az + TURN / 60 }); en.frame(1 / 60, performance.now()); } drain(); return performance.now() - t; };
    this.probing = true; try { drain(); const one = run(1), five = run(5); (this.flats[this.i] ??= []).push(Math.max(0, (five - one) / 4)); } finally { this.probing = false; en.rig.snap({ az }); }
  }
  /** The display's rate, from frames in which nothing is drawn; then the report. */
  private async finish() {
    const en = this.en, was = en.manual, gaps: number[] = []; en.manual = true; await new Promise((r) => setTimeout(r, 300)); let last = await new Promise(requestAnimationFrame);
    for (let k = 0; k < 40; k++) { const t = await new Promise<number>(requestAnimationFrame); gaps.push(t - last); last = t; }
    en.manual = was; this.hz = rate(quantile(gaps.sort((a, b) => a - b), 0.5) || 16.7); this.report = this.sum(); this.onDone?.(this.report);
  }
  /** Under ?bench=pictures: stop `i` at an hour of the day, drawn with every clock stopped, the vehicles laid out afresh and the random
   *  numbers begun again, so that two pages which draw alike give the same pixels but for the scene's own flicker. Returns them,
   *  the tiles drawn, and the land's own data. */
  async picture(i: number, hour: number) {
    const en = this.en, city = en.city as any, lb = (window as any).lb, D = Date.now, R = Math.random, sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
    en.manual = false; lb.clock.setLight(hour); en.rig.snap(this.stops[i].pose); await sleep(1200); const end = performance.now() + PATIENCE * 1000; let calm = 0;
    while (calm < 4 && performance.now() < end) { await sleep(100); calm = city.pending === 0 && city.queue.length === 0 && city.inflight === 0 && city.ready.length === 0 && !city.awaited.size ? calm + 1 : 0; }
    let now = 1e8 + (i * 24 + hour) * 1e6; en.manual = true; const day = D.call(Date);
    try {
      Date.now = () => day; performance.now = () => now; this.live.skew = this.time0 - day; const draw = (dt: number) => { Math.random = seeded(7); now += dt * 1000; en.frame(dt, now); };
      Math.random = seeded(3); this.fleet.clear(); for (const e of this.synth?.all(this.time0) ?? []) this.fleet.set(e); now += 1000;
      for (let k = 0; k < 100; k++) draw(0.1); // long enough for the light, the camera and whatever else eases to arrive
      en.time = 1000; U.uCloudOff.value.set(0.3, 0.7); for (let k = 0; k < 4; k++) { en.sDirty = true; (en as any).rTick = 1; draw(0); }
      const gl = en.r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); const png = en.canvas.toDataURL('image/png'); en.r.resetState();
      const land = city.heightData as Float32Array; let sum = 0; for (let k = 0; k < land.length; k++) sum = (Math.imul(sum, 31) + Math.round(land[k] * 16)) | 0;
      return { px, w, h, png, whole: calm >= 4, land: `${city.version} ${land.length} ${sum}`, tiles: ([...city.tiles.values()] as any[]).filter((t) => t.objs.some((o: any) => o.visible)).map((t) => t.key).sort().join(' '), vehicles: this.fleet.visible.length };
    } finally { Date.now = D; delete (performance as any).now; Math.random = R; }
  }
  private sumOf(name: string, keep: (stop: number) => boolean, wait: number | null, scopes: number[]): StopReport {
    const r = this.rows, col: number[][] = Array.from({ length: COLS }, () => []); let n = 0, loading = 0, last = 0;
    for (let i = 0; i < this.n; i++) { const o = i * COLS; if (!keep(r[o + C.stop])) continue; n++; loading += r[o + C.loading]; last = o; for (let c = 0; c < COLS; c++) if (!(c === C.interval && r[o + c] <= 0) && !(c === C.gpu && r[o + c] < 0)) col[c].push(r[o + c]); }
    return { name, n, loading, wait, frame: spread(col[C.interval]), cpu: spread(col[C.cpu]), flat: ((f) => (f.length ? median(f) : null))(scopes.flatMap((k) => this.flats[k] ?? [])), parts: [median(col[C.tiles]), median(col[C.live]), median(col[C.shadow]), median(col[C.picture])], gpu: col[C.gpu].length ? spread(col[C.gpu]) : null, passes: gpu.passes(scopes), draws: Math.round(median(col[C.draws])), ktris: Math.round(median(col[C.tris]) / 1000), px: [r[last + C.w], r[last + C.h]] };
  }
  private bytes(until: number) { const out: Record<string, [number, number, number]> = {}; for (const e of this.net) { if (e.end - performance.timeOrigin > until) continue; const k = (out[kindOf(e.url)] ??= [0, 0, 0]); k[0]++; k[1] += e.sent / 1000; k[2] += e.body / 1000; } for (const k of Object.values(out)) { k[1] = Math.round(k[1]); k[2] = Math.round(k[2]); } return out; }
  /** Names in ?perf that no switch has: a slip, or a page older than the switch, whose numbers would pass for the switch's. */
  strangers() { return (new URLSearchParams(location.search).get('perf') ?? '').split(',').map((s) => s.trim().replace(/^-/, '').split(':')[0]).filter((k) => k && k !== 'none' && k !== '?' && !FLAGS.has(k)); }
  private sum(): Report {
    const odd = this.strangers(); if (odd.length) this.notes.push(`this page has no switch ${odd.join(', ')}`);
    const en = this.en, m = this.marks, early = this.tasks.filter(([t]) => t < (m.complete || Infinity)); if (this.gaps) this.notes.push(`the page was hidden ${this.gaps} time${this.gaps > 1 ? 's' : ''} during the run`); if (this.n >= MAX_ROWS) this.notes.push('too many frames: the last were not recorded'); if (gpu.disjoint) this.notes.push(`${gpu.disjoint} GPU timings thrown away as disjoint`);
    return {
      v: 1, at: new Date().toISOString(), city: CITY.id, cityVersion: en.city.version, commit: COMMIT, flags: flagsLine(), bench: [...this.opts].map(([k, v]) => (v === 'true' ? k : `${k}:${v}`)).join(',') || 'defaults', device: en.diag().replace(/ · \d+ fps/, ''), screen: `${innerWidth}×${innerHeight} at ${r2(devicePixelRatio)}`, ua: navigator.userAgent.slice(0, 200), tier: en.tier + (this.auto ? ' (auto)' : ''),
      hz: this.hz, gpuTimes: gpu.gl ? (gpu.whole ? 'frame' : 'passes') : 'none',
      load: { firstFrame: Math.round(m.firstFrame), lifted: Math.round(m.lifted), complete: Math.round(m.complete), programsAtComplete: m.programs, programs: en.r.info.programs?.length ?? 0, shaderMs: Math.round(this.shader), shaderMsAtComplete: Math.round(m.shader), longest: this.canTask ? Math.round(Math.max(0, ...early.map((t) => t[1]))) : null, blocked: this.canTask ? Math.round(early.reduce((s, t) => s + t[1] - 50, 0)) : null, first: this.bytes(m.complete || Infinity), all: this.bytes(Infinity) },
      stops: this.stops.map((s, i) => this.sumOf(s.name, (k) => k === i, this.waits[i] ?? null, [i])), overall: this.sumOf('All stops', (k) => k >= 0, null, this.stops.map((_, i) => i)), between: this.sumOf('In flight', (k) => k === -1, null, []), tiers: this.tiers.slice(0, 40), notes: this.notes,
    };
  }
}

/** GPU time by timer queries, which cannot overlap: even frames are timed whole, odd ones by scope. Results come back some frames later.
 *  Through ANGLE on Metal (Chromium on a Mac) a query spans the life of its command buffer, the other passes' work and any wait included:
 *  passes there added up to 120 ms in a frame of 8 (docs/performance/P-pixels.md). So scopes are not timed on Metal at all, and whole frames,
 *  which read high for the same reason, are reported as such. tools/dev/passes.mjs times single passes there. */
const gpu = {
  gl: null as WebGL2RenderingContext | null, ext: null as any, put: (_row: number, _ms: number) => {}, busy: [] as { q: WebGLQuery; row: number; stop: number; name: string; frame: number }[], idle: [] as WebGLQuery[], row: -1, stop: -1, count: 0, scoped: false, whole: false, open: false, stack: [] as string[], disjoint: 0,
  /** milliseconds by stop, scope and frame */ sums: new Map<string, Map<number, number>>(),
  init(gl: WebGL2RenderingContext, put: (row: number, ms: number) => void) { this.ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'); if (this.ext) { const dbg = gl.getExtension('WEBGL_debug_renderer_info'); this.whole = /metal|apple/i.test(String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER))); this.gl = gl; this.put = put; } },
  begin(name: string) { const gl = this.gl!, q = this.idle.pop() ?? gl.createQuery()!; gl.beginQuery(this.ext.TIME_ELAPSED_EXT, q); this.open = true; this.busy.push({ q, row: this.row, stop: this.stop, name, frame: this.count }); },
  close() { if (this.open) { this.gl!.endQuery(this.ext.TIME_ELAPSED_EXT); this.open = false; } },
  frame(row: number, stop: number) { if (!this.gl) return; this.poll(); this.count++; this.row = row; this.stop = stop; this.stack.length = 0; const room = row >= 0 && this.busy.length < 200; this.scoped = room && !this.whole && stop >= 0 && this.count % 2 === 1; if (room && !this.scoped) this.begin(''); },
  end() { if (!this.gl) return; this.close(); this.scoped = false; },
  poll() {
    const gl = this.gl!; if (!this.busy.length) return; if (gl.getParameter(this.ext.GPU_DISJOINT_EXT)) { this.disjoint += this.busy.length; for (const b of this.busy) gl.deleteQuery(b.q); this.busy.length = 0; return; }
    while (this.busy.length && gl.getQueryParameter(this.busy[0].q, gl.QUERY_RESULT_AVAILABLE)) { const b = this.busy.shift()!, ms = gl.getQueryParameter(b.q, gl.QUERY_RESULT) / 1e6; this.idle.push(b.q); if (!b.name) this.put(b.row, ms); else { const k = b.stop + '|' + b.name, m = this.sums.get(k) ?? this.sums.set(k, new Map()).get(k)!; m.set(b.frame, (m.get(b.frame) ?? 0) + ms); } }
  },
  passes(stops: number[]) { const by = new Map<string, number[]>(); for (const [k, m] of this.sums) { const i = k.indexOf('|'), name = k.slice(i + 1); if (stops.includes(+k.slice(0, i))) (by.get(name) ?? by.set(name, []).get(name)!).push(...m.values()); } return Object.fromEntries([...by].map(([k, a]) => [k, r2(a.reduce((s, v) => s + v, 0) / a.length)])); },
};
const nothing = () => {};
const closeScope = () => { gpu.close(); gpu.stack.pop(); const up = gpu.stack.at(-1); if (up) gpu.begin(up); };
/**
 * Times the GPU on what is drawn until the function it returns is called: `const done = gpuScope('bloom'); …; done();`. One
 * inside another takes its time out of the outer one's. It does nothing without ?bench, without timer queries, or on Metal, whose
 * queries cannot tell one pass from another.
 */
export function gpuScope(name: string): () => void { if (!gpu.scoped) return nothing; gpu.close(); gpu.stack.push(name); gpu.begin(name); return closeScope; }

const asked = typeof location === 'undefined' ? null : new URLSearchParams(location.search).get('bench');
export const BENCH: Bench | null = asked === null ? null : new Bench(asked);
