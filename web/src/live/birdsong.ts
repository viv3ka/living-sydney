/**
 * Birdsong from the trees. When the view is close to trees, birds call from them: recordings of real birds
 * (shared/nature/birdsong, tools/nature/birdsong/build.py), chosen by how often each is reported in the city in that week of
 * the year (ui/calendar.ts), by the hour, and by how many trees stand about. No bird heard is a sighting.
 * The first half is the choosing, plain functions; Birdsong plays what they choose.
 */
import type { Bird, curves } from '../ui/calendar.ts';

export interface Song { name: string; file: string; where: 'any' | 'bush'; when: 'day' | 'night' | 'always'; by: string; licence: string; observation: number }
export type Songs = Record<string, Song>;
/** What the viewer is near: trees within RADIUS of the middle of the view, how far off the view is, sun's altitude, morning or not. */
export interface Scene { trees: number; dist: number; sun: number; morning: boolean; rain: number }

export const RADIUS = 140;
/** How loud the trees are, 0 to 1: whole at the closest views, silent from `FAR` metres. The camera's closest is 220. */
const NEAR = 380, FAR = 1100;
export const closeness = (dist: number) => { const t = Math.min(1, Math.max(0, (FAR - dist) / (FAR - NEAR))); return t * t; };
/** Trees enough about to be bush: about one to every 150 square metres. */
export const BUSH = 400;

/** Calls a second. A lone street tree is quiet, a wood is not; dawn is the busiest hour, night nearly silent. */
export function callRate(s: Scene): number {
  if (!s.trees || closeness(s.dist) <= 0) return 0;
  const many = 0.03 + 0.15 * Math.min(1, Math.sqrt(s.trees / BUSH)), light = s.sun < -6 ? 0.2 : s.sun < 10 ? (s.morning ? 2 : 1.3) : 1;
  return many * light * (1 - 0.7 * Math.min(1, s.rain * 2));
}

export interface Voice { bird: Bird; song: Song; w: number }
/** The birds that may call now, each with its weight: the root of how often it is reported in the week, so that the common birds lead without drowning the rest. */
export function choir(birds: ReturnType<typeof curves>, songs: Songs, week: number, s: Scene): Voice[] {
  const night = s.sun < -6, out: Voice[] = [];
  for (const b of birds) {
    const song = songs[b.species]; if (!song || (song.where === 'bush' && s.trees < BUSH) || (song.when !== 'always' && (song.when === 'night') !== night)) continue;
    const w = Math.sqrt(b.total * b.curve[week]); if (w > 0) out.push({ bird: b, song, w });
  }
  return out;
}

/** One of `list` by weight, `r` in 0..1, any in `not` passed over if there is another. */
export function draw<T extends { w: number; song: Song }>(list: T[], r: number, not: string[] = []): T | null {
  const L = list.filter((x) => !not.includes(x.song.file)), of = L.length ? L : list; let k = r * of.reduce((s, x) => s + x.w, 0);
  for (const x of of) if ((k -= x.w) <= 0) return x; return of[of.length - 1] ?? null;
}

/** Where a tree is heard from: side to side by its place in the view, fainter toward the edge of earshot. */
export interface Tree { x: number; z: number; pan: number; away: number }

export class Birdsong {
  private ctx: AudioContext | null = null; private out!: GainNode; private clips = new Map<string, Promise<AudioBuffer | null>>(); private playing = 0; private recent: string[] = []; private loud = 0; private on: boolean;
  /** the last calls, newest first: what was heard and from where, for the console */ heard: { name: string; x: number; z: number; at: number }[] = [];
  /** `scene` and `trees` are asked for four times a second while the view is close; `birds` is the week's choir. */
  constructor(on: boolean, private scene: () => Scene, private choir: (s: Scene) => Voice[], private tree: () => Tree | null) {
    this.on = on;
    // a browser lets a page make sound only once someone has touched it
    const wake = () => { if (!this.on) return; if (!this.ctx) { this.ctx = new AudioContext(); this.out = this.ctx.createGain(); this.out.gain.value = 0; this.out.connect(this.ctx.destination); } if (!document.hidden) void this.ctx.resume(); };
    for (const k of ['pointerup', 'keydown', 'touchend']) addEventListener(k, wake, { passive: true });
    document.addEventListener('visibilitychange', () => { if (this.ctx) void (document.hidden || !this.on ? this.ctx.suspend() : this.ctx.resume()); });
  }
  get enabled() { return this.on; }
  set enabled(v: boolean) { this.on = v; if (!v) void this.ctx?.suspend(); else if (this.ctx) void this.ctx.resume(); }
  get state() { return this.ctx?.state ?? 'none'; }
  private last = 0;
  /** Once a frame, timed by the sound's own clock, so a slow drawing does not slow the birds. */
  update() {
    const c = this.ctx; if (!c || !this.on || c.state !== 'running') return; const step = Math.min(2, c.currentTime - this.last); if (step < 0.25) return; this.last = c.currentTime;
    const s = this.scene(), near = s.trees ? closeness(s.dist) : 0;
    if (near !== this.loud) { this.loud = near; this.out.gain.setTargetAtTime(near * 0.8, c.currentTime, 0.6); }
    if (this.playing < 4 && Math.random() < 1 - Math.exp(-callRate(s) * step)) void this.call(s);
  }
  private clip(file: string) {
    let p = this.clips.get(file); this.clips.delete(file);
    p ??= fetch('birdsong/' + file).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(String(r.status))))).then((b) => this.ctx!.decodeAudioData(b)).catch(() => { this.clips.delete(file); return null; });
    this.clips.set(file, p); if (this.clips.size > 16) this.clips.delete(this.clips.keys().next().value!); return p;
  }
  private async call(s: Scene) {
    const pick = draw(this.choir(s), Math.random(), this.recent), t = this.tree(), c = this.ctx!; if (!pick || !t) return;
    this.recent = [pick.song.file, ...this.recent].slice(0, 4); this.playing++;
    try {
      const b = await this.clip(pick.song.file); if (!b || !this.on) return;
      const src = c.createBufferSource(), g = c.createGain(), f = c.createBiquadFilter(), p = c.createStereoPanner(); src.buffer = b;
      // a farther bird is fainter and duller
      g.gain.value = 0.9 - 0.65 * t.away; f.type = 'lowpass'; f.frequency.value = 12000 - 7500 * t.away; p.pan.value = Math.max(-0.8, Math.min(0.8, t.pan));
      src.connect(f).connect(g).connect(p).connect(this.out); src.start();
      this.heard = [{ name: pick.song.name, x: t.x, z: t.z, at: Date.now() }, ...this.heard].slice(0, 20);
      await new Promise((r) => { src.onended = r; });
    } finally { this.playing--; }
  }
}
