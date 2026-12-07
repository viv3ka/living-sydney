import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { HERE } from '../server/src/core/adapter.ts';
import type { Kept } from '../server/src/adapters/roads/_quality.ts';
import type { Entity } from '../shared/model.ts';

/** The mending of what the third review of 8 December found in workstream Q (docs/active-travel/handoff-quality.md, "The
 *  third review of 8 December"), one finding at a time. Fixtures marked "from the portal" are cut from the real portals
 *  (tests/fixtures/melbourne/README.md). */
const MEL = HERE.has('melbourne');
const H = 3600e3, MIN = 60e3, DAY = 24 * H;
const fx = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8'));

/** Casey's adapter, fresh, with a store and a portal answering `rows()` for the hours asked for, empty for the usual and the
 *  channels' last Active rows. */
async function caseyAdapter(store: Map<string, unknown>, rows: () => unknown) {
  vi.resetModules();
  vi.useFakeTimers({ toFake: ['Date'] });
  const casey = ((await import('../server/src/adapters/roads/melbourne-counts.ts')).default as any[]).find((x) => x.id === 'casey-pedestrian-hourly');
  const out = { list: [] as Entity[], note: undefined as string | undefined };
  const ctx = {
    json: async (u: string) => (decodeURIComponent(u).includes('avg(val_calibrated)') || decodeURIComponent(u).includes('max(date)') ? [] : JSON.parse(JSON.stringify(rows()))),
    setEntities: (l: Entity[]) => { out.list = l; }, log: () => {}, note: (x?: string) => { out.note = x; },
    cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))),
  };
  return { poll: async (t: number) => { vi.setSystemTime(t); await casey.poll(ctx); return out; }, out };
}

describe.runIf(MEL)('III.1. Casey after two days without a poll', () => {
  if (!MEL) return;   // a skipped suite's body still runs; Casey's channels are off Sydney's map
  afterEach(() => { vi.useRealTimers(); vi.resetModules(); });
  const night = fx('casey-pedestrian-night.json'), T0 = Date.parse('2026-08-24T01:20:00Z');
  const shift = (d: number) => night.map((r: any) => ({ ...r, date: new Date(Date.parse(r.date) + d).toISOString() }));

  it('polls on, judging its channels, whatever the hour it judged before (casey-pedestrian-night.json, from the portal)', async () => {
    const base = new Map<string, unknown>();
    await (await caseyAdapter(base, () => night)).poll(T0);
    expect((base.get('quality') as Kept).feed).toMatchObject({ state: 'counted', at: Date.parse('2026-08-24T00:00:00Z') });
    for (const gap of [3, 30, 47, 50, 72, 21 * 24]) {
      // the store as it was, read by a process started afresh `gap` hours on; the portal's rows the same pattern, later
      const store = new Map(JSON.parse(JSON.stringify([...base]))) as Map<string, unknown>;
      let d = gap * H;
      const a = await caseyAdapter(store, () => shift(d));
      for (const later of [0, 15 * MIN, DAY]) {
        d = gap * H + later;
        const out = await a.poll(T0 + d);
        const k = store.get('quality') as Kept;
        expect(k.feed, `${gap} h on, then ${later / MIN} min`).toMatchObject({ state: 'counted', at: Date.parse('2026-08-24T00:00:00Z') + d });
        // the channels are judged on the hours asked for: those counting are shown as counts
        expect(out.list.filter((e) => e.basis === 'observed').length, `${gap} h on`).toBeGreaterThan(0);
      }
    }
  });
});
