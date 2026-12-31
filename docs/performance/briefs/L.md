# L. Loading (port 8822)

Files: `web/src/main.ts` (start-up order; leave workstream M's marked hooks), `web/index.html`; in `web/src/engine/tiles.ts`
only `init`, `want`, `pump`, `decode` and the scheduling in `update` (B owns `build` and `geom`; do not change which levels
make the final picture, only the order things arrive); `web/src/engine/tile.worker.ts` (fetching and scheduling; B owns
`codec.ts`); in `server/src/main.ts` the `file` function and static delivery; `deploy/Caddyfile*`; chunking in
`web/vite.config.ts`.

The audit (verify each): the first frame waits on four fetches made one after another in `City.init` (`meta.json`, 401 KB
gzip, fetched `no-cache`; `height.bin`, 4.9 MB; `shore.bin`; the tree table), and `height.bin` is decoded and converted to
half floats cell by cell on the main thread (6 million cells in Sydney). `main.ts` calls `en.start()` only after all of it.
About 40 shader programs compile synchronously on first use; nothing uses `KHR_parallel_shader_compile` or `compileAsync`.
Near tiles are requested before the far (`f`, `l`) tiles are guaranteed. No request is ever aborted. `shapes.json` (6.2 MB of
JSON) is parsed and built into paths on the main thread in `web/src/live/fleet.ts` (workstream C's file: provide a
worker-side helper and name the one call to change). The big JSON goes out as gzip, never Brotli. The origin is HTTP/1.1
behind Caddy with only TCP 80 and 443 published, so no HTTP/3. The entry chunk is about 700 KB.

Measure first: time to first rendered frame, to the loading screen lifting, to first complete view; cold cache; unthrottled
and on a 4G profile; Sydney's opening view and Byron's (`tools/dev/load.mjs` or your own; M's benchmark once merged).

Then, each behind its own switch:
- fetch the start-up files together; decode heights in a worker into the texture's own array and transfer it; start the frame
  loop as soon as sky and sea can draw, so the city arrives into a moving picture (when the loading drawing lifts is a look:
  keep the present rule unless a switch says otherwise);
- coarse first: every far tile in view before any near tile, then near tiles outward from the screen's centre; abort fetches
  no longer wanted; `fetch` priority for what is on screen;
- warm every program behind the loading screen with `compileAsync` (and a first draw with each, if that proves to matter);
  budget geometry uploads per frame by time;
- split the entry chunk so the first frame does not wait on UI code; preload the start-up files;
- server: precompressed Brotli for the large JSON (zstd where offered, if it wins); `meta.json` addressed by version so it
  can be immutable, with a small pointer that is not; what HTTP/3 through Caddy would need (write it up; do not change the
  live deploy).
A change to the order things appear while loading must reach the same final picture; say so in its note and default it off.

First hand-back: baseline load numbers in `docs/performance/L-loading.md`, and the parallel start-up with worker height
decode behind a switch with its measured effect, typecheck and tests passing, committed.
