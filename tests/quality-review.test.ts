import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { csv, HERE } from '../server/src/core/adapter.ts';
import { CsvRows, readCsv } from '../server/src/adapters/roads/_csvrows.ts';
import { archiveHours, ArchiveRows, judgeCasey, judgeLines, LINES, linePlaces, pollLines, replayLines, type CountLinesInput, type LinePlace } from '../server/src/adapters/roads/melbourne-counts.ts';
import { judgePedestrians } from '../server/src/adapters/roads/melbourne-sensors.ts';
import { countsTable, feedNote, usualEntity, type Kept } from '../server/src/adapters/roads/_quality.ts';
import { judgeFeed, replay, RULE, standingWords, step, type CounterQuality, type Standing, type Verdict } from '../shared/movement/quality.ts';
import type { Entity } from '../shared/model.ts';

/** The mending of what the review of 8 December found in workstream Q (docs/active-travel/handoff-quality.md, "The review of
 *  8 December"), one finding at a time. Fixtures marked "from the archive" are cut from the real archives
 *  (tests/fixtures/melbourne/README.md). */
const MEL = HERE.has('melbourne');
const H = 3600e3;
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
function linesCtx(o: { rows?: any[]; newest?: string; store?: Map<string, unknown> | null; fail?: () => boolean } = {}) {
  const seen = { downloads: 0, set: [] as Entity[][], notes: [] as (string | undefined)[], logs: [] as string[] };
  const store = o.store === undefined ? new Map<string, unknown>() : o.store;
  const ctx = {
    json: async (url: string) => {
      if (url.includes('order_by=datetime')) return { results: [{ datetime: o.newest ?? '2026-12-07T08:00:00+00:00' }] };
      if (o.fail?.()) throw new Error('HTTP 503');
      return url.includes('group_by=countlineid') ? fx('com-transport-activity-counts-alive.json') : o.rows ?? fx('com-transport-activity-counts-hour.json');
    },
    buffer: async () => { seen.downloads++; return Buffer.from(text('com-transport-activity-counts-archive.csv')); },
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
  it('leaves it as it was when the verdict is worse, and says the newer reason when it fails again', () => {
    const counted = replay([ok(T0), ok(T0 + H)])!;
    expect(step(counted, low(T0 + H))).toBe(counted);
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
  it('count lines: a poll that falls while the hour is loading steps the feed down; the whole hour a poll later puts it back (from the API)', async () => {
    const hour = '2026-11-16T08:00:00+00:00', at = Date.parse(hour), now = at + H + 72 * 60e3, whole = fx('com-transport-activity-counts-before.json');
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: at - H }, counters: {} }]]);
    // the first two lines to land are the quietest: 4 people walking, 3 riding
    const a = linesCtx({ rows: whole.filter((r: any) => r.countlineid === '44864' || r.countlineid === '45038'), newest: hour, store });
    await pollLines(a.ctx, now, FEW);
    expect((store.get('quality') as Kept).feed).toMatchObject({ state: expect.stringMatching(/impaired|missing/), since: at });
    expect(a.seen.set[0].every((e) => e.basis === 'estimated')).toBe(true);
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
    expect(wrong).toMatchObject({ state: 'missing', since: T0 + H });
    expect(wrong.late).toBeUndefined();
    expect(replay([ok(T0 + 4 * H), ok(T0 + 5 * H)], wrong)!.state).toBe('missing');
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
  it('an empty reply fails the poll and leaves the standings as they were', async () => {
    const store = new Map<string, unknown>([['quality', { feed: { state: 'counted', run: 0, at: 0 }, counters: {} }]]);
    const a = linesCtx({ store });
    a.ctx.json = async () => ({ results: [] });
    await expect(pollLines(a.ctx, Date.parse('2026-12-07T10:12:00Z'))).rejects.toThrow(/no row/);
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
    expect(e.props.status).toMatch(/^The usual for this hour, the past year's mean\. No count for this hour\.$/);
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
    expect(standingWords(late, ten + 2 * H)).toBe('Missing: nothing since 10 am.');
    expect(step(late, { at: ten + 2 * H, says: 'holds' })).toMatchObject({ state: 'counted' });
  });
  it('are written once, beside the usual, on a counter shown as its usual while its feed steps up', () => {
    const s = replay([low, ok(ten)])!;
    const q: CounterQuality = { state: 'impaired', since: FALL, why: standingWords(s, ten + H), feed: { id: LINES.id, name: LINES.name, state: 'impaired', since: FALL, why: standingWords(s, ten + H) } };
    const e = usualEntity({ id: 'x', kind: 'sensor', source: LINES.id, basis: 'observed', label: 'Count line', lat: 0, lon: 0, t: ten + H, props: {} } as Entity, [['Usual walking, weekdays 10–11 am', 120]], q, { name: LINES.name, st: s }, ten + H);
    expect(e.props.status).toBe("The usual for this hour, the past year's mean. The City of Melbourne's count lines were impaired from 2 pm on 18 November and have been recovering since 10 am.");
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
    const e = judgePedestrians({ locations: cut.locations, alive, quarter: new Map(), hour, q: [at + 45 * 60e3, at + H], h: [at, at + H], now: at + H + 35 * 60e3, k, table, seenFrom: Math.max(from, at - 14 * H) }).find((x) => x.id === 'com-pedestrian-past-hour:56');
    status[at] = String(e?.props.status ?? '');
  }
  it('says it is missing while it sends nothing, and counting again once it counts, until it steps up', () => {
    expect(status[t(20)]).toMatch(/Missing: no count since 11 am, a span that usually sees about [\d,]+ people\.$/);
    expect(status[t(21)]).toBe("The usual for this hour, the past year's mean. Missing from 11 am; counting again since 9 pm.");
    expect(status[t(22)]).toBe("The usual for this hour, the past year's mean. Missing from 11 am; counting again since 9 pm.");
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
