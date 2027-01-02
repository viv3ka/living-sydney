---
name: refine-modern-landmark
description: Refinement pass for a hand-built landmark of modern, postmodern or brutalist architecture in the Living Sydney / Living Melbourne map (roughly 1950 onward - concrete, glass, steel, smooth or long brick, blockwork, cladding, flat roofs, curtain walls). Use it after model-landmark or build-landmark has given a measured model, whenever the user asks to refine, simplify, clean up or "perfect" a modern building, asks for a pass for modernist simplicity, materials, light or angles, or says it has seams, lips, ridges, ledges, stuck-on frames, misaligned edges, too many materials, fussy detail, flat blank brick, wrong glass, or that its built-in lighting, lamps, glow or night look is wrong. Covers finding the setting-out, removing and aligning, the audit of small steps, materials and the brick, block and concrete paints the app draws, glass and rooms, lighting that is part of the building, and holding its form at a distance.
---

# Refining a modern, postmodern or brutalist landmark

Read `model-landmark` first: its checks (`levels.py`, `planes.py`, the camera) are this pass's checks too. This skill is what was
learned on six buildings of Trinity College, Parkville, in January 2027: Jeopardy (1958), Cowan (1965), Evan Burge (1996), Gourlay
(2007), the Gateway (2016) and the Ryall building (2020).

Helpers named below are in `tools/bake/cities/trinity/`. Most are nested in their building's function: copy one into your own file.

## What Viveka asks

- **"Run another pass for modernist and postmodern obsession with simplicity, materials, light, angles. Remove anything that shouldn't
  be there, align surfaces and check extrusions, continuations, material choices."**
- **"Look carefully at the brutalist details: shapes penetrating, seamless edges; don't add seams or ridges where the architect
  carefully avoided them; notice which materials are where."**
- **"This step may be more about removing and aligning than adding. Run the analysis carefully, and re-run it after your
  refinements."** **"Remove any lips, ridges etc that should not be there."**
- **"The building's built in illumination is important."** **"The illumination is on even in daylight, warming the shadows."**

The habit to drop is the Victorian one: hoods, frames and bands each a box stuck on, each leaving a ledge. On these buildings, go
looking for what to take away. The simplicity is the building's, not ours: what looks fussy and is there (double low rails, pipes on
posts, a white strip across glass) stays.

## 1. Find the setting-out before drawing any part

- Solve the walls' angles together, not one by one. Read singly off a plan, the Gateway's walls came out one or two degrees apart;
  solved together it has two grids 22.5 degrees apart, and one line of the second carries a diagonal wall, a metal slip and the
  atrium's end.
- Find the module and the unit: a 9.21 m bay, a 400 by 200 block, 54 courses of 53 mm to a storey. Draw on it. Any brick or block wall
  is a ruler once its course is known.
- **When edges nearly agree, suppose the architect made them agree**, and test that on the survey. Keep a difference only when a
  source shows it.
- **One datum all round.** Every parapet, coping or brick top that is one line on the building is one level in the file. One building
  had three versions of one edge.
- Look for every drawing on the page: the second elevation of one set showed a whole glass atrium the model lacked. Lay the model flat
  over the architect's elevation and blend; it shows 0.1 m in ten seconds.
- Solve a slant, do not copy it. Given a glass wall's lean and its line on the ground, where it cuts the brick follows.

## 2. Remove and align

- **A face is one plane with openings cut in it.** Parts stand side by side in that plane; never a frame over a wall.
- **One material turns into another only on an arris**, or at a joint the building has.
- **An edge is one plane.** A fascia is one slab, not three stacked. Folded cladding flattens at a corner, so two walls meet on an edge.
- **Corners are cut on the line that halves them**: `slab` and `MITRE` in ryall.py. No butt joint shows at a corner the architect
  mitred or wrapped.
- **A balcony, hood or stair that passes through a wall is one fold of its own material through it**, not a box each side.
- **Joints belong to something.** Movement joints sit on window jambs and column lines. One that can be tied to nothing is by eye:
  say so.
- **Fewer materials.** If two paints are one material on the building (metal coping and roof edge), make them one paint.
- **Remove what you made up, and what is true but is not the building**: tones drawn on slabs to suggest joints, slivers of soffit,
  overlapping floors, carving nobody can see.
- Check each extrusion runs its full length, and each thing that continues behind another (a wall behind a screen, a slab through a
  column line) does continue.

**Then measure it.** List every step under 0.16 m between parallel faces and every place two paints share a plane:

```bash
CITY=melbourne .geo/venv/bin/python .claude/skills/model-landmark/scripts/planes.py cities.<file>:<function> --frame LON,LAT,AXIS --step 0.16
```

Find each step in a photograph or take it out. Run it again after the mending. The eye passes most of them: one building called
finished had 171 visible shared planes.

## 3. Materials

The app draws brick and block in the shader, with courses, joints and a bump, on walls that stay one flat plane. This is how brick
reads as brick close up without a groove or a raised course, and it costs no triangles. Import paints by name from
`cities/painted.py`.

| Paint | For |
|---|---|
| `BRICK` (24) | smooth brick of the ordinary size, 240 by 86 mm with its joint |
| `ROCKBRICK` (25) | the same size, rock-faced |
| `LONGBRICK` (26) | long thin brick, 400 by 53 mm, mixed colours, in the bond read from the Ryall building |
| `MIXEDBRICK` (31) | new brick, ordinary size, blue-grey to brown, pale joints |
| `SPLITBLOCK` (30) | split-faced block, 400 by 200 mm, stretcher bond, fine joints |
| `SAWNSTONE` (41) | sawn bluestone in level courses, 914 by 305 mm (3 feet by 1), fine joints, measured on the National Gallery of Victoria. Set walls to whole feet AHD and their edges fall on courses |
| `WASH` (21) | pale concrete by day, whatever colour you give it; the colour is its glow at night |
| `DARK` (17) | everything else that is unlit: off-form and smooth concrete in its own colour, metal, timber, render, copings, sills |

- Give the wall's colour from far off; the joints are allowed for. Courses are level from 0 m AHD, so they do not start at a sill, and
  the pattern is measured on the map's own axis, so a wall in several pieces keeps one pattern.
- Brick paint is for laid brick in a flat upright wall only. Copings, sills, soldier courses and soffits stay `DARK`.
- Never model a brick joint. Projecting brick that the building really has is one box a cell (`projecting` in gateway.py) and is dear:
  several hundred boxes a wall.
- Smooth concrete, render and metal are flat paint. Board marks, tie holes and panel joints are drawn only where a photograph shows
  them reading at the distance people will look from, and never as tones on a flat slab: those streaked.
- Colour: average a clean patch and compare ratios, red to blue. The app's light deepens colour; soften toward grey (Trinity uses
  0.32, Jeopardy's pale brick 0.08, Ryall's dark brick none). Judge in the app.
- Timber soffits in three shades of board, ribs on a metal roof and dark joints between boards did much for few triangles.

## 4. Glass and rooms

- Glass is a plain box at least 0.8 m wide running on behind its frame. Mullions are separate slight pieces in front; a lining is four
  boards.
- `GLASS` lights as a window at night. **What glows at night must be a room**: glass over floor edges, spandrels, parapets and solar
  panels is `DARK` or `CLEAR`, or it lights up.
- A small building's `GLASS` lights all or none. Blinds on some panes (a paler `GLASS`) break it up.
- Behind `CLEAR` glass, model the room: floor, back wall, ceiling, stair, in `LIT` colours that glow. On the Ryall building this did
  more than any outside detail.
- A hand-built tower with glass needs a row of its storey heights in `web/src/engine/glass.ts` to light by room and storey.
- Ground-floor glass runs down into the ground so that it stands over 4 m and survives the far level.

## 5. Light that is part of the building

Decide from dusk and night photographs what the building's own lamps reach.

- **`LAMPLIT` (23)** is for surfaces under lamps that burn by day too: undercrofts, porches, soffits, slits. It keeps the material's
  own colour and adds warm light in proportion to it, at every hour, so brick stays brick and stone stays stone. In sun the addition
  is small; in shade it warms the shadow; at night it is what there is to see by. It fades from 4.5 m to 12 m above the model's base,
  so it suits lamps near the ground, not a lit attic.
- Give it only to faces the lamp reaches, in the daytime colour the material has elsewhere (softened as the rest is), ending on an
  arris. Make the lit face one face of the solid itself, mitred to its neighbours (`lit_face`, `under` in gourlay.py): thin glowing
  plates laid on a surface showed their edges as bright lines.
- Pure white `(255, 255, 255)` in `LAMPLIT` is the lamp itself.
- The light falls on nothing else and casts no shadow. A pool of light on the ground is paving you draw.
- If white walls bleach at night, darken the paint, not the shader.
- A room or hood lit only after dark stays `WASH` or `GLASS`. `LIT` in a warm colour reads as brown paint by day.
- Towers stay dark on their walls at night, floodlit only near the foot; about a third of office glass is lit after hours. A landmark
  must not stand brighter than its neighbours: compare unlit wall surfaces, not averages that lit windows lift.
- The preview shows none of this, and draws `WASH` in its stored glow colour (a black hole by day that is pale concrete in the app).
  Judge light in the app, at noon, at dusk and at night.

## 6. Holding its form at a distance

Modern buildings are large plain solids, and the coarser levels are unkind to pierced sheets and thin planes (`model-landmark`, section 3).

- Cut each wall into plain boxes round its windows (`wall` in gateway.py, `skin` and `column` in cowan.py, `plates` in gourlay.py),
  **on upright lines**: boxes meeting on a level line of different lengths stand up to 8 mm proud and show dotted seams in the app.
- Stand a core of plain four-sided boxes behind each front in the front's average colour. Far off only the core is left.
- Cut roofs and floor plates into four-sided and three-sided pieces, corner to corner, choosing cuts that leave the fewest pieces
  under 4 m wide (`pieces` in gateway.py).
- Plant, screens and rails on a roof run down into the storey below.
- A storey's wall with an extra corner in plan rounds differently from the one under it and leaves a dashed hairline: lap them, or
  make them one piece.
- Keep 0.04 m between faces of different paint. 0.015 m is one grid step and rounds level.

## 7. Check

`model-landmark`'s checks, then for this pass:

- `planes.py --step 0.16`, before and after, with every remaining line accounted for.
- `levels.py` at full size: the building must still be itself as plain blocks.
- In the app by day: no seam, lip or streak on a face that photographs show as one plane; brick reading as brick near to and as one
  colour far off; edges meeting on one line all round.
- In the app at night: only rooms glow; soffits and undercrofts lit as the photographs show; no brighter than the neighbours.
- If you changed a shader to prove nothing else moved, make the proof fail once on purpose. One compared the old shader with itself.

## What went wrong before

- Hoods, frames and bands added as boxes on a concrete building, each leaving a ledge.
- Three versions of one parapet line; walls a degree or two off a grid they share.
- Glass over floors and parapets, and solar panels, glowing at night.
- A drive lit with warm `LIT` paint read as timber decking by day.
- Walls cut level with sills and heads passed every check and showed dotted seams in the app.
- A dark core behind pale skins showed as a ruin from six kilometres.
- "Finished" three times on one building: soffits dark at night, panels glowing, timber too red. All plain at the first look in the
  app, none in previews.
