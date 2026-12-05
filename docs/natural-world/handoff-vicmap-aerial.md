# Vicmap Tree Urban as Melbourne's aerial survey: hand-over

Workstream G, 5 December 2026, on branch `claude/nature-melbourne-trees-211b2f`. Viveka approved the download that day:
the whole layer over Melbourne's map, on this machine. This supplies the two hooks the tree contract added that day
(`docs/NATURAL_WORLD_PLAN.md`, "Two more hooks"): an aerial survey among `TREE_SOURCES`, returned by `TREES`, and
`TREE_COVER`. The bake's side (masks, the 3 m rule, the panel's words, no scatter in a covered cell) is T's, merged here at
`779b3a1`. The whole city was baked with both once, compared and looked at ("The first full bake", at the end); nothing has
been packed, pinned or deployed.

The code is `tools/bake/cities/vicmap_trees.py`, named by `cities/melbourne_trees.py` and `cities/melbourne.py`; its tests
are `tools/bake/tests/test_vicmap_trees.py`.

## The fetch, and what came

    python tools/bake/cities/vicmap_trees.py fetch .geo/melbourne

The fetch asks Vicmap's GeoServer WFS (`https://opendata.maps.vic.gov.au/geoserver/wfs`, layer
`open-data-platform:tree_urban`) for CSV with four fields (height, canopy radius, the LiDAR's end date, the point), one
request at a time with half a second between, in 110 tiles of 16 by 16 of the cells `melbourne_trees` already used
(0.005 by 0.004 degrees, about 440 m a side) and pages of 5,000 within a tile. Each cell is kept as that module kept it,
`.geo/melbourne/misc/vicmap-trees/{x}_{y}.json`, `[[lon, lat, height m, canopy radius m, LiDAR year], ...]`; a cell already
there from the earlier ArcGIS fetch was left as it was. A finished tile is marked in `misc/vicmap-tiles/`, so a fetch
stopped part way resumes; `misc/vicmap-trees.record.json` records the whole. Nothing of it is in the repository.

| | |
|---|---|
| Began, ended | 11:09:17 and 11:51:31 UTC, 5 December 2026; no request retried |
| Requests | 1,435 |
| Over the wire | 592,655,933 bytes of CSV (GeoJSON would have been about 1.6 GB) |
| Points in the map | 6,836,775 in the map's 23,200 cells, read once: 6,836,772 (three copies on cells' edges dropped) |
| The WFS's own count for the map's box | 6,837,111; the cells hold 336 fewer (0.005%), the points on the box's edge |
| Cells | 1,967 kept from the ArcGIS fetch, 21,233 written |
| On disk | 283,025,332 bytes of JSON, about 41 bytes a point (330 MB with the file system's blocks) |

Six cells checked afterwards against the WFS's count for each cell's box, three kept and three written: the WFS counts one
to nine more in each, alike for both, the points within its tolerance of the cell's edges.

**Date.** Every point in the map gives 2018 as the end of its LiDAR. The points' fields say the heights come from the
LiDAR canopy model flown from 28 November 2017 to 27 October 2018 and the crowns from imagery of 23 October to 5 November
2019; the ISO record gives the layer's dates as 8 December 2018 to 3 November 2020 and its creation as 20 December 2021.

**Licence**, as read where it is published (DataVic's catalogue, `package_show?id=vicmap-vegetation-tree-urban-point`, 5
December 2026): "Creative Commons Attribution 4.0 International", for the record "Vicmap Vegetation - Tree Urban Point" of
the Department of Transport and Planning (record created 2 June 2023, last changed 30 November 2026). The ISO record says
the same (CC BY 4.0).

**Attribution.** The record has no attribution of its own: the catalogue's `attribution` field is empty and the record's
page shows none. Vicmap's licensing page sends readers to DataVic, and DataVic's copyright page (updated 14 November 2024)
says a dataset is credited as its record page asks under "Attribution", and where it asks nothing, at the least as "©
[the agency] and licensed for re-use under [the Creative Commons licence, named and linked]"; it warns that data changed
may ask more. So Melbourne's credits (`shared/cities/melbourne.json`) now read: "trees found from the air: © Department of
Transport and Planning (Vicmap Vegetation – Tree Urban), licensed for re-use under CC BY 4.0 [linked], which also lends
heights to the councils' trees; changed: points under 1 m or over 81 m tall, on roads, roofs, rail or water, or within
3 m of a council's tree left out". The masks and the 3 m rule are T's; the credit describes the city once T's bake has
applied them.

## The points as trees

`TREES` (`cities/melbourne_trees.py`) returns the councils' trees as before, then `vicmap_trees.trees(geo, bounds, 10)`:
every point of the layer inside `bounds` whose height lies in the window, with its place, its height, its crown (twice the
canopy radius; NaN where the layer gives none or more than 50 m), `name` and `common` empty, `basis` 2 (observed), `src`
10 and `hsrc` 0 (the survey measured the height itself). `TREE_SOURCES` gains an eleventh source after the ten councils,
so their trees keep their numbers:

    {id: 'vicmap-tree-urban', name: 'Vicmap Vegetation – Tree Urban', asof: '2017–19', licence: 'CC BY 4.0', kind: 'aerial'}

`asof` spans the LiDAR that measured the heights (November 2017 to October 2018) and the imagery the crowns were found in
(October and November 2019). Nothing else is done to the points here: the masks (roads, roofs, rail, water) and the
council's tree within 3 m that replaces one are the bake's, as the contract has it.

A point is read once. ArcGIS answered for each of its cells with the points on the cell's edges too, so a point on the
line between two cells it fetched sits in both files; where one of two neighbours came from ArcGIS and the other from the
WFS, the two copies differ in the seventh decimal. `twice()` drops the second copy of a point within 0.2 m of a cell's
edge that has the same height and radius as one already read: three in the map.

A cell over `bounds` that was never fetched stops the bake (`SystemExit`, naming the fetch command) rather than read as a
place without trees. A box bake (`.geo/melbourne/box-*`) reads the city's own cache.

**The window: 1 to 50 m.** Of the 6,836,772 points in the map, 6,699,457 (98.0%) are kept; 5 lie below the ground,
137,301 between 0 and 1 m, and 9 above 81 m.

| Height | Points |
|---|---|
| below 0 m (to −4.11 m) | 5 |
| 0 to 0.5 m | 93,167 |
| 0.5 to 1 m | 44,134 |
| 1 to 1.5 m | 57,684 |
| 1.5 to 2 m | 93,058 |
| 2 to 3 m | 403,125 |
| 3 to 5 m | 1,465,082 |
| median, 99th, 99.9th percentile | 6.88, 30.7, 60.7 m |
| 40 to 50 m | 17,201 |
| 50 to 60 m | 9,334 |
| 60 to 70 m | 6,085 |
| 70 to 80 m | 1,298 |
| 80.0 to 80.7 m | 21 |
| 92.8 to 181.4 m | 9 |

*The floor, 1 m.* In quarter-metre steps the counts fall from 61,979 between 0 and 0.25 m to 21,325 between 0.5 and 0.75 m,
then climb without a break to about 191,000 a step at 4.5 m. The spike at the ground is crowns the model saw in the 2019
imagery where the LiDAR, a year or two earlier, found bare ground: trees planted since, or no trees. Neither has its own
height. The floor sits just past the trough, where the trees' own distribution has begun, and is the same 1 m below which
`melbourne_trees` lends no Vicmap height to a council's tree. The 150,742 points of 1 to 2 m are kept: the model was
trained on trees above about 2 m (its ISO record), so these are most likely young trees in the new estates, measured
before they grew, and dropping them would leave the estates bare inside the cover.

*The ceiling, 81 m.* The tail runs without a break to 80.7 m and then stops; the next point is 92.8 m, and the nine beyond
it (to 181.4 m) all stand among the CBD's towers. Almost all of the tall points are the Dandenong Ranges' mountain ash: of
the points from 40 to 81 m, 96% stand east of 145.25°, and of the 16,723 above 50 m, 16,276. A ceiling of 50 m, the
`TALLEST` the councils' trees are held to, would have cut the ranges' tallest forest, inside the cover, where nothing
would take its place.

*What the window leaves in.* 447 points of 50 to 81 m stand elsewhere, and 944 of 40 to 50 m: on the Yarra's banks at
Warrandyte and Park Orchards, on the sides of the Maribyrnong's and Jacksons Creek's gorges (where a canopy model over a
steep slope reads the slope as height), and beside the CBD's towers. Neither height nor neighbours tell them from the
ranges' trees: they stand in clusters too (of points above 50 m, 83% elsewhere and 97% in the ranges have another point
above 30 m within 30 m), and only 5 to 20% of the points from 45 to 80 m stand inside a building's footprint (Overture),
so the roof mask will take few of them. They are about 0.02% of the points; the panel will call each a measured height.

Every point has a canopy radius (0.68 to 17.65 m), so every aerial tree has a crown; none is wider than 50 m (`WIDEST`).

## Where the survey reaches: `TREE_COVER`

Vicmap publishes no extent for the layer. Its catalogue record (DataVic, read 5 December 2026) and its ISO metadata
(metashare, record 51eba84d-7cb2-55bc-bf96-f10cb44bc923) give only a bounding box of Victoria (141 to 150° E, 39 to 34° S)
and a sentence: "Metropolitan Melbourne and the urban environment within four regional councils: Wangaratta, Sale,
Shepparton and Ballarat". The GeoServer offers no extent layer for it; its neighbours there are other things (the urban
growth boundary, the metropolitan regions, LiDAR and map-sheet indexes, forest density). So the cover is derived from the
points themselves.

`vicmap_trees.cover(geo, bounds)`, named `TREE_COVER` in the city's rules:

1. Every point of the layer is counted on a grid of 0.0005 by 0.0004 degrees (a tenth of a cell a side, about 44 by 44 m;
   1,450 rows by 1,600 columns over the map), believed or not: a point below the ground still shows the survey looked
   there.
2. The cells in the sea are added (Overture's ocean, which the bake also takes for its coast), so that treeless land
   between the survey's trees and the shore is enclosed. The 10 m DTM's empty cells were tried first and are not the sea:
   Vicmap's elevation model has values over the bay's shallows, which then read as treeless land.
3. The two together are closed by a disc of 7 cells (about 300 m): a gap narrower than about 600 m between the survey's
   points is inside it.
4. Every hole the result encloses is filled, however large: a treeless industrial estate, an airfield, a paddock between
   tree lines. A hole cut by the map's edge counts as enclosed where the survey reaches the edge on both sides of it within
   45 cells (about 2 km), as if the layer went on past the map, which here it does; a stretch reaching a corner of the map
   stays open.

It is worked out once over the whole map, then cut to the cells over `bounds`, so a box bakes as the whole city would. The
grid comes back as numpy `uint8`, rows north to south, its `south`, `west`, `north`, `east` the edges of the cells kept
(the map's own bounds for the whole map). The sea comes back covered too, where the bake places no trees anyway. It takes
about 6 seconds, most of it reading the 23,200 cells.

**What it covers.** 93.0% of the map's land: 3,191 of 3,430 km² (land here is all but Overture's ocean, so rivers and
lakes count). It leaves out three pieces, 239 km², in which the layer has not one point:

| Where | km² |
|---|---|
| the north-east corner, St Andrews and Panton Hill to Christmas Hills and Yarra Glen, behind straight, stepped edges | 185 |
| the tip of the Bellarine Peninsula (Greater Geelong, outside metropolitan Melbourne) | 47 |
| a stepped corner in the north-west, west of Sunbury | 6.4 |

The stepped edges are the layer's own (its processing tiles, by their shape); the bush and farmland behind them keep the
bake's scatter. Before the rule for the map's edge, six treeless paddocks cut by the west, north and east edges (3.2 km²,
none more than 1.4 km along the edge) were left out too; now they are inside.

Of the 4,422,497 trees the bake placed itself in `aced79d971`, 3,755,240 stand in covered cells and 667,257 do not.

## The councils' trees are unchanged

The first fetch took every cell within 4 m of each council tree that wanted a height, and a height is lent only
within 3 m, so no cell written now can hold a nearer point. To show it, `build()` was run before the fetch and after it,
and its arrays compared: all 701,880 council trees are identical in place, height, crown, `hsrc` and name, and the same
47,121 take Vicmap's height (`hsrc` 1). The cells already there were not rewritten.

## What the tiles should hold and weigh

Measured, not guessed: every tile written again with the bake's own codec (`tools/bake/codec.py`, LBT2 and gzip 9,
which writes the current tiles again byte for byte), each holding the councils' trees as they are now, Vicmap's believed
points less the 272,385 within 3 m of a council's tree, and the bake's own trees of `aced79d971` that stand outside the
cover, those last under the cap. Before T's masks (roads, roofs, rail, water), which will take some of Vicmap's points
and which were not estimated: this is the most the tiles should hold.

| | `aced79d971` | with Vicmap's trees |
|---|---|---|
| Tree tiles | 3,136 | 3,512 |
| Trees | 5,124,377 | 7,796,209 |
| the councils' | 701,880 | 701,880 |
| Vicmap's | none | 6,427,072 |
| the bake's own | 4,422,497 | 667,257 |
| Bytes | 35,629,656 | 57,634,046 |
| Bytes a tree | 6.95 | 7.39 |
| Largest tile | 73,569 | 87,677 |

A tile holds 2,077 trees at the median, 4,470 at the 90th percentile and 10,577 at the most (Royal Park, 9,350 of them the
council's). 379 tiles hold trees for the first time: the western plains' farmland, where no land use is mapped and the
bake drew none, and where Vicmap finds 190,194. 47 tiles pass the 5,200 cap on the city's trees alone, which the merge
keeps every one of: Royal Park and Parkville (the City of Melbourne's own lists, past the cap before), Doncaster and
Templestowe (Manningham's), and four in the ranges.

## For T

- `TREE_SOURCES[10]` is the survey, `kind: 'aerial'`; since T's hooks `trees.json` carries the kind, and the panel reads it.
- Through the current `tree_hook.Hook`, `TREES` for the whole map gives 7,401,337 trees in 28 s, the councils' build
  included, at a peak of 3.2 GB. The aerial ones come out as source 11 (from 1), `hsrc` 0, basis 2, no taxon, every one
  with a crown.
- The 3 m rule: 296,530 of the councils' 701,880 trees have a Vicmap point within 3 m (78,375 within 1 m, 125,596 at 1 to
  2, 92,559 at 2 to 3); 116,354 more have their nearest at 3 to 5 m, where a crown centred off its trunk may well be the
  same tree. In Royal Park, Vicmap adds 1,227 points beyond 3 m of the council's 9,350 trees.
- The tall residue above (447 points of 50 to 81 m outside the ranges) is the window's limit; a mask by slope would take
  the gorges' share, if it matters on the page.
- `TREE_COVER` is a numpy `uint8` grid; whole-map work is cached per `geo` within a process.
- A bake needs the whole layer fetched (`missing_cells`); without it `TREES` and `TREE_COVER` stop with the command to run.
  A box bake reads the city's cache, not the box's.

## The first full bake (5 December 2026, not packed)

Baked on `779b3a1` (this branch's reader and cover, T's hooks for them and Sydney's pools) with the inputs and the four
steps under "A full bake of Melbourne" in `handoff-melbourne-trees.md`, into `web/public/melbourne/city.new`. Version
`8b737dd5cc`. Not packed, not pinned, not deployed. T's rule for a council tree under a crown is still to come, and the
city will be baked again on it.

**Time and memory** (`/usr/bin/time -l`). `bake.py` 181 s, its trees read, the 3 m rule applied and the cover worked out
by 84 s; `shore.py` 1 s, `shapes.py` 12 s, `codec.py` 20 s: 214 s in all, against 148 s for `aced79d971`. The peak is
7.74 GB in one process, against 5.83 GB.

**The bake's log.** `trees from the air (Vicmap) 6699457`; `of them from the air 6427072 after 272385 gave way to an
inventory's within 3.0 m`; `the survey from the air covers 2197205 of 2320000 cells`.

**Against what was predicted** (the table under "What the tiles should hold and weigh", which stopped before the masks;
T's estimate is from the box of central Melbourne):

| | predicted | found |
|---|---|---|
| Vicmap's points kept by the reader (1 to 81 m) | 6,699,457 | 6,699,457 |
| given way to a council's tree within 3 m | 272,385 | 272,385 |
| taken by the bake's mask | not estimated (a third in T's box) | 1,081,608 (16.8%) |
| trees from the air in the tiles | at most 6,427,072 | 5,345,464 |
| the councils' trees | 701,880 | 701,880 |
| the bake's own trees | 667,257 | 712,024 |
| trees in all | at most 7,796,209 (T: 5.7 to 6.5 million) | 6,759,368 |
| tree tiles | 3,512 | 3,511: 378 new, 3 gone |
| tree tiles' bytes | at most 57,634,046 (T: 45 to 55 MB) | 51,808,897 |
| bytes a tree | 7.39 | 7.66 |
| trees a tile: median, 90th percentile, most | 2,077, 4,470, 10,577 | 1,813, 3,763, 10,211 |
| tiles past the cap of 5,200 | 47 | 8 |
| largest tile | 87,677 bytes | 83,985 bytes |

The bake keeps 44,767 more of its own trees than the estimate, all in 32 tiles that held 5,200 of them in `aced79d971`:
where the cover took some, the next in line fill the room under the cap, as the hook means them to. The 378 new tiles hold
185,121 trees, all from the air: the western plains' farmland, and the green-wedge valleys north-east of Eltham, where no
land use is mapped and the bake drew none.

**What the mask took, by kind.** The bake does not log this, so a scratch copy of `bake.py` (since deleted) baked the city
again, reading each tile's mask in its parts; its totals match the real bake's tiles exactly (6,427,072 in, 1,081,608
taken, 5,345,464 left). Each crown is given to the first of these that covers it:

| part of the mask | crowns taken | of those taken |
|---|---|---|
| roofs (buildings, widened by one 2 m cell) | 562,799 | 52.0% |
| roads (classes to 7, half their width and 1 m) | 504,648 | 46.7% |
| water (Overture's sea and water) | 11,986 | 1.1% |
| rail (4 m either side) | 2,122 | 0.2% |
| runways (half their width and 30 m) | 53 | 0.0% |

Counted without that order: roads 509,804, water 12,000, rail 3,012, runways 58.

**The fullest tiles.** Eight pass the cap, every tree in them the city's: Royal Park and Parkville, `t/-2_2` (10,211: 9,350
the council's and 861 from the air, 83,985 bytes), `t/-1_3` (8,467), `t/-2_3` (7,897) and `t/-1_2` (6,935); and four in
Manningham between Templestowe and Park Orchards (`t/19_2`, `22_3`, `18_3`, `17_5`: 5,206 to 5,343, three to four in five
from the air). 99 more stand at 5,200 exactly: 79 of them the bake's own alone, in the bush outside the cover, and 20 where
its own fill what the city's leave under the cap.

**`compare_city.py` against `aced79d971`** (13 s; the tool now counts a source of `kind: "aerial"` apart and matches the old
city's trees against the inventories' alone):

| Files | Found |
|---|---|
| `g/` 3,580, `f/` 250, `b/` 3,406, `m/` 3,406 | the same bytes, every one |
| `l/` 248 | 107 the same bytes, 141 the same triangles in another order |
| `height.bin.gz`, `places.json`, `shapes.json` and their `.gz`, `shore.bin.gz` | the same bytes |
| `meta.json` | `v` only, and the list of tree tiles: 378 added, 3 gone |
| `trees.json` | `sources` only: the survey added with `kind: "aerial"`; the same 1,007 taxa in the same order, no name changed |
| `t/` | 2,942 changed, 191 the same bytes, 378 new, 3 gone; the street lights the same in every tile |

Nothing outside the trees changed. All 701,880 of the councils' trees are matched by place, and not one differs in height,
crown, `hsrc`, name or the rest of `q` (`hsrc` 0: 498,803; 1: 47,121; 2: 155,956). Of the bake's own, 4,422,497 become
712,024; every one stands where one stood in `aced79d971`, except in the 30 tiles of the 32 above whose next trees in line
were never placed before. Read against `TREE_COVER` (`tree_hook.Grid` over the city's cover): 3 of the bake's own trees read
as inside a covered cell and 2 crowns from the air as outside, each within 2.2 cm of a cell's edge, where the tile's place,
kept to a sixteenth of a metre, crosses it. The 3 tiles gone held 2, 61 and 3 of the bake's own, now in the cover with no
crown.

**Sizes.** Tree tiles 35,630,213 bytes to 51,808,897 (+16.2 MB, +45%); `trees.json` 60,320 to 60,446; the city's files
315,476,815 to 331,658,148 bytes (+5.1%), 14,036 files to 14,411. Its tar should come to about 342 MB.

### In the browser

Headless Chrome on the dev server, at 2 pm (`lb.clock.setLight(14)`) on 5 December, and on 15 July for the new city;
`aced79d971` beside it on 5 December. The sheets are in the orchestrating session's notes folder, `vicmap-first-bake/`.

- **Northcote**, which no council lists: its tile went from 1,082 trees of the bake's own to 2,868 crowns from the air, in
  the gardens, the back yards and along the streets, none seen on a roof or a carriageway. In July the crowns standing in
  streets and gardens that drew a deciduous species from the city's mix stand bare.
- **Dandenong Road no longer steps.** In strips 50 to 550 m either side of it from 145.01° to 145.07° east, trees a square
  kilometre:

  | | Stonnington (north) | Glen Eira (south) |
  |---|---|---|
  | `aced79d971` | 966 (329 the councils', 638 the bake's own) | 1,566 (1,091 the councils', 475 the bake's own) |
  | now | 3,147 (329 the councils', 2,818 from the air) | 3,334 (1,091 the councils', 2,243 from the air) |

  From above, the two sides look alike.
- **Casey.** Cranbourne East, built in the 2000s: the gardens fill with crowns beside the council's street trees.
  Clyde North, an estate the imagery of 2019 seems to predate: it is bare but for the council's young street trees, and the
  paddock beside it gains its farm trees. See "What looks wrong".
- **The Dandenong Ranges.** At Sherbrooke, by the George Tindale Memorial Gardens, the houses, which stood on bare ground beside blocks of the scatter, now stand
  under tall forest, as they do. The tallest crowns in the city stand in these hills, 80.2 to 80.7 m, in Sherbrooke Forest and about Olinda.
  Kalorama's tile, the scatter at the cap of 5,200, holds 1,962 crowns: a tall open forest where the scatter drew a closed
  one.
- **The western plains' farmland**, treeless until now, shows its windbreaks, roadside rows and an orchard's grid. In July
  the windbreaks partly stand bare, being drawn from the street mix; most real ones are cypress and gums.
- **The north-east edge** (Panton Hill): the cover's edge shows as a change of hand, crowns on the surveyed side and, beyond
  it, the scatter's woodland blocks and bare paddocks; one woodland strip is cut where the cover stops.
- **The centre** looks as before, with a few more street trees.
- **The panel**, a crown from the air in Northcote, clicked and checked to be the tree aimed at: "Tree / Mapped from the air
  in 2017–19. Its species is not recorded, so it is drawn as one of the city's common trees. / Height about 9 m, measured
  from the air / Crown 6 m across / Observed · Vicmap Vegetation – Tree Urban".

### What looks wrong

- **Doubled trees.** A Smooth-leaved Elm of Yarra's in Fitzroy North, 15 m tall, has a crown from the air 5.4 m off, 15.9 m
  tall and 14 m across: two trees drawn, overlapping. In five tiles of Yarra and the City of Melbourne, 235 of 6,844
  council trees (3.4%) have a crown 3 to 8 m off whose radius reaches the trunk and whose height is half to one and a half
  times the tree's. T's coming rule takes these.
- **Roofs and roads.** None seen in these views; the mask took 16.8% of the crowns.
- **The tall points beside the towers.** 16,226 crowns over 50 m remain, 15,769 of them in the Dandenong Ranges. 46 over 30 m stand
  within 6 m of a building 25 m or taller whose height is within a quarter of theirs (Overture's heights and the City of
  Melbourne's 2023 footprints), 29 of them within 2.5 km of the centre: a tower's edge measured as a tree. They draw as
  columns 60 m tall: 68 m in Wesley Church's grounds in Lonsdale Street, 64 m against a 64 m building in Carlton (a click
  aimed at it picks the building), 62 m beside HWT Tower in Southbank. Dropping a crown over 30 m within 6 m of a building
  of like height would take them; the reader has no buildings, so it would read them itself or the bake's mask would.
- **Bare places inside the cover.** 169 km² of cells (44 by 44 m) that held two or more of the bake's own trees hold none
  now:
  - 52 km² in streets and gardens, most of it in estates built since 2019, where Vicmap saw paddock: Tarneit and
    Truganina, Wollert, Plumpton and Caroline Springs, Clyde. Wrong: their gardens have trees now.
  - 57 km² in parks: lawns and sports grounds where the scatter stood. Mostly right.
  - 60 km² in the bush. Rightly bare where it is native grassland the scatter had drawn as forest (Derrimut, Ravenhall,
    Craigieburn). Wrongly bare in the Dandenong Ranges National Park by Ferntree Gully and on Mount Dandenong's north side,
    where Vicmap's points are thin (372 a km² within 250 m, against 3,153 at Sherbrooke) and its forest now draws as open
    lawn with a few tall trees.

  Two changes to the cover would mend the wrong ones, both G's: leave out of it residential land where Vicmap has no point
  within about 150 m (the estates built since), and forest mapped as wood where Vicmap's points are far fewer than the
  scatter's. Neither is made; the orchestrating session may want them with the rebake.
