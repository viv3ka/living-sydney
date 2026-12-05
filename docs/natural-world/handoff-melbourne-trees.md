# Melbourne's council trees: hand-over

Workstream G of `docs/NATURAL_WORLD_PLAN.md`, written 5 December 2026. Part one read ten councils' open tree inventories
into one cleaned table the bake can take, to the plan's tree contract. Part two joined it to T's bake hook, fitted heights
from trunk diameters, said how each height is known, credited every source, and baked and looked at a box of central
Melbourne; what a full bake needs is under "Part two" below. A first full bake was then made and compared with the pinned
city, and a final one, after T's change to the hook, packed and pinned as `8277e68cd9`. A second bake then doubted
Vicmap's heights where a tree's trunk contradicts them and named the genera that had no common name; it is packed and
pinned as `a2ecdff0b5` (the last section). Nothing is deployed.

## What the bake gets

`tools/bake/cities/melbourne.py` names `TREE_SOURCES` and `TREES`; both live in `tools/bake/cities/melbourne_trees.py`, and
the ten files join `MISC`, so `inputs.py misc` fetches them into `.geo/melbourne/misc/` with the city's other files.
`bake.py` calls them through T's hook, `tools/bake/tree_hook.py` (`import tree_hook`).

- `TREE_SOURCES`: ten dicts `{id, name, asof, licence}` in a fixed order; `id` is the record's id in
  `registry/melbourne/trees.json` (the City of Melbourne's stays `com-trees` in `city.json`).
- `TREES(geo, bounds)`, the hook's signature, `bounds` as (south, west, north, east), returns a dict of nine arrays of one
  length: `lon`, `lat` (f8, WGS84), `h` (f4, metres, never empty), `crown` (f4, metres across, NaN where nobody says),
  `name` (accepted botanical name with `×` for hybrids, or `''`), `common`, `basis` (u1, always 2: observed), `src` (u1),
  and `hsrc` (u1): how the height is known, 0 the council's own (a number, or the middle of its class), 1 another survey's
  measurement of that tree (Vicmap's point within 3 m), 2 estimated (the fit, an equation or a median). Heights are got
  over the whole map first and the trees cut to `bounds` after, so a box bakes its trees as the whole city would.
- **`src` counts from 0** into `TREE_SOURCES`. The contract's `trees.json` puts `null` at index 0 of its sources list, and
  the bake adds 1 when it writes it (T's hook).
- `crown` is a diameter. Where a council gives two widths (Casey: east–west and north–south) it is their mean; where only
  Vicmap gives one, twice Vicmap's canopy radius.
- Names come through `tools/bake/trees/names.csv` (council spelling → accepted name, common name, rank, how matched,
  councils). The trait table's key for a name is `trait_key()` in `tools/bake/cities/tree_inventory.py`: lower-case ASCII,
  hyphenated, `×` as `x` (`platanus-x-hispanica`).
- From the cache, `TREES()` takes about 17 seconds. On a machine without the Vicmap cells cached it first fetches them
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

*Since version `aced79d971`, a species' common name is the one its councils give it most often, where that name covers
at least half of the trees they name, and the Atlas's only otherwise, save for a few mended by hand; 165 species change name (River Red Gum, Moreton Bay
Fig, Hill's Weeping Fig, Manna Gum). The rule, how it is read and every change are in `handoff-common-names.md`; the names
below, and in the tables of this hand-over, are those of the earlier versions.*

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

In this order, the first that gives a height wins. `hsrc` says which kind it was.

1. **The council's measurement**, where it gives a number (City of Melbourne: none; Hobsons Bay: none). `hsrc` 0.
2. **The middle of the council's class** where it gives a range ("06-10" → 8 m; open top classes: Brimbank's ">20" 22.5 m,
   Manningham's "15+m" 17.5 m, Wyndham's "20 m +" 22.5 m, Geelong's "> 20 metres" 22.5 m). `hsrc` 0.
3. **Vicmap's measured point**: the nearest Vicmap Tree Urban point within 3 m with a height between 1 and 50 m, from the
   2017–18 LiDAR; refused where the council says the tree was planted after the LiDAR flew, and doubted where the tree's
   own trunk contradicts it (`plausible()`): with a trunk and a fit for its genus, Vicmap's height is taken only between
   half and 1.25 times the fit's height for that trunk; with no trunk to go by, only up to the tallest 1% of the genus's
   trees in the fit. A doubted point lends nothing, and the tree goes on to the next step. Vicmap was fetched only in the
   cells around the trees that steps 1 and 2 left without a height. Where the council gives no crown, Vicmap's (twice its
   radius) comes with a height it lends, never without one. `hsrc` 1.
4. **A fit of height on trunk diameter, genus by genus** (`fit_heights()` in `tree_inventory.py`), made from the trees
   Port Phillip, Glen Eira, Yarra and Wyndham measured for both: log height = a + b log diameter by least squares, fitted
   again twice without the trees more than 2.5 robust deviations off the line, for each genus with at least 50 trees left
   and a slope between 0 and 1.5; a prediction is held inside the 1st to 99th percentiles of the diameters and heights it
   was made from. Casey's diameters are left out, from the fit and from this step and the next: its trees of 5 cm and of
   250 cm both stand 2 to 4 m at the median, and its heaps at 100, 150, 200, 250 and 300 look like millimetres. `hsrc` 2.
5. **The USFS Urban Tree Database's equation** from trunk diameter to height, for a genus with no fit, by the species'
   accepted name or the council's own binomial, from the nearest of six US climate regions that has one (Northern
   California Coast, Southern California Coast, Pacific Northwest, Sacramento Valley, Inland Valleys, Inland Empire), kept
   inside the range the database says the equation holds for. `hsrc` 2.
6. **The median of the genus** among the trees the councils measured, where at least five were measured. `hsrc` 2.
7. **A fit of all the trees together**, for a tree whose genus has neither a fit nor a median (or that has no name) and
   that gives a trunk. `hsrc` 2.
8. **The median of all** the trees the councils measured, for the rest. `hsrc` 2.

Heights or crowns over 50 m, and trunks over 300 cm, are not believed and fall to the next step.

The fit comes before the USFS's equations because, on trees kept back from it, it is much the nearer (median error 0.9 m and 80% within 2 m, against the USFS's 2.0 m and 50% on the trees both serve; figures below).

### Heights by council and method

| Council | measured | class | vicmap | fit | usfs | genus median | fit of all | median of all |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| City of Melbourne | 0 | 0 | 13,864 | 28,516 | 61 | 38,334 | 222 | 977 |
| Casey | 142,768 | 0 | 6,322 | 0 | 0 | 3,815 | 0 | 730 |
| Brimbank | 0 | 128,273 | 5,644 | 19,290 | 1 | 400 | 204 | 3,349 |
| Hobsons Bay | 0 | 0 | 21,029 | 47,615 | 8 | 3,947 | 224 | 5,390 |
| Manningham | 0 | 60,783 | 0 | 0 | 0 | 0 | 0 | 0 |
| Port Phillip | 44,378 | 0 | 157 | 17 | 0 | 1,874 | 0 | 0 |
| Glen Eira | 59,070 | 0 | 27 | 16 | 0 | 130 | 0 | 2 |
| Yarra | 20,760 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Wyndham | 32,056 | 6,145 | 78 | 0 | 0 | 768 | 0 | 3 |
| Greater Geelong | 4,565 | 5 | 0 | 52 | 0 | 1 | 0 | 10 |
| **All** | **303,597** (43.3%) | **195,206** (27.8%) | **47,121** (6.7%) | **95,506** (13.6%) | **70** (0.0%) | **49,269** (7.0%) | **650** (0.1%) | **10,461** (1.5%) |

Of the 203,077 trees that reached step 3, 76,945 had a believable Vicmap point within 3 m (19,484 within 1 m, 32,917 between 1 and 2 m, 24,543 between 2 and 3 m), 70,899 only between 3 and 8 m, and 55,233 none within 8 m. 2,318 of the near ones were refused: planted after the LiDAR. 27,506 more were doubted, their trunks contradicting
Vicmap's height (Hobsons Bay 12,010, the City of Melbourne 7,919, Brimbank 7,540, the rest 37); 47,121 took it. The build
reads 1,959 Vicmap cells around them.

The check: of 167,508 trees a council measured inside those cells, 75,508 have a Vicmap point within 3 m (Casey 55,630, Glen Eira 9,240, Wyndham 7,409, Port Phillip 2,499, Yarra 730). Vicmap less the council: median +2.4 m, median absolute difference 2.6 m, within 2 m on 40%.

By `hsrc`: 498,803 (71.1%) the council's own, 47,121 (6.7%) Vicmap's measurement of the tree, 155,956 (22.2%) estimated.

The fit, checked on trees kept back from it: of the 153,452 trees it is made from, a fifth (30,690), drawn at random (seed 20261205), were predicted from a fit of the other four fifths (76 genera). On the 30,434 of them whose genus has a fit: the fit median error 0.87 m, within 2 m on 80%, -0.01 m at the median; their genus's median median error 2.00 m, within 2 m on 63%, +0.00 m at the median. Where the USFS has an equation for the same trees (8,009): the fit median error 0.85 m, within 2 m on 81%, -0.02 m at the median; the USFS median error 2.03 m, within 2 m on 50%, +1.99 m at the median. Where Vicmap has a point within 3 m of the same trees (4,024): the fit median error 0.98 m, within 2 m on 79%, -0.04 m at the median; Vicmap median error 1.24 m, within 2 m on 67%, +0.59 m at the median; Vicmap where `plausible()` lets it stand and
the fit elsewhere, the rule now used, median error 0.92 m, within 2 m on 81%, -0.21 m at the median. Taken as if none of
those trees gave a trunk, Vicmap up to the genus's tallest 1% and the genus's median above it: median error 1.18 m, within
2 m on 70% (the genus's median alone 2.00 m, 66%). The fit of all trees together, on all 30,690 kept back: median error 1.08 m, within 2 m on 72%, -0.10 m at the median; the median of all median error 3.00 m, within 2 m on 49%, +0.00 m at the median.

On the trees the fit serves, the City of Melbourne's: of its 14,836 trees with a Vicmap point and a trunk, Vicmap stood
+1.4 m from the fit at the median, within 2 m on 43%; of the 7,466 whose point `plausible()` lets stand, -0.05 m, within
2 m on 78%. The fit was made in four other councils' streets and parks; no council measured the City of Melbourne's trees, so how well it holds there is not known beyond this.

Heights over 50 m not believed: Casey 55, Port Phillip 1, Glen Eira 14.

Genera with a fit of their own: 76. The USFS equations gave heights for 70 trees of 2 species, most of them *Liriodendron tulipifera* 58, *Ceratonia siliqua* 12.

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
`com-trees` joins the others' category, `trees`. All stay `verified`: none is in a deployed city yet. The credits are under
"Part two".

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
  trunk diameters mix units (heaps at 100 to 500 cm that look like millimetres) and do not follow its heights, so none of
  them is used. The fit is checked against the councils' measurements, which are often classes or judged by eye, not
  against the trees. The USFS equations were made in American cities. Vicmap's heights, lent to trees with none, run high for small trees. Where a council measured a tree and Vicmap
  has a point within 3 m, Vicmap is taller at the median by 3.0 m for trees the council puts under 4 m (within 2 m on 30%),
  2.2 m for 4–8 m, 0.7 m for 8–12 m, 0.3 m for 12–20 m, and shorter by 3.2 m over 20 m. The councils measured later than
  the LiDAR flew, so growth would push the other way: a small tree's nearest Vicmap point is likely a bigger neighbour's
  crown, or Vicmap missed the tree. Since the second bake (`plausible()`), a Vicmap height the tree's own trunk contradicts
  is not lent, nor its crown; one within the band is still lent as measured. Where a tree gives no trunk, only a height
  above its genus's tallest 1% is doubted, so a small tree's neighbour's crown can still be lent to it there. Most of the
  trees that take Vicmap's height are Hobsons Bay's and the City of Melbourne's, then Casey's and Brimbank's (see the table
  above). Even where its height stands, Vicmap's crown is wider than the councils' measure of the same tree (1.3 m at the
  median, on the trees kept back from the fit); it is lent as Vicmap gives it. The comparison is of Vicmap with the councils, not of either with the trees.
- **Whether a tree still stands.** Brimbank's, Hobsons Bay's, Yarra's and Wyndham's files are six to eight years old;
  trees removed since are still in them, and trees planted since are not.
- **Common names** are the Atlas's where it has one, else the councils' (for a species the one they give it most often, or
  the council's spelling where that is a common name; for a genus the one two in three of the trees they name agree on);
  neither was read for regional usage. For 54 genera neither gives one, the name in `tools/bake/trees/genus-common.csv`
  was chosen by hand from GBIF's English names (Catalogue of Life, ITIS and GRIN only) or the name of the species that
  makes up three quarters of the genus's trees named here; the choice of which name an Australian would use is a judgement,
  written beside each.
- **The Atlas's names** were taken as current; where it calls a council's name a synonym, its accepted name is used.

## Vicmap Tree Urban across Melbourne: an assessment

Asked: could Vicmap's tree points replace the stylised scatter across Melbourne? Not built; this is what was found.

**What it is.** Vicmap Vegetation – Tree Urban places 11,344,005 trees across Victoria's urban areas, 6,837,111 of them
inside Melbourne's map (the WFS's count on 5 December 2026). Each point is a crown found by machine learning in aerial
imagery of 23 October to 5 November 2019, with its height from the LiDAR canopy model flown from 28 November 2017 to 27
October 2018, its canopy radius, and a flag for dense canopy. The layer was made in December 2021. It names no species. Its
description gives the model's accuracy as 78% (F1) and says it misses trees in dense, overlapping canopy.

**Licence.** CC BY 4.0, as Vicmap's data generally is (images, branding and third parties' content excepted): it fits
decision 4. The attribution wording Vicmap asks for was not read (it has been since: `handoff-vicmap-aerial.md`).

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

## Part two: joined to the bake

**The hook.** `TREES(geo, bounds)` takes T's signature, `bounds` as (south, west, north, east), and returns a plain dict:
T's hook asks `c in d` of its columns, which a named tuple answers about its values. T's module was `tools/bake/trees.py`
when this was written, and `import trees` found it rather than this folder, `tools/bake/trees/`, which has no
`__init__.py`; it is now `tools/bake/tree_hook.py`, imported as `tree_hook`, so the two names no longer meet. The bake
prints how many council trees fall in the map and how their heights were got.

**`hsrc`.** Across the map, 498,803 trees (71%) have the council's own height, 74,627 (11%) Vicmap's and 128,450 (18%) an
estimated one. The City of Melbourne gives no heights at all: 21,783 of its 81,974 trees have Vicmap's and the other
60,191 an estimate. T's hook ignores `hsrc` until T's change is merged.

**Heights from trunk diameter.** The steps and their counts are in "How heights were got" above. The genus median now
gives 48,675 trees (it gave 104,921), the median of all 10,461 (it gave 11,111); the fit gives 68,594, the fit of all 650.
The City of Melbourne gives a trunk on 37,201 of its 82,064 rows, not on every one, so 37,785 of its trees still take a
genus's median. Casey, the fifth council that measures both, is left out of the fit: its heights do not follow its trunks.

**Vicmap before the fit.** On the trees kept back, where Vicmap also has a point, the fit
comes nearer the council's measurement than Vicmap does (0.98 m against 1.24 m at the median; 79% against 67% within
2 m). Vicmap still comes first, since `hsrc` 1 ranks a measurement of the tree above an estimate, and the councils'
measurements are themselves often classes or judged by eye. On the 14,836 City of Melbourne trees that have both, Vicmap
stands 1.4 m above the fit at the median and within 2 m of it on 43%. The orchestrator decided on 5 December that Vicmap stays
first: a measurement of the tree itself, labelled as such, ranks above an estimate, and the 3 m limit stands.

**Credits.** `DATA_LICENSES.md` gains a section for Melbourne, which had none: the sources the city's form was baked from,
as its About panel credits them, then each council's dataset by title, link and licence, Vicmap Tree Urban ("© State of
Victoria, Department of Energy, Environment and Climate Action", CC BY 4.0, as its DataVic record asks), the USFS Urban
Tree Database, the Atlas of Living Australia's name matching (with the Australian Plant Census) and the GBIF Backbone
Taxonomy (GBIF Secretariat 2023, CC BY 4.0). None of the councils' records asks for wording of its own; each is credited
by name, licence and a link, and as changed (cleaned, named, heights estimated), as CC BY asks. Melbourne's About panel
(`credits` in `shared/cities/melbourne.json`) gains one sentence on the trees, each name linked to its dataset. That
sentence ships with the page's code: if the code is deployed before the rebake, the panel credits the trees before it
shows them.

**The dev box.** `BAKE_BOX=-37.86,144.88,-37.79,144.99`, as T and the city's own bake used, with T's box inputs cloned
and the tree files added. The bake took 32.7 s against 14.0 s without the hook (the reader works over the whole map, 17
s, whatever the box). 90 tree tiles hold 152,895 trees: 98,296 the councils' (97,480 named, 816 not) and 54,599 the
bake's own, after 26,487 of its 81,086 were dropped within 4 m of a council tree. The tree tiles come to 1,260,725 bytes
(535,166 without the hook: about 7.4 bytes for each council tree), the box city to 17.4 MB (16.6 MB); `trees.json` is
38,411 bytes (10,215 gzipped), 630 taxa, 375 of them with a row in S's trait table. The box's version is `e72b549341`.
Among the councils' trees, the 1st, 25th, 50th, 75th and 99th percentiles of height are 2, 4, 6, 9.1 and 19.1 m.

**What the browser showed.** The page ran under Vite on port 8814 and was driven by headless Chrome, since the app's
browser pane needs an approval nobody was there to give. Views of the centre, Fitzroy, Treasury and Carlton Gardens,
St Kilda Road, Carlton's streets and Flagstaff Gardens were taken at 5 December and at 15 July (`lb.clock.seasonAt`).

- **The seasons.** In December the elm avenues of Fitzroy Gardens and the avenues of Carlton Gardens and St Kilda Road are
  in leaf; in July they are bare, a haze of twigs, while the evergreens, palms and conifers keep their leaves. Nothing was
  in leaf in July that should not have been.
- **Clicks.** Each was made from nearly overhead and checked to select the tree aimed at, within a metre.
  - A named tree in Fitzroy Gardens: Canadian Poplar, *Populus × canadensis*, from the City of Melbourne's inventory as of
    2025, height about 30 m, crown 13 m, "Observed · City of Melbourne". A Simon Poplar in a Carlton street read the same
    way, at 10 m.
  - A tree a council lists without a species, in St Vincent Gardens: "Tree", "Listed in the City of Port Phillip's tree
    inventory, as of 2022, which does not give its species", 3 m, crown 1 m. One of Hobsons Bay's in Williamstown read
    the same way, at 4 m.
  - A tree the bake scattered, in Fitzroy Gardens and in a Carlton street: "Tree", "Drawn to stand for the trees here. It
    is not a surveyed tree, so neither its kind nor its size is known", "Representative".

**What looks wrong.**

- **Every council tree reads "Observed", "about N m", however its height is known.** The 30 m poplar's height is
  Vicmap's. In the box, 44,188 of the 98,296 council trees have an estimated height and 21,858 Vicmap's; none of the City
  of Melbourne's 57,969 has a height of the council's own. T's change for `hsrc`, merged since, tells them apart (see the full bake).
- **The scatter stays among surveyed trees.** The City of Melbourne lists every tree in its parks, yet around Fitzroy
  Gardens the bake keeps 516 trees of its own beside the council's 1,206 (median height 13.5 m), and around Carlton Gardens
  211 beside 368. In the box, 5,837 scattered trees stand within 15 m of a City of Melbourne tree (2,633 in parks, 2,383 in
  bush, 821 in streets), since the hook drops the scatter only within 4 m. The gardens look fuller than they are, and a
  click can land on an invented tree: in a first, oblique pass, a click aimed at a 2.5 m council tree in Fitzroy Gardens
  selected a 16.6 m scattered tree 7.6 m away. The remedy is the hook's: drop the bake's own trees where a council's
  survey is complete (a source could say so, or its trees' density could show it), or widen the 4 m in parks. T is
  changing it: about 15 m in parks and bush, 4 m kept in streets and gardens.
- **The cap will cut council trees in the full bake.** No tile of the box holds more than 4,279 council trees, but across
  the map four tiles around Royal Park and Parkville hold 9,350, 7,358, 6,808 and 5,943, against the cap of 5,200 a tile.
  The hook keeps a spread of the city's trees, so 8,659 surveyed trees would go. Raising the cap is T's call, and the
  page's.
- Not the trees: views among the towers (Collins Street, Carlton) are grey because the page draws the hour it is, here
  4:30 pm, when the towers' shadows cover them; buildings and ground are as grey as the trees.

## A full bake of Melbourne: what it needs, and how to show what changed

**Inputs.** The full `.geo/melbourne` (1.3 GB: `bounds`, `hag`, `misc`, `osm`, `overture`, `ras`, `tidal.pkl`) is in the
worktree `.claude/worktrees/sydney-data-sources-7d6840`, which baked the pinned city `e7f2015ecb` at 12:52 on 5 December
(its `web/public/melbourne/city/meta.json` gives that version; the pin's commit, `7c63962`, is an ancestor of this
branch, and the bake code has changed since only in the tree step and its hook). The worktrees `luna-park` and
`melbourne-bake` hold older copies. To bake here, clone, never change:

```bash
W=/Users/viveka/living-sydney/.claude/worktrees/sydney-data-sources-7d6840
for d in bounds hag osm overture ras tidal.pkl; do cp -c -R "$W/.geo/melbourne/$d" .geo/melbourne/; done
cp -c "$W"/.geo/melbourne/misc/* .geo/melbourne/misc/
mkdir -p data/melbourne .geo/dl && cp -c "$W/data/melbourne/transit-shapes.json" data/melbourne/ && cp -c "$W/.geo/dl/victoria-latest.osm.pbf" .geo/dl/
```

`cp -c` makes copy-on-write clones on this disk: no space is used until a file is written, and the source is not
touched. The tree files already here (`misc/` council files, the USFS zip, `vicmap-trees/`, `names/`) stay. Then the
bake's own steps, as `tools/bake.sh` runs them, with the shared Python (this worktree's `.geo` has no `venv`, and
`bake.sh` would build one):

```bash
PY=/Users/viveka/living-sydney/.geo/venv/bin/python G=.geo/melbourne OUT=web/public/melbourne/city.new
CITY=melbourne $PY tools/bake/bake.py $G $OUT && CITY=melbourne $PY tools/bake/shore.py $G $OUT && CITY=melbourne $PY tools/bake/shapes.py $G data/melbourne/transit-shapes.json $OUT && CITY=melbourne $PY tools/bake/codec.py $OUT
```

**Cost.** The city's bake hand-over gives 131 s for a full bake on cached inputs, a peak of 5.44 GB in one process, and
320 MB out in about 14,000 files. The trees add about 20 s (the reader's 17 s and the merge). The pinned city's tree tiles
are 28.9 MB; T measured the setting bits at about 9% of them, and the box gives about 7.4 bytes a council tree, so for
701,880 trees the tree tiles should grow by some 8 MB in all, to about 37 MB, and the city to about 327 MB.

**Showing that only the trees changed.** `tools/bake/compare_city.py` compares a baked city with the pinned tar:

```bash
/Users/viveka/living-sydney/.geo/venv/bin/python tools/bake/compare_city.py /Users/viveka/living-sydney/release/living-melbourne-city-e7f2015ecb.tar web/public/melbourne/city compare.json
```

It reads either side as a `pack-city.sh` tar or a folder and compares every file byte for byte. A tile whose bytes differ
is decoded and compared section by section: meshes as multisets of triangles, since about 150 of the far building tiles
(`l/`) come out in a different order on every bake; any other section exactly. A gzipped file whose bytes differ is
compared again unzipped. Of `meta.json` it names the keys that differ, and compares its lists of tiles as sets. In each
tree tile it checks that the street lights (`l`) are unchanged and that every tree the bake placed itself was already in
the old tile, and it counts the trees old and new, the city's and the bake's own, and those dropped. What the full bake
should show against the pin:

- `g/`, `f/`, `b/`, `m/`, `height.bin.gz`, `places.json`, `shapes.json`: the same bytes; `l/`: the same bytes or the
  same triangles in another order;
- `shore.bin.gz`: the same content. `shore.py` gzipped with the time it ran, so its bytes, and with them the city's
  version, changed on every bake; it now writes no time (`mtime=0`, as `codec.py` does), from the full bake on;
- `meta.json`: only `v`, `trees` and the list of tree tiles differ (and `built`, if baked on another day);
  `trees.json`: new;
- `t/`: every tile changed (each now has `q`), its street lights the same, no placed tree that was not there before.

On the two box bakes, without and with the hook, it showed exactly that: 91 building tiles, 94 ground, 9 far ground and
91 middle the same bytes; 2 far building tiles the same bytes and 7 the same triangles in another order; 75 tree tiles
changed, 14 the same (no council trees), one new; the lights unchanged and no placed tree new in any; `meta.json` differing
in `v`, `trees` and one added tree tile. Read against itself, the pinned tar takes 4 s.

## The first full bake (5 December 2026)

Baked on `7151772` (T's `hsrc` in `q`'s bits 10–11 and the panel's words for it, the hook renamed
`tools/bake/tree_hook.py`, S's table at 168 rows), with `shore.py` now gzipping without a time (`mtime=0`), on the
inputs cloned as above. Not packed, not pinned, not deployed.

**Time and memory.** `bake.py` 118 s (the council trees read and merged by 45 s), `shore.py` 1 s, `shapes.py` 11 s,
`codec.py` 20 s: 150 s in all, with a peak of 5.83 GB in one process (`/usr/bin/time -l`). The city's version is
`c57df3c9fd`.

**Against the pinned city** (`compare_city.py` on `release/living-melbourne-city-e7f2015ecb.tar`, 9 s), line by line
against what was predicted above:

| Files | Predicted | Found |
|---|---|---|
| `g/` 3,580, `f/` 250, `b/` 3,406, `m/` 3,406 | the same bytes | the same bytes, every one |
| `l/` 248 | the same bytes, or the same triangles in another order | 97 the same bytes, 151 the same triangles in another order |
| `height.bin.gz`, `places.json`, `shapes.json` and their `.gz` | the same bytes | the same bytes |
| `shore.bin.gz` | the same content | the same content; only the gzip header differs, since the pin's carries a time and this one none |
| `meta.json` | `v`, `trees` and the list of tree tiles | `v` and `trees`; 30 tree tiles added to the list, none gone; nothing else |
| `trees.json` | new | new: 59,679 bytes (15,062 gzipped), 1,006 taxa, 600 with a row in S's table |
| `t/` | every tile changed, the street lights the same, no placed tree new | 3,106 changed and 30 new (tiles with no tree in the pin); the lights the same in every tile; no tree the bake placed that was not in the pin |

Nothing outside the trees differs. The pin's 4,580,647 trees become 5,152,425: 693,221 the councils' and 4,459,204 the
bake's own (121,443 of the pin's dropped, within 4 m of a council tree or under the cap). Of the councils' trees in the
tiles, 498,797 have the council's height, 73,408 Vicmap's and 121,016 an estimate. 8,659 council trees are missing: the
cap cuts them in four tiles around Royal Park and Parkville (`t/-1_2`, `-1_3`, `-2_2`, `-2_3`), each now holding 5,200
council trees and nothing else, as predicted; T's change to the hook will keep them. 377 tiles are at the cap, against
370 in the pin (there, all the bake's own).

**Sizes.** The tree tiles grow from 28,909,406 to 35,906,473 bytes (+7.0 MB, +24%; predicted about 37 MB); the city's
files from 308,680,226 to 315,752,331 bytes (+2.3%), in 14,036 files. The pinned tar is 319.4 MB, so the new one should
be about 327 MB.

**In the browser** (headless Chrome on the full city, at 5 December and 15 July; every click from overhead, checked to
have selected the tree aimed at):

- **How a height is known, in the panel.** The council's own: a Dutch Elm, *Ulmus × hollandica*, in Fitzroy North,
  "From the City of Yarra's tree inventory, as of 2019", "about 11 m". Vicmap's: a Weeping Lilly Pilly in Fitzroy
  Gardens, "about 17 m, measured from the air", crown 10 m. An estimate: another beside it, "not measured; drawn at about
  8 m". The first click aimed at a council-measured tree, in Collingwood, selected the showroom it stood against; one in
  a park, chosen again, was clean.
- **Casey** (Narre Warren South): a new estate's street trees, small and in rows; "Manchurian Pear", *Pyrus
  ussuriensis*, "From the City of Casey's tree inventory, as of 2026", "about 3 m". Gardens keep the scatter.
- **Brimbank** (Sunshine): "Japanese Zelkova", about 4 m (the middle of its class), crown 4 m; a tree it lists without a
  species: "Listed in Brimbank City Council's tree inventory, as of 2019, which does not give its species", "not
  measured; drawn at about 4 m". In July its deciduous street trees stand bare.
- **Manningham** (Doncaster): "Canary Island Palm", *Phoenix canariensis*, "as of 2008–2018", about 8 m. It lists
  streets only; its parks keep the scatter.
- **Hobsons Bay** (Altona): a plane, "about 11 m, measured from the air", crown 11 m, titled "Platanus" (see below).
- **Where no council lists** (Northcote): "Drawn to stand for the trees here … Representative".
- **The seasons**, near and far: from 2.6 km in July, Flagstaff Gardens' deciduous trees and the city's street trees
  thin to twigs while its figs and gums stay in leaf; close up, as in the box.

**What looks wrong.**

- **The join between surveyed and unsurveyed suburbs is a step in density.** Across Dandenong Road, Glen Eira's side
  carries about 1,500 council trees and 600 of the bake's own a square kilometre, Stonnington's about 525, all the
  bake's own; across the line between Yarra and Darebin, about 1,200 and 800 against 800. Over the map, a tile where no
  council lists holds 1,066 trees at the median, one where councils give half to four fifths of its trees 1,983. The
  scatter stands for every tree of a suburb no council lists, but in a surveyed one it still stands for the garden trees
  and adds them to the council's. Which side is nearer the truth is not known from here; Vicmap's points (a median of
  1,376 a tile over tiles drawn at random, bay and farmland among them) suggest the surveyed one. T's coming change keeps
  4 m in streets and gardens, so this stays. A denser scatter in unsurveyed residential land, or Vicmap's points (which
  wait on Viveka), would close it.
- **130 taxa have no common name,** most of them genera ("Platanus", *Jacaranda*, *Pittosporum*), so 3,176 trees (0.5%)
  are titled by the genus alone. Mine to mend: the Atlas gives vernacular names for many genera.
- **The cap**, above, until T's change is merged.

## The final bake, packed and pinned (5 December 2026)

Baked on `370e818` (T's rule for the bake's own trees beside a council's: every tree a city gives kept past the cap, and
in a park or the bush the bake's own dropped within 20 m of a council tree that stands in a park or the bush too), with
the common names mended below. **Version `8277e68cd9`**, packed by `CITY=melbourne tools/pack-city.sh` into
`release/living-melbourne-city-8277e68cd9.tar` (326,295,552 bytes, SHA-256
`ee01c7cd97c4ffd37f2ea199dc3cfb0f7a2e263ad5dfd4a8af5371432ac93ab0`) and pinned in `deploy/cities/melbourne.env`. The
twelve sources it bakes from (the ten councils' inventories, Vicmap Tree Urban and the USFS database) are `baked` in
`registry/melbourne/`. Not deployed. The tar was read back against the baked folder: every file the same bytes.

**Common names.** The Atlas has no common name for the 130 taxa that had none, at either of its services (name matching,
and the species pages, which give none for *Platanus*, *Pittosporum*, *Allocasuarina*, *Grevillea*, *Jacaranda*,
*Melia*, *Brachychiton* or *Syzygium*). GBIF's backbone has English names, but they read wrongly here ("sycamore" before
"plane" for *Platanus*, "cheesewood" for *Pittosporum*) and some come from sources that forbid commercial use, so they
were not taken. What was taken comes from the councils, by the rule already used for species: for a genus, the councils'
common name where two in three of the trees they name agree on it, a cultivar's label and "species" set aside (Sheoak 493
trees, Pittosporum 561, Grevillea 332, Magnolia 112, Lilly Pilly 101, Protea 39, Abelia 12, Net Bush 6, Cassia 4); for a
species, the council's spelling where that is itself a common name (Tibetan Cherry, Nashi, European White Birch,
American Elm). No request was made; 63 rows of `names.csv` changed, none of them a name. That leaves 65 genera and 52
species without one. The genera titled by their bare name now cover 1,117 trees (0.16% of the councils'), most of them
*Jacaranda* 220, *Platanus* 196, *Melia* 160, *Brachychiton* 104, *Robinia* 76 and *Hibiscus* 56; a species without a
common name is titled by its binomial. Naming those genera needs a source to be chosen (a short list by hand, as
`COMMON` already holds for *Pyrus* and *Lagerstroemia*, or GBIF's names from Catalogue of Life, GRIN and ITIS only).

**Time.** `bake.py` 116 s, `shore.py` 2 s, `shapes.py` 10 s, `codec.py` 20 s: 148 s, peak 5.83 GB; packing 1.4 s.

**Against the pin and against the first full bake** (`compare_city.py`):

| Files | Against the pin `e7f2015ecb` | Against the first full bake `c57df3c9fd` |
|---|---|---|
| `g/`, `f/`, `b/`, `m/`, `height`, `places`, `shapes` | the same bytes | the same bytes |
| `l/` | 107 the same bytes, 141 the same triangles in another order | 128 the same bytes, 120 the same triangles in another order |
| `shore.bin.gz` | the same content (the pin's gzip header carries a time) | the same bytes |
| `meta.json` | `v` and `trees`; 30 tree tiles added | `v` only |
| `trees.json` | new (1,006 taxa) | changed: the common names above |
| `t/` | 3,106 changed, 30 new | 649 changed, 2,487 the same bytes |

Nothing outside the trees changed. Every one of the councils' 701,880 trees is in the tiles (the first bake had 693,221):
the 8,659 around Royal Park are kept, and its four tiles hold 9,350, 7,358, 6,808 and 5,943 trees, all the council's.
By how the height is known: 498,803 the council's, 74,627 Vicmap's, 128,450 estimated, the reader's own totals. The
bake's own trees number 4,422,497 (the pin 4,580,647, the first bake 4,459,204). Against the first bake, 37,677 of them
left: 24,944 in parks and 12,657 in the bush, the rule's work, and 76 in streets and gardens; around Fitzroy Gardens the
bake's own went from 516 to 1 beside the council's 1,206, around Carlton Gardens from 211 to 80 (63 in the park, more
than 20 m from any council tree, and 17 in streets) beside 368.

One line reads at first as a fault: in 5 tiles against the pin, and 22 against the first bake, a tree of the bake's own
stands that was not there before (255 and 970 trees). Every one of those tiles was full, at 5,200, in the city compared
with; the trees the new rule drops free room under the cap, and the bake's own next trees in line fill it, as T's hook
means them to. The street lights are unchanged in every tile. 375 tiles are at the cap now (the pin 370, the first bake
377), not counting the four the councils' trees fill past it.

**Sizes.** The tree tiles come to 35,672,838 bytes (the pin 28,909,406) and `trees.json` to 59,775; the city's files to
315,518,654 bytes in 14,036 files (the pin 308,680,226), the tar to 326,295,552 (the pin 319,437,824).

**In the browser** (headless Chrome, 5 December and 15 July, 60 frames a second in every view, including the fullest
Royal Park tile):

- **Fitzroy Gardens and Carlton Gardens** now show the council's trees alone, or nearly: the elm and plane avenues and
  the specimen trees, with open lawn between, where the first bake had filled the lawns with trees of its own. In July
  the avenues stand bare.
- **Royal Park** (`t/-2_2`, 9,350 trees): the council's dense native plantings by the wetlands and along Flemington Road
  are all drawn, with open grassland between. A click aimed at a Sugar Gum there picked it: "From the City of Melbourne's
  tree inventory, as of 2025", "not measured; drawn at about 5 m".
- **A park no council surveys** (Gardiners Creek's reserve by Central Park, Malvern): it keeps its scatter, 78 trees in
  the park and 10 in the bush within 450 m, none dropped.
- **The centre**, at both dates, as before: in July the deciduous street trees and Flagstaff Gardens' elms thin to twigs,
  and the evergreens stay.

Nothing new looks wrong. The step in density between surveyed and unsurveyed suburbs stays, as decided, until Vicmap's
points can be fetched.

## The second bake: Vicmap's heights doubted, the bare genera named (5 December 2026)

Baked on `0384ffc` with two changes, and packed and pinned: **version `a2ecdff0b5`**,
`release/living-melbourne-city-a2ecdff0b5.tar`, 326,254,592 bytes, SHA-256
`bf6ff0e0471bcb3b4bac62282edfba8fd8828b728210027f4ee29fec9b4557ff`, in `deploy/cities/melbourne.env`. The registry's
twelve `baked` records name it. Not deployed. The tar was read back against the baked folder: all 14,036 files the same
bytes.

### Vicmap's height, where the tree's own trunk contradicts it

A Southern Magnolia on St Kilda Road (144.970083, −37.822208) read "about 20 m, measured from the air", crown 17 m: the
nearest Vicmap point, 19.7 m with a crown of 16.6 m, is the plane over it. Vicmap stays before the fit, but its point is
now taken only where `plausible()` (in `melbourne_trees.py`) lets it stand:

- **With a trunk and a fit for its genus:** Vicmap's height between half and 1.25 times the fit's height for that trunk.
- **With no trunk to go by** (Casey's, and trees a council gives none): Vicmap's height up to the tallest 1% of the
  genus's trees in the fit (the fit's own 99th percentile).
- **With no fit for the genus:** nothing contradicts it, and it stands.

A doubted point lends neither its height nor its crown; the tree goes on to the next step (the fit, else the genus's
median), `hsrc` 2. The magnolia is now 8.7 m by the fit, `hsrc` 2, with no crown lent.

**How the band was chosen.** On the 4,024 trees kept back from the fit (the same fifth, seed 20261205) that have a Vicmap
point within 3 m, heights were set by each candidate rule and compared with the councils' measurements:

| Rule | median error | within 2 m | mean error | at the median |
|---|--:|--:|--:|--:|
| Vicmap first, as baked in `8277e68cd9` | 1.24 m | 67% | 2.01 m | +0.59 m |
| the fit alone | 0.98 m | 79% | 1.35 m | −0.04 m |
| Vicmap within 1/1.4 to 1.4 times the fit, else the fit | 0.95 m | 80% | 1.33 m | +0.13 m |
| Vicmap within 2 m of the fit, else the fit | 0.97 m | 79% | 1.36 m | −0.01 m |
| a blend, a quarter Vicmap's (in logs) | 0.92 m | 82% | 1.22 m | +0.13 m |
| **Vicmap within half to 1.25 times the fit, else the fit** (taken) | **0.92 m** | **81%** | **1.29 m** | **−0.21 m** |

Asymmetric bands do best because Vicmap's error runs upward (a taller crown above or beside the tree). Over the grid
(lower bound 1/1.75 to a third of the fit, upper 1.2 to 1.5 times), half to 1.25 was within a thousandth of the best on
all three measures averaged over eight random splits, not only this one (mean over the eight: 0.93 m, 80%, 1.30 m; Vicmap first 1.27 m, 66%, 2.04 m; the
fit alone 0.99 m, 78%, 1.37 m). A blend came as near but would make every lent height an estimate, so it was not taken.
For trees with no trunk, set as if none of the same trees gave one: Vicmap up to the genus's tallest 1%, else its median,
1.18 m and 70% within 2 m, against Vicmap's 1.24 m and 67% and the genus's median alone 2.00 m and 66%. A cap at the 95th
or 97.5th percentile of the four fit councils' heights did about as well; caps drawn from every council's measured
heights did worse, Casey's low heights pulling them down. These figures are in the build's own check (`fit_check`:
`where_vicmap.vicmap_where_plausible`, `where_vicmap_no_trunk`).

**The crown lent with it.** On the same kept-back trees, where the council measured a crown (Glen Eira, Port Phillip,
Wyndham): where `plausible()` doubts Vicmap's height (1,428), its crown stands 2.7 m off the council's at the median
(+2.6 m wide, within 2 m on 38%); where it lets the height stand (2,449), 1.5 m off (+1.3 m, 64%). So the crown goes only
with a height that stands. Where the crown is not lent, the map draws the crown from the height and the tree's form, and
the panel names no crown.

**What changed.** 27,506 trees of the 74,627 that took Vicmap's height lost it (Hobsons Bay 12,010, the City of
Melbourne 7,919, Brimbank 7,540, Casey 19, Port Phillip 12, Wyndham 4, Glen Eira 2): 26,912 to the fit and 594 to their
genus's median, all `hsrc` 1 → 2, and 19,957 of them lost Vicmap's crown. Heights fell by 3.6 m at the median (a quarter
by more than 5.5 m, a quarter by less than 2.2 m); a twentieth rose by 2.9 m or more, where Vicmap was under half the
fit. Brimbank loses most (57% of its Vicmap heights): half its trees with a trunk are in its class "<10" cm, and where Brimbank
gives that class a height of its own it is 1 m (69%) or 4 m (31%), while Vicmap lent the same class 6.2 m at the median.
Of the City of Melbourne's trees with a Vicmap point and a trunk, those it keeps now stand −0.05 m from the fit at the
median (within 2 m on 78%; all of them before, +1.4 m and 43%). By `hsrc`: 498,803 the councils' own, 47,121 Vicmap's,
155,956 estimated. The heights table under "How heights were got" is brought up to date.

### Common names for the bare genera

The 65 genera titled by their bare name (1,117 trees) were named where a good name exists. Each is in
`tools/bake/trees/genus-common.csv` with where it came from and why it was chosen. `match_names.py` reads it, and uses a
row only where its source bears it out (`genus_names()`):

- **GBIF's English names**, from the Catalogue of Life, ITIS or GRIN only (43 genera; the sources each row lists must all
  give the name). Among them, the name an Australian would use: Plane, not sycamore; Rowan, not mountain ash (in
  Australia, *Eucalyptus regnans*); Horse Chestnut, not buckeye; Strawberry Tree, not madrone; Linden, which the councils
  write more often than lime. Chiefly: *Jacaranda* Jacaranda, *Platanus* Plane, *Brachychiton* Kurrajong, *Robinia*
  Locust, *Hibiscus* Hibiscus, *Gleditsia* Honey Locust, *Camellia* Camellia, *Euonymus* Spindle Tree, *Archontophoenix*
  King Palm.
- **The name given here to the species that makes up three quarters or more of the genus's trees named to species**
  (at least five), where GBIF has no English name or none used here (11 genera): *Melia* White Cedar, *Calodendrum*
  Cape Chestnut, *Howea* Kentia Palm, *Metrosideros* New Zealand Christmas Bush, *Lophostemon* Brush Box, *Acca*
  Pineapple Guava, *Eriobotrya* Loquat, *Tristaniopsis* Kanooka, *Senna* Desert Cassia, *Sophora* Kōwhai, *Virgilia*
  Virgilia. The name is the one the map already gives that species, so a tree named to the genus reads as its fellows
  do. For most it is also the councils' commonest name for it. For *Metrosideros* the councils more often write
  Pohutukawa, for *Tristaniopsis* Water Gum.

Left bare, for want of a good name: *Leucadendron*, *Cassine*, *Duranta*, *Pleioblastus*, *Cassinia*, *Castanopsis*,
*Westringia*, *Luculia*, *Luma*, *Portulacaria* and *Aloysia* (21 trees). For these GBIF has nothing from the three
sources, or only a name not used here (Chinquapin, Spoonwood, Spekboom), and too few trees are named to species.
*Araucaria* keeps "Araucaria", GBIF's one English name, since no one species makes up three quarters of those named
(Norfolk Island Pine 68%). Eight genera take their own name as their common name, since that is the English name (Jacaranda, Hibiscus,
Camellia, Catalpa, Daphne, Albizia, Araucaria, Virgilia); the panel then shows the genus in italics under the same word.

1,096 trees gained a common name; 100 rows of `names.csv` changed, in their common name only. GBIF was asked about 135
times (once a second, the generic client name, nothing else sent), each answer kept in `.geo/melbourne/names/gbif.json`;
a second run asks nothing. The three sources' licences, read from GBIF's dataset records the same day: the Catalogue of
Life CC BY 4.0, ITIS and GRIN Taxonomy CC0 1.0; they are credited in `DATA_LICENSES.md` and in the city's credits
(`shared/cities/melbourne.json`).

### Against the pin

**Time.** `bake.py` 118 s, `shore.py` 2 s, `shapes.py` 11 s, `codec.py` 20 s: 151 s, peak 5.83 GB; packing 1.3 s.

`compare_city.py` now also matches each city tree with the old one by place, and counts what changed in it (height,
crown, `hsrc`, the rest of `q`, botanical and common name). Of `trees.json` it names the taxa whose common name or
anything else changed. Trees sharing a place are paired by name first.

| Files | Against `8277e68cd9` |
|---|---|
| `g/`, `f/`, `b/`, `m/`, `height`, `places`, `shapes`, `shore.bin.gz` | the same bytes |
| `l/` | 118 the same bytes, 130 the same triangles in another order |
| `meta.json` | `v` only |
| `trees.json` | 54 taxa gain a common name; nothing else differs (1,006 taxa, in the same order) |
| `t/` | 239 changed, 2,897 the same bytes; street lights and the bake's own trees the same in every tile |

All 701,880 city trees are matched. 28,579 changed: 27,506 in height and `hsrc` (1 → 2), 19,957 of them also losing
their crown, and 1,096 in their common name; none in its botanical name or the rest of `q`. The bake's own trees, 4,422,497,
are the same. 375 tiles are at the cap, as before.

**Sizes.** Tree tiles 35,630,213 bytes (`8277e68cd9`: 35,672,838), `trees.json` 60,209 (59,775); the city's files
315,476,470 bytes in 14,036 files (315,518,654), the tar 326,254,592 (326,295,552).

**In the browser** (headless Chrome, clicked from above, each pick checked to be the tree aimed at):

- **The St Kilda Road magnolia:** "Southern Magnolia", "not measured; drawn at about 9 m", no crown. From above, its
  crown is now smaller than those around it.
- **Doubted heights:** a Lemon-scented Gum in Newport (Hobsons Bay), 15.9 m from Vicmap before, now "drawn at about
  11 m"; a Wallangarra White Gum in Cairnlea (Brimbank), 7.0 m before, now about 3 m, its crown of 1 m Brimbank's own; a
  Chinese Elm in East Melbourne, 2.9 m from Vicmap before, now about 10 m by the fit. In July the deciduous trees there
  stand bare, as before.
- **A height Vicmap still lends:** a Sweet Pittosporum in Carlton, "about 10 m, measured from the air", crown 12 m.
- **Named genera:** "Plane" over *Platanus* (Williamstown), "Jacaranda" over *Jacaranda* (Narre Warren South), "White
  Cedar" over *Melia* (Berwick), "Kurrajong" over *Brachychiton* (Parkville).

Nothing looks wrong.

## The whole layer, as an aerial survey (5 December 2026)

Viveka approved the download, and the whole layer over the map was fetched and read as the contract's aerial survey, with
`TREE_COVER` for where it reaches: `docs/natural-world/handoff-vicmap-aerial.md`. The councils' trees, their heights
included, are unchanged by it; Vicmap is the eleventh source in `TREE_SOURCES`, after the ten councils.
