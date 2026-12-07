import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { csv, HERE } from '../server/src/core/adapter.ts';
import { CsvRows, readCsv } from '../server/src/adapters/roads/_csvrows.ts';
import { archiveHours, ArchiveRows, linePlaces, pollLines } from '../server/src/adapters/roads/melbourne-counts.ts';
import type { Entity } from '../shared/model.ts';

/** The mending of what the review of 8 December found in workstream Q (docs/active-travel/handoff-quality.md, "The review of
 *  8 December"), one finding at a time. Fixtures marked "from the archive" are cut from the real archives
 *  (tests/fixtures/melbourne/README.md). */
const MEL = HERE.has('melbourne');
const H = 3600e3;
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
