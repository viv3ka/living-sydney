"""OSM PBF -> pickled layers in local metres."""
import sys, pickle, osmium, shapely, numpy as np, time
from shapely import wkb
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
pbf, out = sys.argv[1], sys.argv[2]
fab = osmium.geom.WKBFactory()
PAD = 0.01
from rules import C
SHIFTS = getattr(C, 'WAY_SHIFTS', {})   # ways the city's rules move sideways from where the map has them
def shifted(g, a, b, table):
    """The line g with each vertex moved to the right of the line a -> b by what table gives for its place along that line."""
    a, b = np.array(fwd(*a), float), np.array(fwd(*b), float); d = (b - a) / np.hypot(*(b - a)); c = shapely.get_coordinates(g)
    k = np.interp((c - a) @ d, [s for s, _ in table], [m for _, m in table], left=0, right=0)
    return shapely.LineString(c + np.outer(k, [d[1], -d[0]]))
L = {k: [] for k in ('road', 'rail', 'area', 'water', 'waterway', 'pier', 'tree', 'place', 'poi', 'runway', 'barrier', 'named_building', 'part', 'sign', 'stop', 'fence', 'station', 'ford', 'underground', 'roof')}
# what a walker cannot step across that no other layer keeps (paths.py's joins may not cross it): the barriers drawn as ways,
# walls among them though 'barrier' keeps those too, and the waterways too small for the map; not a kerb or a bollard
FENCE = ('fence', 'wall', 'retaining_wall', 'hedge', 'guard_rail', 'city_wall')
DITCH = ('drain', 'ditch')
# what a junction is drawn from (junctions.py): the signals, signs and crossings mapped on the roads' nodes, and a few of a
# road's own tags, kept with it as its last item
SIGN = ('traffic_signals', 'stop', 'give_way', 'crossing', 'mini_roundabout')
SIGN_TAGS = ('crossing', 'crossing:markings', 'crossing_ref', 'direction', 'traffic_signals:direction')
ROAD_TAGS = ('junction', 'width', 'footway', 'crossing', 'crossing:markings', 'oneway')
# what the walking and riding network is drawn from (paths.py): each road's way id and who may use it and how, kept with it as
# one more item after ROAD_TAGS' (so a reader of the items before it is unchanged), and the stations' entrances, platforms,
# stops and wharves, in a layer of their own
PATH_TAGS = ('foot', 'bicycle', 'access', 'vehicle', 'motor_vehicle', 'segregated', 'surface', 'tracktype', 'smoothness', 'lit',
             'incline', 'width', 'est_width', 'oneway', 'oneway:bicycle', 'junction', 'sidewalk', 'sidewalk:left', 'sidewalk:right',
             'sidewalk:both', 'cycleway', 'cycleway:left', 'cycleway:right', 'cycleway:both', 'footway', 'cycleway:width',
             'crossing', 'crossing:markings', 'crossing:signals', 'informal', 'indoor', 'level', 'conveying', 'sac_scale', 'covered', 'area',
             'tunnel')
STOP_TAGS = ('name', 'ref', 'railway', 'public_transport', 'highway', 'amenity', 'train', 'subway', 'light_rail', 'tram', 'bus', 'ferry',
             'station', 'entrance', 'level', 'network')
ROOF_TAGS = ('layer', 'level', 'amenity', 'shelter_type')   # what a roof without walls says of where it stands and what it is (roofs.py)
def stop_kind(t):
    if t.get('railway') in ('subway_entrance', 'train_station_entrance') or t.get('public_transport') == 'entrance': return 'entrance'
    if t.get('amenity') == 'ferry_terminal' or (t.get('ferry') == 'yes' and t.get('public_transport') in ('stop_position', 'platform', 'station')): return 'wharf'
    if t.get('railway') in ('station', 'halt') or t.get('public_transport') == 'station': return 'station'
    if t.get('railway') in ('platform', 'tram_stop') or t.get('public_transport') == 'platform' or t.get('highway') in ('bus_stop', 'platform'): return 'platform'
    return None
ROAD = {'motorway':0,'motorway_link':0,'trunk':1,'trunk_link':1,'primary':2,'primary_link':2,'secondary':3,'secondary_link':3,'tertiary':4,'tertiary_link':4,
        'residential':5,'unclassified':5,'living_street':5,'service':6,'pedestrian':7,'footway':8,'cycleway':8,'path':8,'steps':8,'busway':4,'track':9}
AREA = {('leisure','park'):'park',('leisure','garden'):'park',('leisure','golf_course'):'golf',('leisure','pitch'):'pitch',('leisure','track'):'track',('leisure','playground'):'playground',
 ('leisure','nature_reserve'):'reserve',('leisure','dog_park'):'park',('leisure','swimming_pool'):'pool',('leisure','marina'):None,('leisure','stadium'):'campus',
 ('landuse','grass'):'grass',('landuse','recreation_ground'):'park',('landuse','village_green'):'park',('landuse','meadow'):'grass',('landuse','forest'):'wood',('landuse','cemetery'):'cemetery',
 ('landuse','residential'):'residential',('landuse','commercial'):'commercial',('landuse','retail'):'commercial',('landuse','industrial'):'industrial',('landuse','railway'):'railyard',('landuse','construction'):'construction',('landuse','brownfield'):'construction',
 ('landuse','farmland'):'grass',('landuse','religious'):'campus',('landuse','education'):'campus',
 ('natural','wood'):'wood',('natural','scrub'):'scrub',('natural','grassland'):'grass',('natural','heath'):'scrub',('natural','wetland'):'wetland',('natural','beach'):'beach',('natural','sand'):'beach',('natural','bare_rock'):'rock',('natural','shingle'):'beach',
 ('amenity','parking'):'parking',('amenity','university'):'campus',('amenity','college'):'campus',('amenity','school'):'campus',('amenity','hospital'):'campus',('amenity','grave_yard'):'cemetery',
 ('aeroway','aerodrome'):'aerodrome',('aeroway','apron'):'apron',('place','square'):'plaza',('highway','pedestrian'):'plaza',('highway','footway'):'plaza',('area:highway','*'):None}
POI = {'tourism':{'museum','attraction','gallery','viewpoint','hotel','artwork','zoo','aquarium','theme_park'},'amenity':{'theatre','library','university','college','hospital','place_of_worship','townhall','courthouse','concert_hall','arts_centre','cinema','marketplace','ferry_terminal','bus_station','school','fire_station','police','fountain','music_venue','stadium'},
 'leisure':{'stadium','park','marina','nature_reserve','garden','golf_course','sports_centre'},'historic':{'monument','memorial','castle','fort','ship','building','battlefield'},'railway':{'station'},'man_made':{'lighthouse','bridge','tower','obelisk'},'aeroway':{'terminal','aerodrome'},'office':{'government'},'natural':{'peak','bay','cape'}}
def inb(lon, lat): return W - PAD < lon < E + PAD and S - PAD < lat < N + PAD
t0 = time.time(); n = 0
fp = osmium.FileProcessor(pbf).with_locations().with_areas()
for o in fp:
    n += 1
    if n % 5000000 == 0: print(n, round(time.time() - t0), {k: len(v) for k, v in L.items()}, flush=True)
    t = o.tags
    if not t: continue
    if o.is_node():
        if not inb(o.location.lon, o.location.lat): continue
        x, y = fwd(o.location.lon, o.location.lat); x, y = float(x), float(y)
        if t.get('highway') in SIGN: L['sign'].append((x, y, t['highway'], {k: t[k] for k in SIGN_TAGS if k in t}))
        if t.get('natural') == 'tree': L['tree'].append((x, y, t.get('leaf_type', ''), t.get('height', '')))
        if 'place' in t and 'name' in t: L['place'].append((x, y, t['place'], t['name'], t.get('population', '')))
        if 'name' in t:
            for k, vs in POI.items():
                if t.get(k) in vs: L['poi'].append((x, y, k, t[k], t['name'], '', 0.0, 'n%d' % o.id)); break
        if t.get('man_made') == 'lighthouse' and 'name' not in t: L['poi'].append((x, y, 'man_made', 'lighthouse', 'Light', '', 0.0, 'n%d' % o.id))
        sk = stop_kind(t)
        if sk: L['stop'].append((sk, x, y, None, 'n%d' % o.id, {k: t[k] for k in STOP_TAGS if k in t}))
        if t.get('ford') not in (None, 'no'): L['ford'].append((shapely.points(x, y), t['ford']))   # where a way fords water (paths' joins)
        continue
    if o.is_way():
        sk = stop_kind(t)
        if sk:   # a platform or wharf drawn as a way: its line, for the network to reach it at its nearest point
            try: sg = wkb.loads(fab.create_linestring(o), hex=True); sc = shapely.get_coordinates(sg)
            except Exception: sc = None
            if sc is not None and len(sc) and inb(*sc[0]): sc = shapely.get_coordinates(to_local(sg)); L['stop'].append((sk, float(sc[:, 0].mean()), float(sc[:, 1].mean()), sc, 'w%d' % o.id, {k: t[k] for k in STOP_TAGS if k in t}))
        hw, rw, ww = t.get('highway'), t.get('railway'), t.get('waterway')
        ae, mm = t.get('aeroway'), t.get('man_made')
        bar = t.get('barrier')
        if t.get('ford') not in (None, 'no'):   # a way that fords water, drawn or not (paths' joins)
            try:
                fg = wkb.loads(fab.create_linestring(o), hex=True)
                if inb(*shapely.get_coordinates(fg)[0]): L['ford'].append((to_local(fg), t['ford']))
            except Exception: pass
        drawn = hw or rw or ww or ae or mm == 'breakwater' or bar in ('city_wall', 'wall')   # what the layers before 'fence' keep
        fence = not hw and not rw and (bar in FENCE or ww in DITCH)
        if not (drawn or fence): continue
        if o.is_closed() and (t.get('area') == 'yes'): continue
        try: g = wkb.loads(fab.create_linestring(o), hex=True)
        except Exception: continue
        c = shapely.get_coordinates(g)
        if not (inb(*c[0]) or inb(*c[-1])): continue
        g = to_local(g)
        if o.id in SHIFTS: g = shifted(g, *SHIFTS[o.id])
        br = t.get('bridge') not in (None, 'no'); tn = t.get('tunnel') not in (None, 'no') ; ly = t.get('layer', '0')
        if fence: L['fence'].append((g, bar if bar in FENCE else ww, br, tn, ly))
        if not drawn: continue
        if hw in ROAD:
            L['road'].append((g, ROAD[hw], hw.endswith('_link'), br, tn, ly, t.get('name', ''), t.get('lanes', ''), t.get('oneway', ''), t.get('service', ''), t.get('ref', ''), t.get('sidewalk', ''), hw, t.get('maxspeed', ''), t.get('turn:lanes',''), {k: t[k] for k in ROAD_TAGS if k in t}, (o.id, {k: t[k] for k in PATH_TAGS if k in t})))
        elif rw in ('rail', 'subway', 'light_rail', 'tram', 'narrow_gauge'):
            L['rail'].append((g, rw, br, tn, ly, t.get('name', ''), t.get('service', ''), t.get('usage', '')))
        elif ww in ('river', 'stream', 'canal'): L['waterway'].append((g, ww, t.get('name', ''), tn))
        elif ae in ('runway', 'taxiway'): L['runway'].append((g, ae, t.get('ref', ''), t.get('width', '')))
        elif t.get('barrier') or mm: L['barrier'].append((g, t.get('barrier') or mm))
        continue
    if o.is_area():
        nat, mm, lu, b = t.get('natural'), t.get('man_made'), t.get('landuse'), t.get('building')
        want = nat == 'water' or t.get('waterway') in ('riverbank', 'dock') or lu in ('reservoir', 'basin') or mm in ('pier', 'breakwater', 'quay') or (b and 'name' in t) or 'building:part' in t or b in ('train_station', 'roof') or (b and t.get('location') == 'underground')
        cls = None
        for (k, v), c in AREA.items():
            if t.get(k) == v: cls = c; break
        if t.get('highway') in ('pedestrian', 'footway') and t.get('area') != 'yes' and o.from_way(): cls = None if cls == 'plaza' else cls
        poi = None
        if 'name' in t:
            for k, vs in POI.items():
                if t.get(k) in vs: poi = (k, t[k]); break
        if not (want or cls or poi): continue
        try: g = wkb.loads(fab.create_multipolygon(o), hex=True)
        except Exception: continue
        c = g.bounds
        if c[2] < W - PAD or c[0] > E + PAD or c[3] < S - PAD or c[1] > N + PAD: continue
        g = to_local(g)
        if not g.is_valid: g = g.buffer(0)
        if g.is_empty: continue
        if nat == 'water' or t.get('waterway') in ('riverbank', 'dock') or lu in ('reservoir', 'basin'):
            if t.get('intermittent') != 'yes': L['water'].append((g, t.get('water', ''), t.get('name', ''), t.get('salt', ''), t.get('tidal', '')))
        elif mm in ('pier', 'breakwater', 'quay'): L['pier'].append((g, mm, t.get('floating', '')))
        elif cls: L['area'].append((g, cls, t.get('name', ''), t.get('sport', '')))
        if b == 'train_station': L['station'].append((g, t.get('name', '')))   # a railway station's building, named or not (paths' rail joins)
        if b and t.get('location') == 'underground': L['underground'].append(g)   # a building under the ground, which the bake does not raise (underground.py)
        if b == 'roof': L['roof'].append((g, {k: t[k] for k in ROOF_TAGS if k in t}))
        if 'building:part' in t: L['part'].append((g, dict((x.k, x.v) for x in t)))
        elif b and 'name' in t: L['named_building'].append((g, t['name'], b, t.get('height', ''), t.get('wikidata', '')))
        if poi:
            r = g.representative_point(); L['poi'].append((r.x, r.y, poi[0], poi[1], t['name'], t.get('wikidata', ''), g.area, 'a%d' % o.id))
print({k: len(v) for k, v in L.items()}, round(time.time() - t0))
pickle.dump(L, open(out, 'wb'), protocol=5)
