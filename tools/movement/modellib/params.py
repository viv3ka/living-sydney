"""The model's lines in shared/movement/parameters.json (section `model`): the decays it finds for the walks to stops, by city,
and the choices it makes that no source supports (null, with why and the fallback it uses), so that the file says what the
model rests on. Written by `python tools/movement/model.py CITY --parameters`; the stops' decays change with the network, so
rerun it after a rebake.
"""
import hashlib, json, os, shutil, stat, subprocess, tempfile

from . import network as N
from . import fit as F, week as W, assign as A, leisure as Le, components as Cm, loads as Ld, doors as Dr, water as Wt

STOPS = ('rail', 'tram', 'bus')


def assumed(fallback, why, src, unit=None, note=None):
    p = {'value': None}
    if unit: p['unit'] = unit
    p |= {'src': src, 'standing': 'assumed', 'why': why, 'fallback': fallback}
    if note: p['note'] = note
    return p


def choices(ends_at_doors=False):
    """The choices the model makes without a source: the same in both cities; the joins rule's only where it is on."""
    M = 'workstream M, tools/movement/modellib'
    out = {
        'routeNoise': assumed([1.0, 1.0 + A.NOISE], 'each origin draws every link\'s cost times a factor uniform between one and the detour ratio, keyed to the origin\'s place and the link, and takes the shortest, so that routes spread over the near-shortest ones, as Sevtsuk, Basu and Chancey\'s enumeration of routes within the detour ratio does; how people choose among them is assumed',
                              f'{M}/assign.py (NOISE, draw_key), bounded by reach.betweenness.detour', note='a factor of the link\'s cost'),
        'routeDraws': assumed({'k': dict(sorted(Ld.DRAWS.items())), 'others': 1, 'seed': Ld.SEED},
                              'a link\'s figure is the mean of k draws of each origin\'s routes, more where few origins send many walkers (a station, a place visitors go, the walks about a centre), so that a second seed moves a busy link\'s figure little; the numbers of draws are chosen by measuring two seeds against each other',
                              f'{M}/loads.py (DRAWS, draws, lay_balanced)', unit='draws an origin'),
        'ridePreference': assumed({'kind': dict(A.RIDE_PREF), 'streetByClassBeside': {str(k): v for k, v in A.RIDE_STREET.items()}},
                                  'Broach, Dill and Gliebe 2012 value an off-street path at about a quarter less distance and a bicycle boulevard at a sixth less, read in an abstract and at second hand; the factors for busy streets are assumed',
                                  f'{M}/assign.py (RIDE_PREF, RIDE_STREET)', unit='a factor on a ride\'s time'),
        'walkBeside': assumed({'k': A.WALK_BESIDE, 'weightByClassBeside': {str(k): v for k, v in sorted(A.WALK_BESIDE_WEIGHT.items())},
                               'setBackM': A.WALK_SETBACK_M, 'edgesAndCrossings': 'apart'},
                              'a metre walked beside a carriageway costs 1 + k times its class\'s weight, faded as exp(-set-back / 10 m) where the bake gives the '
                              'set-back, so walkers keep to a path set back where one runs near; Basu and Sevtsuk 2022 (read through Itoh 2023\'s translation of their '
                              'tables) find the cost of an arterial alongside insignificant in Boston and about 60 m of walking for each thousand vehicles a day, '
                              'or each 10 mph, in San Francisco, so k is fitted to the counts; the weights by class (the share of a main road\'s traffic each class '
                              'carries) and the fade are assumed; on city18 (walk49) k from 0.1 up costs Melbourne\'s fit at the counts (84 of 121 '
                              'sites within a factor of two at 0.1, against 90) and at best ties Sydney\'s, so k is 0',
                              f'{M}/assign.py (WALK_BESIDE, WALK_BESIDE_WEIGHT, WALK_SETBACK_M, beside_factor)', unit='k; a weight a class of carriageway; m'),
        'walkEdge': assumed({'scale': A.WALK_EDGE_SCALE, 'byClass': {str(k): v for k, v in sorted(A.WALK_EDGE.items())},
                             'sharedZone': {'atOrUnderKmH': A.WALK_EDGE_SLOW[0], 'price': A.WALK_EDGE_SLOW[1]}, 'roadUnknown': A.WALK_EDGE_UNKNOWN},
                            'a metre walked along a carriageway\'s edge costs 1 + m (price - 1), the price by its road: workstream N\'s judgement of '
                            '12 December 2026 (a shared zone 1.2, a service road 1.3, a residential street 1.5, a tertiary road or busier 2.5), taken as '
                            'assumed; on city18 (walk49) m 1, the prices as they stand, keeps each city\'s fit at the counts (Sydney 82 of 114 '
                            'sites within a factor of two on both seeds, Melbourne 90 and 91 of 121 against 88 and 90) and takes two-thirds of the walking off '
                            'the carriageways, so m is 1',
                            f'{M}/assign.py (WALK_EDGE, WALK_EDGE_SLOW, WALK_EDGE_UNKNOWN, WALK_EDGE_SCALE, edge_price)', unit='m; a factor on a metre'),
        'twinsCarry': assumed(list(A.KIND_ORDER), 'of two links joining one pair of nodes at exactly one cost, one piece drawn twice, the walkers and riders go along the more particular kind, a crossing before the footpath that repeats it and a footpath before the street\'s edge under it, then along the link of the least key, one order both ways; a count on either twin is set against the twin that carries; the order is assumed',
                              f'{M}/assign.py (KIND_ORDER, Graph.carried_by), counts.py (carriers)', note='first carries'),
        'pushAcross': assumed({'pace': A.PUSH, 'withinM': A.PUSH_M}, 'a rider walks a bicycle along any walk of up to 30 m between riding links, at walking pace (four times a level ride\'s cost a metre), so that an untagged crossing or connector does not close the way; how far riders will walk a bicycle is assumed',
                              f'{M}/assign.py (PUSH, PUSH_M, push_gaps)', unit='a factor on a metre ridden; metres'),
        'shoreAsPark': assumed(20, 'a metre of shore or of track draws riders out for recreation as 20 m2 of park does; assumed',
                               f'{M}/components.py (ride.recreation)', unit='m2 of park a metre'),
        'visitorsToFood': assumed(0.1, 'visitors walk between the places they go and, at a tenth of a place\'s weight, to each place to eat nearby; the tenth is assumed',
                                  f'{M}/components.py (walk.visitors)', unit='a place to eat against a place visitors go'),
        'visitorsInDaylight': assumed(0.5, 'half of the walks between the places visitors go keep to daylight (the class\'s daylight share); the half is assumed',
                                      f'{M}/components.py (walk.visitors)', unit='share'),
        'workReturn': assumed(2, 'the Census counts journeys to work on one day, one way; each is laid as a walk or ride out before noon and one back after, the same way, which is assumed',
                              f'{M}/components.py (walk.work, ride.work)', unit='trips a journey'),
        'escortAsSchool': assumed('education and escort', 'VISTA\'s walks to accompany someone are laid with the walks to school, to the schools, since most escort walks on a weekday morning are to school; assumed',
                                  f'{M}/components.py (walk.school)'),
        'correctionFade': assumed(int(W.FADE_M), 'a count\'s correction fades along the network as exp(-d / 250 m); the distance is assumed',
                                  f'{M}/week.py (FADE_M)', unit='m'),
        'correctionReach': assumed(int(W.FADE_MAX), 'a count\'s correction stops 1 km along the network; assumed', f'{M}/week.py (FADE_MAX)', unit='m'),
        'correctionLimit': assumed(int(W.RATIO_LIMIT), 'a count\'s ratio to the model is held between a quarter and four on the links round it, the site\'s links taking it in full, and a link round it moves toward the count and never past it; the limits are assumed', f'{M}/week.py (RATIO_LIMIT)', unit='ratio'),
        'correctionPull': assumed({'from': W.PULL_FROM, 'full': W.PULL_FULL}, 'a count\'s pull on the links round it fades in with the model under it, its links\' whole weekday at scale one as the mean of the first two seeds\' (pullUnder): below one walk (or ride) a weekday a count carries only itself, on the links it stands on, and pulls those round it not at all; from two it pulls them with its full weight, in a straight line between (the orchestrator\'s mend 1 on the review of round twelve, 10 December 2026: Craigend Road\'s 582 walkers a weekday over 0.378 of a walk at scale one had moved 3,348 links by 1% or more on one seed); the two sizes are a choice',
                                  "the orchestrator's choice, 10 December 2026", unit='walks (or rides) a weekday at scale one', note=f'{M}/week.py (PULL_FROM, PULL_FULL, pull_weight, alone)'),
        'countAge': assumed({'lessAYear': round(F.AGE_WEIGHT, 4), 'fullWithinYears': F.FULL_YEARS},
                            'a count a year older weighs a third less in the fit; it corrects the week as strongly, in full within a year of the newest count, and its links are marked observed only where it corrects in full; the rates are assumed',
                            f'{M}/fit.py (AGE_WEIGHT, FULL_YEARS, strength)', unit='weight a year; years'),
        'notCounting': assumed(F.DEAD_WALK, 'a pedestrian counter recording fewer people than this on an average weekday is taken for one that was not counting, and is out of the fit, the test and the correction; the threshold is assumed',
                               f'{M}/fit.py (DEAD_WALK)', unit='people a weekday'),
        'tiedAt': assumed(W.TIED_AT, 'decided by the orchestrator on the review of e749ea1 (8 December 2026), for the plan\'s rule that a figure is shown as tied to a count only near one: a link is tied where the counts\' share of its correction is at least a half, and estimated under it, its figure keeping whatever light correction it has; a decision, not a measurement', f'{M}/week.py (TIED_AT, basis)', unit='share of the correction'),
        'heldSensorWithin': assumed(int(F.SENSOR_M), 'a count line within this distance of a line held out near a station the model lacks, '
                                    'counted by the same sensor, is held out with it; a sensor moved farther counts another place, judged '
                                    'on where it stands', "the orchestrator's choice, 10 December 2026", unit='m',
                                    note=f'{M}/fit.py (SENSOR_M, near_missing)'),
        'doorPrice': assumed({'factor': Ld.DOOR_FACTOR, 'from': "the nearest point of the station's platforms, as the bake's stations.json lists them", 'else': "the platforms' middle, else the station's point"},
                             'a rider who leaves a station walks first from the platforms to the door, from the carriage nearest the way out: each door the bake lists for the station costs the straight line from the nearest point of its platforms, as the bake\'s stations.json lists them, to the door, times 1.075, what a street\'s metre costs on an average draw (half way along the detour ratio, reach.betweenness.detour), so that the walk inside a station is neither dearer nor cheaper than the street beside it; a station whose platforms the bake does not list is priced from their middle, and one whose platforms neither the bake nor the middles\' sources give, from its point; the joins of the 400 m rule, for a station the bake lists without doors, stay free. C2\'s price, 1.15 times the line from the platforms\' middle, never let a door beyond a nearer one win (Parliament\'s door at Collins and Spring Streets took 0% of 49,414 walks a weekday, and Collins Place (North) fell to 2,200 against 6,648 counted) and made a door above the middle nearly free (Melbourne Central\'s La Trobe Street doors took 29.5% of its walks, and La Trobe St (North) read 9,539 against 6,936). Flinders St (South), the station\'s front, stays near 50 of 11,514 people a weekday whatever a door costs, and the split moves with a few metres, so the report gives each station\'s split among its doors. The straight line in place of the station\'s ways is assumed',
                             "the orchestrator's decision on the review of bake25, 11 December 2026, after its decision on round nineteen's measure the same day; the platforms: the bake's stations.json (workstream N, from OpenStreetMap, ODbL 1.0), and for their middle in Melbourne Transport Victoria's GTFS schedule (ptv-gtfs, the platforms by their codes, which only its metropolitan trains' feed gives, so that a station only V/Line serves has none; CC BY 4.0), in Sydney OpenStreetMap's train and metro stop positions in each station's stop area (ODbL 1.0)",
                             unit="metres of level walking a door", note=f'{M}/loads.py (DOOR_FACTOR, PLATFORMS_FIELD, door_price, door_from, door_middles, door_split), platforms.py'),
        'paidSides': assumed({'mark': "byte 2's bit 7, inside a station's fare gates", 'walks': 'every walk', 'ends': 'outside the gates and off the pieces they cut off'},
                             'riders begin and end their walks at doors outside a station\'s fare gates, so the walking graph leaves out every link the bake marks as inside them (byte 2\'s bit 7: behind the gates where the map\'s gates close the station, else the platform\'s walked ways), for every walk; walks that crossed a paid side go round by public ways (on bake24 Parramatta\'s paid side carried 8,367 walks a weekday, 7,670 of them bus riders, and Flinders Street\'s Elizabeth Street Subway 4,608). The main piece and the places apart are found without the marked links, a trip end joins only nodes outside them and off the pieces they cut off, and a station\'s door the bake left inside the gates or in such a piece is set aside and named in the report (doorsLeftOut). Where the map draws gates a station lacks, or misses gates it has, the paid side is assumed from the map',
                             "the orchestrator's decision on the review of bake24 and the paid sides' mark, 11 December 2026 (the contract's amendment, inside a station's fare gates; workstream N's round 25)",
                             note=f'{M}/assign.py (Graph: inside, cut; push_gaps; paid_record), loads.py (station_doors, doors_left), network.py (PAID)'),
        'leaveOutTogether': assumed(int(F.CLUSTER_M), 'the plan asks that neighbours be left out together: each site is predicted by a fit that left out every site within this distance of it; the distance is assumed',
                                    f'{M}/fit.py (CLUSTER_M)', unit='m'),
        'fitScaleWithin': assumed(int(F.RATIO_LIMIT), 'each component the counts may scale takes one scale over the whole week, between a quarter and four times its laid level, its hours its rhythm\'s; the walks to stops stand at their laid level; the limits are assumed',
                                  f'{M}/fit.py (RATIO_LIMIT)', unit='ratio'),
        'fitNextToNothing': assumed(F.NEXT_TO_NOTHING, 'a count where the whole model at a scale of one lays under a fiftieth of what was counted over the weekday (or, where a site counted only a weekend day, in the band it counted most) is a place the model\'s walkers do not reach (a path joined to the rest of the network at neither end, a station missing from the stops, a count matched beside the routes): it takes part in the left-out score as the miss it is and not in the fit of the scale, which it would pull toward it (the orchestrator\'s decision 1 on round eight and its mend, 9 December 2026); the fiftieth is a decision',
                                    f'{M}/fit.py (NEXT_TO_NOTHING, far_under)', unit='ratio'),
        'fitEarnsItsPlace': assumed('more sites within two, smaller misses in logs; every scale more than a tenth inside its bound', 'a form of the model is written only if, at the sites left out with their neighbours, it beats every simpler form on both counts, and the model as laid otherwise; a form any of whose scales, fitted on the sites in the fit, stands at its bound (a quarter or four times its laid level, fitScaleWithin) or within a tenth of it is not written, since the counts wanted more than it allows and the component is not found by them, and the other forms are compared without it (the orchestrator\'s decision on the round at aee8348, 8 December 2026, for both modes and both cities; the tenth, under 1.1 quarters or over four divided by 1.1, is the orchestrator\'s round eighteen, 10 December 2026, after bake24 wrote Melbourne\'s riding by scales 0.1% inside their bounds); the rule is assumed',
                                    f'{M}/fit.py (choose, at_bound, BOUND_EPS)'),
        'leisurePaths': assumed({'shoreM': Le.SHORE_M, 'shorePathM': Le.SHORE_PATH_M, 'nameM': Le.NAME_M, 'waterM2': Le.WATER_M2, 'driveM': Le.DRIVE_M,
                                 'driveParkM2': Le.DRIVE_PARK_M2, 'closeM': Le.CLOSE_M, 'sandTouchM': Le.SAND_TOUCH_M, 'wayShare': Le.WAY_SHARE, 'areas': list(Le.AREAS), 'promenade': Le.PROMENADE.pattern, 'promenadeKinds': list(Le.NAMED_KINDS)},
                                'the paths people walk for pleasure are chosen by the path from OpenStreetMap: paths and tracks in a park, garden, recreation ground or nature reserve or on a beach; a street\'s footpath where it is a drive\'s through parkland of ten hectares or more, the footpath and the street\'s carriageway both in it (parks less than 20 m apart taken as one parkland), not along a park\'s edge or through a small park; paths, shared paths, cycleways, tracks and steps, not on a bridge, within 25 m of the shore, or within 100 m where the straight line from the path\'s middle to the nearest shore is clear of buildings, carriageways and railways (a foreshore trail beside the beach road: the orchestrator\'s decision on the round at aee8348, 8 December 2026), a trail the clear line keeps off being the foreshore\'s where at least half its way\'s length passes, a trail that passes by itself the foreshore\'s whatever its way, and one beyond 100 m never (the orchestrator\'s decision on the review of 5bce7be, 8 December 2026), and a street\'s footpath or a mall within 25 m of it, the shore being the coastline, a river, lake, bay or harbour of a hectare or more, or a beach outside a golf course that touches the water (sand in a golf course is bunkers, and sand away from the water a sandpit or a court); and those along a path named a promenade, esplanade, foreshore, boardwalk, beach, coastal walk or bay run, a street of such a name being a street. The distances and areas are assumed',
                                f'{M}/leisure.py (SHORE_M, SHORE_PATH_M, NAME_M, WATER_M2, DRIVE_M, DRIVE_PARK_M2, CLOSE_M, SAND_TOUCH_M, WAY_SHARE, PROMENADE)', unit='m; m2; share of a way'),
        'pathsOnTheWay': assumed({'at': Le.ON_THE_WAY_AT, 'floor': Le.ON_THE_WAY_FLOOR, 'components': list(Le.ON_THE_WAY)}, 'a link of those paths is walked for pleasure unless the walking on its way to or from a stop or a place visitors go (the walks to rail, bus, tram and ferry, and the visitors\') is half or more of the walking laid on it, every component at scale one, and a hundred people a weekday or more; such a link names the model as a street does, and its counts are in the fit (the orchestrator\'s decisions on the reviews of aee8348 and 5bce7be, 8 December 2026); the walks for recreation are still laid on all of the paths, and the half and the hundred are decisions',
                                 f'{M}/leisure.py (walked, ON_THE_WAY, ON_THE_WAY_AT), model.py (paths_walked)', unit='share of the walking laid; people a weekday'),
        'strollAlongPaths': assumed({'nearestPerKm': Cm.NEAREST_PATHS}, 'a walk for pleasure goes from home to the nearest of those paths and carries on to other points of them by the shortest way for the rest of the survey\'s mean length of a walk for recreation; that it goes to the nearest and walks the rest so is assumed',
                                    f'{M}/loads.py (stroll)'),
        'visitorsByKind': assumed(dict(Cm.VISITORS_BY_KIND), 'a place visitors go without an open count of its visitors (the State\'s published visits, Wikidata\'s visitors per year) takes a default by OpenStreetMap\'s kind of place; most of each kind are small, a lookout or a gallery that sells pictures, and the figures are a guess',
                                  f'{M}/components.py (VISITORS_BY_KIND); the counts in shared/movement/<city>/visitors.json (tools/movement/visitors.py)', unit='visitors a year'),
        'visitorWalks': assumed(Cm.VISITOR_WALKS, 'each visit is two walks, to the place and away from it, laid between the place and the other places visitors go, food nearby and the paths of parks, foreshores and promenades; a weekday takes a year\'s 365th; both are assumed',
                                f'{M}/components.py (VISITOR_WALKS), loads.py (visitor_mass)', unit='walks a visit'),
        'visitorsToPaths': assumed(Cm.VISITOR_PATH_WEIGHT, 'visitors walk to those paths as well, a kilometre of them weighing as one of the places visitors go; the weight is assumed',
                                   f'{M}/components.py (walk.visitors)', unit='a metre of path against a place visitors go'),
        'centreWalks': assumed(1.0, 'the walks about a centre are laid at one walk a day for every job in a cell, every arrival by public transport at its stops and every visit to its shops and places to eat, a weekday (together, the people present), and the counts set their scale, between a quarter and four times that, where the counts reach (centreReach); one walk each before the counts speak is assumed',
                               f'{M}/components.py (walk.centre), loads.py (centre_mass)', unit='walks a person present a weekday'),
        'centreDraw': assumed(None, 'a cell draws the walks about a centre by its size as a place to go, in visits a weekday: each shop and place to eat takes the visits a place takes by the survey\'s trips to shop (shopVisits), a place to eat in the City of Melbourne by its seats and bar patrons over the seats a place to eat has there; a place visitors go draws its visits by walk.visitors alone, so that a visit is laid once (the orchestrator\'s decision on the review of e749ea1, 8 December 2026); that a place draws by those visits is assumed',
                              f'{M}/loads.py (centre_draw, eat_places, shop_visits)'),
        'centreReach': assumed(None, 'the counts\' scale for the walks about a centre holds where the people present within 800 m are at or above the lower quartile of the walking fit\'s places\', each cell of 100 m holding its sites read once, the quartile a log-normal\'s fitted to the logarithms of the people present there, exp(mean - 0.6745 sd), since the places\' plain quartile moves by 87% of its value over resamplings of Melbourne\'s places and the log-normal\'s by 46%, the least of the lower quartiles tried (centreKnots; the orchestrator\'s round twelve, 10 December 2026), the scale is one walk a person present where they are at or below the least of them, and between the two it runs in a straight line against the logarithm of the people present; the knots are read from the fit\'s sites alone, and the rule is assumed',
                               f'{M}/loads.py (Inputs.centre_share, present_within), fit.py (centre_knots)'),
        'centreBalance': assumed(dict(Ld.BALANCE), 'the walks about a centre are held at both ends: each cell sends at most what it holds and draws at most its share of all the walks sent, a factor on each draw lowered in turn until it does, and the walks that the places in a cell\'s reach cannot take are left unmade; the walks between shops\' decay and reach (2 a km, 800 m) are borrowed for them; the rule is assumed',
                                 f'{M}/loads.py (balance)'),
        'classes': assumed({'walk': 48, 'ride': 24}, 'how finely the page\'s week tells links apart is a choice, under the contract\'s 256; the classes are fitted once, on a named bake, and kept in the repo, a file a city, and every later bake gives each link the nearest of them, so that a link\'s word at its peak moves only with its week (the orchestrator\'s mend of 9 December 2026); a refit is run on purpose',
                           'workstream M, tools/movement/model.py (make_week, --refit-classes), modellib/week.py (KEPT, nearest); shared/movement/CITY/classes.json', unit='classes'),
    }
    if ends_at_doors:
        out['walkEndsAtDoors'] = assumed([Dr.BUILDING_M2, Dr.DOOR_ON_M, Dr.DOOR_REACH_M], 'a walk\'s trip ends join the walking network\'s main piece, the largest set of nodes a walk can reach from every other, and a place apart (walkPlacesApart) only where their nearest node lies on that place, within reach, else at the nearest node of the main piece (or of their place) within 600 m by a line less than half over water (walkFarStepWater), and a fragment of the network only where it lies further, its nearest node within 600 m by such a line, else the trip end joins the network nowhere and its trips are counted lost (unjoined); a stop joins its marked nodes on the main piece or on its place where any lie within reach, else the nearest nodes of either as a cell joins them, within 60 m, else within 600 m, else its marked nodes; a cell whose middle lies in a building of this footprint or more joins at the building\'s doors, the entrances mapped within this distance of its outline (an emergency exit, a service door, a garage, a car park\'s entrance or ramp and a point mapped as not an entrance excepted), each at the nearest node of the main piece or a place apart within this reach, where the nearest of them lies within 150 m of the cell\'s middle; where a large building\'s doors are unmapped, or lie further from the cell (The Glen\'s cells had joined one door 380 m off), the nearest nodes off its lanes, drives and alleys stand in for them (the orchestrator\'s rounds on joins, 9 December 2026: Westfield Parramatta\'s cell joined a lane behind the centre and a piece of path cut off from the rest); the sizes are assumed',
                                   f'{M}/doors.py (BUILDING_M2, DOOR_ON_M, DOOR_REACH_M, NOT_DOORS, NOT_AMENITIES, join)', unit='m2; m; m')
        out['walkFarStepWater'] = assumed(Wt.WATER_SHARE, 'a trip end\'s step to the main piece or its place within 600 m is taken only where less than this share of its straight line lies over the map\'s water, the sea and the lakes and rivers the map draws, less the piers drawn over them; else the point joins as before the rule, the piece it stood on (the orchestrator\'s round eleven, 9 December 2026: Goat Island\'s cells had been sent across the harbour to Balmain East and Blues Point); the last step, to the nearest node of any piece within 600 m, is held to the same share, and a point it refuses joins the network nowhere, its trips counted lost (round twelve, 10 December 2026: 915 of Sydney\'s cells had crossed the water so); the share is a decision, and the water the map\'s',
                                          f'{M}/water.py (WATER_SHARE, Water.share), assign.py (Graph.attach)', unit='share of the line')
        out['walkPlacesApart'] = assumed([A.PLACE_M, A.PLACE_NEAR_M], 'a piece of the walking network apart from its main piece is a place apart where it holds this length of walking links or more, or holds a wharf and lies beyond this reach of the main piece (an island or a shore reached by boat: Cockatoo and Scotland Islands, Pittwater\'s western shore; the Bellarine by its length); the cells and stops whose nearest node lies on it join it as they joined before the rule, and every other point joins the main piece alone, so that a fragment nearer an island than the mainland joins the mainland (Garden Island, by Fort Denison); every other piece apart is a fragment the map leaves unjoined, a footpath\'s ring, a platform\'s paths or a jetty, whose cells and stops join the main piece (the orchestrator\'s word on the pieces, 9 December 2026); the length stands on a break in both cities\' pieces, 18.7 to 32.1 km in Sydney and 20.6 to 392.5 km in Melbourne, the reach is a cell\'s near reach, and the line is assumed',
                                   f'{M}/assign.py (PLACE_M, PLACE_NEAR_M, Graph.places), doors.py (join)', unit='m; m')
    return out


def _text(o, ind):
    """The file's own layout: a parameter on one line, the objects round it one key a line, indented by one space a level."""
    if 'standing' in o: return json.dumps(o, ensure_ascii=False, allow_nan=False)       # NaN and Infinity are not JSON (round nineteen)
    pad = ' ' * (ind + 1)
    return '{\n' + ',\n'.join(f'{pad}{json.dumps(k)}: {_text(v, ind + 1)}' for k, v in o.items()) + '\n' + ' ' * ind + '}'


def record(city, calib, root=N.ROOT, strolls=None, centre=None, ends_at_doors=False):
    """Write the city's stops' decays, the decays of the trips held to the survey's lengths, the walk for its own sake's
    along the paths (`strolls`: {key: the load's legs}) and the shared choices into parameters.json's `model` section, the
    file's last, leaving every other line as it was. Returns the city's decays."""
    path = os.path.join(root, 'shared', 'movement', 'parameters.json')
    with open(path, encoding='utf-8') as f: text = f.read()
    P = json.loads(text); m = P.get('model', {})
    dec = m.setdefault('stopDecay', {}).setdefault(city, {})
    trips = m.setdefault('tripDecay', {}).setdefault(city, {})
    for key, how in (strolls or {}).items():
        trips.pop(key, None)                 # no longer held to the survey's length by one decay
        st = how.get('stroll') or {}
        if st.get('beta') is None: continue
        trips[key + '.along'] = {'value': st['beta'], 'unit': 'per km',
                                 'src': f'computed by workstream M (tools/movement/model.py --parameters): the decay exp(-beta d) at which {key}\'s walks on from the paths walked for their own sake in {city.capitalize()} come to {st["wantM"]:.0f} m, the survey\'s mean of {how["survey"]["meanM"]:.0f} m ({how["survey"]["basis"]}) less the walk to the nearest of the paths, {how["approach"]["meanM"]:.0f} m; they came out at {st["meanM"]:.0f} m',
                                 'standing': 'computed'}
    for key, b in calib.items():
        if key.endswith('.how'): continue
        how = calib[key + '.how']; cls = key.split('.', 1)[1]
        if cls not in STOPS or not key.startswith('walk.'):
            whence = 'workplaces' if key == 'walk.lunch' else 'homes'
            trips[key] = {'value': round(float(b), 3), 'unit': 'per km',
                          'src': f'computed by workstream M (tools/movement/model.py --parameters): the decay exp(-beta d) at which {key}\'s trips from {city.capitalize()}\'s {whence}, on the baked network, have the survey\'s mean length, {how["target"]} m ({how.get("basis")}); the mean came out at {how["tries"][-1][1]} m',
                          'standing': 'computed'}
            continue
        dec[cls] = {'value': round(float(b), 3), 'unit': 'per km',
                    'src': f'computed by workstream M (tools/movement/model.py --parameters): the decay exp(-beta d) at which the walks between {city.capitalize()}\'s {cls} stops and the homes and jobs round them, on the baked network, average {how["target"]} m, {how["basis"]}; they came out at {how["tries"][-1][1]} m',
                    'standing': 'computed'}
    if centre:              # the visits a shop or a place to eat takes a weekday (the walks about a centre)
        v, basis = centre['shopVisits']
        m.setdefault('shopVisits', {})[city] = {'value': round(float(v), 1), 'unit': 'visits a place a weekday',
                                                'src': f'computed by workstream M (tools/movement/model.py --parameters): {basis}; places to eat {centre["eatPlaces"]}',
                                                'standing': 'computed'}
        K = centre.get('knots')
        if K:               # where the counts' scale for the walks about a centre reaches (decision 10)
            m.setdefault('centreKnots', {})[city] = {'value': {'least': K['least'], 'quartile': K['quartile']}, 'unit': 'people present within 800 m a weekday',
                                                     'src': f'computed by workstream M (tools/movement/model.py --parameters): the people present within 800 m of the {K.get("places", K["sites"])} places of the {K["sites"]} walking sites in {city.capitalize()}\'s fit (each cell of 100 m once), at the least of them and at the lower quartile of a log-normal fitted to their logarithms, exp(mean - 0.6745 sd) (their plain lower quartile {K.get("placesQuartile", K["quartile"]):,.0f}, their median {K["median"]:,.0f}, the most {K["most"]:,.0f})',
                                                     'standing': 'computed'}
    m = {k: m[k] for k in ORDER if k in m} | choices(ends_at_doors)
    _write(path, text, P, m)
    return dec


def _write(path, text, P, m):
    """parameters.json with its model section `m`, every line before it as it was."""
    head = text[:text.index(',\n "model": {')] if '\n "model": {' in text else text.rstrip()[:-1].rstrip()
    try: out = head + ',\n "model": ' + _text(m, 1) + '\n}\n'
    except ValueError as e: raise SystemExit(f'the parameters.json this run would write holds a number JSON cannot carry: {e}')
    P2 = json.loads(out); P.pop('model', None); P2m = P2.pop('model')
    if P2 != P or P2m != m: raise ValueError('parameters.json would change outside its model section')
    fd, tmp = tempfile.mkstemp(prefix='.parameters-', suffix='.json', dir=os.path.dirname(path))     # round nineteen, item 3
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f: f.write(out)
        os.chmod(tmp, stat.S_IMODE(os.stat(path).st_mode) if os.path.exists(path) else 0o644)
        check_contract(tmp, 'the parameters.json this run would write')
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.remove(tmp)


def kept_figure(city, root=N.ROOT):
    """The figure the walking sentence keeps for the walks about a centre a person present (model.sentenceFigure), None
    where the city has none."""
    return ((Cm.parameters(root).get('model') or {}).get('sentenceFigure') or {}).get(city, {}).get('value')


FIGURE_UNIT = 'walks a day about a centre a person present, as the walking sentence writes them'
FIGURE_SRC = ("computed by workstream M (tools/movement/model.py --parameters): the figure the walking sentence writes, kept until the "
              "figure a bake finds lies beyond the kept figure's tenth by more than a third of a tenth; from bake23 the figure a bake finds "
              "is the mean of its first two seeds' own figures, each seed run with --parameters (the orchestrator's round thirteen, 10 "
              "December 2026), and until bake22 it was its first seed's own (round eleven, 9 December 2026); from round fourteen the first "
              "seed's --parameters run only fits, the second's alone judges, every other run's words take the kept figure, and the pair is "
              "matched by network, city and the model's code (10 December 2026), from round fifteen by the code's and the inputs' content, "
              "from round sixteen with the files of .geo the run reads, the environment and the joins rule; seeds holds each seed's own "
              "figure on the latest network, with its centre scale (from round twenty), its laid form's median and, once it is written, its "
              "walking kilometres over the survey's (from round twenty-one), on whose means the clause, \"more\" or \"fewer\" than the "
              "survey and the kilometres' words are judged; lastBake the figure that last judged the kept one")


def figure_seeds(city, root=N.ROOT):
    """Each seed's own figure recorded for the city's sentence ({seed: {figure, network, city}}), from parameters.json."""
    return dict((((Cm.parameters(root).get('model') or {}).get('sentenceFigure') or {}).get(city) or {}).get('seeds') or {})


ORDER = ('stopDecay', 'tripDecay', 'shopVisits', 'centreKnots', 'sentenceFigure', 'pullUnder', 'stationsMissing')     # the model section's first lines


def _entry(root, key, city, entry):
    """parameters.json with the city's entry under the model section's `key` replaced by `entry`, every other line as it was."""
    path = os.path.join(root, 'shared', 'movement', 'parameters.json')
    with open(path, encoding='utf-8') as f: text = f.read()
    P = json.loads(text); m = dict(P.get('model', {}))
    e = dict(m.get(key) or {}); e[city] = entry; m[key] = dict(sorted(e.items()))
    m = {k: m[k] for k in ORDER if k in m} | {k: v for k, v in m.items() if k not in ORDER}
    _write(path, text, P, m)


FIGURE_WAITS = ("the city's figure is the mean of its first two seeds' figures, kept once the second seed's --parameters run judges "
                "it; until then the seeds recorded wait beside it")
FIGURE_FIT_BY = "workstream M: the second seed's --parameters run (tools/movement/model.py)"


def _figures(root, city, entry):
    """parameters.json with the city's sentence figure's entry replaced by `entry`, every other line as it was."""
    _entry(root, 'sentenceFigure', city, entry)


def seeds_with(city, seed, own, bake, root=N.ROOT, first=1, scale=None, median=None):
    """The seeds' own figures as record_seed would record them, parameters.json unchanged; each with its written form's
    centre scale (`scale`, to four places), on whose mean the clause is judged (round twenty, item 3), and its laid form's
    median ratio at the sites left out (`median`, to three places, as the fit gives it), on whose mean "more" or "fewer"
    than the survey is (round twenty-one, item 2)."""
    old = dict((((Cm.parameters(root).get('model') or {}).get('sentenceFigure') or {}).get(city)) or {})
    seeds = {} if int(seed) == int(first) else {k: v for k, v in (old.get('seeds') or {}).items() if {q: v.get(q) for q in bake} == dict(bake)}
    seeds[str(int(seed))] = ({'figure': round(float(own), 3)} | ({'centreScale': round(float(scale), 4)} if scale is not None else {})
                             | ({'laidMedian': round(float(median), 3)} if median is not None else {}) | dict(bake))
    return dict(sorted(seeds.items(), key=lambda kv: int(kv[0])))


def record_seed(city, seed, own, bake, root=N.ROOT, first=1, scale=None, median=None):
    """Record a seed's own figure (`own`; `bake`: its network, city, code and inputs), its centre scale (`scale`) and its
    laid form's median (`median`) beside the city's sentence figure, the kept figure unmoved. The first seed (`first`)
    begins a bake's seeds afresh; another seed joins those recorded with the same key, any other dropped. Returns the seeds
    recorded."""
    old = dict((((Cm.parameters(root).get('model') or {}).get('sentenceFigure') or {}).get(city)) or {})
    seeds = seeds_with(city, seed, own, bake, root, first, scale, median)
    kept = old.get('value') is not None          # a city's first figure waits for the second seed as the contract's pending value (round eighteen)
    _figures(root, city, {'value': old.get('value'), 'unit': FIGURE_UNIT, 'src': FIGURE_SRC, 'standing': 'computed' if kept else 'pending'}
             | ({} if kept else {'why': FIGURE_WAITS, 'fitBy': FIGURE_FIT_BY})
             | ({'lastBake': old['lastBake']} if old.get('lastBake') else {}) | {'seeds': seeds})
    return seeds


def record_km(city, seed, ratio, bake, root=N.ROOT):
    """Record a seed's walking kilometres over the survey's (`ratio`, the report's km.ratio, to three places) on its own
    record beside the city's sentence figure, where that record is `bake`'s, at its write; the seed written after it takes
    the mean of the two for the kilometres' words (model.km_pair; round twenty-one, item 2). Returns whether it was
    recorded: a seed with no record of this bake has none to pair."""
    old = dict((((Cm.parameters(root).get('model') or {}).get('sentenceFigure') or {}).get(city)) or {})
    seeds = dict(old.get('seeds') or {}); q = seeds.get(str(int(seed)))
    if not q or {k: q.get(k) for k in bake} != dict(bake): return False
    seeds[str(int(seed))] = dict(q) | {'kmRatio': round(float(ratio), 3)}
    _figures(root, city, old | {'src': FIGURE_SRC, 'seeds': seeds})
    return True


def record_figure(city, figure, found, bake, root=N.ROOT):
    """Keep `figure` as the city's sentence figure in parameters.json, the figure the bake found (`found`, and `bake`: its
    network, city and the seeds it is the mean of) beside it, the seeds recorded kept, leaving every other line as it was
    (the orchestrator's round eleven, 9 December 2026, and round thirteen, 10 December 2026)."""
    old = dict((((Cm.parameters(root).get('model') or {}).get('sentenceFigure') or {}).get(city)) or {})
    _figures(root, city, {'value': round(float(figure), 1), 'unit': FIGURE_UNIT, 'src': FIGURE_SRC, 'standing': 'computed',
                          'lastBake': {'figure': round(float(found), 3)} | dict(bake)} | ({'seeds': old['seeds']} if old.get('seeds') else {}))


# The model under each count, by which its pull fades in (the orchestrator's round fourteen, mend 2, 10 December 2026)
UNDER_CAP = 2 * W.PULL_FULL      # a seed's figure at or above this gives the pair's mean full pull whatever the other's
UNDER_UNIT = "walks (or rides) a weekday on a count's links at scale one, as the count weighs them"
UNDER_SRC = ("computed by workstream M (tools/movement/model.py --parameters): the model under each count, by which its pull on the "
             "links round it fades in (week.pull_weight) and below which it carries only itself, recorded by each of the first two "
             "seeds' --parameters runs; every week takes each count's pull from the mean of the two seeds' figures recorded with "
             "the same network, city, code and inputs, so that the seeds written take the same pulls (the orchestrator's round fourteen, 10 "
             "December 2026); a count is listed under `below` only where its figure is below atLeast, twice the full pull's size, "
             "which a count not listed reaches; sites is a digest of the mode's counts in order; written lists the seeds whose writes "
             "took the pair, which closes it: the second seed runs with --parameters again only after the first begins a pair afresh "
             "(round fifteen, 10 December 2026)")


def site_key(ids):
    """A digest of a mode's counts, in their order: the pair's figures are read only for the counts they were recorded for."""
    return 'sha256:' + hashlib.sha256('\n'.join(ids).encode()).hexdigest()[:12]


def record_under(city, seed, under, bake, root=N.ROOT, first=1):
    """Record a seed's model under each count (`under`: {mode: [(count id, walks a weekday at scale one)]}; `bake`: its
    network, city and code) in parameters.json's model.pullUnder. The first seed (`first`) begins a bake's seeds afresh;
    another joins those recorded with the same network, city and code, any other dropped. Returns the seeds recorded."""
    old = dict((((Cm.parameters(root).get('model') or {}).get('pullUnder') or {}).get(city)) or {})
    seeds = {} if int(seed) == int(first) else {k: v for k, v in (old.get('seeds') or {}).items() if {q: v.get(q) for q in bake} == dict(bake)}
    rec = dict(bake)
    for mode, rows in sorted(under.items()):
        ids = [str(i) for i, _ in rows]
        if len(set(ids)) != len(ids): raise SystemExit(f'{city}: two {mode} counts share an id, and a count\'s pull is recorded by its id')
        rec[mode] = {'counts': len(ids), 'sites': site_key(ids), 'below': {i: round(float(v), 4) for i, (_, v) in zip(ids, rows) if float(v) < UNDER_CAP}}
    seeds[str(int(seed))] = rec
    _entry(root, 'pullUnder', city, {'unit': UNDER_UNIT, 'src': UNDER_SRC, 'standing': 'computed', 'atLeast': UNDER_CAP,
                                     'seeds': dict(sorted(seeds.items(), key=lambda kv: int(kv[0])))})
    return seeds


def _under(city, root):
    return dict((((Cm.parameters(root).get('model') or {}).get('pullUnder') or {}).get(city)) or {})


def pair_written(city, root=N.ROOT):
    """The seeds whose writes took the city's pair (pullUnder's `written`), in order; [] while the pair is open."""
    return [int(s) for s in _under(city, root).get('written') or []]


def mark_written(city, seed, bake, root=N.ROOT):
    """Mark the city's pair written by `seed` (round fifteen, mend 4): from here the second seed is refused --parameters until
    the first seed begins a pair afresh (record_under, which writes the entry anew). The pair's records must be `bake`'s."""
    old = _under(city, root); seeds = old.get('seeds') or {}
    if not seeds or any({k: r.get(k) for k in bake} != dict(bake) for r in seeds.values()):
        raise SystemExit(f'{city}: a write marks the pair it took, and the pulls recorded are of another bake')
    w = sorted(set(pair_written(city, root)) | {int(seed)})
    _entry(root, 'pullUnder', city, {k: v for k, v in old.items() if k not in ('written', 'seeds')} | {'written': w, 'seeds': seeds})
    return w


def under_seed(city, seed, bake, mode, ids, root=N.ROOT):
    """Whether a seed's model under a mode's counts is recorded with `bake` for these very counts (`ids`, in order)."""
    r = (_under(city, root).get('seeds') or {}).get(str(seed)) or {}
    m = r.get(mode)
    return {k: r.get(k) for k in bake} == dict(bake) and isinstance(m, dict) and m.get('counts') == len(ids) and m.get('sites') == site_key([str(i) for i in ids])


def under_pair(city, bake, mode, ids, root=N.ROOT, seeds=(1, 2)):
    """The mean of the first two seeds' model under each of a mode's counts (`ids`, in the run's order), each seed's read
    from parameters.json where recorded with `bake` (network, city and code) for these very counts; None where either is
    not. A count a seed did not list reached UNDER_CAP."""
    rec = _under(city, root).get('seeds') or {}
    ids = [str(i) for i in ids]; got = []
    for q in seeds:
        if not under_seed(city, q, bake, mode, ids, root): return None
        got.append([float(rec[str(q)][mode]['below'].get(i, UNDER_CAP)) for i in ids])
    return [sum(v) / len(v) for v in zip(*got)]


HAND_KEPT = ('stationsMissing',)       # the model section's lines kept by hand, which a run reads and never writes


def settings(root=N.ROOT):
    """parameters.json's settings, for the pair's key (model.inputs_version): every section but the model's, and the model's
    lines kept by hand (HAND_KEPT); not the records the pair writes (the decays, the shop visits, the knots, the figure, the
    pulls) nor the choices the code writes."""
    P = Cm.parameters(root); m = P.get('model') or {}
    return {k: v for k, v in P.items() if k != 'model'} | {'model': {k: m[k] for k in HAND_KEPT if k in m}}


def use(p):
    """A value of parameters.json as the contract's `use` gives it: its value, or its fallback where the value is null."""
    return p.get('value') if p.get('value') is not None else p.get('fallback')


def stations_missing(city, root=N.ROOT):
    """The stations the model lacks in a city, from parameters.json's model.stationsMissing (kept by hand, the
    orchestrator's word after round fourteen; a choice, null with its fallback {stations, reach}, since round eighteen):
    ([{station, reason, entrances: [[lat, lon]]}], reach in metres), or ([], None) where the city names none."""
    e = (((Cm.parameters(root).get('model') or {}).get('stationsMissing') or {}).get(city)) or {}
    v = use(e) or {}; st = list(v.get('stations') or [])
    return st, (v.get('reach') if st else None)


# The contract's own checker (round nineteen, item 3: the orchestrator's decision on the review of round eighteen, 11
# December 2026). A run checks parameters.json with tools/movement/validate.ts, which reads a file as the page does
# (JSON.parse, then checkParameters), so the run and the page cannot disagree; round eighteen's Python copy of the rules
# disagreed with it on 31 of the reviewer's 70 odd inputs. A write goes to a temporary file beside the real one, which
# validate.ts reads, and is put in place only if it passes.
CODE_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
VALIDATE = os.path.join(CODE_ROOT, 'tools', 'movement', 'validate.ts')
TSX = os.path.join(CODE_ROOT, 'node_modules', '.bin', 'tsx')


def path_of(root=N.ROOT):
    """parameters.json under a root."""
    return os.path.join(root, 'shared', 'movement', 'parameters.json')


def contract_breaches(path):
    """What validate.ts --kind parameters finds wrong with a file, one line each, without the file's name; empty when it
    is good. Stops the run where node or tsx cannot be found."""
    node = shutil.which('node')
    if node is None or not os.path.exists(TSX):
        raise SystemExit("a run checks parameters.json with the contract's own checker, tools/movement/validate.ts, which runs on "
                         "node with tsx: " + ('node is not on the path' if node is None else f'{TSX} is missing (npm install)'))
    r = subprocess.run([node, TSX, VALIDATE, '--kind', 'parameters', path], capture_output=True, text=True, cwd=CODE_ROOT, timeout=300)
    if r.returncode == 0: return []
    pre = path + ': '
    lines = [ln[len(pre):] if ln.startswith(pre) else ln for ln in (r.stdout + '\n' + r.stderr).splitlines() if ln.strip()]
    return lines or [f'validate.ts stopped with code {r.returncode}']


def check_contract(path, what):
    """Stop the run where validate.ts refuses the file at `path`."""
    bad = contract_breaches(path)
    if bad: raise SystemExit(f"{what} breaks the contract: validate.ts (shared/movement/parameters.ts, checkParameters, after "
                             f"JSON.parse) finds " + '; '.join(bad))
