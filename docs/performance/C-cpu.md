# C. The frame's CPU time

First hand-back, 24 December 2026, branch `claude/perf-cpu-dc5248`. Measured on an Apple M1 Ultra (20 cores) in headed
Chromium (Playwright's build 1228), 1600 by 900 at one device pixel a CSS pixel, the `high` tier held, light at 1.12 pm.
Milliseconds are this Mac's. One table has the processor held to a quarter of its speed, the nearest thing here to a phone;
nothing was measured on a phone.

## How it is measured

`tools/dev/cpu.mjs` has three modes. `time` times each section of a frame and each draw by whose it is, and counts WebGL calls.
`prof` adds V8's CPU profile and allocation sample. `diff` checks that a switch draws the same picture. From the moment the city
has loaded the tool owns the page's clock, the random numbers are seeded and the feed is cut. `time` and `prof` take the lock
`bench.mjs` uses.

    LB_CHROMIUM=<path to a Chromium> node tools/dev/cpu.mjs time http://localhost:8824/ perf=none,defaults fleet=500,2000,8000
    ... time ... move=1            the eye turning and drifting
    ... time ... throttle=4        the processor at a quarter of its speed
    ... time ... city=byron        for a server started with CITY=byron
    ... diff ... perf=none,none,defaults views=opening     the second `none` is the control

The synthetic fleet is the tool's own, to be dropped for M's `?bench=fleet:N`: nine in ten are buses on the city's baked bus
lines, the rest trains, ferries, ships and aircraft, each reporting every 15 seconds. Byron's `shapes.json` has no routes, so its
buses start on its streets and run off every line. The views are the opening, "street" (420 m from the city centre) and "city"
(the second of the city's `views`).

## Before and after

Each cell is `?perf=none`, then the defaults. Median milliseconds a frame, and by section.

Sydney, still camera:

| view, vehicles | in view | frame | 95th percentile | `Fleet.update` | `Labels.update` | vertex data, KB |
|---|---|---|---|---|---|---|
| opening, 500 | 22 | 5.3, 3.7 | 6.5, 4.2 | 1.47, 0.37 | 0.21, 0.09 | 34, 5 |
| opening, 2,000 | 98 | 8.1, 4.0 | 9.7, 4.6 | 4.50, 0.81 | 0.16, 0.07 | 107, 25 |
| opening, 8,000 | 362 | 21.2, 6.0 | 22.9, 7.4 | 16.81, 2.62 | 0.16, 0.07 | 345, 74 |
| street, 500 | 0 | 4.2, 2.5 | 9.3, 3.0 | 1.32, 0.15 | 0.73, 0.06 | 22, 0 |
| street, 2,000 | 10 | 6.9, 3.1 | 10.6, 3.6 | 3.98, 0.56 | 0.61, 0.12 | 90, 4 |
| street, 8,000 | 29 | 18.9, 4.6 | 22.1, 6.0 | 15.09, 1.82 | 0.65, 0.05 | 300, 7 |
| city, 500 | 116 | 4.1, 2.9 | 5.1, 3.5 | 1.36, 0.33 | 0.15, 0.09 | 44, 21 |
| city, 2,000 | 498 | 7.1, 3.7 | 8.2, 4.2 | 4.27, 1.06 | 0.17, 0.08 | 148, 82 |
| city, 8,000 | 2,027 | 19.5, 6.2 | 21.0, 7.3 | 16.22, 3.54 | 0.15, 0.05 | 539, 318 |

Byron, still camera:

| view, vehicles | in view | frame | 95th percentile | `Fleet.update` |
|---|---|---|---|---|
| opening, 500 | 5 | 3.1, 2.7 | 3.5, 3.3 | 0.57, 0.17 |
| opening, 2,000 | 17 | 4.7, 3.0 | 5.0, 3.3 | 2.14, 0.42 |
| opening, 8,000 | 72 | 9.6, 3.7 | 11.4, 4.1 | 7.38, 1.35 |
| street, 500 | 0 | 2.8, 1.9 | 4.2, 2.3 | 0.59, 0.13 |
| street, 2,000 | 2 | 4.1, 2.7 | 4.8, 3.5 | 2.04, 0.37 |
| street, 8,000 | 7 | 9.3, 3.3 | 10.1, 3.7 | 7.14, 1.18 |
| city, 500 | 2 | 3.2, 2.6 | 4.0, 3.6 | 0.56, 0.12 |
| city, 2,000 | 6 | 4.8, 3.1 | 5.5, 3.3 | 2.18, 0.38 |
| city, 8,000 | 28 | 10.6, 3.9 | 12.0, 4.3 | 7.77, 1.29 |

Sydney, 2,000 vehicles, two harder cases:

| case | frame | 95th percentile | `Fleet.update` | `Labels.update` |
|---|---|---|---|---|
| moving eye, opening | 8.0, 4.6 | 9.9, 6.4 | 4.19, 1.03 | 0.24, 0.18 |
| moving eye, street | 7.1, 3.1 | 11.9, 4.2 | 4.10, 0.56 | 0.77, 0.15 |
| moving eye, city | 7.4, 3.8 | 8.5, 4.5 | 4.47, 1.14 | 0.23, 0.20 |
| quarter speed, opening | 40.5, 19.4 | 49.1, 23.8 | 21.28, 4.38 | 0.70, 0.47 |
| quarter speed, street | 34.5, 14.1 | 54.5, 16.4 | 19.53, 2.64 | 3.12, 0.25 |

Each figure is one run of 60 to 150 frames, with other sessions at work on the same Mac. Repeats of the still Sydney table
moved the frame by up to about 0.6 ms at 500 and 2,000 vehicles and 1.3 ms at 8,000.

People, in Sydney:

| | none | defaults |
|---|---|---|
| a new tile's nearest schools, mean and worst | 53 ms, 130 ms | 0.18 ms, 1.4 ms |
| the same at quarter speed | 227 ms, 558 ms | 0.64 ms, 7.4 ms |
| meshes three.js visits each frame, opening | 2,029 | 57 |
| their draws, opening | 0.15 ms for 53 | 0.06 ms for 54 |
| `People.update`, street, 2,000 vehicles | 0.18 ms | 0.02 ms |

JavaScript allocated at the opening with 2,000 vehicles: 1,629 KB a frame before, 585 KB after.

## What the audit had right and wrong

- **The fleet was the largest cost, for a reason the audit missed.** A bus asks its line for the kerb lane at seven places every
  frame. On ground not yet loaded the search finds nothing, keeps nothing, and is made again next frame. Over a whole city almost
  every bus is on such ground. At 2,000 vehicles this search and what it calls were about 3.5 ms of a 4.5 ms update.
- **Batches re-uploaded every frame**: true, but small; only the vehicles in view are sent. The bytes were the trails, written
  whole for every aircraft and ship in or out of view.
- **People cost little to draw**: about 50 draws and 0.15 ms, not 32 a tile. Their cost was three.js visiting thousands of hidden
  meshes, and the school search, which nobody had listed: every walking stream against every school in the city, once for each
  tile that arrives.
- **Labels**: writing transforms was the small part. At street level every placing (ten a second) walked 48,515 names and asked
  the ground's height for each street name.

## Switches

| switch | default | what it does |
|---|---|---|
| `fleetLean` | on | The same sums without the repeats: no lane search until ground loads, a line walked from where the vehicle was, a trail out of view not written |
| `fleetCull:N` | 8 | A vehicle out of view is moved every Nth frame, by all the time since. It is brought up to date first when a fix comes, when it may be in view, and when traffic is arranged. 1 moves every one every frame |
| `peopleLean` | on | Tiles' data in shared textures, so no draw sets its uniforms again; three.js handed only the meshes being drawn; schools far from a tile passed over |
| `labelsLean` | on | Names passed over by zoom and distance from plain arrays; the panels looked up only when labels are placed; a transform written only when it changes |
| `fleetFar:N` | 1 (off) | **Alters the picture.** A vehicle in view that moves under half a pixel in N frames is moved only that often |
| `labelStep:N` | 0 (off) | **Alters the picture.** A label moves only once it is N pixels out of place |
| `labelShadow` | `full` | **Alters the picture.** `one` gives labels a single soft shadow in place of three, `none` gives none |

At 8,000 vehicles `fleetLean` alone brings `Fleet.update` to 7.5 ms at the opening and 5.6 ms at the city view; `fleetCull:8`
brings those to 2.6 and 3.9.

## The same picture

- **Vehicles.** The transforms sent to the card, 2 and 20 seconds in, were compared under `none` and the defaults at the three
  views, with up to 8,000 vehicles in Sydney and 2,000 in Byron. The same vehicles and cars were drawn (2,220 at most) and none was apart by as
  much as 0.0001 m. It held through a cut from the city view to a street.
- **Labels.** The same labels in the same places at the three views in both cities.
- **Pixels.** Two runs of the old code differ from each other: tiles arrive in a different order. The defaults differ from
  `none` by the same kind and amount. At Hyde Park by day one run differed in no pixel at all. In the views chosen for people,
  hiding them changes 2,000 to 4,800 pixels by more than 8 levels of 255. With the switches on the most was 186, along one line,
  and the same line appeared with `labelsLean` alone, which cannot touch the canvas.
- **Not covered**: playback, the underground view, the flow layer, and live feeds. Pictures were compared with the camera still
  or cut, not while it moved.

`tests/frame-cpu.test.ts` holds the line walking, the shared textures and the school search to the plain ways' answers.

## Tried, and of little or no use

- **A whole tile of people in one draw** when every cell is in view. No view tried had such a tile. Removed, so people take as
  many draws as before; each costs about half.
- **`fleetFar:4`** saves 0.2 to 0.5 ms at 8,000 vehicles here, and alters the picture.
- `labelStep` and `labelShadow` have not been measured.

## Cost

People's shared textures come in pages of 10 MB, and the tile budget does not count a page's empty part. In Sydney 55 tiles took
four pages, 40 MB, where their own textures took about 32 MB.

## Outside these files

Each is small, and draws the same picture.

1. **`web/src/ui/dom.ts` `hourIn`** formats a local time several times a frame: 0.24 ms. Its answer changes once a minute, so
   keeping the last by minute is enough.
2. **`tiles.ts`**: hand three.js only the visible tile meshes, as `People.choose` does. It visits 1,350 to 1,750 a frame, most
   hidden. `City.update` is now the largest single section at the opening, and allocates about 350 KB a frame, some of it from
   splitting tile keys.
3. **`engine.ts` `mpp`** reads `clientHeight` each time it is asked, several times a frame. `resize` could keep it.
4. **`lanes.ts` `LaneLine.look`** is where the lane search belongs fixed; `Fleet.lane` works round it.

## Next here

M's fleet in place of the tool's; allocations in `World.update`, `Pools.update` and `sky()`; `NearTrees` where trees are dense
and the eye moves (at the views above it took 0.01 ms).
