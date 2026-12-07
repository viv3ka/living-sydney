# Intersections

This report covers what OpenStreetMap tells us about road junctions in Sydney and Melbourne, and how the bake turns that into
the junctions drawn on the map. It also covers how roads are laid on the ground, and the parameters that govern both. The
code is `tools/bake/junctions.py` (the junctions), `tools/bake/conform.py` (laying overlays on the ground) and
`web/src/engine/ground.ts` (drawing them). It went live in both cities on 7 December 2026, with the pins Sydney
`acfe1dcf21` and Melbourne `b83ba1c6b2`. Every figure below was measured on the OpenStreetMap extracts and bakes of that day.

## What OpenStreetMap gives

### A junction is a shared node

OpenStreetMap draws each road as a centreline: a way through a chain of nodes. Two roads meet where their ways share a
node. The bake calls a node a junction when three or more carriageway arms leave it. It matches nodes on a quarter-metre
key, `vkey`. Only carriageways at ground level join junctions: motorways down to service roads, but not bridges, tunnels,
driveways, car-park aisles or drive-throughs. Footpaths are not carriageways.

Three habits of the data shape everything else:

- **A street is many ways.** OpenStreetMap splits a street wherever any tag changes (a name, a speed limit, a lane count),
  not only at junctions. An arm is therefore walked on into the next way when exactly one other way carries on from the
  node. It stops at the next junction, at the street's end, or at `REACH` (80 m).
- **A divided road is two one-way ways.** Where two divided roads cross, OpenStreetMap maps up to four junctions, one on
  each carriageway, joined by short links across the medians. An arm shorter than `LINK` (20 m) that ends at another
  junction is such a link. The ground the links enclose (a tram reserve, a painted island) is paved as part of the
  junction when it is no larger than 600 m² (1.5 × `LINK`²).
- **Signs stand on the approach, not on the junction's node.** Traffic signals, stop signs and give-way signs are mapped
  on a node a few metres up the arm, almost always with a `direction` tag saying which traffic they face:

| Mapped on | Sydney signals | Sydney stop | Sydney give way | Melbourne signals | Melbourne stop | Melbourne give way |
|---|---|---|---|---|---|---|
| Nodes in all | 12,630 | 4,084 | 8,685 | 11,467 | 6,847 | 11,445 |
| The junction's own node | 94 (0.7%) | 4 | 13 | 536 (4.7%) | 2 | 7 |
| A carriageway node up an arm | 12,025 (95%) | 4,004 (98%) | 8,408 (97%) | 10,626 (93%) | 6,667 (97%) | 10,834 (95%) |
| No carriageway node | 511 | 76 | 264 | 305 | 178 | 604 |
| With a `direction` tag | 99% | 99% | 99% | 91% | 99% | 98% |

So a sign belongs to the nearest junction up its road within `SIGN_REACH` (30 m). If the sign has a `direction`, the
search runs only in the way it faces. The bake does not use signs mapped on no carriageway node.

### Crossings

Pedestrian crossings are `highway=crossing` nodes on the carriageway. Signalised ones also appear as `traffic_signals`
nodes with a `crossing` tag. Sydney has 75,854 crossing nodes and Melbourne 158,937. About 86% of Sydney's and 91% of
Melbourne's stand on a carriageway node that junctions use; the rest are not drawn. The footway that crosses the road
(`footway=crossing`: 43,938 ways in Sydney, 31,599 in Melbourne) gives the direction people cross in.

How each is painted comes from `crossing:markings` when it is mapped, and otherwise from `crossing`, `crossing_ref` and the
signals (`_pattern`):

| Tags | Drawn as |
|---|---|
| `crossing:markings` zebra, ladder (any), rainbow, piano | zebra stripes |
| `crossing:markings` dashes, dots | two broken lines |
| `crossing:markings` lines | two solid lines |
| `crossing:markings` no or surface, or `crossing` unmarked, informal or no | nothing |
| `crossing` zebra, marked or uncontrolled, `crossing_ref=zebra`, or `crossing:markings=yes` without signals | zebra stripes |
| `crossing=traffic_signals`, or `crossing_ref` pelican, toucan, puffin or pegasus | two broken lines |

`crossing=uncontrolled` means a marked crossing without signals, which in Australia is a zebra. A signalised crossing in
Australia is marked by two broken lines. What this gives:

| | Sydney | Melbourne |
|---|---|---|
| Unpainted | 54,940 (72%) | 134,099 (84%) |
| Two broken lines (signals) | 13,675 (18%) | 13,490 (8%) |
| Zebra | 7,576 (10%) | 10,036 (6%) |
| Two solid lines | 328 | 1,606 |

Most crossings are mapped twice or more: a node where the footway meets the road, another on each carriageway, or one each
side of a split in the way. Two crossings are one when they lie within `SAME_CROSSING` (4 m) along the road and 1.5 m
across it, and run within 26° of each other. The one kept is, in order: painted, signalised, then mapped on a
footway. The merge removed 628 crossings in Sydney and 710 in Melbourne.

### Widths are rarely mapped

| Carriageway ways (motorway to service) | Sydney | Melbourne |
|---|---|---|
| Ways | 206,593 | 296,005 |
| With `width` | 3,392 (1.6%) | 2,674 (0.9%) |
| With `lanes` | 50,286 (24%): motorways 95%, primary 82%, residential 17% | 68,362 (23%): motorways 91%, primary 77%, residential 17% |
| `area:highway` carriageway outlines | none | none |

Within the two council areas, `lanes` covers 59% (City of Sydney) and 66% (City of Melbourne) of the road length, and
`width` 5.9% and 1.9%. `barrier=kerb` lines total 1.8 km and 2.8 km. OpenStreetMap cannot give the kerb line in either
city, so a road's width comes from its lane count and class:

| Class | Lane width | Lanes when untagged | Added |
|---|---|---|---|
| 0 motorway | 3.7 m | 3 | 2.2 m shoulders |
| 1 trunk | 3.6 m | 2 | 2.2 m shoulders |
| 2 primary | 3.5 m | 3 | 1.5 m |
| 3 secondary | 3.4 m | 2 | 1.5 m |
| 4 tertiary | 3.4 m | 2 | 1.5 m |
| 5 residential | 3.2 m | 2 | at least 7.2 m (5 m one-way), then 1.8 m parking (2.2 m one-way) |
| 6 service | — | — | 4.4 m, or 3.2 m for driveways, aisles and alleys |

A one-way road below secondary takes one lane fewer than this default, and a link road takes one lane. Where `width` is
mapped and lies between max(3 m, 2.5 m a lane) and 40 m, it replaces the estimate. Main roads (classes 2 to 5, not
links) get a footpath casing 4.4 m wider than the road (3.4 m for residential streets). It runs whole through the
junctions, so the corners are paved.

## What the bake makes of a junction

`junctions.build` works out every junction once for the whole city, before the tiles are cut. Each junction becomes one
of three kinds:

| Kind | When | Drawn |
|---|---|---|
| signals | a signal belongs to it | every arm is cut back, every incoming arm gets a stop line, and one surface joins them all |
| priority | no signals, and two arms carry on through each other | the through road runs on unbroken, with its edge line broken across each side street; the side streets' surface reaches `EDGE_IN` (0.9 m) under it |
| full | no signals, and no pair of arms runs near enough straight on | every arm is cut back and one surface joins them; lines only where signs are mapped |

Two arms carry on through each other when they are within `THROUGH` (0.7 rad, 40°) of straight. When several pairs
qualify, the score `10 × (sum of the two classes) + 3 × (angle off straight) − 2 if both arms are one way − 1 if they
share a name` picks the bigger road first, then the straighter pair.

| | Sydney | Melbourne |
|---|---|---|
| Junctions | 127,434 | 214,503 |
| Three arms / four arms / five or more | 89% / 10% / 0.4% | 90% / 10% / 0.3% |
| Priority | 113,788 (89%) | 202,232 (94%) |
| Signals | 6,128 (4.8%); 30% of four-way junctions | 7,353 (3.4%); 24% of four-way junctions |
| Full (almost all three-armed Ys) | 7,518 (5.9%) | 4,918 (2.3%) |
| Medians paved between divided roads | 2,718 | 9,355 |
| Junction surfaces | 138,593 | 238,473 |
| Painted lines | 42,389 | 52,940 |
| Stop and give-way lines | 23,036 | 30,237 |

### Kerb returns

Each pair of neighbouring arms meets at a corner (`_corner`), where the left kerb of one meets the right kerb of the
next:

- **Arc:** the two kerbs turn the corner on a circle, the kerb return. Its radius suits the smaller road at the corner:
  9 m for motorways and trunk roads, 6 m for primary and secondary, 5 m for tertiary and residential, 3 m for service
  roads (`RADIUS`). The radius shrinks so that the arc stays within 45% of either arm's length; short arms, like a link
  across a median, take a tighter corner.
- **Sharp:** arms closer than `ACUTE` (0.55 rad, 31°) meet in a gore at the point where their kerbs cross, if that lies
  within 30 m.
- **Open:** arms `STRAIGHT` (π − 0.2 rad, 168.5°) or more apart meet along a straight kerb. On the outside of a bend, the
  kerb is rounded about the node.

Sydney's corners are 70% arcs, 8% sharp and 23% open. Melbourne's are 61%, 16% and 23%.

### Lines and cut-backs

Each arm's ribbon, and with it the lane lines and street cars, begins at its line (`_lines`). The line stands
`LINE_BACK` (0.6 m) beyond the point where the arm's kerbs meet the cross streets' kerbs. A painted crossing within
`CROSSING_NEAR` (12 m) of that point pushes the line back to the crossing's far edge plus `STOP_GAP` (1.2 m); crossings
are `CROSSING_W` (3 m) wide. An unmarked crossing does not push the line back, since people cross there at the kerb ramps,
behind the line. A signal mapped further out than this takes the line out with it.

Stop and give-way lines are painted:

- on every approach to signals, except a link shorter than `LINK` between a divided road's carriageways;
- at a priority or full junction, only where OpenStreetMap maps a stop or give-way sign for that arm; a sign mapped on the
  node of a three-armed priority junction goes to its side street;
- across the incoming half of a two-way road (the right-hand half looking out from the junction, since traffic keeps
  left), and across the whole of a one-way road;
- 0.4 m wide (`STOP_W`): solid for signals and stop signs, dashed for give way. About two in three are solid in both cities.

Away from junctions, a signalised crossing gets a stop line on each side, for each direction of traffic. Between an arm's
kerb returns and its line, the road is drawn with no lines. A stretch left between two junctions' cut-backs shorter than
`SCRAP` (8 m) has no lines either.

### How the shader reads it

Junction surfaces take the material of the junction's biggest road. Painted lines are material `paint` (41). Within a
tile the overlays go down in painter's order: land use, footpath casings, paths, junction surfaces, carriageways, paint.

| Field | Carriageway | Painted line |
|---|---|---|
| `w8` | width × 4; **0 for a junction surface or a stretch with no lines**, which then carries no lane lines and no cars | width × 4 |
| `info` bits 0–3 | lane count (up to 15) | pattern: 1 solid, 2 give way, 3 two broken lines, 4 zebra, 5 two solid lines |
| `info` bit 4 (16) | one way | — |
| `info` bit 5 (32) | link road | — |
| `info` bits 6–7 (64, 128) | edge line broken on the way's left or right, across a side street's mouth | — |
| `along` | metres along the road | metres across the road (stripes run along it) |

Street cars keep to the side of the road given by `drive` in `shared/cities/<id>.json`; both cities set `left`. Car
placement hashes only the low six bits of `info`, so breaking an edge line does not reshuffle the cars. Junction surfaces
and the paint on them are lit evenly at night rather than in pools between lamps.

## Laying roads on the ground

Before this work the terrain showed through roads, pavements and paint as pale wedges. The cause was a mismatch between two
surfaces. The land is drawn from the height grid (31.25 m cells) as two flat triangles a cell, split on the diagonal from
(x₁, n₀) to (x₀, n₁). The overlays took the smooth bilinear height between the same four corners. Inside the lower
triangle the two differ by `a·b·(h₀₀ − h₁₀ − h₀₁ + h₁₁)`, at most a quarter of the cell's twist; the upper triangle is
symmetrical.

The twist is not small:

| Most the smooth surface strays from the drawn one, per cell | Sydney | Melbourne |
|---|---|---|
| Median | 0.09 m | 0.02 m |
| 90th percentile | 0.69 m | 0.20 m |
| 99th percentile | 2.25 m | 0.84 m |
| Cells over 0.25 m | 29% | 7.8% |
| Cells over 1 m | 5.2% | 0.6% |
| Worst | 81 m | 8.2 m |

Sydney's ground twists far more than Melbourne's, which is why the fault showed there first. In the central Sydney test bake, 84% of pavement triangles
dipped more than 5 cm under the land, and 44% more than 25 cm; the worst dipped 3.7 m. A depth lift in the shader hid some
of it, but not at low viewing angles.

`conform.py` removes the mismatch instead of hiding it:

- It cuts every overlay triangle on the three families of lines the land is drawn on: x = x₀ + i·cell, n = n₀ + j·cell and
  x + n = x₀ + n₀ + k·cell. This uses vectorised Sutherland–Hodgman clipping, one slab at a time.
- Each piece's corners take the height of the land's triangle there, rounded up to the tiles' 1/16 m, so no overlay lies
  under the land.
- `along` and `across` are interpolated. Material, width and info carry over, and the pieces keep their triangles' painter's
  order.
- Two triangles of a ribbon that share an edge are cut whole, as one convex quad. This took the tiles from 2.1× to 1.8×
  their old size in the test area.
- Corners are numbered in the order the triangles first use them, as the meshes came; the tiles' delta coding depends on it.
  Numbering them in sorted order, as `np.unique` returns them, made the tiles four times bigger.
- Slivers that rounding flattened or turned over are dropped, by comparing each triangle's winding before and after
  rounding.

The bake's `height()` and the client's `tiles.ts` `height()` are now the same flat-triangle surface. Buses, trains,
buildings, trees and labels therefore stand on the land as drawn. After the fix no pavement triangle in the test area dips
more than 25 cm. In the full bakes buildings moved by up to 3.5 m, and trees on the Blue Mountains' cliffs came down by
up to 65 m: they had been floating over cells whose corners differ by 180 m. Far tiles (125 m cells) are laid the same way
on every fourth node of the grid. Raised roads keep their deck heights, and seawall tops are split where they cross the
lines (`split_line`).

Overlays still draw with `depthWrite` off, a polygon offset (factor −1.5, units −6) and a depth-only lift (`uLift`, 0.6 m
toward the eye). The lift now settles only the depth test between surfaces that share a plane, which polygon offset alone
loses at grazing angles.

The cost is size, because the ground is creased at almost every cell. In the central Sydney test area the median crease
was 0.3–0.5 m a cell, so cutting only where the ground is flat would save little:

| | Sydney before → after | Melbourne before → after |
|---|---|---|
| Ground tiles | 146 → 257 MB (1.8×) | 135 → 278 MB (2.1×) |
| Far tiles | 16 → 24 MB (1.5×) | 14 → 23 MB (1.6×) |
| Whole city | 416 → 535 MB | 336 → 489 MB |

Melbourne grows more because it has nearly twice as many junctions, and so more pieces to cut. Working out overlay heights
in the shader instead would save about 12% of the ground tiles, at the price of a float height texture.

## Speed

The duplicate-crossing merge first compared each crossing with every crossing kept before it. That cost nothing in a
three-kilometre test area but stalled the full bakes for more than 13 minutes. It now looks only in the neighbouring grid
cells, 4.3 m across, the farthest two crossings can be apart and still merge; the result is the same. The whole of
Sydney's junctions now take 51 s in a profile, half of it in shaping the surfaces. In the bakes the junction step takes
38 s for Sydney and 66 s for Melbourne. A full bake takes 3 min 49 s for Sydney and 5 min 20 s for Melbourne.

## What is not done

- **Cars queueing at stop lines.** Street cars are not drawn on a junction's surface, so they vanish at its edge; they do
  not wait at a line or queue behind one another. That needs a new per-vertex value: the distance to the next stop line.
- **Kerbs where they really are.** No open source gives kerb lines in Sydney. In Melbourne, the City of Melbourne's
  "Road segments, with surface type" (CC BY 4.0) draws every kerb, gutter, carriageway, median and footpath as polygons,
  inside the City of Melbourne only. Its coordinates sit about 1.5 m off GDA2020, consistent with GDA94 coordinates
  labelled WGS84. Check and shift before use. Elsewhere the best open guides are:
  - Vicmap's road casement, as an upper bound on width in Victoria;
  - the City of Sydney's kerb-inlet drainage pits (CC BY 4.0), whose offsets from the centreline gave Crown
    Street's half-width within 0.2 m a side;
  - Transport for NSW's surfaced widths on state roads;
  - Waverley's footpath outlines (the paved path only, not the kerb).

  Parramatta holds 7,349 kerb lines but publishes no licence for them. Asking the council for one would be worthwhile.
- **Roundabouts.** Sydney has 11,553 roundabout ways and Melbourne 11,298. They are drawn as one-way roads meeting their
  entries at ordinary priority junctions, with no central island and give-way lines only where mapped. Mini-roundabouts
  (33 and 24 nodes) are not drawn.
- **Traffic islands and turn arrows.** `area:highway=traffic_island` (114 in the City of Sydney, 139 in the City of
  Melbourne) and `turn:lanes` (on 352 ways in inner Sydney) are mapped but not drawn. `turn:lanes` is already in the
  extract.
- **The parameters are judgement.** The radii, setbacks and widths above were chosen to look right and checked on sheets
  of before-and-after views. They were not taken from a design standard. Austroads' *Guide to Road Design*, Part 4A, is the
  place to check them against.
