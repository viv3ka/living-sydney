# D: level of detail

Workstream D of `docs/PERFORMANCE_PLAN.md`, wave 2. 24 December 2026, on whole Sydney (37b4dc7c9f) and whole Byron (b5f08bdf44, welded and slimmed), an M1 Ultra, macOS,
Chromium 1228 on ANGLE Metal, a window of 1600×900 at 2x. Times are this Mac's; draws and triangles carry to other devices.

## What each view draws

`node tools/dev/detail.mjs <url> [--tier=high,mini] [--time]` counts every draw as three.js makes it, by kind of tile and by pass, with no vehicles. It draws the shadow map
and the reflection in the frame it counts, as a moving camera does, so its totals stand above the baseline's. Thousands of triangles, all passes together:

| High tier | Draws | Total | Trees | Near ground | Far ground | Buildings, full | Middle | Far |
|---|---|---|---|---|---|---|---|---|
| Sydney, opening view, 4.3 km | 581 | 9,590 | 2,000 | 1,670 | 320 | 3,940 | 560 | 820 |
| Whole city, 24 km | 141 | 1,920 | 0 | 0 | 590 | 0 | 0 | 1,230 |
| **Greater Sydney, 165 km** | **1,250** | **5,860** | 0 | 0 | **4,240** | 0 | 0 | 1,510 |
| Luna Park, 0.3 km | 336 | 6,390 | 3,520 | 530 | 300 | 970 | 0 | 580 |
| Anzac Bridge, 1.8 km | 354 | 5,250 | 2,050 | 670 | 220 | 1,430 | 20 | 640 |
| Sydney Heads, 6 km | 347 | 2,130 | 80 | 300 | 310 | 30 | 660 | 640 |
| Fairy Bower Pool, 0.2 km | 178 | 6,900 | 6,020 | 100 | 70 | 100 | 0 | 210 |
| Blue Mountains, 30 km | 129 | 410 | 0 | 0 | 290 | 0 | 0 | 10 |
| Byron, opening view, 4.3 km | 211 | 5,040 | 4,590 | 170 | 40 | 170 | 0 | 40 |
| Cape Byron, 1.5 km | 257 | 3,410 | 2,940 | 180 | 70 | 130 | 0 | 40 |
| **Byron, whole region, 150 km** | **815** | **1,170** | 0 | 0 | **1,030** | 0 | 0 | 130 |
| Ballina, 5 km | 366 | 1,340 | 340 | 390 | 70 | 350 | 80 | 60 |
| Lismore, 5 km | 419 | 1,140 | 240 | 320 | 60 | 400 | 20 | 40 |

Wollumbin, Mullumbimby and Nightcap Range draw 0.2 to 0.8 million in 246 to 310 draws. On mini the near views fall to a half or less (Sydney's opening view 162 draws, 2.6 million; Byron's 94,
0.24), but **the two whole-region views are the same on every tier: 1,250 draws and 5.86 million, 815 and 1.17.**

Ground covered on the screen, in pixels, for each triangle spent on it: the whole-region view has 0.8 in Sydney on high and 0.3 on mini, 2.4 and 0.9 in Byron.
Trees have 1.1 at Fairy Bower Pool, 1.7 at Byron's opening view and 2.7 at Cape Byron; Sydney's near ground and full buildings 2.8 and 2.9 at the opening view. Most others are above 5.

What a frame costs when the queue is drained after it, and with one kind left out, milliseconds (`--time`, one frame at a time, so slower than frames back to back):

| | Tier | Whole frame | No trees | No near ground | No far ground | No buildings |
|---|---|---|---|---|---|---|
| Greater Sydney | high | 14.3 | 14.3 | 14.1 | **6.4** | 12.5 |
| Greater Sydney | mini | 12.9 | 14.2 | 13.6 | **4.9** | 12.0 |
| Byron, whole region | high | 8.4 | 8.5 | 8.4 | **5.1** | 7.5 |
| Byron, whole region | mini | 7.5 | 7.7 | 7.8 | **3.9** | 6.7 |
| Sydney, opening view | high | 10.9 | 10.4 | 8.7 | 11.2 | 8.6 |
| Byron, opening view | high | 8.6 | **6.2** | 7.9 | 8.7 | 8.4 |
| Cape Byron | high | 7.8 | **5.5** | 7.1 | 7.4 | 7.0 |
| Fairy Bower Pool | high | 8.2 | **6.1** | 7.8 | 8.0 | 7.8 |
| Fairy Bower Pool | mini | 4.9 | 3.7 | 4.4 | 4.6 | 4.5 |

## Which would pay most

1. **(b), but beyond the far level rather than between near and far, chosen by (d).** The whole-region views are the dearest on the lowest tier, by more than twice, and no tier gives
   anything up there. Half their time is the CPU's, one draw at a time, which a phone feels most. The far ground is 8 of 13 ms. **Built, below.**
2. **(a) trees.** 2.1 to 2.4 ms at high's leafy views and up to 1.2 on mini. The cause is the near form: 85 triangles a tree, drawn out to 2.8 km on high, where a tree is a dozen pixels wide;
   the far form is 5 triangles. The shadow map draws the same 85, 2.5 million triangles at Byron's opening view, where one of its texels is about a metre. So before any impostor or merged canopy:
   the far form in the shadow map, and the near form chosen by a tree's size on the screen. Neither needs a bake; both change the picture a little. **Next, if wanted.**
3. **(c) buildings.** 2.3 ms at Sydney's opening view, 0.2 to 1 in Byron. Central Sydney's full tiles are the load (1.3 million triangles, three times over with shadow and mirror), and the middle level exists already:
   choosing it for shadow and mirror would come before simplifying anything.
4. **(b) a level between near and far ground.** Up to 2.2 ms at Sydney's opening view, 0.7 in Byron: worth less than the trees, and it wants a rebake.
5. **(e) front to back.** three.js already sorts opaque meshes so within each layer (land, overlays, water, buildings, trees). What is left is drawing buildings before the land they hide. I did not measure that.

## `region`: views of a whole region, off by default

`?perf=region:2` in a city that `tools/bake/region.py` has been run on. A 16 km square goes from sixteen far tiles, up to 64 draws, to three draws or fewer:

- its **land** is one coarse mesh of 250 m cells, its height read from the height texture the page has already, coloured from a map of the ground of one 31 m cell a texel;
- its **inland water** and its **buildings** are the far tiles' own triangles, all of them, in one mesh each.

The number is the screen-space error: a square is drawn so once a cell of the map is at most that many of the scene's pixels across. At 2 that is squares over about 68 km away on high and 40 on mini, always beyond where far buildings cast shadows.
On low and mini the map is kept at half size, 16 MB of GPU memory with its mipmaps in place of 64. The switch does nothing in a city without the level, and if the map does not come the far tiles are drawn as now.

Benchmark, `bench=stops:3,hold:3,fleet:0`, `perf=none` against `perf=none,region:2`, median of 3:

| | Tier | Draws | Thousand triangles | CPU, ms a frame | Full speed, ms |
|---|---|---|---|---|---|
| Greater Sydney | high | 1,262 → 106 | 5,857 → 1,906 | 7.9 → 2.5 | 8.2 → 4.0 |
| Greater Sydney | mini | 1,260 → 104 | 5,857 → 1,906 | 6.5 → 1.7 | 6.1 → 2.0 |
| Byron, whole region | high | 827 → 98 | 1,169 → 398 | 4.8 → 3.0 | 4.7 → 3.2 |
| Byron, whole region | mini | 825 → 96 | 1,169 → 398 | 4.3 → 2.1 | 3.5 → 1.6 |

The other two stops of each flight draw the same tiles with it as without; `bench.mjs --pictures` finds them the same, within its control. Their CPU medians moved by 0.3 ms or less either way, about the runs' own spread.

**What to look for.** The picture differs at whole-region views, by day a little, by night more: pictures in `docs/performance/detail/`, today's on the left.
- By day roads are fainter and smoother, and the finest speckle of streets is gone. Mean colour over the land is within 2% of today's.
- By night roads are even lines where they were broken specks. Their light is fitted to today's mean, and comes within 1% of it in Byron and 5% in Sydney on high, 6 and 9% on mini.
- The lights along runways and taxiways, a cluster of white and blue specks at each airfield by night, are gone.
- Coasts and narrow rivers follow 31 m cells, and ridges against the sky 250 m ones.
- Zooming through the hand-over changes a square at a time. I looked for seams at 45, 55 and 75 km out and saw none. Motion is for Viveka to judge.

**To put it on a city**, in place, after `slim.py` or on tiles of any version (Byron 7 s and 1.4 MB, Sydney 14 s and 6.0 MB):

```bash
.geo/venv/bin/python tools/bake/region.py web/public/byron/city
```

It adds `region.bin` and `r/`, changes no tile, and gives the city a new version, so a visitor's browser fetches the city afresh. A bake does it with `BAKE_REGION=1`, beside or without `BAKE_SLIM=1`. A page that does not know the level ignores it.

**In `tiles.ts`:** the import; `r` in `CityMeta.tiles`; one line each in `build` (kind `r`), `get` (its size) and at the end of `update` (`ONLY_SHOWN`); in `update`, the line before the loop over far tiles and the first line in it; and the new method `squares` above `evict`. All else is in `region.ts`.

**Loading.** The first view fetches no more than before. The squares and their map are asked for on the way out, from six tenths of the distance. Over a whole flight Sydney on mini
fetched 62.6 MB in place of 70.7 and Byron 9.7 in place of 11.0, since those tiers no longer need the far tiles of the whole region; on high, which fetches all the far tiles in the background whatever is drawn, 5.3 and 1.4 MB more.
Flown out from Sydney's opening view in two seconds, the whole region was complete after 2.5 s on high and 2.0 on mini, against 3.4 and 2.5 now (one run each). With the map withheld, the far tiles came as now, after 3.8 and 2.5 s.

## Tests

`tools/bake/tests/test_region.py` and `tests/region.test.ts` are new. `npm run typecheck` passes, and so does `npm test` with both whole cities in place, the level in them. Of the bake's Python tests I ran those of the packing, the comparison and the fixed order.
