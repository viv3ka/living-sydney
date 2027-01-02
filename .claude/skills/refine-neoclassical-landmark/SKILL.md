---
name: refine-neoclassical-landmark
description: Refinement pass for a hand-built landmark of dressed or rock-faced stone or old brick in the Living Sydney / Living Melbourne map, chiefly neoclassical buildings (porticos, colonnades, rusticated basements, cornices, pediments) and also Gothic and Tudor revival masonry, which is where the rules were learned. Use it after model-landmark or build-landmark has given a measured model, whenever the user asks to refine, improve or "perfect" a stone or classical building, or says stone looks like a thin facade, stuck on, not bonded at the corners, scattered, square, flat or tiled; that a colonnade, frame or quoin looks tacked on; that crenellations, friezes, shields, arms or carving are wrong; or asks about stone coursing, bonding, brick bond, stone or brick paint, bump or surface texture on a landmark. Covers coursing from one list of beds, stones as solids that turn corners, dressings let into the wall, mouldings and battlements, the surface paints the app draws for stone and brick, carving, and the checks.
---

# Refining a neoclassical or other masonry landmark

Read `model-landmark` first: its checks (`levels.py`, `planes.py`, the camera) are this pass's checks too. This skill is what was
learned about stone and old brick at Trinity College, Parkville, in January 2027, on Gothic and Tudor revival buildings of sandstone,
bluestone and red brick. The masonry rules carry to a classical building unchanged. The section on the orders is general practice and
has not yet been tried on a building here: say so in your report when you rely on it.

Helpers named below are in `tools/bake/cities/trinity/`. Most are nested in their building's function: copy one into your own file
and do not import across buildings.

## What Viveka asks

- **"Treat stone as solid blocks, not a thin facade."**
- **"Observe how stone blocks interlock; the colonnade is integrated, not tacked on."**
- **"The facade is still not bonded with the side walls."** **"The stones are closer together and are bonded on the corners."**
- **"Where walls and facades are bonded, make sure that's maintained rather than making them appear stuck on."**
- **"It's worth tracing the actual shapes of the stones; larger, smaller, irregular and natural, not square."**
- **"Notice the geometric regularity of the diagonals inside the eight pointed windows and match it carefully."** **"Consider imperial
  units."**
- **"Culturally important details like crenellations, friezes, shields etc are important to get right."**

Together: a wall is made of stones, so ask how it was built before how it looks, and draw that. Three of one building's four stone
corrections were a single fault mended in one place each time. After any of these, search the whole model.

## 1. Read the wall before drawing it

Flatten a photograph of each kind of wall through a solved camera (`model-landmark`, `scripts/camera.py`) and read from it, in a table:

- the beds: every course's level, and whether heights repeat (in pairs, in a rhythm, or diminishing upward);
- stone lengths, and how joints break over the course below;
- at a corner, which courses show a long face and which a short one;
- what is flush (frames, quoins, bands in most walls) and what truly projects (strings, sills, hoods, cornices, copings, plinths);
- the finish of each part: rock-faced, dressed, tooled margins round a rock face, vermiculated, smooth render lined as stone;
- the unit. Victorian work is in feet and inches: a pattern that looks irregular in metres is often whole inches.

A rule does not show in perspective. Flatten first, then find the rule, then draw the rule (`ashlar` in hall_parts.py lays courses in
pairs with stones of three lengths, read this way).

## 2. Coursing

- **One list of beds for the whole building**, as `BEDS` and `courses` in behan.py. Every wall, pier, quoin, chimney and return takes
  its joints from it, so courses meet at every corner and a jamb stone is as high as the course it sits in.
- Full courses run the wall's length and are cut to the openings. Stones are not scattered on a flat wall of mortar colour; that was
  passed through several rounds by a session with the correction open in front of it.
- Joints are tight. Stand a stone 0.01 to 0.06 m proud of its mortar bed, not more: at 0.03 to 0.11 m the edges glinted in the app.
- Give each wall and course its own seed (`start` in leeper.py, `seed` in behan.py), so a new door does not reshuffle every stone
  after it.
- Rubble and random work is traced from a photograph at about 200 pixels to the metre (`natural` in summer_house.py, `rubble` in
  lodges_stone.py), not generated as rectangles.

## 3. Stones are solids

- **A stone is its face tapering to a point inside the wall**: 6 triangles, a corner stone 8 (`face` and `angle` in behan.py; `shard`
  does the same for a traced outline). A closed box costs 12 and shows nothing more: one building went from 148,000 triangles to
  93,500 with no change its builder could see. Keep the point no deeper than 0.5 m, or it survives into the middle distance.
- **A corner stone is one block**, long on one face and short on the other, by turns up the corner: `masonry(wrap=…)` and `rustic` in
  behan.py, `corner` in leeper.py, `bond` in summer_house.py, `rubble(corners=…)` in lodges_stone.py. Quoins run through the corner.
  Never two facades that meet at an edge.
- **Piers, chimneys, buttresses and columns' pedestals are whole stones right through**, on the building's beds (`stack` in behan.py).
- **Dressings are let into the wall, flush with it.** The wall is cut to the dressing's outline (`parted` in clarkes_masonry.py,
  `fitted` in behan.py); a frame laid over a wall reads as stuck on and puts two colours in one plane.
- **A colonnade, portico or cloister is part of the wall behind.** Its plinth is the building's plinth, its entablature's beds are the
  wall's beds, its responds are bonded into the wall, and its end returns with corner stones.
- Behind the stones stands one plain body near the stone's own colour. Far off it is the wall; a dark one shows through.

## 4. Mouldings, arches and battlements

- A moulding is one profile swept along its path and mitred by construction: `sweep` in clarkes_masonry.py. A cornice is one solid
  through its whole profile, never a stack of slabs.
- An arch is voussoirs on the wall's beds where the building has them, with the keystone it has. For many arches in a wall, blocks
  between and shaped pieces in courses under 0.8 m round each arch hold at every distance (`face` in hall_parts.py).
- A battlement is built stone by stone, each merlon with its coping and the return at its end: `battlement` and `coping` in
  clarkes_masonry.py. Count merlons in a photograph; even spacing says nothing of where a row stops.
- Evenly repeated parts are drawn once and copied by whole grid steps (`build-landmark`).

## 5. The orders (general practice, untried here)

- Find the module: the column's lower diameter. Heights of column, capital, architrave, frieze and cornice are set out in it. Measure
  one diameter from the survey's `relief` or `turned`, then test the building's own proportions against the photograph before drawing.
- A shaft is one lofted solid with its entasis, its base and capital each one profile. Count the flutes in a photograph.
- An engaged column or pilaster is half in the wall, and its capital and base mouldings return into the wall.
- The entablature breaks forward over columns only where the building's does. A pediment's raking cornice is the horizontal one's
  profile, mitred.
- A rusticated basement is coursed stones with channelled joints: model the stones on the building's beds with the channel as the
  gap, and check the result at middle distance.

## 6. Carving, arms and lettering

- Identify each carved thing, then find its form at the date you are drawing. The college's arms had no stars before 1964; a tablet on
  one tower proved not to be original. A half-hidden emblem is looked up, not read through glare: a chevron was drawn as a diagonal
  cross.
- Trace it at full size from the best photograph, as one outline (`arms` in behan.py, `octofoil` in leeper.py, `strokes` and `trefoil`
  in chapel_parts.py).
- What no photograph resolves stays a blank stone. Record it as open, with the photograph that would settle it.
- Leading, tracery and glazing bars follow a geometric rule. Find it and draw it.

## 7. The surface the app draws

The app gives stone and brick their surface in the shader, with a bump that tilts the light: no triangles and no image. Import the
paints by name from `cities/painted.py`; `hewn`, `worn` and `laid` in hall_parts.py show how to give one with the softened colour.

| Paint | For |
|---|---|
| `ROUGH` (22) | rock-faced, split and rubble stone: the light broken across each face |
| `DRESSED` (27) | dressed stone left to the weather: fine grain, faint bedding, grey stains. Frames, tracery, quoins, copings, strings, porches, plinths, chimneys, columns |
| `ENGLISHBRICK` (28) | old brick, 230 by 85 mm, a course of stretchers and a course of headers, pale lime joints |
| `GARDENBRICK` (29) | the same brick, three courses of stretchers to one of headers |
| `BRICK`, `ROCKBRICK`, `LONGBRICK`, `MIXEDBRICK`, `SPLITBLOCK` | newer brick and block: see `refine-modern-landmark` |

- **Neither stone paint draws a joint.** The stones stay modelled, solid and bonded; the paint gives only their faces.
- **The brick paints draw courses, joints and relief** on a flat upright wall. Model no brick joint: modelled joints glint like
  corrugated iron, and random shades run into boards. Courses are level from 0 m AHD and the pattern is measured on the map's own
  axis, so pieces of one wall keep one pattern, and courses do not start at a sill.
- Give the colour the whole wall has from far off. The joints are allowed for; the pattern fades to that colour where a course is a
  pixel.
- Brick paint is only for laid brick in a flat wall. Arches, sloping courses, moulded bands, copings and sills stay plain `DARK`.
  Arch bricks read well with every other one a shade darker (`rays` in bishops_parts.py).
- New sawn stone is cleaner than `DRESSED`: judge by a photograph. Render, slate, concrete, timber and metal take neither.
- Stone and brick stand in the dark at night.
- The previews do not show the surface. Judge it in the app, in full sun, in raking sun and in shade.

## 8. Check

`model-landmark`'s checks, and for stone especially:

- `levels.py` at full size: tapering stones whose points run deep leave shards; arched walls go blank; a greyer wall at middle
  distance means the body behind is the wrong colour.
- `planes.py`: mortar against stone in one plane on a return, stone against glass round a light, a frame laid on a wall.
- In the app close up: courses meeting at each corner, long and short by turns; no pale line of glinting edges on a shaded wall; no
  streaks on brick in sun.
- A close photograph beside the same view in the app, for every kind of wall.

## What went wrong before

- Stone drawn as a thin skin on each face, meeting at an edge: sent back four times on one building.
- Stones scattered on a mortar-coloured wall instead of laid in full courses.
- Frames and quoins laid over the wall and standing proud of it.
- Rubble drawn as squares.
- Closed boxes for every stone: 133,000 triangles on one building, half of them unseen.
- Joints tinted on slabs to suggest stones: they streaked a front that photographs show as one even plane.
- A shield carved where no photograph resolved the carving.
