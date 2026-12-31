/** Fetches and decodes tiles off the main thread. */
import { decodeTile } from './codec.ts';
import { laneLines } from './car-plan.ts';
import { CITY } from '../../../shared/city.ts';
const post = postMessage as unknown as (m: unknown, t?: Transferable[]) => void;
onmessage = async (e: MessageEvent<{ id: number; url: string }>) => {
  const { id, url } = e.data;
  try { const r = await fetch(url); if (!r.ok) throw new Error(String(r.status)); const { head, s } = decodeTile(await r.arrayBuffer()); let bytes = 0; const t = Object.values(s).map((a: any) => { bytes += a.byteLength; return a.buffer as ArrayBuffer; });
    // a ground tile's lanes, for the cars near the camera (cars.ts)
    const roads = [[s.op, s.oa, s.oi], [s.sp, s.sa, s.si]].filter((m) => m[0]) as Parameters<typeof laneLines>[0], lanes = /\/g\/[^/]*$/.test(url) && roads.length ? laneLines(roads, CITY.drive === 'left') : undefined; if (lanes) t.push(lanes.p.buffer as ArrayBuffer, lanes.l.buffer as ArrayBuffer);
    post({ id, head, s, bytes, lanes }, t); }
  catch (err) { post({ id, error: String(err) }); }
};
