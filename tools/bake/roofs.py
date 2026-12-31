"""Roofs without walls. OpenStreetMap tags them building=roof (a platform's roof, a petrol station's canopy, a bus shelter, a
market's shed) and Overture gives them class roof. Drawn as buildings they were blocks with windows, from the ground up: the
five over Richmond station's platforms, which stand on its bridges, walled off Punt Road below (30 December 2026). They are drawn
as a thin slab on posts, open underneath, at the level they belong to. A carport may have walls and stays a building.

What a roof stands on is found at points over its footprint:
- a railway's deck, where the roof covers a platform beside the track, or is mapped a layer above it and next to it;
- a road's or path's deck, where the roof is mapped above it by its layer, or on the same layer and covering mostly it. Nearly
  every roof is on layer 1, whatever it stands on, so a footbridge on that layer crossing a platform's roof does not raise it;
- the top of the building it covers, when it covers mostly that: a grandstand's roof is mapped over the stand;
- the ground, everywhere else.
A roof the map puts below a bridge stays under it. Needs numpy and shapely (the bake's Python)."""
import math, numpy as np, shapely
from shapely import STRtree
from underground import match

# The middle height of the roofs Overture has heights for, by area in m2: 332 of Greater Sydney's 5,267 (30 December 2026)
HEIGHTS = ((40, 2.8), (100, 3.5), (300, 4.1), (1200, 4.9), (math.inf, 6.0))
def height(area): return next(h for a, h in HEIGHTS if area < a)
def thick(area): return 0.25 if area < 100 else 0.4 if area < 1200 else 0.6

HEAD = 2.2            # least room under a roof, over the highest thing it stands on
OVER = 3.5            # a roof's top over the building it covers, at most
PLATFORM = 0.2        # the share of a roof that is over railway platforms, for it to be a platform's roof
REACH, BESIDE = 10, 3 # metres from a platform to the track it serves; from a roof a layer up to the track it is beside
SAME, ABOVE = 0.4, 0.2   # the share of a roof over decks that makes it stand on them, on the decks' layer and on a higher one
TRACK = 1.9           # half the width no post stands in along a track


def points(g, n=8):
    """Points over a footprint: its corners, and a grid of about n by n cells turned as it is."""
    c = shapely.get_coordinates(g); r = shapely.get_coordinates(shapely.minimum_rotated_rectangle(g))
    if len(r) < 5: return c
    k = (np.arange(n) + 0.5) / n; a, b = np.meshgrid(k, k); q = r[0] + a.reshape(-1, 1) * (r[1] - r[0]) + b.reshape(-1, 1) * (r[3] - r[0])
    return np.vstack([c, q[shapely.contains_xy(g, q)]])


def tags_of(feet, mapped):
    """OpenStreetMap's tags for each of the footprints feet, from mapped, [(outline, tags)]: {} where none is the same outline."""
    out = [{} for _ in feet]
    for a, b in zip(*match(feet, [m[0] for m in mapped])): out[a] = mapped[b][1]
    return out


def layer(t):
    """The layer tags give, or None."""
    try: return int(float(t['layer']))
    except (KeyError, ValueError): return None


def called(name, t, platform):
    """What a click on a roof calls it."""
    if name: return name
    if t.get('shelter_type') == 'public_transport' and not platform: return 'Stop shelter'
    if platform: return 'Platform roof'
    return {'fuel': 'Petrol station canopy', 'shelter': 'Shelter', 'marketplace': 'Market roof'}.get(t.get('amenity'), 'Roof')


class Level:
    """What one roof stands on. at(points): its heights there. base: the height the roof's own is measured from; high: the
    highest it must clear; ceiling: the underside of a bridge over it, or None; low: the lowest ground."""
    def __init__(s, at, base, high, low, ceiling=None, platform=False, building=False):
        s.at, s.base, s.high, s.low, s.ceiling, s.platform, s.building = at, base, high, low, ceiling, platform, building

    def top(s, h, area, stated=False):
        """The height of the roof's top. A stated height is the map's, from the ground, unless that leaves no room to stand
        under it: then, like a guess, it is from what the roof stands on."""
        least = s.high + HEAD + thick(area)
        if stated and s.low + h >= least: return s.low + h
        z = max(s.base + (min(h, OVER) if s.building else h), least)
        return z if s.ceiling is None else min(z, s.ceiling)


class Levels:
    """ground(x, n): the ground's height. tracks and decks: [(line, metres along it, heights there, width, layer)]; a track on
    the ground has None for its metres and heights, and a path's deck has True after its layer. platforms: outlines.
    buildings: their footprints, and tops(i) the height of one's top."""
    def __init__(s, ground, tracks=(), decks=(), platforms=(), buildings=(), tops=None):
        s.ground, s.tracks, s.decks, s.platforms, s.buildings, s.tops = ground, list(tracks), list(decks), np.array(list(platforms), dtype=object), buildings, tops
        s.tt, s.dt, s.pt, s.bt = STRtree([t[0] for t in s.tracks]), STRtree([d[0] for d in s.decks]), STRtree(s.platforms), STRtree(buildings)

    @staticmethod
    def _along(line, d, z, P): return np.interp(shapely.line_locate_point(line, shapely.points(P)), d, z)

    def of(s, g, ly=None):
        """What the footprint g, on layer ly (None: the map gives none), stands on. -> Level"""
        g = g if g.is_valid else shapely.make_valid(g); P = points(g); area = max(g.area, 1e-6); low = float(s.ground(P[:, 0], P[:, 1]).min())
        near = [int(j) for j in s.pt.query(g, predicate='intersects')]
        platform = bool(near) and shapely.area(shapely.intersection(g, shapely.union_all(s.platforms[near]))) / area >= PLATFORM
        # the tracks: a platform is level with the nearest, on its deck or on the ground
        T = [int(j) for j in s.tt.query(g, predicate='dwithin', distance=REACH)]; above = lambda j: ly is not None and ly > s.tracks[j][4]
        up = [j for j in T if s.tracks[j][1] is not None and (platform and (ly is None or ly >= s.tracks[j][4]) or above(j) and s.tracks[j][0].distance(g) <= BESIDE)]
        flat = [j for j in T if s.tracks[j][1] is None] if up else []
        # the other decks: those it is above, and those on its layer if it covers mostly them
        D = [int(j) for j in s.dt.query(g, predicate='intersects')]; paths = {j: len(s.decks[j]) > 5 and s.decks[j][5] for j in D}
        lay = {j: ly if ly is not None else 1 if paths[j] else 0 for j in D}
        over = [j for j in D if lay[j] > s.decks[j][4]]; same = [j for j in D if lay[j] == s.decks[j][4]]
        wide = lambda d: shapely.buffer(d[0], d[3] / 2 + 0.5, cap_style='flat')
        share = lambda js: shapely.area(shapely.intersection(g, shapely.union_all([wide(s.decks[j]) for j in js]))) / area if js else 0
        if share(over + same) >= SAME: use, carried = over + same, True
        else: use, carried = over, share(over) >= ABOVE
        # points along the ways too, where they pass under or over it: a narrow footbridge falls between the grid's
        along = lambda ds: np.vstack([np.zeros((0, 2))] + [shapely.get_coordinates(shapely.segmentize(shapely.intersection(d[0], g), 4)) for d in ds])

        def at(Q):
            Q = np.asarray(Q, float).reshape(-1, 2); z = np.array(s.ground(Q[:, 0], Q[:, 1]), float); pts = shapely.points(Q)
            if up:
                js = up + flat; d = np.array([shapely.distance(s.tracks[j][0], pts) for j in js]); k = d.argmin(0)
                for i, j in enumerate(up):
                    m = (k == i) & (d[i] <= REACH)
                    if m.any(): z[m] = np.maximum(z[m], s._along(*s.tracks[j][:3], Q[m]))
            for j in use:
                m = shapely.dwithin(s.decks[j][0], pts, s.decks[j][3] / 2 + 0.5)
                if m.any(): z[m] = np.maximum(z[m], s._along(*s.decks[j][:3], Q[m]))
            return z
        z = at(P); X = along([s.decks[j] for j in use] + [s.tracks[j] for j in up]); zx = at(X); high = float(max(z.max(), zx.max() if len(X) else -math.inf))
        C = along([s.decks[j] for j in use]) if carried else P; base = float(np.median(at(C) if len(C) else z))
        # the building under it
        B = [int(j) for j in s.bt.query(g, predicate='intersects')] if s.tops else []
        if B:
            sh = [shapely.area(shapely.intersection(g, shapely.make_valid(s.buildings[j]))) / area for j in B]; big = [(j, v) for j, v in zip(B, sh) if v > 0.05]
            if sum(v for _, v in big) >= 0.5:
                t = max(s.tops(j) for j, _ in big); feet = shapely.union_all([shapely.make_valid(s.buildings[j]) for j, _ in big]); under = at
                return Level(lambda Q: np.where(shapely.intersects(feet, shapely.points(np.asarray(Q, float).reshape(-1, 2))), t, under(Q)), t, max(t, high), low, None, platform, True)
        # a bridge the map puts over it; one too low to stand a roof under there is a ramp's end, and not over it
        over_it = [(s.decks[j], lay[j]) for j in D if lay[j] < s.decks[j][4]] + [(s.tracks[j], ly or 0) for j in T if s.tracks[j][1] is not None and j not in up and (ly or 0) < s.tracks[j][4]]; c = []
        for d, _ in over_it:
            Q = np.vstack([along([d]), P[shapely.dwithin(d[0], shapely.points(P), d[3] / 2 + 0.5)]])
            if len(Q): c.append(float(s._along(*d[:3], Q).min()) - 1.2)
        c = [v for v in c if v >= high + HEAD + thick(area)]; return Level(at, base, high, low, min(c) if c else None, platform)


def posts(p, blocked=None):
    """Where a roof's posts stand: in rows along its longer side, about 9 m apart, in two rows or one every 12 m of its width,
    half a metre in from its edges; fewer and further apart than that past 36. blocked(points, lanes): where none may stand, with
    lanes not on a service lane either. Where that leaves under half of them the rows are tried further in (off a track along
    the roof's edge), then on the lanes (a canopy's are mapped roughly), and the most that can stand do."""
    r = shapely.get_coordinates(shapely.minimum_rotated_rectangle(p))
    if len(r) < 5: return np.zeros((0, 2))
    u, v = r[1] - r[0], r[3] - r[0]
    if np.hypot(*u) < np.hypot(*v): u, v = v, u
    a, b = np.hypot(*u), np.hypot(*v); na, nb = max(2, round(a / 9) + 1), max(2, round(b / 12) + 1)
    if na * nb > 36: k = math.sqrt(36 / (na * nb)); na, nb = max(2, int(na * k)), max(2, int(nb * k))
    def rows(inset):
        ea, eb = min(0.5 / a, 0.2), min(inset / b, 0.5); i, j = np.meshgrid(np.linspace(ea, 1 - ea, na), np.unique(np.linspace(eb, 1 - eb, nb)))
        q = r[0] + i.reshape(-1, 1) * u + j.reshape(-1, 1) * v; return q[shapely.contains_xy(p, q)]
    q = rows(min(0.5, b / 5))
    if len(q) < 3:   # a shape its rectangle's rows miss: its own corners, drawn in
        s = p.buffer(-min(0.5, b / 5)); s = max(shapely.get_parts(s), key=lambda e: e.area, default=None)
        q = shapely.get_coordinates(s.simplify(1))[:-1][:8] if s is not None and not s.is_empty else q
    if not blocked or not len(q): return q
    best = q[:0]
    for lanes in (True, False):
        for t in [q] + [rows(e) for e in (2, 3.5, 5, b / 2) if e <= b / 2]:
            free = t[~blocked(t, lanes)] if len(t) else t
            if len(free) * 2 >= len(q): return free
            if len(free) > len(best): best = free
    return best


def shafts(q, z0, z1, w):
    """The posts' four sides each, from heights z0 to z1. -> (vertices, triangles)"""
    n = len(q); d = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * w / 2; c = (q[:, None] + d[None]).reshape(-1, 2); z0 = np.repeat(np.broadcast_to(z0, n), 4)
    k = np.arange(4); j = (k + 1) % 4; f = np.stack([k, j, 4 + k, j, 4 + j, 4 + k], 1).reshape(-1)
    V = np.stack([np.column_stack([c, z0]).reshape(n, 4, 3), np.column_stack([c, np.full(4 * n, z1)]).reshape(n, 4, 3)], 1).reshape(-1, 3)
    return V, (np.arange(n)[:, None] * 8 + f[None]).reshape(-1)
