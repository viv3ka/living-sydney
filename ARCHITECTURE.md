# Architecture

```
 public sources ──► adapters ──► store ──► SSE (1 Hz deltas) ──► browser
                       │           ├──► intelligence rules ──► observations
                       │           └──► SQLite: frames, events, env, health
 OSM · I3S · LiDAR ──► bake ──► 206 MB of compressed tiles ──► browser
```

## Choices

| Question | Choice | Why |
|---|---|---|
| Renderer | Three.js, WebGL 2, hand-written shaders | The look is the product. MapLibre and deck.gl assume a map; we wanted one lighting model over everything. WebGPU would narrow reach for no visible gain here. |
| City data | Baked binary tiles, not vector tiles | Official building meshes, LiDAR heights and draped roads need offline work. PMTiles would still need a tessellator in the client. |
| Transport | Server-Sent Events | One-way, proxies well, reconnects simply. |
| Server | Plain Node HTTP, `better-sqlite3`, `ws` | Three runtime dependencies besides Three.js and tsx. |
| UI | No framework | About 400 lines of DOM. Every feed string goes through `textContent`. |

## Bake (`tools/bake`, Python)

`tools/bake.sh` bakes the city `CITY` names (`shared/cities/<id>.json`; Sydney when unset, see docs/CITIES.md) into
`web/public/<id>/city/`. What it fetches and the rules that read it (materials,
landmarks, fresh and tidal water, default heights) are in `tools/bake/cities/<id>.py`; everything beyond OpenStreetMap, Overture and
Terrarium is optional there, so Sydney bakes without Boston's 3D model, LiDAR and street lights.
`BAKE_BOX=south,west,north,east npm run bake` bakes a small box for development, cached apart in `.geo/<id>/box-*`.

1. `osm_extract` reads the OSM extract, clipped to the bounds with osmium-tool when the city's extract is larger. `i3s_split` decodes
   Boston's official scene layer, welds, drops bottoms and duplicates.
2. `rasters` and `fill_dtm` mosaic LiDAR height-above-ground (2 m) and ground (10 m), filling gaps with Terrarium. A city without
   LiDAR can fetch a ground model of its own (`fetch_dtm`; Sydney uses NSW's 5 m bare-earth model), or else takes all its ground
   from Terrarium, which is a surface model in places and lifts a dense centre on its own buildings. Building heights then come
   from Overture and OSM tags. A building mapped in parts (OSM's `building:part`, which Overture publishes as building parts) rises
   part by part, each from its own bottom to its own top, and its outline stands only where no part reaches the ground: that is
   how Sydney's towers get their height above podiums mapped low or not at all. A building mapped under the ground (OSM's
   `location=underground`: a station's concourse beneath a park, a covered reservoir) is not raised at all (`underground.py`).
3. `bake` emits tiles, 18 processes, 5 minutes:
   - `g` ground 1 km: land cut to the true coast and terrain grid, land use, sidewalks, roads, rail; bridges follow LiDAR deck heights
   - `b` buildings, full meshes with names; `m` simplified; `l` 4 km far; `f` 4 km far ground; `t` trees (LiDAR canopy maxima, or
     without LiDAR OpenStreetMap's mapped trees and a scatter by land use; a city's own trees first, below) and street lamps
   - `p` the walking and riding network, 1 km (`tools/bake/paths.py`, written by `ptile.py`; below), once every other tile is written

   A `p` tile holds every link of the network whose midpoint (along the link) lies in its square kilometre; a tile with no
   link is not written, and `meta.json`'s `tiles.p` lists those that are. Its sections, in the codec's types
   (docs/ACTIVE_TRAVEL_PLAN.md, "The contract"): `v` (int16 × 4) every link's vertices in order, east, height and south in
   sixteenths of a metre from the tile's centre, and the distance along the link in quarter metres, measured in three
   dimensions; `n` (u16) each link's count of vertices; `e` (u32 × 2) the keys of its end nodes; `u` (u32) its id; `w` and
   `r` (u8 × 4) the typical week for walking and for riding: volume `v` (`2^(v/14) − 1` people a weekday, both ways), class,
   tide (the share heading along the link from 6 to 10 am, 128 even), and basis in bits 0-1 with the source in bits 2-7. And
   `d` (u8 × 8), each link's attributes:

   | byte | what |
   |---|---|
   | 0 | kind, 1 to 10: footpath, path, shared, cycleway, lane, street, mall, steps, crossing, track |
   | 1 | bits 0 walking allowed, 1 riding allowed, 2 one way for riders (along the link), 3 lit, 4 sealed, 5 bridge, 6 tunnel: below the street (since 10 December 2026 never a building's passage at the street), 7 riders walk their bicycles here (with 0 and 1 only) |
   | 2 | bits 0-1 mapped (2 its own way in OpenStreetMap, 1 from a tag on the street, 0 inferred by the bake); bits 2-3 the crossing (1 signalised, 2 marked, 3 unmarked); bits 4-5 the side of the carriageway it is beside (1 left, 2 right, of the way's own direction); bit 6 covered at the street (10 December 2026: a building's passage at the street, or a way tagged covered or indoor, never with byte 1's bit 6); bit 7 inside a station's fare gates (11 December 2026: a train station's paid side, never with byte 1's bit 1) |
   | 3 | the class of the carriageway it is beside plus one (0 motorway … 9 track, as `osm_extract.ROAD`), 0 if none |
   | 4 | width in quarter metres, 0 unknown |
   | 5 | grade in whole per cent along the link (int8) |
   | 6 | bits 0-1 what its start node is, bits 2-3 its end node (1 a station entrance, 2 a stop, 3 a wharf) |
   | 7 | 0 |

   Keys and ids are 31-bit hashes (the codec loses a u32 delta of 2^31 or more), so two link ends are one node when their keys
   are equal and their end vertices are the same point in all three coordinates; the bake snaps every node to one point. An
   id is unique within its tile, and stays from bake to bake while OpenStreetMap's way does. `shared/movement/ptile.ts` reads
   the tile on the page. Until the model's weeks are baked, every link carries a placeholder week (basis representative,
   source 0) from `paths.DEFAULT_WEEK`, by kind and the land use around it. A pedestrian street or square mapped as an area
   as well as a way has the area's width across it, and runs down its middle where nothing else is mapped across it. A
   walk-only link on a walk of at most 30 m between two riding links (`paths.push_gaps`, the model's rule) is opened to
   riding with bit 7 set: riders walk their bicycles there, and its placeholder week for riding is none. Byte 2's bit 6 (the
   contract's amendment of 10 December 2026) marks a link at the street under a building or a roof: a building's passage at
   the street (`tunnel=building_passage` with no level tag or one of 0 or over, which until then carried the tunnel bit), or a
   way tagged `covered` or `indoor` that is not below the street. A reader that ignores it sees a link at the street; nothing
   on the page or in the model reads it yet. Byte 2's bit 7 (the amendment of 11 December 2026) says a link lies on a train
   station's paid side (`paths.paid_mark`): behind its fare gates where the map's gates close it, else on its platform's own
   walked ways, since a platform is a paid area by the fare rules in both cities even where no gate stands. A routed walk
   crosses no such link. Riding links never carry it, and light rail's platforms have none. A reader that ignores it sees a
   walking link as before. The bake has no `highway=corridor`, elevator or platform way, so where a station's corridors lead
   to its gates, the map's own walk from the platform says whether the gates close it.

   Beside the tiles, `stations.json` (named in `meta.json` as `stations`) gives each station, stop group and wharf of
   `shared/movement/<id>/stations.json` that the bake can place the keys of the nodes people leave it by: `[{ "id", "nodes" }]`,
   found from its entrances, else its platforms in the timetable (never a stop for the buses that replace its trains), else
   its place (`paths.station_nodes`). A station's node that the paid side leaves with no way out (one only marked links
   meet, or one in a piece the mark cuts off) moves to the nearest node outside, walking through it, and one with none
   within 150 m is dropped where the station keeps another; a stop's or wharf's never lies there. A station's doors are the
   entrances of its own stop area in the map (`public_transport=stop_area`, its own where one of the area's names agrees
   with the station's): an entrance of the list that the map's stop areas give only to another station (or to one being
   built) is left out, and the station takes no node standing on one. Its own stop area's station entrances (tagged
   `railway=subway_entrance` or `train_station_entrance`, or in an entrance's role; not a lift's door with `entrance=*`
   alone) that the list lacks are doors too, each at its own node where that is on the walking network, else where its
   way meets the network (not one a corridor alone reaches, from inside a building). An entrance the map tags as under construction, disused or
   proposed (`construction:railway=subway_entrance`, `railway=proposed` with `proposed=subway_entrance`, ...) is no door,
   whoever's list it is on. A node stays on two stations' lists only where the
   map gives it to both; where it gives it to neither, on the list of the station whose platforms lie nearest. A train
   station's entry also carries `"platforms"`, a list of lines `[[east, north], ...]` in the tiles' metres (east as the
   tiles' east, north as minus their south), to a tenth of a metre: each of its platforms as the map draws it, its outline
   (closed: the first point repeated last) or its line, a platform its own stop area holds, or else one named for it; the
   walked ways on a platform stand in only where the map draws neither. Light rail's platforms are no
   station's, and a stop or wharf has none. A reader that ignores it sees the entry as before. Every node it lists is
   marked in the tiles as its entry's kind (a station's entrance, a stop, a wharf) unless the network had marked it
   already, so a pulse may start at any marked node an entry lists. Where a piece of the network holding a station's door
   is cut off from the rest but for the map's parking aisles and driveways, which are not walked otherwise, the shortest
   run along them is walked (`paths.aisle_up`).

   A tree is four int16 in section `t`: east, ground and south in sixteenths of a metre, height in tenths. Three optional sections
   beside it say, tree by tree, what it is and how that is known (`tools/bake/tree_hook.py`): `k` (u16) its taxon, an index into the
   baked city's `trees.json`; `q` (u16) its source in bits 0-9 (an index into `trees.json`'s sources), how its height is known
   in bits 10-11 (0 its source measured it, 1 another survey did from the air, 2 estimated; the panel never shows an estimate
   as a measurement), its basis in bits 12-13 (0 representative, 1 estimated, 2 observed) and where it stands in bits 14-15
   (bush, park, street), for the city's default mix; `c` (u8) its crown's width in half metres. A section of zeros is left out, but every tree tile baked since has `q`. A city's rules may hand the bake trees of their
   own (`TREES`, `TREE_SOURCES`, `tools/bake/cities/__init__.py`): every one of those is kept, however many a tile holds. A tree
   of the bake's own is dropped within 4 m of one of them, and where it stands in a park or the bush, within 20 m of one that
   stands in a park or the bush too: a council lists every tree in the parks it surveys, but not the gardens behind its
   streets. The bake's own fill what is left under a tile's cap of 5,200. A source may be a survey from the air
   (`kind: "aerial"`): its crowns have a place, height and crown but no species, pass under the same mask as the bake's own
   (roofs, roads, rail, water), give way to an inventory's tree within 3 m, or to one whose trunk stands inside the crown's
   radius (to 8 m) where the two heights agree within half and one and a half times, a tree taking one crown at most, and
   are otherwise kept as an inventory's are; where the survey reaches (`TREE_COVER`) the bake places none of its own. A
   vegetation map (`kind: "map"`, `TREE_POOLS`) gives pools of the species likely in each place, and each of the bake's own
   trees in a pool's cell takes one by weight, drawn with a hash of where it stands so that every bake agrees, its basis
   estimated and its source the map's community.
   `trees.json` (which `meta.json`'s `trees` says is there) lists the sources, with each one's kind, and the taxa,
   each taxon with the key of its row in the trait table (`shared/nature/trees.json`): its species' row, else its genus's, else
   none. A city baked before these sections (no `q`) loads and draws as it did, every tree representative; only its season is
   the city's own.
   Rivers' banks are drawn closer than OpenStreetMap's points give them (`tools/bake/banks.py`): moved to a survey's outline
   where a city has one (`fetch_banks`; Melbourne's is Vicmap's) and the two lie within 8 m, never under a road, a railway or a
   building, and then every gentle corner is rounded; corners sharper than 65 degrees (docks, weirs) stay.
4. `shore` (distance to land) and `shapes` (rail and bus lines with tunnels and viaducts).
5. `codec` rewrites every section as per-component deltas, zigzag and byte planes before gzip. That cuts the city by more than half,
   losslessly, and decodes in a worker in about 0.2 ms a tile.

Local frame: metres east and south of 42.3554 N, 71.0605 W, y up (`shared/geo.ts` mirrors `tools/bake/geo.py`).
Vertices are `SNORM16×4` + `UNORM8×4`, 12 bytes. Normalized formats matter: non-normalized ones are converted on the CPU by D3D and
Metal drivers and cost a factor of ten. Normals come from screen-space derivatives.

## Renderer (`web/src/engine`)

- **tiles**: distance-based LOD. Far 4 km tiles stay until near tiles have loaded; a per-tile 16-bit mask discards covered cells
  (integer bit tests, since floating-point powers of two are not exact on every GPU). All far terrain and skyline is fetched in the background after the first
  view, so no flight outruns the ground. Mid and far building tiles carry the real, vertex-clustered form of every tower, so the
  skyline never collapses to boxes. LRU eviction under a byte budget.
- **trees**: instanced, one crown mesh and a trunk, two levels of detail, each mesh indexed so the vertex shader runs once a
  corner, not once in every face that meets there (`docs/natural-world/handoff-trees-mechanism.md`, what the trees cost). A tree with a trait row (its taxon's, or one the city's
  default mix gives it by where it stands, `season.mix` in `shared/cities/<id>.json`) is drawn from that row: crown form, leaf,
  bark, the months it stands bare or, semi-deciduous, only thins, flowers and turns, read from a small texture the page fills from the date (`species.ts`). A
  city with no `season` draws every tree as Boston's always were: deciduous on one northern curve but a hashed seventh of
  conifers. In a city with a season of its own, a tile baked before trees had kinds draws that way too, but in leaf all year. A
  click on a tree names it and says how that is known, from the tile and `trees.json` alone: from an inventory, mapped from
  the air (its species not recorded, its height measured), or probably one species of the community a vegetation map puts
  there (with no height or crown, since those are the bake's own).
- **people** on foot and on wheels (`people.ts`, `people-plan.ts`, `people-gl.ts`; `docs/ACTIVE_TRAVEL_PLAN.md`, part 4 of the
  design): simulated, never observed. They are loaded only in a city whose `meta.json` lists `p` tiles (a city without them
  loads, draws and costs what it did; the module is a chunk of its own, handed three.js by the page). Each link carries
  streams (a direction, a kind: walker, runner or rider, a speed), and each stream a lattice of places a fixed gap apart that
  slides along at its speed and repeats every hour, by the wall clock, so every visitor sees the same people in the same places.
  A place holds a person when a hash of it falls under the stream's density now, from the link's week (its flow, rhythm and
  tide) and the reading `movement`; nothing is remembered between frames. A slot is one float; streams, pieces and stretches
  are read by number from two float textures a tile. Up close the nearest places are figures (boxes that walk, run or pedal,
  with lamps on bicycles at night) chosen on the CPU as the trees' nearest are; beyond, cards a person tall; further, one card
  for 4 people, then for 16 (`GROUP`, decision 3), the coarser places being every fourth and sixteenth of the finer, so nothing
  jumps. The cost is the number of places the lattice is worked out for, nearly all of them empty or out of view, so a tile's
  slots are kept in cells 250 m a side, each culled and given its stride on its own; no one under 4 pixels tall casts a shadow. The flow layer draws each link as a ribbon at least 2.4 pixels wide, coloured on a log scale by its people an hour now, and is built for a tile the first time it is turned on. A click finds the link, never a person, and the panel says what is known of its flow in its basis's words: where nothing is counted a word and no number, with the model's figure, what it rests on and its record at counted streets one tap further (decision 11).
- **ground**: one shader for all surfaces. Overlays use painter's order with no depth writes. Lane markings, a hierarchy of street
  light (arterials bright, side streets dim, park paths dark) and representative cars are procedural.
- **buildings**: facades, windows and occupancy by hour are procedural; the form is measured. Beyond window range a facade still
  shows its floors as bands, lit floor by floor at night. Named landmarks from the City's model get their known material
  (the gilded State House dome, the Hancock's mirror glass, white steeples, the CITGO sign).
- **water**: drawn after the land, so hidden water costs nothing. The city is rendered a second time, mirrored about the waterline
  at half resolution on alternate frames, and the water reflects it: once as a wave-broken mirror, and again as long columns that
  only true light sources throw toward the viewer. No shader features that depend on `flat` interpolation: Direct3D emulates them
  with geometry shaders.
- **sky**: solar and lunar ephemeris drive light; observed cloud, visibility, precipitation, snow depth, wind and tide bend it. With `?clouds=shadows`
  a volumetric deck (`web/src/engine/clouds/`, from Cloud Lab) thinned to the observed cover casts the cloud shadows, through a 2D
  cloud map that `cloudShadow()` and `cloudCover()` read; stills can march it in full ([plan](docs/VOLUMETRIC_CLOUDS_PLAN.md)).
  City lights come up through sunset.
- **post**: HDR scene → AO → bloom → grade (AgX) at an internal resolution, then a contrast-adaptive sharpening pass resamples to
  the display's full resolution. The canvas always matches the display; a pixel budget per tier decides the internal size.
- **device**: four tiers set reach, density and the pixel budget. The frame loop sheds internal resolution in small steps before
  it ever drops a tier, and climbs back after a calm spell. Software rendering, missing WebGL 2 and repeated context loss get a film.
- The shadow map is fixed in the world and redrawn only when the view, the sun or the loaded city changes.

## Live client (`web/src/live`)

- **fleet**: each fix is projected onto its route; the displayed position chases the latest fix over one reporting interval, so motion is
  smooth and lags by about that much. Aircraft and vessels dead-reckon from reported velocity for at most 25 s.
  Nothing is extrapolated along a route beyond the last report. Underground trains are drawn translucent, as if the
  ground were glass (`depth.ts`): after the land and water and before decks, buildings and trees, which hide them as they hide the
  street. Each car's outline lies on the ground above it, with lines dropping to its roof; the underground view (`U`) draws them over
  everything. Sydney Metro's depths are its stations' published ones,
  straight between (`tools/bake/tunnels.py`); other tunnels are a rule of thumb, 12 m down. None is surveyed.
  A bus is always on a line, and only its distance along it comes from its fixes: their sideways error is thrown away. The
  line is its route's shape (any of its route number's, when the bake lacks its route id), its corners rounded into curves;
  off it, any bus line that runs by both its last place and its new fix; failing that, one laid between them, round the
  corner where its headings meet, or along the road under its fix where it stands (a standing bus's reported heading is
  noise), ending on a road. A standing bus faces along the road under it wherever its line runs within 30 degrees of it, as a
  bus at a stop stands by the kerb, though a route's shape runs a little askew. Where a line passes the same street
  twice (up to a terminus and back), a fix is matched to the pass that runs the way the bus goes, and where it is drawn to the
  same pass; a line that would still send it further than 2.5 times straight and faster than 25 m/s is the wrong one for that
  fix, and it goes off it. A bus that has to go faster than a bus could (1.3 times its reported speed, or 20 m/s) to reach
  where it really is, after a gap in its feed, still goes there as fast, but drawn see-through, as faint as it is implausible
  (`faintMat`, which unlike a ghost stays behind buildings). So is any vehicle whose place is worked out, not reported (basis
  `estimated`: the trams `tramtracker-web` gives no position for). A bus drives in the lane by the left
  kerb, at a distance from its line that the line's LaneLine (`engine/lanes.ts`) reads off the roads the ground tiles draw,
  every 10 m each way, averaged over 30 m so the lane moves across as gradually as a road widens; shapes.json's `kerb`
  stands in where the ground has not loaded.
  Nearby buses keep out of each other's way: a stopped bus stands in the kerb lane, a later one behind it, and a moving
  bus passes in an inner lane, or a lane's width out where there is none; it changes lane, and queues, along its line. A train's cars each hang between their two ends
  on the track, and a timetable shape's out-and-back spikes are dropped as it loads (`live/despike.ts`), ferries' excepted.
- A selected building can have what is about it hidden (`web/src/engine/focus.ts`; `I`, or Hide in its panel): what stands between
  it and the eye, every other building, or all but the landscape, trees included. A tile's buildings are told apart by their runs of vertices
  (`lots.ts`), so a bake must go on writing each building's vertices together.
- **world**: glyphs with zoom thresholds and screen-space de-collision; venue light when an event is on.
- **Exaggeration:** models grow as you zoom out so they stay legible. Aircraft altitude is compressed above 250 m.

## Server (`server/src`)

- **Adapter** = `{ id, intervalMs, poll | stream }`, discovered from the file system. It gets a context, never the store.
- **Runner** schedules with jitter, backs off exponentially from at most a minute, honours `Retry-After`, uses conditional requests,
  tracks latency and newest observation, and marks quiet sources stale. A failing adapter cannot affect another.
- Every polled source keeps its last good result in SQLite, so a restart neither blanks the city nor re-polls everyone, even while the
  source is down. It is kept for 48 polling intervals, but at least a day and at most a fortnight (`holdMs`), marked stale, with its
  real times; from sources faster than five minutes nothing that moves is kept, since a bus is not where it was.
- A reference table an adapter keeps (`cacheSet`: generator lists, airports, satellite orbits) stays in SQLite for a fortnight past its
  time. If a poll fails, the old table is lent for half an hour at a time while the source is asked again, and the Sources panel says so.
- **Streams**: each delta is deflated once with a full flush and the same bytes go to every viewer, so cost barely grows with the audience.
- **Guard**: per-visitor token buckets (IPv6 by /64), stream caps, a small gate around history and image work, body caches, header and
  request timeouts. History is served in aligned five-minute blocks that a CDN can cache. A watchdog thread restarts a stalled process.
- **Store** holds the normalized entity, event, env and observation maps, a grid spatial index, and coalesced per-field patches.
- **History**: a gzipped frame of every moving thing each 15 s (about 100 MB a day), events, env, observations. Limits in `.env`.
- **Intelligence** (`intel/rules.ts`): rules run every 20 s and emit short sentences marked *observed*, *correlation* or *inferred*, with
  evidence ids. Baselines are running means kept in SQLite. No LLM is involved.
- **On demand**: departures for one station and camera or radar images are fetched through a shared cache. The image relay serves only
  URLs that live data currently references, or a ship's record does.
- **How still vessels lie** (`adapters/sea/_berths.ts`): most small craft report no heading. One with clear water all round it points
  into the wind; one that would strike a pier, pontoon or shore as it swung is made fast, along the edge or end-on to it, as fits what
  `shared/berths/<id>.json` maps there and where AIS says its antenna is. `props.lies` marks a heading worked out so. Every hull is
  placed by its middle, not its antenna.
- **Ship records** (`adapters/sea/_ships.ts`): the AIS feeds queue each named ship, and the `wikidata-ships` adapter looks it up in the
  background (Wikidata by IMO number, or by MMSI and name; Wikipedia and Commons for text and a photo), keeping records for weeks.
  A ship with a record carries `props.wikidata`, which puts a More info button in its panel; `/api/ship?q=` answers from what is kept,
  so a click never reaches Wikimedia.

## What is not observed

Cars on streets (labeled simulated), people on foot and riding (labeled simulated; where a count or a model says how many pass, the panel says which), window lights, street-lamp pools outside Boston, tree species outside council inventories
(estimated from vegetation maps where shown, and labelled so), the species of a tree mapped only from the air, and the kind,
size and place of every tree no inventory or survey gives (each drawn from the city's default mix), the grass's season (a curve set by hand), roof pitch of small houses outside Boston, and lane
counts where OSM has none. These are representative and never presented as data.

## Failure behaviour

Provider down: last good data stays, marked stale, across restarts too, then expires. A site the build tools download from down: our own
copy of its file is used, if one is kept (`tools/archive.py`). Server down: the city keeps rendering, the status line says so, and the client reconnects
with backoff to a fresh snapshot. Slow client: dropped and resynchronized. SQLite unavailable: live view continues without history.
