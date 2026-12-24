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

`tools/bake/tests/test_region.py` and `tests/region.test.ts` are new, and for the trees `tests/tree-forms.test.ts`. `npm run typecheck` passes, and so does `npm test` with both whole cities in place, the level in them. Of the bake's Python tests I ran those of the packing, the comparison and the fixed order.

# Trees: the cheap form sooner, and in the shadow map

A tree has three forms: whole, for the nearest 600 or fewer; near, 85 triangles; far, 5 triangles, each clump a disc turned to the eye. Two switches, **both off by default**, use the far form more. No bake, and they work in any city.

- **`?perf=treeShadow`**: the shadow map draws every tile's trees in the far form, its discs turned to the sun. The trees drawn whole still cast whole shadows. It saves only in frames that redraw the shadow, which is most of them while the camera moves.
- **`?perf=treePx:24`**: a tile's trees take the near form only where a tree 8 m across is at least that many of the scene's pixels wide at the tile's near edge, and never sooner than the tier's own distance. That distance is 12 pixels on high, 14 on medium, 17 on low and 20 on mini,
  so 24 changes high much and mini little. `treePx:40` keeps the near form for about the nearest 900 m on high; `treePx:9999` never uses it. A tile changes form as a whole, as now. Its shadows follow, so this saves in the shadow map too.
- Together: `?perf=treeShadow,treePx:24`.

## What they save

`detail.mjs --looks=… --sets=…`: 1 pm, each setting in turn on one page, 15 rounds, medians. In each cell, millions of triangles in a frame that draws shadow and reflection, and milliseconds a frame, back to back, with the shadow redrawn in every one, as when moving. The Mac is the one above.
Differences under about 0.15 ms are noise, on low and mini 0.3.

| Tier | View | Now | `treeShadow` | `treePx:24` | Both, 24 | Both, 40 | Both, never near | No trees at all |
|---|---|---|---|---|---|---|---|---|
| high | Cape Byron | 3.40, 4.3 | 2.15, 4.1 | 1.70, 3.7 | 1.27, 3.6 | 0.83, 3.4 | 0.83, 3.3 | 0.46, 2.8 |
| high | Byron Bay | 5.49, 4.5 | 3.19, 4.1 | 0.89, 3.5 | 0.89, 3.5 | 0.89, 3.5 | 0.89, 3.5 | 0.39, 3.0 |
| high | Minyon forest | 7.74, 5.0 | 3.73, 4.2 | 2.58, 3.5 | 1.74, 3.4 | 1.33, 3.2 | 0.91, 3.1 | 0.17, 2.5 |
| high | Nightcap forest | 3.96, 4.0 | 1.57, 3.5 | 0.81, 3.3 | 0.81, 3.3 | 0.81, 3.3 | 0.81, 3.2 | 0.19, 2.6 |
| high | Killara | 6.10, 4.0 | 4.19, 3.7 | 3.99, 3.7 | 3.15, 3.5 | 2.54, 3.3 | 1.94, 3.3 | 1.02, 3.0 |
| high | Lane Cove valley | 7.25, 5.2 | 4.80, 4.8 | 4.93, 4.5 | 3.68, 4.2 | 2.85, 4.0 | 2.44, 4.0 | 1.78, 3.3 |
| high | Wahroonga close | 6.42, 3.8 | 5.22, 3.6 | 4.92, 3.6 | 3.72, 3.4 | 3.62, 3.4 | 3.42, 3.3 | 0.86, 2.9 |
| high | Mosman | 5.95, 4.3 | 4.33, 3.9 | 4.15, 3.8 | 3.43, 3.7 | 2.87, 3.5 | 2.71, 3.4 | 2.43, 3.2 |
| medium | Cape Byron | 2.04, 3.4 | 1.36, 3.2 | 1.40, 3.1 | 1.04, 3.0 | 0.67, 2.8 | 0.67, 2.8 | 0.45, 2.5 |
| medium | Byron Bay | 1.94, 3.2 | 1.30, 3.0 | 0.66, 2.9 | 0.66, 2.9 | 0.66, 2.9 | 0.66, 2.9 | 0.37, 2.7 |
| medium | Minyon forest | 3.94, 3.7 | 1.97, 3.2 | 1.32, 2.8 | 0.97, 2.8 | 0.63, 2.7 | 0.63, 2.7 | 0.17, 2.2 |
| medium | Nightcap forest | 1.07, 3.0 | 0.43, 3.0 | 0.43, 2.9 | 0.43, 3.0 | 0.43, 2.9 | 0.43, 2.9 | 0.14, 2.5 |
| medium | Killara | 3.42, 3.2 | 2.49, 3.0 | 2.47, 3.0 | 2.01, 2.9 | 1.74, 2.8 | 1.24, 2.8 | 0.98, 2.7 |
| medium | Lane Cove valley | 5.18, 4.1 | 3.58, 3.8 | 4.11, 3.7 | 3.08, 3.5 | 2.38, 3.3 | 2.04, 3.3 | 1.68, 2.8 |
| medium | Wahroonga close | 4.15, 3.1 | 3.15, 2.9 | 3.71, 3.1 | 2.80, 2.9 | 2.73, 2.9 | 2.63, 2.8 | 0.77, 2.5 |
| medium | Mosman | 3.75, 3.3 | 3.07, 3.2 | 2.65, 3.0 | 2.52, 3.0 | 2.52, 3.0 | 2.38, 3.0 | 2.18, 2.8 |
| low | Cape Byron | 1.02, 2.6 | 0.71, 2.5 | 1.02, 2.6 | 0.71, 2.5 | 0.41, 2.3 | 0.41, 2.3 | 0.29, 1.9 |
| low | Byron Bay | 0.42, 2.5 | 0.42, 2.5 | 0.42, 2.3 | 0.42, 2.3 | 0.42, 2.4 | 0.42, 2.4 | 0.29, 2.2 |
| low | Minyon forest | 1.46, 2.6 | 0.90, 2.5 | 0.92, 2.1 | 0.63, 2.1 | 0.34, 2.1 | 0.34, 2.2 | 0.12, 1.8 |
| low | Nightcap forest | 0.18, 2.1 | 0.18, 2.2 | 0.18, 2.0 | 0.18, 2.0 | 0.18, 2.0 | 0.18, 2.1 | 0.10, 1.9 |
| low | Killara | 2.45, 2.8 | 1.90, 2.6 | 1.66, 2.6 | 1.50, 2.7 | 1.50, 2.6 | 1.08, 2.5 | 0.92, 2.2 |
| low | Lane Cove valley | 3.05, 2.9 | 2.20, 2.8 | 1.93, 2.8 | 1.64, 2.7 | 1.35, 2.7 | 1.35, 2.7 | 1.15, 2.3 |
| low | Wahroonga close | 2.74, 2.5 | 1.90, 2.5 | 2.61, 2.5 | 1.84, 2.5 | 1.78, 2.5 | 1.70, 2.6 | 0.71, 2.1 |
| low | Mosman | 2.40, 2.9 | 1.93, 2.8 | 1.70, 2.6 | 1.58, 2.5 | 1.47, 2.5 | 1.47, 2.6 | 1.35, 2.6 |
| mini | Cape Byron | 0.76, 2.2 | 0.52, 2.0 | 0.27, 2.0 | 0.27, 2.0 | 0.27, 2.0 | 0.27, 2.0 | 0.23, 1.7 |
| mini | Byron Bay | 0.25, 1.5 | 0.25, 1.5 | 0.25, 1.4 | 0.25, 1.4 | 0.25, 1.4 | 0.25, 1.6 | 0.21, 1.3 |
| mini | Minyon forest | 0.68, 1.8 | 0.44, 1.6 | 0.68, 1.8 | 0.44, 1.5 | 0.20, 1.4 | 0.20, 1.4 | 0.09, 1.3 |
| mini | Nightcap forest | 0.09, 1.5 | 0.09, 1.5 | 0.09, 1.5 | 0.09, 1.5 | 0.09, 1.5 | 0.09, 1.5 | 0.08, 1.5 |
| mini | Killara | 1.38, 2.0 | 1.25, 1.9 | 1.38, 2.0 | 1.25, 2.0 | 0.95, 2.0 | 0.87, 1.9 | 0.79, 1.8 |
| mini | Lane Cove valley | 1.60, 2.4 | 1.34, 2.4 | 1.60, 2.4 | 1.34, 2.1 | 1.08, 2.2 | 1.08, 2.2 | 0.97, 2.1 |
| mini | Wahroonga close | 1.82, 2.2 | 1.15, 2.1 | 1.73, 2.2 | 1.15, 2.1 | 1.11, 2.1 | 1.03, 2.1 | 0.66, 1.9 |
| mini | Mosman | 1.47, 2.1 | 1.38, 2.0 | 1.47, 2.0 | 1.38, 2.0 | 1.28, 2.0 | 1.28, 2.0 | 1.22, 1.9 |

- **High:** both at 24 save 0.5 to 1.6 ms of 3.8 to 5.2 when moving, and three fifths to five sixths of the triangles at Byron's views, 40 to 50% on the north shore. With the camera still, 0.2 to 0.6 ms, all of it from `treePx`.
- **Medium:** up to 0.9 ms. **Low:** at most 0.5. **Mini:** at most 0.3, about the noise, though triangles fall by up to two thirds at the Cape. This GPU makes light of triangles; a phone's may not, so the count is the better guide there.
- `treeShadow` alone: 0.2 to 0.8 ms on high, moving.
- `treePx:40` beyond 24: up to 0.2 ms more. Never near, beyond 40: 0.1 or less.

## What to look for

Pictures 7 to 11 in `detail/`: in each, today, `treeShadow`; below, both at 24 (40 on mini), both with no near form.

- `treeShadow` is hard to tell from today: 0.5 to 5.6% of pixels differ by more than 8 of 255 on high, at the edges of shadows and in crowns' shading of each other.
- `treePx` shows: in the far form crowns are a little smaller and rounder and stand on a bare trunk with no limbs, so open forest looks thinner. At 24 it is 0.5 to 27% of pixels on high, most at Minyon, where the forest is open and fills the view.
- On mini at 24 most views do not change; the Cape does.
- With `treePx`, a tile changes form nearer the eye than it does now, so the change is larger on the screen. I judged no motion.

## Impostors or a merged canopy: not worth a bake now

What either could still save is what trees cost once they are all in the far form: the last two columns. That is **0.3 to 0.7 ms on high, 0.1 to 0.5 on medium, 0.5 or less on low and 0.3 or less on mini**, and neither would save all of it, since the forest's pixels must still be shaded.
An impostor is 2 triangles to the far form's 5, and its picture must be read and lit, where a disc's is worked out. A merged canopy would replace instances where the forest is closed, but the bake's forests are thinned to 5,200 trees a tile, and between them the ground shows, so it would be a change of look before a saving.

Where trees are still dear is the ones drawn whole: 2.2 million triangles at Wahroonga close up on high, half of them in the shadow map. The next section is about those.

**In `tiles.ts`:** the two flags; two fields on `City`; `TREE1` in `update` and the line that adds a tree tile to `casters`; the method `shade`, before `squares`; one clause in `evict`.

# The nearest trees' shadows: `wholeShadow`, off by default

Up to 600 trees nearest the eye are drawn whole, about 2,000 triangles each, and again in the shadow map. Under **`?perf=wholeShadow:5`** the shadow map draws them in the far form, 5 triangles, with the rest of their tile; under **`wholeShadow:85`** in the near form.
The picture the eye sees of the trees themselves is as before. It works beside `treeShadow` and `treePx`: `?perf=treeShadow,treePx:24,wholeShadow:5`.

Close views, measured as above: millions of triangles, and milliseconds a frame moving. "Tiles cheap" is `treeShadow,treePx:24`.

| Tier | View | Now | `wholeShadow:85` | `wholeShadow:5` | Tiles cheap | Tiles cheap and `wholeShadow:5` |
|---|---|---|---|---|---|---|
| high | Cape Byron close | 6.44, 4.4 | 5.15, 4.3 | 4.32, 4.0 | 4.38, 3.9 | 3.10, 3.9 |
| high | Minyon close | 10.14, 4.5 | 8.86, 4.4 | 7.20, 3.9 | 5.24, 3.5 | 3.96, 3.3 |
| high | Wahroonga close | 6.42, 3.8 | 5.30, 3.9 | 4.92, 3.9 | 3.72, 3.5 | 2.60, 3.4 |
| high | Lane Cove close | 9.19, 4.3 | 7.90, 4.2 | 6.81, 4.0 | 5.63, 3.9 | 4.34, 3.6 |
| high | Fairy Bower Pool | 6.90, 4.2 | 5.68, 4.1 | 4.44, 3.9 | 4.81, 3.9 | 3.59, 3.7 |
| medium | Cape Byron close | 4.73, 3.7 | 3.81, 3.6 | 3.12, 3.4 | 3.37, 3.3 | 2.44, 3.2 |
| medium | Minyon close | 7.11, 4.1 | 6.19, 3.9 | 4.81, 3.5 | 3.70, 3.1 | 2.79, 2.9 |
| medium | Wahroonga close | 4.15, 3.1 | 3.34, 3.2 | 3.02, 3.2 | 2.80, 3.0 | 1.99, 2.9 |
| medium | Lane Cove close | 6.94, 3.8 | 6.01, 3.7 | 5.12, 3.6 | 4.12, 3.2 | 3.20, 2.9 |
| medium | Fairy Bower Pool | 5.50, 3.6 | 4.61, 3.7 | 4.27, 3.5 | 3.78, 3.4 | 2.90, 3.4 |
| low | Cape Byron close | 3.38, 2.5 | 2.74, 2.5 | 2.45, 2.3 | 2.23, 2.2 | 1.59, 2.4 |
| low | Minyon close | 5.05, 2.9 | 4.41, 2.9 | 3.24, 2.5 | 2.53, 2.0 | 1.89, 1.8 |
| low | Wahroonga close | 2.74, 2.6 | 2.33, 2.5 | 2.11, 2.3 | 1.84, 2.3 | 1.43, 2.3 |
| low | Lane Cove close | 4.80, 2.9 | 4.16, 2.6 | 3.41, 2.6 | 3.27, 2.5 | 2.64, 2.3 |
| low | Fairy Bower Pool | 3.48, 2.8 | 3.00, 2.6 | 2.71, 2.7 | 2.58, 2.5 | 2.10, 2.3 |
| mini | Cape Byron close | 1.98, 2.0 | 1.68, 2.0 | 1.42, 2.1 | 1.46, 2.0 | 1.15, 2.1 |
| mini | Minyon close | 3.02, 2.3 | 2.56, 2.3 | 1.53, 1.8 | 1.99, 2.2 | 1.53, 1.7 |
| mini | Wahroonga close | 1.82, 2.2 | 1.70, 1.9 | 1.50, 2.0 | 1.15, 1.9 | 1.03, 1.9 |
| mini | Lane Cove close | 3.88, 2.4 | 3.42, 2.3 | 2.76, 2.2 | 2.47, 2.2 | 2.01, 2.0 |
| mini | Fairy Bower Pool | 2.29, 1.9 | 2.25, 1.9 | 1.99, 1.8 | 1.55, 1.7 | 1.50, 1.8 |

- **`wholeShadow:5`** takes 1.5 to 2.9 million triangles out of a frame on high and saves up to 0.6 ms: most at Minyon, on every tier (0.45 to 0.6), about 0.3 at Cape Byron and Lane Cove but for Cape Byron on mini, nothing sure at Wahroonga. Part of it is the other trees of the same tiles, which cast the cheap shadow too.
  On top of `treeShadow,treePx:24` it adds up to 0.4 ms, mostly in forest.
- **`wholeShadow:85`** is not worth having: 0.25 ms at most, about the noise, and on top of `treeShadow` it costs, since whole tiles go back to 85 triangles.
- Seen from further off (Cape Byron at 1.5 km, Killara) few trees or none are drawn whole, and neither does anything.

**What to look for:** pictures 12 to 14 in `detail/`: today, `wholeShadow:85`; below, `wholeShadow:5`, all three switches. A shadow is four round patches and a trunk, without the limbs and the ragged edge, and crowns shade each other in rounder patches. 0.3 to 7.7% of pixels differ by more than 8 of 255 on high, most at Cape Byron close up.

## Better first: the whole trees that are out of the picture

**The 600 nearest the eye are mostly not in the picture.** The page looks down through a long lens, so what stands about the eye is beneath it and beside it. Of the triangles drawn as whole trees on high, those of trees in view were:

| | Whole trees' triangles, a pass | In view | Whose shadow could be in view |
|---|---|---|---|
| Wahroonga close | 1,113k | 102k | 103k |
| Lane Cove close | 1,289k | 13k | 20k |
| Fairy Bower Pool | 1,214k | 21k | 563k |
| Luna Park | 1,120k | 286k | 286k |
| Killara | 281k | 0 | 0 |
| Cape Byron close | 1,282k | 301k | 415k |
| Minyon close | 1,279k | 5k | 5k |

All of them are drawn, for the meshes hold trees from all round the eye and are never culled. On mini, Minyon draws 460k a pass and none is in view.

### `treeCull`: off by default, the picture unchanged

**`?perf=treeCull`** draws, of the trees chosen to be whole, those in the picture, and into the shadow map those whose shadow may be in it. The choice itself, and so where whole trees give way to clumps, is as it was. It is `NearTrees.view` in `trees.ts`, called after `update` from one line of `tiles.ts`.

**Shadows from off the screen.** A tree is taken as a ball round its trunk and crown. Its shadow lies within that ball moved down the sun's ray as far as the sea, the lowest thing a shadow falls on. A tree is left out of the shadow map only if the ball stays outside one plane of the picture all that way.
The map is kept while the camera moves a little, so the picture is widened for this by as much as the camera can move first: 14% of the distance to the focus and 7.5% of the tree's from the eye. The lower the sun, the more trees stay: at Minyon 567 of 600 with the sun 3° up, 94 at 22°, none of them in view.

- `tests/tree-cull.test.ts`: 60 random views and suns from 2° to 52°. Points all over every tree left out were followed down the sun's ray to the sea; none entered the picture, nor the picture after the camera had moved to the four corners of what the shadow map is kept for.
- Eight close views at 6:45, 7:30, 13:00 and 17:15, frozen, on one page. Off to on differs by what off to off does: nothing in 23 of the 32, and in the others at most 359 of 1.44 million pixels by 3 of 255, where off to off gave 341.
  To see that the pictures could have shown a mistake, I also left out every shadow from off the screen: up to 353,155 pixels changed, by up to 181. Pictures 15 and 16 in `detail/`: off, on, and that mistake.

**`bench.mjs --pictures`, `perf=none` against `none,treeCull`**, eight views at 7:00, 13:00, 17:00 and 21:00. Byron: 28 of 32 the same; the tool flagged Lismore at all four hours. Sydney: 29 of 32; it flagged Sydney Heads at three. **Neither is the switch's doing.** No tree is drawn whole at either, so it has nothing to leave out.
Turned on and off on one page, Lismore does not change by a pixel, and Sydney Heads changes by no more than off to off does, but for 2 pixels at 17:00. The differences come with loading the page anew, and two loads with the switch off show them too: at Sydney Heads one load had finer buildings in a corner than another; at Lismore specks of light along the streets, which I did not trace further.

**Turning and flying**, a real `?bench` flight between two close views, the camera circling at each (`tools/dev/overtrees.mjs`), 3 runs, medians. "Choosing" is `update` and `view` together, the mean over all frames.

| | | Thousand triangles, off → on | CPU p50, ms | CPU p95 | Choosing, ms | Full speed, ms |
|---|---|---|---|---|---|---|
| High | Minyon | 5,748 → 4,465 | 3.2 → 3.1 | 6.1 → 5.9 | 0.16 → 0.23 | 4.5 → 4.3 |
| | Minyon, on | 5,769 → 4,478 | 3.2 → 3.2 | 6.3 → 6.4 | 0.16 → 0.23 | 3.9 → 4.2 |
| | in flight there | 9,866 → 7,416 | 3.6 → 3.6 | 5.0 → 5.1 | 0.55 → 0.65 | |
| | Lane Cove | 5,204 → 3,994 | 3.7 → 3.7 | 20.8 → 20.6 | 0.07 → 0.13 | 4.9 → 5.2 |
| | Lane Cove, on | 4,810 → 3,708 | 3.8 → 3.7 | 7.7 → 7.7 | 0.06 → 0.12 | 5.0 → 4.8 |
| | in flight there | 8,263 → 5,991 | 5.6 → 5.7 | 74.0 → 76.3 | 0.39 → 0.46 | |
| Mini | Minyon | 1,433 → 969 | 2.4 → 2.4 | 4.3 → 4.2 | 0.04 → 0.08 | 2.6 → 2.1 |
| | Minyon, on | 1,699 → 1,235 | 2.4 → 2.4 | 4.2 → 4.2 | 0.04 → 0.08 | 2.1 → 1.9 |
| | in flight there | 1,429 → 991 | 2.2 → 2.3 | 4.2 → 4.5 | 0.10 → 0.15 | |
| | Lane Cove | 1,628 → 1,336 | 1.9 → 2.1 | 7.9 → 10.5 | 0.02 → 0.05 | 2.7 → 2.9 |
| | Lane Cove, on | 1,810 → 1,652 | 2.1 → 2.3 | 9.3 → 10.2 | 0.02 → 0.04 | 2.7 → 2.7 |
| | in flight there | 2,124 → 2,117 | 2.3 → 2.4 | 36.3 → 36.8 | 0.06 → 0.09 | |

- **Triangles** fall by a fifth to a quarter on high, a quarter to a third on mini at Minyon and up to a fifth at Lane Cove. The tables count the middle frame, which seldom redraws the shadow map; one that does saves again.
- **CPU: no saving, a small cost.** Sorting the trees by the view takes 0.05 to 0.1 ms a frame on high, 0.02 to 0.05 on mini. The frame's own medians move by 0.2 ms or less; on mini at Lane Cove both rose by 0.2, about the spread of the runs (1.8 to 2.4), and more than the sorting accounts for.
- **Full speed:** on this Mac a gain only at Minyon on mini, 0.25 to 0.4 ms, beyond the runs' spread. The rest go either way by 0.3 or less.

So it is worth most where triangles are dear, which this Mac is not. Whether to turn it on by default wants a phone.

**In `tiles.ts`:** the flag; the constant `NOT_WHOLE`; the field `wholeShade`; in `update`, the lines that add tree tiles and the near trees to `casters`; `shade`, which now takes the form.
