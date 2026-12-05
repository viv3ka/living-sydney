# Sydney's council trees: hand-over

The first item of workstream F of `docs/NATURAL_WORLD_PLAN.md`, written 5 December 2026: the City of Sydney's open tree
inventory read into the bake on the framework Melbourne's ten councils use (`docs/natural-world/handoff-melbourne-trees.md`),
Sydney's default mix rewritten so that one council's planes and jacarandas are no longer lent to the whole region, and the
whole city baked, compared with the pinned city it replaces, packed and pinned as `61f277cc13`. Nothing is deployed.

Not done here, as the brief says: Sydney's bush from the vegetation map (it waits on Viveka's decision about estimated
species) and the other councils, which publish nothing open.

## What the bake gets

`tools/bake/cities/sydney.py` names `TREE_SOURCES` and `TREES` from `tools/bake/cities/sydney_trees.py`. Unlike Melbourne's
files, the layer is not one download: the Hub's one-file export is made on demand and first answers 202, "Up to date download
file is being generated", which `inputs.py misc` would save as the file. So `fetch_cos()` pages the feature layer itself,
2,000 trees a request in `OBJECTID` order, 25 requests in all, into `.geo/sydney/misc/trees-cos.geojson` (15.8 MB), once;
`TREES()` calls it, and a cached file is never fetched again. It refuses past 100 requests.

- `TREE_SOURCES`: one source, `{id: 'cos-trees', name: 'City of Sydney', asof: '2026', licence: 'CC BY 4.0'}`; the id is the
  record's in `registry/sydney/city.json`.
- `TREES(geo, bounds)` returns the contract's nine arrays, as Melbourne's does: `lon`, `lat`, `h`, `crown`, `name`,
  `common`, `basis` (2, observed), `src` (0) and `hsrc`. Heights are got over the whole map and the trees cut to `bounds`
  after, so a box bakes its trees as the whole city would.
- `cos_row()` turns one feature into a `Tree` or the reason it is dropped (no position; a status other than `Tree`, which no
  row has today). A `Z_` before a name (seven river red gums and a rose) is dropped from the spelling; the spelling is
  otherwise kept as written and named through `tools/bake/trees/names.csv`.
- `read(misc, box)` has Melbourne's signature, so `tools/bake/trees/match_names.py` and `taxa.py` work for Sydney unchanged
  (`CITY=sydney`). `build()` gives the report `taxa.py` writes.
- `cut()` moved from `melbourne_trees.py` to `tree_inventory.py`, where both cities' readers take it.

## The licence, read where the data is fetched

The layer's item (id `15c4713a688a48fcb604fc343118af05`, owner `cityofsydneyspatial`) gives its licence in its own
`licenseInfo` field: a link to https://creativecommons.org/licenses/by/4.0/ whose image is labelled "Creative Commons
Attribution 4.0 International License", beside the City's "Open Data" mark. Its `accessInformation`, the credit, reads "City
of Sydney". The Hub's record of the same item gives `license: CC-BY-4.0` and a structured licence "Attribution 4.0
International" (read 5 December 2026, 07:28 UTC; the record was last modified 4 December 2026, 16:10 UTC). Nothing asks for
wording of its own, so the credit is the title, the council, the licence and a link (`DATA_LICENSES.md`, Sydney's About
panel).

Nothing is read from the City's Tree Species List (CC BY-SA), its register of significant trees or its street tree master
plan (all rights reserved).

## The trees

49,582 trees, every one a point inside the map (151.175° to 151.233° E, 33.854° to 33.924° S), every one with a species
name, a height, a north–south canopy spread and a trunk diameter, and every one `Tree_Status` "Tree": 35,417 street trees and
14,165 park trees. 18 are listed twice (the same name within 0.2 m) and one of each pair is dropped, leaving **49,564**.

### How the council's heights and crowns were got, and `hsrc`

The layer's metadata (its description, its `metadata.xml` of 19 May 2023) says only that it holds "the location of trees in
the City of Sydney including tree type, species, common name, height, canopy, status, age and DHB"; it does not say how
height or canopy were measured. The values say something: 98.7% of heights and 99.2% of spreads are whole metres, the
commonest heights 7, 6, 8, 5 and 9 m, and the trunks whole centimetres. That is the mark of an arborist's estimate recorded
at inspection, not of a laser or LiDAR. They are still the council's own figures for each tree, so they keep `hsrc` 0, "the
council's own", as Melbourne's measured and classed heights do; the panel says "about N m", which is what they are.

The crown is `TreeCanopyNS`, the spread north to south, taken as the crown's diameter; the layer gives no east–west spread.
Spreads run from 0.5 to 41 m, median 5; the crown is wider than the tree is tall for 8.6% of trees (figs, mostly), and twice
as wide for 78.

Five values are slips: heights of 812 m (an ironbark with a 26 cm trunk) and 134 m (a spotted gum with a 19 cm trunk), and
trunks of 4,438 cm, 1,004 cm and 435 cm. No height or crown above 60 m and no trunk above 400 cm is believed. The two trees
whose heights are refused take a height from their trunks, by a fit of height on trunk diameter for their genus made from
the council's own trees (`fit_heights`, as in Melbourne), and `hsrc` 2, estimated. The three refused trunks belong to trees
with heights of their own, which keep them.

Heights after that, of the 49,564: median 8 m, the middle half 6 to 13 m, the 99th percentile 24 m, the tallest 36 m.
Planes (3,575) have a median of 16 m; jacarandas (1,564) 9 m; figs (2,375) 12 m, the tallest 35 m.

## Names

`CITY=sydney python tools/bake/trees/match_names.py .geo/sydney` matched the 369 spellings. 277 were already in
`names.csv` from Melbourne's councils; 92 are new rows.

A first run rewrote rows Melbourne already uses: the script chose each species' common name from the councils it was run for,
so Sydney's run changed 26 of Melbourne's common names ("Norway Maple" to "Norwegian Maple", "Kauri" to "Kauri Pine") and the
plane's accepted name from `Platanus × hispanica` to `Platanus hispanica`, which would have lost the trait row. The brief says
names.csv is added to, not replaced, so `match_names.py` now keeps any row another city's councils share as it stands (only
its `sources` grow), gives an accepted name already in the table its common name there, and takes a hybrid's `×` from the
table as well as from the run. Run again, nothing in Melbourne's 2,664 rows changes but their sources; Melbourne's next bake
names its trees exactly as now.

Ten of the new rows are corrected by hand (`how` beginning "edited", which the script keeps):

| Spelling | Trees | Named | Why |
|---|---:|---|---|
| Waterhousea flori. 'Green Ave' | 289 | Syzygium floribundum | the epithet cut short; the Atlas gave only the genus |
| Bizmarckia nobilis | 35 | Bismarckia nobilis | misspelt |
| Mag. grandiflora 'Little Gem' | 25 | Magnolia grandiflora | the genus cut short |
| Michelia champaca | 19 | Magnolia champaca | the Atlas sends *Michelia* to *Barringtonia* |
| Hibiscus rosa sinensis | 6 | Hibiscus rosa-sinensis | GBIF's fuzzy match went to *Hibiscus rossii* |
| Michelia alba | 3 | Magnolia × alba | as *M. champaca* |
| Alloxylon flammeum | 9 | (common name) Tree Waratah | the Atlas's common name is "Ak" |
| Meryta denhamii | 4 | (common name) Denham's Meryta | a capital S |
| Rose sp. | 1 | Rosa | |
| Not Required | 3 | nothing | no plant's name |

Of the 49,564 trees, 48,881 are named to a species, 662 to a genus and 21 to nothing (18 "Unknown", 3 "Not Required"): 335
taxa, listed with their counts in `docs/natural-world/sydney-tree-taxa.csv`.

Against the trait table (`shared/nature/trees.json`, 168 rows), 43,176 trees find their species' row and 4,259 their genus's;
**2,108 (4.3%) find none** and are drawn from the mix. The commonest without a row, for S if the table grows: *Stenocarpus
sinuatus* (159), *Harpullia pendula* (153), *Harpephyllum caffrum* (134), *Libidibia ferrea* (120), *Buckinghamia celsissima*
(114), *Syncarpia glomulifera* (98), *Syagrus romanzoffiana* (78), *Hymenosporum flavum* (75), *Castanospermum australe*
(68), *Hibiscus tiliaceus* (61).

Two common names in rows Melbourne made were poor for Sydney: *Ficus macrophylla* was "Figwood" (the Atlas's name; the
council and most people say Moreton Bay Fig) and *Ficus microcarpa* "Fig" (Sydney's are nearly all var. *hillii*, Hill's
Fig). From version `8f05875406` a species takes the common name its councils give it most often, save for a few mended by
hand, so these read Moreton Bay Fig and Hill's Fig, and 93 other species change with them: `handoff-common-names.md`.

## Sydney's default mix

`season.mix` in `shared/cities/sydney.json` was the City of Sydney inventory's seven commonest species by count, a fifth of
them planes and one in eleven a jacaranda. A rebake draws every tree no survey names, from Katoomba to Bondi, from that mix,
so a fifth of them would stand bare in July and one in eleven turn purple from October to December: one council's streets
lent to the whole region, which the plan warns against. As decided in the brief, outside a survey the mix now holds only
evergreen rows whose blossom is not a mass, so that the seasons' spectacle appears only where a tree is observed:

- `any`: brush box, broad-leaved paperbark, water gum (kanooka), spotted gum and Sydney red gum, 2 each.
- `park`: the same, and the Moreton Bay fig at 1.
- `bush`: unchanged (eucalypts 6, Sydney red gum 2, corymbia 1, melaleuca 1).

The weights are plainly representative, not counts, and the note says why. Of the five, the spotted gum flowers white in
winter and the others white or yellow in summer, none of it a mass, which `tests/trees.test.ts` now checks for every row of
`any` and `park` in every month (it fails on the old mix). The council's planes and jacarandas are drawn where they stand,
from the inventory.

## Tests

`tools/bake/tests/test_sydney_trees.py` (8 tests: the row reader on features as the layer gives them, the `Z_` prefix, the
slips, drops, a box, the source, `hsrc`, the hand-corrected names), with Melbourne's 36 still passing. `tests/trees.test.ts`
gains the mix test above. `CITY=sydney` and `CITY=melbourne` `npx vitest run` and `tsc` pass.

## What a bake of Sydney costs

Inputs were cloned (`cp -c`) from the main checkout's `.geo/sydney`, which was not changed; only `misc/trees-cos.geojson`
is new, and `names/` (the name services' answers, seeded from Melbourne's cache, so the Sydney run put only 117 new questions to the Atlas, one a second at most). With
every input cached, the whole map (104 by 55 km, 12,165 tiles considered, 5,014 tree tiles written) bakes in **125 s** on
this Mac (20 cores, 128 GB): `bake.py` 89 s across 18 worker processes, the largest of them 4.7 GB at its peak; `shore.py`
2 s; `shapes.py` 16 s; `codec.py` 18 s. The baked folder is 408 MB. Reading and naming the council's trees takes under a
second of that. From nothing, the cost is the inputs' own: the NSW ground model's slow image service (about 20 minutes, as
`tools/bake.sh` says) and 25 requests for the trees.

A box of the centre (`BAKE_BOX=-33.895,151.185,-33.845,151.235`, its inputs cut from the city's: OpenStreetMap clipped with
`osmium`, Overture's three files filtered to the box by `fetch_overture.py`'s own test, the ground tiles cloned, the rasters
rebuilt) baked in 20 s with 24,486 of the council's trees, and the same trees, in the same places and at the same heights,
as the whole bake gives. Seen in a browser, a box fades to fog beyond about a kilometre from its centre: the client fades the
world toward the fog colour within 3 km of the height grid's edges (`fog()` in `web/src/engine/env.ts`), and a 6 km box is
nearly all edge. That is the box, not the trees; the whole city has no such fade.

## Against the pinned city

`tools/bake/compare_city.py release/living-sydney-city-5e2f970947.tar web/public/sydney/city` (the pinned tar from the main
checkout, read only):

- Every building tile (`b` 3,619, `m` 3,619), ground tile (`g` 5,233), far terrain (`f` 363), the height grid, places,
  shapes and shore are the same; the far building tiles (`l` 271) the same, 157 of them with their parts in another order.
- `meta.json` differs only in `trees` (now true) and `v`.
- `trees.json` is new: one source, `cos-trees`, and 336 taxa.
- All 5,014 tree tiles change, because each now carries `q`, the setting (street, park, bush) the client draws a
  representative tree from. In 4,975 of them the trees themselves, place and height, are exactly the old ones. In the 39
  tiles the council's trees cover (tiles −4 to 2 east, −7 to 1 north), the bake dropped 8,044 of its own trees within 4 m of
  a council tree (20 m in a park), and added the council's 49,564. In all: 17,646,430 trees before, 17,687,950 after.

So only the trees change, and outside the City of Sydney only how they are drawn: from the new evergreen mix.

## The look, 5 December and 15 July

At noon light, from 220 m off, in the whole bake:

- **Hyde Park**: the council's figs stand 29 m tall with crowns 20 m across, green in both months; a plane beside the path
  is bare in July; a jacaranda purple in December.
- **A street of planes** (Surry Hills, by Clifton Reserve): crowns 24 m across in December, with the brush box beside them in
  white flower; bare in July, the evergreens around them green.
- **A jacaranda** (Darlinghurst): purple in December among Illawarra flame trees in red, green in July.
- **Macquarie Street, Prince Alfred Park** (a park the council surveyed): council trees, named and measured.
- **Beyond the boundary**: Bradfield Park at Milsons Point (North Sydney) and the Royal Botanic Garden, which the council
  does not survey, are the bake's own trees, green in both months.
- **The join**, along Johnstons Creek between Glebe and Annandale: in December the jacarandas are purple on the Glebe side
  only, in July the planes bare on the Glebe side only; Annandale, across the creek, is green in both. There is no seam
  but the creek.
- **Far from the boundary**: Penrith's centre and Parramatta Park are evergreen in July.

Clicked from above, each tree aimed at was the one selected, and its panel read, for the council's: "From the City of
Sydney's tree inventory, as of 2026. Height about 29 m, Crown 20 m across. Observed · City of Sydney" (Hyde Park's fig; the
plane, the jacaranda and Prince Alfred Park's fig likewise); and for the bake's own at Milsons Point and in the Botanic Garden:
"Tree. Drawn to stand for the trees here. It is not a surveyed tree, so neither its kind nor its size is known.
Representative". Prince Alfred Park's fig read "Figwood" in `61f277cc13`; from `8f05875406` it is "Moreton Bay Fig"
(under Names, above).

## The release

- `release/living-sydney-city-61f277cc13.tar`, 401,005,056 bytes, SHA-256
  `78d90fb91cf67b576400d0c41d8f8859aefe990c509e49732b841b2cbb71141d`, pinned in `deploy/cities/sydney.env`. Compared with
  the folder it was packed from, every file is the same.
- `registry/sydney/city.json`: `cos-trees` is `baked`, with the licence as read and the figures above.
- Credits: `DATA_LICENSES.md` (Sydney's list) and Sydney's About panel (`credits` in `shared/cities/sydney.json`).
- `tests/city.test.ts` is unchanged: it checks neither the pin nor the bake's sources, and its baked-city tests pass on
  `61f277cc13`.

## What was not verified

- How the council measured heights and spreads: its metadata does not say (above).
- The two fitted heights' panels ("not measured; drawn at about N m") were not clicked; the wording is T's and is tested.
- `registry/sydney/_status.json` is generated by the server and still says `cos-trees` is verified; it was not regenerated.
- The live site: nothing is deployed.

## Files

- `tools/bake/cities/sydney_trees.py` (new), `tools/bake/cities/sydney.py` (two lines), `tools/bake/cities/tree_inventory.py`
  (`cut`), `tools/bake/cities/melbourne_trees.py` (imports `cut`).
- `tools/bake/trees/match_names.py` (shared rows kept), `tools/bake/trees/names.csv` (92 rows added; 277 rows' `sources`
  gain `cos-trees`).
- `tools/bake/tests/test_sydney_trees.py` (new), `tests/trees.test.ts` (the mix test).
- `shared/cities/sydney.json` (mix, note, credits), `DATA_LICENSES.md`, `registry/sydney/city.json`,
  `deploy/cities/sydney.env`, `docs/natural-world/sydney-tree-taxa.csv` (new), this file.
