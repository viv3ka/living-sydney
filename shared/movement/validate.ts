/** Checks a file of people on foot and on wheels against its shape (shapes.ts) and the plan's rules: an hour nobody counted is
 *  null, never zero; a share is between 0 and 1 and a day's shares sum to one; every index points at something; nothing
 *  non-commercial or no-derivatives. Each check returns what is wrong, one line each, empty when the file keeps the contract.
 *  From the shell: npx tsx tools/movement/validate.ts <file>… */
import { checkParameters } from './parameters.ts';
import { OCCUPANCY, SCOOTER_BASES } from './shapes.ts';
import { KEY_LIMIT } from './ptile.ts';
import type { Box } from '../city.ts';

export type Kind = 'counts' | 'stations' | 'movement' | 'reading' | 'parameters';
export const KINDS: Kind[] = ['counts', 'stations', 'movement', 'reading', 'parameters'];
/** The kind of a file from its name: counts.json, stations.json, movement.json, parameters.json, or any of them with a suffix
 *  (counts.valid.json); a reading has no file of its own, so reading*.json. */
export const kindOf = (path: string): Kind | null => (path.split('/').pop()!.match(/^(counts|stations|movement|reading|parameters)\b/)?.[1] as Kind) ?? null;

const ROWS = ['commute', 'utility', 'recreation'];
const CLOSED = /\b(NC|ND)\b|non-?commercial|no-?derivatives|all rights reserved/i;

/** A small checker that keeps the path of what it looks at. */
class Check {
  out: string[] = [];
  bad(at: string, what: string) { this.out.push(`${at}: ${what}`); return false; }
  obj(at: string, x: unknown): x is Record<string, unknown> { return (!!x && typeof x === 'object' && !Array.isArray(x)) || this.bad(at, 'not an object'); }
  arr(at: string, x: unknown, n?: number): x is unknown[] { return Array.isArray(x) ? (n === undefined || x.length === n || this.bad(at, `${x.length} items, not ${n}`)) : this.bad(at, 'not a list'); }
  str(at: string, x: unknown): x is string { return (typeof x === 'string' && x.trim() !== '') || this.bad(at, 'not a word'); }
  num(at: string, x: unknown, lo = -Infinity, hi = Infinity): x is number { return typeof x === 'number' && Number.isFinite(x) ? (x >= lo && x <= hi) || this.bad(at, `${x} is not ${hi === Infinity ? `${lo} or more` : lo === -Infinity ? `${hi} or less` : `${lo} to ${hi}`}`) : this.bad(at, 'not a number'); }
  int(at: string, x: unknown, lo = 0, hi = Infinity): x is number { return this.num(at, x, lo, hi) && (Number.isInteger(x) || this.bad(at, `${x} is not a whole number`)); }
  bool(at: string, x: unknown): x is boolean { return typeof x === 'boolean' || this.bad(at, 'not true or false'); }
  oneOf(at: string, x: unknown, of: readonly unknown[]) { return of.includes(x) || this.bad(at, `${JSON.stringify(x)} is not one of ${of.join(', ')}`); }
  licence(at: string, x: unknown) { if (this.str(at, x) && CLOSED.test(x)) this.bad(at, `"${x}" is not open enough for the geowiki: no NC, ND or all rights reserved`); }
  /** 24 hours of numbers from lo to hi, or null where `nulls` allows */
  hours(at: string, x: unknown, lo: number, hi: number, nulls: boolean): x is (number | null)[] {
    if (!this.arr(at, x, 24)) return false;
    x.forEach((v, i) => { if (v === null) { if (!nulls) this.bad(`${at}[${i}]`, 'null'); } else this.num(`${at}[${i}]`, v, lo, hi); });
    return true;
  }
  sumsToOne(at: string, x: unknown, tol: number) { if (Array.isArray(x) && x.every((v) => typeof v === 'number')) { const s = (x as number[]).reduce((a, b) => a + b, 0); if (Math.abs(s - 1) > tol) this.bad(at, `sums to ${+s.toFixed(4)}, not one`); } }
  unique(at: string, ids: unknown[]) { const seen = new Set(); for (const id of ids) { if (seen.has(id)) this.bad(at, `${id} twice`); seen.add(id); } }
  /** an index into a list of n */
  index(at: string, x: unknown, n: number) { return typeof x === 'number' && Number.isInteger(x) && (x < 0 || x >= n) ? this.bad(at, `${x} points at nothing: the list has ${n}`) : this.int(at, x, 0, n - 1); }
}

const DAYS = ['weekday', 'saturday', 'sunday'] as const;
const WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'] as const;
/** Half the step a mean is written to: two decimals below ten, one above (tools/movement/_counts.py, r1). */
const halfStep = (x: number) => (x < 10 ? 0.005 : 0.05);

export function validateCounts(x: unknown, bounds?: Box): string[] {
  const c = new Check();
  if (!c.obj('counts', x)) return c.out;
  const srcs = c.arr('sources', x.sources) ? (x.sources as unknown[]) : [], sites = c.arr('sites', x.sites) ? (x.sites as unknown[]) : [];
  srcs.forEach((s, i) => {
    const at = `sources[${i}]`; if (!c.obj(at, s)) return;
    c.str(at + '.id', s.id); c.str(at + '.name', s.name); c.str(at + '.method', s.method); c.licence(at + '.licence', s.licence);
    if (s.asof !== undefined && c.str(at + '.asof', s.asof) && !/^\d{4}(-\d\d)?$/.test(s.asof)) c.bad(at + '.asof', `${s.asof} is not a month YYYY-MM or a year`);
    if (s.note !== undefined) c.str(at + '.note', s.note);
    if (s.spread !== undefined && c.obj(at + '.spread', s.spread)) {
      for (const [m, sp] of Object.entries(s.spread)) {
        const w = `${at}.spread.${m}`;
        if (!c.oneOf(w, m, ['walk', 'ride']) || !c.obj(w, sp)) continue;
        const sd = c.arr(w + '.sd', sp.sd, 7) ? (sp.sd as unknown[]) : null, wk = c.arr(w + '.weeks', sp.weeks, 7) ? (sp.weeks as unknown[]) : null;
        const mean = c.arr(w + '.mean', sp.mean, 7) ? (sp.mean as unknown[]) : null;
        for (let d = 0; d < 7; d++) {
          const okS = !!sd && c.hours(`${w}.sd[${d}]`, sd[d], 0, Infinity, true), okM = !!mean && c.hours(`${w}.mean[${d}]`, mean[d], 0, Infinity, true);
          const okW = !!wk && c.arr(`${w}.weeks[${d}]`, wk[d], 24) && (wk[d] as unknown[]).every((n, h) => c.int(`${w}.weeks[${d}][${h}]`, n));
          if (okS && okW) (sd![d] as (number | null)[]).forEach((v, h) => {
            const n = (wk![d] as number[])[h];
            if (v === null && n >= 2) c.bad(`${w}.sd[${d}][${h}]`, `null though ${n} weeks lie behind it`);
            if (v !== null && n < 2) c.bad(`${w}.sd[${d}][${h}]`, `a spread from ${n} week${n === 1 ? '' : 's'}`);
          });
          if (okM && okW) (mean![d] as (number | null)[]).forEach((v, h) => {
            const n = (wk![d] as number[])[h];
            if ((v === null) !== (n === 0)) c.bad(`${w}.mean[${d}][${h}]`, v === null ? `null though ${n} weeks lie behind it` : 'a mean from no week');
          });
        }
        if (sp.period !== undefined && c.arr(w + '.period', sp.period, 2)) { const [a, b] = sp.period as unknown[]; if (!/^\d{4}-\d\d-\d\d$/.test(String(a)) || !/^\d{4}-\d\d-\d\d$/.test(String(b)) || String(a) > String(b)) c.bad(w + '.period', `${JSON.stringify(sp.period)} is not two days YYYY-MM-DD in order`); }
      }
    }
  });
  c.unique('sources', srcs.map((s) => (s as { id?: string })?.id));
  sites.forEach((s, i) => {
    const at = `sites[${i}]`; if (!c.obj(at, s)) return;
    if (c.index(at + '.src', s.src, srcs.length) && c.str(at + '.id', s.id)) { const sid = (srcs[s.src as number] as { id?: string })?.id; if (sid && !(s.id as string).startsWith(sid + ':')) c.bad(at + '.id', `${s.id} does not begin with its source's id, ${sid}:`); }
    c.oneOf(at + '.mode', s.mode, ['walk', 'ride']); c.str(at + '.name', s.name);
    if (c.num(at + '.lat', s.lat, -90, 90) && c.num(at + '.lon', s.lon, -180, 180) && bounds) { const { lat, lon } = s as { lat: number; lon: number }; if (lat < bounds.south || lat > bounds.north || lon < bounds.west || lon > bounds.east) c.bad(at, `${lat}, ${lon} is outside the city's bounds`); }
    if (c.arr(at + '.period', s.period, 2)) { const [a, b] = s.period as unknown[]; if (!/^\d{4}-\d\d$/.test(String(a)) || !/^\d{4}-\d\d$/.test(String(b)) || String(a) > String(b)) c.bad(at + '.period', `${JSON.stringify(s.period)} is not two months YYYY-MM in order`); }
    const days = c.arr(at + '.days', s.days, 3) ? (s.days as unknown[]) : [];
    DAYS.forEach((d, k) => {
      if (!c.hours(`${at}.${d}`, s[d], 0, Infinity, true)) return;
      const h = s[d] as (number | null)[], n = days[k];
      if (c.int(`${at}.days[${k}]`, n)) { if (n === 0 && h.some((v) => v !== null)) c.bad(`${at}.${d}`, 'counts where days says no day was counted'); if ((n as number) > 0 && h.every((v) => v === null)) c.bad(`${at}.${d}`, `every hour null though days says ${n} were counted`); }
    });
    if (s.dirs !== null && c.arr(at + '.dirs', s.dirs, 2)) { const [a, b] = s.dirs as unknown[]; if (c.str(at + '.dirs[0]', a) && c.str(at + '.dirs[1]', b) && a === b) c.bad(at + '.dirs', 'the same direction twice'); }
    if (c.hours(at + '.forward', s.forward, 0, 1, true) && s.dirs === null && (s.forward as unknown[]).some((v) => v !== null)) c.bad(at + '.forward', 'shares where dirs says the site does not count by direction');
    // beside the hours: a weekend day the source does not name, daily means, the scooters within riding, and words
    const counted = (h: unknown) => Array.isArray(h) && h.some((v) => v !== null);
    let total = days.reduce((a: number, n) => a + (typeof n === 'number' && n > 0 ? n : 0), 0);
    if (s.weekend !== undefined || s.weekendDays !== undefined) {
      if (c.hours(at + '.weekend', s.weekend, 0, Infinity, true) && c.int(at + '.weekendDays', s.weekendDays)) {
        const n = s.weekendDays as number; total += n;
        if (n === 0 && counted(s.weekend)) c.bad(at + '.weekend', 'counts where weekendDays says no day was counted');
        if (n > 0 && !counted(s.weekend)) c.bad(at + '.weekend', `every hour null though weekendDays says ${n} were counted`);
        if (n > 0 && (days[1] || days[2] || counted(s.saturday) || counted(s.sunday))) c.bad(at + '.weekend', 'beside saturday or sunday: a site has the one or the other');
      }
    }
    if (s.daily !== undefined && c.obj(at + '.daily', s.daily)) {
      const d = s.daily, dd = c.arr(at + '.daily.days', d.days, 3) ? (d.days as unknown[]) : [];
      DAYS.forEach((k, j) => {
        const v = d[k], n = dd[j];
        if (v !== null) c.num(`${at}.daily.${k}`, v, 0);
        if (c.int(`${at}.daily.days[${j}]`, n)) {
          total += n as number;
          if (n === 0 && v !== null && v !== undefined) c.bad(`${at}.daily.${k}`, 'a mean where days says no day was counted');
          if ((n as number) > 0 && v === null) c.bad(`${at}.daily.${k}`, `null though days says ${n} were counted`);
        }
      });
      if (d.forward !== undefined && c.arr(at + '.daily.forward', d.forward, 3)) {
        if (s.dirs === null) c.bad(at + '.daily.forward', 'shares where dirs says the site does not count by direction');
        (d.forward as unknown[]).forEach((f, j) => {
          const where = `${at}.daily.forward[${j}]`;
          if (f !== null) c.num(where, f, 0, 1);
          if (f !== null && d[DAYS[j]] === null) c.bad(where, `a share on ${DAYS[j]}s, which have no mean`);
        });
      }
    }
    if (total === 0) c.bad(at, 'counted on no day: no hours, no weekend and no daily means');
    if (s.scooters !== undefined && c.obj(at + '.scooters', s.scooters)) {
      if (s.mode !== 'ride') c.bad(at + '.scooters', 'on a site that is not riding');
      const sc = s.scooters;
      DAYS.forEach((k) => {
        if (!c.hours(`${at}.scooters.${k}`, sc[k], 0, Infinity, true)) return;
        const r = Array.isArray(s[k]) ? (s[k] as unknown[]) : [];
        (sc[k] as (number | null)[]).forEach((v, h) => {
          const all = r[h], where = `${at}.scooters.${k}[${h}]`;
          if (v !== null && typeof all !== 'number') c.bad(where, 'scooters in an hour the riding means do not count');
          else if (v === null && typeof all === 'number') c.bad(where, 'null in an hour the riding means count');
          // the two are rounded apart: a hundredth of slack
          else if (v !== null && typeof all === 'number' && v > all + 0.01) c.bad(where, `${v} scooters among ${all} riders`);
        });
      });
    }
    if (s.byWeekday !== undefined && c.obj(at + '.byWeekday', s.byWeekday)) {
      const b = s.byWeekday, bd = c.arr(at + '.byWeekday.days', b.days, 5) ? (b.days as unknown[]) : [];
      let whole = bd.length === 5;
      WEEKDAYS.forEach((k, j) => {
        if (!c.hours(`${at}.byWeekday.${k}`, b[k], 0, Infinity, true)) { whole = false; return; }
        const h = b[k] as (number | null)[], n = bd[j];
        if (!c.int(`${at}.byWeekday.days[${j}]`, n)) { whole = false; return; }
        if (n === 0 && h.some((v) => v !== null)) c.bad(`${at}.byWeekday.${k}`, 'counts where days says no day was counted');
        if ((n as number) > 0 && h.every((v) => v === null)) c.bad(`${at}.byWeekday.${k}`, `every hour null though days says ${n} were counted`);
      });
      const wd = Array.isArray(s.weekday) ? (s.weekday as unknown[]) : [];
      if (whole && typeof days[0] === 'number') {
        const n = (bd as number[]).reduce((a, x) => a + x, 0);
        if (n !== days[0]) c.bad(at + '.byWeekday.days', `${n} days, not the ${days[0]} behind weekday`);
        else for (let h = 0; h < 24; h++) {
          const on = WEEKDAYS.map((k, j) => [(b[k] as (number | null)[])[h], bd[j] as number] as const).filter(([, m]) => m > 0), w = wd[h];
          if (w === null) { if (on.some(([v]) => v !== null)) c.bad(`${at}.byWeekday`, `a mean at ${h}:00, an hour weekday says nobody counted`); continue; }
          if (typeof w !== 'number' || on.some(([v]) => v === null)) continue;
          // averaged by their days, the five give back weekday to the rounding of each
          const avg = on.reduce((a, [v, m]) => a + (v as number) * m, 0) / n, tol = halfStep(w) + Math.max(...on.map(([v]) => halfStep(v as number))) + 1e-9;
          if (Math.abs(avg - w) > tol) c.bad(`${at}.byWeekday`, `at ${h}:00 the five average ${+avg.toFixed(3)} by their days, not weekday's ${w}`);
        }
      }
    }
    for (const k of ['on', 'purpose', 'note']) if (s[k] !== undefined) c.str(`${at}.${k}`, s[k]);
  });
  c.unique('sites', sites.map((s) => (s as { id?: string })?.id));
  // a feed's spread is for a mode it has sites of
  srcs.forEach((src, i) => {
    const sp = (src as { spread?: unknown })?.spread;
    if (!sp || typeof sp !== 'object') return;
    for (const m of Object.keys(sp)) if ((m === 'walk' || m === 'ride') && !sites.some((s) => (s as { src?: unknown; mode?: unknown })?.src === i && (s as { mode?: unknown }).mode === m)) c.bad(`sources[${i}].spread.${m}`, `a spread for ${m === 'walk' ? 'walking' : 'riding'}, though the source has no such site`);
  });
  return c.out;
}

/** What is worth a word in a good counts file but is not wrong: a site whose daily mean for a kind of day is far from the sum
 *  of its hours, where all 24 are counted. Empty when nothing is. */
export function countsWarnings(x: unknown): string[] {
  const out: string[] = [], sites = (x as { sites?: unknown })?.sites;
  if (!Array.isArray(sites)) return out;
  for (const s of sites as Record<string, any>[]) {
    const d = s?.daily; if (!d || !Array.isArray(s.days) || !Array.isArray(d.days)) continue;
    DAYS.forEach((k, j) => {
      const h = s[k], v = d[k];
      if (!(s.days[j] > 0) || !(d.days[j] > 0) || typeof v !== 'number' || !Array.isArray(h) || h.some((y) => typeof y !== 'number')) return;
      const sum = (h as number[]).reduce((a, b) => a + b, 0);
      if (Math.abs(sum - v) > Math.max(1, 0.1 * Math.max(sum, v))) out.push(`${s.id}: a daily mean of ${v} on ${k}s against ${+sum.toFixed(1)} from its hours`);
    });
  }
  return out;
}

export function validateStations(x: unknown, bounds?: Box): string[] {
  const c = new Check();
  if (!c.obj('stations', x)) return c.out;
  c.str('asof', x.asof);
  const srcs = c.arr('sources', x.sources) ? (x.sources as unknown[]) : [], st = c.arr('stations', x.stations) ? (x.stations as unknown[]) : [];
  srcs.forEach((s, i) => { const at = `sources[${i}]`; if (c.obj(at, s)) { c.str(at + '.id', s.id); c.str(at + '.name', s.name); c.licence(at + '.licence', s.licence); c.str(at + '.asof', s.asof); } });
  const profile = (at: string, p: unknown) => { if (!c.obj(at, p)) return; for (const d of DAYS) c.hours(`${at}.${d}`, p[d], 0, Infinity, true); c.index(at + '.src', p.src, srcs.length); c.oneOf(at + '.basis', p.basis, ['count', 'model', 'spread']); };
  // the fields beside the contract's (the amendments from wave 1), each checked where it is given: a place inside the city
  const place = (at: string, p: Record<string, unknown>) => { if (c.num(at + '.lat', p.lat, -90, 90) && c.num(at + '.lon', p.lon, -180, 180) && bounds) { const { lat, lon } = p as { lat: number; lon: number }; if (lat < bounds.south || lat > bounds.north || lon < bounds.west || lon > bounds.east) c.bad(at, `${lat}, ${lon} is outside the city's bounds`); } };
  // the large grounds, before the stations that point at them
  const grounds = x.venues !== undefined && c.arr('venues', x.venues) ? (x.venues as unknown[]) : [];
  grounds.forEach((v, i) => {
    const at = `venues[${i}]`; if (!c.obj(at, v)) return;
    if (c.str(at + '.id', v.id) && !/^Q\d+$/.test(v.id)) c.bad(at + '.id', `${v.id} is not a Wikidata id`);
    c.str(at + '.name', v.name); if (v.wikidataName !== undefined) c.str(at + '.wikidataName', v.wikidataName); c.str(at + '.kind', v.kind); place(at, v);
    // a capacity is Wikidata's or null, never a guess, and a null has no source
    if (v.capacity === null) { if (v.capacitySrc !== null) c.bad(at + '.capacitySrc', 'a source for a capacity that is null'); }
    else if (c.int(at + '.capacity', v.capacity, 1)) c.index(at + '.capacitySrc', v.capacitySrc, srcs.length);
    if (v.osm !== null && c.str(at + '.osm', v.osm) && !/^[nwr]\d+$/.test(v.osm)) c.bad(at + '.osm', `${v.osm} is not an OpenStreetMap node, way or relation`);
    c.index(at + '.src', v.src, srcs.length);
  });
  c.unique('venues', grounds.map((v) => (v as { id?: string })?.id));
  const groundIds = new Set(grounds.map((v) => (v as { id?: string })?.id));
  const SHAPE = /^(model|sample \d{4}-\d\d-\d\d|nearest \S.*)$/;
  const beside = (at: string, s: Record<string, unknown>) => {
    if (s.entrances !== undefined && c.arr(at + '.entrances', s.entrances)) (s.entrances as unknown[]).forEach((e, j) => {
      const ea = `${at}.entrances[${j}]`; if (!c.obj(ea, e)) return; place(ea, e); c.str(ea + '.src', e.src);
      if (typeof e.name !== 'string') c.bad(ea + '.name', 'not text');   // an entrance may have no name
    });
    if (s.lines !== undefined && c.arr(at + '.lines', s.lines)) (s.lines as unknown[]).forEach((l, j) => c.str(`${at}.lines[${j}]`, l));
    if (s.streetShare !== undefined && s.streetShare !== null) c.num(at + '.streetShare', s.streetShare, 0, 1);
    if (s.shape !== undefined && c.obj(at + '.shape', s.shape)) for (const [p, d] of Object.entries(s.shape)) {
      const sa = `${at}.shape.${p}`; if (!c.oneOf(sa, p, ['alight', 'board']) || !c.obj(sa, d)) continue;
      if (p === 'board' && s.board === undefined) c.bad(sa, 'for a profile the station does not have');
      for (const k of DAYS) if (c.str(`${sa}.${k}`, d[k]) && !SHAPE.test(d[k] as string)) c.bad(`${sa}.${k}`, `"${d[k]}" is not model, sample YYYY-MM-DD or nearest <station>`);
    }
    if (s.venues !== undefined && c.arr(at + '.venues', s.venues)) {
      let last = -Infinity;
      (s.venues as unknown[]).forEach((v, j) => {
        const va = `${at}.venues[${j}]`; if (!c.obj(va, v)) return;
        if (c.str(va + '.id', v.id) && !groundIds.has(v.id)) c.bad(va + '.id', `${v.id} is not among the file's venues`);
        if (c.num(va + '.m', v.m, 0)) { if ((v.m as number) < last) c.bad(va + '.m', 'nearer than the one before: the grounds go nearest first'); last = v.m as number; }
      });
      c.unique(at + '.venues', (s.venues as unknown[]).map((v) => (v as { id?: string })?.id));
    }
  };
  st.forEach((s, i) => {
    const at = `stations[${i}]`; if (!c.obj(at, s)) return;
    c.str(at + '.id', s.id); c.oneOf(at + '.kind', s.kind, ['station', 'stop', 'wharf']); c.str(at + '.name', s.name);
    if (c.arr(at + '.modes', s.modes)) { if (!(s.modes as unknown[]).length) c.bad(at + '.modes', 'empty'); (s.modes as unknown[]).forEach((m, j) => c.str(`${at}.modes[${j}]`, m)); }
    if (c.arr(at + '.feeds', s.feeds)) (s.feeds as unknown[]).forEach((f, j) => { const fa = `${at}.feeds[${j}]`; if (c.obj(fa, f)) { c.str(fa + '.adapter', f.adapter); if (c.arr(fa + '.ids', f.ids)) (f.ids as unknown[]).forEach((v, k) => c.str(`${fa}.ids[${k}]`, v)); if (c.arr(fa + '.names', f.names)) (f.names as unknown[]).forEach((v, k) => c.str(`${fa}.names[${k}]`, v)); } });
    if (c.num(at + '.lat', s.lat, -90, 90) && c.num(at + '.lon', s.lon, -180, 180) && bounds) { const { lat, lon } = s as { lat: number; lon: number }; if (lat < bounds.south || lat > bounds.north || lon < bounds.west || lon > bounds.east) c.bad(at, `${lat}, ${lon} is outside the city's bounds`); }
    if (c.arr(at + '.nodes', s.nodes)) (s.nodes as unknown[]).forEach((n, j) => c.int(`${at}.nodes[${j}]`, n, 0, KEY_LIMIT - 1));
    profile(at + '.alight', s.alight); profile(at + '.perService', s.perService); if (s.board !== undefined) profile(at + '.board', s.board);
    beside(at, s);
  });
  c.unique('stations', st.map((s) => (s as { id?: string })?.id));
  if (x.fullness !== undefined && c.obj('fullness', x.fullness)) {
    const f = x.fullness, n = OCCUPANCY.length;
    if (JSON.stringify(f.categories) !== JSON.stringify(OCCUPANCY)) c.bad('fullness.categories', `not the feeds' ${n} categories in their order`);
    if (c.obj('fullness.people', f.people)) for (const [kind, p] of Object.entries(f.people)) {
      const at = `fullness.people.${kind}`; if (!c.obj(at, p)) continue; c.index(at + '.src', p.src, srcs.length);
      if (c.arr(at + '.range', p.range, n)) (p.range as unknown[]).forEach((r, j) => { if (r !== null && c.arr(`${at}.range[${j}]`, r, 2)) { const [lo, hi] = r as unknown[]; if (lo !== null) c.int(`${at}.range[${j}][0]`, lo); if (hi !== null) c.int(`${at}.range[${j}][1]`, hi); if (typeof lo === 'number' && typeof hi === 'number' && lo > hi) c.bad(`${at}.range[${j}]`, 'fewest above most'); } });
    }
    if (c.arr('fullness.lines', f.lines)) (f.lines as unknown[]).forEach((l, i) => {
      const at = `fullness.lines[${i}]`; if (!c.obj(at, l)) return; c.str(at + '.line', l.line); c.str(at + '.mode', l.mode); c.int(at + '.reports', l.reports); c.index(at + '.src', l.src, srcs.length);
      for (const d of DAYS) if (c.arr(`${at}.${d}`, l[d], 24)) (l[d] as unknown[]).forEach((h, k) => { if (h !== null && c.arr(`${at}.${d}[${k}]`, h, n)) { (h as unknown[]).forEach((v, j) => c.num(`${at}.${d}[${k}][${j}]`, v, 0, 1)); c.sumsToOne(`${at}.${d}[${k}]`, h, 0.01); } });
      // the arrivals each cell rests on (the amendments from wave 1): a whole number where the cell has shares, null where it is
      // null, and all of them adding to the line's reports
      if (l.arrivals !== undefined && c.obj(at + '.arrivals', l.arrivals)) {
        const a = l.arrivals; let sum = 0, whole = true;
        for (const d of DAYS) {
          if (!c.arr(`${at}.arrivals.${d}`, a[d], 24)) { whole = false; continue; }
          const cells = Array.isArray(l[d]) ? (l[d] as unknown[]) : [];
          (a[d] as unknown[]).forEach((v, k) => {
            const where = `${at}.arrivals.${d}[${k}]`;
            if (v === null) { if (cells[k] != null) c.bad(where, 'null where the cell has shares'); }
            else if (c.int(where, v, 1)) { sum += v as number; if (cells[k] === null) c.bad(where, 'arrivals where the cell is null'); }
            else whole = false;
          });
        }
        if (whole && typeof l.reports === 'number' && sum !== l.reports) c.bad(at + '.arrivals', `add to ${sum}, not the ${l.reports} reports`);
      }
    });
  }
  return c.out;
}

export function validateMovement(x: unknown): string[] {
  const c = new Check();
  if (!c.obj('movement', x)) return c.out;
  c.str('asof', x.asof);
  if (c.obj('volume', x.volume) && x.volume.per !== 14) c.bad('volume.per', `${x.volume.per}, not 14: the p tile's volume byte is 2^(v/14) − 1`);
  const srcs = c.arr('sources', x.sources) ? (x.sources as unknown[]) : [], cls = c.arr('classes', x.classes) ? (x.classes as unknown[]) : [];
  if (srcs[0] !== null) c.bad('sources[0]', 'not null: source 0 means none');
  if (srcs.length > 64) c.bad('sources', `${srcs.length} sources; six bits hold 64`);
  srcs.slice(1).forEach((s, i) => {
    const at = `sources[${i + 1}]`; if (!c.obj(at, s)) return;
    c.str(at + '.id', s.id); c.str(at + '.kind', s.kind); c.str(at + '.name', s.name); if (s.licence !== undefined) c.licence(at + '.licence', s.licence);
    // a source's own test apart (decision 5 of 8 December 2026): whole numbers of sites, the median a ratio or null
    if (s.fit !== undefined && c.obj(at + '.fit', s.fit)) {
      const f = s.fit, fa = at + '.fit';
      if (c.int(fa + '.sites', f.sites) && c.int(fa + '.withinThree', f.withinThree, 0, f.sites as number)) c.int(fa + '.withinTwo', f.withinTwo, 0, f.withinThree as number);
      if (f.median !== null) c.num(fa + '.median', f.median, 0);
      c.str(fa + '.how', f.how);
    }
  });
  if (cls[0] !== null) c.bad('classes[0]', 'not null: class 0 means none');
  if (cls.length > 256) c.bad('classes', `${cls.length} classes; a byte holds 256`);
  cls.slice(1).forEach((k, i) => {
    const at = `classes[${i + 1}]`; if (!c.obj(at, k)) return;
    c.str(at + '.key', k.key); c.oneOf(at + '.mode', k.mode, ['walk', 'ride']);
    for (const d of DAYS) if (c.hours(`${at}.${d}`, k[d], 0, 1, false)) c.sumsToOne(`${at}.${d}`, k[d], 0.005);
    if (c.obj(at + '.level', k.level)) { c.num(at + '.level.saturday', k.level.saturday, 0); c.num(at + '.level.sunday', k.level.sunday, 0); }
    c.hours(at + '.tidal', k.tidal, -1, 1, false); c.num(at + '.daylight', k.daylight, 0, 1); c.oneOf(at + '.weather', k.weather, ROWS);
    if (k.scooter !== undefined) { if (k.mode !== 'ride') c.bad(at + '.scooter', 'a share on scooters belongs to a riding class only'); else c.num(at + '.scooter', k.scooter, 0, 1); }
    // her answers 4 and 5: a scooter share says how it is known; children are a walking class's, a share at each hour
    if (k.scooterBasis !== undefined) { if (k.scooter === undefined) c.bad(at + '.scooterBasis', 'a basis with no scooter share'); else c.oneOf(at + '.scooterBasis', k.scooterBasis, SCOOTER_BASES); }
    else if (k.scooter !== undefined && k.mode === 'ride') c.bad(at + '.scooter', 'no scooterBasis: the panel must say whether the share is counted, estimated or a guess');
    if (k.children !== undefined) { if (k.mode !== 'walk') c.bad(at + '.children', 'children belong to a walking class only'); else c.hours(at + '.children', k.children, 0, 1, false); }
  });
  c.unique('classes', cls.slice(1).map((k) => (k as { key?: string })?.key));
  if (c.obj('fit', x.fit)) for (const m of ['walk', 'ride']) {
    const f = x.fit[m], at = `fit.${m}`; if (!c.obj(at, f) || !Object.keys(f).length) continue;
    if (c.int(at + '.sites', f.sites) && c.int(at + '.withinThree', f.withinThree, 0, f.sites as number)) c.int(at + '.withinTwo', f.withinTwo, 0, f.withinThree as number);
    if (c.arr(at + '.bands', f.bands)) (f.bands as unknown[]).forEach((b, i) => { const ba = `${at}.bands[${i}]`; if (c.obj(ba, b) && c.num(ba + '.under', b.under, 0) && c.int(ba + '.sites', b.sites)) c.int(ba + '.withinTwo', b.withinTwo, 0, b.sites as number); });
    // `how` is the sentence a visitor reads, absent where there is none; `terms` the record's terms (the round on the words)
    if (f.how !== undefined) c.str(at + '.how', f.how);
    if (f.terms !== undefined) c.str(at + '.terms', f.terms);
  }
  return c.out;
}

const bytes = (s: string) => { try { return Uint8Array.from(atob(s), (ch) => ch.charCodeAt(0)); } catch { return null; } };

export function validateReading(x: unknown): string[] {
  const c = new Check();
  if (!c.obj('movement', x)) return c.out;
  c.num('t', x.t, 0); c.oneOf('day', x.day, ['weekday', 'saturday', 'sunday', 'holiday']); c.bool('school', x.school);
  if (x.until !== undefined) c.num('until', x.until, typeof x.t === 'number' ? x.t : 0);
  if (c.arr('sun', x.sun, 2) && c.num('sun[0]', (x.sun as unknown[])[0], 0, 24) && c.num('sun[1]', (x.sun as unknown[])[1], 0, 24) && (x.sun as number[])[0] >= (x.sun as number[])[1]) c.bad('sun', 'sunrise after sunset');
  for (const m of ['walk', 'ride']) if (c.obj(m, x[m])) for (const [k, v] of Object.entries(x[m] as object)) { if (k === 'why') c.str(`${m}.why`, v); else if (c.oneOf(`${m}.${k}`, k, ROWS)) c.num(`${m}.${k}`, v, 0); }
  if (c.obj('field', x.field)) for (const [m, f] of Object.entries(x.field)) {
    const at = `field.${m}`; if (!c.oneOf(at, m, ['walk', 'ride']) || !c.obj(at, f)) continue;
    c.num(at + '.x0', f.x0); c.num(at + '.z0', f.z0); c.num(at + '.cell', f.cell, 1);
    if (c.int(at + '.w', f.w, 1) && c.int(at + '.h', f.h, 1)) for (const k of ['ratio', 'trust', 'from']) {
      const b = typeof f[k] === 'string' ? bytes(f[k] as string) : null;
      if (!b) c.bad(`${at}.${k}`, 'not base64'); else if (b.length !== (f.w as number) * (f.h as number)) c.bad(`${at}.${k}`, `${b.length} bytes for ${f.w} × ${f.h} cells`); else if (k === 'from' && b.some((v) => v > 2)) c.bad(`${at}.from`, 'a byte other than 0 nothing, 1 counters, 2 vehicles');
    }
  }
  if (c.arr('pulses', x.pulses)) (x.pulses as unknown[]).forEach((p, i) => { const at = `pulses[${i}]`; if (!c.obj(at, p)) return; c.str(at + '.station', p.station); c.num(at + '.t', p.t, 0); c.num(at + '.n', p.n, 0); if (p.full !== undefined) c.num(at + '.full', p.full, 0); if (p.span !== undefined) c.num(at + '.span', p.span, 1, 7200); c.str(at + '.why', p.why); });
  return c.out;
}

/** Every problem with a file of the given kind; `bounds` (the city's, shared/cities/<id>.json) also places sites and stations. */
export function validate(kind: Kind, x: unknown, bounds?: Box): string[] {
  switch (kind) {
    case 'counts': return validateCounts(x, bounds);
    case 'stations': return validateStations(x, bounds);
    case 'movement': return validateMovement(x);
    case 'reading': return validateReading(x);
    case 'parameters': return checkParameters(x);
  }
}
