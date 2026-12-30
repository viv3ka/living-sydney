import { defineAdapter, cityTime } from '../../core/adapter.ts';
import { setting } from '../../../../shared/city.ts';

/**
 * How much the grass grew last month, from AussieGRASS: the Queensland Government's daily model of pasture across Australia on a
 * 0.05° grid. It publishes a text file for each council area and bioregion, a row a month from January 1890 (the regions a city
 * reads are its `pasture` in shared/cities/<id>.json), and reruns the past month at about its tenth day.
 *
 * Months are ranked from 1957, as AussieGRASS ranks its own maps: before then too few stations recorded temperature (its
 * Metadata v1.6, section 1.6). The figures are a model's, and one region's mean, so nothing here describes a single park.
 *
 * Only the website's files are read. The daily grids on its FTP server are offered "on application" (registry, `aussiegrass`).
 */
const FILES = 'https://data.longpaddock.qld.gov.au/TimeSeriesGraphs';
export const SINCE = 1957;
/** Fewer years than this are too few to rank a month among. */
const ENOUGH = 30;

export interface Month { year: number; month: number; growth: number; standing: number; cover: number }
export interface Ranked {
  year: number; month: number;
  /** Grass grown in the month and grass standing at its end, kg of dry matter a hectare; ground covered, %. */
  growthKgHa: number; standingKgHa: number; coverPct: number;
  /** The middle of the same month's growth from `since` to the year before. */
  usualKgHa: number;
  /** Place among the same month of every year from `since`, this one included: 1 is the least grown, and the most. */
  fromLeast: number; fromMost: number; years: number; since: number;
}

/** The file's whole months, oldest first. Columns are found by name; a line that is not a whole month is left out. */
export function months(text: string): Month[] {
  const lines = text.split(/\r?\n/), head = (lines[0] ?? '').trim().split(/\s+/), col = (n: string) => { const i = head.indexOf(n); if (i < 0) throw new Error(`AussieGRASS: no ${n} column`); return i; };
  const Y = col('Year'), M = col('Mth'), D = col('Day'), G = col('Growth'), S = col('TSDM'), C = col('TotCover'), out: Month[] = [];
  for (const l of lines.slice(1)) {
    const v = l.trim().split(/\s+/).map(Number); if (v.length !== head.length || ![Y, M, D, G, S, C].every((i) => Number.isFinite(v[i]))) continue;
    if (v[D] !== new Date(Date.UTC(v[Y], v[M], 0)).getUTCDate() || v[G] < 0 || v[S] < 0) continue;
    out.push({ year: v[Y], month: v[M], growth: v[G], standing: v[S], cover: v[C] });
  }
  return out.sort((a, b) => a.year - b.year || a.month - b.month);
}

/** The newest month set against the same month of earlier years; null with too few years to rank it among. */
export function rank(all: Month[], since = SINCE): Ranked | null {
  const m = all.at(-1); if (!m) return null;
  const past = all.filter((x) => x.month === m.month && x.year >= since && x.year < m.year).map((x) => x.growth).sort((a, b) => a - b), n = past.length;
  if (n < ENOUGH) return null;
  const R = Math.round;
  return {
    year: m.year, month: m.month, growthKgHa: R(m.growth), standingKgHa: R(m.standing), coverPct: R(m.cover),
    usualKgHa: R(n % 2 ? past[(n - 1) / 2] : (past[n / 2 - 1] + past[n / 2]) / 2),
    fromLeast: past.filter((x) => x < m.growth).length + 1, fromMost: past.filter((x) => x > m.growth).length + 1, years: n + 1, since,
  };
}

export default defineAdapter({
  id: 'aussiegrass',
  intervalMs: 24 * 3600e3, // a new month once a month
  async poll(ctx) {
    const regions: Record<string, unknown>[] = [], failed: string[] = []; let t = 0;
    for (const { file, ...place } of setting('pasture')) {
      try {
        const r = rank(months(await ctx.text(`${FILES}/${file}.txt`, { timeoutMs: 60000 }))); if (!r) throw new Error('too few years');
        regions.push({ ...place, ...r });
        t = Math.max(t, cityTime(`${new Date(Date.UTC(r.year, r.month, 0)).toISOString().slice(0, 10)} 23:59`)!);
      } catch (e) { failed.push(`${place.name}: ${(e as Error).message}`); }
    }
    if (!regions.length) throw new Error(`AussieGRASS: ${failed.join('; ') || 'no regions are listed for this city'}`);
    ctx.note?.(failed.length ? `Not read: ${failed.join('; ')}` : undefined);
    ctx.env('pasture', { regions, source: 'AussieGRASS, State of Queensland, CC BY 4.0' }, t, 'estimated');
  },
}, 'AU');
