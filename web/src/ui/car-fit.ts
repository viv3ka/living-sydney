/** The car configurator, opened with ?cars: how the simulated street cars look and the shape of their meshes, changed over the
 *  living city. What is made is kept in this browser as a draft; Save writes it into the project (engine/car-look.json) through
 *  the dev server (vite.config.ts), and Copy gives it as text anywhere else. */
import './car-fit.css';
import { h } from './dom.ts';
import { MOST, RANGES, parseLook, type Block, type Body, type CarLook, type Look, type Num } from '../engine/car-look.ts';
import { SAVED, type Cars } from '../engine/cars.ts';
import { U } from '../engine/env.ts';
import type { Engine } from '../engine/engine.ts';
import type { Clock } from './clock.ts';

const DRAFT = 'lb.carlook', copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)), clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), r2 = (v: number) => Math.round(v * 100) / 100;
/** Looks to start from. They leave the meshes alone. */
const PRESETS: Record<string, Partial<Look>> = {
  Frosted: { tone: '#cbd2d9', glass: '#a3afbc', wheel: '#595c65', inside: false, solid: 0.6, edgeSolid: 0.25, edgeGlow: 0.8, edgeWidth: 0.5, line: 0, glow: 0, shadow: 0.2, painted: 0.65 },
  Glass: { tone: '#cbd2d9', glass: '#a3afbc', wheel: '#595c65', inside: true, solid: 0.35, edgeSolid: 0.3, edgeGlow: 1, edgeWidth: 0.5, line: 0.35, glow: 0, shadow: 0.08, painted: 0.4 },
  Outline: { tone: '#e4e9ee', glass: '#e4e9ee', wheel: '#a9b0b8', inside: true, solid: 0.1, edgeSolid: 0.1, edgeGlow: 0.6, edgeWidth: 0.4, line: 0.85, glow: 0, shadow: 0, painted: 0.3 },
  Blue: { tone: '#8cc4ea', glass: '#5b9ed0', wheel: '#5b9ed0', inside: true, solid: 0.35, edgeSolid: 0.3, edgeGlow: 1.2, edgeWidth: 0.5, line: 0.5, glow: 0.35, shadow: 0.05, painted: 0.45 },
};
const WORDS: Record<Num, string> = { solid: 'Solidity', edgeSolid: 'Rim solidity', edgeGlow: 'Rim brightness', edgeWidth: 'Rim width', line: 'Edge lines', glow: 'Own light', size: 'Size', shadow: 'Shadow', lamps: 'Lamps at night', far: 'Paint below (px)', painted: 'Paint solidity' };
const NS = 'http://www.w3.org/2000/svg';
const s = (tag: string, a: Record<string, string | number>) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(a)) e.setAttribute(k, String(v)); return e as SVGElement; };

export function openCarFit(en: Engine, cars: Cars, clock: Clock) {
  let base = copy(SAVED), cur = copy(SAVED), kind: 'car' | 'truck' = 'car', sel = 0, before = ''; const undo: string[] = [], redo: string[] = [], sync: (() => void)[] = [];
  try { const d = localStorage.getItem(DRAFT); if (d) cur = parseLook(JSON.parse(d)); } catch { /* a draft from another version */ }
  const say = h('p', { role: 'status' }), tell = (t: string, bad = false) => { say.textContent = t; say.className = bad ? 'bad' : ''; };
  const body = (): Body => cur[kind];
  const show = () => { cars.apply(cur); for (const f of sync) f(); draw(); };
  /** `mark` before a change, `done` once it is over: a drag or a slide is one step to undo */
  const mark = () => { before ||= JSON.stringify(cur); };
  const done = () => { const now = JSON.stringify(cur); if (before && before !== now) { undo.push(before); redo.length = 0; } before = ''; try { localStorage.setItem(DRAFT, now); } catch { /* ignore */ } for (const f of sync) f(); tell(now === JSON.stringify(base) ? '' : 'Not saved to the project yet.'); };
  const change = (f: () => void) => { mark(); f(); show(); done(); };
  const step = (from: string[], to: string[]) => { const v = from.pop(); if (!v) return; to.push(JSON.stringify(cur)); cur = JSON.parse(v); sel = Math.min(sel, body().blocks.length - 1); show(); done(); };

  const slider = (label: string, lo: number, hi: number, get: () => number, set: (v: number) => void, title = '') => {
    const by = hi - lo > 10 ? 0.5 : 0.01, a = h('input', { type: 'range', min: lo, max: hi, step: by, 'aria-label': label }), n = h('input', { type: 'number', min: lo, max: hi, step: by, 'aria-label': label });
    a.oninput = () => { mark(); set(+a.value); show(); }; a.onchange = done; n.onchange = () => { if (n.value !== '' && Number.isFinite(+n.value)) change(() => set(clamp(+n.value, lo, hi))); else show(); };
    sync.push(() => { a.value = String(get()); if (document.activeElement !== n || !before) n.value = String(r2(get())); }); return h('label', { class: 's', title }, label, a, n);
  };
  const num = (k: Num, title = '') => slider(WORDS[k], RANGES[k][0], RANGES[k][1], () => cur.look[k], (v) => { cur.look[k] = v; }, title);
  const color = (label: string, k: 'tone' | 'glass' | 'wheel') => { const i = h('input', { type: 'color', 'aria-label': label + ' colour' }); i.oninput = () => { mark(); cur.look[k] = i.value; show(); }; i.onchange = done; sync.push(() => { i.value = cur.look[k]; }); return h('label', { class: 'c' }, i, label); };
  const check = (label: string, get: () => boolean, set: (v: boolean) => void, title = '') => { const i = h('input', { type: 'checkbox' }); i.onchange = () => set(i.checked); sync.push(() => { i.checked = get(); }); return h('label', { class: 'c', title }, i, label); };
  const btn = (label: string, f: () => void, cls = '') => h('button', { type: 'button', class: cls, onclick: f }, label);
  const toggle = (label: string, on: () => boolean, f: () => void) => { const b = btn(label, f); sync.push(() => b.setAttribute('aria-pressed', String(on()))); return b; };

  // ---- looking at them
  const closer = () => {
    const f = en.rig.focus, p = cars.nearest(kind, f.x, f.z); if (!p) { tell(`No ${kind} is in view. Move to a busier road, closer to the ground.`, true); return; }
    cars.hold ??= U.uTime.value; en.rig.snap({ x: p.x, z: p.z, dist: kind === 'car' ? 38 : 62, tilt: 28 }); for (const g of sync) g(); tell('Traffic is stopped, so the ' + kind + ' stays put.');
  };
  let hour: number | null = clock.lightOffset; const light = (label: string, v: number | null) => toggle(label, () => hour === v, () => { hour = v; clock.setLight(v); for (const f of sync) f(); });

  // ---- the mesh, from the side and from the front
  const side = s('svg', { class: 'v', viewBox: '0 0 304 132', role: 'group', 'aria-label': 'Side view' }) as SVGSVGElement, front = s('svg', { class: 'v', viewBox: '0 0 304 112', role: 'group', 'aria-label': 'Front view' }) as SVGSVGElement, plan = s('svg', { class: 'v', viewBox: '0 0 304 140', role: 'group', 'aria-label': 'Top view' }) as SVGSVGElement;
  let k = 50, fk = 40; const X = (z: number) => 152 + z * k, Y = (y: number) => 118 - y * k, FX = (x: number) => 152 + x * fk, FY = (y: number) => 100 - y * fk, PY = (x: number) => 80 + x * k;
  const at = (v: SVGSVGElement, e: PointerEvent) => new DOMPoint(e.clientX, e.clientY).matrixTransform(v.getScreenCTM()!.inverse());
  /** to a hundredth of a metre, and onto another block's edge that is within a few pixels */
  const snapTo = (v: number, to: number[], reach: number) => { let b = r2(v), d = reach; for (const t of to) if (Math.abs(t - v) < d) { d = Math.abs(t - v); b = t; } return b; };
  const others = (f: (q: Block) => number[]) => body().blocks.filter((_, i) => i !== sel).flatMap(f), ysOf = () => [...others((q) => [q.y0, q.y1, q.u1]), 0], zsOf = () => others((q) => [q.z0, q.z1, q.t0, q.t1]);
  const setY = (q: Block, key: 'y0' | 'y1' | 'u1', v: number) => { q[key] = key === 'y0' ? clamp(v, 0, Math.min(q.y1, q.u1) - 0.05) : clamp(v, q.y0 + 0.05, 6); };
  const setZ = (q: Block, key: 'z0' | 'z1' | 't0' | 't1', v: number) => { q[key] = key === 'z0' ? clamp(v, -8, q.z1 - 0.05) : key === 'z1' ? clamp(v, q.z0 + 0.05, 8) : key === 't0' ? clamp(v, -8, q.t1) : clamp(v, q.t0, 8); };
  /** The drawings are made again as a drag goes on, so the drag is followed on the window, not on the thing dragged. */
  const drag = (v: SVGSVGElement, e: PointerEvent, move: (dx: number, dy: number, p: DOMPoint, shift: boolean) => void) => {
    e.preventDefault(); e.stopPropagation(); mark(); const p0 = at(v, e), id = e.pointerId; const go = (q: PointerEvent) => { if (q.pointerId !== id) return; const p = at(v, q); move(p.x - p0.x, p.y - p0.y, p, q.shiftKey); show(); };
    const end = (q: PointerEvent) => { if (q.pointerId !== id) return; removeEventListener('pointermove', go); removeEventListener('pointerup', end); removeEventListener('pointercancel', end); done(); rescale(); draw(); }; addEventListener('pointermove', go); addEventListener('pointerup', end); addEventListener('pointercancel', end);
  };
  const keys = (e: KeyboardEvent, f: (dx: number, dy: number) => void) => { const d = e.shiftKey ? 0.1 : 0.01, m = ({ ArrowLeft: [-d, 0], ArrowRight: [d, 0], ArrowUp: [0, d], ArrowDown: [0, -d] } as Record<string, [number, number]>)[e.key]; if (!m) return; e.preventDefault(); const id = (e.target as SVGElement).dataset.id; change(() => f(...m)); for (const v of [side, front, plan]) v.querySelector<SVGElement>(`[data-id="${id}"]`)?.focus(); };
  const handle = (v: SVGSVGElement, id: string, x: number, y: number, name: string, move: (p: DOMPoint, shift: boolean) => void, nudge: (dx: number, dy: number) => void) => { const c = s('circle', { class: 'h', cx: x, cy: y, r: 5.5, tabindex: 0, 'data-id': id, 'aria-label': name }); c.addEventListener('pointerdown', (e) => drag(v, e as PointerEvent, (_a, _b, p, shift) => move(p, shift))); c.addEventListener('keydown', (e) => keys(e as KeyboardEvent, nudge)); v.append(c); };
  const rescale = () => { const b = body().blocks, L = Math.max(...b.flatMap((q) => [-q.z0, q.z1, -q.t0, q.t1]), 1), H = Math.max(...b.flatMap((q) => [q.y1, q.u1]), 1), W = Math.max(...b.flatMap((q) => [q.w0, q.w1, q.v0, q.v1]), 1); k = Math.min(134 / L, 100 / H, 108 / Math.max(W, b.length ? body().wheels.x * 2 : 0)); fk = Math.min(84 / H, 240 / W); };
  function draw() {
    side.replaceChildren(s('line', { class: 'gl', x1: 0, x2: 304, y1: Y(0), y2: Y(0) })); front.replaceChildren(s('line', { class: 'gl', x1: 0, x2: 304, y1: FY(0), y2: FY(0) })); plan.replaceChildren(s('line', { class: 'gl', x1: 0, x2: 304, y1: PY(0), y2: PY(0), 'stroke-dasharray': '3 4' }));
    const label = (v: SVGSVGElement, x: number, y: number, t: string) => { const e = s('text', { x, y }); e.textContent = t; v.append(e); }; label(side, 8, 14, '← front'); label(front, 8, 14, 'from the front'); label(plan, 8, 14, '← front, from above');
    const b = body(), w = b.wheels; sel = Math.min(sel, b.blocks.length - 1);
    const pick = (i: number, view = side) => (e: Event) => { if (i !== sel) { sel = i; e.preventDefault(); show(); return; } const q0 = copy(b.blocks[i]), ys = ysOf(), v = e as PointerEvent; drag(view, v, (dx, dy) => { if (view === plan) dy = 0; const q = b.blocks[i], z = r2(clamp(dx / k, -8 - Math.min(q0.z0, q0.t0), 8 - Math.max(q0.z1, q0.t1))), y0 = snapTo(clamp(q0.y0 - dy / k, 0, 6 - (Math.max(q0.y1, q0.u1) - q0.y0)), ys, 3 / k); for (const key of ['z0', 'z1', 't0', 't1'] as const) q[key] = r2(q0[key] + z); q.y1 = r2(y0 + q0.y1 - q0.y0); q.u1 = r2(y0 + q0.u1 - q0.y0); q.y0 = y0; }); };
    const order = b.blocks.map((_, i) => i).sort((i, j) => +(i === sel) - +(j === sel));
    for (const i of order) { const q = b.blocks[i], cls = `b${q.glass ? ' g' : ''}${i === sel ? ' on' : ''}`;
      const p = s('polygon', { class: cls, points: [[q.z0, q.y0], [q.z1, q.y0], [q.t1, q.u1], [q.t0, q.y1]].map(([z, y]) => `${X(z)},${Y(y)}`).join(' ') }); p.addEventListener('pointerdown', pick(i)); side.append(p);
      // its front and its back, one behind the other where they differ
      for (const [w, v, y1] of q.w0 === q.v0 && q.w1 === q.v1 && q.y1 === q.u1 ? [[q.w0, q.w1, q.y1]] : [[q.v0, q.v1, q.u1], [q.w0, q.w1, q.y1]]) { const f = s('polygon', { class: cls, points: [[-w, q.y0], [w, q.y0], [v, y1], [-v, y1]].map(([x, y]) => `${FX(x / 2)},${FY(y)}`).join(' '), style: 'cursor:pointer' }); f.addEventListener('pointerdown', () => { if (i !== sel) { sel = i; show(); } }); front.append(f); } }
    // from above, each block's foot and top, the highest last whichever is selected, so that a click finds the one on top
    for (const i of b.blocks.map((_, i) => i).sort((i, j) => Math.max(b.blocks[i].y1, b.blocks[i].u1) - Math.max(b.blocks[j].y1, b.blocks[j].u1))) { const q = b.blocks[i]; for (const [z0, z1, w, v] of [[q.z0, q.z1, q.w0, q.v0], [q.t0, q.t1, q.w1, q.v1]]) { const r = s('polygon', { class: `b${q.glass ? ' g' : ''}${i === sel ? ' on' : ''}`, points: [[z0, -w], [z1, -v], [z1, v], [z0, w]].map(([z, x]) => `${X(z)},${PY(x / 2)}`).join(' ') }); r.addEventListener('pointerdown', pick(i, plan)); plan.append(r); } }
    w.z.forEach((z, i) => { const c = s('circle', { class: 'w', cx: X(z), cy: Y(w.r), r: w.r * k, tabindex: 0, 'data-id': 'wheel' + i, 'aria-label': `Axle ${i + 1}` }); c.addEventListener('pointerdown', (e) => drag(side, e as PointerEvent, (dx) => { w.z[i] = r2(clamp(z + dx / k, -8, 8)); })); c.addEventListener('keydown', (e) => keys(e as KeyboardEvent, (dx) => { w.z[i] = r2(clamp(w.z[i] + dx, -8, 8)); })); side.append(c);
      for (const m of [-1, 1]) { const x0 = w.x, r = s('rect', { class: 'w', x: X(z - w.r), y: PY(m * w.x) - 2.5, width: w.r * 2 * k, height: 5, style: 'cursor:move', ...(m > 0 ? { tabindex: 0, 'data-id': 'tyre' + i, 'aria-label': `Axle ${i + 1}, from above` } : {}) }); r.addEventListener('pointerdown', (e) => drag(plan, e as PointerEvent, (dx, dy) => { w.z[i] = r2(clamp(z + dx / k, -8, 8)); w.x = r2(clamp(x0 + (m * dy) / k, 0, 2.5)); })); r.addEventListener('keydown', (e) => keys(e as KeyboardEvent, (dx, dy) => { w.z[i] = r2(clamp(w.z[i] + dx, -8, 8)); w.x = r2(clamp(w.x - dy, 0, 2.5)); })); plan.append(r); } });
    const q = b.blocks[sel], ys = ysOf(), zs = zsOf();
    // the top's front and back each have a height of their own, which takes hold of the other's as it passes, and with Shift the two are kept level
    for (const [zk, yk, twin, name] of [['z0', 'y0', 'y0', 'Foot, front'], ['z1', 'y0', 'y0', 'Foot, back'], ['t0', 'y1', 'u1', 'Top, front'], ['t1', 'u1', 'y1', 'Top, back']] as const) handle(side, zk, X(q[zk]), Y(q[yk]), name, (p, shift) => { setZ(q, zk, snapTo((p.x - 152) / k, zs, 3 / k)); setY(q, yk, snapTo((118 - p.y) / k, twin === yk ? ys : [...ys, q[twin]], 3 / k)); if (shift) q[twin] = q[yk]; }, (dx, dy) => { setZ(q, zk, r2(q[zk] + dx)); setY(q, yk, r2(q[yk] + dy)); });
    // from the front, a width is the whole block's: its back keeps its share of it
    const wide = (key: 'w0' | 'w1', v: number) => { const back = key === 'w0' ? 'v0' : 'v1', was = q[key]; q[key] = r2(clamp(v, 0.05, 4)); q[back] = r2(clamp((q[back] * q[key]) / Math.max(was, 0.01), 0.05, 4)); }, ws = others((o) => [o.w0, o.w1, o.v0, o.v1]);
    for (const [wk, yk, name] of [['w0', 'y0', 'Width at the foot'], ['w1', 'y1', 'Width at the top']] as const) handle(front, wk, FX(q[wk] / 2), FY(q[yk]), name, (p) => wide(wk, snapTo(((p.x - 152) / fk) * 2, ws, 6 / fk)), (dx) => wide(wk, q[wk] + dx));
    // from above, the foot's corners on the near side and the top's on the far side, so that none lies on another; each end has a
    // width of its own, which takes hold of the other end's as it passes, and with Shift the two are kept the same
    for (const [zk, wk, twin, m, name] of [['z0', 'w0', 'v0', 1, 'Foot, front, from above'], ['z1', 'v0', 'w0', 1, 'Foot, back, from above'], ['t0', 'w1', 'v1', -1, 'Top, front, from above'], ['t1', 'v1', 'w1', -1, 'Top, back, from above']] as const) handle(plan, 'plan-' + zk, X(q[zk]), PY((m * q[wk]) / 2), name, (p, shift) => { setZ(q, zk, snapTo((p.x - 152) / k, zs, 3 / k)); q[wk] = r2(clamp(snapTo(((m * (p.y - 80)) / k) * 2, [...ws, q[twin]], 6 / k), 0.05, 4)); if (shift) q[twin] = q[wk]; }, (dx, dy) => { setZ(q, zk, r2(q[zk] + dx)); q[wk] = r2(clamp(q[wk] - m * dy * 2, 0.05, 4)); });
  }
  const setKind = (v: 'car' | 'truck') => { kind = v; sel = 0; rescale(); for (const f of sync) f(); draw(); };
  const addBlock = () => { const b = body().blocks; if (b.length >= MOST.blocks) { tell(`A body can have ${MOST.blocks} blocks at most.`, true); return; } change(() => { const q = b[sel], y0 = Math.min(Math.max(q.y1, q.u1), 5.5), m = (q.t0 + q.t1) / 2; b.push({ y0, y1: r2(y0 + 0.4), u1: r2(y0 + 0.4), z0: r2(m - 0.6), z1: r2(m + 0.6), t0: r2(m - 0.5), t1: r2(m + 0.5), w0: Math.max(0.4, q.w1), w1: Math.max(0.4, q.w1), v0: Math.max(0.4, q.v1), v1: Math.max(0.4, q.v1), glass: false }); sel = b.length - 1; }); rescale(); draw(); };
  const dropBlock = () => { const b = body().blocks; if (b.length < 2) { tell('A body needs at least one block.', true); return; } change(() => { b.splice(sel, 1); sel = Math.max(0, sel - 1); }); rescale(); draw(); };
  const addAxle = () => { const z = body().wheels.z; if (z.length >= MOST.axles) { tell(`A body can have ${MOST.axles} axles at most.`, true); return; } change(() => z.push(0)); }, dropAxle = () => { const z = body().wheels.z; if (z.length < 2) { tell('A body needs at least one axle.', true); return; } change(() => z.pop()); };

  // ---- keeping it
  const save = async () => { tell('Saving…'); try { const r = await fetch('__car-look', { method: 'POST', signal: AbortSignal.timeout(8000), headers: { 'content-type': 'application/json' }, body: JSON.stringify(cur) }), t = await r.text(); if (!r.ok) throw new Error(t); base = copy(cur); try { localStorage.removeItem(DRAFT); } catch { /* ignore */ } tell('Saved to web/src/engine/car-look.json.'); } catch (e) { tell('Not saved: ' + (e as Error).message, true); } };
  const text = async () => { try { await navigator.clipboard.writeText(JSON.stringify(cur, null, 2)); tell('Copied as JSON.'); } catch { tell('The browser would not let me copy.', true); } };
  const hold = btn('Hold to compare', () => {}); hold.title = 'Shows the saved cars while pressed'; hold.onpointerdown = () => cars.apply(base); hold.onpointerup = hold.onpointerleave = hold.onpointercancel = () => cars.apply(cur); hold.onkeydown = (e) => { if (e.key === ' ' || e.key === 'Enter') cars.apply(base); }; hold.onkeyup = hold.onblur = () => cars.apply(cur);

  const title = h('button', { type: 'button', 'aria-expanded': 'true', onclick: () => { const shut = panel.classList.toggle('shut'); title.textContent = shut ? 'Open' : 'Fold away'; title.setAttribute('aria-expanded', String(!shut)); } }, 'Fold away');
  const undoB = btn('Undo', () => step(undo, redo)), redoB = btn('Redo', () => step(redo, undo)); sync.push(() => { undoB.disabled = !undo.length; redoB.disabled = !redo.length; });
  const panel = h('section', { class: 'carfit', 'aria-label': 'Car configurator' },
    h('header', {}, h('h2', {}, 'Street cars'), title),
    h('h3', {}, 'View'), h('div', { class: 'btns' }, light('Now', null), light('Midday', 12), light('Dusk', 20), light('Night', 22)),
    h('div', { class: 'btns', style: 'margin-top:6px' }, btn('Go to a car', () => { setKind('car'); closer(); }), btn('Go to a truck', () => { setKind('truck'); closer(); }), toggle('Stop traffic', () => cars.hold != null, () => { cars.hold = cars.hold == null ? U.uTime.value : null; for (const f of sync) f(); })),
    h('h3', {}, 'Start from'), h('div', { class: 'btns' }, ...Object.entries(PRESETS).map(([n, p]) => toggle(n, () => Object.entries(p).every(([a, v]) => (cur.look as any)[a] === v), () => change(() => Object.assign(cur.look, p))))),
    h('h3', {}, 'See-through'), num('solid', 'How solid a car is, seen square on'), check('Show the far side too', () => cur.look.inside, (v) => change(() => { cur.look.inside = v; }), 'Both sides of a car show, as in glass'), num('line', 'Lines along the edges of its blocks'), num('edgeSolid', 'How much more solid it is where a face turns away'), num('edgeGlow'), num('edgeWidth'),
    h('h3', {}, 'Colour and light'), h('div', { class: 'cols' }, color('Body', 'tone'), color('Windows', 'glass'), color('Wheels', 'wheel')), num('glow', 'Light a car gives off itself, day and night'), num('shadow'), num('lamps'), check('Hide its own lamps', () => cur.look.hideLamps, (v) => change(() => { cur.look.hideLamps = v; }), 'The body blocks its lamps, and the light they throw on the road, when seen from the other side'),
    h('h3', {}, 'Size and distance'), num('size', 'Times life size'), num('far', 'Models give way to painted cars where a car is this many pixels long'), num('painted', 'How solid the painted cars further out are'),
    h('h3', {}, 'Mesh'), h('div', { class: 'btns' }, toggle('Car', () => kind === 'car', () => setKind('car')), toggle('Truck', () => kind === 'truck', () => setKind('truck'))), h('div', { class: 'draw' }, side, plan, front),
    h('p', { class: 'hint' }, 'Click a block, then drag it, its corners or its widths. From above, the foot has its handles on the lower side and the top on the upper. Hold Shift to keep the top level, from the side, or front and back the same width, from above. Wheels drag too. Arrow keys nudge.'),
    h('div', { class: 'btns' }, btn('Add block', addBlock), btn('Remove block', dropBlock), btn('Add axle', addAxle), btn('Remove axle', dropAxle)),
    check('This block is windows', () => body().blocks[Math.min(sel, body().blocks.length - 1)].glass, (v) => change(() => { body().blocks[sel].glass = v; })),
    slider('Wheel radius', 0, 1.5, () => body().wheels.r, (v) => { body().wheels.r = v; }), slider('Wheels out', 0, 2.5, () => body().wheels.x, (v) => { body().wheels.x = v; }), slider('Lamp height', 0, 4, () => body().lamps.y, (v) => { body().lamps.y = v; }), slider('Lamps apart', 0, 2, () => body().lamps.x, (v) => { body().lamps.x = v; }),
    h('footer', {}, h('div', { class: 'btns' }, import.meta.env.DEV ? btn('Save', save, 'pri') : null, btn('Copy', text), undoB, redoB, btn('Reset', () => { change(() => { cur = copy(base); sel = 0; }); rescale(); draw(); }), hold), say));
  // the city's own keys move the camera
  panel.addEventListener('keydown', (e) => e.stopPropagation());
  addEventListener('keydown', (e) => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); if (e.shiftKey) step(redo, undo); else step(undo, redo); } }, true);
  document.body.append(panel); rescale(); show(); if (JSON.stringify(cur) !== JSON.stringify(base)) tell('Your unsaved draft from last time.');
}
