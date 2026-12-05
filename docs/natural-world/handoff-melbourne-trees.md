# Melbourne's council trees: hand-over

Workstream G, part 1, of `docs/NATURAL_WORLD_PLAN.md`, written 5 December 2026. Ten councils' open tree inventories are read
into one cleaned table the bake can take, to the plan's tree contract. The join to tiles is a later part.

## What the bake gets

`tools/bake/cities/melbourne.py` names `TREE_SOURCES` and `TREES`; both live in `tools/bake/cities/melbourne_trees.py`, and
the ten files join `MISC`, so `inputs.py misc` fetches them into `.geo/melbourne/misc/` with the city's other files.
`bake.py` is untouched.

- `TREE_SOURCES`: ten dicts `{id, name, asof, licence}` in a fixed order; `id` is the record's id in
  `registry/melbourne/trees.json` (the City of Melbourne's stays `com-trees` in `city.json`).
- `TREES(geo)` returns one container of eight arrays of one length, in the contract's order and also by name (`t.h`,
  `t['h']`): `lon`, `lat` (f8, WGS84), `h` (f4, metres, never empty), `crown` (f4, metres across, NaN where nobody says),
  `name` (accepted botanical name with `×` for hybrids, or `''`), `common`, `basis` (u1, always 2: observed), `src` (u1).
- **`src` counts from 0** into `TREE_SOURCES`. The contract's `trees.json` puts `null` at index 0 of its sources list, so
  whoever writes that file adds 1.
- `crown` is a diameter. Where a council gives two widths (Casey: east–west and north–south) it is their mean; where only
  Vicmap gives one, twice Vicmap's canopy radius.
- Names come through `tools/bake/trees/names.csv` (council spelling → accepted name, common name, rank, how matched,
  councils). The trait table's key for a name is `trait_key()` in `tools/bake/cities/tree_inventory.py`: lower-case ASCII,
  hyphenated, `×` as `x` (`platanus-x-hispanica`).
- From the cache, `TREES()` takes about 15 seconds. On a machine without the Vicmap cells cached it first fetches them
  (about 1,970 requests, one after another, some 45 minutes) and refuses past 4,000; `build(geo, fetch=False)` reads only
  the cache.

To run it alone, or rebuild the names and the taxa list:

```bash
CITY=melbourne .geo/venv/bin/python tools/bake/inputs.py misc .geo/melbourne/misc
```

```bash
CITY=melbourne .geo/venv/bin/python tools/bake/cities/melbourne_trees.py .geo/melbourne
```

```bash
CITY=melbourne .geo/venv/bin/python tools/bake/trees/match_names.py .geo/melbourne
```

```bash
CITY=melbourne .geo/venv/bin/python tools/bake/trees/taxa.py .geo/melbourne
```

`match_names.py` asks the Atlas of Living Australia's name-matching service at most one request a second and keeps every
answer in `.geo/melbourne/names/ala.json`; a second run asks nothing it has asked before. It merges into `names.csv`
rather than overwriting it: a row corrected by hand, its `how` beginning `edited`, stays as it stands. The readers are
tested on rows in each file's own shape (`tools/bake/tests/test_melbourne_trees.py`, run with the repository's tests
through `tests/bake-python.test.ts`).

## Trees by council and in all

| Council | Rows in the file | Outside the map | Not standing | Repeats | Kept |
|---|--:|--:|--:|--:|--:|
| City of Melbourne | 82,064 | 0 | 0 | 90 | 81,974 |
| Casey | 205,614 | 9,843 | 26 | 42,110 | 153,635 |
| Brimbank | 193,295 | 0 | 34,641 | 1,493 | 157,161 |
| Hobsons Bay | 82,100 | 0 | 3,846 | 41 | 78,213 |
| Manningham | 66,904 | 0 | 6,096 | 25 | 60,783 |
| Port Phillip | 46,432 | 0 | 0 | 6 | 46,426 |
| Glen Eira | 59,259 | 0 | 0 | 14 | 59,245 |
| Yarra | 20,782 | 0 | 15 | 7 | 20,760 |
| Wyndham | 97,941 | 1,057 | 1,894 | 55,940 | 39,050 |
| Greater Geelong | 193,820 | 188,900 | 287 | 0 | 4,633 |
| **All ten** | **1,048,211** | **199,800** | **46,805** | **99,726** | **701,880** |

### What was dropped, and why

| Council | Reason | Trees |
|---|---|--:|
| City of Melbourne | listed by two files | 72 |
| City of Melbourne | listed twice in one file | 18 |
| Casey | listed twice in one file | 42,110 |
| Casey | dead | 14 |
| Casey | test record | 9 |
| Casey | stump | 3 |
| Brimbank | removed | 34,641 |
| Brimbank | listed twice in one file | 840 |
| Brimbank | listed by two files | 653 |
| Hobsons Bay | vacant site | 3,470 |
| Hobsons Bay | stump | 221 |
| Hobsons Bay | dead | 101 |
| Hobsons Bay | do-not-plant site | 53 |
| Hobsons Bay | listed twice in one file | 30 |
| Hobsons Bay | listed by two files | 11 |
| Hobsons Bay | no position | 1 |
| Manningham | vacant site | 5,585 |
| Manningham | stump | 511 |
| Manningham | listed twice in one file | 25 |
| Port Phillip | listed twice in one file | 6 |
| Glen Eira | listed twice in one file | 14 |
| Yarra | stump | 15 |
| Yarra | listed twice in one file | 7 |
| Wyndham | an earlier inspection of the same tree | 52,391 |
| Wyndham | listed twice in one file | 3,549 |
| Wyndham | dead | 758 |
| Wyndham | removed | 672 |
| Wyndham | stump | 424 |
| Wyndham | vacant site | 40 |
| Greater Geelong | no tree (NOTREE) | 284 |
| Greater Geelong | stump | 2 |
| Greater Geelong | proposed | 1 |

## Names

Each council's spelling (its botanical column, or its only column where that is all there is: Casey's `description`) is
cut to a binomial — genus, an `x` for a hybrid, epithet; cultivar, variety and subspecies dropped — and asked of the Atlas of
Living Australia's name matching, among plants. An exact, canonical or phrase match is taken; a fuzzy match only when it
is close to the spelling (Pyrus calleryanna, Jacaranda mimosaefolia); a match to the genus alone gives the genus. A name the
Atlas calls a synonym becomes its accepted name (*Waterhousea floribunda* → *Syzygium floribundum*, *Sapium sebiferum* →
*Triadica sebifera*), and a cultivar or variety folds into its species. Hybrids stay hybrids (*Platanus × hispanica*, which
the Atlas gives for the councils' *Platanus × acerifolia*); a genus alone stays a genus.

The Atlas does not mend a misspelt genus: "Qurecus coccinea" comes back as the plant kingdom. So a spelling whose genus
the Atlas does not know is mended to the one genus within a letter or two that the Atlas accepted for another spelling
here (Qurecus → *Quercus*, Jacarandra → *Jacaranda*, Dodonea → *Dodonaea*; never when two genera are about as close), and a
field holding both a common and a botanical name ("Common Lilly Pilly, Syzygium smithii") is read by its botanical part.
Each is asked again.

The Atlas holds the names Australia's herbaria know, and many planted exotics are not among them: *Zelkova serrata*, *Acer
platanoides*, *Pyrus ussuriensis*, *Tilia cordata*. Nor does it mend a misspelt epithet. So where the Atlas gives only the
genus, or nothing, the GBIF Backbone Taxonomy (licence CC BY 4.0, as its record at GBIF gives it, read 5 December 2026;
cite "GBIF Secretariat (2023). GBIF Backbone Taxonomy. https://doi.org/10.15468/39omei") is asked how the species is spelt:
exactly, or within a letter or two at 90% confidence, in the same genus. The Atlas is asked again for that spelling; a
species only GBIF holds keeps GBIF's spelling, and the common name the councils give it most often. GBIF's synonymy is followed
only within the genus and only to a species the Atlas holds (*Robinia pseudoacacia*, *Quercus robur*); elsewhere it sends
cultivated hybrids astray, *Prunus × blireana* to *Prunus bifrons*. Answers are cached in `.geo/melbourne/names/gbif.json`.

Spellings that are common names (most of Casey's, some of Geelong's and Wyndham's) go through, in order: the councils' own
pairs of botanical and common names, where at least five trees pair them and four in five agree on one species; the
Atlas's common-name search; the councils' pairs again, for the genus, where nine in ten agree; and, last, a list by hand
(`HAND` in `match_names.py`) of common names that belong to one species, usually through the cultivar they name
("Chanteclaire Pear" is *Pyrus calleryana* 'Chanticleer'), or to one genus ("Eucalypt", "Cypress Pine"). Names that could
be either of two (She Oak, Cedar, Japanese Elm, Palm, Autumn Blaze) are left out. Anything else is left without a name
and listed. "Unknown", "Not Specified", "Mixed", "Natives", "Powerline Trees" and the like are not names, and get none.

By hand: "Eucalypt" → *Eucalyptus* (3,928 trees), "Sydney Apple Gum" → *Angophora* (794 trees), "Chanteclaire Pear" → *Pyrus calleryana* (362 trees), "Blireana Plum" → *Prunus × blireana* (314 trees), "Variegated Pittosporum" → *Pittosporum* (192 trees), "White Peppermint Gum" → *Eucalyptus* (182 trees), "Aristocrat Pear" → *Pyrus calleryana* (165 trees), "Mop Top Robinia" → *Robinia pseudoacacia* (153 trees), "Narrow Leaved Peppermint" → *Eucalyptus radiata* (151 trees), "Willow Myrtle/Peppermint" → *Agonis flexuosa* (144 trees), "Prunus blireiana" → *Prunus × blireana* (142 trees), "Callery Ornamental Pear" → *Pyrus calleryana* (129 trees), "Calodendron capense" → *Calodendrum capense* (106 trees), "Black She -oak" → *Allocasuarina littoralis* (106 trees), "Ornamental Apple" → *Malus* (96 trees), "Mealy Stringybark" → *Eucalyptus cephalocarpa* (92 trees), "Variegated Willow Myrtle" → *Agonis flexuosa* (88 trees), "Privit" → *Ligustrum* (68 trees), "Feijoa/ Pineapple Guava" → *Acca sellowiana* (65 trees), "LemonScentedTea-tr,LeptospermumPetersoni" → *Leptospermum petersonii* (60 trees), "Bechtel Crab Apple" → *Malus ioensis* (56 trees), "Cypress Pine" → *Callitris* (54 trees), "Fastigiate Maidenhair Tree" → *Ginkgo biloba* (47 trees), "Pinchushion Hakea" → *Hakea laurina* (46 trees), "Broad-leavePaperbark,Mela. quinquenervia" → *Melaleuca quinquenervia* (44 trees), "Little Snowman" → *Eucalyptus pauciflora* (39 trees), "European Black Pine" → *Pinus nigra* (37 trees), "Little Spotty" → *Eucalyptus mannifera* (37 trees), "Cajeput Tree" → *Melaleuca* (37 trees), "Upright Italian Cypress" → *Cupressus sempervirens* (32 trees), "Willow sp." → *Salix* (32 trees), "West. Aust. Red Flowering Gum" → *Corymbia ficifolia* (32 trees), "Small-leaved Lime" → *Tilia cordata* (28 trees), "Paper Birch" → *Betula papyrifera* (26 trees), "Betchel's Crab Apple" → *Malus ioensis* (25 trees), "Lantern Banksia" → *Banksia* (25 trees), "Bristle-tipped Oak" → *Quercus* (25 trees), "Red Forest Gum" → *Eucalyptus tereticornis* (24 trees), "Honey Locust Cultivar" → *Gleditsia triacanthos* (24 trees), "Scrub Cherry" → *Syzygium* (24 trees), "Dwarf Red Spotted Gum" → *Eucalyptus mannifera* (23 trees), "'Crimson Sentry' Norway maple" → *Acer platanoides* (23 trees), "Capital Ornamental Pear" → *Pyrus calleryana* (23 trees), "Snow in Summer, Flax Leaf Paperbark" → *Melaleuca linariifolia* (22 trees), "Euonomys japonicus" → *Euonymus japonicus* (22 trees), "Yellow Flowering Gum" → *Eucalyptus* (21 trees), "Dwarf Brittle Gum" → *Eucalyptus mannifera* (21 trees), "Black Cherry Plum" → *Prunus cerasifera* (21 trees), "Dwarf Snow Gum" → *Eucalyptus pauciflora* (20 trees), "Weeping European Ash" → *Fraxinus excelsior* (20 trees), "Mugga Ironbark, Red Ironbark" → *Eucalyptus sideroxylon* (20 trees), "Canticleer Pear" → *Pyrus calleryana* (18 trees), "Sensation Maple" → *Acer negundo* (16 trees), "Elvin's Plum" → *Prunus cerasifera* (16 trees), "Honeylocus" → *Gleditsia triacanthos* (15 trees), "Tea Tree sp." → *Leptospermum* (15 trees), "Box Elder Cultivar" → *Acer negundo* (14 trees), "Cut Leaf Birch" → *Betula pendula* (13 trees), "Silver-leaved stringybark" → *Eucalyptus* (12 trees), "Frisia Black Locust" → *Robinia pseudoacacia* (11 trees), "Portugese Laurel" → *Prunus lusitanica* (11 trees), "Narrow Leaf Bower Wattle" → *Acacia cognata* (11 trees), "Euonomys" → *Euonymus* (11 trees), "Prickly Tea Tree" → *Leptospermum continentale* (10 trees), "Fiejoa" → *Acca sellowiana* (10 trees), "Purple Sticky Hop Bush" → *Dodonaea viscosa* (9 trees), "Empress Tree" → *Paulownia tomentosa* (9 trees), "Common Broom" → *Cytisus scoparius* (8 trees), "Broad Leaf Paperbark" → *Melaleuca quinquenervia* (8 trees), "Bloodwood" → *Corymbia* (8 trees), "Port Wine Magnolia" → *Magnolia figo* (8 trees), "Upright Oak Tree" → *Quercus* (8 trees), "Green Vase Zelkova" → *Zelkova serrata* (7 trees), "Citris sp." → *Citrus* (7 trees), "Crepe Myrtle Cultivar" → *Lagerstroemia* (6 trees), "Forest Redgum" → *Eucalyptus tereticornis* (6 trees), "Kanuka" → *Kunzea ericoides* (6 trees), "Large Fruited Yellow GumLarge Fruited Ye" → *Eucalyptus leucoxylon* (6 trees), "Narrow Leaf Ash" → *Fraxinus angustifolia* (6 trees), "Sengal Date Palm" → *Phoenix reclinata* (6 trees), "Variegated Queensland Box" → *Lophostemon confertus* (6 trees), "Variegated Box Elder" → *Acer negundo* (6 trees), "Aristrocrat Pear" → *Pyrus calleryana* (6 trees), "Coastal Manna Gum" → *Eucalyptus viminalis* (5 trees), "Swamp She-Oak" → *Casuarina glauca* (5 trees), "Kings Park Special Bottlebrush" → *Callistemon* (5 trees), "Juniper sp." → *Juniperus* (5 trees), "Silver or Buxton Gum" → *Eucalyptus crenulata* (5 trees), "Variegated Chinese Elm" → *Ulmus parvifolia* (5 trees), "Silver-leafed Stringybark" → *Eucalyptus* (5 trees), "Virgillia Capensis" → *Virgilia oroboides* (5 trees), "Golden Banksia" → *Banksia* (4 trees), "Red-leaved Photinia" → *Photinia* (4 trees), "Red Flower Paperbark" → *Melaleuca* (4 trees), "Willow Leaf Pear" → *Pyrus salicifolia* (3 trees), "Double Rose Cherryplum" → *Prunus × blireana* (3 trees), "Aristocrat Callery Pear" → *Pyrus calleryana* (3 trees), "Wallangara Gum" → *Eucalyptus scoparia* (3 trees), "Gungaroo" → *Eucalyptus caesia* (3 trees), "Fastigiate Purple-leafed Plum" → *Prunus cerasifera* (3 trees), "Fastigiates English Oak" → *Quercus robur* (3 trees), "Red Leaf Photinia, Photinia robusta" → *Photinia* (3 trees), "White Flowering Crepe Myrtle" → *Lagerstroemia* (3 trees), "Carob ceratonia" → *Ceratonia siliqua* (3 trees), "Abies. sp" → *Abies* (2 trees), "Bay" → *Laurus nobilis* (2 trees), "Purple-leaved Ti Kouka" → *Cordyline australis* (2 trees), "Large-leaved Photinia" → *Photinia* (2 trees), "Pashia Pear" → *Pyrus pashia* (2 trees), "Netbush" → *Calothamnus* (2 trees), "Small Leafed Fig" → *Ficus* (2 trees), "Chinese Liquidambar" → *Liquidambar formosana* (2 trees), "Weeping Wattle" → *Acacia* (2 trees), "Varigated pittosporum" → *Pittosporum* (2 trees), "Golden Monterey Cypress" → *Hesperocyparis macrocarpa* (2 trees), "Native Pittosporum" → *Pittosporum* (2 trees), "False Cypress" → *Chamaecyparis* (2 trees), "White Bottlebrush" → *Callistemon* (2 trees), "Red Bloodwood" → *Corymbia gummifera* (2 trees), "Sioux Crepe Myrtle" → *Lagerstroemia* (2 trees), "Coral Gum, Coolgardie Gum" → *Eucalyptus torquata* (2 trees), "Foxglove tree" → *Paulownia tomentosa* (2 trees), "Silver Leaved Stringybark" → *Eucalyptus* (2 trees), "Symcareia glomulifera" → *Syncarpia glomulifera* (2 trees), "Narrow Leaved PeppermintNarrow Leaved Pe" → *Eucalyptus radiata* (1 tree), "Walnut sp." → *Juglans* (1 tree), "American Elm" → *Ulmus americana* (1 tree), "Purple Beech" → *Fagus sylvatica* (1 tree), "MediterraneanCypress,Cupress.empervirens" → *Cupressus sempervirens* (1 tree), "Radiata Pine, Monterey Pine" → *Pinus radiata* (1 tree), "Scotch Elm" → *Ulmus glabra* (1 tree), "Queen Palm, Cocos Palm" → *Syagrus romanzoffiana* (1 tree), "Nashi" → *Pyrus pyrifolia* (1 tree), "Wallangara White GumWallangara White Gum" → *Eucalyptus scoparia* (1 tree).

How each kept tree got its name (trees, and the council spellings behind them):

| How | Trees | Spellings |
|---|--:|--:|
| atlas exactMatch | 529,259 (75.4%) | 1,401 |
| councils pair it so | 63,960 (9.1%) | 292 |
| not a plant name | 48,085 (6.9%) | 18 |
| gbif exact: in GBIF's backbone, not the Atlas | 16,069 (2.3%) | 216 |
| councils pair it with the genus | 8,509 (1.2%) | 23 |
| atlas vernacularMatch | 6,563 (0.9%) | 59 |
| by hand, to a genus | 5,601 (0.8%) | 40 |
| councils pair it so: in GBIF's backbone, not the Atlas | 4,786 (0.7%) | 24 |
| atlas: genus only (no such species) | 4,485 (0.6%) | 113 |
| atlas fuzzyMatch | 3,572 (0.5%) | 58 |
| by hand, to a species | 2,394 (0.3%) | 80 |
| atlas: genus only (its accepted genus) | 2,294 (0.3%) | 9 |
| atlas exactMatch (spelt as GBIF spells it) | 2,053 (0.3%) | 51 |
| unmatched | 1,512 (0.2%) | 56 |
| atlas exactMatch (genus mended) | 721 (0.1%) | 23 |
| by hand, to a species: in GBIF's backbone, not the Atlas | 713 (0.1%) | 14 |
| atlas canonicalMatch | 594 (0.1%) | 12 |
| gbif exact: a synonym in GBIF's backbone of a species which the Atlas holds | 298 (0.0%) | 11 |
| gbif fuzzy: in GBIF's backbone, not the Atlas | 233 (0.0%) | 16 |
| atlas: genus only (no such species) (genus mended) | 82 (0.0%) | 3 |
| atlas exactMatch (the botanical part) | 78 (0.0%) | 30 |
| atlas fuzzyMatch (genus mended) | 6 (0.0%) | 2 |
| atlas canonicalMatch (spelt as GBIF spells it) | 5 (0.0%) | 3 |
| atlas canonicalMatch under the accepted genus | 4 (0.0%) | 3 |
| atlas: genus only (no such species) (the botanical part) | 2 (0.0%) | 1 |
| atlas: genus only (the epithet matched Callistemon rugulosus too loosely) | 2 (0.0%) | 1 |

The commonest spellings left without a name (1,512 trees, 56 spellings):

"Pink Yellow Wood" 643; "Palm" 474; "Cedar" 94; "Japanese Elm" 81; "She Oak" 46; "Autumn Blaze" 32; "She Oak species" 21; "Cimmaron" 15; "Sunburst" 15; "Locust" 15; "Wong Ian" 6; "Native Pine" 5; "Grey She - oak" 5; "Speckled Elm" 4; "Hebe" 4; "Rose" 3; "Woolly Bush, Adenanthos sericeus" 3; "Palm species" 3; "Snowy Mountain Wattle" 2; "Sapindaceae" 2; "Bamboo" 2; "Mandarin Orange, reticulata" 2; "SilverLeavedMount.Gum,Eucal.pulverulenta" 2; "Autumn Blaze Lipstick Maple" 1; "Torulosa Cypress" 1; "Fagaceae" 1; "Flowering Cherry Plum" 1; "Chilean Myrtle" 1; "Grey Ironbark" 1; "Northern Cypress Pine" 1; "Autumn Glory" 1; "Western Tea Myrtle" 1; "Grampians Stringy Bark" 1; "Brown Stringybark" 1; "Baby Orange Flowering Gum" 1; "Chilian Willow" 1; "Rough Shelled Bush Nut" 1; "Golden English Elm" 1; "Cimmaron Ash Cultivar" 1; "Caucasian Wingnut" 1.

### Names by council

| Council | Kept | Accepted species (or hybrid) | Genus only | No name |
|---|--:|--:|--:|--:|
| City of Melbourne | 81,974 | 80,392 (98.1%) | 1,577 (1.9%) | 5 (0.0%) |
| Casey | 153,635 | 114,766 (74.7%) | 32,883 (21.4%) | 5,986 (3.9%) |
| Brimbank | 157,161 | 114,409 (72.8%) | 6,705 (4.3%) | 36,047 (22.9%) |
| Hobsons Bay | 78,213 | 67,005 (85.7%) | 4,387 (5.6%) | 6,821 (8.7%) |
| Manningham | 60,783 | 56,523 (93.0%) | 3,915 (6.4%) | 345 (0.6%) |
| Port Phillip | 46,426 | 44,760 (96.4%) | 1,567 (3.4%) | 99 (0.2%) |
| Glen Eira | 59,245 | 54,399 (91.8%) | 4,816 (8.1%) | 30 (0.1%) |
| Yarra | 20,760 | 19,673 (94.8%) | 1,087 (5.2%) | 0 (0.0%) |
| Wyndham | 39,050 | 38,510 (98.6%) | 540 (1.4%) | 0 (0.0%) |
| Greater Geelong | 4,633 | 4,062 (87.7%) | 307 (6.6%) | 264 (5.7%) |
| **All** | **701,880** | **594,499 (84.7%)** | **57,784 (8.2%)** | **49,597 (7.1%)** |

### The fifty commonest taxa

| # | Accepted name | Common name | Trees | Councils |
|--:|---|---|--:|--:|
| 1 | *Pyrus calleryana* | Callery Pear | 27,069 | 10 |
| 2 | *Eucalyptus leucoxylon* | Yellow Gum | 26,293 | 10 |
| 3 | *Lophostemon confertus* | Brush Box | 24,316 | 10 |
| 4 | *Corymbia maculata* | Spotted Gum | 20,869 | 10 |
| 5 | *Eucalyptus camaldulensis* | Red Gum | 18,578 | 10 |
| 6 | *Tristaniopsis laurina* | Kanooka | 18,367 | 10 |
| 7 | *Platanus × hispanica* | London Plane | 17,548 | 10 |
| 8 | *Ulmus parvifolia* | Chinese Elm | 17,541 | 10 |
| 9 | *Melia azedarach* | White Cedar | 15,534 | 10 |
| 10 | *Eucalyptus* | Gum Trees | 15,464 | 10 |
| 11 | *Melaleuca linariifolia* | Snow-in Summer | 12,764 | 10 |
| 12 | *Eucalyptus melliodora* | Yellow Box | 11,859 | 10 |
| 13 | *Callistemon viminalis* | Weeping Bottlebrush | 11,247 | 10 |
| 14 | *Allocasuarina verticillata* | Drooping Sheoak | 10,646 | 10 |
| 15 | *Angophora costata* | Sydney Red Gum | 10,262 | 10 |
| 16 | *Callistemon* | Bottlebrushes | 10,051 | 10 |
| 17 | *Eucalyptus sideroxylon* | Mugga Ironbark | 9,515 | 10 |
| 18 | *Eucalyptus cladocalyx* | Sugar Gum | 9,452 | 10 |
| 19 | *Melaleuca styphelioides* | Prickly-leaved Tea Tree | 8,926 | 10 |
| 20 | *Corymbia ficifolia* | Red-flowering Gum | 8,795 | 10 |
| 21 | *Lagerstroemia indica* | Crepe Myrtle | 8,741 | 10 |
| 22 | *Melaleuca armillaris* | Giant Honey Myrtle | 8,566 | 10 |
| 23 | *Corymbia citriodora* | Lemon-scented Gum | 7,943 | 10 |
| 24 | *Eucalyptus mannifera* | Brittle Gum | 7,609 | 10 |
| 25 | *Prunus cerasifera* | Cherry-plum | 7,596 | 10 |
| 26 | *Acacia implexa* | Hickory Wattle | 7,426 | 10 |
| 27 | *Callistemon salignus* | Willow Bottlebrush | 7,253 | 10 |
| 28 | *Eucalyptus scoparia* | Wallangarra White Gum | 7,133 | 10 |
| 29 | *Agonis flexuosa* | Willow Myrtle | 6,885 | 10 |
| 30 | *Acer* | Maple | 6,799 | 9 |
| 31 | *Fraxinus angustifolia* | Desert Ash | 6,737 | 10 |
| 32 | *Quercus palustris* | Pin Oak | 6,536 | 10 |
| 33 | *Olea europaea* | Common Olive | 6,215 | 10 |
| 34 | *Pyrus ussuriensis* | Manchurian Pear | 5,658 | 9 |
| 35 | *Eucalyptus polyanthemos* | Red Box | 5,594 | 9 |
| 36 | *Casuarina cunninghamiana* | River She-oak | 5,545 | 9 |
| 37 | *Gleditsia triacanthos* | Honey Locust | 5,475 | 10 |
| 38 | *Acacia melanoxylon* | Blackwood | 5,239 | 10 |
| 39 | *Ulmus procera* | English Elm | 5,043 | 9 |
| 40 | *Fraxinus* | Ash | 4,798 | 9 |
| 41 | *Quercus robur* | English Oak | 4,201 | 10 |
| 42 | *Callistemon citrinus* | Crimson Bottlebrush | 4,168 | 10 |
| 43 | *Platanus orientalis* | Cyprus Plane | 4,124 | 10 |
| 44 | *Robinia pseudoacacia* | Black Locust | 3,730 | 10 |
| 45 | *Lagunaria patersonia* | Norfolk Island Hibiscus | 3,661 | 10 |
| 46 | *Pittosporum undulatum* | Sweet Pittosporum | 3,583 | 10 |
| 47 | *Banksia integrifolia* | Coast Banksia | 3,490 | 10 |
| 48 | *Zelkova serrata* | Japanese Zelkova | 3,402 | 10 |
| 49 | *Acacia mearnsii* | Black Wattle | 3,368 | 10 |
| 50 | *Cupressus* | Cypress | 2,910 | 9 |

1,006 taxa in all; the full list is `docs/natural-world/melbourne-tree-taxa.csv`.

## How heights were got

In this order, the first that gives a height wins:

1. **The council's measurement**, where it gives a number (City of Melbourne: none; Hobsons Bay: none).
2. **The middle of the council's class** where it gives a range ("06-10" → 8 m; open top classes: Brimbank's ">20" 22.5 m,
   Manningham's "15+m" 17.5 m, Wyndham's "20 m +" 22.5 m, Geelong's "> 20 metres" 22.5 m).
3. **Vicmap's measured point**: the nearest Vicmap Tree Urban point within 3 m with a height between 1 and 50 m, from the
   2017–18 LiDAR; refused where the council says the tree was planted after the LiDAR flew. Vicmap was fetched only in the
   cells around the trees that steps 1 and 2 left without a height. Where the council gives no crown, Vicmap's (twice its
   radius) comes too.
4. **The USFS Urban Tree Database's equation** from trunk diameter to height, for the species by its accepted name or the
   council's own binomial, from the nearest of six US climate regions that has one (Northern California Coast, Southern
   California Coast, Pacific Northwest, Sacramento Valley, Inland Valleys, Inland Empire), kept inside the range the
   database says the equation holds for.
5. **The median of the genus** among the trees the councils measured, where at least five were measured.
6. **The median of all** the trees the councils measured, for the rest.

Heights or crowns over 50 m, and trunks over 300 cm, are not believed and fall to the next step.

### Heights by council and method

| Council | measured | class | vicmap | usfs | genus median | median of all |
|---|--:|--:|--:|--:|--:|--:|
| City of Melbourne | 0 | 0 | 21,783 | 5,022 | 53,970 | 1,199 |
| Casey | 142,768 | 0 | 6,341 | 33 | 3,763 | 730 |
| Brimbank | 0 | 128,273 | 13,184 | 1,817 | 10,334 | 3,553 |
| Hobsons Bay | 0 | 0 | 33,039 | 5,541 | 34,019 | 5,614 |
| Manningham | 0 | 60,783 | 0 | 0 | 0 | 0 |
| Port Phillip | 44,378 | 0 | 169 | 2 | 1,877 | 0 |
| Glen Eira | 59,070 | 0 | 29 | 3 | 141 | 2 |
| Yarra | 20,760 | 0 | 0 | 0 | 0 | 0 |
| Wyndham | 32,056 | 6,145 | 82 | 0 | 764 | 3 |
| Greater Geelong | 4,565 | 5 | 0 | 0 | 53 | 10 |
| **All** | **303,597** (43.3%) | **195,206** (27.8%) | **74,627** (10.6%) | **12,418** (1.8%) | **104,921** (14.9%) | **11,111** (1.6%) |

Of the 203,077 trees that reached step 3, 76,945 had a believable Vicmap point within 3 m (19,484 within 1 m, 32,917 between 1 and 2 m, 24,543 between 2 and 3 m), 70,899 only between 3 and 8 m, and 55,233 none within 8 m. 2,318 of the near ones were refused: planted after the LiDAR. The build reads 1,959 Vicmap cells around them.

The check: of 167,508 trees a council measured inside those cells, 75,508 have a Vicmap point within 3 m (Casey 55,630, Glen Eira 9,240, Wyndham 7,409, Port Phillip 2,499, Yarra 730). Vicmap less the council: median +2.4 m, median absolute difference 2.6 m, within 2 m on 40%.

Heights over 50 m not believed: Casey 55, Port Phillip 1, Glen Eira 14.

The USFS equations gave heights for 12,418 trees of 49 species, most of them *Platanus x acerifolia* 1,827, *Eucalyptus sideroxylon* 1,402, *Pyrus calleryana* 1,288, *Lagerstroemia indica* 844, *Prunus cerasifera* 822, *Acacia melanoxylon* 786, *Callistemon citrinus* 520, *Fraxinus angustifolia* 449.

Genus medians came from 148 genera with at least five measured trees; the median of all the measured trees is 4.0 m.

## The files

Each licence was read again where the file was fetched, on 5 December 2026, and is quoted as the publisher writes it. Sizes
are of the file as fetched; the Opendatasoft exports ask only for the columns the reader uses.

| Council | File in `.geo/melbourne/misc/` | Licence, as written | Date the publisher gives | Bytes |
|---|---|---|---|--:|
| City of Melbourne | `trees-com.csv` | "CC BY" in the dataset's metadata, licence URL CC BY 4.0's legal code | modified and processed 22 September 2025 | 8,293,112 |
| Casey | `trees-casey.csv` | "CC BY 3" in the dataset's metadata; the portal's terms page: "The Terms and Conditions of this domain have not been defined yet." | modified 16 July 2026 | 31,821,592 |
| Brimbank, street trees | `trees-brimbank-street-2019.zip` | "Creative Commons Attribution 2.5 Australia" | zip 12 March 2019 (its DBF 29 January 2019) | 8,340,037 |
| Brimbank, open space | `trees-brimbank-open-space-2019.zip` | "Creative Commons Attribution 2.5 Australia" | zip 12 March 2019 (its DBF 29 January 2019) | 3,211,203 |
| Hobsons Bay | `trees-hobsons-bay-2019.csv` | "Creative Commons Attribution 2.5 Australia" | 1 March 2019 | 7,212,083 |
| Manningham | `trees-manningham.csv` | "Creative Commons Attribution 3.0 Australia" | 10 November 2019 (surveys 2008 to 2018) | 8,191,674 |
| Port Phillip | `trees-port-phillip-2022.csv` | "Creative Commons Attribution 2.5 Australia" | 28 July 2022 | 5,005,408 |
| Glen Eira | `trees-glen-eira-2021.json` | "Creative Commons Attribution 2.5 Australia" | 12 October 2023; surveyed 27 August 2020 to 28 August 2021 | 22,371,189 |
| Yarra | `trees-yarra-2019.csv` | "Creative Commons Attribution 4.0 International" | 1 August 2019 (most rows updated 2016) | 3,363,240 |
| Wyndham | `trees-wyndham-2018.csv` | "Creative Commons Attribution 2.5 Australia" | 8 September 2018 ("Tree Inspection Data - 2018") | 23,214,808 |
| Greater Geelong | `trees-geelong.csv` | "CC BY 3" in the dataset's metadata; terms page as Casey's | metadata modified 7 March 2019, data processed 29 November 2026 | 29,307,250 |
| (heights) USFS Urban Tree Database | `usfs-utd-RDS-2016-0005.zip` | "can be used without additional permissions or fees" | RDS-2016-0005, errata of January 2020 | 1,131,781 |
| (heights) Vicmap Tree Urban | `vicmap-trees/*.json`, 1,968 cells (the build reads 1,959) | "Vicmap data on this website is provided under a Creative Commons Attribution 4.0 international licence", images, branding and third parties' content excepted | LiDAR 2017–18, imagery 2019, made December 2021 | 42,334,196 |

`asof` in `TREE_SOURCES` is the year of the survey or the file as the council states it: City of Melbourne 2025, Casey
2026, Brimbank 2019, Hobsons Bay 2019, Manningham 2008–2018, Port Phillip 2022, Glen Eira 2020–21, Yarra 2019, Wyndham
2018, Greater Geelong 2026 (when its portal last processed the data; its metadata were last changed in 2019). Planting years are not carried (most are placeholders: the City of
Melbourne's 1900 on 26,521 trees, Port Phillip's 1/01/1970); they are read only to refuse a Vicmap height for a tree
planted after the LiDAR flew.

All of them allow commercial reuse and derivatives, as decision 4 asks. Casey's and Geelong's rest on one field in their
portals' metadata; the portals' own terms pages are blank. That is how the councils state it, and it is recorded so.

The registry: `registry/melbourne/trees.json` holds the nine councils' records and the USFS database's, moved from
`docs/natural-world/plants.records.json` (and taken out of it, so workstream A need not move them) and corrected to what
the files showed; `com-trees` and `vicmap-tree-urban` in `registry/melbourne/city.json` are extended the same way, and
`com-trees` joins the others' category, `trees`. All stay `verified`: none is in a baked city yet. `DATA_LICENSES.md` and
the credits are untouched; the councils' credits belong with the join.

## What was not verified

- **Positions against the ground.** No council's trees were checked against its boundary or against imagery. Hobsons Bay's
  MGA eastings and northings were checked against PROJ to a millionth of a degree, and Casey's latitude and longitude lie
  about 0.8 m from its own MGA2020 coordinates. Hobsons Bay's datum is not stated; it is read as
  GDA94, which puts its trees 1.5 to 1.8 m from where GDA2020 would. Brimbank's DBFs say GDA94 (EPSG:4283); the others give
  latitude and longitude without a datum. A metre or two either way is within the 2 m the de-duplication allows.
- **Repeats across files.** 736 pairs of trees within 2 m of each other, of one genus (or unnamed), came from two
  files: 653 between Brimbank's own street and open-space files, the rest between two councils' files. A tree two councils
  list more than 2 m apart, or under two genera, stays twice.
- **Casey's and Wyndham's repeats.** Casey's file holds 835 points where one tree was entered again every day from 31 May to
  23 June 2022, about fifty records each, every attribute the same; one is kept. Wyndham's file is a log of inspections
  with no tree number: a tree is a position and a name, and its latest inspection decides whether it stands. Two trees of
  one name within 0.2 m in one file are taken for one.
- **Names given by hand or by a crosswalk** (see Names) were not checked tree by tree. A Casey "Gum" may be a *Corymbia* or
  an *Angophora*. The mended genera were read through after a first run had mended two common names ("Saucer Magnolia" to
  *Acer*, "Flinders Range Wattle" to *Flindersia*); a mend now keeps the first letter and leaves names in title case to the
  common-name steps. The other rows of `names.csv` were not read one by one.
- **Heights.** Council measurements were taken as given, except 70 over 50 m (units slipped: 5,250 m, 2,000 m). Casey's
  trunk diameters mix units (heaps at 250, 300, 400, 500 cm that look like millimetres); trunks over 300 cm are ignored, and
  Casey's trunks matter only for its trees with no height and no Vicmap point. The USFS equations were made in American
  cities. Vicmap's heights, lent to trees with none, run high for small trees. Where a council measured a tree and Vicmap
  has a point within 3 m, Vicmap is taller at the median by 3.0 m for trees the council puts under 4 m (within 2 m on 30%),
  2.2 m for 4–8 m, 0.7 m for 8–12 m, 0.3 m for 12–20 m, and shorter by 3.2 m over 20 m. The councils measured later than
  the LiDAR flew, so growth would push the other way: a small tree's nearest Vicmap point is likely a bigger neighbour's
  crown, or Vicmap missed the tree. Nothing corrects for it. Most of the trees that take Vicmap's height are Hobsons Bay's and
  the City of Melbourne's, then Brimbank's and Casey's (see the table above). The comparison is of Vicmap with the councils, not of either with the trees.
- **Whether a tree still stands.** Brimbank's, Hobsons Bay's, Yarra's and Wyndham's files are six to eight years old;
  trees removed since are still in them, and trees planted since are not.
- **Common names** are the Atlas's where it has one, else the one the councils give the accepted name most often; neither
  was read for regional usage.
- **The Atlas's names** were taken as current; where it calls a council's name a synonym, its accepted name is used.

## Vicmap Tree Urban across Melbourne: an assessment

Asked: could Vicmap's tree points replace the stylised scatter across Melbourne? Not built; this is what was found.

**What it is.** Vicmap Vegetation – Tree Urban places 11,344,005 trees across Victoria's urban areas, 6,837,111 of them
inside Melbourne's map (the WFS's count on 5 December 2026). Each point is a crown found by machine learning in aerial
imagery of 23 October to 5 November 2019, with its height from the LiDAR canopy model flown from 28 November 2017 to 27
October 2018, its canopy radius, and a flag for dense canopy. The layer was made in December 2021. It names no species. Its
description gives the model's accuracy as 78% (F1) and says it misses trees in dense, overlapping canopy.

**Licence.** CC BY 4.0, as Vicmap's data generally is (images, branding and third parties' content excepted): it fits
decision 4. The attribution wording Vicmap asks for was not read.

**What it measures.** Real positions and measured heights for every tree big enough to see from the air, in gardens as
well as streets: the ten councils' trees inside the map come to about a tenth of Vicmap's count there. In the 1,968 cells
fetched here (929,671 points), heights run from below the ground (LiDAR noise) to 181 m (an artefact); the middle half lie
between 4.0 and 8.7 m, the median 6.0 m, the 99th percentile 20.6 m, and 83% fall inside the 3.4 to 34 m the bake already allows canopy peaks
in Sydney. Canopy radii run 1.4 to 8.4 m (1st to 99th percentile). Where a council measured a tree and Vicmap has a point
within 3 m, the two agree to within 2 m on 40% of 75,508 trees; Vicmap is 2.4 m taller at the median, 2.6 m apart in absolute terms (the councils' measurements are years apart from the LiDAR, and some are estimates by eye).

**Size, and how it would be fetched.** In the map it is 6.84 million points. The GeoServer WFS
(`open-data-platform:tree_urban`) serves pages of 5,000 in about 0.2 s, about 240 bytes a point as GeoJSON with three
fields: some 1,370 requests and 1.6 GB over the wire. The ArcGIS FeatureServer, used here, pages 2,000: some 3,420
requests. Kept as compactly as the cache here keeps them (position, height, radius, year: about 45 bytes a point), the
map's points would take about 310 MB on disk. A DataShare order would deliver the layer as one file, but placing orders
is outside what a workstream may do. Either fetch is past the 300 MB at which the workstreams' brief says to
stop, so it is Viveka's to approve; it was not started.

**How the bake would treat them.** Melbourne has no LiDAR raster in the bake, so its trees today are OpenStreetMap's
mapped trees and a scatter drawn at random by land use (one tree per 600 m² of residential land, 500 m² of park, 50 m² of
wood, with heights drawn between set bounds), cut at 5,200 a 1-km tile. Each tree costs 8 bytes in `t/{x}_{y}.bin` (four
16-bit numbers: two coordinates, ground height, height in decimetres). Vicmap's points would cost the same: about 55 MB
across the map's 4,615 tiles before compression. Of 150 tiles drawn at random (seed 20261205), 43 hold no Vicmap point
(bay and farmland among them), the median holds 1,376, the 90th percentile 4,130 and the most 5,637; three (2%) pass the
5,200 cap, and would be thinned at random, as the scatter is. The scatter's residential density, about 1,670 a km², is of
the same order as Vicmap's median, so the city would look about as full, with the trees in their true places.

**What it would take.** The same masks the scatter uses (buildings, roads, rail, water, runways), since a crown that
overhangs a road or a roof has its centre there; the height window; council trees replacing the Vicmap point within 3 m, so a named tree is drawn once
with its name and the better of the two heights; and the scatter kept where Vicmap has nothing (outside its urban
areas). The points are six to nine years old: trees felled since stay, trees planted since are missing, and the councils'
newer lists (Casey's of 2026, Melbourne's of 2025) would correct them only where they reach.

**Verdict.** It would serve: real places and heights for every visible tree, under a licence the wiki can carry, at the
same bytes a tile as the scatter. What stands in the way is the one large download, which waits on Viveka.

