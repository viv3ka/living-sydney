"""Buildings mapped under the ground. OpenStreetMap draws a station's concourse beneath a park, a covered reservoir or a car
park under a square as a building tagged location=underground, and osm_extract.py keeps their outlines as the layer
'underground'. Nothing of one stands above the ground, so the bake raises none: raised, Wynyard station's concourse was a slab
over Wynyard Park, the park's trees through its roof.

Overture's footprint of such a building is OpenStreetMap's outline, drawn perhaps some months apart, so it is known by the
ground the two share: more than SHARE of the ground they cover between them. In Sydney each of the fourteen shares all of it.
A building that stands over an underground one shares less and is kept: Norton Plaza three fifths with the car park under it,
the Concourse a tenth with Chatswood's library. Needs numpy and shapely (the bake's Python)."""
import numpy as np, shapely
from shapely import STRtree

SHARE = 0.8


def match(feet, outlines):
    """The pairs (i, j) of footprints and outlines that are one shape: arrays of their places in the two lists."""
    if not len(feet) or not len(outlines): return np.zeros(0, int), np.zeros(0, int)
    feet, outlines = np.asarray(feet, dtype=object), np.asarray(outlines, dtype=object); a, b = STRtree(outlines).query(feet)
    if not len(a): return a, b
    ga, gb = shapely.make_valid(feet[a]), shapely.make_valid(outlines[b]); both = shapely.area(shapely.intersection(ga, gb))
    ok = both > SHARE * (shapely.area(ga) + shapely.area(gb) - both); return a[ok], b[ok]


def below(feet, under):
    """Which of the footprints `feet` are one of the outlines `under`: a boolean for each footprint."""
    out = np.zeros(len(feet), bool); out[match(feet, under)[0]] = True
    return out
