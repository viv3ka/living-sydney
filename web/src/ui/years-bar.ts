/** The years along the foot of the map: the whole city's, opened from the bar at the top and running on past today where its plans are
 *  known (engine/ahead.ts), or one landmark's own, opened from its details. The year shown follows the slider with a moment's ease, so that a building is seen to rise (engine/era.ts). */
import './years-bar.css';
import { h } from './dom.ts';
import { COLOURS, type Status } from '../engine/ahead.ts';
import type { Years } from '../engine/years.ts';

/** the plans' colours as they look in daylight, which the scene takes as linear light */
const SWATCH = Object.fromEntries(Object.entries(COLOURS).map(([k, c]) => [k, c.map((v) => Math.round(255 * (v / 255) ** (1 / 1.5)))])) as unknown as Record<Status, number[]>;

const PLAY = 'M8 5l11 7-11 7z', STOP = 'M8 5v14M16 5v14';
const icon = (d: string) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('width', '16'); s.setAttribute('height', '16'); s.setAttribute('aria-hidden', 'true'); p.setAttribute('d', d); s.append(p); return s; };

/** The track's own measure: a year of the past is 1 long, and the few ahead are drawn out to fill `SHARE` of the whole. */
const SHARE = 0.3;
export function scale(first: number, now: number, last: number) {
  const past = now - first, k = last > now ? (past * SHARE) / (1 - SHARE) / (last - now) : 1, end = past + (last - now) * k;
  return { end, at: (y: number) => (y <= now ? y - first : past + (y - now) * k), year: (p: number) => Math.round(p <= past ? first + p : now + (p - past) / k) };
}
export interface YearsBar { el: HTMLElement; city(at?: number): void; site(k: number, at?: number): void; close(): void; /** the year asked for, and of which landmark */ at(): { year: number; site: string | null } | null }
/** `shut` is told when the bar goes, by its own button or another's asking; `moved` whenever the year shown changes by a whole one. */
export function yearsBar(years: Years, onFrame: ((dt: number, t: number) => void)[], page: { shut: () => void; moved: () => void }): YearsBar {
  const now = new Date().getFullYear(), still = matchMedia('(prefers-reduced-motion: reduce)');
  let site: number | null = null, goal = now, shown = now, playing = false, hold = 0, open = false, whole = 0, moved = false, track = scale(now - 1, now, now);
  const title = h('h2', {}), big = h('output', { class: 'yr' }), text = h('p', { class: 'say', 'aria-live': 'polite' }), src = h('p', { class: 'src' }), marks = h('div', { class: 'marks' });
  const range = h('input', { type: 'range', step: 1 }) as HTMLInputElement, play = h('button', { type: 'button', class: 'pl' });
  const el = h('section', { class: 'yearsbar', hidden: true, 'aria-label': 'Years' }, h('header', {}, title, h('button', { type: 'button', class: 'done', onclick: () => close() }, 'Back to today')), h('div', { class: 'line' }, play, big, h('div', { class: 'track' }, range, marks)), text, src);
  const S = () => (site === null ? null : years.index.sites[site]), first = () => S()?.from ?? years.index.from, last = () => (site === null && years.ahead ? years.ahead.last : now);
  const plans = () => { const n = years.ahead!.count(goal), all = n.building + n.approved + n.applied, w = years.ahead!.file.source.words, k = (c: Status, t: string) => h('span', { class: 'key' }, h('i', { style: `background:rgb(${SWATCH[c]})` }), `${n[c].toLocaleString('en-AU')} ${w?.[c] ?? t}`); return all ? [k('building', 'under construction'), k('approved', 'approved'), k('applied', 'applied for')] : ['No planned building is expected to be finished yet.']; };
  const stage = () => { const s = S(); if (!s) return null; let at = null as Years['index']['sites'][number]['stages'][number] | null; for (const g of s.stages) if (g[0] <= goal) at = g; return at; };
  const playState = (on: boolean) => { playing = on; hold = 0; play.replaceChildren(icon(on ? STOP : PLAY)); play.setAttribute('aria-label', on ? 'Pause' : 'Play the years'); play.title = on ? 'Pause' : 'Play the years'; };
  const say = () => {
    const s = S(), g = stage(); range.value = String(track.at(goal)); big.textContent = String(goal); range.setAttribute('aria-valuetext', g ? `${goal}: ${g[1]}` : String(goal));
    const ahead = !s && goal > now; el.classList.toggle('ahead', ahead); if (ahead) text.replaceChildren(h('span', {}, 'Planned buildings, each in its likely year. '), ...plans()); else text.textContent = s ? (g ? `${g[0]}. ${g[1]}` : s.before ?? '') : 'Buildings standing today, as they went up. Pale ones have no recorded date. They appear when satellites first saw their street, from 1986; older ones always stand, except towers, which wait until the height limit was lifted.' + (years.index.trees ? ' Trees standing today grow from the year they were planted, mostly estimated from their size; the bush always stands.' : '');
    src.textContent = ahead ? years.ahead!.file.source.name + '.' : g?.[2] ? g[2] + '.' : ''; src.hidden = !src.textContent; for (const m of marks.children as any) m.classList.toggle('on', +m.dataset.y === g?.[0]);
  };
  const to = (y: number, at = false) => { moved = true; goal = Math.min(last(), Math.max(first(), Math.round(y))); if (at || still.matches) shown = goal; say(); send(); };
  const send = () => { if (!open) return; if (site === null) years.setYear(shown); else years.setSite(site, shown); const w = Math.floor(shown + 0.001); if (w !== whole) { whole = w; page.moved(); } };
  range.oninput = () => { playState(false); to(track.year(+range.value)); };
  // a key moves it by whole years, however long a year is drawn
  range.onkeydown = (e) => { const d = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageDown: -10, PageUp: 10 }[e.key]; if (!d) return; e.preventDefault(); playState(false); to(goal + d); };
  play.onclick = () => { if (!playing && (goal >= last() || (goal === now && !moved))) to(first(), true); playState(!playing); };
  const begin = (k: number | null, at?: number) => {
    site = k; open = true; el.hidden = false; const s = S(), a = first(); title.textContent = s ? s.name : 'The city by year'; const z = last(); track = scale(a, now, z); range.min = '0'; range.max = String(track.end); range.step = 'any'; range.setAttribute('aria-label', s ? `Year at ${s.name}` : 'Year shown');
    const spot = (y: number) => `calc(8px + (100% - 16px) * ${(track.at(y) / track.end).toFixed(4)})`, tens: number[] = []; for (let y = Math.ceil(a / 50) * 50; y < now - 12; y += 50) if (y > a + 22) tens.push(y);
    marks.replaceChildren(...(s ? s.stages.map(([y, t]) => h('button', { type: 'button', style: `left:${spot(y)}`, 'data-y': y, title: `${y}. ${t}`, 'aria-label': `${y}. ${t}`, onclick: () => { playState(false); to(y); } })) : [a, ...tens].map((y) => h('span', { style: `left:${spot(y)}` }, String(y)))), ...(z > now ? [h('button', { type: 'button', class: 'now', style: `left:${spot(now)}`, title: 'Today', onclick: () => { playState(false); to(now); } }, 'Today'), ...[5, 10, 15].map((n) => now - (now % 5) + n).filter((y) => y > now + 1 && y <= z).map((y) => h('span', { style: `left:${spot(y)}` }, String(y)))] : []));
    el.classList.toggle('one', !!s); playState(false); whole = 0; shown = now; to(at ?? now, true); moved = at !== undefined;
  };
  const close = () => { if (!open) return; open = false; playState(false); el.hidden = true; years.setSite(null); years.setYear(null); page.shut(); page.moved(); };
  onFrame.push((dt) => {
    if (!open) return;
    if (playing) {
      const s = S(); hold -= dt;
      if (hold <= 0) {
        if (goal >= last()) playState(false);
        // a landmark goes from stage to stage; the city a year at a time, slower once the satellites have something to show in every one
        else if (s) { const n = s.stages.find((g) => g[0] > goal); hold = 3.4; to(n ? n[0] : now); }
        else { hold = goal < 1985 ? 0.11 : goal < now ? 0.45 : 1.6; to(goal + 1); }
      }
    }
    if (shown !== goal) { const d = goal - shown, far = Math.abs(d); shown = far < 0.004 ? goal : shown + Math.sign(d) * Math.min(far, Math.max(far * 5, 0.9) * Math.min(dt, 0.1)); send(); }
  });
  return { el, city: (at) => begin(null, at), site: (k, at) => begin(k, at), close, at: () => (open ? { year: goal, site: S()?.name ?? null } : null) };
}
