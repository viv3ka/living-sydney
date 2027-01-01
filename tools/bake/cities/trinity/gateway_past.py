"""What stood on the Gateway Building's ground before it: the college's tennis courts, its squash court, Stewart House and the old kindergarten.

Nothing of them survives, so nothing here is shared with cities/trinity/gateway.py but the college's frame, metres and levels. All were pulled down in
November and December 2014; the Gateway Building opened in 2016, and between the two the plot was a building site, which is not drawn.

  1938 to 1968  two grey courts in a wire fence, and the squash court at their south-east corner, its cement render mid grey with white trim,
                a dark plinth, and the college's arms in a panel over the door.
  1968 to 1978  the same, with the University Kindergarten (the Alice Paton Pre-School Centre) along the fence of Tin Alley: a wooden building, one floor, cream, part of the University's former Architecture School, moved here in the summer
                of 1967-68. The kindergarten had its east end, entered from Tin Alley, and the college three small rooms at the west.
  1978 to 2014  the same, the courts green in red surrounds and the render weathered to buff; and Stewart House (opened 9 April 1978), two floors of brown
                brick under a long slope to the north, which covers a balcony, and a short steep one to the south.

Rests on the dossier of the college's history gathered on 2 January 2027 (history-south; outside the repository):
  The squash court opened on 9 June 1938: the plate in Fleur-de-Lys, October 1938, gives its first colours, the trim, the slit's label and sill, and the arms. Its north and west sides were read through a solved camera from photograph MM 003065 (Trinity College Archive, 1958 or 1959), to 0.1 m among themselves and 3% in scale, and agree with
    a panorama of 21 November 2014 (Trinity College on Flickr); its plan is OpenStreetMap's of 2009 (ODbL), to 0.5 m, and the photo-map of 1945 has it there.
  The plans of Stewart House, the kindergarten and the later courts are OpenStreetMap's of 2009, to 0.5 m. Stewart House's form is from MM 001091, its opening, and its east end from the panorama.
  The kindergarten's date, origin and entrance are from the college's newsletter of June 1968, page 2, and James Grant's history of 1972, page 182; its north side is from the panorama, taken as it was
    being stripped.
Estimated: the squash court's east and south sides, taken to match the west and north; Stewart House's heights, from the people on its balcony, and everything on its south; the kindergarten's height,
the widths of its openings, and its south side but for there being a door near the east end; the shed's place and its date; when the courts were coloured and the render turned buff, put with 1978; the courts' ground of 1938, taken where it was mapped in 2009 (in 1945 it reached further north, over what are now Jeopardy's and the Evan
Burge Building's plots, so both are cut at a -82); the height of the fence, whose wire is left out.
Left out: a building of unknown height at b 41 to 49, a -88 to -100; the portable classrooms and the marquee of 2012, whose places and sizes are not known; the courts of the 1890s to 1938, which
were lines on the ground.
"""
import math
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.painted import GLASS
from cities.trinity.kit import Kit

G = 42.3                                                                # the ground at the squash court's door, m AHD
b0, b1, front, back, end = 107.8, 115.6, -103.1, -105.2, -120.2          # the squash court: its sides, its porch's front, the court's front and its far end


def squash(k, render, trim, plinth, mark):
    F = k.F; iron, glass, dark, pipe = k.c('#9ba0a2'), k.p('#39434b', GLASS), k.dark, k.c('#7c6f5c'); c = (b0 + b1) / 2; z = lambda h: G + h
    Q = (b0, b1, end + .4, back - .4); F.block(render, (b0, b1, end, back), G - 1, z(6.75)); F.block(plinth, (b0, b1, end, back), G - 1, z(.4), .06)
    k.gabled(iron, (b0 + .05, b1 - .05, end + .35, back - .35), z(6.8), z(8.4), 'a', over=.12)
    for i in range(6):                                                                         # rooflights down both slopes: the west one's are in the photographs
        a = -107.6 - 2.1 * i; s = math.atan2(1.6, 3.85)
        for sg in (-1, 1): W = F.wall(c, a, 'S' if sg > 0 else 'N'); W.relief(glass, Polygon([(.7, z(8.4 - .7 * .4156) + .02), (3.1, z(8.4 - 3.1 * .4156) + .02), (3.1, z(8.4 - 3.1 * .4156) + .1), (.7, z(8.4 - .7 * .4156) + .1)]), .3, -.3)
    out = Polygon([(-3.9, 6.7), (3.9, 6.7), (3.9, 6.95), (3.0, 6.95), (0, 8.55), (-3.0, 6.95), (-3.9, 6.95)]); cope = Polygon([(-4.02, 6.9), (-2.95, 6.9), (0, 8.48), (2.95, 6.9), (4.02, 6.9), (4.02, 7.08), (3.0, 7.08), (0, 8.7), (-3.0, 7.08), (-4.02, 7.08)])
    lift = lambda p: Polygon([(u, G + h) for u, h in p.exterior.coords])
    for side, a in (('N', back), ('S', end)):
        W = F.wall(c, a, side); W.relief(render, lift(out), 0, -.35); W.relief(trim, lift(cope), .1, -.45)
        W.box(dark, -.15, .15, z(6.3), z(7.15), -.1, .02); W.box(trim, -.42, .42, z(7.2), z(7.32), -.05, .1); [W.box(trim, *e, z(7.02), z(7.22), -.05, .09) for e in ((-.42, -.3), (.3, .42))]; W.box(trim, -.1, .1, z(7.32), z(7.5), -.05, .08); W.box(trim, -.3, .3, z(6.14), z(6.28), -.05, .09)
        for u in (-2.4, 0, 2.4): W.box(dark, u - .1, u + .1, z(5.68), z(5.84), -.1, .02)
    F.block(trim, (b0, b1, end, back), z(5.2), z(5.42), .09)
    for side, b, sg in (('W', b0, -1), ('E', b1, 1)):
        W = F.wall(b, 0, side)
        for a_, c_ in ((-109.2, -110.5), (-114.4, -115.1), (-119.3, -120.1)): u = sorted((sg * a_, sg * c_)); W.box(render, *u, z(.35), z(5.22), -.05, .12)
        u = sg * -109.85; W.box(pipe, u - .05, u + .05, z(.1), z(5.3), .1, .24); W.box(pipe, u - .16, u + .16, z(5.3), z(5.65), .02, .3); W.box(trim, *sorted((sg * -109.0, sg * -110.0)), z(6.62), z(6.72), 0, .14)
    F.block(trim, (b0, b1, end + .1, back - .1), z(6.72), z(6.9), .07); [F.block(k.dark, (b0 - .015, b1 + .015, a - .09, a + .09), z(6.0), z(6.16)) for a in (-107 - 2.3 * i for i in range(6))]          # the eaves' band, and vents under it
    # the porch: a low block the full width, its parapet stepped up over the door
    F.block(render, (b0, b1, back - .1, front - 1.3), G - 1, z(4.4)); F.block(render, (b0, 110.6, front - 1.35, front - .3), G - 1, z(4.4)); F.block(render, (112.75, b1, front - 1.35, front - .3), G - 1, z(4.4)); F.block(render, (110.5, 112.85, front - 1.35, front - .3), z(2.9), z(4.4))
    W = F.wall(c, front, 'N'); u = lambda b: c - b; door = rect(u(112.65), -1, u(110.7), 2.9); wins = [(113.8, 114.5), (108.9, 109.6)]
    face = Polygon([(-3.9, -1), (3.9, -1), (3.9, 4.4), (u(110.3), 4.4), (u(110.3), 5.05), (u(112.8), 5.05), (u(112.8), 4.4), (-3.9, 4.4)]).difference(door)
    for w0, w1 in wins: face = face.difference(rect(u(w1), 1.3, u(w0), 2.9))
    W.relief(render, Polygon([(x, G + y) for x, y in face.exterior.coords], [[(x, G + y) for x, y in r.coords] for r in face.interiors]), 0, -.35)
    W.box(trim, -3.95, 3.95, z(3.14), z(3.24), -.02, .05)
    for x0, x1, h in ((-4.0, u(112.8) + .05, 4.4), (u(110.3) - .05, 4.0, 4.4), (u(112.8) - .1, u(110.3) + .1, 5.05)): W.box(trim, x0, x1, z(h), z(h + .15), -.45, .1)
    for x in (u(112.8) - .1, u(110.3) - .05): W.box(trim, x, x + .15, z(4.42), z(5.1), -.43, .08)
    for side, b in (('W', b0), ('E', b1)): X = F.wall(b, (front + back) / 2, side); X.box(trim, -1.0, 1.05, z(4.4), z(4.55), -.4, .1)
    W.box(trim, u(112.65) - .3, u(110.7) + .3, z(2.9), z(3.12), -.1, .07); W.box(dark, u(112.55), u(110.8), z(.1), z(2.3), -1.34, -1.24)
    for w0, w1 in wins: W.relief(trim, Polygon([(x, G + y) for x, y in rect(u(w1) - .2, 1.1, u(w0) + .2, 3.05).exterior.coords], [[(x, G + y) for x, y in rect(u(w1), 1.3, u(w0), 2.9).exterior.coords]]), .06, -.05); W.box(glass, u(w1), u(w0), z(1.3), z(2.9), -.25, -.18); W.box(trim, u(w1), u(w0), z(2.07), z(2.13), -.2, -.12); W.box(trim, (u(w0) + u(w1)) / 2 - .03, (u(w0) + u(w1)) / 2 + .03, z(1.3), z(2.9), -.2, -.12)
    m = u((111.25 + 112.1) / 2); W.relief(trim, Polygon([(m - .55, z(3.55)), (m + .55, z(3.55)), (m + .55, z(4.75)), (m - .55, z(4.75))], [[(m - .36, z(3.74)), (m + .36, z(3.74)), (m + .36, z(4.56)), (m - .36, z(4.56))]]), .07, -.02)
    # in the panel the college's arms as it bore them before 1964, a chevron between three trefoils and no stars
    X = k.at(W, m); hw = .27; half = [(1, .95), (1.0, .6), (.9, .36), (.6, .15), (.3, .05), (0, 0)]; lo = z(3.8); at = lambda q, e=1: [(e * x * hw, lo + y * .7) for x, y in q]; sh = Polygon(at([(0, 1), (.5, .93), (.85, .94)] + half) + at(half[-2::-1] + [(.85, .94), (.5, .93)], -1)); X.relief(trim, sh, .03, -.02)
    X.relief(mark, Polygon(at([(0, .74), (1, .2), (1, -.02), (0, .52)]) + at([(1, -.02), (1, .2)], -1)).intersection(sh.buffer(-.02)), .05, .01)
    for x, y in ((-.5, .77), (.5, .77), (0, .27)): x, y = x * hw, lo + y * .7; X.relief(mark, unary_union([Polygon([(x + a + .034 * math.cos(t * math.pi / 3), y + c + .034 * math.sin(t * math.pi / 3)) for t in range(6)]) for a, c in ((0, .036), (-.038, -.012), (.038, -.012))] + [Polygon([(x - .012, y), (x - .02, y - .085), (x + .02, y - .085), (x + .012, y)])]).buffer(0).simplify(.001), .05, .01)
    X = F.wall(b0, -104.75, 'W'); X.box(trim, -.38, .38, z(2.28), z(3.12), -.05, .05); X.box(glass, -.25, .25, z(2.4), z(3.0), -.05, .07)


def courts(k, play, ground, lines):
    """Two courts side by side on one floor, 23.77 by 10.97 m each, fenced; the net posts, and no wire."""
    F = k.F; z = 42.2; q = (73.0, 105.7, -112.7, -82.0); F.block(ground, q, 41.3, z); a = -97.35; post, net = k.c('#8d9294'), k.c('#3c4144')
    for b in (82.1, 96.6):
        if play is not ground: F.block(play, (b - 5.9, b + 5.9, a - 12.4, a + 12.4), z - .1, z + .03)
        t = z + .03 if play is not ground else z; L = lambda x0, x1, y0, y1: F.block(lines, (b + x0, b + x1, a + y0, a + y1), t - .05, t + .03)
        for x in (-5.485, -4.115, 4.115, 5.485): L(x - .03, x + .03, -11.885, 11.885)
        for y in (-11.885, 11.885): L(-5.45, 5.45, y - .03, y + .03)
        for y in (-6.4, 6.4): L(-4.08, 4.08, y - .03, y + .03)
        L(-.03, .03, -6.37, 6.37)
        for x in (-6.4, 6.4): F.block(lines, (b + x - .05, b + x + .05, a - .05, a + .05), 41.5, z + 1.1)
        F.block(lines, (b - 6.35, b + 6.35, a - .02, a + .02), z + .95, z + 1.03); F.block(net, (b - 6.35, b + 6.35, a - .012, a + .012), z + .1, z + .95)
    for side in 'NSEW':
        x0, x1, y0, y1 = q; n = 9; run = [(x0 + (x1 - x0) * i / n, y1 if side == 'N' else y0) for i in range(n + 1)] if side in 'NS' else [(x1 if side == 'E' else x0, y0 + (y1 - y0) * i / n) for i in range(1, n)]
        for x, y in run: F.block(post, (x - .04, x + .04, y - .04, y + .04), 41.3, z + 3.0)
        r = (x0, x1, run[0][1], run[0][1]) if side in 'NS' else (run[0][0], run[0][0], y0, y1)
        for h in (1.5, 2.96): F.block(post, r, z + h, z + h + .05, .02)


def stewart(k):
    """Stewart House, and the lower part behind it."""
    F = k.F; brick, tile, fascia, white, glass, frame = k.c('#8b6c5b'), k.c('#7d7c7b'), k.c('#a79f90'), k.c('#e4e1d8'), k.p('#36424c', GLASS), k.c('#4a4a4b'); g = 41.65; z = lambda h: g + h
    b0, b1, a0, a1 = 59.1, 70.9, -91.5, -82.6; wall = a1 - 1.7; ridge = -88.9; W = F.wall(b1, 0, 'E'); R = lambda a: 6.4 - (a - ridge) * (6.4 - 5.05) / (a1 - ridge) if a > ridge else 6.4 - (ridge - a) * (6.4 - 4.2) / (ridge - a0)
    W.relief(brick, Polygon([(a0, g - 1), (wall, g - 1), (wall, z(R(wall) - .1)), (ridge, z(6.3)), (a0, z(4.1))]), 0, -(b1 - b0))
    W.relief(tile, Polygon([(a0 - .35, z(R(a0) - .33)), (a0 - .35, z(R(a0) - .12)), (ridge, z(6.58)), (a1 + .3, z(R(a1) + .12)), (a1 + .3, z(R(a1) - .06)), (ridge, z(6.35))]), .15, -(b1 - b0) - .15); W.box(fascia, a1 + .2, a1 + .32, z(R(a1) - .28), z(R(a1) + .05), -(b1 - b0) - .1, .1)
    F.block(fascia, (b0, b1, wall - .1, a1), z(2.55), z(2.8)); k.row(F.wall((b0 + b1) / 2, a1, 'N'), [-5.8 + .145 * i for i in range(81)], lambda X: X.box(white, -.012, .012, z(2.85), z(3.72), -.08, -.05))
    X = F.wall((b0 + b1) / 2, a1, 'N'); X.box(white, -5.9, 5.9, z(3.7), z(3.77), -.1, -.03); X.box(white, -5.9, 5.9, z(2.84), z(2.89), -.1, -.03)
    for u in (-5.8, -2.0, 2.0, 5.8): X.box(fascia, u - .07, u + .07, g - .5, z(5.05), -.22, -.08)
    for e, b in ((1, b0 + .05), (-1, b1 - .05)): [F.block(white, (b - .03, b + .03, wall, a1 - .03), z(h), z(h + .06)) for h in (2.84, 3.7)]
    X = F.wall((b0 + b1) / 2, wall, 'N')
    for lo, hi in ((.05, 2.2), (2.85, 4.95)):
        for u in (-4.2, -.4, 3.4): X.box(frame, u - 1.0, u + 1.0, z(lo), z(hi), -.1, .05); [X.box(glass, u + o - .43, u + o + .43, z(lo + .08), z(hi - .08), 0, .08) for o in (-.48, .48)]
    for side, b, sg in (('E', b1, 1), ('W', b0, -1)):                                          # the tall slot beside the ridge, its head following the roof
        Y = F.wall(b, 0, side); p = lambda a, h: (sg * a, z(h)); s0, s1 = -90.15, -89.15; Y.relief(frame, Polygon([p(s0, .2), p(s1, .5), p(s1, R(s1) - .25), p(s0, R(s0) - .25)]), .05, -.1); Y.relief(glass, Polygon([p(s0 + .09, .32), p(s1 - .09, .58), p(s1 - .09, R(s1) - .38), p(s0 + .09, R(s0) - .38)]), .09, -.1); Y.box(frame, *sorted((sg * s0, sg * s1)), z(2.6), z(2.8), 0, .12)
    F.block(brick, (59.0, 65.1, -97.8, a0 + .1), g - 1, z(2.6)); k.gabled(tile, (59.0, 65.1, -97.8, a0 - .02), z(2.6), z(3.5), 'a', over=.35); W = F.wall(62.05, -97.8, 'S'); W.relief(brick, Polygon([(-3.05, z(2.2)), (3.05, z(2.2)), (3.05, z(2.52)), (0, z(3.4)), (-3.05, z(2.52))]), .08, -.2)
    W = F.wall(65.1, -94.6, 'E'); W.box(frame, -1.2, 1.2, z(.9), z(2.1), -.1, .05); W.box(glass, -1.1, 1.1, z(1.0), z(2.0), 0, .08)


def kindergarten(k, shed):
    """The old kindergarten, a recreation building and last a music room; and the white shed north of it."""
    F = k.F; cream, iron, trim, glass, white = k.c('#d9cfb2'), k.c('#a3a8a8'), k.c('#f0ece0'), k.p('#39444d', GLASS), k.c('#eceeed'); g = 41.5; z = lambda h: g + h; q = (48.1, 71.6, -112.8, -102.7)
    F.block(cream, q, g - 1.2, z(2.75)); k.gabled(iron, q, z(2.75), z(3.9), 'b', over=.5); m = (q[2] + q[3]) / 2; h = (q[3] - q[2]) / 2
    for side, b in (('E', q[1]), ('W', q[0])): F.wall(b, m, side).relief(cream, Polygon([(-h, z(2.3)), (h, z(2.3)), (h, z(2.72)), (0, z(3.82)), (-h, z(2.72))]), .08, -.15)
    W = F.wall(60, q[3], 'N')
    for b, hw, lo, hi, n in ((68.2, 1.0, .1, 2.2, 2), (65.0, .45, .1, 2.1, 1), (60.5, 2.1, .95, 2.15, 4), (56.4, .4, 1.5, 2.15, 1), (54.9, .4, 1.5, 2.15, 1), (52.4, .42, .9, 2.2, 1), (50.4, .42, .9, 2.2, 1)):
        u = 60 - b; W.box(trim, u - hw - .08, u + hw + .08, z(lo - .06), z(hi + .08), -.1, .05); [W.box(glass, u - hw + 2 * hw * i / n + .03, u - hw + 2 * hw * (i + 1) / n - .03, z(lo), z(hi), 0, .08) for i in range(n)]
    W = F.wall(60, q[2], 'S'); W.box(trim, 8.0, 9.1, z(.02), z(2.2), -.1, .05); W.box(k.c('#7d8a80'), 8.1, 9.0, z(.05), z(2.1), 0, .08); W.box(iron, 7.7, 9.4, z(2.3), z(2.38), -.1, .9)          # the kindergarten's own door, towards Tin Alley
    if not shed: return
    s = (60.0, 66.0, -101.2, -98.2); F.block(white, s, g - .5, z(2.05)); k.gabled(white, s, z(2.05), z(2.5), 'b', over=.05)


def first(k):
    """The squash court in its first colours, and the grey courts."""
    grey = k.c('#83827d'); squash(k, k.c('#a09f9a'), k.c('#efede6', .1), k.c('#5c5a56'), k.c('#77756f')); courts(k, grey, grey, k.c('#eeeeea'))


def courts_1938(): k = Kit(); first(k); return k.out('The squash court and tennis courts')


def courts_1968(): k = Kit(); first(k); kindergarten(k, False); return k.out('The squash court, tennis courts and University Kindergarten')


def courts_1978():
    k = Kit(); squash(k, k.c('#b59d72'), k.c('#d3c4a2'), k.c('#8a8072'), k.c('#a08a66')); courts(k, k.c('#5f8a72'), k.c('#a4584e'), k.c('#eeeeea')); stewart(k); kindergarten(k, True); return k.out('The squash court, Stewart House and the old kindergarten')


PAST = [(1938, 1968, courts_1938, 'the squash court and two tennis courts'), (1968, 1978, courts_1968, 'the same, with the University Kindergarten'), (1978, 2014, courts_1978, 'the same, with Stewart House')]
