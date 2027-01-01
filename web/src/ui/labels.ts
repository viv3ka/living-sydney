import * as THREE from 'three';
import type { Engine } from '../engine/engine.ts';
import { h } from './dom.ts';
import { flag } from '../engine/flags.ts';

const LEAN = flag('labelsLean', true, 'labels placed from plain arrays with the far ones passed over first, the panels looked up only when labels are placed, and a transform written only when it changes');
const STEP = LEAN ? flag('labelStep', 0, 'CSS pixels a label must have moved before it is moved; 0 moves it by tenths, as before. Not the same picture', 0) : 0;
const SHADOW = flag('labelShadow', 'full', 'full: the style sheet\'s text shadow of three layers; one: a single soft one; none. Not the same picture', 'full');
export interface Place { n: string; x: number; z: number; rank: number; cls: string; lo: number; hi: number; pad?: number }
/** Cartographic lettering: a small pool of DOM labels placed by priority with collision avoidance. */
export class Labels {
  el = h('div', { class: 'labels', 'aria-hidden': 'true' }); private pool: { e: HTMLDivElement; id: string; a: number }[] = []; private list: Place[] = []; on = true; /** while the city is shown in an earlier year: buildings' names are left out, since most are of today's */ past = false; private tick = 0; private cur = new Map<string, HTMLDivElement>(); private widths = new Map<string, number>();
  constructor(private en: Engine) {}
  set(list: Place[]) { this.list = list.sort((a, b) => a.rank - b.rank); const n = list.length, F = (this.far = new Float64Array(n * 4)); for (let i = 0; i < n; i++) { const p = list[i]; F[i * 4] = p.lo; F[i * 4 + 1] = p.hi; F[i * 4 + 2] = p.x; F[i * 4 + 3] = p.z; } }
  /** each place's least and most metres a pixel, x and z, in the list's order: a city has 48,000 names, walked ten times a second */
  private far = new Float64Array(0); private v = new THREE.Vector3(); private q: [number, number] = [0, 0]; private shown = '';
  /** Where a place is on screen, into q; false if it is far beyond the focus or off the screen. */
  private at(p: Place, W: number, H: number): boolean {
    const v = this.v, cam = this.en.rig.cam; v.set(p.x, this.en.city.height(p.x, p.z) + (p.pad ?? 0), p.z); if (v.distanceTo(cam.position) > this.en.rig.pose.dist * 2.1) return false;
    v.project(cam); if (v.z > 1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.05) return false; this.q[0] = ((v.x + 1) / 2) * W; this.q[1] = ((1 - v.y) / 2) * H; return true;
  }
  private make(id: string, p: Place): HTMLDivElement { const e = h('div', { class: 'lb ' + p.cls }, p.n); (e as any).p = p; if (SHADOW !== 'full') e.style.textShadow = SHADOW === 'one' ? '0 0 3px rgba(12,14,18,.9)' : 'none'; this.cur.set(id, e); this.el.append(e); this.widths.set(id, e.offsetWidth); requestAnimationFrame(() => e.classList.add('in')); return e; }
  update() {
    if (!LEAN) return this.updateOld(); const on = this.on ? '1' : '0'; if (on !== this.shown) this.el.style.opacity = this.shown = on; if (!this.on) return;
    const W = this.en.canvas.clientWidth, H = this.en.canvas.clientHeight, q = this.q;
    if (++this.tick % 6 === 0) {
      const taken: [number, number, number, number][] = [[0, 0, 330, 100], [W - 250, 0, W, 66]], keep = new Set<string>(), mpp = this.en.mpp, F = this.far, c = this.en.rig.cam.position, lim = (this.en.rig.pose.dist * 2.1) ** 2, List = this.list;
      if (!document.body.classList.contains('ambient')) for (const s of ['.feedbox', '.panel', '.drawer']) { const e = document.querySelector(s) as HTMLElement | null; if (e && !e.hidden) { const r = e.getBoundingClientRect(); taken.push([r.left, r.top, r.right, r.bottom]); } }
      let n = 0; for (let i = 0; i < List.length; i++) {
        if (n > 44) break; const j = i * 4; if (mpp < F[j] || mpp > F[j + 1]) continue;
        // farther across the ground than at() allows from the eye, whatever its height (a metre over, for the two sums' rounding)
        const dx = F[j + 2] - c.x, dz = F[j + 3] - c.z; if (dx * dx + dz * dz > lim * 1.000001 + 1) continue;
        const p = List[i]; if (this.past && p.cls === 'mark') continue; if (!this.at(p, W, H)) continue; const id = p.n + p.cls + p.x, w = (this.widths.get(id) ?? p.n.length * 7) / 2 + 12, x0 = q[0] - w, y0 = q[1] - 11, x1 = q[0] + w, y1 = q[1] + 11;
        let hit = false; for (const t of taken) if (x0 < t[2] && x1 > t[0] && y0 < t[3] && y1 > t[1]) { hit = true; break; } if (hit) continue;
        taken.push([x0, y0, x1, y1]); keep.add(id); n++; const e = this.cur.get(id); if (e) e.classList.add('in'); else this.make(id, p);
      }
      for (const [id, e] of this.cur) if (!keep.has(id)) { e.classList.remove('in'); if (!(e as any).dead) { (e as any).dead = 1; setTimeout(() => { (e as any).dead = 0; if (!e.classList.contains('in')) { e.remove(); this.cur.delete(id); } }, 450); } }
    }
    for (const e of this.cur.values() as Iterable<any>) {
      if (!this.at(e.p, W, H)) { e.classList.remove('in'); continue; }
      const x = STEP > 0 ? q[0] : Math.round(q[0] * 10) / 10, y = STEP > 0 ? q[1] : Math.round(q[1] * 10) / 10; if (STEP > 0 ? Math.abs(x - e.x) < STEP && Math.abs(y - e.y) < STEP : x === e.x && y === e.y) continue;
      e.x = x; e.y = y; e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%)`;
    }
  }
  /** update() as it was before labelsLean. */
  private updateOld() {
    const place0 = (this.tick + 1) % 6 === 0; const W = this.en.canvas.clientWidth, H = this.en.canvas.clientHeight, cam = this.en.rig.cam, v = new THREE.Vector3(), mpp = this.en.mpp; this.el.style.opacity = this.on ? '1' : '0'; if (!this.on) return; const place = ++this.tick % 6 === 0, keep = new Set<string>(); const taken: [number, number, number, number][] = [[0, 0, 330, 100], [W - 250, 0, W, 66]]; if (!document.body.classList.contains('ambient')) { for (const s of ['.feedbox', '.panel', '.drawer']) { const e = document.querySelector(s) as HTMLElement | null; if (e && !e.hidden && place0) { const r = e.getBoundingClientRect(); taken.push([r.left, r.top, r.right, r.bottom]); } } }
    const pos = (p: Place) => { v.set(p.x, this.en.city.height(p.x, p.z) + (p.pad ?? 0), p.z); if (v.distanceTo(cam.position) > this.en.rig.pose.dist * 2.1) return null; v.project(cam); return v.z > 1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.05 ? null : ([((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H] as const); };
    if (place) { let n = 0; for (const p of this.list) { if (n > 44) break; if (mpp < p.lo || mpp > p.hi || (this.past && p.cls === 'mark')) continue; const q = pos(p); if (!q) continue; const id = p.n + p.cls + p.x, w = (this.widths.get(id) ?? p.n.length * 7) / 2 + 12, hh = 11, b: [number, number, number, number] = [q[0] - w, q[1] - hh, q[0] + w, q[1] + hh]; if (taken.some((t) => b[0] < t[2] && b[2] > t[0] && b[1] < t[3] && b[3] > t[1])) continue; taken.push(b); keep.add(id); n++; let e = this.cur.get(id); if (!e) { e = h('div', { class: 'lb ' + p.cls }, p.n); (e as any).p = p; this.cur.set(id, e); this.el.append(e); this.widths.set(id, e.offsetWidth); requestAnimationFrame(() => e!.classList.add('in')); } else e.classList.add('in'); } for (const [id, e] of this.cur) if (!keep.has(id)) { e.classList.remove('in'); if (!(e as any).dead) { (e as any).dead = 1; setTimeout(() => { (e as any).dead = 0; if (!e.classList.contains('in')) { e.remove(); this.cur.delete(id); } }, 450); } } }
    for (const e of this.cur.values()) { const q = pos((e as any).p); if (q) e.style.transform = `translate(${q[0].toFixed(1)}px,${q[1].toFixed(1)}px) translate(-50%,-50%)`; else e.classList.remove('in'); }
  }
}
