"""River banks as the bake draws them. OpenStreetMap's outlines carry a point every 25 m or so, joined by straight lines.
follow() takes a survey's closer outline wherever the two agree to within REACH, and round_banks() then rounds the gentle
corners that are left. Water changes hands in slivers between the old bank and the new, so every section of a river keeps
its name, level and tide, and cover() lays the ground beside a bank over the slivers it gains."""
import math, numpy as np, shapely
from shapely import STRtree
RIVER = ('river', 'stream', 'riverbank')
REACH = 8.0      # m: a survey's bank further than this from the map's is another reading of the river, and the map's is kept
CUT = 12.0       # m: the most a corner is trimmed back along each side
GENTLE = 65.0    # degrees: a sharper turn is a dock, a weir or a wall, and stays
FINE = 0.1       # m: a point that moves the bank by less than this is left out
STEP = 8.0       # degrees each short side of a rounded corner turns
def polys(g): return [p for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == 'Polygon' and p.area > 0.01]
def ok(g): return g if g.is_valid else g.buffer(0)
def join(gs): return ok(shapely.union_all([ok(g) for g in gs], grid_size=0.01)) if len(gs) else shapely.Polygon()

def reached(piece, other, reach):
    """Is all of piece within reach of the (prepared) geometry other?"""
    return bool(shapely.dwithin(other, shapely.points(shapely.get_coordinates(shapely.segmentize(piece.boundary, 4))), reach).all())
def follow(water, survey, keep=None, reach=REACH):
    """The water's outline moved to the survey's where they lie within reach of each other. keep: an STRtree of what stands on
    dry ground (roads, rails, buildings), which no bank may be moved under."""
    if water.is_empty or survey.is_empty: return water
    wb, sb = water.boundary, survey.boundary
    for g in (water, survey, wb, sb): shapely.prepare(g)
    # a sliver lies between the two banks, so it touches both; an island or a pond only one of them has does not
    between = lambda p: shapely.dwithin(wb, p, 0.05) and shapely.dwithin(sb, p, 0.05)
    lose = [p for p in polys(shapely.difference(water, survey)) if between(p) and reached(p, survey, reach)]
    gain = [p for p in polys(shapely.difference(survey, water)) if between(p) and reached(p, water, reach)]
    if keep is not None: gain = [p for p in gain if not len(keep.query(p, predicate='intersects'))]
    # one that would join two waters is left dry
    old = polys(water); tr = STRtree(old); gain = [p for p in gain if len(tr.query(p, predicate='dwithin', distance=0.05)) < 2]
    # and one that would cut a water in two stays wet
    while True:
        new = join([shapely.difference(water, shapely.union_all(lose))] if lose else [water]); parts = polys(new)
        if len(parts) <= len(old) or not lose: break
        tr = STRtree(parts); cut = [len(tr.query(p, predicate='dwithin', distance=0.05)) > 1 for p in lose]
        if not any(cut): break
        lose = [p for p, c in zip(lose, cut) if not c]
    return join([new] + gain)

def round_ring(c, fixed):
    """Ring c (closed) with each gentle corner turned into a short curve; fixed: which of its points must not move."""
    c, fixed = c[:-1], fixed[:-1]; far = np.hypot(*(c - np.roll(c, 1, 0)).T) > 0.05; c, fixed = c[far], fixed[far]; n = len(c)
    if n < 4: return None
    u, v = c - np.roll(c, 1, 0), np.roll(c, -1, 0) - c; lu, lv = np.hypot(*u.T), np.hypot(*v.T)
    turn = np.degrees(np.abs((np.arctan2(v[:, 1], v[:, 0]) - np.arctan2(u[:, 1], u[:, 0]) + np.pi) % (2 * np.pi) - np.pi))
    h = np.minimum(CUT, np.minimum(lu, lv) / 2); out = []
    for i in range(n):
        if fixed[i] or turn[i] < STEP / 2 or turn[i] > GENTLE: out.append(c[i:i + 1]); continue
        a, b = c[i] - u[i] / lu[i] * h[i], c[i] + v[i] / lv[i] * h[i]; w = np.linspace(0, 1, math.ceil(turn[i] / STEP) + 1)[:, None]
        out.append((1 - w) ** 2 * a + 2 * w * (1 - w) * c[i] + w * w * b)
    out = np.vstack(out); return np.vstack([out, out[:1]])
def round_banks(water, other=None):
    """The water with its gentle corners rounded, but for those on the edge it shares with other water (the sea, a lake)."""
    if other is not None and not other.is_empty: shapely.prepare(other)
    else: other = None
    def ring(r):
        c = shapely.get_coordinates(r); f = np.zeros(len(c), bool) if other is None else shapely.dwithin(other, shapely.points(c), 0.5)
        o = round_ring(c, f); return c if o is None else o
    return join([shapely.Polygon(ring(p.exterior), [ring(i) for i in p.interiors]) for p in polys(water)]).simplify(FINE)

def hold(old, new, models):
    """new, but with old's bank wherever the two part beside one of models: a model that draws its own river's edge (the city's
    CUT) was fitted to the map's. The banks meet at a sliver's ends, so putting whole slivers back leaves no step."""
    m = shapely.union_all(models).buffer(0.5); shapely.prepare(m); near = lambda a, b: [p for p in polys(shapely.difference(a, b)) if m.intersects(p)]
    lose, gain = near(old, new), near(new, old)
    return join([shapely.difference(new, shapely.union_all(gain))] + lose) if lose or gain else new

def share(items, old, new):
    """The polygons items, whose union was old, made to cover new: each gives up what is no longer water, and what is newly
    water goes to the one it lies most against."""
    lose, gain = polys(shapely.difference(old, new)), polys(shapely.difference(new, old)); out = list(items); tr = STRtree(items)
    dry, wet = {}, {}
    for p in lose:
        for k in tr.query(p, predicate='intersects'): dry.setdefault(k, []).append(p)
    for p in gain:
        near = tr.query(p, predicate='dwithin', distance=0.05)
        if len(near): wet.setdefault(max(near, key=lambda k: (shapely.intersection(items[k], p.buffer(0.2)).area, -k)), []).append(p)
    for k in dry: out[k] = ok(shapely.difference(out[k], shapely.union_all(dry[k])))
    for k in wet: out[k] = join([out[k]] + wet[k])
    return out, lose
def cover(areas, slivers):
    """areas (a list of polygons) grown over the slivers of new dry ground beside them that none covers yet."""
    tr = STRtree(areas); add = {}
    for p in slivers:
        rim = p.buffer(0.3); near = {}
        for k in tr.query(rim):   # only the part of an area by the sliver: a national park has tens of thousands of points
            a = ok(shapely.clip_by_rect(areas[k], *rim.buffer(1).bounds))
            if not a.is_empty and shapely.dwithin(a, p, 0.1): near[int(k)] = a
        if not near: continue
        q = shapely.difference(p, shapely.union_all(list(near.values())))
        if q.area < 0.05: continue
        rim = q.buffer(0.3); add.setdefault(max(near, key=lambda k: (shapely.intersection(near[k], rim).area, -k)), []).append(q.buffer(0.05))
    return {k: ok(shapely.union_all([ok(areas[k])] + v)) for k, v in add.items()}
