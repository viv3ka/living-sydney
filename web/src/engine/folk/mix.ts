/** Who is in the street: people dealt out by the Census of 2021 (docs/people/census-2021.md), the council area's mix in a city's
 *  centre, the whole city's in its suburbs, and a blend between.
 *
 *  What the Census gives: age, sex, ancestry, birthplace, language. What it does not: anybody's skin, hair or face. The step from
 *  one to the other is BACKGROUND below: wide ranges that overlap, set by eye and no survey, so that nobody's background can be
 *  read off their face. What people wear is not dealt by background, but for the headscarf.
 *
 *  Who of them is out is another matter: workers near offices before and after work and at lunch, children at the school bell,
 *  older people in the middle of the morning. That is out.json, minutes walked on 15,154 trips in Melbourne's travel survey
 *  (tools/people/who_is_out.py), borrowed for Sydney, which publishes no such records. */
import { CAST, type Look } from './people.ts';
import { skinAt } from './folk-gl.ts';
import OUT from './out.json' with { type: 'json' };

export type City = 'sydney' | 'melbourne';
/** shares in hundredths of all residents. ages: 0-14, 15-24, 25-44, 45-64, 65 and over */
interface Place { ages: readonly number[]; male: number; from: Record<Background, number> }
export type Background = 'british' | 'mediterranean' | 'eastAsian' | 'southeastAsian' | 'southAsian' | 'middleEastern' | 'first' | 'elsewhere';
/** British: English, Irish, Scottish, German and "Australian", of which people give two at a time, so it is what the rest leave.
 *  Ancestries most give alone are taken as shares of people. Middle Eastern is the share speaking Arabic at home, since the source has
 *  no Lebanese ancestry. Elsewhere is half of those born abroad in countries the source does not list: a guess, the other half
 *  being counted already by their ancestry. */
const rest = (f: Omit<Place['from'], 'british'>): Place['from'] => ({ ...f, british: 100 - Object.values(f).reduce((a, b) => a + b, 0) });
export const PLACES: Record<City, { /** the council area's radius if it were round, km */ km: number; centre: Place; suburbs: Place }> = {
  sydney: { km: 2.9,
    centre: { ages: [7.6, 12.7, 50.8, 19.3, 9.6], male: 52.3, from: rest({ mediterranean: 5.8, eastAsian: 16.8, southeastAsian: 8.4, southAsian: 2.8, middleEastern: 0.7, first: 1.4, elsewhere: 10.9 }) },
    suburbs: { ages: [18.4, 12.2, 30.4, 23.8, 15.2], male: 49.4, from: rest({ mediterranean: 6.7, eastAsian: 11.9, southeastAsian: 4.8, southAsian: 5.8, middleEastern: 4.2, first: 1.7, elsewhere: 9.9 }) } },
  melbourne: { km: 3.5,
    centre: { ages: [6.7, 21, 50.9, 14, 7.3], male: 49.7, from: rest({ mediterranean: 4.5, eastAsian: 23, southeastAsian: 4.3, southAsian: 7.1, middleEastern: 1.2, first: 0.5, elsewhere: 13.7 }) },
    suburbs: { ages: [18.1, 12.3, 31, 23.6, 15], male: 49.2, from: rest({ mediterranean: 10.1, eastAsian: 8.3, southeastAsian: 3.6, southAsian: 6.3, middleEastern: 1.8, first: 0.7, elsewhere: 8.9 }) } },
};
/** hair: 0 black, 1 nearly, 2 dark brown, 3 brown, 4 fair, 5 red, 6 iron grey, 7 white */
const DARK = [0.72, 0.25, 0.03, 0, 0, 0], ANY = [0.45, 0.3, 0.15, 0.06, 0.03, 0.01];
/** tone: natural skin, where the sun does not reach, as an angle (folk-gl.ts SKIN), its middle and its spread; fold: how many have a
 *  lid with no crease; pale: how many have eyes that are not brown; curl: how often the big curls fall to them, against the other
 *  haircuts; scarf: how many of the women wear one */
const BACKGROUND: Record<Background, { tone: [number, number]; hair: number[]; fold: number; pale: number; curl: number; scarf: number }> = {
  british: { tone: [47, 7], hair: [0.04, 0.2, 0.36, 0.22, 0.13, 0.05], fold: 0, pale: 0.5, curl: 0.7, scarf: 0 },
  mediterranean: { tone: [37, 8], hair: [0.3, 0.36, 0.26, 0.07, 0.01, 0], fold: 0, pale: 0.12, curl: 1.2, scarf: 0 },
  eastAsian: { tone: [41, 8], hair: DARK, fold: 0.8, pale: 0, curl: 0.15, scarf: 0 },
  southeastAsian: { tone: [25, 12], hair: DARK, fold: 0.55, pale: 0, curl: 0.3, scarf: 0.05 },
  southAsian: { tone: [5, 17], hair: DARK, fold: 0, pale: 0, curl: 0.7, scarf: 0.06 },
  middleEastern: { tone: [31, 10], hair: [0.5, 0.32, 0.15, 0.03, 0, 0], fold: 0, pale: 0.08, curl: 1, scarf: 0.35 },
  first: { tone: [5, 24], hair: [0.35, 0.3, 0.25, 0.07, 0.03, 0], fold: 0, pale: 0.1, curl: 1.4, scarf: 0 },
  elsewhere: { tone: [8, 27], hair: ANY, fold: 0.15, pale: 0.1, curl: 1, scarf: 0.1 },
};
/** What the Australian sun does. Fifty adults in Brisbane measured 50.2 (sd 8.2) on the inner arm and 26.6 (sd 11.7) on the outer
 *  forearm (Dix and others 2017, Nutrients 9:1094): 23.6 degrees darker where it reaches, and that is the skin a street shows.
 *  How far each person goes is their own, and more for those out in it: a runner, somebody in hi-vis, the old; less for children in
 *  hats. Darker skin darkens by fewer degrees, and red-haired people burn and do not tan. */
export const SUN = 23.6;
function tan(natural: number, band: number, k: Look, red: boolean, u: number) {
  const life = [0.8, 0.95, 1, 1.08, 1.12][band], out = k.runner ? 1.2 : k.paintTop === 4 ? 1.35 : 1, takes = red ? 0.45 : Math.min(1, Math.max(0.45, 0.55 + natural / 90));
  const x = natural - SUN * life * out * takes * (0.6 + 0.8 * u);
  return x < 27 ? x : Math.min(37, 27 + (x - 27) * 0.5); // few stay fair here, and nobody as fair as skin the sun never reaches
}
/** how many have gone grey, by age: under 15, 15-24, 25-44, 45-64, over; and how many of those are white */
const GREY = [0, 0, 0.03, 0.34, 0.92], WHITE = [0, 0, 0, 0.15, 0.55];

export const centreAt = (city: City, km: number) => { const R = PLACES[city].km, t = Math.min(1, Math.max(0, (km - 0.6 * R) / (0.8 * R))); return 1 - t * t * (3 - 2 * t); };
/** the shares at a place: `centre` 1 in the council area, 0 in the suburbs */
export function mixAt(city: City, centre: number): Place {
  const { centre: A, suburbs: B } = PLACES[city], m = (a: number, b: number) => b + (a - b) * centre;
  return { ages: A.ages.map((a, i) => m(a, B.ages[i])), male: m(A.male, B.male), from: Object.fromEntries(Object.keys(A.from).map((k) => [k, m(A.from[k as Background], B.from[k as Background])])) as Place['from'] };
}
/** What a person's face and hair are, in one whole number that goes to the shader with their pose: pose + 16 x this */
export interface Face { hair: number; /** 0 a creased lid, 3 none */ fold: number; /** 0-7: a narrow jaw to a broad one */ jaw: number; /** 0-3 */ nose: number; /** 0 a child or young, 1 grown, 2 middle-aged, 3 old */ age: number; pale: boolean; /** a pass on a ribbon round the neck */ lanyard?: boolean }
export const pack = (f: Face) => f.hair + 8 * (f.fold + 4 * (f.jaw + 8 * (f.nose + 4 * (f.age + 4 * (+f.pale + 2 * +!!f.lanyard)))));
export const unpack = (n: number): Face => ({ hair: n % 8, fold: (n >> 3) % 4, jaw: (n >> 5) % 8, nose: (n >> 8) % 4, age: (n >> 10) % 4, pale: (n >> 12) % 2 > 0, lanyard: n >> 13 > 0 });

const pick = (w: readonly number[], u: number) => { let s = 0, last = 0; for (const x of w) s += x; u *= s; for (let i = 0; i < w.length; i++) { if (w[i] <= 0) continue; last = i; if ((u -= w[i]) < 0) break; } return last; };
const fr = (x: number) => x - Math.floor(x);
/** Where and when. `place` may be a blend, such as half offices and half shops. */
export interface Scene { city: City; /** 1 in the council area, 0 in the suburbs */ centre: number; /** kilometres from the city's middle, if it is known */ km?: number; place: Partial<Record<PlaceKind, number>>; weekend: boolean; /** from 0 to 24 */ hour: number; /** how easily the street is used by somebody on wheels or unsteady: 0 steps and steep hills, 1 level, ramped and near a station with lifts */ access: number }
export type PlaceKind = keyof typeof OUT.places;
const MID = OUT.parts.map((h, i) => (h + (OUT.parts[i + 1] ?? 29)) / 2);
function atHour<T>(hour: number, f: (i: number, j: number, t: number) => T): T { // between the middles of the day's parts, round the clock
  const h = hour < MID[0] ? hour + 24 : hour; let i = MID.length - 1; while (i > 0 && MID[i] > h) i--; const j = (i + 1) % MID.length, b = j ? MID[j] : MID[0] + 24; return f(i, j, (h - MID[i]) / (b - MID[i])); }
const KINDS = ['worker', 'childWith', 'childAlone', 'parent', 'grandparent', 'youth', 'adult', 'middle', 'old'] as const; type Kind = (typeof KINDS)[number];
/** the survey's shares of those on foot, in hundredths, tilted toward the ages that live here */
export function outAt(s: Scene): Record<Kind, number> {
  const all = Object.values(s.place).reduce((a, b) => a + b, 0), got = KINDS.map(() => 0), here = mixAt(s.city, s.centre).ages, there = PLACES.melbourne.suburbs.ages, band = { childWith: 0, childAlone: 0, /* as many as there are children to mind */ parent: 0, grandparent: 0, youth: 1, adult: 2, middle: 3, old: 4 };
  for (const [p, w] of Object.entries(s.place)) {
    const rows = OUT.places[p as PlaceKind][s.weekend ? 'weekend' : 'weekday'].shares, row = atHour(s.hour, (i, j, t) => KINDS.map((_, k) => rows[i][k] + (rows[j][k] - rows[i][k]) * t));
    // the City of Melbourne's own walkers are who they are; elsewhere the survey's are all Melbourne's, and a place has its own ages
    const tilt = row.map((v, k) => (p === 'centre' || KINDS[k] === 'worker' ? v : (v * here[band[KINDS[k] as Exclude<Kind, 'worker'>]]) / there[band[KINDS[k] as Exclude<Kind, 'worker'>]])), sum = tilt.reduce((a, b) => a + b, 0);
    tilt.forEach((v, k) => (got[k] += ((v / sum) * 100 * w) / all));
  }
  return Object.fromEntries(KINDS.map((k, i) => [k, got[i]])) as Record<Kind, number>;
}
/** how many are out, against the place's busiest part of the day */
export const busyAt = (s: Scene): number => { let n = 0, d = 0; for (const [p, w] of Object.entries(s.place)) { const b = OUT.places[p as PlaceKind][s.weekend ? 'weekend' : 'weekday'].busy; n += w * atHour(s.hour, (i, j, t) => b[i] + (b[j] - b[i]) * t); d += w; } return n / d; };

/** Mobility aids. Of people of 65 and over in households 52.3% have a disability and 24.7% of those use one: 12.9%. Under 65, 15.0%
 *  and 10.5%: 1.6%. By kind, frames 7.3, sticks 6.2, chairs 3.5 and powered chairs 0.7 in each hundred with a disability (ABS Survey of
 *  Disability, Ageing and Carers 2022, by the AIHW). How many of them are out is `access`'s to say, and is a judgement: where a street is
 *  easy they are as likely to be out as anybody of their age, and where it is hard a quarter as likely. */
const AID = { old: 0.129, other: 0.016 }, AIDS = ['frame', 'stick', 'chair', 'power'] as const, AID_OLD = [7.3, 6.2, 3.5, 0.7], AID_OTHER = [0, 0, 3.5, 0.7];
export const aided = (old: boolean, access: number) => (old ? AID.old : AID.other * (4.2 / 17.7)) * (0.25 + 0.75 * access);
/** Adults minding children who are grandparents. The survey sees only one household at a time, in which there are hardly any; most
 *  live elsewhere. So these are judgements: more by day in the week, when parents work, and most in a park. */
const grand = (s: Scene, park: number) => (s.weekend ? 0.06 + 0.06 * park : s.hour > 9 && s.hour < 17.5 ? 0.14 + 0.18 * park : 0.06);

export interface Person { /** which of the cast */ c: number; who: [number, number, number]; face: number; band: number; from: Background; kind: Kind; /** they walk hand in hand with the next, or with the one before */ hand?: 'adult' | 'child'; /** what they wear over the rest: a model of its own (people.ts THINGS) */ worn?: 'kaffiyeh' }
/** Kaffiyehs: how many grown people of a hundred have one on. Viveka asked for them here and there, and most in inner Melbourne, which is
 *  more than its council area: Brunswick and Footscray too. The numbers are a guess. Any background, any clothes that leave the neck free. */
export const kaffiyehs = (s: Scene) => { const inner = s.km === undefined ? s.centre : Math.min(1, Math.max(0, (10 - s.km) / 3)); return s.city === 'melbourne' ? 0.8 + 3.2 * inner : 0.8; };
const bareNeck = (k: Look) => !k.neck && k.hat !== 'scarf' && !k.child && !k.runner && !k.ride && !(k.dress && k.top === 'singlet');
type Hash = (k: number) => number;
function somebody(mix: Place, kind: Kind, band: number, h: Hash, o: { s: Scene; aid?: (typeof AIDS)[number] | 'pram'; hand?: Person['hand']; running?: boolean; riding?: 'bicycle' | 'scooter'; sitting?: boolean; man?: boolean }): Person {
  const keys = Object.keys(mix.from) as Background[], from = keys[pick(keys.map((k) => mix.from[k]), h(22))], B = BACKGROUND[from], man = o.man ?? h(21) * 100 < mix.male, work = kind === 'worker', seat = o.aid === 'chair' || o.aid === 'power';
  const scarf = !man && !o.aid && !o.riding && band > 0 && band < 4 && h(23) < B.scarf, park = (o.s.place.park ?? 0) / Object.values(o.s.place).reduce((a, b) => a + b, 0);
  const often = (k: Look): number => {
    if (o.riding) { if (!!k.man !== man) return 0; if (k.ride) return k.ride === 'road' ? +(o.riding === 'bicycle') : 1; return o.riding === 'scooter' && !k.child && !k.old && !k.hat && !k.runner && !k.aid && k.bag !== 'tote' && k.bottom !== 'midi' && k.bottom !== 'mini' ? 0.15 : 0; }
    if (k.ride || (o.sitting && k.bag === 'pack')) return 0; // a pack would go through the back of a chair
    if ((k.stick ? 'stick' : k.aid) !== o.aid) return 0; if (o.aid && o.aid !== 'pram') return 1;
    if (!!k.child !== (band === 0) || !!k.old !== (band === 4 && !seat) || !!k.man !== man || (k.hat === 'scarf') !== scarf) return 0;
    if (o.running !== undefined && !!k.runner !== o.running) return 0; if (k.runner && (work || o.hand)) return 0;
    return (k.share ?? [1, 1, 1])[Math.max(0, Math.min(2, band - 1))] * (k.hair === 'curls' ? B.curl : 1) * (work ? (k.work ?? 0.25) : k.runner ? 0.5 + 2.5 * park : 1);
  };
  const c = pick(CAST.map(often), h(24)), grey = h(25) < GREY[band], x = h(26);
  const hair = grey ? (fr(x * 7.7) < WHITE[band] ? 7 : 6) : pick(band === 0 ? B.hair.map((w, i) => w * (i > 2 ? 1.4 : 1)) : B.hair, x);
  const tone = skinAt(tan(B.tone[0] + B.tone[1] * (h(27) + h(28) - 1) * 2.45, band, CAST[c], hair === 5, h(36))), lanyard = work && (CAST[c].work ?? 0) > 1 && h(35) < 0.45;
  // the share is of everybody grown, and falls to those whose clothes leave room for it: about six in ten
  const worn = band > 0 && bareNeck(CAST[c]) && h(37) * 100 < (kaffiyehs(o.s) / 0.6) * [0, 1.5, 1.1, 0.7, 0.5][band] ? 'kaffiyeh' as const : undefined;
  return { c, worn, from, band, kind, hand: o.hand, who: [h(1), h(2), tone], face: pack({ hair, fold: h(29) < B.fold ? 1 + Math.floor(h(30) * 3) : 0, jaw: Math.floor((h(31) + h(32)) * 4), nose: Math.floor(h(33) * 4), age: band < 2 ? 0 : band - 1, pale: h(34) < B.pale, lanyard }) };
}
/** What is worked out once for everybody at a place and hour */
export interface Ready { s: Scene; out: Record<Kind, number>; near: Place; wide: Place; park: number; office: number }
export function ready(s: Scene): Ready { const total = Object.values(s.place).reduce((a, b) => a + b, 0); return { s, out: outAt(s), near: mixAt(s.city, s.centre), wide: mixAt(s.city, 0), park: (s.place.park ?? 0) / total, office: (s.place.centre ?? 0) / total }; }
/** What is known already of somebody in a city, from the walking model (engine/people-plan.ts): that they run, or are a child off to
 *  school; that children there are counted apart, so that none should be dealt alone; that they go too fast for a stick or a frame;
 *  that they are on steps. */
export interface Known { running?: boolean; child?: boolean; noChild?: boolean; quick?: boolean; steps?: boolean }
/** Whoever comes along next: one person, or an adult with the children they are minding. Always the same for the same `h`, a number
 *  from 0 to 1 by an index. */
export function party(at: Scene | Ready, h: Hash, known: Known = {}): Person[] {
  const { s, out, near, wide, park, office } = 'out' in at ? at : ready(at);
  if (known.child) return [somebody(near, 'childAlone', 0, h, { s })];
  if (known.running) { const band = 1 + pick([out.youth, out.adult, out.middle], h(46)); return [somebody(near, (['youth', 'adult', 'middle'] as const)[band - 1], band, h, { s, running: true })]; }
  const minding = out.parent + out.grandparent, units: [Kind, number][] = [['worker', out.worker], ['childAlone', known.noChild ? 0 : out.childAlone], ['parent', minding], ['youth', out.youth], ['adult', out.adult], ['middle', out.middle], ['old', out.old]];
  const kind = units[pick(units.map((u) => u[1]), h(40))][0], off = (n: number): Hash => (k) => h(k + 100 * n);
  // those at work come from the whole city, and so do half of a centre's visitors
  const mix = kind === 'worker' || h(41) < office * 0.5 ? wide : near;
  if (kind === 'parent') {
    const old = h(42) < grand(s, park), band = old ? 4 : h(43) < 0.86 ? 2 : 3, pram = !old && !known.steps && h(44) < 0.28, kids = out.childWith / Math.max(minding, 0.1), A = somebody(mix, old ? 'grandparent' : 'parent', band, h, { s, aid: pram ? 'pram' : undefined, hand: pram ? undefined : 'adult' });
    const same = Object.fromEntries(Object.keys(mix.from).map((k) => [k, +(k === A.from)])) as Place['from'], list = [A]; // a child takes after them
    const more = (pram ? 0 : 1) + +(h(45) < Math.min(1, Math.max(0, kids - (pram ? 0.6 : 1)))); for (let i = 0; i < more; i++) list.push(somebody({ ...mix, from: same }, 'childWith', 0, off(i + 1), { s, hand: !pram && i === 0 ? 'child' : undefined })); return list;
  }
  const band = kind === 'worker' ? 1 + pick(OUT.workers[office > 0.5 ? 'centre' : 'else'], h(46)) : { childAlone: 0, youth: 1, adult: 2, middle: 3, old: 4 }[kind as 'old'], grown = band > 0, got = grown && !known.steps && h(47) < aided(band === 4, s.access) ? AIDS[pick(band === 4 ? AID_OLD : AID_OTHER, h(48))] : undefined, aid = known.quick && (got === 'stick' || got === 'frame') ? undefined : got;
  return [somebody(mix, kind, band, h, { s, aid, running: known.running })];
}
/** Who rides, by the same survey: of 1,065 trips by bicycle, 73% of the time was men's, and by age (15-24, 25-44, 45-64, over) as below, the
 *  tenth of it that was children's left out. Of scooters' there were only 37 trips, so theirs are rounded and say little. */
const RIDES = { bicycle: { man: 0.73, ages: [6, 34.3, 38.2, 12.4] }, scooter: { man: 0.85, ages: [25, 65, 10, 0] } };
export function rider(at: Ready, h: Hash, on: 'bicycle' | 'scooter'): Person {
  const R = RIDES[on], band = 1 + pick(R.ages, h(46)); return somebody(at.wide, (['youth', 'adult', 'middle', 'old'] as const)[band - 1], band, h, { s: at.s, riding: on, man: h(21) < R.man });
}
/** Who sits: whoever is about, but for those running, riding, on wheels of their own or minding somebody. */
export function sitter(at: Ready, h: Hash): Person {
  const o = at.out, units: [Kind, number][] = [['worker', o.worker], ['youth', o.youth], ['adult', o.adult + o.parent], ['middle', o.middle], ['old', o.old + o.grandparent]], kind = units[pick(units.map((u) => u[1]), h(40))][0];
  const band = kind === 'worker' ? 1 + pick(OUT.workers[at.office > 0.5 ? 'centre' : 'else'], h(46)) : { youth: 1, adult: 2, middle: 3, old: 4 }[kind as 'old']; return somebody(kind === 'worker' || h(41) < at.office * 0.5 ? at.wide : at.near, kind, band, h, { s: at.s, running: false, sitting: true });
}
