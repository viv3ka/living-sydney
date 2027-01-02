"""The Chinese Museum in Cohen Place, and the Tianjin Gardens by Parliament House, Melbourne: hand-built as painted pieces (cities/painted.py), the museum's board and the carving under
its lions drawn by the app as pictures (pictures.py).

  The museum (built for Cohen Brothers, furniture makers, 1890; a museum since 1985): four storeys of red brick over a half basement, eight windows wide, with splayed arches and
    strings of cream brick and bars on the street floor; over the door a black board, ao hua li shi bo wu guan, Museum of Chinese Australian History, and before it a pair of
    marble lions on blocks carved with two dragons and a pearl, a present from the city of Tianjin.
  The gardens, made by Melbourne with its sister city Tianjin: two lions of bronze on granite blocks at the head of steps down to Spring Street, the female (north) with a paw on
    her cub and the male on a ball; a scholar's stone, worn through with holes, in a pool; a black wall; and an open pavilion of four red posts under a roof of three tilted leaves.

Sources
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 813140, and 3D Point Cloud 2018 (CC BY 4.0): the museum's plan and height; where the lions, the stone, the wall
    and the pavilion's roof stand.
  Photographs on Wikimedia Commons: "The entrance of the Chinese Museum, Melbourne" and "Chinese Museum, Melbourne - www.joyofmuseums.com - exterior 2"; "Tianjin Gardens in East
    Melbourne during Rain - Features" and "Melbourne Tianjin Garden".

Measured: the museum's plan and height; its street floor to about 0.1 m. Estimated: the upper storeys' levels, read along a front seen aslant; the museum's other sides, plain. In the
gardens places are good to about half a metre; the steps, the pool and everything's size are judged by eye. Left out: the museum's banners and sign frames; the gardens' plants,
seats and rails, and the painted poles at the corner of Little Bourke Street.
"""
import math, os
import numpy as np
from PIL import Image
from shapely.geometry import LineString, Polygon, box as rect
from pictures import Canvas, Place, hang, soft
from cities.painted import Paint, DARK, GLASS, BRICK, ROUGH
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import stem, curl, letters
from cities.melbourne_cohen_place import lion, blob, limb
from cities.sydney_landmarks import UP, wind_outward

M_AT, T_AT, AXIS = (144.969209, -37.810737), (144.972560, -37.809996), 340.2
_M, _T = Frame(*M_AT, AXIS), Frame(*T_AT, AXIS); at = lambda F, b, a: tuple((F.O + F.B * b + F.A * a)[:2])
GROUND, MID, WEST, TOP = 21.75, -.75, -11.0, 37.5        # the lane's level on the map; the middle of the front along the lane; its wall; the parapet
LIONS = (-2.62, 2.55)                                    # the museum's lions, from the door's middle as one faces it
ROW = 23
PLACES = [Place('chinese museum', at(_M, WEST, MID), GROUND + 4.14, .012), *(Place('two dragons', at(_M, WEST - 1.35, MID - u), GROUND + .55, .03) for u in LIONS)]


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_chinese_museum.png')))
    a = Canvas(4.0, .7, 125, '#1d1f23', .2); a.labels(im[:630, :3600], -2.0, .7, 900, {10: '#c49d62'}, {10: .8})
    c = Canvas(.92, .41, 220, '#d6d1c4', .5); c.labels(im[636:1140, :1120], -.46, .41, 1120 / .92, {21: '#8b8475', 22: '#b9b3a4', 23: '#dad5c8', 24: '#efece3'}, {21: 0, 22: .35, 23: .7, 24: 1}); return {'chinese museum': a, 'two dragons': c}


def museum():
    F = _M; p = Paint(seen=1.2); X = F.wall(WEST, MID, 'W'); g = GROUND; red, cream, sill, timber, glass = p('#96503f', BRICK), p('#d3bd8c', BRICK), p('#5d5c5e', DARK), p('#6d2b33'), p('#2c333a', GLASS); roof, dark = p('#83878a', DARK), p('#2b2422', DARK); H = 8.15
    F.block(red, (WEST + .45, 10.0, -8.75, 7.4), g - 1, TOP - .3); F.block(roof, (WEST + .45, 9.9, -8.6, 7.2), TOP - .32, TOP - .25); [F.block(red, q, TOP - .32, TOP) for q in ((WEST + .45, 10.0, -8.75, -8.5), (WEST + .45, 10.0, 7.15, 7.4), (9.75, 10.0, -8.5, 7.15))]
    street = [(-6.75, .7), (-4.68, .7), (-2.62, .7), (2.6, .7), (4.66, .7), (6.72, .7)]; upper = [-7.15 + 2.043 * i for i in range(8)]; floors = [(6.75, 8.75), (10.2, 12.05), (13.3, 14.85)]; S0, S1, RISE = 2.05, 4.72, .2
    head = lambda c, h, z0, z1, rise, n=7: [(c + h, g + z0)] + [(c + h * (1 - 2 * i / (n - 1)), g + z1 + rise * (1 - (1 - 2 * i / (n - 1)) ** 2)) for i in range(n)] + [(c - h, g + z0)]
    holes = [head(c, h, S0, S1, RISE) for c, h in street] + [head(0, 1.42, .1, 4.62, .36, 11)] + [head(c, .52, a, b, .1) for a, b in floors for c in upper] + [head(c, .7, .2, 1.1, .14) for c, _ in street]
    cuts = [-H, -5.72, -3.65, -1.75, 0, 1.75, 3.63, 5.69, H]
    for z0, z1 in ((-1, 1.6), (1.6, 5.9), (5.9, 9.6), (9.6, 12.9), (12.9, TOP - g)):          # the front, floor by floor and between its openings, so that no piece is cut by many
        for a, b in zip(cuts, cuts[1:]):
            q = rect(a, g + z0, b, g + z1)
            for h in holes: q = q.difference(Polygon(h))
            for x in getattr(q, 'geoms', [q]):
                if x.geom_type == 'Polygon' and x.area > .001: X.relief(red, x.simplify(.0005), 0, -.5)
    X.box(dark, -H + .05, H - .05, g - .5, TOP - .4, -.62, -.46)
    def flat_arch(c, h, z, rise, t, n=11, splay=.16):
        """Cream bricks on end over an opening, splayed."""
        f = lambda x: g + z + rise * (1 - x * x)
        for i in range(n): x0, x1 = -1 + 2 * i / n + .012, -1 + 2 * (i + 1) / n - .012; k = 1 + splay / h; X.relief(cream, Polygon([(c + h * x0, f(x0)), (c + h * x1, f(x1)), (c + h * k * x1, f(x1) + t), (c + h * k * x0, f(x0) + t)]), .03, -.1)
    def window(c, h, z0, z1, rise, d=-.24):
        q = Polygon(head(c, h, z0, z1, rise)); X.relief(glass, q, d - .05, d - .2); i = q.buffer(-.06, join_style='mitre')
        for s in (-1, 1): X.relief(timber, q.difference(i).intersection(rect(*sorted((c, c + 9 * s))[:1], 0, sorted((c, c + 9 * s))[1], 99)).simplify(.0005), d + .03, d - .08)
        X.box(timber, c - h, c + h, g + (z0 + z1) / 2 - .03, g + (z0 + z1) / 2 + .03, d - .08, d + .03)
    for c, h in street:
        window(c, h, S0, S1, RISE); flat_arch(c, h, S1, RISE, .52); X.box(sill, c - h - .15, c + h + .15, g + S0 - .24, g + S0, -.3, .12); [X.box(timber, c + x - .012, c + x + .012, g + S0, g + S1 + .1, -.1, -.076) for x in np.linspace(-h + .09, h - .09, 9)]; [X.box(timber, c - h - .04, c + h + .04, g + z - .02, g + z + .02, -.105, -.07) for z in (S0 + .9, S0 + 1.25, S1 - .35)]
        X.relief(glass, Polygon(head(c, h, .2, 1.1, .14)), -.28, -.4); [X.box(timber, c + x - .012, c + x + .012, g + .2, g + 1.18, -.12, -.096) for x in np.linspace(-h + .09, h - .09, 9)]
    for a, b in floors:
        for c in upper: window(c, .52, a, b, .1); flat_arch(c, .52, b, .1, .36, 7, .1); X.box(sill, c - .62, c + .62, g + a - .14, g + a, -.3, .09)
    edges = sorted([-H, H] + [c + s * (h + .15) for c, h in street for s in (-1, 1)] + [-1.6, 1.6])
    for a, b in zip(edges[::2], edges[1::2]): X.box(cream, a, b, g + 4.56, g + 4.73, -.1, .025)          # strings of cream: beside the arches, between the floors, and at the windows' heads above
    for z0, z1, d in ((5.78, 5.95, .06), (6.03, 6.12, .03), (9.5, 9.67, .04), (12.84, 13.0, .04)): X.box(cream, -H, H, g + z0, g + z1, -.1, d)
    for a, b in floors[:2]:
        e = [-H] + [c + s * .64 for c in upper for s in (-1, 1)] + [H]; [X.box(cream, x0, x1, g + b - .16, g + b - .02, -.1, .02) for x0, x1 in zip(e[::2], e[1::2])]
    X.box(red, -H, H, TOP - .34, TOP - .2, -.3, .07); X.box(sill, -H - .03, H + .03, TOP - .08, TOP, -.5, .1)
    # the door, deep in its arch, under the board; a step of bluestone either side, and the lions
    flat_arch(0, 1.42, 4.62, .36, .52, 19, .2); wood = p('#4f3626'); X.box(wood, -1.42, 1.42, g, g + 4.6, -.46, -.4); [X.box(glass, x - .36, x + .36, g + .9, g + 2.6, -.42, -.36) for x in (-.45, .45)]; X.box(timber, -1.42, 1.42, g + 3.35, g + 3.5, -.45, -.1); X.box(glass, -1.35, 1.35, g + 3.5, g + 4.5, -.42, -.34); [X.box(timber, x - .03, x + .03, g, g + 3.4, -.45, -.33) for x in (-.92, 0, .92)]
    X.box(hang(p, ROW), -2.0, 2.0, g + 4.14, g + 4.84, .1, .2); [X.box(dark, x - .03, x + .03, g + 4.2, g + 4.8, -.1, .12) for x in (-1.8, 1.8)]; X.box(dark, -2.03, 2.03, g + 4.83, g + 4.87, .06, .22)
    marble, shade, blue = p('#e2ddd1'), p('#aaa294'), p('#4b4f55')
    for i, u in enumerate(LIONS):
        X.box(blue, *sorted((u - .95, u + .95)), g - .5, g + .24, -.1, 2.3); Y = X.moved(u=u, d=1.35); h = .5; R = lambda r, z: [Y.P(x * r, g + z, y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        loft(marble, [R(h + .05, .2), R(h + .05, .38), R(h + .03, .52), R(h - .02, .56)]); Y.box(hang(p, ROW + 1 + i), -h + .02, h - .02, g + .55, g + .96, -h + .02, h - .02); loft(marble, [R(h - .02, .95), R(h + .04, 1.02), R(h + .05, 1.16), R(h - .04, 1.17), R(h - .05, 1.24)])
        lion(marble, Y.moved(w=g + 1.24), i == 1, 1.12)
    return p.models('Chinese Museum')


def tianjin_gardens():
    F = _T; p = Paint(seen=1.2); granite, paving, bronze, trim = p('#85868a'), p('#a3a29e'), p('#34322f'), p('#4a4641'); g = 33.75; top = 34.95
    # the lions' blocks and the steps between them, down to the west
    for a, ball in ((-3.0, False), (-10.4, True)):
        F.block(granite, (-11.5, -8.9, a - .95, a + .95), g - 1, top - .2); F.block(granite, (-11.56, -8.85, a - 1.0, a + 1.0), top - .22, top); X = F.wall(-10.35, a, 'W', top)
        R = lambda r, z, k=1.25: [X.P(x * r, z, y * r * k) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; loft(bronze, [R(.6, 0), R(.6, .08), R(.55, .1), R(.53, .2), R(.48, .22), R(.48, .58), R(.52, .6), R(.52, .66)])
        for t, k in ((0, 1.25), (1, 1), (2, 1.25), (3, 1)):          # the cloth's corner over each side, framed panels and a row of beads
            Y = X.moved(turn=90 * t); d = .48 * k; w = .48 * (1.25 if k == 1 else 1); Y.relief(trim, Polygon([(-.22, .6), (0, .24), (.22, .6)]), d + .03, d - .05)
            for s in (-1, 1): Y.box(trim, *sorted((s * (w - .1), s * (w - .01))), .24, .57, d - .05, d + .018); Y.box(trim, *sorted((s * .26, s * (w - .13))), .5, .56, d - .05, d + .014)
            repeat(trim, Y, -w + .04, w - .04, .09, lambda m, Z, s_, d=d: Z.box(m, -.03, .03, .235, .285, d - .05, d + .02))
        lion(bronze, X.moved(w=.66), ball, 1.28)
    Y = F.wall(-11.5, -3.0, 'W', g); Y.box(p('#9b9a94'), -.55, .55, .12, .72, -.05, .02); letters(p('#232323'), lambda x: Y.moved(u=x, w=.47, d=.02), 'TIANJIN', .14, -.01, .008, .12, .13, False); letters(p('#232323'), lambda x: Y.moved(u=x, w=.22, d=.02), 'GARDENS', .14, -.01, .008, .12, .13, False)
    for i in range(4): F.block(granite, (-11.3 + .42 * i, -8.6, -9.45, -3.95), g - 1, 34.02 + .085 * (i + 1))
    F.block(paving, (-8.9, 2.6, -14.5, -3.2), g - 1, 34.36)
    # the pool and the worn stone in it
    t = np.arange(20) * 2 * math.pi / 20; pool = [(-3.4 + 3.6 * math.cos(k), -11.2 + 2.4 * math.sin(k)) for k in t]; F.extrude(granite, Polygon(pool).difference(Polygon([(-3.4 + 3.2 * math.cos(k), -11.2 + 2.0 * math.sin(k)) for k in t])), 34.2, 34.56); F.plan(p('#3f4a45'), [(-3.4 + 3.25 * math.cos(k), -11.2 + 2.05 * math.sin(k)) for k in t], 34.2, 34.43)
    F.block(granite, (-3.95, -2.85, -12.3, -11.3), 34.1, 34.62); S = F.wall(-3.4, -11.8, 'N', 34.62); rock = p('#c9a990', ROUGH); outline = [(-.34, 0), (.36, 0), (.44, .3), (.36, .55), (.46, .8), (.4, 1.15), (.44, 1.45), (.3, 1.7), (.36, 1.95), (.12, 2.2), (-.2, 2.26), (-.46, 2.05), (-.5, 1.85), (-.28, 1.75), (-.2, 1.5), (-.42, 1.35), (-.46, 1.05), (-.3, .8), (-.44, .5)]
    hole = lambda u, w, a, b: [(u + a * math.cos(k), w + b * math.sin(k)) for k in np.arange(7) * 2 * math.pi / 7]; S.relief(rock, Polygon(outline, [hole(-.05, 1.05, .14, .18), hole(.12, .5, .1, .15), hole(.1, 1.62, .1, .11)]), .2, -.2)
    for u, w, d, r in ((-.2, .25, .16, .24), (.25, .2, -.14, .24), (.3, .95, .14, .2), (-.28, 1.15, -.14, .18), (-.2, 1.98, .1, .26), (.15, 1.95, -.1, .24), (.28, 1.3, -.12, .2), (-.3, .62, .1, .17)): blob(rock, S, (u, w, d), (r, r * 1.1, r * .8), 7, 4)
    stone = p('#9a958c', ROUGH)
    for b, a, r, z in ((-6.9, -12.9, .55, 34.36), (-6.0, -13.7, .7, 34.34), (-1.0, -14.0, .8, 34.34), (.6, -13.1, .6, 34.34), (-4.6, -14.1, .5, 34.36), (1.6, -11.4, .5, 34.34), (-7.6, -10.9, .45, 34.36)): blob(stone, F.wall(b, a, 'N', z), (0, .12, 0), (r, r * .55, r * .7), 7, 4)
    wall = p('#26272b', DARK); F.block(wall, (3.35, 3.65, -10.3, -3.0), g - 1, 36.0); [F.block(p('#c9bfa2'), (3.3, 3.7, a - .22, a + .22), 34.95, 35.8) for a in (-9.4, -3.9)]
    # the pavilion: posts, beams that run past them, round purlins, and a roof in three leaves, two of them tipped up
    red, beam, black = p(soft('#7a2230')), p(soft('#6a1f2c')), p('#232529', DARK); c, a0 = -8.4, -24.9; f0 = 34.6; F.block(granite, (c - 3.0, c + 2.9, a0 - 2.9, a0 + 3.0), g - 1, f0); circle = lambda b, a, r, z: [F.O + F.B * (b + r * math.cos(k)) + F.A * (a + r * math.sin(k)) + UP * z for k in np.arange(12) * math.pi / 6]
    for b in (c - 1.35, c + 1.35):
        for a in (a0 - 1.6, a0 + 1.6): loft(red, [circle(b, a, .15, f0 - .02), circle(b, a, .15, 37.15)])
        F.block(beam, (b - .1, b + .1, a0 - 2.3, a0 + 2.3), 37.12, 37.38)
    for a in (a0 - 1.6, a0 + 1.6): F.block(beam, (c - 1.9, c + 1.9, a - .09, a + .09), 36.9, 37.14)
    for b in np.linspace(c - 1.3, c + 1.3, 6): W = F.wall(b, a0, 'E', 0); limb(black, W, [(-2.5, 37.47, 0), (2.5, 37.47, 0)], [.085, .085], 8)
    def leaf_(b0, z0, b1, z1, s0, s1): v = np.array([F.O + F.B * b + F.A * (a0 + a) + UP * (z + t) for t in (0, .07) for b, z, a in ((b0, z0, s0), (b1, z1, s0), (b1, z1, s1), (b0, z0, s1))]); black.add(v, wind_outward(v, np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])))
    leaf_(c - 1.5, 37.58, c + 1.5, 37.58, -2.7, 2.7); leaf_(c + .2, 37.72, c + 2.6, 38.55, -2.7, 2.2); leaf_(c - .9, 37.68, c - 2.9, 38.3, -2.2, 2.7); F.block(granite, (c - 1.0, c - .5, a0 - 1.1, a0 + 1.1), f0, f0 + .45)
    return p.models('Tianjin Gardens')


def chinese_museum(): return museum() + tianjin_gardens()
