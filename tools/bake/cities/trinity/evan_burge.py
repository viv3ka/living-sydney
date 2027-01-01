"""The Evan Burge Building, Trinity College, Parkville (Bates Smart, 1995-96; opened 19 April 1996): the Leeper Library on the first floor, the
Buzzard Lecture Theatre and teaching rooms below. Split-face concrete block under a white vault, with a two-storey verandah of square openings along
the west, after the college's cloisters, and a sheet of glass under the vault's arch to the north. Kosloff Architecture refitted the library in 2026;
McIldowie Partners' Gateway Building of 2016 brought the bridge at its south-west corner, which is drawn here, whole.

Each face, with what it rests on (b east, a north of the lawn's middle, metres; z m AHD)
  Vault: an arc of radius 8.86 about b 106.88, z 44.31, from a -38.6 to -75.4. Fitted to the point cloud, whose points lie within 0.05 m of it.
  Lantern along the crown, b 105.85 to 107.9, its roof falling west, glass both sides in 14 bays of 2.5 m: cloud; bays from the overhead view.
  Four boxes through the vault, a pair at each end, 6 m long, flat at 52.2: cloud. West sides, glass to the north and louvres to the south: overhead
    view. East sides, glass: the cloud's colours.
  North: one window under the arch, which is 8.17 in radius. Two full-height mullions under the lantern's sides, a pair of lighter ones each side,
    rails at 48.05 and 49.9, a dark band at the floor (46.5), and two glazed bays below with a dark pier between: the photograph of 1997, and the 2026
    views from inside, which look at it nearly square on.
  West: eight openings on each floor, 3.33 m wide every 4.93 m, heads at 48.95 and 45.85; one on each floor in the north end. From the photograph of
    1997, and the cloud's colours show the same bays. Glazed doors behind the lower ones: two seen in 1997, the rest supposed.
  East: on the first floor seven picture windows every 5.0 m with a slot from floor to ceiling midway between each two and one near each end; below, a
    pair of narrow windows under each slot. From the cloud's colours; the southernmost window and slot are in a view from inside, 2.1 m apart as here.
  South: a window at the verandah's end, and two deep glazed openings under one lintel: the cloud's colours, and a photograph of 2016 past the bridge.
  Bridge: deck at 46.5, roof 50.0 to 50.28, posts about every 5.2 m, glass balustrades: McIldowie's plans and north elevation, the photograph of 2016, cloud.

Sources
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0), good to about 0.1 m here on roofs and 0.3 m for openings read from its colours; the council's 2023
    building footprints (CC BY 4.0), structure 815048.
  Peter Bickle, "Tradition and Tomorrow", Architecture Australia, March 1997 (architectureau.com): the architects, the block, the verandah, and Tim
    Griffith's photographs: the north and west fronts at dusk, and two of the inside.
  "Trinity College's Evan Burge Library by Kosloff Architecture" (architectureau.com) with Pier Carthew's photographs; the college's "Evan Burge building
    turns 20", its pages on the library and on campus development, its photographs of the library before and after, and its overhead view of the campus.
  McIldowie Partners' drawings of the Gateway Building and Peter Clarke's photograph along its front (ArchDaily 869491).
  The dusk, overhead and 2016 photographs were each fitted with a camera from surveyed corners, and the model drawn through it and laid beside them:
  it agrees with the first to 0.1 to 0.2 m, and with the other two to 0.3 m. Nothing is copied from any of them.

Estimated: the glass now in the verandah's upper openings (the balcony was enclosed in 2026 and no photograph found shows it from outside); the sills of
the east's lower windows, which a hedge hides; the low opening at that side's south end; how the south's openings are divided; the plant on the south roof, of which
only the platform, rails and heights are seen; the screen at the bridge's north end, down to the ground; the colours, which are read from two photographs.
Left out: the timber deck and ramp made south of the building in 2026, for want of any picture; the joints and split faces of the blocks; the other downpipes.
"""
import math
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.painted import GLASS, CLEAR, DARK
from cities.trinity.kit import Kit

TOP, PLOT, MOST = 53.95, (92.0, 114.7, -91.0, -38.0), 15000          # highest point, m AHD; the ground it keeps to, (b0, b1, a0, a1); and the most triangles it may have

B, Z, R = 106.88, 44.31, 8.86                                        # the vault: a true arc, its centre and radius as surveyed
SOUTH, NORTH = -79.6, -38.62                                         # the ends of the blockwork
WEST, BACK, EAST = 96.42, 99.95, 114.12                              # the verandah's front, the wall behind it, and the oval's front
BAY, FIRST, WIDE = 4.925, 40.22, 3.325                               # the verandah: its pitch, its first opening and how wide they are
FLOOR, EAVE = 46.5, 49.88


def arc(r, b0, b1, n=24):
    """Points (b, z) of a circle about the vault's centre, from b0 over the top to b1."""
    t0, t1 = (math.acos((b - B) / r) for b in (b0, b1)); return [(B + r * math.cos(t0 + (t1 - t0) * i / n), Z + r * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


def evan_burge():
    k = Kit(); F = k.F; c = k.c
    block, cap, white, grey, metal, cheek = c('#c6b189'), c('#b7ad97'), c('#eeece6'), c('#a6a8a2'), c('#c3c6c3'), c('#7d8083')
    steel, link, soffit, paving, rail, gl = c('#3d4044'), c('#47464d'), c('#d8cdb2'), c('#8d8a83'), c('#d5d7d6'), k.gl
    low = 41.2

    def pierced(W, m, u0, u1, w0, w1, holes, back, front=0.0):
        """A wall with square openings (u0, u1, w0, w1) right through it, cut as one solid so that no seam shows."""
        W.relief(m, rect(u0, w0, u1, w1).difference(unary_union([rect(h[0], h[2], h[1], h[3]) for h in holes])), front, back)

    def sash(W, u0, u1, w0, w1, d, us=(), ws=(), f=.06, m=steel, g=gl):
        """Glass in an opening, its face at depth d, with a frame, uprights at us and rails at ws."""
        W.box(g, u0, u1, w0, w1, d - .1, d)
        for u in (u0 + f / 2, *us, u1 - f / 2): W.box(m, u - f / 2, u + f / 2, w0, w1, d - .02, d + .08)
        for w in (w0 + f / 2, *ws, w1 - f / 2): W.box(m, u0, u1, w - f / 2, w + f / 2, d - .02, d + .095)

    N, S, W, E = F.wall(0, NORTH, 'N'), F.wall(0, SOUTH, 'S'), F.wall(WEST, 0, 'W'), F.wall(EAST, 0, 'E')          # u is -b, b, -a and a along them

    # ---- the body: all that stands under the vault, and the flat-roofed end south of it
    X = F.wall(0, -39.4, 'N'); flip = lambda q: Polygon([(-b, z) for b, z in q])
    X.relief(block, flip([(113.72, low), *arc(8.64, 113.72, BACK), (BACK, low)]), 0, -35.7)
    X.relief(white, flip([*arc(R, 113.76, BACK - .02), *arc(R - .17, BACK - .02, 113.76)]), .86, -36.0)
    F.block(block, (BACK, 113.5, SOUTH + 1.0, -75.1), low, EAVE); F.block(grey, (BACK, 113.7, SOUTH + .28, -75.3), EAVE - .2, EAVE + .04)

    # ---- the verandah: eight bays of square openings on two floors, the lower ones standing on a sill, the last two behind the bridge
    bays = [FIRST + BAY * i for i in range(8)]; level = ((43.25, 45.85), (FLOOR, 48.95))
    pierced(W, block, -NORTH, -SOUTH, low, EAVE, [(u, u + WIDE, *z) for u in bays for z in level], -.48)
    door = (97.92, 99.62); pierced(N, block, -BACK, -WEST - .48, low, EAVE, [(-door[1], -door[0], *z) for z in ((42.75, 45.85), (FLOOR, 48.95))], -.48)
    F.block(block, (99.62, BACK + .02, -39.5, NORTH - .4), low, 49.4)                            # the jamb between it and the north window
    F.block(paving, (WEST + .48, BACK, SOUTH + .3, NORTH - .48), low, 42.85); F.block(soffit, (WEST + .48, BACK, SOUTH + .3, NORTH - .48), 45.9, 46.45); F.block(soffit, (WEST + .48, BACK, SOUTH + .3, NORTH - .48), 48.97, 49.3)
    F.block(grey, (WEST + .3, BACK, SOUTH + .28, NORTH - .3), 49.3, EAVE + .04); F.block(metal, (BACK - .3, BACK, -75.4, -45.4), EAVE, EAVE + .12)
    k.row(W, bays, lambda X: sash(X, 0, WIDE, FLOOR, 48.95, -.36, (WIDE / 3, 2 * WIDE / 3), (47.55,)))
    sash(N, -door[1], -door[0], FLOOR, 48.95, -.36, (), (47.55,))
    V = F.wall(BACK, 0, 'W')
    for u0, u1, n in ((39.95, 41.1, 1), (45.3, 46.3, 1), (50.2, 52.3, 2), (55.35, 57.9, 2), (61.9, 64.5, 3), (66.6, 67.9, 1)): sash(V, u0, u1, 42.85, 45.85, .08, [u0 + (u1 - u0) * i / n for i in range(1, n)], (45.1,))

    # ---- the north window, one sheet of glass under the arch, over the ground floor's two bays of glass
    X = F.wall(0, -39.18, 'N'); q = lambda m, b0, b1, z0, z1, d: X.box(m, -b1, -b0, z0, z1, -.25, d)
    X.relief(steel, flip([*arc(8.69, 113.72, BACK), *arc(8.17, BACK, 113.72)]), .28, -.25)
    X.relief(gl, flip([(113.4, FLOOR), *arc(8.25, 113.4, BACK), (BACK, FLOOR)]), 0, -.25)
    q(block, 113.4, EAST, low, 49.72, .56); q(steel, BACK, 113.4, 45.97, 46.7, .06); q(steel, 106.12, 107.85, low, 46.0, .03); q(block, BACK, 113.4, low, 42.85, .1)
    for b0, b1, us in ((BACK, 106.12, (102.7, 103.55)), (107.85, 113.4, (109.1, 110.2, 111.05, 112.5))):
        q(gl, b0, b1, 42.85, 45.97, 0); q(steel, b0, b1, 45.06, 45.14, .07); q(steel, b0, b1, 43.45, 43.57, .07)
        for b in us: q(steel, b - .06, b + .06, 42.85, 45.97, .1)
    for b in (106.03, 107.73): q(steel, b - .11, b + .11, 46.7, Z + math.sqrt(8.3 ** 2 - (b - B) ** 2), .16)
    for b in (102.7, 103.55, 110.2, 111.05): q(steel, b - .05, b + .05, 46.7, 49.9, .1)
    q(steel, 100.9, 112.86, 49.82, 49.98, .12); q(steel, BACK, 113.4, 48.0, 48.09, .085)

    # ---- the oval's front: picture windows on a 5 m pitch, a slot midway between each two, and a pair of narrow windows under each slot
    slots = [-73.85, *(-69.35 + 5 * i for i in range(6)), -39.9]; views = [-71.85 + 5 * i for i in range(7)]
    lower = [u + e for u in slots[1:-1] for e in (-.57, .57)] + [slots[0], slots[-1]]
    hole = lambda us, h, z0, z1: [(u - h, u + h, z0, z1) for u in us]; up, dn = (47.45, 49.05), (43.7, 46.15)
    pierced(E, block, -75.1, -39.43, low, 49.72, hole(views, .8, *up) + hole(slots, .22, FLOOR, 49.05) + hole(lower, .32, *dn), -.4)
    k.row(E, views, lambda X: (sash(X, -.8, .8, *up, -.2, (0,)), X.box(cap, -.86, .86, up[0] - .08, up[0] + .03, -.2, .08)))
    k.row(E, slots, lambda X: sash(X, -.22, .22, FLOOR, 49.05, -.2, f=.05)); k.row(E, lower, lambda X: sash(X, -.32, .32, *dn, -.2, f=.05))
    E.box(metal, -75.1, NORTH, 49.72, 49.8, -.42, .03); E.box(metal, -75.5, -75.1, 49.72, 49.8, -.42, -.27)
    L = F.wall(113.82, 0, 'E'); pierced(L, block, SOUTH + .32, -75.1, low, EAVE, [(-78.7, -77.3, 43.9, 45.4)], -.32); sash(L, -78.7, -77.3, 43.9, 45.4, -.2, (-78.0,)); L.box(steel, SOUTH + .09, SOUTH + .21, low, 49.3, -.02, .13); L.box(steel, SOUTH + .02, SOUTH + .28, 49.3, 49.62, -.02, .22)

    # ---- the south front: a window at the verandah's end, and the ground floor's glazed doors either side of a pier
    doors = (100.3, 105.7), (108.6, 112.3); pierced(S, block, WEST, 113.82, low, EAVE, [(97.35, 98.95, 46.9, 48.95), *((*d, 42.3, 45.22) for d in doors)], -1.0)
    S.box(block, 100.0, 112.6, 45.22, 45.85, -.1, .05); sash(S, 97.35, 98.95, 46.9, 48.95, -.2, (98.15,))
    for (u0, u1), n in zip(doors, (5, 3)): sash(S, u0, u1, 42.3, 45.22, -.85, [u0 + (u1 - u0) * i / n for i in range(1, n)], (44.5,), f=.08)
    X = F.wall(0, -75.1, 'S'); X.relief(steel, Polygon([*arc(8.69, 112.9, 100.86), *arc(8.17, 100.86, 112.9)]), .12, -.1); X.relief(gl, Polygon([(112.6, EAVE), *arc(8.25, 112.6, 101.16), (101.16, EAVE)]), .05, -.1)
    for b in (106.03, 107.73): X.box(steel, b - .07, b + .07, EAVE, 52.5, 0, .11)

    # ---- the roof: a glazed lantern along the crown, four boxes breaking through the vault, and the plant at the south end
    X = F.wall(0, -39.2, 'N'); X.relief(metal, flip([(107.9, 53.02), (107.9, 53.9), (105.85, 53.75), (105.85, 53.02)]), 0, -35.9); X.relief(grey, flip([(107.97, 53.86), (107.97, 53.95), (105.78, 53.79), (105.78, 53.70)]), .05, -35.95)
    X.relief(grey, flip([(105.95, 53.01), (105.95, 53.32), (105.1, 52.98), (105.1, 52.87)]), .3, -36.0)
    for side, b, z in (('W', 105.85, 53.27), ('E', 107.9, 53.35)):
        X = F.wall(b, 0, side); e = 1 if side == 'E' else -1; k.row(X, [e * (-41.1 - 2.5 * i) for i in range(14)], lambda Y: Y.box(gl, -1.13, 1.13, z, z + .26, -.1, .03))
    for a, side in ((-39.2, 'N'), (-75.1, 'S')): X = F.wall(B, a, side); X.box(steel, -.98, .98, 53.16, 53.7, -.1, .03); X.box(gl, -.88, .88, 53.26, 53.62, -.1, .06)
    for a0, a1 in ((-45.45, -39.35), (-75.52, -69.35)):
        for side, b0, b1 in (('W', 99.97, 103.2), ('E', 110.56, 113.95 if a0 > -70 else 113.8)):
            F.block(cheek, (b0, b1, a0, a1), 49.84, 52.1); F.block(grey, (b0, b1, a0, a1), 52.1, 52.2, .03); X = F.wall(b0 if side == 'W' else b1, (a0 + a1) / 2, side); h = (a1 - a0) / 2; z0 = EAVE + .1 if side == 'W' else 49.9
            for u0, u1, w0, w1 in ((-h, h, 51.72, 52.1), (-h, h, z0, 50.42), (-h, -h + .42, 50.42, 51.72), (h - .42, h, 50.42, 51.72)): X.box(metal, u0, u1, w0, w1, 0, .09)
            if a0 < -70 and side == 'W': X.box(cheek, -h + .42, h - .42, 50.42, 51.72, -.05, .012); [X.box(metal, -h + .42, h - .42, 50.46 + .15625 * i, 50.54 + .15625 * i, -.05, .06) for i in range(8)]
            else: sash(X, -h + .42, h - .42, 50.42, 51.72, .02, (.25,), f=.07)
    def rails(ring, z, h=1.1, step=1.4):
        for (b0, a0), (b1, a1) in zip(ring, ring[1:]):
            n = max(1, round(math.hypot(b1 - b0, a1 - a0) / step)); t = .03
            for w in (z + h, z + h / 2): F.block(rail, (min(b0, b1) - t, max(b0, b1) + t, min(a0, a1) - t, max(a0, a1) + t), w - t, w + t)
            for i in range(n + 1): b, a = b0 + (b1 - b0) * i / n, a0 + (a1 - a0) * i / n; F.block(rail, (b - t, b + t, a - t, a + t), z, z + h - t)
    rails([(103.0, -76.2), (103.0, -78.9), (99.7, -78.9), (99.7, -76.2)], 51.9); F.block(metal, (99.6, 103.1, -79.0, -76.1), 51.8, 51.92)
    for b in (99.75, 101.35, 102.95):
        for a in (-78.9, -76.2): F.block(rail, (b - .06, b + .06, a - .06, a + .06), EAVE, 51.8)
    F.block(metal, (100.2, 102.4, -78.5, -76.6), EAVE + .2, 51.3); F.block(metal, (104.2, 106.5, -78.7, -76.2), EAVE + .1, 50.7); rails([(103.75, -76.3), (103.75, -79.25), (96.75, -79.25), (96.75, -75.6)], EAVE)

    # ---- the bridge of 2016 to the Gateway Building: two levels, open at the sides, on steel posts, with a glazed screen across its north end
    w0, w1, n0, n1 = 92.45, 95.35, -69.5, -90.7; posts = [-69.75, -74.75, -79.8, -85.0, -90.2]; clear = k.p('#9fb0b4', CLEAR)
    X = F.wall(0, n1, 'N'); fall = lambda *over: flip([(w0 - .25, 49.66), (w0 - .25, 50.02), (w1 + .2, 50.28), *over, (over[-1][0] if over else w1 + .2, 49.66)])
    X.relief(link, fall(), SOUTH - n1, 0); X.relief(link, fall((WEST - .02, 50.28)), n0 + .1 - n1, SOUTH - n1); F.block(link, (w0 - .33, w0 - .2, n1, n0 + .18), 49.8, 50.06)
    for z0, z1, m, e in ((49.5, 49.68, soffit, .12), (45.95, FLOOR, link, 0), (45.83, 45.97, soffit, -.1)): F.extrude(m, rect(w0 - e, n1, w1 + e, SOUTH - .12).union(rect(w0 - e, SOUTH - .13, WEST - .01, n0 - .02 - (.1 if e < 0 else 0))), z0, z1)
    X = F.wall(0, n0, 'N'); sash(X, -WEST, -w0, low, 49.66, 0, (-95.1, -93.77), (45.9, FLOOR, 48.9), m=link)
    for b, end in ((w0 + .1, n0), (w1 - .1, SOUTH - .15)):
        for a in posts:
            if a < end or b < 93: F.block(link, (b - .1, b + .1, a - .1, a + .1), low, 49.52)
        F.block(link, (b - .03, b + .03, n1, end - .1), 47.6, 47.66); F.block(clear, (b - .015, b + .015, n1, end - .1), FLOOR + .03, 47.6)
        for a in posts[:-1]:
            for i in (1, 2, 3):
                t = a - i * 1.28
                if t < end: F.block(link, (b - .025, b + .025, t - .025, t + .025), FLOOR, 47.62)
    return k.out('Evan Burge Building')
