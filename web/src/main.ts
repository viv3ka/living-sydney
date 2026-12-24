/** The page's entry: the engine started, the first files asked for. Everything else is in city.ts. */
import './style.css';
import { BENCH } from './engine/bench.ts'; // bench: first, to seed the random numbers before anything draws one
import * as THREE from 'three';
import { Engine, SoftwareOnly } from './engine/engine.ts';
import { EARLY } from './engine/tiles.ts';
import { flag } from './engine/flags.ts';
import { isPhone } from './engine/device.ts';
import { Sound } from './live/sound.ts';
import { toX, toZ } from '../../shared/geo.ts';
import { U } from './engine/env.ts';
import { CITY } from '../../shared/city.ts';
import { h } from './ui/dom.ts';

export const boot = document.querySelector('.boot') as HTMLElement, ink = boot.querySelector('.ink') as SVGPathElement;
export const prog = (s: string, k: number) => { boot.querySelector('p')!.textContent = s; ink.style.strokeDashoffset = String(1 - Math.min(1, k)); };
prog('Laying out the streets', 0.06);
/** The entry holds what the first frame needs: the engine, and the asking for files. The vehicles, the marks, the weather and the whole of the interface are in city.ts, fetched at the same time and
 *  run once this has run; off, nothing starts until those are in too, as when they were one file. */
const SPLIT = flag('split', false, 'the engine started before the interface and the live things have loaded'), others = () => import('./parts.ts');
if (SPLIT) void others(); else await others();
/** Shown when the city cannot run here: the city at dusk, and a way to try anyway. */
function fallback(why: string, retry: boolean): never {
  const f = h('div', { class: 'fall' }, h('img', { src: 'media/poster.jpg', alt: `${CITY.name} at dusk` }), h('div', {}, h('h1', {}, CITY.name), h('p', {}, why), retry ? h('button', { onclick: () => { try { sessionStorage.setItem('lb.force', '1'); sessionStorage.removeItem('lb.lost'); } catch { /* ignore */ } location.reload(); } }, 'Try it anyway') : null));
  document.body.append(f); boot.remove(); (window as any).lb = { fallback: why }; throw new Error(why);
}
export const sess = (k: string) => { try { return sessionStorage.getItem('lb.' + k); } catch { return null; } };
if (+(sess('lost') ?? 0) >= 2 && !sess('force')) fallback('This device ran out of graphics memory. Here is a short film of the city instead.', true);
export const pref = (k: string, d: any) => { try { return JSON.parse(localStorage.getItem('lb.' + k) ?? 'null') ?? d; } catch { return d; } };
export const sound = new Sound(() => pref('birdsong', true)); // from the start, so a touch while the city loads counts
export const canvas = document.getElementById('city') as HTMLCanvasElement;
export let en!: Engine;
try { en = new Engine(canvas, !!sess('force')); } catch (e) { fallback(e instanceof SoftwareOnly ? 'This browser is drawing without a graphics card, so the live city would crawl. Here is a short film of it.' : 'The live city needs WebGL 2, which this browser does not offer. Here is a short film of it.', e instanceof SoftwareOnly); }
en.setQuality(sess('lost') ? 'mini' : pref('quality', 'auto')); BENCH?.attach(en); /* bench */ en.post.dof = pref('dof', true) ? 1 : 0; U.uPlain.value = pref('plain', false) ? 1 : 0;
// first view, from shared/cities/<id>.json; phones stand a little further back and higher
const O = CITY.opening;
export const OPENING = { x: toX(O.lon), z: toZ(O.lat), ...(isPhone() ? { dist: O.dist * 1.3, az: O.az - 6, tilt: O.tilt + 3 } : { dist: O.dist, az: O.az, tilt: O.tilt }) }, OPEN_FROM = { dist: OPENING.dist * 1.22, az: OPENING.az - 16, tilt: OPENING.tilt + 5 };
// shareable camera in the URL hash
export const hash = BENCH ? null : /^#([-\d.]+),([-\d.]+),([\d.]+),([-\d.]+),([\d.]+)/.exec(location.hash); en.rig.snap(hash ? { x: +hash[1], z: +hash[2], dist: +hash[3], az: +hash[4], tilt: +hash[5] } : { ...OPENING, ...OPEN_FROM });
export const landing = en.city.init((s) => prog(s === 'terrain' ? 'Raising the land' : s, 0.3));
/** Every program compiled at once, side by side where the browser can (KHR_parallel_shader_compile), and the first frame drawn when they are ready, or after 6 s; tiles are asked for and built meanwhile. */
const WARM = flag('warm', true, 'shader programs compiled together before the first frame, not each when first drawn');
export const warmed = WARM ? Promise.race([en.city.warm(en.r, en.scene, en.rig.cam).catch(() => {}), new Promise<void>((ok) => setTimeout(ok, 6000))]) : null;
export function begin() {
  if (!warmed) return en.start(); let go = false; void warmed.then(() => { go = true; }); const view = new THREE.Matrix4();
  const wait = () => { if (go) return en.start(); requestAnimationFrame(wait); const c = en.rig.cam; en.rig.update(0); en.frustum.setFromProjectionMatrix(view.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); en.city.update(c, en.frustum, en.rig.focus); }; wait();
}
if (EARLY) begin(); // draws sky and sea under the loading drawing, and asks for tiles, while the land comes in
void import('./city.ts').catch((e) => { console.error('city', e); if (!(window as any).lb) { prog('The city files could not be loaded. Retrying shortly.', 0.06); setTimeout(() => location.reload(), 12000); } });
