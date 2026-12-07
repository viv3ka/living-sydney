import { Readable } from 'node:stream';
import { StringDecoder } from 'node:string_decoder';
import { createGunzip } from 'node:zlib';

/**
 * A CSV file read a row at a time, so that a month of an archive (40 to 60 MB of text, 85,000 to 133,000 rows) is never held
 * whole, nor as an array of rows: `core/adapter.ts`'s `csv()` builds every field a character at a time and costs about 8 KB a
 * row, so a month parsed that way outgrows production's heap (workstream Q's review, finding 1). Each row is handed to
 * `onRow` as its fields and forgotten; what the caller keeps is its own affair.
 *
 * The fields `onRow` is given may be slices of a larger string, which V8 keeps alive while a slice is: copy (`flat`) any field
 * kept beyond the call.
 */
export class CsvRows {
  private rest = '';
  private head?: Map<string, number>;
  constructor(private onRow: (fields: string[], col: Map<string, number>) => void) {}

  /** More of the text; rows completed by it are handed on, the last part of a row kept for the next push. */
  push(text: string): void {
    const s = this.rest ? this.rest + text : text;
    let start = 0, q = false;
    for (let i = 0; i < s.length; i++) {
      const c = s.charCodeAt(i);
      // a doubled quote inside a quoted field toggles twice
      if (c === 34) q = !q;
      else if (c === 10 && !q) { this.line(s, start, i); start = i + 1; }
    }
    this.rest = start < s.length ? s.slice(start) : '';
    // a row no file of ours comes near; something is wrong with the file
    if (this.rest.length > 1e6) throw new Error('csv: a row longer than a megabyte');
  }
  end(): void { if (this.rest) this.line(this.rest, 0, this.rest.length); this.rest = ''; }

  private line(s: string, a: number, b: number) {
    if (b > a && s.charCodeAt(b - 1) === 13) b--;
    if (b <= a) return;
    const f = fields(s, a, b);
    if (!this.head) { this.head = new Map(f.map((h, i) => [flat(h.trim().replace(/^﻿/, '')), i])); return; }
    if (f.length === 1 && !f[0]) return;
    this.onRow(f, this.head);
  }
}

/** The fields of the row s[a, b). */
export function fields(s: string, a: number, b: number): string[] {
  const out: string[] = [];
  let i = a;
  for (;;) {
    if (i < b && s.charCodeAt(i) === 34) {
      let from = i + 1, v = '';
      for (;;) {
        const k = s.indexOf('"', from);
        if (k < 0 || k >= b) { v += s.slice(from, b); i = b; break; }
        if (k + 1 < b && s.charCodeAt(k + 1) === 34) { v += s.slice(from, k + 1); from = k + 2; continue; }
        v += s.slice(from, k); i = k + 1; break;
      }
      out.push(v);
      // past the comma after the closing quote, if there is one
      const k = s.indexOf(',', i);
      if (k < 0 || k >= b) return out;
      i = k + 1;
    } else {
      let k = s.indexOf(',', i); if (k < 0 || k > b) k = b;
      out.push(s.slice(i, k));
      if (k >= b) return out;
      i = k + 1;
    }
  }
}

/** A copy of `s` that holds no larger string alive (a slice of 13 characters or more points into the string it came from). */
export const flat = (s: string): string => (s.length < 13 ? s : Buffer.from(s, 'utf8').toString('utf8'));

/**
 * A function to await between pieces of work, which hands the event loop back once `ms` have passed since it last did, so
 * that no stretch of work blocks the server for long on a slower machine than the one that measured it.
 */
export function yielder(ms = 15): () => Promise<void> | void {
  let last = performance.now();
  return () => {
    const t = performance.now(); if (t - last < ms) return;
    return new Promise<void>((done) => setImmediate(() => { last = performance.now(); done(); }));
  };
}

/**
 * Read a CSV, gzipped or not, from `bytes` a chunk at a time, giving each row to `onRow`. Throws once the text passes
 * `maxBytes` (a file that decompresses past it is not the file it claims to be), and hands the event loop back as it goes.
 * A body cut short throws: a gzip by its own end, which gunzip checks; a plain body by its last row, which a whole file ends
 * with a line break (the archive's do; node's fetch hands on a plain body where a host sends the file content-encoded).
 */
export async function readCsv(bytes: Buffer, onRow: (fields: string[], col: Map<string, number>) => void, { maxBytes = 150e6, pause = yielder() } = {}): Promise<void> {
  const rows = new CsvRows(onRow), dec = new StringDecoder('utf8');
  const gz = bytes[0] === 0x1f && bytes[1] === 0x8b;
  const src: AsyncIterable<Buffer> | Iterable<Buffer> = gz ? Readable.from([bytes], { objectMode: false }).pipe(createGunzip({ chunkSize: 64 * 1024 })) : chunks(bytes, 64 * 1024);
  let seen = 0;
  try {
    for await (const chunk of src) {
      seen += chunk.length;
      if (seen > maxBytes) throw new Error(`csv: the file decompresses past ${Math.round(maxBytes / 1e6)} MB`);
      rows.push(dec.write(chunk));
      await pause();
    }
  } finally { if (gz) (src as any).destroy?.(); }
  const rest = dec.end();
  if (!gz && seen && bytes[bytes.length - 1] !== 10) throw new Error('csv: the file ends part way through a row, cut short');
  rows.push(rest); rows.end();
}

function* chunks(b: Buffer, n: number): Generator<Buffer> { for (let i = 0; i < b.length; i += n) yield b.subarray(i, i + n); }
