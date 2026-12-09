import { cityDate, cityOffsetMs, defineAdapter, type AdapterContext } from '../../core/adapter.ts';
import { inBounds, type Entity } from '../../../../shared/model.ts';
import type { CountSite } from '../../../../shared/movement/shapes.ts';
import { judgeCounter, judgeFeed, quietHours, shownAs, staleFeed, step, when } from '../../../../shared/movement/quality.ts';
import { readings } from '../env/_readings.ts';
import { dated, emptyAnswer, fell, heldWords, lesser, lesserFailed, Unsound, countsTable, feedNote, keep, kept, KIND_LABEL, kindOfDay, noCount, quality, remember, tableDays, tableUsual, usualEntity, wentBack, type Kept } from './_quality.ts';

/**
 * The City of Melbourne's street sensors, from its open data portal (Opendatasoft, CC BY 4.0): the pedestrian counting system
 * and the in-ground sensors of its on-street parking bays. Both are asked for sums and filters (ODSQL) rather than raw rows.
 */
const ODS = 'https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets', ATTR = '© City of Melbourne, CC BY 4.0';
const MIN = 60e3, QUARTER = 15 * MIN, HOUR = 60 * MIN, DAY = 24 * HOUR;
const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const ods = (dataset: string, q: Record<string, string>) => `${ODS}/${dataset}/exports/json?${Object.entries(q).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&')}`;
const localHour = (t: number) => new Date(t + cityOffsetMs(t)).getUTCHours();
const iso = (t: number) => new Date(t).toISOString().replace(/\.\d+Z$/, 'Z');
/** 4:30 pm, in the city's clock; `half` false leaves off am/pm. */
const clock = (t: number, half = true) => { const d = new Date(t + cityOffsetMs(t)), h = d.getUTCHours(), m = d.getUTCMinutes(); return `${h % 12 || 12}${m ? ':' + String(m).padStart(2, '0') : ''}${half ? (h < 12 ? ' am' : ' pm') : ''}`; };
/** "4:30–4:45 pm", "11:45 am–12 pm" */
export const span = (a: number, b: number) => { const pm = (t: number) => localHour(t) >= 12; return pm(a) === pm(b - 1) && pm(b) === pm(b - 1) ? `${clock(a, false)}–${clock(b)}` : `${clock(a)}–${clock(b)}`; };
const weekday = (t: number) => WEEK[new Date(t + cityOffsetMs(t)).getUTCDay()];

// ---------------------------------------------------------------------------------------------------------------------------
// Pedestrians

/**
 * The newest quarter-hour every minute of which is in the table, and the newest clock hour likewise. The table is loaded in
 * batches about half an hour behind, cut at whatever minute the batch reached; rows exist only for minutes with a count.
 */
export function latestQuarter(newest: number): { quarter: [number, number]; hour: [number, number] } {
  const q1 = Math.floor((newest + MIN) / QUARTER) * QUARTER, h1 = Math.floor(q1 / HOUR) * HOUR;
  return { quarter: [q1 - QUARTER, q1], hour: [h1 - HOUR, h1] };
}
export interface Tally { total: number; one: number; two: number }
/** Counts per sensor: minute rows, or rows already summed by the portal, have the same fields. */
export function tally(rows: any[]): Map<number, Tally> {
  const out = new Map<number, Tally>();
  for (const r of rows ?? []) {
    const id = +r.location_id; if (!Number.isFinite(id)) continue;
    const o = out.get(id) ?? { total: 0, one: 0, two: 0 }; o.total += +r.total_of_directions || 0; o.one += +r.direction_1 || 0; o.two += +r.direction_2 || 0; out.set(id, o);
  }
  return out;
}
/** The usual count per sensor for one hour of the day: the mean over the same weekday in the last eight weeks, and on how many of them it counted. */
export function usual(rows: any[], hour: number): Map<number, { mean: number; days: number }> {
  return new Map((rows ?? []).filter((r) => +r.hourday === hour && Number.isFinite(+r.n)).map((r) => [+r.location_id, { mean: +r.n, days: +r.days || 0 }]));
}

export interface PedestrianInput { locations: any[]; alive: any[]; quarter: Map<number, Tally>; hour: Map<number, Tally>; usual?: Map<number, { mean: number; days: number }>; q: [number, number]; h: [number, number]; now: number }
/**
 * One entity per counting sensor that has counted anything in the table (about sixteen hours): the newest quarter-hour, both
 * ways and each way, the newest clock hour, and what that hour usually sees on this weekday. A sensor with no rows in the
 * quarter counted nobody; one with no rows in the whole table is left off the map rather than shown as empty.
 */
export function pedestrians({ locations, alive, quarter, hour, usual: base, q, h, now }: PedestrianInput): Entity[] {
  const live = new Set((alive ?? []).map((r) => +r.location_id)), out: Entity[] = [];
  for (const l of locations ?? []) {
    const e = pedestrian(l, quarter, hour, base, q, h, now);
    if (e && live.has(+l.location_id)) out.push(e);
  }
  return out;
}
/** One sensor's entity with its counts, or undefined for a sensor not active or off the map. */
function pedestrian(l: any, quarter: Map<number, Tally>, hour: Map<number, Tally>, base: Map<number, { mean: number; days: number }> | undefined, q: [number, number], h: [number, number], now: number): Entity | undefined {
  const id = +l.location_id, lat = +(l.latitude ?? l.location?.lat), lon = +(l.longitude ?? l.location?.lon);
  if (String(l.status ?? 'A') !== 'A' || !inBounds(lat, lon)) return undefined;
  // a sensor with no minute in the quarter or the hour has no count for it: those readings are left out, not shown as 0
  const c = quarter.get(id), hr = hour.get(id), u = base?.get(id), d1 = String(l.direction_1 ?? '').trim(), d2 = String(l.direction_2 ?? '').trim();
  const hours = span(h[0], h[1]);
  return {
    id: `com-pedestrian-past-hour:${id}`, kind: 'sensor', source: 'com-pedestrian-past-hour', basis: 'observed', label: `Pedestrian counter, ${String(l.sensor_description ?? l.sensor_name ?? id).trim()}`,
    lat: +lat.toFixed(5), lon: +lon.toFixed(5), t: q[1], expires: now + 40 * MIN,
    props: {
      readings: readings([
        [span(q[0], q[1]), c?.total, 'people'],
        [d1 ? `Heading ${d1.toLowerCase()}` : 'One way', d1 || d2 ? c?.one : undefined, 'people'],
        [d2 ? `Heading ${d2.toLowerCase()}` : 'Other way', d1 || d2 ? c?.two : undefined, 'people'],
        [hours, hr?.total, 'people'],
        // a mean over fewer than six of the eight weeks is not much of a usual
        [`Usual, ${weekday(h[0])}s ${hours}`, u && u.days >= 6 ? Math.round(u.mean) : undefined, 'people'],
      ]),
      status: `Counted by the minute and published in batches about half an hour later${/indoor/i.test(String(l.location_type)) ? '; indoors' : ''}`,
      attribution: ATTR,
    },
  };
}

/** The pedestrian counters as a feed. */
export const PEDESTRIANS = { id: 'com-pedestrian-past-hour', name: "The City of Melbourne's pedestrian counters", rest: 'Each counter shows its usual for the hour until the counters together count 40% of their usual three hours running.', late: 'Each counter shows its usual for the hour until the counts come again.', short: 'Each counter shows its usual for the hour until an hour in which the counters together count 40% of their usual.' };

/**
 * Judge the newest clock hour `h` of every pedestrian counter, and of them all as a feed, step the standings in `k`, and give
 * each counter's entity: its counts while it and the feed are counted, its usual for the hour from the counts table otherwise,
 * labelled as the usual, with why and since when. A counter in the sensor list (status A) keeps its place while it sends nothing,
 * so long as the counts table knows it. `seenFrom` is the oldest minute the table is known to hold; `stale`, when the table has
 * nothing newer than it should, is the end of its newest minute.
 */
export function judgePedestrians(input: PedestrianInput & { k: Kept; table?: Map<string, CountSite>; seenFrom: number; reach?: number; stale?: number | null; whole?: boolean }): Entity[] {
  const { locations, alive, quarter, hour, usual: base, q, h, now, k, table } = input, at = h[0], out: Entity[] = [];
  const last = new Map<number, number>(), firsts = new Map<number, number>();
  for (const r of alive ?? []) { const t = Date.parse(r.last), f = Date.parse(r.first); if (Number.isFinite(t)) last.set(+r.location_id, t); if (Number.isFinite(f) && f <= t) firsts.set(+r.location_id, f); }
  const site = (id: number) => table?.get(`com-pedestrian-hourly:${id}`), usualAt = (id: number) => (t: number) => tableUsual(site(id), t);
  const stale = input.stale !== undefined;
  // the feed: every counter in the table against its usual for the hour. A counter's minutes land in order, and only minutes
  // with someone in them are rows, so one whose newest minute is before the hour's last may have minutes still to land, or
  // may have counted nobody since: on a first look it is not in the sum but still to come (`more`, what it holds so far
  // aside), and the look cannot fail for it; on the hour looked at again whole, what it holds is what it counted
  let counted = 0, usual = 0, n = 0, coming = 0, comingN = 0, comingHeld = 0;
  for (const [id, seen] of last) {
    const u = usualAt(id)(at); if (u == null) continue;
    if (!input.whole && !stale && seen < at + HOUR - MIN) { coming += u; comingN++; comingHeld += hour.get(id)?.total ?? 0; continue; }
    usual += u; counted += hour.get(id)?.total ?? 0; n++;
  }
  // what the look held: the people counted in the hour by every counter, which only grows as minutes land; a later look at
  // the hour holding fewer (the hour leaving the table, a reply cut short) is the table failing, and fails the poll, until
  // such looks have stood ten minutes: then the look is taken (`lesser`)
  let held = 0; for (const [, t] of hour) held += t.total;
  // a feed that was only late, its table filling again: the counters that were counting when it went quiet and are not back
  // may still come, and an hour without them is not yet the feed's (judgeFeed, `more`). Not on the hour looked at again whole
  let more = coming, moreN = comingN;
  const quiet = k.feed?.late && k.feed.reason?.code === 'stale' ? k.feed.reason.since : undefined;
  if (!stale && k.feed?.late && !input.whole) {
    for (const [key, c] of Object.entries(k.counters)) {
      const id = +key, newestHour = c.hours?.[c.hours.length - 1]?.at;
      if (last.has(id) || c.st?.state !== 'counted' || newestHour == null || (quiet != null && newestHour < quiet - DAY)) continue;
      const u = usualAt(id)(at); if (u == null) continue;
      more += u; moreN++;
    }
  }
  const v = stale ? staleFeed(at, input.stale ?? undefined) : judgeFeed({ at, counted, usual, n, held, ...(moreN ? { more, moreN } : {}) });
  lesser(k, v, now, () => `pedestrian counts: the hour from ${when(at, now)} holds ${held.toLocaleString('en-AU')} people, fewer than when it was last read`, input.whole);
  // the hour as it stands, the counters with minutes still to land holding what they hold
  const asItStands = judgeFeed({ at, counted: counted + comingHeld, usual: usual + coming, n: n + comingN }).says;
  // an hour whose look was taken after it fell, and the hours after it, are shown as counts only if they pass its test; else
  // every counter shows its usual for the hour, and no standing moves (`fell`)
  const back = fell(k, at, { whole: input.whole, stale, qualifies: () => asItStands === 'qualifies', fails: () => asItStands === 'fails', held }, () => `pedestrian counts: the hour from ${when(at, now)} fell after it was first read`);
  const heldBack = back.held;
  if (!heldBack) k.feed = step(k.feed, dated(v, back.since));
  // the feed counted, and the hour as it stands failing were it whole: it is not yet the feed's to show, and every counter
  // shows its usual until they land, or the hour is judged whole
  const pending = !!heldBack || (!stale && comingN > 0 && k.feed?.state === 'counted' && asItStands === 'fails');
  // a look shown as counts: should the hour fall, its counts fell after they were first shown (`heldWords`)
  if (!pending && !stale && !input.whole && k.feed?.state === 'counted') k.shown = at;
  const feed = { id: PEDESTRIANS.id, name: PEDESTRIANS.name, st: k.feed };
  for (const l of locations ?? []) {
    const id = +l.location_id, e = pedestrian(l, quarter, hour, base, q, h, now); if (!e) continue;
    const seen = last.get(id); if (seen == null && !site(id) && !k.counters[id]) continue;
    const c = (k.counters[id] ??= {});
    // a silence said to have begun at least at an hour before the table reaches, as far back as the server has followed it,
    // cannot be known (round 4 took a counter with nothing in the table as silent since fourteen hours before the newest
    // minute): it is dated again, from when the counter stepped down where that is later (a count the server saw), else from
    // where the table reaches, to the counter's oldest minute in the table, or to now where it has none. A counter with no
    // minute in the table stays down, its since dated again (the hour judged, where that is before the first whole hour the
    // table holds, as the counter's own judgement dates it), and leaves it when it counts; one with a minute in it is counted
    // if the hours before that minute are not enough to call it missing
    const r = c.st?.reason, reach = input.reach;
    if (!stale && reach != null && c.st && c.st.state !== 'counted' && (r?.code === 'silent' || r?.code === 'nobody') && r.atLeast && r.since < Math.ceil(reach / HOUR) * HOUR) {
      const known = c.st.since != null && c.st.since > r.since ? c.st.since : undefined, from = known ?? Math.ceil(reach / HOUR) * HOUR;
      const f = firsts.get(id), until = f != null ? Math.floor(f / HOUR) * HOUR - HOUR : Math.max(at, c.st.at ?? at);
      const quiet = quietHours(known != null ? known - MIN : f != null ? undefined : c.seen, until, usualAt(id), reach);
      const w = until >= from ? judgeCounter(quiet) : undefined;
      if (w?.says === 'fails') c.st = { ...c.st, state: w.state, since: w.since, reason: w.reason };
      else if (f == null) {
        const since = quiet[0]?.at ?? from, expected = Math.round(quiet.reduce((a, q) => a + (q.usual ?? 0), 0));
        c.st = { ...c.st, since, reason: { code: r.code, since, expected, ...(quiet[0]?.open ? { atLeast: true } : {}) } };
      } else c.st = { state: 'counted', run: 0, ...(c.st.at != null ? { at: c.st.at } : {}) };
    }
    // judged only on an hour the feed has counts for: not while it is stale, nor while it is late still; and a counter with no
    // minute yet in the hour, whose minutes may still land, only once the hour is looked at again whole
    if (!stale && !heldBack && !k.feed?.late && ((seen != null && seen >= at) || input.whole)) {
      // quiet since its newest minute in the table, or, with none left in it, since its newest minute as the table last showed it
      const n = hour.get(id)?.total, hours = seen != null && seen >= at ? remember(c.hours, { at, n: n ?? 0, usual: usualAt(id)(at) }) : quietHours(seen ?? c.seen, at, usualAt(id), input.seenFrom);
      c.st = step(c.st, judgeCounter(hours));
      // a counter with no minutes yet keeps the hours it had, so that its minutes landing late find them
      if (seen != null && seen >= at) c.hours = hours;
    }
    const shown = shownAs(c.st, k.feed), tu = usualAt(id)(at), counted = shown.state === 'counted', has = hour.has(id);
    const qy = quality(shown, feed, now, { walk: [hour.get(id)?.total ?? null, tu ?? null] });
    if (counted && has && !pending) { out.push({ ...e, props: { ...e.props, quality: qy } }); continue; }
    // counted, with no minute in the hour judged, or none left in the table (quiet since the table came back, or since before
    // it holds): no count for it, so its usual where the counts table has one, until the rule for missing is met; off the map
    // otherwise
    if (counted && tu == null) continue;
    out.push(usualEntity({ ...e, t: h[1] }, [[`Usual, ${KIND_LABEL[kindOfDay(at)]} ${span(h[0], h[1])}`, tu, tableDays(site(id), at)]], counted ? (pending ? { ...noCount(qy), why: heldWords(k, at, heldBack) } : noCount(qy)) : qy, { name: PEDESTRIANS.name, st: k.feed }, now, at));
  }
  return out;
}

const PED = 'pedestrian-counting-system-past-hour-counts-per-minute';
const sums = 'location_id,sum(total_of_directions) as total_of_directions,sum(direction_1) as direction_1,sum(direction_2) as direction_2';
async function counts(ctx: AdapterContext, [a, b]: [number, number]) {
  return tally(await ctx.json(ods(PED, { select: sums, where: `sensing_datetime >= date'${iso(a)}' and sensing_datetime < date'${iso(b)}'`, group_by: 'location_id' }), { timeoutMs: 30000 }));
}

// ---------------------------------------------------------------------------------------------------------------------------
// Parking bays

export interface Bay { kerbsideid: number; zone?: number; lat: number; lon: number }
/**
 * Occupancy per block: the bays of one road segment ("Exhibition Street between Little Collins Street and Bourke Street"),
 * or, for bays the register does not place on a segment, of one parking zone (the number on the zone's signs). A bay counts
 * only if its sensor has reported a change in the last day and its row came in the city's newest batch (`lastupdated` is the
 * batch: rows behind a silent relay keep an older one); the others are counted as not reporting, and a block is left off
 * the map unless at least half its bays report. The segment's place is the middle of all its sensor bays. Its time is the newest batch, which is when the states held.
 */
export function parking(sensors: any[], register: any[], recent: any[], now: number): Entity[] {
  const seg = new Map<number, { id: number; name: string }>();
  // the register's kerbside ids are text, a few of them not numbers ("7568N"); the sensors' are numbers
  for (const b of register ?? []) if (/^\d+$/.test(String(b.kerbsideid ?? '')) && b.roadsegmentid != null) seg.set(+b.kerbsideid, { id: +b.roadsegmentid, name: String(b.roadsegmentdescription ?? '').trim() });
  const state = new Map<number, { taken: boolean; t: number }>(), published = Math.max(0, ...(recent ?? []).map((r) => Date.parse(r.lastupdated)).filter(Number.isFinite));
  for (const r of recent ?? []) {
    const t = Date.parse(r.status_timestamp), up = Date.parse(r.lastupdated); if (!Number.isFinite(t) || now - t > DAY || !/^(present|unoccupied)$/i.test(String(r.status_description))) continue;
    // rows behind a relay that has stopped keep their last state but drop out of the city's newest batch
    if (Number.isFinite(up) && published - up > 30 * MIN) continue;
    state.set(+r.kerbsideid, { taken: /present/i.test(r.status_description), t });
  }
  const groups = new Map<string, { name: string; lat: number; lon: number; n: number; taken: number; free: number; last: number }>();
  for (const s of sensors ?? []) {
    const k = +s.kerbsideid, lat = +(s.location?.lat ?? s.lat), lon = +(s.location?.lon ?? s.lon); if (!Number.isFinite(k) || !inBounds(lat, lon)) continue;
    const sg = seg.get(k), key = sg ? `segment-${sg.id}` : s.zone_number != null ? `zone-${s.zone_number}` : ''; if (!key) continue;
    const g = groups.get(key) ?? { name: sg?.name || `zone ${s.zone_number}`, lat: 0, lon: 0, n: 0, taken: 0, free: 0, last: 0 }, st = state.get(k);
    g.lat += lat; g.lon += lon; g.n++; if (st) { st.taken ? g.taken++ : g.free++; g.last = Math.max(g.last, st.t); }
    groups.set(key, g);
  }
  const out: Entity[] = [];
  for (const [key, g] of groups) {
    // one bay in twenty is not the block: a block is shown when at least half its sensors report
    const on = g.taken + g.free; if (!on || on * 2 < g.n) continue;
    out.push({
      id: `com-parking-bay-sensors:${key}`, kind: 'parking', source: 'com-parking-bay-sensors', basis: 'observed', label: `Parking bays, ${g.name}`,
      lat: +(g.lat / g.n).toFixed(5), lon: +(g.lon / g.n).toFixed(5), t: published || g.last, expires: now + 20 * MIN,
      props: {
        readings: readings([['Free', g.free, 'bays'], ['Occupied', g.taken, 'bays'], ['Not reporting', g.n - on, 'bays']]),
        free: g.free, occupied: g.taken,
        status: `In-ground sensors; ${on} of ${g.n} reported in the last day; last change ${clock(g.last)}`,
        attribution: ATTR,
      },
    });
  }
  return out;
}

const SENSORS = 'on-street-parking-bay-sensors';
let daily = { day: '', sensors: [] as any[], register: [] as any[] };
let pedDay = { day: '', locations: [] as any[], usual: [] as any[] };

export default defineAdapter([
  {
    /**
     * The pedestrian counting system: about a hundred sensors on the city's streets and in its malls and stations, counting
     * people each way by the minute. The table holds the last sixteen hours or so and is loaded about half an hour behind.
     * Positions and directions come from the sensor list, the usual from the hourly history (com-pedestrian-hourly), both daily.
     * Each counter and the feed are judged every hour (`judgePedestrians`, shared/movement/quality.ts): a counter gone silent or
     * stuck shows its usual from the counts table, labelled as the usual, until it has counted again for three hours.
     */
    id: 'com-pedestrian-past-hour', intervalMs: 5 * MIN, staleAfterMs: 90 * MIN,
    async poll(ctx) {
      const now = Date.now(), today = cityDate(now);
      let k = kept(ctx);
      const alive: any[] = await ctx.json(ods(PED, { select: 'location_id,max(sensing_datetime) as last,min(sensing_datetime) as first', group_by: 'location_id' }), { timeoutMs: 30000 });
      // a body that is not a list is a failed request; an empty list, from a table that holds sixteen hours, is the table
      // failing or drained while it is reloaded: a failed poll, until it has answered empty for ten minutes (`emptyAnswer`)
      if (!Array.isArray(alive)) throw new Error('pedestrian counts: the table answered with no list');
      // a minute dated in the future does not move the newest hour; its counter sent something, when is unknown, and it is
      // taken as seen no later than the table's newest minute
      const future = (r: any) => Date.parse(r.last) > now + 2 * MIN;
      const newest = Math.max(0, ...alive.filter((r) => !future(r)).map((r) => Date.parse(r.last)).filter(Number.isFinite));
      for (const r of alive) if (future(r)) r.last = newest ? new Date(newest).toISOString() : undefined;
      // a newest minute older than one already read and old enough to be taken as the table's silence (two hours) is the table
      // failing (`wentBack`), and nothing is taken from it: the poll fails, as on an empty answer, for ten minutes, the counters
      // a visitor has (forty minutes long) standing; then the feed has nothing newer than the newest minute read. Nearer, it is
      // read as before: the newest minute can step back a few minutes where counters are published in part, which lag changing
      // from hour to hour. On the day's log it never stepped back (283 answers), and back after the table empties each night
      // its newest minute was later than the one before (9 December: 2:03 am after 1:25 am)
      const older = wentBack(k, newest) && now - newest > 2 * HOUR;
      // what the table holds: from its oldest minute, which after it empties each night is about 1:10 am, not sixteen hours
      // back. A counter with nothing in it has sent nothing since then at least; a table that does not say is taken to hold
      // fourteen hours. Each counter's newest minute as the table shows it is kept (`seen`): once the counter has nothing left
      // in the table, its silence is dated from that minute, so long as the table as last seen (`k.newest`) reached back as far
      // as where it now begins, and so nothing between went unseen
      // The table's oldest minute is where at least three counters' minutes begin: one counter's oldest minute is where its own
      // rows begin, and a stray old row (dated 1970, or a year back) says nothing of where the table does. On the day's log
      // the third oldest was the oldest at every poll. Fewer than three counters answering, the newest of their oldest minutes.
      // How far back the server has followed the table without a gap is kept (`reach`)
      const firsts = alive.map((r) => Date.parse(r.first)).filter((t) => Number.isFinite(t) && t <= newest).sort((a, b) => a - b);
      const oldest = firsts.length ? firsts[Math.min(2, firsts.length - 1)] : NaN;
      const holds = Number.isFinite(oldest) ? oldest : (newest || now) - 14 * HOUR;
      // nothing is taken from an older answer: said here, where the answer is read, though `emptyAnswer`, through which every
      // such answer goes, reads the store afresh and so drops what this would keep
      if (alive.length && !older) {
        const followed = Number.isFinite(oldest) && k.newest != null && k.newest >= oldest;
        if (!followed) for (const c of Object.values(k.counters)) delete c.seen;
        if (Number.isFinite(oldest)) k.reach = followed && k.reach != null ? Math.min(k.reach, oldest) : oldest; else delete k.reach;
        for (const r of alive) { const t = Date.parse(r.last); if (Number.isFinite(t)) (k.counters[String(r.location_id)] ??= {}).seen = t; }
      }
      if (pedDay.day !== today) {
        const locations = await ctx.json(ods('pedestrian-counting-system-sensor-locations', {}), { timeoutMs: 30000 });
        // the same weekday in each of the last eight weeks; the hourly table is a day behind, so today is not in it
        const dates = Array.from({ length: 8 }, (_, i) => cityDate(now - (i + 1) * 7 * DAY));
        const base = await ctx.json(ods('pedestrian-counting-system-monthly-counts-per-hour', {
          select: 'location_id,hourday,avg(pedestriancount) as n,count(*) as days', where: dates.map((d) => `sensing_date = date'${d}'`).join(' or '), group_by: 'location_id,hourday',
        }), { timeoutMs: 60000 });
        if (!Array.isArray(locations) || !locations.length) throw new Error('pedestrian counts: no sensor locations');
        pedDay = { day: today, locations, usual: Array.isArray(base) ? base : [] };
      }
      // the table runs about three quarters of an hour behind; two hours behind, it has gone quiet, and every counter is missing
      const behind = !older && !!newest && now - newest > 2 * HOUR;
      let list: Entity[] | undefined;
      if (newest && !behind && !older) {
        const { quarter, hour } = latestQuarter(newest);
        // the hour judged before, while it was the newest, is judged again, whole, once a newer hour is judged: minutes land
        // late. Only while the table still holds it, about sixteen hours: an hour older, a server away that long, is gone from it
        const again = k.feed?.was && k.feed.at != null && k.feed.at < hour[0] && k.feed.at >= newest - 14 * HOUR ? k.feed.at : undefined;
        const [q, h, before] = await Promise.all([counts(ctx, quarter), counts(ctx, hour), again != null ? counts(ctx, [again, again + HOUR]) : undefined]);
        // an hour's sum with no counter in it, from a table whose newest minute is after the hour, is taken as the table
        // answering empty: the sum failing, or the hour's minutes lost
        if (h.size) {
          // the newest minute read only goes forward: one a few minutes back is read, and the feed, gone quiet after it, is
          // dated from the newest it read
          k.newest = Math.max(k.newest ?? 0, newest);
          // a look again that holds less than the one before is set aside (unless such looks at the hour, as the hour shown,
          // have stood ten minutes): nothing is judged from it, and it shows nothing. One whose sum holds no counter at all is
          // not judged, as the count lines' is not: the table failing to answer the hour, not the hour falling
          if (again != null && before!.size) {
            try {
              judgePedestrians({
                locations: pedDay.locations, alive, quarter: new Map(), hour: before!, q: [again + 45 * MIN, again + HOUR], h: [again, again + HOUR], now,
                k, table: countsTable(), seenFrom: holds, reach: k.reach, whole: true,
              });
            } catch (e) { if (!(e instanceof Unsound)) throw e; }
          }
          try {
            list = judgePedestrians({ locations: pedDay.locations, alive, quarter: q, hour: h, usual: usual(pedDay.usual, localHour(hour[0])), q: quarter, h: hour, now, k, table: countsTable(), seenFrom: holds, reach: k.reach });
          } catch (e) { if (e instanceof Unsound) lesserFailed(ctx, now); throw e; }
          delete k.empty;
        }
      }
      if (!list) {
        // nothing new: the table two hours behind, or answering empty, or with an older newest minute, for ten minutes (until
        // then the poll fails here); then the feed has nothing newer than the newest minute it read
        if (behind) { k.newest = newest; delete k.empty; }
        else k = emptyAnswer(ctx, now, newest ? "pedestrian counts: the hour's sum" : 'pedestrian counts: the table', older ? `pedestrian counts: the table's newest minute is ${when(newest, now)}, older than the minute it gave before, ${when(k.newest!, now)}` : undefined);
        const { quarter, hour } = latestQuarter(now - 50 * MIN);
        list = judgePedestrians({
          locations: pedDay.locations, alive: [], quarter: new Map(), hour: new Map(), usual: usual(pedDay.usual, localHour(hour[0])), q: quarter, h: hour, now,
          k, table: countsTable(), seenFrom: holds, stale: (behind ? newest : k.newest) ?? null,
        });
      }
      ctx.note?.(feedNote(k.feed, now, PEDESTRIANS));
      keep(ctx, k);
      ctx.setEntities(list);
    },
  },
  {
    /**
     * In-ground sensors in about six thousand on-street parking bays, each reporting when a car arrives or leaves. The city
     * republishes the table every few minutes; about half the sensors have not reported for a day or more. Shown per block, as
     * how many bays are free, never bay by bay.
     */
    id: 'com-parking-bay-sensors', intervalMs: 5 * MIN, staleAfterMs: 30 * MIN,
    async poll(ctx) {
      const now = Date.now(), today = cityDate(now);
      if (daily.day !== today) {
        const [sensors, register] = await Promise.all([
          ctx.json(ods(SENSORS, { select: 'kerbsideid,zone_number,location' }), { timeoutMs: 60000 }),
          ctx.json(ods('on-street-parking-bays', { select: 'kerbsideid,roadsegmentid,roadsegmentdescription', where: 'kerbsideid is not null' }), { timeoutMs: 60000 }),
        ]);
        if (!Array.isArray(sensors) || !sensors.length) throw new Error('parking sensors: empty sensor list');
        daily = { day: today, sensors, register: Array.isArray(register) ? register : [] };
      }
      const recent: any[] = await ctx.json(ods(SENSORS, { select: 'kerbsideid,status_description,status_timestamp,lastupdated', where: 'status_timestamp >= now(hours=-24)' }), { timeoutMs: 60000 });
      const published = Math.max(0, ...recent.map((r) => Date.parse(r.lastupdated)).filter(Number.isFinite));
      if (!published || now - published > 30 * MIN) throw new Error(`parking sensors: table last republished ${published ? Math.round((now - published) / MIN) + ' min ago' : 'never'}`);
      ctx.setEntities(parking(daily.sensors, daily.register, recent, now));
    },
  },
], 'melbourne');
