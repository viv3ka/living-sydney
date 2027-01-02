/** The sea level panel, opened from the bar or with ?sea: how far up it stands and how the water looks, changed over the living city. What is
 *  made is kept in this browser as a draft; Save writes it into the project (engine/flood-look.json) through the dev server
 *  (vite.config.ts), and Copy gives it as text anywhere else. */
import './car-fit.css';
import { h } from './dom.ts';
import { MOST_RISE, RANGES, parseFlood, type FloodLook, type Num } from '../engine/flood-look.ts';
import { SAVED, type Flood } from '../engine/flood.ts';
import type { Engine } from '../engine/engine.ts';
import type { Clock } from './clock.ts';
import { CITY } from '../../../shared/city.ts';
import { toX, toZ } from '../../../shared/geo.ts';

const DRAFT = 'lb.floodlook', clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), r2 = (v: number) => Math.round(v * 100) / 100;
/** Waters to start from. */
const PRESETS: Record<string, Partial<FloodLook>> = {
  Harbour: { shallow: '#2f8397', deep: '#0d3b4c', clear: 45, solid: 0.94, film: 0.55, tint: 0.6, deepAt: 40, under: 1, caustics: 0.5, bend: 0.6, mirror: 0.8, waves: 1, glint: 1, edge: 0.35, foam: 0.2, lines: 0 },
  Lagoon: { shallow: '#7fd0c4', deep: '#1a7f92', clear: 110, solid: 0.85, film: 0.3, tint: 0.45, deepAt: 60, under: 1.15, caustics: 1, bend: 0.8, mirror: 0.55, waves: 0.7, glint: 0.8, edge: 0.5, foam: 0.1, lines: 0 },
  Silt: { shallow: '#a08e63', deep: '#4a4430', clear: 14, solid: 1, film: 0.45, tint: 0.1, deepAt: 15, under: 0.9, caustics: 0, bend: 0.4, mirror: 0.8, waves: 0.8, glint: 0.7, edge: 0.15, foam: 0.35, lines: 0 },
  Glass: { shallow: '#a9cfe0', deep: '#3f7fa6', clear: 160, solid: 0.6, film: 0.3, tint: 0.2, deepAt: 65, under: 1, caustics: 0, bend: 0, mirror: 0.2, waves: 0.2, glint: 0.1, edge: 0.8, foam: 0, lines: 0 },
  Chart: { shallow: '#a8d5de', deep: '#12466b', clear: 60, solid: 0.8, film: 0.35, tint: 0.2, deepAt: 65, under: 0.9, caustics: 0, bend: 0, mirror: 0.1, waves: 0.1, glint: 0, edge: 0.9, foam: 0, lines: 0.8 },
  Solid: { shallow: '#4f8f94', deep: '#0b3347', clear: 2, solid: 1, film: 0.9, tint: 0.5, deepAt: 40, under: 1, caustics: 0, bend: 0, mirror: 1, waves: 1, glint: 1, edge: 0.2, foam: 0.3, lines: 0 },
};
const MARKS: [number, string][] = [[0, 'The sea as it is today'], [2, CITY.id === 'sydney' ? 'The top of the likely range on the central NSW coast by 2150, high emissions' : ''/* no figure found yet for the other cities' coasts */], [3, '1.5°C of warming, after 2,000 years'], [6, '2°C, after 2,000 years'], [7, 'All of Greenland’s ice'], [20, '5°C, after 2,000 years'], [65, 'All the ice of Antarctica and Greenland']];
type View = [name: string, lat: number, lon: number, dist: number, az: number, tilt: number];
const VIEWS: Record<string, View[]> = {
  sydney: [['Opera House', -33.8572, 151.2140, 1500, 200, 24], ['Bridge', -33.8523, 151.2108, 2200, 250, 18], ['City', -33.8680, 151.2085, 3600, 190, 32], ['Airport', -33.9400, 151.1750, 9000, 350, 40], ['Parramatta', -33.8160, 151.0040, 4500, 90, 32], ['Sydney', -33.8500, 151.1000, 62000, 0, 52]],
  melbourne: [['City', -37.8175, 144.9650, 3600, 10, 30], ['Docklands', -37.8165, 144.9430, 3200, 60, 28], ['St Kilda', -37.8640, 144.9750, 4500, 0, 32], ['The bay', -37.8600, 144.9500, 45000, 0, 50]],
};
/** Makes the panel, for the page to put in place. `up` is told the rise whenever it is set, `close` asks for the panel to be put away. */
export function openFloodFit(en: Engine, flood: Flood, clock: Clock, page: { up: (rise: number) => void; close: () => void; /** the water of a shared link, in place of this browser's draft */ look?: Partial<FloodLook> }): HTMLElement {
  let base: FloodLook = { ...SAVED }, cur: FloodLook = { ...SAVED }, before = ''; const undo: string[] = [], redo: string[] = [], sync: (() => void)[] = [];
  try { const d = page.look ? null : localStorage.getItem(DRAFT); if (page.look) cur = parseFlood({ ...SAVED, ...page.look }); else if (d) cur = parseFlood(JSON.parse(d)); } catch { /* a draft from another version */ }
  const say = h('p', { role: 'status' }), tell = (t: string, bad = false) => { say.textContent = t; say.className = bad ? 'bad' : ''; };
  const all = () => { for (const f of sync) f(); }, show = () => { flood.apply({ ...cur }); all(); };
  /** `mark` before a change, `done` once it is over: a slide is one step to undo */
  const mark = () => { before ||= JSON.stringify(cur); };
  const done = () => { const now = JSON.stringify(cur); if (before && before !== now) { undo.push(before); redo.length = 0; } before = ''; try { localStorage.setItem(DRAFT, now); } catch { /* ignore */ } all(); tell(now === JSON.stringify(base) ? '' : 'Not saved to the project yet.'); };
  const change = (f: () => void) => { mark(); f(); show(); done(); };
  const step = (from: string[], to: string[]) => { const v = from.pop(); if (!v) return; to.push(JSON.stringify(cur)); cur = JSON.parse(v); show(); done(); };
  const slide = (label: string, lo: number, hi: number, get: () => number, set: (v: number) => void, end: () => void, title = '') => {
    const by = hi - lo > 50 ? 0.5 : hi - lo > 10 ? 0.1 : 0.01, a = h('input', { type: 'range', min: lo, max: hi, step: by, 'aria-label': label }), n = h('input', { type: 'number', min: lo, max: hi, step: by, 'aria-label': label });
    a.oninput = () => set(+a.value); a.onchange = end; n.onchange = () => { if (n.value !== '' && Number.isFinite(+n.value)) { set(clamp(+n.value, lo, hi)); end(); } else all(); };
    sync.push(() => { a.value = String(get()); if (document.activeElement !== n) n.value = String(r2(get())); }); n.onblur = all; return h('label', { class: 's', title }, label, a, n);
  };
  const num = (k: Num, label: string, title = '') => slide(label, RANGES[k][0], RANGES[k][1], () => cur[k], (v) => { mark(); cur[k] = v; show(); }, done, title);
  const color = (label: string, k: 'shallow' | 'deep') => { const i = h('input', { type: 'color', 'aria-label': label + ' colour' }); i.oninput = () => { mark(); cur[k] = i.value; show(); }; i.onchange = done; sync.push(() => { i.value = cur[k]; }); return h('label', { class: 'c' }, i, label); };
  const btn = (label: string, f: () => void, cls = '', title = '') => h('button', { type: 'button', class: cls, title, onclick: f }, label);
  const toggle = (label: string, on: () => boolean, f: () => void, title = '') => { const b = btn(label, f, '', title); sync.push(() => b.setAttribute('aria-pressed', String(on()))); return b; };

  // ---- the level: kept in the page's address, so that a link carries it
  const address = () => { const u = new URL(location.href); if (flood.goal > 0) u.searchParams.set('sea', String(r2(flood.goal))); else u.searchParams.delete('sea'); history.replaceState(null, '', u); };
  const level = (v: number) => { flood.goal = v; page.up(v); all(); }, means = h('p', { class: 'hint' }); sync.push(() => { const m = MARKS.find(([v]) => Math.abs(v - flood.goal) < 0.01); means.textContent = m ? (m[1] ? m[1] + '.' : '') : flood.goal < 1.2 ? 'Too low to show: the map keeps all its land at least 1.15 m up.' : ''; });
  const light = (label: string, v: number | null) => toggle(label, () => clock.lightOffset === v, () => clock.setLight(v)); clock.onChange.push(() => all());
  const views = (VIEWS[CITY.id] ?? []).map(([n, lat, lon, dist, az, tilt]) => btn(n, () => en.rig.flyTo({ x: toX(lon), z: toZ(lat), dist, az, tilt }, 2)));

  // ---- keeping it
  const save = async () => { tell('Saving…'); try { const r = await fetch('__flood-look', { method: 'POST', signal: AbortSignal.timeout(8000), headers: { 'content-type': 'application/json' }, body: JSON.stringify(cur) }), t = await r.text(); if (!r.ok) throw new Error(t); base = { ...cur }; try { localStorage.removeItem(DRAFT); } catch { /* ignore */ } tell('Saved to web/src/engine/flood-look.json.'); } catch (e) { tell('Not saved: ' + (e as Error).message, true); } };
  const text = async () => { try { await navigator.clipboard.writeText(JSON.stringify(cur, null, 2)); tell('Copied as JSON.'); } catch { tell('The browser would not let me copy.', true); } };
  const held = (label: string, title: string, down: () => void, up: () => void) => { const b = btn(label, () => {}, '', title); b.onpointerdown = down; b.onpointerup = b.onpointerleave = b.onpointercancel = b.onblur = b.onkeyup = up; b.onkeydown = (e) => { if (e.key === ' ' || e.key === 'Enter') down(); }; return b; };
  const title = h('button', { type: 'button', 'aria-expanded': 'true', onclick: () => { const shut = panel.classList.toggle('shut'); title.textContent = shut ? 'Open' : 'Fold away'; title.setAttribute('aria-expanded', String(!shut)); } }, 'Fold away');
  const undoB = btn('Undo', () => step(undo, redo)), redoB = btn('Redo', () => step(redo, undo)); sync.push(() => { undoB.disabled = !undo.length; redoB.disabled = !redo.length; });
  const panel = h('section', { class: 'carfit seafit', 'aria-label': 'Sea level' },
    h('header', {}, h('h2', {}, 'Sea level'), title),
    h('h3', {}, 'Rise'), slide('Metres', 0, MOST_RISE, () => flood.goal, level, address, 'Metres above today’s sea'), h('div', { class: 'btns' }, ...MARKS.map(([v, why]) => toggle(v ? v + ' m' : 'Today', () => Math.abs(flood.goal - v) < 0.01, () => { level(v); address(); }, why))), means,
    h('h3', {}, 'View'), views.length ? h('div', { class: 'btns', style: 'margin-bottom:6px' }, ...views) : null, h('div', { class: 'btns' }, light('Now', null), light('Midday', 12), light('Dusk', 20), light('Night', 22), held('Hold for today’s sea', 'Shows the city as it is while pressed', () => { flood.off = true; }, () => { flood.off = false; })),
    h('h3', {}, 'Start from'), h('div', { class: 'btns' }, ...Object.entries(PRESETS).map(([n, p]) => toggle(n, () => Object.entries(p).every(([a, v]) => (cur as any)[a] === v), () => change(() => Object.assign(cur, p))))),
    h('h3', {}, 'See-through'), num('clear', 'Clear to (m)', 'Metres of water that leave a twentieth of the light'), num('solid', 'Most it hides', 'Below 1, even the deepest streets still show a little'), num('film', 'Least it hides', 'Even in the shallows, so that a flooded street can be told from a dry one'), num('tint', 'Takes the red', 'How much sooner reds go than blues'), num('under', 'City below', 'How bright the drowned city is'), num('lights', 'Lights below', 'How much of the drowned city’s lights show by night'), num('caustics', 'Rippled sunlight', 'On what lies in the shallows, by day'), num('bend', 'Bending', 'How much the waves bend the sight of what is below'),
    h('h3', {}, 'Colour'), h('div', { class: 'cols' }, color('Shallow', 'shallow'), color('Deep', 'deep')), num('deepAt', 'Deep from (m)', 'The depth at which the water is all its deep colour'),
    h('h3', {}, 'Surface'), num('mirror', 'Reflection'), num('waves', 'Waves'), num('waveSize', 'Wave length'), num('glint', 'Sun and moon'),
    h('h3', {}, 'Water’s edge'), num('edge', 'Line', 'A pale line where the water meets land and walls'), num('edgeWidth', 'Line width (m)'), num('foam', 'Foam'),
    h('h3', {}, 'Lines of depth'), num('lines', 'Strength'), num('step', 'Every (m)'),
    h('footer', {}, h('div', { class: 'btns' }, import.meta.env.DEV ? btn('Save', save, 'pri') : null, btn('Copy', text), undoB, redoB, btn('Reset', () => change(() => { cur = { ...base }; })), held('Hold to compare', 'Shows the saved water while pressed', () => flood.apply({ ...base }), () => flood.apply({ ...cur }))), say));
  // the city's own keys move the camera
  panel.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Escape') page.close(); });
  addEventListener('keydown', (e) => { if (!panel.hidden && (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); if (e.shiftKey) step(redo, undo); else step(undo, redo); } }, true);
  page.up(flood.goal); address(); show(); if (!page.look && JSON.stringify(cur) !== JSON.stringify(base)) tell('Your unsaved draft from last time.'); return panel;
}
