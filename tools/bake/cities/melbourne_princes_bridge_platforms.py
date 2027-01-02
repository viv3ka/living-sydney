"""Princes Bridge station's platforms, Melbourne, 1879 to 1997: gone but for platform 14, and drawn only in the years they stood (tools/years/melbourne_square.py), in
Federation Square's own frame.

  1879  one long platform against the wall of Flinders Street, under a gabled awning on iron columns, with a covered footbridge from the street to a weatherboard
        stair house near its east end ("PRINCES BRIDGE STATION LOOKING WEST C1885", Wikimedia Commons).
  1910  an island, 15 on its south side and 16 on its north, in its place; and beyond a fence platform 1 East, which ran on from Flinders Street's platform 1.
  1964  all of it lowered and rebuilt: a narrower island, and platform 14, until 1997.

Sources. "Flinders Street looking east from Swanston Street" (1913 or 1914, Commons), through the camera solved for the street building: platform 1 East's edges, the fence, the
footbridge and the awning's line. victorianrailways.net (looked at only): "Looking towards the buffers on platform 16", with track 16 and a siding, 17, beside it, and "Looking east
along platforms 15 and 16", the awning's columns, brackets and roof in proportion; an Epping train of 18 February 1988. OpenStreetMap (ODbL): platform 14 and the last tracks.

MEASURED  platform 1 East, a 50.2 to 55.7, and the fence at a 58, to about 1 m; tracks 16 and 17, a 74.1 and 77.6, to 0.5 m; the island of 1964, a 65.9 to 72.5.
LIKELY    the island of 1910, a 62.1 to 72.5: its north edge follows from track 16, and its width from the people standing on it. The footbridge, at b 94, to 5 m: it may have stood a
          little further east, where the map has Russell Street's extension. The awning's end, at b 82.
GUESS     how much higher the old platforms stood than platform 1 East, drawn as 0.6 m: a photograph of 1964 shows a step down and no figure was found. The width of 1879's platform, 11 m, which the stair house and the
          awning in its photograph need.
          The station before 1879, of which nothing was found. Every colour.
Left out: the signal boxes, posters, destination boards, lamps and seats.
"""
import functools, math
import numpy as np
from shapely.geometry import Polygon
from cities.classical import Frame, gon
from cities.melbourne_federation_square import AXIS, LAT, LON
from cities.painted import DARK, GARDENBRICK, GLASS, Paint

F = Frame(LON, LAT, AXIS)
BED, OLD, LOW, EAST = 5.45, 6.6, 6.0, 96.9                         # m AHD: the old tracks' ballast, the old platforms, platform 1 East and all those since 1964; and where the cutting ends
IRON, ROOF, PAVE, FACE, TIMBER = '#4d5a50', '#8f8a82', '#aaa399', '#6d675e', '#b9ab8c'
BRIDGE = 94.0


def _paint(): return Paint(1.15)


def _platform(p, b0, b1, a0, a1, top, foot):
    """A platform: its face, and an asphalt top with a paler edge."""
    F.block(p(FACE, DARK), (b0, b1, a0 + .25, a1 - .25), foot, top - .18); F.block(p('#c0b9ab', DARK), (b0, b1, a0, a1), top - .18, top - .03); F.block(p(PAVE, DARK), (b0, b1, a0 + .5, a1 - .5), top - .03, top + .03)


def _column(p, b, a, top, reach, south=True, north=True):
    """A cast column with its base, band and capital, and the brackets that spring from it along the truss: (b, a) its middle, the platform's top, how far the eaves reach past it."""
    m = p(IRON, DARK)
    for r, z0, z1, t in ((.17, 0, .42, 1), (.11, .42, 1.05, 1), (.14, 1.05, 1.3, 1), (.1, 1.3, 2.62, .88), (.17, 2.62, 2.8, 1), (.075, 2.8, 4.05, 1)): F.plan(m, gon(b, a, r, 8), top + z0, top + z1, t)
    X = F.wall(b, a, 'E')                                        # u runs north
    for s, run, rise in ([(1, reach, 3.5)] if north else []) + ([(-1, reach, 3.5)] if south else []):
        t = np.linspace(0, math.pi / 2, 6); c = [(s * run * (1 - math.cos(q)), top + 2.8 + (rise - 2.8) * math.sin(q)) for q in t]
        for (u0, w0), (u1, w1) in zip(c, c[1:]): m.beam(X.P(u0, w0, 0), X.P(u1, w1, 0), X.N, .06, .09)


def _awning(p, b0, b1, mid, half, rows, top, pitch=5.2):
    """A gabled roof of corrugated iron on rows of columns, arched braces between them at every truss."""
    eave, ridge = top + 3.55, top + 5.15; iron, dark = p(ROOF, DARK), p(IRON, DARK)
    for s in (-1, 1):                                            # each slope a thin slab
        X = F.wall(b0, mid, 'W'); q = Polygon([(0, ridge), (-s * half, eave), (-s * half, eave - .1), (0, ridge - .1)]); X.relief(iron, q, 0, -(b1 - b0)); F.block(p('#c9c2b2', DARK), (b0 - .02, b1 + .02, *sorted((mid + s * half, mid + s * (half + .07)))), eave - .22, eave + .05)
    F.block(p('#a39d93', DARK), (b0, b1, mid - .16, mid + .16), ridge - .06, ridge + .06); n = max(1, round((b1 - b0 - 1.2) / pitch)); at = np.linspace(b0 + .6, b1 - .6, n + 1)
    for b in at:
        X = F.wall(b, mid, 'E')
        for a in rows: _column(p, b, a, top, half - max(abs(r - mid) for r in rows), south=a <= mid + .01, north=a >= mid - .01)
        for s in (-1, 1): dark.beam(X.P(0, ridge - .16, 0), X.P(s * half, eave - .16, 0), X.N, .08, .12)
        if len(rows) > 1:
            g = (rows[1] - rows[0]) / 2; t = np.linspace(0, math.pi, 11); c = [(g * math.cos(k), top + 2.85 + 1.5 * math.sin(k)) for k in t]
            for (u0, w0), (u1, w1) in zip(c, c[1:]): dark.beam(X.P(u0, w0, 0), X.P(u1, w1, 0), X.N, .06, .1)
    for a in rows: F.block(dark, (b0, b1, a - .06, a + .06), top + 3.95, top + 4.15)


def early(p):
    """The long platform of 1879, and its awning."""
    _platform(p, -59.3, EAST, 68.6, 79.6, OLD, BED - .6); _awning(p, -58.5, 82, 74.3, 4.9, (71.3, 77.3), OLD)


def island(p):
    """The island of 1910. The street building's extension of about 1930 stands over its west end."""
    _platform(p, -59.3, EAST, 62.1, 72.5, OLD, BED - .6); _awning(p, -26.2, 82, 67.3, 5.3, (64.1, 70.5), OLD)


def island_west(p):
    """The awning over the island's west end, until the street building was lengthened over it."""
    _awning(p, -59.4, -26.3, 67.3, 5.3, (64.1, 70.5), OLD)


def one_east(p):
    """Platform 1 East, and the paling fence between it and track 15."""
    _platform(p, -113.2, 80, 50.2, 55.7, LOW, 4.6); F.block(p(TIMBER, DARK), (-58, 80, 57.95, 58.05), 4.9, 8.3); F.block(p('#8d8068', DARK), (-58, 80, 57.88, 58.12), 8.3, 8.42)
    for b in np.arange(-58, 80.1, 3.0): F.block(p('#8d8068', DARK), (b - .07, b + .07, 57.84, 57.96), 4.9, 8.3)


def _footbridge(p, south):
    """From a brick gateway on Flinders Street over the tracks to a weatherboard stair house on iron posts, whose stair goes down to the west. south: the
    house's southern side, over whichever platform there was."""
    q = south + 3.9
    b0, b1, floor = BRIDGE - 1.5, BRIDGE + 1.5, 10.75; board, dark, roof, trim = p('#b5a688', DARK), p(IRON, DARK), p(ROOF, DARK), p('#8d8068', DARK)
    F.block(trim, (b0, b1, q, 79.9), floor - .18, floor)
    for b in (b0, b1):                                           # the sides: a rail, close bars, posts and the eaves' beam
        F.block(dark, (b - .05, b + .05, q, 79.6), floor + 1.02, floor + 1.1); F.block(dark, (b - .04, b + .04, q, 79.6), floor + .12, floor + .18); F.block(dark, (b - .08, b + .08, q, 79.6), floor + 2.35, floor + 2.5)
        for a in np.arange(q + .3, 79.5, .4): F.block(dark, (b - .02, b + .02, a - .02, a + .02), floor + .18, floor + 1.02)
        for a in np.linspace(q + .2, 79.4, 5): F.block(dark, (b - .06, b + .06, a - .06, a + .06), floor, floor + 2.35)
    F.frustum(roof, (b0 - .25, b1 + .25, q - .2, 79.8), (BRIDGE - .04, BRIDGE + .04, q - .2, 79.8), floor + 2.5, floor + 3.2)
    h = (b0 - .2, b1 + .2, south, q); F.block(board, h, floor - .2, floor + 2.5); F.hip(roof, (h[0] - .35, h[1] + .35, h[2] - .35, h[3] + .35), floor + 2.5, floor + 3.6)      # the stair house
    for z in np.arange(floor + .1, floor + 2.4, .32): F.block(trim, (h[0] - .03, h[1] + .03, h[2] - .03, h[3] + .03), z, z + .04)
    X = F.wall(BRIDGE, h[2], 'S'); X.box(trim, -.5, .5, floor + .9, floor + 2.0, -.1, .07); X.box(p('#2c3336', GLASS), -.4, .4, floor + 1.0, floor + 1.9, -.1, .1)
    for b in (h[0] + .2, h[1] - .2):
        for a in (south + .3, q - .3): F.plan(dark, gon(b, a, .13, 8), OLD, floor - .2)
    run = 7.4; y = south + .2; Y = F.wall(0, y, 'S')                          # the flight, one solid: u runs east
    foot = h[0] - run; n = 20; step = [(foot + run * i / n, OLD + (floor - OLD) * k / n) for i in range(n) for k in (i, i + 1)] + [(h[0], floor)]
    under = [(h[0], floor - .45), (foot + .5, OLD)]; Y.relief(trim, Polygon(step + under), 0, -2.2)
    for d in (.02, -2.22): dark.beam(Y.P(foot, OLD + 1.05, d), Y.P(h[0], floor + 1.05, d), Y.N, .06, .08); [F.block(dark, (b - .03, b + .03, y - d - .03, y - d + .03), OLD + (floor - OLD) * (b - foot) / run - .1, OLD + (floor - OLD) * (b - foot) / run + 1.05) for b in np.linspace(foot + .1, h[0] - .1, 7)]
    F.frustum(roof, (foot - .3, h[0], y - .4, y + 2.6), (foot - .3, h[0], y + 1.06, y + 1.14), floor + 2.3, floor + 2.9)
    for b in (foot, foot + run / 2): F.plan(dark, gon(b, y - .1, .07, 6), OLD, floor + 2.3); F.plan(dark, gon(b, y + 2.3, .07, 6), OLD, floor + 2.3)
    brick = p('#a5705c', GARDENBRICK); cap = p('#cdc3ad', DARK)   # the gateway, its arch to the street
    for s in (-1, 1): F.block(brick, tuple(sorted((BRIDGE + s * 1.05, BRIDGE + s * 2.0))) + (79.7, 80.9), 9.6, 13.7); F.block(cap, tuple(sorted((BRIDGE + s * .97, BRIDGE + s * 2.08))) + (79.62, 80.98), 13.7, 13.95)
    X = F.wall(BRIDGE, 80.8, 'N'); t = np.linspace(0, math.pi, 13); arch = [(1.05 * math.cos(q), 12.75 + .8 * math.sin(q)) for q in t]
    for s in (-1, 1): X.relief(brick, Polygon([(0, 14.9), (s * 1.05, 14.3), (s * 1.05, 12.75)] + [(s * abs(u), w) for u, w in (arch[1:7] if s > 0 else arch[::-1][1:7])] ), 0, -1.0); cap.beam(X.P(0, 15.0, -.5), X.P(s * 1.15, 14.36, -.5), X.N, 1.2, .16)


def footbridge_early(p): _footbridge(p, 70.2)
def footbridge(p): _footbridge(p, 65.7)


def since1964(p):
    """The narrower island."""
    _platform(p, -24, EAST, 65.9, 72.5, LOW, 4.6); pole = p('#b9bcb8', DARK)
    F.plan(pole, gon(91.5, 69.2, .06, 6), LOW, LOW + 4.6); F.block(pole, (91.4, 91.6, 68.2, 70.2), LOW + 4.5, LOW + 4.6)


def fourteen(p):
    """Platform 14, with the width the lost track beside it leaves. It is still there, under the square."""
    _platform(p, -113.2, 31, 58.25, 62.5, LOW, 4.6)


PARTS = [(1879, 1910, early), (1879, 1910, footbridge_early), (1910, 1964, island), (1910, 1964, footbridge), (1910, 1930, island_west), (1910, 1964, one_east), (1964, 1997, since1964), (1964, 1999, fourteen)]      # (from, to, what)


@functools.lru_cache(None)
def part(f): p = _paint(); f(p); return p.models('Federation Square')


def station(year): return [m for y0, y1, f in PARTS if y0 <= year < y1 for m in part(f)]
def as1885(): return station(1885)
def as1950(): return station(1950)
def as1988(): return station(1988)
