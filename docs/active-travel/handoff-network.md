# Workstream N, the network: hand-over

Branch `claude/active-travel-n-network-1808fa`, cut from `claude/non-car-movement-modelling-dad473` at 94b3b05. Nothing is
pushed, merged or deployed. The work is in these commits; the last adds this note.

| Commit | What |
|---|---|
| f22338f | the network (`tools/bake/paths.py`), its route check (`tools/bake/paths_check.py`), and what `osm_extract.py` and `junctions.py` now keep for it |
| e11b0a5 | the first `p` tiles of each city's centre, left for R (`docs/active-travel/n-first-tiles.md`) |
| 3af314b | implied crossings found again at junctions with corners; loose ends no longer joined to what they already meet; the tests |
| 7e8e41c | links cut by their length up and down; decks followed along themselves; the State's off-road names kept to paths |
| 8719606 | the State's names that do not say whether a lane is marked agree with OpenStreetMap |
| (last) | the hooks in `bake.py` and `codec.py`, `ARCHITECTURE.md`, this note, the full cities' figures |

Both cities bake with `p` tiles through `tools/bake.sh`, and every other tile is what the pinned cities hold (below). The four
routes are within 1.4% of the length measured on OpenStreetMap's own ways. One link in each city lies more than 0.3 m from
what it is drawn on, each on a deck a few metres long whose own drawn profile is broken (below).

## What was built

**What the extract keeps** (`tools/bake/osm_extract.py`, f22338f). Every road and path keeps its OpenStreetMap way id and the
tags that say who may use it and what it is like (`PATH_TAGS`: `foot`, `bicycle`, `access`, `segregated`, `surface`, `lit`,
`incline`, `width`, `oneway:bicycle`, `cycleway` and `sidewalk` with their sides, `footway`, `crossing` and its markings and
signals, `tunnel`, and a few more). A new layer keeps station entrances, platforms, stations, stops and wharves (`STOP_TAGS`).
`junctions.py` hands on the crossings it already keeps (`J.crossings`); what it draws is unchanged.

**The network** (`tools/bake/paths.py`). `bake.py` calls `paths.bake(itself, OUT)` once every other tile is written, and lists
what comes back in `meta.json`'s `tiles.p`. The module's docstring and its parameters (each with a comment) say what it does;
in brief:

- *Mapped paths*: OpenStreetMap's footways, paths, cycleways, steps, pedestrian streets, tracks and crossings, with walking
  and riding allowed from their tags (`access`), a kind from their tags (`mapped_kind`), width, lit, sealed, bridge and
  tunnel. A mapped path is cut where it shares a vertex with another, so a network of mapped ways is joined where it is
  joined on the map. A pedestrian street mapped with its area takes the area's width; a footway or path across a plaza
  takes the plaza's room across it (`plaza_room`, 8 December).
- *Footpaths beside streets*: where the street's `sidewalk` tags say yes, a footpath marked `mapped` 1; where they say no or
  separate, none; elsewhere, on every street the city draws a footpath casing for (classes 2 to 5), one in the middle of the
  casing (`CASING`: 2.2 m wide, 1.1 m beyond the kerb; 1.7 m and 0.85 m on residential streets), marked inferred (0). No
  footpath is inferred along a stretch where a mapped path runs beside the street on that side (it is the footpath), nor on a
  divided road's median side. At a junction the footpaths of neighbouring arms meet where their lines cross (a corner); one
  that meets none stops at the other street's footpath line.
- *Riding on the carriageway*: every carriageway a bicycle may use carries a riding link for each direction it may be ridden,
  1 m in from the kerb on the left of that direction, one way. Its kind is `lane` where OpenStreetMap maps a lane on that side
  (`cycleway`, `cycleway:left` and so on), `cycleway` for a track, `street` otherwise. Each tapers over its last 8 m into its
  street's centre at the junction, so every street meeting there shares one node. Where a street has no footpath on a side (a
  service lane, or `sidewalk=no`), people walk on that edge too: the riding link there is also a walking one. Not on a
  service way in a tunnel or under cover (`tunnel=yes` or `covered`) unless its tags say people walk there (`buried`; see
  "8 December 2026: car park ramps closed to walkers" below). A motorway or
  motorway ramp is ridden only where its `bicycle` tag says yes, and not where Transport for NSW's network calls it *Vehicle
  (motor) Only*, nor a ramp that leads only onto or off one (`motor_only`; see "8 December 2026: motorways closed to
  riders" below).
- *Crossings*: the junction step's (signalised, marked or unmarked), each mapped crossing way, and at every junction an
  implied crossing of each arm just beyond its corners (`unmarked`, `mapped` 0), unless a mapped crossing stands within 25 m
  on that arm, the arm is a motorway, a deck or a tunnel, or a side has no footpath to reach. A divided road's two
  carriageways are crossed as one.
- *Joins*: a mapped path that meets a street between its junctions joins the street's riding links and footpaths there; a
  walking line's loose end joins the nearest walking line within 10 m that it does not already meet, unless the join would
  cross a carriageway.
- *Stations, stops and wharves* are nodes: a station's entrances where OpenStreetMap maps one within 300 m, else its
  platforms or the station itself; each at its nearest point on the network within a reach (`STOP_REACH`). Byte 6 of `d`
  says what a link's end is.
- *The State's bicycle network* (`state_kinds`): Transport for NSW's (matched by place, along each riding line, since it does
  not name OpenStreetMap's ways) and Victoria's Bicycle Infrastructure Network (joined by the way id and direction it carries).
  Its on-road names set the kind of riding links on the carriageway; its off-road names set the kind of mapped paths, where it
  calls a cycleway a shared path (and then walkers may use it). Every disagreement is counted in the bake's log, followed or
  kept; the figures are below.
- *Heights*: every link lies on the ground as the city draws it (`height()`, flat triangles, rounded up to 1/16 m as the
  overlays are), with a vertex wherever the ground's slope changes enough to matter (within 0.10 m), or on a bridge's deck
  (`PROF`) found along the deck's road. A link in a tunnel lies at the ground's height and says it is in a tunnel. A node is
  one point in all three coordinates; where ends of different heights meet (a path rising onto a bridge), the lower link rises
  to the higher over its last 30 m.
- *Links*: lines are cut at every node and into pieces of at most 450 m on the map, and further where up and down make one
  longer than the contract's 500 m (a path along a cliff's edge). An id is a hash of the OpenStreetMap way, which part of it,
  and the piece; it survives a rebake while the way and its cutting do. Ids that clash within a tile are rehashed (1,043 in
  Sydney, 1,412 in Melbourne).
- *The default week*: `w` and `r` for every link from `DEFAULT_WEEK`, by kind and the land use under the link's middle, basis
  0, class 0, tide even, source 0. The table's sources are in its comments: the plan's mall at 3,000 an hour and suburban
  street at 20, and Transport for NSW's 2019 counts on the Harbour Bridge cycleway (1,464 a day) and Anzac Bridge (1,090).
  They are placeholders for M.

**The State's inputs** (`paths.inputs`, run by `bake()` when they are missing, or `paths.py inputs GEO`): into
`.geo/<city>/paths/`, from the registry's records `tfnsw-bicycle-network` (CC BY), `dtp-bicycle-infrastructure-network`
(ODbL 1.0, share-alike as OpenStreetMap is), `nsw-suburbs-lgas` and `vicmap-lgas` (CC BY 4.0, used only for the report) and
`waverley-streets-2021` (CC BY, used only for the check). Downloads go to `.geo/dl/paths/`. If a download fails the bake goes
on with OpenStreetMap's kinds alone and says so.

**Hooks** (the last commit). `bake.py`: two lines before `meta.json` is written, and the tile in its docstring. `codec.py`:
`p` among the kinds it converts and hashes. Nothing else in either file changed.

**Checks** (`tools/bake/paths_check.py CITY_DIR STATE [OUT.json]`): the routes against OpenStreetMap's own ways, how much of
the walking network hangs together, the council report, the Waverley check and the tiles' size. **Tests**
(`tools/bake/tests/test_paths.py`, twelve): a made-up neighbourhood on ground rising 2% (two streets crossing, a third
meeting one, a mapped footpath, a street tagged with no footpath on one side, a zebra crossing, a shared path meeting a street,
a bus stop): footpaths inferred in the casing and not beside the mapped one, the tag obeyed, riders keeping left and meeting at
the junction's one node, crossings mapped and implied, the walking network in one piece, every node one point, heights on the
ground, the stop a node, the placeholder weeks, ids and keys the same on a second bake, and the vectorised ground split equal
to `conform.split_line`.

## What was verified, and how

| Check | Sydney | Melbourne |
|---|---|---|
| `compare_city.py` against the pinned release (`release/living-<city>-city-<pin>.tar`) | every `g`, `f`, `b`, `m`, `t` the same bytes; 143 of 271 `l` the same content in another order; `shapes.json` the same content in another order; `p` new; `meta.json` `v` and `tiles.p` | every `g`, `f`, `b`, `m`, `t` the same bytes; 135 of 248 `l` the same content in another order; `p` new; `meta.json` `v` and `tiles.p` |
| links, tiles | 2,398,405 links in 4,364 tiles | 4,123,952 links in 3,769 tiles |
| `p` tiles' total size | 74.9 MB (median tile 6.4 KB, largest 147 KB and 6,028 links) | 107.3 MB (median tile 19.7 KB, largest 212 KB and 10,860 links) |
| walking network in one connected piece (by length) | 97.7% of 51,701 km | 98.2% of 64,728 km |
| links more than 0.3 m from what they are drawn on (checked every metre on the ground, every quarter metre on a deck) | 1 (0.37 m) | 1 (0.43 m) |
| links that rise to meet a deck over their last 30 m (left out of the check above) | 5,901 | 4,435 |
| links that rise or fall over their last 30 m to meet a link at another height, off decks (left out too) | 2,882 | 2,935 |
| a full bake (`tools/bake.sh`), the network's part | 9 to 15 min; the network 6 to 7 min of it, 15 GB at most | 22 min; the network 9 min of it, 23 GB at most |

Of the pinned cities' files, every `g`, `f`, `b`, `m` and `t` tile, `height.bin.gz`, `shore.bin.gz`, `places.json` and
`trees.json` are the same bytes. Two things differ only in order, as they do on any rebake: some far building tiles (`l`: 143 of
Sydney's 271 in the last bake, 129 in the one before; 135 of Melbourne's 248), whose parts `bake.py`'s pool assembles in the
order they finish (`compare_city` reads them as the same content), and Sydney's `shapes.json`, whose bus routes
`shapes.py` writes in the order of a Python set of route ids, which changes from run to run (same content, keys in another
order). Neither is code this work touched. Of `meta.json` only `v` and the new `tiles.p`
differ.

The routes, each on the network and on OpenStreetMap's own way centrelines with the same rules of access
(`paths_check.osm_graph`), from the same two points:

| Route | Network | Map | Ratio |
|---|---|---|---|
| Town Hall station to the Opera House forecourt, walking | 2,070 m | 2,071 m | 0.9995 |
| across the Harbour Bridge on its eastern walkway, walking (through way 142518149) | 2,134 m | 2,105 m | 1.014 |
| across the Harbour Bridge on its western cycleway, riding (through way 142518156) | 1,724 m | 1,718 m | 1.004 |
| Flinders Street Station to the MCG over William Barak Bridge, walking (through way 8038239) | 1,482 m | 1,475 m | 1.005 |

The walk across the bridge is 1.4% longer on the network, probably because at each end its footpaths run beside the streets,
round their corners, where the map's ways run down their middles.

The two links off their decks: Sydney's is an 8 m slip road on a deck in North Sydney (way 1510897983, at −33.8239,
151.2100), whose drawn profile falls 5.3 m in 8 m around a sharp bend; Melbourne's is 5 m of St Kilda Road on a deck
(way 24591289) whose profile falls 6.5 m in 5 m. In both the deck's height under the riding line jumps where the line passes inside the bend, so
no line can follow it within 0.3 m. Mending the decks would change `g` tiles, so they are left, and named here.

## What was not done, or was done otherwise

- **No footpath is inferred beside trunk roads or motorways**, because the city draws no casing beside them. Where
  OpenStreetMap maps a trunk road's footpath as its own way, or tags it on the road, it is there; elsewhere people beside
  Parramatta Road or the Pacific Highway walk only where it is mapped.
- **The inference follows the drawing, not the ground, in the country.** Every road of classes 2 to 5 gets a casing, so the
  rural councils' footpaths are nearly all inferred (Wollondilly 99%, Hawkesbury 93%, the Blue Mountains 89%), many where no
  footpath exists. The default week puts few people there, but the label says inferred and means it.
- **Waverley's register measures the inference; it does not yet confirm or remove links** (the design's part 1 says it
  should). The contract has no value for "inferred, confirmed by a register", and removing the 11% the register does not
  know would break the walking network where it is removed. What the register says is below; what to do with it is a
  decision for the orchestrating session.
- **Implied crossings stand at every arm of every junction**, laneways included, unless a mapped crossing is within 25 m.
  Many are places where people do cross; some are where the law or a fence says they should not. They are marked unmarked
  and inferred.
- **Transport for NSW's network is matched by place.** It does not carry OpenStreetMap's ids, so a riding line takes its kind
  when at least two of three points along it lie within 12 m of a State line running the same way. Victoria's names the way
  and the direction, so it is joined exactly.
- **Two of the State's names do not say whether a lane is marked**: Transport for NSW's *Parking Lane* (along 1,047 km of
  streets OpenStreetMap shows without a lane, and 291 km where it shows one) and Victoria's *Intermittent/informal (on-road)*
  (152 km of OpenStreetMap's lanes). Both now agree with either `street` or `lane` and change nothing; the log counts them
  under agreed. Shoulders (*Emergency Stopping Lane*, *High-speed Shoulder*) are `street`, and are followed where
  OpenStreetMap says `lane`.
- **A lane the State names is marked `mapped` 1**, as a lane from the street's tags is: the contract has no value for "named
  by the State".
- **A tunnel's links lie at the ground's height** (as the brief allows), with the tunnel bit set: the page should not draw
  people on them as though they were in the street above.

## The State's bicycle networks against OpenStreetMap

What the bake's log says, in kilometres of riding link (one per direction on a two-way street):

**Sydney** (`tfnsw-bicycle-network`):

| | km |
|---|---|
| agreed | street 4,167.4, shared 1,976.3, lane (the State: Parking Lane) 291.1, lane 73.3, cycleway 54.7 |
| changed to the State's kind | lane -> street 145.6, cycleway -> shared 44.7, street -> lane 32.1, cycleway -> street 14.6, cycleway -> lane 0.1 |
| changed, by the State's own name | lane -> Emergency Stopping Lane 51.4, lane -> Mixed Traffic 49.6, cycleway -> Shared Use Path 44.7, lane -> High-speed Shoulder 41.7, street -> Bicycle Lane 28.5, cycleway -> High-speed Shoulder 6.3, cycleway -> Parking Lane 4.8, street -> Bus Lane 3.7, cycleway -> Mixed Traffic 3.1, lane -> Quietway 2.7, and 0.7 in 4 more |
| kept (the State's kind does not apply to the link's) | crossing (the State: shared) 56.0, shared (the State: cycleway) 27.3, track (the State: shared) 16.0, crossing (the State: cycleway) 2.8, mall (the State: shared) 2.6 |
| the State's lines no riding link was matched to | shared 464.1, street 75.2, cycleway 13.8, lane 1.1 |

**Melbourne** (`dtp-bicycle-infrastructure-network`):

| | km |
|---|---|
| agreed | shared 3,502.9, lane 1,945.9, street 499.2, cycleway 152.4, lane (the State: Intermittent/informal (on-road)) 152.1 |
| changed to the State's kind | cycleway -> shared 121.8, street -> lane 9.4, street -> cycleway 2.4, cycleway -> lane 2.3, cycleway -> street 0.4, lane -> cycleway 0.4, lane -> street 0.2 |
| changed, by the State's own name | cycleway -> Shared use path (off-road) 121.8, street -> Basic painted lane 9.0, street -> Protected bike lane (on-road) 2.4, cycleway -> Basic painted lane 1.5, cycleway -> Buffered painted lane 0.8, cycleway -> Shared street (sharrows) 0.4, lane -> Protected bike lane (on-road) 0.4, lane -> Shared street (sharrows) 0.2, street -> Buffered painted lane 0.2, street -> Shared bike/parking lane 0.2 |
| kept (the State's kind does not apply to the link's) | crossing (the State: shared) 26.0, shared (the State: cycleway) 20.6, mall (the State: shared) 4.5, crossing (the State: cycleway) 1.3, track (the State: shared) 0.5 |
| the State's lines no riding link was matched to | shared 51.2, cycleway 37.2, lane 11.1, street 3.9 |

Transport for NSW's shared paths that no riding link was matched to (464 km in Sydney) are either paths OpenStreetMap maps as
footways without `bicycle=yes`, where the bake lets no one ride though the State says riders may, or paths it does not map at
all; which, and how much of each, was not measured. They are counted, not added.

## Footpaths by council area

Kilometres of footpath link (one per side of a street), counted where the link's middle lies; "other walking ways" are paths,
shared paths, crossings, steps, malls, tracks and street edges people walk on.

**Sydney**

| Council | mapped | tagged | inferred | inferred share | other walking ways |
|---|---|---|---|---|---|
| Blacktown | 1,044.7 | 24.6 | 2,070.5 | 66% | 1,529.9 |
| Penrith | 524.0 | 2.7 | 1,850.2 | 78% | 1,195.1 |
| Blue Mountains | 131.3 | 3.6 | 1,130.5 | 89% | 1,846.0 |
| Liverpool | 308.3 | 4.4 | 1,688.5 | 84% | 1,035.3 |
| Northern Beaches | 472.3 | 18.3 | 768.4 | 61% | 1,694.4 |
| Sutherland Shire | 336.7 | 25.0 | 1,064.7 | 75% | 1,312.5 |
| The Hills Shire | 256.3 | 7.9 | 1,495.5 | 85% | 923.7 |
| Canterbury-Bankstown | 737.9 | 33.0 | 984.9 | 56% | 853.5 |
| Campbelltown | 207.6 | 1.8 | 1,306.1 | 86% | 846.6 |
| Camden | 127.2 | 1.0 | 1,314.7 | 91% | 824.8 |
| City Of Parramatta | 430.3 | 27.3 | 842.3 | 65% | 734.7 |
| Fairfield | 315.5 | 2.6 | 1,020.6 | 76% | 580.6 |
| Hornsby | 218.0 | 19.5 | 941.9 | 80% | 703.9 |
| Cumberland | 488.6 | 11.3 | 737.4 | 60% | 540.5 |
| Ku-Ring-Gai | 183.7 | 28.9 | 631.4 | 75% | 585.2 |
| Inner West | 324.9 | 206.8 | 252.4 | 32% | 536.4 |
| Sydney | 278.1 | 67.2 | 194.4 | 36% | 662.6 |
| Bayside | 282.7 | 20.2 | 435.0 | 59% | 403.7 |
| Wollondilly | 8.0 | 0.2 | 714.0 | 99% | 368.1 |
| Ryde | 212.6 | 23.9 | 375.4 | 61% | 453.5 |
| Randwick | 221.4 | 53.3 | 326.6 | 54% | 446.2 |
| Hawkesbury | 46.2 | 0.0 | 641.9 | 93% | 336.6 |
| Georges River | 248.3 | 22.4 | 481.2 | 64% | 270.8 |
| Canada Bay | 164.5 | 22.0 | 190.3 | 51% | 251.5 |
| Willoughby | 172.0 | 46.3 | 156.3 | 42% | 246.8 |
| North Sydney | 202.6 | 4.6 | 49.2 | 19% | 163.6 |
| Woollahra | 80.1 | 44.4 | 122.8 | 50% | 149.9 |
| Strathfield | 127.3 | 17.6 | 38.0 | 21% | 155.6 |
| Waverley | 92.3 | 20.5 | 91.2 | 45% | 133.2 |
| Lane Cove | 67.1 | 21.2 | 79.4 | 47% | 122.7 |
| Mosman | 55.3 | 11.6 | 95.5 | 59% | 111.2 |
| Burwood | 80.4 | 20.5 | 46.6 | 32% | 82.8 |
| Hunters Hill | 31.1 | 0.6 | 69.3 | 69% | 57.1 |
| Unincorporated - Sydney Harbour Area | 0.8 | 0.0 | 0.2 | 20% | 41.4 |
| Unincorporated - Botany Bay Area | 0.0 | 0.0 | 0.0 | 0% | 0.7 |
| **(all)** | 8,477.9 | 815.0 | 22,207.3 | 70% | 20,201.2 |

**Melbourne**

| Council | mapped | tagged | inferred | inferred share | other walking ways |
|---|---|---|---|---|---|
| Casey | 987.7 | 11.2 | 2,317.8 | 70% | 2,601.7 |
| Wyndham | 851.8 | 8.6 | 1,803.4 | 68% | 2,684.1 |
| Whittlesea | 1,584.6 | 0.9 | 767.8 | 33% | 1,469.4 |
| Hume | 946.2 | 4.4 | 1,386.6 | 59% | 1,454.1 |
| Yarra Ranges | 273.5 | 6.0 | 1,728.4 | 86% | 1,185.9 |
| Melton | 307.7 | 1.2 | 1,385.0 | 82% | 1,317.2 |
| Brimbank | 1,070.9 | 0.7 | 613.5 | 36% | 1,117.6 |
| Knox | 202.2 | 4.5 | 417.3 | 67% | 1,766.1 |
| Monash | 1,067.9 | 25.0 | 506.6 | 32% | 679.6 |
| Greater Dandenong | 683.4 | 35.8 | 654.0 | 48% | 767.7 |
| Nillumbik | 140.6 | 3.3 | 1,439.0 | 91% | 552.6 |
| Kingston | 839.9 | 12.1 | 477.8 | 36% | 735.8 |
| Merri-Bek | 982.9 | 7.3 | 124.5 | 11% | 815.7 |
| Whitehorse | 552.7 | 25.7 | 690.0 | 54% | 659.3 |
| Boroondara | 868.0 | 8.2 | 406.7 | 32% | 640.9 |
| Manningham | 473.2 | 19.3 | 737.0 | 60% | 663.7 |
| Frankston | 297.3 | 16.6 | 883.0 | 74% | 659.7 |
| Darebin | 1,026.5 | 5.5 | 132.0 | 11% | 660.5 |
| Banyule | 836.5 | 18.2 | 359.6 | 30% | 476.5 |
| Maroondah | 372.5 | 7.0 | 625.6 | 62% | 508.9 |
| Hobsons Bay | 333.9 | 2.7 | 300.1 | 47% | 820.6 |
| Moonee Valley | 516.4 | 22.9 | 138.2 | 20% | 714.3 |
| Melbourne | 324.0 | 8.3 | 146.3 | 31% | 792.8 |
| Glen Eira | 617.8 | 3.6 | 188.2 | 23% | 446.2 |
| Bayside | 667.5 | 1.5 | 110.1 | 14% | 340.4 |
| Maribyrnong | 465.6 | 0.9 | 162.1 | 26% | 385.0 |
| Yarra | 421.8 | 7.0 | 99.5 | 19% | 439.5 |
| Stonnington | 511.2 | 7.5 | 79.4 | 13% | 346.7 |
| Port Phillip | 137.6 | 87.3 | 208.9 | 48% | 424.2 |
| Cardinia | 67.8 | 0.0 | 260.2 | 79% | 233.0 |
| Greater Geelong | 4.9 | 0.0 | 336.9 | 99% | 54.6 |
| (outside a council area) | 2.9 | 0.0 | 14.4 | 83% | 12.9 |
| **(all)** | 18,437.3 | 363.5 | 19,499.9 | 51% | 26,427.4 |

## Waverley's footpath register

The register (`waverley-streets-2021`, 4,053 footpath outlines covering 0.37 km²) against the network in Waverley:

| | km in Waverley | within 1.5 m of a registered footpath |
|---|---|---|
| mapped footpaths (OpenStreetMap's own ways) | 92.2 | 97.7% |
| tagged footpaths (from the street's tags) | 20.5 | 44.6% |
| inferred footpaths | 90.9 | 39.9% |

How far the inferred and tagged footpaths lie from the nearest registered one, sampled every 2 m:

| | on it | under 1.5 m | 1.5 to 3 m | 3 to 5 m | 5 to 10 m | over 10 m | median |
|---|---|---|---|---|---|---|---|
| inferred | 17.5% | 22.3% | 24.9% | 14.9% | 9.2% | 11.2% | 2.1 m |
| tagged | 19.3% | 25.2% | 32.6% | 14.4% | 5.6% | 2.8% | 1.8 m |
| mapped | 77.4% | 20.2% | 0.8% | 0.4% | 0.3% | 1.0% | 0 m |

So the register and OpenStreetMap's mapped footpaths agree, and the inference is right about where footpaths are more than
about where in the street they run: 80% of its length lies within 5 m of a registered footpath, at a median of 2.1 m from it.
The casing is drawn against the kerb, and a footpath beyond a grass verge would lie about that much further out; which side
the inferred link falls on was not measured. About 11% of it has no registered footpath within 10 m. The register's footpaths are narrower than the casing: where the bake infers 2.25 m
the register's median is 1.8 m, and where it infers 1.75 m, 1.4 m. Of the register's footpaths, 72% are at least half within
1.5 m of a walking link of any kind.

## What M must know

- A link's week is written in `_links`, by `week(mode, kind, land, allowed)`: `land` is an index into `paths.LAND` (centre,
  residential, industrial, park, campus, other) from the land use drawn under the link's middle (`land_of`). The model can
  replace `week()`, or take the pieces from `FIN` and the link's attributes (`a`) where `week()` is called. Inside the bake
  each link also carries `src`, the OpenStreetMap way and which part of it; the tile does not.
- `tide` is the share heading along the link's own direction. Riding links on the carriageway are one way, in the direction
  of traffic on that side (left-hand); every other link runs the way its line was drawn, and a one-way path says so.
- On a street with no footpath on a side, the riding link on that side carries the walkers too (kind `street`, walking and
  riding allowed). A street's walkers are otherwise on its footpath links, two per street, one per side.
- Implied crossings and the junction step's unmarked crossings are many (182,488 implied in Sydney, 249,285 in Melbourne);
  the default table gives a crossing half its footpath's walkers. A crossing carries those who cross there, not those who pass.
- Station, stop and wharf nodes: link ends whose byte 6 says so (Sydney: 736 link ends at stations, 43,036 at stops, 161 at
  wharves; Melbourne: 597, 34,745 and 29). S's `stations.json` leaves `nodes` empty for N: a station's node keys are the
  `ends` of links whose byte 6 marks a station, near its entrances; matching them is a step for whoever merges S and N.

## What R must know

- The full cities are baked in this worktree, `web/public/sydney/city/` and `web/public/melbourne/city/`, with `tiles.p` in
  their `meta.json` (`v` Sydney `cc98eb8ec4`, Melbourne `d869a81180`). They replace the first tiles of `n-first-tiles.md`:
  the same kind of tile, the whole city, ids and keys as before where the way and its cutting did not change.
- Sizes are above: a 1 km tile is 6 KB at the median and 147 KB at most in Sydney (20 KB and 212 KB in Melbourne).
- Footpaths lie in the middle of the casing the city draws; riders 1 m in from the kerb on the left, tapering over 8 m into
  the middle of the junction, where every street's riding links share one node. Draw them through the junction from there.
- Two link ends are one node when their keys are equal and their end vertices are the same point; the bake guarantees both.
- Heights are the ground's as drawn, rounded up to 1/16 m (as the overlays are), so a figure's feet sit on the casing.
  Links that rise to a deck do so over their last 30 m, a little above the ground they cross there.
- Links in tunnels are at the ground's height above the tunnel, with the tunnel bit: hide their people.

## Keys and permissions

None. Every input is open and fetched without a key: OpenStreetMap through the bake's own extract, the State's bicycle
networks, the council areas and Waverley's register from their public portals.

## The sentence in the feed

The network is a map of where people can walk and ride; it says nothing of the present hour, so it supports no sentence of
the feed's own. It supports a sentence in a layer's note or a link's panel, of what is known about the link: "This footpath is
inferred from the street's casing: nobody has mapped it", or "Transport for NSW's bicycle network calls this street a
shoulder; OpenStreetMap maps a lane". And by council: "Of Waverley's 204 km of footpath, 92 km are mapped in OpenStreetMap,
21 km come from the streets' tags and 91 km are inferred."

## For the next person

- `paths.py state GEO STATE` keeps what the network needs from the bake's preparation (70 s); `paths.py tiles STATE OUT
  [south,west,north,east]` bakes the network from it in a box (20 s) or whole (7 to 11 min), into a clone of a pinned city
  (`cp -cR`). That is how to work on the network without a full bake.
- `paths_check.py` on a whole city takes about 5 minutes and 14 GB (Sydney); most of it is building the two graphs.
- The pinned cities' compare takes about 10 minutes per city.

## 8 December 2026: the stations' nodes, the malls' widths, and who may ride on them

The three things "After wave 1" in the plan left to this workstream, on this branch after bringing it up to the plan
branch (b9c26e4). Nothing is pushed, merged or deployed, and none of the amendments needed changing. Both cities are baked
whole again in this worktree's `web/public/<city>/city` (`v` Sydney `7eae6431e1`, Melbourne `30281ba2ee`), for the model
workstream to clone (`cp -cR`).

| Commit | What |
|---|---|
| d9c99d0 | the stations' nodes (`paths.station_nodes`, `paths.py stations`), the malls' widths (`paths.widen_malls`), their tests, the hooks in `bake.py` and `codec.py`, `ARCHITECTURE.md` |
| (last) | this section |

### The stations' nodes

The bake writes `city/stations.json`, `[{ "id", "nodes": [keys] }]` and nothing else, one entry for each station, stop group
and wharf of `shared/movement/<city>/stations.json` that it can place, and `meta.json` names it as `stations`. S's file is
read and never written; its `nodes` stay empty. `codec.py` puts the file in `v` and writes its `.gz`, as for `trees.json`.

An entry's nodes are found from its entrances in S's file; with none, from its platforms (the timetable's stops for the ids
its feeds use, and their children); with neither, from its place. From each entrance or platform, the nearest node of the
network marked as the entry's kind (byte 6: a station entrance for a station, a stop for a stop group, a wharf for a
wharf), within 25 m of an entrance or 40 m of a platform; from a place, every such node within 60 m (a station or wharf)
or 25 m (a stop). Where no marked node is in reach, the nearest end of any walking link within the same reach stands for
it. These are the reaches the network already uses to attach stops (`STOP_REACH`).

| | Sydney | Melbourne |
|---|---|---|
| entries placed | 364 of 364 | 1,327 of 1,328 |
| stations by their entrances | 195 | 210 |
| stations by their platforms, or their place | 5 by their place | 5 by their platforms |
| stop groups | 69 by their platforms (bus stops), 58 by their place (light rail) | 1,112 by their platforms |
| wharves | 37 by their place | none in the file |
| left out | none | Caroline Springs Station (`vic:rail:RVH`): no entrances in S's file, and the nearest walking node is 85 m from its place and platform, beyond the 60 m reach |
| entrances in S's file | 763: 334 at a node marked as an entrance, 428 at a walking link's node, 1 with no node within 25 m | 809: 248 marked, 561 a walking link's node, none without |
| an entrance to its node (median, 90%, furthest) | 3.1 m, 19.0 m, 24.9 m | 1.7 m, 18.5 m, 24.9 m |
| keys in the file | 1,166 | 2,757 |

Sydney's timetable in the bake (`.geo/sydney/misc/gtfs.zip`) holds only the buses, so light rail stops and wharves are found
from their place. Most of S's entrances are Transport for NSW's (688 of Sydney's 763) and PTV's (794 of Melbourne's 809),
not OpenStreetMap's, so more than half (56% in Sydney, 69% in Melbourne) land on a walking link's node within 25 m rather
than on a node the network marks as an entrance.

`paths.py stations CITY_DIR GEO` places them again from a baked city's `p` tiles in under a minute, without baking the
network: for when S's file changes. Both cities' files above were written by it, after the bake, for this reason: the first
bake's run of `station_nodes` took a node to be its key alone, but keys are 31-bit hashes and repeat across a city (543 keys
are shared by more than one walking node in Sydney, 1,397 in Melbourne), and it listed a place's nodes in an order that
hung on the tiles'. Placed again, 42 Sydney entries and 3 Melbourne ones came out differently: other nodes, or the same ones
in another order. A node is now its key and its point, and of two nodes as near as each other the smaller key goes
first; a fresh placement from the tiles gives the files byte for byte, and `codec.py` gives the same `v`.

**For R.** `leaving()` in `web/src/engine/people.ts` starts a pulse only at a link end whose byte 6 says 1, a station's
entrance, and whose key is in the station's `nodes`. So stop groups and wharves never start a pulse, and of the stations
only those with a node marked as an entrance do: 117 of 200 in Sydney, 121 of 215 in Melbourne. The others' nodes are
walking links' ends near entrances with no node marked as an entrance within 25 m. And two keys in each
city's file are also the key of another walking node elsewhere (Sydney 1711329382 and 1322429122, Melbourne 1217316165 and
1971182236): a page matching by key alone should take only the one near the station. Either the page takes any listed node,
or the bake marks the nodes it finds from S's entrances as entrances in the `p` tiles, which would change byte 6 in the
tiles around 83 stations in Sydney and 94 in Melbourne. That is for the orchestrating session; neither is done.

### A mall's and a square's width

Where OpenStreetMap maps a pedestrian street or square (`highway=pedestrian`) as an area as well as a way, the way's link
takes the area's width and, where it has the area to itself, runs down its middle (`paths.widen_malls`). Every 2 m along
the way a cross-section of the area is drawn square to it; none where the area reaches farther across the way than along it,
since there the way crosses the area rather than runs down it. Where another mapped line (a footpath, a street, the way
itself coming back) crosses a cross-section, the way's share ends halfway to it.

- A way whose cross-sections mostly reach the area's edges on both sides has the area to itself. It moves to their middles,
  smoothed along 22 m and never more than 10 m from where it is mapped, given a point every 10 m so that it can follow
  them, and comes back to its mapped place over 10 m where it meets a street or a pedestrian way that keeps its place. A
  footpath that shares one of its points moves with it.
- A way that shares its area with other mapped lines (a square crossed by several paths, a street with its footpaths
  mapped inside it, as George Street and Bourke Street Mall are), or lies more than 10 m from the middle, keeps its place.
- Either way the width is twice the nearer side of its share, measured from where the link now lies, the median along it,
  at most 63.75 m (the byte's limit): the whole cross-section for a link down the middle.
- **A way with no area** keeps its place and its width: its `width` tag if it has one, else 5 m, as in the first bake.
  These are most of both cities' pedestrian ways.

| km of pedestrian way | Sydney | Melbourne |
|---|---|---|
| laid down the middle of their area | 8.6 | 3.7 |
| sharing their area with other lines, kept in place | 5.6 | 1.7 |
| more than 10 m from the middle, kept in place | 0.1 | 0.3 |
| mostly crossing their area, kept as they were | 0.6 | 0.5 |
| mostly outside their area, kept as they were | 3.6 | 7.9 |
| with no area, kept as they were | 26.4 | 31.7 |
| `mall` links wider than 5 m, before and after | 1.6 and 12.8 | 1.0 and 6.4 |

Pitt Street Mall's link (1953383123, tile −1_−1) is now 19.0 m wide where it was 5 m. Its way already ran within 1.4 m of
the mall's middle (measured every 40 m across the mapped area, 18 to 21 m wide); the link now runs within 0.1 m of it. So
what changes there is the width; the link was never more than 1.4 m to one side, and a crowd hugging the western edge was
not following it there. The link is now 141 m long where it was 194 m: two paths that stop short of the mall on its west
side ended 10.2 m and 10.3 m from the old link, just beyond the 10 m within which the network joins a loose end to the
nearest walking link (`LOOSE`), and 9.1 m and 9.0 m from the new one, so each is now joined to it by a short link and the
mall's link is cut at both. Bourke Street Mall (way 208555243) keeps its place, at 9.25 m where it was 5 m: its area holds
other mapped lines. The worst moves were in squares, Circular Quay's forecourt and Barangaroo's: a way along a
building's edge was pulled towards the open square, and three ways meeting at one point pulled it three ways. Those cases
are why a way sharing its area stays put, and why no way moves more than 10 m.

### Who may ride where

Pitt Street Mall's way (3987217) is tagged, of what the bake keeps, `highway=pedestrian`, `bicycle=yes`,
`surface=paving_stones`, `lit=yes`. The rule the bake applies (`paths.access`) follows the tags and asserts nothing of the law:
on a `highway=pedestrian` way, as on a footway, path or steps, riding is allowed only where `bicycle` says `yes`,
`designated`, `permissive`, `official`, `destination` or `customers`, and not where it says `no`, `private`, `use_sidepath`,
`dismount` or `discouraged`, or says nothing. So Pitt Street Mall's link allows riding because its tag says so, and the
default week puts riders on it; Bourke Street Mall's (`bicycle=no`) does not.

| km of `mall` link | Sydney | Melbourne |
|---|---|---|
| in all, before and after | 46.4 and 46.5 | 47.0 and 47.1 |
| riding allowed, before and after | 12.6 and 12.7 | 11.3 and 11.3 |
| of the pedestrian ways, by `bicycle`: riding allowed | `yes` 8.4, `designated` 4.1, `permissive` 0.1 | `yes` 6.5, `designated` 4.6, `permissive` 0.1 |
| riding not allowed | untagged 30.5, `no` 1.9, `dismount` 1.1, `separate` 0.1 | untagged 22.9, `no` 12.1, `dismount` 0.8 |

The rule is unchanged; the 0.1 km more after is the moved ways' new length.

### That nothing else changed

`tools/bake/compare_city.py` against the release tars (Sydney `acfe1dcf21`, Melbourne `b83ba1c6b2`), the same compare as
after the first bake:

| | Sydney | Melbourne |
|---|---|---|
| g, f, b, m, t tiles; `height.bin`, `shore.bin`, `places.json`, `shapes.json`, `trees.json`, and their `.gz` | the same bytes | the same bytes |
| l tiles | 109 the same bytes, 162 the same content in another order | 107 and 141 |
| p tiles, `stations.json` and its `.gz` | only in the new | only in the new |
| `meta.json` | `built`, `stations` and `v` differ | the same three |

The `l` tiles' order changes on any rebake (bake.py's pool), as it did after the first bake.

Against the first bake's `p` tiles (cloned before rebaking), 46 of Sydney's 4,364 tiles changed and 37 of Melbourne's
3,769. To be sure the new code made every change, the network step was run again for each whole city from the same saved
state (`.geo/<city>/paths-state.pkl`), once with `paths.py` as at 0415e3b and once as at d9c99d0. The first gives the first
bake's `p` tiles byte for byte and the second gives this bake's, so the bake is deterministic and nothing below is chance.

| links in the 46 and 37 changed tiles | Sydney | Melbourne |
|---|---|---|
| the same | 109,943 | 137,646 |
| `mall` links changed | 518, of which 233 only in width | 221, of which 80 only in width |
| other links changed | 332 (footpaths 130, paths 122, shared 36, crossings 28, steps 10, streets 6) | 185 (footpaths 73, paths 66, shared 21, crossings 11, streets 10, steps 4) |
| added, removed | 34, 34 | 38, 25 |
| link ends' keys gone, new | 261, 259 | 121, 134 |

So ids and keys moved. A key is the hash of its point, so an end that moves takes a new key, and so does every link end
that meets it there. A link's id is the hash of its line's source and its piece's number along that line: a line is cut
at every point where something joins it, then into pieces of at most 450 m, and the pieces are numbered from its start.
Where a moved way now meets a line at a new point, or no longer meets it at an old one, every piece after that point
along the line takes another number, and so another id. So an id can also outlive its piece. Pitt Street Mall's way was two pieces, 194 m
(1953383123) and 6.8 m at its south end (1598230800); cut at the two new joins (above), it is four, and 1598230800 is now
the 27.8 m piece after the first join, while the 6.8 m piece is 152680086. A page that keeps anything by link id across a
rebake should check the link's ends too.

Of the changed, added and removed links that are not `mall` links, all but a few lie within 15 m of a `mall` link that
changed: footpaths, paths and crossings that meet a moved way, the loose ends newly joined to it or no longer joined, and
the pieces of their lines. Farther away lie 23 of the first bake's links and 27 of this one's in Sydney, and 46 and 46 in
Melbourne:

- **The same line under another id.** 19 links in Sydney and 20 in Melbourne: later pieces of footpaths and paths that
  pass a moved mall and were cut once more or once less beside it, so every piece after the cut took the next or the
  previous number. They lie 49 to 219 m from a changed mall in Sydney (tiles 4_−9, 5_−3, −1_−1, −1_−4) and 74 to 130 m in
  Melbourne (−7_−1, 6_−2, 6_−1), except Melbourne's in 0_4 and 1_8, which are of the next kind.
- **Ends that met another line.** The rest are links of a quarter metre to a metre, with a few longer pieces cut at them:
  0.02 km of line on each side in Sydney and 0.07 km in Melbourne. Sydney's in 1_−1 and −84_15 lie 16 m and 20 m from a
  changed mall and are its doing. The others lie far from any change. In Sydney's −1_9, 5.9 km away, at a street's end,
  the ends of two footpaths, each within 0.3 m of both of the street's walking edges, now meet the other edge, and two
  corner links there, 3 cm long before and so dropped, are 0.42 m long and kept, as four quarter-metre links. In
  Melbourne's 1_7 and 1_8, 3.3 km away, a path's end now meets a street's other walking edge, so a 48 m piece of that edge
  starts 0.7 m further along and the pieces after it took new ids. The bits of 0.2 to 1.2 m in Melbourne's 0_4, 0_−2, 1_0
  to 1_3, −2_1, −1_−1, −1_4 and 0_−1 are of the same kind.

The cause of these is in the first commit of this workstream, not in the malls. `attach_ends` moves the end of a walking
line onto any walking line within 0.3 m of it, and where two lines are that near, it takes the first the search tree
returns rather than the nearer. The tree is built over the whole city's walking lines, and the order in which it returns
two candidates hangs on how it packs all of them (Shapely 2.2 returns a point's matches in the tree's order, not by index:
tried on 5,000 random lines). So a change of points anywhere, here the malls', can turn the choice at a spot kilometres
away. That is why a small box around Sydney's −1_9, baked with the old code, already gives the new outcome there. An end
moves at most 0.3 m either way, and the routes do not notice. Taking the nearest line, and of two as near the smaller key,
would make the step independent of the rest of the city; it would also change links wherever an end lies within 0.3 m of
two lines, in both cities, so it is not done here and is left to the orchestrating session.

The ground check finds one link per city more than 0.3 m from what it is drawn on, the same two as after the first bake
(0.37 m, way 1510897983; 0.43 m, way 24591289). The routes are as they were: Town Hall to the Opera House 0.9994 of the
map's length (0.9995 before), the bridge's eastern walkway 1.014, its western cycleway 1.0037, Flinders Street to the MCG
1.0047. The network falls into as many unconnected parts as before (3,953 in Sydney, 4,540 in Melbourne), and has 0.1 km
more link in each city.

## 8 December 2026: the third bake

The orchestrating session's third round: five changes, measured before the bake and decided on, then both cities baked
whole (Melbourne first). This branch was brought up to the plan branch (363be86) before the bake. Nothing is pushed, merged
or deployed. The bakes are in this worktree's `web/public/<city>/city`, `v` Sydney `c2e598723d` and Melbourne `9a69060edf`,
for the model workstream to clone (`cp -cR`).

| Commit | What |
|---|---|
| 0f47fc9 | `attach_ends` takes the nearest line; the stations' nodes marked in byte 6; replacement bus stops left out of a station's platforms |
| db70b8b | byte 1's bit 7 (`push`) in `ptile.py`, `ptile.ts`, the fixture and their tests; `paths.push_gaps`, the model's rule |
| cea4f06 | the plan branch merged in (363be86) |
| 02fc13b | the cover test for a mapped footway starts 3 m inside the kerb (`COVER_BAND`, `COVER_MID`), and its test |
| (last) | this section |

### The contract's amendment: byte 1, bit 7

Bit 7 of byte 1, which the contract left as 0, now says "riders walk their bicycles here". The bake sets it only together
with bits 0 and 1 (walking and riding); `ptile._attrs` refuses it otherwise. So a reader that ignores the bit sees a link
riders may use, and one that reads it knows a rider there is on foot. `ptile.links` and `ptile.ts`'s `PLink` carry it as
`push`. The fixture's link 20 is a 12 m footway off the end of the footbridge, marked. The contract's words are the
orchestrating session's (the plan, "Amendments from wave 2").

### A join takes the nearest

`attach_ends` moves the end of a walking line onto the nearest walking line within 0.3 m, and of two as near, onto the
one at the smaller key (its point's key, then its source). The answer no longer depends on how a search tree packs the rest
of the city (the 8 December section above). An end moved onto another line's end goes where that end goes, if it moves too,
so the two still meet.

| | Sydney | Melbourne |
|---|---|---|
| ends attached (the third bake) | 120,001 | 285,278 |
| of them, moved onto an end that moved too, and following it | 7,810 | 17,149 |
| ends with two or more lines in reach (measured before the footway rule) | 16,257 | 46,490 |
| of them, going to another line or point than before | 8,295 | 23,473 |
| link ids renumbered by it (a new cut renumbers every later piece of its line) | about 8,460 | about 44,800 |

Measured alone, before the footway rule, the change reaches 1,621 of Sydney's 4,364 `p` tiles and 2,142 of Melbourne's
3,769. Moves are at most 0.3 m; the routes did not change, and the walking network had 14 and 13 more unconnected parts.

### A station's nodes are marked

Every node `city/stations.json` lists is marked in byte 6 with its entry's kind (station, stop, wharf) where it carried no
mark (`paths.marks`, `paths.mark`, run in `station_nodes` before the tiles are written; `paths.py stations` marks the tiles
again when it places the entries again). A mark already there stays. Where entries of two kinds list one unmarked node,
station goes before wharf before stop (`MARK_FIRST`; one node in each city). So a pulse can start at any marked node an
entry lists.

| the third bake | Sydney | Melbourne |
|---|---|---|
| entries | 364 of 364 | 1,327 of 1,328 (Caroline Springs, as before) |
| nodes listed | 1,166 | 2,756 |
| carrying their entry's kind | 1,164 | 2,753 |
| carrying a stop's mark from before, in a station's list | 2 (Allawah, Rockdale) | 3 (Bonbeach, Footscray, Hawthorn) |
| entries with no marked node | none | none |
| listed keys that two marked nodes in the city share | none | none |

The five stations whose list holds a node marked as a stop all have other nodes marked as stations.

### Union, and entries whose nodes lie far apart

Union's (`vic:rail:UNN`) node 424 m from S's place came from stop 26321, "Union Rail Replacement Bus Stop", which the metro
train feed lists as a child of the station with the platform code "Replacement bus". It is not a platform. `place_stations`
now leaves out any stop whose platform code says replacement: 245 in the feeds, of which only Union's reached a node. S need
not drop it from Union's ids, since N would reach it as a child of the station anyway. Union's nodes are now at its
platforms (26535 to 26537), 128 m from S's place, which is the parent stop's point.

The other entries with a node more than 80 m from S's place (100 entry–stop pairs in Sydney, 32 in Melbourne) are real
stands of their group: each node lies within 40 m of a timetable stop of the group by rule, and the stops' names are the
group's. The distance is the group's spread, Central's eleven stands or two stops of one name on opposite corners (Austin
Hospital/Burgundy Street, 347 m apart), with S's place between them.

### One footway where the ground has one

A footpath the bake infers beside a street is left out along a stretch where a mapped way runs beside the street on that
side. The test for one now starts 3 m inside the kerb, where it started 0.5 m inside, and comes no nearer than 1 m to the
street's middle (`COVER_BAND`, `COVER_MID`); the rest of the test is as it was (every 8 m, 9 m beyond the kerb). Footways are
often mapped a metre or two inside the kerb the bake assumes, where the test did not look. `CoverInsideTheKerb` fails on
the old rule: a footway mapped 2 m inside the kerb is the street's footpath there, and the other side, and a street with
none mapped, keep the bake's own.

The measure: the bake's footpaths (kind footpath, mapped 0 or 1) running within 20° of parallel and within 8 m of a way
mapped on its own (mapped 2, not a carriageway's edge or a crossing), on the same side of the street, away from the mapped
link's ends. The centre is within 1.5 km of the frame's origin. Measured on the network step alone, from the saved states.

| | Sydney | Sydney's centre | Melbourne | Melbourne's centre |
|---|---|---|---|---|
| the bake's footpaths before, km | 22,992 | 54.7 | 19,843 | 22.5 |
| doubled before | 353.2 | 5.2 | 649.4 | 2.3 |
| of it beside a way mapped more than 0.5 m inside the kerb | 122.4 | 3.1 | 216.9 | 1.4 |
| doubled in stretches of 20 m or more, before and after | 120.9 and 12.8 | 2.6 and 0.1 | 173.9 and 43.4 | 1.1 and 0 |
| doubled after | 233.0 | 2.3 | 504.4 | 1.2 |
| footpath left out by the rule | 129.0 | 3.3 | 157.0 | 1.2 |
| of it with no mapped way within 10 m | 0.04 | 0 | 0.04 | 0 |
| of it beside a path, shared path or track in a park or reserve | 2.0 | 0.04 | 3.6 | 0 |
| for comparison: mapped footways beside another mapped footway | 457.3 | 35.9 | 642.9 | 14.8 |

What is left doubled is in pieces under 20 m: where a mapped footway ends or bends and the inferred footpath meets it,
which are the joins. A broader rule tried in scratch (tests every 4 m, gaps of up to 16 m bridged, free stretches under 12 m
dropped) left out 819 km in Sydney and 1,638 km in Melbourne to remove 252 and 437 km of doubles, 72 and 138 km of it beside
no mapped way at all, and split Melbourne's walking network further (4,553 parts to 4,962); it was not taken. The two
footpaths of a narrow lane are safe: the test keeps to its own side of the street's middle. The likeliest wrong drops are the
2.0 and 3.6 km beside park paths, where the bake takes a street to be wider than its mapped footways allow; the mapped way
is kept there, so the walk goes on. Waverley's register: inferred footpath on a registered footpath 39.9% before, 39.6% after.

In the centres the bake's footpaths doubling a mapped one were few (5.2 and 2.3 km), and mapped footways beside other
mapped footways many (35.9 and 14.8 km). The bake keeps every mapped way, so spreading people across those parallels is
the model's or the drawing's to do.

### Riders who walk across

`paths.push_gaps` runs on the finished links, before the stations' nodes are placed. It is the model's rule
(`tools/movement/modellib/assign.py`, `push_gaps`): a walk-only link u–v of length l opens to riding when d(u) + l + d(v) is
at most 30 m, d being the distance from the nearest end of a riding link along walk-only links of at most 30 m each, with
the model's nodes (a key and a point in sixteenths of a metre), lengths (along in three dimensions, in quarter metres) and
0.01 m added to each link in the search. Opened links get the riding bit and bit 7, and a default riding week of none.
Steps are among them (`PUSH_STEPS = True`, decided: riders carry bicycles up short flights). The rule is geometry only;
which pushes are worth taking is the model's to judge (decided).

| the third bake | Sydney | Melbourne |
|---|---|---|
| links with bit 7 | 360,118 | 586,176 |
| km | 1,309.5 | 1,983.8 |
| crossing | 515.1 | 760.1 |
| footpath | 445.8 | 664.0 |
| path | 293.9 | 498.9 |
| street (walk-only) | 24.3 | 44.0 |
| track | 17.5 | 10.1 |
| steps | 10.9 (1,953 links) | 5.05 (867 links) |
| mall | 2.2 | 1.6 |
| places where riding stops and walking goes on, before and after | 6,926 and 47,666 | 8,468 and 68,465 |

It is so large because every crossing is cut where it crosses the riding line along the carriageway's edge, so its halves
are walk-only links a few metres long with a riding node at one end; the rule opens them, and the footpath corners round
them, at nearly every junction. It also opens spurs of up to 15 m off a riding node, since d(v) counts the walk back: a spur
moves a dead end rather than closing it, which is why there are more of them after. On the second bakes, of Sydney's 6,909
dead ends 3,903 had a walk of 30 m or less to another riding link and the rule joined them; 1,545 had only a spur; 1,461
neither. Melbourne's 8,462: 4,238, 2,201 and 2,023. In the spurs: 476 km of Sydney's marked links and 731 km of Melbourne's.

### The third bakes against the pinned cities and the second bakes

`compare_city.py` against the release tars (Sydney `acfe1dcf21`, Melbourne `b83ba1c6b2`):

| | Sydney | Melbourne |
|---|---|---|
| g, f, b, m, t tiles; `height.bin`, `shore.bin`, `places.json`, `trees.json`, and their `.gz` | the same bytes | the same bytes |
| `shapes.json` and its `.gz` | the same content, two keys of `bus` in another order | the same bytes |
| l tiles | 114 the same bytes, 157 the same content in another order | 101 and 147 |
| p tiles, `stations.json` and its `.gz` | only in the new | only in the new |
| `meta.json` | `built`, `stations`, `v`, and `tiles.p` | the same four |

`shapes.py` writes the bus routes in the order of a Python set (above, "What was verified"); the second bake happened to
match the release's order and this one swapped two routes (positions 636 and 637 of `bus`). The tree tiles the compare
lists "at the cap" (2,769 and 191) are a note on tiles that hold the most trees a tile may, not a difference: every `t` tile
is the same bytes.

| against the second bake | Sydney | Melbourne |
|---|---|---|
| `p` tiles changed | 2,872 of 4,364 | 2,910 of 3,769 |
| links, second and third | 2,398,405 and 2,392,117 | 4,123,965 and 4,119,570 |
| km of link | 87,100.0 and 86,978.7 | 110,550.4 and 110,408.2 |
| walking km | 51,701.5 and 51,580.2 | 64,728.1 and 64,585.9 |
| riding km (of it with bit 7) | 46,304.9 and 47,614.5 (1,309.5) | 57,647.9 and 59,631.7 (1,983.8) |
| `p` tiles, MB gzipped | 71.44 and 71.52 | 102.30 and 102.54 |

The links marked with bit 7 are the model's rule's, link for link, on these bakes. With bit 7 and the riding bit it brought
taken off, the model's `assign.push_gaps` (run from M's worktree, read only) opens exactly the links the bake marked:
360,118 in Sydney and 586,176 in Melbourne, none on one side only.

The routes are within 5% of the map's: Town Hall to the Opera House 0.9995, the bridge's eastern walkway 1.014, its western
cycleway 1.0049 (1.0037 before: its start now meets the riding network 4.2 m away rather than 6.4 m, more links being open
to riding), Flinders Street to the MCG
1.0047. The largest walking part holds 97.74% of Sydney's walking network and 98.17% of Melbourne's, as before; the
network falls into 3,942 and 4,532 parts (3,953 and 4,540 before). The ground check finds the same one link in each city
more than 0.3 m from what it is drawn on (0.37 m and 0.43 m).

The Harbour Bridge's cycleway (13 links, 1.76 km) is now in Sydney's largest riding part (46,727 km), joined at both ends
for a rider. At the south end the three links the model named (872803810, 1203589280, 422073145, tile −1_1) keep their ids
and carry bit 7, with the crossings and paths between them and Upper Fort Street. The north end, at Milsons Point, is a
ramp: the cycleway runs on as a shared path and a cycleway to the streets there, with no steps within 80 m; three short
links beside it (a 3.5 m path, two crossings) carry bit 7. A 12 m spur of the cycleway (1622892416, tile 0_2) leaves it
about 200 m short of its north end and leads nowhere, as mapped.

### What R, M and L must know

- **M.** On these bakes the links riders push along carry the riding bit and bit 7. Price them as pushes from bit 7, not
  as rides. Do not run `push_gaps` on these bakes: their ends are riding nodes, and the rule would open the walks beyond
  them (M's `assign.gaps` already takes the marked links where any are marked). Riders on them may now be written into `r`.
  Link ids changed with the nearest-line join and the footway rule (2,872 and 2,910 tiles): match the counters again.
- **R.** `people.ts` and `people-plan.ts` read the riding bit, so a reader of it alone takes 1,309.5 km of Sydney's
  footpaths and crossings, and 1,983.8 km of Melbourne's, as riding; read bit 7 (`PLink.push`) before any `p` tile reaches
  a visitor, and draw a rider there on foot. Their riding week is none until the model writes it. Byte 6 now marks every
  node `stations.json` lists, a stop's and a wharf's as well as a station's; five listed station nodes keep a stop's mark.
  Union's nodes moved from the replacement bus stop to its platforms.
- **L.** Nothing new beyond the riding weeks the model writes on the links marked with bit 7.

## 8 December 2026: motorways closed to riders

The model's review found riders on the Cahill Expressway (−33.86574, 151.21358, 140 a weekday) and on its on-ramp at
Macquarie Street (−33.86567, 151.21295). Commit 7097ac0 takes them off. Nothing is baked: the mend goes into the next
Sydney bake, on the orchestrating session's word.

### What gave them the riding bit

They are not on the Cahill Expressway itself. Its northbound way through the tunnel (4354635) is tagged `bicycle=no` and
its southbound way (4989960) carries no tag; the bake leaves both without riders. The riders were on the ramps beside it,
which OpenStreetMap tags as a ride along the shoulder from Macquarie Street to Woolloomooloo:

| way | what | tags |
|---|---|---|
| 4990149, 4990150 | the on-ramp from Macquarie Street and Shakespeare Place (99 m, 81 m) | `motorway_link`, `bicycle=yes`, `cycleway=shared_lane` |
| 207664259, 785917938 | the on-ramp on down to the tunnel (35 m, 243 m) | `motorway_link`, `bicycle=yes`, `cycleway=shoulder` |
| 304056519 | the Cahill Expressway where the ramp joins it (4 m) | `motorway`, `bicycle=designated`, `cycleway=shared_lane` |
| 52106169, 173918035, 1326375150, 207664251 | the Cowper Wharf Road exit (140, 142, 12 and 18 m) | `motorway_link`, `bicycle=yes`, `cycleway=shoulder` or `shared_lane` |

The bake's rule is that a motorway or its ramp (class 0) carries riders only where its `bicycle` tag says yes (`yes`,
`designated`, `permissive` and the like); a trunk road carries them unless the tag says no. The rule followed the tags.
The tags are wrong. Transport for NSW's bicycle network (CC BY, already an input of the bake) calls the Cahill Expressway's
carriageway there *Vehicle (motor) Only*, and has no riders' line along the Macquarie Street ramps. Spring Cycle's rules
say that riding the lanes of the Harbour Bridge, the Cahill Expressway and the Western Distributor is illegal in normal
traffic. Bicycles may not ride there.

### How far the rule reaches

Riding km on carriageways where OpenStreetMap or the road's class says bicycles may not go (a way's length times the
directions it is ridden in, from the kept states):

| | Sydney | Melbourne |
|---|---|---|
| motorways, opened by `bicycle=yes` or `designated` | 150.5 | 88.8 |
| motorway ramps, the same | 58.6 | 36.5 |
| trunk roads and their ramps tagged against bicycles | 0 | 0 |
| tunnels tagged against bicycles | 0 | 0 |
| of the motorways and ramps, along the State's *Emergency Stopping Lane* or *High-speed Shoulder* | 190.6 | (no such source) |
| of them, along the State's *Vehicle (motor) Only* | 9.7 | |
| of them, where the State has nothing | 8.3 | |

So the rule's reach is the motorways OpenStreetMap opens to riders. Sydney's are mostly shoulders the State itself gives
riders: the Hume Motorway, the M2, the M5, the M7 and the M4. Melbourne's are the outer freeways' shoulders (the Calder,
the Western, and the Princes west of Werribee), plus a few hundred metres of ramp ends. Victoria's network names no
motor-only roads, so nothing there can be checked against a second source. In tunnels, riders are on the State's shoulder
through the M2's 460 m tunnel (−33.764, 151.088) and short underpasses of the M5 and M7, and on short trunk underpasses
with no tag (1.2 km in Sydney).

The State's *Vehicle (motor) Only* cannot close riding everywhere. Along roads other than motorways it is also given to
streets riders may use: King Street in Newtown (trunk), William, Bathurst and Park Streets, Foucart Street (a living
street). Along a motorway it stands where the State gives riders no shoulder.

### The mend (`motor_only`, called in `build()` after `facts()`)

- A motorway or motorway ramp the tags open to riders is closed where the State's line running with it (within 12 m,
  `STATE_REACH['r']`, the nearest every 5 m) is *Vehicle (motor) Only* along half its length or more (`MOTOR_SHARE`).
- A run of such ways no longer than 150 m (`MOTOR_GAP`) with the State's shoulder on the ways before it and after it stays
  open. It is a break in the State's line where a ramp merges or leaves: four on the M4 at Homebush and Concord, 18 to 92
  m, 0.25 km in all. Without this the closure ran 1.9 km along the M4's shoulder there.
- Then, in the directions riders ride them, a motorway or ramp that arrives where every way on is one closed here, or
  leaves where every way in is, is closed too, until none changes, unless the State gives riders a shoulder along it.
- Trunk roads, tunnels and every other class are left as they were.

Tests (`MotorOnly` in `tools/bake/tests/test_paths.py`, five):
- A motorway the State calls motor only carries no riders, and nor does a ramp that leads only onto it. These two fail
  on the code before the mend.
- A motorway with the State's shoulder keeps its riders, and so does a 60 m break in that shoulder.
- A trunk road the State calls motor only keeps its riders.

192 Python tests pass.

### What it removes

| | Sydney | Melbourne |
|---|---|---|
| riding links removed (the network step on the kept state) | 102 (90 `street`, 9 `lane` beside a motorway; 3 short `street` pieces) | 0 |
| riding km removed | 10.07 | 0 |
| `p` tiles changed | 19 of 4,364 | 0 |
| ways closed: the State's motor only / leading only onto or off those / kept as a break | 9.48 / 0.82 / 0.25 km | — |

Nothing else changes in those tiles: no link is added or renumbered, and walking, bit 7 (360,118 links) and riding beside
every other class are the same. The run without the mend is the third bake's `p` tiles byte for byte. All nine Cahill ways
above are closed.

The largest closures:
- the Pacific Motorway's southbound carriageway for 3.2 km into Wahroonga, and its ramps there;
- the Gore Hill Freeway, 2.2 km;
- the Warringah Freeway and its on-ramps, 1.4 km;
- a Western Motorway on-ramp at −33.798, 150.857, 0.6 km;
- the Centenary Drive exit, 0.3 km;
- the Cahill ramps, 0.8 km.

### The cemetery path at Gore Hill (−33.82426, 151.18962)

The links there are OpenStreetMap paths inside Gore Hill Memorial Cemetery (way 159578188, `landuse=cemetery`, operator
Metropolitan Memorial Parks):
- 2104909705, 44 m: way 726826330, `highway=path`, `bicycle=no`, paving stones;
- the short pieces around it from ways 978107140 and 978107141. A 13 m piece of 978107141 carries bit 7: it is a walk of
  30 m or less between the cemetery's service road (`The Carriageway`, `bicycle=yes`) and another riding link.

None of these ways has an `access` tag, and the cemetery's gate is tagged `foot=yes`. The bake has 10 km of walking links
in the cemetery. The Carriageway runs through it from its north-west corner, towards the Pacific Highway, to its
south-east corner at Gore Hill Park; paths leave it east into the park and a track north into Royal North Shore
Hospital's grounds. So it is a through way, which is why the model routes people through it.

The public may walk it by day. The operator gives visiting hours of 6 am to 6 pm, and 6 am to 7 pm in daylight saving.
OpenStreetMap tags no hours, and a link's `d` bytes have no way to say "closed at night". Keeping walkers out after
closing is the model's to do (by hour, for this link set) or a later contract change. 1,311 a day is the model's figure;
the bake's placeholder week there is 115.

### The tile lists and the bus routes in one order

Two bakes of the same inputs wrote `meta.json`'s tile lists and `shapes.json`'s bus routes in different orders, so the
release and the worktree's bakes differed in those files with nothing changed. Both orders are now fixed:
- **`meta.json`'s tile lists.** The bake's pool lists tiles as they finish. `codec.tile_lists` puts each layer's tiles west
  to east and, within a column, south to north. `bake.py` writes them so, and `codec.py`, the bake's last step, writes them
  so again when it sets `v`. `v` does not change: it hashes the files, not the lists.
- **`shapes.json`'s bus routes.** A shape that several routes share gave them in a set's order, which Python's string
  hashing changes from run to run. `shapes.py` now writes the routes by id. On Sydney's inputs the new `shapes.json` holds
  the third bake's content exactly (642 routes, the rail lines unchanged), in id order.

The page reads the tile lists as sets and the bus routes by id, so neither order changes what it draws. One difference
remains between two bakes of the same inputs: the order of the parts within some far building tiles (`l/`), which are
assembled as the pool finishes them. `compare_city.py` already compares those as content.

`tools/bake/tests/test_fixed_order.py` runs `codec.py` on shuffled tile lists and `shapes.py` under eight hash seeds on a
made-up feed where six routes share a shape. All three tests fail on the code before; 195 Python tests pass.

### What R, M and L must know

- **M.** On the next Sydney bake, 102 riding links on motorways and ramps are gone, the Cahill ramps among them. Their ids
  do not appear again, and no other link's id changes. Riders the model sends along the Cahill shoulder or the Warringah or
  Gore Hill Freeways must find another way.
- **R, L.** Nothing new.

## 8 December 2026: car park ramps closed to walkers

The model's walking week had people on service ways in tunnels. Eastland's ramp (46634104, −37.81282, 145.22998) carried
7,795 a weekday, and Westfield Doncaster's (1338145996, −37.78541, 145.12501) 2,895. Melbourne had five such links
estimated at 3,000 a day or more, and Sydney three. Commit f82ac34 takes the walkers off them. Nothing is baked: the
rule goes into the next bake of both cities, with the motorway rule and the fixed order.

### What these ways are

A service way is walked on its edge when no tag says otherwise. A lane in the open with no footpath is walked down its edge,
so the riding link there is also a walking one. The same rule walked ramps underground, because the extract kept no `tunnel`
tag for the network. On streets of classes 2 to 5, an edge is walked only where a `sidewalk` tag says no or a `foot` tag
says yes. So service ways are the only ones walked on their edge with no tag saying so, and the rule below touches nothing
else.

The ways it closes are car park ramps and the roads under shopping centres, hospitals, apartment towers and Melbourne
Airport's car parks. The table counts them by what OpenStreetMap maps around each way's middle (the smallest area holding
it, or the nearest within 60 m). Lengths are of the way. Melbourne's 171 include one tagged `bicycle=no`, which carries no
link and so no walking; 170 lose their walkers.

| | Sydney | Melbourne |
|---|---|---|
| in or beside a car park (`amenity=parking`) | 21 ways, 0.96 km | 49, 2.35 km |
| at an airport (in Melbourne, the pick-up and drop-off roads and car parks) | 2, 0.03 km | 24, 2.34 km |
| under a shopping centre or shops | 13, 0.53 km | 65, 1.87 km |
| a hospital | 7, 0.39 km | 3, 0.12 km |
| a racecourse, stadium or sports ground | 2, 0.17 km | 7, 0.46 km |
| a university or school | 2, 0.01 km | 7, 0.20 km |
| another building (apartments, an office, a theatre) | 11, 0.57 km | 12, 0.62 km |
| nothing mapped within 60 m | 5, 0.13 km | 4, 0.11 km |
| **all** | **63, 2.80 km** | **171, 8.07 km** |

Among them are Sydney's Domain car park and the Opera House car park's tunnel, South Village, Westmead and Nepean
Hospitals, Castle Towers and Seven Hills' Park&Ride. In Melbourne they include Westfield Knox, Eastland, Watergardens,
Pacific Werribee, Westfield Doncaster and Southgate Avenue under the Langham. 51 of Sydney's ways and 142 of Melbourne's go
below ground (`layer` below nought). The rest are at ground level or above, under a building or a car park
deck. Melbourne Airport's pick-up and drop-off roads run through the ground floors of its multi-level car parks (`layer=1`,
`level=2` and 3).

**The other tags the question named.** Each candidate rule closes this much walking on carriageways (km of walking links,
from the kept states, out of 4,468 km walked on service ways' edges in Sydney and 5,756 km in Melbourne):

| rule | Sydney | Melbourne |
|---|---|---|
| a service way with `tunnel=yes` or `covered` (the rule built) | 63 ways, 4.29 km | 170 ways, 12.10 km |
| the same for any class | the same | the same |
| a service way below ground: a tunnel, or `layer` below nought alone | 146, 11.72 km | 273, 23.08 km |
| a service way under `covered=yes` | 242, 11.79 km | 210, 8.45 km |
| a service way `indoor=yes` or on a level below nought | 14, 1.29 km | 13, 1.30 km |
| a service way through a building (`tunnel=building_passage`), kept by every rule | 64, 3.60 km | 38, 1.40 km |

- *Car park aisles* (`service=parking_aisle`) are not in the network at all, under a roof or not. Nor are driveways,
  drive-throughs and emergency access ways.
- *`layer` below nought with no tunnel tag* adds 89 walked ways (7.74 km of walking) in Sydney and 105 (11.27 km) in
  Melbourne. Many lie under shopping centres, hospitals and car parks, and are likely ramps mapped without a tunnel tag.
  But the longest also include lanes behind shops in the open: Clarenden Place, Burwood, and Sheffields Lane, Heidelberg
  (both `service=alley`), and Rialto Lane, Manly. Swansea Road at Lilydale is `layer=-3`. Others have nothing mapped
  within 60 m. Only 10 of Sydney's such ways and 12 of Melbourne's pass under a bridge. The tag alone cannot tell the
  ramps from the lanes, so the rule leaves them.
- *`covered=yes` with no tunnel tag* is most of `covered=yes` (614 of 631 service ways in Sydney, 807 of 826 in Melbourne).
  It is at ground level under a roof. Among the longest are the avenues at Flemington Markets (Second and Fourth
  Avenues), the drive at Eastern Suburbs Memorial Park's crematorium, and Hannah Street's lane in Southbank. People walk
  there. The ramps under `covered=yes` also carry `tunnel` and are closed by the rule.
- *`indoor` and a level below nought* mostly name car park decks with no tunnel tag (66 of 81 service ways in Sydney, 36 of
  38 in Melbourne), Melbourne Airport's among them. People walk a deck to their cars; the aisles are not in the network, and
  these few are a deck's through roads.

### The rule (`buried`, in `facts()`)

A carriageway is not walked on its edge where its `tunnel` tag is `yes` or `covered` (`BURIED`), unless:
- its `foot` tag says people may (`yes`, `designated`, `permissive` and the like), or
- it has any `sidewalk` tag (`sidewalk`, `sidewalk:left`, `:right` or `:both`).

A laneway through a building (`tunnel=building_passage`) stays walked, as does a tunnel tag of any other value. Sydney
has three ways tagged `tunnel=building=passage`, a misspelling; they are driveways, which the network leaves out in any
case. `tunnel` is now among the extract's `PATH_TAGS`, so `bake.sh` extracts `layers.pkl` again on the next bake.

Tests (`TunnelWalk` in `tools/bake/tests/test_paths.py`, five):
- A service way tagged `tunnel=yes` and one tagged `tunnel=covered` carry riders and no walkers. This one fails on the code
  before the rule.
- A service way tagged `tunnel=building_passage` keeps its walkers.
- A tunnel tagged `foot=yes`, and one with a `sidewalk` tag, keep their walkers.
- A lane in the open keeps its walkers.
- A tunnel tag of a value the rule does not know (`building=passage`) keeps its walkers. This one fails on a rule that
  closes every tunnel tag but `building_passage`.

200 Python tests pass.

### What it removes

The network step on the kept states, with the `tunnel` tag put back on each road from the extracts (the states were kept
before the extract kept it):

| | Sydney | Melbourne |
|---|---|---|
| walking links on service ways in tunnels (before → after) | 248 → 135 | 441 → 78 |
| their walking km | 7.79 → 3.66 | 13.57 → 1.55 |
| walking km in the whole network | −3.87 (51,580.2 → 51,576.4) | −11.03 (64,585.9 → 64,574.9) |
| riding links and km on service ways in tunnels | 252 → 238, 8.05 km both | 444 → 381, 13.77 km both |
| riding km elsewhere, bit 7 aside | unchanged | +0.001 |
| links with bit 7 (riders walking across) | +38 (+0.19 km) | +184 (+1.09 km) |
| `p` tiles changed | 81 of 4,364 | 102 of 3,769 |

What stays walked in tunnels is the building passages and the ways tagged for walkers. A ramp's riding links are fewer
because walking nodes no longer cut them; their length is the same. Paths that ended on a ramp's edge are now joined to
the next walking line (60 more loose ends joined in Sydney, 181 in Melbourne). That is why the whole network loses less
walking than the tunnels do. Bit 7 grows where a rider now walks across a ramp's end. Melbourne's run without the rule is
the third bake's `p` tiles byte for byte, as Sydney's was for the motorway rule.

In the changed tiles most link ids stay. 47 ids go and 99 are new in Sydney, and 113 go and 268 are new in Melbourne;
119 and 219 keep their id with other ends. No tile outside those changes.

### Nothing is stranded

The check (the walking graph of each run's tiles, its pieces and their lengths) looks at stops, stations and counted
sites:
- every node a link marks as a station, stop or wharf, and every node `stations.json` lists (25,108 such nodes in Sydney,
  22,675 in Melbourne);
- each counted walking site in `shared/movement/<city>/counts.json`, at its nearest walking node within 40 m (133 sites in
  Sydney, 227 in Melbourne).

None leaves the main walking network. Of those outside it (81 in Sydney, 122 in Melbourne: islands and the like), one
place's piece shrank: Cockatoo Island's wharf, whose island network goes from 8.28 to 8.25 km. That is a 13 m service way
in a tunnel beside the old gaol (1227046114) and 9 m of path beyond it, not the Dog Leg Tunnel visitors walk through. The
main network loses 4.1 km
in Sydney (50,412.1 → 50,408.0) and 19.2 km in Melbourne (63,403.5 → 63,384.3). That is the ramps themselves and the
pieces cut off below.

Pieces of the main network cut off (walking that hung on it only through a ramp's edge):

| | Sydney | Melbourne |
|---|---|---|
| pieces, km | 5, 1.21 km | 12, 9.72 km |
| nodes no longer walked at all (on the ramps alone) | 65 | 164 |

The largest:
- **Melbourne, 4.12 km**: the grounds of Ravenhall Correctional Centre (−37.786, 144.745), joined to the rest only by a
  26 m service way in a tunnel (997702288). It is a prison, not a public place.
- **Melbourne, 2.26 km**: Note Printing Australia's site at Craigieburn (−37.612, 144.944), the banknote printer, joined
  only by two 29 m ways under `tunnel=covered` (1148793926, 1148793928).
- **Melbourne, 1.68 km**: the footpaths the bake lays beside Melbourne Airport's terminal roads (Departure Drive, Melbourne
  Drive, Naarm Way and Arrival Drive, partly on bridges; 45 links). They met the rest of the network only through the
  edges of the pick-up and drop-off lanes under the car parks. The terminals' doors and the car parks' lifts are not in the
  network, so nothing else joins them. No stop at the airport is among them: every marked stop there stays in the main
  network.
- **Sydney, 0.97 km**: the yard of Blacktown City Council's Works Depot at Rooty Hill (−33.769, 150.846), reached only
  through three short `tunnel=yes` ways; some of its roads are `access=private`.
- **Melbourne, 0.82 km**: inside Eastland's multi-storey car park.
- The rest are 0.25 km or less: Box Hill Hospital (0.25), Melbourne Airport's short-term car park (0.13), Castle Towers
  (0.10), Westfield Knox (three, 0.27 in all), Guests Lane (0.09), an apartment block in Hornsby (0.07), the depot again
  (0.06), Epworth Hawthorn and Docklands (0.05 each), and Cockatoo Island (9 m).

None holds a marked stop or station node.

### Laneways whose tags may hide a walk

The tags cannot tell a ramp from a laneway under a building mapped as a tunnel. The rule closes a few ways that people may
walk:
- Sydney: The Breezeway under the Roslyn Packer Theatre at Walsh Bay (151996604, 43 m).
- Melbourne: McIlwraith Place (23554614, 71 m, at ground level). Four more go below ground and are likely car park
  entries: Lees Place under the Paramount Centre, Church Lane, Guests Lane between the Owen Dixon Chambers, and
  Corporation Lane #551. Also Holland Avenue under Deakin University's Central Precinct (two ways, 39 m).

Closing them strands nothing but one short piece: the open middle of Guests Lane, between its two stretches under
the Owen Dixon Chambers, 88 m of lane and paths (−37.8144, 144.9569). Walkers elsewhere go round by the streets. The
cure for any of them is in OpenStreetMap: `tunnel=building_passage`, `foot=yes` or a `sidewalk` tag. The rule then keeps
them walked with no change to the code.

### Riding stays open on the same ways

The same ways keep their riders: 4.29 km of riding links in Sydney and 12.10 km in Melbourne. Every way the rule closes to
walkers is ridden except one in Melbourne, which is tagged `bicycle=no`. They should stay open:
- The rule rests on the walking there being *inferred*. People walk a lane's edge in the open where it has no footpath.
  Underground they take the lifts and stairs, which the map draws apart from the ramp. A rider rides on the carriageway,
  in a tunnel as in the open, so the tunnel tag is no reason to doubt the riding link.
- A bicycle is a vehicle under the road rules, which apply in car parks as on roads, and may go where a car may unless signs
  say otherwise. Where a ramp is signed against bicycles, mappers tag `bicycle=no` or `access`, and the bake already follows
  those tags, as it does for the one way above.

Who may ride a motorway's tunnel is a separate matter, settled by its own tags and by `motor_only`.

### What R, M and L must know

- **M.** On the next bake of both cities, walking leaves the service ways in tunnels: 113 walking links fewer there in
  Sydney and 363 in Melbourne (4.1 and 12.0 km). They keep their riding bit. 81 Sydney tiles and 102 Melbourne tiles
  change, and some link ids in them (above): match the counters again there. Walkers the model sent along Eastland's and
  Doncaster's ramps must find another way: the mapped footways into the centres, or none. The cut-off pieces above (a
  prison, a banknote printer, a depot yard, the airport's forecourt footpaths) receive no walkers.
- **R.** A riding link in a car park tunnel no longer carries the walking bit. Draw no walkers there.
- **L.** Nothing new.

### The reviewer's tunnel links, one by one

The model's reviewer listed the estimated carriageway links in tunnels carrying 300 or more a weekday: 45 in Melbourne
(1.65 km) and 28 in Sydney (0.70 km), shown 100 m apart as 20 and 12 places. Each place was looked up in the tiles of the
network step without the rule and with it, and in the OpenStreetMap way under it. The rule closes 16 of Melbourne's 20 and
6 of Sydney's 12. Of the places carrying 3,000 or more, it closes Eastland's ramp and Watergardens and leaves the walkway
by Tanner Street; it leaves both of Sydney's open. The ten places it leaves open are all tagged `tunnel=building_passage`.

**Melbourne**

| a weekday | where | way | closed? |
|---|---|---|---|
| 7,795 | Eastland's ramp, Ringwood | 46634104, `tunnel=yes`, `layer=-1` | closed |
| 4,521 | Watergardens Town Centre | 47532038, `tunnel=yes`, `layer=-1` | closed |
| 3,897 | by Tanner Street, Richmond | 1362381022, `building_passage`, `foot=yes` | open: a walkway |
| 2,895 | Westfield Doncaster, two links | 1338164936 `tunnel=yes`; 1338145996 `tunnel=covered` | closed, both |
| 1,247 | Melbourne Airport, by the Terminal 1, 2, 3 drop-off | 1070942185, `tunnel=yes`, `layer=-1` | closed |
| 1,075 | an alley by Johnston Street | 241204141, `tunnel=yes`, `service=alley` | closed |
| 926 | Stiebel Place, Frankston | 689027346, `building_passage` | open: an arcade's lane |
| 839 | Melbourne Airport, the long-term car park | 712286714, `tunnel=yes`, `covered=yes` | closed |
| 723 | the Nepean Highway's frontage road under Westfield Southland | 405464227, `building_passage`, `sidewalk=no` | open: see below |
| 593 | an alley by Saxon Street | 27617299, `tunnel=yes`, `service=alley` | closed |
| 537, 511 | Eastland, by Ringwood Street | 387045940, 973001985, `tunnel=yes` | closed |
| 463 | Springvale Homemaker Centre's loading dock entry | 134544251, `tunnel=yes` | closed |
| 440 | a ramp at −37.82309, 144.98289 | 320312268, `tunnel=yes`, `layer=-1` | closed |
| 440, 344 | Pacific Werribee | 967464261, 200505956, `tunnel=yes` | closed |
| 344 | by Cecil Street | 1282803470, `building_passage` | open: see below |
| 327 | a petrol station by the Stud Road Trail | 1166017426, `tunnel=yes` | closed |
| 327 | Westfield Doncaster | 39017292, `tunnel=yes` | closed |

**Sydney**

| a weekday | where | way | closed? |
|---|---|---|---|
| 5,792 | Harkeith Street, Mona Vale | 674387756, `building_passage` | open: a footway beside it |
| 5,792 | by Churchill Avenue, Strathfield | 1100968098, `building_passage` | open: a car park's drive (see below) |
| 1,598 | Terminus Road, Seven Hills' Park&Ride | 246336198, `building_passage` | open: a footway beside it |
| 1,187 | Westfield Bondi Junction | 1531161054, `building_passage` | open: see below |
| 1,187 | Westmead Hospital | 1029949844, `tunnel=yes`, `layer=-1` | closed |
| 974 | Wanderers Way, Hornsby | 444750674, `tunnel=yes` | closed |
| 839 | Macarthur Square | 56413212, `tunnel=yes`, `layer=-1` | closed |
| 593 | Flemington Markets | 1308759364, `building_passage`, `layer=-1` | open: a market |
| 537 | St Patrick's Seminary, Manly | 44074806, `tunnel=yes`, `layer=-1` | closed |
| 379 | South Village | 1084032891, `tunnel=yes`, `indoor=yes` | closed |
| 361 | Nepean Hospital | 240351486, `tunnel=yes`, `covered=yes` | closed |
| 311 | by the Pacific Highway, Ku-ring-gai | 559755124, `building_passage` | open: a sidewalk beside it |

**Why people walk where the rule leaves them**, from what the map has there:
- *A walkway.* By Tanner Street, Richmond (8 m), the way passes through the AKM Building tagged `foot=yes`, `bicycle=yes`,
  `motor_vehicle=private`, 10 km/h. The ways at both ends are `foot=yes` too. It is open to walkers by its tags, and 3,842
  of its 3,897 are on their way to or from a train.
- *A footpath beside the passage.* Harkeith Street runs 47 m through Pittwater Place, with a mapped footway (674387753)
  beside 81% of it. Terminus Road runs 82 m through Seven Hills' Park&Ride, with a footway (997068150) beside it. The
  Ku-ring-gai way runs 10 m under an apartment block; the nearest mapped footway lies 11 to 18 m from it (corrected 9
  December: this said a sidewalk ran beside it). People walk through these passages on the footways. The network walks
  both the footway and the carriageway's edge: the bake drops a footpath it infers along a street where a mapped one runs
  beside it, but never drops walking on a service way's edge for that reason. So the model's walkers may take the edge
  instead of the footway, and these links carry them. A rule to drop the edge there is possible; it is not built.
- *A car park's drive.* The way by Churchill Avenue (with 1163744848, 38 m in all) runs under an apartment block into
  Strathfield Plaza's car park, and no footway runs beside it (corrected 9 December: this said it ran under Plaza Tower
  with a sidewalk beside all of it; the sidewalk, 1281876854, crosses its mouth, 8 to 27 m from it). See "The car park
  rule's cut-off pieces and two covered roads", below.
- *An arcade's lane and a market.* Stiebel Place runs 20 m through a shop building, and The Heart Arcade (a corridor)
  opens onto it. The way at Flemington runs 77 m through the Sydney Growers Market's building. The map does not say who
  walks it; in a wholesale market the buyers walk among the stands, so it is likely walked.
- *Doubtful.* Nothing on the map says people walk the other three:
  - Westfield Bondi Junction's way runs 68 m through the centre's building with no footway beside it.
  - The way by Cecil Street is a 7 m drive through Fry's Storage.
  - The Nepean Highway's frontage road runs 64 m under Westfield Southland. Its edge is walked because it is tagged
    `sidewalk=no`, which the bake reads as walking on the edge, and any `sidewalk` tag keeps a tunnel walked.

  They carry 1,187, 344 and 723. Only their tags keep them open, as the rule was asked to do.

### Aird Street, Parramatta (−33.81802, 151.00354, 36,178 a weekday)

**What OpenStreetMap has.**
- *Aird Street* (562378584) is `highway=service`, `surface=asphalt`, 42 m long. It has no `sidewalk` tag, no `foot` tag
  and nothing that makes it a shared zone (it is not `living_street` and has no speed limit).
- It leaves Church Street westward and ends on the outline of Westfield Parramatta's building. No entrance is mapped
  there. The centre's nearest mapped entrances are 73 to 90 m to the north, and the station's exits (Argyle Street, Darcy
  Street) are 140 to 190 m north-east.
- An alley (562378585, `service=alley`, 54 m) leaves it 16 m short of its end and runs south beside Westfield's wall,
  ending at nothing.
- No footpath is mapped along Aird Street. Church Street's western sidewalk (914294138, `footway=sidewalk`) crosses its
  mouth at the kerb.

**What the network makes of it.** Service ways with no tags saying otherwise, Aird Street and the alley are walked on both
edges. They make a dead-end spur off Church Street's sidewalk: 18 m to the alley, then 16 m west to the wall or 54 m south
down the alley. Nothing goes through it. Church Street's carriageway is not walked; its footpaths are.

**Why 36,178 walk there.** The spur leads nowhere, so every one of them starts or ends on it. The model joins each 100 m
cell's trip ends to its six nearest walking nodes within 150 m (`assign.attach`):
- The cell that holds Aird Street has its middle just north of the street (−33.81786, 151.00341), and three of its six
  nodes are on the spur. It holds 57 shops, 73 jobs and 98 residents.
- The cell to its west, inside Westfield's outline (10,106 jobs, 57 shops), has one of its six there, the spur's western
  end.

Indoor corridors are not in the network, and walks between a centre's own shops stay indoors (`malls`). So people walking
from the station and the buses to these cells are walked down Aird Street to the nodes their ends are joined at.

**Does the network put walkers where they walk? No.** People going to Westfield and the shops on Church Street walk
Church Street's footpaths to the centre's doors. Aird Street is a lane ending at a wall. The walking edges there are right
for a lane with no footpath, but the network joins no door to any walking line, so the model's nearest nodes to a cell's
middle can fall on a lane behind the shops. Two remedies, not built, for the orchestrating session to choose between:
- *in the model*: join a cell's ends at the doors mapped on the buildings it holds (Westfield Parramatta's outlines carry
  six entrance nodes), not at the nodes nearest the cell's middle;
- *in the network*: join each mapped entrance (`entrance=*` on a building's outline) to the nearest walking line by a
  short link, so that doors are nodes the model can find.

Either changes where many ends attach beyond Aird Street, so it wants its own round and review.

## 8 December 2026: a plaza's room for the paths across it

The drawing's sheets show the Opera House forecourt's walkers in a column along a footway's line: the link is 1.75 m
wide in the tile, and the forecourt around it is an open square. Asked: what width a footway or path in a plaza has now,
and how many such links each city has; a rule that gives such a link the plaza's room, capped and shared between links
side by side, with the width byte's meaning kept, tests red first; the widths before and after at six places; and what R
and M must know. Nothing baked, pushed or merged.

### What width such a link has now

A mapped footway, path, cycleway or track takes its `width` tag (or `est_width`) where it has one between 0.3 and 60 m,
and else a default by its highway (`PATH_W`): 1.8 m for a footway or path, 2.4 m for a cycleway or track. The tile keeps
quarter metres, so these are 1.75 m and 2.5 m. Only a pedestrian street mapped with its area takes the area's width
(`widen_malls`, "A mall's and a square's width" above); a footway in the same square does not.

Links of the kinds people walk (`path`, `footpath`, `shared`, `track`), mapped, on the ground, whose middle lies in a
plaza (`place=square`, or a `highway=pedestrian` or `highway=footway` area), from the network step with the car park
rule:

| | Sydney | Melbourne |
|---|---|---|
| links | 3,461 | 2,554 |
| km | 56.91 | 46.01 |
| `path` / `footpath` / `shared` / `track` | 2,129 / 899 / 432 / 1 | 1,559 / 529 / 464 / 2 |
| 1.75 m wide (a footway's or path's 1.8 m) | 3,171 | 2,148 |
| 2.5 m wide (a shared path's 2.4 m, or tagged so) | 262 | 331 |
| another width, from a tag | 28 | 75 |

### The rule (`plaza_room`, `room_at`)

A footway or path across a plaza has the plaza's room, not the width it is mapped with. The rule applies to a link of a
kind people walk (`path`, `footpath`, `shared` or `track`; not steps, crossings or malls) that is on the ground (not on
a bridge or in a tunnel). A plaza is what the bake already calls one: `place=square`, or a `highway=pedestrian` or
`highway=footway` area.

- **The clear width.** Every 2 m along the way where it lies in a plaza, a cross-section square to it runs to the
  plaza's edges, at most 150 m each way. The plaza is first cut by the buildings standing in it, so the room is clear
  ground.
- **Shared, not counted twice.** Where another mapped line or a carriageway crosses the cross-section, the way's share
  ends halfway to it, as a pedestrian street's does. Two footways 10 m apart down one square each get 10 m.
- **Centred on the line.** The width is twice the nearer side of the share, the width of a band on the way's own line,
  as for a pedestrian street that keeps its place. A footway along a square's edge gets little room, since it lies at
  the edge.
- **At the link's middle.** Each link of the way takes the cross-section nearest its middle, if one lies within 3 m
  (`PLAZA_NEAR`). A way that runs on out of the square keeps its own width there.
- **Capped at 20 m** (`PLAZA_MAX`). Twenty metres is a wide band: the drawing spreads walkers over 0.7 of it, 14 m,
  which reads as people crossing an open square, not a column. Without a cap, a path alone in a large square would claim
  all of it, up to the byte's 63.75 m, though people crossing a square keep near their line of travel. Most paths in
  plazas have other lines near them, so the cap touches few: 230 links in Sydney and 167 in Melbourne.
- **Never less than its own width.** A footway tagged 3 m wide along a square's edge keeps 3 m.
- **The width byte keeps its meaning:** metres, as the contract says, carried in quarter metres (0 unknown, 255 for
  63.75 m or more). As for a mall, the width is now the room people walk in.

**Buildings.** A plaza's outline is not all open ground.
- Federation Square's `place=square` outline (4.0 ha) is 36% buildings: the Ian Potter Centre, Deakin Edge, the
  Transport Hotel, Zinc, the Birrarung Building and Crossbar among them. Measured across the outline alone, a path
  beside them would have taken room inside them.
- Circular Quay's pedestrian area holds 12 small buildings, 8% of it.
- The bake's footprints standing in a plaza are 1,800 in Sydney and 1,156 in Melbourne. They take 3.5 ha and 3.4 ha of
  plaza ground from the room.
- A building that covers more than half of a plaza stands under it or over it (`PLAZA_ROOF`), and the plaza keeps its
  room. That is 65 plaza parts in Sydney (3.4 ha) and 17 in Melbourne (3.9 ha). Among them are the Opera House's Lower
  and Upper Podium, both wholly inside the Opera House's footprint, and pedestrian areas wholly inside the footprints of
  the Royal Randwick and Stockland Tooronga shopping centres. Cut by their buildings, the Lower Podium's paths would
  have had no room at all.

**Code.**
- `paths.state` gains `PLAZA_BLD` (`plaza_buildings`): the bake's footprints (`B.bg`) that stand in a plaza.
- `facts` calls `plaza_room` after `widen_malls`. The way keeps its cross-sections as `_room`, the line carries them,
  and `finish` gives each link its width (`room_at`), taking `_room` out of the link.
- `chord` and `halfway` are taken out of `widen_malls`, which now calls them. No mall link's width changed in either
  city.

**Tests.** `PlazaRoom`, nine tests, on the made-up neighbourhood with seven squares north of A Street:
- a footway down a square 16 m wide gets 16 m, and keeps 1.8 m where it runs on beyond the square;
- two footways 10 m apart down a square 20 m wide get 10 m each;
- one down a square 60 m wide gets 20 m;
- one tagged 3 m wide, half a metre in from a square's edge, keeps 3 m;
- one on a bridge over a square keeps 1.8 m;
- one 4 m from the wall of a building that takes the west 6 m of a 16 m square gets 8 m;
- one down a 14 m square on a building's roof gets 14 m;
- a link's 20 m goes through the tile as 20.0, and `_room` does not reach the tile.

On the code before, six fail and the three that keep a width pass. The building test fails on a rule that ignores
buildings, and the roof test on one without the roof guard. All 209 Python tests pass.

### What it changes

The network step on the kept states (the motorway rule, the fixed order and the car park rule), without the rule and
with it. The kept states have no `PLAZA_BLD`, so the runs with the rule used copies of them with it added. It was
computed as `plaza_buildings` computes it, from Overture's footprints placed as bake.py places them.

| | Sydney | Melbourne |
|---|---|---|
| tiles byte for byte the same | 4,186 of 4,364 | 3,620 of 3,769 |
| links wider | 2,963 | 2,286 |
| their length, km | 49.98 | 41.69 |
| `path` / `footpath` / `shared` / `track` | 1,779 / 807 / 376 / 1 | 1,415 / 458 / 412 / 1 |
| their new width: median (quartiles) | 5.8 m (3.8 to 9.5) | 5.8 m (3.8 to 9.8) |
| 6 m or more (R draws these as it draws a mall) | 1,474 | 1,124 |
| at 20 m | 230 | 167 |
| narrower | 0 | 0 |

In the tiles that changed, only widths differ. Every link's id, ends, line, kind, access, marks and weeks are as they
were, in both cities. No `mall` link's width moved, so taking `chord` and `halfway` out of `widen_malls` changed
nothing.

### At the six places

Each place's footways and paths, counted as above, whose middle lies in the plaza that holds the place. Widths are in
metres; the mean is weighted by length.

| place (plaza) | links | m | widths before | after: least, median, most | mean before → after |
|---|---|---|---|---|---|
| Opera House forecourt (the `Forecourt`, 0.55 ha) | 13 | 178 | all 1.75 | 4.25, 14.25, 20 | 1.75 → 13.0 |
| Opera House, the `Lower Podium` (0.18 ha) | 2 | 48 | 1.75 | 7.5 and 11.0 | 1.75 → 9.1 |
| Circular Quay's forecourt (its pedestrian area, 3.8 ha) | 128 | 1,963 | 124 at 1.75, 4 at 2.5 | 1.75, 5.5, 20 | 1.8 → 7.3 |
| Martin Place (its pedestrian area, all parts, 1.3 ha) | 70 | 864 | all 1.75 | 1.75, 5.88, 20 | 1.75 → 6.8 |
| Federation Square (`place=square`, 4.0 ha) | 154 | 2,233 | 142 at 1.75, 12 at 2.5 | 1.75, 6.4, 20 | 1.8 → 8.9 |
| Southbank Promenade (its pedestrian area, 0.93 ha) | 66 | 1,248 | 48 at 1.75, 12 at 2.5, 6 at 7.5 | 1.75, 5.9, 20 | 2.6 → 6.3 |
| Queensbridge Square (0.41 ha) | 8 | 294 | 4 at 1.75, 2 at 2.5, 2 at 7.5 | 3.0, 8.0, 20 | 3.5 → 9.7 |

- **The forecourt.** Its five longest links (18 to 25 m) go from 1.75 m to between 6.75 and 18.5 m; two shorter ones
  reach 20 m.
- **The Lower Podium** keeps its room because the Opera House's footprint covers all of it (the roof guard). The Upper
  Podium holds no footway or path.
- **The Lower Concourse** (way 207825410) gains nothing. It is a footway mapped through a `landuse=retail` strip, and no
  pedestrian area or square holds it: the Western Broadwalk, an unnamed pedestrian area and Circular Quay's area lie
  within 15 m of it, but none contains it. Its 12 links keep 1.75 m. Room for it needs its area on the map
  (`highway=pedestrian`, `area=yes`) or a `width` tag on the way.
- **Links that keep their own width inside a square** have a share of its clear width there no wider than they are, or
  no cross-section within 3 m of their middle: 22 at Circular Quay, 23 at Federation Square, 11 at Martin Place.

### What R and M must know

- **M reads no width.** `modellib/network.py` defines `width()` (the d byte's quarter metres), and nothing in the model
  calls it. Matching a counted street, the counts look for lines within their own 25 m (walking) or 15 m (riding), not a
  link's width. Every link's id, ends, line, kind and access are as they were (the check above), so M's paths, attach
  points and counter matches do not move. M need not rerun for this.
- **R draws by it** (`web/src/engine/people-plan.ts`, `band`):
  - Walkers on a link 6 m wide or more keep 0.12 of its width left of its line and spread over 0.7 of it; below 6 m,
    0.25 and 0.4. On the forecourt, walkers who spread over 0.7 m will now spread over 1.7 to 14 m.
  - On a way out of a station or a wharf, the places across the band are its spread over 1.6 m, plus one: up to nine
    abreast at 20 m.
  - Riders on a `shared` link keep 0.25 of its width left of its line: 5 m off it at 20 m. Southbank's longest shared
    link, now 12.25 m, will draw its riders about 3 m from its line. R may want to cap that offset.
  - The flow layer's ribbons are at most 6 m wide (`people.ts`), so they change only below 6 m.
  - The link's panel says "N m wide" (`describeLink`). A footway across the forecourt will read "20.0 m wide", the room
    and not the paving, as a mall's link already does. A tile cannot say which a width is. A flag for it would change
    the contract, so it is the orchestrator's call.
- **The kind.** The contract's table calls a `mall` "a pedestrian street or a line across a square", but the bake gives
  `mall` only to `highway=pedestrian`, and a footway across a square stays `path`, `footpath` or `shared`. R draws the
  walkers of a link 6 m wide or more as it draws a mall's, whatever its kind. Below 6 m a footway across a square keeps
  the narrower band. The rule leaves kinds as they were; whether a line across a square should be a `mall` is the
  orchestrator's call.
- **The fourth bake.** Its `state` takes `PLAZA_BLD` from the bake's own footprints; nothing else is needed. The kept
  states have no `PLAZA_BLD`, so the runs here used copies of them with it added the same way (Overture's footprints
  placed as bake.py places them).

## 8 December 2026: the fourth bakes

Baked on the orchestrating session's word, Melbourne and then Sydney, from this branch at a800476: the plan branch, with the
motorway rule, the fixed order, the car park rule and the plaza's room. Asked: each bake to differ from the city that is live
only as meant, every tile but `p` byte for byte against the pinned city, and the `p` tiles against the third bake's only as
the hand-overs counted; the third bakes kept, the fourth written beside them; each city's `v`, where it is, how long it took
and its peak memory. Nothing is packed, pinned, pushed or deployed.

### How they were baked

The machine was shared: the model's reviewer was rerunning weeks and the drawing was rendering. Each city was baked alone,
under `nice -n 15`, in the background. The script was `tools/bake.sh` copied to the scratchpad, with three changes:
- it writes to `web/public/<city>/city4` (through `city4.new`), so the third bake in `city/` is kept;
- where the bounds have changed it stops, rather than drop the caches;
- it fetches no transit shapes and reads no key: it uses the cached `transit-shapes.json` and `gtfs.zip`, and stops if
  they would have to be fetched.

The map's layers were extracted again in both cities, since `osm_extract.py` (which now keeps `tunnel`) is newer than the
cached layers. Memory was sampled every 5 s as the resident memory of the bake's processes summed. That counts pages the
forked workers share more than once, so it is an upper bound; the largest single process is `/usr/bin/time`'s maximum
resident set size.

| | Melbourne | Sydney |
|---|---|---|
| `v` | `49911fc6f6` | `234698183a` |
| where | `web/public/melbourne/city4` | `web/public/sydney/city4` |
| baked | 8 December, 22:49:22 to 23:33:34 | 8 December 23:34:47 to 9 December 00:00:18 |
| took | 44 min 12 s | 25 min 31 s |
| peak memory, all its processes summed | 39.9 GB, 21 processes, at 23:11:33 | 29.2 GB, 21 processes, at 23:47:38 |
| peak memory, the largest process | 23.8 GB | 15.7 GB |
| size on disk | 607 MB | 630 MB |
| the third bake, kept beside it | `web/public/melbourne/city`, `9a69060edf` | `web/public/sydney/city`, `c2e598723d` |

The shapely warnings in the logs (`oriented_envelope`) are the third bakes', as many in Melbourne's log as before.

### Against the pinned cities

`compare_city.py` against the release tars (Melbourne `b83ba1c6b2`, Sydney `ba401db6e8`, as `deploy/cities` pins them):

| | Melbourne | Sydney |
|---|---|---|
| g, f, b, m, t tiles; `height.bin`, `shore.bin`, `places.json`, `trees.json`, and their `.gz` | the same bytes | the same bytes |
| l tiles | 124 the same bytes, 124 the same content in another order | 127 and 144 |
| `shapes.json` and its `.gz` | the same content; `bus` (510 routes) in id order | the same content; `bus` (642) in id order |
| p tiles, `stations.json` and its `.gz` | only in the new | only in the new |
| `meta.json` | `built`, `stations`, `v`, and `tiles.p` | `stations`, `v`, and `tiles.p` |

- **The l tiles** are assembled as the pool finishes them, so their parts come in another order from bake to bake
  ("The tile lists and the bus routes in one order", above); the compare finds the same triangles.
- **`shapes.json`.** The fixed order writes the bus routes by id. The pins hold them in the order of a Python set. `rail`
  (47 and 29 routes) is in the pins' order, as before.
- **Sydney's ground.** Sydney's third bake was made at 06:20 on 8 December, before the measured junction at Springwood was
  merged into the plan branch (6006c80), so it does not hold it. The fourth does: every g tile is the pin's, the junction's
  `-59_18` among them. The network reads nothing the junction's fit changes (`traced.apply` leaves `J.crossings`, the one
  thing `paths` takes from the junction step), and no `p` tile differs from the runs below on that account.
- The tree tiles the compare lists "at the cap" (191 and 2,769) are a note, not a difference: every `t` tile is the same
  bytes.

### Against the third bakes' `p` tiles

The scratch runs of the network step on the kept states, each rule added in turn, give what each rule changed: the third
bake, then the motorway rule (Sydney only), then the car park rule, then the plaza rule. Sydney's run without the motorway
rule is its third bake's `p` tiles, byte for byte. Each fourth bake's `p` tiles are the last run's, byte for byte, in every
tile (3,769 and 4,364), so the fourth bake differs from the third exactly by these steps. Every tile that changed is in a
rule's set, and every tile in a rule's set changed.

| | Sydney | Melbourne |
|---|---|---|
| **the motorway rule**: tiles changed | 19 | 0 |
| links gone | 102 riding links (93 `street`, 9 `lane`), 10.07 km | — |
| same id, other ends | 1 | — |
| **the car park rule**: tiles changed | 81 | 102 |
| ids gone / new / the same id with other ends | 47 / 99 / 119 | 113 / 268 / 219 |
| km gone / new | 1.25 / 1.83 | 1.63 / 2.40 |
| the same id and ends, walking closed (its walking week now nought) | 90 | 261 |
| the same id and ends, riding and bit 7 put on or taken off | 15 | 29 |
| **the plaza rule**: tiles changed | 178 | 149 |
| links wider, nothing else changed | 2,963 | 2,286 |
| **all three**: tiles changed (of them, changed by more than one rule) | 254 (23) | 229 (22) |

What differs and why:
- **The motorway rule** closes to riders the ways the State calls motor only, and the ramps onto and off them ("Motorways
  closed to riders", above). The 102 riding links on the Pacific Motorway, the Gore Hill and Warringah Freeways, the
  Cahill ramps and the rest are gone. One link beside them keeps its id and line: street 1054785437 (−33.8574, 151.0736,
  tile −13_1), whose first node is now another node, 1/16 m higher, where the motorway link it met is gone.
- **The car park rule** closes to walkers the service ways in tunnels that no tag opens to them ("Car park ramps closed to
  walkers", above). Where walking nodes no longer cut a ramp, its riding links are fewer and longer, and paths that ended
  on a ramp's edge are joined to the next walking line by new links: hence the ids gone, the new ids and the ids with other
  ends. A link that is no longer walked keeps a walking week of nought, where it had the bake's representative week
  (volume 48 to 115).
- **The plaza rule** gives a footway or path across a plaza the plaza's room ("A plaza's room for the paths across it",
  above). Only widths change. All 2,963 of Sydney's widened links keep their id and ends. In the tiles the car park rule
  also changed, 12 of Melbourne's have other ends or new ids from that rule; the other 2,274 keep them.
- **The fixed order.** `meta.json` lists the tiles of every layer west to east and, within a column, south to north. Against
  the third bake, `meta.json` differs only in that order and in `v`; `tiles.p` was already in that order. `stations.json`
  is the third bake's, byte for byte, in both cities.

### What M and R must do

- **M** must match again, in the car park rule's tiles, Sydney's 47 ids gone, 99 new and 119 kept with other ends, and
  Melbourne's 113, 268 and 219, with Sydney's 102 motorway riding links gone (and street 1054785437 with a new first node).
  Every other link keeps its id, ends and line; 90 and 261 links keep them but are no longer walked. The plaza rule changed
  only widths, which M does not read.
- **R** should cap riders' offset on a wide shared link: `band` sets them 0.25 of its width left of its line. The plaza rule
  widened 376 shared links in Sydney and 412 in Melbourne. Riders would ride 2 m or more off the line on 149 and 171 of them
  (8 m wide or more), and 5 m off it on the 21 and 20 at 20 m. A cap at what a 6 m link gives (1.5 m) would keep them near it.

## 9 December 2026: the car park rule's cut-off pieces and two covered roads

The model ran on the fourth bakes (M's b24c1c4, `bake15-city4`) and listed four things for the network: Melbourne
Airport's terminal joins only a piece cut off from the rest; so do three more places; two covered carriageways are still
walked; and nothing else stops the model. Asked, read only: the tags of the ways concerned and why the rules did what they
did; whether each cut-off piece is cut off on the ground too; if the rule closed the only join to a piece people walk out
of, a general rule to mend it and what that rule would reopen; and a recommendation on each. Nothing is baked and no code
changed.

### The pieces the fourth bakes cut off

The walking network's pieces were found in the tiles, links joined where they share a node (a node's id hashes its place,
so the third and fourth bakes name a node alike where the ground is unchanged). A piece is newly cut off if it holds a
node of the third bake's main piece. The walking off the main piece grows by the same amount M found: Melbourne 772.43
to 780.56 km (+8.13), Sydney 1,159.68 to 1,159.90 km (+0.22). (M's totals are larger, its pieces being counted its own
way.) Fifteen pieces are newly cut off, 9.66 km in Melbourne and 1.20 km in Sydney. Each hung on the main piece by the
edges of a single buried way, which the car park rule closed:

| piece | km | links | the way that joined it | cells (M) |
|---|---|---|---|---|
| Ravenhall Correctional Centre | 4.12 | 124: 85 footpaths (mapped sidewalks inside), 30 street, 8 crossings, 1 path | 997702288: `service`, `tunnel=yes`, `layer=-1`, 26 m, inside the prison's north edge | 33, 264 residents |
| Note Printing Australia, Craigieburn | 2.26 | 20 street, the works' own roads | 1148793926 and 1148793928: `service`, `oneway`, `tunnel=covered`, `layer=-1`, 29 m each, the works' gate lanes | 4, 463 jobs |
| Melbourne Airport, the T1–3 forecourt | 1.68 | 46: 45 inferred footpaths, 1 crossing | the edges of the drop-off's service ways in a tunnel (993205014, 993205017, 993205019: `service`, `tunnel=yes`, `layer=1`), where they meet the footpaths the bake infers along 993205009 (`tertiary`, "Terminal 1, 2, 3 Drop off", `tunnel=yes`, `layer=1`, `level=3`), which stay walked (corrected 9 December) | 1, 639 jobs |
| Blacktown City Council Works Depot, Rooty Hill | 0.97 and 0.06 | 32 and 2 | 849984083, 849984087, 849984096: `service`, `tunnel=yes`, `layer=-1`, 13 to 19 m | 1, 58 jobs |
| Eastland, Ringwood: the multi-storey car park's decks | 0.82 | 18 street | 24577092 and 132077856: `service`, `tunnel=yes`, `layer=-1` (`maxheight=2.1`) | none |
| by Box Hill Hospital | 0.25 | 15 | 1307856296: `service`, `access=destination`, `tunnel=yes`, `layer=-1` | none |
| Melbourne Airport, the T1–3 pick-up | 0.13 | 8 | a service way's edge in a tunnel by 993205047 ("Terminal 1, 2, 3 Pick up", `level=2`) | none |
| Westfield Knox's car park, three pieces | 0.12, 0.08, 0.07 | 6 each | 126179513 to 126179517: `service`, `tunnel=yes`, `layer=-1`, `fee` | none |
| Castle Place, Castle Hill | 0.10 | 2 | 702577538: `service`, `tunnel=yes`, `covered=yes` | none |
| Guests Lane, by Owen Dixon Chambers | 0.09 | 6 | 13366394 and 1344493523: Guests Lane, `service`, `tunnel=yes`, `layer=-1` | none |
| Wanderers Way, Hornsby | 0.07 | 6 | 444750671 and 444750674: Wanderers Way, `service`, `tunnel=yes` | none |
| by Epworth Hawthorn | 0.05 | 2 | 1145013176: `service`, `tunnel=yes`, `layer=-1` | none |

The rule closes walking on a carriageway in a tunnel (`tunnel=yes` or `covered`) that has no `foot` or `sidewalk` tag.
Every way above is such a way, a service way walked on its edges until the rule. (Corrected 9 December: this said the
rule took the footpath the bake infers along the airport's `tertiary` drop-off, 993205009. It took none: see "A correction
first" below.)

### Cut off on the ground?

- **Ravenhall Correctional Centre: yes.** A prison inside its walls (walls and fences are mapped about it). Its paths are
  mapped inside, and the only way in on the map is the vehicle entry under its north edge. Its residents are its
  prisoners.
- **Note Printing Australia: yes, for anyone not let through its security.** A banknote printing works on a fenced
  industrial site. Its roads meet the public network only through the two covered gate lanes. Its staff walk in through a
  gatehouse the map does not show; its cells lie about 190 m from the main piece.
- **The works depot at Rooty Hill: yes, for the public.** Its yard roads are entered from Station Street by an untagged
  service road that passes through the two short tunnels; its other roads are `access=private`, with two gates mapped. Its
  staff walk in through the entrance; its cell lies 30 m from the main piece.
- **Melbourne Airport's forecourt: no, but the rule did not close its true join.** The piece is the footpaths the bake
  infers along the elevated forecourt roads (Departure Drive, Naarm Way, the drop-off), 116 to 124 m high. On the map it
  met the main piece only through the drop-off's own footpath and 5 m of a ramp's edge in a tunnel, not a way anyone walks
  from the kerb. On the ground people walk from the kerb into the terminal. The terminal's doors are mapped, and every
  one lies on the main piece or within 11 m of it, and 21 to 98 m from the forecourt's footpaths. The cell is 62 m from
  the forecourt and 73 m from the main piece.
- **The car parks' decks** (Eastland, Westfield Knox, the hospitals at Box Hill and Hawthorn, Castle Place, Wanderers Way)
  and **Guests Lane**: people walk from their cars into the building through doors the map does not join. The ramps are
  what the rule was made to close, and no cell joins only these pieces.

### A rule that keeps a piece joined, by its length

Suppose a buried way stayed walked wherever closing it would cut off a piece longer than some length. No length separates
the pieces people walk out of from those they do not. The largest are the ones no one may walk out of: the prison
(4.12 km) and the secure works (2.26 km), then the airport's forecourt (1.68 km), the depot (0.97 km) and Eastland's car
park decks (0.82 km).

| a length of | the pieces it rejoins | the links that joined them |
|---|---|---|
| 1.5 km | the prison, the works and the airport's forecourt | 10 |
| 0.5 km | and the depot and Eastland's decks | 16 |
| any | all fifteen | 37 (28 in Melbourne, 9 in Sydney) |

Any length that rejoins the airport rejoins the prison and the works. Any under 0.82 km also reopens Eastland's two deck
ramps, the kind of ramp the rule was made to close. Eastland's ramp 46634104, Westfield Doncaster's (1338164936,
1338145996) and Watergardens' (47532038) cut no piece off, so no length rule would reopen them. Each joining way would
reopen in full, not only the links beside the piece. Not recommended.

### The two covered roads still walked

- **By Churchill Avenue, Strathfield** (−33.87266, 151.09264). 1100968098 (21 m) and 1163744848 (17 m): `service`,
  `lanes=3`, `tunnel=building_passage`, no `foot`, no `sidewalk`. They run under an apartment block (3 levels) into
  Strathfield Plaza's car park, and the way beyond Churchill Avenue carries `destination:street:lanes` to the Hume Highway
  and Parramatta Road. It is a car park's drive.
  - What keeps it open is `tunnel=building_passage`, which the rule leaves walked by design (laneways through buildings).
  - Behind it the car park's levels are `covered=yes` service ways (not aisles), walked on their edges because `covered`
    is not a tunnel tag, and they reach Redmyre Road by a bridge. The model's walkers (6,086 a weekday, estimated) cut
    through a multi-storey car park between the two streets.
  - No footway runs beside the drive: Churchill Avenue's sidewalk (1281876854) crosses its mouth.
- **Terminus Road, Seven Hills station** (−33.7735, 150.9365). The Park&Ride's ground floor carries three one-way lanes
  tagged unlike each other: 437820060 and 606333462 (`tunnel=yes`, closed by the rule) and 246336197, 246336198 and
  1430526658 (`tunnel=building_passage`, walked). The walkers of the closed lane moved to its twins; the footway the
  model names (997068150, three links of 104, 12 and 1 m in the third bake) was cut at nodes that went with the closed
  lane and is one link of 116.5 m now, still walked. A mapped footway runs beside each lane along all of it: 997068150
  4.5 m from 246336198, and the shared footway 38063965 4.8 m from 246336197 and 6.8 m from the closed lane. It is a car
  park's drive with footways beside it.

### Recommendations

| | | why |
|---|---|---|
| Ravenhall | leave | a prison: no one walks out of it |
| Note Printing Australia | pass to M, or leave | its staff walk in through a gate the map does not show; its cells are about 190 m from the main piece, beyond M's 150 m reach |
| the depot at Rooty Hill | pass to M | its staff walk in from Station Street; its cell is 30 m from the main piece |
| Melbourne Airport | pass to M | the true join, the terminal's doors, is not on the map; the cell is 73 m from the main piece |
| the car parks' decks, Guests Lane | leave | the ramps the rule was made to close; no cell |
| Strathfield | leave for now | open by its tag, as the rule was asked; a rule for car parks' drives wants its own round |
| Seven Hills | mend by rule, later | the rule the reviewer's round named: no walking on a service way's edge where a mapped footway runs beside it on that side, as the bake already does for the footpaths it infers |

- **To M**, one rule for all three places: a cell whose nearest walking nodes all lie on a piece off the main one also
  takes the main piece's nearest nodes within its reach. It would give the airport's and the depot's cells their trips. It
  would reach Note Printing only with a longer reach for cells with jobs. It should not reach a prison's cells.
- **The rule for Seven Hills** would move its walkers onto the two footways. It would also take the edge off Harkeith
  Street, Mona Vale, whose footway (674387753) runs 9 m beside it along all of it. It touches every service way with a
  footway beside it, in the open as well as under cover, so its reach is not measured here; it wants a run of the network
  step and a review of its own.
- **Strathfield**: a general rule would treat as buried a service way that leads only into a car park's levels (a
  `building_passage` or `covered=yes` service way joined to a multi-storey car park). Its reach is not measured either.

### Two corrections

- "The reviewer's tunnel links, one by one" (c224931) said the way by Churchill Avenue runs under Plaza Tower with a
  sidewalk beside all of it, and that a sidewalk runs beside the Ku-ring-gai way. Measured now: the first runs under an
  apartment block, and its sidewalk crosses its mouth 8 to 27 m away; the nearest footway to the second lies 11 to 18 m
  from it. Both are mended where they stand.
- "The fourth bakes" (042960e) placed street 1054785437 at −33.8802, 151.0736. It lies at −33.8574, 151.0736, in tile
  −13_1: the tiles' third coordinate is minus north, and it was read as north. Mended where it stands.

The scripts are in the scratchpad (`cut/pieces.py`, `joins.py`, `trace.py`, `reach.py`, `nonservice.py`, `beside.py`),
read only, under `nice`.

## 9 December 2026: two rules for service ways, a path beside and a car park's drive (measured, not baked)

The orchestrator decided on a11a7a7 (Ravenhall, the decks and Guests Lane left; the airport's and the depot's cells to M;
no length rule) and asked for two rules, each in its own commit with tests and measured on both cities with the network
step in scratch, before any city bake. Both are built: rule 1 in 4a54ace, rule 2 in 2b41c4d. Nothing is baked into a city
folder, packed, pinned, pushed or merged.

### A correction first: the airport's footpaths were never closed

a11a7a7 said the car park rule took the footpath the bake infers along the airport's tertiary drop-off (993205009), the
one street footpath it took in either city, and that `buried`'s docstring wanted a word. That was wrong. `buried` only
takes the walking off a carriageway's *edge*, and a street of any class but service is walked on its edge only where a
sidewalk or foot tag says so, either of which keeps it walked. The fourth bake walks both footpaths along 993205009: the
third bake's links of 100.8 and 16.8 m (and 100.5 and 17.2 m) are one link of 117.8 m each in the fourth (852998040,
190483293), re-cut because a node where a service way's edge met them went with that edge. `pieces.py` counted the re-cut
links as gone. What the car park rule closed at the forecourt are the edges of the service ways 993205014, 993205017 and
993205019 (the drop-off's lanes, `tunnel=yes`, `layer=1`), where the footpaths met them; the table is mended where it
stands. So the decision that "the inferred footpath along a tertiary in a tunnel stays closed" has nothing to close.
`buried`'s docstring now says what the code does: it is asked of every carriageway, but a street of any other class keeps
its walkers, so only service ways lose them, and the airport's drop-off is the example of a footpath it leaves. The
recommendation stands: the forecourt is cut off because the service ways' edges that joined it are closed, and its cell
is M's.

### Rule 1: no walking on a service way's edge where a mapped path runs beside it (4a54ace)

`footway_beside` picks the service ways walked on their edge with nothing saying so: no `foot` tag that lets people walk
(`yes`, `designated`, `permissive` and the like) and no `sidewalk`, `sidewalk:left`, `sidewalk:right` or `sidewalk:both`
tag. Along each, every 2 m, it looks for a mapped walking path on either side, with the test the bake uses to drop a
footpath it infers along a street: from 3 m inside the edge to 9 m beyond it (for a 5 m service way, 1 to 11.5 m from its
middle line), running within 35° of the way. A way qualifies where a path is found at three quarters or more of its points.
`unwalk_beside` then judges each side of each such way on the finished walking network, in order of way id and side, and
takes the walking off that side's links (and the connectors made to reach them) unless:

- a station, stop or wharf stands on a node only those links reach; or
- two of the places where those links meet the rest of the network are no longer joined by a walk at most 30 m longer
  than before. A path beside a drive that never meets its ends is no substitute.

Where a side's edge goes on as the edge of the next service way and nothing else, the place it joins is followed along
that edge (up to 200 m) to the first node where a walk can turn. Without this the rule kept Harkeith Street: its passage
meets only the edges of the two service ways either side of it, and from the passage's own ends the footway beside it is
a walk 89 m longer; from where the chain meets other ways it is 16 m longer. A link that is ridden keeps its riding and
loses only its walking bit; a walk-only connector is dropped. Every link keeps its id and its ends.

**The distance and the share.** Seven Hills' Park&Ride lanes have their footways 4 to 6 m from their middle lines (3.7
to 9.7 m at the extremes), and Harkeith Street's passage has its footway 8.5 to 9.3 m from its middle line, along all of
it. A band to 11.5 m covers all three and is the bake's own test for footpaths, so a service way and a street are judged
alike. The share at which a path counts decides the reach like this (ways within 10 m of the middle line):

| a path beside at least | Sydney | Melbourne |
|---|---|---|
| 50% of the way | 1,859 ways, 135.3 km | 3,091 ways, 220.5 km |
| 75% | 1,174 ways, 86.2 km | 1,988 ways, 135.4 km |
| 90% | 651 ways, 45.6 km | 1,185 ways, 72.1 km |

Seven Hills' three lanes measure 78% (1273680729), 85% (246336197) and 98% (246336198), Harkeith's passage 100%, so
90% would lose two of the cases the rule was asked for, and 50% would take drives where the path turns away halfway and
leaves the rest with no substitute. 75% takes all four; the fourth Seven Hills lane (1430526658, 45%) is not taken.

**The bound of 30 m** is a crossing to a path 11 m off at each end (the band's far side), with 8 m to spare: anything
longer means the path does not meet the drive where people would leave it.

**The tags.** A way with a `foot` tag that lets people walk, or any `sidewalk` tag, is never a candidate. (The bake reads
`sidewalk=no` on a service way as walking on its edge, so it keeps its edge too.)

### Rule 2: a car park's drive (2b41c4d)

`car_park_ways` keys on what the map gives of the car park itself:

- **The cluster.** The service ways under cover (a `tunnel` tag of any value but `no`, or `covered` of any value but `no`)
  or off the ground (a `layer` or `level` other than 0, not a bridge), joined where they share a node.
- **A car park.** A cluster is a car park if it holds a `service=parking_aisle` (its levels, as the map draws them), or a
  way half or more of whose length lies inside a multi-storey car park's outline (`parking=multi-storey` or
  `building=parking`, read from the city's OpenStreetMap extract by `carpark_outlines` into the bake's state).
- **What closes.** The cluster's ways under cover, unless they carry a `foot` tag that lets people walk or any `sidewalk`
  tag. Its open ramps and decks stay walked; a laneway through a building that joins no car park's cluster keeps its walkers.

It works in `facts`, before the network is built, as `buried` does: the closed ways are ridden and never walked on their
edge. Parking aisles and driveways are never laid by the network, so they lose nothing; they only make a cluster a car
park. So Strathfield Plaza's drive closes through its chain: the passage under the apartment block (1100968098,
1163744848) joins an open ramp at `layer=2` (1163743989), which joins the level's covered ways and aisles.

### How they were measured

The network step ran in scratch on the states kept from the fourth bakes, which reproduce `city4/p` exactly without the
rules (Sydney's 2,392,067 links). Two runs a city, under `nice`, nothing written to a city folder:

- **Rule 1 alone** (the car park rule turned off in the run), measured against `city4/p`.
- **Both rules**, as the branch bakes them, measured against rule 1 alone. What it closes is rule 2's own reach, with the
  small changes rule 1 makes where a car park's ways no longer count as candidates.

A link is closed if the run does not walk it under its id, or, where the run has no link of that id, no walking link of the
run has its ends. A closed link is under cover if its tunnel bit is set or it lies on a service way tagged `tunnel` or
`covered`. The model's walkers on each closed link are read from M's `bake14-city` (third bake) and `bake15-city4`
(fourth) weeks, matched by tile and id, else by ends. Busy links within 100 m of a busier one are counted with it as one
place. A piece is cut from the main one if it holds a node of the main piece before and lies off the main piece after.
A stop is counted if its nearest walking link within 60 m is closed. The way named for a closed link is the run's own
record of it where the link is still ridden, else the nearest service way.

The full tables (every busy place, ten closures at random a city and rule, the named places, the passages) are in
`docs/active-travel/service-way-rules.md`.

### Rule 1's reach

| | Sydney | Melbourne |
|---|---|---|
| service ways with a path beside them (under cover) | 1,402 (45) | 2,417 (18) |
| sides judged | 2,171 | 3,993 |
| sides that lose their walkers, on how many ways | 1,403 on 1,040 | 2,766 on 1,938 |
| sides kept: a walk more than 30 m longer without it; a stop on it | 762; 6 | 1,220; 7 |
| the most a walk lengthens where a side is dropped (median, 90%) | 1.8 m, 18.2 m | 2.0 m, 18.5 m |
| walking links closed (riding links that keep their riding, and walk-only connectors dropped) | 4,215 (721 dropped) | 8,838 (1,403 dropped) |
| km closed in the open air | 90.74 | 169.49 |
| km closed under cover | 0.75 | 0.41 |
| the main walking piece, km before and after | 50,416.5 → 50,326.9 | 63,794.3 → 63,629.0 |
| pieces cut from the main one | none | none |
| closed links the model walked at 300 or more a weekday, at how many places | 290 at 120 | 318 at 127 |
| people-km a weekday on the closed links, third bake and fourth | 7,791 and 11,439 | 7,916 and 7,663 |
| `stations.json` | unchanged | unchanged |

The most a dropped side lengthens a walk between the places it tested is 30.0 m in both cities, the bound itself. (Corrected
9 December: that held only between the places the rule tested, which it followed along the next drive's edge. End to end it
did not hold: the orchestrator's check found new dead ends where a dropped piece's ends met only the next drive's edge (962
in Sydney, 1,685 in Melbourne) and walks up to 315 and 351 m longer; see "9 December 2026: rule 1 judged end to end"
below.) The km under cover are the passages and covered drives with a path beside them (Harkeith Street's among them);
the rest is drives in the open air.

**The busiest places it closes.** The model's walkers there take a drive's edge with a mapped path beside it. Under the
rule they take the path. The ten busiest in each city (every one is in the tables):

| city | a weekday (third, fourth) | where | the way |
|---|---|---|---|
| Sydney | 1,130, 18,088 | Central Station, −33.88282, 151.20483 | 1468422955 "Station Pickup/Dropoff", `level=1`; mapped sidewalks 5 to 6 m off on both sides |
| | 1,598, 12,790 | Central, −33.88065, 151.20702 | 173850343 Railway Colonnade Drive; a footway 6 to 8 m off |
| | 1,447, 11,584 | Central, −33.88203, 151.20599 | 1116730557 Railway Colonnade Drive, `level=1`; footways at `level=1` and `level=0` |
| | 7,419, 7,795 | Circular Quay West, −33.85925, 151.20883 | 1240351987 |
| | 1,764, 7,419 | Woodhouse Lane, Parramatta, −33.81862, 151.00438 | 526980257, `service=alley`; a sidewalk 9 m off |
| | 6,395, 3,359 | Denison Street, North Sydney, −33.83829, 151.20792 | 27375929; sidewalks 4 to 5 m off on both sides |
| | 5,512, 5,512 | Harkeith Street, Mona Vale | 674387756, `tunnel=building_passage` |
| | 4,521, 4,751 | Blacktown, −33.76720, 150.90596 | 58056680; a footway and a shared path 4 to 10 m off |
| | 974, 4,095 | Willoughby Road, Crows Nest, −33.82672, 151.20091 | 6111680, `service=alley` |
| | 3,897, 3,897 | Fairfield Station's bus interchange, −33.87185, 150.95743 | 1413600084, `motor_vehicle=no`; the platform's footway 10.5 m off |
| Melbourne | 13,439, 13,439 | by Clarendon and Spencer Streets, Southbank, −37.82381, 144.95613 | 46278049; a footway, a sidewalk and a cycleway 10 m off |
| | 9,044, 8,607 | Queens Bridge Street, −37.81981, 144.96158 | 789941182; a sidewalk and a cycleway 6.4 m off |
| | 7,060, 8,191 | Corrs Lane, −37.81155, 144.96846 | 22930652, `surface=sett`; its sidewalks 2 to 3 m off on both sides |
| | 4,751, 5,246 | Watergardens, −37.69943, 144.77452 | 910277972; a cycleway 7 m off |
| | 2,151, 4,751 | New Chancery Lane, −37.81565, 144.95981 | 207460361; footways 3 to 4 m off on both sides |
| | 4,751, 4,751 | Cranbourne Station's bus way, by Station Street, −38.10034, 145.28133 | 1296971783, `motor_vehicle=no`; a footway and a cycleway 7 m off |
| | 4,095, 1,187 | by Kings Way, −37.82192, 144.95825 | 24590330; cycleways 7 m off |
| | 623, 3,197 | −37.77330, 144.88756 | 515110222; a sidewalk 7 m off |
| | 2,375, 1,598 | Hannah Street, −37.82521, 144.95992 | 671543995, `service=alley`, `covered=yes`; a footway 5 m off |
| | 2,375, 1,854 | by Church and Chapel Streets, Richmond, −37.82661, 144.99684 | 227167958; footways 3 m off |

**Stops.** In Sydney, Fairfield Station's stands B, C and D stand on the interchange's bus way, between its two edges.
Each had two links to the network and keeps one of them. In Melbourne, six bus stops lose one link of two in the same
way; the seventh, "Platform 2" at Parliament (−37.81097, 144.97308), is reached through the station, and the closed link
is a service lane's edge on the surface above it.

**Where a path one level up or down counts.** The test, the bake's footpath test, does not read `level`, so a footway at
`level=0` counts beside a drive at `level=1` (Railway Colonnade Drive's short piece is one). The 30 m bound still keeps
every walk between the places a dropped edge joined.

### Rule 2's reach

Measured on top of rule 1, as the branch bakes them:

| | Sydney | Melbourne |
|---|---|---|
| car parks' ways under cover (the rule's ways), km | 207, 10.2 | 363, 15.9 |
| of them parking aisles and driveways, which the network never lays | 155 | 208 |
| of them closed already by `buried` (`tunnel=yes`) | 13 | 40 |
| of them not walked for their `access` (`no`, `private`) | 0 | 49 |
| of them taken by rule 1 | 3 | 1 |
| of them walked before and closed now | 36 | 65 |
| walking links closed | 77 | 141 |
| km closed under cover | 1.57 | 3.45 |
| km closed in the open air | 0.13 | 0.05 |
| closed links the model walked at 300 or more a weekday, at how many places | 26 at 9 | 36 at 8 |
| people-km a weekday on the closed links, third bake and fourth | 1,036 and 1,184 | 847 and 858 |
| the main walking piece, km before and after | 50,326.9 → 50,325.3 | 63,629.0 → 63,625.4 |
| pieces cut from the main one | 4, 0.24 km | 5, 0.20 km |
| stops whose nearest walking link closes | 3, all still reached | none |
| `stations.json` | unchanged | unchanged |

The km in the open air are mostly edges rule 1 now drops because rule 2 closed the covered ways beside them: Terminus
Road's second side at Seven Hills (437820057, 88 m) in Sydney, and two drives at Southland (32455974, 23 m) and
Greensborough (1057850769, 10 m) in Melbourne. The rest are connectors at the mouths of the closed ways. So the ways whose
edges close are 37 in Sydney and 67 in Melbourne. Rule 2 also re-cuts links where a node went with a closed way (Sydney
36, Melbourne 49): those stay walked and are not counted as closed.

**Keyed on.** Of the 36 car parks' ways it closes in Sydney, 22 are found by their levels' aisles alone, 9 by a multi-storey car
park's outline alone and 5 by both. Of Melbourne's 65, 6 by aisles alone, 22 by an outline alone and 37 by both. Every
busy place below is a covered level with its aisles or a way wholly inside a multi-storey car park's outline.

**The busiest places it closes:**

| city | a weekday (third, fourth) | where | the way |
|---|---|---|---|
| Sydney | 5,792, 6,086 | Strathfield Plaza's drive, by Churchill Avenue | 1163744848 and 1100968098, `tunnel=building_passage`, and the covered level behind them |
| | 3,897, 4,095 | by Ebley Street, Bondi Junction, −33.89277, 151.24585 | 732571471, `covered=yes`, `layer=-1`, 92 m: an underground level with a covered aisle |
| | 2,375, 2,375 | Warringah Mall, by Green Street, −33.76705, 151.26711 | 537048579, `covered=yes`, `indoor=yes`: inside the car park building's outline, joined to its level-1 aisle; the bus stand on it moves to a crossing 1.5 m away |
| | 1,075, 2,260 | Seven Hills' Park&Ride | its five `building_passage` lanes (246336197, 246336198, 1273680729, 1430526658, 437820059) |
| | 1,075, 1,187 | Terminus Road, Seven Hills | 437820057: rule 1 now drops its second side too, the lanes beside it being closed |
| | 1,130, 1,075 | Fourth Street, −33.93338, 151.18150 | 1017644133, `covered=yes` |
| Melbourne | 3,709, 3,530 | by Clarke Street and Haig Lane, Southbank, −37.82593, 144.95874 | 41953800 with 41938292 and 1132332718, `covered=yes`, `indoor=yes`: three ways wholly inside a multi-storey car park's outline |
| | 1,854, 1,854 | Westfield Southland, by Karen Street | 785826171 and its level: `covered=yes`, `level=0`; three more places there carry 655 to 798 |
| | 655, 623 | by Burgundy Street, Heidelberg, −37.75618, 145.06848 | 1411164955: an underground covered level (`layer=-1`) with three aisles |
| | 311, 311 | Greensborough, by Church Street, −37.70253, 145.10229 | 1116870648, `covered=yes` |

**The pieces it cuts off.** Seven are open drives or decks of a car park whose only joins are the covered ways the rule
closes, as with the decks the fourth bakes cut off (left as they are). Two are not: Haig Street's footpaths in Southbank.

| city | km | links | where | the way |
|---|---|---|---|---|
| Sydney | 0.093 | 2 | by Ernest Street and Military Road, Neutral Bay, −33.82934, 151.21884 | 1529332910, an open drive inside a multi-storey car park's outline, between a passage and an underground aisle |
| | 0.074 | 2 | by Bassett Street, Mona Vale, −33.67359, 151.30946 | 1227272029, between two `building_passage` ways of a car park |
| | 0.044 | 4 | Strathfield Plaza | 1163743989, the open ramp (`layer=2`) between the closed passage and the covered level |
| | 0.028 | 2 | by Link Road, Macquarie University, −33.77541, 151.11049 | 1107882406, between covered aisles |
| Melbourne | 0.052 | 2 | Westfield Southland, −37.95941, 145.05595 | 786058198, `level=4`, the open roof |
| | 0.046 | 5 | Westfield Southland, −37.95803, 145.05690 | 786100603, `level=0`, beside a `building_passage` way |
| | 0.042 and 0.031 | 3 and 1 | Haig Street, Southbank, −37.82633, 144.95800 | the footpaths the bake infers along 41938293 (Haig Street, `surface=sett`) and the crossing between them; see below |
| | 0.024 | 1 | by Winterton Road, −37.92545, 145.13765 | 1102770743, between covered aisles |

Haig Street's footpaths run 31 m along 41938293, from where the street goes on into the car park as 41938292
(`covered=yes`, `indoor=yes`, inside the multi-storey car park's outline; the Clarke Street place above) to where its
last 19 m to Clarendon Street begin (963624499, `oneway=yes`). That last piece has no footpath, so they end in a stub
that meets nothing, 11 m short of Clarendon Street's footpath and crossings, and before the rule they were joined to the
network only by 41938292's edges. The fourth bake's model walked one
of them at 440 a weekday, the walkers going through the car park from Haig Street to Clarke Street. The gap at the corner
was there before this round; rule 2 only shows it. A loose join across those 11 m would keep the footpaths joined; it is
not made here (open question 4).

**Stops.** In Sydney, Seven Hills' stands A and B stood on the Park&Ride's lanes and now stand on the footways beside
them (1.7 and 0.3 m from them); Warringah Mall's Green Street stand moves to a crossing 1.5 m away. None is cut off.

### At the named places

| place | rule 1 | rule 2 |
|---|---|---|
| Seven Hills' Park&Ride | Keeps 246336198: without it the walk between where it meets other ways is 161 m against 120.5 m, the footway beside it not meeting it there. Keeps 246336197 and 1273680729: a bus stand stands on each. Drops one side each of 437820059 and Terminus Road (437820057). | Closes all five passage lanes (the Park&Ride is a multi-storey car park by its outline and aisles). Stands A and B move to the footways beside them. Rule 1 then drops Terminus Road's other side. |
| Harkeith Street, Mona Vale | Closes the passage's edge (5,512 a weekday): by the footway, the walk between the ends of the chain of drives is 16 m longer. | Nothing: it joins no car park. |
| Strathfield | Nothing at the drive (no path beside it). Keeps three drives nearby; drops one 252 m off. | Closes the drive and the covered level (6,086 a weekday in the fourth bake). Cuts the open ramp off (44 m). |
| Westmead | Nothing. | Nothing: the hospital's tunnel is no car park, and `buried` closed it already. |
| Wanderers Way, Hornsby | Nothing. | Nothing: `buried` closed it already. |
| Macarthur Square | Drops three drives in the open with paths beside them (56413221 12 m off, 184235661, 712161847). | Nothing. |
| Eastland, Ringwood | Drops one side each of two drives in the open (1110929396, 980784843); keeps 110376676. | Closes 132077864, a `building_passage` inside the multi-storey car park's outline. Its ramps were closed by `buried` already. |
| Westfield Doncaster | Drops four drives in the open (1491449012, 115809370, 39017298, 894091449); keeps 190863083. | Nothing new: its tunnels were closed by `buried` already, and its covered aisles are not laid. |
| Watergardens | Drops sides of twelve drives in the open within 350 m (the busiest 910277972, 5,246 a weekday, with a cycleway 7 m off); keeps the other side of five. | Nothing. |
| Tanner Street, Richmond | Nothing at the walkway; keeps Tennyson Street's service way; drops a drive 288 m off (1434716710). | Nothing. |

### The passages the earlier round left open

Neither rule touches the ones people walk or that nothing says are car parks:

| city | way | rule 1 | rule 2 |
|---|---|---|---|
| Melbourne | 1362381022, 1362381021: the walkway by Tanner Street (`foot=yes`) | untouched | untouched |
| | 689027346: Stiebel Place, an arcade's lane | untouched | untouched |
| | 405464227: the Nepean Highway's frontage road under Southland (`sidewalk=no`) | untouched | untouched |
| | 1282803470: by Cecil Street | untouched | untouched |
| Sydney | 1531161054: Westfield Bondi Junction | untouched | untouched |
| | 1308759364: Flemington Markets | untouched | untouched |
| | 559755124: by the Pacific Highway, Ku-ring-gai | untouched | untouched |
| | 674387756: Harkeith Street | closed (a footway beside) | — |
| | 1100968098, 1163744848: Strathfield Plaza's drive | untouched | closed (a car park's drive) |
| | 246336198, 246336197, 1273680729: Seven Hills' lanes | kept (a longer walk; stands) | closed (a car park's drive) |

The last three are the ones this round was asked to close. Eastland's 132077864, not in that list, closes under rule 2.

### What the fifth bake would change, and what R, M and L must know

- **Rule 1 keeps every link's id and ends.** It takes the walking bit off riding links and drops walk-only connectors to
  them. The model's walkers on a dropped edge move to the path beside it: at Central (Station Pickup/Dropoff, 18,088 a
  weekday; Railway Colonnade Drive, 12,790 and 11,584), Southbank (13,439) and the other busy places listed. Their totals
  should change little: where a side is dropped the walk between the places it joined is at most 30 m longer, and at most
  about 18 m for nine sides in ten. (Corrected 9 December: only between the places tested, not end to end; see above.)
- **Rule 2 re-cuts a few links** where a node went with a closed way (36 in Sydney, 49 in Melbourne), as the car park rule
  did. Anything keyed by link id there must be matched again.
- **The pieces rule 2 cuts off** are car park decks and drives, as before, and Haig Street's two footpaths in Southbank.
  Whether a cell joins only them is not checked here; M's rule for cells whose nearest nodes lie off the main piece would
  cover one that does.
- **R:** nothing new in the format. A ridden link that is not walked draws no walkers.
- **L:** nothing new.

### Open questions for the orchestrator

1. **Paths at another level.** The test does not read `level`, so a footway on the ground counts beside a drive on a
   deck above it (Central's Railway Colonnade Drive at `level=1`). The 30 m bound keeps the walks joined. Reading `level`
   would narrow the rule where both are tagged; most service ways carry no `level`.
2. **Cycleways count as paths beside where the bake walks them**, that is where tagged for walkers or `segregated`
   (Watergardens, Kings Way). Crossings and steps never count.
3. **Bus ways.** Rule 1 drops one edge of a bus way with a platform beside it (Fairfield's interchange, Cranbourne
   Station's); the stands keep their links to the other edge or to the platform.
4. **Haig Street, Southbank.** Its footpaths end 11 m short of Clarendon Street's, which rule 2 turns into a cut piece. Mend the gap with a loose join before the fifth bake, or leave it, the footpaths standing apart?
   (Whether people walk through the car park from Haig Street to Clarke Street, as the model's walkers did, the aerial
   tiles may show.)

The scripts are in the scratchpad (`r1/run_rule2.py`, `meas/measure2.py`, `meas/tables.py`, `meas/stops_left.py`,
`meas/pieces2.py`, `meas/cluster.py`, `meas/targets.py`), read only, under `nice`. A fifth bake waits for your word.

## 9 December 2026: rule 1 judged end to end, and the pieces rule 2 cuts off (measured, not baked)

The orchestrator checked ed1a141. It accepted rule 2 as built and sent rule 1 back. Measured on the finished network,
rule 1 left new dead ends at 962 places in Sydney and 1,685 in Melbourne. It also made some walks up to 315 and 351 m
longer, against the 30 m it claimed. It asked for a guard on the finished network:

- no new dead end;
- from every end of a closed link, no walk to a node within 250 m more than 60 m longer, and more than 30.5 m longer
  from no more than one place in a hundred;
- Harkeith Street's passage still closed.

It also asked for three more things: a test for a building between a way and its path, a test of level, and a join for
the pieces rule 2 cuts off that are not a car park's own (Haig Street). The commits:

- f1d66da amends rule 1;
- 835f015 counts a turning circle in rule 1's graph (a fault the city runs found);
- b0939bf adds rule 2's join;
- f1e6573 makes that join leave every car park's drive alone, open or covered (another fault this round found).

Nothing is baked into a city folder, packed, pinned, pushed or merged.

### What was wrong

Rule 1 judged each side on the finished tiles, from the places its links met the rest. Where a side's edge went on as
the next drive's edge, the rule followed that edge to the first place a walk could turn. So the piece of the next drive
between the dropped side and that place stayed walked and led nowhere. That was a dead end the test never looked at. And
each side was judged against the network as the last side had left it, so sides dropped one after another could add up
past the bound. The sentence "the longest extra walk anywhere is exactly 30 m" held only between the places the rule
tested. It is corrected where it stands.

### Rule 1 as it now is (f1d66da, 835f015)

The rule now runs inside `build`, on the network's lines before `finish` cuts them into links, so that it can lay joins
as the bake lays a loose end's. `WalkGraph` is the walking network as `finish` will draw it:

- each walking line is cut at its split points;
- ends within SNAP of one another are one node;
- a piece whose two ends are one node is a loop link (a turning circle drawn as one way) if any point of it stands more
  than 0.1 m off the node, and no link otherwise (`finish` draws nothing of it).

The following along is gone. The rule judges one side at a time, in order of way id and side:

- **No dead end.** A node that had two or more walking links and would keep one is joined to the path a walker would
  take there (`joiner`). That is the nearest walking path, footpath, crossing or corner within LOOSE (10 m), or the one
  the footpath test's probe finds across the way at the node's place (from 3 m inside the edge to 9 m beyond it, either
  side). A join is never laid:
  - to a line the node is on, or to the place its last link goes;
  - across a street's carriageway, or at another level;
  - through a building. It may lie 2.5 m inside one at most (JOIN_GRAZE), because the mouth of Harkeith Street's passage
    stands 1.3 m inside the outline of the building above it.

  Where no join can be made, the side keeps its walkers ("a dead end without it").
- **No walk much longer.** From every node of the side's lines that is still walked, the walk to every node within 250 m
  of it on the network as built may be at most 30 m longer ("a longer walk without it").
- **A station, stop or wharf** on a node that only the side's lines reach keeps the side, as before.

Then the rule judges the sides together. With every side dropped, it measures the walks between all the nodes the
dropped sides leave walked, each to every other node within 250 m on the network as built, against the network as built.
Where a walk is more than 30 m longer, the last side dropped on its route as built is given back. Any side whose giving
back would leave a dead end beside it goes back too. This repeats until no such walk is left. A walk from a place the
rule touches to any node within 250 m leaves the network as built at such a node and comes back at another, so this
bounds it end to end.

A join is a walk-only link of kind `path` (source `b`, the way, 11, the node's key, the side). The line it meets is cut
there, so those links change their ends and length but keep their source. Every other link keeps its id and its ends.

**The turning circles (835f015).** The first city runs of f1d66da cut three loop streets off the network: turning
circles of 56 and 41 m in Sydney and 259 m in Melbourne, each mapped as one way from a drive's end back to it. The graph
had left out every piece whose ends are one node, meaning the slivers `finish` never draws, so it left these loops out
too. Once the edges leading to a loop were dropped, the loop's node had no walking link that the rule saw, and nothing
was tested from it. Now a loop is a link at both its ends, so the side that leads to it keeps its walkers ("a longer
walk without it").

### Two tests on the path beside

- **A building between.** For a way in the open air, a path counts at a point only where the probe from the way's edge
  to the path crosses no building footprint. The footprints are the bake's, those within 25 m of a service way, kept in
  the state as `BLD`; a footprint the probe only touches does not count. A way under cover is judged as before.
- **A level apart.** Where the way and the path both carry a `level` (or, failing that, both a `layer`) and the two
  differ, the path does not count.

### How they were measured

As last round: the network step ran in scratch on the states kept from the fourth bakes. It ran twice a city, at
835f015, under `nice`, with nothing written to a city folder: rule 1 alone against `city4/p`, and both rules against
rule 1 alone. f1e6573 changes only which pieces rule 2's join looks at, and at 10 m that join is laid nowhere either
way, so the tiles are the same; its report was run again on its own. The figures in this section come from the
orchestrator's reader (`beside_check.py`, copied, 3,000 places a city, 250 m), except the reach table, which comes from
`measure3.py` as last round's did. Full tables are in `docs/active-travel/service-way-rules.md`.

### The guard, on rule 1 alone

| the orchestrator's reader, `city4/p` → rule 1 | Sydney | Melbourne |
|---|---|---|
| places where a closed link met the rest and still walked (measured from) | 3,822 (3,000) | 6,917 (3,000) |
| new dead ends (two or more walked links before, one after) | 0 | 0 |
| pairs measured | 533,605 | 686,793 |
| walks more than 30.5 m longer; more than 60 m | 0; 0 | 0; 0 |
| the most a walk lengthens | 30.2 m | 30.5 m |
| the worst walk from each place: median, nine in ten within | 8.2 m, 20.5 m | 8.2 m, 21.0 m |
| 99th percentile of all pairs | 18.2 m | 18.8 m |
| pieces cut from the main one | none | none |
| marked nodes with no walked link after | 1 (see below) | 0 |
| walks shorter after | 60,229 | 60,321 |

The bound in the rule is 30 m on the lengths of its lines. The reader adds up the links' stored lengths, kept to a
quarter of a metre, so a walk at the bound reads up to 30.5 m.

- **Walks shorter after.** These come from the joins, because the rule takes walking away and adds nothing else. A join
  is a new way across. The two pieces of a link a join cuts can also add up to a little less than the link did, since
  each is stored to a quarter of a metre.
- **The marked node.** It is a bus stop at −33.7652, 151.24966. Two joins met the footpath at its node, and the node's
  point moved by one sixteenth of a metre, so its key changed. The stop stands at the new key, 1 cm off, on four walked
  links. Nothing is lost.
- **Links re-cut by joins.** The reader counts 5,078 links closed in Sydney and 10,099 in Melbourne. Of those, 253 and
  299 are links a join has cut in two. They are walked still, in two pieces, under new ids.

At the places named:

- **Harkeith Street's passage** closes, joined at both mouths (6.0 and 10.5 m). The worst walk is 21.8 m longer: 47 m
  becomes 69 m.
- **Old Unwin Street** (link 612858746, −33.82981, 151.02077). Both sides of the drive are now kept ("a dead end without
  it"), so the bridge piece stays walked with the drive either side of it. The worst walk is 0.2 m longer.
- **By the Spit Bridge** (link 1466876369, way 171202122). Both sides are dropped, with three joins to the bridge's
  shared path. The worst walk is 9.0 m longer: the 26 m the reader named becomes 35 m, not 290.

These three were checked again on a box 400 m around each with the current code: no dead end, nothing more than 21.8 m
longer.

### Rule 1's reach, this round against last

| | Sydney, last round → now | Melbourne, last round → now |
|---|---|---|
| service ways with a path beside them (under cover) | 1,402 (45) → 1,339 (44) | 2,417 (18) → 2,338 (18) |
| taken out by the building test; by the level test | — → 62; 1 | — → 79; 0 |
| sides judged | 2,171 → 2,080 | 3,993 → 3,870 |
| sides that lose their walkers, on how many ways | 1,403 on 1,040 → 1,431 on 1,013 | 2,766 on 1,938 → 2,867 on 1,905 |
| sides kept: a dead end without it | — → 306 | — → 407 (and 1 given back beside one) |
| sides kept: a walk more than 30 m longer | 762 → 337 | 1,220 → 582 (and 6 given back in the second pass) |
| sides kept: a stop on it | 6 → 6 | 7 → 7 |
| ways with one side dropped and the other kept for a longer walk | — → 181 | — → 351 |
| joins laid: how many, km, median, nine in ten within, most | — → 1,096, 5.0 km, 4.0 m, 8.6 m, 17.5 m | — → 1,801, 8.6 km, 4.2 m, 9.3 m, 20.1 m |
| walking links closed (walk-only links dropped) | 4,215 (721) → 4,825 (841) | 8,838 (1,403) → 9,800 (1,581) |
| km closed in the open air; under cover | 90.74; 0.75 → 100.60; 0.51 | 169.49; 0.41 → 174.50; 0.39 |
| the main walking piece, km before and after | last round 50,416.5 → 50,326.9; now → 50,320.9 | last round 63,794.3 → 63,629.0; now → 63,631.4 |
| pieces cut from the main one | none → none | none → none |
| closed links the model walked at 300 or more a weekday, at how many places | 290 at 120 → 325 at 138 | 318 at 127 → 305 at 128 |
| people-km a weekday on the closed links, third bake and fourth | 7,791 and 11,439 → 8,280 and 9,853 | 7,916 and 7,663 → 8,076 and 7,700 |
| `stations.json` | unchanged | unchanged |

The rule now closes more than it did. A join gives the walk a way round, so the rule keeps far fewer sides for a longer
walk (337 against 762 in Sydney), and the connectors at a dropped side's nodes go with the side. It keeps 306 sides in
Sydney and 407 in Melbourne as dead ends it cannot join, a reason the old rule did not have: the next drive's edge goes
on, and no path lies within reach of the node, or the only one is across a carriageway or through a building. Joins meet
mapped paths and footpaths (`w`) most, then crossings and the footpaths the bake infers.

**One side dropped, the other kept for a longer walk.** This happens on 181 ways in Sydney and 351 in Melbourne. On
each, the walkers stay on the kept edge, a few metres from where they were, because without it a walk from one of its
nodes would be more than 30 m longer, or would not reach at all within the search ("None" in the report). Ten at random
a city are in the tables. Railway Colonnade Drive (173850343) is no longer one of them: both its sides are now kept, as
dead ends without them.

### The ten busiest, and the named places

What rule 1 did last round (old) and now, at last round's ten busiest in each city and the places named:

| city | where | way | last round | now |
|---|---|---|---|---|
| Sydney | Harkeith Street | 674387756 | side 3 dropped (a walk 16.2 m longer at most) | side 3 dropped (a walk 21.5 m longer at most, 2 joins) |
| Sydney | Station Pickup/Dropoff | 1468422955 | side 3 dropped (a walk 2.8 m longer at most) | side 3 dropped (a walk 2.6 m longer at most) |
| Sydney | Railway Colonnade Drive | 173850343 | side 3 dropped (a walk 1.5 m longer at most); side 4 kept: a longer walk without it | side 3 kept: a dead end without it; side 4 kept: a dead end without it |
| Sydney | Railway Colonnade Drive | 1116730557 | side 3 kept: a longer walk without it; side 4 dropped (a walk 0.0 m longer at most) | not a candidate: a building between |
| Sydney | Circular Quay West | 1240351987 | side 3 dropped (a walk 18.0 m longer at most); side 4 dropped (a walk 0.0 m longer at most) | side 3 kept: a longer walk without it (42.5 m); side 4 dropped (a walk 3.1 m longer at most, 1 join) |
| Sydney | Woodhouse Lane | 526980257 | side 3 dropped (a walk 26.8 m longer at most); side 4 kept: a longer walk without it | side 3 kept: a dead end without it; side 4 dropped (a walk 13.8 m longer at most, 1 join) |
| Sydney | Denison Street | 27375929 | side 3 dropped (a walk 12.0 m longer at most) | side 3 kept: a dead end without it |
| Sydney |  | 58056680 | side 3 dropped (a walk 18.0 m longer at most) | side 3 dropped (a walk 13.2 m longer at most, 2 joins) |
| Sydney | Willoughby Road | 6111680 | side 3 dropped (a walk 15.2 m longer at most) | side 3 dropped (a walk 15.2 m longer at most, 1 join) |
| Sydney |  | 1413600084 | side 3 dropped (a walk 10.0 m longer at most) | side 3 kept: a dead end without it |
| Sydney | Station Pickup/Dropoff | 784391847 | side 3 kept: a longer walk without it | not a candidate: a building between |
| Sydney | Station Pickup/Dropoff | 784391848 | side 3 kept: a longer walk without it | not a candidate: a building between |
| Sydney | Railway Colonnade Drive | 228775945 | side 3 kept: a longer walk without it; side 4 dropped (a walk 0.0 m longer at most) | not a candidate: a building between |
| Melbourne | the lane at -37.81846, 144.99837 | 1127652258 | side 3 dropped (a walk 5.0 m longer at most); side 4 dropped (a walk 0.0 m longer at most) | side 3 kept: a dead end without it; side 4 kept: a dead end without it |
| Melbourne |  | 46278049 | side 3 dropped (a walk 5.2 m longer at most); side 4 dropped (a walk 0.0 m longer at most) | side 3 dropped (a walk 2.5 m longer at most); side 4 dropped (a walk 4.5 m longer at most) |
| Melbourne | Queens Bridge Street | 789941182 | side 3 dropped (a walk 19.5 m longer at most) | side 3 dropped (a walk 13.1 m longer at most) |
| Melbourne | Corrs Lane | 22930652 | side 3 dropped (a walk 9.5 m longer at most); side 4 kept: a longer walk without it | side 3 dropped (a walk 9.7 m longer at most); side 4 dropped (a walk 4.6 m longer at most, 2 joins) |
| Melbourne |  | 910277972 | side 3 dropped (a walk 3.0 m longer at most); side 4 dropped (a walk 22.8 m longer at most) | side 3 dropped (a walk 4.8 m longer at most); side 4 dropped (a walk 3.4 m longer at most, 1 join) |
| Melbourne | New Chancery Lane | 207460361 | side 3 dropped (a walk 2.2 m longer at most); side 4 dropped (a walk 8.0 m longer at most) | side 3 dropped (a walk 2.2 m longer at most); side 4 dropped (a walk 10.3 m longer at most) |
| Melbourne |  | 1296971783 | side 3 dropped (a walk 21.5 m longer at most) | not a candidate: a building between |
| Melbourne |  | 24590330 | side 3 dropped (a walk 0.0 m longer at most) | side 3 dropped (a walk 19.0 m longer at most, 1 join) |
| Melbourne |  | 515110222 | side 3 dropped (a walk 3.2 m longer at most); side 4 kept: a longer walk without it | side 3 dropped (a walk 11.9 m longer at most); side 4 kept: a longer walk without it (70.7 m) |
| Melbourne | Hannah Street | 671543995 | side 3 dropped (a walk 16.0 m longer at most); side 4 dropped (a walk 17.8 m longer at most) | side 3 dropped (a walk 9.3 m longer at most, 3 joins); side 4 dropped (a walk 22.8 m longer at most, 2 joins) |
| Melbourne |  | 227167958 | side 3 dropped (a walk 0.0 m longer at most); side 4 dropped (a walk 0.0 m longer at most) | not a candidate: a building between |

### The two tests on the path beside, measured

**The building test** takes 62 ways (4.52 km) out of rule 1 in Sydney and 79 (5.97 km) in Melbourne. Last round rule 1
dropped 58 sides of these in Sydney and 79 in Melbourne. It loses neither Harkeith Street (its passage is under cover,
so it is judged as before) nor Seven Hills (no lane there is taken), so it is adopted, as asked. Ten at random a city
are in the tables.

Looked at more closely, it is seldom a building standing between a way and its path. Of each way's blocked points, the
kind found most often is:

| the probe from the way's edge to the path | Sydney | Melbourne |
|---|---|---|
| ends inside a building's outline: the path is in it (an arcade, a colonnade, a station's concourse) | 36 | 61 |
| starts inside one: the way is in it or on it (a drive under a building or on a car park's roof, untagged) | 25 | 15 |
| crosses a building, both ends outside it | 1 | 3 |
| ways taken, if only a building wholly between counted | 0 | 3 |
| ways taken, if a probe could lie 2.5 m inside a building (JOIN_GRAZE) and still count | 17 | 18 |

For example, a 4 m stub at −33.87436, 151.20263 (1323051779) loses its path because the footway runs under the overhang
of the building beside it, inside its outline. A drive along a car park's roof at Southbank (1132332719, −37.82546,
144.95949) loses the footway below at street level, rightly but for another reason. Central's Station Pickup/Dropoff
(784391848) is taken for the concourse inside the station. Which reading is meant is the orchestrator's call (question 1
below).

**The lane at −37.81846, 144.99837** (1127652258), which the orchestrator named, is not taken by the building test. A
mapped path runs along its west edge, 0 to 0.1 m off, along 80% of it, with nothing between, and that qualifies it. The
path 11 m east, across the building, no longer counts, as asked. Both of its sides are now kept anyway ("a dead end
without it"), so nothing closes there.

**The level test** takes one way in Sydney: a covered drive at `level=1` (1430519125, 28 m, at −33.7546, 151.28704),
whose path is on the ground. At Central it takes nothing. The drives at `level=1` there have footways tagged `level=1`
or not tagged at all, and a path with no `level` is not judged. Citywide, 415 of Sydney's service ways carry a `level`
and 78,116 do not. At Central the building test does the work instead: Station Pickup/Dropoff (784391847, 784391848) and
Railway Colonnade Drive (1116730557, 228775945) are no longer candidates. Station Pickup/Dropoff 1468422955 still drops
its side, a walk 2.6 m longer at most. Railway Colonnade Drive 173850343 keeps both sides as dead ends.

### Rule 2, as accepted, measured the same way

Rule 2 is unchanged in what it closes. Measured against rule 1's network:

| rule 1 → both rules | Sydney | Melbourne |
|---|---|---|
| walking links closed, km (under cover) | 81, 1.86 (1.64) | 142, 3.55 (3.45) |
| closed links the model walked at 300 or more a weekday, at how many places | 28 at 10 | 36 at 8 |
| pieces cut from the main one | 4, 0.240 km | 4, 0.149 km |
| marked nodes moved off their links | 3: Seven Hills' stands A and B, Warringah Mall's Green St, all still reached | none |
| new dead ends (the orchestrator's reader) | 24, 0.9 km, median 28 m | 30, 1.2 km, median 32 m |
| places with a walk more than 30.5 m longer, of those measured | 39 of 62 | 91 of 103 |

The four pieces in Sydney are last round's: Neutral Bay, Mona Vale, Strathfield Plaza's ramp and Macquarie University.
Melbourne's are Southland's roof, Haig Street's two pieces and the one by Winterton Road. Last round's fifth piece, 46 m
at Southland (786100603), is no longer cut off. Last round rule 1 dropped both sides of the drive beside it (786100604);
now it keeps one, as a dead end without it.

The dead ends and the longer walks are rule 2's own. They are the walks through car parks' covered drives that it
closes. At Castle Hill (−33.73018, 151.00723) a walk of 94 m through a car park becomes 433 m around it. Measured from
the fourth bakes with both rules (3,000 places a city), walks more than 30.5 m longer start from 46 places in Sydney
(1.5%) and 54 in Melbourne (1.8%). Leaving out the new dead ends at both ends of the walk, they start from 20 and 38.
Rule 1 alone has none, so they come from rule 2, alone or with rule 1's closures beside it. So the guard holds for rule
1, but not for the two rules together; whether rule 2 should have a guard of its own is question 2 below.

### Rule 2's cut-off pieces, and the reach (b0939bf, f1e6573)

`join_cut_off` runs inside `build` after the network is laid. It finds each piece of the walking network that meets
three conditions:

- it lies off the main piece;
- it lies within LOOSE of the edge of a way rule 2 closed;
- it holds no service way's edge.

It joins that piece's loose ends to the nearest walking line of the main piece within CUT_OFF_REACH, as `join_loose`
joins a loose end (`joiner`: same level, not across a carriageway, not through a building). It reports every such piece,
with how far the main piece is from each loose end, out to 25 m. CUT_OFF_REACH is LOOSE, the reach the bake's loose
joins use: **10 m**.

As first built, a piece counted as a car park's own only if it held a way of the car park's cluster (its covered or
off-ground ways). The open drives of a car park cut off with its covered ones then counted as "not its own": at Castle
Hill, at Macquarie University (10.9 m from the main piece) and two at −33.8560, 151.1615. A longer reach would have
joined them. f1e6573 counts a piece holding any service way's edge as a car park's own, as asked ("here two inferred
footpaths and their crossing"), with a test.

The pieces it now finds:

| Melbourne: where | m | its loose ends: the main piece is how far (none within 25 m: —) | cut off by rule 2? |
|---|---|---|---|
| Haig Street, Southbank, −37.82620, 144.95808: the north-west footpath and the crossing at its mouth | 41.9 | —, 11.5 m, 18.0 m | yes |
| Haig Street, −37.82627, 144.95816: the south-east footpath | 30.9 | —, 17.0 m | yes |
| the airport's forecourt, −37.67030, 144.85414 | 1,675.6 | none | no, off the main piece already (M's cell) |
| beside it, −37.67102, 144.84988 and −37.67020, 144.85074 | 7.2 and 17.1 | none | no, off it already |
| Southland, −37.95822, 145.05492 | 51.9 | none | no, off it already |

(The end of each Haig Street piece that has no main piece within 25 m is the one at the car park.)

In Sydney there are none. Every piece rule 2 leaves off the main one holds a car park's drive.

At 10 m nothing is joined. Haig Street's first piece (the north-west footpath and the crossing at Haig Street's mouth)
needs 11.5 m. Its second (the south-east footpath) needs 17 m. Its end stands 1.1 m from the crossing's end, but the
crossing is in the other piece, and this join goes only to the main piece.

**What a longer reach would join.** For this join alone, a reach of 18 m joins Haig Street's two pieces and nothing else
in either city, because these are the only pieces it finds. For the bake's loose joins (`join_loose`, LOOSE) the reach
is a different matter. Raising LOOSE would join, beyond those joined now:

| LOOSE raised to | Sydney: loose ends joined (of them joining a piece to the main, and its km) | Melbourne |
|---|---|---|
| 11 m | 24,251 (284, 36.5 km) | 24,505 (305, 37.8 km) |
| 11.5 m | 25,136 (326, 42.9 km) | 25,960 (384, 45.4 km) |
| 12 m | 25,903 (374, 47.7 km) | 27,301 (452, 49.4 km) |
| 15 m | 29,547 (653, 164.2 km) | 33,551 (805, 110.6 km) |

Nearly all of them join a loose end within its own piece. Most are the two footpaths the bake infers along a dead-end
street: they stop about 5 m past the street's end, 10.7 m apart across its head (Mundarda Place, Karingal Court, Gannet
Place, Cypress Place among ten at random in Sydney). So LOOSE is left alone. If Haig Street is to be joined, a reach of
its own for this join does it (question 3).

### What a fifth bake would change, and what R, M and L must know

- **Rule 1 now lays joins.** A join is a walk-only link of kind `path` (source `b`). Where one meets a line, that line's
  link is cut in two: 253 links in Sydney and 299 in Melbourne, still walked, under new ids. Every other link keeps its
  id and ends. The walking bit comes off 3,984 riding links in Sydney and 8,219 in Melbourne. Anything keyed by link id
  at a join must be matched again.
- **The model's walkers on a dropped edge** move to the path beside it. End to end, no walk from a place the rule
  touches to a node within 250 m is more than 30.5 m longer, and nine in ten of the worst walks from a place are within
  21 m.
- **Byte 1, bit 7 (the gaps riders walk across)** changes on about 1,100 links in Sydney and 2,100 in Melbourne.
  `push_gaps` opens the gaps again on the network as it now is, and the bit follows. This was so last round too.
- **Rule 2** is as last round: car parks' covered drives closed, its four pieces cut off in each city, Seven Hills'
  stands and Warringah Mall's Green St on the footways beside.
- **R:** nothing new in the format. **L:** nothing new.

### Open questions for the orchestrator

1. **The building test.** As asked, it takes 62 ways in Sydney and 79 in Melbourne. But nearly all of them are a path
   inside a building's outline (an arcade, a colonnade, a station's concourse) or a way inside one, not a building
   between. If only a building wholly between counts, it takes 0 and 3. If a probe may lie 2.5 m inside a building and
   still count (as a join may), it takes 17 and 18. Keep it as asked, or narrow it?
2. **A guard for rule 2.** Rule 2 is unchanged and accepted. Measured end to end, as rule 1 now is, it leaves 24 new
   dead ends in Sydney and 30 in Melbourne, and walks more than 30.5 m longer from 39 of its 62 places and 91 of its
   103: the walks through car parks' covered drives it closes. With both rules, walks more than 30.5 m longer start from
   1.5% and 1.8% of the places sampled. Leave rule 2 as it is, or give it the guard rule 1 has?
3. **Haig Street's reach** (see above). Raise the reach for the pieces rule 2 cuts off to 18 m, which joins Haig
   Street's two pieces and nothing else in either city, or leave it at 10 m?

The scripts are in the scratchpad, read only and run under `nice`: `n7/run.py`, `n8/runall.sh`, `n8/post.sh`,
`n8/summary.py`, `n8/marks.py`, `n8/bldgraze.py`, `n8/cutrep.py`, `n7/loose12.py`, `n7/measure3.py`, `n7/compare.py`,
`n7/beside_check.py` (the orchestrator's reader, copied). A fifth bake waits for your word.

## 9 December 2026: rule 1 accepted, its last changes, and the fifth bakes

The orchestrator checked 7f597e1 and accepted rule 1. It decided the three open questions and asked for two more
measurements, then for the fifth bakes if rule 1 alone still met the guard:

1. **The building test:** a path counts beside a way unless the probe to it runs JOIN_GRAZE (2.5 m) or more through a
   building. One constant with one meaning: a join may clip a building by that much.
2. **Rule 2 gets no guard.** Its cost is recorded below.
3. **Haig Street:** the cut-off join reaches 18 m, as a constant of its own. LOOSE stays at 10 m.

- **(a)** Record the walks the joins make shorter, and the walk between each join's two ends before the rule.
- **(b)** Refuse a join that crosses a railway or tram track, water, or a barrier drawn as a way. Count the same for the
  bake's own loose joins, measured only.

The commits:

- cedec11: the building test's reading (1);
- c606592: the cut-off join's reach (3);
- ca5f5fc: no join across a track, water or a barrier (b), with the extractor's new `fence` layer.

This section is the commit after them.

There are 237 tests and all pass. Nothing is packed, pinned, pushed or merged.

### The joins the report lists and the tiles do not

The orchestrator asked why the report lists 1,096 joins in Sydney and 1,801 in Melbourne, but the tiles hold 1,084 and
1,770 links of source `b`, 11. The other 12 and 31 are joins shorter than SNAP (8 cm). The longest of them is 7.5 cm, and
most are under 1 cm: the node already stood almost on the path. The join still cuts the path at its far end, and `finish`
makes that cut and the node one node, as it does any two ends within SNAP. So the node is on the path, and the join has
no length left to draw. Nothing is lost. The report counts them as joins. This round's runs give 12 and 33, all likewise shorter than SNAP.

### The states made afresh

The fifth bakes and this round's measurements come from states made by the committed `paths.py state` (at ca5f5fc),
from the layers extracted again with the `fence` layer. In both cities every layer but `fence` is byte for byte the one
the fourth bakes read. Each new state was compared, key by key, with the one my scratch runs used last round:

- **BLD, CARPARKS, PLAZA_BLD** and every other key: the same.
- **NOWALK:** new (41,434 lines in Sydney, 73,702 in Melbourne).
- **`road`:** the same, except the `tunnel` tag among the path tags of 2,089 ways in Sydney and 546 in Melbourne. All of
  them are footways, cycleways, steps, paths and pedestrian ways; none is a service way. The kept states were made on 8
  December before the fourth bakes extracted the layers again, so they lack this tag. The fourth bakes themselves read it.
  The network reads `tunnel` only on carriageways (`buried`) and service ways (the two rules), so the missing tags changed
  nothing in last round's runs.

Making a state took 6 minutes in Melbourne, at most 10.4 GB, and 3 minutes in Sydney, at most 5.7 GB.

### The guard, on rule 1 alone

The network step ran in scratch on each new state with the car park rule off, so that it shows rule 1 alone against
`city4/p`. The orchestrator's reader (`beside_check2.py`, copied) measured from every place a closed link met the rest,
not a sample, to every node within 250 m before:

| `city4/p` → rule 1 alone | Sydney | Melbourne |
|---|---|---|
| places measured from (all of them) | 3,869 | 7,032 |
| new dead ends | 0 | 0 |
| pairs | 692,485 | 1,650,771 |
| walks more than 30.5 m longer; more than 60 m | 0; 0 | 0; 0 |
| the most a walk lengthens | 30.2 m | 30.5 m |
| the worst walk from each place: median, nine in ten within | 7.8 m, 20.3 m | 8.2 m, 21.2 m |
| 99th percentile of all pairs | 18.0 m | 18.0 m |
| pieces cut from the main one | none | none |
| marked nodes with no walked link after | 1, the bus stop at −33.7652, 151.24966 (below) | 0 |
| closed to walking | 5,138 links, 105.32 km | 10,228 links, 179.53 km |
| main walking piece, km | 50,408.0 → 50,311.3 | 63,384.3 → 63,218.9 |

The bus stop is last round's. Two joins meet the footpath at its node, so the node's point moves a sixteenth of a metre
and its key changes. The stop stands at the new key, on walked links.

| rule 1 alone, this round | Sydney | Melbourne |
|---|---|---|
| sides judged | 2,147 | 3,961 |
| sides dropped, on ways | 1,456 on 1,032 | 2,902 on 1,936 |
| sides kept: a dead end without it; a longer walk; a stop | 340; 345; 6 | 454 (+1 given back beside one); 591 (+6 in the second pass); 7 |
| ways with one side dropped and the other kept for a longer walk | 183 | 353 |
| joins | 1,098 | 1,823 |
| joins refused for a track, water or a barrier (another laid instead) | 31 (6) | 35 (4) |
| taken out by the building test; by the level test | 16; 1 | 18; 0 |

### The building test (cedec11)

A path now counts beside a way in the open air unless the probe from the way's edge to it runs JOIN_GRAZE (2.5 m) or
more through a building. The test now takes 16 ways in Sydney and 18 in Melbourne, against 62 and 79 before. (cedec11's
message says 17 and 18, from my estimate last round; the run gives 16 and 18.)

- **Harkeith Street's passage** (674387756) still closes: side 3 drops with its two joins, a walk 21.5 m longer at
  most. The passage is under cover, so the building test does not judge it.
- **Seven Hills:** no lane there is taken by the building test. Their closing is rule 2's; see the fifth bakes below.
- **Central's four ways** (those the test took last round). Three are still taken: Railway Colonnade Drive 1116730557
  and 228775945, and Station Pickup/Dropoff 784391848. The probe from each to its footway runs 2.5 m or more through the
  station's buildings. The fourth, Station Pickup/Dropoff 784391847, is judged again and keeps its walkers, "a dead end
  without it". As before, 1468422955 drops its side (a walk 2.6 m longer at most) and Railway Colonnade Drive 173850343
  keeps both sides as dead ends.

### What a join crosses (ca5f5fc)

`joiner` now refuses a join on the ground that crosses:

- a railway or tram track, unless it is on a bridge or in a tunnel;
- a waterway's line, unless it is in a culvert, or the edge of a water area;
- a fence, wall, retaining wall, hedge, guard rail or city wall drawn as a way.

Kerbs and bollards do not count. The extractor keeps the barriers in a new `fence` layer, with
the drains and ditches the map does not draw: 26,638 lines in Sydney and 63,443 in Melbourne.

**Rule 1's joins.** Of last round's joins, 20 of 1,096 in Sydney crossed something, and 13 of 1,801 in Melbourne. This
round the joiner refused 31 joins in Sydney and 35 in Melbourne. For 6 and 4 of them another join was laid instead; for
the other 25 and 31 none was left, and the side keeps its walkers as a dead end.

| crossed | Sydney | Melbourne |
|---|---|---|
| fence | 9 | 21 |
| retaining wall | 12 | 4 |
| wall | 1 | 7 |
| guard rail | 4 | — |
| water's edge | 5 | — |
| railway; tram | — | 2; 1 |

Ten at random in each city:

| city | way, side | at | join, m | across | then |
|---|---|---|---|---|---|
| Sydney | 32122041, 3 | -33.84297, 151.20683 | 3.8 | retaining wall | another join laid |
| Sydney | 245402282, 4 | -33.81072, 151.00804 | 2.0 | fence | kept: a dead end |
| Sydney | 504205022, 4 | -33.83247, 151.21474 | 2.7 | guard rail | another join laid |
| Sydney | 526960148, 4 | -33.84382, 151.22745 | 9.7 | retaining wall | kept: a dead end |
| Sydney | 533987100, 4 | -33.59930, 151.12049 | 4.1 | water's edge | kept: a dead end |
| Sydney | 653976286, 3 | -33.99536, 150.87347 | 9.4 | fence | kept: a dead end |
| Sydney | 1098935740, 3 | -33.86627, 151.09526 | 7.4 | wall | another join laid |
| Sydney | 1117522056, 4 | -33.85123, 151.19803 | 3.7 | water's edge | kept: a dead end |
| Sydney | 1262291299, 3 | -33.87075, 151.09416 | 8.4 | retaining wall | kept: a dead end |
| Sydney | 1271408001, 3 | -33.83887, 151.24804 | 13.7 | retaining wall | kept: a dead end |
| Melbourne | 29408664, 3 | -37.78742, 144.90981 | 5.2 | fence | kept: a dead end |
| Melbourne | 44980886, 4 | -37.84335, 144.93791 | 6.3 | wall | kept: a dead end |
| Melbourne | 49743126, 3 | -37.95719, 145.05110 | 5.2 | fence | kept: a dead end |
| Melbourne | 93422765, 3 | -37.78825, 144.90664 | 11.8 | fence | kept: a dead end |
| Melbourne | 275959310, 3 | -37.73969, 145.02966 | 7.8 | fence | kept: a dead end |
| Melbourne | 275959310, 4 | -37.73969, 145.02966 | 7.8 | fence | kept: a dead end |
| Melbourne | 1053985969, 4 | -37.79118, 144.87557 | 4.8 | fence | kept: a dead end |
| Melbourne | 1102858209, 3 | -37.95719, 145.05110 | 5.2 | fence | kept: a dead end |
| Melbourne | 1246199947, 3 | -37.81362, 144.94491 | 5.1 | wall | kept: a dead end |
| Melbourne | 1358962466, 3 | -37.85107, 144.88564 | 6.2 | railway | kept: a dead end |

**The cut-off joins.** Neither of Haig Street's two joins crosses anything; see the fifth bakes below.

**The bake's own loose joins** (`join_loose`), measured only, with nothing changed:

| | Sydney | Melbourne |
|---|---|---|
| loose joins laid | 359,667 | 633,647 |
| crossing a track, water or a barrier | 1,375 (0.38%) | 1,579 (0.25%) |
| fence; wall; retaining wall; hedge; guard rail | 490; 78; 212; 24; 42 | 484; 104; 92; 10; 27 |
| railway; light rail or tram; metro; narrow gauge | 332; 99; 17; — | 281; 578; —; 2 |
| water's edge; stream; drain or ditch | 64; 29; 21 | 16; 24; 2 |
| crossing a track | 448 | 861 |
| of them from a mapped path's loose end; a crossing's | 398; 19 | 629; 111 |
| the loose end from the track; the point joined beyond it (medians) | 2.0 m; 3.9 m | 2.4 m; 2.9 m |

Ten at random in each city:

| city | at | join, m | across |
|---|---|---|---|
| Sydney | -33.71482, 150.30879 | 2.6 | guard rail |
| Sydney | -33.91330, 150.93506 | 5.2 | railway |
| Sydney | -33.92279, 151.06795 | 7.2 | metro |
| Sydney | -33.76970, 151.09703 | 5.0 | fence |
| Sydney | -33.77012, 151.09713 | 5.0 | fence |
| Sydney | -33.89810, 151.13409 | 9.7 | fence |
| Sydney | -33.85205, 151.17775 | 6.3 | hedge |
| Sydney | -33.83827, 151.22282 | 6.2 | fence |
| Sydney | -33.87577, 151.23832 | 5.3 | retaining wall |
| Sydney | -33.95630, 151.24807 | 4.4 | fence |
| Melbourne | -37.87258, 144.60830 | 7.9 | railway |
| Melbourne | -37.86710, 144.82920 | 9.1 | fence |
| Melbourne | -37.84139, 144.93319 | 2.5 | fence |
| Melbourne | -37.78827, 144.94085 | 6.3 | tram line |
| Melbourne | -37.86231, 144.97316 | 9.7 | tram line |
| Melbourne | -37.86587, 145.02657 | 9.9 | tram line |
| Melbourne | -37.88978, 145.04205 | 6.0 | railway |
| Melbourne | -37.60787, 145.11353 | 8.4 | fence |
| Melbourne | -37.81842, 145.18853 | 6.9 | fence |
| Melbourne | -37.69898, 145.36441 | 1.9 | stream |

A loose join that crosses a track mostly starts from a mapped path whose end stands about 2 m from the track, and meets
a line about 3 to 4 m beyond it. So it is a path drawn up to the rails, joined to whatever lies across them. Some will be
crossings that are real and left unmapped, others not. I have looked at none of them on the imagery. These joins are the
bake's, older than this workstream, and I have changed nothing. Whether `join_loose` should refuse them too is a
question for the orchestrator.

### The walks the joins make shorter (a)

The orchestrator measured, on last round's outputs, from every place rule 1 touches to every node within 250 m before:
in Sydney 678,664 pairs, shorter by more than 30 m at 5,707 and by more than 100 m at 535, the most by 226 m (a walk of
237 m became 10). In Melbourne 1,628,382 pairs, 9,461 and 1,456, the most by 238 m. It looked at the six largest in
each city: each is a mapped path beside a drive with no mapped link between the two, and the join is the step across a
kerb, an aisle or a verge. It took them as true to the ground, the same inference the bake's loose joins make. The same
reader on this round's outputs:

| walks shorter after, `city4/p` → rule 1 alone | Sydney | Melbourne |
|---|---|---|
| pairs | 692,485 | 1,650,771 |
| shorter by more than 5 m; 15 m; 30 m | 26,882; 11,909; 5,578 | 44,386; 17,970; 9,685 |
| shorter by more than 60 m; 100 m | 1,576; 530 | 3,989; 1,482 |
| the most (the walk before) | 226.5 m (237 m), at −33.69331, 150.90379 | 238.5 m (248 m), at −37.58623, 144.90057 |

For each join, the walk between its two ends on the network as built, before the rule:

| | Sydney | Melbourne |
|---|---|---|
| joins (measured) | 1,098 (1,093) | 1,823 (1,816) |
| the join itself: median | 3.9 m | 4.2 m |
| the walk before: median; nine in ten within; most | 11.8 m; 95.6 m; 875.3 m | 10.5 m; 89.5 m; 776.7 m |
| walks before longer than 30 m; 100 m; 250 m | 327; 100; 14 | 475; 158; 30 |
| the longest | 875 m for 8.5 m, way 1060256455, −33.87437, 150.95446 | 777 m for 4.6 m, way 117488990, −38.15304, 145.11035 |

Of the joins not measured, 4 in Sydney and 6 in Melbourne join two ends that had no walk between them within 5 km
before. One in each city I could not match to its recorded walk.

### Rule 2's cost

Rule 2 has no guard, as decided. Its cost, measured by the orchestrator's reader from rule 1 alone to the fifth bakes,
from every place it touches:

| rule 1 alone → `city5/p` | Sydney | Melbourne |
|---|---|---|
| closed to walking | 86 links, 1.88 km | 187 links, 3.96 km |
| places measured from | 62 | 104 |
| new dead ends | 24, 0.9 km, median 28 m | 30, 1.2 km, median 35 m |
| places with a walk more than 30.5 m longer (new dead ends among them) | 39 (22) | 92 (25) |
| pieces cut from the main one | 4, 0.240 km | 2, 0.076 km |

The dead ends are paths that end at a car park. At Castle Hill (−33.73018, 151.00723) a walk of 94 m through a car park
becomes 433 m around it; the orchestrator gives it to M for its round on doors. Sydney's dead ends, places and pieces are last round's.
Melbourne has one place more, and two pieces fewer cut off: Haig Street's two pieces are now joined (below). From its
footpaths the walk to −37.82700, 144.95798, 240 m through the car park in rule 1 alone, is now 132 and 139 m longer,
by Clarendon Street. Last round it did not reach at all.

### The fifth bakes

From each new state, `paths.py tiles` at ca5f5fc, with a clean worktree, wrote the `p` tiles, stations.json and meta.json
into `web/public/<city>/city5`, a copy of city4 made with `cp -cR`. Melbourne ran first, both under `nice -n 15`.

| | Sydney | Melbourne |
|---|---|---|
| version (meta.json `v`) | d47993cb3b | 336fb7b6ef |
| time; peak memory | 11 min 50 s; 9.6 GB | 19 min 50 s; 16.3 GB |
| size on disk | 630 MB | 607 MB |
| links | 2,392,613 | 4,119,760 |
| `p` tiles that differ from city4's | 662 of 4,364 | 960 of 3,769 |

Every tile kind but `p` (`b`, `f`, `g`, `l`, `m`, `t`) is byte for byte city4's in both cities. So is every file but
meta.json and meta.json.gz: height.bin.gz, shore.bin.gz, places.json, shapes.json, trees.json and their `.gz`. The
bakes wrote stations.json and stations.json.gz again, and both are city4's byte for byte too.

Rule 1 in the bakes runs after rule 2:

| rule 1 in the fifth bakes | Sydney | Melbourne |
|---|---|---|
| sides judged | 2,138 | 3,960 |
| sides dropped, on ways | 1,456 on 1,031 | 2,902 on 1,937 |
| sides kept: a dead end without it; a longer walk; a stop | 335; 344; 3 | 453 (+1 given back beside one); 591 (+6 in the second pass); 7 |
| joins | 1,097 | 1,822 |
| joins refused for a track, water or a barrier (another laid instead) | 31 (6) | 34 (4) |
| taken out by the building test | 16 | 18 |

It judges a few sides fewer than it does alone, because rule 2 has closed them first: Seven Hills' Terminus Road
(437820057) among them.

**The cut-off joins.** In Sydney rule 2 cuts off no piece that is not a car park's own. In Melbourne it finds the six
pieces of last round's table, and three loose ends are joined, all Haig Street's. The north-west footpath's end joins at
11.6 m. The crossing at Haig Street's mouth joins at 18.0 m, and the south-east footpath's end, 1.1 m from it, at
17.0 m. These two run side by side to the same point on Clarendon Street's footpath. None of the three crosses a track,
water or a barrier: the joiner lays no join that does.

**The named places in `city5/p`:**

- **Seven Hills:** the lanes 246336197, 246336198, 1273680729, 1430526658 and 437820059, and Terminus Road 437820057,
  are no longer walked, and still ridden.
- **Harkeith Street** (674387756): side 3 is no longer walked.
- **The four stops whose nodes are no longer walked** stand at a marked end of a walked link nearby: Seven Hills' two
  stands 4.0 and 2.0 m from their old nodes, Warringah Mall's Green St 1.8 m, and the bus stop at −33.7652, 151.24966
  0.06 m, at its new key.

**The guard, city4 to city5, both rules.** The orchestrator's reader, from every place a closed link met the rest:

| `city4/p` → `city5/p` | Sydney | Melbourne |
|---|---|---|
| places measured from (all of them) | 3,926 | 7,124 |
| new dead ends | 24, 0.9 km, median 28 m, 0 over 100 m | 30, 1.2 km, median 35 m, 2 over 100 m |
| pairs | 700,699 | 1,662,987 |
| walks more than 30.5 m longer; 60 m; 100 m | 2,386 (0.34%); 2,189; 1,911 | 4,333 (0.26%); 3,790; 3,122 |
| not reached within 300 m more | 1,258 | 659 |
| the worst walk from each place: median, nine in ten within | 8.0 m, 21.0 m | 8.8 m, 22.0 m |
| places with a walk more than 30.5 m longer (new dead ends among them) | 59 (22) | 113 (25) |
| the same, leaving out the new dead ends at both ends of the walk | 26 of 3,902 | 78 of 7,091 |
| pieces cut from the main one | 4, 0.240 km | 2, 0.076 km |
| marked nodes with no walked link after | 4: Seven Hills' stands A and B, Warringah Mall's Green St, the bus stop above | 0 |
| closed to walking | 5,222 links, 107.20 km | 10,407 links, 183.39 km |
| main walking piece, km | 50,408.0 → 50,309.5 | 63,384.3 → 63,215.5 |

Rule 1 alone, in the first guard table, has no new dead end and no walk more than 30.5 m longer. So every dead end and
every longer walk here is rule 2's, alone or with rule 1's closures beside it. The four marked nodes are the four stops
above.

### What this changes for others

- **`p` tiles:** `city5` in both cities, from ca5f5fc. Nothing new in the format. Joins and cut links get new ids, as
  last round.
- **The layers:** osm_extract.py keeps a new `fence` layer, and every other layer is unchanged. A layers.pkl extracted
  before ca5f5fc has no `fence` layer. `no_walk` then reads only tracks and water, and says nothing. Extract the layers
  again before baking from another checkout.
- **The state:** `paths.py state` adds NOWALK. Melbourne's state is 278 MB.
- **R:** nothing new. **L:** nothing new.

### Open question for the orchestrator

1. **The bake's loose joins across a track, water or a barrier.** `join_loose` lays 1,375 such joins in Sydney (0.38%)
   and 1,579 in Melbourne (0.25%). Of them 448 and 861 cross a track, most from a mapped path that ends about 2 m short
   of the rails. Refuse them as rule 1's joins are refused, after a look at some on the imagery, or leave them?

The scripts are in the scratchpad, read only and run under `nice`: `n9/run9.py`, `n9/sum9.py`, `n9/show.py`,
`n9/post9.sh`, `n9/bake5.sh`, `n9/samefiles.py`, `n9/walks9.py`, `n9/loosetrack.py`, `n9/check5.py`, `n8/marks.py`,
and `n9/beside_check2.py` (the orchestrator's reader, copied). Nothing is packed, pinned, pushed or merged.

## 9 December 2026: loose joins across water refused, across tracks measured, a missing fence layer, and two islands (measured, not baked)

The orchestrator checked the fifth bakes and asked for three things, the first two small:

1. A missing `fence` layer must stop the bake, with a test.
2. The bake's own loose joins across a track, water or a barrier:
   - leave trams, light rail in a street, and the fences, walls, retaining walls, hedges and guard rails, and give the counts;
   - across heavy rail, metro and light rail in its own corridor, measure before anything changes. Sort each join into a
     mapped crossing within a few metres, an end on a structure, or the rest; for the rest, measure what refusing them
     would do;
   - across water, list every join, say whether a bridge or culvert carries a road or path there, and refuse those with none.
3. Find why footway nodes are joined to nothing at two counted places, by the Southern Cross Bridge's path in Melbourne and
   at Craigend Street in Sydney, and propose the mend.

It also asked what `no_walk` costs a bake in time and memory. Everything here was measured in scratch, under `nice`,
on the fifth bakes' states and on `city5`'s tiles. Nothing was baked into a city folder, packed, pinned, pushed or
merged.

The commits:

- 7693e00: a missing `fence` layer stops the state (1);
- ce0fbe8: no loose join across water without a bridge, culvert or pier near (2). It also splits `join_loose` into choosing
  the joins (`loose_joins`) and laying them, so that a scratch runner can record or filter the choice. That split changes
  nothing: the recording run laid 359,687 and 633,693 loose joins, the fifth bakes' counts.

This section is the commit after them. There are 240 tests and all pass.

### A missing fence layer stops the state (7693e00)

`paths.state` now begins by checking the layers. Where they have no `fence` layer, it stops with "the layers have no
fences, walls or ditches: delete osm/layers.pkl to extract them again", as bake.py says for signs. `bake.py` reaches the
network through `paths.bake`, which calls `state`, so a full bake stops there too. The test gives `state` layers without
the layer and checks the message.

ce0fbe8 adds a second guard of the same kind. A state made between ca5f5fc and ce0fbe8 has NOWALK but not WATERX (below),
and `build` stops on such a state with "the state has no WATERX, the bridges and culverts over water: make it again with
paths.py state". The fifth bakes' states are such states; the scratch runs here add WATERX to them from the layers.

### The bake's loose joins that cross a track, water or a barrier

`join_loose` joins a loose end to the nearest walked line within 10 m. In the fifth bakes it laid 359,687 such joins in
Sydney and 633,693 in Melbourne. Of them, 1,375 and 1,581 cross a track, water or a barrier on the ground. The joiner of
rule 1 refuses those; `join_loose` did not. They fall into three groups with no overlap:

| the loose joins that cross | Sydney | Melbourne |
|---|---|---|
| a railway or tram track | 448 | 861 |
| water, and no track | 104 | 42 |
| only a fence, wall, retaining wall, hedge or guard rail | 823 | 678 |

The full lists are in [loose-joins.md](loose-joins.md): every join across water, and a dozen of each kind across a track.

**Fences, walls, retaining walls, hedges and guard rails: left as they are.** The joins that cross only these
number 823 in Sydney and 678 in Melbourne. By what they cross (a join may cross more than one):

| crossed | Sydney | Melbourne |
|---|---|---|
| fence | 490 | 483 |
| retaining wall | 212 | 92 |
| wall | 78 | 107 |
| guard rail | 42 | 27 |
| hedge | 24 | 10 |

On the aerial tiles the orchestrator found these to be a house's path meeting the footpath, or steps. `join_loose`
lays them as before. Rule 1's joiner still refuses them.

#### Across water: refused unless a bridge, culvert or pier is near (ce0fbe8)

`water_crossings` collects what carries a road or path over water, from the layers:

- every road or path way tagged as a bridge that crosses a waterway's line, a drain or ditch, or a water area;
- every culvert (a waterway's line, drain or ditch in a tunnel) that a road or path way crosses;
- every pier, breakwater and quay (the `pier` layer).

That makes 7,358 in Sydney and 4,681 in Melbourne. The state keeps them as WATERX. `loose_joins` now lays a join across
water only where, at every point it crosses water, one of them lies within WATER_NEAR, 10 m. A refused join gets no
second choice, the same as a join refused for crossing a carriageway, so its end stays loose.

**The piers are my own reading.** The request named bridges and culverts. I added the piers after 13 of the joins that
would have been refused turned out to start on a pier or within 3 m of one.

| loose joins across water | Sydney | Melbourne |
|---|---|---|
| joins (crossings by kind: water's edge, stream, drain, ditch) | 104 (64, 29, 19, 2) | 42 (16, 24, 0, 2) |
| a bridge, culvert or pier within 5 m; 10 m; 15 m; 20 m | 47; 54; 57; 59 | 25; 34; 34; 34 |
| kept (within 10 m) | 54 | 34 |
| refused | 50 | 8 |
| refused: from steps that run into the water | 22 | 1 |
| refused: with an end inside a water area | 29 | 3 |
| refused: across a stream, drain or ditch only | 13 | 1 |
| refused: how far the nearest bridge, culvert or pier lies, median | 107 m | 61 m |

In Sydney 22 of the 50 refused joins start from steps that run down into the water and stop there, within 10 m of a
path on the shore. Of the 13 across a stream, drain or ditch only, six join a bush track or path on one bank to one on the
other, with nothing mapped to carry it. The other seven touch a street's footpath or crossing that the bake laid, and
these look wrong to refuse:

- four join the bake's own footpaths and crossings at a street corner where a mapped drain, stream or ditch comes close:
  Merlin and Hugh Terraces (−33.91420, 150.84107), Mitchell Street and Waters Road (−33.81875, 151.19665), and both
  sides of The Crescent (−34.03160, 151.03729);
- three join a path to such a footpath: at Minnamurra Drive, Denman Parade and Cassia Street.

At two of the seven a street or path crosses the creek's line on the ground within 6 m, with no culvert mapped:
Minnamurra Drive (0.1 m) and Mitchell Street (5.5 m). Melbourne has one such join, between two of Findon Road's
footpaths across a ditch (−37.63827, 145.03445). Melbourne's other seven cross a water area's edge:

- two paths at −37.82522, 144.97596 joined to a third;
- a pair of paths at −37.71208, 144.92932, joined each way;
- steps at −37.81322, 145.01531;
- a track and a path at −37.76626, 145.35680;
- a path and a footpath at −38.07216, 145.13803.

A join whose two ends are both the bake's own footpaths or crossings along a street could be let across a drain, stream
or ditch, since the street itself is the evidence that people pass. I have not changed this; it is open question 2.

**Its effect on the walking network.** The orchestrator's reader and my reach check, from `city5/p` to the same tiles
without the 50 and 8 joins (how this is measured is under "What refusing them would do" below):

| the water refusal, from city5 | Sydney | Melbourne |
|---|---|---|
| links closed | 52, 0.34 km | 8, 0.05 km |
| the model's walkers on them before | 81 people-km a weekday; 2 links at 1,000 or more | 12 people-km; none at 300 or more |
| pieces cut from the main one | 2, 0.349 km | 0 |
| stations' nodes (stations.json) and marked stops no longer on the main piece | 0 | 0 |
| new dead ends | 53, 1.4 km, median 12 m | 8, 0.2 km, median 15 m |
| places measured from | 87 | 14 |
| the worst walk from each, longer by: median | 18.8 m | 54.5 m |
| places with a walk over 100 m longer (not a new dead end) | 26 (6) | 6 (2) |
| the same, leaving out the new dead ends at both ends of the walk | 2 of 32 | 0 of 6 |

The two busiest links closed carry 1,521 walkers a weekday each in the model. They are joins from two flights of steps
that run into the harbour at Pyrmont (1270364016 and 1270364017, −33.86256, 151.19591) to the Pyrmont Park harbour
walkway. The model walks people down the steps, from their foot in the water 7.6 and 8.8 m to the walkway. The larger
piece cut, 0.343 km around −33.96081, 150.96569, hung on two paths (1339445599, 1339445603) joined each way across a
stream, 312 m from any crossing. In Sydney five more joins have a bridge, culvert or pier within 20 m but not 10, such
as the footways 38099898 and 38418249 across a stream at −34.07583, 150.80347, 20.5 m from a footbridge. In Melbourne
no join lies in that band.

#### Across a track: sorted and measured, nothing changed

The track crossed sorts the 448 joins in Sydney and the 861 in Melbourne first:

- **Tram tracks**, all of them: left alone.
- **Light rail in a street**, left alone. That means either `embedded=yes` (no line in either city is tagged so) or a
  carriageway or pedestrian street (class 7 or below, on the ground) running within 20° of the track, within 12 m of
  where the join crosses it. Of the 124 light rail crossings in Sydney, 26 have such a street within 4 m and 81 within
  12 m; I took 12 m, to keep the stops in a street's median that the orchestrator saw on the imagery. The 81 are on
  the Parramatta line (32), the CBD and South East line (35), the Inner West line (8, all on Hay Street in Haymarket,
  where it runs along the pedestrian street) and track with no name (6). The other 43 lie in an own corridor:
  Parramatta 14, CBD and South East 7, no name 22.
- **Everything else**: heavy rail, metro, and light rail in its own corridor. In Sydney that is 332 joins across rail,
  36 across light rail and 17 across the metro. In Melbourne it is 281 across rail and 2 across narrow gauge. These I
  sorted as asked:
  - **a mapped crossing within 5 m:** a `railway=crossing` or `railway=level_crossing` node within 5 m of where the join
    crosses the track, or a mapped way on the ground that crosses the same track there. The nodes are read from the PBF,
    since the layers do not keep them;
  - **an end on a structure:** either end's line is on a bridge or in a tunnel, or its way has a `layer` or `level` other
    than 0, or either end stands inside a `building=train_station` outline;
  - **the rest.**

| loose joins across a track | Sydney | Melbourne |
|---|---|---|
| tram | — | 578 |
| light rail in a street | 63 | — |
| a mapped crossing within 5 m (within 10 m) | 13 (20) | 10 (20) |
| an end on a structure | 187 | 109 |
| the rest | 185 (rail 158, light rail 26, metro 1) | 164 (rail 163, narrow gauge 1) |

**The structures need a second look.** The orchestrator's false join, platform to platform across the metro's tracks
at −33.92279, 151.06795, is in this group and not in "the rest". Its two paths (1181507799, 1181507803) are 8 m stubs
tagged `level=-1`, and a level counts as a structure. A `level` is counted within a building, though, so a platform in
a cutting is `level=-1` at the track's own height. I sorted the 187 and 109 again, against the `layer` of the track crossed:

| "an end on a structure", by what makes it one | Sydney | Melbourne |
|---|---|---|
| a bridge or tunnel on an end's line | 5 | 2 |
| an end's way with a layer other than the track's | 72 | 51 |
| inside a station building's outline (and none of the above) | 18 | 11 |
| a level alone, or a layer equal to the track's | 92 (52 below the ground, 35 above, 5 other) | 45 (38 below, 7 above) |

The last row holds the doubtful ones. In Melbourne most of them join two footways tagged `layer=-1` and `level=-1`
across a track at `layer=-1`, as at a station in a trench. One pair is named "Platform 2" and "Platform 3"
(−37.82658, 145.05845). The angle does not tell them apart from a subway under the tracks. In 129 of the 137, an end's
way meets the track at 60° or more, because a platform's stub ends square to the track, just as a subway's gap does.
A dozen of each city's are in loose-joins.md. So I measured three refusals:

- **C**, the rest;
- **E**, the rest and the level-only joins below the ground: every `level` on their ends negative, as on a platform in a
  cutting (52 in Sydney, 38 in Melbourne);
- **D**, the rest and every level-only join.

**What refusing them would do.** I first ran the bake from the fifth bakes' states with the joins refused. But M's
model held the machine at a load of 100 to 150, at nice 5 and 10. My runs went to nice 20, because zsh adds 5 to a
background job, and they moved at about 1% of a core a worker. So I measured instead on `city5/p` itself. A refused
join's links are taken out of the tiles as they are read: every link the bake laid itself whose two ends lie on the
join's line from its loose end to the point it joined, within 0.16 m. The links taken out measure within 11 m of the
joins' own length in every case: in Sydney's C, 1,715.8 m against 1,709.5 m. That leaves the far line split where the
join met it, and any knock-on effect on later steps is missed. Melbourne's bake with the water refusal did finish
(B, 95 min). From city5 to B, the orchestrator's reader and my reach check agree with the filtered measure on:

- the pieces cut;
- the stations' nodes and marked stops;
- the new dead ends: 8, 0.2 km, median 15 m.

The real run measures from 12 places, not 14, because it does not split the far line. Its walks lengthen a little
less: 129 pairs over 30.5 m against 174, and a median worst of 31.9 m against 54.5 m. So the walk figures below lean
long. Each is measured from the tiles with the water refusal, the same way, to the tiles with each refusal added:

| Sydney | C: the rest | E: and level-only below | D: and every level-only |
|---|---|---|---|
| joins refused | 185 | 237 | 277 |
| links closed | 185, 1.38 km | 237, 1.77 km | 279, 2.05 km |
| the model's walkers on them before: people-km a weekday; links at 1,000 or more | 189; 8 | 214; 8 | 234; 8 |
| pieces cut from the main one | 2, 0.015 km | 5, 0.058 km | 7, 1.038 km |
| stations' nodes (stations.json) no longer on the main piece | 0 | 0 | 2 |
| marked stations and stops no longer on the main piece | 0 | 0 | 2 stations |
| new dead ends | 185, 1.3 km, median 6 m | 237, 1.7 km, median 6 m | 279, 2.0 km, median 6 m |
| pairs of nodes: walks over 30.5 m longer; not reached within 300 m more | 12,720 of 60,225; 554 | 16,149 of 73,787; 2,035 | 18,753 of 86,161; 2,779 |
| places measured from; the worst walk from each, longer by: median, nine in ten within | 266; 64.2 m, 120.6 m | 330; 65.2 m, 145.0 m | 390; 64.2 m, 180.4 m |
| places with a walk over 100 m longer | 45 | 65 | 82 |
| the same, leaving out the new dead ends at both ends | 8 of 75 | 11 of 87 | 14 of 104 |

| Melbourne | C: the rest | E: and level-only below | D: and every level-only |
|---|---|---|---|
| joins refused | 164 | 202 | 209 |
| links closed | 164, 1.13 km | 202, 1.42 km | 209, 1.46 km |
| the model's walkers on them before: people-km a weekday; links at 1,000 or more | 124; 3 | 143; 3 | 146; 3 |
| pieces cut from the main one | 3, 0.166 km | the same | the same |
| stations' nodes (stations.json) no longer on the main piece | 0 | 0 | 0 |
| marked stations and stops no longer on the main piece | a station's, a stop | the same | the same |
| new dead ends | 163, 2.3 km, median 10 m | 200, 2.9 km, median 10 m | 207, 3.2 km, median 10 m |
| pairs of nodes: walks over 30.5 m longer; not reached within 300 m more | 12,459 of 48,463; 609 | 13,397 of 56,131; 609 | 13,614 of 57,848; 609 |
| places measured from; the worst walk from each, longer by: median, nine in ten within | 227; 98.8 m, 259.2 m | 271; 93.8 m, 258.5 m | 279; 96.5 m, 244.9 m |
| places with a walk over 100 m longer | 108 | 118 | 126 |
| the same, leaving out the new dead ends at both ends | 17 of 45 | 18 of 52 | 18 of 53 |

**D is too much.** The level-only joins above the ground are mostly footbridges and concourses whose paths carry
`level=1` and no bridge tag. Refusing them cuts 0.967 km of 156 links from the main piece at Central (−33.88387,
151.20741), through two `level=1` footways over the tracks (1116723935 to 1116723947, and 1116723955 to 1541145898).
It also takes two stations' nodes off the main piece. Station 216010's is at −33.83681, 150.99233, on a `level=1`
footway (995149920). Station 275020's is at −33.74570, 150.67158, on `level=0;1` (221320595).

**E adds little to C.** In Sydney it cuts three more short pieces:

- 18 m of 7 links at −33.71214, 150.31199, where a `level=-1;0` footway (1088715804) meets steps (842310637) across the
  tracks;
- two 12 m platform stubs at `level=-1` in the cutting at −33.90730, 151.18083 (1206769699, 1206769700).

In Melbourne it cuts nothing more. It refuses the orchestrator's false metro join, and Melbourne's pairs of platforms
in a trench.

**What C costs.** In Sydney, C takes two links of 10 m and 4 m from the main piece at −33.90120, 151.18527. They are
footways 1206043090 to 1206043092, joined across the tracks in a chain. In Melbourne it cuts three pieces:

- 99 m of 10 links at −37.84935, 145.01221, with a stop's node (−37.84932, 145.01249). That piece reached the rest only
  by two joins between two stops' stubs, 6.2 m across the tracks (nodes 2273616497 and 4113380572);
- 54 m and 13 m at −37.84129, 145.26766, with Bayswater station's marked node (−37.84174, 145.26812). These reached
  the rest only by joins from two footways (1460772493, 1485871753) across the tracks and a retaining wall to the
  Ringwood–Belgrave Rail Trail.

Both places want a look on the imagery before C is laid.

The busiest links C closes carry 1,521 walkers a weekday each in the model, and each lies within 64 m of a station's
node, as the orchestrator expected. In Sydney there are eight:

- one at Pendle Hill (−33.80109, 150.95596);
- one at Westmead (−33.80845, 150.98785);
- two at Wentworthville (−33.80703, 150.97224);
- three at Penrith (−33.75014, 150.69648);
- one 42 m from Central's Chalmers Street stop (−33.88399, 151.20793).

In Melbourne there are three, at Blackburn (−37.82007, 145.15012). From a place that is not a new dead end, the worst
walk C lengthens is 459.8 m longer in Sydney (−33.92817, 151.15391). In Melbourne two places at Bayswater are not
reached at all, and the next worst is 438.2 m longer (−37.85027, 144.88514).

### The two islands (3)

M's two places are pieces of the walking network with no link to the rest. Each piece's links join one another, but no
edge goes in or out. Both are in city4 and city5 alike. Neither is a car park or a join's doing: each piece is the bake's
own footpaths and crossings, laid where the tags of the street they belong to say nothing.

**Craigend Street, Sydney.** The counted place is "Craigend Road, South side, between Nimrod Street and Surry Street"
(−33.876462, 151.223381). The island is the footpaths and crossings of Royston Street (−33.87659, 151.22297): 40 nodes,
52 links, 0.35 km, a short street whose only way out is onto Craigend Street. There Craigend Street is a `primary_link`
(790232278, `layer=1` over William Street's tunnel) with no sidewalk tag. The bake infers a footpath beside streets of
classes 2 to 5 but not beside links. A link's edge is walked only where a tag says so, and none does. So nothing is walked
along Craigend Street's south side, the side the City of Sydney counts. Royston Street's footpaths turn its corners and
meet only each other. The piece has no loose end for `join_loose` to join. The mapped sidewalk on Craigend Street's
north side (1463837184) passes 11 m away across the carriageway, and the main piece's nearest node is 38 m off.

**Southern Cross Bridge, Melbourne.** The counted path is the Bourke Street Footbridge's ramp (−37.817752, 144.950348),
which is on the main piece. The island beside it is the footpaths and crossings of Bourke Street's last 45 m
(−37.81789, 144.95046): 21 nodes, 29 links, 0.11 km. There Bourke Street ends under the footbridge, at Wurundjeri Way
(trunk, `foot=no`, `sidewalk=no`). That stretch is mapped in four short pieces (780439481, 1274774679, 1499827775,
1499827776, 9 to 14 m, two of them `covered=yes`) with no sidewalk tag. The piece before them is tagged
`sidewalk:left=separate` and `sidewalk:right=no`, and its mapped sidewalk ends about 14 m short of them. So the bake
infers footpaths on both sides of the four pieces, and they close into a ring with crossings. Of its three loose ends, one has
the main piece within 18 m (14.6 m), but that join would cross Wurundjeri Way's carriageway, which the joiner refuses.
The other two have nothing within 18 m at their height; the footbridge above is 6.5 m higher.

**The mends I propose.** Neither is made here.

1. **Footpaths beside a link a street opens onto.** Lay an inferred footpath beside a link of classes 2 to 5 with no
   sidewalk tag where a street, lane or pedestrian way meets it between its ends, as beside a street of its class. That
   is 45 links (5.8 km) in Sydney and 60 (5.6 km) in Melbourne. Craigend Street is one: Surrey Lane, Royston Street
   (twice) and Nimrod Street meet it between its ends. It would give the counted south side its footpath and join
   Royston Street to Nimrod and Surrey Streets.
2. **Carry a street's sidewalk tags into its untagged pieces.** An untagged piece of a street takes the sidewalk tags of
   the next piece of the same name and class. On Bourke Street the four pieces would then have no footpath on the left
   (`separate`) and a walked edge on the right (`no`) where not covered, as on the piece before, and the ring would not
   be laid. This touches up to 1,755 pieces (199 km) in Sydney and 2,655 (233 km) in Melbourne. Where a mapped sidewalk
   already runs beside them it changes nothing, so it would change much less. I have not measured how much.

Extending the cut-off join (`join_cut_off`, 18 m) to every piece off the main one would not mend Bourke Street, as above.
Craigend Street has no loose end for it.

**How often.** In city5, outside the main piece, are 3,929 pieces (1,167 km) in Sydney and 4,479 (1,185 km) in
Melbourne.
Most of them (3,001 and 2,806) are made mostly of mapped paths. Pieces of 10 nodes or more made mostly of the bake's own
lines number 159 (234 km) in Sydney and 484 (564 km) in Melbourne. The largest in Melbourne, 392 km, is the Bellarine
Peninsula's towns, cut off where their roads leave the map; it is left out below. By the two causes above:

| pieces of the bake's own lines off the main one, 10 nodes or more | Sydney | Melbourne |
|---|---|---|
| beside a link with no sidewalk tag (cause 1) | 5 | 9 |
| beside an untagged piece of a street tagged `separate` or `no` (cause 2) | 3 | 12 |
| with a loose end within 18 m of the main piece | 29 | 65 |
| with no loose end at all | 71 | 346 |

A piece may fall under more than one row. The pieces with no loose end are mostly small, a median 11 or 12 nodes and
about 0.1 km: 8.6 km in Sydney and 24.2 km in Melbourne. I looked at the ways around seven in Melbourne. Each lies in
a street with mapped sidewalks or paths beside it. Six of the streets carry no sidewalk tag: Fitzgerald Road, Australis
Drive, Main Road, Liberty Parade, Roseleigh Boulevard and Community Hub. Moorna Drive is tagged `sidewalk=both`. The one
I opened, on Australis Drive, is 92 m of the bake's footpaths, crossings and short joining paths. It rings a junction of
short pieces of the street, 16 m from the main piece, and the mapped sidewalks pass beside it. I have not traced why
these rings form, and neither mend touches them.

### What `no_walk` costs a bake (4)

`no_walk` costs a bake about 70 MB and a few seconds. Melbourne's 16.3 GB, the `tiles` step's peak memory footprint,
does not come from it.

| | Sydney | Melbourne |
|---|---|---|
| in the state, made from the layers: NOWALK; WATERX | 41,434 lines, under 0.1 s; 7,358, 1.6 s | 73,702 lines, 0.6 s; 4,681, 0.4 s |
| in the state's pickle | 9.0 MB; 0.7 MB | 10.8 MB; 0.4 MB |
| in memory, unpickled, with their search trees | 43 MB + 7 MB | 60 MB + 9 MB |
| the fifth bake's peak memory footprint, for scale | 9.6 GB | 16.3 GB |

The memory was measured in a fresh process that loaded only NOWALK and WATERX and built their two trees. For the time,
Melbourne ran twice side by side from the same state at ce0fbe8, once as it stands (B) and once with NOWALK and WATERX
emptied (N), under the same load. Their logs agree to within a few seconds through every step that reads NOWALK:

| step, seconds | B | N |
|---|---|---|
| the loose joins chosen (the water and crossing checks) | 84.4 | 79.9 |
| the cut-off joins (rule 2) | 43.1 | 43.1 |
| rule 1 | 38.9 | 39.1 |
| everything to the end of rule 1 | 757.3 | 748.2 |

Steps that never read NOWALK differ by up to 4 s between the two runs, so the 4.5 s in the loose joins is close to
noise. After rule 1, nothing reads NOWALK. I stopped N there, because the machine's load (110 to 150) held the tile
step's workers to about 1% of a core each. Comparing the two runs' whole peaks would have measured only that noise.
B ran to the end in 95 min. Its peak memory footprint was 17.8 GB, against the fifth bake's 16.3 GB. But B ran beside
three other runs of mine for part of that time, and its runner keeps a record of every loose join, so the difference
is not `no_walk`'s.

### What this changes for others

- **`p` tiles:** nothing baked. A bake from ce0fbe8 differs from city5 by the water joins refused above: 50 in
  Sydney and 8 in Melbourne. Melbourne's, run in scratch (B), shows this. Its `loose ends joined` is 633,685, 8 fewer
  than city5's, and 13 links differ by tile and id. Those are the eight joins and the lines they had split.
- **The state:** `paths.py state` adds WATERX beside NOWALK, and stops on layers with no `fence` layer. A state made
  before ce0fbe8 stops the build, saying to make it again. The fifth bakes' states are such states.
- **The layers:** unchanged.
- **M:** the two islands are explained above. No mend is made, so both stay islands in any bake from this branch.
- **R, L:** nothing new.

### Open questions for the orchestrator

1. **Across a track:** refuse C (the rest), or E (the rest and the level-only joins below the ground)? D, every
   level-only join, cuts Central's footbridges and two stations' nodes. E adds the false metro join and Melbourne's
   platforms in a trench, for three short pieces more in Sydney. Either way, two places want a look on the imagery
   first: Bayswater (−37.84174, 145.26812) and the stop at −37.84932, 145.01249, which C cuts off the main piece.
2. **Across water:**
   - I let a pier, breakwater or quay carry a join across water, as a bridge does. Keep that?
   - Let a join between two of the bake's own footpaths or crossings along a street cross a drain, stream or ditch?
     That is four in Sydney and one in Melbourne.
   - WATER_NEAR: 10 m, or 20 m, which keeps five more in Sydney (none in Melbourne)?
3. **The islands:** build mend 1 (footpaths beside a link that streets open onto), mend 2 (a street's sidewalk tags
   carried into its untagged pieces), both, or neither for now? Neither is measured beyond the counts above.

The scripts are in the scratchpad, read only and run under `nice`. They are all in `n10/`: `osmx.py`, `run10.py`,
`classify10.py`, `sort10.py`, `refine10.py`, `along10.py`, `reach10.py`, `filt.py`, `beside_filter.py` (the
orchestrator's reader with the filter), `reach_filter.py`, `survey.py`, `island.py`, `gen_doc.py` and `runpair.sh`.
The segments of each refusal are `segW-<city>.pkl`, `segWC-`, `segWE-` and `segWD-`. Nothing is packed, pinned, pushed
or merged.

## 9 December 2026: the track joins on the aerial, the creek rule, both island mends measured, and ids that stay with their piece (nothing baked)

The orchestrator read round 10 and asked for five things:

1. Across heavy rail, take out of C's "rest" the joins on a road's bridge and those over a track in a tunnel, a cutting or
   on a layer below; refuse the level-only joins below ground with the rest (E); keep any join whose refusal would cut a
   station's, stop's or wharf's marked node off the main piece. Then look at thirty of what is still refused in each
   city, drawn at random, and the ten busiest, on the aerial tiles. If nine in ten cannot be crossed, the refusal goes
   into the bake; if fewer, say what separates them.
2. Across water: piers, quays and breakwaters count like bridges, and the distance stays 10 m. A join between the
   bake's own street footpaths may cross a drain or creek where a carriageway crosses that water within 10 m.
3. Measure both island mends across each city before either is built into a bake.
4. Find why 2,366 links in Sydney and 5,538 in Melbourne kept their key while it named another piece, and make an id
   name the same piece from one bake to the next or be new. Say which rule took Cranbourne Station's bus way off the
   walking network on the fifth bakes, and whether it should have.
5. The sixth bakes wait for the orchestrator's word.

The commits:

- 09a7474: a link's id is made from the piece itself (4);
- 4d512aa: the bake's own street lines may cross a creek that a street crosses (2), and the two island mends, each
  behind a flag that is off (`LINK_FOOT`, `CARRY_SIDEWALK`) (3).

There are 244 tests and all pass. Six runs of the bake were made from the fifth bakes' states, one with no mend
(`base`) and one with each mend (`m1`, `m2`) in each city. They ran into the scratchpad at nice 10. Nothing was
baked into a city folder, packed, pinned, pushed or merged. In Sydney each run took about 14 min and peaked at 11.2 GB.
In Melbourne each took about 21 min.

### An id that stays with its piece (09a7474)

A link's id was a hash of its source, and the source counted the piece's place along its line. A join that cut a line
added a piece before the rest, so every later piece's count went up by one. The key then passed to the next piece
along. The id is now `piece_id(src, line)`: a CRC-32 of the source, both ends in plan on the 1/16 m grid, and the
length in sixteenths. An id therefore names one piece, cut in one place, or a new piece. Every id changes once,
between city5 and a sixth bake. A clash within a tile is salted as before: 14 in Sydney and 26 in Melbourne.

The runs test it on real tiles. A mend adds or removes pieces across the city, as joins do. Each mend's tiles were set
against the base's, by tile and id:

| ids in both runs | Sydney m1 | Sydney m2 | Melbourne m1 | Melbourne m2 |
|---|---|---|---|---|
| in both | 2,392,037 | 2,349,410 | 4,118,964 | 4,071,627 |
| ends at other points | 0 | 13 | 0 | 2 |
| how far that end moved | | 0.06 m (12), 0.25 m (1) | | 0.06 m, 0.19 m |
| at the same points with other node keys | 0 | 0 | 0 | 0 |
| length differs | 0 | 0 | 0 | 0 |

The fifteen are the same piece: the same source, cut at the same place, with the same length. Each has one end
attached to a node a grid step or four away, because a footpath that ran past that end was taken out. No id names
another piece.

### Cranbourne Station's bus way: rule 1, rightly

Picture: `/private/tmp/claude-501/s/061021500201/scratchpad/n11/cranbourne.png`, 60 m across. The bus way is orange,
the zebra's footway cyan, other paths blue, and buildings outlined in white.

Way 1296971783 is a 21.5 m piece of the bus loop beside the station: `service`, `oneway=yes`, `motor_vehicle=no`.
Rule 1 tests a service way every 2 m. At each point it looks for a mapped path running beside it, from 3 m inside the
kerb to 9 m beyond. At 7 of the 11 points the footway 742042656 runs along the loop's outer kerb; at the other 4 it is
the cycleway 313055417. That makes 100% against the 75% the rule asks. The walk check then found walks at most 21.0 m
longer without the loop's edge, within the 30 m allowed. So the edge stopped being walked.

The footway 998102814 that round 9's table named runs across the loop at the zebra, not beside it. It is joined to the
loop's nodes by the 1.0 m and 0.9 m joins, so the crossing stands. That table said "not a candidate: a building
between". It was made before cedec11 narrowed the building test to a line from the way's edge to the path that runs
2.5 m or more inside a building. The station's canopies stand 5.7 to 7.7 m off, and no probe line runs through them.
The edge 28_-32:725638322 and the three short edges beside it are pieces of the same loop. People cross a bus loop;
they do not walk along it. The rule did what it should.

### Joins across heavy rail (1)

**What the tests take out of C's "rest"** (185 joins in Sydney, 164 in Melbourne):

| | Sydney | Melbourne |
|---|---|---|
| kept: on a road's bridge (the crossing point within a bridge carriageway's width) | 0 | 4 (Macaulay ×2; the stop at −37.84932, 145.01249 ×2) |
| kept: the track in a cutting | 2 | 5 (Oberon Avenue; Moorabbin; Bayswater ×2; Chelsea) |
| kept: the track on a layer below the ends | 3 (one also in a cutting) | 1 (Chelsea, also in a cutting) |
| kept in all | 4 | 9 |
| still refused: the rest | 181 | 155 |
| still refused: level-only below the ground (E) | 53 | 38 |
| still refused in all | 234 | 193 |

The cutting and lower-layer tests apply to "the rest" only, the joins on the ground. On the level-only joins below the
ground they kept platforms in trenches: 30 of the 38 in Melbourne, along the Frankston line. Those are refused with
the rest, as asked.

**Stations.** None of the 234 or 193 still refused would cut a station's, stop's or wharf's marked node off the main
piece. Bayswater and the stop at −37.84932, 145.01249 are among the joins the tests keep. Over C as a whole, before
the tests, the station rule puts back 3 joins for those 2 marked nodes in Melbourne.

**The walkers on them.** These figures are M's model on the fifth bakes (`bake17-city5`), and they correct round 10
(below). The still-refused joins carry 248,522 walker-crossings a weekday in Sydney and 181,541 in Melbourne. The
busiest are at Blacktown (17,215) and Hornsby (15,592 and 11,584) in Sydney, and at Footscray (18,088) and South
Yarra (13,439) in Melbourne. All of these are false joins.

**What the pictures show.** One picture per place shows the aerial tile 36 m across, plain beside drawn. The join is
red, the tracks yellow, and the end ways thick cyan. Mapped paths are blue on the ground, magenta on a bridge, and
green in a tunnel or below ground. A place is the refused joins whose middles lie within 4 m of one another. The ten
busiest (B) and thirty at random (R, seed 11) are drawn from the still refused. The joins the tests keep are drawn as
well (K). Sydney's tiles are NSW's at zoom 21. Melbourne's are Vicmap's at zoom 20, and some predate the level crossing
removals (Ringwood East, Union).

| cannot be crossed, of those looked at | Sydney | Melbourne |
|---|---|---|
| the ten busiest | 9 | 9 |
| thirty at random | 24 (5 can, 1 unclear) | 25 (3 can, 2 rail yards) |
| together | 33 of 40 | 34 of 40 (36 if the yards count, where the public cannot go) |

That is fewer than nine in ten at random in both cities. By the orchestrator's rule, the refusal does not go into the
bake as specified. Here is what separates the crossable ones:

- **A concourse over the tracks whose paths carry no bridge or level tag**: Penrith (twice), Allawah and Pendle Hill
  in the random set. Parramatta Light Rail's precinct (B8) is the same case. Every one has the join's middle inside a
  building outline. Measured over the whole set, that test takes 12 joins in Sydney (13,320 walkers a weekday) and 2
  in Melbourne (2,117). On the sample it took 5 crossable places and no uncrossable one.
- **A street's own level crossing**: Melbourne R3, where Puffing Billy's line crosses a road, joins the street's crossing
  to its own footpath, 1.4 m. The test "both ends are the bake's own street lines (`f`, `x`, `j`, `c`)" takes 5 joins in
  Melbourne (345 walkers) and none in Sydney. On the sample it took only R3.
- **A road deck the bridge test misses by a metre or two**: Melbourne R14 (a crossing and a tram stop on the deck) and
  K1 (Oberon Avenue, kept only by "a cutting"; 0.6 m outside the carriageway). Widening the test by a footpath's width
  would take both.
- **A subway the map lacks**: Tarneit (Melbourne B3 and R22). Entrances stand in line on both sides of the tracks with
  no bridge between them. I found no source that says how Tarneit's platforms connect; the sources found describe
  West Tarneit, a different station, which has an underpass. This is for the map to mend.
- **Light rail at grade** (Sydney R24, between a stop's two platforms, with a marked crossing at the stop's end).
  "Light rail" alone does not separate them: of the five light-rail places looked at, two can be crossed, two cannot,
  and one is unclear.
- **Yards**: two walkways across tracks in Melbourne's workshops and stabling yards (R15, R28), with no walkers. The
  15 joins in Melbourne's yards, sidings and spurs carry none either. They are harmless to refuse.

With the building test and the street's-own test, the sample left reads:

- Sydney: 33 of 35 cannot be crossed (94%). R24 can, and R4 is unclear.
- Melbourne: 34 of 39 cannot be crossed (87%), or 36 of 39 (92%) if the yards count. Tarneit twice and R14 can be
  crossed. With the bridge test widened, 36 of 38 (95%).

**What the structure tests keep is mostly false.** Of the 11 places the round-11 tests keep, 8 cannot be crossed:

- Platforms stand in the same cutting or trench as the tracks: Harris Park and Rooty Hill (twice) in Sydney; Moorabbin,
  Bayswater (twice) and Chelsea in Melbourne. The track carries `cutting=yes` or `layer=-1` along a whole way that
  includes its station.
- Macaulay's platforms lie under CityLink, so the crossing point is "within a bridge carriageway" seen from above.

The three that can be crossed are:

- Westmead's concourse, which the building test takes too;
- Oberon Avenue's road over the cutting, which the widened bridge test takes;
- the tram stops on the bridge at −37.84932, 145.01249.

So I would drop the cutting and lower-layer tests. The bridge test could ask that neither end is `covered=yes`, which
keeps the deck and refuses Macaulay. Each of those is a change I have not made; see the open questions.

The places, with each picture's path:

**Sydney** (pictures: `/private/tmp/claude-501/s/061021500201/scratchpad/n11/look-sydney/<place>.png`)

| place | at | joins, m | walkers a weekday | refused as, or kept by | verdict |
|---|---|---|---|---|---|
| B1 | -33.76884, 150.90770 | 1, 7.1 | 17,215 | the rest | cannot: street to platform across a track (Blacktown) |
| B2 | -33.70320, 151.09817 | 1, 7.2 | 15,592 | level below | cannot: bus bay to platform (Hornsby) |
| B3 | -33.70324, 151.09836 | 2, 6.9 | 11,584 | level below | cannot: platform to platform (Hornsby) |
| B4 | -33.95222, 151.13700 | 1, 6.0 | 7,795 | the rest | cannot: street to platform across the rails (Rockdale) |
| B5 | -33.86393, 151.04482 | 1, 8.5 | 6,086 | the rest | cannot: across the tracks and a siding (Lidcombe) |
| B6 | -33.81723, 151.00466 | 2, 5.9 | 6,086 | the rest | cannot: platform to platform; a subway 7 m off (Parramatta) |
| B7 | -33.86378, 151.04491 | 2, 6.5 | 5,512 | the rest | cannot: platform to platform (Lidcombe) |
| B8 | -33.81552, 151.00514 | 1, 8.1 | 4,521 | the rest | CAN: light rail stop in a paved precinct, inside a building outline |
| B9 | -33.87164, 151.09477 | 1, 6.1 | 4,303 | the rest | cannot: platform to platform |
| B10 | -33.89378, 151.22187 | 1, 9.1 | 4,303 | the rest | cannot, probably: light rail platform to the track |
| R1 | -33.80115, 150.95631 | 1, 8.7 | 0 | the rest | cannot |
| R2 | -33.90725, 151.18081 | 2, 7.2 | 0 | level below | cannot: under the footbridge |
| R3 | -33.70231, 151.09861 | 2, 7.2 | 0 | level below | cannot |
| R4 | -33.87090, 151.19246 | 1, 9.7 | 0 | level below | unclear: light rail, steps to a stop |
| R5 | -33.75014, 150.69648 | 2, 8.0 | 0 | the rest | CAN: Penrith's concourse spans the tracks |
| R6 | -33.83618, 151.01689 | 1, 4.7 | 537 | the rest | cannot |
| R7 | -33.67911, 150.86033 | 1, 7.6 | 593 | the rest | cannot: to a stop on the track |
| R8 | -33.75017, 150.69665 | 1, 7.6 | 0 | the rest | CAN: Penrith's concourse |
| R9 | -33.81735, 151.00529 | 2, 6.7 | 0 | the rest | cannot |
| R10 | -33.90741, 151.18086 | 1, 5.6 | 0 | level below | cannot, probably |
| R11 | -33.71212, 150.33083 | 1, 8.1 | 1,764 | level below | cannot |
| R12 | -33.91389, 151.15340 | 2, 7.2 | 0 | level below | cannot |
| R13 | -33.97095, 151.08098 | 1, 5.5 | 66 | the rest | cannot: footpath to platform across a track |
| R14 | -33.96968, 151.11454 | 2, 5.5 | 1,075 | the rest | CAN, probably: on Allawah's concourse |
| R15 | -33.74616, 150.90025 | 1, 5.5 | 1,854 | the rest | cannot: platform to street, under a footbridge |
| R16 | -33.87177, 151.09466 | 2, 6.9 | 2,895 | the rest | cannot |
| R17 | -33.84948, 151.03276 | 1, 8.6 | 0 | level below | cannot: street to platform |
| R18 | -33.91093, 151.14043 | 1, 8.7 | 0 | level below | cannot: platform to bank |
| R19 | -33.91485, 151.16636 | 1, 8.7 | 839 | the rest | cannot: across two tracks (Sydenham) |
| R20 | -33.89498, 150.93877 | 1, 8.2 | 3,359 | the rest | cannot: to a stop on the track (Cabramatta) |
| R21 | -33.83077, 151.08706 | 1, 9.0 | 2,496 | the rest | cannot: platform to platform (Rhodes) |
| R22 | -33.83073, 151.08686 | 1, 6.9 | 2,496 | the rest | cannot: street to platform (Rhodes) |
| R23 | -33.87191, 151.09455 | 2, 6.0 | 2,895 | the rest | cannot: platform to platform (Strathfield) |
| R24 | -33.79458, 151.04102 | 2, 9.9 | 0 | the rest | CAN: light rail at grade between a stop's platforms; a marked crossing at the stop's end |
| R25 | -33.96984, 151.11428 | 1, 9.7 | 0 | the rest | cannot: kerb to platform (Allawah) |
| R26 | -33.80109, 150.95596 | 2, 6.9 | 1,187 | the rest | CAN: on Pendle Hill's concourse |
| R27 | -33.97258, 150.89295 | 1, 7.4 | 73 | the rest | cannot: platform to platform (Glenfield) |
| R28 | -33.90502, 151.13907 | 1, 5.6 | 0 | level below | cannot: light rail in a cutting, platform to the track |
| R29 | -33.79966, 151.08697 | 2, 7.2 | 0 | level below | cannot: platform to platform (Denistone) |
| R30 | -33.89220, 151.19807 | 2, 6.9 | 311 | level below | cannot: platform to platform (Redfern) |
| K1 | -33.82348, 151.00743 | 1, 7.5 | – | a cutting | cannot: platform to platform in the cutting (Harris Park) |
| K2 | -33.80845, 150.98785 | 1, 7.1 | – | a cutting+a layer below | CAN: on Westmead's concourse |
| K3 | -33.77156, 150.84492 | 1, 7.0 | – | a layer below | cannot: platform to platform (Rooty Hill) |
| K4 | -33.77167, 150.84454 | 1, 7.1 | – | a layer below | cannot: platform to platform (Rooty Hill) |

**Melbourne** (pictures: `/private/tmp/claude-501/s/061021500201/scratchpad/n11/look-melbourne/<place>.png`)

| place | at | joins, m | walkers a weekday | refused as, or kept by | verdict |
|---|---|---|---|---|---|
| B1 | -37.80147, 144.90199 | 2, 8.8 | 18,088 | the rest | cannot: platform to platform (Footscray) |
| B2 | -37.83858, 144.99243 | 1, 6.9 | 13,439 | the rest | cannot: platform to platform (South Yarra) |
| B3 | -37.83230, 144.69568 | 2, 7.6 | 11,584 | the rest | CAN, probably: a subway the map lacks (Tarneit: entrances in line either side, no bridge) |
| B4 | -37.83857, 144.99228 | 2, 6.6 | 9,985 | the rest | cannot: platform to platform (South Yarra) |
| B5 | -37.70084, 144.77373 | 1, 6.5 | 6,086 | the rest | cannot: verge into the station across a track; the footbridge 3 m off (Watergardens) |
| B6 | -37.76887, 145.04541 | 2, 7.2 | 5,246 | the rest | cannot: platform to a stop on the track |
| B7 | -37.91118, 145.10242 | 1, 7.3 | 4,521 | the rest | cannot: verge to platform across a track (Huntingdale) |
| B8 | -37.91106, 145.10260 | 1, 9.3 | 4,521 | the rest | cannot: platform to a path across two tracks (Huntingdale) |
| B9 | -37.90484, 145.00266 | 1, 9.0 | 2,755 | the rest | cannot: a stop on the track to the far platform |
| B10 | -37.84951, 144.98987 | 1, 6.9 | 2,496 | the rest | cannot: platform to platform |
| R1 | -37.86400, 144.89449 | 2, 6.4 | 70 | the rest | cannot: platform to the tracks |
| R2 | -37.81203, 145.24902 | 2, 7.8 | 0 | level below | cannot: platforms in a trench (the picture predates the lowering) |
| R3 | -37.91481, 145.37001 | 1, 1.4 | 2 | the rest | CAN: a road's level crossing, the street's crossing to its own footpath |
| R4 | -37.98319, 145.06611 | 2, 7.0 | 0 | the rest | cannot: platform to platform in a trench |
| R5 | -38.06557, 145.12012 | 2, 8.2 | 0 | level below | cannot: platform to platform in a trench |
| R6 | -37.71463, 144.96052 | 2, 6.6 | 66 | the rest | cannot: platform to a stop on the track |
| R7 | -37.72607, 145.06909 | 1, 8.4 | 0 | the rest | cannot: across a track to a stop on the other |
| R8 | -37.85603, 145.01917 | 2, 7.0 | 19 | the rest | cannot: platform to platform |
| R9 | -37.82757, 145.00759 | 2, 5.9 | 0 | the rest | cannot: platform to platform (Burnley) |
| R10 | -37.91715, 145.03710 | 2, 7.0 | 688 | level below | cannot: platforms in a cutting (Moorabbin) |
| R11 | -38.05351, 145.11674 | 1, 7.3 | 688 | level below | cannot: platforms in a trench |
| R12 | -37.82191, 145.10202 | 2, 7.9 | 0 | level below | cannot: platforms in a trench (the picture shows the works) |
| R13 | -37.84418, 145.07552 | 1, 8.9 | 63 | the rest | cannot: street footpath to platform across the track |
| R14 | -37.82125, 145.02419 | 2, 3.9 | 0 | the rest | CAN: on a road bridge, just outside the carriageway's width |
| R15 | -37.85027, 144.88512 | 1, 4.0 | 0 | the rest | yard: a paved workshop yard, rails set in it |
| R16 | -37.92656, 144.98925 | 2, 7.5 | 0 | the rest | cannot: platform to platform |
| R17 | -37.81881, 145.21411 | 1, 7.4 | 1,023 | level below | cannot: platforms in a trench |
| R18 | -37.82297, 145.10047 | 2, 7.5 | 0 | level below | cannot: platforms in a trench (works) |
| R19 | -37.71791, 144.92148 | 1, 6.4 | 361 | the rest | cannot: platform to platform |
| R20 | -38.03660, 145.10763 | 2, 8.2 | 882 | level below | cannot: platforms in a trench |
| R21 | -37.68031, 145.01431 | 2, 8.4 | 1,130 | the rest | cannot: platform to platform |
| R22 | -37.83206, 144.69391 | 2, 7.6 | 8 | the rest | CAN, probably: Tarneit's subway, which the map lacks |
| R23 | -37.84932, 145.04171 | 2, 6.0 | 0 | the rest | cannot: platform to a stop on the far track |
| R24 | -37.86891, 145.06291 | 1, 7.6 | 0 | the rest | cannot: platform to platform |
| R25 | -37.87595, 144.99524 | 1, 7.2 | 1,764 | the rest | cannot: platform to platform beside the footbridge |
| R26 | -37.82656, 145.05845 | 2, 6.2 | 0 | level below | cannot: platforms in a cutting (Camberwell) |
| R27 | -38.03634, 145.10748 | 1, 8.0 | 104 | level below | cannot: platforms in a trench |
| R28 | -37.84775, 144.87968 | 1, 4.5 | 0 | the rest | yard: walkways in a stabling yard |
| R29 | -37.80750, 144.94209 | 1, 6.9 | 0 | level below | cannot: platform to platform (North Melbourne) |
| R30 | -38.02732, 145.10217 | 2, 7.2 | 0 | the rest | cannot: platform to platform |
| K1 | -37.82479, 145.05393 | 1, 5.2 | – | a cutting | CAN: on the road over the cutting |
| K2 | -37.93443, 145.03678 | 1, 7.7 | – | a cutting | cannot: platforms in a cutting (Moorabbin) |
| K3 | -37.84177, 145.26800 | 1, 9.0 | – | a cutting | cannot: car park to platform (Bayswater) |
| K4 | -37.84142, 145.26767 | 1, 8.3 | – | a cutting | cannot: footpath to platform (Bayswater) |
| K5 | -37.79497, 144.93605 | 1, 5.0 | – | on a road bridge | cannot: platform to platform under CityLink (Macaulay) |
| K6 | -37.84935, 145.01249 | 1, 6.2 | – | on a road bridge | CAN: tram stops in a junction on the road bridge |
| K7 | -38.05325, 145.11668 | 1, 8.5 | – | a cutting+a layer below | cannot: platform to a stop on the track, in a trench (Chelsea) |

`sep-<city>.json` holds the tests counted over the whole set and set against these verdicts.

### Across water (2)

Piers, quays and breakwaters already counted like bridges (ce0fbe8), and the distance stays 10 m. The new rule is in
4d512aa: where both ends of a join are the bake's own street lines (`f`, `c`, `x`, `j`) and the water is a stream,
drain or ditch, the join may cross where a carriageway (not in a tunnel) crosses that water within 10 m. The bake
counts these as `loose joins across a creek where a street crosses it`: 1 in Sydney and 0 in Melbourne.

The rule does not take back all eight that round 10 thought wrong to refuse:

- The three that join a path to a street's footpath (Minnamurra Drive, Denman Parade, Cassia Street) are outside the
  rule, since one end is a mapped path. They stay refused.
- Of the five whose two ends are the bake's own, one comes back: Mitchell Street and Waters Road (−33.81875, 151.19665).
- The other four cross a water line that no carriageway crosses anywhere in the map: Merlin and Hugh Terraces, both
  sides of The Crescent, and Findon Road's ditch. The line stops short of the street, as a creek does where it goes
  into a culvert, or runs beside the street. If the orchestrator wants them, the rule could also accept water whose
  mapped line ends within 10 m of a carriageway, or a join between the two sides of one street.

The 22 steps that run into the harbour stay refused.

### The two island mends, measured (3)

Mend 1 (`LINK_FOOT`) lays footpaths beside a link with no sidewalk tag that a street opens onto: a non-link way of
classes 2 to 7 shares one of its inner vertices. Mend 2 (`CARRY_SIDEWALK`) walks from an untagged piece of a named
street, through pieces of the same name and class within 60 m, to the nearest piece with sidewalk tags. It carries
that piece's `no` and `separate` across, turned to the untagged piece's direction (a `yes` changes nothing, as an
untagged piece gets footpaths anyway).

| | Sydney m1 | Sydney m2 | Melbourne m1 | Melbourne m2 |
|---|---|---|---|---|
| ways the mend acts on (the bake's log) | 56 links, 6.4 km | 2,798 pieces, 311 km | 87 links, 7.4 km | 3,761 pieces, 315 km |
| ways that gain a footpath; that lose all theirs | 42; 0 | 4; 1,487 | 80; 0 | 6; 1,615 |
| footpath km more; less | 4.6; 0.2 | 8.3; 192.8 | 9.0; 0.4 | 5.5; 146.2 |
| ways whose edge is walked now; no longer | 0; 2 | 973; 1 | 0; 4 | 823; 1 |
| the base's pieces off the main one joined to it | 6, 7.98 km | 39, 117.0 km | 4, 1.12 km | 37, 13.6 km |
| the base's pieces off the main one gone | 0 | 23, 1.07 km | 0 | 46, 1.55 km |
| pieces off the main one that were not before | 1, 0.09 km | 40, 5.9 km | 7, 0.28 km | 49, 5.9 km |
| marked stations, stops and wharves left with no walked link | 0 | 150 | 1 | 97 |
| new dead ends | 1, 0.0 km | 317, 11.0 km | 4, 0.0 km | 300, 7.8 km |
| node pairs whose walk is over 30.5 m longer | 49 of 47,390 (0.10%) | 23,452 of 421,141 (5.6%) | 402 of 117,847 (0.34%) | 35,571 of 589,460 (6.0%) |
| not reached within 300 m more | 0 | 3,353 | 190 | 5,508 |
| pairs whose walk is over 15 m shorter | 1,858 | 3,534 | 2,422 | 3,999 |

The last five rows are the orchestrator's reader, from the base's tiles to the mend's. A "piece off the main one" is
counted by my own reading of the tiles, which treats walking links as both ways.

**Craigend Street and Bourke Street's end.** Each of M's two pieces was found in each run, node by node (within 0.6 m):

- Craigend Street (Sydney, 40 nodes, 346 m off the main piece in the base): mend 1 joins it. 34 of its nodes are on
  the main piece; the other 6 are gone where the footpaths beside the link were laid. Mend 2 leaves it off.
- Bourke Street's end, by the Southern Cross Bridge's path (Melbourne, 21 nodes, 107 m off): mend 1 leaves it off.
  Mend 2 removes it: none of its 21 nodes is left, because the bake's footpaths on that untagged piece of a street
  tagged `separate` are no longer laid.

**Mend 1** joins Craigend Street and five other pieces in Sydney. The largest is 6.7 km, 91 nodes. Its cost is small,
with one exception:

- In Sydney the worst walk is 50 m longer, at −33.94944, 151.10260. Walks grow over 30 m longer from 3 places.
- In Melbourne, at the airport (−37.67527, 144.85198), 4 places can no longer reach nodes they reached within 50 m:
  190 pairs. A link there was walked on its edge. With footpaths beside it, the edge is not walked, and the new
  footpaths are not joined to the rest. That is also where most of Melbourne's 7 new small islands are.
- Other places are 59 m and 56 m longer, at −37.81680, 144.85081 and −38.15249, 145.13248.

**Mend 2 as built does more harm than good.** It removes Bourke Street's island, and it joins large pieces of mapped
path in Sydney, to the riding edges it now walks. But it takes the bake's footpaths off 1,487 and 1,615 ways where the
separately mapped sidewalk does not continue along the untagged piece. It also leaves 150 and 97 marked stops with no
walked link, and lengthens one walk in seventeen by over 30 m. A narrower mend 2 would carry only `separate`, and only
where a mapped path does run beside the untagged piece. That is a rule-1-like test I have not built.

**Ten places at random for each mend**, drawn from the ways each mend changes (mend 1: the ways that gain a footpath;
mend 2: the ways that lose all theirs). Each gives the place, the way, its name, its class, the footpath metres before
and after, and whether any piece other than the main one lies within 15 m of the way, before and after. These are
listed in `isl-sydney.json` and `isl-melbourne.json`:

- Sydney, mend 1:
  - −33.84935, 150.87688, Cowpasture Road's link (spelled "Cowpastrue" in the map), 0 → 76 m;
  - −34.02768, 150.84165, a secondary link, 0 → 24 m;
  - −33.91573, 150.90965, a primary link, 0 → 109 m;
  - −33.93289, 151.18601, a tertiary link, 0 → 58 m, beside a 50 m piece off the main one, before and after;
  - −33.86990, 151.21803, Sir John Young Crescent, 0 → 118 m, beside pieces of 119 m and 314 m off the main one,
    before and after;
  - −33.96327, 151.24639, Anzac Parade's link, 0 → 130 m;
  - −33.86447, 151.09371, the Concord Road off-ramp, 0 → 48 m;
  - −33.85063, 150.89605, a tertiary link, 0 → 25 m;
  - −33.86393, 151.20471, a tertiary link, 0 → 44 m;
  - −33.74343, 151.04728, a secondary link, 0 → 24 m.
- Sydney, mend 2:
  - −33.92495, 151.22764, Gardeners Road, 7 → 0 m;
  - −33.69677, 150.88739, Boundary Road, 22 → 0 m;
  - −33.76170, 151.24993, Darmour Avenue, 148 → 0 m;
  - −33.76957, 151.29033, Adams Street, 2 → 0 m;
  - −33.82881, 151.22164, Belgrave Street, 115 → 0 m;
  - −33.95855, 151.03900, Weenamana Place, 116 → 0 m;
  - −33.81471, 151.15367, Centennial Avenue, 29 → 0 m;
  - −33.93290, 151.11004, Bexley Road, 4 → 0 m;
  - −33.82636, 151.20548, Ernest Street, 19 → 0 m;
  - −33.81951, 151.02196, James Ruse Drive, 25 → 0 m.
- Melbourne, mend 1:
  - −37.89722, 144.72800, Boardwalk Boulevard, 0 → 5 m;
  - −37.83202, 144.67369, a secondary link, 0 → 171 m, which leaves pieces of 48 m and 11 m off the main one;
  - −37.80164, 144.91453, a primary link, 0 → 50 m;
  - −37.81824, 144.68115, a tertiary link, 0 → 53 m;
  - −37.79898, 144.89253, Barkly Street, 0 → 2 m;
  - −37.94940, 145.04593, the Nepean Highway's link, 0 → 37 m;
  - −37.99086, 145.19824, a secondary link, 0 → 109 m;
  - −37.71738, 144.69993, a tertiary link, 0 → 31 m;
  - −38.12081, 145.34573, a tertiary link, 0 → 45 m, which leaves a 4 m piece off the main one;
  - −37.71970, 144.71875, a tertiary link, 0 → 68 m.
- Melbourne, mend 2:
  - −37.81260, 144.94327, Dudley Street, 19 → 0 m;
  - −37.72691, 145.05091, Kingsbury Drive, 21 → 0 m;
  - −37.81342, 144.97384, Collins Street, 12 → 0 m;
  - −37.80146, 144.87918, Sunshine Road, 3 → 0 m;
  - −37.80547, 144.94409, Miller Street, 8 → 0 m;
  - −38.10309, 145.37741, Smiths Lane, 10 → 0 m;
  - −37.88696, 144.60905, Greens Road, 20 → 0 m;
  - −37.85448, 145.05244, Burke Road, 7 → 0 m;
  - −37.80412, 144.89891, Buckley Street, 16 → 0 m;
  - −37.77934, 145.02614, Ravenscourt Place, 3 → 0 m.

The reader's full output is in `read-m1-<city>.txt` and `read-m2-<city>.txt`, with the dead ends and the worst walks
listed place by place.

### A correction to round 10

Round 10's "model's walkers" figures came from city5's own `w` column. Those are the bake's representative defaults,
not M's model. The affected figures are:

- the people-km on the water joins refused;
- "the two busiest links closed carry 1,521 walkers a weekday each";
- the people-km and links at 1,000 or more in the C, E and D tables;
- "the busiest links C closes carry 1,521 walkers".

This round's figures come from M's model on the fifth bakes (`bake17-city5/p`, the same geometry as city5).

### What this changes for others

- **`p` tiles:** nothing baked. A bake from 4d512aa with both flags off differs from one from ce0fbe8 in two ways.
  Every link's id is new (once). One loose join comes back in Sydney (Mitchell Street and Waters Road) and none in
  Melbourne. A sixth bake must be compared to city5 by place, not by id. The reader's match by tile and id will find
  almost nothing in common.
- **M:** ids now stay with their piece, so a key from one bake names the same piece in the next or is absent. Craigend
  Street joins the main piece only with mend 1; Bourke Street's end leaves only with mend 2.
- **R, L:** nothing new.
- **The state:** unchanged since ce0fbe8; a state made before it still stops the build.

### Open questions for the orchestrator

1. **Across a track:** refuse the rest and E, but first take out:
   - joins whose middle lies inside a building outline (concourses);
   - joins whose two ends are the bake's own street lines (a street's level crossing);
   - joins within a bridge carriageway's width plus 3 m, with neither end `covered=yes`;

   and drop the cutting and lower-layer tests? That leaves 94% of Sydney's sample uncrossable, and 92 to 95% of
   Melbourne's. It needs the building outlines in the state (they are there, `BLD`). Tarneit's subway is for the map.
2. **Across water:** let a creek line that ends within 10 m of a carriageway count as crossed by it (four joins)?
3. **The islands:** build mend 1 into the sixth bake, with the airport's case as a known cost? Mend 2 as built should
   not go in. A narrower one would carry only `separate`, and only where a mapped path runs beside the untagged piece.
   I could build and measure it next.
4. **The sixth bakes:** `p` only, as `city6`, from a state made afresh, Melbourne first, when the orchestrator says so.
   With which flags?

The scripts are in the scratchpad's `n11/`, read only and run under `nice`:

- `run11.py` and `run.sh`: the runs, with the flags from the environment;
- `osmx.py` (in `n10/`): now with cutting and embankment;
- `rail11.py`, `busy11.py`, `sheets11.py`, `look11.py`, `sep11.py` and `table11.py`: the rail joins;
- `isl11.py`, `idcheck11.py` and `cranb11.py`: the mends, the ids and Cranbourne.

Nothing is packed, pinned, pushed or merged.

## 9 December 2026: one piece drawn twice (measured, nothing baked)

M counted twins on the fifth bakes. These are pairs of nodes joined by two walking links at exactly one cost. There are
168,642 such pairs in Melbourne and 59,608 in Sydney. Of those, 135,052 and 45,386 are the same piece drawn twice:
lines within 5 cm, 1 to 6 m long. The orchestrator asked three things:

- which steps of the bake lay the second line;
- how many twins there are, by pair of kinds;
- what dropping the less particular twin would change: links and kilometres, ids, nodes and marks, the riding bit and
  stations' nodes.

M's model orders such a tie by kind and then by key. This round measures only.

How it was counted:

- **From city5's `p` tiles.** Walking links whose two ends have the same two node keys, and whose lines in plan lie within
  5 cm of each other (Hausdorff distance).
- **The steps.** A run of the bake from 41da9ac had both mends off and used the fifth bakes' states. It stopped after
  `finish` and wrote no tiles. It found the same twins with each link's source: 53,179 node pairs in Sydney, against
  city5's 53,185, and 158,715 in Melbourne, against 158,716. Sydney's run took 13 min (peak 11.5 GB) and Melbourne's
  19 min (peak 18.4 GB), at nice 10, into the scratchpad.

M counted by cost and this count is by line, so it finds more: twins whose lengths differ by millimetres cost
differently by that much. Of the pairs more than 5 cm apart, most are a street's two riding edges tapered into the same two
junction nodes (11,043 of Sydney's 15,060). Those are two pieces, and are left
alone.

### How many, by pair of kinds (city5)

| kinds | Sydney | Melbourne |
|---|---|---|
| crossing + footpath | 15,118 | 69,976 |
| crossing + path | 5,122 | 25,253 |
| crossing + street | 10,159 | 23,174 |
| footpath + street | 7,961 | 24,590 |
| footpath + path | 6,654 | 10,847 |
| path + path | 3,033 | 9,092 |
| crossing + shared | 3,084 | 9,006 |
| path + street | 3,096 | 8,074 |
| footpath + footpath | 6,166 | 7,268 |
| crossing + crossing | 3,807 | 4,253 |
| shared + street | 1,014 | 1,873 |
| street + street | 898 | 1,329 |
| track, steps, mall, lane, and footpath + shared | 1,261 | 766 |
| **pairs of links** | **67,373** | **195,501** |
| node pairs | 53,185 | 158,716 |
| of which three or more links | 6,690 | 17,736 |

These are pairs of links. A node pair with three twins counts three times. Half the twins are 1.25 m or shorter in
Sydney and 1.5 m in Melbourne; nine in ten are 5.25 m or 5.5 m or shorter. 1,541 and 3,886 are longer than 6 m, and 60
and 267 longer than 10 m.

### Which steps lay the second line

Each twin dropped below is named by the two sources of its pair. The kept twin is the one of the more particular kind
(M's `KIND_ORDER`), then the one with the least id.

| steps | Sydney links (km) | Melbourne links (km) | median length |
|---|---|---|---|
| 1. a crossing laid along a mapped way (j + w, x + w) | 24,041 (66.5) | 102,215 (361.8) | 2.1 m, 3.6 m |
| 2. a connector to a riding edge (k with j, w, k) | 15,340 (17.1) | 39,902 (36.6) | 0.6 to 1.2 m |
| 3. two loose ends joined to each other (l + l) | 13,152 (47.5) | 22,305 (73.9) | 3.6 m, 3.4 m |
| 4. the street's own lines at kerbs and corners | 4,818 (4.2) | 9,215 (8.3) | 0.2 to 1 m |
| 5. a mapped way along the bake's footpath (f + w) | 2,786 (3.4) | 3,250 (4.4) | 0.7 m, 0.8 m |
| other | 1 | 1 | |

1. **The junction step's crossing over a mapped way.** `lay_streets` (`paths.py`, lines 717 to 724) lays a crossing
   from kerb to kerb at each crossing the junction step found on a street. It leaves one out only where `CROSS_DIR`
   holds the point, and `CROSS_DIR` (`bake.py`, lines 129 to 131) holds only the nodes of ways tagged
   `footway=crossing`. Where any other mapped way crosses the street at that crossing, both lines are laid. The ways
   under these crossings are:

   | the way under the crossing | Sydney | Melbourne |
   |---|---|---|
   | a sidewalk mapped on across a side street (`footway=sidewalk`) | 12,454 | 66,173 |
   | a plain footway | 4,917 | 24,981 |
   | a cycleway, with a crossing tag or without | 5,939 | 8,419 |
   | a path | 240 | 1,281 |
   | `footway=crossing` | 62 | 703 |

   In the `footway=crossing` cases the guard missed, perhaps because its point, rounded to 0.25 m, is not the way's own
   node; I did not look further. `node_crossings` then cuts both lines wherever riding edges and footpaths cross them, so every piece
   across the street is there twice. An implied crossing (x) does the same over 315 and 513 mapped ways.
2. **The connector from a mapped way to a street's riding edges.** Where a mapped way shares a vertex with a street
   between its junctions, `paths.py` (lines 1268 to 1287) lays a `street` link from that vertex to the riding edge on
   each side. Where the way runs on across that edge, the connector lies along the way itself (k + w: 6,123 in Sydney,
   17,190 in Melbourne). It also lies along any junction crossing there (j + k: 9,054 and 22,498).
   `node_crossings` has already joined the way to the edge where they cross. Two ways that share the vertex lay two
   connectors (k + k: 124 and 162).
3. **Two loose ends joined to each other.** `join_loose` joins each loose end to the nearest walking line within reach.
   Where two loose ends lie within reach of each other, each is joined to the other's end, so the same piece is laid
   once from each end. All 12,997 and 22,013 l + l twins start from two different loose ends. Another 155 and 292 are a
   join laid along a line already there: a footpath, a crossing or a mapped way.
4. **The street's own lines.** A crossing starts on the footpath a few centimetres to a metre from where the footpath
   was cut (f + x: 1,415 and 2,393). Other cases:
   - a corner laid where two footpaths already meet (c + f: 795 and 1,440);
   - two streets' footpaths overlapping at a junction (f + f: 645 and 1,281);
   - a walked riding edge under an implied crossing (r + x: 756 and 514);
   - two junction crossings in one place (j + j: 192 and 1,928).

   All are short except a corner along a walked riding edge (c + r: 5.3 m).
5. **A mapped way along the bake's footpath.** Where rule 1 keeps the bake's footpath, a mapped way that meets it at a
   shallow angle, or ends on it, shares a short piece with it. Among these, 788 in Sydney and 651 in Melbourne are
   `footway=crossing`. OpenStreetMap also draws two ways on one line 53 and 51 times. The longest twins are of that kind
   (322 m in Melbourne), or are two streets' footpaths lying on each other (86 m in Sydney, 65 m in Melbourne).

### What dropping the less particular twin would change

| | Sydney | Melbourne |
|---|---|---|
| walking links (city5) | 2,017,281 (51,470 km) | 3,515,087 (64,396 km) |
| links dropped | 60,138 (3.0%) | 176,888 (5.0%) |
| kilometres dropped | 138.7 (0.27%) | 485.0 (0.75%) |
| kept links whose id changes | none (at most the 14 salted) | none (at most the 26 salted) |
| nodes lost | none | none |
| node marks only on a dropped twin | none | none |
| dropped twins ending at a node in `stations.json` (the node stays) | 26 | 116 |
| riding becomes pushing | 7,155 (17.9 km) | 12,469 (37.7 km) |
| riding lost altogether | 1 | 1 (0.3 km) |
| a direction lost | 33 | 31 |
| a mapped way's piece dropped for a line the bake laid | 24,705 (61.6 km) | 103,635 (360.6 km) |
| lit only on the dropped twin | 1,337 | 1,493 |
| sealed only on the dropped twin | 373 | 237 |
| the crossing's kind differs | 84 (37 keep the lesser) | 346 (181 keep the lesser) |
| the bridge or tunnel bit differs | 3 | 1 |

A kept link keeps its id, because an id is made from the link's own source and line. The only exception is a salted
id whose clash partner is dropped. Each dropped twin's two nodes stay as the kept twin's ends, so no node and no mark
is lost. `stations.json` is unchanged.

The riding bit is what a plain drop would harm. On these pieces the kept twin is a crossing that riders walk across
(bit 7, the push), and the dropped twin is ridden:

| kept, dropped | Sydney | Melbourne |
|---|---|---|
| a junction crossing over a mapped shared path | 3,050 (7.8 km) | 8,947 (31.9 km) |
| over a mapped cycleway crossing | 1,631 (7.1 km) | 531 (2.1 km) |
| over a connector | 1,121 (1.4 km) | 1,929 (2.3 km) |
| an implied crossing over a walked riding edge | 754 | 513 |
| a corner over a walked riding edge | 207 | 178 |
| other | 392 | 371 |

M's riding graph keeps the cheaper twin, so today riders ride the shared path: 0.8 of its length. After a plain drop
they would walk their bicycles across at 4.0 of its length, five times dearer, at 3,050 and 8,947 places where a shared
path crosses a street. The direction lost is two one-way twins running opposite ways (30 and 26), or a one-way twin kept
over a two-way one.

For walkers nothing moves where the twins tie. M's rule already gives the walkers to the twin the drop would keep,
because the kind order is the same. Where the costs differ by millimetres, the cheaper twin carries today; after the
drop the kept twin carries at that small difference. M's `carried_by` would find no twins.

The drop loses nothing but the second line if it carries the dropped twin's facts onto the kept one:

- riding without the push, if either twin has it;
- both directions, if either twin is two-way or the two run opposite ways;
- the higher of `mapped`, lit and sealed;
- the higher kind of crossing;
- the mapped way's width.

The cost of carrying the riding is small. On those metres riders cost 1.0, a crossing's preference, in place of a
shared path's 0.8.

The natural place is one pass at the end of `finish`, tile by tile, before `push_gaps`. `push_gaps` should then see
the riding bit carried, not the twin it replaced. Mending each step at its source would leave steps 4 and 5. It would
also need its own guard for each:

- `CROSS_DIR` from every walking way across a street. This would make the piece across a side street a footpath and
  lose the junction step's kind of crossing.
- A connector only to an edge the way does not cross.
- One join for two loose ends that choose each other.

### What this changes for others

- **`p` tiles:** nothing baked.
- **M:** the twins are named and counted. A sixth bake with the pass would leave none, and `carried_by` would rest.
- **R, L:** nothing.

### Open question for the orchestrator

5. **The twins:** drop the less particular twin at the end of `finish`, with its riding, direction, `mapped`, lit,
   sealed, kind of crossing and width carried over, into the sixth bake? A plain drop would make riders push across
   3,050 and 8,947 shared-path crossings. Questions 1 to 4 of the round before stay open.

The scripts are in the scratchpad's `n12/`:

- `run12.py` and `run.sh`: the run to `finish` with every twin's source;
- `dup12.py` and `tot12.py`: city5's twins and totals;
- `ana12b.py`: the drop by step, written to `drop-<city>.json`;
- `dump12.py`: the links at a twin.

Nothing is packed, pinned, pushed or merged.

## 9 December 2026: pieces off the main one, why each stays apart, and a mend (measured, nothing baked)

M's table lists every walking piece off the main one on the fifth bakes: 743 in Sydney and 722 in Melbourne. The
orchestrator asked, for every piece of 1 km or more within 25 m of the main piece, why the bake leaves it apart and
what would join it. The answer for each piece is in the notes folder: `network-N-pieces-city5.md` and `.json`.

### Which pieces

I counted afresh from city5's tiles, measuring line to line. M's table measures node to node, so its distances run a
little longer.

| | Sydney | Melbourne |
|---|---:|---:|
| walking network, km | 51,476.3 | 64,400.6 |
| the main piece, km | 50,309.5 | 63,215.5 |
| pieces | 3,930 | 4,480 |
| pieces of 1 km or more | 167 | 129 |
| … within 25 m of the main piece | 66 (248.1 km) | 54 (160.2 km) |

### Why the bake leaves them apart

| why | Sydney | Melbourne |
|---|---:|---:|
| a loose end lies 10 to 25 m from the main piece, beyond the joiner's 10 m | 35 (90.2 km) | 28 (74.9 km) |
| no loose end within 10 m: the piece runs beside the main one | 13 (35.2 km) | 16 (47.9 km) |
| a mapped way the bake does not walk joins them | 8 (26.5 km) | 5 (17.0 km) |
| lines cross or touch with no node | 5 (88.3 km) | 2 (5.0 km) |
| one over the other | 3 (4.6 km) | 2 (14.0 km) |
| a loose end within 10 m refused by the joiner (a primary road between) | 1 (1.4 km) | — |
| other | 1 (1.9 km) | 1 (1.4 km) |

**Beyond the joiner's reach.** `loose_joins` joins a loose end to the nearest walking line within LOOSE (10 m). These
pieces have their loose end 10 to 25 m away. Examples:

- a park path 11.3 m across grass from a street's footpath (Sydney, 7.5 km);
- a track ending at the Great Western Highway, 13 m from the footpath on its far side (Sydney, 13.3 km);
- roundabouts, where the side road's footpath stops 12 to 24 m short of the other arms' (Melbourne, 7.8 km).

**No loose end near.** The joiner joins only from loose ends. These pieces come close to the main one along a line,
not at an end:

- a street's edges 3 m from a parallel path (Melbourne, 11.3 km);
- a street's edges tapering into a roundabout's middle, where they meet only one another (Sydney, 6.7 km).

**A mapped way the bake does not walk.** The piece and the main one are joined in OSM by a way that `facts` leaves
unwalked: a trunk road, a driveway or parking aisle, or a street tagged `access=private`.

**Lines that cross with no node.** At a bridge's end, a street's edges on the deck and the next street's edges on the
ground cross. `node_crossings` cuts lines only where they stand at one level, so they cross unnoded. Most of Sydney's
88 km is this one defect: it cuts off the western shore of Pittwater (74.5 km) at the McCarrs Creek Road bridge, and
Chullora (7.0 km) at a roundabout's bridge.

**One over the other.** A path passes over or under a street, 2.6 to 6.4 m apart, and nothing joins them.

### The four pieces the orchestrator named

- **Chullora** (7.0 km, 1 m in M's table): the bridge-end defect above. The mend cuts both lines where they cross and
  joins them (0.0 m).
- **Fishermans Bend** (9.1 km, 1 m): the port's container yards plus the footpaths the bake lays beside a flyover
  tagged `foot=no`. The yards' ways are mostly service roads with no access tag. Two thirds of the piece lies within 8 m of ways
  closed to walkers, so the mend leaves it apart. If it were joined, the join would be at 0 m, on the ground, from a
  footpath to a crossing.
- **Denham Court** (9.7 km, 18 m): a service road's edges, 16.8 m south of the footpath at a roundabout. Among the
  mapped ways that join them is a motorway's, which the bake does not walk. The mend joins them; the join crosses no
  street.
- **Macquarie Links** (17.3 km, 235 m): beyond 25 m, so not in this set. It is a gated estate. Within 900 m of it
  lie 33 residential ways tagged `access=private`, with 15 footways and 13 service ways tagged private. Its piece is
  the bake's own footpaths beside its private streets (see the finding below).

### The mend: `join_apart` (flag JOIN_APART, off)

`join_apart` runs at the end of `build`, after the beside step. It builds the walking graph afresh, because the beside
step drops lines. For each piece off the main one, it looks for the shortest join from any point of the piece's lines
to any point of the main piece's lines within APART_REACH (25 m). Any kind of line counts, not only a loose end, and
not only `joiner`'s kinds.

A join is refused if it would:

- cross or touch a carriageway of class 5 or less. It may not even end on a street's middle line: a track or a
  street's edges can end on a highway's middle, and `crosses` misses that. On the first run this let through five
  joins across trunk roads, two of them across the Great Western Highway.
- run JOIN_GRAZE (2.5 m) or more through a building;
- cross a track, water or a barrier on the ground;
- join two levels, unless the two lines stand within APART_STEP (0.5 m) of one height where it meets them. That
  allows the bridge-end case and refuses a path under a road.

Lines that touch (within SNAP) are cut where they meet. The join is laid as a path of source `a` (13), and both lines
are split where it meets them.

A piece is left apart if half its length or more lies within APART_CLOSED_NEAR (8 m) of ways closed to walkers
(`access` no or private without `foot` yes, or `foot` no or private). That catches an estate behind its gate or a
port's yards. The reach is 8 m, not 5 m, because the bake lays its footpaths 5 to 7 m from a street's middle. A
piece under APART_MIN (1 km) is reported but not joined.

### What it joins

| pieces of 1 km or more within 25 m | Sydney | Melbourne |
|---|---:|---:|
| in all | 67 (250.7 km) | 55 (161.2 km) |
| joined | **49 (187.7 km)** | **44 (123.3 km)** |
| refused | 13 (50.4 km) | 9 (27.7 km) |
| left apart as closed | 5 (12.7 km) | 2 (10.2 km) |
| the joins, total metres | 587.8 | 510.9 |
| … median and longest, m | 11.5, 24.4 | 11.2, 23.2 |
| … where the lines touch, under 10 m, over 10 m | 3, 14, 32 | 2, 15, 27 |

The mend counts 67 and 55 pieces, where my table above counts 66 and 54. It measures from every link's line, and its
run comes from the n9 state rather than from city5's tiles, so the lengths differ by a few metres.

The joins by the kinds they join (piece to main):

- **Sydney:** street to footpath 16, street to street 5, footpath to footpath 4, path to path 4, other 20.
- **Melbourne:** footpath to footpath 9, street to street 8, street to footpath 5, street to shared path 5, other 17.

One join in Sydney meets two decks, 2.35 m apart at one height. Every other join is on the ground.

**Refused.** These counts are by what every shorter join would cross, and a piece may count under more than one:

- **Sydney:**
  - a carriageway, 8 (class 1: 5, class 4: 1, class 5: 2);
  - a fence, 3;
  - a stream, 1;
  - two levels, 1;
  - a building, 1.
- **Melbourne:**
  - a carriageway, 3 (class 1: 2, class 4: 1);
  - rail, 2;
  - two levels, 2;
  - a wall, 1;
  - a building, 1.

Seven of the refused pieces lie across a trunk road: five in Sydney (one of them the Blue Mountains track, 13.3 km)
and two in Melbourne.

**Closed:**

- **Sydney:** a gated estate (6.1 km); a bridge tagged `access=no` (1.9 km); a road tagged `access=no` (1.9 km);
  two car park decks (1.5 km); three closed unclassified streets at Mascot (1.3 km).
- **Melbourne:** Fishermans Bend (9.1 km); private residential streets (1.1 km).

**The networks after the mend**, counted again from the run's written tiles:

| | Sydney | Melbourne |
|---|---:|---:|
| the main piece, km | 50,497.6 | 63,339.4 |
| pieces | 3,883 | 4,437 |
| pieces of 1 km or more within 25 m | 18 (63.2 km) | 14 (44.2 km) |

The main piece grows by 188.1 and 123.9 km.

**Pieces under 1 km.** There are 2,142 such pieces within 25 m in Sydney (214.0 km) and 2,920 in Melbourne
(245.2 km). The mend as set joins none of them. With APART_MIN at 0, it would join 1,623 (171.9 km) and 2,351
(205.0 km), with 15.5 and 18.1 km of joins. Nobody has looked at those.

### Looked at on the aerial

I drew every join and every refusal for pieces of 1 km or more, 70 m about each, on NSW's and Victoria's aerial
photographs: `n13/joins-<city>/sheetNN.jpg`. Most joins span a verge, a car park or a strip of grass where a walker
would go. The tightened tests changed the first run's verdicts in this way:

- **Now refused:**
  - five joins across trunk roads, which started on the road's middle: three in Sydney (two of them across the Great
    Western Highway) and two in Melbourne;
  - two joins from a class 4 street's middle: one out of a roundabout in Sydney (6.7 km), one in Melbourne (2.9 km).
- **Now closed:**
  - Sydney's gated estate, whose first join went across a hedge into its car park;
  - Fishermans Bend.
- **Lost:**
  - one good join. A path ends on a residential street's middle at -33.725, 151.040 (Sydney, 1.3 km), and the
    join to the footpath across that street is refused. Letting a join touch a class 5 street at its end would bring
    it back.
- **Still doubtful:**
  - Central station (1.7 km, -33.8832, 151.2066): an 11.5 m join from the concourse's `access=customers`
    footways, across the edge of the station's roof, to a path beside the platforms. The bake draws both on the
    ground; the aerial cannot show at what height either stands.

### Showgrounds Station

The three entrance stubs (paths 1479471973 and 1479471974, 1479472063 and 1479472062) run north from the platforms to
the Showgrounds' car park. The only ways that meet them are the car park's:

- a driveway (1023300175);
- eleven more driveways and parking aisles: 183389406, 265134483, 265134484, 265134486, 265134487, 265134489,
  265134490, 265134491, 265134493, 265134494 and 709318455.

`facts` drops every driveway and parking aisle, so nothing walked meets the stubs. The car park's ways reach footway
265134495, which the main piece walks, 75 to 123 m from the stubs' ends. Footways 875062790 to 875062792, a piece of
137 m, are cut off the same way. Track 93509967 is tagged `bicycle=no` and is a piece of its own. South of the line
the ways are tagged private, and fences are mapped.

Two things would join the stubs:

- **Walk a car park's driveways and parking aisles** on their middle, as one line. Across each city this would join
  at least 453 pieces (83.8 km) in Sydney and 502 (90.7 km) in Melbourne. Among them are 4 and 5 pieces that hold a
  marked node.

  That is a lower bound. I counted a join only where a node of the piece lies within 1.5 m of a car park's way. At
  Showgrounds the aisles meet the main footway between its nodes, so it is not among those counted.
- **Map the path** from the station's north exits across the car park to the footway.

The mend above cannot do it: the stubs are 28 to 52 m long, and 75 to 123 m from the main piece.

### A finding: footpaths beside streets closed to walkers

The bake lays its own footpaths beside every street of classes 2 to 5 and walks them, whatever the street's `foot` or
`access` tag. The street's edges follow those tags; the footpaths beside it do not.

| | Sydney | Melbourne |
|---|---:|---:|
| the bake's footpaths, km | 22,304.8 | 18,671.1 |
| beside streets closed to walkers, km | 381.1 | 378.4 |
| … `access=private` | 909 ways | 1,218 ways |
| … `access=no` | 623 | 184 |
| … `foot=no` | 771 | 942 |

The largest groups:

- **Sydney:** private residential streets (85.1 km), residential streets tagged `access=no` (79.3 km), private
  unclassified streets (79.2 km), primary roads tagged `foot=no` (35.2 km).
- **Melbourne:** private unclassified streets (139.9 km), private residential streets (109.8 km), primary roads
  tagged `foot=no` (58.5 km).

This finding explains the gated estates, Macquarie Links and part of Fishermans Bend: their pieces are made of such
footpaths. Some of the main piece's lines are too, beside `foot=no` flyovers. Some of these streets have a real
footpath that the tag does not mean to close, such as a bus-only road with `access=no` and `bus=yes`. A rule should
lay the footpath where a `sidewalk` tag says there is one, and otherwise leave it out. I have not measured that.

### What this changes for others

- **`p` tiles:** nothing baked.
- **M:** with the mend, the model would no longer need to step its cells across 49 pieces in Sydney (187.7 km) and
  44 in Melbourne (123.3 km). The 18 and 14 left within 25 m are named in the notes folder's table, each with the
  reason.

### Open questions for the orchestrator

6. **The mend:** lay `join_apart` (JOIN_APART) into the sixth bake, as measured: 49 and 44 pieces, 588 and 511 m of
   joins? Two choices go with it:
   - Should a join that touches a class 5 street at its end be laid, as the junction step's implied crossings are?
     That brings back the path-end join above.
   - Should pieces under 1 km be joined? That would be 1,623 and 2,351 more, not yet looked at.
7. **Footpaths beside streets closed to walkers** (381 and 378 km): stop laying them, or lay them unwalked, unless a
   `sidewalk` tag says there is one? This would leave gated estates and port yards apart, as they are. I would
   measure it first.
8. **Car parks:** walk driveways and parking aisles on their middle, so that Showgrounds Station and at least 453 and
   502 other pieces join?

Questions 1 to 5 of the rounds before stay open.

The scripts are in the scratchpad's `n13/`:

- `pieces13.py`: the pieces of 1 km or more and their gaps, line to line;
- `why13.py`: why each piece is apart;
- `look13.py`: the aerial sheets of the gaps;
- `run13.py` and `run.sh`: the run with JOIN_APART;
- `apart13.py`: the mend's report;
- `lookj13.py`: the aerial sheets of the joins;
- `cmp13.py`: what the tightened tests changed;
- `merge13.py`: the table in the notes folder;
- `closed13.py`: each piece's share beside closed ways;
- `aisle13*.py`: the car parks' ways;
- `show13.py` and `area13.py`: the sheets of Showgrounds and Fishermans Bend.

The tests are in `tools/bake/tests/test_join_apart.py`.

Nothing is packed, pinned, pushed or merged.

## 9 December 2026: the sixth bakes (city6), each rule measured, and what the refusals cost

The orchestrator gave the word for the sixth bakes with the rules of round 13 decided (its questions 1 to 8). Both are
baked beside the fifth, `p` tiles only, from a state made afresh, Melbourne first:
`web/public/melbourne/city6` (version 78e10be367) and `web/public/sydney/city6` (version de9dc4fbcc). Nothing is packed, pinned,
pushed or merged.

In the bake: the ids of 09a7474, the creek rule, the refusal of loose joins across a railway's track, the water rule, mend 1
with its guard, the twins' pass, and `join_apart` for pieces of 1 km or more and for any piece that holds a station's, stop's
or wharf's node. Off: `CARRY_SIDEWALK` (both mends 2), pieces under 1 km, the closed-ground footpaths of item 7 and the car
parks of item 8.

| Commit | What |
|---|---|
| be21341 | a loose join across a railway's track refused unless it is a crossing; one a station's node needs laid back (`LOOSE_RAIL`, `rail_judge`, `rail_stations`) |
| 2a05c0f | a creek whose line ends within 10 m of a carriageway counts as crossed by it (`CREEK_END`); the water rule behind `LOOSE_WATER` |
| 799d253 | mend 1: footpaths for a link a street meets between its ends, unless they would cut something off (`LINK_FOOT`, its guard in `build`) |
| eee7ec9 | the narrower mend 2 behind `CARRY_NARROW` (only `separate`, only beside a mapped path), off |
| 99e61c3 | the twins' pass: the less particular of two walking links on one piece dropped, its facts carried (`TWINS`, `drop_twins`) |
| e6c6f47 | `join_apart` on for pieces of 1 km or more; a join may end on a class 5 street's middle where a path ends there |
| cf84e3d | the loose joins the water rule refuses, counted for the log |
| 7593e56 | a walk-only twin riders would walk across (`push_gaps`) counts as two-way, so both directions are kept |
| c74120a, 2e6273f | `KEEP_CUT` built and reverted: the orchestrator chose to list the seven pieces rather than widen the station rule |
| 1c24862 | a mapped ford (a `ford` tag on a node or way within 10 m) counts as a crossing for the water rule; the extract keeps fords |
| 695be7a | `APART_STATIONS`: a piece of any length holding a station's, stop's or wharf's node (marked, or listed in stations.json) is joined |
| 5594123 | the closed-ground rule left out for such a piece (State Library station's steps beside cycleways tagged `foot=no`) |
| 5b5cbe7, 6312160 | rule 1's dead-end guard counts the nodes the links left lead to (twins are one way on), and links as built, as before |
| (last) | this note |

The tests: 281 in `tools/bake/tests`, all pass.

### base6 is city5

`base6` is the sixth bake's code with every rule added since ca5f5fc switched off (`LOOSE_WATER`, the creek rules, `LOOSE_RAIL`,
`LINK_FOOT`, `TWINS`, `JOIN_APART`). Compared tile by tile, by ends, length and every attribute but the id, it is city5 link for
link in both cities: no tile differs; 4,119,760 links in Melbourne and 2,392,613 in Sydney. Its stations.json is city5's.

### The state

Made afresh from the extract (`paths.py state`), with two layers the fifth did not have: station entrances and platforms
(already in round 10) and fords (1c24862). The state with fords differs from the one without only in the water crossings.

### The three checks

**Rule 1 alone, from every place.** The orchestrator's reader from a run with rule 1 off to one with it on, all else as in
the bake but the car park rule (off in both, as its pieces are known):

| | Melbourne | Sydney |
|---|---:|---:|
| sides of service ways dropped (a mapped path beside) | 2,951 | 1,475 |
| sides kept: a dead end without it | 462 | 351 |
| sides kept: a longer walk without it | 534 | 315 |
| sides kept: a station, stop or wharf on it | 7 | 6 |
| links closed to walking | 11,480 (240.2 km) | 5,876 (140.4 km) |
| places measured from (every one) | 8,997 | 5,054 |
| pairs of places measured | 2,056,992 | 903,827 |
| pieces cut from the main one | 0 | 0 |
| new dead ends | 1 (7 m, below) | 0 |
| walks more than 30.5 m longer | 0 | 0 |
| the worst pair from each place: nine in ten within | 20.2 m | 19.8 m |
| marked nodes with no walked link after | 0 | 0 (the reader counts one, a stop moved 1 cm by a cut, walked by four links after) |

The first run of the round left new dead ends by the reader's count: 88 in Melbourne and 17 in Sydney, each about a metre
long. Each was a node where a path and the drive's edge ran as two lines on one piece (twins). The guard counted two links
there and saw no dead end; the twins' pass then made them one. Every one was a dead end in city5 already, by its twin, but the
reader rightly counts it. 6312160 counts the links left by the nodes they lead to; with that, the reader finds none in Sydney and one in Melbourne: a 7 m path stub in a turning bay at the end of a service
way (-38.13346, 145.32578), drawn twice and a dead end in city5 too. With rule 1 off, the loose-join step joins its end
6.4 m to the drive's edge; with it on, the edge is not walked and nothing else lies within reach. Nothing is cut there and no
walk is longer, so I judged the check met and went on to the bake; if you read it otherwise, city6 stands beside city5 and
a `p`-only bake takes half an hour. (5b5cbe7 alone also counted the links as built by their nodes, and so skipped a node
whose two links, a drive's two edges, lead to one node, which the guard as before joined to a path near: 13 tips in Sydney,
0.6 km, eleven of them joined in city5. 6312160 counts the links as built, as before.)

**Marked nodes.** City5 to city6: no marked station, stop or wharf is left with no walked link, in either city.
Check14 counts 19,922 marked nodes in Melbourne and 23,947 in Sydney, none without a walking link before or after. The reader counts one node in each city as marked before and with no walked link after. Each is a node that moved, not one lost: in Melbourne a stop's node at -37.78149, 144.77329, 0.19 m off under a new key; in Sydney the node Revesby Station lists for its Marco Avenue lift, now its neighbour 0.65 m off
(stations.json, below).

**Pieces cut off the main one.** City5 to city6, the pieces off the main one that held nodes on it: in Melbourne one, Bayswater's 53.8 m (9 nodes); in Sydney six: the bush track's 342.8 m, Katoomba's 18.5 m, St Peters' 13.0 m and 12.0 m, and Erskineville's 10.2 m and 4.5 m. These are the
seven the orchestrator chose to list rather than widen the station rule (below).

### City6 beside city5, and the reader from base6 to city6

| | Melbourne | Sydney |
|---|---:|---:|
| version (meta.json `v`), city5 to city6 | 336fb7b6ef to 78e10be367 | d47993cb3b to de9dc4fbcc |
| the bake, `p` only at nice 15 | 43 min 56 s, 17.6 GB at most | 33 min 4 s, 10.4 GB at most |
| `p` tiles, every one differing from city5's | 3,769 | 4,364 |
| meta.json | differs in `v` alone | differs in `v` alone |
| every other file | city5's byte for byte | city5's byte for byte, but stations.json |

**Sydney's stations.json** differs from city5's in one node. For Revesby Station's Marco Avenue lift it lists node
134090097 where city5 listed 705111162, 0.65 m away (-33.95233, 151.01534). The rail refusal took off a 7.7 m loose join
across the track at 705111162. Left with two links, that node was merged into its line, and the nearest station node to
the entrance is now its neighbour. Revesby keeps its four nodes. Melbourne's stations.json is city5's.

**The orchestrator's reader, base6 to city6** (`n9/beside_check2.py`, from every place a closed link met the rest, to
every node within 250 m):

| | Melbourne | Sydney |
|---|---:|---:|
| links walked, base6 to city6 | 3,515,087 to 3,339,055 | 2,017,281 to 1,957,655 |
| km walked | 64,400.6 to 63,922.0 | 51,476.3 to 51,340.3 |
| closed to walking, by tile and id | 1,506 links, 44.5 km | 1,149 links, 35.7 km |
| gone by id, a walked link on the same two ends after (twins) | 176,865 | 60,104 |
| the main piece, km | 63,215.5 to 62,867.4 | 50,309.5 to 50,373.4 |
| pieces cut from it | 1, 0.054 km (Bayswater) | 6, 0.401 km (the six above) |
| places measured from | 1,415 | 1,179 |
| pairs of places | 298,330 | 177,272 |
| new dead ends | 197, 2.9 km, median 10 m | 270, 2.9 km, median 6 m |
| pairs more than 30.5 m longer | 13,140 (4.40%) | 16,897 (9.53%) |
| of them, not reached within 300 m more | 242 | 2,319 |
| pairs more than 15 m shorter | 3,598 | 2,369 |
| the worst pair from each place: nine in ten within | 91.0 m | 85.2 m |
| places whose worst pair is more than 30.5 m longer | 293 (187 of them new dead ends) | 352 (233) |
| leaving out new dead ends at both ends: nine in ten within | 21.5 m | 33.2 m |

Which rule makes each of those places' worst walk longer: the walk from the place to its worst node, in each of the step
runs in turn (`n14/trace14.py`), charged to the step that lengthens it most:

| the step | Melbourne | Sydney |
|---|---:|---:|
| the water rule | 8 | 33 |
| the rail refusal | 264 | 316 |
| mend 1 | 16 | 3 |
| the twins' pass | 0 | 0 |
| `join_apart` | 0 | 0 |
| full2 to the bake: rule 1's guard as changed (5b5cbe7, 6312160) | 5 | 0 |

The water rule's worst are the bush track's creek (-33.96226, 150.96810) and an 8.6 m join across a creek at
-37.71208, 144.92932, both now unreached, and a creek at -33.72085, 151.09750, where a 14 m walk becomes 591 m. The rail
refusal's are the seven pieces and the stations above.

**The guard's five.** Five places in Melbourne, within 80 m of one another by -37.8129, 145.1404, have walks 52 to 61 m
longer than in city5 (77 m to 130 m, 109 m to 170 m). City5's rule 1 kept one edge of each of three short service ways
walked there, joined to a path's end by a 2 m link. The bake's drops them all, and the 2 m link with them. With rule 1 off the same walks are 130 m
and 162 m, so rule 1 alone lengthens them by 0 to 8.5 m, which is why the check of rule 1 alone passed. I have not mended
it: it is the only place the changed guard lengthens a walk by more than 30.5 m, and the guard is the orchestrator's to
judge.

**Riding, base6 to city6** (`n14/ride14.py`). Of 1,260,253 ridden node pairs in Melbourne and 816,723 in Sydney, 241
(5.96 km) and 180 (4.05 km) are not ridden after:

- Riders rode 55 and 49 of them. Each is still ridden between its ends within 1.5 times its length and 5 m; a join cut it.
- Riders pushed their bikes across the other 186 and 131 (0.94 and 0.69 km, a few metres each). 76 and 53 are ridden that
  way after. The other 110 and 78 lose the push.

By the step that first takes the link from riders:

| the push lost by | Melbourne | Sydney |
|---|---:|---:|
| the water rule | 0 | 8 |
| the rail refusal | 13 | 14 |
| mend 1 | 36 | 14 |
| full2 to the bake (rule 1's guard) | 56 | 38 |
| not traced (a link of the same length is ridden or pushed there still) | 5 | 4 |

Rule 1's are its connectors: unmapped links of a metre or a few from a path's end to the drive's edge, dropped with the
edge. City5's rule 1 dropped 4,760 connectors in Melbourne and the bake drops 4,891. Mend 1's are at its links. At
-37.81680, 144.85022 the footpaths at a 9 m crossing's ends were ridden in base6 and only walked after mend 1, so riders no
longer push across the crossing between them. Nine pairs in each city lose a direction. I traced every one listed (eight
in Melbourne, five in Sydney): each is ridden both ways between the same two nodes in city6, at the length it had in
base6; a join cut its edge in two.

### Each rule's count, scratch beside the bake

Each rule's own count from the bake's log, beside the same count in the scratch runs:

- **The step runs** add the rules one at a time, in the bake's order: water (c1), rail (c2), mend 1 (c3), twins (c4).
  Each count below comes from the step that adds its rule. Sydney's water step predates the fords (1c24862).
- **full2** adds `join_apart`.
- **What full2 lacks**: all of these runs predate rule 1's guard as changed (5b5cbe7, 6312160) and the closed-ground
  exemption (5594123). Those two account for every difference between full2 and the bake.

| Count | Melbourne: step | full2 | bake | Sydney: step | full2 | bake |
|---|---:|---:|---:|---:|---:|---:|
| water: loose joins refused | 8 | 8 | 8 | 47 | 44 | 44 |
| water: across a creek a street crosses | 0 | 0 | 0 | 1 | 1 | 1 |
| water: across a creek whose line ends by a street | 0 | 0 | 0 | 2 | 2 | 2 |
| track: refused, on the ground | 150 | 150 | 150 | 172 | 172 | 172 |
| track: refused, below ground | 38 | 38 | 38 | 53 | 53 | 53 |
| track: laid back for a station | 1 | 1 | 1 | 0 | 0 | 0 |
| mend 1: ways, km | 87, 7.4 | 87, 7.4 | 87, 7.4 | 56, 6.4 | 56, 6.4 | 56, 6.4 |
| mend 1: links its guard keeps walked | 7 | 7 | 7 | 1 | 1 | 1 |
| twins: links dropped | 176,849 | 176,849 | 176,809 | 60,080 | 60,081 | 60,068 |
| twins: riding carried | 11,421 | 11,421 | 11,418 | 6,489 | 6,489 | 6,488 |
| twins: both directions, the kept twin walked across | 830 | 830 | 829 | 1,076 | 1,076 | 1,075 |
| twins: both directions, otherwise | 43 | 43 | 43 | 36 | 36 | 36 |
| twins: lit, mapped, sealed carried | 1,494, 103,627, 215 | the same | 1,494, 103,617, 215 | 1,339, 24,706, 350 | the same | 1,339, 24,705, 350 |
| twins: kind of crossing, width carried | 181, 102,524 | the same | 181, 102,515 | 37, 23,343 | the same | 37, 23,343 |
| `join_apart`: pieces off the main one within 25 m | | 2,975 | 2,974 | | 2,210 | 2,210 |
| `join_apart`: laid | | 65 | 67 (44 of 1 km or more, 23 for a station, stop or wharf) | | 60 | 61 (50 and 11) |
| `join_apart`: refused, closed, under 1 km and left | | 383, 129, 2,398 | 383, 127, 2,397 | | 386, 138, 1,626 | 386, 137, 1,626 |
| rule 1: sides dropped | 2,902 | 2,902 | 2,951 | 1,456 to 1,458 | 1,458 | 1,475 |
| rule 1: sides kept, a dead end, a longer walk, a station | 453, 591, 7 | the same | 461, 534, 7 | 335, 342 to 344, 3 | 335, 342, 3 | 346, 314, 3 |
| stations: entrances with a marked node | 248 | 248 | 248 | 334 | 334 | 334 |

The guard drops 49 more sides in Melbourne and 17 more in Sydney. The twins' pass drops 40 and 13 fewer links. I take
these to be edges the guard now leaves unwalked, but have not traced them. `join_apart` lays two more pieces in Melbourne and one more in Sydney, which the closed-ground
rule left apart before 5594123. Rule 1's counts in the bake differ from the runs of rule 1 alone above, which had the car
park rule off.

### What the refusals cost: seven pieces, and what the map would need

Each is a stub the map leaves unjoined, holding no station's node, whose only link to the rest was a join across the rails
(or, the last, a creek).

| Piece | Where | Length | What the map would need |
|---|---|---:|---|
| Bayswater, the island platform's north end and the footways to the concourse (ways 1485871748 to 1485871753) | -37.84126, 145.26764 | 53.8 m | the island platform joined to its south footway; the refused join ran 8.3 m to cycleway 741612603 |
| Katoomba, the subway's stub | -33.71216, 150.31198 | 18.5 m | the subway joined to the platforms' steps (it is mapped below ground, its stair is not) |
| St Peters, two stubs below ground | -33.90711, 151.18075 and -33.90728, 151.18082 | 13.0 m and 12.0 m | the underpass's footways joined to the platform stairs |
| Erskineville, the island platform | -33.90118, 151.18516 and -33.90116, 151.18504 | 10.2 m and 4.5 m | the platform joined to the footbridge (ways 1206043083 to 1206043089 appear unwalked) |
| A bush track across a creek | -33.96226, 150.96810 | 342.8 m | paths 1339445599 and 1339445603 stop 7.4 m apart on either bank; no ford, bridge or culvert is mapped within 300 m |

The bush track has no ford, so it stays cut, as the orchestrator said. With fords counted, Sydney lays three joins the water
rule refused before (47 refused without fords, 44 with), Melbourne none (8 and 8).

Not a piece cut, but the map's to mend too: Tarneit Station has no subway mapped between its platforms
(-37.83230, 144.69568 and -37.83206, 144.69391); the refused joins there carried 11,584 walkers a weekday in the model.

### The busiest false rail joins

M's bake17 on city5: the model's walkers a weekday on each loose join the sixth bake refuses across a track, by station.
All refused joins carry 177,466 in Melbourne (187 joins) and 235,380 in Sydney (225). Two joins side by side often
lie on one link of the model, so the figures of one station are not to be added.

| Melbourne | refused | busiest, a weekday | where |
|---|---:|---:|---|
| Footscray | 2 | 18,088 | -37.80143, 144.90197 |
| South Yarra | 5 | 13,439 | -37.83858, 144.99239 |
| Tarneit | 4 | 11,584 | -37.83233, 144.69567 |
| Watergardens | 2 | 6,086 | -37.70082, 144.77376 |
| Ivanhoe | 2 | 5,246 | -37.76886, 145.04537 |
| Huntingdale | 2 | 4,521 | -37.91115, 145.10245 |
| North Brighton | 1 | 2,755 | -37.90485, 145.00261 |
| Prahran | 1 | 2,496 | -37.84951, 144.98990 |
| West Richmond | 1 | 2,047 | -37.81495, 144.99147 |
| Hawthorn | 2 | 1,948 | -37.82193, 145.02304 |

| Sydney | refused | busiest, a weekday | where |
|---|---:|---:|---|
| Blacktown | 4 | 17,215 | -33.76881, 150.90771 |
| Hornsby | 9 | 15,592 | -33.70321, 151.09821 (below ground) |
| Rockdale | 3 | 7,795 | -33.95221, 151.13697 |
| Parramatta | 10 | 6,086 | -33.81721, 151.00468 |
| Lidcombe | 8 | 6,086 | -33.86389, 151.04484 |
| Strathfield | 11 | 4,303 | -33.87166, 151.09475 |
| Mount Druitt | 1 | 3,709 | -33.76947, 150.82010 |
| Revesby | 4 | 3,530 | -33.95240, 151.01532 |
| Cabramatta | 2 | 3,359 | -33.89500, 150.93881 |
| Redfern | 12 | 3,042 | -33.89194, 151.19888 (below ground) |

One Sydney join as busy as Strathfield's is at no station: the light rail's own corridor by Moore Park, -33.89378,
151.22182 (4,303). If people cross the corridor there, a crossing is missing from the map.

### Pieces that hold a station's, stop's or wharf's node

At the orchestrator's word, `join_apart` also joins a piece of any length off the main one that holds a marked node, or a
node `place_stations` would list for an entry of stations.json, where the main piece lies within 25 m, under the same refusals
(no carriageway, track, water, barrier, building or level crossed). The closed-ground rule does not apply to them (5594123):
State Library station's entrance steps on Swanston Street stand within 8 m of cycleways tagged `foot=no`, and the rule took
them for an estate behind its gate.

| | Melbourne | Sydney |
|---|---:|---:|
| pieces off the main one, within 25 m of it, holding such a node | 34 | 23 |
| joined, of 1 km or more (joined in any case) | 2 | 3 |
| joined for the node, under 1 km | 23 | 11 |
| of those, by a node stations.json lists and no mark | 0 | 2 (Central's entrance; Martin Place, 87 m) |
| of those, left apart by the closed-ground rule before 5594123 | 2 | 1 (a stop in a car park, -33.90758, 150.86710, 43.7 m) |
| refused | 9 | 9 |

The bake's own count agrees: 23 and 11 joined "for a station, stop or wharf". At the level of stations.json's entries, city6
has a node on the main piece for every station, stop group and wharf but three: in Melbourne Showgrounds (below) and Box
Hill (its piece of 155 m beneath the shopping centre, refused across the building), in Sydney Cockatoo Island Wharf, on its
island. From base6 the bake brings one entry onto the main piece, the tram stop RMIT University/Swanston St (stop 7).

Refused, with the reason (what the shortest join would cross):

| Melbourne | length | reason |
|---|---:|---|
| -37.77800, 144.77416 | 2,869.9 m | a class 4 carriageway |
| -38.15962, 145.10417 | 556.7 m | a class 1 carriageway |
| -38.13238, 145.29579 | 396.7 m | a class 1 carriageway |
| Box Hill, -37.81912, 145.12148 | 157.3 m | a building: the shopping centre above the station |
| -37.80366, 144.88313 | 142.0 m | class 5 and class 1 carriageways |
| -37.77549, 144.81499 | 78.2 m | a class 1 carriageway |
| -37.90778, 145.07095 | 43.2 m | a class 1 carriageway |
| -37.77584, 144.81728 | 32.1 m | a class 5 carriageway |
| Bayswater, -37.84174, 145.26804 | 13.5 m | the rails and a retaining wall, a building; the station rule lays its rail join back |

| Sydney | length | reason |
|---|---:|---|
| -33.92848, 150.96887 | 1,161.1 m | a class 1 carriageway |
| -33.91704, 151.03881 (listed) | 510.3 m | a building: a car park's deck |
| -33.99667, 151.11675 | 396.6 m | a class 1 carriageway |
| -33.70644, 150.52640 | 210.6 m | a class 1 carriageway |
| -33.79475, 150.70591 | 97.2 m | a class 4 carriageway, a fence |
| -33.76409, 151.20590 | 55.8 m | a class 1 carriageway |
| -33.96748, 151.10247 | 41.3 m | a building |
| Katoomba, -33.71176, 150.31121 | 22.1 m | the rails, a class 5 carriageway, a building |
| Banksia, -33.94534, 151.14041 | 11.0 m | the rails: a stub on the island platform, off the main piece in city5 too |

**Central.** The entrance at -33.88350, 151.20694 stands on a piece of 42.8 m (five nodes), listed in stations.json. It is
joined by 24.6 m of steps to a footway at level 0 in the station's tunnel (way 1116723998), so the model need no longer send
its walks out by the Devonshire Street end.

**Showgrounds.** Its three stubs (28, 35 and 52 m, nodes at -37.78327, 144.91427; -37.78324, 144.91456; -37.78341,
144.91493) lie 75 to 123 m off the main piece, beyond the 25 m reach, and stay apart until the car parks are decided.

Drawn on the aerial tiles: `/private/tmp/claude-501/s/061021500201/scratchpad/n14/sheets-stations-melbourne/` and `sheets-stations-sydney/`, with `rows.json`; the
walked links before the join cyan on the main piece and magenta off it, the join red, a refused join a red ring. The ones
laid look sound: a crossing's end to the footpath, a station's steps to the concourse, a platform's path to the stair.

### The twins' pass

One pass at the end of `finish`, before `push_gaps`: of two walking links drawn on one piece, the less particular is dropped
and its facts carried onto the one kept. Carried: riding (without the push if either has it); both directions; and since
7593e56, a walk-only twin riders would walk across as two-way, as `push_gaps` opens such a gap both ways; the higher of
mapped, lit and sealed; the higher kind of crossing; the mapped way's width.

Melbourne drops 176,809 links and Sydney 60,068. The reader counts 176,865 and 60,104 links gone by id with a walked
link on the same two ends after: the twins, and the links joins cut. Carried onto the twin kept, in Melbourne and Sydney:

- riding: 11,418 and 6,488;
- both directions with it, the dropped twin walked across: 829 and 1,075;
- both directions otherwise: 43 and 36;
- lit: 1,494 and 1,339;
- mapped: 103,617 and 24,705;
- sealed: 215 and 350;
- the kind of crossing: 181 and 37;
- the mapped way's width: 102,515 and 23,343.

By the trace above, the pass makes no walk more than 30.5 m longer.

On the step run, against the run before it, no ridden pair is lost, nor any direction of one. From base6 to city6, see the riding check above.

### Mend 1: footpaths for a link a street meets between its ends

87 ways in Melbourne (7.4 km) and 56 in Sydney (6.4 km): the same in the step run, full2 and the bake. Its guard keeps 7
links walked in Melbourne and 1 in Sydney, where the footpaths alone would cut something off.

By the trace above, mend 1 makes the worst walk more than 30.5 m longer from 16 places in Melbourne and 3 in Sydney:

- Melbourne: at most 59 m, at -37.81680, 144.85081;
- Sydney: at most 50 m, at -33.94957, 151.10231.

It also takes 36 pushes from riders in Melbourne and 14 in Sydney (the riding check above).

### Item 6: forty pieces under 1 km at random

The pieces under 1 km that `join_apart` finds a join for and leaves out of this bake: 2,398 in Melbourne and 1,626 in
Sydney. Forty at random in each (seed 14), drawn on the aerial tiles, sorted by what the join crosses: the sheets are in
`/private/tmp/claude-501/s/061021500201/scratchpad/n14/sheets-short-<city>/`, the rows in `short-<city>.json`. I called a join *sound* where it closes a gap of a few
metres at a crossing, a kerb or a mapped path's end, or a gap the photograph shows paved; *plausible* where it crosses open
ground people step across (a verge, a car park, a lawn's edge); *doubtful* where it crosses what people do not walk (a roof,
a fenced court or garden, a golf course) or runs along a carriageway from a scrap of footpath in the middle of a junction.

| What the join crosses | Melbourne | sound | plausible | doubtful | Sydney | sound | plausible | doubtful |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| nothing mapped | 26 | 20 | 3 | 3 | 26 | 15 | 5 | 6 |
| a footway | 11 | 6 | 4 | 1 | 4 | 1 | 2 | 1 |
| a cycleway | 2 | 1 | 0 | 1 | 3 | 1 | 2 | 0 |
| a footway and a parking aisle | 1 | 0 | 1 | 0 | | | | |
| a footway and a path | | | | | 1 | 0 | 1 | 0 |
| a parking aisle | | | | | 4 | 0 | 4 | 0 |
| a car park's area | | | | | 2 | 0 | 0 | 1 (and one with no aerial) |
| **all** | **40** | **27** | **8** | **5** | **40** | **17** | **14** | **8** |

Sound or plausible: 35 of 40 in Melbourne, 31 of 40 in Sydney. Neither reaches nine in ten, so they stay out. The doubtful
ones, by kind: across a golf course or a lawn into bush (Melbourne S1, S15; Sydney S2, S19); across a roof (Sydney S8,
S24); across a fenced court, garden or estate (Melbourne S3, S19; Sydney S17, S20); along a carriageway from a scrap of
footpath a metre or two long in the middle of a junction (Melbourne S40; Sydney S25, S36). The last kind is a fault of the
pieces, not the join: a footpath of 1 or 2 m drawn in a junction's middle that should not be there at all.

### Item 7: footpaths beside streets closed to walkers, measured apart

Each run is city6 with one choice added:

- `foot=no`: no footpath of its own for a street tagged so;
- `access=no`: the same, but keeping a street open to buses (`bus` or `psv`);
- `access=private`: the same for private streets.

Each run is compared with city6 by check14, the reader, and the count of marked nodes and stations.json's entries on the
main piece (`n14/mainmk14.py`, `n14/entries14.py`). None is in the bake.

| | Melbourne `foot=no` | `access=no` | `private` | Sydney `foot=no` | `access=no` | `private` |
|---|---:|---:|---:|---:|---:|---:|
| streets given no footpath of their own | 1,287, 131.2 km | 134, 21.9 km | 721, 142.6 km | 1,037, 99.3 km | 370, 77.7 km | 534, 105.4 km |
| links closed to walking | 9,420, 204.8 km | 2,167, 75.6 km | 11,290, 395.5 km | 6,337, 140.6 km | 7,139, 222.9 km | 8,373, 304.7 km |
| the main piece, km (city6: 62,867.4; 50,373.4) | 62,743.4 | 62,824.5 | 62,586.1 | 50,279.1 | 50,230.0 | 50,144.5 |
| pieces cut from it | 37, 18.6 km | 7, 6.6 km | 64, 19.1 km | 35, 11.3 km | 30, 14.4 km | 66, 56.8 km |
| marked nodes on it (city6: 19,844; 23,895) | 19,838 | 19,844 | 19,844 | 23,891 | 23,895 | 23,895 |
| stations.json's entries with a node on it | unchanged | unchanged | unchanged | unchanged | unchanged | unchanged |
| counting sites on it (city6: 356; 203) | 356 | 356 | 358 | 203 | 203 | 203 |
| new dead ends | 220, 9.1 km | 34, 3.0 km | 208, 15.8 km | 114, 4.8 km | 104, 13.1 km | 160, 24.6 km |
| places measured from | 2,663 | 619 | 1,875 | 1,880 | 1,301 | 1,448 |
| pairs more than 30.5 m longer | 39,853 of 345,492 | 6,379 of 81,856 | 24,515 of 181,136 | 20,428 of 260,355 | 10,838 of 119,327 | 8,713 of 103,177 |
| places whose worst walk is more than 30.5 m longer | 1,643 | 201 | 874 | 790 | 530 | 474 |

Melbourne's `foot=no` cuts off a piece of 1,856 m holding a node marked station (-37.90581, 145.21301, which no entry of
stations.json lists) and one of 4,152 m holding a stop's node (-37.73327, 144.90721). Every entry of stations.json keeps a
node on the main piece. Melbourne's `private` moves two
counting sites, "Moonee Pondscreek, path, south" and "east" (-37.809, 144.936): their nearest link was on a piece off the
main one, 4.9 m and 1.4 m away, and is now one on it, 8.3 m and 13.8 m away. Sydney's `private` cuts off pieces of up to 8.6 km
in the Blue Mountains (-33.65816, 150.36427; 7.7 km at -33.62165, 150.41003). No choice moves any other counting site.

### Item 8: car parks (measured, not built into the bake)

A run with city6's code that walks open-air parking aisles, and driveways inside a mapped car park, on their middle,
compared with city6. The reader runs from the car parks to city6, so a walk "longer after" is one the car parks shorten.

| | Melbourne | Sydney |
|---|---:|---:|
| parking aisles walked | 21,728, 1,552.2 km | 12,183, 902.7 km |
| driveways inside a car park walked | 872, 55.2 km | 842, 50.9 km |
| left out: closed to walkers | 11,788 | 8,518 |
| left out: driveways outside a car park | 23,369 | 24,036 |
| left out: in a multi-storey car park | 645 | 567 |
| left out: under cover or off the ground | 466 | 745 |
| km walked, city6 to the car parks | 63,922.0 to 65,593.3 (+1,671.3) | 51,340.3 to 52,324.6 (+984.3) |
| the main piece, km | 62,867.4 to 64,517.0 (+1,649.6) | 50,373.4 to 51,332.3 (+958.9) |
| pieces they join to the main one | 543, 79.5 km, 2,342 nodes | 524, 79.0 km, 2,260 nodes |
| marked nodes on the main piece | 19,844 to 19,854 | 23,895 to 23,905 |
| stations.json's entries with a node on it | 1,325 to 1,325 | 363 to 363 |
| counting sites on it | 356 to 356 | 203 to 203 |
| places measured from | 39,751 | 21,551 |
| pairs the car parks make more than 30.5 m shorter | 491,175 of 6,658,776 | 247,784 of 2,647,077 |
| of them, more than 100 m shorter | 283,554 | 160,981 |
| of them, not reached within 300 m more without | 132,906 | 94,151 |
| places whose worst walk they shorten by more than 30.5 m | 21,024 | 11,117 |
| pairs they make more than 30 m longer | 7,328 | 3,786 |

No entry of stations.json gains its first node on the main piece. Marked nodes do move onto it:

- Melbourne: 13 come onto it and 3 leave it (two of the 3 the same stop's node, moved 2 m). Among the 13 are two of
  Flemington Racecourse's and three of Dandenong's.
- Sydney: 13 come onto it (three stations', eight stops', two wharves') and 3 leave it.

**Showgrounds Station.** The car parks do not bring it onto the main piece. Its 28 m stub joins a piece of 1,498 m, the
showground's car parks (-37.78448, 144.90896 to -37.78275, 144.91437). That piece's nearest node of the main piece is
42.3 m away (-37.78383, 144.90985 to -37.78349, 144.90963), beyond `join_apart`'s 25 m. The 35 m and 52 m stubs stay as
they are.

**The longer walks.** I have not traced the walks the car parks make longer. The loose joins are laid afresh with the
aisles there, and some may go to an aisle in place of what they joined before.

**Thirty at random in each city, on the aerial tiles** (`n14/sheets-aisles-<city>/`, rows in `n14/aisles-<city>.json`):

| | sound | plausible | doubtful | no aerial |
|---|---:|---:|---:|---:|
| Melbourne | 27 | 1 | 2 | 0 |
| Sydney | 20 | 5 | 2 | 3 |

- Melbourne, doubtful: A1, a car park on a roof that the multi-storey test missed; A21, a roundabout's loop tagged as an
  aisle. Plausible: A26, a lane between houses.
- Sydney, doubtful: A17, a driveway across a car park on a roof, as Melbourne's A1; A30, an aisle on bare ground, a new
  estate the photograph predates. Plausible: A4 and A14, under trees; A10, an entry across a verge; A21, a yard between
  buildings; A29, a car dealer's lot. No aerial: A11, A13 and A27.

### The narrow mend 2 (measured, off)

`CARRY_NARROW`: a street's side is given `separate` only where a mapped path runs beside it, and an untagged piece of a
street takes the tag of the next tagged piece.

- Melbourne: 2,498 of 4,531 sides tested are given `separate`, and 1,875 untagged pieces are tagged (left separate 77.0 km,
  both 69.6 km, right separate 19.7 km).
- Sydney: 1,583 of 2,651 sides, and 1,171 pieces (54.6, 50.6 and 20.6 km).

The reader, city6 to the run:

| | Melbourne | Sydney |
|---|---:|---:|
| links closed to walking | 15,425, 176.8 km | 13,890, 160.2 km |
| the main piece, km | 62,867.4 to 62,838.7 | 50,373.4 to 50,351.9 |
| pieces cut from it | 6, 0.62 km | 0 |
| marked nodes on it | 19,844 to 19,843 | 23,895 to 23,895 |
| stations.json's entries with a node on it, counting sites on it | unchanged | unchanged |
| new dead ends | 64, 0.9 km | 67, 0.8 km |
| places measured from | 6,387 | 5,469 |
| pairs more than 30.5 m longer | 129,708 of 1,471,372 (8.8%) | 43,083 of 933,176 (4.6%) |
| of them, not reached within 300 m more | 23,017 | 2,381 |
| places whose worst walk is more than 30.5 m longer | 2,767 | 1,835 |
| the worst pair from each place: nine in ten within | 315.8 m | 178.2 m |

It stays off. Its reader's figures are far beyond rule 1's, where nine in ten places stay within 20 m.

### Where things are

The scratch runs are in `/private/tmp/claude-501/s/061021500201/scratchpad/n14/`:

- each run's tiles in `<run>-<city>/`, its log in `<run>-<city>.log` and its report in `rep<run>-<city>.pkl`;
- `post6-<city>.txt`: city5 to city6, and the reader and riding base6 to city6;
- `items14-<city>.txt`: items 7 and 8 and the narrow mend;
- `trace-<city>.txt`: which step lengthens each walk;
- `mainmk14-<city>.txt` and `entries14-<city>.txt`: marked nodes and stations.json's entries on the main piece.


## 10 December 2026: four things a reader found on the aerial tiles: twins, footpaths in the carriageway, foot=no, Naremburn

A reader judging 41 counted places on the aerial tiles found four things in the network (its pictures in
`/private/tmp/claude-501/s/812475153757/scratchpad/screen-line/`, read, not written). The first was mended already in city6.
The second comes from two steps, found and measured here; the rule tried for one of them cuts pieces off, so it stays off
and is named for the next round. The third is mended. The fourth is the way's own tag, and walkers are counted on it.
Nothing is baked, packed, pinned, pushed or merged.

| Commit | What |
|---|---|
| 1371d4e | a path its tags close to walkers stays closed where the State's bicycle network calls it shared (`foot_shut`, `state_kinds`) |
| 3a09734 | no corner across a street's own mouth (`CORNER_OWN` off) |
| 2206715 | `CORNER_OWN` back on, as city6 has it: off cut 36 pieces from Sydney's main walking piece |
| (last) | this note |

The tests: 291 in `tools/bake/tests`, all pass (`test_state_foot.py` and `test_corners.py` are new; the latter keeps both
settings of `CORNER_OWN` and that the bake's is on).

### 1. Connectors laid twice: the twins' pass takes them

Each of the three places has the pair in city5 and one link in city6, on the same two nodes:

| Place | city5 | city6 |
|---|---|---|
| Victoria Harbour's promenade (Melbourne count 49129) | `-2_-1:138176965` and `-2_-1:2079002433`, 3.4 m | `-2_-1:1412543638` |
| the Arts Centre (58825) | `0_-1:981727964` and `0_-1:1810146258`, 1.9 m; `0_-1:1012047246` and `0_-1:157149636`, 2.1 m, beside them | `0_-1:36832134`; `0_-1:44137660` |
| Glebe Point Road (Sydney survey 53) | `-3_-1:1851443643` and `-3_-1:240250451`, 9.2 m | `-3_-1:333632654` |

All are loose joins (`l`) between two loose ends, each the other's nearest walking line, so each end laid one. The ids in
city6 are the new ids of 09a7474.

### 2. Footpaths in the carriageway: two steps

**Oxford Street, Paddington (Sydney 74): corners across a side street's mouth (`lay_streets`).** At a junction the bake joins
the footpath on one arm's left to the next arm's right, going round. Where no other arm has a footpath of the bake's touching
the junction (Oxford Street's footways are mapped, so the bake lays none beside it), the next arm round is the street's own
right side, and the corner is laid across its own mouth from one side's end to the other's. Those ends stand at the
junction's centre, offset from the side street's middle line, so the corner lies along the middle of Oxford Street's
carriageway: Comber Street's 0.4 to 0.5 m from the middle line of the carriageway it meets (way 784006828), Rosebud Lane's 0.3
to 0.4 m from the other's (575673664), measured on the reader's extract. A side joined by a corner is not trimmed, so both of
the side street's footpaths run on past the mapped footway to it, 7.8 m into the road; and the side street's implied crossing,
1 m beyond the farther trim, stands in the carriageway too. The reader's three links are Comber Street's corner
(`1_-2:219479186` in city6), its left footpath's run-on (`1_-2:1992294554`) and Rosebud Lane's corner (`1_-2:809375971`). The
corner is the link nearest the count: 2.8 m from its point, in the road.

Tried (3a09734): no such corner (`CORNER_OWN` off). Each side is then trimmed as a side that meets no corner is, to where the
other street's footpaths run (half the widest other arm plus 0.85 m from the centre); its loose end is joined to what is near
by `join_loose`, and the implied crossing moves out with the trim. On the made-up T of `test_corners.py` that does what it
should. On the cities (n15, `own` beside `fix`: the committed code with it on and off):

| | Sydney | Melbourne |
|---|---:|---:|
| corners (`c` links), on | 43,619 links, 180.7 km | 107,842 links, 417.7 km |
| corners, off | 32,940 links, 123.0 km | 44,411 links, 157.7 km |
| the bake's footpaths (`f`), off less on | −63.5 km | −267.5 km |
| loose joins, off less on | +7,566 links | +33,388 links |
| pieces cut from the main walking piece, off | 36, 9.18 km | 86, 6.36 km |
| marked nodes left with no walked link, off | 5 | 39 |
| places with a walk over 30.5 m longer, off | 1,051 of 25,242 (6,206 pairs not reached within 300 m more) | 2,139 of 100,000 measured (14,680) |

Sydney's largest cut piece is 6.6 km with a stop, at -33.68857, 151.23863; the next 480 m at -33.93328, 151.16420. Before, the
second was met by the main road's walked edges (`r` links of ways 101110863 and 101110871) at nodes the corner made where it
crossed them: where the other street is walked on its edge, not on a footway, the corner across the mouth is what reached that
edge, and a trimmed side's end does not. So 2206715 puts `CORNER_OWN` back on, as city6 has it.

For the next round, a narrower rule: leave the corner out only where each other arm's walkers are on mapped footways, its
sides covered by a mapped path (`reason` 1 of the footpath test) or a median (2), or tagged `sidewalk=separate`; keep it where
another arm is walked on its edge or not at all. The run-on and the implied crossing would move with it. I have not built or
measured that rule.

**Glebe Point Road (Sydney 53): a loose join along the kerb (`join_loose`).** Two mapped footways (830145457 and 830145461,
tagged alike) end at the western edge of Glebe Point Road's carriageway, 9.2 m apart. Each end's nearest walking line is the
other footway, and `join_loose` refuses a join only where it crosses a carriageway's middle line, so the join was laid from
each end (twins, now one) along the carriageway, wholly inside its casing (`w/2 − 0.3 m` of its middle line).

How often (n15, measured in the run, not changed): loose joins wholly inside a carriageway's casing (nine tenths of their
length or more), 3 m or longer, within 30 degrees of its line and 15 m or more from either end of its way (away from
junctions):

| | Sydney | Melbourne |
|---|---:|---:|
| loose joins along a carriageway, inside it | 1,161 (5.8 km) | 2,173 (11.1 km) |
| from a mapped path's end to an implied crossing | 272 | 270 |
| from a mapped path's end to a mapped path (Glebe Point Road's kind) | 90 | 154 |
| from a footpath of the bake's to an implied crossing | 86 | 325 |

Most end on a crossing's line in the middle of the road: a path that stops at the kerb, joined along the road to the nearest
point of a crossing rather than to its end. A rule for the next round: refuse a loose join that lies along a carriageway
inside its casing, or, where it ends on a crossing, take the crossing's end. Not built. A looser count (half the join's length
inside a casing, any angle, anywhere) gives 62,186 in Sydney and 137,677 in Melbourne, mostly at junctions; I did not use it.

### 3. Way 1297318357 (the Chalmers Street Cycleway at Devonshire Street): the State's network opened it

The way is `highway=cycleway`, `foot=no`, and the bake drew it closed to walkers from its tags. `state_kinds` then matched it
by place to a Transport for NSW line beside it, a `Shared Use Path` 4.7 m off and parallel (its own line at the signals is a
`Bicycle Path`), and the rule there opened to walkers any path the State calls shared. So it became `shared` and walked
(`-1_-2:1260139164` in city6). Transport for NSW's file is matched by place (within 6 m and parallel) and cannot say which of
two paths side by side it means.

Mended (1371d4e): `state_kinds` reads the way's tags, and a path its tags close to walkers (`foot_shut`: a foot tag in `NO`,
or access no or private with no foot tag that lets them) stays a cycleway closed to them, counted in the log as kept. An
untagged cycleway the State calls shared is still opened, as before. On the cities (`own` beside city6, which it matches link
for link elsewhere: 41 tiles differ in Sydney, 12 in Melbourne):

| | Sydney | Melbourne |
|---|---:|---:|
| ways closed to walkers | 52, 5.7 km, all `foot=no` | 12, 1.2 km (`foot=no`; 2 `foot=use_sidepath`) |
| pieces cut, marked nodes left unwalked | 0, 0 | 0, 0 |
| places with a walk over 30.5 m longer | 8 (416 pairs) | 0 (the worst 19.8 m) |

In Sydney 44 pairs are shorter after, by up to 17 m, from two places beside the worst below (the reader expects none when
links only close): two links are walked in `own` that were not in city6, which I have not traced.

The longest in Sydney: way 1458956913, 1,056 m, at -33.87786, 150.73898. Sydney's worst walk is 173.8 m longer at -33.91368,
150.93396, beside way 1104859775 (120 m, `foot=no`, at -33.91288, 150.93478); the next, 35 m, at -33.81330, 151.19905 beside
way 466880346 (`foot=no`, `bicycle=designated`). Each follows the tag; the aerial may say whether people walk there. The list
is `closed15-<city>.txt`.

### 4. The Naremburn freeway path: tagged closed, and walkers counted on it

`-1_5:357363081` in city5 (`-1_5:486269382` in city6) is way 47189524: `highway=cycleway`, `bicycle=designated`, `foot=no`,
`lit=yes`. It is closed to walkers by its own tag, not by a rule of ours, and no rule opens it: Transport for NSW's network calls
it a `Bicycle Path`, not shared, so `state_kinds` left it closed before 1371d4e too.

Walkers use it. Transport for NSW's counter there (`tfnsw-historic-cycle-counters:100006`, "Merremburn Avenue, Naremburn
(freeway path)") counted, from August to December 2019, 74 walkers on a weekday, 33 on a Saturday and 44 on a Sunday (over 98, 20
and 20 days), beside 319, 87 and 119 riders. The counter on the offramp path beside it (100005) counted 66, 29 and 52 walkers
in 2019. The aerial is in the trees' shade and shows nobody.

Whether to open it is yours: the tag says walkers may not go there; the counter says about 70 a weekday do. The reader's count
line for 100006 crosses `-1_5:1429125118`, a shared path at the freeway path's end that is walked, so the counter's walkers
have a link to be counted on either way.

### Where the bake is

Not rebaked this round. The sixth bakes are where round 14 left them, in this worktree: `web/public/melbourne/city6` (version
78e10be367) and `web/public/sydney/city6` (version de9dc4fbcc), baked by 6312160. The committed code is now 2206715 (the
note's commit after it changes no code): city6 with 1371d4e's closed paths, and nothing else, as `own` shows. To rebake:

```
cp -cR web/public/<city>/city6 web/public/<city>/city7
CITY=<city> nice -n 15 .geo/venv/bin/python -I tools/bake/paths.py tiles <state.pkl> web/public/<city>/city7
```

as `/private/tmp/claude-501/s/061021500201/scratchpad/n14/bake6.sh` did for city6 (it refuses to write over a city that is
there). The state is `/private/tmp/claude-501/s/061021500201/scratchpad/n14/state2-<city>.pkl` (made by `paths.py state`,
with fords); a state made afresh by `paths.py state` serves as well. City6 took 44 minutes and 17 GB for Melbourne, 33 minutes
and 12 GB for Sydney. `/private/tmp/claude-501/s/061021500201/scratchpad/n15/own-<city>/` holds the `p` tiles and
stations.json that code writes from that state, without meta.json.

### Where things are

The runs of this round are in `/private/tmp/claude-501/s/061021500201/scratchpad/n15/`:

- `own-<city>/` (`CORNER_OWN` on: the committed code) and `fix-<city>/` (off), each with its log `<run>-<city>.log` and report
  `rep<run>-<city>.pkl`, whose `extra['in carriageway']` lists the loose joins in a carriageway;
- `post15-<city>.txt`: city6 to own and own to fix, link for link, by the reader, the main piece and the marked nodes;
- `closed15-<city>.txt`: the ways 1371d4e closes; `par15-own.txt`: the loose joins along a carriageway;
- `look15.py` lists the links near a point; `cut15.py` what joined a cut piece before.

## 10 December 2026: city7, and six measures: the narrower corner rule, kerb joins, pedestrian areas, Flinders Street's paid side, passages below the street, the guard at Box Hill

City7 is baked in both cities from 2206715's code, and your rebake from a git archive of 2206715 matches it byte for byte
(below). The six
measures follow; none of their rules is on in the bake, and nothing else is baked, packed, pinned, pushed or merged.

| Commit | What |
|---|---|
| 2253da1 | two rules to measure, both off: `CORNER_OWN = 'mapped'` (`on_mapped`) and `LOOSE_KERB` (`kerb_judge`) |
| 857fcef | `LEVEL_BURIED`, off: a way whose level tag is wholly below the street laid as in a tunnel (`below`) |
| e2a72ea | `LOOSE_KERB` narrowed to round 15's count (3 m, 15 m from the way's ends), and `'end'`: taken to the crossing's end |
| 585aab9 | `LOOSE_KERB` leaves a street's walked edge alone |
| 46cb404 | `BESIDE_PREV`, off: rule 1's guard judges a side against the network the sides before it left, joins included |
| 2c311ee | `LOOSE_KERB = 'move'`: taken to the crossing's end, none refused |
| (last) | this note |

The tests: 305 in `tools/bake/tests`, all pass (`test_kerb.py` and `test_level.py` are new; `test_corners.py` gains the
`'mapped'` setting). The bake's settings are unchanged (`CORNER_OWN = True`, `LOOSE_KERB = False`, `LEVEL_BURIED = False`,
`BESIDE_PREV = False`), so it bakes what 2206715 bakes.

### City7

`/private/tmp/claude-501/s/061021500201/scratchpad/n16/bake7.sh` copied city6 to `web/public/<city>/city7` with `cp -cR` and ran
`paths.py tiles` into it from `n14/state2-<city>.pkl`, at 2e3dd61 (2206715's code; the note's commit changes none). Against
`n15/own-<city>`:

| | Sydney | Melbourne |
|---|---:|---:|
| city7's version (`meta.json` v) | e57c8acd7c | 961d66dc70 |
| city6's, for comparison | de9dc4fbcc | 78e10be367 |
| p tiles byte for byte the same as own's | 4,364 of 4,364 | 3,769 of 3,769 |
| `stations.json` byte for byte the same | yes | yes |
| `meta.json.gz`, `stations.json.gz` | rewritten by `tiles`, the same as their files decompressed | the same |
| the bake's time, peak memory | 53 min 26 s, 11.7 GB | 67 min 41 s, 17.7 GB |

Everything else in city7 (`b`, `f`, `g`, `l`, `m`, `t`, heights, places, shapes, shore, trees) is city6's, copied. The
comparison is `/private/tmp/claude-501/s/061021500201/scratchpad/n16/compare7.py`; its output is `compare7-<city>.txt` beside
it. The bakes ran beside the measures below, so their times are longer than city6's (33 and 44 min).

### a. The narrower corner rule (`CORNER_OWN = 'mapped'`, measured, off)

The corner across a side street's own mouth is left out only where each other arm of the junction is walked on mapped
footways (`on_mapped`): each of its two sides, where it meets the junction, is tagged `sidewalk=separate`, or is a side the
bake would give a footpath where the footpath test found a mapped path beside it (`reason` 1) or the other carriageway (2).
Where another arm is walked on its edge, or has a side with neither, the corner stays as before. `test_corners.py` checks
both on the made-up T. On the cities (`n16/corner-<city>` against `n15/own-<city>`, the committed code, which city7 is), with
rule 1 (n15's `fix`, every such corner left out) beside it:

| | Sydney, mapped | Sydney, rule 1 | Melbourne, mapped | Melbourne, rule 1 |
|---|---:|---:|---:|---:|
| corners (`c`) left out | 6,578 links, 30.7 km | 10,679, 57.7 km | 58,078, 225.3 km | 63,431, 260.0 km |
| the bake's footpaths (`f`), less | 1,848 links, 33.0 km | 63.5 km | 10,070 links, 226.6 km | 267.5 km |
| loose joins (`l`), more | 3,992 links | 7,566 | 29,668 | 33,388 |
| pieces cut from the main walking piece | 5, 0.11 km | 36, 9.18 km | 20, 4.05 km | 86, 6.36 km |
| marked nodes left with no walked link | 0 (four stops move 0.7 to 2.8 m to another node) | 5 | 0 (31 stops move 0.3 to 6.4 m to another node) | 39 |
| places with a walk over 30.5 m longer | 58 of 15,165 measured (1,046 pairs; 455 not reached within 300 m more) | 1,051 of 25,242 | 798 of 100,000 measured (14,388 pairs; 4,793 not reached) | 2,139 of 100,000 |

In Sydney the rule leaves out three in five of rule 1's corners and cuts a seventh of its pieces, all small (15 to 29 m each;
the largest at -33.76642, 151.04863). In Melbourne, where far more streets are tagged `sidewalk=separate`, it leaves out nine
in ten of rule 1's corners and keeps two of its largest cuts: 1.84 km (21 links, at -37.90058, 145.34726) and 1.17 km (40 links,
at -37.89793, 145.32845), side streets' footpaths with the steps and footways off them (`corner-mel-cut1.jpg`,
`corner-mel-cut2.jpg`). The walks it shortens (loose joins laid where a corner was) are 755 pairs by over 30 m in Sydney (the
most 171 m at -33.79904, 150.68583) and 7,925 in Melbourne (the most 244 m at -37.82436, 144.87742).

Why a piece is cut. At Melbourne's largest, three of the side streets' footpath ends lie 0.2 to 0.3 m from a loose join of the
main piece (-37.89895, 145.34786; -37.89699, 145.34953; -37.89976, 145.35147) and are not joined to it. With the corner gone,
each end is loose; `join_loose` looks for its target among the lines there before the pass, so a loose join laid in the same
pass from another end, passing a few centimetres off, is not one of them. Before, the corner joined these ends. A second pass of
`join_loose` over the ends it leaves loose, or the corner kept where its ends would be left loose, would mend it; I have built
neither.

At Oxford Street (`corner-oxford.jpg`) the rule leaves out Comber Street's corner and its footpath's run-on into the road. It
keeps Rosebud Lane's: Oxford Street's carriageway there (575673664) is tagged `sidewalk=left`, and a side tagged without a
footway is walked on its edge by the bake (`walkedge`), so the arm's right side, the median, counts as walked on its edge and
the corner stays. Four dropped corners at random in each city (`corner-syd-random.jpg`, `corner-mel-random.jpg`) lay in the main road's
carriageway.

### b. Kerb joins inside a carriageway (`LOOSE_KERB`, measured, off)

**As first written (2253da1), too wide.** A loose join on the ground refused where 0.9 of its length or more lies inside a
carriageway's casing (classes up to 5; half the width less 0.3 m of its middle line), within 30 degrees of that line, 2 m or
longer. It refused 9,319 joins in Sydney (35.3 km) and 22,403 in Melbourne (78.4 km), most of them at junctions, where a
crossing's end meets another line inside a casing (x to w, x to j), and cut 198 pieces (11.9 km) in Sydney and 489 (10.9 km)
in Melbourne, leaving 8,479 and 20,625 new dead ends. Not a rule to keep.

**Narrowed (e2a72ea, 585aab9) to round 15's count:** the same test, and 3 m or longer (`KERB_MIN`), and 15 m or more from
either end of the carriageway's way (`KERB_AWAY`), so not at a junction; and a join from or to a street's walked edge (`r`) is
not tested, as that edge lies inside the casing whatever it joins (585aab9; at e2a72ea a fifth of Sydney's refusals were so,
and the largest piece they cut, 0.37 km at -33.71592, 151.21362, was a service way's two walked edges refused their join at a
roundabout, `kerb-syd-cut.jpg`). A join across the road is more than 30 degrees off its line and is kept. Two settings:

- `LOOSE_KERB = True`: such a join is refused.
- `LOOSE_KERB = 'end'`: where such a join ends on a crossing (the commonest kind: a path stopping at the kerb, joined along the
  road to the nearest point of a crossing's line in the middle of the road), it goes to the crossing's nearer end instead, if
  that is within 10 m and the join to it is not itself one along the kerb; refused if not.
- `LOOSE_KERB = 'move'` (2c311ee): as `'end'`, but where no crossing's end serves the join is laid as before; none refused.

`test_kerb.py` checks the three on made-up streets (Glebe Point Road's two footways; a footway ending 1 m in from the kerb
beside a mapped crossing, taken to the crossing's end; under `'move'`, Glebe Point Road's join laid as before). On the cities, against own:

| | Sydney | Melbourne |
|---|---:|---:|
| **narrowed, refused** (`kerb2`, e2a72ea, street edges still tested): refused | 1,535 (8.1 km) | 2,367 (12.5 km) |
| pieces cut; new dead ends | 15, 0.78 km; 1,387 (13.8 km) | 25, 0.55 km; 2,196 (18.5 km) |
| pairs walked over 30.5 m longer (of those measured); not reached within 300 m more | 12,747 of 586,990 (2.2%); 3,035 | 37,584 of 1,257,401 (3.0%); 9,157 |
| **`'end'`** (`kerbend`, e2a72ea): taken to a crossing's end; refused | 999; 536 | 1,364; 1,003 |
| pieces cut; new dead ends | 13, 0.76 km; 507 (8.0 km) | 14, 0.28 km; 958 (9.7 km) |
| pairs over 30.5 m longer; not reached | 10,271 of 587,568 (1.7%); 2,788 | 23,992 of 1,259,001 (1.9%); 5,383 |
| **`'end'`, street edges left alone** (`kerb3`, 585aab9): taken to a crossing's end; refused | 735; 394 (2.0 km) | 1,187; 827 (4.6 km) |
| pieces cut; new dead ends | 7, 0.11 km; 380 (5.4 km) | 12, 0.24 km; 803 (6.9 km) |
| pairs over 30.5 m longer; not reached | 7,025 of 451,549 (1.6%); 2,016 | 16,535 of 1,090,454 (1.5%); 4,754 |
| places whose worst walk is over 30.5 m longer: new dead ends, others | 143, 127 | 217, 227 |
| stations, stops and wharves left with no walked link; stations.json | none; the same | none; the same |
| **`'move'`** (`kerb4`, 2c311ee): taken to a crossing's end; laid as before | 735; 394 | 1,187; 827 |
| pieces cut; new dead ends; marks lost | none | none |
| pairs over 30.5 m longer (of those measured); the most | 0 of 324,652; 14.5 m | 0 of 669,308; 20.5 m |
| main walking piece (own 50,368.2 and 62,866.3 km); stations.json | 50,369.6 km; the same | 62,868.3 km; the same |

With street edges left alone, the joins the rule takes (moved and refused, 1,129 in Sydney and 2,014 in Melbourne) are close
to round 15's count of them in own, 1,161 and 2,173.

At Glebe Point Road (`kerb-glebe-kerb2.jpg`, `kerb-glebe-kerbend.jpg`) the join along the kerb between the two footways is
refused and nothing else changes: each footway keeps its other end.

What the refusals cost is new dead ends: a path or crossing whose only join was the one along the kerb ends where it stops,
and walks from it go back the way they came. The walks that lengthen most start at those ends. Of the refusals, the commonest
are a mapped path ending at the kerb joined to another mapped path's end along it (Glebe Point Road's kind: 127 in Sydney, 124
in Melbourne) and a footpath of the bake's joined to an implied crossing (64, 199). In the sample (`kerb3-syd-sample.jpg`: two
moved, two refused, at random) the moved joins go from an implied crossing's end and a mapped path's end to the crossing's
end, as meant; the refused are a mapped footway and a mapped flight of steps that stop a few metres inside the road (at
-33.93333, 151.25053 and -33.87419, 151.25538), each joined along the kerb to another mapped way and now a dead end in the
road. A line that stops inside the road is the fault there, and the join along the kerb was the bake's patch for it.

**What `'move'` does.** It takes the joins `'end'` moves (in Sydney 351 paths, 138 crossings, 124 footpaths, 61 shared
paths among them; in Melbourne 442 footpaths, 374 paths, 203 crossings, 126 shared) to the crossing's end, and leaves the
others, `'end'`'s refusals, as they are. It cuts nothing and lengthens no walk measured by more than 20.5 m. It is not the
refusal asked for: Glebe Point Road's join, from one mapped footway's end to another's along the kerb, ends on no crossing,
and `'move'` leaves it in place. That refusal is `'end'`, and its price is the 380 and 803 new dead ends above, each a mapped
line stopping inside the road with nothing but the kerb join to carry it on.

So there are two ways from here. `'move'` is safe to bake whenever you say, and mends the commonest case. Refusing the rest
needs those lines carried somewhere first: to the nearest walked line beside the road (a footpath of the bake's, a crossing's
end), which is a join the bake does not yet lay, or left as dead ends in the road, which is `'end'`. I have not written the
first; say if you want it measured.

### c. Pedestrian areas: walking across them (measured, not built)

A pedestrian area (`highway=pedestrian` or `footway` with `area=yes`, or `place=square`) reaches the bake as an area of class
`plaza` in `S['AREAS']`, not as a line: the bake lays no link from it, and `plaza_room` gives its room to the mapped footways
and paths that cross it. Where none crosses it, nobody can walk across it, and a count that stands in it has no link.

The measure (`across16.py`, on `n15/own-<city>`, which city7 is): for each area of 50 m² or more, the points where its walked
links meet it (a link's end within 1.5 m of the area, the link leaving it; or where a link crosses its outline away from an
end); between each two points that see each other across it (the straight line inside the area grown by 1 m, less the
buildings standing in it that cover under half of it), the walk on the network as it is against the straight line. Then,
shortest lines first, a line is laid only where the walk between its two points is still more than 30 m longer than the line,
so that a few lines serve many pairs. Tunnels and bridges are left out; levels are not read.

| | Sydney | Melbourne |
|---|---:|---:|
| areas of 50 m² or more | 894, 119.2 ha | 638, 86.4 ha |
| with no walked link inside | 245 | 179 |
| met at two or more points | 638 | 487 |
| with a walk across more than 30 m longer than the line | 151 | 117 |
| lines laid | 300, 11.8 km | 239, 7.9 km |
| pairs of points whose walk shortens: median, 90th percentile, most | 40.0, 229.8, 2,131.8 m | 34.6, 255.9, 835.0 m |
| pairs with no walk within 2 km before that get one | 80 | 565 |
| pieces joined to the main walking piece | 19, 2.57 km | 31, 2.16 km |
| count sites standing in an area; with a link within 3 m before, after | 24; 14, 14 | 35; 16, 17 |

The three places (pictures `area-edge.jpg`, `area-shrine.jpg`):

- **The Edge's terrace** (counts 58031 and 58032, "Edge, Marina, path, Left" and "Right"): an area of 1,498 m² between the
  marina's promenade and the building, at -37.82443, 144.94496, carrying 9 m of link. Its links meet it at 11 points. Two
  lines are laid, 17.9 and 25.0 m, at its two ends; the first saves a walk of 632.5 m between its ends, the second one of
  536.2 m, and four pairs shorten by over 500 m. The counts' points stand 3.3 and 3.6 m from the promenade's link before and
  8.3 and 14.8 m from the lines laid: the lines run at the terrace's ends, not past the counts.
- **The Shrine of Remembrance's north forecourt**: an area of 4,180 m² at -37.82959, 144.97302, with 34 m of link in it and
  none across. Its two sets of steps, at its north and south ends, are five pieces off the main piece (155 m in all) that
  only the forecourt joins. Seven lines are laid: five of 3 to 5.5 m between the steps' ends, and two of 114 m along its long
  sides from the north steps to the south. 111 pairs of its points with no walk within 2 km get one.
- **"Countline 1"**: City of Melbourne's count line 59595 of that name stands in the same forecourt, as does 59024 ("Shrine Of
  Remembrance, path, northwest, north"). 59595's point is 37.0 m from any link before and 4.7 m from a line laid after;
  59024's is 7.3 m from a link before, and the nearest line laid passes 10.1 m from it. (Another line, 55532, has the same name:
  at -37.82594, 144.95728, counted in August 2026 only, beside mapped sidewalks with no area within 40 m.)

What the measure shows beyond the three:

- Lines straight between the points where links meet an area run along its edges as often as down its middle (the Shrine's
  two long lines). A line down the area's middle, its skeleton, joined to each point, would lie nearer where people walk and
  where counts stand; `plaza_room` would spread them over the area.
- The largest gains are areas no link runs along: Sydney's most, 2,131.8 m, is a strip 2 to 5 m wide mapped as a pedestrian
  area along a road's north-east side at -33.61503, 150.74773 (`area-syd197.jpg`); three short lines (46 m) give its 25 points
  a walk along it, where two of them 165 m apart were 2,298 m apart by the network. Melbourne's are a 289 m² area at
  -37.79608, 145.12433 (854 m to 19 m) and a campus mall at -37.84806, 145.11506 (`area-mel99.jpg`, 671 m to 12.8 m).
- The largest piece joined, 1.5 km, at -33.93717, 151.16402 (`area-syd635.jpg`): the area is a 201 m² strip between a kerb
  and a road's lanes beside a car park, and the piece's only way to the main piece.
- An area at another level than the ways that meet it (a podium, a deck) would be joined wrongly, as levels are not read.

### d. Flinders Street Station's paid side: what the map says, and how it could be marked (not built)

**What the map has.** At Flinders Street Station (its platforms at -37.8183, 144.9668):

- 38 fare gates as `barrier=turnstile` nodes: "Myki Gate" (`entrance=yes`, `level=-2` or `-1`) on the footways of the
  Elizabeth Street end, "Myki Turnstile" (`level=0`) standing on four `barrier=fence` ways (`level=0`) that are the Swanston
  Street end's gate line, and one on the Degraves Street Subway (`level=-2`);
- its 13 train platforms as `railway=platform` ways and areas, "Platform N", at `level=-1` where a level is given;
- 19 walked ways tagged `foot=customers` or `access=customers`: the stairs and ramps from the subways to the platforms.

**What the bake does with it.** The extract keeps no barrier nodes (of nodes it keeps signs, trees, places, points of interest,
stops and fords), so no gate reaches the bake, and `customers` counts as yes (`paths.YES`). The station's ways are walked links like any other.

**The paid side as the map draws it.** From the walked ways on the train platforms (their nodes 2 m or more inside a platform,
at its level), a walk node by node that stops at a gate (a turnstile node, or any node of a barrier way carrying one), until it
reaches a street's way (a sidewalk, a crossing or a named pedestrian street) (`flood16.py`, `leaks16.py`):

- It gets out at two places: two corridors pass the Swanston Street gate line 5.2 and 6.5 m from the nearest turnstile, crossing
  the fence in plan with no node shared with it (-37.81837, 144.96754 and -37.81844, 144.96757). Cut there, the paid side
  closes: 85 ways of the map, which are 164 links (1.17 km) of the bake, four of them ending at a marked node.
- A deeper platform 320 m to the north (`level=-4`, "Platform 1 & 2", at -37.81545, 144.96655), whose ways at levels -3 and -2
  lead to entrances named "Entrance/Exit 2 - Swanston Street" and "Entrance/Exit 3 - Federation Square", has no gates mapped:
  a walk from it gets out at six more places, five of them 47 to 85 m from any gate and one 3.5 m beside the Degraves Street
  Subway's gate, by a footway that runs beside it. Left out of the measure.

**What leaving the paid side to walks to and from trains would change** (`effect16.py`, on `n15/own-melbourne`): from every
node within 400 m of the station off the paid side (1,327), the walk to every other, with and without the paid links. Of
1,619,812 pairs, 234,852 (14.5%) are shorter through the paid side: 10,388 by more than 10 m, 34 by more than 30 m, the most 64 m
(from -37.81798, 144.96611 to -37.81704, 144.96671: 194 m through it, 257 m without; its paid links are of ways 50193198,
50193200 and 185737819, at the Degraves Street Subway's end). None is left without a walk. So the routes take the paid side often, for a few metres each
(`fss-paid.jpg`). The bake's links also run through the gates unsplit: the Degraves Street Subway's link runs on through its
gate.

**How it could be marked.**

1. The extract keeps `barrier=turnstile` nodes (and `barrier=gate` with `fee=yes`) with their `level`, and the barrier ways
   that carry one (gate lines).
2. The bake splits walked links at gate nodes, and where a walked way crosses a gate line in plan at the same level (the
   Swanston Street corridors).
3. From each station's train platforms, the walk above, stopping at gates. If it reaches a street's way, the station's paid side
   is open as mapped: mark nothing there, and list it in the log. If it does not, mark every link it reached as paid.
4. A paid link carries a mark in the tiles; walks that neither start nor end at a train do not use it, and a walk to or from a
   train enters the paid side at a gate. This is a change of the tiles' contract and of the model's walks, yours to decide:
   the flags byte is full (walk to push), while the attributes' eighth byte is always 0 and the ends' byte uses four of its
   eight bits, so a paid bit and a gate mark have room. Without a contract change, the paid links could be left out of the
   walking network and the station's mark moved to each gate's street side: walks to trains would then end at the gates, and
   no walker would be drawn on the platforms or the concourse.

**How far the map carries this** (`stations16.py`, every train platform of each city's map, by the nearest `railway=station`
node within 400 m):

| | Sydney | Melbourne |
|---|---:|---:|
| named stations | 177 | 133 |
| with a walked way on a train platform | 117 | 26 |
| whose walk from the platforms meets a gate | 28 | 2 |
| closed by gates | 24 | 1 (North Melbourne) |
| meeting gates but open | 4 (Lidcombe, Marrickville, Rhodes, Wynyard) | 1 (Flinders Street) |

Sydney's map draws gates at 28 stations; Melbourne's at two, and at 107 of its stations no walked way runs on a platform. So the rule would mark Sydney's
gated stations, and Melbourne's only where the map is drawn as at Flinders Street; a fallback on `customers` tags alone would
mark stairs, not concourses.

### e. Passages below the street drawn at street height (`LEVEL_BURIED`, 857fcef, measured, off)

The reader's link, `0_-1:1342206686`, is in the live bake (`city`, and city4 and city5): 2.2 m from (376.6, −410.8) east-north,
-37.81730, 144.96738. Ids changed with city6. In city6 and city7 the same place holds `0_-1:779355283`, map way 1453811198
(`highway=footway`, `indoor=yes`, `level=-3`, no tunnel tag), and `0_-1:669507761` (way 1568692823, level −3), each 2.2 m,
beside the station's escalators 1453811201 and 1453811203 (`level=-4;-3`).

**What the bake does.** A way's tunnel flag comes from its tunnel tag alone (`tn`, in `facts`). A way tagged `level=-3` and
no tunnel tag is laid on the ground (`z = ('g',)`): drawn at the ground's height with no tunnel flag, so people are drawn on
it (`people.ts` skips only links with the tunnel flag), and joined like any line on the ground. `node_crossings` cuts it where
a footpath, crossing or corner of the bake's crosses it. `join_loose` joins a loose end of it to the nearest line on the
ground within 10 m, and a loose end on the ground to it.

**How many** (`n16/under16.py`, on `n15/own-<city>`, the committed code, which city7 is; walking links only):

| | Sydney | Melbourne |
|---|---:|---:|
| from ways wholly below the street (every level the tag names under 0), no tunnel flag | 1,336 links, 9.33 km, 862 ways | 640 links, 4.61 km, 455 ways |
| the same, with the tunnel flag (tagged tunnel) | 1,363, 13.16 km | 144, 1.84 km |
| indoor ways inside a station's outline, not below, no tunnel flag | 257, 2.30 km | 136, 1.09 km |
| of them with no level tag at all (could be below; the map does not say) | 9 | 23 |
| ways from under the street up to it (`-1;0`, stairs and escalators), no tunnel flag | 375, 5.70 km | 259, 5.07 km |

Most of the indoor ways in a station are at level 0 or above (Sydney 147 at 0, 59 at 1; Melbourne 57 at 0, 26 at 2): the
concourses at the street or over the tracks, rightly on the ground.

**Where they join the street with no stair, lift or escalator.** Each node where a link from a way below (no tunnel flag)
meets a walking link that is not below, by what that link is (a loose join followed to its far end):

| | Sydney | Melbourne |
|---|---:|---:|
| nodes where a link below meets one that is not (a node may count in more than one row below) | 965 | 562 |
| by a stair, lift or escalator only (or a stop's connector, or a loose join to another passage below) | 581 | 315 |
| by the map's own node, to a way not below (a footway with no level tag, mostly) | 209 | 110 |
| by a loose join of the bake's to a line on the street | 177 | 115 |
| by a footpath, crossing or corner of the bake's noded across it | 8 (4 f, 2 j, 1 c, 1 x) | 22 (12 f, 7 x, 2 r, 1 j) |

So yes: in Sydney 185 joins of the bake's and in Melbourne 137 put a passage below the street on the street where the map has
no stair, lift or escalator. Pieces of passage (links below, joined through links below) that only the bake joins to the street,
with no stair, lift or escalator and no node of the map's: 7 in Sydney (0.19 km, the largest 58 m at -33.92307, 151.18719) and
13 in Melbourne (0.69 km, the largest 189 m at -37.80921, 144.96292). The station's piece at the reader's link (39 links,
335 m, 29 ways) is joined to the street by two loose joins of the bake's, at -37.81705, 144.96737 and -37.81710, 144.96718, as
well as by its escalators.

**What marking them underground changes.** `LEVEL_BURIED` (off): a way whose level tag is wholly under 0 (`below`: `-3`,
`-2;-1`; not `-1;0`, not a bridge) is laid as a way tagged tunnel is: `z = ('t',)` and the tunnel flag, so it is drawn with no
one on it, `node_crossings` cuts it only with lines in a tunnel, and loose joins join it only to lines in a tunnel. Joins the
map makes (a shared node) stay. `test_level.py` checks it on a made-up passage under a street. On the cities
(`n16/buried-<city>` against own):

| | Sydney | Melbourne |
|---|---:|---:|
| links below with no tunnel flag, after | 8 (a way the extract reads as a bridge, level −1, at -33.92848, 151.15399) | 1 (the same, at -37.86546, 144.73954) |
| joins of the bake's from a passage to the street, after | 0 | 0 |
| links gone (joins, and lines cut where they crossed) | 660, 5.74 km | 447, 4.52 km |
| main walking piece | 50,368.2 → 50,367.1 km | 62,866.3 → 62,865.5 km |
| pieces cut from it | 10, 0.89 km | 14, 0.80 km |
| stations, stops and wharves off the main piece, after | 0 | 1 stop, -37.81166, 144.95679 |
| walks measured (pairs near what changed) longer by over 30.5 m | 32,520 of 197,244 (16.5%) | 33,697 of 124,641 (27.0%) |
| of them not reached within 300 m more | 9,974 | 22,033 |
| stations.json | one station's node renumbered (220410) | the same, byte for byte |

The walks that lengthen are those between a station's passages and the street above them: before, the bake's join went
straight up; after, the walk goes by the mapped stairs and escalators, or, for the pieces cut, does not reach. The pieces cut
are station passages whose stairs, lifts or escalators to the street are not mapped, or not joined to the street in the map:
Sydney's largest (0.51 km, 85 links, at -33.88476, 151.20625) is indoor footways at levels −1 and −2 and the escalators
between them, among a station's platforms, joined to the platforms by the bake's loose joins and with no mapped way from −1
up to 0 (`under-syd-cut-*.jpg`); Melbourne's largest two (0.20 and 0.11 km, at -37.80887, 144.96295 and -37.80882, 144.96338)
are an underground station's escalators (`-1;-2`, `-2;-3`) and its level −3 passages, under the street, joined to its
footpaths by 17 loose joins and one node of the map's, with nothing mapped from −1 to the street (`under-mel-cut-*.jpg`); a third (0.10 km at -37.81563, 144.96662) is the
level −4 platform under Flinders Street Station of item d, which has no stair of its own in the map either.

So the rule gives the right drawing (no one walks on Swanston Street over the station: `under-townhall-own.jpg` against
`under-townhall-buried.jpg`) and takes away joins that are not there, at the cost of 24 pieces of station passage, 1.7 km in
the two cities, that the map leaves with no way up. Those want their stairs drawn in the map, or a join the bake makes from
a station's passages to its entrances (the station's entrance nodes are in the state: `stations` logs 809 entrances in
Melbourne, 248 with a marked node).

### f. The guard's five at Box Hill (`BESIDE_PREV`, 46cb404, measured, off)

The five places (-37.81287, 145.14031; -37.81255, 145.14037; -37.81287, 145.14036; -37.81260, 145.14046; and -37.81327,
145.14066, the node all five walks end or start at) walk 77.3, 112.7, 73.2, 108.7 m in city5 (and 108.7 m back)
and 125.6 to 170.1 m in city6 and own.

**Why** (`n16/boxhill/trace.py`, its output `trace-own*.txt` and `trace-prev*.txt` beside it, the bake on a 1.2 km box of Melbourne's state around them, logging the guard; it gives
own's sides and walks exactly): rule 1 drops the walkers from the edges of four short service ways there (1155410979,
1155410980, 1155410981, 1157638653), one side at a time in order of way and side. Dropping side 3 of a way leaves the ends of
its side 4 dead ends (two links as built, one left), and the guard joins each to the path or crossing beside it by a short
link (`b`): 2.0 m links for 1155410979, a 2.2 m link for 1155410980. Dropping side 4 next takes those links with it, as a side
takes every connector, loose join and join at its nodes. The guard measures that drop against the network as built, which
never had the links, finds the worst walk 20.6 and 16.9 m longer, and lets it go. The five walks went by side 4 of 1155410980
and its link. City5's guard (before 5b5cbe7 and 6312160) was given a network on which those drops lengthened a walk by more
than 30 m, so it kept side 4 of both ways, and their links stayed. Rule 1 alone, against the network without it, lengthens the
five walks by 0 to 8.5 m (round 14); against city5, by 52 to 61 m.

**The change** (`BESIDE_PREV`, off): a side is judged against the network as built and also against the network as the sides
before it left it, joins made included; the shorter of the two walks to each node is the one the 30 m (`BESIDE_DETOUR`) is
measured from. So a side whose dropping would take a join made for another, and lengthen a walk by more than 30 m against the
network with that join, keeps its walkers. The second pass, which measures every walk with every side dropped against the
network as built, is unchanged.

On the box: side 4 of 1155410980 is kept ("a longer walk without it": 73.5 m), and its side 3's drop joins its end to the path
beside by a 2.2 m link; the other seven sides of the four ways are dropped as before. The five walks: 77.3, 112.8, 73.2, 108.7 m, city5's to
0.1 m. It keeps one edge, not city5's two, and a 2.2 m link in place of city5's 2.0 m ones; the walks are city5's.

On the cities (`n16/prev-<city>` against own):

| | Sydney | Melbourne |
|---|---:|---:|
| sides dropped (of those tested) | 1,474 → 1,442 (of 2,138) | 2,951 → 2,894 (of 3,960) |
| kept for a longer walk without them | 315 → 347 | 534 → 591 |
| the guard's joins | 1,144 → 1,189 | 1,971 → 2,037 |
| service ways' edges no longer walked | 100.1 → 97.8 km | 174.1 → 171.6 km |
| main walking piece | 50,368.2 → 50,371.5 km | 62,866.3 → 62,869.4 km |
| pieces cut; new dead ends; marks lost | none | none |
| walks measured over 30.5 m longer | 0 of 14,826 | 0 of 34,288 |
| walks shorter by more than 30 m (pairs); places with one over 15 m shorter | 177; 45 | 840; 105 |
| the most a walk shortens | 162.5 m (-33.83359, 150.98820) | 178.8 m (-37.90559, 144.75275) |
| stations.json | the same | the same |
| the five walks at Box Hill | | 77.4, 112.8, 73.2, 108.7, 108.7 m (city5's to 0.1 m; own 129.7, 165.1, 125.6, 170.1, 170.1) |

`boxhill-prev.jpg` shows what it keeps there: the walked edge along the townhouses' drive (red), against own (cyan).
`boxhill-city5.jpg` shows city5's links that own lacks (ids changed with city6, so all show thin red; the drive's edges thick).
No made-up test yet: the switch is measured on the cities and the box only.

### Where the bake is

city7 in `web/public/<city>/city7` of this worktree (not packed, not pinned): Sydney e57c8acd7c, Melbourne 961d66dc70, its p
tiles and stations.json those of 2206715's code, byte for byte as `n15/own-<city>`. Nothing else baked. The rules measured
here are all off in the code: `CORNER_OWN = True`, `LOOSE_KERB = False`, `LEVEL_BURIED = False`, `BESIDE_PREV = False`.

### Where things are

All in `/private/tmp/claude-501/s/061021500201/scratchpad/n16/` (scratch, cleared by a reboot):

- the runs: `<run>-<city>/` (p tiles and stations.json), `<run>-<city>.log`, `rep<run>-<city>.pkl` (the run's report, its
  sources by tile and id, and for the kerb runs the refused and moved joins), `post16-<run>-<city>.txt` (against own: the
  links by source, the reader's check of pieces, marks and walks); runs `corner` (`CORNER_OWN = 'mapped'`), `kerb` (as first
  written), `kerb2` (narrowed, refused), `kerbend` (narrowed, `'end'`), `kerb3` (`'end'`, street edges left alone), `kerb4` (`'move'`),
  `buried` (`LEVEL_BURIED`), `prev` (`BESIDE_PREV`); `run16.py`, `run.sh`, `post16.sh`; own is `../n15/own-<city>`, and the state `../n14/state2-<city>.pkl`
- city7: `bake7.sh`, `bake7-<city>.log`, `compare7.py`, `compare7-<city>.txt`
- a: `marks16.py`, `moved16.py` (marks that move to another node), `gone16.py` (links gone at random, for pictures)
- b: `kerbpick16.py CITY K SEED RUN` (the refusals by source and kind, and some at random)
- c: `areas16.py`, `across16.py`, `across-<city>.json/.pkl/.log`, `across-sites-<city>.txt`, `pic_across16.py`
- d: `fss/` (the extract around the station, `fss16.py`, `flood16.py`, `leaks16.py`, `effect16.py`, `stations16.py`,
  `stations-<city>.json`)
- e: `under16.py CITY RUN REPORT OUT` (links below the street by group and tunnel flag, and what they meet), `under-<run>-<city>.txt/.pkl`,
  `piece16.py` (the pieces below and their joins), `piece-own-<city>.txt`, `pic_under16.py`
- the pictures, `pics/`: a `corner-oxford.jpg`, `corner-syd-random.jpg`, `corner-mel-random.jpg`, `corner-mel-cut1.jpg`,
  `corner-mel-cut2.jpg`; b `kerb-glebe-kerb2.jpg`, `kerb-glebe-kerbend.jpg`, `kerb-syd-cut.jpg`, `kerb3-syd-sample.jpg`; c `area-edge.jpg`, `area-shrine.jpg`, `area-mel99.jpg`, `area-mel339.jpg`, `area-syd197.jpg`, `area-syd635.jpg`,
  `area-syd15.jpg`; d `fss-paid.jpg`; e `under-townhall-own.jpg`, `under-townhall-buried.jpg`, `under-syd-cut-own.jpg`,
  `under-syd-cut-buried.jpg`, `under-mel-cut-own.jpg`, `under-mel-cut-buried.jpg`; f `boxhill-city5.jpg` (city5's links own lacks, red; ids changed with city6, so every link shows, the
  drive's edges thick), `boxhill-prev.jpg` (what `BESIDE_PREV` keeps, red)
- f: `boxhill/trace.py` (the bake on a box around Box Hill, logging the guard; `PREV=1` for the switch)

## 10 December 2026: round 17: your decisions on f and b applied, and four builds measured: kerb joins carried out of the road (with a guard), passages below the street joined to their entrances, a second pass of loose joins, lines down pedestrian areas

`BESIDE_PREV` and `LOOSE_KERB = 'move'` are on, as you decided (f and b). The builds you asked for are behind switches, all
off, each measured on the state city7 was baked from, against a run of the code with the two decisions on (base). Nothing
is baked, packed, pinned, pushed or merged; city7 is as it was.

| Commit | What |
|---|---|
| a300662 | `BESIDE_PREV = True` and `LOOSE_KERB = 'move'`, as you decided; the made-up Box Hill test |
| 8079e73 | two switches, both off: `BURIED_UP` (e) and `LOOSE_TWICE` (a) |
| b45ebd2 | `LOOSE_KERB = 'carry'`, to measure (b) |
| 95339be | `PLAZA_SPINE`, off: lines down the middle of pedestrian areas (c) |
| 2e11388 | `plaza_spines`: a line `Net.add` does not lay (under 5 cm) is not noded |
| 3657f5b | `plaza_spines`: an area's number is its place among all the state's areas, in a box too |
| 132e3b5 | `'carry'` keeps a join along the street whose two lines leave it on either side |
| 28876b2 | `PLAZA_SPINE`: no stretch laid along a walking line already there |
| 92f43b3 | `plaza_spines`: two links with the same ends weigh as the shorter, not their sum |
| 2315177 | `LOOSE_TWICE`'s second pass counts lines as met only where they share a node |
| 1b2d550 | `KERB_GUARD`, off: the carry's refused joins kept where the walk round is long |
| (last) | this note |

The tests: 323 in `tools/bake/tests`, all pass (`test_plaza.py` is new; `test_paths.py`, `test_kerb.py` and `test_level.py`
gain the new switches' cases). The bake's settings: `BESIDE_PREV = True`, `LOOSE_KERB = 'move'`, `CORNER_OWN = True`, and off
`LEVEL_BURIED`, `BURIED_UP`, `LOOSE_TWICE`, `PLAZA_SPINE`, `KERB_GUARD`. With them the bake differs from city7's code only by
the two decisions.

### The new baseline: `BESIDE_PREV` and `LOOSE_KERB = 'move'` on (a300662)

Both are on in the code, as you decided. `n17/base-<city>` is a300662's code run on the state city7 was baked from; every
measure below is against it. Against `n15/own-<city>` (city7's code), checked by the reader:

| | Sydney | Melbourne |
|---|---:|---:|
| pieces cut from the main walking piece | 0 | 0 |
| marked nodes left with no walked link | 0 | 0 |
| walks measured longer by over 30.5 m | 0 of 339,383 pairs | 0 of 703,581 |
| walks over 30 m shorter | 177 pairs | 840 pairs |
| joins along a carriageway taken to a crossing's end | 735 | 1,187 |
| joins along a carriageway kept, as no crossing's end serves | 394 | 827 |

These are round 16's figures for the two rules: walks over 30 m shorter in the same 177 and 840 pairs. **f.**
`test_paths.py` gains `test_a_side_that_takes_a_join_made_for_the_other_is_judged_with_the_join`, a made-up drive with a
footway across its mouth and a path at its far end. One side's dropping makes a join that the other side then takes, so
that side is kept for a longer walk without it. With `BESIDE_PREV` off, both sides are dropped and the test fails.

### b. Carrying a line out of the road (`LOOSE_KERB = 'carry'`, b45ebd2 and 132e3b5, measured, off)

`'carry'` is `'move'` with one more step. Where a loose join runs along a carriageway inside it and no crossing's end
serves, the join is refused if the line is carried out of the road. A line is carried out if it meets a walked line outside
the casing within `LOOSE` of its end already (`met`: Glebe Point Road's footways cross the footway beside it). It is also
carried out if the nearest point outside the casing, within `LOOSE`, on a walked line that is not a street's edge (a
crossing's end among them) can be joined to it (`join`). That join may run neither along the kerb nor across the
carriageway. Where neither exists, the join is laid as before. `test_kerb.py` checks Glebe Point Road's two footways
(A's join refused as A meets the north footway; B's, across the road, kept) and two lines drawn in the road (each joined to
the footway beside it, none along the kerb).

**The first run, and what it showed.** On the cities (`n17/carry-<city>` against base) it refused 320 joins in Sydney (230
met, 90 joined beside) and 708 in Melbourne (499, 209), keeping 74 and 119 as before. It cut 2 pieces in Sydney (21 m) and
1 in Melbourne (27 m), and left one stop with no walked link. Walks over 30.5 m longer: 2,759 pairs at 111 places in Sydney
and 5,065 at 137 in Melbourne. One case was a flaw of the rule. At -33.87418, 151.25537, a mapped flight of steps and a path
meet the street from either side and end in it 6 m apart. The kerb join between their ends was their only way across, and
`'carry'` refused it because each line meets the footway on its own side: a walk there grew 204 m (`carry-syd-longer.jpg`).
132e3b5 keeps such a join (counted): where the join's other line ends at it and is itself carried out of the road, and the
two places they leave it lie on either side of the carriageway's middle line, the join is the way across. A made-up test
(two footways from either side, ending just past the middle line) fails without it.

The other cut was at -37.75079, 144.98804 (`carry-mel-cut.jpg`), footpaths at a stop in the middle of the road. The carry
took a crossing's join away from them to a footway beside the road and refused another, so the stop's footpaths (27 m)
were left off the main piece and the stop lost its walked link.

**With 132e3b5** (`n17/carry2-<city>` against base):

| | Sydney | Melbourne |
|---|---:|---:|
| joins along the kerb refused, the line meeting a walked line beside it | 148 | 409 |
| refused, the line joined to a walked line beside it | 86 | 199 |
| kept as the way across (132e3b5) | 86 | 100 |
| kept, as no crossing's end serves and no carry exists | 74 | 119 |
| pieces cut from the main walking piece | 2, 21 m | 1, 27 m |
| marked nodes left with no walked link | 0 | 1 |
| walks over 30.5 m longer | 1,238 pairs at 38 places | 3,074 pairs at 64 places |

The steps at -33.87418, 151.25537 keep their way across. Glebe Point Road's joins are refused as before
(`carry-glebe.jpg`). Sydney's two cut pieces are 11 m at -33.81784, 150.80782 and 10 m at -34.04114, 151.10874; Melbourne's is the stop in the
road at -37.75079, 144.98804 as before.

What is left is one kind of place. A line runs from a footway into the road and stops there, and its join along the kerb to
a line in the road was the way on across. The line meets its own footway or is joined to it, so the carry counts it as out
of the road. The line it would join does not end where the join meets it, so the way-across test does not apply. The five
worst in Sydney are all of this kind:

- -33.72580, 150.72149 (`carry2-syd-a.jpg`): two mapped crossings at a side street's mouth, each ending in the road, were
  joined to each other along it (red). The carry joins each to its own footway (green), and the way across the mouth is
  gone: 148 m longer.
- -33.77494, 151.00128 (`carry2-syd-b.jpg`): a mapped path from the west footway runs into the road and stops between its
  lanes; its join along the road to the bake's footpath at the side street's mouth was the way on. Walks there are no
  longer reached within 300 m more.
- -34.05621, 150.72496 and -34.06302, 150.79843 (`carry2-syd-c.jpg`, `carry2-syd-d.jpg`): at two roundabouts, the bake's
  crossing from the footway ends in the road short of the splitter island; its join along the kerb to the island's
  footpath was the way on. 125 m and 128 m longer.
- -34.01720, 151.02634 (`carry2-syd-e.jpg`): a mapped path from the east ends in the road; its join along the kerb to the
  bake's corner across the junction was the way on. 132 m longer.

**The guard (`KERB_GUARD`, 1b2d550, measured, off).** It catches such places by the walk, whatever their shape.
`kerb_guard` takes each join the carry refused and, on the network built without it, walks from the line's end to the
point the join would have met. Where that walk is longer than the join by more than `KERB_DETOUR` (30 m), or there is
none, the join is kept as before, in a second build. A walk that went by one refused join is then at most 30 m longer. A
made-up test (a footway whose kerb join reaches a path in the road that nothing else reaches) fails without it; on the
made-up street Glebe Point Road's A stays refused, as B's join reaches the same point within 7 m.

On the cities (`n17/guard-<city>`, with `'carry'`, against base):

| | Sydney | Melbourne |
|---|---:|---:|
| joins the carry refused that the guard keeps | 26 of 234 | 131 of 608 |
| joins along the kerb still refused: the line meeting a walked line beside it; joined to one | 125; 83 | 304; 173 |
| kept as the way across (132e3b5) | 86 | 100 |
| pieces cut from the main walking piece | 0 | 0 |
| marked nodes left with no walked link | 0 | 0 |
| walks over 30.5 m longer | 0 of 92,125 pairs (the most 28.0 m) | 0 of 280,064 (the most 29.8 m) |
| new dead ends (a place with two walked links before and one after) | 116, 0.6 km, none over 50 m | 293, 1.6 km, none over 50 m |

The five Sydney places above are among the joins kept, and Melbourne's stop in the road is reached again. Glebe Point Road's two
joins stay refused. The new dead ends are where a join along the kerb is refused: the line's end in the road, as at Glebe
Point Road, now ends there. The guard's second build is the one `LINK_FOOT` already makes (it keeps 1 link in Sydney and 7
in Melbourne), so the guard adds one walk graph and its walks, not a build.

### e. Joining the passages `LEVEL_BURIED` cuts to their station's entrances (`BURIED_UP`, 8079e73, measured, off)

`BURIED_UP` (with `LEVEL_BURIED`) runs after the bake's other joins. It takes each piece off the main walking piece that
holds a way wholly below the street (`below`). It joins the piece's node nearest to an entrance (an `entrance` stop of the
state whose node is on the main piece, within `BURIED_REACH`, 150 m) to that entrance's node. The join is one straight
link, laid in a tunnel as a lift's shaft is (the tunnel flag, so no one is drawn on it). Its source is a stop's connector's
(`('s', stop, 12)`). `test_level.py` checks it on the made-up passage under a street. On the cities (`n17/up-<city>`
against base):

| | Sydney | Melbourne |
|---|---:|---:|
| pieces joined to an entrance | 18 (1.73 km of way below) | 33 (1.85 km) |
| the joins | 594 m; median 23.7 m, 3 over 50 m, the longest 110.1 m | 1,125 m; median 28.8 m, 7 over 50 m, the longest 87.2 m |
| pieces below with no entrance within 150 m | 4: 100 m and 7 m at -33.71411, 150.31028; 39 m at -33.90711, 151.18075; 8 m at -33.92976, 151.14035 | 2: 243 m at -37.80669, 144.94153; 116 m at -37.93075, 144.67038 |
| links closed (the joins `LEVEL_BURIED` takes away) | 660, 5.74 km | 447, 4.52 km |
| pieces cut from the main walking piece | 6, 0.17 km (round 16 without the joins: 10, 0.89 km) | 0 (round 16: 14, 0.80 km) |
| marked nodes left with no walked link | 0 | 0 |
| walks measured longer by over 30.5 m | 29,618 of 197,166 pairs (15.0%); over 100 m 11,974 | 26,694 of 124,611 (21.4%); over 100 m 8,619 |
| of them not reached within 300 m more | 5,669 (round 16: 9,974) | 168 (round 16: 22,033) |

Melbourne keeps every station passage, and its main walking piece grows by 2.1 km: the joins also reach pieces that were off
the main piece before `LEVEL_BURIED`, among them the subway under Flinders Street Station's platforms. The two left unjoined
(243 m and 116 m) were off it before as well. Of Sydney's six cut pieces, three hold a way below with no entrance within
150 m: the pair at -33.71411, 150.31028 (101 m and 7 m) and 8 m at -33.92983, 151.14038. The other three hold no mapped way below the street, which is what `BURIED_UP` looks for. One is a street's walked edge,
laid in the tunnel with its street, whose level tag is below ground (27 m, -33.86832, 151.19650). The other two are on the
ground and were joined before only to a passage that is now laid in the tunnel: two short paths (17 m, -33.88412,
151.20647) and a flight of steps (10 m, -33.79742, 151.18122). I traced the first two on boxes (`trace_up17.py`).

The walks that lengthen are, as in round 16, those between the street and the passages under it. Before, the bake's joins
went straight down; now the walk goes by the mapped stairs and escalators, or by the one join to an entrance. Sydney's walks
not reached within 300 m more are mostly within large pieces that now reach the street at one place only. At
-33.88367, 151.20663 against -33.88443, 151.20624, among a station's level −1 and −2 passages, the piece of 516 m has one
join, of 32 m, at -33.88328, 151.20714 (`up-syd-cut.jpg`, where the long straight green lines are joins). Another
example is a station's passages under a street at -33.797, 151.181 (`up-syd-unreached.jpg`). That piece is joined to the
street by the map's own stairs, and its walks to the street now go by them. A join to every entrance within reach would
shorten these; the rule makes one per piece, the nearest, as you asked.

Some walks get shorter (31,263 pairs in Sydney, 13,741 in Melbourne). The join goes straight to an entrance where base's way
up went round: 232 m shorter between nodes 5 m apart at -33.90617, 151.20253, and 225 m at -37.81215, 145.24873. These are
walks within a station, between its passages and the street above them.

Pictures: `up-townhall.jpg` (Town Hall station: the bake's joins from Swanston Street down to the concourse are gone, red;
the concourse reaches the street by its mapped stairs, so it needs no join); `up-flinders.jpg` (south of Flinders Street at
Swanston Street: the subway under the station's platforms, off the main piece in base as well (`check-flinders-base.jpg`),
now joined to its entrances, green; one short piece of it stays off, magenta); `up-mel-cut.jpg` (round 16's largest Melbourne cut, at
-37.80887, 144.96295, joined to the entrance at the corner); `up-syd-cut.jpg` (Sydney's largest, at -33.88476, 151.20625);
`up-syd-unreached.jpg`.

### a. The narrower corner rule with a second pass of `join_loose` (`LOOSE_TWICE`, 8079e73 and 2315177, measured, off)

`LOOSE_TWICE` runs `loose_joins` again after the first pass's joins are laid, over the ends the first left loose, with
those joins among the lines an end may join. Its counts are added to the first pass's; the refusals (across water, across a
track) are counted again for the ends judged twice. `test_paths.py` checks it on a made-up end whose only line within
`LOOSE` is a join the first pass lays.

**First run: no piece mended.** With `CORNER_OWN = 'mapped'` (`n17/twice-<city>` against base) the second pass joined 1,464
ends in Sydney and 3,204 in Melbourne, but every piece round 16 cut stayed cut: 5 in Sydney (0.11 km) and 20 in Melbourne
(4.05 km, the same two over a kilometre). I traced, on a box, one of the ends round 16 named at Melbourne's largest
(-37.89895, 145.34786, `twice-mel-cut1.jpg`). A crossing ends on a footpath 0.9 m short of the footpath's end, on the line
but not cut into it. `loose_joins` counts two lines as met already where they lie within `SNAP` of each other, so the
crossing's end and the footpath's end each counted the other as met. The first pass joined the crossing's end to a footway
10 m off; the footpath's end, 0.13 m from that join, was met already in both passes and never joined.

2315177 changes the second pass alone: there two lines count as met only where they share a node (an end, or a point either
is cut at), and an end lying on a line that is not cut there has that line cut at it and joined. A made-up test (a footpath
whose end lies 0.9 m past a crossing ending on it) fails without it.

Measured, that footpath is now joined to the main piece, but it was never part of the 1.84 km piece. It belongs to street
28084230, and was off the main piece in base as well, in a piece of 0.76 km. Round 16's account of the largest cut, three
ends lying by loose joins, was wrong about this end; what does cut that piece is below.

| | Sydney, first run | Sydney, 2315177 | Melbourne, first run | Melbourne, 2315177 |
|---|---:|---:|---:|---:|
| ends joined by the second pass | 1,464 | 5,543 | 3,204 | 10,484 |
| pieces cut from the main walking piece | 5, 0.11 km | 3, 0.07 km | 20, 4.05 km | 12, 3.41 km |
| marked nodes left with no walked link | 4, each moved 2.8 m or less to another node | 5, the same | 31, each moved 6.4 m or less | 35, each moved 6.4 m or less |
| walks over 30.5 m longer | 989 pairs at 53 places | 550 pairs at 34 places | 14,203 pairs at 691 places | 11,855 pairs at 547 places |
| of them not reached within 300 m more | 455 | 327 | 5,277 | 4,131 |

The mend brings back 8 of Melbourne's 20 cut pieces, among them 463 m at -37.90731, 145.32443, and joins to the main piece
the footpath above, which was off it in base. (2315177's message calls -37.89895, 145.34786 the largest piece; it is not.) The two largest are still cut, for another reason. At the largest's north end (-37.89948, 145.34704, `twice2-mel-cut1n.jpg`), the main road
(24520079, secondary) is tagged `sidewalk=separate` on both sides, but only its north footway is mapped. `on_mapped` takes
the south side as walked on a mapped footway and leaves out the corner round the junction, and that corner and the
crossing from it were the side street's only way to the north footway. No end is loose there for a second pass to join. The
second largest (1.18 km) is a cul-de-sac (35893731) whose one junction, at -37.89966, 145.33225, has its other arms tagged
`separate` too; I have not traced which footway it would need. `on_mapped` could count a side tagged `separate` only where a mapped
footway lies along it, as it already does for a side the bake gives a footpath (reason 1); that would likely keep both
corners. I have not built or measured it.

In Sydney the mended second pass mends the two pieces that had loose ends (-34.02748, 150.84920 and -33.85305, 150.88466:
in each, a footpath and the crossing at its end). The three it leaves have no loose end a join can reach: a closed ring of
footpath in the road at a junction (29 m, -33.76642, 151.04863, `twice-syd-cut.jpg`, crossed only by the corner the rule
leaves out); a short street between two junction nodes, walked on both edges, whose two edges have the same ends and so
make a ring (11 m, -33.81565, 151.15191); and two footpaths on an island whose ends find no line a join may reach (15 m,
-33.75724, 150.94073).

**Rosebud Lane: what reading `sidewalk=left` on a divided carriageway as "the right side is the median, not walked" would
change.** Oxford Street at Rosebud Lane's mouth is a divided road. Its carriageway there (575673664, primary, one way,
`sidewalk=left`; its twin across the median is 784006828) has a footway on its left and nothing on its right, which is the
median. The bake reads a side tagged without a footway as walked on its edge (`walkedge`), so `on_mapped` takes that arm
as walked on its edge, and `CORNER_OWN = 'mapped'` keeps the corner across Rosebud Lane's mouth. The edge it counts is not
walked in either bake: the twin rule drops the median side (`('r', 575673664, 3)` lays no walked link).

Read as "the median, not walked", with `CORNER_OWN = 'mapped'`, on a box 1 km across at -33.882906, 151.220563
(`median17.py`, `box17.py ... median`): the corner across Rosebud Lane's mouth (`('c', 247778930, 7)`, 9 links) is left
out, and nothing else in the box changes (`rosebud-median.jpg`, `rosebud-zoom.jpg`). Across the cities, the halves of
divided carriageways whose median side the bake reads as walked on its edge number 2,398 in Sydney (186.8 km) and 4,154 in
Melbourne (295.6 km). Most have their kerb side tagged `separate` (Sydney 1,136, 94.9 km; Melbourne 3,487, 238.4 km) or a
footway (965, 69.8 km; 757, 61.1 km); both sides are `no` on 422 (29.0 km) and 380 (27.4 km). Under `'mapped'`, each of
these at a junction's arm keeps the corner across a side street's mouth, as at Rosebud Lane. I have not measured the reading
across the cities; it would be one more switch in `on_mapped`, and its measure would be like `'mapped'`'s.

### c. Pedestrian areas: lines down their middles (`PLAZA_SPINE`, 95339be and four mends, measured, off)

`plaza_spines` runs after `join_loose`. It takes each pedestrian area (`S['AREAS']` class `plaza`) of `PLAZA_MIN` (50 m²)
or more and finds the points where walked lines meet it, as round 16's measure did (an end within `PLAZA_NEAR`, 1.5 m, the
line leaving it, or where a line crosses its outline more than 3 m from an end; 150 at most). An area is left out:

- on a bridge or deck (`bridge` other than `no`, `man_made=bridge`, `location=roof` or `rooftop`, `building=roof`), or in
  a tunnel;
- met by a line off the ground (a deck's or a tunnel's);
- at another level than a way that meets it (their `level` tags share no value; a way with none is at 0);
- met at fewer than two points;
- where every two points that see each other across it are already within `PLAZA_GAIN` (30 m) of the straight line by
  walking, so a middle would add nothing.

Each other area's middle is its skeleton: the edges of the Voronoi diagram of its outline, segmented, that lie inside it
(the area less the buildings standing in it that cover under half of it). Branches shorter than 1.5 times the half width
where they fork (`SPUR_K`) are cut back as spurs, round after round; where every branch at a fork is a spur, the longest
stays. Each point is joined straight to the nearest vertex of the middle it can see, and the branches no point needs are cut
away. The middle is laid as walking lines of kind `mall` on the ground (source `('p', area, 13)`), the joins to the points as
`('p', area, 14)`. A stretch of either within `PLAZA_ALONG` (0.5 m) of a walking line on the ground already there is not
laid; an end that lands within that of one is put on it. Where a laid line crosses a walking line on the ground, both are
cut there and meet.

`test_plaza.py` checks it on a made-up 40 by 20 m area with a footway meeting each end: the middle is the long axis (20 m,
no spurs), laid and joined to both points; left out at level 1 and on a bridge, laid at level 0; with a footway already
down the middle, only the two pieces beyond its ends are laid, and the walk across is 40 m.

The mends found while measuring: 2e11388 (a line under 5 cm is not added), 3657f5b (an area's number is its place among
all the state's areas, so a box and the city agree), 28876b2 (no stretch laid along a walking line already there: the first
run laid one over a mapped way, and the two, with the same ends, weighed as their sum in the measure's walk graph, so walks
looked longer), 92f43b3 (the walk graph `plaza_spines` judges gains on takes the shorter of two links with the same ends; see the
note on duplicate links below).

**On the cities** (`n17/spine2-<city>` against base; the walks across areas by `across17.py`, as round 16's `across16.py`
but taking the shorter of two links with the same ends, and the pieces joined counted once):

| | Sydney | Melbourne |
|---|---:|---:|
| areas given lines | 83 | 85 |
| metres laid | 19,499 | 16,729 |
| left out: on a bridge or deck; in a tunnel | 7; 6 | 19; 1 |
| left out: met off the ground | 133 | 65 |
| left out: at another level than a way that meets it | 44 | 13 |
| left out: met at fewer than two points | 209 | 134 |
| left out: walked across within 30 m of straight already | 411 | 321 |
| left out: no middle found | 1 | 0 |
| pairs of points that see each other across a laid area | 1,954 | 2,299 |
| of them walking more than 30 m farther than straight: before, after | 405, 71 | 870, 162 |
| with no walk (within 3 spans and 2 km): before, after | 14, 4 | 465, 89 |
| pairs shorter; by median, 90th percentile, most | 923; 9.8, 331.4, 2,015.8 m | 781; 16.7, 206.0, 835.0 m |
| pairs longer | 2, by 0.6 and 7.2 m (the measure's, below) | 60, by 0.5 to 0.8 m |
| pieces joined to the main walking piece | 4, 1.73 km | 23, 1.97 km |
| the reader's check: pieces cut, marks lost, walks over 30.5 m longer | 0, 0, 0 of 179,613 pairs | 0, 0 (two marks move 0.4 m or less to a node a laid line makes), 0 of 151,992 pairs |

The pairs longer are the measure's error, not the network's. It places a point on a link by its share of the link's
plan length, and where a laid line cuts a link on a slope, the pieces share its length along the ground otherwise: at
-33.73258, 150.31207 a mapped path rises 44 m in 42 m of plan, and cut into three it puts one point 7.2 m farther along. Melbourne's 60 are of under a metre, at three areas. The reader's check, which measures between nodes, finds
no walk in Sydney longer by more than 0.8 m. In Melbourne it finds walks to one node 7.8 m longer, at -37.81623, 145.19324.
There `join_apart`, which runs after `plaza_spines`, laid a 6.6 m join from a crossing's end to a mapped path. With the
area's middle laid, the walk round is short enough that the join is not laid, and the walk goes 11 m by the middle instead.

Sydney's largest gain is round 16's strip at -33.61503, 150.74773: 553 m of middle down it, 2,015.8 m off the walk between
two of its points. The largest piece joined is round 16's too (1.51 km at -33.93717, 151.16402, by two areas beside it).
Four count sites stand in laid areas: George Street between Barlow Street and Hay Street (45) moves from 6.1 m off a link
to 0.9 m, on the middle laid down George Street (`spine2-syd7.jpg`, area 7, 1.4 km laid); the other three (21, 41, 110)
were within 3 m of a link before and stay so.

**The Edge's terrace** (area 122, 1,498 m², at -37.82443, 144.94496; `spine2-edge.jpg`). The middle runs the terrace's
length between the promenade and the building, 147.5 m with its joins, and is joined to 8 of the 10 points where walked
links meet it. Of the 15 pairs of
points that see each other across it, 4 walked more than 30 m farther than straight before and none does now; the most a
walk shortens is 567.0 m. The counts 58031 and 58032 ("Edge, Marina, path, Left" and "Right") stood 3.6 and 3.3 m from a
walked link before; the middle passes 0.9 and 0.7 m from them.

**The Shrine of Remembrance's north forecourt** (area 37, 4,180 m², at -37.82959, 144.97302; `spine2-shrine.jpg`). The
forecourt is a cross. Its middle runs down the long arm from the north steps to the south steps, 243 m with the joins to
all 17 points where walked links meet it. It joins the five pieces of steps that stood off the main walking piece (155 m),
and the 111 pairs of its points that had no walk within 2 km have one now. 59024 ("Shrine Of Remembrance, path, northwest,
north") stood 7.3 m from a link before and stands 0.2 m from the middle. 59595 ("Countline 1") stood 37.0 m from any link
and stands 14.8 m from the middle: it is in the cross's west arm, which no walked link meets, so no branch of the middle
runs into it (a branch is kept only where a point needs it).

Of the 11 count sites standing in Melbourne's laid areas, 5 were within 3 m of a walked link before and 10 are now; 59595 is
the one that is not. The others that come nearer: 58798 (13.2 m to 1.1 m), 137 (7.6 m to 2.4 m), 58825 (1.6 m to 0.3 m),
49129 (2.0 m to 0.1 m). Melbourne's largest gains are round 16's: the 289 m² area at -37.79608, 145.12433 (835.0 m, with
18.7 m laid) and the campus mall at -37.84806, 145.11506 (621.0 m; of its pairs, 83 walked more than 30 m farther than
straight before and 4 do now). The largest piece joined is 475 m, at -37.83068, 144.97298.

What the lines are not: they are drawn where the area's shape puts them, not where people walk. In a wide square the middle
may be one line where people spread across, and in a cross like the Shrine's it leaves the arms no point reaches. They are
kind `mall`, walked, not ridden, laid on the ground as a mapped path is.

### d. Flinders Street's paid side

Deferred, as you decided; nothing built.

### Links with the same two ends: round 16's area measure overstated its gains

scipy builds a sparse matrix from (value, (row, column)) by summing the values that share a row and column. A walk graph
built that way weighs two links with the same two ends as one link as long as both. Such links are common: 28,525 of
Sydney's walked links in base (1.46%, 1,650 km) share both ends with another, and 34,144 of Melbourne's (1.02%). Most are
of kind street: a street's two walked edges with the same ends (as at -33.81565, 151.15191). The bake's own walk graph (`WalkGraph.reach`), the reader's measure (`n9/beside_check2.py`) and the model's walks (`assign.py`, which
builds its matrix from an index pointer, so each entry stays a link of its own: scipy's dijkstra then takes the shorter)
are not affected. These were built that way:

- round 16's `across16.py`: its walks round pedestrian areas were too long wherever they used such a pair, so the gains in
  round 16's c are too large there. `across17.py` takes the shorter, and its figures in c above replace them;
- `plaza_spines`'s own judgement of which areas gain (92f43b3);
- the model's `push_gaps` (`tools/movement/modellib/assign.py:137`), which sums them, runs only on bakes made before bit 7
  (riders walk their bicycles here) and so not on city7.

The bake's `connected_components` calls sum them too, but only to find pieces, where a sum does no harm.

### Where the bake is

city7 in `web/public/<city>/city7` of this worktree, untouched (Sydney e57c8acd7c, Melbourne 961d66dc70). Nothing baked
this round. The switches measured here, each off: `LOOSE_KERB = 'carry'` with `KERB_GUARD = True` (b), `LEVEL_BURIED` with
`BURIED_UP` (e), `CORNER_OWN = 'mapped'` with `LOOSE_TWICE` (a; it still cuts 3.4 km in Melbourne), `PLAZA_SPINE` (c).

### Where things are

All in `/private/tmp/claude-501/s/061021500201/scratchpad/n17/` (scratch, cleared by a reboot):

- the runs: `<run>-<city>/` (p tiles and stations.json), `<run>-<city>.log`, `rep<run>-<city>.pkl` (the run's report, its
  sources by tile and id, the kerb joins refused, moved, kept, carried, kept as the way across and kept by the guard, the
  area middles' report, the joins up from below), `post17-<run>-<city>.txt` (against base: the links by source, the reader's
  check of pieces, marks and walks); runs `base` (the two decisions on), `up` (`LEVEL_BURIED` and `BURIED_UP`), `carry`
  (b45ebd2), `carry2` (with 132e3b5), `guard` (`'carry'` and `KERB_GUARD`), `twice` (`CORNER_OWN = 'mapped'` and
  `LOOSE_TWICE`, first), `twice2` (with 2315177), `spine` (first), `spine2` (with the mends); `run17.py`, `run.sh`,
  `post17.sh`; the state is `../n14/state2-<city>.pkl`
- b: `carrypick17.py CITY K SEED` (`RUN=` the run; the refusals by kind and source), `guardtry17.py` (the guard's made-up
  street)
- e: `trace_up17.py CITY LAT LON HALF` (on a box: whether the links by a place are on the main piece when `BURIED_UP` looks)
- a: `trace_twice17.py` (both passes of `loose_joins` at a place, on a box), `pieceof17.py CITY RUN TILE:ID...` (the piece a
  link is in), `median17.py`, `box17.py` (Rosebud Lane)
- c: `plazatags17.py` (the areas' tags, `plazatags-<city>.pkl`), `across17.py CITY BASE RUN OUT REP` (the walks across
  areas; `across-spine2-<city>.json/.log`), `pic_spine17b.py` (`DIR=`, `REPS=`; the area's middle and the counts)
- any run: `near17.py CITY LAT LON R RUN...` (the walked links by a place; `ALL=1` for the unwalked too),
  `offnear17.py CITY RUN LAT LON HALF` (those off the main piece), `pic17.py` (A's stretches B lacks red, B's A lacks green;
  `carry` mode rings the kerb refusals), `dups17.py` (links with the same two ends)
- the pictures, `pics/`: b `carry-glebe.jpg`, `carry-syd-join.jpg`, `carry-mel-join.jpg`, `carry-syd-longer.jpg`,
  `carry-mel-cut.jpg`, `carry2-syd-a.jpg` to `carry2-syd-e.jpg`; e `up-townhall.jpg`, `up-flinders.jpg`,
  `check-flinders-base.jpg`, `up-mel-cut.jpg`, `up-syd-cut.jpg`, `up-syd-unreached.jpg`; a `twice-mel-cut1.jpg`,
  `twice2-mel-cut1n.jpg`, `twice-syd-cut.jpg`, `rosebud-median.jpg`, `rosebud-zoom.jpg`; c `spine2-edge.jpg`,
  `spine2-shrine.jpg`, `spine2-syd7.jpg`

## 10 December 2026: city8, with the kerb carry and its guard, passages laid below the street and joined up, and lines down pedestrian areas

City8 is baked in both cities from 5e26fd9, each from the state city7 was baked from, with round 17's three decisions on
(b, e, c) beside `BESIDE_PREV` and the crossing ends (`'move'`, which `'carry'` includes). The corner rule (a) stays off.
Nothing is committed into `web/public`, and nothing is packed, pinned, pushed or merged.

| Commit | What |
|---|---|
| 5e26fd9 | the bake's rules: `LOOSE_KERB = 'carry'` and `KERB_GUARD`, `LEVEL_BURIED` and `BURIED_UP`, `PLAZA_SPINE`; `plaza_tags` |
| (last) | this note |

The tests: 324 in `tools/bake/tests`, all pass (`test_plaza.py` gains a test of `plaza_tags` on a small extract it writes; the
three tests that held the rules off now hold them on).

**The areas' tags.** `PLAZA_SPINE` leaves out an area on a bridge or deck, or at another level than the ways that meet it, by
tags that `osm_extract` drops (level, layer, bridge and the rest). Round 17's runs read them from the extract by a scratch
script. 5e26fd9 makes that the bake's: `plaza_tags` reads them from `GEO/osm/city.osm.pbf`, as `carpark_outlines` does the car
parks, the state keeps them from now on, and `paths.py tiles` reads them from the extract when the state has none, as city7's
state has not. On both cities it gives the same areas, tags and outlines as round 17's runs used (999 and 741 areas).

**For your rebake.** `paths.py tiles` now reads the city's extract, `.geo/<city>/osm/city.osm.pbf` relative to where it
runs (the state's `GEO`), for the pedestrian areas' tags. Without it the bake logs "no OpenStreetMap extract" and goes on
with no tags, and its p tiles will differ from city8's. The log line to look for is "pedestrian areas' tags 999" in Sydney
and "741" in Melbourne. The extracts are those of 4 December: Sydney's sha256 ce480d2d…f9454, the same file as the main
checkout's; Melbourne's e86536516983c9ce76b24ca6c25b59adccfee8efbc7e559f65078d981a495e93, which the main checkout does not
have at that path (mine is at `.geo/melbourne/osm/city.osm.pbf` in this worktree, to read or clone).

### City8

`/private/tmp/claude-501/s/061021500201/scratchpad/n18/bake8.sh` copied city7 to `web/public/<city>/city8` with `cp -cR` and
ran `paths.py tiles` into it from `n14/state2-<city>.pkl` (the state city7 was baked from), at 5e26fd9 with a clean tree; both
cities at once.

| | Sydney | Melbourne |
|---|---:|---:|
| city8's version (`meta.json` v) | 9d1556aeba | ea750b0a52 |
| city7's | e57c8acd7c | 961d66dc70 |
| p tiles that differ from city7's | 730 of 4,364 | 1,049 of 3,769 |
| other files that differ | `meta.json`, `stations.json` and their `.gz` | the same |
| the bake's time, peak memory | 24 min 14 s, 10.7 GB | 34 min 31 s, 17.9 GB |

Everything else in city8 is city7's, copied. The three rules in the bake, against round 17's measures of each alone:

| | Sydney, city8 | Sydney, measured | Melbourne, city8 | Melbourne, measured |
|---|---:|---:|---:|---:|
| joins along the kerb refused: meeting a walked line beside it; joined to one | 125; 83 | 125; 83 | 304; 173 | 304; 173 |
| kept as the way across; kept by the guard | 86; 26 | 86; 26 | 99; 132 | 100; 131 |
| pieces below the street joined up to an entrance; with none within 150 m | 18; 4 | 18; 4 | 33; 2 | 33; 2 |
| pedestrian areas given a middle line; metres laid | 82; 19,546 | 83; 19,499 | 85; 16,729 | 85; 16,729 |

Where they differ, by one, the rules meet: Sydney has one area fewer with a middle line, and Melbourne one join fewer kept
as the way across and one more kept by the guard. I have not traced which.

### The reader's check, city7 to city8

`n9/beside_check2.py`, the reader's check as copied in round 9, from every place a closed link met the rest (4,324 in
Sydney, 6,098 in Melbourne) to every node within 250 m before: 802,722 pairs in Sydney, 1,255,346 in Melbourne.

| | Sydney | Melbourne |
|---|---:|---:|
| walking links closed | 3,933, 44.35 km | 5,791, 50.90 km |
| main walking piece | 50,368.2 → 50,392.6 km | 62,866.3 → 62,890.5 km |
| pieces cut from the main walking piece | 6, 0.170 km | 0 |
| marked nodes left with no walked link, or walked with the mark gone | 1, Marrickville Station's (below) | 2, each with a new mark of its kind 0.4 m away (below) |
| walks over 30.5 m longer | 29,698 pairs (3.70%) | 27,749 (2.21%) |
| of them between a passage and the street, within the passages, or through one | 28,783 | 27,749 |
| of them on or through a street tagged below the ground (below) | 915 | 0 |
| **any other walk over 30.5 m longer** | **0** | **0** |
| new dead ends (two walked links before, one after) | 272, 1.8 km; 1 over 50 m | 345, 2.2 km; 3 over 50 m |

Sydney's six cut pieces are round 17's passage measure's, place for place: 101 m and 7 m of a shopping centre's lower floor at
-33.71411, 150.31028 with no entrance mapped within 150 m (`syd8-cut.jpg`), 27 m of a service way's walked edge (below), two
short paths at -33.88412, 151.20647, 10 m of steps at -33.79742, 151.18122 and 8 m at -33.92983, 151.14038. The new dead ends
are the two rules' sums (guard 116 and 293, passages 156 and 52). The four over 50 m are where steps or a path tagged wholly below ground
met the street. A lane's walked edge at -33.79436, 151.13831, 35 m from North Ryde Station's place (97 m, `syd8-deadend.jpg`), was
joined to steps tagged wholly below ground; the steps are laid below and the edge now ends there. In Melbourne three lines on
the street end where their joins down to steps laid below were: two by Parliament Station (70 m at -37.81202, 144.97345 and
61 m at -37.81021, 144.97263, `mel8-deadend.jpg`) and one by Flagstaff Station (58 m at -37.81166, 144.95679).

**How the walks are sorted** (`n18/beside_check18.py`, the reader's check with the sorting added). A passage is a link of
city8 given the tunnel flag that city7's walked without it, or a new link with the flag (`BURIED_UP`'s joins). A walk is
between a passage and the street where one end is a node whose walked links all have the flag and one of them is a passage's,
within the passages where both ends are, and through a passage where city7's walk went along a link laid below in city8
(found by tile and id, or by every vertex lying within 0.5 m of one, as a passage cut anew gets new ids) or along a closed
link meeting one. I tried the sorting on round 17's passage run (`n17/up` against `n17/base`), where every walk lengthened is
the passages' doing. Its first versions left 229, then 91, pairs unsorted, at passages whose links were split or curved, and I
mended each case. The last leaves none in either city.

### Streets tagged below the ground

`LEVEL_BURIED` lays every way whose level tag is wholly below 0 as in a tunnel, streets too. Sydney's state has 96 streets
(43.2 km, most of them motorways in cuttings, which no one walks) tagged so with no tunnel or bridge tag, and Melbourne's 8
(0.49 km). Their walked links laid below are 0.37 km in Sydney and 4 m in Melbourne. In Sydney they lengthen 915 pairs by over 30.5 m (547
from 22 places on such a street, 368 from 13 through one):

- -33.63030, 150.90500 (`syd8-street-below.jpg`): a secondary road (768693193, 67 m, `level=-1`) south of a roundabout,
  under construction on the aerial. Its footpath is laid below (grey), the crossings at both its ends are gone (red), and
  walks round it are up to 93 m longer.
- -33.86832, 151.19650 (`syd8-street-below2.jpg`): a service way into a building tagged below ground. Its walked edge (27 m)
  is laid below and cut off, one of the six cut pieces; 466 pairs from it are not reached.
- service lanes at -33.90367, 151.19014 and -33.90324, 151.18996 (94 and 92 m walked), and others of 50 m or less.

I counted these apart because they are not the passages you decided on. A narrower `below` (ways of class 8 and over, no
streets) would keep them walked at the street; I have not built or measured it.

### `stations.json`

One entry changes in each city, each by one node:

- Sydney: Marrickville Station (220410), one of its four nodes moved 2.7 m, from -33.91395, 151.15332 to -33.91398,
  151.15331 (`syd8-marrickville.jpg`). It comes from the passages: round 17's passage run moves it the same, and the kerb
  carry's run moves nothing. The old node is the mark the check counts gone.
- Melbourne: Showgrounds Station (vic:rail:SGS), one of three nodes moved 0.4 m at -37.78324, 144.91456
  (`mel8-showgrounds.jpg`), where an area's middle line is joined (round 17's area run moves it the same). The other mark moved
  is a stop's node at -37.70447, 144.91599 (`mel8-stop.jpg`), where an area's middle line along the footway is joined at it.

### Where the bake is

city8 in `web/public/<city>/city8` of this worktree, beside city7, neither committed (`web/public` is not tracked). Nothing
is packed, pinned, pushed or merged. The rules on: `BESIDE_PREV`, `LOOSE_KERB = 'carry'`, `KERB_GUARD`, `LEVEL_BURIED`,
`BURIED_UP`, `PLAZA_SPINE`, `CORNER_OWN = True`. Off: `CORNER_OWN = 'mapped'`, `LOOSE_TWICE`.

### Where things are

All in `/private/tmp/claude-501/s/061021500201/scratchpad/n18/` (scratch, cleared by a reboot):

- `bake8.sh`, `bake8-<city>.log` (the bake: commit, times, memory, the step's log and stats)
- `compare8.sh CITY` (city8 against city7 file by file)
- `beside_check18.py` (the reader's check with the walks sorted by passage; `STATE=` the state, `PASS_OUT=` the
  lengthened pairs), `check8b-<city>.txt` (city7 to city8), `check8-<city>.pkl` (the lengthened pairs), `try*-up-<city>.txt`
  (the sorting tried on round 17's passage run)
- `stations18.py CITY BEFORE AFTER`, `stations8-<city>.txt`
- `streetsbelow18.py CITY RUN` (walked links laid below from a street tagged so, on a round 17 run with its sources)
- `tagscheck18.py CITY` (`plaza_tags` against round 17's tags)
- `pics8.sh` and `pics/`: `syd8-cut.jpg`, `syd8-deadend.jpg`, `syd8-marrickville.jpg`, `syd8-street-below.jpg`,
  `syd8-street-below2.jpg`, `mel8-deadend.jpg`, `mel8-showgrounds.jpg`, `mel8-stop.jpg`. Each shows city8's walked links in cyan,
  pieces off the main one in magenta, links with the tunnel flag in grey, what city7 had and city8 lacks in red, what city8
  adds in green, and the state's station entrances as yellow rings.

## 10 December 2026: round 18: the corner rule's three parts, a second pass of loose joins, a narrower `below`, and the model's three questions (measured, nothing baked)

Every measure is behind a switch that is off; the bake is city8's code. Each was run on the state city7 and city8 were baked
from (`n14/state2-<city>.pkl`) and checked against city8 by the reader's check (every place, 250 m). Nothing is baked,
packed, pinned, pushed or merged; city8 is held as it is.

| Commit | What |
|---|---|
| aa4c4dc | four switches, all off: `CORNER_SEP_FOOT`, `CORNER_MEDIAN`, `CORNER_GUARD` (the corner rule's three parts) and `BELOW_PATHS` (a narrower `below`) |
| b6bdd5c | the corner guard also keeps a corner whose loss leaves its ends off the main piece; tests for the four switches |
| 0119436 | the corner guard finds the piece of a node its own earlier cut made (it failed on Melbourne) |
| 5d2ed85 | the corner guard redone: it compares the network built with the corners 'mapped' leaves out against the one without them |
| d001671 | the corner guard follows a changed piece to its far end, and judges a cut by the main piece |
| 4243d58 | the corner guard reaches 250 m, as far as the reader's check, and names a walk not reached apart from a cut |
| (last) | this note |

The tests: 343 in `tools/bake/tests`, all pass. With every switch off the code gives city8 byte for byte: Sydney's run of
aa4c4dc with them off (`n19/base-sydney`) matches city8 in every `p` tile and in `stations.json`.

### 4. The model's three questions, on city8

- **The Shrine's south steps (count 59026) are on the main walking piece.** On city7 its twelve flights stood on three pieces
  apart (12, 10 and 76 links). On city8 `PLAZA_SPINE`'s lines down the paved area join them all to the main piece.
- **The Town Hall passage under Swanston Street (way 1453811198) is laid in the tunnel.** The link keeps its id and has the
  tunnel flag, and it is on the main piece. The bake draws every tunnel link at the ground's height (`paths.py`, heights from
  the ground for `g` and `t` alike), so it is still drawn at 8.3 m.
- **La Trobe Street East's riding crossing (count 45474).** The counted crossing (way 712186984) is walked, not ridden, on
  city5, city7 and city8. City5's match was another crossing 39.5 m away, across Singers Lane's mouth, kept in the model's
  2-core only by a loop of two links: a footpath drawn twice. `drop_twins` (on since city6) made them one link, rightly; the
  2-core then prunes it. Matching this count needs the model's rule, not the network's.

### 3. A narrower `below` (`BELOW_PATHS`)

Only ways of class 8 and over are laid below the street; streets tagged wholly below ground are walked at the street as in
city7. In Sydney it gives back all 915 pairs city8 made longer on or through a street laid below, the 27 m service way at
-33.86832, 151.19650 (no longer cut off), and the roundabout at -33.63030, 150.90500 (its 294 pairs, the worst 95 m). It costs
Wynyard Lane (way 1095408754, `level=-0.5`, `covered=yes`): walked at the street, it no longer meets the station's George
Street passage (way 686115432, `level=-2`) at the node they share: 293 pairs over 30.5 m longer than city8, the worst 67.2 m.
One rule would keep it: a street wholly below ground stays laid below where it shares a node with a way laid below. Not
written.

### 2. A second pass of loose joins (`LOOSE_TWICE`)

| | Sydney | Melbourne |
|---|---:|---:|
| ends the second pass joins | 5,472 | 10,276 |
| of them noded where they lie (no length) | 1,797 | 2,894 |
| joins laid | 3,675 (13.40 km) | 7,382 (27.66 km) |
| along a carriageway | 407 | 905 |
| across a carriageway | 112 | 462 |
| of these two, at a junction (1 m and over) | 396 of 422 | 1,134 of 1,216 |
| along the kerb, by the bake's own test | 6 | 41 |

Most of the second pass's joins do what it is for: a footpath's end joined a metre or two to a crossing or path beside it.
About one in six or seven runs along or across a carriageway, nearly all at junctions. The carriageway refusal lets the
across ones through because it exempts crossings (305 of Melbourne's 462) and tests each way alone: a join through the node
where two ways of one road meet touches each at its end and crosses neither (99). To go on, the refusal would need to test a
road's ways together and to cover crossings' far ends. `n19/classify19.py` sorts the joins; samples are in `n19/pics/`.

### 1. The corner rule as decided

Each run has `CORNER_OWN = 'mapped'`; "all four" adds `CORNER_SEP_FOOT`, `CORNER_MEDIAN` and `CORNER_GUARD`, the rule as
decided. Against city8: pieces cut from the main one, and walks more than 30.5 m longer (pairs, counted both ways).

| run | Sydney: pieces cut (km) | walks over 30.5 m longer | Melbourne: pieces cut (km) | walks over 30.5 m longer |
|---|---:|---:|---:|---:|
| 'mapped' alone | 5 (0.108) | 1,046 | 20 (4.054) | 17,789 |
| + `CORNER_SEP_FOOT` | 4 (0.086) | 586 | 16 (0.580) | 17,486 |
| + `CORNER_MEDIAN` | 13 (0.342) | 2,209 | 22 (4.109) | 18,394 |
| + the first guard (b6bdd5c, 0119436) | 2 (0.051) | 403 | 5 (0.094) | 13,285 |
| all four, the first guard | 7 (0.207) | 1,149 | not run | |
| + the guard redone (5d2ed85) | 0 | 0 | 5 (3.833) | 133 |
| all four (5d2ed85) | 0 | 0 | 2 (0.362) | 127 |
| + the guard (d001671) | 0 | 0 | 0 | 6 |
| all four (d001671) | 0 | 0 | 0 | 0 |
| + the guard (4243d58) | **0** | **0** | **0** | **0** |
| all four (4243d58) | **0** | **0** | **0** | **0** |

- **The separate side needing a mapped footway** helps a little: fewer corners are left out where a side tagged `separate`
  has no footway mapped along it.
- **The median reading** makes things worse alone, as it should by its own rule: it counts a divided road's median side as
  not walked, so more junctions count as walked on mapped footways and more corners are left out (3,190 in Sydney with all
  four, 2,976 without it and the separate side's reading).
- **In every reading, 4 stops in Sydney and 30 to 32 in Melbourne lose the walked link at the node city8 had them
  on.** They are attached elsewhere: the count of marked nodes on a walked link is unchanged.
- **The corners kept.** With d001671 the guard keeps 21 of 2,976 corners in Sydney alone and 31 of 3,190 with all four; 133
  of 21,282 in Melbourne alone and 135 of 21,444 with all four. With 4243d58 it keeps more: 25 of 2,976 in Sydney alone and
  42 of 3,190 with all four; 222 of 21,282 in Melbourne alone and 222 of 21,444 with all four. Of Melbourne's 222 with all
  four, 56 are kept for something cut off, 104 for a walk not reached within 30 m more, and 62 for a longer walk. The rest
  are left out: 2,951 and 3,148 in Sydney, 21,060 and 21,222 in Melbourne.
- **The aim.** With 4243d58 the aim is met by the guard alone and by all four, in both cities: no piece cut, and no walk
  more than 30.5 m longer than city8 within the check's 250 m. The worst pair from each place has a median of 1.2 m in Sydney
  and 2.2 m in Melbourne, as before. To bake the rule as decided: `CORNER_OWN = 'mapped'` with `CORNER_SEP_FOOT`,
  `CORNER_MEDIAN` and `CORNER_GUARD` on. The guard costs one more build of the network: about 9 minutes in Sydney and 14 in
  Melbourne in these runs, four at a time.

### The corner guard, redone

The first guard (b6bdd5c) judged a corner by its own two ends, in the build without it. It missed what hangs off a corner: a
street stub ending on its line (Beatrice Street, -33.81565, 151.15191, cut off), and loose joins that reached its end, lost
when the side street's footpath is cut back from the main road (-33.76642, 151.04863, cut off; -33.95128, 150.95987, 94.5 m
longer). The guard now (5d2ed85, d001671, 4243d58) builds the network three times: with every corner 'mapped' leaves out
left out; with them all laid (`CORNER_PROBE`) and the links and joins the other guards keep; and at last with the ones it
keeps. (A join the kerb guard keeps near a corner differs between the first two builds too, and can keep a corner it need
not: the safe side.) It compares the first two as the reader's check compares two cities. A link of the second build's that
is gone from the first, with either end within `CORNER_NEAR` (40 m) of a corner left out, gives its places: its ends found
in both builds. The nearest corner is theirs. A place on the main walking piece with the corners and off it without keeps
its corner ('cut off'), however far it lies; so does one from which a walk to a node within `CORNER_WALK` (250 m, as far as
the reader's check reaches) is more than `CORNER_DETOUR` (30 m) longer ('a longer walk'), or not reached within that more
('not reached within CORNER_DETOUR more', or 'cut off' where that node is off the main piece). Like the reader's check it
does not count new dead ends: the side street's footpath cut back ends at a point that was no node before.

Two mends came from the cities. With 5d2ed85, Melbourne lost 5 pieces (3.8 km) on rural roads east of -37.90, 145.32: the
footpath a corner's loss cuts back runs 120–300 m there, so the end of it found in both builds lay beyond 40 m of the corner
and beyond 120 m of any place near it. d001671 takes a changed link by either end and judges a cut by the main piece. With
it the guard alone in Melbourne left three pairs of dead ends cut apart (-37.92219, 145.02334; -37.92207, 145.02201;
-37.89765, 145.34978), 152–182 m apart by city8's walk, beyond the guard's 120 m; 4243d58 reaches 250 m. Each mend has a test
the code before it fails.

## 10 December 2026: city10, the tunnel flag on every link below the street; city9 again, with BURIED_UP's two mends; each gated station's paid side; `ENDS_ON_LINE`; Flinders Street

City10 is baked in both cities from c3da257 with a clean tree, from the state city8 and city9 were baked from. Its only change
from city9 is the tunnel flag: no link is added, removed or moved, and the flag is newly set on 597 links (6.05 km) in Sydney and 331 (3.93 km) in Melbourne. The rule is the contract you set: the flag
says a link is below the street. Nodes where a link with the flag meets only unflagged links the bake laid fall from 898 to
185 in Sydney and from 357 to 64 in Melbourne. Those left are the mouths of streets' tunnels, and joins from a node below to a node at the
street, which the contract leaves unflagged as ways up. Against city9 the reader's check finds no link closed, no piece cut,
no mark lost and no walk longer. Against city8 it finds what city9 does, and nothing more.

City9 is baked again, from ab65d14, with BURIED_UP's two mends, and is kept as it is for your comparison. Its joins carry the
tunnel flag. No join is laid onto a station's paid side where the map's gates close it: Sydney's 18 joined pieces are all at
stations whose walk gets out (Central, Redfern, Martin Place) and none is left apart. In Melbourne 10 pieces are left apart,
7 at Flinders Street and 3 at Parkville. They are cut from the main walking piece (0.602 km) and hold no station or stop
mark; every walk over 30.5 m longer against city8 (4,660 pairs at 19 places) ends on one of them.

Each gated station's paid side on city10, walked from its platforms and from the map's paid ways and stopped at the map's
gates: in Sydney 14 of 35 stations stay closed, 19 get out with no gate and 2 meet neither. In Melbourne North Melbourne
and Southern Cross stay closed, and Flinders Street's platforms do too; Hughesdale, the platform at -37.73350, 145.14203, and
the corner's part of Flinders Street's paid side get out. Nearly every way out is a short join the bake laid. A shortest
walk runs from one gate line to another through a closed paid side at West Ryde, Southern Cross and Flinders Street.

At Flinders Street the map's walk reaches the Swanston Street corner along indoor corridors, which the bake does not hold.
So on the bake the corner's escalators are not joined to the platforms, and two laid joins of 1.3 and 1.4 m join them to
the street. The lift's link is on a piece left apart, with no mark.

`ENDS_ON_LINE` fails its measure and stays off. Your four Flinders Street questions are answered below, with what city9 and
city10 do there.

Nothing is committed into `web/public`, and nothing is packed, pinned, pushed or merged.

| Commit | What |
|---|---|
| 38803c3 | `BELOW_PATHS` with the lane rule: a street wholly below ground stays laid below where it shares a node with a way laid below (`laid_below`), still off; tests on a made-up lane meeting a passage |
| 64732e4 | the corner rule as decided, on: `CORNER_OWN = 'mapped'`, `CORNER_SEP_FOOT`, `CORNER_MEDIAN`, `CORNER_GUARD` |
| b1598db | `ENDS_ON_LINE`, off: `attach_ends` joins an end lying on another walking line, within 1e-6 m, where that line has no end or cut |
| 61fb4ff | `laid_below`'s and `BELOW_PATHS`' comments put right on Wynyard Lane |
| fbf7a4e | BURIED_UP's joins carry the tunnel flag, tested in the written tile |
| ab65d14 | `BURIED_PAID`, on: no BURIED_UP join to a piece holding a way of a station's paid side closed by the map's gates |
| c240f0e | `BELOW_FLAG`, on: the tunnel flag on every link below the street (its first form, never baked; mended next) |
| c3da257 | `below_street` mended: it read a way's levels with the wrong function, so no way counted as a way up |
| (last) | this note |

The tests: 362 in `tools/bake/tests`, all pass.

### The tunnel flag below the street (`BELOW_FLAG`, c240f0e, mended c3da257)

`below_street` runs in `finish`, on the links as made and before twins are dropped, so it sees every link of the bake
whatever laid it. It reads the levels the state already keeps: each way's level tag and layer.

- **Below by its levels.** A way is below the street where its level tag is wholly under 0 (`below`, what `LEVEL_BURIED`
  lays as in a tunnel). Where it has no level tag, it is below where its layer is negative and it has a tunnel tag or is under
  cover (`indoor` or `covered`). A level tag of 0 or over puts a way at the street whatever its layer.
- **(1) Ways under cover on a negative layer.** A way with no tunnel tag and no level tag, on a negative layer, indoor or
  covered, now takes the flag: 111 ways (4.64 km) in Sydney's extract, 168 (5.12 km) in Melbourne's. They are laid where
  they were; only the flag is new.
- **(2) Every walking link is one of four.**
  - Below: it has the flag, and its way is below by its levels; or it is one of BURIED_UP's joins; or it has the flag and
    no way to read the levels of.
  - A way up: it has no flag, and its way's level tag runs from under 0 to 0 or over (`-1;0`), as stairs, escalators and
    ramps up to the street are mapped.
  - One of the bake's joins (`BELOW_JOINS`: loose joins `l`, a path's connector to the street `k`, a stop's connector `s`,
    and the joins `b`, `m` and `a`), with no flag.
  - At the street: any other. A link flagged by its tunnel tag alone counts here, as a building's passage at the street
    (`tunnel=building_passage` with no level, or level 0) is.
- **Nodes.** A node is at the street if a link at the street meets it, else below if a link below meets it. A node that
  only joins and ways up meet is below where the joins through such nodes reach a node below and none at the street.
- **(3) The joins.** A join between two nodes below takes the flag. A join from a node below to one at the street is a way
  up and takes none.
- **Kept as they were.** Every flag the map gives a way (its tunnel tag, or `LEVEL_BURIED`) is kept, and BURIED_UP's joins
  keep theirs, though one end of each is at the street.

The first form (c240f0e) named its function for a way's levels `levels_of`, a name `paths.py` already had lower down, for a
level tag's value. The later definition replaced mine, so no way counted as a way up. The tests passed, as none of them had
a join at the foot of a way up. I found it in the census of the ways rule (1) flags: it flagged ways tagged level 0. I
stopped Sydney's city10 bake after about ten minutes, deleted that partial city10, and mended the rule (c3da257) with a
test that has such a join. Nothing was baked from c240f0e.

The tests (`test_level.py`):

- `BelowStreet`, the rule on made-up links: a passage; three flights of steps in a tunnel with 2 m joins at their feet;
  stairs up to the street with a join at each end; a covered path on layer -1, and one tagged level 0; a building's passage
  at the street with a join; a stop's connector.
- `BelowStreetBaked`, a made-up bake written with `ptile.pack` and read back with `ptile.unpack`. The 2 m loose join at the
  foot of steps in a tunnel carries the flag; the stairs up and the join at their top carry none. With the switch off, the
  join carries none.

**What changes, city9 to city10** (`n21/flag21.py`, link by link, by tile and id; every link is in both):

| Links whose flag changes (all to flagged), count and km | Sydney | Melbourne |
|---|---:|---:|
| path, laid | 433, 2.13 km | 176, 0.91 km |
| path, mapped | 58, 1.51 km | 84, 1.41 km |
| street, mapped | 37, 1.35 km | 18, 0.35 km |
| street, mapped, not walked | 19, 0.51 km | 26, 0.95 km |
| footpath, mapped | 10, 0.19 km | 5, 0.14 km |
| footpath, laid | 17, 0.13 km | 5, 0.03 km |
| shared, mapped | 4, 0.09 km | 0 |
| cycleway, mapped, not walked | 5, 0.08 km | 0 |
| crossing, mapped | 7, 0.01 km | 8, 0.06 km |
| steps, mapped | 6, 0.05 km | 5, 0.02 km |
| mall, mapped | 0 | 4, 0.06 km |
| track, mapped | 1, 0.01 km | 0 |
| all | 597, 6.05 km | 331, 3.93 km |

The laid links are the bake's loose joins and stops' connectors between two nodes below. The bake's log counts them as it
flags them, before twins are dropped: Sydney 470 loose joins (2.28 km) and 36 stops' connectors (0.29 km); Melbourne 256
(1.32 km) and 7 (0.07 km). In the tiles 450 laid links change in Sydney and 181 in Melbourne. The mapped links are rule (1)'s ways. Sydney's bake log counts 90 joins left unflagged as ways up, from
a node below to one at the street (79 loose joins, 6 stops' connectors, 3 paths' connectors, one each of `a` and `b`);
Melbourne's 34 (23 loose joins, 6 stops' connectors, 2 paths' connectors, 2 of `b`, one of `a`).

**Nodes where a link with the flag meets only unflagged links the bake laid** (`flag21.py`, from the tiles; the bake's
`below:` stats give the same counts):

| | Sydney, city9 | Sydney, city10 | Melbourne, city9 | Melbourne, city10 |
|---|---:|---:|---:|---:|
| all such nodes | 898 | 185 | 357 | 64 |
| at a join (a laid path), which leads on to an unflagged link | 193 | 81 | 78 | 24 |
| at a join (a laid path), which leads only to tunnel links or ends | 658 | 62 | 236 | 3 |
| at a street's crossing, which leads on to an unflagged link | 0 | 1 | 0 | 0 |
| at a street's footpath, which leads on to an unflagged link | 27 | 27 | 32 | 28 |
| at a street's footpath, which leads only to tunnel links or ends | 13 | 7 | 9 | 6 |
| at a street's street, which leads on to an unflagged link | 5 | 5 | 2 | 3 |
| at a street's track, which leads only to tunnel links or ends | 2 | 2 | 0 | 0 |

What is left is what the contract leaves:

- At a tunnel's mouth, a street's own links (its footpaths, edges, a track) in the tunnel meet those of its open stretch:
  42 nodes in Sydney, 37 in Melbourne.
- A join runs from a node below to a node at the street: 143 in Sydney, 27 in Melbourne. Where both of a join's ends
  meet only flagged links (62 and 3), the end at the street is on a link flagged by its tunnel tag alone, as a building's passage at the street is.

One I traced, at Wynyard
(-33.86562, 151.20522), is a 0.4 m loose join from passage 824845511 (`level=-2`, `tunnel=yes`) to building passage
570117344 (`level=0`, `tunnel=building_passage`). By the contract it is a way up and has no flag; on the map nothing climbs
there, and the loose join steps two levels in 0.4 m. I have not looked at the other 89 such joins in Sydney.

At City Square, Melbourne, 46 such nodes within 150 m in city9 and none in city10. The five links you named there now carry
the flag (under "Flinders Street and City Square" below).

**What the page draws differently for a newly flagged link.** The page reads the flag in three places, and nothing else
changes:

- no flow ribbon is drawn along it (`web/src/engine/people.ts:419`);
- no walker or rider is drawn on it: the plan of figures skips a link with the flag (`people-plan.ts:249`), so a stream along
  it is not drawn there;
- its line in the info panel says "in a tunnel" (`people-plan.ts:432`).

Its line and heights are city9's. The p tiles differ from city9's in the tunnel bit of 597 links in Sydney and 331 in
Melbourne, and in no other byte (`beside_check18.py`'s count); `stations.json` is the same.

**Above the street.** What the rule might flag that is open to the sky (`n21/above21.py`, on the map: a way half or more
inside a building's outline; else crossed in plan by a bridge or by a way on a higher layer; else neither):

| | Sydney | Melbourne |
|---|---|---|
| rule (1)'s ways, inside a building | 61, 2.34 km (36 service ways) | 134, 4.02 km (78 service ways) |
| under a bridge or a higher way | 30, 1.15 km: footways 6, cycleways 6, motorway 5, service 3, motorway links 2 | 6, 0.13 km |
| neither | 20, 1.15 km (the longest 261 m, w41694975, -33.76740, 151.26654) | 28, 0.96 km (the longest 233 m, w1240068925, -37.59981, 145.09423) |

The "under a bridge" ways are covered on the map, by `covered=yes`, and on a negative layer: a footway under a bridge so
tagged now takes the flag. Sydney's longest are w551565371 (223 m, -33.76648, 151.26536), w356256683 (172 m, -33.77761,
151.12088) and w196842707 (148 m, -33.87219, 151.20271). I have not looked at the places. Paths on a negative layer in the
open, with no cover and no tunnel tag, take no flag: 92 km in Sydney and 129 km in Melbourne.

Already flagged since city8, and not changed by city10: the ways `LEVEL_BURIED` lays below by their level that have no tunnel
tag and no cover. Sydney has 549 (6.33 km): 213 inside a building, 78 crossed by a bridge or a higher way (the longest
w77085571, 209 m, -33.83605, 150.99255), and 258 neither (w292994263, 86 m, -33.91040, 151.14021). Melbourne has 306 (3.10
km): 138, 21 and 147 (w131317554, 155 m, -37.81672, 144.98435). Such a way may be a sunken court or a cutting, or a passage
mapped without an indoor tag.

Buildings' passages at the street (`tunnel=building_passage`, level 0 or none) keep the flag their tag gives them (about 15
km in Sydney). By your contract they are at the street; I have left their flags, and they count as at the street for the
joins.

**The reader's check, city10** (`n18/beside_check18.py`, every place a changed link met the rest, to every node within 250 m):

| | Sydney | Melbourne |
|---|---|---|
| against city9: links whose bytes differ | 597, the tunnel bit alone | 331, the tunnel bit alone |
| against city9: links closed; pieces cut; marks lost; walks longer | 0; 0; 0; none (no place to measure from) | 0; 0; 0; none |
| against city8: links closed | 26,618, 219.19 km, as city9 | 201,331, 1,120.15 km, as city9 |
| against city8: pieces cut | 0 | 10, 0.602 km, as city9 (the pieces left apart) |
| against city8: pairs measured; over 30.5 m longer | 2,622,973; 0 | 22,629,005; 4,660, as city9 |
| against city8: marked nodes with no walked link after | 4, as city9 | 30, as city9 |
| against city8: links in both whose tunnel bit differs | 615 (city9: 18) | 354 (city9: 23) |
| marked nodes on a piece off the main one: city9; city10 | 51; 51, the same nodes | 34; 34, the same nodes |

Against city8, every figure is city9's but the tunnel bit, which differs on 597 and 331 more links. `beside_check18.py`
stops with a traceback after its summary when no link is closed (an empty list's quantile); the summary is whole.

### City9 again: BURIED_UP's two mends

City9 was baked again, from ab65d14 with a clean tree, into `web/public/<city>/city9` (round 19's city9 moved to
`n19/city9r19-<city>`): Sydney 023a29b8b1 (33 min 53 s, 13.4 GB), Melbourne de3925762c (65 min 56 s, 21.8 GB). It differs
from round 19's in 4 p tiles in Sydney and 5 in Melbourne, those of BURIED_UP's joins; `stations.json` is the same. The corner
rule's measures below are round 19's and hold for it.

**The tunnel flag (fbf7a4e).** BURIED_UP laid its joins with `zmode` `('t',)` but with `attrs(..., tunnel=False)`, so the
tiles wrote flags 17 (walk and sealed). My round 17 note said they were laid as a lift's shaft, in the tunnel; their heights
were, their flag was not. Every join now carries the tunnel flag. The test (`test_level.py`,
`Up.test_the_join_carries_the_tunnel_flag_in_the_written_tile`) bakes the made-up passage, writes its p tiles with `ptile.pack`,
reads them back with `ptile.unpack`, and finds the join there by its ends: walked, tunnel flag set, not mapped.

**No join onto a gated paid side (`BURIED_PAID`, on, ab65d14).** BURIED_UP lays no join to a piece that holds a way of a
train platform's paid side where the map's gates close it. Such a piece is left apart, as it was before BURIED_UP. Where no
gate is mapped, or the walk from the platform gets out, the piece is joined as before.

- *The gates* (`paid_sides`), read from the city's extract (`.geo/<city>/osm/city.osm.pbf`) as `plaza_tags` reads the
  pedestrian areas' tags, so the state city8 was baked from serves and `osm_extract.py`'s layers are unchanged. A gate is a
  `barrier=turnstile` node, a `barrier=gate` with `fee=yes`, or any node of a barrier way that carries one (the gate line).
  Each is kept with its level (the node's, else its line's), and the gate lines are kept too, with theirs: 222 gate nodes
  in Sydney, 146 in Melbourne. They go into the state as `S['PAID']`; nothing is written into the tiles.
- *The walk* (`paid_walk`) is round 16's, one platform at a time. A platform is a `railway=platform` way of a train's,
  its outline if closed, else 3 m about its line. The walk starts from the nodes, 2 m or more inside it, of the walked
  ways on it at its level. It goes node by node along the map's walked ways (footways, steps, corridors, paths, lifts,
  platforms, cycleways, pedestrian and living streets). A gate is reached but not passed. A gate line is not passed either,
  where a way crosses it in plan with no node shared, at a level both may share. It gets out where it passes along a
  street's footway or crossing (`footway=sidewalk` or `crossing`), or a named pedestrian street or living street, to a node
  that is not a gate, or reaches a node 400 m from the platform. A platform whose walk does not get out is closed by its
  gates, and every way its walk reached is on its paid side.
- Two things the first try got wrong, both at Flinders Street. Walked per station, its platforms were walked together with
  Town Hall's (Town Hall is drawn as an outline, which the try did not read, so its platform went with Flinders Street's).
  Town Hall has no gate, so that walk got out. Walked per platform, it still got out: the corridors from the platforms to
  the Swanston Street entrance cross the fences that carry its turnstiles between two of them, with no node shared (as my
  round 19 answer found). Hence the gate line rule. A crossing whose first stretch ends at a gate node no longer counts as
  getting out either.

| The walk from the platforms | Sydney | Melbourne |
|---|---:|---:|
| platforms walked (a walked way on them at their level) | 215 | 92 |
| closed by their gates | 66, at 35 stations | 14, at 6 stations |
| gate nodes | 222 | 146 |

- **Sydney's closed stations**: Ashfield, Blacktown, Bondi Junction, Burwood, Campbelltown (1 of 2 platforms), Campsie, Crows
  Nest, Denistone, Domestic Airport, Edgecliff, Edmondson Park, Gadigal, Granville, Green Square, Hornsby, Hurstville,
  Kellyville, Kings Cross, Leppington, Liverpool, Mount Druitt, Parramatta, Penrith, Rockdale, Rouse Hill, St James, St
  Marys, Sydenham, Victoria Cross, Warrawee, Waterloo, West Ryde, Westmead, Wynyard (2 of 4), and a platform at -33.83909,
  150.74051 with no station named within 400 m. Open, as their walk gets out: Central, Martin Place and Redfern among them.
  Town Hall, Museum and Circular Quay have no platform the walk can start on (no walked way on it at its level).
- **Melbourne's closed stations**: Flinders Street (2 of 2 platforms walked, 135 ways reached), Southern Cross (7 of 7),
  Hughesdale, North Melbourne, Parkville, and a platform at -37.73350, 145.14203. Open: Town Hall, Melbourne Central,
  Parliament, Flagstaff, State Library.

**Which pieces it leaves unjoined.** Sydney: none. BURIED_UP joins 18 pieces, as in city8: 4 at Central, 2 at Redfern, 11 at
Martin Place (by the station nearest their entrance), and one at -33.92309, 151.18740 with no walked platform within 1.3 km.
None of those stations is closed by its gates. Melbourne: 10, at two stations.

| Piece left apart (m) | Station | Near |
|---:|---|---|
| 46.9, 9.6, 59.2, 133.4 | Flinders Street | the Swanston Street entrance, -37.81844, 144.96757 |
| 43.8, 75.5 | Flinders Street | -37.81772, 144.96703 |
| 58.4 | Flinders Street | -37.81801, 144.96738 |
| 77.7, 56.3 | Parkville | -37.79972, 144.95901 |
| 77.5 | Parkville | -37.79987, 144.95967 |

Parkville's three are its passages at level -2 and the escalators between -2 and -1 (ways 1426778508, 1426778510,
1427004236, 1453794784 to 1453794792, 1453794796), every one reached by the walk from its platform, with the bake's loose
joins between them.

**Measured against city8, round 19's city9 and city7** (the reader's check; `cut19.py`, pieces cut found by where nodes lie;
`marks21.py`, marked nodes off the main piece):

| | Sydney | Melbourne |
|---|---|---|
| p tiles that differ: from city8; from round 19's city9 | 932; 4 | 1,773; 5 |
| links whose bytes differ from round 19's | 18, the tunnel bit | 23, the tunnel bit; 10 links gone (the joins not laid, 0.32 km) |
| against city8: pieces cut; marks lost; pairs over 30.5 m longer | 0; 0; 0 | 10, 0.602 km; 0; 4,660 at 19 places, every one not reached within 300 m more |
| against city7: pieces cut; pairs over 30.5 m longer | 6, 0.170 km (as city8 against city7); 30,131 | 3, 0.203 km, Parkville's; 31,617 |
| marked nodes on a piece off the main one: city8; city9 | 51; 51, the same | 34; 34, the same |

Against city7 only Parkville's pieces count as cut: city7 walked them on the main piece. Flinders Street's were apart from
it in city7 too. The 34 marked nodes off Melbourne's main piece are the
same nodes in city8 and city9, none on the pieces left apart. So no station's or stop's mark is left on an island by the
mend; the pieces are passages that no walk can now enter.

### Each gated station's paid side on city10 (measured only)

For each platform the map's gates close, as `BURIED_PAID` reads them, `n21/paidnet21.py` walks again on city10's own walking
links:

- **Gate links.** The map's gates are laid onto the links. A link is a gate link if it has a vertex within 0.3 m of a gate
  node, or if it crosses a gate line in plan at a level the line may share. The walk does not pass a gate link.
- **The walk.** It starts from the links at the seed nodes of the map's walk, and from every link lying on a way the map's
  walk reached, but not on one that passes a gate or crosses a gate line (the map's walk counts such a way reached, though
  its far end is beyond the gate). So a part of the map's paid side that the bake does not join to the platforms is walked
  too. It stops at a gate link, or at a link at the street: a footpath, a street's edge or a crossing, without the tunnel
  flag. Where it gets out, it runs on to the street, so an open station's count includes the paths beyond.
- **The paid side on the bake** is the links the walk passes. A **gate door** is a gate link it reaches, grouped by place
  within 15 m. A **gateless door** is a link at the street it reaches.
- **Where it gets out.** For each gateless door, the walk is traced back to the first link that leaves the ways the map's
  walk reached. That link is where the bake joins the paid side to the rest.
- **Through walks.** For pairs of doors at different places, the shortest walk between them on the bake's links, with the
  paid side and without it. Gate links are walkable here, as the bake has no gates. A pair counts where the walk is shorter
  through the paid side.

**Sydney: of 35 stations the map's gates close, 14 stay closed on city10, 19 get out with no gate, and 2 meet neither.**

- *Closed:* Ashfield, Burwood, Edmondson Park, Gadigal, Granville, Hornsby, Kings Cross, Leppington, Penrith, Rockdale,
  Rouse Hill, St Marys, West Ryde and Westmead. The paid side meets the rest only at gate links. Only West Ryde has a pair
  of gate places whose shortest walk runs through it, 50 m shorter: a walk can go in at one gate line and out at another
  there.
- *Open:* at 16 of the 19 every first link off the map's paid side is one the bake laid. At Kellyville most doors are
  reached by a mapped path, -26_17:653857412 (11 m, 28 doors), and 4 by a laid join. At Denistone and Warrawee mapped
  streets and crossings, and the map's own ways, reach a street too. There are 52 such links in all:
  - 36 joins of 1.1 to 10 m, laid as paths;
  - 11 footpaths laid beside streets, at Denistone and Warrawee, platforms whose paths meet a street;
  - 5 mapped links: two streets at Denistone, two crossings at Warrawee, and Kellyville's path.

  The map's walk gets out only along a way
  tagged as a footway beside a street or a crossing, and it steps onto no road. So the map's paid side there may be open
  by the map too; I have not looked at the places.
- *Neither:* Hurstville (6 links) and the platform at -33.83909, 150.74051 (12 links). The walk ends with no door, gated or
  not.

The busiest, where one laid join opens most of the doors:

- Wynyard: two joins with the tunnel flag, by its gates, open 35 doors each of 74: -1_0:537306575 (6.7 m, -33.86574,
  151.20555) and -1_0:1282033453 (6.1 m, -33.86570, 151.20598). A third, of 5.0 m, opens 4.
- St James: one of 7.0 m (0_-1:705135247, -33.87053, 151.21164) opens 45.
- Domestic Airport: one of 8.9 m (-3_-8:476741834, -33.93355, 151.18059) opens 61.
- Mount Druitt: one of 5.8 m opens 53.

None of these joins touches a gate node or crosses a gate line in plan. Each joins a path of the paid side to a passage
or path the map's walk did not reach, and from there the walk comes to the street without a gate.

**Melbourne: of 6 stations the map's gates close, North Melbourne and Southern Cross stay closed. Flinders Street's platforms
stay closed, but a part of its paid side at the Swanston Street corner gets out. Hughesdale and the platform at -37.73350,
145.14203 get out, and Parkville meets neither.**

- *Closed:* North Melbourne (1 gate place) and Southern Cross (3 platforms, 6 gate places).
  - At Southern Cross one pair of gate places runs through the paid side, 44 m through against 50 m around (-37.81773,
    144.95142 to -37.81785, 144.95110).
  - Its other pairs go to the gate place at -37.81761, 144.95175. There the gate link, `-2_-1:598241080` (laid, 11.6 m),
    ends with nothing beyond it, so no walk around reaches it.
- *Flinders Street.* Walked from the platforms alone (this walk's first form, run on city9, whose links city10 shares), the paid side meets the rest only at gate
  links, at the Elizabeth Street end. The second platform's walk (33 links) has 4 gate places and 4 pairs through it, the
  most 8 m shorter.
  - The walk from the map's paid ways also takes in the corner's escalators and footway, which no link of the bake joins to
    the platforms.
  - From there it gets out by two laid joins, `0_-1:1485854223` (1.4 m, 123 doors) and `0_-1:203999975` (1.3 m, 7 doors),
    and runs on to 52 places at the street. Its count, 1,053 links, is mostly those paths beyond.
- *Hughesdale:* one laid join of 1.0 m, `9_-9:1694896029` (-37.89407, 145.07584), opens 172 of its doors.
- *The platform at -37.73350, 145.14203* meets no gate on the bake. It gets out by a mapped path (`15_8:283619287`, 3.3 m,
  62 doors), two mapped streets, a laid street link and the map's own ways. I have not looked at the place.
- *Parkville:* its walk holds 26 links, all with the flag, and no door. These are the pieces `BURIED_PAID` left apart.

**Can a walk go in at one gate line and out at another, or out by the entrance it came in?** On the bake, yes to both
wherever the walk can reach the paid side: nothing in the network stops a walk at a gate.

- *By one entrance.* Going in and out by one entrance is never shorter than not going in, so no shortest walk does it.
- *Between two gate lines of a closed station.* A shortest walk runs through the paid side at West Ryde (Sydney, 50 m
  shorter), Southern Cross (6 m) and Flinders Street (8 m).
- *Through an open station.* Where a laid join lets it in or out, the pairs run to hundreds (the last column of the
  tables), some not reached within 1.5 km any other way. The walk there runs on past the join to the street, so these
  pairs include walks over paths beyond the paid side. They show that a walk can pass, not how much of it lies inside the
  gates.

The tables (`n21/paidtab10-<city>.md`; the whole walk, door by door, in `n21/paidnet10-<city>.txt`). One row is a
station: the largest of its platforms' walks, and the most pairs any one of them has. "Some not reached around" marks a
pair with no walk around within 1.5 km, which the most-saved figure cannot give.

Sydney:

| Station | The paid side on the bake | Gate places | Places it gets out with no gate | Where it first leaves the map's paid side (the most used) | Pairs of doors whose shortest walk crosses it |
|---|---|---:|---:|---|---|
| Sydenham | 84 links, 1.08 km | 3 | 3 | -4_-6:555565456 (laid path, 7.2 m, at -33.91493, 151.16645); -4_-6:311898270 (laid path, 3.2 m, at -33.91424, 151.16738); and 1 more | 7, the most 271 m shorter through it |
| Burwood | 38 links, 0.27 km | 2 | 0 | — | 0 |
| Granville | 29 links, 0.23 km | 1 | 0 | — | 0 |
| Westmead | 21 links, 0.12 km | 1 | 0 | — | 0 |
| Parramatta | 296 links, 3.55 km | 6 | 27 | -19_5:1398538844 (laid path, 2.2 m, at -33.81701, 151.00484); -19_5:425102301 (laid path, 4.2 m, at -33.81763, 151.00506); and 4 more | 629, some not reached around within 1.5 km |
| Blacktown | 204 links, 2.01 km | 3 | 12 | -28_11:914056685 (laid path, 3.5 m, at -33.76841, 150.90754) | 313, some not reached around within 1.5 km |
| Hornsby | 49 links, 0.76 km | 1 | 0 | — | 0 |
| Rockdale | 26 links, 0.20 km | 1 | 0 | — | 0 |
| Hurstville | 6 links, 0.06 km | 0 | 0 | — | 0 |
| St James | 247 links, 5.46 km | 2 | 21 | 0_-1:705135247 (laid path, 7.0 m, flagged, at -33.87053, 151.21164); 0_-1:1577162803 (laid path, 2.3 m, flagged, at -33.87071, 151.21166) | 640, some not reached around within 1.5 km |
| Green Square | 58 links, 0.49 km | 0 | 3 | -1_-5:953237043 (laid path, 4.1 m, flagged, at -33.90602, 151.20265) | 2, the most 16 m shorter through it |
| Campbelltown | 60 links, 1.17 km | 3 | 13 | -37_-22:682021412 (laid path, 1.1 m, at -34.06368, 150.81462); -37_-22:545957012 (laid path, 2.1 m, at -34.06375, 150.81454) | 248, some not reached around within 1.5 km |
| Leppington | 32 links, 0.25 km | 1 | 0 | — | 0 |
| West Ryde | 20 links, 0.12 km | 2 | 0 | — | 1, the most 50 m shorter through it |
| Edmondson Park | 16 links, 0.09 km | 1 | 0 | — | 0 |
| Denistone | 32 links, 0.41 km | 0 | 2 | -12_7:1889697670 (laid path, 4.5 m, at -33.79846, 151.08895); -12_7:938254946 (mapped street, 50.7 m, at -33.79927, 151.08710); and 7 more; the map's own ways | 9, the most 258 m shorter through it |
| St Marys | 30 links, 0.17 km | 1 | 0 | — | 0 |
| Campsie | 15 links, 0.11 km | 1 | 1 | -10_-5:1236452422 (laid path, 5.5 m, at -33.91063, 151.10330) | 1, the most 1 m shorter through it |
| Ashfield | 33 links, 0.17 km | 1 | 0 | — | 0 |
| Mount Druitt | 201 links, 3.62 km | 1 | 22 | -37_10:1600330826 (laid path, 5.8 m, at -33.76974, 150.82003); -37_10:1320514127 (laid path, 5.9 m, at -33.76972, 150.81990); and 1 more | 643, some not reached around within 1.5 km |
| Penrith | 36 links, 0.21 km | 1 | 0 | — | 0 |
| Warrawee | 29 links, 0.58 km | 0 | 5 | -9_16:733016965 (laid path, 2.0 m, at -33.72431, 151.12081); -9_16:698229171 (laid path, 4.1 m, at -33.72435, 151.12219); and 9 more; the map's own ways | 78, some not reached around within 1.5 km |
| Kellyville | 250 links, 4.43 km | 1 | 20 | -26_17:653857412 (mapped path, 11.0 m, at -33.71345, 150.93520); -26_17:420250663 (laid path, 5.3 m, at -33.71337, 150.93538) | 511, some not reached around within 1.5 km |
| Rouse Hill | 55 links, 0.36 km | 1 | 0 | — | 0 |
| Liverpool | 42 links, 0.38 km | 1 | 1 | -27_-7:1502394433 (laid path, 10.0 m, at -33.92510, 150.92687) | 0 |
| Edgecliff | 130 links, 1.23 km | 2 | 10 | 2_-2:137459027 (laid path, 7.5 m, at -33.87923, 151.23625); 2_-2:1985798070 (laid path, 4.9 m, at -33.87924, 151.23632) | 150, some not reached around within 1.5 km |
| Bondi Junction | 105 links, 0.96 km | 0 | 2 | 3_-3:1029082643 (laid path, 9.7 m, flagged, at -33.89123, 151.24810) | 0 |
| Kings Cross | 30 links, 0.20 km | 1 | 0 | — | 0 |
| Domestic Airport | 376 links, 4.68 km | 1 | 22 | -3_-8:476741834 (laid path, 8.9 m, at -33.93355, 151.18059) | 481, some not reached around within 1.5 km |
| Gadigal | 84 links, 1.00 km | 2 | 0 | — | 0 |
| Crows Nest | 63 links, 0.47 km | 2 | 1 | -1_4:2001088736 (laid path, 1.5 m, at -33.82542, 151.19887) | 8, some not reached around within 1.5 km |
| Waterloo | 80 links, 0.62 km | 2 | 2 | -1_-4:65274658 (laid path, 2.8 m, flagged, at -33.89742, 151.20027) | 18, some not reached around within 1.5 km |
| Victoria Cross | 159 links, 1.41 km | 2 | 3 | -1_3:1042270289 (laid path, 7.7 m, flagged, at -33.83727, 151.20748) | 24, some not reached around within 1.5 km |
| a platform | 12 links, 0.07 km | 0 | 0 | — | 0 |
| Wynyard | 405 links, 4.43 km | 4 | 36 | -1_0:537306575 (laid path, 6.7 m, flagged, at -33.86574, 151.20555); -1_0:1282033453 (laid path, 6.1 m, flagged, at -33.86570, 151.20598); and 1 more | 595, some not reached around within 1.5 km |

Melbourne:

| Station | The paid side on the bake | Gate places | Places it gets out with no gate | Where it first leaves the map's paid side (the most used) | Pairs of doors whose shortest walk crosses it |
|---|---|---:|---:|---|---|
| Flinders Street | 1053 links, 11.25 km | 7 | 52 | 0_-1:1485854223 (laid path, 1.4 m, at -37.81862, 144.96772); 0_-1:203999975 (laid path, 1.3 m, at -37.81852, 144.96768) | 732, some not reached around within 1.5 km |
| North Melbourne | 57 links, 0.41 km | 1 | 0 | — | 0 |
| Southern Cross | 169 links, 1.06 km | 6 | 0 | — | 16, some not reached around within 1.5 km |
| Hughesdale | 278 links, 6.95 km | 2 | 39 | 9_-9:1694896029 (laid path, 1.0 m, at -37.89407, 145.07584) | 724, some not reached around within 1.5 km |
| a platform | 101 links, 3.66 km | 0 | 23 | 15_8:283619287 (mapped path, 3.3 m, at -37.73354, 145.14217); 15_8:674646300 (mapped street, 32.8 m, at -37.73383, 145.14251); and 2 more; the map's own ways | 687, some not reached around within 1.5 km |
| Parkville | 26 links, 0.20 km | 0 | 0 | — | 0 |

### Flinders Street and City Square on city9 and city10 (your round 21 findings; measured only)

Round 19's answers, on city8, follow this section unchanged. What the two new bakes do there:

- **The lift's link.** `0_-1:1324514198` is no longer on the main piece in city9 and city10 (`n21/pieceof21.py`). It is on
  a piece of 7 links, 39.9 m in plan: the crossway's piece of round 19 (answer 1 below) with the link. BURIED_PAID refused
  the lift's 32.0 m join (`0_-1:702010686`) because the piece holds a way of Flinders Street's paid side. The log lists the
  piece as left apart, as `(46.9, (-37.81844, 144.96757), 'Flinders Street')`: the same length and entrance city8's log
  gave for the joined piece. In city9 six of its links carry the flag. In city10 all seven do, as its loose join runs
  between two nodes below. It holds no marked node, so no walk the model starts or ends at a mark can reach it.
- **The corner's paid side on the map runs along corridors the bake does not hold.** I traced the map's walk from Flinders
  Street's level -1 platform (`n21/fsscorner.py`). It reaches the Swanston Street corner along corridors 1420649118,
  1420649119, 1388936528 and 1388936531, then escalator 1388936532 (`highway=steps`, `conveying=yes`, `layer=-1`,
  `tunnel=yes`, with its twin 1388936529), then footway 1388936530 at the street's height inside the gates. No gate stands
  on the way. All four corridors are `highway=corridor` (`tunnel=building_passage`, no level), which the extract does not
  take.
  - So on the bake the two escalators, `0_-1:1176108540` and `0_-1:1279671847`, end at their feet with nothing beyond. A
    0.8 m join, `0_-1:247530155`, runs between the two feet. It has no flag in city8 and city9; in city10 it has the flag,
    being a join between two nodes below.
  - The escalators carry the flag in city8, city9 and city10, though they rise to the street. The map gives them no level
    tag, only `layer=-1` and `tunnel=yes`, so by the levels the bake keeps they are below. The bake lays them nearly flat
    (5.4 to 6.4 m over 16.4 m).
  - The bake's walk from the platforms, stopping at gate links, never reaches the corner. It meets gate links at four
    places at the Elizabeth Street end and nothing else: 92 links, 0.757 km, from the level -1 platform.
- **What joins the corner to the rest.** The escalators and the footway are on the map's paid side. On the bake that
  pocket is joined to the paths beyond by two laid joins: `0_-1:1485854223` (1.4 m, at -37.81862, 144.96772) and
  `0_-1:203999975` (1.3 m, at -37.81852, 144.96768). A walk from there reaches the street with no gate. Your node 2002348,
  where `0_-1:380658459` meets `0_-1:1542857732`, lies further on, at the entrance, at the street's height (7.7 to 8.5 m).
  - Corridor 1420649158 is counted reached by the map's walk only because it crosses the gate line ("reached as far as the
    line"). On the map it runs on, beyond the fence, to the entrance, on the side that is not paid. It is not in the bake,
    and `0_-1:380658459` (5.7 m, laid) only runs beside its line.
  - So on the bake the platforms' paid side meets the main piece only at gate links. The corner's part of the paid side
    meets it by those two joins, and leads to no platform: its escalators end at their feet.
- **The pieces `BURIED_PAID` left apart** (46.9, 9.6, 59.2 and 133.4 m at the entrance; 43.8 and 75.5 m at -37.81772,
  144.96703; 58.4 m at -37.81801, 144.96738) are cut from the main piece in city9 and city10, as they were in city7. They hold
  no marked node.
- **City Square** (-37.81585, 144.96707). Within 150 m of it, city9 has 46 nodes where a link with the flag meets only
  unflagged links the bake laid; city10 has none (`flag21.py`, both ways). They are the ends of stairs and passages below,
  joined by loose joins of 0.3 to 10 m. The five links you named, `0_-1:1684580040`, `86814132`, `1074336001`,
  `1060981327` and `1059637303` (1.5 to 3.2 m), carry the flag in city10 and none in city8 or city9 (`n21/linkat.py`). The
  28.6 m join beside them, `0_-1:421502104`, has carried it since city9, as BURIED_UP's joins do (fbf7a4e). All are on the
  main piece in city8, city9 and city10. Within 150 m of the Flinders Street corner (-37.81855, 144.96750), city9 has 24 such nodes and
  city10 none. In the pictures, `mel-city-square-city10.jpg` draws 25 newly flagged stretches in yellow and
  `mel-fss-corner-city10.jpg` 3.

### Flinders Street's lift link and City Square's footway (your questions from the model's run on city8; measured only)

**1. What `0_-1:1324514198` is.** OpenStreetMap way 1166108781 (`highway=footway`, `indoor=yes`, `level=-1`, `layer=-1`,
`wheelchair=yes`), two nodes long. One end is node 5856680745, a lift (`highway=elevator`, `level=-1;0`) at -37.81850,
144.96722. The other is the middle node of way 1166108780, a 9.4 m footway at level -1 from platform 8's edge to platform 9's
("Platform 8", way 113689449; "Platform 9", way 1476663841). The link is the 5.5 m from that crossway to the lift: kind path,
1.75 m wide, falling 9%. City8 gives it the tunnel flag (`LEVEL_BURIED`); city7 did not.

On the map the lift goes up to corridor 1420649139 and on by corridors 1388145058, 1420649157 and 1420649158 to the subway
entrances 13306187130 and 13306187131 ("Swanston Street", ref 2). All four are `highway=corridor`, a class the extract does
not take (`osm_extract.py`, line 36). So in neither bake does a mapped way go on from the lift.

- **city7:** the link was a dead end off a piece of 180 m apart from the main piece. The piece held the crossway, the stairs
  down to the platforms and the paths at their level: 27 links held together by 8 of the bake's loose joins.
- **city8:** `LEVEL_BURIED` lays those ways as in a tunnel, joined and noded only with lines underground. The crossway's piece
  is left with 6 links (34 m: five of the map's ways and one loose join). BURIED_UP joins the lift to the Swanston Street
  entrance on the main piece (3 below). So the link joins the crossway's piece to the lift, and through the lift's join to the
  main piece. The crossway's piece holds no marked node and no `stations.json` node. Every walk that ends in it crosses the link.

**2. Whose paid side: Flinders Street's.** Town Hall station is way 485973852 (`railway=station`, ref THL). Its one platform,
"Platform 1 & 2" (way 1423460844, level -4), runs under Swanston Street from -37.81731 to -37.81544, north of Flinders
Street's. Round 16's walk on the map, from Flinders Street's level -1 platforms and stopping at gates, reaches both of the
link's nodes. The lift's corridors are where that walk got out: they cross the Swanston Street gate line in plan with no node
shared, 5.2 and 6.5 m from the nearest turnstile.

The same walk on the bakes (`fl/flood19.py`). The map's gates (turnstiles, fee gates, and every node of a barrier line that
carries one) are placed on the links, and a link with a vertex within 0.3 m of one is not passed. The seeds are the map's
platform ways as round 16 took them, found in the bake as link vertices. The walk stops at a street's link: a footpath, a
street's edge or a crossing, not in a tunnel.

| From the platforms, stopping at gates | city7 | city8 |
|---|---|---|
| Flinders Street, level -1 (13 seed nodes of the map, 27 in the bake) | 59 links (0.49 km) and no street reached; the link not reached | the link reached; 158 ways out, every one through BURIED_UP's join `0_-1:335396176` (39.0 m, from -37.81865, 144.96721 to the Swanston Street entrance) |
| Town Hall, level -4 (21 seed nodes of the map, 40 in the bake) | 172 ways out, as no gate is mapped there; the link not reached | 162 ways out; the link reached only by Swanston Street's paths above, coming in again at the entrance |

So city8 opens Flinders Street's paid side at the Swanston Street entrance. Four of BURIED_UP's joins cross the gate line to
that entrance (`fss-lift-city8.jpg`):

- `0_-1:702010686`, 32.0 m, from the lift;
- `0_-1:335396176`, 39.0 m;
- `0_-1:1612950120`, 45.0 m, from -37.81854, 144.96708;
- `0_-1:1892379011`, 55.2 m, from -37.81871, 144.96705.

In city7 the same walk reached no street.

**3. BURIED_UP's join in that piece: one.** `0_-1:702010686`, source `('s', 'n13306187130', 12, 0)`, from city9's run report,
whose link has the same id and ends as city8's. It is 32.0 m, kind path, not mapped, without the tunnel flag. It runs from the
lift node (-37.81850, 144.96722) to the subway entrance n13306187130, "Swanston Street", ref 2 (-37.81844, 144.96757). City8's
log lists it as `(46.9, 31.9, (-37.81844, 144.96757))`. The log prints 20 of the 33 joins, which go to 15 entrances; this
entrance has four.

**4. Walks from Swanston Street to City Square or Flinders Lane: none goes underground in city8 where city7's kept to the
street** (`fl/walk19.py`). The walks start from the 64 nodes found in both bakes on Swanston Street's footpaths, street edges
and crossings between -37.8186 and -37.8150. They go to three places:

- City Square (`place=square`, way 13858289, on Swanston Street's east side between Collins Street and Flinders Lane), at its
  nodes above ground;
- the two ends of footway 1427026308;
- Flinders Lane, within 150 m of Swanston Street.

In city8, none of these shortest walks runs over a link with the tunnel flag or a BURIED_UP join where city7's walk ran over
neither. The change runs the other way: 3 walks to City Square and 15 to Flinders Lane ran over ways mapped below ground in
city7, which laid them at the street (38 and 17 m of them). In city8 those walks keep to the street; the six I printed are
0 to 2 m longer. So there is no walk of the kind you asked for to draw.

The walks that do go underground start inside Town Hall station. Its passage ends by the Swanston Street entrance
(n13316343403) were joined to the street by loose joins in city7. Take the node at -37.81699, 144.96734: in city7 the loose
join from its end (source `('l', (5971, -6014), 9, 0)`) runs 1.8 m onto Swanston Street's east footpath (`0_-1:1003883690`).
In city8 the join from the same end runs 7.0 m to another passage (`0_-1:1959013134`), as `LEVEL_BURIED` joins lines
underground only to lines underground. The walk from that node to City Square is now 238 m, 121 m of it underground, against
70 m along the footpath (`townhall-citysquare-78.jpg`). From the 113 nodes above ground near Swanston Street found in both
bakes, passage ends included, 7 such walks go to City Square, 7 to the footway and 5 to Flinders Lane.

**City Square's footway.** Footway 1427026308 is `0_-1:610413085` in both bakes: 14.8 m long, 5 m wide, in the square's
north-west corner. It runs beside Town Hall station's City Square Entrance (way 1290599790, `railway=subway_entrance`).
City8 has four BURIED_UP joins to that entrance, of 10.5, 28.5, 32.2 and 36.0 m. The table counts pairs of the main piece's
nodes within 250 m, passages included, whose shortest walk runs over the footway:

| | city7 | city8 |
|---|---:|---:|
| nodes within 250 m | 684 | 701 |
| pairs over the footway | 2,442 | 23,838 |
| of them with an end in a piece off the main one once BURIED_UP's joins are taken out (209 such nodes) | | 18,112 |
| pairs over it among Swanston Street's footpath, street and crossing nodes within 200 m | 0 | 0 |

`citysquare-footway-city8.jpg` draws one of them: from a node at -37.81586, 144.96708, up a join, across the footway to
Swanston Street, 454 m in all. These are pairs of nodes, not the model's walks. Which of them the model's trips use is for
the reviewer to trace.

### The corner rule, as decided (round 19's city9, 64732e4; city9 and city10 the same there)

Round 19's `n19/bake9.sh` copied city8 to `web/public/<city>/city9` with `cp -cR` and ran `paths.py tiles` into it from
`n14/state2-<city>.pkl` (the state city8 was baked from), at 64732e4 with a clean tree; both cities at once.

| | Sydney | Melbourne |
|---|---:|---:|
| city9's version (`meta.json` v) | 26d7b62d44 | 3710a36abc |
| city8's | 9d1556aeba | ea750b0a52 |
| p tiles that differ from city8's | 932 of 4,364 | 1,773 of 3,769 |
| other files that differ | `meta.json` and its `.gz` (`stations.json` the same) | `meta.json`, `stations.json` and their `.gz` |
| the bake's time, peak memory | 43 min 31 s, 13.4 GB | 67 min 26 s, 22.1 GB |
| "pedestrian areas' tags" | 999 | 741 |
| corners across a street's own mouth `'mapped'` leaves out | 3,190 | 21,444 |
| kept by the guard: cut off; not reached within 30 m more; a longer walk | 42: 19, 17, 6 | 222: 56, 104, 62 |
| left out | 3,148 | 21,222 |
| p tiles and `stations.json` against round 18's run of all four | the same, every file | the same, every file |

The guard's third build of the network makes the bake longer: 43 and 67 minutes against city8's 24 and 35, both cities at
once each time.

### The reader's check, city8 to round 19's city9 (the corner rule alone)

`n18/beside_check18.py` (by `n19/check19.sh`), from every place a closed link met the rest to every node within 250 m before.

| | Sydney | Melbourne |
|---|---:|---:|
| walking links closed | 26,618, 219.19 km | 201,321, 1,119.83 km |
| walked, km; the main walking piece, km | 51,357.8 to 51,304.3; 50,392.6 to 50,339.2 | 63,942.4 to 63,586.4; 62,890.5 to 62,535.9 |
| pieces cut from the main one | 0 | 0 |
| marked nodes with no walked link after (each moved to a node nearby: below) | 4 | 30 |
| pairs measured; over 30.5 m longer; not reached within 300 m more | 2,622,973; 0; 0 | 22,621,848; 0; 0 |
| the worst pair from each place: median; nine in ten within | 1.2 m; 7.5 m | 2.2 m; 7.8 m |
| new dead ends, the check's (places with two or more walked links before and one after) | 38, 0.0 km | 146, 0.2 km |
| new dead ends by where their tips lie (`deadends19.py`); their spurs; over 50 m | 577; 2.4 km; 3 | 1,380; 7.2 km; 10 |
| dead ends gone by where their tips lay | 26 | 115 |

The check's output is the same, line for line, as for round 18's run of all four.

Of the new dead ends by where their tips lie, the median spur is 2.8 m in Sydney and 3.0 m in Melbourne. The longest are
the crossings that stop short, below.

### Crossings that stop 1 m short (`ENDS_ON_LINE`, b1598db, off: its measure)

Where a corner across a street's own mouth is left out, the side street's footpaths no longer meet another at the junction,
so `lay_streets` stops them where the main street's own footpaths begin. The arm's implied crossing stands `CROSS_BEYOND`
(1 m) beyond that, at a point `kerb_point` puts on the footpath's line by interpolation. The point lies 7e-13 m off the line
(measured on a box at Florence Street). `node_crossings` tests by exact arithmetic and does not cut the footpath there;
`attach_ends` takes an end within 1e-6 m for one already on the line and leaves it. So the crossing ends 1 m from the
footpath's end, on its line, and the two do not meet. `join_loose` sometimes joins one end of such a crossing (at Florence
Street each of two crossings is joined at one end only); sometimes neither.

Neither the guard nor the reader's check sees it. Both measure from nodes found before and after, and here every node near
the mouth is new: the footpath's cut-back end, the crossing's ends. Counted by where things lie instead
(`n19/onl19.py`: walked dead ends within 0.3 m of another walked line, at a height within 1 m, with no node there):

| | Sydney | Melbourne |
|---|---:|---:|
| such ends in city8 | 3,349 | 5,781 |
| in city9 | 3,378 | 5,874 |
| new in city9 (none in city8 within 1 m) | 33 | 132 |
| of them, the walk to the line it lies on (to that line's nearer end) over 30 m; over 100 m | 9; 7 | 33; 16 |
| crossings joined at neither end (a piece of 9–11 m apart) | 0 | 5 |
| pieces cut from the main piece, found by where nodes lie (`n19/cut19.py`) | 0 | 0 |

I have not sorted city8's 3,349 and 5,781. `cut19.py` finds no piece cut: a node of city9 off its main piece that lies
within 1 m, height too, of a node on city8's main piece, with no node of city9's main piece within 1 m. (On city7 to city8 it
finds 6 small pieces in Sydney, 0.17 km, and none in Melbourne.)

The worst:

- **Duntroon Avenue at Babbage Road** (-33.78028, 151.19544, `syd9-duntroon.jpg`). City8 walked the mouth on the corner.
  City9's north footpath, 311 m, ends 1 m from the crossing's north end: a dead end. From the crossing's end to the
  footpath's end 1 m away is 642 m by the walk.
- Sydney's others over 30 m: -34.05796, 150.72301 (151 m to the line's nearer end); -33.85018, 151.01177 (132 m);
  -33.92640, 150.89879 (56 m); -33.82086, 151.03223 (40 m). At -33.98254, 151.14760 and -33.98909, 151.14632 (Florence
  Street) a piece already apart in city8, 92.5 m, is cut in two.
- Melbourne's five crossings joined at neither end: -37.93045, 145.05708; -37.91120, 145.10691 (`mel9-island.jpg`);
  -37.76082, 144.76607; -37.86030, 144.81926; -37.90040, 145.02957. Each is a piece of 9 to 11 m on its own; the footpaths
  either side end 1 m from it, dead ends of 207 to 244 m at two of them.
- Melbourne's worst walks: -37.85731, 144.81963 (665 m); -37.78963, 145.15663 (359 m, a new dead end of 338 m);
  -37.90965, 145.10719 (264 m); -37.81834, 145.12677 (111 m); -37.71996, 145.13715 (110 m).

`ENDS_ON_LINE` (b1598db) makes `attach_ends` join an end that lies within 1e-6 m of another walking line between its ends,
where that line has no end or cut within 0.05 m: the line is cut there and the end moved onto it, as for an end 0.1 mm off
or more. Mapped paths still meet each other only where OpenStreetMap joins them, as before. The test is a crossing whose end
the bake's own interpolation puts on a slanted footpath; on, the footpath is cut there once; off, as before, it is not.
On a box at Florence Street both crossings then meet both footpaths.

**Measured, it fails, and stays off.** `n19/run.sh <city> eol ON=eol` ran city9's rules with `ENDS_ON_LINE` on, from the
same state. In Sydney, against city9 (the reader's check, `n19/check-eol9-sydney.txt`):

| `ENDS_ON_LINE` against city9, Sydney | |
|---|---:|
| ends `attach_ends` moves onto a line | 238,429 (city9 120,367) |
| loose ends `join_loose` joins | 248,166 (city9 363,948) |
| links; walked km; the main piece, km | 2,310,275 (2,328,137); 51,046.6 (51,304.3); 50,102.0 (50,339.2) |
| p tiles that differ from city9's | 3,087 of 4,364 (`stations.json` the same) |
| pieces cut from the main one | 30, 1.877 km (the largest 475 m, at -33.93328, 151.16420) |
| marked nodes with no walked link after | 6 |
| pairs measured; over 30.5 m longer; not reached within 300 m more | 26,302,398; 42,172; 17,150 |
| pairs shorter by more than 15 m; by more than 100 m | 234,449; 14,918 |
| dead ends on another walked line with no node (`onl19.py`; city8 3,349) | 1,150; new against city8 33, one of them a walk over 30 m |
| dead ends by where their tips lie, against city9: new; gone | 133 (0.7 km); 1,853 (26.7 km, the longest 1,178 m at -33.63249, 151.03693) |

It does what it was written for: at Duntroon Avenue the crossing now meets the footpath, leaving a 1.0 m stub beyond it,
and the walks that shorten most run between points 1 m apart, about 245 m shorter, as at -33.85018, 151.01177, one of the
crossings above. But ends lying on a line within 1e-6 m are far more common than the corner rule's crossings: with the
switch, 118,062 more ends are moved onto a line, and `join_loose` makes 115,782 fewer joins, as those ends are no longer
loose. It also cuts 30 pieces, and that decides it. The one I traced is at -33.61515, 150.74770: a pedestrian area's middle
line (76 m) met a node at its far end in city9. With the switch the lines meeting there move about 1.5 m, and the middle
line's end meets nothing, so the line is a piece of its own. I have not traced why it does not follow them. One new dead end on a line costs a walk 34 m round (-33.91875, 151.12151): a 6.5 m footpath that met its
continuation is left on its own node there.

In Melbourne, measured by place only (`cut19.py` against city9; `onl19.py`), as Sydney decides it: 104,536 more ends moved
onto a line (390,774 against 286,238) and 100,989 fewer loose joins; 3,366 of 3,769 p tiles differ from city9's (`stations.json`
the same); the main piece 62,535.9 km to 62,341.2 km; 14 pieces cut, 1.128 km (the largest 357 m, at -37.58133, 144.73648).
Dead ends on another walked line with no node fall from city8's 5,781 to 2,382; 122 are new, 2 of them a walk over 30 m.

A narrower rule would join only the case the corner rule makes: an implied crossing's end lying on a laid footpath's line.
I have not written or measured it.

### `stations.json`, and the stops whose node moves

`n18/stations18.py` compares the entries' nodes. In Sydney no entry changes. In Melbourne four do, each by one node:

| Entry | Node moved | From | To |
|---|---:|---|---|
| bus:16226 Highview Ave/Camms Rd (stop) | 6.4 m | -38.09767, 145.27984 | -38.09772, 145.27987 |
| tram:18567 Dight Ave/Doncaster Rd (stop 50) | 0.1 m | -37.79439, 145.08093 | -37.79439, 145.08093 |
| tram:4145 Leicester St/Brunswick St (stop 17) | 8.3 m | -37.79533, 144.97909 | -37.79534, 144.97900 |
| tram:46893 Smithfield Rd/Racecourse Rd (stop 28) | 2.6 m | -37.78745, 144.92345 | -37.78747, 144.92345 |

The 4 stops in Sydney and 30 in Melbourne are the marked nodes the check counts: a stop's node in the p tiles, made where
the stop stands on a walking line (`attach_stops`). Sydney's four are not in `stations.json`. `n19/stops19.py` names each
by the stop it was made for and finds the node marked in its place:

- Sydney, 0.7 to 2.8 m: Doonmore St opp Penrith Public School (2.8 m), Cartwright Public School, Cartwright Av (0.8 m),
  Narwee Park, Mountview Av (0.7 m), Regent St at Princes Hwy (0.8 m).
- Melbourne, 30, median 2.0 m, the most 6.4 m (Highview Ave/Camms Rd); 23 of them named as tram stops are ("Stop 28:
  Smithfield Road"), 7 by two streets. The list is in `n19/stops98-melbourne.txt`.

Each is on a node nearby, as round 18 found: the count of marked nodes on a walked link is unchanged.

### Pictures

In `/private/tmp/claude-501/s/061021500201/scratchpad/n21/pics/`, drawn one at a time by `n21/pics21.sh` (`n21/pic21.py`,
round 17's picture with the new flag added):

- city10's walked links cyan, off its main piece magenta, with the tunnel flag grey;
- city8's stretches that city10 lacks red, and city10's that city8 lacks green;
- links with the tunnel flag where city8 had none at that place yellow.

- **Flinders Street's corner and City Square, before and after:** `mel-fss-corner-city8.jpg` and
  `mel-fss-corner-city10.jpg`, `mel-city-square-city8.jpg` and `mel-city-square-city10.jpg`. The "before" pictures are city8
  drawn against itself. Also `mel-fss-west-city10.jpg`, the Elizabeth Street end, where the platforms' paid side meets its
  gate links, and `mel-parkville-city10.jpg`, Parkville's pieces left apart (magenta).
- **The corner rule's places, city8 to city10** (city10 is city9 there, but for the flag):
  - six places at random in each city, `syd-random1.jpg` to `syd-random7.jpg` and `mel-random1.jpg` to `mel-random6.jpg`.
    Sydney's first is drawn on grey, as the aerial server sent nothing for it; its seventh stands beside it.
  - `syd-rosebud-lane.jpg`;
  - `mel-junction.jpg`;
  - the guard's corners, `syd-guard-cut.jpg`, `syd-guard-longer.jpg`, `mel-guard-cut.jpg` and `mel-guard-longer.jpg`;
  - the crossings that stop short, `syd-duntroon.jpg` and `mel-island.jpg`.
- Round 19's Flinders Street pictures, on city8, are in `n19/pics9/`.

### Where the bakes are

city9 and city10 are in `web/public/<city>/` of this worktree, beside city7 and city8; none is committed (`web/public` is
not tracked).

| | Sydney | Melbourne |
|---|---|---|
| city9 (ab65d14): version; time, peak memory | 023a29b8b1; 33 min 53 s, 13.4 GB | de3925762c; 65 min 56 s, 21.8 GB |
| city10 (c3da257): version; time, peak memory | 1883280511; 34 min 26 s, 13.9 GB | ccf3fb00d6; 60 min 47 s, 21.8 GB |

Both were baked by copying city9 (or city8) with `cp -cR` and running `paths.py tiles` into the copy, from
`n14/state2-<city>.pkl`, the state city8 was baked from.

The rules on: city8's, with `CORNER_OWN = 'mapped'`, `CORNER_SEP_FOOT`, `CORNER_MEDIAN`, `CORNER_GUARD`, `BURIED_PAID`, and
in city10 `BELOW_FLAG`. Off: `BELOW_PATHS`, `LOOSE_TWICE`, `ENDS_ON_LINE`. Nothing is packed, pinned, pushed or merged.

### Where things are

In `/private/tmp/claude-501/s/061021500201/scratchpad/` (scratch, cleared by a reboot):

- `n21/` (the flag, city10):
  - the bake: `bake10.sh`, `bake10-<city>.log`; `measure21.sh` and `m21-<city>.txt`;
  - the flag and the census: `flag21.py`, with `flag910-<city>.txt`, `flag810-<city>.txt` and `flag910j-sydney.txt`
    (the joins left, listed); `ruleb21.py` and `ruleb21.txt` (the ways rule (1) flags, and `LEVEL_BURIED`'s open ways);
    `above21.py` and `above21.txt` (what lies over them);
  - the pieces and marks: `cut910-<city>.txt`, `cut810-<city>.txt`, `marks21.py`, `marks10-<city>.txt`,
    `stations910-<city>.txt`;
  - the reader's check: `check-c910-<city>.txt` and `check-c810-<city>.txt`;
  - the paid sides: `paidnet21.py`, `paidnet10-<city>.txt`, `paidtab21.py` and `paidtab10-<city>.md`;
  - single places: `box21.py` (a box built as committed, its links with their sources and ways), `linkat.py` (links by
    id and what meets their ends), `fsscorner.py` (the map's walk at Flinders Street's corner);
  - the pictures: `pic21.py`, `pics21.sh`, `pics/`.
- `n20/` (BURIED_UP's mends, city9):
  - the bake: `bake9b.sh`, `bake9-<city>.log`;
  - the measures: `measure20.sh`, with `m20-<city>.txt`, `cut89-`, `cutr9-` and `cut79-<city>.txt`,
    `check-{r19,c89,c79}-<city>.txt`, `deadends89-`, `onl89-`, `stops89-` and `stations89-<city>.txt`;
  - the paid sides as `paid_sides` reads them: `paid20.py`, `paid-<city>.pkl` and `.txt`; `why20.py`, `piece20.py` and
    `parkville-pieces.txt`.
- `n19/` (round 19): as its note listed, with round 19's city9 moved to `n19/city9r19-<city>`.

## 10 December 2026, round 22: city11 written, not baked (covered ways under a bridge are at the street); buildings' passages measured; a spare bit

City11's rule is committed and tested, and measured on the state, the one city8 to city10 were baked from. It is not baked:
you asked me to wait until bake24 has run on city10. `COVER_INSIDE` (d691a12) changes one thing. A `covered` tag now puts a
way below the street only where half or more of it lies inside buildings' outlines; `indoor`, as before, puts it there
wherever it lies.

- On the state, 47 of Sydney's 92 ways flagged for their cover alone (1.50 km) and 50 of Melbourne's 155 (1.26 km) are
  now at the street. In box bakes about them, 66 links (1.28 km) and 52 links (0.56 km) lose the flag, and nothing else
  changes.
- Of the five ways you named, two are walks through Warringah Mall, tagged indoor, and they keep the flag. The other
  three lose it: a covered driveway along Macquarie Centre's edge, the Western Distributor's ramp under its viaducts (no
  walking or riding link lies on it), and an aisle of a car park half under a large building.
- Round 21's census of what lies over these ways read buildings drawn as closed ways but not those drawn as
  multipolygons, so it put Warringah Mall's walks under "a higher way". The split below replaces it.

Buildings' passages at the street carry the flag on 9.35 km of walking links in Sydney and 2.43 km in Melbourne. 179 and
41 nodes are met only by them, so no trip end joins there, and no walker is drawn on them. No counted site's nearest link
is one. I propose the second of your two answers: clear the tunnel flag on them and mark them with a bit of their own, as
the tile has spare bits. Nothing is changed for it.

The escalators flagged since city8 are left as they are (below). Item d is unchanged. Nothing is pushed, merged, packed or
pinned, and nothing is committed into `web/public`.

| Commit | What |
|---|---|
| d691a12 | `COVER_INSIDE`, on: `covered_only`, `covered_inside` (buildings' outlines from the extract, `building=roof` aside), `inside_ways`, `cover_below`; the state's `COVER_IN`, read from the extract where an older state lacks it; tests |
| (last) | this note |

The tests: 367 in `tools/bake/tests`, all pass. Five are new:

- `BelowStreet` gains a covered path on layer -1 out of any building, which stays unflagged, and an indoor one, which is
  flagged. With `COVER_INSIDE` off the covered one is flagged, as in city10.
- `CoveredInside` tests which ways `covered_only` takes, and `inside_ways` with two outlines that together hold 6 m of a
  10 m way. It also tests `cover_below` with the switch on and off.

### Covered ways at the street (`COVER_INSIDE`, d691a12)

- **The rule.** For `BELOW_FLAG` a way is under cover (`cover_below`) if it is `indoor`, or if it is `covered` and half or
  more of its length (`COVER_SHARE`) lies inside buildings' outlines. This holds both where rule (1) flags a way and where
  a flagged way is classed below. A way with a level tag under 0 is below by its level, as before.
- **The outlines.** `covered_inside` reads every area of the city's extract tagged `building`, ways and multipolygons
  alike, as `carpark_outlines` and `paid_sides` read theirs. It reads only those near a covered way on a negative layer,
  and gives the state `COVER_IN`: the ids of the ways half or more inside. It takes 15 s in Sydney and 21 s in Melbourne.
  `tiles` fills `COVER_IN` from the extract when the state was written before it existed, as `n14/state2-<city>.pkl` was.
- **`building=roof` is left out.** It is a roof with no walls, an awning or a canopy, over a way at the street. Counting
  roofs would keep 4 more ways under cover in Sydney (four 15 m service ways at -33.72124, 150.83974) and 32 in Melbourne.
  Among Melbourne's 32 are Howey Place (`highway=pedestrian`, w16862953, 61 m), a lane roofed between buildings that meets
  a street at its north end (`mel-w16862953.jpg`), and an aisle of the car park at Macedon Plaza (the map's name for the
  building beside it; w1545375736, 180 m).

**On the state** (`n22/cover22.py`):

| Rule (1)'s ways in city10 | Sydney | Melbourne |
|---|---|---|
| all | 111, 4.64 km | 168, 5.12 km |
| indoor, kept under cover wherever they lie | 19, 1.32 km | 13, 0.46 km |
| covered only, half or more inside buildings: kept | 45, 1.82 km (29 service ways, 10 footways, 3 steps, 3 tertiary) | 105, 3.40 km (57 service ways, 42 footways) |
| covered only, out of buildings: now at the street | 47, 1.50 km (15 footways, 9 service ways, 6 cycleways, 5 motorway, 2 motorway links, 2 paths, 2 steps) | 50, 1.26 km (29 service ways, 18 footways) |

**On the links** (`n22/cbox22.py`). The ways left at the street fall into clusters: Sydney's 47 into 27, Melbourne's 50 into 35. A box of 250 m about each
cluster (grown to hold its ways) was built and finished twice from the state, with `COVER_INSIDE` off (city10's rule) and on,
and every link was compared by tile, source and ends. No link is added, removed or moved in any box; only the flag
changes.

| Links whose flag changes, city10's rule to city11's | Sydney | Melbourne |
|---|---:|---:|
| to unflagged: the way's own link, street | 13, 512 m | 2, 28 m |
| to unflagged: the way's own link, path | 13, 218 m | 33, 302 m |
| to unflagged: the way's own link, street, not walked | 12, 179 m | 4, 56 m |
| to unflagged: the way's own link, footpath | 8, 115 m | 2, 54 m |
| to unflagged: the way's own link, cycleway, not walked | 7, 99 m | 0 |
| to unflagged: the way's own link, shared | 4, 86 m | 0 |
| to unflagged: the way's own link, mall | 0 | 4, 61 m |
| to unflagged: the way's own link, crossing | 4, 4 m | 6, 54 m |
| to unflagged: the way's own link, steps | 3, 57 m | 1, 1 m |
| to unflagged: loose join, path | 1, 5 m | 0 |
| to unflagged: the way's own link, track | 1, 5 m | 0 |
| all | 66, 1.28 km | 52, 0.56 km |

- Only one join changes, a 5 m loose join in Sydney that met a way now at the street.
- In 6 of Sydney's boxes and 21 of Melbourne's, neither run flags any link: their ways are private footways and service ways
  (10 of Melbourne's 22 private) and motorway ramps, the Western Distributor's among them, with no flagged walking or riding
  link on them.
- Within the boxes, nodes where a flagged link meets only unflagged laid links go from 33 to 28 in Sydney and from 15 to 10
  in Melbourne (`below_street`'s count over each whole box).

**One pair the rule splits.** Macquarie Centre's two covered driveways run side by side along its south-east edge
(`building=retail`, "Macquarie Centre", in the map), one-way and 2.07 and 2.1 m high. w356256687 (239 m) lies 62% inside
the centre's outline and keeps the flag; w356256683 (172 m), 38% inside, loses it. Whether they go below the street, the
aerial cannot show, as they run under the building's edge and its roof-top car park.

### The ways you named, from the aerial

Pictures in `/private/tmp/claude-501/s/061021500201/scratchpad/n22/pics/` (`n22/way22.py`). Each way is drawn in orange,
buildings' outlines (ways and multipolygons) in white, and bridges and ways on layer 1 or more in yellow.

- **w551565371** (Sydney, 223 m, `highway=footway`, `indoor=yes`, `covered=yes`, `layer=-1`; `syd-w551565371.jpg`).
  It is a walk inside Warringah Mall (`building=retail`, "Warringah Mall", 2 levels in the map), 100% inside its outline.
  It runs from the edge of an open car park along a glazed roof into the centre. It is not under a bridge: round 21's
  census missed the centre's outline, a multipolygon, and counted the roof-top car park's service way, on layer 1, over
  it. Whether it is below the street, the aerial cannot say. Its `indoor` tag keeps the flag.
- **w41694975** (Sydney, 261 m, footway, `indoor=yes`, `covered=yes`, `layer=-1`; `syd-w41694975.jpg`). It is another
  walk inside Warringah Mall, 99% inside its outline and that of its "Orange Car Park" (`building=parking`). It runs
  along the centre's east side, between the shops and the car park deck. It keeps the flag, as indoor.
- **w356256683** (Sydney, 172 m, `highway=service`, `covered=yes`, `layer=-1`, `maxheight=2.07`, one way;
  `syd-w356256683.jpg`, and its twin `syd-w356256687.jpg`). It is a driveway under the edge of Macquarie Centre and its
  roof-top car park, 38% inside the centre's outline. The aerial shows only the roofs over it. It is now at the street.
- **w196842707** (Sydney, 148 m, `highway=motorway_link`, "Western Distributor", `covered=yes`, `layer=-2`, two lanes,
  toll; `syd-w196842707.jpg`). It is a ramp under the Western Distributor's two viaducts (`bridge=viaduct`, layers 1 and
  2), the bridges over them (layers 2 and 3) and the King Street Offramp's bridge. No building stands over it. The aerial
  shows the decks above it, not the ramp. It is not walked, and it is now at the street.
- **w1240068925** (Melbourne, 233 m, `service=parking_aisle`, `covered=yes`, `layer=-1`; `mel-w1240068925.jpg`). It is a
  car park aisle that runs half across an open car park in front of a large building and half under the building: 44%
  inside its outline. The open half is plainly at the car park's ground, which the street's driveway enters. It is
  not below the street, and it is now at the street.

Others drawn on the way: Hickson Road Cycleway (w1261799837, 52 m, `cutting=yes`, `covered=yes`, `layer=-1`;
`syd-w1261799837.jpg`), in the cutting under a grassed island between two loops of road and the bridges of Argyle and
Munn Streets (layer 1). It is below the streets on the bridges and level with the road in the cutting, and it is now at
the street. Also a covered walk between low buildings, its canopy plain on the aerial (w1022875817, `access=private`), a
footway along a street's edge under trees (w448475744), and Howey Place and Macedon Plaza's aisle (above): all at the
street.

### Buildings' passages at the street (measured; nothing changed)

A passage at the street is a way tagged `tunnel=building_passage` with no level tag or one wholly 0 or over. A bake's
passage link is a link of city10 with the tunnel flag, mapped, whose middle lies within 0.5 m of such a way and which runs
along it (`n22/bp22.py`).

| | Sydney | Melbourne |
|---|---|---|
| the map's passages at the street | 715 ways, 19.00 km (354 footways, 270 service ways, 68 steps) | 267 ways, 8.24 km (147 service ways, 79 footways, 10 busways) |
| city10's links on them, all with the tunnel flag | 470, 9.35 km, all walked (42 ridden too, 0.35 km) | 112, 2.43 km, all walked (4 ridden too) |
| by kind | path 371, steps 54, shared 17, footpath 13, mall 13, street 2 | path 90, steps 9, footpath 7, mall 5, shared 1 |
| walking nodes a passage link meets | 705 | 180 |
| of them, met by passage links alone (the end of a single link) | 179 (61) | 41 (18) |
| of them, met by flagged links alone | 225 | 46 |
| counted sites within 15 m of a passage link | 2 of 322 | 1 of 537 |
| counted sites whose nearest link of their mode is one | 0 | 0 |

The service ways in passages have no links, as the bake keeps no carriageway in a tunnel; hence 9.35 km of 19.00. The
three counted sites near a passage are two City of Sydney surveys (29, Argyle Street between Harrington and George
Streets; 38, George Street between King and Market Streets) and one of Melbourne's pedestrian counters (66, "QV2
Apartments, 300 Swanston Street"). Each has a nearer link at the street. M's `match` takes no flagged link
(`modellib/counts.py:373` on M's branch at 8d25daa), so a counter beside a passage would be matched past it. The weeks
city10's tiles carry on these links are the bake's representative ones; none is counted.

**What the page draws differently for a flagged link.** I read R's branch at b369da1, `web/src` and `shared`. Three
places read the bit, and nothing else does:

- `web/src/engine/people-plan.ts:252`: the plan of figures skips a link with the flag, so no walker or rider is drawn on it
  ("a link in a tunnel lies at the height of the ground above it, and no one is drawn on it");
- `web/src/engine/people.ts:419`: no flow ribbon is made along it;
- `web/src/engine/people-plan.ts:447`: the info panel lists "in a tunnel" among its facts.

So a passage at the street shows no walkers and no ribbon, and the panel calls it a tunnel. On M's branch the trip ends
join only nodes with a link out of a tunnel (`Graph.street`, `modellib/assign.py:304`), so the 179 and 41 nodes join no
trip end. Counters and count lines take no flagged link (`counts.py:373`, `377`, `455`, `656`).

**A spare bit.** `ptile.py` writes byte 2's bits 6 and 7 as 0, byte 6's bits 4 to 7 as 0, and byte 7 as 0. So the tile has
room for "covered at the street" without a new byte.

**I propose the second answer.** Clear the tunnel flag on buildings' passages at the street, and mark them with byte 2's
bit 6, "covered at the street".

- Byte 2 holds the facts of the link's way (mapped, crossing, side), and this is one more.
- A reader that ignores the bit sees a link at the street, as it is: R's page draws walkers and ribbons there, and M's trip
  ends and counters may join it. So the change is safe before either reads the bit, and each may read it when it wants to.
  The panel might say "under a building", and a drawing might keep rain or sun off it.
- The same bit could carry the ways already at the street under cover that no flag marks. On the state these are covered
  ways (53.2 km in Sydney, 48.4 km in Melbourne, many of them awnings) and indoor ways at the street (22.7 and 14.4 km).
  So could the covered ways `COVER_INSIDE` now leaves at the street (47 and 50).
- Clearing the flag alone would lose what the map says and gain nothing over the bit.

What it would change, for R and M to weigh: the contract's line for byte 2 (bit 6 "covered at the street", with the
tunnel bit then meaning only below the street), and, for M, 179 and 41 nodes newly open to trip ends. I have changed
nothing for it.

### The escalators flagged since city8

Left as they are, as you say. Escalators 1388936532 and 1388936529 at Flinders Street's Swanston Street corner carry
`layer=-1` and `tunnel=yes` and no level tag, so their tag wins and the flag stays, though they rise to the street. It
changes no join, as their top node meets the street. A way up mapped like that keeps the flag wherever it is: the rule
reads the level tag for ways up, and these have none.

### Where things are

In `/private/tmp/claude-501/s/061021500201/scratchpad/n22/` (scratch, cleared by a reboot):

- `cover22.py` and `cover-<city>.pkl`: the rule on the state, way by way;
- `roof22.py`: what counting `building=roof` would add;
- `cbox22.py`, `cbox-<city>.txt` and `.pkl`: the box measures, link by link;
- `covst22.py`: the ways at the street under cover that no flag marks;
- `bp22.py` and `bp-<city>.pkl`: the passages at the street;
- `way22.py` and `pics/`: the ways on the aerial.

## 10 December 2026, round 23: buildings' passages at the street lose the tunnel flag; byte 2's bit 6, covered at the street; measured, not baked

Your decision on round 22's proposal is committed (354e14c) and measured on the state, tile by tile against city10. It is
not baked: city11 waits for bake24 and your word. The tunnel flag now means only "below the street". A building's passage at
the street (`tunnel=building_passage` with no level tag, or one wholly 0 or over, whatever its layer) no longer carries it.
Byte 2's bit 6 says "covered at the street". It goes on every link without the flag of a way under cover by its tags: such a
passage, or a way tagged `covered` or `indoor`. Nothing reads the bit yet. R's code and M's are unchanged.

- **The flag is cleared** on 672 links (14.81 km) in Sydney and 252 (5.74 km) in Melbourne. No link gains it.
  - Passages at the street: 608 links (13.74 km) and 212 (5.28 km).
    - Their own links: 483 and 112. These are the 470 and 112 you quoted, counted another way (see the notes).
    - The network's lines along the passages' service ways: 125 and 100.
  - Round 22's covered ways out of buildings (`COVER_INSIDE`): 61 and 39.
  - Joins whose two ends are no longer both below the street: 3 and 1.
- **The bit** is on 4,859 links (84.24 km) in Sydney and 3,389 (61.52 km) in Melbourne.
  - It goes on every cleared link except the joins.
  - It also goes on 4,190 links (69.44 km) and 3,138 (55.79 km) that had no flag in city10.
  - No link has both the bit and the flag.
- **Nodes where a trip end may join:** 255 more in Sydney and 68 more in Melbourne. 244 and 52 of them are passage nodes
  that only flagged links met in city10. No such node is left.
- **Counted sites:** no site's nearest link changes. Round 22 found three sites within 15 m of a passage, and they are still
  the only ones within 15 m of a cleared link. Each has a nearer link at the street.

Nothing is pushed, merged, packed or pinned, and nothing is committed into `web/public`.

| Commit | What |
|---|---|
| 354e14c | `PASSAGE_STREET` and `COVERED_BIT`, on: `street_passage`, `under_roof`, `covered_street`; `below_street`'s first step (0) clears the flag on passages at the street; a kept twin takes the bit from a dropped one; `ptile.py` packs and reads the bit and refuses it with the tunnel bit; ARCHITECTURE.md's table and paragraph; tests |
| (last) | this note |

### What the bake does

- **(0), in `below_street`, before its three rules.** The links of a building's passage at the street lose the flag their
  tag gave them. The passage is then a way at the street to the rules that follow, as an unflagged way is. In city10 a passage
  on a negative layer with no level tag was below the street, and a join between two of its nodes took the flag. Such joins
  now take none.
- **`covered_street`, after `below_street` and before twins are dropped.** The bit goes on every link without the flag
  whose way is under cover by its tags. Those are a way's own links, and the bake's own lines along a covered street: its
  footpaths, lanes, crossings and corners, which carry the street's tags as they do for the flag. A link with the flag never
  takes the bit. Where two twins are one, the kept one takes the bit from the dropped one, unless it has the flag.
- **The tile.** `ptile.pack` sets byte 2's bit 6 for `covered` and refuses a link with both `covered` and `tunnel`.
  `ptile.unpack` gives `covered: True` only where the bit is set, so the fixture and every link without it read as
  before. Bit 7 of byte 2 stays 0.
- **The contract.** ARCHITECTURE.md's table now says that byte 1's bit 6 means below the street, and never a building's
  passage at the street since 10 December 2026. It gives byte 2's bit 6, dated, and a paragraph says what it marks and that
  nothing reads it yet. docs/ACTIVE_TRAVEL_PLAN.md is yours, and your branch has a later copy of it (963cdd4), so I left it.
  A line for its amendments, if you want one:

  > *Covered at the street* (10 December 2026). Bit 6 of a link's byte 2, which the contract left as 0, says the link
  > is at the street under a building or a roof: a building's passage at the street (`tunnel=building_passage` with no
  > level tag or one of 0 or over), or a way tagged `covered` or `indoor` that is not below the street. Such a passage no
  > longer carries the tunnel bit, which now means only that a link is below the street. A reader that ignores bit 6 sees
  > a link at the street. Nothing reads it yet; its first use goes to Viveka first.

- **What is not changed.** `shared/movement/ptile.ts` is R's code and is not changed. Its comment repeating the byte layout
  does not name bit 6; that line can wait for the first use of the bit. The escalators flagged since city8 are left as
  before.

### Tests

373 bake tests pass (`python -m unittest discover -s tests` in tools/bake); 6 are new or changed:

- `BelowStreet.test_flags`: the passage at the street is cleared, and so is a passage on layer -1 with no level tag. A
  passage tagged level -1 keeps the flag. The node count is 7 before and 0 after.
- `test_passages_at_the_street_with_passage_street_off`: city10's flags.
- `test_covered_at_the_street`: the bit on made-up links. It goes on the passages, the covered way at level 0 and the
  covered way out of a building, and not on the covered way inside a building, the indoor way or the passage at level -1,
  all three below.
- `CoveredInTheTile`, **reading the bit and the cleared flag from a written tile**: a building's passage and a covered path
  south of a made-up street, through `build`, `finish`, `ptile.pack` and `ptile.unpack`. Their links read back `covered` and
  not `tunnel`; no other link carries the bit; byte 2's bit 7 is 0 everywhere.
- `PTile.test_covered_at_the_street`: the packer's round trip. The bit is read back where set and only there; the byte's other
  fields and byte 1 are as for the same link without it; `covered` with `tunnel` is refused.

The page's movement tests pass: 24 pass and 1 is skipped (`npx vitest run tests/movement.test.ts`). The new one is **a reader that ignores
the bit**: the page's own decoder (`readPTile`) reads the fixture tile with bit 6 set in byte 2 of every link without the
tunnel bit, and gives exactly the links the bake wrote, each one at the street.

### The measure (`n23/v23.py`, `n23/tab23.py`)

Each tile that any part of a passage at the street, or of another covered or indoor way, touches was built and finished in a
box of the tile and 200 m about it, under 354e14c with all three of city11's rules on (`COVER_INSIDE`, `PASSAGE_STREET`,
`COVERED_BIT`). Its links were compared with city10's same tile by id. Sydney has 575 tiles, 149 of them touching a passage; Melbourne has 581, 113 of them touching one. Two workers a city took
about 2¼ hours for Sydney and 3 hours 10 minutes for Melbourne (20:10 to 22:24 and 23:18). They ran under `nice`, at 20
since your message.

Matching by id:

- Sydney: 788,045 of 788,990 links have city10's id; Melbourne: 1,108,204 of 1,109,185. Every matched link has the same
  ends.
- The unmatched links are 945 (106.8 km) in Sydney and 981 (104.3 km) in Melbourne. City10 also has links not in the
  measure: 884 (98.0 km) and 984 (102.4 km).
- They are spread over about 215 tiles in each city, mostly the bake's footpaths and riding lines beside streets. I have
  not traced why their ids differ.
- None of them is a passage, has the bit, or has the flag, before or after. So every change is counted.
- The node table below counts matched links alone, so its two columns differ only by the flags.

**Links whose flag changes.** All go from flagged to unflagged. "Walked" counts links people walk on; the rest are
ridden only.

| | Sydney | Melbourne |
|---|---|---|
| a building's passage at the street, its own links | 483, 9.91 km: path 383, steps 57, shared 17, footpath 13, mall 13 | 112, 2.43 km: path 90, steps 9, footpath 7, mall 5, shared 1 |
| a building's passage at the street, the network's lines along a passage's service way | 125, 3.83 km: street 123 (40 ridden only), footpath 2 | 100, 2.85 km: street 92 (25 ridden only), footpath 8 |
| a covered way out of a building (`COVER_INSIDE`, round 22) | 61, 1.06 km: street 24 (12 ridden only), path 13, footpath 8, cycleway 5, shared 4, crossing 4, steps 2, track 1 | 39, 0.45 km: path 23, street 6 (4 ridden only), mall 4, crossing 3, footpath 2, steps 1 |
| a join whose two ends are no longer both below | 3, 0.01 km (path) | 1, 0.01 km (path) |
| any other cause | 0 | 0 |
| all | **672, 14.81 km**; walked 615, 13.24 km | **252, 5.74 km**; walked 223, 4.52 km |

**Links with the bit, covered at the street.** A way's own links are separated from the bake's lines along a covered
street: its footpaths, riding lines, lanes, crossings and corners.

| | Sydney | Melbourne |
|---|---|---|
| a passage, its own links | 483, 9.91 km | 112, 2.43 km |
| a passage, the bake's lines | 125, 3.83 km | 100, 2.85 km |
| `covered`, its own links | 1,684, 28.22 km: path 1,152, footpath 207, steps 124, shared 114, crossing 46 | 1,730, 28.36 km: path 1,275, footpath 250, shared 89, steps 66, mall 25 |
| `covered`, the bake's lines | 907, 20.03 km: street 683, footpath 152, crossing 53, lane 19 | 633, 13.47 km: street 419, footpath 122, crossing 82 |
| `indoor`, its own links | 1,624, 21.87 km: path 1,340, steps 262 | 742, 13.14 km: path 508, steps 211, mall 23 |
| `indoor`, the bake's lines | 11, 0.32 km | 45, 1.16 km |
| taken by a kept twin from a dropped one | 25, 0.05 km (crossings 25) | 27, 0.11 km |
| all | **4,859, 84.24 km** | **3,389, 61.52 km** |
| of them, flagged in city10 (cleared above) | 669, 14.80 km | 251, 5.73 km |
| of them, unflagged in city10 | 4,190, 69.44 km | 3,138, 55.79 km |
| walked; ridden | 4,443, 74.59 km; 1,009, 24.82 km | 3,137, 51.63 km; 664, 18.24 km |
| with the flag as well (must be none) | 0 | 0 |

**Walking nodes.** The count covers the measured tiles and their edges, matched links only (`n23/tab23m.py`).

| | Sydney, city10 | Sydney, after | Melbourne, city10 | Melbourne, after |
|---|---:|---:|---:|---:|
| a passage link meets | 869 | 869 | 324 | 324 |
| only passage links meet (of them, the end of a single link) | 208 (65) | 208 (65) | 47 (22) | 47 (22) |
| a passage link meets, and only flagged links | 244 | **0** | 52 | **0** |
| a trip end may join (a walking link without the flag meets it) | 1,224,854 | 1,225,109 (+255) | 1,995,296 | 1,995,364 (+68) |
| a trip end may join, and a passage link meets | 625 | 869 (+244) | 272 | 324 (+52) |
| a flagged link meets only unflagged links the bake laid | 183 | 144 | 63 | 45 |
| all | 1,227,625 | 1,227,625 | 1,996,180 | 1,996,180 |

### Notes

- **Round 22's count, and the passages' service ways.** The two rounds count a passage's links differently.
  - Round 22 counted by place: mapped links with the flag whose middle lay within 0.5 m of a passage. That gave 470 and
    112.
  - This round counts by the way a link comes from. Its own links number 483 and 112; Sydney's 13 extra are ones round
    22's test of place missed.
  - Round 22 said the passages' service ways have no links. They have none of their own. But the network lays its riding
    line along them, and in a few places a footpath beside: 125 links in Sydney and 100 in Melbourne.
  - Some of these are walked and some ridden only. They had the flag in city10, and they lose it now with the rest.
- **Passages on upper floors.** `street_passage` takes a level tag wholly 0 or over, as round 22 proposed. Your message
  said "level 0 or none".
  - The difference is passages tagged level 1 or over: 23 links (0.41 km) in Sydney and 7 (0.73 km) in Melbourne.
  - They lie above the street, not below it, so they lose the flag and take the bit.
  - If you meant level 0 or none strictly, `street_passage` needs one more test. I have not added it.
- **Upper floors carry the bit.** The bake lays every covered or indoor way at the ground, as it did before. So the bit,
  "covered at the street", also goes on ways the map puts on an upper floor. On the state (`n23/lv23.py`):

  | Ways on level 1 or over | Sydney | Melbourne |
  |---|---:|---:|
  | indoor | 10.68 km | 3.92 km |
  | covered | 1.99 km | 1.38 km |
  | passages | 0.39 km | 0.72 km |

  The tile holds no level, so the first reader of the bit may want one.
- **The links' length and the ways'.** The bit's links run 84.24 km in Sydney and 61.52 km in Melbourne. The ways under
  cover by their tags run 99.9 and 74.7 km on the state (`lv23.py`). The bake lays no link on some of these ways, and it
  lays its own lines along a covered street. I have not broken the difference down.
  - Your 75.9 and 62.8 km were round 22's figures for ways at the street that no flag marks.
  - The links that had no flag and now carry the bit run 69.44 and 55.79 km.
- **Counted sites** (`n23/cnt23.py`, as `bp22.py` did for passages). The three sites within 15 m of a cleared link are
  round 22's:
  - City of Sydney surveys 29 (Argyle Street) and 38 (George Street);
  - Melbourne's counter 66 (QV2 Apartments, 300 Swanston Street).

  For each, the nearest link of its mode without the flag after city11's rules is not a cleared one. M's `match` takes no
  flagged link, so city11 may let it take these, but no counted site is matched to one.
- **What city11 changes on the page and in the model.**
  - R's page will draw walkers and ribbons on the cleared links, as on any link at the street. Their panel will no longer
    say "in a tunnel".
  - No new words reach a visitor.
  - M's `write.py` rewrites only the `w` and `r` sections and proves the other bytes unchanged, so the bit survives the
    model's weeks.
  - M's trip ends may join the nodes above.
- **Not changed.** The escalators flagged since city8, R's code and M's code. City9 and city10 are as they were, and
  nothing is baked.

### Where things are

Scratch, in `/private/tmp/claude-501/s/061021500201/scratchpad/n23/`:

- `v23.py`: the measure, one tile at a time, two workers a city.
- `v-<city>-0.pkl`, `v-<city>-1.pkl`: its rows, with logs `v-<city>-0.txt` and `v-<city>-1.txt`.
- `tab23.py` and `tab23m.py`: the tables. The second counts nodes on matched links only.
- `chk23.py`: the unmatched links, and the passages cleared by their level tag.
- `cnt23.py`: the counted sites.
- `lv23.py`: the bit's ways on the state, by level.
- `count23.py`: the tile counts.

## 11 December 2026, round 24: city11 baked; the whole bake against city10, link by link

City11 is baked in both cities from 354e14c (the tools at c987583 are the same), with `COVER_INSIDE`, `PASSAGE_STREET` and
`COVERED_BIT` on. It changes exactly what round 23 measured, and nothing else.

- Every link of city10 has its twin in city11 by id, and every link of city11 has one in city10. That holds on every tile,
  in both cities.
- No field but the tunnel flag and the covered bit changes on any link.
- The flag is cleared on 672 links (14.81 km) in Sydney and 252 (5.74 km) in Melbourne. These are the very links round 23
  measured, and no link gains the flag.
- The bit goes on 4,859 links (84.24 km) and 3,389 (61.52 km). These too are exactly round 23's links, and none of them has
  the flag.
- Trip ends may join 255 more walking nodes in Sydney and 68 more in Melbourne.
- No counted site's nearest link changes.

Nothing is pinned, packed, pushed or merged, and nothing is committed into `web/public`.

| | Sydney | Melbourne |
|---|---|---|
| city11: version (pin) | **56e2861ddf** | **b38f12ed80** |
| time, peak resident memory | 30 min 24 s, 13.5 GB | 45 min 7 s, 22.5 GB |
| city10 (for comparison) | 1883280511; 34 min 26 s, 13.9 GB | ccf3fb00d6; 60 min 47 s, 21.8 GB |

### How it was baked

I copied city10 to `web/public/<city>/city11` with `cp -cR` and ran the committed `paths.py tiles` into the copy, from
`n14/state2-<city>.pkl`, the state city8 to city10 were baked from. The two cities baked side by side at normal priority,
as you said (`n24/bake11.sh`, logs `n24/bake11-<city>.log`). The rules that are on are city10's, with the three added.

### The whole bake against city10 (`n24/run24.sh`, `n24/cmp24.py`)

Every file and every p tile was compared, not a box.

| | Sydney | Melbourne |
|---|---|---|
| files outside `p`, and on one side only | 18,131; none | 14,413; none |
| files outside `p` that differ | `meta.json` and `.gz`, only its `v` | the same |
| `stations.json` | the same, byte for byte | the same |
| p tiles; the same byte for byte | 4,364; 3,956 (408 differ) | 3,769; 3,408 (361 differ) |
| links | 2,328,137 on both sides | 3,880,846 on both sides |
| links without a twin by id: only in city10; only in city11 | **0; 0** | **0; 0** |
| matched links whose fields, besides the flag and the bit, differ | **none** | **none** |

So the 945 and 981 links round 23's measure could not match were its boxes' edges, as you thought. The whole bake has none.

### The flag and the bit against round 23's measure

| | Sydney | Melbourne |
|---|---|---|
| flag cleared | 672, 14.81 km (walked 615, 13.24 km) | 252, 5.74 km (walked 223, 4.52 km) |
| by cause: a building's passage at the street | 608, 13.74 km | 212, 5.28 km |
| by cause: a covered way out of a building (`COVER_INSIDE`) | 61, 1.06 km | 39, 0.45 km |
| by cause: a join | 3, 0.01 km | 1, 0.01 km |
| by cause: other | 0 | 0 |
| cleared as round 23 measured, link by link; measured but not cleared | 672 of 672; 0 | 252 of 252; 0 |
| flag set | 0 | 0 |
| the bit | 4,859, 84.24 km | 3,389, 61.52 km |
| by tag: passage, covered, indoor, taken from a dropped twin | 608, 2,591, 1,635, 25 | 212, 2,363, 787, 27 |
| the bit as round 23 measured, link by link; measured but not in the bake | 4,859 of 4,859; 0 | 3,389 of 3,389; 0 |
| the bit with the flag | 0 | 0 |
| the bit on links walked | 4,443, 74.59 km | 3,137, 51.63 km |
| the bit on links ridden | 1,322, 26.30 km | 858, 19.01 km |

The ridden figure is the one place the tables differ from round 23's, which gave 1,009 and 664. Round 23 built each tile
only as far as `finish`, but `tiles` goes on to open short gaps between riding links for riders walking their bicycles
(`push`). That step puts riding on 313 more of the bit's links in Sydney and 194 in Melbourne, all of them with `push`. The
links and their bits are the same. Round 23's "ridden" left the pushing out, so the figure here is the right one.

### The nodes where a trip end may join

These are walking nodes that a walking link without the flag meets, over the whole city.

| | Sydney, city10 | Sydney, city11 | Melbourne, city10 | Melbourne, city11 |
|---|---:|---:|---:|---:|
| walking nodes | 1,485,306 | 1,485,306 | 2,429,189 | 2,429,189 |
| where a trip end may join | 1,482,508 | 1,482,763 (**+255**) | 2,428,289 | 2,428,357 (**+68**) |
| met only by flagged walking links | 2,798 | 2,543 | 900 | 832 |
| a cleared link meets | 936 | 936 | 377 | 377 |
| a cleared link meets, and a trip end may join | 681 | 936 | 309 | 377 |

The gains, 255 and 68, are round 23's figures on matched links, unchanged. Every node a cleared link meets is now open to
a trip end.

### The counted sites' nearest links (`n24/cnt24.py`)

For each counted site I took the nearest link of its mode (walking or riding, crossings aside, within 40 m) without the
flag. M's `match` takes no flagged link. I compared that link in city10 and city11.

| | Sydney | Melbourne |
|---|---|---|
| counted sites | 322 | 537 |
| whose nearest link changes | **0** | **0** |
| within 15 m of a cleared link | 3 | 1 |

- Two of those sites are round 23's City of Sydney surveys, 29 (Argyle Street) and 38 (George Street). The Melbourne one
  is counter 66 (QV2 Apartments, 300 Swanston Street).
- The third in Sydney is TfNSW's bike shed at Edgecliff Station. The cleared link there is a covered walking path, 10.3 m
  away, that riders can't use (2_-2:442246450, 35.9 m). Round 23 counted only links of the site's own mode, so it did not
  list the shed. The shed's nearest riding link is unchanged.

### Where things are

- city11: `web/public/sydney/city11` and `web/public/melbourne/city11` in this worktree, beside city7 to city10. None of
  them is committed; `web/public` is not tracked.
- Scratch, in `/private/tmp/claude-501/s/061021500201/scratchpad/n24/`:
  - `bake11.sh` and its logs, `bake11-<city>.log`;
  - `run24.sh`, which runs the comparison: the files outside p (`files-<city>.txt`), `cmp24.py` (`cmp-<city>.txt` and
    `cmp-<city>.pkl`) and `cnt24.py` (`cnt-<city>.txt`).
- `cmp24.py` was first run on city9 against city10 as a check. Every id matched there, and only the flag moved.

## 11 December 2026, round 25: the paid sides' mark proposed (byte 2's bit 7) and measured on city11's state, not baked; Flinders Street's doors

Asked (plan ba03a11): propose how the tile marks a paid side's links, for stations the map's gates close and for those
it leaves open, and measure it on city11's state, station by station; say how the paid side is found where the gates do
not close it; bake nothing. And list Flinders Street's 11 doors in stations.json with the entrances and map nodes
they come from.

Nothing was baked, packed, pinned or pushed. Nothing was committed into `web/public`, and no code in `tools/bake` changed.
The measure ran on the state city11 was baked from (`n14/state2-<city>.pkl`) under 354e14c. Each station was built and
finished in a box of its platforms and 800 m about them. The scratch is in `/private/tmp/claude-501/s/061021500201/scratchpad/n24/`.

### In short

- **The proposal: byte 2's bit 7, "inside a station's fare gates".** Byte 7 stays 0 and spare. The rule is below.
- **The measure:**
  - **Sydney:** 132 stations (light rail left out), 2,228 links, 18.25 km. 33 are closed (1,310 links, 10.44 km). 94 are
    open and marked on the platform alone (918 links, 7.81 km). 5 have no baked way on a platform.
  - **Melbourne:** 63 stations, 708 links, 6.21 km. 5 are closed (372 links, 2.66 km). 51 are open, on the platform
    alone (336 links, 3.55 km). 7 have nothing to mark.
- **The reviewer's 19 Sydney stations open on the bake:**
  - 17 come out closed: 14 by their own gates, and Parramatta, Bondi Junction and Green Square by the map's gates beyond
    ways the bake lacks.
  - Denistone and Warrawee are open, marked on the platform alone. The map has no gate near either.
  - Flinders Street is closed by its gates: 92 links, 0.76 km, the Elizabeth Street Subway among them.
- **The bake has no `highway=corridor`.** It has no elevator or `highway=platform` way either: `osm_extract.ROAD` has no
  class for them. 508 corridors lie within 600 m of Sydney's walked platforms and 803 of Melbourne's, and the state
  holds none of them. At stations reached by corridors the platforms' ways stop short of the gates.
- **Every marked way of a closed station is one the map's own walk from that station's platforms reaches** (1,146 links
  in Sydney, 328 in Melbourne). So the mark never reaches past the map's paid side.
- **22 doors in stations.json lie inside the mark: 18 in Sydney, 4 in Melbourne.** Each has a node outside it 2 to 83 m
  away. Five belong to four bus and tram stops, placed on a station's paths below the street. 24 doors more lie in pieces the mark cuts
  off.
- **Flinders Street's doors:** 11 places, each listed twice. Each joins its own node, and none joins nothing.
  - **The main entrance (13293687371) is among the 11**, and so is its gate line (13316343402).
  - **So are the two Elizabeth Street doors.** M's old rule took the 12 nearest marked nodes, and those two ranked 14th
    and 15th, so it left them out.
### The proposal: byte 2's bit 7, "inside a station's fare gates"

**The mark.** Byte 2's bit 7 is set on every link of a train station's paid side. A routed walk crosses no link that has
it. A reader that ignores the bit sees the link as before: the page draws it as before. Byte 1 is unchanged, so walking
stays allowed, and riders walk from the train to the gates there. One bit is enough for the decision: no routed walk crosses a
paid side, whoever's riders it carries. **Byte 7 stays 0 and spare.** It could hold a station's index if the model ever
lets a station's own riders cross its paid side, but nothing asks for that now.

**What the bake marks (`paths.paid_mark`, run on the finished network before `push_gaps`):**

1. **Gate links.** A walking link is a gate link when its line passes within 0.3 m of a gate node, whatever the node's
   level, or crosses a gate line (a barrier way carrying turnstiles or gates) in plan at a level both may share. Gate links
   are the paid side's edge and are never marked: a walk may reach the gate, and goes no further.
2. **Seeds.** The links of the map's own walked ways (`PAID_WALK`, not at the street, not `access=no` or `private`) that lie
   on a platform. A seed link has an end 2 m or more inside the platform's outline, at the platform's level, as `paid_walk`'s
   seeds are. On a platform with no level tag, a seed has no level tag or one that includes 0, and no tunnel tag;
   `paid_walk` takes any level there. Without this, Huntingdale's public underpass, at level −1 under an untagged
   platform, was marked, and the mark cut 35.4 km of streets in its box from the rest. Light rail's platforms are left out (`light_rail=yes`, or a network named Light Rail). Sydney's light rail has
   no paid side.
3. **The flood.** From the seeds' ends, along the map's own walked ways, never along a link the bake laid and never through a
   gate link. It gets out at a node where a link at the street meets it (a street's line, a footpath the bake drew beside a
   street, a crossing or corner, a mapped sidewalk or crossing, a named pedestrian or living street, any public way that is
   not walked) or at a node PAID_OUT (400 m) from the platform.
4. **Closed.** The flood does not get out and meets a gate, or it runs out of ways without meeting one where the map's own
   walk from that platform closes it properly. Properly means three things: `paid_walk` finds it closed, its walk stops at a
   gate, and none of the ways it reaches meets a road, track or service way. The second case is for stations whose ways
   from the platform to the gates are corridors: **the bake has no `highway=corridor`**. `osm_extract.ROAD` has no corridor,
   elevator or platform class: 508 corridors lie within 600 m of Sydney's walked platforms and 803 of Melbourne's, and the
   state holds none. At Parramatta the platforms' ways stop where the corridors to the concourse and its gates begin. A
   closed station's paid side is every link the flood passed, and every link the bake laid between two of its nodes.
5. **Open.** Where the flood gets out, the gates on the map do not close the platform, or there are none. The paid side is
   the seeds alone: **the platform's own walked ways**. That is the least the paid side can be. It keeps every through route
   the map gives, and it takes the platform out of walks that are not riders'.

**Never a riding link.** A link that allows riding is not marked: a riding path through a station is public. On city11's
state this leaves out 5 links, 19 m: footways tagged `bicycle=yes` crossing the platforms at Panania and Padstow.

The bake's own links that join a marked piece to the street (BURIED_UP's joins, a stop's connector, a loose join) are not
marked. They become dead ends: a walk may reach the gate side of the station and turn back.

**For stations.json**, a change of content, not of form. Every door a station lists must stand outside its paid side, or
M's walking graph leaves it with no link:
- **A station's door that only marked links meet moves to the nearest node outside the mark**, walking through it.
- **A stop's or a wharf's door never takes such a node.** `place_stations` gives some bus stops a node on a station's
  paths below the street: Wynyard's `bus:2000142` (two nodes on level −2 paths behind its gates) and Redfern's
  `bus:201622` (level −3). A bus stop's door belongs at the street, so it takes the nearest node that is not marked.

**For the model**, beside leaving the marked links out: `push_gaps` (the bake's and `assign.push_gaps`, the model's) opens
no marked link to riding. A trip end should not join a node that only marked links meet, nor a node in a piece the mark
cuts off from the rest.

### How the paid side is found where the gates don't close it

The flood starts from a platform's own walked ways and goes along the map's walked ways (never a link the bake laid,
never through a gate link). One of three things happens:

| what the flood does | Sydney platforms | Melbourne platforms | the paid side |
|---|---:|---:|---|
| gets out at a node at the street | 120 | 57 | the platform alone |
| runs out of ways, meeting no gate, where the map's own walk does not close it | 12 | 8 | the platform alone |
| gets out 400 m from the platform | 2 | 0 | the platform alone |
| meets a gate and gets out nowhere | 57 | 12 | closed by its gates |
| runs out of ways, meeting no gate, where the map's own walk closes it | 6 | 1 | closed, by the map's gates |
| (no walked way of the bake's on the platform: no seed) | 82 | 85 | nothing from this platform |

- **Where the flood gets out, the map's gates leave the platform open.** Either the map has no gates there, or a mapped
  way passes them. Most of the open stations have no gate mapped near them; I didn't check which really have gates.
  - Four of the Metro Tunnel's five are open: Town Hall and Anzac get out, and State Library and Arden run out of ways
    with no gate met. Parkville is closed by the map's gates. Parliament, in the City Loop, has nothing to mark.
  - Town Hall's platform ways reach a mapped sidewalk, way 655532095, without passing a gate. The round-20 comment on
    BURIED_PAID in `paths.py` already names Town Hall as a station where no gate is mapped.
  - Clayton and Noble Park get out by a footpath the bake drew beside a street. Watsonia gets out by a crossing the bake
    laid at a junction.
- **Where the gates don't close it, the paid side is the platform alone.** That is the least the paid side can be: a
  walk is never routed along a platform. Riders still reach it by the doors, and the bake's ways up to it stay.
- **"The map's own walk closes it" is judged strictly** (`mapclosed24.py`). `paid_walk` must find the platform closed, its
  walk must stop at a gate, and none of the ways it reaches may meet a road, track or service way. Of `paid_walk`'s 66
  closed platforms in Sydney, 57 pass. Denistone and Warrawee meet no gate: `paid_walk` called them closed only because it
  doesn't count reaching a road as getting out. Hurstville's walk meets a service way and Wynyard's a tertiary road, each by a
  footway that shares their node. An unnamed platform meets no gate. In Melbourne 13 of 14 pass; the one that fails
  is an unnamed platform with no gate. Wynyard and Hurstville are judged by their floods all the same: Wynyard's meets
  its gates, and Hurstville's runs out with none and is marked on the platform alone.
- **Why the map's word is needed: the bake has no corridors.** Parramatta's three platforms flood 52 links and run out
  where the corridors to the concourse begin. The gated footways 996212716 and 996212717 are in the state, but the
  corridors to them (996212695, 603264419, 996164532, 995481655) are not. Bondi Junction, Green Square and Parkville are
  the same. In round 17 the reviewer found Parramatta "open on the bake", with 27 gateless doors. Those doors were the
  bake's own joins (loose joins, a path of 2.2 m) from these pieces to the street. The mark leaves such joins unmarked,
  and they end at the marked piece.

**Why round 17's figures were larger.** The reviewer laid the map's own walk on the bake: Parramatta 261 links (3.4 km),
Kellyville 4.4 km, St James 5.5 km, the Domestic Airport 4.7 km. That walk gets out only by a mapped sidewalk or
crossing or a named pedestrian street, so it goes on through public concourses and malls that meet a street the bake
draws. Parramatta's walk reaches a mall 200 m north of the platforms. The mark stops at any link at the street:
Parramatta 61 links (0.50 km), Kellyville 0.26 km, St James 0.17 km, the Domestic Airport 0.20 km.

### What the mark does to the network (each station's box)

- **Doors that only marked links meet: 18 in Sydney, 4 in Melbourne.** Every one has a node outside the mark to move to,
  2.0 to 82.8 m away walking through it (Victoria Cross's 206044, from level −3, is the longest).
  - Four of these nodes are off their box's largest piece: Medlow Bath, Eastwood, Beverly Hills and State Library's tram
    stop.
  - Five belong to bus and tram stops that `place_stations` put on a station's paths below the street: Wynyard's
    `bus:2000142` (two nodes, level −2), Redfern's `bus:201622` (level −3), State Library's `tram:19494` and Flagstaff's
    `tram:18033` (on the stations' steps).
  - The others are stations' own doors at the head of a platform's steps or ramps: Parramatta's 215020 (node 214149104)
    and Sydenham's 204420 (two nodes) among them.
  - The lists are below.
- **Doors in pieces the mark cuts off: 22 in Sydney, 2 in Melbourne.** These are nodes that, with the marked links left
  out, no longer join the box's largest piece. Olympic Park has 7 of them: in the bake its level −1 paths join the rest
  only through the platforms' ways.
- **Pieces cut off:**
  - Sydney: 425 nodes, 2.19 km; open stations 2.04 km of it.
  - Melbourne: 102 nodes, 0.37 km.
  - Largest: Olympic Park 0.37 km, Central 0.16 km, Redfern 0.14 km.
  - Most are steps and paths below or beside the platforms that join the rest only through them.
  - They become islands, and a trip end should not join one.
- **Walks that need the paid side:**
  - Pairs: doors on the mark's edge (free nodes of a marked or gate link), grouped within 15 m, at most 40 a station;
    shortest walks within 3 km in the box, with the mark and without it.
  - Sydney has 491 pairs whose walk gets longer: 138 have a way round, 351 have one door in a piece the mark cuts off,
    and 2 have none and neither door cut off.
  - Melbourne has 147: 62 with a way round, 85 to a door cut off.
  - The two with no way round are at a pair of unnamed platforms at -33.8391, 150.7405, open, platform alone, 20 m apart.
- **Where a way round adds more than 100 m:**
  - Closed: Sydenham (+278 m), Parramatta (+264 m), Crows Nest (+205 m), Tallawong (+186 m). This is the decision
    working: these are walks between two gates through the paid side.
  - Open, where a platform's way is the short way between two doors outside it:
    - Sydney: Eastwood (+321 m), Redfern (+229 m), Olympic Park (+269 m).
    - Melbourne: Watsonia (+417 m), Ringwood East (+282 m), Town Hall (+275 m), Oakleigh (+137 m), South Yarra (+125 m).
  - Whether those platforms carry a public way across the line is not checked. If one does, the map's platform outline
    takes in a public path.
- **Riding:** 5 marked links in Sydney allow it: footways tagged `bicycle=yes` on Panania's and Padstow's platforms, 19 m.
  The proposal leaves riding links unmarked.
- **Light rail:** Sydney's extract has 85 light rail platforms, and they are left out. Melbourne's has none that
  `paid_walk` walks.
- **Nothing to mark:** Sydney 5 (Cronulla, Asquith, Caringbah, Mount Victoria, Wiley Park); Melbourne 7 (Hawksburn,
  Kooyong, Rockbank, Yarraville, Newmarket, Parliament, Toorak).
  - On these the bake has no walked way on a platform at its level. At Parliament the platforms' ways are corridors.
    The footways over them in plan have no level tag, so they count as at the street.

### The measure, station by station (city11's state)

Columns: the platforms walked (a platform with a walked way of the bake's on it) and how many are closed; how the paid
side was found; the marked links and km; the gate links within 300 m; stations.json doors that only marked links meet,
and doors in pieces the mark cuts off; the km cut off; the pairs of doors whose walk needs the paid side.

| city | how | stations | links | km |
|---|---|---:|---:|---:|
| Sydney | closed by its gates | 30 | 1209 | 9.62 |
| Sydney | closed by the map's gates (beyond ways the bake lacks) | 3 | 101 | 0.82 |
| Sydney | the platform alone | 94 | 918 | 7.81 |
| Sydney | nothing (no walked way on a platform) | 5 | 0 | 0.00 |
| Melbourne | closed by its gates | 4 | 346 | 2.46 |
| Melbourne | closed by the map's gates (beyond ways the bake lacks) | 1 | 26 | 0.20 |
| Melbourne | the platform alone | 51 | 336 | 3.55 |
| Melbourne | nothing (no walked way on a platform) | 7 | 0 | 0.00 |

#### Sydney

| station | platforms walked, closed | how | links, km | gate links near | doors only marked; cut off | cut off, km | pairs of doors whose walk needs it: with a way round, the most it adds; pairs with a door cut off |
|---|---|---|---|---:|---|---|---|
| Strathfield | 4, 0 | the platform alone | 69, 1.262 | 0 | 0; 0 | 0.083 | 4, +21 m; 26 to a door cut off |
| Sydenham | 4, 4 | closed by its gates | 81, 1.069 | 3 | 2; 0 | 0.000 | 7, +278 m |
| Gadigal | 2, 2 | closed by its gates | 84, 0.999 | 16 | 0; 0 | 0.000 | 0 |
| Victoria Cross | 1, 1 | closed by its gates | 105, 0.814 | 2 | 1; 0 | 0.000 | 0 |
| Hornsby | 3, 3 | closed by its gates | 48, 0.757 | 1 | 0; 0 | 0.000 | 0 |
| Central | 3, 0 | the platform alone | 48, 0.751 | 0 | 0; 0 | 0.161 | 1, +2 m; 38 to a door cut off |
| Lidcombe | 3, 3 | closed by its gates | 52, 0.514 | 1 | 1; 0 | 0.000 | 9, +16 m |
| Parramatta | 3, 3 | closed by the map's gates | 61, 0.495 | 12 | 1; 0 | 0.024 | 14, +264 m |
| Blacktown | 3, 3 | closed by its gates | 70, 0.422 | 2 | 0; 0 | 0.000 | 2, +43 m |
| Medlow Bath | 1, 0 | the platform alone | 14, 0.394 | 0 | 1; 0 | 0.017 | 0; 3 to a door cut off |
| Wynyard | 2, 2 | closed by its gates | 70, 0.374 | 4 | 2; 0 | 0.000 | 8, +95 m |
| Rouse Hill | 2, 2 | closed by its gates | 55, 0.361 | 1 | 2; 0 | 0.000 | 0 |
| Redfern | 6, 0 | the platform alone | 45, 0.360 | 7 | 1; 0 | 0.140 | 29, +229 m; 81 to a door cut off |
| Liverpool | 3, 3 | closed by its gates | 40, 0.357 | 1 | 0; 0 | 0.009 | 0; 1 to a door cut off |
| Crows Nest | 1, 1 | closed by its gates | 46, 0.324 | 3 | 0; 0 | 0.000 | 2, +205 m |
| Waterloo | 1, 1 | closed by its gates | 45, 0.284 | 2 | 0; 0 | 0.000 | 0 |
| Mount Druitt | 2, 2 | closed by its gates | 33, 0.259 | 2 | 0; 0 | 0.000 | 0 |
| Burwood | 3, 3 | closed by its gates | 36, 0.257 | 2 | 0; 1 | 0.010 | 0; 1 to a door cut off |
| Kellyville | 2, 2 | closed by its gates | 39, 0.255 | 1 | 0; 0 | 0.000 | 3, +48 m |
| Leppington | 2, 2 | closed by its gates | 32, 0.254 | 1 | 1; 0 | 0.000 | 0 |
| Granville | 2, 2 | closed by its gates | 29, 0.233 | 1 | 0; 0 | 0.000 | 0 |
| Olympic Park | 2, 0 | the platform alone | 33, 0.228 | 1 | 0; 7 | 0.369 | 11, +269 m; 76 to a door cut off |
| Epping | 2, 0 | the platform alone | 38, 0.225 | 0 | 0; 1 | 0.047 | 8, +71 m; 18 to a door cut off |
| Martin Place | 2, 0 | the platform alone | 20, 0.223 | 3 | 0; 0 | 0.055 | 0; 9 to a door cut off |
| Bondi Junction | 1, 1 | closed by the map's gates | 27, 0.220 | 0 | 0; 0 | 0.000 | 0 |
| Penrith | 2, 2 | closed by its gates | 36, 0.211 | 1 | 1; 0 | 0.000 | 0 |
| Kings Cross | 1, 1 | closed by its gates | 30, 0.205 | 1 | 0; 0 | 0.000 | 0 |
| Tallawong | 1, 1 | closed by its gates | 28, 0.201 | 4 | 0; 0 | 0.000 | 1, +186 m |
| Domestic Airport | 2, 2 | closed by its gates | 40, 0.201 | 3 | 0; 0 | 0.000 | 0 |
| Rockdale | 2, 2 | closed by its gates | 25, 0.174 | 4 | 0; 0 | 0.030 | 0; 1 to a door cut off |
| Ashfield | 2, 2 | closed by its gates | 33, 0.169 | 1 | 0; 0 | 0.000 | 0 |
| St James | 1, 1 | closed by its gates | 21, 0.166 | 5 | 0; 0 | 0.000 | 8, +73 m |
| St Marys | 2, 2 | closed by its gates | 28, 0.157 | 1 | 0; 1 | 0.016 | 0 |
| Macarthur | 2, 0 | the platform alone | 6, 0.139 | 0 | 0; 0 | 0.013 | 0 |
| Concord West | 2, 0 | the platform alone | 20, 0.133 | 0 | 0; 0 | 0.017 | 0; 2 to a door cut off |
| St Leonards | 2, 0 | the platform alone | 16, 0.130 | 0 | 0; 0 | 0.012 | 1, +2 m; 3 to a door cut off |
| Westmead | 2, 2 | closed by its gates | 21, 0.122 | 1 | 0; 0 | 0.000 | 0 |
| Edgecliff | 1, 1 | closed by its gates | 25, 0.118 | 1 | 0; 0 | 0.000 | 1, +48 m |
| Eastwood | 2, 0 | the platform alone | 16, 0.117 | 0 | 1; 0 | 0.037 | 1, +321 m; 5 to a door cut off |
| West Ryde | 2, 2 | closed by its gates | 19, 0.114 | 3 | 0; 1 | 0.009 | 0; 1 to a door cut off |
| East Hills | 1, 0 | the platform alone | 12, 0.111 | 0 | 0; 0 | 0.013 | 1, +44 m; 2 to a door cut off |
| Campsie | 1, 1 | closed by its gates | 14, 0.109 | 1 | 0; 0 | 0.000 | 1, +12 m |
| Holsworthy | 1, 0 | the platform alone | 8, 0.107 | 0 | 0; 0 | 0.011 | 0; 1 to a door cut off |
| Green Square | 2, 2 | closed by the map's gates | 13, 0.102 | 0 | 0; 0 | 0.046 | 0; 2 to a door cut off |
| Rooty Hill | 2, 0 | the platform alone | 14, 0.097 | 0 | 0; 0 | 0.026 | 0; 5 to a door cut off |
| Pendle Hill | 2, 0 | the platform alone | 14, 0.094 | 0 | 0; 0 | 0.020 | 1, +8 m; 5 to a door cut off |
| Clyde | 3, 0 | the platform alone | 12, 0.094 | 0 | 0; 0 | 0.022 | 0; 12 to a door cut off |
| Arncliffe | 2, 0 | the platform alone | 12, 0.092 | 0 | 0; 0 | 0.023 | 0; 4 to a door cut off |
| Edmondson Park | 1, 1 | closed by its gates | 16, 0.090 | 3 | 1; 0 | 0.000 | 0 |
| Flemington | 2, 0 | the platform alone | 12, 0.080 | 0 | 0; 0 | 0.000 | 0 |
| Schofields | 1, 0 | the platform alone | 12, 0.078 | 0 | 1; 0 | 0.025 | 0; 3 to a door cut off |
| Revesby | 2, 0 | the platform alone | 14, 0.072 | 0 | 0; 0 | 0.017 | 0; 2 to a door cut off |
| Merrylands | 2, 0 | the platform alone | 8, 0.072 | 0 | 0; 0 | 0.000 | 6, +27 m |
| Seven Hills | 2, 0 | the platform alone | 11, 0.069 | 0 | 0; 1 | 0.028 | 0; 5 to a door cut off |
| Wentworthville | 2, 0 | the platform alone | 10, 0.069 | 0 | 0; 0 | 0.043 | 0; 5 to a door cut off |
| Wahroonga | 1, 0 | the platform alone | 6, 0.067 | 0 | 0; 0 | 0.003 | 0; 1 to a door cut off |
| Kirrawee | 1, 0 | the platform alone | 12, 0.065 | 0 | 0; 0 | 0.098 | 0; 1 to a door cut off |
| Lindfield | 2, 0 | the platform alone | 10, 0.064 | 0 | 0; 0 | 0.007 | 0; 2 to a door cut off |
| Kingsgrove | 1, 0 | the platform alone | 12, 0.064 | 0 | 0; 1 | 0.009 | 0 |
| Dulwich Hill | 1, 0 | the platform alone | 11, 0.063 | 0 | 0; 1 | 0.010 | 1, +14 m; 2 to a door cut off |
| Doonside | 2, 0 | the platform alone | 9, 0.063 | 0 | 0; 0 | 0.011 | 3, +22 m; 3 to a door cut off |
| Macquarie Fields | 1, 0 | the platform alone | 9, 0.061 | 0 | 0; 0 | 0.000 | 1, +6 m |
| Denistone | 2, 0 | the platform alone | 6, 0.061 | 0 | 0; 0 | 0.062 | 0; 4 to a door cut off |
| Wolli Creek | 1, 0 | the platform alone | 9, 0.060 | 0 | 0; 0 | 0.000 | 0 |
| a platform at (-33.839086, 150.740509) | 1, 0 | the platform alone | 6, 0.058 | 0 | 0; 0 | 0.000 | 0; 1 NONE ROUND |
| Toongabbie | 2, 0 | the platform alone | 12, 0.058 | 0 | 0; 0 | 0.006 | 5, +12 m |
| Beverly Hills | 1, 0 | the platform alone | 9, 0.056 | 0 | 1; 0 | 0.066 | 0; 2 to a door cut off |
| North Strathfield | 1, 0 | the platform alone | 10, 0.056 | 0 | 0; 0 | 0.012 | 0; 1 to a door cut off |
| a platform at (-33.839118, 150.74074) | 1, 0 | the platform alone | 4, 0.056 | 0 | 0; 0 | 0.000 | 0; 1 NONE ROUND |
| St Peters | 2, 0 | the platform alone | 7, 0.054 | 0 | 0; 0 | 0.016 | 0; 1 to a door cut off |
| Marrickville | 2, 0 | the platform alone | 9, 0.053 | 0 | 0; 3 | 0.087 | 0; 2 to a door cut off |
| Chester Hill | 1, 0 | the platform alone | 6, 0.053 | 0 | 0; 0 | 0.000 | 0 |
| Homebush | 2, 0 | the platform alone | 8, 0.051 | 0 | 0; 0 | 0.019 | 0; 1 to a door cut off |
| Mount Colah | 1, 0 | the platform alone | 6, 0.050 | 0 | 0; 0 | 0.000 | 0 |
| Miranda | 1, 0 | the platform alone | 5, 0.048 | 0 | 0; 0 | 0.000 | 0 |
| Campbelltown | 1, 1 | closed by its gates | 8, 0.048 | 5 | 0; 0 | 0.000 | 2, +13 m |
| Stanmore | 1, 0 | the platform alone | 8, 0.046 | 0 | 0; 0 | 0.022 | 0; 1 to a door cut off |
| Pymble | 1, 0 | the platform alone | 7, 0.044 | 0 | 0; 0 | 0.014 | 0; 1 to a door cut off |
| Waitara | 1, 0 | the platform alone | 9, 0.043 | 0 | 0; 0 | 0.000 | 0 |
| Warrawee | 1, 0 | the platform alone | 8, 0.043 | 0 | 0; 0 | 0.014 | 0; 1 to a door cut off |
| Gordon | 1, 0 | the platform alone | 6, 0.042 | 0 | 0; 0 | 0.013 | 0; 1 to a door cut off |
| Killara | 1, 0 | the platform alone | 8, 0.042 | 0 | 0; 0 | 0.031 | 0; 1 to a door cut off |
| Lewisham | 2, 0 | the platform alone | 6, 0.042 | 0 | 0; 0 | 0.000 | 1, +55 m |
| Banksia | 1, 0 | the platform alone | 7, 0.041 | 0 | 0; 0 | 0.000 | 1, +36 m |
| Thornleigh | 1, 0 | the platform alone | 7, 0.041 | 0 | 0; 1 | 0.013 | 0; 1 to a door cut off |
| Berala | 1, 0 | the platform alone | 7, 0.040 | 0 | 0; 0 | 0.022 | 0; 1 to a door cut off |
| Lakemba | 1, 0 | the platform alone | 7, 0.040 | 0 | 0; 0 | 0.015 | 0; 1 to a door cut off |
| Quakers Hill | 1, 0 | the platform alone | 7, 0.040 | 0 | 0; 0 | 0.011 | 0; 1 to a door cut off |
| Woolooware | 1, 0 | the platform alone | 6, 0.040 | 0 | 0; 0 | 0.000 | 0 |
| Cheltenham | 1, 0 | the platform alone | 4, 0.040 | 0 | 0; 0 | 0.000 | 1, +27 m |
| Sefton | 1, 0 | the platform alone | 7, 0.039 | 0 | 0; 1 | 0.018 | 0; 1 to a door cut off |
| Artarmon | 1, 0 | the platform alone | 7, 0.039 | 0 | 0; 0 | 0.017 | 1, +8 m; 2 to a door cut off |
| Roseville | 1, 0 | the platform alone | 7, 0.039 | 0 | 0; 0 | 0.018 | 1, +7 m |
| Hurstville | 2, 0 | the platform alone | 4, 0.038 | 0 | 0; 0 | 0.000 | 0 |
| Bardwell Park | 1, 0 | the platform alone | 6, 0.038 | 0 | 0; 0 | 0.000 | 0 |
| Padstow | 1, 0 | the platform alone | 8, 0.038 | 0 | 0; 1 | 0.014 | 0; 1 to a door cut off |
| Erskineville | 2, 0 | the platform alone | 6, 0.037 | 0 | 0; 0 | 0.007 | 0; 1 to a door cut off |
| Minto | 1, 0 | the platform alone | 9, 0.037 | 0 | 0; 0 | 0.009 | 0 |
| Pennant Hills | 1, 0 | the platform alone | 6, 0.037 | 0 | 0; 0 | 0.000 | 1, +28 m |
| Turramurra | 1, 0 | the platform alone | 6, 0.036 | 0 | 0; 0 | 0.000 | 0 |
| Bexley North | 1, 0 | the platform alone | 8, 0.036 | 0 | 0; 0 | 0.017 | 0; 1 to a door cut off |
| Oatley | 1, 0 | the platform alone | 5, 0.036 | 0 | 0; 0 | 0.000 | 0 |
| Punchbowl | 1, 0 | the platform alone | 4, 0.035 | 0 | 0; 0 | 0.000 | 1, +9 m |
| Hurlstone Park | 2, 0 | the platform alone | 4, 0.034 | 0 | 0; 0 | 0.007 | 0 |
| Belmore | 1, 0 | the platform alone | 6, 0.033 | 0 | 0; 0 | 0.020 | 0 |
| Croydon | 2, 0 | the platform alone | 6, 0.033 | 0 | 0; 0 | 0.000 | 0 |
| Rhodes | 1, 0 | the platform alone | 5, 0.033 | 1 | 0; 0 | 0.000 | 0 |
| Wentworth Falls | 1, 0 | the platform alone | 7, 0.032 | 0 | 0; 0 | 0.011 | 0; 1 to a door cut off |
| Yagoona | 1, 0 | the platform alone | 6, 0.030 | 0 | 0; 0 | 0.000 | 0 |
| Scenic Railway Valley Station | 2, 0 | the platform alone | 4, 0.030 | 0 | 0; 0 | 0.000 | 0 |
| Mulgrave | 1, 0 | the platform alone | 4, 0.029 | 0 | 0; 0 | 0.011 | 0; 1 to a door cut off |
| Mount Kuring-gai | 1, 0 | the platform alone | 4, 0.029 | 0 | 0; 0 | 0.000 | 0 |
| Gymea | 1, 0 | the platform alone | 5, 0.028 | 0 | 1; 1 | 0.040 | 0 |
| Leumeah | 1, 0 | the platform alone | 7, 0.028 | 0 | 0; 0 | 0.008 | 0; 1 to a door cut off |
| Carlton | 1, 0 | the platform alone | 7, 0.026 | 0 | 0; 0 | 0.017 | 0; 1 to a door cut off |
| Lawson | 1, 0 | the platform alone | 5, 0.025 | 0 | 0; 1 | 0.029 | 0 |
| Turrella | 1, 0 | the platform alone | 3, 0.024 | 0 | 0; 0 | 0.000 | 0 |
| Panania | 1, 0 | the platform alone | 4, 0.022 | 0 | 0; 0 | 0.024 | 0 |
| Katoomba | 1, 0 | the platform alone | 3, 0.022 | 0 | 0; 0 | 0.000 | 0 |
| Linden | 1, 0 | the platform alone | 4, 0.022 | 0 | 0; 0 | 0.000 | 0 |
| Narwee | 1, 0 | the platform alone | 3, 0.021 | 0 | 0; 0 | 0.021 | 0 |
| Riverwood | 1, 0 | the platform alone | 6, 0.020 | 0 | 0; 0 | 0.013 | 0; 1 to a door cut off |
| Macdonaldtown | 1, 0 | the platform alone | 3, 0.014 | 0 | 0; 0 | 0.000 | 0 |
| Cabramatta | 1, 0 | the platform alone | 3, 0.013 | 0 | 0; 0 | 0.000 | 0 |
| Harris Park | 1, 0 | the platform alone | 3, 0.013 | 0 | 0; 0 | 0.000 | 0 |
| Carramar | 1, 0 | the platform alone | 3, 0.012 | 0 | 0; 0 | 0.000 | 0 |
| Marayong | 1, 0 | the platform alone | 3, 0.011 | 0 | 0; 0 | 0.000 | 0 |
| Cronulla | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Asquith | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Caringbah | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Mount Victoria | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Wiley Park | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |

Sydney's doors only marked links meet:

- Sydenham: node 985722017 (204420) at (-33.914828, 151.166049), on [('path', (-64030, -81686), None), ('path', 1154650600, '0')]; moves to node 1311958743 at (-33.914785, 151.166051), 6.7 m through the mark
- Sydenham: node 950136390 (204420) at (-33.914893, 151.166085), on [('path', 1154650600, '0'), ('path', 1154650601, '1')]; moves to node 1311958743 at (-33.914785, 151.166051), 15.7 m through the mark
- Victoria Cross: node 1517194373 (206044) at (-33.836475, 151.207376), on [('path', 1246195326, '-3'), ('steps', 1246195352, '-3;-5')]; moves to node 962620893 at (-33.83713, 151.207597), 82.8 m through the mark
- Lidcombe: node 385675816 (214110) at (-33.863834, 151.0447), on [('path', (-243678, 8814), None), ('path', 1061949926, '0')]; moves to node 1090477495 at (-33.86373, 151.044766), 13.0 m through the mark
- Parramatta: node 214149104 (215020) at (-33.81753, 151.005063), on [('path', 914294175, '0'), ('steps', 996212696, None), ('steps', 996212697, None), ('steps', 996212698, '-1;0')]; moves to node 1599572465 at (-33.817599, 151.005084), 11.4 m through the mark
- Medlow Bath: node 305385665 (278030) at (-33.674558, 150.281102), on [('path', 193413520, '0'), ('path', 483788852, '0')]; moves to node 180642835 at (-33.674394, 150.281049), 20.3 m through the mark, off the box's largest piece
- Wynyard: node 1209747742 (bus:2000142) at (-33.866089, 151.205817), on [('path', 824099166, '-2')]; moves to node 1710105361 at (-33.866102, 151.205671), 14.0 m through the mark
- Wynyard: node 1472746598 (bus:2000142) at (-33.865861, 151.205784), on [('path', 1268886364, '-2')]; moves to node 1453571765 at (-33.865811, 151.205685), 14.7 m through the mark
- Rouse Hill: node 51416804 (2155383) at (-33.691639, 150.924077), on [('path', (-422258, 314422), None), ('path', 676944098, '0')]; moves to node 440343938 at (-33.69166, 150.924041), 4.1 m through the mark
- Rouse Hill: node 1094226995 (2155383) at (-33.691741, 150.923969), on [('path', 985663911, '0'), ('path', 985663934, '2')]; moves to node 440343938 at (-33.69166, 150.924041), 14.0 m through the mark
- Redfern: node 1346807703 (bus:201622) at (-33.89228, 151.199394), on [('path', 944470622, '-3')]; moves to node 407726502 at (-33.892038, 151.199454), 31.2 m through the mark
- Leppington: node 1981551340 (217933) at (-33.954329, 150.807892), on [('steps', 687470452, '0;-1')]; moves to node 945711278 at (-33.954446, 150.808077), 24.3 m through the mark
- Penrith: node 1481873349 (275010) at (-33.75025, 150.696445), on [('path', (-759243, 210393), None), ('path', 1009788363, '0')]; moves to node 687082107 at (-33.750161, 150.696613), 23.6 m through the mark
- Eastwood: node 486414952 (212210) at (-33.790139, 151.082255), on [('path', 217703882, '-1;0')]; moves to node 1981495756 at (-33.790144, 151.082357), 9.4 m through the mark, off the box's largest piece
- Edmondson Park: node 1205122008 (217426) at (-33.969267, 150.858609), on [('path', 983106471, '-1')]; moves to node 439794970 at (-33.969308, 150.858707), 12.2 m through the mark
- Schofields: node 2027653017 (276220) at (-33.704335, 150.873755), on [('steps', 477385137, '0;1')]; moves to node 1911841159 at (-33.704389, 150.873775), 6.3 m through the mark
- Beverly Hills: node 617427218 (220910) at (-33.949087, 151.081021), on [('path', 1038902258, '-1')]; moves to node 1496754691 at (-33.94909, 151.081002), 2.0 m through the mark, off the box's largest piece
- Gymea: node 1290839668 (222710) at (-34.034873, 151.085171), on [('path', 1065754348, '0'), ('path', 1065754349, '0')]; moves to node 1110735004 at (-34.034866, 151.085119), 4.8 m through the mark

Sydney's doors cut off:

- Burwood: (1442495843, '213410', (-33.877144, 151.104038))
- Olympic Park: (1638929261, '212710', (-33.846198, 151.069929))
- Olympic Park: (412629317, '212710', (-33.846674, 151.069662))
- Olympic Park: (1903764756, '212710', (-33.846515, 151.070097))
- Olympic Park: (1420578456, '212710', (-33.846506, 151.069095))
- Olympic Park: (1780899105, '212710', (-33.846617, 151.068793))
- Olympic Park: (1158366664, '212710', (-33.84693, 151.068965))
- Olympic Park: (1658067400, '212710', (-33.846818, 151.069269))
- Epping: (1805229299, '212110', (-33.772863, 151.08209))
- St Marys: (1504021115, '276010', (-33.762094, 150.775162))
- West Ryde: (1662999986, '211420', (-33.807038, 151.09029))
- Seven Hills: (745684921, '214710', (-33.774367, 150.936261))
- Kingsgrove: (591302555, '220810', (-33.940568, 151.100633))
- Dulwich Hill: (1917394191, '220310', (-33.911009, 151.140913))
- Marrickville: (980089545, '220410', (-33.913756, 151.153213))
- Marrickville: (2057373157, '220410', (-33.913816, 151.153174))
- Marrickville: (181212937, '220410', (-33.913858, 151.153148))
- Thornleigh: (196121493, '212010', (-33.731822, 151.078386))
- Sefton: (1268334033, '216210', (-33.885255, 151.011484))
- Padstow: (101373753, '221110', (-33.951903, 151.032331))
- Gymea: (177222770, '222710', (-34.034903, 151.085199))
- Lawson: (689712065, '278310', (-33.719021, 150.429967))

The reviewer's 19 Sydney stations open on the bake (round 17, item 2), on the mark:

| station | how | links, km | gate links near | doors only marked | cut off, km |
|---|---|---|---:|---:|---:|
| Blacktown | closed by its gates | 70, 0.422 | 2 | 0 | 0.0 |
| Bondi Junction | closed by the map's gates | 27, 0.22 | 0 | 0 | 0.0 |
| Campbelltown | closed by its gates | 8, 0.048 | 5 | 0 | 0.0 |
| Campsie | closed by its gates | 14, 0.109 | 1 | 0 | 0.0 |
| Crows Nest | closed by its gates | 46, 0.324 | 3 | 0 | 0.0 |
| Denistone | the platform alone | 6, 0.061 | 0 | 0 | 0.062 |
| Domestic Airport | closed by its gates | 40, 0.201 | 3 | 0 | 0.0 |
| Edgecliff | closed by its gates | 25, 0.118 | 1 | 0 | 0.0 |
| Green Square | closed by the map's gates | 13, 0.102 | 0 | 0 | 0.046 |
| Kellyville | closed by its gates | 39, 0.255 | 1 | 0 | 0.0 |
| Liverpool | closed by its gates | 40, 0.357 | 1 | 0 | 0.009 |
| Mount Druitt | closed by its gates | 33, 0.259 | 2 | 0 | 0.0 |
| Parramatta | closed by the map's gates | 61, 0.495 | 12 | 1 | 0.024 |
| St James | closed by its gates | 21, 0.166 | 5 | 0 | 0.0 |
| Sydenham | closed by its gates | 81, 1.069 | 3 | 2 | 0.0 |
| Victoria Cross | closed by its gates | 105, 0.814 | 2 | 1 | 0.0 |
| Warrawee | the platform alone | 8, 0.043 | 0 | 0 | 0.014 |
| Waterloo | closed by its gates | 45, 0.284 | 2 | 0 | 0.0 |
| Wynyard | closed by its gates | 70, 0.374 | 4 | 2 | 0.0 |

#### Melbourne

| station | platforms walked, closed | how | links, km | gate links near | doors only marked; cut off | cut off, km | pairs of doors whose walk needs it: with a way round, the most it adds; pairs with a door cut off |
|---|---|---|---|---:|---|---|---|
| Southern Cross | 7, 7 | closed by its gates | 169, 1.060 | 12 | 0; 0 | 0.012 | 7, +6 m |
| Flinders Street | 2, 2 | closed by its gates | 92, 0.757 | 9 | 0; 0 | 0.000 | 8, +6 m |
| North Melbourne | 2, 2 | closed by its gates | 51, 0.385 | 3 | 0; 0 | 0.000 | 0 |
| Mitcham | 2, 0 | the platform alone | 4, 0.310 | 0 | 0; 0 | 0.000 | 0 |
| Town Hall | 1, 0 | the platform alone | 41, 0.308 | 9 | 0; 0 | 0.053 | 4, +275 m; 34 to a door cut off |
| Hughesdale | 1, 1 | closed by its gates | 34, 0.259 | 2 | 0; 0 | 0.009 | 0; 1 to a door cut off |
| State Library | 1, 0 | the platform alone | 22, 0.219 | 0 | 1; 0 | 0.037 | 0; 20 to a door cut off |
| Parkville | 1, 1 | closed by the map's gates | 26, 0.203 | 0 | 0; 0 | 0.000 | 0 |
| Anzac | 1, 0 | the platform alone | 30, 0.197 | 0 | 0; 0 | 0.024 | 1, +27 m; 12 to a door cut off |
| Preston | 2, 0 | the platform alone | 8, 0.163 | 0 | 0; 0 | 0.000 | 12, +76 m |
| Clayton | 1, 0 | the platform alone | 14, 0.154 | 0 | 0; 0 | 0.000 | 0 |
| Noble Park | 1, 0 | the platform alone | 14, 0.146 | 0 | 0; 0 | 0.000 | 0 |
| Oakleigh | 1, 0 | the platform alone | 15, 0.132 | 0 | 0; 0 | 0.000 | 3, +137 m |
| Murrumbeena | 1, 0 | the platform alone | 19, 0.125 | 0 | 0; 0 | 0.000 | 0 |
| Footscray | 1, 0 | the platform alone | 10, 0.120 | 1 | 0; 0 | 0.014 | 0; 5 to a door cut off |
| Carnegie | 1, 0 | the platform alone | 12, 0.116 | 0 | 0; 0 | 0.000 | 0 |
| Sunshine | 1, 0 | the platform alone | 3, 0.111 | 0 | 0; 0 | 0.018 | 0 |
| Watsonia | 2, 0 | the platform alone | 6, 0.105 | 0 | 0; 0 | 0.015 | 1, +417 m; 2 to a door cut off |
| Flagstaff | 2, 0 | the platform alone | 4, 0.092 | 0 | 1; 0 | 0.000 | 0 |
| South Yarra | 2, 0 | the platform alone | 6, 0.089 | 0 | 0; 0 | 0.000 | 5, +125 m |
| Arden | 1, 0 | the platform alone | 9, 0.085 | 0 | 0; 0 | 0.032 | 0; 6 to a door cut off |
| Cheltenham | 2, 0 | the platform alone | 9, 0.072 | 0 | 0; 0 | 0.039 | 0; 2 to a door cut off |
| Wyndham Vale | 2, 0 | the platform alone | 8, 0.064 | 0 | 0; 0 | 0.000 | 2, +34 m |
| Kananook | 1, 0 | the platform alone | 3, 0.055 | 0 | 0; 1 | 0.010 | 0; 1 to a door cut off |
| Ginifer | 2, 0 | the platform alone | 6, 0.052 | 0 | 0; 1 | 0.015 | 0; 1 to a door cut off |
| Glen Iris | 1, 0 | the platform alone | 3, 0.050 | 0 | 0; 0 | 0.000 | 0 |
| Jordanville | 1, 0 | the platform alone | 3, 0.049 | 0 | 0; 0 | 0.000 | 0 |
| Tarneit | 2, 0 | the platform alone | 4, 0.048 | 0 | 0; 0 | 0.000 | 0 |
| Werribee | 1, 0 | the platform alone | 2, 0.046 | 0 | 1; 0 | 0.000 | 0 |
| Mernda | 1, 0 | the platform alone | 5, 0.046 | 0 | 0; 0 | 0.000 | 0 |
| Hawkstowe | 1, 0 | the platform alone | 6, 0.043 | 0 | 1; 0 | 0.000 | 1, +79 m |
| a platform at (-37.733498, 145.142034) | 1, 0 | the platform alone | 1, 0.043 | 0 | 0; 0 | 0.000 | 1, +89 m |
| Lilydale | 1, 0 | the platform alone | 9, 0.042 | 0 | 0; 0 | 0.000 | 5, +26 m |
| St Albans | 2, 0 | the platform alone | 4, 0.040 | 0 | 0; 0 | 0.008 | 1, +72 m |
| Greensborough | 1, 0 | the platform alone | 5, 0.038 | 0 | 0; 0 | 0.000 | 0 |
| Hawthorn | 1, 0 | the platform alone | 3, 0.036 | 0 | 0; 0 | 0.000 | 1, +49 m |
| Glenferrie | 1, 0 | the platform alone | 3, 0.035 | 0 | 0; 0 | 0.000 | 1, +77 m |
| Huntingdale | 1, 0 | the platform alone | 3, 0.035 | 0 | 0; 0 | 0.000 | 0 |
| Mordialloc | 1, 0 | the platform alone | 6, 0.033 | 0 | 0; 0 | 0.000 | 1, +40 m |
| Ringwood East | 2, 0 | the platform alone | 7, 0.030 | 0 | 0; 0 | 0.016 | 5, +282 m |
| Craigieburn | 1, 0 | the platform alone | 2, 0.027 | 0 | 0; 0 | 0.000 | 0 |
| Glen Huntly | 2, 0 | the platform alone | 3, 0.027 | 0 | 0; 0 | 0.000 | 1, +20 m |
| Heidelberg | 1, 0 | the platform alone | 2, 0.024 | 0 | 0; 0 | 0.038 | 0; 1 to a door cut off |
| Glenroy | 2, 0 | the platform alone | 4, 0.020 | 0 | 0; 0 | 0.014 | 2, +31 m |
| Frankston | 1, 0 | the platform alone | 2, 0.017 | 0 | 0; 0 | 0.000 | 0 |
| Dandenong | 1, 0 | the platform alone | 1, 0.015 | 0 | 0; 0 | 0.000 | 0 |
| Williams Landing | 1, 0 | the platform alone | 1, 0.014 | 0 | 0; 0 | 0.009 | 0 |
| Heyington | 1, 0 | the platform alone | 2, 0.011 | 0 | 0; 0 | 0.006 | 0 |
| Sandown Park | 1, 0 | the platform alone | 2, 0.011 | 0 | 0; 0 | 0.000 | 0 |
| Hampton | 1, 0 | the platform alone | 1, 0.011 | 0 | 0; 0 | 0.000 | 0 |
| Yarraman | 1, 0 | the platform alone | 2, 0.010 | 0 | 0; 0 | 0.000 | 0 |
| Holmesglen | 1, 0 | the platform alone | 2, 0.010 | 0 | 0; 0 | 0.000 | 0 |
| Melbourne Central | 1, 0 | the platform alone | 1, 0.010 | 0 | 0; 0 | 0.000 | 0 |
| Cobblebank | 2, 0 | the platform alone | 2, 0.007 | 0 | 0; 0 | 0.000 | 0 |
| Bonbeach | 1, 0 | the platform alone | 1, 0.003 | 0 | 0; 0 | 0.000 | 0 |
| Heatherdale | 1, 0 | the platform alone | 1, 0.003 | 0 | 0; 0 | 0.000 | 0 |
| Hawksburn | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Kooyong | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Rockbank | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Yarraville | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Newmarket | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Parliament | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |
| Toorak | 0, 0 | nothing to mark | 0, 0.000 | 0 | 0; 0 | 0.000 | 0 |

Melbourne's doors only marked links meet:

- State Library: node 395393112 (tram:19494) at (-37.807769, 144.962962), on [('steps', 1453780468, '-3;-2')]; moves to node 2116187809 at (-37.807792, 144.962973), 2.8 m through the mark, off the box's largest piece
- Flagstaff: node 1633711744 (tram:18033) at (-37.811656, 144.956786), on [('steps', 1432706853, '-2;-3')]; moves to node 1223630376 at (-37.811725, 144.956551), 22.1 m through the mark
- Werribee: node 2089075415 (vic:rail:WER) at (-37.89949, 144.660897), on [('path', 1418244418, None)]; moves to node 1612587108 at (-37.899442, 144.661015), 11.7 m through the mark
- Hawkstowe: node 421485652 (vic:rail:HWS) at (-37.622633, 145.097414), on [('path', 1312728323, '1')]; moves to node 1573969188 at (-37.622594, 145.097416), 4.4 m through the mark

Melbourne's doors cut off:

- Kananook: (60421841, 'vic:rail:KAN', (-38.121571, 145.135387))
- Ginifer: (489567986, 'vic:rail:GIN', (-37.759998, 144.811235))

### Flinders Street's doors (`n24/fss24.py`, `n24/fss24.txt`)

city11's stations.json (the same as city10's) gives `vic:rail:FSS` 11 nodes. `place_stations` was rerun on city11's tiles
and gives the same 11.

**There are 11 entrance places, not 22.** S's 22 entrances are PTV's timetable entrances, and each of its 11 places is
listed twice, with the same point and name. Each place takes the station-marked node nearest it, 0.3 to 7.5 m away, and
its twin takes the same node. So every entrance joins a node. None joins nothing, and no two places share a node.

| # | entrance (PTV), point | node | how far | the map's node it stands on | ref | ways through it | links at the node |
|---|---|---|---|---|---|---|---|
| 1 | Degraves St, -37.818002, 144.966132 | 802900663 | 1.5 m | 12874464834, `railway=subway_entrance`, "Degraves Street" | 6 | 185737819, 1166108770 | 2 paths at the street (one covered) |
| 2 | Campbell Arcade, -37.817824, 144.965739 | 1185270925 | 1.8 m | 638054145, "Campbell Arcade" | 7 | 57535672, 1390846702 | a path at the street; steps below it |
| 3 | Campbell Arcade, -37.817706, 144.966186 | 910867991 | 1.1 m | 638054143, "Campbell Arcade" | 7 | 1390846703, 1423710508 | steps below; a path at the street |
| 4 | Campbell Arcade, -37.817348, 144.965832 | 101319034 | 1.8 m | 4451156236, "Campbell Arcade" | 7 | 448062024, 448062027, 448062028 | steps and 2 paths, at the street |
| 5 | Elizabeth St, -37.818291, 144.965124 | 876486434 | 2.6 m | 12854757609, "Elizabeth Street" | 5 | 1388702395, 1388936526 | 2 covered paths at the street; a path below |
| 6 | Elizabeth St, -37.818274, 144.965182 | 1534711515 | 0.3 m | 1964021884, "Elizabeth Street" | 5 | 968093382, 1388936525 | a crossing; a covered path |
| 7 | Flinders St, -37.817714, 144.967196 | 368780258 | 5.3 m | **13293687371, "Flinders Street"** (with 10635926320, "Flinders Street Clocks") | 1 | 46325052 (steps, "Flinders Street entrance"), 185737824, 712606593 | the steps, at the street |
| 8 | Swanston St, -37.817989, 144.967416 | 186799121 | 3.4 m | **13316343402, "Flinders Street"** | 1 | 1420649145 (a corridor, `tunnel=building_passage`) | one path, at the street |
| 9 | Swanston St, -37.818433, 144.967608 | 1589426241 | 3.3 m | 13306187130, "Swanston Street" | 2 | 1420649158 | 2 paths at the street |
| 10 | Yarra River, -37.819136, 144.965499 | 2020072906 | 7.5 m | 591432437, "Yarra River" | 3 | 10587423 (the Elizabeth Street Subway), 46327055, 46327337, 1418833591 | 2 paths below; steps and a path at the street |
| 11 | Yarra River, -37.819130, 144.965135 | 1822154002 | 1.2 m | 12850086061, "Yarra River" | 4 | 560251003 | 2 paths below |

Entrances 12 to 22 repeat 1 to 11 and take the same nodes.

**The main entrance is among the 11.** 13293687371, "Flinders Street, 1", the steps under the clocks, is node 368780258,
from PTV's "Flinders St" entrance 5.3 m away. Its gate line, 13316343402, is node 186799121, from PTV's first "Swanston
St" entrance. Both nodes are marked as a station's entrance.

**The Elizabeth Street end has two doors in stations.json**: nodes 876486434 and 1534711515, on the map's two "Elizabeth
Street" entrances (ref 5). They come from PTV's two "Elizabeth St" entrances. The reviewer's finding is about the
model's twelve joins, not stations.json. The old rule (`loads.stop_joins`, `attach_marked(..., 400.0, k=12)` on M's
branch) took the twelve station-marked nodes nearest the station's point. By distance from that point (-37.818305,
144.966964), those twelve are exactly the reviewer's:

| rank | node | m | the map's node |
|---|---|---:|---|
| 1 | 186799121 | 49.8 | 13316343402, Flinders Street 1 (the gate line) |
| 2 | 223769681 | 51.5 | 13306187131, Swanston Street 2 (not in stations.json: no PTV entrance is nearer it than node 1589426241) |
| 3 | 1589426241 | 55.5 | 13306187130, Swanston Street 2 |
| 4 | 368780258 | 63.4 | 13293687371, Flinders Street 1 (the clocks) |
| 5 | 1395020599 | 65.2 | none within 0.5 m |
| 6 | 802900663 | 82.2 | 12874464834, Degraves Street 6 |
| 7 | 910867991 | 94.4 | 638054143, Campbell Arcade 7 |
| 8 | 219063934 | 102.4 | 14211198850, Federation Square 3 (not in stations.json) |
| 9 | 1006552123 | 107.9 | none within 0.5 m |
| 10 | 1185270925 | 119.5 | 638054145, Campbell Arcade 7 |
| 11 | 101319034 | 144.0 | 4451156236, Campbell Arcade 7 |
| 12 | 1295516539 | 144.3 | 13316343403, Swanston Street 2: Town Hall Station's (not in stations.json) |
| 13 | 2020072906 | 152.3 | 591432437, Yarra River 3 |
| 14 | 1534711515 | 156.9 | 1964021884, Elizabeth Street 5 |
| 15 | 876486434 | 161.8 | 12854757609, Elizabeth Street 5 |
| 16 | 1822154002 | 185.9 | 12850086061, Yarra River 4 |

- The two Elizabeth Street doors and the two Yarra River doors rank 13th to 16th, so the cap of twelve left them out.
- Three of the twelve are in no entry of stations.json: Town Hall's Swanston Street entrance, the second Swanston Street
  door and Federation Square.
- M's branch (f849db3, `station_doors`, `DOORS = 'own1'`) now reads a station's own nodes from stations.json. So
  Flinders Street's riders will leave by these 11 doors, Elizabeth Street's two among them, and by none of Town Hall's.

Two things for M about these doors:
- **1822154002 (Yarra River 4) meets only links below the street**, two paths with the tunnel flag. A rider leaving there
  goes on underground, along the river passage.
- **1534711515 (Elizabeth Street 5, the map's 1964021884) lies inside the paid side.** The map puts the gate on the
  crossing beyond it (968093382, gate node 1964021919). On the proposed mark it is the paid side's last node. A rider
  leaving there steps across the gate link, which stays unmarked, to the street.

### For the orchestrator

Bake nothing until you decide. The choices:

1. **The mark: byte 2's bit 7.** If you accept it, the contract's line for byte 2 would end: "bit 7 inside a station's
   fare gates: a train station's paid side, which no routed walk crosses (`paths.paid_mark`); never on a link that allows
   riding". Byte 7 stays 0.
2. **Open stations: the platform alone.** That is Sydney's 94 (918 links, 7.81 km) and Melbourne's 51 (336 links,
   3.55 km). The alternative is to mark nothing where the gates don't close the paid side. That leaves walks free to
   cross those platforms: Watsonia's way round is 417 m longer, and Eastwood's 321 m.
3. **Closed by the map's word**, where the flood runs out short of gates the bake can't reach: Parramatta, Bondi
   Junction, Green Square and Parkville, 127 links, 1.02 km. Without it they would be open, on the platform alone.
4. **stations.json.** A station's door inside the mark moves to the nearest node outside it (22 doors). A stop's or a
   wharf's door never takes a marked node (5 nodes of 4 stops).
5. **When it is baked (city12):**
   - `paths.paid_mark`, with tests, runs after `finish` and before `push_gaps`, and `push_gaps` opens no marked link.
   - `place_stations` reads the mark.
   - The contract's amendment is recorded in ARCHITECTURE.md.
   - M leaves the marked links out, and `assign.push_gaps` leaves them closed to riding.
   - I'd measure city12 against city11 by id on every tile, as for city11.

**Not this round's work, for you to place:**
- **The bake has no corridors, elevators or `highway=platform` ways** (`osm_extract.ROAD`). That is 508 corridors near
  Sydney's platforms and 803 near Melbourne's, and more in public concourses.
- Adding them would join many station pieces the bake now joins by its own links (BURIED_UP, loose joins). It would also
  let the floods reach the gates directly.
- It changes the network well beyond the paid sides, so it wants its own round and measure.

**Seen in M's notes, not acted on:** M found the nodes' 32-bit keys collide (1,688 keys in Melbourne, 657 in Sydney).
M asks N for a wider key, or for each entry to name its tile. Separate from this round.

### Reproduce (scratch, `/private/tmp/claude-501/s/061021500201/scratchpad/n24/`)

- `paidmap24.py`: the map's census, `paths.paid_walk` spied on: platforms walked, the gates and gate lines, the ways each
  platform's walk reaches (`paidmap-<city>.pkl`, `.txt`).
- `roadn24.py`: the nodes of public ways the walk does not walk within 600 m of the platforms; the corridors near
  platforms and how many the state holds (`roadn-<city>.pkl`).
- `mapclosed24.py CITY`: whether the map's own walk closes each platform properly (`mapclosed-<city>.pkl`).
- `paid24.py CITY OUT.pkl` (env `PART=k/n`, `ONLY=names`): the proposed rule, station by station, each built and
  finished in a box of its platforms and 800 m about them, from the state city11 was baked from (`n14/state2-<city>.pkl`,
  with COVER_INSIDE's outlines) under 354e14c. `paidrun24.sh CITY N` runs it in N workers (`pd-<city>-<k>.pkl`, `.txt`).
- `paidtab24.py sydney melbourne`: the tables below (`paidtab24.txt`).
- `fss24.py`: Flinders Street's doors (`fss24.txt`).
## 11 December 2026, round 26: city12 baked, byte 2's bit 7 (inside a station's fare gates); the eight detours checked; the corridors recorded

Asked (the orchestrator's decision on round 25): mark as proposed, with three additions. First, a station's door in a
piece the mark cuts off moves too: to the nearest node outside the mark on the main piece, reporting the distance; one
with nowhere to go within 150 m is dropped where the station keeps another door; no door may be left where its riders
reach nothing. Second, before baking, check the eight largest detours at open stations against the map and the aerial,
and tighten the seed rule if a marked platform way is really a public way across the line. Third, record the missing
corridors as a known gap, not to be built now. Then bake city12 = city11 + PAID_MARK, with ptile packing and reading
`paid` (refused together with riding), ARCHITECTURE.md's table and paragraph, and tests. Compare it with city11 by id on
every tile.

The code is 6d08238. city12 was baked from it in both cities, from the same state as city11
(`n14/state2-<city>.pkl`), at normal priority:

| city | city11 | city12 | time | peak memory |
|---|---|---|---|---|
| Sydney | 56e2861ddf | db77a01c7a | 30 min 14 s | 11.8 GB |
| Melbourne | b38f12ed80 | 5c488cf714 | 45 min 35 s | 18.5 GB |

city12 is in `web/public/<city>/city12`, which is not committed. Nothing was packed, pinned, pushed or merged. The
scratch is in `/private/tmp/claude-501/s/061021500201/scratchpad/n25/`. Every link with the bit is listed, by tile and
id with its station, in the notes folder: `network-N-paid-city12-sydney.csv` and `network-N-paid-city12-melbourne.csv`.

### In short

- **city12 against city11:** no link was added or lost, and every link keeps its id.
  - **Bit 7 is set on 2,235 links (18.30 km) in Sydney, at 128 stations, and on 706 links (6.17 km) in Melbourne, at
    56 stations.** It is never set with riding, and byte 7 is 0 everywhere.
  - **Beyond bit 7, only two other things change:**
    - **The node marks (byte 6) of 122 links in Sydney and 13 in Melbourne.** These are the moved doors' marks.
    - **29 short links that city11 opened to riders walking their bicycles are walk-only again:** 10 in Sydney and 19
      in Melbourne, 117 m in all. 24 of them are paid. The other 5 were opened only because the walk between two riding
      links crossed paid links. `push_gaps` opens no paid link, since ptile refuses `paid` with riding.
- **Against round 25's measure, link by link:**
  - **Melbourne: the bake marks 706 of the 708 links measured, and nothing else.** The two left out are Watsonia's way
    across the line.
  - **Sydney: the bake marks 2,215 of the 2,228 links measured, plus 20 more.** The 13 measured links it leaves out:
    - 8 are the ways across the line at Eastwood (4), Denistone (2) and Merrylands (2);
    - 5 are the riding links at Padstow and Panania.

    The 20 more are Central's Platforms 24 & 25, under the Chalmers Street light rail stop (below). Every closed
    station's paid side is exactly as measured: 1,310 links, 10.44 km in Sydney; 372 links, 2.66 km in Melbourne.
- **The eight detours:**
  - **Watsonia (+417 m) and Eastwood (+321 m) are public ways across the line,** drawn through a platform's outline.
  - **The other six are walks along a platform between two doors.**
  - **The same search found two more such ways:** Denistone and Merrylands.
  - **The seed rule is tightened:** on a platform at the street, a way that crosses a ground track is not one of the
    platform's own ways.
- **Doors:** none of the nodes stations.json lists in city12 is cut off, in either city; the baked tiles were checked again
  as the `stations` command reads them.
  - **Sydney: 36 station nodes were cut off, at 25 stations.** 35 moved, walking 4.1 to 83.0 m (Victoria Cross the
    furthest). One was dropped: Medlow Bath's, 186 m from any way out, while the station keeps its other node.
  - **Melbourne: 4 station nodes were cut off, at 4 stations, and all 4 moved,** walking 3.1 to 60.3 m.
  - **Five stops took other nodes:**
    - the Central Chalmers Street light rail stop;
    - the Wynyard and Redfern bus stop groups;
    - two tram stops: Flagstaff Station/La Trobe St and RMIT University/Swanston St.
- **The corridors are recorded as a known gap,** to be measured in a later round.

### What the bake does (6d08238)

- **`paths.paid_mark(tiles)`** runs after `finish` and before `push_gaps`. It is round 25's rule as decided, with the
  tightened seed rule. It takes each platform from `paid_sides`, which now also returns, for every platform, its
  station's name, whether it is light rail's, whether the map's walk walked it, and whether the map closes it. What
  `BURIED_PAID` reads from it is unchanged. Light rail's platforms are known by their tags (`light_rail=yes`, or a
  network named Light Rail): 85 in Sydney, none in Melbourne.
- **`paid_cut`** builds the walking network twice, with and without the paid links, and finds the nodes not on their
  part's main piece. A node only paid links meet is a piece of its own, so it is cut off too.
  - **`paid_doors`** moves each station node there along the network to the nearest node on the main piece, through
    the paid side. One with none within 150 m (`PAID_DOOR_MOVE`) is dropped where the station keeps another node, and
    moves anyway where it does not.
  - **`place_stations`** gives a stop's or a wharf's entry no cut-off node.
  - **`push_gaps`** opens no paid link.
- **`ptile`** packs `paid` as byte 2's bit 7 and reads it back only where it is set. It refuses `paid` on a riding link,
  or on a link nobody walks.
- **ARCHITECTURE.md** has the table's line, a paragraph on the bit, and the door rule in the stations.json paragraph.
- **Tests:** `test_paid.py` (10 tests) builds a made-up closed station, an open one with a footbridge through its
  platform, a light rail platform, a riding link on a platform, a door that walks out or is dropped, a stop beside a
  platform, and a paid link between two cycleways. `test_ptile.py` gains the bit's round trip and its refusals. All 384
  of the bake's tests pass.

### city12 against city11, link by link

`n25/cmp25.py` read every p tile of both bakes by id, and both stations.json files.

| | Sydney | Melbourne |
|---|---:|---:|
| p tiles | 4,364 | 3,769 |
| the same byte for byte | 4,236 | 3,714 |
| links, both bakes | 2,328,137 | 3,880,846 |
| links in one bake only | 0 | 0 |
| links with bit 7 | 2,235 (18.30 km) | 706 (6.17 km) |
| of them steps | 356 | 142 |
| bit 7 on a riding link | 0 | 0 |
| byte 7 not 0 | 0 | 0 |
| links whose node marks (byte 6) changed | 122 | 13 |
| links no longer opened to riders (`push`) | 10 (58 m) | 19 (59 m) |
| stations.json entries changed | 28 of 364 | 6 of 1,327 |

No other field of any link changed.

**Central's Platforms 24 & 25 (way 132688026, level -3).** These are the 20 links the measure did not have. The
platform lies under the Chalmers Street light rail stop. Its middle is 39 m from that stop's station outline, so the
platform takes that name, "Central Chalmers Street". The measure left out any platform with a light rail platform's
middle within 1 m. The light rail stop's three platforms lie above this one at level 0, and overlap it in plan, so the
measure dropped it. The bake reads light rail by the platform's own tags, so it keeps it: a train platform (no
`light_rail` tag). Its flood runs out without meeting a gate, and the map's own walk does not close it, so it is open:
its own 20 walked links are marked (158 m, the two flights of steps from it among them). The light rail stop had taken
three nodes on this platform, below it; it now keeps the fourth, which is not cut off.

**The doors (tables at the end).** Every station node the mark cut off is handled, and none is left cut off:

- **Sydney:** 36 nodes at 25 stations. 35 moved, walking 4.1 to 83.0 m, with a median of 23.3 m. Where two or three
  nodes of a station walk out to the same node, the station lists it once:
  - Sydenham, 3 nodes → 2;
  - Gymea, 2 → 1;
  - Rouse Hill, 3 → 2;
  - Marrickville, 4 → 2;
  - Olympic Park, 13 → 12.

  Medlow Bath's node 305385665 is dropped. It is 186.4 m from the main piece, and the station keeps node 1857754378.
- **Melbourne:** 4 nodes at Ginifer, Hawkstowe, Kananook and Werribee, all moved, walking 3.1, 4.4, 60.3 and 11.7 m.
- **These are close to round 25's count.** It found 18 + 4 doors inside the mark and 22 + 2 in pieces it cut off. Five
  of the 22 were stops', and a door listed twice counted twice. Round 25 found the pieces in a box about each station;
  the bake finds them across the whole network.
- **The stops that took other nodes:**

| entry | city11 | city12 |
|---|---|---|
| 2000447, Central Chalmers Street Light Rail (stop) | 1164724013, 1445981359, 229675830, 238857616 | 238857616 |
| bus:2000142, Wynyard Station (bus stops) | … 1209747742, 1472746598 … (17) | … 1051381827 … (16) |
| bus:201622, Redfern Station (bus stops) | 106482834, 1346807703, 1215234586 | 106482834, 586777813, 1215234586 |
| tram:18033, Flagstaff Station/La Trobe St (stop 3) | 1633711744, 166402441 | 1587212488, 166402441 |
| tram:19494, RMIT University/Swanston St (stop 7) | 138643138, 395393112 | 138643138, 180132763 |

**The node marks.** The 122 + 13 links whose byte 6 changed all meet a node that stations.json lists in one bake and not
in the other, so its mark came or went with it. Nodes the network marked itself keep their marks, including those a
paid side cuts off. These are 50 station nodes and 8 stop nodes in Sydney, and 13 and 2 in Melbourne. stations.json
lists none of them, so no walk starts there.

**The links no longer opened to riders.** `push_gaps` opened them in city11, each on a walk of at most 30 m between two
riding links:

| city | station | links (kind, paid, m) |
|---|---|---|
| Sydney | Beverly Hills | steps, paid, 14.7 |
| Sydney | Campsie | path, paid, 5.4 |
| Sydney | Lewisham | 2 paths, paid, 3.7 and 3.2 |
| Sydney | Padstow | path, paid, 4.3 |
| Sydney | Panania | steps, paid, 10.3; path, not paid, 3.7 |
| Sydney | Wentworthville | 3 paths, paid, 3.6, 5.2 and 3.9 |
| Melbourne | Bonbeach | path, paid, 3.1 |
| Melbourne | Hawthorn | path, paid, 3.8 |
| Melbourne | Hughesdale | 5 paths, paid (10.7 m); 3 paths and a flight of steps, not paid (8.7 m) |
| Melbourne | Lilydale | 3 paths, paid, 3.1, 1.0 and 4.8 |
| Melbourne | Oakleigh | 3 paths, paid, 4.8, 1.3 and 1.0 |
| Melbourne | South Yarra | path, paid, 1.7 |
| Melbourne | Williams Landing | steps, paid, 14.4 |

They are named by the nearest platform. Panania's and Padstow's riding links are the footways open to bicycles on their
platforms. They stay riding links and are not marked. The walk-only links beside them, which city11 opened, are now
paid.

### The eight detours, on the map and the aerial

Asked: before baking, check the eight largest detours at open stations against the map and the aerial, and say whether
any marked platform way is really a public way across the line. NSW's and Victoria's aerial tiles (zoom 19) were drawn
under the platforms' outlines, the marked ways and the tracks on the ground.

- **Two of the eight are public ways across the line, drawn through a platform's outline:**
  - **Watsonia (+417 m): way 206514230**, a footway at level 0, 42 m, crossing the cutting from the station building
    on the west to the road on the east. The aerial shows a band across the cutting there, like a footbridge.
  - **Eastwood (+321 m): way 217703882**, "Eastwood station", level -1;0, layer -1, `tunnel=yes`, 47 m: an underpass
    from the west side across both island platforms to the east side.
- **The other six are not.** Ringwood East, Town Hall (Melbourne), Olympic Park, Redfern, Oakleigh and South Yarra have
  no marked way that crosses a track. Their detours are walks along a platform between two doors: steps, ramps or
  escalators up to a concourse at each end, some of them reached by corridors the bake lacks.
- **The same search over every open station found two more:**
  - **Denistone: way 1072168879**, level 0, layer 1, 18 m: the footbridge at the platforms' west end, beside the road
    bridge.
  - **Merrylands: way 193413398**, layer 1, 18.7 m, at the platforms' end, where the aerial shows a roof across the
    tracks.
- **Central's ways that cross tracks are kept.** They are level -2 ways of its underground platforms, which lie under
  the tracks rather than across them at the street.

**The seed rule, tightened.** On a platform at the street (no level tag, or no level below 0), a way that crosses a
railway track on the ground in plan is not one of the platform's own ways. It is not a seed, though the platform's
outline swallows its end. A tram's track does not count, since trams run in the street. The flood may still walk
along such a way. At an open station that is how it reaches the street, and only the seeds are marked. At a closed
station the flood walks it as before. Nothing else in the rule changed.

**What the tightening changed.** It took 10 links out of the mark:
- Sydney: Eastwood 4, Denistone 2, Merrylands 2;
- Melbourne: Watsonia 2.

No platform's outcome changed. Every platform comes out closed or open as round 25 measured, in both cities. The one
platform more in Sydney's count is Central's Platforms 24 & 25 (above).

### The corridors: a known gap, recorded

The bake has no `highway=corridor`, elevator or `highway=platform` way: `osm_extract.ROAD` gives them no class, so the
state never holds them. Round 25 counted 508 corridors within 600 m of Sydney's walked platforms and 803 of
Melbourne's, none of them in the state. Where a station's corridors lead from its platforms to its gates, the platform's
ways stop short of the gates, and the map's own walk from the platform decides whether the gates close it (Parramatta,
Bondi Junction and Green Square in Sydney). The same gap leaves out the corridors of shopping centres and arcades, which
the map draws the same way.

**Not built this round.** In a later round: measure what adding corridors would add in each city, split into those
inside stations (on a paid side, or reached from a platform before the street) and those elsewhere (malls, arcades,
hospitals, office lobbies). Count ways, links and km, and the pieces and doors they would join.

### For the orchestrator

- **city12 is ready to look at:** Sydney db77a01c7a and Melbourne 5c488cf714, in `web/public/<city>/city12`. It is not
  pinned, packed or uploaded. Whether it replaces city11 anywhere is yours.
- **Beyond bit 7 and stations.json, city12 changes one more thing, which follows from "refused together with
  riding":** 29 links that `push_gaps` opened to riders walking their bicycles stay walk-only (117 m in all). 24 of
  them lie on a paid side, and 5 were opened only by a walk across one. If the plan's line on `push` (8 December)
  should say so, a few words would do: "never across a station's paid side".
- **Central's Platforms 24 & 25 are now marked, open, on the platform alone.** Central is closed by its gates
  elsewhere. This platform is open only because the bake has no corridors to its gates and the map's own walk from it
  does not close it. The corridor round would show whether corridors close it.
- **The door rule as baked:** a station's node that the mark leaves with no way out walks through the paid side to
  the nearest node outside it. "No way out" means only marked links meet it, or the mark cuts it off from the main
  piece of its part of the network. One with none within 150 m is dropped where the station keeps another. Only
  Medlow Bath's was dropped; no station lost its last node.
- **Nodes the network marked itself keep their marks inside a paid side:** 50 station and 8 stop nodes in Sydney, 13
  and 2 in Melbourne. stations.json lists none of them. If M reads byte 6 alone, without stations.json, they would
  need clearing, and that would be a change to byte 6.
- **Not done, as asked:** corridors.

### Tables

Each station of city12 with a paid side is listed below, named as `paid_walk` names it, with its platforms' outcomes and its links with the bit (from the tiles).

#### Sydney: 128 stations, 2,235 links, 18.30 km

| station | its platforms | links | km |
|---|---|---:|---:|
| Arncliffe | 2 open: reaches the street | 12 | 0.092 |
| Artarmon | 1 open: reaches the street | 7 | 0.039 |
| Ashfield | 2 closed by its gates; 1 no seed | 33 | 0.169 |
| Banksia | 2 no seed; 1 open: reaches the street | 7 | 0.041 |
| Bardwell Park | 1 open: reaches the street | 6 | 0.038 |
| Belmore | 1 open: reaches the street | 6 | 0.033 |
| Berala | 1 open: reaches the street | 7 | 0.040 |
| Beverly Hills | 1 open: reaches the street | 9 | 0.056 |
| Bexley North | 1 open: reaches the street | 8 | 0.036 |
| Blacktown | 3 closed by its gates | 70 | 0.422 |
| Bondi Junction | 1 closed by the map's gates | 27 | 0.220 |
| Burwood | 3 closed by its gates; 1 no seed | 36 | 0.257 |
| Cabramatta | 1 open: reaches the street; 1 no seed | 3 | 0.013 |
| Campbelltown | 1 closed by its gates; 1 no seed | 8 | 0.048 |
| Campsie | 2 no seed; 1 closed by its gates | 14 | 0.109 |
| Carlton | 3 no seed; 1 open: reaches the street | 7 | 0.026 |
| Carramar | 1 open: reaches the street | 3 | 0.012 |
| Central | 1 open: reaches the street; 7 no seed; 2 open: ran out | 48 | 0.751 |
| Central Chalmers Street | 1 open: ran out | 20 | 0.158 |
| Cheltenham | 1 no seed; 1 open: reaches the street | 4 | 0.040 |
| Chester Hill | 1 open: reaches the street | 6 | 0.053 |
| Clyde | 3 open: reaches the street | 12 | 0.094 |
| Concord West | 2 open: reaches the street | 20 | 0.133 |
| Crows Nest | 1 closed by its gates | 46 | 0.324 |
| Croydon | 2 open: reaches the street; 1 no seed | 6 | 0.033 |
| Denistone | 2 open: reaches the street | 4 | 0.043 |
| Domestic Airport | 2 closed by its gates | 40 | 0.201 |
| Doonside | 2 open: reaches the street | 9 | 0.063 |
| Dulwich Hill | 1 open: reaches the street | 11 | 0.063 |
| East Hills | 1 open: reaches the street; 1 no seed | 12 | 0.111 |
| Eastwood | 2 open: reaches the street | 12 | 0.070 |
| Edgecliff | 1 closed by its gates | 25 | 0.118 |
| Edmondson Park | 1 closed by its gates | 16 | 0.090 |
| Epping | 2 open: reaches the street | 38 | 0.225 |
| Erskineville | 2 open: reaches the street; 1 no seed | 6 | 0.037 |
| Flemington | 2 open: reaches the street | 12 | 0.080 |
| Gadigal | 2 closed by its gates | 84 | 0.999 |
| Gordon | 1 open: reaches the street; 1 no seed | 6 | 0.042 |
| Granville | 2 closed by its gates | 29 | 0.233 |
| Green Square | 2 closed by the map's gates | 13 | 0.102 |
| Gymea | 1 open: reaches the street | 5 | 0.028 |
| Harris Park | 1 no seed; 1 open: reaches the street | 3 | 0.013 |
| Holsworthy | 1 open: reaches the street | 8 | 0.107 |
| Homebush | 2 no seed; 2 open: reaches the street | 8 | 0.051 |
| Hornsby | 3 closed by its gates | 48 | 0.757 |
| Hurlstone Park | 2 open: reaches the street | 4 | 0.034 |
| Hurstville | 2 open: ran out | 4 | 0.038 |
| Katoomba | 1 open: ran out | 3 | 0.022 |
| Kellyville | 2 closed by its gates | 39 | 0.255 |
| Killara | 1 open: reaches the street | 8 | 0.042 |
| Kings Cross | 1 closed by its gates | 30 | 0.205 |
| Kingsgrove | 1 open: reaches the street | 12 | 0.064 |
| Kirrawee | 1 open: reaches the street | 12 | 0.065 |
| Lakemba | 1 open: reaches the street | 7 | 0.040 |
| Lawson | 1 open: reaches the street | 5 | 0.025 |
| Leppington | 2 closed by its gates | 32 | 0.254 |
| Leumeah | 1 open: reaches the street; 1 no seed | 7 | 0.028 |
| Lewisham | 2 open: reaches the street | 6 | 0.042 |
| Lidcombe | 3 closed by its gates; 1 no seed | 52 | 0.514 |
| Linden | 1 open: reaches the street | 4 | 0.022 |
| Lindfield | 2 open: reaches the street | 10 | 0.064 |
| Liverpool | 3 closed by its gates | 40 | 0.357 |
| Macarthur | 2 open: ran out | 6 | 0.139 |
| Macdonaldtown | 1 open: reaches the street; 17 no seed | 3 | 0.014 |
| Macquarie Fields | 1 no seed; 1 open: reaches the street | 9 | 0.061 |
| Marayong | 1 open: reaches the street | 3 | 0.011 |
| Marrickville | 2 open: ran out | 9 | 0.053 |
| Martin Place | 1 no seed; 1 open: ran out; 1 open: reaches the street | 20 | 0.223 |
| Medlow Bath | 1 open: reaches the street | 14 | 0.394 |
| Merrylands | 2 open: reaches the street | 6 | 0.053 |
| Minto | 1 open: reaches the street; 1 no seed | 9 | 0.037 |
| Miranda | 1 open: reaches the street | 5 | 0.048 |
| Mount Colah | 1 open: reaches the street | 6 | 0.050 |
| Mount Druitt | 2 closed by its gates | 33 | 0.259 |
| Mount Kuring-gai | 1 open: reaches the street | 4 | 0.029 |
| Mulgrave | 1 open: reaches the street | 4 | 0.029 |
| Narwee | 1 open: reaches the street | 3 | 0.021 |
| North Strathfield | 3 no seed; 1 open: reaches the street | 10 | 0.056 |
| Oatley | 1 open: reaches the street; 1 no seed | 5 | 0.036 |
| Olympic Park | 2 open: reaches the street; 5 no seed | 33 | 0.228 |
| Padstow | 1 open: reaches the street | 6 | 0.030 |
| Panania | 1 open: reaches the street | 1 | 0.010 |
| Parramatta | 3 closed by the map's gates | 61 | 0.495 |
| Pendle Hill | 2 open: reaches the street | 14 | 0.094 |
| Pennant Hills | 1 open: reaches the street; 1 no seed | 6 | 0.037 |
| Penrith | 2 closed by its gates | 36 | 0.211 |
| Punchbowl | 1 open: reaches the street | 4 | 0.035 |
| Pymble | 1 open: reaches the street | 7 | 0.044 |
| Quakers Hill | 1 open: reaches the street | 7 | 0.040 |
| Redfern | 6 open: reaches the street | 45 | 0.360 |
| Revesby | 2 open: reaches the street | 14 | 0.072 |
| Rhodes | 1 open: reaches the street; 1 no seed | 5 | 0.033 |
| Riverwood | 1 open: reaches the street | 6 | 0.020 |
| Rockdale | 2 closed by its gates; 1 no seed | 25 | 0.174 |
| Rooty Hill | 2 open: reaches the street | 14 | 0.097 |
| Roseville | 1 open: reaches the street | 7 | 0.039 |
| Rouse Hill | 2 closed by its gates | 55 | 0.361 |
| Scenic Railway Valley Station | 2 open: 400 m out | 4 | 0.030 |
| Schofields | 1 open: reaches the street | 12 | 0.078 |
| Sefton | 1 open: reaches the street | 7 | 0.039 |
| Seven Hills | 2 open: reaches the street | 11 | 0.069 |
| St James | 1 closed by its gates | 21 | 0.166 |
| St Leonards | 2 open: reaches the street | 16 | 0.130 |
| St Marys | 2 closed by its gates | 28 | 0.157 |
| St Peters | 2 open: reaches the street | 7 | 0.054 |
| Stanmore | 1 open: reaches the street; 1 no seed | 8 | 0.046 |
| Strathfield | 4 open: reaches the street | 69 | 1.262 |
| Sydenham | 4 closed by its gates; 1 no seed | 81 | 1.069 |
| Tallawong | 1 closed by its gates | 28 | 0.201 |
| Thornleigh | 1 open: reaches the street; 1 no seed | 7 | 0.041 |
| Toongabbie | 2 open: reaches the street | 12 | 0.058 |
| Turramurra | 1 open: reaches the street | 6 | 0.036 |
| Turrella | 1 open: reaches the street | 3 | 0.024 |
| Victoria Cross | 1 closed by its gates | 105 | 0.814 |
| Wahroonga | 1 open: reaches the street | 6 | 0.067 |
| Waitara | 1 open: reaches the street | 9 | 0.043 |
| Warrawee | 1 open: reaches the street | 8 | 0.043 |
| Waterloo | 1 closed by its gates | 45 | 0.284 |
| Wentworth Falls | 1 open: reaches the street | 7 | 0.032 |
| Wentworthville | 2 open: reaches the street | 10 | 0.069 |
| West Ryde | 2 closed by its gates | 19 | 0.114 |
| Westmead | 2 closed by its gates | 21 | 0.122 |
| Wolli Creek | 1 open: reaches the street; 7 no seed | 9 | 0.060 |
| Woolooware | 1 open: reaches the street | 6 | 0.040 |
| Wynyard | 2 no seed; 2 closed by its gates | 70 | 0.374 |
| Yagoona | 1 open: reaches the street | 6 | 0.030 |
| a platform named for no station, at -43354, 3292 (east, north in the bake's metres) | 1 open: ran out | 4 | 0.056 |
| a platform named for no station, at -43376, 3296 (east, north in the bake's metres) | 1 open: ran out | 6 | 0.058 |

#### Sydney's station nodes the mark cuts off: 36

| station | node | at | what was done | walked, m | to node | at |
|---|---:|---|---|---:|---:|---|
| Beverly Hills Station | 617427218 | -33.949087, 151.081021 | moved | 18.0 | 853680000 | -33.949138, 151.08084 |
| Burwood Station | 1442495843 | -33.877144, 151.104038 | moved | 13.4 | 1531279208 | -33.87721, 151.103968 |
| Dulwich Hill Station | 1917394191 | -33.911009, 151.140913 | moved | 23.3 | 1365323757 | -33.911061, 151.141149 |
| Edmondson Park Station | 1205122008 | -33.969267, 150.858609 | moved | 12.2 | 439794970 | -33.969308, 150.858707 |
| Epping Station | 1805229299 | -33.772863, 151.08209 | moved | 11.4 | 1139356795 | -33.772876, 151.082022 |
| Gymea Station | 1290839668 | -34.034873, 151.085171 | moved | 4.9 | 1110735004 | -34.034866, 151.085119 |
| Gymea Station | 177222770 | -34.034903, 151.085199 | moved | 11.0 | 1110735004 | -34.034866, 151.085119 |
| Kingsgrove Station | 591302555 | -33.940568, 151.100633 | moved | 29.2 | 1995266510 | -33.94044, 151.10087 |
| Lawson Station | 689712065 | -33.719021, 150.429967 | moved | 24.5 | 2029173380 | -33.719138, 150.429743 |
| Leppington Station | 1981551340 | -33.954329, 150.807892 | moved | 24.3 | 945711278 | -33.954446, 150.808077 |
| Lidcombe Station | 385675816 | -33.863834, 151.0447 | moved | 16.8 | 1090477495 | -33.86373, 151.044766 |
| Marrickville Station | 2057373157 | -33.913816, 151.153174 | moved | 29.2 | 280083613 | -33.913955, 151.153321 |
| Marrickville Station | 980089545 | -33.913756, 151.153213 | moved | 37.9 | 280083613 | -33.913955, 151.153321 |
| Marrickville Station | 181212937 | -33.913858, 151.153148 | moved | 22.6 | 280083613 | -33.913955, 151.153321 |
| Medlow Bath Station | 305385665 | -33.674558, 150.281102 | dropped: no node within 150 m, and the station keeps another | 186.4 |  |  |
| Olympic Park Station | 1638929261 | -33.846198, 151.069929 | moved | 54.0 | 991021539 | -33.846354, 151.069981 |
| Olympic Park Station | 412629317 | -33.846674, 151.069662 | moved | 36.6 | 2041890430 | -33.846448, 151.069752 |
| Olympic Park Station | 1903764756 | -33.846515, 151.070097 | moved | 53.7 | 1533139336 | -33.846376, 151.069993 |
| Olympic Park Station | 1420578456 | -33.846506, 151.069095 | moved | 34.7 | 1458364945 | -33.846595, 151.069337 |
| Olympic Park Station | 1780899105 | -33.846617, 151.068793 | moved | 55.5 | 1004054208 | -33.846753, 151.068861 |
| Olympic Park Station | 1158366664 | -33.84693, 151.068965 | moved | 57.4 | 1586824267 | -33.846777, 151.068872 |
| Olympic Park Station | 1658067400 | -33.846818, 151.069269 | moved | 36.6 | 1458364945 | -33.846595, 151.069337 |
| Padstow Station | 101373753 | -33.951903, 151.032331 | moved | 22.8 | 878760677 | -33.951911, 151.032086 |
| Parramatta Station | 214149104 | -33.81753, 151.005063 | moved | 11.4 | 1599572465 | -33.817599, 151.005084 |
| Penrith Station | 1481873349 | -33.75025, 150.696445 | moved | 24.7 | 687082107 | -33.750161, 150.696613 |
| Rouse Hill Station | 51416804 | -33.691639, 150.924077 | moved | 4.1 | 440343938 | -33.69166, 150.924041 |
| Rouse Hill Station | 1094226995 | -33.691741, 150.923969 | moved | 14.0 | 440343938 | -33.69166, 150.924041 |
| Schofields Station | 2027653017 | -33.704335, 150.873755 | moved | 6.3 | 1911841159 | -33.704389, 150.873775 |
| Sefton Station | 1268334033 | -33.885255, 151.011484 | moved | 14.6 | 518552414 | -33.885212, 151.011589 |
| Seven Hills Station | 745684921 | -33.774367, 150.936261 | moved | 26.5 | 1246538826 | -33.774433, 150.936141 |
| St Marys Station | 1504021115 | -33.762094, 150.775162 | moved | 23.5 | 1418739600 | -33.762116, 150.775246 |
| Sydenham Station | 985722017 | -33.914828, 151.166049 | moved | 6.7 | 1311958743 | -33.914785, 151.166051 |
| Sydenham Station | 950136390 | -33.914893, 151.166085 | moved | 15.8 | 1311958743 | -33.914785, 151.166051 |
| Thornleigh Station | 196121493 | -33.731822, 151.078386 | moved | 28.8 | 1993724610 | -33.732012, 151.078217 |
| Victoria Cross Station | 1517194373 | -33.836475, 151.207376 | moved | 83.0 | 962620893 | -33.83713, 151.207597 |
| West Ryde Station | 1662999986 | -33.807038, 151.09029 | moved | 14.4 | 64409151 | -33.806987, 151.090146 |

#### Melbourne: 56 stations, 706 links, 6.17 km

| station | its platforms | links | km |
|---|---|---:|---:|
| Anzac | 1 open: reaches the street | 30 | 0.197 |
| Arden | 1 open: ran out | 9 | 0.085 |
| Bonbeach | 1 open: reaches the street; 1 no seed | 1 | 0.003 |
| Carnegie | 1 open: reaches the street | 12 | 0.116 |
| Cheltenham | 1 no seed; 2 open: reaches the street | 9 | 0.072 |
| Clayton | 1 open: reaches the street | 14 | 0.154 |
| Cobblebank | 2 open: reaches the street | 2 | 0.007 |
| Craigieburn | 1 open: reaches the street; 1 no seed | 2 | 0.027 |
| Dandenong | 1 open: ran out; 1 no seed | 1 | 0.015 |
| Flagstaff | 2 open: ran out; 2 no seed | 4 | 0.092 |
| Flinders Street | 2 closed by its gates; 10 no seed | 92 | 0.757 |
| Footscray | 5 no seed; 1 open: reaches the street | 10 | 0.120 |
| Frankston | 2 no seed; 1 open: reaches the street | 2 | 0.017 |
| Ginifer | 2 open: reaches the street | 6 | 0.052 |
| Glen Huntly | 2 open: reaches the street; 1 no seed | 3 | 0.027 |
| Glen Iris | 1 open: reaches the street | 3 | 0.050 |
| Glenferrie | 1 open: reaches the street; 2 no seed | 3 | 0.035 |
| Glenroy | 2 open: reaches the street; 2 no seed | 4 | 0.020 |
| Greensborough | 1 open: reaches the street | 5 | 0.038 |
| Hampton | 1 open: reaches the street; 1 no seed | 1 | 0.011 |
| Hawkstowe | 1 open: reaches the street | 6 | 0.043 |
| Hawthorn | 2 no seed; 1 open: reaches the street | 3 | 0.036 |
| Heatherdale | 1 no seed; 1 open: reaches the street | 1 | 0.003 |
| Heidelberg | 1 no seed; 1 open: reaches the street | 2 | 0.024 |
| Heyington | 1 no seed; 1 open: reaches the street | 2 | 0.011 |
| Holmesglen | 1 open: reaches the street | 2 | 0.010 |
| Hughesdale | 1 closed by its gates | 34 | 0.259 |
| Huntingdale | 1 open: reaches the street | 3 | 0.035 |
| Jordanville | 1 open: reaches the street | 3 | 0.049 |
| Kananook | 1 open: reaches the street | 3 | 0.055 |
| Lilydale | 1 open: reaches the street; 2 no seed | 9 | 0.042 |
| Melbourne Central | 3 no seed; 1 open: ran out | 1 | 0.010 |
| Mernda | 1 open: reaches the street | 5 | 0.046 |
| Mitcham | 2 open: ran out | 4 | 0.310 |
| Mordialloc | 1 open: reaches the street; 1 no seed | 6 | 0.033 |
| Murrumbeena | 1 open: reaches the street | 19 | 0.125 |
| Noble Park | 1 open: reaches the street | 14 | 0.146 |
| North Melbourne | 2 closed by its gates; 4 no seed | 51 | 0.385 |
| Oakleigh | 1 open: reaches the street; 1 no seed | 15 | 0.132 |
| Parkville | 1 closed by the map's gates | 26 | 0.203 |
| Preston | 2 open: reaches the street | 8 | 0.163 |
| Ringwood East | 2 open: reaches the street | 7 | 0.030 |
| Sandown Park | 1 open: reaches the street | 2 | 0.011 |
| South Yarra | 4 no seed; 2 open: reaches the street | 6 | 0.089 |
| Southern Cross | 7 closed by its gates; 5 no seed | 169 | 1.060 |
| St Albans | 2 open: reaches the street | 4 | 0.040 |
| State Library | 1 open: ran out | 22 | 0.219 |
| Sunshine | 1 open: reaches the street; 3 no seed | 3 | 0.111 |
| Tarneit | 2 no seed; 2 open: reaches the street | 4 | 0.048 |
| Town Hall | 1 no seed; 1 open: reaches the street | 41 | 0.308 |
| Watsonia | 2 open: reaches the street | 4 | 0.063 |
| Werribee | 2 no seed; 1 open: reaches the street | 2 | 0.046 |
| Williams Landing | 1 open: reaches the street; 1 no seed | 1 | 0.014 |
| Wyndham Vale | 2 open: reaches the street | 8 | 0.064 |
| Yarraman | 1 open: reaches the street | 2 | 0.010 |
| a platform named for no station, at 15756, 8891 (east, north in the bake's metres) | 1 open: reaches the street | 1 | 0.043 |

#### Melbourne's station nodes the mark cuts off: 4

| station | node | at | what was done | walked, m | to node | at |
|---|---:|---|---|---:|---:|---|
| Ginifer Station | 489567986 | -37.759998, 144.811235 | moved | 3.1 | 831484316 | -37.760012, 144.811205 |
| Hawkstowe Station | 421485652 | -37.622633, 145.097414 | moved | 4.4 | 1573969188 | -37.622594, 145.097416 |
| Kananook Station | 60421841 | -38.121571, 145.135387 | moved | 60.3 | 1574753839 | -38.121247, 145.135565 |
| Werribee Station | 2089075415 | -37.89949, 144.660897 | moved | 11.7 | 1612587108 | -37.899442, 144.661015 |

### Reproduce

The scratch is in `/private/tmp/claude-501/s/061021500201/scratchpad/n25/`.

- **The bake:** `n25/bake12.sh CITY 6d08238` copies `web/public/<city>/city11` to `city12` (`cp -cR`) and runs
  `paths.py tiles n14/state2-<city>.pkl web/public/<city>/city12` at normal priority. It logs to
  `n25/bake12-<city>.log`, with the time taken and the peak memory.
- **The comparison:** `.geo/venv/bin/python -I n25/cmp25.py tools/bake web/public/<city>/city11 web/public/<city>/city12 <city>`
  compares every p tile by id and both stations.json files. It names each marked link by its nearest platform's station
  and sets the bit against round 25's measure (`n24/pd-<city>-*.pkl`). Its output is in `n25/cmp-<city>.txt` and
  `n25/cmp-<city>.pkl`.
- **The boxed check before the bake:** `paths.py tiles n14/state2-sydney.pkl n25/boxE -33.81,151.07,-33.78,151.10`.
  It bakes Eastwood, Denistone and West Ryde. Their marks were set against round 25's by tile and id: West Ryde's 19 are
  the same, and Eastwood and Denistone lose only their crossing ways' 4 and 2 links.
- **The aerial check:** `n25/aerial-<city>.json` holds the four crossing ways, the platforms and the tracks in zoom-19
  tile pixels, and `n25/inj2-<station>.js` draws them over the State's aerial tiles in a browser tab.
- **The tests:** `.geo/venv/bin/python -m unittest discover -s tools/bake/tests` runs 384 tests, 10 of them new in
  `test_paid.py` and 1 new in `test_ptile.py`.

## 11 December 2026, round 27: city13 baked: stations' doors from the map's stop areas, each train station's platforms in stations.json, cut-off doors joined along aisles

Asked (the orchestrator, from the review of the model's bake25 on city12):

1. Mend Gadigal's doors by a rule: a station's doors are the entrances of its own stop area, and a door is on two
   stations' lists only where the map gives it to both. Rerun the screen in both cities, and list every entry that
   changes.
2. Write each train station's platforms, as the paid mark uses them, into stations.json as lines, and name the field and
   its form.
3. Find why the doors at Box Hill, Dandenong, Flemington Racecourse, Hurstville and Banksia are cut off; join them where
   the map has the way, and say what is missing where it does not.
4. Look, don't mend: say whether a listed door stands at the street end of the way from Wynyard's MetCentre entrances,
   Southern Cross's Bourke Street Footbridge entrances, Melbourne Central's Swanston Street entrance and Parramatta's
   Westfield Mall exit.

Then bake city13 (city12 with 1 to 3) and compare it with city12 by id on every tile.

The code is 35bdacb. city13 was baked from it in both cities, from the same state as city12 (`n14/state2-<city>.pkl`),
under nice, beside M's measure:

| city | city12 | city13 | time | peak memory |
|---|---|---|---|---|
| Sydney | db77a01c7a | d7dee65e03 | 37 min 2 s | 11.6 GB |
| Melbourne | 5c488cf714 | 26c93b1079 | 53 min 49 s | 18.7 GB |

city13 is in `web/public/<city>/city13`, which is not committed. Nothing was packed, pinned, pushed or merged. The scratch
is in `/private/tmp/claude-501/s/061021500201/scratchpad/n27/`.

### In short

- **Gadigal's doors (item 1):**
  - Gadigal keeps the 2 entrances of its own stop area and loses 7. Five of those are the map's Town Hall entrances and
    two are Museum's.
  - The same rule takes one door each from four more stations: Wynyard, Martin Place, Olympic Park and Westmead.
  - Melbourne loses none.
  - **Every entry that changes is listed below: 5 in Sydney (these five) and 1 in Melbourne (Flemington Racecourse,
    whose door moves to the item 3 join).**
  - After the mend, no node is on two stations' lists in either city.
  - The screen finds no door nearer another station's platforms than its own, except two of Museum's own entrances in
    Sydney. They lie nearer Gadigal's long platforms (38.5 and 51.7 m) than Museum's (113.9 and 81.7 m). The map gives
    both to Museum's stop area, so they stay on Museum's list.
- **Platforms (item 2):**
  - **The field is `"platforms"`: a list of lines, each `[[east, north], ...]` in the bake's metres.** This is the
    frame of the p tiles and of M's `net.nx` and `net.ny`; it is not lon/lat.
  - Every train station has it: 200 in Sydney and 215 in Melbourne. Light rail, stops and wharves have none.
  - stations.json grows from 22 KB to 181 KB in Sydney, and from 69 KB to 211 KB in Melbourne.
  - **M's `platform_shape` (loads.py) currently reads `[lon, lat]` and projects it.** With the bake's metres it must
    take the points as they are.
- **The doors on fragments (item 3):**
  - **Two are joined, along ways the map has but the bake did not walk:**
    - Dandenong's footbridge approach, along the Park & Ride's parking aisle (42.7 m);
    - Flemington Racecourse's Platform 2 footway, along a driveway through a gate and a bus aisle (36.6 m).
  - The same rule also joined a two-link piece at Tempe, along 64.6 m of a parking aisle. The piece holds the node the
    bake makes for the map's station point, "Tempe" (n1886255325), which is marked `station`. It is not one of Tempe's
    listed doors, and Tempe's list is unchanged.
  - **Three stay cut off:**
    - Box Hill and Hurstville are the corridors gap: their pieces reach the street only by `highway=corridor`.
    - Banksia lacks about 20 m of way on the map.
  - Station doors off the main piece go from 5 to 1 in Melbourne (Box Hill's) and stay at 3 in Sydney (Banksia's 1 and
    Hurstville's 2).
- **The four looked at (item 4):**
  - Southern Cross: yes. Both entrances stand on the footbridge. Its west end has a listed door, 97 m from the nearer
    entrance; from its east end, another listed door is 103 m on, down steps.
  - Parramatta: yes, but the exit's own way is a corridor, which the bake does not walk. The listed door stands where
    the concourse it opens off meets the street, up an escalator.
  - Wynyard: no. Each MetCentre entrance's footway reaches a sidewalk where no door is listed.
  - Melbourne Central: no, for the same reason.
- **city13 against city12, beyond the doors, the joins and stations.json, nothing moved:**
  - Sydney: 4,363 of 4,364 p tiles are the same byte for byte. The other holds the one new link at Tempe.
  - Melbourne: 3,767 of 3,769 are the same. The other two hold the two joins and the links they cut: 2 links of city12
    are gone, and 6 are new (the two runs, and the four pieces of the two cut links, under new ids).
  - In both cities, no matched link changes any field, its node marks included.

### What the code does (35bdacb)

Three switches, all on: `STOP_AREAS`, `PLATFORM_LINES` and `STATION_AISLE`.

- **`STOP_AREAS`: a station's doors are its own stop area's entrances.**
  - `stop_areas` reads the map's stop areas (`public_transport=stop_area` relations) that hold entrances: member nodes
    tagged `railway=subway_entrance` or `train_station_entrance`, or `entrance=*`. It also reads each area's names (its
    own and its stations') and its modes (light rail or tram, metro, train).
  - `area_owners` gives each area its station from S's list: a station within 800 m of the area's entrances whose name
    one of the area's names agrees with. Names are compared after `station_name` strips the words for the mode and the
    station, anything after a comma, and anything in brackets. They agree if they are the same, if one begins the other
    at a word, or if difflib's ratio is 0.85 or more. The best agreement wins, then the nearest. An area of light rail or
    trams alone has no owner, and neither has an area whose names match no listed station.
  - `place_stations` then does two things:
    - It leaves out an entrance of a station's list that lies within 1 m of an entrance the map's stop areas hold, where
      none of those areas is the station's own.
    - It never gives a station a node that stands within 3.5 m of such an entrance.
  - `shared_doors` keeps a node on two or more stations' (or wharves') lists only for the stations the map gives it to.
    Where the map gives it to none of them, it stays only with the station whose platforms lie nearest (else its point).
    A list never loses its last node.
- **`PLATFORM_LINES`: the `platforms` field** (above).
  - `paid_mark` now records, for each platform, how it ended and its seeds' lines (`PLATFORM_WAYS`).
  - `paid_sides` also returns each platform's points as drawn, and the named stations with whether each is light
    rail's.
  - `relation_platforms` reads the platforms the map draws as multipolygon relations, which `paid_sides` does not read:
    41 parts in Sydney (among them Central's numbered platforms from 4 up, and Town Hall's, Chatswood's and Epping's) and 11
    in Melbourne. Without them, 14 Sydney stations would have had no platforms, Town Hall, Chatswood and Circular Quay
    among them.
  - `platform_lines` gives each platform to the station whose name agrees with the platform's name, within 1 km. A train
    platform named for a light rail stop goes to the train station named nearest it, if that station lies within 250 m.
- **`STATION_AISLE`: doors on fragments joined along aisles and driveways.**
  - `aisle_up` runs last in the build. It takes each piece off the main walking piece that holds a station's door. A
    door here is a node marked `station`, or the node `place_stations` would take for an entrance of a station in S's
    list.
  - It looks for the shortest run of the map's parking aisles and driveways from a point touching that piece to a point
    touching the main piece. A point touches a walking line on the ground within 1.5 m of it. The aisles and driveways
    must be on the ground and not private, and the run may be 300 m at most.
  - The run is laid as one walking line: kind `street`, mapped (2), not ridden.
- **Tests:** `test_stop_areas.py` (17 tests) checks:
  - the names;
  - each area's owner;
  - an entrance left out, and a node passed over;
  - the four outcomes of a shared node;
  - open and closed platforms, light rail's, one named for a light rail stop, and a relation;
  - a door joined along an aisle and a driveway, and none joined where only a private or covered way would do.

  All 401 of the bake's tests pass.
- **ARCHITECTURE.md:** the stations.json paragraph has the door rule, the field and the join.

### Item 1: the doors, entry by entry

In both bakes, `n27/cmp27.py` compared each entry's nodes in city13's stations.json with city12's.

| city | entry | station | nodes gone | nodes come | why |
|---|---|---|---|---|---|
| Sydney | 200066 | Gadigal | 101538504, 143659014, 248705504, 1351351893, 1422754431, 1880379078, 1948588398 | none | five stand on the map's Town Hall entrances and two on Museum's; Gadigal keeps 386528833 and 550566397, its own stop area's |
| Sydney | 200080 | Wynyard | 2025892212 | none | S's entrance "Hunter Street-Wynyard Tunnel" belongs to the map's stop area "Hunter Street", a metro station S does not list |
| Sydney | 200030 | Martin Place | 1470076646 | none | S's entrance "Hunter Street-Martin Place Tunnel", the same |
| Sydney | 212710 | Olympic Park | 34233842 | none | an entrance of the map's stop area "Sydney Olympic Park Metro", a station S does not list |
| Sydney | 214510 | Westmead | 288148728 | none | an entrance of the map's stop area "Westmead Light Rail" |
| Melbourne | vic:rail:RCE | Flemington Racecourse | 48374407 | 1586447579 | item 3's join cuts the platform's footway 11 m from its end, and the new node is nearer S's entrance |

Before the bake I ran the rule on city12's p tiles as the `stations` command reads them, and it showed more changed
entries in both cities (9 more in Sydney, 7 in Melbourne). Those came from reading city12's tiles, where every node city12
listed is already marked. In the bake itself only the six above change.

**The stop areas:**
- **Sydney:** 65 of the map's stop areas hold entrances, and 56 are a listed station's own.
  - The other 9 are Airport Business Park, Airport Terminal, Cowan, Hunter Street, Lilyfield, Pyrmont Bay Light Rail,
    Sydney Olympic Park Metro, The Star and Westmead Light Rail.
  - Each is light rail's alone, or a station S does not list.
- **Melbourne:** 12 stop areas hold entrances, and 7 are a station's own.
  - The other 5 are Anzac, Arden, Parkville, State Library and Town Hall, the Metro Tunnel's stations, which S does not
    list.
  - No Melbourne entrance is left out.
- **The reviewer's question 4:** names that differ only in spelling or in words like "railway station" still agree.
  Melbourne's Parliament area ("Parliment") and Caulfield's and Gardiner's are their stations' own.
- **The names left out:** S's Gadigal list holds 7 entrances with no name or only a number. The left-out list in the bake's
  log gives each one's stop areas.

**The screen on city13** (`n27/cmp27.py`):
- **Doors nearer another station's platforms than their own:**
  - Each listed node is measured to its own station's `platforms` lines and to those of every other station within
    1.5 km. A station's point stands in where it has no lines, and stations whose points lie within 60 m of one another
    are left out.
  - A key naming two nodes is read as the node nearest the station, as M reads it. Without that, one of Lapstone's
    keys, which also names a node near St Leonards, showed as 51 km from Lapstone's platforms.
  - **Sydney: 2,** both Museum's: 143659014, 113.9 m from Museum's platforms and 38.5 m from Gadigal's; and 1422754431,
    81.7 m and 51.7 m. Both stand on entrances of Museum's own stop area, and Gadigal's platform outlines run some
    170 m.
  - **Melbourne: none.**
- **Nodes on two or more stations' or wharves' lists:** none in either city. In city12 Sydney had 6, all Gadigal's with
  Town Hall or Museum, and the map gave each to the other station.

### Item 2: the field for M, `platforms`

Each train station's row in the bake's `stations.json` gains a key, `"platforms"`:

```json
{"id": "200060", "nodes": [123, 456], "platforms": [[[e, n], [e, n], ...], [[e, n], ...]]}
```

- **What it holds:** a list of lines; each line is a list of points `[east, north]`.
- **The coordinates:** the bake's metres, the frame the p tiles use: east is the tiles' east (`line[i][0]`), north is minus
  their south (`-line[i][2]`). These are the same coordinates as `walk_nodes`' xy and M's `net.nx`, `net.ny`. Points are
  rounded to a tenth of a metre, and a line repeats no point twice running.
- **Which platforms:** the ones the paid mark reads for that station.
  - A platform the mark leaves open gives its own walked ways, one line per seed link.
  - Any other platform gives the map's drawing of it: its outline, closed (first point = last), or its line where the
    map draws it as a line. This covers platforms closed by gates, platforms with no walked way on them, and platforms
    of a station no walk reached.
  - Platforms the map draws as multipolygon relations, which the mark does not read, are given as drawn too.
- **Who has it:** only train stations. Light rail platforms belong to no station, and stops and wharves have none.
- **For the price:** take the nearest point of any of the station's lines (shapely `MultiLineString(platforms).distance`).
  A closed outline measures to its edge, so a door inside the outline measures to the edge, not 0.
- **Readers:** the page (`people.ts`) reads only `id` and `nodes`, so the key changes nothing there. M's `loads.py` (at
  6b37070 in M's worktree) already reads the field by this name, but takes its points as `[lon, lat]`: see "For the
  orchestrator".

### Item 3: the doors on fragments

For each door, `n27/box27.py` rebuilt the network for a box around it, as `paths.py tiles` builds it, and listed the
door's piece and every link of another piece within 40 m. Then `n27/share27.py` and `n27/aisle27.py` read the map's ways
at the piece's ends.

| station | doors cut off (city12) | why | done |
|---|---|---|---|
| Dandenong | 3 of 6 | On the map, the footbridge's south approach reaches the street only by the Park & Ride's parking aisle. | joined along 42.7 m of the aisle |
| Flemington Racecourse | 1 of 2 | On the map, Platform 2's footway reaches the network only by a driveway (through a gate) and a bus aisle. | joined along 36.6 m of them |
| Box Hill | 1 of 1 | The corridors gap: the way to the street runs through corridors inside the shopping centre. | nothing; the corridors are missing |
| Hurstville | 2 of 6 | The corridors gap: the doors stand on the concourse's corridors. | nothing; the corridors are missing |
| Banksia | 1 of 4 | The map lacks about 20 m of way between a footway stub and the sidewalk. | nothing; the map lacks the way |

- **Dandenong** (3 of 6 doors cut off): joined.
  - The footbridge's south approach is the footways w32806552, w32806589, w1415084442, w32806570 and w1489314203 to
    w1489314207, and the steps w32806564.
  - On the map, it reaches the street only by the Park & Ride's parking aisle (w32806447, `service=parking_aisle`). The
    footways' nodes n9402033723, n9402029591 and n369679317 lie on that aisle, whose ends meet the service ways
    w32806463 and w1019380721.
  - The bake walks no parking aisle, so the approach was a piece of its own.
  - `aisle_up` lays 42.7 m of w32806447, from the approach to the service way.
- **Flemington Racecourse** (1 of 2 doors cut off): joined.
  - Platform 2's footway (w1505435463) runs from the platform's outline to the forecourt.
  - On the map it reaches the network only by driveway w1090140258 (`service=driveway`, no access tag). That driveway
    passes a gate (n9985459198, `barrier=gate`, no access tag) on the outline of a private car park, and then meets bus
    aisle w1421307129 (`service=parking_aisle`, `psv=yes`). The aisle meets walked footways.
  - The forecourt itself (the pedestrian area w1090140350) touches nothing walked but footway w1090140352 and the
    platform's footway, so it got no line down its middle.
  - `aisle_up` lays 36.6 m: along the driveway, through the gate, and along the aisle to the footway it meets.
  - The bake walks mapped ways through gates (a gate with no access tag says nothing against walking), so this follows
    the bake's usual reading. Flemington Racecourse is an event-day station, and I have not checked whether that gate
    stands open on race days. Your call whether that matters.
- **Box Hill** (its only door, 1 of 1): not joined. The corridors gap.
  - The door is the map's entrance n8317160002, 43 m from the station's point.
  - Its piece (escalators and steps) reaches Market Street only through `highway=corridor` ways inside the shopping
    centre (the first is w894767008). The bake has no corridors.
  - **Missing: the corridors.** The map has them; the bake leaves the class out.
- **Hurstville** (2 of 6 doors cut off): not joined. The corridors gap.
  - The two doors stand on the map's entrances n9750738215 and n9750738140, which are indoor at level 1, on the
    concourse's corridors.
  - Their piece is two connectors and two indoor flights of steps, marked paid.
  - **Missing: the corridors.**
- **Banksia** (1 of 4 doors cut off): not joined. The map lacks the way.
  - Footway w743621918 is a 4 m stub. It runs from the station building's outline to a free end; the map's entrance
    n6620600094 is joined to it.
  - The piece's nearest point is 19.6 m from the main piece (the sidewalk w743621904). That is past the 18 m across
    which the bake joins a cut-off piece.
  - **Missing: about 20 m of footway between the stub's end and the sidewalk.**
- **One more, at Tempe:** the same rule joined a two-link piece off the main piece by Tempe Station. The piece holds the
  node the bake makes for the map's station point, "Tempe" (n1886255325), marked `station`. It is joined along 64.6 m of
  parking aisle w182451761 (`bicycle=yes`). Tempe's four listed doors were on the main piece before and are unchanged.

### Item 4: the four stations' unlisted entrances (looked, not mended)

`n27/look27.py` walked the map's ways (any highway way, both directions) from each of the map's entrance nodes to its
station's listed doors in city12.

- **Wynyard, the three MetCentre entrances** (n11524338693, n11524323766, n11524323764):
  - Each stands at the end of its own two-node footway (w1240388846, w1240388844, w1240388843). The other end of each
    is on a sidewalk (w1113583123 or w1113583125).
  - **No listed door stands at the street end of those ways.**
  - The nearest listed doors are 115, 108 and 147 m along the sidewalks and crossings.
- **Southern Cross, the two Bourke Street Footbridge entrances** (n2442297413, n2442297416): **yes.**
  - Both stand on the footbridge itself (w1487848650, a path on a boardwalk at level 1).
  - The west end of that same way (n2442297398) carries a listed door (node 1087145958), 97 m from n2442297413.
  - Its east end runs on along w1487848649 and down steps to another listed door (node 1063410082), 103 m from
    n2442297416.
- **Melbourne Central, the Swanston Street entrance** (n13313520958):
  - It stands at the end of its own footway, "Entrance/Exit 1 - Swanston Street" (w1453780430). The other end is on a
    sidewalk (w700004281).
  - **No listed door stands at that street end.** The nearest is 93 m along the sidewalks and a crossing (node 397407134).
- **Parramatta, Exit 3: Westfield Mall** (n9198884806): **yes, but through a corridor.**
  - The exit lies on corridor w996212683 (indoor, level -1), which meets the West Concourse (w665699501) at n9198884799.
  - The concourse's other end meets an escalator (w914294150, steps with conveying=yes) up to n6231217350, where a listed
    door stands (node 1471160029), 95 m along.
  - So a listed door stands at the street end of the concourse the exit opens off, but the exit's own way is a corridor,
    which the bake does not walk.

### city13 against city12, link by link

`n27/cmp27.py` read every p tile of both bakes by id, and both stations.json files.

| | Sydney | Melbourne |
|---|---|---|
| p tiles | 4,364 | 3,769 |
| the same byte for byte | 4,363 | 3,767 |
| links | 2,328,137 → 2,328,138 | 3,880,846 → 3,880,850 |
| links only in city12 | 0 | 2 (91 m): the two footway links item 3's joins cut |
| links only in city13 | 1 (65 m): Tempe's run, along parking aisle w182451761 | 6 (170 m): the two runs (42.7 and 36.6 m) and the four pieces of the cut links |
| matched links with any field changed (node marks included) | 0 | 0 |
| stations.json entries whose nodes change | 5 | 1 |
| stations with `platforms` | 200 of 200 | 215 of 215 |
| platform lines (points) | 1,215 (8,430) | 669 (7,980) |
| stations.json, bytes | 21,957 → 181,184 | 68,746 → 210,610 |
| station doors off the main piece | 3 at 2 stations → 3 at 2 (Banksia 1, Hurstville 2) | 5 at 3 stations → 1 (Box Hill's) |

- **The new links:**
  - Each run is one walking link: kind `street`, mapped (2), not ridden, not paid, no node marks of its own except where
    it meets a station's node.
  - Flemington's run starts at the node where it cuts the platform's footway, and that node now carries the station's
    mark, since Flemington's entry lists it.
  - Dandenong's door nodes are unchanged; the station's mark stays on the end of the link the run cuts.
- **Nothing else moved.** No link changes kind, walking, riding, `paid`, its covered bit or its node marks.
  - The doors that left lists (Gadigal's seven, and one each at Wynyard, Martin Place, Olympic Park and Westmead) keep
    their marks. The network marks the map's entrances itself, and Gadigal's seven are on Town Hall's and Museum's lists.
- **Melbourne's two cut links take new ids, as any new cut renumbers a line's pieces.** That is 2 links; anything keyed
  by link id (M's caches, counters matched to links) must match them again.

### For the orchestrator

- **city13 is ready:** Sydney d7dee65e03 and Melbourne 26c93b1079, in `web/public/<city>/city13`. It is not packed,
  pinned or pushed.
- **For M, the field:** `"platforms"`, a list of lines of `[east, north]` in the bake's metres (`net.nx`, `net.ny`), to
  0.1 m.
  - M's loads.py at 6b37070 names the field `PLATFORMS_FIELD = 'platforms'` but reads each point as `[lon, lat]` and
    projects it in `platform_shape`. **With city13 it must take the points as they are.**
  - An outline is closed (first point = last), and `platform_shape` makes a polygon of a closed list of four or more
    points. A door inside a platform's outline then prices at 0 m, which is M's call.
- **Your calls:**
  - **The Hunter Street tunnels:** Wynyard and Martin Place each lose the tunnel entrance S lists toward Hunter Street,
    because the map gives it to the Hunter Street stop area alone. If those tunnels are walkable today, the map's stop
    areas are what says otherwise; the rule itself is as you set it.
  - **Museum's two doors** stand nearer Gadigal's platforms than Museum's. The map gives them to Museum, so the rule
    keeps them there. If M prices doors from platforms, Museum's riders leaving by them walk 81.7 and 113.9 m to their
    own platforms.
  - **Flemington Racecourse's join** goes through a gate (no access tag) on the outline of a private car park, as the
    bake reads any mapped way. Whether that gate is open on race days I have not checked.
  - **The corridors gap** still leaves Box Hill's only door, and two of Hurstville's six, cut off. Banksia's needs
    about 20 m of way the map lacks.
- **Follow-ups seen, not done:** none beyond the corridors, which stay recorded as a known gap.

### Reproduce

The scratch is in `/private/tmp/claude-501/s/061021500201/scratchpad/n27/`.

- **The bake:** `n27/bake13.sh CITY 35bdacb` copies `web/public/<city>/city12` to `city13` (`cp -cR`) and runs
  `nice paths.py tiles n14/state2-<city>.pkl web/public/<city>/city13`. It logs to `n27/bake13-<city>.log`, with the time
  taken and the peak memory.
- **The comparison and the screen:** `.geo/venv/bin/python -I n27/cmp27.py tools/bake web/public/<city>/city12
  web/public/<city>/city13 <city>`. Its output is in `n27/cmp27-<city>.out` and `n27/cmp-<city>.pkl`.
- **Before the bake:**
  - `n27/dry27.py TOOLS CITY_DIR CITY` ran the door rules on city12's tiles (`dry27-<city>.out`, `dry27b-sydney.out`).
  - `n27/box27.py STATE lat,lon,label` rebuilt the network around a door (`box27*-<city>.out`).
  - `n27/aisle27.py` and `n27/share27.py` read the map's ways at a piece's ends.
  - `n27/look27.py TOOLS CITY_DIR CITY STATION node...` walked item 4's entrances (`look-<station>.out`).
  - `n27/near27.py` lists the links by a point in a baked city.
- **The tests:** `.geo/venv/bin/python -m unittest discover -s tools/bake/tests` runs 401 tests, 17 of them new in
  `test_stop_areas.py`. All pass at 35bdacb.

## 11 December 2026, round 28: city14 baked: platforms as the map draws them, the stop areas' own platforms and entrances, entrances not open dropped

Asked (the orchestrator, decided in the plan at 7e36dd7, from M's reading of city13's platforms in d899c1c):

1. A platform's line is the map's drawing of it, its outline (closed) or its line, whether the mark leaves it open or
   closes it. The walked ways on it stand in only where the map draws neither.
2. Find why Flinders Street's Platform 14 (w292444942) and Martin Place's metro platform 3 (w1243180119) dropped out,
   mend the cause, and list every train or metro platform a listed station's stop area holds. Report how many stations
   gain or lose a platform line, in both cities.
3. A station's doors also include its own stop area's open entrances that S's list lacks, taken at the node where the
   entrance's way meets the walking network if the entrance node is not on it (Wynyard's MetCentre, Melbourne Central's
   Swanston Street, Martin Place's metro entrances; not Parramatta's Westfield exit, which is on a corridor). List every
   door added.
4. An entrance tagged under construction, disused or proposed is no door, whoever's list it is on. List what it removes.

Then bake city14 (city13 with 1 to 4), compare it with city13 by id on every tile, and keep the field's name and form.
Also settled by the orchestrator: Museum's two doors stay with Museum; Flemington Racecourse's join through the gate
stands; the Hunter Street tunnels are rightly gone.

The code is 84067c7 and a339d4f. city14 was baked in both cities from the same state as city13 (`n14/state2-<city>.pkl`),
under nice, beside M's measure:

| city | city13 | city14 | baked at | time | peak memory |
|---|---|---|---|---|---|
| Sydney | d7dee65e03 | 82dc5813c1 | a339d4f | 30 min 31 s | 11.6 GB |
| Melbourne | 26c93b1079 | 9524d42afd | 84067c7 | 48 min 17 s | 18.7 GB |

- **Melbourne's city14 is also a339d4f's.** a339d4f changes only which entrances `area_doors` may add.
  - Run on Melbourne's city13 tiles, the stations step at 84067c7 and at a339d4f writes a byte-identical stations.json
    and the same report.
  - All nine Melbourne entrances it considers are tagged as station entrances.
- **Sydney's first city14, baked at 84067c7 (282f8ce43a), was thrown away.** It had added Macarthur's two lifts, and five
  doors from six bare door nodes (see the code below).
- city14 is in `web/public/<city>/city14`, which is not committed. Nothing was packed, pinned, pushed or merged.
- The scratch is in `/private/tmp/claude-501/s/061021500201/scratchpad/n28/`.
- 412 tests pass (401 before, 11 new in `tools/bake/tests/test_stop_areas.py`).

### In short

- **The field is unchanged in name and form:** `"platforms"`, a list of lines `[[east, north], ...]` in the bake's metres,
  to 0.1 m.
- **What changed is what the lines are (item 1).**
  - Every line is now a platform as the map draws it: a closed outline (first point repeated last) or a drawn line.
  - No line is a walked way any more.
  - Lines go from 1,215 to 424 in Sydney and from 669 to 497 in Melbourne. stations.json is 188 KB in Sydney (181 KB in
    city13) and 216 KB in Melbourne (211 KB).
  - **M's `platform_shape` polygonizes closed lines, so a door inside a platform's outline now prices at 0 m.** Many
    more lines are closed rings now.
- **The two missing platforms (item 2):**
  - **Platform 14 (w292444942)** was named for Melbourne's Town Hall. That is the Metro Tunnel station, which S does not
    list. Its `railway=station` point lies 87 m from the platform's middle, against Flinders Street's 140 m. The
    platform had no station of S, so it went nowhere.
    - It now goes to Flinders Street, because Flinders Street's own stop area (r5823718) holds it.
    - Its outline is Flinders Street's fourth line.
  - **Martin Place's platform 3 (w1243180119)** was open in the paid mark.
    - city13 therefore gave the three walked ways its walk seeded (12.6, 16.2 and 16.1 m long). They cross its edge
      and none lies inside it.
    - Platform 4 had no walked way on it, so city13 gave its outline.
    - Now all three of Martin Place's platforms are its outlines: 3, 4, and 1;2.
- **The stop areas' platforms (item 2):**
  - Every train or metro platform a listed station's own stop area holds is in the field: 380 in 186 stations in
    Sydney, and 299 in 127 stations in Melbourne.
  - The full list, one line each, is in the notes folder: `network-N-round28-platforms.md`.
- **How many stations gain or lose a platform:**
  - Sydney: 92 stations' lines change.
    - 2 gain a platform no old line lay within: Martin Place's platform 3, and Macarthur, whose two outlines replace
      walked ways that lay off them.
    - 2 lose drawn platforms: Wynyard loses 2 and Olympic Park 4. These are Metro West's, held by the stop areas
      "Hunter Street" (w1234194302, w1241836635) and "Sydney Olympic Park Metro" (w1241836624, w1241836625,
      w1286801564, w1286801565). S lists no station for either area, so they are now no station's. city13 had given
      them by name to the nearest station.
  - Melbourne: 47 stations' lines change.
    - 4 gain a platform: Flinders Street's Platform 14, and 1 or 2 each at Hampton, Cobblebank and Tarneit, where
      drawn lines replace walked ways that lay more than 3 m off them.
    - None loses a drawn platform.
  - Apart from Wynyard's and Olympic Park's drawings, the old lines that no new drawing holds are walked ways: 26
    lines at 16 stations in Sydney, and 24 at 14 in Melbourne. Every train station still has platforms: 200 of 200 in
    Sydney and 215 of 215 in Melbourne.
- **Doors added (item 3):** 20 nodes at 11 Sydney stations, and 5 at 2 Melbourne stations. All are listed below.
  - They include Wynyard's three MetCentre entrances, Melbourne Central's Swanston Street entrance, and Martin Place's
    "Hunter Street" (both) and "Castlereagh Street South".
  - Martin Place's "Elizabath Street South" was on its list already, as node 466087977.
- **Entrances not open (item 4): it removes nothing that round 27 had not removed already.**
  - The only not-open entrances on S's lists are Metro West's "Hunter Street-Martin Place Tunnel" (n14244763943),
    "Hunter Street-Wynyard Tunnel" (n14244763945) and Sydney Olympic Park Metro's n14244846343. city13 had already
    left them out, because the map's stop areas give them to stations S does not list. Now this rule leaves them out
    first.
  - No other door within 3.5 m of a not-open entrance was on any list.
- **city14 against city13: nothing moved but the doors' lists and the platforms field.**
  - Sydney: all 4,364 p tiles are the same byte for byte. Each added door stands on a node the network already marks
    as a station's entrance.
  - Melbourne: 3,767 of 3,769 are the same. The other two hold three link ends newly marked `station`, all at one
    node: 1486614007, Southern Cross's added door, 15.8 m along the footbridge from the entrance n2442297413. Every
    other added door stands on a node already marked.
  - No link is added or removed in either city, and no matched link changes any field but those three marks.
- **The screen, rerun:**
  - No node is on two stations' lists in either city.
  - Melbourne has no door nearer another station's platforms than its own.
  - Sydney has three: Museum's two (as decided, they stay with Museum), and **one new one: North Sydney's added
    "Greenwood Plaza" entrance** (n11505699517, node 2004528286).
    - It lies 244.8 m from North Sydney's platforms and 211.3 m from Victoria Cross's.
    - The map's stop area "North Sydney Train Station" (r7387676) holds it, so the rule gives it to North Sydney. It
      stands on the "Greenwood Plaza Walkway" steps (w1238554968).
    - This is yours to look at.

### What the code does (84067c7, a339d4f)

Two new switches, both on: `AREA_DOORS` and `DEAD_DOORS`. `PLATFORM_LINES` changes what it writes, not its field.

- **`PLATFORM_LINES`: each platform is the map's drawing of it.**
  - `platform_lines` now writes each platform's points as drawn: a closed outline (the first point repeated last), or
    the line where the map draws a line. The paid mark's open or closed verdict no longer matters.
  - The walked ways on a platform stand in only where there is no drawing. `paid_sides` and `relation_platforms` give
    every platform its drawing, so in practice this never happens.
  - **A platform's station is now decided by its stop area first.**
    - `stop_areas` also reads each area's members in the role `platform` (ways and multipolygons).
    - `relation_platforms` reads their drawings in the same pass over the map.
    - A platform that a stop area holds belongs to that area's station, or to none if S lists no station for the area.
    - Any other platform is decided by name as before: it goes to the station named for the nearest named
      `railway=station` within PAID_OUT.
  - A station's own stop areas also add the train and metro platforms that the mark does not read (`is_rail_platform`:
    `railway=platform`, or `public_transport=platform` with `train` or `subway=yes`; not light rail's, a tram's or a bus's).
  - A platform is written once per station, keyed by its way or relation. Each part of a multipolygon's outline is a line.
  - An area of platforms alone, with no open entrance, is placed at the middle of its platforms to find its station
    (`area_owners`, as before: name agreement within 800 m).
- **`AREA_DOORS`: a station's own stop area's entrances that S's list lacks become doors (`area_doors`).**
  - S's list lacks an entrance when none of the station's listed entrances lies within 10 m of it (`AREA_LACK`).
  - Each such entrance becomes a door at the walking node within 3.5 m of it. Failing that, the door goes where the
    entrance's way meets the walking network, at the nearest walking node along the map's ways (`door_along`, any
    `highway` way but a corridor, within 100 m, `AREA_WALK`).
  - It is never a node that a paid side cuts off.
  - **Only an entrance the map makes a station's is added (a339d4f):**
    - It must be tagged `railway=subway_entrance` or `train_station_entrance`, or be held in the role `entrance`,
      `subway_entrance` or `train_station_entrance`.
    - The first Sydney bake at 84067c7 had added two lifts at Macarthur ("Lift 2 Concourse To Platform 3",
      `highway=elevator`, `indoor=yes`, `entrance=yes`, with an empty role). It also added five doors from six bare
      `door=yes entrance=yes` nodes with empty roles at Miranda, Kings Cross (two nodes, one walking node), Yagoona and
      Edgecliff. a339d4f leaves all of these out.
  - **An entrance on a corridor alone is not added.** This is Parramatta's Westfield Mall exit, which the orchestrator
    left out. In Melbourne the same rule leaves out three more: Melbourne Central's "Elizabeth Street" and "Shopping Centre",
    and Parliament's "Lonsdale St".
- **`DEAD_DOORS`: an entrance the map tags as not open is no door (`entrance_dead`), whoever's list it is on.**
  - An entrance is not open if it carries one of these tags:
    - `railway=construction` (or disused, proposed, abandoned, ...) together with that key naming an entrance
      (`proposed=subway_entrance`) or `entrance=*`. A proposed station's or stop position's node is not an entrance.
    - A lifecycle-prefixed key on `entrance` (`disused:entrance=*`).
    - A lifecycle-prefixed key whose value names an entrance (`construction:railway=subway_entrance`).
  - **Gadigal's two entrances are kept on purpose.** They carry `railway=subway_entrance` and also
    `construction:railway=subway_entrance`. Where the live key carries the same value, the node is built and the prefix
    is left over (Gadigal has been open since 2024).
  - `place_stations` leaves out an S entrance within 1 m of a not-open entrance, and takes no node within 3.5 m of one.

### Item 3: every door added

Each door stands at the entrance's own node unless a distance is given. The names are the map's.

| city | station | entrance | its name | node added |
|---|---|---|---|---|
| Sydney | Martin Place | n11553917357 | Hunter Street | 484651037 |
| Sydney | Martin Place | n11553917358 | Hunter Street | 1275921255 |
| Sydney | Martin Place | n11553918375 | Castlereagh Street South | 606570409 |
| Sydney | Barangaroo | n11445399049 | Hickson Road | 916982723 |
| Sydney | Central | n4027062064 | Exit 2: Eddy Ave | 537554147 |
| Sydney | Town Hall | n3093498722 | Town Hall (ref 2) | 1388084949 |
| Sydney | Town Hall | n9789296201 | (ref 1, level -1) | 248705504 |
| Sydney | Wynyard | n11524323764 | MetCentre | 184140554 |
| Sydney | Wynyard | n11524323766 | MetCentre | 87356782 |
| Sydney | Wynyard | n11524338693 | MetCentre | 379210223 |
| Sydney | Kings Cross | n1499194252 | Darlinghurst Road | 135982286 |
| Sydney | Domestic Airport | n9383629247 | Parking (P1) | 782127235 |
| Sydney | Domestic Airport | n10167839175 | Terminal 3 | 373736309 |
| Sydney | North Sydney | n4905373669 | (none) | 1698374806 |
| Sydney | North Sydney | n11505699517 | Greenwood Plaza | 2004528286 |
| Sydney | Victoria Cross | n11581307556 | Miller Street North Entrance | 1766974314 |
| Sydney | Victoria Cross | n11581307557 | Miller St (South) entrance | 1518073863 |
| Sydney | Victoria Cross | n11585723223 | Dension St Entrance | 809481006 |
| Sydney | Parramatta | n11556227676 | Exit 4: Darcy Street | 1783762921 |
| Sydney | Tallawong | n7624885513 | (none) | 383249322 |
| Melbourne | Melbourne Central | n13313520958 | Swanston Street | 998939529 |
| Melbourne | Southern Cross | n2442297413 | Bourke Street Footbridge | 1486614007, 15.8 m along |
| Melbourne | Southern Cross | n2442297416 | Bourke Street Footbridge | 549300650 |
| Melbourne | Southern Cross | n13333698715 | Collins Street | 1470756514 |
| Melbourne | Southern Cross | n13333698716 | Spencer Street | 1919042697 |

- **Town Hall's node 248705504 is one that round 27 took from Gadigal.** The map gives it to Town Hall's stop area, so
  it now stands on Town Hall's list.
- **Entrances the stations' own areas hold whose node was on the list already:** 20 in Sydney and 1 in Melbourne
  (Parliament's "Macarthur St").
- **Not added, because on a corridor alone:**
  - Parramatta's "Exit 3: Westfield Mall" (n9198884806, as you decided);
  - Melbourne Central's "Elizabeth Street" (n13315573116) and "Shopping Centre" (n13315573117);
  - Parliament's "Lonsdale St" (n13189601113).
  - Elizabeth Street and Lonsdale St are named for streets, so they may be street entrances that the map draws only
    on corridors: the corridors gap again.
- **Not added, because `entrance=*` alone with no entrance's role (a339d4f):**
  - Macarthur's two lifts: n4698228586 "Lift 2 Concourse To Platform 3" and n6147013733 "Lift 1 Concourse To Platfom 1/2"
    (the map's spelling), both `highway=elevator`.
  - Six bare `door=yes entrance=yes` nodes: Miranda's n9797433697 and n9797433702; Kings Cross's n9840030267 and
    n9840030268; Yagoona's n9849106961; and Edgecliff's n9784546406.

### Item 4: the entrances not open

- **Sydney: 17 entrances not open.**
  - Hunter Street's nine (n10769919179, n14244763939 to n14244763946), `construction:railway=subway_entrance`, the
    two "Tunnel" ones among them;
  - Sydney Olympic Park Metro's two (n14244846343 and n14244846344), the same tag;
  - n5994772058, `was:railway=subway_entrance` (its note says demolition started in June 2024);
  - five `razed:entrance=main` nodes, n8914982744 to n8914982748.
  - S lists three of them (the two tunnels and n14244846343). All three were already out of city13's lists, so no
    entry changes.
- **Melbourne: 3 entrances not open.**
  - Two `railway=proposed` + `proposed=subway_entrance` nodes, n4786024509 and n4786024510;
  - n11129026588, which carries `disused:entrance=yes` with `entrance=main`;
  - S lists none of them, and no listed door lies within 3.5 m of one.
- **Gadigal's two entrances are not counted as not open.** They carry both `railway=subway_entrance` and
  `construction:railway=subway_entrance`. Reading them as not open would leave Gadigal without its own stop area's
  doors. Say if you want them read the other way.

### For the orchestrator

- **North Sydney's "Greenwood Plaza" entrance** is the one door the screen flags that is not Museum's: 244.8 m from its
  own platforms, 211.3 m from Victoria Cross's. The map puts it in North Sydney's stop area. Keep it there, or give it
  to Victoria Cross?
- **Corridor-only entrances.** Melbourne Central's "Elizabeth Street" and Parliament's "Lonsdale St" are left out under
  the rule you set for Parramatta's Westfield exit. If the corridors are to be walked, they would come in with them.
- **`entrance=*` alone.** The six bare doors at Miranda, Kings Cross, Yagoona and Edgecliff may be street doors the map
  gives no entrance role. The narrowed rule leaves them out; say if any should come in.
- **Areas of stations S does not list.** Their platforms are now no station's.
  - Sydney: Richmond, Cowan, Menangle, Menangle Park, Mount Victoria, the Metro West stations (Hunter Street, Pyrmont,
    The Bays, Sydney Olympic Park) and the Western Sydney Airport line's five.
  - Melbourne: Officer, Sunbury, West Tarneit and the Metro Tunnel's five.
  - Among drawn platforms, only Metro West's (at Wynyard and Olympic Park) had gone to a listed station before.

### For M

- The field's name and form are unchanged.
- Closed rings are now the rule, not the exception. Your `platform_shape` reads a closed list as a polygon, so every
  door inside a platform's outline prices at 0 m. Central's Elizabeth Street stairs, which you measured 13 m from a
  platform's edge against 43 m from city13's lines, now measure to Platforms 24 & 25's and 26 & 27's outlines.

### Reproduce

- Bake: `$SP/n28/bake14.sh <city> <commit>`, with city13 copied to city14, then `paths.py tiles` from `n14/state2-<city>.pkl`.
- Compare: `CITY=<city> .geo/venv/bin/python -I $SP/n28/cmp28.py tools/bake web/public/<city>/city13 web/public/<city>/city14 <city>`
  (outputs `cmp28-<city>.out`).
- The platform list: `$SP/n28/list28.py`.
- The stations step alone, on a baked city's tiles: `$SP/n28/dry28.py`.
- The Melbourne check of the two commits: `dry-melbourne-84` and `dry-melbourne-a3`.
- `$SP` is `/private/tmp/claude-501/s/061021500201/scratchpad`.

### Round 28, after: the stop areas of stations S does not list (plan 9748641)

The orchestrator settled the four questions: North Sydney keeps "Greenwood Plaza"; corridor-only entrances and bare
doors with no entrance role stay out; Gadigal's two entrances read as open. It then asked whether each stop area that no
station on S's list owns lies beyond the bake's edge, or inside it and missing from S's list. Metro West, the Western
Sydney Airport line and the Metro Tunnel are left out. Nothing was baked for this.

The bake's edge is the box in `shared/cities/<city>.json` (`geo.py`'s W, S, E, N). S keeps a station only if its point
lies inside the same box (`in_box` in `tools/movement/stops.py`). Distances are from the map's `railway=station` node,
or, where the map gives the station no such node, from the middle of its stop area's platforms.

| city | stop area | where | beyond the edge |
|---|---|---|---|
| Sydney | Richmond (r7014196) | station node n26621575 | 129 m north |
| Sydney | Cowan (r9820551) | its platforms' middle | about 750 m north |
| Sydney | Menangle Park (r12621149) | station node n792201303 | 407 m south |
| Sydney | Menangle (r17100777) | station node n634102924 | 2.8 km south |
| Sydney | Mount Victoria (r16759677) | station node n1886255313 | 1.4 km north and 1.2 km west |
| Melbourne | Officer (r14097973) | its platforms' middle | about 1.0 km east |
| Melbourne | Sunbury (r18179792) | station node n5139485727 | 96 m north |
| Melbourne | West Tarneit (r20232084) | station node n13569235448 | inside, about 5.5 km from the west edge |

- **Seven lie beyond the edge.** Richmond and Sunbury are near misses, about 100 m out. S's points for them were not
  read here (S's work files are not in this worktree), but S drops a station only for lying outside the box, so its
  points must lie outside too.
- **West Tarneit is open and inside the bake, and S's Melbourne list lacks it.**
  - It opened on 13 September 2026 on V/Line's Geelong line, between Tarneit and Wyndham Vale (Big Build's project
    page, bigbuild.vic.gov.au/projects/tarneit-west).
  - The map draws it as a working station: `railway=station`, operator V/Line, two platforms with realtime departure
    boards, stop positions and a stop area.
  - The list it is missing from is S's Melbourne station list, `shared/movement/melbourne/stations.json`. `mel_build`
    takes its stations from the Department of Transport and Planning's Train Service Passenger Counts for 2024-25, which
    end in June 2025, before the station opened. The December 2026 timetable S reads for trams and buses is not where
    the train stations come from.
  - In city14 its two platforms are no station's, and it has no doors. Mending the list is S's.
- No open station inside the bake is missing from Sydney's list among these five.

### Round 28, after: which feed each platform line serves (a question; nothing baked)

On bake26, Martin Place's riders were priced from all three of its platform lines, so the metro's entrances took 89% of
its walks. The orchestrator decided that a rider is priced from the platforms of the line it rides, and from all of them
where the platforms cannot be told apart. The question: does the map tell each platform line in stations.json apart by
line or mode, at every station S gives two or more feeds?

There are 21 such stations, with 111 lines in city14:
- Sydney, 6: Bankstown, Central, Chatswood, Epping, Martin Place and Sydenham, each with `tfnsw-trains` and
  `tfnsw-metro`.
- Melbourne, 15, each with `tv-gtfsr-vline` and `tv-gtfsr-metro-train`.

Each line was matched to the map's platform it draws; all 111 lie within 0.07 m of one. Four sources were read for each:
- **(a) the platform's own tags:** in Sydney, `subway=yes` or `train=yes`; in Melbourne, `operator` and `network`. No
  listed platform carries `route_ref`.
- **(b) the route relations that hold the platform.**
- **(c) the stop positions numbered as the platform,** and the routes that hold them. A stop position counts if its
  `local_ref` (or a short `ref`) is one of the platform's numbers and it lies within 30 m.
- **(d) the tracks beside it,** within 3 m. These take no account of level.

The rule: a line takes the feeds of the routes in (b) and (c). Services of neither feed are left out: Journey Beyond,
Vintage Rail, the XPT, the Overland and trams. Where the routes are silent, the line takes its own tags (a); where
those are silent too, the tracks (d). Where (b) and (c) both name feeds (51 lines), they never disagree.

#### Sydney: the stop positions tell every line apart

The platforms themselves hold almost no routes; only Central's 1 and 12 are in intercity routes. The stop positions
numbered as each platform carry the mode, `subway=yes` or `train=yes`. Route relations hold them: `route=subway`
(Sydney Metro, M1), or `route=train` (Sydney Trains T1 to T9, or NSW TrainLink). That decides all 38 lines: 27 trains
only, 9 metro only, and 2 both.

| station | trains | metro |
|---|---|---|
| Bankstown | Platform 1 (w442149251), Platform 2 (w442149252) | 3 (w1283580001), 4 (w1054191499) |
| Central | Platforms 1 to 14, one line each; 16 & 17, 18 & 19, 20 & 21, 22 & 23 (r6015388 to r6015391); 24 & 25 (w132688026): 19 lines | 26 & 27 (w1247517846) |
| Chatswood | both lines | both lines |
| Epping | Platform 1/2 (w273204526), Platform 3 (w307855229) | Platform 5 (r15340152), Platform 6 (r15340153) |
| Martin Place | 1;2 (w1509660587) | 3 (w1243180119), 4 (w1243180118) |
| Sydenham | 3 (w172324381), 4;5 (w47415711), 6 (w327071005) | 1 (w327071006), 2 (w327071007) |

- **Own tags alone would mislead.** Epping's 5 and 6 are tagged `train=yes`, but their stop positions are M1's and
  they lie at level -2. Ten lines carry no mode at all: Bankstown 1 and 2, Central 16 to 25, and Sydenham 1, 4;5 and 6.
- **The tracks are no guide underground.** In plan, Martin Place's metro platforms (level -5) lie within 3 m of the
  Eastern Suburbs tracks, and Epping's (level -2) within 3 m of the Main North's.
- **Chatswood: the map draws each island as one outline, with a trains face and a metro face.**
  - On "Platforms 1 & 2" (r6613542), stop 1 is the trains' (T1, T9, Central Coast) and stop 2 is M1's.
  - On "Platforms 3 & 4" (r6613543), stop 4 is the trains' and stop 3 is M1's.
  - So each line serves both feeds, and pricing by line leaves Chatswood as it is.
  - The faces can be told apart by the track beside each: `railway=subway` on one side, `railway=rail` on the other,
    each with its stop position. Using that would mean splitting an outline into faces in the field, a change of form.

#### Melbourne: the route relations tell most lines apart

The platforms themselves sit in route relations: `PTV - Metropolitan Trains`, against `PTV - Regional Trains` or
`V/Line`. Routes hold 65 of the 73 lines, and the stop positions agree on every one of the 50 lines where both are read.
Of the other eight:
- **Own tags decide 7.** Broadmeadows 3, Essendon 1, Flinders Street 12 and 13, Southern Cross "3A, 3B, 4A & 4B" and
  "8S", and Werribee 3.
- **The tracks alone decide 1:** Flinders Street's "Platform 14" (w292444942). Its `local_ref=1` and
  `gtfs:stop_id=11212` copy Platform 1's.

| station | V/Line only | both | metro only |
|---|---|---|---|
| Berwick | | Platforms 1 & 2 (one island, one line) | |
| Broadmeadows | 3 (own tags; its stop position is the XPT's) | 1, 2 | |
| Caulfield | | 3, 4 | 1, 2 |
| Clayton | | Platforms 1 & 2 (one line) | |
| Craigieburn | | 1, 2 | |
| Dandenong | | Platforms 1 & 2, 3 | |
| Essendon | | 1 (own tags), 2, 3 | |
| Flinders Street | | 7, 10 | 1, 2, 3, 4, 5, 6, 8, 9, 12 and 13 (own tags), 14 (tracks) |
| Footscray | 3, 4 | | 1, 2, 5, 6 |
| North Melbourne | | 3, 4 | 1, 2, 5, 6 |
| Richmond | 5, 6 | | 1, 2, 3, 4, 7, 8, 9, 10 |
| Southern Cross | "1, 2A & 2B", "5A, 5B, 6A & 6B", "15A, 15B, 16A & 16B", "3A, 3B, 4A & 4B" and "8S" (own tags) | "7A, 7B, 8A & 8B" | 9, 10, 11, 12, 13, 14 |
| Sunshine | 3, 4 | | 1, 2 |
| Watergardens | none | | 1, 2, 3 |
| Werribee | none | | 1, 2, 3 (3 by own tags) |

Platforms are named here by their `name` tags. At Flinders Street several `local_ref`s disagree with the names: "Platform
10" has 13, "8" has 9, "3" has 2, and "14" has 1. The routes holding 3, 8 and 10 settle those; no route holds 14.

- **The map tells the two feeds apart at 8 of the 15 stations:** Broadmeadows, Caulfield, Flinders Street,
  Footscray, North Melbourne, Richmond, Southern Cross and Sunshine.
  - At Southern Cross, "7A, 7B, 8A & 8B" is Metro's only through the Flemington Racecourse routes (RCE).
- **At five, every line serves both feeds,** so pricing by line changes nothing: Berwick, Clayton, Craigieburn,
  Dandenong and Essendon.
- **At two, the map ties no line to V/Line:** Watergardens and Werribee. No V/Line route has a stop or platform within
  300 m of either. Under the rule, their V/Line riders stay priced from all lines.
- **Own tags disagree with the routes on 13 lines, and the rule follows the routes:**
  - routes add V/Line to Broadmeadows 1 and 2, Craigieburn 1 and 2, Flinders Street 10, and North Melbourne 3 and 4;
  - routes give V/Line alone to Footscray 3, where the tags say Metro;
  - routes drop V/Line from Caulfield 2 and Sunshine 1 and 2;
  - routes drop Metro from Richmond 5 and 6.

#### Platforms the map leaves ambiguous

- No line is left without a feed in either city.
- **Lines that serve both feeds:**
  - Sydney: Chatswood's two islands.
  - Melbourne: 18 lines, all those of the five stations above and some at five others.
- **Feeds with no platform:** V/Line at Watergardens and Werribee.
- **Weakest ties:** the 7 Melbourne lines decided by own tags, and Flinders Street's "Platform 14" by the tracks.

`gtfs:stop_id` is on 15 of Sydney's 38 lines (Central 1 to 14 and Epping 3) and 32 of Melbourne's 73. At Flinders
Street (12204, 11212) and Richmond (12260), two lines share one id. S's feeds keep no stop ids per feed: Sydney's give
the station id, and Melbourne's two feeds list the same ids. So these tags do not tie a line to a feed as S stands.

Scratch (`$SP/n29/`):
- `ask29.py` reads the map;
- `cls29.py` gives each line its sources, in `cls-<city>.md`;
- `ver29.py` applies the rule, in `ver-<city>.md`.

### Round 28, after: Domestic Airport's doors, and the platforms that serve no rider (plan 8b1464f)

The orchestrator asked two things from the review of bake26: how riders really leave Domestic Airport (read only), and,
for the next city, to drop 23 platform lines that serve no rider. Nothing was baked.

#### Item 1: how riders leave Domestic Airport (read only)

Read from the map, city14's p tiles, and NSW's aerial tiles (z19 and z21 mosaics, `$SP/n30/aerial/`).

| door | node | entrance | M's metres in plan | bake26's share |
|---|---|---|---|---|
| P1 east | 782127235 | n9383629247 "Parking (P1)", the station's stop area (round 28) | 2.9 m | 65.3% |
| P1 west | 1875291387 | TfNSW's list: stairs and a lift | 0 m | 1.9% |
| Terminal 2 | 356949088 | TfNSW's list: a lift, escalators and stairs | 38 m | 16.8% |
| Terminal 3 | 373736309 | n10167839175, the station's stop area (round 28) | 91 m | 16.0% |

**How riders leave.**
- The platforms lie at level -3 (w1110944270, w1110944271). Escalators and stairs from both ends and the middle, and
  two lifts, rise to the concourse at -2.
- From the concourse's west end, escalators (w1110944279, w1110944280) and stairs (w1110944281) rise to a passage at
  -1 (w1110944286). It is 122 m long and runs north and south under the car park and the roads.
- At the passage's south end, stairs and escalators rise into the front of Terminal 2, under its canopy. At the north
  end they rise in two flights, -1 to -0.5 to 0, into the front of Terminal 3.
- A lift (n10167839121, "Lift to Station Concourse") joins -2, -1 and 0. Its way at level 0 (w1441567941) leads to P1
  west.
- P1 east is a stair under a glass roof (w1441567946, tunnel=yes, 12 m) between two white buildings. In the map it
  stops 11.8 m short of the concourse, so no way joins it to the station.

**The P1 doors are places inside the car park, not the street.**
- P1 west is the station's head-house, a small white building (building=train_station, w396647886, 242 m²). It stands
  among the bays of the open-air P1 car park (w1424692650). The car park's own access road runs south of it. A footway
  (w1441567942) leads north to a covered walkway (w366754581, 149 m) along the car park.
- P1 east opens onto the car park's east end. Rideshare bays painted "Uber" lie just east of it, and a zebra crossing
  leads south to the road.

**The station's own passages are on the walking network.** City14's walking links lie along every one of the station's
ways: the platforms, the concourse, the escalators, stairs and lifts, the passage at -1, and the flights to both
terminals. The network is flat (its heights there are 2 to 3 m), so in plan the levels lie on top of one another.

Walks from the platforms in city14:

| door | along the network | along the station's own ways |
|---|---|---|
| P1 west | 11.2 m, by a join the bake laid | 43.3 m, by the lift |
| P1 east | 97.6 m, over the surface by way of P1 west | none: its stair is not joined |
| Terminal 2 | 84.1 m | 84.1 m |
| Terminal 3 | 161.6 m, over the surface | 176.3 m |

The laid join is `-3_-8:476741834`: a path of 9.0 m, mapped=0, from a stub at level -3 (w1111214364) to P1 west's way
at level 0 (w1441567941). It drops three storeys without a stair or lift. An earlier round found that this one join
opens 61 of the paid side's doors here. The joiner let it through because it compares only ground, tunnel and deck (`level()`). Every
tunnel way is one class, whatever the map's `level` tag says.

**Why the car park takes two thirds.** M prices a door by its distance in plan from the platforms. Both P1 doors stand
over or beside the platforms, so they cost almost nothing. The terminals' doors cost 38 m and 91 m in plan, though the walks there
are 84 m and 176 m. The station's passages are on the network; they are unpriced only because the price is a straight
line.

**What I would change.**
1. **Mine, for the next city:** the joiner refuses a laid join between flat ways (no stair, escalator, ramp or lift at
   either end) whose map `level` tags share no level and lie two or more storeys apart. In city14 such joins number:
   - Sydney: 58 in 19 places. Fourteen of the places are stations: Chatswood 10, Town Hall 9, Waterloo 7, Rouse Hill 6,
     Crows Nest 5, Barangaroo 3, Edgecliff 3, Central 2, Kellyville 2, Wynyard 2, Domestic Airport 1, Green Square 1,
     Milsons Point 1, Victoria Cross 1.
   - Melbourne: 12 in 4 places. Southern Cross has 9 and Chatham 2.
   - Another 157 joins in Sydney and 57 in Melbourne join flat ways one storey apart. I would leave those until I have
     looked at them.
   - Each refused join must be screened for pieces it strands, so this needs a bake. It waits for the next city. At
     Domestic Airport it would put P1 west about 43 m from the platforms, by its lift, not 11 m.
2. **M's, or a contract change:** price doors along the network, which holds the station's passages: Terminal 2 84 m,
   Terminal 3 176 m, P1 west 43 m once the join goes. P1 east is then reached only over the surface. Or stations.json
   could carry each door's metres along the network. That is a contract change, for the orchestrator to decide.
3. **Keep both P1 doors.** TfNSW lists P1 west's stairs and lift. P1 east is the map's entrance in the station's stop
   area, and the photograph shows a covered stair. The 11.8 m gap under P1 east is the map's. I would not lay a join
   underground where the photograph cannot see.

Scratch (`$SP/n30/`):
- `dom30.py` reads the map within 450 m;
- `net30.py` reads city14's links within 160 m;
- `air30.py` fetches and draws the aerial tiles;
- `xlev30.py`, `xlev30b.py` and `xlev30c.py` count the joins across levels.

#### Item 2: the platforms that serve no rider (written; waits for the next city)

`STRAY_PLATFORMS` (on) leaves a platform out of stations.json when it serves no station's riders:
- **By its tags (`stray_platform`):**
  - access=no or private;
  - train=no, unless subway=yes;
  - a disused: or abandoned: key, or either word as a value;
  - railway:preserved or tourism, other than no, or usage=tourism.
- **By its drawing (`drawn_long`):** the longest side of the smallest rectangle round its lines is under `STRAY_SHORT`
  (20 m).

`relation_platforms` reads the tags in its pass over the map, from every way and multipolygon relation tagged railway
or public_transport=platform. `platform_lines` judges each platform once it knows the station, so a platform that is no
station's is not counted. The report lists each one left out, with its station and the reason.

`heritage=*` is not read. It lists a structure, and a listed station's platforms serve its riders. Neither city has a
platform so tagged today.

**Dry run on city14.** The station step alone ran on city14's p tiles, with round 28's paid sides (`$SP/n30/dry30.py`).
Exactly the reviewer's 23 lines drop:

| city | station | lines | ways | why |
|---|---|---|---|---|
| Sydney | Macdonaldtown | 18 → 1 | w1442970899, and w1442970902 to w1442970932 by twos (17) | access=private, each 3 m long |
| Sydney | Central | 20 → 19 | r17012476 "Central Station, Platform 14" | access=no |
| Sydney | Campsie | 3 → 2 | w401702029 (an excursion platform, by its note) | access=no |
| Sydney | Wolli Creek | 8 → 7 | w1234769337 | drawn 9 m long |
| Melbourne | Lilydale | 3 → 1 | w1006355697, w1176527716 | train=no |
| Melbourne | Belgrave | 3 → 2 | w37784310 (The Emerald Tourist Railway Board) | tourism=yes |

- No station loses all its platforms.
- No node moves. The same step run with the rule off gives the same nodes for every entry and city14's platform lines
  exactly.
- Both runs differ from city14's stations.json by one node at 9 Sydney and 7 Melbourne entries, with the rule on or
  off. I have not traced it; the rule plays no part.
- Tests: four more in `test_stop_areas.py` (the tags, both reasons and the switch, a station's own stop area). All 415
  of the bake's tests pass.

## 11 December 2026, round 28, after (plan 1c2834d): the one-node differences traced; the storey rule for city15; each door's walk to its platforms measured on city14

Nothing is baked, packed, pinned, pushed or merged, and nothing is written to `web/public`. The scratch is in `$SP/n31/`.

### Item 1: the one-node differences come from the dry run's input, not the step

The dry run gave each city's station step city14's p tiles. Those tiles already carry the marks the step itself made when
city14 was baked. Run on what the bake gave it, the step returns city14's stations.json byte for byte. Neither the step
nor the bake needs a mend.

**Three checks, each city at the commit it was baked from** (Sydney a339d4f, Melbourne 84067c7; `$SP/n31/code-*`):

| check | input to the station step | Sydney | Melbourne |
|---|---|---|---|
| A | the whole p step rebuilt from the state city14 was baked from (`pre31.py`) | stations.json byte-identical to city14's | byte-identical |
| B | city14's tiles, with the marks the step made taken off again (1,124 link ends in Sydney, 1,424 in Melbourne) | every entry as city14 | every entry as city14 |
| C | city14's tiles as they are: the dry run | 9 entries lose one door; 3 more only list theirs in another order | 6 entries lose one door; a tram stop's node changes; 3 only reorder |

- A shows the bake is deterministic. B shows that the marks are the whole difference: the tiles' positions, stored to
  1/16 m, change nothing. C reproduces round 28's nine Sydney entries and seven Melbourne ones.
- STRAY_PLATFORMS and a339d4f play no part. The step on the state before is the bake's own output.

**How a mark moves a door.** An entrance takes the nearest node marked as its kind within 25 m, and only when there is
none takes the nearest node of any walking link (`place_stations`). After the step, every listed node carries a mark. So
on a second run an entrance can find a marked node it could not see the first time: another entrance's door, nearer than
its own. The two entrances then share one node, and the duplicate goes. At Lindfield:
- in the bake, the Pacific Hwy stairs took n1803374596 (marked station before the step, 16.5 m away). Another of its
  entrances took n1088009811, which was unmarked;
- the step then marked n1088009811;
- on the second run the stairs see n1088009811 at 16.3 m, nearer than their own, and take it. Lindfield keeps five
  doors, not six.

Meadowbank, Eastwood, Lidcombe, Canley Vale, Carlton, Campbelltown, Emu Plains and St Marys go the same way in Sydney.
In Melbourne it is Bonbeach, Dandenong, Merinda Park, Pascoe Vale, Ringwood and Williams Landing, and Moreland
Station/Cameron St's tram stop. Each one is in `$SP/n31/why31.py`'s output.

**What follows for city15.** A city baked once gets the step's own output. Running the step again on baked tiles does not
give it back. The `stations` command does exactly that, and its own comment says so ("A mark an earlier placement made
stays ... bake again for a clean slate"). If stations.json is to carry each door's walked metres, compute them in the
bake's own station step, not by the `stations` command on city14. A way to make the command give back its own output:
the step records the marks it makes, and a second run takes them off first, as check B did. It is not written. It would
matter only if a city's stations are placed again without a bake.

### Item 2: the storey rule (`STOREY_JOINS`), written for city15, not baked

The bake lays no join between two mapped paths drawn flat whose map `level` tags share no level and lie `STOREY_APART`
(2) or more storeys apart:
- **Drawn flat:** not steps or a lift way, no conveying, incline or ramp=yes (`storey_of`).
- **Joins it covers:** loose ends in both passes (`loose_joins`), the joiner's beside and cut-off joins (`joiner`), and
  `join_apart`.
- **Joins it leaves alone:** the tunnel climb (`buried_up`) and the aisles (`aisle_up`).
- **When the nearest join is refused:** a loose end takes the nearest line it may join within LOOSE, if there is one
  ("another laid instead" below).
- **The screen:** `storey_screen` runs at the end of the build. For each refusal it finds whether the line it would have
  joined is left on a piece off the main one, how long that piece is, and whether it holds a station's door. It also
  lists the joins laid between mapped paths one storey apart, which are left as they are.
- **The report:** in `report['storeys']`.

**Run on the state city14 was baked from** (`$SP/n31/stor31.py`, the whole p step and the station step, no tile
written):
- **Sydney:** 73 joins refused in 19 places. In 52 another join was laid in its place. Two leave a piece off the main
  one. 199 joins are laid one storey apart, in 58 places.
- **Melbourne:** 11 refused in 3 places, 5 with another join laid in their place. One leaves a piece off the main one.
  77 are laid one storey apart, in 32 places.
- Neither city's stations.json moves a door. Only the platforms STRAY_PLATFORMS drops change: Macdonaldtown, Central,
  Campsie and Wolli Creek in Sydney, Lilydale and Belgrave in Melbourne.
- The bake's tests pass, 421 of them. The six new ones are in `test_storeys.py`.

**The pieces it strands.** None holds a station's door:
- **Sydney:** w1486473527, a footway at level 3 inside a multi-storey car park (w88187806, three levels), 358 m north of
  Cronulla Station. It comes in two pieces, 45 m and 36 m. Its joins were laid by `join_apart` from footways at level 0,
  22 and 23 m away. The map has no stair or lift to it.
- **Melbourne:** w1215912554, a footway at level 3 inside the outline of Victoria Gardens Shopping Centre, 161 m long.
  Its join was laid by `join_apart` from a level-0 way 22 m away. The map has no stair or lift to it.
- Both look like car park decks reached by ramps or stairs the map does not draw. Refusing the joins leaves them off the
  walk.

**Sydney's refusals, by place** (73 in 19 places; 52 with another join laid in its place; 2 leaving a piece off):

| place | refused | longest | levels (map) | by | another laid instead | a piece left off |
|---|---|---|---|---|---|---|
| Chatswood | 13 | 7.4 m | 0 and 2 (11), 0 and 3 (2) | loose | 8 | - |
| Town Hall | 13 | 4.3 m | -1 and -3 | loose | 10 | - |
| Waterloo | 7 | 5.1 m | -3 and -5 | loose | 7 | - |
| Rouse Hill | 6 | 8.0 m | 0 and 2 | loose | 5 | - |
| Crows Nest | 5 | 3.5 m | -3 and -5 (4), -5 and 0 (1) | loose | 5 | - |
| Barangaroo | 4 | 3.0 m | -3 and -5 | loose | 4 | - |
| Edgecliff | 3 | 7.5 m | 0 and 2 | loose | 3 | - |
| Martin Place | 3 | 19.7 m | -1 and -3 (2), -3 and -5 (1) | apart | 0 | - |
| Victoria Cross | 3 | 5.6 m | -2 and -5 (2), -3 and -5 (1) | loose | 1 | - |
| -33.84347, 151.19403 (679 m from Waverton) | 2 | 4.8 m | 0 and 2 | loose | 1 | - |
| -33.84507, 151.19367 (850 m from Waverton) | 2 | 4.0 m | 0 and 2 | loose | 0 | - |
| -34.05304, 151.15188 (358 m from Cronulla) | 2 | 23.4 m | 0 and 3 | apart | 0 | 45 m; 36 m |
| Central Chalmers Street Light Rail (stop) | 2 | 2.9 m | -1 and -3 | loose | 2 | - |
| Kellyville | 2 | 0.5 m | 0 and 2 | loose | 2 | - |
| Wynyard | 2 | 7.8 m | -2 and 0 (1), -1 and -3 (1) | loose | 2 | - |
| -33.85818, 151.20822 (403 m from Circular Quay) | 1 | 7.2 m | 0 and 2 | loose | 1 | - |
| Domestic Airport | 1 | 9.0 m | -3 and 0 | loose | 1 | - |
| Mascot | 1 | 18.1 m | -1 and -3 | apart | 0 | - |
| Milsons Point | 1 | 8.9 m | 0 and 2 | loose | 0 | - |

**Melbourne's refusals, by place** (11 in 3 places; 5 with another join laid in its place; 1 leaving a piece off):

| place | refused | longest | levels (map) | by | another laid instead | a piece left off |
|---|---|---|---|---|---|---|
| Southern Cross | 9 | 5.1 m | 0 and 2 | loose | 5 | - |
| Melbourne Central/Lonsdale St (stop) | 1 | 7.3 m | 0 and 2 | loose | 0 | - |
| Victoria Gardens/Victoria St (stop 24) (stop) | 1 | 22.3 m | 0 and 3 | apart | 0 | 161 m |

**The joins one storey apart, left as they are.** Each place is the station within 150 m (else the nearest entry of S's
list, else the point); joins within 60 m of each other are counted together:

Sydney, 199 joins laid one storey apart, in 58 places:

| place | joins | longest | levels (map) |
|---|---|---|---|
| Town Hall | 18 | 9.2 m | -2 and -3 (11), -1 and -2 (7) |
| Central | 17 | 6.7 m | 0 and 1 (13), -1 and -2 (4) |
| Wynyard | 17 | 9.0 m | -2 and -3 (11), -1 and -2 (6) |
| Domestic Airport | 9 | 9.9 m | -2 and -3 |
| Blacktown | 8 | 7.2 m | 0 and 1 |
| Carlton | 6 | 6.7 m | 0 and 1 |
| Ashfield | 5 | 4.4 m | 0 and 1 |
| North Sydney | 5 | 6.9 m | -1 and -2 |
| St James | 5 | 7.0 m | -1 and -2 |
| -33.85818, 151.20822 (403 m from Circular Quay) | 4 | 9.1 m | 0 and 1 (3), 1 and 2 (1) |
| Castle Hill | 4 | 1.2 m | -1 and -2 |
| Granville | 4 | 8.3 m | 0 and 1 |
| Hills Showground | 4 | 2.0 m | -1 and -2 |
| International Airport | 4 | 3.6 m | -2 and -3 |
| Liverpool | 4 | 9.3 m | 0 and 1 |
| Macquarie University | 4 | 9.1 m | -2 and -3 |
| Martin Place | 4 | 3.4 m | -2 and -3 (2), 0 and 1 (1), -1 and -2 (1) |
| Penrith | 4 | 9.8 m | 0 and 1 |
| St Leonards | 4 | 4.0 m | 0 and 1 |
| Sydenham | 4 | 3.5 m | 0 and 1 |
| Chatswood | 3 | 9.7 m | 2 and 3 (2), 1 and 2 (1) |
| Doonside | 3 | 5.9 m | 0 and 1 |
| Norwest | 3 | 3.1 m | -1 and -2 |
| St Marys | 3 | 6.7 m | 0 and 1 |
| West Ryde | 3 | 4.9 m | 0 and 1 |
| -33.86838, 151.20641 (281 m from Wynyard) | 2 | 3.1 m | -1 and -2 |
| -33.93674, 151.17003 (428 m from International Airport) | 2 | 9.2 m | 0 and 1 |
| Berala | 2 | 6.9 m | 0 and 1 |
| Bondi Junction | 2 | 9.7 m | -1 and -2 |
| Central Grand Concourse Light Rail (stop) | 2 | 6.3 m | 0 and 1 |
| Circular Quay | 2 | 1.9 m | 0.5 and 1 |
| Killara | 2 | 1.5 m | 0 and 1 |
| Kings Cross | 2 | 6.2 m | -1 and -2 |
| Kingswood | 2 | 6.0 m | 0 and 1 |
| Leumeah | 2 | 4.0 m | 0 and 1 |
| Lidcombe | 2 | 6.0 m | 0 and 1 |
| North Ryde | 2 | 9.6 m | -2 and -3 |
| Quakers Hill | 2 | 7.8 m | 0 and 1 |
| Rhodes | 2 | 5.1 m | 0 and 1 |
| Rooty Hill | 2 | 6.9 m | 0 and 1 |
| Thornleigh | 2 | 7.5 m | 0 and 1 |
| Waterloo | 2 | 3.6 m | -2 and -3 |
| -33.71407, 150.31064 (281 m from Katoomba) | 1 | 6.8 m | -1 and -2 |
| -33.72964, 151.15827 (2241 m from Pymble) | 1 | 3.1 m | 1 and 2 |
| -33.79501, 151.18806 (708 m from Chatswood) | 1 | 7.2 m | 0 and 1 |
| -33.84349, 151.21736 (576 m from Milsons Point) | 1 | 7.3 m | -1 and 0 |
| -33.93175, 151.17702 (406 m from Domestic Airport) | 1 | 2.4 m | 1 and 2 |
| Artarmon | 1 | 8.3 m | 0 and 1 |
| East Hills | 1 | 1.7 m | 0 and 1 |
| Epping | 1 | 4.9 m | 0 and 1 |
| Glenfield | 1 | 7.0 m | 0 and 1 |
| Harris Park | 1 | 7.6 m | 0 and 1 |
| Macquarie Park | 1 | 2.3 m | -2 and -3 |
| Marayong | 1 | 9.1 m | 0 and 1 |
| Panania | 1 | 9.8 m | 0 and 1 |
| Roseville | 1 | 4.0 m | 0 and 1 |
| Seven Hills | 1 | 7.8 m | 0 and 1 |
| Warwick Farm | 1 | 8.6 m | 0 and 1 |

Melbourne, 77 joins laid one storey apart, in 32 places:

| place | joins | longest | levels (map) |
|---|---|---|---|
| Moreland | 6 | 5.3 m | 0 and 1 |
| Southern Cross | 6 | 5.4 m | 0 and 1 |
| Coburg | 5 | 5.6 m | 0 and 1 |
| Croydon | 5 | 5.5 m | 0 and 1 |
| Reservoir | 5 | 6.8 m | 0 and 1 |
| Anzac Station/St Kilda Rd (stop 20) (stop) | 4 | 7.4 m | -1 and -2 |
| RMIT University/Swanston St (stop 7) (stop) | 4 | 6.0 m | -2 and -3 |
| -37.99207, 145.07506 (158 m from Parkdale) | 3 | 5.2 m | 0 and 1 |
| Mernda | 3 | 7.7 m | 0 and 1 |
| Parkdale | 3 | 5.1 m | 0 and 1 |
| -37.81332, 145.00977 (1489 m from Hawthorn) | 2 | 1.9 m | 3 and 4 |
| Canterbury | 2 | 2.0 m | 0 and 1 |
| Collins St/Swanston St (stop 11) (stop) | 2 | 6.3 m | -2 and -3 |
| Flinders Street Station/Flinders St (stop 4) (stop) | 2 | 9.0 m | -1 and -2 |
| Flinders Street Station/Flinders St (stop 5) (stop) | 2 | 1.4 m | -3 and -4 |
| Hawkstowe | 2 | 9.3 m | 0 and 1 |
| Hughesdale | 2 | 6.3 m | 0 and 1 |
| Lilydale | 2 | 9.8 m | 0 and 1 (1), 0.5 and 1 (1) |
| Mentone | 2 | 2.5 m | 0 and 1 |
| Narre Warren | 2 | 4.8 m | 0 and 1 |
| Rosanna | 2 | 2.5 m | 0.5 and 1 |
| -37.76552, 145.09173 (2881 m from Heidelberg) | 1 | 5.4 m | 0 and 1 |
| -38.07829, 145.12318 (198 m from Carrum) | 1 | 7.0 m | 0 and 1 |
| Carrum | 1 | 4.9 m | 0 and 1 |
| Flinders Street | 1 | 2.2 m | -1 and -2 |
| Greensborough | 1 | 0.9 m | 0 and 1 |
| Melbourne Central/Lonsdale St (stop) | 1 | 3.1 m | 0 and 1 |
| Middle Gorge | 1 | 8.1 m | 0 and 1 |
| Mordialloc | 1 | 5.6 m | 0 and 1 |
| Preston | 1 | 6.8 m | 0 and 1 |
| St Albans Railway (St Albans) | 1 | 8.9 m | -0.5 and -1 |
| West Footscray | 1 | 6.2 m | 0 and 1 |

### Item 3: each door's walk to its platforms, on city14 with the storey rule's network (read only)

**Method** (`$SP/n31/meas31.py`):
- **The network.** City14's p tiles, every walking link, the paid side's among them. From them I took what the rule's
  build lacks and added what it has that city14 lacks, by comparing the two builds link for link (`stor31.py`'s against
  `pre31.py`'s). In Sydney that is 162 links out (69 laid joins, 93 mapped lines cut differently) and 112 in. In
  Melbourne it is 34 out (17 laid, 17 mapped) and 21 in. 66 of Sydney's 73 refusals and 10 of Melbourne's 11 are joins
  city14 has, matched end to end within 0.5 m; all of them are among the links taken out.
- **Where a walk starts.** From each station's own platform lines in stations.json. On each line, the walking links lying
  on it (an outline: half the link or more inside; a line: within 3 m) whose map way names the platform's own level (the
  tiles carry no levels, so each link is matched to the map's way it lies along). A platform with no level tag, or level
  0, takes the links whose way names none or 0 and is not a bridge. A platform where none qualifies starts from every
  link on it.
- **A platform with no walkway on it** starts from the nodes within 20 m of it, each at its straight distance.
- **The walk.** The shortest walk from any start to the door's node, within 5 km. The straight line is from the door to
  the nearest of the station's platform lines, in plan.
- **A check.** It gives Domestic Airport's doors as I measured them by hand in round 28: Terminal 2 84 m, P1 west 11 m
  on city14 and 43 m with the rule.

**The counts:**

| | Sydney | Melbourne |
|---|---|---|
| train stations, with platform lines in stations.json | 200 of 200 | 215 of 216 (Caroline Springs is not placed) |
| doors | 648 | 640 |
| joined to their platforms | 638 | 640 |
| no path | 10, at 4 stations | 0 |
| walks over 1.5 times the straight line | 463 | 331 |
| of them more than 10 m over it | 388 | 273 |
| … more than 50 m over it | 112 | 81 |
| … more than 100 m over it | 17 | 13 |
| median straight line, walk | 11.2 m, 34.5 m | 8.4 m, 23.4 m |
| walks the storey rule changes | 30 (29 longer) | 2 (both shorter) |

- A door standing on its platform has a straight line of 0, so any walk at all is more than 1.5 times it. Hence the
  row after it, with 10 m over as well.
- **Platforms with no walkway:** in Sydney 35 of 424 platform lines have no walking link on them; 18 of those have
  nodes within 20 m, and 17 (Macdonaldtown's, which STRAY_PLATFORMS drops) have none. Such a line is the nearest platform
  of 11 Sydney doors.
- In Melbourne 134 of 497 lines have no walking link on them, all with nodes within 20 m. They are the nearest platform
  of 178 of its 640 doors: Melbourne's platforms are mostly drawn as areas with no footway along them. For those doors
  the walk is measured to the network beside the platform, not along it.

**What the storey rule changes in Sydney.** The longest-growing walks:
- Town Hall: n835478853 18 → 71 m, n1454211138 24 → 58 m, n1388084949 17 → 51 m.
- Waterloo: n247213853 49 → 84 m.
- Domestic Airport: P1 east (n782127235) 98 → 130 m, P1 west (n1875291387) 11 → 43 m.
- Edgecliff: n1994444750 197 → 227 m.

Each had a join across two storeys or more that the map draws no stair or lift for. Chatswood's n1510190004 shortens,
17 → 10 m, by the join laid in place of a refused one. In Melbourne the rule changes two walks, both at Southern Cross
and both shorter (n1284721096 52 → 30 m, n1629974719 44 → 14 m), by the joins laid in place of the refused ones.

**The worst twenty, by metres beyond the straight line** (of the walks over 1.5 times it). "Leaves the platforms" is
where the walk first leaves the platform it starts on:

Sydney:

| # | station | door | straight | walked | times | leaves the platforms | reason |
|---|---|---|---|---|---|---|---|
| 1 | Central | n1589477097 (-33.88401, 151.20432) | 38 m | 364 m | 9.7 | 221 m from the door | a long way round: the door is the Devonshire Street Pedestrian Tunnel's west end (level -1); the walk leaves the platforms at the north end of the terminal, not by the tunnel's stairs |
| 2 | Bondi Junction | n1245553189 (-33.89143, 151.24842) | 11 m | 326 m | 28.6 | 65 m from the door | passages: 9 of the map's corridors and lifts within 30 m are not walked |
| 3 | Bondi Junction | n1481371517 (-33.89196, 151.24836) | 70 m | 382 m | 5.5 | 96 m from the door | passages: 10 of the map's corridors and lifts within 30 m are not walked |
| 4 | Campbelltown | n1217564149 (-34.06413, 150.81481) | 50 m | 280 m | 5.7 | 57 m from the door | a long way round: no stair or ramp mapped within 25 m of the door |
| 5 | Chester Hill | n1085079556 (-33.88354, 150.99942) | 0 m | 198 m | 198.0 | 83 m from the door | levels: the platform lies below the street (level -1) and the door stands over it; the way down is 83 m off |
| 6 | Green Square | n1818342952 (-33.90631, 151.20272) | 16 m | 205 m | 12.8 | 30 m from the door | passages: 18 of the map's corridors and lifts within 30 m are not walked |
| 7 | Bondi Junction | n1979480214 (-33.89100, 151.24814) | 4 m | 184 m | 41.9 | 53 m from the door | passages: 5 of the map's corridors and lifts within 30 m are not walked |
| 8 | Pendle Hill | n1179919349 (-33.80164, 150.95709) | 15 m | 177 m | 11.6 | 116 m from the door | a long way round, up and over (29 m on bridges, 16 m of steps) |
| 9 | Edgecliff | n1994444750 (-33.88007, 151.23744) | 72 m | 226 m | 3.2 | 157 m from the door | levels: 0 to 2 by steps |
| 10 | Bondi Junction | n1562467289 (-33.89134, 151.24960) | 26 m | 170 m | 6.4 | 45 m from the door | levels: -1 to 0 |
| 11 | Penrith | n898806689 (-33.74999, 150.69609) | 0 m | 141 m | 140.8 | 53 m from the door | levels: over a footbridge (69 m on bridges); the door stands on the platform |
| 12 | Domestic Airport | n782127235 (-33.93367, 151.18124) | 3 m | 130 m | 44.8 | 53 m from the door | the storey rule: the 9 m join from the stub at -3 to P1's way at 0 goes, and the walk comes round from level -2 to 0; the door stands on the platform |
| 13 | Ingleburn | n1867154467 (-33.99737, 150.86426) | 26 m | 146 m | 5.6 | 51 m from the door | levels: over a footbridge (105 m on bridges) |
| 14 | Bondi Junction | n1786392379 (-33.89101, 151.24860) | 15 m | 132 m | 8.9 | 20 m from the door | passages: 9 of the map's corridors and lifts within 30 m are not walked |
| 15 | Edgecliff | n873220794 (-33.87908, 151.23665) | 24 m | 128 m | 5.2 | 64 m from the door | a long way round |
| 16 | Mortdale | n539275482 (-33.97065, 151.08103) | 13 m | 114 m | 8.7 | 52 m from the door | a long way round (the platforms carry no level tag) |
| 17 | Hazelbrook | n1669193585 (-33.72296, 150.45401) | 51 m | 152 m | 3.0 | 71 m from the door | levels: over a footbridge (46 m on bridges) |
| 18 | Cherrybrook | n1866112581 (-33.73666, 151.03152) | 18 m | 115 m | 6.4 | 43 m from the door | levels: over a footbridge (41 m on bridges) |
| 19 | Clyde | n907932797 (-33.83555, 151.01705) | 18 m | 114 m | 6.5 | 44 m from the door | levels: over a footbridge (114 m on bridges) |
| 20 | Windsor | n2012983350 (-33.61295, 150.80903) | 128 m | 222 m | 1.7 | 201 m from the door | a long way round |

Melbourne:

| # | station | door | straight | walked | times | leaves the platforms | reason |
|---|---|---|---|---|---|---|---|
| 1 | Dandenong | n1229998470 (-37.99025, 145.20958) | 20 m | 723 m | 35.4 | 77 m from the door | passages: 20 of the map's corridors within 30 m are not walked; the platform has no walkway, so the walk starts from the nodes within 20 m of it |
| 2 | Dandenong | n969196175 (-37.99042, 145.20965) | 34 m | 690 m | 20.2 | 75 m from the door | passages: 17 of the map's corridors within 30 m are not walked; the platform has no walkway |
| 3 | Dandenong | n541994449 (-37.99055, 145.20993) | 34 m | 661 m | 19.3 | 62 m from the door | passages: 2 of the map's corridors within 30 m are not walked; the platform has no walkway |
| 4 | Union | n549765665 (-37.82238, 145.10142) | 0 m | 197 m | 197.3 | 113 m from the door | levels: the platforms lie below (level -1) and the door stands over them; the walk leaves them 113 m off, 130 m of it on joins the bake laid |
| 5 | Mernda | n442603877 (-37.60099, 145.10126) | 71 m | 242 m | 3.4 | 163 m from the door | a long way round: the stair to the footbridge 7 m from the door (w1311417979) is not on the walk |
| 6 | Bonbeach | n794680700 (-38.06670, 145.12018) | 10 m | 145 m | 14.5 | 137 m from the door | a long way round: the door's ramp down (w1390259637, level 0;-1) does not meet the platform's walkway, which the walk leaves 137 m off |
| 7 | Bonbeach | n454255708 (-38.06668, 145.12044) | 12 m | 144 m | 11.6 | 137 m from the door | a long way round, as the other Bonbeach door |
| 8 | Sunshine | n1466866843 (-37.78850, 144.83342) | 28 m | 147 m | 5.3 | 74 m from the door | levels: over a footbridge (136 m on bridges) |
| 9 | Edithvale | n62110154 (-38.03521, 145.10696) | 45 m | 154 m | 3.4 | 143 m from the door | a long way round: the door's ramp down (w1378217146, level 0;-1) does not meet the platform's walkway, which the walk leaves 143 m off |
| 10 | Yarraman | n581803875 (-37.97792, 145.19163) | 12 m | 120 m | 9.8 | 20 m from the door | levels: up the EastLink Trail's ramp (w1517270529) and over the bridge (112 m at level 1) |
| 11 | Edithvale | n866362881 (-38.03545, 145.10685) | 24 m | 131 m | 5.4 | 120 m from the door | a long way round, as the other Edithvale door (levels -1 to 0) |
| 12 | Yarraman | n528123837 (-37.97814, 145.19144) | 7 m | 112 m | 16.5 | 16 m from the door | levels: as the other Yarraman door |
| 13 | Flinders Street | n368780258 (-37.81776, 144.96718) | 3 m | 106 m | 32.2 | 75 m from the door | passages: 5 of the map's corridors and lifts within 30 m are not walked |
| 14 | East Malvern | n876764764 (-37.87647, 145.07013) | 68 m | 166 m | 2.4 | 69 m from the door | levels: over a footbridge (163 m on bridges) |
| 15 | Jacana | n1019563515 (-37.69474, 144.91605) | 12 m | 102 m | 8.6 | 16 m from the door | levels: over a footbridge (100 m on bridges) |
| 16 | Roxburgh Park | n580551785 (-37.63875, 144.93509) | 14 m | 103 m | 7.3 | 64 m from the door | levels: over a footbridge (103 m on bridges) |
| 17 | Richmond | n1730014036 (-37.82375, 144.99035) | 12 m | 100 m | 8.7 | 90 m from the door | passages: 1 of the map's corridors and lifts within 30 m are not walked |
| 18 | Hoppers Crossing | n1916727145 (-37.88337, 144.70025) | 52 m | 140 m | 2.7 | 63 m from the door | levels: over the footbridge by its stairs (50 m of steps) |
| 19 | Richmond | n216150893 (-37.82388, 144.99073) | 45 m | 134 m | 3.0 | 126 m from the door | passages: 1 of the map's corridors and lifts within 30 m are not walked |
| 20 | Hartwell | n643956185 (-37.84472, 145.07588) | 21 m | 108 m | 5.2 | 69 m from the door | a long way round (the platforms carry no level tag) |

The reasons fall into four kinds:
- **Passages the bake does not walk:** the corridors gap of round 26. Bondi Junction's five walks and Green Square's
  go round the map's corridors. So do Dandenong's three, the worst in either city (661 to 723 m), where the
  platform has no walkway either. Flinders Street and Richmond in Melbourne are the same.
- **Levels:** footbridges up and over the tracks: Penrith, Ingleburn, Hazelbrook, Cherrybrook, Clyde; Sunshine, East
  Malvern, Jacana, Roxburgh Park, Hoppers Crossing, Yarraman. These are the walk as built. Also doors standing over a
  platform below the street, whose way down is some way off: Chester Hill, Union.
- **A long way round:** the platform's walkway meets the rest of the network only at one end, far from the door.
  Central's western door at the Devonshire Street tunnel, Campbelltown, Pendle Hill, Edgecliff, Mortdale, Windsor;
  Mernda, Bonbeach, Edithvale, Hartwell. At Bonbeach and Edithvale the door's ramp down to the platform meets no
  walkway there: the same gap as Linden's. Some are the walk as built; some are a stair, ramp or platform walkway that
  the map or the bake lacks.
- **The storey rule:** Domestic Airport's P1 east, whose 9 m join from the stub at -3 to P1's way at 0 goes. The walk
  then comes round from level -2 to 0.

**The doors with no path, and why:**

| city | station | doors | why |
|---|---|---|---|
| Sydney | Hurstville | 4 (n1528101888, n1053043962, n927457649, n1289985884) | the platforms' walkways are three small pieces (12, 5 and 3 nodes) that reach the concourse only by the map's corridors, which the bake does not walk: the corridors gap (round 27) |
| Sydney | Katoomba | 4 (n1232814674, n474129339, n754001853, n575168115) | the island platform's walkways (two pieces, 6 and 4 nodes) reach the subway only by corridor w230895168 (level -1, a tunnel), which the bake does not walk |
| Sydney | Linden | 1 (n1375069665) | the door's ramp (w1078123019) meets the island platform at its west end, 34 m from the stairs the footbridge comes down by (w55672632). The bake has no walkway along a platform drawn as `railway=platform`, so the two sides meet only 20.6 km away by road |
| Sydney | Banksia | 1 (n144488595) | the door's own piece is 11 m (a 4 m path and a 7 m join), off the main one: the map lacks about 20 m of way (round 27) |

Melbourne has no door without a path.

**For your decision on stations.json carrying each door's walked metres:**
- **Where the network holds the station's passages, the measure is sound.** Domestic Airport is an example. The walks
  over footbridges and round the platforms' ends are the walk as built, as far as the map draws it.
- **It is wrong in three ways the network cannot yet mend:**
  - the corridors gap: Bondi Junction, Green Square, Hurstville and Katoomba in Sydney; Dandenong, Flinders Street
    and Richmond in Melbourne;
  - platforms with no walkway (Linden, and 134 platform lines in Melbourne): the walk cannot run along the
    platform from where it meets it;
  - a door off the main piece (Banksia).
- **If stations.json carries the metres, compute them in the bake's station step** (item 1), from the same start rule.
  For a door with no path, carry the straight line and a flag, not nothing.
- **The corridors gap is the largest single cause.** Walking the map's corridors and lifts would change these numbers
  more than anything else. It was set aside in round 26.

Scratch (`$SP/n31/`):
- `pre31.py`, `trace31.py`, `why31.py` (item 1);
- `stor31.py`, `lst31.py`, `fmt31.py`, `tags31.py`, `encl31.py` (item 2);
- `meas31.py`, `sum31.py`, `why_walk31.py`, `loc31.py`, `near31.py`, `ways31.py` (item 3);
- builds `re-<city>/`, `stor-<city>/`; measurements `meas-<city>-c14.pkl` (city14 as baked) and `meas-<city>-stor.pkl`
  (with the rule).

## 11 December 2026, round 28, after (plan 0fb3d1a): city15 baked: the storey rule and the stray platforms

Asked (the orchestrator, plan 0fb3d1a): bake city15 in both cities from a commit on this branch: city14 with STOREY_JOINS
and STRAY_PLATFORMS on, and nothing else. Doors stay priced by the straight line, so stations.json carries no walked
metres. Hand over:
- the commit and each city's meta `v`;
- the refusals and stranded pieces as built, against the dry run;
- the platforms left out;
- tile by tile against city14 by id: which tiles differ and why, and whether any door, entry or paid mark moved;
- the bake's tests from an archive.

**The bake.** city15 is `paths.py tiles` run from `git archive 30ecc65` (tools and shared, in
`$SP/n32/a30ecc65`), with the worktree clean at 30ecc65.
- It ran on the state city7 to city14 were baked from (`n14/state2-<city>.pkl`), into a copy of city14, under nice.
- The two cities baked side by side, so each took longer than city14 did.
- `$SP/n32/bake15.sh` is the script, and `bake15-<city>.log` the logs.

| city | city14 | city15 (meta `v`) | time | peak memory |
|---|---|---|---|---|
| Sydney | 82dc5813c1 | **1159b7e5e3** | 36 min 52 s | 11.9 GB |
| Melbourne | 9524d42afd | **55a0f2fec5** | 56 min 10 s | 18.4 GB |

city15 is in `web/public/<city>/city15`, which git ignores. Nothing was packed, pinned, uploaded, pushed or merged.

**The bake's tests from an archive.** From a full `git archive 30ecc65`, unpacked in `$SP/n32/full30ecc65`:
`python -m unittest tools/bake/tests/test_*.py` runs 421 tests, OK, with one skipped (`test_tree_pools_is_quick`: "no grid
traced, or no numpy", as in the worktree). An archive of `tools` and `shared` alone fails 11 of `test_ptile.py`'s tests:
they read `tests/fixtures/movement/expected.json` at the repository's root. Archive the whole commit for the tests.

### In short

- **city15 is the dry run, as built.** In both cities:
  - the storey screen's counts are the dry run's in each of the build's three passes;
  - the platforms left out are the dry run's, one by one;
  - every link the dry run found out or in is out or in, by its two ends.
- **No door, entry or paid mark moved in either city.** No matched link changes any field. stations.json keeps every
  entry's nodes; only the platform lines STRAY_PLATFORMS drops are gone: Sydney 424 → 404 lines, Melbourne 497 → 494.
- **The refusals change the tiles where they are:** 66 laid joins gone in Sydney and 10 in Melbourne, with the joins laid in
  their place and the mapped lines cut again where those meet them.
- **The pieces the rule "strands" were already off the main piece in city14.** That is Cronulla's two in Sydney and
  Victoria Gardens' one in Melbourne.
  - city14 never laid any of the three joins, and its tiles are the same as city15's there.
  - The rule refuses them as storeys apart; city14's build had refused them, or laid another join, for another reason.
  - So city15 strands nothing new.
  - Round 28's hand-over was wrong twice. It said the joins were laid, and in Sydney it had the sides reversed: Cronulla's
    pieces left off are level-0 footways, not the level-3 one.
- **Some tiles change where nothing is refused.** These are knock-on effects of the build's order, not refusals there.
  They are deterministic: the dry run gives the same.
  - 7 tiles in Sydney and 9 in Melbourne hold the same links in another order: laid lines down pedestrian areas.
  - 14 laid links in Sydney and 19 in Melbourne keep their ends and length but take a new id and kind.
  - At a few places, pairs of short laid joins are re-paired: Sydney's Olympic Park and St James; Melbourne near
    Tarneit, Coolaroo, Mooroolbark and Greensborough.
  - A box built around Olympic Park alone gives city14's links with either code. I have not found which city-wide step
    carries the change there.
- **For your rebake:** compare by id as above. Expect the same versions, 1159b7e5e3 and 55a0f2fec5, if your archive is
  of 30ecc65 and the state is `n14/state2`.

### Sydney

**As built against the dry run.** The bake's storey screen logs the same counts in each of the build's three passes as
the dry run did (`stor31.py`): 73 refused, 2 leaving a piece off the main one, 199 laid one storey apart. The links
city15 lacks and has against city14 hold every one the dry run found, link for link by their two ends: 162 out
(69 laid, 93 mapped lines cut again) and 112 in. Beyond those, 14 laid links keep their two ends and their length but
take another id and kind (below). The dry run's pre.pkl holds no ids or kinds, so it cannot show them.

**The refusals in the tiles.** 66 of the 73 are laid joins city14 has; city15 lacks all 66. The other 7 are joins city14
never laid: city14's tiles are the same as city15's at all seven. The rule refuses them as storeys apart, but city14 had
already refused them, or laid another join, for some other reason. The two that "strand" a piece are among those 7:
- **Cronulla (corrected from round 28):** the pieces left off are not the level-3 footway. They are two level-0
  footways inside the multi-storey car park 358 m north of Cronulla Station:
  - w1486473540, in a piece of 45.2 m (9 links);
  - w1486473542, in a piece of 36.5 m (8 links).
- The level-3 footway they were to join (w1486473527, 4 m) is on the main piece by another way. Round 28 had the sides
  reversed, and wrongly said city14 had the joins.
- **city14 has both pieces off the main one already.** Their nodes are on pieces of the same metres in city14's tiles,
  and neither city has a link between the refused joins' ends. city15 changes nothing there.

**The platforms left out** (the station step's list as baked, the same as the dry run's): 20, by STRAY_PLATFORMS:

| station | platforms left out | why |
|---|---|---|
| Macdonaldtown | 17: w1442970899, and w1442970902 to w1442970932 (the even ids) | access=private |
| Central | r17012476 | access=no |
| Campsie | w401702029 | access=no |
| Wolli Creek | w1234769337 | drawn under 20 m long |

stations.json's lines go from 424 to 404, all at those four stations: Central 20 → 19, Macdonaldtown 18 → 1,
Campsie 3 → 2, Wolli Creek 8 → 7. No line is added. Every station keeps at least one: 200 of 200.

**Tile by tile, by id:**
- 4,337 of the 4,364 p tiles are the same byte for byte; 27 differ.
- Doors, entries and paid marks: none moved.
  - No matched link changes any field: no node mark, no paid bit, nothing else.
  - stations.json's 364 entries keep every node, in the same order.
  - The only change in stations.json is the platform lines above.
  - meta.json differs in `v` alone.
- 20 tiles hold links on one side only:

| tile | where | nearest station | refused joins (laid, gone) | other laid links out | laid links in | mapped lines cut again (out, in) | laid links with a new id and kind |
|---|---|---|---|---|---|---|---|
| -27_19 | -33.69168, 150.92400 | Rouse Hill 44 m | 6 | 0 | 4 | 9, 4 | 0 |
| -26_17 | -33.71316, 150.93513 | Kellyville 43 m | 2 | 0 | 1 | 4, 2 | 0 |
| -22_8 | -33.79206, 150.97392 | Wentworthville 1682 m | 0 | 0 | 0 | 0, 0 | 3 |
| -13_2 | -33.84604, 151.07143 | Olympic Park 182 m | 0 | 1 | 5 | 0, 0 | 0 |
| -3_-8 | -33.93355, 151.18059 | Domestic Airport 22 m | 1 | 0 | 1 | 3, 3 | 0 |
| -3_7 | -33.79726, 151.18080 | Chatswood 14 m | 13 | 0 | 5 | 14, 7 | 1 |
| -2_2 | -33.84506, 151.19367 | Waverton 849 m | 4 | 0 | 1 | 4, 2 | 0 |
| -1_-4 | -33.89773, 151.20038 | Waterloo 34 m | 7 | 0 | 6 | 6, 5 | 0 |
| -1_-2 | -33.88452, 151.20738 | Central 160 m | 2 | 0 | 2 | 2, 1 | 0 |
| -1_-1 | -33.87312, 151.20709 | Town Hall 56 m | 13 | 0 | 10 | 28, 18 | 0 |
| -1_0 | -33.86560, 151.20516 | Wynyard 67 m | 2 | 0 | 2 | 3, 3 | 0 |
| -1_1 | -33.85967, 151.20270 | Barangaroo 58 m | 5 | 0 | 5 | 10, 8 | 0 |
| -1_3 | -33.83539, 151.20767 | Victoria Cross 119 m | 2 | 0 | 1 | 3, 3 | 0 |
| -1_4 | -33.82572, 151.19914 | Crows Nest 9 m | 5 | 0 | 5 | 7, 3 | 0 |
| 0_-2 | -33.88003, 151.21726 | Kings Cross 769 m | 0 | 0 | 0 | 0, 0 | 3 |
| 0_-1 | -33.87186, 151.21339 | St James 194 m | 0 | 2 | 2 | 0, 0 | 1 |
| 0_0 | -33.86166, 151.21141 | Circular Quay 102 m | 0 | 0 | 0 | 0, 0 | 3 |
| 0_2 | -33.84596, 151.21175 | Milsons Point 11 m | 1 | 0 | 0 | 0, 0 | 0 |
| 2_-2 | -33.87923, 151.23625 | Edgecliff 8 m | 3 | 0 | 3 | 0, 0 | 0 |
| 4_-6 | -33.91854, 151.25850 | Bondi Junction 3173 m | 0 | 0 | 0 | 0, 0 | 3 |

- **7 tiles hold the same links with the same fields, in another order** (-14_2, -17_-6, -2_-4, -3_-3, 1_-1, 6_7, 7_7).
  The only links that change place are 21 laid lines down pedestrian areas (`mall`, mapped 0). A tile's links are
  written in the order the build lays them, and the refusals shift that order across the city.
- **The 14 laid links with a new id and kind** are short joins (0.1 to 8.4 m) at six places:
  - Wentworthville 1.7 km, Kings Cross 0.8 km, Circular Quay 0.1 km, St James 0.2 km and Chatswood;
  - one 3.2 km from Bondi Junction.
  - Each keeps its two ends and its length. A link's id is made from the line it is laid from and its points, so a new
    id on the same points means it is now laid from another line.
  - At three of the places three such joins meet at one point, and their kinds rotate among them (path, footpath,
    mall).
- **Two places change with no refusal near them.** Neither way at Olympic Park has a level tag, so the rule cannot
  refuse anything there; the nearest refusals are 0.6 km from St James and over 5 km from Olympic Park.
  - **Olympic Park** (-13_2, beside Dawn Fraser Avenue): city15 adds a second loose join, 6.75 m, beside city14's 7.0 m
    join from footway w1338749542's end to w1338749548. The pedestrian area's middle line is re-laid through it: city14's
    74.5 m line becomes 60.6, 14.0 and 14.3 m.
  - **St James** (0_-1): two laid joins between the same four nodes are paired the other way: 5.9 and 4.5 m become 5.2
    and 5.2 m.
  - **A box built around Olympic Park alone** (`paths.py tiles` with a box, the same state) gives city14's links with
    either code. So the change there comes from a step that reads the whole city, not from the rule acting there. I
    have not found which step. The dry run gave the same change, so it reproduces.
- Station doors off the main piece: the same in both cities, Banksia's one and two of Hurstville's six (the corridors
  gap).

### Melbourne

**As built against the dry run.** The same counts in each pass as the dry run: 11 refused, 1 leaving a piece off the main
one, 77 laid one storey apart. The links out and in hold every one the dry run found, by their two ends: 34 out (17 laid,
17 mapped lines cut again) and 21 in. Beyond those, 19 laid links keep their two ends and length but take another id and
kind.

**The refusals in the tiles.** 10 of the 11 are laid joins city14 has; city15 lacks all 10.
- **Victoria Gardens:** the one city14 never laid is the join from w1215912554, the level-3 footway inside the outline of
  Victoria Gardens Shopping Centre, to the level-0 way w1179886711, 22 m away.
- **Its piece is off the main one in city14 too:** 160.5 m in 5 links. Round 28 wrongly said city14 had this join.
- city15 changes nothing there.

**The platforms left out:** 3, the same as the dry run's:

| station | platforms left out | why |
|---|---|---|
| Lilydale | w1006355697, w1176527716 | train=no |
| Belgrave | w37784310 | heritage or tourist |

Lines go from 497 to 494: Lilydale 3 → 1, Belgrave 3 → 2. Every station keeps at least one: 215 of 215.

**Tile by tile, by id:**
- 3,751 of the 3,769 p tiles are the same byte for byte; 18 differ.
- Doors, entries and paid marks: none moved.
  - No matched link changes any field.
  - stations.json's 1,327 entries keep every node.
  - meta.json differs in `v` alone.
- 9 tiles hold links on one side only:

| tile | where | nearest station | refused joins (laid, gone) | other laid links out | laid links in | mapped lines cut again (out, in) | laid links with a new id and kind |
|---|---|---|---|---|---|---|---|
| -27_-4 | -37.84218, 144.65652 | Tarneit 3523 m | 0 | 2 | 2 | 0, 0 | 3 |
| -3_15 | -37.67260, 144.93121 | Coolaroo 1354 m | 0 | 2 | 2 | 0, 0 | 1 |
| -1_-1 | -37.81918, 144.95187 | Southern Cross 99 m | 9 | 0 | 4 | 14, 6 | 0 |
| 0_-2 | -37.83104, 144.97358 | Flinders Street 1528 m | 0 | 0 | 0 | 0, 0 | 3 |
| 0_0 | -37.81088, 144.96545 | Melbourne Central 271 m | 1 | 0 | 0 | 2, 1 | 0 |
| 12_-6 | -37.85969, 145.10979 | Jordanville 1558 m | 0 | 0 | 0 | 0, 0 | 3 |
| 12_12 | -37.70444, 145.10548 | Greensborough 230 m | 0 | 1 | 2 | 1, 2 | 2 |
| 33_-26 | -38.04286, 145.34321 | Berwick 374 m | 0 | 0 | 0 | 0, 0 | 6 |
| 34_-2 | -37.82702, 145.35260 | Mooroolbark 5877 m | 0 | 2 | 2 | 0, 0 | 1 |

- **9 tiles hold the same links with the same fields in another order** (0_1, 3_-2, 4_17, 7_11, 10_12, 14_-11, 15_-11,
  17_-3, 33_5). As in Sydney, only laid lines down pedestrian areas move: 24 of them.
- **Places that change with no refusal near them:**
  - Pairs of laid joins between the same four nodes, paired the other way, as at Sydney's St James:
    - 3.5 km from Tarneit: 8.9 and 3.2 m become 4.1 and 8.0 m;
    - 1.4 km from Coolaroo: 1.9 and 1.9 m become 1.7 and 2.1 m;
    - 5.9 km from Mooroolbark: 4.8 and 5.0 m become 5.4 and 4.3 m.
  - **230 m from Greensborough:** a mapped footway is cut at a new point 1.7 m along, and the laid joins there are
    re-laid to it.
  - The links with a new id and kind only: 1.5 km from Flinders Street, 1.6 km from Jordanville, and 374 m from
    Berwick (6 links).
- Station doors off the main piece: the same, Box Hill's one (the corridors gap).

Scratch (`$SP/n32/`):
- `bake15.sh` and `bake15-<city>.log`: the bake;
- `cmp32.py`, `cmp32-<city>.out`, `cmp-<city>.pkl`: city15 against city14 by id, and against the dry run;
- `tiles32.py`, `tiles32-<city>.md`: the tile table;
- `order32.py`: the tiles that only reorder;
- `chk32.py`, `chk32-<city>-city1{4,5}.out`: the screen's counts, the platforms left out, and the stranded pieces in
  city14 and city15;
- `box-c14/`, `box-c15/`: the box at Olympic Park;
- `a30ecc65/`, `full30ecc65/`: the archives.

The corridors and the platforms' walkways, asked for after city15, follow in the next section.

## 11 December 2026, round 28, after (plan 0fb3d1a): the map's corridors and lifts walked, and a walkway along each platform (two measures, read only)

Both measures were made after city15 and on it. Nothing is baked into `web/public`, committed or pinned: the corridors'
bakes are in the scratchpad, and the code change behind them is a patch to a copy of 30ecc65.

### In short

- **Corridors and lifts.**
  - The bake walks 25.2 km of the map's corridors and lifts in Sydney and 60.1 km in Melbourne, with 11.8 and 19.6 km of
    lines cut again and joins around them. The main piece grows by 24.0 km in Sydney and 69.9 km in Melbourne.
  - Every door that had no path to its platforms because of the corridors gap now has one:
    - Sydney 10 → 2; the two left are Banksia (the missing way) and Linden (the platform's walkway);
    - Melbourne stays at 0.
  - Hurstville's two doors and Box Hill's one come onto the main piece. Banksia's stays off it.
  - On its own, the walk settles the doors that meet only far away at:
    - Hurstville (12 pairs), Martin Place and Redfern in Sydney;
    - Dandenong (9), Richmond (4) and Victoria Park (2) in Melbourne.
  - 16 doors in Sydney and 14 in Melbourne walk **further**. city15 reached their underground platforms by a short laid
    join or from a street link above them; the corridors' walk follows the map's passages down, as at Martin Place
    (4 → 118 m) and Melbourne Central (6 → 92 m).
- **The hours.** The map gives hours for 16 of the 38 shopping centres the corridors reach in Sydney (6.3 of 10.9 km),
  16 of 92 in Melbourne (5.8 of 37.2 km), and none for any station. What I'd do at night is at the end of item 1.
- **A walkway along each platform.**
  - Linden's two doors are joined: no path → 56 m, and 158 m between them.
  - Bonbeach's and Edithvale's doors walk 11–48 m instead of 131–154 m. Their two sides still meet only round the end of
    the trench: the map draws no crossing within 80 m.
- **With both together, the pairs that meet only far away fall:**
  - Sydney, 23 at 6 stations → 8 at 2: Banksia 3 and Campbelltown 5;
  - Melbourne, 25 at 10 → 7 at 6: Bonbeach, Edithvale, Broadmeadows 2, Flemington Racecourse, Gardiner and Riversdale.

### 1. Walking the map's corridors and lifts

**How it was built** (`$SP/n33/`):
- `code/` is a copy of the archive of 30ecc65 with one change in `tools/bake/osm_extract.py`: `highway=corridor` and
  `highway=elevator` go into the road layer with the footways' class, unless the way is also a railway.
  - Sydney's map has 67 `highway=elevator` ways that are also `railway=rail` (private yard tracks). The first extract
    moved them out of the rail layer; the guard keeps them there.
- The layers match city15's but for the added ways (`samelayers-<city>.txt`):
  - Sydney: 668 corridors (25.1 km) and 90 lifts;
  - Melbourne: 1,256 corridors (60.9 km) and 32 lifts.
- The state and the tiles were built from those layers (`corr33.sh`), then compared with city15:
  - the walking network, by link id (`corrm33.py`);
  - each door's walk to its platforms, by meas31 on each bake, with the doors matched by station and place (`doorm33.py`).
    A door's walking node changes where its entrance now meets a corridor: 4 in Sydney, 3 in Melbourne, 0–9.5 m apart.

| | Sydney | Melbourne |
|---|---|---|
| meta "v" (city15 → with corridors) | 1159b7e5e3 → e5654bb916 | 55a0f2fec5 → 0b039d69e6 |
| p tiles that differ | 168 of 4,364 | 223 of 3,769 |
| the map's corridors and lifts (in the bake's window) | 769, 29.2 km | 1,300, 62.3 km |
| walked on them | 1,217 corridor links 24.8 km, 42 lift links 0.4 km | 2,299 links 59.8 km, 43 links 0.4 km |
| other new walking links (lines cut again, joins) | 641, 11.8 km (258 laid) | 1,040, 19.6 km (413 laid) |
| city15's walking links gone | 816, 12.9 km | 1,294, 21.6 km |
| the main piece | +24.0 km | +69.9 km |
| pieces joined to it | 50, 1.2 km | 91, 13.5 km |
| not walked: access private or no | 79 | 15 |
| not walked: areas (`area=yes`) | 7 | 8 |
| not walked: open, short pieces not traced | 7, 238 m | 27, 977 m |
| station step's join-ups from below the street | 18 → 1 (Martin Place's 85 m) | 23 → 0 |
| stops unreached | 34 → 34 | 49 → 43 |
| paid sides, links marked inside | 1,137 → 1,202 (9.6 → 10.1 km) | 321 → 473 (2.5 → 3.5 km) |
| doors with a path to their platforms (of 648 / 640) | 638 → 646 | 640 → 640 |
| doors whose walk changes | 47: 8 newly joined, 23 shorter (15 by more than 10 m), 16 longer (10) | 32: 18 shorter (17), 14 longer (12) |
| walks over 1.5 times the straight line and 10 m more | 387 → 395 | 273 → 273 |
| station doors off the main piece | 3 → 1 (Banksia) | 1 → 0 |
| pairs of a station's doors meeting only far away | 23 at 6 stations → 9 at 3 | 25 at 10 → 10 at 7 |

**The places they reach.** Each walked corridor or lift link is credited to the first of these that holds its middle:
- a station: within 40 m of a platform line, marked paid, or inside a station's area;
- a shopping centre (`shop=mall`);
- a hospital;
- a school or university;
- any other named building.

- **Sydney:**
  - centres 10.9 km in 38;
  - stations 5.1 km in 20;
  - other buildings 4.6 km in 57;
  - learning 0.5 km in 13;
  - hospitals 0.2 km in 5;
  - in no mapped area 4.0 km.
- **Melbourne:**
  - centres 37.2 km in 92;
  - other buildings 8.7 km in 48;
  - stations 7.0 km in 19;
  - learning 1.5 km in 31;
  - a hospital 0.04 km;
  - in no mapped area 5.6 km.
- **Sydney's stations, by metres walked:**
  - Martin Place 1,610, Central 1,499, Hurstville 637, Bondi Junction 288, Redfern 225;
  - Mascot 196, Green Square 128, Chatswood 98, Parramatta 94, Katoomba 80;
  - Town Hall 45, Macarthur 45, Gadigal 41, Asquith 40, Mount Druitt 33;
  - St Marys, Mount Colah, Waitara, Killara and Wentworthville under 20 each.
- **Melbourne's stations:**
  - Melbourne Central 2,292, Flinders Street 1,218, Southern Cross 1,015, Box Hill 754;
  - North Melbourne 422, Parliament 390, Flagstaff 249, Dandenong 167, Bayswater 130;
  - Richmond, Rosanna, Tarneit, Ormond and McKinnon 32–68;
  - Hallam, Victoria Park, Glenferrie, Newmarket and North Brighton under 25.
- **The largest centres and buildings:**
  - Sydney: Westfield Mt Druitt 1,236 m, Westfield Penrith 1,119, Macquarie Centre 795, Rouse Hill Town Centre 749, The
    Star 620, Westfield Parramatta 426, Katoomba Village 289, Eastgate Bondi Junction 97;
  - Melbourne: Westfield Doncaster 2,821 m, Westfield Southland 2,107, Pacific Werribee 1,654, Chadstone 1,556,
    Fountain Gate 1,483, Northland 1,482, Eastland 1,430, Highpoint 1,247, Melbourne Central 1,224;
  - Melbourne Airport's terminals (T1, T2, T4: 2.5 km of corridors) are the three largest pieces joined: 4.2, 2.6 and
    2.5 km.
- **Two access tags the extract lets through, as it does for footways:**
  - 14 corridors at Sydney Airport's Terminal 1 tagged `access=permit` (68 m walked; the side beyond passport control);
  - one at Woolloomooloo Finger Wharf tagged `access=residents`.
  - If corridors are walked, I'd refuse both values. I'd keep `access=customers`, which 49 of Central's corridors carry.

**The doors named:**

| station | door | straight | walk, city15 → with corridors |
|---|---|---|---|
| Hurstville | n927457649 | 16 m | no path → 21 m |
| Hurstville | n1289985884 (now n1359975384, 9.5 m away) | 16 m | no path → 17 m |
| Hurstville | n1053043962 | 34 m | no path → 40 m |
| Hurstville | n1528101888 | 60 m | no path → 131 m |
| Hurstville | n1242180410, n554531203 (the corridor-only entrances) | 6 m | 12 → 8 m, 10.5 → 6 m |
| Katoomba | n575168115, n474129339, n1232814674, n754001853 | 12–20 m | no path → 26, 31, 39, 43 m |
| Bondi Junction | n1979480214, n1786392379, n1245553189 (now n691217796, same place) | 4–15 m | 184 → 10, 132 → 25, 326 → 60 m |
| Bondi Junction | n1562467289, n1481371517 | 27, 70 m | 170 → 107, 382 → 119 m |
| Green Square | n1818342952 | 16 m | 205 → 29 m (the other two: 66, 76 m, unchanged) |
| Box Hill | n408503148 | 1.6 m | 8.8 → 46 m (city15's was a laid link; now the centre's mapped passages) |
| Dandenong | n1229998470 (now n1255291078, same place), n969196175, n541994449 | 20–34 m | 723 → 23, 690 → 57, 661 → 86 m |
| Dandenong | n448566206 (now n1947769535, same place), n761846091 | 29, 60 m | 116 → 28, 79 → 65 m |
| Dandenong | n889894236 | 1.3 m | 1.3 → 22 m (city15 started from nodes near a platform line with no link on it; now a link lies on the line) |

**The corridor-only entrances.** These are the map's entrances within 600 m of a station that stand on a corridor or
lift alone: 55 in Sydney and 38 in Melbourne. Most belong to centres and buildings. The station entrances among them:
- **Sydney:**
  - Hurstville's two (level 1), each a door: 12 → 8 m and 10.5 → 6 m.
  - Parramatta's "Exit 3: Westfield Mall" is not a door in stations.json; the nearest door is 66 m away.
- **Melbourne:**
  - Parliament's "Lonsdale St" (level -1) is door n543609278, now n1681676725 (2 m away): 102 → 64 m.
  - Flinders Street's "Flinders Street" is door n186799121: 68 → 41 m.
  - Flinders Street's "Swanston Street": door n1589426241 is unchanged at its walk; its twin is 8 m away.
  - Melbourne Central's "Elizabeth Street" and "Shopping Centre" are not doors; the nearest doors are 41 and 26 m away.

**Why 16 + 14 doors walk further.** Traced on both bakes (`trace33.py`):
- **Martin Place n1275921255, 4 → 118 m.** city15 started from a street link over the platform ("every link") and took a
  4 m laid join. With the corridors, the platform has links at its own level, and the walk climbs levels -5, -3 and 0 on
  mapped passages.
- **Central n537554147, 32 → 51 m.** A 32 m laid join through the ground (a station join-up) becomes the mapped passage.
- **Mascot n1580297405, 7 → 68 m.** 48 m of passages and 20 m of stairs, from level -2 to 0.
- **Melbourne Central n1937125282, 6 → 92 m; Flagstaff n554453258, 5 → 40 m.** Down through the station's levels.
- **Parliament n1128383762, 0 → 71 m.** The walk now leaves by another door and goes along the street (footpath and
  crossings). This door's own escalator passage is still not joined. Not traced further.
- **Parramatta n439917918, 9.5 → 33 m, and n1182056326, 6.5 → 27.5 m.** city15's 7 m passage at level -1 is not on
  the new walk, which stays at level 0. Not traced to its cause.
- So these are the measure the orchestrator expected: "far out at the largest stations until the bake walks the map's
  corridors". Most of the longer walks are the truer ones.

**What the map says of when each centre is shut:**
- **Sydney.** 16 of the 38 centres carry `opening_hours` (6.3 of their 10.9 km).
  - Most open 09:00–09:30 (Sunday 10:00) and shut 17:00–18:00, with Thursday to 21:00.
  - Macquarie Centre runs to 23:00 on Fridays and Saturdays. Nepean Village says 24/7.
  - These 22 carry none: Rouse Hill Town Centre, Penrith Homemaker Centre, Katoomba Village, St Clair, Carnes Hill,
    Plumpton, St Marys Village, Ashfield Mall, Oran Park Podium, two HomeCo centres, Lennox Village, Mount Druitt Central,
    Winmalee, Emerton, Eastgate Bondi Junction, Leppington, Mayfair Plaza, East Killara, Bankstown Central and two unnamed
    ones.
  - Of the 57 other buildings, 5 carry hours. One entrance in Sydney carries hours. No station does.
- **Melbourne.** 16 of 92 (5.8 of 37.2 km) carry hours.
  - Mostly 09:00–17:30, Thursday and Friday to 21:00.
  - Melbourne Central: 10:00–19:00, Thursday and Friday to 21:00.
  - Vermont South opens at 07:00; Langwarrin runs 07:00–22:00; the Jam Factory runs to midnight.
  - The Gateway's value is not hours ("Shopping AREA").
  - The 76 without hours include Doncaster, Southland, Chadstone, Highpoint, Fountain Gate, Northland, Box Hill Central
    North and South, Dandenong Square, QV, Southgate and Spencer Outlet Centre.
  - No station's corridors carry hours.

**What I'd do at night:**
1. **The bake writes each walked corridor's place:** the station, centre or building whose hours it keeps. It writes those
   hours once per place in a small table, not on every link.
2. **Stations come first.** A corridor that a station's door uses to reach its platforms keeps the station's hours, even
   inside a centre: Box Hill, Bondi Junction, Parramatta's Westfield exit, Melbourne Central. The same holds for a
   corridor in a station's area or on its paid side.
   - The station's hours come from the timetable: from its first train to its last.
   - Melbourne's Friday and Saturday night trains keep its corridors open all night.
3. **A centre keeps its mapped hours.** Where none are mapped, it keeps the city's commonest mapped pattern, marked as
   assumed. In both cities that pattern is Monday to Wednesday and Friday 09:00–17:30, Thursday to 21:00, Saturday
   09:00–17:00 and Sunday 10:00–17:00.
4. **Other places.**
   - Airports and hospitals stay open.
   - Other buildings keep their mapped hours, or else close from 22:00 to 06:00.
   - Passages in no mapped area stay open.
5. **A closed corridor is not walked.** The walk goes round by the streets, and a door whose only way is a closed centre
   corridor is closed with it.
6. **Measure again at night.** Measure the doors' walks at 23:00 and 03:00 as well as by day. That shows which stations
   lose a door or a short way at night.
7. **Leave the riding network alone.** No corridor is ridden.

Scratch (`$SP/n33/`):
- `code/`: the patched copy;
- `corr33.sh` and `corr33-<city>.log`, `samelayers-<city>.txt`, `samestate-<city>.txt`, `tiles-<city>.log`,
  `logdiff-<city>.txt`: the build;
- `corr-<city>/`: the bakes;
- `meas-<city>-{c15,corr}.pkl`: the door walks;
- `corrm33.py`, `corrm-<city>.out`/`.pkl`: the comparison;
- `doorm33.py`, `doorm-<city>.out`: the doors matched;
- `trace33.py`, `tr-{syd,mel}-{c15,corr}.out`: the traced walks.

### 2. A walkway along each platform (read only, on city15, and again with the corridors)

**Method** (`$SP/n33/plat33.py`). It takes meas31's network and start nodes on city15 as baked, then for each platform
line of a train station in stations.json:
- **The walkway.** A drawn line is its own walkway. An outline's walkway is its middle line: the midpoints of
  cross-sections along the long side of its smallest rectangle.
- **The nodes it joins.** Every walking node within the platform (an outline grown 1.5 m; a line, 3 m) that a link meets
  at the platform's level: the map way's level against the platform's, and not on a bridge, as meas31 tests it.
  - Where the platform's own-level nodes give a height, the node must be within 2 m of it. That keeps a stair's top, or
    a footbridge over the platform, off it.
- **The edges.** Between each two joined nodes: the straight line, where it stays on the platform; else round by the
  walkway.
- **Measured both ways on the same network.** The pieces the walkways join to the main one; each door's walk from its
  platforms (meas31's measure, with the joined nodes as starts too); and each pair of a station's doors.
- **"Meet only far away"** means no walk within 3 km, or a walk over 3 times the straight line and 200 m more.

| | Sydney | Melbourne |
|---|---|---|
| platform lines | 404 | 494 |
| a walkway joining two nodes or more | 377 (65.3 km) | 371 (62.0 km) |
| joining one node / none | 17 / 10 | 106 / 17 |
| nodes joined (left out for their height) | 3,475 (155) | 2,021 (64) |
| pieces joined to the main one | 7, 154 m | 11, 900 m |
| doors whose walk changes (all shorter) | 63 (1 newly joined) | 84 |
| … by more than 10 m / 50 m | 25 / 4 | 53 / 12 |
| walks over 1.5 times the straight line and 10 m more | 387 → 366 | 273 → 238 |
| pairs of a station's doors | 1,332 | 1,117 |
| … meeting only far away | 23 at 6 stations → 21 | 25 at 10 stations → 22 |

**What it joins at the three stations named:**
- **Linden.** The island platform's walkway (132 m) joins seven nodes:
  - the door's ramp (w1078123019) at the platform's west end;
  - the stairs down from the footbridge (w55672632, w55672633);
  - the platform's own path (w841334614).
  - The door n1375069665, which had no path, walks 56 m (45 m straight). Linden's two doors, which met only by a
    20.6 km road round, now meet in 158 m (116 m straight).
- **Bonbeach.** Each side platform's walkway (159 and 160 m, level -1) joins its door's ramp to the platform's
  walkways at the north end: w1390259637 on one side, w1390259636 on the other.
  - The doors' walks: n794680700 145 → 11 m; n454255708 145 → 48 m.
  - **The two doors still meet only far away:** 24 m apart on opposite sides of the trench, they walk 326 → 290 m, round
    by the north end. The map draws no bridge or subway within 80 m of the pair.
- **Edithvale.** The same: each platform's walkway (192 and 187 m) joins its door's ramp (w1378217146, w1378225245).
  - The doors' walks: n866362881 131 → 24 m; n62110154 154 → 47 m.
  - The two doors, 29 m apart across the tracks, still walk 298 → 255 m. No bridge or subway is mapped within 80 m.

**Sydney's other doors whose walk shortens most:**
- Penrith n898806689: 141 → 0 m. The door stands on the platform at its level.
- Rhodes n812778072: 75 → 0 m.
- Ashfield n1685773484: 70 → 0 m.
- Erskineville n2113782203: 50 → 0 m.
- Mortdale n730593407: 48 → 0 m; n539275482: 114 → 87 m.
- Lindfield n181557520: 55 → 14 m.
- Museum's three: each shortens by 32 m.

**Melbourne's:**
- Huntingdale n1515032290: 79 → 0 m.
- Diggers Rest: 82 → 6 m and 62 → 12 m.
- Prahran n1093505650: 76 → 0 m.
- Chelsea: 124 → 54 m and 115 → 54 m.
- Brighton Beach: 73 → 10 m and 60 → 10 m.
- Flinders Street n1822154002: 86 → 30 m.

**The pieces joined** are platforms' own walkways that met the rest only through the platform:
- Sydney: Granville 82 m, St Peters 32 m, Lidcombe 14 m, Erskineville three pieces (17 m), Turrella 8 m.
- Melbourne:
  - North Melbourne 231 m;
  - Flemington Racecourse 154 m;
  - Flinders Street eight pieces, 437 m in all;
  - Bayswater 54 m.

**Where the two sides of a station still meet only far away, with the walkways:**

| city | station | pairs | straight → walked | what the walk does | the map near the pair |
|---|---|---|---|---|---|
| Sydney | Hurstville | 12 (8 with no path) | 36–137 m → 501–607 m or none | round by the streets, 214–222 m off the line | 25–34 corridors within 30 m: the corridors gap |
| Sydney | Campbelltown | 5 | 59–128 m → 348–448 m | 40–82 m over a bridge, 134 m off the line | footbridge w1007515100 (level 1) 5 m off; door n1217564149's side meets it only far round |
| Sydney | Banksia | 3 | 52–65 m → no path | none | the door off the main piece: the map lacks about 20 m of way (round 27) |
| Sydney | Martin Place | 1 | 51 → 255 m | 102 m in tunnels, 74 m off the line | 29 corridors within 30 m: the corridors gap |
| Melbourne | Dandenong | 9 | 45–115 m → 616–765 m | 213 m along a street, 207–231 m off the line | 13–21 corridors within 30 m: the corridors gap |
| Melbourne | Richmond | 4 | 96–112 m → 324–363 m | 91 m of tunnels, 103–163 m off the line | the "Richmond Station East Subway" (corridor w24531343) 6 m off: the corridors gap |
| Melbourne | Victoria Park | 2 | 25–27 m → 232–240 m | 177 m over a bridge, or round, 86–102 m off | corridors w1314977143/4 (layer 1) 28–34 m off |
| Melbourne | Broadmeadows | 2 | 68 → 340–345 m | 32 m in a subway, 139–141 m off | the Pascoe Vale Road Overpass footways 61–64 m off |
| Melbourne | Bonbeach | 1 | 24 → 290 m | round by the north end, 137 m off | no bridge or subway within 80 m |
| Melbourne | Edithvale | 1 | 29 → 255 m | round by the north end, 113 m off | no bridge or subway within 80 m |
| Melbourne | Flemington Racecourse | 1 | 46 → 320 m | 224 m along a street | no bridge or subway within 80 m |
| Melbourne | Gardiner | 1 | 18 → 310 m | 307 m of footpath, 142 m off | street crossings 23–27 m off, no bridge or subway |
| Melbourne | Riversdale | 1 | 29 → 309 m | 136 m off the line | no bridge or subway within 80 m |

- **The walkways settle Linden (Sydney) and Brighton Beach (Melbourne, 3 pairs)**, and they bring Redfern's pair
  (326 → 278 m) under the line.
- **The corridors gap is the cause at Hurstville, Martin Place, Dandenong, Richmond and Victoria Park.** Measured again
  on the corridors' bakes (`platc-<city>.log`):
  - The corridors alone settle Hurstville (12 pairs), Martin Place and Redfern in Sydney, and Dandenong (9), Richmond
    (4) and Victoria Park (2) in Melbourne.
  - With the walkways as well, Sydney keeps 8 pairs at 2 stations: Banksia 3 (the missing way) and Campbelltown 5.
  - Melbourne keeps 7 at 6: Bonbeach, Edithvale, Broadmeadows 2, Flemington Racecourse, Gardiner and Riversdale.
  - Doors whose walk the walkways shorten, measured on the corridors' bakes: Sydney 63 (28 by more than 10 m), Melbourne
    89 (54). With both, every Sydney door but Banksia's has a path (647 of 648).
- **Campbelltown's five pairs** all meet door n1217564149's side. A footbridge (w1007515100, level 1) passes 5 m from
  the pair's line, but the walk takes 40–82 m of another bridge and strays 134 m. Not traced further.
- **At Bonbeach, Edithvale, Flemington Racecourse, Gardiner and Riversdale** the map draws no crossing of the tracks
  near the doors. Whether these are the walk as built (a trench crossed only at the streets), or crossings the map
  lacks, needs the aerial tiles. I have not looked.
- **A caution on doors that stand on the platform.** A node within the platform, met by an unmapped (laid) link at
  ground, counts as on the platform at its level (the height test still applies). Penrith's, Rhodes', Ashfield's,
  Erskineville's, Huntingdale's and Prahran's doors walk 0 m so. That is right if the door is on the platform, as
  round 28's reading of Penrith said.

Scratch (`$SP/n33/`):
- `plat33.py`: the walkways;
- `plat-<city>.log`/`.pkl`: on city15;
- `platc-<city>.log`/`.pkl`: on the corridors' bakes;
- `platrep33.py`, `platrep-<city>.out`: the summaries and the stations named.

Nothing pushed, pinned or uploaded. Nothing in `web/public` is committed; city15 stays there as baked, and the corridors'
bakes stay in the scratchpad.

## 11 December 2026, round 28, after (plan 690a29c, frozen at 6071a05): city16 baked from 6ab09fa

**The bake.** Both cities are baked from `git archive 6ab09fa` (tools and shared), on city15's state (`$SP/n14/state2-<city>.pkl`), into a copy of city15 at `web/public/<city>/city16`, under nice. Nothing is pushed, pinned, packed or uploaded, and nothing in `web/public` is committed.

| city | city15 (meta `v`) | city16 (meta `v`) | time | peak memory |
|---|---|---|---|---|
| Sydney | 1159b7e5e3 | **5a704689a1** | 39 min 54 s | 11.8 GB |
| Melbourne | 55a0f2fec5 | **3a97f8e353** | 56 min 42 s | 18.1 GB |

**What is in it.** Five switches, each on: CORRIDORS, PLATFORM_WALKS, CORRIDOR_PLACES, DOOR_WALKS and PLACE_NOT_ENTRANCE (419c63d). Two mends, each behind its own switch, came from the first bakes from 419c63d:
- **PW_LOCAL (4e24a8a), Sydney's first bake.** The height test now follows a sloping platform. Victoria Cross's north door had walked 536 m round by Miller Street.
- **PW_NEAR_ANY (6ab09fa), Melbourne's trial bake.** Six doors had no walk. Their stations' platforms are tagged layer 1, and the paths up to them carry no layer. Such a station now starts from the nodes at any storey within 20 m of its platforms, as the measure did.

**The North Shore experiment** (Waverton to Chatswood, 42 doors) changes no code:
- 22 doors walk the measure's figure, within 1 m.
- 15 walk further because the measure started both ends of a stair or escalator over the platform at 0 m (Chatswood 6, St Leonards 5, Artarmon 2, Waverton 2). city16 walks down them.
- 5, at Wollstonecraft, walk further because the measure gave doors near a platform with no link their straight line.

**Switches off.** With all seven switches off, 6ab09fa bakes city15's Olympic Park box (tiles [-14, 0, -12, 4]) byte for byte: p tiles and stations.json (`$SP/n34/box-off6a`).

**Tests.** From a full `git archive 6ab09fa`: 440 pass and 1 is skipped. The skipped one, `test_sydney_bush.test_tree_pools_is_quick`, needs a traced grid that git does not carry; it passes in the worktree.

### Doors with no walk

| | Sydney | Melbourne |
|---|---|---|
| the measure (corridors and walkways) | 1: Banksia | 0 |
| the first bakes (419c63d) | 1: Banksia | 6: Deer Park, Seaholme 2, Tottenham 2, Westona |
| city16 (6ab09fa) | **1: Banksia n393464315** | **0** |

Banksia's door is off the main piece in city15 and in the measure too: the map. Doors with a walk: Sydney 696 of 697, Melbourne 712 of 712.

### The named doors against the measure

In metres. The last two columns are the measure with corridors and walkways (plat33), and with corridors only. Each door's row is in `docs/active-travel/city16/doors.tsv`.

| station | door | straight | city16 walked | measure, with walkways | measure, corridors only |
|---|---|---|---|---|---|
| Hurstville | n554531203 | 5.6 | 6.1 | 6.3 | 6.3 |
| Hurstville | n927457649 | 15.9 | 22.4 | 21.3 | 21.3 |
| Hurstville | n1053043962 | 33.6 | 40.2 | 40.0 | 40.0 |
| Hurstville | n1242180410 | 5.7 | 8.1 | 8.0 | 8.0 |
| Hurstville | n1359975384 | 10.7 | 18.4 | 17.3 | 17.3 |
| Hurstville | n1528101888 | 60.4 | 130.5 | 130.5 | 130.5 |
| Linden | n1375069665 | 44.9 | 56.2 | 56.0 | none |
| Linden | n1796217009 | 41.8 | 80.7 | 67.3 | 67.3 |
| Martin Place | n273917248 | 19.3 | 82.1 | 77.8 | 77.8 |
| Martin Place | n466087977 | 14.1 | 91.2 | 89.8 | 90.5 |
| Martin Place | n484651037 | 7.9 | 87.2 | 87.3 | 87.3 |
| Martin Place | n541647686 | 0.9 | 23.4 | 18.8 | 18.8 |
| Martin Place | n606570409 | 13.9 | 93.5 | 91.8 | 92.5 |
| Martin Place | n1035427871 | 5.5 | 63.1 | 36.0 | 36.0 |
| Martin Place | n1226217457 | 0.0 | 3.3 | 2.8 | 2.8 |
| Martin Place | n1275921255 | 8.0 | 121.6 | 118.3 | 118.3 |
| Martin Place | n1879301156 | 5.6 | 50.6 | 23.5 | 23.5 |
| Martin Place | n2030979668 | 18.5 | 28.5 | 23.5 | 23.5 |
| Victoria Cross | n809481006 | 105.7 | 149.5 | 149.3 | 149.3 |
| Victoria Cross | n962620893 | 31.5 | 47.0 | 47.0 | 47.0 |
| Victoria Cross | n1518073863 | 85.3 | 119.0 | 119.0 | 119.0 |
| Victoria Cross | n1766974314 | 77.2 | 140.8 | 140.8 | 140.8 |
| Bonbeach | n454255708 | 12.5 | 48.1 | 48.0 | 144.5 |
| Bonbeach | n667615727 | 42.1 | 42.2 | 42.3 | 67.3 |
| Bonbeach | n735684264 | 0.0 | 11.9 | 2.5 | 2.5 |
| Bonbeach | n794680700 | 10.0 | 10.9 | 11.0 | 144.8 |
| Bonbeach | n811598145 | 0.0 | 11.4 | 3.0 | 3.0 |
| Bonbeach | n1285268346 | 37.8 | 37.9 | 38.0 | 57.3 |
| Dandenong | n448566206 (measure's n1947769535, 0.1 m off) | 29.4 | 38.1 | 28.0 | 28.0 |
| Dandenong | n541994449 | 34.2 | 84.9 | 82.5 | 85.5 |
| Dandenong | n761846091 | 60.3 | 75.0 | 64.8 | 64.8 |
| Dandenong | n907893142 (measure's n889894236, 23.1 m off) | 9.8 | 9.8 | 0.0 | 22.3 |
| Dandenong | n969196175 | 34.2 | 56.7 | 54.3 | 57.3 |
| Dandenong | n1229998470 (measure's n1255291078, 0.0 m off) | 20.4 | 23.5 | 20.3 | 23.3 |
| Edithvale | n62110154 | 45.2 | 46.9 | 47.0 | 153.8 |
| Edithvale | n866362881 | 24.2 | 24.3 | 24.3 | 131.3 |
| Edithvale | n1098914805 | 0.0 | 10.5 | 4.5 | 4.5 |
| Edithvale | n1359869801 | 1.2 | 54.8 | 54.8 | 64.5 |
| Edithvale | n1530638015 | 2.9 | 38.6 | 38.5 | 48.3 |
| Edithvale | n1889779265 | 2.3 | 10.1 | 8.0 | 8.0 |
| Edithvale | n2003206605 | 1.6 | 64.2 | 64.0 | 72.3 |
| Parliament | n1128383762 | 6.6 | 161.5 | 71.3 | 71.3 |

- **Victoria Cross** matches the measure since PW_LOCAL.
- **Hurstville and Linden** are within 1.1 m of the measure, except Linden n1796217009 (80.7 against 67.3).
- **Martin Place.** 7 of 10 doors are within 5.0 m of the measure. n541647686, n1879301156 and n1035427871 walk 4.6, 27.1 and 27.1 m further. Under the measure's start rule they would walk 3.1, 1.3 and 8.1 m, so the difference is that rule, as on the North Shore. They were not traced link by link.
- **Bonbeach and Edithvale** are within 0.2 m of the measure with walkways, except four doors the map draws on a platform in plan: Bonbeach n735684264 (11.9 against 2.5) and n811598145 (11.4 against 3.0), and Edithvale n1098914805 (10.5 against 4.5) and n1889779265 (10.1 against 8.0). Those four were not traced.
- **Dandenong** is within 3.2 m of the measure, except n761846091 (75.0 against 64.8) and n448566206 (38.1 against 28.0). n907893142 walks its straight line, 9.8 m; the measure matched another node 23 m off.
- **Parliament** walks down its escalator passage, 161.5 m. The measure's 71.3 m started on Spring Street's footway at the surface.

### Doors, entries and paid marks that moved

The rows are in `docs/active-travel/city16/moves.tsv`.

- **Sydney.** Entries 364, ids the same; platforms unchanged. Door lists change at 65 entries (63 stations, 2 stops): 64 doors leave and 112 join.
  - Most moves are PLACE_NOT_ENTRANCE: 116 entrances that took a station's own point take another node.
  - Hurstville's two doors rejoin the main piece by its corridors.
  - Olympic Park's two doors move out of the paid side, through the paid walkway, to free nodes.
  - Parramatta gains n435441802.
  - The two stops are after-launch items 1 and 2.
  - Paid marks: 16 links become paid, all in tile -19_5 at Parramatta, where the corridors close the paid side.
- **Melbourne.** Entries 1,327, ids the same; platforms unchanged. Door lists change at 110 entries (107 stations, 3 stops): 111 doors leave and 183 join.
  - Most moves are PLACE_NOT_ENTRANCE: 188 entrances that took a station's own point take another node.
  - Box Hill's door rejoins the main piece: n408503148 becomes n679966167.
  - The three stops are in after-launch item 1.
  - Paid marks: 53 links become paid, all in tile 0_-1 at Flinders Street (-37.8179 to -37.8186, 144.9666 to 144.9677), where the corridors close the paid side. Not traced (item 9).

### corridors.json and the tiles

| city | corridors.json | gzipped | places | corridor links (no place) | p tiles differing / all | links in: corridor, walkway, other | links out |
|---|---|---|---|---|---|---|---|
| Sydney | 40,896 B | 12,216 B | 195 | 1,225 (35) | 316 / 4,364 | 1,225, 3,823, 609 | 815 |
| Melbourne | 63,969 B | 20,758 B | 247 | 2,306 (37) | 355 / 3,769 | 2,306, 1,945, 1,042 | 1,285 | |

Each tile that differs, by id, is in `docs/active-travel/city16/tiles.tsv`; every door's walk against the measure is in `doors.tsv`. Matched links: Sydney 307 node marks changed and 16 paid marks; Melbourne 534 and 53.

### After-launch items

None of these is visible to a visitor while no walking tile is live: doors stay priced by the straight line, and nothing reads the new keys.

1. **Stops attached to an underground corridor: the build.** The stop step attaches a street stop to the nearest walking node within reach, whatever its storey, and city16's corridors now run beneath some stops.
   - **Central's Chalmers Street light rail** (2000447): its node moves from its laid stop link n238857616 to n1038342571, on a walked corridor in a tunnel 0.6 m off in plan. Riders leaving the tram would start under the street.
   - **Martin Place's buses** (bus:2000183): stop n29336160 attaches to n611015186, on Martin Place's walkway and corridor in the paid side, 2.9 m off in plan. The paid rule then drops it, so the group has 4 nodes, not 5.
   - Visible once walking is drawn.
2. **Parramatta n439917918 and n1182056326** walk 43.5 and 40.6 m; the measure gave 8.8 and 5.8.
   - The walk climbs from the concourse to platform 4 by a 6.5 m join the build lays (city15 has it too), which skips stair w603264425.
   - The map does the same 4 m away: its own join has no stair.
   - Once walking is drawn, a walker would rise through the floor there.
3. **Campbelltown n1217564149** walks 283.1 m round by the street.
   - The reVITALise underpass (w1082472581, w1082472583, w1236752026) is `highway=construction` until its `opening_date`, 2026-12-14.
   - The walk shortens at the first bake after the map marks it open. Not visible.
4. **Parliament n1128383762** (Melbourne) walks its escalator passage, 161.5 m (the measure gave 71.3 m from the street above). Nothing left.
5. **Deer Park, Seaholme, Tottenham and Westona** (PW_NEAR_ANY) walk from nodes at ground level near the raised platforms. Their walks skip a climb the map does not draw. Not visible.
6. **Banksia n393464315**: off the main piece: the map.
7. **The measure's start rule.** Where city16 walks further than the measure, the measure started both ends of a stair or escalator over the platform at 0 m. That is not a fault of city16. Sydney: 169 of 587 same-node doors walk more than 5 m further, by a median of 10.3 m. Melbourne: 217 of 531 same-node doors walk more than 5 m further, by a median of 24.6 m. Of all 281 matched doors more than 5 m longer:
   - in 99 the measure's walk was the door's straight line (its start from nodes within 20 m, as at Wollstonecraft);
   - in 37 the measure walked 0 m;
   - 145 were not traced. A Melbourne box, like the North Shore's, would split them.
8. **Melbourne's stops.**
   - **Southland Shopping Centre/Karen St** (bus:20983): n964711955 becomes n1043621028, on Southland's indoor corridor. This is item 1's fault: riders would start inside the centre. Visible once walking is drawn.
   - **RMIT University/Swanston St** (tram:19494) and **Collins St/Swanston St** (tram:19498) take the street's re-cut nodes: n138643138 becomes n174061132, and n2142857172 becomes n110350237. Not visible.
9. **Flinders Street's 53 paid marks**: links the corridors bring inside the paid side. Not traced. Visible once walking is drawn, if a public passage is among them.

## 12 December 2026: walkers along roads and tram tracks in the live walking layer, measured (read only)

Viveka saw people walking along roads and tram tracks. They should cross them, rarely or never walk along them. This section
measures where on the live cities (bake28 with city16, cloned from M's `bake28-live`); nothing was changed or rebaked.
Figures are people-km a weekday: a link's walkers times its length. The live cities walk 6,977,817 in Sydney and 5,213,781
in Melbourne. The worst ten links of each cause, named, are in `docs/active-travel/along/worst.md`.

### Carriageway edges

A walking link on a carriageway's edge has kind `street`, `lane` or `cycleway`. These carry 350,797 people-km in Sydney and
258,104 in Melbourne, 5.0% of walking in each city. The network walks an edge where `facts()` says so:
`fs[side] == 'no'`, or no sidewalk tag on a service road (class 6), or `foot=yes` on a road with no footpath inferred. Each
edge was matched to its road and read against that road's tags.

| cause | Sydney | Melbourne | whose |
|---|---|---|---|
| sidewalk tag says no on this side, **a footpath on the other** | 47,987 | 11,513 | N: a fault |
| sidewalk tag says no on both sides | 49,560 | 16,430 | legitimate, priced by M |
| service road, a laneway (`service=alley` or a lane name) | 107,578 | 121,555 | legitimate, priced by M |
| service road, no mapped path alongside | 102,110 | 79,688 | legitimate, priced by M |
| service road, a mapped path alongside (within the road's width and 10 m, along half or more) | 30,786 | 17,377 | mostly judged already, see below |
| no road matched (slip lanes, short pieces) | 11,990 | 10,722 | not traced |
| other (`foot=yes`, a sidewalk tag of no with the other side untagged, other mixes) | 685 | 732 | |

The fault is the first row. `fs[side] == 'no'` walks the edge, as if no footpath on that side meant none at all. It carries
48,000 people-km in Sydney: 17,878 on classes 2 to 4, 28,212 on residential streets, 1,894 on service roads. Melbourne
carries 11,513. Examples:

- Talavera Road, Macquarie Park (w1513448057, `sidewalk:right=no`, `sidewalk:left=yes`): 6,719 a day.
- Day Street (w196473786, `sidewalk:left=no`, `sidewalk:right=separate`): 8,607 a day.
- Railway Parade, Kogarah, and Hickson Road.
- Melbourne: Collins Street (w215318654, `sidewalk:left=no`, `right=separate`) and Victoria Street (w711611138,
  `sidewalk:both=no`, with mapped footways beside it).

Service roads with a mapped path beside them were judged in earlier rounds (`footway_beside`, `unwalk_beside`, the
75% share). Those that keep their walkers keep them for a reason the rounds accepted: a dead end, a walk 30 m longer, or a
building between. The worst of them is **Central's Railway Colonnade Drive** (w228775945 and w173850343), with 12,172 and 11,584
walkers a day. Its footway runs under the colonnade, and the building test reads the colonnade as a building between them.

On the legitimate rows, 74% of Sydney's edge people-km and 84% of Melbourne's, walkers walk the edge because nothing else
is mapped or inferred. Examples are Melbourne's CBD laneways (Gills Alley, Flinders Court, George Parade) and Sydney's
York Lane and Railway Lane. They are walked along today at no cost above their metres.

### Mapped paths inside the drawn road, and joins laid along it

A link whose middle and both ends lie inside the carriageway as drawn (half its width each side of its line), within
30° of it, at its level, and not at a junction:

- **Mapped footways 1 m or more inside the drawn kerb:** about 20,200 people-km in Sydney and 12,700 in Melbourne. Examples
  are York Street and Harris Street, and Melbourne's King Street (w963120895, drawn 13 m wide, the footway 1.2 m inside).
  The map puts the footway there and the drawing makes the road wider. This is the roads' drawing, neither N nor M.
- **Implied crossings, joins and inferred footpaths lying along a carriageway, 1 m or more inside it:** 7,970 in Sydney
  (crossings 3,125, joins 1,297, inferred footpaths in a neighbouring carriageway 3,548). Melbourne has 6,234. The worst is a
  10 m implied crossing in Erskine Street (13,439 a day) lying 4 m inside along the road. **N's.**

### Cycleways walked against their foot tag

`access()` opens a cycleway to walkers when `segregated` is tagged, whatever `foot` says. Walkers use 167 links in Sydney
(6,281 people-km) and 194 in Melbourne (3,903) on cycleways tagged `foot=no` or `use_sidepath`. Swanston Street's bike
lanes (w448105013 and w1127387470, `foot=use_sidepath`, `segregated=no`) carry 10,492 and 8,191 a day beside the tram
tracks. **N's, a one-line fault:** `yes(foot) or (foot not in NO and segregated in ('yes', 'no'))`.

### Along tram and light rail tracks

A walking link counts where 2 m or more of it lies along a `tram` or `light_rail` line, within 20° of it and at its level:

| | Sydney | Melbourne |
|---|---|---|
| within 1.5 m of the track (on it, inside a tram's swept path) | 112 links, 1.8 km, 5,959 people-km | 1,037 links, 6.2 km, 1,665 |
| within 3 m (beside it, platform walks included) | 264 links, 4.9 km, 20,132 | 2,150 links, 15.7 km, 8,156 |
| of the 3 m: pedestrian malls carrying a track | 10,106 | 2,936 |

Sydney's are mostly malls. George Street's pedestrian ways (w762585943, w843338821, w717453790, w83074980) and
Parramatta's Church Street (w5234031, w5234036) are each one walking link down the middle, where the light rail runs. The page
spreads a mall's walkers over 70% of its width about that line, so they walk on the rails. Melbourne's are Bourke Street
Mall (w39425260, w208555243, 11,584 a day along 175 m), Swanston Street's bike lanes (above), Acland Street, and paths
beside the tram reservations.

`RAIL_ALONG_DEG` is not the cause. It decides where a join may cross a street-running track. The crossings it allows lie
across: crossing links within 1.5 m of a track along it carry 28 people-km in Sydney and about 15 in Melbourne.

### The rule proposed

Roads and tracks are crossed. A road is walked along only where nothing else is: a laneway, a shared zone, or a road with no
footpath on either side, and then at a cost. A tram or light rail track is never walked along.

**N's part (what is walkable, how joins and crossings are laid):**

1. **A sidewalk tag of `no` on one side does not open that edge where the other side has a footpath** (`yes`, `separate`,
   `both`, or one inferred on a road of classes 2 to 5). Walkers cross to the footpath. It stays open where both sides say no.
   A side is kept where closing it makes a dead end or lengthens a walk by more than `BESIDE_DETOUR`, as `unwalk_beside`
   judges service roads. It moves about 48,000 people-km off edges in Sydney and 11,500 in Melbourne.
2. **No walking link lies in a tram's swept path along a track** (the track ±1.5 m, within 20°, 2 m or more).
   - A pedestrian mall carrying a track is walked as two links, one each side of the swept path. Each is laid in the middle of
     its half and carries that half's width, so the page spreads walkers there. The two are joined by crossings at the
     mall's mapped crossings and at doors' joins.
   - A mapped path inside the swept path is not walked where another path runs beside it. Otherwise it is laid just beyond
     the swept path.
   - Joins across a track stay as `RAIL_ALONG_DEG` allows them, laid at 60° or more to it.
   - This moves about 6,000 people-km in Sydney (10,000 with malls within 3 m) and 1,700 in Melbourne (3,000 within 3 m).
3. **Implied crossings and joins are laid across a carriageway, never along it.** One that would lie 1 m or more inside a
   carriageway within 30° of it is re-laid across, or not made where a footpath gives the walk. This moves about 8,000 in
   Sydney and 6,200 in Melbourne.
4. **A cycleway's foot tag closes it to walkers even where `segregated` is tagged.** This moves 6,300 in Sydney and 3,900 in
   Melbourne.
5. Optionally, **a footway under a colonnade counts as beside a service road**: a building with an open ground floor over
   the footway, or a `covered=yes` footway. This moves Central's Railway Colonnade Drive (about 4,300 people-km on its two ways).

**M's part (how a walking link is priced):** walk costs today are metres, slope and stairs, so an edge and a footpath beside
it tie on length.

1. Price walking by kind, as riding is priced (`RIDE_PREF`, `RIDE_STREET`). A carriageway's edge costs more per metre than a
   footpath, more on busier roads. As a starting point to tune: a laneway or shared zone ×1.2, a service road ×1.3, a
   residential street ×1.5, a tertiary road or busier ×2.5. With N's rules the faults close. With M's price, the legitimate
   edges (about 259,000 people-km in Sydney, 218,000 in Melbourne) keep only the walkers with no reasonable way round.
2. The larger request, the walkability factor per link, is the same root. A walk is priced on length alone, so a footpath
   beside a main road and a set-back path along a park tie. The factor is M's price on facts N lays on each link:
   - **Already in the p tiles:** kind, `mapped`, `beside` (the road's class and side), width, lit, covered, bridge or
     tunnel, crossing kind.
   - **N would add:**
     - how far the path lies from the kerb;
     - the road beside's traffic (M's car flows rather than its class);
     - what lies on the far side (park, water, shopfronts, blank walls, car park);
     - tree cover over the link (from `trees.json`);
     - crossings per kilometre.

Nothing in this section is rebaked or changed. The measures are `load35.py`, `cw35.py`, `cw36.py` and `cw37.py`, kept in
N's scratch.

## 12 December 2026, after: walkability features, the design with samples (nothing baked)

On Viveka's "Start N and M", the features of each walking link are designed in
`docs/active-travel/walkability-features.md`:

- **The road beside:** its set-back, class, speed limit and lanes.
- **What lies on each side:** road, green, bush, water, shops, building or blank.
- **Canopy:** the share of the link under trees, and whether it was read from the city's own trees.
- **Surface.**

They go in a new optional section `f` of four bytes a link, which adds about 6% to the p tiles. The samples are Hyde Park
by College Street, Fitzroy Gardens by Wellington Parade, and St Kilda Road by the Domain. In each, the kerbside footpath
carries more walkers than the set-back path beside the park.

The samples also found footpaths inferred in St Kilda Road's medians. Inferred footpaths 20 m or longer lying between two
carriageways carry 8,539 people-km in Sydney and 11,674 in Melbourne. A rule against them is proposed for city17 beside the
roads-and-tracks rule. City17 waits for the go.

## 12 December 2026, evening: city17 baked from 9b2fe53 (rules 1 to 5 of a47a3aa, the median rule, section f)

**The bake.** Both cities are baked from `git archive 9b2fe53` (tools and shared), on city16's state
(`$SP/n14/state2-<city>.pkl`), into a copy of city16 at `web/public/<city>/city17`, under nice. Nothing is pushed, pinned,
packed or uploaded, and nothing in `web/public` is committed.

| city | city16 (meta `v`) | city17 (meta `v`) | time | peak memory |
|---|---|---|---|---|
| Sydney | 5a704689a1 | **b7debc9c5f** | 57 min 2 s | 15.7 GB |
| Melbourne | 3a97f8e353 | **8a33eef90a** | 85 min 31 s | 21.6 GB |

**What is in it** (5160eaf, then 9b2fe53). Each rule is on behind its own switch:
- ONE_SIDED (rule 1);
- TRACK_CLEAR (rule 2), with TRACK_BETWEEN: a point between two parallel tracks, each within 2.4 m, is in the swept path,
  but not on a platform. Without it Bourke Street Mall's east 52 m, which runs between its tracks, stayed whole;
- ALONG_DROP (rule 3), re-laying across as asked. A dead end left by a drop is joined across the carriageway by
  `across_joiner`: probes square to it or 15° or 30° off, so 60° or more to the road, as an unmarked crossing (src `y`,
  3 m wide). A line stays along the road only where no join can be laid, or where a walk lengthens by more than 30 m;
- CYCLE_FOOT (rule 4);
- SIDEWALK_UNDER (rule 5);
- MEDIAN_FOOT;
- FEATURES (section `f`).

**f's road beside (9b2fe53, M's walk48).** It is found by a search of the map, not from `beside`. At each point, of the
carriageways at the link's level whose kerb lies within 25 m with no building between, the busiest class and then the
nearest. "At the link's level" means in a tunnel, on a bridge, or neither, so a viaduct overhead does not count. Where
none lies within 25 m, the nearest kerb within 127 m. Before this, f took the nearest kerb of any class. The first
bakes, from 5160eaf, were stopped 26 minutes in, before their features step.

**compare_city against city16.**
- Sydney: only `p/` (all 4,364 tiles), `stations.json` and `meta.json` differ, and of meta.json only `v`;
  `corridors.json` has the same bytes.
- Melbourne: `p/` (3,769), `stations.json`, `meta.json` (`v` only) and `corridors.json` differ. In `corridors.json`
  only tile 0_-1's list of corridor links changed (187 to 189 ids), where Bourke Street's malls split.
- Every other file has the same bytes in both cities.

**The page with the new tiles.** Every p tile of both cities was read by the page's decoder (`readPTile`) and planned by
`people-plan.ts`, once as baked and once with section f taken out (`$SP/n37/page/page17.ts`). The plans are the same, and
none threw:

| city | tiles | links | streams |
|---|---|---|---|
| Sydney | 4,364 | 2,315,612 | 5,240,302 |
| Melbourne | 3,769 | 3,829,317 | 8,658,053 |

`tests/movement.test.ts` and `tests/people.test.ts` pass with the f fixture (56, 1 skipped). From a full
`git archive 9b2fe53`, the bake's tests pass: 452, with 1 skipped as before.

### The five rules on city17, against the forecasts

People-km a weekday are the live bake28 walkers on the link of the same tile and id (`load17.py`), measured as in
a47a3aa (`cw35` to `cw38`, `rule4.py`). A link city17 lays anew has a new id and counts 0. So for anything re-laid
rather than removed, the figure after is a floor, and the length (km) is the surer measure.

| rule | measure | city | before | city17 | moved | forecast |
|---|---|---|---|---|---|---|
| 1 | edges tagged `sidewalk=no` with a footpath on the other side | Sydney | 47,987 | 38,547 | **9,440** | 48,000 |
| | | Melbourne | 11,513 | 8,033 | **3,480** | 11,500 |
| 2 | walking links along a track, within 1.5 m | Sydney | 5,959 | 2,640 | 3,319 | 6,000 |
| | the same, within 3 m | Sydney | 20,132 | 12,007 | 8,125 | 10,000 |
| | within 1.5 m | Melbourne | 1,665 | 804 | 861 | 1,700 |
| | within 3 m | Melbourne | 8,156 | 3,860 | 4,296 | 3,000 |
| 3 | the bake's own lines inside a carriageway, along it (`cw36` B, mapped 0) | Sydney | 8,922 | 5,928 | **2,994** | 8,000 |
| | | Melbourne | 7,652 | 4,226 | **3,426** | 6,200 |
| 4 | walked cycleways tagged `foot=no` or `use_sidepath` (kind shared) | Sydney | 6,335 (189 links) | 67 (29) | 6,268 | 6,300 |
| | | Melbourne | 3,970 (311) | 61 (119) | 3,909 | 3,900 |
| 5 | Railway Colonnade Drive's edges | Sydney | 4,287 | 2,595 | **1,692** | 4,300 |
| median | inferred footpaths 20 m or longer between two carriageways | Sydney | 8,539 (72 km) | 1,653 (15 km) | 6,886 | 8,539 |
| | | Melbourne | 11,674 (175 km) | 467 (11 km) | 11,207 | 11,674 |

**Where the rules fell short.**
- **Rule 1 moved a fifth of its forecast in Sydney and under a third in Melbourne.** Sydney tested 2,175 sides and
  dropped 642 (78.6 km). It kept 968 for a dead end (181 km), 454 for a longer walk (86 km) and 111 for a stop on them.
  Melbourne dropped 349 of 955, keeping 392 for a dead end. The joiner lays no join across a street's carriageway, but
  the footpath that would serve is on the other side. So any path, driveway or corner reaching the `no` side becomes a
  dead end, and the side is kept. **The mend is committed for city18 (4e7bacc, ONE_ACROSS, on, with tests):** where no
  join is found on its own side, a dead end is joined across the road to the footpath beyond, as rule 3's are. On
  Sydney's CBD box, sides dropped rise from 37 to 43 of 59, and sides kept for a dead end fall from 14 to 4 (those kept
  for a longer walk rise from 8 to 12). It is not in city17.
- **Rule 3 moved about 3,000 in each city against 8,000 and 6,200.**
  - Sydney: of 9,684 lines laid along a carriageway, 7,294 are re-laid across (9,170 crossings), 825 dropped and 1,565
    kept along: 1,141 for a longer walk, 418 with nothing to join to.
  - Melbourne: of 21,195, 17,244 re-laid, 2,156 dropped and 1,795 kept (1,403 for a longer walk, 374 with nothing to
    join to).
  - What `cw36` still counts is mostly implied crossings of a side street inside the main road's carriageway (crossing,
    mapped 0, 1 to 3 m inside: 2,544 people-km in Sydney, 1,511 in Melbourne). They run across the side street, so the
    rule does not take them.
- **Rule 5 reached Railway Colonnade Drive, but the guards kept three of its four sides.** w228775945's right side is
  dropped. Its left side is kept for a longer walk (94 m). Both sides of w173850343 are kept for a dead end. Ruled out:
  the joiner's reach (the footway lies 7 to 10 m from the drive's line) and buildings (no footprint covers it). Still
  untraced.
- **Rule 2 is close to its forecast.** What remains within 3 m is mostly mapped footways and paths beside a track. It
  also includes narrow malls' new side links, which lie outside the swept path but within 3 m of the track.

### George Street's and Bourke Street Mall's link pairs

The full tables are in `docs/active-travel/city17/` (sydney-malls.md, melbourne-malls.md). Each side is laid in the
middle of its stretch, as wide as that stretch. Where another mapped line runs within 3 m of the swept path, the side is
walked on it instead ("served").

| way | on the tracks | left side: laid (m, width) | right side: laid (m, width) | rungs |
|---|---|---|---|---|
| George Street w83074980 | 138.1 m | 138.1 m, 5.36 m | 138.1 m, 5.89 m | 6 |
| George Street w1131909515 | 89.0 m | 89.0 m, 5.35 m | 89.0 m, 4.35 m | 4 |
| George Street w843338821 | 46.5 m | 46.5 m, 4.61 m | 46.5 m, 5.15 m | 3 |
| George Street w169913458 | 56.6 m | 56.6 m, 5.00 m | 56.6 m, 3.17 m | 3 |
| George Street w762585943 | 173.3 m | 47.0 m, 5.00 m; 41.3 m, 1.26 m (84.1 m served) | 47.0 m, 5.28 m; 7.9 m, 4.12 m; 26.3 m, 3.11 m (91.0 m served) | 9 |
| Bourke Street Mall w208555243 | 224.5 m | 224.5 m, 8.35 m | 224.5 m, 5.79 m | 8 |
| Bourke Street w39425260 (no area mapped) | 97.4 m | 97.4 m, 1.0 m | 97.4 m, 1.0 m | 4 |

Sydney splits 11 malls (66 rungs), Parramatta's Church Street among them. Melbourne splits 3 (21 rungs), Acland Street
among them. A mall with no area mapped gets sides 1 m wide, as a fall-back: Bourke Street east of the mall, and Hay
Street's w717453790.

### Section f

| city | links | with a road beside | with its speed limit | under some canopy | read from the city's own trees |
|---|---|---|---|---|---|
| Sydney | 2,315,612 | 2,279,263 (98%) | 1,181,932 (51%) | 159,268 (7%) | 203,875 |
| Melbourne | 3,829,317 | 3,800,628 (99%) | 1,951,127 (51%) | 615,655 (16%) | 3,429,890 |

Sydney's city has 49,564 of its own trees among 17.7 million; the rest are the bake's. So beyond the City of Sydney's
streets, a footpath's canopy is what the bake placed in parks and bush. That is why Sydney's share under canopy is low.

**M's check (walk48): footpaths within 20 m of a trunk, primary or secondary road whose f names that road's class.** The
share is by length (`beside17.py`):

| city | footpaths, km | trunk | primary | secondary | set-back where named, median and 90% |
|---|---|---|---|---|---|
| Sydney | 180,288, 4,109 km | 99% | 97% | 98% | 1.5 m, 6.5 m |
| Melbourne | 251,851, 4,798 km | 99% | 98% | 97% | 2.0 m, 10.5 m |

- **Before 9b2fe53, on the CBD boxes:** Melbourne 73, 87 and 88%; Sydney 86, 74 and 82%.
- **College Street:** all 59 of its footpaths name its class (secondary).
- **Wellington Parade:** 83 of 94 name its class (primary), 8 another main class and 3 a lesser road.
- **Where f names another road,** it is mostly a ground-level motorway ramp within 25 m (King Street Offramp, the Cross
  City Tunnel onramp), which counts as busier.
- **A building between** the footpath and the main road: 469 footpaths in Sydney, 468 in Melbourne.

The three samples with their features are in `docs/active-travel/city17/` (sydney-college-street.md,
melbourne-wellington-st-kilda.md). At Hyde Park, set-back, sides and canopy match the design's prototype to within half
a metre and a few hundredths. At Wellington Parade two set-backs differ, 8.5 m against 2.0 m and 2.5 m against 0.5 m,
because f now names a different carriageway of the road.

### The two gap sources: licences and sizes (checked, nothing downloaded)

| source | licence | size | use |
|---|---|---|---|
| Victoria's speed zones (Department of Transport and Planning) | CC BY 4.0 | 455 MB GeoJSON (November 2026), monthly | can go into a later bake |
| NSW's speed zones (Transport for NSW, Open Data Hub) | Creative Commons Attribution; version unstated in the Commonwealth's catalogue (an older copy says CC BY 3.0 AU) | not read: the Hub refused an automated reader | confirm the version and size on the Hub by hand |
| NSW's urban tree canopy 2022 | the public version is CC BY 4.0: a mesh-block summary, 140 MB zipped | | too coarse to say whether a path is shaded. The canopy itself (polygons, raster) is restricted under the OEH licence |

So until M's fit shows the limit matters, an unknown speed limit is left for M's 50 km/h default. Bit 7 of f's byte 3
says whether a link's canopy was read from the city's own trees.

### After-launch items

- **Rule 1's across joins (ONE_ACROSS, committed in 4e7bacc), for city18.**
- **Railway Colonnade Drive's three kept sides:** trace the dead ends of w173850343.
- **Medians wider than the median rule's 3 m reading.** St Kilda Road keeps inferred footpaths in a median about 6.4 m
  wide, between a 5 m and an 8.5 m carriageway (-37.82745, 144.97132).
- **Malls with no area mapped get 1 m sides** (Bourke Street east of the mall, Hay Street w717453790).

**To M:** the network is city17, meta `v` **b7debc9c5f** (Sydney) and **8a33eef90a** (Melbourne), in
`web/public/<city>/city17` in N's worktree. Section f is described in `docs/active-travel/walkability-features.md`, and
`ptile.features_of` decodes it.

## 12 December 2026, late: city18 baked from 4e7bacc (rule 1's dead ends joined across the road)

**The bake.** city18 is city17 with one change, ONE_ACROSS (4e7bacc, on). Where rule 1 drops a side tagged
`sidewalk=no` and a path, driveway or corner reaching it would be left a dead end, and no join can be laid on its own
side, the dead end is joined across the road to the footpath beyond. The join is an unmarked crossing (src `y`), laid
by rule 3's `across_joiner`. In city17 such a side was kept. Both cities are baked from `git archive 4e7bacc` on
city16's state, into a copy of city17 at `web/public/<city>/city18`, under nice. Nothing is pushed, pinned, packed or
uploaded, and nothing in `web/public` is committed.

| city | city17 (meta `v`) | city18 (meta `v`) | time | peak memory |
|---|---|---|---|---|
| Sydney | b7debc9c5f | **0ab8bdfb53** | 47 min 32 s | 18.4 GB |
| Melbourne | 8a33eef90a | **e1ec7cc436** | 71 min 44 s | 20.9 GB |

**Checks.**
- **compare_city against city17:** only `p/` (259 tiles in Sydney, 162 in Melbourne) and `meta.json`'s `v` differ.
  `stations.json`, `corridors.json` and every other file have the same bytes.
- **The page with the new tiles:** `readPTile` and `people-plan.ts` read every tile the same with and without section
  f, and none threw. Sydney: 4,364 tiles, 2,316,092 links. Melbourne: 3,769 tiles, 3,829,507 links.
- **Tests:** from a full `git archive 4e7bacc`, the bake's tests pass: 457, with 1 skipped as before. Five of them are
  rule 1's across joins (`test_one_sided.py`).
- **The other rules are unchanged:** rules 2 to 5, the medians and f's road beside match city17's figures to within a
  few links (rule 2 within 1.5 m: 2,640 and 804 people-km; f names the main road's class for 97–99% of footpaths in
  both cities).

### Rule 1 on city18

People-km a weekday on edges tagged `sidewalk=no` with a footpath on the other side, measured as before (`cw37`):

| city | live (bake28) | city17 | city18 | moved, city18 | forecast |
|---|---|---|---|---|---|
| Sydney | 47,987 | 38,547 | 32,317 | **15,670 (33%)** | 48,000 |
| Melbourne | 11,513 | 8,033 | 6,519 | **4,994 (43%)** | 11,500 |

Rule 1's report:

| city | sides tested | dropped | kept: a dead end | kept: a longer walk | kept: a stop on it |
|---|---|---|---|---|---|
| Sydney, city17 | 2,175 | 642 (78.6 km) | 968 (181 km) | 454 (86 km) | 111 (41 km) |
| Sydney, city18 | 2,175 | 1,031 (131.4 km) | 185 (31 km) | 844 (184 km) | 111 (41 km) |
| Melbourne, city17 | 955 | 349 (47.4 km) | 392 (67 km) | 186 (36 km) | 28 (14 km) |
| Melbourne, city18 | 955 | 509 (66.8 km) | 97 (19 km) | 321 (64 km) | 28 (14 km) |

So the across joins did what they were for: sides kept for a dead end fell by four fifths. But half the sides they
freed are now kept by the next guard, a longer walk. This guard keeps a side where, without it, a walk from one of its
nodes to any node within BESIDE_REACH (250 m) lengthens by more than BESIDE_DETOUR (30 m).

Where rule 1's remaining people-km lie, by why their way's sides were kept (`worst18b.py`):

| why kept | Sydney | Melbourne |
|---|---|---|
| a longer walk: beyond the search (longer than 280 m without it) | 15,912 | 2,598 |
| a longer walk: 30 to 60 m longer | 5,410 | 1,320 |
| a longer walk: over 60 m longer | 1,126 | 338 |
| a station, stop or wharf on it | 5,221 | 969 |
| a dead end | 4,392 | 1,234 |
| not tested, or dropped | 256 | 60 |
| **all** | **32,317** | **6,519** |

**What the longer walks are.** I traced the CBD box's kept sides with an instrumented copy of 4e7bacc (in N's scratch
folder, not committed). The walks are real detours, not a fault in the search. A side tagged `no` often carries the
only link between two pieces of the network on its side of the road: a lane's mouth and a path, say. The footpath
opposite reaches them only by way of the next junction's crossings. For example:
- Day Street (w196473786, secondary, `sidewalk:left=no`): two nodes 5 m apart become 167 m apart.
- Darling Drive (w289960252, tertiary): a walk of 205 m becomes 340 m.
- Cleveland Street (w1388130647, primary): a walk of 35 m becomes 110 m.
- Gallimore Avenue, Pyrmont (w16362345): a node 166 m away is no longer reached within the search.

ONE_ACROSS joins only a node left a dead end. These nodes are not dead ends: they keep another link, but they lose
their short way to the rest of the network.

**The next mend (not made): rule 1 crossing where the walk lengthens.** Where dropping a side lengthens a walk beyond
BESIDE_DETOUR, lay a crossing from the node at the walk's start across the road to the footpath opposite, as ONE_ACROSS
does for a dead end, and measure again. Keep the side only where no crossing can be laid, or where the walk still
lengthens. Real walkers on a side with no footpath cross where they need to, so this is the closer model. It could
take most of the 15,900 people-km beyond the search in Sydney and the 2,600 in Melbourne, and some of the 30-to-60 m
band. The sides kept for a stop on them stay kept, by design.

**To M:** the network is now city18, meta `v` **0ab8bdfb53** (Sydney) and **e1ec7cc436** (Melbourne), in
`web/public/<city>/city18` in N's worktree. Section f is as in city17.
