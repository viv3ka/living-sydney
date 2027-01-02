/**
 * Lines along roads (observed speeds, closures, road works), laid on what the road lies on: the ground, or the deck of a bridge where the line
 * runs up on to one. They are hidden by whatever stands in front of them, so they have to be at the height of the road and not merely near it.
 */
import { toX, toZ } from '../../../shared/geo.ts';

/** What of the city a line is laid on (engine/tiles.ts). */
export interface Land { height(x: number, z: number): number; deck(x: number, z: number, lowest?: boolean): number | null | undefined; groundLoaded(x: number, z: number): boolean }
type Path = [number, number][];
/** metres between heights where the ground's tile is in, and where it is not */ const FINE = 15, COARSE = 60;
/** how steep a road may be before its rise counts against it */ const GRADE = 0.12;
/** what it costs, in metres of leap, to be beneath a deck at one height */ const BENEATH = 0.4;
/** how many metres a deck may be missing for between two pieces of it that both stand HIGH metres or more off the ground: a joint, or a length where the line runs beside the deck as drawn */ const GAP = 500, HIGH = 6;

interface Laid { /** x, y, z of each height along it */ at: Float32Array; /** a point in each tile that was not in yet */ wait: [number, number][] }
export class Drape {
  private kept = new WeakMap<Path, Laid>();
  constructor(private land: Land) {}
  /** Whether a line would be laid better now than it was: a tile it crosses has come since. */
  stale(path: Path): boolean { const l = this.kept.get(path); return !l || l.wait.some(([x, z]) => this.land.groundLoaded(x, z)); }
  /** The line's points, x, y and z of each. Kept with the path, which is a new one whenever its source sends it again. */
  lay(path: Path): Float32Array {
    if (!this.stale(path)) return this.kept.get(path)!.at;
    const L = this.land, X: number[] = [], Z: number[] = [], wait = new Map<string, [number, number]>();
    for (let i = 0; i < path.length; i++) {
      const x = toX(path[i][1]), z = toZ(path[i][0]); if (!i) { X.push(x); Z.push(z); continue; }
      const px = X[X.length - 1], pz = Z[Z.length - 1], m = Math.hypot(x - px, z - pz), near = L.groundLoaded(px, pz) || L.groundLoaded(x, z), n = Math.max(1, Math.ceil(m / (near ? FINE : COARSE)));
      for (let k = 1; k <= n; k++) { X.push(px + ((x - px) * k) / n); Z.push(pz + ((z - pz) * k) / n); }
    }
    for (let i = 0; i < X.length; i++) if (!L.groundLoaded(X[i], Z[i])) { const k = `${Math.floor(X[i] / 1000)},${Math.floor(-Z[i] / 1000)}`; if (!wait.has(k)) wait.set(k, [X[i], Z[i]]); }
    const Y = this.levels(X, Z), at = new Float32Array(X.length * 3); for (let i = 0; i < X.length; i++) { at[i * 3] = X[i]; at[i * 3 + 1] = Y[i]; at[i * 3 + 2] = Z[i]; }
    this.kept.set(path, { at, wait: [...wait.values()] }); return at;
  }
  /** The height at each point: the ground, or one of the decks over it, whichever way along the whole line asks for the least. A road does not leap
   *  from one to the other, and it seldom runs on beneath a deck, though it may well cross under one. */
  private levels(X: number[], Z: number[]): Float64Array {
    const n = X.length, L = this.land, low = X.map((x, i) => L.height(x, Z[i])), top = X.map((x, i) => { const y = L.deck(x, Z[i]); return y != null && y > low[i] ? y : null; }), under = X.map((x, i) => { if (top[i] === null) return null; const y = L.deck(x, Z[i], true); return y != null && y > low[i] && y < top[i]! - 1 ? y : null; });
    for (let i = 1; i < n; i++) if (top[i] === null && top[i - 1] !== null) {
      let k = i, m = 0; while (k < n && top[k] === null && m < GAP) { m += Math.hypot(X[k] - X[k - 1], Z[k] - Z[k - 1]); k++; } const a = top[i - 1]!, b = k < n ? top[k] : null;
      if (b !== null && a - low[i - 1] > HIGH && b - low[k] > HIGH) for (let j = i; j < k; j++) top[j] = Math.max(low[j], a + ((b - a) * (j - i + 1)) / (k - i + 1)); i = k;
    }
    const at = [low, under, top], from = new Int8Array(n * 3); let prev = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const free = i ? Math.hypot(X[i] - X[i - 1], Z[i] - Z[i - 1]) * GRADE : 0, now = [Infinity, Infinity, Infinity];
      for (let a = 0; a < 3; a++) {
        const y = at[a][i]; if (y === null) continue; const own = a === 0 && top[i] !== null ? BENEATH : 0; if (!i) { now[a] = own; continue; }
        for (let b = 0; b < 3; b++) { const q = at[b][i - 1]; if (q === null) continue; const c = prev[b] + Math.max(0, Math.abs(y - q) - free) + own; if (c < now[a]) { now[a] = c; from[i * 3 + a] = b; } }
      }
      prev = now;
    }
    const Y = new Float64Array(n); let a = prev.indexOf(Math.min(...prev)); for (let i = n - 1; i >= 0; i--) { Y[i] = at[a][i]!; a = from[i * 3 + a]; } return Y;
  }
}

/** For the lines' vertex shader: the point brought toward the eye by a few thousandths of its distance, so that the ground, which is drawn coarser
 *  further off, does not swallow the line; never by more than keeps it behind a building it is behind. It does not move on the screen. */
export const NEARER = 'vec4 nearer(vec4 p){ float d=max(length(p.xyz),1e-3); p.xyz*=1.-clamp(d*.004,min(.3,d*.2),12.)/d; return p; }';
