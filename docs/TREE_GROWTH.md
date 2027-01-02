# Trees on the years slider

Today's trees, at the size they had in the year shown. They are planted, grow with the slider, and go on growing in the years ahead. What stood before today's trees is not shown, since nothing records it.

## The rule

height then = today's height × (age then ÷ age now)^b, and the crown's width goes by the power 1.4 b. `b` is by genus: 0.30 for a jacaranda, 0.44 for a plane or a gum, 0.47 for an elm, 0.50 for a fig, 0.57 for a pine. Fits that level off at a greatest height were no closer, and need that height, which for a street tree is its site's more than its species'.

`tools/years/tree_growth.py` fits it from 12,463 American street trees of recorded age (USFS Urban Tree Database) and 38,758 of Port Phillip's, and writes `tools/years/tree_growth.json`. The two agree where both have a genus well: plane 0.45 and 0.44, elm 0.49 and 0.45, gum 0.43 and 0.45, fig 0.49 and 0.53. Palms and wattles agree least.

## When a tree was planted

`tools/years/bake_trees.py` takes the first that says:

| | Melbourne | Sydney |
|---|---|---|
| its avenue's documented planting (`plantings` in shared/history) | 624 | 95 |
| the council's year, where the trunk could be that young | 98,853 | 0 |
| estimated from the trunk | 389,816 | 49,441 |
| estimated from the height | 5,269,212 | 1,186,547 |
| always there: the bush, or older than the slider | 1,574,945 | 16,452,095 |

On trees kept back from the fit, half the ages are within 28% of the council's from a trunk and 38% from a height. Thick trunks are another matter. Port Phillip calls its trees over 80 cm 80 or 90 years old however thick they are, and that made every old tree too young. Against four avenues of known date (Royal Parade, St Kilda Road, Flagstaff Gardens, Hyde Park) the line came out short by 1.6 to 2.1 times, so it is raised by 1.83 from 80 cm, coming in from 40 cm. That rests on those four alone.

The City of Melbourne's year 1900 means none. Some of its later years are a survey's: a tree "planted" in 2012 with a 70 cm trunk.

## What it costs

The work is a few sums for each vertex, in shaders compiled only while a slider is out, so the map in real time is as it was. Nothing is done for each tree on the processor, whether the slider moves or not. `tools/dev/tree-years.mjs` times it, and draws pictures by year. The files are 6.4 and 7.4 MB for the whole of Melbourne and Sydney, a few kB a tile, asked for when the slider opens.

## Weak points

- Sydney's trees take Melbourne's ages. Sydney is warmer and wetter, so its trees are probably younger than shown.
- The bush always stands at today's size. Clearing and regrowth are not shown.
- A tree kept small by its site reads as young.
- Carlton Gardens' date is from a council document as a search quoted it; the document itself was not read.
