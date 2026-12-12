// Under-fives among the walkers (Viveka, 12 December 2026: "Children under 5 should be in all the places children go"). Each is
// drawn with an adult walker's place, in a pram, carried, or walking beside, never alone; their share of the people on foot
// follows VISTA by the hour, less in the central city and more on a park's paths on a weekday (people-plan.ts YOUNG_SHARE).
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { decodeTile } from '../web/src/engine/codec.ts';
import { readPTile } from '../shared/movement/ptile.ts';
import { parameters } from '../shared/movement/parameters.ts';
import { FAMILY, KIND, YOUNG_CENTRE, YOUNG_FORMS, YOUNG_PARK, YOUNG_SHARE, defaultRhythms, placeAt, plan, writeDensity, youngShare, type Moment, type Stream } from '../web/src/engine/people-plan.ts';
import { FIG_V, LATTICE, MARK_F, MARK_V } from '../web/src/engine/people-gl.ts';
import { WALKER_PARTS, walkerGeometry } from '../web/src/engine/figures.ts';
import * as THREE from 'three';

const F = new URL('./fixtures/movement/', import.meta.url);
const raw = gunzipSync(readFileSync(new URL('p/0_0.bin.gz', F))), dec = decodeTile(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer);
const tile = readPTile(dec.s, 0, 0), P = parameters(JSON.parse(readFileSync(new URL('../shared/movement/parameters.json', import.meta.url), 'utf8'))), D = defaultRhythms(P);
const at = (day: Moment['day'], hour: number): Moment => ({ day, hour, reading: null, field: {}, school: day === 'weekday', bell: 0 });
const walker = (o: Partial<Stream> = {}) => ({ kind: KIND.walker, centre: 0, park: false, ...o }) as Stream;

describe('the under-fives\' share', () => {
  it('follows VISTA by the hour: most in the morning, few in the evening, none in the small hours', () => {
    expect(youngShare(walker(), at('weekday', 10.5))).toBeCloseTo(YOUNG_SHARE.weekday[10] / 100, 6);
    expect(youngShare(walker(), at('weekday', 10.5))).toBeGreaterThan(0.06);
    expect(youngShare(walker(), at('weekday', 21.5))).toBeLessThan(0.02);
    for (const h of [1.5, 2.5, 3.5]) expect(youngShare(walker(), at('weekday', h))).toBe(0);
    expect(youngShare(walker(), at('saturday', 12.5))).toBeCloseTo(YOUNG_SHARE.weekend[12] / 100, 6);
    expect(youngShare(walker(), at('sunday', 12.5))).toBe(youngShare(walker(), at('saturday', 12.5)));
  });

  it('is less in the central city, least at a weekday\'s peaks', () => {
    const out = youngShare(walker(), at('weekday', 8.5)), inn = youngShare(walker({ centre: 1 }), at('weekday', 8.5));
    expect(inn / out).toBeCloseTo(YOUNG_CENTRE.peak, 6);
    expect(youngShare(walker({ centre: 1 }), at('weekday', 12.5)) / youngShare(walker(), at('weekday', 12.5))).toBeCloseTo(YOUNG_CENTRE.offPeak, 6);
    expect(youngShare(walker({ centre: 1 }), at('saturday', 12.5)) / youngShare(walker(), at('saturday', 12.5))).toBeCloseTo(YOUNG_CENTRE.weekend, 6);
    expect(youngShare(walker({ centre: 0.5 }), at('weekday', 8.5))).toBeCloseTo(out * (1 + (YOUNG_CENTRE.peak - 1) * 0.5), 6);
  });

  it('is more on a park\'s paths on a weekday, fewer at the weekend', () => {
    expect(youngShare(walker({ park: true }), at('weekday', 10.5)) / youngShare(walker(), at('weekday', 10.5))).toBeCloseTo(YOUNG_PARK.weekday, 6);
    expect(youngShare(walker({ park: true }), at('sunday', 10.5)) / youngShare(walker(), at('sunday', 10.5))).toBeCloseTo(YOUNG_PARK.weekend, 6);
  });

  it('is none among runners and riders', () => {
    for (const kind of [KIND.runner, KIND.rider, KIND.pushing]) expect(youngShare(walker({ kind }), at('weekday', 10.5))).toBe(0);
  });

  it('marks each stream central by its distance from the city\'s middle, and a park\'s path by its rhythm', () => {
    const pl = plan({ tile, P, D, movement: null, strides: [1] });
    for (const st of pl.streams) {
      const d = Math.hypot(st.mx, st.mz);
      if (d <= YOUNG_CENTRE.inner) expect(st.centre).toBe(1); else if (d >= YOUNG_CENTRE.outer) expect(st.centre).toBe(0); else expect(st.centre).toBeGreaterThan(0);
      expect(st.park).toBe(st.rhythm === D.park || st.rhythm.weather === 'recreation');
    }
    expect(pl.streams.some((st) => st.park)).toBe(true);
  });
});

describe('an under-five on the lattice', () => {
  const pl = plan({ tile, P, D, movement: null, strides: [1] }), m = at('weekday', 10.5);
  writeDensity(pl, () => m);
  // a share well above VISTA's, so that a few thousand places give the forms' mix closely, and every place full
  const Q = { ...pl, dyn: pl.dyn.slice() }; for (const st of Q.streams) { Q.dyn[st.i * 8] = 1; Q.dyn[st.i * 8 + 1] = 0; Q.dyn[st.i * 8 + 7] = st.kind === KIND.walker ? 0.5 : 0; }
  const origin = tile.origin as [number, number];
  const placed = Array.from({ length: 6 }, (_, k) => [...Q.slots[1]].map((s) => placeAt(Q, 1, s, k * 600 + 17, 0, origin))).flat().filter((r) => r.on);

  it('goes only with an adult walker: never with a runner, a rider or a school child', () => {
    expect(placed.length).toBeGreaterThan(1000);
    for (const r of placed) if (r.family !== FAMILY.none) { expect(r.kind).toBe(KIND.walker); expect(r.variant).toBe(false); }
  });

  it('comes with the share of adults the stream gives, in a pram, carried or walking as YOUNG_FORMS gives', () => {
    const adults = placed.filter((r) => r.kind === KIND.walker && !r.variant), fam = adults.filter((r) => r.family !== FAMILY.none);
    expect(fam.length / adults.length).toBeCloseTo(0.5, 1);
    const share = (f: number) => fam.filter((r) => r.family === f).length / fam.length;
    expect(share(FAMILY.pram)).toBeCloseTo(YOUNG_FORMS.pram, 1); expect(share(FAMILY.carried)).toBeCloseTo(YOUNG_FORMS.carried, 1); expect(share(FAMILY.walking)).toBeCloseTo(YOUNG_FORMS.walking, 1);
    expect(YOUNG_FORMS.pram + YOUNG_FORMS.carried + YOUNG_FORMS.walking).toBeCloseTo(1, 9);
  });

  it('is written as each stream\'s share of adults with one, which the near figures copy with the rest of the stream', () => {
    for (const st of pl.streams) { const y = youngShare(st, m); expect(pl.dyn[st.i * 8 + 7]).toBeCloseTo(y / (1 - y), 6); }
  });
});

describe('the shaders', () => {
  it('cut the forms where people-plan.ts does, and draw the child with the adult in the mark and the figure', () => {
    expect(LATTICE).toContain(`u<${YOUNG_FORMS.pram.toFixed(3)}?1.:u<${(YOUNG_FORMS.pram + YOUNG_FORMS.carried).toFixed(3)}?2.:3.`);
    expect(LATTICE).toMatch(/fFam=0\.; if\(fKind<\.5&&fVar<\.5&&hk\(fKm,fS,11u\)<sd\.w\)/);
    expect(MARK_V).toContain('vSplit=w/W'); expect(MARK_F).toContain('vFam<1.5');
    expect(FIG_V).toContain('else if(fFam>.5) underFive('); expect(FIG_V).toContain('void underFive(');
  });

  it('give a walker eleven parts, five of them the under-five\'s', () => {
    const g = walkerGeometry(THREE), fig = g.getAttribute('fig');
    const parts = new Set<number>(); for (let i = 0; i < fig.count; i++) parts.add(fig.getX(i));
    expect(WALKER_PARTS).toBe(11); expect([...parts].sort((a, b) => a - b)).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]); expect(fig.count).toBe(88);
  });
});
