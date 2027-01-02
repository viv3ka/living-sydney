"""Four old buildings of Melbourne's Chinatown, on Little Bourke Street between Exhibition and Swanston Streets: hand-built as painted pieces (cities/painted.py),
their boards drawn by the app as pictures (pictures.py).

  Num Pon Soon Society, 200-202 (Knight and Kerr, 1861), the clan house of people from Nanhai, Panyu and Shunde: stuccoed brick on bluestone, four piers on worm-eaten pedestals
    below, an open gallery of Corinthian columns above, a frieze of running waves and one of cable, and a small pediment between scrolls with the name. The red board in
    the gallery reads, from the right, nan pan shun hui guan: the Nam Pon Shun society's house.
  Sum Kum Lee, 112-114 (George de Lacy Evans, 1888, for Lowe Kong Meng), a merchant's warehouse: a deep front of three storeys heaped with pediments, arches and paired
    pilasters about a balcony of little columns, which a shell and two scrolled brackets carry over the door.
  Chinese Mission Church, 196 (Crouch and Wilson, 1872): a gabled front of dark brick laced with buff and red, its arches striped, its corners toothed, lattices of buff brick
    between them; the blue board reads, downward, fu yin tang, gospel hall.
  Chinese Nationalist Party, 109 (the front by Walter Burley Griffin, 1921, on a warehouse of 1904): stepped heads of straight pieces, shelves like pyramids upside down, and below
    ribs and a screen of stars. The white board reads zhong guo guo min dang zhu yu duo li zhi bu: Chinese Nationalist Party, Victoria branch.

Sources
  City of Melbourne, 3D Point Cloud 2018, and 2023 building footprints (both CC BY 4.0), structures 806524, 815227, 801905 and 810762: plans, walls, parapets, the street.
  Photographs on Wikimedia Commons, squared up on each building's width and its surveyed height: "Num Pon Soon Melbourne", "Sum Kum Lee Melbourne", "Chinese Mission Church",
    "Chinese Nationalist Club Melbourne Chinatown" (about 1922) with "Chinatown Melbourne CBD May 23, 2025 202505231101 IMG 0790" for what is left of Griffin's front and its colours.
  Notes on the buildings by photographers and the Griffin Society (griffinsociety.org), and the heritage register as quoted by search, for architects and dates.

Measured: widths to about 5 cm, levels to about 0.2 m; the street floors are drawn a little low, by up to 0.6 m in their whole height, to meet the map's ground. Estimated: how far parts
stand out; the sides and backs, plain; the church's side windows, whose number is a guess. Left out: shop and restaurant signs, air conditioners, lanterns over the street; and from the
Nationalist Party's front what has gone since 1922, the pierced screens over the upper windows and the glass crystals on the roof. The plaque over its door is blank here: in
2025 a shop's banner hid whether its letters remain.
"""
import math, os
import numpy as np, shapely
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
from pictures import Canvas, Place, hang, soft
from cities.painted import Paint, DARK, GLASS, LIT, BRICK
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import sweep, stem, leaf, berry, curl, letters
from cities.sydney_landmarks import UP, wind_outward

ORIGIN, AXIS = (144.9677612, -37.8117847), 340.2         # the gates' frame (melbourne_chinatown_gates.py): +b along the street to the east, +a across it to the north
_F = Frame(*ORIGIN, AXIS); _at = lambda b, a: tuple((_F.O + _F.B * b + _F.A * a)[:2])
# each front: its middle along the street and the line of its wall, the street's level on the map, and metres of height to one of the squared photograph's (from the point cloud's parapet)
NPS, SKL, HALL, KMT = (-103.72, 3.68, 15.25, 1.19), (128.92, 5.5, 20.4, 1.19), (-91.41, 3.7, 15.4, 1.43), (130.99, -4.35, 20.7, .952)
ROW = 20
KMT_PLAQUE = 40                                          # the plaque of 1921, at the end of the city's list (melbourne_kmt_past.py)
PLACES = [Place('num pon soon', _at(NPS[0] - .03, NPS[1] + 1.3), NPS[2] + 6.58 * NPS[3], .01), Place('gospel hall', _at(HALL[0] - .08, HALL[1]), HALL[2] + 2.27 * HALL[3], .012), Place('kuo min tang', _at(KMT[0] + .2, KMT[1]), KMT[2] + 5.0, .004)]


def pictures():
    im = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_little_bourke.png'))); red, gold = '#b5242c', '#dfae55'
    a = Canvas(1.55, .6, 260, red, .2); a.labels(im[:939, :2325], -.775, .6, 1500, {10: gold}, {10: 1}); b = Canvas(.82, 1.72, 190, '#3c639a', .1); b.labels(im[:2268, 2335:3319], -.41, 1.72, 1210, {10: '#dfb56a'}, {10: 1})
    c = Canvas(3.6, .42, 200, '#ecebe6', .2); c.patch('#26305f', rect(-1.8, 0, 1.8, .42).difference(rect(-1.78, .02, 1.78, .4)), .4); c.labels(im[2278:2809, :4536], -1.8, .42, 1260, {4: '#26305f'}, {4: .5}, rect(-1.7, .035, 1.7, .385)); return {'num pon soon': a, 'gospel hall': b, 'kuo min tang': c}


# ---------------------------------------------------------------- parts
def arc(u, w, r, a0=0., a1=180., n=13, ry=None): return [(u + r * math.cos(t), w + (ry or r) * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n))]
def head(u, hw, z0, spring, rise, n=13): return [(u + hw, z0)] + arc(u, spring, hw, n=n, ry=rise) + [(u - hw, z0)]
def gothic(u, hw, z0, spring, rise, n=6):
    """A two-centred arch over an opening, from its right foot round to its left."""
    r = (hw * hw + rise * rise) / (2 * hw); t1 = math.asin(min(1, rise / r)); t = np.linspace(0, t1, n); right = [(u + hw - r + r * math.cos(a), spring + r * math.sin(a)) for a in t]; return [(u + hw, z0)] + right + [(2 * u - x, y) for x, y in right[::-1][1:]] + [(u - hw, z0)]


def skin(m, X, u0, u1, z0, z1, holes, d=0., back=-.9, top=None):
    """A wall with holes, each an outline: plain blocks in rows round the openings, and close about each arch only the two corners its curve leaves, so that no long thin triangle
    runs across the wall, which the bake's grid would tilt and the light would show as a crease. `top` is the wall's own outline where it is not square."""
    bx = [(min(x for x, _ in h), max(x for x, _ in h), min(y for _, y in h), max(y for _, y in h), h) for h in holes]; zs = sorted({z0, z1, *(min(max(z, z0), z1) for b in bx for z in b[2:4])}); shape = Polygon(top) if top else None
    def block(a, b, c, e):
        if b - a < .004 or e - c < .004: return
        if shape is None or shape.contains(rect(a, c, b, e).buffer(-.001)): X.box(m, a, b, c, e, back, d); return
        q = shape.intersection(rect(a, c, b, e)); [X.relief(m, shapely.transform(g, lambda v: v + .0006 * np.sin(v[:, ::-1] * 311)), d, back) for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > 1e-3]
    for c, e in zip(zs, zs[1:]):
        x = u0
        for a, b, *_ in sorted((b for b in bx if b[2] < e - .002 and b[3] > c + .002), key=lambda b: b[0]): block(x, a, c, e); x = max(x, b)
        block(x, u1, c, e)
    for a, b, c, e, h in bx:
        q = rect(a, c, b, e).difference(Polygon(h)); [X.relief(m, shapely.transform(g.simplify(.0005), lambda v: v + .0006 * np.sin(v[:, ::-1] * 311)), d, back) for g in getattr(q, 'geoms', [q]) if g.geom_type == 'Polygon' and g.area > 2e-4]


def sash(frame, glass, X, h, d, bars=(), t=.06):
    """A window in an opening whose outline is h: glass, a frame round it, and bars, each (u0, w0, u1, w1)."""
    q = Polygon(h); X.relief(glass, q, d - .05, d - .25); i = q.buffer(-t, join_style='mitre')
    for s in (-1, 1): X.relief(frame, q.difference(i).intersection(rect(*((q.centroid.x, -99, 99, 99) if s > 0 else (-99, -99, q.centroid.x, 99)))).simplify(.0005), d + .03, d - .1)
    for u0, w0, u1, w1 in bars: X.box(frame, u0, u1, w0, w1, d - .1, d + .02)


def ring(m, X, inner, outer, d1, d0, split=True):
    """What lies between two outlines, as a moulding or a band of arch, in halves."""
    g = Polygon(outer).difference(Polygon(inner)); c = Polygon(inner).centroid.x
    for a in ((-99, c), (c, 99)) if split else ((-99, 99),):
        for q in getattr(g.intersection(rect(a[0], -99, a[1], 99)), 'geoms', [g.intersection(rect(a[0], -99, a[1], 99))]):
            if q.geom_type == 'Polygon' and q.area > 1e-4: X.relief(m, q.simplify(.0005), d1, d0)


def column(F, X, m, u, d, r, z0, z1, flutes=0, leafy=False, n=12):
    """A column on its base: fluted, or plain with a slight swell, and under its block either a moulded cap or two rows of leaves with horns at the corners."""
    at = lambda k, z: [X.P(u + r * k * (1 - .1 * (flutes and j % 2)) * math.cos(t), z, d + r * k * (1 - .1 * (flutes and j % 2)) * math.sin(t)) for j, t in enumerate(np.arange(2 * flutes or n) * 2 * math.pi / (2 * flutes or n))]
    plain = lambda k, z: [X.P(u + r * k * math.cos(t), z, d + r * k * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]; cap = r * (2.3 if leafy else 1.0)
    X.box(m, u - r * 1.38, u + r * 1.38, z0, z0 + .3 * r, d - r * 1.38, d + r * 1.38); loft(m, [plain(k, z0 + h * r) for k, h in ((1.3, .28), (1.36, .42), (1.28, .58), (1.1, .66), (1.18, .8), (1.02, .95))]); loft(m, [at(1, z0 + .9 * r), at(1, z0 + (z1 - z0) * .35), at(.86, z1 - cap)])
    if leafy:
        loft(m, [plain(.84, z1 - cap - .02), plain(.95, z1 - cap * .8), plain(.9, z1 - cap * .5), plain(1.2, z1 - .16 * cap)]); X.box(m, u - r * 1.3, u + r * 1.3, z1 - .16 * cap, z1, d - r * 1.3, d + r * 1.3)
        for k in range(8):
            for z, out, w, t0 in ((z1 - cap, .9, .42, 0), (z1 - cap * .68, .93, .42, .39)): Y = X.moved(u=u, d=d).moved(turn=0); t = k * math.pi / 4 + t0; c, s = math.cos(t), math.sin(t); p = lambda a, b, h: X.P(u + r * (a * c - b * s), z + h * cap, d + r * (a * s + b * c)); v = np.array([p(out, -w, 0), p(out, w, 0), p(out + .12, w * .8, .24), p(out + .12, -w * .8, .24), p(out + .5, 0, .36), p(out + .2, 0, .1)]); m.add(v, wind_outward(v, np.array([(0, 1, 5), (1, 2, 5), (2, 4, 5), (4, 3, 5), (3, 0, 5), (0, 3, 1), (1, 3, 2), (2, 3, 4)])))
        for a in (-1, 1):
            for b in (-1, 1): loft(m, [[X.P(u + a * r * (1.02 + .22 * math.cos(t)), z1 - .34 * cap + .24 * r * math.sin(t), d + b * r * (1.02 + .22 * math.cos(t)) + e * .12 * r) for t in np.arange(8) * math.pi / 4] for e in (-1, 1)])
    else: loft(m, [plain(k, z1 - h * r) for k, h in ((.87, 1.0), (1.0, .86), (.9, .78), (.95, .55), (1.3, .3))]); X.box(m, u - r * 1.38, u + r * 1.38, z1 - .3 * r, z1, d - r * 1.38, d + r * 1.38)


def pediment(m, X, u, hw, z, h, d1, d0=-.3, t=.09):
    """A small gable: a field sunk behind raking mouldings, over its own cornice."""
    X.relief(m, Polygon([(u - hw, z), (u + hw, z), (u, z + h)]), d1 - .1, d0); X.box(m, u - hw - .05, u + hw + .05, z - t, z, d0, d1 + .05)
    for e in (-1, 1): q = [(u + e * (hw + .05), z), (u, z + h), (u, z + h + t * 1.15), (u + e * (hw + .1), z + t * .75), (u + e * (hw + .1), z)]; X.relief(m, Polygon(q), d1 + .05, d0)


CORNICE = [(-.3, 0), (.03, 0), (.05, .1), (.12, .14), (.14, .22), (.78, .3), (.86, .5), (.84, .62), (.95, .74), (1, .95), (1, 1), (-.3, 1)]


def moulding(m, X, u0, u1, z0, z1, out, d=0., returns=True):
    """A cornice from z0 to z1 along the wall, out at most `out`, turned back into the wall at its ends."""
    path = ([(u0, d - .25), (u0, d), (u1, d), (u1, d - .25)] if returns else [(u0, d), (u1, d)]); sweep(m, X, path, [(o * out if o > 0 else -.22, z0 + (z1 - z0) * k) for o, k in CORNICE])


def body(F, brick, roof, b0, b1, a0, a1, z0, z1, gable=None):
    """What stands behind a front: its walls, a flat roof with a low parapet, or a gable along +a whose ridge is at `gable`."""
    F.block(brick, (b0, b1, a0, a1), z0 - 1, z1)
    if gable:
        c = (b0 + b1) / 2; v = np.array([F.O + F.B * b + F.A * a + UP * z for a in (a0, a1) for b, z in ((b0 - .1, z1 - .02), (b1 + .1, z1 - .02), (c, gable))]); roof.add(v, wind_outward(v, np.array([(0, 1, 2), (3, 5, 4), (0, 3, 4), (0, 4, 1), (1, 4, 5), (1, 5, 2), (2, 5, 3), (2, 3, 0)])))
    else:
        F.block(roof, (b0 + .22, b1 - .22, a0 + .22, a1 - .22), z1 - .05, z1 + .03)
        for q in ((b0, b0 + .22, a0, a1), (b1 - .22, b1, a0, a1), (b0 + .22, b1 - .22, a1 - .22, a1)): F.block(brick, q, z1 - .05, z1 + .4)


def baluster(m, X, u, d, z0, z1, r=.055, n=7): h = z1 - z0; loft(m, [[X.P(u + r * k * math.cos(t), z0 + h * q, d + r * k * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n] for k, q in ((1.1, 0), (1.1, .07), (.6, .12), (.75, .2), (1.25, .36), (1.15, .46), (.6, .7), (.6, .8), (1.05, .86), (1.05, 1))])


def settle(models, drawn, stands):
    """The models with every level moved as `drawn` levels are to `stands`, and between them in proportion: a front read off a photograph, set on the street and under the eave it has."""
    out = []
    for e in models: v = np.array(e[2], 'f8'); z = v[:, 2]; v[:, 2] = np.where(z < drawn[0], z + stands[0] - drawn[0], np.where(z > drawn[-1], z + stands[-1] - drawn[-1], np.interp(z, drawn, stands))); out.append((*e[:2], v, *e[3:]))
    return out

def rooted(models, foot, to):
    """The models with every foot, which is whatever reaches down to `foot`, run on down to `to`: the ground falls away behind a front that stands on the street."""
    out = []
    for e in models: v = np.array(e[2], 'f8'); z = v[:, 2]; v[:, 2] = np.where(z <= foot, np.minimum(z, to), z); out.append((*e[:2], v, *e[3:]))
    return out


# ---------------------------------------------------------------- Num Pon Soon Society, 200-202
def num_pon_soon():
    b, a, g0, k = NPS; F = _F; p = Paint(seen=1.2); X = F.wall(b, a, 'S'); Z = lambda g: g0 + g * k; cream, pale, shade, stone = p('#cebc9c'), p('#d8c8a8'), p('#b3a07a'), p('#55565a'); timber, glass, lead, dark = p('#5f2a30'), p('#2c3238', GLASS), p('#8a8f93', DARK), p('#3a3431', DARK); H = 2.87
    body(F, p('#8d7568', BRICK), lead, b - H, b + H, a + 1.6, a + 16.0, g0, Z(8.35)); piers = (-2.45, -.95, .93, 2.45)
    # the street floor: four piers on carved pedestals, a door, a shop window, and a porch with its own arch
    for u in piers:
        X.box(stone, u - .31, u + .31, g0 - .8, Z(.27), -1.2, .1); X.box(cream, u - .27, u + .27, Z(.27), Z(.95), -1.0, .07); sweep(pale, X, [(u - .27, -.6), (u - .27, .07), (u + .27, .07), (u + .27, -.6)], [(-.05, Z(.27)), (.05, Z(.27)), (.05, Z(.32)), (.015, Z(.38)), (-.05, Z(.38))]); sweep(pale, X, [(u - .27, -.6), (u - .27, .07), (u + .27, .07), (u + .27, -.6)], [(-.05, Z(.9)), (.02, Z(.9)), (.05, Z(.94)), (.05, Z(1.0)), (-.05, Z(1.0))])
        X.box(shade, u - .17, u + .17, Z(.45), Z(.83), .05, .085)          # a panel worked like worm-eaten stone
        for i in range(5):
            for j in range(6): berry(pale, X, u - .136 + .068 * i, Z(.45) + .045 + .066 * j, .024, .08, .018, 5)
        X.box(cream, u - .2, u + .2, Z(.98), Z(3.42), -1.0, 0); sweep(pale, X, [(u - .2, -.6), (u - .2, 0), (u + .2, 0), (u + .2, -.6)], [(-.05, Z(3.38)), (.03, Z(3.38)), (.03, Z(3.43)), (.0, Z(3.44)), (.0, Z(3.55)), (.05, Z(3.6)), (.07, Z(3.68)), (-.05, Z(3.68))])
        for i in range(5): X.box(shade, u - .165 + .07 * i, u - .135 + .07 * i, Z(3.44), Z(3.54), -.02, .018)
    X.box(dark, -H, H, Z(.0), Z(3.7), -1.6, -1.25); X.box(cream, -H, -2.65, g0 - .5, Z(3.68), -1.0, -.03); X.box(cream, 2.65, H, g0 - .5, Z(3.68), -1.0, -.03)
    for u0, u1, rows, cols in ((-2.18, -1.22, (.27, 2.2, 2.35, 2.62, 3.1, 3.66), 3), (-.68, .66, (.27, .36, 2.28, 2.42, 3.05, 3.66), 4)):
        X.box(glass, u0, u1, Z(.3), Z(3.66), -.62, -.5); [X.box(timber, u0, u1, Z(r) - .035, Z(r) + .035, -.56, -.42) for r in rows]; [X.box(timber, u - .03, u + .03, Z(2.35 if 0 < i < cols else .27), Z(3.66), -.56, -.43) for i, u in enumerate(np.linspace(u0 + .03, u1 - .03, cols + 1))]
    X.box(stone, -.68, .66, g0 - .5, Z(.3), -.9, -.38); X.box(p('#7a3b2a'), -2.15, -1.25, Z(.27), Z(.5), -.55, -.44)
    porch = head(1.69, .36, Z(.3), Z(2.25), .36 * k, 11); skin(cream, X, 1.13, 2.25, g0, Z(3.68), [porch], -.85, -1.2); ring(pale, X, porch, head(1.69, .44, Z(1.95), Z(2.25), .45 * k, 11), -.8, -.95); X.box(timber, 1.33, 2.05, Z(.3), Z(2.2), -1.12, -1.02); X.box(timber, 1.33, 2.05, Z(2.15), Z(2.24), -1.1, -.95); X.box(glass, 1.4, 1.98, Z(2.24), Z(2.6), -1.1, -1.04)
    for s in (-1, 1): X.box(p('#713238'), *sorted((1.69 + s * .06, 1.69 + s * .31)), Z(1.05), Z(2.05), -1.03, -.99)
    [X.box(stone, 1.13, 2.25, g0 - .5, Z(.1 * i), -1.1, -.28 - .22 * i) for i in (1, 2, 3)]; X.box(p('#b5242c'), 1.16, 2.22, Z(2.78), Z(3.15), -.84, -.79)
    # the first entablature: a running wave along its frieze, dentils, a cornice
    X.box(cream, -H, H, Z(3.68), Z(4.5), -1.3, 0); X.box(pale, -H, H, Z(3.8), Z(3.84), -.1, .03)
    def wave(m, Y, s): h = .19 * k; stem(m, Y, [(-s * .5, Z(3.86)), (-s * .25, Z(3.87)), (-.02, Z(3.91)), (.06, Z(3.98)), (.035, Z(4.045)), (-.035, Z(4.045)), (-.05, Z(3.99)), (-.01, Z(3.975))], [.075, .03], 0, .022)
    repeat(shade, X, -H + .2, H - .2, .31, wave); repeat(pale, X, -H, H, .1, lambda m, Y, s: Y.box(m, -.03, .03, Z(4.11), Z(4.17), -.05, .05)); moulding(pale, X, -H - .02, H + .02, Z(4.18), Z(4.4), .3); X.box(cream, -H, H, Z(4.38), Z(4.68), -1.6, -.02)
    # the open gallery: pedestals, a balustrade, two fluted columns between two pilasters, and the front wall set back behind them
    for u in piers:
        X.box(cream, u - .25, u + .25, Z(4.66), Z(5.2), -.34, .05); X.box(shade, u - .16, u + .16, Z(4.76), Z(5.1), .03, .062); [berry(pale, X, u - .12 + .06 * i, Z(4.76) + .05 + .062 * j, .021, .058, .016, 5) for i in range(5) for j in range(6)]; X.box(pale, u - .28, u + .28, Z(5.18), Z(5.28), -.37, .08)
        if abs(u) < 2: column(F, X, pale, u, -.14, .155, Z(5.27), Z(7.74), 12, True)
        else:
            X.box(pale, u - .19, u + .19, Z(5.27), Z(7.45), -1.25, .0); X.box(pale, u - .22, u + .22, Z(5.27), Z(5.37), -1.2, .03); X.box(pale, u - .24, u + .24, Z(7.68), Z(7.74), -1.25, .05); X.box(pale, u - .17, u + .17, Z(7.44), Z(7.7), -1.25, -.02)
            for i in range(3): leaf(pale, X, (u - .13 + .13 * i, Z(7.44)), (u - .13 + .13 * i, Z(7.62)), .13, -.02, .06)
            for e in (-1, 1): stem(pale, X, [(u + e * (.13 + x), Z(7.62) + y) for x, y in curl(0, 0, .06, 200 if e > 0 else -20, .9 * e, 8)], [.035, .02], -.0, .04)
    for u0, u1 in zip(piers, piers[1:]): X.box(pale, u0 + .2, u1 - .2, Z(4.66), Z(4.74), -.24, -.0); X.box(pale, u0 + .2, u1 - .2, Z(5.12), Z(5.22), -.25, .02); repeat(pale, X, u0 + .27, u1 - .27, .155, lambda m, Y, s: baluster(m, Y, 0, -.12, Z(4.73), Z(5.13)))
    W = X.moved(d=-1.3); win = [[(c + .42, Z(5.0)), (c + .42, Z(6.42)), (c - .42, Z(6.42)), (c - .42, Z(5.0))] for c in (-1.65, 1.62)]; mid = [(.45, Z(5.7)), (.45, Z(6.45)), (-.45, Z(6.45)), (-.45, Z(5.7))]
    skin(cream, W, -H, H, Z(4.6), Z(7.75), win + [mid], 0, -.3); [sash(timber, glass, W, h, -.1, [(h[2][0], Z(5.72), h[0][0], Z(5.77)), ((h[0][0] + h[2][0]) / 2 - .02, Z(5.0), (h[0][0] + h[2][0]) / 2 + .02, Z(6.4))]) for h in win]
    for g, d1 in ((.1, .07), (.2, .04)): ring(pale, W, [(.45 + g - .1, Z(5.7) - g + .1), (.45 + g - .1, Z(6.45) + g - .1), (-.45 - g + .1, Z(6.45) + g - .1), (-.45 - g + .1, Z(5.7) - g + .1)], [(.45 + g, Z(5.7) - g), (.45 + g, Z(6.45) + g), (-.45 - g, Z(6.45) + g), (-.45 - g, Z(5.7) - g)], d1, -.05)
    W.box(glass, -.45, .45, Z(5.7), Z(6.45), -.2, -.12); c = Z(6.075); [stem(timber, W, [(.0, c), (.45 * math.cos(t), c + .44 * math.sin(t))], [.03, .03], -.12, .02) for t in np.arange(8) * math.pi / 4]; ring(timber, W, arc(0, c, .17, 0, 337.5, 16), arc(0, c, .205, 0, 337.5, 16), -.09, -.13); ring(timber, W, [(.4, Z(5.74)), (.4, Z(6.41)), (-.4, Z(6.41)), (-.4, Z(5.74))], [(.45, Z(5.7)), (.45, Z(6.45)), (-.45, Z(6.45)), (-.45, Z(5.7))], -.07, -.15)
    W.box(p('#8f1f26'), -.805, .745, Z(6.58), Z(6.58) + .6, .02, .07); W.box(hang(p, ROW), -.805, .745, Z(6.58), Z(6.58) + .6, .06, .08); [X.box(shade, *sorted((e * 2.68, e * H)), Z(4.66), Z(7.74), -1.3, -.05) for e in (-1, 1)]; X.box(pale, -H, H, Z(7.7), Z(7.76), -1.3, -.2)
    lantern = p('#2a2c2c', DARK); paper = p('#d9cfb4')
    for u in (-1.63, 1.6): X.box(lantern, u - .01, u + .01, Z(6.5), Z(7.7), -.66, -.64); [loft(m, [[X.P(u + r * math.cos(t), z, -.65 + r * math.sin(t)) for t in np.arange(6) * math.pi / 3] for r, z in q]) for m, q in ((lantern, ((.03, Z(6.55)), (.2, Z(6.43)), (.17, Z(6.4)))), (paper, ((.13, Z(6.4)), (.13, Z(6.08)))), (lantern, ((.17, Z(6.08)), (.12, Z(6.02)), (.03, Z(5.94)))))]; [X.box(lantern, u + .15 * math.cos(t) - .012, u + .15 * math.cos(t) + .012, Z(6.06), Z(6.42), -.65 + .15 * math.sin(t) - .012, -.65 + .15 * math.sin(t) + .012) for t in np.arange(6) * math.pi / 3]
    # the upper entablature: an architrave, a frieze of cable, dentils, brackets and cornice
    X.box(cream, -H, H, Z(7.74), Z(8.55), -1.5, 0); X.box(pale, -H, H, Z(7.87), Z(7.91), -.1, .03); repeat(shade, X, -H + .1, H - .1, .13, lambda m, Y, s: stem(m, Y, [(-.06, Z(7.94)), (-.02, Z(7.96)), (.02, Z(8.02)), (.06, Z(8.04))], [.03, .045, .03], 0, .03)); repeat(pale, X, -H, H, .1, lambda m, Y, s: Y.box(m, -.03, .03, Z(8.1), Z(8.16), -.05, .05))
    repeat(pale, X, -H + .05, H - .05, .26, lambda m, Y, s: Y.moved(turn=90).relief(m, Polygon([(-.25, Z(8.33)), (-.25, Z(8.26)), (-.2, Z(8.23)), (-.1, Z(8.24)), (-.06, Z(8.18)), (.05, Z(8.18)), (.05, Z(8.33))]), .055, -.055)); moulding(pale, X, -H - .02, H + .02, Z(8.3), Z(8.5), .34); X.box(cream, -H, H, Z(8.48), Z(8.6), -.5, .02)
    # the small pediment over all, between scrolls, with the society's name
    X.box(cream, -.78, .78, Z(8.58), Z(9.62), -.42, -.05); moulding(pale, X, -.8, .8, Z(9.5), Z(9.66), .14, -.05); pediment(pale, X, 0, .72, Z(9.68), .3 * k, .0, -.4, .08); X.box(shade, -.36, .36, Z(8.82), Z(9.06), -.1, -.025); X.box(pale, -.55, .55, Z(8.72), Z(8.79), -.1, .02); [X.box(pale, u - .07, u + .07, Z(8.6), Z(8.72), -.1, .0) for u in (-.38, .38)]
    letters(p('#8a3a30'), lambda x: X.moved(u=x, w=Z(8.9), d=-.02), 'NUMPONSOON', .095, -.02, .012, .14, .2, False)
    for u in (-.62, -.25, .25, .62): X.box(pale, u - .07, u + .07, Z(9.14), Z(9.5), -.1, .005); X.box(pale, u - .09, u + .09, Z(9.42), Z(9.5), -.1, .03); [X.box(shade, u - .045 + .035 * i, u - .025 + .035 * i, Z(9.16), Z(9.4), -.02, .018) for i in range(3)]
    for e in (-1, 1): X.relief(cream, Polygon([(e * u, Z(g)) for u, g in ((.77, 8.58), (1.14, 8.58), (1.15, 8.68), (1.08, 8.75), (.97, 8.77), (.88, 8.84), (.82, 8.95), (.8, 9.1), (.77, 9.12))]), -.06, -.4); stem(pale, X, [(e * x, y) for x, y in curl(1.07, Z(8.665), .085, 90, -1.3, 10)], [.03, .02], -.06, .035); X.box(cream, *sorted((e * 2.62, e * H)), Z(8.58), Z(8.68), -.5, .02)
    return settle(p.models('Num Pon Soon Society'), (NPS[2], NPS[2] + 3.5, 99), (15.0, NPS[2] + 3.5, 99))


# ---------------------------------------------------------------- Sum Kum Lee, 112-114
def sum_kum_lee():
    b, a, g0, k = SKL; F = _F; p = Paint(seen=1.2); X = F.wall(b, a, 'S'); Z = lambda g: g0 + g * k; cream, pale, shade, stone = p('#cec6b2'), p('#ddd3ba'), p('#a99d80'), p('#cbc1a6'); timber, glass, lead, dark = p('#6a2628'), p('#26313b', GLASS), p('#8a8f93', DARK), p('#3b322e', DARK); H = 3.9
    body(F, p('#8a6c60', BRICK), lead, b - H, b + H, a + 1.0, a + 11.5, g0, Z(12.6)); body(F, p('#8a6c60', BRICK), lead, b - H, b + H - .3, a + 11.5, a + 23.4, g0, Z(9.6)); F.block(p('#8a6c60', BRICK), (b - H, b - H + 4.9, a + 14, a + 17.8), Z(8.5), Z(15.4)); C, S_ = .05, 2.38          # the middle; how far out the side windows stand
    # the walls, with their openings: a wide arch at each floor either side of a doorway, a deep balcony and a window
    low = [head(C + e * S_, .68, Z(1.15), Z(3.6), .68 * k) for e in (-1, 1)]; door = head(C, .86, Z(.75), Z(3.75), .86 * k, 15); one = [head(C + e * S_, .6, Z(6.4), Z(7.85), .5 * k) for e in (-1, 1)]; two = [head(C + e * S_, .5, Z(10.05), Z(11.35), .5 * k) for e in (-1, 1)]; cave = head(C, .5, Z(6.7), Z(8.45), .5 * k); top = head(C, .56, Z(10.1), Z(11.5), .56 * k)
    skin(stone, X, -H, H, g0 - .8, Z(4.95), low + [door]); skin(cream, X, -H, H, Z(4.95), Z(9.5), one + [cave]); skin(cream, X, -H, H, Z(9.5), Z(13.0), two + [top]); X.box(dark, -H + .1, H - .1, g0, Z(12.9), -1.0, -.88)
    for h, c, hw, s0, r in [(h, C + e * S_, .68, 3.6, .68) for h, e in zip(low, (-1, 1))] + [(h, C + e * S_, .6, 7.85, .5) for h, e in zip(one, (-1, 1))] + [(h, C + e * S_, .5, 11.35, .5) for h, e in zip(two, (-1, 1))] + [(top, C, .56, 11.5, .56)]:
        z0 = h[0][1]; sash(timber, glass, X, h, -.35, [(c - hw, Z(s0) - .05, c + hw, Z(s0) + .05), (c - hw, (z0 + Z(s0)) / 2 - .03, c + hw, (z0 + Z(s0)) / 2 + .03)]); hd = lambda g: head(c, hw + g, Z(s0), Z(s0), (r + g / k) * k)
        ring(pale, X, hd(0), hd(.14), .05, -.1); ring(pale, X, hd(.14), hd(.22), .11, -.05); X.relief(pale, Polygon([(c - .09, Z(s0 + r) - .02), (c + .09, Z(s0 + r) - .02), (c + .14, Z(s0 + r) + .36), (c - .14, Z(s0 + r) + .36)]), .17, -.1); X.box(pale, c - .17, c + .17, Z(s0 + r) + .35, Z(s0 + r) + .42, -.1, .2)
    sash(timber, p('#3a2a22'), X, door, -.55, [(C - .86, Z(3.1), C + .86, Z(3.2))]); ring(pale, X, door, head(C, 1.02, Z(3.75), Z(3.75), 1.02 * k, 15), .06, -.1); ring(pale, X, head(C, 1.02, Z(3.75), Z(3.75), 1.02 * k, 15), head(C, 1.1, Z(3.75), Z(3.75), 1.1 * k, 15), .12, -.05); [berry(shade, X, x, y, .035, .055, .03, 5) for x, y in arc(C, Z(3.75), .94, 8, 172, 19, .94 * k)]
    fan = X.moved(d=-.52); [fan.relief(pale, Polygon([(C + .2 * math.cos(t - .1), Z(3.25) + .2 * math.sin(t - .1)), (C + .74 * math.cos(t - .11), Z(3.25) + .93 * math.sin(t - .11)), (C + .8 * math.cos(t), Z(3.25) + 1.0 * math.sin(t)), (C + .74 * math.cos(t + .11), Z(3.25) + .93 * math.sin(t + .11)), (C + .2 * math.cos(t + .1), Z(3.25) + .2 * math.sin(t + .1))]), .05, -.06) for t in np.radians(np.linspace(14, 166, 9))]
    [X.box(stone, C - .84, C + .84, g0 - .6, Z(.125 * i), -1.0, .36 - .2 * i) for i in range(1, 6)]
    # the street floor's piers under small pediments, and the cornice over them
    for u, hw, d in ((-3.4, .42, .16), (-1.18 + C, .33, .22), (1.18 + C, .33, .22), (3.4, .42, .16)):
        X.box(stone, u - hw, u + hw, g0 - .8, Z(.82), -.5, d + .06); X.box(stone, u - hw + .05, u + hw - .05, Z(.8), Z(3.3), -.5, d); sweep(pale, X, [(u - hw + .03, -.2), (u - hw + .03, d), (u + hw - .03, d), (u + hw - .03, -.2)], [(-.05, Z(3.28)), (.03, Z(3.28)), (.05, Z(3.34)), (.03, Z(3.4)), (.03, Z(3.55)), (.08, Z(3.62)), (.1, Z(3.72)), (-.05, Z(3.72))]); pediment(pale, X, u, hw + .03, Z(3.8), .26 * k, d + .06, -.3, .08)
    X.box(cream, -H, H, Z(4.95), Z(5.55), -.4, .04); moulding(pale, X, -H, H, Z(4.9), Z(5.02), .1); moulding(pale, X, -H - .02, H + .02, Z(5.52), Z(5.74), .26, .04)
    for u in (-3.42, 3.42): X.box(cream, u - .42, u + .42, Z(4.98), Z(5.5), -.2, .14); pediment(pale, X, u, .44, Z(5.78), .2 * k, .28, -.2, .07); [berry(pale, X, u + e * .22, Z(5.25), .07, .13, .05, 8) for e in (-1, 1)]; X.box(shade, u - .1, u + .1, Z(5.08), Z(5.42), .1, .17)
    # the balcony: two great scrolled brackets, a shell bowl between them, its floor, pairs of columns, and an arch over the gap
    for e in (-1, 1):
        u = C + e * 1.18; X.moved(u=u, turn=90).relief(pale, Polygon([(-.72, Z(5.78)), (-.72, Z(5.5)), (-.64, Z(5.36)), (-.5, Z(5.34)), (-.38, Z(5.42)), (-.34, Z(5.2)), (-.3, Z(4.9)), (-.2, Z(4.72)), (-.06, Z(4.68)), (.1, Z(4.7)), (.1, Z(5.78))]), .25, -.25)
        for s in (-1, 1): Y = X.moved(u=u + s * .25, turn=90 * s); stem(pale, Y, [(-s * (.55 + x), Z(5.52) + y) for x, y in curl(0, 0, .14, 90, -1.4, 11)], [.045, .025], .0, .03); stem(pale, Y, [(-s * (.15 + x), Z(4.92) + y) for x, y in curl(0, 0, .11, 90, 1.3, 11)], [.04, .025], .0, .03)
        for i in range(3): X.box(shade, u - .17 + .13 * i, u - .1 + .13 * i, Z(4.78), Z(5.3), .2, .335)
    for i in range(12):
        t0, t1 = math.pi * i / 12, math.pi * (i + 1) / 12; rows = []
        for r, g in ((.1, 4.98), (.38, 5.1), (.62, 5.3), (.76, 5.56), (.78, 5.72)): tm = (t0 + t1) / 2; rows.append([X.P(C, Z(g), 0), X.P(C + r * math.cos(t0), Z(g), r * .85 * math.sin(t0)), X.P(C + r * 1.06 * math.cos(tm), Z(g), r * .9 * math.sin(tm)), X.P(C + r * math.cos(t1), Z(g), r * .85 * math.sin(t1))])
        loft(pale, rows)
    D = .78; B = lambda m, u0, u1, z0, z1, d0, d1: X.box(m, C + u0, C + u1, z0, z1, d0, d1); moulding(pale, X.moved(d=D - .1), C - 1.52, C + 1.52, Z(5.76), Z(6.02), .2); B(cream, -1.52, 1.52, Z(5.76), Z(6.02), -.2, D - .1); B(cream, -1.42, 1.42, Z(6.0), Z(6.66), D - .32, D - .05); [B(cream, *sorted((e * 1.42, e * 1.16)), Z(6.0), Z(6.66), -.1, D - .3) for e in (-1, 1)]; B(pale, -1.47, 1.47, Z(6.6), Z(6.73), D - .36, D); [B(pale, *sorted((e * 1.47, e * 1.12)), Z(6.6), Z(6.73), -.1, D - .33) for e in (-1, 1)]; B(shade, -.9, .9, Z(6.14), Z(6.5), D - .07, D - .03); B(cream, -.94, -.9 + .2, Z(6.2), Z(6.44), D - .07, D + .0); B(cream, .7, .94, Z(6.2), Z(6.44), D - .07, D + .0)
    for e in (-1, 1):
        for u, d in ((1.26, D - .19), (.92, D - .19), (.56, D - .19), (1.26, .12)): column(F, X, pale, C + e * u, d, .105, Z(6.73), Z(8.02), 0, False, 10)
        q = sorted((C + e * 1.42, C + e * .44)); X.box(cream, *q, Z(8.02), Z(8.36), -.1, D - .06); moulding(pale, X.moved(d=D - .06), *q, Z(8.24), Z(8.4), .09); rose = X.moved(u=C + e * 1.02, w=Z(8.9), d=D - .08); berry(pale, rose, 0, 0, .09, .0, .09, 8); [leaf(pale, rose, (.07 * math.cos(t), .07 * math.sin(t)), (.2 * math.cos(t), .2 * math.sin(t)), .1, 0, .04) for t in np.arange(8) * math.pi / 4]
    span = head(C, .46, Z(8.38), Z(8.45), .5 * k, 13); skin(cream, X, C - 1.42, C + 1.42, Z(8.38), Z(9.44), [span], D - .08, -.1); ring(pale, X, span, head(C, .6, Z(8.45), Z(8.45), .66 * k, 13), D - .02, D - .2)
    X.box(cream, C - 1.42, C + 1.42, Z(9.42), Z(9.6), -.1, D - .04); repeat(pale, X, C - 1.4, C + 1.4, .17, lambda m, Y, s: Y.box(m, -.05, .05, Z(9.5), Z(9.62), D - .1, D + .05)); moulding(pale, X.moved(d=D - .05), C - 1.44, C + 1.44, Z(9.6), Z(9.84), .2); X.box(cream, C - 1.42, C + 1.42, Z(9.6), Z(9.84), -.1, D - .04)
    for e in (-1, 1): X.box(cream, *sorted((C + e * 1.44, C + e * .56)), Z(9.82), Z(10.34), D - .32, D - .04); pediment(pale, X, C + e * 1.0, .46, Z(10.4), .16 * k, D, D - .36, .07); X.box(pale, C + e * 1.0 - .16, C + e * 1.0 + .16, Z(9.95), Z(10.22), D - .06, D - .0); X.box(pale, *sorted((C + e * 1.44, C + e * 1.28)), Z(9.82), Z(10.38), -.1, D - .3)
    X.box(pale, C - .58, C + .58, Z(10.3), Z(10.4), D - .28, D - .08); X.box(pale, C - .58, C + .58, Z(9.82), Z(9.9), D - .28, D - .08); repeat(pale, X, C - .54, C + .54, .15, lambda m, Y, s: baluster(m, Y, 0, D - .18, Z(9.89), Z(10.31), .048))
    # the floors' strings, the sills, and the pilasters in pairs
    moulding(pale, X, -H, H, Z(9.28), Z(9.46), .13); X.box(pale, -H, H, Z(9.0), Z(9.06), -.1, .05); X.box(pale, -H, H, Z(6.26), Z(6.36), -.1, .12)
    for e in (-1, 1): X.box(pale, C + e * S_ - .78, C + e * S_ + .78, Z(9.9), Z(10.03), -.3, .18); [X.box(pale, C + e * S_ + x - .08, C + e * S_ + x + .08, Z(9.62), Z(9.9), -.1, .14) for x in (-.6, .6)]; X.box(shade, C + e * S_ - .22, C + e * S_ + .22, Z(9.62), Z(9.78), -.02, .03)
    for c, hw, z0, z1, d in [(e * 3.5, .36, 6.36, 7.75, .1) for e in (-1, 1)] + [(e * 1.52 + C, .2, 6.36, 7.75, .08) for e in (-1, 1)] + [(e * 3.42, .42, 10.03, 11.3, .1) for e in (-1, 1)] + [(C + e * x, .2, 10.03, 11.3, .12) for e in (-1, 1) for x in (.82, 1.3)] + [(C + e * 1.72, .13, 10.03, 11.3, .07) for e in (-1, 1)]:
        X.box(cream, c - hw, c + hw, Z(z0), Z(z1), -.2, d); sweep(pale, X, [(c - hw, -.1), (c - hw, d), (c + hw, d), (c + hw, -.1)], [(-.05, Z(z1 - .38)), (.02, Z(z1 - .38)), (.02, Z(z1 - .33)), (.005, Z(z1 - .32)), (.005, Z(z1 - .1)), (.07, Z(z1 - .02)), (.09, Z(z1 + .1)), (-.05, Z(z1 + .1))]); n = max(2, int(hw * 2 / .11)); [X.box(shade, c - hw + hw * 2 * (i + .5) / n - .018, c - hw + hw * 2 * (i + .5) / n + .018, Z(z1 - .3), Z(z1 - .12), d - .02, d + .025) for i in range(n)]
    for e in (-1, 1): pediment(pale, X, e * 3.42, .46, Z(11.5), .16 * k, .2, -.2, .07)
    # the crown: brackets under a deep cornice, a pediment over the middle, a parapet with a gable at either end, and a crest on scrolls
    X.box(pale, -H, H, Z(12.26), Z(12.34), -.1, .06); repeat(pale, X, -H, H, .2, lambda m, Y, s: Y.box(m, -.06, .06, Z(12.66), Z(12.8), -.1, .22)); moulding(pale, X, -H - .04, H + .04, Z(12.78), Z(13.06), .48)
    for e in (-1, 1):
        for u in (.88, 1.28): X.moved(u=C + e * u, turn=90).relief(pale, Polygon([(-.5, Z(12.8)), (-.5, Z(12.58)), (-.42, Z(12.48)), (-.3, Z(12.46)), (-.24, Z(12.2)), (-.14, Z(12.06)), (.05, Z(12.04)), (.05, Z(12.8))]), .13, -.13)
    moulding(pale, X.moved(d=.14), C - 1.6, C + 1.6, Z(12.8), Z(13.06), .5); pediment(pale, X, C, 1.72, Z(13.08), .78 * k, .5, -.2, .13); leaf(pale, X, (C, Z(13.2)), (C, Z(13.72)), .3, .38, .06); [leaf(pale, X, (C + e * .06, Z(13.25)), (C + e * .62, Z(13.22)), .16, .38, .05) for e in (-1, 1)]
    X.box(cream, -H, H, Z(13.0), Z(13.86), -.5, -.08); X.box(pale, -H, H, Z(13.84), Z(13.96), -.55, -.01)
    for e in (-1, 1): [X.box(shade, *sorted((e * (1.95 + .36 * i), e * (2.2 + .36 * i))), Z(13.2), Z(13.68), -.12, -.05) for i in range(3)]; X.box(cream, *sorted((e * 3.1, e * H)), Z(13.0), Z(13.96), -.5, .0); pediment(pale, X, e * 3.5, .46, Z(14.02), .24 * k, .06, -.5, .07)
    X.box(cream, C - .72, C + .72, Z(13.8), Z(14.55), -.5, -.06); moulding(pale, X.moved(d=-.06), C - .74, C + .74, Z(14.5), Z(14.64), .12); pediment(pale, X, C, .6, Z(14.66), .28 * k, .02, -.5, .07); X.box(shade, C - .5, C + .5, Z(14.02), Z(14.42), -.08, -.03)
    for e in (-1, 1): X.relief(cream, Polygon([(C + e * u, Z(g)) for u, g in ((.7, 13.9), (1.3, 13.9), (1.32, 13.99), (1.24, 14.05), (1.08, 14.06), (.92, 14.14), (.82, 14.28), (.7, 14.34))]), -.08, -.45); stem(pale, X, [(C + e * x, y) for x, y in curl(1.22, Z(13.98), .08, 90, -1.2, 9)], [.03, .02], -.08, .04)
    return settle(p.models('Sum Kum Lee'), (SKL[2], SKL[2] + 3.5, 99), (20.15, SKL[2] + 3.5, 99))


# ---------------------------------------------------------------- the Chinese Mission Church, 196
def gospel_hall():
    b, a, g0, k = HALL; F = _F; p = Paint(seen=1.2); X = F.wall(b, a, 'S'); Z = lambda g: g0 + g * k; wall, buff, red, blue = p('#5c4741', BRICK), p('#c3aa80', BRICK), p('#a0634e', BRICK), p('#4c4d52'); hood, coping = p('#4a4344', DARK), p('#a58f68', DARK); timber, glass, slate = p('#4f2a2c'), p('#333b41', GLASS), p('#5d6168', DARK); H, EAVE, TOP = 3.15, Z(5.95), Z(6.92)
    W = [gothic(c, .34, Z(s), Z(s + 1.15), .27 * k) for c, s in ((-1.85, 3.6), (0, 3.6), (1.87, 3.6), (-1.86, 1.35), (1.87, 1.35))]; door = gothic(0, .47, Z(0), Z(1.18), .42 * k); R, RY = .3, .2 * k; rose = [(x, y) for x, y in arc(0, Z(5.87), R, 0, 345, 24, R)]
    gable = [(-H, g0 - .8), (H, g0 - .8), (H, EAVE), (0, TOP), (-H, EAVE)]; skin(wall, X, -H, H, g0 - .8, TOP, W + [door, rose], 0, -.5, gable); X.box(p('#2c2625', DARK), -H + .1, H - .1, g0, EAVE, -.9, -.62); X.box(glass, -.3, .3, Z(5.87) - .3, Z(5.87) + .3, -.3, -.2); [X.box(hood, -.3, .3, Z(5.87) - .27 + .09 * i, Z(5.87) - .22 + .09 * i, -.22, -.1) for i in range(6)]
    side = p('#775749', BRICK); body(F, side, slate, b - H, b + H, a + .5, a + 17.9, g0, EAVE - .1, TOP - .12)
    for i in range(5): z0 = a + 2.3 + 3.1 * i; E = F.wall(b + H, z0, 'E'); q = gothic(0, .4, Z(3.55), Z(4.75), .3 * k); E.relief(glass, Polygon(q), .02, -.1); ring(red, E, q, gothic(0, .58, Z(3.55), Z(4.75), .42 * k), .04, -.1); ring(hood, E, gothic(0, .58, Z(4.7), Z(4.75), .42 * k), gothic(0, .66, Z(4.7), Z(4.75), .47 * k), .09, -.1); E.box(blue, -.55, .55, Z(3.5), Z(3.56), -.1, .09)
    def voussoirs(inner, outer, n):
        """An arch's bricks in red and buff by turns, in wedges between two outlines cut alike."""
        I, O = LineString(inner[1:-1]), LineString(outer[1:-1]); P = lambda l, t: l.interpolate(t, normalized=True).coords[0]
        for i in range(n): t0, t1 = i / n, (i + 1) / n; X.relief(buff if i % 2 else red, Polygon([P(I, t0), P(I, t1), P(O, t1), P(O, t0)]), .035, -.12)
    for h, (c, s) in zip(W, ((-1.85, 3.6), (0, 3.6), (1.87, 3.6), (-1.86, 1.35), (1.87, 1.35))):
        o = gothic(c, .54, Z(s), Z(s + 1.15), .41 * k); voussoirs(h, o, 15); ring(hood, X, gothic(c, .54, Z(s + 1.1), Z(s + 1.15), .41 * k), gothic(c, .63, Z(s + 1.1), Z(s + 1.15), .475 * k), .11, -.05); [berry(hood, X, c + e * .585, Z(s + 1.06), .06, .03, .08, 7) for e in (-1, 1)]; X.box(blue, c - .45, c + .45, Z(s) - .12, Z(s) + .02, -.3, .09); sash(timber, glass, X, h, -.28, [(c - .34, Z(s + .72) - .03, c + .34, Z(s + .72) + .03)], .05)
        for e in (-1, 1): X.box(red, *sorted((c + e * .34, c + e * .44)), Z(s), Z(s + 1.15), -.3, .03)
    voussoirs(door, gothic(0, .76, Z(0), Z(1.18), .6 * k), 21); ring(hood, X, gothic(0, .76, Z(1.1), Z(1.18), .6 * k), gothic(0, .88, Z(1.1), Z(1.18), .68 * k), .13, -.05); [berry(hood, X, e * .82, Z(1.07), .075, .03, .1, 7) for e in (-1, 1)]; X.relief(timber, Polygon(door), -.34, -.5); [X.box(hood, u - .008, u + .008, Z(0), Z(1.5), -.345, -.325) for u in np.linspace(-.35, .35, 6)]
    for e in (-1, 1): X.box(buff, *sorted((e * .47, e * .76)), g0 - .2, Z(1.18), -.3, .03)
    iron = p('#4a1f24', DARK); [X.box(iron, u - .012, u + .012, Z(.02), Z(.86) + .05 * (i % 2), .1, .124) for i, u in enumerate(np.linspace(-.62, .62, 15))]; [X.box(iron, -.64, .64, Z(g) - .02, Z(g) + .02, .095, .13) for g in (.1, .72)]
    ring_ = lambda r0, r1, m, t0, t1: X.relief(m, Polygon([(r0 * math.cos(t), Z(5.87) + r0 * math.sin(t)) for t in np.linspace(t0, t1, 3)] + [(r1 * math.cos(t), Z(5.87) + r1 * math.sin(t)) for t in np.linspace(t1, t0, 3)]), .035, -.12); [ring_(R, .57, buff if i % 2 else red, i * math.pi / 14, (i + 1) * math.pi / 14) for i in range(28)]
    # buff bricks: toothed corners, a corbelled string that drops at either side of the board, and lattices of crossing bands stepped as bricks are
    C_ = .0858
    for e in (-1, 1):
        n = int((EAVE - .1 - g0) / (4 * C_))
        for i in range(n): X.box(buff, *sorted((e * (H + .02), e * (H - (.5 if i % 2 else .3)))), g0 + .1 + 4 * C_ * i, g0 + .1 + 4 * C_ * (i + 1), -.3, .03)
    def lattice(c, g, w, h, nu, nz):
        for i in range(nz * 2):
            z0 = Z(g) - h / 2 + h * i / (nz * 2); t = (i % nz + .5) / nz; x = w / nu * (t if (i // nz) % 2 == 0 else 1 - t)
            us = sorted({round(c - w / 2 + w / nu * j + s * x, 3) for j in range(nu + 1) for s in (-1, 1)}); [X.box(buff, u - .062, u + .062, z0 + .004, z0 + h / (nz * 2) - .004, -.05, .022) for u in us if abs(u - c) < w / 2 + .03]
    for c in (-1.86, 1.86): lattice(c, .66, 1.62, .82 * k, 2, 7)
    for c in (-.93, .93): lattice(c, 4.15, .74, 1.05 * k, 1, 9)
    for e in (-1, 1):
        u0, u1 = sorted((e * .72, e * (H + .02)))
        for i, d in enumerate((.05, .1, .2)): X.box(buff, u0, u1, Z(3.28 + .07 * i), Z(3.35 + .07 * i), -.1, d)
        X.box(coping, u0, u1, Z(3.49), Z(3.53), -.1, .24); repeat(buff, X, u0 + .05, u1 - .05, .24, lambda m, Y, s: Y.box(m, -.06, .06, Z(3.13), Z(3.29), -.1, .1))
        for i in range(4): q = sorted((e * .56, e * (.74 + .03 * i))); X.box(buff, *q, Z(3.42 - .13 * i), Z(3.53 - .13 * i), -.1, .22 - .05 * i)
    X.box(p('#cdaa6a'), -.49, .33, Z(2.27), Z(2.27) + 1.72, -.05, .11); X.box(hang(p, ROW + 1), -.49, .33, Z(2.27), Z(2.27) + 1.72, .1, .12); X.box(blue, -H - .04, H + .04, g0 - .8, Z(.09), -.3, .06); X.box(buff, -H, -.76, Z(.09), Z(.15), -.1, .045); X.box(buff, .76, H, Z(.09), Z(.15), -.1, .045)
    # the gable's coping, and an iron finial
    sl = (TOP - EAVE) / H
    for e in (-1, 1): X.relief(buff, Polygon([(e * (H + .04), EAVE - .34), (e * (H + .04), EAVE + .02), (0, TOP + .05), (0, TOP - .3)]), .09, -.3); X.relief(coping, Polygon([(e * (H + .1), EAVE - .02), (e * (H + .1), EAVE + .1), (0, TOP + .17), (0, TOP + .04)]), .17, -.5); X.box(buff, *sorted((e * (H + .06), e * (H - .45))), EAVE - .5, EAVE - .02, -.3, .1)
    X.box(iron, -.02, .02, TOP + .1, TOP + 1.25, -.22, -.18); [X.box(iron, -.25, .25, TOP + z, TOP + z + .03, -.215, -.185) for z in (.62, .9)]; [stem(iron, X, [(e * x, TOP + .76 + y) for x, y in curl(.14, 0, .1, 180, -.9, 8)], [.02, .02], -.21, .02) for e in (-1, 1)]
    return p.models('Chinese Mission Church')


# ---------------------------------------------------------------- the Chinese Nationalist Party, 109
def kuo_min_tang(then=None):
    """Today's front; or as Griffin left it ('griffin', 1921): bare cement and brick, screens hung with crystals over the windows, glass lanterns on the roof; or the brick warehouse
    before it ('warehouse', about 1903), whose front no photograph here shows: a GUESS, from the piers the heritage register says are under the cement and its neighbour's round arches."""
    b, a, g0, k = KMT; F = _F; p = Paint(seen=1.2); X = F.wall(b, a, 'N'); Z = lambda y: g0 + y * k; blue, deep, brown, glass, blind, timber = *((p('#94afc0'), p('#7f9db0'), p('#64504a')) if not then else (p('#b5ab99'), p('#a1978a'), p('#aba08f'))), p('#2b3136', GLASS), p('#a79f8c'), p('#9a8b74') if not then else p('#4d4238'); brick, lead = p('#855549', BRICK), p('#85898c', DARK); lo, hi = -2.75, 2.75
    body(F, brick, lead, b - 2.75, b + 2.75, a - 16.0, a - .55, g0, Z(12.1)); P_ = (-2.3, -.9, .5, 1.9); BAY = (-1.6, -.2, 1.2); hw = .46          # the pilasters; the bays between them, and half a bay
    if then == 'warehouse':
        arch = lambda c, hw, z0, z1: head(c, hw, z0, z1, hw * .9, 11); hs = [h for c in BAY for h in (arch(c, .44, Z(5.3), Z(7.4)), arch(c, .44, Z(8.6), Z(10.5)))]; skin(brick, X, lo, hi, g0 - .6, Z(12.1), hs + [[(u1, g0 - .6), (u1, Z(3.4)), (u0, Z(3.4)), (u0, g0 - .6)] for u0, u1 in ((-2.1, -1.0), (-.72, .3), (.58, 1.7))], 0, -.5); X.box(p('#2a2726', DARK), lo + .1, hi - .1, g0, Z(12), -.85, -.56); pale = p('#b7ab95')
        for h in hs: sash(timber, glass, X, h, -.24, [(h[0][0] - .88, h[0][1] + 1.0, h[0][0], h[0][1] + 1.06)], .06); X.box(pale, h[0][0] - .96, h[0][0] + .08, h[0][1] - .12, h[0][1], -.3, .08)
        for u in P_ + (2.6,): X.box(brick, u - .17, u + .17, Z(4.9), Z(11.6), -.2, .1)
        for u0, u1, m in ((-2.1, -1.0, glass), (-.72, .3, timber), (.58, 1.7, glass)): X.box(m, u0, u1, g0 - .6 if m is timber else Z(1.0), Z(3.4), -.4, -.3); X.box(brick, u0, u1, g0 - .6, Z(1.0), -.4, -.1) if m is glass else None
        moulding(pale, X, lo, hi, Z(4.6), Z(4.9), .16); moulding(pale, X, lo, hi, Z(12.1), Z(12.45), .3); X.box(brick, lo, hi, Z(12.43), Z(12.6), -.6, .0); return settle(p.models('Chinese Nationalist Party'), (KMT[2], KMT[2] + 3.5, 99), (20.35, KMT[2] + 3.5, 99))
    octa = lambda c, h, z0, z1, ch: [(c + h, z0), (c + h, z1 - ch * 1.05), (c + h - ch * .5, z1 - ch * .42), (c + h - ch, z1), (c - h + ch, z1), (c - h + ch * .5, z1 - ch * .42), (c - h, z1 - ch * 1.05), (c - h, z0)]          # an arch of straight pieces
    X.box(brick, 2.2, hi, g0 - .6, Z(12.2), -.6, -.02); X.box(brick, lo, -2.58, g0 - .6, Z(12.2), -.6, -.02)
    holes = [q for c in BAY for q in ([(c + hw - .06, Z(5.25)), (c + hw - .06, Z(7.55)), (c - hw + .06, Z(7.55)), (c - hw + .06, Z(5.25))], octa(c, hw - .06, Z(8.55), Z(10.95), .3))]
    if then: holes = [q for c in BAY for q in ([(c + hw - .03, Z(5.25)), (c + hw - .03, Z(7.3)), (c - hw + .03, Z(7.3)), (c - hw + .03, Z(5.25))], octa(c, hw - .03, Z(9.05), Z(10.95), .3))]
    tall = [octa(c, hw - .03, Z(5.25), Z(10.95), .3) for c in BAY]; skin(blue, X, -2.58, 2.2, Z(5.0), Z(12.2), tall if then else holes, 0, -.5); [X.box(blue, c - hw, c + hw, Z(7.3), Z(9.05), -.5, -.28) for c in BAY if then]          # Griffin's bays ran from sill to arch in one recess; X.box(p('#2a2726', DARK), lo + .1, hi - .1, Z(4.9), Z(12), -.85, -.56)
    for h in holes:
        c = (h[0][0] + h[-1][0]) / 2; q = Polygon(h); z0, z1 = q.bounds[1], q.bounds[3]; X.relief(blind, q, -.32, -.45); sash(timber, glass, X, h, -.24, [(c - hw, (z0 + z1) / 2 - .04, c + hw, (z0 + z1) / 2 + .04)], .06); X.box(deep, c - hw, c + hw, z0 - .1, z0 + .02, -.3, .03)
        for g in (blind,): X.relief(g, q.buffer(-.1, join_style='mitre').intersection(rect(-9, z0, 9, z1 - .25)), -.27, -.3)
    crystal = lambda u, z, w, h, d: loft(deep, [[X.P(u + x * w * t, z - h * (1 - t), -.2 + (.2 + d) * y * t) for x, y in ((-1, 0), (-.4, 1), (.4, 1), (1, 0))] for t in (.06, 1.)])          # a pyramid hung point down, its flat top to the sky
    def screen(c, zc, plate):
        """A pierced screen: four eight-sided holes about a cross, bars through each, a crystal in each and one between."""
        for e in (-1, 1):
            for g in (-1, 1):
                x, y = c + e * .205, zc + g * .205; hole = Polygon([(x + .165 * math.cos(t), y + .165 * math.sin(t)) for t in np.radians(np.arange(8) * 45 + 22.5)]); half = rect(min(c, c + e * .6), min(zc, zc + g * .6), max(c, c + e * .6), max(zc, zc + g * .6))
                X.relief(blue, plate.intersection(half).difference(hole).simplify(.001), -.08, -.18); X.box(blue, x - .014, x + .014, y - .16, y + .16, -.165, -.11); X.box(blue, x - .16, x + .16, y - .014, y + .014, -.165, -.11); crystal(x, y + .07, .1, .16, .02)
        crystal(c, zc + .08, .12, .18, .06)
    for i, c in enumerate(BAY):          # round each head, three steps of straight-sided arch, and a sunk field under the upper window
        for j in range(3): g = .07 + .13 * j; ring(blue if j % 2 == 0 else deep, X, octa(c, hw + g - .13, Z(10.3), Z(11.0) + g - .13, .34 + .05 * j), octa(c, hw + g, Z(10.3), Z(11.0) + g, .36 + .05 * j), .05 + .07 * j, -.1)
        if not then: X.box(deep, c - .3, c + .3, Z(7.75), Z(8.35), -.05, .035); continue
        screen(c, Z(6.84), plate=rect(c - .43, Z(6.84) - .44, c + .43, Z(6.84) + .44)); screen(c, Z(10.46), plate=Polygon(octa(c, hw - .03, Z(9.98), Z(10.95), .3)))
        for e in (-1, 1): X.box(blue, c + e * .18 - .014, c + e * .18 + .014, Z(7.2), Z(10.1), -.26, -.12)
        for i in range(9): crystal(c, Z(7.44 + .333 * i), .18, .29, .12)          # the chain of nine between them, down the cement and across the open window
    for i, u in enumerate(P_):           # the pilasters, stepped back at either side, with a scrolled neck; over each a shelf like a pyramid upside down, and a small gabled spire on it
        for w, d in ((.27, .07), (.2, .14), (.11, .2)): X.box(blue, u - w, u + w, Z(5.0), Z(10.45), -.2, d)
        X.box(blue, u - .33, u + .33, Z(5.0), Z(5.22), -.2, .16); X.box(blue, u - .31, u + .31, Z(10.42), Z(10.52), -.2, .24)
        for e in (-1, 1): berry(deep, X, u + e * .28, Z(10.38), .085, .12, .09, 8)
        loft(blue, [[X.P(u + x * r, Z(y), d) for x, d in ((-1, -.1), (1, -.1), (1, r * 1.1), (-1, r * 1.1))] for r, y in ((.07, 11.12), (.2, 11.38), (.38, 11.68), (.4, 11.84))]); X.relief(blue, Polygon([(u - .17, Z(11.82)), (u + .17, Z(11.82)), (u, Z(12.42))]), .3, -.1); X.relief(deep, Polygon([(u - .08, Z(11.86)), (u + .08, Z(11.86)), (u, Z(12.18))]), .34, .2); X.relief(blue, Polygon([(u - .26, Z(11.82)), (u - .15, Z(11.82)), (u - .09, Z(12.05)), (u - .15, Z(12.05))]), .2, -.1); X.relief(blue, Polygon([(u + .15, Z(11.82)), (u + .26, Z(11.82)), (u + .15, Z(12.05)), (u + .09, Z(12.05))]), .2, -.1)
    if then:          # finials on the parapet, a flagstaff on each of the outer two, and on the others lanterns of coloured glass
        flag, gold = [p(c, LIT) for c in ('#b3262c', '#d9a62e', '#2f64ad', '#ece8dc', '#2a2a2c')], p('#ece8dc', LIT)
        for n, u in enumerate(P_):
            loft(blue, [[X.P(u + x * r, Z(y), .02 + d * r * .8) for x, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, y in ((.19, 12.44), (.17, 12.6), (.06, 12.88), (.055, 13.12))]); X.relief(deep, Polygon([(u - .1, Z(12.46)), (u + .1, Z(12.46)), (u, Z(12.64))]), .19, .1)
            if n in (0, 3): loft(blue, [[X.P(u + r * math.cos(t), Z(y), .02 + r * math.sin(t)) for t in np.arange(4) * math.pi / 2] for r, y in ((.05, 13.0), (.15, 13.1), (.15, 13.2), (.02, 13.34))]); loft(timber, [[X.P(u + r * math.cos(t), Z(y), .02 + r * math.sin(t)) for t in np.arange(6) * math.pi / 3] for r, y in ((.022, 13.3), (.012, 15.6))]); continue
            for q_ in range(4):          # four upright panes about a mast, each a triangle on a raking arm: the party's flag and the republic's five bars by turns
                W = X.moved(u=u, d=.02).moved(turn=45 + 90 * q_); pt = lambda a_, c_, b_: (c_ * .66, Z(14.06) * a_ + Z(13.5) * c_ + Z(12.98) * b_); both = lambda m, g, t=.012: W.relief(m, Polygon(g), t, -t)
                if q_ % 2 == (0 if n == 1 else 1):
                    both(flag[2], [pt(1, 0, 0), pt(.5, .5, 0), pt(0, .5, .5), pt(.5, 0, .5)]); both(flag[0], [pt(.5, .5, 0), pt(0, 1, 0), pt(0, .5, .5)]); both(flag[0], [pt(.5, 0, .5), pt(0, .5, .5), pt(0, 0, 1)]); m0 = np.array(pt(.5, .25, .25)); both(gold, [tuple(m0 + .055 * np.array([math.cos(t), math.sin(t)])) for t in np.arange(10) * math.pi / 5], .024)
                    for j in range(12): t = j * math.pi / 6; both(gold, [tuple(m0 + r_ * np.array([math.cos(t + w_), math.sin(t + w_)])) for r_, w_ in ((.065, -.2), (.115, 0), (.065, .2))], .024)
                else: [both(m, [pt(1 - t0, 0, t0), pt(0, 1 - t0, t0), pt(0, 1 - t1, t1)] + ([pt(1 - t1, 0, t1)] if t1 < 1 else [])) for m, t0, t1 in zip(flag, (0, .2, .4, .6, .8), (.2, .4, .6, .8, 1))]
                W.relief(blue, Polygon([(.0, Z(12.9)), (.1, Z(12.95)), (.66, Z(13.42)), (.79, Z(13.42)), (.79, Z(13.5)), (.66, Z(13.52)), (.06, Z(13.06)), (0, Z(13.06))]), .05, -.05)
            loft(blue, [[X.P(u + r * math.cos(t), Z(y), .02 + r * math.sin(t)) for t in np.arange(4) * math.pi / 2 + math.pi / 4] for r, y in ((.05, 12.95), (.08, 13.1), (.03, 14.0), (.005, 14.12))])
    moulding(blue, X, lo, hi, Z(12.18), Z(12.45), .34); X.box(blue, lo, hi, Z(12.43), Z(12.6), -.6, .0); X.box(lead, lo, hi, Z(12.58), Z(12.63), -.6, .03)
    # the street floor: a cornice over a plain band, and below it Griffin's ribs, pierced stars, and a plaque over the door
    moulding(brown, X, lo - .02, hi + .02, Z(4.72), Z(5.02), .2); X.box(brown, lo, hi, Z(3.85), Z(4.74), -.6, .02); X.box(brown, lo, hi, Z(3.78), Z(3.88), -.3, .1)
    for u in (-2.62, 2.28): X.box(brown, u - .13, u + .13, Z(3.7), Z(4.95), -.2, .14); X.relief(brown, Polygon([(u - .18, Z(4.95)), (u + .18, Z(4.95)), (u + .18, Z(5.0)), (u, Z(5.16)), (u - .18, Z(5.0))]), .24, -.1); loft(brown, [[X.P(u + x * r, Z(y), d) for x, d in ((-1, -.1), (1, -.1), (1, r * 1.3), (-1, r * 1.3))] for r, y in ((.05, 3.52), (.15, 3.72))])
    for u0, u1 in ((-2.7, -2.12), (1.68, 2.75)): X.box(brown if not then else p('#6d4038'), u0, u1, g0 - .6, Z(3.8), -.6, .0); X.box(brown, u0 - .03, u1 + .0, g0 - .6, Z(.42), -.3, .06); repeat_ = np.arange(Z(.5), Z(3.7), .095); [X.box(brown if not then else p('#7a4a40'), u0, u1, z, z + .06, -.05, .03) for z in repeat_]
    X.box(p('#2d2422', DARK), -2.2, 1.75, g0, Z(3.8), -.75, -.5)
    for s, (o0, o1), (q0, q1) in ((-1, (-2.12, -1.24), (-1.24, -.68)), (1, (.74, 1.68), (.18, .74))):
        X.box(brown, q0, q1, g0 - .6, Z(2.85), -.5, .1); X.box(brown, q0 - .03, q1 + .03, g0 - .6, Z(.25), -.3, .16); X.box(glass, o0, o1, Z(1.3), Z(2.8), -.34, -.26); X.box(brown, o0, o1, g0 - .6, Z(.45), -.5, .0); X.box(timber, o0, o1, Z(1.25), Z(1.34), -.36, -.05); [X.box(timber, *sorted((u, u + e * .06)), Z(1.3), Z(2.8), -.34, -.18) for u, e in ((o0, 1), (o1, -1))]
        for i in range(3): z = Z(.45 + .29 * i); loft(brown, [[X.P(u, z + h, d) for h, d in ((0, -.3), (0, .0), (.1, .13), (.18, .13), (.27 * k, .0), (.27 * k, -.3))] for u in (o0, o1)])          # three ribs under the window
        g = sorted((q0, q1)) if s > 0 else sorted((q0, q1)); out = (q0 - .16, q1 + .02) if s < 0 else (q0 - .02, q1 + .16)
        for i in range(3): z = Z(2.84 + .31 * i); h = .29 * k; loft(brown, [[X.P(u, z, -.3), X.P(u, z, .1), X.P(u, z + h * .5, .3 - .03 * i), X.P(u, z + h, .1), X.P(u, z + h, -.3)] for u in out])          # three more, sharper, at the door's head
        c, r = (o0 + o1) / 2, .45; zc = Z(3.28); X.box(brown, o0, o1, Z(2.8), Z(2.86), -.3, .02); X.box(brown, o0, o1, Z(3.72), Z(3.8), -.3, .02)          # a screen of stars: diamonds set corner to corner, and bars between them
        if then: screen(c, zc, rect(o0, Z(2.86), o1, Z(3.72))); continue
        for i in range(3):
            for j in range(3):
                u, z = c + (i - 1) * .29, zc + (j - 1) * .29 * k
                if (i + j) % 2 == 0: v = np.array([X.P(u + x, z + y, d) for x, y, d in ((.13, 0, -.1), (0, .13, -.1), (-.13, 0, -.1), (0, -.13, -.1), (0, 0, .03), (0, 0, -.2))]); brown.add(v, wind_outward(v, np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])))
                else: [X.relief(brown, Polygon([(u - .13 * w - .02 * h, z - .13 * h - .02 * w), (u + .13 * w + .02 * h, z - .13 * h - .02 * w), (u + .13 * w + .02 * h, z + .13 * h + .02 * w), (u - .13 * w - .02 * h, z + .13 * h + .02 * w)]), -.04 - .02 * w, -.16) for w, h in ((1, 0), (0, 1))]
    X.box(timber, -.68, .18, Z(.1), Z(2.8), -.48, -.4); X.box(glass, -.58, -.3, Z(.4), Z(2.3), -.42, -.36); X.box(glass, -.2, .08, Z(.4), Z(2.3), -.42, -.36); X.box(brown, -.68, .18, Z(2.72), Z(2.84), -.5, .05); X.box(brown, -.56, .06, Z(2.66), Z(3.9), -.3, .2); X.box(p('#4d362d'), -.47, -.03, Z(2.78), Z(3.8), .1, .215); X.box(p('#7d7a76'), -.68, .18, g0 - .5, Z(.1), -.6, .05)
    if then:          # the plaque over the door, and a nameplate on each of its piers
        X.relief(hang(p, KMT_PLAQUE), rect(-.44, Z(2.84), -.06, Z(3.76)), .225, .2)
        for u, ws in ((-.96, ('KUO', 'MIN', 'TANG')), (.46, ('THE CHINESE', 'NATIONALIST', 'PARTY'))): X.box(deep, u - .2, u + .2, Z(2.08), Z(2.36), .08, .115); [letters(blue, lambda x, u=u, y=y: X.moved(u=u + x, w=Z(y)), w, .05, .11, .125, .2, .2, False) for w, y in zip(ws, (2.27, 2.19, 2.11))]
        return settle(p.models('Chinese Nationalist Party'), (KMT[2], KMT[2] + 3.5, 99), (20.35, KMT[2] + 3.5, 99))
    X.box(p('#26305f'), -2.0, 1.6, g0 + 5.0, g0 + 5.42, .2, .25); X.box(hang(p, ROW + 2), -2.0, 1.6, g0 + 5.0, g0 + 5.42, .24, .26); [X.box(timber, u - .02, u + .02, g0 + 5.1, g0 + 5.3, -.05, .22) for u in (-1.9, 1.5)]
    return settle(p.models('Chinese Nationalist Party'), (KMT[2], KMT[2] + 3.5, 99), (20.35, KMT[2] + 3.5, 99))


def little_bourke(): return num_pon_soon() + sum_kum_lee() + gospel_hall() + kuo_min_tang()
