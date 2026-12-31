/** Fetches and decodes tiles off the main thread, and decodes the land's heights (`buf`, height.bin; `grid`, its columns and rows; `every`, if it is height4.bin, how coarse; or `url` and `grid`, one square's). */
import { decodeTile, settles } from './codec.ts';
import { laneLines } from './car-plan.ts';
import { CITY } from '../../../shared/city.ts';
import { coarseHeights, landHeights } from './heights.ts';
import { readyShapes } from './shapes.ts';
const post = postMessage as unknown as (m: unknown, t?: Transferable[]) => void;
/** the tiles being fetched, to be stopped if no longer wanted (City.pump) */
const fetching = new Map<number, AbortController>();
onmessage = async (e: MessageEvent<{ id: number; stop: true } | { id: number; url: string; priority?: RequestPriority; shapes?: boolean; grid?: [number, number]; buf?: undefined; stop?: undefined } | { id: number; buf: ArrayBuffer; grid: [number, number]; every?: number; stop?: undefined }>) => {
  const { id } = e.data; if (e.data.stop) { fetching.get(id)?.abort(); return; }
  try {
    if (e.data.buf) { const h = e.data.every ? coarseHeights(e.data.buf, ...e.data.grid, e.data.every) : landHeights(e.data.buf, ...e.data.grid); post({ id, ...h }, [h.metres.buffer, h.tex.buffer]); return; }
    const stop = new AbortController(); fetching.set(id, stop); const r = await fetch(e.data.url, { priority: e.data.priority, signal: stop.signal }); if (!r.ok) throw new Error(String(r.status));
    if (e.data.grid) { const h = landHeights(await r.arrayBuffer(), ...e.data.grid); post({ id, ...h }, [h.metres.buffer, h.tex.buffer]); return; }
    if (e.data.shapes) { const d = readyShapes(await r.json()), one = Object.values(d.rail)[0]?.lines[0] ?? Object.values(d.bus)[0]?.[0]; post({ id, ...d }, one ? [one.p.buffer as ArrayBuffer] : []); return; }
    const { head, s } = decodeTile(await r.arrayBuffer()); let bytes = 0; const t = Object.values(s).map((a: any) => { bytes += a.byteLength; return a.buffer as ArrayBuffer; });
    // a ground tile's lanes, for the cars near the camera (cars.ts); not where its heights are put back later (settle), for City.nearLanes reads those
    const roads = [[s.op, s.oa, s.oi], [s.sp, s.sa, s.si]].filter((m) => m[0]) as Parameters<typeof laneLines>[0], lanes = /\/g\/[^/]*$/.test(e.data.url) && roads.length && !settles(head) ? laneLines(roads, CITY.drive === 'left') : undefined; if (lanes) t.push(lanes.p.buffer as ArrayBuffer, lanes.l.buffer as ArrayBuffer);
    post({ id, head, s, bytes, lanes }, t);
  } catch (err) { post({ id, error: fetching.get(id)?.signal.aborted ? 'stopped' : String(err) }); }
  finally { fetching.delete(id); }
};
