// A mark far off and the person it becomes are one card of one deck (folk/deck.ts): the shader finds the card as the page does, and its
// colours are those its clothes come to.
import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { Decks, coloursOf, evenly, seenOf, tall, type Street } from '../web/src/engine/folk/deck.ts';
import { CARDS, CARD, COLS, LINE, ROWS } from '../web/src/engine/folk/deck-gl.ts';
import { MODELS, model } from '../web/src/engine/folk/models.ts';
import { CAST } from '../web/src/engine/folk/people.ts';
import { OUTFITS, lin, toneAt } from '../web/src/engine/folk/folk-gl.ts';
import { MARK_V } from '../web/src/engine/people-gl.ts';

const models = Array.from({ length: MODELS }, (_, i) => (CAST[i] ? model(i) : null)), seen = CAST.map((k, i) => seenOf(k, models[i]!.levels[0]));
const street = (key: string, centre = 1): Street => ({ key, steps: false, noChild: false, scene: { city: 'sydney', centre, km: 2, place: { centre: 0.7, shops: 0.3 }, weekend: false, hour: 12, access: 0.67 } });
const decks = () => { const D = new Decks(THREE, 'sydney', false); models.forEach((m, i) => m && D.learn(i, m.levels[0])); return D; };
const settle = (D: Decks, hour: number) => { for (let i = 0; i < 4000; i++) D.tend(hour, false); };
const texel = (D: Decks, r: number, i: number, part: number) => { const o = ((r * (CARDS / LINE) + Math.floor(i / LINE)) * LINE * COLS + (i % LINE) * COLS + part) * 4; return [...(D.tex.image.data as Uint8Array).subarray(o, o + 4)]; };

describe('the decks of people', () => {
  it('ask each question of their cards evenly', () => { for (const k of [1, 22, 24, 40, 47, 137]) { const v = Array.from({ length: CARDS }, (_, i) => evenly(i, k)).sort((a, b) => a - b); v.forEach((x, i) => { expect(x).toBeGreaterThanOrEqual(i / CARDS); expect(x).toBeLessThan((i + 1) / CARDS); }); } });
  it('write for the marks the same people they hand to the page', () => {
    const D = decks(), S = street('a'), r = D.of(S, 0, false, false); settle(D, 13); const clothes = OUTFITS.length; expect(clothes).toBe(12);
    for (const i of [0, 77, 255, 256, 511]) { const p = D.card(r, i)[0], t = texel(D, r, i, 2); expect(t[3]).toBe(Math.round((tall(p) / 2.2) * 255)); expect(Math.max(...t.slice(0, 3))).toBeGreaterThan(10); }
  });
  it('change few of their people from one quarter of an hour to the next', () => {
    const D = decks(), r = D.of(street('a'), 0, false, false); settle(D, 13); const was = Array.from({ length: CARDS }, (_, i) => D.card(r, i)[0].c); settle(D, 13.25); const now = was.filter((c, i) => c === D.card(r, i)[0].c).length; expect(now).toBeGreaterThan(CARDS * 0.9);
  });
  it('find the deck of each kind by one number, as the marks\' shader takes it apart', () => {
    const D = decks(), S = street('a'), code = D.code(S, 0, false), q = code - 1; expect(q % ROWS).toBe(D.of(S, 0, false, false)); expect(Math.floor(q / ROWS)).toBe(D.of(S, 0, true, false)); expect(CAST[D.card(Math.floor(q / ROWS), 5)[0].c].child).toBe(true);
    const b = D.code(S, 2, true) - 1; expect(CAST[D.card(b % ROWS, 3)[0].c].ride).toBeTruthy(); expect(code).toBeLessThan(2 ** 24); expect(MARK_V).toContain('hk(fKm,fS,64u)'); expect(CARD).toContain('uDeck');
  });
  it('share a deck of the same kind when there are no more', () => { const D = decks(); for (let i = 0; i < ROWS + 20; i++) { const r = D.of(street('k' + i), 0, false, false); expect(r).toBeLessThan(ROWS); } const r = D.of(street('last'), 1, false, false); expect(r).toBeLessThan(ROWS); });
  it('see what is worn: bare legs below shorts, hair behind a head and a face before it', () => {
    const part = (i: number, p: number, slot: number) => seen[i][p * 14 + slot], shorts = CAST.findIndex((k) => k.bottom === 'shorts' && !k.ride), long = CAST.findIndex((k) => k.bottom === 'wide' && !k.old && !k.hat);
    expect(part(shorts, 4, 0)).toBeGreaterThan(0.3); expect(part(long, 4, 0)).toBeLessThan(0.05); expect(part(long, 0, 0)).toBeGreaterThan(part(long, 1, 0) + 0.15);
    for (const s of seen) for (let p = 0; p < COLS; p++) expect(s.subarray(p * 14, p * 14 + 14).reduce((a, b) => a + b, 0)).toBeCloseTo(1, 4);
    const D = decks(), p = D.card(D.of(street('a'), 0, false, false), 9)[0]; for (const c of coloursOf(p, seen[p.c], OUTFITS.map((o) => o.map((h) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16))) as [number, number, number])))) for (const v of c) { expect(v).toBeGreaterThanOrEqual(0); expect(v).toBeLessThan(1); }
  });
  it('paint skin darker for a city than its light shows it', () => { for (const h of [0, 0.3, 0.6, 1]) { const c = toneAt(h); expect(c[0]).toBeGreaterThan(c[1]); expect(c[1]).toBeGreaterThan(c[2]); } expect(toneAt(1)[0]).toBeGreaterThan(toneAt(0)[0] * 3); });
});
