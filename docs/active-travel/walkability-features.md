# Walkability features of each walking link: the design (N), with samples

12 December 2026, workstream N (the network). Viveka asked for a walkability score for each link ("Start N and M"). No
open score by link exists for either city. The Australian Urban Observatory scores areas, partly under NC-ND, and the City
of Melbourne's Pedestrian Network is a routing network. So we make one:

- **N lays the facts on each link**, in the p tile.
- **M prices a walk with them.**

This is the design and a sample. Nothing is baked yet. City17 will be city16 with the roads-and-tracks rule
(`handoff-network.md`, 12 December) and these features, in one rebake.

## What each link carries

A new section `f` in the p tile holds four bytes a link (`uint8 x 4`), in the same order as `d`.

- **Optional.** A tile without it reads as before. `shared/movement/ptile.ts` checks only the sections it knows, and
  `ptile.unpack` gives `features` only where the section is present.
- **No other section changes.** The facts the tile already holds stay where they are: lit (byte 1 bit 3), sealed (byte 1
  bit 4), width (byte 4), grade (byte 5), and the crossing's kind (signalised, marked or unmarked, byte 2 bits 2-3).

| byte | bits | what |
|---|---|---|
| 0 | 0-7 | **set-back**: how far the link lies from the kerb of the road beside, in half metres, 0 to 127 m; 255 for no road within 127 m |
| 1 | 0-3 | that road's class plus one (`osm_extract.ROAD`: 0 motorway to 5 residential and living streets, 6 service); 0 for none |
| 1 | 4-7 | its speed limit, an index into `SPEEDS` (unknown, 10, 20 ... 110 km/h) |
| 2 | 0-2 | what lies on the link's left, an index into `FRONTS` |
| 2 | 3-5 | what lies on its right, the same |
| 2 | 6-7 | surface, an index into `SURFACES` (unknown, paved, gravel or compacted, ground) |
| 3 | 0-3 | **canopy**: the share of the link under a tree's crown, in fifteenths |
| 3 | 4-6 | the road beside's lanes, 1 to 7; 0 unknown |
| 3 | 7 | the canopy was read from the city's own trees (an inventory or a survey from the air), not the bake's placed ones |

`FRONTS = (None, 'road', 'green', 'bush', 'water', 'shops', 'building', 'blank')`.

**Size.** Four whole tiles were rewritten by the bake's codec with the section: Sydney's -1_-1 and -10_-12, Melbourne's
0_-1 and 7_-8. Without it each was byte for byte the live tile. With it they grew by 4.2 to 7.0%, 1.4 to 2.1 bytes a link
after compression, 6.1% across all four. Across the p tiles that is about 5 MB in Sydney (87 MB now) and 7 MB in
Melbourne (117 MB), against cities of 650 and 630 MB. A tile the page loads grows by the same 6%.

## How each is read

Each link is read at points 2 m apart along it.

1. **The road beside.** It is found by a search of the map, not from the link's `beside` tie, which M's walk48 found reaches
   only about half the footpaths beside main roads. At each point, the carriageways at the link's level are searched: in a
   tunnel, only roads in tunnels; on a bridge, only roads on bridges; on the ground, neither, so a viaduct overhead does not
   count. A carriageway's distance is taken to its kerb: its line's distance less half the width the bake draws it.
   - Of the carriageways whose kerb lies within 25 m, with no building between (Overture's footprints), the point takes the
     busiest class, and the nearest of that class. Where none lies within 25 m, it takes the nearest within 127 m.
   - The road is the one most points take, with its class, its `maxspeed` (`AU:urban` reads as 50) and its `lanes`.
   - The set-back is the median distance to that road from the points that took it.
   - Classes 0 to 5 count. A service road counts only for its own edges and the crossings over it, so a service drive inside
     a park does not hide the main road beyond it.
   - A crossing's road beside is the road it crosses, at 0 m. A carriageway's edge is on its road, at 0 m.
2. **Each side.** At each point, each side is read at 1, 3, 6, 10, 15, 20 and 25 m beyond the link's edge. The nearest
   reading that finds anything stands, and the side takes the most common value along the link. The values, in the
   order a point is judged:
   - `road`: a carriageway as the bake draws it, any class, driveways and car park aisles aside;
   - `shops`: a building with a shop or a food-and-drink place (`shop=*`; `amenity` cafe, restaurant, bar, pub, fast food,
     pharmacy, bank, post office, library and the like) within 15 m of the point read;
   - `building`: any other building;
   - `water`: inland water, the sea or a beach;
   - `blank`: a heavy rail or metro corridor (its line widened 3 m), a car park, a rail yard, a construction site;
   - `green`: a park, grass, cemetery, golf course, pitch or playground, and a wood inside a park;
   - `bush`: a wood, scrub, wetland or reserve outside a park;
   - none: nothing within 25 m (a wide verge, an open plaza).

   Walls and fences are not read. The map's walls are mostly low garden walls, and as `blank` they hid the park behind
   them along Wellington Parade. The side facing the road reads `road`, so the reader knows which side is the far one.
3. **Canopy.** The share of the points under the crown of a tree 3 m tall or taller, from the city's tree tiles `t`. A crown's
   radius is half its width (`c`), or 0.3 times its height where the width is not known, never under 1.5 m. Bit 7 of
   byte 3 says whether the crowns that count are the city's own:
   - **Melbourne's are:** ten councils' inventories and Vicmap's urban trees from the air.
   - **Sydney's are within the City of Sydney only.** Beyond it the bake places trees by land use, and the bit is 0 there.
4. **Surface.** The `surface` tag of the link's own mapped way. An inferred footpath's is unknown, and the sealed bit stands for it.

## Sources and licences

| feature | source | licence |
|---|---|---|
| the road beside: its place, class, width, speed limit and lanes | OpenStreetMap, the city's extract (`.geo/<id>/osm/city.osm.pbf`) through the bake's own roads | ODbL 1.0, as the whole network is |
| shops and food-and-drink places | OpenStreetMap, the same extract (new to the bake: read where the network is built) | ODbL 1.0 |
| parks, woods, car parks, rail yards; rail lines; inland water | OpenStreetMap, the bake's layers | ODbL 1.0 |
| buildings | the bake's footprints (Overture Maps' buildings) | ODbL 1.0 |
| the sea | Overture Maps' water | ODbL 1.0 |
| canopy, Sydney | City of Sydney's tree inventory, within its area | CC BY 4.0 |
| canopy, Melbourne | City of Melbourne (CC BY 4.0); Yarra (CC BY 4.0); Port Phillip, Glen Eira, Brimbank, Hobsons Bay, Wyndham (CC BY 2.5 AU); Manningham (CC BY 3.0 AU); Casey, Geelong (CC BY 3.0); Vicmap Tree Urban from the air (CC BY 4.0) | as listed |
| lit, width, surface, crossings and signals | OpenStreetMap, as the tile holds them now | ODbL 1.0 |

No source is NC or ND.

- **Speed limits.** `maxspeed` is mapped on 83 to 91% of Sydney's motorways, trunk and primary roads, half its tertiary
  roads, 38% of residential streets and 4% of service roads. An unknown limit is written as unknown. M can take the
  statutory default (50 km/h in a built-up area, in both states).
- **Two sources to check before a later round**, not used now:
  - Transport for NSW's and Victoria's published speed zones, to fill the gaps;
  - NSW's Urban Tree Canopy mapping for Greater Sydney, to read canopy beyond the City of Sydney.

  Each needs its licence confirmed and a download that needs your word first.

## The samples

Links along a named road, within 70 m and 25 degrees of it, by distance from its line. Walkers a weekday are the live
model's (bake28). Canopy is a share of the link. "Far side" is the side away from the road. All three places lie where the
city's own trees are counted.

### Hyde Park's east edge and College Street (Sydney)

| link | from College St's line | set-back | road | far side | canopy | walkers a day |
|---|---|---|---|---|---|---|
| College St's west footpath, by the park (-33.87494, 151.21233) | 10 m | 0.5 m | class 3, 40 km/h, 5 lanes | green | 0.30 | 2,622 |
| the same, further south (-33.87556, 151.21225; -33.87648, 151.21213) | 10 m | 0.5 m | the same | green | 0.61, 0.70 | 1,948, 1,854 |
| Hyde Park's path along the east edge (-33.87252, 151.21252) | 18 m | 14.5 m | the same | green both sides | 0.68 | 1,130 |
| the same, south of Park St (-33.87598, 151.21208; -33.87556, 151.21213) | 21 m | 11.5 m | the same | green both sides | 0.67, 0.70 | 1,075, 798 |
| College St's east footpath, by the buildings (-33.87472, 151.21259) | 10 m | 0.5 m | the same | building | 0.21 | 2,375 |

### Fitzroy Gardens and Wellington Parade (Melbourne)

| link | from the road's line | set-back | road | far side | canopy | walkers a day |
|---|---|---|---|---|---|---|
| Wellington Pde's south footpath, by the Jolimont rail yards (-37.81572, 144.97820) | 6 m | 0.5 m | class 2, 60 km/h, 2 lanes | blank | 0.03 | 2,755 |
| the same (-37.81628, 144.98316) | 6 m | 2.0 m | the same | blank | 0.44 | 2,895 |
| the shared path on the north side, by the gardens (-37.81561, 144.97948) | 6 m | 1.5 m | the same | green | 0.30 | 882 |
| the same (-37.81589, 144.98196) | 7 m | 3.0 m | the same | green | 0.04 | 327 |
| Fitzroy Gardens' paths along the edge (-37.81552, 144.97978; -37.81555, 144.98070) | 20, 29 m | 16, 23.5 m | the same | green both sides | 0.25, 0.24 | 52, 7 |
| a garden path 18 m in (-37.81582, 144.98223) | 22 m | 18 m | the same | green both sides | 0 | 1,598 |

### St Kilda Road and the Domain (Melbourne)

| link | from the road's line | set-back | road | far side | canopy | walkers a day |
|---|---|---|---|---|---|---|
| a footpath inferred in St Kilda Rd's median (-37.82886, 144.97144) | 4 m | 1.0 m | class 2, 60 km/h, 1-2 lanes | **road** | 0.76 | 2,260 |
| the same (-37.82430, 144.97044; -37.82980, 144.97144) | 4-5 m | 0.5-1.0 m | the same | road | 0.64, 0.41 | 1,447, 1,311 |
| St Kilda Rd's mapped footpath, the Domain side (-37.82770, 144.97108; -37.82468, 144.97041) | 10 m | 6.0 m | class 2, 60 km/h, 2 lanes | green | 0.32, 0.60 | 2,375, 2,375 |
| the same, by the buildings opposite (-37.82820, 144.97104) | 10 m | 5.5 m | the same | building | 0.55 | 2,496 |
| the Domain's paths along the road (-37.82425, 144.97006; -37.82391, 144.96988) | 23-24 m | 19-19.5 m | the same | green | 0.14, 0.09 | 1,187, 1,447 |
| a Domain path 26.5 m in (-37.82763, 144.97085) | 31 m | 26.5 m | the same | green both sides | 0.07 | 0 |

What the samples show:

- **In all three places the footpath at the kerb carries more walkers than the set-back path beside the park.** A walk
  costs its metres, so the two tie, and small differences of length decide. The features tell them apart: a set-back of
  0.5 m against 11.5 to 23.5 m; the park on one side against the park on both sides; much the same canopy or more. M's
  price can now move walkers.
- **Wellington Parade's busier footpath is the one by the rail yards** (far side `blank`), not the one by the gardens.
- **St Kilda Road's medians carry footpaths the bake inferred.** It infers one beside each casing carriageway without a
  footpath tag (classes 2 to 5). There the mapped footpath lies beyond the service lane, too far off to cover it, so a
  walk was laid between two carriageways. The section below measures it.

## A seventh rule for city17: no footpath inferred between two carriageways

An inferred footpath lies between two carriageways where, at two of its middle and quarter points or more, a point 2 m
beyond each side of it lies in a carriageway at its level.

| | Sydney | Melbourne |
|---|---|---|
| inferred footpaths | 675,498 links, 1,122,719 people-km | 913,477 links, 567,363 people-km |
| between two carriageways, at any length | 99,654 links, 432 km, 27,081 people-km | 169,826 links, 794 km, 27,403 people-km |
| of which 20 m long or more | 1,251 links, 72 km, 8,539 people-km | 3,048 links, 175 km, 11,674 people-km |

The short ones, about 4 m on average, are likely corners at junctions, where a few metres of footpath lie between two
streets; they were not traced. The long ones are medians. By the class of the road beside, they carry 2,575 people-km on
primary roads in Sydney and 6,454 in Melbourne. Examples: St Kilda Road (7,795 a day at -37.85346, 144.98168), and in Sydney Wallis Lane at Bondi Junction (2,375 a day,
371 m) and the airport's Shiers and Keith Smith Avenues.

The rule: **a footpath is not inferred along a carriageway where another carriageway lies within the footpath's band
on its far side**. This is the band in which a mapped path would cover it, `COVER_BAND`. A walk across the median goes by
its crossings, as now.

## What N builds for city17, and what M reads

1. The roads-and-tracks rule (`handoff-network.md`, 12 December), items 1 to 4, item 5 if you want it, and the rule above.
2. Section `f` as above, written by `ptile.sections` when the bake gives the features, and read by `ptile.unpack` (Python)
   and `shared/movement/ptile.ts`. Both get a fixture and a test.
3. **Shops are new to the bake's inputs.** They are read from the city's extract where the network is built (osmium, as
   `osm_extract.py` reads it), with no new download.
4. **One rebake of both cities**, as city16 was, laid onto the live pins. `compare_city.py` must show that only `p/` changes,
   with `stations.json` and `corridors.json` where the roads rule moves a node they name.
5. **The features run vectorised in the bake**, as bulk queries over every link's points, not link by link as in this
   sample's script (`$SP/n36/feat37.py`).

M reads `features` from `ptile.unpack`. Each feature is a plain fact (metres, a class, a share, a side's kind), so M can
weight it however the evidence suggests:

- the set-back, and the class, speed and lanes of the road it is set back from;
- what lies on the far side;
- canopy;
- lit, width, surface and grade, as now;
- for a crossing, its kind and the road crossed.
