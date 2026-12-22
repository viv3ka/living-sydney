import { readFileSync, readdirSync } from 'node:fs';
import { expect, it } from 'vitest';
import { STOREYS } from '../web/src/engine/glass.ts';

it('every tower whose storeys are known has glass of that colour in its model', () => {
  const dir = new URL('../tools/bake/cities/', import.meta.url), models = readdirSync(dir).filter((f) => f.startsWith('sydney_')).map((f) => readFileSync(new URL(f, dir), 'utf8').toLowerCase());
  for (const [colour, [storey, , window]] of Object.entries(STOREYS)) { expect(models.some((m) => m.includes(`'#${colour}'`)), colour).toBe(true); expect(storey).toBeGreaterThan(2.5); expect(storey).toBeLessThan(5); expect(window).toBeLessThan(storey); }
});
