# People on foot and on wheels: the plan

Goal: Living Sydney and Living Melbourne show the people who move without a car, walking, running, riding a bicycle or
a scooter, on every footpath, path and cycleway of the map, in numbers that follow what is counted where anything is
counted and an honest estimate everywhere else. Written 7 December 2026 on the branch
`claude/non-car-movement-modelling-dad473`, which sits on `sydney` at `59c57e8`.

**Status.** A design and a plan; nothing is built and no workstream has started. Three research reports are in (Sydney's
data, Melbourne's data, and method with the data both cities share) and their headline figures are quoted below. The
session that wrote this plan asked again for five of them, and they held: the City of Sydney's walking counts (5,453
rows, 120 sites, newest wave autumn 2026), Victoria's train counts (2.8 GB, with boardings, alightings and loads),
Casey's and the City of Melbourne's counters (both within the hour), and what the running servers say of how full
vehicles are. The rest stand on the reports.

Viveka's word on the evening of 7 December 2026: "Commit, then begin orchestration of Opus sessions for Workstream A."
So the session that wrote this plan orchestrates it from this branch, and A began that evening. She has not yet spoken
of merging or deploying: A's checked work waits on its branch until she does, and the other decisions at the end
stand open, except the seventh and eighth: the large downloads are fine, and so are the Opal files.

Workstream A finished the same evening on the branch `claude/active-travel-a-groundwork-7392dd` (`f915754`), and the
orchestrating session checked it: typecheck clean; 232 tests passing for Sydney and 243 for Melbourne; its eight
Python tests passing; the fixture tile read back with 20 links of all ten kinds; the validator refusing its bad
samples; 273 records in Sydney's registry and 237 in Melbourne's with no id twice; and the layer list changed only as
the plan said. Its hand-over (`docs/active-travel/handoff-groundwork.md` on that branch) raised ten points about the
contract, answered under "Amendments" below. A applied the answers and the registry corrections the same evening
(`a77ee97`: 235 and 246 tests, nine Python tests, 269 and 233 records), and the orchestrating session ran those checks
again.

Later that evening she said: "You have permission to merge and deploy, and begin the five wave-1 work streams. I'll
answer the 12 questions here next." So A is merged here (`e21af54`; on the merged branch, with the pinned cities
present so that the baked-city tests run, 244 tests pass for Sydney and 250 for Melbourne), and N, R, C, S and G began
that evening, each in its own worktree cut from this branch. Later still she answered all twelve decisions; her
answers are at the end, and what they change in the contract is under "Amendments".

Workstream C handed over the same night (`claude/active-travel-c-counts-0c8556`): 322 count sites for Sydney and 537
for Melbourne, two live adapters for Melbourne, and a finding that changes what may be shown. **The City of Melbourne's
count lines have reported about a twelfth of their usual counts since 18 November 2026.** Its table ends them on the
17th; its adapter is to hold them back, showing nothing, until the feed recovers. So the only live riding and scooter
counts in either city are, for now, not usable live, and the present hour in Melbourne rests on the pedestrian
counters alone. Its measured scooter share is 3.8% of riders across the lines, but half of all scooters pass seven
lines beside the Yarra, and the middle line's share is 1.3%.

C then made the adapter hold the count lines back: while the newest hour holds under 30% of its usual, summed over
the lines, it shows nothing and says why in the Sources panel, and it returns by itself when the feed does. Over the
year before the fall that rule would have held back 7 of 8,810 ordinary hours. C is merged here (`1985b34`; on the
merged branch 267 tests pass for Sydney and 291 for Melbourne, and both tables validate).

She then asked for two things. A fault report to the City of Melbourne, which is drafted for her to send
(`docs/active-travel/letters/city-of-melbourne-count-lines.md`; its figures were read again from the City's data that
night: the step at 2 pm on 18 November, the null geometry, and the pedestrian counters' totals). And a new workstream,
Q, set out under "Workstreams", which began that night.

**Wave 1 is merged here.** N, R, S, G and Q handed over before midnight on 7 December, and the orchestrating session
checked each against its diff and ran its checks again in its own worktree before merging (`37296b7` Q, `5847456` S,
`335b607` G, `3e26add` N, `0497710` R, `ce19de4` the tally's script). On the merged branch typecheck is clean, 349
tests pass for Sydney and 396 for Melbourne, the bake's 162 Python tests and the trip ends' 22 pass, and the
parameters, both stations files and both counts tables validate. What was seen again here, beyond the tests:

- *N.* Every `g`, `f`, `b`, `m` and `t` tile of N's two full bakes is the same bytes as the pinned city's (compared
  file by file here, not with N's tool), with `height.bin.gz`, `shore.bin.gz`, `places.json` and `trees.json`. About
  half the far building tiles (`l`) differ in bytes, as they do on any rebake, since their parts are assembled in the
  order they finish; N's `compare_city` run reads them as the same content. A sample of 228 and 229 `p` tiles
  (252,551 and 438,126 links) keeps the contract: no id twice in a tile, ids and keys under 2^31, no link over 450 m,
  a week on every link. In that sample 7 keys in Sydney and 17 in Melbourne each name two places, all at least 900 m
  apart: the 31-bit hashes colliding as often as the arithmetic says they should, which is why two ends are one node
  only when their vertices coincide too.
- *R.* The merged page was built for both cities on N's full bakes and opened in a browser. Pitt Street Mall draws
  its walkers, with shadows, at 12:45 pm on a weekday; a click on the mall gives the link's panel ("No model has run
  here yet: the people on foot follow a default for a pedestrian street"); the drawer offers the three layers with
  the line about marks standing for 4 and 16. The light preview moves the sun and not the people, as it does not move
  the cars.
- *Q.* The three probes ran again: the count lines "Impaired since 2 pm on 18 November", all 200 shown as their usual
  with basis `estimated`; 100 pedestrian counters counted; Casey's two counted and five as their usual. In the
  running Melbourne server the same, and the Sources panel's row, unfolded, reads "Status ok: Impaired since 2 pm on
  18 November: …". Folded, the row shows nothing of it.
- *S and G.* Both stations files, the parameters and the tests, as above. Neither workstream's figures were worked
  out again here; their own checks against published totals are in their hand-overs.

Nothing is merged into `sydney` and nothing is deployed. The sheets (`docs/active-travel/sheets/index.html`) go to
Viveka before anything of the drawing does. What the hand-overs asked of the contract is answered under "Amendments
from wave 1", and what each workstream still owes is under "After wave 1".

The arrays the model needs are not committed and live only in the worktrees that made them: S's in
`active-travel-s-stations-200be7/.geo/<id>/movement/` (`stops.npz`, `fullness-kept.json`, Melbourne's quarter-hours)
with 7.2 GB of downloads beside them, G's in `active-travel-g-ends-51d897/.geo/<id>/movement/` (89 MB and 64 MB) with
1 GB of downloads, and N's two full bakes in `active-travel-n-network-1808fa/web/public/<id>/city/` (Sydney
`cc98eb8ec4`, Melbourne `d869a81180`). Clone them (`cp -cR`); do not clean those worktrees up before M has run.

**Transport for NSW's quota.** While checking S's station ids against the live feeds, the orchestrating session found
that Transport for NSW had refused every request from Viveka's local server and from the live Sydney site alike
since 9:56 pm on 7 December (HTTP 429, "Your API quota…"). One server asks about 33,600 times a day (the five vehicle
feeds, light rail three requests a turn, and the alerts); two servers on one key ask about 67,000. If the key's plan
allows 60,000 a day, as the Hub's standard plan is remembered to, it runs out a little before 10 pm on any day both
run from midnight. That is an inference from the refusal's wording and the arithmetic, not something the Hub has
said. It matters here twice: the week's tally (decision 12) has nothing to count in those hours, and S's ids cannot be
checked while the feeds are refused. It is told to Viveka; her server and her keys are hers.

The feeds answered again between 12:11 and 12:13 am on 8 December, on both servers, with no one having touched
either: so the quota is a day's and resets at midnight in Sydney. A first look at the live names then, thin at that
hour (237 buses, 65 trains, 20 light rail, no metro, no ferries): 16 of 19 light rail vehicles were at a stop S's
table names for that feed, and three reported "Town Hall Station", "Wynyard Station" and "Central Station", the
timetable's parent of a light rail stop, which the table holds only under the trains; S is adding them. A bus's
entity carries no stop at all, nor a train's, so L finds their arrivals by position. A recording of both cities'
vehicles through the morning peak of 8 December, whole entities every twenty seconds from 7:45 to 9:05 am, is being
made for L (`.geo/recorded/<city>-snapshots-2026-12-08-0745.jsonl.gz` in the orchestrating session's worktree), and
the names are checked again on it.

## What the cities show of people today

| | Sydney | Melbourne |
|---|---|---|
| Cars | simulated: a pattern the ground shader draws on streets, avenues and highways. Its density is one curve by hour of the day for the whole city, lower at weekends, pulled toward observed road speeds where a feed gives them (`web/src/engine/ground.ts`, `web/src/main.ts`) | the same |
| Public transport | observed: every train, metro, tram, bus and ferry the feeds report | the same |
| People counted | none | the City of Melbourne's pedestrian counters, 99 reporting, as points half an hour to three quarters late (`com-pedestrian-past-hour`) |
| People drawn | none | none |
| Where they could go | footways, paths, cycleways and steps are drawn as one material, `footpath`; streets of classes 2 to 5 get a footpath casing on both sides whether or not a footpath exists; crossings are painted where OpenStreetMap maps them (`docs/INTERSECTIONS.md`) | the same |

The network is already large. Sydney's extract, as cached before the map grew west, holds 12,738 km of footway, 2,514 km
of path, 2,337 km of cycleway, 141 km of steps and 46 km of pedestrian street, beside 20,793 km of carriageway. Of that
carriageway 19,076 km carries no `sidewalk` tag at all, so for most streets nobody has recorded whether a footpath runs
beside them. Footpaths mapped as ways of their own come to 0.46 of the length of Sydney's streets and 0.77 of
Melbourne's, where both sides of every street would be 2.

A street with cars and no people is a model of a road system. The cars are also the weakest precedent to copy: one curve
for the whole map makes a cul-de-sac in Penrith as busy at 5 pm as George Street. People differ far more from street to
street than cars do, so they need a model with a place in it.

## Kinds of data

No source measures movement across a whole city. Each kind below is exact about one thing and silent about the rest, and
the design exists to join them.

| Kind | What it knows | What it cannot say | Examples |
|---|---|---|---|
| **Counts at a place** | how many passed one line, by hour or by minute, often each way | anything a block away; who they were; where they were going | automatic counters (infrared, thermal, laser, video), tubes and loops for bicycles, manual surveys, ticket gates, the push buttons at signals |
| **Traces of journeys** | the routes some people took | the people who do not carry the app; absolute numbers | fitness and navigation apps, phone-network products, share-scheme trips, public GPS traces |
| **Trip ends** | where journeys begin and end, and roughly when | the streets in between | the census journey to work, household travel surveys, boardings and alightings, jobs and floor space, schools, shops, venues, beaches |
| **The network** | where one can go, how steep, how wide, lit or not, shaded or not, with what wait to cross | whether anyone does | OpenStreetMap, councils' footpath and cycleway registers, the ground model, the trees, the signals |
| **The moment** | what is different about now | the baseline it differs from | weather, daylight, the calendar (school terms, public holidays), events and closures, a train pulling in, how full it is |
| **Data that could exist** | whatever is asked for or made | nothing yet | a licence for counts a council already shows the public; counts contributed to the wiki by people standing on a corner; window sensors run by residents |

Two consequences follow. Counts calibrate and never cover, so most of the map will be estimated and must say so. And the
freshest signals (a counter, a train's arrival, the rain) are local or city-wide, so the present is drawn as the typical
hour bent by what is observed, as the natural-world plan draws the present against the usual.

## The design

Four parts. Each can be built, checked and replaced without the others, and each has its own truth label.

```
 OpenStreetMap, ground model ──► 1 network ──► p tiles: every link a person can walk or ride
 census, surveys, boardings,
 jobs, schools, places, counts ─► 2 typical week ──► a volume and a rhythm for every link   (estimated)
 counters, weather, calendar,
 arrivals, events ──────────────► 3 present hour ──► one small reading, `movement`          (observed where counted)
 p tiles + the reading ─────────► 4 drawing ──► figures on the paths                        (simulated)
```

### 1. The network (the bake)

The bake already reads every way a person can use and throws away what distinguishes them. Part 1 keeps it: a graph of
**links**, each a stretch between two junctions of the walking and riding network with one set of attributes, written as
a new kind of tile, `p`, beside the ground tiles and without changing them.

A link comes from one of three places, and says which:

- **Mapped paths.** OpenStreetMap's footways, paths, cycleways, steps, pedestrian streets and tracks, with what the tags
  say of them: who may use them (`foot`, `bicycle`, `segregated`, `access`), `surface`, `width`, `lit`, `incline`, bridge,
  tunnel and layer.
- **Footpaths beside streets.** Where OpenStreetMap maps the footpath as its own way (`footway=sidewalk`) that way is the
  link. Where the street says `sidewalk=both`, `left`, `right` or `no`, the bake obeys. Elsewhere it infers a footpath on
  each side of every street that gets a footpath casing today, and marks the link *inferred*: the figure walks on what the
  city already draws, and the label admits nobody mapped it. A council's footpath register, where one is open, confirms an
  inferred link or removes it.
- **Riding on the carriageway.** Every street a bicycle may use is a riding link along its left edge, with the street's
  class and speed limit as a measure of how unpleasant it is, and `cycleway=*` where a lane is mapped.

Crossings join the two sides: the crossings the junction step already keeps (signalised, marked or unmarked), and at
every junction an implied crossing of each arm at the kerb line. Stations, stops and wharves are nodes of the graph:
entrances where OpenStreetMap maps them, the platform or stop otherwise. Heights come from the bake's own height
function, so a link on the Harbour Bridge lies on the deck, and each link's grade comes from its heights.

### 2. The typical week (the model)

For every link, each mode (walking, riding) and each hour of the week, the model gives an expected flow:

```
flow(link, mode, hour) = Σ over components  scale[component, band of the day] × load[component](link) × rhythm[component](hour)
```

A **component** is one reason people are on the street, with its own trip ends and its own rhythm:

| Mode | Component | Trip ends | Rhythm |
|---|---|---|---|
| Walk | to and from public transport | boardings and alightings at each stop, spread over the homes and jobs within walking reach | the stop's own, and tidal: toward the station in the morning where people live, away from it where they work |
| Walk | walking all the way to work | the census journey to work, home to workplace | commuter peaks |
| Walk | school | enrolments, the children living within reach | the bells, on school days only |
| Walk | errands, lunch and the evening | residents and workers to shops, food and drink within reach | midday in a centre, the evening on an eating street, Saturday on a high street |
| Walk | for its own sake | residents to parks, foreshore and tracks, and round again | early morning and evening, following daylight; weekends |
| Walk | visitors | the places visitors go | the middle of the day |
| Ride | to work | the census journey to work by bicycle | commuter peaks, tidal |
| Ride | for its own sake | the known circuits and trails, from where riders live | early weekend mornings |
| Ride | errands and deliveries | residents to centres; food outlets to homes | the day; the dinner hours |

A component's **load** on a link is how many of its trips pass along it. The model spreads each origin's trips over
the destinations in reach by distance decay, lays them on the routes through the network that are no more than 15%
longer than the shortest (a bounded search from each cell of a grid of origins; cost is time, with grade and, for
riding, a preference for separated paths and quiet streets), and sums what crosses each link. For walking this is the
method Sevtsuk and others fitted to Melbourne's own counters; "What the research found" gives its parameters, the fit
it reached and what that fit means for how the panel may speak.

The **scales** are fitted to counts: one number for each component, band of the day and city, found so that the
model's flows match the counts at the sites that have them, and tested on sites the fit was not shown. Fitted by band,
a scale is in effect that component's rate of trips at that hour, so a component's rhythm is partly a result of the
fit, not all an assumption. Where a city has no counts for a component it borrows the other city's scale and says so.
Survey totals (walking trips per person per day by area) hold the suburbs to a plausible level where no counter will
ever stand.

Near a counter the model is corrected to it: the ratio of count to estimate at the site is applied to links around it,
fading with distance along the network. So a link carries one of four bases, and each has its own way of speaking:

| Basis | Meaning | What the panel may say |
|---|---|---|
| observed | a counter or a survey stands on this link; its typical week is the count's own | the count, its date, and the usual for the hour |
| estimated, tied to a count | the model, corrected to a count within reach | a range, and how often the model comes within a factor of two at the counted streets nearby |
| estimated | the model alone, with no count in reach | a word (busy, steady, quiet), and "Estimated by the model" |
| representative | not yet modelled: a default for a link of this kind in land of this use | that it is a default |

The literature's own results set these limits: a model of this kind is typically wrong by a factor of two at a street
it was not fitted to, and worse in a city or a suburb it has never been checked in. A number there would claim more
than anyone knows.

The model stores, for each link and mode, a volume for an average weekday of the year, a **class** (one of a dozen or so
rhythms, each a share for every hour of a weekday, a Saturday and a Sunday), and a **tide** (the share heading along the
link in the morning peak). With a byte for how it is known, four bytes a link and mode hold a week.

### 3. The present hour (the server)

The server turns the typical week into now, with one reading, `movement`, that the page reads as it reads the weather:

```
flow now = flow(link, mode, this hour of this kind of day) × weather[mode, kind of trip] × field(place, mode) + pulses
```

- **The day.** A public holiday keeps Sunday's rhythm; school components run on school days only; the components that
  follow daylight shift with sunrise and sunset.
- **Weather.** A multiplier for each mode and kind of trip from rain, heat, wind and darkness: recreation loses about
  half in steady rain, commuting and shopping about a quarter. Riding's come from studies of Melbourne's counters;
  walking's had to be computed for this plan from the City of Melbourne's sensors, since nothing Australian was in
  print. They are scaled so that their average over a year is one, since the counts the model was fitted to were made
  in all weathers.
- **The field.** Where counters report live, each gives the ratio of what it counts to what it usually counts at that
  hour. The server spreads those ratios over a coarse grid, trusting each less with distance, and sends the grid. Far
  from any counter the field is one and claims nothing.
- **How full the vehicles are.** Some feeds report each vehicle's occupancy (Viveka's suggestion of 7 December 2026;
  what the feeds carry today is under "What the feeds say of fullness" below). The server compares each vehicle with
  how full that line usually is at that place and hour, and the ratio does two jobs. It sizes the pulse when the
  vehicle stops. And, taken over all the vehicles serving a centre or a corridor, it stands in for a counter: it bends
  the field for the walking that begins and ends at stops. It is trusted less than a count of walkers, because it
  measures the vehicles and not the street, and the panel says which of the two a place rests on.
- **Pulses.** A train, tram, bus or ferry that comes to rest at a station or stop releases a pulse of people there:
  what that stop usually sets down from a service at that hour, scaled by how full the vehicle is against its usual
  where the feed says. The first of them reach the street some 40 seconds after the doors open, plus the walk through
  the station, and they thin out along the links around it. The arrival is observed, the fullness is observed where
  reported, and the number of people and their timing are estimated; the label says so. Events do the same on a
  larger scale: a ground fills before the start and empties after the end, and a street closed for a run or a march
  carries people where it carried cars.
- **Sentences.** The rules that already speak in the feed gain a few: a counter far above its usual, the city's counters
  down a quarter in the rain, a station emptying after a match.

### 4. The drawing (the page)

The page draws **figures** whose number on a link follows the flow now. A flow of `q` people an hour moving at `v`
metres an hour puts `q / v` people on each metre of the link. At a walking pace of 1.3 m a second, a mall carrying
3,000 an hour holds about two people every three metres, and a suburban street carrying 20 an hour holds one person
every 230 m.

- **Placing.** A figure has no memory. Its place is a hash of its link and its number, moved along the link by the
  clock, so every visitor sees the same person at the same spot and the processor works only when tiles load or the
  flow changes. This is how the cars are drawn. Figures pass through one another, as they do in A/B Street, the one
  browser tool the research found that simulates walkers across a whole city. At a link's end a figure fades over a
  few metres; walking through a junction and waiting at the lights is a later part.
- **Levels of detail.** Near the eye, an instanced upright figure with a gait: people of varied height, build and
  dress, runners, riders on bicycles with helmets. Further off, a mark with a shadow, drawn either as a cheaper
  instance or by a fragment shader on ribbons the page builds from the links, as the cars' shader draws cars; R measures
  both and keeps one. Either way a mark becomes a figure in place, because both come from the same hash. Beyond that,
  one mark stands for several people and the layer says how many, as the vehicles already grow with distance so that
  they stay legible.
- **Night.** Figures take the street lamps' light. A bicycle carries a white lamp ahead and a red one behind.
- **The flow as data.** A second layer, off by default, colours each link by its flow now, for a reader who wants the
  estimate without the figures.
- **A click** on a link or a figure selects the link, never a person, and the panel says what is known and how. The
  wording, with invented numbers: "Swanston Street, east footpath. Between 1,500 and 3,000 people an hour on a Monday
  at 1 pm: the model, corrected to the City of Melbourne's counter 140 m north, which counted 1,930 in the last hour it
  published." And in a suburb: "Quiet at this hour. Estimated by the model." The panel's foot says "Simulated" and
  the link's basis, once. (Viveka's rules for the site's words, of 8 December 2026, are under "Amendments".)

### What stays out

- **Individuals.** No source in this plan follows a person, and none may be added that does. Counts enter as totals by
  hour; traces, if any are ever licensed, enter as totals by link above a minimum count. A figure is a drawing of a
  number.
- **Cameras.** No image of a street is fetched, stored or analysed, including the cities' own cameras.
- **Who people are.** Nothing shown or stored says anything about the age, sex or origin of the people in a place, beyond
  drawing children where children go (Viveka, 12 December 2026): children near a school at the bell; children under
  five wherever children go; families with children in parks outside school hours and in the holidays; and a few
  outliers in school hours (tourists, truants).

### Later parts

Named here so that the first four leave room for them:

- **Crossing and waiting.** Figures that wait at a kerb, cross when the signal would let them and walk on into the next
  link. It shares its missing piece, a notion of when each arm of a junction runs, with the cars that do not yet queue at
  stop lines (`docs/INTERSECTIONS.md`, "What is not done").
- **People at rest and on the shore.** A park on a warm evening, a pitch on Saturday morning, a beach in January, swimmers
  between the flags, paddlers and dinghies that carry no transponder. The same four parts with areas in place of links.
- **Counts contributed to the wiki.** A page on which a person standing at a corner tallies fifteen minutes each way, and
  the tally becomes a count the model is fitted to. This is the cheapest way to make data that does not exist, and it is
  the kind of tool the geowiki is meant to carry.

## The contract

The workstreams build to this, so that they can work at the same time. A change to it goes to the orchestrating
session, not from one workstream to another. Where it gives bytes, the workstream named may repack them and must then
record the packing in `ARCHITECTURE.md`; the fields themselves are fixed.

**A link** is a stretch of the network between two nodes with one set of attributes, at most 500 m long. It belongs to
the tile that holds its midpoint. It carries:

| Field | Values |
|---|---|
| line | its vertices in order: east, height and south, on the deck where it is on a bridge |
| kind | `footpath` (beside a carriageway), `path` (away from one), `shared` (walking and riding together), `cycleway` (riding only), `lane` (a marked lane on the carriageway), `street` (riding in traffic), `mall` (a pedestrian street or a line across a square), `steps`, `crossing`, `track` (unsealed, in bush or park) |
| who | walking allowed, riding allowed, one way for riders or not |
| mapped | 2 its own way in OpenStreetMap; 1 from a tag on the street (`sidewalk`, `cycleway`); 0 inferred by the bake |
| width, grade | metres; per cent, signed along the link's own direction |
| lit, sealed, bridge, tunnel | yes or no |
| beside | for a footpath, lane or street: the class of the carriageway and which side of it |
| crossing | for a crossing: signalised, marked or unmarked |
| ends | a key for the node at each end, the same in every tile that meets there, so that the graph joins across tiles; and whether the node is a station entrance, a stop or a wharf |
| id | a number that stays the same between bakes while OpenStreetMap's way does: a hash of the way's id, the stretch's index along it and its side |

**The `p` tile** (workstream N; one a square kilometre, in the baked city beside `g`). Proposed sections, in the
codec's types: `v` (int16 × 4) the vertices of every link in order, as east, height and south in sixteenths of a metre
from the tile's origin and the distance along the link in quarter metres; `n` (uint16) the number of vertices of each
link; `d` (uint8 × 8) each link's attributes; `e` (uint32 × 2) its end keys; `u` (uint32) its id. Two more sections
hold the typical week, four bytes a link: `w` for walking and `r` for riding, each (uint8 × 4) **volume**, **class**,
**tide**, and **basis and source**. The letters `p`, `a` and `i` are left alone: in every other tile they are a mesh's
positions, attributes and indices, and `tools/bake/compare_city.py` reads them so.

**Amendments of 7 December 2026**, from workstream A's hand-over. Each stands as part of the contract.

- *Keys and ids are below 2^31.* The codec loses a uint32 delta of 2^31 or more, and mending it would touch the codec
  every live tile passes through. So `e` and `u` hold 31-bit hashes, which collide in the hundreds across a city. Two
  link ends are therefore one node only when their keys are equal **and** their end vertices are the same point, in all
  three coordinates; N snaps the ends of links that meet to one point. An id need only be unique within its tile (N
  checks, and changes one that is not): a link is known by its tile and its id together.
- *The attribute bytes* (`d`) are as `tools/bake/ptile.py`'s docstring gives them. N records them in `ARCHITECTURE.md`
  with the first real tile.
- *Distance along a link* is the walk, measured in three dimensions, so that a flight of steps is as long as it is to
  climb.
- *Scooters are not a mode.* A riding class in `movement.json` may carry `scooter`, the share of its riders on
  scooters from 0 to 1, and the page draws that share of them so. Nothing else in the tile or the reading knows of
  scooters.
- *`fit.withinTwo` and `withinThree`* are numbers of sites, so the share is the number over `sites`.
- *The reading's bytes.* A `ratio` byte `b` means `2^((b − 128) / 32)`, from a sixteenth to nearly sixteen in steps of
  about 2%; a `trust` byte means `b / 255`. One pair of functions in `shared/movement/` encodes and decodes them for L
  and R alike.
- *`stations.json`* has the shape `shared/movement/shapes.ts` gives it: each number says whether it is the provider's
  count, the provider's model or our own spreading; fullness is a share for each of the feeds' occupancy categories,
  with each category's meaning in people from the provider's own definition, or null.
- *Decay for school and visitor walks* is in no source the research opened. G fits both from VISTA's trip lengths by
  purpose and writes them into `parameters.json` with that source; until then they are null and nothing uses a guess.
- *Counts by the day* (from workstream C, the same evening). Some counters publish a total for each day and no hours:
  Transport for NSW's cycle counters of 2018 to 2021 are so. A site in `counts.json` may carry `daily`, the mean
  people a day on a weekday, a Saturday and a Sunday with the days behind each, null where none. A site has hours or
  a `daily` or both. The model takes level and rank from a daily site and never rhythm. The validator checks it.
- *A weekend day unnamed* (from C again). The City of Sydney's walking surveys count a weekday and "a day on the
  weekend" without saying which. A site may carry `weekend`, 24 means or null, with `weekendDays`; its `saturday` and
  `sunday` then stay null, and the count is given to neither. The model reads it as a Saturday or a Sunday, unknown
  which. A source also says how its hours were made where they are samples: the City counts ten minutes of each hour
  and multiplies by six, which the model must know when it weighs the error.
- *Scooters wherever there is data or a fair guess* (Viveka's answer 5). A riding class's `scooter` share comes with
  `scooterBasis`: `observed` where the city's counters count scooters on links of that kind, `estimated` where
  the share comes from the travel survey, `representative` where it is borrowed from the other city as a guess. The
  panel says which when a rider on a scooter, or the link under one, is tapped.
- *Children at the bell* (her answer 4). A walking class may carry `children`: 24 shares, the part of its walkers
  who are children at each hour of a school day, from the school component's part in the class. The page draws that
  share of figures smaller, and none of them on a day the reading says school is out.
- *The panel unfolds* (her answer 11). Where nothing is counted the panel gives its word and no number. A tap for
  how this is known unfolds the rest: the model's figure with its range, what it rests on (the homes, jobs, shops and
  station in reach), and the model's record at counted streets in that band of volume. `movement.json`'s `fit`
  holds what that needs. (It first ended with a sentence that no count had checked the link; her rules of 8 December
  took it out, since "Estimated by the model" has said so.)

**Amendments from wave 1** (the night of 7 December 2026), from the hand-overs of N, R, S, G and Q. Each stands as
part of the contract.

*The tile and the bake (N).*

- *How a link is known* (`mapped`): 2 its own way in OpenStreetMap, 1 from a tag on the street or from the State's
  bicycle network naming a lane, 0 inferred by the bake. The value 3 is kept for "inferred, and confirmed by a
  council's register"; nothing writes it yet.
- *Waverley's register measures the inference and removes nothing.* Taking out the inferred footpaths it does not
  know would cut the walking network wherever one went, and one council's register cannot speak for sixty. What it
  found is the inference's record, which a panel may quote: of Waverley's inferred footpath, 80% lies within 5 m of a
  registered one, at a median of 2.1 m, and 11% has none within 10 m; OpenStreetMap's own footpaths lie within 1.5 m
  of a registered one for 97.7% of their length.
- *The State's names that do not say whether a lane is marked* (Transport for NSW's Parking Lane, Victoria's
  Intermittent/informal) agree with either kind and change nothing, as N built it. A shoulder is `street`.
- *Tunnels.* A link in a tunnel lies at the height of the ground above it and carries the tunnel bit. The page draws
  no one on it.
- *Heights.* A link may rise over its last 30 m to meet a deck or a link at another height; those stretches are left
  out of the 0.3 m rule. One link in each city breaks the rule on a deck whose own drawn profile is broken (way
  1510897983 in North Sydney, way 24591289 on St Kilda Road); mending them would change `g` tiles, so they stand.
- *The stations' nodes.* The bake writes `city/stations.json`, `[{ "id": "…", "nodes": [keys] }]` and nothing else,
  one entry for each station, stop group and wharf of `shared/movement/<id>/stations.json` that it can place, and
  names it in `meta.json` as `stations`. A station's nodes are the network's nodes nearest its `entrances`, else
  its platforms, else its place, within N's reach for a stop. The page reads this file for pulses; `nodes` in
  `shared/movement/<id>/stations.json` stays empty, and M reads the baked file too.
- *`movement.json`* sits beside the tiles and is named in `meta.json` as `movement`.
- *A mall's width.* Where OpenStreetMap maps a pedestrian street or square as an area, the link takes the area's
  width and runs down its middle; Pitt Street Mall's link is 5 m wide in the first bake and its crowd hugs one side.
- *What changes on any rebake and is not a change:* the order of parts in the far building tiles (`l`), and the
  order of tiles listed in `meta.json`.

*Stations and stops (S).*

- *Beside the contract's fields* a station may carry `entrances` (places, with their source), `lines`, `streetShare`
  (the share of its people who pass its gates: 1 in Sydney, whose figures are gate counts; under 1 in Melbourne,
  whose figures count a change of trains twice), `shape` (Sydney: whether each profile's hours are the assignment
  model's, the station's own Opal week, or borrowed from the nearest station) and `venues` (the large grounds it
  serves, each with the metres to it). The file's own `venues` lists the grounds, each with Wikidata's capacity or
  null. S types these in `shapes.ts` and the validator checks them.
- *Who applies `streetShare`.* M multiplies a Melbourne station's alightings and boardings by it; L multiplies a
  pulse's people by it before sending the pulse. The page does neither.
- *How many arrivals lie behind a usual.* Each cell of the usual fullness carries the number of arrivals it rests on.
  L gives a seed the weight of that number, and says "fuller than usual" of no line and hour that rests on fewer
  than 40.
- *Two manifests.* The stops' trip ends are `tools/movement/stops.py`'s, in `stops.npz`, with
  `shared/movement/<id>/ends.stops.manifest.json`; the rest are `ends.py`'s, with `ends.manifest.json`. M reads both.
- *Standing.* No station's or stop's figure is a count of people on a street. Sydney's are the provider's counts
  spread by us (`spread`), Melbourne's stations the department's model (`model`), Melbourne's tram and bus stops the
  network's total shared out by the timetable (`spread`), which knows nothing of where people go: M gives those
  little weight, or reweights them by G's places, and no sentence is made of one.
- *A crowd at a ground* is a simulation from capacity and says so (her answer 6); where Wikidata states no
  capacity it is null, and no figure is borrowed from elsewhere.

*Homes, jobs and places (G).*

- *The journey to work by pair of zones* is the gravity model's, simulated, until the Census's own table is saved
  from TableBuilder (the table is set out under "What Viveka will need to decide or supply"); then it is observed by
  zone and estimated by cell, and nothing else changes.
- *The walking model sends people too far*: 1.47 km and 1.53 km on a straight line against VISTA's 1.02 km along
  the route. M tests a steeper decay against VISTA's lengths before it uses these flows.
- *The two decays G fitted* stand in `parameters.json`: 0.99 per km for walks to school, 1.05 for walks to the places
  visitors go, both from VISTA.
- *Scooters from the survey*: 2.5% of Melbourne's riding trips (1.6% to 3.9%), on 28 trips. M may use the share for
  all of Melbourne, or by purpose or band of hours where ten trips lie behind it, and never by council.
- *Bell times*: Melbourne's from VISTA, estimated; Sydney's the same figures borrowed, representative.

*Falling back and stepping up (Q).*

- *A counter's standing* travels with its entity as `props.quality` (`CounterQuality` in `shared/movement/quality.ts`):
  counted, impaired or missing, since when, why, and its feed's standing. **A counter entity whose basis is not
  `observed` carries no count**: its readings are named "Usual …" and nothing on it reads as a count.
- *A source that succeeds with impaired data* says so in `SourceHealth.note`, which the Sources panel shows beside
  its state, on the folded row as well as the unfolded.
- *The field* (L) takes `forField(entities)`: only a counter that is counted, with a count and a usual, has trust;
  every other has none, and the reading names each feed that has stepped down and since when.
- *The rule's numbers* are Q's, each measured on the archives (`RULE` in `quality.ts`): a feed steps down under
  12.5% of its usual and up after three hours running at 40% or more; a counter steps down when silent or at zero
  through hours whose usual adds to 100 people, or stuck on one number five hours running.
- *Not yet in the contract:* a low quantile beside each hour's mean in `counts.json`, against which a silence could
  be judged in place of the mean that events lift. The rule steps a good counter down about ten times a year as it
  is; the quantile waits until that is seen to matter.

*The drawing (R).*

- *The layers are offered from the city's own tiles*: where `meta.json` lists `p` tiles, and nowhere else. No
  `where` on them.
- *A fit band's `under`* is in people a day on an average weekday, the unit of a link's volume.
- *A pulse's `n`* is people reaching the street. Its `why` is written for a visitor, since the panel quotes it:
  "a train from Frankston, fuller than usual". A pulse may be an event's, at a station that serves the ground: its
  `why` names the fixture and says that the size comes from the ground's capacity.
- *The people's moment* is the clock's, not the light preview's.

**Amendments from wave 2** (8 December 2026), decided by the orchestrating session on M's hand-over and its review.
Each stands as part of the contract once N's third bake carries it.

- *Riders who walk across.* Bit 7 of a link's byte 1, which the contract left as 0, says "riders walk their bicycles
  here". The bake sets it, with the riding bit, on the walk-only links of any walk of up to 30 m between riding
  links (M's rule, `model.pushAcross`, built in the bake as `paths.push_gaps`), so the riding network no longer
  stops at an untagged crossing or connecting footway: the Harbour Bridge's cycleway reaches Upper Fort Street. The
  rule is geometry alone: a walk-only link of 30 m or less opens where the walk to it from a riding node, along it,
  and on to a riding node comes to 30 m or less. The walk may return to the node it left, so a dead end of up to 15 m
  off a riding link carries the mark too, and so do short flights of steps. It opens 1,314 km in Sydney and 1,988 km
  in Melbourne, most of it crossings and the footpath corners beside them. Which of these a rider takes is the
  model's judgement (it prices a push at four times a ride), and no cost of the model's is in the bake. **With bit 7
  the riding bit means a rider on foot:** anything that draws or describes riding reads bit 7 with it, and says a
  rider walks there only where the week has riders. On a bake that carries the bit the model runs no rule of its
  own.
- *One footway where the ground has one.* Where a footpath the bake inferred doubles a footway mapped as its own
  way, the bake leaves one, so a route's people are not all laid on one of two lines a few metres apart. The bake's
  test for a mapped footway begins 3 m inside the kerb it assumes (it began 0.5 m inside), never nearer than 1 m to
  the street's centreline: N measured that this drops 129 km of inferred footpath in Sydney and 157 km in
  Melbourne, 40 m of it in each city with no mapped footway within 10 m, and brings doubled stretches of 20 m or
  more from 121 to 13 km and from 174 to 43 km with every checked route unchanged.
- *A station's nodes are marked.* Every node `city/stations.json` lists carries its entry's kind in byte 6, and a
  pulse may start at any marked node an entry lists, a stop's and a wharf's as well as a station's.
- *A join takes the nearest.* `attach_ends` joins an end to the nearest line within 0.3 m, and of two as near the
  smaller key, so a change in one place cannot turn a join in another.
- *`fit` is banded by the model's volume*, which is what the page knows of a link, in people an average weekday
  for both modes; and it carries, beside the model's record, the record of a flat guess (the other sites' median
  count) and the rank correlation, so that what a visitor unfolds can be stated truthfully.
- *A count corrects, and a link is called observed, only where the fit would have taken that count.*

**The site's words** (Viveka's verdict on the sheets' panels, 8 December 2026; applied in `4c86fa5`, merged here at
`48f92a0`). They bind every string a visitor reads: a panel's lines, a note or a status the server writes, a pulse's
`why`, a sentence in the feed, a source's name where a panel shows it, and the registry fields the Sources panel
shows. The plan's own prose, the hand-overs and the sessions may run as long as they need.

- *A statement says it once.* "Estimated by the model." takes no semicolon and no apology after it: not "; no count
  has checked it", not "not counted here", not "nothing counts scooters here". Her words: "You can omit the redundant
  disclaimer entirely." No sentence stands alone to disclaim either ("No count has checked this one.").
- *Not "no X has Y".* She finds the construction, and "nothing does X", machine-flavoured, and would have it gone
  "all throughout the public site". Say what is so: "Not yet modelled", "The model is not yet tested against counts
  of people riding".
- *No needless "own".* "The city's counters", not "the city's own counters": "redundant and mawkish. Omit needless
  words." It stays where it does work (schools that set their own terms).
- *One word where one word carries it.* The panel's foot is "Simulated" and the link's basis, not "Simulated · the
  people drawn are simulated".
- *Concise and scannable.* "The geowiki prose should be concise and scannable."

What this changes in what was agreed before, and what it does not. The truth labels stand: observed, estimated and
simulated are still never blurred. They are carried by the label, said once. A crowd's line is now "A crowd here
now: <why>", so the pulse's `why` must itself say what the crowd is: an event's crowd names the fixture and says it
is simulated from the ground's capacity (her answer 6), in those few words and no more. The panel as it now reads:
"Busy riding at this hour. Estimated by the model."; unfolded, "The model gives 780 to 1,600 people an hour riding
on a weekday at 8:15 am, and about 8,200 across an average weekday.", what it rests on, and "At 5 of 7 counted
streets carrying 500 to 100,000 people a day, kept out of its fit, the model came within a factor of two."; of
scooters, "counted by the city on links of this kind", "from the travel survey" or "a guess from another city's
counts"; of a default, "Not yet modelled: the people on foot follow a default for a footpath."

Not yet passed over with these rules: the words workstream Q wrote for a counter that is not counted and for its
feed (`whyWords` and `standingWords` in `shared/movement/quality.ts`, `feedNote` and `usualEntity` in
`server/src/adapters/roads/_quality.ts`), which run long ("…too little to be true. Each line shows its usual for the
hour, not a count, until three hours running hold at least 40% of the usual."). They reach a visitor when
Melbourne's counters are deployed, so that deploy waits for them.

- Volume `v` means `2^(v/14) − 1` people passing in both directions on an average weekday of the year, in all weathers.
  Zero is none; 255 is about 300,000. One step is 5%.
- Class is an index into `movement.json`'s classes; 0 is none.
- Tide is the share heading in the link's own direction between 6 and 10 am on a weekday, from 0 to 255; 128 is even.
- The last byte holds the basis in bits 0 and 1 (0 representative, 1 estimated, 2 estimated and tied to a count, 3
  observed) and in bits 2 to 7 an index into `movement.json`'s sources.

N writes `w` and `r` itself with a default for each kind of link in each land use, basis 0, so that the page has
something to draw before the model exists. M replaces them. Nothing else in the baked city changes: N proves it with
`tools/bake/compare_city.py`.

**`movement.json`** (workstream M; in the baked city beside `trees.json`, and named in `meta.json`):

```json
{ "asof": "2026-12", "volume": { "per": 14 },
  "sources": [null, { "id": "model", "kind": "model", "name": "…" },
                    { "id": "com-pedestrian-hourly", "kind": "count", "name": "City of Melbourne", "asof": "2026", "licence": "CC BY 4.0" }],
  "classes": [null, { "key": "walk-centre-weekday", "mode": "walk", "weekday": [24 shares], "saturday": [24], "sunday": [24],
                      "level": { "saturday": 0.8, "sunday": 0.6 }, "tidal": [24 values from −1 to 1], "daylight": 0.0, "weather": "utility" }],
  "fit": { "walk": { "sites": 0, "withinTwo": 0, "withinThree": 0, "bands": [{ "under": 100, "sites": 0, "withinTwo": 0 }], "how": "…" }, "ride": { } } }
```

(The values shown are for shape only.) A class's `weekday`, `saturday` and `sunday` each sum to one; `level` is the
day's total against a weekday's; `tidal` says how far the tide applies at each hour (1 in the morning peak, −1 in the
evening's, 0 at midday); `daylight` from 0 to 1 says how far the rhythm follows sunrise and sunset in place of the
clock; `weather` names the row of multipliers the class takes. `fit` is the test on sites the fit was not shown, by
band of volume, and is what the panel quotes.

*Amended 8 December 2026.* `fit.<mode>.how` is the sentence a visitor reads under "How this is known" and nothing
else: how the figure was made and what it rests on. The page says the record from the numbers, so `how` leaves them
out. What the record's terms mean goes in `fit.<mode>.terms`, optional, which the page does not show. A source may
carry a `fit` of its own (`sites`, `withinTwo`, `withinThree`, `median`, `how`) for links tested apart from the
mode's, as the paths walked for their own sake are; the page shows that source's `how` on its links in place of the
mode's.

**`shared/movement/parameters.json`** (workstream A, from `research-methods.md`; one file for both cities): walking,
running and riding speeds and how grade changes them; the weather multipliers by row (`commute`, `utility`,
`recreation`, for each mode); distance-decay constants and reach by component; the share of a station's passengers who
arrive and leave on foot. Every value has a `src` saying where it comes from, as the trait table's cells do. A value
nobody can source is null, and the code falls back to a stated default.

**The counts** (workstream C; `shared/movement/<id>/counts.json`, committed, under about 1 MB a city). What the model
is fitted to and what the field compares the present with:

```json
{ "sources": [{ "id": "com-pedestrian-hourly", "name": "City of Melbourne", "method": "automatic", "licence": "CC BY 4.0" }],
  "sites": [{ "id": "com-pedestrian-hourly:4", "src": 0, "mode": "walk", "name": "…", "lat": 0, "lon": 0,
              "period": ["2025-12", "2026-11"], "weekday": [24 means or null], "saturday": [24], "sunday": [24],
              "days": [0, 0, 0], "dirs": ["north", "south"], "forward": [24 shares or null] }] }
```

An hour nobody counted is null, never zero: a manual survey of a morning and an evening peak fills those hours only.
`days` is how many days of each kind lie behind the means. A site keeps its source's own id, so that a live counter's
entity (`com-pedestrian-past-hour:4`) can be matched to its usual.

**The trip ends** (workstreams G and S, the stops being S's; made by `tools/movement/ends.py` into
`.geo/<id>/movement/`, not committed, with a manifest that is). Arrays on a 100 m grid or at points, each with its
source, year and licence in the manifest: residents; jobs; school enrolments; boardings and alightings at each stop by hour of a weekday, a Saturday and a Sunday
(where a source gives only a total, the total and the hours a profile lends it, marked so); weights for shops, food and
drink; weights for parks, foreshore, beaches and the places visitors go; the census journey to work by walking and by
bicycle, home zone to work zone; and the survey's control totals, trips per person per day by mode and region.

**`stations.json`** (workstream S; in `shared/movement/<id>/`): each station, stop group and wharf with the names and
ids the vehicle feeds use for it, its place, the nodes of the network people leave it by, its alightings by hour, and
what one service usually sets down there at each hour. Beside it, where a source gives one, **the usual fullness**: for
each line and hour of each kind of day, the share of its vehicles in each of the feed's occupancy categories, and what
each category means in people for each kind of vehicle. The server keeps its own running version of the same table
from the live feed, and prefers it once it has four weeks behind it.

**The reading `movement`** (workstream L; `ctx.env('movement', …)` or its equal for a module that reads the store):

```json
{ "t": 0, "day": "weekday", "school": true, "sun": [6.1, 19.9],
  "walk": { "commute": 0.95, "utility": 0.8, "recreation": 0.55, "why": "rain, 3 mm an hour" }, "ride": { },
  "field": { "walk": { "x0": 0, "z0": 0, "cell": 250, "w": 0, "h": 0, "ratio": "base64, uint8", "trust": "base64, uint8",
                       "from": "base64, uint8: 0 nothing, 1 counters, 2 vehicles' fullness" } },
  "pulses": [{ "station": "…", "t": 0, "n": 420, "full": 1.3, "why": "T1 from Penrith, came to rest 8:42 am, fuller than usual" }] }
```

A pulse's `full` is the vehicle's fullness against its usual, absent where the feed gives none; `n` already includes
it. Where counters and vehicles both speak for a cell, the counters win.

Amended on 8 December 2026: a reading carries `until` (ms), its end, and from then on it is no reading, on the page
and in playback (the row kept in history carries its block's end). A pulse may carry `span`, seconds, the time over
which its people arrive: a ground's crowd before a fixture, where a vehicle's people leave in a minute or two. A
pulse's words give a vehicle's fullness as its feed reported it, and make no comparison with the usual.

The page must draw sensibly with no reading at all (every multiplier one, no field, no pulses), so that R does not wait
for L, and a city whose server is down still has people in it.

**Layers** (workstream A; `web/src/live/layers.ts`). Proposed: "People on foot" and "People riding" in the group Moving,
on, each noted *simulated* as "Ambient traffic" is; "Walking and riding counters" in Streets, in place of Melbourne's
"Pedestrian counters", noted *delayed* where it is; "Walking and riding, estimated" in Streets, off: the links coloured
by flow. Each is offered only in a city that has something behind it.

## What the research found

Three reports are in `docs/active-travel/`; their candidate records are in `registry/<city>/` once workstream A's
branch is merged, and in `docs/active-travel/*.records.json` until then. Read a report before building from
it: each gives the exact request behind every figure, the licence in the provider's own words, and a list of what it
could not verify. Every request was made on 7 December 2026 without a key, an account or a login.

### Sydney (`research-sydney.md`, 50 records)

Sydney measures walking and cycling well in one council and poorly everywhere else, and what the State measures it
mostly keeps in dashboards.

| Find | Form | Licence |
|---|---|---|
| The City of Sydney's walking counts: 120 sites, every hour from 6 am to midnight, a weekday and a weekend day, each March and October from 2013 to March 2026 | what the walking model is fitted to, and the shape of the day on each of 120 streets | CC BY 4.0 (join the two open layers; the ready-joined "summary" layer is all rights reserved) |
| The City's four automatic counters: 188,720 hours from February 2020 to 4 July 2025, when the trial ended | how the centre's footfall bends with weekday, season, rain and holidays; not a live signal | CC BY 4.0 |
| Station entries and exits by month at 383 stations and light-rail stops (newest October 2026), with Opal taps by quarter-hour at 264 stations, 37 wharves and 48 tram stops for eight sample weeks of 2016 and 2020 | level from the first and shape from the second: people leaving every station in every quarter-hour, estimated | CC BY (the samples name further terms whose link is dead) |
| Opal Tap Data: taps by hour in six centres, daily since 2020, about two days behind in practice | whether a centre was busier than usual the day before yesterday; a profile by hour for every day since 2020 | CC BY; fetched with the referrer its own page asks for (decision 8) |
| The Opal assignment files: the load of every train, bus, ferry and tram at every stop, in bands of twenty, two days behind; 300 to 400 MB a day for rail and for bus | the only measure at bus stops: the fall in load across a stop bounds who got off; and how full each line usually is | CC BY; the same |
| Transport for NSW's bicycle network: 31,738 segments in the box in 36 council areas, each with its kind (2,462 km of shared path, 1,355 km of mixed traffic) and its crossings' kinds, refreshed monthly | the authority for what kind of riding link each street and path is | CC BY |
| The City's bicycle counts (110 junctions, the six peak hours, twice a year to March 2026); the State's older counters (26 permanent and about 25 pop-up sites, daily, 2018 to October 2021: the Harbour Bridge averaged 1,464 a day in 2019); door events at 44 station bike sheds, to the second | what the riding model is fitted to: current in the City, five years old in the middle ring | CC BY |
| The Household Travel Survey by 45 council areas and 58 SA3s: 3,616,000 walk-only trips a weekday across Greater Sydney, 0.8 km and 12.7 minutes on average, and 3,071,000 walks to or from another mode | the totals the model must reproduce where nothing counts. No hour of day, no weekend, and the bicycle is hidden in "Other" | CC BY |
| 911 government schools with enrolments; the City's jobs and floor space for 1,116 blocks; the Census by SA2; NPWS tracks with their class; 807 station entrances; 3,464 signal sites; Waverley's footpaths with widths | trip ends and the network | CC BY, but non-government enrolments are under terms that forbid reuse |
| RiderLog: 14,313 rides of 2010 to 2013 on a 500 m grid, with purpose and hour | which streets riders chose, as a prior for route choice | CC BY |
| Live Traffic's major events, already read by the app: 42 in the box, with the streets closed and the hours | the only live signal of crowds | CC BY |

Closed: Transport for NSW counts walkers at 123 sites and riders at 240, by the hour, refreshed daily, and shows them
only in two dashboards whose page reserves copyright; this is the largest body of counts in the State. Shared e-bikes
have reported to a State platform since 14 August 2026, which only the State and councils can open. Liverpool's fourteen
counting cameras (13 million people in 2023, to September 2024) carry no licence. Pedestrian phases and button presses
at signals are not published. Nothing counts people on a beach or on the water: Beachsafe's attendance field is empty
and its terms forbid reuse.

### Melbourne (`research-melbourne.md`, 46 records)

Melbourne has the best live pedestrian record in the country in one council, and the best open record of who gets off
which train anywhere.

| Find | Form | Licence |
|---|---|---|
| The City of Melbourne's pedestrian counters: 99 reporting, half an hour to three quarters behind, and every hour since 2009 | fit, rhythm and live signal, for the centre only | CC BY 4.0 |
| The City's transport activity counts: people walking, riding and on e-scooters each hour on 200 lines (81 on paths, 24 on crossings, 30 on cycle lanes, 57 on roads), about an hour and a half behind. Its lost positions are in the dataset's own monthly archive, written with doubled braces | fit and live signal for riding and scooters, and for walking on paths and crossings the counters miss | CC BY 4.0 |
| Train Service Passenger Counts: boardings and alightings at every station for every timetabled train of every day, seven years to 30 June 2025, from the department's model of ticketing and surveys, binned to tens; 2.8 GB a year. The registry had rejected it as a yearly average | people leaving and entering every station by quarter-hour and kind of day: the largest generator of walkers in the box | CC BY 4.0 |
| Station entries by year with five time bands (209 stations in the box; 585,350 entries on a normal weekday); average daily boardings by mode, month and kind of day to March 2026 | the scale of tram and bus boardings, which nothing gives by stop | CC BY 4.0 |
| Bicycle Volume and Speed: every bicycle at 54 sites in the box, to the second, 2015 to 24 June 2024, when publication stopped | the only riding counts outside the centre | CC BY 4.0 |
| The department's Bicycle Infrastructure Network: 46,285 cycling ways in eight kinds | the authority for riding links | CC BY 4.0 |
| VISTA 2024-25 as unit records: 19,864 trips with mode (walking, running, bicycle, e-scooter), start minute, purpose and legs; places by council only | the rhythm of each purpose, trip lengths, and how much walking is a leg of a transit trip | CC BY 4.0 |
| The City's census of land use by block (520,544 jobs over 603 blocks, floor space by use, 181,372 cafe seats, 55,443 bicycle spaces); 1,224 schools in the box with enrolments, all sectors; the Census by SA2; 4,147 signal sites, 1,187 of them pedestrian-operated | trip ends and the network | CC BY 4.0 |
| Casey's pedestrian counters: ten street channels in Berwick, Narre Warren and Cranbourne, hourly, one to two hours behind | the only suburban walking counts in either city, and live | CC BY 3 |
| Port Phillip's surveys of 2013 and 2019; the City's Super Tuesday counts, 2010 to 2017 | older counts to check against | CC BY |

Closed: boardings by tram stop and bus stop have never been published, so the inner city's main mode enters as a
monthly total spread by the timetable. The State's bicycle counters have published nothing since June 2024. Three
councils' Eco-Counter totems report within the hour on the maker's map with no licence and no data address. Neuron's
GBFS server answers and asks for a token; Lime has no Melbourne feed. The Strategic Cycling Corridors were withdrawn
from open data. No trail counter, beach count or event attendance is published.

### What the reports agree on

- **Counts stop at a council's border.** Each city has about a hundred good walking sites inside its central council
  and almost none outside it: Casey's three main streets, Sydney's shared-path counters of 2021. The suburbs, where most
  of each map lies, rest on the model and the survey totals, and the label must say so.
- **Stations are the strongest thing known everywhere.** Both States publish who uses each station and roughly when.
  Trams and buses are the weak half: by centre or postcode in Sydney, by mode alone in Melbourne.
- **The 2021 Census was taken in lockdown in both cities.** Between 2016 and 2021 the share of workers who walked all
  the way fell from 4.0% to 2.3% in Greater Sydney and from 3.0% to 2.0% in Greater Melbourne, the bicycle's share
  halved, and working at home rose from 4% to 39% and 29%. So 2016 gives the levels and 2021 only where people and jobs
  are. The 2026 Census was held on 11 August; its travel to work is due in October 2027. Origin to destination by mode
  needs a TableBuilder account, which is Viveka's to open or not.
- **Each city has half a present.** Melbourne counts people on the street as they pass and its vehicles say nothing of
  how full they are. Sydney has no live count of anyone on foot or on a bicycle, and its buses, metro and most of its
  trains report their fullness with every position they send. So Melbourne's field comes from counters, over the
  centre, and Sydney's from vehicles, along every route, with less trust.
- **The best closed data costs a letter.** Transport for NSW's 363 counter sites, Victoria's counters since 2024, the
  totems and Liverpool's cameras are all collected with public money and shown to the public already.

### What the feeds say of fullness

Read from the running servers at 7:20 pm on Monday 7 December 2026: Viveka's local Sydney, which holds the Transport
for NSW key, and the live Melbourne site. One evening reading, not a survey.

| Feed | Vehicles | Reporting occupancy | Reporting a stop status |
|---|---|---|---|
| Sydney buses | 1,187 | all (1,160 many seats, 27 few seats) | none |
| Sydney Metro | 33 | all (20 many seats, 10 few seats, 3 standing room only) | all |
| Sydney Trains, suburban | 119 | 76 | none |
| NSW TrainLink, intercity | 18 | 6 | none |
| Sydney light rail | 35 | 7 | all |
| Sydney Ferries | 19 | none | all |
| Melbourne trains, trams, buses and V/Line | 1,311 | none | none |

- **Sydney has the signal and Melbourne has not.** Victoria's portal said on 29 September 2025 that tram occupancy was
  removed "until a later date" (`docs/MELBOURNE_SOURCES.md`); the adapter passes it through the day it returns.
- **The categories are coarse**: six steps from empty to full. Three metro trains stood at standing room only at 7:20
  on a Monday evening, so the steps do move; how they move through a peak has not been measured, because the history
  keeps each vehicle's place and not its properties.
- **The usual has two possible sources.** Transport for NSW's Opal assignment files give the load of every service at
  every stop in bands of twenty beside its capacity, two days behind and years deep: the same quantity, measured
  another way. Or the server learns the usual from the feed itself, as a running mean by line and hour of the week,
  which needs a few weeks and no other source. The plan takes the second and seeds it from the first where the files
  may be used, as they now may (decision 8). Victoria's train counts hold each train's load arriving at and leaving each station, to
  June 2025: a usual with nothing live to set against it, kept for the day there is.
- **Most vehicles do not say when they stop.** Only the metro, light rail and ferries carry a stop status. For trains
  and buses in Sydney, and for everything in Melbourne, an arrival is a position that comes to rest at a stop.
- The Sydney feeds' published extension also defines occupancy for each carriage of a train. The plan does not need it.

### Method (`research-methods.md`, 21 national records)

The report marks every citation by how it was read: full text, abstract, at second hand, or from memory. Build on the
first kind only.

**Which model.** For walking, the one method fitted to Melbourne's own counters and published with its parameters is
Sevtsuk, Basu and Chancey's (PLOS ONE 2021): trips between typed pairs of trip ends (homes and jobs, stations and jobs,
stops and homes, shops and shops, jobs and food, homes and parks) within 800 m, spread over every route up to 15%
longer than the shortest, decaying at 2.0 per kilometre, summed on each link; then a regression of the counters on
those typed flows, in logs, for each band of the day. It needs no counts to run, so it reaches the suburbs. A model
learned freely from the sensors does not: Asher, Oswald and Malleson (2025) found that knowing only which sensor a
count came from did nearly as well as every feature of its surroundings. For riding, Bhowmick and others (2024) laid
survey trips on routes chosen for distance, slope and kind of path across Greater Melbourne and matched 48 counted
links with an error of 25%, after calibrating on those same links. Their review of 41 riding studies found errors of
29 to 38% among those that tested themselves, and ten that did not.

Transport for NSW has such a model already. Saberi and Lilasathapornkit (2024) built one for the Six Cities from 634
walking and 160 cycling count sites, phone-network counts and Strava. It is not published as data, and it over-states
quiet links: a tenth of its walking links come out at more than eight times the phone count.

**The error to expect.**

| Where | Expect | From |
|---|---|---|
| A counted street, after calibration | R² above 0.9 | Sevtsuk, with an effect for each sensor |
| An uncounted street in central Melbourne | R² about 0.55 | Sevtsuk, the same sensors a year later with no sensor effects |
| A site kept out of the fit | a typical error of a factor of two | Utah, 1,494 signals; Berlin, 67 to 71% at independent sites |
| Another city, or the suburbs | about half of streets within a factor of two and three quarters within three; quiet streets over-stated, the busiest under-stated | the report's own inference from those spreads |

So the panel speaks in three ways, and none of them is a bare number from the model. Where a count was made: the count, its date and the usual
for the hour. Where the model stands near counts: a range, with the share of nearby counted streets it gets within a
factor of two. Where no count lies within reach: a word (busy, steady, quiet) and "Estimated by the model", which
says the rest.

**Parameters the plan takes**, each with its source and standing in the report's table of defaults:

| What | Value | From |
|---|---|---|
| Walking | 1.34 m a second (65 and over, 1.15); on a slope, Tobler's function | Weidmann; Bohannon; Campbell 2019 |
| Riding | 20 km/h on the flat, 13 up a 4% grade, 26 down a 2% one; 16 on a shared path | Queensland's guidance; Boufous 2018 in Sydney; the grades derived by the report, not measured |
| Walking to a train | half within 750 m, three quarters within 1,020 m; half of a station's passengers reach it on foot from home | Daniels and Mulley 2013, Sydney |
| Walking to a bus or tram | 480 m on average; nine in ten arrive on foot | the same; Victoria Walks 2019 |
| A train's arrival | people reach the exits from 40 s after the doors open and are gone within one or two minutes; nine in ten leave the station | Molyneaux and others 2014, Lausanne. Nobody has timed a Sydney or Melbourne station |
| Walking in rain | ×0.93 in a light hour (0.1 to 0.5 mm), ×0.77 at 0.5 to 2 mm, ×0.65 above; on a promenade ×0.87, ×0.58, ×0.41 | computed for the report from 14 of Melbourne's sensors over a year; nothing Australian was in print |
| Walking in heat | none from 8 to 28 °C; ×0.93 at 28 to 32; ×0.87 at 32 to 36 | the same; few hot days, so weak |
| Riding in rain; in strong wind | ×0.79 light, ×0.54 heavy; ×0.79 to 0.89 for commuters, ×0.71 to 0.84 for recreation | Ahmed and others 2013; Phung and Rose 2007, both Melbourne |
| Darkness at the same clock hour | walking ×0.62, riding ×0.72 | Uttley and Fotios 2017, United States |
| Rhythms | eight rows of 24 shares (commuter, recreation, retail, nightlife; weekday and weekend) | built for the report from Melbourne's sensors |

Weak, and said to be: every distance-decay constant (Minnesota, or one Sydney survey of 2006 to 2009); the heat effect;
the rain effect, which rests on one year in one city against a weather model's rain; the time from a train's doors to
the street.

**Data both cities share**, each requested without a key: the Bureau of Statistics' travel to work by SA2 for 2016 and
2021; its Working Population Profile, travel by SA2 of workplace; mesh block counts of people and dwellings; the 1 km
population grid of June 2025; Overture's places (241,367 in Sydney's box, 224,942 in Melbourne's) for shops and food;
and OpenStreetMap read directly, which holds more footpaths than Overture's copy does.

## What can be modelled where

| | Sydney | Melbourne |
|---|---|---|
| The network | OpenStreetMap, with the State's bicycle network to name each riding link's kind, the City's stairs, station entrances and NPWS track classes | OpenStreetMap, with the department's bicycle network and the signal list |
| Walking, observed | 120 survey sites in the City of Sydney, as of the last survey; nothing live | 99 counters and 105 path and crossing lines in the City of Melbourne, and Casey's ten channels, all within two hours |
| Walking, tied to a count | the City of Sydney, about 26 km² of a map of 5,800 | the City of Melbourne and three main streets in Casey |
| Walking, estimated | everywhere else: stations strong, bus stops weak, held to the travel survey's totals by council area | everywhere else: train stations strong, tram and bus stops weak, held to VISTA's totals by council |
| Riding, observed | 110 junctions in the City of Sydney at peak hours | 30 cycle-lane and 57 road lines in the City of Melbourne, live |
| Riding, tied to a count | the City; the middle ring from counters five years old, marked as that | the City; 54 sites across the box from counters that stopped in 2024, marked as that |
| Riding, estimated | everywhere else, with no survey total to hold it (the survey hides the bicycle) | everywhere else, held to VISTA and the Census |
| Scooters | a share of riders borrowed from Melbourne's as a guess, and said to be one | a counted share on the kinds of link the City's lines count them on; the survey's share elsewhere |
| The present | calendar, weather, arrivals, events, and a field from how full the buses, metro and trains are along their routes | calendar, weather, arrivals, events, and a field from the counters over the centre; nothing from fullness until the feeds carry it again |
| Shape of the day | the City's surveys and its four counters to 2025; elsewhere borrowed from the nearest kind of place | the counters; VISTA by purpose; the train counts by station |

Three choices follow from the table.

1. **One model, two cities, fitted together.** The two councils' counts are pooled, so that what Melbourne's 17 years of
   hours teach about rhythm serves Sydney, and each city keeps its own scale. A borrowed rhythm is named as borrowed.
2. **The error is measured where it can be and admitted everywhere.** The model is tested on sites it was not shown, and
   on the few counts far from a centre (Casey's streets, Sydney's shared paths, the State's old bicycle counters), which
   are kept out of the fit for that purpose. Sydney's survey sites are a test of Melbourne's coefficients before they
   are a calibration of Sydney's. Outside the two central councils the panel gives a word and no number, whatever the
   model's figure, until a count exists there to check it.
3. **Stale counts fit rank, not level.** A counter that stopped in 2021 or 2024 says which places are busy and how the
   week runs. It enters the fit with a year and a lower weight, and a link tied to it says how old the count is.

## Workstreams

Three waves. A wave starts when what it needs has been merged here and checked. Each lettered workstream is one
session's job in its own worktree.

```
 wave 1                                  wave 2                              wave 3
 A groundwork ─┬─► N network ──────────┬─► M model (needs N, C, S, G) ──┬─► X crossing and waiting
               ├─► C counts ───────────┤                                ├─► W at rest and on the shore
               ├─► S stations, stops ──┼─► L present hour (needs C, S)  └─► K contributed counts
               ├─► G homes, jobs, places
               └─► R drawing: from the fixture first, then N's tiles, M's week and L's reading as each arrives
```

### Wave 1

**A. Groundwork.** Everything the others would otherwise collide on. Small; alone; first.

- The candidate records from `docs/active-travel/*.records.json` moved into `registry/<city>/`, statuses as researched,
  with the corrections the reports list: `tv-train-service-passenger-counts` from rejected to verified,
  `tfnsw-opal-tap-data` from restricted to verified, the archive that holds `com-transport-activity-counts`'s positions.
- The contract in code: one Python module that packs and unpacks a `p` tile (`tools/bake/ptile.py`), its mirror for the
  page and the server (`shared/movement/ptile.ts`), a fixture tile of a few hand-made links of every kind, and a test
  that reads the fixture on both sides. N and R build to these and do not repack without the orchestrating session.
- `shared/movement/parameters.json` from the table in this plan and `research-methods.md`, each value with its source.
- The layers of the contract, each hidden where nothing feeds it; Melbourne's "Pedestrian counters" renamed into the new
  counters layer without changing what it shows.
- Type and schema for `counts.json`, `stations.json`, `movement.json` and the reading `movement` in `shared/movement/`,
  with a validator the other workstreams run.
- Done when both cities typecheck and pass their tests, each loads exactly what it loaded before, the fixture
  round-trips, and `docs/active-travel/handoff-groundwork.md` names the files, layers and validators for the others.

**N. The network.** Part 1 of the design, in the bake.

1. Keep what the extract drops: the way's id, and the tags that say who may use a way and what it is like (`foot`,
   `bicycle`, `segregated`, `access`, `surface`, `lit`, `incline`, `width`, `cycleway` and `sidewalk` with their sides,
   `footway`, `crossing`, entrances and platforms).
2. Build the graph in a file of its own (`tools/bake/paths.py`): mapped paths; footpaths beside streets, mapped, tagged
   or inferred, at the offset where the casing is drawn; riding links on carriageways; crossings from the junction step
   and the implied crossing of each arm; station, stop and wharf nodes. Links split at junctions and at 500 m, with ids
   that survive a rebake.
3. Name each riding link's kind from the State's network where it differs from OpenStreetMap's tags (Transport for
   NSW's bicycle network; Victoria's Bicycle Infrastructure Network), and record the disagreement, not hide it.
4. Heights from the bake's height function, grade from the heights, and the default week for each kind of link in each
   land use (`w` and `r`, basis 0).
5. Write the `p` tiles for both cities, and list them in `meta.json`. The codec's hash takes them in.
6. A report by council area: kilometres of footpath mapped, tagged and inferred. Waverley's footpath register (4,081
   segments, CC BY) is the one open check on the inference in Sydney: measure against it.
- Done when both cities bake with `p` tiles and every `g`, `b`, `m`, `l`, `f` and `t` tile is byte for byte what it was
  (`tools/bake/compare_city.py`); a walk can be routed on the graph from Town Hall station to the Opera House forecourt
  and across the Harbour Bridge on its eastern walkway, and a ride across on its western cycleway, each within 5% of
  the length measured on the map; the same from Flinders Street Station to the MCG over the William Barak Bridge; no
  link floats above or sinks below the ground it is drawn on by more than 0.3 m; and `ARCHITECTURE.md` records the tile.

**R. The drawing.** Part 4 of the design, on the page, from the fixture first and N's tiles as they arrive.

1. Load `p` tiles near the eye, under the tile budget, and build instances from them: placing by hash, motion in the
   vertex shader, a fade at a link's ends, the tide as the split between directions.
2. The figures. Walkers, runners and riders that read as people at the distances the app is used at, checked against
   photographs of the two cities' streets from above. Riders keep left, on the carriageway's edge or the path. Lamps on
   bicycles at night.
3. Levels of detail and the budget for each device tier. One mark for several people beyond a distance, with the number
   in the layer's note.
4. The reading `movement` applied when present, with sensible defaults when absent. Pulses drawn as people leaving a
   station's nodes along its links.
5. The estimated-flow layer; the click and its panel, in the words the bases call for.
6. Sheets for Viveka before anything is merged for deploying: a mall at lunchtime, a suburban street, a station at the
   evening peak, a foreshore path on a Sunday morning, a bridge with riders, each by day, at dusk and at night, at three
   distances, beside a photograph of the place.
- Done when the fixture and both cities' central boxes draw; the frame time the figures add is measured at each tier's
  settings in a laptop's window and a phone's, and is no more than a tenth of the frame; switching the layers off
  returns the frame to what it was; no figure stands off its link by more than half a metre; and the sheets exist.
  Whether the figures are good enough is hers to say.

**C. Counts.** Every count either city has, as the table the model is fitted to, and the live ones as adapters.

1. Sydney: the City's walking surveys (the two open layers joined, never the summary layer); its four counters' hours
   to 2025; its bicycle counts; the State's cycle counters of 2018 to 2021; the bike sheds' door events.
2. Melbourne: the pedestrian counters' usual week from the last twelve months; the transport activity counts, with
   positions from the monthly archive and each line's kind from its name; Casey's street channels (not its occupancy or
   dwell channels, and not the three with wrong coordinates); Bicycle Volume and Speed to June 2024; the older surveys.
3. Adapters for what is live and not yet built: the transport activity counts (people walking, riding and on scooters
   by line, hourly) and Casey's counters, each beside a usual for the hour as the pedestrian adapter has.
4. `counts.json` for each city, validated, with every site's period and its days.
- Done when both tables validate; each live adapter runs against its real endpoint and its per-item function is tested
  on rows in the feed's real shape; `SYDNEY_SOURCES` is unchanged, since Sydney gains no live source, and Melbourne's
  two new adapters say `where: 'melbourne'`; and the hand-over says which sites it would keep out of the fit as a test,
  and why.

**S. Stations and stops.** Public transport as the source of people on foot.

1. Sydney: monthly entries and exits for level, the quarter-hour Opal samples for shape, the time-band workbook as a
   check; wharves and light-rail stops from the same files; bus stops from the Opal assignment files reduced once to
   stop by hour (a week of days is enough to begin), or from postcode totals spread by the timetable where that fails.
2. Melbourne: one year of Train Service Passenger Counts streamed once and reduced to station by kind of day by
   quarter-hour, boardings and alightings; tram and bus stops from the monthly totals by mode, spread by each stop's
   services in the timetable and marked as that.
3. `stations.json` for each city: the ids and names the vehicle feeds use, each station's nodes on N's network (its
   mapped entrances, Transport for NSW's entrance list, or the platform), alightings by hour, and what one service
   sets down.
4. The usual fullness. What each of the feed's occupancy categories means in people for each kind of vehicle, from
   the provider's own definition and never a guess. For Sydney, the usual by line and hour from the Opal assignment
   files, their bands of twenty against capacity turned into the feed's categories (decision 8 lets the files be
   used); for Melbourne, each train's usual load at each station from the train counts, kept for the day the feed
   reports fullness. And a measurement nobody has made: a week of the keyed server's snapshots tallied every five
   minutes by feed, line and category, which the orchestrating session records, to show how far the categories move
   through a peak and whether the older trains ever report.
5. The arrays the model wants, in the trip-ends form.
- Done when the stations' totals add up to the published totals for the same period within 2%; every station and stop
  group in the vehicle feeds' fixtures is found in the table; each number says whether it is the provider's count, the
  provider's model, or this workstream's spreading; and the big downloads are reduced by a script anyone can run again.

**G. Homes, jobs and places.** The other trip ends, and the totals to hold the model to.

1. Residents on the 100 m grid from the Census's mesh blocks; jobs from its Working Population Profile by SA2,
   sharpened by the two councils' block surveys in the centres; walkers and riders to work by home area and by
   workplace area, their numbers from 2016 and their places from 2021.
2. Schools with enrolments (Victoria: all sectors; NSW: government schools, and the positions of the rest with an
   enrolment estimated from their kind, marked so). School days from each State's published terms.
3. Weights for shops, food and drink (Overture's places and OpenStreetMap, and the City of Melbourne's seats), for
   parks, foreshore, beaches and tracks (NPWS classes in Sydney), and for the places visitors go.
4. The control totals: the Household Travel Survey by council area and SA3; VISTA by council, with its rhythms by
   purpose and its trip lengths, pooled over years for the bicycle and the scooter.
5. The riders' prior: RiderLog's rides summed by cell, in both cities. Its licence is settled as far as it can be
   read: UNSW's catalogue gives every ride dataset, Sydney's and Melbourne's four years alike, as Creative Commons
   Attribution, and the non-commercial record one search result spoke of could not be found (Research Data Australia
   holds one RiderLog record, Transport for NSW's, under an open licence; both read on 7 December 2026). The 500 m
   grid files carry no licence field of their own. The file repeats each rider's age and sex on every point:
   those columns are dropped unread, and a cell with fewer than five rides is left empty.
- Done when `tools/movement/ends.py` rebuilds every array for both cities from open downloads; the residents in each
  box come within 1% of the Census's count for it; and the manifest gives each array's source, year and licence.

### Added on 7 December 2026

**Q. Falling back and stepping up.** Viveka's words, after C found the count lines at a twelfth: "adding the capability
to fall back to simulation while real counts are missing or impaired, and to step back up to visualising counts when
they qualify again." C's adapter shows nothing while its feed is faulty. Q makes that general and gentler: a count that
is missing or impaired is never shown as a count, the place it stood for goes on being drawn from the typical week,
which is the simulation, and the count returns by itself once it has earned it.

1. One judgement in one place (`shared/movement/quality.ts`, pure and tested): for one counter and for a whole feed,
   whether it is *counted*, *impaired* or *missing*, since when and why. It steps down at the first hour that fails
   and steps up only after a run of hours that qualify, so that one good hour in a faulty week changes nothing. The
   thresholds and the length of the run are measured, not chosen: on the archive of the count lines' year and their
   fall, and on the pedestrian counters' own gaps and stuck sensors.
2. The three count adapters use it. A counter that is not counted keeps its place on the map and shows the usual for
   the hour, labelled as the usual and not a count, with why and since when; a feed that is impaired says so in the
   Sources panel without failing. The state survives a restart.
3. For the present hour (L): only counted counters bend the field; an impaired one has no trust; the reading names
   each feed that has stepped down and since when.
4. For the drawing (R): nothing new to draw. Where the field has no trust the figures follow the typical week, and the
   panel says that the counts nearby are impaired, since when, and that what is shown is the usual.
- Done when a replay of the count lines from October to December 2026 steps down within one poll of 2 pm on 18
  November and has not stepped up since; a replay of a recovery steps up after the run and not before; a single
  stuck or silent pedestrian counter steps down alone; both cities' tests pass; and the hand-over gives the words the
  contract should gain.

**Wave 2 began on 8 December 2026**, on Viveka's word ("Start wave 2"), just after midnight: M and L, each an Opus
session in its own worktree cut from this branch at the commit that records this. What they are given beyond the plan:

- *For both.* The hand-overs' own sections for them: `handoff-network.md` ("What M must know"), `handoff-stations.md`
  ("What M and L must know", "What the occupancy categories mean", "The large grounds and venues"), `handoff-ends.md`
  ("What the model (M) must know to read the arrays"), `handoff-counts.md` and `scooter-shares.md`,
  `handoff-quality.md` ("What L must do"), `handoff-drawing.md` ("For the other workstreams").
- *For M.* N's first full bakes, cloned from the orchestrating session's worktree
  (`non-car-movement-modelling-dad473/web/public/<id>/city`, Sydney `cc98eb8ec4`, Melbourne `d869a81180`); S's and
  G's arrays cloned from their worktrees. N is rebaking for the malls and the stations' nodes: M works to a link's
  tile and id, and runs once more on N's second bake before it finishes. M writes the weeks in a step of its own
  after the bake, not in `paths.py`, which is N's.
- *For L.* Neither city's vehicle feed answers without a key, so L cannot see a live vehicle. The orchestrating
  session copied two hours of each city's history out for it, Monday 7 December from 8 am and from 5 pm, 240 frames
  of fifteen seconds each (`non-car-movement-modelling-dad473/.geo/recorded/<city>-history-2026-12-07-<hour>.json.gz`;
  a frame is `{t, rows}`, a row an entity's id, kind, place, bearing, speed and label). History keeps no `props`,
  so no stop status and no fullness is in them: an hour of whole snapshots, with both, is recorded for L once
  Transport for NSW answers again, and anything that needs the keyed feed itself is run here.

**The hand-overs of the small hours** (8 December 2026, about 4 am). N's follow-up, M, L and Q's second round all
handed over within the hour. Each was read against its diff here, and Q, L and M each went to an independent reviewer
as well, a subagent given the code and the rules and not this session's opinion.

- **N's follow-up is merged** (c96ca1b; N's d9c99d0 and 053f6ba). Checked here: the bake's 167 tests pass; against
  the pinned cities only the `p` tiles, `stations.json`, `meta.json`'s `built`, `stations` and `v`, and the order
  within 162 and 141 `l` tiles differ (`compare_city.py`, and `diff -rq` beside it); every key `city/stations.json`
  lists is the end of a walking link in the `p` tiles, in both cities (364 of 364 entries in Sydney, 1,327 of 1,328
  in Melbourne, Caroline Springs out of reach); Pitt Street Mall's link is 19.0 m wide and allows riding by its tag.
  The second bakes are in N's worktree, Sydney `7eae6431e1` and Melbourne `30281ba2ee`. What the check turned up
  and the hand-over left, for N's third round: one of Union Station's two nodes (`vic:rail:UNN`, key 1511308726)
  lies 424 m from the station, on a street corner, placed from one of its platform ids; `attach_ends` takes the
  first line within 0.3 m that the search returns and not the nearest, so a change anywhere can turn a join
  kilometres away (decided here: the nearest, and of two as near the smaller key, now, while nothing keeps a link's
  id); and R's `leaving()` starts a pulse only at a node marked as a station's entrance, which leaves out 83
  stations in Sydney, 94 in Melbourne, and every stop and wharf (decided here: the bake marks in byte 6 the nodes it
  lists, by the entry's kind, and R starts a pulse at any marked node an entry lists).
- **L is not merged.** Its review: nothing in it can stall or crash a running server, and its measures under node 22
  and 640 MB hold (ticks of 4 to 23 ms, 170 ms the first; heap 103 to 146 MB). But it is not dormant: it gates on
  `shared/movement/<id>/stations.json`, which both cities ship, and never reads `meta.json`, so a deploy would run
  it in both live cities, write its rows, and put its sentences in the City activity feed (confirmed here by
  reading). A malformed table stops the server starting, since `presentHour` is called outside `safe`. And some
  sentences say what is not so: a public holiday's ratio taken against a weekday's usual and called a Sunday's; "3
  of the last 6 buses" from six; a weather reading twenty hours old read as now; a fixture at one ground released
  from its neighbour's capacity. All back with L, a finding to a commit. **Decided here, on the history rows** (1.6
  to 2.7 GB a city a month as written): pulses are left out of the row written to history and `movement` is written
  once per five-minute block, the one reader (`/api/history/context`) flooring its time to five minutes anyway; L
  may make that change in `server/src/core/` as narrowly as it can be made. **New for Viveka:** the reading's
  sentences reach the City activity feed, which is a change to what a visitor reads, so L makes a page of every
  sentence it can say, with real examples, for her before any deploy. L's last check still waits for the morning's
  recording.
- **M is not merged.** The model ran on both of N's bakes in both cities; `validate.ts` passes its files; its
  writes change only `w`, `r` and `meta.json`'s `v` and `movement` (its own proof, and the reviewer's parse of all
  8,133 tiles). Its ten busiest links are places a resident would name, and the Harbour Bridge comes within ×1.09
  (cycleway) and ×1.48 (walkway). **Its level is weak and it says so:** of the sites left out of the fit, within a
  factor of two are 51% of Sydney's walking, 29% of Melbourne's, 44% and 37% of riding; both centres are
  under-stated, Melbourne's to a third. The review added what the hand-over did not have: a flat guess (the other
  sites' median count) does as well or better on level in three of the four (63 of 187 against the model's 55 for
  Melbourne walking, 60 of 110 against 48 for Sydney riding, 30 of 63 against 23 for Melbourne riding; only Sydney
  walking beats it, 63 against 48), while the model does rank the sites (Spearman 0.64 to 0.72; Melbourne riding
  0.39). The correction toward counts lifts Melbourne walking, each site's own count withheld, from 61 to 102 of
  209 within two. Faults the review found, each run or read again here, all back with M: `fit` is banded by the
  count while the page looks a link up by the model's volume, so the page would quote the wrong record; the
  correction takes counts the fit refuses (25 partial cross-sections marked observed, a Casey counter at half a
  person a day emptying its link); where two counts meet, the order of the file decides; a junction's count is set
  against every link within 30 m, which measures how the bake cut the junction; a site where the model lays
  nothing keeps volume 0 whatever was counted (Southern Cross Bridge, 17,033 a day); the write is not atomic and a
  failed proof exits 0. **M's three decisions, made here:** (a) the survey's kilometres stay held over the whole
  city, because the reviewer ran all three and it is not the cause (Melbourne walking 55 of 187 whole, 59 on the
  suburbs alone, 60 not held); the fit scales the walks from rail to 0.22 and from tram to 0.32 either way, so the
  fault to look for is in the loads, and M looks before anything is tuned; (b) the gaps riders walk across go into
  the bake, flagged (the contract's amendments from wave 2); (c) footways mapped twice are merged in the bake, N
  measuring first. M runs again on N's third bake.
- **N's third round** is under way: the nearest join, the stations' marks, Union Station's stray node, the gaps
  riders walk across, and a measure of the doubled footways; it bakes on this session's word. **For R, when N's
  round is merged:** a pulse at any marked node an entry lists; riders at walking pace on a flagged link; then the
  sheets drawn again on the model's weeks, which is what goes to Viveka.
- **Q's second round is not merged** (see "Toward the first deploy").

**At first light** (8 December 2026, about 6 am). N, M and L handed over again; Q was still measuring its third
round.

- **N has the word to bake**, Melbourne then Sydney, on commits 0f47fc9 and db70b8b (173 bake tests pass, run
  here) and one more for the footways. Two decisions it asked for, made here and written into the contract's
  amendments above. *The gaps riders walk across:* M's rule as built, steps kept. It is the rule the model's
  results were got with, link for link; the Harbour Bridge's steps are among them; the narrower rule N measured
  (open a walk only where riding round is four times as far, 443 and 566 km) would put the model's cost into the
  bake. The price is that 1,314 and 1,988 km of footpath and crossing carry the riding bit, and R's people code,
  the one reader of that bit outside the model, must read bit 7 before any `p` tile reaches a visitor. *Footways
  mapped twice:* N's 3 m rule. N's measure also says what the rule cannot do: in the centres most parallels are
  mapped footways beside mapped footways (36 km in Sydney, 15 km in Melbourne), which the bake keeps, so the
  centres' empty links are the model's or the drawing's to spread. Item 1 renumbers about 8,460 links in Sydney
  and 44,800 in Melbourne: whatever is keyed by link id is matched again. Union Station's far node came from a
  rail replacement bus stop, which the bake now skips (245 such stops in the feeds), so S drops nothing.
- **M's second round** (to 47d0f02) mends the review's nine findings, a commit and a failing-first test each, and
  is not yet checked: it goes to an independent reviewer once its tables are the third bake's. On the second bake
  with the mends Sydney's riding is 63 of 110 within two (48 before; flat guess 60), Sydney's walking 63 of 123
  (flat guess 47) and Melbourne's walking 56 of 187, below its flat guess of 63. Its look at the walks from
  stations found that the fit gives them next to nothing whether or not the survey's kilometres are held, that
  four count lines at Melbourne's station mouths hold three quarters of the pull, and two faults: every walk
  leaves by the entrance nearest its destination, a lift as readily as the stairs (Melbourne Central's Swanston
  Street lift, 25,567 a weekday at scale one against 630 counted), and the walks are long against the surveys
  (0.63 km in Melbourne and 0.68 in Sydney against legs of 0.50 and 0.6). **Decided here, for M to do while N
  bakes:** a station's walks are shared among its entrances by weight and distance, the weight from what
  OpenStreetMap maps at each (if it cannot tell that lift from stairs, M stops and says so, and the kind comes
  through S or N in a later round); the walks to stops are held to each city's own survey's mean leg, keeping the
  published proportion between the walk to a train and to a tram or bus; the test on left-out sites before and
  after each; nothing else tuned, and the fit not reshaped round four sites. M also reports, changing nothing,
  what the three crossing and lane count lines among those four count against the links they are matched to. M
  adds `baseline` and `rank` to `Fit` in `shapes.ts`.
- **L's second round** (to b459dba) claims all of its review mended and the reading dormant until the baked city
  names `movement`; an independent reviewer has it. Its sheet of every sentence
  (`docs/active-travel/sentences.html` on its branch) goes to Viveka once the review has read the sentences. One
  thing the sheet itself raises looks like a fault and is with the reviewer: the counters' sentence sets a Monday
  night against a weekday mean that includes Friday nights ("28% fewer than the usual" at 11 pm on a Monday), so it
  would say so every Monday.
- **L's second round, reviewed** (8 December, about 6:20 am): safe to merge and to lie dormant, **not fit to wake**.
  The reviewer started the server five ways and saw the gate hold (no timer, reading, history row or sentence
  unless the baked city names `movement`), and measured it under node 22 and 640 MB (231 to 255 MB peak resident
  for the whole process, a first reading 165 ms, a reading 5 to 18 ms). It is held out of the plan branch all the
  same until its third round, because the plan branch is about to be deployed for Melbourne's counters and
  Viveka's word covers that alone. Findings, the first, second, fourth and sixth run again here, all back with L:
  the mend against a burst of arrivals at restart drops real trains in Sydney for good (Sydney Trains gives a
  train a new id at Central: 107 of the timetable's 178 arrivals found at 8 am where 176 were before, Bondi
  Junction's trains none), with its test loosened to pass; after midnight the counters' sentence names the wrong
  day and passes the holiday rule; darkness alone makes the weather's sentence, sometimes falsely ("dark, where
  this hour is light on 100% of days" at 7 am in late March, with no weather read); a reading that cannot be made
  leaves the last one served with no age; a sentence that persists keeps the time it was first said; the ground's
  sentence is said where no pulse is sent. **Decided here:** the counters' sentence is set against that day of the
  week's usual and said only at 15% or more and beyond two standard deviations of that hour's ordinary spread
  (the reviewer measured it said in 38% of the year's hours for walking as coded, 5% so); C adds each live
  counter's mean by day of the week and each feed's spread by hour of the week to the counts table, as optional
  fields, and until a table carries them the sentence is not said. Light is part of the hour's usual and makes no
  sentence. A sentence about a counted hour carries that hour in its id. A reading carries its end, and **R's page
  ignores one past it** (to go with R's other asks). For Viveka on the sheet: whether sentences that describe what
  the map draws should carry a label of their own, where they are now marked "Inferred".

**After the first deploy** (8 December 2026, about 9:15 am; the deploy itself is recorded under "Toward the first
deploy").

- **Merged into the plan branch:** C's follow-up (b32b046: `byWeekday` on all 446 live sites and `spread` on each
  live feed, its means equal to the reviewer's independent working at every value by C's check; the table grows
  from 497 to 825 KB) and N's third round (1eec561). N's third bakes, Melbourne 9a69060edf and Sydney c2e598723d,
  were compared here byte for byte with the pinned cities b83ba1c6b2 and acfe1dcf21: only the `p` tiles,
  `stations.json`, `meta.json` and 147 and 157 `l` tiles differ, and in Sydney `shapes.json`, the same content
  with two bus routes' keys in another order (Viveka, asked by N: "Leave it"). Bit 7 is on 586,176 links in
  Melbourne and 360,118 in Sydney, the model's rule's link for link by N's check; the Harbour Bridge's cycleway is
  joined at both ends for a rider, its north end a ramp. On the trial merge the typecheck was clean, Melbourne's
  575 and Sydney's 408 tests and the bake's 175 passed. Then the branch was brought up to `sydney` (6006c80).
  **Sydney's pin has moved to ba401db6e8** (the measured junction at Springwood), so Sydney is baked again on
  this code before any pin carries `p` tiles; the third bake serves the model and the drawing meanwhile. Still to
  mend in the bake when it next runs: the tile lists in `meta.json` and the bus routes in `shapes.json` come out
  in an order that differs between bakes.
- **M** found, looking at the three count lines it was asked about, that a site's links were every parallel link
  near its point, so the pieces of one footway in series were summed as if side by side (93 of Melbourne's 227
  walking sites, 83 of Sydney's 133). Mended on its word here. Left-out sites within two after it: Sydney
  walking 69 of 123 (63 before; flat guess 47), Melbourne walking 45 of 187 (56 before; flat guess 63), with
  Melbourne's centre now at 0.29 of its counts. So Melbourne's level without counts is below a flat guess, and
  what a visitor is shown near counters rests on the correction toward them. The mend exposed two more faults,
  which M mends before it runs the third bakes: a site matched along its nearest link's direction, which at some
  Sydney surveys runs across the counted street; and one correction factor for a link's whole week, weekend
  included, which puts the Harbour Bridge walkway's weekday at 2.5 times its count. Decision 1 stopped or done
  and decision 2 done, by its report: the walks to stops reach their survey means and the fit scales the walks
  to trains about as before.
- **L's third round** (to 8facaf8) claims the review's eight findings mended and awaits C's fields, now merged,
  and the morning's recording, now whole (240 frames a city from 7:45 to 9:05 am; Sydney's with occupancy on
  every bus, 104 of 200 trains, the Metro and 8 of 38 light rail vehicles). It goes to the same reviewer when the
  counters' sentence is wired and the replays run.
- **S** has the names the live feeds reported that its table lacks (Circular Quay's numbered wharves and Rose Bay
  Wharf for the ferries; Wynyard, Central, Town Hall and Circular Quay Station for light rail) to check over the
  whole recording and add.
- **R** has its asks: bit 7 read wherever the riding bit is (walking pace there, nothing said of riding where
  the week has no rider), a pulse at any marked node an entry lists, a reading past its end ignored. The sheets
  on the model's weeks follow M's rerun.
- **Q's next round** is the fifth review's later work (the bound on refusing a lesser look, a lines-alive answer
  cut short, the empty mark forgotten at start, the failed-poll message's words, one test through the `Runner`
  and `Store`) and a log of every poll of the three portals for 24 hours, which the decision on second looks
  waits for.

**Mid-morning** (8 December 2026, about 10:40 am). S, R, Q, L and M handed over within the hour.

- **`sydney` moved to a72977d** at 9:40 am, from another session: the selection's outline, and the pedestrian
  counters drawn as small green dots that buildings hide until near (`dot: 0.7` on the people layer). It went out
  on top of the counters' deploy, so both servers restarted a second time that morning, and `sydney` on GitHub
  holds it. The plan branch was brought up to it (1790c91).
- **S's names, merged (6685a22).** Nine of the ten names the morning's feeds gave and the table lacked are on six
  entries: Circular Quay Wharf 2 to 5 on Circular Quay's wharf, and Central, Town Hall, Wynyard, Circular Quay
  and Westmead Station on the light rail stop beside each, which the feed names so only while a tram is on its
  way there. Checked here: the table before and after differs in those six entries' names alone, no name stands
  for two entries of one feed, and in the recording the vehicles giving each name are at or on their way to the
  entry it joined. Rose Bay Wharf (154 sightings) has no entry, the week the ferry figures came from having no
  call there; it stays listed as lacking until S's table is next built.
- **R's three changes, merged (6cbb72e).** Read against the diff: a link with bit 7 carries its riders on foot
  at a walker's pace, beside the bicycle up close; its panel speaks of riders only where the riding week has
  them ("Some riders walk their bicycles here at this hour. Estimated by the model."); a tile without weeks puts
  no default rider on one; a pulse leaves from any marked node an entry lists (entries with a link to leave by:
  Sydney 198 to 362 of 364, Melbourne 215 to 1,327 of 1,327, by R's count); a reading past its `until` is no
  reading and the typical week is drawn. On the merge the typecheck was clean, Sydney's 420 and Melbourne's 586
  tests passed and both cities built. R has the word to spread the densities' recompute over frames on a new
  reading, a reading's end and playback's jump (it was every tile in one frame, 12 to 16 ms, which L's reading
  every 15 s would make four times a minute).
- **Q's fifth round (e72416b), L's third (ced776d) and M's (c82caf4)** are each with an independent reviewer;
  none is merged.

**The sixth review of Q** (8 December 2026, about 11:05 am; the same reviewer, on round 5, `8236dfc..e72416b`).
Verdict: round 5 does not replace round 4 on the live site. Its scripts are in the scratchpad's `review-q4/r5/`;
`night-real.mts`, `purge.mts` and `cost.mts` were run again here and gave its figures.

1. **A fault in both rounds, live now, found from the day's log.** After the night's emptying the City's
   pedestrian table comes back holding only the minutes since about 1:10 am, not sixteen hours. The adapter takes
   a counter with nothing in the table as silent from fourteen hours before the newest minute, so a counter that
   has only counted nobody since 1:10 am is called missing over a span that usually sees thousands. Played back
   on the real table's shape: eleven sound counters read "Missing: no count since at least 2 pm …" at 3:39 am,
   nine at 6:39, six at 7:39, none at 8:39 (2,880 counter-minutes). On the live site at 10:37 am two counters
   read "Missing: no count since at least 8 pm on 7 December", a since the table cannot show. **Q mends this
   first and alone**, on round 4 with the pieces of round 5 the reviewer found sound (the failed polls' marks
   kept in memory only, the words, the log tools) and without the two below; it is deployed that evening on the
   reviewer's pass, before the table next empties.
2. **The lines-alive check (b298ebf) has no bound.** One line gone from that answer for good puts the whole feed
   on "Missing since …" for forty days while the other lines answer every hour. Decided: a line left out for
   longer than ten minutes is that line's absence; the answer is taken and the others keep their counts.
3. **The ten-minute bound (6e6829d) shows short figures as counts**: Melbourne Central 563 for an hour it
   counted 1,877, twenty minutes over 97 counters; at 8% the feed impaired for 145 minutes. Round 4's cost there
   is a gap and a list up to forty minutes old, and under the site's rule a gap breaks nothing where a wrong
   count does. Decided: the bound returns in the reviewer's both-ways form (after ten minutes the lesser look is
   taken so that the polls stop failing, and is shown as counts only if it qualifies against the usual; else
   every counter shows its usual for that hour and no standing moves), and not before the day's log is whole,
   since a table that drains slowly would still show 44 minutes of wrong counts in simulation and how the real
   one drains is not yet known.
4. A caveat that calls a lesser hour "the City revising it" states a guess; two Sources lines speak the code's
   words ("the lines alive", "the days asked over"). Back to Q.

The log so far (9:14 to 10:59 am): every request answered; new minutes in batches fifteen minutes apart, 25 to
31 minutes old when first seen; each hour whole when first shown, 49 minutes after it ended; no sum, count or
newest minute ever fell. Under production's limits round 5 costs what round 4 does.

**L's third round, reviewed** (8 December 2026, about 11:10 am; the same reviewer, on ced776d; scripts in the
scratchpad's `review-l2/r3/`). Safe to merge dormant: with no `movement` named the server starts the same twelve
timers and answers `/api/snapshot` and `/api/sources` as before, byte for byte; ten spoilt or missing tables
stopped nothing. All of round 2's findings are mended but one, half. Not yet fit to wake, for four matters of
truth, the first run again here on the morning's recording:

1. **Trains are counted at stations they pass.** A train's report is 50 s old at the median when the watch
   looks, and a hold timed from the report is met on the second look at one stale report. Macdonaldtown: 54
   arrivals in 80 minutes against 14.6 timetabled, among them T4 14, T9 6 and T8 1, lines that do not call
   there; 15 of the 166 stations trains alone serve are at 1.5 times their timetable or more. The trains'
   entities carry no speed and no stop status. Decided: a train is counted only where the station's entry
   lists its line, and the hold is timed so that one stale report cannot meet it, the rule chosen on the
   recording against the timetable station by station.
2. **"4 of 4 buses reported standing room only"** counted only the buses that came to rest at one of the 69
   bus stops in the stations table; the feed had 13 on the route, 6 at standing room. Decided: of every bus
   the feed showed on the line in the block, said only with enough buses and a share that chance does not
   make.
3. The counters' sentence took a new id each quarter-hour, and so was said four times an hour. Its id is
   the counted hour's.
4. In history every reading is past its `until`, so playback, which now drops such a reading (R's change),
   would apply none. The row kept carries its block's end.

Words, decided: a pulse gives the vehicle's reported fullness as reported, observed, and no "than usual"
(72% of pulses with a fullness claimed one or the other); the weather's sentence gives what the map draws
or no figure (it gave the rain's 23% where the map drew 4% fewer). The contract's `Pulse` gains an optional
`span`, seconds, for a ground's crowd: L's half now, R's after L's review. The counters' sentence on C's
fields is said in 4.2% of the archive's hours (29% at a flat 15%), clustered on days the riding counts fell
too. Cost at node 22 and 640 MB: a reading 10 to 14 ms at the median, 21 ms at most; the review's process,
without the server, 163 to 174 MB resident at its peak; history 187 MB a month for Sydney, 19 for Melbourne. L's branch stays out of the plan
branch until its fourth round is reviewed, so that the evening's deploy carries the fallback's mend and
nothing else that runs.

**M, reviewed** (8 December 2026, about 11:25 am; a fresh reviewer, on c82caf4 and the weeks written into
clones of N's third bakes; scripts in the scratchpad's `review-m3/`). The figures are what the code produces:
a rerun from the cached loads gives both written cities byte for byte and both reports value for value, and
Sydney's loads made from nothing are identical. The write is exact: only `w` and `r` differ in the `p` tiles,
`meta.json` in `v` and `movement`. No left-out site shares a link with a site its fit was shown, and 19 of 22
mutations are caught. Safe to merge as code run by hand. **None of the four written weeks is fit to draw as it
stands**; Sydney's walking is nearest. `fit_experiments.py` and `week_observed.py` were run again here for
Melbourne and gave the reviewer's figures.

1. **The fit makes the model worse at sites it was not shown, in all four cases, and the cause is the
   survey's kilometres held as an equality.** Left out with every site within 250 m, within a factor of two:

   | | As written | Flat guess | A line on distance from the centre | As laid, unfitted | As laid, one level | No kilometres held |
   |---|---|---|---|---|---|---|
   | Melbourne walking, 187 | 48 | 63 | 83 | 71 | 85 | 85 (1.94 times the survey's) |
   | Melbourne riding, 79 | 19 | 26 | 23 | 28 | 21 | 17 |
   | Sydney walking, 123 | 75 | 47 | 66 | 86 | 81 | 90 (1.36 times) |
   | Sydney riding, 110 | 64 | 60 | 61 | 68 | 64 | |

   Melbourne's survey has 2,541,178 km walked on a weekday; the components laid from homes take 67% of it, and
   the walks to stops alone at their laid level are 1,346,896 km. So the fit cuts the walks to trains to a
   tenth to a quarter and spends what is left where the counters stand. No change of loss, weight or bound
   reaches the flat guess in Melbourne while the kilometres are held. **Decided:** the survey holds what it
   measures, the trips laid from homes, and no more. The walks to stops stand at their laid level, which
   comes from counted boardings and the survey's mean walk to a stop. Lunch, the walks between shops and
   visitors are fitted to counts, each by one bounded scale that is never nought and not by band of hours,
   the misses measured in logs. The city's kilometres against the survey's are reported, not held: a street
   count sees legs to stops, visitors and short walks that a household survey records elsewhere,
   under-reports or does not cover. The fit is written only if it beats the model as laid at left-out sites;
   the fair baselines are reported beside it. This amends the test under "M. The model": each council's
   walking trips within 20% of its survey total is asked of the trips laid from homes, where the reviewer
   found it an identity, and the whole is a figure reported.
2. **A link written observed does not always carry its own count.** The correction takes a link touching
   another counted link as carried in full by that count too: a quarter of Melbourne's 214 observed walking
   sites are more than 25% from their own weekday count (RMIT Building 14 counts 12,993 and is written
   2,895), and the page's hour comes within 25% of the counted hour in a third of hours. The page says
   "counted here". **Decided:** a counted link is written with its own count, and is `observed` only if the
   page's weekday hours come within 25% of the counted hours in nine of ten; else the counted sites get
   classes from their own profiles, or the link is `tied`.
3. **Junction counts made 722 Sydney riding links observed**, each arm at the junction's ratio uncapped:
   the Cahill Expressway's on-ramp at Macquarie Street reads 760 riders a weekday, counted. **Decided:** an
   arm is `tied` at most, its ratio capped. N is asked why the expressway carries the riding bit.
4. **Matches still wrong by rule:** names of the form "Intersection of …" fall to the nearest link (George
   Street at Liverpool Street, the largest count, on two stubs across the street); doorways, lifts and
   barriers set against streets; count lines of one camera 2 to 15 m apart on one link (46 of Melbourne's
   227 walking sites and 53 of 186 riding share a link with another); a count across its link's direction;
   8 of 52 riding sections with two pieces in series. Each back to M as a rule.
5. **Riders counted on crossings are riding**, not walking their bicycles: a median 11% of the walkers on
   the same line, with the road lines' share in the commuting peaks. **Decided** (M's open choice): they
   stay out of the riding fit, test and correction until set against the riding link that runs through
   beside the crossing; the push keeps its price; no link says riders walk their bicycles there as counted.
6. **Walking for its own sake is 7 to 10 times under** on Sydney's park and foreshore paths by the
   repository's counts (Glebe Foreshore 3,465 against 523, Hyde Park 3,784 against 292), and the week calls
   the Bondi to Bronte walk quiet. M is to say what walks for recreation and mend it, or write such paths
   with a basis the page gives no word for.
7. The record left out the sites where the model lays nobody and those matched to no link, and tested a
   site in a band other than the page looks it up in. `write.version` omits `stations.json`.

M's branch stays out of the plan branch until this round is reviewed. The sheets for Viveka wait for the
weeks it writes.

**Midday** (8 December 2026, 12:15 to 12:45 pm).

- **Q's night mend, reviewed and merged (fb7d67e).** The tree is round 4 with round 5's two unsound commits
  reverted, its sound ones kept, and the mend: the request for the lines alive asks each counter's oldest minute
  too, and a silence is dated from the counter's newest minute in the table, else from its newest minute as
  the table last showed it, else from the table's oldest minute. The seventh review (the same reviewer, on
  2468a16; scripts in `review-q4/r6/`): safe to deploy that night in place of round 4. In the night played
  back no sound counter is called missing (11 at once before); on the City's real answers of the morning, from
  the day's log, 98 counters show counts throughout and the one with nothing in the table all day reads
  "Missing: no count since at least 2 am", where round 4 read "since at least 8 pm on 7 December". Nothing
  round 4 had right goes wrong; a wrong or absent oldest minute falls back to round 4's behaviour and fails
  no poll; on a store round 4 wrote, which is the live server's case, no poll fails for it. Cost under node 22
  at 640 MB: within noise of round 4. `night-real.mts` and `night-map.mts` were run again here. On the merge
  (the plan branch with it, tried in the scratch worktree) the typecheck was clean, Sydney's 420 and
  Melbourne's 590 tests passed and both cities built; a server run on it at 12:21 pm on the store round 4's
  trial left, against the City's portals, showed the live site's counters (98 counted, 2 on their usual, the
  count lines impaired) with the one date mended, 274 MB resident, no console error.
  **What a visitor will notice, which is not what was first told to Viveka:** in the small hours the dozen
  or so counters that have counted nobody since the table came back are off the map until each first counts
  (the last at 8:50 am on 8 December's pattern), 1,933 counter-minutes against round 4's 1,164 off the map and
  795 on it under false words. A counter round 4 had already called missing keeps round 4's words. Q's round
  six begins with that: such a counter on its usual with "No count for this hour." It is deployed in the
  evening as Viveka was told, outside the peak, well before the table empties at about 2 am.
- **L's fourth round, reviewed** (the same reviewer, on c581cd6; scripts in `review-l2/r4/`). Safe to merge
  dormant. A train is counted only where its line calls (Macdonaldtown 20 against 14.6, where it was 54); the
  counters' sentence has one id an hour; the words, the sources and a ground's `span` pass. Two things stand:
  the hold of 30 s from the first look was fitted to the recording that looks every 20 s, and at the server's
  15 s the two recordings of 7 December each put 12 stations at 1.5 times their timetable or more
  (`trains.mts`, run again here); and in playback a reading is drawn in 0.8% of seconds, since the history
  call gives each block the row before it, which has ended. **Decided:** 45 s from the first look in both
  cities (2 and 6 stations over; a tenth of arrivals missed and none invented); the row kept in history ends
  two blocks and a period after its own; and the fuller sentence is not said until the week's tally of the
  feeds' fullness gives each line its usual as the feed reports it, since its threshold was a fit to the
  one morning with fullness and route 616X was said in every block. A fifth, short round, then it merges.
  **The sentence sheet went to Viveka** as it stands at c581cd6, with its five questions.
- **M's next round (4192d7a)** is with its reviewer: by its own report Sydney's walking is at 85 of 120
  left-out sites within a factor of two (flat guess 48, the line on distance 58) and Sydney's riding at 69 of
  110 (60, 61), Melbourne's walking at 76 of 149 (59, 80) and riding at 23 of 55 (32, 27); the bound of four
  binds in Melbourne's walking and in riding for recreation in both cities; the Harbour Bridge's cycleway is at
  2.78 times the State's figure.
- **N** found the Cahill's riders on its ramps, which OpenStreetMap tags open to bicycles, and closed to
  riders the motorways and ramps Transport for NSW's network calls motor only (7097ac0: 102 links, 10.07 km in
  Sydney, none in Melbourne; 190.6 of Sydney's 209.1 km of motorway riding is on shoulders the State marks for
  riders and stays). The tile lists and bus routes now come out in one order (e0763d0). The bake's 195 tests
  pass. Sydney is baked once more when the model's weeks pass, on the pin then current.
- **R** spread the densities' recompute (5457e9b: a pass is at most a tile a frame, under 0.6 s) and found
  that the links out of a station hold a fraction of a crowd: Accor Stadium's 1.2% in L's 35 minutes, the MCG's
  9.4%, and 13% of a 300-person train at Sydney's median station. **Decided:** the page gives a link leaving
  a marked node places at the walkers' smallest gap, whatever its week; a ground's crowd reads `span` and is
  added to the stream's density for it; carrying a crowd on to the ground waits until people are first live.
- N's and R's commits merge after the evening's deploy, which carries the night mend and nothing else that
  runs.

**M's second review** (8 December 2026, about 12:55 pm; the same reviewer, on 9d4c2a2; scripts in
`review-m3/r2/`; `week_default.py` run again here for Sydney). A rerun on fresh clones gives both written
cities byte for byte and both reports value for value; `v` hashes `stations.json`; every test site removed
has a rule, and the removals did not lift the score (the old fit on the new sites is 47 of 149). Observed links
carry their own weekday count (99.3 to 100% of hours within 25%), no junction arm is observed, 25 of 28
mutations are caught. Left out with their neighbours, within a factor of two, by the reviewer's own scoring:

| | Written | Flat guess | Line on distance |
|---|---|---|---|
| Melbourne walking, 149 | 76 (one level, at the bound of 4; free it is 4.16) | 59 | 80 |
| Melbourne riding, 49 | 23 (the fit) | 32 | 27 |
| Sydney walking, 120 | 85 (one level, 3.62) | 48 | 58 |
| Sydney riding, 110 | 69 (the fit) | 60 | 61 |

In all four the yardsticks miss by less in logs: the model's misses are fewer and larger. **Verdicts:** Sydney's
walking is fit to draw as estimated on streets, malls and crossings; Melbourne's walking as words, no better at
its counted streets than a line on distance from the centre, which is how it is to be put to Viveka; Sydney's
riding only where a junction count ties it; Melbourne's riding not. Safe to merge as code run by hand once
`npm test` is mended (`test_model.py` needs scipy, which the Mac's own python lacks: 1 of 411 fails).

- **The park and shore paths left with the bake's week are drawn several times busier than what they join**
  (a median 14.4 times in Melbourne and 8.6 in Sydney; school grounds at 798 a weekday beside empty streets),
  and the rule that chose them, by cell, misses the promenades, which stay at a tenth to a fifth of their
  counts (Southbank 28,566 counted against 5,043; Circular Quay East 36,212 against 2,851). **Decided:** no
  path keeps the bake's constant. M builds the walk for its own sake: its paths chosen by the path, its
  kilometres held to what each survey records as walking for recreation, visitors reaching the same paths,
  tested apart against the counts named for parks, foreshores and promenades (1 of 7 within two in Sydney now,
  5 of 32 in Melbourne).
- **Riding's fault is in the routes, not the scales.** They pile riders onto a few trails and leave the
  bicycle streets empty (Canning Street 3 riders a weekday at Pigdon Street; Royal Parade 41 as laid where the
  State counts 1,984; the Harbour Bridge's cycleway 2.78 times its count; Sydney's suburban trails a median
  4.15 times the State's old counters), and every class has the weekend at a weekday's level where the
  counters have it at 0.39 to 0.47. The riding fit beats the model as laid by one site of 110 in Sydney and is
  worse at the sites never shown in both cities. **Decided:** riding is written as laid; the routes and the
  week's shape are M's next round, after walking.
- **Walking goes first**: to the reviewer, to R for the sheets, to Viveka, and to the live site, before riding.

**Early afternoon** (8 December 2026, about 2 pm).

- **L's fifth round (ae3400b), checked here with the reviewer's scripts.** With 45 s from the first look the
  recordings of 7 December give Sydney 2,333 of 2,564 arrivals at 8 am with 2 stations at 1.5 times the
  timetable or more, and 2,326 of 2,586 at 5 pm with 6; Melbourne 3,523 of 3,833 with 8; none at a station off
  the train's line. The history call now gives each block a reading that covers it. The fuller sentence reads
  an optional `shared/movement/<id>/feed-fullness.json` (line, kind of day, hour, vehicles seen, vehicles at
  standing room, days) and says nothing without it; its words would be "…6 of 13 buses reported standing room
  only; usually 6% do at this hour on a weekday." It merges after the evening's deploy. The sheet as of this
  round went to Viveka in place of the first, with six questions.
- **M's walking (0fb711a).** The streets alone: Sydney 84 of 112 left-out sites within a factor of two at a
  median of 1.12 (flat guess 44, distance 53); Melbourne 69 of 135 at 0.76 (51, 72). The walk for its own
  sake, built and tested apart, is not sound: 1 of 6 in Sydney at a median of 0.13, 6 of 16 in Melbourne at
  0.41. Held to the survey, it comes to about 30 people a weekday on a metre of Sydney's paths where the
  counted ones carry thousands: the survey holds how much people walk for its own sake, not where. Visitors
  were one trip a place, 1,425 a weekday in all of Sydney. **Decided:** the model's figures stay on those
  paths, each naming a source of its own that carries the record of the test apart (a source in
  `movement.json` may carry a `fit`: the contract's one addition), and the panel gives no word of busy or
  quiet there; visitors get a mass from open counts of visitors (Wikidata's visitors a year, the grounds S
  holds; a stated default by kind) and stand at their laid level; the walks from work at midday are held to
  the surveys' rate and length, not one a job times a fitted level, which had put 19,007 a weekday on the
  Austin Hospital's footpath. Then the reviewer, then R's sheets. Where people walk for its own sake is later
  work that wants counts the cities do not have.
- **R (c83bf68).** A walking link that leaves a marked node has places 1.6 m apart whatever its week: a
  train's 300 drawn in 90 s goes from 13% to 82% at Sydney's median station and 2% to 63% at Melbourne's; the
  MCG's crowd in its span from 9.4% to 62%. A ground's crowd reads `span`. Found and mended: every pulse walked
  every stream of every loaded tile, 15 s a pass in Sydney and 54 s in Melbourne with 400 pulses, now 23 and
  47 ms. The room costs 8 to 14% more slots and 12 to 18% of how far figures reach up close. **Decided:**
  stops take one lane at 3.2 m, stations and wharves stay whole, which keeps most of the reach.
- **R again (1fb6ebb), about 2:20 pm.** With stops at one lane the reach up close is 360 / 317 / 241 m in
  Melbourne at high, medium and low (383 / 332 / 241 before any room) and 323 / 280 / 237 m in Sydney (346 /
  293 / 241); a stop's typical 30 come out whole in 90 s and a tram's 100 at 78% in Melbourne; grounds served
  by tram stops lose some (the MCG 62 to 51%). A link whose ends are both one station's nodes is counted once.
  The words for a path walked for its own sake, built against a fixture for Viveka to judge on the sheets:
  "People come here to walk. The model draws too few.", and unfolded, "At 1 of 6 counted paths like this one
  the model came within a factor of two; typically it gave about an eighth of the count."
- **The three branches that wait for the evening's deploy were tried together** on the plan branch (cafd127)
  in the scratch worktree: N's motorway rule and fixed order, R to 1fb6ebb, L to ae3400b. They merge without
  conflict; the typecheck is clean, Sydney's 601 and Melbourne's 757 tests and the bake's 195 pass, and both
  cities build. Before any deploy that carries L, each city is started as deployed and its answers compared
  with the live site's, since L's reviewer checked it dormant on its own branch and not in this company.
- **Q's quiet counters, reviewed and merged (132386f), about 2:45 pm.** One condition in
  `melbourne-sensors.ts` (40209e9): a counter with nothing in the table, not yet due to be called missing,
  shows its usual with "No count for this hour." while the counts table knows it. The reviewer's first report
  of its eighth review: safe to deploy that night with the night mend. The thirteen quiet counters are off
  the map for no minute (1,933 counter-minutes on the night mend) and on their usual for 1,947; the minutes
  shown as counts are the night mend's in every script; a counter the counts table does not know stays off the
  map; on the City's real answers of the day's log, no poll fails. This tree, unlike the one measured in the
  morning, holds the counts table's newer fields (825 KB where the live server's is 497 KB): under node 22 at
  640 MB that costs 0.6 MB of heap and 2 ms once, and a cold start adds 35 to 36 MB resident in December and 59
  to 61 MB in October, within the morning's figures. `night-map.mts` and `night-real.mts` were run again here
  on the plan branch with it; the typecheck was clean, Sydney's 420 and Melbourne's 592 tests passed and both
  cities built. So the evening's deploy carries both mends: in the small hours the quiet counters show their
  usual with those words, which Viveka was told at 2:35 pm. Against what is live it changes Q's three adapter
  files and one caveat, Melbourne's counts table, the names in Sydney's stations table, and the people's page
  code and the movement types, which nothing live reads.
- **Q's round six (cd66d79)** is with the same reviewer and is not for the live site before the day's log
  is whole: the both-ways bound with the fall's mark stored, the lines-alive check bounded at ten minutes, a
  since from before the table's reach dated again, the table's oldest minute taken from the third-oldest
  counter, the caveat's words.
- **M's walking, held to the surveys (51d322c), about 3:30 pm.** Lunch is VISTA's walks from work, 0.069 a
  worker a weekday of 579 m (Sydney's by the HTS, 0.104 and 528 m), about a fiftieth of what the fit had made
  it; visitors have a mass from open counts at six places and a default elsewhere; the paths walked for their
  own sake name a source that carries its own record. Walking then comes near the surveys (kilometres 1.36
  times Melbourne's and 1.22 times Sydney's, where they were 2.18 and 1.72; 26 of 31 and 31 of 33 councils
  within 20%, where none were) and the streets' record falls: Sydney 73 of 112 left-out sites within a factor
  of two (84 the round before), Melbourne 48 of 134 (69), below the flat guess's 52. One level over the whole
  model would reach 75 and 72: the pattern holds and the centres are short by about half. **Decided** (M's
  decision 9, which it stopped to ask): the walkers the earlier fit laid under lunch's name get a component of
  their own, "walks about a centre", laid between a centre's places and held at both ends (what a place sends
  by its jobs, shops and stops; what it draws by its size as a place to go), fitted by one scale under the same
  rule. A street count is the truth about a street and a household survey a lower bound on walking; the source's
  note says that the model lays more walking in centres than the surveys record, by how much, and that the
  counts are why. The trips laid from homes stay held. Then the reviewer.
- **M's walks about a centre (b148327), about 5:15 pm; with the reviewer.** By M's report the left-out rule
  writes Melbourne with the centre's walks alone at a scale of 2.71, 80 of 134 streets within a factor of two
  (48 the round before; flat guess 52, the line on distance 73), and Sydney with them beside the walks between
  shops at 1.04, 82 of 112 (73; 44, 53). The centre adds 156% of the survey's walking kilometres in Melbourne
  and 45% in Sydney; the trips laid from homes stay within 20% of the survey in every council. `fit.walk.how`
  carries the sentence for a visitor ("In Sydney's centres the model lays more walking than the New South
  Wales Household Travel Survey records, adding 45% to the city's walking by the survey's measure, because
  the street counts find more people on foot there."), with no change to the contract. M's new finding, its
  decision 10: Melbourne's one scale is laid wherever people work, so walking's kilometres come to 5.09 times
  the survey's in Greater Dandenong and 3.48 in Hume, while Casey's five counts, never shown to the fit, went
  from 0.12 of the count to 1.56. The reviewer is asked to weigh it on every count outside the central cities
  before anything is built.
- **Walking, reviewed a third time** (about 6 pm; the same reviewer, on b148327; scripts in
  `review-m3/r3/`). Every figure reproduces by its own fit and scoring and a rerun gives both written cities
  byte for byte; safe to merge as code run by hand. The centre's win holds whatever radius is left out
  (Melbourne 80, 81 and 80 of 134 at 250 m, 500 m and 1 km, while the line on distance falls from 73 to 59)
  and at the sites never shown (10 of 19 against 3 as laid). **Sydney's streets are fit to be drawn**; its
  scale is 1.04 and shows no trend by distance or density. **Melbourne's are fit inside the City of
  Melbourne**, where all 134 of its sites lie: 82% of the centre's kilometres are laid outside it, at a scale
  the sites' own range does not reach (they have 12,726 to 478,503 people present within 800 m; the busiest
  suburban links 7,634 to 54,692; Casey's counted villages 7,115 to 13,107, where the written week is 1.56 to
  3.25 times the counts and a scale of one gives 0.63 to 1.33). M's exponent, fitted by the left-out rule,
  comes out at 0.25 in every fold and changes nothing; a cap by council binds first where the counts are.
  **Decided (M's decision 10):** the fitted scale holds where the people present are at or above the lower
  quartile of the fit's sites'; it is one, the stated assumption of one such walk a person present, at or
  below the least of them; between, a straight line against the logarithm. The knots come from the fit's
  sites alone; no count is spent and Casey's stay never shown; no line on a map halves a street. Also to M:
  the sentences in `fit.walk.how` are untrue as a visitor reads them and are written again after the
  decision; shops under one roof send no walks to one another on the network (14,838 a weekday were laid on a
  service road in a tunnel under Eastland); the paths' record is taken by the link and not the count's name
  (Melbourne 7 of 28 at a median of 0.28); the promenade rule reads a path's kind as well as its name; the
  NGV's figure is a lockdown year's and the Opera House's is ticket holders where Wikidata has visitors to
  the site; three mutations pass every test. The reviewer also found that the counts cannot tell this
  construction from more walking near shops, which the hand-over is to say. And the page did not yet read a
  source's `fit` or show `how` on the plan branch: R has the first built on its branch and is asked for the
  second; no written city is deployed before both are in.
- **Round seven, reviewed** (about 6 pm; scripts in `review-q4/r8/`). Each of the five does what it says;
  safe for the live site once the log is whole and the round's reader, `r8/log-against.mts`, prints nothing
  against it. To Q as a short round eight: a cut that begins in the ten minutes before the hour turns is not
  held (95 to 100 minutes of wrong counts; ten minutes of every sixty open, in round six too; a look again
  that holds fewer should mark its hour fallen whatever the run's age); the two hours are armed by any fall
  taken, also one the hour passed, so a real failure after a revision by one person is called two hours late
  (hold only while the fallen hour was itself held back); a fall called at the hold's end is dated from that
  hour and not the first held hour that failed; four things no test holds; the held hours' words. Q's bound
  of two hours stands, and nine tenths for the pedestrian counters only. **Not taken up:** the rule comparing
  an hour's share of its usual with the fallen hour's, which on a year of the archive would hide true counts
  on 91 days after a fall; no taken fall has yet been seen, and it waits for the log.
- **Q's round seven (95e3af1), about 5:25 pm; with the reviewer.** The marks kept in the store (a restart
  inside the ten minutes costs 11 or 13 stale minutes where 27); the fallen hour's whole look tested; a
  counter standing as missing keeps its standing when re-dated; the hours after a fallen hour held to its
  test for at most two hours (Q's bound); a look taken after ten minutes shown as counts only if it holds
  nine tenths of what the hour last held, for the pedestrian counters; a fallen hour says "The counts for
  this hour fell after they were first shown." Its costs by Q's account: a doubled answer later corrected
  puts every counter on its usual for 25 to 40 minutes; a cut at 42% past the turn of the hour still shows 65
  minutes of wrong counts, which the reviewer is asked to weigh a rule for (an hour within the two hours
  shown as counts only if its share of its usual is two thirds of the share the fallen hour held before it
  fell). Not for the live site before the log is whole.
- **Round six, reviewed** (about 3:15 pm; the eighth review's second report, scripts in `review-q4/r7/`).
  Each commit does what it says; safe for the live site once the log is whole and shows nothing against it
  (the reviewer left a reader, `log-against.mts`, that lists what would be: a look holding fewer than an
  earlier look at the same hour, the table back beginning after the last minute seen before it emptied, a row
  with no oldest minute). Four things back to Q as a short round seven: B's and C's ten-minute marks are in
  memory only, so each restart costs 14 minutes of failed count-line polls while a retired line's row is
  within the eight days, and a start with no store shows no count lines for 14 minutes; the guard on the whole
  look of a fallen hour has no test; re-dating un-calls a long-missing counter for hours ("No count for this
  hour." from 3:10 to 7:39 am) where it should change its words alone; and "The counts for this hour so far
  are too few to show." is said of an hour that fell. **Decided:** the marks go into the store; a counter
  standing as missing keeps its standing when its since is dated again; an hour first read at 12.5% to 40% of
  the usual stays shown as counts (on the archives 65 pedestrian and 96 count-line hours a year are in that
  band with the feed sound, nearly all true quiet hours), but the hour after a fallen hour is held to the
  fallen hour's test, and a look taken after ten minutes is shown as counts only if it also holds nine tenths
  of what the hour last held.

**Evening** (8 December 2026, 7:30 to 7:45 pm).

- **Deployed** (7:32 pm): the night mend and the quiet counters. Viveka was told at 12:45 and 2:35 pm that both
  would go at 7:30 pm unless she said hold; she said nothing. `sydney` stood at a72977d, unmoved since the
  morning; the plan branch at 2a52c96 (code as at 132386f) was run once more here (typecheck clean, Sydney 420
  and Melbourne 592 tests) and merged into `sydney` in the main checkout as d405cc4, a tree the same as the
  tested one; `deploy/push.sh living-sydney caddy` sent it. No city was sent. Not pushed to GitHub, which stays
  at a72977d. Before and after, live Melbourne: 97 pedestrian counters counted and 3 on their usual, the 200
  count lines each on its usual and the feed impaired since 2 pm on 18 November, Casey's 2 counted and 5 on
  their usual. Both services healthy; in each city every adapter ok but the twelve with no key and the Argo
  floats, whose server answers 404 in both; every Transport for NSW feed ok at the restart this time. Both
  pages load with nothing in the console. What a visitor would notice of it comes in the small hours: when the
  City's table empties (about 2 am) each counter shows its usual, and a counter the table has dropped shows
  its usual with "No count for this hour." in place of leaving the map. A recorder
  (`scratchpad/checks/nightwatch.py`) looks at live Melbourne every three minutes from 1:45 to 4:10 am and
  lists each change in the pedestrian feed's standing.
- **Merged into the plan branch after the deploy**, none of it deployed: N's motorway rule and fixed order
  (e0763d0, as e310d75), R to d01194a (add7f58: the recompute spread over frames, room on the ways out, a
  ground's crowd, a stop's one lane, the paths walked for their own sake, the how unfolded and a source's
  record read as M writes it) and L to ae3400b (68137ce). No conflict; the typecheck is clean, Sydney's 605
  and Melbourne's 763 tests and the bake's 195 pass, and both cities build. The next deploy from this branch
  carries L in company for the first time: each city is started as deployed and its answers compared with the
  live site's before it goes.
- **M's walking with decision 10 (e749ea1), handed over about 7:25 pm; with the reviewer.** The knots, read
  from the fit's sites alone (people present within 800 m): Melbourne 14,069 and 105,247 over 123 sites, Sydney
  17,084 and 54,490 over 111. Melbourne lays 21% of the centre's walks at the fitted scale (2.61) and 79% at
  one; Sydney 40% and 60% (1.05). By M's report Melbourne's walking falls from 2.78 times the survey's
  kilometres to 2.03, its councils within 20% rise from 1 of 31 to 4, and its estimated busy links outside the
  City of Melbourne fall from 2,061 to 784 (367 at a scale of one); Sydney moves little (1.60 times; 14 of 33;
  2,210). Left out with their neighbours, 82 of 123 Melbourne streets and 78 of 111 Sydney streets come within
  a factor of two, past the flat guess (53, 44), the line on distance (70, 55) and the whole model at one
  level (68, 73); in logs the line on distance still misses by less in both. Casey's five counts, never
  shown, go from a median of 1.56 times the count to 0.69. The six mends are built: shops under one roof are
  one place (walks between them made indoors and taken off the network), the paths' record by the link, a
  promenade by its kind as well as its name, the National Gallery of Victoria at its 2019 figure and the Opera
  House at 10.9 million visitors to the site, a record for Wikidata's figure in both registries and
  `DATA_LICENSES.md`, three tests for the three mutations. The weeks are `bake10-city` (Melbourne v d8f780057f,
  Sydney v 42d13f4007). Its tests pass here (109 python; typecheck clean; Sydney 420 and Melbourne 590). The
  reviewer is asked for this round's changes only, and for two verdicts: may walking-only sheets from these
  weeks go to Viveka, and may the branch be merged. Asked in particular: the Opera House's forecourt, now
  Sydney's busiest walking link at 88,204 a weekday, beside the 36,212 counted on Circular Quay East.
- **The words a visitor reads, decided.** `fit.walk.how` held the visitor's sentence and then a glossary of the
  record's terms ("Rank: Spearman's, of the model against the counts."), and R now shows `how` whole. The
  contract is amended (under `movement.json`): `how` is the visitor's sentence and nothing else, the terms
  move to `fit.<mode>.terms`, and a source may carry a `fit` of its own. To M as a small round, with her
  rules: numbers under ten in words ("two other councils", "twice the kilometres"), and the paths' sentence
  cut back to what the page does not already say from the numbers. R is to make a path's whole panel say each
  thing once, and to hold "The model draws too few" to a record whose median is under nine tenths.
- **M's decision 11, to N.** The network lets a walker onto any service road with no sidewalk or foot tag, so
  the model lays 7,795 people a weekday on the car-park ramp in a tunnel under Eastland (14,838 before the
  shops under one roof) and 2,895 on Westfield Doncaster's. N is asked for the narrowest rule that closes
  service roads in tunnels and covered car parks to walkers and keeps laneways through buildings and every
  tagged footway, with the links and kilometres it closes and a check that nothing is stranded. No bake until
  the model's walking has passed: the next bake of both cities carries the motorway rule, the fixed order and
  this, and the model runs again on it before any `p` tile is deployed.
- **R is drawing the walking-only sheets** from `bake10-city` while the review runs, to be rendered again when
  M's sentences are rewritten and if the review moves the week: each city's centre, a street estimated beside
  one counted, a path walked for its own sake, a suburban centre where the scale tapers, and the Opera House's
  forecourt marked as waiting on its figure. I look at each in a browser before any goes to Viveka.
- **Q's round eight (c860d46), handed over about 7:25 pm; with the reviewer.** The five things of round
  seven's review, each tested red first: a look again holding fewer is taken at once at the turn (a cut
  beginning in the ten minutes before it was never held: 95 to 100 minutes of wrong counts, now none); the
  hours after are held only while the fallen hour's last look failed its test, so a revision by one person no
  longer delays a real failure by two hours; a failure at the hold's end is dated from the first held hour
  that failed; three tests for what none held; and the words of an hour held after a fallen hour ("The counts
  for this hour are too few to show, after an hour whose counts fell."). Q also took out the rule that ended
  the hold when the server had been away (9e76986, in a commit of its own): with it a cut across a restart
  showed 80 minutes of wrong counts, without it 20, and a real failure across a gap is called an hour later
  with each counter on its usual meanwhile. **Intended: keep it out**; the reviewer is asked for the case
  where that does harm. 30 of 31 mutants caught (the survivor changes only how often the store is written).
  Its tests pass here (typecheck clean; Sydney 412 and Melbourne 628). Also asked: that c860d46 starts cleanly
  on a store written by tonight's live code, and an early run of `r8/log-against.mts` on the log so far.
  Nothing of rounds six to eight goes live before the log is whole at 9:15 am on 9 December.
- **Walking, reviewed a fourth time** (8:05 pm; the same reviewer, on e749ea1; scripts in `review-m3/r4/`).
  Decision 10 is built as decided: the knots come from the fit's sites alone, no count's value enters them,
  and reading them again without each left-out site and its neighbours moves no site's score; with both parts
  at one fitted scale the record is 81 where the split gives 82, so the split does not buy it. Every headline
  reproduces by the reviewer's fit and from the tiles, and a rerun on fresh clones differs in no file. Casey's
  four counts the model reaches stand at 0.63 to 1.33 times the count (1.56 to 3.25 the round before).
  **Verdicts:** merge, as code run by hand; **the sheets not yet**, for one mend. Rerun here: the first three
  findings print the reviewer's figures.
  - *A counted place's visitors are laid twice*, as the visitors' walks in and out and again in the centre's
    draw. The Opera House's forecourt is written at 88,204 a weekday (58,228 visitors' walks and 30,945 walks
    about a centre), with more on Macquarie Street's footpath behind the buildings than on the counted
    promenade; the National Gallery of Victoria's footpath takes 4.9 centre walks a visit. **Decided:** what
    `walk.visitors` lays as a visit to a place is not also in the centre's draw there; fit again.
  - *The forecourt is `tied`* on a counts' share of a tenth from a count 650 m away, and the page gives it
    hourly numbers "corrected to counts nearby". **Decided:** `tiedAt` is a half. A number is shown only where
    the counts carry at least half of a link's correction; under that the link is `estimated` and gets words.
  - *The paths after the promenade and park rules.* Out: 16.4 km of the Bay Trail beside Beach Road, now a
    median 44 people a weekday and "quiet". In: 489 km of street footpaths in Melbourne and 177 km in Sydney
    made a park's, 98 km of them in parks under a hectare, so that Smith Street at a pocket park and Lincoln
    Lane at Milsons Point station say "People come here to walk. The model draws too few." To M: the shore
    rule widened for paths by kind, and the park rule held to a street whose carriageway lies in the park.
  - *Three claims in the sentences are untrue of their bakes*: "2.6 walks a day for each person present" is
    the scale on what the balance sends (about 1.7 are laid at the full scale), Sydney's "one walk" is 0.78,
    and "fewer than on any counted street" forgets Casey's. To M: every figure in a sentence is one a script
    reads back from the bake as the thing the words name, with a test.
  - *Four of the round's pieces have no test* (27 of 31 mutations caught); the shops-under-one-roof rule takes
    walks made outdoors off an open-air centre (Rouse Hill's Main Street 3,727 to 1,920).
  - *For Viveka with the sheets, not held for:* parks and foreshores are drawn thin and say so; the outer
    stations' streets (Hornsby, Campbelltown, Rouse Hill) are likely high and no count stands there.
  - One plan-branch test, `tests/bake-python.test.ts`, timed out in the reviewer's full runs while the
    machine's load was 26 to 74; alone it passes in 5 to 12 seconds against a limit of 15. Not M's.
  All of it is back with M as one round, then both cities again (`bake12`) and the reviewer on that round's
  changes only. M's words round came in meanwhile (793bf46, d584c3b; `bake11-city`, the tiles the same to the
  byte): `how` is the visitor's sentence, `terms` apart, riding's `how` absent. N has built its rule for
  service ways in a tunnel or under cover (f82ac34) and is given the reviewer's list of tunnels to check it
  against. R holds the final render for `bake12` and adds a street tied to a count beside the estimated and
  the counted.
- **Round eight, reviewed** (8:20 pm; the same reviewer, on c860d46; scripts in `review-q4/r9/`). The five
  items do what the hand-over says and every figure in its table is the one the reviewer's scripts print;
  the whole suite of the earlier rounds is as it was. **Safe for the live site once the log is whole and the
  reader prints nothing against it.** **Decided: the gap rule stays out** (9e76986 kept): out, a cut across a
  restart shows 20 minutes of wrong counts where 80, at the cost of at most one hour of true counts on the
  usual or a real failure called an hour late; no hold fails to end. Round eight starts cleanly on a store
  written by the code live since 7:32 pm, mid-fall and at night (thirteen hand-overs; the ten minutes begin at
  the take-over), and on round seven's. The words are true at every minute of 27 cases as of the poll that
  wrote them. The reader on the log to 7:44 pm: 213 records, no failed request, no look holding fewer, nothing
  against. To Q as a short round nine: a fall is dated from before a long stop of the server (after a cut the
  afternoon before and a night away, a real failure at 7 am reads "Impaired since 3 pm on 16 November"; rerun
  here; one line mends it), and four mutants of the new code that no test catches, three of them on the count
  lines' side. **When the log is whole:** `r9/log-against.mts` on all of it, and the log replayed through the
  round (`r6/log-replay.mts`), read from 1 am to 4 am, since the night's emptying is not yet in it. **Before
  the deploy Viveka is told** the two sentences a counter can newly show: "The counts for this hour fell
  after they were first shown." and "The counts for this hour are too few to show, after an hour whose counts
  fell."

**Late evening** (8 December 2026, about 9:15 pm). M, N and R handed over; Q's round nine is running its mutants.

- **M's mends of the fourth review (aee8348; `bake12-city`, Melbourne v de30beae94, Sydney v f582217eff); with
  the reviewer.** A visit is laid once: the centre's draw is the visits of shops and places to eat and nothing
  else. By M's report the Opera House's forecourt falls from 88,204 a weekday to 56,489 and is `estimated`; the
  line across Bennelong Point at the count's northing from 62,324 to 40,513, against 36,212 counted on the
  promenade; the National Gallery of Victoria's footpath from 32,767 to 6,719. Tied at a half: tied walking
  links fall from 70,968 to 38,009 in Melbourne and from 78,766 to 48,608 in Sydney, and nothing a link
  carries changes with the label. The shore reaches 100 m for ways of their own (the Bay Trail at Brighton
  from 0.89 km on the paths to 2.03), a street's footpath is a park's only on a drive through a parkland of
  ten hectares or more (Melbourne 500 km to 193, Sydney 184 to 111; Smith Street, Lincoln Lane and Victoria
  Avenue off), and sand in or touching a golf course is no beach (most of both cities' mapped sand was
  bunkers). The sentence gives the walks laid a person where the counts are (Melbourne 1.6; Sydney seven for
  every ten), and a check reads every figure in a sentence back from the report and stops the bake on a
  fault; the first `bake12` had written walking with no sentence, was caught in the log, and is replaced.
  Fourteen mutations each fail a test. Refitted: Melbourne the centre alone at 2.76, 77 of 119 left-out
  streets within a factor of two (flat guess 51, the line on distance 70); Sydney 77 of 108 (44, 53).
  Walking's kilometres stand at 2.05 and 1.59 times the surveys'.
- **M's five questions, decided.** (1) `tiedAt`'s standing stays `assumed`, the decision named beside it.
  (2) The wider shore took three of Sydney's street counts at Circular Quay out of the fit, by forecourt
  footways 50 to 71 m from Sydney Cove: **a trail is on the foreshore only where nothing built lies between
  it and the water** (the line from the link's middle to the nearest shore crosses no building, carriageway
  or railway), and a crossing is never a trail. A rule about the shore, set by what a foreshore is; the
  counts return to the fit by it. (3) **A count is apart only where more than half of its links are paths**;
  half is a tie, and a count named for a street is a street's. (4) **A form any of whose scales stands at its
  bound is not written**: Sydney's "beside" form won by two sites with its walks between shops at the limit of
  four, which says the counts did not find that component. (5) **A roof is a building**: within a shopping
  centre's outline each building is a roof, so Highpoint stays indoors and QV's laneways and Rouse Hill's
  Main Street are walked outdoors. To M as one small round and `bake13`; the reviewer is told the five and
  asked to say first if any is wrong.
- **N's car park rule (f82ac34, hand-over c224931), checked and merged (a2dc55a).** A carriageway tagged
  `tunnel=yes` or `covered` is not walked on its edge unless a `foot` or `sidewalk` tag says people walk
  there; a laneway through a building stays walked. It closes 63 ways in Sydney and 170 in Melbourne (4.3 and
  12.1 km of walking), among them Eastland's ramp, Watergardens and Westfield Doncaster's; of the reviewer's
  places it closes 16 of Melbourne's 20 and 6 of Sydney's 12, and the ten it leaves are building passages
  with a footway beside them or tagged for walkers. No stop, station or counted site leaves the main walking
  network; the largest pieces cut off are a prison's grounds, the banknote printer's site and the footpaths
  beside Melbourne Airport's terminal roads. Riders keep the same ways. 200 bake tests pass. Nothing baked.
- **Aird Street at Parramatta** carries 36,178 a weekday on a 42 m lane ending at Westfield's wall. N's
  finding: the model joins a cell's trip ends at the six walking nodes nearest its middle, and three of that
  cell's are on the lane. **Later work, the model's:** join a cell's ends at the doors mapped on its
  buildings where it has them, and at footpaths and paths before a lane's edge where it has none, tested on
  the left-out record. Told to Viveka with the sheets.
- **R's draft sheets (bake11), seen here.** The scenes are right and the people read well from 220 to 280 m.
  The panels say each thing once since e298bf1 and e4354a7. To R: the panel follows the layers (a mode whose
  layer is off is not described); a counted link's sentence, then its source as a citation with the month in
  words; the sheets' page written to Viveka; and the final render from `bake13`, with a street tied to a
  count as a third panel and the Bay Trail at Brighton. **Found on the sheets:** on the Opera House forecourt
  the walkers file in a column along a 1.8 m path's line across an open plaza. N is asked for a width rule
  for a path in a plaza before the fourth bake.
- **The fourth bake** of both cities (the motorway rule, the fixed order, the car park rule, and the plaza
  widths when built) waits for my word, once the model's bakes and the reviewer's reruns are off the machine.
  The model then runs again on it, and is reviewed, before any `p` tile is deployed.
- **The mends, reviewed** (9:35 pm; the same reviewer, on aee8348 and `bake12`; scripts in `review-m3/r5/`).
  A visit is laid once in every cell and nothing is dropped from the visitors' walks; every headline
  reproduces by the reviewer's own fit and from the tiles; a rerun is `bake12` byte for byte; walking's
  sentences are true of their bakes. The busy estimated links inside the central councils (82 and 67, from 14
  and 0) are the relabelling. **Verdicts: merge, yes** (merged here as 6d6267f: the typecheck clean, Sydney's
  605 and the model's 123 python tests pass); **sheets from the next bake, yes**, with the scenes' faults told
  to her. None of the five decisions is wrong. Rerun here: the sand and the paths' sentence print the
  reviewer's figures. What it adds, all to M for the same bake:
  - *Sand is shore only where it touches water.* Sandpits far from water made 20 km of Melbourne's paths and
    40 km of Sydney's "foreshore"; Young Street's count was apart by a patch of sand 262 m from water.
  - *The clear line cuts pieces out of real promenades* (212 of 490 m at St Kilda's Sea Baths). **Decided:**
    the shore rule decides by the way: on the foreshore where at least half its length passes, and then whole.
  - *The paths' sentence is untrue*: recreation lays a third of the walking on the links that name the paths'
    source, and under half on nearly every busy one; the page says "People come here to walk. The model draws
    too few." on the Opera House forecourt, Manly wharf's forecourt and a station's ramp. **Decided:** a path
    by the rules is walked for its own sake unless half or more of the walking laid on it is on its way to or
    from a stop or a place visitors go; such a link names the model as a street does, and the same set decides
    which counts are apart. The sentence says only that the counts on such paths are kept apart as a test.
  - *"For each person" counts a commuter three times*; the rate is over jobs, visits and arrivals, and the
    sentence is to say so.
  - *The line across Bennelong Point carries 55,348*, 1.53 times the count, not 40,513: the reviewer's own
    slip, which took links by their middles (78,380 the round before). The forecourt's 56,489 is credible
    within a factor of two: the House's visitors in and out through the one link nearest its point.
  - Five pieces with no test (32 of 37 mutations caught). And, left as it is: tied at a half leaves 5,478
    links in Melbourne and 1,729 in Sydney called estimated whose figure the counts move by more than a
    quarter, which under-claims.
  - *For Viveka with the sheets:* St Kilda's foreshore and the Bay Trail are drawn nearly empty and say the
    model draws too few; Manly's Corso is low; Eastland's ramp stands until the fourth bake.

**Night** (8 December 2026, about 10:50 pm). M, N, Q and R handed over again.

- **`bake13` is the sheets' bake** (M at 5bce7be; Melbourne v 841dd670d5, Sydney v 045d297668; the first
  writing with the five decisions alone kept as `bake13a-city`). Both rounds are in. Sand is the shore within
  a metre of water of a hectare or more, or of the coastline (94 of Melbourne's 232 sand areas, 363 of
  Sydney's 706). The clear line, and the shore decided by the OpenStreetMap way. A path by the rules is
  walked for its own sake unless half or more of the walking laid on it at scale one is to or from a stop or
  a place visitors go: 407 km leave in Melbourne and 424 km in Sydney, the Opera House's concourse, Manly
  wharf's forecourt and Bradfield Park's ramp among them, and nine counts on such ways return to the fit
  (Circular Quay East's 36,212, Princes Bridge's 23,825). M kept the walks for recreation laid on all the
  rules' paths and reads the knots twice; both stand. By M's report Melbourne's fit holds 82 of 128 left-out
  sites within a factor of two, the centre at 2.82; Sydney's 80 of 114, the centre alone at 1.03, its
  "beside" form unwritten since a scale stood at its bound; riding is written as laid in both cities for the
  same reason; walking's kilometres 2.05 and 1.59 times the surveys'. The paths' test is thin: 6 of 22 in
  Melbourne and none of 4 in Sydney, and the page says so on such a path. The sentences: the paths' is "The
  counts on paths through parks and along the shore are kept apart from the model's fit, as a test."; the
  rate is said of jobs, visits and arrivals. The line across Bennelong Point is 56,227 by the links' ends,
  1.55 times the count. 56 mutations each fail a test; 138 python tests pass here. With the reviewer, for the
  delta and the scenes; R renders the sheets from it meanwhile.
- **N's plaza rule (1de83a8), checked and merged (a800476).** A footway or path across a plaza takes the
  plaza's clear width across it, less the buildings standing in it, shared with the lines beside it, at most
  20 m and never less than its own. 2,963 links in Sydney and 2,286 in Melbourne are wider (median 5.8 m);
  only widths change. The Opera House forecourt's links go from 1.75 m to a mean of 13 m; the Lower Concourse
  gains nothing, being mapped through a retail strip and in no plaza. The model reads no width. 209 bake
  tests pass. **N has the word to bake both cities** (the fourth bakes: the motorway rule, the fixed order,
  the car park rule, the plaza's room), Melbourne first, under `nice`, each checked against the pinned city
  and the third bake. Nothing packed, pinned or deployed.
- **Q's round nine (c5f469f); with the reviewer.** The fall dated from before a long stop is mended by Q's own
  rule and not the reviewer's sketch (dated from the first held hour that failed only where the failing hour
  is the next after the last held, so an hour never read breaks the run); a test for each of the four
  mutants; and, found while answering a question, an hour first read on the usual and then fallen said its
  counts "fell after they were first shown" of counts never shown: a mark of the newest hour shown as counts
  is kept, and such an hour says "…so far are too few to show." 48 of 55 mutants caught. Its tests are
  running here.
- **R (dd07c90)** has brought its branch up to the plan branch, reads a source's record by the contract's
  type, and has the panel follow the layers and the counted link's source as a citation; to be checked with
  the sheets.
- **The sheets from `bake13`, seen in a browser** (11:10 pm; R at 04f3166, the page's code at cfdce11; 56
  pictures). The page is written to Viveka: what she is asked to judge, what is known to be wrong and being
  mended, each city's scenes at 12:30 pm and 9 pm, each open panel's words under its pictures. The counted and
  tied panels read well. **Two of the page's own lines were not true of what the model lays** and go back to
  R before she is asked to judge the words: on a path walked for its own sake, "It rests on the travel
  survey's walks for recreation…" where recreation lays about a third of the walking there (to say the
  street's line with the strolls added); and "the homes, jobs, shops and stations within reach" on the Opera
  House forecourt, where 98% of the walking is the House's visitors (the places people visit added, and the
  scene's words to say so). R found Parramatta's scene is a path across Parramatta Square, which has the
  forecourt's column: its way is mapped 5 m wide in a square 58 m across.
- **Round nine, reviewed** (11:10 pm; the same reviewer, on c5f469f; scripts in `review-q4/r10/`). The three
  items do what the hand-over says. Q's rule for the date is right and the reviewer's sketch was wrong in Q's
  case (b). The new mark is set and cleared rightly: the three sentences are true at every minute of 35
  cases, also across restarts; the round starts cleanly on the store of the code live since 7:32 pm and on
  round eight's. **Safe for the live site once the log is whole and the reader and the replay show nothing
  against it.** One line back to Q tonight: a second take of the fallen hour during the hold clears the marks
  the date rests on, so a failure is dated one or two hours late while the table still drains (rerun here:
  "since 4 pm" and no since, where "since 3 pm"). For the deploy: taken over from the live store while a fall
  is under way, an hour says "…so far are too few to show." for 5 to 20 minutes where it had been shown as
  counts, so the deploy goes at a time with no failed poll in the Sources panel. The log to 10:49 pm: 274
  records, nothing against rounds six to nine, and the same at every minute through the round and through
  the live code. **The morning's order** is the reviewer's, in its report: the log whole (no `quality_log.ts`
  process after 9:16 am), copied to `review-q4/r6/log-whole.jsonl`; `r10/log-against.mts`; the replay
  `r10/log-timeline.mts` on the merged tree and on the live code (`r7/src40`), and their difference; both
  suites on the merged tree; then E, each city started as deployed and compared with the live site, Viveka
  told the new sentences, and the deploy.
- **`bake13`, reviewed** (11:15 pm; the same reviewer, on 5bce7be; scripts in `review-m3/r6/`). **The sheets
  drawn from it may go to Viveka; merge, yes** (merged here as 7cfbcbd: the typecheck clean, Sydney's 605 and
  the model's 138 python tests pass). A rerun on fresh clones is `bake13` to the byte in both cities. The
  on-the-way set is M's to the link by the reviewer's own sums; no count enters it; the knots read twice
  neither leak nor loop; keeping the strolls on all the rules' paths is right (under 1% of strolling lies on
  the links on the way). Reproduced: Melbourne 82 of 128 left-out sites within a factor of two at a scale of
  2.82, Sydney 80 of 114 at 1.03; kilometres 2.045 and 1.594 times the surveys'; the sentences' figures (1.615
  written "1.6"; 0.702 written "seven for every ten"). Melbourne's lower knot sits in a gap of the sites and
  moved a long way, harmlessly: the centre's walks fall 5 to 6% in Yarra, Stonnington and Port Phillip, and
  Casey's counts stand as they were. What it found, none of it holding the sheets:
  - *The way rule brought Orrs Walk back* onto the paths at 12,790 a weekday, nearly all the walks about a
    centre, saying "People come here to walk. The model draws too few."; and busy pocket-park paths, Yarra
    Park's avenues and station-side park paths say it too (44 estimated links in Sydney and 25 in Melbourne at
    3,000 or more). **Put to Viveka on the sheet as a question of the page's words:** whether a path says so
    only where the model's own word would be Quiet or Steady.
  - *Most of what leaves as "on the way" is quiet track* (243 and 235 km under ten people a weekday), there by
    a few visitors' walks. **Decided:** on the way needs at least 100 people a weekday on their way as well as
    half the walking.
  - *Deciding a way whole put out stretches that pass and dragged in stretches far from the water.*
    **Decided:** the way may bring in a link within 100 m of the shore that fails only the clear line; it puts
    nothing out, and reaches nothing beyond 100 m.
  - The paths' sentence is to say "The counts on these paths…", now that nine counts on park and shore paths
    are in the fit. The tests guard the pieces but not their use in the bake (28 of 44 mutations caught).
  - *For Viveka with the sheets:* Fitzroy, Box Hill, Parramatta and Manly are estimates no count has checked
    (all 128 of Melbourne's fit sites lie in the City of Melbourne, 109 of Sydney's 114 in the City of
    Sydney); the Corso is drawn at 3,359 against 18,088 at the wharf; St Kilda's and Brighton's foreshores at
    20 to 540 and 4 to 220 a weekday; one footpath can change its words from link to link where the walking
    to a station crosses a half.
  All of the follow-ups are with M as one round on the third bakes (`bake14`); the run after it is on N's
  fourth bakes.

**Midnight** (8 December 2026, 11:50 pm).

- **The walking sheets are with Viveka** (sent 11:52 pm as one page, the 56 pictures within it;
  `scratchpad/sheets-walking/walking-sheets.html`, built from R's `sheets-R/walking-bake13`). Drawn from
  `bake13` with the page at 5d8c5d3 (R's branch at 75fc2cf). Opened here in a browser first: all 56 pictures
  load, nothing in the console. R made the two lines true (an estimate "rests on the homes, jobs, shops,
  stations and places people visit within reach"; on a path walked for its own sake the same with the
  survey's walks for recreation added), drew the panel shots again, and the page's list now carries the
  reviewer's points. She is asked: how the people look at each distance by day and at 9 pm; whether the three
  kinds of panel make plain what was counted, corrected and estimated; the sentences under "How this is
  known", and whether the estimated street's second and third say the same thing; whether "People come here
  to walk. The model draws too few." is right on such a path, and whether a path should say it only where the
  model's word would be Quiet or Steady. Parramatta's near view is explained on the page: each mark is one
  person, and the 27 m of path the panel describes holds 10 to 20 at a time.
- **Q's round ten (6392487), checked and merged (9e8ec8e).** The line is the reviewer's sketch to the
  character, which printed "since 3 pm" in all three cases here; its test was red first; the typecheck is
  clean and the 177 tests of the three quality files pass. The plan branch now holds rounds six to ten: both
  suites and both builds are running on it. Nothing of them is live before the morning's order is done.
- **M's follow-ups (16c2b8e; `bake14-city`, Melbourne v 6550772083, Sydney v a0877410ca), not yet reviewed.**
  With the floor, on the way somewhere falls from 407 km to 47.7 in Melbourne and from 424 km to 78.2 in
  Sydney, the forecourts and the ways to stations still on it; about 250 km in each city of quiet links that
  said "Quiet on foot" name the paths' source again. The way brings in 11.9 km and 8.7 km within 100 m and puts
  nothing out; Hobsons Bay's trail has its 981 m back. The fit and the counts apart are as in `bake13`. M's
  two points stand as built: a mall is not brought in by its way, and the Bay Trail at Sandringham loses 264 m
  that lie beyond 100 m of the shore. The reviewer sees this delta with the run on the fourth bakes.
- **N's fourth bake of Melbourne is done and checks clean**: against the pinned city every tile but `p` is the
  same byte for byte (the `l` tiles and `shapes.json` the same content in the fixed order); against the third
  bake exactly the 229 `p` tiles the rules' runs foretold. Sydney's is running.
- **The plan branch with the fallback merged** passed whole just after midnight: the typecheck clean, Sydney's
  606 and Melbourne's 812 tests, both cities built. **R to 75fc2cf is merged on top (a41416a)**: the typecheck
  clean and Sydney's 620 tests pass; Melbourne's suite and the builds are running. This is the tree the
  morning's order runs on.
- **N's fourth bakes are done** (042960e, merged): Melbourne v 49911fc6f6 in 44 minutes, Sydney v 234698183a in
  26, in `web/public/<city>/city4` of N's worktree, the third bakes kept in `city/`. Against the pinned cities
  every g, f, b, m and t tile and the height, shore, places and trees are the same bytes; the l tiles and
  `shapes.json` hold the same content in the fixed order; `p`, `stations.json` and `meta.json`'s entries for
  them are new. Against the third bakes the `p` tiles are exactly the rules' runs. Sydney's fourth holds the
  measured junction at Springwood, which its third was baked before. Nothing packed, pinned or deployed.
  **M has the word to run `bake14`'s code on them**, with the counters matched again and what moved set beside
  `bake14`; the reviewer then takes `bake14`'s delta and that run together.

**Small hours** (9 December 2026, 1:25 am).

- **The plan branch whole** (a41416a with the records after it): Melbourne's 826 tests pass and both cities
  build, with Sydney's 620 and the typecheck clean before midnight. This is the tree the morning's order runs on.
- **M's run on the fourth bakes (b24c1c4; `bake15-city4`, Melbourne v 33ee9e34fb, Sydney v a4f237c8c3), checked
  here and with the reviewer.** No code changed from a797fd7. Run here: the reviewer's `check_write.py` on both
  against N's own `city4`, not M's clone, with M's reports ("ALL CHECKS PASS" twice;
  `scratchpad/checks/m5-check_write-<city>.out`), and the 148 tests. What M reports: every count on the links
  it had in `bake14` but Sydney's riding count at Macquarie and Bent Streets, which loses the Cahill's on-ramp
  to the motorway rule; left out with their neighbours, 80 of 128 walking sites within ×2 in Melbourne (82) and
  77 of 114 in Sydney (80); the estimated carriageways in tunnels walked by 300 or more a weekday down from 52
  to six in Melbourne and from 35 to 20 in Sydney; Aird Street, the forecourt and the Harbour Bridge's cycleway
  as they were.
- **Most of what moved link by link is the draw.** `assign._block` draws a block's route noise in one stream,
  so a change anywhere in a block's box draws its routes afresh: two in three walking links within 1 km of a
  change move by more than 10%, and M's three layings of Sydney's errands show a second seed alone moving as
  many. The fitted scale moved with it (Melbourne 2.826 to 2.944, Sydney 1.039 to 1.059), and with the scale
  **two of the sentences a visitor reads, which differ now from the sheets'**: Melbourne's "1.6 short walks a
  day" is "1.7" and "twice the kilometres" is "2.1 times"; Sydney's gains "it lays fewer where fewer are
  about, and", which `centre_words` says where the scale is more than 0.05 from one. To tell Viveka with her
  verdict. M proposes drawing each edge's noise from the edge's identity, not built; the reviewer is asked
  whether that is sound and how much of an estimated link's figure is the draw, by volume.
- **The reviewer has `bake14`'s delta and this run together** (round seven, `review-m3/r7`): a797fd7 against
  the four decisions it builds, the claim about the draw, the proposal, and whether anything should stop these
  weeks being the candidates to pin.
- **N has M's four items, to read and not to bake**: Melbourne Airport's terminal joined only to its
  forecourt since the car park rule closed the drop-off road in its tunnel; Note Printing, Ravenhall and Rooty
  Hill's depot on cut-off pieces; the covered roads still walked by Strathfield station (6,086 a weekday) and
  at Seven Hills station (2,260). A fifth bake, if one is wanted, goes with the model's next round, since
  every network bake draws the routes about each change afresh.
- **N's reading of them (a11a7a7, merged 742b2ba; 1:45 am).** The car park rule cut fifteen pieces from the
  main one, 9.66 km in Melbourne and 1.20 km in Sydney, each of which hung on it by a single buried way
  (`cut/pieces.py` run again here: the same). Most are rightly cut: Ravenhall is a prison, Note Printing a
  secure works, and the rest car parks' decks whose ramps the rule was made to close. No length separates the
  pieces people walk out of from those they do not, so no rule keeps a piece joined by its length. Decided:
  those are left; the cells at the airport's terminal and Rooty Hill's depot go to M (a cell whose nearest
  nodes all lie off the main piece also takes the main piece's nearest within its reach); the inferred
  footpath along the airport's drop-off stays closed, the one footpath along a public street the rule took,
  and `paths.buried`'s docstring is to say so. The covered roads still walked are open by their tags: by
  Strathfield station a `building_passage` into Strathfield Plaza's car park, which the model's walkers cut
  through between two streets; at Seven Hills two of the Park&Ride's three lanes, tagged `building_passage`
  where the third is `tunnel=yes`, each with a mapped footway beside it.
- **N's next round, given at 1:45 am, to build and measure and not to bake**: no walking on a service way's
  edge where a mapped footway runs beside it (guarded: the edge stays where dropping it would cut a piece off
  or lengthen the walk past a bound), which mends Seven Hills and Harkeith Street; and a car park's drive, a
  service way that leads only into a multi-storey car park's levels, not walked whatever its tunnel tag, which
  mends Strathfield. Each with its reach in both cities, the pieces it cuts, the model's walkers on what it
  closes and ten closures at random to look at on the aerial tiles.

**The run on the fourth bakes, reviewed** (9 December 2026, 2:50 am; round seven, `review-m3/r7`; the top
findings run again here, and the two seeds' written weeks read with a reader of this session's own,
`scratchpad/checks/seedpair.py`, which gives the reviewer's shares).

- **a797fd7 is built as decided and is merged (7aaffb1), with `bake15-city4`'s record.** The floor under on
  the way, the way that brings in, the paths' sentence and the pieces' use each do what was decided, in
  `bake14` and `bake15-city4`. Small breaks, to M: a way of zero length brings a path in (0 is at least half
  of 0); the report's `pathsWalked.what` and a docstring state the rule without its hundred; five calls from
  `run` and `make_week` to the tested pieces that no test would miss if they went. Left as it is: in Sydney
  four street counts in the fit have a link on the paths walked for their own sake, by the more-than-half
  rule, and the paths' sentence stands. `bake15-city4` reproduces from nothing in Sydney (0 files differing).
- **A link's figure is one draw.** Two whole bakes of the same code on the fourth network that differ only
  in the seed of the route noise: of the estimated walking links with 1,000 or more a weekday, 49.9% in
  Sydney and 55.0% in Melbourne differ by more than 10%, 11.7% and 12.7% by ×1.5, about 6% by ×2, and nine in
  ten lie within ×1.64. It does not fall with volume below 10,000, and tied links are no steadier. The page's
  word at the peak differs on 23.7% and 28.1% of the estimated links steady or busy in either. The cause is
  mostly the walks to and from rail: a station is one origin, and all its walkers follow one draw.
  **Parliament station's steps at Lonsdale and Spring Streets read 10,492 on the sheets (`bake13`) and 0 in
  `bake15-city4`**; of five seeds on the fourth network one puts 15,603 there and four none.
- **The fitted scale, two sentences and the on-the-way set turn on the seed.** Over eight seeds Sydney's
  scale runs 1.037 to 1.086 and Melbourne's 2.688 to 3.037, so the network's moves were one standard deviation
  of the seed. Sydney's "it lays fewer where fewer are about, and" is there with seed 1 and gone with seed 2;
  Melbourne's "1.7" is "1.6" with seed 2. A quarter to a third of the links on the way somewhere are so in
  one seed only.
- **Decided: the figure is the mean over keyed draws** (the contract's test for M, amended). M's proposal, the
  draw keyed to the edge, is sound by the reviewer's prototype: from the third network to the fourth it moves
  6.4% of errands' links within 200 m of a change and none beyond 1 km, with the same trips, lengths and
  people-km; it holds the noise still and does not shrink it. Means shrink it: rail laid as the mean of 32
  draws, tram 16, bus 8, the visitors 16 and the centre 4 brings nine in ten within ×1.18 for 320 seconds
  more in Sydney, and one origin a draw halves the noise of what is laid from homes for a tenth more time.
  **M has the round** (given 2:55 am): the key, the means, the caches' keys, riding measured, the small mends,
  and `bake16-city4` with a second seed's bake in each city to show the target met. The joins (Aird Street,
  the cells off the main piece) are its round after.
- **`bake15-city4` is not a candidate to pin**, and the sheets' figures at single links are one draw, the
  look and the words apart. Told to Viveka. The scenes are to be drawn again from the weeks that meet the
  target.

**The night the table emptied, watched** (9 December 2026, 4:15 am). The recorder looked at live Melbourne 49
times from 1:45 to 4:10 am and every look was answered (`scratchpad/checks/nightwatch-1209.jsonl`). By Q's day
log the City's table answered 404 at 2:05 am, came back empty from 2:10 to 2:30 and held 81 counters again at
2:35. On the live site all 100 pedestrian counters stayed on the map throughout. Until 2:03 am 91 were counted
and 9 on their usual; from 2:06 the feed stood stale with the last counts held, its failures rising to four
("the table answered empty again, 7 minutes after the first time"); from 2:30 to 2:48 every counter showed its
usual with "Missing since 1:25 am.", 1:25 being the newest minute the table held before it went; from 2:51, 81
counted and 19 on their usual, 17 of them with "No count for this hour."; from 3:36, 78 and 22 (20 of them).
The count lines and Casey's counters did not move. This is what Viveka was told the deploy would show. The
recorder kept no figures, so the counts shown in the first hour after the table came back, which rounds six to
nine are about and which are not deployed, are read from the day's log in the morning's order.

**The network's two service-way rules, checked** (9 December 2026, 5:20 am; N's 4a54ace, 2b41c4d and write-up
ed1a141, measured in scratch, nothing baked; my reader and drawings in `scratchpad/n6`). The bake's 221 tests pass.
My own reader of N's scratch outputs agrees with its counts: rule 1 (no walking on a service way's edge with a
mapped path beside it) closes 4,215 links and 91.5 km in Sydney and 8,838 and 169.9 km in Melbourne, cuts no piece
off and leaves no marked node without a walked link; rule 2 (a multi-storey car park's drives and covered levels)
cuts 4 pieces (0.24 km) and 5 (0.195 km) at the places N names. On the States' aerial imagery the busiest closures
of each rule in both cities, and eighteen of rule 1's and twelve of rule 2's besides, are what the rules mean to
close.

- **Rule 2 is accepted as built.** Haig Street's footpaths in Southbank, which it cuts off 11 m short of Clarendon
  Street's, are to be joined by rule: a cut piece that is no car park's own way has its loose ends joined to the
  main piece within the reach the bake's loose joins use.
- **Rule 1 goes back for one round.** Its bound of 30 m holds between the places it tests and not end to end.
  Where a dropped side's end meets only the next drive's edge the rule tests from that drive's far end, so the
  piece between stays walked and leads nowhere: 962 new dead ends in Sydney and 1,685 in Melbourne, 16.7 and
  28.1 km of them, 30 and 39 over 100 m. From 3,000 places a closed link met the rest, some walk within 250 m
  is more than 30.5 m longer at 574 and 539, more than 100 m at 194 and 166, the most 315 and 351 m (a 28 m
  bridge piece closed in the middle of a drive at -33.82981, 151.02077; an access road's last 26 m to the Spit
  Bridge's footpath). Leaving the dead ends out, it is over 30.5 m at 11 of 2,098 places and 29 of 2,190, the
  most 57 m, from sides dropped one after another. Asked of N: no new dead end; end to end no walk more than
  60 m longer and more than 30.5 m from no more than one place in a hundred; Harkeith Street's passage still
  closed. The means are N's; a join from the dropped side's end to the path beside it is what I expect.
- **Also asked:** a path does not count as beside where a building stands between it and a way in the open air
  (a lane in Richmond closed for a path beyond a building), unless that loses Harkeith Street or Seven Hills; a
  path at another `level` or `layer` does not count where both carry one; cycleways the bake walks count; a bus
  way may lose the edge beside its platform.
- **N's correction** is taken: the fourth bake never closed the footpaths along the airport's drop-off
  (993205009), so the decision of 1:45 am on them had nothing to apply to. The forecourt's cell stays with M.
- Not merged: N's branch holds both rules and the plan branch takes them together when rule 1 is right. A fifth
  bake still waits, to go with M's mean of keyed draws.
- **N's outputs are the committed code's** (6:10 am): the network step run here from ed1a141 on the kept states,
  with the car parks' outlines read afresh, writes both cities with both rules byte for byte as N's scratch runs
  did (4,364 and 3,769 tiles, and `stations.json`). The pair with rule 1 alone was not run again: they import
  from N's worktree, which had moved on to the next round by the time they started, and rule 1 is being amended.
  A session's code is run from `git archive` of its commit from now on, not from its working tree.

**The mean of keyed draws, reviewed and merged** (9 December 2026, 9:00 am; M's 21d9ced and hand-over 7349ac8,
merged as 839a839; round eight, `review-m3/r8`; the top findings run again here, outputs in
`scratchpad/checks/r8-*.txt`). M built the draw as decided: each edge's factor keyed to the seed, the draw, a draw
group, the origin's place and the edge, one origin a draw, and a link's figure the mean of k draws (walks to trains
64, to trams 32, to buses 4, from visitors' places 16, about a centre 8, the rest and riding one). Checked here
before the review: the 164 model tests on a clean archive of the commit; the write check on all four bakes
(`bake16-city4` and `bake16-city4-seed2` in both cities) against N's own `city4`; and my reader of the two seeds,
which has nine in ten estimated walking links of 1,000 or more a weekday within ×1.10 of the other seed in both
cities and 0.6% and 0.5% beyond ×1.5, where one draw gave ×1.64 and 12%.

- **The review found no defect in the draw.** The key is the contract's in the code and on both cities; the target
  is met on every pair of seeds there is (Melbourne 28 of 28 over eight seeds, Sydney 10 of 10 over five), the
  pairs that had no part in choosing the k's among them; a real change (35 covered links taken out of Sydney in
  eight places) moves no walking link of 300 or more by 1% beyond 3 km; the mean keeps trips and people-km.
- **What still moved by seed, and the decisions.** Melbourne's scale (2.60 to 2.83 over eight seeds) moved mostly
  for one count where the model lays nothing, Boyd Park: such counts now take no part in the fit (the contract,
  amended), which leaves 2.60 to 2.70 and one sentence, 1.5 short walks, on all eight. Sydney's scale (1.030 to
  1.066) moved with the place of one count, Hyde Park's at Park and Elizabeth Streets, whose share on the way sits
  at the half: the share rule stays, the report lists counts within ten points of the half, and the visitors'
  walks keep 16 draws. Sydney's clause "it lays fewer where fewer are about" was written on two seeds of five:
  it is now written only where the scale is clear of one by a quarter, so never in Sydney, as on the sheets
  Viveka has, and always in Melbourne.
- **Sent back to M with those:** seven mutants the tests let pass (the seed's passage through `model.py`) and
  five calls tested by name and not by effect; ten of Melbourne's count links counted on one seed and tied on the
  other, which must not turn on the draw; ties at links of no length, broken by the node tree's order, which the
  next network renumbers; the hand-over's slips (seed 2's versions under the wrong cities; the cost, ×1.5 to ×1.7
  by the reviewer's layings and inside the bound of twice, to be timed on a whole bake alone).
- **Next:** M writes `bake17-city4` with the decisions in place; R draws the walking scenes again from it and the
  fresh sheets go to Viveka. The joins and the fifth network follow.

**The morning's order, run** (9 December 2026, 9:16 to 9:25 am). The day's log ended whole at 9:16 (483 records, 8
December 9:14 am to 9 December 9:14 am) and was copied to `review-q4/r6/log-whole.jsonl`.

- **The replay.** `r10/log-timeline.mts` on the merged tree (the plan branch at bdd8705) and on the live code
  (`r7/src40`) print the same but for the line naming the code: counts on the map for 1,406 minutes, every
  counter on its usual for 35 as the feed missing (2:18 to 2:53 am), none of the three new sentences at any
  minute, nothing off the map. The live site watched through the night did as the replay says.
- **The reader.** `r10/log-against.mts` listed thirteen things to weigh: twelve looks, after the table came back
  at 2:34 am beginning at 1:10, at the hour from midnight holding nothing where it had held 4,087, and one of the
  count lines. The Q reviewer weighed them (its round eleven, `review-q4/r11`): they are looks the log's tool
  made and the adapter never did, since a feed that goes missing keeps no look of the hour it judged last, a
  rule older than round six. Its reader brought up to the merged code ends "nothing in this log against rounds
  six to ten". On a like night where the table came back short, the merged code puts every counter on its usual
  with "The counts for this hour are too few to show, after an hour whose counts fell." where the live code
  would show 71 counts at 30% of the truth for ninety minutes. **Its verdict: nothing stands against deploying.**
- **Found in the log, not of these rounds, and live last night:** at 3:14 am the count lines' API named 21 July
  as its newest hour while the dataset was rebuilt, and for fifteen minutes the Sources panel and every count
  line read "impaired since 2 pm on 18 November, and silent since 6 pm on 21 July." To Q for a later round: a
  newest hour older than one already read is the API failing, a failed poll.
- **Both suites** pass on the merged tree (Sydney 620, Melbourne 826, the model's 164, typecheck clean).
- **Each city started as deployed** from the tree that would go out (`sydney` at d405cc4 with the plan branch
  merged is the plan branch's tree, file for file), built, cold, on spare ports. Melbourne against the live site:
  the same adapters; 98 pedestrian counters counted and 2 on their usual on both, 98 of the 100 the same in every
  field (the two that differ, and four of Casey's, say "No count for this hour." on a store with no history where
  the live one dates the silence); the 200 count lines the same; no `movement` reading, so L is dormant; a
  counter's panel reads the same on both pages; nothing in the console; 270 MB resident after half a minute under
  a 640 MB heap. Sydney: the same adapters and readings, nothing in the console, 292 MB after three minutes. The
  feeds that need a key were dormant here, as they must be.
- **What a visitor would notice of the deploy:** the three sentences a counter can show on a bad hour ("The
  counts for this hour so far are too few to show."; "The counts for this hour fell after they were first
  shown."; "The counts for this hour are too few to show, after an hour whose counts fell."), and one more row
  in the Sources list of each city, "Wikidata: visitors a year to the places visitors go". L's and R's later
  code goes with it and does nothing until a city has walking tiles. Told to Viveka at 9:30 am, to go at 11:00 am
  unless she says hold.

**Third deploy: the counters' rounds six to ten** (9 December 2026, 11:01 am). No word came from Viveka by
11:00, so it went as told. `sydney` in the main checkout was still at d405cc4 and clean; the plan branch at
f3644c0 was merged into it as 3f8803f, whose tree is the plan branch's, file for file; `sh deploy/push.sh
living-sydney caddy` ran from 11:00:59 to 11:02:07 with no city sent and both services recreated. Not pushed:
GitHub stays at a72977d.

- **Before**, at 11:00: the three counting feeds ok with no failed poll, 98 pedestrian counters counted and 2 on
  their usual, 200 count lines on their usual, Casey's 2 counted and 5 on their usual; Sydney 39 feeds ok of 52,
  Melbourne 44 of 57.
- **After**, from 22 seconds up: the same counters in the same standings; by 64 seconds Sydney 39 ok of 52 and
  Melbourne 44 of 57, the thirteen others in each waiting for a key as before, every Transport for NSW feed ok;
  no `movement` reading in either city's snapshot, so L is dormant; `wikidata-visitors-per-year` in both
  cities' sources. At 88 seconds Sydney held 255 MB and Melbourne 279 MB.
- **The pages**, opened in a browser: both load with nothing in the console; Melbourne's Sources panel reads
  "44 live (1 with data impaired or missing), 0 failing, 13 waiting for a key, 38 baked into the city", the
  count lines "impaired", and lists "Wikidata: visitors a year to the places visitors go" as baked; the City
  activity feed carries no sentence of L's.
- **To watch:** the first night under these rounds (about 2 am, when the City's table empties), and any hour a
  counter shows one of the three sentences; the false "silent since" line can still show until Q's mend is in.

**The network's rule 1 as amended, checked** (9 December 2026, 11:05 to 11:25 am). N handed over f1d66da (rule 1
judged on the network as built, a dead end joined to the path beside it, every walk bounded end to end), 835f015
(a turning circle drawn as one way is a link), b0939bf and f1e6573 (the join for a piece rule 2 cuts off), with
the write-up at 7f597e1; measured in scratch, nothing baked.

- **The guard holds.** My reader on N's outputs prints what N's own runs of it did, line for line, in all six
  comparisons. Run from every place rule 1 touches and not a sample (3,822 in Sydney, 6,917 in Melbourne), rule 1
  alone leaves no new dead end and no walk more than 30.5 m longer (the most 30.2 and 30.5 m; nine in ten of each
  place's worst within 20.2 and 21.2 m), cuts no piece off, and loses no marked node (Sydney's one is a bus stop
  whose node moved a centimetre). The 234 tests pass on a git archive of f1e6573 in both cities.
- **Looked at** over the States' aerial tiles (`scratchpad/n9/`, `look2.py` draws the joins): Harkeith Street's
  passage closed and joined at both mouths, Old Unwin Street's drive kept, the Spit Bridge's piece joined to the
  bridge's path, the three longest joins in each city (17.5 and 20.1 m, each a crossing of the dropped drive to the
  path on its far side), six joins at random, four sides kept as dead ends.
- **Found: the joins make walks shorter**, which the write-up passes over. From every place, of 678,664 pairs in
  Sydney 5,707 are more than 30 m shorter and 535 more than 100 m, the most 226 m; of 1,628,382 in Melbourne 9,461
  and 1,456, the most 238 m. The six largest in each city, looked at: each is a mapped path beside a drive with no
  mapped link between them, and the join is the step across a kerb, an aisle or a verge. Taken as true to the
  ground, the inference the bake's loose joins already make 360,000 times a city. Asked of N: the figures in the
  write-up; a join refused where it crosses a railway, water or a mapped fence or wall; and the same crossing
  counted, nothing changed, for the bake's own loose joins.
- **Decided.** The building test counts a path up to 2.5 m inside a building's outline (the join's own
  allowance, one constant): a footway under an overhang is beside a lane, an arcade deeper in is not; it takes 17
  and 18 ways where the test as first built took 62 and 79. Rule 2 gets no guard: it claims only that nobody is
  drawn walking a multi-storey car park's drives, and the guard would give back 39 of its 62 places in Sydney
  and 91 of 103 in Melbourne; its cost is 24 and 30 paths that now end at a car park, and walks round one
  (Castle Hill, 94 m becomes 433 m, to go to M with its round on doors). Haig Street's two footpaths are joined
  by a reach of 18 m for the cut-off join alone; on the aerial they meet the footpath of the street Haig Street
  opens onto. The bake's own reach stays 10 m.
- **The fifth bakes have the word**, if the guard still holds after those changes: `p` tiles and stations.json
  only, into copies of the fourth bakes as `city5`, from a state made afresh by the committed `state` command.
  N's branch merges into the plan branch when that is checked.
- **N's outputs are the committed code's** (12:41 pm). The network step run four times from a git archive of
  f1e6573 on the fourth bakes' kept state, the car parks' outlines and the buildings near service ways made
  afresh by the committed functions, then the stations placed by the committed `stations` command: rule 1 alone
  and both rules, in both cities, equal N's scratch outputs byte for byte (4,364 and 3,769 tiles and
  stations.json). So f1e6573 writes the tiles 835f015 did, as N says. (My first comparison showed 166 and 196
  files differing: the stations' marks alone, because my scratch copy lacked the stations' table.)

**The mend of the stepped-back newest hour, reviewed** (9 December 2026, 12:20 pm). Q's 5e5a00e (on the plan
branch merged at f3644c0): a newest reading older than one already read is the portal failing; nothing is taken
from it, the poll fails with words saying what the portal gave, and what is on the map stays. The Q reviewer's
round twelve (`review-q4/r12`) ran it through the Runner and the Store a minute at a time; I ran its two top
findings again and both hold. Not merged; a short round first.

- **Right for the count lines and the pedestrian counters.** In every case built (July named once, for four
  hours, at every other poll, across a restart, across the night's emptying, taken over from a store the live
  code wrote) nothing left the map and no July date was said, where the live code says it. The whole day's log
  reads the same on both until 3:13 am; from 3:14 the mend says "stale: count lines: the API's newest hour is
  the hour from 5 pm on 21 July, older than the hour from 1 am it gave before" where the live code said "silent
  since 6 pm on 21 July". Both suites pass (Sydney 611, Melbourne 830); nothing stored is added.
- **Casey's bound outlasts what is on the map.** Casey's counters end three hours after the poll that made
  them and a failed poll does not remake them, so with the portal answering as it stood six hours before, the
  mend's four hours of failed polls leave nothing of Casey's on the map for 58 minutes (3:15 to 4:12 am in the
  replay); the live code has no gap. Never seen in the world (Casey's newest hour went back at none of 97 polls).
  Back to Q as a rule: polls fail on an older answer no longer than what is on the map stands.
- **Q's question, decided: a look again that answers with no rows is not judged.** With the July answer failed,
  the 3:29 answer is taken: the hour from 1 am, looked at again, with no rows. The hour had not fallen (101 rows
  and 116 counted at three polls before and three after). Taken as a fall it holds "the hour from 1 am held 9%"
  for two hours, and on a counted feed running thin it would hide the counts for 120 minutes under a sentence
  that would be false. This is in the live code too, and shows only when the API answers a look again empty
  (once in the day's 97 polls). Given up: an hour whose every row is withdrawn for good is no longer marked
  fallen.
- **Also back to Q:** the pedestrian table's "Missing since" dated from the newest minute ever read (a table
  that steps back under two hours and freezes is dated 74 minutes early); tests for four mutants that survive;
  the three sentences in one shape and ending "read before" (after a start with no store the count lines'
  newest comes from the archive, so "it gave before" can be false).
- **Left, and the same on the live code:** a start with no store, or on a store in which the live code has
  already taken the bad answer, reads the July date until the API recovers.

**Three hand-overs at once** (9 December 2026, 1:15 to 2:20 pm). M, N and Q each ended a round within the hour.

- **M's round eight, reviewed and merged** (fbade5a, hand-over 6e17fb7; plan branch 6e09003). Both cities written
  on the fourth bakes as `bake17-city4` (seed 1: Melbourne v 77185546d1, Sydney v 232776a50a) and its seed 2.
  Checked here: the 180 tests on a git archive; the review's `check_write.py` on all four writes against
  `bake4-pristine`, which is N's city4 with no file differing; on the merged tree typecheck clean, Sydney 620 and
  Melbourne 826. The reviewer's round nine (`review-m3/r9`): merge yes, sheets from `bake17-city4` yes; its four
  top findings run again here and hold. Melbourne's sentence reads "1.5 short walks" where the sheets say 1.6;
  Sydney's is the same word for word; one sentence a city on all eight seeds. Two seeds as written: nine in ten
  estimated walking links of 1,000 or more within ×1.104, 0.5% beyond ×1.5, the same links observed on both.
  Before any walking tile is pinned, and now with M: the classes kept, the fiftieth on the weekday's total, the
  room for classes made from counts reckoned on the groups that need one, a quiet day judged on its total, five
  mutants of the grouping tested, the tie between twin links by key (the contract's amendment above). To decide
  when M has measured it: when a counted link in a class shared with other sites is written observed (the
  worst hour among them is 47% over its own count). Found by M and not in any round yet: Melbourne's five Metro
  Tunnel stations are not among the model's stops, whose train figures are from before the tunnel opened.
- **R is drawing the walking scenes again** from `bake17-city4`, each beside its bake13 shot where a visitor
  would notice the change, for Viveka's fresh sheets.
- **N's fifth bakes** (cedec11 the building test at 2.5 m; c606592 Haig Street's reach of 18 m; ca5f5fc no join
  across a track, water or a barrier, with a `fence` layer in the extractor; write-up 3fddee7, 909fc3e): `city5`
  beside city4 in N's worktree, Melbourne v 336fb7b6ef, Sydney v d47993cb3b, `p` tiles alone changed (662 of 4,364
  and 960 of 3,769). My reader from every place prints what N's did, line for line: rule 1 alone, no new dead end
  and no walk over 30.5 m longer in either city (3,869 and 7,032 places); city4 to city5, 24 and 30 paths that
  now end at a car park and 59 and 113 places with a walk more than 30.5 m longer, all rule 2's; four pieces cut
  off in Sydney and two in Melbourne, Haig Street's joined. The joiner refused 31 and 35 joins across a fence,
  wall, water's edge or track. Looked at over the aerial tiles: Haig Street joined at its mouth, four refused
  joins. A rebake from a git archive of ca5f5fc (state, then tiles) is running to compare byte for byte; the
  branch merges on that.
- **The bake's own loose joins** cross a track, water or a barrier 1,375 times of 359,667 in Sydney and 1,579 of
  633,647 in Melbourne, N found. Twelve looked at: across a tram line they are platform stops in a street's
  median, across a fence a house's path meeting the footpath; one runs platform to platform across the metro's
  tracks in a cutting (-33.92279, 151.06795), which is false. Decided: trams, light rail in a street, fences,
  walls and hedges stay; N sorts the heavy-rail ones (a mapped crossing, an end on a structure, the rest) and
  measures what refusing the rest would cut off, before anything changes; every one across water is listed and
  those with no bridge or culvert refused. N also makes a missing `fence` layer stop the bake.
- **Q's round twelve, reviewed** (25ddc10; the reviewer's round thirteen, `review-q4/r13`): safe to merge and
  safe for the live site. Q's bound for failing on an older answer, the list's three hours less the runner's
  longest wait of 18 minutes, leaves nothing bare in 39 spells where the reviewer's own sketch did. One finding,
  run again here: Casey's adapter admits a row of the hour under way, and in such a world its counters are bare
  up to 15 minutes in 8 of 39 spells. Back to Q with two tests for the edge of "no rows"; then it merges, and
  Viveka is told before it deploys.

**The fifth bakes are the committed code's, and N is merged** (9 December 2026, 3:30 pm). From a git archive of
ca5f5fc, the state made afresh by the committed `state` command and then `tiles`: in both cities every `p` tile
and stations.json equal N's `city5` byte for byte (4,364 and 3,769 tiles), rule 1 alone equals N's scratch
outputs, and city5 differs from city4 in nothing but the `p` tiles and meta.json. N's branch at 909fc3e is merged
into the plan branch (acf95b0): the bake's 237 tests pass in both cities, the model's 180, typecheck clean,
Sydney 620 and Melbourne 826. `city5` (Melbourne v 336fb7b6ef, Sydney v d47993cb3b, in N's worktree) is the
network M's next bake runs on unless the loose joins' round makes a sixth.

**The counters' mend merged, the fresh sheets sent, a deploy told** (9 December 2026, 3:45 pm).

- **Q's follow-up, checked and merged** (2ef28d5 Casey takes no row of an hour that has not ended; 2e53854 the
  edge of "no rows" pinned; hand-over 5dfcf31; plan branch da99de3). The reviewer's three worlds run here on a git
  archive of 5dfcf31: Casey's counters and the count lines bare in none of 39 spells, with rows published early,
  on the hour, and as on the log. On the merged tree typecheck is clean, Sydney 620 and Melbourne 852.
- **Each city started as it would deploy** (`sydney` at 3f8803f with the plan branch merged is the plan branch's
  tree; a deploy changes three adapter files and one line of `parameters.json`). Melbourne under a 640 MB heap,
  on the store this morning's trial left, which the live code wrote: the same adapters as the live site, 97
  pedestrian counters counted and 3 missing on both, the 200 count lines the same in every field, Casey's 2 and
  5, no `movement` reading, nothing in the console, 318 MB at 14 seconds. Sydney: starts, 31 feeds ok and the
  keyed ones dormant, 261 MB.
- **What a visitor would notice of the deploy:** only when a portal answers with a newest hour older than one
  already read. The Sources panel then reads, for the minutes it lasts, "count lines: the API's newest hour is
  the hour from 5 pm on 21 July, older than the hour from 1 am read before" (and the like for Casey's counters
  and the pedestrian counts), where on 9 December at 3:14 am every count line read "silent since 6 pm on 21
  July". Told to Viveka at 3:45 pm, to go at 5:30 pm unless she says hold.
- **The walking sheets from `bake17-city4` are with Viveka** since 3:41 pm (one file,
  `scratchpad/sheets-walking/walking-sheets-bake17.html`, made from R's page at 6fc911e; seen in a browser first:
  64 pictures, none broken, nothing in the console). They replace the sheets of 8 December and ask the four
  questions she has not answered. Changed scenes stand beside their old shot: Milsons Point at 9 pm reads Quiet
  where it read Steady; Manly Cove's and the Opera House forecourt's walkers spread over the forecourt's room.
  Two lines added here to its list: a path across a forecourt says "Mapped in OpenStreetMap, 15.5 m wide" where
  the width is the forecourt's room (R rewords the line to "drawn 15.5 m wide" for every link); and about one
  footpath in ten that reads Steady or Busy reads another word on other draws. R's 5a1d4ce (riders within 1.5 m
  of a wide link's line) waits to merge with that rewording.

**The model's round nine and the network's loose joins, read and decided** (9 December 2026, 4:05 pm).

- **`bake17-city5`** (M's 332d2f1: round eight's code on N's fifth bakes; Melbourne v e0476e3c55, Sydney v
  ab3178ff55) is taken as the fifth network's check, not a candidate: the scales within 0.3% of bake17-city4's,
  the sentences word for word, every count on its street, and at N's busiest places the walkers of a dropped
  edge back on the path beside it (Harkeith Street 5,792 to 0 on its edges, 839 to 6,395 beside). Read here from
  M's hand-over, not run again.
- **The doors rule is to be baked** (M's 6309481, held behind a flag until the four mends are baked). A trip end
  joins the main walking piece; a cell in a building of 2,500 m² or more joins at its mapped doors, or where
  none are mapped off its service lanes. Aird Street's lane goes from 36,000 a weekday to nothing and the path to
  the centre's doors carries 19,900; the left-out score moves two sites each way (Melbourne 82 to 84 of 128,
  Sydney 81 to 79 of 115, the two on the line). With it: a stop's marked nodes joined on the main piece
  (Showgrounds Station and 95 stops would else lose their walks), and cells 150 to 600 m from the main piece
  joined to it. Order: `bake18-city5` with the four mends, then `bake19-city5` with the doors, both to the
  reviewer together.
- **The screen line for counts is held.** M proposes that a count be set against every walking link crossing a
  short line through its point, in place of the nearest parallel line; it would mend Boyd Park and St James
  Road and change the links of 38 counts. A rule that moves 38 counts' links is not chosen by what it does to
  the fit: M lists the 38 without volumes, and the reviewer says from the aerial tiles and the sources' words
  which links each count is of.
- **N's loose joins across heavy rail: not refused wholesale.** Of the 185 and 164 with no mapped crossing and
  no end on a structure, the two that would be cut off were looked at here: a tram stop in a junction on a road
  bridge over the railway (real), and Bayswater's island platform joined across the track (false as drawn, and
  the station's only join). So: a join on a road's bridge, or over a track in a tunnel or cutting, is not across
  it; a platform's join below ground is refused with the rest; a join that is a station's or stop's only way to
  the main piece stays and is listed; and N looks at thirty at random and the ten busiest in each city before
  the refusal goes into a bake. Across water: 50 and 8 joins refused (22 of Sydney's are steps into the
  harbour); piers count as bridges; a road crossing the water within 10 m is a bridge, mapped or not.
- **The two islands M found** are the bake's footpaths: Craigend Street is a `primary_link`, which gets no
  footpath beside it, and Bourke Street's end is a ring of footpaths on untagged pieces. N measures two mends
  across both cities before either is built. Also to N from M: 2,366 and 5,538 links keep their id while it
  names another piece on the fifth bakes (an id must name the same piece or be new), and Cranbourne Station's
  bus way loses its walking against N's own table.
- **A missing `fence` layer now stops the bake** (N's 7693e00), with a second guard on a state without the
  bridges over water. The sixth bakes wait for my word.

**Fourth deploy: the counters' mend** (9 December 2026, 5:31 pm). No word came from Viveka by 5:30, so it went as
told. `sydney` in the main checkout was at 3f8803f and clean; the plan branch at 85ec336 was merged into it as
58f31aa, whose tree is the plan branch's; `sh deploy/push.sh living-sydney caddy` ran from 5:30 to 5:31:32 pm with
no city sent. Not pushed: GitHub stays at a72977d.

- **Before**, at 5:30: the three counting feeds ok with no failed poll; 97 pedestrian counters counted and 3 on
  their usual, 200 count lines on their usual, Casey's 2 and 5.
- **After**, from 22 seconds up: the same counters in the same standings; by 54 seconds Sydney 39 feeds ok of 52
  and Melbourne 44 of 57, the thirteen others in each waiting for a key, every Transport for NSW and Transport
  Victoria feed ok; no `movement` reading; Sydney 324 MB and Melbourne 259 MB. Both pages load with nothing in
  the console.
- **To watch tonight:** about 3:14 am, when the count lines' dataset was being rebuilt last night. If the API
  names an old hour again, the Sources panel should read "count lines: the API's newest hour is the hour from
  … , older than the hour from … read before" for those minutes and no line should say "silent since" July.
- **After it, R's two page changes merged** into the plan branch (9db152d; not deployed, and asleep until a city
  has walking tiles): 5a1d4ce, riders off the road keep within 1.5 m of a wide link's line, and 12315cc, a link's
  panel says the width it is drawn ("Mapped in OpenStreetMap, drawn 15.5 m wide."). Typecheck clean, Sydney 626
  and Melbourne 858.

**The far step corrected** (9 December 2026, 5:45 pm). M's first bake with the doors found that the step I approved
at 4:05 pm, cells 150 to 600 m from the main piece joined to it, joins Cockatoo Island's 28 cells to the mainland
449 m across the harbour, and that stops whose marked nodes all lie off the main piece lose their walks
(Showgrounds Station, 2,823 a day). Decided: such a stop joins as a cell does; but a piece off the main one that
is a place of its own (an island, a town) keeps its cells and stops, and only a fragment's join the main piece.
M tells the two apart by the piece's length of walking links, chosen at a break in a table of every such piece
and not by the fit, and shows me the table before the rebake. Cockatoo Island must keep its wharf's 1,790 a day
on the island; RMIT's tram stop on Swanston Street must join the main piece.

**A place of its own, decided** (9 December 2026, 6:03 pm). M tabulated every walking piece off the main one on
the fifth bakes (743 in Sydney, 722 in Melbourne; `model-M-pieces-city5.md` in the notes folder). No length
separates Cockatoo Island (8.2 km of links) from unjoined estates (Chullora 7.0 km, Denham Court 9.7 km), but a
wharf does. Decided: a place of its own is a piece of 25 km or more (the break in both cities: 18.7 to 32.1 km
and 20.6 to 392.5 km), or one that holds a wharf and lies beyond the near reach of the main piece. Every other
piece is a fragment, and its cells and stops join the main piece or the place they lie by. Cockatoo and Scotland
Islands, Pittwater's western shore and the Bellarine keep their own; a jetty 34 m from the main piece is a
fragment and its ferry's walkers go ashore; Showgrounds Station's three stubs are fragments. The cost: Herring
Island, 54 m off by the punt, one cell of weight 2, joined to the bank. The large pieces a metre or a few from
the main one (Chullora, Fishermans Bend at 1 m) go to N to find why the bake leaves them unjoined.

**And when a point joins a place** (6:12 pm). Built as a pool of the main piece and the places, the rule sent four
cells on a fragment at Garden Island to Fort Denison across the water, the island being nearer than the
mainland's streets; M stopped before the rebake, as asked. Decided as M proposed: a cell or a stop joins a place
only where its own nearest node lies on that place, and every other point joins the main piece alone, by the near
reach, then the far step, else as before. Every place keeps its own cells (Cockatoo Island 28, Scotland Island
67, the Bellarine 4,671); thirteen cells on Portarlington's unjoined footpaths stay on their fragments, no worse
than before the doors.

**N's three rounds read, eight questions decided, the sixth bakes given the word** (9 December 2026, 7:20 pm).
N handed over 41da9ac, 2a46c3f and d886f2a (code 09a7474, 4d512aa, 82592b5; all measured in scratch on the fifth
bakes' states, nothing baked). Read here, with N's pictures of Blacktown, Parramatta's light rail precinct and the
first sheet of joins looked at.

- **The bake's old loose joins across heavy rail are refused.** N looked at the ten busiest and thirty at random
  in each city on the aerial tiles: 33 of 40 in Sydney and 34 of 40 in Melbourne cannot be crossed, platform to
  platform or street to platform across the rails. In M's weeks on the fifth bakes they carry about 250,000
  walker-crossings a weekday in Sydney and 180,000 in Melbourne (Blacktown 17,215, Hornsby 15,592, Footscray
  18,088, South Yarra 13,439). Taken out of the refusal: a join whose middle lies in a building's outline (a
  concourse), a join between the bake's own street lines (a street's level crossing), a join on a road's bridge.
  With those the sample left is 94% uncrossable in Sydney and 92 to 95% in Melbourne. The tests for a cutting and
  a lower layer, asked for here at 4:05 pm, kept platforms in trenches and are dropped. A join that is a
  station's only way to the main piece stays and is listed (Bayswater). Tarneit's subway is missing from the map.
- **An id names one piece** (09a7474): made from the source, both ends and the length, where it was the piece's
  place along its line, which a join moved. Every id changes once, with the sixth bake.
- **Cranbourne Station's bus way** lost its walking by rule 1, rightly: a footway runs along the loop's kerb.
- **One piece drawn twice** (53,185 pairs of nodes in Sydney, 158,716 in Melbourne, most a crossing laid along a
  mapped way): the less particular twin is dropped at the end of `finish`, its riding, directions, mapped, lit,
  sealed, kind of crossing and width carried onto the kept one. A plain drop would have made riders push across
  3,050 and 8,947 shared-path crossings.
- **Footpaths beside a link that streets open onto** (mend 1) go in, guarded so that a link whose new footpaths
  would stand apart keeps its edge (the airport's case). It joins Craigend Street's island. The second mend,
  carrying a street's sidewalk tags into its untagged pieces, took the footpaths off 1,487 and 1,615 ways and
  left 150 and 97 stops with no walked link: not built in; a narrower one is to be measured.
- **Pieces of 1 km or more within 25 m of the main one are joined** (`join_apart`): 49 of 67 in Sydney (188 km)
  and 44 of 55 in Melbourne (123 km), by 588 and 511 m of joins, each drawn on the aerial by N; Chullora and
  Pittwater's western shore were apart only because a bridge's deck and the ground were never cut where they
  cross. Pieces under 1 km wait for a look at forty in each city.
- **Measured before any decision:** the bake's footpaths beside streets closed to walkers (381 and 378 km; `foot=no`,
  `access=no` and `access=private` each on its own, the last likely kept); and open-air car parks' aisles walked
  on their middle, which would join Showgrounds Station's three entrances and some 450 and 500 other pieces.
- **The sixth bakes** (`city6`, `p` only) carry the ids, the rail and water refusals, mend 1, the twins' pass
  and `join_apart`; compared with the fifth by a `base6` that is city5 under the new ids.

**What the sixth bake's refusals cut off** (9 December 2026, 8:39 pm). N stopped before baking, as told: the
full sixth cuts seven pieces off the main one that were on it in city5, none holding a station's node. Six are
stubs of platform or subway the map leaves unjoined, whose only link was a join across the rails (Bayswater's
island platform, 54 m; Katoomba's subway stub; St Peters; Erskineville). Decided: they are taken as known and
listed, and the station rule is not widened, since laying those joins back draws what the bake removes. The
seventh is 343 m of bush track beyond a creek at -33.96226, 150.96810: a mapped ford now counts as a crossing
for the water rule. N's `base6` is city5 link for link in both cities, and no marked node is left unwalked.

**M's round ten, received** (9 December 2026, 8:47 pm). Code 68d3dfd, hand-over 99f6274: the reviewer's four
mends (the classes kept in `shared/movement/<city>/classes.json`, the fiftieth on the weekday, the room for
classes made from counts, twins by kind then key) and the joins rule as it stands (`doors-4`). Written on the
fifth bakes on two seeds each as `bake18-city5` (the mends, joins off) and `bake20-city5` (the joins as well).

- **Checked here:** the 208 tests on a git archive; the review's `check_write.py` on all eight writes against
  `city5-pristine`, which is N's city5 with no file differing. With the reviewer as its round ten
  (`review-m3/r10`); unmerged.
- **With the classes kept**, two seeds give a busy walking link the same class 87% of the time in Melbourne
  and 85% in Sydney, where they gave it 12% and 5%.
- **The joins** (`bake18` to `bake20`): the centre's scale falls 3% in Melbourne and 2% in Sydney; lost walks fall
  in every component (Melbourne's tram walks 7,260 a weekday to none: RMIT's stop on Swanston Street); no stop
  loses more than before. Melbourne's 26 moved sites lie about Flinders Street. In Sydney two counts by Central
  Station move away from what was counted (Chalmers Street ×1.24 to ×1.71, Prince Alfred Park ×1.07 to ×1.66):
  Central's nearest entrance stands on a 43 m stub off the main piece, so the rule sends its walks out by
  Devonshire Street. To N: a piece of any length holding a station's node within 25 m of the main piece is
  joined in the sixth bake.
- **Melbourne's sentence turns on the seed with the joins:** 1.469 walks a person writes "1.5", seed 2's 1.448
  writes "1.4". My lean, with the reviewer for its view: a sentence's figure is kept with the parameters and
  changes only when a bake's own figure lies clear of the kept one's rounding.
- **When a counted link is observed:** every tested hour within 25% would tie seven of Melbourne's walking sites
  and one riding site; nine in ten within 25% and none beyond 40% ties RMIT Building 14 alone; Sydney none under
  either. My lean is the second, with the reviewer for its view.
- **The screen line** is with a fresh reader, blind to the model (`scratchpad/screen-line/`): M's list of the 24
  counts in Melbourne and 17 in Sydney whose links the line would change on the fifth network, without volumes.

**M's round ten reviewed and merged; the screen line judged blind** (9 December 2026, 9:24 pm).

- **The review** (the reviewer's round ten, `review-m3/r10`): merge yes, merged as 2a0f0ab (the 208 model tests,
  typecheck clean, Sydney 626 and Melbourne 858). The kept classes equal bake17-city4's bit for bit and every
  link keeps that bake's class; a refit runs only when asked, with a reason. Two seeds now read a different word
  at the peak on 9.6% to 9.9% of steady or busy walking links (11.3% to 12.5% before); about eight points of that
  are the threshold on volumes that agree within ×1.10, and no clustering mends them.
- **Found, and run again here:** the far step still joins cells across water (Goat Island's 14 cells 253 to 439 m
  to Balmain East and Blues Point, 98% of the line over the harbour; Garden Island's northern tip to Mrs
  Macquaries Point); and a lone mapped door takes a whole building's cells (The Glen's 6,517 to one door 380 m
  off), while a rooftop car park's foot entrance counts as a door. To M: a far step half or more over water keeps
  its piece; a car park's entrance and `entrance=no` are not doors; a cell whose nearest door lies beyond 150 m
  joins as a building with no door does; tests for eight surviving mutants.
- **Decided:** a sentence's figure is kept with the parameters, and a bake writes the kept figure unless its own
  lies clear of the kept one's rounding by more than a third of the cell; only a seed-1 bake run to write the
  parameters may move it (Melbourne's kept at 1.5; "about one and a half", the reviewer's suggestion, is wording
  for Viveka). A counted link is written observed only where nine in ten of its tested hours lie within 25% of
  its own count on each kind of day counted and none beyond 40%; RMIT Building 14 is written tied.
- **The screen line is not adopted.** A reader blind to the model (`scratchpad/screen-line/`) judged M's 41 counts
  from each source's words, the aerial tiles and the network: today's links are right at 20, the line's at 4, the
  two the same at 2, neither at 15. The line took a way leaving at a fork, a cycle lane past the kerb, a park's
  path past a garden bed, a footbridge overhead; its file was measured on chords, not drawn lines. Where the
  line's extra link was right it was nearly always the link nearest the point (Boyd Park's park path at 1.7 m;
  St James Road's shared path along the kerb at 3.4 m, today's link a scrap across the carriageway, both looked
  at here). To M: a City of Melbourne count line is set against the links crossing the source's own line; a
  survey of one named side against that side's footway within 8 m; elsewhere the link nearest the point within
  4 m on its drawn line wins over a further parallel one; scored against the blind verdicts before any bake; what
  is still wrong goes into a kept file of counts' sections, by OpenStreetMap way, from the verdicts.
- **To N from the reader:** connectors laid twice, footpaths laid in the carriageway at Oxford Street's side
  streets and along Glebe Point Road, a `foot=no` way walkable at Chalmers Street.
- **The counts' sections, settled** (10:08 pm). Scored against the blind verdicts, the rule of the nearest link
  within 4 m mended Boyd Park and Darlinghurst Road but broke two counts the reader judged right (Birrarung
  Marr's second sensor and Monash Road at Swanston Street, each taking the other path at a fork); no angle to the
  counted way separates them. It is dropped, and the two it mended are kept sections by hand. A survey of a named
  side takes the link within 8 m on that side running most nearly along the street (St James Road's kerbside
  path, where the map draws the road 33° off it). Of Melbourne's other count lines, 22 move to the links their
  source's own line crosses, and 32 cross no link of their kind: they leave the fit and are listed, to be looked
  at blind. Right of the reader's 41: today 21, with the count lines' and the named side's rules 27, the rest
  kept by hand.

**M's round eleven, received and checked** (10 December 2026, 12:38 am). M's six items are committed (c02bf3e to
cb80b49, the hand-over bb03a6a) and baked as `bake21-city5` on two seeds in both cities. From an archive of bb03a6a
the 223 tests pass; the reviewer's write check passes on all four writes; city5-pristine equals N's city5 file for
file. My own run of the counts' matching from the archive scores 40 of the reader's 41 right: all 24 in Melbourne,
16 of 17 in Sydney, the one left Chalmers Street, where the reader named no right set. 32 of Melbourne's walking
count lines cross no link and leave the fit; Boyd Park and St James Road are now carried.

- **Melbourne's figure.** Both seeds now give 1.6 walks a person (1.639, 1.624) where `bake20` gave 1.5, and 2.1
  times the survey's kilometres where it gave twice. The scale rises 8.6%: 2.5% from count lines that now stand
  on links of their own and enter the fit, lowering the knot from 124,797 to 69,422 people present; 6.0% from the
  32 leaving it; the water and the doors next to nothing. With the 32 in, the figure is 1.547 and the sentence
  stays 1.5. So the move hangs on whether the 32 really cross no walked way. The repo keeps 1.5 until the blind
  reader has judged them and the review is back.
- **To the blind reader:** the 32, and three count lines rule a moved further from their counts (the Swanston
  crossing, ×1.05 to ×5.64 on a 3 m piece of crossing; a Grattan Street path, ×0.51 to ×0.11; Flinders Lane,
  ×0.67 to ×0.44). For each, from the source's own line and the aerial: whether the line lies across the walk or
  along it, which way is walked across it, and what the network lacks where no link carries it.
- **To the reviewer, round eleven:** whether the 45° test drops count lines the source draws along a path or across
  a curve (several of the 32 lie under a metre from a walking link); whether a kept section survives the sixth
  bake's new ids; whether the knot is too sensitive to which sites are in the fit; the water share, piers and
  stops; large buildings whose real doors lie beyond the new 150 m; RMIT Building 14 written observed in a class of
  its own; the Flinders Street underpass walkway carried at a twentieth of its count (822 of 15,785) and
  Naremburn's offramp at 5 of 66; mutants for the new code.
- The run on N's sixth network waits for my check of N's hand-over.

**M's round eleven reviewed** (12:59 am). The reviewer's first three findings rerun here from its scripts reproduce
exactly. Melbourne's figure stays 1.5: the reviewer would not let it move on this bake either.

- **The count lines' rule drops lines its own line would place.** 14 of the 32 lines with no link, 86,311 of their
  96,974 people a weekday, would take one if the record's kind were not asked of the link (six lines, among them
  the Southern Cross Bridge path at 17,033 and Elizabeth Street's path at 15,285) or if the line were stretched 3 m
  rather than 1.5 m (six more), or both (two). None is drawn along a path, and none fails the 45° test. A 3 m
  stretch is not right everywhere: it would set Swanston Street's steps (1,901) on a footpath carrying 17,215. To M:
  both variants behind switches, scored against the blind reader's verdicts on the 32 when they come; nothing
  chosen before.
- **The knot is a fault in the rule.** Melbourne's lower quartile of people present at the fit's sites sits at the
  edge of a sparse stretch. Resampling the same 128 sites puts nine in ten of its values between 62,071 and
  146,697 (Sydney's spread is a fifth as wide). Count lines at one place count it several times. To M: each place
  once, and a knot whose nine-in-ten range under resampling spans no more than 40% of its value in both cities,
  measured before any bake.
- **Kept sections are found by their point alone.** The way named is never read, and four of the fifteen points lie
  within about 2 m of another link (the Flinders Street underpass's two counts 1.4 m apart). To M: a section takes
  only a link along its named way and on its level; the report lists any section near another link or whose way
  is gone.
- **Water's last step.** A cell refused by the far step, with no piece within 150 m, still crosses the same water by
  the old last step: 915 Sydney cells of weight 540 and 185 Melbourne cells of 270. To M: the last step too takes
  no line half or more over water; a cell left with none joins nothing and its trips are counted lost.
- **Twelve of the reviewer's 47 mutants pass every test.** To M: a test for each.
- **Settled:** RMIT Building 14 in a class of its own shows its own counted hours, every one within 1.7%, so it is
  honestly observed. The 150 m door clause strands no large building. The water rule does what it says.
- **For N later:** the Flinders Street underpass walkway carries a twentieth of its count because the network draws
  the station's paid concourse as an open path and the routes prefer it. A station's paid side, behind its fare
  gates, should be walked by rail walks alone. Naremburn's offramp path is a spur where the map closes the freeway
  cycleway to walkers.
- **The 35 count lines judged blind** (1:03 am). 29 are screen lines across a walked way, three lie along one, three
  are sides of boxes drawn round an area. The tiles carry 17. They fail to carry 18:
  - nine are not mapped in OpenStreetMap (the Anzac Station median, a worn track over Drummond Street's island,
    the Capital City Trail's walkers beside a cycleway tagged to send them to a sidepath that is not mapped);
  - four lie on mapped pedestrian areas the tiles draw no link through (the Edge's terrace, the Shrine's
    forecourt);
  - three are the edges of an outdoor gym;
  - two are on the Dixon Veloway, tagged closed to walkers.
  Four lines named for a path are crossings. Looked at here: the Shrine's "path, south" is the foot of its north
  stairs, which the map draws as six flights side by side; Swanston Street's steps line sits in City Square 1.7 m
  short of the square's path. To M: score the four combinations of the count lines' switches against these
  verdicts. Choose the one with the most of the 17 right that gives none of the 18 a link and breaks none of the
  41; what it still gets wrong becomes a kept section; I confirm before it is committed.
- **For N later:** a mapped pedestrian area should be walked across between where its ways meet it.
- **The knot, decided** (1:09 am, before any figure of walks a person was measured). M counts each place once, a
  place being a 100 m cell (Melbourne's 128 fit sites are 101 places, Sydney's 115 are 113), and measured six
  estimators by the reviewer's resampling. No estimator of a lower quartile spans 40% of its value in Melbourne,
  whose places are sparse at the quiet end. The geometric mean spans 31% and 35% but is not a knot. The knot
  stands for the quieter end of the counted evidence, and the geometric mean would put a third of Melbourne's
  places and over half of Sydney's below the full scale. (I first wrote two thirds of Melbourne's, misreading M's
  figure of 67% at or above it; corrected at 3:09 am, and the choice stands.) The knot is the log-normal quartile of places: the
  exponential of the mean less 0.6745 standard deviations of the logarithm of the people present (Melbourne 93,414,
  nine in ten of its resampled values spanning 46% of it; Sydney 66,693, 36%). The bound becomes half the knot's
  value.

**Round twelve: the count lines settled, the network's seventh bake** (1:44 am). M has committed:
- the count lines' two switches (886b7a8);
- each place counted once in the knots (e4e525b);
- a kept section reading its OpenStreetMap way (92c2d95);
- water's last step (9e5428b), which leaves 1,007 Sydney cells of weight 546 and 191 Melbourne cells of 274
  joined to nothing rather than across water;
- tests for eleven of the twelve surviving mutants (a2992e3; the twelfth cannot arise, and a test holds its
  premise);
- the log-normal knot (fe76bbf).

The `least` knot's resampled spread is narrower than the quartile's in both cities (4.8% and 21%), so it stands.

- **The count lines, settled.** Scored against the blind verdicts, only one combination passes: any walking kind,
  with the 1.5 m stretch. It gets nine of the 17 carried lines right, gives none of the 18 a link and breaks none
  of the 41. A 3 m stretch gives three of the 18 a link and breaks Batman Avenue's left path. The eight still wrong
  become kept sections. My own run from an archive, with the named ways passed in, scores all 35 right and the 41
  as before.
- **The reader judged one more line,** Swanston Street's road crossing, which the new rule had given a second link.
  That link is a 2.2 m passage of the underground Town Hall station, drawn at street height with no tunnel flag.
  It becomes a ninth kept section, on the crossing alone; the station's passages go to N.
- **N's hand-over of the reader's four faults** (2e3dd61):
  - Connectors laid twice are taken by the twins' pass.
  - A `foot=no` path stays closed where the State's network calls it shared (1371d4e: Chalmers Street; 52
    ways closed in Sydney, 12 in Melbourne, nothing cut off).
  - The corner laid across a side street's own mouth, which puts Oxford Street's footpaths in the road, cannot
    simply go. Leaving it out cut 36 pieces off Sydney's main network and 86 off Melbourne's, so it is back
    (2206715).
  - Joins laid along the kerb inside a carriageway (1,161 in Sydney, 2,173 in Melbourne) are not changed this
    round.
  - **Naremburn, decided:** a way the map tags `foot=no` stays closed whatever a count says. Its walking count
    stays out of the fit with its reason.
- **City7 is the candidate network:** city6's p tiles rebaked by the committed code. I am rebaking it here from an
  archive, state then tiles, before the model runs on it.
- **To N, measured next round and not baked:**
  - a narrower corner rule;
  - a refusal for kerb joins inside a carriageway;
  - walking across mapped pedestrian areas;
  - a station's paid side walked by train walks alone (the Flinders Street underpass);
  - indoor passages below ground drawn at street height.

**The network's seventh bake checked and merged; the candidate run begun** (2:59 am).
- I rebaked N's 2206715 here from a git archive, state then tiles, in both cities. Its p tiles and stations.json are
  N's city7 byte for byte. City7 differs from city6 only in the tiles the `foot=no` closures change (41 in Sydney,
  12 in Melbourne) and in its version (Melbourne 961d66dc70, Sydney e57c8acd7c).
- 291 bake tests pass from an archive of 2e3dd61, which is merged here at 3353f39. N's later commits behind
  switches, which are off, are its measures for the next round and are not merged.
- M's count lines are committed (11ca25e): all 36 of the reader's lines right, the 41 as before.
- The knot measured on bake21's loads moves Sydney's scale by 4% at most, and the sentence stays 0.7 under every
  estimator.
- To M: the candidate run on city7, two seeds in both cities, seed 1 with `--parameters`. Its hand-over goes to
  the reviewer as round twelve.
- From N's sixth-bake hand-over, for the next round:
  - **Box Hill, five places.** Within 80 m of one another by -37.8129, 145.1404, walks are 52 to 61 m longer,
    because the changed guard drops the edges of three short service ways and a 2 m link with them. Rule 1 promised
    no walk longer by more than 30.5 m, so the guard is to keep them.
  - **Joins across tracks.** The rail refusal takes away the joins the model had sent many walkers over (Footscray
    18,088 a weekday, Blacktown 17,215, Hornsby 15,592). That is right. Where a station then looks badly joined,
    the map lacks a way: Tarneit has no subway mapped between its platforms. One refused join at no station, in
    the light rail's corridor by Moore Park (4,303), suggests a crossing missing from the map.

**N's six measures, decided** (3:56 am). N measured six rules on the cities, each behind a switch that is off
(hand-over 70cf52a, with pictures). City7 stays the model's candidate. The eighth bake waits for the items still to be
built and measured.

- **The guard at Box Hill: on.** A side of a service way is judged also against the network the sides before it
  left, joins included. That gives back city5's walks there to within 0.1 m, keeping the walked edge of the
  townhouses' drive, their only way in. It cuts nothing, lengthens no walk measured by more than 30.5 m, and
  shortens 840 pairs in Melbourne and 177 in Sydney by over 30 m.
- **Kerb joins: the move is on, the refusal is not yet.** A join along the kerb that ends in a crossing's middle is
  taken to the crossing's end. That cuts nothing and lengthens no walk by more than 20.5 m. Refusing the rest would
  leave 380 mapped lines in Sydney and 803 in Melbourne stopping as dead ends in the road (Glebe Point Road's
  footways among them). To N: carry such a line to the nearest walked line beside the road, and refuse the kerb
  join only where that carry exists.
- **Passages below the street: on, once the pieces it cuts are joined.** Laid as in a tunnel, the passages of an
  underground station are no longer drawn with walkers on the street above (Town Hall, under Swanston Street). But
  24 pieces of station passage, 1.7 km, would lose their only way up, joins of the bake's that the map does not
  have. To N: join each such piece to its station's entrance on the street.
- **The narrower corner rule: not yet.** Leaving out the corner only where every other arm is walked on mapped
  footways still cuts 20 pieces in Melbourne (two over a kilometre). The loose-join step chooses its targets
  before the pass, so ends a few centimetres from a new join stay loose. To N: a second pass over the ends left
  loose.
- **Pedestrian areas: not yet.** Straight lines between where the walked links meet an area run along its edges
  (the Shrine's forecourt). To N: lines down each area's middle, joined to those points, leaving out any area at
  another level than the ways meeting it.
- **Flinders Street's paid side: deferred.** The map draws fare gates at 28 of Sydney's stations and two of
  Melbourne's, and the extract keeps no barrier. Marking a paid side would change the tiles' contract (a spare
  attribute byte has room) and the model's walks, for routes that save a few metres at most by the paid side. The
  underpass walkway's count stays far above what the model carries there.

**The network's round seventeen, and the eighth bake begun** (6:13 am). N built the four things asked for, each behind
a switch, and measured each against the code with the two decisions above on (hand-over f6e369a, 323 tests).

- **Kerb joins carried out of the road: on.** Where a line stops in the road, its join along the kerb is refused
  if the line already meets a walked line beside the road or can be joined to one. Two lines ending in the road
  from either side keep their join as the way across. A guard keeps any refused join whose walk round would be
  over 30 m longer. With the guard, nothing is cut, no mark is lost and no walk is over 30.5 m longer. Glebe Point
  Road's joins are refused. There are 116 new dead ends in Sydney and 293 in Melbourne, none over 50 m: the map's
  lines stopping in the road.
- **Passages below the street: on, with a join to an entrance.** Each passage piece the rule cuts off is joined
  from its nearest node to the nearest station entrance within 150 m. The join is one straight link in the
  tunnel, like a lift's shaft. Melbourne keeps every passage and gains the subway under Flinders Street's platforms,
  which was off the network before. Sydney is left with six pieces cut, 0.17 km, and no mark lost. Walks between
  the street and the passages under it lengthen, as they should: the joins they took went straight up through the
  ground. Central's passages reach the street at one place, because the map has no stairs from them; a join to
  every entrance within reach could join a passage to an entrance it does not lead to.
- **Lines down pedestrian areas: on.** Each area that no walked line crosses gets lines down its middle, joined to
  where walked lines meet it. That applies to 83 areas in Sydney and 85 in Melbourne. Areas on a deck, in a tunnel,
  or at another level are left out. Nothing is cut and no walk lengthens. The Edge's two counts are within a metre
  of the line, and 59024 at the Shrine within 0.2 m. Countline 1 in the Shrine's west arm stays 14.8 m off, as no
  walked line meets that arm.
- **The narrower corner rule: still off.** A second pass of loose joins brings back 8 of Melbourne's 20 cut pieces.
  The two largest stay cut, because a main road is tagged `sidewalk=separate` on a side with no footway mapped.
  To N, next round: count such a side as mapped only where a footway lies along it; read a divided road's median
  side as not walked (Rosebud Lane); and guard a corner whose loss cuts a piece or lengthens a walk by over 30 m.
- **A finding.** A walk graph built by summing entries weighs two links with the same two ends as their sum; such
  pairs are 1 to 1.5% of walked links. Round 16's area gains were overstated by it and are replaced. Neither the
  bake's walks nor the model's are affected. The model's `push_gaps` sums them but runs only on bakes before city7.
- **To N: bake city8**, with the guard at Box Hill, the kerb move and carry, buried passages and lines down areas.
  Then the reader's check against city7, with walks lengthened between a passage and the street above it counted
  apart from all others. I rebake it here from an archive before it goes to the model.

**M's round twelve and N's city8, received** (7:06 am).
- M ran 11ca25e on city7, two seeds in both cities (bake22-city7, hand-over d1be6fb). I checked it:
  - the reviewer's write check passes all four writes, and the reports agree with the tiles;
  - 225 tests pass from an archive;
  - the network M wrote into is N's city7, with no file differing;
  - on city7, Melbourne's 18 walking counts with no link are exactly the blind reader's 18, and Sydney's one is
    Naremburn;
  - walks from origins that join nothing are 286 a weekday in Melbourne and 702 in Sydney.
- **Melbourne's figure is 1.6 by the kept rule.** The first seed's own figure is 1.603. That lies beyond 1.5's tenth by
  more than a third of a tenth, so the kept figure moves. The second seed's 1.534 would have kept either figure.
  The rules alone, fitted on the fifth network's loads, give 1.557; the seventh network raises the centre's scale by
  3%. I follow the rule as written: the kept figure is 1.6, and the run on city8 can move it back only by the same
  rule. Sydney's stays 0.7. Viveka's question on the wording now reads "1.6".
- To the reviewer as round twelve. My questions:
  - why Sydney's seeds label 86 links tied on one seed and estimated on the other, by whether a fraction of a walk
    falls at the Craigend Road count;
  - whether Arden's two halves and Grattan Street's 61215 and 61216, now on one link each, should be summed rather
    than all kept out;
  - why Melbourne's model run now holds 30 GB against 13.
- To M: walks about a centre whose origin joins nothing are to be counted under `unjoined`. Also, say why no route
  takes the steps at City Square, Man With The Donkey's entrance or Arden's steps, which count 1,000 to 1,900 a
  day.
- **City8** (N's 6cac032, from 5e26fd9; Sydney 9d1556aeba, Melbourne ea750b0a52) differs from city7 in 730 of
  Sydney's 4,364 walking tiles and 1,049 of Melbourne's 3,769. The reader's check against city7:
  - in Sydney, six small passage pieces are cut (0.17 km); in Melbourne none;
  - no stop or station loses its walked link (three marks move 0.4 to 2.7 m);
  - every walk over 30.5 m longer is between a passage and the street, or on a street tagged below the ground;
  - stations.json changes one node at Marrickville and one at Showgrounds.
- A finding: the passage rule also lays below ground the walked edges of streets tagged wholly below it. That is
  0.37 km in Sydney, lengthening 915 pairs, among them a road under construction at a roundabout in the north-west.
  To N: measure a narrower rule, paths only, beside the corner rule's three readings.
- I am rebaking city8 here from an archive of 5e26fd9, the state made afresh. 324 bake tests pass from it.

**M's round twelve reviewed** (7:56 am). The reviewer's findings are in review-m3/r12. I reran the three I act on
(the seeds' labels from the tiles, Craigend Road's pull in the bytes, and the two pairs hour by hour) and got the
same outputs. Decided:
- **A count with almost nothing of the model under it pulls nothing.**
  - Sydney's Craigend Road count rests on 0.38 of a walk a weekday at scale one on seed 1, and on nothing on seed 2.
    On seed 1 its ratio, held at ×4, moved 3,348 links and labelled 86 of them tied. 28 links read 3,078 a weekday
    on seed 1 against 954 on seed 2. So the seed changed figures, not only labels.
  - Arden's steps do the same in Melbourne on both seeds, on 0.00003 and 0.011 of a walk.
  - From round thirteen, a count's pull fades in with the model under it: none below one walk, rising to full weight
    at two. Below one walk the count stands only on its own link. The test is that no link's label differs between
    two seeds.
- **Two of the reader's nine sections are withdrawn:** Grattan Street's 61216 and Arden's split2.
  - 61215 and 61216 are one stream, counted on one path either side of an entrance. Arden's two splits are the
    path's two branches, whose sum is the entrance's count.
  - Each section put a second line on a link another count took, and the rule for counts sharing a link then kept
    all four out. bake21 wrote those two links 11,025 and 1,075, observed; bake22 wrote them 4,095 and 70, tied.
  - 61215 and split1 take their links again, as in bake21. The other two stay out, with their reason.
- **A missing way stops the write.** A kept section whose way is absent from the extract, or a missing extract,
  stops the run before writing. Today it drops those counts silently. Thirteen of the review's 57 mutants survive,
  and are to be caught.
- **The sentence figure.** Melbourne's 1.6 stands, from bake22's first seed under the rule as written. The review
  shows the two seeds' figures (1.603 and 1.534) differ by about the rule's margin, and that the seventh network's
  move cannot be told from a new draw. The seeds' mean, 1.569, would have kept 1.5. From bake23 the figure a bake
  finds is the mean of its first two seeds; the tenth and the third of a tenth stand.
- **Memory**: the 30 GB is riding's loads, laid afresh because city7 renumbered every link. Cities 4 and 5 needed the
  same. The bake runs on this machine, not the server.
- **La Trobe Street East's riding count** stays without a link. The crossing it counts is walked, not ridden, and
  city5 had matched the wrong crossing 39.5 m off.
- From M's probe: no route takes City Square's steps, Man With The Donkey's entrance or Arden's steps because no
  trip end sends anyone that way. Arden's case is a missing station: the model has none of the Metro Tunnel's five
  (Arden, Parkville, State Library, Town Hall, Anzac). Its stations come from patronage counted before the tunnel
  opened. To S: find an open source of their patronage, or an honest estimate to label as one; report before
  building.
- M's round twelve is not merged into the plan branch yet. It goes in with round thirteen's mends, after checking.

**City8 confirmed and merged** (8:02 am). I rebaked city8 here from an archive of 5e26fd9. The state was made
afresh by the committed command and now carries the pedestrian areas' tags (999 in Sydney, 741 in Melbourne). Every
file matches N's city8 in both cities, versions included (Sydney 9d1556aeba, Melbourne ea750b0a52). N's 6cac032 is
merged here at 6730e9a, and the bake tests pass. To M: bake23 on city8, from round thirteen's tip once its tests
pass, two seeds in both cities, both with `--parameters`. Round thirteen and bake23 come back together.

**The Metro Tunnel's five stations: wait for their entries** (9:02 am). S searched the open sources.
- Transport Victoria's annual station entries (CC BY 4.0) stop at FY 2024–25, before the tunnel opened on 30 November
  2025. FY 2025–26 is not yet published.
- The Department's annual report gives about 10.5 million entries across the five, with no end date. That is
  40,000 to 64,000 a day depending on the reading.
- The Premier's releases give opening day's figures per station, a free-travel Sunday.
- No source says how much patronage moved off Flinders Street, Melbourne Central and Parliament.
Decided: no station is added on that. A split from one Sunday, with no way to take the riders off the old
stations, would put walkers on Swanston Street twice. The five go in from the FY 2025–26 entries when they appear.
Their 14 entrances (S first counted 13) are already marked on city8. Meanwhile, M measures the fit with the sites within 400 m of their
entrances left out, so I can decide whether those stay out of the fit until the stations are in.

**The network's round eighteen, and city9** (1:01 pm). N measured the corner rule's three parts, a second pass of
loose joins and a narrower rule for passages (hand-over 6532bdb, 343 tests; with every switch off the code gives city8
byte for byte).
- **The corner rule: on, as decided.** It leaves out the corner across a side street's mouth where each other arm is
  walked on mapped footways. A side tagged `separate` counts as mapped only where a footway lies along it. A divided
  road's median side counts as not walked. The guard keeps any corner whose loss cuts a piece, or makes a walk within
  250 m more than 30 m longer or unreached.
  - The guard had to be rebuilt three times. As first written it judged a corner by its own two ends and missed what
    hangs off it: a street stub, the loose joins to a footpath cut back, and footpaths of 120 to 300 m on rural roads.
    It now builds the network with the corners and without them and compares them as the reader's check does, to
    250 m.
  - Against city8, in both cities: no piece is cut and no walk is over 30.5 m longer. About 3,150 corners leave
    Sydney's drawing and 21,200 Melbourne's. The guard keeps 42 and 222.
- **The narrower rule for passages: on, if it meets the aim with one more rule.** Laying only paths below the
  street, not streets, gives back the 915 pairs, the 27 m service way and the roundabout. It costs Wynyard Lane,
  which meets the station's passage at a shared node. To N: keep a street below where it shares a node with a way
  laid below, then measure.
- **The second pass of loose joins: off.** One in six or seven of its joins runs along or across a carriageway,
  nearly all at junctions. Its gain is not shown.
- **The model's three questions, answered on city8.** The Shrine's south steps are on the main piece, joined by the
  lines down the forecourt. The Town Hall passage is laid in the tunnel. La Trobe Street East's riding count
  had matched a crossing drawn twice.
- To N: bake city9, check it against city8, and send pictures of the corners before and after: places at random,
  Oxford Street, and two corners the guard keeps.

**M's round thirteen and bake23 on city8, received and checked** (3:20 pm). M built round twelve's four mends and ran
them on city8, two seeds in both cities (hand-over 3c640a5, code 7bf1f07, 236 tests).
- I checked: the reviewer's write check passes all four writes; the tests pass from an archive; the network written
  into is N's city8, byte for byte; Melbourne's counts with no link are the reader's 18 and the two withdrawn second
  counts.
- **Melbourne's figure is 1.5** (seeds 1.479 and 1.500, mean 1.4895), and Sydney's 0.7 (0.7195). It moves only a few
  hundredths at a time, but which side of a margin it falls on turns on single counts:
  - City Square's steps enter the fit for the first time, at ×5.5 their count, and lower the mean by 0.049; without
    them 1.6 would stand.
  - Grattan Street's path, back in the fit, raises it by 0.018.
  Since bake20 Melbourne has read 1.5, 1.6 and 1.5. The figure the model can support is "about one and a half", the
  wording Viveka drafted. That goes to her with the sentence sheet.
- **The fade-in mended Craigend Road and Arden's steps, but 37 labels still turn on the seed.** They are links near a
  count whose pull lies inside the band. M's candidate ties a link by counts at full pull alone; it makes no label
  differ and moves no volume. Waiting on the review.
- **Two loads on city8 look wrong.** A 6 m tunnel link at Flinders Street station's Swanston Street corner carries
  51,164 walks a weekday. City Square's steps carry 10,468 against 1,901 counted. Both follow the passages laid below
  the street. To the reviewer: trace those walks. To N: is the link on a station's paid side, and did a join of city8's
  lay it? If it is the paid side, item d of 3:56 am comes back.
- **The Metro Tunnel measure.** Leaving out every fit site within 400 m of the five stations' entrances takes 63 of
  136 sites, 12 of the 13 busiest, and brings the figure to 1.1. That cannot tell missing stations from the CBD's core:
  before the Big Switch, the riders now at Town Hall and State Library walked from Flinders Street and Melbourne
  Central, which the model has. To M: leave out only the sites near Parkville, Arden and Anzac, the new catchments.
- Decided:
  - The 14 riding counts on crossings whose nearest crossing is walked lose their links, as La Trobe Street East did.
    They were out of the fit already.
  - Count lines do not take the lines down pedestrian areas, so four of the 18 stay out: a middle line is drawn
    where the area's shape puts it.
  - To C: check the Southern Cross Bridge riding count's record, which says crossing though its name says path.
- Round thirteen is to the reviewer. M's branch is not merged yet.

**M's round thirteen reviewed: the loads near Flinders Street are one fault** (4:05 pm). The reviewer's findings are in
review-m3/r13. I reran its look at the joins and the trip ends' joins, and got the same results.
- **The fault, in two halves.** The model joins a trip-end cell to the six nearest nodes in plan, whatever their
  level. On city8 the station passages joined the main piece, so the cell at Flinders Street's corner (mass 64,108) now
  joins the platform stairs and a level −1 passage. City Square's cell joins the foot of Town Hall's escalators at
  level −3. Their walks leave by the joins that city8's rule laid from a passage to an entrance:
  - at Flinders Street, 62,055 walks a weekday on a 6 m passage. About 10,000 of them pass through the fare gates'
    line onto the paid side;
  - at City Square, 10,476 on the steps against 1,901 counted.
  Those joins also lack the tunnel flag, so the page would draw 48,692 people a weekday on a 32 m line that does not
  exist. Melbourne's 1.5 rests on the steps' error: without them the mean is 1.54, which keeps 1.6. The figure is not
  settled.
- To M: a trip end joins only nodes with a link not in a tunnel.
- To N: every join from a passage to an entrance carries the tunnel flag. No join is laid to a piece on a station's
  paid side as the map's fare gates draw it. These are the first steps of item d: the extract keeps the gates and their
  gate lines. Nothing paid is marked in the tiles. City9 is held and rebaked with these.
- **Labels and seeds.** The candidate rule is sound, but a count crossing its one line between seeds turns every link it
  ties at once. Decided: keep the fade, and read each count's pull from the mean of the two seeds' model under it,
  recorded with the pair as the figure is. Both written seeds then take the same pulls, and no label can differ between
  them.
- **The order of runs could leave words and figure apart.** For example, seed 1 written with `--parameters` writes
  words on its own figure. Decided: seed 1 with `--parameters` only fits; only seed 2's run judges the figure; every
  write takes its words from the kept figure; the pair is matched by network, city and the code's commit.
- Eight of the reviewer's 64 mutants survive, to be caught by tests. A kept section whose way is found but has no link
  within 2 m is to stop the run. The fade's two sizes go into parameters.json.
- **The Metro Tunnel measure cannot tell missing stations from the core.** 48 of the 50 sites it left out by Town Hall
  and State Library lie within 500 m of Flinders Street or Melbourne Central. There the model's shortfall does not
  grow toward the tunnel's entrances. By Parkville and Arden, with no old station near, the model lays a median of 0.37
  of the count. M is measuring the fit without those 13 sites.
- Bake24 runs on the corrected city9 with round fourteen's code.

**Round fourteen received; city9 rebaking with its two mends** (4:35 pm).
- M built the five mends (code a231e23 to 7cde91d, hand-over 0aada15, 247 tests). On city8, the rule that trip ends
  join the street changes 44 of Melbourne's origins and 140 of Sydney's, at stations with passages below the street:
  Central, Wynyard, Chatswood, Strathfield, Redfern and others. Sydney had the fault too.
- **Parkville and Arden.** Leaving out only the 13 fit sites near Parkville and Arden (none near Anzac was in the fit)
  moves the figure on bake23's loads from 1.49 to 1.43, and leaves the other 123 sites' score as it was. Decided:
  a site within 400 m of an entrance of a station the model lacks stays out of the fit, under a rule naming the
  stations (Parkville, Arden, Anzac) in parameters.json. Town Hall and State Library are not named: their riders were
  at Flinders Street and Melbourne Central, which the model has.
- The pair's code is keyed by a digest of the model's code, which identifies what ran even from an archive.
- Round fourteen is with the reviewer.
- N's city9 (ab65d14, 358 tests) carries the corner rule and the two mends:
  - every join from a passage to an entrance has the tunnel flag;
  - no join goes to a piece on a station's paid side closed by the map's gates, which covers 35 of Sydney's stations
    and 6 of Melbourne's, Flinders Street and Southern Cross among them.
  I am rebaking it here from an archive.
- C found why the Southern Cross Bridge count read as a crossing: any line name containing "cross" was taken for a
  crossing (ef96940). The live map's adapter has the same rule, so the live counter's panel says crossing too. To C:
  mend the adapter's copy. That is a visible change, to be told to Viveka before it is deployed.

**C's mend merged; M's rule for stations it lacks built** (4:44 pm).
- C mended the adapter's copy (d5d3761). Merged into the plan branch at 2c0cebd, with the table's mend; the tests pass.
  On the live map, the Southern Cross Bridge counter's "On" row changes from crossing to path, and so does its
  sentence when the line is counted. It goes out with the next deploy, after I tell Viveka.
- M merged C's table (06568be). It built the rule (352158e, 2af88df): parameters.json names Parkville, Arden and Anzac,
  with their entrances and a 400 m reach. A site that near is held out of the fit and the knots, scored as its own
  test, and still corrects the week, since its count is an observation. 252 tests. The rule and the merge are added
  to round fourteen's review.

**Round fourteen reviewed: the joins' mend falls short; city10 to come** (5:00 pm). The reviewer's findings are in
review-m3/r14. I reran the joins in Melbourne, the order of runs and the digest, and got the same results.
- **The trip-end mend cures neither load.** It reads the tunnel flag, and links the bake laid below the street carry
  none: Town Hall's 2 to 3 m connectors at the foot of its escalators, and city8's joins from a passage to an entrance.
  Their nodes pass as the street's. There is a second cause at Flinders Street: the model adds each stop's alightings to
  its cell, so the station's 63,679 riders start at the corner cell's nearest nodes. One of those is the buried end of
  the 32 m join, which still carries 72,147 a weekday at bake23's scale. City Square's steps still carry their ×5.5.
- To M (round fifteen):
  - a stop's riders start their walks about a centre at the stop's own joins: a station's marks, a tram or bus stop's
    join;
  - a station's marks, which are entrances, keep their joins at any level. The mend had dropped Edmondson Park's and
    Mount Kuring-gai's;
  - a camera is held out whole if any of its lines is within the reach;
  - tests for the eleven surviving mutants.
- To N: the tunnel flag says a link is below the street. Every walking link with both ends below carries it, whether
  mapped or laid by the bake. Steps and lifts up to the street carry none. Measured first, then baked as city10.
  City9 is kept to compare against. Bake24 runs on city10.
- **The order of runs holds in ten of twelve orders.** It fails two ways, both through inputs the code's digest does not
  see. Decided:
  - the pair's key reads the code as syntax without comments or docstrings, plus the compiled sums, the tiles' reader,
    the city's frame, the count files and parameters.json's settings;
  - a pair is closed once written;
  - seed 2 records the figure and pulls together or not at all.
- **The rule for stations the model lacks is sound.** Its 38 entrances are all within 1 m of a mapped or timetabled one.
  Holding a site out touches only the fit, the knots and the tests. The 25 held-out walking counts still correct the
  week, putting back about 0.9 million walks a weekday where the model has no station.
- The Southern Cross Bridge's riding count stays out of the fit (it is matched in part to a street) and changes nothing
  there.

**City9 reproduced; the joins on it** (5:36 pm). Rebaked here from an archive of ab65d14, city9 matches N's byte for byte
in both cities (Sydney 023a29b8b1, Melbourne de3925762c). I ran round fourteen's joins on Melbourne's city9:
- the Flinders Street corner cell no longer reaches the 32 m join;
- City Square's cell still joins six nodes below, by 2 to 3 m connectors the bake laid with no flag;
- 24 origins (mass 95,290) still join such nodes, against 25 on city8.
City10's flags are what is left to do. One of the corner cell's joins is on a corridor of the paid side, which still
reaches the main piece. N is to measure, for each gated station, which links join its paid side to the rest of the
network, toward item d.

**Round fifteen received** (6:10 pm). M built the six mends (6205609 to 0437907, hand-over d161563, 268 tests).
- With a stop's riders starting at the stop, the 32 m join at Flinders Street falls from 72,147 walks a weekday to 964
  at bake23's scale, and the link through the fare gate from 33,781 to 3,000 at scale one.
- A station's marks keep their joins. Against bake23's code, only tram and bus stops change their joins: Melbourne's
  RMIT tram stop and two others, and 29 of Sydney's.
- Decided: a sensor's lines are held out together only within 100 m of a held line. Sensor 10720 counted 1.5 km away
  in the same month, which is another site.
- Round fifteen is with the reviewer. N is baking city10.

**City10 received** (6:43 pm). N baked it from c3da257, with hand-over 452a26e.
- Only the tunnel flag changes from city9: 597 links newly flagged in Sydney (6.05 km) and 331 in Melbourne (3.93 km).
  Nothing is cut, closed or longer.
- Nodes where a flagged link meets only unflagged laid links fall from 898 to 185 in Sydney and from 357 to 64 in
  Melbourne. What remains is tunnel mouths, and joins from below up to the street.
- At City Square, five connectors are flagged. At Flinders Street's corner, the 32 m join is gone, and the 6 m tunnel
  link lies on a piece of the paid side, apart from the main piece.
- I am rebaking city10 from an archive. Bake24 runs on it if it matches.
- City11, written and measured but baked after bake24:
  - covered ways under a bridge are at the street and lose the flag;
  - the passages through buildings at the street carry the flag from their tag. About 15 km of them in Sydney are
    read by the model as below. N is to measure them and propose either clearing that flag or a mark of their own.
- **Item d, measured:**
  - in Sydney, 19 of 35 gated stations' paid sides reach the street without a gate, mostly by joins of 1 to 10 m the
    bake laid;
  - a shortest walk crosses a closed paid side at West Ryde (50 m shorter), Southern Cross and Flinders Street.
  The reviewer counts such walks on bake24.

**Round fifteen reviewed** (6:55 pm). The reviewer's findings are in review-m3/r15. I reran the order of runs and the doors
at Flinders Street, and got the same results.
- **The mends hold.**
  - At the fault, the 32 m join falls to 379 walks a weekday at scale one. None of Flinders Street's 14 joins is inside
    the paid side.
  - The key stands on every change that cannot move a result, and moves on every input it lists.
  - Round fourteen's two ways round the order of runs are shut.
- **A stop's people now leave by its doors twice.** They leave once on their walk from the train, and again for their
  walks about a centre: 70% more at Flinders Street's doors. Counts there say it overshoots: Flinders Lane at Degraves
  Street, 6,111 counted, now 26,131 in the model. Decided: a stop's people present are placed where their walks from
  the stop end, in the same shares, and start their walks about a centre there. Measured against round fifteen on
  bake23's knots before bake24.
- **People present counts a commuter twice,** as an alighting and as a job. It is the model's long-standing definition,
  and the figure keeps it. M is to measure what share of people set down in the centre go to work, and what the figure
  would read if they counted once, so that "a person" in the sentence is understood.
- **The key still misses some inputs.** It misses the joins rule's flag (a pair was judged across a change in it), files
  in .geo, and the environment. It is also read late in a run. Decided: the joins rule goes into the key and is on by
  default; the key is read first; every file the run reads is keyed by its content, with the versions of Python,
  NumPy, SciPy and the compiler.
- The sensors' rule holds 14 walking sites, not 13. Six mutants survive, to be caught by tests.
- Round sixteen is with M. Bake24 runs on city10 after it.

**City10 confirmed** (7:21 pm). Rebaked here from an archive of c3da257, city10 matches N's byte for byte in both cities
(Sydney 1883280511, Melbourne ccf3fb00d6). With round fourteen's joins on Melbourne's city10:
- City Square's cell joins street nodes 24 to 35 m off, as it did on city7;
- origins joined at a node where a tunnel link meets only laid links fall from mass 95,290 on city9 to 6,976.
Bake24 runs on city10 with round sixteen's code, unless round sixteen's measure finds the fit worse. N's branch is
merged up to city10's hand-over (452a26e) at 4317572, and the bake's 362 tests pass. City11 follows bake24.

**Round sixteen to the reviewer; city11's rules** (7:55 pm).
- M's round sixteen (8d25daa, 10fb124, 9c4337a) is with the reviewer. M is measuring the placing of a stop's people
  before bake24.
- **City11, written but not baked.**
  - A covered way takes the tunnel flag only where half or more of it lies inside buildings' outlines (d691a12). In
    the state, 47 of Sydney's covered ways and 50 of Melbourne's move to the street.
  - Passages through buildings at the street carry the flag from their tag: 470 links in Sydney, 112 in Melbourne. R's
    drawing hides their walkers, and their panel says "in a tunnel". Decided on N's proposal: they lose the flag, and a
    spare bit of the tiles means "covered at the street". It goes on them and on every covered or indoor way at the
    street.
  - Nothing reads the bit yet, so no new words reach a visitor. The passages' walkers are drawn as at the street. A use
    of the bit goes to Viveka first.

**Round sixteen reviewed; bake24 running** (8:21 pm). The reviewer's findings are in review-m3/r16, and nothing in them
holds bake24. I reran the placing's shares in Melbourne and got the same result.
- **A stop's people are placed exactly where its walks from the stop end,** to a few parts in a hundred million, and
  none is placed twice or lost.
  - At Flinders Street's doors, the walks about a centre fall by three quarters. The station's riders now spread over
    861 cells, a mean 626 m away.
  - The overshoot at the doors' counts is gone: Flinders Lane at Degraves Street now reads 15,154 against 6,111
    counted, after 26,131.
  - The fit's score is level with bake23's at its knots. Over every site it is a little worse: 40 sites are over five
    times their count, against 35.
- **The key** is read first and holds the joins rule, every file of .geo the run reads, and the environment. A traced
  run opened no file outside it. Round seventeen's small mends:
  - key only the VISTA files read, so a .DS_Store does not refuse a rerun;
  - Sydney's key adds Melbourne's counts, which it reads for scooters;
  - seven more mutants, to be caught by tests.
- **Commuters counted twice.** In VISTA, 47.8% of the people set down in the City of Melbourne on a weekday go to work,
  so 16.6% of the people present are commuters counted twice. Counted once, the rate would read 1.76, not 1.46. "A
  person" in the sentence is anyone present: a job, a person set down, or a shop's visit. That goes to Viveka with
  the sentence sheet and bake24's figure.
- Bake24 began at 8:17 pm from an archive of 9c4337a, on city10.

**Round 23 of the network, checked** (10 December 2026, 11:29 pm). N committed city11's last two rules (354e14c, hand-over
c987583) and measured them on the state, tile by tile against city10; nothing is baked. A building's passage at the street
loses the tunnel flag, which now says only that a link is below the street, and byte 2's bit 6 says "covered at the street"
on every link without the flag of a way under a building or a roof. I read the diff against the hand-over and reran the
tests from an archive of 354e14c: 373 bake tests and the page's 24 movement tests pass.

- The flag is cleared on 672 links (14.81 km) in Sydney and 252 (5.74 km) in Melbourne, and no link gains it. Of them, 125
  and 100 are the network's own lines along passages' service ways, which round 22 had missed.
- The bit is on 4,859 links (84.24 km) and 3,389 (61.52 km), never with the flag.
- 255 and 68 more nodes can take a trip end; no node is left where a passage meets only flagged links.
- No counted site's nearest link changes.
- **Decided: a passage tagged level 1 or over loses the flag too** (23 links in Sydney, 7 in Melbourne), as N built it. It
  lies above the street, and the flag means below it. Such a passage takes the bit as well, as do 12.7 km of covered and
  indoor ways the map puts on an upper floor in Sydney, 5.3 km in Melbourne. The tile holds no level, so "covered at the
  street" reads loosely there; the bit's first reader decides whether it needs one, and that use goes to Viveka first.
- **Owed with city11's bake:** the measure built each tile in a box 200 m about it, and 945 links in Sydney (981 in
  Melbourne) came out with ids city10 lacks, none of them a passage, flagged or covered. N compares the whole bake with
  city10 by id and traces any that still differ.
- City11 bakes after bake24.

**Bake24, checked** (10 December 2026, 11:53 pm). M wrote round sixteen (9c4337a) on city10, both seeds afresh in both cities (hand-over e8bdb7a). I reran check_write on all four writes and they pass.
- **The figures hold.** Melbourne's seeds find 1.585 and 1.588 walks a person, and the kept 1.6 stays (bake23 wrote 1.5).
  Sydney's find 0.782 and 0.772, and 0.7 stays, 0.006 inside the kept rule's band.
- The seeds tie the same links in both cities and both modes.
- **Flinders Street's corner and City Square are mended.** On city10 the tunnel link at the station's Swanston Street
  corner carries nothing (51,164 on bake23), and City Square's steps carry only their count. But Flinders St (South),
  counted at 11,514, falls from 12,423 to 4,649. The station's 12 doors carry 124,047 walks to trains a weekday, 42,375 of
  them at a node about 80 m north of the station across Flinders Street. The reviewer is to place each door on the map.
- **Commuters counted twice** are 16.7% of the people present. Counted once, Melbourne's rate would read 1.90 rather than
  1.585. This goes to Viveka with the sentence sheet.
- **A breach of the contract, never merged.** Since round fourteen (352158e) the model's branch writes
  `model.stationsMissing.melbourne` as an assumed value that is not null. validate.ts refuses it, and the page's
  `parameters()` would throw, so the walking and riding layers would fail to start. The plan branch's and `sydney`'s
  parameters files validate. **Decided:** M mends it as proposed, with the value null and the stations and reach as the
  fallback. Every run now validates the parameters.json it writes and fails on a breach, and my checks of a write
  include it.
- **Decided: a scale within 10% of its bound stands at it** (BOUND_EPS = log 1.1; it was a millionth in logs). Bake24 wrote
  Melbourne's riding fitted because recreation lay 0.1% inside four times its laid level. Work lay just inside a quarter
  too (×0.252 and ×0.262), and recreation ×3.996 and ×3.930. The two seeds differ by up to 4.7% in a scale that near its
  bound, so a narrower margin lets the seed choose the form. The laid model also does better at the 82 sites held out of
  riding's fit (rms log 1.196 against 1.329). Under the margin Melbourne's riding stands as laid, at 1.41 times the
  survey's kilometres rather than 2.36, as on bake23. M lists every fitted scale's distance from its bound first, and
  stops if the margin would stop any other form.
- The branch carries the next bake's parameters.json once mended; bake23's stays in M's notes.
- Round eighteen is those two mends. Bake25 is rounds seventeen and eighteen on city11, after city11 is merged and the
  reviewer's findings on bake24 are in. N began baking city11 at the end of bake24. The reviewer has round seventeen and
  bake24 (review-m3/r17), with the doors, the paid sides' through walks (item d) and the margin to judge.

**Round eighteen of the model, checked** (11 December 2026, 12:17 am). M made both mends (e7a2529, 81c65ad, 0b47c98, tests
fab7de1, hand-over 5d651f8). `model.stationsMissing.melbourne` is now null with its stations and reach as the fallback. A
run checks parameters.json by the contract's rules, copied into Python as `params.breaches`, before it starts and before
it writes, and stops on a breach. A city's first figure waits as a pending value until its second seed judges it. A scale
within a tenth of its bound stands at it. M listed every fitted scale on bake24 first: the margin changes only
Melbourne's riding, which stands as laid. I reran the 294 tests from an archive of 5d651f8 and they pass; validate.ts
finds its parameters.json good. The reviewer has it after bake24 (review-m3/r18), first to find any input on which the
Python copy and checkParameters disagree.

**The review of round seventeen, bake24 and round eighteen, decided** (11 December 2026, 12:34 am). The findings are in
review-m3/r17/findings-round17.txt and r18/findings-round18.txt.

- **A third of Flinders Street's riders start at Town Hall Station's entrance.** The model joins a train station at up to
  twelve nodes marked as any station's within 400 m (`loads.stop_joins`), not at the doors the bake lists for that station
  in stations.json. The model has none of the Metro Tunnel's stations, so Town Hall's Swanston Street entrance, 77 m north
  of the station across Flinders Street, takes 42,266 walks a weekday (33.5%), and Federation Square's entrance 4.7%. Each
  door is free to start from, so the main entrance under the clocks carries none: every destination is nearer some other
  door. The Elizabeth Street end has no door at all, though its subway's gates count 10,734 a weekday. 83% of the riders
  begin north of Flinders Street without crossing it, so Flinders St (South), the station's own footpath, has 74 of them
  against 11,514 counted. The station's patronage is from 2024–25, before the tunnel opened, so its riders used its own
  doors. I confirmed the rule in the code and that the model has no Town Hall Station.
  **Decided:** a station's riders leave by its own doors, the nodes stations.json lists for it. The 400 m rule stays only
  for a station with no entry, named in the report. A door is not free: a rider pays for the walk from the platforms to
  it. M proposes how, and measures the split on bake24's loads against the counts at the doors before anything is baked.
  N lists Flinders Street's doors against the 22 entrances they come from, and says why the Elizabeth Street end has none.
- **Walks that are not a station's riders cross gated paid sides (item d).** Parramatta's paid side carries 8,367 a
  weekday, 7,670 of them bus riders; Blacktown's 5,268; Flinders Street's Elizabeth Street Subway 4,608, while the public
  walkway beside it has 108 of its 15,785 counted; West Ryde's concourse 2,329; Southern Cross's 1,357. Wynyard's carries
  2,053 of Circular Quay's riders.
  **Decided:** no routed walk crosses a paid side. Riders begin and end at doors outside the gates, so nobody needs those
  links. N proposes how the tile marks a paid side's links, for closed and open stations alike, and measures it on city11.
  M's walking graph then leaves the marked links out. This is a change to the contract, so it is recorded here when made.
- **Bake24's numbers reproduce:** the figures, the kept rule's verdicts, the tied counts and the commuters' 16.7% (good to
  about 0.6 points on VISTA's 813 records).
- **The bound's tenth holds.** It stops only Melbourne's riding, on both seeds; from 5% up the seeds agree, and at 1% they
  split. Running round eighteen's fit stage on bake24's loads changes nothing else.
- **Round seventeen's key is sound.** Two of 22 mutants survive (V7, E5); M adds tests for them.
- **Round eighteen's Python copy of checkParameters disagrees with it on 31 of 70 odd inputs**, none of them in the file:
  NaN and Infinity, a byte-order mark, weather as an object, shares as strings. **Decided:** the run checks a parameters
  file with the contract's own validate.ts. It writes to a temporary file with NaN refused, has validate.ts read it, and
  only then puts it in place. One checker, so the two can't drift apart.
- Bake25 waits for these mends. City11 is still baking; the paid sides' mark will make a twelfth network, and bake25 runs
  on it.

**Round nineteen of the model, checked; the door's price decided** (11 December 2026, 1:29 am). M built a station's own
doors (f849db3, mended in 849b600), the parameters file checked by validate.ts itself (e8c6536), and tests for round
seventeen's survivors (caf6ec1), with hand-over 2843683. I reran the 302 tests from an archive and they pass. The bake's
32-bit node keys collide: 1,688 of Melbourne's and 657 of Sydney's each name two nodes, a median 28 km apart. A key
naming several nodes now names the one nearest the station; without that, four stations had a stray door 11 to 62 km off.
On city10 every rail stop but Caroline Springs, which has no entrances, has its own doors.

M measured four ways of joining on bake24's loads: as run, own doors free, and own doors priced from the station's point
(C1) or from the platforms' middle (C2). **Decided: C2.** Each door costs the straight line from the platforms' middle
times the detour ratio, 1.15. The platforms' middle comes from PTV's timetable in Melbourne and the map's stop positions
in Sydney. At Flinders Street the main entrance under the clocks takes 31% of the riders, and Town Hall's entrance and
Federation Square's none. With bake24's other walks the riders come to:

| site | counted | C2 |
|---|---:|---:|
| Flinders La-Swanston St (West) | 34,986 | 40,552 |
| Flinders Ln-Degraves St (Crossing) | 6,111 | 6,415 |
| Elizabeth St-Flinders St (East) | 27,067 | 19,324 |
| walks beginning at the underpass's doors, against its gates | 10,734 | 10,041 |

Two misses are recorded, not tuned. Flinders St (South), the station's front, stays at about 50 of 11,514 under every
price, because a rider leaves by the door nearest their destination. Where each platform's stairs come up might make
it, and that waits for the paid sides' mark. And the split is sensitive: C1 and C2 differ by 21 m at Flinders Street and
move 20% of its walks, so the report gives each station's split, for later bakes to be compared against.

**City11 handed over** (9b63c75, Sydney 56e2861ddf, Melbourne b38f12ed80). It changes exactly the links round 23
measured. Every link has its twin by id across the whole bake, no other field moves, and no counted site's nearest link
changes. The 945 and 981 unmatched links were the measure's boxes. I am rebaking it here from an archive of 354e14c.

**The paid sides' mark decided; C2 built** (11 December 2026, 2:10 am).

N's round 25 (hand-over bed9fc6) measured the paid sides on city11's state. A closed station's paid side is found by
flooding from its platforms along the map's walked ways until a gate or the street. Where the flood reaches the street,
the map's gates leave the station open, and its paid side is the platform's own walked ways alone. Sydney marks 2,228
links (18.25 km) at 132 stations: 33 closed, 94 on the platform alone. Melbourne marks 708 links (6.21 km) at 63
stations: 5 closed, 51 on the platform alone. Of the 19 Sydney stations the reviewer found open, 17 are closed, among
them Parramatta, Bondi Junction and Green Square by the map's gates. The bake has no highway=corridor, elevator or
platform class (508 corridors near Sydney's platforms, 803 near Melbourne's), so at those three the platforms' ways stop
short of the gates. Flinders Street is closed by its gates (92 links), the Elizabeth Street Subway among them. Its 11
doors in stations.json include the main entrance and both Elizabeth Street doors, which the old 400 m rule had ranked
14th and 15th and left out.

**Decided, the contract's amendment:**

> *Inside a station's fare gates* (11 December 2026). Bit 7 of a link's byte 2 says the link lies on a train station's
> paid side: behind its fare gates where the map's gates close it, else on its platform's own walked ways. A routed walk
> crosses no such link. Riding links never carry it. A reader that ignores it sees a walking link as before.

A platform is a paid area by the fare rules in both cities, even where no gate stands, so the platform alone is the least
the paid side can be. Light rail is left out, and byte 7 stays spare. A station's door that only marked links meet, or
that the mark cuts off from the rest of the network, moves to the nearest node outside the mark on the main network (22
in Sydney and 2 in Melbourne are cut off). If a door has nowhere to go within 150 m, it is dropped where the station keeps
another door. A stop's or wharf's door never takes a marked node. Before baking, N checks the eight largest detours at
open stations against the map and the aerial: Watsonia +417 m, Eastwood, Ringwood East, Town Hall (Melbourne), Olympic
Park, Redfern, Oakleigh and South Yarra. A marked platform way that is really a public way across the line must stay
unmarked. Then N bakes **city12**, city11 with the mark, and compares it with city11 by id. The missing corridors are
recorded as a gap, to be measured later; malls are mapped with them too.

M built C2 (98b1cdd, tests 1671b34, hand-over ca324ca): each door costs the straight line from the platforms' middle times
1.15, and the report gives each station's split. On bake24's inputs it reproduces the measure's split at all six stations.
I reran the 310 tests from an archive and they pass. M's item 5, leaving marked links out of the walking graph, waits for
city12. Bake25 is rounds seventeen to nineteen with item 5, on city12.

City11 rebaked here from an archive of 354e14c matches N's byte for byte in both cities (Sydney 56e2861ddf,
Melbourne b38f12ed80), and is merged at d28c007.

**City12 and item 5, checked** (11 December 2026, 3:24 am). N baked city12, city11 with the paid sides' mark (code 6d08238,
hand-over 6d63a6a: Sydney db77a01c7a, Melbourne 5c488cf714).
- Bit 7 is on 2,235 links (18.30 km) at 128 stations in Sydney, and 706 (6.17 km) at 56 in Melbourne. It is never on a
  riding link.
- Against city11 by id: no link is added or lost, and no field moves but the bit, the node marks of the moved doors, and
  29 short links (117 m) that city11 had opened to riders walking their bicycles across a paid side.
- **The eight detours checked on the map and the aerial.** Two are public ways across the line drawn through a
  platform's outline: Watsonia's footbridge and Eastwood's underpass. The same search found two more, at Denistone and
  Merrylands. The seed rule is tightened: on a platform at the street, a way that crosses a ground track is not the
  platform's own. The other six detours are walks along a platform between two doors.
- **The doors.** 36 station nodes at 25 Sydney stations were cut off; 35 moved, walking 4 to 83 m, and Medlow Bath's one
  stray node was dropped. In Melbourne four moved. No listed node is left cut off.
- Central's Platforms 24 & 25, under the Chalmers Street light rail stop, are a train platform and are marked.

I reran the bake's 384 tests and the page's 24 from an archive of 6d08238; they pass. City12 rebaked here from that
archive matches N's byte for byte in both cities, and is merged.

M built item 5 (4f48959, tests fe9bdd0, hand-over 83d9190). The walking graph leaves out every link with the bit, for
every walk. Its main piece and places apart are found without those links, so trip ends join no node only marked links
meet and no piece they cut off. The model's push gaps open no marked link. A station door left inside is named in the
report and left out. I reran the 318 tests from an archive and they pass, and validate.ts finds the parameters file good.
Bake25, rounds seventeen to nineteen and item 5 on city12, starts once city12 is confirmed here.

**Bake25, checked** (11 December 2026, 7:38 am). M wrote rounds seventeen to nineteen, C2 and item 5 on city12, both seeds
afresh in both cities (hand-over e23c2fc). I reran the review's check and validate.ts on the four writes and on the four
parameters files the runs wrote, and the 318 tests from an archive of e23c2fc; all pass. The untouched network M wrote into
matches N's city12 and mine, and the fit's folder is as it found it.
- **Melbourne keeps 1.6.** Its seeds find 1.558 and 1.560 walks a person, inside the kept rule's band.
- **Sydney's figure moves to 0.8.** Its seeds find 0.819 and 0.827, and the mean, 0.823, lies 0.040 beyond the band about
  the kept 0.7, so the rule writes 0.8. The sentence reads "eight short walks a day about a centre for every ten jobs".
  At the fit's sites the trains' riders fell by 11% and the centre's scale rose from 1.19 to 1.25. What moved the figure
  is not decomposed.
- **Sydney's clause turns on the seed.** The centre's scale is 1.2471 on seed 1 and 1.2610 on seed 2, either side of
  ×1.25, so seed 1's page lacks "it lays fewer where fewer are about" and seed 2's has it.
- **Melbourne's riding is written as laid** on both seeds, at 1.38 times the survey's kilometres (bake24 2.34).
- **The doors.** At all six stations measured the split among the doors is the C2 measure's within three points. At
  Flinders Street 31% of the riders' walks begin at the steps under the clocks, and 8,584 at the underpass's doors against
  10,734 counted at its gates. Flinders St (South) stays at about 50 riders against 11,514 counted.
- **The paid sides.** No walk or ride is laid on a marked link, and no door is left out. The 18,154 walks a weekday that
  crossed the five largest paid sides with the marks lifted go round them or choose nearer stops and places, and none is
  lost.
- **Parliament's Ulster Lane door**, priced at 233 m from the platforms' middle against Bourke Street's 75 m, takes none
  of the station's walks (38% on bake24), and the model at Collins Place (North) falls from 6,779 to 2,200 against 6,648
  counted.
- In Melbourne the commuters counted twice are 16.7% of the people present, as on city10.

Bake25 goes to the reviewer with round nineteen, C2 and item 5. The clause and Ulster Lane wait for its findings.

**The review of bake25, and round twenty** (11 December 2026, 8:03 am). The reviewer read round nineteen, C2, item 5 and
bake25 (M's fab7de1 to e23c2fc). The code does what it says. The parameters gate closes the gap round eighteen's review
found, and no walk or ride is laid inside a station's fare gates in any of the four written cities. The platforms'
middles are where the platforms are. Sydney's figure is 0.823, and the rule sends it to 0.8. I reran the reviewer's
measures of the figure, Gadigal and the doors' prices, and they give its numbers. Two findings change what bake25 wrote,
and two more are smaller.
- **No far door can win.** A door costs 1.15 times the straight line from the platforms' middle. A street's metre costs
  1.075 on average, so a door that lies beyond a nearer one, in line from the middle, never wins. Parliament's door at
  Collins and Spring Streets (the hand-over's "Ulster Lane") takes none of 49,414 walks, and Collins Place (North) falls
  to 2,200 against 6,648 counted. A single middle also makes a door above it nearly free, though the escalators stand at
  the platforms' ends. Melbourne Central's La Trobe Street doors take 29.5% of its walks, and La Trobe St (North) reads
  9,539 against 6,936 counted.
  **Decided:** a door costs the straight line from the nearest point of its station's platforms, since riders choose the
  carriage nearest their way out. The factor is 1.075, a street's average metre, so the walk inside a station is neither
  dearer nor cheaper than the street beside it. The platforms are the ones N's bake marks as the paid side, written into
  `stations.json` for each train station. A station without them is priced from its middle, as now. M measures the price
  on bake25's loads before it is baked. The reviewer's indication, at 1.15 from the nearest point: Parliament's far door
  13.8%, Melbourne Central's La Trobe Street doors 12.8%.
- **Gadigal's doors.** The bake's `stations.json` gives Gadigal seven entrances that the map gives Town Hall and Museum,
  and 54% of Gadigal's 35,972 walks a weekday begin at them. No other station in either city has a door nearer another
  station's platforms than its own. **Decided:** N mends the list. A station's doors are the entrances of its own stop
  area, and a door is on two stations' lists only where the map gives it to both.
- **Sydney's clause.** "It lays fewer where fewer are about" is decided on the written seed's own centre scale: 1.2471 on
  seed 1, under the line at 1.25, and 1.2610 on seed 2. **Decided:** the clause is judged on the two seeds' mean scale,
  as the figure is. On bake25 that is 1.254, and both pages carry it.
- **Doors on fragments.** Five stations have listed doors on pieces cut off from the network: Box Hill, Dandenong,
  Flemington Racecourse, Hurstville and Banksia. Box Hill has no other door, so its walks begin at three ordinary nodes
  beside it, and the report neither names it nor labels its split for what it is. **Decided:** M names such stations in
  the report. N finds why each door is cut off and joins it where the map has the way. Box Hill's lies inside the
  shopping centre, where the bake has no corridors.
- **For N to look at, not mend:** entrances of a station's own stop area with no door near them. They are Wynyard's three
  MetCentre entrances, Southern Cross's two on the Bourke Street Footbridge, Melbourne Central's Swanston Street entrance
  and Parramatta's Westfield Mall exit.
- **Southern Cross's Docklands Stadium door** keeps a quarter of the station's walks under every price tried. The model
  at the Southern Cross Bridge path, 30 m from it, reads 37,276 against 17,033 counted. M measures where those walks go.
- Left as they are: one Sydney cell whose only join is a scrap the marks cut off a fragment, from which nothing can be
  laid; and a parameters leaf with no `src` key at all, which the contract passes unseen (the contract's to mend later).

Next: N's city13, with the doors' list mended and the platforms in `stations.json`; M's round twenty, with the price, the
clause, the stations on fragments named, and the two measures. Bake26 is round twenty on city13, once city13 is
confirmed here.

**City13 and round twenty, and city14 decided** (11 December 2026, 9:50 am).

N baked city13 (code 35bdacb, hand-over ba5c632: Sydney d7dee65e03, Melbourne 26c93b1079). I reran its 401 tests from an
archive, and they pass.
- **The doors.** A station's doors are the entrances of its own stop area. Gadigal keeps its own two and loses the seven
  of Town Hall's and Museum's. The same rule takes one door each from Wynyard, Martin Place, Olympic Park and Westmead.
  Wynyard's and Martin Place's were the tunnels to Hunter Street, and Olympic Park's was one of Sydney Olympic Park
  Metro's. The map tags all three as entrances under construction for Metro West, so they are rightly gone. Westmead's
  was the light rail stop's. No node is on two stations' lists in either city.
- **The platforms.** Every train station's row in `stations.json` lists its platforms as lines in the bake's metres: 200
  stations in Sydney, 215 in Melbourne.
- **Doors on fragments.** Dandenong's and Flemington Racecourse's are joined along the map's parking aisles and
  driveways, which the bake did not walk. Box Hill's and Hurstville's stay cut off because the bake has no corridors, and
  Banksia's because the map lacks about 20 m of way.
- Against city12 by id, nothing moved beyond the doors, the joins and `stations.json`. The new joins are one link at
  Tempe and two runs in Melbourne, whose cuts renumber two links.

M built round twenty (365b2f3, 73cf59d, a0740e1, 16bcc47, and d0f44ac to read city13's platforms; hand-overs 6b37070,
d899c1c). I reran the 329 tests from an archive, and they pass.
- **The measure on bake25's loads**, with stand-in platforms from the map's stop areas:
  - Parliament's far door takes 21% of the station's walks, and Collins Place (North) rises from 2,200 to 5,038 against
    6,648 counted.
  - Melbourne Central's La Trobe Street doors fall from 29.5% to 11.5%. La Trobe St (North) goes from 9,539 to 4,503
    against 6,936.
  - Four of Flinders Street's five counts come nearer, and its underpass doors take 13,513 walks against 10,734 counted
    at the gates.
  - In Sydney three of five counts move by 1% or less. Druitt and Margaret Streets move 11% and 12% further from theirs.
- **Southern Cross's Docklands Stadium door** keeps 21.7%. 95% of its walks cross the Bourke Street Footbridge to the
  jobs within 500 m west, and the model's riders alone outnumber the 17,033 counted there. Recorded as a known miss, to
  measure later against the trams' share of those jobs.
- **A door inside a platform's outline costs nothing.** M keeps the area, as the decision words it. The edge would move a
  door's price by 7.4 m at most.

Checking city13's platforms against the stand-ins, M found three faults in what city13 lists:
- For an open platform it gives the walked ways on it, not its outline. Central's Elizabeth Street stairs then lie 43 m
  from a platform rather than 13 m.
- It lacks Flinders Street's Platform 14, 3.3 m from the door under the clocks.
- It lacks Martin Place's metro platform 3.

**Decided, city14:**
1. A platform's line is its outline, or its line where the map draws one, whether it is open or closed. Its walked ways
   stand in only where the map draws neither.
2. N finds why Platform 14 and Martin Place's metro platform 3 dropped out, mends the cause, and lists every train
   platform a station's stop area holds.
3. A station's doors also include its own stop area's entrances that S's list lacks, taken where the entrance's way meets
   the walking network. This covers Wynyard's three MetCentre entrances, Melbourne Central's Swanston Street entrance, and
   Martin Place's metro entrances at Hunter Street and on Castlereagh and Elizabeth Streets.
4. An entrance tagged as under construction, disused or proposed is no door, whoever's list it is on.
5. Museum's two doors nearer Gadigal's platforms stay with Museum, as the map gives them. Flemington Racecourse's join
   through a gate stands, as the bake reads any mapped way.

Bake26 is round twenty on city14, once city14 is confirmed here. City13 rebaked here from an archive of 35bdacb matches
N's byte for byte in both cities (Sydney d7dee65e03, Melbourne 26c93b1079), and is merged.

**City14, checked** (11 December 2026, 11:19 am). N baked city14 (code 84067c7 and a339d4f, hand-over 4a4ed05: Sydney
82dc5813c1, Melbourne 9524d42afd). I reran its 412 tests from an archive of a339d4f, and they pass.
- **The platforms are as the map draws them**, outlines or lines, open or closed. Every train or metro platform a
  station's own stop area holds is listed: 380 at 186 stations in Sydney, 299 at 127 in Melbourne.
  - Flinders Street's Platform 14 had been named for the Metro Tunnel's Town Hall, which S does not list. It now goes to
    Flinders Street, whose stop area holds it.
  - Martin Place's platform 3 had been given as the walked ways crossing it. It is now its outline.
  - Wynyard and Olympic Park lose the Metro West platforms that city13 had given them by name.
- **Doors added:** 20 at 11 stations in Sydney and five at two in Melbourne, each an entrance the map gives a station's
  own stop area and S's list lacked. They include Martin Place's metro entrances, Wynyard's MetCentre, Melbourne
  Central's Swanston Street and Southern Cross's two on the Bourke Street Footbridge. Only entrances the map makes a
  station's are added: lifts and bare doors are not.
- **Entrances not open** (under construction, disused, proposed or razed) are no doors. On S's lists that is only the
  three Metro West entrances that city13 had already dropped. Gadigal's two carry both the live tag and the construction
  one, and are read as open: Gadigal has been open since 2024.
- Against city13 by id, Sydney's tiles are the same byte for byte. In Melbourne, three link ends at Southern Cross's
  added footbridge door are newly marked as a station's; nothing else moved.

**Decided on N's questions:**
- North Sydney's "Greenwood Plaza" entrance, 245 m from its platforms and 211 m from Victoria Cross's, stays with North
  Sydney, whose stop area holds it. At that distance it will take few walks.
- Entrances on corridors alone (Parramatta's Westfield exit, Melbourne Central's Elizabeth Street and Shopping Centre,
  Parliament's Lonsdale St) stay out, with the corridors gap.
- Bare doors the map gives no entrance's role stay out.
- N says in its next hand-over whether each stop area that has no station on S's list lies beyond the bake's edge or is
  missing from that list. Those areas are Richmond, Cowan, Menangle, Menangle Park and Mount Victoria in Sydney, and
  Officer, Sunbury and West Tarneit in Melbourne. An open station inside the bake with no riders is a gap to mend.

City14 rebaked here from an archive of a339d4f matches N's byte for byte in both cities (Sydney 82dc5813c1, Melbourne
9524d42afd), and is merged. Of the stop areas with no listed station, seven lie beyond the bake's edge. West Tarneit,
open since 13 September 2026, lies inside it and is missing from S's Melbourne list, a gap for S to mend later. Bake26,
round twenty on city14, starts now.

**Bake26, checked** (11 December 2026, 3:23 pm). M baked round twenty (d899c1c) on city14, both seeds afresh in both
cities (hand-over 10f363a). I reran the review's write check on the four writes and validate.ts on each movement.json
and on the four parameters files the runs wrote, and all pass. In both cities city14-pristine matches N's city14 and my
own rebake byte for byte, and the fit's folders are left as they were. From an archive of 10f363a the 329 model tests,
187 bake tests and 23 page tests pass.
- **The figures.** Melbourne's seeds find 1.534 and 1.539 walks a person, and 1.6 is kept. Sydney's find 0.794 and
  0.782. Their mean, 0.788, lies just beyond the band about the branch's 0.7, so 0.8 is written, as on bake25. The
  clause is now judged on the seeds' mean centre scale: Sydney's is 1.2014, below ×1.25, so neither Sydney page says
  the model lays fewer where fewer are about. Melbourne's 2.6824 keeps the clause on both of its pages.
- **The doors.** At Flinders Street and Parliament each door's share is measure 2's to a tenth of a point. Melbourne
  Central's added Swanston Street entrance takes 13%, and La Trobe St (North) falls to 0.65 of its count. In Sydney the
  added doors move the splits more than the price does: Wynyard's MetCentre takes 15%, Kings Cross's Darlinghurst Road
  entrance 28%, and North Sydney's Greenwood Plaza 30%, far more than the few walks I expected of it.
- **Martin Place.** One entry holds both the trains and the metro, and every rider is priced from the nearest of all
  its platforms. So the metro's three entrances take 89% of its walks, and Elizabeth Street's exits 5% (59% on bake25).
  Elizabeth Street between King and Market Streets comes nearer its count (17,335 against 9,056, from 26,336), but for
  the wrong reason.
- Nothing is laid on a marked link, and no door is left out. Riding is bake25's in both cities. Commuters counted twice
  are 16.7% of Melbourne's people present; counted once, its rate would read 1.84.

**Decided on M's questions:**
1. Sydney's figure is 0.8, and its pages lose the clause. M brings bake26's parameters.json to its branch with round
   twenty-one, so that 0.8 is kept. Sydney's line on the sentence sheet changes, and it goes to Viveka before any deploy.
2. A rider is priced from the platforms of the line it rides. Where one entry holds more than one feed, M splits its
   walks by feed and prices each from that feed's platforms. Where the platforms cannot be told apart, M prices from all
   of them, as now. N says whether the map marks each listed platform's line, and if so writes it into stations.json.
   M first measures the rule on bake26's loads, with Martin Place's platforms marked by hand, at every entry that holds
   two feeds.
3. Greenwood Plaza stays with North Sydney. The plaza stands over the station's concourse and is a real way in from
   Miller Street, and its share of walks from the office side is plausible.

Round twenty and bake26 go to the reviewer now.

**The two-feed rule, measured** (11 December 2026, 3:47 pm). N read the map (bda6c11, 06dec68), and M measured the rule on
bake26's loads (d554345); nothing is built.
- **The map ties every platform to its feeds.** There are 21 stations S gives two feeds: six in Sydney (trains and
  metro) and fifteen in Melbourne (V/Line and Metro). N tied each of their 111 platform lines to a feed. In Sydney the
  stop positions numbered as each platform decide it; in Melbourne mostly the route relations do. Chatswood's two
  islands each serve both feeds, as do all the platforms at five of Melbourne's stations.
- **Melbourne's riders split by feed, and Sydney's do not.** Victoria's train counts give each train's mode. Transport
  for NSW counts a shared station's gates once, and no open source splits them. The ROAM file gives loads in bands of
  twenty, too coarse to tell.
- **Martin Place.** Even priced all from the trains' platforms, the doors nearer the metro's still take 69% of the
  walks, against 93% on bake26. The metro's three entrances alone take half, against 89%. Elizabeth Street between King
  and Market Streets, counted at 9,056, then carries 25,020 rather than 17,335; Martin Place between Castlereagh and
  Pitt Streets, counted at 62,960, carries 30,800 rather than 27,297. Elizabeth Street's count on bake26 came nearer
  for a reason the rule does not undo: those doors lie nearer where people go.
- **Elsewhere the rule moves little.** At Central, Epping, Sydenham and Bankstown, bake26 already prices every door as
  the trains' riders would be priced, and no count lies near the last three. In Melbourne no door moves more than ten
  points, and the count at Southern Cross Station goes further from its 16,771, from 20,051 to 22,229.

Decided: the rule waits. Every entry stays priced from all its platforms. Sydney's split would be an assumption, and the
counts favour neither end of it. It comes back when a source splits a shared station's riders by line. That could be
the Opal journeys Transport for NSW assigns to services, or gate counts by gate line. N's ties stay in its hand-over
for then, and nothing is written into stations.json. M's round twenty-one is bake26's parameters.json, brought to its
branch after the review.

Sydney's commuters: no open source gives the purpose of trips into the City of Sydney. Borrowing Melbourne's share,
20% of the people present would be counted twice, and Sydney's figure would read 0.99 counted once rather than 0.79.

**Round twenty and bake26, reviewed** (11 December 2026, 4:02 pm). The reviewer's findings are in
review-m3/r22/findings-round20.txt. I reran its split, price and clause measures, and they match line for line.
- **The price is built as decided.** All 1,405 doors measure from city14's platforms what the model and both seeds'
  reports say, to the hundredth of a metre, and five placed by hand from the map agree. Sydney's pages follow from 1.2014
  and 0.8, and the lists of stations on fragments, from their middle and from their point are complete.
- **The doors that take nothing do so by rule.** A door whose every way to the street passes another of the station's
  doors cannot win a walk beyond it. A door added on a concourse takes next to nothing, as Southern Cross's three do.
- **The two-feed measure is confirmed,** and it reaches further. At Central the Eastern Suburbs line calls at Platforms
  24 and 25 alone, so the same mispricing happens inside one feed. When the rule comes back it goes by line, not by
  feed: S writes each entry's riders by line with the platforms each line calls at, N writes each platform's number, and
  M matches them.
- **Domestic Airport's car park doors take 65%** of the station's walks, so about 10,800 a weekday come up in the car
  park and cross it. Nobody has checked how riders really leave.
- **Box Hill's fall-back to the nearest nodes** is labelled only in the report and the log. Its one door is off the main
  piece, under the shopping centre, with the corridors gap.
- **Three words of the sentence are still each seed's own:** the kilometres ("twice" turns to "2.1 times" at 2.05, and
  Melbourne's seeds find 2.035 and 2.038), "more" or "fewer" than the survey, and the councils. Only the kilometres are
  near their turn.
- **Smaller things.**
  - City14 lists 23 platforms that serve no rider, such as Macdonaldtown's yard, Lilydale's old station and Belgrave's
    Puffing Billy platform; none moves a door's price more than 2 m.
  - The middle's reader claims V/Line's platform codes, which the regional feed lacks.
  - A bad outline is not refused.
  - The two seeds' movement.json differ in the weather word of a few classes.

Decided:
1. M's branch is merged: the code holds, and nothing it wrote breaks the contract.
2. Round twenty-one for M:
   - bake26's parameters.json comes to the branch, so 0.8 is kept;
   - the kilometres' ratio and the median that gives "more" or "fewer" come from the pair's mean, as the figure and the
     clause do;
   - M says what the weather word is and whether a visitor reads it, and if so it comes from the pair too;
   - the middle's reader says what it reads;
   - a platform list that crosses itself, has a number that is not finite, or has an odd length is refused by name;
   - the report's clauseScale is rounded.
   Tests for each. No bake follows until something a visitor sees needs one.
3. N checks, from the map and NSW's aerial tiles, how riders leave Domestic Airport, and whether the car park doors are
   where the station meets the street. In its next city N drops the platforms that serve no rider, with nothing baked
   for that alone.

On M's two questions about round twenty-one:
- The chain ends by rewriting seed 2 from its cached loads as well, so both seeds' pages take the pair's kilometres and
  stay identical.
- A counted site's own class took its weather, tide, daylight and children from the class its first link fell in on
  that seed. That flipped four classes in Melbourne and six in Sydney, and a visitor's browser reads their rain
  multipliers. It now takes them from the kept class nearest the site's counted week, compared on the hours it counted,
  so the choice no longer depends on the seed.

**Domestic Airport, read** (11 December 2026, 4:41 pm). N read the map and NSW's aerial tiles (333c5d9).
- **How riders leave.** The platforms lie three storeys down. A passage one storey down, 122 m long, runs under the car
  park to stairs and escalators rising into the fronts of Terminals 2 and 3. A lift rises to the station's small
  head-house among the bays of the open-air P1 car park. P1 east is a covered stair at the car park's east end. All of
  the station's own ways are on the walking network.
- **The car park takes two thirds because the price is a straight line in plan.** Both P1 doors stand over the
  platforms. The terminals' doors cost 38 m and 91 m, though the walks to them are 84 m and 176 m.
- **The bake can drop walkers storeys at a time with no stair.** A join the bake laid drops three storeys in 9 m from a
  stub at the platforms' level to P1's head-house. The joiner tells only ground, tunnel and deck apart, not the map's
  levels. Laid joins between ways two or more storeys apart number 58 in Sydney, at 19 places, 14 of them stations, and
  12 in Melbourne, nine of them at Southern Cross.
- **The platforms that serve no rider** are left out by a new rule, STRAY_PLATFORMS. A dry run of the station step on
  city14 drops exactly the reviewer's 23 and moves no node. But that run gives one node different from city14's
  stations.json at nine Sydney entries and seven Melbourne ones, with the rule on or off.

Decided:
1. Both P1 doors stay: Transport for NSW lists the head-house's stairs and lift, and the photograph shows the east stair.
2. City15 refuses a laid join between flat ways two or more storeys apart, and leaves out the platforms that serve no
   rider. Joins one storey apart wait until N has looked at them.
3. Before city15, N traces the one-node differences. A step that does not give back its own output is not yet a step to
   build on.
4. Whether a door is priced along the network, through the station's own passages, rather than by a straight line,
   waits for a measure. On city14 with the cross-storey joins refused, N measures, at every station in both cities, how
   many doors the network joins to their platforms through the paid side, and how far each walk differs from the
   straight line. Then I decide whether stations.json carries each door's walked metres.

**Round twenty-one, checked** (11 December 2026, 4:58 pm). M built it (d0580ad to 3a0164d, hand-over d1593f7), with
nothing baked. From an archive of d1593f7, 339 model tests and 23 page tests pass, and validate.ts passes
parameters.json. That file now keeps Sydney at 0.8 and differs from bake26's only in three source strings and the
pair's record.
- "More" or "fewer" than the survey, and the kilometres' words, take the two seeds' means. A bake's chain gains a fourth
  step, seed 2 rewritten from its cached loads, so both pages are the pair's.
- A counted site's own class now takes its base from the kept class nearest its counted hours, the same on both seeds.
  On bake26's loads that changes the base of 131 of Melbourne's 183 such classes and 75 of Sydney's 114, and the weather
  word of 51 in each.
- Most moves are between commute and utility, which share their rain multipliers and differ only in runners, 0.03
  against 0.02. But some paths in parks lose recreation's word and with it their runners, 0.12 down to 0.02: Royal Park
  East and West, the Garden of Appreciation in Kings Domain, beside the Tan, and Rozelle Bay's path at Jubilee Park.
  Runners come early and after work, as commuters do, so a week's shape cannot tell them apart.

Decided: a counted site whose links the map puts in a park, garden or reserve takes recreation's weather and runners.
Every other site takes its word from the nearest class, and its tide, daylight, children and scooters from the nearest
class everywhere. Round twenty-one is merged once that is built and the list of sites it changes is checked. It is
baked with city15.

**The park rule, checked** (11 December 2026, 5:28 pm). M built it (ef5702a, hand-over 5f7fb01), reading the park areas the
bake already carries. 341 tests pass from an archive. It touches 32 counted sites in Melbourne and five in Sydney, the
same on both seeds: Royal Park, Birrarung Marr, Kings Domain, the Shrine's paths, Hyde Park, Prince Alfred Park,
Sydney Park and the Glebe and Rozelle Bay foreshores. Two riding cases were left to me. A public holiday matters here,
taking riding's commute class to 0.25 and its recreation class to 1.37.

Decided:
1. A counted site in a park never shares a class with one that is not. Melbourne has run out of classes, so its sites
   alike share one, and two such groups joined Royal Park's riders with Exhibition Street's and Princes Walk's with Yarra
   Promenade West's, giving those streets a park's holidays. Grouping goes closer within each kind instead. If the
   classes cannot then hold every site, M says how many it is short.
2. A riding site on a drive through ten hectares of parkland or more is in a park, by the same test as walking's.
   Boathouse Drive's two riding sites in Alexandra Gardens take recreation.

**Round twenty-one merged; the network's three items checked** (11 December 2026, 6:05 pm). M built both park decisions
(0b5a81e, a3574d6, hand-over 67544d4). Every site's class still fits in both cities; eight of Melbourne's riding sites
change class, three of them their word, and nothing in Sydney changes. From an archive of 67544d4, 343 model tests and 23
page tests pass, and round twenty-one is merged. N's three items are in 30ecc65, and its 421 bake tests pass from an
archive.
- **The one-node differences come from the dry run's input, not the step.** Rebuilt from the state city14 was baked
  from, the station step gives city14's stations.json byte for byte. Run again on city14's tiles, which already carry the
  marks it made, an entrance can find another entrance's marked door nearer than its own.
- **The storey rule.** On the state city14 was baked from, it refuses 73 joins in Sydney at 19 places and 11 in Melbourne
  at three; another join is laid in place of 52 and five of them. Two pieces are stranded: footways on the third level
  of car parks at Cronulla and Victoria Gardens, with no stair or ramp mapped. No door moves.
- **Each door's walk to its platforms.** The typical walk is three times the straight line: 34.5 m against 11.2 m in
  Sydney, and 23.4 m against 8.4 m in Melbourne. Walks over footbridges and round the platforms' ends are the walk as
  built. But the measure is far out in three places:
  - where the map's corridors and lifts are not walked (Bondi Junction, Green Square, Hurstville, Katoomba, Dandenong,
    Flinders Street, Richmond), as at Dandenong's doors, 661 to 723 m against 20 to 34 m;
  - where a platform has no walkway (134 of Melbourne's 497 platform lines, beside 178 of its 640 doors, and Linden);
  - where a door is off the main piece (Banksia).

Decided:
1. City15 is city14 with the storey rule and the platforms that serve no rider left out. N bakes it now, and I rebake it
   here from an archive.
2. Doors stay priced by the straight line in plan. Walked metres would be wrong at the largest stations until the bake
   walks the map's corridors. They come back with the corridors, worked out in the bake's own station step.
3. Bake27 is round twenty-one on city15, once city15 is confirmed here.
4. After city15, N measures, read only, what walking the map's corridors and lifts would add and change: the kilometres,
   the stations and centres it reaches, the doors it joins, and what to do when a centre is shut. It also measures what
   a walkway along each platform would join, at Linden, Bonbeach and Edithvale.

**City15 confirmed and merged** (11 December 2026, 8:22 pm). N baked city15 from 30ecc65 (hand-over a978556): Sydney
1159b7e5e3, Melbourne 55a0f2fec5. I rebaked both cities here from an archive of 30ecc65, the state made afresh and the
tiles laid into a copy of city14, and the result is N's byte for byte: 22,495 files in Sydney and 18,182 in Melbourne,
none different. The bake is as the dry run said:
- the storey screen's counts are the dry run's in each of the build's three passes;
- the platforms left out are the dry run's: 20 in Sydney (17 private ones at Macdonaldtown, one each at Central, Campsie
  and Wolli Creek) and three in Melbourne (two at Lilydale, one at Belgrave); every station keeps at least one;
- no door, entry or paid mark moves in either city, and stations.json changes only by the platform lines left out.

The refusals take 66 laid joins out of Sydney's tiles and 10 out of Melbourne's, with other joins laid in their place.
27 of Sydney's 4,364 walking tiles differ from city14, and 18 of Melbourne's 3,769. Some changes come with no refusal
near them: links written in another order, short joins taking another id and kind on the same ends, and a few pairs of
joins re-paired (Olympic Park, St James; near Tarneit, Coolaroo, Mooroolbark and Greensborough). They come from a step
that reads the whole city, which N has not yet found, and they repeat exactly from run to run.

A correction to the last section: the storey rule strands nothing new. The pieces at Cronulla and Victoria Gardens were
already off the main piece in city14, which never laid those joins; and Cronulla's are footways on the car park's ground
level, not its third.

N's branch is merged to a978556. Bake27 starts now: round twenty-one on city15, both seeds afresh, in both cities.

**The corridors and the platforms' walkways measured** (11 December 2026, 8:34 pm). N measured both on city15, read only
(hand-over cecb95d). The corridors' bakes came from a copy of 30ecc65 changed in one line, which puts `highway=corridor`
and `highway=elevator` into the walking network with the footways' class unless the way is also a railway. I read the
change against the archive and the headline figures against N's scratch.
- **Walking the map's corridors and lifts** adds 25.2 km in Sydney and 60.1 km in Melbourne, and the main piece grows
  by 24.0 and 69.9 km.
  - Every door the corridors gap kept from its platforms is joined: Sydney's doors with no path go from 10 to 2
    (Banksia, the missing way; Linden, the platform's walkway).
  - Hurstville's two doors and Box Hill's one come onto the main piece.
  - Dandenong's doors walk 23, 57 and 86 m instead of 723, 690 and 661. Hurstville, Martin Place, Redfern, Richmond
    and Victoria Park no longer have doors that meet only far away.
  - 16 doors in Sydney and 14 in Melbourne walk further, mostly because the walk now goes down the mapped passages to
    deep platforms instead of a laid join from the street above. Martin Place's walk becomes 118 m instead of 4 m, and
    Melbourne Central's 92 m instead of 6 m. Most of these longer walks are the truer ones.
  - Three cases are not yet explained: Parliament's door n1128383762, whose escalator passage is still not joined;
    Parramatta's two doors, whose 7 m passage at level -1 drops off the walk; and Campbelltown, where a footbridge 5 m
    off the line is not taken.
- **Where the corridors lead.** In Sydney 10.9 km of them are in 38 shopping centres and 5.1 km in 20 stations; in
  Melbourne 37.2 km in 92 centres and 7.0 km in 19 stations. The map gives hours for 16 centres in each city and for no
  station.
- **A walkway along each platform** joins Linden's door (56 m) and its two doors to each other (158 m instead of a
  20.6 km road round). Bonbeach's and Edithvale's doors walk 11 to 48 m instead of 131 to 154. With both measures,
  Sydney's pairs of doors that meet only far away fall from 23 to 8, and Melbourne's from 25 to 7. Six doors now walk
  0 m because a laid link at ground meets the platform: Penrith, Rhodes, Ashfield, Erskineville, Huntingdale and Prahran.
  That is right only if each door really is on its platform.
- **Where the map draws no crossing.** Bonbeach, Edithvale, Flemington Racecourse, Gardiner and Riversdale have doors
  either side of the tracks with no bridge or subway mapped within 80 m.

Decided:
1. City16 walks the map's corridors and lifts and a walkway along each platform, each built into the bake behind its
   own switch with tests, as the storey rule was.
   - Corridors and lifts that are also railways stay out.
   - `access=permit` (Sydney Airport's side beyond passport control) and `access=residents` are refused;
     `access=customers` and `access=permissive` are walked.
   - The walkways keep the measure's height test, so a stair's top or a footbridge does not land on a platform.
2. Before baking, N traces the cases that bear on a door's walk:
   - Parliament n1128383762's escalator passage;
   - Parramatta's two doors at level -1;
   - Campbelltown's footbridge w1007515100;
   - the six doors that walk 0 m.
   N mends what the build gets wrong and reports what the map draws. Sydney's cases are read against NSW's aerial tiles,
   Melbourne's against the map alone.
3. The bake writes, for each walked corridor, the place it belongs to, one building to a place: three Bunnings buildings
   are three places, not one name. It also writes a small table of each place's kind, its mapped hours where it has
   them, and where it has none. The bake does not decide when a place shuts.
4. Whether the walk shuts corridors at night waits for a measure. On city16's first bake, M measures, read only, how
   much of each hour's walking crosses a corridor whose place would be shut under N's rules, and what a separate night
   network would cost to run. Under those rules a station keeps its corridors open from first train to last, a centre
   keeps its mapped hours or else the commonest mapped pattern (marked assumed), airports and hospitals stay open, and
   other buildings shut from 10 pm to 6 am. Until I decide, city16's corridors are open at every hour. No walking tile
   is live, so nobody sees them before then.
5. The station step writes each door's walked metres beside its straight line in stations.json. Doors stay priced by
   the straight line until M measures pricing by walked metres on city16 against the counts.
6. Bonbeach, Edithvale, Flemington Racecourse, Gardiner and Riversdale are walked as the map draws them and stay on the
   list of gaps. No open aerial source for Victoria is in hand to say whether a crossing is missing.
7. Bake27 on city15 goes on and goes to review. City16 follows: N's bake, my rebake from an archive, then bake28 with
   M's two measures.

**Frozen at bake28** (11 December 2026, 11:27 pm). Viveka asked why the work had taken days when one run takes an hour.
The building was done by the evening of 8 December. Since then there have been ten network versions and eleven model
bakes. Each round took six to eight hours, because every step ran in turn: two seeds in each city, a model run after
every network change, my rebake, an independent review, and one batch of findings at a time. The rounds found real
faults, but bake27's headline figures are bake26's: Melbourne 1.537 walks a person (kept at 1.6), Sydney 0.788 (kept
at 0.8). Her words: "Yes, freeze at bake28".

Decided:
1. City16 and bake28 are the last round before her sheets. City16 is N's bake from 6ab09fa, handed over as it is. Bake28
   is M's round twenty-one code on city16, run as it is.
2. No new code goes into either, except for a fault that stops the bake or leaves a station with no walk. Everything
   else found from now goes on the list below and is mended after the walking layer is live.
3. Bake27 is superseded by bake28 and is not reviewed.
4. My rebake of city16 and the review of bake28 still happen before any deploy, but alongside the sheets, not in front
   of them.
5. R renders the sheets from bake28 on city16: bake17's scenes again, beside their old shots, plus Dandenong, Victoria
   Cross and a shopping centre's corridors at 9 pm. The sheets' list of what is known to be wrong carries the list
   below.
6. Doors stay priced by the straight line, and corridors are open at every hour. The two measures planned for bake28
   (whether centres shut at night matters, and pricing doors by walked metres) move to the list.

**After the walking layer is live**, in no order:
- shopping centres' corridors shut at night (each place and its mapped hours are already in corridors.json);
- doors priced by the walked metres stations.json now carries;
- the stops a new corridor moved (Martin Place's buses, Central's Chalmers Street);
- Parliament's escalator passage, Parramatta's level -1 passage and Campbelltown's footbridge, unless city16 mends
  them;
- Banksia's missing way; the trenches with no mapped crossing (Bonbeach, Edithvale, Flemington Racecourse, Gardiner,
  Riversdale);
- the joins one storey apart; Flinders Street (South)'s platform stairs; the Docklands door; West Tarneit; Box Hill's
  fall-back;
- a station's riders split by line where a source gives it (the two-feed rule);
- the contract's missing-src leaf;
- the covered bit, to Viveka first.

**City16 handed over** (11 December 2026, 11:55 pm). N baked city16 from 6ab09fa (hand-over dd2ea45): Sydney 5a704689a1, Melbourne
3a97f8e353.
- **Two mends came before the bake,** each found by a first bake and each behind its own switch:
  - the platforms' height test now follows a sloping platform (Victoria Cross's north door walked 536 m, now 149.5);
  - a station whose platforms are tagged a storey up with paths to them untagged starts from the nodes near its
    platforms (six Melbourne doors had no walk).
- **Every door has a walk but Banksia's,** which the map leaves off the main piece: Sydney 696 of 697, Melbourne 712 of
  712. The named doors walk the measure's figures within a few metres, or further where the measure started both ends
  of a stair at 0 m. Parliament's escalator passage is now walked, 161.5 m.
- **No visitor sees any of this until walking is live.** The tests pass from a full archive: 440, with one skipped.
- **Switches off.** With every switch off, the code bakes city15's Olympic Park box byte for byte.

My rebake of city16 from an archive runs now, alongside bake28, which M began at once. The after-launch list gains:
- the stop step attaching a street stop to a corridor beneath it: Central's Chalmers Street light rail, and Southland's
  Karen Street bus stop inside the centre;
- Parramatta's laid 6.5 m join from the concourse to platform 4, which skips the stair, so a walker would rise through
  the floor;
- the 53 links the corridors bring inside Flinders Street's paid side, not yet traced;
- Campbelltown's underpass, `highway=construction` until 14 December 2026, which the first bake after the map marks it
  open will walk.

**City16 confirmed and merged** (12 December 2026, 1:02 am). I rebaked city16 here from an archive of 6ab09fa, with the
state made afresh, and it is N's byte for byte: 22,497 files in Sydney and 18,184 in Melbourne, none different (Sydney
5a704689a1, Melbourne 3a97f8e353). N's branch is merged to dd2ea45.

**Bake28 written; the sheets are with Viveka** (12 December 2026, 3:16 am).
- **Bake28.** M wrote round twenty-one (67544d4) on city16, both seeds afresh in both cities (hand-over 6714e83). All six
  writes pass check_write.
  - Melbourne: 1.6025 walks a person (kept at 1.6), and walking fits its counts better than on bake26. The kilometres
    come to 2.053 times the survey's on both seeds, so the page now says "2.1 times" where it said "twice".
  - Sydney: 0.792 (kept at 0.8), with the kilometres still 1.6 times the survey's.
- **The sheets.** R rendered them from seed 1's writes (hand-over 63f4e8a): 121 pictures, 63 new beside 58 from bake17.
  Four scenes are new: Victoria Cross's north entrance, Westfield Mt Druitt at 9 pm, Dandenong's doors, and Westfield
  Doncaster at 9 pm, whose west half the city draws as open car park.
  - The list of what is known to be wrong carries the after-launch list. The four questions are unchanged.
  - I opened the page in a browser first: every picture loads, nothing is in the console, and the text is checked
    against the hand-overs.
  - Sent as one file at 3:16 am: `scratchpad/sheets-walking/walking-sheets-bake28.html`.
- **Still before any deploy:** the review of bake28 and the deploy checks. Walking goes live only on her verdict.

**Bake28 reviewed and merged** (12 December 2026, 3:41 am). The reviewer's round r23 (`review-m3/r23/findings-round23.txt`):
merge yes, and fit to deploy once Viveka's verdict is in. Nothing found blocks by the freeze's rule. Every station with
riders has a walk (216 of 216 in Melbourne, 253 of 253 in Sydney, on both seeds), and no link inside a station's gates
carries a volume. The two seeds' pages are the same in every string.

I reran the top three here, and each gives the reviewer's output line for line:
- check_write and validate.ts on all four writes;
- the figures from the tiles: Melbourne 1.6025 and 2.053 times the survey's kilometres, Sydney 0.7915 and 1.6115;
- Sydney's platform walkways left outside the gates.

M's branch is merged at 83e2aeb; only its hand-over changes. The after-launch list gains:
- **Platform walkways outside the gates carry walks:** 704 links at 113 Melbourne stations and 1,135 at 93 Sydney
  stations, which a walkway is marked paid only where a node it joins already was.
  - Central's Platforms 22 and 23 carry 15,592 a weekday. These are Chalmers Street's light rail riders, who join the
    walkway, so that stop's cause on the list is the walkway, not a corridor.
  - Hallam and Oakleigh are through-walks by short joins a storey apart.
- **Corridors the night rule must reach beyond centres:** 37 and 35 corridor links have no place (Pitt Street Mall
  19,971 a weekday), and the corridors of places of kind "building" carry 7,909 and 3,707 people-km a weekday.
- **School buildings' corridors carry walking:** 14 in Melbourne and 6 in Sydney; St Leonard's College's Middle School
  carries 974 a weekday.
- **Melbourne's "2.1 times" stands 0.13% past its turn,** so a rebake may turn it back to "twice".
- One corridor tagged `access=no` is walked, and 113 corridor links may be ridden, at most seven riders a weekday.

**Fifth deploy: the walking layer** (12 December 2026, 11:25 am). Viveka's verdict on the bake28 sheets, about 11 am:
"Good enough to go live, then we can iterate". People on foot and on wheels now draw in both cities.

- **The cities.** The live pins (Sydney f586bac4ce, Melbourne b83ba1c6b2) carry the remodelled Harbour Bridge, the
  routes on the bridges' decks and far buildings later than city16's base, so bake28-city16 was not deployed as it
  stood. City16's network was laid into copies of the live pins from an archive of 6ab09fa (`scratchpad/c16live`,
  10:01 to 11:02 am): p/, stations.json and corridors.json are N's city16 byte for byte, and nothing else differs from
  the live pins but meta.json. M wrote bake28's seed 1 onto them (f9cceda). The model keys the pair by the city's
  version, so the pair's city key was relabelled in a scratch copy of the parameters only (Sydney 5a704689a1 to
  18b740e0e4, Melbourne 3a97f8e353 to 45da271ac2). check_write passes in both; p/ and movement.json are bake28-city16's
  byte for byte. Pins Sydney 66bff25d64 and Melbourne 4c0c5a2616 (cee5617); each tar unpacks to the tested folder.
- **The code.** `sydney` (85ec336..102945b) merged into the plan branch as 0ff7a64, with no conflict. Typecheck clean;
  from an archive, Sydney 619 and Melbourne 856 page tests pass. The one failure was test_rail_joins, which could not
  load without shapely under the system Python; N mended it after the deploy (659bbf4, merged as 94891d0, not
  deployed). The 440 bake tests pass in the venv.
- **As deployed, here.** Both cities built and run with the pinned cities at a 640 MB heap: about 250 MB each,
  nothing in the console, walkers on George Street by the Queen Victoria Building and on Swanston Street.
- **Deployed.** The plan branch at cee5617 merged into `sydney` in the main checkout as c2f9824, with the same tree;
  `sh deploy/push.sh living-sydney caddy` ran from 11:20:10 to 11:25:07 am, sent both cities and recreated both
  services. Not pushed: GitHub stays at 102945b. The two tars are not uploaded to the `city` release.
- **Before**, at 11:20: Sydney 39 feeds ok of 52 and Melbourne 44 of 57. **After**, by 76 seconds: the same counts,
  Sydney 370 MB and Melbourne 315 MB; both serve the new cities; each live movement.json is bake28's byte for byte;
  both pages draw walkers (14 walking tiles about Town Hall, 10 about Bourke Street) with nothing in the console.
- **Pushed and uploaded** on her "Push and upload" (about 12:55 pm): `sydney` to GitHub at c2f9824, and both tars to
  the `city` release (1:04 pm). GitHub's digests equal the pins' SHA-256, and each answers an anonymous download.
- **Owed:** the after-launch list above.

**W started: people at rest** (12 December 2026, 1:40 pm). Viveka asked for "people chilling, e.g. in parks".
That is wave 3's W, people at rest and on the shore, named for once the first four parts were live. The session
`local_7ea3c33d-1417-4c3c-a6d2-a677c1559bee` (branch from the plan branch at ed77e22) first writes
`docs/active-travel/AT_REST_PLAN.md`: the data, the model, the drawing, the contract, the words, the first piece and
the questions for Viveka. Then it builds the first piece, people at rest in parks by day and evening in both cities,
and makes sheets against photographs.

- **Children, Viveka's answer** (12 December 2026): "Children under 5 should be in all the places children go, and
  families should have children in parks outside school hours, in holidays and a few outliers (tourists, truants
  etc)". The rule under "What stays out" is amended to match. W draws it for people at rest. R draws the under-fives
  among the walkers: in prams, carried, and walking beside an adult, on the streets, shops, parks and beaches families
  go to. Sheets go to Viveka first.

**Walkability, and walkers on roads and tracks** (12 December 2026, afternoon). Viveka: "People are walking along paths
without regard to their walkability; for example, paths surrounding a park that are beside a main road get less foot
traffic in reality, compared to paths that take a similar course but are set back", and "some people walking along
roads and tram tracks – they should cross, but only rarely or never walk along them". No open walkability score by link
exists for either city. The Australian Urban Observatory's indices are by area and partly NC-ND, and the City of
Melbourne's Pedestrian Network (CC BY) is a routing network. Today `walk_costs` prices a walking link by metres, slope
and stairs alone. On her "Start N and M":

- **N** first measures where walkers go along carriageways and tracks and why, then proposes the rule: roads and
  tracks crossed, walked along only where nothing else exists and at a cost, tram and light rail tracks never. Then
  N adds each walking link's features: the road beside (class, speed, lanes, set-back), the frontage on the other side
  (park, water, shops, blank), tree canopy, lit, width, surface, crossings. Both go into one rebake, city17.
- **M** prices a walking link by those features. The starting values come from Basu and Sevtsuk 2022 and Guo and Loo
  2013, fitted to the counts; lit streets win at night. M starts with a first factor by the class of road beside alone
  (`net.beside`), on city16.

**W's first piece and R's bodies, to Viveka** (3:02 pm). W's sheets of people at rest in ten parks (07e7118;
no children yet), with five questions (`docs/active-travel/AT_REST_PLAN.md`, "For Viveka"), and R's sheet of the
shared bodies (37ff970: adult, school-age, under-five, baby; the school-bell children live today change shape) were
sent to her as two files. W merges R's 37ff970 next, takes its bodies and makes a children sheet.

- **Shade, Viveka's rule** (12 December 2026): "On hot days (pretty much three seasons out of four, in Australia),
  people prefer to sit in the shade of a large tree (though not usually in a forest)". W seats people at rest in the
  shade of large single trees on lawns, on the side away from the sun as the hour turns. Dense canopy and mapped
  woodland draw few or none. On a cool or overcast day people take the sun, and where shade is scarce they sit in the
  open or under shelters.

**City17 decided, and W's shade and children sheet** (12 December 2026, evening).

- **N's roads and tracks measure** (a47a3aa). About 5% of walking lies on carriageway edges in each city (Sydney
  350,797 people-km a weekday, Melbourne 258,104). Most of it is legitimate (laneways, roads with no footpath either
  side), but it costs no more than a footpath. The faults:
  - a one-sided `sidewalk=no` opens that edge (Sydney 47,987, Melbourne 11,513);
  - implied crossings and joins laid along a road (7,970 and 6,234);
  - cycleways walked against `foot=no` or `use_sidepath` (6,281 and 3,903; Swanston Street's lanes);
  - malls carrying a track walked as one link down the rails (George Street, Church Street, Bourke Street Mall);
  - Central's Railway Colonnade Drive walked beside its colonnade.

  N's features design (6031007) adds a four-byte `f` section per walking link (set-back and the road beside, each
  side's frontage, canopy, surface; about 6% on the `p` tiles). It also found inferred footpaths in medians
  (St Kilda Road; Sydney 8,539, Melbourne 11,674 people-km). **City17** = city16 + those five rules + the median rule
  + `f`, baked now. The states' speed zones and NSW's canopy mapping wait for a later bake, their licences to be checked.
- **M** fits the walking cost: first by the road beside alone on city16, then on city17 with N's edge prices
  (×1.2 laneway, ×1.3 service, ×1.5 residential, ×2.5 tertiary or busier) as the starting point.
- **W's sheet of children and shade** (2a0988e; Sydney 303e6e87dc, Melbourne 5a53a5a428, no existing tile changed)
  was sent to Viveka. It shows seven parks on a 31 °C December afternoon beside a 15 °C July one, and families up close.
  Large lone trees are 10 m or taller with no more than two others within 15 m, outside woods, scrub, heath and forest.
  People seek shade when the sun is 35° up or more, or the air is 26 °C or warmer; otherwise they seek the sun, and
  the open under an overcast sky. On the hot afternoon 74% to 100% of those near the camera sit in shade; on the cool
  one, none. The share choosing shade (12 to 1) and the overcast cut-off are W's own guesses.

**Toward the first deploy** (8 December 2026, in the small hours). The piece is C and Q for Melbourne, with R's
Sources note. What has been done toward it, in order:

- Viveka's wording for the site was merged (`48f92a0`), and then the words Q wrote for a counter that is not counted,
  reworded under her rules by the session she was judging the words in (`bebe8ad`). A count line's panel now reads
  "The usual for this hour, the past year's mean. The City of Melbourne's count lines have been impaired since 2 pm on
  18 November: the hour from 11 pm on 7 December held 6% of the usual count."
- The commit that would deploy was built in a scratch checkout with the pinned cities, which have no `p` tiles, and
  both pages were opened. Sydney: by day and by night as it is; no people module fetched, no `p` tile, no new layer,
  nothing in the console. Melbourne: the counters on the map by day, at dusk and at night, the count line's panel as
  above, the Sources row marked impaired.
- Two independent reviews were asked of what production will run, one of the server's changes and one of the
  page's. The page's found the people code dormant without `p` tiles (a chunk of its own, never fetched; nothing new
  each frame or on a click), Sydney's layers what they are today, and one fault in Melbourne's: the map draws one
  mark to a layer in each 6 m cell, and the count lines stand several to a site, so 26 of 328 counters would have no
  mark (2 of 100 today), and at La Trobe Street's crossing and at Flinders Lane and Degraves Street a pedestrian
  counter that counts could lose its mark to a count line shown as its usual. R mended the second part (`07f5c3b`,
  merged at `d8c2acb`: a sensor that counts takes its layer's mark in a cell from one that does not, in whichever
  order they come), and on the running page the counters at both places hold their marks. Count lines that share a
  cell with one another still show one mark between them; search finds the rest. Whether one mark should speak for
  a site's several lines is a change to what a visitor sees, and is Viveka's.
- A restarted server shows a slow source's last output until its next poll, fifteen minutes at most for the count
  lines. The live server has never run these adapters, so it has no old words to show.
- Found by the page's review and older than this plan: both cities keep their layer choices under one name in the
  browser's storage, so a toggle in one city rewrites the other's saved choices. Told to Viveka; not touched.
- **The server's review stopped the deploy.** On production's memory the count lines' cold start kills Melbourne's
  server. The image runs node with a heap of 640 MB in a container of 1 GB (`Dockerfile`, `compose.yaml`); the
  adapter, starting without kept standings as production would, parses two months of the archive into arrays of
  rows, about 8 KB a row, and dies on the second: December's 22,290 rows take 188 MB and November's 119,922 run out
  of heap. The orchestrating session ran it and saw it die (the reviewer's script on the archive's local copies,
  `NODE_OPTIONS=--max-old-space-size=640`). Nothing was kept, so the restarted server would have been cold again:
  a loop. Every check of Q's until then had run on this Mac with node's default heap, the orchestrating session's
  as-deployed look among them, which is why none saw it. The review's other findings, in brief: an hour is judged
  at first sight and a row that lands a poll later cannot better it; a table that is merely late now costs three
  hours of real counts on the pedestrian adapter that is live today; a silent count line with no usual is published
  as observed zeros for up to eight days; the words of a standing outlast their truth while it steps up; Casey's
  feed of two channels can step up in only a few hours of the day; and a cold start is kept only if the whole poll
  succeeds. What it found sound: Sydney loads the same 52 adapters and nothing new runs there; no count is ever put
  on an estimated entity; the city's clock is right across both changes of the clock; the store does not grow. All
  of it went back to Q's session on 8 December, to be mended a finding to a commit. **Nothing is deployed, and the
  first deploy waits for those commits to be checked here under production's limits.**
  What the reading takes as written, measured here with the heap let run to 6 GB (the adapter's own functions on
  the archive's local copies, alone in a process): today's cold start, December to the 7th and all of November,
  1.17 GB of heap and 1.45 GB resident; a cold start on two whole months, 1.96 GB and 2.36 GB; the daily read of one
  whole month for the lines' places, 1.08 GB and 1.39 GB. The live servers hold 329 MB (Sydney) and 429 MB
  (Melbourne) resident, each under a heap of 640 MB in a container of 1 GB, on a machine of 2 GB
  (`docs/MELBOURNE_PLAN.md`). So no limit on that machine would carry it as written. A month of the archive is 39
  to 43 MB of text; read a row at a time and kept as sums by line and hour, it should need tens of megabytes, which
  is to be measured when Q's mending comes back, not assumed.
- **Mended and merged** (Viveka: "fix, then merge"; `e5f8de5`, 8 December, about 2:15 am). Q mended the review's
  findings a commit to each (`104b816` to `0d8553f`, with its account in `handoff-quality.md`, "The review of 8
  December"): the archive is read a row at a time and its decompressed size bounded; the replay's standings are kept
  as soon as they exist, and in memory where there is no store; the newest hour is judged again while its rows come
  in; a feed that was only late steps up at its first whole hour, and an empty reply is a failed request; nothing is
  observed without a row for the hour it speaks of; a standing that is stepping up says so; a feed is judged by its
  share only when ten counters or more sum into the hour, so Casey's channels are judged one by one. On the merged
  branch typecheck is clean and 383 tests pass for Sydney and 453 for Melbourne. Seen again here, under production's
  heap (`--max-old-space-size=640`) on the archive's real files, with Q's `tools/movement/quality_cold.ts`: a cold
  start adds 52 MB of heap at its peak for December and November and 90 MB for October and September, blocks the
  loop for 31 ms at most and takes one to two seconds; the daily read of a whole month adds 10 MB; the worst case
  still passes with the heap at 160 MB. And the whole Melbourne server, as it would deploy, started cold under the
  same limit: 516 MB resident in its first seconds, 235 MB once settled, the count lines impaired and shown as their
  usual, Casey's two channels counting. (Node 26 here, 22 in production; Docker is not on this Mac.)
- During that run the City of Melbourne's per-minute pedestrian table was empty (no row at all at 2:16 am; the live
  site's adapter had been failing since 1:58 am with "newest minute missing"). The mended adapter reads an empty
  reply as a failed request, so with a cold store it showed no pedestrian counter. That is the City's table, not the
  mending; but a deploy restarts the server, which would drop the counters the live site still holds from before, so
  no deploy goes out while that table is empty.
- A second independent review, of the nine mending commits alone, came back at about 2:45 am: **nothing in them
  should stop a deploy.** Seven of the eight findings mended and the sixth partly; `CsvRows` equal to `csv()` over
  20,000 fuzzed files cut at every kind of boundary; `step` unable to oscillate or to count an hour twice; the cold
  start on node 22, production's, adding 17 MB of heap; Sydney untouched. What it left, sent back to Q for one more
  round: a feed that was only late still waits three hours where the lost minutes are never filled in, or where the
  first poll after sees the returning hour part way; an empty reply fails the poll, so an empty table takes the
  counters off the map instead of leaving them as their usual; a first sight too thin to judge can step a late feed
  up before the whole hour shows it wrong, for up to an hour, in a case that needs four things at once; a corrupted
  stored reason throws; and some words. The empty table is not a supposition: the City's per-minute pedestrian table
  held nothing from about 1:58 to some time before 2:43 am on 8 December, and then 81 counters again.
- **What a visitor would notice that was not told to Viveka before:** a pedestrian counter that counts nobody in an
  hour will show its usual and "No count for this hour", since the table has no row for a minute without a count;
  in the fixture's night that is 13 to 21 of 99 counters between 1 and 3 am. On the live site today such a counter
  is simply absent (81 of about 100 at 2:43 am).
- **Q's second round** (3c6fd34 to 2ea1f3b, the five lesser findings, a commit each) **is not merged.** On a trial
  merge here both cities' tests pass (388 and 470), the cold start on node 22 under 640 MB adds 9 to 17 MB, and a
  Melbourne server started cold as it would deploy settled at 219 MB resident with 98 pedestrian counters, 200 count
  lines as their usual and Casey's seven. But a third review found that the round itself brings faults, and the
  first three were run again here and hold: Casey's adapter throws at every poll, for good, once its feed was last
  judged more than two days ago (the second look asks for an hour older than its query reaches); a second look that
  comes back empty steps a sound feed down for two hours (the pedestrians after twenty hours without a poll, the
  count lines on one empty answer), since the last look at an hour is now final whatever the portal sent; and a feed
  silent longer than eight days, back at a twelfth, is counted on its first partial look until the next poll (6
  cyclists shown as counted against a usual of 80.8). Lesser: a pedestrian table away under two hours with its
  minutes lost still waits three; some words ("Missing: nothing new."). All back with Q for a third round, with one
  more ask: tests that drive each adapter's `poll` through what a portal can do (away an hour to forty days, an
  empty answer to any request, a first look in part, an hour never filled, a restart from a store of any age) and
  assert the rules themselves, since three rounds have each found the next edge.
- **What could go out meanwhile** is the first mending as merged (e5f8de5, in this branch): reviewed, with five
  lesser findings known, none worse than the live site does today.
- **The deploy waits for Viveka's word**: she said to fix and to merge, and after a deploy that would have failed,
  the next one is hers to release.
- **Her word** (8 December, about 6 am), to the question whether to deploy Melbourne's counters once Q's third
  round passes its review or to ask her first: "Yes, deploy once the review passes". It covers that deploy and no
  other piece.
- **Q's third round** (to 913a0e3) mends the third review's six findings and adds poll-driven tests of the rules
  (59), which found four more faults of one kind, mended by one rule: a look judges what it holds and takes
  nothing as nobody until the hour is whole. Trial-merged here onto the plan branch with `sydney`'s one newer
  commit (documents): no conflict, typecheck clean, Melbourne 545 and Sydney 394 tests pass. Started cold as
  deployed under a 640 MB heap, Melbourne's server brought up 82 pedestrian counters counted and 14 on their usual,
  the 200 count lines on their usual and impaired since 18 November, Casey's 3 counted and 4 on their usual; 492 MB
  resident at nine seconds, 225 MB after three minutes; the Sources panel, seen in a browser, lists the count
  lines as impaired with its note.
- **The fourth review did not pass it for a deploy** (about 6:40 am): the server is safe (35 to 79 MB added by a
  cold start on node 22 at 640 MB, longest block 66 ms) and the real fall of 18 November is called impaired at the
  first poll after its rows appear with no line of a failing hour shown as a count, but four things are to be
  mended first, the first three run again here. (1) A pedestrian look set aside as the portal failing is still
  what a visitor is shown: Melbourne Central "2–3 pm: 150 people", Observed, where it counted 1,877 (new in this
  round's mending). (2) One empty answer to the newest-count request leaves a sound feed "missing" for up to 50
  minutes, because a late feed cannot step up on the hour it had already judged. (3) One empty answer to the
  count lines' request for the lines alive steps 53 sound lines down for hours (real archive, 10 November). (4)
  Words: a since said twice with two times, "This hour's counts are still coming in." said of rows that had gone,
  Casey's "yet", and three caveats in the registry. It also showed the poll-driven tests pass with the count
  lines' feed never stepped down and with no pedestrian count ever shown. All back with Q as a narrow fourth
  round under one principle: an answer that cannot be right is a failed poll, nothing judged or shown from it.
  The same reviewer reads that round before anything is deployed.
- **Q's fourth round** (to 8236dfc; about 8 am): the four things mended a commit each (`c3f9bea`, `c08461a`,
  `5146aba`, `b3bc630`), the rule tests made to read the list a visitor gets (`1c063de`), and one more mend its
  own check found (`3967ec6`: the count lines measure a look by the lines that sent a row, so a row answered
  twice counts once).
- **The fifth review passed it: "safe to deploy to the live Melbourne site as it stands".** The same reviewer ran
  each adapter as the server runs it, through the repo's `Runner` and `Store` on a clock moved a minute at a time.
  The four things are mended; the real fall is caught as before; the three mutants now fail the poll-driven file
  and each finding fails a test on the commit before its mend; a cold start on node 22 at 640 MB adds 30 to 63 MB
  and blocks 31 ms at most; 3,000 failed polls move the heap by under 1 MB. The nightly emptying of the pedestrian
  table now runs: three failed polls with the counts kept, then from the fourteenth minute every counter on its
  usual with "missing since", then counts at the first poll after the table is back. **One new cost, filed as the
  next work and not a condition:** a later look that holds less, where the later look is the right one (the first
  was doubled, or the portal has revised the hour down for good), fails every poll until the hour shown moves on;
  the pedestrian counters keep the old figures for up to 40 minutes and then leave the map for 8 to 23 minutes. No
  portal is known to do what triggers it. **To watch on the first day:** if the pedestrian counters' line in the
  Sources panel reads "…fewer than when it was last read" more than once in a day, the table does lower an hour's
  sum and the bound goes in then. Later work it names: bound the refusal of a lesser look to ten minutes, then
  take it and judge it; check a lines-alive answer cut short, not only an empty one, against the lines the store
  knows; forget the mark of when empty answers began when the server starts; the failed-poll message's time in the
  city's clock; a file name still in one caveat; one test that runs the `Runner` and `Store`, so that expiry and
  retries are seen.
- **Merged** into the plan branch at b4a03f4 (8:39 am). The tree that goes out is this with `sydney`, which has
  moved to 0d76b03 since the morning (the measured junction at Springwood and Sydney's pin ba401db6e8, the
  skylines on the loading screens, all live already): trial-merged in the scratch checkout, typecheck clean,
  Melbourne 568 and Sydney 401 tests pass, both cities build. Started cold as deployed under a 640 MB heap at 8:39:
  97 pedestrian counters counted, 200 count lines on their usual and impaired, Casey's 2 counted and 5 on their
  usual, no error in the log; a counted counter's panel, a count line's panel and the Sources panel seen in a
  browser.
- **Deployed** (8 December 2026, 9:06 am), after the morning's recording of the live site ended at 9:05. `sydney`
  had gained one more commit (c1b9f24, the deploy script restarting a service whose city it has just sent, and
  documents); the plan branch at 7d2c78e was merged into it in the main checkout as b4f41e3, a tree that differs
  from the tested one only in that script and in documents, and `deploy/push.sh living-sydney caddy` sent it. No
  city was sent: the server held both pins. Not pushed to GitHub. Before: live Melbourne had 97 pedestrian
  counters counted and no count line; its container stood at 302 MB and Sydney's at 288 MB. After: both services
  healthy; **Melbourne's 97 pedestrian counters counted, the 200 count lines each on its usual and the feed
  impaired since 2 pm on 18 November, Casey's 2 counted and 5 on their usual, 33 seconds after the start**;
  Melbourne's container 182 MB at 23 seconds, 226 MB at 33 seconds, 255 MB at a minute and a half, with nothing
  but information in its log; every Transport Victoria feed ok. Seen in a browser on the live site: the map with
  its counters' marks, a pedestrian counter's panel, and the Sources panel ("44 live (1 with data impaired or
  missing), 0 failing"), with no error in the console. In Sydney the restart's first second of requests drew HTTP
  401 from Transport for NSW on two of them: the buses came back at their retry, and the light rail's timetable
  download, which a failure holds off for ten minutes (`_tfnsw.ts`, as it has since the adapter was written), was
  due again at 9:17, and at 9:17 the light rail was back with 40 vehicles. That is the restart and the shared key, not this change: no file of the Transport for NSW
  adapters is in the merge.
- **Second looks, to be decided after the deploy.** The reviewer counts 362 distinct standings with second looks
  at an hour against 28 with whole hours only, and each of four rounds has found its faults there. Intended:
  whole hours only for the count lines and Casey, which are hourly feeds already more than an hour behind; for
  the pedestrian counters, where it would make counts an hour staler (1½ to 2 hours against 36 to 51 minutes) and
  is a change a visitor would notice, a day's log of how the table fills an hour first, and then Viveka's word.
  Left for then as well: the pedestrian quarter-hour is not judged, so a fall shows a twelfth as a count for up to
  40 minutes; a counter running behind the rest shows a part-filled hour as a count; "whole" means a newer hour
  has begun to arrive.

### After wave 1

What the hand-overs left, each a short return to the session that has the context, on its own branch brought up to
this one first. None changes what a visitor sees until it is merged and deployed.

- **N.** `city/stations.json` and its name in `meta.json`, from S's entrances, now that both are here; a mall's and
  a square's width from its mapped area, and its link down the middle; and a look at who may ride where: Pitt Street
  Mall's link allows riding, and the default week puts riders on it. The check that no tile but `p` changed, again.
- **S.** The five fields beside the contract typed in `shapes.ts` and checked by the validator; the number of
  arrivals behind each cell of the usual fullness.
- **R.** The Sources panel shows a source's `note`, folded and unfolded, and the server's stand-in for it goes
  (`sourceHealth` in `server/src/main.ts`); the Fitzroy sheet drawn again on N's own network, now that the whole
  city is baked; the cost measured again on the full bake, as its hand-over says it must be before a deploy.
- **The orchestrating session.** S's Sydney station ids and names checked against a day of live stop ids, before L
  relies on them (waiting on Transport for NSW's quota, above). A phone: R's cost on a phone's own GPU can only be
  seen on the deployed page, which is hers to try. `registry/sydney/DATA_SOURCES.md` regenerated when a city's
  server next runs here. The week's tally summarised and committed about 14 December.

**What could be deployed, and what a visitor would notice.** C and Q together stand on their own for Melbourne. A
deploy of them would put the City of Melbourne's 200 count lines back on the map under "Walking and riding
counters", each showing the usual for the hour and saying "Not a count", with why and since when, until the City
mends its feed; Casey's seven street counters would appear in Berwick and Cranbourne, two counting and five as their
usual; a pedestrian counter gone silent would show its usual in place of nothing; and the Sources panel would say
the count lines are impaired. Sydney would look as it does: its page gains 2.5 kB and draws no one, since its
deployed city has no `p` tiles. The people themselves wait on Viveka's verdict on the sheets, on M's week, and on a
rebake of both cities with `p` tiles (75 MB more for Sydney, 107 MB for Melbourne).

### Wave 2

**M. The model.** Part 2 of the design. Needs N, C, S and G.

1. Loads: for each component, the bounded search and the sum over links, on `scipy`'s sparse graph routines; cached, so
   that changing a scale costs seconds. Begin with Sevtsuk's published parameters and see how near the model comes to
   his fit on Melbourne's sensors before changing anything: if it falls far short on the same city's counters, look
   for a fault before tuning.
2. Scales: fitted first to Melbourne's sensors, by band of the day; then carried to Sydney and scored against the
   City's survey sites before those sites are let into the fit; then both cities together, each with its own scale.
   Stale counts weighted down; the survey totals as constraints. Two forms are tried on the sites left out, the sum
   of components this plan writes and the regression in logs the paper used, and the better is kept. No model learned
   freely from the sensors.
3. The test: sites left out in turn, with neighbouring sensors left out together so that one does not vouch for the
   next; then the counts far from a centre, never shown to the fit. The share within a factor of two and within three,
   by band of volume, with the quiet links reported apart, since every published model over-states them.
4. Riding: demand from the 2016 Census and the surveys, laid on routes weighted for distance, slope and kind of path,
   scaled to the counters; recreation as a layer of its own on foreshore and park paths.
5. Correction toward counters, classes by clustering the links' weeks, the tide, and the four bytes a link and mode
   written into the `p` tiles; `movement.json` with its sources and its fit.
- Done when both cities have a typical week; the ten busiest walking links of each are places a resident would name
  (Pitt Street Mall, George Street, Circular Quay; Bourke Street Mall, Swanston Street, Southbank Promenade), and the
  ten busiest riding links likewise; each council area's walking trips come within 20% of its survey total; the Harbour
  Bridge's cycleway and walkway come within a factor of two of the State's published figures; the table of the test is
  in `movement.json` and in the hand-over; and the hand-over shows where the model is worst, on a map, without
  softening it. A fit worse than the literature's is a finding to report, not a reason to tune until it passes.
- Amended on 8 December 2026 after the review of c82caf4 (the record's "M, reviewed"): the survey's total is asked
  of the trips laid from homes, and the city's kilometres against the survey's are reported, not held; the walks to
  stops stand at their laid level; a fitted component has one bounded scale, never nought; the fit is written only
  if it beats the model as laid at sites it was not shown, with a line on distance from the centre reported beside
  the flat guess; a link is `observed` only where it carries its own count and the page's hours come within 25% of
  the counted hours in nine of ten; a junction's arms are `tied` at most.
- Amended again that evening after the fourth review of walking: a visit is laid once, so what the visitors' walks
  lay as a visit to a place is not also in the draw of the walks about a centre there; a link is `tied` only where
  the counts carry at least half of its correction (`tiedAt` 0.5, where a tenth was assumed), and under that it is
  `estimated`; the scale of the walks about a centre is the fitted one only as far as the counts reach (decision 10
  in the record); and every figure in a sentence a visitor reads is read back from the bake by a test.
- Amended on 9 December 2026 after the review of the run on the fourth bakes: **a link's figure is the mean over
  draws of the route noise, and the draws are keyed.** One draw gave a figure the next seed moved by more than
  half again on one estimated link in eight. Each edge's factor comes from the seed, the draw's number, a draw
  group, the origin's own place and the edge's tile, id and direction, one origin a draw, so that a change to the
  network moves only the routes near it; each component is laid as the mean of several such draws. The test: of
  two whole bakes on one network that differ only in seed, among estimated walking links with 1,000 or more a
  weekday, nine in ten lie within ×1.2 of the other seed and no more than 2% differ by ×1.5; and walking's loads
  take no more than about twice what one draw took.
- Amended on 9 December 2026 after the review of the mean of keyed draws: **a count where the model lays next to
  nothing takes no part in the fit of the scale.** Where the whole model at a scale of one lays under a fiftieth of
  what was counted, in a counted band, the site is left out of the fit and kept in the left-out score as a miss;
  the report names it with the count and the model's figure. One such count (Boyd Park, 2,112 counted and 2 laid)
  moved Melbourne's scale by 5% between seeds. And the sentence says the model lays fewer or more where fewer are
  about only where the centre's scale is at or beyond ×1.25 or at or under ×0.8: the scale's standard error by
  leaving a site out is 13% to 14%, so nearer one than that it is not said.
- Amended on 9 December 2026 after the review of the model's round eight: **the week's classes are fitted once
  and kept.** The hours a link's figure is spread over are its class's, and the classes were made afresh by
  k-means on every bake, so a bake with 51 links changed gave another class to 99% of links and another word at
  the peak (quiet, steady, busy) to one steady or busy link in twenty. The classes are fitted on a named bake
  (`bake17-city4`, seed 1) and kept in the repo, a file a city; every later bake gives each link the nearest kept
  class; the report carries the fit's mean square beside the named bake's; a refit is run on purpose and its
  reason recorded. Between two seeds about one steady or busy link in ten still reads another word, three
  quarters of that from the threshold on volumes that agree within ×1.10: that is the page's, and no clustering
  mends it. **The fiftieth is judged on the weekday's total** (on the band a site has most of where it has no
  weekday), which gives one list a city on every seed. **A day with no counted hour of 20 or more is judged on
  its total** before a link is written observed. And **two links joining one pair of nodes at one cost** are
  ordered by the edge's key, not the links' order.

**L. The present hour.** Part 3 of the design, on the server. Needs C and S; R reads what it writes.

1. The day: weekday, Saturday, Sunday or public holiday; school in or out; sunrise and sunset.
2. Weather multipliers from `parameters.json`, by row, from the weather the server already holds.
3. The field from counters: each live counter against its usual, spread over the grid with a trust that falls with
   distance and with the count's age. Tested on a recorded day of Melbourne's counters.
4. The field from vehicles: each vehicle's occupancy against the usual for its line and hour, kept as a running mean in
   SQLite as the rules' baselines are and seeded from S's table; summed along each route and laid on the cells round
   its stops, for the component that walks to and from public transport, at a lower trust than a counter's. A feed
   that reports no occupancy contributes nothing, and neither does a line whose usual is younger than four weeks and
   has no seed.
5. Pulses: a vehicle that comes to rest at a station or stop (by its stop status where the feed gives one, by its
   position and speed elsewhere), matched through `stations.json`, releasing what a service usually sets down there
   at that hour, scaled by its fullness against the usual; events and closures from the feeds the cities already read.
6. Sentences, each marked observed, correlation or inferred with its evidence: a counter far from its usual; the
   centre's counters down in the rain against the multiplier's prediction; a line's vehicles fuller than usual for
   the hour; a station emptying after an event.
- Done when both cities emit the reading; Sydney's field comes from vehicles alone and Melbourne's from counters
  alone, and each says so; a vehicle's fullness never appears as a count of people on a street; the pulse logic
  finds real arrivals in recorded vehicle positions (the fixtures in `tests/fixtures`, and an hour of frames from each
  city's history that the orchestrating session copies out for it); and no sentence states an estimate as a count.

### Wave 3: crossing and waiting first, then counts contributed to the wiki

**X. Crossing and waiting.** With the cars' stop lines: when each arm of a junction runs, figures that wait and cross,
cars that queue. **W. People at rest and on the shore.** Parks, pitches, beaches and small craft, as areas.
**K. Counts contributed to the wiki.** The tally page and the path from a tally into `counts.json`. Each wants a plan
of its own once the first four parts are live and their faults are known.

### Size

A is half a day. C, S, G and L are a session each of the size of the natural-world plan's B or C. N, R and M are the
large ones: N because the bake must not change what it already makes, R because the look decides whether the work was
worth doing, M because it is the part most likely to be wrong in an interesting way.

## Orchestration

One session orchestrates: the one that wrote this plan, or another that Viveka names. It holds this branch, starts the
workstreams, checks what comes back and, once Viveka allows it, merges it here. It writes no workstream's code itself.

**Starting a workstream.** Each lettered workstream is one Opus session in its own worktree. A new worktree is cut from
`main` unless told otherwise, and `main` is Boston: cut it from this branch (`source_branch`), after the workstreams it
depends on have been merged here. The brief is short because the plan is long:

> You are workstream N of `docs/ACTIVE_TRAVEL_PLAN.md`. Read that plan in full, then `ARCHITECTURE.md`, `docs/CITIES.md`
> and the files your workstream names. Build what the plan sets out for N, to the contract, under its rules for every
> workstream. Where the plan and the code disagree, or the contract cannot be kept, stop and say so: do not change the
> contract yourself. Finish with `docs/active-travel/handoff-n.md` and a list of what you verified and how.

Add to it whatever has changed since the plan was written: which branches are merged, a decision of Viveka's, a
correction from another workstream's hand-over.

**Checked** means: the hand-over read against the diff; the contract kept; typecheck and the tests of both cities
passing; and what the hand-over claims seen again by the orchestrating session, in a browser where it is something a
visitor sees.

**Ready to deploy** means, further: this branch brought up to date with `sydney`; each city the piece touches looked at
in a browser by day, at dusk and at night; where tiles changed, the city rebaked, compared with its last bake so that
only what was meant has changed, packed and pinned in `deploy/cities/`. `docs/NATURAL_WORLD_PLAN.md` describes the rest
of a deploy and what has gone wrong in one.

**Permissions.** On 7 December 2026 Viveka gave this plan's orchestrating session permission to merge and to deploy,
as she had given the natural-world plan's on 5 December. It is the orchestrating session's and no workstream's. It
does not reach GitHub: nothing is pushed without her word. And it does not reach the look: a change to what a visitor
sees goes to her first as sheets, the figures before anyone else sees them, as the trees did, and what a deploy would
change that a visitor would notice is told to her before it goes. A piece is deployed when it stands on its own;
groundwork alone is not one.

## Rules for every workstream

- Work in your own worktree and commit to your own branch. Do not push, do not merge into `sydney`, do not deploy, do not
  connect to the server, and do not touch any `.env*` file. The main checkout at `/Users/viveka/living-sydney` runs
  Viveka's local Sydney on port 8800: leave its files and its server alone. Its bake caches (`.geo/`) may be read or
  cloned, never changed.
- Do not create accounts or keys, place orders, or write to anyone. What needs a key is built to lie dormant without it
  and is listed in `docs/KEYS.md` or `docs/MELBOURNE_KEYS.md`. What needs a letter is listed at the end of this plan.
- Read `docs/ADAPTERS.md`. No scraping behind logins, no browser identities, no contact details in requests, nothing
  made up; `t` is the provider's time. Each adapter exports a pure per-item function tested on samples in the feed's
  real shape.
- **Licences.** The sites are a free geowiki that paid tools may read. Take only CC0, CC BY, CC BY-SA (and mark what
  derives from it ShareAlike) or terms as open. Nothing non-commercial, NoDerivatives or unlicensed enters a table, a
  tile or the model's fit, however good it is; record it in the registry as `restricted` with the reason.
- **Truth labels.** A count is observed, as of its hour. A flow from the model is estimated: near a count it is given as
  a range with the model's measured record there, and with no count in reach it is given as a word, never a number. A
  figure is simulated. An inferred footpath says it is inferred. A vehicle's fullness is the vehicle's, not the
  street's. Nothing derived is shown as counted.
- **The site's words** (Viveka, 8 December 2026; set out under "Amendments"). A label says a thing once. No
  disclaimer after a statement, no sentence of the form "no X has Y" or "nothing does X", no needless "own". The
  truth labels above are kept by the one word that carries them, not by an apology added to it.
- **What stays out** (above) binds every adapter, table and bake step: no individuals, no cameras, nothing about who
  people are.
- **The look is Viveka's to judge.** Check a drawing against photographs of the real thing before showing it. Put
  before-and-after sheets in `docs/active-travel/sheets/` and wait for her verdict before anything a visitor would see is
  merged for deploying.
- **The cities are live.** No workstream changes what either city loads except on purpose: `SYDNEY_SOURCES` in
  `tests/city.test.ts` is edited by the workstream that adds a source, in the same commit. No workstream changes a
  tile the cities already have (`g`, `f`, `b`, `m`, `l`, `t`); one that touches the bake proves it with
  `tools/bake/compare_city.py`.
- A second running server asks the same providers the first one does. Use a spare port (8810 and up), keep runs short,
  stop it.
- **Production is smaller than this Mac.** The server runs on node 22 with `NODE_OPTIONS=--max-old-space-size=640`
  in a container of 1 GB, and a watchdog kills it if it blocks for 60 s (`Dockerfile`, `compose.yaml`). Anything
  the server will run that reads a large file, replays an archive or builds a table is run under that heap limit
  on real inputs before it is handed over, with the peak heap and the longest stretch that blocks reported. The
  first deploy of this plan was stopped by a cold start that no one had run so (8 December 2026).
- The pinned cities (Sydney `acfe1dcf21`, Melbourne `b83ba1c6b2`) and the bake caches they were made from are in the
  worktree `/Users/viveka/living-sydney/.claude/worktrees/precise-intersections-87ccf1`, under `web/public/<id>/city`
  and `.geo/`; the packed cities are in `/Users/viveka/living-sydney/release/`. Read them or clone them (`cp -cR`,
  which costs no space on this disk); never write there.
- Wave 1's five workstreams run at once. Each adds its tests in a test file of its own and keeps to the files its
  brief names; where two must touch one file (`web/src/live/layers.ts`, a registry file) each changes only its own
  lines.
- This Mac: port 8787 belongs to another app; `grep` is ugrep; quote globs under zsh; run `npm ci` first in a new
  worktree; the baked-city tests need a baked city in `web/public`; Docker is not installed. Develop the bake in a small
  box (`BAKE_BOX`), and run a full bake only to finish.
- Finish with `docs/active-travel/handoff-<workstream>.md`: what was built, what was verified and how, what was not,
  which keys and permissions it waits on, what sentence in the feed its data can support, and anything the next person
  must know.

## What Viveka will need to decide or supply

All twelve were answered on 7 December 2026. The answers come first, and the decisions as they were put follow.

| | Her answer | What follows |
|---|---|---|
| 1 | "Answered." | this session orchestrates, and may merge and deploy |
| 2 | "The plan is good, go with the proposed names." | people on foot and people riding on at first; the estimated layer off; the names as proposed |
| 3 | "One mark for several people is good." | as proposed |
| 4 | "Children at the bell is good." | as proposed; the contract gains `children` |
| 5 | "Scooters wherever we have the data or can guess; say which on tap." | scooters in both cities, each share marked counted, estimated or a guess, and the panel says which |
| 6 | "Crowd simulation from capacity is fine, just say that's what it is." | L and R build it, and the panel says a crowd is simulated from the fixture and the ground's capacity |
| 7 | "Yes, fetch the Opal files as well." | S fetches them |
| 8 | "Is there a question for me here? I'm happy with your plan." | none was left: the header is the Hub's own instruction |
| 9 | "I'll get a TableBuilder account and report back here with it." | G builds the gravity model now, made so that a table of journeys from home zone to work zone can take its place |
| 10 | "Begin with the visualisation, then add counts to the geowiki." | read as: crossing and waiting (X) first, then counts contributed to the wiki (K); people at rest and on the shore (W) after |
| 11 | "Words where nothing is counted. Unfold a longer explanation with the estimated figures if the user taps for source info." | the panel unfolds, as the contract now says |
| 12 | "Send the task to keep a week's tally to an Opus background session, effort set as low as practicable." | started that evening |

Decisions:

1. **Who orchestrates, and what it may do.** Answered on 7 December 2026: this session, and it may merge and deploy
   (under "Permissions" above).
2. **What a visitor sees first.** The plan puts people on foot and people riding on by default, as the cars are, and
   the estimated-flow layer off. The names are proposals.
3. **One mark for several people.** Beyond the distance at which a person is a pixel, the plan draws one mark for
   several and says how many. The alternative is to let people vanish with distance, as they do from a tall building.
4. **Children at the bell.** Drawing smaller figures near a school at 8:45 and 3:15 is the one place a figure says who
   someone is. It is true to the street and it is a choice.
5. **Scooters.** Drawn only where something counts them, which today is the City of Melbourne. Say if you would rather
   have none until both cities can.
6. **Crowds at events.** A ground that fills before a match and empties after it can be simulated from the fixture and
   the ground's capacity, labelled as the figures are. No source gives the attendance on the day.
7. **Large downloads.** Victoria's train counts are 2.8 GB for one year. The Census's small-area packs are 101 and 125
   MB. A week of the Opal assignment files for rail and bus is about 5 GB. RiderLog is 17 MB and unpacks to 844 MB. Each
   is fetched once and reduced to a small table. Answered on 7 December 2026: "The large downloads are fine." So S
   fetches the train counts and G the Census packs and RiderLog. The Opal files are fine for their size; whether
   they may be fetched at all is the next decision, and still open.
8. **The Opal files' header.** Transport for NSW's Opal bucket answers 403 to a plain request and 200 to one that names
   the Open Data Hub as its referrer. Answered on 7 December 2026. Viveka pointed to the Hub's Opal pages as fine to
   use, and the Hub itself asks for the header: the Data Browser resource of each of the five datasets (Opal Tap Data,
   and the rail, bus, ferry and light-rail Opal assignment models, read that evening through the Hub's own catalogue)
   says "To download the files programmatically, please remember to include referrer
   "https://opendata.transport.nsw.gov.au/" in the header request", and each is under "Creative Commons Attribution".
   So the header is the provider's instruction, the files may be used, and S copies that sentence into each record.
   The page she linked, Opal Trips - All Modes, is the monthly count by mode, already in the registry as
   `tfnsw-opal-trips-monthly` and fetched plainly; its notes link to the rail assignment model. What the files add is
   bus stops, and a usual fullness from the first day in place of the fourth week.
9. **A TableBuilder account.** Free from the Bureau of Statistics, and yours to open or not. It would give journeys to
   work from home zone to work zone by mode, and jobs by destination zone. Without it the model spreads each area's
   walkers and riders over the jobs in reach, which is the usual substitute.
   *The table, once the account is open* (G's reader is built and tested on a made-up export; no real one has been
   seen). One table a city, from the 2016 Census dataset that counts employed people by place of work (2016, not
   2021, whose Census day fell in lockdown). Rows: SA2 of usual residence, with SA2 of place of work nested under
   it, for Greater Sydney's 312 SA2s and Helensburgh, or Greater Melbourne's 309 and Portarlington and Clifton
   Springs. Columns: Method of Travel to Work, the two categories "Walked only" and "Bicycle". The count is
   persons. Export as CSV and save it as `.geo/dl/ends/tablebuilder/sydney.csv` or `melbourne.csv` in the checkout
   that runs the build, then run `tools/movement/ends.py` again. `docs/active-travel/handoff-ends.md` has the steps
   in full. The orchestrating session cannot type a password: she signs in herself, or exports the table herself.
10. **Which later part first:** crossing and waiting, people at rest and on the shore, or counts contributed to the
    wiki. The third makes data nobody has and suits the geowiki; the first makes the largest difference to how a
    street corner looks.
11. **Words where nothing is counted.** Outside the two central councils the plan has the panel say busy, steady or
    quiet and give no number, because a model of this kind is typically wrong by a factor of two where it has been
    checked and by more where it has not. The figures on the street still follow the model's number. Say if you would
    rather see the number with its range everywhere.
12. **A week's tally of fullness.** How the occupancy categories move through a peak is unmeasured. The orchestrating
    session can record it from your local Sydney server: one request for the snapshot every five minutes for a week,
    keeping counts by feed, line and category and nothing else. Say if you would rather it ran elsewhere or not at all.

Keys: none new. Only a server that holds your Transport for NSW key sees how full the vehicles are, so anything that
needs the live feed is run by the orchestrating session against a server that has the key. No workstream reads a key.

Letters worth writing, in order of what they would open:

| To | For |
|---|---|
| Transport for NSW, Open Data program | hourly counts and positions for its 123 walking and 240 cycling counter sites, as a file or an interface under the Hub's CC BY. The single largest gain: it would give Sydney counts outside one council, and perhaps a present. And the link-level estimates of the walking and cycling model built for it in 2024, which rest on phone and Strava data no open model can have |
| Department of Transport and Planning, Victoria | the bicycle counters since June 2024; boardings by tram stop and bus stop in time bands, as the station entries are published; when occupancy will return to the vehicle feeds; a licence for the Strategic Cycling Corridors |
| City of Melbourne, open data team | not a request but two fault reports on the transport activity counts. Rows since November 2026 have no geometry, because the source writes it with doubled braces. And from the 2 pm hour on 18 November 2026 every count line holds about a twelfth of what it held before, for every class, as if each hour now carried one of its twelve five-minute intervals; the City's pedestrian counters on the same streets did not change (workstream C's finding, `docs/active-travel/handoff-counts.md`) |
| Liverpool City Council | a licence for its camera counts, and whether the cameras still count |
| Merri-bek, Darebin and Stonnington councils | an export or a public address for their Eco-Counter totems, and a licence |
| City of Sydney | whether automatic counters will return; a licence for the ready-joined "summary" layers |
| Transport for NSW, sharing schemes; Neuron | shared e-bike trips by area and hour, aggregated; a token for Neuron's Melbourne feed |
| Waverley, Randwick, Northern Beaches and Sutherland councils; Surf Life Saving NSW; Life Saving Victoria | beach attendance by day; consent to show whether a beach is patrolled |
| Greater Sydney Parklands, Sydney Olympic Park Authority, Placemaking NSW, NPWS; Parks Victoria, Melbourne Water | counts at gates and on tracks and trails, if any are kept |
| Bicycle Network, and the councils that paid for them | Super Tuesday counts since 2017 under CC BY |
| ACARA | enrolments at New South Wales's non-government schools, for a use the My School terms do not cover |
| Transport for NSW | the terms file its Opal sample pages link to, which is gone |

Strava is not on the list. Its Metro product admits only bodies that plan, own or maintain infrastructure and forbids a
partner to distribute the data, and its heatmap's terms forbid collection.

No session writes to anyone: the letters are yours to send, or to ask for as drafts.
