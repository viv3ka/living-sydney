/**
 * What is usually about in a week of the year, from the city's bird calendar (shared/nature/calendar/<id>.json): eBird's
 * records of each bird in each week, 2006 to 2025. Records measure looking as much as birds, so everything here is a share: a
 * bird's part of all the records made that week, against its part of the whole year's.
 */
export interface Calendar { city: string; years: [number, number]; records: number; effort: number[]; species: { name: string; species: string; weeks: number[] }[] }
/** `times`: the bird's share of the week's records over its share of the year's. `curve`: that figure for every week. */
export interface Bird { name: string; species: string; times: number; curve: number[] }
export interface Week { season: Bird[]; common: Bird[]; away: Bird[] }

export const WEEKS = 52;
/** Records, over three weeks, below which a bird's rise is too thin to call. */
const ENOUGH = 60;
/** A bird is in season at this many times its share of the year, and away at this part of it. */
const HIGH = 1.5, LOW = 0.25;

/** Three weeks' sum centred on `w`, the year running round: one week of a scarce bird is a handful of outings. */
const three = (a: number[], w: number) => a[(w + WEEKS - 1) % WEEKS] + a[w] + a[(w + 1) % WEEKS];
const sum = (a: number[]) => a.reduce((s, x) => s + x, 0);

/** Week of the year at `t` in `timeZone`: 0 is 1 to 7 January, 51 runs to 31 December. */
export function weekAt(t: number, timeZone: string): number {
  const [y, m, d] = new Date(t).toLocaleDateString('en-CA', { timeZone }).split('-').map(Number);
  return Math.min(WEEKS - 1, Math.floor((Date.UTC(y, m - 1, d) - Date.UTC(y, 0, 1)) / (7 * 864e5)));
}
/** A week's first and last day, in words: "17–23 December", "29 October – 4 November". */
export function weekWords(week: number, year: number, locale: string): string {
  const a = new Date(Date.UTC(year, 0, 1 + week * 7)), b = week === WEEKS - 1 ? new Date(Date.UTC(year, 11, 31)) : new Date(a.getTime() + 6 * 864e5);
  const f = (d: Date) => d.toLocaleDateString(locale, { timeZone: 'UTC', day: 'numeric', month: 'long' });
  return a.getUTCMonth() === b.getUTCMonth() ? `${a.getUTCDate()}–${f(b)}` : `${f(a)} – ${f(b)}`;
}
/** Each bird's curve over the year; worked out once, as `usual` is asked for one week after another. */
export function curves(c: Calendar): (Bird & { n: number[]; total: number })[] {
  const all = sum(c.effort), effort = c.effort.map((_, w) => three(c.effort, w));
  return c.species.map((s) => {
    const total = sum(s.weeks), n = s.weeks.map((_, w) => three(s.weeks, w));
    return { name: s.name, species: s.species, times: 0, total, n, curve: n.map((x, w) => (effort[w] ? x / effort[w] / (total / all) : 0)) };
  });
}
export function usual(birds: ReturnType<typeof curves>, week: number): Week {
  const at = birds.map((b) => ({ ...b, times: b.curve[week] })), out = ({ name, species, times, curve }: Bird): Bird => ({ name, species, times, curve });
  return {
    season: at.filter((b) => b.times >= HIGH && b.n[week] >= ENOUGH).sort((a, b) => b.times - a.times).slice(0, 12).map(out),
    common: [...at].sort((a, b) => b.n[week] - a.n[week]).slice(0, 6).map(out),
    // the best known first, by the whole year's records
    away: at.filter((b) => b.times <= LOW).sort((a, b) => b.total - a.total).slice(0, 6).map(out),
  };
}
