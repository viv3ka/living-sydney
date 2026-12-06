# Sydney's bush: hand-over

The second item of workstream F of `docs/NATURAL_WORLD_PLAN.md`, written 5 December 2026: a likely species for each of the
bake's own trees that stands in native vegetation, estimated from the plant community the NSW State Vegetation Type Map puts
there and that community's trees in BioNet's survey plots. `TREE_POOLS(geo, bounds)` gives the grid and pools for any box
of the map, from the cache, in a fraction of a second, and T's hook (`tools/bake/tree_hook.py`, merged at `779b3a1`) draws
each tree's species from them. Part two baked the whole of Sydney with them, compared it with the live city, looked at it
and packed it: `release/living-sydney-city-c9d40c528a.tar` ("The whole city, baked", below). On 6 December each pool entry
took a stratum and the city was baked again with T's bands: `release/living-sydney-city-735496ff8a.tar`, now pinned in
`deploy/cities/sydney.env` ("Sydney baked with the strata"). Nothing is pushed or deployed.

## What the bake gets

`tools/bake/cities/sydney.py` now takes `TREES` from `cities/sydney_trees.py`, as before, and `TREE_SOURCES` and `TREE_POOLS`
from `cities/sydney_bush.py`.

- `TREE_SOURCES`: 178 sources. The first is the City of Sydney's inventory (`cos-trees`), unchanged and still number 0, so
  the council's trees keep `src` 0. Then one source a community, in order of PCT id:
  `{id: 'nsw-svtm-extant-pct', name: 'State Vegetation Type Map', asof: '2025', licence: 'CC BY 4.0', kind: 'map',
  community: 'Sydney Coastal Sandstone Gully Forest'}`. The contract's sentence then reads "estimated from the State
  Vegetation Type Map (Sydney Coastal Sandstone Gully Forest)".
- `TREE_POOLS(geo, bounds)` returns `{south, west, north, east, grid, pools}`. `grid` is a numpy `uint16` array, rows north
  to south and columns west to east, 0 where the map shows no native vegetation or a community with no pool. `pools[0]` is
  `None`; `pools[i]` is `{src: i, taxa: [(name, common, weight), ...]}`, the weights summing to 1, heaviest first.
- The grid's cells are 1/10,000 of a degree each way. The box asked for is widened to whole cells and held to the map, and
  the bounds returned are the cells' own, so they can differ from those asked by less than a cell. The whole map is 5,000 by
  11,300 cells, 113,000,000 bytes in memory: a bake that runs workers should load it once and share it, not copy it to each.
- Times, from the cache on this Mac: the whole map's pools 0.2 s; a 500 by 500 cell box 0.1 s.

How the pools are made is `tools/bake/cities/sydney_bush.py`; what it made is in the repository:

- `tools/bake/trees/sydney-bush.json` (439 KB): each of the 191 communities with its class, formation, plots, traced area and
  either its pool (each taxon with the BioNet rows it came from: spelling, frequency, cover score) or the reason it has none.
  `TREE_SOURCES` and the pools are read from it; nothing in it depends on the box.
- `docs/natural-world/sydney-bush-taxa.csv`: the tally (below).
- 232 new rows in `tools/bake/trees/names.csv` (below).
- `registry/sydney/vegetation.json`: the records of the map, of BioNet's classification, and of the 2016 metropolitan map,
  which was not used (below).

The commands, each from the cache once it is there:

```
python tools/bake/cities/sydney_bush.py fetch .geo/sydney    # the map and BioNet, what is missing (once)
python tools/bake/cities/sydney_bush.py grid .geo/sydney     # trace the polygons onto the grid: 8 s
python tools/bake/cities/sydney_bush.py build .geo/sydney    # the table, names.csv's new rows, the tally: under 1 s
python tools/bake/cities/sydney_bush.py pools .geo/sydney    # what TREE_POOLS gives for the whole map, and how long
```

`grid` traced the cache a second time into a scratch folder and gave the same array, cell for cell. `build` run again adds
nothing and changes nothing.

## The whole city, baked

Part two, 5 December 2026. `779b3a1` from the planning branch (part one and T's `TREE_POOLS` hook) merged into this branch
as a fast-forward, then `CITY=sydney tools/bake.sh` under `/usr/bin/time -l`, from the main checkout's caches cloned into
this worktree's `.geo/` (the council's trees from the Melbourne-trees worktree's cache); none of them was changed.

**Version `c9d40c528a`.** The live city is `8f05875406`.

**Time and memory.** 211 s in all, of which `bake.py` 102 s; the rest is the rasters, which the clone's fresh file times
made the bake rebuild (the ground tiles and height grid made from them are the same bytes as the live city's: see the
compare), and the shore, shapes and codec. The pools
were read in 0.1 s: 177 communities, a grid of 5,000 by 11,300, 25,795,211 cells with a pool. The largest process, `bake.py`'s
parent, peaked at 4.51 GB resident; its 18 workers at 0.85 to 0.87 GB each, the grid's pages counted in each though held
once. Another session's Melbourne bake ran in the main checkout at the same time, 19 processes beside these 19, so the
time is an upper bound.

**The workers share the grid.** In one of the bake's own workers, caught by `vmmap -w` mid-bake, the grid is a 108 MB
region marked `SM=COW` (shared copy-on-write with the parent), 43.6 MB of it resident; a private copy would be `SM=PRV`. A
second check, with the hook read in a parent as `bake.py` reads it and four forked workers each reading every cell of the
grid through `Grid.at`, found the same region at the same address in all four, `SM=COW` in each: reading never copies it.

**Trees by kind**, of 17,687,950, the same number as the live city:

| kind | trees |
|---|---|
| the council's (City of Sydney), with their own taxa | 49,564 |
| the bake's own, a species estimated from a pool | 15,301,448 |
| — in the bush | 15,199,733 |
| — in parks | 54,168 |
| — in streets and gardens | 47,547 |
| the bake's own with no pool (outside the map's native vegetation, or in a community with none) | 2,336,938 |

T estimated 15,301,414 from the live tiles' positions, which are rounded to 1/16 m; the bake places each tree before that
rounding, which likely accounts for the 34 between. 161 of the 177 pools reach a tree, and 190 taxa are drawn. Every pooled tree's source is
the community the grid gives at its place, but for 4,302 that lie within 0.031 m of a cell's edge (the same rounding). Two
of the council's trees stand in pool cells; they keep their own taxa.

**Tiles and bytes.** The same tiles as the live city: g 5,233, f 363, b 3,619, m 3,619, l 271, t 5,014; 18,136 entries in
the tar. Tree tiles 116,199,336 → 144,035,662 bytes (+27,836,326, +24.0%, as T estimated); the city folder 387,059,690 →
414,938,606; the tar 401,004,544 → 428,862,976 bytes (+27,858,432, +6.9%).

## The compare

`tools/bake/compare_city.py release/living-sydney-city-8f05875406.tar web/public/sydney/city` (the main checkout's tar, read
only). It now knows the map's sources (`kind: 'map'` in `trees.json`'s `sources`): a tree of the bake's own may change by a
taxon, a map's source, hsrc 2 and basis 1 and nothing else, and each pooled tree must carry all four.

- Outside the trees: b, f, g, m, the height grid, places and the shore the same bytes; l 128 tiles the same bytes and 143
  the same content with keys in another order; `shapes.json` the same content, keys in another order (bus routes); `meta.json`
  differs only in `v`, its tile lists the same.
- `trees.json`: the live city's 336 taxa are the first 336 of the new 477, unchanged and in order, and its 2 sources the
  first 2 of 179; the 177 added sources are the map's communities.
- Tree tiles: 356 the same bytes; 4,658 changed, every one of them holding pooled trees. Every tree is in the same place at
  the same height (`placed changed` 0). The bake's own trees changed beyond a pool's marks: 0. Pooled trees without a
  taxon, hsrc 2 or basis 1: 0. The council's 49,564 all matched, none changed.
- The tar against the folder it was packed from: every file the same bytes.

The tool was then merged with the Melbourne session's, which counts a source of `kind: "aerial"` apart from the councils'.
A tree is now one of three kinds by its source: an inventory's, the air's, or the bake's own (no source, or a map's). Run
again on the pinned tar against `8f05875406`, it says what it said: the same summary and lists, and the same tree counts
with three more, `aerial` 0, `aerial_old` 0 and `placed_old` 17,638,386. Run by both versions on the Melbourne session's bake
with Vicmap's trees (`8b737dd5cc`, in its worktree, read only) against `aced79d971`, the reports are the same but for
`pooled` 0 and `pooled_marked_wrong` 0 and two notes on `trees.json`'s sources and taxa. A tile is listed as changed beyond a
pool's marks only where the bake's own trees stand as they stood, since a moved tree is listed already.

"t: at the cap" (2,769 tiles) in the report's `differ` is a tally of full tiles, the same in both cities, not a difference.

## The look

Headless Chrome, the page built from this branch, the city served from the folder (and from the live tar unpacked, for the
old one), at 2 pm on 5 December and on 15 July: `lb.clock.seasonAt` and `setLight(14)`. Panels read by clicking the drawn
tree nearest a point, filtered by basis and setting.

- **Lane Cove (Lindfield).** Same trees in the same places as the live city. In December about half the crowns read pale,
  more than in the live city: the tile's pooled trees are a third angophoras (*Angophora costata* 29.6%, and *A. hispida*,
  *A. bakeri*, *A. floribunda*), whose rows flower October to December, and the page draws a flowering crown's cream flecks
  over about a fifth of it at full bloom, which at a 700 m view reads as a pale crown. On 20 January, after the angophoras,
  and in July, the same crowns are an even olive, as the live city's are. A few crowns draw a brighter green than the rest;
  which rows those are was not traced. Panel: "Turpentine, *Syncarpia glomulifera*. Probably a Turpentine, estimated
  from the State Vegetation Type Map (Sydney Coastal Enriched Sandstone Forest); not surveyed. Estimated · State Vegetation
  Type Map".
- **Garigal (Belrose).** Red Bloodwood, Sydney Coastal Sandstone Gully Forest.
- **The Royal National Park's edge (Loftus).** Same placement as the live city, the pale crowns a little differently
  spread. Black Sheoak, Sydney Coastal Shale-Sandstone Forest. (Bundeena, first chosen, is within 3 km of the height grid's
  southern edge, where the page fades to fog; so is Scheyville, by its northern edge.)
- **Katoomba (Jamison Valley).** Cedar Wattle, Upper Blue Mountains Moist Forest. In December some crowns carry yellow
  flecks and some white.
- **The Cumberland Plain.** Prospect: Forest Red Gum, Cumberland Shale Plains Woodland. Mount Vernon (Kemps Creek) and
  Rossmore: paddock trees on land with no land use, which the bake counts as streets and gardens, take Forest Red Gum and
  Red Ironbark from the woodland the map traces under them. That is what most of the 47,547 street-and-garden pooled trees
  are: remnant trees on rural lots, not street trees.
- **Parks.** Lansdowne (Prospect Creek): Forest Red Gum; North Parramatta: Sydney Red Gum, Sydney Enriched Sandstone Moist
  Forest. Scattered trees on grass inside the map's woodland polygons.
- **Mangroves.** Towra Point (Kurnell): Grey Mangrove, Grey Mangrove-River Mangrove Forest. At Homebush Bay the click on a
  pooled mangrove picked a taller unpooled tree in front of it.
- **A suburb with no bush (Strathfield).** As it was: the screenshots of the live city and this one differ only by moving
  cars, a welcome card and a pixel or two of grain. Its tree tile and seven of the eight around it are the same bytes; the
  eighth holds pooled trees.
- The bake's own trees with no pool (Bundeena, Prospect, Strathfield, Homebush) still read "Tree. Drawn to stand for the
  trees here. It is not a surveyed tree, so neither its kind nor its size is known. Representative".

What looks wrong, or may:

1. **The mangroves are too tall.** 39,706 pooled mangroves, all *Avicennia marina* (an earlier draft named two more,
   wrongly; see "A height for a pooled tree"): median 13.2 m, 83% over 10 m, the 90th percentile 18.1 m. Sydney's grey
   mangroves mostly stand well under 10 m. The heights are the bake's own, which the pools leave alone by design; now that
   the panel names them, they read wrong. A height by community or by taxon would be a later step.
2. **December's bush is pale at a middle distance**, where a flowering crown's flecks are too small to see and too large to
   fade to the tenth's tint the page gives from afar (`BLOSSOM.some` in `species.ts`). True to the rows, and the live city
   shows it too with its own mix, but with a third of a sandstone forest in flower it reads as a grey-green wash. The
   page's to weigh, not the bake's.
3. **Pools on lawns.** None seen on a street; in parks and on rural lots, as above, the trees take the woodland's species,
   which is right for a remnant and wrong for a planted tree on a lawn inside a polygon. 101,715 trees, 0.7% of the pooled.
4. **The grid's edges.** None seen. Cells are about 10 m and the trees a few metres apart, and a pool's draw is mixed, so a
   community's edge shows only as a change in the mix.

Nothing in the look's console but the `/api/` requests the harness answers 404.

## A height for a community: what BioNet and the map hold

Asked after the bake, since a pool leaves each tree's height as the bake drew it. Read on 5 December 2026, ten small requests
with the generic User-Agent (one to a wrong path, which returned nothing); nothing of it is baked.

- **BioNet's community records** (`VegetationClassification_PCTDefinition`) have no height field. `vegetationDescription`
  names the structure in words: 4091 Grey Mangrove-River Mangrove Forest is "a low, mid-high or tall mangrove open forest or
  woodland", 3320 Cumberland Shale Plains Woodland "a tall sclerophyll open forest or woodland". Words, not metres, and for
  the mangroves they span low to tall.
- **BioNet's strata** (`VegetationClassification_PCTStratumData`) hold each stratum's height and cover
  (`upper1HeightData` to `ground2HeightData`, values like `null;null;27.5;no;`: least, greatest and mean in metres, and
  whether estimated, by BioNet's data standard; see the next section), and which stratum dominates. 685 of its 1,467
  records give a number for an upper stratum's height, but none of PCT 3000 and up, the classification the map uses:
  4091's and 3320's are null in every field. The heights belong to the older types, ids below 3000.
- **BioNet's benchmarks** (`VegetationClassification_PCTBenchmarks`), by class, IBRA region and rainfall: tree cover (4091 in
  the South East Corner, 37 to 39%), richness, a large-tree threshold and count. No height.
- **The map's layer** carries `PCTID`, `PCTName`, `vegClass`, `vegForm`, `form_PCT`, `PCT_form` and labels. No height.

So neither gives a current community a height in metres. What they could support: a band for each vegetation class or
formation (Mangrove Swamps, Grassy Woodlands, Dry Sclerophyll Forests) set by hand from the descriptions; or the old types'
strata heights carried across to the new types, which would need a table from old types to new that these records do not
hold (their "derived from" fields are for derived communities, such as a grassland cleared from a woodland, and are empty
for 3320). A height by taxon, from the trait table's `height`, would need rows these pools
mostly lack (*Avicennia marina* has none).

## A height for a pooled tree: what could give it, and a proposal

Asked on 6 December, after T found the NSW Christmas bush standing 10 to 19 m tall in the canopy. Nothing here is code or
baked. The counts are of Sydney `c9d40c528a`'s tree tiles, read in scratch; the records came from about a hundred small
requests to BioNet's OData service (`https://data.bionet.nsw.gov.au/biosvcapp/odata/`) and the map's layer, with the
generic User-Agent.

**The fault.** A pool gives each of the bake's own trees a taxon and leaves the height the bake drew, uniform in its land
use's band (`TREE_LAND` in `bake.py`: wood 9–20 m, reserve 8–16, park 7–15, scrub 3–7). So every pooled taxon has the same
heights: the 15,301,448 pooled trees stand at a median of 14 m (10th percentile 10, 90th 18), a Sydney Blue Gum and a
Christmas bush alike. T's 288,000 are the genus *Ceratopetalum*: *C. gummiferum*, the Christmas bush, 212,424 trees,
193,416 of them 10 m or taller; and *C. apetalum*, Coachwood, 76,018, a rainforest canopy tree, rightly tall. The pooled
mangroves are all *Avicennia marina*, 39,706 trees, 33,238 of them 10 m or taller. (The look above named three mangroves;
it was wrong. BioNet records *Aegiceras corniculatum* as a shrub, which the pools leave out, and lists *Bruguiera
gymnorhiza* only in a saltmarsh, 4096, whose 25 pooled trees drew none, and in 4103, which holds no pooled tree.)

### 1. What BioNet's classification gives a species in a community

- **Growth form.** `VegetationClassification_PCTGrowthForm` gives each species in a community its primary growth form
  group, frequency and cover. The pools keep only `Tree (TG)`, so the field cannot tell a canopy tree from a small one.
  `SpeciesNames` adds a secondary form for some: 30 of the 205 pool taxa have `Shrub` as a second form, the Christmas bush,
  *Banksia serrata* and *Avicennia marina* subsp. *australasica* among them. A hint, not a stratum.
- **Strata of the current communities: none.** `VegetationClassification_PCTStratumData` for all 177 pooled communities
  (ids 3000 and up, the 2022 classification the map uses): every field null, `dominantStratum` "UNKNOWN". No stratum, no
  species by stratum, no height. 0 of 177.
- **Strata of the older communities.** The same entity holds 1,467 records for the older types (ids 2 to 2250, the
  classification before 2022). Each lists the species of each stratum (upper, mid, ground, emergent: 1,356 records list an
  upper stratum's species, 1,417 a mid stratum's) and may give a stratum's height: 685 a number for the upper stratum (505
  measured, 180 estimated), 219 for the mid. BioNet's data standard (v2.5, B.3 Height data) defines the field:
  `min;max;mean;surrogate`, the least, greatest and mean of the plots' estimated maximum height of the stratum in metres,
  and whether that was estimated (`yes`) or measured (`no`). Most give the mean alone, and the means cluster at 4.5, 9, 16
  and 27.5 m, the midpoints of 3–6, 6–12, 12–20 and 20–35 m, as if only a height class was recorded and its midpoint
  entered. That reading is mine: neither the standard nor the 2022 report gives a table of classes.
- **What the older lists say of the pool taxa.** They name 187 of the 205. Christmas bush: mid stratum in 8 types, upper
  in 2. *Banksia serrata* mid 28, upper 10; *Allocasuarina littoralis* mid 64, upper 11; *A. torulosa* mid 90, upper 16;
  *Notelaea longifolia* mid 40. *Angophora costata* upper 74; *Corymbia gummifera* upper 74; *Syncarpia glomulifera* upper
  67, mid 1; *Eucalyptus piperita* upper 42. *Avicennia marina* upper 3, mid 1. In the older types that list Sydney's small
  trees in the mid, measured heights run (10th, 50th, 90th percentile): upper stratum 9.0, 16.0, 29.7 m (272 records); mid
  1.8, 6.0, 12.0 m (59). The one grey mangrove type with a height, 1747 "Grey Mangrove low closed forest", gives its upper
  stratum 2 to 10 m, mean 5.8, measured; the others (915 to 920) are null.

So BioNet gives a species a stratum only in the older types, and only as a tally over every type that lists it across
NSW, not in the communities the pools are drawn from. A table from old types to new would carry it across; BioNet's
records hold none.

### 2. What the map or the descriptions give a community's canopy

- **The map** (`SVTM_NSW_Extant_PCT`, layer 3): `PCTID`, `PCTName`, `vegClass`, `vegForm`, `form_PCT`, `PCT_form`, labels,
  shape. No height.
- **The descriptions** (`vegetationDescription`, all 177) give metres only for elevation. Their first sentence names the
  structure in words, "a tall to very tall sclerophyll open forest". By that phrase, the pooled trees stand in communities
  described as tall to very tall (8,127,166 trees), tall (3,068,183), mid-high to tall (2,073,311), very tall (563,483),
  low to mid-high (460,756), tall to extremely tall (372,767), very tall to extremely tall (369,800), mid-high to very tall
  (116,779), and smaller groups; 98,420 in communities with no such phrase. By the tallest word in it: very tall 57.6%,
  tall 33.7%, extremely tall 4.9%, mid-high 3.1%, low 0.05%, none 0.6%. No source I found puts metres to the words. The
  older types' measured upper strata, grouped by the words in their names, suggest the classes above: "very tall" median
  23.5 m (10th to 90th percentile 13 to 27.5, 42 records), "tall" 16 (9 to 31, 173), "mid-high" 9 (5.4 to 9, 52).
- The descriptions also name the canopy's species and the mid stratum's: "The mid-stratum includes a sparse small tree
  layer that very frequently includes *Ceratopetalum gummiferum* and *Banksia serrata*". Parsed by sentence, they put the
  taxa of 61.9% of pooled trees in a canopy sentence and 5.5% in a mid-stratum one; the rest in another sentence or none.
  That is per community, which the older lists are not, but the parse is rough, and below it decides only where the older
  lists say nothing.

### 3. `shared/nature/trees.json`'s `height`

Not fit for this. 164 of its 168 rows have one: 160 the median measured height of a species' street trees in the City of
Sydney's and Port Phillip's inventories (at least 20 trees, "typical as planted, not the largest"), 4 AusTraits' geometric
means. A planted street tree is not a tree in the bush: *Angophora costata*, Sydney Red Gum, is 7 m in the table and 15 to
30 m in VicFlora; the *Eucalyptus* genus row is 9. And most pooled taxa have no row: the Christmas bush and the grey
mangrove have none. AusTraits 8.0.0 (CC BY 4.0, already a source of the table) has `plant_height` for 188 of the 190 taxa
that drew trees, but its means run low (many records are a herbarium label's "shrub to 3 m") and its maxima come from
anywhere in a range (*Avicennia marina*: mean 5.2 m, greatest 30 m, from the tropics). It could order the taxa from small
to tall; it does not give a band to trust.

### 4. A proposal

**The least a pool would carry:** a stratum word for each taxon in each pool, `(name, common, weight, stratum)`, with
stratum `'canopy'`, `'small'` or `'mangrove'`, or absent to keep the bake's height. The bands live once in `tree_hook.py`,
for both cities; a pool names a band, never metres. A word per pool entry rather than per taxon lets a later pool put
*Banksia integrifolia* in a dune's canopy and in the mid elsewhere, though the first table would give one word per taxon.

**The draw:** in `Hook.pool`, where a tree takes its taxon, it takes its height too (`out[rows, 2]`, metres):
`min(h, lo + (hi - lo) * v)`, with `h` the height the bake drew and `v` a second hash of the same position under its own
salt (say `unit(X16, Y16 + 2**40)`). Not the taxon's own number: that one picks the taxon by cumulative weight, so reusing
it would give the first taxa in a pool the low end of the band. The `min` keeps a small tree no taller than the land use
allows, so on scrub it stays under 7 m. Heights stay estimated (hsrc 2); positions, taxa and every other tree are as now.

**The bands:**

| Stratum | Band | From | Pooled trees | Now 10 m or taller |
|---|---|---|---|---|
| canopy | the land use's, as now (wood 9–20 m, reserve 8–16, park 7–15, scrub 3–7) | measured upper strata 9, 16, 29.7 m | 13,774,011 (90.0%) | unchanged |
| small | 3–10 m | measured mid strata 1.8, 6, 12 m; AusTraits means of these taxa 3.1 to 12.2 m | 1,487,239 (9.7%) | 1,339,770 |
| mangrove | 2–10 m | 1747's plots: 2 to 10 m, mean 5.8 | 39,706 (0.26%) | 33,238 |
| none | keep | no record | 492 | — |

The small trees' mean height would fall from 14.4 m to about 6.5; the mangroves' median from 13.2 m to about 6.

**Which taxon takes which word.** The mangroves by name; otherwise the older strata lists, small where a taxon is listed in
the mid more often than in the upper and emergent together, else canopy (13,726,855 canopy trees and 1,478,530 small
decided so); otherwise the descriptions' sentences (11 canopy; *Eucalyptus gregsoniana*, 7,122, small); otherwise BioNet's
secondary form Shrub (*Acacia aulacocarpa*, 1,587, small); otherwise a eucalypt genus (47,145, canopy). Left: *Auranticarpa
rhombifolia* (463) and five rainforest trees with 29 between them. The 35 small taxa, the largest first: *Banksia serrata*
300,045; *Allocasuarina torulosa* 238,404; *A. littoralis* 218,569; *Ceratopetalum gummiferum* 212,424; *Notelaea
longifolia* 106,300; *Acacia parramattensis* 99,173; *A. decurrens* 97,885; *Angophora hispida* 69,317; *Tristaniopsis
collina* 32,423; *Banksia aemula* 23,144; *Glochidion ferdinandi* 18,829; *Acacia elata* 16,803; *Clerodendrum tomentosum*
15,612; *Banksia integrifolia* 13,966; *Schizomeria ovata* 8,609; *Eucalyptus gregsoniana* 7,122; *Acacia melanoxylon*
3,156; and 18 with fewer. The rule is mechanical and should be a table read by eye before a bake: *Banksia integrifolia*
(upper 20, mid 34) is a canopy tree on the dunes, *Allocasuarina torulosa* and *Acacia elata* reach the canopy of some wet
forests, and *Acacia melanoxylon* and *Schizomeria ovata* grow into the canopy of wet forest and rainforest.

**A second step, if wanted:** a canopy band per community from its description's words, with the inferred classes (low
3–6 m, mid-high 6–12, tall 12–20, very tall 20–35, extremely tall 35–45, the cap mine): "tall to very tall" 12–35 m. It
would move most of the 13.8 million canopy trees and rests on an inference; and a word's metres depend on the formation,
since 4086 Sydney Coastal Sandstone Riparian Scrub is "a very tall to extremely tall shrubland". I would not take it
without her.

**What stays wrong after the first step:**

- **The canopy's height follows the land use, not the community.** 484,228 pooled trees stand in communities whose first
  sentence goes no higher than mid-high (6–12 m by the inferred classes) under a 9–20 m band; 9,554,620 in communities that
  reach very or extremely tall (20 m and over) under the same band, so tall wet forests, Blue Gum High Forest and the Blue
  Mountains' wet gullies among them, stand short. (That count takes in 44,729 trees of 4086, a shrubland, whose "very
  tall" is not a forest's.)
- **One word per taxon, from NSW-wide tallies.** A taxon is small or canopy everywhere; eucalypt regrowth in a mid stratum
  stays canopy; the doubtful taxa above go one way or the other.
- **Height without pattern.** Uniform in a band by a hash: no gradient up a slope, no clumps, no young and old.
- **Smaller crowns, a thinner canopy.** The page sizes a crown with no width from its height (radius 0.36 h, between 1.2
  and 7 m, `web/src/engine/tiles.ts:204`). A small tree's crown would shrink to about a fifth of its area (from 89 m² to
  19 m² on average), the pooled trees' crowns in all by 7.8% (overlap not counted), most where small trees are many, on
  the sandstone ridges. The bake's density (one tree in 50 m² of wood) was set for a canopy of canopy trees; whether the
  bush then reads too open from above is for a look.
- **Untouched.** The 492 unresolved trees; the bake's 2.3 million own trees with no pool; any other city's pools until
  they carry the word; crown width, still unset.
- **The bands' grounds are thin.** The small band rests on 59 measured mid strata; the mangrove band on one community's
  plots, from elsewhere in NSW.

## Each pooled tree's stratum: the words, as decided

Written 6 December 2026. The proposal's first step is in the tree contract (`docs/NATURAL_WORLD_PLAN.md`, "Two more hooks",
pools): a pool's entry may carry a fourth word, `(name, common, weight, stratum)`, `canopy`, `small` or `mangrove`, and the
bands live once in the hook. This branch supplies the words; T builds the draw. Nothing is baked.

**Until T's side lands, a bake with this branch fails at the hook, loudly.** `tree_hook.py` as merged here still asks for
three words (`TREE_POOLS: pools[n] taxa must be (name, common, weight)`), and every entry now carries four. Merge T's hook
first, or with this.

### The rule, and where it is kept

`python tools/bake/cities/sydney_bush.py strata .geo/sydney` writes the word into each pool entry of
`tools/bake/trees/sydney-bush.json` (after `weight`) and the readable table `tools/bake/trees/sydney-bush-strata.csv`, a
taxon a row; `build` does the same at its end. The first step that speaks gives the word:

| Step | Gives | Taxa |
|---|---|---|
| decided | the hand-kept rows of `tools/bake/trees/sydney-bush-strata-decided.csv`, narrowest first: this taxon in this community (PCT id), every taxon of this community (`*`), this taxon in a formation as the map names it, this taxon in every pool | 71 rows: 39 taxa (25 of them with a row for every pool) and five communities |
| mangrove | by name | 2 |
| habit | small where AusTraits records the taxon more often as a mallee or shrub than as a tree, or its recorded heights average under 6 m | 21 |
| strata | the older types' stratum lists: small where listed in a mid stratum more often than in an upper and emergent together, canopy otherwise (a tie goes up) | 131 canopy, 13 small |
| described | for a taxon the lists never name, its communities' descriptions: small where they put it in a mid stratum more often than in a canopy | 2 canopy |
| shrub | small where BioNet gives Shrub as a secondary growth form | 1 |
| tree | canopy where AusTraits records it mostly as a tree, or it is a eucalypt | 10 |

No entry is left without a word. The table's columns give each taxon its word, the step that gave it, the rule's own word
(so a decision that overrides it shows), its entries by word, the communities where it takes another word, its hectares,
the older types' upper, emergent and mid counts, what the descriptions say of it (`canopy 22; emergent 1; named 10`),
AusTraits' growth forms and heights, BioNet's secondary forms, and the reasons of every decision for it. `described` reads
each description from its second sentence on (the first gives the structure) and takes the stratum named nearest before the
species in the first sentence that names it, in full or as *E. piperita*.

### The doubtful taxa, one by one

Read by eye against the descriptions of the communities they are pooled in, not the tally alone. Trees are the live bake's
(c9d40c528a) in each word.

- ***Banksia integrifolia*: small, canopy in two.** Older types mid 34, upper 20. Every description that places it puts it
  in a mid stratum or shrub layer, or in the top of a shrubland or low forest (3546 "low to mid-high open forest or very
  tall to extremely tall shrubland", 4162 "tall to very tall shrubland", 3125 "wind-sheared low to mid-high"): a small
  tree's height. Canopy in 3133 Sydney Coast Tuckeroo Littoral Rainforest ("The tree canopy very frequently includes ...
  *Banksia integrifolia*") and 3182 Far South Coastal Apple Gully Forest. 13,961 small, 5 canopy.
- ***Allocasuarina torulosa*: small everywhere.** Older types mid 90, upper 16. Twenty-one of the 22 descriptions that name
  it put it in a layer of small trees, the mid stratum or a sub-canopy, the wet forests among them (3230 "A layer of small
  trees ... dominated by *Allocasuarina torulosa*"); the other, 3111 Sydney Hinterland Grey Myrtle Riparian Forest, names it among
  "Other canopy or sub-canopy species which generally have lower cover" beneath emergent eucalypts, and it is small there
  too (2,537 trees). 238,404 small.
- ***Acacia elata*: small, canopy in 3043.** Older types mid 4, upper 3. Every description that places it under eucalypts
  puts it in the mid stratum (3140, 3692, 3138 "the taller *Acacia elata*"); 3043 Upper Blue Mountains Gully Rainforest
  says it "is occasionally present as a canopy tree". 16,646 small, 157 canopy.
- ***Acacia melanoxylon*: small, canopy in 3047.** Older types mid 48, upper 22. Under eucalypts the descriptions put it
  among smaller trees (3209, 3210, 3211); in 3047 Sydney Montane Basalt Rainforest the canopy "very frequently" includes it.
  3,058 small, 98 canopy.
- ***Schizomeria ovata*: small, canopy in rainforests.** No description names it. The older types list it in the mid
  stratum of 13 tall eucalypt forests and in the upper of 9, six of them rainforests. 8,233 small, 376 canopy.
- **Rainforest trees under eucalypts.** The older types show it, and the descriptions say it: coachwood, sassafras,
  lilly pilly, water gum, red cedar and *Cryptocarya glaucescens* are in the canopy of a rainforest and a layer of smaller
  trees beneath eucalypts (3210 "a mid-dense layer of smaller trees, very frequently dominated by ... *Doryphora
  sassafras*"). Each is small in every pool and canopy in the formation Rainforests. *Ceratopetalum apetalum*: 59,513
  canopy, 16,505 small (older types upper 17, mid 5, the mid ones all tall eucalypt forest). *Doryphora sassafras*: 43,380
  canopy, 743 small. *Syzygium smithii*: 17,353 canopy, 2,629 small, small also in the dry rainforest 3151 ("Mid-stratum
  tree and shrub species"). *Tristaniopsis laurina*: 10,641 canopy, 41,981 small, most of them in 4086, "a very tall to
  extremely tall shrubland" by sandstone creeks. *Toona ciliata*: 5,408 canopy, 94 small. *Cryptocarya glaucescens*: 352
  canopy, 1,833 small, small also in 3134 ("Other mid-stratum species").
- ***Livistona australis*: small, against its tally.** Older types upper 22, mid 11, but every description that places it
  puts it in the sub-canopy, the mid stratum or a lower layer (3039 "usually in the sub-canopy or rarely the canopy"), save
  3040's "tree canopy or sub-canopy". 3,558 small. Its AusTraits mean is 19 m, so the band's 10 m is short for it: see
  below.
- ***Glochidion ferdinandi*: small, canopy in three rainforests** (3039, 3040, 3133, each naming it in the tree canopy).
  17,998 small, 831 canopy.
- ***Casuarina glauca*: canopy, small in nine** where it stands in a low forest, a shrubland, a headland or a saltmarsh, or
  a description puts it in a small-tree layer (3407, 3546, 3811, 3985, 4006, 4009, 4056, 4095, 4096). 63,330 canopy, 7,050
  small.
- **Close counts, decided from the descriptions or AusTraits:** *Acacia binervia* (upper 1, mid 1; "an open layer of small
  trees" in 3145, "smaller trees" in 3476): small, 44,355. *Tristaniopsis collina* (mid 3, upper 2; "occasional mesophyll
  shrubs" in 3140, AusTraits mean 7 m): small, 32,423. *Callitris rhomboidea* (1 and 1, its pools two heaths): small.
  *Clerodendrum tomentosum* (3110: "in the mid-stratum, or sometimes in the canopy"; mean 3.5 m): small. *Eucalyptus
  ligustrina* (mallee or shrub 6 times in 13, its pools a low heathy woodland, heaths and a swamp woodland): small, 22,576.
  *Angophora hispida*, the dwarf apple (mallee or shrub 9 times in 15, mean 3.1 m): small, 69,317. *Notelaea longifolia*
  (mid 40; three low rainforests name it in their canopy, but AusTraits records none over 9.1 m): small, 106,300.
- **Kept as the rule gave them**, the counts close but nothing in the sources against it: *Archontophoenix cunninghamiana*
  canopy (upper 5, mid 3; a palm of gallery rainforest, mean 18.9 m), *Melia azedarach* canopy, *Daphnandra micrantha*
  canopy and *Baloghia inophylla* small (their one pool, 3056, places neither), *Polyosma cunninghamii* canopy, *Eucalyptus
  bakeri* canopy (mallee and tree five times each; its one pool a moist forest).
- **Small in one community, by its description's words:** *Angophora bakeri* in 3475 and 3616 and *A. floribunda* in 3152
  and 3478 (a layer of smaller trees), *Alphitonia excelsa* and *Brachychiton populneus* in 3519, *Callitris endlicheri* in
  3476, *Casuarina cunninghamiana* in 4155, *Cupaniopsis anacardioides* in 3445 and 3546, *Ficus rubiginosa* in 3594,
  *F. obliqua* in 3134. **Canopy in one:** *Banksia serrata* in 3586 Northern Sydney Scribbly Gum Woodland ("The tree
  canopy ... commonly with *Corymbia gummifera*, *Angophora hispida* and/or *Banksia serrata*"), *Guioa semiglauca* in
  3133 and 3134, *Endiandra sieberi* in 3133.
- **Five mallee heaths: every taxon small.** 3807 Northern Sydney Heath-Mallee, 3813 Sydney Hinterland Dwarf Apple Low
  Woodland, 3814 Woronora Plateau Heath-Mallee, 3857 Blue Mountains Rocky Mallee Heath and 3863 Upper Blue Mountains Mallee
  Heath, whose descriptions say their eucalypts are mallees or low (3814 "low-growing and have only a sparse foliage
  cover"). 625,343 trees, 232,094 of which the rule had made canopy.

### What it comes to

| Word | Pool entries | Hectares | Trees in the live bake | Share | Now 10 m or taller |
|---|---|---|---|---|---|
| canopy | 1,311 | 225,322 | 12,991,454 | 84.9% | 11,785,163 |
| small | 553 | 38,405 | 2,270,288 | 14.8% | 2,049,669 |
| mangrove | 8 | 1,120 | 39,706 | 0.3% | 33,238 |

Against the proposal's first table, 783,049 more trees are small (2,270,288 against 1,487,239): the habit step and the
mallee heaths. The small taxa with the most trees: *Banksia serrata* 298,048; *Allocasuarina torulosa* 238,404; *A.
littoralis* 218,569; *Ceratopetalum gummiferum* 212,424; *Eucalyptus stricta* 205,313; *Notelaea longifolia* 106,300;
*Acacia parramattensis* 99,173; *A. decurrens* 97,885; *Eucalyptus luehmanniana* 93,730; *Angophora hispida* 69,317;
*Eucalyptus racemosa* (in the heaths) 67,665; *Corymbia gummifera* (in the heaths) 61,518.

### What stays wrong

- **Canopy words in low communities.** 412,480 trees in low woodlands, swamps and heaths with emergents carry `canopy` and
  so the land use's 9 to 20 m: 3578 Blue Mountains Low Heathy Woodland 220,200; 3590 Southern Sydney Scribbly Gum Woodland
  92,834; 3929 Blue Mountains Swamp Heath 47,253; 3924 Sydney Coastal Upland Swamp Heath 15,097; 3546 Coastal Sands
  Littoral Scrub-Forest 14,653; and seven with fewer (4010, 4127, 3812, 3894, 3805, 3922, 3811). Their eucalypts are
  canopy trees of their community, so the word is right and the band is not: the community-height step, which is hers to
  weigh.
- **The small band is short for tall understorey trees.** Mid-stratum trees stay small so they read as understorey, but
  forest oak's AusTraits mean is 10.6 m, cedar wattle's 12.2 m, the cabbage palm's 19 m; the band tops at 10.
- **The canopy still follows the land use**, as "What stays wrong after the first step" says.
- **The description reading is rough.** A sentence such as "canopy or sub-canopy" reads as the nearer word; a species named
  twice is read at its first naming. That is why the table is read by eye and the doubtful taxa decided by hand.
- **NSW-wide tallies.** The strata lists come from the older types across the state, not from these communities.

### Tests, time and requests

`tools/bake/tests/test_sydney_bush.py` tests the rule step by step on samples, the description reading, the tally (once a
record), the order of decisions, a bad word in the decisions file, `pools()` with and without a word, and the table in the
repository: every pooled entry has a word, `sydney-bush-strata.csv` agrees with the pools, every decision names a pool
entry, community or formation that exists. `TREE_POOLS` over the whole map takes 0.2 s (a test holds it under 20 s). 108
Python tests pass.

Requests (generic User-Agent): BioNet, 26 (the older types' stratum records, 1,470, 935,546 bytes; the descriptions of the
map's 191 communities, 343,432 bytes), into `.geo/sydney/misc/bionet/strata.json` and `descriptions.json`
(`sydney_bush.py fetch-strata .geo/sydney`); Zenodo, 2 (AusTraits 8.0.0's observed means, CC BY 4.0, 20,667,181 bytes, its
checksum checked), into `.geo/sydney/misc/austraits/`.

`build` was run again from the cache: the same table and words. It rewrote `docs/natural-world/sydney-bush-taxa.csv`
because `shared/nature/trees.json`, as merged, now has 62 of the pooled taxa at species level (33 before): 237,092 ha
of 264,849.

## Sydney baked with the strata

6 December 2026. `95d56c9` from the planning branch was merged as a fast-forward. It holds this branch's `8c83ff1`, T's
`28ea3fe` (the hook draws a `small` pooled tree at 3 to 10 m and a `mangrove` at 2 to 10 m, never taller than the bake drew
it) and the latest `sydney`. Then `CITY=sydney tools/bake.sh` ran under `/usr/bin/time -l`, from this worktree's caches.

**Version `735496ff8a`.** The live city is `c9d40c528a`.

**Time and memory.** 133 s in all, of which `bake.py` 89 s (the rasters were cached this time; part two's 211 s rebuilt
them). The pools were read in 0.1 s with their words: canopy 1,311 entries, small 553, mangrove 8. The largest process
peaked at 4.74 GB resident.

**Trees.** 17,687,950, as before: the council's 49,564, the bake's own 17,638,386, of which 15,301,448 are pooled.

| Pooled trees | Trees | Mean height before → after | Median | 90th percentile | 10 m or taller | Predicted mean, median, share |
|---|---|---|---|---|---|---|
| small | 2,270,288 | 14.38 → 6.48 m | 14.4 → 6.5 m | 18.9 → 9.3 m | 90.3% → 0.65% | 6.48 m, 6.5 m, 0.64% |
| mangrove | 39,706 | 13.36 → 5.99 m | 13.2 → 6.0 m | 18.1 → 9.1 m | 83.7% → 0.57% | 5.97 m, 6.0 m, 0.52% |
| canopy | 12,991,454 | 14.43 m, unchanged | 14.4 m | 18.9 m | 90.7% | unchanged |
| all pooled | 15,301,448 | 14.42 → 13.23 m | 14.4 → 13.4 m | 18.9 → 18.7 m | 90.6% → 77.1% | |

"Predicted" is min(h, a draw uniform in the band) applied to each tree's height in the live city, written to the nearest
decimetre. The proposal said: the small trees' mean from 14.4 m to about 6.5 m, the mangroves' median from 13.2 m to
about 6. Both came out so. The share "10 m or taller" after is the band's top: 14,698 small trees and 225 mangroves stand
at exactly 10.0 m, none higher, and none is below its band's floor. 31,138 small trees and 983 mangroves kept the
bake's height, which was already under their draw.

By themselves:

- **NSW Christmas bush** (*Ceratopetalum gummiferum*, small in every pool): 212,424 trees, mean 14.46 → 6.50 m, median
  14.4 → 6.5 m, 91.1% → 0.64% at 10 m or more.
- **Grey mangrove** (*Avicennia marina*, every pooled mangrove): 39,706 trees, mean 13.36 → 5.99 m, median 13.2 → 6.0 m,
  83.7% → 0.57%.
- **Old man banksia** (*Banksia serrata*): 300,045, mean 14.31 → 6.53 m (1,997 of them canopy in 3586, unchanged).
- **Forest oak** (*Allocasuarina torulosa*): 238,404, mean 14.45 → 6.50 m.
- **Coachwood** (*Ceratopetalum apetalum*): 59,513 in rainforest pools keep their heights (mean 14.48 m); 16,505 under
  eucalypts fall to a mean of 6.48 m; together 14.45 → 12.74 m.

**Crowns.** The page sizes a crown with no width from its height. By the click's radius (0.36 h, between 1.2 and 7 m,
`web/src/engine/tiles.ts`), the pooled trees' crowns cover 11.8% less ground (1,356 to 1,196 km² counted without overlap).
A small tree's crown falls by 78.7%, from about 88 m² to 19 m²; a mangrove's by 77.8%. The proposal said 7.8% for its
smaller set of small trees.

**Tiles and bytes.** The same tiles: g 5,233, f 363, b 3,619, m 3,619, l 271, t 5,014; 18,129 files.

| | Live `c9d40c528a` | New `735496ff8a` | Change |
|---|---|---|---|
| Tree tiles | 144,035,662 | 144,888,916 | +853,254 (+0.59%) |
| The city folder | 414,938,606 | 415,792,433 | +853,827 |
| The tar | 428,862,976 | 429,736,448 | +873,472 (+0.20%) |

### The compare

The command:

```
compare_city.py release/living-sydney-city-c9d40c528a.tar release/living-sydney-city-735496ff8a.tar report.json --pools sydney .geo/sydney
```

The live tar was the main checkout's, read only; its SHA-256 is the pinned one.

**What the tool was taught.** It matched the bake's own trees by place and height together, so a lowered tree read as a
moved one. It now also pairs them by place alone, then by taxon, q and crown with a pool's marks off. At each place it
counts:

- what changed beyond the pool's marks;
- a pooled tree whose taxon or source changed;
- a height that rose;
- a height that fell, and whether it may.

A height may fall only for a pooled tree whose entry is `small` or `mangrove`, and only to a height inside that band.
With `--pools <city> <geo>` it reads each entry's word from the city's `TREE_POOLS`, by source and taxon, and lists a
banded tree left above its band. Without it, a fallen height is checked against every band at once. `trees.json` taxa
whose only change is the trait key are now listed apart (`key_changed`). Six tests in `tools/bake/tests/test_compare_city.py`
cover this.

**What it found.**

- **Outside the trees, the same.** b, f, g and m tiles, the height grid, places and the shore are the same bytes. l has 125
  tiles the same bytes and 146 the same content in another order. `shapes.json` has the same content with keys in another
  order (bus routes). `meta.json` differs only in `v` and `built`, and its tile lists are the same.
- **Every tree where it was, with the same taxon, basis and source.** Of the 5,014 tree tiles, 561 are the same bytes and
  4,453 changed. Every changed tile is listed as "the bake's own trees changed only by pooled trees lowered into their band".
  Places are the same in every tile. Nothing changed beyond a pool's marks (`own_rest_changed` 0), and no pooled tree's
  taxon or source changed (`pooled_renamed` 0). The pooled marks are right (`pooled_marked_wrong` 0).
- **The council's 49,564** all matched, none changed.
- **Heights.**
  - 2,277,873 fell: 2,239,150 small, 38,723 mangroves. None fell that may not, and none rose.
  - No canopy tree changed: the canopy's heights sum to the same decimetre, and 0 of them fell.
  - No banded tree stands above its band.
- **`trees.json`.** The 179 sources are the same. The 477 taxa are the same names in the same order, with the same common
  names. 59 differ only in their trait key `k`: 42 from a genus's key to the species', 11 from none to the species', 6 from
  none to the genus's. That comes from `shared/nature/trees.json` as merged (`f49efd8`, the trait table's fourth pass, which
  gave rows to Sydney's bush and the City of Sydney's trees), not from the strata. So the page draws those taxa, the
  council's among them (*Populus deltoides*, *Ficus benjamina*), by their own rows, and that will show in the look as well
  as the heights.
- **The tar against the folder it was packed from:** every file the same bytes. With `--pools`: nothing fell, nothing
  rose, and no banded tree is above its band.

### The look

Headless Chrome on the page built from this branch, 2 pm on 5 December (`lb.clock.seasonAt` and `setLight(14)`). The new
city was served from its folder and the live one from its tar unpacked. Each place was taken at 300 m (25° above the
horizon) and 110 m (20°), and the near views were clicked on a named taxon's nearest pooled tree. The page as deployed
draws the old shapes, so this judges heights, not form. The heights below are read from the tiles; the same tree is
clicked in both cities.

- **Lane Cove (Lindfield).** The small trees now stand 3 to 10 m among the gums, which keep their heights. The NSW
  Christmas bush nearest the point went from 18.1 m to 4.1 m. In the new city the click took the Sydney Peppermint in front
  of it, whose crown now covers it.
- **Ku-ring-gai Chase** (-125, -21875).
  - In the forest, banksias and Christmas bush stand under and between the gums; a banksia went from 11.0 m to 5.6 m.
  - Beside the forest is 3814 Woronora Plateau Heath-Mallee, where every taxon is small. There a closed 14 m canopy has
    become small round trees, 3 to 10 m, with pale ground between them.
  - The forest's edge against the heath is now a step of some 8 m.
- **Towra Point (Kurnell).** The mangroves have come down from a canopy as tall as the woods to small trees. A grey
  mangrove went from 13.9 m to 5.3 m; its panel reads "Grey Mangrove ... (Samphire Saltmarsh)".
- **The Blue Mountains (Jamison Valley).** The Christmas bush under the moist forest's gums went from 13.0 m to 3.4 m; its
  panel names it, in Upper Blue Mountains Moist Forest. The gums are unchanged.
- **A wet gully: Sydney Basin Warm Temperate Rainforest near Katoomba.** At 300 m (40°) the rainforest stands as it stood.
  The coachwoods clicked are 18.2 m and 18.9 m in both cities: canopy in a rainforest's pool. A few smaller trees in the
  gully are lower.
- **Views discarded.** In three of the gully views (110 m at 20° and 32°, one 300 m at 40°) the snapped camera sat inside
  the valley wall and saw the sea plane through the terrain. A gully at Bowen Mountain lies beyond the height grid's
  northern edge, in the fog. Those views were discarded.

The console showed nothing but the `/api/` requests the harness answers 404.

What looks wrong, or may:

1. **The heaths and the mangroves read open, almost park-like.** A crown with no width is sized from its height, so a small
   tree's crown has about a fifth of the area it had (88 to 19 m² on average, by the click's radius). The bake's spacing
   was set for canopy trees (one in 50 m² of wood), and no shrub is drawn. So a mallee heath (Ku-ring-gai) and Towra's
   mangroves now show more pale ground between their trees than crown. The real thing is closed: a heath of shrubs to 2 m
   under its mallees, a mangrove forest closed at 3 to 6 m. The heights are now right; the cover is not. Three ways to
   mend it, for the page or the bake:
   - a denser spacing where the trees are small;
   - a wider crown for a small tree than its height gives;
   - a shrub layer.
2. **A small tree takes a canopy tree's place instead of standing under it.** The bake places one layer of trees at its own
   spacing, and a pool picks each tree's taxon by its place. So where a pool is 15% small trees, the canopy loses 15% of
   its crowns, and the small trees fill the gaps between the gums. They stand under a gum only where a neighbour's crown
   reaches over them. A real understorey is added to the canopy, not cut from it. Lane Cove's canopy reads a little
   thinner than it did. This is the bake's structure, beyond the words; an understorey drawn as extra trees would be a
   later step.
3. **The low woodlands still stand tall** (3578, 3590 and the others under "What stays wrong" above): their eucalypts are
   canopy and keep the land use's 9 to 20 m. Beside a mallee heath, now 3 to 10 m, a low heathy woodland such as 3578 still
   stands at a forest's height, so the step between them is larger than it is on the ground. That is the community-height
   step, still hers to weigh.
4. **The mangroves' ground** is the pale land of the rest of the bush, not mud. That was already so; it shows more now that
   the mangroves are small and open.

## Credits

- `DATA_LICENSES.md`, Sydney: the map (release C2.0.M2.2) and BioNet, © NSW Department of Climate Change, Energy, the
  Environment and Water, CC BY 4.0, with their links, what was changed, and that each species is an estimate. Neither asks
  for wording beyond BioNet's citation ("BioNet Vegetation Classification", with the date read), which it uses.
- Sydney's About panel (`credits` in `shared/cities/sydney.json`): "In the bush, each tree's likely species, estimated: the
  State Vegetation Type Map and the BioNet Vegetation Classification (© NSW Department of Climate Change, Energy, the
  Environment and Water, CC BY 4.0), changed: the map traced to a grid and each plant community's trees weighted from its
  survey plots."
- `registry/sydney/vegetation.json`: `nsw-svtm-extant-pct` and `bionet-vegclass-pct-growthform` `baked`, each with the
  version and tar.

## The release

`release/living-sydney-city-735496ff8a.tar` in this worktree, 429,736,448 bytes, SHA-256
`c9e50920c1242ddaa278990ba7ad0c9b374d0e7016445eb9f84d3f1cbec2ea24`, written by `CITY=sydney tools/pack-city.sh` on 6 December
2026 and pinned in `deploy/cities/sydney.env`. It replaces part two's `release/living-sydney-city-c9d40c528a.tar`
(428,862,976 bytes, SHA-256 `bfde478f58c350b1eea0ef4b8bd60f90a3a076ad8f0d290dbc1946301e3b089a`), which is the live city and
stays in `release/`. Not deployed: `deploy/push.sh` would send it.

## The communities and the map

The map's box (-34.1, 150.27 to -33.6, 151.4) is 579,986 ha, sea included. In it the map places 109,814 polygons of 191
communities, 266,867 ha of native vegetation as traced; the rest is 'Not classified' (cleared, built or planted land, which
was not fetched) or sea. 177 communities have a pool, covering 264,852 ha, 99.2% of the native vegetation and 46% of the box.
The ten most extensive hold 52% of that.

The 14 with no pool, and why:

- No species in BioNet: PCT 1782 Hornsby enriched sandstone exposed woodland, decommissioned (16 ha).
- No tree in any plot: 3977 Sydney Coastal Headland Lagoon Sedgeland, 3981 Tableland Semi-permanent Shallow Wetlands, 4141
  Coastal Headland Saltmarsh (1 ha between them).
- Fewer than half a tree species a plot on average (the tree line, below): 3925 Sydney Sandstone Button Grass Sedgeland (767
  ha, 0.12), 3810 Southern Sydney Rockplate Heath (990 ha, 0.30), 3975 Southern Lower Floodplain Freshwater Wetland (110 ha,
  0.43), 3963 Estuarine Reedland (59 ha, 0.48), 3410 Spinifex Strandline Grassland (29 ha, 0.12), 3967 Northern Lower
  Floodplain Eleocharis Wetland (18 ha), 4103 Sporobolus virginicus Saltmarsh (18 ha), 3921 Coastal Sydney Sand Saw-sedge Wet
  Shrubland (7 ha), 3923 Sydney Coastal Sandstone Creekline Swamp Heath (2 ha), 3920 Coastal Clifftop Shrubby Marsh (under a
  hectare). 2,015 ha for the fourteen: a tree the bake finds there keeps the bake's own mix.

Fourteen communities trace to no cell at all: polygons that cross the box's edge with a sliver inside too small to hold a
cell's centre, mostly tableland types west of Katoomba. All fourteen have pools that no cell points to; they cost 14 of the
1,023 sources a tile has room for.

## The ten most extensive communities' pools

Each taxon with its weight, then BioNet's frequency (the share of the community's plots it is in) and median cover score; a
taxon drawn from several of BioNet's names lists each. Taxa under 2% are counted, not named; all are in
`tools/bake/trees/sydney-bush.json`. Checkable against `VegetationClassification_PCTGrowthForm` filtered to the PCT id.

1. **3617 Sydney Hinterland Peppermint-Apple Forest** (dry sclerophyll, shrubby): 20,928 ha, 134 plots, 6.18 tree species a
   plot; 8.5% of the weight cut. *Eucalyptus piperita* Sydney Peppermint 38.1% (0.93, 3); *Corymbia gummifera* Red Bloodwood
   31.9% (0.78, 3); *Angophora costata* Sydney Red Gum 5.8% (*A. costata* 0.84, 2; *A. euryphylla* 0.01, 2); *Syncarpia
   glomulifera* Turpentine 4.8% (0.7, 2); *Angophora bakeri* Narrow-leaved Apple 4.1% (0.1, 3); *Banksia serrata* Saw Banksia
   4.0% (0.59, 2); *Ceratopetalum gummiferum* New South Wales Christmas Bush 3.8% (0.55, 2); *Eucalyptus agglomerata*
   Blue-leaved Stringybark 3.3% (0.08, 3); *Eucalyptus umbra* Broad-leaved White Mahogany 2.9% (0.07, 3); and 1 under 2%.
2. **3614 Southern Highlands Sandstone Peppermint Forest** (dry sclerophyll, shrubby): 19,481 ha, 60 plots, 3.88; 6.3% cut.
   *E. piperita* 33.7% (0.91, 3); *Eucalyptus sieberi* Silvertop Ash 20.4% (0.55, 3); *Eucalyptus globoidea* White
   Stringybark 14.8% (0.4, 3); *C. gummifera* 13.7% (0.37, 3); *E. agglomerata* 6.3% (0.17, 3); *Eucalyptus sparsifolia*
   Narrow-leaved Stringybark 3.7% (0.1, 3); *A. costata* 2.2% (0.06, 3); *Eucalyptus elata* River Peppermint 2.2% (0.06, 3);
   and 2 under 2%.
3. **3475 Burragorang Escarpment Ironbark Forest** (dry sclerophyll, shrub/grass): 16,493 ha, 63 plots, 5.48; 1.5% cut.
   *Eucalyptus fibrosa* Red Ironbark 21.5% (0.79, 3); *Eucalyptus punctata* Grey Gum 21.0% (0.77, 3); *Eucalyptus
   eugenioides* Thin-leaved Stringybark 10.9% (0.4, 3); *Eucalyptus crebra* Narrow-leaved Red Ironbark 9.3% (0.34, 3);
   *Allocasuarina torulosa* Rose Sheoak 5.5% (0.2, 3); *Acacia binervia* Coast Myall 3.6% (0.04, 4); *Eucalyptus rossii*
   Inland Scribbly Gum 3.6% (0.04, 4); *Eucalyptus racemosa* Narrow-leaved Scribbly Gum 3.5% (*E. sclerophylla* 0.11, 3;
   *E. signata* 0.02, 3); *E. sparsifolia* 3.0%; *A. bakeri* 2.5%; *C. gummifera* 2.5%; *E. agglomerata* 2.5%; *Notelaea
   longifolia* Large Mock-olive 2.4%; *Corymbia eximia* Yellow Bloodwood 2.2%; *Allocasuarina littoralis* Black Sheoak 2.0%;
   and 3 under 2%.
4. **3320 Cumberland Shale Plains Woodland** (grassy woodland): 16,068 ha, 350 plots, 3.25; 6.7% cut. *Eucalyptus
   tereticornis* Forest Red Gum 36.2% (0.72, 3); *Eucalyptus moluccana* Gum-topped Box 34.2% (0.68, 3); *E. crebra* 15.6%
   (0.31, 3); *Corymbia maculata* Spotted Gum 5.5% (0.11, 3); *Eucalyptus amplifolia* Cabbage Gum 2.5% (0.05, 3); and 4
   under 2%.
5. **3622 Sydney Hinterland Yellow Bloodwood Woodland** (dry sclerophyll, shrubby): 15,663 ha, 153 plots, 4.93; 4.4% cut.
   *A. bakeri* 47.8% (0.67, 3); *C. eximia* 9.4% (0.79, 2); *Eucalyptus consideniana* Yertchuk 8.3% (0.02, 5); *C.
   gummifera* 8.2% (0.69, 2); *E. punctata* 5.9% (0.5, 2); *E. sparsifolia* 5.1% (0.43, 2); *E. racemosa* 3.5% (*E.
   racemosa* 0.05, 2; *E. sclerophylla* 0.04, 3); *B. serrata* 2.6% (0.22, 2); *A. costata* 2.5%; *E. eugenioides* 2.1%; and
   3 under 2%.
6. **3611 Nattai Plateau Bloodwood-Peppermint Forest** (dry sclerophyll, shrubby): 12,476 ha, 63 plots, 4.57; 6.3% cut.
   *C. gummifera* 38.1% (0.96, 3); *E. piperita* 30.2% (0.76, 3); *E. globoidea* 6.8% (0.17, 3); *C. eximia* 5.6% (0.14, 3);
   *E. eugenioides* 5.3% (0.04, 4); *E. sparsifolia* 2.8%; *S. glomulifera* 2.8%; *E. agglomerata* 2.3%; *B. serrata* 2.2%;
   and 3 under 2%.
7. **3595 Sydney Coastal Sandstone Gully Forest** (dry sclerophyll, shrubby): 11,849 ha, 222 plots, 5.82; 7.8% cut. *A.
   costata* 37.6% (0.86, 3); *E. piperita* 37.1% (0.85, 3); *B. serrata* 6.5% (0.89, 2); *C. gummifera* 5.5% (0.75, 2); *C.
   gummiferum* 4.9% (0.67, 2); *A. littoralis* 2.8% (0.39, 2); *Eucalyptus pilularis* Blackbutt 2.2% (0.05, 3); and 2 under
   2%.
8. **3140 Blue Mountains Sandstone Turpentine Moist Forest** (wet sclerophyll, shrubby): 10,140 ha, 34 plots, 6.78; 6.1% cut.
   *S. glomulifera* 30.5% (0.79, 3); *E. piperita* 18.9% (0.49, 3); *Angophora floribunda* Rough-barked Apple Myrtle 14.3%
   (0.37, 3); *C. gummiferum* 13.1% (0.34, 3); *A. costata* 4.9%; *Eucalyptus deanei* Mountain Blue Gum 4.5% (0.7, 2); *E.
   agglomerata* 3.9%; *N. longifolia* 3.5%; *Tristaniopsis collina* Mountain Water Gum 3.0%; *Acacia elata* Cedar Wattle 2.2%
   (0.61, 1); and 1 under 2%.
9. **3619 Sydney Hinterland Enriched Sandstone Bloodwood Forest** (dry sclerophyll, shrubby): 7,700 ha, 178 plots, 4.76; 6.6%
   cut. *C. gummifera* 34.4% (0.85, 3); *E. racemosa* 13.8% (*E. sclerophylla* 0.24, 3; *E. racemosa* 0.1, 3); *Eucalyptus
   oblonga* Stringybark 13.4% (0.33, 3); *E. globoidea* 8.9% (0.22, 3); *A. bakeri* 8.5% (0.21, 3); *E. sparsifolia* 5.7%;
   *E. pilularis* 3.6%; *E. punctata* 2.9%; *A. littoralis* 2.2%; *A. costata* 2.2%; and 3 under 2%.
10. **3321 Cumberland Shale-Sandstone Ironbark Forest** (grassy woodland): 7,271 ha, 242 plots, 5.82; 8.0% cut. *E.
    punctata* 27.0% (0.66, 3); *E. fibrosa* 13.5% (0.33, 3); *E. globoidea* 11.5% (0.28, 3); *E. eugenioides* 10.2% (0.25,
    3); *E. tereticornis* 5.7%; *E. crebra* 4.0% (0.58, 2); *C. maculata* 3.7%; *Eucalyptus paniculata* Grey Ironbark 3.7%;
    *A. littoralis* 3.0%; *E. pilularis* 2.9%; *Acacia parramattensis* Parramatta Wattle 2.7%; *Eucalyptus longifolia*
    Woollybutt 2.5%; *E. sparsifolia* 2.5%; *Eucalyptus beyeriana* (no common name) 2.0%; and 4 under 2%.

Across all pools, by area: eucalypts (*Eucalyptus*, *Corymbia*, *Angophora*) carry 84% of the weight; 205 taxa appear, 1 to
27 to a pool, 10.6 on average.

## Choices, and why

**The weight: frequency times mean cover.** Each tree row's weight is its frequency in the community's plots times the cover
a tree of its median cover score has on average in NSW's plots: 1.0, 1.8, 10.8, 36.0, 62.8 and 82.1% for scores 1 to 6
(McNellie et al. 2019, as tabulated for the six-class scale and trees in DPIE 2019, *Floristic data audit and preparation
for data driven benchmarks*, Table 12; the scale's classes are in BioNet's data standard 2.5, Table 21). That is the cover
the species has in an average plot of the community. Frequency alone would count the understorey: *Banksia serrata* is in
89% of the Gully Forest's plots, more than either canopy tree, but under 5% cover where it is. The bake's own trees are crowns
found from the air, so the canopy should carry the weight. The mean, not the middle of the class, because within a class
cover is skewed low. The cost: a species in few plots with high cover where it is weighs a good deal. *Eucalyptus
consideniana* is in 2% of 3622's 153 plots at score 5 and gets 8.3% of its trees.

**The tree line: BioNet's own growth form.** A row is a tree when BioNet's primary growth form group is 'Tree (TG)'. BioNet
files palms under 'Other (OG)' with palm lilies, the Gymea lily and a climbing cane, so the two native palms that stand as
trees (*Livistona australis*, *Archontophoenix cunninghamiana*) are taken as trees and the rest of that group is not. Tree
ferns are not trees here. A species BioNet calls a shrub is left out even where it grows into a small tree (*Pittosporum
undulatum* among them). A subspecies or variety folds into its species; an intergrade or an unnamed hybrid of two species
gives each half its weight; a named hybrid (*Eucalyptus* × *kirtoniana*) stays itself. A community has a pool only if its
plots hold at least half a tree species on average (the sum of its trees' frequencies): below that its trees are strays at
a heath's or a wetland's edge, and a tree the bake finds there is more likely the next community's or a planting.

**The tail: 1%.** A taxon carrying under 1% of its community's weight is dropped and the rest scaled back to 1: under one
tree in a hundred, a share drawn from one or two plots is noise, and short pools keep the tiles small. By area, 5.8% of the
weight is cut; dry forests lose 4 to 7%, wet grassy forests 11%. The most is a hectare of Far North Lowland Subtropical
Rainforest, which loses 44% to its many rare species; no larger rainforest loses more than 15%.

**The cell: 1/10,000 of a degree**, about 11 m north to south and 9 m east to west, 0.0103 ha. The map is a regional one,
its polygons a 5 m raster traced and its patches drawn at a scale coarser than ten metres, and the trees it labels are crowns
several metres across: a finer cell would claim a precision the map does not have, and at 5 m the whole map's grid would be
about 460 MB in memory. Each polygon was fetched simplified to about 3 m (`maxAllowableOffset` 0.00003°), which keeps the stair
steps' area, and traced by cell centres (even-odd, so holes and multi-part polygons hold): polygons wholly inside the box
trace to 1.0007 of their own area in all, and each above 20 ha to between 0.996 and 1.010. A later polygon overwrites an
earlier one where two touch a cell.

**The 2016 metropolitan map: not used.** Its licence allows it (CC BY 4.0, decision 4). But its PCT ids are the old
classification (849 for Cumberland Shale Plains Woodland is decommissioned), its dominant species are one free-text string
to a map unit, abbreviated and misspelt ('E.tereticornis/E.molucanna+/-E.crebra/E.eugeinioides'), it stops at the plain,
and it is mapped from 2010s imagery where the State Vegetation Type Map is from 2025. Using it means expanding its
abbreviations by hand and matching its units to the new types, for a change only east of the mountains; it changed nothing
here. Its record says so.

## Names

The trees of the 191 communities are 365 species as BioNet spells them, after folding. Each was named as the councils' trees
are, through `tools/bake/trees/names.csv`:

- 133 were already in names.csv from the councils of both cities. They keep their rows; the only change is BioNet's id added
  to their `sources`, in the column's sorted order. No row another city shares changed otherwise; no row was removed.
- 232 are new rows, `sources` `bionet-vegclass-pct-growthform`. The Atlas of Living Australia's name matching was asked for
  them as `match_names.py` asks for the councils' spellings (226 requests, a second apart, cached in
  `.geo/sydney/names/ala.json`; the main checkout's cache was not touched), and judged by its `judge()`:
  - 215 exact matches of a species.
  - 15 synonyms, taken to the Atlas's accepted name: *Acmena hemilampra* → *Syzygium hemilamprum*, *Angophora crassifolia*
    → *A. bakeri*, *A. euryphylla* → *A. costata*, *Caldcluvia paniculosa* → *Ackama paniculosa*, *Eucalyptus biturbinata*
    → *E. punctata*, *E. cannonii* → *E. macrorhyncha*, *E. fergusonii* → *E. paniculata*, *E. laophila* → *E. apiculata*,
    *E. praecox* → *E. mannifera*, *E. prominula* → *E. youmanii*, *E. ralla* → *E. tenella*, *E. sclerophylla* and *E.
    signata* → *E. racemosa*, *Euroschinus falcatus* → *E. falcata*, *Geissois benthamiana* → *Karrabina benthamiana*.
    BioNet, which follows NSW's census, keeps most of these eucalypts as species; names.csv follows the Atlas, as it does
    for the councils. So a Hard-leaved Scribbly Gum in BioNet's plots is drawn as a Narrow-leaved Scribbly Gum.
  - 2 take BioNet's current name: *Eucalyptus* × *kirtoniana*, which the Atlas matched to no species; and *Eucalyptus
    oblonga*, which the Atlas gives only as a *pro parte* synonym of *E. globoidea*: a name split between species names none
    of them, so `name_all()` refuses the Atlas's pro parte and misapplied synonyms.
- Common names, for the new rows: the one names.csv already gives the accepted name (15), else BioNet's for any spelling of
  it, the name's own spelling first (188), else the Atlas's (24). BioNet's serve here because no council has these trees.
  Five have none: *Acacia blakei*, *Denhamia bilocularis*, *Eucalyptus ancophila*, *E. beyeriana*, *E.* × *kirtoniana*.
  Only *E. beyeriana* reaches a pool (five communities, 428 ha weighted); the panel will give its scientific name.
  *E. oblonga*'s, from BioNet, is the bare 'Stringybark'.
- The pools' common names then pass through `with_common(…, 'sydney')`, the rule decided in `handoff-common-names.md`, as
  the council's trees do: 12 pool taxa read otherwise than names.csv's rows (*Ceratopetalum gummiferum* 'New South Wales
  Christmas Bush' for 'Christmas Bush', *Tristaniopsis laurina* 'Water Gum' for 'Kanooka', *Allocasuarina torulosa* 'Rose
  Sheoak' for 'Forest Oak', among them).

Nothing was left unnamed: no tree row in these communities names only a genus ('*Eucalyptus* sp.'), and every spelling has a
species.

## The tally, and the trait rows

`docs/natural-world/sydney-bush-taxa.csv`: each of the 205 taxa in the pools, its common name, the hectares of bush it is
weighted over (each community's area times the taxon's weight there, summed), the communities it is drawn in, and whether
`shared/nature/trees.json` has a row for its species, only its genus, or neither (with the key).

Share of the pools' weight with a trait row, weighted by each community's area: species 15.1%, genus only 77.3%, none 7.6%.
Unweighted, pool by pool: species 32.9%, genus 55.2%, none 11.9%. By taxa: 33 species, 124 genus, 48 none. The eucalypts
carry the genus share: *E. piperita* (31,596 ha), *Corymbia gummifera* (26,708), *E. racemosa*, *Angophora bakeri*, *E.
tereticornis*, *E. fibrosa* all draw on the genus's row. The largest with no row at all: *Syncarpia glomulifera* Turpentine
(10,803 ha), *Ceratopetalum gummiferum* (3,544), *Notelaea longifolia* (1,759), *Ceratopetalum apetalum* Coachwood (1,336),
*Avicennia marina* Grey Mangrove (1,121), *Doryphora sassafras* (821). Those six would add 7% of the bush to the trait table.

## The licences, read where the data was fetched

- **State Vegetation Type Map** (`nsw-svtm-extant-pct`), release C2.0.M2.2: SEED's record, read 5 December 2026,
  `license_title` 'Creative Commons Attribution 4.0', `license_url` https://creativecommons.org/licenses/by/4.0/, organisation
  NSW Department of Climate Change, Energy, the Environment and Water; record modified 2026-10-01. Fetched 5 December 2026:
  112 requests (the communities, the ids, 110 pages of up to 1,000 polygons), 218,287,357 bytes as sent, the largest page
  6.3 MB; 49 MB as cached (gzip) in `.geo/sydney/misc/svtm/`. The grid, `.geo/sydney/misc/svtm-pct.npz`, is 4.5 MB.
- **BioNet Vegetation Classification** (`bionet-vegclass-pct-growthform`): the records of `VegetationClassification_
  PCTDefinition`, `VegetationClassification_PCTGrowthForm` and `SpeciesNames`, read 5 December 2026, carry
  `dcterms_rights` 'CC-BY 4.0' and `dcterms_rightsHolder` 'Department of Climate Change, Energy, the Environment and
  Water'; `dcterms_modified` 2026-10-12. Fetched 5 December 2026: about 90 requests, 9,837,491 bytes, in
  `.geo/sydney/misc/bionet/` (the growth forms 9.5 MB of it).
- **The 2016 metropolitan map** (`nsw-sydney-metro-veg-2016`): SEED's record, read 5 December 2026, 'Creative Commons
  Attribution 4.0'. Not fetched.
- **The Atlas of Living Australia's name matching**: names only, as for the councils (226 requests).

All three records are in `registry/sydney/vegetation.json`. The map's and BioNet's are `baked`, with Sydney `c9d40c528a`;
the 2016 map's stays `verified`. `DATA_LICENSES.md` and Sydney's About panel credit NSW DCCEEW for both ("Credits", below).

No download came near 500 MB and no service near a few thousand requests. Every request carried the User-Agent
`open-data-client/1.0` and nothing else, one at a time, at least a second apart.

## Tests

`tools/bake/tests/test_sydney_bush.py`, 19 tests, standard library only, run with the others by `tests/bake-python.test.ts`:
the name folding (`parts`) and BioNet's names; the weighing on rows in `VegetationClassification_PCTGrowthForm`'s own shape,
cut from 3595's; the cut and the tree line; the tracing on squares, a hole, two outer rings, the grid's edge, a vertex on a
centre line and a real polygon from the map; the window; the cache's pages; OData's next links and quoting; and the contract
on a small table and on the committed one (pools sum to 1, each taxon at least the floor, each reachable from its BioNet
spellings through names.csv, 3595's first two the Sydney Red Gum and the Sydney Peppermint).

`tools/bake/tests/test_compare_city.py` (part two), 3 tests, on tiles written by the bake's own codec: a pool's marks on one
of the bake's own trees (a taxon, a map's source, hsrc 2, basis 1) are the only change `compare_city.py` lets through, and
it catches a tree a decimetre taller, a pooled tree marked observed or without a taxon, and a tree no pool named that gained
a taxon or changed its setting; and a crown from the air (`kind: "aerial"`) beside a pooled tree is counted apart, neither
the council's nor the bake's own.

After merging `94de7d8` (the Melbourne session's aerial counts in the same tool, T's rule for a council tree under a
crown), on this branch: all 94 Python tests pass (`python -m unittest discover -s tools/bake/tests`, with ResourceWarnings
as errors), and so does `tools/bake/test_trees.py`; `CITY=sydney` `vitest run` 205 passed, 39 skipped; `CITY=melbourne` 199 passed, 45 skipped;
the typecheck is clean.

On 6 December, after merging `95d56c9` and baking with the strata: all 111 Python tests pass under the bake's Python with
`-W error::ResourceWarning` (one skips under a Python without shapely), among them the stratum rule's and six of `compare_city.py`'s;
`tools/bake/test_trees.py` passes (159 pooled trees in the hooks' tile); `CITY=sydney` `vitest run` 208 passed, 39
skipped; `CITY=melbourne` 202 passed, 45 skipped; the typecheck is clean.

## What was not verified

- **The pools against the ground.** No field check, and no comparison with the 2016 map's named dominants or with any
  council's trees where they stand in bush. The ten pools above read as the communities' descriptions do; that is all.
- **Small samples.** Eight pools rest on four plots or fewer (128 ha of the map among them); a rare species with high cover
  can weigh a good deal (*E. consideniana*, above).
- **How the grid sits against the bake's own masks.** The map's edges are regional; where bush meets a road, a roof or water
  the grid may reach a cell or so past it. The bake's masks apply to its own trees in any case.
- **The bake's time on a quiet machine.** Another session baked Melbourne in the main checkout while this bake ran, 19
  processes against 19, so 102 s for `bake.py` is an upper bound.
- **The look, beyond the places named in "The look".** Fourteen places (two of them in the fog by the height grid's edge),
  thirteen at both dates, by screenshot; seventeen panels, eleven of them pooled trees. The screenshots are in the session's
  scratch folder, not kept.
- **The deploy.** The tar is packed and pinned, not sent to the server. The live city is `c9d40c528a`; the pin before it
  was `8f05875406`.
- **The look of the strata, beyond its five places** (Lindfield, Ku-ring-gai Chase, Towra Point, the Jamison Valley and a
  Katoomba gully), at one date, by screenshot, with six panels. The drawn crown was not measured: "a fifth of the area" is
  by the click's radius, which the drawing was seen to follow but not checked against. The screenshots are in the
  session's scratch folder, not kept.
- **Whether the bake's time of 6 December was on a quiet machine.** Other sessions' work was not checked for.
- **The fetch after a tidy.** After the cache was fetched, the reads and writes of the cache's JSON were changed to close
  their files; `fetch` was not run again against the services (the tracing and the cache's pages were, from the cache).
- **The Atlas's folding of NSW eucalypts**, and *E. oblonga*'s bare common name, are left as the house rule gives them; a
  hand edit to names.csv would restore NSW's names if wanted.

## Files

- `tools/bake/cities/sydney_bush.py` (new): the fetch, the tracing, the pools, the names, the tally, `TREE_SOURCES`,
  `TREE_POOLS`.
- `tools/bake/cities/sydney.py`: `TREE_SOURCES` and `TREE_POOLS` named from it.
- `tools/bake/trees/sydney-bush.json` (new), `docs/natural-world/sydney-bush-taxa.csv` (new): made by `build`.
- `tools/bake/trees/names.csv`: 232 rows added, 133 rows' `sources` grown by one id.
- `tools/bake/tests/test_sydney_bush.py` (new).
- The strata (6 December): `tools/bake/trees/sydney-bush-strata.csv` (made by `strata` and `build`),
  `tools/bake/trees/sydney-bush-strata-decided.csv` (kept by hand), the word in each entry of `sydney-bush.json`.
- `registry/sydney/vegetation.json` (new; part two: `baked`).
- Part two: `tools/bake/compare_city.py` (pools), `tools/bake/tests/test_compare_city.py` (new), `DATA_LICENSES.md`,
  `shared/cities/sydney.json` (credits), `deploy/cities/sydney.env` (the pin).
- The bake with the strata (6 December): `tools/bake/compare_city.py` (heights by place and band, `--pools`, trait keys
  apart) and its tests; `registry/sydney/vegetation.json` (AusTraits added, BioNet's strata named); `DATA_LICENSES.md`
  and `shared/cities/sydney.json` (AusTraits credited); `deploy/cities/sydney.env` (the new pin).
