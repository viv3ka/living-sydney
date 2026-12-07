/** A line's usual fullness for each hour of each kind of day, and a vehicle's fullness against it (docs/ACTIVE_TRAVEL_PLAN.md,
 *  part 3, "Field from vehicles"). The usual is a running mean of the categories the feed reports, kept as the rules keep their
 *  baselines (intel/engine.ts: a step of 1 / (n + 1)), seeded from stations.json's `fullness` (workstream S).
 *
 *  - A seed weighs the arrivals behind its cell (`arrivals`, S's: one vehicle reaching one stop, summed over the days of that
 *    kind in the provider's week, so five weekdays or one Saturday or Sunday), else nothing: a cell with no count behind it
 *    is a mean the live reports must confirm. Each live report is one arrival too and adds one, with no floor under its
 *    step, so the usual is the mean of all of them: a morning of 60 standing-room reports moves 333's weekday 8 am, 3,184
 *    arrivals, by under 2% (the intel rules' 2% floor would have moved it by 70%, and made a full bus usual by 9 am). Route
 *    ids of one route number repeat S's figures; each id keeps its own cells, so their arrivals are never added together.
 *  - No vehicle is called fuller or emptier than usual where fewer than `MIN_ARRIVALS` arrivals lie behind the cell, seed
 *    and live reports together (11.6% of Sydney's filled cells rest on fewer in the table alone, most of them buses at
 *    weekends and in the small hours).
 *  - A line with no seed has no usual until its first live report is four weeks old.
 *  - A category becomes people only where the provider says what it means (`fullness.people`); a vehicle whose categories mean
 *    nothing in people (Sydney's trains and ferries, L1) is never given a fullness. Nothing here makes a count of people. */
import type { Fullness, LineFullness } from '../../../shared/movement/shapes.ts';
import type { DayKind } from './stations.ts';

export const MIN_ARRIVALS = 40;
export const YOUNG = 28 * 86400e3;

interface Cell { shares: number[]; n: number; seed: number; first?: number }

export interface Against {
  /** the vehicle's people against the line's usual people for the hour: the category's people (the middle of its range, or
   *  the least it means where it has no top) over the usual mix of them */
  ratio: number;
  /** the share of the line's vehicles usually in this category or a fuller one, at this hour */
  asFull: number;
  /** arrivals behind the usual */
  n: number;
}

export class FullnessBook {
  private cells = new Map<string, Cell>();
  private lines = new Map<string, LineFullness>();
  /** the categories each kind of vehicle reports, in order, and the people each means */
  readonly categories: readonly string[];
  private people: Fullness['people'];
  /** `kept` is what `kept()` gave a run before, read back from the history's kv: whatever in it is not a cell is left out. */
  constructor(file: Fullness | undefined, kept?: unknown) {
    this.categories = file?.categories ?? [];
    this.people = file?.people ?? {};
    for (const l of file?.lines ?? []) this.lines.set(l.line, l);
    const num = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v) && v >= 0;
    for (const e of Array.isArray(kept) ? kept : []) {
      const c = Array.isArray(e) && typeof e[0] === 'string' ? (e[1] as Partial<Cell> | null) : null;
      if (c && Array.isArray(c.shares) && c.shares.length === this.categories.length && c.shares.every(num) && num(c.n) && num(c.seed) && (c.first === undefined || num(c.first))) this.cells.set(e[0], c as Cell);
    }
  }
  /** The line's name in the table: the bus feed's route id, or the label (M1, L2) for Metro and light rail. */
  lineOf(route: string | undefined, label: string): string | undefined {
    if (route && this.lines.has(route)) return route; if (this.lines.has(label)) return label; return route || label || undefined;
  }
  private cell(line: string, day: DayKind, hour: number): Cell | undefined {
    const k = `${line}|${day}|${hour}`, c = this.cells.get(k); if (c) return c;
    const l = this.lines.get(line), s = l?.[day]?.[hour]; if (!s) return undefined;
    const seed = Math.max(0, Number(l!.arrivals?.[day]?.[hour] ?? 0)) || 0, made: Cell = { shares: [...s], n: seed, seed };
    this.cells.set(k, made); return made;
  }
  /** Take a live report into the line's usual. */
  observe(line: string, day: DayKind, hour: number, category: string, now: number) {
    const i = this.categories.indexOf(category); if (i < 0) return;
    let c = this.cell(line, day, hour);
    if (!c) { c = { shares: this.categories.map(() => 0), n: 0, seed: 0, first: now }; c.shares[i] = 1; c.n = 1; this.cells.set(`${line}|${day}|${hour}`, c); return; }
    c.first ??= now;
    const a = 1 / (c.n + 1); for (let j = 0; j < c.shares.length; j++) c.shares[j] += a * ((j === i ? 1 : 0) - c.shares[j]); c.n++;
  }
  /** The line's usual for the hour, where there is one to speak of: undefined for a line with no seed whose first report is
   *  younger than four weeks. */
  usual(line: string, day: DayKind, hour: number, now: number): Cell | undefined {
    const c = this.cell(line, day, hour); if (!c) return undefined;
    if (!c.seed && !this.lines.get(line)?.[day]?.[hour] && (c.first === undefined || now - c.first < YOUNG)) return undefined;
    return c;
  }
  /** What S's table itself has for a line's cell, before any live report: the share of its arrivals in `category`, the
   *  arrivals behind it, and the source it is from. */
  seeded(line: string, day: DayKind, hour: number, category: string): { share: number; arrivals: number; src: number } | undefined {
    const l = this.lines.get(line), s = l?.[day]?.[hour], i = this.categories.indexOf(category); if (!l || !s || i < 0) return undefined;
    return { share: s[i] ?? 0, arrivals: Math.max(0, Number(l.arrivals?.[day]?.[hour] ?? 0)) || 0, src: l.src };
  }
  /** What a category means in people for this kind of vehicle, as one number: the middle of its range, or its least where it
   *  has no top. Undefined where the provider gives it no meaning. */
  peopleOf(kind: string, category: string): number | undefined {
    const r = this.people[kind]?.range[this.categories.indexOf(category)]; if (!r || r[0] === null) return undefined;
    return r[1] === null ? r[0] : (r[0] + r[1]) / 2;
  }
  /** A vehicle's report against its line's usual, where both have meaning and the usual rests on MIN_ARRIVALS or more. */
  against(kind: string, line: string, day: DayKind, hour: number, category: string, now: number): Against | undefined {
    const c = this.usual(line, day, hour, now), p = this.peopleOf(kind, category); if (!c || p === undefined || c.n < MIN_ARRIVALS) return undefined;
    let mean = 0, w = 0;
    c.shares.forEach((s, j) => { const q = this.peopleOf(kind, this.categories[j]); if (q !== undefined && s > 0) { mean += s * q; w += s; } });
    if (!w || !mean) return undefined;
    const i = this.categories.indexOf(category), asFull = c.shares.slice(i).reduce((a, b) => a + b, 0) / w;
    return { ratio: p / (mean / w), asFull: Math.round(asFull * 100) / 100, n: c.n };
  }
  /** What to keep between runs: the cells live reports have touched. */
  kept(): [string, Cell][] { return [...this.cells].filter(([, c]) => c.n > c.seed); }
}
