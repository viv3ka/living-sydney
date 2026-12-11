# Spike: from OpenStreetMap streets to good roads

You are orchestrating a spike in the Living Sydney repository (`/Users/viveka/living-sydney`). The goal is a technique for
turning OpenStreetMap street data into roads that look built rather than assembled: continuous surfaces, no patches, no
seams, no slabs, correct at bridges, ramps, dual carriageways and junctions. This is a spike. Find the technique, prove it on
a fixed set of hard places, measure it, and recommend it. Do not ship it.

## Who you work for, and the rules

- Viveka judges by looking. Show her sheets (before/after renders from fixed cameras) and wait for her verdict before anything
  that changes the live look. Do not deploy, push to GitHub or upload to the release. Commit only to your own branches.
- Pace over polish: once the headline figures stop moving, freeze, show her, and keep an after-spike list.
- Data must be CC BY-SA compatible or freer: no NC, no ND, nothing unlicensed. Code you borrow or link must suit the
  repository's MIT licence (Apache-2.0, MIT and BSD are fine; check each).
- Use they/them for anyone whose pronouns you don't know; Viveka is "her" in this repository's notes.

## How to work

- You orchestrate; workstreams do the building. Each workstream gets its own worktree cut from `sydney` (new worktrees
  default to `main`, which is Boston, so pass `sydney` as the source branch), a narrow brief, and a definition of done.
  Two writers never touch the same files.
- The bake is Python in `tools/bake/` (run with `.geo/venv/bin/python`); the client is TypeScript/three.js in `web/src/engine/`.
- A worktree needs the bake inputs: clone them with `cp -cR` (APFS clone, no extra disk) from
  `/Users/viveka/living-sydney/.claude/worktrees/deploy-sydney-live-1ecdbe/.geo` into the worktree's `.geo`. Clone
  `node_modules` from the main checkout the same way.
- The live city is `release/living-sydney-city-f586bac4ce.tar` in the main checkout; untar it into
  `web/public/sydney/city` to serve it locally.
- Bake only the tiles you need: `tools/look/bake_tiles.py OUT TX0 TX1 TY0 TY1` loads the city with the working tree's bake
  (about 40 s) and writes those 1 km ground tiles, encoded, into `OUT/g/`. Copy them over the served city's `g/` and render.
  A full Sydney bake takes about 4 minutes. Any full rebake from a commit after 0d76b03 writes walking tiles, which must not
  go live; don't plan one.
- Render headless with `tools/look/shoot.mjs OUT HASH...`, not in the in-app browser, which throttles to about 1 fps. It
  drives Playwright's Chromium with the real GPU and takes one shot per camera. Serve the city first with
  `npx vite --config web/vite.config.ts --port 5231 --strictPort` (`PORT` picks another). The camera is the URL hash
  `x,z,dist,azimuth,tilt` (x metres east of the origin, z metres south). `T` fixes the clock: 2026-12-12T02:30:00Z (the
  default) is 1:30 pm in Sydney, 2026-12-11T14:00:00Z is 1 am.
- Both scripts, and the before/after sheet `docs/road-continuity-before-after.png`, are on branch
  `claude/roadway-continuity-fragmentation-15a410`; merge or cherry-pick them into your worktrees.

## What the bake does now, and why it looks bad

Read `tools/bake/bake.py` (`ground_tile`, `ribbon`, `profile`, `settle`, `untagged_decks`, the deck sections),
`tools/bake/junctions.py`, `tools/bake/conform.py`, `tools/bake/traced.py`, `docs/INTERSECTIONS.md`, and the ground
shader in `web/src/engine/ground.ts`.

- Every OSM way is drawn on its own as a ribbon: a centreline, one width guessed from `lanes` × a per-class lane width
  (the mapped `width` only now and then), round or square ends. Nothing joins a way to the next one along the same road,
  so widths, centre lines and kerbs jump at every OSM split.
- On the ground, ribbons are overlays laid on the ground's triangles and drawn in painter's order (sidewalk casings, paths,
  junction surfaces, carriageways, paint, rails). Overlap is hidden by order, not resolved.
- Bridges are a separate depth-tested "structure" mesh. Sydney has no LiDAR, so a deck's height is a guess, profiled way by
  way, then reconciled at shared nodes. Each deck way gets its own kerb casing, skirt, 0.75 m parapets and piers.
- Dual carriageways and parallel ramps are separate ways whose guessed widths overlap or leave gaps. On the Harbour
  Bridge's approaches three carriageways sit within 12 m of each other.
- Junctions are separate polygons (junctions.py) with roads cut back to them. At night they are lit at one flat level while
  the roads beside them are lit in lamp pools whose spacing restarts on every way, so junctions and way joins show as
  patches and steps.
- Short bridges (under 40 m) are drawn straight between their ends. Where the ground model fills the cutting under them,
  they lie on the road as slabs.

The unmerged branch `claude/roadway-continuity-fragmentation-15a410` (cut from `sydney` 8aa1f1a) patches some of this inside the current
approach. Side-by-side
deck ways share one height and are stepped 3 cm apart with no parapets between them. Bridges lying on the ground are drawn
as ordinary roads over what they cross. Kerbs match and parapets taper. It helps, and she still calls the result "fairly
terrible". Treat it as the baseline to beat, not the direction.

## The spike

1. **Survey (short).** How do others turn OSM into lane-level road geometry? Look at least at:
   - osm2streets (A/B Street, Apache-2.0): lane-level street geometry and intersection polygons from OSM.
   - Streets GL and OSM2World.
   - The OSM tagging that carries the geometry: `placement`, `width`, `width:lanes`, `lanes:forward`/`backward`,
     `turn:lanes`, `sidewalk*`, `cycleway*`, `area:highway`, `layer`, `bridge`, `bridge:structure`, `man_made=bridge`
     outlines.

   Measure how much of that tagging Sydney and Melbourne actually carry, from `.geo/<city>/osm/layers.pkl`
   (`tools/bake/osm_extract.py` keeps a subset; extend it if you need more). For each source, say what it gives, its
   licence, and whether it would run in this bake (Python, or a binary we can call).
2. **Candidates.** Pick two or three techniques and prototype each on the test places below. The kind of difference worth
   testing:
   - A road network before any drawing: chains of ways merged through degree-2 nodes with the same name and class;
     dual carriageways paired; each piece carrying a lane model (count, widths, placement, transitions where lanes
     change).
   - The road surface as one planar area: carriageways, junctions and medians unioned and triangulated once, per structure
     level, instead of overlapping ribbons. Markings painted from the lane model on top.
   - Decks as structures, not ways: one deck per bridge or viaduct from the network (and `man_made=bridge` outlines where
     mapped), its height profiled along the whole chain, its parapets on its outer edges only.
   - Lighting that doesn't restart at every way: lamp positions from the network or from world position.
   - Whether to use osm2streets directly, port its ideas, or neither.
3. **Measure.** Build automatic checks that count what she sees, so progress isn't only by eye:
   - road surface overlapping at different heights
   - gaps between carriageways that meet
   - jumps in width, centre line or height at way joins
   - slabs and parapets at ground level
   - tile size and bake time against the live pins

   Run each candidate on the test places, and then across all of Sydney if it is cheap.
4. **Sheets.** For each test place, render the live city, the baseline branch and each candidate from the same cameras, by day
   and at 1 am. Put them in a sheet she can compare at a glance. Send it to her and wait.
5. **Write-up.** In `docs/ROADS_SPIKE.md` on your branch, write:
   - what you tried and what each technique costs
   - the figures
   - the recommendation, and a production plan for it (workstreams, order, risks, what changes in the client)
   - what stays unsolved without LiDAR or traced geometry

## Test places (Sydney unless said)

- Harbour Bridge north approach, Milsons Point: deck ways side by side and merging. Camera `#270,-2490,160,200,50`,
  `#300,-2420,170,300,45`.
- Munro Street over the railway, Waverton: a short bridge the ground model doesn't see. `#-740,-2700,90,92,50`,
  `#-758,-2714,248,92,44`.
- Eastern Distributor over Cowper Wharf Roadway, Woolloomooloo (around x 830, north 0): a viaduct guessed down to the
  ground.
- Western Motorway over Reservoir Road and over Brabham Drive (around x −28990, north 7300, and x −31390, north 7520).
- A dual carriageway with a median and turning lanes, a roundabout, a CBD grid junction with slip lanes, and a motorway
  merge. Find these yourself from layers.pkl and name them in the write-up.
- Springwood: the traced junction (`tools/bake/traces/`). Any new technique must keep traced junctions exact.
- Melbourne: the Power Street ramps over CityLink in Southbank (`BAKE_BOX=-37.86,144.88,-37.79,144.99`). Overpasses
  broke there once; `tests/city.test.ts` guards them.

## Done means

- `docs/ROADS_SPIKE.md` and the prototypes are on your branch, committed.
- The sheets are with Viveka.
- Your report names one recommended technique, its figures against the baseline, and the decisions only she can make.
- The bake's tests (`.geo/venv/bin/python -m unittest discover -s tools/bake/tests`) and `npx vitest run` pass on any branch
  you leave behind.
