/** Recorded vehicles, as the replays read them, from either kind of recording:
 *
 *  - history (`<city>-history-<date>-<hhmm>.json.gz`): `[{t, rows}]`, a row core/db.ts's FrameRow, every 15 s. No props, no
 *    report time, and a speed of 0 where the feed gives none. Each row becomes the entity the live store would hold as nearly
 *    as it can: a speed only from a source that ever gives one, and as its report time the first frame its place appeared in.
 *  - snapshots (`<city>-snapshots-<date>-<hhmm>.jsonl.gz`): one line a frame, `{"t": ms, "up": [entities]}`, the store's
 *    vehicle entities whole, with their props (stop, status, occupancy where the feed gives them) and report times.
 *
 *  Reads the file and nothing else. */
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import type { Entity } from '../../shared/model.ts';
import type { FrameRow } from '../../server/src/core/db.ts';
import { speedSources } from '../../server/src/movement/arrivals.ts';

export interface Recorded { kind: 'history' | 'snapshots'; frames: { t: number; entities: Entity[] }[]; /** ms between frames, the median */ step: number }

export function loadRecorded(file: string): Recorded {
  const raw = readFileSync(file), text = (file.endsWith('.gz') ? gunzipSync(raw) : raw).toString();
  let kind: Recorded['kind'], frames: Recorded['frames'];
  if (/\.jsonl(\.gz)?$/.test(file)) {
    kind = 'snapshots';
    frames = text.split('\n').filter((l) => l.trim()).map((l) => { const f = JSON.parse(l) as { t: number; up: Entity[] }; return { t: f.t, entities: f.up }; });
  } else {
    kind = 'history';
    const rows: { t: number; rows: FrameRow[] }[] = JSON.parse(text), speeds = speedSources(rows), placed = new Map<string, { lat: number; lon: number; t: number }>();
    frames = rows.map((f) => ({ t: f.t, entities: f.rows.map((r) => {
      const p = placed.get(r[0]); if (!p || p.lat !== r[2] || p.lon !== r[3]) placed.set(r[0], { lat: r[2], lon: r[3], t: f.t });
      const source = r[0].slice(0, r[0].indexOf(':'));
      return { id: r[0], kind: r[1], source, lat: r[2], lon: r[3], alt: r[4] || undefined, heading: r[5] >= 0 ? r[5] : undefined, speed: speeds.has(source) ? r[6] : undefined, label: r[7], t: placed.get(r[0])!.t, basis: 'observed', props: {} } as Entity;
    }) }));
  }
  frames.sort((a, b) => a.t - b.t);
  const gaps = frames.slice(1).map((f, i) => f.t - frames[i].t).sort((a, b) => a - b);
  return { kind, frames, step: gaps[Math.floor(gaps.length / 2)] ?? 15e3 };
}
