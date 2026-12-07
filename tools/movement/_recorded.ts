/** Recorded vehicles, as the replays read them, from either kind of recording:
 *
 *  - history (`<city>-history-<date>-<hhmm>.json.gz`): `[{t, rows}]`, a row core/db.ts's FrameRow, every 15 s. No props, no
 *    report time, and a speed of 0 where the feed gives none. Each row becomes the entity the live store would hold as nearly
 *    as it can: a speed only from a source that ever gives one, and as its report time the first frame its place appeared in.
 *  - snapshots (`<city>-snapshots-<date>-<hhmm>.jsonl.gz`): one line a frame, `{"t": ms, "up": [entities]}`, the store's
 *    vehicle entities whole, with their props (stop, status, occupancy where the feed gives them) and report times.
 *
 *  `loadRecorded` holds the whole recording; `streamRecorded` reads a frame a line and holds one at a time, as the server's
 *  store does (the history must first be split a frame a line, `splitHistory`, since it is one JSON array).
 *
 *  Reads the file and nothing else. */
import { createReadStream, readFileSync, writeFileSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { createGunzip, gunzipSync, gzipSync } from 'node:zlib';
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
    frames = rows.map((f) => ({ t: f.t, entities: f.rows.map((r) => rowEntity(r, f.t, speeds, placed)) }));
  }
  frames.sort((a, b) => a.t - b.t);
  const gaps = frames.slice(1).map((f, i) => f.t - frames[i].t).sort((a, b) => a - b);
  return { kind, frames, step: gaps[Math.floor(gaps.length / 2)] ?? 15e3 };
}

/** A history row as the entity the live store would hold (see above): `placed` keeps each id's place and since when. */
function rowEntity(r: FrameRow, t: number, speeds: Set<string>, placed: Map<string, { lat: number; lon: number; t: number }>): Entity {
  const p = placed.get(r[0]); if (!p || p.lat !== r[2] || p.lon !== r[3]) placed.set(r[0], { lat: r[2], lon: r[3], t });
  const source = r[0].slice(0, r[0].indexOf(':'));
  return { id: r[0], kind: r[1], source, lat: r[2], lon: r[3], alt: r[4] || undefined, heading: r[5] >= 0 ? r[5] : undefined, speed: speeds.has(source) ? r[6] : undefined, label: r[7], t: placed.get(r[0])!.t, basis: 'observed', props: {} } as Entity;
}

async function* lines(file: string): AsyncGenerator<string> {
  const raw = createReadStream(file), input = file.endsWith('.gz') ? raw.pipe(createGunzip()) : raw;
  for await (const l of createInterface({ input, crlfDelay: Infinity })) if (l.trim()) yield l;
}

/** The frames of a recording a line a frame (`{"t", "up"}` snapshots, or `{"t", "rows"}` history split by `splitHistory`), one
 *  at a time. History rows are made entities as `loadRecorded` makes them, which needs a first pass for the speed sources. */
export async function* streamRecorded(file: string): AsyncGenerator<{ t: number; entities: Entity[] }> {
  let speeds: Set<string> | null = null;
  const placed = new Map<string, { lat: number; lon: number; t: number }>();
  for await (const l of lines(file)) {
    const f = JSON.parse(l) as { t: number; up?: Entity[]; rows?: FrameRow[] };
    if (f.up) { yield { t: f.t, entities: f.up }; continue; }
    if (!speeds) { speeds = new Set(); for await (const m of lines(file)) for (const r of (JSON.parse(m) as { rows: FrameRow[] }).rows ?? []) if (r[6] > 0) speeds.add(r[0].slice(0, r[0].indexOf(':'))); }
    yield { t: f.t, entities: f.rows!.map((r) => rowEntity(r, f.t, speeds!, placed)) };
  }
}

/** Write a history recording a frame a line, for `streamRecorded`. Holds the whole recording: run it without a heap limit. */
export function splitHistory(from: string, to: string) {
  const raw = readFileSync(from), frames = JSON.parse((from.endsWith('.gz') ? gunzipSync(raw) : raw).toString()) as { t: number; rows: FrameRow[] }[];
  writeFileSync(to, gzipSync(frames.map((f) => JSON.stringify(f)).join('\n') + '\n'));
}

