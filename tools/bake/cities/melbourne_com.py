"""The City of Melbourne's 2023 building footprints, as models of every structure in the council's area.

The council surveyed its area in May 2023 and publishes each structure as a stack of tiers (CC BY 4.0): a footprint with
the lowest and highest elevation of that tier, in metres AHD, the datum of the ground model. A tier is drawn as a prism from
one to the other, and the stack makes the building: Australia 108's seven tiers from 2.4 m to 318.9 m, the MCG's stands, the
setbacks of a Collins Street tower. A pitched tier (gable, hip or pyramid) gets its roof, its top being the ridge.

cities/melbourne.py hands them to the bake as MODELS, so they hide the Overture outlines beneath them and keep their form at
every distance. A structure takes its name, and the class its style follows, from the Overture outline it overlaps most.
Some stacks lack a tier, which would leave what stood on it in the air: grounded() carries those down, and towers() puts
back a tower of which only the plant rooms on its roof were published. Bridges, jetties, platforms, tram stops, ramps and tunnels are left to OpenStreetMap's lines and decks.
"""
import collections, json, math, os
import numpy as np, shapely, shapely.affinity, mapbox_earcut as earcut
from shapely.geometry import Polygon
from geo import to_local, inv, X0, N0, X1, N1
from cities.melbourne_corners import CORNERS

KEEP = {'Structure', 'Toilet', 'Public Toilet'}
# Structures modelled by hand instead (cities/melbourne_landmarks.py): the Shrine of Remembrance, Government House, Parliament House
# and the Royal Exhibition Building; the builders' sheds that stood on Parliament House's carriageway in 2023 (902054);
# and the landmarks' neighbours: Melbourne Museum's five structures, St Patrick's Cathedral, the Princess Theatre, the Hotel Windsor and
# the Old Treasury; Flinders Street Station and the State Library; St Paul's Cathedral (819362); and Federation Square's six, with
# the shed Town Hall station's builders worked under at its corner in 2023 (814434), since taken down; and Zinc and the terrace east of Russell Street, on its deck;
# and the Arts Centre: the Theatres Building with its spire (810427) and Hamer Hall (813491); and Forum Melbourne (806370);
# and the Regent Theatre (805367), Her Majesty's (800083), the Comedy (800611), the Athenaeum (806385) and the Capitol (815638); and in Chinatown Num Pon Soon (806524), Sum Kum Lee (815227), the Mission Church (801905) the Nationalist Party (810762) the Chinese Museum (813140) and the Mission of the Epiphany (818733, 813591);
# and Trinity College's fourteen, with the Deanery's garage (815046) and the tent that stood on the lawn in 2023 (903261);
# and the row across Flinders Street from the station (815722 to 816565; 900434 and 901135 were the offices of Town Hall Station's builders), in melbourne_flinders.py;
# and South Wharf: the cargo sheds round the Polly Woodside's dock (805462 to 805466, 809643), the Convention Centre with its hotel (808421) and the Exhibition Centre (805197),
# whose tilted blade the council has a second time as a block in the air (815363);
# and the National Gallery of Victoria with its garden buildings (802766), in melbourne_ngv.py;
# and the warehouse along AC/DC Lane (813445), in melbourne_acdc_lane.py;
# and the corners of the city's classical and art deco streets (cities/melbourne_corners.py)
HAND_BUILT = {'805120', '818546', '812895', '816860', '902054', '802412', '802411', '901486', '808165', '808166', '801997', '809046', '811750', '818568', '804817', '805833',
              '819362', '806667', '805928', '805929', '816359', '812338', '816815', '814434', '809180', '818825', '810427', '813491', '806370', '805367', '800083', '800611', '806385', '815638', '806524', '815227', '801905', '810762', '813140', '818733', '813591',
              '815064', '815060', '815054', '815049', '815048', '815053', '815055', '819215', '815059', '815058', '815047', '815056', '815065', '901430', '903261', '815046',
              '815722', '809217', '814052', '801339', '805487', '806304', '813650', '814888', '814766', '816565', '900434', '901135',
              '805462', '805463', '805464', '805465', '805466', '809643', '808421', '805197', '815363', '802766', '813445'} | CORNERS
PITCH = {'Gable': 0.0, 'Hip': None, 'Pyramid': 0.5}   # how far the ridge is drawn in from each end; None: by the plan's shape


def _ccw(t, v):
    A = v[t]; cr = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 1, 1] - A[:, 0, 1]) * (A[:, 2, 0] - A[:, 0, 0])
    return np.where((cr < 0)[:, None], t[:, ::-1], t)


def prism(p, z0, z1, floor):
    """Walls from z0 to z1 and a roof, as tools/bake/bake.py extrudes; floor: an underside too, for a tier that overhangs."""
    o = shapely.geometry.polygon.orient(p); rings = [np.asarray(o.exterior.coords)[:-1, :2]] + [np.asarray(r.coords)[:-1, :2] for r in o.interiors]
    V, I, n = [], [], 0
    for r in rings:
        k = len(r); a = np.arange(k); j = (a + 1) % k
        V += [np.column_stack([r, np.full(k, z0)]), np.column_stack([r, np.full(k, z1)])]
        I.append(np.column_stack([n + a, n + j, n + k + a, n + j, n + k + j, n + k + a]).reshape(-1, 3)); n += 2 * k
    v = np.concatenate(rings); t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3)
    if len(t):
        t = _ccw(t, v); V.append(np.column_stack([v, np.full(len(v), z1)])); I.append(t + n); n += len(v)
        if floor: V.append(np.column_stack([v, np.full(len(v), z0)])); I.append(t[:, ::-1] + n)
    return np.concatenate(V), np.concatenate(I)


def gable(c, z0, eave, ridge, hip):
    """A rectangle's walls to the eave and a ridged roof over them (hip 0: gable ends; 0.5: a pyramid), as bake.py builds houses."""
    m1, m2 = (c[1] + c[2]) / 2, (c[3] + c[0]) / 2; d = m2 - m1; m1, m2 = m1 + d * hip, m2 - d * hip
    V = np.array([[*q, z0] for q in c] + [[*q, eave] for q in c] + [[*m1, ridge], [*m2, ridge]])
    I = []
    for k in range(4): j = (k + 1) % 4; I += [k, j, 4 + k, j, 4 + j, 4 + k]
    I += [4, 5, 8, 4, 8, 9, 6, 7, 9, 6, 9, 8, 5, 6, 8, 7, 4, 9]
    return V, np.array(I).reshape(-1, 3)


def obb(p):
    r = shapely.minimum_rotated_rectangle(p)
    if r.geom_type != 'Polygon': return None
    c = np.asarray(shapely.geometry.polygon.orient(r).exterior.coords)[:4, :2]; a, b = np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))
    if a < b: c = np.roll(c, -1, axis=0); a, b = b, a
    return c, a, b, r.area


def tier(p, lo, hi, roof, floor, rnd):
    """One tier as (vertices, faces): a prism, or for a pitched roof walls to the eave and the roof above them."""
    h = hi - lo; o = obb(p) if roof in PITCH and 2.5 < h < 24 else None
    if o is not None and o[3] and p.area / o[3] > 0.6 and o[2] > 3:
        c, a, b, ar = o
        rise = min(b * .42, h * .5, 6.0) * (0.6 + rnd * .4); rise = min(rise, max(1.0, h - 2.2))
        hip = PITCH[roof] if PITCH[roof] is not None else min(.3, b / a * .45)
        if p.area / ar > 0.83: return gable(c, lo, hi - rise, hi, hip)
        v, f = prism(p, lo, hi - rise, floor); v1, f1 = gable(c * .86 + c.mean(0) * .14, hi - rise - .1, hi - rise - .1, hi, hip)
        return np.concatenate([v, v1]), np.concatenate([f, f1 + len(v)])
    return prism(p, lo, hi, floor)


def grounded(by, low):
    """Structures (id: [(polygon, bottom, top, roof)]) with no tier left in the air: one with nothing under four fifths of it or more goes down to
    the highest tier beneath it, its own structure's or another's, or where there is none to its structure's lowest level (low: id -> metres).
    A wide thin sheet, such as a grandstand's canopy, stays where it was measured."""
    T = [(s, *t) for s, ts in by.items() for t in ts]; tree = shapely.STRtree([t[1] for t in T]); out = {s: [] for s in by}; n = 0
    for i, (s, q, lo, hi, roof) in enumerate(T):
        floor = min(low[s], min(t[1] for t in by[s])); to = lo
        if lo > floor + .01 and not (hi - lo < 1.2 and q.area > 300 and min(t[1] for t in by[s]) < low[s] + 1):
            under = [T[j] for j in tree.query(q, predicate='intersects') if j != i and T[j][2] < lo - .01]
            held = shapely.union_all([t[1].buffer(.3) for t in under if t[3] >= lo - .6])
            if q.difference(held).buffer(-.4).buffer(.4).area > .8 * q.area:
                to = max([t[3] for t in under if t[3] < lo and t[1].intersection(q).area > .3 * q.area], default=floor); n += 1
        out[s].append((q, to, hi, roof))
    return out, n


def towers(by, low, outlines):
    """Tiers for the towers whose roofs alone were published: (id, polygon, bottom, top). Such a structure's lowest tier starts above its lowest
    level, and small ones stand about on an outline of Overture's that the council's tiers leave mostly bare. They are the plant rooms on its
    roof, so the outline is raised to the lowest of them, moved first by up to 6 m to hold them, as the two sources lie a few metres apart."""
    def solid(g, s): return shapely.union_all([S[j][1] for j in all_.query(g, predicate='intersects') if S[j][0] != s or S[j][1].area >= .35 * g.area])   # not the structure's own small tiers
    tree = shapely.STRtree(outlines); S = [(s, t[0]) for s, ts in by.items() for t in ts]; all_ = shapely.STRtree([q for _, q in S]); out = []
    for s, ts in by.items():
        if min(t[1] for t in ts) < low[s] + 1: continue
        loose = []
        for q, lo, hi, _ in ts:
            if any(q.intersection(o).area > .5 * q.area and a < lo for o, a, *_ in ts) or any(q.equals(o) for o, _ in loose): continue
            loose.append((q, lo))
        best = None
        for k in {int(k) for q, _ in loose for k in tree.query(q, predicate='intersects')}:
            g = outlines[k]; rooms = [(q, lo) for q, lo in loose if q.area < .35 * g.area and q.intersection(g.buffer(6)).area > .9 * q.area]
            area = sum(q.area for q, _ in rooms)
            if not rooms or (len(rooms) < 2 and area < .2 * g.area): continue
            if g.intersection(solid(g, s)).area > .35 * g.area: continue
            if best is None or (len(rooms), area) > best[0]: best = (len(rooms), area), g, rooms
        if best is None: continue
        _, g, rooms = best; held = shapely.union_all([q for q, _ in rooms])
        near = solid(g.buffer(8), s)
        def worth(d): m = shapely.affinity.translate(g, *d); return m.intersection(held).area * 50 - m.intersection(near).area - .5 * math.hypot(*d)
        d = max(((x, y) for x in range(-6, 7) for y in range(-6, 7) if x * x + y * y <= 36), key=worth)
        whole = shapely.union_all([shapely.affinity.translate(g, *d), held]).buffer(2, join_style='mitre').buffer(-2, join_style='mitre')   # the roof reaches under a room at its edge
        rest = whole.difference(near).buffer(-1.5, join_style='mitre').buffer(1.5, join_style='mitre')
        out += [(s, q, low[s], min(lo for _, lo in rooms)) for q in shapely.get_parts(rest) if q.area >= 12]
    return out


def council_models(geo):
    import duckdb
    from shapely import STRtree
    from cities import melbourne as M
    from cities.melbourne import hood_name, style, LANDMARKS, COM_FOOTPRINTS
    by = collections.defaultdict(list); low = {}
    for f in json.load(open(f'{geo}/misc/{COM_FOOTPRINTS}'))['features']:
        p = f['properties']; lo, hi = p.get('footprint_min_elevation'), p.get('footprint_max_elevation')
        if p['structure_id'] in HAND_BUILT or p.get('footprint_type') not in KEEP or not f.get('geometry') or lo is None or hi is None or hi - lo < 0.3: continue
        least = p.get('structure_min_elevation'); low[p['structure_id']] = min(low.get(p['structure_id'], 1e9), float(lo if least is None else least))
        g = to_local(shapely.geometry.shape(f['geometry'])); g = g if g.is_valid else g.buffer(0)
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon' and q.area > 1: by[p['structure_id']].append((q, float(lo), float(hi), p.get('roof_type') or ''))
    # Overture's outlines over the council's area: names, and the class a style follows
    x0, n0, x1, n1 = shapely.total_bounds([t[0] for ts in by.values() for t in ts]) if by else (0, 0, 0, 0)
    (w, s), (e, n) = inv(x0, n0), inv(x1, n1)
    con = duckdb.connect(); con.execute('load spatial')
    rows = con.execute(f"select name, class, subtype, wkb from '{geo}/overture/building.parquet' where ST_Intersects(ST_GeomFromWKB(wkb), ST_MakeEnvelope({w}, {s}, {e}, {n}))").fetchall()
    og = [to_local(shapely.from_wkb(bytes(r[3]))) for r in rows]; og = [g if g.is_valid else g.buffer(0) for g in og]; ot = STRtree(og)
    # the tiers the survey left out
    back = towers(by, low, og); by, n = grounded(by, low)
    for s, q, lo, hi in back: by[s].append((q, lo, hi, ''))
    print('council tiers carried down', n, 'towers put back', len({b[0] for b in back}), flush=True)
    feet = {s: shapely.union_all([q for q, *_ in ts]) for s, ts in by.items()}
    feet = {s: (g if g.is_valid else g.buffer(0)) for s, g in feet.items() if X0 <= g.centroid.x <= X1 and N0 <= g.centroid.y <= N1}
    hoods = json.load(open(f'{geo}/misc/hoods.geojson'))['features'] if os.path.exists(f'{geo}/misc/hoods.geojson') else []
    hg = [to_local(shapely.geometry.shape(h['geometry'])) for h in hoods if h.get('geometry')]; hn = [hood_name(h['properties']) for h in hoods if h.get('geometry')]
    ht = STRtree(hg)
    out = []; named = 0
    for sid, g in feet.items():
        ts = by[sid]; base = min(lo for _, lo, _, _ in ts); top = max(hi for _, _, hi, _ in ts); c = g.centroid
        rnd = (math.sin(c.x * 12.9898 + c.y * 78.233) * 43758.5453) % 1.0
        name, cls, sub, best = '', '', '', 0.0
        for k in ot.query(g, predicate='intersects'):
            a = og[k].intersection(g).area
            if a < 0.3 * min(og[k].area, g.area): continue
            r = rows[k]
            if a > best: best, cls, sub = a, r[1] or '', r[2] or ''
            if r[0] and (not name or a > named_a): name, named_a = r[0], a
        k = ht.query(c, predicate='within'); hood = hn[k[0]] if len(k) else ''
        lm = next(((sty, tint) for rx, sty, tint in LANDMARKS if rx.search(name)), None)
        sty, tint = lm if lm else (style(hood, top - base, g.area, cls, sub, rnd), 0)
        V, F, n_ = [], [], 0
        for q, lo, hi, roof in ts:
            qs = q.simplify(0.35); qs = qs if qs.geom_type == 'Polygon' and qs.is_valid and qs.area > 1 else q
            v, f = tier(qs, lo, hi, roof if sty in M.PITCHED else '', lo > base + 2.0, rnd)
            V.append(v); F.append(f + n_); n_ += len(v)
        if not n_: continue
        named += bool(name)
        out.append((name, 'Building', np.concatenate(V), np.concatenate(F).astype('i4'), sty, tint))
    print('council structures', len(out), 'named', named, 'tiers', sum(len(by[s]) for s in feet), flush=True)
    return out
