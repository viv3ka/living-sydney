"""Clarke's as it was: its first stage, its two later forms, and the Wooden Wing that stood behind it from 1920 to 1963. Every version is today's model
(cities/trinity/clarkes.py) drawn for a year, so what survives is the same geometry; only the differences are written there or here.

From the history session's dossier on Clarke's, and the same photographs and plan that today's model is read from.

1883-1888  The first stage, begun late in 1882, lived in from July 1883. It ended at the buttress at b 15.05: likely, from four signs that agree: downpipes each
           side of that buttress and a drain beside them on the Board of Works plan of 1897; a line down the north roof there about 1920 (MM 000002); a
           change in the south slates in 1935 (MM 000177); and the count, since two and a half bays of rooms, front and back, on two floors, make the
           ten rooms that the second stage added. Against it, the Australasian Sketcher's engraving of 11 March 1885 shows another window past
           that buttress at its very edge; the engraver may have followed the architect's drawing. The west end wall is a GUESS: plain brick, closing the two
           roofs, and the cloister stopping with it. No picture of it is known.
1888-1912  Finished by Arthur Blacket, opened 30 July 1888: as today but for the west end, one low floor behind the cloister's parapet (photograph of about
           1903, MM 002558; footprint on the plan of 1897; battlements on its west and north sides assumed from the south's); a full stack on the west
           gable; iron finials on every gable; the cloister running on to b 50, where Bishops' met it; and toward the court a low wing battlemented all
           round, shorter than today's, with a door in its north end, under a great stack on the cross wing's east wall (the engraving; both still there
           about 1920, MM 000002). That stack's height is read off the engraving, to about a metre.
1912-1920  The west end given its upper floor. The year is a GUESS between two photographs, about 1903 without it and about 1920 with it. If it was built for
           baths, as its wide low windows suggest, it is later than 1908, when The Fleur-de-Lys (vol. 1, no. 3, known to us second hand) joked that
           Clarke's men went to Bishops' for hot water.
1920-1935  The Wooden Wing on the ground behind: 24 rooms for students back from the war, built by Clements Langford over the summer of 1919-20.
1935-1957  The cloister's blank west end opened in an arch and joined to Behan's, which opened that year: its north end was still under scaffolding in
           1934 (MM 000175), and The Fleur-de-Lys of October 1935 shows the join complete.
1957-1963  The court side rebuilt when the Common Room was enlarged in the late 1950s (Trinity Today, November 2017): the year within that is a guess, and so is
           taking the two stacks down then; they are gone in photographs of 1962-63 and 1970. The wing was pulled down in the summer of 1962-63.
After that the one change outside is that two gables lost their iron finials, after 1976.

The Wooden Wing is read from the dossier's fitting of an aerial, a college plan and a photograph of 1962-63 (MM 003045): walls b 38.6 to 47.8 and a 86.0 to 127.0 (the north
end to 1.5 m, the rest to 0.7), eaves 45.8, ridge 48.7 (to 0.4). Weatherboard, a hipped roof of corrugated iron, dark red by 1962; eleven windows and a
door to the west (MM 000167, 1935, and MM 003045), ten windows to the east (MM 003046). Its two end walls are in no photograph and are drawn blank; the
boards' brown before 1962 is not known from a colour picture. Left out: the clothes lines, the pole and its wires, the fences.
"""
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.trinity.clarkes import clarkes, WEST, LINK, JOIN, COURT, IRON, G
from cities.trinity.kit import Kit

WING, FLOOR, FOOT, EAVE, RIDGE = (38.6, 47.8, 86.0, 127.0), 42.75, 42.35, 45.8, 48.7       # FOOT: where the boards stop, just off the ground


def wooden_wing():
    k = Kit(); F = k.F; board, iron, trim, stump, step = k.c('#6b4a42'), k.c('#74403c'), k.c('#54434a'), k.c('#4a4440'), k.c('#8d8a84'); b0, b1, a0, a1 = WING; lap, n = .2, 17
    F.block(stump, (b0 + .1, b1 - .1, a0 + .1, a1 - .1), G, FOOT + .1)
    teeth = [(-.15, FOOT)] + [q for i in range(n) for q in ((.05, FOOT + i * lap), (.01, FOOT + (i + 1) * lap))] + [(-.15, FOOT + n * lap)]                  # the boards, each lapping the next
    for _, W, h in F.faces((b0, b1, a0, a1)): W.moved(turn=90).relief(board, Polygon(teeth), h, -h)
    F.block(board, (b0 + .1, b1 - .1, a0 + .1, a1 - .1), FOOT, EAVE)
    o = .45; F.block(trim, (b0 - o, b1 + o, a0 - o, a1 + o), EAVE - .12, EAVE, .05); m = (b0 + b1) / 2; F.frustum(iron, (b0 - o, b1 + o, a0 - o, a1 + o), (m - .05, m + .05, a0 + 3, a1 - 3), EAVE - .01, RIDGE); F.block(iron, (m - .13, m + .13, a0 + 2.95, a1 - 2.95), RIDGE - .08, RIDGE + .05)
    def window(X):
        z0, z1, zm = 43.3, 45.2, 44.25; X.relief(trim, rect(-.6, z0, .6, z1).difference(unary_union([rect(-.47, z0 + .1, .47, zm - .03)] + [rect(x0, y0, x1, y1) for x0, x1 in ((-.47, -.02), (.02, .47)) for y0, y1 in ((zm + .03, 44.64), (44.68, z1 - .1))])), .14, -.1)
        X.box(k.gl, -.5, .5, z0 + .05, z1 - .05, -.1, .08); X.box(trim, -.68, .68, z0 - .08, z0 + .01, -.1, .2); X.box(trim, -.16, .16, 45.42, 45.58, -.1, .12)
    p = (a1 - a0) / 12; W, E = F.wall(b0, 0, 'W'), F.wall(b1, 0, 'E'); at = [-(a1 - (i + .5) * p) for i in range(12)]
    k.row(W, at[:10] + at[11:], window); k.row(E, [a0 + (1.2 + i) * p for i in range(10)], window)
    X = k.at(W, at[10]); X.relief(trim, rect(-.55, FLOOR, .55, 45.0).difference(rect(-.43, FLOOR - 1, .43, 44.88)), .14, -.1); X.box(k.c('#3f3a3c'), -.44, .44, FLOOR, 44.89, -.1, .08); X.box(step, -.7, .7, G, FLOOR, 0, .35); X.box(step, -.7, .7, G, FLOOR - .2, 0, .7)
    X = k.at(W, (at[5] + at[6]) / 2); X.box(trim, -.05, .05, 42.4, EAVE - .1, -.05, .13)
    k.turned(iron, 41.0, 87.9, [(.22, 46.3), (.22, 47.4), (.36, 47.45), (.36, 47.55), (.05, 47.85)], 8); [k.turned(trim, b, 87.4, [(.06, 46.0), (.06, z)], 6) for b, z in ((43.6, 48.3), (44.3, 47.9))]                                                  # over the showers
    return k.out('The Wooden Wing')


def first_stage(): return clarkes(1885)
def finished(): return clarkes(1903)
def with_link(): return clarkes(1915)
def with_wing(): return clarkes(1925) + wooden_wing()
def joined(): return clarkes(1935) + wooden_wing()
def court_rebuilt(): return clarkes(1960) + wooden_wing()
def after_the_wing(): return clarkes(1970)


PAST = [(1883, WEST, first_stage, 'the first stage'),
        (WEST, LINK, finished, 'finished, with one low floor at the west end'),
        (LINK, 1920, with_link, 'the west end given its upper floor'),
        (1920, JOIN, with_wing, 'with the Wooden Wing behind'),
        (JOIN, COURT, joined, "the cloister joined to Behan's"),
        (COURT, 1963, court_rebuilt, 'the court side rebuilt, the Wooden Wing in its last years'),
        (1963, IRON + 1, after_the_wing, 'the Wooden Wing gone; iron still on every gable, the court battlements bare of creeper')]
