"""The Old Warden's Lodge (lodges.py), in its own frame: x east, y north, from the middle of its walls.

Every opening is from the architects' drawings of 2010 (plan, north and south elevations, 1:200; 14.17 pixels to the metre, so good to about 0.05 m).
Walls x -12.47 to 12.47, y -9.85 to 9.85. Openings run from a sill at 40.15 m AHD up to the soffit at 42.62, with a rail at 41.42, unless said.
  north, from the east   windows x 10.20 to 9.04, 5.06 to 3.88; the entrance, open 1.60 to -1.83 and 2.84 deep, glass, a black door and glass at its back; windows
                         -4.10 to -5.24, -8.91 to -10.07; downpipes at 7.12 and -7.10
  south, from the west   hatch -11.70 to -10.73 (under the soffit); window -10.60 to -7.74, divided at -8.42; door -7.20 to -6.30, on three timber steps; windows
                         -1.70 to -0.51 and 1.53 to 2.68; a high strip 3.86 to 6.68 (41.94 up), divided at 4.71, 5.60, 6.19; round vent 11.45; downpipes -5.48, 6.97
  east, from the north   two bathrooms' strips y 4.69 to 2.99 and 2.92 to 0.99 (their height is a guess, from the south side's strip); windows -0.11 to -1.34,
                         -3.50 to -4.74, -7.20 to -8.40
  west                   mostly inside the glazed link: windows y 7.40 to 7.00 and 2.99 to 1.89, a door 5.08 to 3.67; outside it one, -3.29 to -4.06
  court                  x -6.47 to 7.29, y -4.67 to 3.56, glazed all round in bays of 1.83 m (6 feet); open to the sky only west of x 3.3 and north of y -3.5,
                         the east end under a flat roof on two posts. Doors in its north-west, south-west and south-east corners
The roof is the 2018 point cloud's: eaves 43.0, ridges 44.42 along y 6.92, y -6.95, x -9.70 and x 9.20 (the drawing's are 0.1 to 0.2 m nearer the eaves).
"""
from shapely.geometry import box as rect, Point
from cities.sydney_landmarks import UP
from cities.trinity.lodges_parts import front, pane, beam, ringroof
from cities.trinity.lodges_stone import paints

X, Y, S, E, G = 12.47, 9.85, 42.62, 42.92, 38.6          # half the walls' length and depth; soffit, eaves, and the walls' foot underground
SILL, RAIL = 40.15, 41.42


def warden(k, L, first=False):
    """first: as it stood before 2010, for lodges_past.py."""
    (brick,), sill, slate, fascia, white, timber = paints(k, ('#caa56c',), paint='BRICK'), k.c('#caa56c'), k.c('#70605e'), k.c('#606269'), k.c('#d5d6d1'), k.c('#743f31'); black, pale, stone = k.c('#232326'), k.c('#d3d3ce'), k.c('#a9a6a0'); gl = k.gl
    N, So, Ea, We = L.wall(0, Y, 'N'), L.wall(0, -Y, 'S'), L.wall(X, 0, 'E'), L.wall(-X, 0, 'W'); win = lambda a, b: (min(a, b), max(a, b), SILL, S)
    # ---- walls: u runs west on the north side, east on the south, north on the east, south on the west
    def dress(W, holes, **q):
        for a, b, lo, hi in holes:
            pane(W, gl, white, a, b, lo, hi - .1, bars=(RAIL,) if hi - lo > 2 else (), **q); W.box(black, a, b, hi - .1, hi, -.2, -.1)
            if hi - lo > 2: W.box(sill, a, b, lo - .1, lo, -.25, .03)
    hn = [win(-10.20, -9.04), win(-5.06, -3.88), (-1.60, 1.83, G, S), win(4.10, 5.24), win(8.91, 10.07)]; front(N, brick, -X, X, G, S, .25, hn); dress(N, [h for h in hn if h[2] > G])
    strip = (3.86, 6.68, 41.94, S); hs = [win(-10.60, -7.74), (-7.20, -6.30, 40.0, S), win(-1.70, -.51), win(1.53, 2.68), strip]
    if first: hs[0] = win(-11.67, -7.74)
    front(So, brick, -X, X, G, S, .25, hs)
    dress(So, [hs[0]], posts=(-10.60, -8.42) if first else (-8.42,)); dress(So, hs[2:4]); dress(So, [strip], posts=(4.71, 5.60, 6.19)); pane(So, gl, timber, -7.20, -6.30, 40.0, S, f=.12)
    if not first: So.box(fascia, -11.70, -10.73, 42.0, 42.55, 0, .05)
    So.relief(white, Point(11.45, 42.13).buffer(.19, quad_segs=3), .05, -.05)
    he = [win(-8.40, -7.20), win(-4.74, -3.50), win(-1.34, -.11), (.99, 2.92, 41.94, S), (2.99, 4.69, 41.94, S)]; front(Ea, brick, -Y + .25, Y - .25, G, S, .25, he); dress(Ea, he)
    hw = [(-7.40, -7.00, SILL, S), (-5.08, -3.67, 40.0, S), (-2.99, -1.89, SILL, S), win(3.29, 4.06)]
    if first: hw = [hw[0], hw[2], win(.11, 1.36), hw[3], win(6.60, 8.70)]
    front(We, brick, -Y + .25, Y - .25, G, S, .25, hw); dress(We, hw if first else hw[:1] + hw[2:])
    if first: slatted(N, timber, -1.60, 1.83)
    else: We.box(black, -5.08, -3.67, 40.0, S, -.2, -.1)
    for W, us in ((N, (-7.12, 7.10)), (So, (-5.48, 6.97))):
        for u in us: W.box(fascia, u - .06, u + .06, G, S, 0, .12)
    # ---- what stands behind the glass, with the entrance and the court cut out of it
    court = (-6.47, 7.29, -4.67, 3.56); cut = lambda q: rect(q[0], q[2], q[1], q[3]); g = .2
    x0, x1, y0, y1 = -X + .25, X - .25, -Y + .25, Y - .25; c0, c1, d0, d1 = court[0] - g, court[1] + g, court[2] - g, court[3] + g; body = k.c('#a88a5d')          # hidden, in the walls' average colour: plain
    for q in ((x0, c0, y0, y1), (c1, x1, y0, y1), (c0, c1, y0, d0), (c0, c1, d1, 6.95), (c0, -2.0, 6.95, y1), (1.77, c1, 6.95, y1)): L.block(body, q, G + .1, S)          # blocks, which are the walls beyond 6.4 km
    for W, a, b in ((L.wall(-1.83, 0, 'E'), 7.0, Y - .25), (L.wall(1.60, 0, 'W'), -Y + .25, -7.0)): W.box(brick, a, b, G, S, -.15, 0)
    D = L.wall(0, 7.23, 'N'); D.box(black, -1.77, 2.0, 40.0, S, -.3, -.2); pane(D, gl, black, -1.60, -.76, 40.05, S, d=-.02, bars=(40.85,)); D.box(black, -.76, .34, 40.05, S, -.2, .04); pane(D, gl, black, .34, 1.50, 40.05, S, d=-.02, bars=(40.85,)); D.box(black, 1.50, 1.83, 40.05, S, -.2, .04); L.block(stone, (-1.83, 1.60, 7.15, 9.84), 39.2, 40.0)
    # ---- the court: posts every 1.83 m, a rail at 40.98, timber doors in three corners
    M = 1.8288; x = [-6.47 + .95 + i * M for i in range(7)]; lo, hi, rail = 40.08, S, 40.98
    c = L.wall(0, court[3], 'S'); pane(c, gl, timber, -6.47, -5.52, lo, hi, d=-.06, f=.11); pane(c, gl, white, -5.52, 7.29, lo, hi, d=-.06, bars=(rail,), posts=x[1:], f=.08)
    c = L.wall(0, court[2], 'N'); pane(c, gl, timber, 5.52, 6.47, lo, hi, d=-.06, f=.11); pane(c, gl, white, -7.29, 5.52, lo, hi, d=-.06, bars=(rail,), posts=[-v for v in x[:0:-1]], f=.08)
    y = [3.56 - i * M for i in range(1, 4)]; c = L.wall(court[0], 0, 'E'); pane(c, gl, white, -4.67, 3.56, lo, hi, d=-.06, bars=(rail,), posts=(-3.75, *y[::-1]), f=.08)
    c = L.wall(court[1], 0, 'W'); pane(c, gl, timber, 3.72, 4.67, lo, hi, d=-.06, f=.11); pane(c, gl, white, -3.56, 3.72, lo, hi, d=-.06, bars=(rail,), posts=[-v for v in y], f=.08)
    for a in (3.25, -3.62): L.block(timber, (3.48, 3.62, a - .07, a + .07), 39.6, S)
    L.block(stone, (-6.45, 7.27, -4.65, 3.54), 39.5, 40.07); L.extrude(stone, cut((-.35, 2.75, 1.05, 2.65)).difference(cut((-.1, 2.5, 1.3, 2.4))), 39.9, 40.24); L.block(k.p('#26352f', 18), (-.15, 2.55, 1.25, 2.45), 39.9, 40.15)          # the pool in its kerb
    for q in ((-5.5, -3.3, -1.3, 1.9), (-5.0, 3.0, 2.95, 3.4), (1.2, 2.9, -3.3, -1.9)): L.block(k.c('#5c4636'), q, 39.9, 40.15)
    for i in range(3):
        for j in range(6): L.plan(k.c('#5f8a35'), [(-5.0 + .6 * i + .15 * u, -1.0 + .52 * j + .15 * v) for u, v in ((-1, -.5), (0, -1), (1, -.5), (1, .5), (0, 1), (-1, .5))], 40.1, 40.38, .6, (-5.0 + .6 * i, -1.0 + .52 * j))
    # ---- the roof
    out, ridge, inn = (-12.69, 12.69, -10.07, 10.07), (-9.70, 9.20, -6.95, 6.92), (-6.25, 6.55, -3.50, 3.40); hole = (-6.25, 3.30, -3.50, 3.40); gr = lambda q, d: (q[0] - d, q[1] + d, q[2] - d, q[3] + d)
    L.extrude(fascia, cut(gr(out, .06)).difference(cut(gr(hole, -.06))), S, E); ringroof(slate, L, (out, ridge, inn), (E - .04, 44.42, 42.98)); L.block(pale, (3.42, 6.75, -3.42, 3.34), E - .05, 43.02)
    z = lambda q, h: [L.O + L.B * a + L.A * b + UP * h for a, b in ((q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3]))]; a, b = z(out, E - .02), z(ridge, 44.42); hip = k.c('#8d7d78')
    for i in range(4): beam(hip, a[i], b[i], .12, .07); beam(hip, b[i], b[(i + 1) % 4], .12, .07)
    L.block(brick, (1.66, 2.24, 6.42, 7.60), 43.6, 45.30); L.block(stone, (1.62, 2.28, 6.38, 7.64), 45.30, 45.37); L.block(k.dark, (1.83, 2.07, 6.6, 7.4), 45.3, 45.42)
    if first: L.block(brick, (-7.9, -5.9, -10.9, -9.80), 39.0, 39.93); L.block(brick, (-7.9, -5.9, -11.25, -10.85), 39.0, 39.72); return
    # ---- the timber steps at the south door, one flight turning the corner
    for i, h in enumerate((39.95, 39.78, 39.61)): L.block(timber, (-8.75 - .35 * i, -6.16, -11.35 - .35 * i, -9.80), 39.0, h)
    L.block(timber, (-6.16, -6.06, -12.2, -9.80), 39.0, 41.8)


def slatted(W, timber, u0, u1):
    """The entrance's doors of upright slats, from the architects' north elevation: three leaves, each in two tiers."""
    for u in (u0 + .04, .46 + u0 + .71, u0 + 2.20, u1 - .04): W.box(timber, u - .04, u + .04, 40.06, S, -.2, -.06)
    for z in (40.06, 40.20, 41.40, 41.54, S - .14): W.box(timber, u0 + .08, u1 - .08, z, z + .07, -.18, -.08)
    at = u0 + .16
    while at < u1 - .15: W.box(timber, at - .05, at + .05, 40.27, 41.40, -.16, -.10); W.box(timber, at - .05, at + .05, 41.61, S - .14, -.16, -.10); at += .156
