import { afterEach, describe, expect, it, vi } from 'vitest';
import { readFileSync, statSync } from 'node:fs';
import { caseyCounters, caseyUsual, countLines, feedHour, judgeLines, kindOfDay, LINES, lineHours, lineKind, lineName, linePlaces, pollLines, STREETS, tableUsual, weeksBefore } from '../server/src/adapters/roads/melbourne-counts.ts';
import { feedNote, type Kept } from '../server/src/adapters/roads/_quality.ts';
import { judgeFeed, RULE, type CounterQuality } from '../shared/movement/quality.ts';
import { layerOfEntity } from '../web/src/live/layers.ts';
import { HERE } from '../server/src/core/adapter.ts';
import { countsWarnings, validateCounts } from '../shared/movement/validate.ts';
import type { CountSite, CountsFile } from '../shared/movement/shapes.ts';
import type { Entity } from '../shared/model.ts';

/** Workstream C of docs/ACTIVE_TRAVEL_PLAN.md: the two counts tables, and the adapters for the City of Melbourne's count lines
 *  and the City of Casey's pedestrian counters (fixtures: real replies of 7 December 2026, tests/fixtures/melbourne/README.md). */
const MEL = HERE.has('melbourne');
const root = (p: string) => new URL(`../${p}`, import.meta.url);
type Site = CountSite;
const table = (city: string) => JSON.parse(readFileSync(root(`shared/movement/${city}/counts.json`), 'utf8')) as { sources: (CountsFile['sources'][number] & { asof: string })[]; sites: Site[] };
const sample = (f: string) => JSON.parse(readFileSync(new URL(`./fixtures/movement/samples/${f}`, import.meta.url), 'utf8'));
const bounds = (city: string) => JSON.parse(readFileSync(root(`shared/cities/${city}.json`), 'utf8')).bounds;
const text = (f: string) => readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8');
const fx = (f: string) => JSON.parse(text(f));
const reading = (e: Entity | undefined, name: string) => (e?.props.readings as { name: string; value: number }[] | undefined)?.find((r) => r.name === name)?.value;

describe('the counts tables', () => {
  for (const city of ['sydney', 'melbourne']) {
    const t = table(city), src = (s: Site) => t.sources[s.src].id;
    it(`${city}: keeps the contract, inside the city`, () => expect(validateCounts(t, bounds(city))).toEqual([]));
    it(`${city}: is under a megabyte`, () => expect(statSync(root(`shared/movement/${city}/counts.json`)).size).toBeLessThan(1e6));
    it(`${city}: says how old each source is`, () => { for (const s of t.sources) expect(s.asof, s.id).toMatch(/^\d{4}-\d\d$/); });
    it(`${city}: never writes a mean for a kind of day it counted on no day, and counts every site on some day`, () => {
      for (const s of t.sites) {
        (['weekday', 'saturday', 'sunday'] as const).forEach((k, i) => { if (!s.days[i]) expect(s[k].every((v) => v === null), `${s.id} ${k}`).toBe(true); });
        expect(s.days.some(Boolean) || !!s.daily || !!s.weekendDays, s.id).toBe(true);
      }
    });
    it(`${city}: gives a period no later than its source's date`, () => { for (const s of t.sites) expect(s.period[1] <= t.sources[s.src].asof, `${s.id} ${s.period}`).toBe(true); });
    if (city === 'melbourne') {
      it('ends the count lines on 17 November 2026, before the hour their table fell to a twelfth', () => {
        const lines = t.sites.filter((s) => src(s) === 'com-transport-activity-counts');
        expect(lines.length).toBeGreaterThan(300);
        for (const s of lines) expect(s.period[1] <= '2026-11', s.id).toBe(true);
      });
      it('keeps no walking site on a line drawn across a road or a cycle lane, and every riding site with its e-scooters by hour', () => {
        let riding = 0, scooters = 0;
        for (const s of t.sites.filter((x) => src(x) === 'com-transport-activity-counts')) {
          expect(s.id).toMatch(/^com-transport-activity-counts:\d+:(walk|ride)$/);
          if (s.mode === 'walk') expect(['road', 'cycle lane']).not.toContain(s.on), expect(s.scooters).toBeUndefined();
          if (s.mode !== 'ride') continue;
          expect(s.scooters, s.id).toBeDefined();
          (['weekday', 'saturday', 'sunday'] as const).forEach((k, i) => s.weekday.forEach((_, h) => {
            const all = s[k][h], e = s.scooters![k][h];
            expect(e === null, `${s.id} ${k} ${h}`).toBe(all === null);
            if (e !== null && all !== null) { expect(e).toBeLessThanOrEqual(all + 0.01); riding += all * s.days[i]; scooters += e * s.days[i]; }
          }));
        }
        // the share across every line, as the hand-over gives it: a few percent, nowhere near none or all
        expect(scooters / riding).toBeGreaterThan(0.01);
        expect(scooters / riding).toBeLessThan(0.1);
      });
      it("keeps Casey's street channels only", () => {
        const casey = t.sites.filter((s) => src(s) === 'casey-pedestrian-hourly');
        expect(casey.length).toBeGreaterThan(0);
        for (const s of casey) expect(STREETS.some((x) => s.name.startsWith(x + ',')), s.name).toBe(true);
      });
      it('counts Super Tuesday from 7 to 9 am only, on one weekday', () => {
        for (const s of t.sites.filter((x) => src(x) === 'com-super-tuesday-bike-counts')) {
          expect(s.days).toEqual([1, 0, 0]);
          expect(s.weekday.map((v, h) => (v === null ? null : h)).filter((h) => h !== null)).toEqual([7, 8]);
        }
      });
    } else {
      it("keeps the State's old cycle counters as daily totals, with no hour said, and the riders' share each way", () => {
        const old = t.sites.filter((s) => src(s) === 'tfnsw-historic-cycle-counters');
        expect(old.length).toBeGreaterThan(0);
        for (const s of old) expect(s.days).toEqual([0, 0, 0]), expect(s.daily!.days.some(Boolean)).toBe(true);
        // the pedestrians' columns each way are their total halved, so only riders keep a direction
        const split = old.filter((s) => s.dirs);
        expect(split.length).toBeGreaterThan(20);
        for (const s of split) expect(s.mode, s.id).toBe('ride'), expect(s.daily!.forward, s.id).toHaveLength(3);
        expect(old.find((s) => s.id === 'tfnsw-historic-cycle-counters:bridge-road-both-directions')?.dirs).toEqual(['westbound', 'eastbound']);
      });
      it('keeps the walking surveys\' unnamed weekend day as weekend, never as Saturday or Sunday, and says each hour is a sample', () => {
        const surveys = t.sites.filter((s) => src(s) === 'cos-walking-count-surveys');
        expect(surveys.length).toBeGreaterThan(100);
        for (const s of surveys) expect(s.days.slice(1), s.id).toEqual([0, 0]), expect(s.weekendDays ?? 0).toBeGreaterThanOrEqual(0);
        expect(surveys.some((s) => (s.weekendDays ?? 0) > 0)).toBe(true);
        expect(t.sources.find((x) => x.id === 'cos-walking-count-surveys')!.note).toContain('counts are carried out for 10 minutes every hour then multiplied by 6');
      });
    }
  }
});

describe("what a counts file may carry beside the hours (the contract's amendments of 7 December 2026)", () => {
  it('takes the good sample, with a word on the one daily mean far from its hours', () => {
    expect(validateCounts(sample('counts.optional.valid.json'))).toEqual([]);
    expect(countsWarnings(sample('counts.optional.valid.json'))).toEqual(['example-counter:4: a daily mean of 4136 on weekdays against 2068 from its hours']);
  });
  it('finds every fault in the bad sample', () => expect(validateCounts(sample('counts.optional.invalid.json'))).toEqual([
    'sources[0].asof: spring 2026 is not a month YYYY-MM or a year',
    'sources[0].note: not a word',
    'sites[0].weekend: beside saturday or sunday: a site has the one or the other',
    'sites[1].weekend: counts where weekendDays says no day was counted',
    'sites[2].daily.weekday: null though days says 240 were counted',
    'sites[2].daily.saturday: a mean where days says no day was counted',
    'sites[2].daily.sunday: -3 is not 0 or more',
    'sites[2].daily.forward: shares where dirs says the site does not count by direction',
    'sites[2].daily.forward[0]: a share on weekdays, which have no mean',
    'sites[2].daily.forward[1]: 1.2 is not 0 to 1',
    'sites[3]: counted on no day: no hours, no weekend and no daily means',
    'sites[4].scooters: on a site that is not riding',
    'sites[4].scooters.weekday[0]: scooters in an hour the riding means do not count',
    'sites[4].scooters.weekday[7]: null in an hour the riding means count',
    'sites[4].scooters.weekday[8]: 500 scooters among 420 riders',
    'sites[4].on: not a word',
  ]));
  it('finds nothing to say of the contract\'s own samples', () => expect(countsWarnings(sample('counts.valid.json'))).toEqual([]));
});

describe("each live counter's usual by day of the week, and each feed's ordinary spread (the contract's amendment of 8 December 2026)", () => {
  const t = table('melbourne'), src = (s: Site) => t.sources[s.src].id, feed = (id: string) => t.sources.find((s) => s.id === id)!;
  const LIVE = ['com-pedestrian-hourly', 'com-transport-activity-counts', 'casey-pedestrian-hourly'];
  const W = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'] as const;
  const half = (x: number) => (x < 10 ? 0.005 : 0.05);
  it('takes the good sample', () => expect(validateCounts(sample('counts.weekdays.valid.json'))).toEqual([]));
  it('finds every fault in the bad sample', () => expect(validateCounts(sample('counts.weekdays.invalid.json'))).toEqual([
    'sources[0].spread.walk.sd[0][0]: null though 50 weeks lie behind it',
    'sources[0].spread.walk.mean[1][0]: null though 50 weeks lie behind it',
    'sources[0].spread.walk.mean[2][0]: -0.5 is not 0 or more',
    'sources[0].spread.walk.sd[6][0]: a spread from 1 week',
    'sources[0].spread.ride.sd: 6 items, not 7',
    'sources[0].spread.ride.period: ["2026-12-06","2025-12-07"] is not two days YYYY-MM-DD in order',
    'sources[0].spread.swim: "swim" is not one of walk, ride',
    'sites[0].byWeekday.days: 49 days, not the 50 behind weekday',
    'sites[1].byWeekday.friday: counts where days says no day was counted',
    'sites[1].byWeekday: a mean at 3:00, an hour weekday says nobody counted',
    "sites[1].byWeekday: at 8:00 the five average 257.5 by their days, not weekday's 210",
    'sources[0].spread.ride: a spread for riding, though the source has no such site',
  ]));
  it('gives every site of the three live feeds its weekday means for each day from Monday to Friday, and no other site', () => {
    for (const s of t.sites) expect(!!s.byWeekday, s.id).toBe(LIVE.includes(src(s)));
    expect(t.sites.filter((s) => s.byWeekday).length).toBe(446);
  });
  it('makes them of the very days the weekday means are made of: averaged by their days, they give back weekday to rounding', () => {
    let hours = 0;
    for (const s of t.sites) {
      const b = s.byWeekday; if (!b) continue;
      expect(b.days.reduce((a, x) => a + x, 0), s.id).toBe(s.days[0]);
      for (let h = 0; h < 24; h++) {
        const on = W.map((k, j) => [b[k][h]!, b.days[j]] as const).filter(([, n]) => n > 0), w = s.weekday[h]!;
        const avg = on.reduce((a, [v, n]) => a + v * n, 0) / s.days[0];
        expect(Math.abs(avg - w), `${s.id} ${h}:00`).toBeLessThanOrEqual(half(w) + Math.max(...on.map(([v]) => half(v))) + 1e-9);
        hours++;
      }
    }
    expect(hours).toBe(446 * 24);
  });
  // The review of the present hour (L, round 2) rebuilt each counter's day-of-week means from the downloads: summed over the
  // counters with a usual of 20 or more (six days behind it, four behind the day's mean), at least three of them, an ordinary
  // Monday or Friday against the weekday mean. The table's own fields must give the same.
  const ordinary = (mode: 'walk' | 'ride', feeds: string[], w: number, h: number) => {
    let c = 0, u = 0, k = 0;
    for (const s of t.sites) {
      if (s.mode !== mode || !feeds.includes(src(s)) || !s.byWeekday || s.byWeekday.days[w] < 4 || s.days[0] < 6) continue;
      const us = s.weekday[h]; if (us == null || us < 20) continue;
      c += s.byWeekday[W[w]][h]!; u += us; k++;
    }
    return k >= 3 ? c / u : null;
  };
  it("reproduces the review's working: an ordinary Monday night passes 15% below the weekday mean, an ordinary Friday night above", () => {
    const walk = ['com-pedestrian-hourly', 'casey-pedestrian-hourly'];
    [0.85, 0.81, 0.80, 0.74, 0.63, 0.56].forEach((r, i) => expect(Math.abs(ordinary('walk', walk, 0, 18 + i)! - r), `Monday ${18 + i}:00`).toBeLessThan(0.006));
    [1.25, 1.31, 1.40, 1.62, 1.87].forEach((r, i) => expect(Math.abs(ordinary('walk', walk, 4, 19 + i)! - r), `Friday ${19 + i}:00`).toBeLessThan(0.006));
    const said: string[] = [];
    for (let w = 0; w < 5; w++) for (let h = 0; h < 24; h++) { const r = ordinary('walk', walk, w, h); if (r != null && Math.abs(r - 1) >= 0.15) said.push(`${W[w]} ${h}`); }
    expect(said).toEqual(['monday 18', 'monday 19', 'monday 20', 'monday 21', 'monday 22', 'monday 23', 'tuesday 0', 'tuesday 21', 'tuesday 22', 'tuesday 23',
      'wednesday 3', 'friday 0', 'friday 1', 'friday 2', 'friday 7', 'friday 8', 'friday 19', 'friday 20', 'friday 21', 'friday 22', 'friday 23']);
    // and riding on the count lines: busy Tuesday peaks, Fridays a third down at 8 am
    const ride = (w: number, h: number) => ordinary('ride', ['com-transport-activity-counts'], w, h)!;
    expect(Math.abs(ride(1, 8) - 1.18)).toBeLessThan(0.006);
    expect(Math.abs(ride(4, 8) - 0.68)).toBeLessThan(0.006);
  });
  it('gives each live feed a spread for each mode it counts, and no other source', () => {
    for (const s of t.sources) expect(Object.keys(s.spread ?? {}).sort(), s.id).toEqual(
      s.id === 'com-transport-activity-counts' ? ['ride', 'walk'] : LIVE.includes(s.id) ? ['walk'] : []);
  });
  it('makes the count lines\' spread of the weeks before the cut of 17 November alone, and says how many', () => {
    for (const m of ['walk', 'ride'] as const) {
      const sp = feed('com-transport-activity-counts').spread![m]!, weeks = sp.weeks.flat();
      expect(sp.period, m).toEqual(['2025-11-18', '2026-11-17']);
      expect(Math.min(...weeks), m).toBeGreaterThanOrEqual(48);
      expect(Math.max(...weeks), m).toBeLessThanOrEqual(52);
    }
  });
  it("keeps the ratio's mean near one where the same counters count every week, and the City's daytime hours within a few percent", () => {
    const sp = feed('com-pedestrian-hourly').spread!.walk!;
    for (const row of sp.mean) for (const m of row) expect(Math.abs(m! - 1)).toBeLessThan(0.01);
    for (let w = 0; w < 5; w++) for (let h = 9; h < 17; h++) expect(sp.sd[w][h]!, `${W[w]} ${h}:00`).toBeLessThan(0.2);
    // a quiet hour varies far more than a busy one
    expect(sp.sd[0][3]!).toBeGreaterThan(sp.sd[0][12]!);
  });
});

describe('count lines, by name and place', () => {
  it('reads what a line is drawn across from its name', () => {
    expect(lineKind('S28_FlindersSt_crossing_LHS_bn003')).toBe('crossing');
    expect(lineKind('S4_QueensBridgeSt_CycleLane_bn003')).toBe('cycle lane');
    expect(lineKind('S4_QueensBridgeSt_Road_bn003')).toBe('road');
    expect(lineKind('s1_SouthbankPromenade_bn001')).toBe('path');
    expect(lineKind('S3_RoyalPark_North_bn003')).toBe('other');
  });
  it("reads Southern Cross as the bridge's name, not a crossing, and real crossings still as crossings", () => {
    // countlineid 49131, sensor 943: the City's countlinename says path; the counts table says the same (ef96940)
    expect(lineKind('S11_SouthernCrossBridge_path_bn003')).toBe('path');
    expect(lineKind('S27_AlbertSt_corssing_west_bn003')).toBe('crossing');
    expect(lineKind('S26_SwanstonSt_road_crossing_bn003')).toBe('crossing');
    expect(lineKind('S07_LaTrobeSt_East_Crossing_bn003')).toBe('crossing');
  });
  it("keeps the Southern Cross Bridge line on the path the City's CountLineName gives it, not on a crossing", () => {
    // countlineid 49131, sensor 943, 'S11_SouthernCrossBridge_path_bn003': Southern Cross is the bridge's name
    const t = table('melbourne').sites.filter((s) => s.id.startsWith('com-transport-activity-counts:49131:'));
    expect(t.map((s) => [s.mode, s.on])).toEqual([['ride', 'path'], ['walk', 'path']]);
    const lines = table('melbourne').sites.filter((s) => s.id.startsWith('com-transport-activity-counts:'));
    expect(lines.filter((s) => s.on === 'crossing' && /cross/i.test(s.name) && !/crossing|corssing/i.test(s.name)).map((s) => s.id)).toEqual([]);
  });
  it('writes the name as words', () => {
    expect(lineName('S30_SwanstonSt_path_LHS_bn003')).toBe('Swanston St, path, LHS');
    expect(lineName('S07_LaTrobeSt_East_Crossing_bn003')).toBe('La Trobe St, East, Crossing');
  });
  it("places every line in the archive's rows, reading geometry written with doubled braces", () => {
    const p = linePlaces(text('com-transport-activity-counts-archive.csv'));
    expect([...p.keys()].sort()).toEqual(['43772', '44864', '45038', '45039', '45040', '56066', '57885', '58147']);
    // the middle of the line from 144.964951, -37.820301 to 144.964966, -37.820217
    expect(p.get('43772')!.lat).toBeCloseTo(-37.820259, 6);
    expect(p.get('43772')!.lon).toBeCloseTo(144.9649585, 6);
  });
  it('takes the usual from the table only where six days of that kind lie behind it', () => {
    const s = { weekday: Array(24).fill(10), saturday: Array(24).fill(null), sunday: Array(24).fill(3), days: [200, 0, 5] } as unknown as CountSite;
    const monday7pm = Date.parse('2026-12-07T08:00:00Z'), sunday7pm = Date.parse('2026-12-06T08:00:00Z');
    expect(kindOfDay(monday7pm)).toBe('weekday');
    expect(tableUsual(s, monday7pm)).toBe(10);
    expect(tableUsual(s, sunday7pm)).toBeUndefined();
    expect(tableUsual(undefined, monday7pm)).toBeUndefined();
  });
});

/** The fixtures keep 7 of the hour's 186 rows: judged as the feed they stand for, not as a feed too few to judge by its share
 *  (RULE.feedCounters, workstream Q's review of 8 December, finding 5). */
const FEW = { ...RULE, feedCounters: 1 };

describe.runIf(MEL)('count lines, live', () => {
  const now = Date.parse('2026-12-07T10:12:00Z'), hour: [number, number] = [Date.parse('2026-12-07T08:00:00Z'), Date.parse('2026-12-07T09:00:00Z')];
  const places = linePlaces(text('com-transport-activity-counts-archive.csv'));
  const t = new Map(table('melbourne').sites.map((s) => [s.id, s]));
  const input = { rows: fx('com-transport-activity-counts-hour.json'), alive: fx('com-transport-activity-counts-alive.json'), places, table: t, hour, now };
  const list = countLines(input), f = feedHour(lineHours(input), hour[0]);
  const get = (id: string) => list.find((e) => e.id === `com-transport-activity-counts:${id}`);

  it('makes one observed counter per line with a row this hour, its id the source and the line', () => {
    expect(list.map((e) => e.id.split(':')[1]).sort()).toEqual(['43772', '45038', '45039', '45040', '56066', '57885', '58147']);
    for (const e of list) expect(e).toMatchObject({ kind: 'sensor', source: 'com-transport-activity-counts', basis: 'observed', t: hour[1] });
  });
  it('gives the hour walking, cycling and on e-scooters, and the usual for a weekday at that hour from the table', () => {
    const e = get('57885')!;
    expect(e.label).toBe('Count line, Swanston St, path, LHS');
    expect(e.props.on).toBe('path');
    expect(e.props.readings).toEqual([
      { name: 'Walking, 7–8 pm', value: 129, unit: 'people' }, { name: 'Cycling, 7–8 pm', value: 1, unit: 'people' }, { name: 'E-scooters, 7–8 pm', value: 0, unit: 'people' },
      { name: 'Usual walking, weekdays 7–8 pm', value: Math.round(t.get('com-transport-activity-counts:57885:walk')!.weekday[19]!), unit: 'people' },
      { name: 'Usual riding, weekdays 7–8 pm', value: t.get('com-transport-activity-counts:57885:ride')!.weekday[19], unit: 'people' },
    ]);
  });
  // workstream Q's review of 8 December, finding 7: a line sends no row for an hour it counted nobody in, and none when it has
  // stopped, so a line with no row is no count, and is not shown as one
  it('reads a class the row leaves empty as nobody, and shows no count for a line alive today with no row this hour', () => {
    expect(reading(get('45039'), 'Walking, 7–8 pm')).toBe(0);
    expect(reading(get('45039'), 'Cycling, 7–8 pm')).toBe(6);
    expect(input.rows.some((r: any) => String(r.countlineid) === '44864')).toBe(false);
    expect(get('44864')).toBeUndefined();
  });
  it('gives no usual walking on a road, where the table keeps none', () => {
    expect(get('45038')!.props.on).toBe('road');
    expect(reading(get('45038'), 'Usual walking, weekdays 7–8 pm')).toBeUndefined();
    expect(reading(get('45038'), 'Usual riding, weekdays 7–8 pm')).toBeDefined();
  });
  it('reads no vehicle class', () => {
    for (const e of list) for (const r of e.props.readings as { name: string }[]) expect(r.name).toMatch(/^(Usual )?(walking|riding|Walking|Cycling|E-scooters)\b/);
  });
  it('sees that this hour is a tenth of the usual, the fall of 18 November', () => expect(f.counted / f.usual).toBeLessThan(0.15));
  // workstream Q: the feed steps down in place of C's holding back, and its lines go on showing, as their usual
  it('steps the feed down on this hour, and shows every line as its usual, labelled, never as a count', () => {
    const k: Kept = { counters: {} }, judged = judgeLines({ ...input, k, rule: FEW });
    expect(k.feed).toMatchObject({ state: 'impaired', since: hour[0], reason: { code: 'low', at: hour[0] } });
    expect(judged.map((e) => e.id.split(':')[1]).sort()).toEqual(['43772', '44864', '45038', '45039', '45040', '56066', '57885', '58147']);
    for (const e of judged) {
      expect(e).toMatchObject({ basis: 'estimated', t: hour[1] });
      for (const r of e.props.readings as { name: string }[]) expect(r.name).toMatch(/^Usual (walking|riding), weekdays 7–8 pm$/);
      expect(e.props.status).toMatch(/^The usual for this hour, the mean of \d+( to \d+)? weekdays\. The City of Melbourne's count lines are impaired: the hour from 7 pm held 9% of the usual count\.$/);
      const q = e.props.quality as CounterQuality;
      expect(q).toMatchObject({ state: 'impaired', since: hour[0], feed: { id: LINES.id, state: 'impaired' } });
      for (const m of [q.walk, q.ride]) if (m) expect(m[0]).toBeNull();
    }
    expect(reading(judged.find((e) => e.id.endsWith(':57885')), 'Usual walking, weekdays 7–8 pm')).toBe(Math.round(t.get('com-transport-activity-counts:57885:walk')!.weekday[19]!));
  });
  it('says why in words the Sources panel can show whole', () => {
    const k: Kept = { counters: {} }; judgeLines({ ...input, k, rule: FEW });
    const why = feedNote(k.feed, now, LINES.rest)!;
    expect(why).toBe('Impaired: the hour from 7 pm held 9% of the usual count. Each line shows its usual for the hour until the lines together count 40% of their usual three hours running.');
    expect(why.length).toBeLessThanOrEqual(220);
  });
  it('lands in the walking and riding counters', () => { for (const e of list) expect(layerOfEntity(e)?.id).toBe('people'); });
  it('leaves other counters where they were', () => expect(layerOfEntity({ ...list[0], id: 'x:1', source: 'vic-traffic-volume-counts' })?.id).toBe('counters'));
});

describe.runIf(MEL)('count lines, two days before the fall', () => {
  const hour: [number, number] = [Date.parse('2026-11-16T08:00:00Z'), Date.parse('2026-11-16T09:00:00Z')];
  const t = new Map(table('melbourne').sites.map((s) => [s.id, s]));
  const input = { rows: fx('com-transport-activity-counts-before.json'), alive: fx('com-transport-activity-counts-alive.json'), places: linePlaces(text('com-transport-activity-counts-archive.csv')), table: t, hour, now: hour[1] + 72 * 60e3 };
  const f = feedHour(lineHours(input), hour[0]);

  it('finds a whole hour near its usual, and shows every line as counted', () => {
    expect(f.counted / f.usual).toBeGreaterThan(RULE.low);
    expect(f.counted / f.usual).toBeGreaterThan(0.7);
    const k: Kept = { counters: {} }, judged = judgeLines({ ...input, k, rule: FEW });
    expect(k.feed).toMatchObject({ state: 'counted' });
    expect(judged.filter((e) => e.basis === 'observed').map((e) => e.id.split(':')[1]).sort()).toEqual(['43772', '44864', '45038', '45039', '45040', '56066', '57885', '58147']);
    for (const e of judged) expect((e.props.quality as CounterQuality).feed.state).toBe('counted');
  });
  it('steps down on either side of the threshold only, and never for want of lines', () => {
    const at = (share: number) => judgeFeed({ ...f, counted: f.usual * share }, FEW);
    expect(at(RULE.low * 1.01).says).toBe('short');
    expect(at(RULE.low * 0.99)).toMatchObject({ says: 'fails', state: 'impaired', reason: { code: 'low' } });
    expect(at(0)).toMatchObject({ says: 'fails', state: 'missing', reason: { code: 'none' } });
    expect(at(RULE.up).says).toBe('qualifies');
    expect(at(RULE.up * 0.99).says).toBe('short');
    expect(judgeFeed(feedHour([], hour[0])).says).toBe('holds');
    expect(judgeFeed(feedHour(lineHours({ ...input, table: undefined }), hour[0]), FEW).says).toBe('holds');
    // seven lines alone are too few to be judged by their share
    expect(judgeFeed(f).says).toBe('holds');
  });
});

describe.runIf(MEL)('count lines, the poll', () => {
  /** The portal and the archive as the fixtures have them, for an hour of rows; the adapter's store, and its words for the
   *  Sources panel. */
  const ctx = (rows: any[], newest: string, set: Entity[][], store = new Map<string, unknown>(), notes: (string | undefined)[] = []) => ({
    json: async (url: string) => (url.includes('order_by=datetime') ? { results: [{ datetime: newest }] } : url.includes('group_by=countlineid') ? fx('com-transport-activity-counts-alive.json') : rows),
    buffer: async () => Buffer.from(text('com-transport-activity-counts-archive.csv')),
    setEntities: (l: Entity[]) => set.push(l), log: () => {},
    cacheGet: (k: string) => store.get(k), cacheSet: (k: string, v: unknown) => store.set(k, JSON.parse(JSON.stringify(v))), note: (t?: string) => notes.push(t),
  }) as any;
  afterEach(() => vi.useRealTimers());
  const FALL = Date.parse('2026-11-18T03:00:00Z');
  /** the store as a replay of the archive leaves it on the evening of 7 December (tools/movement/quality_replay.ts) */
  const down = () => new Map<string, unknown>([['quality', { feed: { state: 'impaired', since: FALL, reason: { code: 'low', at: Date.parse('2026-12-07T07:00:00Z'), share: 0.08 }, run: 0, at: Date.parse('2026-12-07T07:00:00Z') }, counters: {} }]]);

  it('goes on while the feed is at a twelfth: each line shows its usual, and the Sources panel says why and since when', async () => {
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(Date.parse('2026-12-07T10:12:00Z'));
    const set: Entity[][] = [], store = down(), notes: (string | undefined)[] = [];
    await pollLines(ctx(fx('com-transport-activity-counts-hour.json'), '2026-12-07T08:00:00+00:00', set, store, notes), Date.now(), FEW);
    expect(set).toHaveLength(1);
    expect(set[0].map((e) => e.id.split(':')[1]).sort()).toEqual(['43772', '44864', '45038', '45039', '45040', '56066', '57885', '58147']);
    for (const e of set[0]) expect(e.basis).toBe('estimated');
    expect(notes).toEqual(['Impaired since 2 pm on 18 November: the hour from 7 pm held 9% of the usual count. Each line shows its usual for the hour until the lines together count 40% of their usual three hours running.']);
    expect(store.get('quality')).toMatchObject({ feed: { state: 'impaired', since: FALL, at: Date.parse('2026-12-07T08:00:00Z') } });
  });
  it('shows the lines again by itself once an hour is whole, starting without a store', async () => {
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(Date.parse('2026-11-16T09:12:00Z'));
    const set: Entity[][] = [], notes: (string | undefined)[] = [];
    await pollLines(ctx(fx('com-transport-activity-counts-before.json'), '2026-11-16T08:00:00+00:00', set, undefined, notes), Date.now(), FEW);
    expect(set).toHaveLength(1);
    expect(set[0].map((e) => e.id.split(':')[1]).sort()).toEqual(['43772', '44864', '45038', '45039', '45040', '56066', '57885', '58147']);
    for (const e of set[0]) expect(e.basis).toBe('observed');
    expect(notes).toEqual([undefined]);
  });
  it('steps up only after three whole hours: one whole hour after the fall is not enough', async () => {
    vi.useFakeTimers({ toFake: ['Date'] }); vi.setSystemTime(Date.parse('2026-12-07T10:12:00Z'));
    const set: Entity[][] = [], store = down();
    // the hour of 16 November, whole, as if it were the newest: the feed counts one hour toward the three, and stays down
    await pollLines(ctx(fx('com-transport-activity-counts-before.json'), '2026-12-07T08:00:00+00:00', set, store), Date.now(), FEW);
    expect(store.get('quality')).toMatchObject({ feed: { state: 'impaired', since: FALL, run: 1 } });
    for (const e of set[0]) expect(e.basis).toBe('estimated');
  });
});

describe.runIf(MEL)("Casey's counters, live", () => {
  const now = Date.parse('2026-12-07T10:13:00Z'), hour = Date.parse('2026-12-07T09:00:00Z');
  const rows = fx('casey-pedestrian-streets.json'), usual = caseyUsual(fx('casey-pedestrian-usual.json'));
  const list = caseyCounters({ rows, usual, usualHour: hour, now });

  it('asks for the same hour in each of the eight weeks before', () => {
    const w = weeksBefore(hour).split(' or ');
    expect(w).toHaveLength(8);
    expect(w[0]).toBe("date = date'2026-11-30T09:00:00Z'");
    expect(w[7]).toBe("date = date'2026-10-12T09:00:00Z'");
  });
  it('shows the street channels marked Active, not those marked Deactivated, though one still writes counts', () => {
    expect(rows.some((r: any) => r.dev_label === 'Deactivated' && r.val_calibrated > 0)).toBe(true);
    expect(list.map((e) => e.id).sort()).toEqual(['casey-pedestrian-hourly:807D3A9480C4', 'casey-pedestrian-hourly:840D8E117A48']);
  });
  it('gives the newest hour and the usual for it on Mondays', () => {
    const e = list.find((x) => x.id.endsWith('807D3A9480C4'))!;
    expect(e).toMatchObject({ kind: 'sensor', source: 'casey-pedestrian-hourly', basis: 'observed', label: 'Pedestrian counter, West End of Blackburne Square, Berwick Village', t: hour + 3600e3 });
    expect(e.props.readings).toEqual([{ name: '8–9 pm', value: 6, unit: 'people' }, { name: 'Usual, Mondays 8–9 pm', value: 7.9, unit: 'people' }]);
  });
  it('leaves a channel off the map once its newest row is three hours old', () =>
    expect(caseyCounters({ rows, usual, usualHour: hour, now: now + 3 * 3600e3 })).toEqual([]));
  it('lands in the walking and riding counters', () => { for (const e of list) expect(layerOfEntity(e)?.id).toBe('people'); });
});
