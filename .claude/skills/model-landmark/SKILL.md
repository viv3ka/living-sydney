---
name: model-landmark
description: Research and model a real building, group of buildings or structure for the Living Sydney / Living Melbourne map, from its history to its place on the years slider. Use this first whenever the user asks to model, research, add, redo, refine or "perfect" a landmark, a campus, a college, a church, a house or any named place; asks what a building looked like in an earlier year, for its past versions, its construction, what stood there before, or for a landmark's own time slider; asks for a dossier or history of a building for modelling; or says a hand-built model is rough, wrong at a distance, flickers, or was called finished too soon. It covers the research dossier, solving a photograph's camera, the model for every distance, past versions that share today's geometry, the years slider's files, and the checks before saying done. It sends you to build-landmark for the toolkit and the bake commands, and to refine-neoclassical-landmark or refine-modern-landmark for the building's kind.
---

# Researching and modelling a landmark, with its past

A landmark here is a Python function that returns closed, painted solids. This skill is the whole job: find out what the building is and
was, measure it, draw it so that it holds at every distance, draw its earlier states from the same geometry, and put them on the years
slider. It was written from the fourteen buildings of Trinity College, Parkville (January 2027), where eighteen sessions each called
their work finished at least once too early.

`build-landmark` holds the toolkit's reference (`Frame`, `Wall`, `Paint`, `survey.py`, `shot.py`, `check.py`), how to register a model
and how to bake a box. Read it for those; this skill does not repeat them. When the building's kind is clear, read its refinement skill
before drawing a wall: `refine-neoclassical-landmark` for dressed stone and classical or Gothic revival masonry,
`refine-modern-landmark` for modern, postmodern and brutalist buildings.

Scripts named below as `scripts/…` are in this skill's folder. Run them from the checkout's root with `CITY=<city>` and the bake's
Python (`.geo/venv/bin/python`).

## The standard

Viveka's words, and what each has come to mean:

- **"These buildings are pretty rough still. They need considerable refinement and more careful analysis."** Draw the building that is
  there. Count and place every opening, chimney and carving in a table before drawing, and work every side, the back as well.
- **"Continue until the model is perfect."** Finished means: compared with a photograph through a solved camera, looked at from two and
  six kilometres, audited for shared planes, and seen in the app by day and at night among its neighbours. Passing `check.py` and the
  tests is not finished.
- **"Look everywhere in the model for this error."** A correction names a kind of fault. Search the whole model for the kind before
  answering.
- **"Culturally important details like crenellations, friezes, shields etc are important to get right."** Find out what each carving
  is and its form at that date, then trace it. What no photograph resolves is left blank, never invented.
- **"Make a model for every version of this building that has existed, aligned."** One function draws every year.
- When her choice differs from the evidence, draw the choice and record the evidence beside it. When you cannot tell which version she
  means, show them side by side and ask.

## The order of work

Scale the job. A small repair to a model that exists (a missing finial, a wrong colour, one window) needs no dossier and no past
versions: go to `build-landmark`, make the change, and run section 5's checks here, since a small change can still break the middle
distance or what the past versions share. Everything else follows the whole order:

1. Research: a dossier of states, sources and what is not known.
2. Measure: survey, drawings, then photographs through solved cameras.
3. A table of everything on each face, then the model, massing first.
4. Past versions, from the same function.
5. The checks, all of them, then the app.
6. The years slider's entry and captions.
7. Report, in the dossier's own words for what is measured, likely and guessed.

## 1. Research

Write a dossier before any geometry: `.geo/<place>/history/<building>/DOSSIER.md` in the main checkout, with the pictures beside it named
`<year>_<source and number>_<what it shows>.jpg`. Ask before downloading pictures or large files unless the user has already said to.

**Where to look, in this order**

1. The standard history of the place, read first and whole. At Trinity every researcher came to Grant's *Perspective of a Century*
   last, and it changed dates, architects and materials already sent out.
2. The architect's drawings. Look in the page's source as well as on the page, and at every drawing there, not the first.
3. Survey plans: the Board of Works detail plans (Melbourne, 1890s) fitted to corners that still stand gave 0.2 to 0.3 m. Say where the
   control points end; a fit is good only inside them.
4. Newspapers of the day (Trove), the institution's own newsletters and magazines, heritage registers.
5. Photograph collections, aerials, films (watch for a drawing held up to the camera), and the edges and reflections of photographs
   taken of the neighbours.
6. OpenStreetMap as it was at an earlier date (Overpass with a date) and the point cloud, for things pulled down since.

**How to read them**

- Search under the name used then ("staff block", "the laboratory"), work outward from the year you suspect, and read the issue after:
  an opening is reported later than the building. An open date has usually meant an unread source, not a lost fact.
- A scanned reader's search can answer "nothing" before it has loaded. Search a word you can see on the page first.
- Date a photograph by its creeper and by what stands behind, before its caption. One college print carried dates twelve years apart.
- **Place a photograph before measuring in it.** Match two fixed features with something already located. "At the back of" is not a
  place: 6,660 triangles of firewood were drawn 70 m from where the picture was taken, and the session held the contradiction in its
  hand (a moulding 3.7 m up in the picture, 5 m on the supposed wall). A measurement that disagrees with the place is the answer.
- Absent from a photograph means absent only where the photograph looks. Project the missing thing into the frame first.
- Darkness shows that light does not get in, not how wide an opening is. Measure both edges before naming it.
- A bright or plain patch is not the simplest shape: pale iron seen from above looks flat whatever its slope. And the nearest known
  building is not always the one in the picture: a chimney, a turret, a roof and a porch were each given to the wrong building.
- Dates differ by what is dated: begun, lived in, opened, the plaque. Say which.
- Two sources that rest on one drawing are one source. Ask what each reading rests on.

**What the dossier holds**

- The states, oldest first, as what was added and what was taken away, each fixed to something that stood throughout.
- Every carved and lettered thing, with its form at each date, in the first pass.
- Each fact marked **measured**, **likely** or **guess**, and the mark kept whenever the fact is copied. For each "likely", what would
  settle it.
- What is still open, and what needs a person (an archive's drawings, a photograph from the street).
- One owner for each lost building, and for each corner where two buildings meet.

When a builder corrects a dossier, tell its author; before building from a dossier, open the picture behind any line that matters.

## 2. Measure

Survey first, as `build-landmark` describes. Then:

- **Scale each drawing by itself**, from the cloud or its own bar. One set's elevations were 0.75% smaller than its plans.
- **Find the setting-out**: the unit (feet and inches, a 400 by 200 block), the module, the grid. Draw on it, and test it on the survey.
  Any brick or block wall is a ruler once its course is known.
- **Draw in the building's own frame**, so the file's numbers are the drawing's.
- **Solve the photograph's camera.** Write 8 to 15 surveyed points, spread over the whole face from ground to roof and end to end, in a
  JSON file; give a level band (a string course, a sill line) as an unknown height shared by two or more points. Then:

  ```bash
  .geo/venv/bin/python <skill>/scripts/camera.py solve points.json --save cam.json   # the fit, then the fit without each point in turn
  .geo/venv/bin/python <skill>/scripts/camera.py lay cam.json 1412,655 a=81.85       # a pixel laid on a wall's plane: b, a, z
  .geo/venv/bin/python <skill>/scripts/camera.py see cam.json -26.05,81.85,45.3      # where a point of the model falls in the picture
  ```

  The script's header gives the file's form. Use `"upright": true` for a picture whose verticals are upright, `"cropped": true` for an
  old print, whose centre is not the negative's. Read each thing on the plane it stands in: glass 0.27 m back, read on the wall's
  plane, came out 0.2 to 0.35 m off. Then draw the model through the same camera beside the photograph; every session that did this
  found its worst faults at once.
- **Then doubt the camera.** A camera fitted to wrong points still fits them well: the hall's windows of 1926 were 1.5 to 2.7 m out
  with residuals of a few pixels. Read the second table `solve` prints. Leave out what you are arguing about. Equal windows should come
  out equal; if they drift along the wall the camera is wrong. Prefer a second photograph to a better fit of the first: one photograph
  is loose along its line of sight (a 5.0 m bay read 5.21), and where three share points, solve them together.
- **The cloud's colours show where an opening is, never what a wall is made of.** Try the search first on a front you know.
- **Roofs**: cut the cloud in slices 1.5 m thick both ways and look at them side by side. Check that the points are this building's.
- **The map's ground is not the survey's.** Round Trinity it lies 0.4 to 1.1 m low. Draw surveyed levels, run walls down to the map,
  and name any invented step in the docstring as removable.

## 3. Model

The rules of `build-landmark` hold. These are added by what the map does with a model at a distance, which no preview shows.

**Build for every distance.** Beyond 2.1 km the map draws the `mid` level and beyond 6.4 km the `far` one (`tools/bake/lod.py`). A solid
of 12 triangles or fewer is kept as built; a larger one is gathered on to a 1.6 m grid (6 m far off) or becomes its box; one thinner
than 0.8 m (4 m far off) is dropped unless it is eight times that long. So:

- A wall is plain boxes round its openings, never one pierced sheet. Cut it on upright lines: boxes that meet on a level line of
  different lengths stand up to 8 mm proud of each other and show a dotted seam.
- Behind the faces stands one plain body, of four-sided solids, in the faces' average colour. Far off it is the building.
- Glass is a plain box at least 0.8 m wide running on behind its frame. A lining is four boards, not a ring.
- A roof is wedges and slabs of 12 triangles or fewer with a solid under each slope. A slope under 4 m wide drops far off.
- Low things on a roof run down out of sight into the storey below, or they go at 4 m.
- A corner left in the middle of a straight edge makes a box 16 triangles, and it melts.
- `buffer` rounds its corners unless told `join_style='mitre'`; one roof paid 588 triangles for that.

**Paint.** Import paints by name from `cities/painted.py`. The app draws the surface of brick, block and stone itself (paints 22 and
24 to 31), so model no brick joint and give the colour the wall has from far off; model stones as solids and let the paint give their
faces. Ask for a surface paint as `getattr(painted, 'ROUGH', DARK)` where a branch may lack it. A city that holds a new paint must be
released with the app's code that knows it.

**Colour.** Average a clean patch of a photograph and compare ratios, red to blue, not brightness. The app's light deepens brick and
stone: Trinity's colours are drawn a third of the way to grey. The preview is no guide to colour, night or flicker.

**Two faces in different colours stand 0.04 m apart or more** on the 1/64 m grid, where 0.015 m is one step and rounds level; 0.08 m
in an older checkout on the 1/16 m grid.

**Long thin triangles streak in sun** on a wall askew to the grid. Cut such walls into blocks, and put panel edges where the grid
falls on the wall's plane.

## 4. Past versions

- **One function with a year.** Today's model takes `year=None`; turn the year into a few named flags at the top (`old = year < COURT`)
  and let each part ask its flag. Or split today's building into parts by what has its own dates, and make each state a list of parts.
- The states live in `<name>_past.py` beside the model: small functions (`def finished(): return clarkes(1903)`), whatever has gone
  entirely drawn there, and `PAST = [(from, to, function, 'what it was'), …]`, oldest first. Its docstring gives each state's evidence
  and writes GUESS in capitals where it is one.
- What survives is the same triangles. Keep every state in one frame. Colours passed as arguments make a late correction quick.
- Check after every change to today's model:

  ```bash
  CITY=melbourne .geo/venv/bin/python <skill>/scripts/past.py cities.<file>:<function> cities.<file>_past
  ```

  A share that falls, or an extent that grows, is a mend that broke something.
- Where nothing of today's building stood, nothing is shared but the frame; say so.

## 5. Check, before saying done

```bash
S=<skill>/scripts; B=.claude/skills/build-landmark/scripts; PY=.geo/venv/bin/python; export CITY=melbourne
$PY $B/check.py  cities.<file>:<function>                                  # solids, triangles near, mid and far
$PY $S/levels.py cities.<file>:<function> <scratch>/lv/x                   # the mid and far levels as pictures: look at them full size
$PY $S/planes.py cities.<file>:<function> --frame LON,LAT,AXIS             # two paints in one plane, small steps, loose solids
$PY $S/past.py   cities.<file>:<function> cities.<file>_past
```

Then the model through a photograph's camera, the tests, and the app by `tools/swap-landmark.sh`, by day and at night, from the street
and from a kilometre, beside its neighbours as they are drawn today. Run `levels.py` on the first drawing and after every mend: eleven
of fourteen buildings were called finished with their middle distance in ruins. To see a coarser level in the app without the distance:
`lb.e.rig.cam.fov = 2.6`, `updateProjectionMatrix()`, stand 1,900 m off, and set `lb.e.city.quality` to .013 (mid) or .002 (far);
reload afterwards.

Gather every fault from every side before swapping again: the swap reads the files when its turn comes. Read a test's result before
committing. A test that has never failed has not been tested: make it fail once on purpose.

## 6. The years slider

A landmark with a history gets a module in `tools/years/` and an entry under `sites` in `shared/history/<city>.json` (eight sites at
most: the shader keeps eight). Read `tools/years/trinity_college.py`, which takes its states from the models' `PAST` and keeps each
triangle once with the years it stood, and `melbourne_station.py`, which orders one building's construction from a panorama.

- The module gives `pieces(level)`: (vertices, faces, (tint, r, g, b), from, to, rises). What is new rises from the ground over the
  year before; a change to something already standing changes at once.
- The entry gives `name` (or `names`, for a group), `model`, `before`, `from`, `to`, a `view`, and `stages`: year, caption, and what
  the drawing rests on ("From a photograph of 1895", "Year estimated", or nothing).
- Captions are read by visitors: say each thing once, plainly, with no disclaimer at the end.
- `CITY=<city> tools/years.sh` writes `city/y/` in half a minute. Run it after any bake or swap and before packing, or the slider
  vanishes. Extend the years test beside `tools/bake/tests/test_years_trinity.py`.

## 7. Working beside other sessions

Read the shared notes before starting and again before saying done. Ask the neighbour's branch what it draws at your boundary; your
copy of the city holds its old version. A thing built with one building belongs in that building's file. Verify the file, then send the
message. Write no new shared code or paint without the user's word.

## What went wrong before

- A pile of firewood was modelled on the wrong plot from a caption.
- A spire stood 1.7 m short while two cameras agreed, because both rested on one drawing.
- Counts were taken from even spacing, and one side mirrored from the other. Even spacing says nothing of where a row stops.
- A proof compared the old shader with the old shader and passed.
- Three sessions committed before reading a failing test.
- A corner where three buildings met belonged to nobody, and two sessions drew in it.
- The map's ground was taken for the survey's, and doors stood half a metre in the air.
