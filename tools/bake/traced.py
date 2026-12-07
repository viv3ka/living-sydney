"""Traced junctions: where someone has drawn a junction as it is on the ground, the bake draws that in place of its own guess.

junctions.py works a junction out from OpenStreetMap's centrelines: widths from lane counts, kerb returns from a table of radii,
each arm leaving the node the way the centreline does. A trace is the junction measured instead: its sealed surface from kerb
to kerb, its raised islands and its painted lines, drawn over an open photograph and kept as GeoJSON in OpenStreetMap's own
tags (tools/bake/traces/<city>/*.geojson):

- a Polygon tagged area:highway=<the biggest road's class> is the carriageway, kerb to kerb;
- a Polygon tagged area:highway=traffic_island is a raised island on it;
- a LineString tagged road_marking=solid or dashed is a painted line;
- anything else (a bollard, say) is kept in the file and not yet drawn.

Inside a traced carriageway the bake's own junction surface, kerb returns, stop lines and footpath casing give way. The road
that runs on through the junction keeps its ribbon there, for its centre line and its cars, without its edge lines, which the
trace paints where they are. Every other carriageway is cut back to the traced kerb: a side street's centreline is where
OpenStreetMap's mapper put the turning path, not where the kerbs are.

Pure, like junctions.py: bake.py hands in the junctions and the roads, in its metres.
"""
import glob, json, os
import numpy as np
import shapely
from shapely.geometry import shape, Point
import junctions

CLASS = {'motorway': 0, 'trunk': 1, 'primary': 2, 'secondary': 3, 'tertiary': 4, 'residential': 5, 'unclassified': 5, 'living_street': 5, 'service': 6}
PATTERN = {'solid': junctions.SOLID, 'dashed': junctions.GIVE_WAY}
MARGIN = 3.0     # the bake's own footpath casing stops this far short of a traced kerb
LINE_W = 0.25    # a painted lane line, as wide as the tiles can store one


class Trace:
    """One junction as traced: its carriageway (a polygon, islands and all), the class of road whose surface it takes, its
    islands, and its painted lines as (points, pattern)."""
    __slots__ = ('name', 'surface', 'cl', 'islands', 'paint')


def read(doc, fwd):
    """A GeoJSON FeatureCollection -> Trace, or None if it holds no carriageway. fwd(lon, lat) -> the bake's (x, y)."""
    local = lambda g: shapely.transform(g, lambda c: np.column_stack(fwd(c[:, 0], c[:, 1])))
    t = Trace(); t.name = doc.get('name', ''); t.islands, t.paint, surf, t.cl = [], [], [], 6
    for f in doc.get('features', []):
        p, g = f.get('properties') or {}, local(shape(f['geometry']))
        kind = p.get('area:highway')
        if g.geom_type == 'Polygon' and kind == 'traffic_island': t.islands.append(g)
        elif g.geom_type == 'Polygon' and kind in CLASS: surf.append(g); t.cl = min(t.cl, CLASS[kind])
        elif g.geom_type == 'LineString' and p.get('road_marking') in PATTERN: t.paint.append((shapely.get_coordinates(g)[:, :2], PATTERN[p['road_marking']]))
    if not surf: return None
    t.surface = shapely.union_all(surf)
    return t


def load(folder, fwd):
    """Every trace in a folder, by file name."""
    out = []
    for f in sorted(glob.glob(os.path.join(folder, '*.geojson'))):
        with open(f, encoding='utf-8') as h: t = read(json.load(h), fwd)
        if t is not None: out.append(t)
    return out


def _inside(line, area):
    """The stretches of a line inside an area, as (from, to) in metres along it."""
    out = []
    for part in shapely.get_parts(shapely.intersection(line, area)):
        if part.geom_type != 'LineString' or part.length < 0.05: continue
        c = shapely.get_coordinates(part); a, b = (float(shapely.line_locate_point(line, shapely.points(q))) for q in (c[0], c[-1]))
        out.append((min(a, b), max(a, b)))
    return out


def apply(J, roads, traces, skip=()):
    """Put each trace in place of what junctions.build made there. roads: the same list build had; skip: the indices of roads
    that pass over (bridges), which a trace on the ground does not touch."""
    for t in traces:
        S = t.surface; near = S.buffer(MARGIN)
        # the road that carries on through the junctions inside keeps its ribbon: its centre line and its cars
        through = set()
        for j in J.list:
            if j.kind == 'priority' and S.contains(Point(j.p)):
                for n in j.through: through.update(seg[0] for seg in j.arms[n].segs)
        # what the bake made of this ground gives way
        polys = []
        for g, cl in J.polys:
            if g.intersects(near): g = g.difference(near)
            polys += [(q, cl) for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > 1.0]
        J.polys = polys
        J.paint = [p for p in J.paint if not S.contains(Point((p[0][0] + p[0][-1]) / 2))]
        for k, r in enumerate(roads):
            if k in skip or r.cl > 6 or not r.g.intersects(S): continue
            for a, b in _inside(r.g, S):
                if k in through: J.edge[k].append((a, b, junctions.EDGE_LEFT | junctions.EDGE_RIGHT))
                else: J.cut[k].append((a, b))
            if k in J.cut: J.cut[k] = junctions.merged(J.cut[k])
        # and the trace goes down: its surface, its islands over the roads, its lines
        J.polys.append((S, t.cl)); J.traced.append(near)
        J.islands += t.islands
        J.paint += [(p, LINE_W, pat, t.cl) for p, pat in t.paint]
        J.stats['traced'] += 1
    return J
