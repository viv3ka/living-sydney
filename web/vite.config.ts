import { defineConfig } from 'vite';
import { createReadStream, existsSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import city from '../shared/city.json' with { type: 'json' };
const root = fileURLToPath(new URL('.', import.meta.url));
export default defineConfig({
  root,
  // The page asks for everything relative to its own address (api/…, city/…, media/…, never /api/…), so one build serves
  // at a domain's root or under a path such as /living/sydney/ behind a proxy that strips it. tests/city.test.ts keeps it so.
  base: './',
  publicDir: join(root, 'static'),
  build: { outDir: join(root, '../dist'), emptyOutDir: true, target: 'es2022', chunkSizeWarningLimit: 1200 },
  server: { port: 5173, host: true, proxy: { '/api': 'http://localhost:8787' } },
  plugins: [{
    // the page's title, description and loading text come from shared/city.json
    name: 'city-names',
    transformIndexHtml: (html) => html.replaceAll('%CITY_NAME%', city.name).replaceAll('%CITY_REGION%', city.region).replaceAll('%CITY_PLACE%', city.place),
  }, {
    name: 'city-gz',
    configureServer(s) {
      s.middlewares.use('/city', (req, res, next) => {
        const p = join(root, 'public/city', (req.url ?? '').split('?')[0]);
        const z = p + '.gz';
        if (existsSync(z)) { res.setHeader('content-encoding', 'gzip'); res.setHeader('content-type', 'application/octet-stream'); createReadStream(z).pipe(res); }
        else if (existsSync(p) && p.includes('.')) { res.setHeader('content-type', p.endsWith('.json') ? 'application/json' : 'application/octet-stream'); createReadStream(p).pipe(res); }
        else { res.statusCode = 404; res.end(); }
      });
    },
  }],
});
