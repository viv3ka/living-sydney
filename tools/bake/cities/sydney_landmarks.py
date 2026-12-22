"""Hand-built models of the Sydney landmarks that no open 3D source covers: the Opera House, the Harbour Bridge and the
entrance to Luna Park.

cities/sydney.py hands them to the bake as MODELS. Each is (name, kind, vertices, faces, style, tint), vertices in the local
frame (x east, n north, z metres above mean sea level): the tuples i3s_split.py makes from an official city model, plus a
fixed style and tint. So the bake treats a landmark like an official mesh: it hides the footprints beneath it, carries its
name for picking and keeps its form at every level of detail. Tints are read by web/src/engine/buildings.ts.

Shapes follow published dimensions. Plan positions come from the NSW orthophoto and OpenStreetMap; profiles were fitted to
photographs taken side-on. The bridge's pylons are taken from Bradfield's drawing of them. Luna Park's sources, and which of
its figures are published and which are read off photographs, are with its section below.
"""
import math
import numpy as np
from geo import fwd

TINT = dict(shell=10, podium=11, foyer=12, steel=13, granite=14)
UP = np.array([0., 0., 1.])


def unit(v): v = np.asarray(v, 'f8'); return v / np.linalg.norm(v, axis=-1, keepdims=True)


class Mesh:
    def __init__(s): s.v, s.f, s.n = [], [], 0
    def add(s, v, f):
        v = np.asarray(v, 'f8').reshape(-1, 3); s.v.append(v); s.f.append(np.asarray(f, 'i8').reshape(-1, 3) + s.n); s.n += len(v)
    def beam(s, a, b, side, w, d):
        """A box from a to b, w wide along `side` and d deep across both."""
        a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); e = unit(b - a); q = unit(np.cross(e, side)); p = np.cross(q, e)
        c = [a + p * x * w / 2 + q * y * d / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; c += [x + (b - a) for x in c]
        s.add(c, [0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7, 0, 3, 2, 0, 2, 1, 4, 5, 6, 4, 6, 7])
    def loft(s, lo, hi, closed=True):
        """The band of quads between two rings (or open strips) of 3D points with the same count."""
        lo, hi = np.asarray(lo, 'f8'), np.asarray(hi, 'f8'); k = len(lo); a = np.arange(k if closed else k - 1); j = (a + 1) % k
        s.add(np.concatenate([lo, hi]), np.column_stack([a, j, k + j, a, k + j, k + a]))
    def prism(s, ring, z0, z1, top=True):
        """Walls of a closed horizontal ring from z0 to z1, with a flat roof."""
        r = np.asarray(ring, 'f8'); k = len(r); s.loft(np.column_stack([r, np.full(k, z0)]), np.column_stack([r, np.full(k, z1)]))
        if top: s.cap(np.column_stack([r, np.full(k, z1)]))
    def cap(s, pts):
        pts = np.asarray(pts, 'f8'); s.face(pts[:, :2], lambda i: pts[i])
    def face(s, poly, to3d):
        """A flat polygon drawn in its own plane's (u, v) and placed by to3d, which takes the index of each point."""
        import mapbox_earcut as earcut
        p = np.asarray(poly, 'f8'); t = earcut.triangulate_float64(p, np.array([len(p)], 'u4')).reshape(-1, 3); s.add([to3d(i) for i in range(len(p))], t)
    def arrays(s): return np.concatenate(s.v), np.concatenate(s.f).astype('i4')
    def outward(s): v, f = s.arrays(); return v, wind_outward(v, f)


def wind_outward(v, f):
    """Faces wound so their fronts face out. The water's reflection drops back faces (web/src/engine/buildings.ts), so a mesh
    wound inward shows its inside there. Each face is turned to agree with its neighbours across every edge only two faces
    share, then each piece so joined is turned over if it encloses negative volume: an open sheet such as a shell faces away
    from its hollow side."""
    from collections import defaultdict, deque
    w = np.unique(np.round(v, 3), axis=0, return_inverse=True)[1].ravel()[f]       # corners welded by position
    edges = defaultdict(list)
    for i, tri in enumerate(w):
        for p, q in zip(tri, np.roll(tri, -1)):
            if p != q: edges[(min(p, q), max(p, q))].append((i, p < q))
    nbr = defaultdict(list)
    for fs in edges.values():
        if len(fs) == 2: (i, di), (j, dj) = fs; nbr[i].append((j, di == dj)); nbr[j].append((i, di == dj))
    flip, piece = np.zeros(len(f), bool), np.full(len(f), -1); k = 0
    for s0 in range(len(f)):
        if piece[s0] >= 0: continue
        piece[s0] = k; todo = deque([s0])
        while todo:
            i = todo.popleft()
            for j, same in nbr[i]:
                if piece[j] < 0: piece[j] = k; flip[j] = flip[i] ^ same; todo.append(j)
        k += 1
    f = np.where(flip[:, None], f[:, ::-1], f)
    for c in range(k):
        s = piece == c; t = v[f[s]]; a, b, d = (t - t.reshape(-1, 3).mean(0)).transpose(1, 0, 2)
        if np.einsum('ij,ij->', a, np.cross(b, d)) < 0: f[s] = f[s][:, ::-1]
    return f.astype('i4')


def frame(lon, lat, bearing):
    """Origin in the local frame, an along unit vector at `bearing` degrees east of north, and the unit vector to its right."""
    x, n = fwd(lon, lat); t = math.radians(bearing); a = np.array([math.sin(t), math.cos(t), 0.]); return np.array([float(x), float(n), 0.]), a, np.array([a[1], -a[0], 0.])


# ------------------------------------------------------------------ Sydney Opera House
# Every shell is cut from a sphere of 75.2 m radius (Utzon and Arup's spherical solution). A shell is a mirrored pair of
# spherical triangles meeting at a ridge: each half runs from the pedestal P on the podium, up its ridge to the tip T, down
# the edge of the mouth to a foot F and back along the podium. Given P, T, F and the radius, the sphere is fixed; the mouth
# is glazed. Positions are metres from the anchor along the hall axis; heights are above mean sea level.
SPHERE = 75.2
OPERA = (151.2153, -33.8568)       # anchor of the measurements (lon, lat)
PODIUM_Z = 15.0
# hall: ridge junction (east, north of the anchor), axis bearing, shells as
# (facing, pedestal along, tip along, tip height, foot along, foot half-width), along measured from the junction, and the
# height of the side shells' apex, which close the gap between the first two shells' feet (None for none)
HALLS = {
    'Concert Hall': ((-31.25, -32.5), 2.0, [(-1, 9, -36, 38.9, -27, 15), (1, -10, 39.3, 67, 18, 25), (1, 6, 57.7, 53.8, 42, 28.5), (1, 26, 82.5, 45.5, 62, 28)], 33.0),
    'Joan Sutherland Theatre': ((10.75, -34.25), 24.2, [(-1, 7, -28.9, 35.7, -21, 13), (1, -8, 32, 61.8, 15, 21), (1, 5, 47, 49, 34, 24), (1, 21, 68, 41.5, 51, 24)], 30.0),
    'Bennelong': ((-57.5, -79.5), 11.1, [(1, -3, 21.5, 29, 8, 15), (-1, 3, -22.5, 29, -8, 15)], None),
}
# the raised podium (OpenStreetMap's outline of the building) and the Monumental Steps cut into its south side
PODIUM = [(-81, -106), (-75, -81), (-72, -69), (-69, -56), (-63, -33), (-59, -16), (-56, -3), (-57, 3), (-59, 13), (-56, 24), (-54, 31), (-60, 32),
          (-58, 41), (-55, 51), (-44, 53), (-32, 55), (-19, 54), (-9, 52), (-1, 49), (1, 38), (2, 30), (-2, 29), (0, 15), (5, 14), (20, 34),
          (27, 33), (34, 32), (44, 27), (51, 22), (55, 19), (48, -10), (38, -23), (24, -83), (20, -98), (9, -103), (3, -125), (-37, -116)]
STEPS = ((-47, 14), -70, -97, 4.5)     # east extent, top edge north, bottom edge north, bottom height

def sphere_through(P, T, F, R, out):
    """Centre of the sphere of radius R through P, T, F, on the side away from `out`."""
    a, b = T - P, F - P; n = np.cross(a, b); nn = np.dot(n, n)
    cc = P + (np.cross(n, a) * np.dot(b, b) + np.cross(b, n) * np.dot(a, a)) / (2 * nn)   # circumcentre
    h = math.sqrt(max(R * R - np.dot(cc - P, cc - P), 0.0)); n = n / math.sqrt(nn)
    return cc - n * h * (1 if np.dot(n, out) > 0 else -1)


def arc(C, A, B, m, k):
    """k+1 points along the small circle where the plane with normal m through A and B cuts the sphere about C, from A to B."""
    m = unit(m); Q = C - m * np.dot(C - A, m); a, b = A - Q, B - Q; r = np.linalg.norm(a)
    c = b - a * np.dot(a, b) / (r * r); c = c / (np.linalg.norm(c) + 1e-12) * r; th = math.atan2(np.dot(b, c) / r, np.dot(b, a) / r)
    phi = np.linspace(0, th, k + 1)[:, None]; return Q + a * np.cos(phi) + c * np.sin(phi)


def slerp(C, A, B, s):
    a, b = A - C, B - C; R = np.linalg.norm(a); w = math.acos(np.clip(np.dot(a, b) / (R * np.linalg.norm(b)), -1, 1)); s = np.asarray(s)[:, None]
    if w < 1e-9: return np.broadcast_to(A, (len(s), 3)).copy()
    return C + (a * np.sin((1 - s) * w) + b * np.sin(s * w)) / math.sin(w)


def half_shell(T, F, R=SPHERE, ns=18, nt=18, rim=1.4):
    """One half of a shell in shell coordinates (u toward the mouth, v away from the ridge, w up; pedestal at the origin).
    Returns the surface grid, the mouth edge and the sphere centre."""
    P = np.zeros(3); T, F = np.asarray(T, 'f8'), np.asarray(F, 'f8'); F2 = F * [1, -1, 1]
    C = sphere_through(P, T, F, R, np.array([-0.3, 1.0, 1.0]))
    s = np.linspace(0, 1, ns + 1); t = np.linspace(0, 1, nt + 1)
    ridge, bottom, mouth = arc(C, P, T, [0, 1, 0], ns), arc(C, P, F, [0, 0, 1], ns), arc(C, T, F, np.cross(F - T, F2 - T), nt)
    G = np.stack([slerp(C, P, M, s) for M in mouth], 1)                                   # ribs fanning out from the pedestal [s, t]
    G = G + (1 - t)[None, :, None] * (ridge[:, None] - G[:, :1]) + t[None, :, None] * (bottom[:, None] - G[:, -1:])
    G = C + R * unit(G - C)                                                                 # back onto the sphere; the edges are exact
    return G, mouth, C


def shell_pair(T, F, rim=1.4):
    """Both halves of a shell, its rim and its glazed mouth, as (surface mesh, glass mesh) in shell coordinates."""
    G, mouth, C = half_shell(T, F); ns1, nt1 = G.shape[0], G.shape[1]; sh, gl = Mesh(), Mesh()
    idx = np.arange(ns1 * nt1).reshape(ns1, nt1); q = []
    for i in range(ns1 - 1):
        for j in range(nt1 - 1):
            a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            q += [[a, b, c]] if i == 0 else [[a, b, c], [a, c, d]]
    inner = mouth - unit(mouth - C) * rim; k = len(mouth); rr = np.arange(k - 1)
    rim_f = np.column_stack([rr, rr + 1, k + rr + 1, rr, k + rr + 1, k + rr]).reshape(-1, 3)
    for sgn in (1, -1):
        m = np.array([1, sgn, 1]); f = np.array(q); f = f if sgn > 0 else f[:, ::-1]
        sh.add(G.reshape(-1, 3) * m, f); sh.add(np.concatenate([mouth, inner]) * m, rim_f)
    ring = np.concatenate([mouth, (mouth * [1, -1, 1])[::-1][1:-1]]); ctr = ring.mean(0)       # mouth edge out and back, a pointed arch
    ctr[0] -= min(4.0, 0.15 * abs(ctr[0]))                                                  # the glazing sits a little back from the rim
    fan = np.array([[0, 1 + i, 1 + (i + 1) % len(ring)] for i in range(len(ring))]); gp = np.concatenate([[ctr], ring])
    if np.cross(gp[fan[:, 1]] - gp[fan[:, 0]], gp[fan[:, 2]] - gp[fan[:, 0]]).sum(0)[0] < 0: fan = fan[:, ::-1]   # glass faces out of the mouth
    gl.add(gp, fan)
    return sh, gl


def side_shell(apex, B, Cc, R=SPHERE, n=14):
    """The side shell filling the waist between a hall's main and louvre shells: a spherical triangle from a point on the ridge
    line down to two feet on the podium, its base an exact arc and its other edges great circles, in shell coordinates."""
    apex, B, Cc = (np.asarray(p, 'f8') for p in (apex, B, Cc)); K = sphere_through(apex, B, Cc, R, np.array([0.0, 1.0, 0.6]))
    base = arc(K, B, Cc, [0, 0, 1], n); s = np.linspace(0, 1, n + 1)
    G = np.stack([slerp(K, apex, M, s) for M in base], 1); idx = np.arange(G.shape[0] * G.shape[1]).reshape(G.shape[:2]); q = []
    for i in range(n):
        for j in range(n):
            a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]
            q += [[a, b, c]] if i == 0 else [[a, b, c], [a, c, d]]
    m = Mesh(); f = np.array(q)
    for sgn in (1, -1): m.add(G.reshape(-1, 3) * [1, sgn, 1], f if sgn > 0 else f[:, ::-1])
    return m


def place(mesh, origin, u, v):
    V, Fc = mesh.arrays()
    if np.cross(u, v) @ UP < 0: Fc = Fc[:, ::-1]                                        # a mirroring frame keeps the winding
    return origin + V[:, :1] * u + V[:, 1:2] * v + V[:, 2:3] * UP, Fc


def opera_house():
    from shapely.geometry import Polygon, box
    A, _, _ = frame(*OPERA, 0.0); shells, glass, base = Mesh(), Mesh(), Mesh()
    for hall, ((je, jn), bearing, specs, apex) in HALLS.items():
        _, ax, lat = frame(*OPERA, bearing); J = A + [je, jn, PODIUM_Z]
        for facing, ped, tip, h, foot, half in specs:
            sh, gl = shell_pair([(tip - ped) * facing, 0, h - PODIUM_Z], [(foot - ped) * facing, half, 0])
            for src, dst in ((sh, shells), (gl, glass)): dst.add(*place(src, J + ax * ped, ax * facing, lat * facing))
        if apex:
            (_, _, _, _, f0, h0), (_, _, _, _, f1, h1) = specs[0], specs[1]
            shells.add(*place(side_shell([-3.0, 0, apex - PODIUM_Z], [f1, h1, 0], [f0, h0, 0]), J, ax, lat))
    (e0, e1), n0, n1, zb = STEPS
    top = Polygon(PODIUM).difference(box(e0, -999, 999, n0))                       # the steps and the forecourt east of them are lower
    for g in getattr(top, 'geoms', [top]): base.prism([A[:2] + p for p in np.asarray(g.exterior.coords)[:-1]], -3.0, PODIUM_Z)
    c = [A + [e0, n0, PODIUM_Z], A + [e1, n0, PODIUM_Z], A + [e1, n1, zb], A + [e0, n1, zb]]
    base.add(c + [p - [0, 0, PODIUM_Z + 3 if k < 2 else zb + 3] for k, p in enumerate(c)], [0, 1, 2, 0, 2, 3, 0, 4, 5, 0, 5, 1, 1, 5, 6, 1, 6, 2, 2, 6, 7, 2, 7, 3, 3, 7, 4, 3, 4, 0])
    nm = 'Sydney Opera House'
    return [(nm, 'Building', *shells.outward(), 'structure', TINT['shell']), (nm, 'Building', *glass.arrays(), 'structure', TINT['foyer']),
            (nm, 'Building', *base.outward(), 'structure', TINT['podium'])]


# ------------------------------------------------------------------ Sydney Harbour Bridge
# Two-hinged steel arch, 503 m between the bearing pins, hinges 8.4 m and summit 134 m above mean sea level, trusses 57 m deep
# at the ends and 60' (18.3 m) at the crown, 28 panels, the two trusses 30 m apart. The bake draws the deck's roads and rails
# from OpenStreetMap at the height DECKS in cities/sydney.py gives, so only the steel under them is modelled here, at the same
# height. The approach spans beyond the pylons are not modelled.
# The chords follow Dorman Long's elevation "Sydney Harbour Bridge during construction, 1930" (scale 1:396), traced along their
# centrelines and scaled by the 503 m between the pins (0.45 m a pixel on the copy used); s is metres from the crown, h = 251.5.
#   bottom chord, the arch proper: one parabola through the pins, z = 115.7 - 107.3 (s/h)^2. It fits the tracing to 0.3 m rms.
#     A parabola measured off a photograph, y = 118 - 0.00188 (x - 251.5)^2 from a pin, puts the crown 10 m higher (126 m
#     above the sea); its baseline is the waterline rather than the pins and its scale is 0.81 m a pixel, and the drawing, the
#     summit and the crown's depth all agree on 115.7, so the drawing is used.
#   top chord: a flatter parabola over the middle, z = 134 - 75.8 (s/h)^2, which would end 75.8 m down at the pins. Over the
#     last 62 m at each end it turns into a reverse curve, concave up, rising to the end post's head 57 m above the pin; at the
#     join the two share height and slope (91.0 m, 1 in 2.2), and at the end post the chord climbs 1 in 2.7. It fits to 0.3
#     m rms, against 0.9 m for the best single parabola; the one drawn before stood 4.5 m high 50 m in from each pin. The later
#     general elevation (D. A. Henderson, top of arch 134 m) shows the same flare but is not to scale vertically, so it only
#     confirms the shape.
# The half-arch diagram of member areas "as in tender" and "as approved" is drawn near enough to scale to check this: with its
# 1.2% vertical stretch taken out, its 15 panel points sit within 0.3 m rms of both chords. It also shows a light strut (23 sq
# in approved) in each end's first three panels, from the end post 47.8 m up to the bottom chord's third panel point.
TOP_FALL, TOP_FLARE = 75.8, 62.0                    # the top chord's middle parabola's fall to the pins; each reverse curve's length
END_STRUT = 47.8                                    # where the end panels' strut meets the end post
SOCKET = 0.6                                        # the bottom chord and end post stop this far from the pin, their socket sitting
                                                    # on the bearing's knuckle (0.52 m in radius) rather than round it (F938)
# The bridge's line: the centres of the south and north pylon pairs as OpenStreetMap outlines them, (151.20930, -33.854548) and
# (151.21212, -33.850035), moved 4.2 m to the west. The deck the bake draws from the map lies that far west of the pylons'
# outlines: its six-lane roadway, 17.4 m wide and central on the real bridge, is centred 4.5 m west of their line, and the
# eastern footway and the two tracks put it 3.9 and 4.5 m west; NSW Spatial Services' road and rail centre lines agree with
# the map's to under a metre. On the pylons' own line the hangers came down at the roadway's edge and through the inner
# track's bed, where they should stand between the two tracks.
BRIDGE_S, BRIDGE_N = (151.20926, -33.85453), (151.21208, -33.850017)
SPAN, HINGE, SUMMIT, DEPTH_END, DEPTH_MID, PANELS, TRUSS_GAP, DECK = 503.0, 8.4, 134.0, 57.0, 18.3, 28, 30.0, 53.0
# The pylons follow Dorman Long's plan F938, the south pylon's side elevation (revised 1926), read off the scan at 5.12 px a
# foot, reduced levels in feet above mean sea level turned to metres; its level lines fit that scale to 3 px from the datum to
# the parapet. Across the bridge, where F938 shows nothing, they follow Dorman Long's harbour elevation of a pylon (1930, read
# at 4.89 px a foot) and, where that drawing is too coarse, Bradfield's pylon sheet (University of Sydney Library,
# digital.library.sydney.edu.au/nodes/view/15445). Each pylon is a pair of granite towers 66'10" either side of the axis, their
# centres 100' behind the bearing pins, rising from one abutment whose sides run up unbroken into the towers' outer faces.
# Side-on (F938) the abutment is not symmetric: its landward face is near upright with a terrace at RL 117'6", and its
# harbour face batters out about 1 in 4 from RL 157'4" to a plinth at 40'6", under which an inclined skewback, square to the
# arch's thrust, takes the bearing: a bedplate, a cast shoe fanning up from it and a knuckle round the pin. End-on (harbour
# elevation) its top is cut down between the towers to RL 143', and the road crosses that gap on steel girders; on the
# harbour face, under each tower's inner half, a buttress stands out from RL 138'8" and runs down into the face. At deck
# level each tower is open both ways: the railway and footway pass through an arch along the bridge, and a narrower arch
# crosses it. Above the arches the shaft rises to a cornice at RL 243'9", then steps in four times to a parapet with a low
# hipped capping at RL 291'8". Not read: the shaft's change of batter at about RL 214' (too slight to measure), the
# balconies and lamps over the cross arches, the rock-faced panels, the buttresses' stepped tops, and the north pylon, taken
# as the south one's mirror. Not modelled: the plinth steps and low walls at the abutment's outer corners, shown only in the
# harbour elevation.
FT = 0.3048
TOWER = 20.37                                       # each tower's centre from the axis
BLOCK = (47.96, 43.6, 12.0, 55.5, 0.0214)           # abutment: top, the top between the towers and its half width, across at the
                                                    # top and batter per side across; across, its faces run on up as the towers'
                                                    # outer faces (Bradfield; the harbour elevation agrees within a metre)
PROFILE = [(-62, -20), (-62, 40), (-59, 40), (-59, 48), (-57.5, 48), (-57, 113), (-58.3, 113), (-58.3, 117.5), (-48.3, 117.5),
           (-45.6, 157.35), (53.1, 157.35), (73.8, 50), (75.8, 40.5), (79, 40.5)]
                                                    # the abutment side-on (F938), feet harbourward of the tower centres and RL,
                                                    # from the landward foot over the top and down the harbour face to the skewback
BUTTRESS = ((12.1, 19.3), [(50, 138.7), (66.1, 138.7), (68, 81), (50, 81)])
                                                    # a buttress on the harbour face under each tower's inner half: from and to
                                                    # metres off the axis (harbour elevation), and side-on in feet as PROFILE (F938:
                                                    # 8' proud at its top, battered 1 in 30 down into the face)
SKEW = ((-6.40, -0.29), (-0.30, -5.81))             # the skewback's incline, metres harbourward of and above the pin (F938)
PIN = (0.184, 4.2, 0.1, 0.52, 3.2)                  # the bearing pin's radius and length, 14 1/2" by 13'8" (Engineers Australia,
                                                    # "Fabricating and Transporting the Bearings"), and how far its end and nut stand
                                                    # out of the knuckle; the knuckle's radius (F938) and the shoe's width. In
                                                    # photographs of a bearing the knuckle's ends stand about 0.5 m proud of the shoe's
                                                    # side plates and the pin's end shows a third of the knuckle's diameter, which
                                                    # agrees with F938's circle; the knuckle is as wide as the pin is long
SHOE = [(-5.38, -0.80), (-4.39, -0.49), (-3.20, -0.85), (-0.50, -0.10), (0.35, -0.40), (-0.22, -1.07), (-0.67, -2.85),
        (-0.89, -3.23), (-0.55, -4.04), (-0.45, -5.25)]
                                                    # the cast shoe side-on, metres from the pin (F938): a fan from the pin down to
                                                    # its base on the bedplate, 13'9" from the pin, its upper edge curled at the top
BEDPLATE = [(-5.64, -0.56), (-0.15, -5.53), (-0.36, -5.76), (-5.84, -0.79)]   # the bedplate between it and the skewback
SHAFT = (47.96, 74.30, (25.8, 14.8), (24.4, 13.7))  # each tower's shaft: bottom, top, (along, across) at each
FLOOR, CHAMBER = 52.2, 64.5                         # rail level through the towers; the flat ceiling where the two arches cross
PORTAL, CROSS = (4.0, 64.3), (3.05, 62.7)           # half width and crown of the arch along the bridge (Bradfield; the harbour
                                                    # elevation has 3.75 and 63.9) and of the one across it (F938: 20' clear,
                                                    # sprung from RL 195'10")
CAP = [(74.30, 75.23, (24.7, 14.0), (24.7, 14.0)),  # cornice; (bottom, top, (along, across) at each): heights and along F938,
       (75.23, 77.90, (21.6, 12.2), (21.4, 12.2)),  # across the harbour elevation
       (77.90, 85.04, (21.4, 10.6), (20.5, 10.6)),
       (85.04, 86.87, (20.1, 9.4), (19.4, 9.4)),
       (86.87, 88.39, (15.5, 9.4), (15.5, 9.4)),    # parapet
       (88.39, 88.90, (15.5, 9.4), (11.9, 5.0))]    # its hipped capping


def clip(poly, z, above):
    """The part of a closed polygon of (u, height) points above, or below, height z."""
    out = []
    for p, q in zip(poly, np.roll(poly, -1, 0)):
        ip, iq = (p[1] >= z) == above, (q[1] >= z) == above
        if ip: out.append(p)
        if ip != iq: out.append(p + (z - p[1]) / (q[1] - p[1]) * (q - p))
    return np.array(out)


def arch_line(hw, crown, n=10):
    """An arch of half width hw over an opening, as (across, height) points from its right springing to its left."""
    sp = crown - hw; th = np.linspace(0, np.pi, n + 1); return np.column_stack([hw * np.cos(th), sp + hw * np.sin(th)])


def tower(m, P):
    """One pylon tower into mesh m. P(a, b, z) places a point a along the bridge and b across it from the tower's centre."""
    z0, z1, (a0, b0), (a1, b1) = SHAFT
    ha = lambda z: (a0 + (a1 - a0) * (z - z0) / (z1 - z0)) / 2; hb = lambda z: (b0 + (b1 - b0) * (z - z0) / (z1 - z0)) / 2
    # two faces each way, battered: a band below the rail and, above it, a face notched by its arch. One table serves both
    # directions: `out` is the face's half width at a height, `w` its other half width, `hw, crown` its arch, `pt` the placing
    ways = [(ha, hb, PORTAL, lambda o, u, z: P(o, u, z), CROSS[0]),       # faces across the bridge: the portal
            (hb, ha, CROSS, lambda o, u, z: P(u, o, z), PORTAL[0])]       # faces along it: the cross arch
    for out, w, (hw, crown), pt, inner in ways:
        line = arch_line(hw, crown)
        for g in (-1, 1):
            band = [(-w(z0), z0), (w(z0), z0), (w(FLOOR), FLOOR), (-w(FLOOR), FLOOR)]
            m.face(band, lambda i: pt(g * out(band[i][1]), *band[i]))
            notch = [(-w(FLOOR), FLOOR), (-hw, FLOOR), *line[::-1], (hw, FLOOR), (w(FLOOR), FLOOR), (w(z1), z1), (-w(z1), z1)]
            m.face(notch, lambda i: pt(g * out(notch[i][1]), *notch[i]))
            # the arch's soffit, jambs and floor, from the face back to the chamber where the two arches cross
            ring = [*line, (-hw, FLOOR), (hw, FLOOR)]
            m.loft([pt(g * inner, u, z) for u, z in ring], [pt(g * out(z), u, z) for u, z in ring])
            # the spandrels over this arch's mouth into the chamber
            sp = [(hw, crown - hw), (hw, CHAMBER), (-hw, CHAMBER), (-hw, crown - hw), *line[-2:0:-1]]
            m.face(sp, lambda i: pt(g * inner, *sp[i]))
    ch = [(-CROSS[0], -PORTAL[0]), (CROSS[0], -PORTAL[0]), (CROSS[0], PORTAL[0]), (-CROSS[0], PORTAL[0])]
    for z in (FLOOR, CHAMBER): m.face(ch, lambda i: P(*ch[i], z))
    # the cornice and the stepped cap, closed underneath where they overhang the shaft
    rect = lambda a, b, z: [P(-a / 2, -b / 2, z), P(a / 2, -b / 2, z), P(a / 2, b / 2, z), P(-a / 2, b / 2, z)]
    for i, (za, zb, (la, wa), (lb, wb)) in enumerate(CAP):
        lo, hi = rect(la, wa, za), rect(lb, wb, zb); m.loft(lo, hi); m.cap(hi)
        if i == 0: m.cap(lo)


def bridge_frame():
    xs, ns = fwd(*BRIDGE_S); xn, nn = fwd(*BRIDGE_N); a = np.array([xn - xs, nn - ns, 0.]); L = float(np.linalg.norm(a)); a /= L
    return np.array([(xs + xn) / 2, (ns + nn) / 2, 0.]), a, np.array([a[1], -a[0], 0.]), L


def chords(s):
    """Heights of the top and bottom chords' centrelines s metres along the bridge from the crown."""
    half = SPAN / 2; s = np.abs(np.asarray(s, 'f8')); d = half - s                      # d: back from the nearer pin
    bot = (SUMMIT - DEPTH_MID) - (SUMMIT - DEPTH_MID - HINGE) * (s / half) ** 2
    a = TOP_FALL / half ** 2; sj = half - TOP_FLARE; zj = SUMMIT - a * sj ** 2; g = 2 * a * sj     # the join: height, slope
    ze = HINGE + DEPTH_END; c = (g * TOP_FLARE - (zj - ze)) / TOP_FLARE ** 2; m0 = g - 2 * c * TOP_FLARE  # reverse curve
    return np.where(s <= sj, SUMMIT - a * s ** 2, ze + m0 * d + c * d ** 2), bot


def harbour_bridge():
    O, ax, lat, L = bridge_frame(); arch, stone = Mesh(), Mesh()
    def at(s, t, z): return O + ax * s + lat * t + UP * z
    half = SPAN / 2; s = np.linspace(-half, half, PANELS + 1); top, bot = chords(s)
    foot = bot.copy(); foot[[0, -1]] += SOCKET                                                          # the end posts' feet, off the pin
    for t in (-TRUSS_GAP / 2, TRUSS_GAP / 2):
        for i in range(PANELS):
            a, b = at(s[i], t, bot[i]), at(s[i + 1], t, bot[i + 1]); cut = unit(b - a) * SOCKET
            arch.beam(a + cut * (i == 0), b - cut * (i == PANELS - 1), lat, 3.4, 3.6)                       # bottom chord, the arch proper
            arch.beam(at(s[i], t, top[i]), at(s[i + 1], t, top[i + 1]), lat, 2.6, 2.4)                 # top chord
            o, n_ = (i, i + 1) if s[i] < 0 else (i + 1, i)                                              # diagonals fall toward the crown,
            arch.beam(at(s[o], t, top[o]), at(s[n_], t, bot[n_]), lat, 1.4, 1.1)                       # top chord outboard to bottom inboard
        for e in (-1, 1): arch.beam(at(e * half, t, END_STRUT), at(e * s[-4], t, bot[-4]), lat, 0.8, 0.8)    # end panels' strut
        for i in range(PANELS + 1):
            arch.beam(at(s[i], t, foot[i]), at(s[i], t, top[i]), lat, 1.6, 1.3)                        # verticals
            if bot[i] > DECK + 3: arch.beam(at(s[i], t, DECK - 1), at(s[i], t, bot[i]), lat, 0.7, 0.7)  # hangers
    for i in range(PANELS + 1):                                                                         # wind bracing between the trusses
        for z in (top, foot + (foot - bot)):                                                            # at the ends, clear of the knuckles
            arch.beam(at(s[i], -TRUSS_GAP / 2, z[i]), at(s[i], TRUSS_GAP / 2, z[i]), ax, 1.0, 1.2)
            if i < PANELS: arch.beam(at(s[i], -TRUSS_GAP / 2, z[i]), at(s[i + 1], TRUSS_GAP / 2, z[i + 1]), UP, 0.8, 0.6)
    # deck steel between the pylons: a cross girder at every panel point and an edge girder each side
    inner = L / 2 - PROFILE[10][0] * FT; d =np.concatenate([[-inner], s[np.abs(s) < inner - 4], [inner]])
    for x in d: arch.beam(at(x, -24.5, DECK - 3), at(x, 24.5, DECK - 3), ax, 1.2, 4.0)
    for t in (-24.5, 24.5): arch.beam(at(-inner, t, DECK - 2.6), at(inner, t, DECK - 2.6), UP, 0.6, 4.6)
    # the pylons: the abutment's side profile run across the bridge between its battered faces, whole below the cut between
    # the towers and in two pieces above it; the buttresses; the bearing shoes on the skewbacks; the road's girders over the
    # cut; two towers
    zt, zn, hn, wa, bw = BLOCK; w = lambda z: wa / 2 + bw * (zt - z); pin = L / 2 - half              # pin: harbourward of the towers
    prof = np.array([*np.array(PROFILE) * FT, *(np.array(SKEW) + [pin, HINGE]), (pin + SKEW[1][0], PROFILE[0][1] * FT)])
    for e in (-1, 1):
        c0 = L / 2 * e; A = lambda a, t, z: at(c0 - e * a, t, z)                                       # a: harbourward of the towers
        def slab(piece, t0, t1, m=stone):
            ends = [[A(a, f(z), z) for a, z in piece] for f in (t0, t1)]; m.loft(*ends)
            for k in (0, 1): m.face(piece, lambda i: ends[k][i])
        slab(clip(prof, zn, False), lambda z: -w(z), w)
        for g in (-1, 1): slab(clip(prof, zn, True), lambda z: g * hn, lambda z: g * w(z))
        for g in (-1, 1): slab(np.array(BUTTRESS[1]) * FT, lambda z: g * BUTTRESS[0][0], lambda z: g * BUTTRESS[0][1])
        # each truss's bearing: the bedplate on the skewback, the shoe on it, the knuckle round the pin and the pin through it
        rp, lp, ep, rk, ws = PIN; ring = lambda r: np.column_stack([r * np.cos(th), r * np.sin(th)]); th = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        for t in (-TRUSS_GAP / 2, TRUSS_GAP / 2):
            for piece, wd in ((BEDPLATE, ws + 0.4), (SHOE, ws), (ring(rk), lp), (ring(rp), lp + 2 * ep)):
                slab(np.array(piece) + [pin, HINGE], lambda z: t - wd / 2, lambda z: t + wd / 2, arch)
        a0, a1 = PROFILE[9][0] * FT, PROFILE[10][0] * FT
        for a in np.linspace(a0 + 1, a1 - 1, 7): arch.beam(A(a, -hn - 0.4, DECK - 3), A(a, hn + 0.4, DECK - 3), ax, 1.2, 4.0)
        for t in (-hn - 0.4, hn + 0.4): arch.beam(A(a0, t, DECK - 3), A(a1, t, DECK - 3), lat, 0.6, 4.0)
        for s_ in (-1, 1): tower(stone, lambda a, b, z: at(c0 + a, s_ * TOWER + b, z))
    nm = 'Sydney Harbour Bridge'
    return [(nm, 'Bridge', *arch.outward(), 'structure', TINT['steel']), (nm, 'Bridge', *stone.outward(), 'structure', TINT['granite'])]


# ------------------------------------------------------------------ Luna Park
# The entrance at Milsons Point as rebuilt in 1995: the face between its two towers, the sunburst and the lettering over it,
# and the Ferris wheel behind. Painted pieces, one for each colour (cities/painted.py). Measures are metres in the face's own
# frame: u to the right of someone looking at it, w above the boardwalk, d out toward them from the line through the towers.
#
# Measured or published:
#   place and facing  OpenStreetMap's outlines of the two towers (ways 1224972851 and 1224972852, each 3.9 m by 4.2 m, their
#                     centres 13.2 m apart) and its node for the face (6880300931, direction 175): the face looks along
#                     175 degrees, almost due south. NSW's orthophoto shows the same two squares, 4.7 m across at the plinth.
#   towers            26 m: the park's Conservation Management Plan (GML Heritage, 2019, p. 111: "The 26m-high towers are
#                     exact replicas of the original 1935 Art Deco design", "pinnacles based on the Chrysler Building"). The
#                     State Heritage Register (SHR 01811) says 36 m, which photographs rule out: seen square on from the
#                     harbour the spires stand twice the towers' spacing high, where 36 m would be 2.7 times.
#   face              about 9 m wide, filling the gap between the towers (long given as 30 ft across), and "over 8m high" by
#                     its maker, Natureworks; fibreglass on foam, finished January 1995, its expression Arthur Barton's (SHR).
#   wheel             35 m to the top (Wikipedia, Parkz; the park's own page says 40 m) with 24 cars; it stands in the
#                     enclosure OpenStreetMap maps (way 581526818), and shows as a full circle from the south-east.
# Read off photographs, scaled by the towers' spacing, good to about half a metre: every level of a tower (plinth, striped
# shaft, frieze, cornice, the niche stage and four shells of the spire), the sunburst's arch, the lettering, the wheel's axle
# and rim, and where the eyes, brows, nose, lip and teeth sit. The photographs are on Wikimedia Commons: "Luna Park from
# ferry" (2013), "Luna Park 2 (30728113756)" (2016), "Syd2007 Luna Park entrance 1" (2007), "1811 - Luna Park Precinct -
# Entrance face and towers" (the register's own) and, for the lights, "Luna Park entrance Sydney" (2005) and "Luna Park Sydney
# entrance at night" (2018). Colours are matched to them by eye. The face's swell, the nose and the cheeks are a likeness.
LUNA_TOWERS = ((151.2105315, -33.849066), (151.210674, -33.8490555))   # centres of the west and east towers' outlines (lon, lat)
LUNA_GROUND = 3.8                                                       # the boardwalk, in NSW's 5 m elevation model
FACE_W, FACE_TOP, FACE_MID = 9.0, 11.2, 6.0      # the face fills the gap between the towers; its brow springs from FACE_MID
FACE_DEPTH, FACE_BACK = 2.4, 0.6                 # how far the face swells out of the panel behind it, and where that panel stands
LUNA_TOWER = 4.2                                 # a tower's shaft, square
LUNA_STAGES = (3.2, 13.0, 15.2, 15.8, 17.0)      # tops of the plinth, the striped shaft, the frieze, the cornice and its crown of spikes
# the spire: the stage with the niche and the four shells above it, each (springing, crown, half width); then the needle's tip
LUNA_SHELLS, LUNA_TIP = [(15.8, 20.2, 1.95), (19.4, 22.0, 1.85), (21.7, 23.8, 1.43), (23.6, 25.1, 1.11), (25.0, 26.0, .76)], 28.4
LUNA_ARCH = (13.6, 15.3)                         # the sunburst's arch: its springing on the towers and its crown
LUNA_LETTERS = {'L': [[(0, 1), (0, 0), (.72, 0)]], 'U': [[(0, 1), (0, .22), (.2, 0), (.6, 0), (.8, .22), (.8, 1)]], 'N': [[(0, 0), (0, 1), (.8, 0), (.8, 1)]],
                'A': [[(0, 0), (.4, 1), (.8, 0)], [(.17, .36), (.63, .36)]], 'P': [[(0, 0), (0, 1), (.58, 1), (.8, .84), (.8, .6), (.58, .44), (0, .44)]],
                'R': [[(0, 0), (0, 1), (.58, 1), (.8, .84), (.8, .6), (.58, .44), (0, .44)], [(.36, .44), (.8, 0)]], 'K': [[(0, 0), (0, 1)], [(.8, 1), (0, .4)], [(.3, .62), (.8, 0)]]}
# the wheel: the centre of its enclosure (lon, lat), the bearing its plane runs along, its axle and rim above the boardwalk, its cars
LUNA_WHEEL, WHEEL_AXLE, WHEEL_RIM, WHEEL_CARS = (151.210087, -33.848650, 45.0), 20.5, 14.2, 24
LUNA_PAINT = dict(cream='#f0dba0', navy='#25407f', teal='#2f8f9a', orange='#dc6a30', bulb='#ffb648', coral='#e0707c', aqua='#9ad6cc', red='#cf2a25', glass='#fff6dc',
                  white='#ecebe3', ochre='#d9a441', gold='#efc75a', sun='#e98a2a', window='#3466b4', skin='#f1b89e', blush='#e2707e', lip='#c9201c', tooth='#f6f2e4',
                  dark='#241a1d', brow='#261a17', shade='#b39aa4', iris='#2a6cbc', pupil='#101014', nostril='#7a3a33', letter='#e2382f', back='#3a4254',
                  yellow='#f0c22e', green='#3f9a4e', blue='#2f64b8')


def luna_face(u, w):
    """How far the face stands out of its panel at (u, w): a half cylinder up to the eyes and a dome above, with the nose
    and the cheeks raised on it."""
    u, w = np.asarray(u, 'f8'), np.asarray(w, 'f8'); bump = lambda cu, cw, a, b, h: h * np.sqrt(np.clip(1 - ((u - cu) / a) ** 2 - ((w - cw) / b) ** 2, 0, 1))
    head = FACE_DEPTH * np.sqrt(np.clip(1 - (u / (FACE_W / 2 + .05)) ** 2 - (np.maximum(w - FACE_MID, 0) / (FACE_TOP - FACE_MID + .05)) ** 2, 0, 1))
    return FACE_BACK + head + bump(0, 5.45, .95, 1.0, .95) + bump(0, 6.5, .5, 1.7, .5) + bump(-2.7, 4.95, 1.35, 1.2, .32) + bump(2.7, 4.95, 1.35, 1.2, .32)


def luna_park():
    from shapely.geometry import Polygon, LineString, box
    from shapely import union_all
    from cities.painted import Paint, Wall, ellipse, DARK
    W = Wall.between(*LUNA_TOWERS, LUNA_GROUND); p = Paint(); C = lambda k, light=None: p(LUNA_PAINT[k], light)
    sq = lambda h, c=(0, 0): [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)]
    arch = lambda u, w, a, h, n=7: Polygon([(u - a, w), (u + a, w)] + [(u + a * math.cos(t), w + h - a + a * math.sin(t)) for t in np.linspace(0, np.pi, n)])
    # ---- the towers, alike on all four faces
    h = LUNA_TOWER / 2; PLINTH, SHAFT, FRIEZE, CORNICE, CROWN = LUNA_STAGES
    for side in (-1, 1):
        T = W.moved(u=side * W.half)
        T.prism(C('navy'), sq(h + .2), -1.5, PLINTH - .5); T.prism(C('teal'), sq(h + .2), PLINTH - .5, PLINTH); T.prism(C('cream'), sq(h), PLINTH, FRIEZE)
        T.prism(C('ochre'), sq(h + .2), FRIEZE, CORNICE); T.prism(C('navy'), sq(h + .2), CORNICE, CROWN, taper=.93)
        for S in (T.moved(turn=90 * k) for k in range(4)):
            S.box(C('coral'), -1.8, 1.8, SHAFT, FRIEZE - .15, h - .3, h + .12)
            for u in (-1.15, 0, 1.15):                                      # three strips a face, a row of bulbs down each and a drop over it
                S.box(C('orange'), u - .22, u + .22, PLINTH + .3, SHAFT - .1, h - .3, h + .12); S.box(C('bulb', True), u - .08, u + .08, PLINTH + .4, SHAFT - .2, h - .3, h + .24)
                S.relief(C('aqua'), ellipse(u, (SHAFT + FRIEZE) / 2, .22, .68, 6), h + .24, h - .3)
            for k, (z0, z1, a) in enumerate(LUNA_SHELLS):                   # a shell on each face of each stage, rimmed with bulbs
                S.relief(C('glass', True), arch(0, z0, a + .16, z1 - z0 + .16), a * .9 + .06, a * .9 - .35); S.relief(C('white' if k else 'cream'), arch(0, z0, a, z1 - z0), a * .9 + .18, a * .9 - .35)
            d = LUNA_SHELLS[0][2] * .9 + .18; S.relief(C('ochre'), arch(0, CROWN + .1, .78, 2.5), d + .12, d - .2); S.relief(C('window'), arch(0, CROWN + .2, .5, 2.15), d + .24, d - .2)
        for cu in (-1, 1):
            for cd in (-1, 1):                                              # a lantern hung on each corner of the cornice
                c = (cu * (h + .25), cd * (h + .25))
                T.prism(C('red'), sq(.1, c), FRIEZE - .8, FRIEZE, taper=4.2); T.prism(C('glass', True), sq(.42, c), FRIEZE, CROWN); T.prism(C('red'), sq(.52, c), CROWN, CROWN + 1.1, taper=0)
        for k, (z0, z1, a) in enumerate(LUNA_SHELLS): T.prism(C('white' if k else 'cream'), sq(a * .9), z0, z1 - .45 * a)
        T.prism(C('white'), sq(.3), LUNA_SHELLS[-1][1] - .5, LUNA_TIP, taper=0)
    # ---- the sunburst: a blue panel arched between the towers, the rays fanning over it from the brow
    g = FACE_W / 2; z0, z1 = LUNA_ARCH; R = (g * g + (z1 - z0) ** 2) / (2 * (z1 - z0)); t0 = math.asin(g / R)
    top = lambda u: z1 - R + math.sqrt(R * R - u * u)
    panel = Polygon([(-g, -1.5), (g, -1.5)] + [(R * math.sin(t), z1 - R + R * math.cos(t)) for t in np.linspace(t0, -t0, 17)])
    W.relief(C('navy'), panel, FACE_BACK, -.5); W.relief(C('back', DARK), panel, -.5, -.65)
    brow = ellipse(0, FACE_MID, g, FACE_TOP - FACE_MID, 40); inside = panel.buffer(-.28)
    W.relief(C('sun', True), ellipse(0, FACE_MID, g + .5, FACE_TOP - FACE_MID + .55, 40).difference(brow).intersection(box(-g, FACE_MID + .6, g, 99)).intersection(inside), FACE_BACK + .14, FACE_BACK - .3)
    rays = []
    for t in np.radians(np.linspace(10, 170, 23)):
        c, k = math.cos(t), math.sin(t); b = np.array([(g + .3) * c, FACE_MID + (FACE_TOP - FACE_MID + .35) * k])
        seg = LineString([b, b + np.array([c, k]) * 12]).intersection(inside)
        if seg.geom_type != 'LineString' or seg.is_empty: continue
        n = np.array([-k, c]) * .3; rays.append(Polygon([b - n, b + n, seg.coords[-1]]))
    W.relief(C('gold', True), union_all(rays).intersection(inside), FACE_BACK + .26, FACE_BACK - .3)
    # ---- LUNA PARK, standing on the arch
    hgt, wid, gap = 1.75, .72, .19; x = -(8 * wid + 6 * gap + .5) / 2
    for word in ('LUNA', 'PARK'):
        for ch in word:
            base = top(x + wid / 2) + .12
            strokes = union_all([LineString([(x + a * wid, base + b * hgt) for a, b in st]).buffer(.11, cap_style='square', join_style='mitre') for st in LUNA_LETTERS[ch]])
            W.relief(C('letter', True), strokes, FACE_BACK - .1, FACE_BACK - .4); x += wid + gap
        x += .5 - gap
    # ---- the face, everything on it following its surface
    F = luna_face; on = lambda lift: (lambda u, w: F(u, w) + lift); G = .5
    smile = lambda u: 2.95 + .8 * (u / 3.3) ** 2                              # the lower edge of the upper lip
    us = np.linspace(-3.3, 3.3, 15)
    mouth = Polygon([(-2.9, -1.5), (2.9, -1.5), (3.0, 2.8)] + [(u, smile(u)) for u in us[::-1]] + [(-3.0, 2.8)])
    skin = union_all([box(-g, -1.5, g, FACE_MID), ellipse(0, FACE_MID, g, FACE_TOP - FACE_MID, 40)]).difference(mouth)
    W.relief(C('skin'), skin, F, FACE_BACK - .3, G, mirror=True)
    W.box(C('dark', DARK), -3.05, 3.05, -1.5, 3.5, FACE_BACK - .3, FACE_BACK + .55)                        # the way in, deep in the mouth
    lip = Polygon([(u, smile(u)) for u in us] + [(3.62, 4.25)] + [(u, 3.85 + .32 * (u / 3.3) ** 2) for u in us[::-1]] + [(-3.62, 4.25)])
    W.relief(C('lip'), lip, on(.34), on(-.3), G, mirror=True)
    for k in range(-6, 7):                                                    # thirteen teeth, each flat, hung under the lip
        u = k * .47; d = float(F(u, smile(u))); W.relief(C('tooth', True), box(u - .2, smile(u) - .7, u + .2, smile(u) + .12).buffer(-.07).buffer(.07, quad_segs=1), d + .14, d - .25)
    for e in (-1, 1):
        W.relief(C('blush'), ellipse(e * 2.75, 4.9, 1.05, .88, 18), on(.12), on(-.2), G)
        W.relief(C('nostril'), ellipse(e * .42, 4.62, .23, .14, 8), on(.12), on(-.2), G)
        eye = ellipse(e * 1.9, 7.55, 1.0, .7, 18)
        W.relief(C('shade'), ellipse(e * 1.9, 7.55, 1.24, .92, 20), on(.12), on(-.2), G); W.relief(C('glass', True), eye, on(.24), on(-.2), G)
        W.relief(C('brow'), ellipse(e * 1.9, 7.6, 1.1, .8, 18).difference(ellipse(e * 1.9, 7.42, 1.3, .8, 18)), on(.36), on(-.2), G)          # the lashes' line
        W.relief(C('iris', True), ellipse(e * 1.9, 7.5, .47, .47, 14), on(.36), on(-.2), G); W.relief(C('pupil'), ellipse(e * 1.9, 7.5, .2, .2, 8), on(.48), on(-.2), G)
        W.relief(C('brow'), LineString([(e * .95, 8.95), (e * 1.5, 9.4), (e * 2.2, 9.5), (e * 3.05, 9.05)]).buffer(.21, quad_segs=2), on(.14), on(-.2), G)
    luna_wheel(p)
    return p.models('Luna Park')


def luna_wheel(p):
    """The Ferris wheel: two rims on spokes between a pair of legs, and a car hung at every joint."""
    from cities.painted import Wall
    lon, lat, along = LUNA_WHEEL; W = Wall(lon, lat, along + 90, LUNA_GROUND); C = lambda k, light=None: p(LUNA_PAINT[k], light)
    n = WHEEL_CARS; th = np.pi / 2 + np.arange(n) * 2 * np.pi / n; ru, rw = WHEEL_RIM * np.cos(th), WHEEL_AXLE + WHEEL_RIM * np.sin(th); m = C('white')
    for d in (-1.1, 1.1):
        for k in range(n):
            j = (k + 1) % n; m.beam(W.P(ru[k], rw[k], d), W.P(ru[j], rw[j], d), W.N, .3, .3)
            if k % 2 == 0: m.beam(W.P(0, WHEEL_AXLE, d * .5), W.P(ru[k], rw[k], d), W.N, .22, .22)
            m.beam(W.P(ru[k] * .55, WHEEL_AXLE + (rw[k] - WHEEL_AXLE) * .55, d), W.P(ru[j] * .55, WHEEL_AXLE + (rw[j] - WHEEL_AXLE) * .55, d), W.N, .16, .16)   # the inner ring
        for u in (-6.5, 6.5): C('red').beam(W.P(u, -1.5, d * 2.6), W.P(0, WHEEL_AXLE, d * 1.5), W.N, .55, .55)                                                       # legs
    W.box(m, -.7, .7, WHEEL_AXLE - .7, WHEEL_AXLE + .7, -1.7, 1.7)
    for k in range(n):
        m.beam(W.P(ru[k], rw[k], -1.1), W.P(ru[k], rw[k], 1.1), W.U if abs(np.cos(th[k])) < .7 else UP, .2, .2)
        W.box(C(('red', 'yellow', 'green', 'blue')[k % 4]), ru[k] - .75, ru[k] + .75, rw[k] - 2.1, rw[k] - 1.2, -.8, .8); W.box(m, ru[k] - .85, ru[k] + .85, rw[k] - .55, rw[k] - .35, -.9, .9)
        for u in (-.7, .7): m.beam(W.P(ru[k] + u, rw[k] - 1.2, 0), W.P(ru[k] + u, rw[k] - .5, 0), W.N, .1, .1)


def all_landmarks(): return opera_house() + harbour_bridge() + luna_park()
