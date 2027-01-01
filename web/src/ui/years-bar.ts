/** The years along the foot of the map: the whole city's, opened from the bar at the top, or one landmark's own, opened from its
 *  details. The year shown follows the slider with a moment's ease, so that a building is seen to rise (engine/era.ts). */
import './years-bar.css';
import { h } from './dom.ts';
import type { Years } from '../engine/years.ts';

const PLAY = 'M8 5l11 7-11 7z', STOP = 'M8 5v14M16 5v14';
const icon = (d: string) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('width', '16'); s.setAttribute('height', '16'); s.setAttribute('aria-hidden', 'true'); p.setAttribute('d', d); s.append(p); return s; };

export interface YearsBar { el: HTMLElement; city(at?: number): void; site(k: number, at?: number): void; close(): void; /** the year asked for, and of which landmark */ at(): { year: number; site: string | null } | null }
/** `shut` is told when the bar goes, by its own button or another's asking; `moved` whenever the year shown changes by a whole one. */
export function yearsBar(years: Years, onFrame: ((dt: number, t: number) => void)[], page: { shut: () => void; moved: () => void }): YearsBar {
  const now = new Date().getFullYear(), still = matchMedia('(prefers-reduced-motion: reduce)');
  let site: number | null = null, goal = now, shown = now, playing = false, hold = 0, open = false, whole = 0;
  const title = h('h2', {}), big = h('output', { class: 'yr' }), text = h('p', { class: 'say', 'aria-live': 'polite' }), src = h('p', { class: 'src' }), marks = h('div', { class: 'marks' });
  const range = h('input', { type: 'range', step: 1 }) as HTMLInputElement, play = h('button', { type: 'button', class: 'pl' });
  const el = h('section', { class: 'yearsbar', hidden: true, 'aria-label': 'Years' }, h('header', {}, title, h('button', { type: 'button', class: 'done', onclick: () => close() }, 'Back to today')), h('div', { class: 'line' }, play, big, h('div', { class: 'track' }, range, marks)), text, src);
  const S = () => (site === null ? null : years.index.sites[site]), first = () => S()?.from ?? years.index.from;
  const stage = () => { const s = S(); if (!s) return null; let at = null as Years['index']['sites'][number]['stages'][number] | null; for (const g of s.stages) if (g[0] <= goal) at = g; return at; };
  const playState = (on: boolean) => { playing = on; hold = 0; play.replaceChildren(icon(on ? STOP : PLAY)); play.setAttribute('aria-label', on ? 'Pause' : 'Play the years'); play.title = on ? 'Pause' : 'Play the years'; };
  const say = () => {
    const s = S(), g = stage(); range.value = String(goal); big.textContent = String(goal); range.setAttribute('aria-valuetext', g ? `${goal}: ${g[1]}` : String(goal));
    text.textContent = s ? (g ? `${g[0]}. ${g[1]}` : 'Before the railway.') : 'Buildings standing today, as they went up. Pale ones have no recorded date. They appear when satellites first saw their street, from 1986; older ones always stand, except towers, which wait until the height limit was lifted.';
    src.textContent = g?.[2] ? g[2] + '.' : ''; src.hidden = !src.textContent; for (const m of marks.children as any) m.classList.toggle('on', +m.dataset.y === g?.[0]);
  };
  const to = (y: number, at = false) => { goal = Math.min(now, Math.max(first(), Math.round(y))); if (at || still.matches) shown = goal; say(); send(); };
  const send = () => { if (!open) return; if (site === null) years.setYear(shown); else years.setSite(site, shown); const w = Math.floor(shown + 0.001); if (w !== whole) { whole = w; page.moved(); } };
  range.oninput = () => { playState(false); to(+range.value); };
  play.onclick = () => { if (!playing && goal >= now) { to(first(), true); } playState(!playing); };
  const begin = (k: number | null, at?: number) => {
    site = k; open = true; el.hidden = false; const s = S(), a = first(); title.textContent = s ? s.name : 'The city by year'; range.min = String(a); range.max = String(now); range.setAttribute('aria-label', s ? `Year at ${s.name}` : 'Year shown');
    const spot = (y: number) => `calc(8px + (100% - 16px) * ${((y - a) / (now - a)).toFixed(4)})`, tens: number[] = []; for (let y = Math.ceil(a / 50) * 50; y < now - 12; y += 50) if (y > a + 12) tens.push(y);
    marks.replaceChildren(...(s ? s.stages.map(([y, t]) => h('button', { type: 'button', style: `left:${spot(y)}`, 'data-y': y, title: `${y}. ${t}`, 'aria-label': `${y}. ${t}`, onclick: () => { playState(false); to(y); } })) : [a, ...tens].map((y) => h('span', { style: `left:${spot(y)}` }, String(y)))));
    el.classList.toggle('one', !!s); playState(false); whole = 0; shown = now; to(at ?? now, true);
  };
  const close = () => { if (!open) return; open = false; playState(false); el.hidden = true; years.setSite(null); years.setYear(null); page.shut(); page.moved(); };
  onFrame.push((dt) => {
    if (!open) return;
    if (playing) {
      const s = S(); hold -= dt;
      if (hold <= 0) {
        if (goal >= now) playState(false);
        // a landmark goes from stage to stage; the city a year at a time, slower once the satellites have something to show in every one
        else if (s) { const n = s.stages.find((g) => g[0] > goal); hold = 3.4; to(n ? n[0] : now); }
        else { hold = goal < 1985 ? 0.11 : 0.45; to(goal + 1); }
      }
    }
    if (shown !== goal) { const d = goal - shown, far = Math.abs(d); shown = far < 0.004 ? goal : shown + Math.sign(d) * Math.min(far, Math.max(far * 5, 0.9) * Math.min(dt, 0.1)); send(); }
  });
  return { el, city: (at) => begin(null, at), site: (k, at) => begin(k, at), close, at: () => (open ? { year: goal, site: S()?.name ?? null } : null) };
}
