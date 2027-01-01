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
           round, shorter than today's, with a door in its north end, under a great stack on the cross wing's east wall. That door is measured: the
           college's photograph of students on the wood heap (MM 000453, 1950s), taken for the west end, has the low wing's string, corner and levels, and
           shows it stone for stone, by then bricked up. The stack's height is read off the engraving of 1885, to about a metre.
1912-1920  The west end given its upper floor, with a plain parapet but for the south side's battlements, a window to each floor on its west face (aerial of 1923)
           and the first state's string left running round it. A flagpole in the stair bay's cresting, there about 1920 and in 1935, and a small brick shed
           beside the north door, seen only about 1920 (MM 000002), come with it. The year is a GUESS between two photographs, about 1903 without it and about
           1920 with it. If it was built for baths, as its wide low windows suggest, it is later than 1908, when The Fleur-de-Lys (vol. 1, no. 3, known to us
           second hand) joked that Clarke's men went to Bishops' for hot water.
1920-1935  The Wooden Wing on the ground behind: 24 rooms for students back from the war, built by Clements Langford over the summer of 1919-20.
1935-1957  The cloister's blank west end opened in an arch and joined to Behan's, which opened that year: its north end was still under scaffolding in
           1934 (MM 000175), and The Fleur-de-Lys of October 1935 shows the join complete. The covered way behind the corner wall, which stood until Gourlay of
           2006-07, is drawn as a plain block: no picture shows it.
1957-1963  The court side rebuilt when the Common Room was enlarged in the late 1950s (Trinity Today, November 2017): the year within that is a guess, and so is
           taking the two stacks down then; they are gone in photographs of 1962-63 and 1970. The wing was pulled down in the summer of 1962-63.
1963-1969  The wing gone.
1969-1977  Restored, the west part from January 1969 and the east in 1970 (James Grant, Perspective of a Century, 1972, page 183): an enclosed bridge to Upper
           Bishops', and a glazed entry in the porch. Iron still stood on every gable in 1976; since then three have lost it, and creeper has covered the
           court's battlements. 1977 is only the year after the last photograph to show it. When the west gable's stack was cut down is not known:
           whole in 1935, a stump in the survey of 2018.
In every state before 1969 the porch has plain timber doors, a GUESS: no picture shows what the glazed entry replaced. Grant calls the second stage "an exact
replica of the old" (pages 59-63), which is why both are carved and moulded alike here.

The Wooden Wing: its plan is the dossier's (an aerial of the 1920s, the college plan, which writes the gap to Clarke's wall as 14 ft 8 1/2 in), its
levels and its place from east to west solved in the photograph of 1962-63 (MM 003045) together with the camera: walls b 37.9 to 47.1 and a 85.5 to 126.5 (the north
end to 1.5 m, the rest to 0.5), eaves 46.3, ridge 49.05 (to 0.3), on ground that the survey has at 42.7 to 43.1. Weatherboard, a hipped roof of corrugated
iron, dark red by 1962; eleven windows and a door to the west (MM 000167, 1935, and MM 003045), ten windows to the east (MM 003046). Its two end walls are in
no photograph and are drawn blank; the boards' brown before 1962 is not known from a colour picture.

How they line up. Every state is drawn in today's frame from today's parts, so what survives is the same triangle for triangle. Each was also put to its own
photograph: the camera solved from what still stands and the model drawn through it. About 1903 (MM 002558) and 1935 (MM 000177) the stacks, windows, arches and
columns fall for the most part within 0.1 m of the picture, in 1962-63 the north front within 0.2 m (the west gable and its stack are up to 0.3 m off). The
first stage and the years 1912-1920 and 1963-1977 were not tested so: the engraving of 1885 is not true enough in perspective, and the others differ little. That test moved today's model as well: the cloister, its
arches, floor and battlements had all stood 0.4 m too high, and the west gable 0.3 m too far east.

Left out in every state: creeper, which covered much of the south front by 1920; the fenced yard against the low wing's east wall and a shed there in the
1950s; a screen wall between the wing and the stair bay in 1923; clothes lines, poles and wires.
"""
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.trinity.clarkes import clarkes, WEST, LINK, JOIN, COURT, BRIDGE, IRON, G
from cities.trinity.kit import Kit

WING, FLOOR, FOOT, EAVE, RIDGE = (37.9, 47.1, 85.5, 126.5), 43.25, 42.85, 46.32, 49.05       # FOOT: where the boards stop, just off the ground


def wooden_wing():
    k = Kit(); F = k.F; board, iron, trim, stump, step = k.c('#6b4a42'), k.c('#74403c'), k.c('#54434a'), k.c('#4a4440'), k.c('#8d8a84'); b0, b1, a0, a1 = WING; lap, n = .2, 17
    F.block(stump, (b0 + .1, b1 - .1, a0 + .1, a1 - .1), G, FOOT + .1)
    teeth = [(-.15, FOOT)] + [q for i in range(n) for q in ((.05, FOOT + i * lap), (.01, FOOT + (i + 1) * lap))] + [(-.15, FOOT + n * lap)]                  # the boards, each lapping the next
    for _, W, h in F.faces((b0, b1, a0, a1)): W.moved(turn=90).relief(board, Polygon(teeth), h, -h)
    F.block(board, (b0 + .1, b1 - .1, a0 + .1, a1 - .1), FOOT, EAVE)
    o = .45; F.block(trim, (b0 - o, b1 + o, a0 - o, a1 + o), EAVE - .12, EAVE, .05); m = (b0 + b1) / 2; F.frustum(iron, (b0 - o, b1 + o, a0 - o, a1 + o), (m - .05, m + .05, a0 + 1.35, a1 - 1.35), EAVE - .01, RIDGE); F.block(iron, (m - .13, m + .13, a0 + 1.3, a1 - 1.3), RIDGE - .08, RIDGE + .05)
    def window(X):
        z0, z1, zm = 43.8, 45.7, 44.75; X.relief(trim, rect(-.6, z0, .6, z1).difference(unary_union([rect(-.47, z0 + .1, .47, zm - .03)] + [rect(x0, y0, x1, y1) for x0, x1 in ((-.47, -.02), (.02, .47)) for y0, y1 in ((zm + .03, 45.14), (45.18, z1 - .1))])), .14, -.1)
        X.box(k.gl, -.5, .5, z0 + .05, z1 - .05, -.1, .08); X.box(trim, -.68, .68, z0 - .08, z0 + .01, -.1, .2); X.box(trim, -.16, .16, 45.92, 46.08, -.1, .12)
    p = (a1 - a0) / 12; W, E = F.wall(b0, 0, 'W'), F.wall(b1, 0, 'E'); at = [-(a1 - (i + .5) * p) for i in range(12)]
    k.row(W, at[:10] + at[11:], window); k.row(E, [a0 + (1.2 + i) * p for i in range(10)], window)
    X = k.at(W, at[10]); X.relief(trim, rect(-.55, FLOOR, .55, 45.5).difference(rect(-.43, FLOOR - 1, .43, 45.38)), .14, -.1); X.box(k.c('#3f3a3c'), -.44, .44, FLOOR, 45.39, -.1, .08); X.box(step, -.7, .7, G, FLOOR, 0, .35); X.box(step, -.7, .7, G, FLOOR - .2, 0, .7)
    X = k.at(W, (at[5] + at[6]) / 2); X.box(trim, -.05, .05, 42.9, EAVE - .1, -.05, .13)
    k.turned(iron, 40.3, 86.4, [(.22, 46.6), (.22, 47.9), (.36, 47.95), (.36, 48.05), (.05, 48.35)], 8); [k.turned(trim, b, 86.1, [(.06, 46.4), (.06, z)], 6) for b, z in ((39.3, 48.6), (41.2, 48.5))]                                                  # over the showers
    return k.out('The Wooden Wing')


def first_stage(): return clarkes(1885)
def finished(): return clarkes(1903)
def with_link(): return clarkes(1915)
def with_wing(): return clarkes(1925) + wooden_wing()
def joined(): return clarkes(1935) + wooden_wing()
def court_rebuilt(): return clarkes(1960) + wooden_wing()
def after_the_wing(): return clarkes(1965)
def restored(): return clarkes(1972)


PAST = [(1883, WEST, first_stage, 'the first stage'),
        (WEST, LINK, finished, 'finished, with one low floor at the west end'),
        (LINK, 1920, with_link, 'the west end given its upper floor'),
        (1920, JOIN, with_wing, 'with the Wooden Wing behind'),
        (JOIN, COURT, joined, "the cloister joined to Behan's"),
        (COURT, 1963, court_rebuilt, 'the court side rebuilt, the Wooden Wing in its last years'),
        (1963, BRIDGE, after_the_wing, 'the Wooden Wing gone'),
        (BRIDGE, IRON + 1, restored, "restored, and bridged to Bishops'; iron still on every gable, the court battlements bare of creeper")]
