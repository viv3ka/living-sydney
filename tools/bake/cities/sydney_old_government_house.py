"""Old Government House, Parramatta (Governor Hunter 1799; enlarged for Governor Macquarie by John Watts, 1815-18, the portico
attributed to Francis Greenway): a hand-built painted model. The oldest public building left on the Australian mainland.

What it is, from the outside. A two-storey block, five windows wide on each long side, its walls rendered and lined out as
stone, under a hipped slate roof with deep eaves and a bell-cast foot; the slates stop at a flat-topped deck of green metal that
nobody on the ground sees. Low links on either side join it to two single-storey pavilions set end on, each with a hipped roof
and a deck of its own. The front door, under a fanlight, stands behind a portico of four Tuscan columns. Dark louvred shutters.

Plan. u runs across the main block toward its front (105.7 degrees, down George Street), v along it to the north (15.7).

Sources
  OpenStreetMap (fetched 2026-12): the outlines at the eaves, ways 214519085 (the main block and links), 214519091 and -092 (the
    pavilions), 1119527206 (the portico's roof).
  NSW Spatial Services' orthophoto, about 13 cm a pixel, turned to the walls: the decks, hips, ridges, chimneys and links.
  NSW's 5 m elevation model: the ground, 19.7 to 20.5 m, falling to the east.
  Photographs on Wikimedia Commons: "(1)Old Government House 001a" (square on to the front: its windows, strings, portico and
    heights), "Old Government House and the Government Domain" (the whole front, square on: links and pavilions), "Old Government
    House - Parramatta Park, Parramatta, NSW (7822323824, ..25388, ..26562, ..27964)" (the south, west and north sides), "Old
    Government House, Parramatta" (the court side).
  Wikipedia, "Parramatta Park": the dates and names.

Heights are not published. They are scaled from the front's width (19.2 m between the walls' corners) in the two photographs
square on, allowing for what stands nearer or further than the wall. Good to about a quarter of a metre in the main block's walls and
half a metre in its roof; about half a metre in the links and pavilions. The windows of the front and court are placed off
the photographs; those on the pavilions' long sides are spaced by eye. Every shutter is drawn open, though most are kept shut.
Left out: downpipes, basement grilles, the lightning rods, skylights and the white marquee. The two ranges to the west are not modelled.
"""
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.painted import DARK, GLASS, Paint, ellipse
from cities.plan import Plan, seen

HOUSE = Plan(150.99736, -33.81213, 15.7, 20.1)
FOOT = -1.6                 # walls start this far down, inside the ground
RENDER, BAND, TRIM, SOFFIT, SLATE, HIP = seen('#ccc5b4'), seen('#beb6a2'), seen('#bfae8e'), seen('#e6dfcd', 1.25), seen('#796e6d'), seen('#aeb4b8')
DECK, GUTTER, SHUTTER, JOINERY, DOOR, STEP, WHITE = seen('#aebfab', 1.2), seen('#4a3d38'), seen('#262a30'), seen('#e9e6dd', 1.2), seen('#94704a'), seen('#8f8674'), seen('#e8e6e0', 1.2)
PANE = '#27313b'


def window(p, W, x, z0, z1, w=.9, shut=.45):
    W.relief(p(JOINERY), rect(x - w / 2 - .06, z0 - .02, x + w / 2 + .06, z1 + .06), .04, -.05); W.relief(p(PANE, GLASS), rect(x - w / 2 + .03, z0 + .05, x + w / 2 - .03, z1), .06, 0)
    W.relief(p(JOINERY), rect(x - w / 2, (z0 + z1) / 2 - .03, x + w / 2, (z0 + z1) / 2 + .03), .08, 0); W.relief(p(JOINERY), rect(x - .02, z0, x + .02, z1), .08, 0)
    W.relief(p(TRIM), rect(x - w / 2 - .12, z0 - .16, x + w / 2 + .12, z0 - .03), .14, -.05)
    for k in (-1, 1): a, b = sorted((x + k * (w / 2 + .06), x + k * (w / 2 + .06 + shut))); W.relief(p(SHUTTER), rect(a, z0 - .04, b, z1 + .05), .09, -.05)


def hipped(p, u0, u1, v0, v1, eave, deck, top, run, lip=.95):
    """A hipped slate roof over eaves at (u0..u1, v0..v1), bell-cast at its foot, with a metal deck on top; `run` is the plan depth of its slates."""
    k, r = .36, run; f = eave + (deck - eave) * .27
    def at(d, z): return (u0 + d, u1 - d, v0 + d, v1 - d, z)
    HOUSE.block(p(SOFFIT), u0 + .04, u1 - .04, v0 + .04, v1 - .04, eave - .14, eave - .02); HOUSE.block(p(GUTTER), u0 - .05, u1 + .05, v0 - .05, v1 + .05, eave - .06, eave + .08)
    HOUSE.stack(p(SLATE), [at(.02, eave), at(r * k, f), at(r, deck)])
    half = min(u1 - u0, v1 - v0) / 2 - r; HOUSE.stack(p(DECK), [at(r - .12, deck - .1), at(r - .12, deck + .05), at(r + half, top)])
    for a, b, i, j in ((u0, v0, 1, 1), (u1, v0, -1, 1), (u1, v1, -1, -1), (u0, v1, 1, -1)):       # the pale flashings down the hips
        pts = [HOUSE.at(a + i * d, b + j * d, z + .05) for d, z in ((.05, eave), (r * k, f), (r, deck))]
        for q0, q1 in zip(pts, pts[1:]): p(HIP).beam(q0, q1, np.array([*(HOUSE.U * i - HOUSE.V * j), 0.]), .26, .1)


def chimney(p, u, v, du, dv, z0, z1): HOUSE.block(p(WHITE), u - du / 2, u + du / 2, v - dv / 2, v + dv / 2, z0, z1); HOUSE.block(p(WHITE), u - du / 2 - .07, u + du / 2 + .07, v - dv / 2 - .07, v + dv / 2 + .07, z1 - .42, z1 - .12)


def main(p):
    u0, u1, v0, v1 = -6.35, 7.55, -9.9, 9.2; c = -.35
    HOUSE.block(p(RENDER), u0, u1, v0, v1, FOOT, 6.75); HOUSE.block(p(RENDER), u0 - .08, u1 + .08, v0 - .08, v1 + .08, FOOT, .62); HOUSE.block(p(BAND), u0 - .06, u1 + .06, v0 - .06, v1 + .06, 3.92, 4.18)
    hipped(p, -7.3, 8.5, -10.85, 10.15, 6.72, 9.0, 9.45, 4.25)
    S, E, N, Wt = HOUSE.sides(u0, u1, v0, v1)
    for d in (-6.8, -4.25, 0, 4.25, 6.8):
        x = c + d - v0; window(p, E, x, 5.05, 6.4, .86)
        if d: window(p, E, x, 1.32, 3.3)
    for v in (6.4, 1.9, -.6, -3.2, -7.4):
        x = v1 - v; window(p, Wt, x, 5.05, 6.4, .86)
        if v != -.6: window(p, Wt, x, 1.2, 3.3)
        else: Wt.relief(p(JOINERY), rect(x - .56, 0, x + .56, 2.95), .04, -.05); Wt.relief(p(DOOR), rect(x - .5, .1, x + .5, 2.5), .07, 0); Wt.relief(p(PANE, GLASS), rect(x - .5, 2.56, x + .5, 2.9), .07, 0)
    for W, f in ((N, lambda u: u1 - u), (S, lambda u: u - u0)):
        for u in (4.15, -3.4): window(p, W, f(u), 5.05, 6.4, .86)
        window(p, W, f(4.15), 1.32, 3.3)
    for u, v, du, dv, z0, z1 in ((-3.85, 4.3, 1.5, .72, 7.6, 9.95), (-3.85, -5.05, 1.5, .72, 7.6, 9.95), (-.05, 5.35, .95, .85, 9.0, 10.2), (.1, -6.35, .95, .85, 9.0, 10.2)): chimney(p, u, v, du, dv, z0, z1)
    # the door and its fanlight, behind the portico
    x = c - v0; E.relief(p(JOINERY), rect(x - 1.1, .75, x + 1.1, 2.8).union(ellipse(x, 2.8, 1.1, .95)), .05, -.05); E.relief(p(DOOR), rect(x - .53, .78, x + .53, 2.68), .09, 0)
    E.relief(p(PANE, GLASS), ellipse(x, 2.84, .98, .83, 14, 0, 180), .08, 0); [E.relief(p(PANE, GLASS), rect(x + k * .82 - .19, 1.45, x + k * .82 + .19, 2.66), .08, 0) for k in (-1, 1)]
    for a in (30, 60, 90, 120, 150): t = np.radians(a); E.relief(p(JOINERY), Polygon([(x + .3 * np.cos(t) - .02 * np.sin(t), 2.84 + .26 * np.sin(t) + .02 * np.cos(t)), (x + .96 * np.cos(t) - .02 * np.sin(t), 2.84 + .81 * np.sin(t) + .02 * np.cos(t)), (x + .96 * np.cos(t) + .02 * np.sin(t), 2.84 + .81 * np.sin(t) - .02 * np.cos(t)), (x + .3 * np.cos(t) + .02 * np.sin(t), 2.84 + .26 * np.sin(t) - .02 * np.cos(t))]), .1, .05)
    HOUSE.block(p(STEP), u1, u1 + 2.75, c - 3.6, c + 3.6, FOOT, .2); HOUSE.block(p(STEP), u1, u1 + 2.45, c - 3.2, c + 3.2, FOOT, .4); HOUSE.block(p(TRIM), u1, u1 + 2.0, c - 2.75, c + 2.75, FOOT, .76)
    for d in (-2.4, -1.3, 1.3, 2.4):
        for u, r in ((u1 + 1.65, .2), (u1 + .12, .17)):
            v = c + d; HOUSE.block(p(TRIM), u - .27, u + .27, v - .27, v + .27, .76, .86); HOUSE.round(p(TRIM), u, v, .86, 3.3, r, r * .84); HOUSE.round(p(TRIM), u, v, 3.24, 3.36, r * .9, .25); HOUSE.block(p(TRIM), u - .26, u + .26, v - .26, v + .26, 3.36, 3.46)
    HOUSE.block(p(TRIM), u1 - .02, u1 + 1.88, c - 2.65, c + 2.65, 3.46, 4.0); HOUSE.block(p(TRIM), u1 - .02, u1 + 2.1, c - 2.87, c + 2.87, 4.0, 4.14)
    v = np.array([HOUSE.at(a, b, z) for z in (0, .09) for a, b, z in ((u1 - .02, c - 3.05, 4.52 + z), (u1 + 2.35, c - 3.05, 4.14 + z), (u1 + 2.35, c + 3.05, 4.14 + z), (u1 - .02, c + 3.05, 4.52 + z))])
    HOUSE.block(p(GUTTER), u1 + 2.3, u1 + 2.42, c - 3.1, c + 3.1, 4.08, 4.24)
    p(DECK).add(v, [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7])


def link(p, v0, v1, open_from, fronts):
    """A low link between the walls at v0 and v1: closed in front, and behind it a covered way open to the court beyond u = open_from."""
    HOUSE.block(p(RENDER), 1.15, 1.35, v0, v1, FOOT, 2.95)
    HOUSE.block(p(RENDER), open_from, 1.35, v0, v1, FOOT, 2.7); E = HOUSE.wall((1.35, v0), (1.35, v1)); W = HOUSE.wall((open_from, v1), (open_from, v0)); L = v1 - v0
    S = HOUSE.wall((0, v0), (1, v0)); S.relief(p(SLATE), Polygon([(-5.2, 2.32), (-.7, 3.5), (1.75, 2.92), (1.75, 3.02), (-.7, 3.66), (-5.2, 2.44)]), 0, -L); S.relief(p(HIP), rect(-.86, 3.52, -.54, 3.72), -.01, -L + .01)
    S.relief(p(GUTTER), rect(1.72, 2.86, 1.84, 3.0), 0, -L); S.relief(p(GUTTER), rect(-5.28, 2.26, -5.16, 2.42), 0, -L)
    for v, what in fronts:
        if what: window(p, E, v - v0, 1.1, 2.72, .85, .02)
        else: E.relief(p(DOOR), rect(v - v0 - .5, .5, v - v0 + .5, 2.75), .07, -.05); E.relief(p(PANE, GLASS), rect(v - v0 - .36, 1.4, v - v0 + .36, 2.65), .09, 0); HOUSE.block(p(STEP), 1.3, 2.1, v - .8, v + .8, FOOT, .3)
    W.relief(p(SHUTTER, DARK), rect(L / 2 - .6, 0, L / 2 + .6, 2.1), .05, -.05)
    for v in np.linspace(v0 + .4, v1 - .4, 4): HOUSE.round(p(WHITE), -4.95, v, FOOT, 2.36, .09, n=8)


def pavilion(p, u0, u1, v0, v1, eave, deck, top, run, over, fronts, longs, stacks):
    """A pavilion under eaves at (u0..u1, v0..v1): two windows to the front, and those of the long sides at the given u."""
    a0, a1, b0, b1 = u0 + over, u1 - over, v0 + over, v1 - over; HOUSE.block(p(RENDER), a0, a1, b0, b1, FOOT, eave); HOUSE.block(p(RENDER), a0 - .07, a1 + .07, b0 - .07, b1 + .07, FOOT, .4); hipped(p, u0, u1, v0, v1, eave, deck, top, run)
    S, E, N, W = HOUSE.sides(a0, a1, b0, b1)
    for v in fronts: window(p, E, v - b0, 1.15, 3.1, 1.05); window(p, W, b1 - v, 1.15, 3.1, 1.05)
    for u in longs[0]: window(p, S, u - a0, 1.15, 3.1, 1.0)
    for u in longs[1]: window(p, N, a1 - u, 1.15, 3.1, 1.0)
    for c in stacks: chimney(p, *c)


def old_government_house():
    p = Paint(); main(p)
    link(p, 9.2, 17.1, -3.3, [(12.2, 1), (15.2, 0)]); link(p, -17.8, -9.9, -3.3, [(-12.7, 1), (-15.6, 1)])
    pavilion(p, -16.2, 4.3, 16.25, 27.1, 3.95, 6.05, 6.4, 3.65, .9, (19.7, 23.7), ((-14, -11.4, -8.8, -6.2), (-13.5, -9, -4, .5)), [(-3.9, 23.1, .9, 1.1, 5.9, 7.4)])
    pavilion(p, -12.0, 4.5, -27.8, -17.05, 3.7, 5.8, 6.15, 3.6, .9, (-24.4, -20.4), ((-9, -5, -1, 2.2), (-9.3, -6.7)), [(-6.8, -23.4, .9, 1.1, 5.7, 7.1), (-1.7, -23.9, .9, .8, 5.7, 7.0)])
    return p.models('Old Government House')
