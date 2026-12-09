import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { csv, HERE } from '../server/src/core/adapter.ts';
import { CsvRows, readCsv } from '../server/src/adapters/roads/_csvrows.ts';
import { archiveHours, ArchiveRows, CASEY_FEED, judgeCasey, judgeLines, LINES, linePlaces, pollLines, replayLines, sameHourBefore, weeksBefore, type CountLinesInput, type LinePlace } from '../server/src/adapters/roads/melbourne-counts.ts';
import { judgePedestrians, PEDESTRIANS } from '../server/src/adapters/roads/melbourne-sensors.ts';
import { COMING, countsTable, feedNote, kept, meanWords, sound, usualEntity, type Kept } from '../server/src/adapters/roads/_quality.ts';
import { judgeCounter, judgeFeed, replay, RULE, staleFeed, standingWords, step, type CounterQuality, type Standing, type Verdict } from '../shared/movement/quality.ts';
import type { Entity } from '../shared/model.ts';

/** The mending of what the review of 8 December found in workstream Q (docs/active-travel/handoff-quality.md, "The review of
 *  8 December"), one finding at a time. Fixtures marked "from the archive" are cut from the real archives
 *  (tests/fixtures/melbourne/README.md). */
const MEL = HERE.has('melbourne');
const H = 3600e3, MIN = 60e3;
/** The count lines' fixtures from the API keep 7 or 8 of an hour's 186 rows: judged as the feed they stand for (RULE.feedCounters). */
const FEW = { ...RULE, feedCounters: 1 };
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));
const text = (f: string) => readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8');
const rowsOf = (t: string, size = Infinity) => {
  const out: Record<string, string>[] = [], r = new CsvRows((f, col) => out.push(Object.fromEntries([...col].map(([k, i]) => [k, f[i] ?? '']))));
  for (let i = 0; i < t.length; i += size) r.push(t.slice(i, i + size));
  r.end(); return out;
};

describe('1. the archive read a row at a time', () => {
  const archive = text('com-transport-activity-counts-archive.csv'), fall = text('count-lines-fall.csv');
  it('reads every row as csv() does, wherever the chunks fall (from the archive)', () => {
    for (const t of [archive, fall]) {
      const whole = csv(t);
      expect(rowsOf(t)).toEqual(whole);
      for (const size of [1, 7, 64, 1000]) expect(rowsOf(t, size)).toEqual(whole);
    }
  });
  it('reads quoted fields, doubled quotes, commas and line breaks inside quotes, CRLF and a last row with no line break', () => {
    const t = 'a,b,c\r\n1,"x ""y"", z",3\r\n"multi\nline",,\n4,5,6';
    expect(rowsOf(t)).toEqual(csv(t));
    expect(rowsOf(t, 1)).toEqual([{ a: '1', b: 'x "y", z', c: '3' }, { a: 'multi\nline', b: '', c: '' }, { a: '4', b: '5', c: '6' }]);
  });
  it('places and counts the same lines as reading the rows whole did (from the archive)', () => {
    expect(linePlaces(archive).size).toBeGreaterThan(5);
    const a = new ArchiveRows(true), r = new CsvRows(a.row); r.push(fall); r.end();
    expect(a.hours).toEqual(archiveHours(fall));
    // every hour's counts: walking, and cyclists and e-scooters together
    for (const row of csv(fall)) {
      const m = a.hours!.get(Date.parse(row.datetime))!.get(row.CountLineId.trim())!;
      expect(m).toEqual([+row.pedestrian || 0, (+row.cyclist || 0) + (+row.escooter || 0)]);
    }
  });
  it('stops a file that decompresses past its bound, and hands the event loop back as it reads', async () => {
    const big = gzipSync(Buffer.from('a,b\n' + '1,2\n'.repeat(300000)));
    await expect(readCsv(big, () => {}, { maxBytes: 100e3 })).rejects.toThrow(/decompresses past/);
    let n = 0, pauses = 0;
    await readCsv(big, () => { n++; }, { pause: () => { pauses++; } });
    expect(n).toBe(300000);
    expect(pauses).toBeGreaterThan(10);
  });
});

/** The count lines' portal and archive as the fixtures have them (from the API and the archive), for one hour of rows; a store
 *  (or none); and what the adapter said and asked for. */
function linesCtx(o: { rows?: any[]; newest?: string; store?: Map<string, unknown> | null; fail?: () => boolean; archive?: () => string } = {}) {
  const seen = { downloads: 0, set: [] as Entity[][], notes: [] as (string | undefined)[], logs: [] as string[], urls: [] as string[] };
  const store = o.store === undefined ? new Map<string, unknown>() : o.store;
  const ctx = {
    json: async (url: string) => {
      seen.urls.push(decodeURIComponent(url));
      if (url.includes('order_by=datetime')) return { results: [{ datetime: o.newest ?? '2026-12-07T08:00:00+00:00' }] };
      if (o.fail?.()) throw new Error('HTTP 503');
      return url.includes('group_by=countlineid') ? fx('com-transport-activity-counts-alive.json') : o.rows ?? fx('com-transport-activity-counts-hour.json');
    },
    buffer: async () => { seen.downloads++; return Buffer.from(o.archive ? o.archive() : text('com-transport-activity-counts-archive.csv')); },
    setEntities: (l: Entity[]) => seen.set.push(l), log: (m: string) => seen.logs.push(m), note: (t?: string) => seen.notes.push(t),
    ...(store ? { cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) } : { cacheGet: () => undefined, cacheSet: () => {} }),
  } as any;
  return { ctx, seen, store };
}

describe.runIf(MEL)('3. the cold start kept at once, and the standings kept in memory', () => {
  const now = Date.parse('2026-12-07T10:12:00Z');
  it('keeps the replay before asking the API, so that a request that fails costs no second replay', async () => {
    let failing = true;
    const a = linesCtx({ fail: () => failing });
    await expect(pollLines(a.ctx, now)).rejects.toThrow(/503/);
    expect(a.seen.downloads).toBe(2);
    expect(a.store!.get('quality')).toMatchObject({ feed: { state: expect.any(String) } });
    // the next poll, with the same store: no replay (a process started afresh would read this month once for the places)
    failing = false;
    const b = linesCtx({ store: a.store });
    await pollLines(b.ctx, now + 15 * 60e3);
    expect(b.seen.downloads).toBe(0);
    expect(b.seen.set).toHaveLength(1);
  });
  it('keeps the standings in memory where there is no store, and says so once', async () => {
    const a = linesCtx({ store: null });
    await pollLines(a.ctx, now + 2 * H);
    expect(a.seen.downloads).toBe(2);
    await pollLines(a.ctx, now + 2 * H + 15 * 60e3);
    await pollLines(a.ctx, now + 2 * H + 30 * 60e3);
    // not cold again: a cold start reads both months whatever the lines' places in memory
    expect(a.seen.downloads).toBe(2);
    expect(a.seen.logs.filter((m) => /no store/.test(m))).toHaveLength(1);
  });
});

describe('2. an hour judged again while its rows still come in', () => {
  const T0 = Date.parse('2026-12-07T00:00:00Z');
  const low = (at: number, share = 0.05): Verdict => ({ at, says: 'fails', state: 'impaired', since: at, reason: { code: 'low', at, share } });
  const ok = (at: number): Verdict => ({ at, says: 'qualifies' });
  it('judges it afresh from the standing before it when the verdict is better', () => {
    const counted = replay([ok(T0), ok(T0 + H)])!;
    // a partial hour steps the feed down; the whole hour, a poll later, puts it back as it was
    const partial = step(counted, low(T0 + 2 * H));
    expect(partial).toMatchObject({ state: 'impaired', since: T0 + 2 * H });
    expect(step(partial, ok(T0 + 2 * H))).toMatchObject({ state: 'counted', run: 0, at: T0 + 2 * H });
    // a standing stepping up: the hour held at first sight, then qualified, counts toward the run
    const down = replay([low(T0), ok(T0 + H)])!;
    expect(down).toMatchObject({ state: 'impaired', run: 1 });
    const held = step(down, { at: T0 + 2 * H, says: 'holds' });
    expect(held.run).toBe(1);
    expect(step(held, ok(T0 + 2 * H))).toMatchObject({ state: 'impaired', run: 2 });
    expect(step(step(held, ok(T0 + 2 * H)), ok(T0 + 3 * H)).state).toBe('counted');
  });
  // the second review, finding 3: more rows can turn an hour too quiet to tell into one that fails, so the later look, the
  // fuller, replaces the earlier whatever it says (the first round left a worse look aside)
  it('takes the later look whatever it says, and says the newer reason when it fails again', () => {
    const counted = replay([ok(T0), ok(T0 + H)])!;
    expect(step(counted, low(T0 + H))).toMatchObject({ state: 'impaired', since: T0 + H, at: T0 + H });
    const none: Verdict = { at: T0 + 2 * H, says: 'fails', state: 'missing', since: T0 + 2 * H, reason: { code: 'none', at: T0 + 2 * H } };
    expect(step(step(counted, none), low(T0 + 2 * H, 0.08))).toMatchObject({ state: 'impaired', since: T0 + 2 * H, reason: { code: 'low', share: 0.08 } });
  });
  it('counts a qualifying hour once however often it is judged, and keeps one standing behind it, no deeper', () => {
    let s: Standing | undefined = replay([low(T0)]);
    for (let i = 0; i < 5; i++) s = step(s, ok(T0 + H));
    expect(s).toMatchObject({ run: 1, was: { says: 'qualifies', from: { state: 'impaired', run: 0 } } });
    expect((s!.was!.from as Standing).was).toBeUndefined();
  });
});

describe.runIf(MEL)('2. late rows, in each adapter', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  // (the third review's rules, tests/quality-portal.test.ts: a first look cannot fail for the lines still to come, and an hour
  // that would fail as it stands is not shown; the second round stepped the feed down here, and back a poll later)
  it('count lines: a poll while the hour is loading leaves the feed counted and shows every line as its usual, the counts still coming; the whole hour a poll later shows them (from the API)', async () => {
    const hour = '2026-11-16T08:00:00+00:00', at = Date.parse(hour), now = at + H + 72 * 60e3, whole = fx('com-transport-activity-counts-before.json');
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: at - H }, counters: {} }]]);
    // the first two lines to land are the quietest: 4 people walking, 3 riding
    const a = linesCtx({ rows: whole.filter((r: any) => r.countlineid === '44864' || r.countlineid === '45038'), newest: hour, store });
    await pollLines(a.ctx, now, FEW);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at });
    expect(a.seen.set[0].every((e) => e.basis === 'estimated' && String(e.props.status).endsWith(COMING))).toBe(true);
    expect(a.seen.notes).toEqual([undefined]);
    const b = linesCtx({ rows: whole, newest: hour, store });
    await pollLines(b.ctx, now + 15 * 60e3, FEW);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at });
    expect(b.seen.set[0].filter((e) => e.basis === 'observed').length).toBe(whole.length);
    expect(b.seen.notes).toEqual([undefined]);
  });
  it("Casey: a channel stepping up whose row lands fifteen minutes after another's steps up on its third hour (from the API)", () => {
    const rows = fx('casey-pedestrian-streets.json'), from = Date.parse('2026-12-07T05:00:00Z'), late = '807D3A9480C4', table = countsTable();
    const k: Kept = { counters: { [late]: { st: { state: 'missing', since: from - 12 * H, reason: { code: 'silent', since: from - 12 * H, expected: 300 }, run: 0, at: from } } } };
    const runs: number[] = [];
    for (const h of [6, 7, 8]) {
      const hour = from + (h - 5) * H, upTo = rows.filter((r: any) => Date.parse(r.date) <= hour);
      // first the other channel's row for the hour, then, a poll later, this one's
      judgeCasey({ rows: upTo.filter((r: any) => !(r.dev_netid === late && Date.parse(r.date) === hour)), hour, from, now: hour + H + 13 * 60e3, k, table });
      judgeCasey({ rows: upTo, hour, from, now: hour + H + 28 * 60e3, k, table });
      runs.push(k.counters[late].st!.run);
    }
    expect(runs).toEqual([1, 2, 0]);
    expect(k.counters[late].st!.state).toBe('counted');
  });
  it('pedestrian counters: a counter whose minutes land after the others\' is judged on them (from the hourly table)', () => {
    const cut = fx('com-pedestrian-silent-56.json') as { from: string; sensors: Record<string, (number | null)[]>; locations: any[] };
    const from = Date.parse(cut.from), table = countsTable(), id = '56', k: Kept = { counters: {} };
    // 56 counts again from 9 pm on 11 July (index of that hour in the cut), stepping up
    const nine = Date.parse('2026-07-11T21:00:00+10:00'), i9 = (nine - from) / H;
    k.counters[id] = { st: { state: 'missing', since: nine - 10 * H, reason: { code: 'silent', since: nine - 10 * H, expected: 3000 }, run: 0, at: nine - H } };
    const input = (i: number, with56: boolean) => {
      const at = from + i * H, hour = new Map<number, { total: number; one: number; two: number }>(), alive: { location_id: string; last: string }[] = [];
      for (const [sid, v] of Object.entries(cut.sensors)) {
        if (sid === id && !with56) { alive.push({ location_id: sid, last: new Date(nine - 10 * H).toISOString() }); continue; }
        if (v[i] != null) { hour.set(+sid, { total: v[i]!, one: 0, two: 0 }); alive.push({ location_id: sid, last: new Date(at + 59 * 60e3).toISOString() }); }
      }
      return { locations: cut.locations, alive, quarter: new Map(), hour, q: [at + 45 * 60e3, at + H] as [number, number], h: [at, at + H] as [number, number], now: at + H + 35 * 60e3, k, table, seenFrom: at - 14 * H };
    };
    const runs: number[] = [];
    for (const i of [i9, i9 + 1, i9 + 2]) { judgePedestrians(input(i, false)); judgePedestrians(input(i, true)); runs.push(k.counters[id].st!.run); }
    expect(cut.sensors[id].slice(i9, i9 + 3).every((v) => v != null && v > 0)).toBe(true);
    expect(runs).toEqual([1, 2, 0]);
    expect(k.counters[id].st!.state).toBe('counted');
  });
});

describe('6. a feed that was only late', () => {
  const T0 = Date.parse('2026-12-07T00:00:00Z');
  const ok = (at: number): Verdict => ({ at, says: 'qualifies' });
  const low = (at: number): Verdict => ({ at, says: 'fails', state: 'impaired', since: at, reason: { code: 'low', at, share: 0.05 } });
  const stale = (at: number, since: number): Verdict => ({ at, says: 'fails', state: 'missing', since, reason: { code: 'stale', since } });
  it('steps up at its first whole hour', () => {
    const down = replay([ok(T0), stale(T0 + 2 * H, T0 + H), stale(T0 + 3 * H, T0 + H)])!;
    expect(down).toMatchObject({ state: 'missing', since: T0 + H, late: true });
    expect(step(down, ok(T0 + 4 * H))).toMatchObject({ state: 'counted', run: 0 });
    expect(step(down, ok(T0 + 4 * H)).late).toBeUndefined();
    // an hour that falls short does not end its lateness, nor step it up
    expect(step(step(down, { at: T0 + 4 * H, says: 'short' }), ok(T0 + 5 * H)).state).toBe('counted');
  });
  it('keeps the run of three for counts that were wrong, before or after it went quiet', () => {
    const wrong = replay([ok(T0), low(T0 + H), stale(T0 + 3 * H, T0 + 2 * H)])!;
    expect(wrong).toMatchObject({ state: 'impaired', since: T0 + H, reason: { code: 'stale' } });
    expect(wrong.late).toBeUndefined();
    expect(replay([ok(T0 + 4 * H), ok(T0 + 5 * H)], wrong)!.state).toBe('impaired');
    expect(replay([ok(T0 + 4 * H), ok(T0 + 5 * H), ok(T0 + 6 * H)], wrong)!.state).toBe('counted');
    const thenWrong = replay([ok(T0), stale(T0 + 2 * H, T0 + H), low(T0 + 3 * H)])!;
    expect(thenWrong.late).toBeUndefined();
    expect(step(thenWrong, ok(T0 + 4 * H)).state).toBe('impaired');
  });
});

describe.runIf(MEL)('6. a late feed, through the adapters', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  it('count lines: three hours behind, every line shows its usual; at the first whole hour after, every line counts again (from the API)', async () => {
    const at = Date.parse('2026-11-16T08:00:00Z'), store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: at - 5 * H }, counters: {} }]]);
    const a = linesCtx({ newest: '2026-11-16T04:00:00+00:00', store });
    await pollLines(a.ctx, at + H + 72 * 60e3, FEW);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', since: at - 3 * H, late: true });
    expect(a.seen.set[0].every((e) => e.basis === 'estimated')).toBe(true);
    const b = linesCtx({ rows: fx('com-transport-activity-counts-before.json'), newest: '2026-11-16T08:00:00+00:00', store });
    await pollLines(b.ctx, at + H + 87 * 60e3, FEW);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at });
    expect(b.seen.set[0].filter((e) => e.basis === 'observed')).toHaveLength(8);
    expect(b.seen.notes).toEqual([undefined]);
  });
  // the second review, finding 2: an empty list is the portal's answer (nothing new); a body without one is a failed request
  it('a reply that is not a list fails the poll and leaves the standings as they were', async () => {
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: 0 }, counters: {} }]]);
    const a = linesCtx({ store });
    a.ctx.json = async () => ({ error: 'busy' });
    await expect(pollLines(a.ctx, Date.parse('2026-12-07T10:12:00Z'))).rejects.toThrow(/no list/);
    expect(store.get('quality')).toEqual({ feed: { state: 'counted', run: 0, at: 0 }, counters: {} });
  });
});

describe.runIf(MEL)('7. nothing observed without a row for the hour it speaks of', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const table = countsTable(), at = Date.parse('2026-11-16T08:00:00Z'), places = linePlaces(text('com-transport-activity-counts-archive.csv'));
  const whole = fx('com-transport-activity-counts-before.json'), alive = fx('com-transport-activity-counts-alive.json');
  const input = (rows: any[], t = table): CountLinesInput => ({ rows, alive, places, table: t, hour: [at, at + H], now: at + H + 72 * 60e3 });
  it('shows a counted line with no row this hour as its usual, its counts null, and says so (from the API)', () => {
    const k: Kept = { counters: {} }, list = judgeLines({ ...input(whole.filter((r: any) => r.countlineid !== '56066')), k, rule: FEW });
    expect(k.feed!.state).toBe('counted');
    const e = list.find((x) => x.id.endsWith(':56066'))!;
    expect(e.basis).toBe('estimated');
    expect(e.props.status).toMatch(/^The usual for this hour, the mean of \d+( to \d+)? (weekdays|Saturdays|Sundays)\. No count for this hour\.$/);
    expect(e.props.quality).toMatchObject({ state: 'missing', feed: { state: 'counted' } });
    for (const m of [(e.props.quality as CounterQuality).walk, (e.props.quality as CounterQuality).ride]) if (m) expect(m[0]).toBeNull();
    expect((e.props.readings as { name: string }[]).every((r) => r.name.startsWith('Usual'))).toBe(true);
  });
  it('leaves such a line off the map where it has no usual for the hour', () => {
    const t = new Map([...table].filter(([id]) => !id.includes(':56066:')));
    const list = judgeLines({ ...input(whole.filter((r: any) => r.countlineid !== '56066'), t), k: { counters: {} } });
    expect(list.find((x) => x.id.endsWith(':56066'))).toBeUndefined();
  });
  it('holds through every hour of the afternoon of the fall, line by line (from the archive)', () => {
    const fall = archiveHours(text('count-lines-fall.csv')), pl = new Map<string, LinePlace>(Object.entries(fx('count-lines-places.json') as Record<string, [number, number, string]>).map(([id, [lat, lon, name]]) => [id, { lat, lon, name }]));
    let observed = 0, hours = 0;
    replayLines(fall, pl, table, undefined, Infinity, (t, k, i) => {
      if (!i) return;
      hours++;
      const rows = new Set(i.rows.map((r: any) => String(r.countlineid)));
      for (const e of judgeLines({ ...i, now: t + H + 72 * 60e3, k: structuredClone(k) })) if (e.basis === 'observed') { observed++; expect(rows.has(e.id.split(':')[1])).toBe(true); }
    });
    expect(hours).toBe(5);
    expect(observed).toBeGreaterThan(300);
  });
  it('holds for the pedestrian counters through a day and a night, and leaves out a quarter with no minute in it (from the hourly table)', () => {
    const cut = fx('com-pedestrian-silent-56.json') as { from: string; sensors: Record<string, (number | null)[]>; locations: any[] };
    const from = Date.parse(cut.from), n = cut.sensors['56'].length, k: Kept = { counters: {} };
    let observed = 0, noCount = 0;
    for (let i = 10; i < n; i++) {
      const t = from + i * H, hour = new Map<number, { total: number; one: number; two: number }>(), alive: { location_id: string; last: string }[] = [];
      for (const [id, v] of Object.entries(cut.sensors)) {
        if (v[i] != null) hour.set(+id, { total: v[i]!, one: 0, two: 0 });
        let j = i; while (j >= 0 && j > i - 16 && v[j] == null) j--;
        if (j >= 0 && j > i - 16) alive.push({ location_id: id, last: new Date(from + j * H + 59 * 60e3).toISOString() });
      }
      for (const e of judgePedestrians({ locations: cut.locations, alive, quarter: new Map(), hour, q: [t + H, t + H + 15 * 60e3], h: [t, t + H], now: t + H + 35 * 60e3, k, table, seenFrom: Math.max(from, t - 14 * H) })) {
        const id = +e.id.split(':')[1];
        if (e.basis === 'observed') {
          observed++; expect(hour.has(id)).toBe(true);
          // no minute in the quarter: the quarter's readings are left out, not shown as 0
          expect((e.props.readings as { name: string }[]).map((r) => r.name).every((x) => !/^Heading|^One way|^Other way/.test(x))).toBe(true);
        } else if ((e.props.quality as CounterQuality).why === 'No count for this hour.') noCount++;
      }
    }
    expect(observed).toBeGreaterThan(1000);
    expect(noCount).toBeGreaterThan(0);
  });
});

describe('4. the words while a standing steps up again', () => {
  const FALL = Date.parse('2026-11-18T14:00:00+11:00'), ten = Date.parse('2026-12-03T10:00:00+11:00');
  const low: Verdict = { at: FALL, says: 'fails', state: 'impaired', since: FALL, reason: { code: 'low', at: FALL, share: 0.089 } };
  const ok = (at: number): Verdict => ({ at, says: 'qualifies' });
  it('say since when it has counted again, once, and no longer why it stepped down', () => {
    const s = replay([low, ok(ten), ok(ten + H)])!;
    expect(s).toMatchObject({ state: 'impaired', run: 2, back: ten });
    expect(standingWords(s, ten + 2 * H)).toBe('Impaired from 2 pm on 18 November; recovering since 10 am.');
    expect(standingWords(s, ten + 2 * H, undefined, LINES.name)).toBe("The City of Melbourne's count lines were impaired from 2 pm on 18 November and have been recovering since 10 am.");
    expect(feedNote(s, ten + 2 * H, LINES.rest)).toBe(`Impaired from 2 pm on 18 November; recovering since 10 am. ${LINES.rest}`);
    const silent: Verdict = { at: ten - 10 * H, says: 'fails', state: 'missing', since: ten - 10 * H, reason: { code: 'silent', since: ten - 10 * H, expected: 4368 } };
    expect(standingWords(replay([silent, ok(ten)]), ten + H)).toBe('Missing from 12 am; counting again since 10 am.');
  });
  it('say the newest hour that fell short, impaired, in place of an older reason', () => {
    const short = judgeFeed({ at: ten, counted: 30, usual: 100 });
    expect(short).toEqual({ at: ten, says: 'short', share: 0.3 });
    const s = replay([low, short])!;
    expect(s).toMatchObject({ state: 'impaired', since: FALL, run: 0, reason: { code: 'short', at: ten, share: 0.3 } });
    expect(standingWords(s, ten + H)).toBe('Impaired since 2 pm on 18 November: the hour from 10 am held 30% of the usual count.');
    // a feed missing after counts that were wrong, whose counts come again too few, is impaired, not missing
    const stale: Verdict = { at: FALL + 5 * H, says: 'fails', state: 'missing', since: FALL + 4 * H, reason: { code: 'stale', since: FALL + 4 * H } };
    expect(replay([low, stale, { ...short, at: FALL + 6 * H }])).toMatchObject({ state: 'impaired', reason: { code: 'short' } });
  });
  it('end where a feed that was only late comes back too quiet to tell: it is counted', () => {
    const stale: Verdict = { at: ten + H, says: 'fails', state: 'missing', since: ten, reason: { code: 'stale', since: ten } };
    const late = replay([ok(ten - H), stale])!;
    expect(standingWords(late, ten + 2 * H)).toBe('Missing since 10 am.');
    expect(step(late, { at: ten + 2 * H, says: 'holds' })).toMatchObject({ state: 'counted' });
  });
  it('are written once, beside the usual, on a counter shown as its usual while its feed steps up', () => {
    const s = replay([low, ok(ten)])!;
    const q: CounterQuality = { state: 'impaired', since: FALL, why: standingWords(s, ten + H), feed: { id: LINES.id, name: LINES.name, state: 'impaired', since: FALL, why: standingWords(s, ten + H) } };
    const e = usualEntity({ id: 'x', kind: 'sensor', source: LINES.id, basis: 'observed', label: 'Count line', lat: 0, lon: 0, t: ten + H, props: {} } as Entity, [['Usual walking, weekdays 10–11 am', 120, 41]], q, { name: LINES.name, st: s }, ten + H, ten);
    expect(e.props.status).toBe("The usual for this hour, the mean of 41 weekdays. The City of Melbourne's count lines were impaired from 2 pm on 18 November and have been recovering since 10 am.");
  });
});

describe.runIf(MEL)('4. the words on counter 56 as it counts again, 11 July 2026 (from the hourly table)', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const cut = fx('com-pedestrian-silent-56.json') as { from: string; sensors: Record<string, (number | null)[]>; locations: any[] };
  const from = Date.parse(cut.from), table = countsTable(), k: Kept = { counters: {} }, status: Record<number, string> = {};
  const t = (h: number) => Date.parse(`2026-07-11T${String(h).padStart(2, '0')}:00:00+10:00`);
  for (let i = 10; i < cut.sensors['56'].length; i++) {
    const at = from + i * H, hour = new Map<number, { total: number; one: number; two: number }>(), alive: { location_id: string; last: string }[] = [];
    for (const [id, v] of Object.entries(cut.sensors)) {
      if (v[i] != null) hour.set(+id, { total: v[i]!, one: 0, two: 0 });
      let j = i; while (j >= 0 && j > i - 16 && v[j] == null) j--;
      if (j >= 0 && j > i - 16) alive.push({ location_id: id, last: new Date(from + j * H + 59 * 60e3).toISOString() });
    }
    // each hour whole, as the hourly table holds it
    const e = judgePedestrians({ locations: cut.locations, alive, quarter: new Map(), hour, q: [at + 45 * 60e3, at + H], h: [at, at + H], now: at + H + 35 * 60e3, k, table, seenFrom: Math.max(from, at - 14 * H), whole: true }).find((x) => x.id === 'com-pedestrian-past-hour:56');
    status[at] = String(e?.props.status ?? '');
  }
  it('says it is missing while it sends nothing, and counting again once it counts, until it steps up', () => {
    expect(status[t(20)]).toMatch(/Missing: no count since 11 am, a span that usually sees about [\d,]+ people\.$/);
    expect(status[t(21)]).toBe("The usual for this hour, the mean of 48 Saturdays. Missing from 11 am; counting again since 9 pm.");
    expect(status[t(22)]).toBe("The usual for this hour, the mean of 48 Saturdays. Missing from 11 am; counting again since 9 pm.");
    expect(status[t(23)]).toMatch(/^Counted by the minute/);
  });
});

describe('5. a feed of a few counters is not judged by its share', () => {
  const at = Date.parse('2026-12-07T02:00:00Z');
  it('holds whatever its share while fewer than ten counters with a usual sum into it', () => {
    expect(judgeFeed({ at, counted: 16, usual: 154, n: 2 }).says).toBe('holds');
    expect(judgeFeed({ at, counted: 16, usual: 154, n: 9 }).says).toBe('holds');
    expect(judgeFeed({ at, counted: 16, usual: 154, n: 10 })).toMatchObject({ says: 'fails', state: 'impaired' });
    // a feed whose hour does not say how many counters it sums is judged as before
    expect(judgeFeed({ at, counted: 16, usual: 154 })).toMatchObject({ says: 'fails' });
  });
});

describe.runIf(MEL)("5. Casey's street counters through a night of 23 and 24 August 2026 (casey-pedestrian-night.json, from the portal)", () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  const rows = fx('casey-pedestrian-night.json'), table = countsTable(), from = Date.parse('2026-08-23T10:00:00Z');
  const k: Kept = { counters: {} }, feed: string[] = [], down = new Set<string>();
  for (let hour = from; hour <= Date.parse('2026-08-24T00:00:00Z'); hour += H) {
    judgeCasey({ rows: rows.filter((r: any) => Date.parse(r.date) <= hour), hour, from, now: hour + H + 15 * 60e3, k, table });
    feed.push(k.feed!.state);
    for (const [id, c] of Object.entries(k.counters)) if (c.st && c.st.state !== 'counted') down.add(id);
  }
  it('keeps the feed counted through the night its share fell to 5% with eight or nine channels counting', () => {
    const midnight = rows.filter((r: any) => r.date === '2026-08-23T14:00:00+00:00' && r.dev_label === 'Active');
    expect(midnight.length).toBeGreaterThanOrEqual(8);
    expect(feed.every((s) => s === 'counted')).toBe(true);
  });
  it('leaves each channel to the counter rule, which steps down only a channel silent through a busy span', () => {
    for (const id of down) expect(k.counters[id].st!.reason!.code).toMatch(/silent|nobody|stuck/);
  });
});

describe('8. the lower findings', () => {
  afterEach(() => { vi.useRealTimers(); vi.doUnmock('node:fs'); vi.resetModules(); });
  const now = Date.parse('2026-12-07T10:12:00Z');

  it('a. forgets a kept hour dated in the future, so that the hours after it are judged', () => {
    const k = sound({ feed: { state: 'counted', run: 0, at: now + 3 * 24 * H, was: { says: 'qualifies' } }, counters: { a: { st: { state: 'counted', run: 0, at: now + 24 * H }, hours: [{ at: now - 2 * H, n: 4 }, { at: now + 24 * H, n: 9 }] } } }, now);
    expect(k.feed).toEqual({ state: 'counted', run: 0 });
    expect(step(k.feed, judgeFeed({ at: now - H, counted: 5, usual: 100, n: 20 }))).toMatchObject({ state: 'impaired', at: now - H });
    expect(k.counters.a.hours).toEqual([{ at: now - 2 * H, n: 4 }]);
  });
  it('a. keeps when a run of failed polls began (the seventh review, 1), and forgets one dated after now', () => {
    const k = sound({ counters: {}, lesser: now - 4 * MIN, left: { a: now - 3 * MIN, b: now + MIN, c: 'x' }, empty: now - 2 * MIN }, now);
    expect(k).toEqual({ counters: {}, lesser: now - 4 * MIN, left: { a: now - 3 * MIN } });
    expect(sound({ counters: {}, lesser: now + MIN, left: { b: now + MIN } }, now)).toEqual({ counters: {} });
  });
  it.runIf(MEL)('a. count lines: asks for the newest hour that has ended', async () => {
    const a = linesCtx({ store: new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0 }, counters: {} }]]) });
    await pollLines(a.ctx, now, FEW);
    expect(a.seen.urls[0]).toContain(`datetime <= date'${new Date(now - H).toISOString().replace('.000', '')}'`);
  });
  it.runIf(MEL)("a. Casey: a row dated in the future moves nothing (casey-pedestrian-night.json, from the portal)", async () => {
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(Date.parse('2026-08-24T01:20:00Z'));
    const adapters = (await import('../server/src/adapters/roads/melbourne-counts.ts')).default as any[];
    const casey = adapters.find((x) => x.id === 'casey-pedestrian-hourly');
    const rows = fx('casey-pedestrian-night.json'), ahead = { ...rows.find((r: any) => r.dev_label === 'Active'), date: '2026-08-27T00:00:00+00:00', val_calibrated: 50 };
    const store = new Map<string, unknown>();
    const ctx = { json: async (u: string) => (decodeURIComponent(u).includes('avg(val_calibrated)') || decodeURIComponent(u).includes('max(date)') ? [] : [...rows, ahead]), setEntities: () => {}, log: () => {}, note: () => {},
      cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) };
    await casey.poll(ctx);
    expect((store.get('quality') as Kept).feed!.at).toBe(Date.parse('2026-08-24T00:00:00Z'));
  });
  // Casey's rows dated at the start of their hour: one of the hour under way is part-counted, and is none yet, as the count
  // lines ask for none (the thirteenth review, 1)
  const caseyAt = async (rows: any[], last: any[] = []) => {
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(Date.parse('2026-08-24T01:20:00Z'));
    vi.resetModules();
    const adapters = (await import('../server/src/adapters/roads/melbourne-counts.ts')).default as any[];
    const casey = adapters.find((x) => x.id === 'casey-pedestrian-hourly'), store = new Map<string, unknown>(), shown: Entity[][] = [];
    const ctx = { json: async (u: string) => (decodeURIComponent(u).includes('avg(val_calibrated)') ? [] : decodeURIComponent(u).includes('max(date)') ? last : rows), setEntities: (l: Entity[]) => shown.push(l), log: () => {}, note: () => {},
      cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) };
    await casey.poll(ctx);
    return { k: store.get('quality') as Kept, shown: shown.at(-1)! };
  };
  it.runIf(MEL)("a. Casey: a row of the hour under way moves nothing and is not shown (casey-pedestrian-night.json, from the portal, at 1:20 am UTC)", async () => {
    const rows = fx('casey-pedestrian-night.json'), r = rows.find((x: any) => x.dev_label === 'Active');
    const { k, shown } = await caseyAt([...rows, { ...r, date: '2026-08-24T01:00:00+00:00', val_calibrated: 3 }]);
    expect(k.feed!.at).toBe(Date.parse('2026-08-24T00:00:00Z'));
    expect(k.newest).toBe(Date.parse('2026-08-24T01:00:00Z'));
    const counted = shown.filter((e) => e.basis === 'observed');
    expect(counted.length).toBeGreaterThan(0);
    // each count shown is of an hour that has ended (an entity's time is its hour's end)
    for (const e of counted) expect(e.t).toBeLessThanOrEqual(Date.parse('2026-08-24T01:00:00Z'));
  });
  it.runIf(MEL)("a. Casey: a server that has never seen a count takes when the newest came from the channels' newest Active rows of hours that have ended", async () => {
    const rows = fx('casey-pedestrian-night.json').map((x: any) => ({ ...x, dev_label: 'Offline' })), [a, b] = [...new Set(rows.map((x: any) => x.dev_netid))];
    const { k } = await caseyAt(rows, [{ dev_netid: a, last: '2026-08-24T01:00:00+00:00' }, { dev_netid: b, last: '2026-08-23T23:00:00+00:00' }]);
    expect(k.newest).toBe(Date.parse('2026-08-24T00:00:00Z'));
  });
  it.runIf(MEL)('a. pedestrian counters: a minute dated in the future moves nothing', async () => {
    const t = Date.parse('2026-07-11T10:40:00Z');
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(t);
    const adapters = (await import('../server/src/adapters/roads/melbourne-sensors.ts')).default as any[];
    const ped = adapters.find((x) => x.id === 'com-pedestrian-past-hour');
    const cut = fx('com-pedestrian-silent-56.json'), store = new Map<string, unknown>();
    const alive = [{ location_id: '3', last: new Date(t - 40 * 60e3).toISOString() }, { location_id: '4', last: new Date(t + 3 * 24 * H).toISOString() }];
    // the hour's sum holds a count, so that the hour is judged: an empty one is a failed poll
    const sum = [{ location_id: '3', total_of_directions: 120, direction_1: 60, direction_2: 60 }];
    const ctx = { json: async (u: string) => (u.includes('sensor-locations') ? cut.locations : decodeURIComponent(u).includes('max(sensing_datetime)') ? alive : decodeURIComponent(u).includes('sensing_datetime >= date') ? sum : []), setEntities: () => {}, log: () => {}, note: () => {},
      cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) };
    await ped.poll(ctx);
    const k = store.get('quality') as Kept;
    expect(k.feed!.at).toBeLessThan(t);
    // the counter whose minute is dated ahead is taken as seen, at the table's newest minute
    expect(k.counters['4']?.st?.state).not.toBe('missing');
  });

  it.runIf(MEL)("b. keeps yesterday's places when the archive's host is down after midnight, and asks again an hour later", async () => {
    vi.resetModules();
    const m = await import('../server/src/adapters/roads/melbourne-counts.ts');
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0 }, counters: {} }]]);
    const day1 = Date.parse('2026-12-09T10:12:00Z');
    const a = linesCtx({ newest: '2026-12-09T08:00:00+00:00', store });
    await m.pollLines(a.ctx, day1, FEW);
    expect(a.seen.downloads).toBe(1);
    let down = true;
    const day2 = Date.parse('2026-12-09T13:30:00Z');   // half past midnight on the 10th
    const b = linesCtx({ newest: '2026-12-09T11:00:00+00:00', store, archive: () => { if (down) throw new Error('HTTP 502'); return text('com-transport-activity-counts-archive.csv'); } });
    await m.pollLines(b.ctx, day2, FEW);
    expect(b.seen.set).toHaveLength(1);
    expect(b.seen.set[0].length).toBeGreaterThan(5);
    expect(b.seen.logs.some((l) => /archive unread, the lines' places kept from 2026-12-09: HTTP 502/.test(l))).toBe(true);
    // this month's file and last month's were both asked for
    const tried = b.seen.downloads;
    expect(tried).toBe(2);
    await m.pollLines(b.ctx, day2 + 15 * 60e3, FEW);
    expect(b.seen.downloads).toBe(tried);
    down = false;
    await m.pollLines(b.ctx, day2 + H, FEW);
    expect(b.seen.downloads).toBe(tried + 1);
    await m.pollLines(b.ctx, day2 + H + 15 * 60e3, FEW);
    expect(b.seen.downloads).toBe(tried + 1);
  });
  it.runIf(MEL)('c. keeps a line on the map that the newest archive no longer places, and keeps the places in the store for a restart', async () => {
    vi.resetModules();
    let m = await import('../server/src/adapters/roads/melbourne-counts.ts');
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0 }, counters: {} }]]);
    const whole = text('com-transport-activity-counts-archive.csv'), without = whole.split('\n').filter((l) => !l.startsWith('57885,')).join('\n');
    const a = linesCtx({ newest: '2026-12-09T08:00:00+00:00', store });
    await m.pollLines(a.ctx, Date.parse('2026-12-09T10:12:00Z'), FEW);
    const b = linesCtx({ newest: '2026-12-10T08:00:00+00:00', store, archive: () => without });
    await m.pollLines(b.ctx, Date.parse('2026-12-10T10:12:00Z'), FEW);
    expect(b.seen.downloads).toBe(1);
    expect(b.seen.set[0].some((e) => e.id === 'com-transport-activity-counts:57885')).toBe(true);
    expect((store.get('places') as [string, LinePlace][]).some(([id]) => id === '57885')).toBe(true);
    // a process started afresh while the archive's host is down places the lines from the store
    vi.resetModules();
    m = await import('../server/src/adapters/roads/melbourne-counts.ts');
    const c = linesCtx({ newest: '2026-12-11T08:00:00+00:00', store, archive: () => { throw new Error('HTTP 502'); } });
    await m.pollLines(c.ctx, Date.parse('2026-12-11T10:12:00Z'), FEW);
    expect(c.seen.set[0].some((e) => e.id === 'com-transport-activity-counts:57885')).toBe(true);
    expect(c.seen.logs.some((l) => /from the store/.test(l))).toBe(true);
  });
  it.runIf(MEL)('c. a server starting cold with the archive down fails the poll, as it has nothing to place the lines by', async () => {
    vi.resetModules();
    const m = await import('../server/src/adapters/roads/melbourne-counts.ts');
    const a = linesCtx({ archive: () => { throw new Error('HTTP 502'); } });
    await expect(m.pollLines(a.ctx, now, FEW)).rejects.toThrow(/502/);
  });

  it('d. fails the poll, and says why, when the counts table cannot be read', async () => {
    vi.resetModules();
    vi.doMock('node:fs', async (orig) => {
      const fs = await orig<typeof import('node:fs')>();
      return { ...fs, readFileSync: ((p: any, ...r: any[]) => (String(p).endsWith('counts.json') ? '{"sites": []}' : (fs.readFileSync as any)(p, ...r))) as typeof fs.readFileSync };
    });
    const q = await import('../server/src/adapters/roads/_quality.ts');
    expect(() => q.countsTable()).toThrow('counts table unreadable: no sites');
  });

  it('e. keeps only what is a standing, and judges on without a throw or NaN', () => {
    const bad = { feed: { state: 'bogus' }, counters: { a: null, b: { st: { state: 'impaired' } }, c: { st: { state: 'counted', run: 'x', at: 'y' }, hours: [{ at: 'x' }, { at: now - H, n: 2 }, { at: now, n: 'many' }, null] }, d: 7 } };
    const k = kept({ cacheGet: () => bad } as any, now);
    expect(k.feed).toBeUndefined();
    expect(Object.keys(k.counters).sort()).toEqual(['b', 'c']);
    expect(k.counters.b).toEqual({});
    expect(k.counters.c).toEqual({ st: { state: 'counted', run: 0 }, hours: [{ at: now - H, n: 2 }] });
    const s = step(k.counters.c.st, judgeCounter([...k.counters.c.hours!, { at: now, n: 3, usual: 10 }]));
    expect(s).toMatchObject({ state: 'counted', run: 0, at: now });
    expect(kept({ cacheGet: () => 'nonsense' } as any, now)).toEqual({ counters: {} });
    expect(kept({ cacheGet: () => { throw new Error('locked'); } } as any, now)).toEqual({ counters: {} });
  });

  it("f. Casey's usual takes the same clock hour each week before, across a change of the clock", () => {
    // 10 am on Monday 5 October 2026, the day after the clocks went forward: a week before was 10 am, an hour more than 7 × 24 h earlier
    const t = Date.parse('2026-10-05T10:00:00+11:00');
    expect(sameHourBefore(t, 7)).toBe(Date.parse('2026-09-28T10:00:00+10:00'));
    expect(sameHourBefore(t, 14)).toBe(Date.parse('2026-09-21T10:00:00+10:00'));
    // and back, after they went back on 5 April 2026
    const u = Date.parse('2026-04-06T10:00:00+10:00');
    expect(sameHourBefore(u, 7)).toBe(Date.parse('2026-03-30T10:00:00+11:00'));
    // within one offset, a week is 7 × 24 h
    const w = Date.parse('2026-12-07T10:00:00+11:00');
    for (let i = 1; i <= 8; i++) expect(sameHourBefore(w, 7 * i)).toBe(w - i * 7 * 24 * H);
    expect(weeksBefore(t)).toContain("date = date'2026-09-28T00:00:00Z'");
    // an hour the clock skipped a week before (2 am on 4 October) gives an hour near it, and never throws
    expect(Math.abs(sameHourBefore(Date.parse('2026-10-11T02:00:00+11:00'), 7) - Date.parse('2026-10-04T02:00:00+10:00'))).toBeLessThanOrEqual(H);
  });

  it('g. says how many days lie behind a mean, not a span the table does not have', () => {
    const mon = Date.parse('2026-12-07T10:00:00+11:00'), sat = Date.parse('2026-12-05T10:00:00+11:00');
    expect(meanWords([41], mon)).toBe('the mean of 41 weekdays');
    expect(meanWords([41, 12, undefined], mon)).toBe('the mean of 12 to 41 weekdays');
    expect(meanWords([9], sat)).toBe('the mean of 9 Saturdays');
    expect(meanWords([undefined], mon)).toBe('');
  });
  it.runIf(MEL)("g. a line's words name the days behind its usual (from the API)", async () => {
    // the hour is the fall's, a tenth of the usual: the feed is left unjudged here, so that the line shows its count
    const a = linesCtx({ store: new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0 }, counters: {} }]]) });
    await pollLines(a.ctx, now, { ...RULE, feedCounters: Infinity });
    const e = a.seen.set[0].find((x) => x.id === 'com-transport-activity-counts:57885')!;
    expect(e.basis).toBe('observed');
    const site = countsTable().get('com-transport-activity-counts:57885:walk')!;
    expect(e.props.status).toMatch(new RegExp(`no images are kept\\. The usual is the mean of (${site.days[0]}|\\d+ to \\d+) weekdays\\.$`));
  });

  it.runIf(MEL)("h. a feed gone quiet shows its usual as of its newest count, so the newest observation does not move, and says it is late (from the API)", async () => {
    const at = Date.parse('2026-11-16T08:00:00Z'), store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: at - 5 * H }, counters: {} }]]);
    const a = linesCtx({ newest: '2026-11-16T04:00:00+00:00', store });
    await pollLines(a.ctx, at + H + 72 * 60e3, FEW);
    expect(a.seen.set[0].length).toBeGreaterThan(5);
    expect(Math.max(...a.seen.set[0].map((e) => e.t))).toBe(at - 3 * H);
    // nothing since the end of the newest hour, 3 to 4 pm
    expect(a.seen.notes[0]).toBe(`Missing since 4 pm. ${LINES.late}`);
  });
});

// The second review of 8 December (docs/active-travel/handoff-quality.md, "The second review of 8 December")

describe('II.4. a stored reason without its numbers starts its standing afresh', () => {
  const now = Date.parse('2026-12-07T10:12:00Z');
  it('drops a standing whose reason lacks what its words need, so that no poll throws on it', () => {
    const k = sound({ feed: { state: 'impaired', since: now - 9 * H, run: 0, reason: { code: 'low' } }, counters: {
      a: { st: { state: 'missing', since: now - 5 * H, run: 0, reason: { code: 'silent', expected: 400 } } },
      b: { st: { state: 'impaired', since: now - 5 * H, run: 0, reason: { code: 'stuck', since: now - 5 * H, hours: 5 } } },
      c: { st: { state: 'impaired', since: now - 5 * H, run: 0, reason: { code: 'stuck', since: now - 5 * H, value: 44, hours: 5 } } },
      d: { st: { state: 'missing', since: now - 5 * H, run: 0, reason: { code: 'stale', since: 'yesterday' } } },
      e: { st: { state: 'missing', run: 0, reason: { code: 'stale' } } },
    } }, now);
    expect(k.feed).toBeUndefined();
    expect(k.counters.a.st).toBeUndefined();
    expect(k.counters.b.st).toBeUndefined();
    expect(k.counters.d.st).toBeUndefined();
    expect(standingWords(k.counters.c.st, now)).toBe('Impaired: 44 counted in each of 5 hours since 4:12 pm.');
    expect(standingWords(k.counters.e.st, now)).toBe('Missing.');
    // what was dropped is judged afresh, as a counter first seen
    expect(step(k.counters.a.st, { at: now, says: 'qualifies' })).toMatchObject({ state: 'counted' });
  });
});

/** The City's per-minute pedestrian table, played from `com-pedestrian-silent-56.json` (from the hourly table): each hour's
 *  count spread over its minutes, the table about 36 minutes behind `now`, stopping after 7:59 pm on 11 July 2026 and coming
 *  back at 2 am on the 12th, with the minutes between lost (`lost`) or filled in. Answers the adapter's queries as the portal
 *  does: the newest minute of each counter, sums over a span, the sensor list. */
function pedestrianTable(o: { lost: boolean; empty?: (now: number) => boolean; away?: boolean; lag?: number }) {
  const cut = fx('com-pedestrian-silent-56.json') as { from: string; sensors: Record<string, (number | null)[]>; locations: any[] };
  const from = Date.parse(cut.from), M = 60e3, [stop, back] = o.away === false ? [Infinity, Infinity] : [Date.parse('2026-07-11T20:00:00+10:00'), Date.parse('2026-07-12T02:00:00+10:00')];
  const newest = (now: number) => { const n = Math.floor((now - (o.lag ?? 36) * M) / M) * M; return n >= stop && n < back ? stop : n; };
  const shown = (t: number, now: number) => t < newest(now) && !(o.lost && t >= stop && t < back);
  return (now: number) => async (url: string) => {
    const u = decodeURIComponent(url);
    if (u.includes('sensor-locations')) return cut.locations;
    if (u.includes('monthly-counts-per-hour')) return [];
    if (o.empty?.(now)) return [];
    if (u.includes('max(sensing_datetime)')) {
      return Object.entries(cut.sensors).flatMap(([id, v]) => {
        for (let i = v.length - 1; i >= 0; i--) {
          const t = from + i * H; if (!v[i] || !shown(t, now) || t < newest(now) - 16 * H) continue;
          return [{ location_id: id, last: new Date(Math.min(t + 59 * M, newest(now) - M)).toISOString() }];
        }
        return [];
      });
    }
    const m = /sensing_datetime >= date'([^']+)' and sensing_datetime < date'([^']+)'/.exec(u);
    if (!m) throw new Error(`unexpected ${u}`);
    const a = Date.parse(m[1]), b = Date.parse(m[2]);
    return Object.entries(cut.sensors).flatMap(([id, v]) => {
      let total = 0;
      for (let i = 0; i < v.length; i++) {
        if (!v[i]) continue;
        let minutes = 0; for (let t = from + i * H; t < from + (i + 1) * H; t += M) if (t >= a && t < b && shown(t, now)) minutes++;
        total += (v[i]! * minutes) / 60;
      }
      return total > 0 ? [{ location_id: id, total_of_directions: Math.round(total), direction_1: 0, direction_2: 0 }] : [];
    });
  };
}
/** The pedestrian adapter, fresh, polled at each of `times` on `table`; what the store and the entities said after each. A
 *  poll that fails on an empty answer keeps the list and the words a visitor had, as the runtime does, and `failed` says so;
 *  any other failure throws. */
async function pollPedestrians(table: (now: number) => (url: string) => Promise<any>, times: number[]) {
  vi.resetModules();
  vi.useFakeTimers({ toFake: ['Date'] });
  const ped = ((await import('../server/src/adapters/roads/melbourne-sensors.ts')).default as any[]).find((x) => x.id === 'com-pedestrian-past-hour');
  const store = new Map<string, unknown>(), seen: { at: number; feed?: Standing; observed: number; shown: number; status?: string; note?: string; failed?: string }[] = [];
  let list: Entity[] = [], note: string | undefined, json: (u: string) => Promise<any> = async () => undefined;
  // one context for the process, as the runtime gives an adapter
  const ctx = { json: (u: string) => json(u), setEntities: (l: Entity[]) => { list = l; }, log: () => {}, note: (x?: string) => { note = x; },
    cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) };
  for (const t of times) {
    vi.setSystemTime(t);
    let failed: string | undefined;
    json = table(t);
    try {
      await ped.poll(ctx);
    } catch (e) { failed = (e as Error).message; if (!/answered empty/.test(failed)) throw e; }
    seen.push({ at: t, feed: (store.get('quality') as Kept | undefined)?.feed, observed: list.filter((e) => e.basis === 'observed').length, shown: list.length, status: list[0]?.props.status as string, note, ...(failed ? { failed } : {}) });
  }
  vi.useRealTimers();
  return seen;
}
const july = (h: number, m = 40, d = h < 12 ? 12 : 11) => Date.parse(`2026-07-${d}T${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:00+10:00`);

describe.runIf(MEL)('II.1. a feed that was only late steps up at its first whole hour', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const night = [19, 20, 21, 22, 23, 0, 1, 2, 3, 4].map((h) => july(h));
  it('pedestrian counters: the table away six hours, its lost minutes never filled in: still late on its empty hour, counted on the first that holds counts (com-pedestrian-silent-56.json, from the hourly table)', async () => {
    const seen = await pollPedestrians(pedestrianTable({ lost: true }), night), at = (h: number) => seen[night.indexOf(july(h))];
    expect(at(19).feed).toMatchObject({ state: 'counted' });
    expect(at(22).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale' } });
    expect(at(22).observed).toBe(0);
    // back at 2:04 am: the hour judged, 1 to 2 am, holds nothing; the outage still, not a fault, and a failed poll, which
    // leaves the feed and the list as they were (the fourth review of 8 December, finding 2)
    expect(at(2).failed).toMatch(/the hour's sum answered empty/);
    expect(at(2).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale' } });
    expect(at(2).note).toBe(`Missing since 7:59 pm on 11 July. ${PEDESTRIANS.late}`);
    // 2 to 3 am holds counts: counted at once
    // 80 counters counted between 2 and 3 am; a counter down on its own before the outage waits for its run
    expect(at(3).feed).toMatchObject({ state: 'counted' });
    expect(at(3).observed).toBeGreaterThanOrEqual(75);
    expect(at(3).observed).toBeLessThanOrEqual(80);
    expect(at(4).feed).toMatchObject({ state: 'counted' });
  });
  it('pedestrian counters: with the minutes filled in, counted at the first poll after', async () => {
    const seen = await pollPedestrians(pedestrianTable({ lost: false }), night), at = (h: number) => seen[night.indexOf(july(h))];
    expect(at(1).feed).toMatchObject({ state: 'missing', late: true });
    // 88 counters counted between 1 and 2 am
    expect(at(2).feed).toMatchObject({ state: 'counted' });
    expect(at(2).observed).toBeGreaterThanOrEqual(80);
    expect(at(2).observed).toBeLessThanOrEqual(88);
  });
  it('count lines: a right feed six hours late whose first hour is first seen in part, then the next hour comes: counted at once (from the API)', async () => {
    const at = Date.parse('2026-11-16T08:00:00Z'), whole = fx('com-transport-activity-counts-before.json');
    const store = new Map<string, unknown>([['quality', { feed: { state: 'missing', since: at - 6 * H, run: 0, at: at - 7 * H, late: true, reason: { code: 'stale', since: at - 6 * H } }, counters: {} }]]);
    const a = linesCtx({ rows: whole.filter((r: any) => r.countlineid === '44864' || r.countlineid === '45038'), newest: new Date(at).toISOString(), store });
    await pollLines(a.ctx, at + H + 12 * 60e3, FEW);
    // two lines of eight: a part of an hour, which the six still to come could make sound; still late (the second round took
    // it as it stood, impaired)
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true, at });
    // the next poll: the next hour is the newest, and the first, whole now, is judged again before it
    const b = linesCtx({ rows: whole, newest: new Date(at + H).toISOString(), store });
    await pollLines(b.ctx, at + 2 * H + 12 * 60e3, FEW);
    expect(b.seen.urls.filter((u) => u.includes(`datetime = date'${new Date(at).toISOString().replace('.000', '')}'`))).toHaveLength(1);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at: at + H });
    expect(b.seen.set[0].filter((e) => e.basis === 'observed')).toHaveLength(8);
  });
  it('a late feed catching up is judged on the hours it sends, older than the one that should have come', () => {
    const t = Date.parse('2026-12-07T10:00:00Z');
    let s = step({ state: 'counted', run: 0, at: t }, { at: t + H, says: 'qualifies' });
    s = step(s, staleFeed(t + 5 * H, t + 2 * H));
    s = step(s, staleFeed(t + 6 * H, t + 2 * H));
    expect(s).toEqual({ state: 'missing', since: t + 2 * H, reason: { code: 'stale', since: t + 2 * H }, run: 0, at: t + H, late: true });
    expect(step(s, { at: t + 2 * H, says: 'qualifies' })).toMatchObject({ state: 'counted', at: t + 2 * H });
  });
});

describe('II.3. a look that more rows could worsen does not close the hour, nor step a feed up', () => {
  const t = Date.parse('2026-12-07T08:00:00Z');
  const late: Standing = { state: 'missing', since: t - 30 * H, run: 0, at: t - 31 * H, late: true, reason: { code: 'stale', since: t - 30 * H } };
  it('marks open an hour too few to tell that the counters still to come would make one to judge, and one that qualifies only without them', () => {
    // (too few to tell, `few`, since the third review's finding 3)
    expect(judgeFeed({ at: t, counted: 60, usual: 80, n: 5, more: 2000, moreN: 190 })).toEqual({ at: t, says: 'holds', open: true, few: true });
    expect(judgeFeed({ at: t, counted: 60, usual: 80, n: 5 })).toEqual({ at: t, says: 'holds', few: true });
    expect(judgeFeed({ at: t, counted: 600, usual: 800, n: 20, more: 2000, moreN: 190 })).toEqual({ at: t, says: 'qualifies', open: true });
    expect(judgeFeed({ at: t, counted: 600, usual: 800, n: 20, more: 100, moreN: 5 })).toEqual({ at: t, says: 'qualifies' });
  });
  it('a late feed: an open look leaves it late; the whole hour at a twelfth steps it down', () => {
    let s = step(late, judgeFeed({ at: t, counted: 60, usual: 80, n: 5, more: 2000, moreN: 190 }));
    expect(s).toMatchObject({ state: 'missing', late: true, at: t });
    s = step(s, judgeFeed({ at: t, counted: 170, usual: 2080, n: 195 }));
    expect(s).toMatchObject({ state: 'impaired', reason: { code: 'low', at: t } });
    expect(s.late).toBeUndefined();
  });
  it.runIf(MEL)('count lines: a feed thirty hours unpublished, back at a twelfth, whose first look holds two lines, is never counted (from the API)', async () => {
    // lines last heard thirty-one hours before: none in the day before the hour, every one able to join it
    const store = new Map<string, unknown>([['quality', { feed: late, counters: {} }]]), rule = { ...RULE, feedCounters: 3 };
    const whole = fx('com-transport-activity-counts-hour.json'), alive = fx('com-transport-activity-counts-alive.json').map((a: any) => ({ ...a, last: new Date(t - 31 * H).toISOString() }));
    const a = linesCtx({ rows: whole.filter((r: any) => r.countlineid === '44864' || r.countlineid === '45038'), newest: new Date(t).toISOString(), store });
    const json = a.ctx.json; a.ctx.json = async (u: string) => (decodeURIComponent(u).includes('group_by=countlineid') ? alive : json(u));
    await pollLines(a.ctx, t + H + 12 * 60e3, rule);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true });
    expect(a.seen.set[0].filter((e) => e.basis === 'observed')).toHaveLength(0);
    // five minutes on, every line's row: the hour at 9% of its usual
    const b = linesCtx({ rows: whole, newest: new Date(t).toISOString(), store });
    const jb = b.ctx.json; b.ctx.json = async (u: string) => (decodeURIComponent(u).includes('group_by=countlineid') ? alive : jb(u));
    await pollLines(b.ctx, t + H + 17 * 60e3, rule);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'impaired', reason: { code: 'low', at: t } });
    expect(b.seen.set[0].filter((e) => e.basis === 'observed')).toHaveLength(0);
  });
});

describe.runIf(MEL)('II.2. an empty answer that goes on for ten minutes is counts missing: the feed late, every counter its usual', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Melbourne's lines and counters are off Sydney's map
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  // 8 December 2026's half hour, played on the night of 11 and 12 July (com-pedestrian-silent-56.json, from the hourly table):
  // the per-minute table empty from 1:58 am, holding counters again by 2:43 am, its newest minute 2:04
  const half = (now: number) => now >= july(1, 58) && now < july(2, 40), table = pedestrianTable({ lost: false, away: false, lag: 39, empty: half });
  it('pedestrian counters, a server running: the table empty, the polls fail for ten minutes and the list stays as it was; then every counter shows its usual and the feed says since when; back, counted at once', async () => {
    const times = [july(1, 30), july(1, 45), july(2, 0), july(2, 16), july(2, 30), july(2, 43)], seen = await pollPedestrians(table, times);
    const at = (h: number, m: number) => seen[times.indexOf(july(h, m))];
    expect(at(1, 45)).toMatchObject({ feed: { state: 'counted' } });
    expect(at(1, 45).observed).toBeGreaterThan(80);
    // the first empty answer: a failed poll, the list as it was (the fourth review of 8 December, finding 2)
    expect(at(2, 0).failed).toMatch(/the table answered empty/);
    expect(at(2, 0)).toMatchObject({ feed: { state: 'counted' }, observed: at(1, 45).observed, note: at(1, 45).note });
    for (const [h, m] of [[2, 16], [2, 30]]) {
      expect(at(h, m).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale', since: july(1, 5) } });
      expect(at(h, m).note).toBe(`Missing since 1:05 am. ${PEDESTRIANS.late}`);
      expect(at(h, m).observed).toBe(0);
      expect(at(h, m).shown).toBeGreaterThan(95);
      expect(at(h, m).status).toMatch(/\. The City of Melbourne's pedestrian counters have been missing since 1:05 am\.$/);
    }
    // back: the hour from 1 am is whole in the table, and the feed was only late
    expect(at(2, 43).feed).toMatchObject({ state: 'counted' });
    expect(at(2, 43).observed).toBeGreaterThan(80);
    expect(at(2, 43).note).toBeUndefined();
  });
  it('pedestrian counters, a server started cold while the table is empty: nothing for ten minutes, then every counter shows its usual, missing', async () => {
    const [first, , s] = await pollPedestrians(table, [july(2, 16), july(2, 21), july(2, 26)]);
    expect(first.failed).toMatch(/answered empty/);
    expect(first).toMatchObject({ feed: undefined, shown: 0 });
    expect(s.failed).toBeUndefined();
    expect(s.feed).toEqual({ state: 'missing', run: 0, reason: { code: 'stale' }, late: true });
    expect(s.note).toBe(`Missing. ${PEDESTRIANS.late}`);
    expect(s.observed).toBe(0);
    expect(s.shown).toBeGreaterThan(95);
  });
  it('pedestrian counters: a body that is not a list fails the poll', async () => {
    await expect(pollPedestrians(() => async (u: string) => (u.includes('sensor-locations') ? [] : { error: 'busy' }), [july(2, 16)])).rejects.toThrow(/no list/);
  });
  it("Casey: an empty answer keeps every channel the counts table knows on the map as its usual; a body that is not a list fails (casey-pedestrian-night.json, from the portal)", async () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    const casey = ((await import('../server/src/adapters/roads/melbourne-counts.ts')).default as any[]).find((x) => x.id === 'casey-pedestrian-hourly');
    const night = fx('casey-pedestrian-night.json'), store = new Map<string, unknown>();
    let rows: unknown = night, list: Entity[] = [], note: string | undefined;
    const ctx = { json: async (u: string) => (decodeURIComponent(u).includes('avg(val_calibrated)') || decodeURIComponent(u).includes('max(date)') ? [] : rows),
      setEntities: (l: Entity[]) => { list = l; }, log: () => {}, note: (x?: string) => { note = x; },
      cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))) };
    vi.setSystemTime(Date.parse('2026-08-24T01:20:00Z'));
    await casey.poll(ctx);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted' });
    rows = [];
    vi.setSystemTime(Date.parse('2026-08-24T02:20:00Z'));
    // a failed poll, the list as it was, until the portal has answered empty for ten minutes
    const shown = list;
    await expect(casey.poll(ctx)).rejects.toThrow(/answered empty/);
    expect(list).toBe(shown);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'counted' });
    vi.setSystemTime(Date.parse('2026-08-24T02:30:00Z'));
    await casey.poll(ctx);
    const ids = [...countsTable().keys()].filter((x) => x.startsWith('casey-pedestrian-hourly:'));
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true });
    expect(note).toBe(`Missing since 11 am. ${CASEY_FEED.late}`);
    expect(list.map((e) => e.id).sort()).toEqual(ids.sort());
    expect(list.every((e) => e.basis === 'estimated')).toBe(true);
    rows = { error: 'busy' };
    await expect(casey.poll(ctx)).rejects.toThrow(/no list/);
  });
  it('count lines: an empty answer is the feed late, its lines their usual, since its newest hour (from the API)', async () => {
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0 }, counters: {} }]]);
    const a = linesCtx({ store });
    await pollLines(a.ctx, Date.parse('2026-12-07T10:12:00Z'), { ...RULE, feedCounters: Infinity });
    const b = linesCtx({ store });
    const json = b.ctx.json; b.ctx.json = async (u: string) => (u.includes('order_by=datetime') ? { results: [] } : json(u));
    // a failed poll, until the API has answered empty for ten minutes
    await expect(pollLines(b.ctx, Date.parse('2026-12-07T10:27:00Z'))).rejects.toThrow(/answered empty/);
    expect(b.seen.set).toHaveLength(0);
    await pollLines(b.ctx, Date.parse('2026-12-07T10:37:00Z'));
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: 'missing', late: true, reason: { code: 'stale', since: Date.parse('2026-12-07T09:00:00Z') } });
    expect(b.seen.notes[0]).toBe(`Missing since 8 pm. ${LINES.late}`);
    expect(b.seen.set[0].length).toBeGreaterThan(5);
    expect(b.seen.set[0].every((e) => e.basis === 'estimated')).toBe(true);
  });
});

describe('II.5. the lower findings', () => {
  const FALL = Date.parse('2026-11-18T14:00:00+11:00'), three = Date.parse('2026-12-07T03:00:00+11:00'), ten = Date.parse('2026-12-07T10:00:00+11:00');
  it('a. a feed impaired for weeks that then goes quiet is still impaired, since when it was, and recovers', () => {
    const low: Verdict = { at: FALL, says: 'fails', state: 'impaired', since: FALL, reason: { code: 'low', at: FALL, share: 0.089 } };
    let s = replay([{ at: FALL - H, says: 'qualifies' }, low, staleFeed(three + 2 * H, three)])!;
    expect(s).toMatchObject({ state: 'impaired', since: FALL, reason: { code: 'stale', since: three } });
    expect(standingWords(s, three + 3 * H)).toBe('Impaired since 2 pm on 18 November, and silent since 3 am.');
    expect(standingWords(s, three + 3 * H, undefined, LINES.name)).toBe("The City of Melbourne's count lines have been impaired since 2 pm on 18 November, and silent since 3 am.");
    s = step(s, { at: ten, says: 'qualifies' });
    expect(standingWords(s, ten + H)).toBe('Impaired from 2 pm on 18 November; recovering since 10 am.');
    expect(standingWords(s, ten + H, undefined, LINES.name)).toBe("The City of Melbourne's count lines were impaired from 2 pm on 18 November and have been recovering since 10 am.");
    // what was missing counts again
    expect(standingWords(replay([{ at: three, says: 'qualifies' }], { state: 'missing', since: FALL, run: 0, reason: { code: 'silent', since: FALL, expected: 900 } }), ten)).toBe('Missing from 2 pm on 18 November; counting again since 3 am.');
  });
  it.runIf(MEL)("b. Casey's channels are not judged together by their share, however many report: ten counting one person each at 3 pm hold", () => {
    const table = new Map(countsTable()), ids = [...table.keys()].filter((x) => x.startsWith('casey-pedestrian-hourly:'));
    // a tenth channel given a usual, as a rebuilt table might
    table.set('casey-pedestrian-hourly:807D3A945AD4', { ...table.get(ids[0])!, id: 'casey-pedestrian-hourly:807D3A945AD4' });
    const hour = Date.parse('2026-08-24T05:00:00Z'), rows = [...ids, 'casey-pedestrian-hourly:807D3A945AD4'].map((x, i) => ({
      date: new Date(hour).toISOString(), dev_netid: x.split(':')[1], dev_site: 'Berwick Village', devicename: `Channel ${i}`, dev_label: 'Active', val_calibrated: 1, loc_lat: -38.03, loc_lng: 145.35,
    }));
    const k: Kept = { counters: {} };
    judgeCasey({ rows, hour, from: hour, now: hour + 2 * H, k, table });
    expect(rows).toHaveLength(10);
    expect(k.feed).toMatchObject({ state: 'counted' });
  });
  it.runIf(MEL)("c. a cold start whose month's file cannot be read says so, and that the past is last month's alone", async () => {
    vi.resetModules();
    const m = await import('../server/src/adapters/roads/melbourne-counts.ts');
    const a = linesCtx({ store: null });
    const buffer = a.ctx.buffer; a.ctx.buffer = async (u: string) => { if (u.includes('2026-12.csv.gz')) throw new Error('HTTP 502'); return buffer(u); };
    await m.pollLines(a.ctx, Date.parse('2026-12-07T10:12:00Z'), FEW);
    expect(a.seen.logs).toContain("archive: this month's file unread, 2026-12 (HTTP 502); the past replayed from last month alone, so a fault that began this month is dated from this start");
  });
  it('d. a plain body cut short part way through a row throws, as a gzip cut short does; a whole one is read', async () => {
    const whole = 'a,b\n1,2\n3,4\n';
    const rows: string[][] = [];
    await readCsv(Buffer.from(whole), (f) => { rows.push([...f]); });
    expect(rows).toEqual([['1', '2'], ['3', '4']]);
    await expect(readCsv(Buffer.from(whole.slice(0, -2)), () => {})).rejects.toThrow(/part way through a row/);
    const gz = gzipSync(Buffer.from('a,b\n' + '1,2\n'.repeat(5000)));
    await expect(readCsv(gz.subarray(0, gz.length - 20), () => {})).rejects.toThrow();
  });
});
