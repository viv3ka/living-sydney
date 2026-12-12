// People at rest in parks (docs/active-travel/AT_REST_PLAN.md): the page's model and groups (web/src/engine/rest-plan.ts).
import { describe, expect, it } from 'vitest';
import { BASES, KIND, POSE, about, calendar, childChance, describePark, fillOf, group, localIn, peopleIn, readSTile, restMoment, rhythmAt, sunTimes, tileNow, WAYS, type Person, type RestFile, type RestMoment, type Rug } from '../web/src/engine/rest-plan.ts';
import { BODIES } from '../web/src/engine/figures.ts';

const flat = (v: number) => Array.from({ length: 96 }, () => v);
const peak = (at: number, v: number) => Array.from({ length: 96 }, (_, i) => (i === at ? v : 0));
const FILE: RestFile = {
  sources: [{ id: 'vista', name: "Victoria's travel survey" }, { id: 'vista-borrowed', name: "Victoria's travel survey, borrowed" }],
  rhythms: { residents: { weekday: flat(0.002), saturday: flat(0.006), sunday: flat(0.01), daylight: 1 }, workers: { weekday: flat(0.0001), daylight: 0 } },
  children: { free: { under5: 0.12, school: 0.22 }, after: { under5: 0.12, school: 0.26 }, school: { under5: 0.13, school: 0.02 } },
  groups: [0.35, 0.4, 0.15, 0.1],
  terms: [['2026-10-05', '2026-12-18', ['2026-11-03']]], holidays: ['2026-12-25', '2026-12-26'],
  how: "From the homes and jobs within reach and Victoria's travel survey.",
};
const at = (o: Partial<RestMoment> = {}): RestMoment => ({ day: 'sunday', hour: 14, school: false, band: 'free', sun: [5.9, 20.7], rec: 1, ...o });
const code = (n: number) => Math.round(14 * Math.log2(1 + n));

/** An s tile of `places` [east, south, size, rank, park, flags] in one or two parks. */
function sTile(places: [number, number, number, number, number, number][], parks: { kr: number; kj: number; cap: number; basis?: number; source?: number }[]) {
  const q = new Int16Array(places.length * 4), k = new Uint8Array(places.length * 4), z = new Uint8Array(parks.length * 8), u = new Uint32Array(parks.length);
  places.forEach(([x, s, g, r, p, f], i) => { q.set([x * 16, 3 * 16, s * 16, 8192], i * 4); k.set([g | ((i % 32) << 3), r, p, f], i * 4); });
  parks.forEach((p, i) => { z.set([code(p.kr), code(p.kj), 1, (p.basis ?? 1) | ((p.source ?? 0) << 2), p.cap & 255, p.cap >> 8, 50, 0], i * 8); u[i] = 1000 + i; });
  return readSTile({ q, k, z, u }, { names: parks.map((_, i) => (i ? null : 'Fitzroy Gardens')) }, 2, -3);
}

describe('people at rest: the tile', () => {
  it('reads places and parks as the bake writes them', () => {
    const t = sTile([[10, -20, 2, 0, 0, 1]], [{ kr: 9000, kj: 30000, cap: 300 }, { kr: 10, kj: 0, cap: 4, basis: 0, source: 1 }]);
    expect(t.n).toBe(1); expect(t.cx).toBe(2500); expect(t.cz).toBe(2500);
    expect(t.parks[0]).toMatchObject({ id: 1000, name: 'Fitzroy Gardens', kind: 1, basis: 'estimated', source: 0, cap: 300, area: 5000 });
    expect(t.parks[0].kr).toBeGreaterThan(9000 * 0.95); expect(t.parks[0].kr).toBeLessThan(9000 * 1.05);
    expect(t.parks[1]).toMatchObject({ name: null, basis: BASES[0], source: 1 });
  });
});

describe('people at rest: the moment', () => {
  it('knows term from holiday by the states\' calendar', () => {
    expect(calendar(FILE, '2026-12-11', 5)).toEqual({ day: 'weekday', school: true });
    expect(calendar(FILE, '2026-11-03', 2)).toEqual({ day: 'weekday', school: false });   // a day the schools are shut
    expect(calendar(FILE, '2026-12-21', 1)).toEqual({ day: 'weekday', school: false });   // the summer holidays
    expect(calendar(FILE, '2026-12-25', 5)).toEqual({ day: 'sunday', school: false });    // a public holiday is a Sunday
    expect(calendar(FILE, '2026-12-12', 6)).toEqual({ day: 'saturday', school: false });
  });
  it('lets the reading say the day, the schools and the sun, and the calendar otherwise', () => {
    const L = { date: '2026-12-11', dow: 5, hour: 10, offset: 11 };
    expect(restMoment(FILE, L, null, -37.81, 144.96)).toMatchObject({ day: 'weekday', school: true, band: 'school', rec: 1 });
    expect(restMoment(FILE, { ...L, hour: 16 }, null, -37.81, 144.96).band).toBe('after');
    const m = restMoment(FILE, L, { day: 'holiday', school: false, sun: [6, 20], walk: { recreation: 1.4 } }, -37.81, 144.96);
    expect(m).toMatchObject({ day: 'sunday', school: false, band: 'free', sun: [6, 20], rec: 1.4 });
  });
  it('works out the city\'s own date, hour and offset', () => {
    const L = localIn(Date.UTC(2026, 11, 12, 3, 30), 'Australia/Sydney');
    expect(L).toMatchObject({ date: '2026-12-12', dow: 6, offset: 11 }); expect(L.hour).toBeCloseTo(14.5, 6);
    expect(localIn(Date.UTC(2026, 6, 1, 3, 30), 'Australia/Melbourne').offset).toBe(10);
  });
  it('gives the sun\'s times as the bake does', () => {
    const [a, b] = sunTimes(-33.87, 151.21, '2026-12-12', 11)!; expect(a).toBeCloseTo(5.68, 1); expect(b).toBeCloseTo(20.0, 1);
  });
});

describe('people at rest: how many', () => {
  it('reads a rhythm between its quarter-hours', () => {
    const v = peak(56, 1); expect(rhythmAt(v, 14.125)).toBeCloseTo(1, 9); expect(rhythmAt(v, 14.25)).toBeCloseTo(0.5, 9); expect(rhythmAt(v, 15)).toBe(0);
  });
  it('counts residents every day and workers on weekdays only, times the reading\'s recreation', () => {
    const p = sTile([], [{ kr: 10000, kj: 20000, cap: 300 }]).parks[0];
    const sun = peopleIn(p, FILE, at()), wd = peopleIn(p, FILE, at({ day: 'weekday' }));
    expect(sun).toBeCloseTo(p.kr * 0.01, 6); expect(wd).toBeCloseTo(p.kr * 0.002 + p.kj * 0.0001, 6);
    expect(peopleIn(p, FILE, at({ rec: 0.5 }))).toBeCloseTo(sun / 2, 6);
    expect(fillOf(p, 75)).toBeCloseTo(0.25, 9); expect(fillOf(p, 1e6)).toBe(1);
  });
  it('shows a place while its rank is under the park\'s fill, the same places every time', () => {
    const t = sTile([[0, 0, 1, 10, 0, 0], [20, 0, 1, 100, 0, 0], [40, 0, 1, 200, 0, 0]], [{ kr: 10000, kj: 0, cap: 250 }]);
    // 10,000 × 0.01 = 100 people now of 250: a fill of 0.4, so ranks under 102 show
    const a = tileNow(t, FILE, at(), false, null), b = tileNow(t, FILE, at(), false, null);
    expect(a.people.map((p) => p.x)).toEqual([2500, 2520]); expect(b.people).toEqual(a.people); expect(a.now[0]).toBeCloseTo(t.parks[0].kr * 0.01, 6);
  });
});

describe('people at rest: groups', () => {
  const people = (size: number, flags: number, kids: { p: number; under5: number } | null, key = 7) => { const out: Person[] = [], rugs: Rug[] = []; group(100, 2, -50, 0.3, size, key, flags, 0, kids, null, out, rugs); return { out, rugs }; };
  it('draws a group of its size, on its rug, an adult first and no child alone', () => {
    for (let key = 0; key < 400; key++) for (const size of [1, 2, 3, 4]) {
      const { out, rugs } = people(size, 1, { p: 0.95, under5: 0.5 }, key);
      expect(out.length).toBe(size); expect(out[0].kind).toBe(KIND.adult); expect(rugs.length).toBe(size >= 2 ? 1 : 0);
      if (size === 1) expect(out[0].kind).toBe(KIND.adult);
      for (const p of out) { expect(Math.hypot(p.x - 100, p.z + 50)).toBeLessThan(10.5); if (p.kind === KIND.adult) { expect(p.tall).toBeGreaterThanOrEqual(BODIES.adult.tall[0]); expect(p.tall).toBeLessThanOrEqual(BODIES.adult.tall[1]); } }
    }
  });
  it('draws no child while children are off, and a child\'s figure small when they are on', () => {
    for (let key = 0; key < 200; key++) expect(people(4, 0, null, key).out.every((p) => p.kind === KIND.adult)).toBe(true);
    const kids = Array.from({ length: 300 }, (_, key) => people(4, 3 << 4, { p: 0.6, under5: 0.4 }, key).out).flat().filter((p) => p.kind !== KIND.adult);
    expect(kids.length).toBeGreaterThan(300 * 3 * 0.5); expect(kids.length).toBeLessThan(300 * 3 * 0.7);
    // each child as tall as R's body of its kind says (a pram stands 1 m, the child in it unseen)
    const body: Record<number, (typeof BODIES)[keyof typeof BODIES]> = { [KIND.under5]: BODIES.underFive, [KIND.school]: BODIES.school, [KIND.baby]: BODIES.baby };
    for (const k of kids) if (k.pose !== POSE.pram) { const b = body[k.kind]; expect(k.tall).toBeGreaterThanOrEqual(b.tall[0]); expect(k.tall).toBeLessThanOrEqual(b.tall[1]); }
    expect(kids.some((k) => k.pose === POSE.play)).toBe(true);
  });
  it('plays a child only along the way the bake found clear, in sight of the group', () => {
    const way = (2 * Math.PI * 2) / WAYS;   // flags bits 4 to 7: 3, the third way
    for (let key = 0; key < 300; key++) {
      for (const p of people(4, 3 << 4, { p: 0.95, under5: 0.3 }, key).out) {
        if (p.kind === KIND.school && p.pose === POSE.play) {
          const d = Math.hypot(p.x - 100, p.z + 50); expect(d).toBeGreaterThanOrEqual(4); expect(d).toBeLessThanOrEqual(10);
          expect(Math.abs(Math.atan2(-(p.z + 50), p.x - 100) - way)).toBeLessThan(1e-9);
        }
      }
      // where no way is clear, no child plays, and a toddler stands within 1.5 m
      for (const p of people(4, 0, { p: 0.95, under5: 0.5 }, key).out) {
        expect(p.pose).not.toBe(POSE.play);
        if (p.kind === KIND.under5 && p.pose === POSE.stand) expect(Math.hypot(p.x - 100, p.z + 50)).toBeLessThanOrEqual(1.5 + 1e-9);
      }
    }
  });
  it('parks a pram with its handle toward the group, and lays a baby only on a rug', () => {
    let prams = 0, babies = 0;
    for (let key = 0; key < 400; key++) for (const flags of [0, 1, 8, 9]) {
      const { out } = people(4, flags, { p: 0.95, under5: 1 }, key);
      expect(out.filter((p) => p.pose === POSE.pram).length).toBeLessThanOrEqual(1);   // one pram to a group
      for (const p of out) {
        if (p.pose === POSE.pram) {
          prams++; expect(p.kind).toBe(KIND.under5); expect(p.tall).toBe(1);
          const near = Math.hypot(p.x - 100, p.z + 50), far = Math.hypot(p.x + Math.cos(p.a) * 0.7 - 100, p.z + Math.sin(p.a) * 0.7 + 50);
          expect(far).toBeGreaterThan(near);   // the pram runs away from the group from its handle
        }
        if (p.kind === KIND.baby) { babies++; expect(p.pose).toBe(POSE.back); expect(flags & 1).toBe(1); }
      }
    }
    expect(prams).toBeGreaterThan(0); expect(babies).toBeGreaterThan(0);
  });
  it('sits a group facing the water side by side, all one way', () => {
    const { out } = people(3, 8, null); const a = out.map((p) => p.a);
    for (const x of a) expect(Math.abs(Math.atan2(Math.sin(x + 0.3), Math.cos(x + 0.3)))).toBeLessThanOrEqual(0.25 + 1e-9);
  });
  it('keeps each band\'s share of children over a park', () => {
    for (const band of ['free', 'after', 'school'] as const) {
      const c = childChance(FILE, band, 0.3), s = FILE.children[band]!, can = 0.5;   // members 1 to 3 are half the people
      expect(0.3 * c.near + 0.7 * c.far).toBeCloseTo(Math.min(0.95, (s.under5 + s.school) / can), 6);
      expect(c.under5).toBeCloseTo(s.under5 / (s.under5 + s.school), 9);
    }
  });
});

describe('people at rest: the panel', () => {
  it('says how busy the park is, and unfolded, the model\'s figure in her words', () => {
    const p = sTile([], [{ kr: 30000, kj: 0, cap: 480 }]).parks[0];
    const w = describePark(p, FILE, at(), '2 pm');
    expect(w.title).toBe('Fitzroy Gardens'); expect(w.basis).toBe('estimated');
    expect(w.lines).toEqual(['Busy at this hour. Estimated by the model.']);
    expect(w.more[0]).toMatch(/^The model gives about 300 people sitting or lying here on a Sunday at 2 pm, from the homes and jobs within reach and Victoria's travel survey\.$/);
    const quiet = describePark({ ...p, kr: 400 }, FILE, at(), '2 pm');
    expect(quiet.lines[0]).toBe('Quiet at this hour. Estimated by the model.'); expect(quiet.more[0]).toContain('about four people');
    expect(describePark({ ...p, kr: 10 }, FILE, at({ rec: 0 }), '3 am').lines[0]).toBe('Empty at this hour.');
    expect(describePark({ ...p, name: null }, { ...FILE, how: "From the homes and jobs within reach and Victoria's travel survey, borrowed." }, at(), '2 pm').more[0]).toMatch(/survey, borrowed\.$/);
    expect(describePark({ ...p, kr: 100 }, FILE, at(), '2 pm').more[0]).toContain('about one person');
  });
  it('says counts under ten in words, and larger ones to two figures', () => {
    expect(about(3.4)).toBe('three'); expect(about(9.6)).toBe('10'); expect(about(287)).toBe('290'); expect(about(1234)).toBe('1,200');
  });
});

describe('people at rest: the figures', () => {
  it('builds ten boxes, and takes the walkers\' colours from R\'s shader', async () => {
    const T = await import('three'), { REST_PARTS, palette, restGeometry } = await import('../web/src/engine/rest-figures.ts');
    const g = restGeometry(T); expect(g.getAttribute('fig').count).toBe(REST_PARTS * 8); expect(g.getIndex()!.count).toBe(REST_PARTS * 36);
    const p = palette(); for (const n of ['cloth', 'legs', 'skin', 'hair', 'helmet', 'kidCloth', 'pram']) expect(p).toMatch(new RegExp(`^vec3 ${n}\\(`, 'm'));
    expect(() => palette('void main(){}')).toThrow();
  });
});
