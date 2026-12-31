import type { Entity, Observation } from '../../../shared/model.ts';
import type { Live } from '../live/store.ts';
import type { Fleet } from '../live/fleet.ts';
import type { World } from '../live/world.ts';
import { hourIn } from './dom.ts';
import type { Wx } from './share.ts';

type Frame = { t: number; rows: [string, string, number, number, number, number, number, string, string, 1?][] };
/** One notion of "now": live, a lighting preview, or playback of recorded frames. */
export class Clock {
  onChange: (() => void)[] = []; isLive = true; paused = false; speed = 10; private pt = 0; private frames: Frame[] = []; private loading = false; private loadedTo = 0; private idx = 0; /** `without`: the sources withdrawn from the server's history, asked for in a block's address so that no copy cached from before is used */ range: { from: number; to: number; frames: number; without?: string } = { from: 0, to: 0, frames: 0 }; lightOffset: number | null = null; /** the very moment the light is of, from a shared link (share.ts), whose day may not be today */ private lightAt: number | null = null; /** the weather that moment had, for the sky alone */ sharedWx: Wx | null = null; preview: null | 'spring' | 'summer' | 'autumn' | 'winter' | 'snow' | 'rain' | 'fog' = null; /** a show of fireworks over the city (engine/fireworks.ts), previewed as the light and weather are */ fireworks = false; /** the light was put to midnight for them, and goes back when they stop */ private dimmed = false; /** a date whose season the trees and grass show, set from the console to check one (lb.clock.seasonAt = Date.UTC(2026, 6, 15)); null follows the clock */ seasonAt: number | null = null; pastEnv = new Map<string, any>(); pastObs: Observation[] = []; private ctxT = 0; private fired = 0;
  constructor(private live: Live, private fleet: Fleet, private world: World) { void this.refreshRange(); }
  fire() { this.onChange.forEach((f) => f()); }
  now() { return this.isLive ? this.live.now() : this.pt; }
  env<T = any>(k: string): T | undefined { return this.isLive ? this.live.get(k) : (this.pastEnv.get(k) ?? undefined); }
  weather(): any { return this.env('weather'); }
  lightTime() { if (this.lightAt !== null) return this.lightAt; const n = this.now(); return this.lightOffset == null ? n : n + (this.lightOffset - hourIn(n)) * 3600e3; }
  lightHour() { return this.lightOffset ?? hourIn(this.now()); }
  /** The light of another moment, with its weather, as a shared link asks. */
  lightOf(t: number, wx: Wx | null) { this.lightAt = t; this.lightOffset = hourIn(t); this.sharedWx = wx; this.dimmed = false; this.fire(); }
  setLight(h: number | null) { this.lightOffset = h; this.lightAt = this.sharedWx = null; this.dimmed = false; this.fire(); }
  /** Fireworks need the dark: by day (`dark` false) the light goes to midnight with them, and back again unless it has been set since. */
  setFireworks(on: boolean, dark: boolean) { if (on === this.fireworks) return; this.fireworks = on; if (on && !dark) { this.lightAt = this.sharedWx = null; this.lightOffset = 0; this.dimmed = true; } else if (!on && this.dimmed) { this.lightOffset = null; this.dimmed = false; } this.fire(); }
  async refreshRange() { try { this.range = await (await fetch('api/history/range')).json(); } catch { /* keep the last */ } }
  /** Whether the recording still has a moment. */
  async has(t: number) { await this.refreshRange(); return !!this.range.frames && t >= this.range.from && t <= this.range.to; }
  async seek(t: number) { if (this.isLive) { this.isLive = false; this.world.playback = true; await this.refreshRange(); } this.pt = Math.min(Math.max(t, this.range.from), this.range.to - 30e3); this.frames = []; this.idx = 0; this.loadedTo = this.pt - 40e3; this.ctxT = 0; this.fleet.clear(); this.fleet.playback = this.speed; await this.more(); if (this.loadedTo < this.pt + 60e3) await this.more(); this.fire(); }
  goLive() { this.isLive = true; this.paused = false; this.world.playback = false; this.fleet.playback = 1; this.frames = []; this.fleet.clear(); for (const e of this.live.entities.values()) this.fleet.set(e); this.world.invalidate(); this.fire(); }
  private async more() { if (this.loading || this.loadedTo >= this.range.to) return; this.loading = true; const b = Math.floor(this.loadedTo / 300e3), end = (b + 1) * 300e3; try { const r = await fetch(`api/history/block?b=${b}${this.range.without ? '&without=' + encodeURIComponent(this.range.without) : ''}`); if (!r.ok) throw new Error(String(r.status)); const f: Frame[] = await r.json(); if (!this.isLive) { const last = this.frames.at(-1)?.t ?? this.pt - 40e3; this.frames.push(...f.filter((x) => x.t > last)); this.loadedTo = end; } } catch { await new Promise((r) => setTimeout(r, 1500)); } this.loading = false; }
  tick(dt: number) {
    if (this.isLive) return; if (!this.paused) this.pt += dt * 1000 * this.speed; this.fleet.playback = this.speed; if (this.pt > this.range.to - 20e3) { this.goLive(); return; } if (this.loadedTo - this.pt < Math.max(120e3, this.speed * 20e3)) void this.more();
    while (this.idx < this.frames.length && this.frames[this.idx].t <= this.pt + 1000 * this.speed * 0.2) { const f = this.frames[this.idx], nx = this.frames[this.idx + 1], g = nx ? nx : f, dur = Math.max(120, (nx ? nx.t - f.t : 15000) / this.speed); const seen = new Set<string>(); for (const [id, kind, lat, lon, alt, hd, sp, label, color, est] of g.rows) { seen.add(id); const liveE = this.live.entities.get(id); this.fleet.set({ id, kind: kind as any, source: id.split(':')[0], label, lat, lon, alt, heading: hd < 0 ? undefined : hd, speed: sp, t: g.t, basis: est ? 'estimated' : 'historical', props: { ...(liveE?.props ?? {}), color, route: liveE?.props.route ?? (kind === 'bus' ? /Route (\S+)/.exec(label)?.[1] : this.routeOf(kind, label)), onGround: alt <= 8 && (kind === 'aircraft') && sp < 60 ? true : undefined, vr: 0 } } as Entity, dur); } for (const id of [...this.fleet.tracks.keys()]) if (!seen.has(id)) this.fleet.drop(id); this.idx++; }
    if (this.idx > 200) { this.frames.splice(0, this.idx - 2); this.idx = 2; } if (Math.abs(this.pt - this.ctxT) > 5 * 60e3) { this.ctxT = this.pt; void this.context(this.pt); } const n = performance.now(); if (n - this.fired > 250) { this.fired = n; this.fire(); }
  }
  /** The track a recorded vehicle ran on, from its label: Sydney's labels are the line ("T1", "L2"); Boston's trolleys are "B"…"E" or Mattapan. */
  private routeOf(kind: string, label: string) { const r = label.replace(/ Line$/, ''); return this.fleet.rail[r] || kind !== 'lightrail' ? r : /^[BCDE]$/.test(label) ? 'Green-' + label : 'Mattapan'; }
  private async context(t: number) { try { const d = await (await fetch('api/history/context?t=' + Math.round(t))).json(); this.pastEnv = new Map(d.env.map((e: any) => [e.key, e.value])); this.pastObs = d.obs; this.world.invalidate(); } catch { /* optional */ } }
}
