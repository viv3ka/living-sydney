"""Measured junctions: where a junction has been measured against the ground, the bake draws that in place of its own guess.

junctions.py works a junction out from OpenStreetMap's centrelines: widths from lane counts, kerb returns from a table of radii,
each arm leaving the node the way the centreline does. Two kinds of file in tools/bake/traces/<city>/ say better:

A fit (*.json) is the junction as a handful of numbers laid on OpenStreetMap's own centrelines (fitted): the through road's
half widths either side of its centreline, and for each side street the bearing it really runs on, where its axis meets the
through road, its width, and the radius of the kerb return on each side of it. The kerbs it draws are straight lines, the
road's own curve, and true arcs, so nothing of a photograph's shadows or trees gets into them; fit_junction.py finds the
numbers that agree best with an open photograph. These are also the numbers a redesign changes.

An outline (*.geojson) is the junction drawn point by point, in OpenStreetMap's tags, for a kerb line that has been surveyed:
a Polygon tagged area:highway=<the biggest road's class> is the carriageway, one tagged area:highway=traffic_island a raised
island, a LineString tagged road_marking=solid or dashed a painted line.

Inside a measured carriageway the bake's own junction surface, kerb returns, stop lines and footpath casing give way. The road
that runs on through the junction keeps its ribbon there, for its centre line and its cars, without its edge lines. Every
other carriageway is cut back to the measured kerb: a side street's centreline is where OpenStreetMap's mapper put the turning
path, not where the kerbs are.

Pure, like junctions.py: bake.py hands in the junctions and the roads, in its metres.
"""
import glob, json, math, os
import numpy as np
import shapely
from shapely.geometry import shape, Point, Polygon, LineString
import junctions

CLASS = {'motorway': 0, 'trunk': 1, 'primary': 2, 'secondary': 3, 'tertiary': 4, 'residential': 5, 'unclassified': 5, 'living_street': 5, 'service': 6}
PATTERN = {'solid': junctions.SOLID, 'dashed': junctions.GIVE_WAY}
MARGIN = 3.0     # the bake's own footpath casing stops this far short of a measured kerb
LINE_W = 0.25    # a painted lane line, as wide as the tiles can store one
STEP = 2.0       # a through road's kerbs are worked out this often along it
BEYOND = 6.0     # a fitted surface runs this far along the through road past the last of its kerb returns and islands
FIND = 5.0       # a fit's node is the junction within this of it
CLEAR = 10.0     # a fitted side street stops this far short of its next junction's node
BLEND = 12.0     # a through road's width changes over this far either side of where a side street's axis meets it


class Trace:
    """One junction as measured: its carriageway (a polygon), the class of road whose surface it takes, its islands, its
    painted lines as (points, pattern), and, of a fit, the through road's own part of the carriageway."""
    __slots__ = ('name', 'surface', 'cl', 'islands', 'paint', 'through')


class Fit:
    """A junction as numbers (a *.json's own keys): node [lon, lat] in the bake's metres; through {toward, left, right,
    left_ahead, right_ahead, left_taper, right_taper}; sides [{name, at, bearing, width, radius {left, right}, length if not as far as the street's next junction}]; islands [{from, to, width,
    offset}]. Stations are metres along the through road's centreline from the node, rising toward the arm that bears nearest
    `toward`; left and right are of that direction, and of a side street looking out along it from the junction."""
    __slots__ = ('name', 'node', 'cl', 'through', 'sides', 'islands', 'doc')


def read(doc, fwd):
    """A GeoJSON FeatureCollection -> Trace, or None if it holds no carriageway. fwd(lon, lat) -> the bake's (x, y)."""
    local = lambda g: shapely.transform(g, lambda c: np.column_stack(fwd(c[:, 0], c[:, 1])))
    t = Trace(); t.name = doc.get('name', ''); t.islands, t.paint, surf, t.cl, t.through = [], [], [], 6, None
    for f in doc.get('features', []):
        p, g = f.get('properties') or {}, local(shape(f['geometry']))
        kind = p.get('area:highway')
        if g.geom_type == 'Polygon' and kind == 'traffic_island': t.islands.append(g)
        elif g.geom_type == 'Polygon' and kind in CLASS: surf.append(g); t.cl = min(t.cl, CLASS[kind])
        elif g.geom_type == 'LineString' and p.get('road_marking') in PATTERN: t.paint.append((shapely.get_coordinates(g)[:, :2], PATTERN[p['road_marking']]))
    if not surf: return None
    t.surface = shapely.union_all(surf)
    return t


def read_fit(doc, fwd):
    f = Fit(); f.name = doc.get('name', ''); f.node = np.array([float(v) for v in fwd(*doc['node'])]); f.cl = CLASS.get(doc.get('highway', ''), 5)
    f.through, f.sides, f.islands = doc['through'], doc.get('sides', []), doc.get('islands', []); f.doc = doc
    return f


def load(folder, fwd):
    """Every measured junction in a folder, by file name: outlines as Trace, fits as Fit."""
    out = []
    for f in sorted(glob.glob(os.path.join(folder, '*.geojson')) + glob.glob(os.path.join(folder, '*.json'))):
        with open(f, encoding='utf-8') as h: doc = json.load(h)
        t = read(doc, fwd) if f.endswith('.geojson') else read_fit(doc, fwd)
        if t is not None: out.append(t)
    return out


# ---------------------------------------------------------------------------------------------------------------- a fit
def axis(j, toward):
    """The through road's centreline through junction j, as points and their stations: metres from the node, rising toward the
    arm that bears nearest `toward` degrees."""
    A, B = (j.arms[n] for n in j.through)
    off = lambda a: abs(((90 - math.degrees(a.th)) - toward + 180) % 360 - 180)
    if off(A) > off(B): A, B = B, A
    return np.vstack([B.pts[::-1], A.pts[1:]]), np.concatenate([-B.d[::-1], A.d[1:]])


def _along(pts, s, at):
    """The points at stations `at`, and the unit normals to the left of the way the stations rise."""
    f = lambda v: np.column_stack([np.interp(v, s, pts[:, 0]), np.interp(v, s, pts[:, 1])])
    t = f(np.minimum(at + 0.5, s[-1])) - f(np.maximum(at - 0.5, s[0])); t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)[:, None]
    return f(at), np.column_stack([-t[:, 1], t[:, 0]])


def _half(T, key, at, mouth):
    """The through road's half width on one side at stations `at`. Past a side street's mouth on that side it may be another
    width (left_ahead, right_ahead), since a kerb seldom carries on in line across a junction; the change is spread across
    the mouth, where there is no kerb to show it."""
    h = T[key] + T.get(key + '_taper', 0.0) * at
    if mouth is not None and key + '_ahead' in T: h = h + (T[key + '_ahead'] - T[key]) * np.clip((at - mouth + BLEND) / (2 * BLEND), 0.0, 1.0)
    return h


def _carriageway(pts, s, T, a, b, mouths):
    """The through road from station a to b: its polygon, and its left and right kerbs. mouths: where a side street meets
    it on its left and on its right, or None."""
    at = np.append(np.arange(a, b, STEP), b); p, n = _along(pts, s, at)
    L = p + n * _half(T, 'left', at, mouths[0])[:, None]; R = p - n * _half(T, 'right', at, mouths[1])[:, None]
    return Polygon(np.vstack([L, R[::-1]])).buffer(0), L, R


def fitted(f, j, whole=False):
    """A fit laid on junction j's through road -> Trace. Each side street is a straight strip from its axis's meeting with the
    through road; each corner is closed by the arc of its radius, tangent to both kerbs. whole: keep the through road for as
    far as junction j knows it (fit_junction.py compares that with a photograph); otherwise only as far as the junction's
    kerb returns and islands reach."""
    T = f.through; pts, s = axis(j, T.get('toward', 0.0)); lo, hi = float(s[0]), float(s[-1])
    out = lambda sd: np.array([math.sin(math.radians(sd['bearing'])), math.cos(math.radians(sd['bearing']))])
    lefts = [float(np.dot(_along(pts, s, np.array([float(sd['at'])]))[1][0], out(sd))) > 0 for sd in f.sides]
    mouths = [next((float(sd['at']) for sd, l in zip(f.sides, lefts) if l == side), None) for side in (True, False)]
    road, L, R = _carriageway(pts, s, T, lo, hi, mouths)
    arms = []
    for sd in f.sides:
        p0, n0 = _along(pts, s, np.array([float(sd['at'])])); p0, n0 = p0[0], n0[0]
        u = out(sd); n = junctions.rot(u); h = sd['width'] / 2
        # the strip stops short of the street's next junction, which draws its own kerbs
        nxt = next((q for k, q in enumerate(j.arms) if k not in j.through and q.name == sd.get('name') and q.jend), None)
        far = p0 + u * float(sd.get('length') or (max(float(np.dot(nxt.pts[-1] - p0, u)) - CLEAR, 8.0) if nxt is not None else 40.0))
        arms.append((sd, p0, u, n, Polygon([p0 + n * h, far + n * h, far - n * h, p0 - n * h]), L if float(np.dot(n0, u)) > 0 else R))
    U = shapely.union_all([road] + [a[4] for a in arms]); S = U
    for sd, p0, u, n, _, _ in arms:      # a kerb return on each side of each side street: the arc that closes the corner
        for side, key in ((1, 'left'), (-1, 'right')):
            r = float((sd.get('radius') or {}).get(key, 0.0))
            if r < 0.2: continue
            half = Polygon([p0 - u * 500, p0 + u * 500, p0 + u * 500 + n * side * 500, p0 - u * 500 + n * side * 500])
            S = S.union(U.buffer(r, quad_segs=24).buffer(-r, quad_segs=24).intersection(half))
    S = S.buffer(0)
    t = Trace(); t.name, t.cl, t.paint, t.islands = f.name, f.cl, [], []
    for i in f.islands:      # a raised island along the road: round at both ends
        w = float(i['width']); a, b = sorted((float(i['from']), float(i['to'])))
        p, n = _along(pts, s, np.linspace(a + w / 2, max(b - w / 2, a + w / 2 + 0.1), max(2, int((b - a) / STEP) + 1)))
        t.islands.append(LineString(p + n * float(i.get('offset', 0.0))).buffer(w / 2, quad_segs=6))
    # the through road's edge line carries on across each side street's mouth, broken
    inner = S.buffer(-0.15)
    for sd, p0, u, n, _, kerb in arms:
        for q in shapely.get_parts(LineString(kerb).intersection(inner)):
            if q.geom_type == 'LineString' and q.length > 2.0: t.paint.append((shapely.get_coordinates(q)[:, :2], junctions.GIVE_WAY))
    if not whole:
        rest = S.difference(road.buffer(0.05)); line = LineString(pts)
        at = [float(line.project(Point(q))) + lo for q in shapely.get_coordinates(rest)] + [float(v) for i in f.islands for v in (i['from'], i['to'])]
        if at:
            road = _carriageway(pts, s, T, max(lo, min(at) - BEYOND), min(hi, max(at) + BEYOND), mouths)[0]
            S = shapely.union_all([road, rest.buffer(0.06)]).buffer(0)
            t.paint = [(shapely.get_coordinates(q)[:, :2], pat) for p, pat in t.paint for q in shapely.get_parts(LineString(p).intersection(S)) if q.geom_type == 'LineString' and q.length > 2.0]
    t.surface, t.through = S, road
    return t


def _inside(line, area):
    """The stretches of a line inside an area, as (from, to) in metres along it."""
    out = []
    for part in shapely.get_parts(shapely.intersection(line, area)):
        if part.geom_type != 'LineString' or part.length < 0.05: continue
        c = shapely.get_coordinates(part); a, b = (float(shapely.line_locate_point(line, shapely.points(q))) for q in (c[0], c[-1]))
        out.append((min(a, b), max(a, b)))
    return out


def apply(J, roads, traces, skip=()):
    """Put each measured junction in place of what junctions.build made there. roads: the same list build had; skip: the
    indices of roads that pass over (bridges), which a junction on the ground does not touch."""
    for t in traces:
        if isinstance(t, Fit):      # a fit is laid on the priority junction at its node
            near = [j for j in J.list if j.kind == 'priority' and math.hypot(*(j.p - t.node)) < FIND]
            if not near: J.stats['fits with no junction'] += 1; continue
            t = fitted(t, min(near, key=lambda j: math.hypot(*(j.p - t.node))))
        S = t.surface; near = S.buffer(MARGIN)
        # the road that carries on through the junctions inside keeps its ribbon: its centre line and its cars
        through = set()
        for j in J.list:
            if j.kind == 'priority' and S.contains(Point(j.p)):
                for n in j.through: through.update(seg[0] for seg in j.arms[n].segs)
        # what the bake made of this ground gives way
        polys = []
        for g, cl in J.polys:
            if not g.intersects(near): polys.append((g, cl)); continue      # every other surface in the city stays as it was
            polys += [(q, cl) for q in shapely.get_parts(g.difference(near)) if q.geom_type == 'Polygon' and q.area > 1.0]
        J.polys = polys
        J.paint = [p for p in J.paint if not S.contains(Point((p[0][0] + p[0][-1]) / 2))]
        for k, r in enumerate(roads):
            if k in skip or r.cl > 6 or not r.g.intersects(S): continue
            for a, b in _inside(r.g, S):
                if k in through: J.edge[k].append((a, b, junctions.EDGE_LEFT | junctions.EDGE_RIGHT))
                else: J.cut[k].append((a, b))
            if k in J.cut: J.cut[k] = junctions.merged(J.cut[k])
            # a side street's centre line, as OpenStreetMap draws it turning in to meet the through road, is painted on a fit
            if t.through is not None and k not in through and r.cl <= 5:
                for q in shapely.get_parts(r.g.intersection(S).difference(t.through.buffer(0.3))):
                    if q.geom_type == 'LineString' and q.length > 3.0: t.paint.append((shapely.get_coordinates(q)[:, :2], junctions.SOLID))
        # and the measured junction goes down: its surface, its islands over the roads, its lines
        J.polys.append((S, t.cl)); J.traced.append(near)
        J.islands += t.islands
        J.paint += [(p, LINE_W, pat, t.cl) for p, pat in t.paint]
        J.stats['traced'] += 1
    return J
