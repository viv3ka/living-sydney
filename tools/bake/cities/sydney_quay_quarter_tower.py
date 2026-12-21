"""Quay Quarter Tower, 50 Bridge Street (3XN with BVN, 2014-22; World Building of the Year 2022): the office tower made by
keeping the core and most of the south half of the 1976 AMP Centre and building five stacked, turned glass blocks round it,
and its podium between Young and Phillip Streets, hand-built as painted pieces (cities/painted.py), one for each colour
and light.

What it is, from the outside. A glass tower about 45 m wide and 50 to 82 m deep, on the axis of Young and Phillip Streets
(6.3 degrees east of north). Its south face to Bridge Street and its west face to Young Street run straight and unbroken
from the lobby to the roof: they stand where the old tower's south half and core stand. The north half is five blocks of
six to sixteen storeys, each a slightly different plan: the north face of each block is turned, so the lower blocks face
north-west (their east ends reach further north, over the podium) and the upper ones north-east (their west ends reach
further north: the top block overhangs Young Street's side of the block below by about ten metres, toward the harbour).
Where a block reaches past the one above it there is a planted terrace behind a glass balustrade; where the one above
overhangs, a white soffit. The two lower blocks are also 4.4 m wider to the east. Every corner is rounded, the south-east one
broadly. The facade is the same everywhere: a band of dark glass a floor high, each window bay of four or five panes
framed by a white aluminium hood that is deep at one end and thin at the other, the frames of each floor laid half a bay
along from those of the floor below, like brickwork; so the tower reads from afar as a fine white lattice on dark glass and
close to as a scalloped skin. The top is a gable of fine louvres over the plant, its ridge running north-south near the
west face: the north and south faces end in a steep short rake to the west and a long low one to the east. A blue AMP
sign is on the top block's north face. Below, the lobby is a double-height glass hall on Bridge Street; the podium to the
north and along Young Street is three storeys of glass with a planted roof.

Sources
  OpenStreetMap (fetched 2026-12): way 312373859 "Quay Quarter Tower" (the tower at its base: SOUTH_W, SOUTH_E and the
    lower blocks in BLOCKS, which give the axis, the south and west faces and the lower blocks' east and north faces), way
    387782063 "Quay Quarter Tower Podium" (2 levels: PODIUM, the rest of the site round the tower to Alfred Street's AMP
    Building) and four building:parts traced from the architect's renders (1120046335-1120046338, heights 24 to 151 m,
    "estimated"), whose north faces turn from north-west to north-east up the tower as the blocks here do, and whose east
    face (25.1 m from the axis) is the upper blocks' here. The AMP Building, 33 Alfred Street (way 335687068), is a separate
    outline and is left to the regular bake.
  3XN's drawings as published by ArchDaily ("Quay Quarter Tower / 3XN", 2023): the longitudinal (south-north) and cross
    (looking south: east on the left) sections at 1:400 (scale bar read at 8.46 px a metre in the 2000 px copy), the 1:600
    ground floor plan, and the massing diagrams ("horizontal division", "manipulate massing", "floors", "stacked atrium").
    From the sections, scaled from Bridge Street (15.9 m AHD at the section): floors 3.78 m apart from the first office
    floor at RL 25.0 (LEVEL0); the blocks' joints at RL 51.5, 74.1, 100.6 and 138.4 (the planted terraces of the cross
    section at RL 74 and 134 and the changes in the north face's reach in the long section at RL 73.5, 99 and 142 fall on
    these floors); the lower blocks 45.6 m wide, the upper 41.1 m, all sharing the west face; the north face's reach at the
    long section's cut (near the middle of the width): 64 to 65 m from the south face for the two lower blocks, 62.5 for the
    third, 67 for the fourth and 70 to 77 for the top block; the eaves at RL 198.9 and the roof's ridge 217.0 m AHD, 7.5 m
    in from the west face, level from end to end (the long section draws it as one line at the top).
  CTBUH Skyscraper Center: 210.4 m architectural height, 52 storeys above ground, 3 below; Wikipedia: 216 m to the roof,
    "World Building of the Year 2022". 210.4 m above the lowest entrance (Young Street's north end, about 6.6 m AHD) is
    217.0 m AHD, the section's ridge; 216 m is the same top over Circular Quay. Dexus and 3XN: typical floors of about 2,000
    square metres (net), 49 storeys of offices. Arup: 65 % of the old floors and 98 % of the core kept.
  NSW 5 m elevation model (m AHD, identify at points, GROUND below): Bridge Street 13.6 at Young Street to 17.1 at Phillip
    Street; Young Street falls to 4.1 at the north end of the site, Phillip Street to 9.0.
  Photographs, matched by eye: on Wikimedia Commons "Quay Quarter Tower, Sydney, northwest view 20230223 1" (the joints as
    glass wedges, the lattice, the stepped frames under the rake), "... northeast view 20230224 1" (the east and north faces
    from the Botanic Garden; the roof rising to the west; the AMP sign near the north face's west end), "Quay Quarter Tower,
    Governor Phillip Tower, Sydney, 2023, 01" (from Circular Quay), "AUS Sydney, Central Business District, Young Street
    001" (the north-west corner and terraces), "Sydney Quay Quarter Tower seen from Pitt Street" (the west face, the top
    block's overhang, the scalloped edges), "Quay Quarter Tower - Circular Quay" (under construction, 2021); ArchDaily's
    aerials by Adam Moerk (from the north: the blocks' plans, soffits and terraces, the louvred roof and its terrace; from
    the south: the flat south face). Colours were sampled from them in sunlight: the glass 48 65 80, the frames 239 242 243,
    and the whole facade from a distance about 90 105 117.

What is measured and what is read off photographs
  From OpenStreetMap and the sections, to about a metre: the axis, the south and west faces, the lower blocks' outline, the
    floor levels, the joints, the widths, the north faces' reach at the section's cut, the roof's eaves and ridge.
  Read off the photographs and aerials, good to two or three metres: the turn of each block's north face (BLOCKS: the
    reach at its west and east ends, chosen so that its reach at the section's cut is the section's and its sense that of
    the OSM parts and the aerials), the corner radii, the frames' bay (about 10 m: five or six frames a floor across the
    north face) and their stagger (half a bay), the hoods' depth (about 0.7 m at the deep end), the AMP sign.
Simplified: each joint is a flat terrace or soffit where the real ones are shallow glass wedges running across the face; the
  frames are one hood and one jamb a bay (no sills, no mullions in the glass); the roof's triangular terrace and plant are
  under one louvred gable, and the gable's ridge is taken as level where the aerials suggest it may rise a little to the
  north-west; the podium is one glazed body with floor bands and a planted roof, and the low strips along Young and Bridge
  Streets a colonnade's canopy. The body under the facade carries the facade's colour as seen from afar (the frames and
  panes laid over it are dropped in the far tiles: bake/lod.py).
Uncertain: no published plan of the upper floors was found, so the turn of each block is a reading of sections, aerials and
  street photographs that do not wholly agree (the north-west view's rake falls to the west, the aerials' and the north-east
  view's to the east); the blocks' heights, widths and reach at the section's cut are measured, their ends are not.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect
from geo import fwd
from cities.painted import Paint, PAINT, LIT, DARK, GLASS
from cities.sydney_landmarks import wind_outward, UP

# ---- where it stands (OpenStreetMap, lon, lat). The model is built in the tower's own frame: u metres across it (east,
# 0 at the middle of the south face), v metres along it (north, 0 on the south face), z metres AHD; AXIS is the bearing of v.
SOUTH_W, SOUTH_E = (151.2112327, -33.8632323), (151.2115673, -33.8632594)   # way 312373859: the south face's ends
AXIS = 6.3                      # degrees east of north: the west and east faces of way 312373859 (6.2) and Young Street
# way 387782063, the podium round the tower, in the tower's frame (u, v), converted from its nodes
PODIUM = [(-16.0, 50.5), (29.5, 77.1), (31.2, 77.6), (31.4, 82.8), (26.5, 82.6), (25.0, 82.9), (23.9, 83.9), (23.5, 85.0),
          (23.6, 86.3), (24.2, 87.7), (25.5, 88.3), (31.6, 89.8), (31.9, 101.4), (17.3, 100.5), (16.5, 97.1), (16.2, 96.1),
          (15.5, 95.3), (14.7, 95.0), (13.6, 95.0), (12.8, 95.5), (12.4, 96.3), (11.8, 100.2), (-2.8, 99.0), (-3.6, 94.1),
          (-3.9, 93.0), (-4.6, 92.3), (-5.5, 92.2), (-6.3, 92.4), (-7.0, 93.2), (-9.4, 99.1), (-22.3, 97.9), (-21.6, 84.3),
          (-18.6, 78.2), (-18.4, 76.8), (-18.9, 75.5), (-21.2, 74.2), (-21.0, 57.6), (-17.3, 54.9), (-17.3, 51.7),
          (-20.9, 49.5), (-19.7, -4.7), (-18.9, -6.0), (-17.8, -6.8), (-16.3, -6.8), (15.0, -0.5), (15.6, 0.2),
          (-15.6, -0.2), (-16.0, 0.8)]
# ground, m AHD (NSW 5 m elevation model at (u, v)); a plane fitted to them gives the ground anywhere on the site
GROUND = [(-24, -6, 13.62), (0, -7, 15.63), (27, -4, 17.12), (-24, 20, 10.97), (-24, 50, 8.32), (-25, 80, 5.93),
          (-24, 100, 4.13), (33, 20, 15.96), (34, 50, 13.24), (35, 80, 10.61), (35, 100, 8.97), (5, 104, 7.80), (5, 60, 10.23)]
ZB = 3.0                        # the podium's walls go down to here, 1.1 m under the lowest ground (Young Street, north)

# ---- levels (the sections, sheet scale 1:400)
LEVEL0 = 25.0                   # the first office floor, over the lobby and the podium
FLOOR = 3.78                    # floor to floor
def fl(n): return LEVEL0 + n * FLOOR
EAVES = fl(46)                  # 198.9: the top block's last full floor; the gable over it
RIDGE, RIDGE_U = 217.0, -8.5   # the ridge, 7.5 m in from the west face (cross section)
WEST_EAVE = 205.0               # the gable's short steep rake comes down to here at the west face
WEST, SOUTH = -16.0, 0.0        # the west and south faces, shared by every block
# the five blocks: (first floor, floors, east face u, the north face's reach v at its west and east ends). The two lower
# blocks follow way 312373859 (east face at 29.5, north face from 50.5 to 77.1); the upper ones are the section's 41.1 m
# wide, their east face OSM's building:parts' (25.1)
BLOCKS = [(0, 7, 29.5, 50.5, 77.1),      # RL 25.0-51.5: faces north-west, its east end far out over the podium
          (7, 6, 29.5, 57.0, 70.0),      # RL 51.5-74.1
          (13, 7, 25.1, 66.0, 58.0),     # RL 74.1-100.6: the turn begins: faces north-north-east
          (20, 10, 25.1, 72.5, 62.0),    # RL 100.6-138.4
          (30, 16, 25.1, 82.0, 58.0)]    # RL 138.4-198.9 and the gable: faces north-east, ten metres over the one below
RADII = dict(sw=2.5, se=9.0, ne=3.5, nw=3.5)     # corner radii: the south-east one broad (OSM's curve), the rest tight
BAY = 10.2                      # the frames' bay along the face (photographs: five or six across the top block's north face)
HOOD = (0.68, 0.18)             # a hood's depth at its deep and thin ends
HOOD_H, JAMB = 0.66, 0.55             # the hood's height (over the slab) and the jamb's width (photographs: the white reads as wide as a jamb)
PODIUM_TOP = 20.3               # the podium's planted roof (long section)
SIGN = (0.2, 193.0, 197.4, 13.0)   # the AMP sign: its middle along the top block's north face from its west end (0 to 1), bottom, top, width

# ---- colours (matched to daylight photographs)
BODY = '#6a7884'                # the facade as seen from afar: dark glass and white frames together (90 105 117 to 106 111 115)
PANE = '#33424f'                # window glass (48 65 80)
FRAME = '#e8eaea'               # the white aluminium hoods and jambs (239 242 243)
SOFFIT = '#dfe2e2'
LOUVRE = '#c3c8cb'              # the roof's louvres
RIB = '#9aa1a6'
PLANT = '#5e7a3c'               # planting on the terraces and the podium's roof
PAVING = '#b9b4aa'
BALUSTRADE = '#a9bcc4'          # glass balustrades
LOBBY = '#2d3a44'               # the lobby's and podium's glass
PODIUM_BAND = '#d6d6d1'         # the podium's floor edges and parapet
COLUMN = '#e2e2de'
SIGN_BLUE = '#1f3d93'
SIGN_WHITE = '#f4f6f8'
RED = '#ff3a24'


def solid(m, V, F):
    V = np.asarray(V, 'f8'); F = np.asarray(F, 'i8'); m.add(V, wind_outward(V, F))


def strip(m, OL, OH, IL, IH, closed=False):
    """A closed band between an outer and an inner run of points, each given at its bottom (L) and top (H)."""
    k = len(OL); V = np.concatenate([OL, OH, IL, IH]); F = []
    o, oh, i_, ih = 0, k, 2 * k, 3 * k
    for a in range(k if closed else k - 1):
        b = (a + 1) % k
        for p, q in ((o, oh), (ih, i_), (oh, ih), (i_, o)):
            F += [(p + a, p + b, q + b), (p + a, q + b, q + a)]
    if not closed:
        for a in (0, k - 1): F += [(o + a, i_ + a, ih + a), (o + a, ih + a, oh + a)]
    solid(m, V, F)


def slab(m, poly, zlo, zhi):
    """A closed solid on a plan polygon from zlo(u, v) up to zhi(u, v) (functions, or numbers for flat faces)."""
    import mapbox_earcut as earcut
    polys = [poly] if isinstance(poly, Polygon) else [g for g in getattr(poly, 'geoms', []) if isinstance(g, Polygon)]
    for pg in polys:
        if pg.is_empty or pg.area < 0.05: continue
        r = np.asarray(pg.exterior.coords, 'f8')[:-1]; k = len(r)
        f0 = zlo if callable(zlo) else (lambda u, v, c=zlo: np.full(np.shape(u), float(c)))
        f1 = zhi if callable(zhi) else (lambda u, v, c=zhi: np.full(np.shape(u), float(c)))
        t = earcut.triangulate_float64(r, np.array([k], 'u4')).reshape(-1, 3); a = np.arange(k); j = (a + 1) % k
        V = np.concatenate([np.column_stack([r, f0(r[:, 0], r[:, 1])]), np.column_stack([r, f1(r[:, 0], r[:, 1])])])
        solid(m, V, np.concatenate([np.column_stack([a, j, k + j, a, k + j, k + a]).reshape(-1, 3), t, t + k]))


def revolve(m, cx, cy, prof, n=10):
    """A solid of revolution about the vertical through (cx, cy): prof is (radius, z) from the bottom up."""
    prof = list(prof)
    if prof[0][0] > 1e-6: prof.insert(0, (0.0, prof[0][1]))
    if prof[-1][0] > 1e-6: prof.append((0.0, prof[-1][1]))
    t = np.arange(n) * 2 * np.pi / n; c, s = np.cos(t), np.sin(t); V, rings = [], []
    for r, z in prof:
        k = len(V)
        if r < 1e-6: V.append((cx, cy, z)); rings.append([k] * n)
        else: V.extend(zip(cx + r * c, cy + r * s, np.full(n, z))); rings.append(list(range(k, k + n)))
    F = [f for a, b in zip(rings, rings[1:]) for i in range(n) for f in ((a[i], a[(i + 1) % n], b[(i + 1) % n]), (a[i], b[(i + 1) % n], b[i])) if len(set(f)) == 3]
    solid(m, V, F)


def ground_plane():
    G = np.array(GROUND); c, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(G)), G[:, 0], G[:, 1]]), G[:, 2], rcond=None)
    return lambda u, v: c[0] + c[1] * np.asarray(u) + c[2] * np.asarray(v)
ground = ground_plane()


def fillet(corners, radii, step=30.0):
    """An anticlockwise ring through `corners` with each corner rounded to its radius (arcs in steps of `step` degrees)."""
    P = np.asarray(corners, 'f8'); k = len(P); out = []
    for i in range(k):
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]; r = radii[i]
        e0, e1 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        turn = math.atan2(e0[0] * e1[1] - e0[1] * e1[0], e0 @ e1)          # left turn (convex corner) is positive
        if r < 0.05 or abs(turn) < 1e-3: out.append(b); continue
        tl = r * math.tan(abs(turn) / 2); p0 = b - e0 * tl; n0 = np.array([-e0[1], e0[0]]) * np.sign(turn)
        ctr = p0 + n0 * r; a0 = math.atan2(*(p0 - ctr)[::-1]); m = max(2, int(math.ceil(math.degrees(abs(turn)) / step)))
        for s in np.linspace(0, turn, m + 1): out.append(ctr + r * np.array([math.cos(a0 + s), math.sin(a0 + s)]))
    return np.array(out)


def block_ring(b):
    _, _, ue, vw, ve = b
    return fillet([(WEST, SOUTH), (ue, SOUTH), (ue, ve), (WEST, vw)], [RADII['sw'], RADII['se'], RADII['ne'], RADII['nw']])


def block_z(b): return fl(b[0]), (fl(b[0] + b[1]) if b is not BLOCKS[-1] else EAVES)


def roof_z(u, v):
    """The gable over the top block: from the west face up the short steep rake to the ridge, and down the long slope to
    the eaves on the east face."""
    u = np.asarray(u, 'f8'); ue = BLOCKS[-1][2]
    west = WEST_EAVE + (RIDGE - WEST_EAVE) * (u - WEST) / (RIDGE_U - WEST); east = RIDGE + (EAVES - RIDGE) * (u - RIDGE_U) / (ue - RIDGE_U)
    return np.where(u <= RIDGE_U, west, east)


class Path:
    """A closed anticlockwise ring walked by distance: points, outward normals and tangents at any run of distances."""
    def __init__(s, R):
        s.R = R; s.k = len(R); seg = np.roll(R, -1, 0) - R; s.len = np.linalg.norm(seg, axis=1); s.L = s.len.sum()
        s.cum = np.concatenate([[0], np.cumsum(s.len)]); s.t = seg / s.len[:, None]; s.n = np.column_stack([s.t[:, 1], -s.t[:, 0]])
        nv = s.n + np.roll(s.n, 1, 0); s.nv = nv / np.linalg.norm(nv, axis=1)[:, None]
        s.nv /= np.maximum((s.nv * s.n).sum(1), .6)[:, None]                 # mitred
    def run(s, a, b):
        """(points, normals) along the ring from distance a to b (b may pass the start), its corners included."""
        ds = [a] + [c + w for w in (0, s.L) for c in s.cum[:-1] if a < c + w < b] + [b]
        P, N = [], []
        for d in ds:
            dd = d % s.L; i = min(np.searchsorted(s.cum, dd, 'right') - 1, s.k - 1); f = (dd - s.cum[i]) / s.len[i]
            P.append(s.R[i] + (s.R[(i + 1) % s.k] - s.R[i]) * f)
            N.append(s.nv[i] if f < 1e-6 and d not in (a, b) else s.n[i])
        return np.array(P), np.array(N), np.array(ds)
    def at(s, d):
        dd = d % s.L; i = min(np.searchsorted(s.cum, dd, 'right') - 1, s.k - 1); f = (dd - s.cum[i]) / s.len[i]
        return s.R[i] + (s.R[(i + 1) % s.k] - s.R[i]) * f, s.n[i], s.t[i]


def facade(C, path, z0, nfloors, phase, top=None):
    """The lattice on one block: for each floor, bays of dark glass round the ring, each under a white hood deep at its start
    and thin at its end (two halves) with a jamb at its start; each floor's bays half a bay along from the last. top(u, v),
    if given, is a roof line no frame may pass."""
    nb = max(3, round(path.L / BAY)); L = path.L / nb
    for n in range(nfloors):
        f = z0 + n * FLOOR; zt = f + FLOOR
        start = (phase + (n % 2) * 0.5) * L
        for k in range(nb):
            a = start + k * L; b = a + L
            P, N, ds = path.run(a, b)
            if top is not None and (top(P[:, 0], P[:, 1]) < zt + 0.2).any(): continue
            def band(m, za, zb, d_out, d_in=-0.06):
                lo = lambda d: np.column_stack([P + N * d[:, None], np.full(len(P), za)])
                hi = lambda d: np.column_stack([P + N * d[:, None], np.full(len(P), zb)])
                strip(m, lo(d_out), hi(d_out), lo(np.full(len(P), d_in)), hi(np.full(len(P), d_in)))
            band(C['pane'], f + 0.04, zt - HOOD_H, np.full(len(P), 0.07))
            # the hood, in two halves (each shorter than the mid tiles keep): deep at the bay's start, thin at its end
            for lo_, hi_ in ((a, a + L / 2), (a + L / 2, b)):
                Ph, Nh, dh = path.run(lo_, hi_); dd = HOOD[0] + (HOOD[1] - HOOD[0]) * (dh - a) / L
                lo = lambda d, z: np.column_stack([Ph + Nh * d[:, None], np.full(len(Ph), z)])
                strip(C['frame'], lo(dd, zt - HOOD_H), lo(dd, zt), lo(np.full(len(Ph), -0.06), zt - HOOD_H), lo(np.full(len(Ph), -0.06), zt))
            p, nrm, tg = path.at(a)
            c = p + nrm * (HOOD[0] - 0.08) / 2
            C['frame'].beam(np.array([*c, f]), np.array([*c, zt - HOOD_H + 0.02]), np.array([*tg, 0.]), JAMB, HOOD[0] - 0.04)


def tower(C):
    rings = [block_ring(b) for b in BLOCKS]; polys = [Polygon(r) for r in rings]
    for i, (b, R) in enumerate(zip(BLOCKS, rings)):
        z0, z1 = block_z(b)
        slab(C['body'], polys[i], z0, z1)                                   # the facade's colour from afar, under the lattice
        last = i == len(BLOCKS) - 1
        facade(C, Path(R), z0, b[1] + (4 if last else 0), 0.17 * i, top=roof_z if last else None)
        if i:                                                               # the joint with the block below
            lower, upper = polys[i - 1], polys[i]
            slab(C['soffit'], upper.difference(lower), z0 - 0.45, z0 + 0.02)
            ter = lower.difference(upper)
            slab(C['paving'], ter, z0 - 0.02, z0 + 0.12)
            slab(C['plant'], ter.buffer(-1.6, join_style=2), z0 + 0.1, z0 + 0.75)
            edge = LineString(np.vstack([rings[i - 1], rings[i - 1][:1]])).difference(upper.buffer(0.6))   # the terrace's outer edges
            for g in getattr(edge, 'geoms', [edge]):
                if g.geom_type != 'LineString' or g.length < 1.0: continue
                q = np.asarray(g.coords)
                strip(C['balustrade'], np.column_stack([q, np.full(len(q), z0)]), np.column_stack([q, np.full(len(q), z0 + 1.15)]),
                      np.column_stack([q + 0.02, np.full(len(q), z0)]), np.column_stack([q + 0.02, np.full(len(q), z0 + 1.15)]))
    roof(C, polys[-1]); sign(C, rings[-1]); lobby(C, polys[0])


def roof(C, top):
    """The gable of louvres over the top block: a closed body up to the roof line (its gable ends glazed, under the frames
    the facade carries up into them), a louvred skin on it and ribs along the slopes."""
    for half in (top.intersection(rect(-60, -10, RIDGE_U, 120)), top.intersection(rect(RIDGE_U, -10, 60, 120))):
        slab(C['body'], half, EAVES, lambda u, v: roof_z(u, v))
        slab(C['louvre'], half.buffer(0.35, join_style=2).intersection(top.buffer(0.35, join_style=2)), lambda u, v: roof_z(u, v) - 0.05, lambda u, v: roof_z(u, v) + 0.3)
    x0, y0, x1, y1 = top.bounds
    for u in list(np.arange(x0 + 1.5, RIDGE_U - 0.5, 2.4)) + [RIDGE_U] + list(np.arange(RIDGE_U + 1.8, x1 - 0.5, 1.8)):
        seg = top.intersection(LineString([(u, y0 - 1), (u, y1 + 1)]))
        if seg.is_empty or seg.length < 2: continue
        (ua, va), (ub, vb) = np.asarray(seg.coords)[[0, -1]]; z = float(roof_z(u, 0)) + 0.42
        C['rib'].beam(np.array([ua, va, z]), np.array([ub, vb, z]), UP, 0.22, 0.25)
    for u, v in ((RIDGE_U, 1.5), (RIDGE_U, top.bounds[3] - 4)):              # aviation lights on the ridge
        revolve(C['red'], u, v, [(.22, RIDGE + .3), (.22, RIDGE + .8)], 6)


def sign(C, R):
    """The AMP sign on the top block's north face: a blue panel with white letters, lit (the letters as bars)."""
    path = Path(R); north = [i for i in range(path.k) if path.n[i][1] > 0.6 and path.len[i] > 20][0]
    a, b = R[north], R[(north + 1) % len(R)]; e = (b - a) / np.linalg.norm(b - a); n = path.n[north]
    c = b + (a - b) * SIGN[0]; s0, s1, w = SIGN[1], SIGN[2], SIGN[3]
    def panel(m, u0, u1, z0, z1, d0, d1):
        p0, p1 = c + e * u0, c + e * u1
        strip(m, np.array([[*(p0 + n * d1), z0], [*(p1 + n * d1), z0]]), np.array([[*(p0 + n * d1), z1], [*(p1 + n * d1), z1]]),
              np.array([[*(p0 + n * d0), z0], [*(p1 + n * d0), z0]]), np.array([[*(p0 + n * d0), z1], [*(p1 + n * d0), z1]]))
    panel(C['sign'], -w / 2, w / 2, s0, s1, 0.7, 0.95)
    for u0, u1, z0, z1 in ((-5.2, -4.6, .8, 3.6), (-3.2, -2.6, .8, 3.6), (-4.6, -3.2, 3.0, 3.6), (-4.6, -3.2, 1.9, 2.4),   # A
                           (-1.6, -1.0, .8, 3.6), (0.6, 1.2, .8, 3.6), (-1.0, 0.6, 3.0, 3.6), (-0.5, 0.1, 1.9, 3.0),    # M
                           (2.2, 2.8, .8, 3.6), (2.8, 4.4, 3.0, 3.6), (2.8, 4.4, 1.9, 2.4), (4.0, 4.6, 1.9, 3.6)):      # P
        panel(C['letters'], u0, u1, s0 + z0 * (s1 - s0) / 4.4, s0 + z1 * (s1 - s0) / 4.4, 0.9, 1.0)


def lobby(C, base):
    """The double-height lobby on Bridge Street under the first block: glass set back behind white columns."""
    z1 = LEVEL0; inner = base.buffer(-2.2, join_style=2)
    slab(C['lobby'], inner, lambda u, v: ground(u, v) - 2.0, z1)
    slab(C['soffit'], base.difference(base.buffer(-2.2, join_style=2)), z1 - 0.9, z1 + 0.02)
    for u in np.arange(-12.0, 26.0, 8.4):                                   # columns along the south face
        revolve(C['column'], u, 1.1, [(.55, float(ground(u, 1.1)) - 1.5), (.55, z1 - 0.9)], 10)
    for v in np.arange(8.0, 70.0, 8.4):                                     # and the east face, to Phillip Street
        ue = BLOCKS[0][2]; revolve(C['column'], ue - 1.1, v, [(.55, float(ground(ue, v)) - 1.5), (.55, z1 - 0.9)], 10)


def podium(C):
    """The podium round the tower (way 387782063): to the north three storeys of glass with white floor edges and a planted
    roof; along Young and Bridge Streets, where the tower comes down to the street, a colonnade's canopy."""
    site = Polygon(PODIUM).buffer(0)
    north = site.intersection(Polygon([(-40, 48), (40, 74), (40, 120), (-40, 120)]))
    strips = site.difference(north)
    slab(C['lobby'], north, ZB, PODIUM_TOP - 1.2)
    for z in (10.6, 15.4):                                                  # floor edges
        slab(C['band'], north.buffer(0.25, join_style=2), z, z + 0.7)
    slab(C['band'], north.buffer(0.25, join_style=2), PODIUM_TOP - 1.2, PODIUM_TOP + 0.9)   # the roof's edge and parapet
    slab(C['plant'], north.buffer(-2.5, join_style=2), PODIUM_TOP + 0.5, PODIUM_TOP + 1.2)
    rng = np.random.default_rng(7)                                          # trees on the roof garden
    garden = north.buffer(-4.0, join_style=2); x0, y0, x1, y1 = garden.bounds
    for _ in range(40):
        u, v = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not garden.contains(Polygon([(u - 1, v - 1), (u + 1, v - 1), (u + 1, v + 1), (u - 1, v + 1)])): continue
        h = rng.uniform(3.5, 6.0); r = rng.uniform(1.4, 2.4)
        revolve(C['tree'], u, v, [(r * .4, PODIUM_TOP + 1.1), (r, PODIUM_TOP + 1.1 + h * .45), (r * .5, PODIUM_TOP + 1.1 + h * .85), (0, PODIUM_TOP + 1.1 + h)], 7)
    for g in getattr(strips, 'geoms', [strips]):                            # the colonnade's canopy along the streets
        if g.area < 4: continue
        slab(C['band'], g, lambda u, v: ground(u, v) + 4.6, lambda u, v: ground(u, v) + 5.3)
        slab(C['lobby'], g.buffer(-1.5, join_style=2), lambda u, v: ground(u, v) - 1.5, lambda u, v: ground(u, v) + 4.62)


def quay_quarter_tower():
    p = Paint()
    C = dict(body=p(BODY, GLASS), pane=p(PANE, GLASS), frame=p(FRAME, DARK), soffit=p(SOFFIT), louvre=p(LOUVRE), rib=p(RIB),
             plant=p(PLANT), paving=p(PAVING), balustrade=p(BALUSTRADE), lobby=p(LOBBY, GLASS), band=p(PODIUM_BAND),
             column=p(COLUMN), sign=p(SIGN_BLUE, LIT), letters=p(SIGN_WHITE, LIT), tree=p(PLANT), red=p(RED, LIT))
    tower(C); podium(C)
    # from the tower's frame to the city's: origin at the middle of the south face, v along AXIS
    o = (np.array([float(c) for c in fwd(*SOUTH_W)]) + np.array([float(c) for c in fwd(*SOUTH_E)])) / 2
    b = math.radians(AXIS); A = np.array([math.sin(b), math.cos(b)]); U = np.array([A[1], -A[0]])
    M = np.array([[U[0], A[0], 0], [U[1], A[1], 0], [0, 0, 1.]]); off = np.array([*o, 0.])
    return [(n, k, V @ M.T + off, F, s, t, c) for n, k, V, F, s, t, c in p.models('Quay Quarter Tower')]
