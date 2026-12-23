import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { Sound } from '../web/src/live/sound.ts';

// a browser that, like Safari, starts sound only during a touch, and lets it start freely after that
let touching = false, made = 0, on = true; const heard: Record<string, () => void> = {}, page = { hidden: false, addEventListener: (k: string, f: () => void) => { heard[k] = f; } };
class Context {
  state = 'suspended'; private free = false; constructor() { made++; }
  resume() { if (!touching && !this.free) return new Promise<void>(() => {}); this.free = true; this.state = 'running'; return Promise.resolve(); }
  suspend() { this.state = 'suspended'; return Promise.resolve(); }
}
const touch = async () => { touching = true; heard.pointerup(); touching = false; await new Promise((r) => setTimeout(r)); };
beforeEach(() => { made = 0; on = true; page.hidden = false; vi.stubGlobal('AudioContext', Context); vi.stubGlobal('document', page); vi.stubGlobal('addEventListener', page.addEventListener); });
afterEach(() => { vi.unstubAllGlobals(); });

describe('sound', () => {
  it('counts a touch from before there was anything to hear, and sleeps until then', async () => {
    const s = new Sound(() => on); await touch(); expect(s.ctx!.state).toBe('suspended'); s.want(); expect(s.ctx!.state).toBe('running');
  });
  it('starts at the next touch when there was none before', async () => { const s = new Sound(() => on); s.want(); expect(s.ctx).toBeNull(); await touch(); expect(s.ctx!.state).toBe('running'); expect(made).toBe(1); });
  it('sleeps while the page is hidden', async () => { const s = new Sound(() => on); s.want(); await touch(); page.hidden = true; heard.visibilitychange(); expect(s.ctx!.state).toBe('suspended'); page.hidden = false; heard.visibilitychange(); expect(s.ctx!.state).toBe('running'); });
  it('is never made while switched off, stops when switched off, and starts with the switch', async () => {
    on = false; const s = new Sound(() => on); s.want(); await touch(); expect(made).toBe(0);
    on = true; touching = true; s.wake(); touching = false; await Promise.resolve(); expect(s.ctx!.state).toBe('running'); on = false; s.settle(); expect(s.ctx!.state).toBe('suspended');
  });
});
