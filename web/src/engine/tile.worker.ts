/** Fetches and decodes tiles off the main thread, and decodes the land's heights (`buf`, height.bin; `grid`, its columns and rows). */
import { decodeTile } from './codec.ts';
import { landHeights } from './heights.ts';
const post = postMessage as unknown as (m: unknown, t?: Transferable[]) => void;
onmessage = async (e: MessageEvent<{ id: number; url: string; buf?: undefined } | { id: number; buf: ArrayBuffer; grid: [number, number] }>) => {
  const { id } = e.data;
  try {
    if (e.data.buf) { const h = landHeights(e.data.buf, ...e.data.grid); post({ id, ...h }, [h.metres.buffer, h.tex.buffer]); return; }
    const r = await fetch(e.data.url); if (!r.ok) throw new Error(String(r.status));
    const { head, s } = decodeTile(await r.arrayBuffer()); let bytes = 0; const t = Object.values(s).map((a: any) => { bytes += a.byteLength; return a.buffer as ArrayBuffer; }); post({ id, head, s, bytes }, t);
  } catch (err) { post({ id, error: String(err) }); }
};
