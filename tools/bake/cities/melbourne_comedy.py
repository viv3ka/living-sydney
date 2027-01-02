"""The Comedy Theatre, Exhibition and Lonsdale Streets, Melbourne (Albion Walkley, 1928), hand-built as painted pieces (cities/painted.py), the carving over its stage door
drawn by the app as a picture (pictures.py).

A Florentine palace with Spanish notes, across the street from Her Majesty's: mottled brown brick over a base of coursed stone, five tall arched windows in frames of buff stone with little
iron balconies, two great cartouches, a band of dark brick laid in lozenges under a deep painted eave, and a low top floor under a tiled roof. Toward the south end three small arches
stand on barley-sugar columns over the stage door, in whose round head two boys hold up a lyre between the masks of comedy and tragedy.

Sources
  City of Melbourne, 3D Point Cloud 2018, and 2023 building footprints, structure 800611 (both CC BY 4.0): the plan, the front's line, the eave, the roofs, the awning, the street.
  Photographs on Wikimedia Commons: "AUS Melbourne, Central Business District, Exhibition Street 006" (2023), squared up on the front's surveyed width and height, and "001" for the lamps under the
    awning; "ComedyTheatreMelbournefresco1" and "ComedyTheatreMelbournewindows" for the stage door and the small arches; "Comedy Theatre in December 2012" for the corner.

Measured: widths and levels on the front to about 0.15 m, and then all of it raised 0.6 m to stand on the map's street. Estimated: how far parts stand out; the three middle windows over the awning, hidden by signs, drawn as those beside them; the
Lonsdale Street side beyond its corner; the back. Left out: the show's signs, on the awning and over it, and the planters of 2023.
"""
import math, os
import numpy as np
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, box as rect
from pictures import Canvas, Place, hang
from cities.painted import Paint, DARK, GLASS, LIT, BRICK, MIXEDBRICK
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import stem, leaf, berry, curl, letters
from cities.melbourne_little_bourke import skin, sash, ring, moulding, head, settle
from cities.melbourne_cohen_place import limb, blob
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.970166, -37.810252, 340.2            # the middle of the surveyed plan; +a runs up Exhibition Street to the north, +b east, away from it
FRONT, MID, H = -21.0, -1.3, 15.15                       # the front's line, its middle, and half its width
STREET = 22.8
_F = Frame(LON, LAT, AXIS); _at = lambda b, a: tuple((_F.O + _F.B * b + _F.A * a)[:2])
LIFT = .6                                                # the map's street is about a metre higher here than the survey's: the front is raised by this, and its foot drawn in by the rest
ROW = 35
DOOR = 13.35                                             # the stage door's middle, from the front's, to the south
PLACES = [Place('lyre and masks', _at(FRONT, MID - DOOR), 26.42 + LIFT, .04)]


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_comedy.png'))); c = Canvas(2.3, 1.15, 150, '#b09a73', .5)
    c.labels(im, -1.15, 1.15, 900, {1: '#7d6a4d', 2: '#9c8762', 3: '#b9a37b', 4: '#d2bf98'}, {1: 0, 2: .35, 3: .65, 4: 1}); return {'lyre and masks': c}


def twisted(m, X, u, d, r, z0, z1, n=6, turns=2.6):
    """A barley-sugar column on a base, with a small leafy capital."""
    k = 13; rings = [[X.P(u + r * (1 + .22 * math.cos(3 * (t - 2 * math.pi * turns * i / k))) * math.cos(t), z0 + .12 + (z1 - z0 - .42) * i / k, d + r * (1 + .22 * math.cos(3 * (t - 2 * math.pi * turns * i / k))) * math.sin(t)) for t in np.arange(9) * 2 * math.pi / 9] for i in range(k + 1)]; loft(m, rings)
    X.box(m, u - r * 1.5, u + r * 1.5, z0, z0 + .14, d - r * 1.5, d + r * 1.5); X.box(m, u - r * 1.9, u + r * 1.9, z1 - .08, z1, d - r * 1.9, d + r * 1.9); loft(m, [[X.P(u + q * math.cos(t), z, d + q * math.sin(t)) for t in np.arange(8) * math.pi / 4] for q, z in ((r, z1 - .32), (r * 1.15, z1 - .28), (r * 1.05, z1 - .2), (r * 1.7, z1 - .07))])
    for e in (-1, 1): stem(m, X, [(u + e * (r * 1.5 + x), z1 - .16 + y) for x, y in curl(0, 0, .07, 90, e * 1., 5)], [.04, .03], d + r, .05)


def cartouche(m, shade, X, u, z):
    """An oval shield with a raised boss, in a frame of scrolls."""
    o = lambda a, b, n=16: [(u + a * math.sin(t) * (1 - .18 * (math.cos(t) < 0) * -math.cos(t)), z + b * math.cos(t)) for t in np.arange(n) * 2 * math.pi / n]
    X.relief(m, Polygon(o(.62, .98)), .1, -.1); X.relief(shade, Polygon(o(.5, .84)), .14, .0); blob(m, X, (u, z - .02, .08), (.4, .68, .16), 12, 6)
    for e in (-1, 1):
        for x, y, r, a, t in ((.5, .72, .17, 200, 1.1), (.58, .22, .13, 90, -1.1), (.5, -.3, .14, 90, 1.1), (.28, -.74, .13, 200, -1.0), (.2, .98, .15, -60, 1.1)): stem(m, X, [(u + e * (x + p), z + y + q) for p, q in curl(0, 0, r, a, t, 7)], [.09, .05], .1, .09)
    blob(m, X, (u, z + 1.02, .12), (.13, .12, .12), 8, 4); leaf(m, X, (u, z - .8), (u, z - 1.12), .2, .1, .1)


def comedy():
    F = _F; p = Paint(seen=1.2); X = F.wall(FRONT, MID, 'W'); brick, stone, buff, shade, darkb = p('#9a8468', MIXEDBRICK), p('#c2b8a5'), p('#b09c7d'), p('#8f7c5f'), p('#5d4a3a', DARK); green, red, glass, iron = p('#4d6157'), p('#8a5245'), p('#333d42', GLASS), p('#3a3029', DARK); dark, tile, roof = p('#2b2622', DARK), p('#9c5e48', DARK), p('#8b8d8c', DARK); old = p('#8c5646', BRICK); pair = (-1, 1)
    N0, N1 = MID - H, MID + H; B = lambda m, b0, b1, a0, a1, z0, z1: F.block(m, (b0, b1, a0, a1), z0, z1)
    def hull(m, pts): v = np.array([F.O + F.B * b + F.A * a + UP * z for b, a, z in pts]); m.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])))
    # ---------------------------------------------------------------- behind: the range on the street, the auditorium, the stage tower
    B(brick, FRONT + 2.6, -13.0, N0, N1 - .45, STREET - 1, 39.2); [B(brick, FRONT + .5, FRONT + 2.6, a, b, z, 39.2) for a, b, z in ((N0, MID - 4.15, STREET - 1), (MID + 4.15, N1 - .45, STREET - 1), (MID - 4.15, MID + 4.15, 25.7))]; B(old, -13.0, 8.1, -12.9, 13.9, STREET - 1, 36.2); hull(roof, [(-13, -12.9, 36.1), (8.1, -12.9, 36.1), (8.1, 13.9, 36.1), (-13, 13.9, 36.1), (-13, -1, 38.6), (8.1, -1, 38.6), (8.1, 2, 38.6), (-13, 2, 38.6)]); B(old, 6.5, 19.2, -16.2, 14.0, STREET - 1, 36.3); B(old, 8.1, 19.2, -12, 9.6, 36, 43.0); hull(roof, [(8.0, -12.1, 42.9), (19.3, -12.1, 42.9), (19.3, 9.7, 42.9), (8.0, 9.7, 42.9), (13.3, -12.1, 45.2), (14.0, -12.1, 45.2), (14.0, 9.7, 45.2), (13.3, 9.7, 45.2)]); B(old, 11.1, 16.1, 3.3, 9.6, 43, 48.5)
    # ---------------------------------------------------------------- the front's openings
    five, top, attic = (-6.85, -3.4, 0., 3.4, 6.85), (-11.65, -6.82, -3.4, 0., 3.4, 6.85, 11.7), (-11.1, -6.7, -3.45, -.08, 3.25, 6.45, 10.75); sq = lambda c, h, a, b: [(c + h, a), (c + h, b), (c - h, b), (c - h, a)]
    W_top, W_five, W_low = [sq(c, .64, 36.02, 37.66) for c in top], [sq(c, .86, 31.5, 33.95) for c in five], [sq(c, .64, 28.0, 29.8) for c in five]; W_pair = [sq(-12.3, .52, 28.05, 30.35), sq(-11.03, .52, 28.05, 30.35)]; arches = [head(c, .6, 28.62, 30.8, .6, 11) for c in (10.35, 11.8, 13.25)]
    skin(brick, X, -H, H, 26.7, 38.0, W_top + W_five + W_low + W_pair + arches + [[(DOOR + 1.2, 26.7)] + [(DOOR + 1.3 * math.cos(t), 26.35 + 1.3 * math.sin(t)) for t in np.radians(np.linspace(16, 164, 11))] + [(DOOR - 1.2, 26.7)]], 0, -.45); X.box(dark, -H + .1, H - .1, 26.8, 38, -.75, -.5)
    for h in W_top + W_low + W_pair: a, b = h[0][1], h[1][1]; c = (h[0][0] + h[2][0]) / 2; w = h[0][0] - c; sash(green, glass, X, h, -.22, [(c - w, a + (b - a) * t - .02, c + w, a + (b - a) * t + .02) for t in (.33, .66)] + [(c - .02, a, c + .02, b)], .05)
    X.box(buff, -H - .03, H + .03, 36.12, 36.28, -.1, .07); X.box(shade, -H - .02, H + .02, 27.9, 28.02, -.1, .07) if False else None
    for a, b in zip([-H] + [c + .78 for c in top], [c - .78 for c in top] + [H]):          # lozenges of dark brick between the top windows, each a stepped band a header wide
        w = b - a
        if w < .6: continue
        n = max(1, round(w / 1.15)); k = w / n
        for i in range(n):
            for s in pair:
                for j in range(7): t = (j + .5) / 7; X.box(darkb, a + k * (i + .5 + s * .5 * (t - 0)) - .06 if t < .5 else a + k * (i + .5 + s * .5 * (1 - t)) - .06, a + k * (i + .5 + s * .5 * (t - 0)) + .06 if t < .5 else a + k * (i + .5 + s * .5 * (1 - t)) + .06, 36.45 + 1.15 * j / 7, 36.45 + 1.15 * (j + 1) / 7 - .01, -.02, .02)
    # ---------------------------------------------------------------- the five tall windows: a stone frame, a round panel with a wreathed shield, a ring of long voussoirs, a balcony
    for c in five:
        A = lambda r: [(c + r * math.cos(t), 34.1 + r * math.sin(t)) for t in np.radians(np.linspace(0, 180, 15))]; f = lambda r: [(c + r, 31.5)] + A(r) + [(c - r, 31.5)]
        X.relief(buff, Polygon([(c + .98, 33.95)] + A(.98) + [(c - .98, 33.95)]), -.06, -.3); ring(buff, X, [(c + .86, 31.5), (c + .86, 33.95), (c - .86, 33.95), (c - .86, 31.5)], f(.98), .0, -.3); ring(buff, X, f(.98), f(1.12), .1, -.2); ring(shade, X, f(1.12), f(1.2), .05, -.2); X.box(buff, c - .98, c + .98, 33.92, 34.1, -.2, .09)
        n = 13
        for i in range(n): t0, t1 = [math.pi * (i + q) / n for q in (.02, .98)]; k = 1.66 if i % 2 == 0 else 1.6; X.relief(buff if i % 2 else shade, Polygon([(c + r * math.cos(t), 34.1 + r * math.sin(t)) for r, t in ((1.2, t0), (k, t0), (k, t1), (1.2, t1))]), .035, -.2)
        for e in pair: X.box(buff, *sorted((c + e * 1.2, c + e * 1.62)), 33.52, 34.08, -.2, .035)
        for t in np.arange(12) * math.pi / 6: berry(shade, X, c + .3 * math.cos(t), 34.55 + .3 * math.sin(t), .075, -.05, .07, 5)
        X.relief(buff, Polygon([(c - .17, 34.74), (c + .17, 34.74), (c + .17, 34.5), (c, 34.3), (c - .17, 34.5)]), .02, -.1)
        sash(red, glass, X, sq(c, .86, 31.5, 33.95), -.2, [(c - .035, 31.5, c + .035, 33.95), (c - .86, 33.25, c + .86, 33.33)] + [(c - .86, z, c + .86, z + .03) for z in (32.1, 32.65)], .08)
        loft(buff, [[X.P(c + x, z, d) for x, d in ((-w, -.1), (w, -.1), (w, o * .6), (w - .25, o), (-w + .25, o), (-w, o * .6))] for z, w, o in ((30.35, 1.0, .25), (30.5, 1.15, .42), (30.62, 1.33, .6), (30.76, 1.36, .66), (30.84, 1.36, .66))])
        for u in np.linspace(-1.2, 1.2, 13): X.box(iron, c + u - .012, c + u + .012, 30.84, 31.55, .6, .624)
        for e in pair: [X.box(iron, c + e * 1.28 - .012, c + e * 1.28 + .012, 30.84, 31.55, d, d + .024) for d in (.1, .28, .46, .6)]; X.box(iron, *sorted((c + e * 1.26, c + e * 1.3)), 31.52, 31.57, 0, .63); blob(iron, X, (c + e * 1.28, 31.62, .61), (.05, .07, .05), 6, 3); stem(iron, X, [(c + e * (1.1 + x), 31.2 + y) for x, y in curl(0, 0, .1, 90, e * 1., 5)], [.03, .02], .62, .02)
        X.box(iron, c - 1.3, c + 1.3, 31.52, 31.57, .59, .64); X.box(iron, c - 1.3, c + 1.3, 30.95, 30.98, .6, .63)
    for e in pair: cartouche(buff, shade, X, e * 11.75, 34.35)
    # ---------------------------------------------------------------- the pair of lights under one shallow arch, and the three small arches on twisted columns
    X.relief(buff, Polygon([(-12.95, 30.42), (-12.95, 30.95)] + [(-11.66 + 1.29 * math.cos(t), 30.95 + .34 * math.sin(t)) for t in np.radians(np.linspace(175, 5, 9))] + [(-10.37, 30.95), (-10.37, 30.42)] + [(-11.66 + 1.05 * math.cos(t), 30.42 + .25 * math.sin(t)) for t in np.radians(np.linspace(5, 175, 9))]), .06, -.3); twisted(buff, X, -11.66, .02, .1, 28.05, 30.45); X.box(buff, -12.95, -10.4, 27.92, 28.06, -.3, .12)
    for c, h in zip((10.35, 11.8, 13.25), arches):
        X.relief(brick, Polygon(h), -.22, -.4); ring(darkb, X, h[1:-1], head(c, .78, 28.62, 30.8, .8, 11)[1:-1], .03, -.1); X.box(glass, c - .3, c + .3, 29.0, 30.2, -.24, -.18); [X.box(iron, c + x - .012, c + x + .012, 28.95, 30.3, -.12, -.1) for x in (-.24, -.12, 0, .12, .24)]; [X.box(iron, c - .3, c + .3, z, z + .03, -.13, -.1) for z in (29.1, 30.1)]; [stem(iron, X, [(c + s * (.14 + x), 30.28 + y) for x, y in curl(0, 0, .09, 200 if s > 0 else -20, s, 5)], [.025, .02], -.12, .02) for s in pair]; X.box(buff, c - .36, c + .36, 28.9, 29.0, -.3, -.12)
    for u in (11.07, 12.53): twisted(buff, X, u, .0, .1, 28.55, 30.85)
    for q in ([(9.2, 27.9), (11.6, 27.9), (11.75, 28.0), (11.9, 28.3), (12.1, 28.45), (H + .02, 28.45), (H + .02, 28.58), (12.05, 28.58), (11.8, 28.45), (11.62, 28.1), (11.5, 28.03), (9.2, 28.03)], [(-H - .02, 27.9), (9.2, 27.9), (9.2, 28.03), (-H - .02, 28.03)]): X.relief(buff, Polygon(q), .07, -.1)
    # ---------------------------------------------------------------- the stone base in courses, its doors, and the stage door's arch
    hb = H + .18; base = [sq(-10.1, .68, STREET, 24.95), sq(-12.3, .55, 23.9, 25.0), sq(-6.4, .26, 23.75, 24.7), sq(6.4, .26, 23.75, 24.7), sq(10.25, .68, STREET, 24.95), sq(0, 4.1, STREET, 25.6), head(DOOR, 1.3, STREET, 26.35, 1.3, 15)]; skin(stone, X, -hb, hb, STREET - .8, 26.75, base, .16, -.45); skin(stone, X, 11.5, hb, 26.75, 28.0, [base[-1]], .16, -.3, [(DOOR + 1.72 * math.cos(t), 26.4 + 1.6 * math.sin(t)) for t in np.radians(np.linspace(12, 168, 13))])
    for z in np.arange(23.25, 26.2, .46):          # the joints of the courses, cut in
        xs = [-hb] + [v for h in sorted(base, key=lambda h: min(x for x, _ in h)) for v in (min(x for x, _ in h), max(x for x, _ in h)) if min(y for _, y in h) < z < max(y for _, y in h)] + [hb]; [X.box(shade, a + .02, b - .02, z, z + .03, .1, .168) for a, b in zip(xs[::2], xs[1::2])]
    X.box(stone, -hb - .04, 11.6, 26.3, 26.42, .1, .24); X.box(stone, -hb - .08, 11.6, 26.66, 26.8, -.1, .3); X.box(stone, -hb - .03, hb + .03, STREET - .8, 23.2, .1, .22) if False else None
    oak = p('#74523f')
    for c, z1 in ((-10.1, 24.95), (10.25, 24.95)): X.box(oak, c - .66, c + .66, STREET, z1, -.3, -.12); [X.box(p('#643a26'), c + s * .33 - .2, c + s * .33 + .2, a, b, -.13, -.1) for s in pair for a, b in ((23.1, 23.7), (23.85, 24.7))]; ring(stone, X, sq(c, .68, STREET, z1), sq(c, .86, STREET, z1 + .2), .24, .0)
    for c, h, a, b in ((-12.3, .55, 23.9, 25.0), (-6.4, .26, 23.75, 24.7), (6.4, .26, 23.75, 24.7)): X.box(glass, c - h, c + h, a, b, -.2, -.1); [X.box(iron, x - .015, x + .015, a, b, -.06, -.03) for x in np.linspace(c - h, c + h, max(3, int(h / .1)))]
    D = DOOR; arc_ = lambda r, k=1.: [(D + r, 26.35)] + [(D + r * math.cos(t), 26.35 + r * k * math.sin(t)) for t in np.radians(np.linspace(0, 180, 17))] + [(D - r, 26.35)]; ring(stone, X, arc_(1.3)[1:-1], arc_(1.66)[1:-1], .28, -.1); ring(shade, X, arc_(1.3)[1:-1], arc_(1.36)[1:-1], .3, .2)
    X.relief(stone, Polygon(arc_(1.3)), -.06, -.4); X.relief(hang(p, ROW), Polygon([(D + 1.12 * math.cos(t), 26.43 + 1.06 * math.sin(t)) for t in np.radians(np.linspace(0, 180, 15))]), .0, -.2); X.box(stone, D - 1.3, D + 1.3, 26.2, 26.42, -.4, .1); X.box(stone, D - 1.3, D + 1.3, 24.75, 26.2, -.4, -.12); [X.box(dark, D + s * .62 + x - .035, D + s * .62 + x + .035, 25.4, 25.95, -.13, -.11) for s in pair for x in (-.13, 0, .13)]; [X.moved(u=D + s * 1.12, turn=90).relief(stone, Polygon([(.1, 26.2), (-.14, 26.2), (-.1, 26.02), (.1, 25.9)]), .15, -.15) for s in pair]
    X.box(oak, D - 1.28, D + 1.28, STREET, 24.75, -.4, -.2); [X.box(p('#643a26'), D + x - .25, D + x + .25, a, b, -.21, -.17) for x in (-.95, -.32, .32, .95) for a, b in ((23.0, 23.5), (23.6, 24.1), (24.2, 24.65))]
    # the way in: bronze doors, eight of them, under a lit panel; posters' frames, and the awning with its zigzags of bulbs
    bronze, bulb, warm = p('#8c5a3c'), p('#ffdf9a', LIT), p('#b89a6c'); X.box(warm, -4.1, 4.1, 25.0, 25.6, -2.2, -1.2); X.box(dark, -4.1, 4.1, STREET, 25.6, -2.4, -2.1); X.box(stone, -4.1, 4.1, STREET - .6, STREET + .1, -2.3, .2)
    for i in range(8): c = -3.6 + 1.03 * i; X.box(bronze, c - .48, c + .48, STREET + .1, 24.95, -2.15, -2.0); X.box(glass, c - .3, c + .3, STREET + .5, 24.6, -2.02, -1.96); X.box(p('#cda77b'), c - .46, c + .46, 23.75, 23.8, -2.0, -1.9)
    for e in pair: X.box(stone, *sorted((e * 4.1, e * 4.12)), STREET, 25.6, -2.2, 0)
    cream, soffit = p('#cbbd9e'), p('#c49c5f'); E = 3.85; X.box(soffit, -9.1, 9.0, 26.0, 26.12, 0, E - .1); X.box(cream, -9.2, 9.1, 26.1, 26.9, E - .14, E); [X.box(cream, *sorted((e * 9.1 - .05 * (e > 0), e * 8.95 - .05)), 26.1, 26.9, 0, E - .1) for e in pair]; X.box(cream, -9.25, 9.15, 26.85, 26.95, 0, E + .06); X.box(cream, -3.2, 3.2, 26.0, 27.05, E - .1, E + .1); X.relief(cream, Polygon([(-3.3, 27.05), (3.3, 27.05), (0, 27.35)]), E + .1, E - .1); X.box(shade, -9.2, 9.1, 26.06, 26.14, E - .1, E + .05)
    panels = p('#e7e0cc', LIT); [X.box(panels, c - .95, c + .95, 26.35, 26.7, E - .02, E + .012) for c in (-8.1, -6.0, -4.2, 4.2, 6.0, 8.0)]; [X.box(panels, c - .9, c + .9, 26.35, 26.72, E + .08, E + .112) for c in (-2.0, 0, 2.0)]
    for i in range(26):
        for k in range(3): u = -8.6 + 17.2 * i / 25; blob(bulb, X, (u, 25.95, .55 + 1.1 * k + .8 * abs((i / 3.) % 2 - 1)), (.055, .05, .055), 5, 3)
    for s in (-8.7, 8.6): limb(iron, X, [(s, 28.9, .05), (s, 26.95, 3.1)], [.03, .03], 5)
    letters(p('#5a4632'), lambda x: X.moved(u=x, w=25.06, d=-1.18), 'COMEDY THEATRE', .262, -.02, .03, .2, .14)
    # ---------------------------------------------------------------- the eave: a deep painted soffit on brackets, a stone edge; the top floor; the tiled roof
    paint1, paint2 = p('#54695d'), p('#8d6b50'); X.box(buff, -H - .05, H + .05, 37.72, 37.95, -.3, .1); X.box(paint2, -H - 1.1, H + .55, 38.35, 38.5, -.4, 1.2); repeat(buff, X, -H, H, .78, lambda m, Y, s: Y.moved(turn=90).relief(m, Polygon([(-1.1, 38.38), (-1.1, 38.28), (-.9, 38.16), (-.4, 38.1), (-.1, 37.95), (.1, 37.95), (.1, 38.38)]), .1, -.1)); repeat(paint1, X, -H + .39, H - .3, .78, lambda m, Y, s: Y.box(m, -.24, .24, 38.28, 38.37, .2, .95)); repeat(buff, X, -H + .39, H - .3, .78, lambda m, Y, s: berry(m, Y.moved(w=38.27, d=.58, turn=0), 0, 0, .09, 0, .05, 6))
    for z0, z1, d in ((38.48, 38.7, 1.25), (38.7, 38.95, 1.35), (38.95, 39.2, 1.45)): X.box(stone if z0 > 38.6 else buff, -H - d, H + .6, z0, z1, -.5, d)
    Y = F.wall(0, N1, 'N')
    for z0, z1, d in ((38.35, 38.7, 1.2), (38.7, 38.95, 1.35), (38.95, 39.2, 1.45)): Y.box(stone if z0 > 38.6 else buff, 13.0, -FRONT + d, z0, z1, -.5, d)
    A = [sq(c, .64, 39.55, 40.75) for c in attic]; skin(brick, X, -14.0, 13.6, 39.15, 42.0, A, -.15, -.5); X.box(dark, -13.9, 13.5, 39.2, 42, -.8, -.55); F.block(brick, (FRONT + .7, -13.0, MID - 13.5, MID + 13.9), 39.1, 42.0)
    for h in A: c = (h[0][0] + h[2][0]) / 2; sash(green, glass, X, h, -.33, [(c - .64, 40.13, c + .64, 40.17), (c - .02, 39.55, c + .02, 40.75)], .05); X.box(darkb, c - .78, c + .78, 40.75, 41.15, -.3, -.13)
    b0, b1, s0, s1 = FRONT - .75, -12.3, MID - 14.4, MID + 14.8; F.block(paint2, (b0 + .05, b1, s0 + .05, s1 - .05), 41.9, 42.02); hull(tile, [(b0, s0, 42.0), (b1, s0, 42.0), (b1, s1, 42.0), (b0, s1, 42.0), (-17.2, s0 + 4.2, 44.05), (-16.8, s0 + 4.2, 44.05), (-16.8, s1 - 4.2, 44.05), (-17.2, s1 - 4.2, 44.05)])
    R = X.moved(d=.75)
    for i in range(72): u = -14.5 + 29.0 * (i + .5) / 72; k = min(1., (14.6 - abs(u)) / 4.2); R.P; limb(tile, X, [(u, 42.04, .76), (u, 42.04 + 2.02 * k, .76 - 4.5 * k)], [.075, .07], 5) if k > .12 else None
    # ---------------------------------------------------------------- the corner to Lonsdale Street, in the same brick and stone
    N = F.wall(-17.0, N1, 'N'); wn = [sq(c, .6, a, b) for c in (-1.7, 1.9) for a, b in ((36.02, 37.66), (32.2, 34.0), (28.2, 30.0))]; skin(brick, N, -4.0, 4.0, 26.7, 38.0, wn, 0, -.44); N.box(dark, -3.9, 3.9, 26.8, 38, -.5, -.42); N.box(buff, -4.0, 4.05, 36.12, 36.28, -.1, .07); N.box(stone, -4.0, 4.2, STREET - .8, 26.75, -.44, .16); N.box(stone, -4.0, 4.3, 26.66, 26.8, -.1, .3); [N.box(shade, -4.0, 4.18, z, z + .03, .1, .168) for z in np.arange(23.25, 26.2, .46)]; N.box(buff, -4, 4.03, 27.9, 28.03, -.1, .07)
    for h in wn: c = (h[0][0] + h[2][0]) / 2; sash(green, glass, N, h, -.22, [(c - .6, (h[0][1] + h[1][1]) / 2 - .02, c + .6, (h[0][1] + h[1][1]) / 2 + .02)], .05)
    return settle(p.models('Comedy Theatre'), (STREET, 26.3, 50), (23.75, 26.3 + LIFT, 50 + LIFT))
