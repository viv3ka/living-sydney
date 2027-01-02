/**
 * The boing of a jump in the street: a small spring let go, its note leaping up and wobbling as it settles. Made here rather than
 * recorded. Called during the key press itself, which is when a browser allows a page to be heard.
 */
/** How long it lasts, in seconds, and how loud, of 1. */
export const LASTS = 0.75, LOUD = 0.2;
/** The note at `t` seconds, in hertz: up an octave and a half at once, then wobbling about there, ever less and a little quicker. */
export function note(t: number): number { const rise = 1 - Math.exp(-t * 16); return 190 * 2 ** (1.5 * rise - 0.25 * (t / LASTS) + 0.42 * rise * Math.exp(-t * 3.2) * Math.sin(2 * Math.PI * (11 * t + 3 * t * t))); }
/** Plays it into `c` from `at`, `key` times as high. */
export function spring(c: BaseAudioContext, at: number, key = 1): OscillatorNode {
  const curve = new Float32Array(200).map((_, i) => note((i / 199) * LASTS) * key), out = c.createGain(); out.connect(c.destination);
  out.gain.setValueAtTime(0, at); out.gain.linearRampToValueAtTime(LOUD, at + 0.012); out.gain.exponentialRampToValueAtTime(LOUD * 0.45, at + 0.25); out.gain.exponentialRampToValueAtTime(0.0008, at + LASTS);
  // a round note, and a fainter one an octave above for the twang, gone sooner
  const voice = (type: OscillatorType, times: number, loud: number, end: number) => {
    const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueCurveAtTime(curve.map((f) => f * times), at, LASTS);
    g.gain.setValueAtTime(loud, at); g.gain.exponentialRampToValueAtTime(0.001, at + end); o.connect(g).connect(out); o.start(at); o.stop(at + LASTS); return o;
  };
  voice('triangle', 2, 0.3, 0.3); const o = c.createOscillator(); o.frequency.setValueCurveAtTime(curve, at, LASTS); o.connect(out); o.start(at); o.stop(at + LASTS); return o;
}
let ctx: AudioContext | null = null, last: OscillatorNode | null = null;
/** Each a little higher or lower than the one before. */
export function boing() {
  const c = (ctx ??= new AudioContext()); void c.resume().catch(() => { /* the next jump may be heard */ });
  const o = (last = spring(c, c.currentTime + 0.01, 0.92 + Math.random() * 0.16)); o.onended = () => { if (o === last) void c.suspend(); };
}
