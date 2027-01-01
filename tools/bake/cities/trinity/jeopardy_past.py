"""Jeopardy's earlier forms: the same building as jeopardy.py draws, asked for by year, so that whatever stands today is the very same geometry.

  1958 to 1987   The Memorial Building as McGlashan and Everist left it: the long block and the glass stair, an open iron stair on the bare south end, pale
                 window frames with a broad post in the middle of every narrow window, and nothing on the roof.
  1987 to 2012   With the south block, three flats for tutors and visiting fellows, in place of the iron stair. The old windows were still in.
  Today's form dates from the double glazing, hydronic heating and roof plant of 2012-13. Before 1958 there was lawn, a path and the end of a tennis court.

Rests on
  The dossier of the research session history-south (.geo/trinity/history/jeopardy): the college newsletters of January and June 1987 for the south block, the
    annual reports of 2012 and 2013 for the windows, a photograph of 1959-63 from the air, a slide of 1968 (no plant; frames and posts off-white; brick and
    panels much as now) and one from the chapel's spire of about 1987.
  The college's photograph of the completed building, 1958 (MM 003066), from the south-west. A camera fitted to fifteen points of today's front (the strips' ends and module
    lines, the south corner's top and foot) leaves 6 pixels at worst, most under 2, and puts the end wall where today's two blocks meet, a -72.8.

The iron stair is read off that photograph with that camera, to about 0.1 m as far as the half landing: five broad steps up eastward to a landing by the ground floor's door;
a flight back west beside the wall, 1.05 m wide, to a half landing 2.2 m broad whose pale edge is at 44.4 m AHD; the next flight east again on the outside, its treads seen through the
tree; a newel, and two rails round each landing, the eastern pair starting at the wall; a post under the outer corner. Its upper two storeys are behind the tree: glimpses of a beam and of rails at the same slope
say that it went on, and it is drawn repeating. Estimated: that repeat, its landings' eastern edge, the doors on to it, and the post at that end. The dossier's reading, with the pale edge at the first
floor and the stair reaching 10 m south, came from a looser fit and is not followed.
Estimated too: that the south wall's downpipe is as old as the block, that the south block's own windows had pale frames until 2012, and the colour of the iron.
"""
from shapely.geometry import Polygon
from cities.trinity.jeopardy import END, FLOORS, jeopardy

WALL, MID, OUT = END - .08, -73.97, -75.1                          # the iron stair's two flights, side by side: by the wall, and outside
TURN, TOP, FOOT, FAR = 75.35, 76.0, 77.62, 79.7                     # from west to east: the half landings' edge, where the flights leave them, where they meet the floors' landings, and those landings' end
GROUND, LOW, HALF = 41.78, 42.88, 1.47


def iron_stair(k, brick, slab, pale, sash, dull, cap):
    F = k.F; iron, tread, edge = k.c('#3d3c3d'), k.c('#c9c1ae'), k.c('#dad6ca'); floors = (LOW, *FLOORS[1:])
    def landing(q, z):
        F.block(edge, q, z - .2, z); F.block(iron, (q[0] + .12, q[1] - .05, q[2] + .05, q[3] - .05), z - .36, z - .2)
    def rails(b0, a0, b1, a1, z):
        for h in (.42, .84): F.block(iron, (min(b0, b1) - .02, max(b0, b1) + .02, min(a0, a1) - .02, max(a0, a1) + .02), z + h - .02, z + h + .02)
    def flight(b0, z0, b1, z1, a0, a1, open_side):
        """Open treads between two iron strings from (b0, z0) up to (b1, z1), with two sloping rails on the side away from the wall."""
        n = 7; s = F.wall(0, 0, 'S'); w, e = sorted(((b0, z0), (b1, z1)))
        for i in range(1, n): t = i / n; b = b0 + (b1 - b0) * t; F.block(tread, (b - .15, b + .15, a0 + .03, a1 - .03), z0 + (z1 - z0) * t - .06, z0 + (z1 - z0) * t)
        bar = lambda lo, hi, a, t: s.moved(d=-a).relief(iron, Polygon([(w[0], w[1] + lo), (e[0], e[1] + lo), (e[0], e[1] + hi), (w[0], w[1] + hi)]), t, -t)
        for a in (a0 + .05, a1 - .05): bar(-.3, -.08, a, .03)
        for h in (.42, .84): bar(h - .02, h + .02, open_side, .02)
    for i in range(5): b = FOOT - .85 + .25 * i; F.block(tread, (b - .16, b + .16, OUT + .04, MID - .04), GROUND + .18 * (i + 1) - .07, GROUND + .18 * (i + 1))          # broad open steps
    for a in (OUT + .08, MID - .08): F.wall(0, a, 'S').relief(iron, Polygon([(FOOT - 1.3, 41.5), (FOOT - 1.1, 41.5), (FOOT + .1, floors[0] - .36), (FOOT + .1, floors[0] - .2), (FOOT - 1.3, GROUND)]), .03, -.03)
    for i, z in enumerate(floors):
        landing((FOOT, FAR, OUT, WALL), z); rails(FAR, OUT, FAR, WALL, z); rails(FOOT + (0 if i else .25), OUT, FAR, OUT, z)
        F.block(iron, (FOOT + .2, FOOT + .26, MID - .03, MID + .03), z, z + .88)
        D = F.wall(0, END, 'S'); D.box(sash, 78.0, 79.4, z + .1, z + 2.2, -.1, .05); D.box(dull, 78.12, 79.28, z + .2, z + 2.08, 0, .08)
        if i == len(floors) - 1: continue
        h = z + HALF; landing((TURN, TOP, OUT, WALL), h); rails(TURN, OUT, TURN, WALL, h); rails(TURN, OUT, TOP, OUT, h); F.block(iron, (TURN - .025, TURN + .025, OUT - .025, OUT + .025), h, h + .88)
        flight(FOOT, z, TOP, h, MID + .02, WALL, MID + .05); flight(TOP, h, FOOT, floors[i + 1], OUT, MID - .02, OUT + .02)
    for b in (76.3, FAR - .05): F.block(iron, (b - .05, b + .05, OUT - .05, OUT + .05), 41.3, floors[-1] + .88)


def memorial_building_1958(): return jeopardy(1958, 'Memorial Building', iron_stair)
def jeopardy_1987(): return jeopardy(1987)


PAST = [(1958, 1987, memorial_building_1958, 'the long block and glass stair, with an iron stair on the south end'),
        (1987, 2012, jeopardy_1987, "the tutors' flats added to the south; the first windows still in, and nothing on the roof")]
