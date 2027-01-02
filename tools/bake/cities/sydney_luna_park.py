"""Luna Park, Milsons Point: the face between its towers, and the park behind it, building by building and ride by ride.

Opened in 1935 and rebuilt in 1995, when the face and towers were made again; the Crystal Palace and Coney Island are of 1935,
the Big Top of 2004, and the coaster, the swings and the children's rides of 2019 to 2021. Each is a painted landmark of its own
name. Heights are metres above the boardwalk, which NSW's 5 m elevation model puts at 3.8 m.

Measured or published:
  places     OpenStreetMap's outlines and track lines (cities/sydney_luna_park.json), and NSW's orthophoto for the roofs, their
             stripes and the small rides. The face looks along 175 degrees between towers whose centres stand 13.2 m apart.
  the gate   26 m towers (the park's Conservation Management Plan, GML Heritage, 2019). Every level is read off "Sydney Luna
             Park, south view 20230223 1" (Wikimedia Commons), a square view from Dawes Point 630 m off, at 48 pixels a metre; the
             features of the face off "Luna Park 7 (30676488751)" and its sides off "Luna Park 2 (30728113756)". Good to 0.2 m.
  heights    of the Crystal Palace, Coney Island's domes, the Big Top, the swings, the turret and the wheel: the same view, its
             camera solved from nine surveyed points. It gives the wheel 34.3 m where the park says 35, and a parapet to 0.5 m.
  published  the wheel 35 m with 24 cars; Big Dipper 25 m at its highest (Wikipedia); Boomerang 16 m (the park); Wild Mouse 12.2 m
             (Coasterpedia).
Estimated: how Big Dipper, Boomerang and the Wild Mouse rise and fall along their mapped lines, from one photograph of the
coaster and none of the others; where the supports stand; the small rides, drawn as their kind in the colours the orthophoto
shows; the backs of the gate and of Coney Island. The Hair Raiser is drawn 40 m high, as the view shows it, though 50 m is
published. Lighting follows "Luna Park entrance Sydney" (2005). The gate's earlier states are in sydney_luna_park_past.py. Left out: lettering other than the large signs, the murals.
"""
import math
import numpy as np
from shapely.geometry import GeometryCollection, Polygon, LineString, box as rect
from shapely.ops import polygonize
from shapely import union_all
from cities.painted import Paint, Wall, ellipse, DARK, LIT, GLASS, SMOOTH
from cities.sydney_landmarks import UP
from cities.rides import (Park, Floor, FLAT, solid, rings, turned, gores, rod, pt, slab, spire, square, ngon, walls, wall_of, gothic, round_head, strokes, CAPS,
                          spaced, heights, sides, sweep, track, posts, trestle, lattice, big_wheel)

G = 3.8
PARK = None
def park():
    global PARK
    PARK = PARK or Park('sydney_luna_park.json', 151.2106, -33.84906, G); return PARK

TOWERS = ((151.2105315, -33.849066), (151.210674, -33.8490555))       # centres of the west and east towers' outlines
CREAM, MAUVE, ORANGE, CHEVRON, PINK, AQUA, RED = '#f3e5c3', '#9c5f5c', '#c0623a', '#dd9338', '#d08f98', '#a8cfcc', '#c22a26'
BLUE, NAVY, TEAL, SPIKE, OCHRE, WHITE, SILVER, BULB = '#2c6590', '#2b3f78', '#3c7f92', '#2f66a0', '#cfa04e', '#e9e8e2', '#b9bcc0', '#ffe0a8'
SKIN, BLUSH, ROUGE, LIP, TOOTH, SHADE, LASH, GREY, STEEL = '#eec6ad', '#e08f92', '#d5707a', '#b3201e', '#f1eee4', '#c39a88', '#1b1718', '#a9abad', '#e4e3de'


# ------------------------------------------------------------------ the face
FACE_BACK, HEAD_W, EARS = .35, 7.7, (5.1, 7.7)
def crease(a, w, path, cheek, groove, soft=.9):
    """A fold in a face along `path`, (out from the middle, up) from the nose outward: the flesh on its left swells over it and drops into it, so the line seen is a shadow.
    It opens out of nothing at its start and dies away at its end."""
    P = spaced(np.array(path, 'f8'), .12)[0]; A, D = P[:-1], np.diff(P, axis=0); L = np.hypot(*D.T); S = np.r_[0, np.cumsum(L)]; q = np.stack(np.broadcast_arrays(a, w), -1)[..., None, :] - A
    t = np.clip((q * D).sum(-1) / L ** 2, 0, 1); off = q - t[..., None] * D; r = np.hypot(off[..., 0], off[..., 1]); i = r.argmin(-1)[..., None]; get = lambda x: np.take_along_axis(x, i, -1)[..., 0]
    side = np.sign(get(D[:, 0] * q[..., 1] - D[:, 1] * q[..., 0])); r = get(r); k = get(S[:-1] + t * L) / S[-1]; ease = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1))
    return ease((1 - k) / .4) * (np.where(side > 0, cheek * ease(k / .35) * ease(r / .24) * np.exp(-(r / soft) ** 2), 0) - groove * ease(k / .1) * np.exp(-(r / .17) ** 2))


def cut(skin, paths, g, wide=.22):
    """The skin in cells of g metres, cut too along its folds and along where the flesh begins to drop into each, so that it bends there and not on its own grid."""
    bands = [Polygon([(e * u, w) for u, w in np.vstack([P, (P + np.column_stack([-T[:, 1], T[:, 0]]) * wide * np.sin(np.linspace(.15, 3.0, len(P)))[:, None])[::-1]])]).buffer(0)
             for path in paths for P in (spaced(np.array(path, 'f8'), .2)[0],) for T in (np.gradient(P, axis=0),) for T in (T / np.hypot(*T.T)[:, None],) for e in (-1, 1)]
    x0, y0, x1, y1 = skin.bounds; grid = [LineString([(i * g, y0 - 1), (i * g, y1 + 1)]) for i in range(math.floor(x0 / g), math.ceil(x1 / g) + 1)] + [LineString([(x0 - 1, j * g), (x1 + 1, j * g)]) for j in range(math.floor(y0 / g), math.ceil(y1 / g) + 1)]
    cells = polygonize(union_all(grid + [skin.boundary] + [b.simplify(.004).boundary for b in bands], grid_size=.002)); near = skin.buffer(.003); return GeometryCollection([q for q in cells if skin.contains(q.representative_point()) and near.contains(q)])


def face(u, w):
    """How far the face stands out at (u, w)."""
    u, w = np.asarray(u, 'f8'), np.asarray(w, 'f8'); a = np.abs(u); cap = lambda cu, cw, p, q, h, k=1.0: h * np.clip(1 - ((a - cu) / p) ** 2 - ((w - cw) / q) ** 2, 0, 1) ** k
    soft = lambda cu, cw, p, q, h: h * np.exp(-((a - cu) / p) ** 2 - ((w - cw) / q) ** 2)
    head = 2.1 * np.sqrt(np.clip(1 - (u / 4.62) ** 2 - (np.maximum(w - 6.6, 0) / 4.15) ** 2, 0, 1)) - .25 * np.clip(2.2 - w, 0, 2)
    bridge = 1.05 * np.clip((7.5 - w) / 3.0, 0, 1) * np.exp(-(u / (.55 + .1 * np.clip(7 - w, 0, 3))) ** 2) * (w > 3.9) * np.clip((w - 3.9) / .5, 0, 1)
    return (FACE_BACK + head + bridge + cap(0, 4.72, 1.12, 1.1, 1.5, 1.2) + cap(1.0, 4.62, .7, .66, .85, 1.3) + cap(2.75, 4.65, 1.6, 1.45, .75, 1.5)
            + soft(1.9, 8.0, 1.3, .5, .22) - soft(1.95, 6.65, 1.0, .62, .4) + soft(0, 2.65, 2.4, .5, .28) - soft(0, 3.55, .35, .35, .12)
            + crease(a, w, [(3.3, 3.3), (3.7, 3.42), (3.95, 3.15), (4.02, 2.5)], .12, .12, .4))


def gate(year=None):
    """The gate today, or as it was in a year: cities/sydney_luna_park_past.py says what each state rests on."""
    sharp = year is not None and 1973 <= year < 1988; spires = not (year is not None and 1979 <= year < 1988); mural = sharp and year < 1982
    W = Wall.between(*TOWERS, G); p = Paint(seen=1.3); g = 4.53
    sq = lambda h, c=(0, 0): [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)]
    for side in (-1, 1): tower(W.moved(u=side * W.half), p, sq, spires, year)
    # ---- the arched panel behind the face, and its frame of steel at the back
    z0, z1 = 13.2, 14.45; R = (g * g + (z1 - z0) ** 2) / (2 * (z1 - z0)); top = lambda u: z1 - R + np.sqrt(R * R - np.asarray(u) ** 2)
    arc = [(u, float(top(u))) for u in np.linspace(-g, g, 17)]; low = 2.9
    W.relief(p(NAVY), Polygon([(-g, low), (g, low)] + arc[::-1]), .3, 0); W.relief(p(WHITE), Polygon(arc + [(u, z + .1) for u, z in arc[::-1]]), .36, -.06)
    if mural: from pictures import hang; W.relief(hang(p, 0), Polygon([(-g, low), (g, low)] + arc[::-1]), -.04, -.14)            # Sharp's eye in the sun, painted on the back
    for u in np.linspace(-g + .2, g - .2, 7) if not mural else (): W.box(p('#596472', DARK), u - .08, u + .08, 0 if abs(u) > 3.9 else 3.4, float(top(u)) - .2, -.5, -.3)
    for w in np.arange(3.4, 13, 1.9) if not mural else (): W.box(p('#596472', DARK), -g, g, w, w + .14, -.3, 0)
    if year is not None and year < 1973:
        from cities.sydney_luna_park_past import plaster_face, FACES
        sign(W, p, year, top); plaster_face(W, p, top, max(y for y in FACES if y <= year)); return p.models('Luna Park')
    # ---- twenty-three rays standing on the brow, orange at the root and gold beyond, a line of bulbs up each
    head = [(4.02 * math.cos(t), HEAD_W + 2.9 * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 200)]; line = LineString(head)
    tips = [(4.6, 8.45), (4.6, 8.95), (4.62, 9.55), (4.62, 10.15), (4.6, 10.85), (4.6, 12.2), (4.2, 13.15), (3.45, 13.65), (2.65, 13.97), (1.8, 14.22), (.9, 14.38), (0, 14.5)]; tips += [(-u, w) for u, w in tips[-2::-1]]
    n = len(tips); ends = [np.array(line.interpolate(i / n, True).coords[0]) for i in range(n + 1)]
    for i, tip in enumerate(tips):
        a, b = ends[i], ends[i + 1]; tip = np.array(tip); k = min(.45, 1.35 / np.hypot(*(tip - (a + b) / 2))); a1, b1 = a + (tip - a) * k, b + (tip - b) * k; d = .56 + .05 * (i % 2)
        c0, c1 = (('#c62a20', '#c62a20') if i % 2 else ('#eebd25', '#eebd25')) if sharp else ('#d98a30', '#d9c184'); W.relief(p(c0), Polygon([a, b, b1, a1]), d, .2); W.relief(p(c1), Polygon([a1, b1, tip]), d, .2)
        m = (a + b) / 2; v = (tip - m) / np.hypot(*(tip - m)); q = np.array([-v[1], v[0]]) * .035; s = m + v * .12; e = m + (tip - m) * .9; W.relief(p(BULB, LIT), Polygon([s - q, s + q, e + q, e - q]), d + .05, d - .1)
    sign(W, p, year, top)
    # ---- the head: cheeks wider than the temples, ears beside them, two jowls running down to the ground
    F = face; on = lambda lift: (lambda u, w: F(u, w) + lift); N = .21
    lower = lambda u: 2.16 + .25 * (np.abs(u) / 3.3) ** 2.2; upper = lambda u: 2.97 + .13 * np.exp(-((np.abs(u) - .38) / .3) ** 2) + .1 * (np.abs(u) / 3.7) ** 2
    us = np.linspace(-3.25, 3.25, 21); right = [(3.62, -.8), (4.25, -.8), (4.4, 1.5), (4.5, 2.8), (4.5, 5.0), (4.1, 5.35), (4.02, HEAD_W)]
    gape = [(3.2, 2.45), (3.35, 2.1), (3.52, 1.3), (3.62, -.8)]
    skin = Polygon(right + [(4.02 * math.cos(t), HEAD_W + 2.9 * math.sin(t)) for t in np.linspace(.08, math.pi - .08, 41)] + [(-u, w) for u, w in right[::-1]] + [(-u, w) for u, w in gape[::-1][1:]] + [(u, float(lower(u)) + .1) for u in us] + gape[:-1]).buffer(0)
    core = lambda col: W.prism(p(col), [(-3.5, .3), (3.5, .3), (3.5, 1.4), (-3.5, 1.4)], 2.7, 10.0, taper=.5)            # a plain core within the head, for the distance
    if sharp:
        from cities.sydney_luna_park_past import sharp_face
        sharp_face(W, p, F, on, N, skin, lower); core('#f0ede4'); return p.models('Luna Park')
    W.relief(p(SKIN, SMOOTH), skin, F, FACE_BACK - .25, N, mirror=True)
    for e in (-1, 1):                                                                   # ears: a shell with its hollow
        ear = Polygon([(e * 4.0, 5.2), (e * 4.2, 5.05), (e * 4.42, 5.5), (e * 4.5, 6.6), (e * 4.5, 7.3), (e * 4.35, 7.65), (e * 4.1, 7.6), (e * 3.95, 7.2)])
        W.relief(p(SKIN), ear, .95, .3); W.relief(p(SHADE), Polygon([(e * 4.12, 5.7), (e * 4.3, 6.0), (e * 4.38, 7.2), (e * 4.2, 7.3), (e * 4.1, 6.6)]), 1.0, .6)
    mouth = Polygon([(3.72, 3.08), (3.68, 2.75), (3.5, 2.4), (3.3, 2.32), (3.05, 2.44)] + [(u, float(lower(u))) for u in np.linspace(2.8, -2.8, 15)] + [(-3.05, 2.44), (-3.3, 2.32), (-3.5, 2.4), (-3.68, 2.75), (-3.72, 3.08)] + [(u, float(upper(u))) for u in np.linspace(-3.4, 3.4, 27)])
    W.relief(p(LIP, SMOOTH), mouth, lambda u, w: F(u, w) + .1 + .22 * np.sqrt(np.clip(1 - ((w - 2.6) / .55) ** 2, 0, 1)), on(-.35), N, mirror=True)
    big = [.34, .37, .47, .5, .52, .56, .6]
    for i, drop in enumerate(big):                                                      # fourteen teeth, the middle ones longest
        for e in (-1, 1):
            u = e * (.2225 + .445 * (6 - i)); w = float(lower(u)) + .1; d = float(F(u, 2.35)) + .02; h = .2
            W.relief(p(TOOTH), Polygon([(u - h, w), (u - h, w - drop - .02), (u - .11, w - drop - .12), (u + .11, w - drop - .12), (u + h, w - drop - .02), (u + h, w)]), d, d - .22)
    for e in (-1, 1):
        c = e * 1.95; eye = ellipse(c, 6.62, .87, .52, 20); rim = Polygon([(c + 1.13 * math.cos(t), 6.66 + (.78 if math.sin(t) > 0 else .66) * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)])
        for k, (a, b, col) in enumerate(((1.12, 1.02, BLUSH), (.72, .66, ROUGE))): W.relief(p(col, SMOOTH), ellipse(e * (2.78 + .06 * k), 4.72, a, b, 20), on(.05 + .05 * k), on(-.2), N)
        W.relief(p(WHITE), Polygon([(e * 2.5, 5.42), (e * 2.72, 5.3), (e * 2.78, 5.4), (e * 2.58, 5.52)]), on(.12), on(-.1))            # the cheek's painted shine
        W.relief(p(SHADE, SMOOTH), rim, on(.1), on(-.2), N); d0, d1 = float(F(c - .8, 6.6)), float(F(c + .8, 6.6)); E = lambda lift: (lambda u, w: d0 + (d1 - d0) * (np.asarray(u) - c + .8) / 1.6 + .1 + lift)   # the eyeball's plane, turned with the head
        W.relief(p('#fbfaf2', LIT), eye, E(0), E(-.5))
        x = c + .1                                                                      # both eyes look a little to the same side
        W.relief(p('#2f74c0', LIT), ellipse(x, 6.58, .47, .47, 18), E(.05), E(-.1)); W.relief(p('#1a3f86'), ellipse(x, 6.58, .47, .47, 18).difference(ellipse(x, 6.58, .41, .41, 18)).simplify(.001), E(.09), E(-.1))
        W.relief(p('#fbfaf2', LIT), Polygon([(x - .06, 6.66), (x - .36, 6.98), (x - .12, 7.1)]), E(.1), E(-.1)); W.relief(p('#0d0d12'), ellipse(x, 6.56, .27, .27, 14), E(.14), E(-.1))
        for i in range(22):                                                             # lashes, longer above
            t = math.radians(8 + 164 * i / 21); a = np.array([c + .92 * math.cos(t), 6.64 + .56 * math.sin(t)]); v = np.array([math.cos(t) * .8, math.sin(t) * 1.1]); q = np.array([-v[1], v[0]]) * .03
            W.relief(p(LASH), Polygon([a - q, a + q, a + v * .33]), E(.2), E(-.3))
            if i % 2: a = np.array([c + .92 * math.cos(t), 6.6 - .54 * math.sin(t)]); v = np.array([math.cos(t) * .8, -math.sin(t)]); q = np.array([-v[1], v[0]]) * .03; W.relief(p(LASH), Polygon([a - q, a + q, a + v * .25]), E(.18), E(-.3))
        W.relief(p(LASH, SMOOTH), Polygon([(e * u, w) for u, w in ((3.55, 7.98), (3.3, 8.32), (2.85, 8.58), (2.2, 8.72), (1.5, 8.64), (1.05, 8.4), (.85, 8.12), (.95, 8.0), (1.4, 8.18), (2.1, 8.3), (2.85, 8.2), (3.35, 7.98))]).buffer(0), on(.08), on(-.2), N)
        W.relief(p('#7d4a40'), ellipse(e * .78, 4.17, .38, .11, 10), on(.05), on(-.3))                                                # nostrils
    core(SKIN)
    return p.models('Luna Park')


def sign(W, p, year, top):
    """LUNA PARK on its posts over the arch, whose top edge is top(u)."""
    sharp = year is not None and 1973 <= year < 1988
    # the word fills the gap between the towers' lanterns, 8.3 m: upright on its arch, but for 1982 to 1988, when it radiated
    wide, gap, slant = (.67, .17, lambda u: u / 10) if sharp and year >= 1982 else (.74, .196, None); x0 = -(8.55 * wide + 7 * gap) / 2
    for m, d1, d0, th in ((p('#8c2622'), .1, -.1, .13), (p('#ff6a50', LIT), .16, 0, .065)): strokes(W, m, CAPS, 'LUNA PARK', x0, .5, 1.4, wide, gap, th, d1, d0, top, slant)
    for u in np.linspace(-3.8, 3.8, 20): W.box(p(LASH), u - .03, u + .03, float(top(u)) - .1, float(top(u)) + .75, -.16, -.1)
    for u, e in ((-1.3, -2.9), (-.45, -1.35), (.45, 1.1), (1.3, 2.75)) if year is None or 1958 <= year < 1982 else ():
        rod(p(WHITE), W.P(u, 14.0, -.4), W.P(e, 19.3, -.4), .09); turned(p(WHITE), W.P(e, 0, -.4)[:2], [(.04, G + 19.25), (.12, G + 19.35), (.04, G + 19.5)], 6)
        if year is not None and year >= 1960 and abs(u) < 1: W.relief(p('#2b3f78' if u < 0 else '#b3241f'), Polygon([(e + .05, 19.2), (e + 1.25, 18.95), (e + 1.15, 18.35), (e + .02, 18.45)]), -.38, -.42)


def tower(T, p, sq, spires=True, year=None):
    """One of the two towers, alike on its four faces; without its spire it ends in a plain box."""
    h, hp, hd = 1.95, 2.12, 2.03; cream = p(CREAM); bulb = p(BULB, LIT)      # deeper than wide, as mapped; and a shaft over 4 m one way is kept at every distance (lod.py)
    shell, sharp = '#96948f' if year is not None and year < 1938 else WHITE, year is not None and 1973 <= year < 1988; plain = year is not None and year < 1973; drops = year is None or year >= 1960
    rc = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]
    if spires: T.prism(p(shell), rc(1.93, 2.01), 14.6, 25.0, taper=.02)                            # the spire's plain core, which is all of it that shows from 6 km
    T.prism(p('#dccba2' if plain and year < 1947 else '#4a3b36' if plain else BLUE), sq(hp), -1.5, 1.62); band = lambda c: p('#dccba2' if plain else c); T.prism(band(TEAL), sq(hp - .06), 1.62, 2.0); T.prism(band(NAVY), sq(hp), 2.0, 2.16); T.prism(band(BLUE), sq(hp), 2.16, 2.42)
    T.prism(cream, rc(h, hd), 2.42, 14.2); T.prism(p(OCHRE), sq(h + .12), 14.2, 14.38); T.prism(p(OCHRE), sq(h + .24), 14.38, 14.56); T.prism(p(AQUA), sq(h + .08), 14.56, 15.25); T.prism(cream, rc(h - .1, hd - .1), 15.25, 16.5)
    for cu in (-1, 1):                                                                  # mauve fillets round each corner, 606 mm apart
        for cd in (-1, 1):
            for i, z in enumerate(np.arange(2.42, 13.0, .606) if sharp else ()): T.prism(p('#f4efe0' if i % 2 else '#2f5f9a'), sq(.345, (cu * (h - .30), cd * (hd - .30))), z + .11, z + .606)          # chequered corners
            for z in np.arange(2.42, 13.6, .606): T.prism(p(MAUVE), sq(.37, (cu * (h - .30), cd * (hd - .30))), z, z + .11)
            c = (cu * (h + .16), cd * (h + .16)); q = lambda r: [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.arange(8) * np.pi / 4 + .39]   # the lantern on the corner
            if not spires: continue                                                     # the lanterns went with the spires
            iron = (lambda c: p('#2b2724')) if plain else p                              # of black iron until Sharp's years
            T.prism(iron(RED), q(.12), 13.05, 13.6, taper=2.7); T.prism(p('#e6ecec', LIT), q(.33), 13.6, 15.4); T.prism(iron(MAUVE), q(.36), 14.2, 14.28); T.prism(iron(MAUVE), q(.36), 14.8, 14.88); T.prism(iron(TEAL), q(.38), 15.4, 15.5); T.prism(iron(TEAL), q(.34), 15.5, 16.1 if plain else 15.85, taper=.3)
    shells = [(16.4, 19.85, 1.72), (19.0, 21.6, 1.36), (20.9, 22.9, 1.03), (22.3, 23.8, .74)]      # springing, crown, half width
    if not spires: T.prism(cream, rc(h + .04, hd + .04), 15.7, 16.75); T.prism(p('#b9b4a6'), rc(h + .1, hd + .1), 16.75, 16.9)
    for k, (z0, z1, a) in enumerate(shells if spires else ()): T.prism(p(shell), sq(a * .78), z0, z1 - .6 * a)
    lo = [(.34, 23.3), (.46, 24.1), (.44, 24.7), (.2, 25.15), (.1, 25.3), (.015, 26.2)]
    if spires: rings(p(SILVER), [T.P(np.array([-r, r, r, -r]), z, np.array([r, r, -r, -r])) for r, z in lo])
    for s in range(4):
        S = T.moved(turn=90 * s); h = 1.95 if s % 2 else hd
        for z in np.arange(-hp + .1, hp - .05, .24): S.box(p('#d0be94' if plain else BLUE), z, z + .14, 1.64, 1.98, hp - .1, hp + .02)                      # the plinth's reeding
        for u in (-.98, 0, .98):
            S.box(p(ORANGE), u - .21, u + .21, 2.82, 11.6, h - .1, h + .1)
            for x in (-.155, .155): S.box(bulb, u + x - .025, u + x + .025, 2.9, 11.5, h, h + .17)
            zz = np.arange(2.9, 11.5, .3); cl = [(u + (.08 if i % 2 else -.08), z) for i, z in enumerate(zz)]                    # a zigzag up the strip
            S.relief(p(CHEVRON), Polygon([(x - .035, z) for x, z in cl] + [(x + .035, z) for x, z in cl[::-1]]), h + .16, h)
            for i in range(8):                                                          # eight steps of a bracket, each wider and further out
                a = .30 + .011 * i; z = 11.6 + .285 * i; S.box(p(PINK if i else MAUVE), u - a, u + a, z, z + .2, h - .1, h + .16 + .022 * i)
        for u in (-.49, .49) if not drops else ():                                      # a dark leaf at the foot of the brackets, before there were drops
            S.relief(p('#5d3a30'), Polygon([(u - .16, 11.75), (u - .12, 11.3), (u, 10.95), (u + .12, 11.3), (u + .16, 11.75)]), h + .2, h - .1)
        for u in (-.49, .49) if sharp and year < 1979 else ():                          # rows of a small W
            for z in np.arange(3.5, 10.9, .92): S.relief(p('#2f5f9a'), Polygon([(u - .2, z + .2), (u - .11, z - .1), (u, z + .1), (u + .11, z - .1), (u + .2, z + .2), (u + .14, z + .2), (u + .1, z + .06), (u, z + .22), (u - .1, z + .06), (u - .14, z + .2)]), h + .05, h - .1)
        for u in (-.49, .49) if drops else ():                                          # a drop hung between them
            S.relief(p(AQUA), Polygon([(u - .035, 13.8), (u - .15, 11.95), (u + .15, 11.95), (u + .035, 13.8)]), h + .24, h - .1); S.relief(p('#d5e2ea'), ellipse(u, 11.75, .21, .5, 16), h + .3, h - .1); S.relief(p(RED), ellipse(u, 11.68, .1, .17, 10), h + .36, h)
            S.box(p(ORANGE), u - .26, u + .26, 11.0, 11.3, h - .1, h + .05)
        for i in range(9): u = -1.68 + i * .42; S.box(p(OCHRE), u - .08, u + .08, 14.0, 14.38, h - .1, h + .2)
        for i in range(10):                                                             # blue spears over the aqua band
            u = -1.62 + i * .36; S.relief(p(SPIKE), Polygon([(u, 14.72), (u + .13, 15.25), (u, 15.85), (u - .13, 15.25)]), h + .2, h)
        if not spires: continue
        # the niche: a stepped gable with a gold-framed window
        S.relief(cream, Polygon([(-1.85, 15.2), (1.85, 15.2), (1.85, 16.55), (1.62, 16.55)] + [(1.52 * math.cos(t), 16.55 + 1.5 * math.sin(t)) for t in np.linspace(0, np.pi, 13)] + [(-1.62, 16.55), (-1.85, 16.55)]), h - .02, h - .6)
        hole = round_head(0, 15.75, 17.2, .42, 9); S.relief(p(AQUA), round_head(0, 15.5, 17.65, .92, 13).difference(round_head(0, 15.4, 17.56, .83, 13)).simplify(.001), h + .05, h - .2)
        S.relief(p(OCHRE), round_head(0, 15.6, 17.56, .8, 13).difference(hole).simplify(.001), h + .1, h - .2); S.relief(p('#2c4b94'), hole, h + .04, h - .2)
        for z in np.arange(15.9, 17.0, .2): S.relief(p('#dfe6ee', LIT), Polygon([(-.3, z + .12), (0, z), (.3, z + .12), (.3, z + .16), (0, z + .04), (-.3, z + .16)]), h + .08, h)
        S.box(p('#dfe6ee', LIT), -.02, .02, 15.8, 17.1, h, h + .08)
        for u in (-1.3, 1.3): S.relief(p(AQUA), ellipse(u, 16.4, .17, .17, 10), h + .04, h - .1)
        # the four shells, flaring outward as they rise, rimmed with bulbs, a fan of spines at the foot of each upper one
        for k, (z0, z1, a) in enumerate(shells):
            o = a * .82; out = lambda u, w, o=o, z0=z0, z1=z1, lift=0: o + .22 * np.clip((w - z0) / (z1 - z0), 0, 1) ** 2 + lift
            S.relief(p(shell), round_head(0, z0, z1, a, 13), lambda u, w, f=out: f(u, w, lift=.08), lambda u, w, f=out: f(u, w, lift=-.08), .8)
            S.relief(bulb, round_head(0, z0, z1 + .04, a + .04, 13).difference(round_head(0, z0 - 1, z1, a, 13)).simplify(.001), lambda u, w, f=out: f(u, w, lift=.05), lambda u, w, f=out: f(u, w, lift=-.04))
            for i in range(7 if k else 0):
                t = math.radians(-36 + 12 * i); L = (z1 - z0) * (.66 - .016 * abs(i - 3) ** 2); b = np.array([math.sin(t) * .8 * a, z0 + .35 * (z1 - z0) - .22 * abs(math.sin(t)) * a]); v = np.array([math.sin(t) * .5, math.cos(t)])
                S.relief(p(SILVER), Polygon([b + (-.05 * a, 0), b + (.05 * a, 0), b + v * L * .62]), o + .28, o)
    for x, ch in ((-.78, 'H'), (.3, 'A')) if not plain else ():                                               # HA, HA on the plinths
        L = union_all([LineString([(x + a * 1.0, .15 + b * 1.2) for a, b in st]).buffer(.13, cap_style='square', join_style='mitre') for st in CAPS[ch]]).simplify(.004)
        T.relief(p('#4a9ac4'), L, hp + .1, hp - .1)
        for a, b in {q for st in CAPS[ch] for q in st}: T.relief(p('#eaa53c', LIT), ellipse(x + a * 1.0, .15 + b * 1.2, .09, .09, 8), hp + .16, hp)


# ------------------------------------------------------------------ the buildings
PALACE, TRIM, CONE, IRON, GOLD = '#ead6ae', '#3f5b78', '#a8443c', '#a4a9af', '#b98a3a'
def pinnacle(p, c, z0, z1, z2, r=.42, cone=CONE):
    """A half-round buttress with its pointed cap, from a corbel at z0 to the eave z1 and the tip z2."""
    turned(p(CONE), c, [(.08, z0 - .7), (r, z0)], 8); turned(p(PALACE), c, [(r, z0), (r, z1)], 8); turned(p(cone), c, [(r * 1.2, z1), (.03, z2)], 8); turned(p(WHITE, LIT), c, [(.03, z2), (.13, z2 + .1), (.03, z2 + .24)], 6)


def crystal_palace():
    """Two storeys in cream behind battlements, a pointed arch to each bay, red-capped pinnacles between, grey pyramids over the corners."""
    K = park(); p = Paint(seen=1.3); P = K.poly('crystal_palace'); wall = p(PALACE); Z = lambda h: G + h
    F = Floor(*np.array(P.centroid.coords[0]), -20.0); inner = P.buffer(-.5, join_style='mitre'); q = F.plan(np.array(inner.exterior.coords)); b0, a0 = q.min(0); b1, a1 = q.max(0); mid = (b0 + b1) / 2
    slab(wall, P, G - 1.5, Z(7.0))
    half = Polygon(q)                                                                    # the iron roof, its ridge along the building
    for e in (0, 1): F.relief(p(IRON, DARK), half.intersection(rect(b0 if not e else mid, a0, mid if not e else b1, a1)), lambda u, w, e=e: Z(7.15) + 3.0 * (1 - np.abs(u - mid) / ((b1 - b0) / 2)), Z(6.6))
    for W, h in walls(P, G):
        L = 2 * h; end = L < 9
        W.box(wall, -h, h, 7.0, 7.45, -.35, 0); W.box(p(TRIM), -h - .05, h + .05, 5.75, 6.0, -.1, .1); W.box(p(CONE, LIT), -h - .05, h + .05, 5.68, 5.75, -.1, .1)
        n = int(L / 1.15)
        for i in range(n): u = -h + (i + .5) * L / n; W.box(wall, u - .3, u + .3, 7.45, 7.85, -.35, 0); W.box(p(TRIM), u - .33, u + .33, 7.85, 7.92, -.38, .04)
        if L < 3: continue
        if end:                                                                          # a corner pavilion: tall sashes, one over the other
            W.box(p(GOLD), -.85, .85, .2, 5.5, -.1, .06)
            for z0, z1 in ((.3, 2.7), (3.5, 5.3)): W.box(p(WHITE), -.7, .7, z0, z1, -.1, .12); W.box(p('#2b3540', GLASS), -.55, .55, z0 + .12, z1 - .12, 0, .16); W.box(p(WHITE), -.03, .03, z0, z1, 0, .2); W.box(p(WHITE), -.6, .6, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, 0, .2)
            continue
        n = max(1, int(round(L / 4.9))); b = L / n
        for i in range(n):
            u = -h + (i + .5) * b; a = min(1.95, b * .4); arch = gothic(u, .1, 5.05, a); W.relief(p(GOLD), gothic(u, 0, 5.25, a + .17).difference(arch).simplify(.001), .12, -.1); W.relief(p('#2b3540', GLASS), arch, .04, -.2)
            for x in (-a * .36, a * .36): W.box(p(GOLD), u + x - .09, u + x + .09, .1, 4.4, 0, .1)
            W.box(p(GOLD), u - a, u + a, 2.45, 2.95, 0, .1)
            for x in (-a * .68, 0, a * .68): W.box(p(WHITE), u + x - .03, u + x + .03, 2.95, 4.6 if x == 0 else 3.8, 0, .08)
            W.box(p(WHITE), u - a * .95, u + a * .95, 3.6, 3.66, 0, .08)
        for i in range(n + 1): pinnacle(p, W.P(-h + i * b, 0, .05)[:2], Z(5.7), Z(8.1), Z(9.9))
    # the corner pavilions stand a step higher under their pyramids, and a fifth pyramid stands over the eastern door
    c = [F.P(u, w, 0)[:2] for u, w in ((b0 + 2.6, a0 + 2.8), (b1 - 2.6, a0 + 2.8), (b0 + 2.6, a1 - 2.8), (b1 - 2.6, a1 - 2.8))]
    for q_ in c:
        s = square(q_, 3.0, -20.0, 3.2); slab(wall, Polygon(s), Z(6.5), Z(8.4)); slab(p(TRIM), Polygon(square(q_, 3.07, -20.0, 3.27)), Z(7.3), Z(7.5)); spire(p(IRON, DARK), square(q_, 2.6, -20.0, 2.8), Z(8.4), Z(13.7))
        for v in s: pinnacle(p, v, Z(6.6), Z(9.1), Z(11.0))
    d = F.plan([K.at(-69.2, 99.8)])[0]; spire(p(IRON, DARK), F.P(np.array([b1 - 7.5, b1 - .6, b1 - .6, b1 - 7.5]), np.array([d[1] - 4.5, d[1] - 4.5, d[1] + 4.5, d[1] + 4.5]), 0)[:, :2], Z(7.1), Z(13.4), .08)
    for w in (d[1] - 4.9, d[1] + 4.9): e = F.P(b1 + .5, w, 0)[:2]; turned(wall, e, [(1.05, G - 1), (1.05, Z(11.7))], 12); turned(p(CONE), e, [(1.3, Z(11.7)), (1.3, Z(11.95)), (.04, Z(16.1))], 12); turned(p(WHITE, LIT), e, [(.04, Z(16.1)), (.2, Z(16.25)), (.04, Z(16.5))], 6)
    # the awning along the midway
    for W, h in walls(P, G):
        if h > 20 and W.N[0] > .5: W.box(p('#8e3b34'), -h + 1, h - 1, 2.75, 2.9, .1, 2.2)
    return p.models('Crystal Palace')


def coney_island():
    """The funhouse of 1935: twin towers under tiers of pressed metal, the sign between them, an onion dome behind, and the long hall."""
    K = park(); p = Paint(seen=1.3); P = K.poly('coney_island'); Z = lambda h: G + h; B = '#ead2a2'; wall = p(B); RUST = '#a3432e'
    slab(wall, P, G - 1.5, Z(8.6)); F = Floor(*np.array(P.centroid.coords[0]), 353.5); hall = Polygon(F.plan(np.array(P.buffer(-.4, join_style='mitre').exterior.coords))); b0, a0, b1, a1 = hall.bounds; a0 += 3.6; m = (a0 + a1) / 2
    for e in (0, 1): F.relief(p('#d5d8d8', DARK), hall.intersection(rect(b0 + 1, a0 if not e else m, b1, m if not e else a1)), lambda u, w: Z(8.7) + 2.6 * (1 - np.abs(w - m) / ((a1 - a0) / 2)), Z(8.2))
    F.relief(p('#c9cccd', DARK), rect(b0 + 9, m - 1.1, b1 - 10, m + 1.1), Z(12.1), Z(10.9))                     # the ridge ventilator
    for W, h in walls(P, G):
        if h < 1: continue
        W.box(p(RUST), -h, h, 8.6, 8.9, -.3, .08); W.box(p(TRIM), -h, h, 7.9, 8.05, -.1, .08)
        if h > 9:
            n = int(h / 2.4)
            for i in range(n): u = -h + (i + .5) * 2 * h / n; W.relief(p(TEAL), round_head(u, 4.8, 6.3, .42), .08, -.1); W.relief(p('#26343c', GLASS), round_head(u, 4.95, 6.15, .28), .13, 0)
    # the front: its wall looks along 173.5 degrees from the towers' own corners
    fa, fb = K.at(-103.6, 217.3), K.at(-88.9, 219.0); W = wall_of(fa, fb, G); s = W.half; tw = 1.8
    for e in (-1, 1):
        T = W.moved(u=e * (s - tw), d=-tw + .25); sq = lambda a: [(-a, -a), (a, -a), (a, a), (-a, a)]; T.prism(wall, sq(tw), -1, 11.4); T.prism(p(B), sq(tw + .12), 11.1, 11.4); T.prism(p(RUST), sq(tw + .06), 2.9, 3.02)
        for k in range(4):
            S = T.moved(turn=90 * k)
            for u in (-1.35, 0, 1.35): S.box(p(ORANGE), u - .17, u + .17, 3.3, 11.0, tw - .1, tw + .08); S.box(p(BULB, LIT), u - .03, u + .03, 3.4, 10.9, tw, tw + .13)
        z, a = 11.4, 1.5
        for k in range(4):                                                               # four tiers, each flaring to an eave over the next
            h = (1.9, 1.5, 1.2, .9)[k]; a1_ = a * .86; rings(p(SILVER), [T.P(np.array([-r, r, r, -r]), zz, np.array([r, r, -r, -r])) for r, zz in ((a, z), (a1_, z + .75 * h), (a1_ + .35, z + h), (a1_ + .35, z + h + .07))]); z += h; a = a1_ * .92
        c = T.P(0, 0, 0)[:2]
        for r in (.62, .5, .4, .3): turned(p(SILVER), c, [(.12, Z(z)), (r, Z(z + .35 * r / .5)), (r * .85, Z(z + .7 * r / .5)), (.12, Z(z + .95 * r / .5))], 10); z += .95 * r / .5
    g = s - 2 * tw; W.box(wall, -g, g, 5.2, 10.9, -1.2, 0); W.box(p(RUST), -g, g, 10.9, 11.2, -1.2, .15); W.box(p('#8c2f27'), -g + .05, g - .05, 9.25, 10.8, -.1, .12)
    strokes(W, p('#f4efe2', LIT), CAPS, 'CONEY ISLAND', -3.15, 9.55, .95, .42, .12, .055, .2, .05)
    for e in (-1, 1):
        u = e * g / 2; r = g / 2 - .22; ring = round_head(u, 4.8, 4.8 + r + .9, r + .02, 13); W.relief(p('#e5c98e'), ring.difference(round_head(u, 4.0, 4.5 + r + .6, r - .38, 13)).intersection(rect(-9, 4.8, 9, 9)).simplify(.001), .4, -.3)
        W.relief(p('#201a1c', DARK), round_head(u, 4.8, 4.5 + r + .6, r - .36, 13), .05, -.2); W.box(p('#8c2f27'), u - g / 2 + .1, u + g / 2 - .1, 3.55, 4.8, -.1, .3)
    strokes(W, p('#f4efe2', LIT), CAPS, 'FUNNY', -g + .32, 3.8, .75, .36, .13, .05, .38, .2); strokes(W, p('#f4efe2', LIT), CAPS, 'LAND', .52, 3.8, .75, .42, .17, .05, .38, .2)
    for i, w in enumerate((.5, 1.0, 1.45, 1.1, .6)): W.relief(p(RUST if i % 2 == 0 else ORANGE), Polygon([(-w, 7.15 + .32 * i), (w, 7.15 + .32 * i), (w * .8, 7.4 + .32 * i), (-w * .8, 7.4 + .32 * i)]), .2, -.1)
    for e in (-1, 1): W.box(p('#201a1c', DARK), *sorted((e * .45, e * (g - .25))), -.5, 3.5, -.2, .08); c = W.P(e * .9, 0, 1.6)[:2]; turned(p(RED), c, [(.5, G), (.5, Z(1.1))], 8); turned(p('#e7dcc4'), c, [(.3, Z(1.1)), (.42, Z(2.2)), (.25, Z(2.7)), (.26, Z(3.1)), (.05, Z(3.4))], 8)   # the two laughing figures at the door
    W.box(wall, -.35, .35, -.5, 3.6, -.3, .3)
    # pairs of slender pylons along the hall's front
    fc = wall_of(K.at(-88.9, 220.9), K.at(-47.0, 226.1), G)
    for u in (-19.0, -14.4, -4.0, .8, 11.0, 15.6):
        S = fc.moved(u=u); S.box(p(ORANGE), -.3, .3, 6.6, 12.2, -.35, .25); S.box(p(B), -.34, .34, 12.2, 12.5, -.4, .3); c = S.P(0, 0, -.05)[:2]; z = Z(12.5)
        for k, col in enumerate((SPIKE, RED, WHITE, SPIKE, RED)): turned(p(col), c, [(.1, z), (.3, z + .2), (.1, z + .42)], 8); z += .42
    for u in (-16.7, -1.6, 13.3): fc.relief(p('#26468c', DARK), round_head(u, -.5, 3.3, 1.9, 11), .1, -.2); fc.relief(p('#e5c98e'), round_head(u, -.5, 3.6, 2.2, 11).difference(round_head(u, -.6, 3.3, 1.9, 11)).simplify(.001), .2, -.1)
    for u in (-16.7, -1.6, 13.3): fc.box(wall, u - 2.2, u + 2.2, 8.6, 11.0, -.4, .02); fc.box(p(RUST), u - 2.2, u + 2.2, 11.0, 11.3, -.45, .1); [fc.relief(p('#26343c', GLASS), round_head(u + x, z, z + 1.1, .3), .1, -.1) for x, z in ((-.9, 7.0), (0, 7.0), (.9, 7.0), (-.45, 8.4), (.45, 8.4), (0, 9.7))]
    # the onion dome over the western end
    c = K.at(-100.5, 232.3); turned(wall, c, [(2.5, Z(8.0)), (2.5, Z(12.2))], 16); turned(p(SILVER), c, [(2.7, Z(12.2)), (3.05, Z(13.3)), (2.95, Z(14.5)), (2.2, Z(15.6)), (1.3, Z(16.3)), (1.25, Z(16.5)), (1.95, Z(17.3)), (1.75, Z(18.3)), (1.0, Z(19.1)), (.95, Z(19.3)), (1.25, Z(19.8)), (.7, Z(20.7)), (.3, Z(22.2)), (.08, Z(23.9))], 20)
    rod(p(WHITE), pt(c, Z(23.8)), pt(c, Z(24.8)), .08)
    return p.models('Coney Island')


def big_top():
    """The hall of 2004 under a metal roof painted as a tent: broad yellow bands and white wedges, rolled over at the midway side."""
    K = park(); p = Paint(seen=1.3); P = K.poly('big_top').union(K.poly('big_top_north')).buffer(.05).buffer(-.05); Z = lambda h: G + h; F = Floor(*K.at(-44, 138), -17.0)
    Q = Polygon(F.plan(np.array(P.exterior.coords))).buffer(0); b0, a0, b1, a1 = Q.bounds
    slab(p('#b5452c', DARK), P.buffer(-1.6, join_style='mitre'), G - 1, Z(6.5)); slab(p('#c9bfa8', DARK), P.buffer(-1.0, join_style='mitre').intersection(Polygon(F.P(np.array([0, 40, 40, 0]), np.array([-60, -60, 60, 60]), 0)[:, :2])), G - 1, Z(8.0))
    def roof(u, w, lift=0.0):
        u, w = np.asarray(u, 'f8'), np.asarray(w, 'f8'); t = np.clip((u - b0) / (b1 - b0), 0, 1); hump = 1 - .16 * np.clip(np.abs(w + 6) / 34, 0, 1) ** 2
        return Z(0) + hump * np.interp(t, [0, .03, .1, .22, .45, .62, .85, 1], [5.5, 8.2, 11.2, 13.2, 15.4, 16.1, 14.0, 11.6]) + lift
    cuts = [b0 + (b1 - b0) * t for t in (0, .03, .1, .22, .45, .62, .85, 1)]
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        for j, y0 in enumerate(np.arange(a0, a1, 8.9)): F.relief(p('#e2b74c', DARK), Q.intersection(rect(x0, y0, x1, min(y0 + 8.9, a1))).simplify(.05), roof, lambda u, w: roof(u, w, -.5))
    n = 14; st = (a1 - a0) / n
    for i in range(n):                                                                   # a white wedge across each bay, broad at the midway side
        w = a0 + (i + .5) * st
        for x0, x1 in zip(cuts, cuts[1:]): f = lambda x: .27 * st * (1 - .85 * (x - b0) / (b1 - b0)); F.relief(p('#ece9dd' if i < 9 else '#aeb2b4', DARK), Polygon([(x0, w - f(x0)), (x1, w - f(x1)), (x1, w + f(x1)), (x0, w + f(x0))]).intersection(Q.buffer(.05)), lambda u, w: roof(u, w, .16), lambda u, w: roof(u, w, -.2))
    F.relief(p('#dadcda', DARK), rect(b1 - 7.5, a1 - 26, b1 - 3.2, a1 - 4).intersection(Q), lambda u, w: roof(u, w, .9), lambda u, w: roof(u, w, -.3))
    # the awning and its masts along the midway, and the sign
    for W, h in walls(P, G):
        if W.N[0] > -.5 or h < 3: continue
        W.relief(p('#d79a4a'), rect(-h, 3.3, h, 4.4), 1.0, -.3); m = int(h / 1.6)
        for i in range(m): u = -h + (i + .5) * 2 * h / m; W.relief(p('#b94b35'), Polygon([(u - h / m, 3.3), (u + h / m, 3.3), (u, 4.4)]), 1.08, .9); rod(p(GREY), W.P(u, 0, 2.6), W.P(u, 8.0, 1.0), .12) if i % 2 == 0 else None
        if h > 20: strokes(W, p('#f0c54a', LIT), CAPS, 'BIG TOP', -3.5, 4.8, 2.0, .9, .2, .17, 1.5, 1.2)
    return p.models('Big Top')


def small_buildings():
    """The restaurant on the wharf, the Rotor's drum, the turret and shops, the offices, the stalls under the Wild Mouse."""
    K = park(); Z = lambda h: G + h; out = []
    p = Paint(seen=1.3); P = K.poly('luna_lounge'); slab(p('#3d4247', DARK), P.buffer(-.25, join_style='mitre'), G - 1, Z(6.9)); slab(p('#c8cbcc', DARK), P.buffer(.5, join_style='mitre'), Z(6.5), Z(6.8)); slab(p('#c8cbcc', DARK), P.buffer(.3, join_style='mitre'), Z(3.3), Z(3.6))
    slab(p('#2c3238', GLASS), P.buffer(-3.2, join_style='mitre'), Z(6.7), Z(8.0)); slab(p('#d3d6d6', DARK), P.buffer(-2.4, join_style='mitre'), Z(8.0), Z(8.25)); slab(p('#9a4a34', DARK), P.buffer(.02, join_style='mitre'), G - .5, Z(.9))
    for W, h in walls(P, G):
        if h < 1.5: continue
        n = max(1, int(2 * h / 1.3)); b = 2 * h / n
        for z0, z1 in ((1.0, 3.2), (3.8, 6.4)): W.box(p('#2e3a42', GLASS), -h + .1, h - .1, z0, z1, -.3, -.12)
        for i in range(n + 1): u = -h + i * b; W.box(p(WHITE), u - .05, u + .05, 3.6, 6.5, -.25, 0); W.box(p('#8a4a38' if i % 4 == 0 else '#6d7276'), u - (.18 if i % 4 == 0 else .05), u + (.18 if i % 4 == 0 else .05), .9, 3.3, -.25, .02)
        W.box(p(WHITE), -h, h, 4.55, 4.62, -.05, .05)
    out += p.models('Luna Lounge')
    p = Paint(seen=1.3); c = K.at(12.1, 17.9); turned(p('#ead6ae'), c, [(6.0, G - 1), (6.0, Z(6.6))], 12); turned(p('#b9bcbd', DARK), c, [(6.3, Z(6.6)), (6.3, Z(6.9)), (.1, Z(8.2))], 12)      # the Rotor, behind its painted front
    W = wall_of(K.at(8.6, 2.6), K.at(17.6, 4.6), G); W.box(p('#eddab2'), -W.half, W.half, -1, 8.3, -3.2, 0); W.box(p(RED), -W.half, W.half, 8.3, 8.6, -3.3, .1); W.box(p('#c23a2c'), 1.6, 1.75, .3, 8.3, 0, .1)
    strokes(W, p('#d0342a'), CAPS, 'ROTOR', -4.2, 5.2, 1.6, .85, .2, .16, .14, 0)
    for i, ch in enumerate('ROTOR'): strokes(W, p('#d0342a'), CAPS, ch, 2.5, 6.8 - 1.4 * i, 1.1, .7, .1, .12, .14, 0)
    out += p.models('Rotor')
    p = Paint(seen=1.3); c = K.at(-31.0, 60.5)                                            # the turret by the swings
    turned(p('#e0bd80'), c, [(1.95, G - 1), (1.75, Z(10.3))], 16)
    for a in range(3): T = np.linspace(a * 2.1, a * 2.1 + 5.6, 15); zz = np.linspace(1.0, 9.6, 15); q = [np.array([[c[0] + r * math.cos(t), c[1] + r * math.sin(t), Z(z + dz)] for r, dz in ((1.7, 0), (2.0, 0), (1.95, 1.1), (1.7, 1.1))]) for t, z in zip(T, zz)]; rings(p('#cf6a2c'), q)
    turned(p(CREAM), c, [(1.95, Z(10.3)), (1.95, Z(11.6))], 16); turned(p(RED), c, [(2.05, Z(11.6)), (2.05, Z(12.0))], 16); turned(p('#8b5a2c'), c, [(.6, Z(12.0)), (.6, Z(14.3))], 8); turned(p(TEAL), c, [(1.85, Z(14.3)), (2.1, Z(15.3))], 16); turned(p(WHITE), c, [(2.15, Z(15.3)), (2.15, Z(15.45))], 16)
    for k in range(8): t = k * np.pi / 4; q = c + 1.6 * np.array([math.cos(t), math.sin(t)]); turned(p(CREAM), q, [(.16, Z(12.0)), (.16, Z(14.3))], 6); q = c + 2.15 * np.array([math.cos(t), math.sin(t)]); turned(p('#c8352c', LIT), q, [(.05, Z(10.2)), (.22, Z(10.6)), (.22, Z(11.5)), (.05, Z(11.9))], 6)
    turned(p(RED), c, [(1.2, Z(15.45)), (.9, Z(15.9))], 12); turned(p(SILVER), c, [(.55, Z(15.75)), (1.3, Z(16.3)), (1.75, Z(17.3)), (1.7, Z(17.9)), (1.25, Z(18.6)), (.6, Z(19.0)), (.05, Z(19.1))], 18); rod(p(RED), pt(c, Z(19)), pt(c, Z(20.9)), .07)
    S = K.poly('shops'); F = Floor(*K.at(-36.5, 70.5), -22.0); F.relief(p('#e4ded0'), rect(-1.9, -8.5, 1.9, 8.5), Z(3.6), G - .5)          # the striped stalls along the midway
    for i in range(9): w = -8.5 + i * 17 / 9; F.relief(p(RED if i % 2 else WHITE), Polygon([(-2.4, w), (-2.4, w + 17 / 9), (2.2, w + 17 / 9), (2.2, w)]), lambda u, w_: Z(4.2) + .22 * (u - 2.2), lambda u, w_: Z(3.9) + .22 * (u - 2.2))
    slab(p('#cbbfa4', DARK), K.poly('administration'), G - 1, Z(6.2)); slab(p('#dfe1df', DARK), K.poly('administration').buffer(.3, join_style='mitre'), Z(6.2), Z(6.5))
    slab(p('#4a5b9a'), K.poly('hungry_horse').buffer(-.6, join_style='mitre'), G - .5, Z(2.9)); slab(p('#b9b2a2', DARK), K.poly('hungry_horse').buffer(-.3, join_style='mitre'), Z(2.9), Z(3.1)); out_ = p
    for i, a in enumerate(((-106, 198), )): gores([p('#e0a340'), p('#a4602c')], K.at(-104.4, 197.3), [(6.0, Z(2.9)), (.05, Z(5.0))], 16); rod(p(GREY), pt(K.at(-104.4, 197.3), G), pt(K.at(-104.4, 197.3), Z(4.8)), .2)
    return out + p.models('Luna Park shops')


# ------------------------------------------------------------------ the rides
def ferris_wheel():
    K = park(); p = Paint(seen=1.3); W = Wall(0, 0, 0, G); c = K.at(-47.4, 45.5); W = W.moved(turn=45 + 90); W.O = np.array([*c, G]); steel, red = p(STEEL), p('#a92c34'); body = ('#b8302c', '#2b62a8', '#2f8a4e'); hat = ('#d98a72', '#4f8fd0', '#46a06c')
    def car(q, k):
        b = q[:2]; z = q[2]; col = p(body[k % 3]); turned(p(hat[k % 3]), b, [(1.0, z - .45), (.95, z - .35), (.1, z - .05)], 8); turned(col, b, [(.55, z - 2.45), (.9, z - 2.2), (.95, z - 1.5)], 8); turned(p('#e6b932'), b, [(.5, z - 2.5), (.72, z - 2.34)], 8)
        for t in np.arange(8) * np.pi / 4: d = .9 * np.array([math.cos(t), math.sin(t)]); rod(steel, pt(b + d, z - 1.5), pt(b + d, z - .42), .05)
    big_wheel(W, 14.9, 18.2, 24, steel, p('#3a3c40'), car, half=.95)
    for d in (-1, 1):
        for u in (-.55, .55): rod(red, W.P(u, 6.6, d * 2.3), W.P(u * .6, 18.2, d * 1.9), .22)
        for z in np.arange(7.6, 18, 1.4): rod(red, W.P(-.5, z, d * 2.2), W.P(.5, z + 1.2, d * 2.1), .1); rod(red, W.P(-.5, z, d * 2.2), W.P(.5, z, d * 2.2), .1)
        W.box(red, -1.3, 1.3, 6.2, 6.7, d * 2.3 - .7, d * 2.3 + .7); W.prism(red, [(-.7, d * 1.9 - .5), (.7, d * 1.9 - .5), (.7, d * 1.9 + .5), (-.7, d * 1.9 + .5)], 18.0, 18.9, .2)
        for u in (-5.2, 5.2):
            for s in (0, 1.9): rod(red, W.P(u, -.5, d * (2.4 + s)), W.P(u * .18, 6.3, d * 2.3), .42)
    W.box(p('#8f9499', DARK), -7, 7, -.6, .5, -3.6, 3.6)
    return p.models('Ferris Wheel')


def swings_and_rounds():
    """Volaré, the carousel and the Tango Train."""
    K = park(); Z = lambda h: G + h; out = []
    p = Paint(seen=1.3); c = K.at(-28.2, 75.2); gores([p('#c9786a'), p('#e3c592')], c, [(5.9, Z(13.2)), (3.4, Z(14.3)), (1.3, Z(15.6)), (.05, Z(17.0))], 18); turned(p('#c02e28'), c, [(1.35, Z(15.6)), (.75, Z(16.1)), (.03, Z(17.6))], 12); turned(p('#e9bf3a', LIT), c, [(.34, Z(16.9)), (.02, Z(17.7))], 8)
    for i in range(18):                                                                   # the painted cornice
        t = (i + .5) * np.pi / 9; d = np.array([math.cos(t), math.sin(t)]); W = wall_of(c + 6.25 * np.array([math.cos(t - np.pi / 18), math.sin(t - np.pi / 18)]), c + 6.25 * np.array([math.cos(t + np.pi / 18), math.sin(t + np.pi / 18)]), G); h = W.half
        W.box(p('#2c4f93'), -h, h, 11.8, 13.3, -.4, 0); W.relief(p('#c8a250'), rect(-h, 11.8, h, 13.35).difference(rect(-h + .14, 11.98, h - .14, 13.15)), .1, 0); W.relief(p('#c8413a' if i % 2 else '#7fb6d6'), ellipse(0, 12.56, .55, .4, 10), .07, 0); W.box(p(BULB, LIT), -h, h, 11.7, 11.8, -.1, .12)
    turned(p('#8d3a33', DARK), c, [(5.9, Z(11.9)), (5.9, Z(13.15))], 18); turned(p('#e1c79a'), c, [(1.5, G), (1.5, Z(2.4)), (1.05, Z(3.0)), (1.05, Z(10.4)), (2.6, Z(11.9))], 12); turned(p('#7d6a55', DARK), c, [(9.3, G - .6), (9.3, Z(.55))], 24)
    for r, n in ((5.7, 24), (4.4, 16)):
        for k in range(n): t = k * 2 * np.pi / n; d = np.array([math.cos(t), math.sin(t)]); rod(p(GREY), pt(c + d * r, Z(2.4)), pt(c + d * r, Z(11.9)), .04); q = square(c + d * r, .25, math.degrees(-t)); rings(p('#c43a34'), [np.column_stack([q, np.full(4, z)]) for z in (Z(1.9), Z(2.1))])
    out += p.models('Volaré')
    p = Paint(seen=1.3); c = K.at(-25.2, 53.0); gores([p('#a8786e'), p('#efe9dc')], c, [(8.0, Z(4.2)), (5.0, Z(5.6)), (2.3, Z(8.0)), (.05, Z(10.9))], 20); turned(p('#9a3b34'), c, [(8.0, Z(3.7)), (8.0, Z(4.2))], 20); turned(p('#6d5a48', DARK), c, [(7.2, G - .5), (7.2, Z(.45))], 20)
    turned(p('#d9b25a'), c, [(1.9, Z(.4)), (1.9, Z(3.8))], 12); rod(p(WHITE), pt(c, Z(10.6)), pt(c, Z(12.3)), .08); out_ = ('#efe9dc', '#8a5a3a', '#3b3430', '#b98a5a')
    for r, n in ((6.3, 18), (4.8, 14), (3.4, 10)):
        for k in range(n): t = k * 2 * np.pi / n; horse(p, c + r * np.array([math.cos(t), math.sin(t)]), Z(1.0 + .25 * (k % 3)), math.degrees(-t), out_[k % 4], Z(3.8))
    out += p.models('Carousel')
    p = Paint(seen=1.3); c = K.at(-39.0, 95.6); turned(p('#6d5a48', DARK), c, [(9.3, G - .5), (9.3, Z(.5))], 28); gores([p('#e6c95a'), p('#ecd98c')], c, [(9.2, Z(5.6)), (8.9, Z(5.9)), (5.0, Z(7.2)), (.05, Z(7.9))], 28)
    turned(p('#d9793a'), c, [(9.3, Z(4.9)), (9.3, Z(5.6))], 28); turned(p(BULB, LIT), c, [(9.37, Z(5.2)), (9.37, Z(5.3))], 28); turned(p('#c9a24a'), c, [(2.2, Z(.4)), (2.2, Z(6.5))], 12); slab(p('#dca446'), K.poly('tango_roof'), Z(3.9), Z(4.1))
    for k in range(14): t = k * 2 * np.pi / 14; d = np.array([math.cos(t), math.sin(t)]); rod(p('#b9472f'), pt(c + d * 9.1, G), pt(c + d * 9.1, Z(5.2)), .2)
    for k in range(20): t = k * 2 * np.pi / 20; q = c + 6.9 * np.array([math.cos(t), math.sin(t)]); z = Z(.9 + .45 * math.sin(3 * t)); R = square(q, .95, math.degrees(-t), .9); rings(p(('#c2322c', '#2e5fa4')[k % 2]), [np.column_stack([R, np.full(4, zz)]) for zz in (z, z + .75)]); rod(p(GREY), pt(c + (q - c) * .3, Z(1.2)), pt(q, z + .4), .1)
    return out + p.models('Tango Train')


def horse(p, c, z, bearing, col, top):
    """A carousel horse, blocked out: barrel, neck, head, legs, on its brass pole."""
    F = Floor(*c, bearing); m = p(col); b = lambda u0, u1, w0, w1, z0, z1, k=1.0: rings(m, [F.P(np.array([u0, u1, u1, u0]) * s, np.array([w0, w0, w1, w1]), zz) for s, zz in ((1, z + z0), (k, z + z1))])
    b(-.17, .17, -.55, .55, 0, .42); b(-.1, .1, .42, .72, .3, .85, .7); b(-.09, .09, .6, 1.0, .68, .9); b(-.14, -.04, .3, .45, -.5, .05); b(.04, .14, .3, .45, -.5, .05); b(-.14, -.04, -.5, -.35, -.5, .05); b(.04, .14, -.5, -.35, -.5, .05)
    F2 = Floor(*c, bearing); rings(p('#b8322c'), [F2.P(np.array([-.2, .2, .2, -.2]), np.array([-.2, -.2, .2, .2]), zz) for zz in (z + .4, z + .5)]); rod(p('#caa24a'), pt(c, z - .6), pt(c, top), .05)


DIPPER, FRAME = '#e09a34', '#8c2733'
def big_dipper():
    """Intamin's single-rail coaster of 2021: two launches, a top hat over the northern yard, a spiral over the dodgems."""
    K = park(); p = Paint(seen=1.3); L = K.line('d37', 'd36', 'd41', 'd35', 'd38', 'd39', 'd47', 'd48', 'd49', 'd34'); q, d, T = spaced(L, 1.5, True); mark = lambda x, y: float(d[np.argmin(np.hypot(*(q - K.at(x, y)).T))])
    # along the line: the station and first launch over the dodgem hall, a rise and fall by Coney Island's end, the second launch, then the hills
    k = sorted([(0.0, 6.0), (mark(-44.2, 189.1), 6.0), (mark(-39.6, 199), 10.5), (mark(-42, 219), 4.2), (mark(-44.6, 261.2), 4.5), (mark(-46.7, 278.5), 25.0), (mark(-51.4, 262), 11.0), (mark(-55.3, 257.6), 6.0), (mark(-57.3, 279.5), 20.0), (mark(-54.8, 268.0), 6.6), (mark(-45.5, 250), 9.5)])
    s = mark(-45.5, 250); tail = [(s + 40, 5.4), (s + 62, 12.0), (s + 82, 9.0), (s + 102, 6.5)]; e = mark(-54.5, 200.5); tail = [t for t in tail if t[0] < e - 6] + [(e, 9.5), (mark(-46, 187), 13.0), (mark(-47.7, 203.0), 8.0), (T - 8, 6.2), (T, 6.0)]
    z = heights(d, k + tail); P = np.column_stack([q, G + z]); rail = p(DIPPER); sweep(rail, P, .5, .42, closed=True); e_, sd, u = sides(P, True)
    for i in range(0, len(P), 2): p(FRAME).beam(P[i] - sd[i] * .42 + u[i] * .2, P[i] + sd[i] * .42 + u[i] * .2, u[i], .07, .12)
    coney = K.poly('coney_island').buffer(1.0)
    from shapely import contains_xy
    def skip(a): return contains_xy(coney, a[0], a[1])
    posts(p(FRAME), P, G, 7, .42, out=.35, lean=.22, skip=skip, closed=True, foot=.3)
    i = int(np.argmin(np.hypot(*(q - K.at(-72.3, 195)).T)))                               # a train standing at the station
    for j in range(7): a = P[(i - 1 - j) % len(P)]; t = e_[(i - 1 - j) % len(P)]; R = Floor(*a[:2], math.degrees(math.atan2(t[0], t[1]))); rings(p('#b2242c'), [R.P(np.array([-.45, .45, .45, -.45]) * f, np.array([-.6, -.6, .6, .6]), a[2] + h) for f, h in ((1, .25), (.9, .95))])
    slab(p('#c9c4b8', DARK), K.poly('dodgems'), G - 1, G + 4.2); slab(p('#e6e6e2', DARK), K.poly('dipper_gate'), G + 8.6, G + 8.9)          # the dodgem hall, and the canopy over the platform
    for c in K.way['dipper_gate'][:-1]: rod(p(FRAME), pt(c, G + 4), pt(c, G + 8.7), .22)
    slab(p('#3f4f92'), K.poly('dodgem_canopy'), G + 3.4, G + 4.6)
    # the gatehouse: a blue storey, a cornice on posts, and the silver onion
    F = Floor(*K.at(-74.3, 181.6), -17.0); c = K.at(-74.3, 181.6); Z = lambda h: G + h; A = lambda a, b: F.P(np.array([-a, a, a, -a]), np.array([-b, -b, b, b]), 0)[:, :2]
    slab(p('#35518f'), Polygon(A(3.5, 5.6)), G - 1, Z(8.0)); slab(p(GOLD), Polygon(A(3.7, 5.8)), Z(8.0), Z(8.4)); slab(p(OCHRE), Polygon(A(3.6, 5.7)), Z(3.9), Z(4.2)); turned(p('#a8322c'), c, [(3.2, Z(14.4)), (3.35, Z(15.0))], 16); turned(p(TRIM), c, [(3.4, Z(15.0)), (3.4, Z(15.6))], 16)
    for a in np.arange(8) * np.pi / 4 + .39: v = c + 2.9 * np.array([math.cos(a), math.sin(a)]); rod(p('#a8322c'), pt(v, Z(8.3)), pt(v, Z(14.5)), .35)
    turned(p(SILVER), c, [(2.55, Z(15.6)), (3.1, Z(16.6)), (3.05, Z(17.5)), (2.4, Z(18.6)), (1.3, Z(19.4)), (.5, Z(19.9)), (.05, Z(20.6))], 20)
    for v in A(3.3, 5.4): turned(p(OCHRE), v, [(.38, Z(8.0)), (.38, Z(14.0))], 8); turned(p('#a8322c'), v, [(.65, Z(14.0)), (.6, Z(14.35)), (.16, Z(15.2)), (.04, Z(15.9))], 10)
    return p.models('Big Dipper')


def wild_mouse():
    """The wooden mouse of the 1960s: a white timber frame, the track folded back and forth along its top and down round its edge."""
    K = park(); p = Paint(seen=1.3); L = K.line('mouse_station', 'mouse_c', 'mouse_b', 'mouse_a'); q, d, T = spaced(L, 1.3, True); a = 7.0; b = a + 48; c = b + 68
    k = [(0, 3.9), (a, 3.9), (a + 6, 4.2), (b - 2, 11.8), (b + 20, 11.3), (b + 40, 10.6), (c, 9.8), (c + 14, 6.2), (c + 26, 8.4), (c + 44, 4.8), (c + 60, 7.4), (c + 78, 4.4), (c + 96, 6.4), (c + 116, 4.2), (c + 130, 4.8), (T, 3.9)]
    P = np.column_stack([q, G + heights(d, k)]); steel, wood = p('#8fa0ae'), p('#dfe0db'); track(steel, wood, P, .85, .1, 2, closed=True); sweep(wood, P, 1.3, .1, 0, -.2, True); sweep(p('#5d7f9f'), P, .05, .28, .72, .25, True)
    F = Floor(*K.at(-97.0, 170.5), -19.5); n = 12; zs = (3.1, 6.0, 8.9, 11.6); us, ws = np.linspace(-5.4, 5.4, 4), np.linspace(-20, 20, n + 1); A = lambda u, w, z: F.P(u, w, G + z)
    for i, w in enumerate(ws):
        for u in us: rod(wood, A(u, w, 0), A(u, w, 11.2 if w > -9 else 6.4), .22)
        for z in zs[:3]:
            if z < 6.5 or w > -9: rod(wood, A(us[0], w, z), A(us[-1], w, z), .16)
        if i == n: continue
        w1 = ws[i + 1]; hi = 3 if w > -9 else 1
        for u in (us[0], us[-1]): rod(wood, A(u, w, zs[hi]), A(u, w1, zs[hi]), .16)
        for u in (us[0], us[-1]):
            for j in range(hi): rod(wood, A(u, w, zs[j]), A(u, w1, zs[j + 1]), .12); rod(wood, A(u, w1, zs[j]), A(u, w, zs[j + 1]), .12); rod(wood, A(u, w, zs[j]), A(u, w1, zs[j]), .14)
    F.relief(p('#d8b944'), rect(3.6, -18, 5.0, 4), G + 4.5, G + 4.3)
    return p.models('Wild Mouse')


def hair_raiser():
    K = park(); p = Paint(seen=1.3); c = K.at(-80.8, 141.9); Z = lambda h: G + h; blue = p('#2f78ac'); lattice(blue, c, G - .5, Z(37.0), .85, 1.75, .2, .1); turned(p('#6a4a3a', DARK), c, [(2.9, G - .5), (2.9, Z(.5))], 12)
    turned(p('#dca030'), c, [(1.35, Z(36.2)), (1.6, Z(37.0)), (1.6, Z(37.4))], 12); turned(p('#26304a'), c, [(1.0, Z(37.4)), (.9, Z(38.0))], 12)
    for t in np.arange(8) * np.pi / 8: q = np.linspace(0, 2 * np.pi, 16, endpoint=False); r = np.stack([[[c[0] + (1.25 + a) * math.cos(x) * math.cos(t), c[1] + (1.25 + a) * math.cos(x) * math.sin(t), Z(39.2) + (1.25 + a) * math.sin(x)] for a in (-.04, .04)] for x in q]); o = np.array([-math.sin(t), math.cos(t), 0]) * .04; rings(p('#e8eef2', LIT), np.stack([r[:, 0] - o, r[:, 1] - o, r[:, 1] + o, r[:, 0] + o], 1), True)
    turned(p('#d2622c'), c, [(1.5, Z(3.0)), (2.5, Z(3.5)), (2.3, Z(4.2)), (1.3, Z(4.6))], 12); turned(p('#26304a'), c, [(2.45, Z(1.5)), (2.45, Z(3.0))], 12)
    return p.models('Hair Raiser')


def north_end():
    """Boomerang, Sledgehammer, Little Nipper and the children's rides beyond Coney Island."""
    K = park(); Z = lambda h: G + h; out = []
    p = Paint(seen=1.3); q, d, T = spaced(K.line('boom_a', 'boom_b'), 1.5); mark = lambda x, y, lo=0: float(d[lo:][np.argmin(np.hypot(*(q[lo:] - K.at(x, y)).T))]); n = len(q)
    z = heights(d, [(0, 12.6), (6, 12.0), (30, 3.2), (52, 3.0), (72, 7.0), (84, 8.8), (102, 4.6), (120, 7.4), (136, 5.2), (150, 4.0), (T - 8, 15.2), (T, 16.0)]); P = np.column_stack([q, G + z]); track(p(DIPPER), p('#e3b84a'), P, .9, .13, 2, p(DIPPER)); posts(p('#d9d3c0'), P, G, 6, .3, lean=.2)
    i = np.where(d > T - 30)[0]; C = P[i] + [-1.3, 0, -.3]; sweep(p('#e2c23c'), C, 1.3, .12)                                     # the catwalk between the two spikes
    slab(p('#e9e9e5', DARK), K.poly('boomerang'), Z(5.0), Z(5.4)); slab(p('#c9a24a'), K.poly('boomerang').buffer(-.8, join_style='mitre'), G - .5, Z(1.3))
    for c in square(np.array(K.poly('boomerang').centroid.coords[0]), 3.2, -7, 6.2): rod(p('#b9472f'), pt(c, G), pt(c, Z(5.1)), .25)
    out += p.models('Boomerang')
    p = Paint(seen=1.3); c = K.at(-68.1, 272.6); steel = p('#4f9f98'); dark = p('#30363a'); ax = pt(c, Z(14.0)); F = Floor(*c, -2.0)   # a pendulum between raking legs
    for u in (-1, 1):
        for w in (-1, 1): rod(steel, F.P(u * 6.6, w * 8.0, G - .5), F.P(u * 2.2, 0, Z(14.0)), .6)
        rod(steel, F.P(u * 2.4, 0, Z(14)), F.P(u * 1.0, 0, Z(14)), .9)
    rod(steel, ax, pt(c, Z(3.2)), .55); rod(steel, ax, pt(c, Z(16.6)), .5); turned(dark, c, [(.9, Z(16.4)), (.9, Z(17.4))], 8); turned(p('#3f8f9a'), c, [(.6, Z(1.9)), (1.1, Z(3.4))], 10)
    for k in range(10): t = k * np.pi / 5; v = c + 3.1 * np.array([math.cos(t), math.sin(t)]); rod(steel, pt(c, Z(2.6)), pt(v, Z(2.6)), .2); R = square(v, .55, math.degrees(-t), .4); rings(p('#26282c' if k % 2 else '#2f6fae'), [np.column_stack([R, np.full(4, x)]) for x in (Z(1.7), Z(3.3))])
    slab(p('#cfd2d2', DARK), Polygon(square(c, 7.2, -2, 9.4)).intersection(Polygon(ngon(c, 8.6, 6, .5))), G - .5, Z(.8)); out += p.models('Sledgehammer')
    p = Paint(seen=1.3); q, d, T = spaced(K.line('nipper_a', 'nipper_b'), 1.2, True); z = heights(d, [(0, 1.2), (8, 1.1), (T * .38, 3.0), (T * .55, 1.3), (T * .75, 2.4), (T, 1.2)]); P = np.column_stack([q, G + z]); track(p('#3f74b4'), p('#a9c0d4'), P, .7, .1, 2, p('#3f74b4'), closed=True, deep=.25); posts(p('#dfe3e6'), P, G, 3, .16, closed=True, foot=.3)
    slab(p('#e9e9e5', DARK), Polygon(square(K.at(-73, 297.4), 4.6, -72, 2.0)), Z(2.9), Z(3.2)); [rod(p(GREY), pt(v, G), pt(v, Z(3)), .15) for v in square(K.at(-73, 297.4), 4.2, -72, 1.6)]
    out += p.models('Little Nipper')
    p = Paint(seen=1.3); c = K.at(-89.4, 305.3)                                            # Cloud Nine: balloons round a mast, in a ring of purple and blue
    for k in range(16): t = np.array([k, k + 1]) * np.pi / 8; v = np.array([[c[0] + r * math.cos(a), c[1] + r * math.sin(a)] for r, a in ((4.9, t[0]), (7.3, t[0]), (7.3, t[1]), (4.9, t[1]))]); slab(p(('#5a3f8c', '#8fb0d8')[k % 2]), Polygon(v), G - .3, Z(.35 + .25 * (k % 2)))
    turned(p('#d9dbe0'), c, [(4.4, G - .3), (4.4, Z(.4))], 20); turned(p('#e9d38c'), c, [(.7, G), (.5, Z(4.2)), (1.3, Z(4.8)), (1.0, Z(5.9)), (.05, Z(6.6))], 12)
    for k in range(8): t = k * np.pi / 4; v = c + 2.9 * np.array([math.cos(t), math.sin(t)]); z = 1.0 + .9 * (k % 2); rod(p(WHITE), pt(c, Z(3.4)), pt(v, Z(z + 1.6)), .14); turned(p(('#b48ccc', '#ead37a', '#e7a0b4', '#9cc8e2')[k % 4]), v, [(.3, Z(z + 1.3)), (.9, Z(z + 2.0)), (.85, Z(z + 2.7)), (.1, Z(z + 3.2))], 10); turned(p('#a06c3c'), v, [(.5, Z(z)), (.6, Z(z + .7))], 8)
    out += p.models('Cloud Nine')
    p = Paint(seen=1.3); c = K.at(-86.9, 281.6); gores([p('#3f9170'), p('#4aa27e')], c, [(4.0, Z(3.3)), (2.0, Z(4.3)), (.05, Z(5.0))], 8, .39); turned(p('#2f6f58'), c, [(.5, G), (.5, Z(3.6))], 8); turned(p('#8a7a5c', DARK), c, [(6.4, G - .4), (6.4, Z(.3))], 20)
    for k in range(6): t = k * np.pi / 3 + .2; v = c + 4.6 * np.array([math.cos(t), math.sin(t)]); rod(p('#3f9170'), pt(c, Z(1.0)), pt(v, Z(1.1)), .22); turned(p('#62b64a'), v, [(.5, Z(.6)), (.95, Z(1.1)), (.8, Z(1.7)), (.3, Z(2.0))], 8)
    out += p.models('Freaky Frogs')
    p = Paint(seen=1.3); c = K.at(-87.4, 266.9)                                            # Loopy Lighthouse
    for k in range(6): turned(p(RED if k % 2 else WHITE), c, [(1.15 - .09 * k, Z(1.1 * k) if k else G - .4), (1.06 - .09 * k, Z(1.1 * k + 1.1))], 10)
    turned(p('#f6e3a0', LIT), c, [(.5, Z(6.6)), (.5, Z(7.3))], 8); turned(p(RED), c, [(.85, Z(7.3)), (.05, Z(8.3))], 10); turned(p('#3c6ea8'), c, [(1.9, Z(1.0)), (1.9, Z(1.7))], 12); turned(p('#8a7a5c', DARK), c, [(3.6, G - .4), (3.6, Z(.3))], 16); out += p.models('Loopy Lighthouse')
    p = Paint(seen=1.3); F = Floor(*K.at(-77.9, 251.7), 84.0)                              # Silly Sub: a yellow submarine on two cranks
    rings(p('#e9b52e'), [F.P(r * np.cos(np.arange(8) * np.pi / 4) * .8, w, Z(2.3) + r * np.sin(np.arange(8) * np.pi / 4) * .8) for r, w in ((.3, -3.0), (1.0, -2.2), (1.25, 0), (1.0, 2.2), (.3, 3.0))]); turned(p('#d9642c'), F.P(0, .2, 0)[:2], [(.5, Z(3.1)), (.45, Z(4.2))], 8)
    for w in (-1.5, 1.5): rod(p('#3c6ea8'), F.P(0, w, G), F.P(0, w + .5, Z(2)), .3)
    F.relief(p('#4a8fc4'), rect(-1.9, -3.8, 1.9, 3.8), Z(.35), G - .3); out += p.models('Silly Sub')
    p = Paint(seen=1.3); W = Wall(0, 0, 0, G).moved(turn=80); W.O = np.array([*K.at(-68.0, 292.3), G])                                    # Bug: a small wheel
    big_wheel(W, 2.4, 3.4, 6, p(WHITE), p('#7a4a9c'), lambda v, k: turned(p(('#c8384a', '#e6c23a', '#4aa05a')[k % 3]), v[:2], [(.35, v[2] - 1.1), (.55, v[2] - .7), (.5, v[2] - .2), (.1, v[2])], 8), half=.6, rings_at=(1.0,), cross=False)
    for d_ in (-.9, .9):
        for u in (-1.5, 1.5): rod(p('#7a4a9c'), W.P(u, 0, d_), W.P(0, 3.4, d_), .18)
    slab(p('#b9bcbe', DARK), K.poly('shelter'), Z(2.9), Z(3.2)); [rod(p(GREY), pt(v, G), pt(v, Z(3)), .18) for v in K.way['shelter'][:-1]]
    return out + p.models('The Bug')


def luna_park():
    return (gate() + crystal_palace() + coney_island() + big_top() + small_buildings() + ferris_wheel() + swings_and_rounds() + big_dipper() + wild_mouse() + hair_raiser() + north_end())
