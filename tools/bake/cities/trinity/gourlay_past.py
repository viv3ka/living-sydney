"""What stood on Gourlay's plot before it: the Woodheap, where the college stacked its firewood, in the corner between Clarke's blind west end and Behan's north gable.

A SKETCH, not a measured building. Gourlay itself has looked the same outside since 2007, so this is the plot's only earlier state with anything standing on it; the corner was open
ground on the Board of Works' plan of 1897 and in an aerial of 1923. 1935 is when Behan's building made the corner; when wood was first stacked there is not recorded. It was there
by 1957, and the plot was cleared in 2006.

It rests on one photograph: "students on the wood heap", 1950s, "at the back of Clarke Building" (Trinity College Archives, MM 000453). It shows cut logs on bare ground before a brick
wall, and at the wall's left-hand corner the near end of a shed: a rough post, a heavy beam, darkness behind, and a boarded door standing open against the brickwork.
  Measured, by counting the wall's brick courses (86 mm each, so 180 pixels to a metre): the shed's opening 2.25 m high, its beam 0.3 m deep, its post 0.18 m, the door 1.8 m wide and
    2.1 m high; logs 0.45 to 0.6 m long and 0.15 to 0.3 m through.
  Guessed: everything else. The shed runs out of the picture, so its length (2.8 m), depth (2.4 m), back, sides and sheet-iron roof are invented; so are the heap's extent (3.4 by 2.2 m)
    and height (0.9 m), which the sitting men hide, and how the logs lie.
  Where: the wall is taken to be the west face of Clarke's west block (b -3.7), its left-hand corner the north one (a 80.7). Its moulding stands 3.7 m above the ground in the photograph,
    and Clarke's is drawn with one at about 5 m, so this is likely but not proved. The wall is Clarke's and is not drawn here, nor the doorway bricked up in it.
The ground is the app's (gourlay.py says how it lies).
"""
import math
from shapely.geometry import Polygon
from cities.trinity.kit import Kit

WALL, CORNER, GROUND = -3.7, 80.7, 41.80                            # the brick wall's plane, its north corner, and the ground before it


def woodheap():
    k = Kit(); F = k.F; c = k.c; post, board, door, iron, bark, wood = c('#6d6152'), c('#85796a'), c('#b3a893'), c('#8f8f8c'), c('#5d5144'), c('#bb9c6f')
    z, b1, b0, a0, a1 = GROUND, WALL - .05, WALL - 2.45, CORNER + .02, CORNER + 2.82                                       # the shed: open to the west, leaning on nothing that is known
    for b in (b0 + .09, b1 - .09):
        for a in (a0 + .09, a1 - .09): F.block(post, (b - .09, b + .09, a - .09, a + .09), z - .5, z + (2.3 if b < WALL - 1 else 2.75))
    F.block(post, (b0 - .04, b0 + .2, a0 - .35, a1 + .15), z + 2.25, z + 2.55); F.block(board, (b1 - .06, b1, a0 + .18, a1 - .18), z - .5, z + 2.7)
    X = F.wall(0, a1, 'N'); X.relief(board, Polygon([(-b1 + .18, z - .5), (-b0 - .18, z - .5), (-b0 - .18, z + 2.3), (-b1 + .18, z + 2.66)]), -.04, -.1)
    X = F.wall(0, (a0 + a1) / 2, 'N'); X.relief(iron, Polygon([(-b1, z + 2.78), (-b0 + .2, z + 2.53), (-b0 + .2, z + 2.57), (-b1, z + 2.82)]), 1.55, -1.6)
    F.block(door, (WALL - .16, WALL - .1, CORNER - 1.85, CORNER - .05), z + .05, z + 2.15)                                  # the door, open against the brickwork
    def log(b, a, h, r, n, turn):
        """A log lying at (b, a), its middle h up: bark round it, pale sawn ends."""
        W = F.wall(b, a, turn); ring = Polygon([(r * math.cos(t), z + h + r * math.sin(t)) for t in (math.pi / 8 * (2 * i + 1) for i in range(8))]); W.relief(bark, ring, n / 2, -n / 2)
        for s in (1, -1): W.relief(wood, ring.buffer(-.02, join_style='mitre'), *((n / 2 + .016, n / 2 - .02) if s > 0 else (-n / 2 + .02, -n / 2 - .016)))
    for tier, (rows, cols) in enumerate(((5, 7), (4, 6), (3, 4), (1, 3))):                                                 # the heap: four loose tiers, each log a little out of line with the next
        for i in range(rows):
            for j in range(cols):
                t = (i * 37 + j * 23 + tier * 11) % 17 / 17; log(-7.1 + (i - (rows - 1) / 2) * .58 + .1 * t, 77.2 + (j - (cols - 1) / 2) * .46 + .12 * (t - .5), .12 + .23 * tier + .03 * t, .09 + .055 * t, .46 + .13 * t, 90 + 34 * (t - .5))
    for b, a, t in ((-9.3, 75.9, 20), (-9.0, 78.9, 70), (-5.0, 79.3, 110), (-5.3, 75.1, 150)): log(b, a, .1, .12, .5, t)   # and a few that rolled off it
    return k.out('The Woodheap')


PAST = [(1935, 2006, woodheap, 'the firewood yard, a sketch from one photograph')]
