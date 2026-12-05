# Hand-off: the tree trait table (workstream S)

Branch `claude/nature-trait-table-78489f`, not merged and not pushed. The table is `shared/nature/trees.json`: 153 species
rows and 81 genus rows in the shape of the tree contract in `docs/NATURAL_WORLD_PLAN.md`. Every filled cell names its
source and the place in it, in the row's `src`; a cell no allowed source gives is null.

The first version (a1cfc2a) had the 78 species of the two cities' top fifties; `flower.show` followed (f1c4c15). The second
pass, from Melbourne's ten council inventories, is described in its own section below: 22 species and 9 genera added,
genus rows weighed over both cities' councils and decided by what is planted where their species differ, and the Illawarra
flame tree's red measured from photographs. The second pass also fixed a misreading of VicFlora's flowering months that
the first version shipped with: seven of its rows had their months cut short (see "Fixed in the first version's rows").
A third pass added `semi` for semi-deciduous trees, now in the contract: the Chinese elm, the nettle tree and their
genera (see "Third pass"). A fourth pass added 53 species and 13 genera for Sydney's bush and the City of Sydney's
trees, from the two tallies the orchestrating session made (see "Fourth pass"). The headings of the column-by-column
section count the whole table as it now is.

## What was built

- `shared/nature/trees.json`, the table. It replaces T's five-row placeholder whole.
- `tools/nature/trees/`, the scripts that build it, all stdlib Python except `photos.py`:
  - `fetch.py` downloads every source into a cache outside the repository, recording each response's address, date and
    SHA-256 in the cache's `manifest.json`.
  - `photos.py` measures autumn colour, a flower colour that no text gives, and how much of a crown its blossom covers,
    from Wikimedia Commons photographs (needs Pillow and NumPy, which `tools/bake/requirements.txt` already lists).
  - `build.py` writes the table from the cache and four hand-kept files:
    - `species.json`: the 153 species: the 78 with the councils' spellings and the rank each has in each city's top fifty,
      then the 22 from Melbourne's tally with their trees there, then the 53 from Sydney's bush tally and the City of
      Sydney's, with their hectares and trees there.
    - `rules.json`: every mapping from a source's words to a value of the table: the form, bark and `show` words, the
      colour palettes, the thresholds, the pool of deciduous genera and the measurement of `show` from photographs.
    - `cells.json`: the passages read by hand, 301 cells in 129 rows. Each is quoted, and `build.py` checks the quote against the cached text and
      checks that a rule in `rules.json` maps its words to the value given.
    - `photos.json`: the photographs chosen, each looked at, with a crop to the crown where needed; those marked
      `"use": "show"` are of whole trees in flower, and those marked `"use": "flower"` of a tree's flowers.
  - It also reads files other workstreams keep: G's tally of Melbourne's ten council inventories,
    `docs/natural-world/melbourne-tree-taxa.csv`; the orchestrating session's tallies of Sydney's bush and the City of
    Sydney's trees, `docs/natural-world/sydney-bush-taxa.csv` and `sydney-tree-taxa.csv`; and G's
    `tools/bake/trees/names.csv`, the Atlas's names for the councils' spellings.
- `tests/trait-table.test.ts`. It checks:
  - the forms and barks against the contract's lists;
  - that there are 153 species rows and that keys are unique and in the contract's form;
  - that every taxon and every genus with 2,000 trees in Melbourne's tally has a row;
  - that every taxon weighted over 2,000 ha in Sydney's bush tally, and every genus there carrying 1,000 ha, has a row;
  - that every taxon with 60 trees in the City of Sydney's tally has a row;
  - that a genus row decided by what is planted names a share of at least `rules.json`'s `planted_share`;
  - that the Illawarra flame tree has a red flower, measured from photographs;
  - that flowering months taken from a VicFlora range ("Flowers Oct.–Dec.") cover the whole range;
  - that `semi` has valid months and its `src`, and sits only on a row with `evergreen` null and no bare months;
  - that every species has a genus row;
  - that months run from 1 to 12, for each city too where the cities differ;
  - that a deciduous row has bare months and any other row has none, and that autumn colour appears only on a deciduous or
    semi-deciduous row;
  - that `flower.show`, where present, is `mass` or `some` and has its `src.show`, and that no row has a `src.show` without
    a `show`;
  - that colours are hex and heights are in metres;
  - that every filled cell has a `src`, and that no `src` names a forbidden source.
  
  It is not called `trees.test.ts` because T's branch already has a file at that path.
- A `shared/nature/trees.json` entry in `DATA_LICENSES.md`.

## Rebuilding it

```bash
python3 -I tools/nature/trees/fetch.py --cache DIR      # all parts, planted among them
python3 -I tools/nature/trees/photos.py --cache DIR
python3 -I tools/nature/trees/build.py --cache DIR --report DIR/report.txt
python3 -I tools/nature/trees/build.py --cache DIR --check
```

- **Size and speed.** The cache is about 105 MB (some 3,250 responses). The committed table was built from four cache
  directories, passed as four `--cache` arguments, because later passes fetched into new ones; `build.py` reads them
  in order, and a later one's response replaces an earlier one's, unless the later one failed (a 429 from the Wikidata
  Query Service, say) and the earlier one did not. `fetch.py` sends about one request a second, under
  iNaturalist's limit of 100 a minute, and one a minute to the Wikidata Query Service (see the second pass). Commons
  throttles `photos.py`, which backs off and retries.
- **The report.** `--report` writes per-column counts, any problems, and the inventory names that match no row.
  `build.py` lists as a problem anything a person must look at, and the committed table was built with none.
- **What `--check` does.** It rebuilds the table and compares the result with the committed file.
- **Requests.** No source needs a key or an account. Requests carry the generic client name `living-city-trees/0.1`
  and nothing else.

## Second pass, 5 December 2026: Melbourne's ten councils

G's readers tally Melbourne's ten council inventories by accepted name: `docs/natural-world/melbourne-tree-taxa.csv`, with
1,006 taxa over 701,880 trees. The table now reads that tally as well as the City of Sydney's and the City of Melbourne's
inventories.

### Coverage, before and after

The trees counted are the 652,283 in the tally with a name. A tree has a row of its own when its taxon's key is a row; a
tree named only to a genus counts as its own when the genus has a row. Otherwise it falls to its genus's row, or has no
row at all. That is how the page finds a row.

| | Own row | Genus row | No row |
|---|--:|--:|--:|
| Before (f1c4c15: 78 species, 59 genera) | 445,214 (68.3%) | 141,992 (21.8%) | 65,077 (10.0%) |
| After (100 species, 68 genera) | 562,502 (86.2%) | 70,785 (10.9%) | 18,996 (2.9%) |

The share of those 652,283 trees whose row, their own or else their genus's, fills each column:

| Column | Before | After |
|---|--:|--:|
| evergreen decided, either way | 67.2% | 81.8% |
| of which deciduous | 18.6% | 26.5% |
| flower | 45.6% | 55.6% |
| flower.show | 0.7% | 0.9% |
| autumn | 13.0% | 13.5% |
| form | 43.7% | 50.3% |
| bark | 40.0% | 47.5% |
| foliage | 32.8% | 42.2% |

### The new rows

- **22 species**, every taxon in the tally with 2,000 trees or more that had no row, with its trees there:
  *Corymbia ficifolia* 8,795; *Melaleuca armillaris* 8,566; *Eucalyptus mannifera* 7,609; *Prunus cerasifera* 7,596;
  *Callistemon salignus* 7,253; *Eucalyptus scoparia* 7,133; *Agonis flexuosa* 6,885; *Fraxinus angustifolia* 6,737;
  *Olea europaea* 6,215; *Pyrus ussuriensis* 5,658; *Gleditsia triacanthos* 5,475; *Quercus robur* 4,201; *Callistemon
  citrinus* 4,168; *Lagunaria patersonia* 3,661; *Pittosporum undulatum* 3,583; *Betula pendula* 2,770; *Eucalyptus
  nicholii* 2,707; *Pinus radiata* 2,418; *Hesperocyparis macrocarpa* 2,380; *Eucalyptus microcarpa* 2,335; *Acer
  platanoides* 2,251; *Fraxinus excelsior* 2,032.
- **9 genera**, every genus with 2,000 trees or more that had no row: Prunus, Agonis, Olea, Cupressus, Lagunaria, Betula,
  Hesperocyparis, Malus and Leptospermum.
- **What they hold.** All 22 have a common name, a height and a decided `evergreen`, except the Monterey cypress, which
  no allowed source calls evergreen or deciduous. Their form, bark, foliage and autumn come, as for the first 78, from
  passages I read in the two floras and quoted in `cells.json`: 39 new cells in 21 rows. The Norway maple has no page
  in either flora, and the English ash's VicFlora page names no crown, bark or leaf colour, so those two rows hold only
  what the sources' data give.
- **Evergreen for the new myrtles.** Three of them (the bracelet honey-myrtle, the willow gum and the willow myrtle) had
  no source on their leaf habit. Like E. melliodora in the first version, each now takes Myrtaceae's "mostly evergreen"
  from Flora of Australia's family page.
- `species.json` gives each new species its trees in the tally (`tally`). Its aliases are the councils' spellings that
  the Atlas matches exactly as synonyms, taken from `names.csv`: Eucalyptus ficifolia, Melaleuca salicina, Fraxinus
  oxycarpa, Melaleuca citrina, Lagunaria patersonii and Cupressus macrocarpa.
- `src.name` for these says the accepted name is the tally's, from the Atlas. Pyrus ussuriensis and Acer platanoides
  are in GBIF's backbone, not the Atlas (G's matching says so), and WCVP accepts both.
- **Hesperocyparis.** The Atlas accepts *Hesperocyparis macrocarpa* for the councils' *Cupressus macrocarpa*. So the
  Monterey cypress has its own genus row, `hesperocyparis`, beside `cupressus`, and the page finds it under either name.
  Any city whose bake keeps "Cupressus macrocarpa" unmatched would fall to `cupressus`. The Sydney inventory is not yet
  read through `names.csv`.

### Genus rows now weigh both cities' councils

- **Which genera have a row.** A genus has a row with 200 trees in the City of Sydney or the City of Melbourne, as before,
  or with 2,000 in Melbourne's ten (`rules.json` `tally.genus_min_trees`).
- **Coverage.** A genus row's coverage, against `genus_cover`, now counts the City of Sydney's trees and Melbourne's ten,
  not the City of Melbourne's alone. Its `src.name` gives both counts.
- **What that cost.** A genus row takes a value only where its species rows share it, and new species rows can differ
  from the old. Three genus rows lost a cell:
  - `callistemon` lost its flower. The willow bottlebrush's is white, and the crimson bottlebrush's red and months are
    not quite the weeping bottlebrush's. Melbourne has 10,051 bottlebrushes named only to the genus, and they now have no flower.
  - `corymbia` lost its foliage: the red-flowering gum's leaves are "darker green above", the others' "green".
  - `pyrus` lost the Callery pear's autumn colour, because the Manchurian pear has none.

  A rule by what is planted, like the one below for `evergreen`, could give a genus the colour most of its trees share.
  I have not written one: the request was for `evergreen`.

### Deciduous genera, decided by what is planted

**The rule** (`build.py` `planted_members`, `decide_members`, `planted_cell`; `rules.json` `thresholds.planted_share`):

- The species weighed are every species of the genus that the City of Sydney's inventory or Melbourne's tally names, each
  weighed by its trees in the two.
- A species with a row takes its row's `evergreen`. One without takes the votes `decide_evergreen` counts for a row:
  AusTraits, its own Flora of Australia and VicFlora pages (fetched for every species with at least 20 trees), Wikidata's
  foliage type and the Urban Tree Database. It also takes, as a vote of weight 1, the genus or family passage that its
  genus's species rows use in `cells.json`. So the trident and field maples, which Wikidata alone calls deciduous, take
  VicFlora's genus page "often deciduous" as their second source, as *Acer × freemanii*'s row does.
- A species no source decides counts against both values. The genus takes a value where at least 90% of its planted
  trees are of species decided that way, and a deciduous genus takes the pooled bare months.
- `src.evergreen` gives the share and names every species with at least 1% of the genus's trees, with its decision and
  where that decision comes from.
- The rule runs only where the species rows, and any genus passage with a second source, leave `evergreen` null.

**The six genera you named:**

| Genus | How it is decided now | Value |
|---|---|---|
| `acer` | by what is planted: 99.9% of 9,544 trees deciduous; *A. platanoides* 2,260, *A. negundo* 1,792, *A. rubrum* 1,755, *A. × freemanii* 1,545, *A. buergerianum* 800, *A. campestre* 750, *A. palmatum* 378 | deciduous |
| `celtis` | 86.6% of 1,823 undecided: *C. australis* 1,572, whose sources tie | null; since the third pass, `semi` |
| `fraxinus` | 87.3% of 14,266 deciduous; *F. griffithii*, the evergreen ash, 1,799 (12.6%), is undecided, with no source | null |
| `quercus` | by its species rows: *Q. palustris* and the new *Q. robur*, 73% of its 14,802 trees, are both deciduous | deciduous |
| `tilia` | by what is planted: 95.7% of 516 trees deciduous (*T. cordata* 467, *T. tomentosa* 27; *T. europaea*, 20, has no source) | deciduous |
| `ulmus` | 36.4% of 28,321 deciduous; *U. parvifolia* 18,016 (63.6%) is semi-deciduous | null; since the third pass, `semi` |

**The rest of the genera it weighed:**

- Decided: `cedrus` evergreen (100% of 662: *C. deodara* 561, *C. atlantica* 99) and `populus` deciduous (97.6% of 2,203).
  `populus` was deciduous in the first version through *P. simonii*'s row alone. Weighed with Melbourne's ten, that row
  covers 28% of the genus, and what is planted keeps it deciduous.
- Left null: `eucalyptus` (78.9% of 124,962 evergreen; *E. leucoxylon*, 26,304, is undecided), `cupressus` (75.3%
  evergreen; *C. torulosa*, 317, and the smaller ones have no source), `brachychiton` (48.4%), `grevillea`, `flindersia`,
  `livistona`, `archontophoenix` and `hesperocyparis`, where species that hold much of the genus are undecided.
- **Fraxinus is the near case.** At 87.3% it falls just under the 90% the rule asks. The undecided 12.7% are almost all the
  evergreen ash, whose leaf habit no allowed source gives. `thresholds.planted_share` is one number in `rules.json`; at 0.85 the
  genus would be deciduous. I left it at 0.9, because the species holding it back is the one ash that may keep its
  leaves.

**Two smaller changes to how `evergreen` is decided:**

- **The Urban Tree Database's row for a genus.** The database has rows like "Pyrus spp." (tree type BDM) for five genera:
  Lagerstroemia, Malus, Morus, Prunus and Pyrus. Where it has no row for a species, its row for the genus now counts as
  that species' vote of weight 1. This decides the Manchurian pear deciduous, with VicFlora's genus page, "Deciduous
  trees or shrubs", as its second source. Without it, *P. ussuriensis* would have been null and drawn in leaf all year,
  and `pyrus` would have fallen to 79% by what is planted. Before the second pass those 5,658 trees fell to the `pyrus`
  row and were drawn bare in winter.
- **A genus passage's second source.** `cells.json` may now name the Urban Tree Database's genus row as the second
  source for a genus page (`"second": "utd"`). `malus` is deciduous so.

Neither change altered a value in any row of the first 78.

### Fixed in the first version's rows: VicFlora's flowering months

VicFlora writes a flowering range with abbreviated months, "Flowers Oct.–Dec.". `build.py` read the months up to the
first full stop, so it took the first month alone. Seven rows of the first version, live in both cities, carried a
single month where VicFlora gives a range, and two genus rows took it from them:

| Row | Was | Now |
|---|---|---|
| Corymbia maculata | Jul | Jul–Sep |
| Corymbia citriodora | Jan | Jan–Jun |
| Eucalyptus cladocalyx | Jan | Jan–Mar |
| Eucalyptus saligna | Jan | Jan–Apr |
| Robinia pseudoacacia (and `robinia`) | Sep | Sep–Nov |
| Livistona australis (and `livistona`) | Aug | Aug–Sep |
| Syzygium smithii | Nov | Nov–Feb |

A full stop after a month now continues the range when a dash, "to", "and", "or" or a comma follows it. The new test
checks that every row whose months come from a VicFlora range covers the whole range. Three of the new rows needed the
fix too: the brittle gum (Jan–Feb), the cherry plum (Oct–Dec) and the grey box (Mar–May).

### What changed in the first version's rows

Against f1c4c15's table, the 78 species rows and 59 genus rows differ only in these:

- the Illawarra flame tree's `flower` (below);
- the seven rows of months above, and `robinia` and `livistona`;
- `acer`, `quercus` and `tilia` decided deciduous, with June to August bare; `cedrus` and `pinus` decided evergreen;
- `pinus` and `pittosporum` filled from their new species rows;
- `callistemon`'s flower, `corymbia`'s foliage and `pyrus`'s autumn, now null (above).

Many rows' `src` changed wording only: the pooled months name 22 genera instead of 18, and genus rows give both cities'
counts.

### The Illawarra flame tree

- **Before.** No allowed text gives the flame tree's flower colour. Flora of Australia online has no page for
  *Brachychiton acerifolius*, VicFlora does not hold it, and AusTraits has no `flower_colour` for it. So its `flower` was
  null and its red was never drawn.
- **Colour, measured.** `photos.py` now measures a flower colour, `"use": "flower"` (`rules.json` `flower_photo`), and
  only for a species whose colour no text or AusTraits gives.
  - It reads six photographs of the flowers, close or on the branch, each CC BY or CC0 by its own file page, three of them
    cropped to keep out sky:
    - "Brachychiton acerifolius (Flame Tree) by jemasmith.jpg" (CC BY 2.0, Jan Smith);
    - "Brachychiton acerifolius (Flame Tree) (6768096595).jpg" (CC BY 2.0, Alex Proimos);
    - Starr-120413-4633 and -4634 (CC BY 3.0 US, Forest and Kim Starr);
    - "Brachychiton acerifolius 001- Flame Tree - by Tatters.jpg" (CC BY 2.0, Tatiana Gerus);
    - "PikiWiki Israel 5074 brachychiton acerifolius.jpg" (CC BY 2.5).
  - In each it takes the lit, saturated pixels that are not leaf, finds the 30° window of hues that holds most of them, and
    takes their mean colour in linear light.
  - The six windows are centred at 359°, 0°, 3°, 7°, 9° and 10°, and must agree within 20°. The per-channel median is
    **`#a63b36`**, a deep scarlet. It reads darker than a palette "scarlet", because it is the mean of lit and half-lit
    petals.
  - On the first run, one photograph without a crop (Starr-4633) measured the blue sky (window at 212°). I then cropped
    it and Starr-4634 to the flowers. The agreement rule would have refused the row rather than mix in sky.
- **Months.** **October to January**, from iNaturalist's 71 "Flowers" annotations in NSW, Victoria and the ACT (Nov 25,
  Dec 19, Jan 10, Oct 8), as for any other row.
- **show: mass.** The median blossom share is 86% over seven photographs of whole trees in flower, cropped to the
  crown. Three are near 100%, because the tree flowers while leafless:
  - "Flame Tree (Brachychiton acerifolius) in full flower (November 2024, Far North Queensland).jpg" (CC0);
  - "Illawarra flame tree.jpg" (CC0);
  - "Flame Trees on Mt Warning (Brachychiton acerifolius) 001 - by nblumhardt.jpg" (CC BY 2.0).

  Three more are about 80%: Starr-120413-4630 and -4632, and "SZ Shenzhen Futian Fuqiang Road red tree May 2025 R12S.jpg"
  (CC0). Starr-090702-2073, a tree in leaf with a few flowers, is about 1%. I kept it, as I kept every whole-tree photo
  I chose.
- **A rule changed to allow it.** Under the first `show` rule a red could not be measured. Its blossom band, 25° either
  side, reaches 15–28°, part of the 15–95° band left out for olive leaf, bark and dry grass, and the rule refused any
  colour whose band touched it at all.
  - Now those hues are never counted as blossom, and a colour is measured if at least half its band lies outside them
    (`show.photo.band_clear_min`). For this red, three quarters does.
  - Yellows, golds, oranges and orange-reds are still refused, as before. The jacaranda's band never touches those hues,
    and its share is unchanged.
  - The masks show why the cut matters. On Mt Warning the brown branches fall in the left-out band (painted orange), and
    the flowers count as blossom (magenta).
- **Evergreen** stays null. Only AusTraits says deciduous (Kooyman_2011, RadfordSmith_2024, Wenk_2025), and a deciduous
  row needs a second source.

### What else the tally shows

- **Trees named only to a genus.** The tally has 57,784 of them, 8.9% of the named trees. Each takes its genus row, so
  a genus row matters most where many trees are named no further:
  - Eucalyptus 15,464;
  - Callistemon 10,051;
  - Acer 6,799;
  - Fraxinus 4,798;
  - Cupressus 2,910;
  - Prunus 2,854;
  - Acacia 1,882;
  - Ulmus 1,419.

  That is why the deciduous genera matter. `acer`'s 6,799 now go bare in winter; the 6,217 ashes and elms named no
  further stay in leaf, because `fraxinus` and `ulmus` are null.
- **Cultivars fold into their species,** and some of them look unlike it. G's matching cuts a name to its binomial, so
  the table cannot tell them apart:
  - The claret ash (*Fraxinus angustifolia* subsp. *oxycarpa* 'Raywood') takes the narrow-leaved ash's row where its
    name reaches the species. Its autumn is claret, where the row's, from VicFlora's naturalised plants, is yellow. In the
    City of Melbourne, 51 of the 184 trees named to this species are named claret ashes.
  - **More often it does not reach the species.** "Fraxinus raywoodii" (Casey, Glen Eira, Hobsons Bay, Manningham,
    Port Phillip), "Fraxinus Raywood" (Brimbank, Geelong, Manningham, Wyndham, Yarra), "Fraxinus 'Raywood'" and "Claret
    Ash, Fraxinus 'Raywood'" all match the Atlas only to the genus (`names.csv`: "atlas: genus only"). So many of the
    4,798 trees named only "Fraxinus" are claret ashes.
  - That is for G: `names.csv` could send these spellings to *Fraxinus angustifolia* by hand. The Atlas already
    matches "Fraxinus oxycarpa 'raywoodii'" (Manningham) and "Fraxinus oxycarpa Raywoodii" (Brimbank) to that species,
    as a synonym. I have not changed G's file. Until it changes, it is one more reason the `fraxinus` genus row matters.
  - Most cherry plums on the street are purple-leaved cultivars, but the row's foliage is the species' green. In the City
    of Melbourne, 18 of its 21 *Prunus cerasifera* are 'Nigra' or 'Nigra Fastigiata'.
  - Callery pears are mostly named cultivars ('Chanticleer', 'Capital', 'Cleveland Select'), whose autumn colours
    differ a little.

  If T wants cultivars, the bake would have to keep the cultivar name, and the table would need rows keyed below the
  species. No allowed open source gives cultivar traits as data.
- **What still has no row** is 18,996 trees (2.9%), mostly hedging and garden genera: Photinia 1,741, Nerium 1,215,
  Alnus 1,091, Ligustrum 1,004, Hymenosporum 697, Eriobotrya 687, Cotoneaster 686, Metrosideros 676 and Thuja 664.
- **The next tier.** Species with 1,000 to 1,999 trees and no row of their own:
  - Corymbia eximia 1,855;
  - Acer rubrum 1,751;
  - Acer negundo 1,740;
  - Ulmus minor 1,728;
  - Eucalyptus pauciflora 1,640;
  - Eucalyptus ovata 1,571;
  - Hakea salicifolia 1,508;
  - Prunus serrulata 1,383;
  - Melaleuca nesophila 1,333;
  - Ulmus glabra 1,331;
  - Prunus × blireana 1,307;
  - Araucaria heterophylla 1,282;
  - Allocasuarina torulosa 1,240;
  - Cupressus sempervirens 1,218;
  - Nerium oleander 1,215;
  - Angophora hispida 1,103;
  - Acacia floribunda 1,078;
  - Quercus coccinea 1,040.

  Adding them is one line each in `species.json`, a fetch, and the passages read by hand. The flowering cherries and the
  blireana plum would bring blossom.
- **E. leucoxylon, Melbourne's second commonest tree (26,293).** Its `evergreen` is null, because AusTraits' CPBR_2002
  calls it deciduous (four records), against Myrtaceae's "mostly evergreen". T draws a null in leaf, so the picture is
  right. But the planted rule counts it as undecided: it is 21% of the eucalypts, and so the `eucalyptus` genus row,
  78.9% evergreen without it, stays null.
- **Unmatched spellings that cost a row's figures.** `build.py` reads the inventories only for counts, common names and
  measured heights, through species.json's spellings. So Port Phillip's 230 "Fraxinus raywoodii" give the narrow-leaved
  ash no heights. Reading the councils' spellings through `names.csv` would fix that. It would change the heights and
  common names of some existing rows, so I left it for a separate change.

### What changed in the scripts

- `fetch.py`
  - It reads the tally, and a new part, `planted`, fetches what the planted rule needs. For every species of a common
    genus that the City of Sydney or the tally names, it fetches Wikidata's foliage type (four queries of 150 names). For
    each with at least 20 trees (`tally.member_min_trees`), it also fetches the Flora of Australia's and VicFlora's pages,
    into `foa/member/` and `vicflora/member/`.
  - The Flora and VicFlora searches are now functions that the species, genus and planted parts share.
  - **Wikidata Query Service.** On 5 December the service was in outage mode and limited every client to one request a
    minute ("Aggressively rate-limiting to 1 req / min"). `fetch.py` now waits 61 seconds before each SPARQL query.
  - **Cached refusals.** A rate limit, a server error or a timeout is no longer kept as the answer: the cache fetches it
    again next time. Before, a 429 stayed in the cache, and `build.py` read it as "no data".
- `build.py`:
  - the tally, and genus rows weighed over both cities' councils;
  - `planted_members`, `decide_members` and `planted_cell` for the planted rule;
  - in `decide_evergreen`, the Urban Tree Database's genus row and, for a planted species with no row, its genus's
    passage;
  - `"second": "utd"` for a genus passage;
  - `photo_flower` for a flower colour from photographs, and the `show` band clipped, not refused;
  - VicFlora's abbreviated month ranges.
- `photos.py`: `"use": "flower"`, written to `measured_flower.json`.
- `rules.json`:
  - `tally` (the path, `genus_min_trees` 2,000 and `member_min_trees` 20);
  - `thresholds.planted_share` (0.9);
  - `flower_photo`;
  - `show.photo.band_clear_min` (0.5), with `about` texts saying why;
  - `deciduous_pool_genera`, now 22;
  - "yellowing" and "yellowish" in the autumn palette, and "silvery" with "white" in `bark_rules`.
- `cells.json`: 39 cells for the new rows, and `genus_Malus`.

## Third pass, 5 December 2026: semi-deciduous trees

The contract now has `semi`, as the second pass proposed it: `"evergreen": null, "bare": [], "semi": { "months": [...] }`.
It means the crown thins in those months but does not stand bare, and `autumn` is allowed on such a row. T chooses how
thin. A row has the key only where it earns it; `src.semi` says where its months come from.

### Which rows have `semi`

Four rows: two species and their genera. They hold 23,143 of the 652,283 named trees in Melbourne's tally (3.5%).

- **`ulmus-parvifolia`, the Chinese elm** (17,541 trees in Melbourne's ten, its eighth commonest tree). Both floras call
  the species semi-deciduous in its own description:
  - Flora of Australia: "Deciduous or (often in Australia) semi-deciduous tree", whose leaves "turn yellow and sometimes
    through to orange and red or purple tones in autumn/winter and variably fall, influenced by climate". It adds that
    the Flora of China reports the tree as deciduous, and that it is "± evergreen in milder/warmer climes".
  - VicFlora: "Semi-deciduous tree to 25 m tall".
- **`celtis-australis`, the nettle tree** (1,553). Neither flora's species page speaks of its leaf habit, and its other
  sources tie: AusTraits says evergreen (ABRS_1981, one record) and Wikidata says deciduous. Both floras' genus pages
  allow semi-deciduous: VicFlora's says "evergreen or deciduous (mostly semi-deciduous in Victoria)", Flora of
  Australia's "evergreen or semideciduous". `cells.json` quotes VicFlora's for the species, and its `src.evergreen`
  names the tied sources too.
- **`celtis`**, from its one species row, which holds 85% of the genus's trees.
- **`ulmus`**, by what is planted (below).

**The rule** (`build.py` `decide_evergreen`). A row is semi-deciduous where a flora's own sentence for the species says
so, or where a genus passage read by hand says so and no flora sentence for the species says evergreen or deciduous. So
a genus page cannot override a species' own description. A planted species without a row never borrows a semi-deciduous
genus passage. Without that guard, the Chinese hackberry (*C. sinensis*), which the Urban Tree Database and Wikidata call
deciduous and no flora describes, would have become semi-deciduous through the nettle tree's genus passage.

**Not semi.** AusTraits records "semi_deciduous" as a minority for some species: *Brachychiton acerifolius* (deciduous
3, semi-deciduous 1) and *B. populneus* (evergreen 3, semi-deciduous 1). The vote takes AusTraits' commonest value, as
before, so neither is semi. The flame tree stays null, because only AusTraits says deciduous; the kurrajong stays
evergreen.

### The months: June to August

- No allowed source gives the months a semi-deciduous tree thins. Flora of Australia puts the Chinese elm's colouring in
  "autumn/winter" and says its leaves "variably fall", without months.
- So `semi` takes the months a deciduous tree of the table stands bare, from the same evidence as `bare`
  (`build.py` `semi_cell`, which calls `bare_cell`):
  - the tree's own "No Live Leaves" annotations in NSW, Victoria and the ACT, where it has 15;
  - else those of the 22 deciduous genera pooled: **June to August**, from 28 annotations, 21 of them in those months.
- Neither tree has a "No Live Leaves" annotation of its own, so both take June to August.
- The Chinese elm's own six "Colored Leaves" annotations fall in June (3), July (2) and August (1), which fits.

### The Chinese elm's autumn

- **Colour.** Flora of Australia's "the leaves turn yellow and sometimes through to orange and red or purple tones in
  autumn/winter" gives yellow, `#d8b13a`. The autumn palette leaves out the words after "sometimes".
- **Months.** Its six annotations are too few for months of its own (`autumn_inat_min` is 15). So it takes the pooled
  genera's April to June, with Sydney May–June and Melbourne April–June, as every other row does.
  - That is a month or two before its own annotations. The pooled months are the planes' and the ashes'.
  - If T wants the elm later, a rule letting a tree's own few annotations shift the pooled window would be the place.
    I have not written one.
- **The nettle tree** has no autumn colour in an allowed source.
- **`ulmus`** now has autumn yellow too. Its three species rows (English elm, Dutch elm and Chinese elm) all give yellow
  with the pooled months, and a genus row takes what its species rows share.

### The genus `ulmus`

- **What is planted.** Of the 28,321 elms named to a species in the City of Sydney and Melbourne's ten:
  - 36.4% are of species decided deciduous: *U. procera* 5,046, *U. × hollandica* 2,179, *U. minor* 1,728 and
    *U. glabra* 1,349;
  - 63.6% are the semi-deciduous Chinese elm, 18,016.
- **The rule.** `planted_cell` now has a third outcome. Where neither deciduous nor evergreen reaches the 90%
  `planted_share`, but deciduous and semi-deciduous together do, and some are semi-deciduous, the genus is semi:
  `evergreen` null, `bare` empty, and `semi` with the pooled months.
  - Its `src.evergreen` begins "Semi-deciduous by what is planted" and gives both shares. The test holds it, like the
    other planted outcomes, to the threshold.
  - For `ulmus` the two together are 100%.
- **Why `semi`, not deciduous or null:**
  - **Not deciduous.** Two thirds of the elms keep part of their crown, so the genus does not stand bare.
  - **Not null.** Null draws a full crown all year, and no elm keeps a full crown in July: a third are bare and two
    thirds thin. `semi` is the one statement true of every planted elm: each loses at least part of its crown in those
    months.
- **What it costs.** The 1,419 trees named only "Ulmus" draw as thinning, not bare, and so do the field and wych elms,
  which have no row of their own and fall to the genus:
  - *U. minor* 1,728 and *U. glabra* 1,331 are in the next tier of species to add;
  - with rows of their own, they would stand bare.

### What changed

- **The table.** Against c4538a3's table, only four rows changed:
  - `ulmus-parvifolia` and `celtis-australis` gained `semi`;
  - `ulmus` and `celtis` gained `semi`;
  - `ulmus-parvifolia` and `ulmus` gained `autumn`.

  Each changed row's `src.evergreen` now says why it is null. Every other row's values are unchanged. Of Melbourne's
  652,283 named trees, the share whose row has an autumn colour rose from 13.5% to 16.9%, the Chinese elms.
- **`build.py`:**
  - `decide_evergreen` returns `"semi"`, and the guard above;
  - `semi_cell` and `with_semi`;
  - autumn for semi rows;
  - genus rows take `semi` from their species rows, or by what is planted;
  - the report counts `semi`;
  - the table's `about` names the field.
- **`cells.json`:**
  - the nettle tree's genus passage (`"value": "semi"`);
  - the Chinese elm's autumn passage.
- **`tests/trait-table.test.ts`.** A new test holds `semi`:
  - months 1 to 12, for each city too where present;
  - nothing in it but `months` and `cities`;
  - `evergreen` null and `bare` empty;
  - its `src.semi`, and no `src.semi` without it;
  - the Chinese elm and `ulmus` among the rows that have it.

  Autumn may now sit on a semi row, and the planted test reads the semi outcome.

## Fourth pass, 5 December 2026: Sydney's bush and the City of Sydney's trees

The orchestrating session added two tallies (779b3a1), and this pass gives rows to what they weigh most:

- `docs/natural-world/sydney-bush-taxa.csv`: the 205 taxa in the pools from which Sydney's bush trees draw a likely
  species, with the hectares of bush each is weighted over, 264,848 ha in all;
- `docs/natural-world/sydney-tree-taxa.csv`: the City of Sydney's trees by accepted name, 335 taxa over 49,543 trees.

The page finds a row by the tree's name when it loads, so the new rows reach both cities without a rebake.

### Coverage, before and after

Counted as in the second pass: a taxon has its own row when its key is a row, and otherwise falls to its genus's row, or
has none. "Before" is the table at 779b3a1 (100 species, 68 genera); "after" is this one (153 species, 81 genera).

**Sydney's bush, by hectares (264,848 ha):**

| | Own row | Genus row | No row |
|---|--:|--:|--:|
| Before | 39,966 (15.1%) | 204,642 (77.3%) | 20,241 (7.6%) |
| After | 237,092 (89.5%) | 26,078 (9.8%) | 1,679 (0.6%) |

**The City of Sydney, by trees (49,543):**

| | Own row | Genus row | No row |
|---|--:|--:|--:|
| Before | 43,176 (87.1%) | 4,259 (8.6%) | 2,108 (4.3%) |
| After | 47,341 (95.6%) | 1,167 (2.4%) | 1,035 (2.1%) |

The share of each tally's weight whose row, its own or else its genus's, fills each column:

| Column | Bush before | Bush after | City of Sydney before | City of Sydney after |
|---|--:|--:|--:|--:|
| evergreen decided, either way | 37.8% | 92.5% | 88.3% | 90.5% |
| of which deciduous | 0% | 0% | 26.8% | 26.7% |
| flower | 19.3% | 85.8% | 49.8% | 54.4% |
| flower.show | 0% | 0% | 3.7% | 3.8% |
| autumn | 0% | 0% | 19.2% | 18.9% |
| form | 84.3% | 84.9% | 31.1% | 31.6% |
| bark | 19.7% | 78.5% | 40.6% | 42.9% |
| foliage | 9.8% | 74.5% | 26.4% | 28.9% |
| height | 92.3% | 96.9% | 95.7% | 97.9% |

- **The share of the pools' weight with its own row** is now 89.5%, from 15.1%.
- **Form in the bush** barely moves because `eucalyptus`, `corymbia` and `angophora` already gave the gums' `open`. It is
  the eucalypt species' own rows that now carry bark, foliage and flower.
- **Melbourne, by the way.** Of the 652,283 named trees in Melbourne's tally, 87.8% now have their own row (from 86.2%),
  9.6% fall to a genus row (10.9%) and 2.7% have none (2.9%). `flower.show` rose from 0.9% to 2.2%: the red-flowering
  gum, *Corymbia ficifolia* (8,795 trees), is now `mass` (below). The other columns rose by less than one point.

### The new rows

- **24 species from the bush**, every taxon weighted over 2,000 ha or more that had no row, with its hectares:
  *Eucalyptus piperita* 31,596; *Corymbia gummifera* 26,708; *Eucalyptus racemosa* 13,071; *Angophora bakeri* 10,893;
  *Syncarpia glomulifera* 10,803; *Eucalyptus tereticornis* 10,290; *E. fibrosa* 10,136; *E. sieberi* 8,109;
  *E. moluccana* 8,017; *E. crebra* 7,660; *E. globoidea* 7,006; *E. eugenioides* 5,766; *E. agglomerata* 5,341;
  *E. sparsifolia* 5,214; *Banksia serrata* 4,988; *E. pilularis* 4,732; *Allocasuarina torulosa* 4,018;
  *E. stricta* 3,747; *Ceratopetalum gummiferum* 3,544; *Angophora floribunda* 3,201; *Corymbia eximia* 2,917;
  *E. consideniana* 2,494; *E. oblonga* 2,223; *E. amplifolia* 2,083.
- **29 species from the City of Sydney**, every taxon with 60 trees or more there that had no row and is not among the
  24, with its trees: *Agathis robusta* 185; *Ficus benjamina* 178; *Stenocarpus sinuatus* 159; *Syzygium luehmannii*
  159; *Harpullia pendula* 153; *Archontophoenix cunninghamiana* 149; *Syzygium paniculatum* 148; *Brachychiton
  discolor* 142; *Harpephyllum caffrum* 134; *Elaeocarpus eumundi* 129; *Eucalyptus grandis* 125; *Populus nigra* 122;
  *Libidibia ferrea* 120; *Buckinghamia celsissima* 114; *Celtis occidentalis* 113; *Populus deltoides* 107; *Araucaria
  cunninghamii* 101; *Melaleuca bracteata* 90; *Acer buergerianum* 86; *Koelreuteria bipinnata* 86; *Acacia binervia*
  80; *Syagrus romanzoffiana* 78; *Hymenosporum flavum* 75; *Acacia decurrens* 71; *Castanospermum australe* 68;
  *Leptospermum petersonii* 67; *Ficus obliqua* 66; *Archontophoenix alexandrae* 65; *Hibiscus tiliaceus* 61.
- **Both tallies.** Five of the 24 bush species also have 60 trees or more in the City of Sydney (*Corymbia eximia* 182,
  *Angophora floribunda* 179, *E. tereticornis* 154, *E. crebra* 129, *Syncarpia glomulifera* 98), and five of the 29
  are also in the bush pools, under 2,000 ha (*Acacia decurrens* 1,745, *A. binervia* 822, and three under 2 ha).
- **13 genera.**
  - Four from the bush, every genus whose taxa there carry 1,000 ha or more and that had no row (`rules.json`
    `bush.genus_min_ha`): Avicennia, Ceratopetalum, Notelaea and Syncarpia. The other eight such genera (Acacia,
    Allocasuarina, Angophora, Banksia, Casuarina, Corymbia, Eucalyptus and Tristaniopsis) already had rows.
  - Nine because a species of theirs now has a row: Buckinghamia, Castanospermum, Harpephyllum, Harpullia, Hibiscus,
    Hymenosporum, Libidibia, Stenocarpus and Syagrus. The test that every species row has a genus row asked for them.
    None is common by the councils' measure, and each `src.name` says so.
- **`species.json`** gives each new species `bush_ha`, `cos_trees` or both. Its aliases are the spellings `names.csv`
  matches exactly as synonyms (the City of Sydney's *Caesalpinia ferrea* and *Harpulia pendula*, for two).

### How the new rows were filled

What the new rows hold:

| Column | 24 bush rows | 29 City of Sydney rows |
|---|--:|--:|
| common | 23 | 29 |
| form | 20 | 8 |
| evergreen decided | 24 | 22 |
| flower | 22 | 16 |
| bark | 19 | 7 |
| foliage | 20 | 6 |
| height | 23 | 29 |
| autumn | 0 | 0 |

The City of Sydney's rows fill less because they are mostly street trees from Queensland and overseas, which the floras
describe briefly or not at all. Four of them are deciduous (the two poplars, the hackberry and the trident maple), and
none has an autumn colour: no allowed text gives one, and I did not measure one from photographs as the first pass did
for six species. That is left for a later pass.

- **The bush rows** fill well, as the request expected. The two floras describe these trees, and 63 new cells in
  `cells.json` quote their bark, crown, leaf colour and flowers (95 new cells in 39 new rows in all; 301 cells in 129
  rows now).
  - Bark: the stringybarks (*E. globoidea*, *eugenioides*, *agglomerata*, *sparsifolia*) are `stringy`, the ironbark
    *E. crebra* is `ironbark`, the box *E. moluccana* `fibrous`, the bloodwood and *C. eximia* `furrowed-brown`, *E.
    sieberi* `rough-dark`.
  - Foliage: from the flora's crown or leaf colour, as for the first rows ("Crown usually blue-green" for *E.
    agglomerata*; "a green crown of narrow leaves" for *E. sparsifolia*, from its Diagnostic Features).
  - Form: *Allocasuarina torulosa* is `weeping` ("Branchlets drooping"); *Angophora floribunda* `spreading`, from
    VicFlora; *E. stricta*, a mallee, is `shrub` (below).
- **A flora page that defers to its subspecies.** Flora of Australia's pages for *Angophora bakeri*, *E. piperita*, *E.
  tereticornis*, *E. fibrosa* and *E. amplifolia* say "see subspecies profiles" for part or all of the description.
  `fetch.py` now fetches the autonym's page too (*E. piperita* subsp. *piperita*, and so on), and `build.py` keeps it
  beside the species' own as `subsp_<key>`. A cell quoting it says `"of": "subsp_<key>"`. A page that only says "See …"
  is still replaced by the page it points to, as before.
- **No page in either flora**: *Syncarpia glomulifera*, *Ceratopetalum gummiferum* and *E. oblonga* among the bush
  trees; *Syzygium luehmannii*, *S. paniculatum*, *Brachychiton discolor*, *Harpephyllum caffrum*, *Elaeocarpus eumundi*,
  *Libidibia ferrea*, *Populus deltoides*, *Melaleuca bracteata*, *Acer buergerianum* and *Koelreuteria bipinnata* among
  the City of Sydney's. Their cells come from AusTraits, Wikidata, the Urban Tree Database, iNaturalist and the genus or
  family pages. Flora of Australia's pages for *Araucaria cunninghamii* and *Castanospermum australe* have no
  description, and *Leptospermum petersonii* has a VicFlora page only.
- ***E. oblonga*** has no common name and no height: Wikidata has no English name for it, AusTraits holds no record of
  it, and no council plants it. Its `evergreen` is Myrtaceae's "mostly evergreen", as for the second pass's myrtles. The
  bush tally calls it "Stringybark", from BioNet; I did not add a rule to take common names from the tally for one row.
- **Undecided.** Seven new species have no decided `evergreen`, because fewer than two allowed sources speak to it, or
  none: *Harpephyllum caffrum*, *Libidibia ferrea*, *Hymenosporum flavum*, *Koelreuteria bipinnata*, *Brachychiton
  discolor* (only AusTraits, deciduous) and the two palms, *Archontophoenix cunninghamiana* and *A. alexandrae*. Flora
  of Australia says the native frangipani is "sometimes deciduous", which no longer counts as a vote (below). No
  allowed source calls the two palms evergreen, so they and `archontophoenix` draw in leaf all year, as any null row
  does. A rule that a `palm` is evergreen would decide them; it would be an inference, not a source, so I have not
  written it.

### Mass blossom in the bush (item 3)

No allowed source supports `mass` for a tree of the bush, so none has `show`.

- **The flora text.** I searched every flora passage of the bush rows and their genera for `rules.json`'s `show.words`
  ("profusion", "profuse", "massed", "covering the crown", "while leafless"). Two passages match, neither of a bush tree:
  the golden wattle's, already `mass`, and the red-flowering gum's Uses, "because of its massed colourful flowers". The
  red-flowering gum, a planted tree in both cities, is now `mass` (a new cell in `cells.json`).
- ***Angophora floribunda*.** Its Etymology says "profusely flowering". I did not use it: an etymology says what a name
  means, not how the tree flowers.
- **The wattles, the banksia and the bloodwoods.** The floras give their flowers as white, cream or yellow: *Corymbia
  gummifera* "Flowers creamy white", *Banksia serrata* "creamy grey", the two wattles pale yellow and golden.
  `rules.json` measures `show` from photographs only for a saturated colour whose band lies mostly outside 15–95°: white
  and cream cannot be told from cloud and pale bark, and yellow and orange from olive leaves, bark and dry grass. So it
  never measures these. Their `flower` is filled, with no `show`.
- **The waratah and the tea-trees.** The waratah is not in the bush pools, and no tea-tree is weighted there. The City
  of Sydney's lemon-scented tea-tree flowers white.
- **Christmas bush, *Ceratopetalum gummiferum*.** Its flower is pink, from AusTraits (one record), in October to
  December, from iNaturalist. Commons has no three photographs of the whole tree in flower that I could measure. Its
  close-ups show white petals in October and a pink-red calyx by January, so the AusTraits pink is likely the calyx after
  flowering. To check by eye. `ceratopetalum` takes the same flower from it (its row covers 73% of the genus's hectares),
  so the coachwood, *C. apetalum* (1,336 ha), flowers pink too.

**For T: the bush will fleck far more.** With flowers on 85.8% of the bush's weight, against 19.3% before, the share of
the bush in flower in each month (by hectares, own row else genus row, Sydney's months) becomes:

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Before | 6% | 6% | 5% | 1% | 5% | 0% | 1% | 1% | 1% | 12% | 12% | 17% |
| After | 49% | 52% | 25% | 32% | 25% | 7% | 11% | 11% | 26% | 32% | 46% | 55% |

All of it is white, cream or yellow, and none is `mass`, so it draws as flecks up close. F's note says December's
sandstone bush already reads pale at middle zoom from the angophoras' flecks. If half the bush flecks in summer, how
dense `some` is drawn at middle zoom matters more than it did.

### Rules changed

- **Bush genera** (`rules.json` `bush`). A genus whose taxa carry 1,000 ha or more in the bush tally has a row. A genus
  row's species rows must cover half of each measure by which the genus is common: its trees in the councils, its
  hectares in the bush, or both. `src.evergreen` and the other cells' sources give both shares where both apply.
- **Every species row's genus has a row**, measured by its trees in the councils (`build.py` `build`, and `fetch.py`
  `common_genera`, which fetches for the same genera).
- **Council spellings.** Two changes in how `build.py` counts the councils' trees (their numbers, measured heights and
  common names):
  - A spelling `species.json` does not know is now read through G's `names.csv`, as the planted rule already read it.
    So the City of Sydney's "Acer Buergeranum" (86 trees), "Syagrus romanzoffianum" (78) and "Gleditsia trican
    Sunburst" (86) count to their rows; before, the build left them unmatched, though the page matched them.
  - A spelling that names a species row counts to that row's genus, not the genus spelled: the City of Sydney's
    *Harpulia pendula* to Harpullia, *Caesalpinia ferrea* to Libidibia, and *Cupressus macrocarpa* to Hesperocyparis.
    Before, Harpullia's row counted 15 trees against its species' 168.
- **"Sometimes deciduous" is not a vote.** `decide_evergreen` no longer reads "sometimes", "occasionally" or "rarely
  deciduous" as deciduous.
- **Mallee.** `form_rules` maps "mallee" to `shrub`, for *E. stricta*'s "Mallee to 7 m high".
- **A genus's form when its species differ.** Where the species rows do not all share one form, a genus in
  `form_by_genus` takes the contract's word for it, as each species row does that the flora calls a tree. So
  `eucalyptus` keeps `open` now that two mallees have rows.
- **AusTraits for a genus with species rows.** The rule that decides a genus's `evergreen` where every species AusTraits
  holds agrees now applies also where the genus has species rows, if none of them is deciduous or semi-deciduous. It
  kept `araucaria` evergreen once the hoop pine had a row, and gave `livistona` evergreen.
- **Celtis** joins `deciduous_pool_genera`, since *Celtis occidentalis* is deciduous. The pooled bare and autumn months
  are unchanged; two April counts rose by one or two.

### What changed in the earlier rows

Against 779b3a1's table, these earlier rows changed values:

- `corymbia-ficifolia` gained `show: mass` (above).
- `livistona` gained evergreen, by the AusTraits rule; `araucaria` kept its evergreen by the same rule.
- `agathis` gained bark, `smooth-grey`, from the Queensland kauri's row, and `archontophoenix` gained foliage, dark
  green, from its two palms' rows.
- Heights, from the councils' spellings now read: `cupressus` 7 to 6 m, and `hesperocyparis` gained one, 12 m, as the
  councils' *Cupressus macrocarpa* now counts to Hesperocyparis; `ficus-microcarpa` 16 to 15, `platanus-orientalis` 11
  to 10, `livistona-australis` 8 to 7, `olea-europaea` 3 to 4 and `gleditsia-triacanthos` 5 to 6, from the trees
  `names.csv` matches.
- **What new species rows cost their genus rows.** A genus row takes a value only where its species rows share it, so a
  new species row that differs, or is undecided, empties the cell:
  - `koelreuteria` lost deciduous, its bare months and its autumn. *K. bipinnata* is undecided (only Wikidata speaks),
    and what is planted is 88.2% deciduous, under the 90% the rule asks. This touches only the trees that fall to the
    genus row: those named only to the genus, and species with no row, such as *K. elegans* (56 in the City of Sydney).
    The golden rain tree keeps its own row.
  - `angophora` lost `spreading`, its flower and its bark: *A. bakeri*'s and *A. floribunda*'s are not *A. costata*'s.
    It is now `open`, by `form_by_genus`.
  - `banksia` lost its foliage, `celtis` its bark, and `elaeocarpus` its form, flower and foliage.

### What else the tallies show

- **Still no row in the bush** (1,679 ha, 0.6%): trees whose genera carry under 1,000 ha there: *Doryphora
  sassafras* 821, *Clerodendrum tomentosum* 316, *Alphitonia excelsa* 177, *Toona ciliata* 122 and 38 smaller.
- **Falling to a genus row in the bush** (26,078 ha, 9.8%): *Acacia parramattensis* 1,842, *Notelaea longifolia* 1,759,
  *E. deanei* 1,726, *E. luehmanniana* 1,542, *E. haemastoma* 1,434, *Ceratopetalum apetalum* 1,336, *Angophora
  hispida* 1,127, *Avicennia marina* 1,120, *E. paniculata* 1,077 and 92 smaller. A next tier at 1,000 ha would take
  the first nine.
- **The City of Sydney.** With no row (1,035 trees): *Plumeria acutifolia* 54, *Murraya paniculata* 54, *Podocarpus elatus* 51,
  *Cinnamomum camphora* 49, *Auranticarpa rhombifolia* 49, *Butia capitata* 48 and smaller. Falling to a genus row
  (1,167): *Syzygium australe* 58, *Koelreuteria elegans* 56, *Acer negundo* 52, *Celtis sinensis* 47 and smaller.
- **Form is the City of Sydney's weakest column** (31.6%). The floras rarely give a planted exotic's crown. The City's
  own species list would fill it, but it is ShareAlike (see "What the City of Sydney's species list would add").
- **`avicennia`** is empty: AusTraits holds one species of it, fewer than the all-agree rule needs, and `cells.json`
  has no genus passage for it. The grey mangrove's 1,120 ha draw with no traits; a row for *Avicennia marina* is the
  way to give them some.

### What changed in the scripts

- **`build.py`**: `load_bush` and `bush_ha`; genus rows weighed by trees, hectares or both; genus rows for every species
  row's genus; council spellings read through `names.csv` and counted to their species' genus (`GENUS_BY_KEY`); a later
  cache's failed response no longer hides an earlier cache's good one; the subspecies page kept beside the
  species'; "sometimes deciduous" not a vote; the `form_by_genus` fallback and the wider AusTraits rule for genus rows;
  `src.name` for the two tallies; a genus row with one species row says "Its one species row has it".
- **`fetch.py`**: `bush_genera`, and `common_genera` with the bush's genera and every species row's; the autonym fetched
  where a species page defers to its subspecies.
- **`rules.json`**: `bush`; Celtis in `deciduous_pool_genera`; the mallee rule; `genus_cover`'s note on hectares.
- **`species.json`**: the 53 species, with `bush_ha` and `cos_trees`.
- **`cells.json`**: 95 cells for the new rows, and the red-flowering gum's `show`.
- **`tests/trait-table.test.ts`**: 153 species; a row for every bush taxon of 2,000 ha and every bush genus of 1,000 ha;
  a row for every City of Sydney taxon of 60 trees.

## Column by column

The counts in each heading are species rows out of 153, then genus rows out of 81. The notes under a heading describe
the first 78 species and 59 genera where they give a breakdown by source, unless they say otherwise; "Second pass" above
describes the 22 species and 9 genera it added, and "Fourth pass" the 53 species and 13 genera.

### name and key

- **Filled.** All 153 species rows. Each species name is the accepted one under both the APC, through the ALA's name
  matching, and WCVP 16, and `src.name` shows each council spelling and the match it made. So the councils' *Platanus
  acerifolia* is *P. × hispanica*, *Acmena smithii* is *Syzygium smithii* and *Sapium sebiferum* is *Triadica sebifera*.
- **Keys.** Keys follow the contract, and they are the scheme that G's `trait_key()` uses (`platanus-x-hispanica`).

### common: 152 species, 60 genera

- **How a species gets its common name.** `build.py` applies these rules in order:
  1. Flora of Australia's name, where one of the councils uses it too.
  2. Otherwise Wikidata's, where a council uses it.
  3. Otherwise Flora of Australia's first name.
  4. Otherwise the councils' name, if it covers at least half their trees.
  5. Otherwise Wikidata's first name.
- **Where the names come from.** Of the first 78, 58 come from Flora of Australia and 17 from Wikidata. 8 come from the
  councils alone: Kurrajong, Blueberry ash, Broad leaf paperbark, Evergreen ash, Snow-in-summer, Prickly paperbark, Lemon
  scented myrtle and Lilly pilly. Five of the 22 new rows also take the councils' name: Willow bottlebrush, Willow
  myrtle, Manchurian pear, Silver birch and English ash.
- **Genus rows.** Wikidata's English taxon common name (P1843) supplies 60. The other 21 are null because Wikidata has
  none in English: Agonis, Angophora, Avicennia, Backhousia, Brachychiton, Buckinghamia, Bursaria, Castanospermum,
  Celtis, Ceratopetalum, Geijera, Glochidion, Harpephyllum, Hesperocyparis, Kunzea, Libidibia, Liquidambar, Myoporum,
  Myrsine, Notelaea and Stenocarpus. For 20 genera Wikidata's English name is the genus itself ("Acacia", "Harpullia").
- **Check by eye.** Whether "Broad leaf paperbark" and "Lilly pilly" are the names the page should show.

### form: 77 species, 23 genera

- **How it is read.** The habit sentence of Flora of Australia (35) or VicFlora (14) is mapped through `rules.json`
  `form_rules` ('spreading', 'broad-crowned', 'drooping', 'pendulous', 'rounded', 'palm', 'whorled', 'conical', 'shrub'
  and so on).
- **Eucalypts.** A eucalypt, corymbia or angophora that the flora calls a tree takes `open`, the contract's own word for
  a gum. That comes from `form_by_genus`, unless the text gives a form word of its own.
- **Values.** open 19, spreading 12, shrub 9, weeping 4, palm 3, round 2.
- **Shrub is my rule.** It applies only when the habit sentence names a shrub first ("Shrub or small tree") and the usual
  maximum is 10 m or less. That covers Bursaria spinosa, Acacia pycnantha, Myoporum insulare, Elaeocarpus reticulatus,
  Melaleuca linariifolia and M. styphelioides. Glochidion ferdinandi and Banksia marginata fail it and are left null.
- **Nulls: 51 species.** The floras give no crown word for them, mostly the street trees from overseas and from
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

### evergreen, bare and semi: 137 species decided (105 evergreen, 32 deciduous), 65 genera; 2 species and 2 genera semi

- **How it is decided.** Each source votes:
  - a Flora of Australia or VicFlora species sentence (weight 2);
  - a genus or family sentence (weight 1);
  - AusTraits `leaf_phenology` (1);
  - Wikidata foliage type, P10906 (1);
  - the Urban Tree Database's tree type (1). Since the second pass, where the database has no row for the species, its row
    for the genus counts instead ("Pyrus spp."). It has such rows for five genera only: Lagerstroemia, Malus, Morus,
    Prunus and Pyrus.
- **When a tree counts as deciduous.** The deciduous weight must be greater than the evergreen weight, and at least two
  different sources must say deciduous. So every deciduous row is checked against a second source, and its `src.evergreen`
  names them all with the weights.
- **The London plane.** AusTraits calls it evergreen (ABRS_1981, one record). It is outvoted 4 to 1, and the `src` says so.
- **Nulls: 9 species.**
  - Ties or a single source:
    - Eucalyptus leucoxylon: AusTraits CPBR_2002 says deciduous, against Myrtaceae's "mostly evergreen".
    - Celtis australis: AusTraits says evergreen, Wikidata says deciduous. Since the third pass it has `semi`, from its
      genus pages.
    - Brachychiton acerifolius and Grevillea robusta: only AusTraits says deciduous.
    - Flindersia australis: AusTraits says deciduous, against the genus text's "Trees, evergreen".
  - Semi-deciduous: Ulmus parvifolia ("Deciduous or (often in Australia) semi-deciduous"). Since the third pass it has
    `semi`.
  - No source at all: Livistona australis, Fraxinus griffithii and, since the second pass, Hesperocyparis macrocarpa.

  A null evergreen has `bare: []`, and T's shader draws it in leaf all year.
- **Genus rows.** 11 are null. Since the second pass a genus the species rows leave null is weighed by what is planted
  (see "Second pass"), and these are the ones that weighing still leaves null:
  - Fraxinus, Ulmus and Celtis: their species differ, or some are undecided. Ulmus and Celtis have `semi` since the
    third pass;
  - Brachychiton, Flindersia, Grevillea and Eucalyptus: a species row that holds much of the genus is null;
  - Archontophoenix, Livistona, Cupressus and Hesperocyparis: no source decides most of what is planted.

  Acer, Quercus, Pinus, Cedrus and Tilia, null in the first version, are now decided, and Malus is new and deciduous.
- **Bare months.** No species has the 15 "No Live Leaves" annotations of its own that `rules.json` asks for, so 27 of the 28
  deciduous species take months pooled over the 22 deciduous genera (18 in the first version; the second pass added
  Betula, Malus, Prunus and Tilia). The pool is iNaturalist's annotated observations in New South Wales, Victoria and the
  ACT, smoothed 1-2-1 and kept where at least half the peak: **June to August**, as before. It rests on only 28
  annotations, 21 of them in June to August (Jun 5, Jul 9, Aug 7).
- **Jacaranda.** Its bare month is **September**, from Flora of Australia's "deciduous in early spring" and
  `rules.json`'s seasons.

### flower: 95 species, 24 genera

- **Months.** Months come from the first of these that has them:
  - iNaturalist's "Flowers" annotations in NSW, Victoria and the ACT, where there are 25 or more (37 species), smoothed
    and kept at half the peak;
  - otherwise VicFlora's or Flora of Australia's flowering months (14);
  - otherwise AusTraits `flowering_time` (6).
- **Colour.** The colour word is the first one the flora names, mapped through `rules.json`'s flower palette: "white"
  becomes `#f4f1e8`, "blue-purple" `#7d6cc2`, and so on. AusTraits' `flower_colour` class is used where no flora text
  gives a word.
- **Cities.** Bursaria spinosa is the only species whose cities differ: Sydney January to March, Melbourne December to
  February. The cities split only when:
  - each has at least 100 flowering annotations;
  - the two windows differ;
  - and the count-weighted mean months are at least half a month apart.
- **Nulls: 43 species.** 34 of the first 78, and 9 of the 22 new rows:
  - the honey locust, whose flowers both floras call greenish or yellowish-green (`rules.json` maps a green flower to
    null);
  - the Manchurian pear, whose white blossom no allowed text gives (neither flora describes it, and AusTraits has no
    record);
  - the narrow-leaved and English ashes, the English oak, the silver birch, the Norway maple, the Monterey pine and the
    Monterey cypress, for which no allowed source gives a flower colour.

  Of the first 78:
  - 32 had no allowed source for a colour or for the months. Several of these have showy flowers:
    - Melaleuca quinquenervia, Magnolia grandiflora, Koelreuteria paniculata and Pyrus calleryana have iNaturalist
      months, but no allowed text gives their colour.
    - The Illawarra flame tree was one of these until the second pass, which measured its red from photographs at the
      orchestrating session's request (see "Second pass"). The same rule could measure the golden rain tree's yellow. It cannot
      measure the others: their flowers are white or cream, under the saturation the rule needs.
  - 2 have a colour but no months: Phoenix canariensis and Pistacia chinensis.
  - Allocasuarina littoralis is null because the flowers do not show from a distance (Casuarinaceae: no petals).
- **Wikidata.** I queried its flower colour (P2827). Only 6 of the 78 species have one, and none would fill a null
  (Pyrus calleryana's gives two colours), so it is not used.
- **Check by eye:**
  - The cherry plum flowers **October to December** in the table, from VicFlora's "Flowers Oct.–Dec.". iNaturalist has
    only 16 annotations for it, under the 25 the rule needs, and they fall in August (6) and September (9). The planted
    purple-leaved forms may flower earlier than the naturalised plants VicFlora describes. The `prunus` genus row takes
    the same months.
  - The olive's VicFlora "Flowers spring and summer" gives six months.
  - "First colour named" gives white for Melia azedarach (the text says "white to lilac") and for Lagerstroemia indica
    (planted cultivars run pink to purple).
  - It also gives white for E. sideroxylon and E. leucoxylon, which are often planted in pink forms.
  - Some windows are long or have a gap, from thin or bimodal counts:
    - long: Flindersia australis Aug–Feb (AusTraits, two records); E. sideroxylon Apr–Nov; E. leucoxylon Apr–Oct;
    - with a gap: E. punctata Dec–Mar and May; Syzygium floribundum Sep, Oct and Dec.

### flower.show: added 5 December 2026

The contract now lets `flower` carry `show`: `"mass"` where the blossom colours the whole crown from a distance, `"some"`
otherwise, and nothing where no source says. Only a `mass` is drawn as a crown of its flower's colour. The cell follows
the table's rule: a value only where an allowed source supports it, through a mapping written once in `rules.json`.

- **From a flora's words.** A passage quoted in `cells.json` whose words `rules.json` `show.words` maps to `mass`:
  "profusion", "profuse", "massed", "covering the crown", "while leafless". I searched every cached species, genus and
  family text for these words, and for "showy", "conspicuous", "masses", "abundant", "spectacular" and "leafless". I did
  not map the latter: where they occur they describe a flower, an inflorescence or a leafless twig, not a crown.
  One passage qualifies: Acacia pycnantha, Flora of Australia's Uses, "its profusion of strongly perfumed, golden
  flower-heads".
- **From photographs.** `rules.json` `show.photo`. For photographs of the whole tree in flower, under CC0 or CC BY by
  their own file pages, each looked at and cropped to the crown:
  - a pixel is leaf if green (hue 70–170°) and blossom if within 25° of the row's own flower colour, both with saturation
    at least 0.2 and value at least 0.25;
  - a photograph's share is blossom over blossom plus leaf, and the row is `mass` when the median share of at least three
    photographs is at least 50% (the blossom covers at least as much of the crown as the leaves do), else `some`.
  - Only a flower colour of saturation 0.3 or more is measured. White and cream flowers cannot be told from cloud, glare
    and pale bark in a photograph, so the white-flowered gums, and every other white or cream row, are left without
    `show` rather than measured badly.
  - Nor is a colour whose blossom band reaches the hues 15–95° (orange, gold, yellow, olive), and so neither is an
    orange-red.
  - Two rules changed after I looked at painted masks (blossom magenta, leaf green), and `rules.json` records both:
    - I first set the blossom floors at saturation 0.3 and value 0.35, against 0.15 for leaf. The first jacaranda masks
      showed pale petals left out where equally pale leaves counted, so leaf and blossom now take the same floors.
    - The silky oak masks showed a golden flower's band taking in olive leaves, brown bark and dry grass. Stricter floors
      cleared the blossom, but then dropped the olive leaves from both classes and inflated the share. So the 15–95° rule
      was added, and the silky oak is not measured.
  - The jacaranda masks show that the blossom band takes in no sky.

- **Which rows are `mass`: three.**
  - Acacia pycnantha (golden wattle), from Flora of Australia's "profusion of … golden flower-heads".
  - Jacaranda mimosifolia, measured: the median blossom share is 96% over five photographs (77% to 100%). Three are
    Forest and Kim Starr's on Maui (CC BY 3.0 US). The others are "Gulargambone Jacaranda Avenue.JPG" (Mattinbgn,
    CC BY 3.0) and "Jacarandas en flor junto a la cancha de futbol de la UAA.jpg" (Nyctalog, CC BY 4.0), each cropped to
    the jacarandas' crowns.
  - The `jacaranda` genus row, which takes the flower and its `show` from its one species.
- **Which rows are `some`: none.** No rule maps words to `some`, and the one species measured is `mass`.
- **Every other flowering row has no `show`**, 41 species and 15 genera. The river red gum and the other white-flowered
  gums are among them, so T draws them with flecks.
- **Photographs looked at and not used:**
  - jacaranda: a tree a speck on a hillside (Starr-100602-6729), and "A blooming Jacranda … IIT Kanpur", whose tree has
    pink flowers;
  - silky oak: I queued nine candidates whose titles show the tree in flower. The first four were measured: "Grevillea robusta flowering in Gan
    Shmuel01.jpg", "Grevillea robusta flowering 05.jpg", "Grevillea robusta Australia.jpg" and "Grevillea robusta
    kz02.jpg". Their masks showed the golden band taking in olive leaves, brown bark and dry grass, which is why the rule
    now leaves yellow and orange out. The other five, and the silver and black wattle candidates (six and four), were
    dropped for the same reason before they were measured.
- **Expected, and not sourced:**
  - Illawarra flame tree: now `mass`, measured in the second pass (see "Second pass"), after its flower colour was measured from
    photographs and the band rule above was eased for reds.
  - Callery pear (Pyrus calleryana): its `flower` is null, because no allowed text gives a colour, so there is nothing for
    `show` to sit on; and its white could not be measured.
  - Wattles other than golden wattle (A. dealbata, A. mearnsii, A. retinodes, A. implexa, A. melanoxylon): no flora
    words, and yellow or cream, so not measurable.
  - Silky oak (Grevillea robusta): no flora words, and golden-orange, so not measurable.
  - Crepe myrtle (Lagerstroemia indica): no flora words for the crown ("Petals showy" is the genus's word for a flower),
    and its colour in the table is white, the first colour its flora names, so not measurable.
  - Flowering plums and cherries: since the second pass Prunus has a genus row and the cherry plum a row of its own.
    Both take white, from AusTraits' `white_cream` class, which cannot be measured, so they have no `show`. Flowering
    pears: the `pyrus` genus row exists, but its flower is null, as for the
    Callery pear.
  - Bursaria spinosa: its genus text has "pyramidal masses of flowers", but that describes the inflorescence, not the
    crown, and its flowers are white.

### autumn: 16 species, 8 genera

- **Where the colours come from.** I chose the source for each tree:
  - **From words, 10 species.** A flora's autumn-colour words, mixed in linear light through `rules.json`'s autumn palette,
    leaving out words after "sometimes":
    - Ulmus procera, U. × hollandica and Robinia pseudoacacia: yellow, `#d8b13a`;
    - Quercus palustris: bronze and reddish;
    - Lagerstroemia indica;
    - Pistacia chinensis: crimson;
    - Triadica sebifera;
    - since the second pass, the English oak (Flora of Australia, "often yellowing in autumn") and the narrow-leaved ash
      (VicFlora: "naturalised plants belong to the nominate subspecies with yellowish autumn leaves"). For these the
      autumn palette gained "yellowing" and "yellowish", both yellow. The claret ash, the purple cultivar of the same
      species, is discussed under "What else the tally shows";
    - since the third pass, the Chinese elm, a semi-deciduous row: yellow, from Flora of Australia.
  - **From photographs, 6 species.** London plane, liquidambar, ginkgo, Callery pear, golden rain tree and tulip tree;
    see "The photographs" below.
- **Months.** They are pooled the same way as the bare months, from 144 "Colored Leaves" annotations: **April to June**.
  The cities split for all 15: Sydney May–June (23 annotations: Apr 2, May 6, Jun 13), Melbourne April–June (57). The
  wider pool of the second pass changed no row's months.
- **Genus rows.** `pyrus` lost the Callery pear's autumn colour in the second pass: its species rows now include the
  Manchurian pear, which has none, and a genus row takes a value only where its species rows share it.
- **Nulls.** Of the 85 null species rows, 72 are evergreen or undecided. The other 13 are deciduous trees whose colour no
  allowed text gives. Six of them are new in the second pass, and I did not look for photographs of them: the cherry
  plum, the Manchurian pear, the honey locust, the silver birch, the Norway maple and the English ash. The first 7:
  - Acer × freemanii: Commons has no CC0 or CC BY photograph of it in autumn. Its "autumn leaves" category holds only
    CC BY files that their own titles call silver maple.
  - Fraxinus pennsylvanica: only one usable photograph. The others are still green, or mixed woodland.
  - Zelkova serrata, Platanus orientalis and Melia azedarach: their Commons autumn categories are empty.
  - Populus simonii: one summer photograph.
  - Jacaranda: no source speaks of autumn colour.

### height: 152 species, 75 genera

- **Species.** The median measured height of the species in the inventories that measure it (96 species): the City of
  Sydney (`TreeHeight`) and the City of Port Phillip (2022). The median needs at least 20 trees. Melbourne's inventory
  is read for names and counts only.
- **Fallback.** Where too few trees are measured, AusTraits `plant_height`: Acacia pycnantha 3 m, Casuarina obesa 6 m,
  Acacia retinodes 5 m and Eucalyptus microcarpa 14 m.
- **What the number means.** It is the typical height as planted, not the largest: the London plane is 13 m.
- **Genus rows.** The same median over the genus. Callitris, Hesperocyparis, Kunzea and Myrsine have too few measured
  trees and are null.

### bark: 74 species, 11 genera

- **How it is read.** The flora's bark sentence (Flora of Australia 30, VicFlora 16) is mapped through `bark_rules`, a
  word or a pair of words to a class: "smooth" and "grey" give smooth-grey, "fissured" and "brown" give furrowed-brown,
  and "papery" gives papery.
- **Palms.** Their bark is `ringed`, from the Arecaceae family's "leaf scars annular" (Livistona, Phoenix) and
  Washingtonia's "old leaf bases".
- **AusTraits.** Two of the new rows, E. nicholii and E. microcarpa, take `fibrous` from AusTraits `bark_type`.
- **Values.** mottled 7, furrowed-brown 7, fibrous 7, smooth-white 6, furrowed-grey 5, smooth-grey 5, ringed 3, papery 3,
  rough-dark 2, smooth-salmon 1, ironbark 1, stringy 1.
- **A rule added in the second pass.** "silvery" and "white" give smooth-white, for the silver birch's "bark silvery
  white, sheading in sheets".
- **Nulls: 52.** No bark sentence in an allowed source, or one no rule maps: the Monterey pine's bark is "dark brown …
  broken into deep irregular ridges" and the Monterey cypress's "brown … shallowly ridged", and `bark_rules` pairs
  "ridged" only with grey; the bracelet honey-myrtle's is "hard, shallowly fissured, occasionally corky", with no
  colour.
- **Check by eye.** "Rough" maps to furrowed for Acacia implexa (grey) and Banksia integrifolia (brown). E. robusta and
  E. botryoides are `fibrous`.

### foliage: 75 species, 17 genera

- **How it is read.** The leaf-colour words of VicFlora (27) or Flora of Australia (22), mapped through `rules.json`'s
  foliage palette ("green", "dark green", "greyish-green", "bluish-green" and so on). Every foliage colour is my palette.
- **Adult leaves.** For the new eucalypts I quoted the adult leaves, where a flora describes juvenile and adult leaves
  apart.
- **Nulls: 51.** No leaf colour in an allowed source.
- **Genus rows.** `corymbia` lost its foliage in the second pass: the red-flowering gum's "darker green above" is not the
  other species' "green", so its species rows no longer share one.

## Genus rows

- **Which genera have a row.** There is one for every genus with at least 200 trees in the City of Sydney's or the City
  of Melbourne's inventory, after `rules.json`'s `genus_synonyms` (59); since the second pass, for every genus with
  at least 2,000 trees in Melbourne's ten council inventories (9 more); and since the fourth, for every genus whose taxa
  carry at least 1,000 ha in Sydney's bush tally (4 more) and for the genus of every species row (9 more).
- **What a genus row takes from its species.** It takes a value its species rows share, but only where those rows cover
  at least half the genus's trees, counted in the City of Sydney and Melbourne's ten. A genus common in the bush must
  also have half its hectares there covered. Where they cover less, most of the row is left null, and `src.note` says
  why. Four genus rows are left so: `acer` (its species rows cover 28% of its trees), `araucaria` (23%), `hibiscus`
  (28%) and `leptospermum` (45%). What is planted, or a genus text, then decides their `evergreen`. `populus`, left so
  until the fourth pass, is now covered by the two poplars' rows.
- **Then what is planted.** Where the species rows still leave `evergreen` null, the genus's planted trees decide it, if
  nine in ten are of species decided one way (see "Second pass").
- **Genera with no species row.** Ten have only what a genus-level text, or what is planted, gives: Avicennia,
  Callitris, Cedrus, Cupressus, Hakea, Kunzea, Malus, Myrsine, Notelaea and Tilia. Agathis, Araucaria, Archontophoenix
  and Leptospermum have species rows since the fourth pass.
- **A genus text with a second source.** `cells.json` may give a genus an evergreen passage with a `second` source:
  another flora's genus page, AusTraits (every species of the genus it holds agrees) or, since the second pass, the Urban
  Tree Database's row for the genus. `malus` is deciduous so: VicFlora's "Deciduous large shrubs or small trees" and the
  database's "Malus spp.", tree type BDS. `gleditsia`, decided this way in the first version, now takes its value from
  the honey locust's row.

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

- **Photographs for `show`** are listed under "flower.show" above.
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
3. **Semi-deciduous.** Since the third pass the contract has `semi`, and the table fills it for four rows. Its months
   are the pooled bare months, because no source gives a semi-deciduous tree's own (see "Third pass").
4. **Cities.** The contract splits the cities where they "differ by a month or more". Here they split only where the
   windows differ and the weighted means also differ by at least half a month, with at least 100 flowering annotations
   (flowers) or 15 colour annotations (autumn) in each city.
5. **Pooled months.** Bare and autumn months come from pooled genera, not from each species, as described above.
6. **Size.** The file is 646 KB, 73 KB gzipped, because `src` quotes its sources at length. If the page should load less,
   a build step could strip `src` for the client; that is T's call.
7. **Flowers that do not show.** The contract used to make `flower` null where the flowers do not show from a distance;
   since 5 December it is `{ months, colour }` for any tree a source says flowers, with `show` saying how much. The table
   still has the old rule's one null: Allocasuarina littoralis, whose `src.flower` says why (she-oak flowers have no
   petals). It could now carry a flower with no `show`, if a source gives it a colour and months; I left it as it was.
8. **`show` and `src.show`.** `show` sits inside `flower`, and its source in `src.show`. A genus row takes `show` with the
   flower its species rows share, and says so in its `src.show`.

## For T and the orchestrating session: the plane's autumn in Sydney

With the first version of this table, one assertion in T's `tests/trees.test.ts` failed: the London plane had to have
turned more than 0.8 by 25 April, and in Sydney the table gives 0.27, because Sydney's autumn months are May–June (from 23
annotations: Apr 2, May 6, Jun 13). The orchestrating session moved that assertion to 25 May, and T's tests now pass on
this table. The rule is unchanged: `autumn_city_min` in `rules.json` is 15 annotations a city.

## Checked, and how

- **Tests.** `tests/trait-table.test.ts` passes (19 tests). The whole suite passes in this worktree, merged with
  `claude/natural-world-dataset-enrichment-905960` at 779b3a1 and so with T's `tests/trees.test.ts`: 198 passed and 48
  skipped (the baked-city tests, with no baked city here).
- **Rebuild.** `build.py --check` rebuilds the table identically.
- **Hand passages.** `build.py` checks every one against the cached text, and every form and bark word against
  `rules.json`. It also checks that the pooled iNaturalist counts were taken over the genera that `rules.json` names.
- **Photographs.** I looked at each one and recorded any crop. For `show` I also painted each photograph's mask (blossom
  magenta, leaf green, the rest grey) and looked at it.
- **What the second pass changed in the first version's rows** is listed under "What changed in the first version's
  rows", from a diff of every row against f1c4c15's table; what the fourth changed, under "What changed in the earlier
  rows", from a diff against 779b3a1's.
- **Problems.** `build.py --report` lists none for the committed table.

## Not checked; to look at by eye

- I have not seen the table drawn on the page: there is no baked city here with T's tile changes. The orchestrating
  session reports `semi` live in both cities since `sydney` 59bc612; I have not seen it drawn.
- Nor the bush with its new rows. Half of it now flecks white or cream in summer (see "Fourth pass"), and Christmas
  bush and coachwood flower pink, from one AusTraits record that may describe the calyx after flowering.
- Everything listed under "Check by eye" above.
- In particular, the bare months rest on 28 annotations. A tree that is deciduous here goes bare June to August in both
  cities, which is probably early for Sydney's planes. The source gives nothing better.

## Keys and permissions

The table needs no keys and no permissions. One decision is Viveka's: ShareAlike, above.
