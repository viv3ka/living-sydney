import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { csv } from '../server/src/core/adapter.ts';
import { CsvRows, readCsv } from '../server/src/adapters/roads/_csvrows.ts';
import { archiveHours, ArchiveRows, linePlaces } from '../server/src/adapters/roads/melbourne-counts.ts';

/** The mending of what the review of 8 December found in workstream Q (docs/active-travel/handoff-quality.md, "The review of
 *  8 December"), one finding at a time. Fixtures marked "from the archive" are cut from the real archives
 *  (tests/fixtures/melbourne/README.md). */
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
