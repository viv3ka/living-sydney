# B. Bake and format: findings

Measured 24 December 2026 on an Apple M1 Ultra (20 cores, 128 GB), Chromium 1228 through ANGLE on Metal, 1600 × 900, quality
high. Four other sessions were working on the machine (load 20 to 29), so its milliseconds are rough; the counts are exact.

Boxes: Byron Bay town (-28.68,153.57,-28.61,153.65) and central Sydney (-33.90,151.17,-33.83,151.25). Whole cities: Sydney
37b4dc7c9f, and Byron as the orchestrator baked it on 24 December.

## Result

Every building tile (`b`, `m`, `l`) now has each vertex once (`tools/bake/weld.py`, run by `codec.py` as it packs a city). The
picture is the same to the pixel. Over the three kinds together:

| | disk | decoded, and held by the GPU | vertices | vertices shaded |
|---|---|---|---|---|
| Sydney, whole | 93.6 → 91.4 MB (−2%) | 670.9 → 560.2 MB (−17%) | 35.99 → 26.77 M (−26%) | 36.68 → 28.62 M (−22%) |
| Byron, whole | 13.0 → 12.6 MB (−3%) | 74.3 → 60.6 MB (−18%) | 4.09 → 2.94 M (−28%) | 4.14 → 3.11 M (−25%) |
| Sydney box | 5.37 → 5.40 MB (+0.6%) | 57.0 → 49.8 MB (−13%) | 2.61 → 2.02 M (−23%) | 2.91 → 2.47 M (−15%) |
| Byron box | 441 → 429 KB (−3%) | 2.81 → 2.32 MB (−17%) | 153 → 112 K (−27%) | 155 → 119 K (−23%) |

"Shaded" is the vertices worked out to draw each mesh once, through a first-in first-out cache of 16.

- Frame time did not move measurably. In two Sydney views the medians were 5.49 → 5.25 and 5.01 → 4.87 ms, while the old
  tiles' own medians ran from 3.2 to 8.5 ms over those views from one run to the next. The buildings' vertices alone (depth only, into 16 × 16 pixels, 1.6 million
  triangles) cost this GPU about 0.2 to 0.3 ms a frame. Whether slower devices gain is unmeasured; the counts above are what they would gain from.
- Decode time in Node, one thread, the Sydney box: `b` 29.4 → 28.8 ms for 71 tiles, `m` 16.0 → 12.7, `l` 4.0 → 2.6.
- The one tile that suffers is the densest: Sydney's `b/0_0` goes from 223 to 275 KB on disk, though from 9.2 to 8.6 MB decoded
  and from 301,448 to 253,346 vertices. Its hand-built models had very regular indices, which joining breaks up.
- Triangles fall by under 0.1% in Sydney (13,024 of 21.6 million in `b`) and not at all in Byron: those with two corners at one vertex.

There is no page switch, since the page's code is unchanged: the tiles are still LBT2, and a city packed before loads and draws
as it did. To compare, serve the old tiles and the new.

## Rebaking Byron

No rebake is needed. This joins a city already packed, in place, and gives it its new version:

```
.geo/venv/bin/python tools/bake/weld.py web/public/byron/city
```

It took 8 seconds on a copy of the whole of Byron (new version 0bbd169873) and 34 seconds on a copy of the whole of Sydney. A
bake from now on does it by itself: the Byron box baked again held the same buildings as the box joined afterwards. No live city was touched.

## The proof of the picture

`tools/bake/same_picture.mjs` opens one page on the old city, stops its clocks and random numbers, draws a view and reads it
back, exchanges the building tiles' geometry for the new city's through the page's own code, draws again, then puts the old back
and draws a third time as the control.

- Sydney box, 13 views by day and by night: 0 pixels differ in 25 of 26 pictures. The other (Anzac Bridge by day) had 1, and
  so had its control; with the trees left out it has 0, and its control 0.
- Byron box, 3 views by day and by night: with the trees left out, 0 pixels differ in all 6. With them, the night pictures are
  the same and the day ones have 0 to 1,309 pixels differing where the control has 1 to 1,590.
- That noise is the page's: one unchanged Byron scene drawn twice by day differs by as much (1,300 to 1,700 pixels at Cape
  Byron). I did not look for its cause. Anyone comparing pictures by day needs a control or `TREES=0`.

## Tried, and left as an option: ordering for the vertex cache

`BAKE_ORDER=1` for a bake, or `weld.py <city> order`, also puts dense models' triangles (runs of 256 or more of one style,
chance, height and tint) in Tipsify's order. It is off because it changes the picture: 0 to 242 pixels of 1.44 million in Sydney's
views, some by up to 88 of 255. Where two faces come to one depth the later one drawn is seen, and no new order keeps every such tie; keeping the
order within each connected solid did not cure it.

| Sydney box, `b` + `m` + `l` | disk | vertices shaded |
|---|---|---|
| as baked | 5.37 MB | 2.91 M |
| joined (adopted) | 5.40 MB | 2.47 M (−15%) |
| joined and ordered | 5.60 MB (+4%) | 2.21 M (−24%) |

No gain in frame time could be told from the noise here. It changes nothing in the Byron box, which has no run that dense.

Two related things were not adopted. Putting vertices in the order they are first used costs 7.5% more on disk in `b` after
ordering, because it mixes the bottoms and tops of walls that pack well apart. Ordering triangles to cut overdraw is a new order too, so
it would break the same ties; its effect on speed was not measured.

## The present format, by section

`python tools/bake/tile_stats.py <city>` prints this for any city. "Packed" is a section's planes gzipped alone.

| Sydney box | tiles | disk | decoded | vertices | triangles |
|---|---|---|---|---|---|
| ground `g` | 71 | 11.47 MB | 44.79 MB | 2,534,267 | 2,331,544 |
| far ground `f` | 6 | 0.68 | 2.19 | 129,479 | 106,661 |
| buildings `b` | 71 | 3.11 | 36.70 | 1,543,119 | 1,949,818 |
| mid buildings `m` | 71 | 1.73 | 16.63 | 862,856 | 885,931 |
| far buildings `l` | 6 | 0.52 | 3.68 | 204,131 | 204,932 |
| trees `t` | 71 | 0.89 | 1.34 | 109,160 trees | |
| paths `p` | 114 | 5.71 | 11.48 | 205,602 links | |

| Byron box | tiles | disk | decoded | vertices | triangles |
|---|---|---|---|---|---|
| ground `g` | 55 | 1.55 MB | 7.04 MB | 409,025 | 354,806 |
| far ground `f` | 9 | 0.15 | 0.52 | 30,486 | 26,252 |
| buildings `b` | 46 | 0.27 | 1.57 | 81,049 | 88,387 |
| mid buildings `m` | 46 | 0.15 | 1.07 | 62,871 | 52,885 |
| far buildings `l` | 9 | 0.03 | 0.16 | 9,291 | 8,197 |
| trees `t` | 49 | 0.96 | 1.61 | 161,194 trees | |
| paths `p` | 70 | 0.41 | 0.76 | 10,937 links | |

- Decoding is not a bottleneck here: the Sydney box's 71 ground tiles take 41 ms in all on one thread, its buildings 29 ms, and the
  worst single tile 6 ms. `npx tsx tools/bake/decode_time.ts <city>` measures it.
- In the Sydney box's ground, the overlays' positions are 7.7 MB packed of 11.5 on disk and their indices 1.9.
- Trees: positions and heights are 950 of the Byron box's 965 KB.

## The audit, checked

- Unwelded, unordered building geometry: true. `b/0_0` is 301,448 vertices, 465,616 triangles and 9.2 MB decoded.
- "No index" is not so: every mesh has one, but vertices are shared only within a wall ring or a roof.
- Byron differs from Sydney: whole, its ground is 74.8 MB on disk, its trees 35.1 and all its buildings 13.0. Items 2 and 3
  matter more there than this one.

## Early numbers for item 4

On four Sydney tiles, under gzip, LBT2's planes hold the vertices in fewer bytes than meshoptimizer's vertex codec (`b/0_0`
165 KB against 262, `b/-1_1` 16.0 against 19.2). Its index codec wins on dense models (`b/0_0` 43 KB against 56) and is about even on ordinary tiles;
it may turn a triangle's corners round, so its picture would have to be proved. Brotli, zstd, the filters and decode time are still to measure.

## Tests

- `npm run typecheck` passes. The bake's Python tests pass, with six new ones in `tools/bake/tests/test_weld.py`.
- `npm test`: 717 pass and 2 fail, and `tests/calendar.test.ts` cannot load. Two of these are this branch's before my change: Byron has
  no `shared/nature/calendar/byron.json` and no share card. The third counts Sydney's transit routes and fails on a box, which has 182 of
  the 300 it wants; with the whole of Sydney, buildings joined, in its place, it passes.

## Next

Item 2 (trees), then item 3 (ground overlays).
