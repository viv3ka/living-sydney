# C. CPU frame (port 8824)

Files: `web/src/live/*.ts`; `web/src/engine/people.ts`, `people-gl.ts`, `people-plan.ts`, `figures.ts`;
`web/src/ui/labels.ts`; in `web/src/engine/trees.ts` the `NearTrees` class only; `web/src/engine/pools.ts`, `sky.ts`,
`weather.ts`. Not yours: `tiles.ts`, `engine.ts`, `post.ts`, the shaders' lighting, the bake.

The audit (verify each): `Fleet.update` walks every track each frame before culling (path search, `city.height`, lane
lookups for buses, smoothing) and re-uploads `instanceMatrix`, `iTint` and `iState` for every batch every frame; a
40,000-vertex trail buffer is rewritten each frame. `World.update` uploads 6 attributes a frame and allocates a `Map` and a
clone per visible mark. People draw up to 16 mark and 16 shadow meshes for each near tile, and each mesh's `onBeforeRender`
sets `uniformsNeedUpdate = true`, forcing a full uniform upload per draw; `update` allocates per tile per frame.
`ui/labels.ts` writes `style.transform` on up to 45 DOM labels every frame, each with a triple text shadow, and makes 3
`querySelector` calls a frame. `sky()`, `Pools.update` and `NearTrees` allocate per frame; `NearTrees` rescans every tree
in nearby tiles whenever the eye moves 2% of its radius, across 48 instanced meshes.

With no live feeds the fleet is nearly empty. M is building a seeded synthetic fleet (`?bench=fleet:N`); until it is merged
write a small development-only injector of your own (N tracks on Sydney's route shapes, deterministic) and drop it for M's
later. Measure CPU time per frame by section (a Chrome performance profile through Playwright's CDP session finds where time
goes; allocation rate too) at the opening view, street level and the whole-city view, at 500, 2,000 and 8,000 vehicles, on
both cities.

Each behind a switch and shown to draw the same picture (screenshot difference at fixed views with a fixed clock):
- fleet: cull or bucket before the expensive per-track work; upload only what changed or skip hidden batches; far vehicles
  updated less often as an option (not identical: default off);
- people: no forced full uniform upload per draw (per-tile values through a small uniform set or instance attributes), fewer
  draws for each tile, no per-frame allocation;
- labels: write a transform only when it moved a pixel or more, cache the elements the frame looks up; a cheaper text shadow
  as an option (a look: default off);
- remove per-frame allocations in your files; make `NearTrees` rescans incremental or rarer without changing which trees draw.

First hand-back: the CPU profile by section at the three views and fleet sizes in `docs/performance/C-cpu.md`, and the
fleet and people changes behind switches with measured effect, typecheck and tests passing, committed.
