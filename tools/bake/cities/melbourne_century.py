"""The Century Building, 125 to 133 Swanston Street, on the corner of Little Collins Street (Marcus Barlow, 1938 to 1940): hand-built as painted pieces
(cities/painted.py).

A tall office block faced in cream faience, all uprights: slim piers with beaded corners run unbroken from a tiled base over the awning to rounded tops under the parapet, with windows
and ribbed slate-grey panels sunk between them. At the corner they gather into a tower. Its own corner is notched, three piers on each street lean in
at their heads, and over them the block steps back, square, then eight-sided, to a round lantern of twelve fins under a dome.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls, roof (52.0 m AHD), parapet (53.3), the tower's width by level, the dome's top at 66.5, the awning, the plant on the roof.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 814802: the plan.
  Wikimedia Commons, for measurement only.
    "Century Building (6076858069).jpg" (CC BY 2.0): the whole from the corner; the count of the piers on Swanston Street, 1.58 m apart.
    "Century Building (2203876242).jpg" (CC BY 2.0): the tower's head, near. Its camera was solved from the survey, and gives the piers' section and spacing, their heads, the steps and the panels.
    "Melbourne Century Building bottom part seen from the northwest.jpg" (CC BY-SA 4.0): the tiled base, the awning and the piers' section on Little Collins Street.

How sure. Measured to about 0.2 m: walls, heights, the tower's stages, the piers on Swanston Street. Likely: the piers on Little Collins Street, set out at the tower's spacing of 1.95 m, which
fits its length in fourteen. A guess: the back and south walls, drawn as plain render, and the shopfronts. The tiles' joints are the app's paint (painted.FAIENCE).
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.painted import Paint, FAIENCE, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft
from cities.sydney_landmarks import UP

AT = (144.965816, -37.814714); AXIS = 339.92                          # +a up Swanston Street, whose front faces +b; Little Collins Street's faces +a
W, S, E, N = -18.2, -10.75, 14.6, 7.5                                  # the walls behind the piers
TB, TA, FOOT, TOP, PITCH = 12.3, 5.15, 16.5, 53.3, 1.953                # the tower's middle; where the piers start; the parapet
FLOOR, SILL = 3.48, 52.8                                              # floor to floor, and the top of the highest panel


def century_building():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3)
    tile, plain, slab, rib, glass, sash = p('#d8cfbe', FAIENCE), p('#d3cabb', DARK), p('#5b6168', DARK), p('#4c5259', DARK), p('#3d6a66', GLASS), p('#50746f', DARK)
    render, roof, awn, shop, dark = p('#b9b2a4', DARK), p('#8e8c88', DARK), p('#b7b4ae', DARK), p('#2e363b', GLASS), p('#33373a', DARK)
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z

    def pier(X, u, d, top, lean=0.0, hw=.31, foot=FOOT):
        """A pier, its corners cut back in a bead, and its head, rounded back into the wall or leaning in."""
        k = .9 if not lean else 1.6; prof = ((0, d), (.45, d - .05), (.75, d - .2), (.9, d - .42)) if not lean else ((0, d), (.7, d - lean * .35), (1.35, d - lean * .8), (1.6, d - lean * 1.15))
        for h, o in ((hw, -.07), (hw - .07, 0)): X.box(tile, u - h, u + h, foot, top - k, -.5, d + o); loft(tile, [[X.P(u - h, top - k + z, -.5), X.P(u + h, top - k + z, -.5), X.P(u + h, top - k + z, q + o), X.P(u - h, top - k + z, q + o)] for z, q in prof])
    def bay(X, u0, u1, d, top):
        """One strip of windows between two piers, with the ribbed panel under each."""
        z = SILL + FLOOR; u, h = (u0 + u1) / 2, (u1 - u0) / 2; X.box(glass, u0 - .05, u1 + .05, FOOT, top, d - .5, d - .12)
        while z > FOOT:
            lo, hi, w1 = max(z - 1.0, FOOT), min(z, top), z + FLOOR - 1.0
            if hi > lo + .2: X.box(slab, u0, u1, lo, hi, d - .2, d); X.box(rib, u - h * .42, u + h * .42, lo, hi, d, d + .07)
            if w1 <= top + .5 and z < top - 1: w1 = min(w1, top); X.box(sash, u - .03, u + .03, z, w1, d - .2, d - .05); X.box(sash, u0, u1, z, z + .07, d - .2, d - .04); X.box(sash, u0, u1, w1 - .55, w1 - .49, d - .2, d - .06)
            z -= FLOOR
    def street(X, edges, d):
        """A street front's piers, at their left edges, with the bays between."""
        for u in edges: pier(X, u + .31, d, TOP - .1)
        for a, b in zip(edges, edges[1:]): bay(X, a + .62, b, -.08, TOP - .25)

    # ---- the body, its roof and parapet
    for q in ((W, E - .55, -3.3, N - .55), (-13.8, E - .55, -6.0, -3.2), (-10.2, E - .55, S, -5.9)): F.block(render, q, 10.0, 52.0)
    F.block(render, (W, -10.0, N - 1.2, N - .5), 10.0, TOP); F.block(roof, (-13.5, E - .7, -5.7, N - .7), 51.9, 52.1)
    for q in ((W, W + .3, -3.3, N), (W, -13.5, -3.3, -3.0), (-13.8, -13.5, -6.0, -3.0), (-13.8, -9.9, -6.0, -5.7), (-10.2, -9.9, S, -5.7), (-10.2, E, S, S + .3)): F.block(render, q, 51.5, TOP)
    X, Y = F.wall(E, 0, 'E'), F.wall(0, N, 'N')
    X.box(tile, S, 2.3, TOP - .45, TOP, -.55, .1); Y.box(tile, -9.5, -W, TOP - .45, TOP, -.55, .1)
    # the piers: on Swanston Street from the south end to the tower, on Little Collins Street from the tower to the lane
    es = [S + .02 + 1.58 * i for i in range(8)]; street(X, es, .5); bay(X, es[-1] + .62, 2.0, -.08, TOP - .25)
    ns = [-W - .62 - PITCH * i for i in range(14)][::-1]; street(Y, ns, .5); bay(Y, -9.14, ns[0], -.08, TOP - .25)
    # the tiled base over the awning
    X.box(tile, S, 8.0, 13.4, FOOT + .02, -.5, .56); Y.box(tile, -14.9, -W, 13.4, FOOT + .02, -.5, .56)
    for V, u0, u1 in ((X, S, 7.9), (Y, -14.8, -W)): V.box(plain, u0, u1, FOOT + .02, FOOT + .14, -.4, .5)

    # ---- the tower
    F.block(tile, (9.7, 13.7, 2.6, 6.55), 50.0, 57.0)
    corner = lambda g: Polygon([(13.1, 6.0), (14.72 + g, 6.0), (14.72 + g, 7.17 + g), (14.32 + g, 7.17 + g), (14.32 + g, 7.57 + g), (13.1, 7.57 + g)]); F.extrude(tile, corner(0), FOOT, 57.4)                       # its notched corner
    for k in range(3): F.extrude(plain, corner(.07), 56.3 + .2 * k, 56.38 + .2 * k)
    for V, e, us in ((X, 1, (2.0, 3.92, 5.84)), (Y, -1, (-9.15, -11.07, -12.99))):                                              # along each street from the tower's far edge toward the corner
        for i, u in enumerate(us): pier(V, u + e * .31, .73, (57.9, 58.2, 58.5)[i], .62)
        for i in (0, 1): a, b = sorted((us[i] + e * .62, us[i + 1])); bay(V, a, b, .1, 55.1); V.box(tile, a - .05, b + .05, 55.05, 57.6, -.5, .15); [V.box(plain, a, b, 55.85 + .22 * k, 55.93 + .22 * k, .1, .23) for k in range(3)]
    F.block(tile, (9.3, 14.0, 2.1, 6.9), 52.0, 57.2)
    notch = lambda h, c: [(TB + x, TA + y) for x, y in ((-h, -h), (h, -h), (h, h - c), (h - c, h - c), (h - c, h), (-h, h))]
    F.extrude(tile, Polygon(notch(2.5, .5)), 57.1, 59.4)
    octo = lambda m, h, c, z0, z1: F.plan(m, [(TB + x, TA + y) for x, y in ((-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c))], z0, z1)
    octo(tile, 2.05, .75, 59.3, 60.85); octo(plain, 2.07, .77, 60.35, 60.45); octo(plain, 2.07, .77, 60.6, 60.7); octo(tile, 1.75, .9, 60.8, 61.45)
    ring = lambda m, prof, n=24: loft(m, [[at(x, y, z) for x, y in gon(TB, TA, r, n)] for r, z in prof])
    ring(tile, [(1.5, 61.4), (1.5, 62.0)]); ring(dark, [(.62, 61.8), (.62, 65.0)], 12)
    for i in range(12):                                                                                                                     # the lantern's fins, with their shoulders rounded
        t = math.radians(30 * i + 15); G = F.wall(TB + .95 * math.sin(t), TA + .95 * math.cos(t), math.degrees(t)); G.box(tile, -.13, .13, 61.8, 64.9, -.25, .34); loft(tile, [[G.P(-.13, z, -.25), G.P(.13, z, -.25), G.P(.13, z, d), G.P(-.13, z, d)] for z, d in ((64.9, .34), (65.15, .3), (65.35, .16))])
    ring(tile, [(1.1, 64.75), (1.1, 65.3), (1.02, 65.7), (.82, 66.05), (.5, 66.35), (.16, 66.48)])

    # ---- the plant on the roof
    for q, z in (((-5.7, 6.4, -6.0, -.1), 55.4), ((-2.3, 6.4, -10.5, -5.4), 58.5), ((-13.8, -8.3, -6.0, -2.4), 55.5)): F.block(render, q, 51.9, z); F.block(roof, (q[0] + .25, q[1] - .25, q[2] + .25, q[3] - .25), z, z + .04)

    # ---- the street: the awning with its ribbed edge, and the shops under it
    F.block(dark, (-10.0, E + .1, S + .05, N), 10.0, 13.5)
    for V, u0, u1 in ((X, S + .1, 7.3), (Y, -14.5, -W - .1)):
        n = round((u1 - u0) / 3.44); s = (u1 - u0) / n
        for i in range(n): u = u0 + i * s; V.box(shop, u + .25, u + s - .25, 10.0, 13.0, -.35, .3); V.box(tile, u - .2, u + .2, 10.0, 13.4, -.3, .45); V.box(dark, u + s / 2 - .04, u + s / 2 + .04, 10.0, 13.0, .25, .36)
        V.box(tile, u1 - .2, u1 + .2, 10.0, 13.4, -.3, .45)
    t = np.linspace(0, math.pi / 2, 7); out = lambda o: Polygon([(W, N), (W, 9.75 + o)] + [(16.6 + (2.6 + o) * math.sin(q), 7.15 + (2.6 + o) * math.cos(q)) for q in t] + [(19.2 + o, S), (E, S), (E, N)])
    F.extrude(awn, out(-.06), 13.62, 14.34)
    for i in range(4): F.extrude(awn, out(0), 13.64 + .18 * i, 13.75 + .18 * i)
    return p.models('Century Building')
