"""The Trinity College Theological School's pavilion and the glazed link to the lodge (lodges.py), in the lodge's frame.

From the architects' plan, four elevations and section (1:200, good to about 0.05 m), checked against the 2018 point cloud (within 0.1 m for its edges and lanterns).
  the metal box     x -24.54 to -15.41, y -5.07 to 15.66, flat at 43.96; floor 40.03; a joint in its panels at 42.2; 18 panels to a long side
  north             a frame 0.74 m wide and 0.71 m deep round an opening x -23.83 to -16.15, 40.03 to 43.25, 2 m deep; in it, from the east, a fixed light to -17.27 (a rail at 41.51),
                    a great pane to -20.02, a sliding door in red timber to -22.70, a fixed light; a deck 3.9 m out and one step
  south             the same opening from x -21.05 to -16.15, 0.65 m deep; as photographed, not as drawn: sliding door, opening (drawn glazed), and a light with a rail at the east; a deck 3.8 m out with two steps round two sides
  store             x -24.42 to -21.05, on to y -13.61, flat at 43.26, in ribbed zinc (ribs 0.42 m apart)
  west, to the road the grey brick garden wall, one plane from y -13.61 to 18.63 at 42.06 m, turning 1.3 m west at its north end; over it the metal; a gate at y -2.72 to -3.92
  lanterns          4.46 by 4.39 m, 43.96 to 45.66, middles at y 9.49 and 0.39: ribbed zinc to east and west, glass between louvres to north and south under a deep head
  link              y 0.75 to 8.69, glazed to north and south; its timber roof 42.34 to 42.62 runs on to y 12.13 and -0.48 as canopies, a strip of glass between it and the pavilion
  rainwater         stainless heads and pipes, east y 11.6 and -2.2, west 11.64, -2.17 and -12.97
"""
from shapely.geometry import Point
from cities.trinity.lodges_parts import pane, evenly
from cities.trinity.lodges_stone import paints

TOP, FLOOR, HEAD, JOINT, WALL, G = 43.96, 40.03, 43.25, 42.15, 42.06, 38.3


def school(k, L):
    panel, seam, zinc, rib = k.c('#bcb9af'), k.c('#85837c'), k.c('#666b6d'), k.c('#4c5153'); (greybrick,), timber, deck, white = paints(k, ('#6c6869',), paint='BRICK'), k.c('#7c4636'), k.c('#6d4a3f'), k.c('#d3d3ce'); pale = k.c('#abaeab'); silver, black, gl = k.c('#b9bcbd'), k.c('#2c2e31'), k.gl
    x0, x1, y0, y1 = -24.54, -15.41, -5.07, 15.66; a0, a1, s0 = -23.83, -16.15, -21.05
    # ---- the box: a body, a frame round each opening, and the joints of its panels
    L.block(panel, (x0, x1, -4.42, 13.65), 40.08, TOP); [L.block(k.c('#8d8c88'), q, G, 40.1) for q in ((x0 + .15, x1 - .15, -4.35, 13.58), (x0 + .15, a0 - .05, 13.58, y1 - .2), (a1 + .05, x1 - .15, 13.58, y1 - .2), (x0 + .15, s0 - .05, y0 + .2, -4.35), (a1 + .05, x1 - .15, y0 + .2, -4.35))]
    L.block(panel, (x0, a0, 13.6, y1), 40.08, TOP); L.block(panel, (a1, x1, 13.6, y1), 40.08, TOP); L.block(panel, (a0, a1, 13.6, y1), HEAD, TOP)
    L.block(panel, (x0, s0, y0, -4.4), 40.08, TOP); L.block(panel, (a1, x1, y0, -4.4), 40.08, TOP); L.block(panel, (s0, a1, y0, -4.4), HEAD, TOP)
    L.block(white, (x0 + .2, x1 - .2, y0 + .2, y1 - .2), TOP - .05, TOP + .05)                                            # its roof, inside a low kerb
    for q in ((x0 - .03, x1 + .03, y1 - .2, y1 + .03), (x0 - .03, x1 + .03, y0 - .03, y0 + .2), (x0 - .03, x0 + .2, y0 + .2, y1 - .2), (x1 - .2, x1 + .03, y0 + .2, y1 - .2)): L.block(seam, q, TOP - .01, TOP + .07)
    E, W, N, S = L.wall(x1, 0, 'E'), L.wall(x0, 0, 'W'), L.wall(0, y1, 'N'), L.wall(0, y0, 'S'); line = lambda V, u, z0, z1: V.box(seam, u - .015, u + .015, z0, z1, -.03, .025)
    p = (y1 - y0) / 18; evenly(E, y0 + p, y1 - p, p, lambda V: line(V, 0, 40.1, TOP)); evenly(W, -y1 + p, -y0 - p, p, lambda V: line(V, 0, WALL, TOP)); E.box(seam, y0, y1, JOINT - .015, JOINT + .015, -.03, .03); E.box(silver, y0, y1, 40.04, 40.12, -.05, .05)
    q = (a1 - a0) / 7; evenly(N, -a1, -a0, q, lambda V: line(V, 0, HEAD, TOP)); evenly(S, a0, a1, q, lambda V: line(V, 0, HEAD, TOP))
    for V, u0, u1 in ((N, -x1, -a1), (N, -a0, -x0), (S, a1, x1), (S, x0, a0)): V.box(seam, u0, u1, JOINT - .015, JOINT + .015, -.03, .03)
    # ---- the two great windows, in red timber under timber linings
    B = L.wall(0, 13.65, 'N')
    for u0, u1, kind in ((-a1, 17.27, 0), (17.27, 20.02, 2), (20.02, 22.70, 1), (22.70, -a0, 0)): glaze(B, k, timber, silver, u0, u1, kind)
    L.block(timber, (a0, a1, 13.66, 15.5), HEAD - .1, HEAD + .02); L.block(deck, (a0, a1, 13.4, 17.6), 39.72, 40.0); L.block(deck, (a0, a1, 17.5, 18.36), 39.3, 39.83); L.block(black, (a0 + .1, a1 - .1, 13.4, 17.5), 39.2, 39.75)
    B = L.wall(0, -4.42, 'S')
    for u0, u1, kind in ((s0 + .05, -19.05, 1), (-19.05, -17.25, 2), (-17.25, a1, 0)): glaze(B, k, timber, silver, u0, u1, kind, .1)
    L.block(timber, (s0, a1, -4.95, -4.43), HEAD - .1, HEAD + .02)
    for i, h in enumerate((40.0, 39.83, 39.66)): L.block(deck, (s0 + .05, a1 + .29 * i, -8.19 - .29 * i, -4.5), 39.0, h)
    # ---- the store behind its ribbed zinc, and the brick wall to Royal Parade
    L.block(zinc, (-24.44, s0, -13.45, -5.0), 39.72, 43.26); L.block(k.c('#8d8c88'), (-24.3, s0 - .1, -13.4, -5.0), G, 39.75); L.block(white, (-24.3, s0 - .14, -13.3, -5.1), 43.2, 43.3); ribs = lambda V, u0, u1, z0, z1, m=rib: evenly(V, u0, u1, .42, lambda X: X.box(m, -.016, .016, z0, z1, -.03, .06))
    V = L.wall(s0, 0, 'E'); ribs(V, -13.40, -5.20, 39.72, 43.28); V.relief(white, Point(-9.1, 42.42).buffer(.16, quad_segs=3), .14, -.05); ribs(L.wall(-24.44, 0, 'W'), 5.25, 13.35, WALL, 43.28)
    L.block(greybrick, (-24.72, -24.42, -13.61, 18.63), G, WALL); L.block(greybrick, (-26.04, -24.72, 18.33, 18.63), G, WALL); L.block(greybrick, (-24.42, s0, -13.61, -13.41), G, 42.5)
    V = L.wall(-24.72, 0, 'W'); V.box(black, 2.72, 3.92, 39.3, 41.15, 0, .05); evenly(V, 2.80, 3.84, .13, lambda X: X.box(rib, -.02, .02, 39.4, 41.1, 0, .09))
    for u in (-10.19, -4.83, .6, 5.99, 11.44): V.box(black, u - .015, u + .015, G, WALL - .02, -.02, .02)
    L.block(k.c('#a5a7a6'), (-27.85, -24.75, -1.25, 4.67), G, 41.35); L.block(white, (-27.93, -24.75, -1.33, 4.75), 41.35, 41.47)          # an enclosure outside the wall: surveyed, not photographed
    for V, us, d in ((E, (11.6, -2.2), 0), (W, (-11.64, 2.17), .18), (L.wall(-24.72, 0, 'W'), (12.97,), 0)):
        for u in us: t = 41.75 if u == 12.97 else 43.52; V.box(silver, u - .19, u + .19, t - .33, t, 0, .36 + d); V.box(silver, u - .05, u + .05, 39.0, t - .33, .1 + d, .2 + d)
    # ---- the lanterns
    for m in (9.49, .39):
        h, l, r = 2.195, -22.40, -17.94; L.block(white, (l + .06, r - .06, m - h + .42, m + h - .42), TOP, 45.2); L.block(pale, (l, r, m - h, m + h), 45.13, 45.66); L.block(white, (l + .2, r - .2, m - h + .2, m + h - .2), 45.6, 45.71)
        for a, b in ((l, l + .1), (r - .1, r)): L.block(pale, (a, b, m - h, m + h), TOP, 45.14)
        ribs(L.wall(r, 0, 'E'), m - h + .2, m + h - .2, TOP + .05, 45.66, seam); ribs(L.wall(l, 0, 'W'), -m - h + .2, -m + h - .2, TOP + .05, 45.66, seam)
        for V, e in ((L.wall(0, m + h - .42, 'N'), -1), (L.wall(0, m - h + .42, 'S'), 1)):
            c = e * (l + r) / 2; pane(V, gl, timber, c - 1.21, c + 1.21, 44.07, 45.13, d=.06, f=.08); pane(V, gl, timber, c - 2.12, c - 1.21, 44.07, 45.13, d=.05, f=.06); pane(V, gl, timber, c + 1.21, c + 2.12, 44.07, 45.13, d=.05, f=.06)
            for i in range(8):
                for s in (-1.665, 1.665): V.box(silver, c + s - .4, c + s + .4, 44.16 + .117 * i, 44.20 + .117 * i, .06, .2)
    # ---- the link
    x2 = -12.47; L.block(timber, (-14.73, x2, -.48, 12.13), 42.34, 42.58); L.block(black, (-14.76, x2, -.51, 12.16), 42.56, 42.63); L.block(gl, (x1, -14.73, .75, 8.69), 42.42, 42.52); L.block(silver, (x1, -14.7, .6, .78), 42.3, 42.58); L.block(silver, (x1, -14.7, 8.66, 8.84), 42.3, 42.58)
    L.block(k.dark, (x1, x2, 1.0, 8.44), 39.2, 40.06)
    for V, e, y in ((L.wall(0, 8.69, 'N'), -1, 8.69), (L.wall(0, .75, 'S'), 1, .75)):
        u = lambda a, b: (min(e * a, e * b), max(e * a, e * b)); pane(V, gl, silver, *u(x2, -13.22), 40.05, 42.34, d=-.06, bars=(41.25,)); pane(V, gl, timber, *u(-13.22, -14.27), 40.05, 42.34, d=-.04, f=.14); V.box(black, *u(-14.27, -14.69), 40.05, 42.34, -.15, 0); pane(V, gl, silver, *u(-14.69, x1), 40.05, 42.34, d=-.06, bars=(41.25,))
    from shapely.geometry import Polygon
    L.wall(x2 - .05, 0, 'E').relief(k.c('#b9b2a6'), Polygon([(8.69, 39.0), (15.66, 39.0), (15.66, 39.64), (8.69, 40.01)]), 0, -(14.73 + x2 - .05))                                                 # the paved path to the door
    for i in range(4): L.block(deck, (x1 + .05, x2 - .05, -1.31 - .38 * i, .8), 39.0, 40.0 - .15 * i)


def glaze(W, k, timber, silver, u0, u1, kind, d=0.0):
    """A bay of a great window: 0 a fixed light with a rail, 1 the sliding door, 2 one pane."""
    if kind == 0: pane(W, k.gl, silver, u0, u1, 40.03, 43.14, d=.04 + d, bars=(41.51,), f=.06)
    elif kind == 1: pane(W, k.gl, timber, u0, u1, 40.03, 43.14, d=.16 + d, f=.2)
    else: pane(W, k.gl, timber, u0, u1, 40.03, 43.14, d=.04 + d, f=.09)
