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
  service lane, or `sidewalk=no`), people walk on that edge too: the riding link there is also a walking one. A motorway or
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
