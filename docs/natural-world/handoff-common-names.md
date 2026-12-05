# Common names: the councils' before the Atlas's

*5 December 2026, branch `claude/nature-melbourne-trees-211b2f`. Both cities rebaked, packed and pinned; neither deployed.*

Hyde Park's figs read "Figwood" and Hill's figs "Fig", and the rule that gave those names also gave the two cities'
commonest trees names a local would not use. The Atlas's vernacular is one name of several; the councils that list a tree
say what people there call it. The rule decided for this:

> A species' common name is the one the councils give it most often, counted by trees across both cities' inventories,
> where that name covers at least half of the trees that carry one and is not a cultivar's label or a bare genus;
> otherwise the Atlas's, as now. Where the two cities' councils differ, each city's bake takes its own councils' name.
> Hand edits stay as they are, and the rule for genera stays.

Each city takes its own councils' name, and that cost nothing: the table has a column for the city. So *Tristaniopsis
laurina* is Water Gum in Sydney (1,913 of its 1,917 named trees) and stays Kanooka in Melbourne (5,123 of 10,005, 51%: Casey,
the City of Melbourne, Port Phillip and Geelong; Water Gum is 44%).

## What was made

- `tools/bake/trees/common_names.py` counts the councils' names, tree by tree, on the trees each bake keeps, and writes
  `tools/bake/trees/common-names.csv`: for each city, every species whose name the rule changes, with the name before,
  the trees, the trees its councils name, the share and whether the city's own councils or both cities' gave it. It reads
  only the cached inventories, the two name tables and the Atlas's answers `match_names.py` cached; it asks no service.
  `python tools/bake/trees/common_names.py .geo/melbourne .geo/sydney [tables.md]` (about 20 s).
- `names.csv` is not changed. The readers take the new names through `tree_inventory.with_common(nm, city)`, a species'
  name only, after naming; a genus keeps names.csv's.
- Each reader's first half (read, name, refuse slips of units, drop pairs listed twice) is now its own function, `named()`,
  so that the counting tool sees the trees each bake keeps. `build()` calls it, then `with_common`; nothing else moved.
- `tools/bake/tests/test_common_names.py`, 11 tests: what counts as one name and what does not, the two-in-one fields, the
  rule's half and its tie, bare genera, cultivars' labels, the form shown, `with_common`, and the names the rule was decided
  on, as the table gives them.

The change: in Melbourne 173 of the 857 species change name, carried by 133,330 of the 594,499 trees named to a species
(22%); in Sydney 102 of 305 species, 12,268 of 48,881 trees (25%). Two species that had no common name gain one
(*Livistona chinensis*, Chinese Fan Palm; *Elaeodendron croceum*, Red Saffronwood, which was '-'). No genus changes name.

## How the rule is read

These choices are mine, in reading the rule; each is in the script's notes.

- **A council's name for a tree** is the common name it writes beside the botanical one. Casey writes one field, botanical
  or common; where it is a common name ('Kanooka', 'Water Gum'), that is the name. Brimbank, Hobsons Bay and Manningham give
  none, so their trees are not counted. A botanical name in the common column, a word for no name ('Not Applicable',
  'TBA'), or a botanical name misspelt as a common one ('Euonomys Japonicus') is no name. A genus alone ('Jacaranda') is a
  name, and a bare genus.
- **One name in several forms.** Forms are one name when they differ only in case, spaces, hyphens, full stops or
  apostrophes ('Lilly Pilly', 'Lilly-pilly'), in a last 'tree' ('London Plane tree'), in 'leaved' for 'leaf' ('Broad Leaf
  Paperbark'), in an abbreviation ('QLD', 'NSW', 'NZ'), in the order of the words (Glen Eira writes 'Box Brush' for 9,355
  brush boxes), or by a slip of one letter in one word of six or more ('Irish Stawberry Tree', 'Weaping Myall'). The form
  shown is the one most councils write, then the one on most trees, a possessive's apostrophe put back where another of the
  species' names has it (the City of Sydney writes 'Hills Fig'), the letter after a hyphen small as the Atlas writes it
  ('Lemon-scented'). Where the councils' name is names.csv's already, names.csv's form stays.
- **Two names in one.** The City of Melbourne, Port Phillip and the City of Sydney write 'Port Jackson or Rusty Fig',
  'Liquidamber or Sweet Gum', 'Black Locust or False Acacia'. Such a field counts as whichever of its names another
  council writes for the species or names.csv gives it, a species' name before a genus's (so 'Liquidamber or Sweet Gum' counts
  as Sweet Gum, though Wyndham and Yarra write 'Liquidamber'); one that matches none is never shown (*Washingtonia
  robusta*'s 'Mexican or Washington Palm').
- **Half.** A city's own councils' name where it covers at least half of the city's trees that carry a name; else both
  cities' councils' together; else names.csv's. Two names on exactly half each are no one name.
- **A cultivar's label** is a name in quotes; one holding a cultivar's epithet the councils write for the genus ('Capital
  Pear'); one most of whose trees are spelt with a cultivar while the species' trees spelt without one are most often given
  another; a 'Variegated' name; or a cultivar's word ('Golden', 'Purple', 'Dwarf', 'Tortured') before another of the
  species' names or the genus's ('Golden Ash', 'Golden Elm', 'Tortured Willow').
- **A bare genus** is the genus's botanical name, its common name now (names.csv, genus-common.csv, `match_names.COMMON`)
  or a one-word spelling names.csv maps to the genus alone ('Fig', 'Gum Tree', 'Liquidamber'). Not where genus-common.csv
  lent the genus the species' own name: *Lophostemon*'s Brush Box, *Melia*'s White Cedar and *Tristaniopsis*'s Kanooka are
  their species' names, not bare genera.
- **A slip of spelling** is refused: a word no other taxon's names have, within a letter or two of a word in names.csv's name
  for the species, or in one its councils write on more trees, or in one other taxa's names have ('Quangdong' for
  *Elaeocarpus eumundi*, 'Papper-bark', 'MalIe Gum', 'Smooth Arizonica Cypress').
- **Hand edits.** The two species whose common names were edited by hand in names.csv (*Alloxylon flammeum*, *Meryta
  denhamii*) keep them. A species can be kept out of the rule the same way: give its row `how` 'edited by hand: common
  name …' and run the script again.

### Two guards, beyond the rule as decided

Both are mine; the tables below list everything they refused, so that either can be struck.

- **A group's name.** A one-word name that ends the common names of two or more other taxa names a group, as a bare genus
  does: the City of Sydney's 'Ironbark' for *Eucalyptus sideroxylon*, 'Cherry', 'Mallee', 'Sallow'.
- **Another taxon's name.** A name another taxon holds is refused: one the Atlas gives that taxon, or one this table gives
  it on as many trees or more. So *Acacia melanoxylon* stays Blackwood (the councils' commonest, Black Wattle on 1,715 trees,
  is the Atlas's for *A. mearnsii*); *Eucalyptus sideroxylon* stays Mugga Ironbark in Melbourne (its councils say Red
  Ironbark on 3,249 trees, the Atlas's for *E. tricarpa* and *E. fibrosa*); *Corymbia calophylla* stays Marri. A name
  names.csv gave another taxon from a council's own words, not the Atlas's, does not hold it; those are listed below.

## The rule's own examples

| Taxon | Now | Melbourne after | Sydney after | Why |
|---|---|---|---|---|
| *Ficus macrophylla* | Figwood | Moreton Bay Fig | Moreton Bay Fig | every council that names it |
| *Ficus microcarpa* | Fig | Hill's Weeping Fig | Hill's Fig | Glen Eira's and the City of Melbourne's; the City of Sydney's |
| *Eucalyptus camaldulensis* | Red Gum | River Red Gum | River Red Gum | |
| *Melaleuca quinquenervia* | Swamp Paperbark | Broad-leaved Paperbark | Broad-leaved Paperbark | Sydney's 'Broad Leaf Paperbark' is the same name; most councils write it 'Broad-leaved' |
| *Melaleuca styphelioides* | Prickly-leaved Tea Tree | Prickly Paperbark | Prickly Paperbark | |
| *Liquidambar styraciflua* | Sweetgum | Sweetgum | Sweetgum | the councils say Sweet Gum (Melbourne 91% of the trees they name, Sydney all), which is Sweetgum in another spelling |
| *Eucalyptus viminalis* | Ribbon Gum | Manna Gum | Ribbon Gum | Sydney's one tree: its council says Ribbon Gum |
| *Platanus orientalis* | Cyprus Plane | Cyprus Plane | Oriental Plane | Melbourne's councils: Cyprus Plane 1,169 trees, Oriental Plane 644, cultivars' labels the rest; no name has half |
| *Tristaniopsis laurina* | Kanooka | Kanooka | Water Gum | each city's own councils |

Liquidambar, which many people say, is the genus's name, and the rule refuses a bare genus; it would not have had half in
any case.

## The hundred commonest taxa

Across both cities, by trees; a genus is listed with its species, its name unchanged. A name in bold changes. "Name now" is
the name in the pins `a2ecdff0b5` and `61f277cc13`, which both cities shared.

| | Taxon | Trees, Melbourne | Trees, Sydney | Name now | After, Melbourne | After, Sydney |
|--:|---|--:|--:|---|---|---|
| 1 | *Lophostemon confertus* | 24316 | 4521 | Brush Box | Brush Box | Brush Box |
| 2 | *Pyrus calleryana* | 27069 | 235 | Callery Pear | Callery Pear | Callery Pear |
| 3 | *Eucalyptus leucoxylon* | 26293 | 11 | Yellow Gum | Yellow Gum | Yellow Gum |
| 4 | *Corymbia maculata* | 20869 | 1555 | Spotted Gum | Spotted Gum | Spotted Gum |
| 5 | *Platanus × hispanica* | 17548 | 3575 | London Plane | London Plane | London Plane |
| 6 | *Tristaniopsis laurina* | 18367 | 1926 | Kanooka | Kanooka | **Water Gum** |
| 7 | *Eucalyptus camaldulensis* | 18578 | 15 | Red Gum | **River Red Gum** | **River Red Gum** |
| 8 | *Ulmus parvifolia* | 17541 | 475 | Chinese Elm | Chinese Elm | Chinese Elm |
| 9 | *Melia azedarach* | 15534 | 46 | White Cedar | White Cedar | White Cedar |
| 10 | *Eucalyptus* | 15464 | 115 | Gum Trees | Gum Trees | Gum Trees |
| 11 | *Melaleuca linariifolia* | 12764 | 266 | Snow-in Summer | **Flax Leaf Paperbark** | Snow-in Summer |
| 12 | *Callistemon viminalis* | 11247 | 1022 | Weeping Bottlebrush | Weeping Bottlebrush | Weeping Bottlebrush |
| 13 | *Eucalyptus melliodora* | 11859 | 27 | Yellow Box | Yellow Box | Yellow Box |
| 14 | *Angophora costata* | 10262 | 1371 | Sydney Red Gum | **Smooth-barked Apple Myrtle** | Sydney Red Gum |
| 15 | *Allocasuarina verticillata* | 10646 |  | Drooping Sheoak | Drooping Sheoak |  |
| 16 | *Callistemon* | 10051 |  | Bottlebrushes | Bottlebrushes |  |
| 17 | *Eucalyptus sideroxylon* | 9515 | 225 | Mugga Ironbark | Mugga Ironbark | Mugga Ironbark |
| 18 | *Lagerstroemia indica* | 8741 | 984 | Crepe Myrtle | Crepe Myrtle | Crepe Myrtle |
| 19 | *Eucalyptus cladocalyx* | 9452 | 1 | Sugar Gum | Sugar Gum | Sugar Gum |
| 20 | *Melaleuca styphelioides* | 8926 | 251 | Prickly-leaved Tea Tree | **Prickly Paperbark** | **Prickly Paperbark** |
| 21 | *Corymbia ficifolia* | 8795 | 45 | Red-flowering Gum | **Flowering Gum** | **Flowering Gum** |
| 22 | *Corymbia citriodora* | 7943 | 815 | Lemon-scented Gum | Lemon-scented Gum | Lemon-scented Gum |
| 23 | *Melaleuca armillaris* | 8566 | 50 | Giant Honey Myrtle | **Bracelet Honey Myrtle** | **Bracelet Honey Myrtle** |
| 24 | *Eucalyptus mannifera* | 7609 | 2 | Brittle Gum | Brittle Gum | Brittle Gum |
| 25 | *Prunus cerasifera* | 7596 | 5 | Cherry-plum | Cherry-plum | Cherry-plum |
| 26 | *Acacia implexa* | 7426 |  | Hickory Wattle | **Lightwood Wattle** |  |
| 27 | *Callistemon salignus* | 7253 | 116 | Willow Bottlebrush | Willow Bottlebrush | Willow Bottlebrush |
| 28 | *Eucalyptus scoparia* | 7133 | 91 | Wallangarra White Gum | Wallangarra White Gum | **Willow Gum** |
| 29 | *Agonis flexuosa* | 6885 | 57 | Willow Myrtle | Willow Myrtle | Willow Myrtle |
| 30 | *Fraxinus angustifolia* | 6737 | 171 | Desert Ash | Desert Ash | Desert Ash |
| 31 | *Acer* | 6799 | 2 | Maple | Maple | Maple |
| 32 | *Quercus palustris* | 6536 | 45 | Pin Oak | Pin Oak | Pin Oak |
| 33 | *Casuarina cunninghamiana* | 5545 | 1015 | River She-oak | River She-oak | River She-oak |
| 34 | *Olea europaea* | 6215 | 170 | Common Olive | Common Olive | Common Olive |
| 35 | *Pyrus ussuriensis* | 5658 | 39 | Manchurian Pear | Manchurian Pear | Manchurian Pear |
| 36 | *Gleditsia triacanthos* | 5475 | 125 | Honey Locust | Honey Locust | Honey Locust |
| 37 | *Eucalyptus polyanthemos* | 5594 |  | Red Box | Red Box |  |
| 38 | *Acacia melanoxylon* | 5239 | 13 | Blackwood | Blackwood | Blackwood |
| 39 | *Ulmus procera* | 5043 | 3 | English Elm | English Elm | English Elm |
| 40 | *Robinia pseudoacacia* | 3730 | 1224 | Black Locust | Black Locust | Black Locust |
| 41 | *Fraxinus* | 4798 | 2 | Ash | Ash | Ash |
| 42 | *Platanus orientalis* | 4124 | 420 | Cyprus Plane | Cyprus Plane | **Oriental Plane** |
| 43 | *Callistemon citrinus* | 4168 | 53 | Crimson Bottlebrush | Crimson Bottlebrush | Crimson Bottlebrush |
| 44 | *Quercus robur* | 4201 | 11 | English Oak | English Oak | English Oak |
| 45 | *Melaleuca quinquenervia* | 513 | 3468 | Swamp Paperbark | **Broad-leaved Paperbark** | **Broad-leaved Paperbark** |
| 46 | *Banksia integrifolia* | 3490 | 381 | Coast Banksia | **Coastal Banksia** | **Coastal Banksia** |
| 47 | *Zelkova serrata* | 3402 | 357 | Japanese Zelkova | Japanese Zelkova | Japanese Zelkova |
| 48 | *Lagunaria patersonia* | 3661 | 51 | Norfolk Island Hibiscus | **Pyramid Tree** | **Cow Itch Tree** |
| 49 | *Pittosporum undulatum* | 3583 | 40 | Sweet Pittosporum | Sweet Pittosporum | Sweet Pittosporum |
| 50 | *Jacaranda mimosifolia* | 2039 | 1564 | Jacaranda | Jacaranda | Jacaranda |
| 51 | *Syzygium floribundum* | 2876 | 627 | Weeping Lilly Pilly | Weeping Lilly Pilly | Weeping Lilly Pilly |
| 52 | *Acacia mearnsii* | 3368 |  | Black Wattle | Black Wattle |  |
| 53 | *Syzygium smithii* | 2856 | 197 | Lilly Pilly | Lilly Pilly | Lilly Pilly |
| 54 | *Cupressus* | 2910 | 1 | Cypress | Cypress | Cypress |
| 55 | *Prunus* | 2854 | 8 | Plum | Plum | Plum |
| 56 | *Betula pendula* | 2770 |  | Silver Birch | Silver Birch |  |
| 57 | *Eucalyptus nicholii* | 2707 | 14 | Narrow-leaved Black Peppermint | **Willow Leaf Peppermint** | **Willow Leaf Peppermint** |
| 58 | *Bursaria spinosa* | 2628 |  | Sweet Native Blackthorn | **Sweet Bursaria** |  |
| 59 | *Allocasuarina littoralis* | 2450 | 93 | Black Sheoak | Black Sheoak | Black Sheoak |
| 60 | *Phoenix canariensis* | 2303 | 130 | Canary Island Palm | **Canary Island Date Palm** | **Canary Island Date Palm** |
| 61 | *Pinus radiata* | 2418 | 5 | Radiata Pine | **Monterey Pine** | **Monterey Pine** |
| 62 | *Fraxinus pennsylvanica* | 1835 | 570 | Green Ash | Green Ash | Green Ash |
| 63 | *Hesperocyparis macrocarpa* | 2380 | 16 | Monterey Cypress | Monterey Cypress | Monterey Cypress |
| 64 | *Eucalyptus microcarpa* | 2335 | 4 | Grey Box | Grey Box | Grey Box |
| 65 | *Liquidambar styraciflua* | 1886 | 439 | Sweetgum | Sweetgum | Sweetgum |
| 66 | *Schinus molle* | 2198 | 75 | Pepper-tree | **Peppercorn Tree** | **Peppercorn Tree** |
| 67 | *Acer platanoides* | 2251 | 9 | Norway Maple | Norway Maple | **Norwegian Maple** |
| 68 | *Acacia pycnantha* | 2181 |  | Golden Wattle | Golden Wattle |  |
| 69 | *Ulmus × hollandica* | 2179 |  | Dutch Elm | Dutch Elm |  |
| 70 | *Eucalyptus viminalis* | 2174 | 1 | Ribbon Gum | **Manna Gum** | Ribbon Gum |
| 71 | *Casuarina glauca* | 1722 | 445 | Swamp Oak | **Grey Sheoak** | Swamp Oak |
| 72 | *Pistacia chinensis* | 1438 | 717 | Chinese Pistachio | Chinese Pistachio | **Chinese Pistacia** |
| 73 | *Ficus microcarpa* | 1301 | 822 | Fig | **Hill's Weeping Fig** | **Hill's Fig** |
| 74 | *Fraxinus excelsior* | 2032 | 40 | European Ash | European Ash | **English Ash** |
| 75 | *Corymbia eximia* | 1855 | 182 | Yellow Bloodwood | Yellow Bloodwood | Yellow Bloodwood |
| 76 | *Cupaniopsis anacardioides* | 780 | 1154 | Tuckeroo | Tuckeroo | Tuckeroo |
| 77 | *Acacia* | 1882 | 24 | Wattle | Wattle | Wattle |
| 78 | *Grevillea robusta* | 1784 | 76 | Silky Oak | Silky Oak | Silky Oak |
| 79 | *Brachychiton populneus* | 1813 | 29 | Kurrajong | Kurrajong | Kurrajong |
| 80 | *Fraxinus griffithii* | 1219 | 580 | Evergreen Ash | Evergreen Ash | Evergreen Ash |
| 81 | *Acer negundo* | 1740 | 52 | Box-elder Maple | **Box Elder** | Box-elder Maple |
| 82 | *Acer rubrum* | 1751 | 4 | Red Maple | Red Maple | Red Maple |
| 83 | *Ulmus minor* | 1728 |  | Smooth-leaved Elm | Smooth-leaved Elm |  |
| 84 | *Eucalyptus pauciflora* | 1640 |  | White Sally | **Snow Gum** |  |
| 85 | *Eucalyptus botryoides* | 1324 | 314 | Southern Mahogany | Southern Mahogany | Southern Mahogany |
| 86 | *Celtis australis* | 1006 | 566 | European Nettle Tree | European Nettle Tree | **Nettle Tree** |
| 87 | *Eucalyptus ovata* | 1571 |  | Swamp Gum | Swamp Gum |  |
| 88 | *Acacia dealbata* | 1558 |  | Silver Wattle | Silver Wattle |  |
| 89 | *Acer × freemanii* | 1545 |  | Freeman Maple | Freeman Maple |  |
| 90 | *Myoporum insulare* | 1543 |  | Common Boobialla | **Boobialla** |  |
| 91 | *Brachychiton acerifolius* | 1245 | 276 | Illawarra Flame Tree | **Flame Tree** | **Flame Tree** |
| 92 | *Hakea salicifolia* | 1508 |  | Willow-leaved Hakea | **Willow Hakea** |  |
| 93 | *Ulmus* | 1419 |  | Elm | Elm |  |
| 94 | *Elaeocarpus reticulatus* | 412 | 979 | Blueberry Ash | Blueberry Ash | Blueberry Ash |
| 95 | *Prunus serrulata* | 1383 |  | Japanese Cherry | **Japanese Flowering Cherry** |  |
| 96 | *Ulmus glabra* | 1331 | 18 | Wych Elm | Wych Elm | Wych Elm |
| 97 | *Ficus macrophylla* | 981 | 362 | Figwood | **Moreton Bay Fig** | **Moreton Bay Fig** |
| 98 | *Melaleuca nesophila* | 1333 |  | Showy Honey Myrtle | Showy Honey Myrtle |  |
| 99 | *Prunus × blireana* | 1307 | 8 | Purple-Leaved Plum | Purple-Leaved Plum | Purple-Leaved Plum |
| 100 | *Araucaria heterophylla* | 1282 | 31 | Norfolk Island Pine | Norfolk Island Pine | Norfolk Island Pine |

## Every taxon of more than 200 trees whose name changes

More than 200 trees across both cities; a row for each city where the name changes, with that city's trees. "Trees the
councils name" counts the trees whose council gives any common name, the half's denominator; the share is the new name's.

| Taxon | City | Trees | Name now | Name after | Trees the councils name | Share | Counted in |
|---|---|--:|---|---|--:|--:|---|
| *Tristaniopsis laurina* | Sydney | 1926 | Kanooka | Water Gum | 1917 | 1.00 | its own councils |
| *Eucalyptus camaldulensis* | Melbourne | 18578 | Red Gum | River Red Gum | 12688 | 1.00 | its own councils |
| *Eucalyptus camaldulensis* | Sydney | 15 | Red Gum | River Red Gum | 15 | 0.53 | its own councils |
| *Melaleuca linariifolia* | Melbourne | 12764 | Snow-in Summer | Flax Leaf Paperbark | 7500 | 0.55 | its own councils |
| *Angophora costata* | Melbourne | 10262 | Sydney Red Gum | Smooth-barked Apple Myrtle | 5326 | 0.60 | its own councils |
| *Melaleuca styphelioides* | Melbourne | 8926 | Prickly-leaved Tea Tree | Prickly Paperbark | 3531 | 0.56 | its own councils |
| *Melaleuca styphelioides* | Sydney | 251 | Prickly-leaved Tea Tree | Prickly Paperbark | 251 | 0.99 | its own councils |
| *Corymbia ficifolia* | Melbourne | 8795 | Red-flowering Gum | Flowering Gum | 3811 | 0.68 | its own councils |
| *Corymbia ficifolia* | Sydney | 45 | Red-flowering Gum | Flowering Gum | 45 | 0.78 | its own councils |
| *Melaleuca armillaris* | Melbourne | 8566 | Giant Honey Myrtle | Bracelet Honey Myrtle | 1941 | 0.68 | its own councils |
| *Melaleuca armillaris* | Sydney | 50 | Giant Honey Myrtle | Bracelet Honey Myrtle | 50 | 0.96 | its own councils |
| *Acacia implexa* | Melbourne | 7426 | Hickory Wattle | Lightwood Wattle | 3162 | 0.51 | its own councils |
| *Eucalyptus scoparia* | Sydney | 91 | Wallangarra White Gum | Willow Gum | 91 | 0.96 | its own councils |
| *Platanus orientalis* | Sydney | 420 | Cyprus Plane | Oriental Plane | 420 | 0.96 | its own councils |
| *Melaleuca quinquenervia* | Melbourne | 513 | Swamp Paperbark | Broad-leaved Paperbark | 266 | 0.51 | its own councils |
| *Melaleuca quinquenervia* | Sydney | 3468 | Swamp Paperbark | Broad-leaved Paperbark | 3462 | 1.00 | its own councils |
| *Banksia integrifolia* | Melbourne | 3490 | Coast Banksia | Coastal Banksia | 2842 | 0.88 | its own councils |
| *Banksia integrifolia* | Sydney | 381 | Coast Banksia | Coastal Banksia | 372 | 1.00 | its own councils |
| *Lagunaria patersonia* | Melbourne | 3661 | Norfolk Island Hibiscus | Pyramid Tree | 1755 | 0.61 | its own councils |
| *Lagunaria patersonia* | Sydney | 51 | Norfolk Island Hibiscus | Cow Itch Tree | 51 | 0.98 | its own councils |
| *Eucalyptus nicholii* | Melbourne | 2707 | Narrow-leaved Black Peppermint | Willow Leaf Peppermint | 978 | 0.51 | its own councils |
| *Eucalyptus nicholii* | Sydney | 14 | Narrow-leaved Black Peppermint | Willow Leaf Peppermint | 14 | 0.50 | its own councils |
| *Bursaria spinosa* | Melbourne | 2628 | Sweet Native Blackthorn | Sweet Bursaria | 1983 | 1.00 | its own councils |
| *Phoenix canariensis* | Melbourne | 2303 | Canary Island Palm | Canary Island Date Palm | 1880 | 1.00 | its own councils |
| *Phoenix canariensis* | Sydney | 130 | Canary Island Palm | Canary Island Date Palm | 129 | 1.00 | its own councils |
| *Pinus radiata* | Melbourne | 2418 | Radiata Pine | Monterey Pine | 379 | 1.00 | its own councils |
| *Pinus radiata* | Sydney | 5 | Radiata Pine | Monterey Pine | 5 | 1.00 | its own councils |
| *Schinus molle* | Melbourne | 2198 | Pepper-tree | Peppercorn Tree | 1630 | 0.98 | its own councils |
| *Schinus molle* | Sydney | 75 | Pepper-tree | Peppercorn Tree | 75 | 1.00 | its own councils |
| *Acer platanoides* | Sydney | 9 | Norway Maple | Norwegian Maple | 9 | 0.89 | its own councils |
| *Eucalyptus viminalis* | Melbourne | 2174 | Ribbon Gum | Manna Gum | 1228 | 0.80 | its own councils |
| *Casuarina glauca* | Melbourne | 1722 | Swamp Oak | Grey Sheoak | 553 | 0.99 | its own councils |
| *Pistacia chinensis* | Sydney | 717 | Chinese Pistachio | Chinese Pistacia | 710 | 1.00 | its own councils |
| *Ficus microcarpa* | Melbourne | 1301 | Fig | Hill's Weeping Fig | 1114 | 0.90 | its own councils |
| *Ficus microcarpa* | Sydney | 822 | Fig | Hill's Fig | 812 | 1.00 | its own councils |
| *Fraxinus excelsior* | Sydney | 40 | European Ash | English Ash | 40 | 0.65 | its own councils |
| *Acer negundo* | Melbourne | 1740 | Box-elder Maple | Box Elder | 951 | 0.69 | its own councils |
| *Eucalyptus pauciflora* | Melbourne | 1640 | White Sally | Snow Gum | 1046 | 0.67 | its own councils |
| *Celtis australis* | Sydney | 566 | European Nettle Tree | Nettle Tree | 560 | 0.86 | its own councils |
| *Myoporum insulare* | Melbourne | 1543 | Common Boobialla | Boobialla | 844 | 0.98 | its own councils |
| *Brachychiton acerifolius* | Melbourne | 1245 | Illawarra Flame Tree | Flame Tree | 877 | 0.99 | its own councils |
| *Brachychiton acerifolius* | Sydney | 276 | Illawarra Flame Tree | Flame Tree | 264 | 0.99 | its own councils |
| *Hakea salicifolia* | Melbourne | 1508 | Willow-leaved Hakea | Willow Hakea | 443 | 0.71 | its own councils |
| *Prunus serrulata* | Melbourne | 1383 | Japanese Cherry | Japanese Flowering Cherry | 678 | 0.91 | its own councils |
| *Ficus macrophylla* | Melbourne | 981 | Figwood | Moreton Bay Fig | 938 | 1.00 | its own councils |
| *Ficus macrophylla* | Sydney | 362 | Figwood | Moreton Bay Fig | 362 | 1.00 | its own councils |
| *Allocasuarina torulosa* | Melbourne | 1240 | Forest Oak | Rose Sheoak | 837 | 0.70 | its own councils |
| *Allocasuarina torulosa* | Sydney | 12 | Forest Oak | Rose Sheoak | 12 | 1.00 | its own councils |
| *Cupressus sempervirens* | Melbourne | 1218 | Pencil Pine | Italian Cypress | 562 | 0.69 | its own councils |
| *Cupressus sempervirens* | Sydney | 19 | Pencil Pine | Italian Cypress | 19 | 0.95 | its own councils |
| *Acacia floribunda* | Melbourne | 1078 | White Sally | Gossamer Wattle | 388 | 0.69 | its own councils |
| *Acacia floribunda* | Sydney | 16 | White Sally | Gossamer Wattle | 16 | 0.75 | its own councils |
| *Pittosporum tenuifolium* | Melbourne | 1003 | Tawhiwhi | Kohuhu | 344 | 0.63 | its own councils |
| *Eucalyptus spathulata* | Melbourne | 934 | Swamp Gimlet | Swamp Mallet | 212 | 0.70 | its own councils |
| *Eucalyptus goniocalyx* | Melbourne | 923 | Bundy | Long-leaved Box | 36 | 0.81 | its own councils |
| *Leptospermum laevigatum* | Melbourne | 897 | Coast Tea-tree | Coastal Tea Tree | 786 | 0.90 | its own councils |
| *Leptospermum laevigatum* | Sydney | 14 | Coast Tea-tree | Coastal Tea Tree | 14 | 1.00 | its own councils |
| *Melaleuca lanceolata* | Melbourne | 903 | Dryland Tea-tree | Moonah | 380 | 1.00 | its own councils |
| *Flindersia australis* | Melbourne | 249 | Crow's Ash | Australian Teak | 249 | 1.00 | its own councils |
| *Ginkgo biloba* | Melbourne | 720 | Common Ginkgo | Maidenhair Tree | 534 | 0.89 | its own councils |
| *Ginkgo biloba* | Sydney | 62 | Common Ginkgo | Maidenhair Tree | 61 | 1.00 | its own councils |
| *Hymenosporum flavum* | Melbourne | 697 | Native Frangipani | Australian Frangipani | 517 | 0.61 | its own councils |
| *Hymenosporum flavum* | Sydney | 75 | Native Frangipani | Australian Frangipani | 75 | 0.99 | its own councils |
| *Acacia longifolia* | Melbourne | 714 | Sallow Wattle | Coastal Wattle | 473 | 0.58 | its own councils |
| *Acacia longifolia* | Sydney | 15 | Sallow Wattle | Sydney Golden Wattle | 14 | 0.50 | its own councils |
| *Syzygium australe* | Melbourne | 670 | Scrub Cherry | Brush Cherry | 572 | 1.00 | its own councils |
| *Ligustrum lucidum* | Melbourne | 721 | Large-leaved Privet | Glossy Privet | 256 | 0.58 | its own councils |
| *Ligustrum lucidum* | Sydney | 1 | Large-leaved Privet | Glossy Privet | 256 | 0.58 | both cities |
| *Metrosideros excelsa* | Melbourne | 661 | New Zealand Christmas Bush | Pohutukawa | 411 | 0.82 | its own councils |
| *Eucalyptus pulchella* | Melbourne | 636 | Narrow-leaved Peppermint | White Peppermint | 270 | 0.99 | its own councils |
| *Eucalyptus pulchella* | Sydney | 1 | Narrow-leaved Peppermint | White Peppermint Gum | 1 | 1.00 | its own councils |
| *Triadica sebifera* | Melbourne | 105 | Chinese Tallowood | Chinese Tallow Tree | 96 | 1.00 | its own councils |
| *Triadica sebifera* | Sydney | 508 | Chinese Tallowood | Chinese Tallow Tree | 508 | 1.00 | its own councils |
| *Photinia glabra* | Sydney | 3 | Japanese Photinia | Chinese Hawthorn | 3 | 1.00 | its own councils |
| *Angophora floribunda* | Sydney | 179 | Rough-barked Apple | Rough-barked Apple Myrtle | 175 | 0.91 | its own councils |
| *Agathis robusta* | Melbourne | 386 | Queensland Kauri | Queensland Kauri Pine | 374 | 0.91 | its own councils |
| *Cedrus deodara* | Melbourne | 559 | Deodar Cedar | Deodar | 435 | 0.74 | its own councils |
| *Cedrus deodara* | Sydney | 2 | Deodar Cedar | Himalayan Cedar | 2 | 1.00 | its own councils |
| *Casuarina obesa* | Sydney | 2 | Swamp Sheoak | Western Swamp Oak | 2 | 1.00 | its own councils |
| *Cotoneaster glaucophyllus* | Melbourne | 479 | Large-leaf Cotoneaster | Glaucous Cotoneaster | 97 | 0.55 | its own councils |
| *Syzygium paniculatum* | Melbourne | 330 | Magenta Lilly Pilly | Magenta Cherry | 173 | 0.61 | its own councils |
| *Prunus domestica* | Melbourne | 451 | Plum | European Plum | 2 | 1.00 | its own councils |
| *Washingtonia filifera* | Melbourne | 414 | Cotton Palm | Petticoat Palm | 343 | 0.96 | its own councils |
| *Washingtonia filifera* | Sydney | 23 | Cotton Palm | Petticoat Palm | 22 | 1.00 | its own councils |
| *Eucalyptus macrandra* | Melbourne | 396 | Flowering Marlock | River Yate | 110 | 0.84 | its own councils |
| *Quercus acutissima* | Melbourne | 377 | Sawthorn Oak | Japanese Chestnut Oak | 377 | 0.94 | its own councils |
| *Quercus acutissima* | Sydney | 13 | Sawthorn Oak | Sawtooth Oak | 13 | 0.92 | its own councils |
| *Melaleuca bracteata* | Melbourne | 258 | River Tea-tree | Black Tea-tree | 83 | 0.76 | its own councils |
| *Cupressus torulosa* | Sydney | 12 | Bhutan Cypress | Himalayan Cypress | 12 | 0.92 | its own councils |
| *Myrsine howittiana* | Melbourne | 303 | Brush Muttonwood | Mutton-wood | 303 | 1.00 | its own councils |
| *Myrsine howittiana* | Sydney | 3 | Brush Muttonwood | Mutton-wood | 3 | 1.00 | its own councils |
| *Eucalyptus grandis* | Sydney | 125 | Flooded Gum | Rose Gum | 125 | 0.99 | its own councils |
| *Cordyline australis* | Melbourne | 281 | New Zealand Cabbage-tree | Cabbage Tree | 154 | 0.90 | its own councils |
| *Cordyline australis* | Sydney | 12 | New Zealand Cabbage-tree | Cabbage Tree | 12 | 0.83 | its own councils |
| *Eucalyptus obliqua* | Melbourne | 279 | Messmate Stringybark | Messmate | 52 | 0.77 | its own councils |
| *Buckinghamia celsissima* | Melbourne | 160 | Ivory Curl | Ivy Curl | 160 | 0.90 | its own councils |
| *Backhousia citriodora* | Melbourne | 67 | Lemon Ironwood | Lemon Scented Myrtle | 66 | 1.00 | its own councils |
| *Backhousia citriodora* | Sydney | 204 | Lemon Ironwood | Lemon Scented Myrtle | 202 | 0.98 | its own councils |
| *Pittosporum phillyreoides* | Melbourne | 219 | Berrigan | Native Apricot | 50 | 0.94 | its own councils |
| *Ficus carica* | Melbourne | 213 | Edible Fig | Common Fig | 69 | 0.70 | its own councils |
| *Brachychiton discolor* | Melbourne | 64 | Lacebark Tree | Queensland Lacebark | 62 | 0.58 | its own councils |
| *Brachychiton discolor* | Sydney | 142 | Lacebark Tree | Queensland Lacebark | 141 | 0.85 | its own councils |
| *Brachychiton rupestris* | Melbourne | 172 | Queensland Rattle Tree | Queensland Bottle Tree | 130 | 0.55 | its own councils |
| *Brachychiton rupestris* | Sydney | 31 | Queensland Rattle Tree | Queensland Bottle Tree | 31 | 1.00 | its own councils |

## Names I think worse

Where many trees change:

- *Brachychiton acerifolius*, Flame Tree (both cities): less exact than Illawarra Flame Tree; 'flame tree' names other
  trees too.
- *Pistacia chinensis*, Chinese Pistacia (Sydney, 717 trees): the City of Sydney's own wording; Chinese Pistachio is usual.
- *Celtis australis*, Nettle Tree (Sydney, 566): less exact than European Nettle Tree.
- *Pinus radiata*, Monterey Pine (Melbourne, 2,418; the councils name 379): right, but Australians mostly say radiata pine.
- *Corymbia ficifolia*, Flowering Gum (both): less exact than Red-flowering Gum.
- *Cupressus sempervirens*, Italian Cypress (Melbourne, 1,218): right, but people here say pencil pine.
- *Acacia longifolia*, Coastal Wattle (Melbourne, 714): more the subspecies *sophorae*'s name than the species'.
- *Lagunaria patersonia*, Pyramid Tree (Melbourne) and Cow Itch Tree (Sydney, 51): both used locally, both less known
  than Norfolk Island Hibiscus. Flagged, not judged.
- *Casuarina glauca*, Grey Sheoak (Melbourne, 1,722 trees, 553 of them named, nearly all by the City of Melbourne): in use,
  but less known than Swamp Oak, which Sydney keeps.

Where few do:

- *Buckinghamia celsissima*, Ivy Curl (Melbourne, 160): a slip for Ivory Curl that the spelling check cannot catch, since
  'ivy' is a word.
- *Ficus platypoda*, Toromeo (Melbourne, 109, one council): a name I cannot confirm; Rock Fig is usual.
- *Tipuana tipu*, Tipa (Melbourne, 26): a slip.
- *Prunus lusitanica*, Portugese Laurel (Melbourne, 35), and *Quercus lusitanica*, Portugese Oak (Sydney, 11): misspelt,
  though better names than names.csv's (Cherry-laurel is *P. laurocerasus*).
- *Strelitzia nicolai*, Bird of Paradise (Sydney, 44): usually *S. reginae*'s name; Giant Bird of Paradise was better.
- *Citrus × aurantium*, Grapefruit (Melbourne, 4): wrong; that is *C. × paradisi*.
- *Acer platanoides*, Norwegian Maple (Sydney, 9); *Photinia glabra*, Chinese Hawthorn (Sydney, 3; *P. serratifolia*'s
  name); *Hibiscus rosa-sinensis*, Rose of China (Melbourne, 4, one tree named); *Betula nigra*, Black Birch (Sydney, 5).

Each can be kept out of the rule by a hand edit to its names.csv row, as above.

## Species of more than 200 trees whose councils' name was refused

More than 200 trees across both cities. Leaving out those whose councils agree with names.csv's name and those no council
names.

| Taxon | City | Trees | Name kept | Why |
|---|---|--:|---|---|
| *Eucalyptus sideroxylon* | Melbourne | 9515 | Mugga Ironbark | another taxon's name (Red Ironbark: Eucalyptus fibrosa, Eucalyptus tricarpa) |
| *Eucalyptus sideroxylon* | Sydney | 225 | Mugga Ironbark | a group's name (Ironbark) |
| *Prunus cerasifera* | Melbourne | 7596 | Cherry-plum | a cultivar's label (Purple-leaved Cherry Plum) |
| *Prunus cerasifera* | Sydney | 5 | Cherry-plum | here no name for more than half (2 of 4); both cities a cultivar's label (Purple-leaved Cherry Plum) |
| *Eucalyptus scoparia* | Melbourne | 7133 | Wallangarra White Gum | here no name for more than half (1760 of 4037); both cities no name for more than half (1847 of 4128) |
| *Olea europaea* | Melbourne | 6215 | Common Olive | a bare genus (Olive) |
| *Olea europaea* | Sydney | 170 | Common Olive | a bare genus (Olive) |
| *Gleditsia triacanthos* | Melbourne | 5475 | Honey Locust | here no name for more than half (1421 of 3417); both cities no name for more than half (1462 of 3542) |
| *Gleditsia triacanthos* | Sydney | 125 | Honey Locust | here a cultivar's label (Golden Honeylocust); both cities no name for more than half (1462 of 3542) |
| *Acacia melanoxylon* | Melbourne | 5239 | Blackwood | another taxon's name (Black Wattle: Acacia mearnsii, Callicoma serratifolia) |
| *Acacia melanoxylon* | Sydney | 13 | Blackwood | another taxon's name (Black Wattle: Acacia mearnsii, Callicoma serratifolia) |
| *Robinia pseudoacacia* | Sydney | 1224 | Black Locust | here a cultivar's label (Golden Robinia); both cities no name for more than half (1258 of 3211) |
| *Platanus orientalis* | Melbourne | 4124 | Cyprus Plane | here no name for more than half (1169 of 2785); both cities no name for more than half (1170 of 3205) |
| *Fraxinus excelsior* | Melbourne | 2032 | European Ash | a cultivar's label (Golden Ash) |
| *Ulmus minor* | Melbourne | 1728 | Smooth-leaved Elm | a cultivar's label (English Elm) |
| *Eucalyptus botryoides* | Melbourne | 1324 | Southern Mahogany | here no name for more than half (301 of 719); both cities no name for more than half (301 of 1028) |
| *Eucalyptus botryoides* | Sydney | 314 | Southern Mahogany | another taxon's name (Swamp Mahogany: Eucalyptus robusta) |
| *Ulmus glabra* | Melbourne | 1331 | Wych Elm | a cultivar's label (Golden Elm) |
| *Ulmus glabra* | Sydney | 18 | Wych Elm | here no name for more than half (7 of 18); both cities a cultivar's label (Golden Elm) |
| *Liriodendron tulipifera* | Melbourne | 233 | Tulip Poplar | a bare genus (Tulip Tree) |
| *Liriodendron tulipifera* | Sydney | 494 | Tulip Poplar | a bare genus (Tulip Tree) |
| *Washingtonia robusta* | Melbourne | 467 | Washington Fan Palm | two names in one (Mexican or Washington Palm) |
| *Washingtonia robusta* | Sydney | 252 | Washington Fan Palm | two names in one (Mexican or Washington Palm) |
| *Pittosporum eugenioides* | Melbourne | 661 | Tarata | a cultivar's label (Variegated Pittosporum) |
| *Eucalyptus conferruminata* | Melbourne | 653 | Bald Island Marlock | another taxon's name (Bushy Yate: Eucalyptus lehmannii) |
| *Photinia glabra* | Melbourne | 607 | Japanese Photinia | here no name for more than half (111 of 295); both cities no name for more than half (111 of 298) |
| *Syzygium paniculatum* | Sydney | 148 | Magenta Lilly Pilly | another taxon's name (Brush Cherry: Syzygium australe) |
| *Stenocarpus sinuatus* | Melbourne | 284 | Wheel Of Fire | a bare genus (Firewheel Tree) |
| *Stenocarpus sinuatus* | Sydney | 159 | Wheel Of Fire | a bare genus (Firewheel Tree) |
| *Thuja occidentalis* | Melbourne | 424 | Northern White Cedar | no name for more than half (15 of 33) |
| *Populus × canadensis* | Melbourne | 401 | Canadian Poplar | here no name for more than half (192 of 389); both cities no name for more than half (194 of 406) |
| *Photinia serratifolia* | Melbourne | 352 | Chinese Photinia | another taxon's name (Chinese Hawthorn: Photinia glabra) |
| *Kunzea ericoides* | Melbourne | 323 | Burgan | another taxon's name (Manuka: Leptospermum scoparium) |
| *Eucalyptus forrestiana* | Melbourne | 273 | Fuschia Gum | no name for more than half (45 of 101) |
| *Dodonaea viscosa* | Melbourne | 226 | Sticky Hop-bush | a bare genus (Hop Bush) |
| *Corymbia calophylla* | Melbourne | 220 | Marri | another taxon's name (Red Gum: Eucalyptus camaldulensis) |

## What the guards refused

With the trees whose councils give each name, ours and the other taxon's.

| Taxon | City | Trees | Name kept | Refused | Its trees named so | The other taxon, and its trees named so |
|---|---|--:|---|---|--:|---|
| *Eucalyptus sideroxylon* | Melbourne | 9515 | Mugga Ironbark | Red Ironbark (taken) | 3249 | *Eucalyptus fibrosa* 14; *Eucalyptus tricarpa* 47 |
| *Eucalyptus sideroxylon* | Sydney | 225 | Mugga Ironbark | Ironbark (group) |  |  |
| *Acacia melanoxylon* | Melbourne | 5239 | Blackwood | Black Wattle (taken) | 1715 | *Acacia mearnsii* 2084; *Callicoma serratifolia* 4 |
| *Acacia melanoxylon* | Sydney | 13 | Blackwood | Black Wattle (taken) | 1715 | *Acacia mearnsii* 2084; *Callicoma serratifolia* 4 |
| *Eucalyptus botryoides* | Sydney | 314 | Southern Mahogany | Swamp Mahogany (taken) | 273 | *Eucalyptus robusta* 441 |
| *Eucalyptus conferruminata* | Melbourne | 653 | Bald Island Marlock | Bushy Yate (taken) | 126 | *Eucalyptus lehmannii* 15 |
| *Syzygium paniculatum* | Sydney | 148 | Magenta Lilly Pilly | Brush Cherry (taken) | 203 | *Syzygium australe* 582 |
| *Photinia serratifolia* | Melbourne | 352 | Chinese Photinia | Chinese Hawthorn (taken) | 17 | *Photinia glabra* 43 |
| *Kunzea ericoides* | Melbourne | 323 | Burgan | Manuka (taken) | 299 | *Leptospermum scoparium* 1 |
| *Corymbia calophylla* | Melbourne | 220 | Marri | Red Gum (taken) | 78 | *Eucalyptus camaldulensis* 0 |
| *Exocarpos cupressiformis* | Melbourne | 170 | Native Cherry | Cherry (group) |  |  |
| *Hakea francisiana* | Melbourne | 154 | Bottlebrush Hakea | Grass-leaved Hakea (taken) | 62 | *Hakea multilineata* 28 |
| *Koelreuteria bipinnata* | Sydney | 86 | Chinese Flame Tree | Golden Rain Tree (taken) | 64 | *Koelreuteria paniculata* 921 |
| *Podocarpus elatus* | Melbourne | 56 | She Pine | Brown Pine (taken) | 35 | *Prumnopitys ladei* 0 |
| *Callitris columellaris* | Melbourne | 74 | White Cypress | White Cypress-pine (taken) | 76 | *Callitris glaucophylla* 37 |
| *Callitris columellaris* | Sydney | 4 | White Cypress | White Cypress-pine (taken) | 76 | *Callitris glaucophylla* 37 |
| *Eucalyptus lehmannii* | Melbourne | 75 | Bushy Yate | Mallee (group) |  |  |
| *Leptospermum lanigerum* | Melbourne | 55 | Silky Tea-tree | Woolly Teatree (taken) | 48 | *Leptospermum trinervium* 0 |
| *Eucalyptus propinqua* | Melbourne | 1 | Small-fruited Grey Gum | Grey Gum (taken) | 45 | *Eucalyptus punctata* 203 |
| *Eucalyptus propinqua* | Sydney | 45 | Small-fruited Grey Gum | Grey Gum (taken) | 45 | *Eucalyptus punctata* 203 |
| *Eucalyptus bancroftii* | Melbourne | 32 | Bancroft's Red Gum | Tumble-down Red Gum (taken) | 5 | *Eucalyptus dealbata* 1 |
| *Juniperus virginiana* | Melbourne | 13 | Eastern Red Cedar | Red Cedar (taken) | 8 | *Thuja* 0; *Toona ciliata* 61 |
| *Prunus avium* | Melbourne | 12 | Cherry-plum | Cherry (group) |  |  |
| *Salix caprea* | Melbourne | 11 | Goat Willow | Sallow (group) |  |  |
| *Backhousia myrtifolia* | Melbourne | 8 | Grey Myrtle | Cinnamon Myrtle (taken) | 8 | *Luma apiculata* 0 |
| *Backhousia myrtifolia* | Sydney | 1 | Grey Myrtle | Lemon Scented Myrtle (taken) | 1 | *Backhousia citriodora* 264 |
| *Lophostemon suaveolens* | Sydney | 9 | Swamp Box | Brush Box (taken) | 5 | *Lophostemon confertus* 17662 |
| *Eucalyptus rudis* | Melbourne | 7 | Flooded Gum | Swamp Gum (taken) | 7 | *Eucalyptus ovata* 537 |
| *Acacia falciformis* | Melbourne | 4 | Broad-leaved Hickory | Hickory Wattle (taken) | 4 | *Acacia implexa* 0 |
| *Leptospermum trinervium* | Sydney | 2 | Woolly Tea-tree | Slender Tea Tree (taken) | 2 | *Leptospermum brevipes* 0 |
| *Leptospermum madidum* | Melbourne | 1 | Weeping Ti Tree | Weeping Tea Tree (taken) | 1 | *Leptospermum brachyandrum* 0 |
| *Syzygium moorei* | Sydney | 1 | Durobby | Rose Apple (taken) | 1 | *Syzygium jambos* 12 |

## New names another taxon also carries, through a council's words in names.csv

The other taxon's name came from a council, not the Atlas, on fewer trees; it is left as it is and listed here.

| Taxon | City | Trees | Name after | Its trees named so | Also carried by, and its trees named so |
|---|---|--:|---|--:|---|
| *Melaleuca linariifolia* | Melbourne | 12764 | Flax Leaf Paperbark | 4108 | *Abutilon × hybridum* 1 |
| *Syzygium australe* | Melbourne | 670 | Brush Cherry | 582 | *Syzygium* 0; *Syzygium paniculatum* 203 |
| *Photinia glabra* | Sydney | 3 | Chinese Hawthorn | 43 | *Photinia serratifolia* 17; *Photinia × fraseri* 11 |
| *Backhousia citriodora* | Melbourne | 67 | Lemon Scented Myrtle | 264 | *Backhousia myrtifolia* 1 |
| *Backhousia citriodora* | Sydney | 204 | Lemon Scented Myrtle | 264 | *Backhousia myrtifolia* 1 |

Two rows of names.csv look wrong and are not changed here: *Abutilon × hybridum* carries 'Flax Leaf Paperbark' (one Glen
Eira tree of three; its other council name is Chinese Lantern), now shared with *Melaleuca linariifolia* in Melbourne; and
the genus row 'Waterhousea Waterhousea floribunda' gives *Syzygium* 'Brush Cherry'; and *Prunus avium* carries
'Cherry-plum', *P. cerasifera*'s name, from the Atlas (12 trees in Melbourne). Each wants a hand edit.

## Rebaked, compared and pinned

Both cities were baked whole from this branch, which holds `claude/natural-world-dataset-enrichment-905960` at `42c69b4`
(the compass in the toolbar with it), and each was compared with its own pin by `tools/bake/compare_city.py`.

- **Sydney against `61f277cc13`.** Every tree tile (5,014), building tile (3,619, and their 3,619 `m`), ground tile (5,233)
  and `f` tile (363) is the same, byte for byte, as are `height.bin`, `shore.bin`, `places.json` and `shapes.json`. The 271
  label tiles hold the same labels, 136 of them in another order, as in every bake. `trees.json` has the same 336 taxa in
  the same order, each with the same botanical name and key; 102 common names changed, each as `common-names.csv` gives it
  for Sydney, and nothing else. `meta.json` differs only in `v`. Of the council's 49,564 trees, matched by place, 12,268
  changed, all in their common name only.
- **Melbourne against `a2ecdff0b5`.** Every tree tile (3,136), building tile (3,406, and their 3,406 `m`), ground tile
  (3,580) and `f` tile (250) is the same, byte for byte, with `height.bin`, `shore.bin`, `places.json` and `shapes.json`.
  The 248 label tiles hold the same labels, 128 in another order. `trees.json` has the same 1,007 taxa in the same order;
  173 common names changed, each as the table gives it for Melbourne, and nothing else. `meta.json` differs only in `v`. Of
  the councils' 701,880 trees, 133,330 changed, all in their common name only.

So only `trees.json`'s common names and the version differ, in both cities. `docs/natural-world/<city>-tree-taxa.csv` were
written again: they differ from the last commit in the `common` column only, in 102 and 173 rows.

| City | Tar | Bytes | SHA-256 | Version |
|---|---|--:|---|---|
| Sydney | `release/living-sydney-city-6f32f798f1.tar` | 401,004,544 | `fc7e4f4e5104c6655f2bfe85a643a726b5968ac2d32f91edd467e29598ef64b2` | `6f32f798f1` |
| Melbourne | `release/living-melbourne-city-26223d8ad8.tar` | 326,255,616 | `f78d07b66a3454d8819d3c17ac0169e062a3a5cde5722088e52ab20a13151101` | `26223d8ad8` |

Both are pinned in `deploy/cities/sydney.env` and `deploy/cities/melbourne.env`, under this worktree
(`/Users/viveka/living-sydney/.claude/worktrees/nature-melbourne-trees-211b2f`). Neither is deployed.

Tests: the 55 Python tests (`python3 -m unittest discover -s tools/bake/tests`), `tools/bake/test_trees.py`, `tsc`, and
`vitest run` with `CITY=sydney` (205 passed, 35 skipped) and `CITY=melbourne` (202 passed, 38 skipped) all pass. The panel
shows `trees.json`'s common name for a council tree, so Hyde Park's figs now read Moreton Bay Fig; I read that from the baked
`trees.json`, not in a browser.
