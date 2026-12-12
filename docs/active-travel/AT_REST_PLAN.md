# People at rest: the plan (workstream W)

Viveka's ask, 12 December 2026: "people chilling, e.g. in parks". This is the later part the active travel plan names
"People at rest and on the shore" (`docs/ACTIVE_TRAVEL_PLAN.md`, "Later parts" and "Wave 3"): the same four parts as
the walkers, with areas in place of links. Written on `claude/active-travel-w-rest-8c422a`, cut from the plan branch at
ed77e22, after the walking layer went live (Sydney 66bff25d64, Melbourne 4c0c5a2616). The plan's "Rules for every
workstream" bind this part as they bind the others.

The first piece is people at rest in **parks**, by day and in the evening, in both cities. Beaches, pitches and the water
follow on the same contract (under "Later").

## What exists

**Areas.** OpenStreetMap, read from the bake's extract (`.geo/<id>/osm/city.osm.pbf`, ODbL):

- the areas: `leisure=park|garden|dog_park`, `landuse=recreation_ground|village_green` (the bake's class `park`, 169 km²
  in Sydney's box by the trip ends' count); `leisure=pitch` and `leisure=playground` inside them; `natural=beach`
  (2.6 km² in Sydney's box) for later;
- what people sit at or keep off: `amenity=bench|bbq|shelter`, `leisure=picnic_table`, `landuse=flowerbed`, water,
  roads, buildings, pitches and the paths of the `p` tiles;
- the trees already baked (`t` tiles), for shade.

Councils' layers add what OpenStreetMap leaves out, where they are open: the City of Melbourne's garden bed inventory of
2024 (17,721 beds, CC BY, read today) keeps people off its beds. Sydney's councils' open space layers are not checked
yet; OpenStreetMap stands alone there until one is.

**Rhythms and how long people stay.** VISTA 2022–25 (Victoria's travel survey, CC BY 4.0, unit records already
downloaded by workstream G) records 1,661 trips to a park with the minute of arrival, the minutes spent there and why.
Read today, weighted:

| | Weekday | Saturday | Sunday |
|---|---|---|---|
| Trips to a park, a resident a day | 0.043 | 0.059 | 0.107 |
| People in parks at the busiest hour, per 1,000 residents | 4 (5 pm; 7 pm in summer) | 12 (2 pm) | 17 (11 am) |

Half the visits last 35 minutes or less (the mean is 54). Half of the visitors walk there, half of those from within
540 m; of all visitors, half come from within 1.2 km and three quarters from within 3.9 km. Two thirds come from home.
Why they go: exercise 31%, the dog 22%, recreation otherwise 17%, accompanying someone 12%, social 5%, sport 3%, to eat
or drink 2%. Thirty trips start at work (eight arrive at noon): a lunchtime in the park is in the survey, thinly.
Sydney's survey has no hour and no park as a place, so Sydney borrows Melbourne's rhythm and rate, marked
representative.

**Weather, daylight and the calendar.** The present hour's reading already carries what this part needs: the kind of day
(a public holiday as a Sunday), sunrise and sunset, and the multiplier for walking for recreation in rain and heat
(`walk.recreation`). No new server code.

**Counts of people at rest.** None in either city, checked again today:

- Beachsafe's attendance field is empty and its terms forbid reuse (the plan's research); nothing new is published by
  Surf Life Saving NSW or Life Saving Victoria.
- The City of Melbourne publishes a bench sensor in Argyle Square (155,764 records to 2020) with **no licence**: it
  stays out, and goes on the letters list.
- Wikidata states no yearly visitors for any park in either box (asked today).
- Adelaide publishes yearly estimates of park land use by activity (CC BY 3.0 AU, 2012–13): another city, a check of
  level at most.
- Path counters inside parks count people passing, not staying: Hyde Park, Prince Alfred Park and Sydney Park in the
  City of Sydney's surveys; Royal Park, Powlett Park, Birrarung Marr and Alexandra Gardens in Melbourne's. They can test
  the rhythm (when a park is busy), not the level.

Letters to add to the plan's list: the City of Melbourne, for a licence on the Argyle Square bench data and for what
its "smart parks" sensors in Royal Park count; the councils and park trusts already named there (Greater Sydney
Parklands, Sydney Olympic Park Authority, Parks Victoria), for gate or lawn counts.

## The model

The number of people at rest in park `a` now:

```
N(a, now) = Σ over components c   K[c](a) × P[c](day, h′) × rest[c] × weather
```

- **Components.** *Residents*, visiting from home. *Workers*, visiting from work on weekdays. Visitors to the city are
  a later component (the survey counts residents only).
- **K, the catchment.** Each 100 m cell of residents (and of jobs, for workers; workstream G's arrays) shares its park
  visits among the parks in reach, Huff's way: in proportion to `area^α × (1 + d/d₀)^−g`, `d` the straight distance
  from the cell to each 20 m square of park. d₀ and g are fitted so that the distances the model sends people match
  VISTA's quartiles and ninth decile, divided by 1.3 to make them straight (Melbourne's fit: d₀ 100 m, g 2.5, out to
  30 km; it sends 29%, 53%, 78% and 92% of visits within the four distances, against 25, 50, 75 and 90). Sydney borrows
  Melbourne's. Workers walk at lunch: d₀ is half their trips' median, made straight (1.8 km), g 4, out to 3 km. α is 1,
  a guess, held until a count can test it. K(a) is the residents (or workers) whose visits go to park `a`. (The plan
  first had `exp(−β d)`; one parameter could not give VISTA's short half and long tail together.)
- **P, the rhythm.** People in parks at each quarter-hour per resident (or per worker), by kind of day, from VISTA's
  arrivals and stays; the hour `h′` follows daylight as the walkers' classes do (`daylight` 1), so the evening in
  summer is later than in winter, as the survey shows.
- **rest, the share at rest.** Of the time people spend in a park, the share spent sitting, lying or standing about
  rather than walking, running or playing: by purpose, a guess (exercise 0.2, the dog 0.3, recreation otherwise 0.6,
  accompanying 0.7, social, eating and waiting 0.9, sport 0.2), 0.4 over all. The walking layer already draws those
  who walk the paths, so the two together are the park's people. No source here measures this share: it is the
  model's weakest number.
- **weather**: the reading's `walk.recreation`, one with no reading.

**How it is known to be wrong.** The level per resident is the survey's, by construction, and nothing else. No count
anywhere tests how many sit in any one park. What can be tested: the rhythm against the path counters in parks; the
spread between parks against the yearly visits a park's managers publish, where they do (a check in the hand-over,
not part of any fit, since those reports carry no open licence). Known faults: the survey misses visitors to the city
and records a lunch bought at a café and eaten on a lawn as a trip to the café, so central parks at lunch are too
quiet; straight distance ignores the harbour, rivers and motorways; parks compete by size alone, not by shade, views,
water or cafés; Sydney's rhythm is Melbourne's.

## The drawing

- **Places, not paths.** The bake lays **places** in each park: spots for a group of one to four, at least 5 m apart,
  each with a heading and a rank. Off water, roads, buildings, garden beds, pitches, playgrounds, car parks, steep
  ground (over 30%) and the walking links (half their width, at least 1.5 m, and the 2.2 m a group spreads), and clear of
  tree trunks. The water's edge, the edges of lawns, a few metres off a path and shade under a crown rank first (shade
  less than the rest: on a mild day the lawns in the sun are full, and the map is seen from above), so a quiet park is quiet where people
  would actually sit. A park holds places for 1.6 times its busiest typical hour.
- **Who shows.** A place shows its group while its rank is under the park's fill now (`N / places' people`): the same
  people at the same spots for every visitor, as the walkers' hash is, with no memory.
- **Poses.** Sitting (legs out, legs crossed, knees up), lying on the back or the front, standing, built of boxes as the
  walkers are. A group sits facing in a loose ring; some groups sit on a rug; in a group of three or four one may stand.
- **Children** (Viveka, 12 December 2026: "Children under 5 should be in all the places children go, and families
  should have children in parks outside school hours, in holidays and a few outliers (tourists, truants etc)").
  Their share of the people in parks is VISTA's, by age group, over the trips to a park. VISTA is Victoria's survey, so
  Sydney's shares are Melbourne's, borrowed and labelled representative in `rest.json`'s `parameters`, as Sydney's bell
  times are (`school-days.json`, `bells.survey`):

  | When | Under five | School age |
  |---|---|---|
  | Weekend, public holiday, school holiday | 11% | 23% |
  | School day, 3:30 to 6 pm | 8% | 28% |
  | School day, 9 am to 3 pm | 9% | 2%, "a few" |

  VISTA gives the month and not the date, so a school day's hours in term cannot be told from a holiday's inside a
  month; the 2% is Viveka's "a few", not the survey's (it reads 13% with the holidays mixed in). The calendar is the
  States': `shared/movement/<id>/school-days.json` (NSW Department of Education's calendars, CC BY 4.0; Victoria's
  Important Dates, CC BY 4.0) and `holidays.json`, copied into `rest.json` so the page knows term from holiday with no
  reading; the reading's `school` and `day` win when there is one.
- **A family group** always holds an adult: member 0 is never a child, and no child is ever alone. A child is a group's
  member 1 to 3, chosen by the place's hash against the share for now, so the same places hold families on a Saturday
  and adults on a Tuesday morning. An under-five lies on the rug (a baby, a fifth of the under-fives where there is a
  rug), sits in a pram parked at its place, its handle toward the group (about one in seven with a rug, one in three
  without; one pram to a group), sits on the rug or the grass beside an adult (about a third), or stands 1.5 to 3 m off
  (the rest). A school-age child sits with the group or plays
  on the spot 4 to 10 m from it, in sight of the group: along a way the bake found clear, which crosses no road, water or
  building and stays in the park (the k section's flags, bits 4 to 7); where none is clear it sits with the group, and a
  toddler stands within 1.5 m. Places within 40 m of a playground are families' first: the bake marks them, and the
  page fills them with families before the rest. The bodies are workstream R's: R owns an adult's and a child's proportions and the pram (`figures.ts` `BODIES`,
  `PRAM`; `people-gl.ts` `BODY`), and W adds only the sitting and lying poses and the play on the spot, in files of its
  own (`rest-figures.ts`, `rest-gl.ts`) that import R's, so the map draws one kind of child and the two never change the
  same lines. A pose gives each bone's direction for an adult; a body takes its length from its own shares of its height,
  so a seated child sits as tall as its body puts it, not as a shrunk adult would. A child's skin is near its family's
  first adult's, as the walkers' under-fives are.
- **Distance and night.** Figures up close, marks beyond (the walkers' cards), none beyond the walkers' reach; shadows
  near the eye. At night the model brings few, and those near a lit path take its light.
- **A click** on a figure selects the park, never a person.

## The contract

A new kind of tile, **`s`** (staying), 1 km, beside the others, written by `tools/bake/rest.py` after the network and
the model. No existing tile changes, `p` included.

| Section | Type | Holds |
|---|---|---|
| `q` | int16 × 4 | each place: east, height and south in sixteenths of a metre from the tile's origin; heading in 1/65536 of a turn |
| `k` | uint8 × 4 | each place: group size (1–4) and pose seed; rank (0–255); area index in the tile; flags (bit 0 rug, bit 1 lit, bit 2 within 40 m of a playground, bit 3 faces the water, side by side; bits 4 to 7 the way a child may play, 1 + k for 2πk/15, or 0 for none) |
| `z` | uint8 × 8 | each area with places in the tile: residents' K and workers' K (each `2^(v/14) − 1`, as a link's volume); kind; basis and source index; the people its places hold in every tile (uint16); its area in hundreds of m² (uint16) |
| `u` | uint32 | each area's id: a 31-bit hash of its OpenStreetMap id, the same in every tile it reaches |

The tile's head carries the areas' names. **`rest.json`** beside `movement.json`, named in `meta.json` as `rest`, holds
the components' rhythms (96 quarter-hours for a weekday, a Saturday and a Sunday, people per resident or worker),
`rest` shares, the children's shares by band of the day, the school terms and public holidays, the sources and the
`how` a visitor unfolds. `meta.json` lists the tiles under `tiles.s`. Its `v` becomes a hash of the version before this
step (kept as `v0`), the s tiles and rest.json, so that a page holding the old files fetches the new; the bake's own
formula for `v` does not reproduce the live pins' versions, so the step does not recompute it.

Sizes, estimated before building: Melbourne's parks hold some 90,000 people at a Sunday's peak by the survey's rate and
20,000 on a weekday; at 0.4 at rest, 1.6 headroom and two to a group, 30,000 places a city, 8 bytes each: under 1 MB a
city before compression. The page keeps one instanced mesh a tile. Nothing runs on the server.

## The panel

Title: the park's name, or "A park". Then a word for now and the label, once:

- "Busy at this hour. Estimated by the model." (or Steady, Quiet; "Empty at this hour." at night)
- unfolded: "The model gives about 300 people sitting or lying here on a Sunday at 2 pm, from the homes and jobs within
  reach and Victoria's travel survey." In Sydney: "…and Victoria's travel survey, borrowed."
- foot: "Simulated".

## The first piece

Parks in both cities, end to end: the bake step (`tools/bake/rest.py`: areas, places, `s` tiles, `rest.json`), the
model inside it (catchments, rhythms), the drawing (`web/src/engine/rest.ts`, loaded with the people module, drawn
while "People on foot" is on), and the panel. Then sheets of Hyde Park, the Domain, Bondi Park, Prince Alfred Park and
Parramatta Park; the Fitzroy Gardens, Flagstaff Gardens, Catani Gardens on the St Kilda foreshore, Birrarung Marr and
the Edinburgh Gardens, before and after, beside photographs.

## Later

Beaches (sand, towels, umbrellas, the flags), with the lifesaving bodies' counts if a letter brings them; pitches on a
Saturday morning (players and the sideline), from the fixtures where a club publishes them; visitors to the city as a
component; the water (swimmers, paddlers, dinghies); benches.

## For Viveka

1. **Children in parks.** Answered on 12 December 2026 (under "The drawing").
2. **A layer of its own?** The first piece draws people at rest while "People on foot" is on. A separate "People at
   rest" layer is a line in the drawer.
3. **Benches.** The map draws no benches. People can sit on the ground only, or the map could draw the benches
   OpenStreetMap maps (a few thousand in each city), and seat people on them.
4. **Sydney's rhythm.** Sydney borrows Melbourne's survey for when and how long people stay. The alternative is to draw
   no one at rest in Sydney until a Sydney source exists.
5. **How full a park looks.** The model gives Hyde Park 85 people at rest on a Sunday at 2 pm and 25 at a weekday lunch,
   and the Fitzroy Gardens 62 and 18 (the sheets, `docs/active-travel/sheets/rest/`). That is fewer than a fine day
   shows: the model has no visitors from farther off, draws by a park's size alone, and misses lunch on the lawn. A
   council's or a park trust's visitor figures would set the level; until one comes, the map could draw the model's
   people times a factor she chooses (the sheets' forced section shows about five), or draw them as they are.
