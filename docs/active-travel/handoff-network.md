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
