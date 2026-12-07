// People on foot and on wheels (docs/ACTIVE_TRAVEL_PLAN.md): the groundwork every later workstream builds on.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../web/src/engine/codec.ts';
import { BASES, KEY_LIMIT, KINDS, people, readPTile, volumeCode, type PLink } from '../shared/movement/ptile.ts';
import { checkParameters, isFallback, leaves, loadParameters, use } from '../shared/movement/parameters.ts';
import { LAYERS } from '../web/src/live/layers.ts';
import { CITY } from '../shared/city.ts';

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
    expect(p.first[p.count]).toBe(tile.s.v.length / 4);
  });
  it('keep the head empty and the letters of a mesh unused', () => { expect(tile.head).toEqual({}); for (const k of ['p', 'a', 'i']) expect(tile.s[k]).toBeUndefined(); });
  it('refuse sections that are not a p tile', () => {
    expect(() => readPTile({ ...tile.s, e: new Uint16Array(4) }, 0, 0)).toThrow(/section e/);
    expect(() => readPTile({ ...tile.s, d: (tile.s.d as Uint8Array).subarray(8) }, 0, 0)).toThrow(/disagree/);
    const d = (tile.s.d as Uint8Array).slice(); d[0] = 0; expect(() => readPTile({ ...tile.s, d }, 0, 0)).toThrow(/kind 0/);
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
    expect(checkParameters(bad)).toEqual(['speed.walk.mean: a value whose standing is M must be null', 'speed.run.sd: null without why and fallback', 'reach.betweenness.radius: no src']);
  });
});

describe('layers', () => {
  const src = readFileSync(new URL('../web/src/live/layers.ts', import.meta.url), 'utf8');
  it('define the contract\'s layers for people on foot and riding, and the estimated flow', () => {
    for (const [id, name, group, on, note] of [['walking', 'People on foot', 'Moving', true, 'simulated'], ['riding', 'People riding', 'Moving', true, 'simulated'], ['active-flow', 'Walking and riding, estimated', 'Streets', false, 'estimated']] as const)
      expect(src).toMatch(new RegExp(`id: '${id}', name: '${name}', group: '${group}', on: ${on},.*note: '${note}', where: \\[\\] \\}`));
  });
  it('offer none of them while no city has p tiles', () => { for (const id of ['walking', 'riding', 'active-flow']) expect(LAYERS.map((l) => l.id)).not.toContain(id); });
  it.runIf(CITY.id === 'melbourne')('show Melbourne\'s pedestrian counters as walking and riding counters, delayed, as they were', () =>
    expect(LAYERS.find((l) => l.id === 'people')).toMatchObject({ name: 'Walking and riding counters', group: 'Streets', on: true, kinds: ['sensor'], note: 'delayed', sources: /^com-pedestrian/ }));
});
