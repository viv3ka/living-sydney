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
trees, from the two tallies the orchestrating session made (see "Fourth pass"). A fifth pass measured the foliage from
photographs of crowns in daylight, and read the floras' leaf-colour words through palettes measured the same way (see
"Fifth pass"). A sixth pass took crown form and leaf fall from the City of Sydney's species list, which is CC BY-SA (see
"Sixth pass"). The headings of the column-by-column section count the whole table as it now is.

## What was built

- `shared/nature/trees.json`, the table. It replaces T's five-row placeholder whole.
- `tools/nature/trees/`, the scripts that build it, all stdlib Python except `photos.py`:
  - `fetch.py` downloads every source into a cache outside the repository, recording each response's address, date and
    SHA-256 in the cache's `manifest.json`. Since the sixth pass its `cos_list` part fetches the City of Sydney's species
    list.
  - `photos.py` measures autumn colour, a flower colour that no text gives, how much of a crown its blossom covers and,
    since the fifth pass, the colour of a crown's foliage in daylight, from Wikimedia Commons photographs (needs Pillow and NumPy, which `tools/bake/requirements.txt` already lists).
  - `build.py` writes the table from the cache and four hand-kept files:
    - `species.json`: the 153 species: the 78 with the councils' spellings and the rank each has in each city's top fifty,
      then the 22 from Melbourne's tally with their trees there, then the 53 from Sydney's bush tally and the City of
      Sydney's, with their hectares and trees there.
    - `rules.json`: every mapping from a source's words to a value of the table: the form, bark and `show` words, the
      colour palettes, the thresholds, the pool of deciduous genera and the measurement of `show` from photographs.
    - `cells.json`: the passages read by hand, 302 cells in 129 rows. Each is quoted, and `build.py` checks the quote against the cached text and
      checks that a rule in `rules.json` maps its words to the value given.
    - `photos.json`: the photographs chosen, each looked at, with a crop to the crown where needed; those marked
      `"use": "show"` are of whole trees in flower, those marked `"use": "flower"` of a tree's flowers, and those
      marked `"use": "foliage"` of crowns in leaf.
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
  - that a foliage colour measured from photographs names at least three, each CC0, CC BY, CC BY-SA or public domain,
    that a genus row's foliage is a weighted middle of its species rows', and that any other names the palette it was
    read through;
  - that a cell resting on the City of Sydney's species list names it and its licence, fills only `form`, `evergreen`
    or a cell resting on them, and gives a form only where no flora passage or gum rule did;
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
  throttles `photos.py`, which backs off and retries. In the fifth pass it also throttled the search for candidate
  photographs, with HTTP 429 and "You are making too many requests", when several taxa were searched at once; one
  request at a time, waiting as long as each 429's `Retry-After` asked, got through.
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
- **Form was the City of Sydney's weakest column** (31.6%). The floras rarely give a planted exotic's crown. Since the
  sixth pass the City's own species list fills it, to 94.6% (see "Sixth pass").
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

## Fifth pass, 6 December 2026: foliage as a crown looks in daylight

Viveka looked at the leaf colours and wrote: "None have the genuine blue-green of eucalypts, and the geometry is wrong -
native Australian trees don't look like popsicles." The geometry is T's. The colour started in this table, where every
foliage colour was a word of a flora ("green", "dark green") mapped through a palette I had made like a leaf's pigment:
dark and saturated (`#4b6b2f` for "green": hue 92°, saturation 0.39, lightness 0.30). T is being asked to draw a row's
foliage so that its lit mid-tone at noon lands on the row's colour, so the colour must now be the look in daylight.

This pass measures it from photographs of crowns, as autumn colour and `show` were measured, and reads the words through
palettes measured the same way. The page finds the new values without a rebake.

### What a row's foliage now is

1. **Measured from its own photographs**, where at least three serve: `src.foliage` begins "Measured", names each
   photograph (file, licence, author, date, crop, its colour) and the spread between them, and gives the flora's words
   beside the measurement, saying whether they agree. 42 species rows.
2. **Else the flora's words, through the palette of the row's group** (below): `src.foliage` begins with the words.
   51 species rows.
3. **A genus row** takes the weighted middle of its species rows' colours (below). 35 genus rows, 18
   of which had no foliage before (they used to need their species rows to share one colour exactly).
4. **Else null**: no flora gives a leaf colour and fewer than three photographs serve. 60 species rows and
   46 genus rows.

Every foliage colour in the table changed. The words' colours are lighter and greyer than before, and the eucalypts'
greyer and more olive than the other trees'.

### The measure

`photos.py` takes a photograph marked `"use": "foliage"` in `photos.json`, crops it to the crown, and keeps the leaf
pixels: hue 45–185°, saturation at least 0.06, value 0.15 to 0.97 (`rules.json` `foliage_photo`). Of those it keeps the
brighter half by luminance, the side of the crown facing the light, and takes their mean colour in linear light. A
photograph counts only if leaf pixels are at least 15% of its crop; a crown backlit against the sky does not. A taxon's
colour is the middle of its photographs' colours: the median of their CIELAB lightness and chroma, and their mean hue
weighted by chroma. (A per-channel median, used for autumn, greys colours of different hue: over the ten rows that set
the sclerophyll "green" it gave chroma 9.2 where the rows' own median is 12.1.)

Each photograph was looked at before it was taken:

- **Taken:** an outdoor photograph in daylight of the crown, whole or most of it, seen from outside it, in leaf, lit from
  the front or side by sun or bright overcast.
- **Left out:** close-ups; views from beneath into the crown against the sky; crowns backlit by the sun; sunset and other
  warm light; crowns in mass flower whose blossom falls in the leaf hues (wattles, a tuckeroo in flower); deciduous trees
  out of full summer leaf, by the photograph's date and hemisphere; trees whose name on Commons I doubted (a "red gum"
  with Angophora's twisted pink trunks; two "Ficus obliqua" at the American University of Beirut, where the planted fig
  is *F. microcarpa*; a "Chinese tallow" that is *Ficus religiosa*; "Eucalyptus globoidea.jpg", filed under two
  species).
- **One tree on one day counts once.** Three photographs of one swamp mahogany in Chermside are one photograph here.
- **The crop** leaves out ground, lawn, shrubs, buildings and other trees' crowns. Lawn falls right in the leaf hues.

Three helper agents and I chose the photographs from contact sheets of each taxon's Commons category, its subcategories
and a search for its name, and checked each crop against a painting of what the measure takes (lit leaf as it is, shaded
leaf dimmed, the rest grey). All are CC0, public domain, CC BY or, since Viveka allowed it (below), CC BY-SA, each
licence read from the file's own page. The CC BY-SA photographs were searched for after the others, in a second round.

### What the photographs show

- **Eucalypt crowns in daylight are olive-grey, not blue-green.** The 54 photographs of 24 eucalypts
  (Eucalyptus, Corymbia, Angophora) have a median hue of 73° (63–83°), saturation 0.11 (0.09–0.15) and lightness 0.50 (0.43–0.57)
  (quartiles in brackets). Five of them are bluer than hue 100°, and two bluer than 120°; a blue-green such
  as the old palette's "blue-green" is about 160°. The other trees' 155 photographs of 70 taxa are a little
  greener and more saturated: hue 82° (74–90°), saturation 0.18 (0.13–0.22), lightness 0.52 (0.47–0.57).
- **Where a eucalypt does read blue-green, the sky lights it.** I looked again at the bluest: the swamp mahogany's three
  frames of one tree in Chermside, under a clear sky with its crown out of the sun (hue 126–141°; they count as one
  photograph), and two of the bangalay's, a crown on Maui and a stand in New Zealand, both against a clear blue sky (hue
  149° and 120°). The bangalay's crowns under overcast measure olive (hue 73° and 97°). So the blue-green Viveka sees is
  real, but it is a crown lit by a blue sky more than the colour of its leaves in sun; it varies with the weather, as
  the spread below shows.
- **The shaded half of a crown is darker, not bluer.** Taking every leaf pixel instead of the brighter half moves the
  hue by +0.4° (the mean over 236 photographs), the saturation by -0.010 and the lightness by -0.11. The
  blue does not hide in a crown's shade within one photograph; it comes with the light of the day.
- **Much lighter and greyer than the old palette.** The old "green", `#4b6b2f`, has saturation 0.39 and lightness 0.30;
  the eucalypts' photographs, 0.10 and 0.49. The page's default for a row with no foliage, `#5d7040` (saturation 0.27,
  lightness 0.35), is darker and more saturated than 217 of the 236 photographs.

### Where the floras' words and the photographs disagree

Of the 24 measured rows whose flora also gives a colour, 12 disagree by `rules.json`'s
`foliage_photo.agree`: hue more than 25° apart where both saturations are 0.12 or more (below that, hue is not stable), or
saturation or lightness more than 0.1 apart. Each keeps the measurement, and its `src.foliage` cites both.

| Taxon | The flora's words and their colour | Measured | Measured less words | Words |
|---|---|---|---|---|
| Acacia melanoxylon | 'dark green' `#666c5d` | `#919f6b` | hue -8° (not counted: below saturation 0.12 hue is not stable), saturation +0.14, lightness +0.13 | disagree |
| Banksia integrifolia | 'dark green' `#666c5d` | `#899078` | hue -6° (not counted: below saturation 0.12 hue is not stable), saturation +0.02, lightness +0.12 | disagree |
| Corymbia citriodora | 'green' `#888e77` | `#6b7159` | hue -1° (not counted: below saturation 0.12 hue is not stable), saturation +0.03, lightness -0.12 | disagree |
| Eucalyptus melliodora | 'green, grey' `#a4a89d` | `#76765c` | hue -22° (not counted: below saturation 0.12 hue is not stable), saturation +0.06, lightness -0.23 | disagree |
| Eucalyptus polyanthemos | 'grey, glaucous' `#bec2bf` | `#979f85` | hue -57° (not counted: below saturation 0.12 hue is not stable), saturation +0.09, lightness -0.18 | disagree |
| Lagunaria patersonia | 'dark green' `#6d7b61` | `#a9ae89` | hue -24° (not counted: below saturation 0.12 hue is not stable), saturation +0.07, lightness +0.18 | disagree |
| Livistona australis | 'dark green' `#6d7b61` | `#a2af90` | hue -7° (not counted: below saturation 0.12 hue is not stable), saturation +0.04, lightness +0.19 | disagree |
| Olea europaea | 'grey-green' `#a4ad99` | `#81846f` | hue -18° (not counted: below saturation 0.12 hue is not stable), saturation -0.02, lightness -0.16 | disagree |
| Phoenix canariensis | 'glaucous, green' `#afbdac` | `#7e886d` | hue -27° (not counted: below saturation 0.12 hue is not stable), saturation -0.00, lightness -0.23 | disagree |
| Pinus radiata | 'green' `#8e9e77` | `#6c835e` | hue +13°, saturation -0.00, lightness -0.10 | disagree |
| Pittosporum undulatum | 'green' `#8e9e77` | `#a3b680` | hue -4°, saturation +0.10, lightness +0.06 | disagree |
| Syagrus romanzoffiana | 'dark green' `#6d7b61` | `#949c82` | hue -14° (not counted: below saturation 0.12 hue is not stable), saturation -0.00, lightness +0.13 | disagree |
| Betula pendula | 'green' `#8e9e77` | `#808c66` | hue -6°, saturation -0.01, lightness -0.07 | agree |
| Brachychiton populneus | 'green' `#8e9e77` | `#96a475` | hue -7°, saturation +0.04, lightness +0.01 | agree |
| Eucalyptus botryoides | 'green' `#888e77` | `#6f7a6c` | hue +31° (not counted: below saturation 0.12 hue is not stable), saturation -0.03, lightness -0.06 | agree |
| Eucalyptus camaldulensis | 'green' `#888e77` | `#949881` | hue -5° (not counted: below saturation 0.12 hue is not stable), saturation +0.01, lightness +0.04 | agree |
| Eucalyptus cladocalyx | 'dark green' `#666c5d` | `#868d6b` | hue -12° (not counted: below saturation 0.12 hue is not stable), saturation +0.06, lightness +0.09 | agree |
| Eucalyptus moluccana | 'green' `#888e77` | `#8e8f7c` | hue -12° (not counted: below saturation 0.12 hue is not stable), saturation -0.01, lightness +0.01 | agree |
| Eucalyptus robusta | 'green' `#888e77` | `#78886c` | hue +19° (not counted: below saturation 0.12 hue is not stable), saturation +0.02, lightness -0.03 | agree |
| Hesperocyparis macrocarpa | 'dark green' `#6d7b61` | `#6e7751` | hue -18° (not counted: below saturation 0.12 hue is not stable), saturation +0.07, lightness -0.04 | agree |
| Quercus robur | 'mid green' `#8e9e77` | `#899a6c` | hue -2°, saturation +0.02, lightness -0.03 | agree |
| Stenocarpus sinuatus | 'green' `#8e9e77` | `#9dad74` | hue -8°, saturation +0.09, lightness +0.02 | agree |
| Ulmus procera | 'dark green' `#6d7b61` | `#6d7e62` | hue +4° (not counted: below saturation 0.12 hue is not stable), saturation +0.01, lightness +0.01 | agree |
| Washingtonia robusta | 'mid green' `#8e9e77` | `#76836e` | hue +13° (not counted: below saturation 0.12 hue is not stable), saturation -0.08, lightness -0.07 | agree |

A row whose flora says only "green" agrees partly by construction, since its photographs help set the palette's "green".
The other words are the real test, and they mostly fail it in the same way:

- **"Dark green" rows measure lighter, not darker.** The rows whose flora says only "dark green" (or "deep green") and
  that have any photograph measure, as a middle, in the sclerophyll group `#8e9372`, lightness 0.51, from 6 rows (Acacia melanoxylon #919f6b (3), Acacia pycnantha #a0a486 (1), Banksia integrifolia #899078 (3), Banksia marginata #777955 (1), Corymbia ficifolia #939676 (2), Eucalyptus cladocalyx #868d6b (3)), against the group's "green", `#888e77`, lightness 0.51; in the other group `#859070`, lightness 0.50, from 10 rows (Archontophoenix alexandrae #7a8861 (2), Archontophoenix cunninghamiana #7d8a6c (1), Hesperocyparis macrocarpa #6e7751 (3), Lagunaria patersonia #a9ae89 (4), Livistona australis #a2af90 (3), Quercus palustris #7f8e70 (2), Syagrus romanzoffiana #949c82 (3), Syzygium smithii #8a9372 (1), Triadica sebifera #8f9b71 (2), Ulmus procera #6d7e62 (3)), against the group's "green", `#8e9e77`, lightness 0.54.
- **"Blue-green", "glaucous" and "grey" rows measure olive like the rest**, from one to four photographs each: Angophora floribunda ('green, grey-green': 2 photographs, `#97a879`, hue 82°, saturation 0.21, lightness 0.57); Eucalyptus crebra ('green, grey-green': 2 photographs, `#7c7f69`, hue 68°, saturation 0.09, lightness 0.45); Eucalyptus fibrosa ('green, grey-green': 1 photograph, `#7b8057`, hue 67°, saturation 0.19, lightness 0.42); Eucalyptus mannifera ('blue-green, grey-green': 2 photographs, `#8b9683`, hue 95°, saturation 0.08, lightness 0.55); Eucalyptus melliodora ('green, grey': 4 photographs, `#76765c`, hue 60°, saturation 0.12, lightness 0.41); Eucalyptus polyanthemos ('grey, glaucous': 3 photographs, `#979f85`, hue 78°, saturation 0.12, lightness 0.57); Olea europaea ('grey-green': 3 photographs, `#81846f`, hue 69°, saturation 0.09, lightness 0.48); Phoenix canariensis ('glaucous, green': 4 photographs, `#7e886d`, hue 82°, saturation 0.11, lightness 0.48).
  A flora describes a leaf in the hand, often its wax; a photograph, a crown in daylight.

So the words separate taxa more than the photographs do. A row read from "dark green" is 13 points of CIELAB lightness
darker than one read from "green", and the photographs of such rows do not show it. I kept the general palette's
relations between the words all the same: with one to four rows a word, mostly from one or two photographs, the
photographs are too few to replace them (item 3, below).

### How good the measure is

- **Between photographs of one taxon.** Over the 42 taxa with three photographs or more, a taxon's photographs
  span a median 20° of hue, 0.09 of saturation and 0.11 of lightness: as much as the eucalypts' photographs
  differ from the other trees' (above). The middle of three to five photographs is good to perhaps a third of that,
  ±7° of hue and ±0.04 of lightness, so a measured row that differs from its group's "green" by less is not
  shown to differ.
- **White balance.** Warming or cooling a photograph by 8% (red up and blue down in linear light, or the reverse), about
  what separates a camera's daylight and cloudy settings, moves its measured hue by a median 9° (at most
  37°), and by 13° where the colour's saturation is under 0.12, against 8° above it. Hue is the
  least certain of the three, and least of all for the greyest crowns, which are the eucalypts. Saturation and lightness
  barely move (saturation by a median 0.01, lightness by 0.01).
- **Exposure.** A third of a stop either way moves lightness by a median 0.03 (at most 0.27).
- **The lit half.** Taking the brightest 30% or 70% of the leaf pixels instead of 50% moves lightness by -0.05 and +0.07, and
  every leaf pixel by -0.11; hue hardly moves. The table's lightness is that of the sunny side of a crown, as T asked.
- **Season.** Nine deciduous rows are measured: the English oak (five photographs), the oriental plane (four), and the
  silver birch, London plane, Callery pear, English elm, Japanese zelkova, European ash and ginkgo (three each). Where
  the file gives a date and a place, their photographs, and those of the deciduous rows with too few, were taken in full
  leaf: late May to the start of October in the north, late November to February in the south. The latest are two
  Callery pears and a zelkova in Newark on 21 September and five zelkovas in Tokyo on 1 October, none of them turning.
  Seven photographs give only a year or no date, and were judged by the crown: the pin oak's at the White House, the
  Dutch elm's, the Chinese elm's, one of the oriental plane's, the 'World Champion' English elm, and the false acacia's
  two (a year, and an upload date). The Chinese tallow's is dated April, with no place. The evergreens' photographs come
  from every month, too few for any one taxon to say whether the season moves its colour. Flush and flowering, which do
  move it, were left out by eye.
- **Light.** Clear sky against overcast moves the colour more than white balance does (the bangalay, above). The table
  does not record each photograph's light, only its file, licence, author, date, crop and colour; a taxon's colour is the
  middle of whatever light its photographs had.
- **Too few photographs.** 66 taxa have one or two photographs, too few to give a row its own colour (listed in
  `build.py`'s report, with their colours); their photographs still set their group's "green". Of the 30 commonest taxa,
  10 species have no photograph that serves, even with CC BY-SA: *Eucalyptus piperita*, *Corymbia gummifera*, *Lophostemon confertus*, *Eucalyptus punctata*, *Angophora bakeri*, *Eucalyptus leucoxylon*, *Tristaniopsis laurina*, *Corymbia maculata*, *Eucalyptus globoidea*, *Eucalyptus eugenioides*. Commons has few photographs of these trees' whole crowns under any licence. For three (the
  Sydney peppermint, white stringybark and thin-leaved stringybark) it has no CC BY-SA photograph whose title names no
  part of the tree. The other seven have four to fourteen each, and none served. They are views from beneath or of trunks
  in forest, close-ups, and crowns in warm low sun or lit from behind; the spotted gum's one fine crown, three frames at
  7th Brigade Park, was taken in the hour before sunset. Most of the yellow gum's are of *E. sideroxylon*, filed under
  it.

### The palettes of words (item 3)

The general palette stays in `rules.json` (`palettes.foliage`), but no row reads it directly now. A word is read in one
of two groups (`foliage_photo.palette`):

- **sclerophyll**: Acacia, Allocasuarina, Angophora, Banksia, Callistemon, Casuarina, Corymbia, Eucalyptus, Grevillea,
  Leptospermum, Lophostemon, Melaleuca, Syncarpia and Tristaniopsis: the eucalypts and the hard-leaved natives of the two
  cities and the bush;
- **other**: every other genus, figs included.

In each group the anchor word, "green", is measured: the middle of the group's rows whose flora says only "green" (or
"mid-green", which the general palette gives the same colour), each row the middle of its own photographs, where at
least three such rows have any; else the middle of all the group's rows with photographs. Photographs of rows with
fewer than three count here. Every other word is the measured "green" moved as the general palette moves the word from
"green", in CIELAB: the same change of lightness and hue, and chroma in the same ratio. So "dark green" stays darker than
"green" and "blue-green" bluer. Measuring each word from its own rows would not: most rows have one or two photographs,
and the rows that say "dark green" measure lighter than those that say "green" (below).

| Word | Before (general palette) | Sclerophyll | Other |
|---|---|---|---|
| dark green | `#2f4a24` (hue 103°, saturation 0.35, lightness 0.22) | `#666c5d` (hue 84°, saturation 0.07, lightness 0.39) | `#6d7b61` (hue 92°, saturation 0.12, lightness 0.43) |
| green | `#4b6b2f` (hue 92°, saturation 0.39, lightness 0.30) | `#888e77` (hue 76°, saturation 0.09, lightness 0.51) | `#8e9e77` (hue 85°, saturation 0.17, lightness 0.54) |
| bright green | `#5f8a35` (hue 90°, saturation 0.45, lightness 0.37) | `#a5ad8d` (hue 75°, saturation 0.16, lightness 0.62) | `#a9be88` (hue 83°, saturation 0.29, lightness 0.64) |
| light green | `#6f9442` (hue 87°, saturation 0.38, lightness 0.42) | `#b2b899` (hue 72°, saturation 0.18, lightness 0.66) | `#b7c995` (hue 81°, saturation 0.32, lightness 0.69) |
| pale green | `#86a35a` (hue 84°, saturation 0.29, lightness 0.50) | `#c4c8ad` (hue 69°, saturation 0.20, lightness 0.73) | `#ccd9ab` (hue 77°, saturation 0.38, lightness 0.76) |
| yellow-green | `#859a3a` (hue 73°, saturation 0.45, lightness 0.42) | `#c1bf9d` (hue 57°, saturation 0.22, lightness 0.69) | `#cad095` (hue 66°, saturation 0.39, lightness 0.70) |
| olive-green | `#5f6a35` (hue 72°, saturation 0.33, lightness 0.31) | `#908f7c` (hue 57°, saturation 0.08, lightness 0.53) | `#9b9e7c` (hue 65°, saturation 0.15, lightness 0.55) |
| dull green | `#5a6b45` (hue 87°, saturation 0.22, lightness 0.35) | `#8e9082` (hue 69°, saturation 0.06, lightness 0.54) | `#979f86` (hue 79°, saturation 0.12, lightness 0.57) |
| grey-green | `#67775a` (hue 93°, saturation 0.14, lightness 0.41) | `#9a9e92` (hue 80°, saturation 0.06, lightness 0.60) | `#a4ad99` (hue 87°, saturation 0.11, lightness 0.64) |
| blue-green | `#55746a` (hue 161°, saturation 0.15, lightness 0.39) | `#909a95` (hue 150°, saturation 0.05, lightness 0.58) | `#96a9a2` (hue 158°, saturation 0.10, lightness 0.63) |
| glaucous | `#8a9d96` (hue 158°, saturation 0.09, lightness 0.58) | `#c0c7c3` (hue 146°, saturation 0.06, lightness 0.77) | `#cad6d1` (hue 155°, saturation 0.13, lightness 0.82) |
| grey | `#8b938a` (hue 113°, saturation 0.04, lightness 0.56) | `#bbbdba` (hue 100°, saturation 0.02, lightness 0.74) | `#c7ccc6` (hue 110°, saturation 0.06, lightness 0.79) |
| silvery | `#a3aba3` (hue 120°, saturation 0.05, lightness 0.65) | `#d4d6d3` (hue 100°, saturation 0.04, lightness 0.83) | `#e1e5e0` (hue 108°, saturation 0.09, lightness 0.89) |

- **What "green" now is.** Sclerophyll: the middle (CIELAB lightness, chroma and hue) of the 13 sclerophyll rows whose flora says only 'green/mid-green/mid green' and that have photographs, each the middle of its photographs (Corymbia citriodora #6b7159, 4, Eucalyptus amplifolia #95a17a, 1, Eucalyptus botryoides #6f7a6c, 4, Eucalyptus camaldulensis #949881, 5, Eucalyptus microcorys #82906e, 2, Eucalyptus moluccana #8e8f7c, 3, Eucalyptus racemosa #757968, 1, Eucalyptus robusta #78886c, 3, Eucalyptus saligna #787765, 1, Eucalyptus scoparia #838570, 1, Eucalyptus sieberi #969e83, 1, Eucalyptus tereticornis #90917d, 2, Eucalyptus viminalis #98997c, 2). Other: the middle (CIELAB lightness, chroma and hue) of the 10 other rows whose flora says only 'green/mid-green/mid green' and that have photographs, each the middle of its photographs (Betula pendula #808c66, 3, Brachychiton populneus #96a475, 3, Pinus radiata #6c835e, 3, Pittosporum undulatum #a3b680, 3, Prunus cerasifera #869b85, 2, Quercus robur #899a6c, 5, Stenocarpus sinuatus #9dad74, 3, Ulmus parvifolia #979f80, 1, Ulmus × hollandica #9eb392, 1, Washingtonia robusta #76836e, 3).
- **For a sclerophyll leaf** (item 3), "green" is an olive-grey. "Dull green" and "grey-green" are the same olive-grey,
  greyer still. "Blue-green" and "glaucous" are a grey with a little blue: they keep a third and a fifth of "green"'s
  chroma, so they read as grey rather than blue, and "glaucous" much lighter. That is what the general palette's
  relations give from the measured "green"; the photographs of rows with these words (above) do not support anything
  bluer.

### Genus rows

A genus row's foliage is now the weighted middle, in CIELAB, of its species rows' colours: the weighted mean of lightness
and chroma, and the mean hue weighted by chroma and weight. Each species row weighs its share of the genus in each measure
the genus is common by (its trees in the City of Sydney and Melbourne's ten councils, its hectares in the bush), the two
counting alike where both apply, and the rows with a colour must cover half of each, as for the other columns. `src`
names each species row, its colour, its weight and whether it was measured or read from words.

35 genus rows have a foliage colour, 18 of them for the first time.

| Genus | Foliage | Hue, saturation, lightness | Weight measured | Species rows |
|---|---|---|---|---|
| Acacia | `#868c78` | hue 78°, saturation 0.08, lightness 0.51 | 14% | 8 |
| Agathis | `#89946c` | hue 77°, saturation 0.16, lightness 0.50 | 100% | 1 |
| Agonis | `#a0aa82` | hue 75°, saturation 0.19, lightness 0.59 | 100% | 1 |
| Archontophoenix | `#6d7b61` | hue 92°, saturation 0.12, lightness 0.43 | 0% | 2 |
| Banksia | `#858b75` | hue 76°, saturation 0.09, lightness 0.50 | 39% | 3 |
| Betula | `#808c66` | hue 79°, saturation 0.16, lightness 0.47 | 100% | 1 |
| Brachychiton | `#95a576` | hue 80°, saturation 0.21, lightness 0.55 | 100% | 3 |
| Corymbia | `#737967` | hue 80°, saturation 0.08, lightness 0.44 | 10% | 5 |
| Cupaniopsis | `#728152` | hue 79°, saturation 0.22, lightness 0.41 | 100% | 1 |
| Elaeocarpus | `#b7c995` | hue 81°, saturation 0.32, lightness 0.69 | 0% | 1 |
| Eucalyptus | `#898f7b` | hue 78°, saturation 0.08, lightness 0.52 | 25% | 31 |
| Geijera | `#98a87e` | hue 83°, saturation 0.19, lightness 0.58 | 0% | 1 |
| Ginkgo | `#a1ae8b` | hue 82°, saturation 0.18, lightness 0.61 | 100% | 1 |
| Hesperocyparis | `#6e7751` | hue 74°, saturation 0.19, lightness 0.39 | 100% | 1 |
| Lagunaria | `#a9ae89` | hue 68°, saturation 0.19, lightness 0.61 | 100% | 1 |
| Libidibia | `#6c8153` | hue 87°, saturation 0.22, lightness 0.42 | 100% | 1 |
| Livistona | `#a2af90` | hue 85°, saturation 0.16, lightness 0.63 | 100% | 1 |
| Magnolia | `#828a63` | hue 72°, saturation 0.16, lightness 0.46 | 100% | 1 |
| Olea | `#81846f` | hue 69°, saturation 0.09, lightness 0.48 | 100% | 1 |
| Phoenix | `#7e886d` | hue 82°, saturation 0.11, lightness 0.48 | 100% | 1 |
| Pinus | `#6c835e` | hue 97°, saturation 0.16, lightness 0.44 | 100% | 1 |
| Pittosporum | `#a3b680` | hue 81°, saturation 0.27, lightness 0.61 | 100% | 1 |
| Platanus | `#889a66` | hue 81°, saturation 0.20, lightness 0.50 | 100% | 2 |
| Prunus | `#8e9e77` | hue 85°, saturation 0.17, lightness 0.54 | 0% | 1 |
| Pyrus | `#8e997b` | hue 82°, saturation 0.13, lightness 0.54 | 100% | 1 |
| Quercus | `#788765` | hue 86°, saturation 0.14, lightness 0.46 | 39% | 2 |
| Robinia | `#a4b587` | hue 82°, saturation 0.24, lightness 0.62 | 0% | 1 |
| Schinus | `#7f8b70` | hue 87°, saturation 0.11, lightness 0.49 | 100% | 1 |
| Stenocarpus | `#9dad74` | hue 77°, saturation 0.26, lightness 0.57 | 100% | 1 |
| Syagrus | `#949c82` | hue 78°, saturation 0.12, lightness 0.56 | 100% | 1 |
| Triadica | `#6d7b61` | hue 92°, saturation 0.12, lightness 0.43 | 0% | 1 |
| Tristaniopsis | `#666c5d` | hue 84°, saturation 0.07, lightness 0.39 | 0% | 1 |
| Ulmus | `#879873` | hue 88°, saturation 0.15, lightness 0.52 | 20% | 3 |
| Washingtonia | `#76836e` | hue 97°, saturation 0.09, lightness 0.47 | 100% | 1 |
| Zelkova | `#7f8d6d` | hue 86°, saturation 0.13, lightness 0.49 | 100% | 1 |

### The 30 commonest taxa (item 4)

Ranked by the larger of their shares of the City of Sydney's trees (CoS), Melbourne's ten councils' trees (Melb) and
Sydney's bush by hectares. "Before" is f49efd8's table; "after", this one. The photographs listed are every one measured
for the taxon, also where fewer than three keep it from being used. A sheet of the same taxa, each with its colour
before and after and crops of its photographs, is `foliage-before-after.jpg` in the orchestrating session's notes
folder, for looking at before the new colours reach the live cities.

| # | taxon | commonest in | row | before | after | after H S L | from | photographs |
|---|---|---|---|---|---|---|---|---|
| 1 | Eucalyptus piperita | bush 11.9% | own | #507053 | #8c9487 | 97° 0.06 0.55 | words: green, blue-green | 0 |
| 2 | Corymbia gummifera | bush 10.1% | own | #2f4a24 | #666c5d | 84° 0.07 0.39 | words: dark green | 0 |
| 3 | Lophostemon confertus | CoS 9.1% · Melb 3.7% | own | – | – | – | – | 0 |
| 4 | Platanus × hispanica | CoS 7.2% · Melb 2.7% | own | – | #869662 | 78° 0.21 0.49 | photographs | 3: [London Plane trees at The Ci](https://commons.wikimedia.org/wiki/File:London_Plane_trees_at_The_Circus,_Bath_2025-07-24.jpg) #58624d; [San Severo, church tower and](https://commons.wikimedia.org/wiki/File:San_Severo,_church_tower_and_plane_tree_(Bardolino).JPG) #929a65; [Joshua Street, Goulburn, New](https://commons.wikimedia.org/wiki/File:Joshua_Street,_Goulburn,_New_South_Wales,_Australia_-_an_avenue_of_plane_trees_in_summer.JPG) #82975d |
| 5 | Melaleuca quinquenervia | CoS 7.0% · Melb 0.1% | own | – | – | – | – | 1: [Melaleuca quinquenervia Tree](https://commons.wikimedia.org/wiki/File:Melaleuca_quinquenervia_Tree_1.jpg) #929a72 |
| 6 | Angophora costata | CoS 2.8% · Melb 1.6% · bush 5.4% | own | – | – | – | – | 1: [Angophora costata-tree.JPG](https://commons.wikimedia.org/wiki/File:Angophora_costata-tree.JPG) #97a583 |
| 7 | Eucalyptus punctata | CoS 0.4% · bush 5.0% | own | #2f4a24 | #666c5d | 84° 0.07 0.39 | words: dark green | 0 |
| 8 | Eucalyptus racemosa | CoS 0.1% · bush 4.9% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 1: [Eucalyptus signata (96228107](https://commons.wikimedia.org/wiki/File:Eucalyptus_signata_(9622810704).jpg) #757968 |
| 9 | Pyrus calleryana | CoS 0.5% · Melb 4.1% | own | – | #8e997b | 82° 0.13 0.54 | photographs | 3: [C4-1-Pyrus colleryana (Colla](https://commons.wikimedia.org/wiki/File:C4-1-Pyrus_colleryana_(Collary_Pear_tree).JPG) #8b9a7c; [Survivor Tree at the Nationa](https://commons.wikimedia.org/wiki/File:Survivor_Tree_at_the_National_September_11_Memorial.jpg) #8b9f77; [A1-1-Pyrus calleryana (Calle](https://commons.wikimedia.org/wiki/File:A1-1-Pyrus_calleryana_(Callery_Pear).JPG) #7f8365 |
| 10 | Angophora bakeri | bush 4.1% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 0 |
| 11 | Syncarpia glomulifera | CoS 0.2% · bush 4.1% | own | – | – | – | – | 2: [Starr-030405-0052-Syncarpia ](https://commons.wikimedia.org/wiki/File:Starr-030405-0052-Syncarpia_glomulifera-habit-Makawao_Forest_Reserve-Maui_(24001319234).jpg) #9ca485; [Syncarpia glomulifera subsp.](https://commons.wikimedia.org/wiki/File:Syncarpia_glomulifera_subsp._glomulifera.jpg) #90a56c |
| 12 | Eucalyptus leucoxylon | Melb 4.0% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 0 |
| 13 | Tristaniopsis laurina | CoS 3.9% · Melb 2.8% · bush 0.4% | own | #2f4a24 | #666c5d | 84° 0.07 0.39 | words: dark green | 0 |
| 14 | Eucalyptus tereticornis | CoS 0.3% · Melb 0.1% · bush 3.9% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 2: [Eucalyptus terticornis trees](https://commons.wikimedia.org/wiki/File:Eucalyptus_terticornis_trees.jpg) #9b9b85; [Eucalyptus tereticornis tree](https://commons.wikimedia.org/wiki/File:Eucalyptus_tereticornis_tree.jpg) #858876 |
| 15 | Eucalyptus fibrosa | bush 3.8% | own | #5a7148 | #919685 | 78° 0.07 0.55 | words: green, grey-green | 1: [Eucalyptus fibrosa 7th Briga](https://commons.wikimedia.org/wiki/File:Eucalyptus_fibrosa_7th_Brigade_Park_Chermside_L1090828.jpg) #7b8057 |
| 16 | Corymbia maculata | CoS 3.1% · Melb 3.2% · bush 0.7% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 0 |
| 17 | Jacaranda mimosifolia | CoS 3.2% · Melb 0.3% | own | – | – | – | – | 1: [Jacaranda - Japan.jpg](https://commons.wikimedia.org/wiki/File:Jacaranda_-_Japan.jpg) #828b60 |
| 18 | Eucalyptus sieberi | bush 3.1% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 1: [Eucalyptus sieberi (41960734](https://commons.wikimedia.org/wiki/File:Eucalyptus_sieberi_(41960734864).jpg) #969e83 |
| 19 | Eucalyptus moluccana | bush 3.0% | own | #4b6b2f | #8e8f7c | 63° 0.08 0.52 | photographs | 3: [Eucalyptus moluccana 7th Bri](https://commons.wikimedia.org/wiki/File:Eucalyptus_moluccana_7th_Brigade_Park_Chermside_IMGP3107.jpg) #8d8b68; [Eucalyptus moluccana tree.jp](https://commons.wikimedia.org/wiki/File:Eucalyptus_moluccana_tree.jpg) #8e8f7d; [Eucalyptus moluccana habit.j](https://commons.wikimedia.org/wiki/File:Eucalyptus_moluccana_habit.jpg) #9da28f |
| 20 | Eucalyptus crebra | CoS 0.3% · bush 2.9% | own | #5a7148 | #919685 | 78° 0.07 0.55 | words: green, grey-green | 2: [Eucalyptus crebra tree.jpg](https://commons.wikimedia.org/wiki/File:Eucalyptus_crebra_tree.jpg) #6f6f5c; [Eucalyptus crebra.jpg](https://commons.wikimedia.org/wiki/File:Eucalyptus_crebra.jpg) #899076 |
| 21 | Eucalyptus camaldulensis | Melb 2.8% | own | #4b6b2f | #949881 | 70° 0.10 0.55 | photographs | 5: [Orroroo, Giant tree.JPG](https://commons.wikimedia.org/wiki/File:Orroroo,_Giant_tree.JPG) #939881; [CSIRO ScienceImage 4624 Refl](https://commons.wikimedia.org/wiki/File:CSIRO_ScienceImage_4624_Reflections_along_the_banks_of_the_River_Murray.jpg) #a2a389; [Murray River South Australia](https://commons.wikimedia.org/wiki/File:Murray_River_South_Australia.jpg) #898973; [Paschendale River Red Gum 00](https://commons.wikimedia.org/wiki/File:Paschendale_River_Red_Gum_001.JPG) #83907d; [PikiWiki Israel 11717 Kishon](https://commons.wikimedia.org/wiki/File:PikiWiki_Israel_11717_Kishon_Park_near_Kiryat_Tivon.JPG) #999b82 |
| 22 | Ulmus parvifolia | CoS 1.0% · Melb 2.7% | own | #4b6b2f | #8e9e77 | 85° 0.17 0.54 | words: green | 1: [RN Ulmus parvifolia (Hilvers](https://commons.wikimedia.org/wiki/File:RN_Ulmus_parvifolia_(Hilversum).JPG) #979f80 |
| 23 | Eucalyptus globoidea | bush 2.6% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 0 |
| 24 | Robinia pseudoacacia | CoS 2.5% · Melb 0.6% | own | #5f8239 | #a4b587 | 82° 0.24 0.62 | words: mid-green, light green | 2: [33352239 - panoramio.jpg](https://commons.wikimedia.org/wiki/File:33352239_-_panoramio.jpg) #889462; [Voorburcht, overzicht van he](https://commons.wikimedia.org/wiki/File:Voorburcht,_overzicht_van_het_voorplein,_met_de_in_1678_geplante_acacia_-_Doorwerth_-_20424067_-_RCE.jpg) #6b7a5c |
| 25 | Melia azedarach | CoS 0.1% · Melb 2.4% | own | – | – | – | – | 1: [Aqueduc du coté de bardo 5.J](https://commons.wikimedia.org/wiki/File:Aqueduc_du_cot%C3%A9_de_bardo_5.JPG) #9ea175 |
| 26 | Eucalyptus | CoS 0.2% · Melb 2.4% | own | – | #898f7b | 78° 0.08 0.52 | genus middle | 0 |
| 27 | Cupaniopsis anacardioides | CoS 2.3% · Melb 0.1% | own | – | #728152 | 79° 0.22 0.41 | photographs | 3: [Starr-090806-3962-Cupaniopsi](https://commons.wikimedia.org/wiki/File:Starr-090806-3962-Cupaniopsis_anacardioides-habit-Wailuku-Maui_(24945361486).jpg) #a3b96b; [Cupaniopsis anacardioides Ra](https://commons.wikimedia.org/wiki/File:Cupaniopsis_anacardioides_Radlk._(AM_AK299938-1).jpg) #696d58; [Cupaniopsis anacardioides.jp](https://commons.wikimedia.org/wiki/File:Cupaniopsis_anacardioides.jpg) #6e8254 |
| 28 | Eucalyptus eugenioides | bush 2.2% | own | #4b6b2f | #888e77 | 76° 0.09 0.51 | words: green | 0 |
| 29 | Callistemon viminalis | CoS 2.1% · Melb 1.7% | own | – | – | – | – | 1: [San Bartolomeo al Mare007.jp](https://commons.wikimedia.org/wiki/File:San_Bartolomeo_al_Mare007.jpg) #6f796c |
| 30 | Casuarina cunninghamiana | CoS 2.0% · Melb 0.9% · bush 0.2% | own | – | – | – | – | 2: [Casuarina cunninghamiana (16](https://commons.wikimedia.org/wiki/File:Casuarina_cunninghamiana_(16029870098).jpg) #707957; [Casuarina cunninghamiana gro](https://commons.wikimedia.org/wiki/File:Casuarina_cunninghamiana_growing_next_to_the_Wollundry_Lagoon_(3).jpg) #8fa46e |

### For T

- **The colours are the look in daylight**, the lit side of a crown at a distance in sun or bright overcast, not a
  pigment. `FOLIAGE_PULL` in `web/src/engine/species.ts` pulls every colour toward the old trees' saturation 0.2 and
  lightness 0.4. The measured colours mostly sit below that saturation, which the pull leaves alone, and above that
  lightness, which it lowers: at 0.7 a lightness of 0.49 draws at 0.43.
- **The blue comes with the light.** A crown's side lit by a clear sky rather than the sun reads blue-green in the
  photographs (hue 120–150°), and its sunlit side olive (see "What the photographs show"). If the page's light gives the
  skylit side of a crown a blue cast, the blue-green would appear where it does in life; the row's colour is the sunlit
  side.
- **A null foliage is common**: 60 species rows, among them the brush box, the broad-leaved paperbark, the
  smooth-barked apple, the jacaranda and the white cedar. The page draws them with its own default, `#5d7040` (hue 84°,
  saturation 0.27, lightness 0.35). That default is now darker than every measured row, and darker and more saturated
  than 125 of the 128 rows with a foliage colour. The group's
  measured "green" (`build.py`'s report) would be a default of the same kind as the rest; the species row's genus row,
  where it has foliage, another.
- **`tests/trees.test.ts` fails one assertion** on this table: it expects the river red gum's foliage to draw as
  `#4b6b2f`, the old palette's "green". The river red gum is now measured, `#949881` (hue 70°, saturation 0.10, lightness 0.55, from five photographs). The test is T's, so I left it.

### Decided by Viveka, 6 December 2026

- **ShareAlike photographs.** Asked whether CC BY-SA photographs could be measured, she wrote: "CC BY-SA is fine, I'm
  happy to share our copies of the photos or derivative works from them under those conditions." So `photos.py` now
  takes CC BY-SA 2.0 to 4.0 as well as CC0, public domain and CC BY (still no NonCommercial or NoDerivatives), and the
  candidates of every species row not yet measured were searched again for CC BY-SA photographs. The foliage values,
  measured from such photographs directly or through the palettes and genus middles, are shared under CC BY-SA 4.0
  (`DATA_LICENSES.md`, and the `commons` entry of the table's `sources`); the other columns keep their sources' terms.
  Later the same day she allowed any CC BY-SA source ("Yes, any CC BY-SA source"), the City of Sydney's species list
  (plan decision 8) included. This pass does not use the list.
- **Blue-green.** Asked how eucalypts should look, given that their photographs are olive-grey in sun and blue-green only
  where a clear sky lights the side in view, she chose to keep the measured colour in the table and have the light add
  the blue: T gives the sky-lit side of a crown a blue cast (see "For T").

With ShareAlike admitted, 74 of the 236 foliage photographs are CC BY-SA. 18 of the 42 measured species rows use at least one, and 18 of those would have had too few photographs without them: *Brachychiton acerifolius*, *Brachychiton discolor*, *Eucalyptus cladocalyx*, *Eucalyptus moluccana*, *Eucalyptus polyanthemos*, *Eucalyptus robusta*, *Ficus benjamina*, *Fraxinus excelsior*, *Ginkgo biloba*, *Hesperocyparis macrocarpa*, *Lagunaria patersonia*, *Libidibia ferrea*, *Livistona australis*, *Platanus orientalis*, *Platanus × hispanica*, *Pyrus calleryana*, *Ulmus procera*, *Zelkova serrata*.

### What changed in the scripts

- `photos.py` measures `"use": "foliage"` photographs (500-pixel thumbnails) and writes `measured_foliage.json`.
- `build.py`: `photo_foliage`, `foliage_agree`, `foliage_group`, `foliage_palettes`, `genus_foliage`, CIELAB helpers
  (`lab`, `lch`, `from_lch`, `lch_middle`); the report lists the palettes, what the rows saying each other word
  measure, and the taxa with too few photographs. Genus rows no longer take foliage only where their species agree.
- `rules.json`: `foliage_photo`, with `agree` and `palette`.
- `photos.json`: 236 foliage photographs of 108 taxa.
- `tests/trait-table.test.ts`: a measured foliage names at least three CC0, public-domain, CC BY or CC BY-SA photographs
  and no NC or ND licence; a
  genus row's is a weighted middle; any other names its palette.
- **Commons rate-limited the fetching.** Fetching candidates for several taxa at once drew HTTP 429 from the Commons API.
  The candidate fetcher (kept in the session's scratchpad, not in the repository) then ran one request at a time and
  waited as long as each 429's `Retry-After` asked.

## Sixth pass, 6 December 2026: crown form and leaf fall from the City of Sydney's species list

Viveka allowed any CC BY-SA source on 6 December ("Yes, any CC BY-SA source"), and the orchestrating session asked for
two columns of the City of Sydney's species list: crown form and dormancy. They now fill most of the forms the floras
left open, and settle eight species rows whose `evergreen` was null. Every cell that rests on the list names it and its
licence, CC BY-SA 4.0.

### The list

- **What it is.** The *City of Sydney Tree Species List* (City of Sydney, ArcGIS item
  [2aad56707de6411baa30819cc3128455](https://www.arcgis.com/home/item.html?id=2aad56707de6411baa30819cc3128455),
  CC BY-SA 4.0). Its layer is named `City_of_Sydney_Tree_Species_List_June23`, and its data were last edited on
  29 May 2025. It has 297 entries: genus, species, a cultivar where there is one, and two columns this pass reads:
  - `F_Shape`: Rounded 102, Oval 46, Open 40, Spreading 38, Conical/Columnar/Upright 31, Palm 16, Vase 10, Pyramidal 7,
    Weeping 4, Irregular 3;
  - `Dormancy`: Evergreen 216, Deciduous Winter 56, Deciduous Other 25.

  Nothing else is read from it. `fetch.py --only cos_list` fetches it in three requests (the item, the layer, and one
  query for all 297 rows).
- **How its names meet the rows.** An entry meets a species row through the row's name, a synonym or a council
  spelling (`species.json`), or else through the Atlas's name that `names.csv` gives that spelling. *Cupressus
  macrocarpa*, for one, meets *Hesperocyparis macrocarpa*, and *Waterhousea floribunda* meets *Syzygium floribundum*.
  Otherwise the entry names a planted species with no row, which still counts where a genus row is decided by what is
  planted. Of the 297 entries, 121 meet 107 species rows, and 174 name 172 species with no row. Two are crosses of two
  species and meet nothing (*Eucalyptus saligna × botryoides*, *Lagerstroemia indica × fauriei*).
- **A species and its cultivars.** A species' own entry (no cultivar) is used where the list has one. Otherwise its
  cultivars' entries are used, and only where they all say the same. A cell resting on cultivars says so. One row gets
  nothing for that reason: *Syzygium floribundum*, which the list has twice, as *Waterhousea floribunda* 'Spreading' and
  *Syzygium floribundum* 'Oval'.

### The rule, written once (`rules.json` `cos_list`)

| `F_Shape` | form |
|---|---|
| Rounded | round |
| Oval | oval |
| Open | open |
| Spreading | spreading |
| Vase | vase |
| Weeping | weeping |
| Palm | palm |
| Pyramidal | conical for a conifer, oval for a broadleaf |
| Conical/Columnar/Upright | conical for a conifer, oval for a broadleaf |
| Irregular | none |

- **Conifers and broadleaves.** In the contract `conical`, `tiered` and `columnar` are a conifer's cone and tiers and
  a fastigiate column, and `oval` is the upright crown. So the list's narrow shapes, 'Pyramidal' and
  'Conical/Columnar/Upright', give `conical` only to a conifer and `oval` to a broadleaf. A conifer, for this rule, is a
  tree whose family the list gives as Araucariaceae, Cupressaceae, Pinaceae or Podocarpaceae; every other family is a
  broadleaf. `conical`, `tiered` and `columnar` stay for conifers and for a tree whose flora calls it fastigiate or
  columnar. (The first version of this pass made the broadleaves columnar; see "Corrected after T drew the forms".)
- **Form.** The list gives a form only where the floras' passages and the rule for gums (`form_by_genus`) give none.
  Where both give one and they differ, the table keeps the flora's or the rule's, and the report lists the difference.
- **Evergreen.** `Dormancy` is a vote of weight 1, like Wikidata's foliage type or the Urban Tree Database's tree type.
  It is counted only where the other sources leave the row null. So no decided row changed, and a decided row's `src`
  does not cite the list. 'Evergreen' votes evergreen and 'Deciduous Winter' votes deciduous. The rule that a deciduous
  row needs two sources still holds. 'Deciduous Other' means bare in another season, without the months, so it is no
  vote: the bare months the table can give are the pooled June to August.
- **Marking.** A cell that rests on the list names it as "City of Sydney Tree Species List (City of Sydney, CC BY-SA
  4.0)", with the entries' `OBJECTID_1` and the list's own word. So do the cells that rest on such a cell:
  - a `bare` or `autumn` cell whose row the list made deciduous or evergreen;
  - a genus cell taken from species rows, one of which rests on the list;
  - a genus `evergreen` decided by what is planted, where a planted species was decided by the list.

  A test checks that every cell naming the list carries its licence, and that the list fills only `form` and `evergreen`
  and the cells resting on them. Those cells are shared under CC BY-SA 4.0, and `DATA_LICENSES.md` says so.

### Coverage, before and after

By rows:

| Column | Species rows (153), before | after | Genus rows (81), before | after |
|---|--:|--:|--:|--:|
| form | 77 | 136 | 23 | 52 |
| evergreen decided | 137 | 145 | 65 | 71 |
| bare months | 32 | 33 | 20 | 21 |

By trees, through a taxon's own row or else its genus row, as the fourth pass counted them:

| Column | City of Sydney (49,543 trees), before | after | Sydney's bush (264,848 ha), before | after | Melbourne's ten (652,283 trees), before | after |
|---|--:|--:|--:|--:|--:|--:|
| form | 31.6% | 94.6% | 84.9% | 94.6% | 50.7% | 79.5% |
| evergreen decided | 90.5% | 94.8% | 92.5% | 92.6% | 82.0% | 83.5% |

- **Form is no longer the City of Sydney's weakest column.** The list was written for the City's own street trees, and
  so gives a form to the exotic and Queensland street trees that Flora of Australia does not describe. Examples are the
  London plane, jacaranda, liquidambar, brush box and Hill's weeping fig.
- **Species rows filled (58).**
  - round (27): *Platanus × hispanica*, *Acacia melanoxylon*, *Lophostemon confertus*, *Tristaniopsis laurina*,
    *Platanus orientalis*, *Brachychiton populneus*, *Allocasuarina littoralis*, *Cupaniopsis anacardioides*, *Fraxinus
    griffithii*, *F. pennsylvanica*, *Koelreuteria paniculata*, *Magnolia grandiflora*, *Glochidion ferdinandi*,
    *Syzygium smithii*, *Fraxinus angustifolia*, *Olea europaea*, *Gleditsia triacanthos*, *Syzygium luehmannii*,
    *S. paniculatum*, *Brachychiton discolor*, *Buckinghamia celsissima*, *Melaleuca bracteata*, *Acer buergerianum*,
    *Koelreuteria bipinnata*, *Acacia binervia*, *A. decurrens*, *Hibiscus tiliaceus*;
  - oval (18): *Casuarina cunninghamiana*, *Banksia integrifolia*, *Pyrus calleryana*, *Melaleuca quinquenervia*,
    *Callistemon viminalis*, *Flindersia australis*, *Triadica sebifera*, *Populus simonii*, *Callistemon salignus*,
    *Syncarpia glomulifera*, *Harpullia pendula*, *Castanospermum australe*, and the six broadleaves the list calls
    narrow: *Brachychiton acerifolius* (Pyramidal), *Liriodendron tulipifera*, *Backhousia citriodora*, *Ceratopetalum
    gummiferum*, *Stenocarpus sinuatus* and *Elaeocarpus eumundi* (Conical/Columnar/Upright);
  - spreading (8): *Quercus palustris*, *Zelkova serrata*, *Ficus microcarpa*, *Jacaranda mimosifolia*, *Liquidambar
    styraciflua*, *Harpephyllum caffrum*, *Populus deltoides*, *Ficus obliqua*;
  - conical (2), both conifers (Araucariaceae): *Agathis robusta*, *Araucaria cunninghamii*;
  - vase (2): *Robinia pseudoacacia*, *Libidibia ferrea*;
  - open (1): *Casuarina glauca*.
- **Genus rows filled (29).** Each takes the form its species rows share, as before: Agathis conical; Backhousia,
  Castanospermum, Ceratopetalum, Flindersia, Harpullia, Hymenosporum, Liriodendron, Stenocarpus, Syncarpia and Triadica
  oval; Buckinghamia, Cupaniopsis, Gleditsia, Glochidion, Koelreuteria, Lophostemon, Magnolia, Olea,
  Platanus and Tristaniopsis round; Ficus, Harpephyllum, Jacaranda, Liquidambar, Quercus and Zelkova spreading;
  Libidibia and Robinia vase.
- **Still without a form: 17 species**, none of them on the list: *Acacia implexa*, *Melia azedarach*, *Acer ×
  freemanii*, *Banksia marginata*, *Casuarina obesa*, *Syzygium floribundum* (its two entries differ), *Acacia
  retinodes*, *Ginkgo biloba*, *Grevillea robusta*, *Agonis flexuosa*, *Pyrus ussuriensis*, *Lagunaria patersonia*,
  *Pinus radiata*, *Acer platanoides*, *Fraxinus excelsior*, *Banksia serrata* ('Irregular') and *Eucalyptus
  oblonga*. And 29 genera.
- **Evergreen settled (8 species).** Seven have no other source, and the list's 'Evergreen' decides them: *Livistona
  australis*, *Fraxinus griffithii*, *Hesperocyparis macrocarpa*, *Archontophoenix cunninghamiana* and *A. alexandrae*,
  *Harpephyllum caffrum* and *Hymenosporum flavum*. *Koelreuteria bipinnata* had Wikidata's 'deciduous plant' alone,
  and the list's 'Deciduous Winter' is its second source. It is bare June to August, from the pooled months, like the
  other deciduous rows.
- **Genus rows settled (6).** Archontophoenix, Harpephyllum, Hesperocyparis and Hymenosporum are evergreen and
  Koelreuteria deciduous, from their species rows. Cupressus is evergreen by what is planted. The list's 'Evergreen' for
  *Cupressus torulosa*, a planted species with no row (317 trees), raises the genus's decided evergreen share from 75.3%
  to 94.6%. That passes the 90% the rule asks for.

### Where the list and the table disagree, and what was kept

The table keeps its own value in every case. Where the list and the table both give a form, they agree for 32 rows and
differ for 15:

| Row | Table (from) | List |
|---|---|---|
| Corymbia citriodora | open (rule for gums) | Spreading |
| Eucalyptus microcorys | open (rule for gums) | Spreading |
| Eucalyptus racemosa | open (rule for gums) | Spreading |
| Angophora costata | spreading (VicFlora's "crown spreading") | Open |
| Angophora floribunda | spreading (flora) | Open |
| Celtis australis | spreading (flora) | Rounded |
| Pistacia chinensis | spreading (flora) | Rounded |
| Lagerstroemia indica | spreading (flora) | Vase |
| Geijera parviflora | weeping (flora) | Rounded |
| Elaeocarpus reticulatus | shrub (flora) | Conical/Columnar/Upright |
| Melaleuca linariifolia | shrub (flora) | Rounded |
| Melaleuca styphelioides | shrub (flora) | Rounded |
| Melaleuca armillaris | shrub (flora) | Rounded |
| Callistemon citrinus | shrub (flora) | Rounded |
| Leptospermum petersonii | shrub (flora) | Rounded |

- **The gums.** The list's 'Spreading' for three gums is a fair description, but `open` is the contract's word for a
  gum, so it stays.
- **The two angophoras.** Here the list says 'Open', which matches the other gums. "Check by eye" under form already
  asked whether *Angophora costata* should be `open`. The list now says so too, for both.
- **The six shrubs.** These are small trees planted in streets, which the floras describe as shrubs. The list gives
  them a crown ('Rounded' for five, 'Conical/Columnar/Upright' for the blueberry ash). That supports the doubt already
  under form, that `shrub` may draw them too low. (The blueberry ash's
  'Conical/Columnar/Upright' would now read as `oval`, a broadleaf's upright crown.) Changing them is a call for T or the orchestrating session. The rule
  was to keep the flora's value.

For `evergreen`, the list agrees with 91 species rows and 48 planted species with no row. It differs for 2 rows and 3
species with no row, and the table's value is kept:
- *Brachychiton populneus*: the table says evergreen; the list says 'Deciduous Other'.
- *Jacaranda mimosifolia*: both say deciduous; the list's 'Deciduous Other' matches the table's September, outside
  winter.
- Three planted species with no row: *Ficus virens* (the table deciduous, the list 'Evergreen'), *Flindersia
  bennettii* and *F. brayleyana* (the table evergreen, the list 'Deciduous Other').

*Celtis australis* ('Deciduous Winter') and *Ulmus parvifolia* ('Deciduous Other') stay semi-deciduous, from their
floras.

**Left null though the list speaks (4 species).** *Brachychiton acerifolius*, *B. discolor*, *Flindersia australis*
and *Libidibia ferrea* are 'Deciduous Other' in the list. Each still has one deciduous source at most. The Illawarra
flame tree drops its leaves before it flowers in late spring, not in winter. Counting the list as a deciduous vote
would have given it June to August, which is wrong for it. A `bare` of its own would need months that no allowed
source gives.

### Corrected after T drew the forms

The first version of this pass (4b9da03) read 'Conical/Columnar/Upright' as `columnar` and 'Pyramidal' as `conical`
for every tree that is not a conifer. When T drew the forms, seven broadleaves came out shaped like conifers: the
Illawarra flame tree as a cone, the NSW Christmas bush as a column across its many trees in Sydney's bush, and the
other street trees as columns. The orchestrating session decided that a broadleaf takes no conifer's form from this
list, and the rule above now makes them `oval`. These rows moved:

| Row | Was | Now | From |
|---|---|---|---|
| Brachychiton acerifolius | conical | oval | the list's 'Pyramidal', a broadleaf (Malvaceae) |
| Ceratopetalum gummiferum | columnar | oval | 'Conical/Columnar/Upright', a broadleaf (Cunoniaceae) |
| Stenocarpus sinuatus | columnar | oval | 'Conical/Columnar/Upright', a broadleaf (Proteaceae) |
| Liriodendron tulipifera | columnar | oval | 'Conical/Columnar/Upright', a broadleaf (Magnoliaceae) |
| Backhousia citriodora | columnar | oval | 'Conical/Columnar/Upright', a broadleaf (Myrtaceae) |
| Elaeocarpus eumundi | columnar | oval | 'Conical/Columnar/Upright', a broadleaf (Elaeocarpaceae) |
| Hymenosporum flavum | columnar | oval | Flora of Australia: "with a narrow canopy" (a new `form_rules` word, below) |
| genus Backhousia, Ceratopetalum, Hymenosporum, Liriodendron, Stenocarpus | columnar | oval | their one species row |

- **Where a flora speaks, the flora.** Of the seven, only the native frangipani has a flora passage that describes its
  crown: Flora of Australia's "Small to medium tree to c. 22 m high … with a narrow canopy". A narrow canopy is an
  upright crown, so `rules.json` `form_rules` now maps 'narrow canopy' to `oval`, and `cells.json` quotes the passage.
  Its form rests on the flora now, not the list, and the list's word counts among the agreements.
- **No flora for the others.** The cached floras have no page for the Illawarra flame tree, the NSW Christmas bush, the
  tulip tree, the lemon-scented myrtle or the Eumundi quandong, and Flora of Australia's page for the firewheel tree
  says only "Tree to 30 m tall". So no flora gives a truer word, such as the Christmas bush as a small tree or shrub in
  the bush, or the flame tree's own crown. They stay `oval` from the list.
- **The conifers keep the list's cone**: *Agathis robusta* and *Araucaria cunninghamii* (Araucariaceae) are `conical`.
- **A test checks it.** A species row whose form is `conical`, `tiered` or `columnar` and comes from the list must name
  a conifer family in its `src`, and the Illawarra flame tree and the Christmas bush are `oval`.
- **Nothing else moved.** Compared with 4b9da03's table, only these twelve forms (and their `src`) changed.

### Hill's fig, by Viveka's verdict

On 6 December 2026, judging T's sheet `forms-street-trees.jpg`, Viveka wrote that the trees drawn after the list's forms
are mostly better, but for Hill's fig, the flame tree and the Christmas bush the before is better. Before the list, all
three were drawn `oval`. The broadleaf rule had already made the other two `oval`, so `rules.json` `form_verdicts` now
sets *Ficus microcarpa* to `oval` over the list's 'Spreading', with her words, the date and the sheet. Its `src` keeps
the list's word as set aside. The genus Ficus stays `spreading`, from what its five species rows' sources share, and
its `src` names the verdict. A test checks that only the rows `form_verdicts` names carry a verdict. Compared with
e789ae1's table, only the fig's `form` and `src` and one clause of the genus's `src` changed.

### To look at by eye

- **Round and oval.** The list's commonest words ('Rounded' 102, 'Oval' 46), with the narrow shapes of six
  broadleaves, now give 45 species rows. If the page draws them alike, the street will look more uniform than it did
  when they were null.

### What changed in the scripts

- `fetch.py`: a `cos_list` part, which fetches the list's item, layer and rows into `inventories/cos_list/`.
- `build.py`:
  - `load_cos_list` matches the list's names to the rows;
  - `cos_value` takes a species' own entry before its cultivars;
  - `cos_form` and `cos_vote` apply `rules.json` `cos_list`;
  - `form_with_list` puts the list after the floras and the rule for gums;
  - `decide_evergreen` counts the list's vote only where the rest leave null, and its weighing moved into `settle`;
  - `mark_genus` marks the genus cells that rest on it;
  - the report has a section for the list, with every row it filled, every disagreement and what was kept.
- `rules.json`: `cos_list` (the mapping above), the list among `sources`, and the list taken out of `forbidden_sources`.
- `tests/trait-table.test.ts`: the list is no longer forbidden, and one new test checks its cells (21 tests).
- After T drew the forms:
  - `rules.json`: the narrow shapes give a conifer `conical` and a broadleaf `oval`, and `form_rules` maps 'narrow
    canopy' to `oval`;
  - `build.py`: `cos_form` chooses between them by the family, and the `src` says which ("oval for a broadleaf
    (Malvaceae)");
  - `cells.json`: the native frangipani's "with a narrow canopy" (Flora of Australia);
  - the list's test checks that only a conifer takes a narrow form from the list.
- `DATA_LICENSES.md`: the list is credited, and the cells resting on it are said to be CC BY-SA 4.0.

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

### form: 136 species, 52 genera

- **How it is read.** The habit sentence of Flora of Australia or VicFlora is mapped through `rules.json` `form_rules`
  ('spreading', 'broad-crowned', 'drooping', 'pendulous', 'rounded', 'palm', 'whorled', 'conical', 'shrub' and so on).
- **Eucalypts.** A eucalypt, corymbia or angophora that the flora calls a tree takes `open`, the contract's own word for
  a gum. That comes from `form_by_genus`, unless the text gives a form word of its own.
- **The City of Sydney's species list.** Since the sixth pass, a row that neither gives a form takes the list's
  `F_Shape`, through `rules.json` `cos_list.forms` (59 species). Where the list and a flora or the gum rule both give one
  and differ (15 rows), the table keeps the flora's or the rule's (see "Sixth pass").
- **Sources.** 58 species from the list, 37 from the rule for gums, and 41 from a flora's habit sentence.
- **Values.** open 38, round 29, spreading 23, oval 19, shrub 11, palm 6, weeping 5, conical 2, vase 2, columnar 1.
- **Shrub is my rule.** It applies only when the habit sentence names a shrub first ("Shrub or small tree") and the usual
  maximum is 10 m or less. That covers Bursaria spinosa, Acacia pycnantha, Myoporum insulare, Elaeocarpus reticulatus,
  Melaleuca linariifolia and M. styphelioides. Banksia marginata fails it and is left null. Glochidion ferdinandi
  failed it too, and since the sixth pass takes the list's 'Rounded'.
- **Nulls: 17 species**, none of them on the list (see "Sixth pass").
- **Genus rows.** 46 take a form all their species rows share, where those rows hold at least half the genus's trees
  (29 of them since the sixth pass). Four take it from a genus or family text (Araucaria tiered, from 'whorled';
  Callitris conical; Hakea and Kunzea shrub), and two from the rule for gums.
- **Check by eye:**
  - Elaeocarpus reticulatus, the melaleucas, Callistemon citrinus and Leptospermum petersonii are planted as small
    street trees, and `shrub` may draw them too low. The list gives five of them 'Rounded' (see "Sixth pass").
  - Angophora costata is `spreading`, from VicFlora's "crown spreading", where `open` would match the other gums. The
    list says 'Open'.
  - Ulmus procera is `round`.
  - The seven broadleaves the list calls narrow are `oval`, a broadleaf's upright crown (see "Corrected after T drew
    the forms" under "Sixth pass").

### evergreen, bare and semi: 145 species decided (112 evergreen, 33 deciduous), 71 genera; 2 species and 2 genera semi

- **How it is decided.** Each source votes:
  - a Flora of Australia or VicFlora species sentence (weight 2);
  - a genus or family sentence (weight 1);
  - AusTraits `leaf_phenology` (1);
  - Wikidata foliage type, P10906 (1);
  - the Urban Tree Database's tree type (1). Since the second pass, where the database has no row for the species, its row
    for the genus counts instead ("Pyrus spp."). It has such rows for five genera only: Lagerstroemia, Malus, Morus,
    Prunus and Pyrus;
  - since the sixth pass, the City of Sydney's species list's `Dormancy` (1), counted only where the other sources leave
    the row null. 'Deciduous Other' is no vote (see "Sixth pass").
- **When a tree counts as deciduous.** The deciduous weight must be greater than the evergreen weight, and at least two
  different sources must say deciduous. So every deciduous row is checked against a second source, and its `src.evergreen`
  names them all with the weights.
- **The London plane.** AusTraits calls it evergreen (ABRS_1981, one record). It is outvoted 4 to 1, and the `src` says so.
- **Nulls: 8 species.**
  - Ties or a single source:
    - Eucalyptus leucoxylon: AusTraits CPBR_2002 says deciduous, against Myrtaceae's "mostly evergreen".
    - Brachychiton acerifolius, B. discolor and Grevillea robusta: only AusTraits says deciduous. The list's 'Deciduous
      Other' for the two flame trees is no vote.
    - Flindersia australis: AusTraits says deciduous, against the genus text's "Trees, evergreen"; the list says
      'Deciduous Other'.
    - Libidibia ferrea: no source but the list's 'Deciduous Other'.
  - Semi-deciduous, since the third pass, with `semi`: Celtis australis (AusTraits says evergreen, Wikidata deciduous,
    its genus pages semi-deciduous) and Ulmus parvifolia ("Deciduous or (often in Australia) semi-deciduous").
  - Livistona australis, Fraxinus griffithii and Hesperocyparis macrocarpa, which no source decided before, are evergreen
    since the sixth pass, from the list.

  A null evergreen has `bare: []`, and T's shader draws it in leaf all year.
- **Genus rows.** 10 are null. Since the second pass a genus the species rows leave null is weighed by what is planted
  (see "Second pass"), and these are the ones that weighing still leaves null:
  - Fraxinus, Ulmus and Celtis: their species differ, or some are undecided. Ulmus and Celtis have `semi` since the
    third pass;
  - Brachychiton, Flindersia, Grevillea, Eucalyptus and Libidibia: a species row that holds much of the genus is null;
  - Hibiscus: its commonest planted species, *H. syriacus*, has only the list's 'Deciduous Winter', one source;
  - Avicennia: no species row; AusTraits holds one species of it, fewer than the all-agree rule needs, and `cells.json`
    has no genus passage for it.

  Six genus rows that were null are decided since the sixth pass: Archontophoenix, Cupressus, Harpephyllum,
  Hesperocyparis and Hymenosporum are evergreen, and Koelreuteria deciduous.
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

### foliage: 93 species, 35 genera

- **How it is read.** Since the fifth pass, from photographs of the crown in daylight where at least three serve (42
  species), else from the floras' leaf-colour words (51), read through the palette of the row's group, sclerophyll or
  other, whose "green" is measured from photographs too (see "Fifth pass"). The words are VicFlora's or Flora of
  Australia's.
- **Adult leaves.** For the eucalypts I quoted the adult leaves, where a flora describes juvenile and adult leaves apart.
- **Nulls: 60 species.** No leaf colour in an allowed source and fewer than three photographs.
- **Genus rows.** Since the fifth pass, the weighted middle of their species rows' colours where those rows cover half
  the genus (35 genera); `corymbia`, which lost its foliage in the second pass, has one again.

## Genus rows

- **Which genera have a row.** There is one for every genus with at least 200 trees in the City of Sydney's or the City
  of Melbourne's inventory, after `rules.json`'s `genus_synonyms` (59); since the second pass, for every genus with
  at least 2,000 trees in Melbourne's ten council inventories (9 more); and since the fourth, for every genus whose taxa
  carry at least 1,000 ha in Sydney's bush tally (4 more) and for the genus of every species row (9 more).
- **What a genus row takes from its species.** It takes a value its species rows share, but only where those rows cover
  at least half the genus's trees, counted in the City of Sydney and Melbourne's ten. A genus common in the bush must
  also have half its hectares there covered. Where they cover less, most of the row is left null, and `src.note` says
  why. Foliage is the exception: since the fifth pass a genus row's foliage is the weighted middle of its species rows'
  colours, not a colour they share (see "Fifth pass"). Four genus rows are left so: `acer` (its species rows cover 28% of its trees), `araucaria` (23%), `hibiscus`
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

This section is about autumn colour. Foliage is measured from photographs in another way, described under "Fifth pass";
its photographs are listed in each row's `src.foliage` and, for the commonest taxa, in that section's table.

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
6. **Size.** The file is 798 KB, 98 KB gzipped, because `src` quotes its sources at length; the fifth pass's foliage
   sources, which cite every photograph and the palette's own rows, added 111 KB, and the sixth pass's citations of the
   City of Sydney's list 41 KB. If the page should load less,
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

- **Tests.** `tests/trait-table.test.ts` passes (21 tests). In the whole suite one assertion of T's
  `tests/trees.test.ts` fails on the fifth pass's table, as expected (see "For T" under "Fifth pass"): 199 passed, 1
  failed and 48 skipped (the baked-city tests, with no baked city here).
- **Rebuild.** `build.py --check` rebuilds the table identically.
- **Hand passages.** `build.py` checks every one against the cached text, and every form and bark word against
  `rules.json`. It also checks that the pooled iNaturalist counts were taken over the genera that `rules.json` names.
- **Photographs.** I looked at each one and recorded any crop. For `show` I also painted each photograph's mask (blossom
  magenta, leaf green, the rest grey) and looked at it. For foliage, three helper agents and I looked at contact sheets
  and at a painting of each crop's measured pixels; I looked again myself at the ones the findings rest on (the bluest
  eucalypts, the Barcelona photographs).
- **The fifth pass's colours** were compared with f49efd8's for every row: every foliage colour changed, and no row lost
  one. The ShareAlike round was compared with 57963e2's table: 16 rows gained a colour and none lost one. 57
  changed: 40 rows read from words, because the sclerophyll "green" took in the new eucalypts' photographs and moved from
  `#7a806b` to `#888e77`; 8 rows that were read from words and are now measured; and 9 genus rows that weigh them.
- **What the second pass changed in the first version's rows** is listed under "What changed in the first version's
  rows", from a diff of every row against f1c4c15's table; what the fourth changed, under "What changed in the earlier
  rows", from a diff against 779b3a1's.
- **The sixth pass** was compared with fa22ff9's table for every row: 88 forms, 14 evergreens and 2 rows' bare months
  were filled, and no value was lost or changed. Every other change is a `src` that now names the list: 7 evergreen rows'
  empty `bare`, one `autumn`, and 3 genus rows' `evergreen`. The correction after T drew the forms was compared with
  4b9da03's table: the seven species and five genus forms in "Corrected after T drew the forms" moved, and nothing else.
- **Problems.** `build.py --report` lists none for the committed table.

## Not checked; to look at by eye

- The fifth pass's colours on the page. I have only seen them as swatches beside their photographs. Viveka wants to see
  sheets before a change of look is deployed; the sheet is in the shared notes folder (see "Fifth pass").
- The sixth pass's forms on the page. T draws a crown by its form, and 88 rows that had none now have one, most of
  them round or oval. That too is a change of look to show her before it is deployed.

- I have not seen the table drawn on the page: there is no baked city here with T's tile changes. The orchestrating
  session reports `semi` live in both cities since `sydney` 59bc612; I have not seen it drawn.
- Nor the bush with its new rows. Half of it now flecks white or cream in summer (see "Fourth pass"), and Christmas
  bush and coachwood flower pink, from one AusTraits record that may describe the calyx after flowering.
- Everything listed under "Check by eye" above.
- In particular, the bare months rest on 28 annotations. A tree that is deciduous here goes bare June to August in both
  cities, which is probably early for Sydney's planes. The source gives nothing better.

## Keys and permissions

The table needs no keys and no permissions. Viveka decided ShareAlike on 6 December: CC BY-SA sources may be used, and
what is derived from them is shared under CC BY-SA 4.0 and marked as such (see "Decided by Viveka" under "Fifth pass").
