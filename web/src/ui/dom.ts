import { CITY } from '../../../shared/city.ts';
/** Tiny hyperscript. All text goes through textContent, so feed data can never become markup. */
type Kid = Node | string | number | null | undefined | false;
export function h<K extends keyof HTMLElementTagNameMap>(tag: K, props: Record<string, any> = {}, ...kids: (Kid | Kid[])[]): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag); for (const [k, v] of Object.entries(props)) { if (v == null || v === false) continue; if (k.startsWith('on')) e.addEventListener(k.slice(2).toLowerCase(), v); else if (k === 'class') e.className = v; else if (k === 'style') e.style.cssText = v; else if (k in e && k !== 'list') (e as any)[k] = v; else e.setAttribute(k, v === true ? '' : String(v)); }
  for (const c of kids.flat()) if (c != null && c !== false) e.append(c instanceof Node ? c : String(c)); return e;
}
export function svg(path: string, size = 18, extra = ''): SVGSVGElement { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('width', String(size)); s.setAttribute('height', String(size)); s.setAttribute('aria-hidden', 'true'); if (extra) s.setAttribute('class', extra); const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('d', path); s.append(p); return s; }
const TZ = CITY.timeZone, LOC = CITY.locale;
export const fTime = (t: number) => new Date(t).toLocaleTimeString(LOC, { timeZone: TZ, hour: 'numeric', minute: '2-digit' });
export const fDay = (t: number) => new Date(t).toLocaleDateString(LOC, { timeZone: TZ, weekday: 'short', month: 'short', day: 'numeric' });
export const dayKey = (t: number) => new Date(t).toLocaleDateString('en-CA', { timeZone: TZ });
export const fWhen = (t: number, now = Date.now()) => (dayKey(t) === dayKey(now) ? fTime(t) : `${fDay(t)}, ${fTime(t)}`);
export function ago(ms: number): string { const s = Math.max(0, Math.round(ms / 1000)); return s < 60 ? `${s}s` : s < 5400 ? `${Math.round(s / 60)} min` : s < 129600 ? `${Math.round(s / 3600)} h` : `${Math.round(s / 86400)} d`; }
/** The hour in the city, to the minute. Asked several times a frame, and the clock and the light may be at different times, so the last few minutes asked for are kept. */
const hours = new Map<number, number>();
export const hourIn = (t: number) => { const m = Math.floor(t / 60e3); let h = hours.get(m); if (h === undefined) { const p = new Date(t).toLocaleTimeString('en-GB', { timeZone: TZ, hour: '2-digit', minute: '2-digit' }).split(':'); h = (+p[0] % 24) + +p[1] / 60; if (hours.size > 64) hours.clear(); hours.set(m, h); } return h; };
export const safeUrl = (u: unknown) => (typeof u === 'string' && /^https?:\/\//i.test(u) ? u : undefined);
