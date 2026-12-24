import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';

const read = (f: string) => readFileSync(new URL('../' + f, import.meta.url), 'utf8');
describe('what the server knows of the page', () => {
  it('names the same defaults for the switches it writes preloads for as the page does', () => {
    const page = /const PAGE = (\{[^}]*\})/.exec(read('server/src/main.ts'))![1], tiles = read('web/src/engine/tiles.ts'), names = [...page.matchAll(/(\w+): (true|false)/g)];
    expect(names.map((m) => m[1])).toEqual(['start', 'metav', 'brotli', 'coarseLand']); for (const [, k, v] of names) expect(tiles).toContain(`flag('${k}', ${v},`);
  });
  it('finds the line it replaces in the page', () => expect(read('web/index.html')).toContain('<link rel="preload" href="city/meta.json" as="fetch" crossorigin>'));
});
