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
signals, and a few more). A new layer keeps station entrances, platforms, stations, stops and wharves (`STOP_TAGS`).
`junctions.py` hands on the crossings it already keeps (`J.crossings`); what it draws is unchanged.

**The network** (`tools/bake/paths.py`). `bake.py` calls `paths.bake(itself, OUT)` once every other tile is written, and lists
what comes back in `meta.json`'s `tiles.p`. The module's docstring and its parameters (each with a comment) say what it does;
in brief:

- *Mapped paths*: OpenStreetMap's footways, paths, cycleways, steps, pedestrian streets, tracks and crossings, with walking
  and riding allowed from their tags (`access`), a kind from their tags (`mapped_kind`), width, lit, sealed, bridge and
  tunnel. A mapped path is cut where it shares a vertex with another, so a network of mapped ways is joined where it is
  joined on the map.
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
  service lane, or `sidewalk=no`), people walk on that edge too: the riding link there is also a walking one.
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
