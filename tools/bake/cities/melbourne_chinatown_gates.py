"""The four gates of Melbourne's Chinatown, over Little Bourke Street at Swanston Street, either side of Russell Street, and Exhibition Street (put up
in 1976, remade in 1985, and given their present painting in 2008): hand-built as painted pieces (cities/painted.py) whose painting and low relief
the app draws (pictures.py).

A gate is one bay, a pailou: two square posts standing between drum-stones on stepped plinths, and rising past the roof to a drum carved with cloud
and flowers and a bud of white stone; between them three painted beams, four sets of stepped brackets, and a roof of round glazed tiles. The middle beam
says, from the right, MELBOURNE, STREET OF THE TANG PEOPLE (mo er ben tang ren jie), with the writer's name and seal small at its left end. Over it two
dragons of curling cloud face a flame, in a long field between zigzags, scrolls and crossed squares; beside it are four panels of an old coin among leaves;
the lower beam has a field of small flowers between round flowers of curled petals. Three gates are painted in blue and green with a red field for the dragons. Swanston Street's is
orange and yellow with a blue field, a flower medallion and a cloud in place of the crossed squares, and leaves of flame in place of the coins. The posts are painted
in the great whirling flower of Chinese building: twelve petals within twelve, in a ring of twelve curls, and the same flower half a step up on each edge in the other colours.
Below the beams they are plain, red at Swanston and Exhibition Streets and green on either side of Russell Street, with a line of light of that colour up each.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): where each gate stands, the street's level under it, the heights of ridge, beams and posts, its width.
  Photographs on Wikimedia Commons: "Chinese Arch Little Bourke St Melbourne" (Russell Street, east side), flattened on to the beams and the post, and its motifs traced with both
    halves laid together; "Chinatown Melbourne" (Swanston Street, by night), flattened likewise, for that gate's own motifs; "AUS Melbourne, Central Business District, Little Bourke
    Street 001", "003" and "004" (2023, Exhibition Street) for the brackets, the eaves and the white stone; "Gate to Melbourne Chinatown" and "Melbourne Chinatown Gateway" (Swanston Street by day);
    "Chinatown Melbourne CBD May 20, 2025 202505201831 IMG 0008" and "Chinatown gate Melbourne" (Russell Street by night).
  S. Geng and others, Journal of Architecture and Urbanism 47(1), 2023: the gates' number, places and dates.

Measured: places and heights to about 0.15 m; the beams' painting to about 1 cm on its face. Estimated: the plinths' and drum-stones' outlines, read from photographs taken aslant; the
roof's far slope; the colours of Swanston Street's painting, from pictures by night and in shade. The same tracings serve both faces of each gate, and the two gates at Russell Street and
the one at Exhibition Street share them. Left out: the lanterns and wires hung across the street, and the small lamps on the ridge. Swanston Street's posts end in a
different, taller carving, which no photograph here shows well; they have the others'.
"""
import math, os
import numpy as np
import mapbox_earcut as earcut
from PIL import Image
from shapely.geometry import Point, Polygon, box as rect
from shapely import affinity
from shapely.ops import unary_union
from pictures import Canvas, Place, hang, soft
from cities.painted import Paint, DARK, LIT
from cities.classical import Frame
from cities.melbourne_forum import repeat, loft
from cities.melbourne_regent import sweep, stem, leaf, berry
from cities.sydney_landmarks import Mesh, UP, wind_outward

AXIS = 340.2                                             # +a runs across Little Bourke Street, toward Lonsdale Street; +b along it, east, up the hill
# name, metres along the street and across it, the street's level on the map (0.25 to 0.45 m above the survey's), the posts' colour
GATES = [('Chinatown Gate, Swanston Street', -223.1, -2.7, 13.15, 'red'), ('Chinatown Gate, Russell Street west', -32.1, -.2, 16.15, 'green'), ('Chinatown Gate, Russell Street east', 10.45, -.3, 17.05, 'green'), ('Chinatown Gate, Exhibition Street', 199.5, .8, 23.8, 'red')]
ORIGIN = (144.9677612, -37.8117847)                      # where those two distances, along the street and across it, are measured from
CLEAR, POST, THICK = 2.65, .66, .21                      # half the opening; a post's side; half the beams' thickness
RED, GREEN, BLUE, SKY, PALE, LEAFG, EARTH, GOLD, TILE, STONE = '#c01f2b', '#1f5c46', '#2c529c', '#86aedd', '#c6d0c0', '#8ea65c', '#5f574d', '#d8b25a', '#d78a35', '#cdc6b8'
RIDGE, TOP, BOARD, LOWER, FOOT = 9.1, 7.05, 6.45, 5.845, 5.43          # above the street: the ridge, the top of the painted beams, of the lettered board, of the lower beam, and its foot
SPAN, PITCH, WING = 5.3, .757, 1.25                      # how wide the painted beams are; how far apart the flowers stand on a post; how long a corner bracket is
_F = Frame(*ORIGIN, AXIS); _at = lambda along, across: tuple((_F.O + _F.B * along + _F.A * across)[:2])
PLACES = [q for n, u, v, z, _ in GATES for q in (Place('warm beams' if 'Swanston' in n else 'cool beams', _at(u, v), z + FOOT, .016), *(Place('post', _at(u, v + e * (CLEAR + POST / 2)), z + 8.735 - 5.5 * PITCH, .014) for e in (-1, 1)), Place('bracket', _at(u, v), z + FOOT - .54, .03, SPAN / 2 - WING))]          # four to a gate, in the gates' order

# the photograph's motifs as tracings: where each lies in melbourne_chinatown_gate.png, 1200 pixels to the metre, and where its upper left corner comes on the face, in the
# photograph's own pixels, 400 to the metre (from the face's left edge, and down from the top beam's upper edge). Every number there is one of the painter's colours.
TRACED = dict(lozenge=((0, 0, 738, 708), 78, 4), scroll=((738, 0, 900, 708), 400, 4), letters=((0, 708, 1890, 624), 760, 262), dragon=((0, 1332, 1032, 546), 716, 30), rose=((0, 1878, 930, 480), 410, 484),
    cross=((930, 1878, 738, 474), 78, 486), panel=((0, 2358, 630, 462), 78, 288), bracket=((0, 2820, 1470, 426), 0, 648), field=((0, 3246, 1008, 348), 724, 508), medallion=((0, 3594, 732, 708), 76, 4), cloud=((732, 3594, 744, 465), 79, 493), flame=((0, 4302, 615, 462), 80.5, 288))
COLOURS = {1: '#ccd6c6', 2: SKY, 3: BLUE, 4: '#23417f', 5: '#93aa66', 6: '#22604a', 7: EARTH, 8: RED, 9: '#2b2a2c', 10: GOLD, 11: '#d77a78'}
RAISED = {1: 1, 2: .85, 3: .45, 4: .3, 5: .8, 6: .45, 7: 0, 8: 0, 9: 0, 10: 1, 11: .6}


def _post():
    """A post's painting by its rule, read off a photograph: great flowers up the middle, twelve petals in twelve, in a ring of twelve curls; the same flower half a step up on each
    edge in the other colours; and a long lobed bar between each two."""
    c = Canvas(POST, PITCH, 388, '#75594c', .2, repeat=True); pale, sky, light = '#cdd5c4', '#8fb1dd', '#a9bccb'; rad = math.radians
    def ring(u, v, r, fill, edge, r0, r1, n=12):
        """Petals from r0 out to r1, each a wedge with a round end, drawn pale and then filled."""
        for i in range(n):
            a, h = rad(15 + 360 / n * i), math.pi / n; pt = lambda q, t: (u + q * math.cos(t), v + q * math.sin(t))
            for col, g, z in ((edge, 0, .95), (fill, .011, .55)):
                k = h * (1 - .0) - g / r1; top = r1 - h * r1 * .55; c.patch(col, Polygon([pt(r0 + g * .4, a - k * .96), pt(top - g, a - k)] + [pt(top - g + (r1 - top) * math.cos(t), a + k * math.sin(t)) for t in np.radians(np.linspace(-75, 75, 7))] + [pt(top - g, a + k), pt(r0 + g * .4, a + k * .96)]), z)
    def curl(x, y, r, fill, edge, way):
        q = lambda r: Point(x, y).buffer(r, quad_segs=8)
        c.patch('#3c4452', q(r + .004), .0); c.patch(edge, q(r), 1); c.patch(fill, q(r - .011), .5); t = np.linspace(0, 1.55 * 2 * math.pi, 22)
        c.line(edge, [(x + way * (r - .009) * (1 - .78 * k / t[-1]) * math.cos(k - 2.2), y + (r - .009) * (1 - .78 * k / t[-1]) * math.sin(k - 2.2)) for k in t], .0095, .95)
    def bar(u, v, fill, edge):
        for g, col, z in ((.006, '#3c4452', 0), (0, edge, 1), (-.012, fill, .5)):
            c.patch(col, Polygon([(u + s * (w + g), v + e * (h + (g if h > .09 else 0))) for s, e, pts in ((1, 1, ((.027, 0), (.027, .05), (.036, .085), (.03, .104), (.012, .114))), (-1, 1, ((.012, .114), (.03, .104), (.036, .085), (.027, .05), (.027, 0))), (-1, -1, ((.027, .05), (.036, .085), (.03, .104), (.012, .114))), (1, -1, ((.012, .114), (.03, .104), (.036, .085), (.027, .05)))) for w, h in pts]).buffer(0), z)
    m, h = PITCH / 2, POST / 2
    for s in (-1, 1): c.patch('#6d6152', Polygon([(s * h, 2 * m + .235)] + [(s * (h - .285 * math.sin(t)), 2 * m - .0 + .26 * math.cos(t)) for t in np.radians(np.linspace(15, 165, 15))] + [(s * h, 2 * m - .235)]), .2)          # the ground of the flowers on the edges
    for s in (-1, 1):
        for y in (-.235, .235): c.patch('#3c4452', Polygon([(s * h, m + y * .70 - .03), (s * (h - .05), m + y * .70), (s * h, m + y * .70 + .03)]), 0); c.patch('#8c4038', Polygon([(s * h, m + y * .9 - .045), (s * (h - .035), m + y * .9), (s * h, m + y * .9 + .045)]), 0)
        c.line('#3c4452', [(s * (h - .292 * math.sin(t)), 2 * m + .262 * math.cos(t)) for t in np.radians(np.linspace(12, 168, 17))], .006, 0)
    for s in (-1, 1):
        for e in (-1, 1): c.line(sky, [(s * .15, m + e * .222), (s * .075, m + e * .262), (0, m + e * .285)], .02, .9); c.line('#3a63ad', [(s * .14, m + e * .226), (s * .075, m + e * .262), (0, m + e * .283)], .008, .5)
    for s in (-1, 1): bar(s * h, m, '#2f6b45', '#c9c79a')
    for i in range(12):                                                                                 # the curls, turned alike on either side of the middle
        a = rad(15 + 30 * i); curl(.2 * math.cos(a), m + .2 * math.sin(a), .0495, '#3a63ad', sky, 1 if math.cos(a) > 0 else -1)
        for s in (-1, 1): curl(s * h + .178 * math.cos(a), 2 * m + .178 * math.sin(a), .043, '#5d8272', pale, 1 if s * math.cos(a) < 0 else -1)
    c.patch(pale, Point(0, m).buffer(.168), .9); ring(0, m, 0, '#33705f', pale, .09, .165); c.patch(sky, Point(0, m).buffer(.097), .9); ring(0, m, 0, '#3a63ad', sky, .03, .094); c.patch('#a0614f', Point(0, m).buffer(.034), .7)
    for s in (-1, 1): c.patch(sky, Point(s * h, 2 * m).buffer(.137), .9); ring(s * h, 2 * m, 0, '#3558a6', sky, .07, .134); c.patch('#cdbd86', Point(s * h, 2 * m).buffer(.075), .9); ring(s * h, 2 * m, 0, '#8b7a45', '#d6c794', .03, .073); c.patch('#c0683a', Point(s * h, 2 * m).buffer(.032), .7)
    bar(0, 2 * m, '#2c529c', sky); return c


WARM = {1: '#f2e9cc', 2: '#eed98e', 3: '#e0722d', 4: '#b9481f', 5: '#e3b944', 6: '#c9622a', 7: '#d98d4c'}          # Swanston Street's scrolls: the same tracings in cream, yellow and orange


def _face(warm):
    """The beams' painting, 5.3 m wide: bands and zigzags drawn by their own geometry, the rest from the tracings. Three gates are painted in blue and green; Swanston Street's in
    orange, yellow and green, with a blue field for the dragons, a round medallion and a cloud for the two crossed squares, and leaves of flame for the coins."""
    c = Canvas(SPAN, TOP - FOOT, 260, '#e9a766' if warm else GREEN, .3); img = _tracings(); dark, navy, leaf, pale = COLOURS[9], COLOURS[4], COLOURS[5], COLOURS[1]; line = WARM if warm else COLOURS
    O, Y, W_, G_ = '#e0722d', '#e6c04e', '#f2e9cc', '#3f7d3c'
    px = lambda pts: Polygon([((x - 1060) / 400, TOP - FOOT - y / 400) for x, y in pts]); mir = lambda q: affinity.scale(q, -1, 1, origin=(0, 0))
    def both(m, q, z): c.patch(m, q, z); c.patch(m, mir(q), z)
    def band(m, x0, x1, y0, y1, z=.5): both(m, px([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), z)
    def chevron(m, a, b, y0, y1, s, z=.5): h = (y0 + y1) / 2; both(m, px([(a, h), (a + s, y0), (b + s, y0), (b, h), (b + s, y1), (a + s, y1)]), z)
    def traced(k, clip=None, twice=True, colours=COLOURS, dx=0):
        (x, y, w, h), x0, y0 = TRACED[k]; a = img[y:y + h, x:x + w]; x0 += dx; top = TOP - FOOT - y0 / 400; q = px(clip) if clip else None
        c.labels(a, (x0 - 1060) / 400, top, 1200, colours, RAISED, q); c.labels(a, (1060 - x0) / 400 - w / 1200, top, 1200, colours, RAISED, mir(q) if q else None, mirror=True) if twice else None
    capsule = lambda x0, y0, y1, r: [(x0 + r + r * math.cos(a), (y0 + y1) / 2 - (y1 - y0) / 2 * math.sin(a)) for a in np.radians(np.linspace(90, 270, 25))]
    whole = lambda l: px(l + [(2120 - x, y) for x, y in l[::-1]])
    cool = ((0, 241, ((GREEN, 0, 24), (pale, 24, 44), (BLUE, 44, 62), (SKY, 62, 76), (dark, 76, 80), (dark, 324, 327), (pale, 327, 337), (BLUE, 337, 352), (SKY, 352, 360), (BLUE, 360, 374), (dark, 374, 378)), 72, ((pale, 380, 389), (SKY, 389, 396), (BLUE, 396, 414), (navy, 414, 430)), ((GREEN, 618, 636), (leaf, 636, 648), (pale, 648, 658), (dark, 658, 661)), BLUE),
            (482, 648, ((BLUE, 0, 24), (SKY, 24, 36), (leaf, 36, 62), (pale, 62, 76), (dark, 76, 80), (dark, 324, 332), (GREEN, 332, 350), (leaf, 350, 384)), 46, ((pale, 388, 396), (SKY, 396, 403), (BLUE, 403, 420), (navy, 420, 432)), ((navy, 644, 652), (BLUE, 652, 664), (SKY, 664, 676), (pale, 676, 684), (dark, 684, 687)), GREEN))
    hot = ((0, 241, ((W_, 0, 22), (G_, 22, 38), (O, 38, 64), (W_, 64, 76), (dark, 76, 78), (dark, 320, 322), (O, 322, 346), (W_, 346, 360), (O, 360, 374)), 72, ((W_, 380, 394), (Y, 394, 408), (O, 408, 428)), ((G_, 618, 624), (O, 624, 640), (Y, 640, 654), (W_, 654, 658), (G_, 658, 661)), O),
           (482, 648, ((W_, 0, 18), (G_, 18, 34), (Y, 34, 44), (O, 44, 66), (W_, 66, 76), (dark, 76, 78), (dark, 326, 328), (Y, 328, 342), (O, 342, 366), (W_, 366, 380)), 46, ((W_, 384, 398), (G_, 398, 408), (Y, 408, 418), (O, 418, 430)), ((O, 644, 656), (Y, 656, 668), (W_, 668, 684), (dark, 684, 687)), O))
    for y0, y1, edge, s, c0, c1, field in (hot if warm else cool):
        upper = y0 < 100
        for m, a, b in edge: band(m, a, b, y0, y1, 0 if m == dark else .5)
        h = (y0 + y1) / 2; l, r = c0[-1][2], c1[0][1]; clip = [(l, h), (l + s, y0), (r + s, y0), (r, h), (r + s, y1), (l + s, y1)]; both(line[7], px(clip), 0); traced('scroll' if upper else 'rose', clip, colours=line)
        for m, a, b in c0 + c1: chevron(m, a, b, y0, y1, s, 0 if m == dark else .8 if m in (pale, W_) else .5)
        e = c1[-1][2]; c.patch(field, px([(e, h), (e + s, y0), (2120 - e - s, y0), (2120 - e, h), (2120 - e - s, y1), (e + s, y1)]), .4)
    if warm:
        lobes = lambda x, y, a, b, k=1: unary_union([affinity.scale(Point(x + dx * a * .40, y + dy * b * .40).buffer(1, quad_segs=10), a * .60 * k, b * .60 * k) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (.8, .8), (-.8, .8), (.8, -.8), (-.8, -.8))])          # a round of eight lobes
        for y0, y1, x, y, a, b, m, rim in ((0, 241, 198, 121, 116, 116, '#2f6f8c', G_), (482, 648, 203, 570, 118, 76, '#3a7a3c', W_)):
            both('#e9a766', px([(78, y0), (322, y0), (322, y1), (78, y1)]), .2)
            for i in range(13):                                                                          # the corners' small vine
                for j in range(13 if y0 == 0 else 9): both('#d9702f', px([(78 + 19 * i + 9 * (j % 2) + 5 * t, y0 + 9 + 18.5 * j + 5 * q) for t, q in ((-1, 0), (0, -1), (1, 0), (0, 1))]), .5)
            for k, col, z in ((1.04, rim, .9), (.98, m, .3)): both(col, affinity.affine_transform(lobes(0, 0, 1, 1), [a * k / 400, 0, 0, b * k / 400, (x - 1060) / 400, TOP - FOOT - y / 400]), z)
        disc = lambda x, y, a, b: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)]
        traced('medallion', disc(198, 121, 101, 104), colours={1: '#dfe3ea', 4: '#26356b', 5: '#dcc768', 6: '#4c7a3a'}); traced('cloud', disc(203, 570, 106, 67), colours={1: W_, 6: '#2f7a3c', 7: '#9db27a'})
    else: traced('lozenge', [(80, 2), (324, 2), (324, 239), (80, 239)]); traced('cross', [(80, 486), (324, 486), (324, 643), (80, 643)])
    c.patch(W_ if warm else SKY, whole(capsule(706, 18, 222, 72)), .6); c.patch(W_ if warm else pale, whole(capsule(712, 24, 216, 70)), .9); c.patch(dark, whole(capsule(723, 33, 208, 64)), 0); c.patch('#34508f' if warm else RED, whole(capsule(726, 36, 205, 62)), .1)
    traced('dragon', capsule(734, 42, 199, 58) + [(1060, 199), (1060, 42)], colours={1: '#eee6dc', 5: '#d8cfc8', 6: '#5a6a9c'} if warm else {1: '#dfe4d2', 5: '#b4c2a0', 6: '#54806c'})
    # the board between: gold on blue, MELBOURNE and STREET OF THE TANG PEOPLE, read from the right; and four carved panels framed in blue and in green
    c.patch(RED, px([(0, 241), (2120, 241), (2120, 482), (0, 482)]), .1); [band(dark, x, x + 3, 241, 482, 0) for x in (326, 378, 668, 720)]
    c.patch('#c65a35', px([(723, 246), (1397, 246), (1397, 478), (723, 478)]), .6); c.patch(BLUE, px([(734, 258), (1386, 258), (1386, 468), (734, 468)]), .3)
    traced('letters', [(765, 285), (1372, 285), (1372, 425), (765, 425)], False, {10: GOLD})
    for x, m, m2 in ((183, BLUE, W_ if warm else SKY), (524, GREEN, '#dfe08a' if warm else leaf)):
        r = lambda a, b: px([(x - a, 365 - b), (x + a, 365 - b), (x + a, 365 + b), (x - a, 365 + b)]); both(m, r(138, 112), .9); both(m2, r(122, 96), .7); both(W_ if warm else pale, r(108, 81), .8); both(dark, r(106, 78), 0); both('#c9401f' if warm else '#b3202c', r(104, 76), 0)
        traced('flame' if warm else 'panel', [(x - 102, 291), (x + 102, 291), (x + 102, 439), (x - 102, 439)], colours={9: '#7c2c14', 10: '#e5ae4c'} if warm else {10: '#c9b380'}, dx=x - 183)
    c.patch(leaf, whole(capsule(706, 501, 629, 52)), .6); c.patch(pale, whole(capsule(712, 506, 624, 50)), .9); c.patch(dark, whole(capsule(722, 513, 617, 45)), 0); c.patch(navy, whole(capsule(724, 515, 615, 44)), .2)
    traced('field', capsule(728, 517, 613, 42) + [(1060, 613), (1060, 517)], colours={1: W_, 2: '#e3d9a0', 3: '#6a5f8c', 4: '#4a3f63', 6: '#7f8a4a', 11: '#c9a0a0'} if warm else COLOURS); return c


def _bracket():
    """A corner bracket, from the picture's left tip out to the post: scrolls of cloud in a frame of brown."""
    c = Canvas(WING, .54, 300, '#6a3a34', .6); (x, y, w, h), _, _ = TRACED['bracket']; px = lambda pts: Polygon([(WING / 2 - x / 400, .54 - (y - 648) / 400) for x, y in pts])
    c.labels(_tracings()[y:y + h, x:x + w], WING / 2 - w / 1200, .54, 1200, {**COLOURS, 7: '#5a3540'}, RAISED, px([(0, 655), (480, 655), (450, 726), (400, 699), (330, 702), (283, 727), (243, 745), (198, 754), (148, 760), (118, 772), (0, 772)]), mirror=True); return c


def _tracings(): return np.asarray(Image.open(os.path.join(os.path.dirname(__file__), 'melbourne_chinatown_gate.png')))
def pictures(): return {k: c.soften() for k, c in {'cool beams': _face(False), 'warm beams': _face(True), 'post': _post(), 'bracket': _bracket()}.items()}


def paint(m, X, poly, d, back=.1):
    """A flat patch of paint whose edges run back to a point inside what it is painted on: half the triangles of a slab, and as closed. A patch with hollows is a thin slab."""
    for q in getattr(poly, 'geoms', [poly]):
        if q.is_empty or q.geom_type != 'Polygon' or q.area < 1e-5: continue
        q = q.simplify(.0008)
        if q.area < .97 * q.convex_hull.area: X.relief(m, q, d, d - .035); continue          # a back point would show through a hollow or a hole
        rings = [np.asarray((r.coords if r.is_ccw == (i == 0) else r.coords[::-1]), 'f8')[:-1] for i, r in enumerate((q.exterior, *q.interiors))]; v = np.concatenate(rings); n = len(v)
        t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3); e = v[t]; ar = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0]); t = np.where((ar < 0)[:, None], t[:, ::-1], t)[np.abs(ar) > 1e-9]
        edges = {(a, b) for f in t for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}; rim = [(a, b) for a, b in edges if (b, a) not in edges]; c = q.representative_point()
        m.add(X.P(np.r_[v[:, 0], c.x], np.r_[v[:, 1], c.y], np.r_[np.full(n, d), d - back]), np.concatenate([t, np.array([(b, a, n) for a, b in rim])]))


def cone(m, X, u, w, r, d, h, n=6, ry=None):
    t = (np.arange(n) + .5) * 2 * math.pi / n; ry = ry or r; v = np.array([X.P(u + r * math.cos(a), w + ry * math.sin(a), d) for a in t] + [X.P(u, w, d + h)]); m.add(v, wind_outward(v, np.array([(0, j + 1, j) for j in range(1, n - 1)] + [(j, (j + 1) % n, n) for j in range(n)])))


def gate(name, along, across, z, posts):
    F0 = Frame(*ORIGIN, AXIS); F = Frame(*ORIGIN, AXIS); F.O = F0.O + F0.B * along + F0.A * across; F._plan = F.wall(0, 0, 'N'); p = Paint(seen=1.2)
    red, green, blue, sky, pale, leafg, earth, gold, tile, stone = (p(soft(c)) for c in (RED, GREEN, BLUE, SKY, PALE, LEAFG, EARTH, GOLD, TILE, STONE)); granite, dark, tile2 = p('#8d8981'), p('#2b2a2c'), p(soft('#b8662c'))
    warm = 'Swanston' in name; ochre, umber = p('#a58a50'), p('#8a6242'); post = red if posts == 'red' else green; east, west = F.wall(0, 0, 'E', z), F.wall(0, 0, 'W', z)
    L1, L2, L3 = THICK + .02, THICK + .045, THICK + .07                                                  # three coats: the bands and grounds, the panels on them, and the lines drawn over those
    px = lambda pts: Polygon([((x - 1060) / 400, TOP - y / 400) for x, y in pts]); mir = lambda q: affinity.scale(q, -1, 1, origin=(0, 0)); up = lambda q: affinity.translate(q, 0, TOP)

    # ---------------------------------------------------------------- the painted beams and the corner brackets under them, both faces wearing one picture (_face)
    worn = [g[0] for g in GATES].index(name) * 4; face, wing = hang(p, worn), hang(p, worn + 3); X = east; X.box(face, -CLEAR, CLEAR, BOARD, TOP, -THICK, THICK); X.box(face, -CLEAR, CLEAR, LOWER, BOARD, -THICK + .03, THICK - .03); X.box(face, -CLEAR, CLEAR, FOOT, LOWER, -THICK, THICK)
    px = lambda pts: Polygon([((x - 1060) / 400, TOP - y / 400) for x, y in pts]); mir = lambda q: affinity.scale(q, -1, 1, origin=(0, 0))
    out = [(0, 648), (488, 648), (454, 738), (400, 708), (330, 712), (285, 738), (245, 756), (200, 766), (150, 772), (118, 790), (96, 796), (88, 836), (70, 856), (0, 856)]
    for e in (-1, 1): q = px(out); east.relief(wing, q if e < 0 else mir(q), .1, -.1)
    for X in (east, west):
        for e in (-1, 1): X.box(green, *sorted((e * 2.64, e * 2.46)), FOOT - .52, FOOT - .42, -.05, .14); X.box(red, *sorted((e * 2.64, e * 2.53)), FOOT - .41, FOOT - .34, -.05, .14); X.box(sky, *sorted((e * 2.5, e * 2.42)), FOOT - .36, FOOT - .31, -.05, .14)

    # ---------------------------------------------------------------- the bracket sets: each step out carries an arm across it, with a small block at either end
    def arm(w, h0, h1): c = .3 * (h1 - h0); return Polygon([(-w, h1), (-w, h0 + .62 * (h1 - h0)), (-w + .05, h0 + .25 * (h1 - h0)), (-w + .13, h0), (w - .13, h0), (w - .05, h0 + .25 * (h1 - h0)), (w, h0 + .62 * (h1 - h0)), (w, h1)])
    T = ((.27, 7.235, 7.345), (.44, 7.395, 7.505), (.44, 7.555, 7.665)); steps = (0, .2, .38)
    for i, c in enumerate((-1.98, -.66, .66, 1.98)):
        m, m2 = (ochre, umber) if warm else (green, blue) if i in (0, 3) else (blue, green); Y = east.moved(u=c)
        loft(m2, [[Y.P(x * k, h, y * k) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, h in ((.11, 7.03), (.12, 7.1), (.19, 7.17), (.19, 7.24))])
        for j, (w, h0, h1) in enumerate(T):
            for d in {s * e for s in steps[:j + 1] for e in (-1, 1)}:
                Y.moved(d=d).relief(m, arm(w, h0, h1), .045, -.045)
                for e in (-1, 1): loft(m2, [[Y.P(e * (w - .07) + x * k, h, d + y * k) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, h in ((.045, h1 - .005), (.07, h1 + .03), (.07, h1 + .055))])
            r = steps[min(j + 1, 2)] + .06
            Y.box(m, -.045, .045, h0 + .015, h1 + .03, -r, r)                                            # the arm that reaches out to carry the next
        for Z in (east.moved(u=c), west.moved(u=-c)):                                                    # edges picked out in pale paint
            for (w, h0, h1), d in zip(T, (.045, .245, .425)):
                stem(pale, Z, [(-w, h1 - .012), (-w + .012, h0 + .55 * (h1 - h0)), (-w + .13, h0 + .015), (w - .13, h0 + .015), (w - .012, h0 + .55 * (h1 - h0)), (w, h1 - .012)], [.028, .028], d, .02)
            paint(pale, Z, rect(-.07, 7.57, .07, 7.71).difference(rect(-.045, 7.595, .045, 7.685)), .462, .05); paint(pale, Z, rect(-.07, 7.4, .07, 7.53).difference(rect(-.045, 7.425, .045, 7.505)), .462, .05)
    for e in (-1, 1): east.box(red, *sorted((e * CLEAR, e * (CLEAR - .17))), TOP, 7.72, -.12, .12)

    # ---------------------------------------------------------------- the eaves and the roof of glazed tiles, its slope easing toward the edge
    R = CLEAR - .02; east.box(red if warm else blue, -R, R, 7.72, 8.02, -.44, .44); slope = [(0, 8.97), (.3, 8.79), (.62, 8.63), (.9, 8.53), (1.1, 8.48)]
    side = lambda X, e: X.moved(u=e * R, turn=-90 * e)
    prof = Polygon([(-d, h) for d, h in slope[::-1]] + slope[1:] + [(1.1, 8.43), (0, 8.5), (-1.1, 8.43)]); east.moved(turn=-90).relief(tile2, prof, R, -R)
    for X in (east, west):
        X.box(green, -R, R, 8.32, 8.44, 0, 1.0); X.box(dark, -R, R, 8.2, 8.33, 0, .78); X.box(red, -R, R, 8.02, 8.14, 0, .6); X.box(green, -R, R, 8.13, 8.21, 0, .84)
        repeat(leafg, X, -R, R, .29, lambda t, Y, s: Y.box(t, -.055, .055, 8.2, 8.32, .6, .99)); repeat(dark, X, -R, R, .29, lambda t, Y, s: Y.box(t, -.055, .055, 8.02, 8.13, .4, .7))
        repeat(p('#ffdca0', LIT), X, -R + .1, R - .1, .58, lambda t, Y, s: Y.box(t, -.03, .03, 8.115, 8.15, .7, .76))          # small lamps under the eave, one in every other bay of the rafters
        def row(t, Y, s):
            """One run of round cover tiles from the ridge to its boss at the eave."""
            loft(t, [[Y.P(.062 * math.cos(a), h + .068 * math.sin(a) + .005, d) for a in np.radians((-20, 30, 90, 150, 200))] for d, h in [(.02, 8.96)] + slope[1:] + [(1.14, 8.475)]])
        repeat(tile, X, -R + .03, R - .03, .232, row)
        repeat(p(soft('#c77a34')), X, -R + .03, R - .03, .232, lambda t, Y, s: (cone(t, Y, 0, 8.49, .07, 1.13, .035, 8), paint(t, Y, Polygon([(s / 2 - .055, 8.49), (s / 2 - .05, 8.43), (s / 2, 8.38), (s / 2 + .05, 8.43), (s / 2 + .055, 8.49)]), 1.13, .15)))
    sweep(tile, east, [(-R, -0), (R, 0)], [(-.1, 8.9), (.1, 8.9), (.1, 9.0), (.07, 9.03), (.07, 9.07), (.0, 9.12), (-.07, 9.07), (-.07, 9.03), (-.1, 9.0)])
    for e in (-1, 1): east.moved(turn=-90).relief(red, Polygon([(-d, h + .03) for d, h in slope[::-1]] + [(d, h + .03) for d, h in slope[1:]] + [(1.12, 8.3), (.6, 8.42), (0, 8.72), (-.6, 8.42), (-1.12, 8.3)]), e * CLEAR + .035, e * CLEAR - .035)

    # ---------------------------------------------------------------- the posts, that run up past the roof to a carved cloud-drum and a bud of white stone
    h = POST / 2
    for e in (-1, 1):
        c = e * (CLEAR + h); b4 = lambda g=0.: (-h - g, h + g, -e * 0 + -c - h - g, -c + h + g); q = lambda m, z0, z1, g=0.: F.block(m, (-h - g, h + g, c - h - g, c + h + g), z + z0, z + z1)
        q(post, .4, FOOT + .01); q(hang(p, worn + (1 if e < 0 else 2)), FOOT + .18, 9.02); q(pale, FOOT, FOOT + .05, .012); q(blue, FOOT + .05, FOOT + .13, .006); q(sky, FOOT + .13, FOOT + .19, .012)
        q(pale, 9.0, 9.05, .02); q(green, 9.05, 9.16, .01); q(leafg, 9.16, 9.2, .03); q(green, 9.2, 9.33, .02)
        q(stone, 9.33, 9.38, .06); q(stone, 9.38, 9.44, .03); q(stone, 9.44, 9.5, .05); ring = lambda r, w, t0=0., n=16: [F.O + F.B * (r * math.cos(a + t0)) + F.A * (c + r * math.sin(a + t0)) + UP * (z + w) for a in np.arange(n) * 2 * math.pi / n]
        loft(stone, [ring(.335, 9.49), ring(.325, 9.6), ring(.325, 10.08), ring(.36, 10.1), ring(.36, 10.15), ring(.335, 10.17), ring(.35, 10.2), ring(.35, 10.24)])
        for t in range(8):                                                                               # round the drum a knot of cloud and a smaller flower by turns
            X = F.wall(0, c, t * 45, z).moved(d=.318)
            if t % 2 == 0: [stem(stone, X, [(.0, 9.84 + s * .03), (o * .09, 9.84 + s * .05), (o * .12, 9.84 + s * .13), (o * .05, 9.84 + s * .17), (o * .02, 9.84 + s * .11)], [.045, .035], -.01, .045) for o in (-1, 1) for s in (-1, 1)]
            else: [leaf(stone, X, (0, w), (.07 * math.cos(a), w + .07 * math.sin(a)), .05, .0, .03) for w in (9.72, 9.98) for a in np.arange(4) * math.pi / 2]
        bud = [(.33, 10.24), (.335, 10.34), (.315, 10.44), (.265, 10.54), (.18, 10.63), (.08, 10.69)]; n = 24          # the bud, its petals twisting toward the tip
        v = [F.O + F.B * (r * (1 + .035 * (j % 2)) * math.cos(a)) + F.A * (c + r * (1 + .035 * (j % 2)) * math.sin(a)) + UP * (z + w) for i, (r, w) in enumerate(bud) for j in range(n) for a in [(j + 1.1 * i) * 2 * math.pi / n]]; v += [F.O + F.A * c + UP * (z + 10.72), F.O + F.A * c + UP * (z + 10.23)]; k = len(bud) - 1
        f = [x for i in range(k) for j in range(n) for x in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [x for j in range(n) for x in ((k * n + j, k * n + (j + 1) % n, len(v) - 2), ((j + 1) % n, j, len(v) - 1))]; stone.add(np.array(v), wind_outward(np.array(v), np.array(f)))
        # the plinth, and a drum-stone before and behind, its scrolls rolled one on another
        F.block(stone, (-1.05, 1.05, c - .74, c + .74), z - .6, z + .16); F.block(stone, (-1.0, 1.0, c - .69, c + .69), z + .16, z + .2); F.block(stone, (-.95, .95, c - .64, c + .64), z + .2, z + .44)
        scroll = [(0, 1.82), (.14, 1.84), (.25, 1.78), (.29, 1.66), (.25, 1.54), (.15, 1.47), (.28, 1.44), (.41, 1.34), (.47, 1.17), (.45, .98), (.36, .84), (.24, .78), (.36, .74), (.41, .66), (.36, .58), (.47, .56), (.47, .42), (0, .42)]
        for s, o in (('E', 1), ('W', -1)):
            X = F.wall(o * h, c, s, z); X.moved(turn=90).relief(granite, Polygon(scroll), .25, -.25)
            for t in (-1, 1):
                Y = X.moved(u=t * .25, turn=90 * (1 if t < 0 else -1)); g = 1 if t < 0 else -1
                for cx, cz, r in ((.17, 1.66, .1), (.25, 1.12, .19)): stem(granite, Y, [(g * (cx + r * (1 - .09 * i) * math.cos(-i * .75 + 1.2)), cz + r * (1 - .09 * i) * math.sin(-i * .75 + 1.2)) for i in range(9)], [.035, .03], 0, .03)
    glow = p('#ff3030' if posts == 'red' else '#2dff8a', LIT)                                            # a line of coloured light up the inner edge of each post
    for e in (-1, 1):
        for X in (east, west): X.box(glow, *sorted((e * (CLEAR - .03), e * (CLEAR + .012))), .5, FOOT - .55, h - .05, h + .015)
    return p.models(name)


def chinatown_gates(): return [m for g in GATES for m in gate(*g)]


def one(): return gate(*GATES[3])
