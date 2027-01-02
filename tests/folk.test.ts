import { describe, expect, it } from 'vitest';
import { CAST, HEIGHT, person } from '../web/src/engine/folk/people.ts';
import { PLACES, aided, centreAt, mixAt, outAt, pack, party, unpack, type Scene } from '../web/src/engine/folk/mix.ts';
import { simplify } from '../web/src/engine/folk/simplify.ts';

const TRIS = [1200, 680, 380, 210, 110, 60];
describe('the prototype people', () => {
  const all = CAST.map((k, i) => ({ k, m: person(k, i + 1) })), made = all.map(({ k, m }) => ({ k, m, L: simplify(m, TRIS) }));
  it('stand on the ground, about as tall as a person, with no number missing', () => {
    for (const { k, m } of all) { const y = m.pos.filter((_, i) => i % 3 === 1); expect(m.pos.every(Number.isFinite), k.name).toBe(true); expect(Math.min(...y)).toBeGreaterThan(-0.001); expect(Math.max(...y)).toBeGreaterThan(1.6); expect(Math.max(...y)).toBeLessThan(1.82); }
  });
  it('come down to each count of triangles asked for', () => {
    for (const { k, L } of made) { expect(L.length, k.name).toBe(TRIS.length + 1); TRIS.forEach((n, i) => { expect(L[i + 1].tris).toBeLessThanOrEqual(n); expect(L[i + 1].tris).toBeGreaterThan(n - 8); expect(L[i + 1].err).toBeGreaterThanOrEqual(L[i].err); }); }
  });
  it('slide each level onto the next exactly, and never from one limb or material to another', () => {
    for (const { k, L } of made) for (let i = 0; i + 1 < L.length; i++) {
      const at = new Set<string>(), faces = new Set<string>(), A = L[i], B = L[i + 1], key = (p: Float32Array, j: number, s: number) => `${p[j * s]},${p[j * s + 1]},${p[j * s + 2]}`, face = (ps: string[]) => ps.sort().join('|');
      for (let j = 0; j < B.verts; j++) at.add(key(B.a, j, 4) + ',' + B.a[j * 4 + 3]);
      for (let t = 0; t < B.index.length; t += 3) { const p = [0, 1, 2].map((c) => key(B.a, B.index[t + c], 4)); if (new Set(p).size === 3) faces.add(face(p)); }
      const slid = new Set<string>();
      for (let t = 0; t < A.index.length; t += 3) { const v = [0, 1, 2].map((c) => A.index[t + c]), p = v.map((j) => key(A.b, j, 3)); if (new Set(p).size < 3) continue; slid.add(face(p)); for (const j of v) expect(at.has(key(A.b, j, 3) + ',' + A.a[j * 4 + 3]), k.name).toBe(true); }
      for (const f of faces) expect(slid.has(f), `${k.name}, level ${i}`).toBe(true); expect(slid.size).toBe(faces.size);
    }
  });
  it('keep their knees at every level, and their elbows at all but the farthest', () => {
    for (const { k, L } of made) { if (k.bottom === 'mini' || k.bottom === 'midi') continue; /* the coarsest is drawn only past 200 m, where an elbow's bend is under two pixels: it need keep only its knees, to within the 10 cm a pixel covers */ for (const [Z, joints] of [[L[L.length - 2], [[2, 0.475], [3, 0.475], [4, 1.04], [5, 1.04]]], [L[L.length - 1], [[2, 0.475], [3, 0.475]]]] as const) for (const [chain, y] of joints) { let near = 9; for (let j = 0; j < Z.verts; j++) if (Math.round(Z.a[j * 4 + 3]) % 8 === chain) near = Math.min(near, Math.abs(Z.a[j * 4 + 1] - y)); expect(near, `${k.name}, chain ${chain}`).toBeLessThan(Z === L[L.length - 1] ? 0.1 : 0.06); } }
  });
  it('are as tall as Australians are: the tenths cut off at each end where the Bureau of Statistics found them', () => {
    const fr = (x: number) => x - Math.floor(x), bell: number[] = []; // as folk-gl.ts has it
    for (let i = 0; i < 20000; i++) { const [x, y, z] = [fr(i * 0.754877666), fr(i * 0.569840291), fr(i * 0.618033989)]; bell.push((fr(x * 57.31 + y * 13.7) + fr(y * 91.7 + z * 3.3) + fr(z * 43.9 + x * 7.1) - 1.5) * 2); }
    bell.sort((a, b) => a - b); for (const [k, lo, hi] of [['man', 1.66, 1.85], ['woman', 1.53, 1.71]] as const) { const [m, s] = HEIGHT[k]; expect(Math.abs(m + s * bell[2000] - lo)).toBeLessThan(0.012); expect(Math.abs(m + s * bell[18000] - hi)).toBeLessThan(0.012); }
  });
});

describe('who is in the street', () => {
  const hash = (a: number, b: number) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
  const crowd = (s: Scene, n = 12000) => Array.from({ length: n }, (_, i) => party(s, (k) => hash(i + 0.37, k))).flat(), share = <T,>(a: T[], f: (x: T) => boolean) => (100 * a.filter(f).length) / a.length;
  const at = (o: Partial<Scene> = {}): Scene => ({ city: 'melbourne', centre: 1, place: { centre: 1 }, weekend: false, hour: 8, access: 1, ...o });
  it('has shares that make a hundred, and a centre that fades into its suburbs', () => {
    for (const c of ['sydney', 'melbourne'] as const) { for (const p of [PLACES[c].centre, PLACES[c].suburbs, mixAt(c, 0.5)]) { expect(Object.values(p.from).reduce((a, b) => a + b, 0)).toBeCloseTo(100); expect(Math.min(...Object.values(p.from))).toBeGreaterThan(0); expect(Math.abs(p.ages.reduce((a, b) => a + b, 0) - 100)).toBeLessThan(0.2); } expect(centreAt(c, 0)).toBe(1); expect(centreAt(c, 20)).toBe(0); }
  });
  it('keeps a face whole in its one number', () => { for (let n = 0; n < 1 << 14; n++) expect(pack(unpack(n))).toBe(n); });
  it('deals the survey\'s kinds of people, and the Census\'s backgrounds', () => {
    for (const s of [at(), at({ hour: 13 }), at({ place: { park: 1 }, hour: 10.5, centre: 0 }), at({ place: { homes: 1 }, hour: 15, city: 'sydney' }), at({ place: { centre: 0.5, shops: 0.5 }, weekend: true, hour: 14 })]) {
      const who = crowd(s), out = outAt(s); for (const k of ['worker', 'childAlone', 'youth', 'adult', 'middle', 'old'] as const) expect(Math.abs(share(who, (p) => p.kind === k) - out[k]), `${k} at ${s.hour}`).toBeLessThan(2.5);
      expect(Math.abs(share(who, (p) => p.kind === 'parent' || p.kind === 'grandparent') - out.parent - out.grandparent)).toBeLessThan(2);
      for (const p of who) { const k = CAST[p.c]; expect(!!k.child).toBe(p.band === 0); if (k.old) expect(p.band).toBe(4); }
    }
    const s = at({ place: { homes: 1 }, centre: 0, hour: 18 }), who = crowd(s), mix = mixAt('melbourne', 0); for (const b of ['eastAsian', 'southAsian', 'british'] as const) expect(Math.abs(share(who, (p) => p.from === b) - mix.from[b])).toBeLessThan(2);
  });
  it('sends workers out before and after work and at lunch, children at the bell, grandparents to parks by day', () => {
    const w = (hour: number, place: Scene['place'] = { centre: 1 }) => outAt(at({ hour, place })); expect(w(8).worker).toBeGreaterThan(w(10.5).worker + 15); expect(w(13).worker).toBeGreaterThan(w(10.5).worker); expect(w(17.5).worker).toBeGreaterThan(w(15).worker); expect(outAt(at({ weekend: true, hour: 10 })).worker).toBeLessThan(6);
    expect(w(15, { homes: 1 }).childAlone).toBeGreaterThan(4 * w(12.5, { homes: 1 }).childAlone);
    const park = crowd(at({ place: { park: 1 }, hour: 11, centre: 0 }), 20000), street = crowd(at({ place: { homes: 1 }, hour: 8, centre: 0 }), 20000), g = (a: typeof park) => a.filter((p) => p.kind === 'grandparent').length / a.filter((p) => p.kind === 'grandparent' || p.kind === 'parent').length; expect(g(park)).toBeGreaterThan(2 * g(street));
  });
  it('has more people with mobility aids where the street is easy, and as many as the Survey of Disability finds at most', () => {
    const aid = (access: number) => { const old = crowd(at({ place: { homes: 1 }, hour: 10.5, centre: 0, access }), 30000).filter((p) => p.kind === 'old'); return share(old, (p) => !!CAST[p.c].aid || !!CAST[p.c].stick); }; const easy = aid(1), hard = aid(0); expect(Math.abs(easy - 12.9)).toBeLessThan(1.5); expect(Math.abs(hard - 3.2)).toBeLessThan(1.2); expect(aided(false, 1)).toBeLessThan(0.005);
  });
  it('gives skin the Australian sun: as measured on Brisbane forearms, and hardly anybody as pale as skin it never reaches', () => {
    const ita = (p: { who: number[] }) => p.who[2] * 95 - 50, mean = (a: number[]) => a.reduce((x, y) => x + y, 0) / a.length;
    for (const city of ['sydney', 'melbourne'] as const) for (const centre of [0, 1]) {
      const who = crowd(at({ city, centre, place: { homes: 1 }, hour: 12 })), british = who.filter((p) => p.from === 'british').map(ita), m = mean(british), sd = Math.sqrt(mean(british.map((x) => (x - m) ** 2)));
      expect(Math.abs(m - 26.6), `${city}: ${m}`).toBeLessThan(5); expect(sd).toBeGreaterThan(6); expect(sd).toBeLessThan(13); expect(Math.max(...who.map(ita))).toBeLessThan(37.1); expect(share(who, (p) => ita(p) > 34)).toBeLessThan(6); expect(mean(who.map(ita))).toBeLessThan(mean(british));
    }
  });
});
