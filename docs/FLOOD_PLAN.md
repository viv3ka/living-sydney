# Sea level: the plan

Goal: a layer that raises the sea over the city, from today's level to where it would stand with all the polar ice melted,
about 65 m up. Off by default. Written 31 December 2026. The see-through water and
its panel are built ("Built"), not deployed.

![Sydney's flooded land at 2, 5, 13, 30 and 65 m, darkest first](flood/sydney-extent.jpg)

## How far up

| Ice | Metres of sea | Source |
|---|---|---|
| Antarctica | 57.9 ± 0.9 (BedMachine), 58 (Bedmap3, 2025) | Morlighem et al. 2020; Pritchard et al. 2025 |
| Greenland | 7.42 ± 0.05 | Morlighem et al. 2017 |
| Both | 65.3 | |
| All other glaciers | 0.32 ± 0.08 | Farinotti et al. 2019 |

The layer stops at **65 m**. A global mean is not Sydney's own figure: ice that melts also moves the Earth's gravity and crust,
so the rise differs from coast to coast. That, and the water's expansion as it warms, is why the figure is given without
a decimal. Sea ice is left out, since it already floats.

## What Sydney looks like

Measured on the live city's 31 m height grid (96caa886fa), over 5,050 km² of land.

| Rise | Land under water, joined to the sea | Low land the sea does not reach |
|---|---|---|
| 2 m | 19 km² | 10 km² |
| 5 m | 106 km² | 8 km² |
| 7 m | 156 km² | 4 km² |
| 20 m | 498 km² | 3 km² |
| 65 m | 1,788 km² | 2 km² |

At 65 m, above mean sea level:

- the Harbour Bridge's deck (53 m) is 12 m down, and 69 m of the arch stands clear;
- the Opera House's highest shell (67 m) shows its last 2 m;
- Circular Quay is under 63 m of water, Central 45 m, Town Hall 42 m;
- Chatswood (100 m) is dry, and the Cumberland Plain is a gulf to the foot of the Blue Mountains.

## What Melbourne looks like

![Melbourne's flooded land at 2, 5, 13, 30 and 65 m, darkest first](flood/melbourne-extent.jpg)

Measured the same way on its live city (f93fb081d7), over 3,510 km² of land. It floods sooner than Sydney: nearly twice the land
at 2 and 5 m, on less land in all.

| Rise | Land under water, joined to the sea | Low land the sea does not reach |
|---|---|---|
| 2 m | 35 km² | 3 km² |
| 5 m | 185 km² | under 1 km² |
| 7 m | 241 km² | 1 km² |
| 20 m | 573 km² | 1 km² |
| 65 m | 1,523 km² | under 1 km² |

At 65 m Flinders Street is under 60 m of water and the Shrine under 36 m. Box Hill (96 m) and the airport (114 m) are dry.

Byron still has to be measured.

## The stops

A slider from 0 to 65 m, with marks that say what each level means.

| Mark | Meaning | Source |
|---|---|---|
| 2 m | The top of the likely range for the central NSW coast by 2150, high emissions (1.95) | AdaptNSW, from IPCC AR6 |
| 3 m | 1.5°C of warming, after 2,000 years (2–3) | IPCC AR6, B.5.4, low confidence |
| 6 m | 2°C, after 2,000 years (2–6) | the same |
| 7 m | Greenland's ice | above |
| 20 m | 5°C, after 2,000 years (19–22) | the same |
| 65 m | All the polar ice | above |

The figure at 2 m is Sydney's coast's. Elsewhere that mark has no caption: Victoria's own projections (CSIRO, 2024) could not be read
automatically, and are the place to find one.

There is no mark at 1 m, the top of the likely range for 2100 (1.06), because the map cannot draw it: the bake lifts all land
to at least 1.15 m to keep it clear of the sea. The B.5.4 figures were read in secondary copies, as ipcc.ch refuses automated
reading. Check them against the published report before they go on the page.

## How it works

The sea is already one sheet under the whole city, set at the tide (`uTide`), and the ground hides it. Raise the sheet and
the water finds its own shoreline on the drawn terrain, at any level, with no new geometry. The rest is what that leaves wrong.

1. **Level.** A new uniform, `uRise`, is added to the tide wherever the water's surface is meant: the sheet, the mirrored
   camera, the clip in the reflection, ferries and ships. The tide still runs on top. The level eases to where the slider is
   let go.
2. **Reach.** A flat sheet fills hollows the sea could not get to. A new file, `reach.bin`, holds for each cell of the height
   grid the lowest rise at which the sea arrives, found by flooding inward from the coast. One comparison in the shader then
   leaves cut-off ground dry at every level. It is made from a packed city, as `heights.py` is, so no rebake is needed.
3. **Colour by depth.** The water's colour and foam come from the distance to today's shore, which is zero over all flooded
   land, so it would all be drawn as foaming shallows. Over flooded land they come from the depth instead: level less ground.
4. **Seeing through it.** The sheet is opaque and writes depth. With the layer on, it is drawn after the buildings and trees
   and blended: clear at the edge, dark by about 30 m, so streets and roofs show beneath and fade.
5. **Cost.** All of it is behind a shader define. With the layer off the water is today's shader exactly.

## On the page

- **Layers → Harbor & sky → "Sea level"**, off, noted "what if". It is not remembered between visits, so nobody
  returns to a flooded city without having asked for one.
- Turning it on opens a small panel at the foot of the map: the slider, the rise, and the mark's meaning.
- A link carries the level (`?sea=65`).
- Clicking flooded ground gives the depth of water there.

## Live things

Trains, buses and people keep moving where they really are, seen through the water. The layer changes the sea and nothing
else, so what the feeds report stays true. Ferries and ships ride at the new surface. Simulated cars and people are
switched off where the ground is under, as they stand for nobody. Windows and street lamps below the surface go dark.

## Built

The wave button in the bar (key F) opens the sea level panel, with all its settings, and the first time raises the sea to 65 m.
The sea stays where it was put when the panel closes; Today puts it back. `?sea=20` opens the page at 20 m, `?sea` alone at 65.
Until it is asked for none of this loads and the page draws as before.

- `web/src/engine/flood.ts` draws the water as a pass over the finished picture and not as a sheet in it, which replaces steps 3
  and 4 above: from each pixel's depth it knows how much water lies in front of what is seen, so a tower fades floor by floor.
  Labels, marks and weather are drawn after it. It costs about 1 ms a frame at 2652 × 1584 on an M1 Ultra.
- `web/src/engine/reach.ts` finds where the sea gets to in the browser, once, in about 0.4 s for Sydney, so there is no
  `reach.bin`. A visitor's phone should not have to, so the layer may still want it baked, or worked out in the tile worker.
- `web/src/ui/flood-fit.ts` is the configurator: the rise, places and light to look at, waters to start from, and every
  setting of the look. Save writes `web/src/engine/flood-look.json` from the dev server.
- `seaBeyond` in a city's definition names the stretches of the map's edge where low ground runs on down to a sea off the map:
  Western Port, south-east of Melbourne, and the Hawkesbury, north of Sydney. Without it up to 36 km² of Melbourne stayed dry.
- The harbour has no mapped floor, so a plain one stands in, 4 m down at the shore and 22 m further out.

Not done: simulated cars and people are still drawn below the water, and clicks do not give its depth.

## Order of work

1. The rise, the slider and depth colour, behind `?sea=`. Enough to judge the look.
2. The see-through water. Compare it with solid water in the same views, by day and at night.
3. `reach.bin`, with a test on a made-up basin behind a ridge, and the Hawkesbury checked.
4. The panel, marks, clicks, and what goes dark.
5. Byron. Frame times with the layer on and off, in both cities.

## Not covered

Storm surge, river floods, erosion, sea walls, drains and tunnels. At 2 m and 3 m, where a wall or a creek a few metres wide
decides what floods, the 31 m grid gives the broad shape and not the street.
