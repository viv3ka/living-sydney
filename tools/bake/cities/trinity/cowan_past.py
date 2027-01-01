"""Cowan's past: the first stage of 1962, and the whole building with its first windows. Not on the map. Both are today's building (cowan.building) in another year, so the
walls, stones, levels, roofs and north stair are the same geometry; only what follows differs.

1962 to 1965, the first stage ("the new wing"; almost complete on 19 November 1962, the second stage nearly done in November 1964 and its paving laid in February 1965).
  Today's building from its north end to the south stair's north jamb, where a plain brick wall closed it, a door on each floor and a steel fire escape before them.
  Rests on MM 003072, from the lawn's south-east (Trinity College Archives; on the college's timeline as "1965_cowan_mm-003072", dated 1962 by the archive's own note). Its camera was fitted
  through eleven of today's surveyed or measured points, 0.5 to 4 pixels out (20 pixels to a metre). The end wall falls at a -25.25, give or take 0.1: exactly the line of the south stair's
  north jamb, so that wall is still there, inside. Its west corner comes out at b -27.4, today's west wall being at -27.74.
  The escape is read through the same camera, in two lanes: a landing at each floor by the wall, a flight down it to a half landing at the east, and a second flight back
  outside it, on three pairs of posts. Its place along the wall, landings and posts are good to about 0.3 m; its depth (1.9 m), treads and rails are estimated, and so are the doors, of
  which the top one shows in part, at b -23.3 to -22.6, on the line of today's corridor.
1965 to 2015, the whole building: today's form with its first windows: white frames in two sashes with an upright between them, seen in colour in 1976 (MM 004995, which fits
  today's model to a pixel) and in 2009.
Both: a thin mast where the flagpole is, its top at 57.8 (1976; it is in the view of 1962 too). The flagpole's platform, seen by 2009, is left out of a version that mostly went without it, with
  the units, cowls, floodlights, sign and cupboard, of unknown date. The curtains are white in every photograph; which were drawn is made up.
No photograph shows the west front or the north end in either version: they are today's, with the first windows, which is a guess. For the first stage so is the eave over its south wall
  from the west corner inward.
Before 1962 this was open paddock behind a paling fence (plans of 1897 and 1919, air photographs of 1923 and 1945): nothing to draw.
"""
from shapely.geometry import Polygon
from cities.trinity.cowan import building, FLOORS, GROUND, STAGE


def first_stage():
    k = building(1962); W = k.F.wall(0, STAGE, 'S'); iron, frame, leaf = k.c('#33363a'), k.c('#22272f'), k.c('#a5a39b')
    for z in FLOORS: W.box(frame, -23.4, -22.4, z, z + 2.3, -.1, .04); W.box(leaf, -23.32, -22.48, z + .03, z + 2.05, 0, .08); W.box(k.gl, -23.32, -22.48, z + 2.1, z + 2.25, 0, .07)
    escape(k, W, iron); return k.out('Cowan, first stage')


def escape(k, W, iron):
    """The fire escape: u is b along the end wall, d out from it. I and O are its inner and outer lanes."""
    I, O = (.12, .95), (1.05, 1.9); w0, w1, e0, e1 = -25.7, -24.6, -20.5, -19.4
    def rail(pts, d):                                                                          # two rails through (u, w), with a post at each end
        for h in (.5, 1.0):
            for (a, x), (b, y) in zip(pts, pts[1:]): W.relief(iron, Polygon([(a, x + h - .04), (b, y + h - .04), (b, y + h), (a, x + h)]), d + .02, d - .02)
        for a, x in pts: W.box(iron, a - .02, a + .02, x - .1, x + 1.0, d - .02, d + .02)
    def flight(a, x, b, y, lane, rails):                                                       # from (a, x) down to (b, y): two strings and its treads
        for d in lane: s = .02 if d == lane[0] else -.02; W.relief(iron, Polygon([(a, x - .22), (b, y - .22), (b, y), (a, x)]), d + s + .02, d + s - .02)
        n = 7
        for i in range(1, n): u, w = a + (b - a) * i / n, x + (y - x) * i / n; W.box(iron, u - .12, u + .12, w - .035, w, lane[0] + .03, lane[1] - .03)
        for d in rails: rail([(a, x), (b, y)], d)
    for i in (3, 2, 1):
        z, low = FLOORS[i], FLOORS[i - 1]; half = (z + low) / 2; top = i == 3
        W.box(iron, w0 if not top else w1, -22.3, z - .1, z - .01, *I)                         # the landing at the floor, by the doors
        if not top: W.box(iron, w0, w1, z - .1, z - .01, I[1] - .01, O[1]); rail([(w0, z), (w1, z)], O[1] - .03); W.box(iron, w0 - .02, w0 + .02, z + .96, z + 1.0, I[0], O[1]); W.box(iron, w0 - .02, w0 + .02, z + .46, z + .5, I[0], O[1])
        rail([(w1, z), (-22.3, z)], I[1] - .03)
        W.box(iron, w1 - .05, w1 + .05, z - .16, z - .02, I[0], O[1])                         # a beam across both lanes, post to post
        if top: W.box(iron, w1 - .02, w1 + .02, z + .96, z + 1.0, *I)
        flight(-22.3, z, e0, half, I, (I[1] - .03,))
        W.box(iron, e0, e1, half - .1, half - .01, I[0], O[1]); W.box(iron, -22.1, e0 + .01, half - .09, half - .02, *O)   # the half landing, and its arm along the outer lane
        rail([(-22.1, half), (e1, half)], O[1] - .03)
        for h in (.5, 1.0): W.box(iron, e1 - .02, e1 + .02, half + h - .04, half + h, I[0], O[1])
        flight(-22.1, half, w1, low if i > 1 else FLOORS[0] - .6, O, (O[0] + .03, O[1] - .03))
    for u, d, z in ((-24.6, 1.84, FLOORS[3]), (-24.6, .18, FLOORS[3]), (-22.1, 1.84, (FLOORS[2] + FLOORS[3]) / 2), (-22.1, 1.11, (FLOORS[2] + FLOORS[3]) / 2), (-20.5, 1.84, (FLOORS[2] + FLOORS[3]) / 2), (-20.5, .18, (FLOORS[2] + FLOORS[3]) / 2)):
        W.box(iron, u - .06, u + .06, GROUND, z - .05, d - .06, d + .06)


def first_windows(): return building(1965).out('Cowan')


PAST = [(1962, 1965, first_stage, 'the first stage: one stair, a bare end wall and a fire escape'), (1965, 2015, first_windows, 'the whole building, with its first white windows')]
