/**
 * A view as a link, and back. The camera goes in the address's hash, as it always has; everything else that was changed from what
 * a first visit shows goes in its query, and nothing that was not. The time is there only if it was changed: a link made in real
 * time opens in the reader's own. One made at another moment carries that moment to the second and the weather it had, so the
 * light is the same. What a link says is checked before it is used: anyone can write one.
 */
import { MOST_RISE, RANGES, type FloodLook, type Num } from '../engine/flood-look.ts';

export const PREVIEWS = ['spring', 'summer', 'autumn', 'winter', 'snow', 'rain', 'fog'] as const;
export type Preview = (typeof PREVIEWS)[number];
/** Switches that start the other way: what each says is unlike a first visit. */
export const FLAGS = ['underground', 'nonames', 'notrails', 'plain', 'nofocus'] as const;
export type Flag = (typeof FLAGS)[number];
/** The weather the sky is drawn from: each reading's bounds. */
const WX = { cloud: [0, 1], precipMmH: [0, 200], rainMmH: [0, 200], snowMmH: [0, 200], snowDepthM: [0, 10], visibilityM: [0, 100000], windMps: [0, 90], windDir: [0, 360], tempC: [-60, 60] } as const;
export type Wx = Partial<Record<keyof typeof WX, number>> & { wx?: string };
export interface View {
  cam: { x: number; z: number; dist: number; az: number; tilt: number };
  /** the moment the light is of, where it was changed */ light?: number;
  /** the moment being played back, how fast, and whether it was stopped there */ at?: number; speed?: number; paused?: boolean;
  wx?: Wx; preview?: Preview; fireworks?: boolean; sea?: number; /** the year the city is shown in, or the landmark named */ year?: number; landmark?: string; look?: Partial<FloodLook>; /** layers switched from how they start */ layers?: Record<string, boolean>; flags?: Flag[];
}
const short = (v: number, d = 2) => String(+v.toFixed(d));
const stamp = (t: number) => new Date(t).toISOString().replace(/[-:]|\.\d+/g, '');
function unstamp(s: string | null): number | undefined {
  const m = /^(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)(\d\d)Z$/.exec(s ?? ''); if (!m) return; const t = Date.parse(`${m[1]}-${m[2]}-${m[3]}T${m[4]}:${m[5]}:${m[6]}Z`); return Number.isFinite(t) ? t : undefined;
}
/** `base` is the page's own address, without a query or hash. */
export function viewUrl(base: string, v: View): string {
  const q: [string, string][] = [['share', '1']], add = (k: string, x: string | undefined) => { if (x) q.push([k, x]); };
  if (v.light !== undefined) add('light', stamp(v.light)); if (v.at !== undefined) { add('at', stamp(v.at)); add('speed', String(v.speed ?? 1)); if (v.paused) add('paused', '1'); }
  if (v.wx && (v.light !== undefined || v.at !== undefined)) add('wx', [v.wx.wx ? 'wx:' + v.wx.wx : '', ...(Object.keys(WX) as (keyof typeof WX)[]).map((k) => (typeof v.wx![k] === 'number' ? `${k}:${short(v.wx![k]!)}` : ''))].filter(Boolean).join(','));
  add('preview', v.preview); if (v.fireworks) add('fireworks', '1'); if (v.sea) add('sea', short(v.sea)); if (v.year) { add('year', String(v.year)); add('landmark', v.landmark); }
  if (v.sea && v.look) add('look', Object.entries(v.look).map(([k, x]) => `${k}:${typeof x === 'number' ? short(x, 3) : x!.replace('#', '')}`).join(','));
  add('layers', Object.entries(v.layers ?? {}).map(([k, on]) => (on ? '' : '-') + k).join(',')); add('view', v.flags?.join(','));
  const c = v.cam, query = q.map(([k, x]) => `${k}=${encodeURIComponent(x).replace(/%2C/g, ',').replace(/%3A/g, ':')}`).join('&');
  return `${base}?${query}#${short(c.x, 1)},${short(c.z, 1)},${short(c.dist, 1)},${short(((c.az % 360) + 360) % 360)},${short(c.tilt)}`;
}
/** What a shared link's query asks for, less the camera; null for an address that is not one. Whatever makes no sense is passed over. */
export function readView(search: string): Omit<View, 'cam'> | null {
  const q = new URLSearchParams(search); if (q.get('share') !== '1') return null; const v: Omit<View, 'cam'> = {}, list = (k: string) => (q.get(k) ?? '').split(',').filter(Boolean), num = (s: string | null, a: number, b: number) => { const n = s === null || s.trim() === '' ? NaN : Number(s); return n >= a && n <= b ? n : undefined; };
  v.light = unstamp(q.get('light')); v.at = unstamp(q.get('at')); if (v.at !== undefined) { v.speed = num(q.get('speed'), 1, 60) ?? 1; v.paused = q.get('paused') === '1'; }
  if (v.light !== undefined || v.at !== undefined) { const w: Wx = {}; for (const p of list('wx')) { const [k, x] = p.split(':'); if (k === 'wx') { if (/^[a-z-]{1,20}$/.test(x ?? '')) w.wx = x; } else if (Object.hasOwn(WX, k)) { const b = WX[k as keyof typeof WX], n = num(x ?? null, b[0], b[1]); if (n !== undefined) w[k as keyof typeof WX] = n; } } if (Object.keys(w).length) v.wx = w; }
  const p = q.get('preview') as Preview; if (PREVIEWS.includes(p)) v.preview = p; v.fireworks = q.get('fireworks') === '1'; v.sea = num(q.get('sea'), 0, MOST_RISE); v.year = num(q.get('year'), 1700, 2100); if (v.year !== undefined) v.landmark = (q.get('landmark') ?? '').slice(0, 80) || undefined;
  const look: Record<string, string | number> = {}; for (const s of list('look')) { const [k, x] = s.split(':'); if (k === 'shallow' || k === 'deep') { if (/^[0-9a-f]{6}$/i.test(x ?? '')) look[k] = '#' + x.toLowerCase(); } else if (Object.hasOwn(RANGES, k)) { const n = num(x ?? null, ...(RANGES[k as Num] as [number, number])); if (n !== undefined) look[k] = n; } } if (Object.keys(look).length) v.look = look as Partial<FloodLook>;
  v.layers = Object.fromEntries(list('layers').map((s) => (s[0] === '-' ? [s.slice(1), false] : [s, true]))); v.flags = FLAGS.filter((f) => list('view').includes(f)); return v;
}
/** The address once a shared link has been followed: what it asked for has been done, and the page goes its own way from there. */
export function spent(search: string): string { const q = new URLSearchParams(search); for (const k of ['share', 'light', 'at', 'speed', 'paused', 'wx', 'preview', 'fireworks', 'year', 'landmark', 'look', 'layers', 'view']) q.delete(k); const s = q.toString(); return s ? '?' + s : ''; }
