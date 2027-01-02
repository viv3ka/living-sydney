---
name: build-landmark
description: The toolkit and commands for hand-built landmark models in the Living Sydney / Living Melbourne map (the files in tools/bake/cities/, e.g. melbourne_forum.py, sydney_qvb.py) - finding a building in the survey data, reading the point cloud with survey.py, the painted-piece toolkit (Frame, Wall, Paint) and the rules the bake imposes, previewing with shot.py, check.py, registering a model, baking a box and looking at it in the app. Read it when model-landmark sends you here, which is where any new landmark, redo or refinement starts, or directly for a small repair to an existing model, such as a missing finial, a wrong colour or a part that is a plain box.
---

# Building a landmark by hand

A landmark is a Python function that returns closed meshes, one for each colour and light, which the bake treats as part of the city's
official 3D model: it hides the footprints beneath, keeps the name for picking, and thins the model with distance. The work is mostly
measurement. A model that is the right size and stands in the right place with plain detail beats a detailed one that is a metre out,
because the neighbours, the roads and the ground around it are all surveyed.

This skill is the toolkit and the commands. For a new landmark, a redo or a refinement, start from `model-landmark`, which holds the
research, the photograph's camera, what the map does to a model at a distance, past versions and the checks before saying done, and
sends you here for the rest. A small repair to an existing model can start here.

Read one finished model before starting, whichever is nearest in kind to yours: `tools/bake/cities/melbourne_forum.py` (a tower, domes,
minarets, two dressed street fronts), `melbourne_station.py` (a long front in bays), `melbourne_arts_centre.py` (lattice and night light),
`sydney_qvb.py` or `sydney_state_theatre.py` (Sydney, drawn with `Plan`). They are dense, and they are the reference for style.

For a face whose detail is painting, lettering, tiles or low carving, and for Chinese building, read `references/painted-and-chinese.md` too.

## Where to work

- In the checkout or worktree that holds the city's bake cache (`.geo/<city>/box-*`) and the bake's Python (`.geo/venv/bin/python`).
  On the development Mac that is a landmarks worktree, not the main checkout: `.claude/worktrees/melbourne-landmarks`, or
  `.claude/worktrees/landmarks` for Sydney. Check `git status` there first: other sessions use these worktrees, so leave alone
  anything you did not write.
- The commands below run from that checkout's root and name this skill's scripts as `.claude/skills/build-landmark/scripts/…`. A
  worktree not yet brought up to main has no such folder: bring it up to main, or name the folder this skill was loaded from.
- A `cd` at the top level of a Bash call moves the whole session. Use absolute paths, or `( cd path && … )`.
- Scratch work (point clouds, pictures) goes in the session scratchpad. Nothing you need to keep goes in `/private/tmp`.
- Run everything with `CITY=<city>` set: the map's frame is the city's, and the modules refuse to load without it.
- Commit only when asked. Release only from a machine that has server access and the production settings; the development Mac has
  neither, so there hand over the steps and don't offer to deploy.

## 1. Find the building in the data

**Melbourne (City of Melbourne's area).** The council's 2023 footprints give every structure as tiers with levels in metres AHD:

```bash
CITY=melbourne .geo/venv/bin/python .claude/skills/build-landmark/scripts/survey.py feet --at LON,LAT --axis 0
```

Take the structure's id (for `HAND_BUILT`, step 6), its plan, and the bearing of its sides. Choose the model's frame from them:
`Frame(lon, lat, axis)` from `cities/classical.py`, with `+a` along a street the building faces and `+b` to its right, heights in m AHD.
Run `feet` again with that `--axis` to read the plan in the frame. Put the origin at the plan's middle.

**Sydney, and outside the council's area.** The outline is OpenStreetMap's or Overture's (in the bake cache), the ground NSW's elevation
model, the roofs NSW's orthophoto (`maps.six.nsw.gov.au … NSW_Imagery`), heights from LiDAR in `.geo/sydney` where it is fetched. Sydney's
models draw with `Plan(lon, lat, bearing, z0)` from `cities/plan.py`: `u` across, `v` along, `z` above the building's own ground.

Three sources disagree more often than not. In order of trust for a height: a point cloud, a published figure for a named point (and say
which point), the footprints' tiers, storeys counted off a photograph. The footprints are routinely short on slender tops: they gave
Flinders Street Station's clock tower 34 m where it is 53, and the Forum's dome 46.5 m AHD where the point cloud has 56.

## 2. Measure it

**The point cloud** (City of Melbourne 3D Point Cloud 2018, CC BY 4.0; tiles `Tile_+0XX_+0YY.las` of 500 m, out of
`CoM_Point_Cloud_2018_LAS.zip` on data.melbourne.vic.gov.au; look for tiles already on disk before fetching, and ask before a large
download). About seven points to the square metre on roofs and walls alike, good to 0.25 m. `scripts/survey.py` does the reading:

```bash
S=.claude/skills/build-landmark/scripts/survey.py; PY=.geo/venv/bin/python; export CITY=melbourne
$PY $S cut    --las <tile or folder> --at LON,LAT --axis DEG --out <scratch>/sv      # the building's points, in the model's frame
$PY $S views  --out <scratch>/sv --box=b0,b1,a0,a1     # plan by height, plan in colour, four elevations, gridded: look at them
$PY $S tops   --out <scratch>/sv --box=b0,b1,a0,a1     # each wall's top every 2 m, the roof on a 4 m grid, the streets' levels
$PY $S turned --out <scratch>/sv --at=b,a --r 4        # a tower, dome or minaret: its radius and width at each level
$PY $S relief --out <scratch>/sv --box=b0,b1,a0,a1     # what stands out of each wall: columns, piers, balconies
```

From these come the wall planes, parapet levels, every tower's stages, where piers and columns stand, the roof's shape, and the ground
at each kerb (streets slope; awnings and shopfronts step with them). The cloud misses thin things (a finial, a flagpole) and sees
nothing under an awning.

**Photographs** give what the survey cannot: the composition of a front, window levels, ornament, colour. Use Wikimedia Commons (open
licences; only measurements are taken, and the files are named in the model's header, not copied). Find the category, then look at
candidates in the browser pane at full size:

- Open `https://commons.wikimedia.org/wiki/Special:FilePath/<File name>?width=3840`. A screenshot only shows the window, so enlarge the
  image in the page and scroll it: with `javascript_tool`, set the `<img>` to `position:absolute; width:3840px; max-width:none`, set
  `overflow:auto` on body and html, then `window.scrollTo(x, y)` and screenshot each region you need.
- Prefer one photograph whose verticals are upright (taken with a shift lens or corrected). In it a level z at distance D from the
  camera is drawn at `y = horizon - f * (z - camera height) / D`: the horizon is the row at the camera's own height, and `f / D` is the
  pixels to a metre at that distance. Fix `f / D` for the nearest corner from two surveyed levels on it (the kerb and a parapet), then
  give every other part its own distance: a face's middle is further than its near corner, a dome's axis further again. Reading the
  Forum's tower faces at the corner's scale put its lanterns and brackets 1.5 to 2 m too low; the point cloud's widths by level
  (`turned`) caught it. Check a photograph's levels against the survey wherever both reach.
- A photograph taken close under a front shows true outlines but squashes heights (the Forum's best one by 0.6). Scale its widths from
  a surveyed length and its heights between two levels the upright photograph gives, each on its own; then an arch traced from it has
  the right proportions.
- Find a square-on photograph of each front for its bays, and one from each end for what the others hide.
- A facade's plan positions come from the survey's `relief`, not from a photograph taken at an angle. Run it in 0.25 m steps over a pier
  to see whether it is square or eight-sided.
- **Trace the outlines that give the building its character**, at full size, before drawing them: an arch's half-profile as a short
  table of (out, up) points, a finial's or a corbel's as (radius, height). A Moorish horseshoe, a keel arch, a cusped head, a Gothic
  two-centred arch and a round one are different shapes, and the outline is what people recognise. Say in the header which photograph
  each came from. melbourne_forum.py's `horseshoe`, `keel`, `cusped`, `HUNG` and `WING` are such tracings.

**Published figures**: the owner's or architect's page, Wikipedia, a heritage register. Registers often refuse automated reading; say so
in the header if the words reached you second hand. Never use Google or Apple 3D, and never open someone else's 3D model of the
building (the 3D Warehouse licence rules out map use): the user's decision is that our own models need no permission, others' need a
licence.

Keep a list as you go of what is surveyed, what is read off photographs (and how well), and what is a guess. It becomes the header.

## 3. Write the model

One file, `tools/bake/cities/<city>_<name>.py`, one function returning `p.models('<Name as people know it>')`. The header docstring says
what the building is (designer, date), describes it in a few lines, lists the sources with what each gave, and ends with what is
estimated and what is left out. Write it plainly; it is the model's provenance.

The toolkit (read `cities/painted.py` and `cities/classical.py` once, they are short):

- `Paint(seen=1.3)`: `p('#hex')` is a mesh for that colour, floodlit at night; `p(c, DARK)` stands in the dark (roofs, lane walls),
  `p(c, LIT)` is lit itself (clock faces, signs, bulbs), `p(c, GLASS)` is window glass with lamplight behind at night, `p(c, CLEAR)` is glass you see through (a thin
  closed box, with something modelled behind it), `p(c, BRICK)`, `p(c, ROCKBRICK)` `p(c, LONGBRICK)`, `p(c, ENGLISHBRICK)`, `p(c, GARDENBRICK)`, `p(c, MIXEDBRICK)`, `p(c, SPLITBLOCK)` and `p(c, FAIENCE)` are brick, block and faience walls whose courses, joints and relief the app draws (never model them; give the colour the wall has from far off, and use plain `DARK` for copings and sills), `p(c, ASHLAR)`, `p(c, FACETED)`, `p(c, DENTILS)`, `p(c, SEAMED)`, `p(c, FLUTED)` `p(c, BLUESTONE)`, `p(c, CHANNELLED)` and `p(c, DENTILS250)` are fine-jointed stone, faceted tiles, a dentil course, seamed zinc, column flutes, rock-faced bluestone, smooth channelled courses and a wider dentil course, drawn the same way; `p(c, ROUGH)` is split-faced stone and `p(c, DRESSED)` dressed stone gone grey with weather (model the stones; the app gives their faces), `p(c, SMOOTH)` a rounded thing lit as its true surface, so that no facet shows (a face; edges sharper than 72 degrees stay), `p(c, LAMPLIT)` stands under lamps that burn by day, `p(c, BEAM)` and `p(c, WASH)` are white steel and pale concrete under coloured
  light at night (the Arts Centre). Import them by name from painted.py: their numbers have moved before. Give colours as
  photographs show them; `seen` converts them. The preview shows paint darker and more saturated than the app does, so judge colour
  in the app.
- `Frame`: `F.block(m, (b0, b1, a0, a1), z0, z1, grow)`, `F.plan(m, ring, z0, z1, taper, about)` for a prism or a tapering one (stack
  them for a dome or a turned finial), `F.extrude(m, polygon, z0, z1)` for a plan with a notch or a hole, `F.wall(b, a, side)` for a
  `Wall` on any face (`'N'` faces `+a`, `'E'` faces `+b`, or degrees clockwise from `+a`).
- `Wall`: `u` to the right of someone facing it, `w` up, `d` out. `W.box(m, u0, u1, w0, w1, d0, d1)` (each pair in rising order, or
  the box is inside out), `W.relief(m, outline, front, back)` raises a shapely outline off the wall, `W.prism(m, ring, w0, w1, taper)`
  for half-rounds and oriels, `W.moved(u, w, d, turn)`; `W.moved(u=x, turn=90).relief(...)` draws a bracket or fin in profile.
- `gon`, `arch`, `window` in classical.py; `pointed` in melbourne_cathedral.py; `_clock` in melbourne_station.py.
- In melbourne_forum.py, worth reusing: `repeat`, `loft` with the nested `turned`, `eight` and `half` (a turned piece, an eight-sided
  one, and half a one on a wall, each one solid through a profile), `twist` (a barley-sugar column), `faceted` (a dome whose faces are
  a lattice's diamonds), `jewel`, `diaper`, the arch outlines, and the nested `belt`, `hung`, `cornice`, `lights`, `loggia`, `balcony`,
  `griffin`, `minaret`.

Rules that exist because of how the city is baked and drawn:

- **Repeated parts must be evenly spaced.** The bake rounds every point to a grid (1/64 m for a hand-built model where the checkout has
  `tools/bake/fine.py`, as main has since 31 December 2026; 1/16 m in an older one), so merlons, balusters, brackets, treads or louvres placed one by one each round differently and come out uneven and
  twisted on a building that is turned to the compass. Draw one, put it on the grid, and copy it by whole grid steps: `repeat` in
  melbourne_forum.py, or `Plan.evenly` / `courses` in cities/plan.py (in the same checkouts as fine.py; bring an older worktree up to main first).
- **Solid steps are one solid** whose sides are each one flat surface (`Plan.flight`), never a block per step.
- **An arc is one extrusion**: an arch ring is `outer.difference(inner)` raised by one `relief`, a curved rail is a `band`. Never a
  fan of wedges or a beam per segment, which leave shards and gaps at the joints.
- **Nothing coplanar in two colours.** Two faces in one plane flicker. Stand a piece at least 0.04 m off the surface behind it on the
  1/64 m grid (0.015 m is one step of it and rounds level), or 0.08 m in an older checkout on the 1/16 m grid, and stop a wall where a tower begins (cut the tower's plan out with `F.extrude`) or the wall
  will bury the tower's detail.
- **`Wall.relief` cannot close an outline with three points in a line.** earcut makes triangles of no area there, relief drops
  them, and walls appear inside the solid. A lattice drawn as one outline, a union of strokes, or a buffered line all do it. Draw
  such a thing as several simple outlines (each lattice line its own strip) and `.simplify(.001)` anything that came from `buffer`.
  The repository's test does not catch this; `scripts/check.py` does.
- **Every solid closed and wound outward.** The water's reflection drops back faces. The helpers do this by construction; for a
  mesh built by hand, finish with `wind_outward`.
- **Finish every part the way it is finished.** A pendant steps in to a drop, a finial is turned through a knob and a neck, a corbel
  is a scroll: never end one in a squared-off block because that is what a box gives. Draw it as a profile and `loft` it (one solid
  for the whole profile; a prism for each step spends half its triangles on the faces between them). The user looks at these closely.
- **Plans too.** An eight-sided pier is eight-sided (`eight`, or `F.plan` with an octagon), half of it in the wall if it is engaged.
- **Figures are bodies, not cut-outs.** A statue is blocked out in the round: a lofted body, limbs, and wings or drapery as slabs
  on their own slant (`W.moved(turn=...)`), as `griffin` does.
- **Weight.** 30,000 to 60,000 triangles for a building of this kind is in line with the others. Spend them on the silhouette (tower,
  dome, parapet line), on outlines, and on what repeats across a front. Parts under about 0.1 m need the finer grid to read: if the worktree has no fine.py,
  bring it up to main before judging them in the app.
- **Colour from the material.** Copper that has weathered is patina, a pale blue-green (`#86b8a6`), not a dark or emerald green; give
  colours as photographs show them in sun and let `Paint(seen=...)` convert them.
- **Night.** Decide what is floodlit, what glows and what is dark from a night photograph if there is one, and say in the header if
  it is a guess.
- Start the body below the lowest kerb (the ground covers the rest) and give the roofs and the unseen sides something plain but
  true to the survey's levels: people fly over.

Order of work that keeps the model checkable: massing first (body, parapet walls, roofs, towers as plain blocks at surveyed levels),
preview, then one front at a time, then the small things.

## 4. Preview and compare

```bash
CITY=melbourne .geo/venv/bin/python .claude/skills/build-landmark/scripts/shot.py cities.<file>:<function> <scratch>/shots/x \
    --frame LON,LAT,AXIS  140,7  165,4,-7.7,-28.1,23.7,3  180,-6,-10.7,-27.75,31.5,5
```

A view is `az,tilt` for the whole model, or `az,tilt,b,a,z,span` to look at a point in the model's own frame with `span` metres filling
the picture: the camera stands `az` degrees east of north of it (180 is from the south). It wraps `tools/dev/model_shot.py`, which
draws paint as stored (darker and more saturated than the app), and shows colours as the app's screen does. Render the same angles as
your photographs, the whole and then each part close up, and put them side by side. Look for: proportions of the stages, outlines that
are generic where the building's are particular, anything buried (a wall drawn over detail), striped patches (two faces in one plane),
parts floating or missing. Fan-shaped shading in an arch is its reveal, not a fault. It takes two seconds; do it after every change
of substance, and send the user a picture when a part they asked about is done.

## 5. Check

```bash
CITY=melbourne .geo/venv/bin/python .claude/skills/build-landmark/scripts/check.py cities.<file>:<function>
```

It lists the pieces, the triangles near, mid and far, the extent, and every solid at fault. Fix every one.

`check.py` and the tests pass a building that is in shards at two kilometres and flickers close up. After any change to a model's
form, a small repair included, also run these two and look at the pictures full size:

```bash
CITY=melbourne .geo/venv/bin/python .claude/skills/model-landmark/scripts/levels.py cities.<file>:<function> <scratch>/lv/x          # as the map draws it from 2 km and 6 km
CITY=melbourne .geo/venv/bin/python .claude/skills/model-landmark/scripts/planes.py cities.<file>:<function> --frame LON,LAT,AXIS   # two paints in one plane, small steps, loose solids
```

## 6. Register it

Melbourne: add the structure's id to `HAND_BUILT` in `cities/melbourne_com.py` (with the comment above it), import and add the function
in `landmarks()` in `cities/melbourne_landmarks.py` (and its docstring's list), add the file to the hand-built list in
`DATA_LICENSES.md`, and extend `tools/bake/tests/test_melbourne_landmarks.py`: the import, `setUpClass`, the closed-and-outward list,
the height-and-place tuple (top, lon, lat, reach in metres), a triangle ceiling a little above today's count, and the `HAND_BUILT` set.

Sydney: add `('<file>', '<function>')` to `HERITAGE` or `MODERN` in `cities/sydney.py`, the file to `DATA_LICENSES.md`, and a test
beside `tools/bake/tests/test_sydney_parramatta.py`.

```bash
CITY=melbourne .geo/venv/bin/python -m unittest discover -s tools/bake/tests -p 'test_melbourne_landmarks.py'
```

## 7. Bake a box and look at it in the app

The preview has no ground, neighbours, fog or night. Bake the worktree's development box (a few minutes) and look:

```bash
export CITY=melbourne BAKE_BOX=-37.86,144.88,-37.79,144.99          # the box the worktree's cache is named for
G=$PWD/.geo/melbourne/box--37.86_144.88_-37.79_144.99; FIN=$PWD/web/public/melbourne/city; OUT=$FIN.new; PY=$PWD/.geo/venv/bin/python
rm -rf "$OUT"; mkdir -p "$OUT"
"$PY" tools/bake/bake.py "$G" "$OUT" && "$PY" tools/bake/shore.py "$G" "$OUT" && echo '{"rail":{},"bus":{}}' > "$OUT/shapes.json" \
  && "$PY" tools/bake/codec.py "$OUT" && "$PY" tools/bake/seats.py "$G" "$OUT" && rm -rf "$FIN.old" && mv "$FIN" "$FIN.old" && mv "$OUT" "$FIN" && rm -rf "$FIN.old"
```

Run it in the background. These are `tools/bake.sh`'s own steps without its downloads; `tools/bake.sh` itself fetches whatever
inputs are missing. If the bake stops on `vicmap: … cells of the map not fetched`, the worktree's cache lacks the aerial trees: link
the main checkout's (`ln -s <main checkout>/.geo/melbourne/misc .geo/melbourne/misc`; `git worktree list` names the main checkout
first). This replaces the worktree's own development city, which is what it is for; to try a change without replacing it, give `OUT`
a scratch folder and stop before the three moves at the end.

Then open the worktree's dev server. Start it with `preview_start` from the main checkout's `.claude/launch.json`, which is not in
the repository: on the development Mac the entry is `melbourne-landmarks`, port 5212, and where there is none add one that runs
`CITY=<city> npx vite --config web/vite.config.ts --port <a free port> --strictPort` in the worktree. If it answers that the folder's
Vite server is already running, use that one's address and only look. Go to the building: the address takes `#x,z,dist,az,tilt` in the map's metres, where `x` is east and `z` is south
of the centre (so `z = -n`; `scripts/check.py` prints where the model is), and `az` is the bearing the camera looks along (315 looks
north-west, from the south-east). After a bake, reload the page (`location.reload()`), and wait for the loading screen to clear.

```js
lb.e.rig.follow = null; lb.e.rig.snap({x: 548, z: 296, dist: 250, az: 318, tilt: 11})   // the camera; the target is on the ground, so step back to see a tower
lb.clock.setLight(21.5)                                                                 // the hour, for night; null goes back to now
document.getElementById('ui').style.opacity = 0; lb.labels.on = false                   // a clean picture
```

A box bake is fogged to flat grey within about 3 km of its northern and southern edges, which can cover the building entirely.
It is not a fault. Clear it in the open page (not in the source), after the tiles have loaded and again after moving far:

```js
lb.e.scene.traverse(o => { for (const m of [].concat(o.material || [])) if (m.fragmentShader?.includes('smoothstep(-200.,3000.,e)')) {
  m.fragmentShader = m.fragmentShader.replace('f=max(f,1.-smoothstep(-200.,3000.,e));', '').replace('f=max(f,1.-smoothstep(-30000.,3000.,east));', ''); m.needsUpdate = true } })
```

Look from the street corner, square on to each front from above the buildings opposite, from a kilometre away, and at night. Check
that the old block is gone from under it, that it meets the ground on a sloping street, that nothing flickers, that repeated parts
are even close up, and that the colour matches the photographs in daylight. Send the user two or three of these pictures.

**In the whole city.** Where the finished city and the inputs it was baked from are both on the machine, `tools/swap-landmark.sh "<Name>"`
puts the model into it in two to five minutes, checked against what was there (docs/CITIES.md, One landmark). It shows the landmark among
all its neighbours without the box's fog, and it is how a changed model reaches the map without a whole bake. It does not
touch the ground, road decks, routes or seats.

## 8. Report

Say what the model is measured from and to what accuracy, what is estimated, and what is left out, in the same words as the header.
Send a picture or two from the app. Leave the changes uncommitted unless asked, and name the files touched.

## What went wrong before, so it need not again

- Arches were drawn as plain pointed arches, pendants ended in square blocks, eight-sided piers were boxes, statues were cut-outs,
  and copper was emerald. Each was sent back. Trace the outline, finish the part, model the plan and the figure, match the material.
- Levels on the tower's faces were read at the scale of its near corner and came out up to 2 m low.
- A star was drawn as eight separate rays, each cut off blunt where it left its panel. It is one outline of sixteen corners whose
  points are each run out to the panel's edge: sharper, truer, and fewer triangles. Draw a motif as the one shape it is.
- A wall's lattice stopped at a flat line under the cornice. On the building its fillets run up into every arch and meet at a point
  there. Set a pattern out from what it meets (here half the cornice's pitch, a crossing in the middle of each arch) and end it
  where its own lines end, not at a box.

- The tower's screens vanished: the body's walls ran through the tower. Cut the tower's plan out of the body.
- A moulding drawn round an opening in a panel shares the panel's outline, so their edge walls lay in one plane in two colours and
  striped. Seat one relief on the other: its back at the other's front, never overlapping in depth along a shared edge.
- A mitred `buffer` threw a long spike at a sharp cusp of a lobed outline. Use `join_style='round', quad_segs=1` for a moulding.
- A bright "block" in a preview was the lit reveal of an opening, not a stray solid. To find what a patch is, list the triangles
  whose middles fall in a small box of the model's frame, with their colour and how far they stand out, before changing anything.
- A lattice as one outline passed the tests and was wrong inside. One strip for each line.
- Flat roofs drawn 0.1 m below their block's top were inside the block. A roof patch sits on top of what it roofs.
- A loop variable named like a helper (`q`) replaced the helper. These files are dense; keep helper names out of loops.
- A value starting with a minus needs an equals sign on the command line: `--box=-18.4,18.8,-27.75,28`.
- The footprints' height for a tower was 10 m short. Trust the point cloud, then a published figure, then the footprints.
