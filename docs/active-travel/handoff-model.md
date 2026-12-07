# Workstream M, the model: hand-over

Branch `claude/active-travel-m-model-9ebb9c`, cut from the plan branch at 7df8bfb and brought up to it at bebe8ad. Nothing
is pushed, merged or deployed; no key and no `.env*` file was read; no server was started. The weeks were written into
clones in this worktree, never into N's worktree or the main checkout: of N's first bakes (`web/public/<city>/city`,
Melbourne d869a81180, Sydney cc98eb8ec4) and of N's second, the bakes N's note of 8 December names
(`.geo/<city>/movement/bake2-city`, Melbourne 30281ba2ee, Sydney 7eae6431e1). The results are the second bakes'; the
first bakes' are given beside them.

## In short

The model is built and has run on both cities, on N's first bakes and on N's second. The weeks are written into clones of
the bakes and proved, and `validate.ts` passes both `movement.json` files and `parameters.json`. Against the plan's test,
Sydney's walking comes near the literature: 51% of the sites the fit was not shown are within a factor of two, 71% within
three. Melbourne's walking falls well short of it (29% and 47%), and riding in both cities is between the two. The
busiest links are the streets and paths a resident would name. The Harbour Bridge's cycleway comes within ×1.09 and its
walkway within ×1.48. Each council's walks held to the survey come within 20% of its total; the whole model's walks, with
the walks the fit adds, do not. Nothing was tuned after the test: the findings below are the model's.

| The plan asks | Melbourne | Sydney |
|---|---|---|
| Both cities have a typical week | yes: 3,528,032 walking links in 48 classes, 947,251 riding links in 24 | yes: 2,027,162 walking links, 617,487 riding |
| The ten busiest walking and riding links are places a resident would name | yes (below) | yes (below) |
| Each council's walking trips within 20% of its survey total | the components held to the survey: 31 of 31 (×0.95 to ×1.12). With the walks the fit adds (lunch, between shops, the places visitors go) at their origins: none (×1.48 to ×4.00) | held: 33 of 33 (×0.94 to ×1.06); with the fitted walks: none (×1.30 to ×6.74) |
| The Harbour Bridge within ×2 | | cycleway 1,600 an average day against the State's 1,464 (×1.09); walkway 5,284 against 3,562 (×1.48) |
| The table of the test in `movement.json` and here | `fit`, and below | the same |
| Where the model is worst, on a map | `docs/active-travel/model-maps/`, below | the same |
| Only `w`, `r`, `meta.json`'s `v` and `movement` change | yes, by `write.prove` and again by an independent check | yes |

The councils' check is met for what the survey holds and not for the whole. The walks the fit adds are short (β 2 a km,
800 m reach, as Sevtsuk's), so the city's kilometres stay at the survey's while their trips run over it: the survey holds
the kilometres, not the count of trips. By council the kilometres come within 20% of the survey's in 26 of Melbourne's 31
(Bayside ×0.74 to the City of Melbourne ×2.97) and 24 of Sydney's 33 (Inner West ×0.68 to Hawkesbury ×2.29). A council's
kilometres here are those on its links and the survey's are its residents', so a centre that people come into stands
above. Riding by council: Melbourne 8 of 31 (Cardinia ×0.37 to Darebin ×2.67), Sydney 25 of 33 (Wollondilly ×0.58 to
the City of Sydney ×1.47).

## Results

These tables are the first round's code (4dd0d10) on N's second bakes. The review's mends change them (Sydney's riding,
for one, from 48 to 63 of 110 within ×2 with the junctions' arms), and the mend that sets a count against one piece of
each line changes them most ("The mend: one piece of each line", below). N's third bake, run with every mend, replaces
them.

On N's second bakes: Melbourne network df09d54cbc (city 30281ba2ee, written ba0e060720), Sydney f7047bcaf9 (city
7eae6431e1, written 6e5a7571cb). Every figure is in `.geo/<city>/movement/model/report-<network>.json`.

**The two bakes.** N's second bakes laid the malls down their middles at their width and gave the stations their nodes;
46 of Sydney's tiles and 37 of Melbourne's changed. The test moved little:

| Left out with their neighbours, within ×2 (×3) | First bakes (e7c44749e1, d99ae04c25) | Second bakes |
|---|---|---|
| Melbourne walking, 187 sites | 52 (81) | 55 (87) |
| Melbourne riding, 63 | 25 (33) | 23 (32) |
| Sydney walking, 123 | 63 (88) | 63 (87) |
| Sydney riding, 110 | 48 (67) | 48 (67) |
| Harbour Bridge cycleway, an average day | 1,608 (×1.10) | 1,600 (×1.09) |
| Harbour Bridge walkway | 5,349 (×1.50) | 5,284 (×1.48) |

### The test

Sites the fit was not shown, people on an average weekday. "Left out" are the fitted sites, each predicted by a fit that
left it out together with its neighbours within 250 m; the other rows were never shown to any fit.

| Melbourne, walking (sum form kept) | Sites | Within ×2 | Within ×3 | Median model/count |
|---|---|---|---|---|
| left out with their neighbours | 187 | 55 (29%) | 87 (47%) | 0.35 |
| Kings Domain and St Kilda Road, chosen before fitting | 22 | 7 (32%) | 15 (68%) | 0.42 |
| Casey, far from a centre | 6 | 1 (17%) | 2 (33%) | 0.51 |

| Melbourne, riding (sum form kept) | Sites | Within ×2 | Within ×3 | Median |
|---|---|---|---|---|
| left out with their neighbours | 63 | 23 (37%) | 32 (51%) | 0.56 |
| Super Tuesday 2017, a check | 46 | 24 (52%) | 29 (63%) | 0.51 |
| the State's counters more than 4 km out | 29 | 20 (69%) | 23 (79%) | 1.16 |
| Kings Domain and St Kilda Road | 2 | 0 | 0 | 8.67 |

| Sydney, walking (sum form kept) | Sites | Within ×2 | Within ×3 | Median |
|---|---|---|---|---|
| left out with their neighbours | 123 | 63 (51%) | 87 (71%) | 0.79 |
| the State's old cycle counters (walkers on shared paths) | 9 | 2 (22%) | 4 (44%) | 4.35 |
| one City of Sydney automatic counter, chosen before fitting | 1 | 0 | 0 | 0.22 |

| Sydney, riding (sum form kept) | Sites | Within ×2 | Within ×3 | Median |
|---|---|---|---|---|
| left out with their neighbours | 110 | 48 (44%) | 67 (61%) | 0.54 |
| the State's old cycle counters | 34 | 6 (18%) | 13 (38%) | 3.61 |

**By band of volume**, left out with their neighbours: sites, within ×2, within ×3, and how many the model over-states.
The bands are people a day at the site on an average weekday.

| Walking | Melbourne | Sydney |
|---|---|---|
| under 300 | 16, 5, 8, 12 | |
| 300 to 1,000 (Sydney: under 1,000) | 26, 12, 17, 9 | 10, 1, 2, 9 |
| 1,000 to 3,000 | 40, 16, 20, 11 | 17, 9, 15, 8 |
| 3,000 to 10,000 | 56, 15, 29, 6 | 47, 26, 34, 16 |
| 10,000 to 30,000 | 47, 7, 12, 1 | 25, 17, 23, 9 |
| over 30,000 | 2, 0, 1, 0 | 24, 10, 13, 4 |

| Riding | Melbourne | Sydney |
|---|---|---|
| under 300 | 14, 1, 5, 7 | 43, 13, 21, 9 |
| 300 to 1,000 | 19, 10, 10, 7 | 46, 21, 28, 14 |
| 1,000 to 3,000 | 27, 10, 15, 3 | 20, 14, 18, 8 |
| 3,000 to 10,000 | 3, 2, 2, 0 | 1, 0, 0, 0 |

**The two forms against the survey's kilometres.** The plan asks for the sum and the log form to be compared on the
sites left out. The log form is the closer to the counts in three of the four, and lays 2 to 26 times the kilometres the
survey's residents walk or ride; the model keeps the sum form (`KM_WITHIN`, fault 5).

| | Sum: left out within ×2 | Sum: weekday km / survey | Log: left out within ×2 | Log: weekday km / survey |
|---|---|---|---|---|
| Melbourne walking | 55 of 187 (29%) | ×1.00 | 85 of 187 (45%) | ×19.5 |
| Melbourne riding | 23 of 63 (37%) | ×1.00 | 20 of 63 (32%) | ×2.21 |
| Sydney walking | 63 of 123 (51%) | ×1.00 | 83 of 123 (67%) | ×25.8 |
| Sydney riding | 48 of 110 (44%) | ×1.00 | 83 of 110 (75%) | ×3.77 |

**Carried over.** Sydney's sites scored with Melbourne's fit, before any was let in: walking, sum form 58 of 133 (44%)
within ×2 (median 0.64), log 63 of 133 (47%); riding, sum 52 of 180 (29%, median 0.50), log 88 of 180 (49%). Sydney's own
fit then takes Melbourne's scales only for the bands its counts do not reach (walking: night; riding: night, midday, late,
Saturday, Sunday).

**Against the literature.** Sevtsuk's own parameters on central Melbourne, left out the same way, came within a factor of
two at 62% of the counters in the log form and 71% in the linear (the first test, below). Sydney's walking (51%, and 71%
within three) is near that; Melbourne's (29%) is not, and the gap is in the busy centre: of the 49 sites counting more
than 10,000 a day, 7 are within a factor of two and 48 are under-stated. That is a finding, not a reason to tune (below).

### The busiest links

People on an average weekday, both ways, after the correction toward the counts; the place is the nearest count site or
stop the report knows, and the ten are at least 150 m apart.

| | Melbourne, walking | Sydney, walking |
|---|---|---|
| 1 | Swanston St at the Town Hall, 38,014 | Park St, George St to Pitt St, 62,369 |
| 2 | Swanston St at QV, 34,430 | Pitt Street Mall, 62,369 |
| 3 | Collins St at Spencer St, 28,244 | Market St, York St to George St, 44,101 |
| 4 | the Yarra Promenade, east, 25,581 | Circular Quay East, 44,101 |
| 5 | Bourke Street Mall, 24,346 | George St, Barlow St to Hay St, 41,971 |
| 6 | Elizabeth St at 124, 23,169 | George St, Goulburn St to Liverpool St, 39,944 |
| 7 | the Yarra Promenade, west, 23,169 | Druitt St, Clarence St to York St, 34,430 |
| 8 | Swanston St at Flinders La, 19,007 | George St, Barlow St to Hay St, 29,678 |
| 9 | Bourke St at Spencer St, 18,088 | Martin Place, Castlereagh St to Pitt St, 28,244 |
| 10 | Melbourne Central, 17,215 | George St at Park St, crossing, 28,244 |

| | Melbourne, riding | Sydney, riding |
|---|---|---|
| 1 | the Capital City Trail, 4,751 | Pyrmont Bridge at Murray St, 4,992 |
| 2 | Footscray Rd's path at Dudley St, 3,197 | Liverpool St's cycleway at George St, 3,897 |
| 3 | the Capital City Trail at Harbour Esplanade, 2,755 | Pyrmont Bridge, 3,359 |
| 4 | St Georges Rd's path at Gadd St, 2,622 | Moore Park at Oxford St, 3,197 |
| 5 | near Lygon St and Brunswick Rd, 2,496 | Anzac Pde at Moore Park Rd, 3,042 |
| 6 | St Georges Rd's path at Bird Ave, 2,496 | Pyrmont Bay, 2,895 |
| 7 | St Georges Rd's path at Gladstone Ave, 2,496 | Anzac Pde at Cleveland St, 2,755 |
| 8 | St Georges Rd's path at Normanby Ave, 2,496 | Liverpool St at George St, 2,755 |
| 9 | near Nicholson St and Holden St, 2,375 | Oxford St at Bourke St, 2,622 |
| 10 | near Park St and Amess St, 2,375 | Liverpool St at College St, 2,375 |

### Where the model is worst

The maps colour every site the fit was not shown by the model over its count, from deep blue (an eighth of the count or
less) through white (right) to red (eight times or more), and name the fifteen furthest off. Grey lines are the streets.

| | Whole city | Within 4 km of the centre |
|---|---|---|
| Melbourne, walking | ![](model-maps/melbourne-walk.png) | ![](model-maps/melbourne-walk-centre.png) |
| Melbourne, riding | ![](model-maps/melbourne-ride.png) | ![](model-maps/melbourne-ride-centre.png) |
| Sydney, walking | ![](model-maps/sydney-walk.png) | ![](model-maps/sydney-walk-centre.png) |
| Sydney, riding | ![](model-maps/sydney-ride.png) | ![](model-maps/sydney-ride-centre.png) |

What the maps show:

- **Both centres are blue.** Nearly every counter in Melbourne's Hoddle Grid and along Swanston Street is under-stated,
  most by a half to an eighth; the busiest are the worst: Bourke Street Mall counts 21,860 a day, the fit that left it
  out laid 1,169. Sydney's core is the same on a smaller scale (George Street at Park Street 67,071 against 3,373;
  Circular Quay 36,212 against 1,741), and the ring round it, from Glebe and Newtown to Surry Hills, is mostly red:
  over-stated.
- **Sites the model lays nothing on.** Six walking sites in Melbourne read zero: the Southern Cross Bridge's crossing
  (17,033 a day), Swanston Street's path on the right-hand side (17,437), Arden Station's steps, the Edge at the marina
  (two), a crossing of St Kilda Road (93); in Sydney, Craigend Road's south side (582) and the walking path at Jubilee
  Park (3,354). Each lies on a way beside another that carries the route (a path beside an inferred footpath, steps
  beside a ramp). A route takes the cheaper of two parallels, the noise of 15% does not move it to one a few metres
  dearer, and the counter counts the one carrying nothing. Riding: Swanston Street's road at the top (1,329), Moreland
  Street in Footscray (137) and two quiet crossings.
- **Quiet sites over-stated, far ones most.** The State's old cycle counters on outer cycleways (the M4 Cycleway at
  Holroyd, 7 a day; Crestwood Reserve, 2; the Olympic Park to Parramatta cycleway, 28) are over-stated 40 to 125 times;
  the model's riding is nearly all recreation (below), and recreation goes to parks and shore. Casey's Cranbourne
  counter counted under one person a day over its year and the model lays 2,228 there. Under 300 a day, 12 of
  Melbourne's 16 walking sites are over-stated, and under 1,000, 9 of Sydney's 10: as in every published model, the
  quiet links are where it is least sure.
- **Riding into the city from the west.** The Capital City Trail at Footscray Road counts 2,006 riders a day; the fit
  that left it out laid 6. Its riders come from the west to the city, which is riding to work, and the fit gives riding
  to work no weight (below). The Captain Cook Bridge's cycleway counts 144 and the model lays 6 on it, carrying the
  route on the shared path beside it (fault 11).

### Findings

1. **Melbourne's walking is worse than the literature, and the survey's kilometres are why.** Held to VISTA's
   kilometres over the whole city, the fit cannot raise the walks in the centre without raising them everywhere their
   component reaches (the walks between shops run along every strip in the suburbs), so the centre stays at a third of
   its counts. Unheld, the log form reaches 45% within ×2 and lays 20 times the survey's kilometres. The plan says the
   survey totals "hold the suburbs"; held on the suburbs' councils alone, the centre's walks could rise to its counts.
   That is a change to the constraint the plan sets and is left for the orchestrator or Viveka. Why Sydney's walking,
   under the same constraint, comes near the literature was not established.
2. **Riding fits only recreation.** Melbourne's fit gives riding to work and to shops a scale of zero in every band and
   carries all riders as recreation (scales 1.4 to 4.3); Sydney's the same, but for riding to shops in the evening. G's
   journeys to work (simulated until TableBuilder's table arrives) lay at scale one 10 to 20 times the counts on the
   centre's streets and too few on the trails into it, so any weight on them costs the fit more than it gains. The
   riding week's shape through the day comes from the scales by band (morning heavy in Melbourne, evening in Sydney),
   and its `daylight` share is about one in most riding classes. TableBuilder's pairs may change this.
3. **Links that carry nobody.** Within 1.5 km of the centre, 32% of Melbourne's walking links (19% of their length) and
   26% of Sydney's (16%) carry fewer than one person in twenty weekdays (volume byte 0); for riding 56% (49%) and 34%
   (32%). Most lie beside a parallel that carries the route (the sites that read zero, above). A route model with noise
   does not spread people across a street's several mapped ways; a crowd does.
4. **Quiet sites over-stated** (the bands above), as in the literature.
5. **Riding dead ends.** Sydney's network has 6,910 links where riding stops and walking goes on, Melbourne's 8,462. The
   model lets a rider walk a bicycle up to 30 m (fault 8); N may prefer to open the Harbour Bridge's south end in the
   bake (tile −1_1, links 872803810, 1203589280, 422073145). With fault 10 mended the State's old counter on the bridge's
   cycleway reads 3,259 against 1,802 (×1.81) and the City's count at Upper Fort Street 964 against 1,214.

## What was built

All of it is in `tools/movement/`, beside G's and S's code and touching none of it, and in nothing of N's:

| File | What |
|---|---|
| `model.py` | the command: loads, fit, week and write, for one city (`--box` for the centre alone, which never writes) |
| `modellib/network.py` | the baked city's `p` tiles read into arrays: links by tile and id, nodes by key and point |
| `modellib/assign.py` | the bounded searches and the sums over their trees (`_accum.c`, compiled once into `.geo/`) |
| `modellib/trips.py` | G's trip ends and S's stops as masses |
| `modellib/components.py` | the components: what each carries, its decay, reach and rhythm, held to the survey or fitted |
| `modellib/loads.py` | each component laid on the network, cached under a hash of what it depends on; the stops' decays |
| `modellib/counts.py` | C's counts matched to the links they count |
| `modellib/fit.py` | the two forms, the test with neighbours left out together, the held-out sites, the bands of volume |
| `modellib/week.py` | each link's hours, the correction toward the counts, the classes, the tide, the bytes |
| `modellib/write.py` | the step after the bake: `w` and `r` replaced, `movement.json`, `meta.json`, and the proof |
| `modellib/report.py` | the busiest places, the councils against the survey, the kilometres against the survey, the Harbour Bridge, the maps of the worst sites |
| `modellib/params.py` | the model's lines in `shared/movement/parameters.json` (`model`): the decays it found and the choices it made |
| `sevtsuk.py` | the first test: Sevtsuk's parameters on central Melbourne |
| `tests/test_model.py` | thirty tests on networks made in the test |

### The model

**Components.** Each is a mass of trips at origins, sent to destinations in reach in proportion to their weight times
exp(−βd) (production-constrained, as Sevtsuk spreads his), and laid along the routes. Searches are scipy's Dijkstra, bounded
by the component's reach, on the mode's network: walking on Tobler's cost of slope with steps at their own speed, riding on
time at the slope's speed times a preference for the kind of way (`parameters.json` `model.ridePreference`, assumed). Each
batch of origins draws every link's cost times a factor between 1 and 1.15, so routes spread over those up to 15% longer than
the shortest, which approximates Sevtsuk's enumeration of them (`model.routeNoise`).

| Component | From → to | β per km, reach | Held or fitted |
|---|---|---|---|
| `walk.school` | residents × VISTA's walks a person (by council; Sydney the HTS) × the share for education and escort → enrolments | found: VISTA's mean 784 m (Melbourne 11.97; the mean cannot fall below about 800 m, everyone's nearest school being that far), 3 km | held to the survey |
| `walk.errands` | the same, shopping, personal business, social, delivery, other → shops and food | found: VISTA's mean 815 m (Melbourne 3.42), 2.5 km | held |
| `walk.recreation` | the same, recreation → parks, beaches, shore and tracks (a metre counted as 20 m² of park, assumed) | found: VISTA's mean 1,064 m (Melbourne 2.32), 4 km | held |
| `walk.work` | the Census's walkers to work by home, twice → work cells, by G's journeys between 500 m units | 1.19 (VISTA) within a unit pair, 4 km | held |
| `walk.rail`, `.tram`, `.bus` | S's alightings and boardings by band of the day → homes and jobs, and back | found: Daniels and Mulley's median 749 m to a train, the report's mean 480 m to a bus or tram (Melbourne 1.86, 2.83, 3.08 on the second bake, rail 1.80 on the first; Sydney 1.30, 2.83, 2.38), 2 km from a station, 1 km from a stop | fitted by band |
| `walk.lunch` | jobs → food and shops | 2 (Sevtsuk), 800 m | fitted |
| `walk.amenity` | shops and food → shops and food | 2 (Sevtsuk), 800 m | fitted |
| `walk.visitors` | the places visitors go → one another, and food at a tenth | 1.05 (VISTA, G), 2 km | fitted |
| `ride.work` | the Census's riders to work by home, twice → work, by G's journeys between 1 km units | 0.2 (Iacono), 15 km | fitted |
| `ride.errands` | residents × VISTA's rides a person × the share for errands → shops and food | found: VISTA's mean 3.30 km (Melbourne 0.563), 8 km | fitted |
| `ride.recreation` | the same, recreation → parks, shore and tracks | found: VISTA's mean 5.53 km (Melbourne 0.337, giving 5.43; the reach stops it), 15 km | fitted |

Every component has its survey's rhythm through the day (VISTA's trips by hour for its purposes; the retail rhythm for the
stops and the walks from work) and its weekend level against a weekday. Sydney's riding borrows VISTA's rates, since the
Household Travel Survey keeps bicycles inside `other`.

**Scales.** A held component's scale is one. Each fitted component has a scale for each band of the day (night 0–7, morning
7–10, midday 10–16, evening 16–19, late 19–24, Saturday, Sunday), fitted to the counts over the hours each site counted,
weighted by 1/√count and by two thirds for each year of the count's age. The sum form is non-negative least squares; the log
form is the paper's regression, log count on log(1 + load) of each fitted component and of the held ones together. Sydney
fits its own scales; a band with fewer than eight counted sites takes Melbourne's (Sydney's bicycle counts cover 6–9 am and
4–7 pm only), and Sydney's sites are scored with Melbourne's fit first, before any is let in.

**The test.** Each fitted site is predicted by a fit that left out every site within 250 m of it, itself included
(`fit.training`): no neighbour vouches for it. Sites chosen before fitting are predicted by the fit on all the others:
Casey's, the State's bicycle counters more than 4 km from Melbourne's centre, all of Sydney's old State cycle counters, a
block of Melbourne's count lines south of the river (Kings Domain and St Kilda Road), one City of Sydney automatic counter,
and Super Tuesday 2017 as a check. Bike sheds count bicycles parked, not a flow, and are never compared. Out of the fit and
the test alike (`fit.thin`): count lines of fewer than 60 days, cross-sections counted in part, and a pedestrian counter
recording fewer than ten people an average weekday, which was not counting (Casey's Cranbourne High Street, 0.46; the next
fewest of either city's walking sites is 27). Beside every score stand a baseline, the other sites' median count (in logs)
scored the same way, left out the same way (`fit.baseline`), and Spearman's rank correlation of model and count. The bands
of volume are the model's people on an average weekday at the site, what the page knows of a link and looks its record up
by. The form kept is the one within a factor of two at more of all the sites the fit was not shown.

**The week.** Each link's hours, each way, for a weekday, a Saturday and a Sunday: the fitted scales on the components'
loads, spread over the band's hours by the component's rhythm (the stops' by S's hourly alightings and boardings). Then the
correction toward the counts (`week.correct`), from the counts the fit would take (not thin, not a bike shed or the
check; a site held out for the test is a count all the same). Each count has a strength, its weight in the fit by its age
(a third less a year), in full within a year of the newest count (`fit.strength`). At each site the ratio of count to
model over the hours it counted pulls the links within 1 km along the network toward it, in logs, as strongly as the
strength times exp(−d/250 m): its own links to the ratio itself (basis observed where the strength is one, the count's
week; tied otherwise), the links round them to the ratio held between ¼ and 4 and moved toward the count, never past it.
Where several counts reach a link their pulls blend as odds against the model's one, whatever their order: the newer
and nearer weigh more, and the correction runs on without a jump from one counter to the next. Where counts carry a link
in full they alone decide it, the newer weighing more. A counted site whose links the model laid nothing on carries its
count all the same, in the shape of the mode's week (`week.lay`). Basis tied where the counts' share of a link's figure
is at least 0.1. Links are clustered by their week (k-means on the three days' shares and the weekend levels;
48 classes for walking, 24 for riding); a class's tidal values are the slope of each hour's share heading along a link on
the share in the morning peak, over its members, so that R's `0.5 + (tide − 0.5) × tidal[h]` gives the hour's split.

### How to run it

```
.geo/venv/bin/python tools/movement/model.py melbourne --stage all --parameters
.geo/venv/bin/python tools/movement/model.py sydney --stage all --parameters
.geo/venv/bin/python tools/movement/sevtsuk.py                  # the first test, Melbourne only
npx tsx tools/movement/validate.ts web/public/<city>/city/movement.json shared/movement/parameters.json
```

On this Mac, from nothing cached: Melbourne about 25 minutes, Sydney about 15 (ten processes); from cached loads, two to
three minutes each. `--parameters` writes the decays the model found and the choices it made into
`shared/movement/parameters.json`'s `model` section, leaving every other line as it was.

Melbourne first: Sydney borrows Melbourne's scales for the bands its counts do not reach, and is scored with Melbourne's fit
before its own sites are let in. `--city-dir` points at a baked city elsewhere (default `web/public/<city>/city`).
`--stage loads` lays the trips only, `fit` fits and tests, `week` makes the weeks and `movement.json` into
`.geo/<city>/movement/model/` without touching the city, and `write` (or `all`) writes them into the city.

**After a rebake** the same command is enough. A link is known by its tile and its id; two link ends are one node only when
their keys are equal and their end vertices are the same point (N's rule). Every cached load and decay is named by a hash of
the network's version, the component, the decay, the trip ends' files (their sizes and times and both manifests' dates),
what the mode's routes cost (its graph: every constant of walking's and riding's costs and of the pushes) and the survey
totals the origins and the decays' targets come from (both cities' `totals.json`; `loads.inputs_key`), so a new bake, a new
run of `ends.py` or of `stops.py`, a changed cost or a changed survey makes them again and nothing stale is read. The network's version is
a hash of what the model reads of the tiles (every section but `w` and `r`), not the city's `v`, which the write step
changes: a rerun on a city the model has written reads its caches.

**When TableBuilder's table arrives** (G's hand-over, "For Viveka"): rerun `tools/movement/ends.py` for the city, then the
model. Walking and riding to work are laid on G's journeys between units (`od_walk_500m`, `od_ride_1000m`): each home cell
sends its walkers to the work cells of each unit in proportion to the unit pair's journeys, whatever the distance (the
`pair` columns of `assign.run`). Until the table is saved those journeys are G's gravity model's (simulated); once it is
saved they are the Census's own pairs (observed), and the model takes them in with no change of code. What changes then:
the work component's load, its share in each class, and the test's figures for walking to work; the report names the
journeys' source and standing (`components[].load.pairs`).

### The step after the bake

The model does not change `tools/bake/paths.py`. It reads the baked `p` tiles, replaces sections `w` and `r` only, through
the bake's own codec, and writes `movement.json` and `movement.json.gz` beside the tiles, naming the first in `meta.json`
as `movement`. Links a mode may not use keep the bake's zero week. It recomputes the city's version as `codec.py` does, over
the same files with `movement.json` after them, so the page fetches the new tiles. Every write is proved before it is kept
(`write.prove`): in every `p` tile the decompressed bytes outside `w` and `r` are the bytes that were there, header
included; no other file of the city changes; `meta.json` changes only in `v` and `movement`.

The bake should call it after `codec.py`:

```
.geo/venv/bin/python tools/movement/model.py <city> --stage write
```

and `codec.py`'s `extra` list should take `movement.json` beside `trees.json`, so that a later run of `codec.py` keeps it in
the version.

## The first test: Sevtsuk's parameters on central Melbourne

`tools/movement/sevtsuk.py`, before anything was tuned: the paper's components (homes to jobs, amenities to amenities,
jobs to food, homes and jobs to parks, stations to jobs, tram stops to jobs and homes), its decay (exp(−2d) per km, 1 from
stations), its reach (800 m) and its detour (15%), laid on the baked network round the City of Melbourne's 100 pedestrian
counters, and both of the paper's forms regressed on the counts by band. "Left out" predicts each counter from a fit
that left out its group: groups of counters within 250 m of one another (complete linkage, 44 groups). The whole-city
model's test leaves out instead every site within 250 m of the one predicted (above). Network version d869a81180; the table is in
`.geo/melbourne/movement/model/sevtsuk.json`.

| Band | Log R² | left out | within ×2 | within ×3 | Linear R² | left out | within ×2 | within ×3 |
|---|---|---|---|---|---|---|---|---|
| Morning, 7–10 | 0.37 | 0.17 | 56% | 82% | 0.51 | 0.18 | 66% | 80% |
| Midday, 10–16 | 0.58 | 0.45 | 65% | 91% | 0.73 | 0.65 | 72% | 86% |
| Evening, 16–19 | 0.53 | 0.38 | 61% | 85% | 0.66 | 0.53 | 64% | 83% |
| Late, 19–24 | 0.53 | 0.40 | 55% | 78% | 0.64 | 0.52 | 54% | 74% |
| Saturday | 0.59 | 0.48 | 58% | 81% | 0.65 | 0.53 | 57% | 75% |
| Sunday | 0.57 | 0.46 | 54% | 80% | 0.63 | 0.51 | 58% | 74% |
| Average weekday | 0.55 | 0.40 | 62% | 90% | 0.70 | 0.60 | 71% | 84% |

The paper's R² were about 0.53 in the morning, 0.57 at midday and 0.55 in the evening, in-sample, on Melbourne's counters
of its years. The model matches it at midday and in the evening and falls short in the morning (0.37 in logs), where the
paper's components have no walks from homes to stations and to schools; the morning's walks are those. So the components
and the network were taken as sound, and the whole-city model added what the morning lacks (walks to and from all three
kinds of stop, both ways, and to school).

This test ran before fault 9 below was found and mended: three of its counters (Boyd Park, Monash Road at Swanston
Street, the Flinders Street underpass at the barriers) were matched to links no route passes, and the paper's components
lay nothing on them. It was not run again after the mend.

Left out with their neighbours, the R² falls by a quarter to a half: the counters stand in clusters along a few streets,
and an in-sample R² on them says more about the streets than about the model. That is why the plan's test is the left-out
one, and why the whole-city fit is judged by it above.

## Faults found, and mended before any tuning

The plan asks for a fault to be looked for before anything is tuned. Eleven were found; each is mended in the code, named
where it is mended, and none was mended by changing a value to suit the counts.

1. **Loads lost to 32-bit sums** (`assign.py`). scipy's Dijkstra returns its predecessors as 32-bit integers, and the
   edge lookup multiplied a parent by the block's node count: past 46,341 nodes the product overflowed, the tree's edges
   were not found, and most trips were never laid (the walks to school carried 3.6% of their person-kilometres). The
   predecessors are now widened first; the test `test_every_trip_is_laid_along_its_route` checks that the person-metres
   on the links are the trips' lengths.
2. **Riding count lines set against the wrong part of a street** (`counts.py`, `sections`). A City of Melbourne count line
   counts one part of a street, its road or its bicycle lane or its path, while the network carries a street's riders on
   whichever parallel link they route by. "Exhibition St, road" counted 44 riders in traffic beside a separated lane;
   "Swanston St, road, top" the reverse. The lines of one place on one street in one period are now summed into its
   cross-section, set against every riding link across the street there; a section whose lines leave part of the street
   uncounted is kept out of the fit and the test alike (25 of 80 in Melbourne). Riders on a crossing are set against the
   crossing only. (A junction's count is now set against its arms: the review's fault 4, below.)
3. **Riders' preference counted twice against paths** (`assign.py`, `ride_costs`). The route cost was the time at each
   kind's speed (16 km/h on a shared path) times Broach's preference for the kind; Broach states the preferences on
   distance, so a shared path's 0.8 times 20/16 came to 1.0, no better than a residential street. Now length, stretched
   by the slope, times the preference. From Coburg to Flinders Street the route took Sydney Road's painted lanes for 5.9
   km and the Upfield path not at all; it now takes the path for 2.1 km.
4. **Trips 75% too long** (`loads.py`, `calibrate_cells`). The decays of the components held to the survey were one over
   the survey's mean trip length, which gives that mean only where destinations lie evenly round every origin. Where shops
   cluster in strips and parks lie far apart, Melbourne's held walks came out at 1.48 km a trip against VISTA's 0.85, and
   laid 3.0 million km a weekday where VISTA's residents walk 1.7 million (2.5 million with their walks to and from
   transit). Each held component's decay is now found, as the stops' are, so that its trips have the survey's mean length
   for its purposes (`parameters.json` `model.tripDecay`), and the same for riding to shops and for recreation.
5. **The survey totals were not a constraint** (`fit.py`, `fit_sum`; `model.py`, `choose_form`). The plan sets the survey
   totals as constraints; the model held four components to the survey's trips and left the fitted ones free, and the
   fit used the freedom: amenity walks scaled ×180, visitors' up to ×2,000, to reach the centre's counts. Over the whole
   city the sum form laid 2.4 times the survey's walking kilometres and the log form 21 times (Melton 190 times), since
   the paper's regression gives every link with any load a floor of some hundreds a day. Now the sum form holds each
   band's kilometres over the city to the survey's (VISTA's walking with the walks to transit; the HTS's in Sydney), and a
   form is kept only if its weekday kilometres come within a factor of two of the survey's. VISTA's trip distance
   (`cumdist`, and `dist1`…`dist9` for the legs) is taken as the distance travelled along the route, as the model's
   kilometres are. That reading was not checked against VISTA's documentation; were the distance the straight line, the
   constraint would be too tight by the network's detour over it.
6. **Bike sheds scored as flows** (`model.py`, `test_table`; `fit.py`, `SHED`). The plan keeps Sydney's bike sheds out of
   the fit and out of the comparison (they count bicycles parked, not riders passing), and the fit left them out; but the
   test's table scored them as a held-out set, and `movement.json`'s `fit` would have counted their 38 sites among those
   the model was tested on. Now they are in neither.
7. **Writing the weeks made the city look rebaked** (`network.py`, `network_version`). Every cached load and decay was
   named by the city's version (`meta.json` `v`), which the write step changes with the weeks; so a second run on a city
   the model had written recomputed everything, and a cache could not tell a new bake from new weeks. The network's
   version is now a hash of what the model reads of the tiles, everything but `w` and `r`; the test
   `test_only_weeks_change` checks that a write leaves it as it was. Each decay is cached on its own, so a change to
   riding leaves walking's decays be.
8. **Riders could not walk a bicycle across a gap** (`assign.py`, `push_gaps`). The bake opens a link to riding only
   where OpenStreetMap's `bicycle` tag says so (N's rule), and an untagged crossing or connecting footway closes the way.
   The Harbour Bridge's cycleway meets Upper Fort Street by 18 m of crossing, footway and path, none open to riding
   (tile −1_1, links 872803810, 1203589280, 422073145), so the cycleway was reachable from North Sydney and led nowhere:
   a ride from North Sydney to Wynyard went 37.4 km round by the Gladesville Bridge rather than over the harbour, and
   riding to work laid one rider a day on the bridge. Sydney's network has 6,910 riding dead ends where walking goes on,
   Melbourne's 8,462. A rider now walks a bicycle, at walking pace (four times a level ride's cost a metre), along any walk
   of up to 30 m between riding links (`parameters.json` `model.pushAcross`, assumed); the same ride goes 4.3 km over the
   bridge. Those links carried no riders in `r`, since the bake did not open them to riding. Decision (b): the bake now
   opens them and marks them (below, for N).
9. **Counters matched to links no route passes** (`counts.py`, `through`). A counter was matched to the nearest link of
   the kinds it may count, wherever it lay; sixteen of Melbourne's walking sites fell on a dead-end spur of a few metres
   or on an island of the network, and the model laid nothing there: a count line on Swanston Street's path of 17,437
   a day, the Southern Cross Bridge's of 17,033 (on a crossing in an island of 21 nodes), the Flinders Street underpass
   at the barriers (10,734), Grattan Street's steps (7,452), Monash Road at Swanston Street (4,798). A site is now matched
   only to links on a through-route of its mode: the network its routes run on with its dead-end spurs pruned away, leaf
   by leaf, and that core's largest part; and not to a link the mode's graph merged into a cheaper one between the same
   two nodes, since no route takes it. The test `test_counts_meet_only_through_routes` checks a spur and an island are
   passed over.

   That mend changed nothing in the tiles: the sites had moved to links on routes that still carried nothing. The network
   can hold two alignments of one footway, a mapped path beside an inferred footpath a few metres off, and a route takes
   the cheaper of the two; the noise of up to 15% on a link's cost does not move it to a parallel only slightly dearer.
   A walking counter now takes every walking link along its side of the street within 8 m of its point, parallel to the
   nearest and of its kind (footway, crossing or carriageway), each once (`counts.py`, `SIDE_M`). Melbourne's walking
   sites left out within ×2 went from 44 to 52 of 187. Six still read zero on the second bakes (above, where the model is worst).
10. **The Harbour Bridge's cycleway pruned as a spur** (`counts.py`, `on_routes`). Fault 9's through-routes were found on
   the links open to riding, without the walks a rider pushes along (fault 8); the bridge's cycleway, closed to riding at
   its south end, was a spur of that network, pruned whole, and the State's counter on it near Upper Fort Street (1,802 a
   day) was set against a street 23 m away. The through-routes are now found on the mode's graph, pushes included, and a
   count is still set only against links open to its mode. The test `test_a_cycleway_closed_by_a_gap_is_no_spur` checks
   a ring of cycleway closed by an 18 m crossing.
11. **The correction raised links past their count** (`week.py`, `toward`). Round a counted site every link took the
   site's ratio of count to model, held between ¼ and 4 and fading with distance. Where the counter stands on one of two
   parallel ways and the routes keep to the other, the ratio is large and the busy parallel was raised by it: the State's
   counter on the Captain Cook Bridge's cycleway counted 144 a day where the model laid 6, and the shared path beside it
   went from about 620 to 2,496, the tenth-busiest riding link in Sydney. A link round a site now moves toward the site's
   count and never past it; its own links still take the count in full. The test `test_toward_the_count_never_past_it`
   checks both ways. The test of the fit is untouched by this, since it scores the fits, not the corrected week.

### Found by the review of 8 December, and mended

An independent review of 4dd0d10 found the following; each is mended in a commit of its own with a test that fails before
it (`tools/movement/tests/test_model.py`, 30 tests).

1. **The record banded by what the page cannot know** (fdfe2f0). `fit.bands` was banded by each site's count, while the
   page looks a link's record up by the model's volume. The bands are now the model's people on an average weekday at the
   site, every hour of it, in one unit with the page (`fit.by_volume`, `Table.day`).
2. **Corrections from counts the fit refuses** (3bc5ce0). The correction took counts the fit kept out (counted in part,
   or on too few days), gave age no weight, and asked no count whether it was plausible: Casey's Cranbourne High Street
   counter, 0.46 people a weekday, emptied its link and cut those round it by up to four. A count now corrects only where
   the fit would take it, as strongly as the fit weighs it by its age (`fit.strength`; in full within a year of the
   newest count, `parameters.json` `model.countAge`); a pedestrian counter recording fewer than ten people a weekday is
   thin (`model.notCounting`). A link is observed only where a count corrects it in full: the State's riding counters in
   Melbourne, two and a half to four years old, now tie their links rather than set them.
3. **The nearer count decided, and the file's order** (c2631f1). Where two counts reached a link the nearer decided
   outright (a jump of 0.4 in logs half way between two counters), and two counts on one link went by the order of the
   file. They now blend (above, the week); the order of the sites changes nothing.
4. **A junction's riders counted two or three times** (768172b). A junction's count was set against every riding link
   within 30 m, halved where one ended there; where the network cut a junction's ways short of it, each rider counted two
   or three times. It is now set against its arms, the links that cross a ring of 30 m round it, a half for each crossing
   (`counts.arms`). Sydney's riding, left out with its neighbours, rose from 48 to 63 of 110 within ×2 on the second bake.
5. **Counts the model missed went unshown, and unmatched sites unremarked** (30ee619). A counted site whose links the
   model laid nothing on kept nothing. Its links now carry its count (`week.lay`), and the report lists every site matched
   to no link, with how far its nearest candidate lay (`counts.unmatched`; below, with the results).
6. **The test said "complete linkage" and left out less than the words** (cdf3460). The test left out a cluster of sites
   (complete linkage at 250 m), so a site's neighbour 200 m off in another cluster vouched for it. Each site is now
   predicted by a fit that left out every site within 250 m of it (`fit.training`), and every score has the baseline and
   the rank beside it, here and in `movement.json`'s `fit` (`baseline`, `rank`). `fit.how` says what the code does.
7. **The write** (25f0518). A failed proof now stops the command with a non-zero status (`write.require`); every tile is
   written beside itself and proved before any is swapped in, and a write first removes what a killed one left
   (`write.strays`); `--mode walk` alone no longer writes (a write renumbers the classes of both modes); `movement.json`'s
   `asof` is the inputs' month (the latest count source's), so the city's version changes only when they do.
8. **Lesser** (62c665c). The pool summed the blocks' float32 loads in the order its workers finished, so two runs
   differed in their last bits: they are summed in the order they were set. The caches' keys now hold the routes' costs
   and the survey totals (above, after a rebake). The City of Melbourne's count lines end on 17 November 2026, C's cut:
   from 2 pm on 18 November every line holds about a twelfth of its usual count (handoff-counts.md, "The count lines fell
   to a twelfth"). A rerun on counts past that day must keep the cut or learn why; `counts.py` says so where it reads them.
9. **Words** (d31fff1). The `why` of each choice in `parameters.json` says what the value is and that it is assumed,
   once.

## Decision (a): the walks from stations, looked at before anything is tuned

The orchestrator's decision: the survey's kilometres stay held over the whole city; look for the fault behind Melbourne's
centre first, by component. On the second bakes, the walking fit (sum form) gives the walks to and from trains a scale
near nothing in every band of the day (Melbourne 0 to 0.22, Sydney 0 to 0.32), and those to trams and buses little more.
What the look found (`.geo/<city>/movement/model/`; the scripts were the session's own, nothing written to the city):

- **The survey's kilometres are not what holds them down in Melbourne.** Fitted with the kilometres free, the train walks'
  scale stays 0 to 0.23 (Sydney 0.03 to 0.81, highest at night). The counts decide it.
- **Which sites pull the scale down.** The gradient of the fit's weighted error in the train walks' scale, site by site:
  in Melbourne four count lines at station mouths hold three quarters of the downward pull in the morning: a lift's door
  on Swanston Street at Franklin Street (86 counted in the morning against 6,487 at scale one; it is State Library
  station's, not Melbourne Central's, as decision 1 below found), the Swanston Street crossing beside it (364 against 5,439), the crossing at the Flinders Street car park (82 against 1,785) and
  Little Bourke Street in Chinatown (278 against 3,744). In Sydney: George Street at Wynyard Street (5,631 against 53,933), Elizabeth
  Street between Park and Bathurst Streets, George Street at Liverpool Street, Chalmers Street at Central, Bridge, Erskine and King Streets, Customs House.
- **How far they reach against the counts.** The train walks at scale one over the count, median by distance from the
  nearest station: Melbourne 0.26 within 200 m, 0.22 to 400 m, 0.13 to 800 m, nought beyond; Sydney 0.90, 0.62, 0.30,
  0.03. They over-state the count at 30 of Melbourne's 215 sites and 36 of Sydney's 133, half of them within 400 m of a
  station.
- **Laid from the stations' nodes, by streetShare: yes.** Every Melbourne station joins the walking network at the nodes
  N's second bake marks (216 of 216; Sydney 245 of 253, eight by the nearest links), and each walk leaves by the marked
  entrance nearest its destination. Melbourne's figures are multiplied by S's `streetShare` (60 stations below one, Flinders
  Street 0.41, Richmond 0.34); Sydney's are one throughout. The busiest stations have their entrances: Flinders Street 27
  marked nodes within 400 m, Southern Cross 8, Melbourne Central 6; Wynyard 24, Town Hall 17, Central 13.
- **Two faults, by component.** (i) *The entrances weigh alike.* A walk leaves by whichever marked entrance is nearest
  its destination, a lift as readily as the main stairs, so a lift entrance takes a station's walks to that side of it:
  Melbourne Central's walks leave by State Library station's Franklin Street doors, 270 m north, and lay 25,567 a weekday
  at scale one at the lift's count line, against a count of 630. (ii) *The walks are long
  against the survey.* The decay is held to the published median walk to a train (749 m, Daniels and Mulley), and its
  tail gives a mean of 0.82 km in Melbourne and 0.85 in Sydney. With the walks to trams and buses (held to the
  published mean of 480 m), the model's walks to and from every stop average 0.63 km in Melbourne and 0.68 in Sydney,
  where VISTA's walking legs to and from public transport average 0.50 km and the Household Travel Survey's 0.6. At scale one the walks to stations alone lay more of a weekday morning's
  kilometres than the survey leaves once the held components are laid: Melbourne 274,000 km against 190,000, Sydney
  436,000 against 402,000.
- **What differs in Sydney.** Its walking comes near the literature with the same near-nothing train scale, so the walks
  to stations do not give it that. Its fit puts the weight on the walks to buses and light rail (scales up to 1.6 and
  1.1) and on two small components scaled far up: between shops (to 85 times) and between the places visitors go (to
  3,500 times in the morning), which lay a few hundred kilometres at scale one. Its stations have many marked entrances
  and its survey counts are of whole streets (both footpaths, the model's reading), so a station's mouth weighs less in
  any one count. Melbourne's fit scales the same two components up as far (to 41 and 576 times).

Neither fault was mended and nothing was tuned: (i) wants a weight for each entrance (its stairs, gates or lifts), a change
to S's or N's data; (ii) is a choice of target between a published median and the survey's mean. The level is left as it
is.

## Decision 2: the walk to a stop, held to each city's survey

The orchestrator's decision: Melbourne's walks to and from stops average VISTA's leg, Sydney's the Household Travel
Survey's, keeping the published proportion between the walk to a train and to a tram or bus, unless VISTA's unit records
give the walking legs by mode. They do (`modellib/legs.py`, 9f40e6a): each trip's legs carry a mode and a distance, so a
walking leg next to a leg by train, tram or bus can be told. Over the three recent waves (2022-23 to 2024-25), weekdays,
by the trips' weights, with walks between two services (changes) left out:

| Walking legs next to a leg by | Legs in the sample | Mean | Median |
|---|---|---|---|
| train | 2,126 | 695 m | 576 m |
| tram | 1,169 | 391 m | 291 m |
| bus | 1,333 | 424 m | 305 m |
| (a change between two services) | 505 | 185 m | 125 m |

Melbourne's three kinds of stop take these means. Their proportion, train against tram or bus, is 1.7 where the
published one is 1.56, and with the changes left out they average 0.53 km where VISTA's walking legs of every trip
average 0.50. Sydney's take the Household Travel Survey's 600 m (walk linked, Greater Sydney, 2024/25) over all its
stops, each kind weighed by the people its stops take on and set down on a weekday, with a walk to a train 749/480 times
a walk to a bus or tram: 712 m to a train or wharf and 456 m to a bus or light rail. They were the published median of
749 m to a train and mean of 480 m to a tram or bus, in both cities. Every target is now a mean, and the calibration's
cache key carries it. Where VISTA's unit records are not on disk (`.geo/dl/ends/vista`, G's downloads) Melbourne is held
as Sydney is, to VISTA's mean leg of 495 m in `totals.json`.

The walks reach their targets: Melbourne 698, 391 and 425 m (train, tram, bus) against 695, 391 and 424; Sydney 713,
458 and 453 against 712, 456 and 456. They were 734, 481 and 480 in Melbourne and 739, 487 and 479 in Sydney.

**The test, decision 2 on top of the mend** (the mend's code, then 9f40e6a's on it; N's second bakes; walking only, since
riding has no walks to stops):

| Left out with their neighbours | Sites | Within ×2 | Flat guess within ×2 | Within ×3 | Flat guess within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| Melbourne walking | 187 | 45 → 45 | 63 | 77 → 77 | 91 | 0.64 → 0.64 | 0.29 → 0.29 |
| Sydney walking | 123 | 69 → 70 | 47 | 92 → 93 | 65 | 0.78 → 0.78 | 0.65 → 0.63 |

- Every site the fit was not shown, within ×2: Melbourne 56 → 57 of 214, Sydney 74 → 75 of 133.
- At scale one the shorter walks lay a little less at most sites: 158 of Melbourne's 201 lower and 12 higher, a changed
  site's median ×0.92; Sydney 101 of 126 lower, ×0.93.
- The fit's scale for the walks to trains moves little:
  - Melbourne: am 0.07 → 0.07, mid 0.18 → 0.16, pm 0.21 → 0.21.
  - Sydney: am 0.39 → 0.46, mid 0.29 → 0.30, pm 0.43 → 0.45.
  - Melbourne's trams rise in the morning (0.40 → 0.52) and at midday (0 → 0.14).
- Observed and tied links do not change. The Harbour Bridge walkway: 11,780 → 11,816 an average day.
- Decision 2 does not lift the walks from stations toward the counts: the shorter walks lay less at the station mouths,
  and the fit scales them about as before.

## Decision 1: the stations' entrances, stopped where the orchestrator asked

The orchestrator's decision: share a station's walks among its entrances in reach by a weight read from what
OpenStreetMap maps at each (a lift, steps, an escalator, a gate), unless OpenStreetMap cannot tell the counted lift on
Swanston Street from stairs. It cannot, so nothing was built. What was found (read from N's kept `city.osm.pbf` and the
marked nodes of N's second bakes; the scripts were the session's own):

- **The counted lift is not Melbourne Central's.** The count line `S2_SwanstonSt_elevatorEntrance_bn003` (the City's
  camera 4604, counting since March 2026) is a line 3 m long at a lift's door at Swanston and Franklin Streets: the
  Franklin Street entrance of State Library station, on the Metro Tunnel, 270 m north of Melbourne Central. The model
  sends Melbourne Central's walks out through it because the bake marks its entrances and the model takes any marked
  node within 400 m of a station.
- **What OpenStreetMap maps there.** Two entrance nodes, both "Franklin Street", ref 2 (node 13313520956: `bicycle=yes`,
  `wheelchair=designated`; node 13332803561: `entrance=subway_entrance`, `wheelchair=yes`), 4 m apart; two lifts to the
  street (`highway=elevator`, `level=0;-2`), 11 and 13 m from the count line; and three escalators. Both entrance nodes
  have the same two lifts and three escalators within 15 m, and neither says which way in it is. OpenStreetMap tells the
  lift from the escalators as things, then, but not as entrances: a weight read from what is mapped at each entrance
  would give the two the same. The kind has to come through S or N.
- **The bake's kept layers drop the lifts.** `osm_extract.py` keeps a stop's own tags (`STOP_TAGS`) and steps and
  escalators as ways (`conveying` is among `PATH_TAGS`), but no `highway=elevator` node; the PBF has them.
- **How many marked entrances could be told as lifts.** A marked station node with a lift to the street
  (`highway=elevator` whose level includes 0, or has none) within 15 m, on N's second bakes:

| | Melbourne | Sydney |
|---|---|---|
| Station nodes the bake marks (byte 6, kind 1) | 347 | 385 |
| of which on a mapped entrance (within 3 m) | 76 | 203 |
| with a lift to the street within 15 m | 25 | 66 |
| with a lift and no steps or escalator within 15 m | 7 | 6 |
| with steps within 15 m | 35 | 126 |
| with an escalator within 15 m | 26 | 67 |
| with none of the three | 18 | 55 |

  Melbourne's seven are Parkville's Grattan Street and Royal Parade entrances and the Bourke Street footbridge at
  Southern Cross. The marked nodes not on a mapped entrance are stations with no entrance mapped, placed at the station.
- **A larger gap.** S's table has none of the Metro Tunnel's five stations (State Library, Town Hall, Parkville, Arden,
  Anzac): its train figures are Transport Victoria's of 2024-25. The bake marks those stations' entrances from
  OpenStreetMap, so the walks of the stations beside them leave by their doors, and the walks of their own passengers
  are not laid. Two of the four count lines that pull the walks to trains down stand at State Library's Franklin Street
  entrance.

## Three count lines that pull the walks to trains down, looked at and left as they were

The orchestrator asked what three of the four count lines count, which links each is matched to, and whether the
model's thousands lie on that link or on the street it stands for. Nothing was changed. Figures are a weekday morning
(the fit's band), the walks to and from trains at scale one, both ways, on N's second bake with the second round's code
(47d0f02).

| Count line | What it counts | Matched to | Walks to trains at scale one |
|---|---|---|---|
| Swanston, crossing (`s2_Swanston_crossing_bn001`, the City's camera 4604; 364 counted) | one crossing at Franklin Street, by State Library station's Franklin Street entrance: a line 7 m long across it, people walking north or south | three pieces of that one crossing, end to end (0.8, 5.2 and 3.0 m) | 1,806 to 1,828 on each piece, 5,439 summed; on the piece that spans the line, 1,806 |
| 114 Flinders Street Car Park Crossing (the City's sensor 118, `Fli114C_T`; 82) | people walking north or south over a crossing; its partner, sensor 117 (`Fli114F_T`), counts the footpath beside it east and west (943 in the morning hours) | two pieces of the Flinders Street footpath, the links sensor 117 is matched to: a pedestrian sensor is never set against a crossing | 893 on each piece, 1,785 summed. On the crossing it counts, 3 m from its point: none, and 122 walks to trams |
| Chinatown-Lt Bourke St (South) (sensor 20, `LtB170_T`; 278) | Little Bourke Street's south footpath in Chinatown, east and west | six pieces of that footpath, end to end (38.8 m to 0.5 m) | 532 to 808 on each piece, 3,744 summed; on the two that meet at the point, 808 and 532 |

So the thousands lie on the counted links themselves, or on the footpath beside the crossing, and they are thousands
because a site's links are summed. **The fault is the matching's**: a site takes every walking link parallel to its
nearest within 8 m of its point (Sydney's surveys every one within 25 m, a riding section every one within 15 m), to
catch two alignments of one footway side by side. The bake cuts a footway into short pieces at every node, so pieces
before and after the point along the same footway are taken too, and the people passing are counted once on each. On a
piece that spans the point, the walks to trains at scale one are about five times the Swanston crossing's count (1,806
against 364) and two to three times Little Bourke Street's, and the car park's crossing has none on it at all.

How widely, on N's second bakes: a link counts once only if it spans the site's point along the way. At 93 of
Melbourne's 227 matched walking sites some links lie before or after the point (171 links), and at 68 of them the links
add to twice the spanning ones or more (45 ×2 to ×3, 19 ×3 to ×5, 4 above). Sydney: 83 of 133 walking sites (330 links;
58 at ×2 or more). Riding: 53 of Melbourne's 79 sections, 5 of its 44 other sites, 25 of Sydney's 72 (the Harbour
Bridge cycleway's counter among them, two pieces). The fit's scales and every score in the test rest on these sums. The
orchestrator called it a fault in what the model is measured against, not a tuning, and had it mended (next section).

The fourth line, the lift's door at Franklin Street (86), is matched to the footpath that runs into State Library's
Franklin Street entrance node (two pieces, 2,591 and 3,244) and a path beside it (653): the walks there are Melbourne
Central's, leaving by that entrance (decision 1), and the line counts only those who take the lift.

## The mend: one piece of each line (e59d10f, ded89be, 50ffdfb)

What a site is set against now (`counts.one_piece`):

- The links parallel to the site's nearest within its reach (8 m on its side of the street; 25 m across for a survey of
  the City of Sydney; 15 m for a line of a riding section) fall into lines. Pieces are of one line when they lie end to
  end along the way, overlapping by no more than a metre, and share a node or lie within 1.5 m of each other across the
  way. A line never overlaps itself, so lines side by side stay apart and are still summed: both footpaths a survey
  counts, the road and lane of a riding section, a mapped path beside an inferred footpath.
- Each line that passes the point gives one piece: the piece that holds the point. A point on the node between two
  pieces takes the one further east (further north on a way due north), whatever the order of the file. A line broken
  at the point, with pieces on both sides of it (a footway cut by a crossing of a side street, or by a gap in the
  mapping), gives its piece nearest the point. A line that ends short of the point gives none. A site that no line
  passes keeps its nearest piece, whether matched alone or as a line of a section.
- The tests that fail before each step:
  - e59d10f: a footway in three pieces in series past a counted point, beside a second footway in one piece, gives one
    piece of each; and a point on the node gives the same pieces in three orders of the file.
  - ded89be: a footway broken at the point by a crossing, beside another, gives its nearest piece, and a third footway
    that ends short of the point gives none.
  - 50ffdfb: a riding line just past its path's end at a T keeps the path.
- e59d10f alone kept only pieces that reached the point, and so dropped any line broken there:
  - George Street between Park and Bathurst Streets kept its two emptiest paths (0 and 19 a weekday at scale one)
    and lost the footpath, whose piece nearest the point carries 4,068.
  - Bourke Street between Portman Street and Botany Road lost its far footway.
- ded89be mends that, and the figures below are its own. 50ffdfb changes no site's links on the second bakes: there,
  another line of the same section held the piece.
- **The ring had no such fault.** A junction's count is set against the links that cross a ring of 30 m round it, each
  counted a half for every crossing (768172b). A piece is taken only where it crosses the ring, so of an arm's pieces in
  series only the one across the ring counts. No junction's links changed: 46 in Melbourne, 110 in Sydney.

**The sites that changed** (links before and after the mend, N's second bakes):

| Sites | Matched | Links changed | To half the links or fewer | Links |
|---|---|---|---|---|
| Melbourne walking | 227 | 90 | 83 | 437 → 261 |
| Melbourne riding, sections of a street | 79 | 51 | 36 | 328 → 170 |
| Melbourne riding, other sites | 44 | 5 | 3 | 66 → 56 |
| Melbourne riding, junctions | 46 | 0 | | 392 → 392 |
| Sydney walking | 133 | 84 | 62 | 603 → 272 |
| Sydney riding, other sites | 72 | 25 | 16 | 155 → 115 |
| Sydney riding, junctions | 110 | 0 | | 944 → 944 |

The look before the mend counted 93 and 83 walking sites, 53 sections and 25 of Sydney's other riding sites with links
before or after the point. It measured along the longest link's way, where the mend measures along the nearest's, so the
two differ by a few sites each way.

The model at each site at scale one on a weekday (every fitted component at one, the held ones as held):

- Melbourne walking: 73 of 201 sites lower, 52 of them to half or less and 18 to a third or less.
- Melbourne riding: 31 of 135 lower, 12 to half.
- Sydney walking: 78 of 126 lower, 42 to half and 20 to a third.
- Sydney riding: 13 of 142 lower, 10 to half.
- None is higher. A changed site's median is ×0.48 and ×0.47 in walking (Melbourne, Sydney), and ×0.51 and ×0.50 in
  riding: about half, as most of these sites had been counted on two pieces in series.

**The test, the mend alone** (47d0f02's code and the mend's, on N's second bakes; sum form kept in all four):

| Left out with their neighbours | Sites | Within ×2 | Flat guess within ×2 | Within ×3 | Flat guess within ×3 | Rank | Median model/count |
|---|---|---|---|---|---|---|---|
| Melbourne walking | 187 | 56 → 45 | 63 | 88 → 77 | 91 | 0.63 → 0.64 | 0.35 → 0.29 |
| Melbourne riding | 63 → 65 | 23 → 17 | 30 → 24 | 32 → 31 | 45 → 44 | 0.39 → 0.39 | 0.56 → 0.42 |
| Sydney walking | 123 | 63 → 69 | 47 | 88 → 92 | 65 | 0.73 → 0.78 | 0.81 → 0.65 |
| Sydney riding | 110 | 63 → 63 | 60 | 80 → 80 | 86 | 0.75 → 0.75 | 0.61 → 0.61 |

| Every site the fit was not shown | Sites | Within ×2 | Flat guess within ×2 |
|---|---|---|---|
| Melbourne walking | 214 | 64 → 56 | 64 |
| Melbourne riding | 140 → 143 | 48 → 42 | 74 → 68 |
| Sydney walking | 133 | 65 → 74 | 48 |
| Sydney riding | 144 | 68 → 72 | 72 |

The flat guess is the median of the other counts, and the rank is Spearman's. Two of Melbourne's riding sections came
into the fit: with fewer links, no part of their street goes uncounted. Melbourne's walking falls further below its flat
guess, and Sydney's walking rises above its own. Sydney's sites far from a centre (the State's old counters) come down
from ×4.35 the count to ×1.89. Walking was where pieces in series were summed most.

**What the fit gives the walks from stations** (sum form, scale by band; night, am, mid, pm, eve, Saturday, Sunday):

| | Before | After |
|---|---|---|
| Melbourne, trains | 0.22, 0, 0.003, 0.07, 0.14, 0.06, 0.03 | 0.08, 0.07, 0.18, 0.21, 0.18, 0.22, 0.20 |
| Melbourne, trams | am 0.32, else 0 | am 0.40, else 0 |
| Melbourne, buses | am 1.03, else 0 | 0 |
| Sydney, trains | 0.23, 0, 0, 0.05, 0.20, 0.04, 0.03 | 0.09, 0.39, 0.29, 0.43, 0.10, 0.002, 0 |
| Sydney, light rail | 0, 0.13, 0.28, 0.57, 1.09, 0.63, 0.80 | 0, 0.73, 3.59, 3.29, 6.06, 4.92, 5.57 |
| Sydney, buses | 0, 1.07, 1.59, 0.49, 0, 0.14, 0.04 | 0, 0.16, 0, 0, 0, 0, 0 |

- The walks to trains are no longer near nothing through the day, but they stay at a fifth (Melbourne) to two fifths
  (Sydney) of their level at scale one.
- Sydney's fit moves its weight from the walks to buses onto those to light rail, scaled three to six times from midday
  on. The light rail runs along George Street, where the City's surveys are thickest.

**The correction toward the counts and the links called observed** use the same matching, so they changed with it:

- A count now carries its own links in full on one piece of each line, where it carried every piece within reach.
  Observed walking links: Melbourne 346 → 220, Sydney 576 → 252. Observed riding links: Melbourne 170 → 108, Sydney
  706 → 706.
- Links tied to a count change little: Melbourne walking 76,007 → 74,710, Sydney 74,700 → 73,946, riding within 0.3%.
- A count's ratio (the count over the model on its links) rises where pieces fell away, and the pull round it carries
  the rise, held between a quarter and four. Weekday walking kilometres after the correction: Melbourne 2.90 → 2.96
  million (survey 2.54), Sydney 4.65 → 4.82 million (survey 4.33).
- Sites where the model laid nothing, and whose links carry the count in the model's place: Melbourne walking 6 → 8,
  Sydney walking 1 → 6, Melbourne riding 4 → 3, Sydney riding 0 → 1.

**The Harbour Bridge walkway: 5,065 an average day before the mend, 11,780 after, against the State's 3,562.** The
correction, not the mend, puts it over:

- The figure is the busiest deck link's. The City's survey at the walkway's south end counts 6,236 on a weekday from
  7 am to midnight, and 6,165 on a weekend day.
- Before the mend it was set against two pieces in series. Now one piece carries all of it.
- The correction scales a link's whole week by one factor: the count over the model at it, over every hour counted,
  weekend included.
- On the walkway the model lays 99 people a weekend day in those hours against 755 a weekday. The survey counts the
  weekend as busy as the weekday. The one factor, 18,566 over 953, is 19.5, so:
  - the weekday comes out at 2.5 times its count (15,592 a weekday);
  - a weekend day comes out at a third of its own.
- Before the mend the factor was 7.1 over the two pieces, and each piece's weekday came to about the count by chance.
- Every count with a weekend day is corrected this way. Where the model's weekend differs from the count's, the weekday
  overshoots or falls short.
- The test is untouched by it: the test sets the model against the weekday.
- Mended since: each kind of day is corrected by its own counts ("A count corrects the days it counted", below).
- The City's survey and the State's "1.3 million pedestrians" a year differ by themselves: about 6,200 a day against
  3,562.

**A fault the mend laid bare, mended since** ("A count runs along the street its source names", below). A site was
matched along the way of its nearest link. Where that link runs across the counted street, the site was matched along
the wrong way: a side street's end, steps, or a path into a plaza. Before the mend, summing every parallel piece within
25 m caught some walkers by chance. One piece of each line along the wrong way catches none. In Sydney (counts a weekday, 6 am to midnight):

- William Street between College and Yurong Streets (9,276): the nearest link is the side street's carriageway,
  12.7 m off, and the footpaths that carry the walkers run across it.
- St James Road, north side, between Hospital Road and Macquarie Street (6,196): the nearest are steps, and the shared
  path carrying 9,258 at scale one runs across them.
- City Road between Broadway and Myrtle Street (6,966); Moore Park Road between Cook and Lang Roads (2,841); Oxford
  Street between Greens and Verona Roads (5,265).
- These five are in the fit, and the model laid nothing on their links, so their links now carry their counts.
- George Street between Argyle and Alfred Streets (17,946) has 15 at scale one, where it had 2,617; George Street itself
  runs across its nearest path.
- At 10 of Sydney's walking sites and 33 of Melbourne's (most of them count lines at a path's bend or end), no line along
  the nearest's way passes the point, and the nearest piece stands alone.


**What this morning's figures become:**

- *"Centres under-stated to a third."* Melbourne's walking sites left out are now at a median of 0.29 the count, where
  they were at 0.35. With decision 2 (above) they stay at 0.29: under-stated to below a third. Sydney's are at 0.65,
  where they were at 0.81.
- *"A flat guess matching the model's level in three of four tests"* still holds. Within ×2:
  - Melbourne walking: the flat guess 63, the model 45 (was 56).
  - Melbourne riding: the flat guess 24, the model 17 (was 23).
  - Sydney riding: the flat guess 60, the model 63 (unchanged).
  - Sydney walking: the model beats the flat guess, 69 against 47 (was 63).
- In Melbourne the gap is wider than this morning.
- The ranks change little (Sydney walking 0.73 → 0.78), and the model still orders the sites, which a flat guess does
  not.

## A count runs along the street its source names (14b2097)

A site was matched along the way of its nearest link. At a corner that link can be a side street's carriageway, steps,
or a path into a plaza running across the counted street. Now a site is matched along what its source says of it, and
along its nearest link only where the source says nothing (`modellib/ways.py`, `counts.match`; `s.way` records which,
and the report's `unseen` carries it):

- **The City of Sydney's surveys and automatic counters** ("Harris Street, Between Allen Street and Fig Street"): the
  street named, at its bearing where it passes the point. The street comes from OpenStreetMap's named ways, which the
  bake read into `.geo/<city>/osm/layers.pkl`, within 40 m of the point. Where the street is not mapped by that name
  within 40 m, the line from the first street the survey lies between to the second (within 300 m). A side named ("St
  James Road, North side") keeps that footpath alone.
- **The City of Melbourne's count lines** ("Swanston St, cycle Lane"): the street that begins the name, along it for a
  road, lane or path, across it for a crossing.
- **The City of Melbourne's pedestrian counters, Casey's, and the State's counters**: the directions they count (east and
  west, north and south), else the street that begins the State's name.
- **A junction's count and a bike shed**: no way. A junction is counted on its arms, and a shed is not a flow.

A link runs along a street's way within 25°, and along a compass direction within 40°. Where no link of the site's kind
runs that way within its reach, the site keeps its nearest link, and `s.way` says so.

**A compass direction is nominal.** The first run (S3 below) took the directions as bearings. Melbourne's grid streets
gained by it: Lonsdale St (South), 231 Bourke St, the Convention Centre, Monash Rd–Swanston St, the counter at
Flinders Street's Myki barriers, all set before against the cross street's footpath. But a bridge or a trail is
labelled by the road it serves, however it runs:

- Sandridge Bridge (7,468 a weekday) runs 43° off north and counts "north and south". The first run set it against
  steps 42 m off, where the model lays nothing.
- Birrarung Marr's bridge entry, the Darebin Creek Trail and the State's Rouse Hill to Parramatta cycleway went the same
  way.

So a compass direction now chooses only between the ways that pass the point, a street and its cross street at a
corner: links within 10 m of the nearest of its kind (`ways.NOMINAL_M`). Beyond that it keeps its nearest link. The
10 m was set by looking at these sites, the corners (a footpath and its cross street's, 1 to 8 m apart) and the bridges
(14 to 32 m apart). It is a matching rule, not a fit, and it is the one figure here chosen by looking at sites.

The tests that fail before (`test_a_survey_runs_along_the_street_it_names`):

- a survey on Main Street beside Side Street's corner takes Main Street's footpaths, not the side street's;
- naming its north side, it takes that footpath alone;
- a counter labelled north and south at a corner takes the cross street's footpath, and mid-block, 12 m from the cross
  street, keeps its own (this part fails on the first run's rule).

**What told each site its way** (the second bakes; sites, by mode):

| | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| the street it names | 31 | 49 | 106 | 7 |
| across the street it names (a crossing) | 24 | 13 | | |
| the two streets it lies between | | | 7 | |
| the directions it counts | 104 | 44 | | 25 |
| nothing: its nearest link | 68 | 90 (13 junctions with none) | 20 | 157 |

The sites told a way that no link of their kind runs within reach keep their nearest link: in Melbourne 6 pedestrian
counters (Sandridge Bridge, Birrarung Marr's bridge entry, the Flinders Street car park crossing, Boyd Park, 61-67 Power
Street, the Convention Centre), 4 of the State's trail counters and 11 riding crossings, whose count line crosses the
street's riding lane where the network has no riding link across it; in Sydney Craigend Road (no footway along the line
between Nimrod and Surry Streets within 40 m) and 4 of the State's counters.

**Every site whose links changed**, against the mend's matching (S1):

Sydney, 18:

| Site | Links before → after | What told it its way |
|---|---|---|
| William Street, between College and Yurong Streets | 1 → 2 | the street it names |
| St James Road, north side, between Hospital Road and Macquarie Street | 2 → 1 | the street it names, its north side |
| City Road, between Broadway and Myrtle Street | 1 → 2 | the street it names |
| Moore Park Road, between Cook and Lang Roads | 1 → 2 | the street it names |
| Oxford Street, between Greens and Verona Roads | 2 → 4 | the street it names |
| George Street, between Argyle and Alfred Streets | 2 → 2 | the street it names |
| George Street, between Park and Bathurst Streets | 3 → 5 | the two streets it lies between (George Street is not mapped by name within 40 m there) |
| Bent Street, south side, between Macquarie and Phillip Streets | 2 → 1 | the street it names, its south side |
| Elizabeth Street, west side, between Redfern and Phillip Streets | 3 → 2 | the street it names, its west side |
| Druitt Street, between Clarence and York Streets | 2 → 3 | the street it names |
| Hay Street, between Parker Lane and Parker Street | 2 → 3 | the street it names |
| Margaret Street, between George and Carrington Streets | 1 → 2 | the street it names |
| South Dowling Street, between Crescent and Maddison Streets | 1 → 3 | the street it names |
| Darlinghurst Road, between Baroda Street and Barncleuth Square | 1 → 1 | the two streets it lies between |
| Ridge St Bridge, North Sydney (walking) | 1 → 1 | the street it names (Ridge St) |
| Iron Cove Bridge cycleway, near King George Park (riding) | 2 → 1 | the directions it counts (north and south) |
| Liverpool to Parramatta Rail Trail, Broomfield Street (riding) | 2 → 2 | the directions it counts |
| M4 Cycleway Holroyd, western approach at Fox Street (riding) | 1 → 1 | the directions it counts |

Melbourne, 43:

- Walking, by the directions it counts (7): 231 Bourke St, Lonsdale St (South), Monash Rd–Swanston St (West), I-Hub 526
  La Trobe Street (Crossing), Flinders Underpass – Myki Barriers, Birrarung Marr East – Batman Ave Bridge Entry, COM Pole
  1671 – Enterprize Park.
- Walking, by the street it names (14): Capital City Trail, Collins St, Elizabeth St, Grattan St and Gratton St (the
  source's two spellings; three lines), Leveson St, Swanston St (three lines: path, steps, elevator entrance); across the
  street it names: Abbotsford St, Franklin St, Grattan St and Swanston crossings.
- Riding, by the street it names (21 sections and lines): Abbotsford St, Albert St, Batman Ave, Claredon St,
  Collins St, Elizabeth St, Exhibition St (two), Flinders St, Franklin St, Gratton St, La Trobe St (three), Royal Parade,
  Swanston St (four), Victoria St; across it: Leveson St crossing.
- Riding, by the directions it counts (1): the State's Moonee Ponds Creek Trail counter.

**Where it may still be wrong.** The Iron Cove Bridge cycleway counter, "near King George Park", counts north and south.
The bridge's cycleway runs 50° off north and the park's path 34° off, 1 m further from the point. It now takes the park's
path, where the model lays 27 riders a day against the count's 487. Which the counter stands on, the State's label
cannot say. It is far from a centre and was never shown to the fit.

## A count corrects the days it counted (f6614ac, 25f4a2d)

The correction scaled a link's whole week by one factor: the count over the model at it, over every hour counted,
weekend days included. Where the model's weekend differs from the count's, the weekday overshot or fell short. Now
(`week.correct_days`, `model.site_counts`, `site_model` by day):

- **Each kind of day is corrected by its own counts.** A count's ratio is taken for each day it counted, over that day's
  counted hours: a weekday count corrects weekdays, a survey's weekend day corrects Saturday and Sunday (the City of
  Sydney's surveys give one weekend day, which the fit lays on both), a counter that counts all week corrects each day.
  The pulls, the fade, the limits and the weights are the correction's as before, day by day.
- **The State's counters** give daily means for a weekday, a Saturday and a Sunday, not hours: each corrects its day,
  against the model's whole day (25f4a2d; f6614ac read their weekday alone).
- **A day no count speaks of** at a link keeps the model's shape, scaled by the nearest evidence: the link's correction
  on the other day whose counts weigh most at it (the weekday before the weekend where they weigh alike). That
  correction takes the place of the model's one that the day's own pulls, if any, blend against. So the weekend round a
  weekday-only counter follows the weekday's correction, as before; a link that a weekday counter carries in full and a
  weekend survey reaches faintly takes the weekday's correction nudged toward the survey's.
- **The class is chosen on the corrected week** (`week.relevel`). A link's bytes hold its weekday; its weekend reaches a
  visitor only through its class's levels. The clustering now sees each link's weekend levels after the correction, so a
  link whose counts make its weekend busy falls among links busy at the weekend. The days' shares within the day are
  unchanged by a day's factor.
- The withheld test (what a visitor is shown at a counted site, its own count withheld) uses the same correction.

The test that fails before (`test_a_count_corrects_the_days_it_counted`): a site counting 6,236 on a weekday and 6,165
on each weekend day, against a model of 755 and 99 (13%), comes out at its counts on all three days. One factor put its
weekday at 14,709, 2.4 times its count. A weekday counter's link and the links round it take the weekday's factor on the
weekend. `relevel` gives the features of the scaled week.

### The two mends' before and after

On N's second bakes, Melbourne run first each time. Before: decision 2 for walking, the mend for riding (above).

| Left out with their neighbours, within ×2 (×3) | Before | The street named (14b2097) | Each day by its counts (f6614ac) | Flat guess |
|---|---|---|---|---|
| Melbourne walking, 187 sites | 45 (77) | 47 (74) | 47 (74) | 63 (91) |
| Melbourne riding, 65 then 66 | 17 (31) | 23 (34) | 23 (34) | 24 (44), then 27 (46) |
| Sydney walking, 123 | 70 (93) | 72 (99) | 72 (99) | 47 (65) |
| Sydney riding, 110 | 63 (80) | 63 (80) | 63 (80) | 60 (86) |

- Ranks: Melbourne walking 0.64 → 0.69, riding 0.39 → 0.44; Sydney walking 0.78 → 0.84, riding 0.75.
- Medians, model over count: Melbourne walking 0.29 → 0.28, riding 0.42 → 0.47; Sydney walking 0.63 → 0.65.
- Melbourne's riding takes one more site into the fit: a count line now matched to riding links where it had none.
- The first run of the street mend read a compass direction as a bearing. Its left-out figures within ×2 were the same;
  a site or two moved within ×3. It set Sandridge Bridge, Birrarung Marr's bridge entry and two trail counters against a
  way their labels named and they did not run along, so the 10 m rule above was added before the commit.
- The test sets the model against the weekday, so the correction by day leaves it as it was, as it should.

**What a visitor is shown at a counted site** (the report's `week.withheld`): the week corrected by every other count,
the site's own withheld, a weekday over the hours the site counted, against its count. "The model alone" is the fitted
model before the correction, every site in the fit. Sites the model laid nothing on, sheds and thin sites are left aside.

| Within ×2 | Model alone | Corrected, one factor (14b2097) | Corrected by day (f6614ac) |
|---|---|---|---|
| Melbourne walking, 207 sites | 59 | 111 | 119 |
| Melbourne riding, 142 | 44 | 55 | 57 |
| Sydney walking, 122 | 77 | 88 | 90 |
| Sydney riding, 110 | 63 | 72 | 72 |

By the distance to the nearest other count that corrects the week (f6614ac; model alone → corrected):

| Nearest other count | Melbourne walking | Melbourne riding | Sydney walking | Sydney riding |
|---|---|---|---|---|
| under 100 m | 159 sites: 47 → 92 | 51: 12 → 23 | 32: 20 → 25 | 13: 4 → 9 |
| 100 to 250 m | 41: 10 → 24 | 22: 5 → 4 | 51: 34 → 38 | 35: 23 → 24 |
| 250 to 500 m | 6: 2 → 3 | 30: 5 → 6 | 35: 22 → 26 | 51: 27 → 30 |
| 500 to 1,000 m | | 20: 10 → 12 | 4: 1 → 1 | 11: 9 → 9 |
| 1,000 m and over | 1: 0 → 0 | 19: 12 → 12 | | |

Near another counter the corrected week is what a visitor sees and it is better than the model by itself. Beyond
250 m it is the model: the pull fades by e every 250 m.

**The Harbour Bridge walkway**, on the day mend (f6614ac): 6,395 a weekday (the survey counts 6,236 from 7 am to
midnight), 6,314 an average day, against the State's 3,562 (×1.77). One factor had made it 15,592 and 11,791. Its class
now has weekend days nearly as busy as its weekday (0.96 of it, on average), as the survey has them. The cycleway: 2,260
a weekday, 1,969 an average day, against the State's 1,464 (×1.35).

**The State's daily means by day** (25f4a2d) change neither test, nor Melbourne's week (its State counters give hours).
In Sydney riding's people fall 0.1%; the walkway's average day is 6,087 (×1.71) and the cycleway's 1,963 (×1.34), as
the classes move a little. The cycleway's counter has Saturday and Sunday at 0.39 and 0.47 of its weekday; its link's
class has them at 0.54 each on average, a class being the mean of many links.

## For N: the push-gap rule, as the model applies it

`assign.push_gaps`, at 4dd0d10 and since. A riding node is either end of any link with the RIDE bit (byte 1 of `d`, bit
1). Take the walk-only links (WALK set, RIDE clear) of length at most 30 m (`PUSH_M`), each weighing its length plus
0.01 m (`EPS`), as an undirected graph over the network's nodes. From every riding node at once find each node's distance
d along that graph (Dijkstra, stopping at 31 m; a riding node is at 0). A walk-only link u–v of length l is a push gap when
d(u) + l + d(v) ≤ 30.03 m. Nothing else enters: not the kind of way, not the tags, not bridge or tunnel, not one-way (a gap
is ridden both ways). Two consequences: d(u) and d(v) may come from the same riding node, so a walk-only spur off a riding
node is a gap where twice its length is within 30 m (a 10 m dead end off a cycleway is one); and a chain of walk-only links
is a gap only where the whole walk from riding node to riding node is within 30 m. A gap costs its length times four
(`PUSH`, walking pace against 20 km/h on the level), both ways, with no slope or preference.

Since 510a20f the model reads bit 7 of byte 1 (`network.PUSHED`, "riders walk their bicycles here"), set by the bake with
RIDE on these links: it costs a marked link as a gap and writes riders' weeks on it (it has the RIDE bit). On a bake that
marks any link the model's own rule does not run (`assign.gaps`, since 82148e5): the marked links' ends are
riding nodes, and the rule run again would open walks beyond the marked ones, as N found. The rule serves only bakes made
before bit 7. The run's report says which gave the gaps and how many links (`pushGaps`).

## What R must know (the drawing)

- **The bytes are the contract's.** `w` and `r`: volume `round(14 log2(1 + people))`, people both ways on an average
  weekday; class, an index into `movement.json`'s `classes` (0 where the mode may not go, and those links keep the bake's
  zero week); tide, the share heading along the link from 6 to 10 am on a weekday (128 even); basis and source.
- **An hour.** People in hour h of a weekday = volume × `class.weekday[h]`; of a Saturday or Sunday, volume ×
  `class.level.saturday` (or `.sunday`) × that day's share. The split each way is R's `0.5 + (tide/255 − 0.5) ×
  tidal[h]`, and on a weekday the classes' `tidal` values are fitted to exactly that (the slope, over a class's links, of
  each hour's share heading along on the morning's). Weekend tides were not fitted: R's 0.3 on a weekend is R's.
- **Basis.** `observed` only on the links of a counted site whose count corrects in full (counted within a year of the
  newest count, and taken by the fit), whose week is the model's shape scaled to the count over the hours it counted, or
  the mode's week where the model laid nothing there; `tied` where the counts' share of a link's figure is at least 0.1
  (within about 600 m along the network of a count in full), and on the links of an older count; `estimated` everywhere
  else. The source of an observed or tied link is the count's source (its index into
  `movement.json`'s `sources`, which lists `counts.json`'s sources after the model's); of an estimated link, the model.
- **Truth labels.** Following the plan's rule, a tied or observed link may be given as a range with the record in
  `movement.json`'s `fit` (the share within two by band of volume); an estimated link with no count in reach is given as a
  word, never a number. The quiet links are where the model is least sure (the bands of volume, above).
- **Classes.** `walk.<row>.<nn>` and `ride.<row>.<nn>`, the row being the weather's (commute, utility, recreation) that
  carries most of the class's weekday people. Walking classes carry `children` (the walks to school's share by hour);
  riding classes carry `scooter` with `scooterBasis`: in Melbourne the City's count lines' share of riders on scooters on
  that kind of way (observed), in Sydney the same borrowed (representative).
- **The file.** `movement.json` (and `.gz`) beside the tiles, named in `meta.json` as `movement`; the city's version `v`
  changes with it, so a page fetches it as `movement.json?v=<v>`.
- **Riders pushing.** A rider walks a bicycle along up to 30 m of walk-only way between riding links (fault 8). Where the
  bake marks such a link (bit 7 of byte 1, "riders walk their bicycles here", with the RIDE bit) its riders are in `r`,
  and R may draw them on foot beside their bicycles. A gap the bake leaves out keeps `r`'s zero week, and a drawn stream
  of riders breaks there.
- **One footway mapped twice carries its people on one alignment.** Within 1.5 km of the centre about a third of the
  walking links carry volume 0 (Melbourne 32%, Sydney 26%; a sixth to a fifth of their length), most beside a parallel that carries
  the route. Decision (c): N's bake merges them (N measuring first). Until it does, where a counter stands on the empty
  one of two, its count is carried on it (`week.lay`) and the route's people on the other: both are drawn full.
- **Riding classes are mostly recreation.** Melbourne's 24 riding classes: 23 recreation, 1 commute; Sydney's: 16
  recreation, 8 utility. The fit gives riding to work no weight (finding 2), so the row in `weather` and the `daylight`
  share follow recreation; the hours' shape follows the counts by band.
- `fit.bands[].under` is people a day on an average weekday, as R reads it.

## What L must know (the present hour)

- The week is a typical week of the counts' years, weighted toward the latest (two thirds for each year of age). Where L's
  field from counters scales the week near a counter by live over usual, the week there is already the count's own level:
  the correction made it so, in full on the links of a count within a year of the newest, and fading over a kilometre
  along the network. An older count (the State's riding counters in Melbourne, two and a half to four years) moves its
  links only part way.
- The tiles hold the total of all components, not each one. L's pulses and its field from vehicles, which act on the walks
  to and from stops, cannot take that component apart from the tiles; the components' loads are in
  `.geo/<city>/movement/model/loads/` (one file each, by link) if L comes to need them.
- `children` in a walking class is the share of its weekday hours that is walks to school: on a school holiday L may take
  it out.
- `daylight` is the share of a class's people on walks or rides that keep to daylight (recreation in full, the places
  visitors go at half): after dark L may scale that share down.
- `weather` names the row of `parameters.json`'s `weather` that suits the class best; a class mixes rows, and the row is
  only the largest.
- **`daylight` on riding.** In Melbourne the median riding class has `daylight` 1.0, since the fit carries riders as
  recreation; the counts it was fitted to include the morning's and evening's commuters. Dimming riding after dark by
  `daylight` would take them out too.
- **Sydney's borrowed bands.** Sydney's riding scales for the night, midday, late evening, Saturday and Sunday are
  Melbourne's (its counts cover 6–9 am and 4–7 pm); walking borrows the night alone.

## The feed sentences the model supports

By the site's words (Viveka, 8 December): each statement once, no disclaimer after it, each truth label once. The figures
below are Melbourne's walking record; the page reads them from `movement.json`'s `fit`.

- **Estimated** (basis 1, no count within reach): a word, never a number. *"Busy at this hour. Estimated by the model."*
  (or *Steady*, *Quiet*, by the hour's people). The record does not support a figure here: at the quiet end the model is
  over the count at most sites, at the busy end under it.
- **Tied** (basis 2, a count's correction within reach): a range, its source and, unfolded, the record for its band of
  volume. *"120 to 480 people an hour. The model, corrected to the City of Melbourne's pedestrian counter 240 m north."*
  Unfolded: *"At 22 of 56 counted sites carrying 1,000 to 3,000 people a day, kept out of its fit, the model came within a
  factor of two."* The range runs from half to twice the model's figure for the hour: the span the record measures.
- **Observed** (basis 3, the counted site's own links): the count's level in the model's hours. *"About 900 people an hour
  on a weekday. Counted by the City of Melbourne's pedestrian counters."* L's live reading replaces it where the
  counter reports.

## Not done

- Nothing was tuned after the test, by the plan's rule; the findings stand as found.
- The first test (Sevtsuk's parameters) was not rerun after faults 9 to 11.
- Footways mapped twice wait on N's merge (decision c); `SIDE_M` stays until it is measured.
- The stations' entrances weigh alike: decision 1 stopped where OpenStreetMap cannot tell the counted lift from the
  escalators beside it (above). The Metro Tunnel's stations are not in S's table.
- Weekend tides are not fitted (R's 0.3 holds).
- TableBuilder's table is not in; riding and walking to work rest on G's simulated journeys.
- Sydney borrows the Melbourne fit last written in Melbourne's work folder, whichever bake it came from: run Melbourne
  first on the same bake.
- Each network cache (`.geo/<city>/movement/model/net-<v>.npz`, 230 MB for Sydney, 370 MB for Melbourne) is named by the
  city's version, and writing the weeks makes a new one, so a rerun on a written city caches the network again. Old ones
  are safe to delete by hand.

## Decisions for the orchestrator or Viveka

Decided: the survey's kilometres stay held over the whole city (a); N's bake opens the push gaps and marks them (b); N's
bake merges footways mapped twice (c); the walks to stops are held to each city's survey (decision 2, done); the
stations' entrances are weighted by what OpenStreetMap maps (decision 1, stopped, above); a count is set against one piece
of each line (the mend, done); a count runs along the street its source names (done, 14b2097); a count corrects the days
it counted (done). What is left open:

1. **The kind of each entrance, and the Metro Tunnel's stations.** Where OpenStreetMap maps a lift and escalators at one
   entrance it does not say which entrance node is which. The kind would come from S (a table of each station's ways in)
   or N (an entrance per lift, stair and escalator, from the PBF's lifts, steps and `conveying` ways). S's table has none
   of the Metro Tunnel's five stations; their figures would come with the next train counts.
2. **How the fit weighs its misses.** The fit is a least squares in people, so a few large misses rule it. In Melbourne
   it takes the walks to trains down to a twentieth to answer a few stations' crossings, and its level without counts
   falls below the flat guess ("The third bake", below). The log form weighs each miss by its count but lays many times
   the survey's kilometres. A fit weighing misses by the count and holding the kilometres would be a change to the fit.
