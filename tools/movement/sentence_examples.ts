/** Every sentence the present hour (server/src/movement/hour.ts) can say, with an example of each from a real hour where one
 *  is kept, and where none is, one made on real stations, lines and grounds with the input that no record gives stated:
 *  the examples on docs/active-travel/sentences.html.
 *
 *    CITY=sydney npx tsx tools/movement/sentence_examples.ts <history 8 am> <history 5 pm> --live <snapshots 7:45 am>
 *    CITY=melbourne npx tsx tools/movement/sentence_examples.ts <history 8 am> <history 5 pm> tests/fixtures/hour/melbourne-2026-12-07-2300.json.gz
 *
 *  The histories are the orchestrating session's recordings of each city's server on Monday 7 December 2026 (in
 *  `.geo/recorded/` of the plan's worktree). They keep vehicles' places and nothing else: no occupancy, no counter, no weather,
 *  no event. The third file is the store's counters and weather at 12:42 am on 8 December (tests/fixtures/hour/README.md).
 *  `--live` is the same session's snapshots of Sydney's vehicles from 7:45 to 9:05 am on Tuesday 8 December, whole with their
 *  props, occupancy among them: the fuller sentence's example, and the fullness in the pulses' words and in `why`.
 *  The counters' sentence sets a count against that hour on that day of the week (counts.json's `byWeekday` and `spread`):
 *  the night of 7 December said nothing against the Monday, so its example is the same counts moved four days on, to a
 *  Friday. Prints JSON. Nothing here asks any provider. */
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { CITY } from '../../shared/city.ts';
import type { CityEvent, Entity } from '../../shared/model.ts';
import { Store } from '../../server/src/core/store.ts';
import { at } from '../../server/src/movement/day.ts';
import { PresentHour, readTables } from '../../server/src/movement/hour.ts';
import { loadRecorded } from './_recorded.ts';
import type { Tables } from '../../server/src/movement/tables.ts';

const argv = process.argv.slice(2), li = argv.indexOf('--live'), live = li >= 0 ? argv[li + 1] : undefined;
const [am, pm, snapshot] = argv.filter((_, i) => li < 0 || (i !== li && i !== li + 1)), TZ = CITY.timeZone, tables = readTables()!;
type Said = { at: string; certainty: string; text: string };
const clock = (t: number) => new Intl.DateTimeFormat('en-AU', { timeZone: TZ, weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' }).format(new Date(t));
/** The reading's sentences in the store now, into `out`: each the first time it is said, or (`again`) as it stands now. */
const said = (store: Store, out: Map<string, Said>, now: number, again = false) => { for (const o of store.observations.values()) if (o.id.startsWith('movement:') && (again || !out.has(o.id))) out.set(o.id, { at: clock(now), certainty: o.certainty, text: o.text }); };

/** A recording run through the reading as the server runs it, with `edit` changing each frame's entities (to give buses a
 *  report the history does not keep); what it said (as it stood 20 minutes in, when a line's sentence has its whole window,
 *  or with `again` false as each was first said),
 *  its pulses' words by the vehicle they name, and its whys, one of each form. */
function replay(file: string, edit = (es: Entity[]) => es, again = true) {
  const rec = loadRecorded(file), store = new Store(), hour = new PresentHour(store, null, tables);
  const sentences = new Map<string, Said>(), pulses = new Map<string, { at: string; why: string; n: number }>(), whys = new Map<string, string>();
  for (const f of rec.frames) {
    store.setEntities('replay', 'all', edit(f.entities));
    const r = hour.tick(f.t); if (!r) continue;
    said(store, sentences, f.t, again && f.t <= rec.frames[0].t + 20 * 60e3);
    for (const p of r.pulses) {
      const what = /off the (?:\d+:\d+ [ap]m )?(.+?) at /.exec(p.why)?.[1].replace(/^route \S+ /, 'route ') ?? '?';
      const k = `${what}${/, about /.test(p.why) ? ' (passing)' : ''}${/(fuller|emptier) than usual/.exec(p.why)?.[1] ? ` (${/(fuller|emptier) than usual/.exec(p.why)![1]})` : ''}`;
      if (!pulses.has(k)) pulses.set(k, { at: clock(p.t * 1000), why: p.why, n: p.n });
    }
    for (const m of ['walk', 'ride'] as const) { const w = r[m].why, k = `${m}: ${w?.replace(/\d[\d,.]*/g, '#')}`; if (w && !whys.has(k)) whys.set(k, `${clock(f.t)}: ${w}`); }
  }
  return { first: clock(rec.frames[0].t), last: clock(rec.frames.at(-1)!.t), sentences: [...sentences.values()], pulses: Object.fromEntries(pulses), whys: Object.fromEntries(whys) };
}

/** One tick on a store holding only `entities`, `env` and `events`. */
function once(now: number, entities: Entity[] = [], env: { key: string; value: unknown; t: number }[] = [], events: CityEvent[] = [], t: Tables = tables) {
  const store = new Store(), hour = new PresentHour(store, null, t);
  for (const source of new Set(entities.map((e) => e.source))) store.setEntities(source, 'all', entities.filter((e) => e.source === source));
  for (const e of env) store.setEnv({ ...e, source: 'weather-now', basis: 'observed' });
  if (events.length) store.setEvents('fixtures', 'all', events);
  const r = hour.tick(now), out = new Map<string, Said>(); said(store, out, now);
  return { sentences: [...out.values()], walk: r?.walk.why, ride: r?.ride.why, pulses: r?.pulses.map((p) => p.why) ?? [] };
}

const out: Record<string, unknown> = { city: CITY.id };
// 1. the recorded hours as they are
out.am = replay(am); out.pm = replay(pm);

// 2. Sydney's morning of 8 December as recorded, occupancy and all: each sentence as first said
if (live) out.live = replay(live, undefined, false);
// and the morning of 7 December with a line's buses reporting standing room only, which the history does not keep: Sydney only,
// the one city whose feeds give the categories in people (stations.json's sources). The line is one whose model has under 1%
// standing at 8 am on a weekday, which no line reporting standing room only on the morning of 8 December has: of those with
// 40 arrivals or more behind the hour, the one with the most buses in the recording's first 20 minutes.
const lines = tables.stations.fullness?.lines ?? [];
if (lines.length) {
  const i = tables.stations.fullness!.categories.indexOf('STANDING_ROOM_ONLY'), rec = loadRecorded(am), buses = new Map<string, Set<string>>();
  for (const f of rec.frames) if (f.t <= rec.frames[0].t + 20 * 60e3) for (const e of f.entities) if (e.kind === 'bus') (buses.get(e.label) ?? buses.set(e.label, new Set()).get(e.label)!).add(e.id);
  const low = lines.filter((l) => l.mode === 'bus' && (l.weekday?.[8]?.[i] ?? 1) < 0.005 && (l.arrivals?.weekday?.[8] ?? 0) >= 40).sort((a, b) => (buses.get(`Route ${b.line.split('_')[1]}`)?.size ?? 0) - (buses.get(`Route ${a.line.split('_')[1]}`)?.size ?? 0))[0];
  const lowLabel = `Route ${low.line.split('_')[1]}`;
  out.underOne = { route: low.line, ...replay(am, (es) => es.map((e) => (e.kind === 'bus' && e.label === lowLabel ? { ...e, props: { ...e.props, route: low.line, occupancy: 'STANDING_ROOM_ONLY' } } : e))) };
}

// 3. weather that no record of 7 December gives: rain at 3 mm an hour at 8:30 am
const wet = at('2026-12-07', 8.5, TZ);
out.rain = once(wet, [], [{ key: 'weather', value: { tempC: 19, feelsC: 18, precipMmH: 3, gustMps: 6, windMps: 4 }, t: wet - 5 * 60e3 }]);

// 4. a fixture that no record of 7 December gives, at the city's largest ground with stations serving it, at 7:30 pm
const serving = new Set(tables.stations.stations.flatMap((s) => ((s as { venues?: { id: string }[] }).venues ?? []).map((v) => v.id)));
const ground = (tables.stations.venues ?? []).filter((g) => g.capacity && serving.has(g.id)).sort((a, b) => b.capacity! - a.capacity!)[0];
const start = at('2026-12-07', 19.5, TZ);
out.ground = { ground, ...once(start - 30 * 60e3, [], [], [{ id: 'sample', kind: 'sports', source: 'sample', title: 'Home v Away', place: ground.name, lat: ground.lat, lon: ground.lon, t: start - 86400e3, start, severity: 1 } as CityEvent]) };

// 5. Melbourne's counters and weather as the store held them at 12:42 am on 8 December
if (snapshot) {
  const s = JSON.parse(gunzipSync(readFileSync(snapshot)).toString()) as { now: number; up: Entity[]; env: { key: string; value: unknown; t: number }[] };
  out.night = { now: clock(s.now), weather: s.env[0].value, ...once(s.now, s.up, s.env) };
  // the same counts and weather moved four days on, to Friday 11 December, and with the stepped-down feed's since unknown
  const d = 4 * 86400e3;
  out.nightFriday = once(s.now + d, s.up.map((e) => ({ ...e, t: e.t + d })), s.env.map((e) => ({ ...e, t: e.t + d })));
  const unknown = s.up.map((e) => { const q = e.props?.quality as { feed?: { state: string; since?: number } } | undefined; return q?.feed && q.feed.state !== 'counted' ? { ...e, props: { ...e.props, quality: { ...q, feed: { ...q.feed, since: undefined } } } } : e; });
  out.nightNoSince = once(s.now, unknown, s.env).sentences.filter((x) => !/counted/.test(x.text));
}
console.log(JSON.stringify(out, null, 1));
