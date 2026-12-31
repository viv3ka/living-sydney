# M. Measure (port 8821)

Everything else is judged by what you build, so a first usable `?bench` matters more than completeness.

Files: new `web/src/engine/bench.ts`, `web/src/ui/bench.ts`, `tools/dev/bench.mjs`; a few clearly marked hook lines in
`web/src/engine/engine.ts` (`frame`, `start`) and `web/src/main.ts`; one new route in `server/src/main.ts` (workstream L owns
the `file` function there); the commit injected in `web/vite.config.ts`.

1. `?bench` flies a fixed route through the city's `views` (`shared/city.ts`, so it works in any city) with the clock, weather
   and every random seed pinned and the live feeds replaced by a seeded synthetic fleet (`?bench=fleet:2000`: vehicles on
   route shapes or roads where the city has them, else a deterministic lattice; aircraft and ships if cheap). At each stop it
   waits until the view is complete (`city.pending === 0`), then holds and orbits for a fixed time. The tier is locked
   (`?bench=tier:high`; default the device's guessed tier with the controller off; `?bench=auto` leaves the controller on and
   records what it does).
2. Per frame: CPU time in `city.update` and the `onFrame` callbacks, CPU time in `post.render`, the frame interval, GPU time
   where `EXT_disjoint_timer_query_webgl2` exists (whole frame first; then a small exported `gpuScope(name)` that workstream P
   can wrap passes in), draw calls and triangles from `renderer.info`, internal resolution. Loading: navigation start to first
   rendered frame, to the loading screen lifting, to first complete view; requests and bytes by tile kind (Resource Timing);
   longest main-thread task; shader programs compiled.
3. A report panel at the end, legible on a phone: frame time p50, p95, p99 and worst for each stop and overall, CPU against
   GPU where known, load times, `engine.diag()`, the commit (from `git rev-parse --short HEAD` at build, else the `COMMIT`
   environment variable, since the Docker build has no git: say what `Dockerfile` and `deploy/test/` must pass), the city
   version and `flagsLine()`. One button copies it as text. One posts it as JSON to `api/bench`, which appends a line to
   `bench.jsonl` in the data directory (size-capped, rate-limited like the other routes, a body of a few KB at most, nothing
   echoed); `GET api/bench` returns the lines, so results from Viveka's devices collect on the server.
4. A `?perf` picker (from the report, and at `?perf=?`): every switch in `FLAGS` with its note and a checkbox or value,
   reloading with the chosen `?perf=`.
5. `tools/dev/bench.mjs`: the flight in headed Chromium against one or two URLs, N repeats, medians and the difference; and
   screenshots at each stop under two switch settings with the pixel difference, for workstreams claiming an identical picture.
6. `docs/performance/baseline.md`: this Mac's baseline for Sydney's city and Byron's, each tier, with and without a fleet of
   2,000, saying which numbers are noisy.

First hand-back: items 1 to 3 working on Sydney's city, typecheck and tests passing, committed.
