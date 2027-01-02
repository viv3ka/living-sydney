import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { it } from 'vitest';
import ROWS from '../web/src/engine/pictures.json';
import { rowTexels, SHEET, type Row } from '../web/src/engine/pictures.ts';

it('every picture lies on its city’s sheet, and the shader is told where', () => {
  for (const [city, rows] of Object.entries(ROWS) as unknown as [string, Row[]][]) {
    assert.ok(readFileSync(new URL(`../web/static/pictures/${city}.webp`, import.meta.url)).length > 1000);
    assert.ok(rows.length <= 256, 'a row’s number is one byte');
    for (const r of rows) { assert.equal(r.length, 12); assert.ok(r[3] > 0 && r[4] > 0); assert.ok(r[5] >= 0 && r[6] >= 0 && r[5] + r[7] <= SHEET[0] && r[6] + r[8] <= SHEET[1]); }
    const t = rowTexels(rows); assert.equal(t.length, rows.length * 12); assert.equal(t[1], Math.fround(-rows[0][1]));
  }
});
