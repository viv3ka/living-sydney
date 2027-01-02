"""Princes Bridge station's street building, Melbourne, as it stood on the corner of Swanston and Flinders Streets until 1964: gone, and drawn only
in the years it stood (tools/years/melbourne_square.py), in Federation Square's own frame. The architect was not found.

One storey over the street, with the railway in a cutting behind it. Swanston Street has the show front: a pediment with a half-round window over three round
ones, between piers cut in courses, and a wide bay at each end, the northern one an open way in. Flinders Street has a long row of arched windows between
coursed piers, a parapet of panels, and a small arched gable over a door. A deep verandah came later and went round the corner.

Sources: photographs on Wikimedia Commons, each measured through a camera solved from St Paul's Cathedral, whose towers the City of Melbourne's 3D Point
Cloud 2018 (CC BY 4.0) gives to 0.1 m. docs/PRINCES_BRIDGE_STATION.md has the cameras and how well each fits.
  "Elevated view looking south east across Flinders Street, Melbourne, Victoria" (1946 to 1954; 18 points, 2.8 pixels): the Flinders Street front, its bays of
    3.31 m, every level on it, and the signs.
  "Flinders Street looking east from Swanston Street" (1913 or 1914; 4.2 pixels): the Swanston Street front, and the building's first east end.
  "OCTOBER 1947 PRINCES BRIDGE STATION crop" (6 pixels): the depth, the ridge, the verandah and what the signs said.
  "Elevated view looking south east across the intersection of Flinders and Swanston Streets" (1920s): the front's southern bay, a shop.
  "Exterior of Princes Bridge and Flinders St. Stations 6th February 1926": the verandah, by then up on Flinders Street.
  victorianrailways.net, "Looking towards the buffers on platform 16, circa 1930s" (looked at only): the later east end and its lettering.

MEASURED  the two fronts, to about 0.15 m; the ridge, to about 0.3 m.
LIKELY    the first east end, at b -60.2, to 2 m; red brick between the cement dressings, which grey pictures show only as darker; the years 1913, 1926, 1930 and 1946,
          each the first photograph of a state and not the year of the work.
GUESS     the later east end, at b -27.1: its photograph allows 12 m either way, and this is a whole number of bays. Its bays, drawn as the older ones; what stood under the
          verandah; the south wall; every colour.
Left out: the small buildings against the south wall, the lamps, the flag poles but one, and the wording of advertisements but the two great signs.
"""
import functools, math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.classical import Frame, gon
from cities.flinders.kit import letters
from cities.melbourne_federation_square import AXIS, LAT, LON
from cities.painted import DARK, GARDENBRICK, GLASS, Paint

F = Frame(LON, LAT, AXIS)
W, S, N, FIRST, LATER = -115.2, 62.3, 78.1, -60.2, -27.1        # the walls: Swanston Street, the railway, Flinders Street, and the east end as built and as lengthened
MID, RIDGE, BAY = (S + N) / 2, 16.4, 3.31
FOOT, SILL, CAP, CORNICE, TOP = 7.6, 10.25, 12.95, 13.75, 14.95  # m AHD: under the pavement, the windows' sills, the piers' caps, the cornice's top, the parapet's
PIERS = [-83.7 + BAY * i for i in range(18)]                     # on Flinders Street, east of the small gable: one at each of the two east ends
CEMENT, DRESS, DIM, BRICK, IRON, SHADE, PANE, FRAME = '#cdc3ad', '#d8cfba', '#a89e8b', '#b07a66', '#8a847c', '#23211f', '#2c3336', '#5c5248'


def _paint(): return Paint(1.2)


def _courses(X, m, back, u0, u1, z0, z1, n, d=.0, deep=.34):
    """A pier of n cement courses with a sunk joint between each and the next."""
    h = (z1 - z0) / n; X.box(back, u0 + .02, u1 - .02, z0, z1, -deep - .1, d - .05)
    for i in range(n): X.box(m, u0, u1, z0 + i * h + (.03 if i else 0), z0 + (i + 1) * h, -deep, d)


def _half(u, z, a, h, n=14): t = np.linspace(0, math.pi, n); return [(u + a * math.cos(q), z + h * math.sin(q)) for q in t]


def _cornice(X, p, u0, u1, d=0.0):
    """The frieze and the cornice, which run round every wall: one moulding, in two projections."""
    X.box(p(CEMENT, DARK), u0, u1, CAP, 13.2, -.34, d + .06); X.box(p(DRESS, DARK), u0, u1, 13.2, 13.42, -.34, d + .2); X.box(p(DRESS, DARK), u0, u1, 13.42, 13.62, -.34, d + .42); X.box(p(DIM, DARK), u0, u1, 13.62, CORNICE, -.34, d + .46)


def _lunette(X, p, u, z, a, h, ring, sill=True):
    """A half-round window of five lights under a moulded arch, with its keystone. The arch is a half-ellipse, as the photograph has it."""
    o, i = Polygon(_half(u, z, a + ring, h + ring)), Polygon(_half(u, z, a, h)); l = o.difference(i.union(rect(u - a, z - 1, u + a, z)))
    for s in (-1, 1): X.relief(p(DRESS, DARK), l.intersection(rect(*sorted((u, u + s * 9)) [:1], z - 1, max(u, u + s * 9), z + 9)), .1, -.2)
    X.relief(p(PANE, GLASS), i, -.12, -.3); X.relief(p(DRESS, DARK), Polygon([(u - .18, z + h - .04), (u + .18, z + h - .04), (u + .3, z + h + ring + .24), (u - .3, z + h + ring + .24)]), .2, -.2)
    for k in range(1, 5): x = -a + 2 * a * k / 5; X.box(p(FRAME, DARK), u + x - .04, u + x + .04, z, z + h * math.sqrt(1 - (x / a) ** 2) - .03, -.2, -.05)
    X.box(p(FRAME, DARK), u - a * .86, u + a * .86, z + h * .48 - .03, z + h * .48 + .03, -.2, -.06)
    if sill: X.box(p(DRESS, DARK), u - a - ring - .2, u + a + ring + .2, z - .16, z, -.2, .2)


def _pediment(X, p, edge, apex, back, clear):
    """The gable over an end wall: its field, the sloping cornice, and the block on each shoulder. `clear`: the window it is cut round."""
    f = Polygon([(-edge, CORNICE), (edge, CORNICE), (edge, 15.0), (0, apex - .3), (-edge, 15.0)]).difference(clear)
    for s in (-1, 1):
        X.relief(p(CEMENT, DARK), f.intersection(rect(min(0, s * 9), 10, max(0, s * 9), 20)), 0, -back)
        X.relief(p(DRESS, DARK), Polygon([(0, apex - .3), (s * (edge + .2), 14.95), (s * (edge + .2), 15.17), (0, apex)]), .26, -back)
        X.box(p(DRESS, DARK), *sorted((s * (edge - .95), s * (edge + .1))), 14.82, 15.0, -.1, .14); X.box(p(CEMENT, DARK), *sorted((s * 2.8, s * 3.68)), 14.9, 16.18, -back - .1, -back + .5); X.box(p(DRESS, DARK), *sorted((s * 2.72, s * 3.76)), 16.18, 16.36, -back - .18, -back + .58)
        X.box(p(DIM, DARK), *sorted((s * 3.1, s * 3.6)), 14.45, 14.6, -.1, .07); X.box(p(DIM, DARK), *sorted((s * 3.22, s * 3.48)), 14.25, 14.45, -.1, .07)


def _attic(X, p, u0, u1, lo=14.72):
    """A plain length of parapet with its coping."""
    X.box(p(CEMENT, DARK), u0, u1, CORNICE, lo - .12, -.34, 0); X.box(p(DRESS, DARK), u0 - .04, u1 + .04, lo - .12, lo, -.4, .07)


def swanston(p):
    """The front on Swanston Street: u runs south from its middle."""
    X = F.wall(W, MID, 'W'); half = (N - S) / 2; c, d, dim, dark, pane, frame, brick = p(CEMENT, DARK), p(DRESS, DARK), p(DIM, DARK), p(SHADE, DARK), p(PANE, GLASS), p(FRAME, DARK), p(BRICK, GARDENBRICK)
    _cornice(X, p, -half - .46, half + .46)
    for s in (-1, 1):
        q = lambda a, b: sorted((s * a, s * b))
        # the coursed pier beside the middle, with its slit of a window under a keystone
        _courses(X, c, dim, *q(2.36, 3.02), 9.4, CAP, 10); _courses(X, c, dim, *q(3.52, 4.12), 9.4, CAP, 10); X.box(c, *q(3.02, 3.52), 11.75, CAP, -.34, -.01); X.box(c, *q(2.36, 4.12), FOOT, 9.4, -.34, .08); X.box(p(PANE, GLASS), *q(3.02, 3.52), 9.4, 11.75, -.36, -.22)
        X.relief(d, Polygon([(s * 3.27 - .17, 11.75), (s * 3.27 + .17, 11.75), (s * 3.27 + .3, 12.62), (s * 3.27 - .3, 12.62)]), .1, -.2)
        # the end bay: a light over a beam, and under it the way in to the north, a shop to the south
        _courses(X, c, dim, *q(7.44, half), 9.4, CAP - .25, 9); X.box(c, *q(7.44, half), FOOT, 9.4, -.34, .05); X.box(d, *q(7.38, half + .05), CAP - .25, CAP, -.34, .1); X.box(d, *q(4.12, 4.5), CAP - .25, CAP, -.34, .08); X.box(c, *q(4.12, 4.44), FOOT, CAP - .25, -.34, -.06)
        X.box(p(PANE, GLASS), *q(4.44, 7.44), 11.85, CAP, -.3, -.2); [X.box(frame, s * x - .05, s * x + .05, 11.85, CAP, -.26, -.12) for x in (5.19, 5.94, 6.69)]; X.box(d, *q(4.44, 7.44), 11.5, 11.85, -.34, -.02)
        if s < 0: X.box(dark, *q(4.44, 7.44), FOOT, 11.5, -.5, -.34); [X.box(d, *q(a, b), 11.05, 11.5, -.3, -.08) for a, b in ((4.44, 4.72), (7.16, 7.44))]
        else:
            X.box(dark, *q(4.44, 5.3), FOOT, 11.5, -.5, -.3); X.box(frame, *q(5.3, 7.44), FOOT, 9.75, -.34, -.12); X.box(pane, *q(5.4, 7.34), 9.75, 10.85, -.34, -.2); X.box(frame, *q(5.3, 7.44), 10.85, 11.5, -.34, -.14)
        # the parapet over it, with a taller length between two lower ones
        _attic(X, p, *q(4.12, 4.78), 14.95); _attic(X, p, *q(7.14, half), 14.72); _attic(X, p, *q(4.78, 7.14), 15.38)
    # the middle: three round windows, and under a band two windows and the door between brick piers
    X.box(d, -2.36, 2.36, 11.6, 11.85, -.34, .05); X.box(c, -2.36, 2.36, 11.85, CAP, -.34, -.12)
    for u in (-1.58, 0, 1.58): X.relief(d, Polygon(gon(u, 12.52, .54, 20)), -.04, -.2); X.relief(pane, Polygon(gon(u, 12.52, .42, 20)), 0, -.15); X.box(frame, u - .03, u + .03, 12.14, 12.9, -.1, .04)
    for u in (-2.27, -.79, .79, 2.27): w = .09 if abs(u) > 2 else .24; X.box(brick, u - w, u + w, 12.06, 12.8, -.2, -.05); X.box(d, u - w - .04, u + w + .04, 12.8, CAP, -.2, 0); X.box(brick, u - w, u + w, FOOT, 11.6, -.34, -.03); X.box(d, u - w - .02, u + w + .02, 9.55, 9.7, -.34, 0)
    for u0, u1 in ((-2.18, -1.03), (1.03, 2.18)): X.box(pane, u0, u1, 9.85, 11.6, -.34, -.2); X.box(d, u0, u1, 9.68, 9.85, -.34, 0); X.box(brick, u0, u1, FOOT, 9.68, -.34, -.08); X.box(frame, u0, u1, 10.68, 10.76, -.3, -.12); X.box(frame, (u0 + u1) / 2 - .04, (u0 + u1) / 2 + .04, 9.85, 11.6, -.3, -.14)
    X.box(frame, -.55, .55, FOOT, 10.95, -.34, -.2); X.box(pane, -.55, .55, 10.95, 11.6, -.34, -.22); X.box(dark, -.03, .03, FOOT, 10.95, -.3, -.15)
    _pediment(X, p, 4.12, 17.62, .34, Polygon(_half(0, 14.5, 1.67, 1.25))); _lunette(X, p, 0, 14.5, 1.67, 1.25, .36)


def _bay(X, p, u, door=False):
    """One arched window on Flinders Street, its middle at u, with the brick round it."""
    d, c, brick = p(DRESS, DARK), p(CEMENT, DARK), p(BRICK, GARDENBRICK); hw, half, spring = .58, BAY / 2 - .33, 11.98; lo = 9.0 if door else SILL
    for s in (-1, 1):
        X.box(brick, *sorted((u + s * hw, u + s * half)), 10.05 if not door else 9.0, 11.6, -.34, -.08); X.box(c, *sorted((u + s * hw, u + s * half)), 11.6, 11.82, -.34, 0); X.box(brick, *sorted((u + s * .9, u + s * half)), 11.82, CAP, -.34, -.08)
        arc = [(u + s * .9 * math.sin(t), spring + .94 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)]; X.relief(brick, Polygon(arc + [(u + s * .9, CAP), (u, CAP)]), -.08, -.34)
        t = np.linspace(0, math.pi / 2, 7); X.relief(d, Polygon([(u + s * .9 * math.sin(q), spring + .92 * math.cos(q)) for q in t] + [(u + s * hw * math.sin(q), spring + .6 * math.cos(q)) for q in t[::-1]]), .03, -.34); X.box(d, *sorted((u + s * hw, u + s * .9)), 11.82, spring, -.34, .03)
    X.box(p(PANE, GLASS), u - hw, u + hw, lo, spring + .01, -.34, -.24); X.relief(p(PANE, GLASS), Polygon(_half(u, spring, hw, .6)), -.24, -.34); X.box(p(FRAME, DARK), u - hw, u + hw, 11.4, 11.48, -.3, -.18); X.box(p(FRAME, DARK), u - .03, u + .03, lo, spring + .5, -.3, -.19)
    if not door: X.box(c, u - half, u + half, 10.05, SILL, -.34, .05)
    X.box(p(DIM, DARK), u - half, u + half, FOOT, 9.0 if door else 10.05, -.34, 0)


def _panels(X, p, u0, u1, piers):
    """The long parapet: brick panels between cement piers."""
    X.box(p(CEMENT, DARK), u0, u1, CORNICE, 14.12, -.34, 0); X.box(p(BRICK, GARDENBRICK), u0, u1, 14.12, 14.74, -.34, -.08); X.box(p(DRESS, DARK), u0, u1, 14.74, 14.88, -.4, .05)
    for u in piers: X.box(p(CEMENT, DARK), u - .32, u + .32, CORNICE, 14.92, -.44, .11); X.box(p(DRESS, DARK), u - .38, u + .38, 14.92, 15.04, -.5, .17)


def _range(p, i, j):
    """Flinders Street's arched windows from pier i to pier j, without pier i itself unless it is the first."""
    X = F.wall(0, N, 'N'); k = PIERS[i:j + 1]; own = k if i == 0 else k[1:]; end = -k[-1] - .33; near = -k[0] + (.33 if i == 0 else -.33)
    for b in own: _courses(X, p(CEMENT, DARK), p(DIM, DARK), -b - .33, -b + .33, 10.05, CAP - .25, 8); X.box(p(DRESS, DARK), -b - .38, -b + .38, CAP - .25, CAP, -.34, .08); X.box(p(DIM, DARK), -b - .33, -b + .33, FOOT, 10.05, -.34, .04)
    for a, b in zip(k, k[1:]): _bay(X, p, -(a + b) / 2, door=abs((a + b) / 2 + 75.4) < 1)
    _cornice(X, p, end, near); _panels(X, p, end, near, [-b for b in own])


def flinders(p):
    """Flinders Street's front as far as the first east end."""
    X = F.wall(0, N, 'N'); c, d, dim, dark, pane, frame, brick = p(CEMENT, DARK), p(DRESS, DARK), p(DIM, DARK), p(SHADE, DARK), p(PANE, GLASS), p(FRAME, DARK), p(BRICK, GARDENBRICK)
    _range(p, 0, 7)
    # west of the small gable: seven bays of plain opening, and at the corner the way in from this street too
    w = -W; e = 87.9; _cornice(X, p, e, w - .36); _panels(X, p, e, 111.3, [97.6, 100.9, 104.2, 107.6, 111.0]); _attic(X, p, 111.3, 111.9, 14.95); _attic(X, p, 111.9, 114.35, 15.3); _attic(X, p, 114.35, w - .36, 14.72)
    _courses(X, c, dim, w - .7, w - .36, 9.4, CAP - .25, 9); X.box(c, w - .7, w - .36, FOOT, 9.4, -.34, .05); X.box(d, w - .75, w - .36, CAP - .25, CAP, -.34, .1); X.box(c, e, w - .7, 11.8, CAP, -.34, 0)
    at = np.linspace(e + .3, 111.2, 8)
    for u in at: _courses(X, c, dim, u - .3, u + .3, 9.4, 11.8, 7); X.box(c, u - .3, u + .3, FOOT, 9.4, -.34, .05)
    for i, (u0, u1) in enumerate(zip(at, at[1:])):
        u0, u1 = u0 + .3, u1 - .3
        if i in (2, 4): X.box(dark, u0, u1, FOOT, 11.8, -.5, -.34); continue
        X.box(frame, u0, u1, FOOT, 9.7, -.34, -.12); X.box(pane, u0, u1, 9.7, 11.4, -.34, -.2); X.box(frame, u0, u1, 11.4, 11.8, -.34, -.16); X.box(frame, (u0 + u1) / 2 - .05, (u0 + u1) / 2 + .05, 9.7, 11.4, -.3, -.12)
    X.box(dark, 111.5, w - .7, FOOT, 11.8, -.5, -.34)
    # the small gable: a door of three lights under a blind arch that breaks the cornice
    m = 85.8; X.box(c, m - 2.1, m - 1.45, FOOT, CAP, -.34, .04); X.box(c, m + 1.45, m + 2.1, FOOT, CAP, -.34, .04); X.box(pane, m - 1.45, m + 1.45, FOOT, CAP - .2, -.4, -.26); X.box(d, m - 1.45, m + 1.45, CAP - .2, CAP, -.34, 0); _cornice(X, p, m - 2.1, m + 2.1, .1)
    for u in (m - .5, m + .5): X.box(c, u - .13, u + .13, FOOT, CAP - .2, -.3, -.02)
    a = Polygon(_half(m, CORNICE, 1.66, 1.14)); i = Polygon(_half(m, CORNICE, 1.34, .76)); body = Polygon([(m - 2.1, CORNICE), (m + 2.1, CORNICE), (m + 2.1, 14.8), (m + 1.46, 14.8), (m + 1.46, 15.26), (m - 1.46, 15.26), (m - 1.46, 14.8), (m - 2.1, 14.8)]).difference(a)
    for s in (-1, 1): side = rect(min(m, m + s * 9), 9, max(m, m + s * 9), 20); X.relief(c, body.intersection(side), .06, -.34); X.relief(d, a.difference(i).intersection(side), .34, -.34)
    X.relief(c, i, .02, -.34); X.box(d, m - 1.56, m + 1.56, 15.26, 15.42, -.44, .16); F.plan(p('#d9d5ca', DARK), gon(-m, N - 1.0, .07, 6), 14.3, 20.6)


def _shell(p, b0, b1, foot):
    """The walls nobody faces, one plain body, and the iron roof behind the parapets."""
    i = .46; west = b0 == W; join = 0 if west else .46; F.block(p(DIM, DARK), (b0 + i if west else b0 - join, b1 - i, S + i, N - i), foot, 13.84)
    f0, f1 = (b0 + .4 if west else b0 - .4), b1 - .4; F.frustum(p(IRON, DARK), (f0, f1, S + .9, N - .9), (f0, f1, MID - .04, MID + .04), 13.8, RIDGE); F.block(p('#9a948b', DARK), (f0, f1, MID - .1, MID + .1), RIDGE - .1, RIDGE + .05)
    X = F.wall(0, S, 'S'); u0, u1 = b0 + (.36 if west else -.36), b1 - .36; X.box(p(DIM, DARK), u0, u1, foot, CAP, -.34, 0); _cornice(X, p, u0, u1); _attic(X, p, u0, u1, 14.88)


def first(p):
    """The building as the photograph of 1913 has it, but for its east end wall."""
    swanston(p); flinders(p); _shell(p, W, FIRST, 4.5)


def _east(p, b, flat=True):
    """An east end's corner pier and plain wall, down to the railway. u runs north from the middle."""
    X = F.wall(b, MID, 'E'); h = (N - S) / 2; X.box(p(DIM, DARK), -h, h, 4.5, 7.4, -.34, .02); X.box(p(CEMENT, DARK), -h, h - .9, 7.4, CAP, -.34, 0); _courses(X, p(CEMENT, DARK), p(DIM, DARK), h - .9, h, 8.9, CAP, 12, .08); X.box(p(CEMENT, DARK), h - .9, h, 7.4, 8.9, -.34, .1); _cornice(X, p, -h - .46, h + .46); return X, h


def early_end(p):
    X, h = _east(p, FIRST); _pediment(X, p, 4.12, 17.3, .34, Polygon(_half(0, 14.5, 1.67, 1.1))); _lunette(X, p, 0, 14.5, 1.67, 1.1, .32)
    for s in (-1, 1): _attic(X, p, *sorted((s * 4.12, s * h)), 14.95)


def longer(p):
    """The bays added to the east, and their end wall with the station's name."""
    _range(p, 7, 17); _shell(p, FIRST, LATER, 4.5); X, h = _east(p, LATER); _attic(X, p, -h, h, TOP); dark, d, pane = p(SHADE, DARK), p(DRESS, DARK), p(PANE, GLASS)
    letters(X, p(DIM, DARK), 'PRINCES BRIDGE STATION', 3.2, 14.16, .44, .05, -.05, length=8.2)
    for u in (1.95, 5.5): X.box(d, u - .6, u + .6, 10.85, 12.15, -.1, .06); X.box(pane, u - .48, u + .48, 10.97, 12.03, -.1, .1); X.box(d, u - .03, u + .03, 10.97, 12.03, 0, .14)
    X.box(d, 2.75, 6.75, 8.05, 9.3, -.1, .06); X.box(pane, 2.87, 6.63, 8.17, 9.18, -.1, .1); X.box(dark, -6.6, .2, 4.5, 9.7, -.1, .06)


def _canopy(p, ring, z0, z1, soffit=.1):
    """A verandah: a slab with a roof a little lighter than its edge."""
    F.extrude(p('#77716a', DARK), Polygon(ring), z1 - .06, z1 + .04); F.extrude(p('#9c968a', DARK), Polygon(ring), z0 + .05, z1 - .06); F.extrude(p('#3d3a36', DARK), Polygon(ring).buffer(-.05, join_style='mitre'), z0, z0 + .05)


EDGE, LIP = 81.45, -119.75                                       # the verandah's edges, on Flinders and on Swanston Street
def _studs(p, u0, u1, skip=None):
    X = F.wall(0, EDGE, 'N'); n = round((u1 - u0) / 1.58)
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        if skip and skip[0] < u < skip[1]: continue
        X.box(p(DRESS, DARK), u - .2, u + .2, 11.52, 11.82, -.05, .05); X.box(p('#77716a', DARK), u - .06, u + .06, 11.61, 11.73, 0, .09)


def verandah(p):
    """On Flinders Street, with the smaller one over the shops, and the roof's ventilators."""
    _canopy(p, [(W + .1, N), (-87.9, N), (-87.9, EDGE), (W + .1, EDGE)], 11.45, 11.9); _canopy(p, [(-87.8, N), (-77.3, N), (-77.3, 80.2), (-87.8, 80.2)], 10.95, 11.25)
    _studs(p, 88.2, 105.6)
    for b, a in ((-111.3, 71.0), (-104, 69.2), (-92, 69.2)): F.plan(p('#6f6962', DARK), gon(b, a, .2, 8), 15.6, 16.9); F.plan(p('#6f6962', DARK), gon(b, a, .34, 8), 16.9, 17.25, .4)     # ventilators by the ridge
    for b in (-89.5, -96.1, -102.7, -109.3): F.plan(p('#4a4641', DARK), gon(b, 80.9, .1, 8), FOOT, 11.5)


def corner(p):
    """What the 1940s added: the verandah round into Swanston Street, and the two signs on the parapet."""
    t = np.linspace(0, math.pi / 2, 9); r = 3.0; bend = [(LIP + r - r * math.sin(q), EDGE - r + r * math.cos(q)) for q in t]
    _canopy(p, [(W + .1, N), (W + .1, EDGE)] + bend + [(LIP, S + .1), (W - .02, S + .1), (W - .02, N)], 11.45, 11.9); _studs(p, 106.6, 112.9, (106.7, 112.8))
    X = F.wall(0, EDGE, 'N'); letters(X, p(DRESS, DARK), 'PRINCES BRIDGE STATION', 109.8, 11.52, .3, .05, -.03, length=5.75)
    X = F.wall(0, N, 'N').moved(d=.1); board, edge, ink = p('#2e3a35', DARK), p(DRESS, DARK), p('#e8e2d0', DARK)
    X.box(board, 87.95, 97.12, 13.84, 15.52, -.06, .1); X.box(edge, 87.95, 97.12, 15.52, 15.6, -.06, .14)
    letters(X, ink, 'GO DIRECT', 89.2, 14.72, .42, .16, .05, length=1.9); letters(X, ink, 'BY TRAIN', 89.3, 14.12, .32, .16, .05, length=1.6); letters(X, ink, 'VISIT THE', 91.7, 14.98, .38, .16, .05, length=2.5); letters(X, ink, 'ZOO', 92.3, 13.98, .84, .18, .05, stroke=.2, length=3.0)
    u0, u1 = 100.72, 108.02; m = (u0 + u1) / 2; X.box(board, u0, u1, 13.88, 15.94, -.06, .12)
    for a in ((u0 - .06, u1 + .06, 15.94, 16.02), (u0 - .06, u1 + .06, 13.8, 13.88), (u0 - .06, u0, 13.88, 15.94), (u1, u1 + .06, 13.88, 15.94)): X.box(edge, *a, -.06, .2)
    o = Polygon(_half(m - .1, 16.02, .68, .68)); i = Polygon(_half(m - .1, 16.02, .58, .58)); X.relief(board, i, .1, -.06)
    for s in (-1, 1): X.relief(edge, o.difference(i).intersection(rect(min(m - .1, m - .1 + s * 9), 15, max(m - .1, m - .1 + s * 9), 20)), .18, -.06)
    letters(X, ink, 'VR', m - .1, 16.1, .42, .17, .05)
    for s, z, k, w in (('CHOOSE A', 15.34, -.3, 3.3), ('RAILWAY CAREER', 14.74, 0, 5.6), ('AND SECURITY', 14.14, 0, 4.9)): letters(X, ink, s, m + k, z, .36, .17, .05, length=w)


PARTS = [(1913, 1964, first), (1913, 1930, early_end), (1926, 1964, verandah), (1930, 1964, longer), (1946, 1964, corner)]      # (from, to, what): each year is that of the first photograph with it


@functools.lru_cache(None)
def part(f): p = _paint(); f(p); return p.models('Federation Square')


def station(year=1950):
    """Everything up in a year, for the previews."""
    return [m for y0, y1, f in PARTS if y0 <= year < y1 for m in part(f)]
def as1913(): return station(1913)
def as1950(): return station(1950)
