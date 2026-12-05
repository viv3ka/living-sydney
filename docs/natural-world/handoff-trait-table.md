# Hand-off: the tree trait table (workstream S)

Branch `claude/nature-trait-table-78489f`, not merged and not pushed. The table is `shared/nature/trees.json`: 78 species
rows and 59 genus rows in the shape of the tree contract in `docs/NATURAL_WORLD_PLAN.md`. Every filled cell names its
source and the place in it, in the row's `src`; a cell no allowed source gives is null.

## What was built

- `shared/nature/trees.json`, the table. It replaces T's five-row placeholder whole.
- `tools/nature/trees/`, the scripts that build it, all stdlib Python except `photos.py`:
  - `fetch.py` downloads every source into a cache outside the repository, recording each response's address, date and
    SHA-256 in the cache's `manifest.json`.
  - `photos.py` measures autumn colour from Wikimedia Commons photographs (needs Pillow and NumPy, which
    `tools/bake/requirements.txt` already lists).
  - `build.py` writes the table from the cache and four hand-kept files:
    - `species.json`: the 78 species, the councils' spellings and the rank each has in each city's top fifty.
    - `rules.json`: every mapping from a source's words to a value of the table: the form and bark words, the colour
      palettes, the thresholds and the pool of deciduous genera.
    - `cells.json`: the passages read by hand, 164 cells in 69 rows. Each is quoted, and `build.py` checks the quote against the cached text and
      checks that a rule in `rules.json` maps its words to the value given.
    - `photos.json`: the photographs chosen, each looked at, with a crop to the crown where needed.
- `tests/trait-table.test.ts`. It checks:
  - the forms and barks against the contract's lists;
  - that there are 78 species rows and that keys are unique and in the contract's form;
  - that every species has a genus row;
  - that months run from 1 to 12, for each city too where the cities differ;
  - that a deciduous row has bare months and any other row has none, and that autumn colour appears only on a deciduous row;
  - that colours are hex and heights are in metres;
  - that every filled cell has a `src`, and that no `src` names a forbidden source.
  
  It is not called `trees.test.ts` because T's branch already has a file at that path.
- A `shared/nature/trees.json` entry in `DATA_LICENSES.md`.

## Rebuilding it

```bash
python3 -I tools/nature/trees/fetch.py --cache DIR
python3 -I tools/nature/trees/photos.py --cache DIR
python3 -I tools/nature/trees/build.py --cache DIR --report DIR/report.txt
python3 -I tools/nature/trees/build.py --cache DIR --check
```

- **Size and speed.** The cache is about 70 MB (1,255 responses). `fetch.py` sends about one request a second, under
  iNaturalist's limit of 100 a minute. Commons throttles `photos.py`, which backs off and retries.
- **The report.** `--report` writes per-column counts, any problems, and the inventory names that match no row.
  `build.py` lists as a problem anything a person must look at, and the committed table was built with none.
- **What `--check` does.** It rebuilds the table and compares the result with the committed file.
- **Requests.** No source needs a key or an account. Requests carry the generic client name `living-city-trees/0.1`
  and nothing else.

## Column by column

The counts are species rows out of 78, then genus rows out of 59.

### name and key

- **Filled.** All 78 species rows. Each species name is the accepted one under both the APC, through the ALA's name
  matching, and WCVP 16, and `src.name` shows each council spelling and the match it made. So the councils' *Platanus
  acerifolia* is *P. × hispanica*, *Syzygium australe* is *S. smithii* and *Sapium sebiferum* is *Triadica sebifera*.
- **Keys.** Keys follow the contract, and they are the scheme that G's `trait_key()` uses (`platanus-x-hispanica`).

### common: 78 species, 48 genera

- **How a species gets its common name.** `build.py` applies these rules in order:
  1. Flora of Australia's name, where one of the councils uses it too.
  2. Otherwise Wikidata's, where a council uses it.
  3. Otherwise Flora of Australia's first name.
  4. Otherwise the councils' name, if it covers at least half their trees.
  5. Otherwise Wikidata's first name.
- **Where the names come from.** 58 come from Flora of Australia and 17 from Wikidata. 8 come from the councils alone:
  Kurrajong, Blueberry ash, Broad leaf paperbark, Evergreen ash, Snow-in-summer, Prickly paperbark, Lemon scented myrtle
  and Lilly pilly.
- **Genus rows.** Wikidata's English taxon common name (P1843) supplies 48. The other 11 are null because Wikidata has
  none in English: Angophora, Backhousia, Brachychiton, Bursaria, Celtis, Geijera, Glochidion, Kunzea, Liquidambar,
  Myoporum and Myrsine.
- **Check by eye.** Whether "Broad leaf paperbark" and "Lilly pilly" are the names the page should show.

### form: 37 species, 19 genera

- **How it is read.** The habit sentence of Flora of Australia (28) or VicFlora (9) is mapped through `rules.json`
  `form_rules` ('spreading', 'broad-crowned', 'drooping', 'pendulous', 'rounded', 'palm', 'whorled', 'conical', 'shrub'
  and so on).
- **Eucalypts.** A eucalypt, corymbia or angophora that the flora calls a tree takes `open`, the contract's own word for
  a gum. That comes from `form_by_genus`, unless the text gives a form word of its own.
- **Values.** open 14, spreading 10, shrub 6, palm 3, weeping 3, round 1.
- **Shrub is my rule.** It applies only when the habit sentence names a shrub first ("Shrub or small tree") and the usual
  maximum is 10 m or less. That covers Bursaria spinosa, Acacia pycnantha, Myoporum insulare, Elaeocarpus reticulatus,
  Melaleuca linariifolia and M. styphelioides. Glochidion ferdinandi and Banksia marginata fail it and are left null.
- **Nulls: 41 species.** The floras give no crown word for them, mostly the street trees from overseas and from
  Queensland that Flora of Australia does not describe, or describes without a crown (London plane, jacaranda,
  liquidambar, brush box, Hill's weeping fig). No allowed open source gives crown form as data.
- **Genus rows.** 14 take a form all their species rows share, where those rows hold at least half the genus's trees.
  Five more take it from a genus or family text:
  - Araucaria: tiered, from 'whorled';
  - Archontophoenix: palm;
  - Callitris: conical;
  - Hakea: shrub;
  - Kunzea: shrub.
- **Check by eye:**
  - Elaeocarpus reticulatus, Melaleuca styphelioides and M. linariifolia are planted as small street trees, and `shrub`
    may draw them too low.
  - Angophora costata is `spreading`, from VicFlora's "crown spreading", where `open` would match the other gums.
  - Ulmus procera is `round`.

### evergreen and bare: 70 species decided (50 evergreen, 20 deciduous), 45 genera

- **How it is decided.** Each source votes:
  - a Flora of Australia or VicFlora species sentence (weight 2);
  - a genus or family sentence (weight 1);
  - AusTraits `leaf_phenology` (1);
  - Wikidata foliage type, P10906 (1);
  - the Urban Tree Database's tree type (1).
- **When a tree counts as deciduous.** The deciduous weight must be greater than the evergreen weight, and at least two
  different sources must say deciduous. So every deciduous row is checked against a second source, and its `src.evergreen`
  names them all with the weights.
- **The London plane.** AusTraits calls it evergreen (ABRS_1981, one record). It is outvoted 4 to 1, and the `src` says so.
- **Nulls: 8 species.**
  - Ties or a single source:
    - Eucalyptus leucoxylon: AusTraits CPBR_2002 says deciduous, against Myrtaceae's "mostly evergreen".
    - Celtis australis: AusTraits says evergreen, Wikidata says deciduous.
    - Brachychiton acerifolius and Grevillea robusta: only AusTraits says deciduous.
    - Flindersia australis: AusTraits says deciduous, against the genus text's "Trees, evergreen".
  - Semi-deciduous: Ulmus parvifolia ("Deciduous or (often in Australia) semi-deciduous"). The contract has no value for
    semi-deciduous.
  - No source at all: Livistona australis and Fraxinus griffithii.

  A null evergreen has `bare: []`, and T's shader draws it in leaf all year.
- **Genus rows.** 14 are null because their species differ, or their genus text says "deciduous or evergreen":
  - Acer, Celtis, Fraxinus, Quercus, Ulmus;
  - Brachychiton, Flindersia, Grevillea;
  - Eucalyptus: E. leucoxylon's null spreads to it;
  - Archontophoenix, Livistona, Cedrus, Pinus, Tilia: no source says.
- **Bare months.** No species has the 15 "No Live Leaves" annotations of its own that `rules.json` asks for, so 19 of the 20
  deciduous species take months pooled over the 18 deciduous genera. The pool is iNaturalist's annotated
  observations in New South Wales, Victoria and the ACT, smoothed 1-2-1 and kept where at least half the peak:
  **June to August**. It rests on only 21 annotations, 15 of them in June to August (Jun 5, Jul 8, Aug 2).
- **Jacaranda.** Its bare month is **September**, from Flora of Australia's "deciduous in early spring" and
  `rules.json`'s seasons.

### flower: 43 species, 16 genera

- **Months.** Months come from the first of these that has them:
  - iNaturalist's "Flowers" annotations in NSW, Victoria and the ACT, where there are 25 or more (29 species), smoothed
    and kept at half the peak;
  - otherwise VicFlora's or Flora of Australia's flowering months (10);
  - otherwise AusTraits `flowering_time` (4).
- **Colour.** The colour word is the first one the flora names, mapped through `rules.json`'s flower palette: "white"
  becomes `#f4f1e8`, "blue-purple" `#7d6cc2`, and so on. AusTraits' `flower_colour` class is used where no flora text
  gives a word.
- **Cities.** Bursaria spinosa is the only species whose cities differ: Sydney January to March, Melbourne December to
  February. The cities split only when:
  - each has at least 100 flowering annotations;
  - the two windows differ;
  - and the count-weighted mean months are at least half a month apart.
- **Nulls: 35 species.**
  - 32 have no allowed source for a colour or for the months. Several of these have showy flowers:
    - Brachychiton acerifolius, Melaleuca quinquenervia, Magnolia grandiflora, Koelreuteria paniculata and Pyrus
      calleryana have iNaturalist months, but no allowed text gives their colour.
    - Their flower colour could be measured from photographs, as autumn colour is, if the orchestrating session wants it.
      I used words only for this column, choosing one method per column as the brief asked.
  - 2 have a colour but no months: Phoenix canariensis and Pistacia chinensis.
  - Allocasuarina littoralis is null because the flowers do not show from a distance (Casuarinaceae: no petals).
- **Wikidata.** I queried its flower colour (P2827). Only 6 of the 78 species have one, and none would fill a null
  (Pyrus calleryana's gives two colours), so it is not used.
- **Check by eye:**
  - "First colour named" gives white for Melia azedarach (the text says "white to lilac") and for Lagerstroemia indica
    (planted cultivars run pink to purple).
  - It also gives white for E. sideroxylon and E. leucoxylon, which are often planted in pink forms.
  - Some windows are long or have a gap, from thin or bimodal counts:
    - long: Flindersia australis Aug–Feb (AusTraits, two records); E. sideroxylon Apr–Nov; E. leucoxylon Apr–Oct;
    - with a gap: E. punctata Dec–Mar and May; Syzygium floribundum Sep, Oct and Dec.

### autumn: 13 species, 9 genera

- **Where the colours come from.** I chose the source for each tree:
  - **From words, 7 species.** Flora of Australia's autumn-colour words, mixed in linear light through `rules.json`'s
    autumn palette, leaving out words after "sometimes":
    - Ulmus procera, U. × hollandica and Robinia pseudoacacia: yellow, `#d8b13a`;
    - Quercus palustris: bronze and reddish;
    - Lagerstroemia indica;
    - Pistacia chinensis: crimson;
    - Triadica sebifera.
  - **From photographs, 6 species.** London plane, liquidambar, ginkgo, Callery pear, golden rain tree and tulip tree;
    see "The photographs" below.
- **Months.** They are pooled the same way as the bare months, from 133 "Colored Leaves" annotations: **April to June**.
  The cities split for all 13: Sydney May–June (23 annotations: Apr 2, May 6, Jun 13), Melbourne April–June (51).
- **Nulls.** Of the 65 null species rows, 58 are evergreen or undecided. The other 7 are deciduous trees whose colour no
  allowed source gives:
  - Acer × freemanii: Commons has no CC0 or CC BY photograph of it in autumn. Its "autumn leaves" category holds only
    CC BY files that their own titles call silver maple.
  - Fraxinus pennsylvanica: only one usable photograph. The others are still green, or mixed woodland.
  - Zelkova serrata, Platanus orientalis and Melia azedarach: their Commons autumn categories are empty.
  - Populus simonii: one summer photograph.
  - Jacaranda: no source speaks of autumn colour.

### height: 78 species, 56 genera

- **Species.** The median measured height of the species in the inventories that measure it (75 species): the City of
  Sydney (`TreeHeight`) and the City of Port Phillip (2022). The median needs at least 20 trees. Melbourne's inventory
  is read for names and counts only.
- **Fallback.** Where too few trees are measured, AusTraits `plant_height`: Acacia pycnantha 3 m, Casuarina obesa 6 m,
  Acacia retinodes 5 m.
- **What the number means.** It is the typical height as planted, not the largest: the London plane is 13 m.
- **Genus rows.** The same median over the genus. Callitris, Kunzea and Myrsine have too few measured trees and are null.

### bark: 39 species, 9 genera

- **How it is read.** The flora's bark sentence (Flora of Australia 25, VicFlora 14) is mapped through `bark_rules`, a
  word or a pair of words to a class: "smooth" and "grey" give smooth-grey, "fissured" and "brown" give furrowed-brown,
  and "papery" gives papery.
- **Palms.** Their bark is `ringed`, from the Arecaceae family's "leaf scars annular" (Livistona, Phoenix) and
  Washingtonia's "old leaf bases".
- **Values.** mottled 7, furrowed-brown 7, smooth-grey 5, fibrous 4, furrowed-grey 3, smooth-white 3, ringed 3,
  rough-dark 2, papery 2, smooth-salmon 1, ironbark 1, stringy 1.
- **Nulls: 39.** No bark sentence in an allowed source.
- **Check by eye.** "Rough" maps to furrowed for Acacia implexa (grey) and Banksia integrifolia (brown). E. robusta and
  E. botryoides are `fibrous`.

### foliage: 36 species, 10 genera

- **How it is read.** The leaf-colour words of VicFlora (22) or Flora of Australia (14), mapped through `rules.json`'s
  foliage palette ("green", "dark green", "greyish-green", "bluish-green" and so on). Every foliage colour is my palette.
- **Nulls: 42.** No leaf colour in an allowed source.

## Genus rows

- **Which genera have a row.** There is one for every genus with at least 200 trees in either council's inventory (59),
  after `rules.json`'s `genus_synonyms`.
- **What a genus row takes from its species.** It takes a value its species rows share, but only where those rows cover
  at least half the genus's trees. Where they cover less, as with Acer (38%) and Quercus (27%), most of the row is left
  null, and `src.note` says why.
- **Genera with no species among the 78.** Twelve have only what a genus-level text gives: Agathis, Araucaria,
  Archontophoenix, Callitris, Cedrus, Gleditsia, Hakea, Kunzea, Myrsine, Pinus, Pittosporum and Tilia.
- **Gleditsia.** It is deciduous, from VicFlora's genus text with a second source.

## The photographs

- **How a colour is measured.** `photos.py` downloads a 640-pixel thumbnail of each file and measures the mean colour, in
  linear light, of the pixels that are lit autumn leaf: hue from 330° through red to 70°, saturation at least 0.3, value
  0.5 to 0.97. A species' colour is the per-channel median of its photographs, and it needs at least three.
- **Licences.** Each file's licence is read from its own Commons page.
- **Where the photographs were taken.** All are northern-hemisphere autumns, most in Germany, and AnRo0002 took 13 of
  the 23.

| Species | Colour | Photographs (Commons file, licence, author) |
|---|---|---|
| Platanus × hispanica | `#b29847` | 20141107Platanus × hispanica1.jpg, …hispanica3.jpg, 20171122Platanus x hispanica1.jpg, 20161101Platanus x hispanica1.jpg (all CC0, AnRo0002) |
| Liquidambar styraciflua | `#b46248` | Sweetgum (Liquidambar styraciflua) in Mellon Park, Pittsburgh 02.jpg (CC0, Cbaile19); 20161019Liquidambar styraciflua1.jpg, 20171114Liquidambar styraciflua1.jpg (CC0, AnRo0002); Liquidambar in autumn - 1.jpg (CC BY 4.0, Anna.Massini) |
| Ginkgo biloba | `#aa9243` | Ginkgo biloba, 2022-11-03, Allegheny Cemetery, 01.jpg and Ginkgo biloba in South Side Cemetery, 2024-11-20-4.jpg (CC0, Cbaile19); Ginkgo tree on the river Main, close to Nizza, Frankfurt.jpg (CC0, Gerda Arendt); 20131029Ginkgo Staden1.jpg (CC0, AnRo0002) |
| Pyrus calleryana | `#b07262` | Pyrus calleryana (autumn leaves).jpg, Pyrus calleryana (leaf s3).jpg (CC0, Alpsdake); Bradford Pear in Autumn.jpg (CC0, Almapayokels); Pears in Autumn (30954527004).jpg (CC0, Michael Pardo) |
| Koelreuteria paniculata | `#b26d48` | 20141107Koelreuteria paniculata1.jpg, 20171019Koelreuteria paniculata2.jpg, 20151026Koelreuteria paniculata.jpg (CC0, AnRo0002) |
| Liriodendron tulipifera | `#ae9048` | 20161031Liriodendron tulipifera.jpg, 20131029Tulpenbaum Staden.jpg, 20141023Liriodendron tulipifera1.jpg (CC0, AnRo0002); Cimetière de Bourg-la-Reine - Tulipier de Virginie (1).jpg (CC0, YANN92340) |

- **Rejected photographs:**
  - Markt in Bemmel.jpg (plane) and 20171119 ginkgo, rejected on sight;
  - two Koelreuteria photographs that show seed capsules, not leaves;
  - the three Flickr green ash photographs, whose leaves are still green or whose woodland is mixed.
- **Check by eye.**
  - The measured colours are of lit leaves, so they read lighter than a crown in shade.
  - The plane and the tulip tree come out yellow-brown. The Callery pear comes out a dull red, from photographs ranging
    from orange-red to yellow.

## What the City of Sydney's species list would add

The list is CC BY-SA 4.0 and was not used. Taking anything from it makes the table ShareAlike, which is Viveka's
decision 8 in the plan. Nothing was read from it for this table.

The research (`research-plants.md`, section 2.7) reports that the list has these columns: `Dormancy` (Evergreen /
Deciduous Winter / Deciduous Other), `F_Shape` (ten crown forms), and a nominal height and spread. It covers all 48
Sydney species and 27 of Melbourne's. Of the cells now null among the 48 Sydney species, it would fill:

| Column | Null now (Sydney species) | From the list |
|---|---|---|
| form | 28: platanus-x-hispanica, casuarina-cunninghamiana, lophostemon-confertus, banksia-integrifolia, zelkova-serrata, tristaniopsis-laurina, ficus-microcarpa, casuarina-glauca, platanus-orientalis, syzygium-floribundum, brachychiton-acerifolius, melaleuca-quinquenervia, jacaranda-mimosifolia, robinia-pseudoacacia, cupaniopsis-anacardioides, callistemon-viminalis, fraxinus-griffithii, fraxinus-pennsylvanica, flindersia-australis, triadica-sebifera, populus-simonii, liriodendron-tulipifera, liquidambar-styraciflua, koelreuteria-paniculata, magnolia-grandiflora, glochidion-ferdinandi, backhousia-citriodora, syzygium-smithii | `F_Shape`, through a mapping from its ten forms to the contract's eleven |
| evergreen | 6: celtis-australis, ulmus-parvifolia, brachychiton-acerifolius, livistona-australis, fraxinus-griffithii, flindersia-australis | `Dormancy`, as a second source; "Deciduous Winter" would also support the June–August bare months |

The list would fill more forms among the 27 Melbourne species it covers. It gives no bark, foliage, flower or autumn
colour, and the table already has a height for every species.

## Where the table departs from the contract, or meets it in a way to know

1. **Added top-level keys.** The file has `about` and `sources` (the sources with their licences) beside `forms`,
   `barks` and `rows`. T's reader ignores keys it does not know.
2. **Extra `src` keys.** A row's `src` has `name` and `common` as well as one key for each filled cell. Fourteen genus
   rows also carry a `note`.
3. **Semi-deciduous.** The contract has no value for it, so it is null, with `bare: []`.
4. **Cities.** The contract splits the cities where they "differ by a month or more". Here they split only where the
   windows differ and the weighted means also differ by at least half a month, with at least 100 flowering annotations
   (flowers) or 15 colour annotations (autumn) in each city.
5. **Pooled months.** Bare and autumn months come from pooled genera, not from each species, as described above.
6. **Size.** The file is 368 KB, 43 KB gzipped, because `src` quotes its sources at length. If the page should load less,
   a build step could strip `src` for the client; that is T's call.

## For T and the orchestrating session: one of T's tests fails on this table

I ran T's suite (branch `claude/nature-tree-mechanism-2b6111` at aa44115, unpacked into a scratch folder) with this
table in place of the placeholder. 165 tests pass, 48 are skipped, and 1 fails.

- **What fails.** In `tests/trees.test.ts`, `keeps sydney's gums in leaf in July, its planes bare, and its jacarandas
  purple in November` asserts that the London plane has turned more than 0.8 by 25 April. In Sydney this table gives 0.27.
- **Why.** Sydney's autumn months are May–June, from 23 annotations.
- **What passes.** Melbourne's version of the same test, the gums in leaf, the planes bare in July and the purple
  jacarandas in November.
- **What is not touched.** I have changed neither T's test nor the rule. Either T's date could move to mid-May, or the
  orchestrating session could decide that 23 annotations are too few to split the cities: `autumn_city_min` in
  `rules.json` is 15.

## Checked, and how

- **Tests.** `tests/trait-table.test.ts` passes (11 tests). The whole suite passes in this worktree: 168 passed and 48
  skipped (the baked-city tests, with no baked city here).
- **Rebuild.** `build.py --check` rebuilds the table identically.
- **Hand passages.** `build.py` checks every one against the cached text, and every form and bark word against
  `rules.json`. It also checks that the pooled iNaturalist counts were taken over the genera that `rules.json` names.
- **Photographs.** I looked at each one and recorded any crop.

## Not checked; to look at by eye

- I have not seen the table drawn on the page: there is no baked city here with T's tile changes.
- Everything listed under "Check by eye" above.
- In particular, the bare months rest on 21 annotations. A tree that is deciduous here goes bare June to August in both
  cities, which is probably early for Sydney's planes. The source gives nothing better.

## Keys and permissions

The table needs no keys and no permissions. One decision is Viveka's: ShareAlike, above.
