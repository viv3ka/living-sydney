/**
 * The page's sound. A browser lets a page be heard only once someone has touched it, and Safari only if the sound is started
 * during the touch itself, so the first touch anywhere starts it, however long before there is anything to hear. Until
 * something `want`s it, it is put straight back to sleep.
 */
export class Sound {
  ctx: AudioContext | null = null; private wanted = false; private allowed = false;
  constructor(private on: () => boolean) {
    for (const k of ['pointerup', 'keydown', 'touchend']) addEventListener(k, () => this.wake(), { passive: true });
    document.addEventListener('visibilitychange', () => this.settle());
  }
  /** Called during a touch. */
  wake() {
    if (!this.on() || (this.allowed && !this.wanted)) return; const c = (this.ctx ??= new AudioContext());
    if (c.state !== 'running') void c.resume().then(() => { this.allowed = true; this.settle(); }, () => { /* the next touch may do */ });
  }
  /** Something has sound to make from now on. */
  want() { this.wanted = true; this.settle(); }
  /** Runs while it is wanted, switched on and in view, and sleeps otherwise. */
  settle() { const c = this.ctx; if (!c) return; void (this.wanted && this.on() && !document.hidden ? c.resume() : c.suspend()).catch(() => { /* the next touch may do */ }); }
}
