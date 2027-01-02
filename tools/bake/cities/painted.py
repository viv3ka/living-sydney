"""Painted pieces for hand-built landmarks: shapes drawn on a wall, raised off it, and gathered by colour.

A landmark model's piece carries one style and one tint (cities/__init__.py). The tints 15 to 42 are paint: the piece
gives its own colour as a seventh item, (red, green, blue) from 0 to 255, which tools/bake/bake.py packs where a building's
style, chance and height go, and web/src/engine/buildings.ts draws flat: 15 is floodlit at night, 16 is lit itself, as bulbs
and neon are, and 17 stands in the dark. 18 is window glass: its own colour by day with the sky in it, and lamplight
behind most panes at night. 19 is clear glass, which is seen through: put something behind it to see, and make a pane a thin
closed box, since a room's glass drawn as one solid block has no far side of its own.
20 is white steel that coloured light washes at night: white by day, its own colour after dark; 21 is pale concrete under such a
light. 22 is rough-hewn stone: the light by day is broken across each face, as it is on stone left as it was split. It is for rock-faced and rubble walls. 27 is dressed
stone as the weather leaves it: a fine grain, faint bedding and grey stains, for frames, copings, quoins, porches and chimneys. Neither draws a joint: the stones are
modelled, each a solid. 23 stands under lamps of the building's own that burn by day too: it keeps its colour and they add warm light to it, fading above
them; pure white is such a lamp itself; and its one other exception, a red of 1 with a blue of 255, is a picture with its own relief, hung by
tools/bake/pictures.py: painting, lettering and low carving for a flat face, in place of triangles. 24 to 26 are brick, whose courses, joints and relief the app draws on walls in one flat plane, with no triangles: 24 is smooth brick of the ordinary size (240 by
86 mm with its joint), 25 the same size rock-faced, and 26 long thin brick (400 by 53 mm, in the bond of the Ryall building) in mixed colours. 28 and 29 are old brick, 230 by 85 mm, with pale joints: 28 in English bond, a course of stretchers
and a course of headers, and 29 three courses of stretchers to one of headers. 30 is split-faced block, 400 by 200 mm, and 31 new brick of the ordinary
size in mixed greys and browns with pale joints. 32 is glazed terracotta faience in panels 330 mm high, as on the Manchester Unity Building, whose level joints alone are drawn.
33 to 37 draw what would otherwise be thousands of small solids, on any flat face: 33 fine-jointed ashlar with 27's weathering, in courses 470 mm high; 34 tiles 330 mm square cut in facets; 35 a course
of dentils 180 mm apart (a plain band 100 to 150 mm high); 36 zinc with a standing seam every 600 mm, on slopes too; 37 flutes, for a shaft of ten sides or more; 38 rock-faced bluestone in courses 280 mm high with pale pointing; 39 smooth stone or render channelled in courses 344 mm high, a channel at 4.33 m; 40 a dentil course of a tooth every 250 mm; 41 sawn bluestone, 914 by 305 mm (3 feet by 1), in level courses from 0 m AHD, as on the National Gallery of Victoria. 42 is a rounded thing, such as a face: floodlit as 15 is, and lit as the curved surface its triangles stand for, so that they do not show; an edge sharper than 72 degrees stays an edge. Silhouettes and true shadows stay modelled. Give the colour the whole wall has from far off. Brick
and both stones stand in the dark at night. So a painted landmark is one piece for each colour and light, and `Paint` gathers them.

`Wall` is the frame such a thing is drawn in: u to the right of someone facing it, w up, d out toward them. `relief` raises
an outline off the wall as a closed solid whose front follows a surface d = front(u, w), cut along a grid so that every piece
laid on the same surface follows the same facets and none sinks into another. Everything here is wound outward by
construction, which the water's reflection needs (sydney_landmarks.wind_outward says why).
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from geo import fwd
from cities.sydney_landmarks import Mesh, UP

PAINT, LIT, DARK, GLASS, CLEAR, BEAM, WASH = 15, 16, 17, 18, 19, 20, 21
ROUGH, LAMPLIT, BRICK, ROCKBRICK, LONGBRICK, DRESSED = 22, 23, 24, 25, 26, 27
ENGLISHBRICK, GARDENBRICK, SPLITBLOCK, MIXEDBRICK, FAIENCE = 28, 29, 30, 31, 32
ASHLAR, FACETED, DENTILS, SEAMED, FLUTED, BLUESTONE, CHANNELLED, DENTILS250, SAWNSTONE = 33, 34, 35, 36, 37, 38, 39, 40, 41
SMOOTH = 42
SURFACE = (ROUGH, LAMPLIT, BRICK, ROCKBRICK, LONGBRICK, DRESSED, ENGLISHBRICK, GARDENBRICK, SPLITBLOCK, MIXEDBRICK, FAIENCE, ASHLAR, FACETED, DENTILS, SEAMED, FLUTED, BLUESTONE, CHANNELLED, DENTILS250, SAWNSTONE, SMOOTH)      # colours given as photographs show them, like PAINT and DARK


def rgb(h):
    """'#e63a2e' as (230, 58, 46)."""
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def linear(c, gain):
    """A colour as a photograph shows it, (red, green, blue) from 0 to 255, as the paint that looks like it in the app. The app takes
    paint as linear light, so a photograph's own numbers come out washed out. gain makes up for the sun and sky being dimmer
    than a camera's exposure: about 1.4, or less for a pale building, whose lightest colour must stay below white."""
    return tuple(min(255, round(255 * gain * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4))) for v in (x / 255 for x in c))


class Paint:
    """Meshes by colour: paint('#fff') is the mesh for white, floodlit at night; paint('#fff', LIT) the one for white that is
    lit itself, paint('#fff', DARK) for white left in the dark, paint('#27313b', GLASS) for a window,
    paint('#3a78f0', BEAM) for white steel lit blue at night, paint(..., WASH) for a pale concrete wall."""
    def __init__(s, seen=None):
        """seen: the colours are given as photographs show them, and this is `linear`'s gain. Lamps, coloured light and window glass are left as given."""
        s.m, s.seen = {}, seen
    def __call__(s, colour, light=PAINT):
        c, light = rgb(colour) if isinstance(colour, str) else tuple(colour), LIT if light is True else light or PAINT
        return s.m.setdefault((linear(c, s.seen) if s.seen and light in (PAINT, DARK, *SURFACE) else c, light), Mesh())
    def models(s, name, kind='Landmark'):
        """The gathered pieces as MODELS entries. Any kind but 'Building' keeps a piece's form at every level of detail and
        leaves its lowest corners where they are (bake.py sinks a building's base into the ground)."""
        return [(name, kind, *m.arrays(), 'structure', tint, c) for (c, tint), m in s.m.items() if m.n]


def ellipse(u, w, a, b, n=28, t0=0.0, t1=360.0):
    """An ellipse about (u, w) with half axes a and b, or the sector of it from t0 to t1 degrees (anticlockwise from +u)."""
    full = t1 - t0 >= 360; t = np.radians(np.linspace(t0, t1, n, endpoint=not full)); p = np.column_stack([u + a * np.cos(t), w + b * np.sin(t)])
    return Polygon(p if full else np.vstack([p, [u, w]]))


class Wall:
    """A frame standing at (lon, lat) on ground z0 and facing `bearing` (degrees east of north): P(u, w, d) is the point u
    metres to the right of someone facing the wall, w above z0 and d out of the wall toward them."""
    def __init__(s, lon, lat, bearing, z0=0.0):
        x, n = fwd(lon, lat); t = math.radians(bearing); s.O = np.array([float(x), float(n), float(z0)])
        s.N = np.array([math.sin(t), math.cos(t), 0.]); s.U = np.array([-s.N[1], s.N[0], 0.])          # U x UP = N
    @classmethod
    def between(cls, a, b, z0=0.0):
        """The wall midway between two (lon, lat) points, facing someone who has a on their left and b on their right;
        `half` is half the distance between them."""
        (xa, na), (xb, nb) = (tuple(float(v) for v in fwd(*q)) for q in (a, b)); s = cls.__new__(cls)
        s.O = np.array([(xa + xb) / 2, (na + nb) / 2, float(z0)]); s.half = math.hypot(xb - xa, nb - na) / 2
        s.U = np.array([xb - xa, nb - na, 0.]) / (2 * s.half); s.N = np.array([s.U[1], -s.U[0], 0.]); return s
    def P(s, u, w, d): u, w, d = (np.asarray(x, 'f8')[..., None] for x in np.broadcast_arrays(u, w, d)); return s.O + s.U * u + UP * w + s.N * d
    def moved(s, u=0.0, w=0.0, d=0.0, turn=0.0):
        """A wall whose origin is this one's P(u, w, d), turned `turn` degrees clockwise seen from above."""
        o = Wall.__new__(Wall); o.O = s.P(u, w, d); t = math.radians(turn); c, k = math.cos(t), math.sin(t)
        o.N = s.N * c + s.U * -k; o.U = np.array([-o.N[1], o.N[0], 0.]); return o
    def box(s, m, u0, u1, w0, w1, d0, d1):
        """A closed box between two corners."""
        c = s.P([u0, u1, u1, u0, u0, u1, u1, u0], [w0, w0, w1, w1, w0, w0, w1, w1], [d1, d1, d1, d1, d0, d0, d0, d0])
        m.add(c, [0, 1, 2, 0, 2, 3, 5, 4, 7, 5, 7, 6, 1, 5, 6, 1, 6, 2, 4, 0, 3, 4, 3, 7, 3, 2, 6, 3, 6, 7, 4, 5, 1, 4, 1, 0])
    def prism(s, m, ring, w0, w1, taper=1.0, about=None):
        """A closed solid on a ring drawn on the ground in (u, d), from w0 up to w1, where the ring is scaled by `taper`
        about `about` (its centroid if not given): a tower's stage, a pyramid (taper 0), a dome's slice."""
        r = np.asarray(Polygon(ring).exterior.coords if not isinstance(ring, Polygon) else ring.exterior.coords, 'f8')[:-1]
        if Polygon(r).exterior.is_ccw: r = r[::-1]                 # (u, d) is left-handed seen from above: clockwise there is anticlockwise on the map
        c = np.asarray(about if about is not None else r.mean(0), 'f8'); k = len(r); top = c + (r - c) * taper
        lo, hi = s.P(r[:, 0], w0, r[:, 1]), s.P(top[:, 0], w1, top[:, 1]); a = np.arange(k); j = (a + 1) % k
        import mapbox_earcut as earcut
        t = earcut.triangulate_float64(r, np.array([k], 'u4')).reshape(-1, 3)
        e = r[t]; flip = ((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) > 0
        t = np.where(flip[:, None], t[:, ::-1], t)                 # now every triangle looks up
        if taper < 1e-6:
            m.add(np.vstack([lo, s.P(c[0], w1, c[1])]), np.concatenate([np.column_stack([a, j, np.full(k, k)]), t[:, ::-1]]))
        else:
            m.add(np.vstack([lo, hi]), np.concatenate([np.column_stack([a, j, k + j, a, k + j, k + a]).reshape(-1, 3), t[:, ::-1], t + k]))
    def relief(s, m, poly, front, back, g=None, mirror=False):
        """A closed solid whose outline is `poly`, drawn in (u, w): its front at depth front(u, w), its back at back(u, w),
        both functions of arrays or plain numbers. Given g, the outline is cut along a grid of g metres, so the front bends
        where the surface does and two reliefs on one surface share their facets; a flat one needs none. mirror: the outline
        is the same either side of u = 0, and so are its facets, which a face's two halves should be."""
        import mapbox_earcut as earcut
        F = front if callable(front) else (lambda u, w, k=front: np.full(np.shape(u), float(k)))
        B = back if callable(back) else (lambda u, w, k=back: np.full(np.shape(u), float(k)))
        pts, tri = {}, []
        def idx(p): return pts.setdefault((round(float(p[0]), 4), round(float(p[1]), 4)), len(pts))
        if mirror: poly = poly.intersection(rect(0, -1e4, 1e4, 1e4))
        for part in getattr(poly, 'geoms', [poly]):
            if part.is_empty or part.geom_type != 'Polygon': continue
            x0, y0, x1, y1 = part.bounds
            cells = [part] if not g else [part.intersection(rect(i * g, j * g, (i + 1) * g, (j + 1) * g)) for i in range(math.floor(x0 / g), math.ceil(x1 / g)) for j in range(math.floor(y0 / g), math.ceil(y1 / g))]
            for q in (q for cell in cells for q in getattr(cell, 'geoms', [cell])):
                if q.geom_type != 'Polygon' or q.area < 1e-5: continue
                rings = [np.asarray(q.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in q.interiors]
                v = np.concatenate(rings); ids = [idx(p) for p in v]
                for a, b, c in earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3):
                    a, b, c = ids[a], ids[b], ids[c]
                    if len({a, b, c}) == 3: tri.append((a, b, c))
        if not tri: return
        if mirror: at = list(pts); tri += [tuple(idx((-at[i][0], at[i][1])) for i in t3) for t3 in list(tri)]
        p = np.array(list(pts)); t = np.array(tri); e = p[t]
        ar = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])
        t = t[np.abs(ar) > 1e-7]; ar = ar[np.abs(ar) > 1e-7]; t = np.where((ar < 0)[:, None], t[:, ::-1], t)   # anticlockwise seen from the front
        n = len(p); edges = {}
        for a, b, c in t:
            for x, y in ((a, b), (b, c), (c, a)): edges[(x, y)] = edges.get((x, y), 0) + 1
        rim = np.array([(x, y) for (x, y) in edges if (y, x) not in edges]).reshape(-1, 2)                  # the outline's own edges, inside to their left
        walls = np.column_stack([rim[:, 0], rim[:, 0] + n, rim[:, 1] + n, rim[:, 0], rim[:, 1] + n, rim[:, 1]]).reshape(-1, 3)
        u, w = p[:, 0], p[:, 1]
        m.add(np.vstack([s.P(u, w, F(u, w)), s.P(u, w, B(u, w))]), np.concatenate([t, t[:, ::-1] + n, walls]))
