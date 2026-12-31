import { defineConfig, type Plugin } from 'vite';
import { createReadStream, existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { pageTable } from './src/engine/trait-table.ts';
import { skyline } from './src/skyline.ts';
import { parseLook } from './src/engine/car-look.ts';
import { parseFlood } from './src/engine/flood-look.ts';
const root = fileURLToPath(new URL('.', import.meta.url)), shared = join(root, '../shared/cities');
// The page is built for one city, the one CITY names (sydney when unset): its definition takes the place of
// shared/cities/chosen.ts, which reads the definition at run time on the server, so the page carries its own city and no other.
const id = process.env.CITY || 'sydney', file = join(shared, id + '.json');
if (!/^[a-z][a-z0-9-]*$/.test(id) || !existsSync(file)) throw new Error(`CITY=${id}: there is no shared/cities/${id}.json`);
const city = JSON.parse(readFileSync(file, 'utf8')) as { name: string; region: string; place: string; blurb?: string };
// what a link preview shows is each city's own: its share card and dusk poster (web/media/<id>/), served at media/
const media = join(root, 'media', id);
// the loading screen draws the city's skyline (web/skyline/<id>.svg), and no page is built to wait under another city's
const drawing = join(root, 'skyline', id + '.svg');
if (!existsSync(drawing)) throw new Error(`CITY=${id}: there is no web/skyline/${id}.svg for the loading screen to draw`);
const chosen = join(shared, 'chosen.ts');
const calendar = join(root, '../shared/nature/calendar'), birdsong = join(root, '../shared/nature/birdsong');
const inCalendar = new Set<string>(existsSync(join(calendar, id + '.json')) ? JSON.parse(readFileSync(join(calendar, id + '.json'), 'utf8')).species.map((s: { species: string }) => s.species) : []);
const songs: Record<string, { file: string }> = Object.fromEntries(Object.entries(JSON.parse(readFileSync(join(birdsong, 'songs.json'), 'utf8')) as Record<string, { file: string }>).filter(([k]) => inCalendar.has(k)));
const carLook = join(root, 'src/engine/car-look.json'), floodLook = join(root, 'src/engine/flood-look.json');
const traits = join(root, '../shared/nature/trees.json');
const cityDefinition = (): Plugin => ({
  name: 'city-definition',
  enforce: 'pre',
  load: (path) => (path.split('?')[0] === chosen ? `export const DEFAULT_CITY = 'sydney';\nexport const CITY_ID = ${JSON.stringify(id)};\nexport { default } from ${JSON.stringify(file)};\n` : undefined),
});
// The commit the page is built from, for the benchmark's report: git's, with a + when tracked files differ from it, or, where
// there is no git (the Docker build), the COMMIT environment variable.
const git = (...a: string[]) => execFileSync('git', a, { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
let commit = process.env.COMMIT || 'unknown'; try { commit = git('rev-parse', '--short', 'HEAD') + (git('status', '--porcelain', '--untracked-files=no') ? '+' : ''); } catch { /* no git here */ }
export default defineConfig({
  define: { __COMMIT__: JSON.stringify(commit) },
  root,
  // The page asks for everything relative to its own address (api/…, city/…, media/…, never /api/…), so one build serves
  // at a domain's root or under a path such as /living/sydney/ behind a proxy that strips it. tests/city.test.ts keeps it so.
  base: './',
  publicDir: join(root, 'static'),
  build: { outDir: join(root, '../dist', id), emptyOutDir: true, target: 'es2022', chunkSizeWarningLimit: 1200 },
  server: { port: 5173, host: true, proxy: { '/api': `http://localhost:${process.env.PORT || 8787}` } },
  // a build gives workers none of the page's plugins, and the tile worker reads the city's definition too
  worker: { plugins: () => [cityDefinition()] },
  plugins: [cityDefinition(), {
    // the city's bird calendar (src/ui/calendar.ts), and no other city's; null for a city without one
    name: 'city-calendar',
    enforce: 'pre',
    load: (path) => (path.split('?')[0] === join(calendar, 'chosen.ts') ? (existsSync(join(calendar, id + '.json')) ? `export { default } from ${JSON.stringify(join(calendar, id + '.json'))};\n` : 'export default null;\n') : undefined),
  }, {
    // the songs of the birds in the city's calendar (src/live/birdsong.ts), served at birdsong/; none for a city without a calendar
    name: 'city-birdsong',
    enforce: 'pre',
    load: (path) => (path.split('?')[0] === join(birdsong, 'songs.json') ? JSON.stringify(songs) : undefined),
    generateBundle() { for (const s of Object.values(songs)) this.emitFile({ type: 'asset', fileName: 'birdsong/' + s.file, source: readFileSync(join(birdsong, 'clips', s.file)) }); },
    configureServer(s) {
      const files = new Set(Object.values(songs).map((x) => x.file));
      s.middlewares.use('/birdsong', (req, res, next) => { const f = (req.url ?? '').split('?')[0].slice(1); if (files.has(f)) { res.setHeader('content-type', 'audio/mp4'); createReadStream(join(birdsong, 'clips', f)).pipe(res); } else next(); });
    },
  }, {
    // the trait table without its citations, which the page never shows (src/engine/trait-table.ts)
    name: 'trait-table',
    enforce: 'pre',
    load: (path) => (path.split('?')[0] === traits ? JSON.stringify(pageTable(JSON.parse(readFileSync(traits, 'utf8')))) : undefined),
  }, {
    // the page's title, description and loading text come from the city's definition, the loading drawing from its skyline
    name: 'city-names',
    transformIndexHtml: (html) => {
      const { line, sea } = skyline(readFileSync(drawing, 'utf8'));
      return html.replaceAll('%CITY_NAME%', city.name).replaceAll('%CITY_REGION%', city.region).replaceAll('%CITY_PLACE%', city.place)
        .replaceAll('%CITY_BLURB%', city.blurb ?? 'everything that moves, where it really is.').replaceAll('%CITY_SKYLINE%', line).replaceAll('%CITY_SEA%', sea);
    },
  }, {
    // what the entry asks for by import() as soon as it runs (src/parts.ts, src/city.ts) is named in the page's head, to come with the entry and not after it
    name: 'other-half',
    transformIndexHtml: { order: 'post', handler: (html, ctx) => {
      const out = ctx.bundle ?? {}, want = new Set<string>(), add = (f: string) => { const c = out[f]; if (!c || c.type !== 'chunk' || want.has(f)) return; want.add(f); c.imports.forEach(add); };
      for (const [f, c] of Object.entries(out)) if (c.type === 'chunk' && /\/src\/(parts|city)\.ts$/.test(c.facadeModuleId ?? '')) add(f);
      return [...want].filter((f) => !html.includes(f)).map((f) => ({ tag: 'link', attrs: { rel: 'modulepreload', crossorigin: true, href: './' + f }, injectTo: 'head' as const }));
    } },
  }, {
    name: 'city-media',
    generateBundle() { if (existsSync(media)) for (const f of readdirSync(media)) this.emitFile({ type: 'asset', fileName: 'media/' + f, source: readFileSync(join(media, f)) }); },
    configureServer(s) {
      s.middlewares.use('/media', (req, res, next) => { const p = join(media, (req.url ?? '').split('?')[0]); if (p.startsWith(media) && existsSync(p) && statSync(p).isFile()) createReadStream(p).pipe(res); else next(); });
    },
  }, {
    // the configurators of the cars (?cars, src/ui/car-fit.ts) and of the risen sea (?sea, src/ui/flood-fit.ts) save what they made
    // into the project, from this computer only
    name: 'looks',
    configureServer(s) {
      for (const [at, file, parse] of [['/__car-look', carLook, parseLook], ['/__flood-look', floodLook, parseFlood]] as const) s.middlewares.use(at, (req, res) => {
        const end = (code: number, text: string) => { res.statusCode = code; res.end(text); };
        if (req.method !== 'POST' || !/^(::1|(::ffff:)?127\.0\.0\.1)$/.test(req.socket.remoteAddress ?? '') || req.headers['sec-fetch-site'] !== 'same-origin') return end(403, 'Only a page on this computer can save.');
        let body = ''; req.on('data', (d) => { body += d; if (body.length > 1e5) req.destroy(); });
        req.on('end', () => { try { const look = parse(JSON.parse(body)); writeFileSync(file, JSON.stringify(look, null, 2) + '\n'); end(200, 'saved'); } catch (e) { end(400, (e as Error).message); } });
      });
    },
    // the page that saved it shows it already: reloading would lose the camera and what can be undone
    handleHotUpdate: ({ file }) => (file === carLook || file === floodLook ? [] : undefined),
  }, {
    name: 'city-gz',
    configureServer(s) {
      s.middlewares.use('/city', (req, res, next) => {
        const p = join(root, 'public', id, 'city', (req.url ?? '').split('?')[0]);
        const z = p + '.gz';
        if (existsSync(z)) { res.setHeader('content-encoding', 'gzip'); res.setHeader('content-type', 'application/octet-stream'); createReadStream(z).pipe(res); }
        else if (existsSync(p) && p.includes('.')) { res.setHeader('content-type', p.endsWith('.json') ? 'application/json' : 'application/octet-stream'); createReadStream(p).pipe(res); }
        else { res.statusCode = 404; res.end(); }
      });
    },
  }],
});
