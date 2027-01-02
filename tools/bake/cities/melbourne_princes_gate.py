"""Princes Gate, Melbourne (Leslie M. Perrott and Partners, 1967), which everyone called the Gas and Fuel buildings: two slabs of brown brick on a podium over Princes Bridge
station, with a plaza at the corner of Swanston Street. Pulled down in 1996 and 1997 for Federation Square, and drawn only in the years it stood
(tools/years/melbourne_square.py), in the square's own frame.

Fifteen storeys each, over two parking decks whose concrete parapets ran round the podium; brick between the railway and the lower deck; a ramp down the south side from
one deck to the other. The long fronts were narrow strips of window between brick piers, broken by blank brick, and the short ends blank but for one slit.

Sources. "Gas & Fuel towers Melbourne" (1996, Wikimedia Commons, CC BY-SA 4.0), through a camera solved from St Paul's spires and 101 and 120 Collins Street in the City of
Melbourne's 3D Point Cloud 2018 (CC BY 4.0): 11 points, 3.4 pixels: where each tower stood, and every strip and blank on the south fronts. "Princes Gate Towers under construction"
(Commons): the same fronts and an end. victorianrailways.net (looked at only), an Epping train of 18 February 1988: the podium's east end, to scale from the platform; and a train of
28 November 1977: its south side. Wikipedia, "Princes Gate Towers": brown brick, aluminium windows, a 10 m grid, 70 m, a three-storey podium.

MEASURED  the towers' plans, to about 1 m: a 61 to 78, b -52.3 to 16.6 and 34.9 to 87.2. The podium's east end and its levels, to about 0.5 m.
LIKELY    the towers' height: 15 storeys of 3.5 m put the roof plant's top 69 m over the street, against 70 m published.
GUESS     everything on Flinders Street: the north fronts are drawn as the south ones without the stair, and the shops in a plain row. The plaza's level and its steps. Where the ramp begins and ends.
Left out: signs, the plaza's trees and kiosks, and the low buildings between the towers.
"""
import functools
import numpy as np
from shapely.geometry import Polygon
from cities.classical import Frame
from cities.melbourne_federation_square import AXIS, LAT, LON
from cities.painted import BRICK, DARK, GLASS, Paint

F = Frame(LON, LAT, AXIS)
S, N, WEST, EAST = 61.0, 78.0, (-52.3, 16.6), (34.9, 87.2)       # the towers' fronts, and their ends
PS, PN, P0, P1 = 58.3, 78.6, -54.0, 88.5                          # the podium
BASE, STOREY, FLOORS = 20.0, 3.5, 15; TOP = BASE + STOREY * FLOORS
BROWN, CONCRETE, PALE, PLANT, PANE, WHITE, DARKER = '#94836f', '#a9a59b', '#bdb8ac', '#7d7f81', '#9aa1a5', '#d9d8d2', '#2b2b2a'


def _paint(): return Paint(1.15)


def _strips(X, p, u0, u1, n):
    """A stretch of front: n strips of window between brick piers that stand out from them. Each storey is a tall pane over a dark vent, framed in white."""
    k = (u1 - u0) / n; w = .94; brick, pane, white, dark = p(BROWN, BRICK), p(PANE, GLASS), p(WHITE, DARK), p(DARKER, DARK); c = [u0 + k * (i + .5) for i in range(n)]
    edge = [u0] + [x for q in c for x in (q - w / 2, q + w / 2)] + [u1]
    for a, b in zip(edge[::2], edge[1::2]): X.box(brick, a, b, BASE, TOP, -.1, .3)
    for q in c:
        X.box(pane, q - w / 2, q + w / 2, BASE, TOP, -.1, .06)
        for f in range(FLOORS): z = BASE + f * STOREY; X.box(dark, q - .27, q + .27, z + .16, z + .8, 0, .12); X.box(white, q - w / 2, q + w / 2, z + .84, z + .98, 0, .16)


def _blank(X, p, u0, u1): X.box(p(BROWN, BRICK), u0, u1, BASE, TOP, -.1, .3)


def _slit(X, p, u):
    """One narrow strip of window, storey on storey."""
    X.box(p(PANE, GLASS), u - .36, u + .36, BASE, TOP, -.1, .1)
    for f in range(FLOORS): z = BASE + f * STOREY; X.box(p(WHITE, DARK), u - .36, u + .36, z + 1.0, z + 1.25, 0, .2)


def _tower(p, b0, b1, south, north, steps):
    """south and north: what runs along each front from west to east, as (kind, from, to, strips); steps: the roof plant's blocks, as (from, to, top)."""
    F.block(p(BROWN, BRICK), (b0 + .3, b1 - .3, S + .3, N - .3), BASE - .2, TOP - .1); F.block(p(CONCRETE, DARK), (b0 - .05, b1 + .05, S - .05, N + .05), BASE - .5, BASE)
    for side, a, run in (('S', S + .3, south), ('N', N - .3, north)):
        X = F.wall(0, a, side); g = 1 if side == 'S' else -1     # u runs east on the south front, west on the north
        for kind, x0, x1, *n in run:
            u0, u1 = sorted((g * x0, g * x1)); {'strips': lambda: _strips(X, p, u0, u1, n[0]), 'blank': lambda: _blank(X, p, u0, u1), 'slit': lambda: _slit(X, p, (u0 + u1) / 2)}[kind]()
    for side, b, g in (('W', b0 + .3, -1), ('E', b1 - .3, 1)):    # the ends, each with its slit toward Flinders Street
        X = F.wall(b, 0, side); u = g * 74.0; lo, hi = sorted((g * (S + .3), g * (N - .3))); _blank(X, p, lo, u - .36); _blank(X, p, u + .36, hi); _slit(X, p, u)
    F.block(p(WHITE, DARK), (b0 - .03, b1 + .03, S - .03, N + .03), TOP - .1, TOP + .12)
    for x0, x1, z in steps: F.block(p(PLANT, DARK), (x0, x1, S + 1.2, N - 1.2), TOP + .1, z)


def towers(p):
    a, b = WEST
    _tower(p, a, b, [('blank', a, -51.8), ('strips', -51.8, -27.2, 12), ('blank', -27.2, -22.0), ('blank', -16.2, -10.2), ('strips', -10.2, 16.4, 13), ('blank', 16.4, b)],
           [('blank', a, -51.8), ('strips', -51.8, -27.2, 12), ('blank', -27.2, -10.2), ('strips', -10.2, 16.4, 13), ('blank', 16.4, b)], [(a + .8, -28.4, TOP + 5.3), (-28.4, -9.3, TOP + 6.0), (-9.3, b - 1.6, TOP + 5.3)])
    brick = p(BROWN, BRICK); F.block(brick, (-22.0, -16.2, S - 1.4, S + .4), BASE - .2, TOP + 2.2); X = F.wall(0, S - 1.4, 'S')      # the stair on the south front, taller than the roof's edge
    for u in (-21.3, -16.9):
        X.box(p(PANE, GLASS), u - .4, u + .4, BASE, TOP + 1.6, -.1, .08)
        for f in range(FLOORS): z = BASE + f * STOREY; X.box(p(WHITE, DARK), u - .4, u + .4, z + 1.0, z + 1.3, 0, .16)
    a, b = EAST
    _tower(p, a, b, [('slit', a, 35.6), ('blank', 35.6, 42.4), ('slit', 42.4, 43.2), ('blank', 43.2, 49.9), ('strips', 49.9, b, 18)], [('blank', a, 49.9), ('strips', 49.9, b, 18)], [(a + .8, 50.0, TOP + 5.9), (50.0, b - 1.6, TOP + 5.3)])


def _band(p, box4, z0, z1, t=.35):
    """A deck's concrete parapet all round."""
    b0, b1, a0, a1 = box4; m = p(CONCRETE, DARK)
    for q in ((b0, b1, a0, a0 + t), (b0, b1, a1 - t, a1), (b0, b0 + t, a0 + t, a1 - t), (b1 - t, b1, a0 + t, a1 - t)): F.block(m, q, z0, z1)


def podium(p):
    """The podium on its columns over the station, open at its east end where the trains came out, with the decks above."""
    con, pale, brick, dark, deck = p(CONCRETE, DARK), p(PALE, DARK), p(BROWN, BRICK), p(DARKER, DARK), p('#8b877e', DARK); box4 = (P0, P1, PS, PN)
    F.block(con, box4, 10.3, 10.85); F.block(brick, (P0 + .15, P1 - .15, PS + .15, PN - .15), 10.85, 14.4); F.block(deck, (P0 + .2, P1 - .2, PS + .2, PN - .2), 14.4, 14.6); _band(p, box4, 14.35, 16.5)
    F.block(dark, (P0 + 2.5, P1 - 2.5, PS + 2.5, PN - 2.5), 14.6, 17.1); F.block(deck, (P0 + .2, P1 - .2, PS + .2, PN - .2), 17.15, 17.4); _band(p, box4, 17.1, 19.2); [F.block(dark, (b0 + 1.6, b1 - 1.6, S + 1.6, N - 1.6), 17.4, BASE - .5) for b0, b1 in (WEST, EAST)]
    for b in np.append(np.arange(P0 + 1, P1 - 4, 10), P1 - 1.0):
        for a in (PS + .75, 69.2, PN - 1.3): F.block(pale, (b - .5, b + .5, a - .5, a + .5), 16.5, 17.1)
        if any(x0 + .5 < b < x1 - .5 for x0, x1 in (WEST, EAST)): [F.block(pale, (b - .5, b + .5, a - .5, a + .5), 17.4, BASE - .5) for a in (S + .6, 69.2, N - .6)]
        for a in (PS + .6, 69.2): F.block(pale, (b - .5, b + .5, a - .5, a + .5), 4.6, 10.3)
    # the south side's ramp, hung out from the decks: level, down, and level again
    X = F.wall(0, PS, 'S'); r0, r1 = -14.0, 13.0
    for z0, z1, d in ((17.0, 19.2, 1.9),): X.box(con, -42.0, r0, z0, z1, 1.55, d); X.box(deck, -42.0, r0, z0, z0 + .3, 0, 1.55)
    X.relief(con, Polygon([(r0, 17.0), (r1, 14.3), (r1, 16.5), (r0, 19.2)]), 1.9, 1.55); X.relief(deck, Polygon([(r0, 17.0), (r1, 14.3), (r1, 14.6), (r0, 17.3)]), 1.55, 0)
    X.box(con, r1, P1, 14.3, 16.5, 1.55, 1.9); X.box(deck, r1, P1, 14.3, 14.6, 0, 1.55); X.box(con, 30.0, P1, 17.0, 19.2, 1.55, 1.9); X.box(deck, 30.0, P1, 17.0, 17.3, 0, 1.55)
    for u in (-42.0, 30.0): X.box(con, u, u + .35, 17.0, 19.2, 0, 1.55)
    # the shops on Flinders Street, under the brick
    Y = F.wall(0, PN, 'N'); glass, frame = p('#3a4247', GLASS), p('#5b5a56', DARK); at = np.linspace(-P1 + .6, -P0 - .6, 29)
    F.block(dark, (P0 + .5, P1 - 8, PN - 4.5, PN - .25), 8.6, 10.3)
    for u in at: Y.box(pale, u - .3, u + .3, 8.6, 13.3, -.2, .3)
    for u0, u1 in zip(at, at[1:]): Y.box(glass, u0 + .3, u1 - .3, 9.0, 12.5, -.2, .08); Y.box(frame, u0 + .3, u1 - .3, 12.5, 13.3, -.2, .2); Y.box(frame, (u0 + u1) / 2 - .05, (u0 + u1) / 2 + .05, 9.0, 12.5, 0, .14)
    Y.box(con, -P1, -P0, 13.3, 13.6, -.1, 2.6)                    # their awning


def plaza(p):
    """The square at the corner, a step up from the street and carried over platform 14."""
    top = 10.9; pale, con, edge = p(PALE, DARK), p(CONCRETE, DARK), p('#c9c4b7', DARK); b0, b1 = -111.5, P0; F.block(con, (b0, b1, PS, 80.0), 9.9, top - .12); F.block(pale, (b0 + .05, b1 - .05, PS, 80.0), top - .12, top)
    for i in range(1, 5): F.block(edge, (b0 - .36 * i, b1, PS + .5, 80.0 + .36 * i), 8.3, top - .36 * i)      # steps to both streets
    F.block(con, (b0, b1, PS - .35, PS), 9.7, 12.0); F.block(con, (b0 - .4, b0, PS - .3, 62.5), 9.0, 11.95)
    for b in np.arange(b0 + 3, b1, 8.0): F.block(pale, (b - .4, b + .4, PS + .1, PS + .9), 4.6, 9.9)
    for b in (-101.0, -88.0, -75.0): F.block(con, (b - 2.2, b + 2.2, 66.5, 69.5), top, top + .55); F.block(p('#5d6b45', DARK), (b - 1.9, b + 1.9, 66.8, 69.2), top + .5, top + 1.1)


PARTS = [(1967, 1997, podium), (1967, 1997, plaza), (1967, 1997, towers)]


@functools.lru_cache(None)
def part(f): p = _paint(); f(p); return p.models('Federation Square')


def princes_gate(): return [m for *_, f in PARTS for m in part(f)]
