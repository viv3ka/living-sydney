/** Fetches and decodes tiles off the main thread, and decodes the land's heights (`buf`, height.bin; `grid`, its columns and rows; `every`, if it is height4.bin, how coarse; or `url` and `grid`, one square's). */
import { decodeTile, settles } from './codec.ts';
import { laneLines } from './car-plan.ts';
import { HEAVY, MIDDLE, chunksOf, kilometres, layBuildings, reduce, type Chunk, type Laid } from './chunks.ts';
import { CITY } from '../../../shared/city.ts';
import { coarseHeights, landHeights } from './heights.ts';
import { readyShapes } from './shapes.ts';
const post = postMessage as unknown as (m: unknown, t?: Transferable[]) => void;
/** the tiles being fetched, to be stopped if no longer wanted (City.pump) */
const fetching = new Map<number, AbortController>();
/** what is still to do for tiles already sent, a step at a time, and only once the first view is whole and while no tile is on its way: both matter more */
const after = new Map<number, Generator<void, void>>(); let going = false, free = false;
/** A heavy tile's triangles in the order of its chunks, unless they went so, and then its reduced meshes. */
function* finish(id: number, p: Int16Array, solid: Laid['solid'], chunks: Chunk[] | null, near: boolean, detail: boolean): Generator<void, void> {
  if (!chunks) { chunks = chunksOf(p, solid)!; const sent = detail ? solid.slice() : solid; post({ id, more: { solid: sent, chunks }, last: !detail }, [sent.buffer as ArrayBuffer]); yield; }
  if (detail) { const reduced = yield* reduce(p, solid, chunks, near ? 0 : MIDDLE); post({ id, more: { reduced }, last: true }, [reduced.index.buffer as ArrayBuffer, reduced.runs.buffer as ArrayBuffer]); }
}
async function carryOn() {
  if (going || !free) return; going = true;
  try { while (after.size && !fetching.size) { const [id, g] = after.entries().next().value!; if (g.next().done) after.delete(id); await new Promise((ok) => setTimeout(ok)); } }
  catch (err) { console.warn('tiles in pieces:', err); after.clear(); /* they are drawn whole */ } finally { going = false; }
}
onmessage = async (e: MessageEvent<{ id: number; stop: true; free?: boolean } | { id: number; url: string; priority?: RequestPriority; shapes?: boolean; lay?: { kind: string; detail: boolean }; grid?: [number, number]; buf?: undefined; stop?: undefined } | { id: number; buf: ArrayBuffer; grid: [number, number]; every?: number; stop?: undefined }>) => {
  const { id } = e.data; if (e.data.stop) { if (e.data.free) { free = true; void carryOn(); return; } fetching.get(id)?.abort(); after.delete(id); return; }
  try {
    if (e.data.buf) { const h = e.data.every ? coarseHeights(e.data.buf, ...e.data.grid, e.data.every) : landHeights(e.data.buf, ...e.data.grid); post({ id, ...h }, [h.metres.buffer, h.tex.buffer]); return; }
    const stop = new AbortController(); fetching.set(id, stop); const r = await fetch(e.data.url, { priority: e.data.priority, signal: stop.signal }); if (!r.ok) throw new Error(String(r.status));
    if (e.data.grid) { const h = landHeights(await r.arrayBuffer(), ...e.data.grid); post({ id, ...h }, [h.metres.buffer, h.tex.buffer]); return; }
    if (e.data.shapes) { const d = readyShapes(await r.json()), one = Object.values(d.rail)[0]?.lines[0] ?? Object.values(d.bus)[0]?.[0]; post({ id, ...d }, one ? [one.p.buffer as ArrayBuffer] : []); return; }
    const { head, s } = decodeTile(await r.arrayBuffer()); let bytes = 0;
    // a building tile's triangles sorted here, not on the page's own thread
    let laid: Laid | undefined, cells: Record<string, Chunk[] | null> | undefined; const lay = e.data.lay;
    if (lay?.kind === 'b' || lay?.kind === 'm') {
      laid = layBuildings(s as Parameters<typeof layBuildings>[0], s.i, lay.kind === 'b', free); delete s.i;
      if (laid.solid.length / 3 >= HEAVY && (!free || lay.detail)) after.set(id, finish(id, s.p.slice(), laid.solid.slice(), laid.chunks, lay.kind === 'b', lay.detail));
    } else if (lay) { cells = {}; for (const k of ['', 'b', 'w', 'o']) if (s[k + 'p']) cells[k + 'i'] = kilometres(s[k + 'p'], s[k + 'i'], k !== ''); }
    const t = Object.values(s).map((a: any) => { bytes += a.byteLength; return a.buffer as ArrayBuffer; });
    // a ground tile's lanes, for the cars near the camera (cars.ts); not where its heights are put back later (settle), for City.nearLanes reads those
    const roads = [[s.op, s.oa, s.oi], [s.sp, s.sa, s.si]].filter((m) => m[0]) as Parameters<typeof laneLines>[0], lanes = /\/g\/[^/]*$/.test(e.data.url) && roads.length && !settles(head) ? laneLines(roads, CITY.drive === 'left') : undefined; if (lanes) t.push(lanes.p.buffer as ArrayBuffer, lanes.l.buffer as ArrayBuffer);
    if (laid) { bytes += laid.solid.byteLength + (laid.clear?.byteLength ?? 0); t.push(laid.solid.buffer as ArrayBuffer); if (laid.clear) t.push(laid.clear.buffer as ArrayBuffer); }
    post({ id, head, s, bytes, lanes, laid, cells, waits: after.has(id) }, t);
  } catch (err) { post({ id, error: fetching.get(id)?.signal.aborted ? 'stopped' : String(err) }); }
  finally { fetching.delete(id); if (after.size) void carryOn(); }
};
