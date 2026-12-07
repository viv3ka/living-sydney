"""One pass over the city's OpenStreetMap extract (the bake's, `.geo/<id>/osm/city.osm.pbf`) for the places people walk to.

Kept, in the bake's local metres: schools (with the tags that say their level or sector), shops, places to eat and drink,
parks, beaches, the coastline, unsealed paths and tracks, and the places visitors go. Nothing about people. The result is
cached beside the arrays; delete the cache to read the extract again.
"""
import os, pickle, sys, time
import numpy as np

FOOD = {'restaurant', 'cafe', 'fast_food', 'bar', 'pub', 'food_court', 'ice_cream', 'biergarten'}
PARK = {('leisure', 'park'), ('leisure', 'garden'), ('leisure', 'dog_park'), ('leisure', 'playground'), ('leisure', 'common'),
        ('landuse', 'recreation_ground'), ('landuse', 'village_green')}
VISIT = {'attraction', 'museum', 'gallery', 'zoo', 'aquarium', 'theme_park', 'viewpoint'}
UNSEALED = {'unpaved', 'dirt', 'gravel', 'ground', 'grass', 'compacted', 'fine_gravel', 'earth', 'mud', 'sand', 'rock', 'pebblestone', 'woodchips'}
PATHS = {'path', 'footway', 'track', 'bridleway'}
SCHOOL_TAGS = ('isced:level', 'school:level', 'operator:type', 'religion', 'denomination', 'school:gender', 'grades')


def extract(pbf, grid, cache):
    if os.path.exists(cache):
        return pickle.load(open(cache, 'rb'))
    import osmium, shapely
    from shapely import wkb
    fab = osmium.geom.WKBFactory()
    S, W, N, E = grid.f['bounds']
    pad = 0.005
    def inb(lon, lat): return W - pad < lon < E + pad and S - pad < lat < N + pad
    def local(g): return shapely.transform(g, lambda c: np.column_stack(grid.fwd(c[:, 0], c[:, 1])))
    L = {k: [] for k in ('school', 'shop', 'food', 'park', 'beach', 'coast', 'track', 'visit', 'named')}
    t0 = time.time()
    for o in osmium.FileProcessor(pbf).with_locations().with_areas():
        t = o.tags
        if not t: continue
        am, sh, tour = t.get('amenity'), t.get('shop'), t.get('tourism')
        if o.is_node():
            lon, lat = o.location.lon, o.location.lat
            if not inb(lon, lat): continue
            x, n = (float(v) for v in grid.fwd(lon, lat))
            ref = 'n%d' % o.id
        elif o.is_area():
            want = am in FOOD or am == 'school' or (sh and sh != 'vacant') or tour in VISIT or (('leisure', t.get('leisure')) in PARK) or \
                (('landuse', t.get('landuse')) in PARK) or t.get('natural') == 'beach' or am in ('library', 'theatre', 'arts_centre')
            if not want: continue
            try: g = wkb.loads(fab.create_multipolygon(o), hex=True)
            except Exception: continue
            c = g.representative_point()
            if not inb(c.x, c.y): continue
            g = local(g)
            if ('leisure', t.get('leisure')) in PARK or ('landuse', t.get('landuse')) in PARK:
                L['park'].append((g, t.get('leisure') or t.get('landuse'), t.get('name', ''), t.get('access', '')))
            if t.get('natural') == 'beach': L['beach'].append((g, t.get('name', ''), t.get('surface', '')))
            p = g.representative_point(); x, n = p.x, p.y
            ref = ('w%d' if o.from_way() else 'r%d') % o.orig_id()
        elif o.is_way():
            nat, hw = t.get('natural'), t.get('highway')
            if nat != 'coastline' and hw not in PATHS: continue
            try: g = wkb.loads(fab.create_linestring(o), hex=True)
            except Exception: continue
            c = shapely.get_coordinates(g)
            if not (inb(*c[0]) or inb(*c[-1]) or inb(*c[len(c) // 2])): continue
            g = local(g)
            if nat == 'coastline': L['coast'].append(g)
            else:
                sf, sac = t.get('surface', ''), t.get('sac_scale', '')
                if hw == 'track' or sf in UNSEALED or sac: L['track'].append((g, hw, sf, sac))
            continue
        else:
            continue
        name = t.get('name', '')
        if am == 'school':
            L['school'].append((x, n, name, ref, {k: t[k] for k in SCHOOL_TAGS if k in t}))
        if sh and sh != 'vacant': L['shop'].append((x, n, sh))
        if am in FOOD: L['food'].append((x, n, am))
        if tour in VISIT: L['visit'].append((x, n, tour, name, 'wikidata' in t or 'wikipedia' in t))
        if name and (tour in VISIT or am in ('library', 'theatre', 'arts_centre')): L['named'].append((x, n, name, tour or am))
    print(f'  OpenStreetMap read in {time.time() - t0:.0f} s: ' + ', '.join(f'{k} {len(v)}' for k, v in L.items()), file=sys.stderr)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    pickle.dump(L, open(cache, 'wb'))
    return L
