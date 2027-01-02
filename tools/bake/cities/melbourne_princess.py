"""The Princess Theatre, Spring Street, Melbourne (William Pitt, 1886), hand-built as painted pieces (cities/painted.py), its royal arms, slates, shells and foliage
drawn by the app as pictures (pictures.py).

A palace front fifty metres long, alike either side of its middle. Three domed pavilions stand forward; between them, on the first floor, run two conservatories of iron and coloured
glass, the theatre's winter garden, each of three arched bays, and over and behind these the wall is set back under a balustrade, a slate roof with round louvred windows, and iron
cresting. The middle pavilion has Corinthian columns and pilasters about three arches, each with a round window over a pedimented one, and a pediment with Queen Victoria's arms: the lion and the
unicorn, the garter, the quarters of England, Scotland and Ireland parted by a broad white cross, and DIEU ET MON DROIT. On the pediment stands a gilded figure of Fame with a
trumpet, under an arch of electric letters, PRINCESS, and at its feet lie two gilded lions. Each dome is square and swells like a bell, in scalloped slate of two greys laid in zigzag bands, with
a crown of wrought iron on top. Over the pavement runs a copper awning fringed with glass drops and bulbs, which bows up over the middle.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): every wall's line, the domes, the roofs, the fly tower, the awning, the street. 2023 building footprints (CC BY 4.0), structure 809046.
  Photographs on Wikimedia Commons: "Melbourne Princess Theatre Feb 2013", taken square on with a shifting lens, whose camera was solved from the cloud (to about 10 cm on the front) and from
    which the front was read, squared up, and its carvings traced; "Princess Threatre Melbourne" for the middle dome, Fame and the arms; "AUS Melbourne, Central Business District,
    Spring Street 004" to "007" (2023) for the colours, the awning and the street floor; "Princess Theatre at dusk, Melbourne Australia" for the lights.

Measured: the front's widths and levels to about 0.1 m, depths and roofs to about 0.25 m. Estimated: how far mouldings stand out; the north pavilion and the half of the front behind the trees,
taken to mirror the south; the middle window, which a show's sign hides in every photograph here, drawn as its neighbours; the back of the domes. The sides and the back are plain at the survey's
levels. Left out: the signs, nest and lamps of the show running since 2019 (the lamps on the awning are the white globes of 2013), flags, and the patterns in the conservatories' coloured glass.
"""
import math, os
import numpy as np
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, box as rect
from pictures import Canvas, Place, hang, soft
from cities.painted import Paint, DARK, GLASS, LIT, BRICK
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import sweep, stem, leaf, berry, curl, letters
from cities.melbourne_little_bourke import skin, sash, ring, column, pediment, moulding, head, rooted
from cities.melbourne_cohen_place import limb, blob
from cities.sydney_landmarks import UP, wind_outward

LON, LAT, AXIS = 144.97232158, -37.81072594, 340.2       # the middle of the surveyed plan; +a runs up Spring Street to the north, +b east, across it
FRONT, MID = 20.3, .3                                    # the forward wall; the front's middle
STREET = 33.0                                            # the pavement (m AHD)
DOME, SIDE, INB, DB, SB = 5.7, 24.0, 16.05, 14.9, 16.6   # half the middle pavilion; the front's end and the side pavilions' inner corner, from the middle; how far forward the domes' middles stand
_F = Frame(LON, LAT, AXIS); _at = lambda b, s: tuple((_F.O + _F.B * b + _F.A * (MID + s))[:2])
ROW = 26
SHELLS = ((0., 0), (3.8, 1), (18.82, 1), (21.45, 1))     # the middles of the windows under shells: one, and pairs
SHELL = 1.01
LIFT = .24                                               # how much of the pediment's foot its own cornice hid from the photographer, looking up
PLACES = [Place('royal arms', _at(FRONT, 0), 46.6 + LIFT, .05), Place('foliage', _at(FRONT, 0), 46.8 + LIFT, .03, 1.8), *(Place('shell', _at(FRONT, 0), 41.45, .05, c - SHELL / 2 if f else 0) for c, f in SHELLS), Place('slates', _at(DB, -.1), 47.5, .02), *(Place('slates', _at(SB, s), 47.5, .02) for s in (-19.9, 19.9))]


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_princess.png'))); a = Canvas(3.4, 2.12, 125, '#8d857e', .3)
    a.labels(im[:1908, :3060], -1.7, 2.12, 900, {1: '#a79c8c', 2: '#4b4643', 3: '#7a7470', 4: '#aaa49e', 5: '#ebe8e4', 6: '#a3423c', 7: '#6f745f', 8: '#d8ae55'}, {1: .1, 2: .1, 3: .4, 4: .7, 5: 1, 6: .7, 7: .5, 8: 1})
    f = Canvas(2.22, .953, 115, '#d2c29c', .5); f.labels(im[1908:2766, :1998], -1.11, .953, 900, {11: '#9a8762', 12: '#bba880', 13: '#d5c6a1', 14: '#e4d8b8'}, {11: 0, 12: .35, 13: .6, 14: 1}, mirror=True)
    s = Canvas(SHELL, .572, 180, '#b98d3c', .3); s.labels(im[1908:2595, 1998:3210], -SHELL / 2, .572, 1200, {21: '#6e4a18', 22: '#a97a2e', 23: '#dcae55', 24: '#f6dc98'}, {21: 0, 22: .35, 23: .7, 24: 1}); return {'royal arms': a, 'foliage': f, 'shell': s, 'slates': _slates()}


def _slates():
    """Scalloped slates, each row half a slate off the last, in two greys whose bands meet in zigzags, as on the domes: pale at the foot, then dark and pale by turns."""
    W, H, w, h = 10.0, 6.4, .4, .25; c = Canvas(W, H, 50, '#5a5d64', .2); pale, dark = ('#96978c', '#a09f92', '#8d8f88'), ('#62656c', '#6a6d74', '#5b5e66'); n = int(W / w) + 2
    for r in range(-1, int(H / h) + 2):          # from the eave up, each row lapping the one under it
        for i in range(-n // 2, n // 2 + 1):
            u = (i + .5 * (r % 2)) * w; z = r * h; zig = 2.6 * abs(((u / w) / 3.5) % 2 - 1) - 1.3; k = r + zig; col = pale if k < 5 or 11 < k < 14.5 or 18.5 < k < 21 else dark
            c.patch('#3c3e44', Polygon([(u - w / 2, z + h * 1.7), (u - w / 2, z + h * .55), (u - w * .42, z + h * .25), (u - w * .25, z + .01), (u, z - .05), (u + w * .25, z + .01), (u + w * .42, z + h * .25), (u + w / 2, z + h * .55), (u + w / 2, z + h * 1.7)]), .1)
            c.patch(col[(i * 7 + r * 5) % 3], Polygon([(u - w / 2 + .012, z + h * 1.7), (u - w / 2 + .014, z + h * .57), (u - w * .39, z + h * .29), (u - w * .23, z + .04), (u, z - .018), (u + w * .23, z + .04), (u + w * .39, z + h * .29), (u + w / 2 - .014, z + h * .57), (u + w / 2 - .012, z + h * 1.7)]), .8)
    return c


# the arms' parts as outlines, traced from the photograph, in the tracing's own pixels: 450 to the metre, from 1.75 m left of the middle and z 48.72
ARMS = [(.13, [(50, 880), (70, 820), (170, 830), (260, 780), (400, 760), (480, 780), (560, 800), (745, 850), (930, 800), (1000, 770), (1100, 770), (1200, 820), (1330, 870), (1400, 840), (1430, 900), (1400, 938), (745, 942), (90, 938)]),
        (.2, [(745 + 262 * math.cos(t), 590 + 262 * math.sin(t)) for t in np.arange(24) * math.pi / 12]),
        (.27, [(35, 470), (35, 430), (70, 408), (115, 425), (140, 480), (120, 560), (72, 620), (100, 640), (160, 590), (235, 540), (250, 480), (240, 400), (245, 300), (280, 215), (340, 180), (420, 185), (450, 230), (475, 280), (480, 340), (500, 375), (560, 350), (500, 420), (475, 470), (480, 560), (460, 650), (400, 640), (300, 660), (270, 700), (170, 770), (140, 820), (90, 840), (75, 790), (100, 700), (40, 680), (28, 620), (60, 560), (90, 500), (85, 480), (55, 490)]),
        (.275, [(870, 375), (930, 360), (985, 415), (1010, 380), (995, 300), (990, 265), (1040, 225), (1060, 195), (1150, 190), (1195, 240), (1200, 400), (1185, 480), (1260, 545), (1330, 590), (1400, 590), (1410, 520), (1365, 470), (1365, 430), (1410, 400), (1460, 440), (1470, 480), (1440, 500), (1398, 478), (1430, 560), (1420, 660), (1370, 700), (1340, 700), (1385, 820), (1350, 830), (1290, 760), (1200, 690), (1110, 640), (1170, 640), (1175, 700), (1110, 750), (1090, 740), (1120, 690), (1060, 640), (1000, 590), (960, 660), (965, 540), (1010, 450), (940, 400), (880, 402)]),
        (.26, [(715, 75), (765, 75), (770, 150), (835, 185), (845, 240), (830, 300), (860, 330), (870, 365), (605, 365), (640, 320), (640, 280), (625, 220), (650, 170), (710, 160)])]
SWELL = [(47.6, 4.92, 2.72), (48.5, 4.8, 2.6), (49.4, 4.55, 2.38), (50.3, 4.2, 2.1), (51.2, 3.72, 1.76), (51.9, 3.22, 1.42), (52.6, 2.75, None), (53.3, 2.42, None)]          # the domes' half widths by level: the middle one, and the side ones


def princess_theatre():
    F = _F; p = Paint(seen=1.2); X = F.wall(FRONT, MID, 'E'); W_, T_, S_, C_ = p('#d8caa6'), p('#e3d8ba'), p('#b9a680'), p('#c4a765'); wall, trim, shade, carve = W_, T_, S_, C_
    iron, grey, lead, gilt, copper, granite, wood = p('#b9c4bf'), p('#93a59b'), p('#9ba19f'), p('#e0ae3c'), p('#9f6f55'), p('#3f4246'), p('#8a5330'); glass, pane, dark = p('#2c343b', GLASS), p('#3c4a5c', GLASS), p('#2b2826', DARK); louvre, steel, brick, tin = p('#6d7173', DARK), p('#a9b2b0', DARK), p('#82685a', BRICK), p('#8b9193', DARK); bulb = p('#ffe0a0', LIT)
    B = lambda m, b0, b1, s0, s1, z0, z1: F.block(m, (b0, b1, MID + s0, MID + s1), z0, z1); pair = (-1, 1); so = lambda a, b: sorted((a, b))
    hullf = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    def hull(m, pts): v = np.array([F.O + F.B * b + F.A * (MID + s) + UP * z for b, s, z in pts]); m.add(v, wind_outward(v, np.array(hullf)))
    # ================================================================ behind the front, at the survey's levels
    B(brick, -19.9, 12.5, -23.95, 23.9, STREET - 1, 48.2); B(wall, 12.4, 15.5, -23.95, 23.95, STREET - 1, 46.3); B(tin, -19.7, 12.3, -23.8, 23.7, 48.15, 48.3)
    for b0, z0, b1, z1 in ((-12.6, 48.7, -1.95, 55.1), (-1.95, 55.1, 8.6, 48.7)): hull(tin, [(b0, -4.8, 48.2), (b1, -4.8, 48.2), (b1, 23.6, 48.2), (b0, 23.6, 48.2), (b0, -4.8, z0), (b1, -4.8, z1), (b1, 23.6, z1), (b0, 23.6, z0)])          # the auditorium's long gable
    hull(brick, [(-12.8, 23.6, 48), (8.8, 23.6, 48), (8.8, 23.95, 48), (-12.8, 23.95, 48), (-2.2, 23.6, 55.45), (-1.7, 23.6, 55.45), (-1.7, 23.95, 55.45), (-2.2, 23.95, 55.45)]); B(brick, -19.9, -13.3, -5.4, 3.4, 48, 55.3); B(brick, -19.9, -13.3, -24.4, -5.4, 48, 52.0); B(brick, -19.9, -13.3, 3.4, 21.8, 48, 51.4); B(tin, -19.6, -13.6, -5.1, 3.1, 55.28, 55.4)
    f0, f1 = -20.9, -5.05; B(louvre, -12.9, 9.35, f0, f1, 48.1, 57.3); B(tin, -13.2, 9.7, f0 - .2, f1 + .2, 57.3, 57.6)          # the fly tower: louvred sheets in a steel frame, braced at its edges
    for Y, h in ((F.wall(9.35, MID + (f0 + f1) / 2, 'E'), (f1 - f0) / 2), (F.wall(-1.8, MID + f1, 'N'), 11.1), (F.wall(-1.8, MID + f0, 'S'), 11.1)):
        n = 8 if h < 10 else 11; xs = np.linspace(-h, h, n + 1); [Y.box(steel, x - .09, x + .09, 48.2, 57.3, -.1, .14) for x in xs]; [Y.box(steel, -h, h, z - .08, z + .08, -.1, .12) for z in (49.9, 51.7, 53.5, 55.4, 57.1)]
        [Y.box(p('#7b7f81', DARK), -h, h, z, z + .07, -.05, .03) for z in np.arange(48.6, 57, .6)]
        for i in range(n):
            for z0, z1 in ((55.4, 57.1),) if 0 < i < n - 1 else ((55.4, 57.1), (53.5, 55.4), (51.7, 53.5)): [stem(steel, Y, [(xs[i], za), (xs[i + 1], zb)], [.1, .1], .05, .04) for za, zb in ((z0, z1), (z1, z0))]
    # ================================================================ the walls
    def garland(m, Y, s):
        """One swag of the frieze between two knots."""
        Y.relief(m, Polygon([(x * s * .44, 46.12 - .16 * (1 - x * x)) for x in (-1, -.5, 0, .5, 1)] + [(x * s * .46, 46.1 - .25 * (1 - x * x)) for x in (.98, .5, 0, -.5, -.98)]), .05, -.03); Y.relief(m, Polygon([(-s * .5 - .06, 46.18), (-s * .5 - .025, 45.88), (-s * .5 + .025, 45.88), (-s * .5 + .06, 46.18)]), .07, -.03)
    def wreath(Y, u, z, r=.15): ring_ = [(u + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]; [berry(shade, Y, x, y, .055, 0, .05, 5) for x, y in ring_]
    def entab(Y, u0, u1, lo, d=0., dz=0., swags=True, run=()):
        """The great entablature over (u0, u1): an architrave in two bands, the frieze with its swags, dentils, brackets and cornice."""
        z = lambda q: q + dz; Y.box(wall, u0, u1, z(45.38), z(46.98), lo, d); Y.box(trim, u0 - .03, u1 + .03, z(45.55), z(45.62), d - .1, d + .05); Y.box(trim, u0 - .03, u1 + .03, z(45.74), z(45.82), d - .1, d + .08); V = Y.moved(d=d, w=dz)
        for a, b in run or ((u0 + .55, u1 - .55),): repeat(shade, V, a, b, .52, garland) if swags else None
        repeat(trim, V, u0, u1, .19, lambda m, Q, s: Q.box(m, -.058, .058, 46.27, 46.42, -.05, .1)); repeat(trim, V, u0 + .05, u1 - .05, .5, lambda m, Q, s: Q.moved(turn=90).relief(m, Polygon([(-.38, 46.62), (-.38, 46.55), (-.28, 46.49), (-.06, 46.47), (.05, 46.47), (.05, 46.62)]), .07, -.07)); moulding(trim, Y, u0 - .02, u1 + .02, z(46.6), z(46.98), .58, d)
    def urn(Y, u, d, z, k=1.): loft(lead, [[Y.P(u + r * k * math.cos(t), z + h * k, d + r * k * math.sin(t)) for t in np.arange(10) * math.pi / 5] for r, h in ((.16, 0), (.16, .07), (.07, .12), (.07, .2), (.2, .33), (.3, .55), (.3, .68), (.33, .74), (.3, .8), (.13, .87), (.08, .95), (.13, 1.02), (.06, 1.14), (.025, 1.5))]); [berry(lead, Y.moved(u=u, d=d, turn=t * 90), 0, z + .6 * k, .07 * k, .27 * k, .07 * k, 6) for t in range(4)]
    def rail(Y, us, z0, z1, d, half=.27):
        """A balustrade between pedestals at us."""
        for u in us: Y.box(wall, u - half, u + half, z0, z1, d - .5, d + .04); Y.box(trim, u - half - .04, u + half + .04, z1, z1 + .13, d - .54, d + .09); Y.box(shade, u - half + .1, u + half - .1, z0 + .4, z1 - .1, d, d + .055)
        for a, b in zip(us, us[1:]):
            a, b = a + half, b - half; Y.box(wall, a, b, z0, z0 + .3, d - .42, d - .02); Y.box(trim, a, b, z1 - .14, z1 + .06, d - .44, d + .02); repeat(trim, Y, a + .04, b - .04, .235, lambda m, Q, s: baluster(m, Q, 0, d - .22, z0 + .29, z1 - .13, .075))
    def capital(Y, u, hw, z0, z1, d):
        """A pilaster's capital: a bell, two rows of leaves, scrolls at the corners and a block."""
        Y.box(carve, u - hw * .86, u + hw * .86, z0, z1 - .07, d - .3, d + .03); Y.box(trim, u - hw * 1.18, u + hw * 1.18, z1 - .08, z1, d - .3, d + .16); Y.box(trim, u - hw * .95, u + hw * .95, z0 - .04, z0, d - .2, d + .06); h = z1 - z0
        for i in range(3): x = u + (i - 1) * hw * .62; leaf(carve, Y, (x, z0), (x, z0 + h * .5), hw * .62, d + .03, .09)
        for i in range(2): x = u + (i - .5) * hw * .66; leaf(carve, Y, (x, z0 + h * .3), (x, z0 + h * .8), hw * .55, d + .03, .11)
        for e in pair: stem(carve, Y, [(u + e * (hw * .92 + x), z1 - .2 + y) for x, y in curl(0, 0, .1, 200 if e > 0 else -20, .95 * e, 8)], [.05, .03], d + .05, .06)
        berry(carve, Y, u, z1 - .05, .06, d + .12, .06, 6)
    def pilaster(u, hw, d=.14): X.box(trim, u - hw - .08, u + hw + .08, 39.75, 39.92, -.3, d + .08); X.box(trim, u - hw - .04, u + hw + .04, 39.92, 40.05, -.3, d + .04); X.box(wall, u - hw, u + hw, 40.0, 44.5, -.3, d); capital(X, u, hw, 44.5, 45.38, d)
    def window(c, k, open_=True):
        """A first-floor window: pilasters, a shell in the arch over its head, a pediment with a leaf in it."""
        for e in pair: X.box(trim, *so(c + e * .6, c + e * .86), 39.78, 42.3, -.2, .09); [X.box(shade, c + e * (.655 + .05 * i) - .012, c + e * (.655 + .05 * i) + .012, 39.95, 41.1, .05, .1) for i in range(4)]; X.box(trim, *so(c + e * .57, c + e * .89), 42.2, 42.34, -.2, .14); stem(carve, X, [(c + e * (.34 + x), 42.13 + y) for x, y in curl(0, 0, .07, 90, e * 1., 7)], [.03, .02], .0, .03)
        X.box(hang(p, ROW + 2 + k), c - SHELL / 2, c + SHELL / 2, 41.45, 42.02, -.3, -.12); ring(trim, X, head(c, .505, 41.4, 41.48, .52), head(c, .6, 41.4, 41.48, .63), .07, -.2); X.box(trim, c - .1, c + .1, 42.0, 42.34, -.1, .13); X.box(trim, c - .54, c + .54, 41.32, 41.46, -.25, .04)
        sash(iron, glass, X, [(c + .5, 39.78), (c + .5, 41.34), (c - .5, 41.34), (c - .5, 39.78)], -.24, [(c - .5, 40.52, c + .5, 40.58)], .05); X.box(trim, c - .56, c + .56, 39.66, 39.8, -.3, .1)
        pediment(trim, X, c, .96, 42.52, .5, .2, -.1, .1); palm(carve, X, c, 42.54, .4, .1, 78, 7); palm(carve, X, c, 43.08, .26, .16)
    def roundel(u, z): X.relief(shade, Point(u, z).buffer(.2, quad_segs=4), .05, -.05); X.relief(trim, Point(u, z).buffer(.15, quad_segs=3), .08, .0); berry(shade, X, u, z, .08, .08, .05, 6)
    opening = lambda c: head(c, .505, 39.78, 41.48, .52, 11)
    # ---------------------------------------------------------------- the side pavilions
    for e in pair:
        q = so(e * INB, e * SIDE); c0 = e * (INB + SIDE) / 2; wins = [e * s for s in (18.82, 21.45)]; attic = [[(c + .5, 44.18), (c + .5, 44.86), (c - .5, 44.86), (c - .5, 44.18)] for c in wins]
        skin(wall, X, *q, 38.3, 45.4, [opening(c) for c in wins] + attic, 0, -.6); X.box(dark, q[0] + .1, q[1] - .1, 38.4, 45.3, -.9, -.58); B(wall, 15.6, FRONT - .6, *q, 38.3, 47.1)
        for c in wins: window(c, 2 if abs(c) < 20 else 3)
        for h, c in zip(attic, wins):
            sash(iron, glass, X, h, -.2, (), .05); ring(trim, X, h, [(c + .66, 44.02), (c + .66, 45.0), (c - .66, 45.0), (c - .66, 44.02)], .07, -.1); [X.box(trim, *so(c + s * .6, c + s * .82), z - .09, z + .09, -.1, .06) for s in pair for z in (44.1, 44.92)]; X.box(trim, c - .8, c + .8, 45.0, 45.07, -.1, .16); X.relief(trim, Polygon([(c - .86, 45.07)] + [(c + .86 * math.cos(t), 45.07 + .3 * math.sin(t)) for t in np.radians(np.linspace(168, 12, 7))] + [(c + .86, 45.07)]), .12, -.1); palm(carve, X, c, 45.1, .34, .12, 80, 7)
        for u in (16.55, 20.14, 22.72): roundel(e * u, 43.2)
        moulding(trim, X, q[0], q[1], 43.72, 43.9, .12); repeat(trim, X, q[0] + .1, q[1] - .1, .12, lambda m, Q, s: Q.box(m, -.035, .035, 43.62, 43.72, -.05, .05)); X.box(trim, *q, 43.5, 43.56, -.1, .05)
        for u in (INB + .32, SIDE - .32): pilaster(e * u, .28)
        entab(X, *q, -4.6, .14); [wreath(X.moved(d=.14), e * u, 46.05) for u in (INB + .3, SIDE - .3)]
        for Y, s in ((F.wall(0, MID + q[0], 'S'), 1), (F.wall(0, MID + q[1], 'N'), -1)):          # its returns
            inner = (s > 0) == (e > 0); u0, u1 = so(s * 15.65, s * (FRONT + .14)); moulding(trim, Y, u0, u1, 46.6, 46.98, .5, 0., False) ; repeat(trim, Y, u0, u1, .19, lambda m, Q, t: Q.box(m, -.058, .058, 46.27, 46.42, -.05, .1)); repeat(shade, Y, u0 + .3, u1 - .3, .52, garland); Y.box(trim, u0, u1, 45.74, 45.82, -.1, .07)
        us = [e * s for s in (INB + .3, 20.0, SIDE - .3)]; rail(X, sorted(us), 46.95, 48.02, .1); [urn(X, u, -.16, 48.14) for u in us]
        for Y, s in ((F.wall(0, MID + q[0] + .04, 'S'), 1), (F.wall(0, MID + q[1] - .04, 'N'), -1)): rail(Y, sorted([s * (FRONT - .17), s * 16.6, s * 13.2]), 46.95, 48.02, 0.)
        B(tin, 12.6, FRONT - .3, q[0] + .3, q[1] - .3, 46.9, 47.5)
    # ---------------------------------------------------------------- the middle pavilion
    D = .32; arches = (-3.8, 0, 3.8); C = X.moved(d=0); oculi = [[(c + .34 * math.cos(t), 44.3 + .34 * math.sin(t)) for t in np.arange(16) * math.pi / 8] for c in arches]; skin(wall, X, -DOME, DOME, 38.3, 45.4, [opening(c) for c in arches] + oculi, 0, -.6); X.box(dark, -DOME + .1, DOME - .1, 38.4, 45.3, -.9, -.58); B(wall, 15.6, FRONT - .6, -DOME, DOME, 38.3, 48.3)
    for i, c in enumerate(arches):
        window(c, 1 if c else 0); oc = Point(c, 44.3); X.relief(glass, oc.buffer(.38, quad_segs=4), -.2, -.3)
        ring(trim, X, [(c + .34 * math.cos(t), 44.3 + .34 * math.sin(t)) for t in np.arange(16) * math.pi / 8], [(c + .47 * math.cos(t), 44.3 + .47 * math.sin(t)) for t in np.arange(16) * math.pi / 8], .07, -.15); [X.box(trim, c + x - .08, c + x + .08, 44.3 + y - .08, 44.3 + y + .08, -.1, .1) for x, y in ((.5, 0), (-.5, 0), (0, .5), (0, -.5))]
        A = lambda r: [(c + r, 43.62)] + [(c + r * math.cos(t), 43.62 + r * math.sin(t)) for t in np.radians(np.linspace(0, 180, 17))] + [(c - r, 43.62)]; ring(trim, X, A(1.24)[1:-1], A(1.42)[1:-1], .12, -.05); ring(trim, X, A(1.42)[1:-1], A(1.52)[1:-1], .2, -.05); X.relief(trim, Polygon([(c - .1, 44.82), (c + .1, 44.82), (c + .16, 45.36), (c - .16, 45.36)]), .27, -.05); stem(carve, X, [(c + x, 45.18 + y) for x, y in curl(0, 0, .08, 0, 1.1, 8)], [.04, .03], .27, .03)
        for e in pair: X.box(trim, *so(c + e * 1.18, c + e * 1.56), 39.75, 43.3, -.1, .1); X.box(trim, *so(c + e * 1.14, c + e * 1.6), 43.3, 43.6, -.1, .18); roundel(c + e * .92, 43.05); [leaf(shade, X, (c + e * 1.34, 45.3), (c + e * x, z), .1, .01, .04) for x, z in ((1.02, 45.28), (1.18, 45.1), (1.5, 44.75))]
        moulding(trim, X, c - 1.18, c + 1.18, 43.38, 43.5, .09); repeat(trim, X, c - 1.1, c + 1.1, .12, lambda m, Q, s: Q.box(m, -.035, .035, 43.28, 43.38, -.05, .05))
    for e in pair: pilaster(e * 5.36, .3, D); X.box(wall, *so(e * 5.05, e * DOME), 39.0, 45.4, -.4, .1); X.box(trim, e * 1.83 - .42, e * 1.83 + .42, 39.72, 39.84, -.1, .62); column(F, X, trim, e * 1.83, .3, .265, 39.84, 44.46, 12, False); X.box(trim, e * 1.83 - .33, e * 1.83 + .33, 45.3, 45.38, -.05, .63); loft(carve, [[X.P(e * 1.83 + r * math.cos(t), z, .3 + r * math.sin(t)) for t in np.arange(12) * math.pi / 6] for r, z in ((.23, 44.4), (.235, 44.9), (.3, 45.31))]); [leaf(carve, X.moved(u=e * 1.83, d=.3, turn=t), (0, z0), (0, z1), .2, .23, .13) for z0, z1, ts in ((44.46, 44.86, range(-90, 91, 45)), (44.68, 45.14, (-67, -22, 22, 67))) for t in ts]; [stem(carve, X.moved(u=e * 1.83, d=.3, turn=t), [(x * (1 if t < 0 else -1) * -1, 45.17 + y) for x, y in curl(0, 0, .1, 90, 1., 6)], [.05, .03], .33, .05) for t in (-45, 45)]
    Z = X.moved(d=D); entab(X, -DOME, DOME, -4.6, D, 0, True, ((-5.0, -2.5), (2.5, 5.0))); [wreath(Z, e * 5.4, 46.05) for e in pair]; letters(p('#f6efd8'), lambda x: Z.moved(u=x, w=45.89), 'PRINCESS THEATRE', .27, -.02, .045, .17, .17); berry(p('#f6efd8'), Z, .05, 46.12, .035, 0, .04, 5)
    # the pediment: raking cornices on brackets, the arms, a panel of foliage in either corner
    half, base, apex = 6.35, 46.98, 49.72; rk = (apex - base - .3) / half; X.relief(wall, Polygon([(-half + .3, base - .02), (half - .3, base - .02), (0, apex - .2)]), D - .05, -1.2)
    for e in pair:
        for t0, t1, d in ((-.3, -.16, .28), (-.16, .0, .46), (0, .17, .62)): X.relief(trim, Polygon([(e * (half + .05), base + .3 + t0), (0, apex + t0), (0, apex + t1), (e * (half + .05), base + .3 + t1)]), D + d, -1.0)
        n = 24; [X.relief(shade, Polygon([(e * (half * (1 - (i + .25) / n)), base + .3 - .42 + rk * half * (i + .25) / n), (e * (half * (1 - (i + .75) / n)), base + .3 - .42 + rk * half * (i + .75) / n), (e * (half * (1 - (i + .75) / n)), base + .3 - .28 + rk * half * (i + .75) / n), (e * (half * (1 - (i + .25) / n)), base + .3 - .28 + rk * half * (i + .25) / n)]), D + .1, D - .1) for i in range(2, n)]
        X.relief(hang(p, ROW + 1), Polygon([(e * 1.83, 47.1), (e * 3.9, 47.1), (e * 1.83, 47.92)]), D + .02, D - .2); ring(trim, X, [(e * 1.83, 47.1), (e * 3.9, 47.1), (e * 1.83, 47.92)], [(e * 1.74, 47.04), (e * 4.15, 47.04), (e * 1.74, 48.04)], D + .05, D - .1, False)
    for d, q in ARMS: X.relief(hang(p, ROW), Polygon([(x / 450 - 1.75 + .002 * math.sin(y * 1.7), 48.72 + LIFT - y / 450 + .002 * math.sin(x * 1.3)) for x, y in q]), D + d, D - .1)
    # Fame on her pedestal, the lions on their blocks, and the electric sign on its bent frame
    X.box(wall, -.62, .62, 48.6, 50.1, -.95, -.1); X.box(trim, -.7, .7, 50.05, 50.2, -1.02, -.03); X.box(wall, -.36, .36, 50.2, 50.42, -.85, -.2); _fame(gilt, X.moved(w=50.42, d=-.5))
    for e in pair: q = so(e * 3.5, e * 5.95); X.box(wall, *q, 46.9, 48.0, -1.2, .1); X.box(trim, q[0] - .06, q[1] + .06, 48.0, 48.16, -1.26, .16); X.box(shade, q[0] + .25, q[1] - .25, 47.35, 47.85, .05, .13); _lion(gilt, X.moved(u=e * 4.72, w=48.16, d=-.5), e)
    R, zc = 5.95, 43.98; sign, frame = p('#4a4340'), p('#2f2c2b', DARK)
    for r in (R - .06, R + .62): limb(frame, X, [(r * math.sin(t), zc + r * math.cos(t), .62) for t in np.radians(np.linspace(-37, 37, 15))], [.035] * 15, 5)
    for i, ch in enumerate('PRINCESS'):
        t = math.radians(-31.5 + 9 * i); c, s = math.cos(t), math.sin(t); O = X.P(R * s, zc + R * c, .62); Y = X.moved(); Y.O = O; U0, Q0 = X.U, UP
        class L:          # the wall turned in its own plane, so that the letter stands on the arc
            N = X.N; U = X.U * c - UP * s
            @staticmethod
            def P(u, w, d): a = [np.asarray(v, 'f8') for v in np.broadcast_arrays(u, w, d)]; return O + np.multiply.outer(a[0], X.U * c - UP * s) + np.multiply.outer(a[1], UP * c + X.U * s) + np.multiply.outer(a[2], X.N)
        from cities.melbourne_regent import GLYPH
        k, strokes = GLYPH[ch]; h = .54
        for st in strokes:
            pts = [((x - k / 2) * h, .02 + y * h) for x, y in st]; stem(sign, L, pts if len(pts) != 2 else [pts[0], pts[1]], [.13, .13], 0, .05); ls = LineString(pts); m = max(2, int(ls.length / .11)); [berry(bulb, L, *ls.interpolate((j + .5) / m, normalized=True).coords[0], .034, .045, .05, 5) for j in range(m)]
    # ---------------------------------------------------------------- the conservatories, and the wall set back over them
    for e in pair:
        q = so(e * DOME, e * INB); bays = [e * s for s in (7.55, 10.95, 14.35)]; B(wall, 15.0, 15.7, *q, 38.3, 47); G = X.moved(d=-.05); mull = [e * s for s in (5.86, 6.42, 8.68, 9.82, 12.08, 13.22, 15.48, 15.9)]
        B(lead, 15.7, FRONT - .2, *q, 43.36, 43.46); G.box(iron, *q, 39.72, 39.95, -.35, .05); G.box(grey, *q, 42.9, 43.36, -.35, .03); G.box(iron, *q, 43.3, 43.42, -.4, .14); G.box(iron, *q, 42.88, 42.98, -.4, .08); repeat(iron, G, q[0] + .05, q[1] - .05, .14, lambda m, Q, s: Q.box(m, -.03, .03, 43.1, 43.26, 0, .06)); B(dark, 15.7, 15.9, *q, 39.7, 43.3); G.box(pane, q[0] + .15, q[1] - .15, 39.95, 42.9, -.2, -.12)
        for u in mull: G.box(grey, u - .11, u + .11, 39.9, 42.92, -.3, .06); [G.box(iron, u + x - .012, u + x + .012, 40.1, 42.75, .03, .085) for x in (-.06, 0, .06)]; G.box(iron, u - .15, u + .15, 42.9, 43.34, -.2, .12)
        for a, b in ((mull[2], mull[3]), (mull[4], mull[5])): c = (a + b) / 2; G.box(grey, c - .07, c + .07, 39.95, 42.9, -.3, .03); G.box(iron, *so(a, b), 41.72, 41.82, -.2, .02); G.box(iron, *so(a, b), 40.78, 40.82, -.2, 0); [G.box(iron, c + x - .01, c + x + .01, 39.95, 42.9, -.15, -.09) for x in (-.31, .31)]
        for c in bays:
            bar = lambda pts, w=.05: G.relief(iron, LineString(pts).buffer(w / 2, cap_style='flat', join_style='mitre').simplify(.002), -.02, -.16); half_ = lambda u, z, r, n=11: [(u + r * math.cos(t), z + r * math.sin(t)) for t in np.radians(np.linspace(0, 180, n))]
            bar([(c + 1.02, 39.95)] + half_(c, 41.82, 1.02, 15) + [(c - 1.02, 39.95)], .07); bar([(c + .69, 39.95), (c + .69, 41.2)], .04); bar([(c - .69, 39.95), (c - .69, 41.2)], .04); G.box(iron, c - .02, c + .02, 39.95, 41.25, -.16, -.02); G.box(iron, c - .02, c + .02, 42.5, 42.9, -.16, -.03)
            for s in pair: bar(half_(c + s * .345, 41.2, .345, 9), .045)
            ring(iron, G, [(c + .4 * math.cos(t), 42.05 + .4 * math.sin(t)) for t in np.arange(16) * math.pi / 8], [(c + .46 * math.cos(t), 42.05 + .46 * math.sin(t)) for t in np.arange(16) * math.pi / 8], -.01, -.16); [G.box(iron, *so(c + s * .7, c + s * 1.13), z - .015, z + .015, -.16, -.04) for s in pair for z in (40.78, 41.8)]; G.box(iron, c - .69, c + .69, 40.765, 40.795, -.16, -.04)
            hood = lambda r, h: [(c + r * math.cos(t), 43.42 + h * math.sin(t)) for t in np.radians(np.linspace(4, 176, 15))]; G.relief(grey, Polygon(hood(1.3, .84)), -.02, -.5); ring(iron, G, hood(1.2, .74), hood(1.34, .87), .06, -.5); ring(iron, G, hood(1.34, .87), hood(1.42, .94), .15, -.5); blob(gilt, G, (c, 43.78, .0), (.11, .15, .07), 10, 5)
            for s in pair: stem(iron, G, [(c + s * (.42 + x), 43.68 + y) for x, y in curl(0, 0, .15, 200 if s > 0 else -20, s, 9)], [.06, .03], -.02, .04); [leaf(iron, G, (c + s * .55, 43.6), (c + s * x, z), .1, -.02, .04) for x, z in ((.85, 43.72), (.95, 43.56), (.7, 43.92))]
            # the balustrade before each bay
        ped = [e * s for s in (DOME + .1, 9.25, 12.65, INB - .1)]; X.box(wall, *q, 38.3, 38.95, -.6, .1); X.box(trim, *q, 39.58, 39.74, -.5, .16)
        for u in ped: X.box(wall, u - .36, u + .36, 38.9, 39.6, -.5, .12); X.box(shade, u - .22, u + .22, 39.08, 39.48, .1, .135)
        for a, b in zip(sorted(ped), sorted(ped)[1:]): repeat(trim, X, a + .4, b - .4, .225, lambda m, Q, s: baluster(m, Q, 0, -.08, 38.94, 39.6, .07))
        X.box(dark, *q, 38.9, 39.6, -.55, -.45)
        # above: the wall at the back, its swags and cornice, a balustrade with urns, the slate roof with three louvred windows, and the cresting
        V = X.moved(d=15.7 - FRONT); V.box(wall, *q, 43.4, 45.0, -.3, 0)
        for c in [e * s for s in (9.25, 12.65)]: V.box(trim, c - .62, c + .62, 43.5, 44.5, -.1, .07); V.box(glass, c - .45, c + .45, 43.5, 44.3, -.1, .09); V.box(trim, c - .75, c + .75, 44.5, 44.58, -.1, .18); V.relief(trim, Polygon([(c - .78, 44.58)] + [(c + .78 * math.cos(t), 44.58 + .28 * math.sin(t)) for t in np.radians(np.linspace(168, 12, 7))] + [(c + .78, 44.58)]), .13, -.1); palm(carve, V, c, 44.6, .3, .13, 80)
        entab(V, *q, -.6, 0, -.55); pd = [e * s for s in (DOME + .25, 9.25, 12.65, INB - .25)]; rail(V, sorted(pd), 46.42, 47.5, .05); [urn(V, u, -.2, 47.62, .66) for u in pd[1:3]]
        y0, y1 = 15.1, 13.6; hull(p('#6d7079', DARK), [(y1 - 1, q[0], 46.2), (y0, q[0], 46.2), (y0, q[1], 46.2), (y1 - 1, q[1], 46.2), (y1 - 1, q[0], 49.9), (y1, q[0], 49.9), (y1, q[1], 49.9), (y1 - 1, q[1], 49.9)]); K = X.moved(d=y1 - FRONT); K.box(iron, *q, 49.86, 50.0, -.3, .1)
        def crest(m, Q, s): Q.box(m, -s / 2, s / 2, 50.0, 50.05, -.13, -.08); Q.relief(m, Polygon([(-s * .48, 50.04), (-s * .36, 50.04), (-s * .2, 50.16), (-.02, 50.2), (-.02, 50.04), (.02, 50.04), (.02, 50.2), (s * .2, 50.16), (s * .36, 50.04), (s * .48, 50.04), (s * .26, 50.21), (.03, 50.26), (.05, 50.34), (0, 50.44), (-.05, 50.34), (-.03, 50.26), (-s * .26, 50.21)]), -.09, -.12)
        repeat(iron, K, *q, .4, crest)
        for c in bays: _dormer(X.moved(u=c, d=14.75 - FRONT), 48.35, .56, lead, louvre)
    # ================================================================ the domes: swelling sides of slate, leaden hips with studs, round windows, a flaring cornice, and a crown of iron
    for k, (c, cb) in enumerate(((-.1, DB), (-19.9, SB), (19.9, SB))):
        big = k == 0; prof = [(z, a if big else b) for z, a, b in SWELL if (a if big else b)]; slate = hang(p, ROW + 2 + len(SHELLS) + k); M = F.wall(cb, MID + c, 'E'); sq = lambda r, z: [M.P(r * x, z, r * y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        loft(slate, [sq(r, z) for z, r in prof]); zt, rt = prof[-1]; B(tin, cb - prof[0][1] - .1, cb + prof[0][1] + .1, c - prof[0][1] - .1, c + prof[0][1] + .1, 46.9, 47.62); k_ = 1. if big else .62
        for x in pair:
            for y in pair:
                hip = [(x * r, z, y * r) for z, r in prof]; limb(lead, M, hip, [.11 * (1.2 if big else 1)] * len(hip), 6); dense = [tuple(np.array(a) * (1 - t) + np.array(b) * t) for a, b in zip(hip, hip[1:]) for t in (0, .5)]; [blob(iron, M, (a * 1.012, z + .04, d * 1.012), (.06, .06, .06), 4, 3) for a, z, d in dense[1:]]
        loft(lead, [sq(r, z) for r, z in ((rt + .12, zt - .06), (rt + .12, zt + .08), (rt + .02, zt + .14), (rt + .06, zt + .4 * k_ + .1), (rt + .3 * k_ + .05, zt + .85 * k_), (rt + .62 * k_, zt + 1.12 * k_), (rt + .7 * k_, zt + 1.15 * k_), (rt + .7 * k_, zt + 1.33 * k_), (rt + .3, zt + 1.36 * k_))]); zr = zt + 1.36 * k_; r = rt - (.25 if big else .28); hr = .88 if big else .95
        for t in range(4):          # the railing of scrolls, higher in the middle
            Y = M.moved(turn=90 * t).moved(d=r); [Y.box(iron, -r, r, z - .02, z + .02, -.02, .02) for z in (zr + .06, zr + hr)]; n = 8 if big else 5; w = 2 * r / n
            for i in range(n):
                u = -r + w * (i + .5); Y.box(iron, u - w / 2 - .012, u - w / 2 + .012, zr, zr + hr, -.012, .012)
                for s in pair: stem(iron, Y, [(u + s * x, zr + hr * (.5 + y)) for x, y in ((w * .08, -.26), (w * .36, -.34), (w * .2, .0), (w * .36, .34), (w * .1, .24))], [.032, .02], -.01, .02)
                stem(iron, Y, [(u, zr + .08), (u, zr + hr - .02)], [.03, .03], -.01, .02)
            stem(iron, Y, [(-r * .42, zr + hr), (-r * .36, zr + hr + .2), (0, zr + hr + .42), (r * .36, zr + hr + .2), (r * .42, zr + hr)], [.045, .045], -.01, .025); [stem(iron, Y, [(s * (r * .17 + x), zr + hr + .17 + y) for x, y in curl(0, 0, .1, 180, 1., 7)], [.03, .02], -.01, .02) for s in pair]; stem(iron, Y, [(0, zr + hr + .4), (0, zr + hr + .72)], [.07, .02], -.01, .03)
        top = zr + (4.5 if big else 3.1); zs = zr + (1.65 if big else 1.75)
        for x in pair:          # four ribs that rise from the corners and bend in to the middle, with curls along their backs
            for y in pair:
                pts = [(x * r, zr, y * r), (x * r, zr + hr, y * r)] + [(x * r * math.cos(t), zs + (top - zs) * math.sin(t) ** .9, y * r * math.cos(t)) for t in np.radians((0, 18, 36, 54, 70, 82))] + [(x * .05, top, y * .05)]; limb(iron, M, pts, [.05, .05] + [.045] * (len(pts) - 2), 5); inner = [(a * .86, z - .17, d * .86) for a, z, d in pts[2:]]; limb(iron, M, inner, [.025] * len(inner), 4)
                for (a, z, d), (a1, z1, d1) in zip(pts[2:], pts[3:]): [blob(iron, M, (a + (a1 - a) * t + x * .07, z + (z1 - z) * t + .09, d + (d1 - d) * t + y * .07), (.05, .07, .05), 4, 3) for t in (.0, .5)]; limb(iron, M, [(a, z, d), (a * .86, z - .17, d * .86)], [.018, .018], 4)
        circle = lambda q, z: [M.P(q * math.cos(t), z, q * math.sin(t)) for t in np.arange(10) * math.pi / 5]
        if big: loft(iron, [circle(.1, top - .2), circle(.14, top), circle(.3, top + .28), circle(.26, top + .34), circle(.1, top + .3)]); [limb(iron, M, [(.27 * math.cos(t), top + .3, .27 * math.sin(t)), (.33 * math.cos(t), top + .6, .33 * math.sin(t))], [.06, .02], 5) for t in np.arange(8) * math.pi / 4]; limb(p('#e4ddcf'), M, [(0, zr, 0), (0, top + 1, 0), (0, 65.5, 0)], [.1, .09, .055], 8); blob(iron, M, (0, 65.56, 0), (.11, .09, .11), 8, 4)
        else: loft(iron, [circle(q, top + z) for q, z in ((.06, -.1), (.13, .05), (.05, .2), (.1, .34), (.03, .5), (.025, 1.45))]); limb(iron, M, [(-.3, top + .95, 0), (.3, top + .95, 0)], [.03, .03], 5); limb(iron, M, [(0, top + .95, -.3), (0, top + .95, .3)], [.03, .03], 5); M.relief(iron, Polygon([(.02, top + 1.12), (.34, top + 1.1), (.28, top + 1.2), (.34, top + 1.3), (.02, top + 1.28)]), .02, -.02)
        edge = lambda z: np.interp(z, [q[0] for q in prof], [q[1] for q in prof])
        for t in (0, 1, 3):
            Y = M.moved(turn=90 * t)
            for u, z in (((-2.72, 50.05), (2.72, 50.05), (.15, 52.0)) if big else ((0, 50.0),)): _dormer(Y.moved(u=u, d=edge(z - .75) - .12), z, .52 if big else .46, lead, louvre, t == 0)
    _awning(F, X, p, copper, iron, lead, bulb, pair, so)
    _street(F, X, p, wall, trim, granite, wood, glass, dark, pair, so)
    return rooted(p.models('Princess Theatre'), 32.02, 30.0)


def baluster(m, X, u, d, z0, z1, r, n=4): h = z1 - z0; loft(m, [[X.P(u + r * k * math.cos(t), z0 + h * q, d + r * k * math.sin(t)) for t in (np.arange(n) + .5) * 2 * math.pi / n] for k, q in ((1.15, 0), (.8, .12), (1.45, .36), (.7, .8), (1.15, 1))])


def palm(m, X, u, z, r, d, spread=62, n=5):
    """A fan of leaves about one foot, the middle one longest, over a small boss: what fills the heads of the windows and the corners of the arches."""
    for i, t in enumerate(np.radians(np.linspace(-spread, spread, n))): k = r * (1 - .32 * abs(i - (n - 1) / 2) / ((n - 1) / 2)); leaf(m, X, (u + .06 * r * math.sin(t), z + .05 * r), (u + k * math.sin(t), z + k * math.cos(t)), r * .3, d, r * .16)
    berry(m, X, u, z + .06 * r, r * .14, d + .01, r * .2, 5)


def _dormer(Y, z, r, lead, louvre, full=True):
    """A round louvred window standing out of a roof, in a ring of moulded lead, with scrolls at its feet and a palmette on its head."""
    c = lambda q, n=14: [(q * math.cos(t), z + q * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]; Y.relief(louvre, Polygon(c(r + .05, 14)), .06, -.9); [Y.box(louvre, -math.sqrt(max(r * r - y * y, .01)), math.sqrt(max(r * r - y * y, .01)), z + y - .02, z + y + .03, .04, .11) for y in np.arange(-r + .14, r, .2)]
    ring(lead, Y, c(r), c(r + .13), .16, -.7); ring(lead, Y, c(r + .13), c(r + .24), .24, -.7); Y.box(lead, -r - .42, r + .42, z - r - .38, z - r - .22, -.9, .28)
    for e in (-1, 1) if full else (): stem(lead, Y, [(e * (r + .16 + x), z - r + .02 + y) for x, y in curl(0, 0, .17, 90, -e * .9, 5)], [.1, .06], .05, .07); Y.relief(lead, Polygon([(e * (r * .5), z - r - .24), (e * (r + .36), z - r - .24), (e * (r + .3), z - r + .1), (e * (r + .18), z - r + .5), (e * (r * .75), z - r + .25)]), .06, -.9)
    [leaf(lead, Y, (0, z + r + .2), (.24 * math.sin(t), z + r + .22 + .26 * math.cos(t)), .09, .12, .05) for t in np.radians((-60, -30, 0, 30, 60))]


def _fame(m, X):
    """The gilded figure on the pediment, 2.4 m to her crown: a winged girl in long thin drapery, her weight on the left foot, lifting a trumpet to her lips with her right hand, the other arm at her side."""
    L = lambda *a, **k: limb(m, X, *a, **k); B = lambda *a, **k: blob(m, X, *a, **k); n = 16
    folds = lambda j, d: 1 + d * (1 if j % 2 else -1)
    loft(m, [[X.P(cx + a * folds(j, f) * math.cos(t), w, cd + b * folds(j, f) * math.sin(t)) for j, t in enumerate(np.arange(n) * 2 * math.pi / n)] for w, a, b, cx, cd, f in ((0, .36, .3, 0, 0, .1), (.08, .33, .28, 0, 0, .1), (.5, .25, .23, .02, .02, .09), (.9, .25, .22, .04, .03, .07), (1.15, .27, .21, .04, .02, .05), (1.32, .2, .16, .02, .01, .03), (1.5, .21, .18, .0, .03, .02), (1.66, .22, .15, -.01, .0, .0), (1.78, .12, .1, -.01, -.01, .0), (1.84, .065, .065, -.01, 0, 0))])
    L([(-.01, 1.8, 0), (-.02, 1.94, .01)], [.06, .055], 8); B((-.03, 2.05, .03), (.1, .135, .115), 12, 6); B((-.02, 2.08, -.06), (.125, .13, .11), 10, 5); B((.0, 2.06, -.18), (.07, .07, .07), 8, 4); [B((-.03 + .1 * math.cos(t), 2.17, .0 + .11 * math.sin(t)), (.035, .035, .035), 5, 3) for t in np.arange(8) * math.pi / 4]; B((-.03, 2.04, .15), (.017, .03, .02), 5, 3)
    for e in (-1, 1): B((e * .085, 1.55, .15), (.075, .075, .06), 8, 4)
    L([(-.2, 1.68, 0), (-.36, 1.82, .1), (-.38, 1.95, .14), (-.24, 2.05, .25)], [.065, .055, .045, .035], 8); B((-.2, 2.06, .27), (.04, .035, .035), 6, 3); L([(-.03, 1.99, .16), (-.2, 2.06, .28), (-.5, 2.2, .5), (-.56, 2.23, .55), (-.62, 2.26, .6)], [.014, .016, .024, .05, .1], 8)          # the arm, and the trumpet held out
    L([(.2, 1.68, 0), (.3, 1.48, -.02), (.33, 1.25, .03), (.3, 1.06, .1)], [.065, .055, .045, .035], 8); B((.29, 1.0, .12), (.035, .05, .035), 6, 3)
    L([(-.24, 1.25, .1), (-.3, .9, .14), (-.33, .5, .12), (-.38, .12, .1)], [.05, .07, .08, .04], 7); L([(-.2, 1.3, .15), (.05, 1.12, .24), (.25, 1.1, .16)], [.04, .05, .04], 7); L([(.1, 1.1, .17), (.12, .62, .22), (.1, .12, .28)], [.1, .085, .05], 8)          # the fall of the cloth, its roll at the hips, and the knee pressing through it
    for e in (-1, 1):          # wings, each a shoulder and three ranks of feathers on their own slant
        Y = X.moved(u=e * .12, w=1.55, d=-.14, turn=e * 24)
        for i, (x0, z0, x1, z1, w) in enumerate([(.05, .1 + .03 * j, .5 + .07 * j, .42 + .13 * j, .12) for j in range(6)] + [(.05, .0 + .02 * j, .42 + .03 * j, .12 + .1 * j, .12) for j in range(4)] + [(.04, .08 + .03 * j, .3 + .04 * j, .32 + .11 * j, .13) for j in range(4)]): q = lambda t, s: (e * (x0 + (x1 - x0) * t - s * (z1 - z0) * .5), z0 + (z1 - z0) * t + s * (x1 - x0) * .5); k = w / math.hypot(x1 - x0, z1 - z0); Y.relief(m, Polygon([q(0, -k * .5), q(.7, -k), q(1, 0), q(.75, k), q(0, k * .6)]), .02 + .012 * (i % 3) - .03 * (i // 6), -.035 - .03 * (i // 6))
        L([(e * .1, 1.5, -.12), (e * .2, 1.75, -.2), (e * .42, 2.05, -.32), (e * .62, 2.42, -.42)], [.06, .065, .05, .02], 7)


def _lion(m, X, e):
    """A gilded lion lying along the front with its head toward the building's end (e), its forepaws out before it."""
    L = lambda pts, r, n=8: limb(m, X, [(e * u, w, d) for u, w, d in pts], r, n); B = lambda c, r, n=9, k=5: blob(m, X, (e * c[0], c[1], c[2]), r, n, k)
    X.box(m, *sorted((-e * 1.05, e * 1.05)), 0, .06, -.36, .36); L([(-.85, .3, 0), (-.45, .34, 0), (.0, .36, 0), (.35, .44, 0), (.55, .55, 0)], [.2, (.25, .25), (.24, .24), .27, .2], 12)
    for s in (-1, 1): B((-.62, .24, s * .2), (.3, .22, .13)); L([(-.5, .12, s * .28), (-.15, .1, s * .32)], [.08, .06]); L([(.35, .3, s * .2), (.5, .14, s * .22), (.95, .11, s * .2)], [.11, .08, .07]); B((1.0, .11, s * .2), (.1, .055, .075), 8, 4)
    B((.62, .72, 0), (.19, .19, .17), 12, 6); B((.8, .66, 0), (.12, .09, .1), 9, 4); B((.9, .7, 0), (.04, .035, .05), 6, 3); B((.8, .585, 0), (.1, .03, .08), 8, 3); [B((.72, .8, s * .09), (.04, .03, .035), 6, 3) for s in (-1, 1)]; [B((.56, .88, s * .14), (.04, .06, .035), 6, 3) for s in (-1, 1)]
    for i in range(5):
        for t in np.radians(np.linspace(0, 360, 9)[:-1]): r = (.2, .25, .28, .27, .22)[i]; B((.56 - .09 * i, .68 - .035 * i + r * math.cos(t) * 1.05, r * math.sin(t)), (.085, .1, .075), 6, 3)
    L([(-.95, .25, .05), (-1.0, .12, .25), (-.75, .1, .42), (-.45, .11, .42)], [.05, .045, .04, .035]); B((-.38, .12, .42), (.09, .055, .055), 7, 4)


def _awning(F, X, p, copper, iron, lead, bulb, pair, so):
    """The copper awning: level at either side, bowed over the middle, its edge a deep moulded band with a fringe of glass drops between copper straps and a bulb behind each; globes on posts, and chains to the wall."""
    H, E, TOP = 5.95, 3.95, 37.02; rise = lambda s: TOP + 1.2 * max(0., 1 - (s / H) ** 2) ** .9 if abs(s) < H else TOP; white, drop, dull = p('#d9d2bf'), p('#dfe6da'), p('#70492f'); roofing = p('#8fa0a0', DARK)
    runs = [[-24.3, -H], list(np.linspace(-H, H, 25)), [H, 24.0]]
    for us in runs:
        for a, b in zip(us, us[1:]):
            za, zb = rise(a), rise(b); q = lambda z0, z1: [(a, za + z0), (b, zb + z0), (b, zb + z1), (a, za + z1)]; k = len(us) > 2
            X.relief(copper, Polygon(q(-.34, 0)), E, E - .12); X.relief(copper, Polygon(q(-.04, .05)), E + .1, E - .2); X.relief(copper, Polygon(q(-.38, -.31)), E + .07, E - .15); X.relief(dull, Polygon(q(-.2, -.17)), E + .03, E - .05); X.relief(white, Polygon(q(-.36, -.3)), E - .12, .0); X.relief(roofing, Polygon(q(-.07, -.02)), E - .18, .0)
    n = round(48.2 / .29)
    for i in range(n):
        u = -24.2 + 48.1 * (i + .5) / n; z = rise(u) - .36; X.box(copper, u - .036, u + .036, z - .26, z + .02, E - .05, E + .03); v = u + 48.1 / n / 2; z = rise(v) - .36; X.relief(drop, Polygon([(v - .09, z), (v + .09, z), (v + .06, z - .28), (v - .06, z - .28)]), E - .0, E - .025)
        if i % 2 == 0: blob(bulb, X, (v, z - .1, E - .12), (.05, .06, .05), 5, 3)
    for s in (5.95, 10.1, 14.15, 18.24, 22.26, 2.03):
        for e in pair:
            z = rise(e * s); X.box(copper, e * s - .07, e * s + .07, z - .7, z + .32, E - .02, E + .17); X.box(copper, e * s - .1, e * s + .1, z + .3, z + .36, E - .05, E + .2); limb(copper, X, [(e * s, z + .36, E + .07), (e * s, z + .48, E + .07)], [.05, .04], 6); blob(p('#fff1cf', LIT), X, (e * s, z + .6, E + .07), (.12, .12, .12), 10, 6)
            w = e * (s + .1); a, b = (w, 39.15, .12), (w - e * .5, z + .05, E - .9); m = 6
            for i in range(m): t0, t1 = i / m, (i + 1) / m; q0, q1 = [tuple(np.array(a) * (1 - t) + np.array(b) * t) for t in (t0, t1)]; c = tuple((np.array(q0) + np.array(q1)) / 2); limb(iron, X, [q0, (c[0] + .05, c[1] + .03, c[2]), q1], [.016] * 3, 4); limb(iron, X, [q0, (c[0] - .05, c[1] - .03, c[2]), q1], [.016] * 3, 4)


def _street(F, X, p, wall, trim, granite, wood, glass, dark, pair, so):
    """The street floor under the awning, piers of cream on black granite, show windows with lights over them, and doors of varnished timber, two in arches by the middle; and the plain band above it."""
    S = STREET; X.box(wall, -SIDE, SIDE, 36.95, 38.35, -.7, 0); moulding(trim, X, -SIDE, SIDE, 38.25, 38.52, .22); X.box(trim, -SIDE, SIDE, 37.62, 37.68, -.1, .04); X.box(dark, -SIDE + .1, SIDE - .1, S - .5, 37.0, -1.0, -.8); X.box(wall, -SIDE, SIDE, 36.55, 37.0, -.6, .02); white = p('#d9d3c6')
    piers = [1.96, 5.35] + [5.35 + 3.53 * i for i in (1, 2, 3)] + [19.6, 23.7]; us = sorted([-s for s in piers] + piers); hw = .28
    for u in us: X.box(wall, u - hw, u + hw, 35.0, 36.6, -.8, .0); X.box(granite, u - hw - .03, u + hw + .03, S - .6, 34.86, -.8, .05); X.box(p('#57564f'), u - hw - .04, u + hw + .04, 34.84, 35.0, -.8, .065); X.box(trim, u - hw - .04, u + hw + .04, 36.42, 36.55, -.3, .05)
    for a, b in zip(us, us[1:]):
        a, b = a + hw, b - hw; c = (a + b) / 2; h = (b - a) / 2
        if 3 < abs(c) < 5:          # the doors in their arches
            q = head(c, h, S, 35.75, .95, 13); skin(wall, X, a, b, S, 36.95, [q], 0, -.5); ring(trim, X, q[1:-1], head(c, h + .12, S, 35.75, 1.07, 13)[1:-1], .05, -.1); X.relief(glass, Polygon(q), -.42, -.55); [X.relief(wood, LineString([(c + .25 * math.cos(t), 35.8 + .2 * math.sin(t)), (c + h * math.cos(t), 35.75 + .95 * math.sin(t))]).buffer(.03, cap_style='flat'), -.34, -.44) for t in np.radians((35, 72, 108, 145))]; X.box(wood, a, b, 35.55, 35.8, -.5, -.25)
        elif abs(c) < 1 or not (17.5 < abs(c) < 19 or abs(c) > 20.5 and abs(c) < 23):
            X.box(granite, a, b, S - .6, 33.5, -.6, -.08); X.box(glass, a, b, 33.5, 36.5, -.5, -.4); X.box(p('#9a7a45'), a, b, 33.5, 33.56, -.45, -.3); X.box(wood, a, b, 35.72, 35.8, -.48, -.32); n = max(2, round((b - a) / .7)); [X.box(wood, x - .02, x + .02, 35.75, 36.5, -.45, -.34) for x in np.linspace(a, b, n + 1)[1:-1]]; [X.box(wood, *sorted((x, x + s * .06)), 33.5, 36.5, -.48, -.3) for x, s in ((a, 1), (b, -1))]; continue
        else: X.box(glass, a, b, 35.8, 36.5, -.5, -.4); X.box(wood, a, b, 35.55, 35.8, -.5, -.25)
        X.box(white, a, b, S - .5, S + .12, -.6, -.05); n = 4 if h > 1.2 else 2; w = (b - a) / n
        for i in range(n): x = a + w * (i + .5); X.box(wood, x - w / 2 + .01, x + w / 2 - .01, S + .12, 35.56, -.5, -.36); X.box(glass, x - w / 2 + .12, x + w / 2 - .12, 33.85, 35.35, -.42, -.34); X.box(p('#d8b25a'), x - w / 2 + .12, x + w / 2 - .12, 34.2, 34.24, -.36, -.3)
    X.box(p('#8f8468'), -1.15, 1.15, 36.5, 36.95, -.05, .06); letters(p('#dcb65c'), lambda x: X.moved(u=x, w=36.62, d=.06), 'PRINCESS THEATRE', .125, -.02, .02, .2, .16)
