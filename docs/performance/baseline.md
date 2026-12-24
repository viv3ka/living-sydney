# The baseline

24 December 2026, 11:28 to 12:06, commit 7fbd359 under `?perf=none`: every switch at the old behaviour. Apple M1 Ultra, macOS, Chromium 1228 headed through ANGLE Metal, a window of 1600×900 at 2x, 60 Hz. Sydney's city is 37b4dc7c9f; Byron's is 0bbd169873, whose building tiles are already welded, so it is not Byron as first baked.

Eighty flights: both cities, four tiers, no vehicles and 2,000, five times round in turn, each in a new browser with an empty cache on a local server.

    node tools/dev/bench.mjs "http://localhost:8821/?bench=stops:3,hold:3,tier:high,fleet:0&perf=none" … --n 5

Figures are medians of the five runs with the least and greatest. What each measures is in `M-measure.md`.

## Frame cost

In each cell, full speed above and CPU below, milliseconds a frame. The interval between frames is left out: at every stop of every flight but one its median was within 0.4 ms of the display's 16.7, and says nothing.

Sydney:

| tier, internal size | vehicles | Opening view | Greater Sydney | Fairy Bower Pool | CPU p95, all stops | CPU p95, in flight |
|---|---|---|---|---|---|---|
| high, 2733×1537 | 0 | 6.9 (6.5-9.0)<br>3.8 (3.5-4.0) | 8.8 (7.9-9.5)<br>8.5 (7.8-9.1) | 7.2 (5.8-13.5)<br>4.8 (4.6-5.5) | 20.9 (19.7-22.4) | 91.7 (85.1-96.5) |
|  | 2,000 | 9.1 (8.7-10.2)<br>7.3 (7.1-8.1) | 13.8 (13.3-15.8)<br>13.0 (12.1-14.5) | 10.8 (9.4-19.9)<br>8.6 (7.7-10.3) | 25.1 (24.4-26.4) | 95.1 (93.9-100.2) |
| medium, 2309×1299 | 0 | 6.0 (5.1-7.2)<br>3.3 (3.2-3.6) | 8.9 (7.8-15.8)<br>8.3 (7.5-22.5) | 4.7 (4.5-9.9)<br>4.0 (3.7-4.7) | 20.9 (10.5-40.0) | 86.2 (76.2-99.4) |
|  | 2,000 | 8.3 (7.8-10.1)<br>7.1 (6.6-7.2) | 13.3 (12.7-14.2)<br>13.3 (12.6-13.8) | 8.7 (8.3-11.9)<br>7.5 (7.0-8.3) | 19.2 (14.9-22.2) | 89.3 (88.1-93.0) |
| low, 1932×1087 | 0 | 4.2 (3.8-5.1)<br>2.0 (1.8-2.6) | 7.6 (6.9-8.2)<br>7.7 (7.2-8.1) | 3.6 (3.4-4.5)<br>3.1 (3.0-3.2) | 8.6 (8.1-8.9) | 72.2 (68.9-75.6) |
|  | 2,000 | 6.2 (5.7-13.0)<br>5.6 (5.4-6.1) | 12.7 (11.7-15.0)<br>12.2 (11.1-13.7) | 6.5 (6.2-8.8)<br>6.4 (6.1-6.8) | 13.2 (12.1-22.9) | 77.3 (73.8-79.5) |
| mini, 1633×919 | 0 | 2.9 (2.8-3.4)<br>1.5 (1.4-2.2) | 6.5 (5.5-7.0)<br>6.5 (6.1-7.0) | 3.2 (3.0-3.4)<br>2.7 (2.7-3.0) | 7.4 (7.2-8.0) | 49.9 (45.9-53.8) |
|  | 2,000 | 5.2 (4.7-6.1)<br>5.1 (5.0-5.3) | 12.6 (11.6-14.0)<br>12.9 (12.0-13.0) | 6.5 (6.2-7.0)<br>6.2 (6.1-6.6) | 13.5 (13.0-14.4) | 50.9 (48.8-52.9) |

Byron:

| tier, internal size | vehicles | Opening view | Cape Byron | Whole region | CPU p95, all stops | CPU p95, in flight |
|---|---|---|---|---|---|---|
| high, 2733×1537 | 0 | 4.5 (4.0-4.8)<br>2.2 (2.0-2.5) | 5.0 (4.8-5.4)<br>2.5 (2.3-3.1) | 5.2 (4.8-5.6)<br>5.0 (4.6-5.1) | 5.2 (5.1-5.3) | 5.1 (4.9-5.3) |
|  | 2,000 | 5.0 (4.8-5.7)<br>3.5 (3.1-3.8) | 5.1 (5.0-5.8)<br>4.2 (4.1-4.4) | 7.3 (7.2-7.7)<br>7.0 (7.0-7.6) | 7.5 (7.1-7.8) | 7.2 (7.2-7.6) |
| medium, 2309×1299 | 0 | 4.0 (3.9-4.2)<br>2.1 (2.0-2.9) | 4.2 (3.8-4.4)<br>2.8 (2.3-3.0) | 5.1 (4.6-5.1)<br>5.0 (4.7-5.3) | 5.1 (5.0-5.5) | 5.0 (4.9-5.4) |
|  | 2,000 | 4.3 (4.0-5.1)<br>3.2 (3.2-3.8) | 5.0 (4.8-5.5)<br>4.2 (4.1-4.4) | 8.1 (6.6-8.2)<br>7.0 (6.8-7.7) | 7.3 (6.9-8.5) | 7.2 (6.9-7.5) |
| low, 1932×1087 | 0 | 2.8 (1.8-3.0)<br>1.3 (1.2-2.6) | 3.1 (2.9-3.2)<br>1.7 (1.5-3.0) | 4.5 (4.2-5.4)<br>4.8 (4.7-5.4) | 5.1 (4.9-5.7) | 5.0 (4.9-5.4) |
|  | 2,000 | 3.2 (2.9-3.5)<br>2.5 (2.3-3.2) | 3.8 (3.3-5.1)<br>3.3 (3.2-3.9) | 6.6 (6.3-6.8)<br>6.7 (6.6-7.1) | 7.0 (6.8-7.3) | 7.0 (6.7-7.2) |
| mini, 1633×919 | 0 | 1.9 (1.5-2.0)<br>1.1 (1.0-2.3) | 2.3 (2.2-2.4)<br>1.7 (1.4-2.8) | 3.9 (3.5-4.9)<br>4.7 (4.7-4.9) | 5.0 (5.0-5.3) | 5.0 (4.8-5.2) |
|  | 2,000 | 2.5 (2.4-2.8)<br>2.4 (2.2-2.8) | 3.1 (2.8-3.2)<br>3.5 (3.0-3.7) | 6.6 (6.1-6.8)<br>6.9 (6.7-7.1) | 7.2 (7.0-7.5) | 7.0 (6.8-7.1) |

Draw calls and millions of triangles a frame, shadow and reflection included, without vehicles. These carry to other devices.

Sydney:

| tier | Opening view | Greater Sydney | Fairy Bower Pool |
|---|---|---|---|
| high | 488, 6.51 | 1,262, 5.86 | 147, 4.23 |
| medium | 345, 5.12 | 1,262, 5.86 | 142, 3.26 |
| low | 177, 2.42 | 1,260, 5.86 | 126, 1.97 |
| mini | 123, 1.70 | 1,260, 5.86 | 124, 1.34 |

Byron:

| tier | Opening view | Cape Byron | Whole region |
|---|---|---|---|
| high | 163, 2.14 | 231, 2.00 | 827, 1.16 |
| medium | 170, 0.77 | 222, 1.20 | 827, 1.16 |
| low | 96, 0.29 | 165, 0.63 | 825, 1.16 |
| mini | 75, 0.17 | 120, 0.47 | 825, 1.16 |

## Loading

Milliseconds from navigation, without vehicles; requests and MB up to the first complete view.

| city, tier | first frame | lifted, and first view complete | longest task | blocked | requests | MB |
|---|---|---|---|---|---|---|
| Sydney, high | 582 (540-882) | 3,484 (3,429-3,877) | 929 (816-952) | 1,837 (1,802-1,938) | 221 (220-236) | 24.2 (24.0-25.1) |
| Sydney, medium | 575 (554-815) | 3,061 (2,975-3,418) | 924 (804-954) | 1,688 (1,595-2,052) | 163 (156-168) | 19.2 (18.9-19.7) |
| Sydney, low | 554 (538-858) | 2,185 (2,162-2,531) | 826 (812-845) | 1,166 (1,156-1,273) | 119 (116-125) | 16.3 (16.1-16.8) |
| Sydney, mini | 551 (531-677) | 1,119 (1,111-1,252) | 256 (251-268) | 249 (246-379) | 88 (83-91) | 13.8 (13.6-13.8) |
| Byron, high | 578 (548-864) | 940 (908-1,214) | 251 (240-274) | 253 (239-301) | 161 (156-168) | 8.2 (8.2-8.3) |
| Byron, medium | 566 (551-604) | 854 (816-875) | 256 (240-260) | 248 (236-266) | 126 (122-130) | 7.9 (7.8-7.9) |
| Byron, low | 574 (559-796) | 772 (752-979) | 263 (248-264) | 260 (232-268) | 92 (92-94) | 7.0 (7.0-7.1) |
| Byron, mini | 834 (543-851) | 972 (679-987) | 258 (252-263) | 248 (241-261) | 72 (72-72) | 6.4 (6.4-6.4) |

## What it shows

- **People's tiles are the stalls in Sydney.** Building one (`city.build` of kind `p`) takes 64 to 93 ms on the main thread, median, and the first 790 to 900 ms. On the high tier they were 2,034 of the 2,151 ms spent building tiles while loading. They are the 0.8 to 0.9 s longest task there, whose cause `L-loading.md` left open, and most of the stalls in flight. The first is dear even on low, which builds two before the first view. Byron has no such tiles, and none of this.
- **`Fleet.liftDecks` takes about 19 ms four times a second** at Sydney's opening view on high (27 calls, worst 23 ms), with no vehicles at all. It searches the bridge decks under every route, of which 5,480 of 6,255 runs were still to do at the end, so the work goes on as the visitor moves. Low showed 1.8 ms there once its loaded tiles were done, and 17 ms in flight. This is what lifts CPU p95 above 20 ms on high and medium.
- **The far view costs the CPU the same on every tier.** Greater Sydney makes about 1,260 draws on all four and takes 6.5 to 8.5 ms of CPU; Byron's whole region 827 draws and about 5 ms. The tiers change nothing in it but resolution.
- **2,000 vehicles add 3.3 to 4.6 ms a frame in Sydney** to the `onFrame` callbacks, much the same on every tier and at every stop, though few are in view at Fairy Bower Pool. In Byron, where they have no lines to follow, 1.1 to 2.0 ms.
- **At the far views, and with 2,000 vehicles in most others in Sydney, this Mac waits on the CPU**: full speed and CPU time are nearly the same there. At the opening views without vehicles full speed is about twice the CPU time, and falls with the tier.

The first two were timed by wrapping the functions on a page of their own, one run on high and one on low, not in the 80 flights.

## Which numbers are noisy

- **CPU medians** are the steadiest: usually within 20% of the median over the five runs above 3 ms. Smaller ones, in Byron, sometimes doubled.
- **Full speed** is usually within 20%, but now and then a run caught another session at work: Fairy Bower Pool on high ran from 5.8 to 13.5. Its median stands; its greatest does not. At the far views on the lower tiers it can read a little under the CPU median, since a processor kept busy runs faster than one that waits for the display.
- **GPU query times** are not given: on the higher tiers they read two to three times full speed here, and swung from 10 to 48 ms at one stop.
- **First frame** falls in two groups, about 550 and 850 ms, on both cities, and everything after it moves with it. Compare medians of five or more.
- **Worst frames** were left out for the same reason. CPU p95 in flight is steadier.
- **Draws, triangles, requests and bytes** repeat within a few per cent. The opening view's triangles vary with whether the shadow was drawn in the middle frame.
