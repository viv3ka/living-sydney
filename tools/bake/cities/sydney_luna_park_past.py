"""The gate of Luna Park, Milsons Point, through the years: what it was in each, and Martin Sharp's face of 1973 with the painting on its back.

  1935 to 1960: five faces, each drawn from one photograph, in the chart "The many faces of Luna Park Sydney" that Viveka supplied, which dates them 1935, 1938, 1948, 1958 and
        1968. A second chart of the same photographs, credited to the Daily Telegraph, gives the years the faces were made: 1935, 1938, 1947, the late 1950s, 1960, 1973, 1982 and 1995. (1935 from a full print of the same photograph, which Viveka found with a newspaper article of that year.) All are black and white, taken from the street to the right: GUESS, every colour; levels are read by the
        plinth and the arch, good to about 0.4 m, and the swell of each face is a likeness.
  1935  Rupert Browne's, called Mr Moon: gaunt, arched brows, great dark eyes, a lip that turns down, rays like broad blades in two rows. The print shows the spires in bare, crinkled sheet metal, the plinths as pale as the walls, and lanterns of
        black iron.
        A rolled ridge runs right round each eye, the lower lid much the shallower; the brows are a pair; the fold from nose to cheek starts steep and flattens as it passes under the cheek.
        In no year is that fold a painted line (Viveka): it is the shadow of the cheek, so here it is modelled (`crease`), in Sharp's years too, though his printed cut-out draws it in dots.
  1938  Made over by Browne: eyes remodelled narrow, the brow on the viewer's right arched higher, three arches hung upside down between the brows, shadowed lids, a bowed lip, a dark fringe behind.
  1947  Made over after a fire in the neon damaged the left spire, which the photograph of 1948 shows in scaffolding (not drawn): pale, long in the nose, brows drawn in three lines.
  1958  By then sagged out of shape: eyes squeezed narrow, cheeks fallen, thick brows and a black mane. When it was painted so is not known: the year is the photograph's.
  1960  Arthur Barton's, the first to smile, after pictures of Old King Cole: round eyes, their shadow stopping short of the brows, a broad nose, a full upper lip. From the photograph of 1968.
  The towers by the same chart: no HA HA on the plinths before Sharp's years; no drops between the brackets before Barton's; poles behind the letters in 1958, 1968 and 1978, two of them with
        flags in the last two; corners chequered light and dark in 1978 and 1988, and rows of a small W up the strips between in 1978.
  1973  Martin Sharp paints the face as a pop art clown. Drawn from a printed cut-out of it that Viveka supplied: white skin, red
        brows, blue lids, eyes ringed in yellow and red, halftone shading, red and yellow rays. "View of Luna Park from Dawes Point
        (30685305256)" (Michael Cassimaty, 1975, Wikimedia Commons, in black and white) shows it in place: the same brows, eyes, mark
        on the forehead and spots on the cheeks, rays by turns light and dark, the spires still up, and the letters of LUNA PARK standing upright on the arch. Modelled on today's head, whose
        proportions it nearly has. The towers' colours then are not known: GUESS, today's, with the chequers in cream and blue.
        On the back of the panel, toward the park, Sharp's eye in the sun, from a picture Viveka supplied, and on her word that it
        was there in his years. Redrawn here from its geometry and simplified, filled out to the panel's shape: GUESS, how it was cropped.
  1979  The spires, unsound, come off the towers. The park shuts in June, after the Ghost Train fire.
  1982  The face, decayed, is made again in fibreglass after Sharp's. "Luna Park Sydney circa 1982" (Wikimedia Commons) shows it lit,
        between towers that end in plain boxes, their corner lanterns gone, and the letters radiating with the arch, as in no other years. Drawn as the face of 1973, without the painting behind: GUESS, that the new one lacked it.
  1988  The park shuts again and the gate is taken down. The face of 1982 goes to the Powerhouse Museum in 1994.
  1995  Today's gate, finished that January; its face was made in 1993.

Dates are Wikipedia's ("Luna Park Sydney", citing Sam Marshall's history of the park) and, for 1995, the State Heritage Register's.
"""
import math
from shapely import affinity
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as rect
from cities.painted import ellipse, LIT, SMOOTH
from cities.sydney_luna_park import gate, cut, G, TOWERS
from cities.painted import Wall
from cities.rides import spaced, rings
from pictures import Canvas, Place

PAST = [(1935, 1938, lambda: gate(1935), "Rupert Browne's face"), (1938, 1947, lambda: gate(1938), 'the same made over'), (1947, 1958, lambda: gate(1947), 'made over again after the fire'),
        (1958, 1960, lambda: gate(1958), 'sagging'), (1960, 1973, lambda: gate(1960), "Arthur Barton's face"), (1973, 1979, lambda: gate(1973), "Martin Sharp's face, his painting on its back"),
        (1979, 1982, lambda: gate(1979), 'the same, its towers without their spires'), (1982, 1988, lambda: gate(1982), "the fibreglass face made after Sharp's")]
SINCE = 1995

SKIN, RED, BLUE, YELLOW, INK, TEETH, DOT = '#f3f0e7', '#c5271f', '#2b4c9c', '#efbb27', '#17161a', '#f7f5ee', '#4b4a4c'


def _surface(S):
    """How far one of the old plaster faces stands out at (u, w), from its measures S: bone, nose, eyes, cheeks, lip, and the unevenness of the plaster."""
    from cities.sydney_luna_park import crease
    step = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); nb, nw, nh = S['nose']; ex, ey = S['eyes'][:2]; cx, cy, cr, ch = S['cheek']; mw, mh = S['muzzle']
    def F(u, w):
        u, w = np.asarray(u, 'f8'), np.asarray(w, 'f8'); a = np.abs(u); soft = lambda cu, cw, p, q, h: h * np.exp(-((a - cu) / p) ** 2 - ((w - cw) / q) ** 2); cap = lambda cu, cw, p, q, h, k=1.3: h * np.clip(1 - ((a - cu) / p) ** 2 - ((w - cw) / q) ** 2, 0, 1) ** k
        return (.3 + 1.95 * np.sqrt(np.clip(1 - (u / 4.55) ** 2 - (np.maximum(w - 6.4, 0) / 3.95) ** 2, 0, 1)) + (.25 + nh * step((7.9 - w) / 3.0)) * np.exp(-(u / (.42 + .13 * nw * np.clip(7.8 - w, 0, 3.2))) ** 2) * step((8.3 - w) / .9) * step((w - nb) / .45)
                + cap(0, nb + .6, .8 * nw, .62, .4) + cap(.95 * nw, nb + .57, .55 * nw ** .5, .5, .5) + soft(2.0, ey + 1.15, 1.5, .38, .38) - soft(ex, ey, 1.2, .8, S.get('socket', .55)) + soft(cx, cy, cr, cr * .8, ch) + soft(0, mw, 2.3, .6, mh)
                + sum(crease(a, w, *q) for q in S['folds']) + S['rough'] * (np.sin(3.3 * u + 1.9 * w) * np.sin(2.7 * w - 1.1 * u + .7) + np.sin(5.9 * u - 2.3 * w + 2) * np.sin(4.7 * w + 1.9 * u) + .8 * np.sin(8.3 * w + 3.1 * u) * np.sin(7.1 * u - 1.3)))
    return F


# The five faces before Sharp's, in metres across (to the right of someone looking) and above the boardwalk. `eyes`: half the distance between them, their level, half width, how far
# the upper and lower lids open, the iris; `nose`: its foot, width and height; brows and lip as outlines, the left brow the right one's mirror unless given. Every colour is a guess.
FACES = {
    1935: dict(skin='#dccdb2', rough=.055, nose=(4.25, 1.0, 1.15), cheek=(3.15, 5.7, .9, .32), muzzle=(3.6, .3), folds=[([(1.1, 5.45), (1.28, 5.1), (1.58, 4.8), (2.02, 4.5), (2.55, 4.22), (3.2, 3.95)], .34, .22)],
               eyes=(2.08, 6.98, 1.2, .88, .42, .6, '#4a3a30'), rim=.34, tilt=.1, socket=.6,
               brow=[(.58, 7.9), (1.0, 8.42), (1.55, 8.82), (2.2, 8.97), (2.85, 8.84), (3.5, 8.42), (3.44, 8.16), (2.85, 8.46), (2.2, 8.57), (1.6, 8.42), (1.14, 8.1), (.8, 7.72)],
               lip=[(3.45, 2.35), (3.3, 2.9), (2.6, 3.28), (1.6, 3.58), (.7, 3.78), (0, 3.72), (-.7, 3.8), (-1.7, 3.56), (-2.7, 3.2), (-3.4, 2.75), (-3.62, 2.1), (-3.3, 2.5), (-2.6, 2.82), (-1.3, 2.98), (0, 3.0), (1.3, 2.98), (2.6, 2.85), (3.15, 2.6)],
               teeth=(12, .74, 0), lines=[], rays='slim'),
    1938: dict(skin='#cfae8c', rough=.035, nose=(4.3, 1.15, 1.2), cheek=(3.0, 5.1, .95, .42), muzzle=(3.75, .28), folds=[([(1.28, 5.05), (1.55, 4.7), (2.1, 4.48), (2.8, 4.46), (3.5, 4.75)], .22, .16), ([(3.45, 3.3), (3.72, 3.2), (3.9, 2.75)], .1, .12, .3)],
               eyes=(2.1, 6.72, 1.32, .28, .26, .42, '#2e2420'), rim=.16, tilt=.06, shade='#6e5145',
               brow=[(.46, 7.3), (.72, 8.05), (1.25, 8.78), (2.05, 9.14), (2.85, 8.82), (3.5, 7.8), (2.8, 8.46), (2.05, 8.78), (1.4, 8.44), (.95, 7.8), (.7, 7.25)],
               left=[(.46, 7.3), (.75, 7.92), (1.35, 8.4), (2.1, 8.6), (2.85, 8.4), (3.5, 7.8), (2.8, 8.06), (2.1, 8.24), (1.45, 8.04), (.98, 7.68), (.7, 7.25)],
               lip=[(3.75, 2.6), (2.9, 2.95), (1.9, 3.3), (.95, 3.52), (.35, 3.36), (0, 3.14), (-.35, 3.36), (-.95, 3.52), (-1.9, 3.3), (-2.9, 2.95), (-3.75, 2.6), (-2.6, 2.72), (-1.3, 2.84), (0, 2.8), (1.3, 2.84), (2.6, 2.72)],
               teeth=(14, .58, 0), lines=[], sag=((8.3, .62, .3), (8.0, .42, .2), (7.76, .26, .12)), rays='fringe'),
    1947: dict(skin='#efdfcb', rough=.012, nose=(3.95, 1.1, 1.6), cheek=(2.95, 5.3, 1.05, .5), muzzle=(3.4, .3), folds=[([(1.35, 4.95), (1.55, 4.55), (2.0, 4.22), (2.7, 4.05), (3.3, 4.15)], .22, .14)], eyes=(2.1, 6.85, 1.2, .45, .42, .5, '#7c8a90'), shade='#c9a593', triple=True,
               brow=[(.45, 7.45), (.85, 8.25), (1.5, 8.85), (2.25, 9.05), (3.0, 8.75), (3.6, 7.95), (2.95, 8.42), (2.25, 8.68), (1.6, 8.5), (1.05, 7.98), (.7, 7.4)],
               lip=[(3.8, 2.45), (2.7, 2.78), (1.7, 3.06), (.9, 3.28), (.3, 3.12), (0, 2.92), (-.3, 3.12), (-.9, 3.28), (-1.7, 3.06), (-2.7, 2.78), (-3.8, 2.45), (-2.6, 2.4), (-1.3, 2.46), (0, 2.42), (1.3, 2.46), (2.6, 2.4)], teeth=(10, .85, .1), lines=[], rays='slits'),
    1958: dict(skin='#dfc4a4', rough=.05, nose=(3.75, 1.55, .95), cheek=(3.0, 4.85, 1.05, .72), muzzle=(2.95, .6), folds=[([(1.6, 4.75), (1.9, 4.35), (2.5, 4.02), (3.2, 3.95), (3.9, 4.2)], .3, .22), ([(.95, 6.0), (1.5, 5.84), (2.1, 5.8), (2.8, 5.88), (3.4, 6.1)], .05, .14, .4)], eyes=(2.15, 6.6, 1.25, .2, .26, .42, '#231b18'), shade='#a77f68',
               brow=[(.62, 7.62), (.75, 8.1), (1.5, 8.52), (2.4, 8.55), (3.3, 8.0), (3.35, 7.72), (2.4, 7.95), (1.5, 7.92), (.85, 7.58)],
               lip=[(3.95, 2.95), (3.3, 2.62), (2.2, 2.42), (1.1, 2.34), (0, 2.38), (-1.1, 2.34), (-2.2, 2.42), (-3.3, 2.62), (-3.95, 2.95), (-3.5, 2.3), (-2.2, 2.02), (0, 1.92), (2.2, 2.02), (3.5, 2.3)], teeth=(14, .4, 0),
               lines=[[(3.3, 6.7), (4.0, 7.0)], [(3.35, 6.55), (4.05, 6.6)], [(3.3, 6.4), (3.95, 6.2)]], rays='hair'),
    1960: dict(skin='#ecc3a4', rough=.012, nose=(3.85, 1.4, 1.2), cheek=(2.9, 4.9, 1.0, .68), muzzle=(3.05, .55), folds=[([(1.5, 4.75), (1.75, 4.3), (2.25, 4.02), (3.0, 3.95), (3.8, 4.15)], .28, .2)], lid=.42, eyes=(2.05, 6.55, 1.05, .74, .58, .56, '#3c4a58'), shade='#8f6a5c', blush='#d98a80',
               brow=[(.55, 7.5), (.8, 8.05), (1.45, 8.62), (2.2, 8.82), (3.0, 8.45), (3.2, 8.15), (2.2, 8.36), (1.5, 8.1), (.95, 7.48)],
               lip=[(3.95, 3.05), (3.2, 2.72), (2.2, 2.6), (1.2, 2.72), (.5, 2.62), (0, 2.42), (-.5, 2.62), (-1.2, 2.72), (-2.2, 2.6), (-3.2, 2.72), (-3.95, 3.05), (-3.55, 2.35), (-2.2, 2.06), (0, 1.98), (2.2, 2.06), (3.55, 2.35)], teeth=(14, .46, 0), lines=[], rays='night')}


def rounded(pts):
    """An outline drawn as a curve through its points."""
    return Polygon(np.round(spaced(np.array(pts, 'f8'), .19, True)[0], 3)).buffer(0).simplify(.006)


def plaster_face(W, p, top, year):
    """One of the faces before Sharp's, and what stands behind it."""
    S = FACES[year]; F = _surface(S); on = lambda d: (lambda u, w: F(u, w) + d); N = .18; HAIR, TOOTH = '#211c1a', '#ece4cf'; A, B, C = 4.3, 3.05, 7.2; skin_ = S['skin']
    head = LineString([(A * math.cos(t), C + B * math.sin(t)) for t in np.linspace(-.12, math.pi + .12, 200)])
    def spikes(n, col, width, short, d, col2=None, every=1, out=4.45, reach=99):
        """Rays from the head toward the arch, each ending `short` of it."""
        for i in range(n):
            b = np.array(head.interpolate((i + .5) / n, True).coords[0]); v = b - (0, 6.3); v /= np.hypot(*v); q = np.array([-v[1], v[0]]); L = min(9.0, reach)
            while L > .3 and (abs(b[0] + v[0] * L) > out or b[1] + v[1] * L > float(top(min(4.4, abs(b[0] + v[0] * L)))) - short[i % len(short)]): L -= .05
            tip = b + v * L; r = b - v * .4; z = d + .05 * (i % 2); W.relief(p(col), Polygon([r - q * width, r + q * width, tip]), z, .2)
            if col2 and i % every == 0: W.relief(p(col2), Polygon([r - q * width * .3, r + q * width * .3, tip - v * .1]), z + .06, z - .1)
    def mane(h, col, n):
        """Hair in a band round the head, h deep, its edge in points."""
        pts, arc = [], np.linspace(0, 1, 2 * n + 1)
        for k, t in enumerate(arc): b = np.array(head.interpolate(t, True).coords[0]); v = b - (0, 6.3); v /= np.hypot(*v); q = b + v * (h * (1.0 if k % 2 else .72)); pts.append((float(np.clip(q[0], -4.5, 4.5)), float(q[1])))
        inner = [tuple(head.interpolate(t, True).coords[0]) for t in arc[::-1]]; W.relief(p(col), Polygon(pts + [(x * .9, 6.3 + (w - 6.3) * .9) for x, w in inner]).buffer(0), .5, .2)
    k = S['rays']
    if k == 'slim': spikes(25, '#8f7a4e', .33, (.9,), .44); spikes(24, '#b79d63', .36, (.12, .4), .52, '#e9d9a6')          # broad blades in two rows, touching at the root, a line of bulbs up each
    elif k == 'fringe': mane(2.1, '#2b2320', 27); spikes(23, '#8a7860', .06, (.1,), .56)
    elif k == 'slits': spikes(25, '#8d7c66', .2, (.5,), .5, '#eadfc4'); spikes(25, '#4a3d33', .035, (.15,), .62)
    elif k == 'hair': spikes(21, '#2a211d', .2, (.45,), .5); mane(1.55, '#1d1715', 40)
    else: spikes(41, '#e6dcc0', .07, (.9, 1.35), .5); mane(1.3, '#171313', 44)
    foot = [(4.25, 1.9), (4.0, .9), (3.75, 1.1)] if year < 1958 else [(4.35, 1.9), (4.15, -.8), (3.6, -.8), (3.5, 1.3)]; lip = np.array(S['lip'])
    side = [(4.3, C), (4.42, 6.0), (4.45, 4.4), (4.4, 3.0)] + foot; w0 = float(lip[:, 1].min()); mid_ = float(np.interp(0, *np.array(sorted((u, w) for u, w in S['lip'] if w < np.interp(abs(u), (0, 4), (3.05, 2.7)) and w < 3.05)).T))
    gape = [(3.5, w0 + .1), (3.1, mid_ - .1), (1.5, mid_ + .05)]
    skin = Polygon([(-A * math.cos(t), C + B * math.sin(t)) for t in np.linspace(.05, math.pi - .05, 41)] + side + gape + [(-u, w) for u, w in gape[::-1]] + [(-u, w) for u, w in side[::-1]]).buffer(0)
    W.relief(p(skin_, SMOOTH), cut(skin, [q[0] for q in S['folds']], N), F, .05); W.prism(p(skin_), [(-3.5, .25), (3.5, .25), (3.5, 1.3), (-3.5, 1.3)], 3.2, 9.6, taper=.5)          # and a plain core for the distance
    line = lambda pts, r, col, d=.1: [W.relief(p(col), LineString([a, b]).buffer(r, quad_segs=1).simplify(.004), on(d), on(-.2), N) for a, b in zip(pts, pts[1:])]
    for e in (-1, 1):
        ear = Polygon([(e * 4.15, 5.6), (e * 4.4, 5.5), (e * 4.5, 6.2), (e * 4.5, 7.2), (e * 4.3, 7.6), (e * 4.05, 7.3)]); W.relief(p(skin_), ear, .9, .3)
        m = lambda pts: [(e * u, w) for u, w in pts]; ex, ey, a, hi, lo, ir, icol = S['eyes']; c = e * ex; cw = ey + (.06 * e if 'tilt' not in S else 0); brow = m(S['left'] if e < 0 and 'left' in S else S['brow'])
        if 'blush' in S: W.relief(p(S['blush'], SMOOTH), ellipse(e * 2.95, 4.95, .85, .7, 20), on(.05), on(-.2), N)
        if 'lid' in S:                                                                 # paint round the eye, stopping short of the brow
            W.relief(p(S['shade'], SMOOTH), Polygon([(c + 1.3 * a * math.cos(t), cw + ((hi + S['lid']) if math.sin(t) > 0 else lo + .2) * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 32, endpoint=False)]), on(.05), on(-.2), N)
        elif 'shade' in S:                                                             # paint between the brow and the eye
            lid = rounded(brow).union(Polygon([(c + 1.28 * a * math.cos(t), cw + (1.0 if math.sin(t) > 0 else .62) * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 24)])).convex_hull.buffer(-.2).buffer(.2, quad_segs=3).simplify(.01).intersection(rect(-4.1, cw - .8, 4.1, 9.2)); W.relief(p(S['shade'], SMOOTH), lid, on(.05), on(-.2), N)
        W.relief(p(HAIR, SMOOTH), rounded(brow), on(.12), on(-.2), N)
        if S.get('triple'):                                                            # two pale strokes along the brow
            n_ = len(brow) // 2; mid = [((brow[i][0] + brow[-1 - i][0]) / 2, (brow[i][1] + brow[-1 - i][1]) / 2) for i in range(1, n_)]; line(mid, .035, '#d8c4b0', .17)
        d0, d1 = float(F(c - a * .9, cw)), float(F(c + a * .9, cw)); E = lambda z: (lambda u, w: d0 + (d1 - d0) * (np.asarray(u) - c + a * .9) / (1.8 * a) + .12 + .22 * np.clip(1 - ((np.asarray(u) - c) / (a + .05)) ** 2 - ((np.asarray(w) - cw) / .8) ** 2, 0, 1) + z)
        eye = lambda g: Polygon([(c + (a + g) * math.cos(t), cw + (S['tilt'] * (a + g) * e if 'tilt' in S else -.04 * e * a) * math.cos(t) + ((hi + g * .9) if math.sin(t) > 0 else -(lo + g * .8)) * abs(math.sin(t)) ** 1.15) for t in np.linspace(0, 2 * np.pi, 30, endpoint=False)])
        if 'rim' in S:                                                                 # the lids: a rolled ridge right round the eye
            k = S['rim']; ring = [(0, -.7), (0, .06), (.12, .4), (.38, .62), (.7, .45), (.95, .05), (1, -.7)]; es = [np.array(eye(g * k).exterior.coords)[:-1] for g, _ in ring]
            R_ = np.stack([W.P(q[:, 0], q[:, 1], E(0)(q[:, 0], q[:, 1]) - .02 + (z * k if z > 0 else z)) for q, (_, z) in zip(es, ring)], 1); rings(p(skin_, SMOOTH), R_, True)
        else: W.relief(p(skin_, SMOOTH), eye(.3), E(-.02), E(-.7), N)
        W.relief(p(HAIR), eye(.118 if 'rim' not in S else .03), E(.03), E(-.6), N); white = eye(0) if hi < .8 else eye(-.03).intersection(affinity.translate(eye(-.03), 0, -.1 * hi)); W.relief(p('#e6dfce', LIT), white, E(.08), E(-.5), .22)
        x, y = c - .05, cw + .08; iris = eye(-.02).intersection(ellipse(x, y, ir, ir, 26)); W.relief(p(icol), iris, E(.13), E(-.3), N)
        for t in np.linspace(0, 2 * np.pi, 18, endpoint=False):                        # pale flecks in the iris, round the pupil
            o, v = np.array([x, y]), np.array([math.cos(t), math.sin(t)]); q = np.array([-v[1], v[0]]) * .03; ray = Polygon([o + v * ir * .53 - q, o + v * ir * .53 + q, o + v * ir * .92])
            if iris.contains(ray): W.relief(p('#b3a48c', LIT), ray, E(.17), E(-.2))
        pupil = eye(-.03).intersection(ellipse(x, y, ir * .47, ir * .47, 16)); W.relief(p('#0c0a0a'), pupil, E(.18), E(-.2)); W.relief(p('#f4efe2', LIT), ellipse(x - ir * .2, min(y + ir * .22, cw + hi - .12), ir * .12, ir * .12, 8), E(.23), E(-.1))
        for l in S['lines']: line(m(l), .045, '#5e4a3c')
        if 'rim' not in S: line([(c + e * x_, cw - lo - .1 - .36 * math.cos(x_ * 1.2)) for x_ in np.linspace(-1.1, 1.1, 8)], .028, '#a08a70')
        W.relief(p('#3a211c'), ellipse(e * .62 * S['nose'][1], S['nose'][0] + .25, .3, .13, 10), on(.05), on(-.3))
    for w_, h, drop in S.get('sag', ()): line([(h * x, w_ - drop * math.cos(x * math.pi / 2)) for x in np.linspace(-1, 1, 9)], .04, '#5e4a3c')         # arches hung upside down between the brows
    n, L, gap = S['teeth']; wide = 6.4 / n; low = rounded(S['lip'])
    under = lambda u: min(w for w in (float(q[1]) for q in np.array(low.intersection(LineString([(u, 0), (u, 9)])).coords)))
    W.relief(p('#7c1f1b', SMOOTH), low, lambda u, w: F(u, w) + .16, on(-.4), N)
    for i in range(n):                                                                 # teeth, no two quite alike; those of 1947 with gaps
        u = (i - (n - 1) / 2) * wide; h = wide * (.45 - .04 * (i % 3 == 1) - gap * (i % 2)); w = under(u) + .03; t = L * (1 - .06 * abs(u)) + .05 * (i % 2); d = float(F(u, 3.15)) - .05; W.relief(p(TOOTH, LIT), Polygon([(u - h, w + .1), (u - h, w - t + .1), (u - h * .6, w - t), (u + h * .6, w - t), (u + h, w - t + .1), (u + h, w + .1)]), d, d - .25)


def sharp_face(W, p, F, on, N, skin, lower):
    """Sharp's face on the head `skin` whose surface is F: flat colour, black line and halftone dots."""
    from cities.sydney_luna_park import crease
    fold = [(1.5, 4.75), (1.72, 4.25), (2.2, 3.9), (2.9, 3.75), (3.7, 3.95)]; F0 = F; F = lambda u, w: F0(u, w) + crease(np.abs(u), w, fold, .2, .16); on = lambda d: (lambda u, w: F(u, w) + d)
    def line(pts, r=.045, col=INK, lift=.1):
        for a, b in zip(pts, pts[1:]): W.relief(p(col), LineString([a, b]).buffer(r, quad_segs=1).simplify(.004), on(lift), on(-.15), N)
    def dots(area, pitch, size, col, lift=.1):
        """A halftone: dots on a slanted grid, each as large as size(u, w) says."""
        x0, w0, x1, w1 = area.bounds; n = 0
        for j, w in enumerate(np.arange(w0, w1, pitch * .87)):
            for u in np.arange(x0 + (j % 2) * pitch / 2, x1, pitch):
                r = size(u, w)
                if r > .018 and area.contains(Point(u, w)): W.relief(p(col), Polygon([(u - r, w), (u, w - r), (u + r, w), (u, w + r)]), on(lift), on(-.1))
    W.relief(p(SKIN, SMOOTH), cut(skin, [fold], N), F, .1)
    top = [(4.02 * math.cos(t), 7.7 + 2.9 * math.sin(t)) for t in np.linspace(.06, math.pi - .06, 30)]; q = [(u * .985, 7.7 + (w - 7.7) * .985) for u, w in top]
    for a, b in zip(q, q[1:]): W.relief(p(INK), LineString([a, b]).buffer(.05, quad_segs=1).simplify(.004), on(.06), on(-.3))                              # the hairline
    for e in (-1, 1):
        ear = Polygon([(e * 4.0, 5.2), (e * 4.2, 5.05), (e * 4.42, 5.5), (e * 4.5, 6.6), (e * 4.5, 7.3), (e * 4.35, 7.65), (e * 4.1, 7.6), (e * 3.95, 7.2)]); W.relief(p(SKIN), ear, .95, .3)
        for a, b in zip([(4.14, 5.6), (4.3, 6.1), (4.38, 7.0), (4.25, 7.4), (4.12, 7.2)], [(4.3, 6.1), (4.38, 7.0), (4.25, 7.4), (4.12, 7.2), (4.2, 6.6)]): W.relief(p(INK), LineString([(e * a[0], a[1]), (e * b[0], b[1])]).buffer(.03, quad_segs=1).simplify(.004), 1.0, .7)
        m = lambda pts: [(e * u, w) for u, w in pts]; c = e * 2.02
        # the brow: blunt at the nose, drawn out to a point, red in a black line
        brow = [(.62, 8.02), (.66, 8.38), (1.1, 8.62), (1.75, 8.72), (2.4, 8.56), (2.9, 8.2), (3.18, 7.78), (2.75, 8.06), (2.2, 8.3), (1.7, 8.36), (1.15, 8.26), (.8, 8.06)]
        W.relief(p(INK), Polygon(m(brow)).buffer(.055, join_style='mitre').simplify(.004), on(.06), on(-.2), N); W.relief(p(RED, SMOOTH), Polygon(m(brow)), on(.12), on(-.2), N)
        # the lid: blue, darkening through halftone toward the lashes
        lid = Polygon([(c + 1.34 * math.cos(t), 6.62 + 1.32 * math.sin(t)) for t in np.linspace(-.05, math.pi + .05, 19)]); W.relief(p(BLUE, SMOOTH), lid, on(.1), on(-.2), N); dots(lid.buffer(-.1), .17, lambda u, w: .012 + .065 * np.clip((7.75 - w) / 1.0, 0, 1), '#14244f', .15)
        # the eye: a red rim, white, then yellow, red and blue rings about a dotted middle, on a plane of its own
        d0, d1 = float(F(c - .9, 6.55)), float(F(c + .9, 6.55)); E = lambda z: (lambda u, w: np.maximum(d0, d1) * .5 + .5 * (d0 + (d1 - d0) * (np.asarray(u) - c + .9) / 1.8) + .2 + z)
        almond = lambda a, hi, lo: Polygon([(c + a * math.cos(t), 6.52 + (hi if math.sin(t) > 0 else lo) * abs(math.sin(t)) ** 1.25 * (1 if math.sin(t) > 0 else -1)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)])
        W.relief(p(INK), almond(1.36, .86, .74), E(-.04), E(-.6)); W.relief(p(RED), almond(1.27, .7, .66), E(0), E(-.5)); W.relief(p('#fbfaf4', LIT), almond(1.0, .5, .46), E(.05), E(-.4))
        for r, col, z in ((.56, RED, .09), (.5, YELLOW, .13), (.37, RED, .17), (.32, '#3f77bd', .21)): W.relief(p(col, LIT if col != RED else None), ellipse(c, 6.52, r, r, 18), E(z), E(-.1))
        for j in range(-3, 4):
            for i in range(-3, 4):
                u, w = c + (i + .5 * (j % 2)) * .09, 6.52 + j * .078; r = .026 + .02 * np.clip((6.62 - w) / .25, 0, 1)
                if np.hypot(u - c, w - 6.52) < .26: W.relief(p('#142a63'), Polygon([(u - r, w), (u, w - r), (u + r, w), (u, w + r)]), E(.25), E(.1))
        for i in range(27):                                                            # thick black lashes above, a fringe of fine ones below
            t = math.radians(4 + 172 * i / 26); a = np.array([c + 1.22 * math.cos(t), 6.55 + .66 * math.sin(t)]); v = np.array([math.cos(t) * .55, math.sin(t) + .15]); n_ = np.array([-v[1], v[0]]) / np.hypot(*v) * .05; W.relief(p(INK), Polygon([a - n_, a + n_, a + v * .42]), E(.1), E(-.5))
            a = np.array([c + 1.2 * math.cos(t), 6.5 - .62 * math.sin(t)]); v = np.array([math.cos(t) * .35, -math.sin(t) - .1]); n_ = np.array([-v[1], v[0]]) / np.hypot(*v) * .018; W.relief(p('#8c2420'), Polygon([a - n_, a + n_, a + v * .3]), E(.06), E(-.5))
        line(m([(3.35, 6.3), (3.75, 6.42)]), .02); line(m([(3.35, 6.14), (3.78, 6.12)]), .02)                                                                  # the corner of the eye
        # the cut-out prints the nose's wings in line and the folds beside them in dots; photographs of the gate show neither: they were shadows
        dots(Polygon(m([(0, 6.85), (.5, 6.95), (.62, 7.3), (.3, 7.45), (0, 7.3)])).buffer(0), .15, lambda u, w: .036, '#8d8a86')                                # across the bridge
        dots(Polygon(m([(1.5, 5.0), (2.9, 5.0), (3.0, 5.5), (1.7, 5.55)])).buffer(0), .3, lambda u, w: .022, '#77706b')                                         # freckles
        line(m([(4.3, 2.3), (4.15, 1.2), (4.0, -.5)]), .06); line(m([(3.36, 2.1), (3.53, 1.3), (3.63, -.5)]), .05)
    W.relief(p(INK), ellipse(-3.52, 6.1, .1, .1, 8), on(.1), on(-.1)); W.relief(p(INK), ellipse(3.22, 5.72, .12, .12, 8), on(.1), on(-.1)); W.relief(p(INK), ellipse(-3.28, 3.42, .1, .1, 8), on(.1), on(-.1))
    W.relief(p(RED), Polygon([(-.1, 8.5), (.1, 8.5), (.04, 8.06), (-.04, 8.06)]), on(.1), on(-.1)); W.relief(p(RED), ellipse(0, 7.93, .07, .07, 8), on(.1), on(-.1))           # the mark on the forehead
    # ---- the mouth: a great red moustache of a lip, dotted dark along its foot, black round its edge, and fourteen teeth in black line
    us = np.linspace(0, 3.35, 14); up = lambda u: 2.98 + .22 * math.exp(-((u - .62) / .42) ** 2) - .16 * math.exp(-(u / .2) ** 2) + .16 * (u / 3.4) ** 2; right = [(float(u), up(u)) for u in us] + [(3.66, 3.42), (3.78, 3.05), (3.66, 2.62), (3.42, 2.34), (3.1, 2.36)] + [(float(u), float(lower(u))) for u in np.linspace(2.8, 0, 9)]
    lip = Polygon(right + [(-u, w) for u, w in right[::-1]]).buffer(0); W.relief(p(INK), lip.buffer(.07, join_style='mitre').simplify(.004), on(.06), on(-.4), N, mirror=True)
    W.relief(p(RED, SMOOTH), lip, lambda u, w: F(u, w) + .14 + .2 * np.sqrt(np.clip(1 - ((w - 2.6) / .7) ** 2, 0, 1)), on(-.35), N, mirror=True)
    x0, w0, x1, w1 = lip.bounds
    for j, w in enumerate(np.arange(w0 + .08, w1, .13)):
        for u in np.arange(x0 + (j % 2) * .08, x1, .16):
            r = .052 * np.clip((lower(u) + .62 - w) / .55, 0, 1)
            if r > .016 and lip.buffer(-.07).contains(Point(u, w)): z = .17 + .2 * math.sqrt(max(0, 1 - ((w - 2.6) / .7) ** 2)); W.relief(p('#5f1512'), Polygon([(u - r, w), (u, w - r), (u + r, w), (u, w + r)]), on(z), on(0))
    for i, drop in enumerate([.34, .37, .47, .5, .52, .56, .6]):
        for e in (-1, 1):
            u = e * (.2225 + .445 * (6 - i)); w = float(lower(u)) + .1; d = float(F(u, 2.35)) + .02
            for h, k, z, b, col, lit in ((.222, .03, -.05, .16, INK, None), (.185, 0, 0, .22, TEETH, LIT)): W.relief(p(col, lit), Polygon([(u - h, w), (u - h, w - drop - k), (u - .1, w - drop - .11 - k), (u + .1, w - drop - .11 - k), (u + h, w - drop - k), (u + h, w)]), d + z, d - b)


# ------------------------------------------------------------------ the painting on the back: an eye in the sun, over a sea, in a field of wavering rays
FOOT, TOP, HALF = 2.9, 14.46, 4.54
def pictures():
    c = Canvas(2 * HALF, TOP - FOOT, 88, '#e9ae35', .5); s = 2 * HALF / 370; X = lambda x, y: ((x - 187) * s, 5.9 - (y - 183) * s * 1.06)      # the drawing's own units, a 370th of its width, on the panel
    SUN, SKY, SEA, WAVE, INK_, HAIR, NIGHT = '#eeb233', '#6f9fd0', '#93c9b4', '#5f93c4', '#1c1a20', '#c4432c', '#1f2a55'; R = 112; line = 1.9 * s
    path = lambda pts: [X(*q) for q in pts]; P = lambda pts: Polygon(path(pts)).buffer(0); ring = lambda x, y, a, b, n=40: [(x + a * math.cos(t), y + b * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    sea = rect(-HALF, 0, HALF, X(0, 252)[1]); n = 84; r = np.linspace(R - 2, 420, 150)
    edge = lambda i: [(187 + q * math.cos(a), 183 + q * math.sin(a)) for q, a in zip(r, 2 * np.pi * i / n + 7.5 * np.sin(2 * np.pi * (r - R) / 47) * np.minimum(1, (r - R + 30) / 60) / r)]
    for i in range(0, n, 2):
        band = P(edge(i) + edge(i + 1)[::-1]); other = P(edge(i + 1) + edge(i + 2)[::-1])
        for q, above, below in ((band, '#edb437', SEA), (other, SKY, WAVE)): c.patch(above, q.difference(sea)); c.patch(below, q.intersection(sea))
    for i in range(n): c.line(INK_, path(edge(i)), line, .42)
    o = P(ring(187, 183, 228, 228, 120)).difference(P(ring(187, 183, 223, 223, 120))); c.patch(INK_, o.buffer(.025)); c.patch('#bcc67c', o)         # a pale hoop that crosses the corners
    sun = P(ring(187, 183, R, R, 120)); c.patch(SUN, sun.difference(sea), .56); c.patch(SEA, sun.intersection(sea), .56); c.line(INK_, path([(0, 252), (370, 252)]), line, .5)
    # balls afloat round the sun
    for x, y, a, b, col in ((172, 68, 11, 7, 'r'), (209, 28, 8, 12, 'r'), (150, 62, 10, 9, 'b'), (262, 84, 10, 7, 'r'), (287, 163, 13, 12, 'r'), (313, 224, 8, 7, 'g'), (352, 241, 16, 11, 'r'), (255, 249, 9, 7, 'r'), (253, 306, 8, 9, 'r'), (194, 308, 8, 7, 'r'), (40, 160, 12, 11, 'r'), (93, 141, 5, 5, 'r'), (57, 246, 12, 13, 'r'), (129, 210, 8, 8, 'b'), (131, 181, 7, 5, 'r'), (174, 248, 19, 16, 'b'), (186, 233, 7, 7, 'r'), (64, 79, 15, 13, 'n'), (326, 322, 9, 12, 'n')):
        c.patch(INK_, P(ring(x, y, a + 1.6, b + 1.6, 24)), .6); c.patch({'r': '#c03a2a', 'b': '#5b92c6', 'g': '#5d8a3c', 'n': NIGHT}[col], P(ring(x, y, a, b, 24)), .7)
    for x, y, a, b in ((163, 272, 13, 3.4), (226, 268, 10, 4)): c.patch(INK_, P(ring(x, y, a, b, 20)))                                                          # their shadows on the sea
    c.patch('#3f74a8', P([(119, 238), (126, 238), (124, 258), (121, 258)])); c.patch('#3f74a8', P(ring(122.5, 266, 3, 3, 14)))
    c.patch(INK_, rect(*X(176, 279), *X(201, 247)), .6); c.patch(NIGHT, rect(*X(178, 277), *X(199, 249)), .65); c.patch('#e0a86c', P(ring(188, 264, 5.5, 7, 16)), .7); c.patch('#7fb0d8', P([(182, 260), (194, 260), (189, 250)]), .7)      # a card with a face in a pointed hat
    # the eye, in lashes like flames
    half = lambda a, h, k: [(185 + a * t, 162 - k * h * (1 - abs(t) ** 1.9)) for t in np.linspace(-1, 1, 41)]
    for a, h, L in ((62, 40, 17), (64, 22, 21)):                                       # the far row first, so the near one lies over its roots
        for k in (1, -1):
            for i in range(25):
                t = -1 + 2 * i / 24; x, y = 185 + a * t, 162 - k * h * (1 - abs(t) ** 2); w = [(x + t * 9 * q + 2.6 * math.sin(q * 11), y - k * L * q) for q in np.linspace(0, 1, 25)]; c.line(INK_, path(w), 4.6 * s, .6); c.line(HAIR, path(w), 2.9 * s, .8)
    lids = P(half(63, 27, 1) + half(63, 27, -1)[::-1]); c.patch(INK_, lids.buffer(.05), .8); c.patch(NIGHT, lids, .7); rng = np.random.default_rng(1973)
    for x, y in zip(rng.uniform(130, 240, 90), rng.uniform(142, 182, 90)):
        if lids.buffer(-.06).contains(Point(*X(x, y))): c.patch('#e9edf2', P(ring(x, y, .7, .7, 6)))
    for rr, col in ((20.5, INK_), (19, '#86c0dd'), (12.5, INK_)): c.patch(col, P(ring(185, 162, rr, rr, 40)), .85)
    c.patch('#dfe9ee', P(ring(180, 156, 2.2, 2.2, 12))); return {'eye in the sun': c.soften()}


_W = Wall.between(*TOWERS, G); PLACES = [Place('eye in the sun', tuple(float(v) for v in _W.P(0, 0, -.14)[:2]), G + FOOT, .012)]
