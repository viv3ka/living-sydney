// People on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md): the groundwork every later workstream builds on.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../web/src/engine/codec.ts';
import { BASES, KEY_LIMIT, KINDS, linkRef, people, readPTile, sameNode, volumeCode, type PLink } from '../shared/movement/ptile.ts';
import { checkParameters, isFallback, isPending, leaves, loadParameters, use } from '../shared/movement/parameters.ts';
import { LAYERS } from '../web/src/live/layers.ts';
import { offerPeopleLayers } from '../web/src/live/people-layers.ts';
import { CITY } from '../shared/city.ts';
import { KINDS as FILE_KINDS, kindOf, validate } from '../shared/movement/validate.ts';
import { NO_READING, OCCUPANCY, ratioByte, ratioOf, trustByte, trustOf } from '../shared/movement/shapes.ts';
import { execFileSync } from 'node:child_process';

// The fixture tile was written by the bake's own codec (tools/bake/ptile_fixture.py) from hand-made links; expected.json is
// what tools/bake/ptile.py reads back from it, and tools/bake/tests/test_ptile.py checks the same file against the same tile.
const F = new URL('./fixtures/movement/', import.meta.url);
const raw = gunzipSync(readFileSync(new URL('p/0_0.bin.gz', F))), tile = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer);
const expected = JSON.parse(readFileSync(new URL('expected.json', F), 'utf8')) as { tile: [number, number]; links: PLink[] };

describe('p tiles', () => {
  const p = readPTile(tile.s, ...expected.tile), links = p.links();
  it('decode through the page\'s own decoder into the links the bake wrote, field by field', () => {
    expect(links.length).toBe(expected.links.length);
    for (let i = 0; i < links.length; i++) for (const k of Object.keys(expected.links[i]) as (keyof PLink)[]) expect(links[i][k], `link ${expected.links[i].id}: ${k}`).toEqual(expected.links[i][k]);
    expect(links).toEqual(expected.links);
  });
  it('carry every kind, crossing, node and basis of the contract', () => {
    expect(new Set(links.map((l) => l.kind))).toEqual(new Set(KINDS.slice(1)));
    expect(new Set(links.map((l) => l.crossing).filter(Boolean))).toEqual(new Set(['signalised', 'marked', 'unmarked']));
    expect(new Set(links.flatMap((l) => l.nodes))).toEqual(new Set([null, 'station', 'stop', 'wharf']));
    expect(new Set(links.flatMap((l) => [l.walkWeek!.basis, l.rideWeek!.basis]))).toEqual(new Set(BASES));
    expect(links.some((l) => l.ends.includes(KEY_LIMIT - 1)) && links.some((l) => l.id === KEY_LIMIT - 1)).toBe(true);
    // riders walk their bicycles only where both may go, so a reader that ignores the bit sees a link riders may use
    expect(links.some((l) => l.push) && links.every((l) => !l.push || (l.walk && l.ride))).toBe(true);
    expect(p.first[p.count]).toBe(tile.s.v.length / 4);
  });
  it('keep the head empty and the letters of a mesh unused', () => { expect(tile.head).toEqual({}); for (const k of ['p', 'a', 'i']) expect(tile.s[k]).toBeUndefined(); });
  it('refuse sections that are not a p tile', () => {
    expect(() => readPTile({ ...tile.s, e: new Uint16Array(4) }, 0, 0)).toThrow(/section e/);
    expect(() => readPTile({ ...tile.s, d: (tile.s.d as Uint8Array).subarray(8) }, 0, 0)).toThrow(/disagree/);
    const d = (tile.s.d as Uint8Array).slice(); d[0] = 0; expect(() => readPTile({ ...tile.s, d }, 0, 0)).toThrow(/kind 0/);
  });
  it('read a link covered at the street (byte 2, bit 6) as a link at the street', () => {
    // the bit's meaning is the bake's (tools/bake/ptile.py); the page's decoder does not read it yet, and it changes nothing it reads
    const d = (tile.s.d as Uint8Array).slice();
    for (let i = 0; i < d.length; i += 8) if (!(d[i + 1] & 64)) d[i + 2] |= 64;
    const got = readPTile({ ...tile.s, d }, ...expected.tile).links();
    expect(got).toEqual(expected.links);
    expect(got.filter((l) => !l.tunnel).length).toBeGreaterThan(10);
  });
  it('read a tile with section f (the walkability features, city17) as the same tile without it', () => {
    // pf/0_0.bin.gz is the fixture's links with section f (tools/bake/ptile_fixture.py); the page's decoder does not read f
    const rf = gunzipSync(readFileSync(new URL('pf/0_0.bin.gz', F))), tf = decodeTile(rf.buffer.slice(rf.byteOffset, rf.byteOffset + rf.byteLength) as ArrayBuffer);
    expect(tf.s.f).toBeInstanceOf(Uint8Array); expect((tf.s.f as Uint8Array).length).toBe(expected.links.length * 4);
    const got = readPTile(tf.s, ...expected.tile);
    expect(got.links()).toEqual(expected.links);
    for (const k of ['v', 'n', 'd', 'e', 'u', 'w', 'r']) expect(tf.s[k], k).toEqual(tile.s[k]);
  });
  it('join two link ends only where the key and the point are both the same', () => {
    let shared = 0;
    for (const a of links) for (const b of links) for (const ea of [0, 1] as const) for (const eb of [0, 1] as const)
      if ((a !== b || ea !== eb) && a.ends[ea] === b.ends[eb]) { expect(sameNode(a, ea, b, eb), `${a.id} and ${b.id}`).toBe(true); shared++; }
    expect(shared).toBeGreaterThan(10);
    const bridge = links.find((l) => l.bridge)!, path = links.find((l) => l.ends[1] === bridge.ends[0])!;
    expect(sameNode(path, 1, bridge, 0)).toBe(true);
    const below = { ...bridge, line: bridge.line.map(([e, h, s, a]) => [e, h - 4.5, s, a] as [number, number, number, number]) };
    expect(sameNode(path, 1, below, 0), 'the same key under the deck is another node').toBe(false);
    expect(sameNode(path, 1, bridge, 1)).toBe(false);
    expect(linkRef(0, -3, KEY_LIMIT - 1)).toBe('0_-3:2147483647');
  });
  it('read volumes as the contract says: 5% a step, 255 about 300,000', () => {
    expect(people(0)).toBe(0); expect(people(255)).toBeGreaterThan(300_000); expect(people(255)).toBeLessThan(306_000);
    expect(people(101) / people(100)).toBeCloseTo(1.0507, 3);
    for (const l of expected.links) if (l.walkWeek) expect(volumeCode(people(l.walkWeek.volume))).toBe(l.walkWeek.volume);
  });
});

describe('parameters', async () => {
  const P = await loadParameters(), all = leaves(P);
  it('give every value a source and a standing, and leave null what no source the report trusts supports', () => {
    expect(checkParameters(P)).toEqual([]);
    expect(all.length).toBeGreaterThan(80);
    for (const [at, p] of all) if (['M', 'X', 'assumed'].includes(p.standing)) expect(p.value, at).toBeNull();
    expect(isFallback(P.speed.walk.pram)).toBe(true); expect(use(P.speed.walk.pram)).toBe(1.0); expect(use(P.speed.walk.mean)).toBe(1.34);
  });
  it('take the decay of walks to school and of visitors from G\'s fit of VISTA, and leave nothing pending', () => {
    for (const k of ['school', 'visitors'] as const) { const p = P.reach.walkDecay[k]; expect(p.standing).toBe('computed'); expect(p.value).toBeGreaterThan(0); expect(isFallback(p)).toBe(false); expect(p.src).toMatch(/VISTA.*workstream G/); }
    expect(all.filter(([, p]) => isPending(p)).map(([at]) => at)).toEqual([]);
  });
  it('copy the report\'s eight rhythms exactly', () => {
    const md = readFileSync(new URL('../docs/active-travel/research-methods.md', import.meta.url), 'utf8'), block = md.slice(md.indexOf('hour          0')).split('```')[0];
    const rows = Object.fromEntries(block.split('\n').slice(1).filter((l) => l.trim()).map((l) => { const m = l.trim().match(/^(\w+)\.?\s+(wd|we)\s+(.*)$/)!; return [`${m[1]} ${m[2]}`, m[3].split(/\s+/).map(Number)]; }));
    const name = { commuter: 'commuter', recreation: 'recreat', retail: 'retail', nightlife: 'nightlife' } as const;
    for (const [k, short] of Object.entries(name)) { expect(P.rhythms[k as keyof typeof name].weekday.value).toEqual(rows[`${short} wd`]); expect(P.rhythms[k as keyof typeof name].weekend.value).toEqual(rows[`${short} we`]); }
  });
  it('give multipliers by mode and row, for walking and riding, commute, utility and recreation', () => {
    for (const mode of ['walk', 'ride'] as const) for (const row of ['commute', 'utility', 'recreation'] as const) expect(P.weather.some((m) => m.mode === mode && m.rows.includes(row) && m.when.startsWith('rain')), `${mode} ${row}`).toBe(true);
  });
  it('refuse a value from memory, a null without a fallback, and a value with no source', () => {
    const bad = structuredClone(P); bad.speed.walk.mean.standing = 'M'; (bad.speed.run.sd as { fallback?: unknown }).fallback = undefined; bad.reach.betweenness.radius.src = '';
    bad.reach.walkDecay.school.fallback = 1.5; Object.assign(bad.reach.walkDecay.visitors, { value: null, standing: 'pending', why: 'to be fitted', fitBy: undefined });
    expect(checkParameters(bad)).toEqual(['speed.walk.mean: a value whose standing is M must be null', 'speed.run.sd: null without why and fallback', 'reach.walkDecay.school: a value with a fallback', 'reach.walkDecay.visitors: a pending value is null, with why and fitBy and no fallback', 'reach.betweenness.radius: no src']);
  });
});

describe('layers', () => {
  const src = readFileSync(new URL('../web/src/live/layers.ts', import.meta.url), 'utf8');
  it('define the contract\'s layers for people on foot and riding, and the estimated flow', () => {
    for (const [id, name, group, on, note] of [['walking', 'People on foot', 'Moving', true, 'simulated'], ['riding', 'People riding', 'Moving', true, 'simulated'], ['active-flow', 'Walking and riding, estimated', 'Streets', false, 'estimated']] as const)
      expect(src).toMatch(new RegExp(`id: '${id}', name: '${name}', group: '${group}', on: ${on},.*note: '${note}' \\}`));
  });
  // workstream R offers them where meta.json lists p tiles (web/src/live/people-layers.ts; tests/people.test.ts)
  it('offer none of them in a city without p tiles', () => { offerPeopleLayers({ tiles: {} }); for (const id of ['walking', 'riding', 'active-flow']) expect(LAYERS.map((l) => l.id)).not.toContain(id); });
  it.runIf(CITY.id === 'melbourne')('show Melbourne\'s pedestrian counters as walking and riding counters, delayed, as they were', () =>
    expect(LAYERS.find((l) => l.id === 'people')).toMatchObject({ name: 'Walking and riding counters', group: 'Streets', on: true, kinds: ['sensor'], note: 'delayed', sources: /^com-pedestrian/ }));
});

// The samples (tools/movement/make_samples.py) are invented for shape: one good and one bad of each file in the contract.
describe('the validator', () => {
  const S = new URL('samples/', F), read = (f: string) => JSON.parse(readFileSync(new URL(f, S), 'utf8'));
  const melbourne = JSON.parse(readFileSync(new URL('../shared/cities/melbourne.json', import.meta.url), 'utf8')).bounds;
  const kinds = ['counts', 'stations', 'movement', 'reading'] as const;
  it("tells a file's kind from its name", () => {
    expect(kinds.map((k) => kindOf(`a/b/${k}.valid.json`))).toEqual(kinds);
    expect(kindOf('shared/movement/parameters.json')).toBe('parameters'); expect(kindOf('trees.json')).toBeNull(); expect(FILE_KINDS).toContain('reading');
  });
  it('passes every good sample, and parameters.json', () => {
    for (const k of kinds) expect(validate(k, read(`${k}.valid.json`)), k).toEqual([]);
    expect(validate('counts', read('counts.valid.json'), melbourne)).toEqual([]);
    expect(validate('parameters', JSON.parse(readFileSync(new URL('../shared/movement/parameters.json', import.meta.url), 'utf8')))).toEqual([]);
  });
  it('finds what is wrong with the bad counts: a closed licence, a zero for an hour not counted, a site in the wrong city', () =>
    expect(validate('counts', read('counts.invalid.json'), melbourne)).toEqual([
      'sources[0].licence: "CC BY-NC 4.0" is not open enough for the geowiki: no NC, ND or all rights reserved',
      "sites[0].id: pedestrian:4 does not begin with its source's id, com-pedestrian-hourly:",
      'sites[0].mode: "run" is not one of walk, ride',
      "sites[0]: -33.87, 151.21 is outside the city's bounds",
      'sites[0].period: ["2026-11","2025-12"] is not two months YYYY-MM in order',
      'sites[0].weekday[3]: -1 is not 0 or more',
      'sites[0].saturday: 23 items, not 24',
      'sites[0].forward: shares where dirs says the site does not count by direction',
      'sites[1].src: 3 points at nothing: the list has 1',
      'sites[1].weekday: every hour null though days says 10 were counted',
      'sites[1].dirs: the same direction twice',
      'sites: pedestrian:4 twice',
    ]));
  it('finds what is wrong with the bad stations, and their fullness', () =>
    expect(validate('stations', read('stations.invalid.json'))).toEqual([
      'stations[0].kind: "platform" is not one of station, stop, wharf',
      'stations[0].modes: empty',
      'stations[0].nodes[0]: 4294967295 is not 0 to 2147483647',
      'stations[0].alight.basis: "guess" is not one of count, model, spread',
      'stations[0].perService.src: 2 points at nothing: the list has 1',
      "fullness.categories: not the feeds' 7 categories in their order",
      'fullness.people.suburban.range[0]: fewest above most',
      'fullness.lines[0].weekday[0]: sums to 1.1, not one',
    ]));
  it('finds what is wrong with the bad movement.json', () =>
    expect(validate('movement', read('movement.invalid.json'))).toEqual([
      "volume.per: 10, not 14: the p tile's volume byte is 2^(v/14) − 1",
      'sources[0]: not null: source 0 means none',
      'sources[1].fit.withinTwo: 3 is not 0 to 2',
      'sources[1].fit.median: -0.5 is not 0 or more',
      'sources[1].fit.how: not a word',
      'classes[1].weekday: sums to 2, not one',
      'classes[1].tidal[0]: 2 is not -1 to 1',
      'classes[1].daylight: 1.5 is not 0 to 1',
      'classes[1].weather: "shopping" is not one of commute, utility, recreation',
      'classes[1].scooter: a share on scooters belongs to a riding class only',
      'classes[2].mode: "run" is not one of walk, ride',
      'classes[3].scooter: 1.5 is not 0 to 1',
      'classes: walk-centre-weekday twice',
      'fit.walk.withinTwo: 38 is not 0 to 37',
      'fit.walk.terms: not a word',
    ]));
  it('finds what is wrong with the bad reading', () =>
    expect(validate('reading', read('reading.invalid.json'))).toEqual([
      'day: "tuesday" is not one of weekday, saturday, sunday, holiday',
      'school: not true or false',
      'sun: sunrise after sunset',
      'walk.commute: -1 is not 0 or more',
      'walk.shopping: "shopping" is not one of commute, utility, recreation',
      'field.walk.ratio: 11 bytes for 4 × 3 cells',
      'field.walk.trust: not base64',
      'field.walk.from: a byte other than 0 nothing, 1 counters, 2 vehicles',
      'pulses[0].why: not a word',
    ]));
  it("reads and writes the field's bytes as the contract says, for L and R alike", () => {
    expect(ratioOf(128)).toBe(1); expect(ratioOf(0)).toBe(1 / 16); expect(ratioOf(160)).toBe(2); expect(ratioOf(96)).toBe(0.5);
    expect(ratioOf(255)).toBeCloseTo(15.66, 2); expect(ratioOf(129) / ratioOf(128)).toBeCloseTo(1.0219, 4);
    for (let b = 0; b < 256; b++) { expect(ratioByte(ratioOf(b))).toBe(b); expect(trustByte(trustOf(b))).toBe(b); }
    expect([ratioByte(0), ratioByte(-1), ratioByte(0.01), ratioByte(1000)]).toEqual([0, 0, 0, 255]);
    expect([trustOf(0), trustOf(255), trustByte(-0.5), trustByte(2), trustByte(0.5)]).toEqual([0, 1, 0, 255, 128]);
  });
  it('accepts no reading at all, as the page must', () => expect(validate('reading', { t: 0, day: 'weekday', school: false, sun: [6, 20], ...NO_READING })).toEqual([]));
  it('uses the categories the vehicle feeds report', () => {
    for (const f of ['_tfnsw.ts', '_ptv.ts']) expect(readFileSync(new URL(`../server/src/adapters/transit/${f}`, import.meta.url), 'utf8')).toContain(`export const OCCUPANCY = ${JSON.stringify(OCCUPANCY).replace(/"/g, "'").replace(/,/g, ', ')};`);
  });
  it('runs from the shell, exiting 1 on a bad file and 0 on good ones', () => {
    const run = (...a: string[]) => { try { return { out: execFileSync('npx', ['tsx', 'tools/movement/validate.ts', ...a], { encoding: 'utf8' }), code: 0 }; } catch (e) { return { out: (e as { stdout: string }).stdout, code: (e as { status: number }).status }; } };
    const dir = 'tests/fixtures/movement/samples/';
    expect(run(...kinds.map((k) => `${dir}${k}.valid.json`))).toEqual({ out: kinds.map((k) => `${dir}${k}.valid.json: a good ${k} file\n`).join(''), code: 0 });
    const bad = run('--city', 'melbourne', `${dir}stations.valid.json`);
    expect(bad).toEqual({ out: `${dir}stations.valid.json: stations[0]: -33.88, 151.21 is outside the city's bounds\n`, code: 1 });
  }, 30_000);
});
