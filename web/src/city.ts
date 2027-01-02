/** What stands and moves in the city and how the page answers: vehicles, marks, weather, labels, panels, and the sky following the data. Run by main.ts, which has started the engine. */
import { BENCH } from './engine/bench.ts'; // bench: first, to seed the random numbers before anything draws one
import * as THREE from 'three';
import { EARLY } from './engine/tiles.ts';
import { flag } from './engine/flags.ts';
import { isPhone } from './engine/device.ts';
import { COMMON_FRAG, COMMON_VERT, U } from './engine/env.ts';
import { treeUniforms } from './engine/trees.ts';
import { applySky, phenology, season as citySeason } from './engine/sky.ts';
import { SPECIES } from './engine/species.ts';
import { Weather } from './engine/weather.ts';
import { askedRise, type FloodLook } from './engine/flood-look.ts';
import { readView, spent, viewUrl, type Flag, type View } from './ui/share.ts';
import { NEAREST } from './engine/camera.ts';
import { Cars } from './engine/cars.ts';
import type { Plan } from './engine/ahead.ts';
import type { Seats } from './engine/seats.ts';
import { Pools } from './engine/pools.ts';
import { Live } from './live/store.ts';
import { Fleet } from './live/fleet.ts';
import { faintMat, ghostMat, vehicleDepth, vehicleMat } from './live/models.ts';
import { World } from './live/world.ts';
import { LAYERS, STARTS, layer, layerOfEntity } from './live/layers.ts';
import { offerPeopleLayers } from './live/people-layers.ts';
import type { People } from './engine/people.ts';
import { h } from './ui/dom.ts';
import { paintAt, type Walls } from '../../shared/graffiti.ts';
import { App, type Poi } from './ui/app.ts';
import { Clock } from './ui/clock.ts';
import { Labels, type Place } from './ui/labels.ts';
import { toX, toZ } from '../../shared/geo.ts';
import { CITY, SOUTHERN } from '../../shared/city.ts';
import { fTime, fWhen, hourIn } from './ui/dom.ts';
import { float } from './ui/floats.ts';
import { OPENING, boot, canvas, en, hash, landing, pref, prog, sess, sound } from './main.ts';

try { await landing; } catch (e) { prog('The city files could not be loaded. Retrying shortly.', 0.06); setTimeout(() => location.reload(), 12000); throw e; }
/** What the first view does not need, kept back until it is whole (or half a minute has gone): the lines vehicles run on, then the names of places, then people. */
const HOLD = flag('hold', false, 'route shapes, place names and people fetched once the first view is whole'), whole = HOLD ? Promise.race([en.city.whole, new Promise<void>((ok) => setTimeout(ok, 30000))]) : null;
const placesUrl = 'city/places.json?v=' + en.city.version, lines = whole?.then(() => fleet.load()), places: Promise<any> | undefined = lines?.catch(() => {}).then(() => fetch(placesUrl, { priority: 'low' })).then((r) => r.json());
const pools = new Pools(en); en.onFrame.push(() => pools.update());
prog('Finding everyone', 0.5);
// people on foot and on wheels: offered, loaded and drawn only in a city whose bake wrote p tiles (engine/people.ts)
let people: People | null = null, schools: Float32Array | null = null; const withPeople = offerPeopleLayers(en.city.meta);
const live = new Live(), fleet = new Fleet(en), world = new World(en, live, fleet), weather = new Weather(en), cars = new Cars(en), labels = new Labels(en), clock = new Clock(live, fleet, world); world.time = () => clock.now(); void en.city.exact.then(() => world.invalidate()); // marks set down before all the heights were in
document.body.insertBefore(labels.el, document.getElementById('ui')); labels.on = pref('labels', true);
// radar drape
const radar = () => { const on = layer('radar').on, r: any = live.get('radar'), m = weather.radar, u = r?.url, b = r?.bounds; m.visible = false; if (!on || !u || !b || u.includes('{')) return; const [w, s, e, n] = Array.isArray(b) ? b : [b.west, b.south, b.east, b.north]; new THREE.TextureLoader().load('api/img?u=' + encodeURIComponent(u), (t) => { (m.material as THREE.ShaderMaterial).uniforms.t.value?.dispose?.(); (m.material as THREE.ShaderMaterial).uniforms.t.value = t; const x0 = toX(w), x1 = toX(e), z0 = toZ(n), z1 = toZ(s); m.position.set((x0 + x1) / 2, 900, (z0 + z1) / 2); m.scale.set(x1 - x0, 1, z1 - z0); m.visible = layer('radar').on; }); };
// neighbourhood outline
const hoodLine = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xe9c98c, transparent: true, opacity: 0.9, depthTest: false })); hoodLine.renderOrder = 46; hoodLine.frustumCulled = false; hoodLine.visible = false; en.scene.add(hoodLine);
const drawHood = (r: [number, number][] | null) => { hoodLine.visible = !!r; if (!r) return; const P: number[] = []; for (let i = 0; i + 1 < r.length; i++) { const n = Math.max(1, Math.ceil(Math.hypot(r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1]) / 40)); for (let k = 0; k < n; k++) for (const f of [k / n, (k + 1) / n]) { const x = r[i][0] + (r[i + 1][0] - r[i][0]) * f, z = -(r[i][1] + (r[i + 1][1] - r[i][1]) * f); P.push(x, en.city.height(x, z) + 3, z); } } hoodLine.geometry.dispose(); hoodLine.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); };
const app = new App(en, live, fleet, world, clock, { radar, drawHood, plain: (v) => (U.uPlain.value = v ? 1 : 0), sea: (open) => void showSea(open), years: (site) => void showYears(site), link: () => link() }); app.hoods = en.city.meta.hoods; app.labelsOn = () => labels.on; app.setLabels = (v) => { labels.on = v; try { localStorage.setItem('lb.labels', JSON.stringify(v)); } catch { /* ignore */ } };
// benches, café tables and the people at them, in a city baked with them (engine/seats.ts)
let seats: Seats | null = null, outside: any = null;
if (en.city.meta.seats) void import('./engine/seats.ts').then((m) => m.loadSeats(en.city, CITY.timeZone)).then((s) => { if (s) { seats = s; en.scene.add(s.group); (window as any).lb.seats = s; } }).catch((e) => console.warn('seats', e));
if (withPeople) void (async () => {
  if (places) await places.catch(() => {});
  const m = en.city.meta, file = m.movement === true ? 'movement.json' : typeof m.movement === 'string' ? m.movement : null, get = (f: string | null | undefined) => (f ? fetch(`city/${f}?v=${en.city.version}`).then((r) => (r.ok ? r.json() : null)).catch(() => null) : null);
  const [{ People: P, linkWords, init, LAYER_HINT }, movement, stations] = await Promise.all([import('./engine/people.ts'), get(file), get(m.stations)]);
  init({ T: { BufferGeometry: THREE.BufferGeometry, BufferAttribute: THREE.BufferAttribute, Float32BufferAttribute: THREE.Float32BufferAttribute, InstancedBufferGeometry: THREE.InstancedBufferGeometry, InstancedBufferAttribute: THREE.InstancedBufferAttribute, ShaderMaterial: THREE.ShaderMaterial, Mesh: THREE.Mesh, Group: THREE.Group, Vector2: THREE.Vector2, Vector3: THREE.Vector3, Vector4: THREE.Vector4, Color: THREE.Color, Sphere: THREE.Sphere, DynamicDrawUsage: THREE.DynamicDrawUsage, DataTexture: THREE.DataTexture }, U, COMMON_FRAG, COMMON_VERT, a2c: treeUniforms.uA2C, hourIn, timeZone: CITY.timeZone, wardrobe: CITY.wardrobe, city: CITY.id === 'melbourne' ? 'melbourne' : 'sydney' }); people = new P({ movement, stations: Array.isArray(stations) ? stations : null }); people.now = () => clock.now(); people.wall = () => live.now(); people.schools = schools;
  en.scene.add(people.group); en.city.people = people; app.linkPanel = (key, i) => linkWords(people!, key, i, fTime(people!.at ?? clock.now())); if (LAYER_HINT) app.layerHints = { walking: LAYER_HINT, riding: LAYER_HINT };
  (window as any).lb.people = people;
})().catch((e) => console.warn('people', e));
fetch('api/sources', { priority: 'low' }).then((r) => r.json()).then((l) => app.setNames(l)).catch(() => {});
(places ?? fetch(placesUrl, { priority: 'low' }).then((r) => r.json())).then((d) => {
  const L: Place[] = [], K: Record<string, string> = { museum: 'Museum', attraction: 'Attraction', theatre: 'Theater', library: 'Library', university: 'University', college: 'College', hospital: 'Hospital', stadium: 'Stadium', park: 'Park', station: 'Station', lighthouse: 'Lighthouse', peak: 'Hill', bay: 'Water', monument: 'Monument', memorial: 'Memorial', fort: 'Fort', aerodrome: 'Airport', terminal: 'Airport terminal', place_of_worship: 'Place of worship', hotel: 'Hotel', artwork: 'Public art', townhall: 'City or town hall', courthouse: 'Courthouse' };
  for (const h of CITY.hulks ?? []) for (const p of d.poi) if (p.n === h.name) { p.x = toX(h.lon); p.y = -toZ(h.lat); } // a museum ship's name goes with it when it shifts berth
  app.poi = d.poi.map((p: any): Poi => ({ n: p.n, k: K[p.k.split('=')[1]] ?? p.k.split('=')[1].replace(/_/g, ' ').replace(/^./, (c: string) => c.toUpperCase()), x: p.x, z: -p.y, w: p.w })); for (const p of d.places) app.poi.push({ n: p.n, k: p.k[0].toUpperCase() + p.k.slice(1), x: p.x, z: -p.y, w: p.k === 'city' || p.k === 'town' ? 2 : 1 }); app.streets = d.streets.map((s: any) => [s[0], s[1], -s[2], s[3]]);
  for (const q of en.city.meta.hoods) L.push({ n: q.n, x: q.x, z: -q.y, rank: 20 - Math.min(9, q.a / 1.2e6), cls: 'hood', lo: 0.9, hi: 13, pad: 20 });
  const names = new Set(en.city.meta.hoods.map((q) => q.n)); for (const p of d.places) { if (p.n === CITY.place) L.push({ n: CITY.place, x: p.x, z: -p.y, rank: 0, cls: 'city', lo: 13, hi: 400 }); else if (p.k === 'city' || p.k === 'town') L.push({ n: p.n, x: p.x, z: -p.y, rank: p.k === 'city' ? 4 : 8, cls: p.k === 'city' ? 'city' : 'town', lo: 3, hi: p.k === 'city' ? 90 : 46 }); else if (p.k === 'island' || p.k === 'islet') L.push({ n: p.n, x: p.x, z: -p.y, rank: 26, cls: 'isl', lo: 0.6, hi: 11 }); else if (!names.has(p.n) && (p.k !== 'square' || !CITY.squares || CITY.squares.some((q) => p.n.startsWith(q))) && ['suburb', 'neighbourhood', 'village', 'quarter', 'square'].includes(p.k)) L.push({ n: p.n, x: p.x, z: -p.y, rank: p.k === 'suburb' ? 24 : 34, cls: 'sub', lo: 0.6, hi: p.k === 'suburb' ? 9 : 4.2 }); }
  for (const p of pools.sites) { L.push({ n: p.name, x: p.x, z: p.z, rank: 39, cls: 'mark', lo: 0, hi: 2.4 }); if (!app.poi.some((q) => q.n === p.name)) app.poi.push({ n: p.name, k: p.ocean ? 'Ocean pool' : 'Pool', x: p.x, z: p.z, w: 1 }); }
  for (const w of CITY.waters) L.push({ n: w.name, x: toX(w.lon), z: toZ(w.lat), rank: 12, cls: 'water', lo: 0.8, hi: w.hi });
  const top = d.poi.filter((p: any) => p.w && /museum|attraction|stadium|university|library|monument|lighthouse|theatre|park|fort|ship|castle|terminal|zoo|aquarium|college/.test(p.k)).sort((a: any, b: any) => b.a - a.a); const seen = new Set<string>(); let i = 0; for (const p of top) { if (seen.has(p.n) || p.n.length > 34) continue; seen.add(p.n); L.push({ n: p.n, x: p.x, z: -p.y, rank: 40 + i++ * 0.01, cls: 'mark', lo: 0, hi: p.a > 60000 ? 4 : p.a > 6000 ? 2.2 : 1.1, pad: 14 }); if (i > 1400) break; }
  for (const s of d.streets) if (s[0].length < 26) L.push({ n: s[0], x: s[1], z: -s[2], rank: 70, cls: 'st', lo: 0, hi: 0.75 }); labels.set(L);
  if (en.city.meta.tiles.p?.length) { const S = d.poi.filter((p: any) => p.k === 'amenity=school'); schools = new Float32Array(S.flatMap((p: any) => [p.x, -p.y])); if (people) people.schools = schools; }
}).catch(() => {});
live.onEntity.push((e) => { if (clock.isLive) fleet.set(e); }); live.onDrop.push((id) => { if (clock.isLive) fleet.drop(id); }); live.onEnv.push((k) => { if (k === 'radar') radar(); });
fleet.show = (t) => { if (years?.away) return false; const l = layerOfEntity(t.e); return !l || l.on || t.e.id === fleet.selected; };
en.speed = () => (weather.rain > 0 || weather.snow > 0 || fireworks?.alive ? Infinity : 35 * Math.max(1, fleet.playback)); // ?perf=rest: no frame left out while rain or snow falls or fireworks burn, and fewer in played-back time
const shapes = (lines ?? fleet.load()).catch(() => {}); if (BENCH) { BENCH.begin(live, fleet, shapes); void import('./ui/bench.ts').then((m) => m.showBench(BENCH!)); } /* bench: a simulated fleet, not the feeds */ else live.start(); if (new URLSearchParams(location.search).get('perf') === '?') void import('./ui/bench.ts').then((m) => m.showSwitches()); /* bench: the list of switches */

// -------------------------------------------------------------- the world follows the data
const S = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }; const cur = { snow: 0, wet: 0, cloud: 0.3, precip: 0, snowf: 0, vis: 16000 };
const PREV: Record<string, any> = { snow: { wx: 'snow', snowMmH: 3, precipMmH: 2, cloud: 0.72, visibilityM: 11000, snowDepthM: 0.15, tempC: -3, windMps: 5 }, rain: { wx: 'rain', precipMmH: 5, rainMmH: 5, cloud: 1, visibilityM: 8000, tempC: 11, windMps: 7 }, fog: { wx: 'fog', visibilityM: 700, cloud: 1, tempC: 8, windMps: 1 }, spring: { cloud: 0.25 }, summer: { cloud: 0.2 }, autumn: { cloud: 0.2 } };
// a season preview, in a city with a season of its own, is the middle of that season's middle month in its own hemisphere
const MID: Record<string, number> = { spring: 3, summer: 6, autumn: 9, winter: 0, snow: 0 }, previewDate = (p: string, t: number) => Date.UTC(new Date(t).getUTCFullYear(), (MID[p] + (SOUTHERN ? 6 : 0)) % 12, 15);
let typical = 0.5; const TRAFFIC = [0.10, 0.06, 0.05, 0.05, 0.08, 0.2, 0.46, 0.78, 0.84, 0.66, 0.58, 0.6, 0.64, 0.64, 0.7, 0.8, 0.9, 0.92, 0.76, 0.58, 0.46, 0.38, 0.28, 0.18];
let flood: import('./engine/flood.ts').Flood | null = null; // the sea risen over the city, once asked for
let skyT = 0; function sky(dt: number) {
  const w: any = { ...(clock.sharedWx ?? clock.weather() ?? {}), ...(clock.preview ? PREV[clock.preview] : {}) }, f: any = clock.env('forecast'), t = clock.lightTime(), k = 1 - Math.exp(-dt * 1.2); outside = w; const sd = clock.seasonAt ?? (SPECIES.own && clock.preview && clock.preview in MID ? previewDate(clock.preview, t) : t), ph = SPECIES.own ? citySeason(sd) : phenology(sd); SPECIES.update(sd); const recent = (f?.historyDays ?? []).slice(-5).reduce((s: number, d: any) => s + (d.snowMm ?? d.snow ?? 0), 0); const depth = w.snowDepthM ?? 0, snowing = (w.snowMmH ?? 0) > 0 || w.wx === 'snow'; let snow = clock.preview && clock.preview !== 'snow' ? 0 : Math.max(S(0.0, 0.07, depth), snowing && (w.tempC ?? 5) < 1 ? 0.35 : 0, depth > 0 ? Math.min(0.5, recent / 80) : 0); const pr = w.precipMmH ?? 0, wet = snowing ? 0.25 : Math.min(1, pr > 0 ? 0.55 + pr * 0.15 : w.wx === 'rain' || w.wx === 'thunder' ? 0.5 : 0);
  cur.snow += (snow - cur.snow) * k; cur.wet += (wet - cur.wet) * (wet > cur.wet ? k : k * 0.15); cur.cloud += ((w.cloud ?? 0.3) - cur.cloud) * k; cur.vis += ((w.visibilityM ?? 16000) - cur.vis) * k; const season = SPECIES.own ? ph : clock.preview === 'spring' ? { leaf: 0.7, autumn: 0, spring: 1, grass: 0.9 } : clock.preview === 'summer' ? { leaf: 1, autumn: 0, spring: 0, grass: 1 } : clock.preview === 'autumn' ? { leaf: 0.95, autumn: 1, spring: 0, grass: 0.8 } : clock.preview === 'snow' ? { leaf: 0, autumn: 1, spring: 0, grass: 0.2 } : ph;
  const s = applySky(t, { ...w, cloud: cur.cloud, visibilityM: cur.vis }, { ...season, snow: cur.snow, wet: cur.wet }); en.night = s.night; sun = s.alt; en.soft = 1 - S(-1, 9, s.alt); en.exposure = 1.16 + 0.55 * (1 - S(2, 30, s.alt)) + 0.2 * S(0, -10, s.alt) + 0.3 * S(-6, 1, s.alt) * (1 - S(6, 18, s.alt)); U.uHour.value = hourIn(t); weather.rain = snowing ? 0 : Math.min(1, pr > 0 ? 0.25 + pr * 0.11 : w.wx === 'rain' || w.wx === 'thunder' ? 0.22 : 0); weather.snow = snowing ? Math.min(1, 0.25 + (w.snowMmH ?? 0.5) * 0.2) : 0; const lt: any = clock.env('lightning'); weather.lightning = clock.preview ? 0 : w.wx === 'thunder' || lt?.active ? 1 : 0; const tide: any = clock.env('tide'); U.uTide.value += ((tide?.levelMsl ?? 0) - U.uTide.value) * k; U.uLevel.value = U.uTide.value; const sea: any = clock.env('sea'); if (sea?.waveM != null && !clock.preview) U.uWave.value = Math.min(1, U.uWave.value * 0.5 + sea.waveM * 0.2);
  // representative traffic volume: typical curve by hour, pulled toward observed road speeds when a feed provides them
  const hr = hourIn(clock.now()), i = Math.floor(hr), base = TRAFFIC[i % 24] + (TRAFFIC[(i + 1) % 24] - TRAFFIC[i % 24]) * (hr - i), dow = new Date(clock.now()).getDay(); typical += (base * (dow === 0 || dow === 6 ? 0.78 : 1) - typical) * k; let obs = 0, n = 0; for (const e of live.entities.values()) if (e.kind === 'roadsegment' && typeof e.props.ratio === 'number') { obs += e.props.ratio as number; n++; } U.uTraffic.value = n > 5 ? typical * 0.5 + (1.15 - obs / n) * 0.6 : typical; const today = !years?.away; world.group.visible = fleet.lines.visible = today; labels.past = !!years?.past; if (seats) seats.group.visible = today; U.uTrafficOn.value = today && layer('traffic').on && !en.city.focus.bare ? 1 : 0; if (people) { people.on.walk = today && !!layer('walking')?.on; people.on.ride = today && !!layer('riding')?.on; people.on.flow = today && !!layer('active-flow')?.on; people.reading = clock.env('movement') ?? null; } U.uXray.value += (fleet.xray - U.uXray.value) * (1 - Math.exp(-dt * 4)); weather.update(dt, w);
}
// fireworks (engine/fireworks.ts), loaded when first switched on in the Light panel
let fireworks: import('./engine/fireworks.ts').Fireworks | null = null, lighting = false;
function celebrate(dt: number) {
  if (fireworks) { fireworks.on = clock.fireworks; return fireworks.update(dt); }
  if (!clock.fireworks || lighting || !CITY.fireworks) return; lighting = true;
  void import('./engine/fireworks.ts').then(({ Fireworks }) => { fireworks = new Fireworks(en, CITY.fireworks!.sites.map((s) => ({ x: toX(s.lon), y: s.up ?? 0, z: toZ(s.lat) })), CITY.fireworks!.bridge); (window as any).lb.fireworks = fireworks; }).catch((e) => { console.warn('fireworks', e); clock.setFireworks(false, true); setTimeout(() => { lighting = false; }, 5000); });
}
// the lamps along a great bridge's deck (engine/span.ts), in a city that has one
if (CITY.fireworks?.bridge) void import('./engine/span.ts').then(({ lightSpan }) => { en.onFrame.push(lightSpan(en, CITY.fireworks!.bridge!, () => years?.bridgeUp('Sydney Harbour Bridge') ?? true)); }).catch((e) => console.warn('bridge lamps', e));
// birds calling from the trees near the view (live/birdsong.ts), loaded once a view first comes close; `sun` is the sky's own
let sun = 0, birdsong: import('./live/birdsong.ts').Birdsong | null = null, singing = false; app.birdsong = { get on() { return pref('birdsong', true); }, set on(v: boolean) { try { localStorage.setItem('lb.birdsong', JSON.stringify(v)); } catch { /* ignore */ } v ? sound.wake() : sound.settle(); } };
function sing() {
  if (birdsong) return birdsong.update(); if (singing || en.rig.pose.dist > 1500) return; singing = true;
  void Promise.all([import('./live/birdsong.ts'), import('./ui/calendar.ts'), import('../../shared/nature/calendar/chosen.ts'), import('../../shared/nature/birdsong/songs.json')]).then(([B, C, cal, songs]) => {
    if (!cal.default) return; const birds = C.curves(cal.default as Parameters<typeof C.curves>[0]), v = new THREE.Vector3();
    const about = () => en.city.treesAbout(en.rig.focus.x, en.rig.focus.z, B.RADIUS);
    birdsong = new B.Birdsong(sound, () => ({ trees: fleet.xray ? 0 : about().n, dist: en.rig.pose.dist, sun, morning: hourIn(clock.lightTime()) < 12, rain: weather.rain }),
      (s) => B.choir(birds, songs.default as import('./live/birdsong.ts').Songs, C.weekAt(clock.seasonAt ?? clock.now(), CITY.timeZone), s),
      () => { const t = about().tree; return t && { x: t.x, z: t.z, pan: v.set(t.x, t.y, t.z).project(en.rig.cam).x, away: Math.min(1, Math.hypot(t.x - en.rig.focus.x, t.z - en.rig.focus.z) / B.RADIUS) }; });
    (window as any).lb.birdsong = birdsong;
  }).catch((e) => console.warn('birdsong', e));
}
en.onFrame.push((dt, now) => { clock.tick(dt); sky(dt); flood?.update(dt, now); celebrate(dt); sing(); fleet.update(now, dt, live.skew); cars.update(fleet.onRoads()); world.update(dt); if (seats) seats.folk = people?.near.folk ?? null; seats?.update(en.rig.cam, clock.now(), outside, !years?.away && (layer('walking')?.on ?? true)); labels.el.classList.toggle('hush', en.city.focus.bare); labels.update(); app.tick(now); if ((en.city.loadedOnce || (now > 6500 && en.city.stats().tiles >= 45)) && !boot.classList.contains('out')) openUp(7); else if (!boot.classList.contains('out')) prog(live.connected ? 'Building the city' : 'Finding everyone', 0.5 + 0.5 * Math.min(1, en.city.stats().tiles / 70)); if (now - skyT > 1500 && !BENCH) { skyT = now; const p = en.rig.view, n = `#${p.x.toFixed(0)},${p.z.toFixed(0)},${p.dist.toFixed(0)},${(((p.az % 360) + 360) % 360).toFixed(0)},${p.tilt.toFixed(0)}`; if (n !== location.hash && !app.ambient && boot.classList.contains('out')) history.replaceState(null, '', n); } });
/** Take the loading screen away, and fly to the opening view: one step, whether the city is ready or, on a
 *  slow connection, has kept them waiting long enough. */
function openUp(seconds: number) { boot.classList.add('out'); setTimeout(() => boot.remove(), 1400); if (!hash) en.rig.flyTo(OPENING, seconds); }
setTimeout(() => { if (!boot.classList.contains('out')) openUp(2.5); }, 15000);

// -------------------------------------------------------------- pointing at things
/** The mark at a place on the screen, if marks are drawn. */ const mark = (x: number, y: number) => (en.city.focus.bare ? null : world.pick(x, y));
const at = (e: PointerEvent | MouseEvent) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] as const; }; let hov = 0;
/** How far along a ray through a place on the screen the picture is, for one in the street: too near the buildings for their boxes to say. */
const seen = (ray: THREE.Ray, x: number, y: number) => en.depthAt(x, y) / Math.max(0.01, ray.direction.dot(en.rig.cam.getWorldDirection(new THREE.Vector3())));
const vehicle = (e: PointerEvent | MouseEvent) => { if (en.city.focus.bare) return null; const ray = en.rig.ray(e.clientX, e.clientY), [x, y] = at(e); return fleet.pick(ray, () => (en.rig.street ? seen(ray, x, y) + 2 : en.mpp < 5 ? en.city.pick(ray)?.point.distanceTo(ray.origin) : null) ?? Infinity, x, y, en.rig.cam, canvas.clientWidth, canvas.clientHeight, en.rig.street); };
canvas.addEventListener('pointermove', (e) => { if (e.buttons || performance.now() - hov < 40) return; hov = performance.now(); const [x, y] = at(e), m = mark(x, y), t = m ? null : vehicle(e); world.hover = m?.id ?? null; fleet.hover = t?.e.id ?? null; canvas.classList.toggle('hit', !!(m || t)); canvas.title = m ? (m.ev?.title ?? m.e?.label ?? '') : t ? t.e.label : ''; });
const planBox = (p: Plan) => { const { box, base, top } = years!.ahead!.extent(p); return { box, base, top, x: (box[0] + box[2]) / 2, z: (box[1] + box[3]) / 2 }; };
// graffiti from the wiki, once the city stands; and choosing a wall to paint, which is done on the wiki's own page
let graffiti: import('./live/graffiti.ts').Graffiti | null = null, chooser: import('./live/graffiti.ts').Chooser | null = null, choosing = false;
if (!BENCH) void (whole ?? Promise.resolve()).then(() => fetch('api/graffiti', { priority: 'low' })).then((r) => (r.ok ? r.json() : null)).then(async (w: Walls | null) => {
  if (!w?.wiki) return; const G = await import('./live/graffiti.ts'); graffiti = new G.Graffiti(en, w.pieces); chooser = new G.Chooser(en); app.setWalls(w.wiki, w.pieces.length); en.onFrame.push((_, now) => { graffiti!.update(now, (layer('graffiti')?.on ?? true) && !years?.away && !en.city.focus.bare); if (choosing && !en.rig.street) stop(); });
  const say = h('b', {}, 'Choose a wall'), go = h('a', { target: '_blank', rel: 'noopener', onclick: () => setTimeout(stop) }, 'Paint it'), size = (by: number, sign: string, name: string) => h('button', { type: 'button', title: name, 'aria-label': name, onclick: () => { chooser!.grow(by); tell(); } }, sign);
  const strip = h('div', { class: 'hud paint', hidden: true, role: 'group', 'aria-label': 'Graffiti' }, h('i'), say, size(-1, '−', 'Smaller'), size(1, '+', 'Larger'), go, h('button', { type: 'button', onclick: () => stop() }, 'Cancel')); app.root.append(strip);
  const tell = () => { const p = chooser!.place, [W, H] = G.SIZES[chooser!.size]; say.textContent = `${p ? '' : 'Choose a wall, '}${W} × ${H} m`; go.hidden = !p; if (p) go.setAttribute('href', paintAt(w.wiki!, CITY.id, p)); };
  const stop = () => { choosing = false; chooser!.end(); strip.hidden = true; }; told = tell; app.paint = () => { if (choosing) return stop(); choosing = true; strip.hidden = false; app.select(null); tell(); void en.city.wallsAbout(en.rig.view.x, en.rig.view.z); };
  addEventListener('keydown', (e) => { if (choosing && e.key === 'Escape') { e.stopImmediatePropagation(); stop(); } }, true);
}).catch((e) => console.warn('graffiti', e));
let told = () => {};
canvas.addEventListener('click', (e) => { if (en.rig.wasDrag) return; if (choosing) { if (!chooser!.at(en.rig.ray(e.clientX, e.clientY))) app.say('That is not a wall'); return told(); }
  { const ray = en.rig.ray(e.clientX, e.clientY), g = en.mpp < 1 || en.rig.street ? graffiti?.pick(ray, 200) : null; if (g && (seen(ray, ...at(e)) > g.dist - 0.5)) return app.select({ t: 'graffiti', piece: g.piece, x: toX(g.piece.art.lon), z: toZ(g.piece.art.lat) }); }
  const [x, y] = at(e), m = mark(x, y); if (m) { app.select({ t: m.ev ? 'event' : 'entity', id: m.id }); return; } const t = vehicle(e); if (t) { app.select({ t: 'entity', id: t.e.id }); return; } const ray = en.rig.ray(e.clientX, e.clientY);
  // a planned building, in the years ahead, if nearer than what stands today
  { const yr = years?.year, q = yr && yr > new Date().getFullYear() && en.mpp < 12 ? years!.ahead?.pick(ray, yr) : null, near = !q ? 0 : en.rig.street ? seen(ray, x, y) : en.mpp < 5 ? en.city.pick(ray)?.point.distanceTo(ray.origin) ?? Infinity : Infinity; if (q && near >= q.dist - 1) { app.select({ t: 'plan', ...planBox(q.plan), plan: q.plan }); return; } }
  if (en.rig.street) return pointed(e, ray, seen(ray, x, y));
  const b = en.mpp < 5 ? en.city.pick(ray) : null, tr = en.mpp < 3 ? en.city.pickTree(ray, b ? b.point.distanceTo(ray.origin) : Infinity) : null;
  // a link of people on foot or riding, if nearer than the building or tree: a click finds the link, never a person
  const lk = people && en.mpp < 3 && !en.city.focus.bare ? people.pick(ray, en.mpp, Math.min(b ? b.point.distanceTo(ray.origin) : Infinity, tr ? tr.dist : Infinity)) : null;
  if (lk) chooseLink(lk); else if (tr) chooseTree(tr); else if (b) chooseBuilding(e, b); else app.select(null); });
type Hit<T> = NonNullable<T>;
const chooseLink = (lk: { key: string; i: number; point: THREE.Vector3 }) => app.select({ t: 'link', key: lk.key, i: lk.i, x: lk.point.x, z: lk.point.z });
const chooseTree = (tr: Hit<ReturnType<typeof en.city.pickTree>>) => app.select({ t: 'tree', x: tr.x, z: tr.z, h: tr.h, taxon: tr.taxon, q: tr.q, crown: tr.crown, planted: tr.planted });
const chooseBuilding = (e: MouseEvent, b: Hit<ReturnType<typeof en.city.boxAt>>) => app.select({ t: 'building', id: b.id, name: b.name, x: b.x, z: b.z, top: b.top, base: b.base, box: b.box, attr: en.probe(e.clientX, e.clientY, en.city.buildingProbe(b.box)) });
/** A click by someone in the street, on neither a mark nor a vehicle: what the picture shows there, `away` metres off. The ground is somewhere to
 *  walk; else it is a building, if on its walls, a tree, or someone on a path, which finds the path. */
function pointed(e: MouseEvent, ray: THREE.Ray, away: number) {
  if (away > 2500) return app.select(null); const p = ray.at(away, new THREE.Vector3()), C = en.city, up = p.y - C.floor(p.x, p.z, p.y), slack = 0.35 + away * 0.004, on = C.onBuilding(p.x, p.y, p.z, slack);
  if (on !== true && Math.abs(up) < 0.15 + away * 0.006) { if (app.sel) app.select(null); else if (away < 300) en.rig.walkTo(p.x, p.z); return; }
  const b = on === false ? null : C.boxAt(p.x, p.y, p.z, 1 + slack); if (b && on) return chooseBuilding(e, b); const tr = C.focus.bare ? null : C.treeAt(p.x, p.y, p.z); if (tr) return chooseTree(tr); if (b) return chooseBuilding(e, b);
  const lk = people && !C.focus.bare && up > 0 && up < 2.6 ? people.pick(new THREE.Ray(new THREE.Vector3(p.x, p.y + 20, p.z), new THREE.Vector3(0, -1, 0)), 0.7) : null; if (lk) chooseLink(lk); else app.select(null);
}
canvas.addEventListener('dblclick', (e) => { if (en.rig.street) return; const p = en.city.ground(en.rig.ray(e.clientX, e.clientY)); const t = vehicle(e); if (t) { app.select({ t: 'entity', id: t.e.id }); if (en.rig.goal.dist > 5200) app.closeIn(1900); } else if (app.sel && en.rig.orbiting) app.closeIn(Math.max(NEAREST * 1.5, en.rig.goal.dist * 0.5)); else if (p) en.rig.flyTo({ x: p.x, z: p.z, dist: Math.max(NEAREST * 1.5, en.rig.goal.dist * 0.5) }); });
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); try { sessionStorage.setItem('lb.lost', String(+(sess('lost') ?? 0) + 1)); sessionStorage.removeItem('lb.force'); } catch { /* ignore */ } setTimeout(() => location.reload(), 1200); });
{ /* the shaders of what has been made since main.ts: vehicles, marks, weather, cars */ const some = new THREE.Group(), g = new THREE.BufferGeometry(); for (const m of [vehicleMat, ghostMat, faintMat, vehicleDepth]) some.add(new THREE.InstancedMesh(g, m, 1)); en.warm(some); en.warm(); }
if (!EARLY) en.start(); (window as any).lb = { e: en, U, live, fleet, world, app, clock, labels, weather, cars, bench: BENCH };
// the car configurator (ui/car-fit.ts), loaded only when asked for with ?cars
if (new URLSearchParams(location.search).has('cars')) void import('./ui/car-fit.ts').then(({ openCarFit }) => openCarFit(en, cars, clock)).catch((e) => console.warn('car configurator:', e));
// the risen sea and its panel (docs/FLOOD_PLAN.md), loaded when first asked for: by the button in the bar, or by the address, where
// ?sea=20 is 20 m up and ?sea alone all the polar ice. The sea stays where it was put when the panel is closed.
const shared = BENCH ? null : readView(location.search), rise = askedRise(location.search); let seaPanel: Promise<HTMLElement> | null = null, seaSaved: FloodLook | null = null;
function loadSea(to: number) {
  const b = document.getElementById('b-sea'); b?.classList.add('busy');
  return Promise.all([import('./engine/flood.ts'), import('./ui/flood-fit.ts')]).then(([F, P]) => {
    const f = new F.Flood(en), up = (v: number) => { b?.classList.toggle('act', v > 0); b?.setAttribute('aria-pressed', String(v > 0)); }; f.goal = to; seaSaved = F.SAVED; const p = P.openFloodFit(en, f, clock, { up, close: () => app.close(), look: shared?.look });
    p.hidden = true; app.root.append(p); float(p, { key: 'sea', top: 48 }); en.post.flood = f; flood = f; (window as any).lb.flood = f; return p;
  }).finally(() => b?.classList.remove('busy'));
}
/** Which was asked for last, open or shut: the panel may still be on its way when it is shut again. */ let seaOpen = false;
async function showSea(open: boolean) {
  seaOpen = open; if (!open && !seaPanel) return;
  try { const p = await (seaPanel ??= loadSea(rise ?? 65)); p.hidden = !seaOpen; } catch (e) { console.warn('sea level:', e); seaPanel = null; if (seaOpen) { app.close(); app.say('Sea level could not be loaded just now'); } }
}
// the city by year, and a landmark's own years (engine/years.ts, ui/years-bar.ts), offered where the city has them and loaded when asked for
let years: import('./engine/years.ts').Years | null = null, yearsBar: Promise<import('./ui/years-bar.ts').YearsBar> | null = null, barNow: import('./ui/years-bar.ts').YearsBar | null = null;
const offered = BENCH ? Promise.resolve(false) : fetch('city/y/index.json', { priority: 'low', cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).then((d) => { if (!d?.from) return false; app.offerYears({ tall: d.tall, sites: d.sites.flatMap((s: { name: string; names?: string[] }) => s.names ?? [s.name]), known: (id) => years?.known(id) ?? null }); return true; }).catch(() => false);
function loadYears() {
  const b = document.getElementById('b-years'); b?.classList.add('busy');
  return Promise.all([import('./engine/years.ts').then((m) => m.Years.open(en)), import('./ui/years-bar.ts')]).then(([y, P]) => {
    years = y; app.planSource = y.ahead?.file.source ?? null; (window as any).lb.years = y; const bar = P.yearsBar(y, en.onFrame, { shut: () => b?.classList.remove('act'), moved: () => { world.invalidate(); if (app.planned && !(years!.year! >= app.planned - 0.5)) app.select(null); } }); app.root.append(bar.el); float(bar.el, { key: 'years', edges: 'ew', least: [380, 0] }); return (barNow = bar);
  }).finally(() => b?.classList.remove('busy'));
}
async function showYears(site?: string, at?: number) {
  if (!(await offered)) return; if (barNow?.at() && !site && barNow.at()!.site === null && at === undefined) { barNow.close(); return; }
  try { const bar = await (yearsBar ??= loadYears()), k = site ? years!.siteNamed(site) : -1; if (site && k < 0) return; if (k >= 0) { const s = years!.index.sites[k], V = s.view; bar.site(k, at ?? s.stages[0][0]); if (at === undefined && !en.rig.street) en.rig.flyTo({ x: toX(V.lon), z: toZ(V.lat), dist: V.dist * (isPhone() ? 1.5 : 1), az: V.az, tilt: V.tilt }, 2); } else bar.city(at); document.getElementById('b-years')?.classList.toggle('act', k < 0); }
  catch (e) { console.warn('years:', e); yearsBar = null; app.say('The years could not be loaded just now'); }
}
if (shared) followLink(shared); else if (rise !== null) app.toggle('sea');
/** A link to the view as it stands (ui/share.ts), and when it opens at, in words. */
function link() {
  const p = en.rig.street ? en.rig.view : en.rig.pose, at = clock.isLive ? undefined : clock.now(), light = clock.lightOffset != null ? clock.lightTime() : undefined, flags: Flag[] = [];
  if (fleet.xray) flags.push('underground'); if (!labels.on) flags.push('nonames'); if (!fleet.trails) flags.push('notrails'); if (U.uPlain.value) flags.push('plain'); if (!en.post.dof) flags.push('nofocus');
  const sea = flood && flood.goal > 0 ? flood : null, own = sea ? Object.entries(sea.look).filter(([k, v]) => v !== seaSaved?.[k as keyof FloodLook]) : [];
  const v: View = { cam: { x: p.x, z: p.z, dist: p.dist, az: p.az, tilt: p.tilt }, light, at, speed: clock.speed, paused: clock.paused, wx: clock.sharedWx ?? clock.weather() ?? undefined, preview: clock.preview ?? undefined, fireworks: clock.fireworks, sea: sea?.goal, year: barNow?.at()?.year, landmark: barNow?.at()?.site ?? undefined, look: own.length ? Object.fromEntries(own) : undefined, layers: Object.fromEntries(LAYERS.filter((l) => l.on !== STARTS[l.id]).map((l) => [l.id, l.on])), flags };
  return { url: viewUrl(location.origin + location.pathname, v), when: at !== undefined ? `at ${fWhen(at)}` : light !== undefined ? `in the light of ${fWhen(light)}` : 'in real time' };
}
/** Put on screen what a shared link asks for; the camera is there already (main.ts). None of it is kept as the reader's own choice. */
function followLink(v: NonNullable<typeof shared>) {
  for (const l of LAYERS) l.on = v.layers?.[l.id] ?? STARTS[l.id]; world.invalidate(); radar();
  const f = new Set(v.flags); fleet.xray = f.has('underground') ? 1 : 0; labels.on = !f.has('nonames'); fleet.trails = !f.has('notrails'); app.plain = f.has('plain'); U.uPlain.value = app.plain ? 1 : 0; en.post.dof = f.has('nofocus') ? 0 : 1;
  clock.preview = v.preview ?? null; if (v.sea) (seaPanel = loadSea(v.sea)).catch((e) => { console.warn('sea level:', e); seaPanel = null; });
  if (v.year) void showYears(v.landmark, v.year);
  if (v.light !== undefined) clock.lightOf(v.light, v.wx ?? null); else clock.fire();
  // a moment played back, while the recording has it; after that its light and weather, over the city as it is now
  if (v.at !== undefined) void clock.has(v.at).then(async (kept) => {
    if (kept) { clock.sharedWx = null; clock.speed = v.speed ?? 1; clock.paused = !!v.paused; await clock.seek(v.at!); return; }
    if (v.light === undefined) clock.lightOf(v.at!, v.wx ?? null); app.say(`${fWhen(v.at!)} is no longer recorded: this is its light, over the city now`, 7000);
  });
  // in the reader's own day fireworks bring the dark with them, as the switch does; whether it is dark is known once a sky has been drawn
  if (v.fireworks && CITY.fireworks) { let done = false; en.onFrame.push(() => { if (done) return; done = true; clock.setFireworks(true, v.light !== undefined || v.at !== undefined || en.night > 0.6); }); }
  history.replaceState(null, '', location.pathname + spent(location.search) + location.hash);
}
// volumetric clouds (docs/VOLUMETRIC_CLOUDS_PLAN.md), loaded only when asked for: 'flat' (the default) draws the clouds as
// before; 'shadows' lays Cloud Lab's deck over the city, shades the city by it and draws the flat clouds from it; 'volumetric'
// also marches it live, an experiment. ?clouds= overrides the stored preference (lb.clouds). Stills: lb.clouds.still = samples.
const cloudMode = new URLSearchParams(location.search).get('clouds') ?? pref('clouds', 'flat');
if (cloudMode === 'shadows' || cloudMode === 'volumetric') void import('./engine/clouds/clouds.ts').then(async ({ VolumeClouds }) => {
  const vc = await VolumeClouds.create(en.r); vc.live = cloudMode === 'volumetric'; vc.update(en.time, true); en.post.clouds = vc; weather.cloudsOn = !vc.live; (window as any).lb.clouds = vc;
  const tick = () => { try { vc.update(en.time); } catch (e) { console.warn('cloud map off:', e); vc.shadows = false; U.uCloudMapOn.value = 0; en.onFrame.splice(en.onFrame.indexOf(tick), 1); } }; en.onFrame.push(tick);
  en.cloudDiag = () => (en.post.clouds ? ` · clouds: ${vc.live ? `live at ${vc.stats.marchW}×${vc.stats.marchH}` : vc.shadows ? 'deck shadows' : 'deck'}` : '');
}).catch((e) => { console.warn('volumetric clouds unavailable:', e); U.uCloudMapOn.value = 0; });
