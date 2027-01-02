# Performance plan

Faster loading, steadier frames and lower frame times on every kind of hardware, with the picture kept or improved.
Written 24 December 2026 on `claude/graphics-performance-optimization-ee946e`, cut from `sydney` at 2cee060. This file is
the plan of record: the orchestrating session updates it as results come in, and each workstream writes its findings under
`docs/performance/`.

## How we work

- **Viveka judges** how it looks and how it runs on her devices, and chooses among options. **Sessions judge** only whether
  a change is correct (the same picture where the same picture is meant, no errors, tests pass) and effective (the benchmark's
  numbers move). No session tunes a look by its own taste; where a change alters the picture it is offered as an option.
- **Every change sits behind a switch** (`web/src/engine/flags.ts`, `?perf=name`), so old and new can be compared on one
  page, on one device, seconds apart. A change that alters nothing visible and wins on the benchmark may default on; one that
  alters the picture defaults off until she chooses. `?perf=none` is always the page as it was before this work.
- **Byron is the test bed.** `shared/cities/byron.json`, baked from the Queensland border (28.16° S) as far south (29.12° S)
  and west (153.07° E) of Byron Bay as the border is north: about 107 km by 64 km, the size of Sydney's map, with Wollumbin's
  1,157 m of relief, rainforest, cane flats, estuaries and small towns. It is served at `allthethings.wiki/living/byron/` from
  this branch by `deploy/test/push.sh living-sydney byron`, as its own compose project beside the live cities, whose code it
  never touches. It is not a live city: no pin in `deploy/cities/`, no link from the front page, and `^tfnsw` adapters off
  so it spends none of the transport key's quota.
- **What Byron cannot show**: towers, dense traffic, trains, the harbour's ships. The benchmark therefore takes a synthetic
  load (`?bench` with a fleet of N simulated vehicles) and the measuring tools also run against Sydney's baked city locally.
  A change that wins on Byron is checked on Sydney's city before it is proposed for the live sites.
- **Nothing here reaches Sydney or Melbourne** until she asks for it. Merges go into this branch only; no pushes.

## What the code does now (audit, 24 December)

Loading
- The first frame waits on four fetches made one after another: `meta.json` (401 KB gzip, 1.15 MB of JSON listing 22,000
  tile coordinates), `height.bin` (4.9 MB), `shore.bin`, then the tree table; `height.bin` is decoded and converted to half
  floats cell by cell on the main thread (6 million cells in Sydney). `main.ts` starts the frame loop only after all of it.
- About 40 shader programs compile and link synchronously on first use. Nothing uses `KHR_parallel_shader_compile`.
- Tiles are gzip -9 over delta-coded byte planes (`codec.py`, LBT2), up to 10 requests in flight, 3 decode workers. Near
  tiles are asked for before far ones are guaranteed, so a first view can show holes rather than coarse ground.
- Geometry is concatenated per feature: unwelded, with no index or vertex-cache ordering. Sydney's CBD building tile is
  466,000 triangles and 9.3 MB raw; ground overlays cut on the 31 m height cells are 80% of ground bytes (257 MB of 636 MB).
  Tree tiles are randomly permuted and so compress to only 0.68 (145 MB).
- The origin is Node HTTP/1.1 behind Caddy with no HTTP/3 port; the big JSON goes out as gzip, never Brotli or zstd;
  `shapes.json` (6.2 MB) is parsed and built into paths on the main thread.

GPU
- Every lit fragment pays 7 rotated shadow taps and 3 cloud-noise taps; traffic pixels pay twice.
- The scene target is RGBA16F with 4x MSAA and 32-bit depth at up to 4.2 million pixels; the shadow target carries an unused
  RGBA8 colour attachment (64 MB at 4096²); the reflection target is allocated on tiers that never use it.
- 13 full-screen passes a frame (15 with ambient occlusion), each a whole `renderer.render` call; the 11-pass bloom chain
  runs on every tier, including those where its result is multiplied by zero.
- Water costs about 35 texture taps a fragment; tree fragments use alpha to coverage with discards and the full shadow filter.
- Tile visibility is one sphere test per tile; nothing orders opaque tiles front to back; level of detail is by distance.

CPU
- `Fleet.update` walks every track before culling and re-uploads every batch's buffers each frame.
- People: up to 32 draws for each near tile, each forcing a full uniform upload.
- 45 DOM labels have their transforms rewritten every frame; several per-frame allocations in `sky()`, `World.update`,
  `Pools.update`, `NearTrees`.
- The quality controller reads only smoothed frame time against a 60 Hz target, and has no measure of where the time goes.

## What the research says (sources in docs/performance/research.md)

Worth doing here: an in-app benchmark flight with a copyable report; coarse-first loading with stale requests aborted;
shader warm-up with `compileAsync` behind the loading screen and per-frame upload budgets; meshoptimizer's vertex-cache and
overdraw ordering and a trial of its codecs against LBT2 (2 to 4x over quantised data, ~1 GB/s decode in wasm); precompressed
Brotli or zstd for JSON; MSAA by tier, since WebGL 2 resolves leave tile memory on phones; half-resolution ambient occlusion
with a depth-aware upsample; FSR 1 (EASU and RCAS) in place of the present sharpen; a quality controller driven by measured
budgets, the display's real refresh rate and a fill-rate probe; rendering less often when nothing moves; level of detail by
screen-space error; impostors for far trees.

Not worth doing now: Draco (10 to 50x slower decode); `WebGPURenderer` (no `ShaderMaterial`, and slower on many-mesh scenes
at r183); `BatchedMesh` (regressions reported; we draw hundreds of meshes, not tens of thousands) unless the benchmark shows
draw calls are the limit; a depth prepass on phones (Arm advises against it); hi-Z occlusion; rendering in a worker.

## Workstreams

Each is one Opus session in its own worktree cut from this branch, owning the files named and no others. A session that
needs a change outside its files asks the orchestrator. Each writes `docs/performance/<letter>-<name>.md`: what it measured
before and after (benchmark reports, both cities where it can), each switch it added and what it changes, and what it tried
that did not help.

### Wave 1 (started together)

**M. Measure.** Files: new `web/src/engine/bench.ts`, `web/src/ui/bench.ts`, `tools/dev/bench.mjs`; small hooks in
`engine.ts` (`frame`, `start`) and `main.ts`.
- `?bench` flies a fixed route through the city's `views` with the clock, weather and random seeds pinned and the live feeds
  replaced by a seeded synthetic fleet (`?bench=fleet:2000`), waits at each stop until the view is complete, and records per
  frame: CPU time in `update` and in `render`, GPU time where `EXT_disjoint_timer_query_webgl2` exists, draw calls, triangles,
  internal resolution and tier (the controller locked unless `?bench=auto`).
- It records loading: time to first frame, to first complete view, bytes and requests by tile kind, shader compile time,
  longest main-thread task.
- It ends on a panel she can read on a phone: frame time p50, p95, p99 and worst for each stop and overall, load times, the
  device line (`diag()`), the commit, the city version and the switches in force, with one button to copy it as text and one
  to post it to `api/bench`, which appends it to a file in the server's data volume (so results from her devices collect
  without copying by hand). A `?perf` picker lists every declared switch as a checkbox and reloads with the choice.
- `tools/dev/bench.mjs` runs the same flight in headed Chromium against two builds and prints the difference; it also checks
  that a run with a switch on and off gives the same picture where that is claimed (screenshot difference at fixed stops).
- First result: the baseline for Byron and for Sydney's city, written to `docs/performance/baseline.md`.

**L. Loading.** Files: `web/src/main.ts`, `web/index.html`, `tiles.ts` (`init`, `want`, `pump`, `decode`),
`tile.worker.ts` (fetching and scheduling, not the codec), `server/src/main.ts` (`file`), `deploy/Caddyfile*`.
- Fetch `meta.json`, `height.bin`, `shore.bin` and the tree table together; decode heights in a worker straight to the
  half-float texture; start the frame loop as soon as the sky and sea can draw, so the city arrives into a moving picture.
- Coarse first: all far tiles in view before any near tile, then near tiles outward from the screen's centre; abort
  requests for tiles no longer wanted (`AbortController`), `fetch` priority high for what is on screen.
- Warm every program with `compileAsync` behind the loading screen; cap geometry upload per frame by time.
- Parse and build `shapes.json` off the main thread; split the entry chunk so the engine's first frame does not wait on UI code.
- Server: Brotli (or zstd where accepted) for the large JSON, precompressed once; check HTTP/3 through Caddy; `meta.json`
  addressed by version so it can be immutable too, with a tiny pointer file that is not.
- Judged by time to first frame and to first complete view, on a cold cache, at full speed and throttled (4G), on both cities.

**P. Pixels.** Files: `post.ts`, `env.ts` (`shadowAt`, `cloudShadow`, `fog`), `engine.ts` (`setShadow`, `reflect`,
`SETTINGS`, `resize`), `water.ts`.
- Free wins first, default on once shown identical: no colour attachment on the shadow target; no reflection target where
  reflections are off; bloom skipped where its weight is zero; the passes drawn as one triangle through a minimal path
  rather than a scene render; `invalidateFramebuffer` after resolves; `R11F_G11F_B10F` where alpha is unused.
- Options for her, each a switch with its cost measured: shadow filter taps by tier (7, 4, hardware 2x2 only) and the
  cloud-shadow noise folded into a low-resolution texture; MSAA by tier against FXAA or SMAA; ambient occlusion at lower
  resolution with a depth-aware upsample; EASU and RCAS in place of the bilinear upscale and CAS, which would let the
  internal resolution fall further for the same apparent sharpness; water with fewer noise taps beyond a distance.
- GPU timings per pass (through M's timer queries) decide the order.

**C. CPU frame.** Files: `web/src/live/*.ts`, `engine/people*.ts`, `engine/figures.ts`, `ui/labels.ts`, `engine/trees.ts`
(`NearTrees` only), `engine/pools.ts`, `engine/sky.ts`.
- Fleet: cull before the expensive work, upload only the instance ranges that changed, update far vehicles less often.
- People: one uniform block per tile rather than a forced full upload per draw; fewer draws per tile.
- Labels: write a transform only when it moved by a pixel; cheaper text shadow as an option.
- Remove per-frame allocations; make `NearTrees` rescans incremental.
- Judged by CPU time per frame on the benchmark's stops with the synthetic fleet at 500, 2,000 and 8,000.

**B. Bake and format.** Files: `tools/bake/*.py` (not the cities' rules), `web/src/engine/codec.ts`, `tiles.ts` (`build`,
`geom` only).
- Weld and index building and ground geometry; order indices for the vertex cache and vertices for fetch
  (meshoptimizer's Python bindings or a port); measure triangles, bytes and frame time before and after.
- Tree tiles: keep the property the random order gives (any prefix is an even sample) while ordering within strata so the
  planes compress; aim for half the bytes.
- Ground overlays: merge coplanar triangles after conforming, where the result is the same surface.
- Trial meshoptimizer's vertex and index codecs under gzip or zstd against LBT2 for size and decode time; adopt only on a
  clear win, as a new tile version the page tells apart from the old (both cities' live bakes stay readable).
- Byron is rebaked for each change that is ready to test; the bake of the live cities is not touched.

### Wave 2 (begun 24 December: Q with the Measure session, D with the Bake session; S and F not begun)

What wave 1 found that sets its scope: on the Mac the GPU is the larger share (Byron, high tier: 12 ms GPU to 3 ms CPU),
far views cost the same on every tier (Sydney's whole region is about 1,260 draws on all four), and the options that shorten
whole frames are pixels and multisampling. Request count has not shown as the limit, so S waits.

- **Q. Quality controller and pacing.** Target the display's measured refresh rate; choose what to give up from measured
  CPU and GPU time rather than frame time alone; a fill-rate probe; render every second frame, or on demand, when the
  camera is still and only distant things move; a thermal-drift guard on phones. Owns `engine.ts` `adapt` and `start`.
- **D. Level of detail.** Tile levels chosen by screen-space error; front-to-back order for opaque tiles; far trees as
  impostors or merged canopy; a mid level for ground; buildings simplified properly at the mid and far levels.
- **S. Streaming format.** If wave 1 shows request count or round trips are the limit: tiles packed into range-read
  archives, or neighbouring tiles batched.
- **F. Fidelity bought back.** Where wave 1 frees time on a tier, options that spend it: longer tree and people draw
  distance, sharper shadows near the eye (a second cascade), reflections on the medium tier, a higher internal resolution.

## Order of deploys to Byron

1. The baseline: Byron as the code is today, with M's benchmark, so every later number has something to stand against.
2. Each workstream's first mergeable piece as it is ready and checked, one deploy each where possible, each with a note of
   which switches to try and what to look for.

## Decisions waiting on her

Listed here as they arise, with the measurements that bear on each.

- **Tree shuffle** (B, 2026-12-24). Tree tiles stored in an order that compresses better: Byron's trees 27.2 MB to 17.9 MB,
  Sydney's 144.9 MB to 74.6 MB. Where the page draws only some of a tile's trees it then picks different ones, spread as evenly.
  It is in the tiles, not a switch: `slim.py <city> shuffle`. Byron runs without it.
- **Shadow edges** (P). `?perf=shadowTaps:4` or `:1` (0.25 and 0.75 ms of a 5 ms scene on mini at 4800x2700), `shadowIgn`.
- **Cloud shadow from one texture** (P). `?perf=cloudTile`: no sure gain measured; loses the finest mottling.
- **Bloom levels** (P). `?perf=bloomLevels:4` or `:3`: 0.2 to 0.4 ms in the bloom passes, none seen in whole frames on the Mac.
- **Vehicles out of view** (C). `?perf=fleetCull:8`: a vehicle turning as it comes into view can start up to 7 m out of place.
- **Loading order** (L). `?perf=start,early,hold,coarse`: whether each goes on by default, after L's re-timing with C's fix.
- **Multisampling** (P). `?perf=msaa:2`, `msaa:0`, `msaa:0,fxaa`: on medium 0.8 to 1.2 ms off a whole frame on the Mac, the first
  pixel option to show there; edges step, thin lines break, FXAA blurs small detail. Shimmer in motion unjudged.
- **Ambient occlusion** (P). `?perf=aoTaps:6`, `aoTaps:4`, `aoRes:4`: at most 0.5 ms at 6400x3600, nothing measurable at medium's size.
- **Loading defaults** (L, re-timed). `start,early,coarse` lift no later anywhere and show the same final picture: L recommends on.
  `hold` halves Sydney's lift at full speed (1.49 to 0.74 s) but names, people and routes come after the first view.
- **Brotli for tiles** (B measured, L to build). 11 to 12% off a city's download, twice the unpack time, nearly twice the disk.
- **Pixel budget and upscaling** (P). `?perf=maxPx:2`, `1.5`, `1` (0.6 to 1.3 ms off a frame on medium; softer, thin lines break);
  `fsr` costs 0.3 ms alone and is worth having only if it makes a lower `maxPx` acceptable.
- **Smaller light targets** (P). `?perf=smallFloat:2`: 65 MB of 201 on medium, 0.2 to 0.4 ms; slightly darker and yellower, sky may band.
- **Brotli in city releases** (L). The server sends Brotli tiles when the files are there (9 to 10% less to download); packing
  them into a release's tar nearly doubles it.
- **Rain's dark dashes** (P found). A fault in the page as it is; the fix will sit behind a switch for her to compare.
- **Whole-region level** (D). `?perf=region:2`: distant 16 km squares as one coarse mesh each; Greater Sydney 1,262 draws to 106
  and 7.9 to 2.5 ms of CPU on high (B's figures). Streets fainter by day, roads even lines by night, airfield lights gone.
  Pictures in docs/performance/detail.
- **Rain fix** (P). `?perf=rainClamp` removes the dark dashes; pictures in docs/performance/rain-clamp.jpg.
- **Distant water** (P). `?perf=waterFar:4`, `waterSkip`: no saving on the Mac; delete unless a phone shows one.
- **HTTP/3** (L). The live Caddy advertises it and cannot serve it (port 443 is open for TCP only). Turn it on (all cities
  offline a few seconds) or stop advertising: docs/performance/L-http3.md. Changes the live setup, so hers.
- **Coarse heights first** (L). `?perf=coarseLand`: a sixteenth of the land's heights first. On 4G the drawing lifts at 7.7 s
  for 11.4 in Sydney and 4.5 for 7.0 at Byron; with `start,early,hold,coarse` too, 6.1 and 3.5 s (L's figures). Needs
  `heights.py` run on a city; only Byron has the files.
- **Quality controller** (M). `?perf=pace,steer` with quality on automatic: holds the frame rate by giving up, in turn, the
  merged region, then samples, shadow reads and pixels, then trees' near form, then how far the detailed city reaches; `heat` backs off as the device warms.
- **Frames left out when nothing moves** (C). `?perf=rest:30`: for battery and heat; she judges whether it is ever seen.
- **Trees close up** (D). `?perf=treePx`, `treeShadow`, `wholeShadow:5`: up to 0.6 ms each in forest; the nearest trees'
  shadows become rounder patches without limbs (pictures 12 to 14 in docs/performance/detail).
- **Walking files in a city's version** (B found). `codec.seal` does not count `movement.json`, and the walking model's
  `version()` does not count the region or heights files. Left alone: it touches the walking code.
- **Safari and phones** (L). The city draws alike in WebKit's, Firefox's and Chromium's engines on the Mac in all three
  cities; Safari itself and phones are untested by any session.
- **Whole trees out of the picture** (B). `?perf=treeCull`: same picture, up to a third fewer triangles (5.7 to 4.5 million at
  Minyon on high), no CPU time saved; on the Mac only mini at Minyon got faster. Worth on only if a phone shows a gain.
- **Pixel options in one table** (P). docs/performance/P-pixels.md, by tier: `maxPx:1` saves most (1.5 to 3.4 ms), then
  `maxPx:1.5`, `msaa:0`, `shadowTaps:1`; no saving measured from `shadowIgn`, `cloudTile`, `smallFloat:1`, bloom, ambient
  occlusion or water options on the Mac. One Mac, one view; no phone.
- **Picture comparison's own noise** (B found). At Lismore and Sydney Heads two loads of the same page can differ by specks
  of light along streets or finer buildings in a corner; untraced.
- **Reduced meshes of landmarks** (R, 2027-01-02). Chosen: 0.35, on by default; `?perf=detail:0` is off. At 0.35 or 0.7, Melbourne's opening view 13.1 million triangles to 9.8 or 8.9; up to 0.8 ms of 7 on high and 0.7 of 3 on mini, by the Mac.
  Fine gilding and glazing bars thin out far off. docs/performance/R-runs.md, picture 17 in docs/performance/detail.
