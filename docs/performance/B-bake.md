# B. Bake and format: findings

Measured 24 December 2026 on an Apple M1 Ultra (20 cores, 128 GB), Chromium 1228 through ANGLE on Metal, 1600 × 900, quality
high. Four other sessions were working on the machine (load 20 to 29), so its milliseconds are rough; the counts are exact.

Boxes: Byron Bay town (-28.68,153.57,-28.61,153.65) and central Sydney (-33.90,151.17,-33.83,151.25). Whole cities: Sydney
37b4dc7c9f, and Byron as the orchestrator baked it on 24 December.

## First hand-back: buildings

Every building tile (`b`, `m`, `l`) now has each vertex once (`tools/bake/weld.py`, run by `codec.py` as it packs a city with `BAKE_SLIM=1`). The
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

## Second hand-back: ground and trees in tile version LBT3

`tools/bake/slim.py` packs ground (`g`), far ground (`f`) and tree (`t`) tiles as LBT3, which the page tells from LBT2 by the first four
bytes. It leaves out what the page can work out:

- **Heights.** The bake rounds its height grid to sixteenths of a metre and lays the land, the overlays and the trees on it, and the page has
  that grid from `height.bin`. A cell is 500 sixteenths across, so the drawn ground can be worked out in whole numbers, the same in
  Python and on the page. Tiles hold the difference: none for all but 50 of 540,832 overlay vertices in a twelfth of Byron.
- **The land's repeated corners.** Its cells each had corners of their own, 71% of its vertices in that sample. They are joined, and the land's cells
  put in a regular order. Joining alone made the ground's files larger; joining and ordering make them much smaller.
- **The random order of trees.** Trees are held in strips 16 m deep, west to east, each with its place in the old order.

| Bytes on disk, MB | ground | far ground | trees | the three |
|---|---|---|---|---|
| Byron, whole | 74.8 → 38.7 (−48%) | 7.4 → 4.4 | 35.1 → 27.2 (−22%) | 117.3 → 70.3 (−40%) |
| Byron, `shuffle` | the same | the same | 35.1 → 17.9 (−49%) | 117.3 → 61.0 (−48%) |
| Sydney, whole, `shuffle` | 257.0 → 189.7 (−26%) | 24.3 → 17.9 | 144.9 → 74.6 (−49%) | 426.2 → 282.3 (−34%) |

| Ground and far ground | decoded, and held by the GPU | vertices | vertices shaded |
|---|---|---|---|
| Byron, whole | 473.6 → 287.4 MB (−39%) | 29.2 → 13.7 M (−53%) | 30.9 → 16.3 M (−47%) |
| Sydney, whole | 1,152.7 → 962.8 MB (−16%) | 66.2 → 50.4 M (−24%) | 72.8 → 58.1 M (−20%) |

**`shuffle` is an option and changes the picture.** It drops the trees' old places too, and the page shuffles them itself. The trees are the same, but where the page
draws only the first part of a tile's trees it draws other ones: up to 555,000 of 1.44 million pixels differ in Byron's opening view, none at
Luna Park, where all are drawn. No order that packs can keep the old sample without saying what it was, which is what the
default pays 9.3 MB for in Byron. The new samples are as even: over 184 Byron tiles the unevenness of the first 22% and 50% is
0.93 and 0.91, against 0.96 and 0.97 for the old order, where pure chance is 1. Half the bytes was the aim, and only this reaches it. Hers to judge.

Commands, on a packed city, in place (`shuffle` can also be given later, to a city already converted without it):

```
.geo/venv/bin/python tools/bake/slim.py web/public/byron/city
.geo/venv/bin/python tools/bake/slim.py web/public/byron/city shuffle
```

Byron took 9 seconds and Sydney 26. A bake does the first with `BAKE_SLIM=1`, and the second with `BAKE_SHUFFLE=1` beside it. **The page must be deployed before or with the tiles:** an
older page refuses LBT3 tiles, so a page left open from before shows no ground or trees in tiles it loads after the change, until it is reloaded.

### Proof

- The converter reads every tile back and compares it with what it was before it keeps it.
- `tools/bake/same_tiles.ts` reads both cities with the page's own decoder: 0 of 15,891 tiles differ in Byron by default, 0 of 15,891 with
  `shuffle` and 0 of 18,119 in Sydney with `shuffle`, its trees and the land's triangles compared as sets.
- Pictures (`same_picture.mjs`, which now exchanges every kind of tile), by default, both boxes, 16 views by day and night. With ground alone and no trees, 31 of
  32 are the same to the pixel and one has 1 pixel, as has its control. With everything exchanged, the rest are the same but for Byron's
  daylight flicker and three Sydney pictures of 1 to 3 pixels: one has the same in its control, and the other two came out the same when taken again.
- The Byron box baked again through the codec holds the same ground and tree files, byte for byte, as the box converted.

### Cost

In Node on this Mac, one thread. The heights are put back on the main thread, in `build`: 0.03 ms for an average Byron ground tile, 0.32 for one
in central Sydney and 0.7 at worst. The worker takes 0.67 ms for a central Sydney ground tile where it took 0.58, and up to 0.2 ms for a
tree tile where it took 0.02 to 0.03, most of that the shuffle. If the main thread's share shows on a slow phone, the worker could do it given the height grid; that is L's file.
Frame time was not measured again.

## Item 3, merging coplanar overlay triangles: not worth doing

Two triangles can only become one, with the surface unchanged, where they are alike in every attribute and lie in exactly one plane. Pairs
that do are 10.3% as many as the overlays' triangles in Byron and 2.8% in Sydney, and each merge removes one triangle at best. Most
of those cannot go: a merge must also remove a vertex, and only 1.2% of vertices in the Byron sample and under 0.1% in Sydney lie inside such a surface.
Those on its outline are corners of its neighbours too, and taking them from one side opens cracks. Heights rounded to a sixteenth of a metre are what
puts neighbours out of plane. Merging within a sixteenth would reach 15% of Sydney's triangles at most and would change the picture. What made the overlays heavy
on disk was partly their heights, which are now gone.

## Why Byron has trees in only 1,844 of its 5,322 ground tiles

Yes: bush that OpenStreetMap does not map as such is bare. Without LiDAR, a tree inventory or a vegetation map, which Byron's rules do not
give, the bake places trees only on OpenStreetMap's woods, reserves, scrub, parks, cemeteries, golf courses, housing and
campuses (`bake.py` `TREE_LAND`), and its own single mapped trees. The 3,478 tiles without trees hold 3,441 km² of land. Mapped on them are 204 km² of
wetland, 34 of grass, 21 of reserve and under 1 of wood; the rest is drawn as plain land, whether it is pasture, cane or forest.

Where woods are mapped they are thinned. A square kilometre of wood asks for 20,000 trees and a tile stops at 5,200 (`tree_hook.CAP`), and 777 of the
1,844 tiles are at that cap. Sydney has the State's vegetation map and Byron does not. I changed nothing.

## Item 4, the codec trial: keep the tile format; Brotli on the wire is the one saving worth having

**Meshoptimizer's codecs: not adopted.** Trialled at version 1.3.0 on the two boxes, over LBT3, so they gain from the heights left out as the page's own form
does. Every form was decoded and compared triangle by triangle and tree by tree. MB on the wire, all tiles but paths:

| Form | Byron box gzip | Brotli | zstd | Sydney box gzip | Brotli | zstd |
|---|---|---|---|---|---|---|
| LBT3 ground and trees, joined buildings (now) | 2.52 | 2.23 | 2.36 | 16.38 | 14.30 | 14.94 |
| the same, triangles in the index codec | 2.39 | 2.14 | 2.27 | 15.54 | 14.02 | 14.51 |
| vertices in the vertex codec as well | 2.42 | 2.32 | 2.38 | 16.18 | 15.40 | 15.70 |

- The index codec saves 5% under gzip and 2 to 4% under Brotli. It turned the corners round in 36% of Byron's triangles and 40% of Sydney's, so its picture would
  have to be proved. Its form that keeps the corners (`encodeIndexSequence`) saves nothing on the ground, the largest part.
- The vertex codec (version 1, level 3) is quicker and no smaller than the page's planes. It takes the central Sydney ground tile from 0.67 to 0.38 ms in the worker and
  the whole Sydney box from 97 to 57 ms, shared among up to three workers. The decoder adds 29 KB of script, 8 zipped.
- The filters were not run. They turn floating-point normals, rotations, colours and the like into fewer bits; a tile holds none, only small whole numbers.
- Numbering buildings' vertices by first use, as LBT3 does the ground's, saves nothing over the box: `b` grows and `m` shrinks.

**The compressor.** The same files packed otherwise, with nothing changed in the page. gzip is at level 9, Brotli at 11 and zstd at 19:

| MB | gzip (now) | Brotli | zstd |
|---|---|---|---|
| Byron whole, LBT3 | 97.3 | 86.8 (-11%) | 91.1 (-6%) |
| Sydney whole, LBT3 with `shuffle` | 466.2 | 411.9 (-12%) | 431.0 (-8%) |
| of which Sydney's `b` and `m` | 96.6 | 73.6 (-24%) | 78.7 (-19%) |
| unpacking the Sydney box, without paths, ms | 93 | 188 | 63 |

Unpacking was timed on one quiet thread of Node, with Brotli at quality 9 there; decoding in a worker of Chromium. Both are this Mac's times, not a phone's.

**Recommendation.** No new tile version. If the bytes matter, put a Brotli file beside each `.gz` and serve it to browsers that ask for it: 11 to 12% less to fetch,
for about 0.7 ms more unpacking for a central Sydney ground tile and under 0.2 for a Byron one. It is a change to `server/src/main.ts` (`file`, which now sends a tile's `.gz` to everyone),
to the packing and to the city archives, none of them mine, and it nearly doubles a city's room on the server, since gzip stays for browsers
without Brotli. zstd unpacks quickest, but Safari has it only in recent versions ([caniuse](https://caniuse.com/zstd)) and it saves less. Live Sydney and Melbourne are still LBT2, whose size under Brotli was not measured.

To repeat it, with the `meshoptimizer` npm package unpacked somewhere (it is not a dependency):

```bash
UV_THREADPOOL_SIZE=16 npx tsx tools/bake/codec_trial.ts <package> <city folder> out=<folder>
node tools/bake/decode_trial.mjs <package> <folder>
```

## The bake's switch

`BAKE_SLIM=1 npm run bake` ends with buildings joined and ground and trees in LBT3; `BAKE_SHUFFLE=1` and `BAKE_ORDER=1` count only beside it. Without it a city packs as it did
before this work. Until this commit `codec.py` did both to every bake, asked or not. Checked by packing one raw Byron box four ways: without the switch every file is the
same bytes as from the codec before any of this work, and with it the same bytes as `weld.py` then `slim.py` run by hand, city version included.

## Tests

- `npm run typecheck` and `npm test` pass with the whole of Sydney in place, its ground and trees in LBT3. With a Sydney box in place one test fails, since it counts the whole city's transit routes.
- The bake's Python tests pass. New: `tests/test_weld.py`, `tests/test_slim.py` and, for the page's decoder on the same fixture, `tests/slim.test.ts`.

## Next

The brief's items are done. Left as ideas: the Brotli files above; and paths (`p`, 12 MB in Byron, 80 to 89 in Sydney) could lose their heights as the ground did, if the walking code's owner agrees.
