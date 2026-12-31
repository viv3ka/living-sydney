import { fileURLToPath } from 'node:url';
import { build, type Rollup } from 'vite';
import { expect, it } from 'vitest';

/** The dev server gives every module the page's plugins; a build gives a worker only its own (web/vite.config.ts). */
it('builds a page whose scripts, its workers too, read no file and no environment', async () => {
  const out = await build({ configFile: fileURLToPath(new URL('../web/vite.config.ts', import.meta.url)), logLevel: 'silent', build: { write: false } }) as Rollup.RollupOutput;
  const text = (f: Rollup.RollupOutput['output'][number]) => (f.type === 'chunk' ? f.code : String(f.source instanceof Uint8Array ? Buffer.from(f.source) : f.source));
  const scripts = out.output.filter((f) => f.fileName.endsWith('.js'));
  expect(scripts.some((f) => /worker/.test(f.fileName))).toBe(true);
  for (const f of scripts) expect(/readFileSync|process\.env\.CITY/.test(text(f)), f.fileName).toBe(false);
}, 120_000);
