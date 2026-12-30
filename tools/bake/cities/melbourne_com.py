"""The City of Melbourne's 2023 building footprints, as models of every structure in the council's area.

The council surveyed its area in May 2023 and publishes each structure as a stack of tiers (CC BY 4.0): a footprint with
the lowest and highest elevation of that tier, in metres AHD, the datum of the ground model. A tier is drawn as a prism from
one to the other, and the stack makes the building: Australia 108's seven tiers from 2.4 m to 318.9 m, the MCG's stands, the
setbacks of a Collins Street tower. A pitched tier (gable, hip or pyramid) gets its roof, its top being the ridge.

cities/melbourne.py hands them to the bake as MODELS, so they hide the Overture outlines beneath them and keep their form at
every distance. A structure takes its name, and the class its style follows, from the Overture outline it overlaps most.
Bridges, jetties, platforms, tram stops, ramps and tunnels are left to OpenStreetMap's lines and decks.
"""
import collections, json, math, os
import numpy as np, shapely, mapbox_earcut as earcut
from shapely.geometry import Polygon
from geo import to_local, inv, X0, N0, X1, N1

KEEP = {'Structure', 'Toilet', 'Public Toilet'}
# The Arts Centre's spire is one thin tier in the footprints, 52 m to 159.5 m: drawn instead as the white lattice cone it is,
# from a base of about 20 m across on the theatres' roof to a needle (radius at the foot in metres)
SPIRES = {'810427': ('Arts Centre Melbourne spire', 10.0)}
# Structures modelled by hand instead (cities/melbourne_landmarks.py): the Shrine of Remembrance, Government House, Parliament House
# and the Royal Exhibition Building; the builders' sheds that stood on Parliament House's carriageway in 2023 (902054);
# and the landmarks' neighbours: Melbourne Museum's five structures, St Patrick's Cathedral, the Princess Theatre, the Hotel Windsor and
# the Old Treasury; Flinders Street Station and the State Library; St Paul's Cathedral (819362); and Federation Square's six, with
# the shed Town Hall station's builders worked under at its corner in 2023 (814434), since taken down; and Zinc and the terrace east of Russell Street, on its deck
HAND_BUILT = {'805120', '818546', '812895', '816860', '902054', '802412', '802411', '901486', '808165', '808166', '801997', '809046', '811750', '818568', '804817', '805833',
              '819362', '806667', '805928', '805929', '816359', '812338', '816815', '814434', '809180', '818825'}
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


def spire(c, z0, z1, r0, k=8):
    """An octagonal cone from radius r0 at z0 to a needle at z1, its walls wound outward as prism's."""
    a = np.arange(k) * 2 * np.pi / k; ring = np.column_stack([np.cos(a), np.sin(a)])
    lo, hi = c + ring * r0, c + ring * 0.3; j = (np.arange(k) + 1) % k; i = np.arange(k)
    v = np.concatenate([np.column_stack([lo, np.full(k, z0)]), np.column_stack([hi, np.full(k, z1)])])
    f = np.column_stack([i, j, k + i, j, k + j, k + i]).reshape(-1, 3)
    return v, np.concatenate([f, np.column_stack([np.full(k - 2, k), k + i[1:-1], k + i[2:]])])


def council_models(geo):
    import duckdb
    from shapely import STRtree
    from cities import melbourne as M
    from cities.melbourne import hood_name, style, LANDMARKS, COM_FOOTPRINTS
    by = collections.defaultdict(list)
    for f in json.load(open(f'{geo}/misc/{COM_FOOTPRINTS}'))['features']:
        p = f['properties']; lo, hi = p.get('footprint_min_elevation'), p.get('footprint_max_elevation')
        if p['structure_id'] in HAND_BUILT or p.get('footprint_type') not in KEEP or not f.get('geometry') or lo is None or hi is None or hi - lo < 0.3: continue
        g = to_local(shapely.geometry.shape(f['geometry'])); g = g if g.is_valid else g.buffer(0)
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon' and q.area > 1: by[p['structure_id']].append((q, float(lo), float(hi), p.get('roof_type') or ''))
    # Overture's outlines over the council's area: names, and the class a style follows
    feet = {s: shapely.union_all([q for q, *_ in ts]) for s, ts in by.items()}
    feet = {s: (g if g.is_valid else g.buffer(0)) for s, g in feet.items() if X0 <= g.centroid.x <= X1 and N0 <= g.centroid.y <= N1}
    x0, n0, x1, n1 = shapely.bounds(shapely.union_all([g.envelope for g in feet.values()])) if feet else (0, 0, 0, 0)
    (w, s), (e, n) = inv(x0, n0), inv(x1, n1)
    con = duckdb.connect(); con.execute('load spatial')
    rows = con.execute(f"select name, class, subtype, wkb from '{geo}/overture/building.parquet' where ST_Intersects(ST_GeomFromWKB(wkb), ST_MakeEnvelope({w}, {s}, {e}, {n}))").fetchall()
    og = [to_local(shapely.from_wkb(bytes(r[3]))) for r in rows]; og = [g if g.is_valid else g.buffer(0) for g in og]; ot = STRtree(og)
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
        if sid in SPIRES:
            name, r0 = SPIRES[sid]; v, f = spire(np.array([c.x, c.y]), base, top, r0)
            out.append((name, 'Building', v, f.astype('i4'), 'structure', 9)); named += 1; continue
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
