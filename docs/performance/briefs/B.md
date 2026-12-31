# B. Bake and format (port 8825)

Files: `tools/bake/*.py` (the cities' rules in `tools/bake/cities/` only to read); `web/src/engine/codec.ts`; in
`web/src/engine/tiles.ts` only `build` and `geom` (L owns `init`, `want`, `pump`, `decode` and the worker's fetching; if the
worker's decode must change, keep the change behind `codec.ts`'s exports).

You bake your own cities, so do not link the orchestrator's `web/public`; make your own. Share the downloads and the Python
environment: `mkdir -p .geo && ln -s /Users/viveka/living-sydney/.geo/dl .geo/dl && ln -s /Users/viveka/living-sydney/.geo/venv .geo/venv`.
Never upgrade or remove anything in that environment; if you need a package (meshoptimizer bindings, `zstandard`), say so
in your report and install only a wheel that adds and changes nothing else. Clone bake caches rather than fetch again, since
the NSW ground server is slow: `cp -c -R <orchestrator worktree>/.geo/byron .geo/byron` once the orchestrator's Byron bake
has finished (its `web/public/byron/city/meta.json` exists; the worktree is
/Users/viveka/living-sydney/.claude/worktrees/graphics-performance-optimization-ee946e), and
`cp -c -R /Users/viveka/living-sydney/.geo/sydney .geo/sydney` for Sydney (check its `bounds` file against
`shared/cities/sydney.json`; a whole Sydney bake wants `data/sydney/transit-shapes.json` from the main checkout and about
13 GB of RAM, so prefer boxes). Develop on small boxes: `BAKE_BOX=south,west,north,east CITY=byron npm run bake`, for
example Byron Bay town (-28.68,153.57,-28.61,153.65) and Sydney's centre. Read `ARCHITECTURE.md` on the bake, `bake.py`,
`lod.py`, `conform.py`, `tree_hook.py`, `ptile.py`, `codec.py`, `compare_city.py`.

The audit (verify each): geometry is concatenated per feature in `Mesh.add` and `BMesh.add`, unwelded, with no index or
vertex-cache ordering. Sydney's `b/0_0` is 301,000 vertices and 466,000 triangles, 9.3 MB raw, drawn again for shadows and
reflections. `conform.py` cuts ground overlays on the 31.25 m height cells and their diagonals, which multiplied triangles:
ground is 257 MB of Sydney's 636 MB, overlays 80% of it. Tree tiles are capped at 5,200 and randomly permuted so any prefix
is an even sample (the page draws a prefix at lower quality), which defeats delta coding: gzip ratio 0.68, 145 MB. The codec
LBT2 is a JSON head, then per-component delta, zigzag and byte planes under gzip -9, decoded in workers.

Measure bytes on disk, decoded bytes, vertices, triangles and decode time for each change, on a Byron box and a Sydney box,
and frame time where it can move.
1. Weld and index building and ground geometry where vertices agree in every attribute the shaders read (the building
   shader takes flat normals from derivatives, so welding by position may be possible: check what `attr` carries); order
   indices for the vertex cache and vertices for fetch (meshoptimizer's algorithms through Python bindings, or a port of
   Forsyth's or Tipsify); order triangles to cut overdraw if it measurably does. The picture must be identical: prove it by
   screenshot difference at fixed views between the old bake and the new.
2. Tree tiles: keep "any prefix is an even sample" while ordering so the planes compress (a few strata, each in Morton
   order, say); aim for half the bytes; check every use of prefixes on the page (`instanceCount`, `uKeep`, `NearTrees`,
   picking) still holds.
3. Ground overlays: merge coplanar neighbours after conforming where the surface is unchanged; report the reduction.
4. Trial meshoptimizer's vertex and index codecs and filters under gzip, Brotli and zstd against LBT2, for size and for
   decode time in the worker (the wasm decoder in the `meshoptimizer` npm package). Recommend; adopt only on a clear win,
   as a new tile version the page tells from the old by the tile's header.
A city baked before your changes must load and draw exactly as it does now: the live Sydney and Melbourne bakes are not
rebaked for this. Run `npm test` and the bake's own tests.

When a change is ready, give the orchestrator the exact command to rebake Byron and how long it takes. First hand-back: the
present format's measurements on both boxes in `docs/performance/B-bake.md`, and item 1 for buildings on the boxes with its
numbers and screenshot proof, tests passing, committed.
