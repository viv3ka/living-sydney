import { readFileSync, readdirSync } from 'node:fs';
import { expect, it } from 'vitest';
import { CLEAR, STOREYS, splitClear } from '../web/src/engine/glass.ts';

it('every tower whose storeys are known has glass of that colour in its model', () => {
  const dir = new URL('../tools/bake/cities/', import.meta.url), models = readdirSync(dir).filter((f) => /^(sydney|melbourne)_/.test(f)).map((f) => readFileSync(new URL(f, dir), 'utf8').toLowerCase());
  for (const [colour, [storey, , window]] of Object.entries(STOREYS)) { expect(models.some((m) => m.includes(`'#${colour}'`)), colour).toBe(true); expect(storey).toBeGreaterThan(2.5); expect(storey).toBeLessThan(5); expect(window).toBeLessThan(storey); }
});

it('clear glass is drawn apart from the solid city, and a tile without any is left alone', () => {
  const a = (...tints: number[]) => Uint8Array.from(tints.flatMap((t) => [1, 2, 3, t])), idx = Uint16Array.from([0, 1, 2, 3, 4, 5, 2, 1, 0]);
  expect(splitClear(a(18, 18, 18, 0, 0, 0), idx)).toBeNull();
  const [solid, clear] = splitClear(a(15, 15, 15, CLEAR, CLEAR, CLEAR), idx)!; expect([...solid]).toEqual([0, 1, 2, 2, 1, 0]); expect([...clear]).toEqual([3, 4, 5]);
});
