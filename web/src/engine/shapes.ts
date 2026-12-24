/** shapes.json made ready off the main thread (tile.worker.ts; City.shapes): each line's points as Fleet.load leaves them before it makes a Path of
 *  them, spikes out and a bus line's corners rounded, with its kerbside lane. The sums are despike.ts's, called as Fleet.load and Fleet.busLine call them. */
import { along, despike, pick, rounded, spikeless } from '../live/despike.ts';
export interface ReadyLine { p: Float32Array; dir: number; kerb: Float32Array | null }
export interface ReadyShapes { rail: Record<string, { color: string; name: string; type: string; lines: ReadyLine[] }>; bus: Record<string, ReadyLine[]> }
function busLine(l: number[], kerb: number[] | undefined): ReadyLine {
  const n = (l.length - 1) / 3, p = new Float32Array(n * 4); for (let i = 0; i < n; i++) { p[i * 4] = l[1 + i * 3]; p[i * 4 + 1] = l[2 + i * 3]; p[i * 4 + 2] = l[3 + i * 3]; }
  const keep = spikeless(p), q = keep ? pick(p, keep) : p, r = rounded(q); return { p: r.p, dir: l[0], kerb: kerb?.length === n ? along(q, Float32Array.from(keep ? keep.map((i) => kerb[i]) : kerb, (v) => v / 10), r.at) : null };
}
export function readyShapes(d: any): ReadyShapes {
  const rail: ReadyShapes['rail'] = {}, bus: ReadyShapes['bus'] = {};
  for (const [id, r] of Object.entries<any>(d.rail)) rail[id] = { ...r, lines: r.lines.map((l: number[], i: number) => ({ p: r.type === 'ferry' ? Float32Array.from(l) : despike(Float32Array.from(l)), dir: r.dirs?.[i] ?? -1, kerb: null })) };
  for (const [id, ls] of Object.entries<any>(d.bus)) bus[id] = ls.map((l: number[], j: number) => busLine(l, d.kerb?.[id]?.[j]));
  // one buffer for them all, so that one thing crosses to the page and not thousands
  const all = [...Object.values(rail).flatMap((r) => r.lines), ...Object.values(bus).flat()], buf = new Float32Array(all.reduce((n, l) => n + l.p.length + (l.kerb?.length ?? 0), 0)); let o = 0;
  const put = (a: Float32Array) => { buf.set(a, o); const v = buf.subarray(o, o + a.length); o += a.length; return v; }; for (const l of all) { l.p = put(l.p); if (l.kerb) l.kerb = put(l.kerb); }
  return { rail, bus };
}
