/** Panels that can be moved by their top and resized by their edges. Each keeps where it was put, in this browser, from the nearer
 *  sides of the window, so that it stays in its corner when the window changes. A panel nobody has moved is placed by the style
 *  sheet, and so is every panel on a narrow screen, where they are sheets across it. */
export interface Box { x: number; y: number; w: number; h: number }
/** Where a panel was put: its distance from the left or right and from the top or bottom, and the width and greatest height it was given. */
export interface Place { side: 'l' | 'r'; dx: number; end: 't' | 'b'; dy: number; w?: number; h?: number }
export interface FloatOptions {
  /** the name its place is kept under, which may follow what the panel shows */ key: string | (() => string);
  /** the sides that can be pulled, of n, e, s and w */ edges?: string;
  /** how deep its top is taken hold of; the whole of it if not given a number */ top?: number;
  /** a button that it may be moved by all the same */ handle?: string;
  /** the part whose height is limited, if not the panel */ scroller?: HTMLElement;
  /** the least it can be made */ least?: [number, number];
}
/** The least space left between a panel and the window's edge. */
export const GAP = 6;
/** How much of a tall panel stays in the window when it is moved down: it is shortened to fit, and scrolls. */
export const SHOWS = 160;
const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v));

/** The box after the pointer has gone dx, dy with the sides in `edges` held, or with the whole panel held if there are none. */
export function pulled(b: Box, edges: string, dx: number, dy: number, W: number, H: number, least: [number, number]): Box {
  if (!edges) { const y = clamp(b.y + dy, GAP, Math.max(GAP, H - GAP - Math.min(b.h, SHOWS))); return { ...b, x: clamp(b.x + dx, GAP, Math.max(GAP, W - GAP - b.w)), y, h: Math.min(b.h, H - GAP - y) }; }
  let x0 = b.x, x1 = b.x + b.w, y0 = b.y, y1 = b.y + b.h;
  if (edges.includes('w')) x0 = clamp(x0 + dx, Math.min(GAP, x0), x1 - Math.min(least[0], b.w)); if (edges.includes('e')) x1 = clamp(x1 + dx, x0 + Math.min(least[0], b.w), Math.max(W - GAP, x1));
  if (edges.includes('n')) y0 = clamp(y0 + dy, Math.min(GAP, y0), y1 - Math.min(least[1], b.h)); if (edges.includes('s')) y1 = clamp(y1 + dy, y0 + Math.min(least[1], b.h), Math.max(H - GAP, y1));
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}
/** A box as a distance from the nearer sides of the window. */
export function settled(b: Box, W: number, H: number): Pick<Place, 'side' | 'dx' | 'end' | 'dy'> {
  const r = W - b.x - b.w, u = H - b.y - b.h; return { side: b.x <= r ? 'l' : 'r', dx: Math.round(Math.min(b.x, r)), end: b.y <= u ? 't' : 'b', dy: Math.round(Math.min(b.y, u)) };
}
/** Those distances in a window that may since have shrunk: a panel w by h stays inside it, or if tall enough of it does. */
export const within = (p: Place, w: number, h: number, W: number, H: number) => ({ dx: clamp(p.dx, GAP, Math.max(GAP, W - GAP - w)), dy: clamp(p.dy, GAP, Math.max(GAP, H - GAP - Math.min(h, SHOWS))) });

const STORE = 'lb.panels', INNER = 'button,a,input,select,textarea,label,summary,[contenteditable],[tabindex]';
const read = (): Record<string, Place> => { try { const v = JSON.parse(localStorage.getItem(STORE) ?? '{}'); return v && typeof v === 'object' ? v : {}; } catch { return {}; } };
let places: Record<string, Place> | null = null; const all: { el: HTMLElement; apply: () => void }[] = [];
const kept = () => (places ??= read()), keep = () => { try { localStorage.setItem(STORE, JSON.stringify(kept())); } catch { /* private mode */ } };
/** Whether any panel has been moved or resized. */
export const anyMoved = () => Object.keys(kept()).length > 0;
/** Every panel back where the style sheet has it. */
export function putBack() { places = {}; keep(); for (const f of all) f.apply(); }

export function float(el: HTMLElement, o: FloatOptions) {
  const wide = matchMedia('(min-width:761px)'), least = o.least ?? [240, 130], edges = o.edges ?? 'nesw', key = () => (typeof o.key === 'string' ? o.key : o.key()), inner = o.scroller;
  /** what of the panel's height is not the scrolling part's */ const rest = () => (inner ? el.offsetHeight - inner.offsetHeight : 0);
  const S = el.style, tall = (h: number) => { if (inner) inner.style.maxHeight = `${Math.max(40, h - rest())}px`; else S.maxHeight = `${h}px`; };
  const clear = () => { for (const k of ['left', 'right', 'top', 'bottom', 'width', 'maxHeight'] as const) S[k] = ''; if (inner) inner.style.maxHeight = ''; el.removeAttribute('data-moved'); };
  let held = false;
  const apply = () => {
    if (held) return; const p = kept()[key()]; if (!p || !wide.matches) { if (el.hasAttribute('data-moved')) clear(); return; } if (el.hidden) return;
    const W = innerWidth, H = innerHeight; el.setAttribute('data-moved', ''); S.width = p.w && !el.classList.contains('shut') ? `${Math.min(p.w, W - 2 * GAP)}px` : ''; tall(Math.min(p.h ?? Infinity, H - 2 * GAP));
    const at = within(p, el.offsetWidth, el.offsetHeight, W, H); S.left = p.side === 'l' ? `${at.dx}px` : 'auto'; S.right = p.side === 'r' ? `${at.dx}px` : 'auto'; S.top = p.end === 't' ? `${at.dy}px` : 'auto'; S.bottom = p.end === 'b' ? `${at.dy}px` : 'auto';
    tall(Math.min(p.h ?? Infinity, H - GAP - at.dy));   // what it shows may grow, but not past the window's far side
  };
  /** The sides under a point, '' for the top it is moved by, or null for neither. */
  const grip = (e: PointerEvent | MouseEvent, touch = false): string | null => {
    if (!wide.matches) return null; const r = el.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, k = touch ? 12 : 5, c = k * 3; let s = '';
    const near = { n: y, s: r.height - y, w: x, e: r.width - x } as Record<string, number>, on = (d: string, by: number) => !!d && edges.includes(d) && near[d] < by;
    // a corner is taken from further in, for it is rounded
    const nc = on('n', c) ? 'n' : on('s', c) ? 's' : '', wc = on('w', c) ? 'w' : on('e', c) ? 'e' : ''; if (edges.includes('e') && near.e < 20 && near.s < 20) return edges.includes('s') ? 'se' : 'e';   // the mark there (style.css)
    s = nc && wc ? nc + wc : on(nc, k) ? nc : on(wc, k) ? wc : '';
    if (s) return s; const t = e.target as Element, i = t.closest(INNER); if (i && el.contains(i) && !(o.handle && i.matches(o.handle))) return null;
    return y < (o.top ?? Infinity) && x < el.clientWidth ? '' : null;
  };
  const cursor = (g: string | null) => (g === null ? '' : g === '' ? 'grab' : g === 'n' || g === 's' ? 'ns-resize' : g === 'e' || g === 'w' ? 'ew-resize' : g === 'ne' || g === 'sw' ? 'nesw-resize' : 'nwse-resize');
  const hint = (c: string) => { S.cursor = c; if (o.handle) (el.querySelector(o.handle) as HTMLElement).style.cursor = c; };
  const front = () => { const i = all.findIndex((f) => f.el === el); all.push(...all.splice(i, 1)); all.forEach((f, n) => { f.el.style.zIndex = String(2 + n); }); };

  el.addEventListener('pointermove', (e) => { if (!held && !e.buttons) hint(cursor(grip(e))); });
  el.addEventListener('pointerleave', () => { if (!held) hint(''); });
  // a finger on the top or an edge moves the panel; elsewhere it scrolls it
  el.addEventListener('touchstart', (e) => { const t = e.touches[0]; if (e.cancelable && e.touches.length === 1 && grip({ clientX: t.clientX, clientY: t.clientY, target: e.target } as unknown as MouseEvent, true) !== null && !(e.target as Element).closest(INNER)) e.preventDefault(); }, { passive: false });
  el.addEventListener('pointerdown', (e) => {
    front(); if (e.button || held) return; const g = grip(e, e.pointerType === 'touch'); if (g === null) return;
    const r = el.getBoundingClientRect(), b0: Box = { x: r.left, y: r.top, w: r.width, h: r.height }, X = e.clientX, Y = e.clientY, id = e.pointerId, name = key(), was = kept()[name], high = /[ns]/.test(g), broad = /[ew]/.test(g); let b = b0, going = false;
    document.body.classList.add('pulling');
    const move = (q: PointerEvent) => {
      if (q.pointerId !== id) return; if (!going) { if (Math.hypot(q.clientX - X, q.clientY - Y) < 4) return; going = held = true; try { el.setPointerCapture(id); } catch { /* the pointer has gone */ } hint(g ? cursor(g) : 'grabbing'); el.setAttribute('data-moved', ''); S.right = S.bottom = 'auto'; }
      b = pulled(b0, g, q.clientX - X, q.clientY - Y, innerWidth, innerHeight, least); if (broad || was?.w) S.width = `${b.w}px`; tall(high ? b.h : g ? b0.h : Math.min(was?.h ?? Infinity, innerHeight - GAP - b.y));
      // it grows no taller than what it holds: pulled up by its top, it keeps its foot where it was
      S.left = `${b.x}px`; S.top = `${g.includes('n') ? b.y + b.h - Math.min(b.h, el.offsetHeight) : b.y}px`;
    };
    const end = (q: PointerEvent) => {
      if (q.pointerId !== id) return; removeEventListener('pointermove', move); removeEventListener('pointerup', end); removeEventListener('pointercancel', end); document.body.classList.remove('pulling'); if (!going) return;
      held = false; hint(''); const part = inner ?? el, cut = !high && part.scrollHeight > part.clientHeight + 1, n = el.getBoundingClientRect(), w = broad ? Math.round(b.w) : was?.w, h = high ? Math.round(b.h) : was?.h;
      kept()[name] = { ...settled({ x: n.left, y: n.top, w: n.width, h: n.height }, innerWidth, innerHeight), /* cut short by the window's foot: its top stays */ ...(cut && n.bottom > innerHeight - GAP - 2 ? { end: 't' as const, dy: Math.round(n.top) } : {}), ...(w ? { w } : {}), ...(h ? { h } : {}) }; keep(); apply();
      // the click that ends a drag is no press of the button it began on
      const eat = (c: Event) => { c.stopPropagation(); c.preventDefault(); }; addEventListener('click', eat, { capture: true, once: true }); setTimeout(() => removeEventListener('click', eat, true), 0);
    };
    addEventListener('pointermove', move); addEventListener('pointerup', end); addEventListener('pointercancel', end);
  });
  el.addEventListener('dblclick', (e) => { if (grip(e) === null || !kept()[key()]) return; delete kept()[key()]; keep(); apply(); });
  el.setAttribute('data-float', edges); all.push({ el, apply }); new MutationObserver(apply).observe(el, { attributes: true, attributeFilter: ['class', 'hidden'] }); addEventListener('resize', apply); wide.addEventListener('change', apply); apply();
}
