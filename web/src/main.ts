import './style.css';
import { BENCH } from './engine/bench.ts'; // bench: first, to seed the random numbers before anything draws one
import * as THREE from 'three';
import { Engine, SoftwareOnly } from './engine/engine.ts';
import { EARLY } from './engine/tiles.ts';
import { flag } from './engine/flags.ts';
import { isPhone } from './engine/device.ts';
import { COMMON_FRAG, COMMON_VERT, U } from './engine/env.ts';
import { treeUniforms } from './engine/trees.ts';
import { applySky, phenology, season as citySeason } from './engine/sky.ts';
import { SPECIES } from './engine/species.ts';
import { Weather } from './engine/weather.ts';
import { Pools } from './engine/pools.ts';
import { Live } from './live/store.ts';
import { Sound } from './live/sound.ts';
import { Fleet } from './live/fleet.ts';
import { faintMat, ghostMat, vehicleDepth, vehicleMat } from './live/models.ts';
import { World } from './live/world.ts';
import { layer, layerOfEntity } from './live/layers.ts';
import { offerPeopleLayers } from './live/people-layers.ts';
import type { People } from './engine/people.ts';
import { App, VIEWS, type Poi } from './ui/app.ts';
import { Clock } from './ui/clock.ts';
import { Labels, type Place } from './ui/labels.ts';
import { toX, toZ } from '../../shared/geo.ts';
import { CITY, SOUTHERN } from '../../shared/city.ts';
import { fTime, h, hourIn } from './ui/dom.ts';

const boot = document.querySelector('.boot') as HTMLElement, ink = boot.querySelector('.ink') as SVGPathElement;
const prog = (s: string, k: number) => { boot.querySelector('p')!.textContent = s; ink.style.strokeDashoffset = String(1 - Math.min(1, k)); };
prog('Laying out the streets', 0.06);
/** Shown when the city cannot run here: the city at dusk, and a way to try anyway. */
function fallback(why: string, retry: boolean): never {
  const f = h('div', { class: 'fall' }, h('img', { src: 'media/poster.jpg', alt: `${CITY.name} at dusk` }), h('div', {}, h('h1', {}, CITY.name), h('p', {}, why), retry ? h('button', { onclick: () => { try { sessionStorage.setItem('lb.force', '1'); sessionStorage.removeItem('lb.lost'); } catch { /* ignore */ } location.reload(); } }, 'Try it anyway') : null));
  document.body.append(f); boot.remove(); (window as any).lb = { fallback: why }; throw new Error(why);
}
const sess = (k: string) => { try { return sessionStorage.getItem('lb.' + k); } catch { return null; } };
if (+(sess('lost') ?? 0) >= 2 && !sess('force')) fallback('This device ran out of graphics memory. Here is a short film of the city instead.', true);
const pref = (k: string, d: any) => { try { return JSON.parse(localStorage.getItem('lb.' + k) ?? 'null') ?? d; } catch { return d; } };
const sound = new Sound(() => pref('birdsong', true)); // from the start, so a touch while the city loads counts
const canvas = document.getElementById('city') as HTMLCanvasElement;
let en!: Engine;
try { en = new Engine(canvas, !!sess('force')); } catch (e) { fallback(e instanceof SoftwareOnly ? 'This browser is drawing without a graphics card, so the live city would crawl. Here is a short film of it.' : 'The live city needs WebGL 2, which this browser does not offer. Here is a short film of it.', e instanceof SoftwareOnly); }
en.setQuality(sess('lost') ? 'mini' : pref('quality', 'auto')); BENCH?.attach(en); /* bench */ en.post.dof = pref('dof', true) ? 1 : 0; U.uPlain.value = pref('plain', false) ? 1 : 0;
// first view, from shared/cities/<id>.json; phones stand a little further back and higher
const O = CITY.opening, OPENING = { x: toX(O.lon), z: toZ(O.lat), ...(isPhone() ? { dist: O.dist * 1.3, az: O.az - 6, tilt: O.tilt + 3 } : { dist: O.dist, az: O.az, tilt: O.tilt }) }, OPEN_FROM = { dist: OPENING.dist * 1.22, az: OPENING.az - 16, tilt: OPENING.tilt + 5 };
// shareable camera in the URL hash
const hash = BENCH ? null : /^#([-\d.]+),([-\d.]+),([\d.]+),([-\d.]+),([\d.]+)/.exec(location.hash); en.rig.snap(hash ? { x: +hash[1], z: +hash[2], dist: +hash[3], az: +hash[4], tilt: +hash[5] } : { ...OPENING, ...OPEN_FROM });
const landing = en.city.init((s) => prog(s === 'terrain' ? 'Raising the land' : s, 0.3));
/** Every program compiled at once, side by side where the browser can (KHR_parallel_shader_compile), and the first frame drawn when they are ready, or after 6 s; tiles are asked for and built meanwhile. */
const WARM = flag('warm', true, 'shader programs compiled together before the first frame, not each when first drawn');
const warmed = WARM ? Promise.race([en.city.warm(en.r, en.scene, en.rig.cam).catch(() => {}), new Promise<void>((ok) => setTimeout(ok, 6000))]) : null;
function begin() {
  if (!warmed) return en.start(); let go = false; void warmed.then(() => { go = true; }); const view = new THREE.Matrix4();
  const wait = () => { if (go) return en.start(); requestAnimationFrame(wait); const c = en.rig.cam; en.rig.update(0); en.frustum.setFromProjectionMatrix(view.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); en.city.update(c, en.frustum, en.rig.focus); }; wait();
}
if (EARLY) begin(); // draws sky and sea under the loading drawing, and asks for tiles, while the land comes in
try { await landing; } catch (e) { prog('The city files could not be loaded. Retrying shortly.', 0.06); setTimeout(() => location.reload(), 12000); throw e; }
/** What the first view does not need, kept back until it is whole (or half a minute has gone): the lines vehicles run on, then the names of places, then people. */
const HOLD = flag('hold', false, 'route shapes, place names and people fetched once the first view is whole'), whole = HOLD ? Promise.race([en.city.whole, new Promise<void>((ok) => setTimeout(ok, 30000))]) : null;
const placesUrl = 'city/places.json?v=' + en.city.version, lines = whole?.then(() => fleet.load()), places: Promise<any> | undefined = lines?.catch(() => {}).then(() => fetch(placesUrl, { priority: 'low' })).then((r) => r.json());
const pools = new Pools(en); en.onFrame.push(() => pools.update());
prog('Finding everyone', 0.5);
// people on foot and on wheels: offered, loaded and drawn only in a city whose bake wrote p tiles (engine/people.ts)
let people: People | null = null, schools: Float32Array | null = null; const withPeople = offerPeopleLayers(en.city.meta);
const live = new Live(), fleet = new Fleet(en), world = new World(en, live, fleet), weather = new Weather(en), labels = new Labels(en), clock = new Clock(live, fleet, world); world.time = () => clock.now();
document.body.insertBefore(labels.el, document.getElementById('ui')); labels.on = pref('labels', true);
// radar drape
const radar = () => { const on = layer('radar').on, r: any = live.get('radar'), m = weather.radar, u = r?.url, b = r?.bounds; m.visible = false; if (!on || !u || !b || u.includes('{')) return; const [w, s, e, n] = Array.isArray(b) ? b : [b.west, b.south, b.east, b.north]; new THREE.TextureLoader().load('api/img?u=' + encodeURIComponent(u), (t) => { (m.material as THREE.ShaderMaterial).uniforms.t.value?.dispose?.(); (m.material as THREE.ShaderMaterial).uniforms.t.value = t; const x0 = toX(w), x1 = toX(e), z0 = toZ(n), z1 = toZ(s); m.position.set((x0 + x1) / 2, 900, (z0 + z1) / 2); m.scale.set(x1 - x0, 1, z1 - z0); m.visible = layer('radar').on; }); };
// neighbourhood outline
const hoodLine = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xe9c98c, transparent: true, opacity: 0.9, depthTest: false })); hoodLine.renderOrder = 46; hoodLine.frustumCulled = false; hoodLine.visible = false; en.scene.add(hoodLine);
const drawHood = (r: [number, number][] | null) => { hoodLine.visible = !!r; if (!r) return; const P: number[] = []; for (let i = 0; i + 1 < r.length; i++) { const n = Math.max(1, Math.ceil(Math.hypot(r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1]) / 40)); for (let k = 0; k < n; k++) for (const f of [k / n, (k + 1) / n]) { const x = r[i][0] + (r[i + 1][0] - r[i][0]) * f, z = -(r[i][1] + (r[i + 1][1] - r[i][1]) * f); P.push(x, en.city.height(x, z) + 3, z); } } hoodLine.geometry.dispose(); hoodLine.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); };
const app = new App(en, live, fleet, world, clock, { radar, drawHood, plain: (v) => (U.uPlain.value = v ? 1 : 0) }); app.hoods = en.city.meta.hoods; app.labelsOn = () => labels.on; app.setLabels = (v) => { labels.on = v; try { localStorage.setItem('lb.labels', JSON.stringify(v)); } catch { /* ignore */ } };
if (withPeople) void (async () => {
  if (places) await places.catch(() => {});
  const m = en.city.meta, file = m.movement === true ? 'movement.json' : typeof m.movement === 'string' ? m.movement : null, get = (f: string | null | undefined) => (f ? fetch(`city/${f}?v=${en.city.version}`).then((r) => (r.ok ? r.json() : null)).catch(() => null) : null);
  const [{ People: P, linkWords, init, LAYER_HINT }, movement, stations] = await Promise.all([import('./engine/people.ts'), get(file), get(m.stations)]);
  init({ T: { BufferGeometry: THREE.BufferGeometry, BufferAttribute: THREE.BufferAttribute, Float32BufferAttribute: THREE.Float32BufferAttribute, InstancedBufferGeometry: THREE.InstancedBufferGeometry, InstancedBufferAttribute: THREE.InstancedBufferAttribute, ShaderMaterial: THREE.ShaderMaterial, Mesh: THREE.Mesh, Group: THREE.Group, Vector2: THREE.Vector2, Vector3: THREE.Vector3, Vector4: THREE.Vector4, Color: THREE.Color, Sphere: THREE.Sphere, DynamicDrawUsage: THREE.DynamicDrawUsage, DataTexture: THREE.DataTexture }, U, COMMON_FRAG, COMMON_VERT, a2c: treeUniforms.uA2C, hourIn, timeZone: CITY.timeZone }); people = new P({ movement, stations: Array.isArray(stations) ? stations : null }); people.now = () => clock.now(); people.wall = () => live.now(); people.schools = schools;
  en.scene.add(people.group); en.city.people = people; app.linkPanel = (key, i) => linkWords(people!, key, i, fTime(people!.at ?? clock.now())); if (LAYER_HINT) app.layerHints = { walking: LAYER_HINT, riding: LAYER_HINT };
  (window as any).lb.people = people;
})().catch((e) => console.warn('people', e));
fetch('api/sources', { priority: 'low' }).then((r) => r.json()).then((l) => app.setNames(l)).catch(() => {});
(places ?? fetch(placesUrl, { priority: 'low' }).then((r) => r.json())).then((d) => {
  const L: Place[] = [], K: Record<string, string> = { museum: 'Museum', attraction: 'Attraction', theatre: 'Theater', library: 'Library', university: 'University', college: 'College', hospital: 'Hospital', stadium: 'Stadium', park: 'Park', station: 'Station', lighthouse: 'Lighthouse', peak: 'Hill', bay: 'Water', monument: 'Monument', memorial: 'Memorial', fort: 'Fort', aerodrome: 'Airport', terminal: 'Airport terminal', place_of_worship: 'Place of worship', hotel: 'Hotel', artwork: 'Public art', townhall: 'City or town hall', courthouse: 'Courthouse' };
  app.poi = d.poi.map((p: any): Poi => ({ n: p.n, k: K[p.k.split('=')[1]] ?? p.k.split('=')[1].replace(/_/g, ' ').replace(/^./, (c: string) => c.toUpperCase()), x: p.x, z: -p.y, w: p.w })); for (const p of d.places) app.poi.push({ n: p.n, k: p.k[0].toUpperCase() + p.k.slice(1), x: p.x, z: -p.y, w: p.k === 'city' || p.k === 'town' ? 2 : 1 }); app.streets = d.streets.map((s: any) => [s[0], s[1], -s[2]]);
  for (const q of en.city.meta.hoods) L.push({ n: q.n, x: q.x, z: -q.y, rank: 20 - Math.min(9, q.a / 1.2e6), cls: 'hood', lo: 0.9, hi: 13, pad: 20 });
  const names = new Set(en.city.meta.hoods.map((q) => q.n)); for (const p of d.places) { if (p.n === CITY.place) L.push({ n: CITY.place, x: p.x, z: -p.y, rank: 0, cls: 'city', lo: 13, hi: 400 }); else if (p.k === 'city' || p.k === 'town') L.push({ n: p.n, x: p.x, z: -p.y, rank: p.k === 'city' ? 4 : 8, cls: p.k === 'city' ? 'city' : 'town', lo: 3, hi: p.k === 'city' ? 90 : 46 }); else if (p.k === 'island' || p.k === 'islet') L.push({ n: p.n, x: p.x, z: -p.y, rank: 26, cls: 'isl', lo: 0.6, hi: 11 }); else if (!names.has(p.n) && (p.k !== 'square' || !CITY.squares || CITY.squares.some((q) => p.n.startsWith(q))) && ['suburb', 'neighbourhood', 'village', 'quarter', 'square'].includes(p.k)) L.push({ n: p.n, x: p.x, z: -p.y, rank: p.k === 'suburb' ? 24 : 34, cls: 'sub', lo: 0.6, hi: p.k === 'suburb' ? 9 : 4.2 }); }
  for (const p of pools.sites) { L.push({ n: p.name, x: p.x, z: p.z, rank: 39, cls: 'mark', lo: 0, hi: 2.4 }); if (!app.poi.some((q) => q.n === p.name)) app.poi.push({ n: p.name, k: p.ocean ? 'Ocean pool' : 'Pool', x: p.x, z: p.z, w: 1 }); }
  for (const w of CITY.waters) L.push({ n: w.name, x: toX(w.lon), z: toZ(w.lat), rank: 12, cls: 'water', lo: 0.8, hi: w.hi });
  const top = d.poi.filter((p: any) => p.w && /museum|attraction|stadium|university|library|monument|lighthouse|theatre|park|fort|ship|castle|terminal|zoo|aquarium|college/.test(p.k)).sort((a: any, b: any) => b.a - a.a); const seen = new Set<string>(); let i = 0; for (const p of top) { if (seen.has(p.n) || p.n.length > 34) continue; seen.add(p.n); L.push({ n: p.n, x: p.x, z: -p.y, rank: 40 + i++ * 0.01, cls: 'mark', lo: 0, hi: p.a > 60000 ? 4 : p.a > 6000 ? 2.2 : 1.1, pad: 14 }); if (i > 1400) break; }
  for (const s of d.streets) if (s[0].length < 26) L.push({ n: s[0], x: s[1], z: -s[2], rank: 70, cls: 'st', lo: 0, hi: 0.75 }); labels.set(L);
  if (en.city.meta.tiles.p?.length) { const S = d.poi.filter((p: any) => p.k === 'amenity=school'); schools = new Float32Array(S.flatMap((p: any) => [p.x, -p.y])); if (people) people.schools = schools; }
}).catch(() => {});
live.onEntity.push((e) => { if (clock.isLive) fleet.set(e); }); live.onDrop.push((id) => { if (clock.isLive) fleet.drop(id); }); live.onEnv.push((k) => { if (k === 'radar') radar(); });
fleet.show = (t) => { const l = layerOfEntity(t.e); return !l || l.on || t.e.id === fleet.selected; };
const shapes = (lines ?? fleet.load()).catch(() => {}); if (BENCH) { BENCH.begin(live, fleet, shapes); void import('./ui/bench.ts').then((m) => m.showBench(BENCH!)); } /* bench: a simulated fleet, not the feeds */ else live.start(); if (new URLSearchParams(location.search).get('perf') === '?') void import('./ui/bench.ts').then((m) => m.showSwitches()); /* bench: the list of switches */

// -------------------------------------------------------------- the world follows the data
const S = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }; const cur = { snow: 0, wet: 0, cloud: 0.3, precip: 0, snowf: 0, vis: 16000 };
const PREV: Record<string, any> = { snow: { wx: 'snow', snowMmH: 3, precipMmH: 2, cloud: 0.72, visibilityM: 11000, snowDepthM: 0.15, tempC: -3, windMps: 5 }, rain: { wx: 'rain', precipMmH: 5, rainMmH: 5, cloud: 1, visibilityM: 8000, tempC: 11, windMps: 7 }, fog: { wx: 'fog', visibilityM: 700, cloud: 1, tempC: 8, windMps: 1 }, spring: { cloud: 0.25 }, summer: { cloud: 0.2 }, autumn: { cloud: 0.2 } };
// a season preview, in a city with a season of its own, is the middle of that season's middle month in its own hemisphere
const MID: Record<string, number> = { spring: 3, summer: 6, autumn: 9, winter: 0, snow: 0 }, previewDate = (p: string, t: number) => Date.UTC(new Date(t).getUTCFullYear(), (MID[p] + (SOUTHERN ? 6 : 0)) % 12, 15);
let typical = 0.5; const TRAFFIC = [0.10, 0.06, 0.05, 0.05, 0.08, 0.2, 0.46, 0.78, 0.84, 0.66, 0.58, 0.6, 0.64, 0.64, 0.7, 0.8, 0.9, 0.92, 0.76, 0.58, 0.46, 0.38, 0.28, 0.18];
let skyT = 0; function sky(dt: number) {
  const w: any = { ...(clock.weather() ?? {}), ...(clock.preview ? PREV[clock.preview] : {}) }, f: any = clock.env('forecast'), t = clock.lightTime(), k = 1 - Math.exp(-dt * 1.2); const sd = clock.seasonAt ?? (SPECIES.own && clock.preview && clock.preview in MID ? previewDate(clock.preview, t) : t), ph = SPECIES.own ? citySeason(sd) : phenology(sd); SPECIES.update(sd); const recent = (f?.historyDays ?? []).slice(-5).reduce((s: number, d: any) => s + (d.snowMm ?? d.snow ?? 0), 0); const depth = w.snowDepthM ?? 0, snowing = (w.snowMmH ?? 0) > 0 || w.wx === 'snow'; let snow = clock.preview && clock.preview !== 'snow' ? 0 : Math.max(S(0.0, 0.07, depth), snowing && (w.tempC ?? 5) < 1 ? 0.35 : 0, depth > 0 ? Math.min(0.5, recent / 80) : 0); const pr = w.precipMmH ?? 0, wet = snowing ? 0.25 : Math.min(1, pr > 0 ? 0.55 + pr * 0.15 : w.wx === 'rain' || w.wx === 'thunder' ? 0.5 : 0);
  cur.snow += (snow - cur.snow) * k; cur.wet += (wet - cur.wet) * (wet > cur.wet ? k : k * 0.15); cur.cloud += ((w.cloud ?? 0.3) - cur.cloud) * k; cur.vis += ((w.visibilityM ?? 16000) - cur.vis) * k; const season = SPECIES.own ? ph : clock.preview === 'spring' ? { leaf: 0.7, autumn: 0, spring: 1, grass: 0.9 } : clock.preview === 'summer' ? { leaf: 1, autumn: 0, spring: 0, grass: 1 } : clock.preview === 'autumn' ? { leaf: 0.95, autumn: 1, spring: 0, grass: 0.8 } : clock.preview === 'snow' ? { leaf: 0, autumn: 1, spring: 0, grass: 0.2 } : ph;
  const s = applySky(t, { ...w, cloud: cur.cloud, visibilityM: cur.vis }, { ...season, snow: cur.snow, wet: cur.wet }); en.night = s.night; sun = s.alt; en.soft = 1 - S(-1, 9, s.alt); en.exposure = 1.16 + 0.55 * (1 - S(2, 30, s.alt)) + 0.2 * S(0, -10, s.alt) + 0.3 * S(-6, 1, s.alt) * (1 - S(6, 18, s.alt)); U.uHour.value = hourIn(t); weather.rain = snowing ? 0 : Math.min(1, pr > 0 ? 0.25 + pr * 0.11 : w.wx === 'rain' || w.wx === 'thunder' ? 0.22 : 0); weather.snow = snowing ? Math.min(1, 0.25 + (w.snowMmH ?? 0.5) * 0.2) : 0; const lt: any = clock.env('lightning'); weather.lightning = clock.preview ? 0 : w.wx === 'thunder' || lt?.active ? 1 : 0; const tide: any = clock.env('tide'); U.uTide.value += ((tide?.levelMsl ?? 0) - U.uTide.value) * k; const sea: any = clock.env('sea'); if (sea?.waveM != null && !clock.preview) U.uWave.value = Math.min(1, U.uWave.value * 0.5 + sea.waveM * 0.2);
  // representative traffic volume: typical curve by hour, pulled toward observed road speeds when a feed provides them
  const hr = hourIn(clock.now()), i = Math.floor(hr), base = TRAFFIC[i % 24] + (TRAFFIC[(i + 1) % 24] - TRAFFIC[i % 24]) * (hr - i), dow = new Date(clock.now()).getDay(); typical += (base * (dow === 0 || dow === 6 ? 0.78 : 1) - typical) * k; let obs = 0, n = 0; for (const e of live.entities.values()) if (e.kind === 'roadsegment' && typeof e.props.ratio === 'number') { obs += e.props.ratio as number; n++; } U.uTraffic.value = n > 5 ? typical * 0.5 + (1.15 - obs / n) * 0.6 : typical; U.uTrafficOn.value = layer('traffic').on ? 1 : 0; if (people) { people.on.walk = !!layer('walking')?.on; people.on.ride = !!layer('riding')?.on; people.on.flow = !!layer('active-flow')?.on; people.reading = clock.env('movement') ?? null; } U.uXray.value += (fleet.xray - U.uXray.value) * (1 - Math.exp(-dt * 4)); weather.update(dt, w);
}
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
en.onFrame.push((dt, now) => { clock.tick(dt); sky(dt); sing(); fleet.update(now, dt, live.skew); world.update(dt); labels.update(); app.tick(now); if ((en.city.loadedOnce || (now > 6500 && en.city.stats().tiles >= 45)) && !boot.classList.contains('out')) { boot.classList.add('out'); setTimeout(() => boot.remove(), 1400); if (!hash) en.rig.flyTo(OPENING, 7); setTimeout(() => app.welcome(), hash ? 2500 : 5200); } else if (!boot.classList.contains('out')) prog(live.connected ? 'Building the city' : 'Finding everyone', 0.5 + 0.5 * Math.min(1, en.city.stats().tiles / 70)); if (now - skyT > 1500 && !BENCH) { skyT = now; const p = en.rig.goal, n = `#${p.x.toFixed(0)},${p.z.toFixed(0)},${p.dist.toFixed(0)},${(((p.az % 360) + 360) % 360).toFixed(0)},${p.tilt.toFixed(0)}`; if (n !== location.hash && !app.ambient && boot.classList.contains('out')) history.replaceState(null, '', n); } });
setTimeout(() => { if (!boot.classList.contains('out')) { boot.classList.add('out'); setTimeout(() => boot.remove(), 1400); } }, 15000);

// -------------------------------------------------------------- pointing at things
const at = (e: PointerEvent | MouseEvent) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] as const; }; let hov = 0;
canvas.addEventListener('pointermove', (e) => { if (e.buttons || performance.now() - hov < 40) return; hov = performance.now(); const [x, y] = at(e), m = world.pick(x, y), t = m ? null : fleet.pick(x, y, en.rig.cam, canvas.clientWidth, canvas.clientHeight); world.hover = m?.id ?? null; fleet.hover = t?.e.id ?? null; canvas.classList.toggle('hit', !!(m || t)); canvas.title = m ? (m.ev?.title ?? m.e?.label ?? '') : t ? t.e.label : ''; });
canvas.addEventListener('click', (e) => { if (en.rig.wasDrag) return; const [x, y] = at(e), m = world.pick(x, y); if (m) { app.select({ t: m.ev ? 'event' : 'entity', id: m.id }); return; } const t = fleet.pick(x, y, en.rig.cam, canvas.clientWidth, canvas.clientHeight); if (t) { app.select({ t: 'entity', id: t.e.id }); return; } const ray = en.rig.ray(e.clientX, e.clientY), b = en.mpp < 5 ? en.city.pick(ray) : null, tr = en.mpp < 3 ? en.city.pickTree(ray, b ? b.point.distanceTo(ray.origin) : Infinity) : null;
  // a link of people on foot or riding, if nearer than the building or tree: a click finds the link, never a person
  const lk = people && en.mpp < 3 ? people.pick(ray, en.mpp, Math.min(b ? b.point.distanceTo(ray.origin) : Infinity, tr ? tr.dist : Infinity)) : null;
  if (lk) app.select({ t: 'link', key: lk.key, i: lk.i, x: lk.point.x, z: lk.point.z }); else if (tr) app.select({ t: 'tree', x: tr.x, z: tr.z, h: tr.h, taxon: tr.taxon, q: tr.q, crown: tr.crown }); else if (b) app.select({ t: 'building', id: b.id, name: b.name, x: b.x, z: b.z, top: b.top, base: b.base, box: b.box, attr: en.probe(e.clientX, e.clientY, en.city.buildingProbe(b.box)) }); else app.select(null); });
canvas.addEventListener('dblclick', (e) => { const p = en.city.ground(en.rig.ray(e.clientX, e.clientY)); const [x, y] = at(e), t = fleet.pick(x, y, en.rig.cam, canvas.clientWidth, canvas.clientHeight); if (t) { app.select({ t: 'entity', id: t.e.id }); app.follow(); } else if (p) en.rig.flyTo({ x: p.x, z: p.z, dist: Math.max(400, en.rig.goal.dist * 0.5) }); });
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); try { sessionStorage.setItem('lb.lost', String(+(sess('lost') ?? 0) + 1)); sessionStorage.removeItem('lb.force'); } catch { /* ignore */ } setTimeout(() => location.reload(), 1200); });
if (warmed) { /* and those of what has been made since: vehicles, marks, weather */ const some = new THREE.Group(), g = new THREE.BufferGeometry(); for (const m of [vehicleMat, ghostMat, faintMat, vehicleDepth]) some.add(new THREE.InstancedMesh(g, m, 1)); void en.r.compileAsync(some, en.rig.cam, en.scene).catch(() => {}); void en.r.compileAsync(en.scene, en.rig.cam).catch(() => {}); }
if (!EARLY) begin(); (window as any).lb = { e: en, U, live, fleet, world, app, clock, labels, weather, bench: BENCH };
// volumetric clouds (docs/VOLUMETRIC_CLOUDS_PLAN.md), loaded only when asked for: 'flat' (the default) draws the clouds as
// before; 'shadows' lays Cloud Lab's deck over the city, shades the city by it and draws the flat clouds from it; 'volumetric'
// also marches it live, an experiment. ?clouds= overrides the stored preference (lb.clouds). Stills: lb.clouds.still = samples.
const cloudMode = new URLSearchParams(location.search).get('clouds') ?? pref('clouds', 'flat');
if (cloudMode === 'shadows' || cloudMode === 'volumetric') void import('./engine/clouds/clouds.ts').then(async ({ VolumeClouds }) => {
  const vc = await VolumeClouds.create(en.r); vc.live = cloudMode === 'volumetric'; vc.update(en.time, true); en.post.clouds = vc; weather.cloudsOn = !vc.live; (window as any).lb.clouds = vc;
  const tick = () => { try { vc.update(en.time); } catch (e) { console.warn('cloud map off:', e); vc.shadows = false; U.uCloudMapOn.value = 0; en.onFrame.splice(en.onFrame.indexOf(tick), 1); } }; en.onFrame.push(tick);
  en.cloudDiag = () => (en.post.clouds ? ` · clouds: ${vc.live ? `live at ${vc.stats.marchW}×${vc.stats.marchH}` : vc.shadows ? 'deck shadows' : 'deck'}` : '');
}).catch((e) => { console.warn('volumetric clouds unavailable:', e); U.uCloudMapOn.value = 0; });
