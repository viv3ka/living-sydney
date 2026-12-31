# C. The frame's CPU time

First hand-back, 24 December 2026, branch `claude/perf-cpu-dc5248`, on top of M's, L's, P's and B's first pieces. Measured on
an Apple M1 Ultra (20 cores) in headed Chromium (Playwright's build 1228), 1600 by 900 at one device pixel a CSS pixel, the
`high` tier held. Milliseconds are this Mac's. One table has the processor held to a quarter of its speed, the nearest thing
here to a phone; nothing was measured on a phone.

"Before" is `?perf=-fleetLean,-peopleLean,-labelsLean`, which keeps the other workstreams' pieces on; "after" is the defaults.
Each cell gives before, then after, in milliseconds.

## The programme's CPU result so far

Whole Sydney (its 24 December tiles with `region.py`'s level added), on the merged branch at `8eb4a21`, this Mac at 1600 by 900 at 2, held to its 60 Hz display.
`node tools/dev/bench.mjs` with `bench=hold:6,fleet:N,tier:T` at all eight stops; three flights of each, taking turns, medians. Each cell gives `perf=none`, today's
defaults, and the defaults with `region:2`. CPU and time between frames are milliseconds. The CPU medians of one address's three flights lay within 1.1 of each other.
A frame every 16.7 ms is the best this display allows, and 18.6 at the 99th percentile is what it reads when none is late.

| tier, vehicles | stop | CPU, median | CPU, 95th percentile | between frames, 99th percentile | draws |
|---|---|---|---|---|---|
| high, 0 | Opening view | 4.1, 2.6, 2.6 | 25.1, 4.4, 4.4 | 68.8, 18.5, 18.7 | 476, 478, 478 |
| high, 0 | Whole city | 2.8, 1.2, 1.2 | 3.9, 1.8, 1.8 | 18.6, 18.6, 18.7 | 137, 137, 137 |
| high, 0 | Greater Sydney | 8.3, 4.6, 0.8 | 10.0, 5.9, 2.2 | 18.6, 18.6, 18.6 | 1,256, 1,256, 106 |
| high, 0 | Luna Park | 5.0, 1.7, 1.7 | 9.2, 3.3, 3.2 | 18.7, 18.7, 18.7 | 273, 273, 273 |
| high, 0 | Anzac Bridge | 5.8, 2.2, 2.2 | 9.9, 4.4, 4.5 | 18.6, 18.7, 18.7 | 318, 318, 318 |
| high, 0 | Sydney Heads | 5.5, 2.0, 2.1 | 6.3, 3.7, 3.9 | 18.6, 18.7, 18.6 | 287, 287, 287 |
| high, 0 | Fairy Bower Pool | 5.2, 1.5, 1.6 | 9.0, 4.6, 4.8 | 18.7, 18.6, 18.7 | 135, 137, 135 |
| high, 0 | Blue Mountains | 5.1, 1.3, 1.2 | 6.7, 1.8, 1.7 | 18.6, 18.6, 18.7 | 136, 136, 136 |
| high, 0 | **all stops** | 5.2, 1.9, 1.7 | 9.1, 4.7, 4.1 | 22.7, 18.6, 18.6 | 253, 253, 196 |
| high, 0 | **in flight** | 6.0, 2.9, 2.6 | 45.5, 8.1, 8.4 | 88.8, 18.7, 18.7 | 346, 359, 301 |
| high, 2,000 | Opening view | 7.4, 3.9, 3.9 | 27.6, 5.8, 5.7 | 71.8, 18.6, 18.4 | 490, 486, 485 |
| high, 2,000 | Whole city | 6.6, 2.9, 3.0 | 7.5, 3.8, 3.8 | 18.6, 18.5, 18.6 | 160, 161, 161 |
| high, 2,000 | Greater Sydney | 12.6, 6.6, 3.5 | 14.1, 7.9, 4.5 | 18.7, 18.5, 18.7 | 1,273, 1,272, 122 |
| high, 2,000 | Luna Park | 8.7, 3.3, 3.3 | 12.2, 4.8, 4.9 | 18.7, 18.7, 18.7 | 279, 279, 279 |
| high, 2,000 | Anzac Bridge | 9.9, 3.7, 3.7 | 13.4, 6.0, 5.8 | 18.6, 18.6, 18.7 | 323, 323, 324 |
| high, 2,000 | Sydney Heads | 9.0, 3.6, 3.7 | 9.8, 5.1, 5.1 | 18.6, 18.6, 18.6 | 295, 295, 295 |
| high, 2,000 | Fairy Bower Pool | 8.9, 3.2, 3.2 | 12.3, 6.2, 6.0 | 18.5, 18.7, 18.6 | 136, 136, 136 |
| high, 2,000 | Blue Mountains | 9.5, 2.9, 3.0 | 11.2, 5.5, 5.0 | 18.4, 18.7, 18.7 | 145, 145, 145 |
| high, 2,000 | **all stops** | 9.1, 3.4, 3.4 | 13.2, 6.8, 5.5 | 25.5, 18.6, 18.7 | 259, 259, 204 |
| high, 2,000 | **in flight** | 10.1, 4.7, 4.3 | 48.3, 10.3, 10.4 | 100.8, 18.7, 18.7 | 359, 369, 315 |
| mini, 0 | Opening view | 1.8, 1.7, 1.8 | 24.8, 5.2, 5.2 | 67.9, 18.6, 18.6 | 123, 123, 123 |
| mini, 0 | Whole city | 2.1, 1.4, 1.5 | 4.0, 2.8, 2.6 | 18.7, 18.7, 18.7 | 122, 122, 122 |
| mini, 0 | Greater Sydney | 6.0, 3.6, 1.5 | 7.1, 4.0, 3.7 | 18.6, 18.6, 18.8 | 1,254, 1,254, 104 |
| mini, 0 | Luna Park | 2.5, 2.3, 2.1 | 25.0, 6.5, 4.6 | 33.3, 18.7, 18.6 | 196, 196, 196 |
| mini, 0 | Anzac Bridge | 3.4, 2.6, 2.4 | 7.6, 4.2, 4.0 | 18.7, 18.7, 18.7 | 170, 170, 170 |
| mini, 0 | Sydney Heads | 2.5, 1.8, 1.7 | 5.2, 3.4, 3.4 | 18.6, 18.7, 18.9 | 76, 76, 76 |
| mini, 0 | Fairy Bower Pool | 2.2, 2.3, 2.2 | 13.3, 4.5, 4.4 | 41.5, 18.6, 18.6 | 124, 125, 125 |
| mini, 0 | Blue Mountains | 2.8, 1.7, 1.7 | 5.3, 3.2, 3.4 | 18.6, 18.6, 18.6 | 134, 134, 134 |
| mini, 0 | **all stops** | 2.6, 2.1, 1.9 | 7.2, 4.2, 4.0 | 29.2, 18.6, 18.7 | 134, 132, 125 |
| mini, 0 | **in flight** | 2.7, 2.1, 1.8 | 22.6, 7.2, 7.3 | 110.8, 18.7, 18.7 | 143, 155, 125 |
| mini, 2,000 | Opening view | 4.9, 2.5, 2.5 | 23.5, 5.8, 5.5 | 72.2, 18.9, 18.7 | 132, 132, 132 |
| mini, 2,000 | Whole city | 5.4, 2.6, 2.6 | 6.4, 4.8, 4.7 | 18.7, 18.8, 18.7 | 137, 137, 137 |
| mini, 2,000 | Greater Sydney | 11.3, 5.7, 3.4 | 12.3, 6.1, 5.2 | 18.6, 18.6, 18.7 | 1,270, 1,270, 120 |
| mini, 2,000 | Luna Park | 6.3, 3.0, 2.9 | 25.2, 6.1, 5.6 | 36.4, 18.6, 18.7 | 200, 200, 200 |
| mini, 2,000 | Anzac Bridge | 6.7, 4.0, 3.6 | 10.5, 5.8, 5.3 | 18.7, 18.7, 18.6 | 171, 175, 175 |
| mini, 2,000 | Sydney Heads | 5.4, 3.2, 3.1 | 6.7, 4.7, 4.7 | 18.5, 19.1, 18.7 | 81, 82, 82 |
| mini, 2,000 | Fairy Bower Pool | 5.8, 3.7, 3.7 | 9.9, 5.4, 5.5 | 41.1, 18.7, 18.8 | 124, 127, 127 |
| mini, 2,000 | Blue Mountains | 6.1, 3.0, 2.8 | 7.0, 5.4, 4.7 | 18.7, 18.8, 18.7 | 143, 143, 143 |
| mini, 2,000 | **all stops** | 5.9, 3.4, 3.1 | 11.7, 5.9, 5.3 | 28.9, 18.7, 18.7 | 143, 143, 137 |
| mini, 2,000 | **in flight** | 6.3, 3.5, 3.3 | 27.8, 9.2, 9.2 | 115.1, 19.0, 18.9 | 151, 162, 138 |

While loading, milliseconds:

| tier, vehicles | page blocked, in all | longest task | loading screen lifted |
|---|---|---|---|
| high, 0 | 1,553, 19, 20 | 609, 69, 70 | 3,150, 985, 986 |
| high, 2,000 | 1,579, 53, 51 | 588, 74, 73 | 3,207, 1,043, 1,049 |
| mini, 0 | 175, 20, 20 | 197, 70, 70 | 1,008, 697, 699 |
| mini, 2,000 | 216, 21, 20 | 196, 71, 70 | 1,123, 694, 702 |

- The late frames are gone: with every switch off, one frame in a hundred in flight came 89 to 115 ms after the last; with the defaults, 19.
- `region:2` changes only the views that reach far enough: Greater Sydney's draws, and the flights to and from it.
- The build was not quite the branch's. Since `8b5586f` a benchmark flight on the merged branch never ends: `Engine.start` draws no frame while `BENCH.flooding`,
  and the stage that sets it ends only from inside a frame. For this build that condition was taken out of `engine.ts` (M's file, so not committed). It governs only the
  "full speed" stage, whose figures are not given here. M has since mended it at `6e33101`.
- Nothing was measured on a phone.

### `region:2` with `maskOnce` and `farList`, from 40 to 80 km

`tools/dev/handover.mjs` zooms out and in twice, 160 frames each way, about the middle of the Greater Sydney view, on `high` and `mini`, looking down at 30 and 58
degrees. In every frame it counts what draws each square kilometre in view (near tile, far tile or region square) and reads each far tile's mask back from the
graphics card. It then draws the land alone over magenta and sets that against the page without `region`. Three planted faults (a square left out, a square drawn over its far
tiles, a mask not sent) were each found.

- **No land missing and none doubled**, in 2,576 frames and 3.99 million square kilometres counted; no buildings doubled either.
- **Every mask right on the card**: 422,434 read from 40 to 80 km, where all are nought, and 153,594 more from 4 to 40 km, 4,385 of them not nought.
- **Pinholes beside water**, the region level's own and not these switches': where squares are drawn, up to 303 pixels of 563,000 show the
  sea's surface through the land. All 117 of those traced (on `high`, at 80 km) lie within about 125 m of a map cell that is mostly water; 24% of all places do. The land gives way to water by whole
  31 m cells there, and the water's own mesh does not fill them. With `maskOnce` and `farList` off the land's picture is the same to the pixel.
  In the finished picture they would show as the sea's blue beside a river or a pond; I did not judge how visible that is.
- Below 40 km on `high` no region square is drawn and nothing is missing at rest. While moving, up to 436 pixels at 7.6 km differ from the page at rest, all with
  every kilometre counted once. I take these for near and far tiles drawing shores and ridges a little differently while the near ones arrive; I did not trace them.

## The benchmark's stops

`node tools/dev/bench.mjs "…/?bench=stops:3,hold:4,tier:high,fleet:N" --dpr 1 --n 3`, before and after alternating, medians of
three flights. CPU is all script in `Engine.frame`; the live part is the callbacks: sky, fleet, marks, labels.

| city, vehicles | stop | CPU, median | CPU, 95th percentile | live part |
|---|---|---|---|---|
| Byron, 2,000 | Opening view | 3.1, 2.3 | 3.5, 2.6 | 1.2, 0.7 |
| Byron, 2,000 | Cape Byron | 4.0, 2.7 | 4.7, 3.0 | 1.9, 0.8 |
| Byron, 2,000 | Whole region | 7.3, 6.0 | 7.7, 6.3 | 2.2, 1.0 |
| Byron, 2,000 | in flight | 3.8, 2.9 | 7.4, 6.0 | 1.7, 0.9 |
| Sydney, 2,000 | Opening view | 7.2, 4.2 | 27.1, 20.4 | 3.8, 1.4 |
| Sydney, 2,000 | Greater Sydney | 13.7, 10.3 | 23.6, 23.4 | 4.8, 2.2 |
| Sydney, 2,000 | Fairy Bower Pool | 9.2, 3.7 | 13.3, 4.7 | 3.6, 1.3 |
| Sydney, 2,000 | in flight | 12.1, 9.1 | 87.6, 24.4 | 4.4, 2.2 |
| Sydney, 8,000 | Opening view | 17.6, 7.7 | 38.5, 26.1 | 14.1, 4.7 |
| Sydney, 8,000 | Greater Sydney | 27.0, 14.0 | 40.3, 27.7 | 18.2, 6.9 |
| Sydney, 8,000 | Fairy Bower Pool | 17.1, 6.5 | 20.4, 7.4 | 12.7, 4.1 |
| Sydney, 8,000 | in flight | 25.3, 13.3 | 107.2, 28.7 | 14.8, 6.9 |

While loading, up to the first complete view:

| city, vehicles | longest task | main thread blocked |
|---|---|---|
| Byron, 2,000 | 236, 246 | 236, 238 |
| Sydney, 2,000 | 654, 245 | 1,681, 288 |
| Sydney, 8,000 | 627, 236 | 1,989, 331 |

At Sydney's opening and "Greater Sydney" one frame in twenty still took 20 ms or more after. The second piece, at the end, is about those.

## The profile by section

`tools/dev/cpu.mjs time` puts the benchmark's fleet, at any size, on a clock of its own and times each section. The views are the
opening, "street" (420 m from the centre of the first of the city's `views`) and "city" (the second of them). The camera is still.
One run of 90 frames a cell, with other sessions at work on the Mac; repeats moved a frame by 0.6 ms or so, 1.3 ms at 8,000
vehicles, and Byron's street with 500 vehicles, slower after in every section, is such a run.

Sydney:

| view, vehicles | in view | frame | 95th percentile | fleet | tiles, trees | people | labels | shadow, reflection | main passes |
|---|---|---|---|---|---|---|---|---|---|
| opening, 500 | 33 | 4.7, 3.9 | 6.5, 4.9 | 1.17, 0.74 | 0.86, 0.94 | 0.19, 0.05 | 0.21, 0.10 | 0.67, 0.70 | 1.57, 1.29 |
| opening, 2,000 | 98 | 7.1, 4.4 | 8.4, 5.4 | 3.94, 1.40 | 0.70, 0.72 | 0.43, 0.34 | 0.16, 0.07 | 0.31, 0.34 | 1.77, 1.63 |
| opening, 8,000 | 346 | 16.8, 8.4 | 18.1, 9.0 | 13.43, 5.01 | 0.60, 0.72 | 0.13, 0.04 | 0.16, 0.07 | 0.31, 0.35 | 1.78, 1.66 |
| street, 500 | 0 | 3.6, 2.6 | 7.4, 3.2 | 1.11, 0.35 | 0.62, 0.61 | 0.49, 0.36 | 0.69, 0.08 | 0.14, 0.18 | 1.38, 1.23 |
| street, 2,000 | 9 | 6.1, 3.6 | 9.7, 4.0 | 3.58, 1.18 | 0.57, 0.58 | 0.17, 0.04 | 0.59, 0.11 | 0.18, 0.20 | 1.38, 1.27 |
| street, 8,000 | 24 | 15.1, 6.8 | 18.5, 7.4 | 12.29, 4.12 | 0.50, 0.58 | 0.16, 0.03 | 0.58, 0.05 | 0.18, 0.21 | 1.49, 1.26 |
| city, 500 | 115 | 3.8, 2.6 | 5.0, 2.9 | 1.23, 0.43 | 0.64, 0.56 | 0.18, 0.01 | 0.17, 0.05 | 0.14, 0.16 | 1.37, 1.23 |
| city, 2,000 | 420 | 6.8, 3.9 | 7.8, 4.3 | 4.03, 1.46 | 0.60, 0.58 | 0.49, 0.30 | 0.18, 0.08 | 0.16, 0.17 | 1.44, 1.24 |
| city, 8,000 | 1,656 | 18.3, 7.2 | 19.6, 7.7 | 15.21, 4.90 | 0.54, 0.57 | 0.18, 0.01 | 0.15, 0.04 | 0.19, 0.15 | 1.55, 1.06 |

Byron:

| view, vehicles | in view | frame | 95th percentile | fleet | tiles, trees | people | labels | shadow, reflection | main passes |
|---|---|---|---|---|---|---|---|---|---|
| opening, 500 | 79 | 2.9, 2.3 | 3.3, 2.8 | 0.57, 0.33 | 0.87, 0.84 | 0.17, 0.10 | 0.04, 0.02 | 0.37, 0.34 | 0.80, 0.64 |
| opening, 2,000 | 310 | 3.9, 2.9 | 4.2, 3.6 | 1.83, 0.74 | 0.64, 0.86 | 0.07, 0.03 | 0.04, 0.02 | 0.15, 0.15 | 0.99, 0.96 |
| opening, 8,000 | 962 | 9.9, 4.3 | 10.8, 4.8 | 7.73, 2.37 | 0.64, 0.72 | 0.08, 0.03 | 0.05, 0.01 | 0.15, 0.14 | 0.98, 0.78 |
| street, 500 | 17 | 2.3, 3.1 | 3.6, 4.2 | 0.50, 0.30 | 0.59, 1.03 | 0.09, 0.05 | 0.20, 0.03 | 0.01, 0.02 | 0.94, 1.18 |
| street, 2,000 | 27 | 3.9, 2.8 | 4.6, 5.4 | 1.97, 0.91 | 0.58, 0.86 | 0.10, 0.04 | 0.13, 0.12 | 0.02, 0.02 | 0.95, 0.97 |
| street, 8,000 | 25 | 9.1, 4.1 | 10.2, 4.5 | 7.32, 2.37 | 0.54, 0.66 | 0.14, 0.10 | 0.12, 0.01 | 0.01, 0.02 | 0.86, 0.76 |
| city, 500 | 59 | 3.3, 2.2 | 4.5, 2.7 | 0.66, 0.18 | 0.79, 0.67 | 0.15, 0.09 | 0.22, 0.03 | 0.17, 0.17 | 1.31, 1.03 |
| city, 2,000 | 187 | 4.5, 3.0 | 5.3, 3.6 | 2.19, 0.73 | 0.67, 0.66 | 0.09, 0.04 | 0.14, 0.09 | 0.15, 0.18 | 1.13, 1.08 |
| city, 8,000 | 379 | 9.6, 4.7 | 10.8, 5.2 | 7.40, 2.42 | 0.58, 0.67 | 0.07, 0.04 | 0.13, 0.02 | 0.15, 0.18 | 1.08, 1.11 |

Sydney with the eye turning and drifting:

| view, vehicles | in view | frame | 95th percentile | fleet | tiles, trees | people | labels | shadow, reflection | main passes |
|---|---|---|---|---|---|---|---|---|---|
| opening, 2,000 | 90 | 7.1, 5.8 | 9.8, 7.7 | 3.72, 2.44 | 1.10, 1.00 | 0.20, 0.05 | 0.27, 0.18 | 0.61, 0.66 | 1.41, 1.22 |
| street, 2,000 | 9 | 6.2, 3.8 | 10.6, 5.2 | 3.59, 1.23 | 0.60, 0.60 | 0.25, 0.13 | 0.72, 0.12 | 0.19, 0.21 | 1.39, 1.29 |
| city, 2,000 | 374 | 7.0, 4.1 | 8.1, 5.0 | 4.14, 1.73 | 0.63, 0.59 | 0.19, 0.01 | 0.25, 0.22 | 0.16, 0.18 | 1.38, 1.26 |

Sydney with the processor at a quarter of its speed:

| view, vehicles | in view | frame | 95th percentile | fleet | tiles, trees | people | labels | shadow, reflection | main passes |
|---|---|---|---|---|---|---|---|---|---|
| opening, 2,000 | 100 | 29.8, 24.6 | 37.7, 27.5 | 15.42, 9.53 | 3.26, 3.81 | 0.68, 0.31 | 0.91, 0.49 | 2.80, 3.26 | 6.41, 6.03 |
| street, 2,000 | 9 | 31.3, 16.6 | 53.7, 19.2 | 17.72, 5.57 | 2.62, 2.52 | 0.78, 0.20 | 3.22, 0.32 | 0.90, 0.86 | 7.53, 5.87 |

People, in Sydney:

| | before | after |
|---|---|---|
| a new tile's nearest schools, mean and worst | 53 ms, 129 ms | 0.16 ms, 1.6 ms |
| the same at quarter speed | 223 ms, 554 ms | 0.61 ms, 8.8 ms |
| meshes three.js visits each frame, opening | 2,029 | 57 |
| their draws, opening | 0.16 ms for 53 | 0.06 ms for 54 |

## How the tool is used

    LB_CHROMIUM=<path to a Chromium> node tools/dev/cpu.mjs time http://localhost:8824/ perf=none,defaults fleet=500,2000,8000
    ... time ... move=1 | throttle=4 | city=byron (for a server started with CITY=byron)
    ... prof ...                   V8's CPU profile and allocation sample as well, by function
    ... diff ... perf=none,none,defaults views=opening     the picture; the second `none` is the control
    ... entry ... fleet=2000 cull=8                        what fleetCull changes as vehicles come into view

## What the audit had right and wrong

- **The fleet was the largest cost, for a reason the audit missed.** A bus asks its line for the kerb lane at seven places every
  frame. On ground not yet loaded the search finds nothing, keeps nothing, and is made again next frame. Over a whole city almost
  every bus is on such ground. At 2,000 vehicles this search and what it calls were about three quarters of
  the update.
- **Batches re-uploaded every frame**: true, but small; only the vehicles in view are sent. The bytes were the trails, written
  whole for every aircraft and ship in or out of view.
- **People cost little to draw**: about 50 draws and 0.15 ms, not 32 a tile. Their cost was three.js visiting thousands of hidden
  meshes, and the school search, which nobody had listed: every walking stream against every school in the city, once for each
  tile that arrives.
- **Labels**: writing transforms was the small part. At street level every placing (ten a second) walked 48,515 names and asked
  the ground's height for each street name.

## Switches

| switch | default | same picture | what it does |
|---|---|---|---|
| `fleetLean` | on | yes | The same sums without the repeats: no lane search until ground loads, a line walked from where the vehicle was, a trail out of view not written |
| `peopleLean` | on | yes | Tiles' data in shared textures, so no draw sets its uniforms again; three.js handed only the meshes being drawn; schools far from a tile passed over |
| `labelsLean` | on | yes | Names passed over by zoom and distance from plain arrays; the panels looked up only when labels are placed; a transform written only when it changes |
| `fleetCull:N` | 1 (off) | no, as below | A vehicle out of view is moved every Nth frame, by all the time since |
| `fleetFar:N` | 1 (off) | no | A vehicle in view that moves under half a pixel in N frames is moved only that often |
| `labelStep:N` | 0 (off) | no | A label moves only once it is N pixels out of place |
| `labelShadow` | `full` | no | `one` gives labels a single soft shadow in place of three, `none` gives none |

`hourIn` in `ui/dom.ts` has no switch: it keeps its answer for each minute, and the answer is only ever to the minute. It is in
both columns of every table here. It took 0.24 ms a frame.

### What `fleetCull` changes

A vehicle is brought up to date in the frame it may come into view, so how far along its line it is comes out the same. How far
through a turn or a lane change it is does not: those ease towards an aim that moves, and one step of eight frames lands
elsewhere than eight steps of one. `cpu.mjs entry` ran two fleets of 2,000 side by side, one culled at 8, for 1,500 frames of a
panning eye that cut to another view every 150. Of 107,772 vehicle positions drawn, 208 were more than a tenth of a pixel out and 58
more than half a pixel; two fleets both unculled gave 68 and 16. The most was 1.8 pixels, a bus over 3 m from its place just after a cut. Buses
were at most 7 m out and 11 degrees round, and settle within a second or two. It is off for that reason.

At 8,000 vehicles it takes the fleet from 5.0 ms to 2.8 at Sydney's opening and from 4.9 to 3.5 at the city view; at 2,000, from
1.4 to 1.0 and from 1.5 to 0.9.

## The same picture

- **Vehicles.** The transforms sent to the card, 2 and 20 seconds in, were compared before and after at the three views, with
  8,000 vehicles in Sydney and 2,000 in Byron. The same vehicles and cars were drawn (2,566 at most) and none was apart by as
  much as 0.0001 m.
- **Labels.** The same labels in the same places at the three views in both cities.
- **Pixels.** At both cities' street views and over Hyde Park no pixel differs. Elsewhere two runs of the old code differ from
  each other, since tiles arrive in a different order, and before and after differ by a like amount.
- **People.** In an earlier check, hiding them at three views chosen for people changed 2,000 to 4,800 pixels by more than 8 levels of
  255, so the comparison does see them.
- **Not covered**: playback, the underground view, the flow layer, and live feeds. Pictures were compared with the camera still.

`tests/frame-cpu.test.ts` holds the line walking, the shared textures and the school search to the plain ways' answers.

## Tried, and of little or no use

- **A whole tile of people in one draw** when every cell is in view. No view tried had such a tile. Removed, so people take as
  many draws as before; each costs about half.
- **`fleetFar:4`**, beside `fleetCull:8`, saved a further 0.2 to 0.5 ms at 8,000 vehicles, and alters the picture.
- `labelStep` and `labelShadow` have not been measured.

## Cost

People's shared textures come in pages of 10 MB, and the tile budget does not count a page's empty part. In Sydney 55 tiles took
four pages, 40 MB, where their own textures took about 32 MB.

## Second piece: the slow frames

On top of `067020d`. `node tools/dev/cpu.mjs slow <address> fleet=2000 over=12` watches the benchmark's flight and says which
sections its frames over 12 ms were spent on. In Sydney they were:

- **`Fleet.liftDecks`**, up to 25 ms four times a second: `City.deck` read every triangle of a tile's decks for each lookup, up to
  seven lookups a point.
- **`Fleet.buildLines`**, up to 29 ms: when any deck had been found, every route ribbon in the city was made again.
- **`Pools.build`**, up to 253 ms: an ocean pool built in the one frame the eye first came near. This was the Fairy Bower stall.
- **People tiles**, up to 58 ms: a class of link's weekly rhythm was made again for every stream, and its peak worked out again
  each time; then the slots were filtered sixteen times over to sort them into cells.

| switch | default | same picture | what it does |
|---|---|---|---|
| `deckGrid` | on | yes | A deck looked up among the triangles about the place (`decks.ts`) |
| `ribbonsRaised` | on | yes | Only the stretch of ribbon a deck was found under is raised, in place |
| `poolStaged` | on | yes, once built | A pool built about 3 ms a frame. Until it is done the bake's painted pool stands in, as it does farther off |
| `peopleAdd` | on | yes | Rhythms and their peaks kept from tile to tile; slots sorted into cells in one pass |
| `modelsLate` | on | yes | A vehicle model made when the first of its kind is drawn, not all of them at load |
| `onlyShown` | on | yes | three.js handed only the tile meshes being drawn |

`engine.mpp` keeps the canvas's height from `resize()`, without a switch.

### Before and after

`bench.mjs`, Sydney, `stops:3,hold:4,tier:high`, medians of three alternating flights; before is these six switches off. Milliseconds.

| | 2,000 vehicles | none |
|---|---|---|
| CPU 95th percentile, opening | 20.9, 5.5 | 20.3, 4.0 |
| CPU 95th percentile, Greater Sydney | 12.2, 10.7 | 8.8, 8.5 |
| CPU 95th percentile, Fairy Bower Pool | 4.5, 6.7 | 3.4, 5.5 |
| CPU 95th percentile, in flight | 23.7, 13.2 | 19.8, 11.1 |
| time between frames, 99th percentile, all stops | 31.0, 18.6 | 31.3, 18.6 |
| time between frames, 99th percentile, in flight | 40.0, 22.6 | 37.3, 20.3 |
| longest task while loading | 220, 108 | 226, 92 |
| main thread blocked while loading | 284, 132 | 257, 75 |

CPU medians at the stops moved by less than their spread. Fairy Bower's 95th percentile is higher because its pools are now built
over many frames; its worst frame fell from 160 ms to 41. First frame and first view read faster too, by less than or
about their spread.

Frames over 12 ms in one flight, before and after: opening 20 and 0, Greater Sydney 12 and 0, Fairy Bower 5 and 3, in flight 149
and 59.

`bench.mjs --pictures`, the six off against on: the same pictures at Sydney's first eight stops with 1,000 vehicles and Byron's
three with 300, at 1 pm and 9 pm. `tests/frame-cpu.test.ts` holds the deck lookup and the raised ribbons to the plain ways'
answers.

### What is left in flight

People tiles still took up to 20 ms, 40 while loading, and a third of the time was in no section. The third piece takes up both.

## Third piece: route lines and people tiles

On top of the merge of `ba3001e` and the plan's next commit.

| switch | default | same picture | what it does |
|---|---|---|---|
| `shapesReady` | on | yes | `Fleet.load` takes its lines from L's `City.shapes()`, made ready in a tile worker, and takes them up in stretches of about 5 ms with a turn of the page between. The fleet gets all of them at once at the end |
| `peopleStaged` | on | yes, once laid out | A people tile laid out about 4 ms a frame, in the order tiles came, and drawn only when whole. One dropped half way leaves nothing |

The people tiles stay on the main thread, in steps, rather than in the worker: a tile's plan is thousands of small objects that the page
reads all the time, and copying them back would cost the page much of what the worker saved.

### Before and after

Cold loads of Sydney, `high`, medians of three alternating; before is these two switches off. Milliseconds from navigation.

| | full speed | processor at a quarter |
|---|---|---|
| longest wait between frames | 343, none over 60 | 1,243, 254 |
| route lines in | 758, 826 | 2,667, 3,514 |
| first people tile | 898, 625 | 3,232, 2,515 |
| last people tile | 6,489, 7,025 | 10,402, 8,707 |
| loading drawing lifted | 3,251, 2,951 | 4,733, 2,886 |

The lift at full speed swung from 1,686 to 3,256 between runs of the same code, so read nothing into that cell.

`bench.mjs`, Sydney, 2,000 vehicles, `stops:3,hold:4,tier:high`, three flights each:

| | defaults | with `start,early,hold,coarse` |
|---|---|---|
| CPU 95th percentile, in flight | 12.9, 10.7 | 13.4, 11.1 |
| time between frames, 99th percentile, in flight | 20.0, 18.6 | 24.1, 20.0 |
| first view complete | 1,289, 1,041 | 613, 635 |

At the stops nothing moved. In one flight each, frames in flight over 12 ms went from 77 to 41, and the worst people tile from 36 ms in
one frame to about 12 (6.8 in flight): the 4 ms, the step that ends a tile, and the densities.

`tests/shapes.test.ts` holds the lines the fleet takes up to the plain ones, to the bit, and `tests/frame-cpu.test.ts` a tile laid out in
steps to one laid out at once.

### Pictures

`bench.mjs --pictures`, the two off against on, at Byron's three stops and Sydney's first eight, 1 pm and 9 pm: the same, but for Anzac
Bridge, which it marked as different (636 pixels by up to 9 levels at 9 pm). **That is the old page's own flicker.** With both switches off
on both sides the script gave the same 636 and 9 and the same mark. The scene there settles into one of a few states by the order things
load, and the one control load can land on the same state as the first. A mark at one view is worth running again with the same address
twice.

### The untimed third of the slow frames

It was not flight. The benchmark ends each stop with a spell at full speed in which it waits for the GPU after every frame
(`readPixels`, about 25 ms), and `cpu.mjs slow` counted those frames as in flight. It now names them apart. The second piece's "in flight, 149 and 59"
includes some 20 of them on each side. Of real frames in flight, a V8 profile puts the largest single cost at `getProgramInfoLog`, about 8 ms a slow frame: a
shader's first use, waiting for it to link. That is for L's warm-up.

## Fourth piece: the whole region, near trees, roads and allocations

On top of `865cafe`.

| switch | default | same picture | what it does |
|---|---|---|---|
| `maskOnce` | on | yes | A far tile's uniforms sent again only when its mask differs from the last tile's |
| `farList` | on | yes | The far tiles walked from a list made once, not by taking each one's name apart every frame |
| `nearLean` | on | yes | The nearest trees chosen without sorting every one in reach, and written straight into place |

Without switches, since the answers are the same: `RoadIndex` sorts a tile's roads into cells when a place is first asked about, and reads
materials from a table; `World.update` keeps its scratch vectors and map; `Pools.update` stops at once with no pool near.

### Where the whole region's time goes

Sydney at 165 km, no vehicles, `high`, medians of three rounds, milliseconds:

| | before | `maskOnce` alone | all |
|---|---|---|---|
| frame, median | 7.0 | 4.4 | 4.4 |
| `City.update` | 0.75 | 0.79 | 0.22 |
| drawing the 1,238 far-tile meshes | 4.0 | 1.7 | 1.9 |
| uniform calls | 3,459 | 1,299 | 1,299 |

Allocated: 896 KB a frame before, 292 after. In the benchmark (three flights, no vehicles) Greater Sydney's CPU median went from 6.6 to
3.9 and its 95th percentile from 7.2 to 4.7; in flight 5.8 to 3.5 and 9.4 to 8.0; the other stops moved by less than their spread or about it.

Each far tile set its mask (which near tiles stand in front of it) by having three.js send every uniform of its material again. At that
height nearly every mask is nought, so nearly every one of those was for nothing.

**What is left is the number of draws**: 1,262, at about 3 µs each here in three.js and the driver, whatever the tier. Nothing
in these files changes that. What would:

1. **Join far tiles.** Far ground, far water, far overlays and far buildings, sixteen tiles to a mesh, would make about 80 draws of
   1,238. The bake could write such a level for the region view, or `tiles.ts` could join loaded tiles; either way a joined tile needs
   positions from a shared middle, and no near tile may stand in it. By the figures above that is worth up to 3 ms of the 4.4 here.
2. **Leave out what does not show.** Overlays and buildings on tiles a few pixels across. This changes the picture, so it would be an option.

### Near trees

The audit's fear does not hold. At Cape Byron and in the Nightcap forest at 350 m, with the eye moving and 10,000 to 16,000 trees in
the tiles about it, `NearTrees` chose again in one frame of five, 0.6 to 0.7 ms at the median and 2.5 at worst: 0.04 ms a frame over
all. `nearLean` makes that 0.03. No rarer choosing was tried, since it would change which trees are drawn whole.

### `RoadIndex`

On eight of Sydney's ground tiles, once warm, 0.24 to 1.9 ms a tile became 0.05 to 0.44 when the tile arrives, and 0.1 to 0.75 the first
time a bus asks about it; a tile no bus comes to never pays that. The 11 ms seen before was the first tile, run before the browser had compiled the code.
Old and new gave the same answer to 96,000 questions on those tiles.

### Pictures

`bench.mjs --pictures` marked some views as different in both cities. Each was then loaded six times with the switches off and three
with them on, at 9 pm, at Byron's twelve stops and Sydney's eight. The old page itself settles into two to five pictures at eleven of the
twenty, by the order things load. At every one of the twenty the new page gave a picture identical to one of the old's at
least once, and where it gave others they differed by as much as the old one's differ among themselves.
One exception: at Byron's whole region the old page gave one picture six times, and one of the new page's three differed from it in six
pixels, a spot three wide. By day the old page had differed from itself there by two or three.

## In others' files

- `tiles.ts`: the import of `decks.ts`; `deck.at` in `Tile`; the `ONLY_SHOWN` flag above `EARLY`; one line in `deck()`; and one
  block of two lines near the end of `update()`, after `uKeep`.
- `tiles.ts`, third piece: `build()`'s line for `p` tiles gives `People.add` a function to be told the tile's bytes by.
- `tiles.ts`, fourth piece: `masked` in `build()`; `MASK_ONCE`, `FAR_LIST` and `FarTile` above `ONLY_SHOWN`; the two loops over `f` and `l` in
  `update()`; and `far()` above `evict()`.
- `engine.ts`: `cssH`, set at the end of `resize()` and read by `mpp`.
- `lanes.ts`: `RoadIndex` only. `LaneLine` is as it was: putting the lane search right there would have every bus ask again for each tile built, where
  `Fleet.lane` settles most of them with one look, so the fix stays in the fleet.

## Next here

Nothing large is left in these files. The far tiles' draws are the largest cost at a distance, and people's and vehicles' at the middle views
are each under 1.5 ms at 2,000 vehicles on this Mac. `sky()`'s small arrays were left: a few KB a frame.
