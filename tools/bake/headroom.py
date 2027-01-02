"""Buildings kept clear of the bridge decks over them.

Most buildings have no recorded height, and the bake guesses one from the footprint (default_height). A guess knows nothing of a
freeway ramp 5 m over the building, so Totaline's roof, under the Kings Way on-ramp in Southbank, came up through the road. Here a
guess is lowered to fit under the deck. Where a deck covers only an edge of the footprint, whose outline and the deck's width are
both a little out, or is too low to have a building under it, the footprint gives way instead. A recorded height is not touched.
"""
import numpy as np, shapely
from shapely import STRtree

GAP = 0.3       # metres left between a roof and the deck over it, and between a trimmed wall and the deck beside it
LEAST = 2.6     # metres: the lowest a building is made to fit
EDGE = 0.08     # the share of a footprint under a deck, or less, that is trimmed off it
KEPT = 0.3      # the share of a footprint that trimming must leave: with less, the map means something else, and the building stays
TOUCH = 1.0     # square metres under a deck that count for nothing


class Headroom:
    """decks: [(points along the way (m, 2), the way's heights there, the slab's width, whether a railway's)]; skirt: metres from
    the way's height down to the slab's underside; by_platform(g): whether a railway's deck by footprint g is to be let be."""
    def __init__(s, decks, skirt, by_platform=lambda g: False):
        s.decks = [(shapely.LineString(p), np.asarray(z, float), w, rail) for p, z, w, rail in decks if len(p) > 1]; s.skirt, s.by_platform = skirt, by_platform
        s.slabs = [d[0].buffer(d[2] / 2, cap_style='flat') for d in s.decks]; s.tree = STRtree(s.slabs)

    def over(s, g):
        """The decks over footprint g: (slab, area shared, the underside's lowest height there)."""
        out = []; near = None
        for j in np.sort(s.tree.query(g, predicate='intersects')):
            line, z, w, rail = s.decks[j]; q = shapely.intersection(g, s.slabs[j])
            if q.area < TOUCH: continue
            if rail:
                if near is None: near = s.by_platform(g)
                if near: continue
            d = shapely.line_locate_point(line, shapely.points(shapely.get_coordinates(shapely.segmentize(q, 4))))
            at = np.r_[0, np.cumsum(np.hypot(*np.diff(shapely.get_coordinates(line), axis=0).T))]; lo, hi = d.min(), d.max()
            out.append((s.slabs[j], q.area, float(min(np.interp([lo, hi], at, z).min(), z[(at > lo) & (at < hi)].min(initial=np.inf))) - s.skirt))
        return out

    def fit(s, g, z0, h):
        """The height and the pieces of footprint g, which stands at z0 and was to be h high, that keep clear of every deck."""
        g = g if g.is_valid else g.buffer(0); hit = [o for o in s.over(g) if z0 + h > o[2] - GAP]
        if not hit: return h, [g]
        trim = [o[0] for o in hit if o[1] <= EDGE * g.area or o[2] - GAP - z0 < LEAST]; under = [o[2] - GAP - z0 for o in hit if not any(o[0] is t for t in trim)]
        shape = g
        if trim:
            shape = shapely.difference(g, shapely.union_all(trim).buffer(GAP)).buffer(-.4, join_style='mitre').buffer(.4, join_style='mitre')
            if shape.area < KEPT * g.area: return h, [g]
        return min([h, *under]), [p for p in shapely.get_parts(shape) if p.geom_type == 'Polygon' and p.area >= 8]
