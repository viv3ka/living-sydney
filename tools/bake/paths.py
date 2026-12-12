"""The walking and riding network, baked as `p` tiles (docs/ACTIVE_TRAVEL_PLAN.md, "The design", part 1, and "The contract";
workstream N). bake.py calls `bake(B, OUT)` with itself once its own tiles are written, and lists what comes back in meta.json's
tiles as `p`; nothing else in the baked city changes. ptile.py packs each tile and refuses what breaks the contract.

A link comes from one of three places, and says which (`mapped`: 2 its own way in OpenStreetMap, 1 a tag on the street, 0
inferred here):

- Mapped paths: OpenStreetMap's footways, paths, cycleways, steps, pedestrian streets, tracks and crossings, with who may use
  them and what they are like from their tags. A pedestrian street mapped with its area takes the area's width
  (`widen_malls`); a footway or path across a plaza takes the plaza's room across it (`plaza_room`).
- Footpaths beside streets: where the street's `sidewalk` tags say so (1), and else beside every street the city draws a
  footpath casing for (classes 2 to 5, not links; docs/INTERSECTIONS.md), in the middle of the casing: 1.1 m beyond the kerb
  (0.85 m on residential streets), 2.2 m wide (1.7 m). Inferred (0) unless tagged. No footpath is inferred along a stretch where
  a mapped path runs beside the street on that side, from 3 m inside the kerb to 9 m beyond it (it is the footpath: COVER_BAND),
  on the median side of a divided road, or where the tags say `no` or `separate`.
- Riding on the carriageway: every carriageway a bicycle may use carries a riding link for each direction it may be ridden,
  RIDE_IN in from the kerb on the left of that direction, kind `lane` where a lane is mapped on that side and `street`
  otherwise, one way. A riding link tapers into the centreline over the last TAPER metres at each end of its street, so that
  the links of every street that meets there share one node. On a street with no footpath on that side (a service lane, or
  `sidewalk=no`), people walk on that edge too, though not in a tunnel or under cover (BURIED) unless its tags say people
  walk there (`buried`), nor along a multi-storey car park's drives and covered levels (`car_park_ways`), nor along a
  service way with a mapped path beside it (`footway_beside`) where the network's walks keep without its edge
  (`unwalk_beside`). A motorway or its ramp carries riders only where its tags say bicycles may go, and not where the
  State's bicycle network calls it Vehicle (motor) Only (MOTOR_ONLY), nor a ramp that leads only onto or off one
  (`motor_only`).

Crossings join the two sides of a street: the crossings the junction step keeps (junctions.py), and at every junction an implied
crossing of each arm just beyond the corners, unless a mapped crossing is near. At a junction the footpaths of neighbouring arms
meet where their lines cross; one that meets none stops where the other street's footpaths run. A footpath, crossing or corner
left with a loose end is joined to the nearest walking link within a few metres that it does not already meet.

The State's bicycle network (Transport for NSW's, matched by place; Victoria's, which names OpenStreetMap's ways) renames a
riding link's kind where the two disagree: its on-road names the riding links on the carriageway, its off-road names the mapped
paths, though a path its tags close to walkers stays closed to them where the State calls it shared. Every disagreement is counted in the log, those followed and those kept. Station entrances, stops and wharves are nodes of the network: an entrance where OpenStreetMap maps one, else the
platform (or the station) at its nearest point on the network.

Heights are the bake's: the ground as drawn (height(), flat triangles, rounded up to 1/16 m as overlays are) with a vertex
wherever the ground's slope changes enough to matter, and on a bridge the deck's profile (PROF). A link in a tunnel lies at the
ground's height and says it is in a tunnel. A link is at most 500 m long measured up and down as well as along. Every node is one point in all three coordinates, on the 1/16 m grid the tiles
quantise to, so two link ends are one node exactly when they are the same point; its key is a hash of that point.

The default week (`w` and `r`, basis 0 representative) comes from DEFAULT_WEEK: placeholders, so that the page has people to
draw before the model (workstream M) writes its weeks.

  python tools/bake/paths.py state GEO STATE      run the bake's preparation for GEO and keep what the network needs (development)
  python tools/bake/paths.py tiles STATE OUT [south,west,north,east]   bake p tiles from a kept state, into OUT/p (development)
  python tools/bake/paths.py inputs GEO           fetch the State's bicycle network and the council areas into GEO/paths
"""
import collections, json, math, os, pickle, re, struct, sys, time, zlib
import numpy as np
import shapely
from shapely import STRtree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptile
from conform import tri, split_line

T0 = time.time()
def log(*a): print(f'[paths {time.time() - T0:6.1f}]', *a, flush=True)

# ------------------------------------------------------------------ parameters
CASING = {2: (2.2, 1.1), 3: (2.2, 1.1), 4: (2.2, 1.1), 5: (1.7, 0.85)}   # class -> (footpath width, its middle beyond the kerb):
                                                                          # bake.py's casing is 4.4 m wider than the road, 3.4 m on residential
DECK_FOOT = (1.5, 0.75)        # on a bridge the deck is 3 m wider than the road (bake.py), so a footpath 1.5 m wide each side
TAGGED_FOOT = (2.2, 1.1)       # a footpath the street's tags give, beside a street with no casing
RIDE_IN = 1.0                  # a rider keeps this far in from the kerb (or the edge of a service lane)
TAPER = 8.0                    # metres over which a riding link leaves its edge for the junction's node
SAMPLE = 8.0                   # how often the side of a street is tested for a mapped footpath beside it
COVER_BAND = (-3.0, 9.0)       # a mapped path from this far inside the kerb to this far beyond it, running with the street,
                               # is its footpath: footways are often mapped a metre or two inside the kerb the bake assumes
COVER_MID = 1.0                # but the test comes no nearer the street's middle than this, so one side's footway never
                               # stands for the other's, however narrow the street
COVER_ANGLE = math.cos(math.radians(35))
CORNER_SEP_FOOT = True         # on (10 December, round 18, the corner rule as decided): with CORNER_OWN 'mapped', `on_mapped` counts a side tagged sidewalk=separate as
                               # walked on a mapped footway only where one lies along it (the footpath test's reason 1 at a
                               # sample within SEP_REACH of the junction); a main road tagged separate on a side where no footway
                               # is mapped kept the side street off the main piece (Melbourne, -37.89948, 145.34704)
SEP_REACH = 20.0
CORNER_MEDIAN = True           # on (round 18, the corner rule as decided): with CORNER_OWN 'mapped', `on_mapped` counts a divided road's median side (the
                               # other carriageway running the other way within MEDIAN_REACH beyond its kerb: reason 2) as not
                               # walked, whatever its tags (Oxford Street's `sidewalk=left` at Rosebud Lane, the right its median)
CORNER_GUARD = True            # on (round 18, the corner rule as decided): a corner across a street's own mouth that CORNER_OWN 'mapped' leaves out is laid
                               # as before where leaving it out cuts something off or lengthens a walk by more than CORNER_DETOUR
                               # metres (`corner_guard`: the network built with them all left out, and again with them all
                               # laid, compared as the reader's check does near each); then built a third time
CORNER_PROBE = False           # set by `build` for CORNER_GUARD's second build: the corners 'mapped' would leave out laid, marked
CORNER_NEAR = 40.0             # the guard measures from the places the two builds differ within this far of a corner left out
CORNER_WALK = 250.0            # to every node within this walk, before: as far as the reader's check reaches (at 120 m, three pairs
                               # of dead ends in Melbourne, 159-182 m apart by city8's walk, were cut apart unmeasured)
CORNER_DETOUR = 30.0
CORNER_KEPT = set()            # the corners `corner_guard` keeps (the junction's middle and the arm's angle), for the second build
MEDIAN_REACH = 25.0            # a one-way carriageway with another running the other way this far beyond its kerb has a median there
MEDIAN_ANGLE = math.cos(math.radians(25))
CLUSTER = 20.0                 # junctions joined by a street this short are one junction (a divided road's, or a staggered one)
CORNER_REACH = 35.0            # the footpaths of two arms meet where their lines cross, within this far out
CORNER_GAP = 12.0              # or, if they do not cross, are joined when their ends are this close
CORNER_OWN = 'mapped'          # (round 18, the corner rule as decided, with CORNER_SEP_FOOT, CORNER_MEDIAN and CORNER_GUARD; True
                               # before) and a street's two sides across its own mouth, where no other arm has a footpath of the bake's
                               # touching the junction. Such a corner lies along the middle of the other street's carriageway
                               # (Comber Street and Rosebud Lane at Oxford Street, Paddington, whose footpaths are mapped), but
                               # off it cut 36 pieces (9.2 km) from Sydney's main walking piece in n15: where the other street is
                               # walked on its edges, the corner was what met them. On until a narrower rule (handoff-network.md, 10 Dec)
                               # 'mapped': left out only where each other arm is walked on mapped footways (`on_mapped`), measured
CROSS_BEYOND = 1.0             # an implied crossing stands this far beyond the farther of its arm's two corners
CROSS_NEAR = 25.0              # a mapped crossing this near the junction on an arm stands for the implied one
LOOSE = 10.0                   # a loose end of a footpath, crossing or corner is joined to a walking link this near
STOREY_JOINS = True            # on (round 28, after, for city15): the bake lays no join between two mapped paths drawn flat (no stair,
                               # escalator, lift or ramp: `storey_of`) whose level tags share no level and lie STOREY_APART or more
                               # apart (`storey_gap`): city14's Domestic Airport join, 9 m from a stub at -3 to P1 at 0. Loose ends,
                               # the cut-off and beside steps' joins (`joiner`) and join_apart's; each refusal screened at the end for
                               # the piece it leaves off the main one, and the joins laid one storey apart listed (`storey_screen`)
STOREY_APART = 2.0             # storeys
WATER_NEAR = 10.0              # but across water (a waterway's line, a drain or ditch, a water area's edge) only where a bridge
                               # or culvert carrying a road or path over it, or a pier, lies this near where it crosses
                               # (`water_crossings`): of such joins in Sydney 47 of 104 have one within 5 m, 54 within 10, 57
                               # within 15; in Melbourne 25, 34 and 34 of 42. The rest, a median 105 and 55 m from one, are
                               # mostly steps down into the water and paths joined across a creek with nothing mapped to carry them
OWN_STREET = ('f', 'c', 'x', 'j')   # the bake's own lines along a street (sources): footpaths, corners, implied crossings and
                                    # the junction step's. A join between two of them may cross a creek (CREEK) where a
                                    # carriageway crosses it within WATER_NEAR: the street is the bridge, mapped or not
CREEK = ('stream', 'drain', 'ditch')
LOOSE_WATER = True             # a loose join across water only near a bridge, culvert or pier (above); off, as before ce0fbe8
CREEK_END = True               # a creek whose mapped line ends within WATER_NEAR of a carriageway (into a culvert under it, or
                               # stopping short beside it) counts as crossed by it there, at the line's end
LOOSE_RAIL = True              # a loose join across a railway's track on the ground is refused unless it is a crossing (`rail_judge`)
BELOW_PATHS = False            # measured, off: LEVEL_BURIED and BURIED_UP take only ways of class 8 and over (paths, steps,
                               # footways), so a street tagged wholly below ground (a road in a cutting, a lane into a building) is
                               # walked at the street as before; but one that shares a node with a way of class 8 and over laid
                               # below stays below, followed street to street (`laid_below`; it does not keep Wynyard Lane, which
                               # shares none with the George Street passage)
LEVEL_BURIED = True            # on (10 December, round 17, with BURIED_UP): a way whose level tag is wholly under 0 (`below`) is
                               # laid as in a tunnel, as one tagged tunnel is: drawn with the tunnel flag, joined and noded only
                               # with lines underground. An indoor passage of an underground station tagged level -3 and no tunnel
                               # was laid on the ground
PLAZA_SPINE = True             # on (10 December, round 17): a pedestrian area (S['AREAS'] class 'plaza') of PLAZA_MIN m² or more,
                               # met by walked links at two or more points, two of which see each other across it and walk more
                               # than PLAZA_GAIN metres farther round than straight, is given a line down its middle (its
                               # skeleton: `spine_graph`) joined to each point (`plaza_spines`). Left out: an area on a bridge or
                               # deck, in a tunnel, or whose level differs from the ways that meet it (its tags from
                               # S['PLAZA_TAGS']: `plaza_tags`, read from the extract when the state has none; a link that meets
                               # it off the ground)
PLAZA_MIN, PLAZA_NEAR, PLAZA_GAIN, PLAZA_MAXP = 50.0, 1.5, 30.0, 150
PLAZA_ALONG = 0.5              # a stretch of an area's middle this near a walking line on the ground already is not laid
SPUR_K = 1.5                   # a branch of an area's middle shorter than this times its half width at the fork is a spur
LOOSE_TWICE = False            # measured, off: join_loose runs a second pass over the ends its first left loose, the joins the
                               # first laid among the lines they may join (the first's tree is fixed before it lays any), and
                               # lines counted as met already only where they share a node (`loose_joins`' by_node)
ENDS_ON_LINE = False           # off (round 19, to be measured): `attach_ends` joins an end that lies on another walking line
                               # between its ends, within 1e-6 m (the 0.1 mm it counts as on it), where that line has no end or
                               # cut there. `node_crossings` tests by exact arithmetic, and an implied crossing's end, put on a
                               # footpath's line 1 m past its end (CROSS_BEYOND), is 7e-13 m off it: neither cuts the footpath, and
                               # the crossing ends 1 m from the footpath's end without meeting it. With CORNER_OWN 'mapped' a street's
                               # footpaths stop short of the mouth a corner left out had crossed, and in city9 Duntroon Avenue's
                               # north footpath, 311 m, was left a dead end at Babbage Road (-33.78028, 151.19544), 642 m round by
                               # the walk from the crossing's end 1 m away
BURIED_UP = True              # on (10 December, round 17, with LEVEL_BURIED): a piece off the main one that holds a way wholly
                               # below the street (`below`) is joined from its node nearest the station's nearest entrance (an
                               # `entrance` stop whose node is on the main piece, within BURIED_REACH) to that entrance's node, by
                               # a link laid in a tunnel, as a lift's shaft, its source a stop's connector's (`s`). LEVEL_BURIED
                               # cut 24 pieces of station passage, 1.7 km in the two cities, that the map leaves with no way up
BURIED_REACH = 150.0           # metres from a piece below the street to the entrance it is joined to
BURIED_PAID = True             # on (10 December, round 20): BURIED_UP lays no join to a piece that holds a way of a train station's
                               # paid side where the map's gates close it (`paid_sides`: round 16's walk from the platforms on the
                               # map's walked ways, corridors too, stopping at gates, that reaches no street). Such a piece is
                               # left as it was before city8. Where no gate is mapped (Town Hall in Melbourne), or the walk gets
                               # out, it is joined as before. city8's join of 32.0 m at Flinders Street's Swanston Street corner
                               # crossed the gate line into the paid side
BELOW_FLAG = True              # on (10 December, round 21): the tunnel flag says a link is below the street (`below_street`). Every
                               # link the bake lays between two nodes below carries it (city9's joins at the foot of Town Hall's
                               # escalators by City Square, 2 to 3 m between three flights of steps in a tunnel, did not), and so
                               # does a way under cover on a negative layer with no tunnel tag and no level tag (a road or path
                               # under a building). A way up (a level from below to 0 or over) and a join from below to the street
                               # carry none. Flags the map gives a way already are kept
COVER_INSIDE = True            # on (10 December, round 22, for city11): for BELOW_FLAG a `covered` tag puts a way under cover only
                               # where COVER_SHARE or more of it lies inside a building's outline (S['COVER_IN'], `covered_inside`).
                               # A way tagged covered under a bridge, a viaduct or a higher way is at the street (city10 flagged 30
                               # such ways in Sydney, the Western Distributor's ramp under its viaducts among them). `indoor` puts
                               # a way under cover wherever it lies
COVER_SHARE = 0.5              # the share of a covered way's length that lies inside buildings' outlines for COVER_INSIDE to keep it
PASSAGE_STREET = True          # on (10 December, round 23, for city11): a building's passage at the street (`street_passage`:
                               # tunnel=building_passage with no level tag or one wholly 0 or over) carries no tunnel flag, whatever
                               # its layer: the flag says only that a link is below the street. In city10 it had the flag from its
                               # tag: 470 links in Sydney (9.35 km), 112 in Melbourne (2.43 km)
COVERED_BIT = True             # on (10 December, round 23, for city11): byte 2's bit 6, "covered at the street" (`covered_street`),
                               # on every link without the tunnel flag of a way under cover: a building's passage at the street, or
                               # a way tagged covered or indoor. Nothing on the page or in the model reads it yet
BELOW_JOINS = ('l', 'k', 's', 'b', 'm', 'a')   # the bake's joins and connectors (sources), which take their level from their ends
PAID_WALK = ('footway', 'steps', 'corridor', 'pedestrian', 'path', 'elevator', 'platform', 'cycleway', 'living_street')
PAID_NEAR = 600.0              # metres about a train's platform within which the map's walked ways are read for the walk
PAID_OUT = 400.0               # a walk from a station's platforms that reaches a node this far from all of them has got out
PAID_MARK = True               # on (11 December, round 25, for city12): byte 2's bit 7, "inside a station's fare gates" (`paid_mark`):
                               # a train station's paid side, behind its gates where the map's gates close it, else its platforms'
                               # own walked ways; never a riding link, never light rail's. No routed walk crosses it. A station's
                               # door it leaves with no way out moves (`paid_doors`), and a stop's or wharf's door never takes such
                               # a node. The bake has no highway=corridor, elevator or platform way (osm_extract.ROAD): where the
                               # corridors lead to the gates, the map's own walk says whether they close the platform
PAID_GATE_NEAR = 0.3           # metres: a walking link whose line passes this near a gate node passes the gate (a gate link)
PAID_DOOR_MOVE = 150.0         # metres a station's door may move through the paid side to a node outside it; one further is
                               # dropped where its station keeps another door
STOP_AREAS = True              # on (11 December, round 27, for city13): a station's doors are the entrances of its own stop area.
                               # An entrance the map's stop areas hold (public_transport=stop_area, `stop_areas`), none of them the
                               # station's own (`area_owners`), is not its door, nor is a node standing on one; and a door is on
                               # two stations' lists only where the map gives it to both (`shared_doors`). Round 26's lists gave
                               # Gadigal five of Town Hall's entrances and two of Museum's
AREA_NAME = 0.85               # a stop area is a station's own where one of its names and the station's, shorn of the words for
                               # the mode and the station (`station_name`), agree this well (difflib's ratio: the map's
                               # 'Parliment (Train)' and Parliament, 0.95; 'Sydney Olympic Park Metro' and Olympic Park, 0.77)
                               # or one begins the other at a word, and the area is not of light rail or trams alone (Westmead)
AREA_NEAR = 800.0              # metres from the middle of a stop area's entrances to the point of a station that may own it
ENT_AT = 3.5                   # metres: a node this near a map's entrance stands on it (`attach_stops` lays an entrance's node at
                               # its point, or at the nearest point of a walking line within 3 m)
STATION_AISLE = True           # on (11 December, round 27, for city13): a piece of the walking network off its main piece that
                               # holds a station's door is joined to the main piece along the map's parking aisles and driveways
                               # (`aisle_up`), which the bake does not walk otherwise. Dandenong's footbridge came down on its
                               # south side to the Park & Ride's aisle alone (three of its six doors cut off); Flemington
                               # Racecourse's Platform 2 footway to a driveway, through a gate, to a bus aisle
AISLE_SVC = ('parking_aisle', 'driveway')
AISLE_TOUCH = 1.5              # metres: a point of such a way this near a walking line on the ground touches it (a narrow
                               # service way is walked 1.2 m off its middle)
AISLE_MAX = 300.0              # metres: the longest run along them laid
DEAD_DOORS = True              # on (11 December, round 28, for city14): an entrance the map tags as under construction, disused
                               # or proposed is no door (`entrance_dead`): Metro West's at Wynyard, Martin Place, Olympic Park
AREA_DOORS = True              # on (11 December, round 28, for city14): a station's doors also include its own stop area's open
                               # entrances that S's list lacks (`area_doors`): Wynyard's MetCentre entrances, Melbourne Central's
                               # Swanston Street entrance, Martin Place's metro entrances
AREA_LACK = 10.0               # metres: S's list lacks a stop area's entrance where none of the station's entrances lies this near it
AREA_WALK = 100.0              # metres: the furthest along the map's ways from such an entrance to the walking network
PLATFORM_LINES = True          # on (round 27, for city13; round 28: each platform as the map draws it): each train station's platforms in stations.json (`platform_lines`),
                               # as lines, for the model to price a door from their nearest point
STRAY_PLATFORMS = True         # on (round 28, after; the review of bake26): a platform the map gives no station's riders is no line in
                               # stations.json (`stray_platform`, `drawn_long`): tagged access=no or private, train=no (not a metro's),
                               # disused or abandoned, a heritage or tourist railway's, or drawn under STRAY_SHORT long. On city14 that is
                               # Sydney's 20 (Macdonaldtown's 17 private 3 m platforms, Central's Platform 14, Campsie's excursion
                               # platform, a 9 m piece at Wolli Creek) and Melbourne's 3 (Lilydale's two, Belgrave's tourist railway's)
CORRIDORS = True               # on (plan 690a29c, for city16): the map's corridors and lifts drawn as ways (highway=corridor, elevator)
                               # are walked, read at the network's step (`corridor_ways`, `add_corridors`) so bake.py's drawing stays
                               # the state's; not one that is also a railway's way (CORRIDOR_RAIL), nor access CORRIDOR_REFUSE's
CORRIDOR_HW = ('corridor', 'elevator')
CORRIDOR_REFUSE = ('permit', 'residents')   # access= that keeps a corridor or lift out (customers and permissive are walked)
CORRIDOR_RAIL = ('rail', 'subway', 'light_rail', 'tram', 'narrow_gauge')
PLATFORM_WALKS = True          # on (plan 690a29c, for city16): a walkway along each train platform of stations.json, joining the nodes
                               # on it at its level (`platform_walks`, `platform_nodes`): a chain along its middle and a spur to each
PW_EDGE = 0.5                  # metres: a node this near a platform's outline is on it (the measure took 1.5 m, which brought in
                               # Ashfield's Brown Street stairs' foot, at the street 1.4 m off platform 5)
PW_LINE = 3.0                  # metres either side of a platform the map draws as a line
PW_HEIGHT = 2.0                # metres: a node this far above or below the platform's own nodes' height is not on it
PW_LOCAL = True                # on (city16, after Victoria Cross): the height test passes a node near the height of the platform's
                               # flat nodes near it (within PW_HREACH), as well as one near their median: a platform on a grade, or one
                               # in a tunnel whose links take the ground's height above them, is not one height. Off: the median alone
                               # (Victoria Cross's 373 m platform left its north end's nodes out, 4.5 m above its south end's, and its
                               # north door walked 536 m)
PW_HREACH = 30.0               # metres: PW_LOCAL's reach
PW_ON = 0.5                    # metres: a node this near the walkway's middle line is on it; one further is joined by a spur
PW_SPLIT = 450.0               # metres: a walkway's piece longer than this is laid in pieces (a link is at most 500 m)
PW_NEAR = 20.0                 # DOOR_WALKS: a platform with no node on it starts from the nodes at its level within this, at their distance
PW_NEAR_ANY = True             # on (city16, after Melbourne's first bake): a station none of whose platforms has a start at its storey
                               # (a node on it, a link lying on it, a node within PW_NEAR) starts from the nodes at any storey within
                               # PW_NEAR of each, at their distance, as meas31 did. Deer Park, Seaholme, Tottenham and Westona draw
                               # their platforms at layer 1 and the paths up to them at none, and six doors had no walk. Off: no walk
CORRIDOR_PLACES = True         # on (plan 690a29c, for city16): each walked corridor's and lift's link given its place, and the places
                               # listed with their opening_hours as the map gives them: city/corridors.json (`corridor_places`)
PLACE_STATION = 40.0           # metres: a corridor this near a station's platforms (or on its paid side) is the station's
DOOR_WALKS = True              # on (plan 690a29c, for city16): stations.json gives each train station's door its straight line to the
                               # platforms and its walk from them, in metres, beside its nodes (`door_walks`)
DOOR_WALK_LIMIT = 5000.0       # metres: a walk longer than this is none (null)
PLACE_NOT_ENTRANCE = True      # on (plan 690a29c, for city16): a station's own point (its railway=station node, or its outline's
                               # middle, which `attach_stops` marks where the map draws no entrance within ENTRANCE_NEAR) is no
                               # entrance's node: Penrith's, Rhodes', Huntingdale's and Prahran's stood for an entrance 14 to 24 m off
STRAY_SHORT = 20.0             # metres: the longest side of the smallest rectangle round a platform's drawing, under which it is a piece
PLAT_NEAR = 250.0              # metres: a platform the bake names for a light rail stop goes to the train station named nearest
                               # it, if that station's point is this near (Central's Platforms 24 & 25, under Chalmers Street's
                               # stop, 164 m; Lewisham West's light rail platforms, 323 m from Lewisham, go to none)
LOOSE_KERB = 'carry'           # a loose join on the ground that runs along a carriageway (classes up to 5) inside it: KERB_INSIDE
                               # of its length or more within the casing (half the width less KERB_IN of its middle line), within
                               # KERB_ANGLE degrees of that line, KERB_MIN metres or longer, and KERB_AWAY metres or more from
                               # either end of the carriageway's way (so not at a junction). Glebe Point Road's two footways
                               # ending at its kerb were joined along it; a join across the road is not. A join from or to a
                               # street's walked edge is not tested: the edge lies inside the casing. True: such a join is
                               # refused. 'end': where it ends on a crossing, it goes to the crossing's nearer end instead, if
                               # that is within LOOSE and the join to it is not itself one along the kerb; refused if not. 'move'
                               # (the bake's, 10 December, round 16): as 'end', but laid as before where no crossing's end serves,
                               # so none is refused: 'end' left 380 mapped lines in Sydney and 803 in Melbourne stopping in the
                               # road as dead ends. 'carry' (the bake's, 10 December, round 17, with KERB_GUARD): as 'move', but
                               # where no crossing's end serves the join is refused if the line is carried out of the road: it
                               # meets a walked line outside the casing within LOOSE of its end already (Glebe Point Road's
                               # footways cross the footway beside it), or is joined to the nearest point outside the casing
                               # within LOOSE of a walked line (not a street's edge; a crossing's end among them), the join
                               # neither along the kerb nor across the carriageway. Kept where the join's other line ends there
                               # and is carried out of the road on the far side of the carriageway's middle line: the join is then
                               # the only way across (two mapped paths meeting the road from either side). KERB_GUARD keeps, as
                               # before, those whose two points the walk without them leaves far apart
KERB_INSIDE, KERB_IN, KERB_ANGLE, KERB_MIN, KERB_AWAY = 0.9, 0.3, 30.0, 3.0, 15.0
KERB_GUARD = True              # on (10 December, round 17): with LOOSE_KERB 'carry', a join along the kerb the carry refused is
                               # laid as before where, without it, the two points it joins are more than KERB_DETOUR metres
                               # further apart by walking than the join is long (`kerb_guard`): the network is built a second time
                               # with those kept
KERB_DETOUR = 30.0
KERB_KEPT = set()              # the joins `kerb_guard` keeps, (vk(p), vk(tp)), for the second build
RAIL_HEAVY = ('rail', 'subway', 'light_rail', 'narrow_gauge')   # the tracks a walker does not cross but where mapped; trams may be
RAIL_NEAR = 5.0                # a way on the ground that crosses the track within this of where the join would: a crossing
RAIL_ALONG = 12.0              # light rail with a carriageway or pedestrian street within this of the crossing, running within
RAIL_ALONG_DEG = 20.0          # this many degrees of the track, runs in the street: crossed anywhere, as a tram's
RAIL_BRIDGE = 3.0              # a join crossing a track within a road bridge's half width and this much more of its middle
                               # passes under the bridge, beside the track, unless an end of it is covered (a platform's roof)
LINK_FOOT = True               # infer a footpath beside a link (classes 2 to 5, no sidewalk tag) that a street, lane or
                               # pedestrian way meets between its ends, as beside a street (`opened_links`), but where
                               # `link_guard` finds that cuts something off: there the link is walked as before
LINK_KEPT = set()              # the links `link_guard` keeps as before (OSM ids), for the second build
CARRY_SIDEWALK = False         # an untagged piece of a named street takes the `no` and `separate` of the nearest tagged piece
                               # of the same name and class within CARRY_REACH along it (`carried_sidewalks`). Measured, not baked
CARRY_REACH = 60.0
CARRY_NARROW = False           # with CARRY_SIDEWALK, carry only `separate`, and only to a side along which a mapped walking path
                               # runs beside the untagged piece, as rule 1 finds one (`beside_sides`). Measured, not baked
JOIN_APART = True              # join each walking piece off the main one, of APART_MIN metres or more, to the main piece by the
                               # shortest join within APART_REACH that `join_apart` allows
APART_MIN = 1000.0
APART_STATIONS = True          # and a piece of any length holding a station's, stop's or wharf's marked node, or a node
                               # stations.json would list for one (`station_pieces`)
APART_REACH = 25.0
APART_STEP = 0.5               # metres: the most a deck's line and a line on the ground may differ in height where a join meets them
APART_CLOSED = 0.5             # a piece with this share of its length or more within APART_CLOSED_NEAR of ways closed to walkers
APART_CLOSED_NEAR = 8.0        # is left apart (the bake's footpaths beside a closed street stand 5 to 7 m off its middle)
# city17 (12 December 2026, plan: the roads-and-tracks rule and the walkability features, handoff-network.md)
ONE_SIDED = True               # on (city17, rule 1): a carriageway tagged sidewalk=no on one side (`side_tags`) with a footpath on the
                               # other (tagged yes or separate, or inferred beside a casing road) is not walked on its `no` edge:
                               # walkers cross to the footpath. The side goes as `unwalk_beside` takes a service way's edge, kept
                               # where dropping it leaves a dead end or lengthens a walk by more than BESIDE_DETOUR (Talavera Road,
                               # Day Street, Collins Street: 48,000 people-km a weekday on such edges in Sydney, 11,500 in Melbourne)
ONE_ACROSS = True              # on (city18): rule 1's dead ends, where no join is laid on their own side, are joined across the
                               # road to the footpath beyond (`across_joiner`, an unmarked crossing, src 'y'): city17 kept 968 of
                               # Sydney's 2,175 sides for a dead end, the joiner refusing to cross a street's carriageway
CYCLE_FOOT = True              # on (city17, rule 4): a cycleway's foot tag closes it to walkers (NO) even where `segregated` is
                               # tagged: Swanston Street's bike lanes are foot=use_sidepath, segregated=no
SIDEWALK_UNDER = True          # on (city17, rule 5): `footway_beside` counts a path tagged footway=sidewalk as beside a service way
                               # even where the line to it runs through a building: the map says it is that street's footway, under
                               # a colonnade or an overhang (Central's Railway Colonnade Drive, its sidewalks 7 to 10 m off)
MEDIAN_FOOT = True             # on (city17, the median rule): no footpath is inferred where another carriageway (classes 0 to 6,
                               # either way) lies within MEDIAN_FAR beyond the footpath's middle at its level, running within
                               # COVER_ANGLE of it: a walk laid between two carriageways (St Kilda Road's medians, between its
                               # main road and service lanes; Wallis Lane, Bondi Junction). A tagged footpath stays
MEDIAN_FAR = 3.0
ALONG_DROP = True              # on (city17, rule 3): a crossing or join the bake lays (not a mapped way) that lies along a
                               # carriageway, its middle and both ends ALONG_IN or more inside the casing, within ALONG_DEG of the
                               # carriageway and not at a junction (no end within ALONG_JUNCTION of another carriageway crossing at
                               # 60 degrees or more), is dropped where its walks keep within BESIDE_DETOUR without it (`unwalk_along`)
ALONG_IN, ALONG_DEG, ALONG_JUNCTION = 1.0, 30.0, 3.0
ALONG_ACROSS = (0.0, 15.0, -15.0, 30.0, -30.0)   # degrees off square to the carriageway at which `across_joiner` probes: 60 or more
                                                  # off its line. Where a drop would leave a dead end, the end is joined across
                                                  # the carriageway (an implied crossing, src 'y') to the nearest walking line the
                                                  # probes meet; the link stays along the road only where none is met
TRACK_CLEAR = True             # on (city17, rule 2): no walking link lies along a tram's or light rail's track within TRACK_HALF of
                               # its line (`clear_tracks`). A pedestrian street carrying a track is walked as two lines, one each
                               # side of the track's swept path, each laid in the middle of its half and as wide; a mapped path or
                               # the bake's own line along the track is moved out of it, or dropped where another runs beside it
TRACK_HALF = 1.6               # metres: half a tram's swept path (Sydney's Citadis and Melbourne's E-class are 2.65 m wide)
TRACK_ALONG = 2.0              # a link along a track for this many metres or more is in its path
TRACK_BETWEEN = 2.4            # metres: a point with tracks running with it on both sides, each within this, lies between two
                               # trams' paths (Bourke Street Mall's east end runs 1.7 m from one track and 1.8 m from the
                               # other): in the swept path too, but on a platform
FEATURES = True                # on (city17): the walkability features of each walking link, section f of the p tile (`features`;
                               # docs/active-travel/walkability-features.md)
STOP_REACH ={'entrance': 25.0, 'station': 60.0, 'platform': 40.0, 'stop': 25.0, 'wharf': 60.0}
ENTRANCE_NEAR = 300.0          # a station with an entrance mapped this near has its entrances as its nodes, not its platforms
TOL = 0.10                     # metres a link may stray from the ground or deck between its vertices before one is kept
CHECK_STEP = 1.0               # metres between the points at which the ground check compares a link with what it is drawn on
DECK_STEP = 0.25   # a deck's height bends where a line beside its road curves: lines on decks are laid and checked this finely

YES = ('yes', 'designated', 'permissive', 'official', 'destination', 'customers')
NO = ('no', 'private', 'use_sidepath', 'dismount', 'discouraged')
SEALED = {'asphalt', 'concrete', 'paved', 'paving_stones', 'concrete:plates', 'concrete:lanes', 'sett', 'brick', 'bricks', 'metal',
          'wood', 'chipseal', 'tartan', 'rubber', 'cobblestone', 'unhewn_cobblestone', 'acrylic', 'stone', 'plastic', 'metal_grid'}
UNSEALED = {'unpaved', 'gravel', 'fine_gravel', 'compacted', 'dirt', 'earth', 'ground', 'grass', 'sand', 'mud', 'rock',
            'pebblestone', 'woodchips', 'grass_paver', 'shells', 'soil', 'dirt/sand', 'clay', 'stepping_stones'}
LANES = {'lane', 'opposite_lane', 'buffered_lane', 'shared_busway'}   # a marked lane on the carriageway (shared_busway: a bus lane riders share)
TRACKS = {'track', 'opposite_track', 'separate_track'}

# The default week: placeholders, not estimates. People a weekday in both directions, by kind of link and the land use around
# its middle, written with basis 0 (representative), class 0 and an even tide, so that the page has something to draw before
# the model (M) replaces every one. Each row says where its numbers come from; none was fitted to anything.
LAND = ('centre', 'residential', 'industrial', 'park', 'campus', 'other')
LAND_OF = {'commercial': 'centre', 'plaza': 'centre', 'residential': 'residential', 'industrial': 'industrial', 'railyard': 'industrial',
           'construction': 'industrial', 'aerodrome': 'industrial', 'apron': 'industrial', 'parking': 'industrial', 'park': 'park',
           'golf': 'park', 'reserve': 'park', 'wood': 'park', 'scrub': 'park', 'grass': 'park', 'wetland': 'park', 'beach': 'park',
           'rock': 'park', 'cemetery': 'park', 'pitch': 'park', 'track': 'park', 'playground': 'park', 'pool': 'park',
           'campus': 'campus'}
BUSH = {'wood', 'scrub', 'reserve', 'wetland', 'rock'}
DEFAULT_WEEK = {
    # walking                  centre  resid.  indus.  park  campus  other
    ('walk', 'mall'):        (24000,  3000,   300,  3000,  6000,  3000),   # the plan's "a mall carrying 3,000 an hour", over eight busy hours
    ('walk', 'footpath'):    ( 3000,   150,    60,   300,  1200,   100),   # the plan's "a suburban street carrying 20 an hour", over eight; the centre at an eighth of a mall
    ('walk', 'path'):        ( 1500,   150,    40,   300,   800,    80),   # half a footpath's in a centre; a park path as a park's footpath
    ('walk', 'shared'):      ( 1500,   200,    60,   400,   800,   100),   # a path's, and more in a park, where shared paths carry the walkers who exercise
    ('walk', 'crossing'):    ( 1500,    75,    30,   150,   600,    50),   # half the footpath's: a crossing carries those who cross there, not all who pass
    ('walk', 'steps'):       ( 1000,    80,    20,   150,   400,    50),   # a third of a footpath's in a centre
    ('walk', 'track'):       (  100,    40,    10,    60,    40,    20),   # a few walkers a day in the bush
    ('walk', 'street'):      (  300,    20,    10,    20,   100,    10),   # a service lane or a street with no footpath: a tenth of a footpath's
    # riding
    ('ride', 'cycleway'):    ( 1500,   300,   150,   400,   400,   200),   # the Harbour Bridge cycleway averaged 1,464 a day in 2019 (Transport for NSW's counters, CC BY)
    ('ride', 'shared'):      (  600,   150,    80,   300,   300,   100),   # Anzac Bridge's 1,090 a day in 2019 (the same), less away from the centre
    ('ride', 'lane'):        (  500,   100,    80,   100,   200,    80),   # a third of a cycleway's in a centre
    ('ride', 'street'):      (  150,    20,    20,    20,    60,    15),   # riders in traffic: a tenth of a cycleway's in a centre, a few a day elsewhere
    ('ride', 'track'):       (   20,    10,     5,    30,    10,    10),   # a few riders a day on a fire trail
    ('ride', 'path'):        (   50,    20,    10,    30,    30,    10),   # where riding is allowed on a footway or path
    ('ride', 'footpath'):    (   50,    20,    10,    30,    30,    10),
    ('ride', 'mall'):        (  100,    20,    10,    20,    50,    10),
    ('ride', 'crossing'):    (   75,    10,    10,    10,    30,    10),   # a crossing riders may use: half of a lane's elsewhere
    ('ride', 'steps'):       (    0,     0,     0,     0,     0,     0),
    ('walk', 'cycleway'):    (    0,     0,     0,     0,     0,     0),
    ('walk', 'lane'):        (    0,     0,     0,     0,     0,     0),
}


def yes(v): return v in YES
def vk(x, y): return (int(round(x * 16)), int(round(y * 16)))   # a point's key on the tiles' 1/16 m grid
def h31(*parts): return zlib.crc32(repr(parts).encode()) & 0x7fffffff
def up16(z): return np.ceil(np.asarray(z) * 16 - 1e-6) / 16       # rounded up to the tiles' 1/16 m, as the overlays are laid


def cum(c):
    return np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(np.asarray(c)[:, :2], axis=0).T))]) if len(c) > 1 else np.zeros(len(c))


def at(c, s, d):
    """Points at distances d along polyline c (cumulative distances s)."""
    d = np.atleast_1d(np.asarray(d, float)); j = np.clip(np.searchsorted(s, d, 'right') - 1, 0, len(s) - 2)
    f = np.where(s[j + 1] > s[j], (d - s[j]) / np.maximum(s[j + 1] - s[j], 1e-12), 0.0)[:, None]
    return c[j] + (c[j + 1] - c[j]) * f


def cut(c, s, a, b, pa=None, pb=None):
    """The piece of polyline c from distance a to b (its vertices between, and the points at a and b, or pa and pb if given)."""
    inner = c[(s > a + 1e-6) & (s < b - 1e-6)]
    p0 = at(c, s, a)[0] if pa is None else np.asarray(pa, float); p1 = at(c, s, b)[0] if pb is None else np.asarray(pb, float)
    return np.vstack([p0, inner, p1])


# ------------------------------------------------------------------ what a link is, from its tags
def foot_shut(t):
    """Whether a way's tags close it to walkers: a foot tag that says they may not go (NO), or access no or private with no
    foot tag that lets them."""
    return t.get('foot') in NO or (t.get('access') in ('no', 'private') and not yes(t.get('foot')))


def access(hw, t):
    """(walk, ride) allowed on a mapped path."""
    closed = t.get('access') in ('no', 'private')
    foot, bike = t.get('foot'), t.get('bicycle')
    walk = (yes(foot) or foot not in NO and not closed) if hw != 'cycleway' else (yes(foot) or (not (CYCLE_FOOT and foot in NO) and t.get('segregated') in ('yes', 'no')))
    if hw == 'cycleway': ride = bike not in NO and not (closed and not yes(bike))
    elif hw == 'track': ride = bike not in NO and not (closed and not yes(bike))
    else: ride = yes(bike)
    return bool(walk), bool(ride)


def below(t):
    """Whether a way's level tag puts it wholly below the street (every level it names under 0: `-3`, `-2;-1`), as an indoor
    passage of an underground station is drawn. A way between levels (`-1;0`, a stair or escalator up to the street) is not."""
    v = t.get('level')
    if v is None: return False
    try: lv = [float(x) for x in str(v).replace(',', ';').split(';') if x.strip()]
    except ValueError: return False
    return bool(lv) and max(lv) < 0


def negative(v):
    """Whether a layer (or any number of a list of them) is under 0."""
    try: return any(float(x) < 0 for x in str(v).replace(',', ';').split(';') if x.strip())
    except ValueError: return False


def under_cover(t): return t.get('indoor') not in (None, 'no') or t.get('covered') not in (None, 'no')


def cover_below(t, oid):
    """Whether a way (its tags, t, and id) is under cover for BELOW_FLAG: indoor, or covered and, with COVER_INSIDE, one of
    the ways `covered_inside` found half or more inside a building's outline (S['COVER_IN'])."""
    if t.get('indoor') not in (None, 'no'): return True
    if t.get('covered') in (None, 'no'): return False
    return not COVER_INSIDE or oid in (S.get('COVER_IN') or ())


def street_passage(t):
    """A building's passage at the street: tunnel=building_passage with no level tag or one wholly 0 or over (PASSAGE_STREET)."""
    if t.get('tunnel') != 'building_passage': return False
    lv = levels_of(t.get('level'))
    return lv is None or min(lv) >= 0


def under_roof(t):
    """A way under cover by its tags, for COVERED_BIT: a building's passage at the street, or covered or indoor."""
    return street_passage(t) or t.get('covered') not in (None, 'no') or t.get('indoor') not in (None, 'no')


def covered_street(tiles):
    """COVERED_BIT: `covered` on every link of {tile: [link]} (after `below_street`, before twins are dropped) of a way under
    cover by its tags (`under_roof`) that carries no tunnel flag; a flagged link is below the street, not covered at it.
    -> a report: links and km by kind"""
    TL = {r[16][0]: r[16][1] for r in S['road']}; rep = collections.Counter()
    for ls in tiles.values():
        for a in ls:
            a['covered'] = False
            if a['tunnel'] or a['src'][0] not in ('f', 'r', 'x', 'j', 'c', 'w'): continue
            t = TL.get(a['src'][1])
            if t is None or not under_roof(t): continue
            a['covered'] = True; q = np.asarray(a['line'], float)
            k = 'a passage' if street_passage(t) else 'indoor' if t.get('indoor') not in (None, 'no') else 'covered'
            rep[f"covered at the street, {k}, {a['kind']}"] += 1
            rep[f"covered at the street, {k}, {a['kind']}, km"] += float(np.hypot(np.diff(q[:, 0]), np.diff(q[:, 2])).sum()) / 1000
    rep = {k: round(v, 3) if isinstance(v, float) else v for k, v in sorted(rep.items())}
    log('covered at the street:', rep); return rep


def covered_only(t, ly):
    """A way that only its covered tag can put below the street: covered and not indoor, on a negative layer, with no tunnel
    tag and no level tag."""
    return (t.get('covered') not in (None, 'no') and t.get('indoor') in (None, 'no') and t.get('tunnel') in (None, 'no')
            and levels_of(t.get('level')) is None and negative(ly))


def covered_inside(GEO, road):
    """COVER_INSIDE: the ids of the ways of road (S['road']) that `covered_only` takes and that lie COVER_SHARE or more inside
    buildings' outlines: the areas of the city's OpenStreetMap extract (GEO/osm/city.osm.pbf) tagged building, but
    building=roof (a roof with no walls: an awning or a canopy over a way at the street). -> set"""
    cand = [(r[16][0], r[0]) for r in road if covered_only(r[16][1], r[5])]
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not cand: return set()
    if not os.path.exists(pbf): log('no OpenStreetMap extract at', pbf, '- no covered way is inside a building'); return set()
    import osmium
    from shapely import wkb
    import geo as G_
    T = STRtree([g for _, g in cand]); near = set()   # cells of 0.005 degrees within two of a candidate's: a building's
    for _, g in cand:                                     # first node there may reach it
        lo, la = G_.inv(*shapely.get_coordinates(g).T)
        for i in range(int(math.floor(np.min(lo) / 0.005)) - 2, int(math.floor(np.max(lo) / 0.005)) + 3):
            for j in range(int(math.floor(np.min(la) / 0.005)) - 2, int(math.floor(np.max(la) / 0.005)) + 3): near.add((i, j))
    fab = osmium.geom.WKBFactory(); bl = []
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        if not o.is_area() or o.tags.get('building') in (None, 'no', 'roof'): continue
        try:
            n = next(iter(next(iter(o.outer_rings()))))
            if (math.floor(n.lon / 0.005), math.floor(n.lat / 0.005)) not in near: continue
            g = G_.to_local(wkb.loads(fab.create_multipolygon(o), hex=True))
        except Exception: continue
        if not g.is_valid: g = g.buffer(0)
        if not g.is_empty and len(T.query(g, predicate='intersects')): bl.append(g)
    out = inside_ways(cand, bl)
    log('covered ways on a negative layer:', len(cand), '; half or more inside a building:', len(out)); return out


def inside_ways(cand, bl):
    """The ids of the ways of cand ([(id, line)]) whose length lies COVER_SHARE or more inside the outlines bl."""
    if not bl: return set()
    BT = STRtree(bl); out = set()
    for oid, g in cand:
        k = BT.query(g, predicate='intersects')
        if len(k) and g.length and g.intersection(shapely.union_all([bl[i] for i in k])).length >= COVER_SHARE * g.length: out.add(oid)
    return out


def below_street(tiles):
    """BELOW_FLAG: the tunnel flag on every link below the street, in {tile: [link]} as `finish` makes them, before twins
    are dropped. A way is below the street by its levels: a level tag wholly under 0 (`below`), or, where it has no level
    tag, a negative layer with a tunnel tag or under cover (`cover_below`: indoor, or covered and inside a building); a
    level tag of 0 or over puts it at the
    street, whatever its layer. (1) The links of a way under cover on a negative layer, with no tunnel tag and no level tag,
    take the flag. (2) Each walking link is then one of: below (flagged, of a way below by its levels, or
    one of BURIED_UP's joins, or flagged with no way to read); a way up (unflagged, of a way whose level runs from under 0 to
    0 or over: its ends are what they meet); one of the bake's joins (BELOW_JOINS, unflagged); or at the street (any other:
    a flagged way that is below by its tunnel tag alone, as a building's passage at the street, counts here). A node is at
    the street if a link at the street meets it, else below if a link below meets it. A node that only joins and ways up
    meet is below where the joins through such nodes reach a node below and none at the street. (3) A join between two
    nodes below takes the flag; one between a node below and the street is a way up and takes none. First, (0) with
    PASSAGE_STREET a building's passage at the street (`street_passage`) loses the flag its tag gave it.
    -> a report (counts and km, by what changed; and the nodes where a flagged walking link meets only unflagged links the
    bake laid, before and after)"""
    TL = {r[16][0]: (r[16][1], r[5], r[16][0]) for r in S['road']}
    def way(a): return TL.get(a['src'][1]) if a['src'][0] in ('f', 'r', 'x', 'j', 'c', 'w') else None
    def km(a): q = np.asarray(a['line'], float); return float(np.hypot(np.diff(q[:, 0]), np.diff(q[:, 2])).sum()) / 1000
    rep = collections.Counter(); A = [a for ls in tiles.values() for a in ls]
    def lone():   # nodes where a flagged walking link meets only unflagged walking links the bake laid (one or more)
        at = collections.defaultdict(list)
        for a in A:
            if a['walk']:
                for e in set(a['ends']): at[e].append(a)
        return sum(1 for ls in at.values() if any(a['tunnel'] for a in ls) and any(not a['tunnel'] for a in ls)
                   and all(a['tunnel'] or not a['mapped'] for a in ls))
    rep['nodes where a tunnel link meets only unflagged links the bake laid, before'] = lone()
    if PASSAGE_STREET:   # (0)
        for a in A:
            w = way(a)
            if w is None or not a['tunnel'] or not street_passage(w[0]): continue
            a['tunnel'] = False; rep[f"cleared: a building's passage at the street, {a['kind']}"] += 1
            rep[f"cleared: a building's passage at the street, {a['kind']}, km"] += km(a)
    for a in A:   # (1)
        w = way(a)
        if w is None or a['tunnel']: continue
        t, ly, oid = w
        if t.get('tunnel') in (None, 'no') and levels_of(t.get('level')) is None and negative(ly) and cover_below(t, oid):
            a['tunnel'] = True; rep[f"flagged: a way under cover on a negative layer, {a['kind']}"] += 1
            rep[f"flagged: a way under cover on a negative layer, {a['kind']}, km"] += km(a)
    cls = {}
    for i, a in enumerate(A):   # (2)
        if not a['walk']: continue
        s, w = a['src'], way(a)
        if s[0] == 's' and len(s) > 2 and s[2] == 12: c = 'B'
        elif s[0] in BELOW_JOINS and not a['tunnel']: c = 'J'
        elif w is not None:
            t, ly, oid = w; lv = levels_of(t.get('level'))   # the set of levels its tag names, or None
            if a['tunnel']: c = 'B' if (max(lv) < 0 if lv else negative(ly) and (t.get('tunnel') not in (None, 'no') or cover_below(t, oid))) else 'S'
            else: c = 'U' if lv and min(lv) < 0 <= max(lv) else 'S'
        else: c = 'B' if a['tunnel'] else 'S'
        cls[i] = c
    node = collections.defaultdict(set)
    for i, c in cls.items():
        for e in A[i]['ends']: node[e].add(c)
    kind = {e: 'S' if 'S' in cs else 'B' if 'B' in cs else 'U' for e, cs in node.items()}
    up = {}
    def find(x):
        while up.get(x, x) != x: x = up[x]
        return x
    J = [i for i, c in cls.items() if c == 'J']
    for i in J:
        e0, e1 = A[i]['ends']
        if kind[e0] == 'U' and kind[e1] == 'U': up[find(e0)] = find(e1)
    touch = collections.defaultdict(set)
    for i in J:
        for e, f in (A[i]['ends'], A[i]['ends'][::-1]):
            if kind[e] == 'U': touch[find(e)].add(kind[f])
    for e in kind:
        if kind[e] == 'U' and touch.get(find(e)) and 'B' in touch[find(e)] and 'S' not in touch[find(e)]: kind[e] = 'b'
    for i in J:   # (3)
        a = A[i]; k0, k1 = (kind[e] for e in a['ends']); src = a['src'][0] + (str(a['src'][2]) if a['src'][0] == 's' else '')
        if k0 in 'Bb' and k1 in 'Bb':
            a['tunnel'] = True; rep[f'flagged: a join between two nodes below, source {src}'] += 1; rep[f'flagged: a join between two nodes below, source {src}, km'] += km(a)
        elif (k0 in 'Bb') != (k1 in 'Bb'): rep[f'left: a join from below to the street, source {src}'] += 1
    rep['nodes where a tunnel link meets only unflagged links the bake laid, after'] = lone()
    rep = {k: round(v, 3) if isinstance(v, float) else v for k, v in sorted(rep.items())}
    log('the tunnel flag below the street:', rep)
    return rep


def laid_below(road, say=False):
    """The ways LEVEL_BURIED lays as in a tunnel by their level tag (and BURIED_UP counts as below the street): every way wholly
    below it (`below`); with BELOW_PATHS, those of class 8 and over, and a street wholly below it that shares a node (a point of
    both ways' lines) with a way of class 8 and over laid below, by its level or a tunnel tag, or with a street kept so in turn.
    Written for Wynyard Lane (1095408754, level=-0.5), which city8 joined to the George Street passage (686115432, level=-2):
    but they share no node. They cross at -33.86579, 151.20682 with none, and city8 met them there only because it laid both
    below and `node_crossings` cuts lines on one level where they cross, so this rule does not keep the lane. -> {oid}"""
    if not BELOW_PATHS: out = {r[16][0] for r in road if below(r[16][1])}
    else:
        out = {r[16][0] for r in road if r[1] >= 8 and below(r[16][1])}
        pt = lambda r: {(round(float(x) * 16), round(float(y) * 16)) for x, y in shapely.get_coordinates(r[0])}
        seen = set().union(*[pt(r) for r in road if r[1] >= 8 and not r[3] and (r[4] or below(r[16][1]))])
        streets = [(r[16][0], pt(r)) for r in road if r[1] < 8 and below(r[16][1])]
        while True:
            new = [(oid, q) for oid, q in streets if oid not in out and q & seen]
            if not new: break
            for oid, q in new: out.add(oid); seen |= q
        if say: log('streets wholly below the street kept below, sharing a node with a way laid below:',
                    len(out) - sum(1 for r in road if r[1] >= 8 and below(r[16][1])), 'of', len(streets))
    return out


def buried(t):
    """A carriageway in a tunnel (BURIED: a car park's ramp, tunnel=yes or covered) that nothing says people walk: no foot
    tag saying they may, and no sidewalk tag. People walk on the edge of a lane in the open with no footpath, not on a ramp
    underground; a laneway through a building (tunnel=building_passage), or a tunnel tag of any other value, is walked.
    It is asked of every carriageway, but it only takes away the walking on a carriageway's edge, and a street of any other
    class is walked on its edge only where a sidewalk tag says it has no footpath or a foot tag says people may walk there
    (`facts`), either of which keeps the walking. So only service ways lose their walkers to it. A footpath the bake infers
    beside a street in a tunnel is not touched: Melbourne Airport's tertiary drop-off (993205009, tunnel=yes) keeps its
    footpaths, and what the rule closed there are the edges of the service ways that join them."""
    return t.get('tunnel') in BURIED and not yes(t.get('foot')) and not any(k in t for k in SIDEWALK_KEYS)


def footway_beside(CW, ways, mapped_segs, seg_tags=None, bld=None, seg_side=None):
    """The service ways walked on their edge with nothing saying so (no foot tag that people may, no sidewalk tag) along
    which a mapped walking path runs beside, as the footpath test finds one (from COVER_BAND[0] inside the edge to
    COVER_BAND[1] beyond it, within COVER_ANGLE of the way's direction), on either side, at BESIDE_SHARE or more of the points
    BESIDE_STEP apart along it. People walk that path, not the edge: a service lane is narrow, and its one walked edge (a
    one-way lane has one) stands for both sides. A path does not count at a point where the way and the path both carry a
    level (or, failing that, both a layer) and they differ (seg_tags: each segment's (level, layer)), nor, beside a way in
    the open air, where the line from the way's edge to the path runs JOIN_GRAZE or more through a building (bld: the bake's
    footprints): the most a join may clip, so a path that near a building's edge is beside the way (a footway under an
    overhang) and one deeper in (an arcade, a concourse) is not. -> ({way id: under cover (a tunnel tag of any value, or covered=yes)}, for
    `unwalk_beside`; and what the two tests took: {test: [way ids that would have had a path beside without it]})"""
    segs, sdir = mapped_segs
    if not len(segs): return {}, {}
    probes, own, edge, n, wl = [], [], [], {}, {}
    for i, f in enumerate(CW):
        if f['c'] != 6 or not any(f['walkedge'].values()) or yes(f['t'].get('foot')) or any(k in f['t'] for k in SIDEWALK_KEYS): continue
        c = ways[i]; s = cum(c)
        ss = np.arange(BESIDE_STEP / 2, s[-1], BESIDE_STEP) if s[-1] > BESIDE_STEP else np.array([s[-1] / 2])
        q = np.clip(np.searchsorted(s, ss, 'right') - 1, 0, len(c) - 2)
        p = at(c, s, ss); u = c[q + 1] - c[q]; u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]; nm = np.column_stack([-u[:, 1], u[:, 0]])
        h = f['w'] / 2
        for sg in (1, -1):
            a = p + nm * sg * max(h + COVER_BAND[0], COVER_MID); b = p + nm * sg * (h + COVER_BAND[1])
            probes.append(shapely.linestrings(np.stack([a, b], 1))); own.append(np.column_stack([np.full(len(ss), i), np.arange(len(ss)), u]))
            edge.append(p + nm * sg * h)
        n[i] = len(ss); t = f['t']; wl[i] = (t.get('level'), t.get('layer'))
    if not probes: return {}, {}
    probes = np.concatenate(probes); own = np.concatenate(own); edge = np.concatenate(edge)
    pi, si = STRtree(segs).query(probes, predicate='intersects')
    ok = np.abs((own[pi, 2:4] * sdir[si]).sum(1)) > COVER_ANGLE
    pi, si = pi[ok], si[ok]
    wi = own[pi, 0].astype(int)

    def differ(a, b): return a is not None and b is not None and not {v.strip() for v in str(a).split(';')} & {v.strip() for v in str(b).split(';')}
    lv_ok = np.ones(len(pi), bool)
    if seg_tags is not None:
        for j, (w_, g_) in enumerate(zip(wi.tolist(), si.tolist())):
            (wl_, wy), (pl, py) = wl[w_], seg_tags[g_]
            if (wl_ is not None and pl is not None and differ(wl_, pl)) or ((wl_ is None or pl is None) and differ(wy, py)): lv_ok[j] = False
    bd_ok = np.ones(len(pi), bool)
    if bld is not None and len(bld):
        open_air = np.array([CW[w_]['t'].get('tunnel') in (None, 'no') and CW[w_]['t'].get('covered') in (None, 'no') for w_ in wi.tolist()], bool)
        jj = np.flatnonzero(open_air)
        if len(jj):
            hit = shapely.intersection(probes[pi[jj]], segs[si[jj]])
            co, ix = shapely.get_coordinates(hit, return_index=True)
            first = np.full(len(jj), -1); first[ix[::-1]] = np.arange(len(ix))[::-1]
            good = first >= 0
            line = shapely.linestrings(np.stack([edge[pi[jj[good]]], co[first[good]]], 1))
            li, bi = STRtree(bld).query(line, predicate='intersects')
            if len(li):
                deep = shapely.length(shapely.intersection(line[li], np.asarray(bld, dtype=object)[bi])) >= JOIN_GRAZE
                blocked = np.zeros(len(line), bool); blocked[li[deep]] = True
                if SIDEWALK_UNDER and seg_side is not None: blocked &= ~seg_side[si[jj[good]]]   # the street's own footway, under cover
                bd_ok[jj[np.flatnonzero(good)[blocked]]] = False

    def ways_with(mask):
        hit = collections.Counter(int(i) for i, _ in {(int(own[k, 0]), int(own[k, 1])) for k in pi[mask]})
        return {i for i, m in hit.items() if m >= BESIDE_SHARE * n[i]}
    got = ways_with(lv_ok & bd_ok)
    out = {}
    for i in sorted(got):
        t = CW[i]['t']; out[CW[i]['oid']] = t.get('tunnel') not in (None, 'no') or t.get('covered') not in (None, 'no')
    took = {'a level or layer apart': sorted(CW[i]['oid'] for i in ways_with(bd_ok) - got),
            'a building between': sorted(CW[i]['oid'] for i in ways_with(lv_ok) - got)}
    return out, took


def carpark_outlines(GEO):
    """The outlines of multi-storey car parks (parking=multi-storey, or building=parking) in the city's OpenStreetMap extract
    (GEO/osm/city.osm.pbf, as bake.sh cuts it), in the bake's metres: a car park for `car_park_ways` where the map does not
    draw its levels."""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): log('no OpenStreetMap extract at', pbf, '- car parks from their levels alone'); return []
    import osmium
    from shapely import wkb
    import geo as G_
    fab = osmium.geom.WKBFactory(); out = []
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        if not o.is_area() or (o.tags.get('parking') != 'multi-storey' and o.tags.get('building') != 'parking'): continue
        try: g = G_.to_local(wkb.loads(fab.create_multipolygon(o), hex=True))
        except Exception: continue
        if not g.is_valid: g = g.buffer(0)
        if not g.is_empty: out.append(g)
    log("multi-storey car parks' outlines", len(out)); return out


PLAZA_KEEP = ('level', 'layer', 'bridge', 'man_made', 'indoor', 'covered', 'location', 'tunnel', 'building', 'min_height', 'name',
              'highway', 'place', 'area')


def plaza_tags(GEO):
    """The tags osm_extract drops that say where a pedestrian area stands (PLAZA_KEEP: level, layer, bridge, man_made and the
    rest), for `plaza_spines`: each area of the city's OpenStreetMap extract (GEO/osm/city.osm.pbf) tagged place=square, or
    highway=pedestrian or footway as an area (a closed way of those needs area=yes), in the bake's metres.
    -> [(outline, {tag: value}, OSM id, from a way)]"""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): log('no OpenStreetMap extract at', pbf, "- pedestrian areas' levels unknown"); return []
    import osmium
    from shapely import wkb
    import geo as G_
    fab = osmium.geom.WKBFactory(); out = []
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        if not o.is_area(): continue
        t = o.tags; sq = t.get('place') == 'square'; hw = t.get('highway') in ('pedestrian', 'footway')
        if not (sq or hw) or (not sq and o.from_way() and t.get('area') != 'yes'): continue
        try: g = G_.to_local(wkb.loads(fab.create_multipolygon(o), hex=True))
        except Exception: continue
        if not g.is_valid: g = g.buffer(0)
        out.append((g, {k: t[k] for k in PLAZA_KEEP if k in t}, o.orig_id(), o.from_way()))
    log("pedestrian areas' tags", len(out)); return out


def paid_train(t):
    """A train's platform (round 16's rule), not a tram's or a bus's stop."""
    return t.get('train') == 'yes' or not (t.get('tram') == 'yes' or t.get('bus') == 'yes' or 'Tram' in t.get('network', '')
                                           or 'Stop ' in t.get('name', '') or t.get('route_ref'))


def paid_sides(GEO):
    """For BURIED_PAID: the map's fare gates, and each train station's paid side as they draw it (`paid_walk`), from the city's
    OpenStreetMap extract (GEO/osm/city.osm.pbf), in the bake's metres. A gate is a barrier=turnstile node, a barrier=gate
    with fee=yes, or any node of a barrier way that carries one (the gate line), kept with its level (the node's, else the
    way's); the gate lines are kept too, with theirs. A platform is a way tagged railway=platform of a train's (`paid_train`), its outline if closed, else 3 m about
    its line, named by the nearest named railway=station (a node, or an outline's middle) within PAID_OUT. The walked ways are those with a highway tag
    in PAID_WALK, not areas, within PAID_NEAR of a platform. -> dict(gates=[(x, y, level)], gate_lines=[([(x, y)], level)],
    stations=[(station's name, (x, y)
    of the platform's middle, closed, frozenset of the way ids its walk reached)], one for each platform walked,
    platforms=[(outline, level, station's name or None, light rail, walked, closed by the map, its points as drawn, ('w', its way's id))], one for each platform, for
    PAID_MARK: light rail's is tagged light_rail=yes or is of a network named Light Rail; walked, the walk above found ways on
    it; closed by the map, its walk does not get out, meets a gate (a node of a way it reached is a gate, or a way it reached
    crosses a gate line in plan at a level both may share), and reaches no node of a public way it does not walk (a highway
    not in PAID_WALK, not an area, not access=no or private: a road, a track, a service way), named=[(name, (x, y), light rail:
    station=light_rail or tram, or light_rail or tram=yes)], every named railway=station, for `platform_lines`)"""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): log('no OpenStreetMap extract at', pbf, "- stations' gates unknown"); return dict(gates=[], stations=[], platforms=[])
    import osmium
    import geo as G_
    def xy(loc): x, y = G_.fwd(loc.lon, loc.lat); return (float(x), float(y))
    gate, turn, stn, plats, lines, light, drawn, named, pkey = {}, set(), [], [], [], [], [], [], []
    def light_stn(t): return t.get('station') in ('light_rail', 'tram') or t.get('light_rail') == 'yes' or t.get('tram') == 'yes'
    for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.KeyFilter('barrier', 'railway')):
        t = o.tags
        if o.is_node():
            if t.get('barrier') == 'turnstile' or t.get('barrier') == 'gate' and t.get('fee') == 'yes':
                gate[o.id] = (xy(o.location), t.get('level')); turn.add(o.id)
            elif t.get('railway') == 'station' and t.get('name'):
                stn.append((t.get('name'), xy(o.location))); named.append((t.get('name'), xy(o.location), light_stn(t)))
        elif o.is_way():
            try: ns = [(n.ref, xy(n.location)) for n in o.nodes]
            except osmium.InvalidLocationError: continue
            if t.get('railway') == 'station' and t.get('name') and ns:   # a station drawn as an outline: its middle
                stn.append((t.get('name'), tuple(float(v) for v in np.mean([p for _, p in ns], axis=0)))); named.append((*stn[-1], light_stn(t)))
            if t.get('barrier') and len(ns) > 1 and any(k in turn for k, _ in ns):   # a gate line: its nodes are gates too
                for k, p in ns:
                    if gate.get(k, (None, None))[1] is None: gate[k] = (p, t.get('level'))
                lines.append((shapely.LineString([p for _, p in ns]), t.get('level')))
            if t.get('railway') == 'platform' and paid_train(t) and len(ns) > 1:
                g = shapely.Polygon([p for _, p in ns]) if len(ns) > 3 and ns[0][0] == ns[-1][0] else shapely.LineString([p for _, p in ns]).buffer(3)
                if not g.is_valid: g = g.buffer(0)
                plats.append((g, t.get('level'))); light.append(t.get('light_rail') == 'yes' or 'Light Rail' in t.get('network', ''))
                drawn.append([p for _, p in ns]); pkey.append(('w', o.id))
    G = [(p[0], p[1], lv) for p, lv in gate.values()]; GL = [(list(g.coords), lv) for g, lv in lines]
    if not plats: return dict(gates=G, gate_lines=GL, stations=[], platforms=[], named=named)
    near = shapely.union_all([g for g, _ in plats]).buffer(PAID_NEAR); shapely.prepare(near)
    walked, road = {}, set()   # way id -> ([node ids], {node id: (x, y)}, its tags of note); the public ways' nodes not walked
    for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.KeyFilter('highway')):
        if not o.is_way(): continue
        t = o.tags
        if t.get('area') == 'yes': continue
        on = t.get('highway') in PAID_WALK
        if not on and (not PAID_MARK or t.get('access') in ('no', 'private')): continue
        try: ns = [(n.ref, xy(n.location)) for n in o.nodes]
        except osmium.InvalidLocationError: continue
        if len(ns) < 2 or not near.intersects(shapely.LineString([p for _, p in ns])): continue
        if not on: road.update(k for k, _ in ns); continue
        walked[o.id] = ([k for k, _ in ns], dict(ns), {k: t.get(k) for k in ('highway', 'footway', 'name', 'level', 'layer') if k in t})
    out = paid_walk(set(gate), plats, stn, walked, lines)
    return dict(gates=G, gate_lines=GL, stations=out, platforms=paid_platforms(plats, light, stn, out, walked, set(gate), lines, road, drawn, pkey),
                named=named)


def paid_platforms(plats, light, stn, walks, walked, gate, lines, road, drawn=None, pkey=None):
    """paid_sides' platforms (its docstring): each platform with its station's name (the nearest named station within
    PAID_OUT, else None), whether light rail's, whether `paid_walk` walked it, whether the map closes it, and its points as
    drawn (`drawn`, in the platforms' order; None without) and its way, ('w', id) (`pkey`; None without). walks: paid_walk's result, one for each platform walked, in the
    platforms' order; road: the public ways' nodes not walked."""
    from scipy.spatial import cKDTree
    def lv(v): return set(str(v).split(';')) if v is not None else None
    def lvok(a, b): A, B = lv(a), lv(b); return A is None or B is None or bool(A & B)
    GL = [(shapely.LineString(cs), l) for cs, l in ((list(g.coords), l) for g, l in lines)]; lt = STRtree([g for g, _ in GL]) if GL else None
    sk = cKDTree(np.array([p for _, p in stn])) if stn else None
    by = {xy: (closed, ws) for _, xy, closed, ws in walks}   # a platform walked, by its middle (paid_walk's)
    out = []
    for k, ((g0, l0), lr) in enumerate(zip(plats, light)):
        c = g0.centroid; xy = (float(c.x), float(c.y)); d, q = sk.query(xy) if sk is not None else (math.inf, -1)
        w = by.get(xy); closed = False
        if w is not None and w[0]:
            met, public = 0, False
            for wid in w[1]:
                ns, pts, t = walked[wid]
                met += sum(1 for k in ns if k in gate); public = public or any(k in road for k in ns)
                if lt is not None:
                    for a, b in zip(ns, ns[1:]):
                        sg = shapely.LineString([pts[a], pts[b]])
                        met += sum(1 for j in lt.query(sg, predicate='intersects').tolist() if lvok(t.get('level'), GL[j][1]))
            closed = bool(met) and not public
        out.append((g0, l0, stn[q][0] if d <= PAID_OUT else None, lr, w is not None, closed, drawn[k] if drawn else None, pkey[k] if pkey else None))
    return out


def paid_walk(gate, plats, stn, walked, lines=()):
    """Round 16's walk (flood16), from each platform: from the nodes, 2 m or more inside it, of the walked ways on it at its
    level (where both give one), node by node along the walked ways; a gate is reached but not passed, and nor is a gate
    line where a way crosses it in plan with no node shared, at a level both may share (where both give one: Flinders
    Street's corridors from the platforms to the Swanston Street entrance cross the fences that carry its turnstiles so,
    between two of them). It gets out where it
    passes along a street's footway or crossing (footway=sidewalk or crossing), a named pedestrian street or living street,
    to a node that is not a gate, or reaches a node PAID_OUT or more from the platform. A platform whose walk does not get
    out is closed by its gates. Each platform is walked on its own: a station's platforms that no gate parts give the same
    walk, and a platform of another station near (Town Hall's in Melbourne, no gate mapped, by Flinders Street's) does not
    open theirs. gate: the gates' node ids; plats: [(outline, level tag)]; stn: [(name, (x, y))]; walked: {way id:
    ([node ids], {node id: (x, y)}, tags)}; lines: the gate lines, [(line, level tag)]. -> [(the nearest station's name, (x, y) of the platform's middle, closed,
    frozenset of the way ids reached)]"""
    from scipy.spatial import cKDTree
    def lv(v): return set(str(v).split(';')) if v is not None else None
    sk = cKDTree(np.array([p for _, p in stn])) if stn else None
    def lvok(a, b): A, B = lv(a), lv(b); return A is None or B is None or bool(A & B)
    lt = STRtree([g for g, _ in lines]) if lines else None
    P, adj, cut = {}, collections.defaultdict(set), collections.defaultdict(set)   # cut: the ways crossing a gate line at a node
    for w, (ns, pts, t) in walked.items():
        P.update(pts)
        near = [lines[j] for j in lt.query(shapely.LineString([pts[k] for k in ns]), predicate='intersects').tolist()] if lt is not None else []
        for a, b in zip(ns, ns[1:]):
            if a not in gate and b not in gate and any(lvok(t.get('level'), l) and shapely.LineString([pts[a], pts[b]]).intersects(g) for g, l in near):
                cut[a].add(w); cut[b].add(w); continue
            adj[a].add((b, w)); adj[b].add((a, w))
    WL = {w: shapely.LineString([pts[k] for k in ns]) for w, (ns, pts, t) in walked.items()}
    wt = STRtree([WL[w] for w in walked]); W = list(walked)
    out = []
    for g0, l0 in plats:
        c = g0.centroid; d, q = sk.query((c.x, c.y)) if sk is not None else (math.inf, -1)
        name = stn[q][0] if d <= PAID_OUT else 'a platform'; ps = [(g0, l0)]
        U = g0; inner = U.buffer(-2.0); shapely.prepare(inner)
        seeds = set()
        for q in wt.query(U, predicate='intersects').tolist():
            w = W[q]; t = walked[w][2]
            if not any(WL[w].intersects(g) and (l is None or lv(t.get('level')) is None and t.get('layer') == l or (lv(t.get('level')) or set()) & lv(l)) for g, l in ps): continue
            seeds |= {k for k in walked[w][0] if k not in gate and inner.contains(shapely.Point(P[k]))}
        if not seeds: continue
        par = {k: None for k in seeds}; dq = collections.deque(seeds); reached = set(); got_out = False
        while dq and not got_out:
            k = dq.popleft()
            if k in gate: continue
            reached |= cut[k]   # a way that crosses a gate line from here is reached as far as the line
            for k2, w in adj[k]:
                reached.add(w); t = walked[w][2]
                if k2 not in gate and (t.get('footway') in ('sidewalk', 'crossing') or t.get('highway') in ('pedestrian', 'living_street') and t.get('name')) \
                        or U.distance(shapely.Point(P[k2])) >= PAID_OUT: got_out = True; break
                if k2 not in par: par[k2] = k; dq.append(k2)
        out.append((name, (float(c.x), float(c.y)), not got_out, frozenset(reached)))
    log("stations' paid sides:", len(out), 'platforms walked;', sum(c for _, _, c, _ in out), 'closed by their gates, at',
        len({n for n, _, c, _ in out if c}), 'stations;', len(gate), 'gate nodes')
    return out


def car_park_ways(road, outlines):
    """A multi-storey car park's drives and levels, which are not walked on their edge (`facts`): the service ways under cover
    (a tunnel tag of any value but no, or covered=yes) in a car park, with no foot tag that people may walk there and no
    sidewalk tag. A car park is a cluster of service ways sharing nodes, each under cover or off the ground (a layer or level
    other than 0, not a bridge), that holds a parking aisle (its levels, as the map draws them) or a way half or more inside
    a multi-storey car park's outline (`carpark_outlines`). So the drive into one is not walked, whether a ramp in a tunnel,
    a passage under the building above or a covered way, and nor are the covered ways of its levels; a laneway through a
    building that leads to no car park keeps its walkers. road: the bake's roads (S['road']). -> (their way ids, the ids of
    every way of the car parks, those in the open too)"""
    cp = []
    for r in road:
        g, c, br, ly, svc, (oid, t) = r[0], r[1], r[3], r[5], r[9], r[-1]
        if c != 6: continue
        under = t.get('tunnel') not in (None, 'no') or t.get('covered') not in (None, 'no')
        off = (str(ly or '0') not in ('0', '') or t.get('level', '0') not in ('0', '')) and not br
        if under or off: cp.append((g, svc == 'parking_aisle', under, oid, t))
    if not cp: return set(), set()
    par = list(range(len(cp)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    first = {}
    for i, w in enumerate(cp):
        for p in shapely.get_coordinates(w[0]):
            j = first.setdefault(vk(*p), i)
            if j != i:
                a, b = find(i), find(j)
                if a != b: par[a] = b
    car = {find(i) for i, w in enumerate(cp) if w[1]}
    if outlines:
        G = np.array([w[0] for w in cp], dtype=object); ln = shapely.length(G)
        wi, oi = STRtree(outlines).query(G, predicate='intersects')
        if len(wi):
            f = shapely.length(shapely.intersection(G[wi], np.array(outlines, dtype=object)[oi])) / np.maximum(ln[wi], 1e-9)
            car |= {find(int(i)) for i in wi[f >= 0.5]}
    return ({w[3] for i, w in enumerate(cp) if w[2] and find(i) in car and not yes(w[4].get('foot')) and not any(k in w[4] for k in SIDEWALK_KEYS)},
            {w[3] for i, w in enumerate(cp) if find(i) in car})


def sealed(t, default):
    s = t.get('surface', '').split(';')[0]
    return True if s in SEALED else False if s in UNSEALED else default


def crossing_kind(t, sign=None):
    """signalised, marked or unmarked, from a crossing's tags (the way's, else the node's where it meets the street)."""
    for x in ([t] + ([sign] if sign else [])):
        cr, m = x.get('crossing', ''), x.get('crossing:markings', '')
        if cr == 'traffic_signals' or x.get('crossing:signals') == 'yes' or x.get('crossing_ref') in ('pelican', 'toucan', 'puffin', 'pegasus'): return 'signalised'
        if cr in ('zebra', 'marked', 'uncontrolled') or x.get('crossing_ref') == 'zebra' or m not in ('', 'no', 'surface'): return 'marked'
        if cr in ('unmarked', 'informal', 'no') or m in ('no', 'surface'): return 'unmarked'
    return 'unmarked'


def mapped_kind(hw, t, walk, ride):
    if t.get('footway') == 'crossing' or t.get('cycleway') == 'crossing' or t.get('path') == 'crossing' or t.get('bicycle') == 'crossing': return 'crossing'
    if hw == 'steps': return 'steps'
    if hw == 'pedestrian': return 'mall'
    if hw == 'track': return 'track' if not sealed(t, False) else ('shared' if walk and ride else 'cycleway' if ride else 'path')
    if walk and ride: return 'shared'
    if ride: return 'cycleway'
    if t.get('sac_scale') or (hw == 'path' and t.get('surface', '') in UNSEALED): return 'track'
    if t.get('footway') == 'sidewalk': return 'footpath'
    return 'path'


def side_tags(t, side):
    """A street's footpath on one side of the way ('left' or 'right'): 'yes', 'no', 'separate' or None (untagged)."""
    v = t.get(f'sidewalk:{side}') or t.get('sidewalk:both')
    if v is None:
        s = t.get('sidewalk')
        if s in ('both', 'yes'): v = 'yes'
        elif s == side: v = 'yes'
        elif s in ('left', 'right'): v = 'no'
        elif s in ('no', 'none'): v = 'no'
        elif s == 'separate': v = 'separate'
    if v in ('yes', 'both'): return 'yes'
    if v in ('no', 'none'): return 'no'
    if v == 'separate': return 'separate'
    return None


def lane_tag(t, side):
    v = t.get(f'cycleway:{side}') or t.get('cycleway:both') or t.get('cycleway') or ''
    return 'lane' if v in LANES else 'cycleway' if v in TRACKS else None


def drive(ow, x, hw):
    """Which way a carriageway's traffic runs along its way, as bake.py works it out: 1 along, -1 against, 0 both."""
    return 1 if ow in ('yes', '1', 'true') or (ow != 'no' and (x.get('junction') in ('roundabout', 'circular') or hw in ('motorway', 'motorway_link'))) else -1 if ow == '-1' else 0


# ------------------------------------------------------------------ the bake's state
def state(B):
    """What the network needs of bake.py's module, B, as a plain dict (picklable, for development). Layers extracted before
    osm_extract kept its 'fence' layer would leave `no_walk` without barriers or ditches, so they stop it here."""
    if 'fence' not in B.L: raise SystemExit('the layers have no fences, walls or ditches: delete osm/layers.pkl to extract them again')
    if 'station' not in B.L: raise SystemExit("the layers have no stations' buildings: delete osm/layers.pkl to extract them again")
    if 'ford' not in B.L: raise SystemExit('the layers have no fords: delete osm/layers.pkl to extract them again')
    return dict(road=B.L['road'], sign=B.L.get('sign', []), stop=B.L.get('stop'), ROADS=B.ROADS, PROF={k: v for k, v in B.PROF.items() if k[0] == 'r'},
                HG=B.HG, CELL=B.CELL, GX0=B.GX0, GN0=B.GN0, crossings=getattr(B.JN, 'crossings', None), CROSS_DIR=B.CROSS_DIR,
                AREAS=B.AREAS, area_order=B.area_order, LIMIT=B.LIMIT, GEO=B.GEO, WIDTH=B.WIDTH, DEFL=B.DEFL,
                PLAZA_BLD=plaza_buildings(B), PLAZA_TAGS=plaza_tags(B.GEO), PAID=paid_sides(B.GEO), COVER_IN=covered_inside(B.GEO, B.L['road']), CARPARKS=carpark_outlines(B.GEO), BLD=service_buildings(B.L['road'], getattr(B, 'bg', None)),
                NOWALK=no_walk(B.L), WATERX=water_crossings(B.L), RAIL=ground_rails(B.L), STATIONS=[g for g, *_ in B.L['station']])


def ground_rails(L):
    """The railway and tram tracks on the ground, as `no_walk` gives them and in its order: [(line, kind, layer)]."""
    return [(g, k, ly) for g, k, br, tn, ly, *_ in L.get('rail', ()) if not br and not tn]


def no_walk(L):
    """What a walker cannot step across, from the bake's layers (L): railway and tram tracks on the ground (not on a bridge
    or in a tunnel); the waterways' lines out of a tunnel or culvert (osm_extract's 'waterway', and the drains and ditches of
    its 'fence' layer) and the water areas' edges; the barriers drawn as ways ('fence': fences, walls, retaining walls,
    hedges, guard rails). A join may not cross one (`joiner`). -> [(line, kind)]"""
    out = [(g, k) for g, k, br, tn, *_ in L.get('rail', ()) if not br and not tn]
    out += [(g, k) for g, k, _, tn in L.get('waterway', ()) if not tn]
    out += [(shapely.boundary(g), 'water') for g, *_ in L.get('water', ())]
    out += [(g, k) for g, k, br, tn, _ in L.get('fence', ()) if not tn]
    return out


WET = ('stream', 'river', 'canal', 'drain', 'ditch', 'water')   # what `no_walk` calls water


def water_crossings(L):
    """Where a road or path crosses water, from the bake's layers (L): its bridges that cross a waterway's line or a water
    area, the culverts under it (a waterway's line in a tunnel, a drain or ditch among them, that a road or path crosses),
    and the piers, quays and breakwaters, which carry a path over water as a bridge does, and the fords (a node or way tagged
    `ford`), where people walk across. A loose join across water is laid only near one (`loose_joins`). -> [geometry]"""
    road = [r[0] for r in L.get('road', ())]
    wet = [g for g, *_ in L.get('waterway', ())] + [g for g, k, *_ in L.get('fence', ()) if k in WET] + [g for g, *_ in L.get('water', ())]
    out = []
    if wet:
        br = [r[0] for r in L.get('road', ()) if r[3]]
        if br: out += [br[i] for i in np.unique(STRtree(wet).query(br, predicate='intersects')[0])]
    cul = [g for g, _, _, tn in L.get('waterway', ()) if tn] + [g for g, k, _, tn, _ in L.get('fence', ()) if k in WET and tn]
    if cul and road: out += [cul[i] for i in np.unique(STRtree(road).query(cul, predicate='intersects')[0])]
    return out + [g for g, *_ in L.get('pier', ())] + [g for g, *_ in L.get('ford', ())]


def plaza_buildings(B):
    """The buildings (the bake's footprints, B.bg) that stand in a plaza area: what `plaza_room` takes from a plaza's room."""
    pl = [g for g, c in B.AREAS if c == 'plaza']; bg = getattr(B, 'bg', None)
    if not pl or bg is None or not len(bg): return []
    _, bi = STRtree(bg).query(pl, predicate='intersects')
    return [bg[k] for k in np.unique(bi)]


def service_buildings(road, bg):
    """The buildings (the bake's footprints, B.bg) within BLD_NEAR of a service way: those that can stand between a service way
    and a path beside it (`footway_beside`), or across a join `unwalk_beside` would make."""
    if bg is None or not len(bg): return []
    sv = [r[0] for r in road if r[1] == 6]
    if not sv: return []
    _, bi = STRtree(bg).query(sv, predicate='dwithin', distance=BLD_NEAR)
    return [bg[k] for k in np.unique(bi)]


S = None   # the state, global so that forked workers share it


def height(x, n): return tri(S['HG'], S['CELL'], S['GX0'], S['GN0'], x, n)


def width_of(c, link, hw, ln, ow, svc, x):
    """A carriageway's width, as bake.py works it out (for the ways it does not keep: those in tunnels)."""
    one = ow in ('yes', '1', '-1')
    d = 1 if link else (S['DEFL'][c] if (not one or c in (0,)) else max(1, S['DEFL'][c] - (1 if c > 3 else 0)))
    try: n = max(1, min(8, int(float(ln.split(';')[0]))))
    except Exception: n = d
    w = n * S['WIDTH'][c]
    if c == 5: w = max(w, 5.0 if one else 7.2); w += 1.8 if not one else 2.2
    if c in (2, 3, 4) and not link: w += 1.5
    if c in (0, 1): w += 2.2
    if c == 6: w = 3.2 if svc in ('driveway', 'parking_aisle', 'alley', 'drive-through') else 4.4
    return w


class Line:
    """A stretch of the network before it is cut into links: a polyline in the bake's metres (east, north), what it is, how its
    heights are found, and the points where it must be cut (splits: distance along it, the point)."""
    __slots__ = ('c', 'a', 'z', 'src', 'splits', 'way')

    def __init__(s, c, a, z, src, way=None):
        s.c = np.asarray(c, float); s.a = a; s.z = z; s.src = src; s.splits = []; s.way = way


class Net:
    def __init__(s):
        s.lines = []; s.kind_at = {}; s.stops = []; s.stats = collections.Counter(); s.report = {}; s.beside = {}; s.was_walked = collections.defaultdict(list)
        s.mp_storey = None; s.storey_refused = []; s.storey_laid = []   # STOREY_JOINS: each mapped path's storeys; the joins noted

    def add(s, c, a, z, src, way=None):
        c = np.asarray(c, float)
        if len(c) < 2: return None
        keep = np.concatenate([[True], np.hypot(*np.diff(c, axis=0).T) > 1e-3])
        c = c[keep]
        if len(c) < 2 or cum(c)[-1] < 0.05: return None
        s.lines.append(Line(c, a, z, src, way)); return len(s.lines) - 1

    def split(s, i, p):
        """Cut line i at the point nearest p (moved onto p); returns p."""
        L = s.lines[i]; d = float(shapely.line_locate_point(shapely.linestrings(L.c), shapely.points(p)))
        L.splits.append((d, (float(p[0]), float(p[1])))); return p


# ------------------------------------------------------------------ streets: chains of carriageway between junctions
def chains(ways):
    """Chains of carriageway ways: each a run of ways joined end to end where nothing else meets, from a junction (three or
    more arms), a dead end or a loop's start to the next. -> (chains as [(way, first vertex, last vertex, +1 along the way or
    -1 against)], the keys where three or more arms meet, every vertex key's count of arms)."""
    occ = collections.defaultdict(list)
    for wi, c in enumerate(ways):
        for j in range(len(c)): occ[vk(*c[j])].append((wi, j))
    arms = {key: sum((j > 0) + (j < len(ways[wi]) - 1) for wi, j in v) for key, v in occ.items()}
    brk = {key for key, n in arms.items() if n != 2}
    spans = []
    for wi, c in enumerate(ways):
        idx = [0] + [j for j in range(1, len(c) - 1) if vk(*c[j]) in brk] + [len(c) - 1]
        spans += [(wi, a, b) for a, b in zip(idx, idx[1:]) if b > a]
    ends = collections.defaultdict(list)
    for si, (wi, a, b) in enumerate(spans): ends[vk(*ways[wi][a])].append((si, 0)); ends[vk(*ways[wi][b])].append((si, 1))
    used = np.zeros(len(spans), bool); out = []

    def key_of(si, e): wi, a, b = spans[si]; return vk(*ways[wi][a if e == 0 else b])

    def onward(si, e):
        """The span the chain carries on into from span si's end e, and which of its ends it enters by."""
        k = key_of(si, e)
        if k in brk or len(ends[k]) != 2: return None
        o = [x for x in ends[k] if x != (si, e)]
        return o[0] if o else None
    for s0 in range(len(spans)):
        if used[s0]: continue
        used[s0] = True; seq = collections.deque([(s0, 1)])
        cur, e = s0, 1
        while True:   # forward from s0's last vertex
            nx = onward(cur, e)
            if nx is None or used[nx[0]]: break
            sj, ej = nx; used[sj] = True; d = 1 if ej == 0 else -1; seq.append((sj, d)); cur, e = sj, (1 if d == 1 else 0)
        cur, e = s0, 0
        while True:   # back from s0's first vertex
            nx = onward(cur, e)
            if nx is None or used[nx[0]]: break
            sj, ej = nx; used[sj] = True; d = 1 if ej == 1 else -1; seq.appendleft((sj, d)); cur, e = sj, (0 if d == 1 else 1)
        out.append([(spans[si][0], spans[si][1], spans[si][2], d) for si, d in seq])
    junction = {key for key, n in arms.items() if n >= 3}
    return out, junction, arms


def frames(P):
    """Each vertex's mitred normal (to the left) and its stretch, as bake.py's ribbons have them."""
    d = np.diff(P, axis=0); ln = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9); u = d / ln[:, None]
    nrm = np.column_stack([-u[:, 1], u[:, 0]]); a = np.vstack([nrm[:1], nrm]); b = np.vstack([nrm, nrm[-1:]])
    m = a + b; ml = np.hypot(m[:, 0], m[:, 1]); m = np.where(ml[:, None] < 0.3, b, m / np.maximum(ml, 1e-6)[:, None])
    k = np.clip(1 / np.maximum((m * b).sum(1), 0.5), 1, 1.8)
    return m * k[:, None], u


def vertex_offsets(seg):
    """Per-vertex offsets from per-segment ones (NaN where a segment has none): the mean of the segments either side."""
    a = np.concatenate([seg[:1], seg]); b = np.concatenate([seg, seg[-1:]])
    return np.where(np.isnan(a), b, np.where(np.isnan(b), a, (a + b) / 2))


def runs(vals):
    """Runs of equal values: [(first, last + 1, value)]."""
    out, i = [], 0
    for j in range(1, len(vals) + 1):
        if j == len(vals) or vals[j] != vals[i]: out.append((i, j, vals[i])); i = j
    return out


class Chain:
    __slots__ = ('P', 's', 'L', 'wi', 'd', 'keys', 'mk', 'side', 'reason', 'mreason', 'xs', 'splits', 'junk', 'trim', 'pt')


def streets(net, CW, ways, mapped_segs, sign_at):
    """Footpaths, riding links, corners and crossings along every carriageway (CW: each way's facts; ways: its points)."""
    chs, junction, arms = chains(ways)
    log('streets', len(CW), 'ways in', len(chs), 'chains;', len(junction), 'junctions')
    C = []
    for seq in chs:
        pts, wi_, d_ = [], [], []
        for wi, a, b, d in seq:
            c = ways[wi][a:b + 1] if d == 1 else ways[wi][a:b + 1][::-1]
            pts.append(c if not pts else c[1:]); wi_ += [wi] * (len(c) - 1); d_ += [d] * (len(c) - 1)
        ch = Chain(); ch.P = np.vstack(pts); ch.s = cum(ch.P); ch.L = ch.s[-1]; ch.wi = np.array(wi_); ch.d = np.array(d_)
        ch.keys = (vk(*ch.P[0]), vk(*ch.P[-1])); ch.side = {}; ch.reason = {}; ch.mreason = ch.reason; ch.xs = []; ch.splits = {1: [], -1: []}; ch.junk = False
        ch.trim = {}; ch.pt = {}
        if ch.L > 0.05: C.append(ch)
    # where each way runs in which chain, so that a crossing found by road and distance can be placed on its chain
    on = collections.defaultdict(list)
    for ci, ch in enumerate(C):
        off = 0.0
        for q0, q1, (wi, d) in runs(list(zip(ch.wi.tolist(), ch.d.tolist()))):
            sw = CW[wi]['sw']; ln = ch.s[q1] - ch.s[q0]
            seg0 = ch.P[q0]; j = int(np.argmin(np.hypot(*(ways[wi] - seg0).T)))   # the way's vertex where this run starts
            on[wi].append((ci, ch.s[q0], ch.s[q1], sw[j], d))
    # what each side of each chain carries, segment by segment
    for ch in C:
        n = len(ch.P) - 1; W = [CW[w] for w in ch.wi]
        for sg in (1, -1):
            foot = []; ride = []
            for q in range(n):
                f = W[q]; wside = 'left' if sg * ch.d[q] > 0 else 'right'; h = f['w'] / 2
                st = f['foot'][wside]
                if st == 'yes' or (st is None and f['casing']):
                    wd, off = (DECK_FOOT if f['deck'] else CASING.get(f['c'], TAGGED_FOOT) if st is None or f['casing'] else TAGGED_FOOT)
                    foot.append((h + off, wd, 1 if st == 'yes' else 0, wside))
                else: foot.append(None)
                trav = sg * ch.d[q]   # the way's own direction for the traffic on this side (+1 along it)
                if trav in f['dirs']:
                    lane = lane_tag(f['t'], wside)
                    walk = f['walkedge'][wside]
                    ride.append((max(h - RIDE_IN, 0.5), 'lane' if lane == 'lane' else 'cycleway' if lane == 'cycleway' else 'street', walk, wside))
                else: ride.append(None)
            ch.side[('f', sg)] = foot; ch.side[('r', sg)] = ride
    # a footpath beside a street is not inferred where a mapped path runs beside it (it is the footpath), nor where the other
    # carriageway of a divided road runs the other way (the median): tested every SAMPLE metres along each side
    probes, owner, medp, mown, mfp, mfo = [], [], [], [], [], []
    every = CORNER_OWN == 'mapped' and (CORNER_SEP_FOOT or CORNER_MEDIAN)   # the tests also where no footpath is (`on_mapped`'s)
    for ci, ch in enumerate(C):
        own = any(x is not None for sg in (1, -1) for x in ch.side[('f', sg)])
        if not own and not every: continue
        ss = np.arange(SAMPLE / 2, ch.L, SAMPLE) if ch.L > SAMPLE else np.array([ch.L / 2])
        q = np.clip(np.searchsorted(ch.s, ss, 'right') - 1, 0, len(ch.P) - 2)
        p = at(ch.P, ch.s, ss); u = ch.P[q + 1] - ch.P[q]; u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]; nm = np.column_stack([-u[:, 1], u[:, 0]])
        h = np.array([CW[ch.wi[j]]['w'] / 2 for j in q]); one = np.array([CW[ch.wi[j]]['drive'] != 0 for j in q])
        trav = np.array([CW[ch.wi[j]]['drive'] * ch.d[j] for j in q])
        ch.mreason = {1: np.zeros(len(ss), 'u1'), -1: np.zeros(len(ss), 'u1'), 'ss': ss}
        if own: ch.reason = ch.mreason   # else the footpaths' and crossings' tests see none, as before
        for sg in (1, -1):
            a = p + nm * sg * np.maximum(h + COVER_BAND[0], COVER_MID)[:, None]; b = p + nm * sg * (h + COVER_BAND[1])[:, None]
            probes.append(shapely.linestrings(np.stack([a, b], 1))); owner.append(np.column_stack([np.full(len(ss), ci), np.full(len(ss), sg), np.arange(len(ss)), u[:, 0], u[:, 1]]))
            if one.any():
                k = np.flatnonzero(one); a = p[k] + nm[k] * sg * (h[k] + 0.3)[:, None]; b = p[k] + nm[k] * sg * (h[k] + MEDIAN_REACH)[:, None]
                tv = u[k] * trav[k][:, None]
                medp.append(shapely.linestrings(np.stack([a, b], 1))); mown.append(np.column_stack([np.full(len(k), ci), np.full(len(k), sg), k, tv[:, 0], tv[:, 1]]))
            if MEDIAN_FOOT and own:   # beyond an inferred footpath's middle, MEDIAN_FAR out: another carriageway there is a median's
                per = ch.side[('f', sg)]
                off = np.array([np.nan if per[j] is None or per[j][2] != 0 else per[j][0] for j in q])
                k = np.flatnonzero(np.isfinite(off))
                if len(k):
                    a = p[k] + nm[k] * sg * off[k][:, None]; b = p[k] + nm[k] * sg * (off[k] + MEDIAN_FAR)[:, None]
                    mfp.append(shapely.linestrings(np.stack([a, b], 1)))
                    mfo.append(np.column_stack([np.full(len(k), ci), np.full(len(k), sg), k, u[k, 0], u[k, 1], ch.wi[q[k]]]))
    if probes:
        probes = np.concatenate(probes); owner = np.concatenate(owner)
        segs, sdir = mapped_segs
        if len(segs):
            pi, si = STRtree(segs).query(probes, predicate='intersects')
            ok = np.abs((owner[pi, 3:5] * sdir[si]).sum(1)) > COVER_ANGLE
            for i in np.unique(pi[ok]):
                ci, sg, j = int(owner[i, 0]), int(owner[i, 1]), int(owner[i, 2]); C[ci].mreason[sg][j] = 1
        if medp:
            medp = np.concatenate(medp); mown = np.concatenate(mown)
            cw_segs, cw_dir, cw_way = [], [], []
            for wi, f in enumerate(CW):
                if f['c'] > 5 or f['drive'] == 0: continue
                c = ways[wi]; d = np.diff(c, axis=0); ln = np.maximum(np.hypot(*d.T), 1e-9)
                cw_segs.append(shapely.linestrings(np.stack([c[:-1], c[1:]], 1))); cw_dir.append(d / ln[:, None] * f['drive']); cw_way.append(np.full(len(d), wi))
            if cw_segs:
                cw_segs = np.concatenate(cw_segs); cw_dir = np.concatenate(cw_dir)
                pi, si = STRtree(cw_segs).query(medp, predicate='intersects')
                ok = (mown[pi, 3:5] * cw_dir[si]).sum(1) < -MEDIAN_ANGLE
                for i in np.unique(pi[ok]):
                    ci, sg, j = int(mown[i, 0]), int(mown[i, 1]), int(mown[i, 2]); C[ci].mreason[sg][j] = 2
        if mfp:   # MEDIAN_FOOT: reason 2 too, a side walked by no one (the corner tests read it so); a mapped path's 1 stands
            mfp = np.concatenate(mfp); mfo = np.concatenate(mfo); polys, pdir, pway = [], [], []
            for wi, f in enumerate(CW):
                c = ways[wi]; d = np.diff(c, axis=0); ln = np.maximum(np.hypot(*d.T), 1e-9)
                polys.append(shapely.buffer(shapely.linestrings(np.stack([c[:-1], c[1:]], 1)), f['w'] / 2, cap_style='flat'))
                pdir.append(d / ln[:, None]); pway.append(np.full(len(d), wi))
            polys = np.concatenate(polys); pdir = np.concatenate(pdir); pway = np.concatenate(pway)
            tn = np.array([bool(f['tn']) for f in CW]); dk = np.array([bool(f['deck']) for f in CW])
            pi, si = STRtree(polys).query(mfp, predicate='intersects')
            own_, oth = mfo[pi, 5].astype(int), pway[si]
            ok = (oth != own_) & (tn[oth] == tn[own_]) & (dk[oth] == dk[own_]) & (np.abs((mfo[pi, 3:5] * pdir[si]).sum(1)) > COVER_ANGLE)
            nmed = 0
            for i in np.unique(pi[ok]):
                ci, sg, j = int(mfo[i, 0]), int(mfo[i, 1]), int(mfo[i, 2])
                if C[ci].mreason[sg][j] == 0: C[ci].mreason[sg][j] = 2; nmed += 1
            net.stats['footpath samples between two carriageways, not inferred (MEDIAN_FOOT)'] = nmed
            log('footpath samples between two carriageways, not inferred (MEDIAN_FOOT):', nmed)
            TR = [g_ for g_, k_, ly_ in S.get('RAIL', ()) if k_ in TRACK_KINDS and ground_layer(ly_)] if TRACK_CLEAR else []
            if TR:   # TRACK_CLEAR: nor where its middle lies in a tram's swept path (a track running with it within TRACK_HALF)
                fp = shapely.get_point(mfp, 0); G = np.asarray(TR, dtype=object)
                pi, ti = STRtree(TR).query(fp, predicate='dwithin', distance=TRACK_HALF)
                dl = shapely.line_locate_point(G[ti], fp[pi])
                v = shapely.get_coordinates(shapely.line_interpolate_point(G[ti], dl + 1)) - shapely.get_coordinates(shapely.line_interpolate_point(G[ti], np.maximum(dl - 1, 0)))
                v = v / np.maximum(np.hypot(*v.T), 1e-9)[:, None]
                ok = np.abs((v * mfo[pi, 3:5]).sum(1)) >= math.cos(math.radians(RAIL_ALONG_DEG)); ntr = 0
                for i in np.unique(pi[ok]):
                    ci, sg, j = int(mfo[i, 0]), int(mfo[i, 1]), int(mfo[i, 2])
                    if C[ci].mreason[sg][j] == 0: C[ci].mreason[sg][j] = 2; ntr += 1
                net.stats["footpath samples in a tram's swept path, not inferred (TRACK_CLEAR)"] = ntr
                log("footpath samples in a tram's swept path, not inferred (TRACK_CLEAR):", ntr)
    # blocked stretches: gaps of up to two samples between blocked samples are blocked; a lone blocked sample within a chain is not
    for ch in C:
        if not len(ch.mreason): continue
        for sg in (1, -1):
            r = ch.mreason[sg]; b = r > 0
            if b.any():
                for i0, i1, v in runs(b.tolist()):
                    if not v and 0 < i0 and i1 < len(b) and i1 - i0 <= 2: b[i0:i1] = True
                for i0, i1, v in runs(b.tolist()):
                    if v and i1 - i0 == 1 and 0 < i0 and i1 < len(b): b[i0:i1] = False
            ch.mreason[sg] = np.where(b, np.maximum(r, 1), 0)
    # junctions, and junctions joined by a short street into one
    parent = {}
    def find(k):
        while parent.get(k, k) != k: k = parent[k]
        return k
    for ci, ch in enumerate(C):
        if ch.L < CLUSTER and ch.keys[0] in junction and ch.keys[1] in junction and ch.keys[0] != ch.keys[1]:
            a, b = find(ch.keys[0]), find(ch.keys[1])
            if a != b: parent[a] = b
            ch.junk = True   # inside a junction: no footpath of its own
    groups = collections.defaultdict(list)   # junction (its cluster's root) -> arms (chain, end)
    for ci, ch in enumerate(C):
        if ch.junk: continue
        for e in (0, 1):
            if ch.keys[e] in junction: groups[find(ch.keys[e])].append((ci, e))
    net.stats['junctions'] = len(groups)
    return C, groups, on, junction, arms


def side_line(ch, kind, sg):
    """The whole offset line of one side of a chain (NaN offsets where it carries nothing)."""
    m, _ = frames(ch.P); per = ch.side[(kind, sg)]
    off = np.array([np.nan if x is None else x[0] for x in per])
    return ch.P + m * (sg * vertex_offsets(off))[:, None]


def intervals(ch, kind, sg):
    """The stretches of a chain's side that carry a footpath (kind 'f') or a riding link ('r'): [(s0, s1, attrs)], a footpath's
    without its blocked samples."""
    per = ch.side[(kind, sg)]; out = []
    vals = [(None if x is None else (int(ch.wi[q]), int(ch.d[q])) + tuple(x[1:])) for q, x in enumerate(per)]
    for q0, q1, v in runs(vals):
        if v is None: continue
        s0, s1 = ch.s[q0], ch.s[q1]
        if kind == 'f' and len(ch.reason):
            ss, r = ch.reason['ss'], ch.reason[sg]; cuts = [s0]
            for i0, i1, b in runs((r > 0).tolist()):
                if not b: continue
                a, z = (0.0 if i0 == 0 else ss[i0] - SAMPLE / 2), (ch.L if i1 == len(ss) else ss[i1 - 1] + SAMPLE / 2)
                cuts.append((a, z))
            free = [(s0, s1)]
            for a, z in cuts[1:]:
                free = [p for lo, hi in free for p in ((lo, min(hi, a)), (max(lo, z), hi)) if p[1] - p[0] > 1e-6]
            out += [(a, z, v) for a, z in free if z - a >= 4.0]
        else: out.append((s0, s1, v))
    return out


def clean(c):
    """A polyline without its non-finite points and repeated ones, or None if fewer than two are left."""
    c = np.asarray(c, float); c = c[np.isfinite(c).all(1)]
    if len(c) < 2: return None
    c = c[np.concatenate([[True], np.hypot(*np.diff(c, axis=0).T) > 1e-6])]
    return c if len(c) >= 2 else None


def outward(line, s, L, e, reach):
    """The first `reach` metres of a chain's side line from end e (0 its start, 1 its end), running away from that end."""
    return cut(line, s, 0.0, min(L, reach)) if e == 0 else cut(line, s, max(0.0, L - reach), L)[::-1]


def lay_streets(net, C, groups, on, junction, arms, CW, ways, cross_keys, JX, CROSS_DIR):
    """Turn each chain's sides into lines: footpaths trimmed to meet at the junctions' corners, riding links that taper into
    the junctions' nodes, and the crossings (the junction step's, and one implied at each arm of every junction)."""
    FI, RI, FL, RL = {}, {}, {}, {}
    net.corner_cand = []; net.corner_out = []; net.corner_kept_n = 0   # CORNER_GUARD's: the corners laid and marked (line, key)
    # in its build with them; those left out ((middle), key) in the others; those laid as the guard kept them
    for ci, ch in enumerate(C):
        for sg in (1, -1):
            FI[ci, sg] = [] if ch.junk else [[a, z, v, None, None] for a, z, v in intervals(ch, 'f', sg)]
            RI[ci, sg] = intervals(ch, 'r', sg)
            if FI[ci, sg]: FL[ci, sg] = side_line(ch, 'f', sg)
            if RI[ci, sg]: RL[ci, sg] = side_line(ch, 'r', sg)
    # where crossings already stand on each chain: the mapped crossing ways' nodes on it, and the junction step's crossings
    jx = []
    for ci, ch in enumerate(C):
        for q in range(1, len(ch.P) - 1):
            if vk(*ch.P[q]) in cross_keys: ch.xs.append(ch.s[q])
    for wi, items in JX.items():
        for sc_road, lit, painted, reach in items:
            for ci, s0, s1, sw0, d in on.get(wi, ()):
                x = s0 + (sc_road - sw0) * d
                if s0 - 1e-6 <= x <= s1 + 1e-6:
                    ch = C[ci]; p = at(ch.P, ch.s, x)[0]; ch.xs.append(x)
                    if (round(p[0] * 4), round(p[1] * 4)) not in CROSS_DIR:
                        jx.append((ci, x, 'signalised' if lit else 'marked' if painted else 'unmarked'))
                    break

    def touching(ci, sg, e):
        iv = FI[ci, sg]
        if not iv: return None
        ch = C[ci]
        if e == 0 and iv[0][0] <= 1.0: return iv[0]
        if e == 1 and iv[-1][1] >= ch.L - 1.0: return iv[-1]
        return None

    def end_reason(ci, sg, e):
        ch = C[ci]
        if not len(ch.reason): return 0
        r = ch.reason[sg]; return int(r[0] if e == 0 else r[-1])

    def end_mreason(ci, sg, e):   # as end_reason, with the tests made where the chain has no footpath (CORNER_SEP_FOOT, _MEDIAN)
        ch = C[ci]
        if not len(ch.mreason): return 0
        r = ch.mreason[sg]; return int(r[0] if e == 0 else r[-1])

    def near_mapped(ci, sg, e):   # a mapped footway along the side within SEP_REACH of the junction (reason 1 at a sample)
        ch = C[ci]
        if not len(ch.mreason): return False
        ss, r = ch.mreason['ss'], ch.mreason[sg]; k = ss <= SEP_REACH if e == 0 else ss >= ch.L - SEP_REACH
        return bool((r[k] == 1).any())

    def on_mapped(arm):
        """Whether both sides of an arm, where it meets the junction, are walked on mapped footways: tagged
        sidewalk=separate, or a side the bake would give a footpath where the footpath test found a mapped path beside it
        (reason 1) or the other carriageway (2). Not a side walked on its edge, nor one with no walkers. CORNER_SEP_FOOT: a
        side tagged separate only where a mapped footway lies along it near the junction; CORNER_MEDIAN: a divided road's
        median side, whatever its tags, as walked by no one."""
        ch = C[arm['ci']]; q = 0 if arm['e'] == 0 else len(ch.P) - 2; f = CW[ch.wi[q]]
        for sd in (1, -1):
            if CORNER_MEDIAN and end_mreason(arm['ci'], sd, arm['e']) == 2: continue
            if f['foot']['left' if sd * ch.d[q] > 0 else 'right'] == 'separate':
                if CORNER_SEP_FOOT and not near_mapped(arm['ci'], sd, arm['e']): return False
                continue
            if ch.side[('f', sd)][q] is not None and end_reason(arm['ci'], sd, arm['e']) in (1, 2): continue
            return False
        return True
    corners = []
    for root, arm_list in groups.items():
        keys = {C[ci].keys[e] for ci, e in arm_list}
        ctr = np.mean([C[ci].P[0 if e == 0 else -1] for ci, e in arm_list], axis=0)
        info = []
        for ci, e in arm_list:
            ch = C[ci]; x = min(15.0, ch.L); p = at(ch.P, ch.s, x if e == 0 else ch.L - x)[0]
            ang = math.atan2(p[1] - ctr[1], p[0] - ctr[0]); left = 1 if e == 0 else -1
            info.append(dict(ci=ci, e=e, ang=ang, left=left, right=-left, trim={1: 0.0, -1: 0.0}, joined=set(),
                             iv={sd: touching(ci, sd, e) for sd in (1, -1)}))
        info.sort(key=lambda a: a['ang'])
        seq = [(n, side) for n in range(len(info)) for side in ('right', 'left')]
        have = {(n, side): touching(info[n]['ci'], info[n][side], info[n]['e']) is not None for n, side in seq}
        for i, (n, side) in enumerate(seq):
            if side != 'left' or not have[n, side]: continue
            nxt = next((seq[(i + j) % len(seq)] for j in range(1, len(seq)) if have[seq[(i + j) % len(seq)]]), None)
            if nxt is None or nxt[1] != 'right': continue
            a, b = info[n], info[nxt[0]]
            if a is b and CORNER_OWN is False: continue   # its own two sides (on, as before)
            own_out = a is b and CORNER_OWN == 'mapped' and all(on_mapped(o) for o in info if o is not a)
            if own_out and not CORNER_GUARD: continue
            ia, ib = touching(a['ci'], a['left'], a['e']), touching(b['ci'], b['right'], b['e'])
            ca, cb = C[a['ci']], C[b['ci']]
            la = outward(FL[a['ci'], a['left']], ca.s, ca.L, a['e'], CORNER_REACH + 5)
            lb = outward(FL[b['ci'], b['right']], cb.s, cb.L, b['e'], CORNER_REACH + 5)
            la, lb = clean(la), clean(lb)
            if la is None or lb is None: continue
            key = None
            if own_out:   # CORNER_GUARD: laid and marked in its first build; in the second, left out unless the guard kept it
                key = (vk(*ctr), round(a['ang'], 3))
                if not CORNER_PROBE:
                    if key not in CORNER_KEPT: net.corner_out.append((tuple((la[0] + lb[0]) / 2), key)); continue
                    net.corner_kept_n += 1; key = None
            try: hit = shapely.intersection(shapely.linestrings(la), shapely.linestrings(lb)) if a is not b else None
            except shapely.errors.GEOSException: hit = None
            pts = shapely.get_coordinates(hit) if hit is not None and not hit.is_empty else np.zeros((0, 2))
            done = False
            if len(pts):
                pt = pts[np.argmin(np.hypot(*(pts - ctr).T))]
                da = float(shapely.line_locate_point(shapely.linestrings(la), shapely.points(pt)))
                db = float(shapely.line_locate_point(shapely.linestrings(lb), shapely.points(pt)))
                la_len = ia[1] - ia[0]; lb_len = ib[1] - ib[0]
                if da <= CORNER_REACH and db <= CORNER_REACH and da < la_len - 1.0 and db < lb_len - 1.0:
                    for arm, iv, dd, sd in ((a, ia, da, a['left']), (b, ib, db, b['right'])):
                        ch = C[arm['ci']]
                        if arm['e'] == 0: iv[0] = max(iv[0], dd); iv[3] = tuple(pt)
                        else: iv[1] = min(iv[1], ch.L - dd); iv[4] = tuple(pt)
                        arm['trim'][sd] = dd
                    done = True
            if not done:
                pa, pb = la[0], lb[0]; g = float(np.hypot(*(pa - pb)))
                if g < 0.5 and key is None:
                    m = tuple((pa + pb) / 2)
                    for arm, iv in ((a, ia), (b, ib)):
                        if arm['e'] == 0: iv[3] = m
                        else: iv[4] = m
                elif g < CORNER_GAP: corners.append(('c', a, ia, b, ib, key)); a['joined'].add(a['left']); b['joined'].add(b['right'])
        # a footpath that meets no other at the junction stops where the street it meets has its own footpaths
        for arm in info:
            others = [CW[C[o['ci']].wi[0 if o['e'] == 0 else -1]]['w'] / 2 for o in info if o is not arm]
            if not others: continue
            back = max(others) + CASING[5][1]; ch = C[arm['ci']]
            for sd, iv in arm['iv'].items():
                if iv is None or sd in arm['joined'] or arm['trim'][sd] or (iv[3] if arm['e'] == 0 else iv[4]) is not None: continue
                if arm['e'] == 0: iv[0] = max(iv[0], min(back, 0.45 * ch.L))
                else: iv[1] = min(iv[1], ch.L - min(back, 0.45 * ch.L))
                arm['trim'][sd] = min(back, 0.45 * ch.L)
        # an implied crossing of each arm just beyond its corners, unless a crossing stands near; a divided road's two
        # carriageways (arms with only the median between them) are crossed as one
        groups_ = []
        for n, arm in enumerate(info):
            if groups_ and end_reason(groups_[-1][-1]['ci'], groups_[-1][-1]['left'], groups_[-1][-1]['e']) == 2 and end_reason(arm['ci'], arm['right'], arm['e']) == 2:
                groups_[-1].append(arm)
            else: groups_.append([arm])
        for grp in groups_:
            pts, ends, skip = [], [], False
            for arm in grp:
                ch = C[arm['ci']]; f = CW[ch.wi[0 if arm['e'] == 0 else -1]]
                x = max(arm['trim'][1], arm['trim'][-1], 1.0) + CROSS_BEYOND; x = min(x, 0.45 * ch.L, 30.0)
                sc = x if arm['e'] == 0 else ch.L - x
                near = [abs(xx - (0 if arm['e'] == 0 else ch.L)) for xx in ch.xs]
                if f['deck'] or f['tn'] or f['c'] == 0 or any(v <= CROSS_NEAR for v in near): skip = True; break
                arm['sc'] = sc
            if skip: continue
            a1, an = grp[0], grp[-1]
            r_ok = a1['iv'][a1['right']] is not None or end_reason(a1['ci'], a1['right'], a1['e']) == 1
            l_ok = an['iv'][an['left']] is not None or end_reason(an['ci'], an['left'], an['e']) == 1
            if not (r_ok and l_ok): continue
            corners.append(('x', grp))
    return FI, RI, FL, RL, jx, corners



# ------------------------------------------------------------------ the whole network
PATH_W = {'footway': 1.8, 'path': 1.8, 'cycleway': 2.4, 'steps': 1.8, 'pedestrian': 5.0, 'track': 2.4}


def width_tag(v):
    try: return float(str(v).strip().removesuffix('m').strip())
    except Exception: return None


def attrs(kind, walk, ride, mapped, **kw):
    a = dict(kind=kind, walk=bool(walk), ride=bool(ride), oneway=False, mapped=mapped, width=None, lit=False, sealed=True,
             bridge=False, tunnel=False, beside=None, crossing=None)
    a.update(kw); return a


def zmode(f, off):
    """How a line's heights are found: on a bridge's deck (PROF of ROADS[k], raised by off), in a tunnel, or on the ground."""
    return ('d', f['k'], off) if f['deck'] else ('t',) if f['tn'] else ('g',)


def level(L): return L.z[:2] if L.z[0] == 'd' else L.z[0]


def storey_of(hw, t):
    """STOREY_JOINS: a mapped path's storeys as its level tag names them (`levels_of`: a set, or None) and whether it is a
    way between storeys (a stair, escalator, lift or ramp: highway steps or elevator, conveying=*, incline=*, ramp=yes)."""
    return levels_of(t.get('level')), (hw in ('steps', 'elevator') or t.get('conveying') not in (None, 'no')
                                       or t.get('incline') not in (None, 'no') or t.get('ramp') == 'yes')


def storey_gap(net, a, b):
    """STOREY_JOINS: how many storeys a join between lines a and b (Line objects) would step by the map: the least difference
    between their level tags' levels; None where either is not a mapped path with a level tag, either is a way between storeys,
    or the two share a level."""
    if not STOREY_JOINS: return None
    sa = net.mp_storey[a.way] if a.src[0] == 'w' and a.way is not None and getattr(net, 'mp_storey', None) else None
    sb = net.mp_storey[b.way] if b.src[0] == 'w' and b.way is not None and getattr(net, 'mp_storey', None) else None
    if not sa or not sb or sa[1] or sb[1] or not sa[0] or not sb[0] or sa[0] & sb[0]: return None
    return min(abs(x - y) for x in sa[0] for y in sb[0])


def storey_note(net, where, a, b, p, q, gap, instead=None):
    """STOREY_JOINS: a join refused (instead given: whether another was laid in its place) or laid one storey apart, for
    `storey_screen`."""
    r = dict(where=where, a=a, b=b, p=(float(p[0]), float(p[1])), q=(float(q[0]), float(q[1])), gap=float(gap),
             m=round(float(math.hypot(p[0] - q[0], p[1] - q[1])), 2))
    if instead is None: net.storey_laid.append(r)
    else: r['instead'] = bool(instead); net.storey_refused.append(r)


def facts(box=None):
    """Each road's facts: the carriageways (CW, with their points in ways), the mapped paths (MP), and the car parks' ways
    (`car_park_ways`: those not walked on their edge, and all of them)."""
    RO = S['ROADS']; rid = {id(r[0]): k for k, r in enumerate(RO)}
    CW, ways, MP = [], [], []
    CP, CPW = car_park_ways(S['road'], S.get('CARPARKS') or [])
    log("multi-storey car parks' drives and covered levels, not walked on their edge:", len(CP), 'ways')
    OPEN = opened_links(S['road']) - LINK_KEPT if LINK_FOOT else set()
    if LINK_KEPT: log('links kept walked as before, as footpaths beside them would cut something off:', len(LINK_KEPT))
    CARRY = carried_sidewalks(S['road']) if CARRY_SIDEWALK else {}
    LB = laid_below(S['road'], say=True) if LEVEL_BURIED else set()
    for r in S['road']:
        g, c, link, br, tn, ly, name, ln, ow, svc, ref, sw_, hw, ms, tl, x, pt = r[:17]
        if box is not None and not box.intersects(g): continue
        oid, t = pt; co = shapely.get_coordinates(g)
        if len(co) < 2: continue
        k = rid.get(id(g)); deck = k is not None and ('r', k) in S['PROF']
        lit = t.get('lit', 'no') not in ('no', 'disused'); tn = bool(tn) or (not br and oid in LB); br = bool(br) or deck
        if c <= 6:
            if svc in ('driveway', 'parking_aisle', 'drive-through', 'emergency_access') or t.get('area') == 'yes': continue
            bike, foot = t.get('bicycle'), t.get('foot')
            if hw == 'busway' and not yes(bike): continue
            closed = t.get('access') in ('no', 'private') or t.get('vehicle') in ('no', 'private')
            dr = drive(ow, x, hw); dirs = set()
            if yes(bike) or (bike not in NO and not closed and c != 0):
                cyc = [t.get('cycleway' + s) or '' for s in ('', ':left', ':right', ':both')]
                dirs = {1, -1} if dr == 0 or t.get('oneway:bicycle') == 'no' or any(v.startswith('opposite') for v in cyc) else {dr}
            casing = c in (2, 3, 4, 5) and (not link or oid in OPEN)
            fs = CARRY.get(oid) or {s: side_tags(t, s) for s in ('left', 'right')}
            walkable = c >= 2 and foot not in NO and not (closed and not yes(foot)) and not buried(t) and oid not in CP
            we = {s: walkable and (fs[s] == 'no' or (fs[s] is None and (c == 6 or (yes(foot) and not casing)))) for s in ('left', 'right')}
            other = {'left': 'right', 'right': 'left'}
            one = {s for s in ('left', 'right') if ONE_SIDED and we[s] and fs[s] == 'no'
                   and (fs[other[s]] in ('yes', 'separate') or (fs[other[s]] is None and casing))}
            w = RO[k][3] if k is not None else width_of(c, link, hw, ln, ow, svc, x)
            was = {s: walkable and fs[s] is None and (c == 6 or yes(foot)) for s in ('left', 'right')} if oid in OPEN else None
            CW.append(dict(oid=oid, c=c, link=link, deck=deck, k=k, tn=tn, br=br, w=w, drive=dr, dirs=dirs, hw=hw, t=t, foot=fs,
                           casing=casing, walkedge=we, sw=cum(co), lit=lit, name=name, was=was, one=one))
            ways.append(co)
        else:
            walk, ride = access(hw, t)
            if hw == 'steps': ride = False
            if not (walk or ride): continue
            kind = mapped_kind(hw, t, walk, ride)
            wd = width_tag(t.get('width', '')) or width_tag(t.get('est_width', ''))
            if not wd or not 0.3 <= wd <= 60: wd = PATH_W.get(hw, 1.8)
            ow1 = t.get('oneway:bicycle') or t.get('oneway', '')
            one = 1 if ride and ow1 in ('yes', '1', 'true') else -1 if ride and ow1 == '-1' else 0
            MP.append(dict(oid=oid, c=c, hw=hw, t=t, kind=kind, walk=walk, ride=ride, oneway=one != 0, width=wd, lit=lit,
                           sealed=sealed(t, kind != 'track'), br=br, tn=tn, deck=deck, k=k, co=co[::-1] if one == -1 else co))
    widen_malls(ways, MP)
    plaza_room(ways, MP)
    if TRACK_CLEAR: clear_tracks(MP, ways)
    return CW, ways, MP, (CP, CPW)


def opened_links(road):
    """The links (classes 2 to 5, `_link` ways) with no sidewalk tag that a street, lane or pedestrian way (classes 2 to 7, not
    a link) meets between their ends: {OSM id}. With LINK_FOOT, `facts` lays footpaths beside them as beside a street."""
    at = set()
    for r in road:
        if not r[2] and 2 <= r[1] <= 7: at.update(vk(*p) for p in shapely.get_coordinates(r[0]))
    out, km = set(), 0.0
    for r in road:
        if not r[2] or not 2 <= r[1] <= 5 or any(k in r[16][1] for k in SIDEWALK_KEYS): continue
        co = shapely.get_coordinates(r[0])
        if any(vk(*p) in at for p in co[1:-1]): out.add(r[16][0]); km += r[0].length / 1000
    log('links a street meets between their ends, given footpaths:', len(out), 'ways,', round(km, 1), 'km')
    return out


def carried_sidewalks(road):
    """For each piece of a named street (classes 2 to 5, not a link) with no sidewalk tag, the `no` and `separate` of the
    nearest piece of the same name and class with a sidewalk tag, along the street through untagged pieces within
    CARRY_REACH of it, left and right swapped where it runs the other way: {OSM id: {'left': v, 'right': v}}, v 'no',
    'separate' or None. With CARRY_SIDEWALK, `facts` reads these in place of the piece's own (absent) tags."""
    ends = collections.defaultdict(list); sel = {}
    for q, r in enumerate(road):
        if r[2] or not 2 <= r[1] <= 5 or not r[6]: continue
        co = shapely.get_coordinates(r[0])
        if len(co) < 2: continue
        sel[q] = co; ends[vk(*co[0])].append((q, 0)); ends[vk(*co[-1])].append((q, -1))
    def tagged(q): return any(k in road[q][16][1] for k in SIDEWALK_KEYS)
    out, km = {}, collections.Counter()
    for u, co in sel.items():
        if tagged(u): continue
        name, c = road[u][6], road[u][1]
        # outward from each end along pieces of the same name and class: (metres, piece, end we arrive at, flipped)
        seen = {u}; front = [(0.0, u, e, False) for e in (0, -1)]; best = None
        while front:
            front.sort(key=lambda f: f[0]); d, q, e, flip = front.pop(0)
            if best is not None and d >= best[0]: break
            le = e if q == u else -1 if e == 0 else 0   # the end of q we leave by: u's own, or the far end of one we came into
            for n, en in ends[vk(*sel[q][le])]:
                if n in seen or road[n][6] != name or road[n][1] != c: continue
                # n runs the same way as q when it starts where q ends, or ends where q starts
                fl = flip ^ ((en == 0) == (le == 0))
                seen.add(n)
                if tagged(n):
                    if best is None or d < best[0]: best = (d, n, fl)
                elif d + road[n][0].length <= CARRY_REACH: front.append((d + road[n][0].length, n, en, fl))
        if best is None: continue
        t = road[best[1]][16][1]; v = {s: side_tags(t, s) for s in ('left', 'right')}
        if best[2]: v = {'left': v['right'], 'right': v['left']}
        v = {s: x if x in (('separate',) if CARRY_NARROW else ('no', 'separate')) else None for s, x in v.items()}
        if any(v.values()): out[road[u][16][0]] = (u, v)
    if CARRY_NARROW:   # only where a mapped path runs beside
        cand = [(u, sd) for u, v in out.values() for sd, x in v.items() if x]
        ok = beside_sides(road, cand); n0 = len(cand)
        out = {oid: (u, {sd: x if (u, sd) in ok else None for sd, x in v.items()}) for oid, (u, v) in out.items()}
        out = {oid: uv for oid, uv in out.items() if any(uv[1].values())}
        log('sides given separate with a mapped path beside them:', len(ok), 'of', n0)
    for oid, (u, v) in out.items(): km['+'.join(f'{s} {x}' for s, x in v.items() if x)] += road[u][0].length / 1000
    log('untagged pieces of streets given the no or separate of the next tagged piece:', len(out), 'ways,',
        {k: round(x, 1) for k, x in km.most_common()}, 'km')
    return {oid: v for oid, (u, v) in out.items()}


def beside_sides(road, cand):
    """Of cand, [(index in road, 'left' or 'right')], those along which a mapped walking path (not a crossing or steps) runs
    beside the way, as `footway_beside` finds one: from COVER_BAND[0] inside its edge to COVER_BAND[1] beyond, within
    COVER_ANGLE of its direction, at BESIDE_SHARE or more of the points BESIDE_STEP apart along it. -> {(index, side)}"""
    if not cand: return set()
    RO = S['ROADS']; rid = {id(r[0]): k for k, r in enumerate(RO)}
    segs, sdir = [], []
    for r in road:
        if r[1] < 7 or r[12] == 'steps' or r[16][1].get('footway') == 'crossing' or not access(r[12], r[16][1])[0]: continue
        c = shapely.get_coordinates(r[0])
        if len(c) < 2: continue
        d = np.diff(c, axis=0); ln = np.maximum(np.hypot(*d.T), 1e-9)
        segs.append(shapely.linestrings(np.stack([c[:-1], c[1:]], 1))); sdir.append(d / ln[:, None])
    if not segs: return set()
    segs, sdir = np.concatenate(segs), np.concatenate(sdir)
    probes, own, n = [], [], []
    for j, (u, sd) in enumerate(cand):
        r = road[u]; c = shapely.get_coordinates(r[0]); s = cum(c)
        ss = np.arange(BESIDE_STEP / 2, s[-1], BESIDE_STEP) if s[-1] > BESIDE_STEP else np.array([s[-1] / 2])
        q = np.clip(np.searchsorted(s, ss, 'right') - 1, 0, len(c) - 2)
        p = at(c, s, ss); dv = c[q + 1] - c[q]; dv = dv / np.maximum(np.hypot(*dv.T), 1e-9)[:, None]; nm = np.column_stack([-dv[:, 1], dv[:, 0]])
        k = rid.get(id(r[0])); h = (RO[k][3] if k is not None else width_of(r[1], r[2], r[12], r[7], r[8], r[9], r[15])) / 2
        sg = 1 if sd == 'left' else -1
        a = p + nm * sg * max(h + COVER_BAND[0], COVER_MID); b = p + nm * sg * (h + COVER_BAND[1])
        probes.append(shapely.linestrings(np.stack([a, b], 1))); own.append(np.column_stack([np.full(len(ss), j), np.arange(len(ss)), dv])); n.append(len(ss))
    probes = np.concatenate(probes); own = np.concatenate(own)
    pi, si = STRtree(segs).query(probes, predicate='intersects')
    ok = np.abs((own[pi, 2:4] * sdir[si]).sum(1)) > COVER_ANGLE
    hit = collections.Counter(int(j) for j, _ in {(int(own[k, 0]), int(own[k, 1])) for k in pi[ok]})
    return {cand[j] for j, m in hit.items() if m >= BESIDE_SHARE * n[j]}


MALL_STEP = 2.0      # metres between the cross-sections of a pedestrian street's area
MALL_TAPER = 10.0    # over which a pedestrian street's link leaves the middle of its area for a carriageway it meets
MALL_REACH = 150.0   # the farthest a cross-section looks for the area's edge, each way
MALL_MOVE = 10.0     # a way farther than this from the middle of its area (the median of its cross-sections) keeps its place
MALL_EVERY = 10.0    # metres between the points a pedestrian way laid down the middle of its area is given
MALL_SMOOTH = 11     # cross-sections in the running median, and then the running mean, of the way's offsets to the middle
WIDTH_MAX = 63.75    # the widest a link can say it is (the d byte's quarter metres)
MALL_REPORT = collections.Counter()


def widen_malls(ways, MP):
    """A pedestrian street or square that OpenStreetMap maps as an area as well as a way: the way's link takes the area's width
    across it and, where it has the area to itself, runs down the middle of it. Every MALL_STEP metres a cross-section of the
    area is drawn square to the way, except where the area reaches farther across the way than along it (there the way
    crosses the area). Where another mapped line (a path, a street, or the way itself coming back) crosses a cross-section,
    the way's share of it ends halfway to that line. A way whose cross-sections mostly reach the area's edges on both sides
    has the area to itself and, unless it lies more than MALL_MOVE metres from their middles, runs through them (smoothed
    over MALL_SMOOTH cross-sections, never moving more than MALL_MOVE, and given a point every MALL_EVERY metres to follow
    them by); a mapped path that shares one of its points moves with it. A way that shares its area with other mapped lines
    (a square crossed by several paths, a street with its footpaths mapped inside it), or lies far from its middle, keeps
    its place. Either way the link's width is twice the nearer side of its share, measured from where the link lies (the
    median of its cross-sections, at most WIDTH_MAX): the whole cross-section for a link down the middle. A way with no
    area, mostly outside its area or mostly crossing it keeps its place and its width (its tag, else PATH_W's). Counted in
    MALL_REPORT."""
    def share(LO, HI, at):   # twice the nearer side of a way's share of its cross-sections, from where its link lies, as a width
        k = ~np.isnan(LO); at = np.broadcast_to(at, LO.shape)[k]
        return round(min(float(np.median(np.maximum(2 * np.minimum(HI[k] - at, at - LO[k]), 0))), WIDTH_MAX), 2)
    rep = MALL_REPORT; rep.clear()
    plazas = [g for g, c in S['AREAS'] if c == 'plaza']
    peds = [m for m in MP if m['hw'] == 'pedestrian']
    if not peds: return
    tree = STRtree(plazas) if plazas else None
    lines = [shapely.linestrings(co) for co in ways if len(co) >= 2] + [shapely.linestrings(m['co']) for m in MP if len(m['co']) >= 2]
    others = STRtree(lines)
    fixed = {vk(*p) for co in ways for p in co}   # points a carriageway passes through stay where they are
    plan = []
    for m in peds:
        c = m['co']; s = cum(c); km = s[-1] / 1000
        hit = tree.query(shapely.linestrings(c), predicate='intersects') if tree is not None and s[-1] >= 1 else []
        if not len(hit): rep['ways with no area, km'] += km; continue
        A = shapely.union_all([plazas[i] for i in hit])
        ss = np.arange(MALL_STEP / 2, s[-1], MALL_STEP); P = at(c, s, ss)
        q = np.clip(np.searchsorted(s, ss, 'right') - 1, 0, len(c) - 2); u = c[q + 1] - c[q]
        u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]; n = np.column_stack([-u[:, 1], u[:, 0]])
        inside = shapely.contains_xy(A, P[:, 0], P[:, 1])
        if not len(ss) or inside.mean() < 0.5: rep['ways mostly outside their area, km'] += km; continue
        d, LO, HI, along, alone = np.zeros(len(ss)), np.full(len(ss), np.nan), np.full(len(ss), np.nan), 0, 0
        for j in np.flatnonzero(inside):
            across = chord(A, P[j], n[j])
            if across is None: continue
            e = shapely.get_coordinates(across); lo, hi = sorted(float((x - P[j]) @ n[j]) for x in (e[0], e[-1]))
            ahead = chord(A, P[j], u[j])   # where the area reaches farther across the way than along it, the way crosses it here
            if ahead is None or hi - lo > ahead.length: continue
            along += 1
            lo, hi, edge = halfway(across, P[j], n[j], lo, hi, others, lines)   # halfway to each line that crosses it
            LO[j], HI[j], d[j] = lo, hi, (lo + hi) / 2; alone += edge[0] and edge[1]
        if along < 0.5 * inside.sum(): rep['ways that mostly cross their area, km'] += km; continue
        k = ~np.isnan(LO)
        if alone < 0.5 * along or np.median(np.abs(d[k])) > MALL_MOVE:
            # it shares its area with other mapped lines, or follows something (a building's edge, a line across a square) far
            # from its middle: it keeps its place, and its share either side of it
            m['width'] = share(LO, HI, 0)
            rep['ways sharing their area with other lines, kept in place, km' if alone < 0.5 * along else
                f'ways more than {MALL_MOVE:g} m from the middle of their area, kept in place, km'] += km; continue
        # smoothed (a running median, so that a corner of the area does not pull the line aside, then a running mean), and
        # never more than MALL_MOVE metres
        h = MALL_SMOOTH // 2; pad = np.pad(d, h, mode='edge'); d = np.median(np.stack([pad[i:i + len(d)] for i in range(2 * h + 1)]), axis=0)
        pad = np.pad(d, h, mode='edge'); d = np.clip(np.mean(np.stack([pad[i:i + len(d)] for i in range(2 * h + 1)]), axis=0), -MALL_MOVE, MALL_MOVE)
        plan.append((m, d, ss, LO, HI))
        rep['ways laid down the middle of their area, km'] += km
    # each way to the middle, by the offset where it lies along, tapering to nothing over MALL_TAPER metres where it meets a
    # carriageway or a pedestrian way that keeps its place; given a point every MALL_EVERY metres and at each taper's end, so
    # that it follows the middle between its own points. A point two ways move goes to the mean of where they would put it.
    laid = {id(p[0]) for p in plan}
    keep = fixed | {vk(*p) for m in peds if id(m) not in laid for p in m['co']}
    want, lay = collections.defaultdict(list), []
    for m, d, ss, LO, HI in plan:
        c = m['co']; s = cum(c); L = s[-1]
        fs = np.array([s[i] for i, p in enumerate(c) if vk(*p) in keep])
        t = np.concatenate([np.arange(MALL_EVERY, L, MALL_EVERY), fs - MALL_TAPER, fs + MALL_TAPER])
        t = np.unique(t[(t > 0.5) & (t < L - 0.5)])
        t = t[np.min(np.abs(t[:, None] - s[None]), axis=1) > 0.5] if len(t) else t   # not on top of one of its own points
        def dv(x):
            v = np.interp(x, ss, d) if len(ss) > 1 else np.zeros(len(x))
            return v * np.clip(np.min(np.abs(x[:, None] - fs[None]), axis=1) / MALL_TAPER, 0, 1) if len(fs) else v
        seg = np.diff(c, axis=0); seg = seg / np.maximum(np.hypot(*seg.T), 1e-9)[:, None]
        tv = np.vstack([seg[:1], seg[:-1] + seg[1:], seg[-1:]]); tv = tv / np.maximum(np.hypot(*tv.T), 1e-9)[:, None]
        nv = np.column_stack([-tv[:, 1], tv[:, 0]]); dvs = dv(s)
        for i, p in enumerate(c):
            if vk(*p) not in keep and abs(dvs[i]) > 0.05: want[vk(*p)].append(p + dvs[i] * nv[i])
        q = np.clip(np.searchsorted(s, t, 'right') - 1, 0, len(c) - 2); n = np.column_stack([-seg[q, 1], seg[q, 0]])
        lay.append((m, s, nv, t, at(c, s, t) + dv(t)[:, None] * n, dv(t)))
    moved = {k: np.mean(v, axis=0) for k, v in want.items()}
    for (m, s, nv, t, new, dt), (_, d, ss, LO, HI) in zip(lay, plan):
        c = m['co']
        off = np.array([(moved[vk(*p)] - p) @ nv[i] if vk(*p) in moved else 0.0 for i, p in enumerate(c)])
        order = np.argsort(np.concatenate([s, t]), kind='stable')
        m['co'] = np.vstack([c, new])[order]   # its own points move below, with the other paths that share them
        so = np.concatenate([s, t])[order]; oo = np.concatenate([off, dt])[order]
        m['width'] = share(LO, HI, np.interp(ss, so, oo))   # the width, from where the link now lies
        rep['largest move from the way, m'] = max(rep['largest move from the way, m'], round(float(np.abs(oo).max()), 1))
    for m in MP:   # every mapped path that shares a moved point moves with it
        if any(vk(*p) in moved for p in m['co']):
            m['co'] = np.array([moved.get(vk(*p), p) for p in m['co']], float)
    rep['points moved'] = len(moved)
    log('pedestrian streets and squares', {k: round(float(v), 1) for k, v in rep.items()})


def chord(A, p, v):
    """The piece of area A through point p along direction v (at most MALL_REACH metres each way), or None."""
    ch = shapely.intersection(A, shapely.linestrings([p - MALL_REACH * v, p + MALL_REACH * v]))
    parts = [g for g in shapely.get_parts(ch) if g.geom_type == 'LineString' and shapely.distance(g, shapely.Point(p)) < 1e-6]
    return parts[0] if parts else None


def halfway(across, p, n, lo, hi, others, lines):
    """A way's share of a cross-section `across` of its area, through its point p square to it (n): from lo to hi along n,
    ending halfway to each line (lines, in the tree others) that crosses it. -> (lo, hi, [whether each side reached the
    area's edge])."""
    edge = [True, True]
    for k in others.query(across, predicate='intersects'):
        for g in shapely.get_parts(shapely.intersection(lines[k], across)):
            if g.geom_type != 'Point': continue   # a line along the cross-section itself
            tk = float((shapely.get_coordinates(g)[0] - p) @ n)
            if tk < -0.5 and tk / 2 > lo: lo = tk / 2; edge[0] = False
            elif tk > 0.5 and tk / 2 < hi: hi = tk / 2; edge[1] = False
    return lo, hi, edge


PLAZA_MAX = 20.0     # metres: the most room a footway or path across a plaza is given (the drawing spreads its walkers over 0.7 of it)
PLAZA_KINDS = ('path', 'footpath', 'shared', 'track')   # the mapped links people walk that take a plaza's room (not steps, crossings or malls)
PLAZA_NEAR = 3.0     # metres: a link takes the room measured at the cross-section nearest its middle, if one lies this near
PLAZA_ROOF = 0.5     # a building covering more of a plaza than this stands under it or over it (a terrace on a podium, a mall
                     # indoors): the plaza keeps its room
PLAZA_REPORT = collections.Counter()


TRACK_KINDS = ('tram', 'light_rail')
TRACK_REACH = 10.0     # metres: the tracks running with a way within this of a point of it make the swept path there
TRACK_SERVED = 3.0     # a side of a mall whose next mapped walking line runs this near the swept path is walked on that line
TRACK_RUNG = 50.0      # a mall's two sides are joined across its tracks at every point it shares with another way, at its ends,
                       # and at least this often
TRACK_REPORT = {}


def ground_layer(ly): return str(ly).strip() in ('0', '', 'None')   # S['RAIL']'s layer is the tag's text, '0' on the ground


def _ll(p):
    import geo as G_
    lo, la = G_.inv(float(p[0]), float(p[1])); return (round(float(la), 6), round(float(lo), 6))


def clear_tracks(MP, ways):
    """TRACK_CLEAR: no mapped walking way on the ground lies in a tram's or light rail's swept path (TRACK_HALF either side of
    a track running within RAIL_ALONG_DEG of it, at the tracks' layer 0, or between two such tracks each within TRACK_BETWEEN
    of it, but on a platform) for TRACK_ALONG metres or more. A pedestrian street
    (kind mall) is walked there on its two sides instead: on each, the stretch outside the swept path up to the mall's area's
    edge (the plaza widen_malls reads; without one, its width, at least 1 m) or to the next mapped walking line running with
    it, whichever is nearer, is a link down the middle of it as wide; where that line runs within TRACK_SERVED of the swept
    path the side is walked on it, and no link is laid. The two sides are joined across the tracks (rungs, the mall's, not
    mapped) at each point the mall shares with another way, at the stretch's ends and at least every TRACK_RUNG metres, the
    rung passing through the mall's own point so what met the mall there meets the rung. Any other walking way (not a
    crossing or steps) is moved out of the swept path to the side it lies on, a step back to each point it shares with
    another way laid from where it stood. Changes MP in place. Counted in TRACK_REPORT."""
    rep = TRACK_REPORT; rep.clear(); rep.update(malls=[], moved=[], stats=collections.Counter())
    TR = [g for g, k, ly in S.get('RAIL', ()) if k in TRACK_KINDS and ground_layer(ly)]
    if not TR: return
    TRT = STRtree(TR); cosd = math.cos(math.radians(RAIL_ALONG_DEG))
    plazas = [g for g, c in S['AREAS'] if c == 'plaza']; PT = STRtree(plazas) if plazas else None
    shared = collections.Counter()
    for co in ways: shared.update({vk(*p) for p in co})
    for m in MP: shared.update({vk(*p) for p in m['co']})
    walkers = [mi for mi, m in enumerate(MP) if m['walk'] and not m['tn'] and not m['deck'] and m['kind'] not in ('crossing', 'steps')]
    WG = [shapely.linestrings(MP[mi]['co']) for mi in walkers]; WT = STRtree(WG) if WG else None
    hit = set(TRT.query(np.asarray(WG, dtype=object), predicate='dwithin', distance=max(TRACK_HALF, TRACK_BETWEEN))[0].tolist()) if WG else set()
    inserts = collections.defaultdict(list)   # MP index -> [(distance along, point)] a rung ends on (a side walked on that line)
    new = []
    for wj in sorted(hit):
        mi = walkers[wj]; m = MP[mi]
        if m['br']: continue
        co = np.asarray(m['co'], float); s = cum(co)
        if s[-1] < TRACK_ALONG: continue
        ss = np.unique(np.concatenate([np.arange(0, s[-1], 1.0), s])); P = at(co, s, ss)
        q = np.clip(np.searchsorted(s, ss, 'right') - 1, 0, len(co) - 2)
        u = co[q + 1] - co[q]; u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]; n = np.column_stack([-u[:, 1], u[:, 0]])
        pts = shapely.points(P)
        pi, ti = TRT.query(pts, predicate='dwithin', distance=TRACK_REACH)
        if not len(pi): continue
        dl = shapely.line_locate_point(np.asarray(TR, dtype=object)[ti], pts[pi])
        G = np.asarray(TR, dtype=object)[ti]
        a_ = shapely.get_coordinates(shapely.line_interpolate_point(G, np.maximum(dl - 1, 0)))
        b_ = shapely.get_coordinates(shapely.line_interpolate_point(G, dl + 1))
        nq = shapely.get_coordinates(shapely.line_interpolate_point(G, dl))
        v = b_ - a_; v = v / np.maximum(np.hypot(*v.T), 1e-9)[:, None]
        par = np.abs((v * u[pi]).sum(1)) >= cosd
        off = ((nq - P[pi]) * n[pi]).sum(1); dist = np.hypot(*(nq - P[pi]).T)
        pi, off, dist = pi[par], off[par], dist[par]
        if not len(pi): continue
        zlo = np.full(len(ss), np.inf); zhi = np.full(len(ss), -np.inf)
        np.minimum.at(zlo, pi, off - TRACK_HALF); np.maximum.at(zhi, pi, off + TRACK_HALF)
        inz = np.zeros(len(ss), bool); inz[pi[dist < TRACK_HALF]] = True
        if not (m['t'].get('railway') == 'platform' or m['t'].get('public_transport') == 'platform'):   # TRACK_BETWEEN
            nb = dist < TRACK_BETWEEN; blo = np.full(len(ss), np.inf); bhi = np.full(len(ss), -np.inf)
            np.minimum.at(blo, pi[nb], off[nb]); np.maximum.at(bhi, pi[nb], off[nb])
            inz |= (blo < 0) & (bhi > 0)
        runs = []; k = 0
        while k < len(ss):
            if not inz[k]: k += 1; continue
            e = k
            while e + 1 < len(ss) and inz[e + 1]: e += 1
            if ss[e] - ss[k] >= TRACK_ALONG: runs.append((k, e))
            k = e + 1
        if not runs: continue
        T = lambda i: (float(P[i, 0]), float(P[i, 1]))
        pieces = []; prev = 0
        def piece(i0, i1):   # the way's own line from sample i0 to sample i1, its vertices between
            if ss[i1] - ss[i0] < 0.05: return
            mid = [tuple(map(float, c)) for c, d in zip(co, s) if ss[i0] < d < ss[i1]]
            pieces.append(dict(m, co=np.array([T(i0)] + mid + [T(i1)])))
        if m['kind'] == 'mall':
            A = None
            if PT is not None:
                h = PT.query(shapely.linestrings(co), predicate='intersects')
                if len(h): A = shapely.union_all([plazas[i] for i in h])
            info = dict(oid=m['oid'], m=0.0, laid={1: 0.0, -1: 0.0}, served={1: 0.0, -1: 0.0}, width={1: [], -1: []}, rungs=0, area=A is not None)
            for k0, k1 in runs:
                piece(prev, k0); prev = k1
                idx = np.arange(k0, k1 + 1); info['m'] += float(ss[k1] - ss[k0])
                side = {}
                for sg in (1, -1):
                    edge = zhi[idx] if sg == 1 else -zlo[idx]          # the swept path's edge, out from the mall's line, that side
                    far = np.full(len(idx), np.nan); nxt = np.full(len(idx), np.inf); nxt_at = [None] * len(idx)
                    segs = shapely.linestrings(np.stack([P[idx] + n[idx] * (sg * edge)[:, None], P[idx] + n[idx] * (sg * (edge + 40.0))[:, None]], 1))
                    if A is not None:
                        for j, g_ in enumerate(shapely.intersection(segs, A)):
                            cc = shapely.get_coordinates(g_)
                            if len(cc): far[j] = float(np.max(((cc - P[idx[j]]) @ n[idx[j]]) * sg))
                    for j, oj in zip(*WT.query(segs, predicate='intersects')):
                        omi = walkers[oj]
                        if omi == mi: continue
                        oc = np.asarray(MP[omi]['co'], float); og = WG[oj]
                        x = shapely.get_coordinates(shapely.intersection(segs[j], og))
                        if not len(x): continue
                        dd = float(shapely.line_locate_point(og, shapely.points(x[0])))
                        a2 = shapely.get_coordinates(shapely.line_interpolate_point(og, max(dd - 1, 0)))[0]
                        b2 = shapely.get_coordinates(shapely.line_interpolate_point(og, dd + 1))[0]; w2 = b2 - a2
                        if abs(float(w2 @ u[idx[j]])) < cosd * max(float(np.hypot(*w2)), 1e-9): continue
                        o = float((x[0] - P[idx[j]]) @ n[idx[j]]) * sg
                        if o < nxt[j]: nxt[j] = o; nxt_at[j] = (omi, dd, (float(x[0, 0]), float(x[0, 1])))
                    room_edge = np.where(np.isfinite(far), far, np.maximum(m['width'] / 2, edge + 1.0))
                    room_edge = np.minimum(room_edge, nxt)
                    served = nxt - edge <= TRACK_SERVED
                    wd = np.maximum(room_edge - edge, 1.0)
                    mid = edge + wd / 2
                    if len(mid) >= 5:   # smoothed over five samples
                        mid = np.convolve(np.pad(mid, 2, mode='edge'), np.ones(5) / 5, mode='valid')
                    side[sg] = dict(served=served, wd=wd, pt=P[idx] + n[idx] * (sg * mid)[:, None], nxt_at=nxt_at)
                    st = np.diff(ss[idx]); info['served'][sg] += float(st[served[1:]].sum()); info['laid'][sg] += float(st[~served[1:]].sum())
                # each side's laid stretches; rungs where the mall meets another way, at the ends, every TRACK_RUNG metres
                rung = {0, len(idx) - 1} | {j for j in range(len(idx)) if shared[vk(*P[idx[j]])] >= 2}
                last = -1e9
                for j in range(len(idx)):
                    if j in rung: last = ss[idx[j]]
                    elif ss[idx[j]] - last >= TRACK_RUNG: rung.add(j); last = ss[idx[j]]
                for sg in (1, -1):
                    sd = side[sg]; j = 0
                    while j < len(idx):
                        if sd['served'][j]: j += 1; continue
                        e = j
                        while e + 1 < len(idx) and not sd['served'][e + 1]: e += 1
                        if e > j:
                            cc = np.array([tuple(map(float, c)) for c in sd['pt'][j:e + 1]])
                            w_ = round(float(np.median(sd['wd'][j:e + 1])), 2); info['width'][sg].append((round(float(ss[idx[e]] - ss[idx[j]]), 1), w_))
                            new.append(dict(m, co=cc, width=min(w_, WIDTH_MAX), _room=None, _track='side'))
                            rung |= {j, e}
                        j = e + 1
                for j in sorted(rung):
                    ends = []
                    for sg in (1, -1):
                        sd = side[sg]
                        if not sd['served'][j]: ends.append((sg, tuple(map(float, sd['pt'][j]))))
                        elif sd['nxt_at'][j] is not None:
                            omi, dd, xp = sd['nxt_at'][j]; inserts[omi].append((dd, xp)); ends.append((sg, xp))
                    if not ends: continue
                    cc = [e_[1] for e_ in ends if e_[0] == 1] + [T(idx[j])] + [e_[1] for e_ in ends if e_[0] == -1]
                    if len(cc) >= 2:
                        new.append(dict(m, co=np.array(cc), width=round(2 * TRACK_HALF, 2), _room=None, _track='rung', _mapped=0)); info['rungs'] += 1
            piece(prev, len(ss) - 1)
            info['m'] = round(info['m'], 1); info['laid'] = {k_: round(v_, 1) for k_, v_ in info['laid'].items()}
            info['served'] = {k_: round(v_, 1) for k_, v_ in info['served'].items()}
            c0 = co[len(co) // 2]; info['at'] = _ll(c0); info['name'] = m['t'].get('name')
            rep['malls'].append(info); rep['stats']['malls split'] += 1
        else:
            moved = 0.0
            for k0, k1 in runs:
                piece(prev, k0); prev = k1
                idx = np.arange(k0, k1 + 1)
                lo, hi = zlo[idx], zhi[idx]
                sgn = 1.0 if np.median(-(lo + hi) / 2) >= 0 else -1.0     # the way's side of the swept path's middle
                o = np.where(sgn > 0, np.maximum(hi + 0.3, 0.0), np.minimum(lo - 0.3, 0.0))
                o = np.where(inz[idx], o, 0.0)
                Q = P[idx] + n[idx] * o[:, None]
                cc = [T(idx[0])] + [tuple(map(float, c)) for c in Q] + [T(idx[-1])]
                new.append(dict(m, co=np.array(cc), _room=None, _track='moved')); moved += float(ss[k1] - ss[k0])
                for j in range(1, len(idx) - 1):   # a step back to each point the way shares with another, inside the run
                    if shared[vk(*P[idx[j]])] >= 2 and abs(o[j]) > 0.05:
                        new.append(dict(m, co=np.array([T(idx[j]), tuple(map(float, Q[j]))]), _room=None, _track='step', _mapped=0))
            piece(prev, len(ss) - 1)
            rep['moved'].append((m['oid'], m['kind'], round(moved, 1), _ll(co[len(co) // 2])))
            rep['stats'][f"{m['kind']}s moved out of a swept path"] += 1; rep['stats'][f"{m['kind']}s moved, m"] += round(moved, 1)
        m['_gone'] = True; new.extend(pieces)
    for omi, pts_ in inserts.items():   # a rung ends on a line: its point put into that line, so they meet there
        m = MP[omi]; co = np.asarray(m['co'], float); s = cum(co); add = sorted(pts_)
        out = []; k = 0
        for i_ in range(len(co)):
            while k < len(add) and add[k][0] < s[i_] - 1e-6:
                if not out or math.hypot(out[-1][0] - add[k][1][0], out[-1][1] - add[k][1][1]) > 1e-3: out.append(add[k][1])
                k += 1
            out.append(tuple(map(float, co[i_])))
        out += [p_[1] for p_ in add[k:]]
        m['co'] = np.array(out)
    MP[:] = [m for m in MP if not m.get('_gone')] + new
    rep['stats']['rungs'] = sum(i['rungs'] for i in rep['malls'])
    log('tram and light rail swept paths cleared (TRACK_CLEAR):', dict(rep['stats']))


def plaza_room(ways, MP):
    """A footway or path across a plaza (place=square, a pedestrian or footway area: S['AREAS'] class 'plaza') has the plaza's
    room, not the width it is mapped with: people cross a square spread out, not in file along its line. Every MALL_STEP
    metres along such a way (of PLAZA_KINDS, walked, on the ground: not on a bridge or in a tunnel) where it lies in a plaza, a
    cross-section square to it measures the plaza's clear width there: the plaza less the buildings standing in it
    (S['PLAZA_BLD'], though a building covering more than PLAZA_ROOF of the plaza leaves it whole), shared with each line
    that crosses the cross-section as a pedestrian street's is (`halfway`), so that ways side by side do not count the same
    room twice; and, as for a pedestrian street that keeps its place, twice the nearer side, the width of a band on the way's
    line. The way keeps these as '_room' (points, widths); each of its links takes the one nearest its middle, within
    PLAZA_NEAR, at most PLAZA_MAX and never less than the way's own width (`room_at`). The width keeps its meaning in the
    tiles (metres; the d byte's quarter metres). Counted in PLAZA_REPORT."""
    rep = PLAZA_REPORT; rep.clear()
    plazas = [g for g, c in S['AREAS'] if c == 'plaza']
    cand = [m for m in MP if m['walk'] and m['kind'] in PLAZA_KINDS and not (m['br'] or m['tn'] or m['deck'])]
    if not plazas or not cand: return
    bld = list(S.get('PLAZA_BLD') or [])
    if bld:
        bt, clear = STRtree(bld), []
        for p in plazas:
            on = [bld[k] for k in bt.query(p, predicate='intersects')]
            on = [b for b in on if shapely.intersection(b, p).area <= PLAZA_ROOF * p.area]
            q = shapely.difference(p, shapely.union_all(on)) if on else p
            rep['plaza taken by buildings, ha'] += (p.area - q.area) / 1e4
            if not q.is_empty: clear.append(q)
        plazas = clear
    tree = STRtree(plazas)
    lines = [shapely.linestrings(co) for co in ways if len(co) >= 2] + [shapely.linestrings(m['co']) for m in MP if len(m['co']) >= 2]
    others = STRtree(lines)
    for m in cand:
        c = m['co']; s = cum(c)
        if s[-1] < 1: continue
        hit = tree.query(shapely.linestrings(c), predicate='intersects')
        if not len(hit): continue
        A = shapely.union_all([plazas[i] for i in hit])
        ss = np.arange(MALL_STEP / 2, s[-1], MALL_STEP); P = at(c, s, ss)
        q = np.clip(np.searchsorted(s, ss, 'right') - 1, 0, len(c) - 2); u = c[q + 1] - c[q]
        u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]; n = np.column_stack([-u[:, 1], u[:, 0]])
        inside = shapely.contains_xy(A, P[:, 0], P[:, 1])
        if not inside.any(): continue
        pts, room = [], []
        for j in np.flatnonzero(inside):
            across = chord(A, P[j], n[j])
            if across is None: continue
            e = shapely.get_coordinates(across); lo, hi = sorted(float((x - P[j]) @ n[j]) for x in (e[0], e[-1]))
            lo, hi, _ = halfway(across, P[j], n[j], lo, hi, others, lines)
            pts.append(P[j]); room.append(max(2 * min(hi, -lo), 0.0))
        if not room: continue
        m['_room'] = (np.array(pts), np.array(room))
        rep['ways'] += 1; rep['km in plazas'] += MALL_STEP * len(room) / 1000
    log('footways and paths across plazas', {k: round(float(v), 1) for k, v in rep.items()})


def room_at(a, line):
    """A link's width where its way crosses a plaza (`plaza_room`): the room at the cross-section nearest the link's middle,
    within PLAZA_NEAR, at most PLAZA_MAX and never less than its own. Takes '_room' out of the link's attributes a."""
    room = a.pop('_room', None)
    if room is None: return
    pl = line[:, [0, 2]] * [1, -1]; s = cum(pl); mid = at(pl, s, np.array([s[-1] / 2]))[0]
    d = np.hypot(*(room[0] - mid).T); j = int(np.argmin(d))
    if d[j] <= PLAZA_NEAR: a['width'] = round(max(a['width'] or 0.0, min(float(room[1][j]), PLAZA_MAX)), 2)


def taper(c, p, start=True):
    """Line c with its first TAPER metres (a third of it, if shorter) replaced by a straight run from point p."""
    if not start: return taper(c[::-1], p)[::-1]
    s = cum(c); T = min(TAPER, s[-1] / 3)
    return np.vstack([np.asarray(p, float)[None], cut(c, s, T, s[-1])])


def kerb_point(C, FL, FI, CW, ci, sg, x):
    """A point on side sg of chain ci at x along it: on its footpath where it has one there, else just beyond the kerb."""
    ch = C[ci]
    if (ci, sg) in FL and any(a - 1.0 <= x <= z + 1.0 for a, z, *_ in FI[ci, sg]):
        p = at(FL[ci, sg], ch.s, x)[0]
        if np.isfinite(p).all(): return p
    q = int(np.clip(np.searchsorted(ch.s, x, 'right') - 1, 0, len(ch.P) - 2))
    u = ch.P[q + 1] - ch.P[q]; u = u / max(float(np.hypot(*u)), 1e-9)
    return at(ch.P, ch.s, x)[0] + np.array([-u[1], u[0]]) * sg * (CW[ch.wi[q]]['w'] / 2 + 1.1)


def build(box=None):
    """The network as lines with their cut points (Net), from the state S; box (a polygon in the bake's metres) for development.
    With LINK_FOOT, the links `link_guard` finds would cut something off with footpaths beside them are walked as before: the
    network is built a second time with those links kept (LINK_KEPT). With KERB_GUARD, the joins along the kerb that
    `kerb_guard` finds the carry should not have refused are kept in that second build too (KERB_KEPT), and with CORNER_GUARD
    the corners `corner_guard` finds CORNER_OWN 'mapped' should not leave out (CORNER_KEPT): its first build lays them all, as
    first build leaves them all out; a second lays them all, as CORNER_OWN on (CORNER_PROBE), with the links and joins the other
    guards keep; the guard compares the two, and the third build leaves out the rest."""
    global CORNER_PROBE
    LINK_KEPT.clear(); KERB_KEPT.clear(); CORNER_KEPT.clear()
    guard = KERB_GUARD and LOOSE_KERB == 'carry'; cguard = CORNER_GUARD and CORNER_OWN == 'mapped'
    net = build_once(box)
    if not LINK_FOOT and not guard and not cguard: return net
    kept, rep = link_guard(net) if LINK_FOOT else (set(), None)
    kk, krep = kerb_guard(net) if guard else (set(), None)
    ck, crep, cand = set(), None, 0
    if cguard:
        go, out = WalkGraph(net), net.corner_out; cand = len(out); net = None
        LINK_KEPT.update(kept); KERB_KEPT.update(kk); CORNER_PROBE = True
        try: gi = WalkGraph(build_once(box))
        finally: CORNER_PROBE = False
        ck, crep = corner_guard(gi, go, out); gi = go = None
    if kept or kk or ck or cguard:
        net = None; LINK_KEPT.update(kept); KERB_KEPT.update(kk); CORNER_KEPT.update(ck); net = build_once(box)
    if LINK_FOOT: net.report['links kept walked'] = rep; net.stats['links kept walked as before'] = len(kept)
    if guard: net.report['kerb guard'] = krep; net.stats['loose joins along a carriageway the guard keeps'] = len(kk)
    if cguard:
        net.report['corner guard'] = crep; net.stats["corners across a street's own mouth 'mapped' would leave out"] = cand
        net.stats["of them kept by the guard"] = len(ck); net.stats["of them laid in the last build, as kept"] = net.corner_kept_n
        net.stats["of them left out in the last build"] = len(net.corner_out)
    return net


def build_once(box=None):
    if 'NOWALK' in S and 'WATERX' not in S: raise SystemExit('the state has no WATERX, the bridges and culverts over water: make it again with paths.py state')
    net = Net()
    CW, ways, MP, CPS = facts(box)
    if TRACK_CLEAR: net.report['tracks'] = dict(TRACK_REPORT); net.stats.update({f'tracks: {k}': v for k, v in TRACK_REPORT.get('stats', {}).items()})
    net.opened = {f['oid'] for f in CW if f['was'] is not None}   # the links LINK_FOOT gives footpaths
    log('carriageways', len(CW), 'mapped paths', len(MP))
    net.report['motor only'] = {k: {kk: round(vv, 2) for kk, vv in v.most_common()} for k, v in motor_only(CW, ways, MP).items()}
    log('motorways the State calls motor only, closed to riders', json.dumps(net.report['motor only']))
    segs, sdir, seg_tags, seg_side = [], [], [], []
    for m in MP:   # what a mapped path beside a street is, to the street's probes
        if not m['walk'] or m['kind'] in ('crossing', 'steps'): continue
        c = m['co']; d = np.diff(c, axis=0); ln = np.maximum(np.hypot(*d.T), 1e-9)
        segs.append(shapely.linestrings(np.stack([c[:-1], c[1:]], 1))); sdir.append(d / ln[:, None])
        seg_tags += [(m['t'].get('level'), m['t'].get('layer'))] * len(d); seg_side += [m['t'].get('footway') == 'sidewalk'] * len(d)
    mapped_segs = (np.concatenate(segs), np.concatenate(sdir)) if segs else (np.zeros(0), np.zeros((0, 2)))
    net.beside, took = footway_beside(CW, ways, mapped_segs, seg_tags, S.get('BLD'), np.array(seg_side, bool))
    net.report['beside tests'] = took
    log('service ways with a mapped path beside them, their edges to be tested:', len(net.beside), 'of them under cover:', sum(net.beside.values()),
        '; not, for a path at another level:', len(took.get('a level or layer apart', ())), 'and for a building between:', len(took.get('a building between', ())))
    C, groups, on, junction, arms = streets(net, CW, ways, mapped_segs, None)
    cross_keys = {vk(*p) for m in MP if m['kind'] == 'crossing' for p in m['co']}
    cw_of_k = {f['k']: i for i, f in enumerate(CW) if f['k'] is not None}
    JX = {cw_of_k[k]: v for k, v in (S['crossings'] or {}).items() if k in cw_of_k}
    FI, RI, FL, RL, jx, corners = lay_streets(net, C, groups, on, junction, arms, CW, ways, cross_keys, JX, S['CROSS_DIR'])
    WG = [shapely.linestrings(w) for w in ways]
    def wpos(wi, ch, x):   # where a point of a chain is along its way, in whole metres: with the way's id, a stretch's place
        return int(round(float(shapely.line_locate_point(WG[wi], shapely.points(at(ch.P, ch.s, x)[0])))))
    log('streets laid:', len(jx), 'crossings from the junction step,', sum(1 for c in corners if c[0] == 'x'), 'implied,',
        sum(1 for c in corners if c[0] == 'c'), 'corners joined across a gap')

    # footpaths beside streets
    for (ci, sg), ivs in FI.items():
        ch = C[ci]
        for a, z, v, pa, pb in ivs:
            if z - a < 1.0: continue
            wi, d, width, mapped, wside = v; f = CW[wi]
            c = cut(FL[ci, sg], ch.s, a, z, pa, pb)
            if not np.isfinite(c).all(): continue
            net.add(c, attrs('footpath', True, False, mapped, width=width, lit=f['lit'], bridge=f['br'], tunnel=f['tn'],
                             beside={'class': f['c'], 'side': wside}), zmode(f, -0.06), ('f', f['oid'], 1 if wside == 'left' else 2, wpos(wi, ch, a)))
    # riding on the carriageway, each side in the direction its traffic runs
    RLI = collections.defaultdict(list); WAS = {}
    for (ci, sg), ivs in RI.items():
        ch = C[ci]
        for a, z, v in ivs:
            wi, d, kind, walk, wside = v; f = CW[wi]
            c = cut(RL[ci, sg], ch.s, a, z)
            if not np.isfinite(c).all(): continue
            if a <= 1e-6: c = taper(c, ch.P[0], True)
            if z >= ch.L - 1e-6: c = taper(c, ch.P[-1], False)
            if sg < 0: c = c[::-1]
            wd = width_tag(f['t'].get('cycleway:width', '')) if kind != 'street' else None
            li = net.add(c, attrs(kind, walk, True, 1 if kind in ('lane', 'cycleway') else 2, oneway=True, lit=f['lit'], bridge=f['br'],
                                  tunnel=f['tn'], width=wd or (1.5 if kind == 'lane' else 2.0 if kind == 'cycleway' else None),
                                  beside=None if kind == 'cycleway' else {'class': f['c'], 'side': wside}, _beside={'class': f['c'], 'side': wside}),
                         zmode(f, 0.05), ('r', f['oid'], 3 if sg * d > 0 else 4, wpos(wi, ch, a)))
            if li is not None: RLI[ci, sg].append((a, z, li, walk))
            if li is not None and f['was'] and f['was'][wside] and not walk:   # walked before LINK_FOOT gave the link footpaths
                WAS[li] = f['oid']; net.was_walked[f['oid']].append((shapely.linestrings(c), level(net.lines[li])))
    # crossings: the junction step's, and the implied ones at the junctions' arms
    for ci, x, kind in jx:
        ch = C[ci]; q = int(np.clip(np.searchsorted(ch.s, x, 'right') - 1, 0, len(ch.P) - 2)); f = CW[ch.wi[q]]
        if f['deck'] or f['tn']: continue
        net.add([kerb_point(C, FL, FI, CW, ci, 1, x), kerb_point(C, FL, FI, CW, ci, -1, x)],
                attrs('crossing', True, False, 1, crossing=kind, lit=f['lit'], width=3.0), ('g',), ('j', f['oid'], 5, wpos(ch.wi[q], ch, x)))
    for cn in corners:
        if cn[0] == 'x':
            grp = cn[1]; a1, an = grp[0], grp[-1]; w1 = C[a1['ci']].wi[0 if a1['e'] == 0 else -1]; f = CW[w1]
            p1 = kerb_point(C, FL, FI, CW, a1['ci'], a1['right'], a1['sc']); p2 = kerb_point(C, FL, FI, CW, an['ci'], an['left'], an['sc'])
            net.add([p1, p2], attrs('crossing', True, False, 0, crossing='unmarked', lit=f['lit'], width=3.0), ('g',), ('x', f['oid'], 6, wpos(w1, C[a1['ci']], a1['sc'])))
        else:
            _, a, ia, b, ib, key = cn; ca, cb = C[a['ci']], C[b['ci']]
            ends = []
            for arm, iv, sd in ((a, ia, a['left']), (b, ib, b['right'])):
                ch = C[arm['ci']]
                if arm['e'] == 0: ends.append(np.asarray(iv[3]) if iv[3] is not None else at(FL[arm['ci'], sd], ch.s, iv[0])[0])
                else: ends.append(np.asarray(iv[4]) if iv[4] is not None else at(FL[arm['ci'], sd], ch.s, iv[1])[0])
            f = CW[ca.wi[0 if a['e'] == 0 else -1]]
            li = net.add(ends, attrs('footpath', True, False, 0, width=ia[2][2], lit=f['lit'], beside={'class': f['c'], 'side': ia[2][4]}),
                         ('g',), ('c', f['oid'], 7, vk(*ends[0])))
            if key is not None and li is not None: net.corner_cand.append((li, key))
    # mapped paths
    sign = {vk(x, y): tg for x, y, hw, tg in S['sign'] if hw in ('crossing', 'traffic_signals')}
    MLI = {}; net.mp_storey = [storey_of(m['hw'], m['t']) for m in MP]
    for mi, m in enumerate(MP):
        cr = None
        if m['kind'] == 'crossing':
            cr = crossing_kind(m['t'], next((sign[vk(*p)] for p in m['co'] if vk(*p) in sign), None))
        MLI[mi] = net.add(m['co'], attrs(m['kind'], m['walk'], m['ride'], m.get('_mapped', 2), oneway=m['oneway'], width=m['width'], lit=m['lit'],
                                         sealed=m['sealed'], bridge=m['br'], tunnel=m['tn'], crossing=cr, _room=m.get('_room'), _surface=feat_surface(m['t'])),
                          zmode(m, 0.05), ('w', m['oid'], 0, 0), way=mi)
    # mapped paths meet where OpenStreetMap joins them: each is cut at every vertex it shares with another, or with the end of
    # a street's chain (where that street's riding links meet)
    cnt = collections.Counter()
    for mi, m in enumerate(MP):
        if MLI.get(mi) is not None: cnt.update({vk(*p) for p in m['co']})
    for ch in C: cnt.update(set(ch.keys))
    for mi, m in enumerate(MP):
        if MLI.get(mi) is None: continue
        for p in m['co'][1:-1]:
            if cnt[vk(*p)] >= 2: net.split(MLI[mi], (float(p[0]), float(p[1])))
    # a mapped path that meets a street between its junctions reaches the riding (or walked) edges of both sides
    vmap = {}
    for ci, ch in enumerate(C):
        for q in range(1, len(ch.P) - 1): vmap.setdefault(vk(*ch.P[q]), (ci, q))
    nconn = 0
    for mi, m in enumerate(MP):
        if MLI.get(mi) is None or (m['kind'] == 'crossing' and not m['ride']): continue
        for p in m['co']:
            hit = vmap.get(vk(*p))
            if hit is None: continue
            ci, q = hit; ch = C[ci]; x = ch.s[q]; P = ch.P[q]
            for sg in (1, -1):
                for a, z, li, walk in RLI.get((ci, sg), ()):
                    if not (a + 1 < x < z - 1): continue
                    w_, r_ = m['walk'] and walk, m['ride']
                    g = shapely.linestrings(net.lines[li].c)
                    tp = shapely.get_coordinates(shapely.line_interpolate_point(g, shapely.line_locate_point(g, shapely.points(P))))[0]
                    if m['walk'] and not walk and li in WAS: net.was_walked[WAS[li]].append((shapely.linestrings([P, tp]), level(net.lines[li])))
                    if not (w_ or r_): break
                    net.split(li, tp); net.split(MLI[mi], P)
                    net.add([P, tp], attrs('street', w_, r_, 0), ('g',) if not CW[ch.wi[q]]['deck'] else zmode(CW[ch.wi[q]], 0.05),
                            ('k', m['oid'], 8, vk(*P), sg))
                    nconn += 1; break
    log('lines', len(net.lines), 'connectors from paths to streets', nconn)
    node_crossings(net)
    attach_ends(net, 0.3)
    attach_stops(net, box)
    join_loose(net, ways, CW)
    if PLAZA_SPINE: net.report['spines'] = plaza_spines(net, box)
    state_kinds(net, MP)
    g = WalkGraph(net)
    net.report['cut off'] = join_cut_off(net, g, CPS, CW, ways, S.get('BLD'), nowalk=S.get('NOWALK'))
    net.report['beside'] = unwalk_beside(net, g, net.beside, CW, ways, S.get('BLD'), S.get('NOWALK'))
    if ONE_SIDED:   # rule 1: the `no` edge of a carriageway with a footpath on its other side, judged as a service way's edge
        one = {f['oid']: f['t'].get('tunnel') not in (None, 'no') or f['t'].get('covered') not in (None, 'no') for f in CW if f['one']}
        net.report['one sided'] = unwalk_beside(net, WalkGraph(net), one, CW, ways, S.get('BLD'), S.get('NOWALK'), sides_of=one_sides(CW),
                                                label='edges tagged sidewalk=no with a footpath on the other side', across=ONE_ACROSS)
    if ALONG_DROP:   # rule 3: the bake's own crossings and joins that lie along a carriageway, where walks keep without them
        grp, wayof = along_lines(net, CW, ways)
        net.report['along lines'] = {k[0]: (net.lines[k[0]].src[:2], net.lines[k[0]].a['kind'], np.round(np.asarray(net.lines[k[0]].c)[:, :2], 2).tolist())
                                     for k in grp}
        net.report['along'] = unwalk_beside(net, WalkGraph(net), {k[0]: False for k in grp}, CW, ways, S.get('BLD'), S.get('NOWALK'),
                                            label="crossings and joins of the bake's laid along a carriageway", groups=grp, way_of=wayof)
    if JOIN_APART: net.report['apart'] = join_apart(net, WalkGraph(net), CW, ways, S['road'], S.get('BLD'), S.get('NOWALK'))   # the beside step drops lines
    if getattr(net, 'rail_refused', None): net.report['rail, kept for a station'] = rail_stations(net, WalkGraph(net))
    if BURIED_UP: net.report['buried up'] = buried_up(net, WalkGraph(net))
    if STATION_AISLE: net.report['aisles'] = aisle_up(net, WalkGraph(net), box)
    if STOREY_JOINS: net.report['storeys'] = storey_screen(net)
    net.stats.update(carriageways=len(CW), mapped=len(MP), chains=len(C))
    return net


def walking_tree(net, idx=None):
    idx = [i for i, L in enumerate(net.lines) if L.a['walk']] if idx is None else idx
    G = np.array([shapely.linestrings(net.lines[i].c) for i in idx], dtype=object)
    return idx, G, STRtree(G)


def node_crossings(net):
    """Where a walking line the bake lays (a footpath, crossing, corner or walked edge) crosses another walking line at the same
    level, both are cut there and meet. Mapped paths meet each other only where OpenStreetMap joins them."""
    idx, G, tree = walking_tree(net)
    laid = np.array([net.lines[i].src[0] != 'w' for i in idx])
    qi = np.flatnonzero(laid)
    a, b = tree.query(G[qi], predicate='intersects'); a = qi[a]
    keep = (a != b) & (~laid[b] | (a < b))
    a, b = a[keep], b[keep]
    lv = [level(net.lines[i]) for i in idx]
    ok = np.array([lv[x] == lv[y] for x, y in zip(a, b)], bool) if len(a) else np.zeros(0, bool)
    a, b = a[ok], b[ok]
    hits = shapely.intersection(G[a], G[b])
    co, ix = shapely.get_coordinates(hits, return_index=True)
    for (x, y), j in zip(co, ix):
        p = (float(x), float(y)); net.split(idx[a[j]], p); net.split(idx[b[j]], p)
    net.stats['crossings of laid lines'] = len(co)
    log('noded', len(co), 'crossings of laid walking lines')


def attach_ends(net, reach):
    """An end of a laid walking line (or of a mapped one) within `reach` of another walking line, but not on it, is moved onto
    the nearest such line; of two as near (to the 0.1 mm), onto the one whose point for it has the smaller key, and of one
    point on two lines, onto the line whose source sorts first. So the choice hangs on the lines near the end alone, never on
    the order a search tree over the whole city returns them in."""
    idx, G, tree = walking_tree(net)
    pts, own = [], []
    for j, i in enumerate(idx):
        L = net.lines[i]
        for e in (0, -1): pts.append(L.c[e]); own.append((j, e))
    P = shapely.points(np.array(pts))
    pi, gi = tree.query(P, predicate='dwithin', distance=reach)
    best = {}
    for p_, g_ in zip(pi, gi):
        j, e = own[p_]; i = idx[j]
        if g_ == j: continue
        L, T = net.lines[i], net.lines[idx[g_]]
        if level(L) != level(T) or (L.src[0] == 'w' and T.src[0] == 'w'): continue
        d = float(shapely.line_locate_point(G[g_], P[p_])); tp = shapely.get_coordinates(shapely.line_interpolate_point(G[g_], d))[0]
        dd = float(np.hypot(*(tp - L.c[e])))
        tl = float(shapely.length(G[g_]))
        if dd < 1e-6 and (not ENDS_ON_LINE or d < 0.05 or d > tl - 0.05 or any(math.dist(q, tp) < 0.05 for _, q in T.splits)): continue
        tp = T.c[0].copy() if d < 0.05 else T.c[-1].copy() if d > tl - 0.05 else tp
        rank = (round(dd, 4), vk(*tp[:2]), repr(T.src))
        if (i, e) not in best or rank < best[(i, e)][0]: best[(i, e)] = (rank, g_, d, tl, tp)
    # an end moved onto another line's end goes where that end goes, if it moves too, so that the two still meet
    goes = {k: (idx[g_], 0 if d < 0.05 else -1) if not 0.05 <= d <= tl - 0.05 else None for k, (_, g_, d, tl, tp) in best.items()}
    def final(k):
        seen = {k}
        while goes.get(k) is not None and goes[k] in best and goes[k] not in seen: k = goes[k]; seen.add(k)
        return best[k][4], len(seen) > 1
    followed = 0
    for (i, e), (_, g_, d, tl, tp) in sorted(best.items()):
        if goes[(i, e)] is None: net.split(idx[g_], tuple(tp))
    moved = {k: final(k) for k in best}
    for (i, e), (tp, f) in moved.items(): net.lines[i].c[e] = tp; followed += f
    log('ends moved onto a line', len(best), '; onto an end that moved as well, followed', followed)
    net.stats['ends attached'] = len(best)


def degrees(net, idx):
    """Each node's count of walking line ends, the lines cut at their split points."""
    deg = collections.Counter()
    for i in idx:
        L = net.lines[i]; deg[vk(*L.c[0])] += 1; deg[vk(*L.c[-1])] += 1
        for d, p in L.splits:
            k = vk(*p)
            if k != vk(*L.c[0]) and k != vk(*L.c[-1]): deg[k] += 2
    return deg


def attach_stops(net, box=None):
    """Station entrances, stops and wharves become nodes: each at its nearest point on a walking line within reach, joined to it
    by a short path where it stands more than 3 m off."""
    stops = S.get('stop') or []
    if box is not None: stops = [s for s in stops if box.contains(shapely.points(s[1], s[2]))]
    ent = np.array([[s[1], s[2]] for s in stops if s[0] == 'entrance']).reshape(-1, 2)
    et = STRtree(shapely.points(ent)) if len(ent) else None
    idx, G, tree = walking_tree(net, [i for i, L in enumerate(net.lines) if L.a['walk'] and L.z[0] != 'd'])
    n = collections.Counter()
    for sk, x, y, co, sid, tg in stops:
        if sk == 'platform':
            if tg.get('railway') == 'platform' and not any(tg.get(m) == 'yes' for m in ('bus', 'tram', 'light_rail')) and tg.get('highway') != 'bus_stop': continue
            node = 'stop'
        elif sk == 'station':
            if tg.get('station') in ('light_rail', 'tram') or tg.get('light_rail') == 'yes' or tg.get('tram') == 'yes': node = 'stop'
            else:
                if et is not None and len(et.query(shapely.points(x, y), predicate='dwithin', distance=ENTRANCE_NEAR)): continue
                node = 'station'
        else: node = {'entrance': 'station', 'wharf': 'wharf'}[sk]
        P = shapely.points(x, y)
        r = tree.query_nearest(P, max_distance=STOP_REACH[sk], return_distance=True)
        if not len(r[0]): n['unreached'] += 1; continue
        g_ = int(r[0][0]) if np.ndim(r[0]) == 1 else int(r[0][1][0])
        dist = float(r[1][0])
        d = shapely.line_locate_point(G[g_], P); tp = tuple(shapely.get_coordinates(shapely.line_interpolate_point(G[g_], d))[0])
        net.split(idx[g_], tp)
        if dist > 3.0:
            net.add([(x, y), tp], attrs('path', True, False, 0), ('g',), ('s', sid, 10, 0)); net.kind_at[vk(x, y)] = node
        else: net.kind_at[vk(*tp)] = node
        n[node] += 1
    log('stops', dict(n)); net.stats.update({f'stops {k}': v for k, v in n.items()})


def join_loose(net, ways, CW):
    """A walking line's loose end is joined to the nearest walking line within LOOSE that it does not already touch, unless the
    join would cross a carriageway (only a crossing's end may): the joins `loose_joins` chooses, laid."""
    new = loose_joins(net, ways, CW)
    for i, e, t, tp in new:
        L = net.lines[i]; net.split(t, tp); lay_loose(net, L, L.c[e], tp); loose_storey(net, L, net.lines[t], L.c[e], tp)
    log('loose ends joined', len(new)); net.stats['loose ends joined'] = len(new)
    if not LOOSE_TWICE: return
    # LOOSE_TWICE: the ends left loose, again, with the first pass's joins among the lines; its counts added to the first's
    first, keep, rail = net.stats, (net.rail_refused, net.kerb_refused, net.kerb_moved, net.kerb_kept, net.kerb_carried, net.kerb_across, net.kerb_guarded), net.report.get('rail')
    net.stats = collections.Counter(); two = loose_joins(net, ways, CW, by_node=True)
    for i, e, t, tp in two:
        L = net.lines[i]; net.split(t, tp); lay_loose(net, L, L.c[e], tp); loose_storey(net, L, net.lines[t], L.c[e], tp)
    second, net.stats = net.stats, first
    for k, v in second.items():
        if isinstance(v, (int, float)): net.stats[k] = net.stats.get(k, 0) + v
    net.rail_refused, net.kerb_refused, net.kerb_moved, net.kerb_kept, net.kerb_carried, net.kerb_across, net.kerb_guarded = (
        a + b for a, b in zip(keep, (net.rail_refused, net.kerb_refused, net.kerb_moved, net.kerb_kept, net.kerb_carried, net.kerb_across, net.kerb_guarded)))
    if rail is not None: net.report['rail'] = {k: rail.get(k, 0) + net.report['rail'].get(k, 0) for k in set(rail) | set(net.report['rail'])}
    log('loose ends joined, second pass', len(two)); net.stats['loose ends joined, second pass'] = len(two)


def loose_storey(net, L, T, p, tp):   # STOREY_JOINS: a loose join laid between mapped paths one storey apart, noted
    gp = storey_gap(net, L, T)
    if gp is not None: storey_note(net, 'loose', L, T, p, tp, gp)


def lay_loose(net, L, p, tp):
    """A loose join from point p, the end of line L, to point tp (where the line it joins is cut)."""
    kind = L.a['kind'] if L.a['kind'] in ('footpath', 'path', 'mall', 'track') else 'path'
    net.add([p, tp], attrs(kind, True, False, 0, beside=L.a['beside'] if kind == 'footpath' else None), L.z if L.z[0] != 'd' else ('g',),
            ('l', vk(*p), 9, 0))


def loose_joins(net, ways, CW, by_node=False):
    """The joins `join_loose` lays: [(the line with the loose end, which end (0 or -1), the line it joins, the point on it)].
    One on the ground that crosses water (S['NOWALK']'s WET) is laid only where a bridge or culvert carrying a road or path
    lies within WATER_NEAR of each place it crosses (S['WATERX']), or, for a join between two of the bake's own lines along a
    street (OWN_STREET) across a creek (CREEK), where a carriageway crosses that creek within WATER_NEAR (or, CREEK_END, the
    creek's line ends within WATER_NEAR of one). One across a railway's track is laid only where `rail_judge` allows it; those
    it refuses are kept in net.rail_refused for `rail_stations`. by_node (LOOSE_TWICE's second pass): a line counts as met
    already only where the two share a node (an end, or a point either is cut at), not where they merely touch: a crossing
    may end on a footpath partway along it, not cut into it, and the footpath's own end then lies loose beside it."""
    idx, G, tree = walking_tree(net)
    deg = degrees(net, idx)
    if by_node:
        NK = [{vk(*net.lines[i].c[0]), vk(*net.lines[i].c[-1])} | {vk(*q) for _, q in net.lines[i].splits} for i in idx]
        def met(a, b): return bool(NK[a] & NK[b])
    else:
        def met(a, b): return shapely.distance(G[a], G[b]) < SNAP
    cw = [shapely.linestrings(ways[i]) for i, f in enumerate(CW) if f['c'] <= 5 and not f['deck'] and not f['tn']]
    ct = STRtree(cw) if cw else None
    wet = [(g, k) for g, k in S.get('NOWALK') or () if k in WET] if LOOSE_WATER else []
    wk = [k for _, k in wet]; wet = np.asarray([g for g, _ in wet], dtype=object); wt = STRtree(wet) if len(wet) else None
    wx = S.get('WATERX') or []; xt = STRtree(wx) if wx else None
    road = np.asarray([shapely.linestrings(ways[i]) for i, f in enumerate(CW) if not f['tn']], dtype=object)
    rt = STRtree(road) if len(road) else None; rx = {}; by_road = by_end = wet_refused = 0

    def road_over(h):   # where a carriageway crosses creek h, and (CREEK_END) the ends of its line within WATER_NEAR of one
        if h not in rx:
            q = rt.query(wet[h], predicate='intersects') if rt is not None else []
            pts = shapely.get_coordinates(shapely.intersection(road[q], wet[h])) if len(q) else np.zeros((0, 2))
            ends = np.zeros((0, 2))
            if CREEK_END and rt is not None:
                e = shapely.get_coordinates(wet[h])[[0, -1]]
                ends = np.array([x for x in e if len(rt.query(shapely.points(x), predicate='dwithin', distance=WATER_NEAR))]).reshape(-1, 2)
            rx[h] = (shapely.multipoints(pts) if len(pts) else None, shapely.multipoints(ends) if len(ends) else None)
        return rx[h]

    def unbridged(seg, own):
        nonlocal by_road, by_end
        h = wt.query(seg, predicate='intersects'); h = h[shapely.crosses(wet[h], seg)]; streeted = ended = False
        for h_ in h.tolist():
            for x in shapely.get_coordinates(shapely.intersection(wet[h_], seg)):
                P = shapely.points(x)
                if xt is not None and len(xt.query(P, predicate='dwithin', distance=WATER_NEAR)): continue
                if own and wk[h_] in CREEK:
                    over, end = road_over(h_)
                    if over is not None and shapely.distance(over, P) <= WATER_NEAR: streeted = True; continue
                    if end is not None and shapely.distance(end, P) <= WATER_NEAR: ended = True; continue
                return True
        by_road += streeted; by_end += ended and not streeted
        return False
    kerb = kerb_judge(CW, ways) if LOOSE_KERB else None; net.kerb_refused = []; net.kerb_moved = []; net.kerb_kept = []
    net.kerb_carried = []; net.kerb_across = []; net.kerb_guarded = []

    def carry(p, j, e, L):   # LOOSE_KERB 'carry': the walked line beside the road nearest p, outside the casing, within LOOSE
        P = shapely.points(p); best = None
        for c in tree.query(P, predicate='dwithin', distance=LOOSE).tolist():
            Lc = net.lines[idx[c]]
            if c == j or level(Lc) != 'g' or Lc.src[0] == 'r': continue   # a street's walked edge lies inside the casing
            if shapely.distance(G[c], G[j]) < SNAP:   # met already: carried, if they meet outside the casing within LOOSE of p
                m = shapely.get_coordinates(shapely.shortest_line(G[j], G[c]))[0]
                a = float(shapely.line_locate_point(G[j], shapely.points(m))); a = a if e == 0 else float(shapely.length(G[j])) - a
                if a <= LOOSE and not kerb.inside(shapely.points(m)): return ('met', c, m, a)
                continue
            pts = [shapely.get_coordinates(shapely.line_interpolate_point(G[c], shapely.line_locate_point(G[c], P)))[0]]
            if Lc.a['kind'] == 'crossing': pts += [np.asarray(Lc.c[0][:2], float), np.asarray(Lc.c[-1][:2], float)]
            for t in pts:
                d = math.hypot(t[0] - p[0], t[1] - p[1])
                if d > LOOSE or d < 1e-6 or kerb.inside(shapely.points(t)): continue
                s2 = shapely.linestrings([p, t])
                if kerb(s2) or (L.a['kind'] != 'crossing' and ct is not None and len(ct.query(s2, predicate='crosses'))): continue
                if best is None or d < best[3]: best = ('join', c, t, d)
        return best
    judge = rail_judge(net) if LOOSE_RAIL and S.get('RAIL') else None; net.rail_refused = []
    new = []
    for j, i in enumerate(idx):
        L = net.lines[i]
        for e in (0, -1):
            p = L.c[e]
            if deg[vk(*p)] != 1: continue
            P = shapely.points(p)
            cand = tree.query(P, predicate='dwithin', distance=LOOSE)
            best = sbest = None
            for g_ in cand:
                if g_ == j or level(net.lines[idx[g_]]) != level(L): continue
                dd = float(shapely.distance(G[g_], P))
                if (best is None or dd < best[0]) and met(g_, j): continue   # met already
                gp = storey_gap(net, L, net.lines[idx[g_]])   # STOREY_JOINS: not to a line drawn storeys away
                if gp is not None and gp >= STOREY_APART:
                    if sbest is None or dd < sbest[0]: sbest = (dd, g_, gp)
                    continue
                if best is None or dd < best[0]: best = (dd, g_)
            if sbest is not None and (best is None or sbest[0] < best[0]) and (sbest[0] >= 1e-6 or by_node):
                sq = shapely.get_coordinates(shapely.line_interpolate_point(G[sbest[1]], shapely.line_locate_point(G[sbest[1]], P)))[0]
                storey_note(net, 'loose', L, net.lines[idx[sbest[1]]], p, sq, sbest[2], instead=best is not None)
            if best is None or (best[0] < 1e-6 and not by_node): continue   # by_node: on a line, not cut into it: cut it there
            g_ = best[1]; tp = shapely.get_coordinates(shapely.line_interpolate_point(G[g_], shapely.line_locate_point(G[g_], P)))[0]
            seg = shapely.linestrings([p, tp])
            if L.a['kind'] != 'crossing' and ct is not None and len(ct.query(seg, predicate='crosses')): continue
            if kerb is not None and L.z[0] == 'g' and level(net.lines[idx[g_]]) == 'g' and \
                    'r' not in (L.src[0], net.lines[idx[g_]].src[0]) and kerb(seg):
                T_ = net.lines[idx[g_]]; q = None
                if LOOSE_KERB in ('end', 'move', 'carry') and T_.a['kind'] == 'crossing':
                    q = min((T_.c[0][:2], T_.c[-1][:2]), key=lambda c_: math.hypot(c_[0] - p[0], c_[1] - p[1]))
                    s2 = shapely.linestrings([p, q])
                    if math.hypot(q[0] - p[0], q[1] - p[1]) > LOOSE or kerb(s2) or \
                            (L.a['kind'] != 'crossing' and ct is not None and len(ct.query(s2, predicate='crosses'))): q = None
                cr = carry(p, j, e, L) if q is None and LOOSE_KERB == 'carry' else None; acr = False
                if cr is not None and (vk(*p[:2]), vk(*tp[:2])) in KERB_KEPT:   # KERB_GUARD: laid as before
                    net.kerb_guarded.append((tuple(p), tuple(tp), L.a['kind'], L.src[0], T_.src[0])); cr = None; acr = True
                if cr is not None:   # the join's other line, ending where it is joined, carried out of the road on the far side of
                    eT = next((k for k in (0, -1) if math.hypot(T_.c[k][0] - tp[0], T_.c[k][1] - tp[1]) < 0.5), None)   # its
                    crT = carry(T_.c[eT][:2], g_, eT, T_) if eT is not None else None   # middle line: the join is the way across
                    if crT is not None and kerb.across(cr[2], crT[2], seg):
                        net.kerb_across.append((tuple(p), tuple(tp), L.a['kind'], L.src[0], T_.src[0])); cr = None; acr = True
                if cr is not None:   # refused, the line carried out of the road: met already beside it, or joined to it there
                    net.kerb_carried.append((tuple(p), tuple(tp), cr[0], (float(cr[2][0]), float(cr[2][1])), round(float(cr[3]), 1),
                                             L.a['kind'], L.src[0], T_.src[0], net.lines[idx[cr[1]]].src[0], i, e, idx[g_]))
                    if cr[0] == 'met': continue
                    g_ = cr[1]; tp = np.asarray(cr[2], float); seg = shapely.linestrings([p, tp])
                elif acr: pass
                elif q is None and LOOSE_KERB in ('move', 'carry'):
                    net.kerb_kept.append((tuple(p), tuple(tp), L.a['kind'], L.src[0], T_.src[0]))
                elif q is None:
                    net.kerb_refused.append((tuple(p), tuple(tp), L.a['kind'], L.src[0], T_.src[0])); continue
                else:
                    net.kerb_moved.append((tuple(p), tuple(tp), (float(q[0]), float(q[1])), L.a['kind'], L.src[0], T_.src[0]))
                    tp = np.asarray(q, float); seg = shapely.linestrings([p, tp])
            if wt is not None and L.z[0] != 't' and unbridged(seg, L.src[0] in OWN_STREET and net.lines[idx[g_]].src[0] in OWN_STREET):
                wet_refused += 1; continue
            if judge is not None and L.z[0] != 't':
                no = judge(seg, L, net.lines[idx[g_]])
                if no: net.rail_refused.append((tuple(p), tuple(tp), level(L), L, no)); continue
            new.append((i, e, idx[g_], tuple(tp)))
    net.stats['loose joins across a creek where a street crosses it'] = by_road
    if wt is not None: net.stats['loose joins refused across water'] = wet_refused
    if kerb is not None: net.stats['loose joins refused along a carriageway inside it'] = len(net.kerb_refused)
    if kerb is not None and LOOSE_KERB in ('end', 'move', 'carry'): net.stats["loose joins along a carriageway taken to a crossing's end"] = len(net.kerb_moved)
    if kerb is not None and LOOSE_KERB in ('move', 'carry'): net.stats['loose joins along a carriageway kept, as no crossing end serves'] = len(net.kerb_kept)
    if kerb is not None and LOOSE_KERB == 'carry':
        net.stats['loose joins along a carriageway refused, the line meeting a walked line beside it'] = sum(c[2] == 'met' for c in net.kerb_carried)
        net.stats['loose joins along a carriageway refused, the line joined to a walked line beside it'] = sum(c[2] == 'join' for c in net.kerb_carried)
        net.stats['loose joins along a carriageway kept, the lines it joins leaving the road on either side'] = len(net.kerb_across)
        if KERB_KEPT: net.stats['loose joins along a carriageway kept by the guard, as before'] = len(net.kerb_guarded)
    if CREEK_END: net.stats['loose joins across a creek whose line ends by a street'] = by_end
    if judge is not None:
        net.report['rail'] = dict(judge.n); net.stats.update({f'loose joins across a track: {k}': v for k, v in judge.n.items()})
        log('loose joins across a track', dict(judge.n))
    return new


def kerb_judge(CW, ways):
    """LOOSE_KERB's test of a loose join (a segment): whether it runs along a carriageway inside it. -> kerb(seg) -> bool"""
    ks = [i for i, f in enumerate(CW) if f['c'] <= 5 and not f['deck'] and not f['tn']]
    KL = np.asarray([shapely.linestrings(ways[i]) for i in ks], dtype=object)
    KP = np.asarray([shapely.buffer(g, max(CW[i]['w'] / 2 - KERB_IN, 0.3), cap_style='flat') for g, i in zip(KL, ks)], dtype=object)
    tree = STRtree(KP) if len(KP) else None; cos = math.cos(math.radians(KERB_ANGLE))

    def kerb(seg):
        ln = float(shapely.length(seg))
        if tree is None or ln < KERB_MIN: return False
        h = tree.query(seg, predicate='intersects')
        if not len(h) or float(shapely.length(shapely.intersection(seg, shapely.union_all(KP[h])))) < KERB_INSIDE * ln: return False
        m = shapely.line_interpolate_point(seg, 0.5, normalized=True); g = KL[h[int(np.argmin(shapely.distance(KL[h], m)))]]
        s_ = float(shapely.line_locate_point(g, m))
        if s_ < KERB_AWAY or s_ > float(g.length) - KERB_AWAY: return False
        a, b = shapely.get_coordinates(shapely.line_interpolate_point(g, [max(s_ - 1, 0.0), min(s_ + 1, float(g.length))]))
        u = b - a; v = np.diff(shapely.get_coordinates(seg), axis=0)[0]
        return abs(float(u @ v)) >= cos * float(np.hypot(*u)) * ln
    kerb.inside = lambda P: tree is not None and bool(len(tree.query(P, predicate='intersects')))

    def across(a, b, seg):   # whether a and b lie on either side of the middle line of the carriageway seg runs along
        h = tree.query(seg, predicate='intersects') if tree is not None else []
        if not len(h): return False
        m = shapely.line_interpolate_point(seg, 0.5, normalized=True); g = KL[h[int(np.argmin(shapely.distance(KL[h], m)))]]
        return bool(shapely.intersects(shapely.linestrings([a, b]), g))
    kerb.across = across
    return kerb


def kerb_guard(net):
    """KERB_GUARD: the joins along the kerb that LOOSE_KERB's carry refused (net.kerb_carried) whose two points, the line's end
    and the point on the line it would have joined, are not within the join's length and KERB_DETOUR of each other by walking
    on the network built without them. -> ({(vk(p), vk(tp))}, a report: [((latitude, longitude), the join's metres, the walk's
    metres or None)] for those kept)"""
    import geo as G_
    g = WalkGraph(net); keep = set(); rep = []
    for c in getattr(net, 'kerb_carried', ()):
        p, tp, i, e, t = c[0], c[1], c[9], c[10], c[11]
        if i not in g.of_line or t not in g.of_line or not g.of_line[i]: continue
        ks = g.of_line[i]; u = g.A[ks[0]] if e == 0 else g.B[ks[-1]]
        d = float(shapely.line_locate_point(shapely.linestrings(np.asarray(net.lines[t].c)[:, :2]), shapely.points(tp[0], tp[1])))
        on = g.node_on(t, d, tp[:2])
        if on is None: continue
        jl = math.hypot(tp[0] - p[0], tp[1] - p[1]); w = g.reach(u, jl + KERB_DETOUR).get(on[0])
        if w is None:
            keep.add((vk(*p[:2]), vk(*tp[:2]))); lo, la = G_.inv(float(p[0]), float(p[1]))
            rep.append(((round(float(la), 5), round(float(lo), 5)), round(jl, 1), None))
    log('joins along the kerb the guard keeps', len(keep), 'of', len(getattr(net, 'kerb_carried', ())))
    return keep, rep


def corner_guard(gi, go, out):
    """CORNER_GUARD: which of the corners across a street's own mouth that CORNER_OWN 'mapped' leaves out to keep, from the
    walking graphs of the network built with them all laid (gi) and with them all left out (go; out: each corner's middle and
    key), compared as the reader's check compares two cities. A link of gi's gone from go with an end within CORNER_NEAR of a
    corner left out (the nearest is its corner) gives its places: its ends found in both (matched by where they lie, to the
    tiles' 1/16 m). A place on gi's main walking piece and off go's keeps its corner; so does one from which a walk to a node
    within CORNER_WALK in gi is more than CORNER_DETOUR metres longer in go, or no longer reached. -> ({key}, a report: for
    each kept, ((latitude, longitude) of the place, metres longer or None, why: 'cut off' where a place or a node it
    reaches is on gi's main piece and off go's, 'not reached within CORNER_DETOUR more' where a node is beyond that in go, or
    'a longer walk')))"""
    from scipy.spatial import cKDTree
    import geo as G_
    if not out: return set(), []
    ki_ = [(int(a), int(b)) for a, b in np.round(gi.XY * 16).astype(np.int64).tolist()]
    ko_ = [(int(a), int(b)) for a, b in np.round(go.XY * 16).astype(np.int64).tolist()]
    ki = {q: u for u, q in enumerate(ki_)}; ko = {q: u for u, q in enumerate(ko_)}
    def edges(g, K): return {(min(K[g.A[k]], K[g.B[k]]), max(K[g.A[k]], K[g.B[k]]), round(g.LEN[k], 1))
                             for k in range(len(g.A)) if k not in g.gone and g.A[k] < g.nn and g.B[k] < g.nn}
    gone = sorted(edges(gi, ki_) - edges(go, ko_))
    ct = cKDTree(np.array([m for m, _ in out], float)); best = {}
    if gone:
        E = np.array([(a, b) for a, b, _ in gone], float) / 16
        da, ja = ct.query(E[:, 0]); db, jb = ct.query(E[:, 1])
        for (a, b, _), d, j in zip(gone, np.minimum(da, db).tolist(), np.where(da <= db, ja, jb).tolist()):
            if d > CORNER_NEAR: continue
            for q in (a, b):
                if q in ki and q in ko and (q not in best or d < best[q][0]): best[q] = (d, int(j))
    def pieces(g):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        live = [k for k in range(len(g.A)) if k not in g.gone and g.A[k] < g.nn and g.B[k] < g.nn]
        A_ = np.array([g.A[k] for k in live], int); B_ = np.array([g.B[k] for k in live], int)
        _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(g.nn, g.nn)), directed=False)
        return lab, int(np.argmax(np.bincount(lab[A_], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1)))
    (li, mi), (lo_, mo) = pieces(gi), pieces(go)
    keep, rep = set(), []
    for q, (_, j) in sorted(best.items()):
        key = out[j][1]
        if key in keep: continue
        if li[ki[q]] == mi and lo_[ko[q]] != mo: worst, why = math.inf, 'cut off'
        else:
            worst = None; cut = False; din = gi.reach(ki[q], CORNER_WALK); dout = go.reach(ko[q], CORNER_WALK + CORNER_DETOUR)
            for v, dv in din.items():
                w = ko.get(ki_[v])
                if w is None: continue
                more = dout.get(w, math.inf) - dv
                if more > CORNER_DETOUR and (worst is None or more > worst): worst = more
                if more == math.inf and li[v] == mi and lo_[w] != mo: cut = True
            why = 'cut off' if cut else 'not reached within CORNER_DETOUR more' if worst == math.inf else 'a longer walk'
        if worst is not None:
            keep.add(key); lo, la = G_.inv(q[0] / 16, q[1] / 16)
            rep.append(((round(float(la), 5), round(float(lo), 5)), None if worst == math.inf else round(worst, 1), why))
    log("corners across a street's own mouth the guard keeps", len(keep), 'of', len(out), 'from', len(best), 'places',
        collections.Counter(r[2] for r in rep))
    return keep, rep


def link_guard(net):
    """The links LINK_FOOT gave footpaths (net.was_walked's, and every link with footpaths of its own: src 'f') that cut
    something off: one whose new footpaths stand off the main walking piece, in part or whole, or whose edges, walked before,
    joined walking nodes that no longer reach one another (the nodes on those edges, and on the paths that met them, at their
    level). -> ({OSM id}, a report: for each, why and a place, (latitude, longitude))"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    opened = getattr(net, 'opened', set())
    g = WalkGraph(net); live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live], int); B_ = np.array([g.B[k] for k in live], int)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(g.nn, g.nn)), directed=False)
    km = np.bincount(lab[A_], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    bad = {}
    for k in live:
        L = net.lines[g.LINE[k]]
        if L.src[0] == 'f' and L.src[1] in opened and (lab[g.A[k]] != main or lab[g.B[k]] != main):
            bad.setdefault(L.src[1], ('its footpaths off the main piece', tuple(g.XY[g.A[k]])))
    if net.was_walked:
        nt = STRtree(shapely.points(g.XY)); lv_at = collections.defaultdict(set)
        for k in live:
            lv = level(net.lines[g.LINE[k]]); lv_at[g.A[k]].add(lv); lv_at[g.B[k]].add(lv)
        for oid, edges in net.was_walked.items():
            if oid in bad: continue
            U = set()
            for G_, lv in edges: U.update(u for u in nt.query(G_, predicate='dwithin', distance=0.1).tolist() if lv in lv_at[u])
            if len({int(lab[u]) for u in U}) > 1:
                u = next(u for u in U if lab[u] != main) if any(lab[u] != main for u in U) else next(iter(U))
                bad[oid] = ('nodes its edge joined no longer reach one another', tuple(g.XY[u]))
    import geo as G_
    rep = []
    for oid, (why, p) in sorted(bad.items()):
        lo, la = G_.inv(float(p[0]), float(p[1])); rep.append((oid, why, (round(float(la), 5), round(float(lo), 5))))
    log('links whose footpaths would cut something off, walked as before:', len(rep), collections.Counter(r[1] for r in rep))
    return set(bad), rep


def levels_of(v):
    """The levels a level tag names (`0;1` both, `-1` one), or None for none or one not read."""
    if v is None: return None
    try: return {float(x) for x in str(v).replace(',', ';').split(';') if x.strip()} or None
    except ValueError: return None


def spine_graph(R):
    """The middle of an area, near enough its medial axis: the Voronoi edges of points along its outline (every metre, or less
    in a narrow one) that lie wholly inside it. -> (XY of the vertices, edges as (i, j, length))"""
    per = float(shapely.length(shapely.boundary(R))); step = min(1.0, max(0.25, float(R.area) / max(per, 1e-6)))
    pts = np.unique(np.round(shapely.get_coordinates(shapely.segmentize(shapely.boundary(R), step)), 3), axis=0)
    if len(pts) < 4: return np.zeros((0, 2)), []
    E = shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(pts), only_edges=True, extend_to=R))
    shapely.prepare(R); E = E[shapely.within(E, R)]
    if not len(E): return np.zeros((0, 2)), []
    co, ix = shapely.get_coordinates(E, return_index=True)
    first = np.searchsorted(ix, np.arange(len(E))); last = np.searchsorted(ix, np.arange(len(E)), side='right') - 1
    ends = np.concatenate([co[first], co[last]])
    XY, inv = np.unique(np.round(ends, 4), axis=0, return_inverse=True); inv = inv.ravel(); n = len(E)
    adj = collections.defaultdict(dict)
    for a, b in zip(inv[:n].tolist(), inv[n:].tolist()):
        if a != b: adj[a][b] = adj[b][a] = float(np.hypot(*(XY[a] - XY[b])))
    rad = shapely.distance(shapely.boundary(R), shapely.points(XY))
    for _ in range(20):   # spurs: a branch from a fork to the outline shorter than SPUR_K times the area's half width at the
        spurs = collections.defaultdict(list)   # fork (a rectangle's corners; a bend's twigs), all found before any goes, and
        for v in [v for v in adj if len(adj[v]) == 1]:   # again until none is left
            ch, ln = [v], 0.0
            while len(ch) == 1 or len(adj[ch[-1]]) == 2:
                nx = [x for x in adj[ch[-1]] if len(ch) == 1 or x != ch[-2]]
                if not nx: break
                ln += adj[ch[-1]][nx[0]]; ch.append(nx[0])
                if len(adj[ch[-1]]) != 2: break
            if len(adj[ch[-1]]) >= 3 and ln < SPUR_K * float(rad[ch[-1]]): spurs[ch[-1]].append((ln, ch))
        if not spurs: break
        for f, sp in spurs.items():   # a fork keeps one branch at least: where every branch is a spur (a square), the longest
            if len(sp) == len(adj[f]): sp = sorted(sp, key=lambda t: t[0])[:-1]
            for ln, ch in sp:
                for a_, b_ in zip(ch, ch[1:]): adj[a_].pop(b_, None); adj[b_].pop(a_, None)
    ed = [(a, b, ln) for a in adj for b, ln in adj[a].items() if a < b]
    return XY, ed


def plaza_spines(net, box=None):
    """PLAZA_SPINE: lines down the middle of pedestrian areas that people cannot walk across as the network is, each joined to
    the points where walked links meet the area (a link's end within PLAZA_NEAR of it, the link leaving it; or where a link
    crosses its outline more than 3 m from an end). An area is given them where two of its points that see each other across
    it (the straight line within the area grown by 1 m, less the buildings in it that cover under half of it) walk more than
    PLAZA_GAIN farther round than straight. Its middle is `spine_graph`'s, pruned to what joins those points; each point is
    joined to the nearest vertex of it the area lets it see. Laid as pedestrian ways (`mall`), their source ('p', the area's
    index, 13) and the joins to the points ('p', index, 14). -> a report: the areas given lines, and those left out, by why"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    import geo as G_
    plazas = [g for g, c in S['AREAS'] if c == 'plaza']   # an area's index is its place among all the state's, in a box too
    TG = S.get('PLAZA_TAGS') or []; tt = STRtree([t[0] for t in TG]) if TG else None
    BLD = S.get('PLAZA_BLD') or []; bt = STRtree(BLD) if len(BLD) else None
    LVL = {r[16][0]: levels_of(r[16][1].get('level')) for r in S['road'] if r[16][1].get('level') is not None}
    W = [i for i, L in enumerate(net.lines) if L.a['walk']]
    WG = np.asarray([shapely.linestrings(np.asarray(net.lines[i].c)[:, :2]) for i in W], dtype=object); wt = STRtree(WG)
    g = WalkGraph(net); kd = cKDTree(g.XY)
    live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live], int); B_ = np.array([g.B[k] for k in live], int); Ln = np.maximum([g.LEN[k] for k in live], 0.01)
    uu, vv, ww = np.concatenate([A_, B_]), np.concatenate([B_, A_]), np.concatenate([Ln, Ln])
    o = np.lexsort((ww, vv, uu)); uu, vv, ww = uu[o], vv[o], ww[o]   # two links with the same ends: the shorter (coo sums them)
    k1 = np.ones(len(uu), bool); k1[1:] = (uu[1:] != uu[:-1]) | (vv[1:] != vv[:-1])
    M = coo_matrix((ww[k1], (uu[k1], vv[k1])), shape=(g.nn, g.nn)).tocsr()
    rep = dict(laid=[], out=collections.Counter()); new = []
    def ll(p): lo, la = G_.inv(float(p[0]), float(p[1])); return (round(float(la), 5), round(float(lo), 5))
    for ai, P in enumerate(plazas):
        if P.area < PLAZA_MIN or (box is not None and not box.intersects(P)): continue
        tags = {}
        if tt is not None:
            hit = tt.query(P.representative_point(), predicate='intersects').tolist()
            if hit: tags = TG[min(hit, key=lambda h: abs(TG[h][0].area - P.area))][1]
        if tags.get('bridge', 'no') != 'no' or tags.get('man_made') == 'bridge' or tags.get('location') in ('roof', 'rooftop') or \
                tags.get('building') == 'roof': rep['out']['on a bridge or deck'] += 1; continue
        if tags.get('tunnel', 'no') != 'no': rep['out']['in a tunnel'] += 1; continue
        alv = levels_of(tags.get('level')) or {0.0}
        B = P.buffer(PLAZA_NEAR); shapely.prepare(B); room = P.buffer(1.0); bs = []
        if bt is not None:
            bs = [BLD[h] for h in bt.query(P, predicate='intersects').tolist() if shapely.area(shapely.intersection(BLD[h], P)) < 0.5 * P.area]
            if bs: room = room.difference(shapely.union_all(bs))
        pts, why = [], None   # (x, y, line, distance along it or None for its end)
        for q in wt.query(B, predicate='intersects').tolist():
            i = W[q]; L = net.lines[i]; G1 = WG[q]
            if shapely.within(G1, B): continue
            ends = [(e, L.c[e]) for e in (0, -1) if shapely.intersects(B, shapely.points(L.c[e][0], L.c[e][1]))]
            if L.z[0] != 'g':
                if ends: why = 'met off the ground (a deck or a tunnel)'; break
                continue
            lv = LVL.get(L.src[1]) if L.src[0] == 'w' else None
            if ends and not ((lv or {0.0}) & alv): why = 'at another level than a way that meets it'; break
            for e, c in ends: pts.append((float(c[0]), float(c[1]), i, None))
            X = shapely.intersection(G1, shapely.boundary(P)); tot = float(G1.length)
            for xy in shapely.get_coordinates(X):
                d = float(shapely.line_locate_point(G1, shapely.points(*xy)))
                if min(d, tot - d) >= 3.0: pts.append((float(xy[0]), float(xy[1]), i, d))
        if why: rep['out'][why] += 1; continue
        keep = []
        for p in pts:
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 2.0 for q in keep): keep.append(p)
        pts = keep[:PLAZA_MAXP]
        if len(pts) < 2: rep['out']['met at fewer than two points'] += 1; continue
        ends = []   # each point's (node, node, metres to each)
        for x, y, i, d in pts:
            if d is None: _, u = kd.query((x, y)); ends.append((int(u), int(u), 0.0, 0.0)); continue
            k = next((k for k in g.of_line[i] if g.LO[k] - 1e-6 <= d <= g.HI[k] + 1e-6), None)
            ends.append((g.A[k], g.B[k], d - g.LO[k], g.HI[k] - d) if k is not None else (0, 0, math.inf, math.inf))
        src = sorted({e[0] for e in ends} | {e[1] for e in ends}); ix = {u: n for n, u in enumerate(src)}
        span = max(float(np.hypot(*(np.array(P.bounds[2:]) - np.array(P.bounds[:2])))), 10.0)
        Dn = dijkstra(M, directed=False, indices=src, limit=3 * span + 2000)
        shapely.prepare(room); XY = np.array([(p[0], p[1]) for p in pts]); far = None
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                s_ = float(np.hypot(*(XY[a] - XY[b])))
                if s_ <= 1.0 or not shapely.covers(room, shapely.linestrings([XY[a], XY[b]])): continue
                ea, eb = ends[a], ends[b]
                w = min(ea[2] + Dn[ix[ea[0]], eb[0]] + eb[2], ea[2] + Dn[ix[ea[0]], eb[1]] + eb[3],
                        ea[3] + Dn[ix[ea[1]], eb[0]] + eb[2], ea[3] + Dn[ix[ea[1]], eb[1]] + eb[3])
                if pts[a][2] == pts[b][2] and pts[a][3] is not None and pts[b][3] is not None: w = min(w, abs(pts[a][3] - pts[b][3]))
                if w > s_ + PLAZA_GAIN and (far is None or w - s_ > far[0]): far = (w - s_, s_, w)
        if far is None: rep['out']['walked across within PLAZA_GAIN'] += 1; continue
        R = P.difference(shapely.union_all(bs)) if bt is not None and bs else P
        V, ed = spine_graph(R)
        if not ed: rep['out']['no middle found'] += 1; continue
        adj = collections.defaultdict(dict)
        for a, b, ln in ed: adj[a][b] = ln; adj[b][a] = ln
        kv = sorted(adj); vk_ = cKDTree(V[kv]); att = {}
        for n, (x, y, i, d) in enumerate(pts):   # the nearest vertex of the middle the point sees
            dd, qq = vk_.query((x, y), k=min(12, len(kv)))
            for q in np.atleast_1d(qq).tolist():
                v = kv[q]
                if shapely.covers(room, shapely.linestrings([(x, y), tuple(V[v])])): att[n] = v; break
        T = set(att.values())
        leaves = [v for v in adj if len(adj[v]) == 1 and v not in T]
        while leaves:   # prune the middle to what joins the points
            v = leaves.pop()
            if v not in adj or len(adj[v]) != 1 or v in T: continue
            (u,) = adj[v]; del adj[u][v]; del adj[v]
            if len(adj[u]) == 1 and u not in T: leaves.append(u)
            elif not adj[u]: del adj[u]
        for v in [v for v in adj if not adj[v]]: del adj[v]
        comp, todo = {}, list(adj)   # keep the parts of the middle that hold a point
        for v0 in todo:
            if v0 in comp: continue
            comp[v0] = v0; st = [v0]
            while st:
                v = st.pop()
                for x in adj[v]:
                    if x not in comp: comp[x] = v0; st.append(x)
        held = {comp[v] for v in T if v in comp}
        for v in [v for v in adj if comp[v] not in held]: del adj[v]
        if not adj or len(T) < 2: rep['out']['no middle found'] += 1; continue
        stop = {v for v in adj if len(adj[v]) != 2 or v in T}; seen = set(); chains = []
        for a in stop:
            for b in list(adj[a]):
                if (a, b) in seen: continue
                ch = [a, b]; seen |= {(a, b), (b, a)}
                while ch[-1] not in stop:
                    nx = next(x for x in adj[ch[-1]] if x != ch[-2]); seen |= {(ch[-1], nx), (nx, ch[-1])}; ch.append(nx)
                chains.append(ch)
        # laid where no walking line on the ground runs already (within PLAZA_ALONG): a stretch along a mapped way down the
        # area's middle is that way's; an end the cut leaves beside a line is taken onto it, and the line cut there
        on = [W[q] for q in wt.query(B, predicate='intersects').tolist() if net.lines[W[q]].z[0] == 'g']
        OG = [shapely.linestrings(np.asarray(net.lines[i].c)[:, :2]) for i in on]
        EX = shapely.union_all(shapely.buffer(np.asarray(OG, dtype=object), PLAZA_ALONG)) if OG else None
        sm, laid = 0.0, []
        def lay(line, part):
            nonlocal sm
            for q in (shapely.get_parts(shapely.difference(line, EX)) if EX is not None else [line]):
                if float(q.length) < 1.0: continue
                c = shapely.get_coordinates(q).copy()
                for k in (0, -1):
                    if not OG: break
                    pk = shapely.points(*c[k]); dd = shapely.distance(np.asarray(OG, dtype=object), pk); m = int(np.argmin(dd))
                    if dd[m] <= PLAZA_ALONG + 0.05:
                        t = shapely.get_coordinates(shapely.line_interpolate_point(OG[m], shapely.line_locate_point(OG[m], pk)))[0]
                        c[k] = t; net.split(on[m], (float(t[0]), float(t[1])))
                j = net.add([tuple(p) for p in c], attrs('mall', True, False, 0), ('g',), ('p', ai, part, 0))
                if j is not None: new.append(j); sm += float(cum(np.asarray(c))[-1]); laid.append(c.tolist())
        for ch in chains: lay(shapely.simplify(shapely.linestrings(V[ch]), 0.3), 13)
        for n, v in att.items():
            x, y, i, d = pts[n]
            if math.hypot(V[v][0] - x, V[v][1] - y) > 0.05: lay(shapely.linestrings([(x, y), tuple(V[v])]), 14)
        c0 = shapely.get_coordinates(P.centroid)[0]
        rep['laid'].append(dict(area=ai, m2=round(P.area), points=len(pts), joined=len(att), m=round(sm, 1), at=ll(c0),
                                worst=(round(far[1], 1), round(far[2], 1) if np.isfinite(far[2]) else None), lines=laid))
    # the lines laid noded with the walking lines on the ground they cross (a mapped footway across the area, one another)
    new = [i for i in new if i is not None]   # Net.add lays nothing shorter than 5 cm
    NG = [shapely.linestrings(np.asarray(net.lines[i].c)[:, :2]) for i in new]; nod = 0
    if new:
        on = [i for i, L in enumerate(net.lines) if L.a['walk'] and L.z[0] == 'g']
        OG = np.asarray([shapely.linestrings(np.asarray(net.lines[i].c)[:, :2]) for i in on], dtype=object); ot = STRtree(OG)
        for i, G1 in zip(new, NG):
            for q in ot.query(G1, predicate='intersects').tolist():
                j = on[q]
                if j == i: continue
                for xy in shapely.get_coordinates(shapely.intersection(G1, OG[q])):
                    p = (float(xy[0]), float(xy[1]))
                    if min(math.hypot(p[0] - c[0], p[1] - c[1]) for c in (net.lines[i].c[0], net.lines[i].c[-1], net.lines[j].c[0], net.lines[j].c[-1])) < SNAP: continue
                    net.split(i, p); net.split(j, p); nod += 1
    rep['noded'] = nod
    net.stats['pedestrian areas given lines down their middle'] = len(rep['laid'])
    net.stats['metres laid down pedestrian areas'] = round(sum(r['m'] for r in rep['laid']))
    log('pedestrian areas given lines down their middle:', len(rep['laid']), round(sum(r['m'] for r in rep['laid'])), 'm; left out:', dict(rep['out']))
    return rep


def buried_up(net, g):
    """BURIED_UP: each piece off the main walking piece holding a mapped way wholly below the street (`below`) joined to the main
    piece where a station's entrance is: from the piece's node nearest the entrance to the entrance's node (a marked node on the
    main piece within 3.5 m of an `entrance` stop), the nearest such entrance within BURIED_REACH, by a link laid in a tunnel (no
    walker drawn on it), as a lift's shaft is, its source a stop's connector's: ('s', the entrance's id, 12, 0). With
    BURIED_PAID a piece that holds a way of a station's paid side closed by its gates (S['PAID'], `paid_sides`) is not joined.
    -> dict(joined=[(piece m, link m, (lat, lon) of the entrance)], unjoined=[(piece m, (lat, lon) of its first node)],
            paid=[(piece m, (lat, lon) of the entrance it would have been joined to, the station)])"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    import geo as G_
    BELOW = laid_below(S['road'])
    live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live], int); B_ = np.array([g.B[k] for k in live], int)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(g.nn, g.nn)), directed=False)
    km = np.bincount(lab[A_], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    PW = {}   # a way of a station's paid side closed by its gates -> the station
    if BURIED_PAID:
        for name, _, closed, ws in (S.get('PAID') or {}).get('stations', []):
            if closed: PW.update((w, name) for w in ws)
    held = collections.defaultdict(float)   # piece -> metres of ways below the street
    paid = {}                               # piece -> the station whose paid side it holds a way of
    for k in live:
        L = net.lines[g.LINE[k]] if g.LINE[k] >= 0 else None
        if L is None or L.src[0] != 'w' or lab[g.A[k]] == main: continue
        if L.src[1] in BELOW: held[int(lab[g.A[k]])] += g.LEN[k]
        if L.src[1] in PW: paid.setdefault(int(lab[g.A[k]]), PW[L.src[1]])
    ents = [(x, y, sid) for sk, x, y, co, sid, tg in S.get('stop') or [] if sk == 'entrance']
    on_main = np.flatnonzero((lab[:g.nn] == main) & np.asarray(g.mark[:g.nn], bool))
    kd = cKDTree(g.XY[on_main]) if len(on_main) else None
    E = []   # (x, y, entrance id, its node)
    for x, y, sid in ents:
        if kd is None: break
        d, q = kd.query((x, y))
        if d <= 3.5: E.append((x, y, sid, int(on_main[q])))
    ekd = cKDTree(np.array([g.XY[e[3]] for e in E])) if E else None
    nodes = collections.defaultdict(list)
    for u in range(g.nn):
        if int(lab[u]) in held: nodes[int(lab[u])].append(u)
    out = dict(joined=[], unjoined=[], paid=[])
    def ll(p): lo, la = G_.inv(float(p[0]), float(p[1])); return (round(float(la), 5), round(float(lo), 5))
    for pc in sorted(held, key=lambda c_: -held[c_]):
        us = nodes[pc]; m = round(float(sum(g.LEN[k] for k in live if lab[g.A[k]] == pc)), 1)
        best = None
        if ekd is not None:
            d, q = ekd.query(g.XY[us], distance_upper_bound=BURIED_REACH)
            for u, d_, q_ in zip(us, d, q):
                if np.isfinite(d_) and (best is None or d_ < best[0]): best = (float(d_), u, E[int(q_)])
        if best is None: out['unjoined'].append((m, ll(g.XY[us[0]]))); continue
        d_, u, (x, y, sid, v) = best
        if pc in paid: out['paid'].append((m, ll(g.XY[v]), paid[pc])); continue
        net.add([tuple(float(c) for c in g.XY[u]), tuple(float(c) for c in g.XY[v])], attrs('path', True, False, 0, tunnel=True), ('t',),
                ('s', sid, 12, 0))   # with the tunnel flag, so no walker is drawn on it (city8's had none)
        out['joined'].append((m, round(d_, 1), ll(g.XY[v])))
    net.stats['pieces below the street joined up to an entrance'] = len(out['joined'])
    net.stats['pieces below the street with no entrance near'] = len(out['unjoined'])
    net.stats["pieces below the street left apart on a station's paid side"] = len(out['paid'])
    log('pieces below the street joined up to a station entrance:', len(out['joined']), out['joined'][:20], '; none near:', out['unjoined'][:20],
        "; left apart on a station's paid side:", out['paid'])
    return out


def aisle_up(net, g, box=None):
    """STATION_AISLE: each piece of the walking network off its main piece that holds a station's door joined to the main
    piece along the map's parking aisles and driveways, where they make the way. A piece holds a door where a node of it is
    marked 'station', or is the node `place_stations` would take for an entrance of a station in S's list (the nearest node
    marked 'station' within STOP_REACH['entrance'], else the nearest node). The aisles and driveways: service ways of
    S['road'] tagged service=parking_aisle or driveway, not areas, not access=no or private, foot not no, on the ground (no
    layer or level but 0, no bridge, tunnel or cover), in the box, joined where they share a point. A point of them within
    AISLE_TOUCH of a walking line on the ground touches that line's piece there. For each piece, the shortest run along them
    from a point touching it to a point touching the main piece, if AISLE_MAX or shorter, is laid as one walking line: kind
    'street', on the ground, not ridden, its own way in the map, its source ('v', the way's id at the piece's end, 15, 0), from
    the piece's line to the main piece's (each cut there). -> [([the ways' ids along it], its metres, (lat, lon) of the door)]"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components, dijkstra
    from scipy.spatial import cKDTree
    import geo as G_
    live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live], int); B_ = np.array([g.B[k] for k in live], int)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(g.nn, g.nn)), directed=False)
    km = np.bincount(lab[A_], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    XY = g.XY[:g.nn]; every = cKDTree(XY)
    st = np.array([(kx / 16, ky / 16) for (kx, ky), k in net.kind_at.items() if k == 'station'], float).reshape(-1, 2)
    sn = np.zeros(g.nn, bool)
    if len(st):
        d, q = every.query(st); sn[q[d <= 0.1]] = True
    held = {}   # piece off the main piece -> a door's point on it
    for u in np.flatnonzero(sn & (lab[:g.nn] != main)).tolist(): held.setdefault(int(lab[u]), tuple(XY[u]))
    src = STATIONS_IN.format(city=G_.CITY_ID)
    ents = [(x['lon'], x['lat']) for e in (json.load(open(src, encoding='utf-8'))['stations'] if os.path.exists(src) else [])
            if e.get('kind') == 'station' for x in e.get('entrances') or []]
    if ents:
        P = np.column_stack(G_.fwd(*np.array(ents, float).T)); smk = np.flatnonzero(sn); stree = cKDTree(XY[smk]) if len(smk) else None
        for p in P:
            if box is not None and not box.contains(shapely.points(p)): continue
            u = None
            if stree is not None:
                d, j = stree.query(p, distance_upper_bound=STOP_REACH['entrance'])
                if np.isfinite(d): u = int(smk[j])
            if u is None:
                d, j = every.query(p, distance_upper_bound=STOP_REACH['entrance'])
                if np.isfinite(d): u = int(j)
            if u is not None and int(lab[u]) != main: held.setdefault(int(lab[u]), tuple(p))
    if not held: return []
    cands = []
    for r in S['road']:
        geom, c, br, tn, ly, svc, (oid, t) = r[0], r[1], r[3], r[4], r[5], r[9], r[16]
        if c != 6 or svc not in AISLE_SVC or t.get('area') == 'yes' or t.get('access') in ('no', 'private') or t.get('foot') == 'no': continue
        if br or tn or str(ly or '0') not in ('0', '') or t.get('level', '0') not in ('0', '') or t.get('covered') not in (None, 'no'): continue
        if box is not None and not box.intersects(geom): continue
        cands.append((oid, shapely.get_coordinates(geom)))
    if not cands: return []
    V, VP, ea, eb, el, ew, vw = {}, [], [], [], [], {}, {}
    def vid(p, oid):
        k = vk(*p)
        if k not in V: V[k] = len(VP); VP.append((float(p[0]), float(p[1]))); vw[V[k]] = oid
        return V[k]
    for oid, co in cands:
        ids = [vid(p, oid) for p in co]
        for i, j, p0, p1 in zip(ids, ids[1:], co, co[1:]):
            if i == j: continue
            ea.append(i); eb.append(j); el.append(float(np.hypot(*(p1 - p0)))); ew[(i, j)] = ew[(j, i)] = oid
    VP = np.array(VP, float); nv = len(VP)
    W = [i for i, L in enumerate(net.lines) if L.a['walk'] and L.z[0] == 'g']
    if not W: return []
    WG = [shapely.linestrings(net.lines[i].c[:, :2]) for i in W]
    vi, li = STRtree(WG).query(shapely.points(VP), predicate='dwithin', distance=AISLE_TOUCH)
    def piece(i, d):   # the piece of line i at distance d along it
        for k in g.of_line.get(i, ()):
            if k not in g.gone and g.LO[k] - 1e-6 <= d <= g.HI[k] + 1e-6: return int(lab[g.A[k]])
        return None
    touch = collections.defaultdict(dict)   # vertex -> {piece: (metres off, line, the point on it)}
    for v, j in zip(vi.tolist(), li.tolist()):
        pt = shapely.points(VP[v]); dd = float(shapely.line_locate_point(WG[j], pt)); pc = piece(W[j], dd)
        if pc is None or (pc != main and pc not in held): continue
        off = float(shapely.distance(WG[j], pt))
        if pc not in touch[v] or off < touch[v][pc][0]:
            q = shapely.get_coordinates(shapely.line_interpolate_point(WG[j], dd))[0]; touch[v][pc] = (off, W[j], (float(q[0]), float(q[1])))
    mv = [v for v in range(nv) if main in touch[v]]
    if not mv: return []
    M = coo_matrix((el + el, (ea + eb, eb + ea)), shape=(nv, nv)).tocsr()
    dist, pred, srcs = dijkstra(M, directed=False, indices=mv, min_only=True, return_predecessors=True)
    out = []
    for pc in sorted(held):
        best = None
        for v in range(nv):
            if pc in touch[v] and np.isfinite(dist[v]) and (best is None or dist[v] < dist[best]): best = v
        if best is None or dist[best] > AISLE_MAX: continue
        path = [best]
        while pred[path[-1]] >= 0: path.append(int(pred[path[-1]]))
        _, l0, q0 = touch[best][pc]; _, l1, q1 = touch[path[-1]][main]
        co = [q0] + [tuple(VP[v]) for v in path] + [q1]
        ways = list(dict.fromkeys(ew[(a_, b_)] for a_, b_ in zip(path, path[1:]))) or [vw[path[0]]]
        i = net.add(co, attrs('street', True, False, 2), ('g',), ('v', ways[0], 15, 0))
        if i is None: continue
        net.split(l0, q0); net.split(l1, q1)
        lo, la = G_.inv(*held[pc])
        out.append((ways, round(float(cum(np.array(co))[-1]), 1), (round(float(la), 6), round(float(lo), 6))))
    net.stats["parking aisles and driveways walked to a station's door"] = len(out)
    log("pieces holding a station's door joined to the main piece along parking aisles and driveways:", out)
    return out


def rail_stations(net, g):
    """The loose joins `rail_judge` refused (net.rail_refused) whose refusal leaves a marked node (a station's entrance, a stop,
    a wharf: net.kind_at) off the main walking piece: each laid, in the order they were found, where it would join a piece
    holding one to the main piece and nothing laid before it has. -> [the place of each laid, (latitude, longitude)]"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live], int); B_ = np.array([g.B[k] for k in live], int)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(g.nn, g.nn)), directed=False)
    km = np.bincount(lab[A_], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    marked = set(lab[np.flatnonzero(g.mark)].tolist())
    up = {}
    def find(x):
        while up.get(x, x) != x: x = up[x]
        return x
    kd = cKDTree(g.XY)
    W = list(g.of_line); WG = np.asarray([shapely.linestrings(net.lines[i].c) for i in W], dtype=object); wt = STRtree(WG)
    xl = {}   # the piece of each node `node_on` makes
    def comp(x): return find(int(lab[x]) if x < g.nn else xl[x])
    out = []
    for p, tp, lv, L0, why in net.rail_refused:
        d0, u = kd.query(p)
        if d0 > SNAP: continue
        P = shapely.points(tp); best = None
        for q in wt.query(P, predicate='dwithin', distance=0.05).tolist():
            if level(net.lines[W[q]]) != lv: continue
            dq = float(shapely.distance(WG[q], P))
            if best is None or dq < best[0]: best = (dq, q)
        if best is None: continue
        j = W[best[1]]; d = float(shapely.line_locate_point(WG[best[1]], P))
        k = next((k for k in g.of_line[j] if k not in g.gone and g.LO[k] - 1e-6 <= d <= g.HI[k] + 1e-6), None)
        if k is None: continue
        a, b, m = comp(int(u)), comp(g.A[k]), find(main)
        if a == b or m not in (a, b) or (b if a == m else a) not in marked: continue
        n2 = g.node_on(j, d, tp)
        if n2 is None: continue
        if n2[0] >= g.nn: xl[n2[0]] = b
        P2 = tuple(float(v) for v in g.xy(n2[0]))
        if n2[0] >= g.nn: net.split(j, P2)
        lay_loose(net, L0, p, P2)
        up[a if a != m else b] = m; marked.add(m)
        import geo as G_
        lo, la = G_.inv(float(p[0]), float(p[1])); out.append((round(float(la), 5), round(float(lo), 5)))
    net.stats['loose joins across a track kept for a station'] = len(out)
    log('loose joins across a track kept, as their refusal would leave a station, stop or wharf off the main piece:', out)
    return out


def rail_judge(net):
    """A judge of loose joins across the railway and tram tracks on the ground (S['RAIL']), as the orchestrator decided after
    the aerial tiles (round 11): judge(seg, L, T) -> None where the join along seg from line L to line T may be laid, else
    what it is refused as ('the rest', 'level below ground'). Counts what it finds in judge.n. A join is laid where every
    heavy track it crosses (RAIL_HEAVY, less light rail in a street: RAIL_ALONG) has a way mapped on the ground across it within
    RAIL_NEAR (a crossing, mapped); where an end is on a structure: a bridge or tunnel on an end's line, an end's way on a
    layer other than the track's, an end within a station's building (S['STATIONS']: a concourse over or under the tracks);
    or where only a `level` tag puts an end off the ground, and that level is not below it. Of the rest, and those below
    ground, it lays a join whose middle lies within a building's outline (S['BLD'], a concourse), one whose two ends are the
    bake's own lines along a street (OWN_STREET: a street's level crossing), and one crossing within a road bridge's half
    width and RAIL_BRIDGE of its middle with neither end covered (under the bridge, by the track); refuses the others."""
    RL = S['RAIL']; RG = np.asarray([r[0] for r in RL], dtype=object); rt = STRtree(RG)
    road = S['road']; WAY = {r[16][0]: r for r in road}
    gw = np.asarray([r[0] for r in road if not r[3] and not r[4]], dtype=object); gt = STRtree(gw)
    cg = np.asarray([r[0] for r in road if r[1] <= 7 and not r[3] and not r[4]], dtype=object); cgt = STRtree(cg)
    RO = S['ROADS']; rid = {id(r[0]): k for k, r in enumerate(RO)}
    br = [r for r in road if r[3] and r[1] <= 6]
    bg = np.asarray([r[0] for r in br], dtype=object); bt = STRtree(bg) if len(bg) else None
    def half(r):
        k = rid.get(id(r[0]))
        return RO[k][3] / 2 if k is not None else width_of(r[1], r[2], r[12], r[7], r[8], r[9], r[15]) / 2
    bh = np.array([half(r) for r in br])
    st = STRtree(S['STATIONS']) if S.get('STATIONS') else None
    bl = STRtree(S['BLD']) if S.get('BLD') else None
    xw = {}; n = collections.Counter()

    def lay_(v):
        v = str(v or '0').split(';')[0].strip()
        try: return int(float(v))
        except ValueError: return 0

    def crossing_way(h, P):   # how far from P the nearest way on the ground crosses track h
        if h not in xw:
            q = gt.query(RG[h], predicate='intersects')
            pts = shapely.get_coordinates(shapely.intersection(gw[q], RG[h])) if len(q) else np.zeros((0, 2))
            xw[h] = shapely.multipoints(pts) if len(pts) else None
        return float(shapely.distance(xw[h], P)) if xw[h] is not None else math.inf

    def direction(g, P):
        s0 = shapely.line_locate_point(g, P); a = shapely.get_coordinates(shapely.line_interpolate_point(g, [max(s0 - 3, 0), s0 + 3]))
        return a[1] - a[0]

    def in_street(h, P):   # light rail along a carriageway or pedestrian street
        u = direction(RG[h], P); cos = math.cos(math.radians(RAIL_ALONG_DEG))
        for q in cgt.query(P, predicate='dwithin', distance=RAIL_ALONG).tolist():
            t = direction(cg[q], P)
            if abs(t @ u) / max(np.hypot(*t) * np.hypot(*u), 1e-9) > cos: return True
        return False

    def way(Ln):
        s = Ln.src
        return WAY.get(s[1]) if len(s) > 1 and isinstance(s[1], (int, np.integer)) else None

    def structure(Ln):
        why = set(); w = way(Ln)
        if Ln.a.get('bridge') or Ln.z[0] == 'd': why.add('bridge')
        if Ln.a.get('tunnel') or Ln.z[0] == 't': why.add('tunnel')
        if w is not None:
            if w[3]: why.add('bridge')
            if w[5] not in ('', '0'): why.add('layer')
            if w[16][1].get('level', '') not in ('', '0'): why.add('level')
        return why

    def end_layer(Ln):
        w = way(Ln)
        return lay_(w[5]) if w is not None and Ln.src[0] in ('w', 'f', 'r', 'x', 'c', 'j') else 0

    def end_level(Ln):
        w = way(Ln); v = w[16][1].get('level', '') if w is not None else ''
        return None if v in ('', None) else lay_(v)

    def covered(Ln):
        w = way(Ln)
        return w is not None and w[16][1].get('covered', 'no') not in ('no', '')

    def judge(seg, L, T):
        hs = [h for h in rt.query(seg, predicate='intersects').tolist() if shapely.crosses(RG[h], seg)]
        xs = [(h, shapely.get_coordinates(shapely.intersection(RG[h], seg))) for h in hs if RL[h][1] in RAIL_HEAVY]
        xs = [(h, pts) for h, pts in xs if len(pts)]
        hv = [(h, pts) for h, pts in xs if not (RL[h][1] == 'light_rail' and in_street(h, shapely.points(pts[0])))]
        if not hv:
            if hs: n['a tram or light rail in a street'] += 1
            return None
        if max(crossing_way(h, shapely.points(pts[0])) for h, pts in hv) <= RAIL_NEAR: n['a mapped crossing'] += 1; return None
        p, tp = shapely.get_coordinates(seg)
        why = structure(L) | structure(T)
        if st is not None and any(len(st.query(shapely.points(q), predicate='within')) for q in (p, tp)): why.add('station building')
        group = 'the rest'
        if why:
            if why & {'bridge', 'tunnel'}: n['an end on a bridge or in a tunnel'] += 1; return None
            if 'layer' in why and {end_layer(L), end_layer(T)} - {lay_(RL[h][2]) for h, _ in xs}: n['an end on another layer'] += 1; return None
            if 'station building' in why: n["an end in a station's building"] += 1; return None
            lv = [v for v in (end_level(L), end_level(T)) if v is not None]
            if not (lv and min(lv) < 0): n['a level above the ground'] += 1; return None
            group = 'level below ground'
        mid = shapely.points((p + tp) / 2)
        if bl is not None and len(bl.query(mid, predicate='intersects')): n[f'{group}: kept, its middle in a building'] += 1; return None
        if L.src[0] in OWN_STREET and T.src[0] in OWN_STREET: n[f"{group}: kept, the bake's own street lines"] += 1; return None
        if bt is not None and not covered(L) and not covered(T):
            for h, pts in xs:
                for x in pts:
                    P = shapely.points(x); q = bt.query(P, predicate='dwithin', distance=RAIL_BRIDGE + float(bh.max()))
                    if len(q) and (shapely.distance(bg[q], P) - bh[q] <= RAIL_BRIDGE).any():
                        n[f'{group}: kept, under a road bridge'] += 1; return None
        n[f'{group}: refused'] += 1
        return group
    judge.n = n
    return judge


# ------------------------------------------------------------------ links: cut, lifted, joined, and packed into tiles
NET = FIN = None    # the network being finished and its pieces, global so that forked workers share them
PIECE = 450.0       # a line is cut into links of at most this many metres on the map (the contract allows 500 along the walk)
SNAP = 0.08         # link ends this close at the same level are one node


def ground_split(c):
    """Polyline c with a vertex added wherever it crosses a ground cell's edge or diagonal (the drawn ground's planes,
    conform.tri), and which vertices are its own."""
    CELL, ox, on = S['CELL'], S['GX0'], S['GN0']
    u, w = (c[:, 0] - ox) / CELL, (c[:, 1] - on) / CELL
    K, T = [np.arange(len(c), dtype=float)], [np.zeros(len(c))]
    for g in (u, w, u + w):
        g0, g1 = g[:-1], g[1:]; lo, hi = np.minimum(g0, g1), np.maximum(g0, g1)
        first = np.floor(lo) + 1; n = np.maximum(0, np.ceil(hi) - first).astype(int)
        if not n.sum(): continue
        k = np.repeat(np.arange(len(g0)), n); v = np.repeat(first, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
        t = (v - g0[k]) / (g1[k] - g0[k]); ok = (t > 1e-9) & (t < 1 - 1e-9)
        K.append(k[ok].astype(float)); T.append(t[ok])
    k, t = np.concatenate(K), np.concatenate(T); o = np.lexsort((t, k)); k, t = k[o], t[o]
    keep = np.concatenate([[True], (np.diff(k) != 0) | (np.diff(t) > 1e-9)]); k, t = k[keep].astype(int), t[keep]
    nxt = np.minimum(k + 1, len(c) - 1)
    return c[k] + (c[nxt] - c[k]) * t[:, None], t == 0


def densify(c, step):
    out, fl = [c[:1]], [True]
    for k in range(len(c) - 1):
        n = int(np.hypot(*(c[k + 1] - c[k])) // step)
        if n: t = np.arange(1, n + 1) / (n + 1); out.append(c[k] + np.outer(t, c[k + 1] - c[k])); fl += [False] * n
        out.append(c[k + 1:k + 2]); fl.append(True)
    return np.concatenate(out), np.array(fl)


def dp_keep(s, h, fixed, tol):
    """Which points of a height profile (s along, h) to keep so that the rest lie within tol of it; the fixed ones always."""
    keep = fixed.copy(); idx = np.flatnonzero(fixed); stack = list(zip(idx[:-1], idx[1:]))
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        t = (s[a + 1:b] - s[a]) / max(s[b] - s[a], 1e-9); e = np.abs(h[a + 1:b] - (h[a] + t * (h[b] - h[a])))
        j = int(np.argmax(e))
        if e[j] > tol: m = a + 1 + j; keep[m] = True; stack += [(a, m), (m, b)]
    return keep


def deck_height(k, off, c):
    """The deck's height at points c, in order along a line: each found where it lies along the deck's road, followed
    along it, so that a line on a ramp that turns back over itself (a spiral) is not taken to the loop above or below."""
    s_, p_, z_ = S['PROF'][('r', k)]; g = S['ROADS'][k][0]
    d = shapely.line_locate_point(g, shapely.points(c))
    if len(c) > 1:
        st = np.hypot(*np.diff(np.asarray(c)[:, :2], axis=0).T); R = 2 * st + 0.5; ok = np.abs(np.diff(d)) <= R
        if not ok.all():   # from the longest run of points that agree (a loop's first point may be at its start or its end)
            from shapely.ops import substring
            best, a, run = (0, 0), 0, 0
            for i, v in enumerate(ok):
                run = run + 1 if v else 0
                if run > best[0]: best = (run, i + 1 - run)
            a = best[1]
            for i, j in [(i, i - 1) for i in range(a + 1, len(d))] + [(i, i + 1) for i in range(a - 1, -1, -1)]:
                r = R[min(i, j)]
                if abs(d[i] - d[j]) > r:
                    lo, hi = max(0.0, d[j] - r), min(g.length, d[j] + r)
                    d[i] = lo + substring(g, lo, hi).project(shapely.Point(c[i][:2]))
    return np.interp(d, s_, z_) + off


def lift(c, z):
    """(east, north) points -> (east, north, height): on the drawn ground (or a deck), with a vertex wherever the line would
    otherwise stray from it by more than TOL."""
    if z[0] == 'd':
        d, fixed = densify(c, DECK_STEP); h = deck_height(z[1], z[2], d)
    else:
        d, fixed = ground_split(c); h = up16(height(d[:, 0], d[:, 1]))
    keep = dp_keep(cum(d), h, fixed, TOL)
    return np.column_stack([d[keep], h[keep]])


def drawn_height(z, c):
    """The height of what a line is drawn on at points c: the ground as drawn, or the deck."""
    return deck_height(z[1], z[2], c) if z[0] == 'd' else up16(height(c[:, 0], c[:, 1]))


def pieces_of(i):
    """Line i cut at its split points, then into pieces of at most PIECE metres: [(i, index, (east, north, height) points)]."""
    L = NET.lines[i]; c = L.c; s = cum(c)
    cuts = [(0.0, tuple(c[0])), (float(s[-1]), tuple(c[-1]))]
    if L.splits:
        P = np.array([p for _, p in L.splits]); d = shapely.line_locate_point(shapely.linestrings(c), shapely.points(P))
        cuts += [(float(dd), p) for dd, (_, p) in zip(d, L.splits) if 0.05 < dd < s[-1] - 0.05]
    cuts.sort(key=lambda t: t[0]); keep = [cuts[0]]
    for d, p in cuts[1:-1]:
        if d - keep[-1][0] >= 0.05 and s[-1] - d >= 0.05: keep.append((d, p))
    keep.append(cuts[-1])
    out = []
    for (a, pa), (b, pb) in zip(keep, keep[1:]):
        n = max(1, int(math.ceil((b - a) / PIECE)))
        while True:   # on steep drawn ground (a cliff's edge) a piece's length up and down can pass the contract's 500 m
            ps = []
            for j in range(n):
                a_, b_ = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
                sub = cut(c, s, a_, b_, pa if j == 0 else None, pb if j == n - 1 else None)
                if cum(sub)[-1] < 0.05: continue
                ps.append(lift(sub, L.z))
            longest = max((float(np.hypot.reduce(np.diff(q, axis=0), axis=1).sum()) for q in ps), default=0.0)
            if longest <= PIECE: break
            n = int(math.ceil(n * longest / PIECE))
        out += [(i, len(out) + k, q) for k, q in enumerate(ps)]
    return out


def _pieces(chunk): return [p for i in chunk for p in pieces_of(i)]


def pool_map(fn, items, chunk):
    jobs = [items[j:j + chunk] for j in range(0, len(items), chunk)]
    from multiprocessing import get_context
    with get_context('fork').Pool(min(16, os.cpu_count() or 4)) as p:
        return [x for part in p.imap(fn, jobs) for x in part]


def land_of(mids):
    """The land use under each point, as LAND names: the area drawn on top there (bake.py's painter's order), passing over
    small things (car parks, pitches, verges)."""
    skip = {'parking', 'pitch', 'playground', 'pool', 'track', 'construction', 'grass', 'apron'}
    A = [(g, c) for g, c in S['AREAS'] if c in LAND_OF and c not in skip]
    out = np.full(len(mids), len(LAND) - 1)
    if not A or not len(mids): return out
    order = np.array([S['area_order'].index(c) for g, c in A]); grp = np.array([LAND.index(LAND_OF[c]) for g, c in A])
    pi, ai = STRtree([g for g, c in A]).query(shapely.points(mids), predicate='within')
    best = np.full(len(mids), -1)
    for p_, a_ in zip(pi, ai):
        if best[p_] < 0 or order[a_] > order[best[p_]]: best[p_] = a_
    has = best >= 0; out[has] = grp[best[has]]
    return out


def week(mode, kind, land, allowed):
    v = DEFAULT_WEEK.get((mode, kind), (0,) * len(LAND))[land] if allowed else 0
    return {'volume': ptile.volume_code(v), 'class': 0, 'tide': 128, 'basis': 'representative', 'source': 0}


def finish(net, inside=None):
    """The links of the network, by tile: {(tx, ty): [link]}. inside(tx, ty) says which tiles to keep (development)."""
    global NET, FIN
    NET = net; n = len(net.lines)
    P = pool_map(_pieces, list(range(n)), 400) if n > 4000 else _pieces(list(range(n)))
    log('pieces', len(P))
    # ends within SNAP of one another are one node: one point, at one height (a deck's over the ground's over a tunnel's)
    E = np.array([p[2][e, :2] for p in P for e in (0, -1)])
    lv = [level(net.lines[p[0]]) for p in P for _ in (0, 1)]
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    pr = cKDTree(E).query_pairs(SNAP, output_type='ndarray').reshape(-1, 2)
    _, lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(E), len(E))), directed=False)
    root = np.full(lab.max() + 1, len(E)); np.minimum.at(root, lab, np.arange(len(E))); root = root[lab]   # each node's first end
    Z = np.array([p[2][e, 2] for p in P for e in (0, -1)])
    pri = np.array([2 if isinstance(l, tuple) else 1 if l == 'g' else 0 for l in lv])
    o = np.lexsort((Z, pri, lab)); last = np.ones(len(o), bool); last[:-1] = lab[o][1:] != lab[o][:-1]
    top = np.empty(lab.max() + 1); top[lab[o][last]] = Z[o][last]
    NZ = top[lab]   # each end's node height: the highest of the ends of the highest kind (deck, ground, tunnel) there
    tp = np.empty(lab.max() + 1, int); tp[lab[o][last]] = pri[o][last]; NP = tp[lab]   # and that kind
    NK = {}   # what each node is (a station, stop or wharf), from any of its ends
    if net.kind_at:
        ek = np.round(E * 16).astype(np.int64); ek = ek[:, 0] * (1 << 32) + ek[:, 1]
        kk = {kx * (1 << 32) + ky: v for (kx, ky), v in net.kind_at.items()}
        for a in np.flatnonzero(np.isin(ek, np.fromiter(kk.keys(), np.int64))): NK[root[a]] = kk[int(ek[a])]
    mids = np.array([p[2][len(p[2]) // 2, :2] for p in P]); land = land_of(mids)
    FIN = (P, E, root, NZ, NP, land, inside, NK)
    parts = pool_map(_links, list(range(len(P))), 2000) if len(P) > 20000 else _links(list(range(len(P))))
    tiles = collections.defaultdict(list); chk = collections.Counter(); worst = []
    for t, a, dev in parts:
        tiles[t].append(a)
        r = a.pop('ramp')
        if r: chk['links that rise to meet a deck' if r == 'deck' else 'links that rise or fall to meet a line at another height'] += 1; continue
        if dev > 0.3: chk['links more than 0.3 m from what they are drawn on'] += 1; worst.append((round(dev, 2), a['src']))
        chk['largest distance from what a link is drawn on, cm'] = max(chk['largest distance from what a link is drawn on, cm'], int(round(dev * 100)))
    if BELOW_FLAG and 'road' in S:
        net.report['below'] = below_street(tiles); net.stats.update({f'below: {k}': v for k, v in net.report['below'].items()})
    if COVERED_BIT and 'road' in S:
        net.report['covered'] = covered_street(tiles); net.stats.update({f'covered: {k}': v for k, v in net.report['covered'].items()})
    if TWINS: net.report['twins'] = drop_twins(tiles); net.stats.update({f'twins: {k}': v for k, v in net.report['twins'].items()})
    # an id is unique within its tile
    clash = 0
    for t, ls in tiles.items():
        seen = set()
        for a in ls:
            salt = 0
            while a['id'] in seen: salt += 1; a['id'] = h31(*a['src'], a['id'], salt); clash += 1
            seen.add(a['id'])
    nl = sum(len(v) for v in tiles.values())
    log('links', nl, 'in', len(tiles), 'tiles; ids changed for a clash', clash, '; ground check', dict(chk), sorted(worst)[-5:])
    net.stats.update(links=nl, clashes=clash, **chk)
    return tiles


TWINS = True        # one piece drawn twice is one link: the less particular twin dropped, its facts carried (`drop_twins`)
TWIN_NEAR = 0.05    # metres: two walking links on the same two nodes whose lines lie this near in plan (Hausdorff) are twins
KIND_ORDER = ('crossing', 'footpath', 'mall', 'steps', 'path', 'track', 'shared', 'cycleway', 'lane', 'street')   # M's, most particular first
CROSSING_ORDER = (None, 'unmarked', 'marked', 'signalised')


def drop_twins(tiles):
    """In {tile: [link]}, before the ids are made unique and before `push_gaps`: of each set of walking links on the same two
    nodes whose lines lie within TWIN_NEAR of one another, the one of the most particular kind (KIND_ORDER), then the least
    id, is kept and the others dropped, their facts carried onto it: riding (with its week and its direction) where the kept
    link has none; both directions where either is two-way (a walk-only twin riders would walk across, `pushed`, is) or the
    two run opposite ways; the higher of mapped, lit and
    sealed; covered at the street, where the kept link has no tunnel flag; the higher kind of crossing; a mapped way's width. -> a report, counted by what was carried"""
    rep = collections.Counter()
    def rank(a): return (KIND_ORDER.index(a['kind']) if a['kind'] in KIND_ORDER else len(KIND_ORDER), a['id'])
    for t, ls in list(tiles.items()):
        by = collections.defaultdict(list)
        for k, a in enumerate(ls):
            if a['walk'] and a['ends'][0] != a['ends'][1]: by[(min(a['ends']), max(a['ends']))].append(k)
        drop = set()
        for ks in by.values():
            if len(ks) < 2: continue
            G = [shapely.linestrings(np.asarray(ls[k]['line'])[:, [0, 2]]) for k in ks]; up = list(range(len(ks)))
            def find(x):
                while up[x] != x: x = up[x]
                return x
            for i in range(len(ks)):
                for j in range(i + 1, len(ks)):
                    if shapely.hausdorff_distance(G[i], G[j]) <= TWIN_NEAR: up[find(j)] = find(i)
            sets = collections.defaultdict(list)
            for i in range(len(ks)): sets[find(i)].append(ks[i])
            for cl in sets.values():
                if len(cl) < 2: continue
                K = ls[min(cl, key=lambda k: rank(ls[k]))]
                for k in cl:
                    if ls[k] is not K: carry_twin(K, ls[k], rep); drop.add(k)
        if drop: tiles[t] = [a for k, a in enumerate(ls) if k not in drop]
        rep['links dropped'] += len(drop)
    log('twins: one piece drawn twice, the lesser dropped', dict(rep))
    return dict(rep)


def pushed(L):
    """Whether `push_gaps` would open walk-only link L both ways, as it does any such link of at most PUSH_M whose two ends a
    riding link meets, as a ridden twin's do. The twins' pass runs before it, so it reads such a twin as ridden both ways."""
    return (L['walk'] and not L['ride'] and (PUSH_STEPS or L['kind'] != 'steps')
            and float(ptile.along(np.asarray(L['line']))[-1]) <= PUSH_M)


def carry_twin(K, D, rep):
    """Carries onto K, the twin kept, what D, the twin dropped, has and K has not (`drop_twins`). A walk-only twin that riders
    would walk across both ways (`pushed`) counts as two-way: kept, it is ridden both ways; dropped, its directions are carried."""
    if D['ride'] and not K['ride']:
        two = not D['oneway'] or pushed(K)
        K.update(ride=True, oneway=not two, rideWeek=D['rideWeek']); rep['riding carried'] += 1
        if D['oneway'] and two: rep['both directions carried, the kept twin walked across'] += 1
        if K['oneway'] and list(D['ends']) != list(K['ends']):   # ridden one way: the kept link is turned to run that way
            K['line'] = np.asarray(K['line'])[::-1].copy(); K['ends'] = list(K['ends'])[::-1]
            if K.get('nodes') is not None: K['nodes'] = list(K['nodes'])[::-1]
            rep['turned to run the way it is ridden'] += 1
    elif K['ride'] and K['oneway'] and (D['ride'] and (not D['oneway'] or list(D['ends']) != list(K['ends'])) or pushed(D)):
        K['oneway'] = False; rep['both directions carried'] += 1
    for f in ('lit', 'sealed'):
        if D.get(f) and not K.get(f): K[f] = True; rep[f'{f} carried'] += 1
    if D.get('covered') and not K.get('covered') and not K['tunnel']: K['covered'] = True; rep['covered carried'] += 1
    if D['mapped'] > K['mapped']: K['mapped'] = D['mapped']; rep['mapped carried'] += 1
    if K['kind'] == 'crossing' and CROSSING_ORDER.index(D.get('crossing')) > CROSSING_ORDER.index(K.get('crossing')):
        K['crossing'] = D['crossing']; rep['kind of crossing carried'] += 1
    if D['src'][0] == 'w' and K['src'][0] != 'w' and D.get('width') is not None and D.get('width') != K.get('width'):
        K['width'] = D['width']; rep["mapped way's width carried"] += 1


def piece_id(src, line):
    """A link's id: its source with where it is drawn, its two ends and its length in plan, on the tiles' 1/16 m grid. A piece
    drawn the same in two bakes keeps its id; a piece that changes (a join cuts its line, its line is laid otherwise) gets
    a new one, and no id moves to another piece, as it did while the id was the piece's index along its line."""
    pl = line[:, [0, 2]]
    return h31(*src, *(int(v) for v in np.round(pl[0] * 16)), *(int(v) for v in np.round(pl[-1] * 16)),
               int(round(float(np.hypot.reduce(np.diff(pl, axis=0), axis=1).sum()) * 16)))


def _links(idx):
    """Links for pieces idx: [((tx, ty), link, its largest distance from what it is drawn on)]."""
    P, E, root, NZ, NP, land, inside, NK = FIN; out = []

    def snapped(c3, relift=False):
        c3 = c3.copy(); ramp = False
        for e, a in ((0, 2 * j), (-1, 2 * j + 1)): c3[e, :2] = E[root[a]]
        if relift: c3 = lift(c3[:, :2], L.z)
        for e, a in ((0, 2 * j), (-1, 2 * j + 1)):
            dz = NZ[a] - c3[e, 2]
            if abs(dz) > 1e-6:
                if abs(dz) > 0.05:   # a line that meets a deck (or a line higher or lower) rises or falls to it over its last 30 m
                    s = cum(c3[:, :2]); t = s if e == 0 else s[-1] - s
                    c3[:, 2] += dz * np.clip(1 - t / min(30.0, max(s[-1], 1e-6)), 0, 1)
                    ramp = 'deck' if NP[a] == 2 and level(L) == 'g' else 'other'
                c3[e, 2] = NZ[a]
        q = np.round(c3 * 16) / 16
        line = np.column_stack([q[:, 0], q[:, 2], -q[:, 1]])
        return line[np.concatenate([[True], np.abs(np.diff(line, axis=0)).sum(1) > 0])], ramp

    def strays(line):   # how far it strays from what it is drawn on (the ground, or the deck), every CHECK_STEP metres
        pl = line[:, [0, 2]] * [1, -1]; s = cum(pl)
        ss = np.unique(np.concatenate([np.arange(0, s[-1], DECK_STEP if L.z[0] == 'd' else CHECK_STEP), [s[-1]]]))
        pts = at(pl, s, ss); zl = np.interp(ss, s, line[:, 1])
        return float(np.abs(zl - drawn_height(L.z, pts)).max())
    for j in idx:
        i, pi, c3 = P[j]; L = NET.lines[i]
        line, ramp = snapped(c3)
        if len(line) < 2: continue
        tx, ty = ptile.tile_of(line)
        if inside is not None and not inside(tx, ty): continue
        dev = strays(line)
        if dev > 0.25 and not ramp:   # an end moved onto its node, on steep ground: lay the line on the ground again
            l2, r2 = snapped(c3, True)
            if len(l2) >= 2 and not r2:
                d2 = strays(l2)
                if d2 < dev and ptile.tile_of(l2) == (tx, ty): line, dev = l2, d2
        k0 = h31(*(int(v) for v in np.round(line[0] * 16))); k1 = h31(*(int(v) for v in np.round(line[-1] * 16)))
        a = dict(L.a); kd = a['kind']; room_at(a, line)
        a.update(id=piece_id(L.src, line), ends=[k0, k1], line=line, src=L.src, ramp=ramp,
                 nodes=[NK.get(root[2 * j]), NK.get(root[2 * j + 1])],
                 walkWeek=week('walk', kd, land[j], a['walk']), rideWeek=week('ride', kd, land[j], a['ride']))
        out.append(((tx, ty), a, dev))
    return out


# ------------------------------------------------------------------ the edges of service ways with a path beside them
class WalkGraph:
    """The walking network of a Net's lines as `finish` will cut them into links: each walking line cut at its split points,
    ends within SNAP of one another one node, without the cuts every PIECE metres, lengths on the map. Pieces may be taken
    away (gone) and added (a line's piece cut in two where a join meets it, a join): the network as built stays walkable
    apart (`reach` with orig)."""

    def __init__(g, net):
        from scipy.spatial import cKDTree
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        W = [i for i, L in enumerate(net.lines) if L.a['walk']]
        sp = [i for i in W if net.lines[i].splits]; loc = {}
        if sp:
            cs = [net.lines[i].c for i in sp]
            G = shapely.linestrings(np.concatenate(cs), indices=np.repeat(np.arange(len(sp)), [len(c) for c in cs]))
            own = np.repeat(np.arange(len(sp)), [len(net.lines[i].splits) for i in sp])
            d = shapely.line_locate_point(G[own], shapely.points(np.array([p for i in sp for _, p in net.lines[i].splits])))
            o = 0
            for i in sp: m = len(net.lines[i].splits); loc[i] = d[o:o + m]; o += m
        LINE, LO, HI, E = [], [], [], []
        g.of_line = {}
        for i in W:
            L = net.lines[i]; c = L.c; tot = float(cum(c)[-1])
            cuts = [(0.0, (float(c[0, 0]), float(c[0, 1]))), (tot, (float(c[-1, 0]), float(c[-1, 1])))]
            if L.splits: cuts += [(float(dd), p) for dd, (_, p) in zip(loc[i], L.splits) if 0.05 < dd < tot - 0.05]
            cuts.sort(key=lambda t: t[0]); keep = [cuts[0]]
            for d_, p in cuts[1:-1]:
                if d_ - keep[-1][0] >= 0.05 and tot - d_ >= 0.05: keep.append((d_, p))
            keep.append(cuts[-1])
            g.of_line[i] = list(range(len(LINE), len(LINE) + len(keep) - 1))
            for (a, pa), (b, pb) in zip(keep, keep[1:]): LINE.append(i); LO.append(a); HI.append(b); E.append(pa); E.append(pb)
        E = np.array(E, float).reshape(-1, 2)
        pr = cKDTree(E).query_pairs(SNAP, output_type='ndarray').reshape(-1, 2)
        nn, lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(E), len(E))), directed=False)
        g.nn = nn; g.A, g.B = lab[0::2].tolist(), lab[1::2].tolist()
        g.LEN = (np.array(HI) - np.array(LO)).tolist(); g.LINE, g.LO, g.HI = LINE, LO, HI
        g.XY = np.zeros((nn, 2)); g.XY[lab] = E; g.XYx = {}
        g.nb = len(LINE)
        # a piece whose two ends are one node is a loop link (a turning circle drawn as one way) if a point of it stands off the
        # node; if none does (a piece shorter than SNAP, or nearly so), it is no link: `finish` draws nothing of it
        loop = []
        for k in np.flatnonzero(lab[0::2] == lab[1::2]).tolist():
            c = net.lines[LINE[k]].c; s = cum(c); inner = c[(s > LO[k] + 1e-6) & (s < HI[k] - 1e-6)]
            if not len(inner) or float(np.hypot(*(inner - E[2 * k]).T).max()) <= 0.1: loop.append(k)
        loop = np.array(loop, int); nl = np.setdiff1d(np.arange(len(LINE)), loop)
        ends = np.concatenate([lab[0::2][nl], lab[1::2][nl]]); lk = np.concatenate([nl, nl])
        o = np.argsort(ends, kind='stable'); g.lk = lk[o]; g.ptr = np.searchsorted(ends[o], np.arange(nn + 1))
        g.deg0 = np.diff(g.ptr)
        g.mark = np.zeros(nn, bool)
        if net.kind_at and len(E):
            ek = np.round(E * 16).astype(np.int64); ek = ek[:, 0] * (1 << 32) + ek[:, 1]
            kk = np.fromiter((kx * (1 << 32) + ky for kx, ky in net.kind_at), np.int64)
            g.mark[lab[np.isin(ek, kk)]] = True
        g.gone = set(loop.tolist()); g.extra = {}; g.LV = {}; g.Z = {}; g.SRC = {}

    def xy(g, u): return g.XY[u] if u < g.nn else g.XYx[u]

    def at(g, u, skip=()):
        out = [k for k in g.lk[g.ptr[u]:g.ptr[u + 1]].tolist() if k not in g.gone and k not in skip] if u < g.nn else []
        if u in g.extra: out += [k for k in g.extra[u] if k not in g.gone and k not in skip]
        return out

    def add(g, a, b, length, line=-1, lo=0.0, hi=0.0):
        k = len(g.A); g.A.append(a); g.B.append(b); g.LEN.append(length); g.LINE.append(line); g.LO.append(lo); g.HI.append(hi)
        g.extra.setdefault(a, []).append(k); g.extra.setdefault(b, []).append(k); return k

    def node_on(g, i, d, p):
        """The node at distance d along line i (at point p), the line's piece there cut in two if no node is within 0.05 m:
        -> (node, the pieces made, the piece cut), or None where the line has no piece there now."""
        for j, k in enumerate(g.of_line.get(i, ())):
            if k in g.gone or not g.LO[k] - 1e-6 <= d <= g.HI[k] + 1e-6: continue
            if d - g.LO[k] < 0.05: return g.A[k], [], None
            if g.HI[k] - d < 0.05: return g.B[k], [], None
            n = g.nn + len(g.XYx); g.XYx[n] = np.asarray(p, float)
            k1 = g.add(g.A[k], n, d - g.LO[k], i, g.LO[k], d); k2 = g.add(n, g.B[k], g.HI[k] - d, i, d, g.HI[k])
            g.gone.add(k); g.of_line[i] = g.of_line[i][:j] + [k1, k2] + g.of_line[i][j + 1:]
            return n, [k1, k2], k
        return None

    def reach(g, u0, cutoff, skip=(), orig=False, pred=None):
        """Walking distances from node u0 out to cutoff metres, without the pieces in skip; orig: on the network as built."""
        import heapq
        dist = {u0: 0.0}; h = [(0.0, u0)]; A, B, LEN, lk, ptr = g.A, g.B, g.LEN, g.lk, g.ptr
        if orig and u0 >= g.nn: return dist
        while h:
            d, u = heapq.heappop(h)
            if d > dist[u]: continue
            for k in (lk[ptr[u]:ptr[u + 1]].tolist() if orig else g.at(u, skip)):
                v = B[k] if A[k] == u else A[k]; nd = d + LEN[k]
                if nd <= cutoff and nd < dist.get(v, math.inf):
                    dist[v] = nd; heapq.heappush(h, (nd, v))
                    if pred is not None: pred[v] = k
        return dist


JOIN_TO = ('w', 'f', 'j', 'x', 'c')   # the lines a join may end on: mapped paths, footpaths, crossings, corners
JOIN_GRAZE = 2.5   # metres of a join that may lie inside a building: a corner it clips, the overhang over a passage's mouth


def joiner(net, g, CW, ways, bld, nowalk=None, where='joiner'):
    """A finder of joins, as `join_loose` joins a loose end: from a node of g to a walking line a walker would take there
    (JOIN_TO), at the level of the line the node is left on: the nearest within reach of it, or, beside a way (way: its
    middle line and half width), the nearest the footpath test's probe across the way at the node's place finds, from
    COVER_BAND[0] inside its edge to COVER_BAND[1] beyond it, on either side; never one the node is on already, nor one at the
    far end of the piece it is left on (the same dead end), nor across a street's carriageway (classes up to 5, as
    `join_loose` will not), through a building (JOIN_GRAZE), or, on the ground, across what a walker cannot step across
    (nowalk: `no_walk`'s tracks, water and barriers). -> join(u, k: the piece u is left on,
    reach, way, only: which lines may be met) -> (line, distance along it, point, metres) or None. join.refused lists the
    joins refused for crossing one of nowalk that would have been laid without it: (from, to, the kinds crossed, whether
    another join was laid instead)"""
    TI = [i for i, L in enumerate(net.lines) if L.a['walk'] and L.src[0] in JOIN_TO]
    TG = np.array([shapely.linestrings(net.lines[i].c) for i in TI], dtype=object)
    TT = STRtree(TG) if len(TG) else None
    cw = [shapely.linestrings(ways[i]) for i, f in enumerate(CW) if f['c'] <= 5 and not f['deck'] and not f['tn']]
    ct = STRtree(cw) if cw else None
    BA = np.asarray(bld, dtype=object) if bld is not None and len(bld) else None
    bt = STRtree(BA) if BA is not None else None
    NG = np.asarray([x[0] for x in nowalk], dtype=object) if nowalk else None
    nt = STRtree(NG) if NG is not None else None
    if NG is not None: shapely.prepare(NG)
    refused = []

    def lv(k): return g.LV[k] if k in g.LV else level(net.lines[g.LINE[k]])

    def join(u, k, reach, way=None, only=None):
        lvu = lv(k)
        if isinstance(lvu, tuple) or TT is None: return None   # not from a bridge's deck
        up = np.asarray(g.xy(u), float); P = shapely.points(up); cands = []
        for gi in TT.query(P, predicate='dwithin', distance=reach).tolist():
            cands.append((float(shapely.distance(TG[gi], P)), gi, None))
        if way is not None:
            mid, h = way; c = shapely.get_coordinates(mid); sc = cum(c); s_ = float(shapely.line_locate_point(mid, P))
            q = min(max(int(np.searchsorted(sc, s_, 'right')) - 1, 0), len(c) - 2)
            d_ = c[q + 1] - c[q]; d_ = d_ / max(float(np.hypot(*d_)), 1e-9); nm = np.array([-d_[1], d_[0]]); p = at(c, sc, np.array([s_]))[0]
            for sg in (1, -1):
                pr = shapely.linestrings([p + nm * sg * max(h + COVER_BAND[0], COVER_MID), p + nm * sg * (h + COVER_BAND[1])])
                for gi in TT.query(pr, predicate='intersects').tolist():
                    for hp in shapely.get_coordinates(shapely.intersection(TG[gi], pr)):
                        cands.append((float(np.hypot(*(hp - up))), gi, hp))
        on = {g.LINE[k_] for k_ in g.at(u)}   # the lines u is on already, though their ends there be a few cm off it
        far = np.asarray(g.xy(g.B[k] if g.A[k] == u else g.A[k]), float); res = no = sno = None
        fl = net.lines[g.LINE[k]] if k < len(g.LINE) and g.LINE[k] >= 0 else None   # STOREY_JOINS: the line u is left on
        for dist_, gi, hp in sorted(cands, key=lambda c: (round(c[0], 4), c[1])):
            i = TI[gi]
            if i in on or level(net.lines[i]) != lvu or float(shapely.distance(TG[gi], P)) < 1e-6 or (only is not None and not only(i)): continue
            d = float(shapely.line_locate_point(TG[gi], P if hp is None else shapely.points(hp)))
            fp = shapely.get_coordinates(shapely.line_interpolate_point(TG[gi], d))[0]
            if float(np.hypot(*(fp - far))) < 0.1: continue   # beside the link left, to where it goes: still a dead end
            seg = shapely.linestrings([up, fp])
            if ct is not None and len(ct.query(seg, predicate='crosses')): continue
            if bt is not None:   # a building's corner or the overhang over a passage's mouth it may cross, JOIN_GRAZE at most
                bi = bt.query(seg, predicate='intersects')
                if len(bi) and (shapely.length(shapely.intersection(seg, BA[bi])) >= JOIN_GRAZE).any(): continue
            if not any(k_ not in g.gone and g.LO[k_] - 1e-6 <= d <= g.HI[k_] + 1e-6 for k_ in g.of_line.get(i, ())): continue
            if nt is not None and lvu == 'g':   # a track, water or a barrier between
                x = [h for h in nt.query(seg, predicate='intersects').tolist() if shapely.crosses(NG[h], seg)]
                if x:
                    if no is None: no = (tuple(up), tuple(fp), tuple(sorted({nowalk[h][1] for h in x})))
                    continue
            gp = storey_gap(net, fl, net.lines[i]) if fl is not None else None
            if gp is not None and gp >= STOREY_APART:   # STOREY_JOINS: not to a line drawn storeys away
                if sno is None: sno = (i, fp, gp)
                continue
            res = i, d, fp, float(np.hypot(*(fp - up))); break
        if no is not None: refused.append(no + (res is not None,))
        if sno is not None: storey_note(net, where, fl, net.lines[sno[0]], up, sno[1], sno[2], instead=res is not None)
        return res
    join.refused = refused
    return join, lv


def across_joiner(net, g, bld, nowalk=None):
    """ALONG_DROP's joiner: from a node of g left a dead end, across the carriageway (way: its middle line and half width) the
    dropped line lay along, to the nearest walking line (JOIN_TO) at the node's level that a probe from the node meets, each
    probe ALONG_ACROSS degrees off square to the carriageway, either way, reaching the carriageway's width and COVER_BAND[1]
    beyond; never one the node is on already, nor one at the far end of the piece it is left on, nor through a building
    (JOIN_GRAZE) or across what a walker cannot step across (nowalk). It may cross the carriageway: it is a crossing.
    -> (join(u, k, reach, way) -> (line, distance along it, point, metres) or None, lv), as `joiner`'s"""
    TI = [i for i, L in enumerate(net.lines) if L.a['walk'] and L.src[0] in JOIN_TO]
    TG = np.array([shapely.linestrings(net.lines[i].c) for i in TI], dtype=object)
    TT = STRtree(TG) if len(TG) else None
    BA = np.asarray(bld, dtype=object) if bld is not None and len(bld) else None
    bt = STRtree(BA) if BA is not None else None
    NG = np.asarray([x[0] for x in nowalk], dtype=object) if nowalk else None
    nt = STRtree(NG) if NG is not None else None
    refused = []

    def lv(k): return g.LV[k] if k in g.LV else level(net.lines[g.LINE[k]])

    def join(u, k, reach, way=None, only=None):
        lvu = lv(k)
        if isinstance(lvu, tuple) or TT is None or way is None: return None
        up = np.asarray(g.xy(u), float); P = shapely.points(up)
        mid, h = way; c = shapely.get_coordinates(mid); sc = cum(c); s_ = float(shapely.line_locate_point(mid, P))
        q = min(max(int(np.searchsorted(sc, s_, 'right')) - 1, 0), len(c) - 2)
        d_ = c[q + 1] - c[q]; d_ = d_ / max(float(np.hypot(*d_)), 1e-9); L_ = 2 * h + COVER_BAND[1]; cands = []
        for a in ALONG_ACROSS:
            ca, sa = math.cos(math.radians(90 + a)), math.sin(math.radians(90 + a))
            v = np.array([d_[0] * ca - d_[1] * sa, d_[0] * sa + d_[1] * ca])
            for sg in (1, -1):
                pr = shapely.linestrings([up, up + v * sg * L_])
                for gi in TT.query(pr, predicate='intersects').tolist():
                    for hp in shapely.get_coordinates(shapely.intersection(TG[gi], pr)):
                        dd = float(np.hypot(*(hp - up)))
                        if dd > 0.05: cands.append((dd, gi, hp))
        on = {g.LINE[k_] for k_ in g.at(u)}
        far = np.asarray(g.xy(g.B[k] if g.A[k] == u else g.A[k]), float); res = no = None
        for dist_, gi, hp in sorted(cands, key=lambda c_: (round(c_[0], 4), c_[1])):
            i = TI[gi]
            if i in on or level(net.lines[i]) != lvu: continue
            d = float(shapely.line_locate_point(TG[gi], shapely.points(hp)))
            fp = shapely.get_coordinates(shapely.line_interpolate_point(TG[gi], d))[0]
            if float(np.hypot(*(fp - far))) < 0.1: continue
            seg = shapely.linestrings([up, fp])
            if bt is not None:
                bi = bt.query(seg, predicate='intersects')
                if len(bi) and (shapely.length(shapely.intersection(seg, BA[bi])) >= JOIN_GRAZE).any(): continue
            if not any(k_ not in g.gone and g.LO[k_] - 1e-6 <= d <= g.HI[k_] + 1e-6 for k_ in g.of_line.get(i, ())): continue
            if nt is not None and lvu == 'g':
                x = [h_ for h_ in nt.query(seg, predicate='intersects').tolist() if shapely.crosses(NG[h_], seg)]
                if x:
                    if no is None: no = (tuple(up), tuple(fp), tuple(sorted({nowalk[h_][1] for h_ in x})))
                    continue
            res = i, d, fp, float(np.hypot(*(fp - up))); break
        if no is not None: refused.append(no + (res is not None,))
        return res
    join.refused = refused
    return join, lv


def far_ends(g, u, ks):
    """The nodes links ks lead to from node u of WalkGraph g. `unwalk_beside` takes a node with two links or more as built, whose
    links left lead to one node, for a dead end: two lines drawn on one piece (twins, made one link by `drop_twins`) are one
    way on, and a loop back to u (a turning circle) is none. As built it counts links, not the nodes they lead to: a drive's
    two edges drawn to one node are joined, as before, to a path near."""
    return {g.B[k] if g.A[k] == u else g.A[k] for k in ks} - {u}


ALONG_SRC = ('x', 'j', 'c', 'l', 'b', 'k')   # the bake's own crossings, corners and joins (`unwalk_along`)


def along_lines(net, CW, ways):
    """ALONG_DROP's candidates: the walking lines the bake lays itself (ALONG_SRC, not ridden, on the ground, 2 m or longer)
    whose middle and both ends lie ALONG_IN or more inside a carriageway on the ground (its middle line's distance under
    half its width less ALONG_IN), within ALONG_DEG of the carriageway at the middle, with neither end within ALONG_JUNCTION
    of another carriageway's line running 60 degrees or more off it. -> ({(line index, 0): [line index]}, {line index: CW index})"""
    cand = [i for i, L in enumerate(net.lines) if L.src[0] in ALONG_SRC and L.a['walk'] and not L.a['ride'] and L.z[0] == 'g'
            and cum(np.asarray(L.c)[:, :2])[-1] >= 2.0]
    keep = [wi for wi, f in enumerate(CW) if not f['tn'] and not f['deck']]
    if not cand or not keep: return {}, {}
    WG = np.array([shapely.linestrings(ways[wi]) for wi in keep]); HW = np.array([CW[wi]['w'] / 2 for wi in keep]); T = STRtree(WG)
    G = [shapely.linestrings(np.asarray(net.lines[i].c)[:, :2]) for i in cand]
    P = [np.array([shapely.get_coordinates(shapely.line_interpolate_point(g_, f, normalized=True))[0] for f in (0.0, 0.5, 1.0)]) for g_ in G]
    P = np.array(P)                                                     # (n, 3, 2): start, middle, end
    def local(j, pt):   # the direction of carriageway j at the point nearest pt
        d_ = float(shapely.line_locate_point(WG[j], shapely.points(pt)))
        a_ = shapely.get_coordinates(shapely.line_interpolate_point(WG[j], max(d_ - 2, 0)))[0]
        b_ = shapely.get_coordinates(shapely.line_interpolate_point(WG[j], d_ + 2))[0]; v = b_ - a_; return v / max(np.hypot(*v), 1e-9)
    cosd = math.cos(math.radians(ALONG_DEG)); out = {}; wayof = {}
    for n, i in enumerate(cand):
        pts = shapely.points(P[n]); inside = []
        for k in range(3):
            q = T.query(pts[k], predicate='dwithin', distance=float(HW.max()))
            inside.append([j for j in q.tolist() if float(shapely.distance(WG[j], pts[k])) <= HW[j] - ALONG_IN])
        if not all(inside): continue
        j = min(inside[1], key=lambda j_: float(shapely.distance(WG[j_], pts[1])))
        u = local(j, P[n, 1]); v = P[n, 2] - P[n, 0]; v = v / max(np.hypot(*v), 1e-9)
        if abs(float(u @ v)) < cosd: continue
        at_junction = False
        for k in (0, 2):
            for j2 in T.query(pts[k], predicate='dwithin', distance=ALONG_JUNCTION).tolist():
                if j2 != j and abs(float(local(j2, P[n, k]) @ u)) < 0.5: at_junction = True; break
            if at_junction: break
        if not at_junction: out[(i, 0)] = [i]; wayof[i] = keep[j]
    return out, wayof


def one_sides(CW):
    """{way id: the sides of it ('left', 'right', as its riding lines' `_beside` gives them) whose edge ONE_SIDED takes}."""
    return {f['oid']: set(f['one']) for f in CW if f['one']}


def unwalk_beside(net, g, beside, CW, ways, bld=None, nowalk=None, sides_of=None, label='edges of service ways with a mapped path beside them',
                  groups=None, way_of=None, across=False):
    """Takes the walking off the edges of the service ways `footway_beside` found (beside: {way id: under cover}), on the
    network as built (net, and g, its WalkGraph): one side at a time, in order of way id and then side, its riding lines
    together with the lines made to reach them (the connectors from a mapped path, src 'k', the joins of loose ends, 'l',
    and the joins this makes, 'b'). A line that is ridden keeps its riding; one that is not is dropped. Judged on the
    network as built, before any side is dropped:
    - a node that had two or more walking links and would be left with one (a dead end: the next drive's edge, say, where
      the drive goes on) is joined to the path a walker would take there instead (`joiner`): within LOOSE of it, or beside
      the way within its band; where no join can be made, the side keeps its walkers;
    - a side keeps its walkers where a station, stop or wharf stands on a node only its lines reach, or where the walk from a
      node its lines leave walked to any node that was within BESIDE_REACH would be more than BESIDE_DETOUR longer than on
      the network as built.
    Then the walks between all those nodes, each to every other that was within BESIDE_REACH, are measured again with every
    side dropped: where one is more than BESIDE_DETOUR longer, the last side dropped of those on its walk as built keeps its
    walkers, and so on until none is (with any side whose keeping would leave a dead end beside it). A walk from any place
    the rule touches to any other within BESIDE_REACH is then at most BESIDE_DETOUR longer, end to end: such a walk leaves
    the network as built at a node of a dropped side's lines and comes back at another. Lines keep their sources and so
    their links' ids, but for the lines a join meets, cut there.
    -> a report: each side dropped (way, side, under cover, riding lines, metres, connectors, the most a walk lengthens,
    joins) and kept (way, side, why, riding lines, metres, how much longer the walk: None where beyond the search), the
    joins made (way, side, from, to, metres, what they meet), the joins refused for crossing a track, water or a barrier
    (`joiner`'s refused, with the way and side), and how many sides the second pass gave back."""
    rep = {'sides tested': 0, 'dropped': [], 'kept': [], 'joins': [], 'given back': {}, 'refused': []}
    sides = collections.defaultdict(list)
    if groups is not None: sides.update(groups)   # lines of the bake's own, each its own group (`unwalk_along`): no joins, no connectors
    else:
        for i, L in enumerate(net.lines):
            if L.src[0] == 'r' and L.src[1] in beside and L.a['walk'] and (sides_of is None or L.a.get('_beside', {}).get('side') in sides_of.get(L.src[1], ())):
                sides[(L.src[1], L.src[2])].append(i)
    rep['sides tested'] = len(sides)
    if not sides: log(label + ': none'); return rep
    ACR = set()   # the joins laid across a carriageway (src 'y', a crossing)
    if groups is None:
        join, lv = joiner(net, g, CW, ways, bld, nowalk, 'beside')
        WAY = {f['oid']: (shapely.linestrings(ways[i]), f['w'] / 2) for i, f in enumerate(CW) if f['oid'] in beside}
        if across:   # ONE_ACROSS: where none is laid on its own side, across the road
            join0, joinA = join, across_joiner(net, g, bld, nowalk)[0]
            def join(u, k, reach, way=None, only=None):
                r = join0(u, k, reach, way, only); join.last = False
                if r is None:
                    r = joinA(u, k, reach, way); join.last = r is not None
                return r
            join.refused = join0.refused; join.last = False
    else:   # ALONG_DROP: a dead end is joined across the carriageway the line lay along (`across_joiner`)
        join, lv = across_joiner(net, g, bld, nowalk); join.last = True
        WAY = {key[0]: (shapely.linestrings(ways[way_of[key[0]]]), CW[way_of[key[0]]]['w'] / 2) for key in groups}

    def src(k): return net.lines[g.LINE[k]].src if g.LINE[k] >= 0 else g.SRC.get(k, ('b',))

    def walked(u): return bool(g.at(u))
    OWN, dropped, made = {}, {}, {}   # piece -> its side; side -> what was taken; join piece -> its side
    dead_joins = set()

    def longest(t, prev=None):   # the most a walk from t to a node within BESIDE_REACH lengthens, against the network as built
        d0 = g.reach(t, BESIDE_REACH, orig=True); d1 = g.reach(t, BESIDE_REACH + BESIDE_DETOUR); w = 0.0
        for x, a in (prev or {}).items():   # BESIDE_PREV: or against the network as the sides before left it, if shorter there
            if a < d0.get(x, math.inf): d0[x] = a
        for x, a in d0.items():
            if x != t and walked(x): w = max(w, d1.get(x, math.inf) - a)
        return w
    order = sorted(sides)
    for n_, key in enumerate(order):
        oid, side = key
        G = {k for i in sides[key] for k in g.of_line.get(i, ()) if k not in g.gone}
        if not G: continue
        Gn = {g.A[k] for k in G} | {g.B[k] for k in G}
        R = set(G)
        for u in (Gn if groups is None else ()):
            for k in g.at(u):
                if k not in R and src(k)[0] in ('k', 'l', 'b'):
                    R.add(k)
                    if g.LINE[k] >= 0: R |= {q for q in g.of_line[g.LINE[k]] if q not in g.gone}
        nodes = sorted({g.A[k] for k in R} | {g.B[k] for k in R})
        rid = sum(g.LEN[k] for k in G); why, worst = None, 0.0
        if any(u < g.nn and g.mark[u] and not g.at(u, R) for u in nodes): why = 'a station, stop or wharf on it'
        new, cut_, joins = [], [], []
        prev = {u: g.reach(u, BESIDE_REACH) for u in nodes if u < g.nn and walked(u)} if BESIDE_PREV and why is None else {}
        if why is None:
            g.gone |= R
            for u in nodes:
                left = g.at(u)
                if u >= g.nn or g.deg0[u] < 2 or len(far_ends(g, u, left)) != 1: continue
                nr = len(join.refused); j = join(u, left[0], LOOSE, WAY[oid])
                rep['refused'] += [(oid, side) + r for r in join.refused[nr:]]
                if j is None: why = 'a dead end without it'; break
                i, d, fp, ln = j; n, ks, was = g.node_on(i, d, fp)
                kj = g.add(u, n, ln); g.LV[kj] = lv(left[0]); g.SRC[kj] = ('b', oid, 11)
                if getattr(join, 'last', False): ACR.add(kj)
                g.Z[kj] = net.lines[g.LINE[left[0]]].z if g.LINE[left[0]] >= 0 else g.Z[left[0]]
                new += ks + [kj]; cut_ += [(i, was, ks)] if was is not None else []
                joins.append((kj, tuple(g.xy(u)), tuple(fp), i, round(ln, 1)))
            if why is None:
                for t in [u for u in nodes if u < g.nn and walked(u)]:
                    worst = max(worst, longest(t, prev.get(t)))
                    if worst > BESIDE_DETOUR + 1e-6: why = 'a longer walk without it'; break
            if why is not None:   # undo: the cuts first, as a piece cut twice is among the pieces made
                for i, was, ks in reversed(cut_):
                    g.gone.discard(was); L_ = g.of_line[i]; j0 = L_.index(ks[0]); g.of_line[i] = L_[:j0] + [was] + L_[j0 + 2:]
                g.gone -= R; g.gone |= set(new)
        if why:
            rep['kept'].append((oid, side, why, len(G), round(rid, 1), round(worst, 1) if worst < math.inf else None)); continue
        for k in R: OWN[k] = key
        for j in joins: made[j[0]] = key
        dropped[key] = dict(R=R, nodes=nodes, joins=joins, n=n_, G=len(G), rid=rid, worst=worst)

    def give_back(key, why):
        d = dropped.pop(key)
        for k in d['R']:
            OWN.pop(k, None)
            if k not in dead_joins: g.gone.discard(k)
        for j in d['joins']:
            g.gone.add(j[0]); dead_joins.add(j[0]); made.pop(j[0], None)
        rep['given back'][why] = rep['given back'].get(why, 0) + 1
        rep['kept'].append((key[0], key[1], why, d['G'], round(d['rid'], 1), None))
        return d['nodes']
    for rnd in range(50):
        BN = sorted({u for d in dropped.values() for u in d['nodes'] if u < g.nn and walked(u)}); BS = set(BN); back = set()
        for a in BN:
            pred = {}; d0 = g.reach(a, BESIDE_REACH, orig=True, pred=pred)
            tg = [b for b in d0 if b in BS and b != a]
            if not tg: continue
            d1 = g.reach(a, BESIDE_REACH + BESIDE_DETOUR)
            for b in tg:
                if d1.get(b, math.inf) - d0[b] <= BESIDE_DETOUR + 1e-6: continue
                on, v = set(), b
                while v != a:
                    k = pred[v]; v = g.B[k] if g.A[k] == v else g.A[k]
                    if k in OWN: on.add(OWN[k])
                if on: back.add(max(on, key=lambda s_: dropped[s_]['n']))
        if not back: break
        touched = []
        for key in sorted(back): touched += give_back(key, 'a longer walk with the sides near it dropped')
        while touched:   # a side given back may leave a node of a side still dropped a dead end
            more = set()
            for u in touched:
                if u < g.nn and g.deg0[u] >= 2 and len(g.at(u)) == 1:
                    more |= {OWN[k] for k in g.lk[g.ptr[u]:g.ptr[u + 1]].tolist() + g.extra.get(u, []) if k in OWN}
            touched = []
            for key in sorted(more): touched += give_back(key, 'a dead end with a side beside it given back')
    rep['rounds'] = rnd + 1
    # the network itself: the sides' lines lose their walking (or go), and the joins are laid
    gone_lines = set()
    for key, d in sorted(dropped.items()):
        for i in sorted({g.LINE[k] for k in d['R'] if g.LINE[k] >= 0}):
            L = net.lines[i]
            if L.a['ride']: L.a['walk'] = False
            else: gone_lines.add(i)
        for kj, u, fp, i, ln in d['joins']:
            if kj in g.gone: continue
            n = g.B[kj]; p = tuple(float(v) for v in g.xy(n)); T = net.lines[i]
            if n >= g.nn: net.split(i, p)   # a node the join made on the line (one already there is a cut or an end)
            if kj not in ACR: net.add([u, p], attrs('path', True, False, 0), g.Z[kj], ('b', key[0], 11, vk(*u), key[1]))
            elif groups is None: net.add([u, p], attrs('crossing', True, False, 0, crossing='unmarked', width=3.0), g.Z[kj], ('y', key[0], 17, vk(*u), key[1]))
            else: net.add([u, p], attrs('crossing', True, False, 0, crossing='unmarked', width=3.0), g.Z[kj], ('y', net.lines[key[0]].src[1], 16, vk(*u), 0))
            rep['joins'].append((key[0], key[1], u, p, ln, T.a['kind'], T.src[0]))
        rep['dropped'].append((key[0], key[1], beside[key[0]], d['G'], round(d['rid'], 1), len(d['R']) - d['G'], round(d['worst'], 1),
                               sum(1 for j in d['joins'] if j[0] not in g.gone)))
    if gone_lines: net.lines = [L for i, L in enumerate(net.lines) if i not in gone_lines]
    dr = rep['dropped']; dets = sorted(d[6] for d in dr)
    kept_long = {(k[0], k[1]) for k in rep['kept'] if k[2].startswith('a longer walk')}
    summary = {'sides tested': len(sides), 'sides dropped': len(dr), 'ways': len({d[0] for d in dr}),
               'riding pieces no longer walked': sum(d[3] for d in dr),
               'km, in the open and under cover': (round(sum(d[4] for d in dr if not d[2]) / 1000, 2), round(sum(d[4] for d in dr if d[2]) / 1000, 2)),
               'connectors dropped or no longer walked': sum(d[5] for d in dr), 'joins': len(rep['joins']),
               'longer walk without the edge, m (median, 90%, most)': (dets[len(dets) // 2], dets[int(len(dets) * 0.9)], dets[-1]) if dets else None,
               'sides kept': dict(collections.Counter(k[2] for k in rep['kept'])), 'rounds': rep['rounds'],
               'joins refused for a track, water or a barrier between (another laid instead)': (len(rep['refused']), sum(r[-1] for r in rep['refused'])),
               'ways with one side dropped and the other kept for a longer walk': len({d[0] for d in dr} & {k[0] for k in kept_long})}
    log(label + ':', summary); rep['summary'] = summary
    return rep


def join_cut_off(net, g, cps, CW, ways, bld=None, reach=None, nowalk=None):
    """A piece of the walking network off the main one that holds no edge of a service way (a car park's own drives, open or
    closed, cps[1] among them) and lies within LOOSE of the edge of a way the car park rule closed (cps[0]): footpaths beside
    a street that goes on into a car park, say, cut off with it. Its loose ends are joined to the nearest walking line of the
    main piece within reach (CUT_OFF_REACH), as `join_loose` joins one (`joiner`, which lays no join across a track, water or
    a barrier). -> a report: each such piece (a point of it, metres, and each loose end with how far the main piece is from
    it, out to 25 m, and whether it was joined), and the joins refused for a track, water or a barrier (`joiner`'s refused)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    reach = CUT_OFF_REACH if reach is None else reach
    closed, members = cps; rep = []
    if not closed: return rep
    svc = set(members) | {f['oid'] for f in CW if f['c'] == 6}
    live = [k for k in range(len(g.A)) if k not in g.gone]
    a = np.array([g.A[k] for k in live]); b = np.array([g.B[k] for k in live]); nn = g.nn + len(g.XYx)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (a, b)), shape=(nn, nn)), directed=False)
    km = np.bincount(lab[a], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    edges = [shapely.linestrings(L.c) for L in net.lines if L.src[0] == 'r' and L.src[1] in closed]
    if not edges: return rep
    et = STRtree(edges)
    off = collections.defaultdict(list)
    for k, x in zip(live, lab[a].tolist()):
        if x != main: off[x].append(k)
    if not off: return rep
    nodes = {x: sorted({g.A[k] for k in ks} | {g.B[k] for k in ks}) for x, ks in off.items()}
    P = shapely.points(np.array([g.xy(u) for x in sorted(nodes) for u in nodes[x]]))
    own = np.array([x for x in sorted(nodes) for _ in nodes[x]])
    near = set(own[np.unique(et.query(P, predicate='dwithin', distance=LOOSE)[0])].tolist()) if len(P) else set()
    join, lv = joiner(net, g, CW, ways, bld, nowalk, 'cut off')
    def on_main(i): return any(k not in g.gone and lab[g.A[k] if g.A[k] < len(lab) else g.B[k]] == main for k in g.of_line.get(i, ()))
    for x in sorted(near):
        if any(g.LINE[k] >= 0 and net.lines[g.LINE[k]].src[0] == 'r' and net.lines[g.LINE[k]].src[1] in svc for k in off[x]): continue
        loose = []
        for u in nodes[x]:
            left = g.at(u)
            if len(left) != 1: continue
            far = join(u, left[0], 25.0, None, on_main)
            j = far if far is not None and far[3] <= reach else None
            if j is not None:
                i, d, fp, ln = j; n, ks, was = g.node_on(i, d, fp)
                z = net.lines[g.LINE[left[0]]].z if g.LINE[left[0]] >= 0 else g.Z.get(left[0], ('g',))
                kj = g.add(u, n, ln); g.LV[kj] = lv(left[0]); g.Z[kj] = z; g.SRC[kj] = ('m', vk(*g.xy(u)), 12, 0)
                p = tuple(float(v) for v in g.xy(n))
                if n >= g.nn: net.split(i, p)
                net.add([g.xy(u), p], attrs('path', True, False, 0), z, ('m', vk(*g.xy(u)), 12, 0))
                gp = storey_gap(net, net.lines[g.LINE[left[0]]], net.lines[i]) if g.LINE[left[0]] >= 0 else None
                if gp is not None: storey_note(net, 'cut off', net.lines[g.LINE[left[0]]], net.lines[i], g.xy(u), p, gp)
            loose.append((tuple(np.round(g.xy(u), 2)), round(far[3], 1) if far is not None else None, j is not None))
        rep.append(dict(at=tuple(np.round(g.xy(nodes[x][0]), 2)), m=round(float(sum(g.LEN[k] for k in off[x])), 1), loose=loose,
                        refused=list(join.refused)))
        join.refused.clear()
    log('pieces the car park rule cuts off that are not its own ways:', len(rep), '; loose ends joined:', sum(e[2] for r in rep for e in r['loose']))
    return rep


def storey_screen(net):
    """STOREY_JOINS: the joins refused for stepping STOREY_APART storeys or more (net.storey_refused, each once: the second
    loose pass may find one again), each with whether the line it would have joined from is now off the main walking piece
    (stranded: that piece's metres, and whether a station, stop or wharf has a node on it, `station_pieces`); and the joins
    laid between mapped paths fewer storeys apart (net.storey_laid). Points in latitude and longitude, the mapped paths by
    their way ids. -> a report"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    import geo as G_
    g = WalkGraph(net)
    live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live]); B_ = np.array([g.B[k] for k in live]); nn = g.nn + len(g.XYx)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(nn, nn)), directed=False)
    km = np.bincount(lab[A_], weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    pos = {id(L): i for i, L in enumerate(net.lines)}

    def ll(p): lo, la = G_.inv(float(p[0]), float(p[1])); return (round(float(la), 6), round(float(lo), 6))
    def way(L): return f'w{L.src[1]}' if L.src[0] == 'w' else L.src[0]
    def lv(L):
        s_ = net.mp_storey[L.way][0] if L.src[0] == 'w' and L.way is not None and net.mp_storey else None
        return sorted(s_) if s_ else None
    refused, seen, off = [], set(), {}
    for r in net.storey_refused:
        key = (vk(*r['p']), vk(*r['q']))
        if key in seen: continue
        seen.add(key)
        e = dict(where=r['where'], at=ll(r['p']), to=ll(r['q']), m=r['m'], storeys=r['gap'], levels=(lv(r['a']), lv(r['b'])),
                 ways=(way(r['a']), way(r['b'])), instead=r['instead'], stranded=None)
        i = pos.get(id(r['a'])); ks = [k for k in g.of_line.get(i, ()) if k not in g.gone] if i is not None else []
        xs = {int(lab[g.A[k]]) for k in ks}
        if not ks: e['stranded'] = 'its line is gone'
        elif main not in xs:
            x = max(xs, key=lambda x_: km[x_]); off.setdefault(x, []).append(e)
            e['stranded'] = dict(m=round(float(km[x]), 1), station=False)
        refused.append(e)
    if off:   # whether a station, stop or wharf has a node on a piece left off
        nodes = [int(n) for n in np.flatnonzero(np.isin(lab[:g.nn], list(off)))]
        for n in station_pieces(net, g, nodes):
            for e in off.get(int(lab[n]), ()): e['stranded']['station'] = True
    laid, seen = [], set()
    for r in net.storey_laid:
        key = (vk(*r['p']), vk(*r['q']))
        if key in seen: continue
        seen.add(key)
        laid.append(dict(where=r['where'], at=ll(r['p']), to=ll(r['q']), m=r['m'], storeys=r['gap'], levels=(lv(r['a']), lv(r['b'])),
                         ways=(way(r['a']), way(r['b']))))
    n_off = sum(1 for e in refused if isinstance(e['stranded'], dict))
    net.stats['joins refused, two storeys apart or more'] = len(refused)
    net.stats['joins refused two storeys apart, leaving a piece off the main one'] = n_off
    net.stats['joins laid between mapped paths fewer storeys apart'] = len(laid)
    log('joins refused, storeys apart:', len(refused), '; leaving a piece off the main one:', n_off,
        '; joins laid between mapped paths fewer storeys apart:', len(laid))
    return {'refused': refused, 'laid, fewer storeys apart': laid}


def station_pieces(net, g, nodes):
    """Of g's nodes `nodes`, those a station, stop or wharf has: marked as one (net.kind_at), or found for an entry of
    shared/movement/<city>/stations.json by `place_stations` among them, as `station_nodes` finds them in the finished
    network. -> {node: 'marked' or 'listed'}"""
    import geo as G_
    nodes = np.asarray(nodes, int); xy = g.XY[nodes] if len(nodes) else np.zeros((0, 2))
    kind = np.array([net.kind_at.get(vk(*p)) if g.mark[n] else None for n, p in zip(nodes.tolist(), xy)], dtype=object)
    out = {int(n): 'marked' for n, k in zip(nodes, kind) if k is not None}
    src = STATIONS_IN.format(city=G_.CITY_ID)
    if len(nodes) and os.path.exists(src):
        entries = json.load(open(src, encoding='utf-8'))['stations']
        st = S or {}; tt = timetable_stops(st['GEO']) if st.get('GEO') and any(not e.get('entrances') for e in entries) else {}
        for _, ns in place_stations(entries, nodes, xy, kind, tt, st.get('LIMIT'))[2]:
            for i in ns: out.setdefault(int(nodes[i]), 'listed')
    return out


def join_apart(net, g, CW, ways, road, bld=None, nowalk=None):
    """The walking pieces off the main one whose lines come within APART_REACH of a line of the main piece: for each, the
    shortest join from a point of its lines to a point of the main piece's that a walker could take, laid where the piece
    holds APART_MIN metres or more, or (APART_STATIONS) a node a station, stop or wharf is marked on or would be listed by
    in stations.json (`station_pieces`). A join may not cross or touch a street's carriageway (classes up to 5; `joiner` refuses
    one that crosses, but a track or a street's edge may end on the middle of a highway), but for one that starts where a
    path ends on a class 5 street's middle and leaves the street there; nor run JOIN_GRAZE or more through a building, or
    cross on the ground a track, water or a barrier (nowalk). It joins two
    lines at one level, or at two where they stand within APART_STEP of one height: where a bridge meets the ground, a
    street's edges on the deck and on the ground cross unnoded (`node_crossings` cuts lines at one level only). Lines that
    touch (within SNAP) are cut there and meet. A piece with APART_CLOSED of its length or more within APART_CLOSED_NEAR of
    ways closed to walkers (access no or private, foot no or private) is left apart: an estate behind its gate, a port's
    yards; but not one that holds a station's, stop's or wharf's node (a station's steps beside a cycleway closed to them). (The bake lays its footpaths beside such streets, walked; those are much of these pieces.)
    road: S['road']. -> a report, a row for each piece within reach: a point of its shortest gap and the gap, its metres,
    the join (metres, the kinds and sources of the two lines, their levels, its ends) or None, what became of it ('laid',
    'closed', 'short'), the share closed, and the shorter joins refused by what they would cross"""
    from shapely.ops import substring
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    live = [k for k in range(len(g.A)) if k not in g.gone]
    A_ = np.array([g.A[k] for k in live]); B_ = np.array([g.B[k] for k in live]); nn = g.nn + len(g.XYx)
    _, lab = connected_components(coo_matrix((np.ones(len(live)), (A_, B_)), shape=(nn, nn)), directed=False)
    LK = lab[A_]; km = np.bincount(LK, weights=[g.LEN[k] for k in live], minlength=lab.max() + 1); main = int(np.argmax(km))
    comp = dict(zip(live, LK.tolist()))
    ML = sorted({g.LINE[k] for k in live if comp[k] == main and g.LINE[k] >= 0})
    MG = np.array([shapely.linestrings(net.lines[i].c) for i in ML], dtype=object); MT = STRtree(MG)
    off = collections.defaultdict(list)
    for k in live:
        if comp[k] != main and g.LINE[k] >= 0: off[comp[k]].append(k)
    st = {}   # the pieces off the main one that hold a station's, stop's or wharf's node, and how
    if APART_STATIONS:
        nodes = sorted({n for n in A_.tolist() + B_.tolist() if n < g.nn})
        for n, how in sorted(station_pieces(net, g, nodes).items(), key=lambda t: (t[1] != 'marked', t[0])):
            if lab[n] != main: st.setdefault(int(lab[n]), how)
    cw = [(shapely.linestrings(ways[i]), f['c']) for i, f in enumerate(CW) if f['c'] <= 5 and not f['deck'] and not f['tn']]
    ct = STRtree([x[0] for x in cw]) if cw else None
    BA = np.asarray(bld, dtype=object) if bld is not None and len(bld) else None
    bt = STRtree(BA) if BA is not None else None
    NG = np.asarray([x[0] for x in nowalk], dtype=object) if nowalk else None
    nt = STRtree(NG) if NG is not None else None
    def shut(t): return (t.get('access') in ('no', 'private') and not yes(t.get('foot'))) or t.get('foot') in ('no', 'private')
    closed = np.asarray([r[0] for r in road if shut(r[-1][1])], dtype=object); clt = STRtree(closed) if len(closed) else None

    def hgt(i, p): return float(np.asarray(drawn_height(net.lines[i].z, np.asarray([p], float))).ravel()[0])

    def leaves(h, seg, ends):   # the join touches carriageway h only at an end that is a line's end on its middle
        for i_, pt in ends:
            c = net.lines[i_].c; P = shapely.points(pt)
            if shapely.distance(cw[h][0], P) > 0.1 or min(np.hypot(*(c[0] - pt)), np.hypot(*(c[-1] - pt))) >= SNAP: continue
            ln = float(shapely.length(seg)); a = min(0.25, ln / 2); s0 = shapely.line_locate_point(seg, P)
            rest = substring(seg, a, ln) if s0 < ln / 2 else substring(seg, 0, ln - a)
            if shapely.distance(cw[h][0], rest) > 0.1: return True
        return False

    def refuse(i, j, p, q, d):
        li, lj = level(net.lines[i]), level(net.lines[j])
        if li != lj:
            if 't' in (li, lj): return 'a tunnel'
            if abs(hgt(i, p) - hgt(j, q)) > APART_STEP: return 'two levels'
        gp = storey_gap(net, net.lines[i], net.lines[j])   # STOREY_JOINS: nor, touching, cut to meet there
        if gp is not None and gp >= STOREY_APART: return 'storeys apart'
        if d < SNAP: return None
        seg = shapely.linestrings([p, q])
        if ct is not None:   # crossed or touched: a join from a line that ends on the street's middle would cross half of it,
            # but for a path's end on a class 5 street's middle, which the join leaves at once (as an implied crossing's end)
            x = [h for h in ct.query(seg, predicate='dwithin', distance=0.1).tolist() if not (cw[h][1] == 5 and leaves(h, seg, ((i, p), (j, q))))]
            if x: return f'a carriageway, class {min(cw[h][1] for h in x)}'
        if bt is not None:
            bi = bt.query(seg, predicate='intersects')
            if len(bi) and (shapely.length(shapely.intersection(seg, BA[bi])) >= JOIN_GRAZE).any(): return 'a building'
        if nt is not None and 'g' in (li, lj):
            x = [h for h in nt.query(seg, predicate='intersects').tolist() if shapely.crosses(NG[h], seg)]
            if x: return 'across ' + '/'.join(sorted({nowalk[h][1] for h in x}))
        return None

    def closed_share(GK):
        if clt is None: return 0.0
        U = shapely.union_all(GK); q = clt.query(shapely.buffer(shapely.envelope(U), APART_CLOSED_NEAR))
        if not len(q): return 0.0
        return float(shapely.length(shapely.intersection(U, shapely.buffer(shapely.union_all(closed[q]), APART_CLOSED_NEAR))) / max(shapely.length(U), 1e-9))

    rep = []; laid = 0
    for x in sorted(off, key=lambda x: (-km[x], x)):
        ks = off[x]; GK = [substring(shapely.linestrings(net.lines[g.LINE[k]].c), g.LO[k], g.HI[k]) for k in ks]
        cands = []
        for k, G_ in zip(ks, GK):
            for jj in MT.query(G_, predicate='dwithin', distance=APART_REACH).tolist():
                cands.append((float(shapely.distance(G_, MG[jj])), k, jj, G_))
        if not cands: continue
        cands.sort(key=lambda c: (round(c[0], 4), c[1], c[2]))
        p0 = shapely.get_coordinates(shapely.shortest_line(cands[0][3], MG[cands[0][2]]))[0]
        why = collections.Counter(); best = sref = None
        for d, k, jj, G_ in cands:
            i, j = g.LINE[k], ML[jj]
            p, q = shapely.get_coordinates(shapely.shortest_line(G_, MG[jj]))
            dq = float(shapely.line_locate_point(MG[jj], shapely.points(q)))
            if not any(k2 not in g.gone and comp.get(k2) == main and g.LO[k2] - 1e-6 <= dq <= g.HI[k2] + 1e-6 for k2 in g.of_line.get(j, ())):
                why['the main line is off the main piece there'] += 1; continue
            r = refuse(i, j, p, q, d)
            if r == 'storeys apart' and sref is None: sref = (i, j, p, q, storey_gap(net, net.lines[i], net.lines[j]))
            if r: why[r] += 1; continue
            best = (d, k, i, j, p, q, dq); break
        if sref is not None: storey_note(net, 'apart', net.lines[sref[0]], net.lines[sref[1]], sref[2], sref[3], sref[4], instead=best is not None)
        e = dict(at=tuple(np.round(p0, 2)), m=round(float(km[x]), 1), gap=round(cands[0][0], 2), refused=dict(why), join=None, station=st.get(x))
        if best is None: e['laid'] = 'refused'; rep.append(e); continue
        d, k, i, j, p, q, dq = best
        e['join'] = dict(m=round(d, 2), kinds=(net.lines[i].a['kind'], net.lines[j].a['kind']), srcs=(net.lines[i].src[0], net.lines[j].src[0]),
                         levels=(str(level(net.lines[i])), str(level(net.lines[j]))), p=tuple(np.round(p, 2)), q=tuple(np.round(q, 2)))
        e['closed'] = round(closed_share(GK), 2)
        if e['closed'] >= APART_CLOSED and x not in st: e['laid'] = 'closed'; rep.append(e); continue
        if km[x] < APART_MIN and x not in st: e['laid'] = 'short'; rep.append(e); continue
        dp = float(shapely.line_locate_point(shapely.linestrings(net.lines[i].c), shapely.points(p)))
        a1 = g.node_on(i, dp, p); a2 = g.node_on(j, dq, q)
        if a1 is None or a2 is None: e['laid'] = 'no piece there'; rep.append(e); continue
        for _, made, cut in (a1, a2):
            for k_ in made: comp[k_] = comp.get(cut, main)
        n1, n2 = a1[0], a2[0]; P1 = tuple(float(v) for v in g.xy(n1)); P2 = tuple(float(v) for v in g.xy(n2))
        if n1 >= g.nn: net.split(i, P1)
        if n2 >= g.nn: net.split(j, P2)
        dd = float(np.hypot(P1[0] - P2[0], P1[1] - P2[1]))
        gp = storey_gap(net, net.lines[i], net.lines[j])
        if gp is not None: storey_note(net, 'apart', net.lines[i], net.lines[j], P1, P2, gp)
        if dd >= SNAP:
            z = net.lines[i].z if level(net.lines[i]) == level(net.lines[j]) else ('g',)
            kj = g.add(n1, n2, dd); g.Z[kj] = z; g.SRC[kj] = ('a', vk(*P1), 13, 0)
            net.add([P1, P2], attrs('path', True, False, 0), z, ('a', vk(*P1), 13, 0))
        else: g.add(n1, n2, dd)
        e['laid'] = 'laid'; laid += 1; rep.append(e)
    net.stats['pieces joined to the main one'] = laid
    if APART_STATIONS:
        net.stats['pieces joined to the main one, under APART_MIN, for a station, stop or wharf'] = sum(1 for e in rep if e['laid'] == 'laid' and e['m'] < APART_MIN)
        net.stats['pieces off the main one within reach holding a station, stop or wharf, left apart'] = sum(1 for e in rep if e['station'] and e['laid'] != 'laid')
    log('pieces off the main one within', APART_REACH, 'm of it:', len(rep), '; joined:', laid, '(of the', sum(1 for e in rep if e['m'] >= APART_MIN), 'of',
        APART_MIN, 'm or more,', sum(1 for e in rep if e['laid'] == 'laid' and e['m'] >= APART_MIN), '; for a station, stop or wharf,',
        sum(1 for e in rep if e['laid'] == 'laid' and e['m'] < APART_MIN), 'more);', collections.Counter(e['laid'] for e in rep))
    return rep


# ------------------------------------------------------------------ the gaps riders walk across
PUSH_M = 30.0        # metres: the longest walk a rider walks a bicycle along between two riding links (the model's PUSH_M)
PUSH_EPS = 0.01       # metres added to each link in the search, as the model adds them (its EPS)
PUSH_STEPS = True     # whether a flight of steps may be one of them, as the model's rule allows


PLATFORM_WAYS = {}   # paid_mark's finding on each platform of S['PAID'] it read, by its index: (how, [the lines of its seeds] if open)


def paid_mark(tiles):
    """PAID_MARK: `paid` on the walking links of {tile: [link]} (after `finish`, before `push_gaps`) that lie on a train
    station's paid side, from the platforms and gates of S['PAID'] (`paid_sides`); False on every other link. A station is
    the platforms named for it, if the map's walk (`paid_walk`) walked any of them; a platform named for no station, if it
    walked that one. Light rail's platforms have none.

    - A gate link: a walking link whose line passes within PAID_GATE_NEAR of a gate node (whatever its level), or crosses a
      gate line in plan at a level both may share (the link's way's level tag; a link of no way shares any).
    - A platform's seeds: links of the map's walked ways (PAID_WALK, not at the street, not private) that lie on it (an end
      2 m or more inside its outline) at its level, not gate links. On a platform with no level tag: a way with no level tag
      or one that includes 0, and no tunnel tag (Huntingdale's underpass under its platform). On a platform at the street
      (no level tag, or none below 0): not a way that crosses a railway track on the ground in plan (not a tram's), a
      footbridge or underpass across the line drawn through the platform's outline (Eastwood, Watsonia, Denistone,
      Merrylands).
    - The flood: from the seeds' ends, along links of the map's own walked ways that are not at the street and not gate links,
      never along a link the bake laid. It gets out at a node that a link at the street meets that is not a gate link (a
      street's line, its footpath, a crossing or corner, a mapped sidewalk or crossing, a named pedestrian or living street,
      any other mapped way not walked), or at a node PAID_OUT from the platform.
    - Closed: the flood does not get out and meets a gate, or it runs out of ways without meeting one where the map closes
      the platform (`paid_platforms`: the bake has no highway=corridor, so a platform's ways can stop short of the gates its
      corridors lead to, as at Parramatta). The paid side is every link the flood passed and every link the bake laid between
      two of its nodes. Open: its seeds alone, the platform's own walked ways.

    A riding link is never marked (a footway open to bicycles on a platform: Panania's and Padstow's). -> a report"""
    for ls in tiles.values():
        for a in ls: a['paid'] = False
    P = S.get('PAID') or {}; plats = P.get('platforms') or []
    rep = collections.Counter()
    if not plats: log('paid sides: no platforms'); return dict(rep)
    def lv(v): return set(str(v).split(';')) if v is not None else None
    def lvok(a, b): A_, B_ = lv(a), lv(b); return A_ is None or B_ is None or bool(A_ & B_)
    def at_street_level(l):
        L = lv(l)
        try: return L is None or all(float(v) >= 0 for v in L)
        except ValueError: return False
    walked_names = {n for _, _, n, _, w, *_ in plats if w and n}
    groups = collections.defaultdict(list); PLATFORM_WAYS.clear()
    for k, (g0, l0, n, lr, w, mc, *_) in enumerate(plats):
        if lr: rep['platforms of light rail, left out'] += 1; continue
        if n is not None and n in walked_names: groups[n].append((g0, l0, mc, k))
        elif n is None and w: c = g0.centroid; groups[f'a platform at {c.x:.0f}, {c.y:.0f}'].append((g0, l0, mc, k))
    A = [a for _, ls in sorted(tiles.items()) for a in ls if a['walk']]
    PL = [np.asarray(a['line'], float)[:, [0, 2]] * (1.0, -1.0) for a in A]
    LG = shapely.linestrings(np.concatenate(PL), indices=np.repeat(np.arange(len(PL)), [len(q) for q in PL])); lt = STRtree(LG)
    def nid(i, e): q = A[i]['line'][-e]; return (A[i]['ends'][e], int(round(q[0] * 16)), int(round(q[2] * 16)))
    TL = {r[16][0]: dict(r[16][1], highway=r[12], **({'name': r[6]} if r[6] else {}), **({'layer': r[5]} if r[5] not in ('', '0') else {}))
          for r in S['road']}   # the state keeps the class, name and layer apart from the tags
    WG = collections.defaultdict(list)
    for r in S['road']: WG[r[16][0]].append(r[0])
    RL = [g for g, k, *_ in S.get('RAIL', ()) if k != 'tram']; rt = STRtree(RL) if RL else None; crossing_track = {}
    def over_track(oid):   # a way that crosses a ground track in plan
        if oid not in crossing_track:
            gs = WG.get(oid) or []
            crossing_track[oid] = rt is not None and any(any(RL[j].crosses(g) for j in rt.query(g).tolist()) for g in gs)
        return crossing_track[oid]
    GX = np.array([(x, y) for x, y, _ in P.get('gates', [])], float).reshape(-1, 2)
    gpt = STRtree(shapely.points(GX)) if len(GX) else None
    GL = [(shapely.LineString(cs), l) for cs, l in P.get('gate_lines', [])]; glt = STRtree([g for g, _ in GL]) if GL else None
    def tags(i): a = A[i]; return (TL.get(a['src'][1]) or {}) if a['src'][0] in ('w', 'f', 'r', 'x', 'j', 'c') else {}
    def private(i): return A[i]['src'][0] == 'w' and tags(i).get('access') in ('no', 'private')
    def at_street(i):
        a = A[i]; s_ = a['src'][0]
        if private(i): return False
        if s_ in ('f', 'r', 'x', 'j', 'c') or a['kind'] in ('street', 'crossing', 'lane'): return True
        if s_ != 'w': return False
        t = tags(i)
        return (t.get('footway') in ('sidewalk', 'crossing') or t.get('highway') in ('pedestrian', 'living_street') and bool(t.get('name'))
                or t.get('highway') not in PAID_WALK)
    def walked_way(i): return A[i]['src'][0] == 'w' and not at_street(i) and not private(i)
    gate_of = {}
    def is_gate(i):
        if i not in gate_of:
            g = LG[i]
            gate_of[i] = bool(gpt is not None and len(gpt.query(g, predicate='dwithin', distance=PAID_GATE_NEAR))) or \
                bool(glt is not None and any(lvok(tags(i).get('level'), GL[j][1]) for j in glt.query(g, predicate='intersects').tolist()))
        return gate_of[i]
    mark, rows = {}, []
    for name, ps in sorted(groups.items()):
        U = shapely.union_all([p[0] for p in ps])
        loc = sorted(int(i) for i in lt.query(U.buffer(PAID_OUT + 1.0), predicate='intersects'))
        at, NXY = collections.defaultdict(list), {}
        for i in loc:
            for e in (0, 1):
                n = nid(i, e); NXY.setdefault(n, PL[i][-e])
                if i not in at[n]: at[n].append(i)
        street_node = {n for n, ls in at.items() if any(at_street(i) and not is_gate(i) for i in ls)}
        out_ = collections.Counter(); here = {}
        for g0, l0, mc, pk in ps:
            inner = g0.buffer(-2.0); shapely.prepare(inner); street = at_street_level(l0)
            def on_plat(i):
                if not walked_way(i) or is_gate(i): return False
                t = tags(i)
                if l0 is None:
                    if not (lv(t.get('level')) is None or '0' in lv(t.get('level'))) or t.get('tunnel') in ('yes', 'building_passage'): return False
                elif not (lv(t.get('level')) is None and t.get('layer') == l0 or (lv(t.get('level')) or set()) & lv(l0)): return False
                if not (inner.contains(shapely.Point(PL[i][0])) or inner.contains(shapely.Point(PL[i][-1]))): return False
                if street and over_track(A[i]['src'][1]): rep['seeds left out: a way across the line'] += 1; return False
                return True
            seeds = [i for i in loc if on_plat(i)]
            if not seeds: out_['no seed'] += 1; PLATFORM_WAYS[pk] = ('no seed', None); continue
            got, nodes, links, met = None, set(), set(seeds), 0
            dq = collections.deque(n for i in seeds for n in (nid(i, 0), nid(i, 1))); seen = set(dq)
            while dq and got is None:
                n = dq.popleft()
                if n in nodes: continue
                nodes.add(n)
                if n in street_node: got = 'street'; break
                if g0.distance(shapely.Point(NXY[n])) >= PAID_OUT: got = 'far'; break
                met += sum(1 for i in at[n] if is_gate(i))
                for i in at[n]:
                    if is_gate(i) or i in links or not walked_way(i): continue
                    links.add(i)
                    for e in (0, 1):
                        n2 = nid(i, e)
                        if n2 not in seen: seen.add(n2); dq.append(n2)
            if got is None and not met and not mc: got = 'ran out'
            if got is None:
                why = 'gates' if met else "map's gates"; out_[why] += 1; PLATFORM_WAYS[pk] = (why, None)
                inside = links | {i for n in nodes for i in at[n] if A[i]['src'][0] != 'w' and not at_street(i) and not is_gate(i)
                                  and nid(i, 0) in nodes and nid(i, 1) in nodes}
                for i in inside: mark[i] = 'inside' if i in links else "the bake's, inside"; here[i] = mark[i]
            else:
                out_[got] += 1; PLATFORM_WAYS[pk] = (got, [PL[i] for i in seeds])
                for i in seeds:
                    if i not in mark: mark[i] = 'the platform alone'; here[i] = mark[i]
        rep.update({f'platforms: {k}': v for k, v in out_.items()})
        if here: rows.append((name, dict(out_), len(here), round(sum(float(LG[i].length) for i in here) / 1000, 3)))
    kinds = collections.Counter()
    for i, how in mark.items():
        if A[i]['ride']: rep['riding links on a paid side, not marked'] += 1; continue
        A[i]['paid'] = True; kinds[A[i]['kind']] += 1
        rep[f'marked: {how}'] += 1; rep[f'marked: {how}, km'] += float(LG[i].length) / 1000
    rep['stations with a paid side'] = len(rows); rep.update({f'marked, {k}': v for k, v in kinds.items()})
    out = {k: round(v, 3) if isinstance(v, float) else v for k, v in sorted(rep.items())}
    log('paid sides:', out)
    for r in rows: log('  paid side:', *r)
    out['stations'] = rows
    return out


def push_gaps(tiles):
    """Opens to riding, in {tile: [link]}, the walk-only links riders walk their bicycles along: those on a walk of at most
    PUSH_M between two riding links. A link u-v of length l whose ends lie d(u) and d(v) from the nearest end of a riding
    link, along walk-only links of at most PUSH_M each, opens when d(u) + l + d(v) is at most PUSH_M. They are given the
    riding bit and byte 1's bit 7 (`push`, riders walk their bicycles here), so a reader that ignores bit 7 sees a link riders
    may use. The rule is the model's (tools/movement/modellib/assign.py, push_gaps, the fault of 8 December 2026): a node is
    a key and a point in sixteenths of a metre, a length the tile's own (along in three dimensions, in quarter metres), and
    the search the same. Run once on a network: the links it opens are riding links after it, and a second run would open
    the walks beyond them. Their default week for riding is none. -> a report, by kind."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    links = [L for _, ls in sorted(tiles.items()) for L in ls]
    ids, a, b = {}, [], []
    for L in links:
        for e, out in ((0, a), (1, b)):
            p = L['line'][-e]; out.append(ids.setdefault((L['ends'][e], *(int(round(v * 16)) for v in p[:3])), len(ids)))
    a, b = np.array(a), np.array(b); n = len(ids)
    length = np.array([np.round(ptile.along(L['line'])[-1] * ptile.QA) / ptile.QA for L in links])
    walk = np.array([bool(L['walk']) for L in links]); ride = np.array([bool(L['ride']) for L in links])
    steps = np.array([L['kind'] == 'steps' for L in links]); paid = np.array([bool(L.get('paid')) for L in links])

    def dead_ends(ride):   # nodes where one riding link ends and a walking link not open to riding goes on
        rd = np.bincount(a[ride], minlength=n) + np.bincount(b[ride], minlength=n)
        wk = walk & ~ride; wd = np.bincount(a[wk], minlength=n) + np.bincount(b[wk], minlength=n)
        return int(((rd == 1) & (wd > 0)).sum())
    before = dead_ends(ride)
    riding = np.zeros(n, bool); riding[a[ride]] = True; riding[b[ride]] = True
    w = np.flatnonzero(walk & ~ride & ~paid & (length <= PUSH_M) & (PUSH_STEPS | ~steps))   # never across a paid side (PAID_MARK)
    opened = np.zeros(len(links), bool)
    if len(w) and riding.any():
        Lw = length[w] + PUSH_EPS
        M = csr_matrix((np.r_[Lw, Lw], (np.r_[a[w], b[w]], np.r_[b[w], a[w]])), shape=(n, n))
        d = dijkstra(M, indices=np.flatnonzero(riding), min_only=True, limit=PUSH_M + 1)
        opened[w] = d[a[w]] + length[w] + d[b[w]] <= PUSH_M + 3 * PUSH_EPS
    o = np.flatnonzero(opened)
    rep = collections.defaultdict(lambda: [0, 0.0])
    for i in o:   # the default week for riding is none: how many walk a bicycle across is the model's to say
        L = links[i]; L.update(ride=True, push=True, rideWeek=week('ride', L['kind'], 0, False))
        rep[L['kind']][0] += 1; rep[L['kind']][1] += float(length[i])
    after = dead_ends(ride | opened)
    out = {'links opened': len(o), 'km': round(float(length[o].sum()) / 1000, 2),
           'by kind (links, km)': {k: (v[0], round(v[1] / 1000, 2)) for k, v in sorted(rep.items())},
           'riding dead ends where walking goes on, before and after': (before, after)}
    log('gaps riders walk across:', out)
    return out


# ------------------------------------------------------------------ the map's corridors and lifts, the platforms' walkways (plan 690a29c)
CORRIDOR_IDS = set()   # the corridors' and lifts' way ids `add_corridors` added, for CORRIDOR_PLACES


def extract_tags():
    """osm_extract.py's ROAD_TAGS and PATH_TAGS, read from its source (importing it runs the extract). -> (ROAD_TAGS, PATH_TAGS)"""
    import ast
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'osm_extract.py'), encoding='utf-8').read()
    got = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ('ROAD_TAGS', 'PATH_TAGS'):
            got[node.targets[0].id] = ast.literal_eval(node.value)
    return got['ROAD_TAGS'], got['PATH_TAGS']


def corridor_ways(GEO):
    """CORRIDORS: the map's corridors and lifts drawn as ways (CORRIDOR_HW), as items of S['road'] in osm_extract's layout with a
    footway's class (8), read from GEO/osm/city.osm.pbf as osm_extract reads a road: not a closed way tagged area=yes, its first
    or last node within the city's bounds or 0.01 degree beyond, its tags kept as osm_extract keeps them. Not one that is also a
    railway's way (CORRIDOR_RAIL), nor one whose access is one of CORRIDOR_REFUSE. -> (items, a report)"""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): log('no OpenStreetMap extract at', pbf, '- no corridor walked'); return [], {}
    import osmium
    from shapely import wkb
    import geo as G_
    RT, PT = extract_tags(); fab = osmium.geom.WKBFactory(); pad = 0.01
    def inb(lon, lat): return G_.W - pad < lon < G_.E + pad and G_.S - pad < lat < G_.N + pad
    out, rep, km = [], collections.Counter(), collections.Counter()
    for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)).with_filter(osmium.filter.KeyFilter('highway')):
        t = o.tags; hw = t.get('highway')
        if hw not in CORRIDOR_HW: continue
        if o.is_closed() and t.get('area') == 'yes': rep[f'{hw}: an area, not walked'] += 1; continue
        try: g = wkb.loads(fab.create_linestring(o), hex=True)
        except Exception: continue
        c = shapely.get_coordinates(g)
        if not (inb(*c[0]) or inb(*c[-1])): continue
        if t.get('railway') in CORRIDOR_RAIL: rep[f'{hw}: a railway too, not walked'] += 1; continue
        if t.get('access') in CORRIDOR_REFUSE: rep[f"{hw}: access={t['access']}, not walked"] += 1; continue
        g = G_.to_local(g)
        br = t.get('bridge') not in (None, 'no'); tn = t.get('tunnel') not in (None, 'no'); ly = t.get('layer', '0')
        out.append((g, 8, False, br, tn, ly, t.get('name', ''), t.get('lanes', ''), t.get('oneway', ''), t.get('service', ''), t.get('ref', ''),
                    t.get('sidewalk', ''), hw, t.get('maxspeed', ''), t.get('turn:lanes', ''), {k: t[k] for k in RT if k in t},
                    (o.id, {k: t[k] for k in PT if k in t})))
        rep[f'{hw}: walked'] += 1; km[hw] += g.length / 1000
        if br: rep[f'{hw}: walked, on a bridge (laid on the ground: the decks are bake.py\'s)'] += 1
    for hw, v in km.items(): rep[f'{hw}: walked, km'] = round(v, 2)
    return out, dict(sorted(rep.items()))


def add_corridors(GEO):
    """CORRIDORS: the map's corridors and lifts (`corridor_ways`) put after the state's roads in S['road'] (a new list: bake.py's
    layers stay as they were), and those inside buildings into S['COVER_IN'] (`covered_inside`). bake.py's drawing and its ROADS,
    and so the decks, are the state's: a corridor on a bridge is laid on the ground, flagged a bridge. -> the report"""
    items, rep = corridor_ways(GEO)
    have = {r[16][0] for r in S['road']}; new = [r for r in items if r[16][0] not in have]
    CORRIDOR_IDS.clear(); CORRIDOR_IDS.update(r[16][0] for r in new)
    S['road'] = list(S['road']) + new
    if new and 'COVER_IN' in S: S['COVER_IN'] = set(S['COVER_IN']) | covered_inside(GEO, new)
    rep['ways added'] = len(new)
    log('corridors and lifts walked:', rep)
    return rep


def platform_tags(GEO, keys):
    """The tags of the platforms keys names (('w', id) or ('r', id)), read from GEO/osm/city.osm.pbf: {key: tags}."""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf'); out = {}
    if not keys or not os.path.exists(pbf): return out
    import osmium
    ws = {k[1] for k in keys if k[0] == 'w'}; rs = {k[1] for k in keys if k[0] == 'r'}
    for o in osmium.FileProcessor(pbf).with_filter(osmium.filter.EntityFilter(osmium.osm.WAY | osmium.osm.RELATION)).with_filter(osmium.filter.KeyFilter('railway', 'public_transport')):
        if o.is_way() and o.id in ws: out[('w', o.id)] = dict(o.tags)
        elif o.is_relation() and o.id in rs: out[('r', o.id)] = dict(o.tags)
    return out


def _layer(v):
    try: return int(round(float(str(v).split(';')[0])))
    except (TypeError, ValueError): return 0


def platform_level(tags):
    """A platform's storey, from its tags: {'lv': its levels (`levels_of`) or None, 'layer', 'bridge', 'tunnel', 'covered'}."""
    t = tags or {}
    return dict(lv=levels_of(t.get('level')), layer=_layer(t.get('layer', 0)), bridge=t.get('bridge') not in (None, 'no'),
                tunnel=t.get('tunnel') not in (None, 'no'), covered=t.get('covered') not in (None, 'no'))


def way_storey(r, L=None):
    """PLATFORM_WALKS: a mapped way's storey (r, an item of S['road']; L, a link drawn from it): (levels or None, layer, on a
    bridge, in a tunnel, a way between storeys: `storey_of`)."""
    t = r[16][1]; lv, conn = storey_of(r[12], t)
    return (lv, _layer(r[5]), bool(r[3]) or bool(L and L.get('bridge')), bool(r[4]) or bool(L and L.get('tunnel')), conn)


def on_storey(w, pl):
    """PLATFORM_WALKS: whether a mapped way (`way_storey`) is at a platform's storey (`platform_level`). A way with a level tag
    is there if its levels meet the platform's (0, where the platform has none). One with none: not where the platform has a
    level other than 0; else if its layer is the platform's, and it is not a bridge over a platform that is not raised, nor in
    a tunnel under one that is not sunk (Parramatta's bus stands under platform 4, level 0 layer 1, are not on it)."""
    lv, ly, br, tn, _ = w
    if lv is not None: return bool(lv & (pl['lv'] or {0.0}))
    if pl['lv'] and pl['lv'] != {0.0}: return False
    if ly != pl['layer']: return False
    if br and pl['layer'] <= 0 and not pl['bridge']: return False
    if tn and pl['layer'] >= 0 and not pl['tunnel']: return False
    return True


def centreline(poly):
    """A platform outline's middle line: the midpoints of cross-sections along the long side of its smallest rectangle."""
    r = poly.minimum_rotated_rectangle
    if r.geom_type != 'Polygon': return shapely.LineString(shapely.get_coordinates(r)[:2]) if len(shapely.get_coordinates(r)) >= 2 else None
    c = np.asarray(r.exterior.coords)[:4]; e1, e2 = c[1] - c[0], c[2] - c[1]
    u, L_, wd = (e1 / np.linalg.norm(e1), np.linalg.norm(e1), np.linalg.norm(e2)) if np.linalg.norm(e1) >= np.linalg.norm(e2) else (e2 / np.linalg.norm(e2), np.linalg.norm(e2), np.linalg.norm(e1))
    v = np.array([-u[1], u[0]]); ctr = np.asarray(r.centroid.coords[0]); pts = []
    for t in np.linspace(-L_ / 2 + 0.25, L_ / 2 - 0.25, max(3, int(L_ / 2))):
        p = ctr + t * u; cut = shapely.LineString([p - v * (wd + 5), p + v * (wd + 5)]).intersection(poly)
        if cut.is_empty: continue
        g = max(getattr(cut, 'geoms', [cut]), key=lambda g_: g_.length)
        if g.length == 0: continue
        pts.append(np.asarray(g.interpolate(0.5, normalized=True).coords[0]))
    return shapely.LineString(pts) if len(pts) >= 2 else shapely.LineString([ctr - u * L_ / 2, ctr + u * L_ / 2])


def platform_shape(ln):
    """A platform's line of stations.json as a shape: its outline (closed, four points or more) or its line. -> (shape, closed)"""
    a = np.asarray(ln, float); closed = len(a) >= 4 and np.allclose(a[0], a[-1])
    if closed:
        g = shapely.Polygon(a)
        if not g.is_valid: g = g.buffer(0)
        if not g.is_empty: return g, True
    return shapely.LineString(a), False


def height_ok(flat):
    """PLATFORM_WALKS' height test: from the points (east, height, south) of the nodes flat ways meet on a platform, whether a
    point (east, height, south) on it is at its height: within PW_HEIGHT of their median, or, with PW_LOCAL, of the median of
    those within PW_HREACH of it in plan (itself left out; the nearest one where none is so near). -> f(point) -> bool, or None
    for no flat node"""
    if not flat: return None
    A = np.asarray(flat, float); med = float(np.median(A[:, 1]))
    if not PW_LOCAL or len(A) < 2: return lambda q: abs(float(q[1]) - med) <= PW_HEIGHT
    from scipy.spatial import cKDTree
    T = cKDTree(A[:, [0, 2]])
    def near(x, z):
        js = [j for j in T.query_ball_point((x, z), PW_HREACH) if not (A[j, 0] == x and A[j, 2] == z)]
        if js: return float(np.median(A[js, 1]))
        d, js = T.query((x, z), k=min(len(A), 2))
        js = [j for j, dd in zip(np.atleast_1d(js), np.atleast_1d(d)) if dd > 0]
        return float(A[js[0], 1]) if js else med
    return lambda q: abs(float(q[1]) - med) <= PW_HEIGHT or abs(float(q[1]) - near(float(q[0]), float(q[2]))) <= PW_HEIGHT


def platform_nodes(tiles, lines, keys, tags):
    """PLATFORM_WALKS and DOOR_WALKS: for each platform line of stations.json (lines, {id: [line]}; keys, {id: [the map's key of
    each]}; tags, {key: tags}), the walking nodes of {tile: [link]} on it at its storey: those within PW_EDGE of its outline
    (PW_LINE of a line) met by a mapped way at its storey (`on_storey`) that is not a way between storeys, or, where only a way
    between storeys at its storey meets one (a stair's or lift's end), with no other mapped way there; a station's own point's
    path (`attach_stops`) and the bake's other laid links make none. Those more than PW_HEIGHT from the height of the ones flat
    ways meet are left out (a stair's top over the platform): with PW_LOCAL, unless as near that of those near it (`height_ok`). DOOR_WALKS also starts from the other ends of the mapped
    links at its storey lying on it, half their length or more within PW_EDGE of its outline (PW_LINE of a line), at their
    distance from it ('lying'; as meas31 started, but at their distance, not at 0, and to the height test). A platform with
    neither starts from the nodes at its storey within PW_NEAR. PW_NEAR_ANY: a station none of whose platforms has any of
    these starts from the nodes at any storey within PW_NEAR of each ('near_any'). -> {id: [{'nodes': [(node, (east, height, south), kind)],
    'lying': [(node, point, distance)], 'near': [(node, point, distance)], 'pl': its storey, 'shape', 'closed',
    'heights_left_out', 'marks': {node: its mark}}]}, node = (key, east * 16, south * 16)"""
    WAY = {r[16][0]: r for r in S.get('road') or []}
    shapes = {sid: [platform_shape(ln) for ln in ls] for sid, ls in lines.items()}
    cells = set()
    for sid, ss in shapes.items():
        for g, _ in ss:
            x0, y0, x1, y1 = g.bounds; m = PW_NEAR + PW_LINE + 1
            for i in range(int(math.floor((x0 - m) / 100)), int(math.floor((x1 + m) / 100)) + 1):
                for j in range(int(math.floor((y0 - m) / 100)), int(math.floor((y1 + m) / 100)) + 1): cells.add((i, j))
    at = collections.defaultdict(list); pt = {}; mk = {}
    for ls in tiles.values():
        for L in ls:
            if not L['walk']: continue
            for e in (0, 1):
                p = L['line'][-e]
                if (int(math.floor(p[0] / 100)), int(math.floor(-p[2] / 100))) not in cells: continue
                n = (int(L['ends'][e]), int(round(p[0] * 16)), int(round(p[2] * 16))); at[n].append(L); pt[n] = (float(p[0]), float(p[1]), float(p[2]))
                if L['nodes'][e] is not None: mk.setdefault(n, L['nodes'][e])
    if not at: return {sid: [] for sid in lines}
    ns = list(at); XY = np.array([(pt[n][0], -pt[n][2]) for n in ns], float)
    from scipy.spatial import cKDTree
    T = cKDTree(XY); out = {}
    LL = list({id(L): L for v in at.values() for L in v if L['src'][0] == 'w' and L['src'][1] in WAY}.values())
    LG = [shapely.LineString(np.asarray(L['line'], float)[:, [0, 2]] * [1, -1]) for L in LL]
    LT = STRtree(LG) if LG else None
    def storeys(n):
        return [(L, way_storey(WAY[L['src'][1]], L)) for L in at[n] if L['src'][0] == 'w' and L['src'][1] in WAY]
    for sid in sorted(lines):
        rows = []
        for li, (g, closed) in enumerate(shapes[sid]):
            key = keys.get(sid, [None] * (li + 1))[li] if li < len(keys.get(sid, [])) else None
            pl = platform_level(tags.get(key)); zone = g.buffer(PW_EDGE if closed else PW_LINE)
            b = zone.bounds; c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); rad = math.hypot(b[2] - b[0], b[3] - b[1]) / 2 + 1
            got, flat = [], []
            for q in sorted(T.query_ball_point(c, rad)):
                if not shapely.contains_xy(zone, *XY[q]): continue
                n = ns[q]; ws = storeys(n)
                if any(on_storey(w, pl) and not w[4] for _, w in ws): got.append((n, pt[n], 'flat')); flat.append(pt[n][1]); continue
                if any(on_storey(w, pl) and w[4] for _, w in ws) and not any(not w[4] for _, w in ws): got.append((n, pt[n], 'between'))
            ok_h = height_ok([x[1] for x in got if x[2] == 'flat'])
            keep = [x for x in got if ok_h is None or ok_h(x[1])]
            lying, have = {}, {x[0] for x in keep}
            for q in (LT.query(zone, predicate='intersects').tolist() if LT is not None else ()):
                L = LL[q]; w = way_storey(WAY[L['src'][1]], L)
                if not on_storey(w, pl) or w[4] or LG[q].length <= 0: continue
                if float(shapely.intersection(LG[q], zone).length) < 0.5 * LG[q].length: continue
                for e in (0, 1):
                    p = L['line'][-e]; n = (int(L['ends'][e]), int(round(p[0] * 16)), int(round(p[2] * 16)))
                    if n in have or (ok_h is not None and not ok_h((float(p[0]), float(p[1]), float(p[2])))): continue
                    d = round(float(shapely.distance(g, shapely.points(float(p[0]), -float(p[2])))), 2)
                    if n not in lying or d < lying[n][2]: lying[n] = (n, pt.get(n, (float(p[0]), float(p[1]), float(p[2]))), d)
            lying = [lying[n] for n in sorted(lying)]
            def near_of(any_storey, g=g, c=c, rad=rad, pl=pl):   # this platform's, not the last one's
                got_ = []
                for q in sorted(T.query_ball_point(c, rad + PW_NEAR)):
                    n = ns[q]; d = float(shapely.distance(g, shapely.points(XY[q])))
                    if d <= PW_NEAR and (any_storey or any(on_storey(w, pl) for _, w in storeys(n))): got_.append((n, pt[n], round(d, 2)))
                return got_
            near = near_of(False) if not keep and not lying else []
            rows.append(dict(nodes=keep, lying=lying, near=near, pl=pl, shape=g, closed=closed, heights_left_out=len(got) - len(keep),
                             marks={x[0]: mk[x[0]] for x in keep if x[0] in mk}, near_of=near_of))
        if PW_NEAR_ANY and rows and not any(r_['nodes'] or r_['lying'] or r_['near'] for r_ in rows):
            for r_ in rows: r_['near'] = r_['near_of'](True); r_['near_any'] = True
        for r_ in rows: del r_['near_of']
        out[sid] = rows
    return out


PLATFORM_NODES = {}   # `platform_walks`' reading (`platform_nodes`), for DOOR_WALKS


def lay_walkway(sid, li, row, land):
    """PLATFORM_WALKS: the links of one platform's walkway (`platform_nodes`' row for it; land, the land use there): a chain
    along its middle line (an outline's `centreline`, a line's own) between the furthest of its nodes, through each node within
    PW_ON of it, and a straight spur from each other node to its point on the chain. Heights run straight between the nodes'.
    -> [link]"""
    from shapely.ops import substring
    nodes = row['nodes']
    if len(nodes) < 2: return []
    g = row['shape']; cl = centreline(g) if row['closed'] else g
    if cl is None or cl.length <= 0: return []
    P = [shapely.Point(p[0], -p[2]) for _, p, _ in nodes]
    s = np.array([cl.project(q) for q in P]); d = np.array([cl.distance(q) for q in P])
    o = np.argsort(s, kind='stable'); sh = np.array([nodes[i][1][1] for i in o]); ss = s[o]
    def h_at(x): return float(np.interp(x, ss, sh))
    # the chain's points: a node within PW_ON of the middle line is one itself, another's is where it projects onto it; points
    # within 0.25 m of one another along the line are one (a node's own, if one is among them)
    groups = []   # [[node index, ...]] in order along the line
    for i in o:
        if groups and s[i] - s[groups[-1][0]] <= 0.25: groups[-1].append(i)
        else: groups.append([i])
    chain, belongs = [], {}   # chain: [(s, node or None, (east, height, south))]; belongs: node index -> chain point
    for grp in groups:
        own = [i for i in grp if d[i] <= PW_ON]
        if own: i = own[0]; chain.append((float(s[i]), nodes[i][0], nodes[i][1]))
        else:
            x = float(s[grp[0]]); q = cl.interpolate(x); chain.append((x, None, (q.x, h_at(x), -q.y)))
        for i in grp: belongs[i] = len(chain) - 1
    out = []
    def link(coords, ends_at, k):   # coords: [(east, height, south)], ends_at: (node or None, node or None)
        q = np.round(np.asarray(coords, float) * 16) / 16
        q = q[np.concatenate([[True], np.abs(np.diff(q, axis=0)).sum(1) > 0])]
        if len(q) < 2: return
        a = attrs('path', True, False, 0, tunnel=row['pl']['tunnel'] or bool(row['pl']['lv'] and max(row['pl']['lv']) < 0) or row['pl']['layer'] < 0)
        if row['pl']['covered'] and not a['tunnel']: a['covered'] = True
        src = ('pw', h31(sid), li, k)
        ends = [n[0] if n is not None else h31(*(int(v) for v in np.round(q[e] * 16))) for e, n in ((0, ends_at[0]), (-1, ends_at[1]))]
        a.update(id=piece_id(src, q), ends=ends, line=q, src=src, nodes=[row.get('marks', {}).get(ends_at[0]), row.get('marks', {}).get(ends_at[1])],
                 walkWeek=week('walk', 'path', land, True), rideWeek=week('ride', 'path', land, False))
        out.append(a)
    k = 0
    for c0, c1 in zip(chain, chain[1:]):   # the chain, in pieces of at most PW_SPLIT
        if c1[0] - c0[0] <= 1e-6: continue
        seg = substring(cl, c0[0], c1[0]); xy = shapely.get_coordinates(seg).copy()
        xy[0] = (c0[2][0], -c0[2][2]); xy[-1] = (c1[2][0], -c1[2][2])
        sl = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]); tot = sl[-1]
        if tot <= 0: continue
        hh = c0[2][1] + (c1[2][1] - c0[2][1]) * sl / tot
        cuts = int(math.ceil(tot / PW_SPLIT)); bounds = np.linspace(0, tot, cuts + 1)
        for j in range(cuts):
            a_, b_ = bounds[j], bounds[j + 1]; m = (sl > a_) & (sl < b_)
            ex = np.column_stack([np.interp([a_, b_], sl, xy[:, 0]), np.interp([a_, b_], sl, xy[:, 1]), np.interp([a_, b_], sl, hh)])
            piece = np.vstack([ex[:1], np.column_stack([xy[m], hh[m]]), ex[1:]])
            link([(x, h, -y) for x, y, h in piece], (c0[1] if j == 0 else None, c1[1] if j == cuts - 1 else None), k); k += 1
    for i in o:   # the spurs
        n, p, _ = nodes[i]; c = chain[belongs[i]]
        if c[1] == n: continue
        link([p, c[2]], (n, c[1]), k); k += 1
    return out


def walkway_paid(row, paid_at, cut=None):
    """PLATFORM_WALKS: whether a platform's walkway is on the paid side: where any node it joins (`platform_nodes`' row) meets a
    paid link (paid_at: {node: True}) or is one the paid side cuts off before the walkways are laid (cut: {node: True},
    `paid_cut`). A walkway left free while it joins such a node to a free one would open the gates: the paid side's cut would
    no longer cut it off, a door there would stay inside, and one moved out could move onto the walkway. Paid links added
    join none of the free network's pieces, so what was cut off stays so."""
    cut = cut or {}
    return any(paid_at.get(n, False) or cut.get(n, False) for n, _, _ in row['nodes'])


def platform_walks(tiles, GEO, inside=None):
    """PLATFORM_WALKS: a walkway along each train platform of stations.json (the station step's `platform_lines`), laid in
    {tile: [link]} after the paid mark and the riders' gaps (`lay_walkway`, on `platform_nodes`' nodes): walk-only paths no one
    mapped, in a tunnel where the platform is below the street, on the paid side where any node it joins meets a paid link or
    is cut off by the paid side (`walkway_paid`). inside(tx, ty) says which tiles to keep (development). -> a report"""
    import geo as G_
    src = STATIONS_IN.format(city=G_.CITY_ID)
    if not os.path.exists(src): return {}
    entries = json.load(open(src, encoding='utf-8'))['stations']
    lines, keys, tags = station_platforms(entries, GEO)
    rows = platform_nodes(tiles, lines, keys, tags); PLATFORM_NODES.clear(); PLATFORM_NODES.update(rows)
    paid_at = collections.defaultdict(bool)
    for ls in tiles.values():
        for L in ls:
            if L.get('paid'):
                for e in (0, 1): p = L['line'][-e]; paid_at[(int(L['ends'][e]), int(round(p[0] * 16)), int(round(p[2] * 16)))] = True
    cut = {}
    if paid_at:   # the nodes the paid side cuts off, before the walkways
        keys, xy, _ = walk_nodes(tiles); X0 = paid_cut(tiles, len(keys))[0]
        cut = {(int(keys[i]), int(round(float(xy[i][0]) * 16)), int(round(-float(xy[i][1]) * 16))): True for i in np.flatnonzero(X0)}
    ids = {}; rep = collections.Counter(); km = collections.Counter()
    todo = [(sid, li, row) for sid in sorted(rows) for li, row in enumerate(rows[sid])]
    cs = np.array([[row['shape'].centroid.x, row['shape'].centroid.y] for _, _, row in todo], float).reshape(-1, 2)
    lands = land_of(cs) if 'AREAS' in S and len(cs) else np.full(len(cs), len(LAND) - 1)
    for (sid, li, row), land in zip(todo, lands.tolist()):
        rep['platform lines'] += 1; rep['nodes on them'] += len(row['nodes']); rep['nodes left out for their height'] += row['heights_left_out']
        if len(row['nodes']) < 2: rep['platform lines with fewer than two nodes on them: no walkway'] += 1; continue
        ls = lay_walkway(sid, li, row, int(land))
        paid = walkway_paid(row, paid_at, cut)
        rep['walkways'] += 1; rep['walkways on the paid side'] += paid
        for L in ls:
            t = ptile.tile_of(L['line'])
            if inside is not None and not inside(*t): continue
            if paid: L['paid'] = True
            if t not in ids: ids[t] = {x['id'] for x in tiles.get(t, ())}
            while L['id'] in ids[t]: L['id'] = h31(L['id'], 'again'); rep['ids taken, made again'] += 1
            ids[t].add(L['id']); tiles.setdefault(t, []).append(L)
            m = float(ptile.along(L['line'])[-1]); rep['links laid'] += 1; km['km laid'] += m / 1000
            if paid: km['km on the paid side'] += m / 1000
    rep.update({k: round(v, 2) for k, v in km.items()})
    out = dict(rep); log('platforms\' walkways:', out)
    return out


PLACE_KINDS = ('station', 'airport', 'hospital', 'centre', 'learning', 'building')


def place_kinds(t):
    """CORRIDOR_PLACES: the kinds of place an area's tags make it, in PLACE_KINDS' order: a station (railway or
    public_transport=station, building=train_station), an airport (aeroway=terminal or aerodrome), a hospital (amenity,
    healthcare or building=hospital), a centre (shop=mall), a place of learning (amenity or building=school, university,
    college, kindergarten), a building (any building but a roof)."""
    out = []
    if t.get('railway') == 'station' or t.get('public_transport') == 'station' or t.get('building') == 'train_station': out.append('station')
    if t.get('aeroway') in ('terminal', 'aerodrome'): out.append('airport')
    if 'hospital' in (t.get('amenity'), t.get('healthcare'), t.get('building')): out.append('hospital')
    if t.get('shop') == 'mall': out.append('centre')
    if t.get('amenity') in ('school', 'university', 'college', 'kindergarten') or t.get('building') in ('school', 'university', 'college', 'kindergarten'):
        out.append('learning')
    if t.get('building') not in (None, 'no', 'roof'): out.append('building')
    return out


def place_areas(GEO, pts):
    """CORRIDOR_PLACES: the map's areas (closed ways and multipolygons of GEO/osm/city.osm.pbf) that make a place (`place_kinds`)
    and hold one of pts ([(east, north)]): [(key, kinds, {'name', 'opening_hours'} as tagged, outline)], key ('w' or 'r', id).
    A building that is nothing more is read only where its first node lies within 0.01 degree of a point."""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not len(pts) or not os.path.exists(pbf): return []
    import osmium
    from shapely import wkb
    import geo as G_
    P = shapely.points(np.asarray(pts, float)); T = STRtree(P); near = set()
    lo, la = G_.inv(*np.asarray(pts, float).T)
    for a, b in zip(np.floor(np.asarray(lo) / 0.005).astype(int).tolist(), np.floor(np.asarray(la) / 0.005).astype(int).tolist()):
        for i in range(a - 2, a + 3):
            for j in range(b - 2, b + 3): near.add((i, j))
    fab = osmium.geom.WKBFactory(); out = []
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        if not o.is_area(): continue
        t = o.tags; ks = place_kinds(t)
        if not ks: continue
        try:
            if ks == ['building']:
                n = next(iter(next(iter(o.outer_rings()))))
                if (math.floor(n.lon / 0.005), math.floor(n.lat / 0.005)) not in near: continue
            g = G_.to_local(wkb.loads(fab.create_multipolygon(o), hex=True))
        except Exception: continue
        if not g.is_valid: g = g.buffer(0)
        if g.is_empty or not len(T.query(g, predicate='contains')): continue
        out.append((('w' if o.from_way() else 'r', o.orig_id()), ks, {k: t[k] for k in ('name', 'opening_hours') if k in t}, g))
    return out


def corridor_places(tiles, out, GEO, lines=None, areas=None):
    """CORRIDOR_PLACES: city/corridors.json, named in meta.json's `corridors`: each walked link of the map's corridors and lifts
    (CORRIDOR_IDS) with its place, by its middle: a station's, if on its paid side (within PAID_OUT of its platforms) or within
    PLACE_STATION of its platforms (lines: the station step's, {id: [line]}; the nearest), or in a station's area (the station
    whose platforms are nearest it, within PAID_OUT); else the smallest area that holds it of the first kind of PLACE_KINDS it
    is in (`place_areas`; areas: theirs, for a test): an airport, a hospital, a centre, a place of learning, a building; else
    none. A station is one place; every other area is one place (three buildings of one name are three). Each place with its
    kind, its name, its opening_hours as the map gives them (a station's from its own area, the smallest that holds one of its
    links) and whether it has any: {"places": [{"key", "kind", "name", "opening_hours", "hours"}], "links": {"tx_ty": [[id, the
    place's index or null]]}}. The bake does not say when a place shuts. -> a report"""
    import geo as G_
    L_ = [(t, L) for t, ls in sorted(tiles.items()) for L in ls if L['walk'] and L['src'][0] == 'w' and L['src'][1] in CORRIDOR_IDS]
    if not L_: return {}
    mids = np.array([ptile.midpoint(L['line'])[[0, 2]] * [1, -1] for _, L in L_], float)
    lines = STATION_LINES if lines is None else lines
    names = {}
    src = STATIONS_IN.format(city=G_.CITY_ID)
    if os.path.exists(src): names = {e['id']: e.get('name') for e in json.load(open(src, encoding='utf-8'))['stations']}
    sh = [(sid, platform_shape(ln)[0]) for sid in sorted(lines) for ln in lines[sid]]
    ST = STRtree([g for _, g in sh]) if sh else None
    A = place_areas(GEO, mids) if areas is None else areas
    AT = STRtree([a[3] for a in A]) if A else None
    holds = collections.defaultdict(list)
    if AT is not None:
        pi, ai = AT.query(shapely.points(mids), predicate='within')
        for p_, a_ in zip(pi.tolist(), ai.tolist()): holds[p_].append(a_)
    def nearest_station(g, reach):
        if ST is None: return None
        r = ST.query_nearest(g, max_distance=reach)
        r = np.asarray(r).reshape(-1)
        return sh[int(r[0])][0] if len(r) else None
    places, index = [], {}
    def place(key, kind, name, oh):
        if key not in index:
            index[key] = len(places); places.append(dict(key=key, kind=kind, name=name, opening_hours=oh, hours=oh is not None))
        elif oh is not None and places[index[key]]['opening_hours'] is None:
            places[index[key]].update(opening_hours=oh, hours=True)
        return index[key]
    links = collections.defaultdict(list); rep = collections.Counter(); km = collections.Counter()
    for k, (t, L) in enumerate(L_):
        P = shapely.points(mids[k]); ins = sorted(holds.get(k, ()), key=lambda a_: (A[a_][3].area, A[a_][0]))
        stn = [a_ for a_ in ins if 'station' in A[a_][1]]
        sid = nearest_station(P, PAID_OUT if L.get('paid') else PLACE_STATION)
        if sid is None and stn: sid = nearest_station(A[stn[0]][3], PAID_OUT)
        got = None
        if sid is not None:
            oh = next((A[a_][2].get('opening_hours') for a_ in stn if A[a_][2].get('opening_hours')), None)
            got = place(f'station:{sid}', 'station', names.get(sid), oh)
        elif stn:
            a_ = stn[0]; got = place('%s%d' % A[a_][0], 'station', A[a_][2].get('name'), A[a_][2].get('opening_hours'))
        else:
            for kind in PLACE_KINDS[1:]:
                mine = [a_ for a_ in ins if kind in A[a_][1]]
                if mine:
                    a_ = mine[0]; got = place('%s%d' % A[a_][0], kind, A[a_][2].get('name'), A[a_][2].get('opening_hours')); break
        links[f'{t[0]}_{t[1]}'].append([int(L['id']), got])
        kd = places[got]['kind'] if got is not None else 'none'; m = float(ptile.along(L['line'])[-1])
        rep[f'links: {kd}'] += 1; km[f'km: {kd}'] += m / 1000
    doc = {'places': places, 'links': {t: sorted(v, key=lambda x: x[0]) for t, v in sorted(links.items())}}
    json.dump(doc, open(f'{out}/corridors.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    META['corridors'] = 'corridors.json'
    for kd in PLACE_KINDS:
        n_ = [p_ for p_ in places if p_['kind'] == kd]
        if n_: rep[f'places: {kd}'] = len(n_); rep[f'places with opening_hours: {kd}'] = sum(p_['hours'] for p_ in n_)
    rep.update({k: round(v, 2) for k, v in km.items()}); rep['bytes'] = os.path.getsize(f'{out}/corridors.json')
    out_ = dict(sorted(rep.items())); log("corridors' places:", out_)
    return out_


# ------------------------------------------------------------------ the stations' nodes (city/stations.json)
STATIONS_IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared', 'movement', '{city}', 'stations.json')
STATION_NODE = {'station': 'station', 'stop': 'stop', 'wharf': 'wharf'}   # the kind of node that marks each kind of S's entries
STATIONS_REPORT, META = {}, {}
PLURAL = {'station': 'stations', 'stop': 'stops', 'wharf': 'wharves'}


def timetable_stops(GEO):
    """{stop id: (lon, lat, location_type, parent, platform_code)} from the timetable the bake keeps beside its other inputs:
    Sydney's GEO/misc/gtfs.zip, Melbourne's GEO/misc/ptv-gtfs.zip (a zip of zips, one for each mode; a stop in two of them
    stands at one point in both). Empty if neither is there."""
    import csv, io, zipfile
    out = {}
    def read(z):
        if 'stops.txt' not in z.namelist(): return
        for r in csv.DictReader(io.TextIOWrapper(z.open('stops.txt'), 'utf-8-sig')):
            try: out[r['stop_id']] = (float(r['stop_lon']), float(r['stop_lat']), r.get('location_type') or '0', r.get('parent_station') or '',
                                      r.get('platform_code') or '')
            except (KeyError, ValueError): pass
    for f in ('gtfs.zip', 'ptv-gtfs.zip'):
        path = f'{GEO}/misc/{f}'
        if not os.path.exists(path): continue
        with zipfile.ZipFile(path) as z:
            read(z)
            for n in z.namelist():
                if n.endswith('.zip'):
                    with zipfile.ZipFile(io.BytesIO(z.read(n))) as zz: read(zz)
    return out


STATION_LINES = {}   # the station step's platform lines, {id: [line]}, for CORRIDOR_PLACES


def station_inputs(entries, GEO, keep=False):
    """STOP_AREAS' and PLATFORM_LINES' readings of the map for S's entries (`stop_areas`, `relation_platforms`, `area_owners`):
    (areas, dead, rel, got, stray, owners). keep: kept in S for the station step to take once (the walkways read them first)."""
    c = S.pop('_station_in', None)
    if c is not None and c[0] == GEO: return c[1]
    areas, dead, owners = [], [], []
    if STOP_AREAS: areas, dead = stop_areas(GEO)
    P = S.get('PAID') or {}
    want = [k for a in areas for k in a[5]] if PLATFORM_LINES else []
    rel, got, stray = relation_platforms(GEO, P.get('named') or [], want) if PLATFORM_LINES and (P.get('platforms') or want) else ([], {}, {})
    if STOP_AREAS:
        centres = {}
        for a in areas:   # an area of platforms alone is placed at their middle
            pts = [q for k in a[5] if k in got for ln in got[k][1] for q in ln]
            if pts: centres[a[0]] = tuple(float(v) for v in np.mean(np.array(pts, float), axis=0))
        owners = area_owners(areas, entries, centres)
    v = (areas, dead, rel, got, stray, owners)
    if keep: S['_station_in'] = (GEO, v)
    return v


def station_platform_lines(entries, areas, rel, got, stray, owners, keys=None):
    """PLATFORM_LINES: `platform_lines` on `station_inputs`' readings, the platforms of each station's own stop areas among them.
    keys: {id: [the map's key of each line]}, filled. -> (lines, the report, how many platforms the own stop areas hold)"""
    own, hold = collections.defaultdict(list), {}
    for a, o in zip(areas, owners):
        for k in a[5]:
            if k in got and is_rail_platform(got[k][0]):
                if hold.get(k) is None: hold[k] = o
                if o is not None: own[o].append((k, got[k][1]))
    lines, prep = platform_lines(entries, S.get('PAID') or {}, rel, own, hold, stray, keys=keys)
    return lines, prep, sum(len(v) for v in own.values())


def station_platforms(entries, GEO):
    """PLATFORM_WALKS: each train station's platform lines as stations.json gives them, the map's key of each, and those
    platforms' tags. -> (lines, keys, tags)"""
    areas, dead, rel, got, stray, owners = station_inputs(entries, GEO, keep=True)
    keys = collections.defaultdict(list)
    lines, _, _ = station_platform_lines(entries, areas, rel, got, stray, owners, keys)
    return lines, keys, platform_tags(GEO, {k for ks in keys.values() for k in ks if k is not None})


def station_places(xy, kind):
    """PLACE_NOT_ENTRANCE: which of walk_nodes' nodes is a station's own point that `attach_stops` marked (S['stop']'s stations
    not a light rail's or tram's, with no entrance within ENTRANCE_NEAR): a node marked 'station' within 3.05 m of one.
    -> a bool for each node, or None"""
    stops = S.get('stop') or []
    ent = np.array([[x, y] for sk, x, y, *_ in stops if sk == 'entrance'], float).reshape(-1, 2)
    pts = []
    from scipy.spatial import cKDTree
    et = cKDTree(ent) if len(ent) else None
    for sk, x, y, co, sid, tg in stops:
        if sk != 'station' or tg.get('station') in ('light_rail', 'tram') or tg.get('light_rail') == 'yes' or tg.get('tram') == 'yes': continue
        if et is not None and et.query_ball_point((x, y), ENTRANCE_NEAR): continue
        pts.append((x, y))
    st = np.flatnonzero(kind == 'station')
    out = np.zeros(len(xy), bool)
    if not pts or not len(st): return out
    d, _ = cKDTree(np.array(pts, float)).query(xy[st]); out[st[d <= 3.05]] = True
    return out


def door_walks(rows, at, keys, xy, lines, starts, G):
    """DOOR_WALKS: for each train station's row of stations.json with platforms, beside its nodes, each door's straight line in
    plan to its platforms (the nearest of them, 0 on one) and its walk from them along the walking links (G, the graph of every
    walking link on walk_nodes' nodes, `paid_cut`), each in metres to a tenth, or null where no walk of DOOR_WALK_LIMIT or less
    reaches it: "straight" and "walked". The walk starts from the nodes on each platform at its storey (starts, `platform_nodes`)
    at no cost, and from the ends of the mapped links at its storey lying on it, and where a platform has neither, from the
    nodes at its storey within PW_NEAR, each at its distance (PW_NEAR_ANY: at any storey, where no platform of the station
    has any of these). A door is the
    node of its key among those the row's entry took (`at`), the nearest its platforms. -> a report"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    n = len(keys); rep = collections.Counter()
    want = {int(t[0][0]) for sid in lines for row in starts.get(sid, ()) for t in row['nodes'] + row.get('lying', []) + row['near']}
    m = np.isin(keys, np.fromiter(want, np.int64, len(want))) if want else np.zeros(n, bool)
    idx = {(int(keys[i]), int(round(xy[i][0] * 16)), int(round(-xy[i][1] * 16))): int(i) for i in np.flatnonzero(m)}
    jobs = []
    for i, r in enumerate(rows):
        sid = r['id']
        if sid not in lines or not lines[sid]: continue
        st = {}
        for row in starts.get(sid, ()):
            for t in row['nodes']:
                if t[0] in idx: st[idx[t[0]]] = 0.0
            for t in row.get('lying', []) + row['near']:
                if t[0] in idx: st[idx[t[0]]] = min(st.get(idx[t[0]], math.inf), t[2])
        jobs.append((i, st))
    v0 = n; c = G.tocoo(); vu, vv, vw = [], [], []
    for k, (i, st) in enumerate(jobs):
        for j, d in st.items(): vu.append(v0 + k); vv.append(j); vw.append(max(d, 1e-3))
    NA = n + len(jobs)
    GA = coo_matrix((np.r_[c.data, vw], (np.r_[c.row, vu], np.r_[c.col, vv])), shape=(NA, NA)).tocsr()
    for k, (i, st) in enumerate(jobs):
        r = rows[i]; U = shapely.union_all([platform_shape(ln)[0] for ln in lines[r['id']]])
        D = dijkstra(GA, directed=True, indices=v0 + k, limit=DOOR_WALK_LIMIT) if st else None
        mine = at[i][1] if i < len(at) else []
        sl, wk = [], []
        for key in r['nodes']:
            cand = [j for j in mine if int(keys[j]) == int(key)] or [int(j) for j in np.flatnonzero(keys == int(key))]
            if not cand: sl.append(None); wk.append(None); rep['doors: no node of their key'] += 1; continue
            j = min(cand, key=lambda j_: float(shapely.distance(U, shapely.points(xy[j_]))))
            sl.append(round(float(shapely.distance(U, shapely.points(xy[j]))), 1))
            w = float(D[j]) if D is not None else math.inf
            wk.append(round(w, 1) if np.isfinite(w) else None)
            rep['doors'] += 1; rep['doors with a walk'] += int(bool(np.isfinite(w)))
            if np.isfinite(w) and w > 1.5 * sl[-1] and w - sl[-1] > 10: rep['doors whose walk is over 1.5 times the straight line and 10 m more'] += 1
        r['straight'], r['walked'] = sl, wk
        rep['stations'] += 1; rep['stations with no start on their platforms'] += int(not st)
        rep['stations started from the nodes near their platforms at any storey (PW_NEAR_ANY)'] += int(any(row.get('near_any') for row in starts.get(r['id'], ())))
    out = {f'doors\' walks: {k}': v for k, v in sorted(rep.items())}
    log('doors\' walks:', out)
    return out


def station_nodes(tiles, out, GEO):
    """city/stations.json, [{"id", "nodes": [keys]}]: for each station, stop group and wharf of
    shared/movement/<city>/stations.json, the network's nodes people leave it by. They are found from its entrances there,
    else from its platforms (the timetable's stops for the ids its feeds use, a station's own and its children), else from
    its place: from each entrance and platform the nearest node of the walking network marked as its kind (a station's
    entrance, a stop, a wharf), and from its place every such node, within reach (STOP_REACH: 25 m of an entrance, 40 m of
    a platform, and of a place 60 m for a station or wharf and 25 m for a stop); else the nearest node of any walking link
    within the same reach. An entry none of whose places has a node within reach is left out. PAID_MARK: a stop or wharf
    takes no node a station's paid side cuts off (`paid_cut`), and a station's node there moves (`paid_doors`). STOP_AREAS: a
    station's doors are the entrances of its own stop area (`stop_areas`, `area_owners`, `place_stations`), and a door is on
    two stations' lists only where the map gives it to both (`shared_doors`). AREA_DOORS: its own stop area's entrances
    that S's list lacks are doors too (`area_doors`). DEAD_DOORS: an entrance the map tags as not open is none
    (`entrance_dead`). PLATFORM_LINES: a train station's entry carries "platforms", its platforms as lines, as the map draws
    them (`platform_lines`), those its own stop areas hold among them. Every node
    listed that carries no mark is then marked in `tiles`, with its entry's kind (marks, mark), so call it before the tiles are written. Returns
    the file's name, or None where there is no such file for the city."""
    import geo as G_
    src = STATIONS_IN.format(city=G_.CITY_ID)
    if not os.path.exists(src): return None
    entries = json.load(open(src, encoding='utf-8'))['stations']
    tt = timetable_stops(GEO) if any(not e.get('entrances') for e in entries) else {}
    keys, xy, kind = walk_nodes(tiles)
    X = G1 = None
    if PAID_MARK: X, G1 = paid_cut(tiles, len(keys))
    owners_at = held = None; arep = {}
    areas, dead, rel, got, stray, owners = station_inputs(entries, GEO)
    P = S.get('PAID') or {}
    if STOP_AREAS: owners_at, held, arep = entrance_owners(areas, owners, xy)
    places = station_places(xy, kind) if PLACE_NOT_ENTRANCE else None
    rows, rep, at = place_stations(entries, keys, xy, kind, tt, S.get('LIMIT'), avoid=X, owners_at=owners_at, held=held,
                                   dead=dead if DEAD_DOORS else None, places=places)
    rep.update(arep)
    if DEAD_DOORS: rep["entrances the map tags as not open"] = [f'n{d[2]} {d[3]}' + (f' "{d[4]}"' if d[4] else '') for d in dead]
    if X is not None: rep.update(paid_doors(entries, rows, at, keys, xy, X, G1))
    if STOP_AREAS and AREA_DOORS: rep.update(area_doors(entries, rows, at, keys, xy, areas, owners, GEO, avoid=X))
    lines, pkeys = {}, collections.defaultdict(list)
    if PLATFORM_LINES:
        lines, prep, n_own = station_platform_lines(entries, areas, rel, got, stray, owners, pkeys); rep.update(prep)
        rep["platforms: the stations' own stop areas hold"] = n_own
    if STOP_AREAS: rep.update(shared_doors(entries, rows, at, keys, xy, owners_at or {}, lines))
    for r in rows:
        if r['id'] in lines: r['platforms'] = lines[r['id']]
    if DOOR_WALKS and lines and 'road' in S:
        if G1 is None: G1 = paid_cut(tiles, len(keys))[1]
        starts = PLATFORM_NODES or platform_nodes(tiles, lines, pkeys, platform_tags(GEO, {k for ks in pkeys.values() for k in ks if k is not None}))
        rep.update(door_walks(rows, at, keys, xy, lines, starts, G1))
    STATION_LINES.clear(); STATION_LINES.update(lines)
    want, mrep = marks(rows, at, keys, xy, kind)
    MARKS.clear(); MARKS.update(want); mark(tiles)
    json.dump(rows, open(f'{out}/stations.json', 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    STATIONS_REPORT.clear(); STATIONS_REPORT.update(rep); STATIONS_REPORT.update(mrep); META['stations'] = 'stations.json'
    log('stations', len(rows), 'of', len(entries), rep, mrep)
    return 'stations.json'


MARK_FIRST = ('station', 'wharf', 'stop')   # of entries of two kinds listing one node with no mark, the kind that marks it
MARKS = {}                                  # (key, east * 16, south * 16) of a node: the kind it is to be marked


def marks(rows, at, keys, xy, kind):
    """The nodes the stations' entries list (place_stations' rows, and `at`: each row's kind and the indices of its nodes in
    walk_nodes' arrays) that carry no mark, each with the kind to mark it: its entry's, or of entries of two kinds, the first
    in MARK_FIRST. A node already marked keeps its mark. -> ({(key, east * 16, south * 16): kind}, what was found)."""
    by = collections.defaultdict(set)
    for nk, ns in at:
        for n in ns: by[n].add(nk)
    want, rep = {}, collections.Counter()
    for n, ks in sorted(by.items()):
        if len(ks) > 1: rep['listed nodes: listed by entries of two kinds ' + ' and '.join(sorted(ks))] += 1
        if kind[n] is not None:
            rep['listed nodes: already marked, as their entry\'s kind' if kind[n] in ks else 'listed nodes: already marked, as another kind'] += 1
            continue
        k = next(m for m in MARK_FIRST if m in ks)
        want[(int(keys[n]), int(round(xy[n][0] * 16)), int(round(-xy[n][1] * 16)))] = k; rep[f'listed nodes: marked now, {k}'] += 1
    after = kind.copy()
    for n in by: after[n] = after[n] or next(m for m in MARK_FIRST if m in by[n])
    listed = {int(keys[n]) for n in by}
    marked = collections.Counter(int(k) for k, m in zip(keys, after) if m is not None and int(k) in listed)
    two = sorted(k for k, c in marked.items() if c > 1)
    rep['listed keys that two marked nodes in the city share'] = len(two)
    if two: rep['listed keys that two marked nodes share'] = two[:20]
    return want, {k: rep[k] for k in sorted(rep)}


def mark(tiles):
    """Marks, in {tile: [link]}, the ends of links at the nodes in MARKS (see marks). -> how many link ends it marked."""
    n = 0
    for ls in tiles.values():
        for L in ls:
            for e in (0, 1):
                p = L['line'][-e]; k = MARKS.get((L['ends'][e], int(round(p[0] * 16)), int(round(p[2] * 16))))
                if k is not None and L['nodes'][e] is None: L['nodes'][e] = k; n += 1
    return n


def _mark_tile(f):   # a p tile written again with its stations' nodes marked, if any is in it: whether it was
    tx, ty = map(int, os.path.basename(f).split('.')[0].split('_'))
    links = ptile.unpack(f)
    if not mark({0: links}): return False
    ptile.pack(f[:-3] if f.endswith('.gz') else f, tx, ty, links); return True


def walk_nodes(tiles):
    """Every node of a walking link in {tile: [link]}, once: its key, its point (east, north) and what it is (ptile.NODES).
    A node is its key and its point together: keys are 31-bit hashes, and a few are shared by nodes far apart."""
    seen, keys, xy, kind = set(), [], [], []
    for ls in tiles.values():
        for L in ls:
            if not L['walk']: continue
            for e in (0, 1):
                p = L['line'][-e]; n = (L['ends'][e], round(p[0] * 16), round(p[2] * 16))
                if n in seen: continue
                seen.add(n); keys.append(L['ends'][e]); xy.append((p[0], -p[2])); kind.append(L['nodes'][e])
    return np.array(keys, dtype=np.int64), np.array(xy, float).reshape(-1, 2), np.array(kind, dtype=object)


def paid_cut(tiles, n):
    """PAID_MARK: the walking links of {tile: [link]} as a graph on walk_nodes' n nodes (in its order), and the nodes a
    station's paid side cuts off: those not on the main piece of their part of the network once the links marked `paid` are
    taken out (the part's largest piece). A node only marked links meet is a piece of its own, so it is cut off too. A
    link's length is its own (`length`, as `_walk_ends` gives it) or its line's. -> (a bool for each node, the graph)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    idx, a, b, ln, pd = {}, [], [], [], []
    for ls in tiles.values():
        for L in ls:
            if not L['walk']: continue
            for e, out in ((0, a), (1, b)):
                p = L['line'][-e]; out.append(idx.setdefault((L['ends'][e], round(p[0] * 16), round(p[2] * 16)), len(idx)))
            ln.append(L['length'] if L.get('length') is not None else float(ptile.along(L['line'])[-1])); pd.append(bool(L.get('paid')))
    assert len(idx) == n, (len(idx), n)
    a, b, ln, pd = np.array(a, int), np.array(b, int), np.array(ln, float) + 1e-3, np.array(pd, bool)
    def graph(m):   # of two links between the same nodes, the shorter (a sparse matrix would add them); no loops
        u, v, w = np.minimum(a[m], b[m]), np.maximum(a[m], b[m]), ln[m]; o = np.lexsort((w, v, u)); u, v, w = u[o], v[o], w[o]
        k = (u != v) & np.r_[True, (u[1:] != u[:-1]) | (v[1:] != v[:-1])]; u, v, w = u[k], v[k], w[k]
        return coo_matrix((np.r_[w, w], (np.r_[u, v], np.r_[v, u])), shape=(n, n)).tocsr()
    G1 = graph(np.ones(len(a), bool))
    _, lab1 = connected_components(G1, directed=False)
    k0, lab0 = connected_components(graph(~pd), directed=False)
    size0 = np.bincount(lab0, minlength=k0); p1 = np.empty(k0, int); p1[lab0] = lab1
    o = np.lexsort((np.arange(k0), -size0, p1)); first = np.ones(k0, bool); first[1:] = p1[o][1:] != p1[o][:-1]
    main = np.zeros(k0, bool); main[o[first]] = True
    X = ~main[lab0]
    log('paid sides: walking nodes cut off from their part of the network', int(X.sum()), 'of', n); return X, G1


def paid_doors(entries, rows, at, keys, xy, X, G1):
    """PAID_MARK: a station's node (place_stations' rows and `at`) that its paid side cuts off (X, `paid_cut`) moves to the
    nearest node on the main piece, walking through the paid side (G1); one with none within PAID_DOOR_MOVE is dropped where
    the station keeps another node, else moves as far as it must. Changes rows and at in place. -> what was done, door by door"""
    from scipy.sparse.csgraph import dijkstra
    import geo as G_
    names = {e['id']: e.get('name') for e in entries}
    def ll(i): lo, la = G_.inv(float(xy[i][0]), float(xy[i][1])); return (round(float(la), 6), round(float(lo), 6))
    tgt = {}
    for i in sorted({i for nk, ns in at if nk == 'station' for i in ns if X[i]}):
        D = dijkstra(G1, indices=i, limit=2000.0); D[X] = np.inf; j = int(np.argmin(D))
        tgt[i] = (j, round(float(D[j]), 1)) if np.isfinite(D[j]) else (None, None)
    done, rep = [], collections.Counter()
    for r, (nk, ns) in enumerate(at):
        bad = [i for i in ns if nk == 'station' and X[i]]
        if not bad: continue
        other = any(not X[i] for i in ns) or any(tgt[i][1] is not None and tgt[i][1] <= PAID_DOOR_MOVE for i in bad)
        new = {}
        for i in bad:
            j, d = tgt[i]
            if j is not None and d <= PAID_DOOR_MOVE: new[i] = j; how = 'moved'
            elif other: new[i] = None; how = f'dropped: no node within {PAID_DOOR_MOVE:.0f} m, and the station keeps another'
            elif j is not None: new[i] = j; how = f'moved beyond {PAID_DOOR_MOVE:.0f} m: the station has no other'
            else: new[i] = i; how = 'kept: no way out within 2 km'
            rep[how] += 1
            done.append(dict(id=rows[r]['id'], name=names.get(rows[r]['id']), node=int(keys[i]), at=ll(i), how=how, m=d,
                             to=None if new[i] is None else int(keys[new[i]]), to_at=None if new[i] is None else ll(new[i])))
        ki = collections.defaultdict(list)
        for i in ns: ki[int(keys[i])].append(i)
        ks, ix = [], []
        for k in rows[r]['nodes']:
            for i in ki.get(k, ()):
                j = new.get(i, i)
                if j is not None: ks.append(int(keys[j])); ix.append(j)
        rows[r]['nodes'] = list(dict.fromkeys(ks)); at[r] = (nk, sorted(set(ix)))
    log("paid sides: stations' nodes cut off", dict(rep))
    for d in done: log('  door:', d)
    return {"stations' nodes a paid side cuts off": {k: rep[k] for k in sorted(rep)}, "stations' nodes a paid side cut off, one by one": done}


def place_stations(entries, keys, xy, kind, tt, limit=None, avoid=None, owners_at=None, held=None, dead=None, places=None):
    """station_nodes' rows for S's entries, from the walking network's nodes (walk_nodes) and the timetable's stops
    (timetable_stops), and what was found, for the log and the hand-over. avoid: a bool for each of walk_nodes' nodes, true
    where a stop's or wharf's entry may not take it (a station's paid side cuts it off, `paid_cut`), or None. STOP_AREAS
    (`entrance_owners`): owners_at, {node: the stations whose stop areas hold an entrance it stands on}, and held, the map's
    entrances the stop areas hold; a station's entrance in S's list that is one of those (within 1 m) and none of whose stop
    areas is the station's own is left out, and its entry takes no node that stands on such an entrance. dead: the entrances
    the map tags as not open (`stop_areas`, `entrance_dead`), [(x, y, node id, the tag, name)]: a station's entrance in S's
    list within 1 m of one is left out, whoever's list it is on, and no station takes a node within ENT_AT of one. places
    (PLACE_NOT_ENTRANCE, `station_places`): a bool for each node, true at a station's own point, which no entrance takes."""
    import geo as G_
    from scipy.spatial import cKDTree
    every = cKDTree(xy) if len(xy) else None
    marked = {k: (cKDTree(xy[kind == k]), np.flatnonzero(kind == k)) for k in ('station', 'stop', 'wharf') if (kind == k).any()}
    ok = None if avoid is None or not avoid.any() else ~avoid   # the trees a stop's or wharf's entry reads, without the nodes it avoids
    every_ok = (cKDTree(xy[ok]), np.flatnonzero(ok)) if ok is not None and ok.any() else None
    marked_ok = {k: (cKDTree(xy[(kind == k) & ok]), np.flatnonzero((kind == k) & ok)) for k in ('station', 'stop', 'wharf')
                 if ok is not None and ((kind == k) & ok).any()}
    children = collections.defaultdict(list)
    for i, (_, _, lt, par, *_) in tt.items():
        if par and lt in ('', '0'): children[par].append(i)
    def platform(i):   # a stop of the timetable a train or a tram stops at: not a stand for the buses that replace it
        return i in tt and tt[i][2] in ('', '0') and 'replacement' not in (tt[i][4] if len(tt[i]) > 4 else '').lower()
    def near(tr, ix, p, reach, every_one=False, skip=None):   # (key, distance) of the nodes of a tree within reach of p, nearest
        js = tr.query_ball_point(p, reach)          # first, and of two as near, the smaller key: whatever order the nodes came in
        c = sorted((round(float(np.hypot(*(xy[ix[j]] - p))), 4), int(keys[ix[j]]), int(ix[j])) for j in js)
        if skip is not None:
            c2 = [x for x in c if not skip(x[2])]
            if c and (not c2 or c2[0] != c[0]): rep['nodes passed over: on an entrance of another stop area, or one not open'] += 1
            c = c2
        return [(k, d, n) for d, k, n in (c if every_one else c[:1])]
    def nearest(P, reach, nk, every_marked=False, skip=None):   # the nearest marked node of kind nk within reach of each point (or
        got = []                                                 # all of them), else the nearest node of any walking link
        mk, ev = (marked_ok, every_ok) if ok is not None and nk != 'station' else (marked, (every, np.arange(len(xy))) if every is not None else None)
        for p in P:
            m = near(*mk[nk], p, reach, every_marked, skip) if nk in mk else []
            if m: got += [(k, d, True, n) for k, d, n in m]; continue
            a = near(*ev, p, reach, skip=skip) if ev is not None else []
            got.append((a[0][0], a[0][1], False, a[0][2]) if a else None)
        return got
    rows, rep, ent_d, left, at, gone = [], collections.Counter(), [], [], [], []
    dtree = cKDTree(np.array([d[:2] for d in dead], float)) if dead else None
    dead_at = set(j for ns in (cKDTree(xy).query_ball_point(dtree.data, ENT_AT) if dtree is not None and len(xy) else []) for j in ns)
    for e in entries:
        nk = STATION_NODE.get(e.get('kind'), 'stop'); found, how = [], None
        ents = [(x['lon'], x['lat']) for x in e.get('entrances') or []]
        skip = None
        if nk == 'station' and dtree is not None:
            if dead_at: skip = lambda n: n in dead_at
            if ents:
                keep = []
                for x, p in zip(e['entrances'], np.column_stack(G_.fwd(*np.array(ents).T))):
                    js = dtree.query_ball_point(p, 1.0)
                    if js:
                        rep["entrances left out: the map tags them not open"] += 1
                        gone.append((e['id'], e.get('name'), x.get('name') or '', [f'n{dead[j][2]} {dead[j][3]}' for j in js]))
                    else: keep.append((x['lon'], x['lat']))
                ents = keep
        if nk == 'station' and held is not None:
            sid = e['id']; sk_ = skip
            skip = (lambda n, sid=sid, sk_=sk_: (n in owners_at and sid not in owners_at[n]) or bool(sk_ and sk_(n))) if owners_at else sk_
            if ents:
                keep = []
                for x, p in zip([x for x in e['entrances'] if (x['lon'], x['lat']) in set(ents)], np.column_stack(G_.fwd(*np.array(ents).T))):
                    js = held[0].query_ball_point(p, 1.0)
                    o = frozenset().union(*(held[1][j] for j in js)) if js else None
                    if o is not None and sid not in o:
                        rep["entrances left out: the map's stop areas give them to another"] += 1
                        gone.append((sid, e.get('name'), x.get('name') or '', sorted({a for j in js for a in held[2][j]})))
                    else: keep.append((x['lon'], x['lat']))
                ents = keep
        if ents:
            EP = np.column_stack(G_.fwd(*np.array(ents).T))
            g = nearest(EP, STOP_REACH['entrance'], nk, skip=skip)
            if places is not None and nk == 'station' and any(x and places[x[3]] for x in g):   # PLACE_NOT_ENTRANCE
                c0 = rep['nodes passed over: on an entrance of another stop area, or one not open']
                g2 = nearest(EP, STOP_REACH['entrance'], nk, skip=lambda n, sk_=skip: bool(places[n]) or bool(sk_ and sk_(n)))
                rep['nodes passed over: on an entrance of another stop area, or one not open'] = c0
                rep["entrances whose node was a station's own point: another taken"] += sum(1 for x, y in zip(g, g2) if x and places[x[3]] and y)
                rep["entrances whose node was a station's own point: none other within reach"] += sum(1 for x, y in zip(g, g2) if x and places[x[3]] and not y)
                g = g2
            found = [x for x in g if x]; how = 'entrances'
            rep['entrances'] += len(g); rep['entrances with a marked node'] += sum(bool(x and x[2]) for x in g)
            rep["entrances with only a walking link's node"] += sum(bool(x and not x[2]) for x in g)
            rep['entrances with no node within reach'] += sum(x is None for x in g); ent_d += [x[1] for x in found]
        if not found:
            ids = [i for f in e.get('feeds') or [] for i in f.get('ids') or []]
            pl = [tt[i] for i in ids if platform(i)] + [tt[c] for i in ids for c in children.get(i, ()) if platform(c)]
            if pl:
                found = [x for x in nearest(np.column_stack(G_.fwd(*np.array([q[:2] for q in pl]).T)), STOP_REACH['platform'], nk, skip=skip) if x]
                how = 'platforms'
        if not found and e.get('lat') is not None:
            found = [x for x in nearest(np.column_stack(G_.fwd(np.array([e['lon']]), np.array([e['lat']]))), STOP_REACH[nk], nk, True, skip=skip) if x]
            how = 'place'
        if not found:
            P = np.column_stack(G_.fwd(np.array([e['lon']]), np.array([e['lat']])))[0] if e.get('lat') is not None else None
            inb = P is not None and (limit is None or limit.contains(shapely.points(*P)))
            why = 'no walking node within reach' if inb else 'beyond the baked area'
            rep[f"{PLURAL.get(e.get('kind'))} left out: {why}"] += 1
            left.append((e['id'], e.get('name'), why, round(float(every.query(P)[0]), 1) if P is not None and every is not None else None)); continue
        rows.append({'id': e['id'], 'nodes': list(dict.fromkeys(x[0] for x in found))}); at.append((nk, sorted({x[3] for x in found})))
        rep[f"{PLURAL.get(e.get('kind'))} placed by their {how}"] += 1
        rep[f'nodes from {how}, marked'] += sum(x[2] for x in found); rep[f"nodes from {how}, a walking link's"] += sum(not x[2] for x in found)
    rep = {k: rep[k] for k in sorted(rep)}
    if ent_d: rep['an entrance to its node, m (median, 90%, furthest)'] = [round(float(np.percentile(ent_d, q)), 1) for q in (50, 90, 100)]
    if left: rep['left out (id, name, why, nearest walking node, m)'] = left
    if gone: rep["entrances left out, one by one (id, station, the entrance's name, the stop areas that hold it)"] = gone
    return rows, rep, at


def station_name(s):
    """A station's name shorn of what does not name its place, lower case: anything after a comma or in brackets, and the
    words for the mode and the station ('Caulfield railway station, Sir John Monash Drive, ...', 'Parliment (Train)', 'Town Hall
    Train Station', 'Westmead Light Rail')."""
    s = re.sub(r'\(.*?\)', ' ', (s or '').lower().split(',')[0])
    s = re.sub(r'\b(railway|train|trains|metro|light rail|lightrail|station|stn|stop|platforms?|interchange)\b', ' ', s)
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', s).split())


def name_agree(a, b):
    """How well two names shorn by station_name agree: 1 the same, AREA_NAME where one begins the other at a word ('jolimont'
    and 'jolimont mcg'), else difflib's ratio if AREA_NAME or more, else 0."""
    if not a or not b: return 0.0
    if a == b: return 1.0
    if a.startswith(b + ' ') or b.startswith(a + ' '): return AREA_NAME
    import difflib
    r = difflib.SequenceMatcher(None, a, b).ratio()
    return r if r >= AREA_NAME else 0.0


def _area_mode(t):   # the mode of a stop area's stop position or station, from its tags: 'light' (light rail or a tram), 'metro', 'train'
    if t.get('light_rail') == 'yes' or t.get('tram') == 'yes' or t.get('station') in ('light_rail', 'tram') or t.get('railway') == 'tram_stop': return 'light'
    if t.get('subway') == 'yes' or t.get('station') == 'subway': return 'metro'
    if t.get('train') == 'yes' or t.get('station') == 'train': return 'train'
    return None


LIFECYCLE = ('construction', 'disused', 'proposed', 'abandoned', 'planned', 'demolished', 'razed', 'removed', 'was')


def entrance_dead(t):
    """An entrance the map tags as not open (round 28, item 4): under construction, disused or proposed, or another lifecycle
    of LIFECYCLE: railway=construction (or disused, ...) on an entrance (the lifecycle's own key names one, construction=
    subway_entrance, or the node carries entrance=*; a proposed station's or stop position's node is no entrance), or a key
    with a lifecycle prefix on entrance (disused:entrance=*) or whose value names an entrance (construction:railway=
    subway_entrance), that the live key does not carry too (a node tagged railway=subway_entrance and construction:railway=subway_entrance is built, its prefix left over:
    Sydney's Gadigal, open since 2024). -> the tag that says so, or None. t: a mapping of the node's tags."""
    t = dict(t)
    if t.get('railway') in LIFECYCLE:
        return f"railway={t['railway']}" if 'entrance' in (t.get(t['railway']) or '') or 'entrance' in t else None
    for k, v in sorted(t.items()):
        pre, _, base = k.partition(':')
        if pre in LIFECYCLE and base and (base == 'entrance' or 'entrance' in (v or '')) and t.get(base) != v: return f'{k}={v}'
    return None


def is_rail_platform(t):
    """A stop area's platform member that is a train's or a metro's: railway=platform, or public_transport=platform with
    train or subway=yes; not light rail's, a tram's or a bus's (`paid_train`, light_rail=yes, a network named Light Rail)."""
    t = dict(t)
    if not (t.get('railway') == 'platform' or t.get('public_transport') == 'platform' and (t.get('train') == 'yes' or t.get('subway') == 'yes')): return False
    if t.get('light_rail') == 'yes' or t.get('tram') == 'yes' or 'Light Rail' in t.get('network', '') or t.get('highway') in ('bus_stop', 'platform'): return False
    return paid_train(t)


def stop_areas(GEO):
    """STOP_AREAS: the map's stop areas (relations public_transport=stop_area of GEO/osm/city.osm.pbf) that hold entrances (a
    member node tagged railway=subway_entrance or train_station_entrance, or entrance=*) or platforms, in the bake's metres:
    [(relation id, [its name and its stations' names], {its modes: 'light' (light rail or a tram), 'metro', 'train'}, [(x,
    y) of each open entrance], [their node ids], [('w' or 'r', id) of each member in the role platform], {the node ids of
    its entrances the map makes a station's: tagged railway=subway_entrance or train_station_entrance, or in the role
    entrance, subway_entrance or train_station_entrance}), and the entrances
    the map tags as not open (`entrance_dead`), whether a stop area holds them or not: [(x, y, node id, the tag, name)].
    An area's modes are its name's (light rail, tram, metro) and its stop positions' and stations' (`_area_mode`)."""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): log('no OpenStreetMap extract at', pbf, '- no stop areas'); return [], []
    import osmium
    import geo as G_
    ent, stn, out, dead, left, rail = {}, {}, [], [], [], set()
    lc = [f'{p}:{k}' for p in LIFECYCLE for k in ('railway', 'entrance')]
    for o in osmium.FileProcessor(pbf).with_filter(osmium.filter.KeyFilter('railway', 'public_transport', 'entrance', *lc)):
        t = o.tags
        if o.is_node():
            if not o.location.valid(): continue
            if t.get('railway') in ('subway_entrance', 'train_station_entrance') or 'entrance' in t or t.get('railway') in LIFECYCLE or any(k in t for k in lc):
                why = entrance_dead(t)
                x, y = G_.fwd(o.location.lon, o.location.lat)
                if why: dead.append((float(x), float(y), o.id, why, t.get('name')))
                elif t.get('railway') in ('subway_entrance', 'train_station_entrance') or 'entrance' in t: ent[o.id] = (float(x), float(y))
                if not why and t.get('railway') in ('subway_entrance', 'train_station_entrance'): rail.add(o.id)
                if not why and any(k.partition(':')[0] in LIFECYCLE and 'entrance' in k + (v or '') for k, v in t): left.append(o.id)
            if t.get('railway') in ('station', 'halt', 'stop', 'tram_stop') or t.get('public_transport') in ('station', 'stop_position'):
                stn[o.id] = (t.get('name') if t.get('railway') in ('station', 'halt') or t.get('public_transport') == 'station' else None, _area_mode(t))
        elif o.is_relation() and t.get('public_transport') == 'stop_area':
            ns = [m.ref for m in o.members if m.type == 'n']; e = [r for r in ns if r in ent]
            pl = [(m.type, m.ref) for m in o.members if m.role == 'platform' and m.type in ('w', 'r')]
            if not e and not pl: continue
            nm = (t.get('name') or '').lower()
            modes = {stn[r][1] for r in ns if r in stn} | {'light' if 'light rail' in nm or 'tram' in nm else 'metro' if 'metro' in nm else None}
            strong = {m.ref for m in o.members if m.type == 'n' and m.ref in ent and (m.ref in rail or m.role in ('entrance', 'subway_entrance', 'train_station_entrance'))}
            out.append((o.id, [n for n in [t.get('name')] + [stn[r][0] for r in ns if r in stn] if n], modes - {None}, [ent[r] for r in e], e, pl, strong))
    log('stop areas holding entrances or platforms', len(out), '; entrances the map tags as not open', len(dead),
        '; built, their lifecycle tag left over', sorted(left)); return out, dead


def area_owners(areas, entries, centres=None):
    """STOP_AREAS: each stop area's own station among S's entries (stop_areas): of the entries of kind station within
    AREA_NEAR of the middle of its entrances, one whose name one of the area's names names (name_agree), the best agreeing and
    then the nearest; none for an area of light rail or trams alone, or whose names name no station S lists (a station being
    built: Sydney's Hunter Street, Sydney Olympic Park's metro; Melbourne's Metro Tunnel stations). An area holding no open
    entrance is placed at the middle of its platforms (centres: {relation id: (x, y)}), or has none. -> [entry id or None],
    in the areas' order"""
    import geo as G_
    st = [(e['id'], station_name(e.get('name')), np.array(G_.fwd(e['lon'], e['lat']), float)) for e in entries
          if e.get('kind') == 'station' and e.get('lat') is not None]
    out = []
    for rid, names, modes, ents, *_ in areas:
        c = np.mean(np.array(ents, float), axis=0) if ents else (centres or {}).get(rid)   # an area of platforms alone: theirs
        if c is None: out.append(None); continue
        best = None
        if modes != {'light'}:
            for sid, sn, p in st:
                d = float(np.hypot(*(p - c)))
                if d > AREA_NEAR: continue
                r = max((name_agree(station_name(n), sn) for n in names), default=0.0)
                if r and (best is None or (r, -d) > best[0]): best = ((r, -d), sid)
        out.append(best[1] if best else None)
    return out


def entrance_owners(areas, owners, xy):
    """STOP_AREAS: the stop areas' entrances (stop_areas) with the stations that own the areas holding each (area_owners;
    None for an area that is no station's), and the walking nodes (walk_nodes' xy) that stand on them, within ENT_AT. ->
    ({node: frozenset of owners}, (a cKDTree of the entrances, [frozenset of owners], [the names of the areas holding it]), a
    report)"""
    from scipy.spatial import cKDTree
    pts, own, nms = {}, collections.defaultdict(set), collections.defaultdict(set)
    for (rid, names, modes, ents, *_), o in zip(areas, owners):
        for p in ents:
            k = (round(p[0], 2), round(p[1], 2)); pts[k] = p; own[k].add(o); nms[k].add(names[0] if names else f'r{rid}')
    if not pts: return {}, None, {'stop areas holding entrances': 0}
    K = list(pts); E = np.array([pts[k] for k in K], float); sets = [frozenset(own[k]) for k in K]
    at = {}
    if len(xy):
        for j, ns in enumerate(cKDTree(xy).query_ball_point(E, ENT_AT)):
            for n in ns: at[n] = at.get(n, frozenset()) | sets[j]
    rep = {'stop areas holding entrances': sum(bool(a[3]) for a in areas),
           "stop areas holding entrances: a station's own": sum(o is not None for a, o in zip(areas, owners) if a[3]),
           'stop areas holding entrances: no station S lists': sorted({a[1][0] if a[1] else f'r{a[0]}' for a, o in zip(areas, owners) if o is None and a[3]}),
           "the stop areas' entrances": len(K), 'walking nodes standing on them': len(at)}
    return at, (cKDTree(E), sets, [sorted(nms[k]) for k in K]), rep


def stray_platform(t):
    """STRAY_PLATFORMS: why a platform's tags (t) say it serves no station's riders, or None: access=no or private; train=no,
    unless a metro's (subway=yes); disused or abandoned (a disused: or abandoned: key, or either as a value); a heritage or
    tourist railway's (railway:preserved or tourism, other than no; usage=tourism; not heritage=*, a listing of the structure:
    a heritage-listed station's platforms serve its riders)."""
    t = dict(t)
    if t.get('access') in ('no', 'private'): return 'access=' + t['access']
    if t.get('train') == 'no' and t.get('subway') != 'yes': return 'train=no'
    if any(k.startswith(('disused:', 'abandoned:')) or v in ('disused', 'abandoned') for k, v in t.items()): return 'disused or abandoned'
    if any(t.get(k, 'no') != 'no' for k in ('railway:preserved', 'tourism')) or t.get('usage') == 'tourism': return 'heritage or tourist'
    return None


def drawn_long(lines):
    """STRAY_PLATFORMS: the longest side of the smallest rectangle round a platform's lines (metres)."""
    pts = [tuple(q[:2]) for ln in lines for q in ln]
    if len(set(pts)) < 2: return 0.0
    with np.errstate(invalid='ignore'): c = shapely.get_coordinates(shapely.oriented_envelope(shapely.multipoints(pts)))   # a line's: a line
    return float(np.hypot(*np.diff(c, axis=0).T).max()) if len(c) > 1 else 0.0


def relation_platforms(GEO, named, want=()):
    """PLATFORM_LINES: the train platforms the map draws as multipolygon relations (railway=platform, `paid_train`, not light
    rail's: light_rail=yes or a network named Light Rail), which paid_sides reads no more than any relation, so the paid mark
    does not see them (among Sydney's, Central's numbered platforms, Town Hall's, Chatswood's): in paid_sides' platforms'
    form, each part of the outline one platform, [(outline, level, the nearest named station's name within PAID_OUT or None,
    False, False, False, its outer ring's points, ('r', the relation's id))], in the bake's metres. named: paid_sides' named
    stations. want: ('w' or 'r', id) of the stop areas' platforms (`stop_areas`), whose drawings are read in the same pass;
    and, with STRAY_PLATFORMS, each platform (a way or relation, railway or public_transport=platform) whose tags say it serves
    no station's riders (`stray_platform`): -> (that list, {key: (its tags, [each line's or outer ring's points])},
    {key: why it serves none})."""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not os.path.exists(pbf): return [], {}, {}
    import osmium
    from shapely import wkb
    from scipy.spatial import cKDTree
    import geo as G_
    fab = osmium.geom.WKBFactory(); out, got, stray = [], {}, {}; want = set(want)
    sk = cKDTree(np.array([p for _, p, _ in named], float)) if named else None
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        if STRAY_PLATFORMS and (o.is_way() or o.is_area() and not o.from_way()) and (o.tags.get('railway') == 'platform' or o.tags.get('public_transport') == 'platform'):
            why = stray_platform(o.tags)
            if why: stray[('w', o.id) if o.is_way() else ('r', o.orig_id())] = why
        if o.is_way() and ('w', o.id) in want:
            try: got[('w', o.id)] = (dict(o.tags), [[tuple(float(v) for v in G_.fwd(n.location.lon, n.location.lat)) for n in o.nodes]])
            except osmium.InvalidLocationError: pass
            continue
        if not o.is_area() or o.from_way(): continue
        t = o.tags; key = ('r', o.orig_id())
        mine = t.get('railway') == 'platform' and paid_train(t) and t.get('light_rail') != 'yes' and 'Light Rail' not in t.get('network', '')
        if not mine and key not in want: continue
        try: g = G_.to_local(wkb.loads(fab.create_multipolygon(o), hex=True))
        except Exception: continue
        if not g.is_valid: g = g.buffer(0)
        parts = [part for part in getattr(g, 'geoms', [g]) if not part.is_empty and part.geom_type == 'Polygon']
        if key in want: got[key] = (dict(t), [[tuple(v) for v in part.exterior.coords] for part in parts])
        if not mine: continue
        for part in parts:
            c = part.centroid; d, q = sk.query((c.x, c.y)) if sk is not None else (math.inf, -1)
            out.append((part, t.get('level'), named[q][0] if d <= PAID_OUT else None, False, False, False, [tuple(v) for v in part.exterior.coords], key))
    log('platforms drawn as relations, read for their lines alone', len(out), "; the stop areas' platforms read", len(got), 'of', len(want),
        "; platforms whose tags say they serve no station's riders", len(stray))
    return out, got, stray


def platform_lines(entries, P, extra=(), own=None, held=None, stray=None, keys=None):
    """PLATFORM_LINES: each train station's platforms, for stations.json: {entry id: [line, ...]}, each line [[east, north],
    ...] in the bake's metres (the p tiles' east and north, in which the nodes stations.json names stand), to a tenth of a
    metre. A platform's line is the map's drawing of it (round 28): its outline, closed, or its line where the map draws
    one; the walked ways on it (`paid_mark`'s PLATFORM_WAYS) stand in only where the map draws neither. The platforms: those
    the paid mark reads (S['PAID']'s, and extra: relation_platforms', which it does not read), and those the station's own
    stop areas hold in the role platform (own: {entry id: [(key, [lines])]}, a train's or a metro's, `is_rail_platform`). A
    platform a stop area holds (held: {key: the area's station or None}) is that station's, or none's; any other is the
    station's whose name names the station the bake names it for (the nearest named station within PAID_OUT, name_agree),
    within 1 km; one named for a light rail stop is the train station's named nearest it within PAID_OUT, if that station's
    point lies within PLAT_NEAR. Light rail's are no station's. A platform is given once to a station, by its way or
    relation (each part of a relation's outline a line). STRAY_PLATFORMS: one that serves no station's riders is no one's,
    by its tags (stray: {key: why}, `relation_platforms`) or its drawing, under STRAY_SHORT long (`drawn_long`). -> ({id:
    lines}, a report)"""
    import geo as G_
    plats = P.get('platforms') or []; named = P.get('named') or []; rep = collections.Counter(); own = own or {}; held = held or {}
    stray = stray or {}; left, gone = set(), []   # the platforms left out so: their keys, and each with its station and why
    names = {e['id']: e.get('name') for e in entries}
    def strays(key, lines):   # why a platform serves no one's riders, or None
        if not STRAY_PLATFORMS: return None
        if key is not None and key in stray: return stray[key]
        return f'drawn under {STRAY_SHORT:.0f} m long' if drawn_long(lines) < STRAY_SHORT else None
    st = [(e['id'], station_name(e.get('name')), np.array(G_.fwd(e['lon'], e['lat']), float)) for e in entries
          if e.get('kind') == 'station' and e.get('lat') is not None]
    light = {n for n, _, lr in named if lr}; trains = [(n, np.array(p, float)) for n, p, lr in named if not lr]
    def owner(name, c, reach):
        best = None
        for sid, sn, p in st:
            d = float(np.hypot(*(p - c)))
            if d > reach: continue
            r = name_agree(station_name(name), sn)
            if r and (best is None or (r, -d) > best[0]): best = ((r, -d), sid)
        return best[1] if best else None
    out, seen, rep_rel = collections.defaultdict(list), collections.defaultdict(set), set()
    def put(sid, key, lines, again=True):   # again: False where the key was put already (a relation's other part may follow)
        if not again and key is not None and key in seen[sid]: return False
        n0 = len(out[sid])
        for ln in lines:
            q = [[round(float(x), 1), round(float(y), 1)] for x, y in np.asarray(ln, float)[:, :2]]
            q = [v for i, v in enumerate(q) if i == 0 or v != q[i - 1]]
            if len(q) > 1:
                out[sid].append(q)
                if keys is not None: keys[sid].append(key)   # PLATFORM_WALKS, DOOR_WALKS: the map's platform each line is
        if key is not None: seen[sid].add(key)
        return len(out[sid]) > n0
    for k, (g0, l0, n, lr, w, mc, *rest) in enumerate(list(plats) + list(extra)):
        if lr: continue
        rel = k >= len(plats); key = rest[1] if len(rest) > 1 else None
        if key is not None and key in held:
            sid = held[key]
            if sid is None: rep["platforms: a stop area of no listed station holds them"] += 1; continue
            rep["platforms: a station's own stop area holds them"] += 1
        else:
            c = np.array(g0.centroid.coords[0], float); sid = owner(n, c, 1000.0) if n else None
            if sid is None and n in light and trains:
                d = [float(np.hypot(*(p - c))) for _, p in trains]; j = int(np.argmin(d))
                if d[j] <= PAID_OUT:
                    sid = owner(trains[j][0], c, PLAT_NEAR)
                    if sid is not None: rep["platforms: named for a light rail stop, given to the train station nearest"] += 1
            if sid is None: rep['platforms: no station of S'] += 1; continue
        drawn = rest[0] if rest and rest[0] else None   # paid_sides and relation_platforms give every platform's drawing
        if drawn: lines = [drawn]; how = 'platform lines: as the map draws them, a relation the mark does not read' if rel else 'platform lines: as the map draws them'
        else:
            how, ways = PLATFORM_WAYS.get(k, (None, None)) if not rel else (None, None)
            if not ways: rep['platforms: no line'] += 1; continue
            lines = ways; how = 'platform lines: the walked ways on them, the map drawing neither'
        why = strays(key, lines)
        if why: rep[f"platforms left out, serving no station's riders: {why}"] += 1; left.add(key); gone.append((names.get(sid), key, why)); continue
        rep[how] += 1
        if put(sid, key, lines) and rel: rep_rel.add(sid)
    for sid, ps in sorted(own.items()):
        for key, lines in ps:
            why = strays(key, lines)
            if why:
                if key not in left: rep[f"platforms left out, serving no station's riders: {why}"] += 1; left.add(key); gone.append((names.get(sid), key, why))
                continue
            if put(sid, key, lines, again=False): rep["platform lines: from the station's own stop area alone"] += 1
    rep['stations with platforms'] = len([i for i in out if out[i]])
    rep = {k: rep[k] for k in sorted(rep)}; rep['stations with platforms drawn as relations, which the mark does not read'] = sorted(names.get(i) for i in rep_rel)
    if gone: rep["platforms left out, serving no station's riders, one by one (station, way or relation, why)"] = sorted(gone, key=str)
    return {i: v for i, v in out.items() if v}, rep


def door_along(start, adj, pos, wtree, ok=None, reach=AREA_WALK):
    """AREA_DOORS: from a map's node (start), along the map's ways (adj: {node: [(node, metres)]}, pos: {node: (x, y)}), the
    nearest node by way that has a walking node within ENT_AT of it (wtree: a cKDTree of walk_nodes' xy; ok: whether a
    walking node may be taken), within reach. -> (the walking node's index, metres along the ways, [the map's nodes passed])
    or None"""
    import heapq
    dist, prev, h = {start: 0.0}, {}, [(0.0, start)]
    while h:
        d, u = heapq.heappop(h)
        if d > dist.get(u, math.inf) or d > reach: continue
        if u in pos:
            js = sorted(wtree.query_ball_point(pos[u], ENT_AT), key=lambda j: float(np.hypot(*(wtree.data[j] - pos[u]))))
            js = [j for j in js if ok is None or ok(j)]
            if js:
                path = [u]
                while path[-1] in prev: path.append(prev[path[-1]])
                return int(js[0]), round(d, 1), path[::-1]
        for v, m in adj.get(u, ()):
            if d + m < dist.get(v, math.inf): dist[v] = d + m; prev[v] = u; heapq.heappush(h, (d + m, v))
    return None


def area_doors(entries, rows, at, keys, xy, areas, owners, GEO=None, avoid=None, ways=None):
    """AREA_DOORS: a station's doors also include its own stop area's open entrances (`stop_areas`, area_owners) that S's list
    lacks (none of its entrances within AREA_LACK), each at the walking node within ENT_AT of it, else at the nearest, along
    the map's ways (any highway way but a corridor, not an area; `door_along`, within AREA_WALK), where the entrance's way
    meets the walking network; never a node a station's paid side cuts off (avoid). Only an entrance the map makes a
    station's is added (`stop_areas`: tagged railway=subway_entrance or train_station_entrance, or in an entrance's role):
    not a door the area holds with entrance=* alone and no role (Sydney's Macarthur: its lifts from the concourse to the
    platforms). An entrance on a corridor alone (an indoor way, from a building into the station: Parramatta's Westfield
    Mall exit) is not added. Changes rows and at in
    place. ways: the map's ways as (adj, pos, {the nodes on a corridor alone}), else read from GEO's extract about the
    entrances. -> a report, door by door"""
    import geo as G_
    from scipy.spatial import cKDTree
    rep = collections.Counter(); done = []
    if not len(xy): return {}
    byid = {e['id']: e for e in entries}; row = {r['id']: i for i, r in enumerate(rows)}
    cand = []   # (station id, entrance node id, (x, y))
    weak = []
    for (rid, names, modes, ents, eids, *more), o in zip(areas, owners):
        if o is None or o not in row or byid[o].get('kind') != 'station': continue
        strong = more[1] if len(more) > 1 else set(eids)
        se = [x for x in byid[o].get('entrances') or []]
        sp = np.column_stack(G_.fwd(*np.array([(x['lon'], x['lat']) for x in se], float).T)) if se else np.zeros((0, 2))
        for p, n in zip(ents, eids):
            if len(sp) and float(np.min(np.hypot(*(sp - np.array(p)).T))) <= AREA_LACK: continue
            if n not in strong: weak.append((o, n)); continue
            cand.append((o, n, (float(p[0]), float(p[1]))))
    for sid, n in sorted(set(weak)):
        rep["stop areas' entrances S lacks: a door with entrance=* alone and no entrance's role, not added"] += 1
        done.append(dict(station=byid[sid].get('name'), entrance=f'n{n}', node=None, how="entrance=* alone, no entrance's role"))
    if not cand: return {"stations' own stop areas' entrances S lacks": dict(rep), "stations' own stop areas' entrances S lacks, one by one": done}
    if ways is None: ways = _ways_about(GEO, [c[2] for c in cand])
    adj, pos, corr = (tuple(ways) + (set(),))[:3]; wtree = cKDTree(xy)
    ok = (lambda j: not avoid[j]) if avoid is not None else None
    for sid, n, p in sorted(set(cand), key=lambda c: (c[0], c[1])):
        r = row[sid]; pos.setdefault(n, p)
        if n in corr:
            rep["stop areas' entrances S lacks: on a corridor alone, not added"] += 1
            done.append(dict(station=byid[sid].get('name'), entrance=f'n{n}', node=None, how='on a corridor alone')); continue
        got = door_along(n, adj, pos, wtree, ok)
        if got is None: rep["stop areas' entrances S lacks: no walking node along the map's ways (a corridor's, or none)"] += 1
        else:
            j, m, path = got; k = int(keys[j]); new = k not in rows[r]['nodes']
            if not new: rep["stop areas' entrances S lacks: their node listed already"] += 1
            else:
                rows[r]['nodes'].append(k); at[r] = (at[r][0], sorted(set(at[r][1]) | {j}))
                rep["stop areas' entrances S lacks: added as doors"] += 1
            lo, la = G_.inv(*xy[j])
            done.append(dict(station=byid[sid].get('name'), entrance=f'n{n}', node=k, m=m, at=(round(float(la), 6), round(float(lo), 6)),
                             how='at the entrance' if m == 0 and len(path) == 1 else f'{len(path)} map nodes along', added=new))
            continue
        done.append(dict(station=byid[sid].get('name'), entrance=f'n{n}', node=None))
    rep = {k: rep[k] for k in sorted(rep)}
    log("stations' own stop areas' entrances S lacks", rep)
    for d in done: log('  area door:', d)
    return {"stations' own stop areas' entrances S lacks": rep, "stations' own stop areas' entrances S lacks, one by one": done}


def _ways_about(GEO, pts, reach=AREA_WALK + 50.0):
    """The map's walkable ways about points (for door_along): every highway way but a corridor, not an area, with a node within
    reach of one, as ({node: [(node, metres)]}, {node: (x, y)}, {the nodes on corridors and on no other such way}) in the
    bake's metres."""
    pbf = os.path.join(GEO, 'osm', 'city.osm.pbf')
    if not pts or not os.path.exists(pbf): return {}, {}, set()
    import osmium
    import geo as G_
    from scipy.spatial import cKDTree
    tr = cKDTree(np.array(pts, float)); adj, pos, corr = collections.defaultdict(list), {}, set()
    for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.KeyFilter('highway')):
        if not o.is_way() or o.tags.get('area') == 'yes': continue
        try: ns = [(n.ref, tuple(float(v) for v in G_.fwd(n.location.lon, n.location.lat))) for n in o.nodes]
        except osmium.InvalidLocationError: continue
        if len(ns) < 2 or not any(tr.query_ball_point(q, reach) for _, q in ns[::max(1, len(ns) // 8)] + [ns[-1]]): continue
        if o.tags.get('highway') == 'corridor': corr.update(k for k, _ in ns); continue
        for (a, pa), (b, pb) in zip(ns, ns[1:]):
            m = float(np.hypot(pa[0] - pb[0], pa[1] - pb[1])); adj[a].append((b, m)); adj[b].append((a, m)); pos[a] = pa; pos[b] = pb
    return dict(adj), pos, corr - set(adj)


def shared_doors(entries, rows, at, keys, xy, owners_at, lines):
    """STOP_AREAS: a node on the lists of two or more stations or wharves (place_stations' rows and `at`) stays only on those
    the map gives it to (it stands on an entrance their own stop areas hold: owners_at, `entrance_owners`); where the map gives
    it to none of them, only on the list of the one whose platforms (platform_lines' lines; else its point) lie nearest it. A
    list that would lose its every node keeps them. Changes rows and at in place. -> a report, node by node"""
    import geo as G_
    kinds = {e['id']: e.get('kind') for e in entries}; names = {e['id']: e.get('name') for e in entries}
    pts = {e['id']: np.array(G_.fwd(e['lon'], e['lat']), float) for e in entries if e.get('lat') is not None}
    geom = {sid: shapely.MultiLineString(ls) for sid, ls in lines.items() if ls}
    def dist(r, i):
        sid = rows[r]['id']
        if sid in geom: return float(geom[sid].distance(shapely.Point(xy[i])))
        return float(np.hypot(*(pts[sid] - xy[i]))) if sid in pts else math.inf
    by = collections.defaultdict(list)
    for r, (nk, ns) in enumerate(at):
        if kinds.get(rows[r]['id']) in ('station', 'wharf'):
            for i in ns: by[i].append(r)
    drop, done, rep = collections.defaultdict(set), [], collections.Counter()
    for i, rs in sorted(by.items()):
        if len(rs) < 2: continue
        given = [r for r in rs if rows[r]['id'] in owners_at.get(i, ())]
        if len(given) == len(rs): rep['shared nodes: the map gives them to each'] += 1; how = 'the map gives it to each'; keep = rs
        elif given: keep = given; how = 'the map gives it to'; rep['shared nodes: kept for the stations the map gives them to'] += 1
        else: keep = [min(rs, key=lambda r: (dist(r, i), rows[r]['id']))]; how = 'nearest'; rep['shared nodes: kept for the station nearest'] += 1
        for r in rs:
            if r not in keep: drop[r].add(i)
        done.append(dict(node=int(keys[i]), listed=[names.get(rows[r]['id']) for r in rs], kept=[names.get(rows[r]['id']) for r in keep], how=how,
                         m={names.get(rows[r]['id']): round(dist(r, i), 1) for r in rs}))
    for r, ns in sorted(drop.items()):
        nk, have = at[r]; left = [i for i in have if i not in ns]
        if not left: rep['shared nodes: kept, a list\'s only ones'] += len(ns); continue
        lk = {int(keys[i]) for i in left}
        rows[r]['nodes'] = [k for k in rows[r]['nodes'] if k in lk]; at[r] = (nk, left)
        rep['shared nodes: taken off a list'] += len(ns)
    log('stations sharing a node', dict(rep))
    for d in done: log('  shared:', d)
    return {"stations' shared nodes": {k: rep[k] for k in sorted(rep)}, "stations' shared nodes, one by one": done}


def _walk_ends(f):   # a p tile's walking links, as much of them as walk_nodes reads
    return [dict(walk=True, ends=L['ends'], line=[L['line'][0], L['line'][-1]], nodes=L['nodes'], paid=L.get('paid', False), length=L['line'][-1][3])
            for L in ptile.unpack(f) if L['walk']]


def _pack(job):
    out, (tx, ty), links = job
    ptile.pack(f'{out}/p/{tx}_{ty}.bin', tx, ty, links); return (tx, ty)


# ------------------------------------------------------------------ the walkability features of each link (FEATURES)
# docs/active-travel/walkability-features.md: section f of the p tile (ptile.py), four bytes a link
FEAT_STEP = 2.0                # metres between the points at which a link is read (at most FEAT_POINTS points, its ends among them)
FEAT_POINTS = 16
FEAT_PROBES = (1.0, 3.0, 6.0, 10.0, 15.0, 20.0, 25.0)   # metres beyond the link's edge at which each side is read, nearest first
FEAT_REACH = 127.0             # the road beside is looked for this far; beyond it, none
FEAT_MAIN_NEAR = 25.0          # within this of a point, with no building between, the busiest road is the road beside, not the
                               # nearest (M's walk48: College Street's footpaths, beside a park and a main road)
FEAT_SHOP_NEAR = 15.0          # a building read on a side fronts shops where a shop or a food-and-drink place lies this near the point
FEAT_CANOPY_MIN = 3.0          # metres: a tree this tall or taller shades a path
FEAT_OWN_NEAR = 50.0           # a link under no crown is read from the city's own trees where the nearest tree this near is one of them
FEAT_GREEN = {'park', 'grass', 'cemetery', 'golf', 'pitch', 'playground', 'campus_green', 'garden'}
FEAT_BUSH = {'wood', 'scrub', 'wetland', 'reserve'}
FEAT_BLANK = {'parking', 'railyard', 'construction', 'apron'}
FEAT_FOOD = {'cafe', 'restaurant', 'bar', 'pub', 'fast_food', 'ice_cream', 'food_court', 'pharmacy', 'bank', 'post_office',
             'library', 'marketplace', 'cinema', 'theatre', 'nightclub', 'biergarten', 'community_centre', 'arts_centre'}
FEAT_PAVED = {'asphalt', 'concrete', 'paving_stones', 'sett', 'bricks', 'paved', 'concrete:plates', 'concrete:lanes', 'metal', 'wood',
              'unhewn_cobblestone', 'cobblestone', 'rubber', 'tartan', 'chipseal'}
FEAT_GRAVEL = {'compacted', 'fine_gravel', 'gravel', 'pebblestone', 'unpaved', 'shells', 'woodchips'}
FEAT_GROUND = {'dirt', 'ground', 'earth', 'grass', 'sand', 'mud', 'grass_paver', 'soil', 'rock'}
FEAT = {}


def feat_speed(v):
    """A maxspeed tag in km/h, rounded to one of ptile.SPEEDS; AU:urban is 50. None where it says nothing we read."""
    v = (v or '').strip().lower()
    if v in ('au:urban', 'au:urban;au:school'): return 50
    m = re.match(r'^(\d+)', v)
    if not m: return None
    x = int(m.group(1)); return min(ptile.SPEEDS[1:], key=lambda k: abs(k - x)) if x >= 5 else None


def feat_lanes(v):
    try: return max(1, min(7, int(float(str(v).split(';')[0]))))
    except (ValueError, TypeError): return None


def feat_surface(t):
    v = (t.get('surface') or '').split(';')[0]
    return 'paved' if v in FEAT_PAVED else 'gravel' if v in FEAT_GRAVEL else 'ground' if v in FEAT_GROUND else None


def feat_sources(out):
    """What `features` reads, into FEAT before its pool forks: the carriageways (S['road'], their kerbs as polygons, by level
    and with or without service ways), the bake's building footprints (Overture's, as bake.py reads them), shops and
    food-and-drink places (the city's OpenStreetMap extract), inland water over 250 m2 (the layers), the railways on the
    ground, car parks, the areas, and the trees of the city's t tiles in out (3 m tall or taller)."""
    import geo as G_
    RO = S['ROADS']; rid = {id(r[0]): k for k, r in enumerate(RO)}; cw = []
    for r in S['road']:
        g, c, link, br, tn, ly, name, ln, ow, svc, ref, sw_, hw, ms, tl, x = r[:16]
        if c > 6 or len(shapely.get_coordinates(g)) < 2 or svc in ('driveway', 'parking_aisle', 'drive-through', 'emergency_access'): continue
        k = rid.get(id(g)); w = RO[k][3] if k is not None else width_of(c, link, hw, ln, ow, svc, x)
        cw.append((g, c, float(w or 6.0), bool(tn), feat_speed(ms), feat_lanes(ln), bool(br)))
    CWp = shapely.buffer(np.asarray([r[0] for r in cw], dtype=object), np.array([r[2] for r in cw]) / 2, cap_style='flat')
    cls = np.array([r[1] for r in cw]); tn = np.array([r[3] for r in cw]); brd = np.array([r[6] for r in cw])
    FEAT['cw'] = dict(cls=cls, speed=np.array([r[4] or 0 for r in cw]), lanes=np.array([r[5] or 0 for r in cw]))
    FEAT['cwtree'] = {}
    for t_ in (False, True):
        for b_ in (False, True):
            for sv in (False, True):
                k = np.flatnonzero((tn == t_) & (brd == b_) & ((cls <= 5) | sv))
                FEAT['cwtree'][(t_, b_, sv)] = (STRtree(CWp[k]), k)
    FEAT['cwall'] = STRtree(CWp)
    pq = os.path.join(S['GEO'], 'overture', 'building.parquet')
    if os.path.exists(pq):
        import duckdb
        rows = duckdb.connect().execute(f"select wkb from '{pq}'").fetchall()
        bg = shapely.from_wkb([bytes(r[0]) for r in rows]); bg = shapely.transform(bg, lambda c: np.column_stack(G_.fwd(c[:, 0], c[:, 1])))
    else: bg = np.asarray(S.get('BLD') or [], dtype=object); log('features: no building footprints at', pq, '- the service ways\' buildings only')
    FEAT['bld'] = STRtree(bg) if len(bg) else None
    shops = []
    pbf = os.path.join(S['GEO'], 'osm', 'city.osm.pbf')
    if os.path.exists(pbf):
        import osmium
        for o in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.KeyFilter('shop', 'amenity')):
            t = o.tags
            if not ('shop' in t or t.get('amenity') in FEAT_FOOD): continue
            try:
                if o.is_node(): shops.append((o.location.lon, o.location.lat))
                elif o.is_way():
                    pts = [(nd.lon, nd.lat) for nd in o.nodes if nd.location.valid()]
                    if pts: shops.append(tuple(np.mean(pts, 0)))
            except Exception: continue
    sh = np.array(shops, float).reshape(-1, 2)
    FEAT['shops'] = STRtree(shapely.points(np.column_stack(G_.fwd(sh[:, 0], sh[:, 1])))) if len(sh) else None
    lp = os.path.join(S['GEO'], 'osm', 'layers.pkl')
    wat = [g for g, *_ in pickle.load(open(lp, 'rb')).get('water', ())] if os.path.exists(lp) else []
    wat = [g for g in wat if g.area > 250]
    FEAT['water'] = STRtree(wat) if wat else None
    rl = [shapely.buffer(g, 3.0) for g, k, ly in S.get('RAIL', ()) if k in ('rail', 'narrow_gauge', 'subway') and ground_layer(ly)]
    FEAT['rail'] = STRtree(rl) if rl else None
    cp = list(S.get('CARPARKS') or ()); FEAT['carparks'] = STRtree(cp) if cp else None
    rank = {k: i for i, k in enumerate(S['area_order'])}
    A = [(g, k) for g, k in S['AREAS'] if k in FEAT_GREEN or k in FEAT_BUSH or k in FEAT_BLANK or k == 'beach']
    FEAT['areas'] = STRtree([g for g, _ in A]) if A else None
    FEAT['area_code'] = np.array([2 if k in FEAT_GREEN else 3 if k in FEAT_BUSH else 4 if k == 'beach' else 7 for _, k in A])
    FEAT['area_rank'] = np.array([rank.get(k, 0) for _, k in A])
    from scipy.spatial import cKDTree
    TR = []
    for f in (os.listdir(out + '/t') if os.path.isdir(out + '/t') else ()):
        if not f.endswith('.bin.gz'): continue
        tx, ty = (int(v) for v in f[:-7].split('_')); sc = ptile.read(f'{out}/t/{f}')[1]
        if 't' not in sc or not len(sc['t']): continue
        t = sc['t'].reshape(-1, 4).astype('f8'); c = sc.get('c'); q = sc.get('q')
        e = tx * 1000 + 500 + t[:, 0] / 16; n = ty * 1000 + 500 - t[:, 2] / 16; h = t[:, 3] / 10
        r = c.astype('f8').reshape(-1) / 4 if c is not None else np.zeros(len(t)); r = np.where(r > 0, r, np.maximum(1.5, 0.3 * h))
        own = (q.astype(np.int64).reshape(-1) & 1023) > 0 if q is not None else np.zeros(len(t), bool)
        TR.append(np.column_stack([e, n, h, r, own]))
    TR = np.concatenate(TR) if TR else np.zeros((0, 5))
    FEAT['trees_all'] = cKDTree(TR[:, :2]) if len(TR) else None; FEAT['trees_all_own'] = TR[:, 4] > 0
    TR = TR[TR[:, 2] >= FEAT_CANOPY_MIN]
    FEAT['trees'] = cKDTree(TR[:, :2]) if len(TR) else None; FEAT['tree_r'] = TR[:, 3]; FEAT['tree_own'] = TR[:, 4] > 0
    FEAT['rmax'] = float(TR[:, 3].max()) if len(TR) else 0.0
    log('features read: carriageways', len(cw), 'buildings', len(bg), 'shops', len(sh), 'water', len(wat), 'trees', len(TR))


def _feat_classify(Q):
    """What lies at each point of Q (shapely points): an index into ptile.FRONTS, 0 for nothing read."""
    out = np.zeros(len(Q), np.int64)
    def hit(tree, val):
        if tree is None or not len(Q): return
        i, _ = tree.query(Q, predicate='intersects'); i = np.unique(i); i = i[out[i] == 0]; out[i] = val
    hit(FEAT['cwall'], 1)
    if FEAT['bld'] is not None:
        i, _ = FEAT['bld'].query(Q, predicate='intersects'); i = np.unique(i); i = i[out[i] == 0]
        if len(i):
            shop = np.zeros(len(i), bool)
            if FEAT['shops'] is not None:
                k, _ = FEAT['shops'].query(Q[i], predicate='dwithin', distance=FEAT_SHOP_NEAR); shop[np.unique(k)] = True
            out[i] = np.where(shop, 5, 6)
    hit(FEAT['water'], 4); hit(FEAT['rail'], 7); hit(FEAT['carparks'], 7)
    if FEAT['areas'] is not None:
        i, j = FEAT['areas'].query(Q, predicate='intersects')
        if len(i):
            code, rank = FEAT['area_code'][j], FEAT['area_rank'][j]
            green = np.zeros(len(Q), bool); green[i[code == 2]] = True
            o = np.lexsort((rank, i)); i, code = i[o], code[o]; last = np.ones(len(i), bool); last[:-1] = i[1:] != i[:-1]
            i, code = i[last], code[last]
            code = np.where((code == 3) & green[i], 2, code)
            free = out[i] == 0; out[i[free]] = code[free]
    return out


def feat_links(ls):
    """The features of the links ls (as `finish` makes them): [dict for ptile's section f], in their order."""
    from scipy.spatial import cKDTree
    P, U, own, half, cut = [], [], [], [], [0]
    for k, a in enumerate(ls):
        c = np.asarray(a['line'], 'f8')[:, [0, 2]] * [1, -1]; s = cum(c); L = s[-1]
        n = int(min(FEAT_POINTS, max(2, round(L / FEAT_STEP) + 1)))
        ss = np.linspace(0, L, n); p = at(c, s, ss)
        u = at(c, s, np.minimum(ss + 1, L)) - at(c, s, np.maximum(ss - 1, 0)); u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]
        P.append(p); U.append(u); own.append(np.full(n, k)); half.append(np.full(n, (a.get('width') or 2.0) / 2)); cut.append(cut[-1] + n)
    P = np.concatenate(P); U = np.concatenate(U); own = np.concatenate(own); half = np.concatenate(half); cut = np.array(cut)
    left = np.column_stack([-U[:, 1], U[:, 0]]); pts = shapely.points(P); npt = len(P)
    # the road beside, read at each point from the carriageways at the link's level (in a tunnel, on a bridge, or neither; a
    # service way's only for the links on it): of those whose kerb (the carriageway's polygon) lies within FEAT_MAIN_NEAR with
    # no building between, the busiest class, then the nearest; where there is none, the nearest kerb within FEAT_REACH
    best = np.full(npt, np.inf); who = np.full(npt, -1)
    lk = np.array([(bool(a.get('tunnel')), bool(a.get('bridge')), a['kind'] in ('crossing', 'street', 'lane', 'cycleway')) for a in ls]).reshape(-1, 3)
    for key, (tree, kk) in FEAT['cwtree'].items():
        sel = np.flatnonzero((lk[own, 0] == key[0]) & (lk[own, 1] == key[1]) & (lk[own, 2] == key[2]))
        if not len(sel) or not len(kk): continue
        pi, ci = tree.query(pts[sel], predicate='dwithin', distance=FEAT_MAIN_NEAR)
        if len(pi):
            GP = tree.geometries[ci]; d = shapely.distance(GP, pts[sel][pi]); ok = np.ones(len(pi), bool)
            if FEAT['bld'] is not None:
                bi = FEAT['bld'].query(shapely.shortest_line(pts[sel][pi], GP), predicate='crosses')[0]; ok[bi] = False
            pi, ci, d = pi[ok], ci[ok], d[ok]
            o = np.lexsort((d, FEAT['cw']['cls'][kk[ci]], pi)); _, first = np.unique(pi[o], return_index=True); o = o[first]
            best[sel[pi[o]]] = d[o]; who[sel[pi[o]]] = kk[ci[o]]
        rest = sel[who[sel] < 0]
        if len(rest):
            (ii, jj), d = tree.query_nearest(pts[rest], max_distance=FEAT_REACH, return_distance=True, all_matches=False)
            best[rest[ii]] = d; who[rest[ii]] = kk[jj]
    best = np.where(lk[own, 2] & (who >= 0), 0.0, best)
    # each side: what the nearest probe that finds anything finds
    side = {}
    for sg in (1, -1):
        res = np.zeros(npt, np.int64)
        for dd in FEAT_PROBES:
            todo = np.flatnonzero(res == 0)
            if not len(todo): break
            res[todo] = _feat_classify(shapely.points(P[todo] + left[todo] * (sg * (half[todo] + dd))[:, None]))
        side[sg] = res
    # canopy: the share of the points under a crown; whose crowns they are
    under = np.zeros(npt, bool); under_own = np.zeros(npt, bool)
    if FEAT['trees'] is not None:
        sdm = cKDTree(P).sparse_distance_matrix(FEAT['trees'], FEAT['rmax'], output_type='ndarray')
        if len(sdm):
            ok = sdm['v'] <= FEAT['tree_r'][sdm['j']]; i_, j_ = sdm['i'][ok], sdm['j'][ok]
            under[i_] = True; under_own[i_[FEAT['tree_own'][j_]]] = True
    out = []
    for k, a in enumerate(ls):
        sl = slice(cut[k], cut[k + 1]); n = cut[k + 1] - cut[k]
        got = who[sl] >= 0; f = dict(setback=None, road=None, speed=None, lanes=None)
        if got.any():   # the road most points read, and the median distance to it from those points
            vals, cnt = np.unique(who[sl][got], return_counts=True); r = int(vals[np.argmax(cnt)])
            sb = float(np.median(best[sl][who[sl] == r]))
            if sb <= FEAT_REACH:
                f.update(setback=sb, road=int(FEAT['cw']['cls'][r]), speed=int(FEAT['cw']['speed'][r]) or None, lanes=int(FEAT['cw']['lanes'][r]) or None)
        for sg, nm in ((1, 'left'), (-1, 'right')):
            v, cnt = np.unique(side[sg][sl], return_counts=True)
            f[nm] = ptile.FRONTS[int(max(zip(cnt, v != 0, v))[2])]
        c = float(under[sl].mean()); f['canopy'] = c
        if c > 0: f['own'] = bool(under_own[sl].mean() >= c / 2)
        elif FEAT['trees_all'] is not None:
            d, j = FEAT['trees_all'].query(P[cut[k] + n // 2], distance_upper_bound=FEAT_OWN_NEAR)
            f['own'] = bool(np.isfinite(d) and FEAT['trees_all_own'][j])
        else: f['own'] = False
        f['surface'] = a.get('_surface')
        out.append(f)
    return out


def _feat_job(keys):
    return [(t, feat_links(FEAT['tiles'][t])) for t in keys]


def features(tiles, out):
    """FEATURES: each link of tiles ({tile: [link]}) given its walkability features ('features', for ptile's section f),
    read in a pool forked once FEAT holds what they are read from (`feat_sources`). -> {what: count} for the log"""
    t0 = time.time(); feat_sources(out); FEAT['tiles'] = tiles
    keys = sorted(tiles); got = pool_map(_feat_job, keys, 2) if len(keys) > 2 else _feat_job(keys)
    cnt = collections.Counter()
    for t, fs in got:
        for a, f in zip(tiles[t], fs):
            a['features'] = f; cnt['links'] += 1
            if f['setback'] is not None: cnt['with a road beside'] += 1
            if f['speed']: cnt['with its speed limit'] += 1
            if f['canopy'] > 0: cnt['under some canopy'] += 1
            if f['own']: cnt["read from the city's own trees"] += 1
    FEAT.clear()
    log('features', dict(cnt), round(time.time() - t0), 's'); return dict(cnt)


def write_tiles(out, tiles):
    os.makedirs(f'{out}/p', exist_ok=True)
    jobs = [(out, t, ls) for t, ls in sorted(tiles.items())]
    from multiprocessing import get_context
    with get_context('fork').Pool(min(16, os.cpu_count() or 4)) as p:
        done = sorted(p.imap_unordered(_pack, jobs, chunksize=4))
    return [list(t) for t in done]


def bake(B, OUT):
    """Called by bake.py with itself once its own tiles are written: bakes the network into OUT/p and returns the tiles written."""
    global S
    S = state(B); t = time.time()
    try: inputs(S['GEO'])   # the State's bicycle network and the council areas, fetched once into GEO/paths
    except Exception as e: log('the State\'s inputs could not be fetched; riding kinds from OpenStreetMap alone:', repr(e)[:200])
    if CORRIDORS: add_corridors(S['GEO'])
    net = build(); tiles = finish(net)
    push_gaps(tiles)
    if PLATFORM_WALKS: platform_walks(tiles, S['GEO'])
    station_nodes(tiles, OUT, S['GEO'])   # before the tiles are written: it marks the nodes it lists
    if CORRIDOR_PLACES and CORRIDOR_IDS: corridor_places(tiles, OUT, S['GEO'])
    if FEATURES: features(tiles, OUT)
    done = write_tiles(OUT, tiles)
    log('p tiles', len(done), round(time.time() - t), 's')
    return done


# ------------------------------------------------------------------ the State's bicycle network, council areas, Waverley's footpaths
# Fetched into GEO/paths by `paths.py inputs GEO` (bake() fetches what is missing), each from the registry record named.
SOURCES = {
    'sydney': {
        'bike': ('tfnsw-bicycle-network', 'https://opendata.transport.nsw.gov.au/data/dataset/14f72d42-b09d-4b8b-900a-9e4887991f38/resource/5290a9bd-0dc8-4cfc-b7db-354c5434a7eb/download/existing_bicycle_network.zip'),
        'councils': ('nsw-suburbs-lgas', 'https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Administrative_Boundaries_Theme/FeatureServer/8/query'),
        'waverley': ('waverley-streets-2021', 'https://opendata.transport.nsw.gov.au/data/dataset/5a6d694f-fbbf-49d9-a147-b7d7b00c8013/resource/96bf917c-9d02-40f6-8c41-81cf56452564/download/footpathdata_5.zip'),
    },
    'melbourne': {
        'bike': ('dtp-bicycle-infrastructure-network', 'https://opendata.transport.vic.gov.au/dataset/6cb739f0-ccf1-47a2-b215-192daf1e501a/resource/49bd2abe-126e-439d-95ba-bdbc95c5ba9f/download/bicycle_infrastructure_network.parquet'),
        'councils': ('vicmap-lgas', 'https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/arcgis/rest/services/Vicmap_Admin/FeatureServer/9/query'),
    },
}
# the State's kinds of riding way, as the contract's
STATE_KIND = {
    # Transport for NSW's `facility`
    'Shared Use Path': 'shared', 'Separated Path': 'cycleway', 'Bicycle Path': 'cycleway', 'Bicycle Lane': 'lane',
    'Parking Lane': 'street',   # riding in the kerbside parking lane: marked or not, the State does not say (STATE_AGREES)
    'Mixed Traffic': 'street', 'Quietway': 'street', 'Shared Zone': 'street', 'Contra-flow Permitted': 'street',
    'Emergency Stopping Lane': 'street', 'High-speed Shoulder': 'street', 'Bus Lane': 'lane',   # not 'Vehicle (motor) Only', bus or tram only
    # Victoria's `InfraType`
    'Shared use path (off-road)': 'shared', 'Separated path (off-road)': 'cycleway', 'Protected bike lane (on-road)': 'cycleway',
    'Basic painted lane': 'lane', 'Buffered painted lane': 'lane', 'Shared bike/parking lane': 'lane',
    'Shared street (sharrows)': 'street', 'Intermittent/informal (on-road)': 'street'}
STATE_AGREES = {'Parking Lane': ('street', 'lane'), 'Intermittent/informal (on-road)': ('street', 'lane')}   # the State's names that do
# not say whether a lane is marked there, and so agree with either of OpenStreetMap's kinds
OFF_ROAD = {'Shared Use Path', 'Separated Path', 'Bicycle Path', 'Shared use path (off-road)', 'Separated path (off-road)'}   # the rest are on the carriageway
STATE_REACH = {'r': 12.0, 'w': 6.0}   # metres from a riding line to the State's line taken for the same way (a road's, a path's)
MOTOR_ONLY = 'Vehicle (motor) Only'   # Transport for NSW's name for a carriageway with no riding on it. Along a motorway it is
                                      # where riders may not go (the Cahill Expressway, the Warringah Freeway), as its shoulders
                                      # riders use are 'Emergency Stopping Lane' or 'High-speed Shoulder'; along other roads it also
                                      # names streets riders may use (King Street, Newtown; a living street), so it closes motorways alone
MOTOR_SHARE = 0.5                     # a motorway or its ramp is the State's motor only (or has its shoulder) where that line is along this share or more
MOTOR_GAP = 150.0                     # metres: a run of motor only this short with the State's shoulder before and after is a break in
                                      # its line where a ramp merges or leaves (18 to 92 m on the M4 at Homebush and Concord), not a closure
BURIED = ('yes', 'covered')           # the tunnel tags under which a carriageway is not walked on its edge unless its tags say so (`buried`)
SIDEWALK_KEYS = ('sidewalk', 'sidewalk:left', 'sidewalk:right', 'sidewalk:both')
BESIDE_STEP = 2.0                     # metres between the points at which a service way is tested for a mapped path beside it
BESIDE_SHARE = 0.75                   # a service way with a mapped path beside it (COVER_BAND of its edge, either side) along this share
                                      # of its length or more is walked on that path, not on its edge (`footway_beside`): Seven Hills'
                                      # Park&Ride lanes have one along 78%, 85% and 98%, Harkeith Street's passage along all of it
BESIDE_DETOUR = 30.0                  # metres: the most a walk from a place the rule touches may lengthen (`unwalk_beside`), a
                                      # crossing to a path 11 m off at each end and some slack
BESIDE_REACH = 250.0                  # metres: the walks from those places measured, to every node this near on the network as built
BESIDE_PREV = True                    # a side is also judged against the network as the sides before it left it, joins
                                      # made included, so a side whose lines carry a join made for another (`b`) keeps its walkers
                                      # where dropping it, and the join with it, lengthens a walk by more than BESIDE_DETOUR. At
                                      # Box Hill (-37.8129, 145.1404) a 2 m join made for one edge of a service way went with the
                                      # other edge, and walks were 52 to 61 m longer than with it (on in the bake, 10 December)
BLD_NEAR = 25.0                       # metres: the buildings this near a service way are kept for the network (`service_buildings`)
CUT_OFF_REACH = 18.0                  # metres: how far a loose end of a piece the car park rule cuts off is joined to the main piece
                                      # (`join_cut_off`): farther than LOOSE, as Haig Street's footpaths (Southbank) meet the
                                      # footpath of the street they open onto 11.5 and 17 m off, across the car park's mouth;
                                      # no other such piece in either city has a loose end within 25 m of the main piece


def fetch(url, path):
    import urllib.request
    if os.path.exists(path) and os.path.getsize(path): return path
    req = urllib.request.Request(url, headers={'User-Agent': 'living-city-bake'})
    with urllib.request.urlopen(req, timeout=300) as r, open(path + '.part', 'wb') as f: f.write(r.read())
    os.replace(path + '.part', path); return path


def read_shp(zpath, name):
    """A zipped shapefile of lines: ([parts of each record, in the file's coordinates], [its fields as text])."""
    import zipfile
    z = zipfile.ZipFile(zpath); shp, dbf = z.read(name + '.shp'), z.read(name + '.dbf')
    n, hl, rl = struct.unpack_from('<IHH', dbf, 4); fields, o = [], 32
    while dbf[o] != 0x0D:
        fields.append((dbf[o:o + 11].split(b'\0')[0].decode('latin1'), dbf[o + 16])); o += 32
    recs = []
    for i in range(n):
        r = dbf[hl + i * rl: hl + (i + 1) * rl]; p, d = 1, {}
        for nm, ln in fields: d[nm] = r[p:p + ln].decode('latin1').strip(); p += ln
        recs.append(d)
    geoms, o = [], 100
    while o < len(shp):
        num, clen = struct.unpack_from('>II', shp, o); o += 8; st = struct.unpack_from('<i', shp, o)[0]
        if st == 0: geoms.append([])
        else:
            npart, npt = struct.unpack_from('<ii', shp, o + 36); parts = list(struct.unpack_from(f'<{npart}i', shp, o + 44))
            pts = np.frombuffer(shp, '<f8', npt * 2, o + 44 + 4 * npart).reshape(-1, 2)
            geoms.append([pts[a:b] for a, b in zip(parts, parts[1:] + [npt])])
        o += clen * 2
    return geoms, recs


def to_local(parts, epsg):
    """Lines in a projected system (EPSG code) -> lines in the bake's metres."""
    from rasterio.warp import transform
    import geo as G_
    allp = np.vstack(parts); lon, lat = transform(f'EPSG:{epsg}', 'EPSG:4326', allp[:, 0].tolist(), allp[:, 1].tolist())
    x, y = G_.fwd(np.array(lon), np.array(lat)); xy = np.column_stack([x, y]); out, k = [], 0
    for p in parts: out.append(xy[k:k + len(p)]); k += len(p)
    return out


def arcgis(url, bounds, fields):
    """Polygons of an ArcGIS feature service within bounds (south, west, north, east), as GeoJSON features, page by page."""
    import urllib.request, urllib.parse
    s_, w_, n_, e_ = bounds; out, off = [], 0
    env = json.dumps({'xmin': w_, 'ymin': s_, 'xmax': e_, 'ymax': n_, 'spatialReference': {'wkid': 4326}})
    while True:
        q = urllib.parse.urlencode({'where': '1=1', 'geometry': env, 'geometryType': 'esriGeometryEnvelope', 'inSR': 4326,
                                    'spatialRel': 'esriSpatialRelIntersects', 'outFields': fields, 'outSR': 4326, 'f': 'geojson',
                                    'resultOffset': off, 'resultRecordCount': 100})
        req = urllib.request.Request(url + '?' + q, headers={'User-Agent': 'living-city-bake'})
        with urllib.request.urlopen(req, timeout=300) as r: fc = json.load(r)
        out += fc.get('features', [])
        if not fc.get('features') or not (fc.get('exceededTransferLimit') or fc.get('properties', {}).get('exceededTransferLimit')): break
        off += len(fc['features'])
    return out


def inputs(GEO):
    """Fetch the State's bicycle network, the council areas and (Sydney) Waverley's footpaths into GEO/paths, in the bake's metres."""
    import geo as G_
    cid = G_.CITY_ID; src = SOURCES.get(cid, {}); out = f'{GEO}/paths'; os.makedirs(out, exist_ok=True)
    dl = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.geo', 'dl', 'paths'); os.makedirs(dl, exist_ok=True)
    bounds = (G_.S, G_.W, G_.N, G_.E); pad = 0.01
    inb = lambda lon, lat: (bounds[1] - pad < lon < bounds[3] + pad) & (bounds[0] - pad < lat < bounds[2] + pad)
    if 'bike' in src and not os.path.exists(f'{out}/bike.pkl'):
        rid, url = src['bike']; f = fetch(url, os.path.join(dl, os.path.basename(url)))
        feats = []
        if f.endswith('.zip'):
            geoms, recs = read_shp(f, 'Existing_Bicycle_Network')
            keep = [(g, r) for g, r in zip(geoms, recs) if g]
            parts = [p for g, r in keep for p in g]; loc = to_local(parts, 8058); k = 0
            for g, r in keep:
                for p in g:
                    c = loc[k]; k += 1
                    feats.append(dict(c=c, what=r.get('facility', ''), infra=r.get('infra', ''), oneway=r.get('oneway', ''), oid=None, dir=None))
        else:
            import duckdb
            rows = duckdb.connect().execute(f"select OsmID, InfraType, DirRelToWay, geometry::BLOB from '{f}'").fetchall()
            for oid, kind, d, wkb in rows:
                g = shapely.from_wkb(bytes(wkb))
                for p in shapely.get_parts(g):
                    c = shapely.get_coordinates(p); x, y = G_.fwd(c[:, 0], c[:, 1])
                    feats.append(dict(c=np.column_stack([x, y]), what=kind, infra='', oneway='', oid=oid, dir=d))
        lim = shapely.box(*G_.fwd(bounds[1] - pad, bounds[0] - pad), *G_.fwd(bounds[3] + pad, bounds[2] + pad))
        feats = [f_ for f_ in feats if len(f_['c']) > 1 and lim.intersects(shapely.linestrings(f_['c']))]
        pickle.dump(dict(source=rid, feats=feats), open(f'{out}/bike.pkl', 'wb'), protocol=5); log('State bicycle network', rid, len(feats), 'lines')
    if 'councils' in src and not os.path.exists(f'{out}/councils.pkl'):
        rid, url = src['councils']; fs = arcgis(url, bounds, '*'); cs = []
        for ft in fs:
            pr = ft.get('properties') or {}
            name = next((pr[k] for k in ('lganame', 'lga_name', 'LGANAME', 'councilname', 'abb_name') if pr.get(k)), None)
            if not name or not ft.get('geometry'): continue
            g = shapely.from_geojson(json.dumps(ft['geometry']))
            g = shapely.transform(g, lambda c: np.column_stack(G_.fwd(c[:, 0], c[:, 1])))
            cs.append((str(name).title(), g if g.is_valid else g.buffer(0)))
        pickle.dump(dict(source=rid, councils=cs), open(f'{out}/councils.pkl', 'wb'), protocol=5); log('council areas', rid, len(cs))
    if 'waverley' in src and not os.path.exists(f'{out}/waverley.pkl'):
        rid, url = src['waverley']; f = fetch(url, os.path.join(dl, os.path.basename(url)))
        geoms, recs = read_shp(f, 'FootpathData'); keep = [(g, r) for g, r in zip(geoms, recs) if g]
        parts = [p for g, r in keep for p in g]; loc = to_local(parts, 28356); k = 0; fp = []
        for g, r in keep:
            for p in g:   # each a footpath's outline
                fp.append(dict(c=loc[k], width=width_tag(r.get('PathWidth', '')), length=width_tag(r.get('PathLength', '')), side=r.get('Side', ''), street=r.get('Street', ''))); k += 1
        pickle.dump(dict(source=rid, footpaths=fp), open(f'{out}/waverley.pkl', 'wb'), protocol=5); log("Waverley's footpaths", len(fp))


def motor_only(CW, ways, MP):
    """Takes the riders off the motorways and motorway ramps OpenStreetMap's tags open to them (bicycle=yes on class 0) where
    the State's bicycle network calls the carriageway along them Vehicle (motor) Only, and then off those that lead only onto
    or only off such a one, until none changes: the Cahill Expressway's ramps at Macquarie Street are tagged bicycle=yes, and
    riding there is not allowed. A run of such ways no longer than MOTOR_GAP between ways the State gives riders a shoulder
    along, at both ends, is a break in the State's line where a ramp merges or leaves, and stays; a way the State gives riders
    a shoulder along is not closed for leading onto a closed one. -> the riding km closed, by why and class, and the gaps kept."""
    path = f"{S['GEO']}/paths/bike.pkl"
    rep = {'closed km, the State\'s motor only': collections.Counter(), 'closed km, leading only onto or off those': collections.Counter(),
           'kept km, a break in the State\'s shoulder': collections.Counter()}
    open_ = [i for i, f in enumerate(CW) if f['dirs'] and f['c'] == 0]
    if not open_ or not os.path.exists(path): return rep
    with open(path, 'rb') as fh: B = pickle.load(fh)
    feats = [f for f in B['feats'] if f['what'] not in OFF_ROAD]
    if not any(f['what'] == MOTOR_ONLY for f in feats): return rep
    segs = np.concatenate([shapely.linestrings(np.stack([f['c'][:-1], f['c'][1:]], 1)) for f in feats])
    motor = np.concatenate([np.full(len(f['c']) - 1, f['what'] == MOTOR_ONLY) for f in feats])
    rides = np.concatenate([np.full(len(f['c']) - 1, f['what'] in STATE_KIND) for f in feats])
    sd = np.concatenate([np.diff(f['c'], axis=0) for f in feats]); sd /= np.maximum(np.hypot(*sd.T), 1e-9)[:, None]
    tree = STRtree(segs); km = lambda i: cum(ways[i])[-1] / 1000 * len(CW[i]['dirs']); share = {}
    for i in open_:   # every 5 m along the way, the nearest of the State's lines running with it: motor only, or a riders' line
        c = ways[i]; s = cum(c); n = max(int(s[-1] // 5), 2); d = (np.arange(n) + 0.5) * s[-1] / n; P = at(c, s, d)
        q = np.clip(np.searchsorted(s, d, 'right') - 1, 0, len(c) - 2); u = c[q + 1] - c[q]; u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]
        pi, gi = tree.query(shapely.points(P), predicate='dwithin', distance=STATE_REACH['r'])
        ok = np.abs((u[pi] * sd[gi]).sum(1)) > 0.85; pi, gi = pi[ok], gi[ok]
        dist = shapely.distance(segs[gi], shapely.points(P[pi])); best = {}
        for a, g, dd in zip(pi, gi, dist):
            if a not in best or dd < best[a][0]: best[a] = (dd, g)
        share[i] = (sum(1 for v in best.values() if motor[v[1]]) / n, sum(1 for v in best.values() if rides[v[1]]) / n)
    vk_ = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2))
    ends = {vk_(ways[i][e]) for i in open_ for e in (0, -1)}
    at_pt = collections.defaultdict(list)   # at each such end, the riding ways there: (carriageway or path, index, where on it)
    def note(w, i, c):
        for k, p in enumerate(c):
            p = vk_(p)
            if p in ends: at_pt[p].append((w, i, 'start' if k == 0 else 'end' if k == len(c) - 1 else 'mid'))
    for i, f in enumerate(CW):
        if f['dirs']: note('c', i, ways[i])
    for j, m in enumerate(MP):
        if m['ride']: note('m', j, m['co'])
    def dirs(w, i): return CW[i]['dirs'] if w == 'c' else ({1} if MP[i]['oneway'] else {1, -1})
    def leaves(w, i, pos): d = dirs(w, i); return bool(d) and (pos == 'mid' or (pos == 'start' and 1 in d) or (pos == 'end' and -1 in d))
    def arrives(w, i, pos): d = dirs(w, i); return bool(d) and (pos == 'mid' or (pos == 'end' and 1 in d) or (pos == 'start' and -1 in d))
    def ends_of(i, d): return (ways[i][-1], ways[i][0]) if d == 1 else (ways[i][0], ways[i][-1])   # head, tail
    # the ways the State calls motor only, in runs joined end to end; a short run with a riders' shoulder before and after stays
    closed = {i for i in open_ if share[i][0] >= MOTOR_SHARE}; seen = set()
    for i in sorted(closed):
        if i in seen: continue
        run, todo = {i}, [i]
        while todo:
            k = todo.pop()
            for p in (ways[k][0], ways[k][-1]):
                for w, j, _ in at_pt[vk_(p)]:
                    if w == 'c' and j in closed and j not in run: run.add(j); todo.append(j)
        seen |= run; up = down = False
        for k in run:
            for d in CW[k]['dirs']:
                head, tail = ends_of(k, d)
                down |= any(w == 'c' and j not in run and CW[j]['c'] == 0 and share.get(j, (0, 0))[1] >= MOTOR_SHARE and leaves(w, j, pos) for w, j, pos in at_pt[vk_(head)])
                up |= any(w == 'c' and j not in run and CW[j]['c'] == 0 and share.get(j, (0, 0))[1] >= MOTOR_SHARE and arrives(w, j, pos) for w, j, pos in at_pt[vk_(tail)])
        if up and down and sum(cum(ways[k])[-1] for k in run) <= MOTOR_GAP:
            closed -= run
            for k in run: rep['kept km, a break in the State\'s shoulder'][CW[k]['hw']] += km(k)
    for i in closed: rep['closed km, the State\'s motor only'][CW[i]['hw']] += km(i); CW[i]['dirs'] = set()
    # then, in the directions riders may ride them, the motorways and ramps that arrive where every way on is one closed here
    # (or that leave where every way in is): ways meet where they share a point; an end no other riding way meets is the map's
    # edge, and one where the ways on were closed to riders before (a motorway with no bicycle tag) is left as it was
    shut = lambda xs: any(x[0] == 'c' and x[1] in closed for x in xs)
    changed = True
    while changed:
        changed = False
        for i in open_:
            if share[i][1] >= MOTOR_SHARE: continue
            for d in sorted(CW[i]['dirs']):
                head, tail = ends_of(i, d)
                on = [x for x in at_pt[vk_(head)] if x[:2] != ('c', i)]; back = [x for x in at_pt[vk_(tail)] if x[:2] != ('c', i)]
                if (shut(on) and not any(leaves(*x) for x in on)) or (shut(back) and not any(arrives(*x) for x in back)):
                    L0 = km(i); CW[i]['dirs'] = CW[i]['dirs'] - {d}; closed.add(i); changed = True
                    rep['closed km, leading only onto or off those'][CW[i]['hw']] += L0 - km(i)
    return rep


def state_kinds(net, MP=()):
    """Each riding line's kind as the State's bicycle network names it, where that differs from what OpenStreetMap's tags
    give; every difference is counted (net.report['state']), and the State's lines that no riding line runs along. What the
    State has on the carriageway names the riding links there (lane, street or a protected lane); what it has off the road
    names the mapped paths, where it calls a cycleway shared (a path the State says is shared is open to walkers, unless its
    own tags close it to them: `foot_shut`, the Chalmers Street Cycleway's foot=no). A path OpenStreetMap shares that the
    State calls a separated or bicycle path keeps its walkers and is counted as kept. MP: the mapped paths (`facts`), whose
    tags a mapped path's line (L.way) is read by."""
    path = f"{S['GEO']}/paths/bike.pkl"
    if not os.path.exists(path): log('no State bicycle network: riding kinds from OpenStreetMap alone'); return
    B = pickle.load(open(path, 'rb')); feats = [f for f in B['feats'] if f['what'] in STATE_KIND]
    rep = {'source': B['source'], 'changed km': collections.Counter(), 'changed km, by the State\'s own name': collections.Counter(),
           'agreed km': collections.Counter(), 'kept km': collections.Counter(), 'State lines no riding link runs along, km': collections.Counter()}
    ride = [i for i, L in enumerate(net.lines) if L.a['ride'] and L.src[0] in ('r', 'w')]
    byoid = collections.defaultdict(list)
    for j, f in enumerate(feats):
        f['j'] = j
        if f['oid'] is not None: byoid[int(f['oid'])].append(f)
    segs, own = [], []
    for j, f in enumerate(feats):
        c = f['c']; segs.append(shapely.linestrings(np.stack([c[:-1], c[1:]], 1))); own.append(np.full(len(c) - 1, j))
    segs = np.concatenate(segs) if segs else np.zeros(0); own = np.concatenate(own) if own else np.zeros(0, int)
    sdir = np.array([shapely.get_coordinates(g)[1] - shapely.get_coordinates(g)[0] for g in segs]).reshape(-1, 2)
    sdir = sdir / np.maximum(np.hypot(*sdir.T), 1e-9)[:, None]
    tree = STRtree(segs) if len(segs) else None; used = np.zeros(len(feats), bool)
    for i in ride:
        L = net.lines[i]; kind = L.a['kind']; st = None
        if byoid and L.src[0] in ('r', 'w') and L.src[1] in byoid:   # Victoria's names the way: its direction too
            want = {3: 'Forward', 4: 'Reverse'}.get(L.src[2])
            got = [f for f in byoid[L.src[1]] if (want is None or f['dir'] in (want, 'Both')) and (f['what'] in OFF_ROAD) == (L.src[0] == 'w')]
            if got: st = STATE_KIND[got[0]['what']]; name = got[0]['what']; used[got[0]['j']] = True
        elif tree is not None and not byoid:   # Transport for NSW's does not: by place, along the line
            c = L.c; s = cum(c); ss = s[-1] * np.array([0.25, 0.5, 0.75]); P = at(c, s, ss)
            q = np.clip(np.searchsorted(s, ss, 'right') - 1, 0, len(c) - 2); u = c[q + 1] - c[q]; u = u / np.maximum(np.hypot(*u.T), 1e-9)[:, None]
            pi, gi = tree.query(shapely.points(P), predicate='dwithin', distance=STATE_REACH[L.src[0]])
            votes = collections.Counter(); names = collections.Counter(); hit = set()
            for a, b in zip(pi, gi):
                w_ = feats[own[b]]['what']
                if (w_ in OFF_ROAD) == (L.src[0] == 'w') and abs(float((u[a] * sdir[b]).sum())) > 0.85 and a not in hit:
                    hit.add(a); votes[STATE_KIND[w_]] += 1; names[w_] += 1; used[own[b]] = True
            if sum(votes.values()) >= 2:
                st = votes.most_common(1)[0][0]; name = next(n_ for n_, _ in names.most_common() if STATE_KIND[n_] == st)
        if st is None: continue
        km = cum(L.c)[-1] / 1000
        ok = kind in ('lane', 'street', 'cycleway') and st in ('lane', 'street', 'cycleway') if L.src[0] == 'r' else (kind, st) == ('cycleway', 'shared')
        if ok and L.src[0] == 'w' and L.way is not None and L.way < len(MP) and foot_shut(MP[L.way]['t']):
            rep['kept km'][f'{kind} (the State: {st}; its tags close it to walkers)'] += km; continue
        if st == kind or kind in STATE_AGREES.get(name, ()): rep['agreed km'][kind if st == kind else f'{kind} (the State: {name})'] += km
        elif ok:
            rep['changed km'][f'{kind} -> {st}'] += km; rep['changed km, by the State\'s own name'][f'{kind} -> {name}'] += km; L.a['kind'] = st
            if L.src[0] == 'r': L.a['mapped'] = 1 if st in ('lane', 'cycleway') else 2
            else: L.a['walk'] = True
            if st == 'cycleway': L.a['beside'] = None
            elif L.src[0] == 'r' and L.a.get('_beside'): L.a['beside'] = L.a['_beside']
        else: rep['kept km'][f'{kind} (the State: {st})'] += km
    for j, f in enumerate(feats):
        if not used[j]: rep['State lines no riding link runs along, km'][STATE_KIND[f['what']]] += cum(f['c'])[-1] / 1000
    net.report['state'] = {k: ({kk: round(vv, 1) for kk, vv in v.most_common()} if isinstance(v, collections.Counter) else v) for k, v in rep.items()}
    log('the State\'s bicycle network', json.dumps(net.report['state']))


def version(OUT, meta):
    """meta.json's version, as codec.py works it out, with the p tiles among the tiles it hashes."""
    import glob, hashlib
    fs = [f for k in 'gfbmltp' for f in glob.glob(f'{OUT}/{k}/*.gz')]
    H = hashlib.sha256()
    extra = [f for f in ('trees.json', 'stations.json', 'corridors.json') if os.path.exists(f'{OUT}/{f}')]
    for f in sorted(fs) + [OUT + '/height.bin.gz', OUT + '/shore.bin.gz', OUT + '/shapes.json', OUT + '/places.json'] + [f'{OUT}/{f}' for f in extra]:
        H.update(open(f, 'rb').read())
    return H.hexdigest()[:10]


if __name__ == '__main__':
    import gzip
    cmd = sys.argv[1]
    if cmd == 'state':   # GEO STATE: run bake.py's preparation (not its tiles) and keep what the network needs
        GEO, ST = sys.argv[2], sys.argv[3]; scratch = ST + '.out'
        sys.argv = ['bake.py', GEO, scratch]
        import bake as B
        pickle.dump(state(B), open(ST, 'wb'), protocol=5); log('state written', ST)
    elif cmd == 'tiles':   # STATE OUT [south,west,north,east]: bake p tiles into OUT/p and name them in OUT/meta.json
        ST, OUT = sys.argv[2], sys.argv[3]
        S = pickle.load(open(ST, 'rb')); box = inside = None
        if PLAZA_SPINE and 'PLAZA_TAGS' not in S: S['PLAZA_TAGS'] = plaza_tags(S['GEO'])   # a state written before they were kept
        if (BURIED_UP and BURIED_PAID or PAID_MARK) and 'platforms' not in (S.get('PAID') or {}): S['PAID'] = paid_sides(S['GEO'])
        if BELOW_FLAG and COVER_INSIDE and 'COVER_IN' not in S: S['COVER_IN'] = covered_inside(S['GEO'], S['road'])
        if CORRIDORS: add_corridors(S['GEO'])
        if len(sys.argv) > 4:
            from geo import fwd
            s_, w_, n_, e_ = map(float, sys.argv[4].split(','))
            (x0, y0), (x1, y1) = fwd(w_, s_), fwd(e_, n_)
            tb = [math.floor(float(v) / 1000) for v in (x0, y0, x1, y1)]
            inside = lambda tx, ty: tb[0] <= tx <= tb[2] and tb[1] <= ty <= tb[3]
            box = shapely.box(tb[0] * 1000 - 500, tb[1] * 1000 - 500, (tb[2] + 1) * 1000 + 500, (tb[3] + 1) * 1000 + 500)
            log('tiles', tb)
        net = build(box); tiles = finish(net, inside)
        if PAID_MARK: net.report['paid'] = paid_mark(tiles); net.stats['links on a paid side'] = sum(v for k, v in net.report['paid'].items() if k.startswith('marked, '))
        net.stats['gaps riders walk across'] = push_gaps(tiles)['links opened']
        if PLATFORM_WALKS: net.stats['walkways laid'] = platform_walks(tiles, S['GEO'], inside).get('walkways', 0)
        if os.path.isdir(OUT + '/p'):
            for f in os.listdir(OUT + '/p'): os.remove(f'{OUT}/p/{f}')
        for f in ('corridors.json', 'corridors.json.gz'):
            if os.path.exists(f'{OUT}/{f}'): os.remove(f'{OUT}/{f}')
        os.makedirs(OUT, exist_ok=True); station_nodes(tiles, OUT, S['GEO'])
        if CORRIDOR_PLACES and CORRIDOR_IDS: corridor_places(tiles, OUT, S['GEO'])
        if FEATURES: net.stats.update({f'features: {k}': v for k, v in features(tiles, OUT).items()})
        done = write_tiles(OUT, tiles)
        log('wrote', len(done), 'p tiles', dict(net.stats))
        if os.environ.get('PATHS_REPORT'): pickle.dump(dict(report=net.report, stats=dict(net.stats)), open(os.environ['PATHS_REPORT'], 'wb'), protocol=5)
        if os.path.exists(OUT + '/meta.json'):
            m = json.load(open(OUT + '/meta.json')); m['tiles']['p'] = done; m.update(META); m['v'] = version(OUT, m)
            json.dump(m, open(OUT + '/meta.json', 'w'), separators=(',', ':'))
            for f in ['meta.json'] + list(META.values()):
                open(f'{OUT}/{f}.gz', 'wb').write(gzip.compress(open(f'{OUT}/{f}', 'rb').read(), 9, mtime=0))
            log('meta.json names them; version', m['v'])
    elif cmd == 'stations':   # CITY_DIR GEO: place the stations again from a baked city's p tiles, without baking the network,
        OUT, GEO = sys.argv[2], sys.argv[3]   # and mark their nodes in the tiles. A mark an earlier placement made stays, and
        from multiprocessing import get_context   # counts as the network's own: bake again for a clean slate
        names = sorted(os.listdir(OUT + '/p'))
        with get_context('fork').Pool(min(16, os.cpu_count() or 4)) as p:
            parts = p.map(_walk_ends, [f'{OUT}/p/{f}' for f in names], 16)
        import geo as G_
        S = {'GEO': GEO, 'LIMIT': shapely.box(*G_.fwd(G_.W, G_.S), *G_.fwd(G_.E, G_.N))}   # the city's bounds
        placed = station_nodes({i: ls for i, ls in enumerate(parts)}, OUT, GEO)
        if placed and MARKS:
            with get_context('fork').Pool(min(16, os.cpu_count() or 4)) as p:
                log('tiles written again with nodes marked', sum(p.map(_mark_tile, [f'{OUT}/p/{f}' for f in names], 16)))
        if placed and os.path.exists(OUT + '/meta.json'):
            m = json.load(open(OUT + '/meta.json')); m.update(META); m['v'] = version(OUT, m)
            json.dump(m, open(OUT + '/meta.json', 'w'), separators=(',', ':'))
            for f in ['meta.json'] + list(META.values()):
                open(f'{OUT}/{f}.gz', 'wb').write(gzip.compress(open(f'{OUT}/{f}', 'rb').read(), 9, mtime=0))
            log('meta.json names it; version', m['v'])
    elif cmd == 'inputs':   # GEO: fetch the State's bicycle network, the council areas and Waverley's footpaths
        inputs(sys.argv[2])
    else: sys.exit(__doc__)
