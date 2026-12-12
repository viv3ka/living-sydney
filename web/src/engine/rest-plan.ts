import { say, sunHour, multiplier, type DayKind, type Rhythm } from './people-plan.ts';
import { BODIES, BODY_KIND, type Body } from './figures.ts';
import type { MovementReading } from '../../../shared/movement/shapes.ts';

/** People at rest in parks (docs/active-travel/AT_REST_PLAN.md): the page's side of the model, with no three.js in it. The bake
 *  (tools/bake/rest.py) lays places in each park and writes what a park's people depend on; this works out how many are at rest
 *  in each park now, which places show a group, who is in each group and how they sit, lie or stand. rest.ts draws it.
 *
 *  How many in park a now:  N = K_res × P_res[day](h′) + K_job × P_job(h) on a weekday, times the reading's walk.recreation,
 *  where K are the park's catchments (the s tile's z section), P the rhythms of rest.json and h′ the hour in daylight's terms
 *  (people-plan.ts sunHour, daylight 1). A place shows its group while its rank is under the park's fill, N over the people its
 *  places hold: the same people at the same spots for every visitor, and none remembered. */

export const TILE = 1000, Q = 16;
export const BASES = ['representative', 'estimated', 'tied', 'observed'] as const;
export type Basis = (typeof BASES)[number];

/** Decision of 12 December 2026 (Viveka): children under five wherever children go, families with school-age children in parks
 *  outside school hours and in holidays, a few in school hours. Drawn from workstream R's bodies (figures.ts BODIES), so that the
 *  map draws one kind of child (AT_REST_PLAN.md, "Children"). */
export const KIDS = true;

export interface Share { under5: number; school: number }
/** rest.json, as the bake writes it (what the page reads of it). */
export interface RestFile {
  sources: { id: string; name: string; licence?: string; basis?: string }[];
  rhythms: { residents: Record<DayKind, number[]> & { daylight: number }; workers: { weekday: number[]; daylight: number } };
  children: { free: Share | null; after: Share | null; school: Share | null };
  groups: number[];
  /** school terms: first day, last day, days the schools are shut within it; and the public holidays, `YYYY-MM-DD` */
  terms: [string, string, string[]][]; holidays: string[];
  how: string;
  /** whether people seek a large lone tree's shade or the sun (shadeWanted); absent from a city baked before it */
  shade?: Shade;
}
/** rest.json's `shade` (rest.py, the constants by SHADE_ODDS): how much likelier a place in shade is to hold its group when
 *  people seek shade; the sun's height (degrees) from which they do, the clear-sky UV index 3; the air temperature (°C) from
 *  which they do whatever the sun; the cloud cover over which they seek neither; and the share of hours at or over warmC by
 *  month and local hour, for when there is no live reading. */
export interface Shade { odds: number; sunUp: number; warmC: number; overcast: number; warm: (number | null)[][] }

export interface RestPark {
  /** a 31-bit hash of its OpenStreetMap id, the same in every tile */ id: number; name: string | null;
  /** its catchments: residents and workers whose park visits come here */ kr: number; kj: number;
  kind: number; basis: Basis; source: number;
  /** people its places hold, across every tile; its area in square metres */ cap: number; area: number;
}
/** An s tile: its places (q: east, height, south in sixteenths, heading in 1/65536 of a turn; k: size and seed, rank, park,
 *  flags) and its parks. */
/** An s tile: its places (q, k) and parks; r the large lone trees its places sit by (east, south, crown's radius, height, in
 *  sixteenths of a metre) and w each place's two of them (1 + an index into r, 0 none), where the bake found any. */
export interface RestTile { tx: number; ty: number; cx: number; cz: number; n: number; q: Int16Array; k: Uint8Array; parks: RestPark[]; r?: Int16Array; w?: Uint16Array; x?: Uint8Array }

const vol = (code: number) => 2 ** (code / 14) - 1;
/** An s tile's sections, as the worker decoded them (codec.ts), and its head's names. */
export function readSTile(s: Record<string, unknown>, head: { names?: (string | null)[] } | null | undefined, tx: number, ty: number): RestTile {
  const q = s.q as Int16Array, k = s.k as Uint8Array, z = s.z as Uint8Array, u = s.u as Uint32Array, names = head?.names ?? [];
  const parks: RestPark[] = [];
  for (let i = 0; i < u.length; i++) {
    const b = z.subarray(i * 8, i * 8 + 8);
    parks.push({ id: u[i], name: names[i] ?? null, kr: vol(b[0]), kj: vol(b[1]), kind: b[2], basis: BASES[b[3] & 3], source: b[3] >> 2, cap: b[4] | (b[5] << 8), area: (b[6] | (b[7] << 8)) * 100 });
  }
  const r = s.r as Int16Array | undefined, w = s.w as Uint16Array | undefined, x = s.x as Uint8Array | undefined;
  return { tx, ty, cx: tx * TILE + TILE / 2, cz: -(ty * TILE + TILE / 2), n: q.length / 4, q, k, parks, ...(r && w ? { r, w } : {}), ...(r && w && x ? { x } : {}) };
}

// ----------------------------------------------------------------------------------------------------------- the moment
export type Band = 'free' | 'after' | 'school';
export interface RestMoment {
  day: DayKind; hour: number; school: boolean; band: Band;
  /** sunrise and sunset, local hours, from the reading or worked out here */ sun: [number, number] | null;
  /** the reading's walk.recreation, one with none */ rec: number;
  /** whether people seek shade (1), the sun (-1) or neither (0), or a typical hour's mix between (shadeWanted) */ shade: number;
  /** the way to the sun, in the map's frame (x east, y up, z south), or null */ sunDir: [number, number, number] | null;
}
/** The sky now, as the page has it: the way to the sun, and the live weather when the moment is now. */
export interface Sky { dir: [number, number, number]; weather: { tempC: number; cloud: number } | null }
/** The city's local date, day of the week (0 Sunday) and hour at time t (ms). */
export interface Local { date: string; dow: number; hour: number; offset: number }
export function localIn(t: number, timeZone: string): Local {
  const f = new Intl.DateTimeFormat('en-CA', { timeZone, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', weekday: 'short', hourCycle: 'h23' });
  const p: Record<string, string> = {}; for (const x of f.formatToParts(new Date(t))) p[x.type] = x.value;
  const date = `${p.year}-${p.month}-${p.day}`, hour = +p.hour + +p.minute / 60 + +p.second / 3600;
  const utc = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second), offset = Math.round((utc - Math.floor(t / 1000) * 1000) / 900e3) / 4;
  return { date, dow: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p.weekday), hour, offset };
}
/** Sunrise and sunset, local hours, for a date (NOAA's approximation, as tools/bake/rest.py's sun_times). */
export function sunTimes(lat: number, lon: number, date: string, offset: number): [number, number] | null {
  const [y, m, d] = date.split('-').map(Number), doy = (Date.UTC(y, m - 1, d) - Date.UTC(y, 0, 1)) / 864e5 + 1, g = ((2 * Math.PI) / 365) * (doy - 1);
  const eq = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
  const dec = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
  const la = (lat * Math.PI) / 180, c = Math.cos((90.833 * Math.PI) / 180) / (Math.cos(la) * Math.cos(dec)) - Math.tan(la) * Math.tan(dec);
  if (!(c > -1 && c < 1)) return null; const ha = (Math.acos(c) * 180) / Math.PI, noon = 720 - 4 * lon - eq + offset * 60;
  return [(noon - 4 * ha) / 60, (noon + 4 * ha) / 60];
}
/** The kind of day and whether the schools are in, from rest.json's calendar: a public holiday is a Sunday, as the walkers'
 *  dayKind has it; the schools are in on a weekday in term that is no holiday and no day shut. */
export function calendar(file: RestFile, date: string, dow: number): { day: DayKind; school: boolean } {
  const holiday = file.holidays.includes(date), day: DayKind = holiday || dow === 0 ? 'sunday' : dow === 6 ? 'saturday' : 'weekday';
  const term = file.terms.find(([a, b]) => date >= a && date <= b);
  return { day, school: day === 'weekday' && !!term && !term[2].includes(date) };
}
/** The moment the numbers are for: the reading's day, school and sun where there is one, the calendar's otherwise. */
export function restMoment(file: RestFile, L: Local, reading: Partial<MovementReading> | null, lat: number, lon: number, sky: Sky | null = null): RestMoment {
  const c = calendar(file, L.date, L.dow), rd = reading?.day, day: DayKind = rd === 'holiday' ? 'sunday' : rd ?? c.day;
  const school = typeof reading?.school === 'boolean' ? reading.school && day === 'weekday' : c.school;
  const sun = Array.isArray(reading?.sun) && reading!.sun.length === 2 ? (reading!.sun as [number, number]) : sunTimes(lat, lon, L.date, L.offset);
  const band: Band = !school ? 'free' : L.hour >= 9 && L.hour < 15 ? 'school' : 'after';
  const elev = sky ? (Math.asin(Math.max(-1, Math.min(1, sky.dir[1]))) * 180) / Math.PI : -90;
  return { day, hour: L.hour, school, band, sun, rec: multiplier(reading, 'walk', 'recreation'),
    shade: sky ? shadeWanted(file.shade, elev, sky.weather, +L.date.slice(5, 7) - 1, L.hour) : 0, sunDir: sky ? sky.dir : null };
}

/** Whether people at rest seek a large lone tree's shade (1) or the sun (-1) now, or neither (0): Viveka's rule (12 December
 *  2026), "On hot days (pretty much three seasons out of four, in Australia), people prefer to sit in the shade of a large
 *  tree". The shade while the sun stands sunUp degrees or more (the clear-sky UV index 3, from which Australians are told to
 *  seek shade) or the air is warmC or warmer (Klemm et al.'s tipping point); the sun otherwise, and the open under an
 *  overcast sky; neither with the sun under 5 degrees, when everything is in shade. With no live weather, the share of hours
 *  at or over warmC in the month at that hour (rest-climate.json) gives a mix: 2p - 1. */
export function shadeWanted(s: Shade | undefined, elev: number, weather: { tempC: number; cloud: number } | null, month: number, hour: number): number {
  if (!s || elev < 5) return 0;
  if (weather && weather.cloud >= s.overcast) return -1;
  if (elev >= s.sunUp) return 1;
  if (weather) return weather.tempC >= s.warmC ? 1 : -1;
  const row = s.warm[month] ?? [], h = Math.floor(hour) % 24, a = row[h] ?? 0, b = row[(h + 1) % 24] ?? a;
  return 2 * (a + (b - a) * (hour - Math.floor(hour))) - 1;
}

/** A crown's shadow as the map draws it, fitted by eye to two trees' drawn shadows at full quality (Edinburgh Gardens, 17.5 m,
 *  and Fitzroy Gardens, 21 m, at 3 pm on 13 December): an ellipsoid centred at 0.8 of the tree's height, a quarter of the
 *  height deep each way, and 0.7 as wide as the crown's radius the bake gives (trees.ts draws clumps of leaves with sky
 *  between them, and the shadow's dark part is narrower than the crown). */
export const CROWN = { centre: 0.8, radius: 0.7, depth: 0.25 };
/** Whether place i of tile t is in a large lone tree's shade with the sun that way: each of its two trees' crowns (CROWN)
 *  casts an ellipse on the ground, as wide as the crown across the sun's way and longer along it the lower the sun; the place
 *  is in it when within 0.9 of it, so that a group, spread a metre or two, sits in the shade rather than at its edge. */
export function shadeOf(t: RestTile, i: number, dir: [number, number, number]): boolean {
  if (!t.r || !t.w || dir[1] <= 0.05) return false;
  const px = t.q[i * 4] / Q, pz = t.q[i * 4 + 2] / Q, sy = dir[1], hl = Math.hypot(dir[0], dir[2]), ax = hl > 1e-6 ? dir[0] / hl : 1, az = hl > 1e-6 ? dir[2] / hl : 0;
  for (let j = 0; j < 2; j++) {
    const w = t.w[i * 2 + j]; if (!w) continue;
    const o = (w - 1) * 4, R = (CROWN.radius * t.r[o + 2]) / Q, H = t.r[o + 3] / Q, c = CROWN.depth * H, hc = CROWN.centre * H;
    // the shadow's centre: the crown's centre, carried down the sun's way to the ground, away from the sun
    const sx = t.r[o] / Q - (dir[0] / sy) * hc, sz = t.r[o + 1] / Q - (dir[2] / sy) * hc, dx = px - sx, dz = pz - sz;
    const along = dx * ax + dz * az, across = -dx * az + dz * ax, cos2 = 1 - sy * sy, A = Math.sqrt(R * R * sy * sy + c * c * cos2) / sy;
    if ((along / A) ** 2 + (across / R) ** 2 <= 0.9 * 0.9) return true;
  }
  return false;
}

/** The shares of a park's places to show in shade and in the sun, so that their people are as many as its fill says: a place
 *  in shade `odds` times as likely to hold its group as one in the sun (or as much less when people seek the sun), neither over
 *  one. f the fill, b the odds now; s the places in shade now and u those in the sun, each as a share of the park's places in
 *  the tile (the spares in shade among the first, when people seek it, so s + u may pass one). */
export function shadeSplit(f: number, s: number, b: number, u = 1 - s): [number, number] {
  if (s <= 0 || b === 1) return [f, f];
  if (u <= 0) { const p = Math.min(1, f / s); return [p, p]; }   // none in the sun
  let pu = f / (s * b + u), ps = b * pu;
  if (ps > 1) { ps = 1; pu = (f - s) / u; } else if (pu > 1) { pu = 1; ps = (f - u) / s; }
  return [Math.max(0, Math.min(1, ps)), Math.max(0, Math.min(1, pu))];
}

/** A rhythm's value at an hour: its 96 quarter-hours from midnight, each taken at its middle, between them in a line. */
export function rhythmAt(v: number[], hour: number): number {
  const n = v.length, x = (((hour * n) / 24 - 0.5) % n + n) % n, i = Math.floor(x), f = x - i; return v[i] + (v[(i + 1) % n] - v[i]) * f;
}
/** People at rest in a park now. */
export function peopleIn(p: RestPark, file: RestFile, m: RestMoment): number {
  const R = file.rhythms.residents, h = sunHour(m.hour, { daylight: R.daylight } as Rhythm, m.sun ?? undefined);
  const res = p.kr * rhythmAt(R[m.day], h), job = m.day === 'weekday' ? p.kj * rhythmAt(file.rhythms.workers.weekday, m.hour) : 0;
  return Math.max(0, (res + job) * m.rec);
}
/** The share of the places' people to show: a place shows while its rank is under 256 times this. */
export const fillOf = (p: RestPark, people: number) => (p.cap > 0 ? Math.min(1, people / p.cap) : 0);

// ------------------------------------------------------------------------------------------------------------ the groups
/** Poses: 0 sitting, legs out, leaning back on the hands; 1 cross-legged; 2 knees up; 3 lying on the back; 4 lying on the front,
 *  up on the elbows; 5 standing; 6 standing at play (a child); 7 a pram parked, the child in it under the hood. rest-gl.ts
 *  holds each pose's joints, for an adult; a child's bones keep the adult's directions and take their lengths from its body. */
export const POSE = { legsOut: 0, crossed: 1, kneesUp: 2, back: 3, front: 4, stand: 5, play: 6, pram: 7 } as const;
/** The kinds of body, as figures.ts BODY_KIND numbers them (the shader's `body(k)`). */
export const KIND = { adult: BODY_KIND.adult, under5: BODY_KIND.underFive, school: BODY_KIND.school, baby: BODY_KIND.baby } as const;
/** A body's standing height, metres, by a hash between the least and the most of R's (figures.ts BODIES). */
export const tallOf = (b: Body, u: number) => b.tall[0] + (b.tall[1] - b.tall[0]) * u;
/** One person drawn: where (the map's frame), facing (an angle: the way is (cos a, 0, sin a)), pose, standing height (metres),
 *  kind of body, three hashes for clothes, skin and hair, and whether a lit path's lamp falls on them. A pram is drawn as one,
 *  at its handle, facing the way it would be pushed. */
export interface Person { x: number; y: number; z: number; a: number; pose: number; tall: number; kind: number; h1: number; h2: number; h3: number; lamp: number; park: number; /** the group's place is in a large lone tree's shade now */ shade?: boolean }
/** A rug under a group: centre, the way it lies, length, width and a hash for its colour. */
export interface Rug { x: number; y: number; z: number; a: number; len: number; wid: number; h: number; lamp: number }

/** A 32-bit hash as in people-gl.ts's `hu`, in [0, 1). */
export function hash(a: number, b: number): number {
  let x = (a ^ Math.imul(b + 0x9e3779b9, 0x85ebca6b)) >>> 0;
  x ^= x >>> 16; x = Math.imul(x, 0x7feb352d) >>> 0; x ^= x >>> 15; x = Math.imul(x, 0x846ca68b) >>> 0; x ^= x >>> 16; return (x >>> 0) / 4294967296;
}
/** The chance that a group's member 1 to 3 is a child now: the band's share of children over the share of people who can be
 *  (no one alone is a child, nor any group's first). Places near a playground are families' first: there the chance is half as
 *  much again, and elsewhere as much less as keeps the park's share. `near` is the share of the park's members 1 to 3 in places
 *  near a playground. */
export function childChance(file: RestFile, band: Band, near: number): { near: number; far: number; under5: number } {
  const s = file.children[band] ?? { under5: 0, school: 0 }, all = s.under5 + s.school, G = file.groups, mean = G.reduce((a, g, i) => a + g * (i + 1), 0), can = G.reduce((a, g, i) => a + g * i, 0) / (mean || 1);
  const p = Math.min(0.95, all / Math.max(can, 1e-6)), pn = Math.min(0.95, p * 1.5), pf = near < 1 ? Math.max(0, (p - near * pn) / (1 - near)) : pn;
  return { near: pn, far: pf, under5: all > 0 ? s.under5 / all : 0 };
}

/** The ways a child may go from a group, as the bake counts them (rest.py WAYS). */
export const WAYS = 15;

/** The people of one place, and its rug: `x, y, z` the place in the map's frame, `head` the way the group faces (radians, east
 *  0, north a quarter turn), `size` 1 to 4, `key` the place's own hash, `flags` the k section's byte 3. `kids` is the chance a
 *  member 1 to 3 is a child (childChance) or null for none. `ground` gives the ground's height where a member sits away from
 *  the place. */
export function group(x: number, y: number, z: number, head: number, size: number, key: number, flags: number, park: number,
  kids: { p: number; under5: number } | null, ground: ((x: number, z: number) => number) | null, out: Person[], rugs: Rug[]): void {
  const H = (salt: number) => hash(key, salt), fx = Math.cos(head), fz = -Math.sin(head), lx = -Math.sin(head), lz = -Math.cos(head), lamp = flags & 2 ? 1 : 0;
  const yAt = (px: number, pz: number) => (ground && Math.hypot(px - x, pz - z) > 0.6 ? ground(px, pz) : y);
  // the way a child may go from the group, radians, or -1 for none (the k section's byte 3, bits 4 to 7: rest.py play_ways)
  const way = flags >> 4 ? (2 * Math.PI * ((flags >> 4) - 1)) / WAYS : -1;
  const rug = (flags & 1) === 1 && size >= 2, row = (flags & 8) === 8 || (size <= 2 && H(1) < 0.4), r = size === 1 ? 0 : 0.5 + 0.15 * size;
  if (rug) rugs.push({ x, y, z, a: Math.atan2(fz, fx), len: size <= 2 ? 1.7 : 2.1, wid: size <= 2 ? 1.35 : 1.7, h: H(2), lamp });
  let standing = size >= 3 && H(3) < 0.3 ? 1 + Math.floor(H(4) * (size - 1)) : -1, pram = false;
  for (let j = 0; j < size; j++) {
    let px = x, pz = z, a = Math.atan2(fz, fx) + (H(5 + j) - 0.5) * 0.5, out0 = 0;
    if (row) { const o = (j - (size - 1) / 2) * 0.8; px += lx * o; pz += lz * o; }
    else if (size > 1) { const th = head + (2 * Math.PI * j) / size + (H(9 + j) - 0.5) * 0.5; px += Math.cos(th) * r; pz -= Math.sin(th) * r; a = Math.atan2(Math.sin(th), -Math.cos(th)); out0 = th; }
    // an adult's pose: on the ground most often, lying some, one of three or four standing
    const u = H(13 + j); let pose: number = size === 1 ? (u < 0.32 ? POSE.legsOut : u < 0.47 ? POSE.crossed : u < 0.62 ? POSE.kneesUp : u < 0.85 ? POSE.back : POSE.front)
      : u < 0.3 ? POSE.legsOut : u < 0.52 ? POSE.crossed : u < 0.7 ? POSE.kneesUp : u < 0.86 ? POSE.back : POSE.front;
    if (j === standing) pose = POSE.stand;
    // lying in a ring: feet out, the head towards the middle
    if (!row && size > 1 && (pose === POSE.back || pose === POSE.front)) { a = Math.atan2(-Math.sin(out0), Math.cos(out0)); px = x + Math.cos(out0) * (r + 0.45); pz = z - Math.sin(out0) * (r + 0.45); }
    let kind: number = KIND.adult, tall = tallOf(BODIES.adult, H(17 + j)), h3 = H(57 + j);
    if (kids && j >= 1 && H(21 + j) < kids.p) {
      h3 = 0.7 * H(57) + 0.3 * h3;   // a child's skin near the first adult's, as the walkers' under-fives
      if (H(25 + j) < kids.under5) {
        kind = KIND.under5; tall = tallOf(BODIES.underFive, H(33 + j)); const v = H(29 + j);
        // a baby on the rug; in a pram parked at the child's place in the ring (or behind the row), its handle toward the group,
        // one pram to a group; sitting beside an adult; standing a little off, the way a child may go
        if (rug && v < 0.2) { pose = POSE.back; kind = KIND.baby; tall = tallOf(BODIES.baby, H(33 + j)); px = x + lx * 0.3; pz = z + lz * 0.3; a = Math.atan2(fz, fx) + (v - 0.12) * 4; }
        else if (v < 0.35 && !pram) {
          pose = POSE.pram; tall = 1; pram = true; let ux = row ? -fx : px - x, uz = row ? -fz : pz - z; const ul = Math.hypot(ux, uz);
          if (ul < 1e-6) { ux = -fx; uz = -fz; } else { ux /= ul; uz /= ul; }
          const at = row ? 0.35 : Math.max(0.3, r - 0.35);   // the handle: behind the row, or a little inside the ring
          px = (row ? px : x) + ux * at; pz = (row ? pz : z) + uz * at; a = Math.atan2(uz, ux) + (H(45 + j) - 0.5) * 0.4;
        }
        else if (v < 0.7) { pose = v < 0.52 ? POSE.crossed : POSE.legsOut; const o = row ? 0.45 : 0.4; px += lx * o; pz += lz * o; }
        else { pose = POSE.stand; const th = way >= 0 ? way : H(37 + j) * 2 * Math.PI, d = way >= 0 ? 1.5 + 1.5 * H(41 + j) : 1 + 0.5 * H(41 + j); px = x + Math.cos(th) * d; pz = z - Math.sin(th) * d; a = Math.atan2(z - pz, x - px) + (H(45 + j) - 0.5); }
      } else {
        kind = KIND.school; tall = tallOf(BODIES.school, H(33 + j));
        // playing on the spot only where the bake found a way clear of roads, water and buildings (in sight of the group)
        if (H(29 + j) < 0.5 || way < 0) { if (pose === POSE.stand) pose = POSE.crossed; }
        else { pose = POSE.play; const d = 4 + 6 * H(41 + j); px = x + Math.cos(way) * d; pz = z - Math.sin(way) * d; a = Math.atan2(z - pz, x - px); }
      }
      if (j === standing) standing = -1;
    }
    out.push({ x: px, y: yAt(px, pz), z: pz, a, pose, tall, kind, h1: H(49 + j), h2: H(53 + j), h3, lamp, park });
  }
}

/** The people at rest in a tile now: each park's fill from its people now, each place shown while its rank is under it. */
export function tileNow(t: RestTile, file: RestFile, m: RestMoment, kids: boolean, ground: ((x: number, z: number) => number) | null): { people: Person[]; rugs: Rug[]; now: number[] } {
  const people: Person[] = [], rugs: Rug[] = [], now = t.parks.map((p) => peopleIn(p, file, m)), fill = t.parks.map((p, i) => fillOf(p, now[i]));
  // the share of each park's members 1 to 3 that sit near a playground, in this tile
  const nearN = new Float64Array(t.parks.length), allN = new Float64Array(t.parks.length);
  for (let i = 0; i < t.n; i++) { if (t.x?.[i]) continue; const g = t.k[i * 4] & 7, pk = t.k[i * 4 + 2]; allN[pk] += g - 1; if (t.k[i * 4 + 3] & 4) nearN[pk] += g - 1; }
  const chance = t.parks.map((_, i) => (kids ? childChance(file, m.band, allN[i] ? nearN[i] / allN[i] : 0) : null));
  // in a large lone tree's shade or in the sun: the park's places in shade fill first when people seek shade, last when they
  // seek the sun, its people as many either way; the spares in shade fill with them while people seek it, and stay empty
  // otherwise (and in a tile with none of the park's places)
  const lit = !!(file.shade && m.sunDir && t.w), odds = lit && m.shade ? file.shade!.odds ** m.shade : 1, shaded = new Uint8Array(lit ? t.n : 0);
  const split = t.parks.map((_, i) => [fill[i], fill[i]]), seek = odds > 1, x = t.x, n = new Float64Array(t.parks.length);
  if (lit) {
    const sh = new Float64Array(t.parks.length), xs = new Float64Array(t.parks.length);
    for (let i = 0; i < t.n; i++) {
      const pk = t.k[i * 4 + 2], spare = !!x?.[i];
      if (spare && !seek) continue;
      if (!spare) n[pk]++;
      if (shadeOf(t, i, m.sunDir!)) { shaded[i] = 1; if (spare) xs[pk]++; else sh[pk]++; }
    }
    if (odds !== 1) t.parks.forEach((_, i) => { if (n[i]) split[i] = shadeSplit(fill[i], (sh[i] + xs[i]) / n[i], odds, (n[i] - sh[i]) / n[i]); });
  }
  for (let i = 0; i < t.n; i++) {
    const k0 = t.k[i * 4], rank = t.k[i * 4 + 1], pk = t.k[i * 4 + 2], fl = t.k[i * 4 + 3];
    if (x?.[i] && !(seek && shaded[i] && n[pk])) continue;
    if (!(rank < split[pk][shaded.length && shaded[i] ? 0 : 1] * 256)) continue;
    const qx = t.q[i * 4], qy = t.q[i * 4 + 1], qz = t.q[i * 4 + 2], head = (t.q[i * 4 + 3] / 65536) * 2 * Math.PI, c = chance[pk];
    const key = (hash(((qx & 0xffff) | ((qz & 0xffff) << 16)) >>> 0, t.parks[pk].id) * 4294967296) >>> 0 ^ (k0 >> 3);
    const from = people.length;
    group(t.cx + qx / Q, qy / Q, t.cz + qz / Q, head, Math.max(1, k0 & 7), key, fl, pk, c ? { p: fl & 4 ? c.near : c.far, under5: c.under5 } : null, ground, people, rugs);
    if (shaded.length && shaded[i]) for (let j = from; j < people.length; j++) people[j].shade = true;
  }
  return { people, rugs, now };
}

// ------------------------------------------------------------------------------------------------------------- the panel
const DAY_WORDS: Record<DayKind, string> = { weekday: 'a weekday', saturday: 'a Saturday', sunday: 'a Sunday' };
/** A count of people in the panel's words: under ten in words, then to two figures. */
export function about(n: number): string {
  const r = Math.round(n); if (r < 10) return say(r); const p = 10 ** Math.max(0, Math.floor(Math.log10(r)) - 1); return say(Math.round(r / p) * p);
}
/** A park's fill in a word: busy at 45% of its places' people (about seven tenths of its busiest typical hour), steady from 15%,
 *  quiet above none. */
export const wordOf = (fill: number, people: number) => (people < 0.5 ? 'empty' : fill >= 0.45 ? 'busy' : fill >= 0.15 ? 'steady' : 'quiet');
export interface RestWords { title: string; lines: string[]; basis: Basis; more: string[] }
/** What a click on a person at rest says: their park, how busy it is now, and unfolded, the model's figure and what it rests
 *  on (AT_REST_PLAN.md, "The panel"). `when` is the clock's time in words. */
export function describePark(p: RestPark, file: RestFile, m: RestMoment, when: string): RestWords {
  const n = peopleIn(p, file, m), w = wordOf(fillOf(p, n), n), lines: string[] = [];
  lines.push(w === 'empty' ? 'Empty at this hour.' : `${w[0].toUpperCase()}${w.slice(1)} at this hour. Estimated by the model.`);
  const how = file.how.replace(/\.$/, ''), rests = `${how[0].toLowerCase()}${how.slice(1)}`;
  const count = Math.round(n) === 1 ? 'about one person' : `about ${about(n)} people`;
  const more = [`The model gives ${count} sitting or lying here on ${DAY_WORDS[m.day]} at ${when}, ${rests}.`];
  return { title: p.name ?? 'A park', lines, basis: p.basis, more };
}
