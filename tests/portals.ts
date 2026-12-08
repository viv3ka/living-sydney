/**
 * Simulated portals for the three count adapters of Melbourne (workstream Q, the third review of 8 December): a world of
 * counters counting hour by hour, published as each portal publishes, and answering each adapter's own queries. A test
 * drives an adapter's `poll` through what a portal can do (away an hour to forty days, its hours filled in after or never, an
 * empty answer to any one request, a first look in part, an hour never filled, a restart from a store of any age) and checks
 * the rules of falling back and stepping up after every poll.
 *
 * The counters are the fixtures' own (their places and names) with the counts table's usual: each counts its usual for the
 * hour times the world's `health` for the hour (1 a sound hour, 0.05 a feed that has fallen) times a little noise, so that a
 * sound hour of the world is a sound hour by the rule. Nothing here is a fixture of what a portal sent.
 */
import { readFileSync } from 'node:fs';
import { tableUsual, countsTable } from '../server/src/adapters/roads/_quality.ts';

export const H = 3600e3, MIN = 60e3, DAY = 24 * H;
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));
const iso = (t: number) => new Date(t).toISOString();

/** A number in [0, 1) from a few integers, the same each time. */
export function rand(...xs: number[]): number {
  let h = 2166136261;
  for (const x of xs) { h ^= Math.floor(x) & 0xffffffff; h = Math.imul(h, 16777619); h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15; }
  return (h >>> 0) / 4294967296;
}
const hash = (s: string) => { let h = 0; for (const c of s) h = (Math.imul(h, 31) + c.charCodeAt(0)) | 0; return h; };

/** What the portal does. Times are instants; hours are the starts of hours. */
export interface Moves {
  /** the feed's health for the hour: 1 sound, 0.05 fallen */
  health?: (hour: number) => number;
  /** the portal publishes nothing from `from` until `to`; the hours it should have published then are published at `to`,
   *  or never (`lost`) */
  away?: { from: number; to: number; lost?: boolean }[];
  /** hours never published at all */
  never?: (hour: number) => boolean;
  /** the hours a count line or a pedestrian counter counts nobody in, and so sends no row for */
  nobody?: (id: string, hour: number) => boolean;
  /** a first look in part: the share of an hour's counters published first, the rest `partLag` later */
  part?: number; partLag?: number;
  /** the n-th request (counting every request the adapter makes, from 0) answers an empty list */
  empty?: (n: number, url: string) => boolean;
  /** spans in which every sum of the pedestrian table holds `share` of what the table holds (rows going from hours already
   *  seen whole, as an answer cut short does), its newest minutes as they are */
  cut?: { from: number; to: number; share: number }[];
  /** the pedestrian table's oldest minute at `now`, where it holds less than sixteen hours: the minutes before it are gone
   *  from it, as after the table empties each night and comes back holding only the minutes since about 1:10 am */
  oldest?: (now: number) => number;
}

/** The world's count for counter `id` in `hour`, from its usual. */
const counted = (usual: number | undefined, id: string, hour: number, m: Moves) =>
  Math.max(0, Math.round((usual ?? 3) * (m.health?.(hour) ?? 1) * (0.85 + 0.3 * rand(hash(id), hour / H))));

/** When the portal publishes counter `id`'s count for `hour`, given that it would publish it at `due`: never (Infinity). */
function published(id: string, hour: number, due: number, m: Moves): number {
  if (m.never?.(hour)) return Infinity;
  let t = due;
  if (m.part != null && rand(hash(id), hour / H, 7) >= m.part) t += m.partLag ?? 15 * MIN;
  for (const a of m.away ?? []) if (t >= a.from && t < a.to) return a.lost ? Infinity : a.to;
  return t;
}

/** Counts the requests, and answers the n-th empty where the moves say. */
function requests(m: Moves) {
  const asked: string[] = [];
  return { asked, empty: (u: string) => { const n = asked.length; asked.push(u); return m.empty?.(n, u) ?? false; } };
}

// ---- the count lines ------------------------------------------------------------------------------------------------------

export interface LinesWorld { ids: string[]; start: number; moves: Moves; json: (now: number) => (url: string) => Promise<any>; buffer: (now: number) => (url: string) => Promise<Buffer>; asked: string[];
  /** every row of `hour` the portal will have published by `at` (Infinity: all it ever will) */
  rows: (hour: number, at?: number) => any[]; due: (hour: number) => number }

/**
 * The City of Melbourne's count lines: `n` of the lines the archive places (count-lines-places.json), each with the counts
 * table's usual. A line sends a row for an hour it counted someone in, published about an hour and a quarter after the hour
 * ends. The API answers the newest hour, an hour's rows and the lines alive over a span; the archive, a month's rows as CSV
 * with each line's place, holds the hours published before the day began.
 */
export function linesWorld(start: number, moves: Moves, n = 40): LinesWorld {
  const places = fx('count-lines-places.json') as Record<string, [number, number, string]>, table = countsTable();
  const ids = Object.keys(places).filter((id) => table.has(`com-transport-activity-counts:${id}:walk`) || table.has(`com-transport-activity-counts:${id}:ride`)).slice(0, n);
  const due = (hour: number) => hour + H + 75 * MIN;
  const cache = new Map<number, { row: any; at: number }[]>();
  const all = (hour: number) => {
    let c = cache.get(hour); if (c) return c;
    c = [];
    for (const id of ids) {
      if (moves.nobody?.(id, hour)) continue;
      const uw = tableUsual(table.get(`com-transport-activity-counts:${id}:walk`), hour), ur = tableUsual(table.get(`com-transport-activity-counts:${id}:ride`), hour);
      const walk = uw != null ? counted(uw, id + 'w', hour, moves) : 0, ride = ur != null ? counted(ur, id + 'r', hour, moves) : 0;
      // a line sends no row for an hour it counted nobody in
      if (walk + ride === 0) continue;
      c.push({ row: { countlineid: id, countlinename: places[id][2], datetime: iso(hour), classcounts_pedestrian: walk, classcounts_cyclist: ride, classcounts_escooter: 0 }, at: published(id, hour, due(hour), moves) });
    }
    cache.set(hour, c);
    return c;
  };
  // (a row never published is in no answer, whenever asked)
  const rows = (hour: number, at = Infinity) => (hour < start ? [] : all(hour).filter((r) => r.at <= at && r.at < Infinity).map((r) => r.row));
  const req = requests(moves);
  const json = (now: number) => async (url: string) => {
    const u = decodeURIComponent(url), empty = req.empty(u);
    if (u.includes('order_by=datetime')) {
      const b = Date.parse(/datetime <= date'([^']+)'/.exec(u)![1]);
      if (empty) return { results: [] };
      for (let h = Math.floor(b / H) * H; h >= start; h -= H) if (h <= b && rows(h, now).length) return { results: [{ datetime: iso(h) }] };
      return { results: [] };
    }
    if (empty) return [];
    if (u.includes('group_by=countlineid')) {
      const a = Date.parse(/datetime >= date'([^']+)'/.exec(u)![1]), b = Date.parse(/datetime < date'([^']+)'/.exec(u)![1]), last = new Map<string, number>();
      for (let h = Math.max(start, Math.ceil(a / H) * H); h < b; h += H) for (const r of rows(h, now)) last.set(r.countlineid, h);
      return [...last].map(([countlineid, h]) => ({ countlineid, last: iso(h) }));
    }
    return rows(Date.parse(/datetime = date'([^']+)'/.exec(u)![1]), now);
  };
  // the archive: a month's rows published before the day began, with the line's place in each row
  const buffer = (now: number) => async (url: string) => {
    const m = /(\d{4})-(\d{2})\.csv\.gz$/.exec(url)!, a = Date.UTC(+m[1], +m[2] - 1, 1), b = Date.UTC(+m[1], +m[2], 1), until = Math.floor(now / DAY) * DAY;
    const out = ['CountLineId,datetime,CountLineName,geometry,pedestrian,cyclist,escooter'];
    for (let h = Math.max(start, a - 11 * H); h < Math.min(b, until); h += H) {
      for (const r of rows(h, until)) {
        const [lat, lon] = places[r.countlineid];
        const g = `{{"type":"GeometryCollection","geometries":[{"type":"LineString","coordinates":[[${lon},${lat}],[${lon},${lat}]]}]}}`.replace(/"/g, '""');
        out.push(`${r.countlineid},${r.datetime},${r.countlinename},"${g}",${r.classcounts_pedestrian},${r.classcounts_cyclist},0`);
      }
    }
    return Buffer.from(out.join('\n') + '\n');
  };
  return { ids, start, moves, json, buffer, asked: req.asked, rows, due };
}

// ---- the pedestrian counters ----------------------------------------------------------------------------------------------

export interface PedWorld { ids: string[]; json: (now: number) => (url: string) => Promise<any>; asked: string[];
  /** the world's count for each counter in `hour` */
  hour: (hour: number) => Map<string, number>;
  /** the table's newest minute at `now` */
  newest: (now: number) => number;
  /** whether the table at `now` holds every minute of `hour` it ever will */
  whole: (hour: number, now: number) => boolean;
  /** each counter's count in `hour` as the table holds it once every minute it ever will has landed */
  final: (hour: number) => Map<string, number>;
  /** each counter's count in `hour` as the table holds it at `now` (none while it is drained) */
  held: (hour: number, now: number) => Map<string, number> }

/**
 * The City's pedestrian counters (com-pedestrian-silent-56.json's 99, at their places), counting by the minute: each hour's
 * count spread over minutes of the hour chosen by lot. The per-minute table holds sixteen hours, its newest minute 36 minutes behind;
 * while the portal is away its newest minute stands still, and the minutes it should have loaded then come at the end, or
 * never. `drain`, spans in which the table answers every request with an empty list. Asked for each counter's newest minute,
 * it gives its oldest as well where the request asks for it (`min(sensing_datetime)`).
 */
export function pedWorld(moves: Moves & {
  drain?: { from: number; to: number }[];
  /** from `from`, the sum asked of the hour starting `hour` holds `by` fewer people at its first counter: a revision */
  revise?: { hour: number; from: number; by: number }[];
}): PedWorld {
  const cut = fx('com-pedestrian-silent-56.json') as { locations: any[] }, table = countsTable();
  const ids = cut.locations.map((l) => String(l.location_id)).filter((id) => table.has(`com-pedestrian-hourly:${id}`));
  const lag = 36 * MIN;
  const cache = new Map<number, Map<string, number>>();
  const hour = (h: number) => {
    let c = cache.get(h); if (c) return c;
    c = new Map(ids.map((id) => [id, moves.nobody?.(id, h) ? 0 : counted(tableUsual(table.get(`com-pedestrian-hourly:${id}`), h), id, h, moves)]));
    cache.set(h, c); return c;
  };
  /** the minutes of hour `h` holding counter `id`'s count `n`, as offsets from the hour, in order: n minutes of the hour's
   *  sixty, chosen by lot, one person each, or every minute, the count shared among them; a minute with nobody is no row */
  const spread = new Map<string, number[]>();
  const minutes = (id: string, h: number, n: number) => {
    const key = `${id}:${h}`; let m = spread.get(key); if (m) return m;
    const k = Math.min(n, 60);
    m = Array.from({ length: 60 }, (_, j) => j).sort((a, b) => rand(hash(id), h / H, a, 11) - rand(hash(id), h / H, b, 11)).slice(0, k).sort((a, b) => a - b);
    spread.set(key, m); return m;
  };
  const front = (now: number) => {
    const t = Math.floor((now - lag) / MIN) * MIN;
    for (const a of moves.away ?? []) if (now >= a.from && now < a.to) return Math.floor((a.from - lag) / MIN) * MIN;
    return t;
  };
  /** whether minute `m` is never loaded: in an hour never filled, or while the portal was away, its minutes lost */
  const lost = (m: number) => !!moves.never?.(Math.floor(m / H) * H) || (moves.away ?? []).some((a) => a.lost && m >= Math.floor((a.from - lag) / MIN) * MIN && m < Math.floor((a.to - lag) / MIN) * MIN);
  /** whether the table at `now` shows minute `m` of counter `id` */
  const shows = (id: string, m: number, now: number) => {
    const f = front(now);
    if (m >= f || m < f - 16 * H) return false;
    if (moves.oldest && m < moves.oldest(now)) return false;
    if (lost(m)) return false;
    // a first look in part: some counters' minutes come `partLag` after the others', each counter's in order (which counters
    // lag changes from hour to hour)
    if (moves.part != null && rand(hash(id), Math.floor(f / H), 7) >= moves.part && m >= f - (moves.partLag ?? 15 * MIN)) return false;
    return true;
  };
  const draining = (now: number) => (moves.drain ?? []).some((d) => now >= d.from && now < d.to);
  const req = requests(moves);
  const json = (now: number) => async (url: string) => {
    const u = decodeURIComponent(url);
    if (u.includes('sensor-locations')) return cut.locations;
    if (u.includes('monthly-counts-per-hour')) return [];
    if (req.empty(u) || draining(now)) return [];
    const f = front(now);
    if (u.includes('max(sensing_datetime)')) {
      // each counter's newest minute, and its oldest where the request asks for it
      const firstToo = u.includes('min(sensing_datetime)');
      return ids.flatMap((id) => {
        let last: number | undefined, first: number | undefined;
        for (let h = Math.floor((f - MIN) / H) * H; h >= f - 17 * H && (firstToo || last == null); h -= H) {
          const ms = minutes(id, h, hour(h).get(id)!);
          for (let i = ms.length - 1; i >= 0; i--) { const m = h + ms[i] * MIN; if (shows(id, m, now)) { last ??= m; first = m; } }
        }
        return last == null ? [] : [{ location_id: id, last: iso(last), ...(firstToo ? { first: iso(first!) } : {}) }];
      });
    }
    const m = /sensing_datetime >= date'([^']+)' and sensing_datetime < date'([^']+)'/.exec(u)!, share = (moves.cut ?? []).find((c) => now >= c.from && now < c.to)?.share ?? 1;
    const a = Date.parse(m[1]), b = Date.parse(m[2]), by = (moves.revise ?? []).filter((r) => r.hour === a && b === a + H && now >= r.from).reduce((x, r) => x + r.by, 0);
    return [...sums(a, b, now)].map(([id, n], i) => [id, Math.round(n * share) - (i === 0 ? by : 0)] as const).filter(([, n]) => n > 0)
      .map(([id, n]) => ({ location_id: id, total_of_directions: n, direction_1: 0, direction_2: 0 }));
  };
  /** each counter's people in the minutes of [a, b) the table shows at `now`, where it has any */
  const sums = (a: number, b: number, now: number) => new Map(ids.flatMap((id) => {
    let total = 0;
    for (let h = Math.floor(a / H) * H; h < b; h += H) {
      const c = hour(h).get(id)!, ms = minutes(id, h, c);
      for (const j of ms) { const t = h + j * MIN; if (t >= a && t < b && shows(id, t, now)) total += c / ms.length; }
    }
    const n = Math.round(total);
    return n > 0 ? [[id, n] as [string, number]] : [];
  }));
  const whole = (h: number, now: number) => !draining(now) && front(now) >= h + H + (moves.part != null ? (moves.partLag ?? 15 * MIN) : 0);
  const final = (h: number) => new Map(ids.map((id) => {
    const c = hour(h).get(id)!, ms = minutes(id, h, c); let t = 0;
    for (const j of ms) if (!lost(h + j * MIN)) t += c / ms.length;
    return [id, Math.round(t)] as [string, number];
  }));
  const held = (h: number, now: number) => (draining(now) ? new Map<string, number>() : sums(h, h + H, now));
  return { ids, json, asked: req.asked, hour, newest: front, whole, final, held };
}

// ---- Casey's street counters ----------------------------------------------------------------------------------------------

export interface CaseyWorld { ids: string[]; json: (now: number) => (url: string) => Promise<any>; asked: string[]; rows: (hour: number, at?: number) => any[] }

/**
 * The City of Casey's street channels (casey-pedestrian-night.json's ten, at their places): each sends a row every hour,
 * marked Active, its count possibly zero, published an hour to an hour and a half after the hour ends.
 */
export function caseyWorld(start: number, moves: Moves): CaseyWorld {
  const night = fx('casey-pedestrian-night.json') as any[], table = countsTable(), by = new Map<string, any>();
  for (const r of night) by.set(r.dev_netid, r);
  const ids = [...by.keys()];
  const due = (id: string, h: number) => h + H + (60 + 30 * rand(hash(id), 3)) * MIN;
  const rows = (h: number, at = Infinity) => (h < start ? [] : ids.flatMap((id) => {
    const p = published(id, h, due(id, h), moves); if (p > at || p === Infinity) return [];
    const r = by.get(id), n = counted(tableUsual(table.get(`casey-pedestrian-hourly:${id}`), h), id, h, moves);
    return [{ date: iso(h).replace('.000Z', '+00:00'), dev_site: r.dev_site, devicename: r.devicename, location_desc: r.location_desc, dev_netid: id, dev_label: 'Active', val_calibrated: n, loc_lat: r.loc_lat, loc_lng: r.loc_lng }];
  }));
  const req = requests(moves);
  const json = (now: number) => async (url: string) => {
    const u = decodeURIComponent(url);
    if (u.includes('avg(val_calibrated)')) return [];
    if (req.empty(u)) return [];
    if (u.includes('max(date)')) {
      const last = new Map<string, number>();
      for (let h = Math.floor(now / H) * H; h >= Math.max(start, now - 120 * DAY) && last.size < ids.length; h -= H) for (const r of rows(h, now)) if (!last.has(r.dev_netid)) last.set(r.dev_netid, h);
      return [...last].map(([dev_netid, h]) => ({ dev_netid, last: iso(h) }));
    }
    const a = Date.parse(/date >= date'([^']+)'/.exec(u)![1]), out: any[] = [];
    for (let h = Math.max(start, Math.ceil(a / H) * H); h <= now; h += H) out.push(...rows(h, now));
    return out;
  };
  return { ids, json, asked: req.asked, rows };
}
