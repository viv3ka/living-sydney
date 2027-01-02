"""Luna Park, St Kilda: Mr Moon between his towers, the Scenic Railway round the park, and the buildings and rides within.

Opened on 13 December 1912; the face and towers were restored in 1999 and repainted in 2022. Each building and ride is a painted
landmark of its own name. Heights are metres above the forecourt, 5.2 m in Vicmap's 10 m elevation model.

Measured or published:
  places     OpenStreetMap's outlines, its entrance on the park's wall, and both laps of the railway's track
             (cities/melbourne_luna_park.json). The entrance looks along 338 degrees.
  the gate   nothing found gives its size. Its towers' spacing, 12.7 m, is Vicmap's orthophoto's, and every level is scaled from it
             off photographs on Wikimedia Commons, good to about 0.3 m: "Melbourne Luna Park at Dusk edit" and "Luna park melboure"
             for the levels; "Melbourne Tram C2-Class, Luna Park St Kilda (20230926)", after the repainting, for the face, the
             lattice, the arch and the colours; "Luna Park (4264048761)" for the side toward the park. Each tower is turned about
             15 degrees outward, which the sides seen in five photographs agree on, and the railway runs through the towers'
             pavilions at the cornice: both photographs and the mapped track show it.
  railway    967 m in two laps, 16 m at its highest, over the entrance (Wikipedia, RCDB; the park).
Estimated: the railway's hills beyond the climb to the gate, which is a straight ramp along Cavell Street in the photographs; the
heights of the buildings, from the people before them; the rides, drawn as their kind, at rest, on their mapped sites, in
colours from photographs where there are any (Pharaoh's Curse, the carousel's pavilion, the Luna Palace, the railway's station).
The Sky Rider's size and facing are guesses. Lighting follows the photograph at dusk. Left out: posters, murals, the small stalls.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect
from shapely import union_all
from cities.painted import Paint, Wall, ellipse, DARK, LIT, GLASS, SMOOTH
from cities.sydney_landmarks import UP
from cities.rides import (Park, Floor, FLAT, rings, turned, gores, rod, pt, slab, spire, square, ngon, walls, wall_of, gothic, round_head, strokes, CAPS,
                          spaced, heights, sides, sweep, track, posts, trestle, lattice, big_wheel)

G = 5.2
PARK = None
def park():
    global PARK
    PARK = PARK or Park('melbourne_luna_park.json', 144.9767798, -37.8672451, G); return PARK

RED, MAROON, YELLOW, SKY, BLUE, WHITE, PINK, PEACH = '#b5231f', '#7d1a1a', '#e6c52c', '#a5c8e6', '#2b5ba6', '#eeebe4', '#dca0b4', '#dba07e'
ZINC, IVORY, LINE, LIP, TOOTH, TIMBER, BULB, CREAM = '#8b9095', '#ece6d8', '#2b2c38', '#a5191c', '#f4f0e4', '#e6e5df', '#ffe0a8', '#ece2bd'
FACING, BACK, SPACING, SPLAY = 338.0, 2.7, 12.7, 15.0      # the towers' line stands 2.7 m behind the mapped entrance, where the track runs through them
PIER, UPPER, LOFT = 2.05, 1.75, 1.6                        # half the width of a pier, of the stage on it, of the pavilion
CROWN, TEMPLE, HALF = 8.8, 5.9, 4.1                        # the head: its top, where its dome springs, half its width


def moon(u, w):
    """How far Mr Moon stands out at (u, w)."""
    u, w = np.asarray(u, 'f8'), np.asarray(w, 'f8'); a = np.abs(u); cap = lambda cu, cw, p, q, h, k=1.0: h * np.clip(1 - ((a - cu) / p) ** 2 - ((w - cw) / q) ** 2, 0, 1) ** k
    soft = lambda cu, cw, p, q, h: h * np.exp(-((a - cu) / p) ** 2 - ((w - cw) / q) ** 2)
    head = 1.7 * np.sqrt(np.clip(1 - (u / 4.2) ** 2 - (np.maximum(w - TEMPLE, 0) / 3.0) ** 2, 0, 1))
    S = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); nose = (.35 + .8 * S((5.6 - w) / 2.2)) * S((.84 - a) / .5) * S((5.9 - w) / .6) * S((w - 3.12) / .45)
    return .55 + head + nose + cap(.6, 3.66, .34, .38, .42, 1.3) + soft(1.7, 5.85, 1.3, .3, .3) - soft(1.65, 5.2, 1.0, .3, .28) + soft(1.9, 4.5, 1.1, .45, .32) - soft(1.9, 3.95, 1.3, .2, .12) + soft(2.9, 3.2, .8, .8, .2)


def scenic_laps():
    """The railway's two laps as points in space: the outer, which climbs to the gate, and the inner."""
    K = park(); a = K.way['scenic_a']; end = int(np.argmin(np.hypot(*(a - K.at(-44.9, -98.9)).T))); q, d, T = spaced(a[:end + 1], 4.4, True)
    hills = [(0, 4.2), (10, 4.6), (98, 13.95), (121, 13.95), (150, 5.0), (176, 10.8), (203, 5.6), (228, 9.4), (262, 4.6), (291, 8.8), (319, 4.6), (346, 7.6), (378, 8.2), (420, 4.2), (T, 4.2)]
    z = np.where((d > 10) & (d < 98), np.interp(d, (10, 98), (4.6, 13.95)), heights(d, hills)); out = np.column_stack([q, G + z])
    q, d, T = spaced(K.way['scenic_b'], 4.4, True); inner = np.column_stack([q, G + heights(d, [(0, 6.6), (30, 4.8), (50, 4.3), (66, 4.3), (85, 5.6), (115, 7.0), (145, 4.4), (180, 6.4), (215, 4.0), (245, 6.2), (280, 3.8), (315, 5.6), (350, 3.8), (385, 4.2), (T - 25, 4.2), (T, 6.6)])])
    return out, inner


def luna_gate():
    lon, lat = 144.9767798, -37.8672451; W = Wall(lon, lat, FACING, G).moved(d=-BACK); p = Paint(seen=1.3); S = SPACING / 2; bulb = p(BULB, LIT); white = p(WHITE); red = p(RED)
    sq = lambda a, b=None: [(-a, -(b or a)), (a, -(b or a)), (a, b or a), (-a, b or a)]; T = {e: W.moved(u=e * S, turn=-SPLAY * e) for e in (-1, 1)}
    xy = lambda F, pts: F.P(np.array([a for a, b in pts]), 0, np.array([b for a, b in pts]))[:, :2]
    foot = lambda a: union_all([Polygon(xy(T[e], sq(a))) for e in (-1, 1)]); span = lambda front, back: Polygon(xy(W, [(-4.75, -back), (4.75, -back), (4.75, front), (-4.75, front)]))
    def panel(F, poly, d, border=True):
        """Blue lattice in a red border strung with bulbs: crossed battens, a white stud in each lozenge."""
        F.relief(p(BLUE), poly, d + .04, d - .1)
        inner = poly.buffer(-.1, join_style='mitre'); x0, w0, x1, w1 = poly.bounds; s = .33
        for i in range(int((x1 - x0) / s) + 2):
            for j in range(int((w1 - w0) / s) + 2):
                c = (x0 + (i + .5 * (j % 2)) * s, w0 + j * s * .9)
                if inner.contains(rect(c[0] - .06, c[1] - .06, c[0] + .06, c[1] + .06)): F.relief(p('#e8eef6', LIT), Polygon([(c[0] - .06, c[1]), (c[0], c[1] - .06), (c[0] + .06, c[1]), (c[0], c[1] + .06)]), d + .09, d)
        for k in (-1, 1):
            for t in np.arange(x0 - (w1 - w0) * .56, x1 + (w1 - w0) * .56, s):
                seg = LineString([(t, w0 - .15), (t + k * (w1 - w0 + .3) / 1.8, w1 + .15)]).intersection(inner)
                for g in getattr(seg, 'geoms', [seg]):
                    if g.geom_type == 'LineString' and g.length > .3: F.relief(p('#4f86c8'), g.buffer(.022, cap_style='flat'), d + .07, d)
        if border:
            q = np.array(poly.exterior.coords)
            for a, b in zip(q, q[1:]):
                e = (b - a) / max(np.hypot(*(b - a)), 1e-6); n = np.array([-e[1], e[0]]) * .055; F.relief(red, Polygon([a - n - e * .05, b - n + e * .05, b + n + e * .05, a + n - e * .05]), d + .14, d - .1)
    keyhole = lambda h, w0, w1: Polygon([(-h, w0), (h, w0), (h, w1 - 2.35), (h * .8, w1 - 2.15), (h * 1.03, w1 - 1.75), (h * .98, w1 - 1.3), (h * .6, w1 - .85), (h * .18, w1 - .45), (0, w1), (-h * .18, w1 - .45), (-h * .6, w1 - .85), (-h * .98, w1 - 1.3), (-h * 1.03, w1 - 1.75), (-h * .8, w1 - 2.15), (-h, w1 - 2.35)])
    def stage(F, d, w0=6.35):
        """One face of the upper stage: a keyhole of lattice between yellow pilasters."""
        F.box(white, -1.3, 1.3, w0, 13.2, d - .1, d + .03); panel(F, keyhole(.68, w0 + .1, 12.95), d + .05)
        for e in (-1, 1):
            panel(F, Polygon([(e * .68, 12.95), (e * .68, 11.95), (e * .5, 12.15), (e * .2, 12.95)]), d + .05)
            F.box(p(YELLOW), *sorted((e * .92, e * 1.24)), w0, 13.05, d, d + .2); F.box(p(YELLOW), *sorted((e * .84, e * 1.32)), w0, w0 + .35, d, d + .27); F.box(p(YELLOW), *sorted((e * .86, e * 1.3)), 12.0, 12.12, d, d + .25); F.box(p(YELLOW), *sorted((e * .84, e * 1.32)), 12.85, 13.1, d, d + .28); F.box(bulb, e * 1.08 - .03, e * 1.08 + .03, w0 + .4, 12.8, d + .1, d + .25)
    # ---- the two towers
    for e in (-1, 1):
        F = T[e]; F.prism(p(MAROON), sq(PIER + .08), -1.2, .85); F.prism(p('#d98b62'), sq(PIER + .1), .85, .98); F.prism(red, sq(PIER), .98, 4.65); F.prism(white, sq(PIER + .12), 4.65, 4.8); F.prism(p(YELLOW), sq(PIER + .06), 4.8, 5.5); F.prism(white, sq(PIER + .14), 5.5, 5.62)
        F.prism(red, sq(PIER - .02), 5.62, 5.8); F.prism(p(PINK), sq(PIER - .02), 5.8, 6.12, taper=1.12); F.prism(red, sq(PIER + .24), 6.12, 6.3); F.prism(bulb, sq(PIER + .27), 6.18, 6.24); F.prism(p(SKY), sq(UPPER), 6.3, 13.2); F.prism(p(SKY), sq(2.01), -1, 13.2, taper=.74)      # and a plain core from ground to cornice, which is what the far levels keep
        for k in range(4):
            A = F.moved(turn=90 * k); inward = k == (1 if e < 0 else 3)
            for u in np.arange(-PIER + .2, PIER - .05, .33): A.relief(white, Polygon([(u, 4.92), (u + .08, 4.86), (u + .16, 4.92), (u + .16, 5.38), (u + .08, 5.44), (u, 5.38)]), PIER + .12, PIER)
            for u in np.arange(-PIER + .1, PIER - .05, .3): A.box(red, u, u + .12, -1, .75, PIER, PIER + .14)
            if not inward: stage(A, UPPER)
        F.box(p(YELLOW), -.95, .95, 1.5, 4.05, PIER - .1, PIER + .12); F.box(p('#5b6f9c', LIT), -.8, .8, 1.65, 3.9, PIER - .1, PIER + .18)
    # ---- the building between them: a passage through the mouth, the front wall with its arch, the white wall toward the park
    slab(white, span(.35, .3), G + 4.2, G + 13.2); slab(white, span(-.25, 1.9), G + 6.6, G + 13.2); slab(p('#3a3338', DARK), span(-.35, 1.85), G + 6.45, G + 6.6)      # the inner lap passes under the back of it
    f = .35; R_ = W.moved(turn=180)
    half = [(0, 12.45), (.9, 12.05), (2.0, 11.85), (3.0, 11.7), (3.55, 11.4), (3.75, 11.02), (3.55, 10.62), (3.15, 10.42), (3.15, 9.8), (3.4, 9.62), (4.35, 8.5), (4.42, 8.1), (4.42, 4.3)]
    field = Polygon(half + [(-u, w) for u, w in half[:0:-1]]); W.relief(p('#15141a', DARK), field, f + .05, f - .2)
    W.relief(white, rect(-4.75, 6.35, 4.75, 13.2).difference(field).simplify(.001), f + .55, f - .2)                         # the arch stands forward of its black field
    for e in (-1, 1):
        for q in ([(4.5, 12.95), (2.3, 12.95), (2.35, 12.8), (3.3, 12.6), (3.95, 12.15), (4.15, 11.5), (4.05, 10.75), (4.5, 10.7)], [(4.5, 9.9), (3.6, 9.9), (4.5, 8.75)]): panel(W, Polygon([(e * u, w) for u, w in q]), f + .55)
        W.box(white, *sorted((e * 3.0, e * 4.75)), 10.08, 10.22, f, f + .78); W.box(white, *sorted((e * 2.95, e * 4.75)), 10.22, 10.34, f, f + .88)
    W.box(p('#15141a', DARK), -3.1, 3.1, 8.4, 11.6, f - .2, f + .02); W.prism(p(IVORY), [(-3.4, .3), (3.4, .3), (3.4, 1.5), (-3.4, 1.5)], 3.7, 8.4, taper=.5)   # plain cores behind the field and within the head
    # twenty-five rays round the head, red at the root, then orange, then yellow, with two lines of bulbs
    head = LineString([(4.12 * math.cos(t), TEMPLE + 2.93 * math.sin(t)) for t in np.linspace(.02, math.pi - .02, 200)]); inside = field.buffer(-.1, join_style='mitre'); lift = f + .22
    for i in range(25):
        b = np.array(head.interpolate((i + .5) / 25, True).coords[0]); v = b - (0, 5.1); v = v / np.hypot(*v); n = np.array([-v[1], v[0]]); seg = LineString([b, b + v * 9]).intersection(inside); seg = seg.geoms[0] if hasattr(seg, 'geoms') else seg
        L = seg.length
        if L < .3: continue
        W_ = lambda s: .17 - .13 * s / L * min(1, L / 2.2 + .25) if L > 2.5 else .17 - .15 * s / L
        cut = [0, min(.5, L * .4), min(1.45, L * .7), L]
        for a, z, col in zip(cut, cut[1:], ('#9c3a20', '#d9772e', '#e9c92f')):
            A, B = b + v * a, b + v * z; ha, hz = W_(a), W_(z); ray = Polygon([A - n * ha, A + n * ha, B + n * hz, B - n * hz]).intersection(inside); W.relief(p(col), ray if ray.geom_type == 'Polygon' else max(ray.geoms, key=lambda g: g.area), lift, f - .1)
        for k in (-.5, .5): A, B = b + v * .1, b + v * (L - .12); q = n * .02; W.relief(bulb, Polygon([A + n * W_(0) * k - q, A + n * W_(0) * k + q, B + n * W_(L) * k + q, B + n * W_(L) * k - q]), lift + .05, lift - .1)
    # ---- the main cornice round the whole, bent with the towers, and the sign on it
    whole = union_all([foot(UPPER), span(.9, 1.95)]); ledge = lambda a: whole.buffer(a, join_style='mitre', mitre_limit=2).simplify(.02)
    slab(red, ledge(.12), G + 13.2, G + 13.32); slab(p('#e0c4c4'), ledge(.3), G + 13.32, G + 13.45); slab(red, ledge(.55), G + 13.45, G + 13.6); slab(bulb, ledge(.58), G + 13.5, G + 13.55); slab(red, ledge(.68), G + 13.6, G + 13.85)
    sign = Polygon([(-3.1, 13.8), (3.1, 13.8), (3.1, 14.5)] + [(3.1 * math.cos(t), 14.5 + 1.75 * math.sin(t) ** .8) for t in np.linspace(.12, math.pi - .12, 21)] + [(-3.1, 14.5)]); s0 = 1.0
    W.relief(p(CREAM), sign.buffer(-.08), s0 + .1, s0 - .2); W.relief(red, sign.difference(sign.buffer(-.19)).simplify(.001), s0 + .24, s0 - .2); W.relief(bulb, sign.buffer(-.07).difference(sign.buffer(-.12)).simplify(.001), s0 + .29, s0 + .1)
    W.relief(white, Polygon([(-.35, 16.1), (.35, 16.1), (.3, 16.35), (.45, 16.55), (.2, 16.6), (0, 16.95), (-.2, 16.6), (-.45, 16.55), (-.3, 16.35)]), s0 + .1, s0 - .1)
    script = {'L': [[(.62, .82), (.5, 1.0), (.3, .95), (.27, .7), (.36, .45), (.3, .15), (.12, .0), (.0, .1), (.14, .18), (.4, .03), (.68, .05)]], 'u': [[(.0, .5), (.02, .18), (.14, .02), (.3, .12), (.4, .5)], [(.4, .5), (.4, .12), (.54, .06)]],
              'n': [[(.0, .48), (.05, .0)], [(.04, .3), (.18, .5), (.34, .42), (.35, .1), (.48, .05)]], 'a': [[(.42, .42), (.24, .52), (.04, .32), (.08, .05), (.26, .04), (.42, .42)], [(.42, .46), (.42, .1), (.56, .06)]],
              'P': [[(.3, .9), (.24, .4), (.16, -.04)], [(.02, .72), (.16, .98), (.5, 1.02), (.7, .8), (.56, .5), (.26, .46)]], 'r': [[(.0, .48), (.06, .0)], [(.05, .3), (.2, .52), (.38, .44)]], 'k': [[(.12, 1.0), (.06, .5), (.04, .0)], [(.44, .54), (.2, .36), (.08, .26)], [(.14, .3), (.32, .22), (.4, .02), (.58, .06)]]}
    x = -2.72; k = 1.13
    for ch, adv in zip('Luna Park', (.68, .58, .52, .6, .16, .7, .58, .42, .5)):
        if ch == ' ': x += adv * k; continue
        base = 14.3 + .5 * (1 - (min(1, abs(x + .35) / 2.7)) ** 2)
        for st in script[ch]:
            q = np.array([(x + (a + .12 * b) * k, base + b * k) for a, b in st]); q = spaced(q, .17)[0]
            for h, d1, m in ((.085, .34, p('#5d6167')), (.03, .39, p('#ff8f80', LIT))):
                e = np.gradient(q, axis=0); e = e / np.hypot(*e.T)[:, None]; n = np.column_stack([-e[:, 1], e[:, 0]]) * h; n[0] *= 1; L_ = q + n; R_2 = q - n       # one solid for the stroke, mitred at its bends
                rings(m, [np.array([W.P(*L_[i], s0), W.P(*L_[i], s0 + d1), W.P(*R_2[i], s0 + d1), W.P(*R_2[i], s0)]) for i in range(len(q))])
        x += adv * k
    for e in (-1, 1):                                                                                             # lattice and a fan of iron either side
        panel(W, Polygon([(e * 3.15, 13.9), (e * 4.5, 13.9), (e * 4.5, 14.75), (e * 4.0, 14.98), (e * 3.55, 14.9), (e * 3.15, 14.5)]), s0 - .1)
        for r in (.55, .95, 1.3):
            q = [np.array([e * 3.95 + r * math.cos(t), 14.75 + r * math.sin(t)]) for t in np.linspace(0, math.pi, 9)]
            for a, b in zip(q, q[1:]): rod(p('#cfd2d4'), W.P(*a, s0 - .15), W.P(*b, s0 - .15), .05)
        for t in np.linspace(.15, math.pi - .15, 7): rod(p('#cfd2d4'), W.P(e * 3.95 + .5 * math.cos(t), 14.75 + .5 * math.sin(t), s0 - .15), W.P(e * 3.95 + 1.35 * math.cos(t), 14.75 + 1.35 * math.sin(t), s0 - .15), .05)
    # ---- the pavilions: open on all four sides, the railway running through from side to side; a square onion dome of zinc
    for e in (-1, 1):
        F = T[e]; a = LOFT; top = 17.35; horse = lambda w0: Polygon([(-.66, w0), (.66, w0), (.66, 15.95), (.55, 16.08), (.74, 16.35)] + [(.78 * math.cos(t), 16.42 + .72 * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 11)] + [(-.74, 16.35), (-.55, 16.08), (-.66, 15.95)])
        for k in range(4):
            A = F.moved(turn=90 * k); side = k % 2; A.box(p(SKY), -a, -a + .55, 13.8, top, a - .55, a); w0 = 13.9 if side else 14.9
            A.relief(p(YELLOW), rect(-1.05, 15.1 if not side else 14.6, 1.05, top).difference(horse(13)).simplify(.001), a - .06, a - .3); A.relief(bulb, horse(15.3).buffer(.07, join_style='mitre').difference(horse(13).union(rect(-2, 12, 2, 15.45))).simplify(.001), a, a - .2)
            for u in (-a + .05, a - .1): A.box(bulb, u, u + .05, 14.0, 17.2, a - .1, a + .05)
            if side: continue
            A.box(p(SKY), -a + .5, a - .5, 13.8, 14.9, a - .3, a - .02); A.box(red, -1.1, 1.1, 14.9, 14.98, a - .3, a + .12); A.box(red, -1.05, 1.05, 15.72, 15.8, a - .1, a + .02)
            for u in np.arange(-.96, .97, .24): A.box(white, u - .035, u + .035, 14.98, 15.72, a - .07, a)
            A.box(white, -1.05, 1.05, 15.3, 15.36, a - .07, a)
        F.prism(p(PEACH), sq(a - .02), top, 17.85); F.prism(red, sq(a + .06), top, top + .14); F.prism(p(PEACH), sq(2.6), 17.85, 17.95); F.prism(white, sq(2.72), 17.95, 18.15); F.prism(bulb, sq(2.76), 17.97, 18.03)
        prof = [(2.6, 18.15), (1.72, 18.62)]; dome = [(1.72, 18.62), (2.1, 18.85), (2.3, 19.25), (2.32, 19.6), (2.18, 20.0), (1.8, 20.4), (1.3, 20.72), (.85, 21.05), (.5, 21.5), (.3, 22.0)]
        for q in (prof, dome): rings(p(ZINC), [F.P(np.array([-r, r, r, -r]), z, np.array([r, r, -r, -r])) for r, z in q])
        for cu in (-1, 1):
            for cd in (-1, 1):
                for (r0, z0), (r1, z1) in zip(prof[:1] + dome, dome): rod(bulb, F.P(cu * r0, z0, cd * r0), F.P(cu * r1, z1, cd * r1), .06)
        c = F.P(0, 0, 0)[:2]; turned(p(ZINC), c, [(.28, G + 21.95), (.45, G + 22.2), (.42, G + 22.5), (.2, G + 22.7)], 10); turned(white, c, [(.09, G + 22.6), (.05, G + 26.6)], 6); turned(white, c, [(.04, G + 26.6), (.1, G + 26.68), (.04, G + 26.78)], 6)
    # ---- toward the park: three panels of lattice over a white wall, under a blue parapet with a red crest
    back = R_.moved(d=1.95); stage(back.moved(w=.0), 0.0)
    crest = [(4.3, 14.45), (3.6, 14.95), (2.6, 14.6), (2.2, 14.95), (1.7, 14.75), (.5, 15.3), (0, 15.4), (-.5, 15.3), (-1.7, 14.75), (-2.2, 14.95), (-2.6, 14.6), (-3.6, 14.95), (-4.3, 14.45)]
    q = spaced(np.array(crest), .32)[0]; back.relief(p(SKY), Polygon([(-4.3, 13.8), (4.3, 13.8), *q]), .1, -.15)
    for a, b in zip(q, q[1:]): e = (b - a) / np.hypot(*(b - a)); n = np.array([-e[1], e[0]]) * .07; back.relief(red, Polygon([a - n - e * .05, b - n + e * .05, b + n + e * .05, a + n - e * .05]), .2, -.25)
    back.relief(red, ellipse(0, 14.6, .5, .5, 14), .18, 0); back.relief(p(BLUE), ellipse(0, 14.6, .4, .4, 14), .24, 0)
    # ---- Mr Moon
    F = moon; on = lambda d: (lambda u, w: F(u, w) + d); N = .22
    gape = [(2.75, -.9), (2.72, 1.6), (2.5, 2.35), (2.1, 2.7), (1.4, 2.95), (.5, 3.05)]; gape = Polygon(gape + [(-u, w) for u, w in gape[::-1]]); lips = [(3.18, -.9), (3.15, 1.4), (2.98, 2.3), (2.88, 2.78), (2.5, 2.74), (1.55, 2.98), (.95, 3.2), (.45, 3.33), (0, 3.27)]; lips = Polygon(lips + [(-u, w) for u, w in lips[:-1][::-1]])
    skin = union_all([rect(-HALF, -.9, HALF, TEMPLE), ellipse(0, TEMPLE, HALF, CROWN - TEMPLE, 48)]).difference(gape).simplify(.001)
    W.relief(p(IVORY, SMOOTH), skin, F, f - .1, N, mirror=True); W.relief(p(LIP, SMOOTH), lips.difference(gape).simplify(.001), on(.14), on(-.4), N, mirror=True)
    top = lambda u: float(np.interp(abs(u), [0, .5, 1.4, 2.1, 2.5], [3.05, 3.05, 2.95, 2.7, 2.35]))
    for i in range(-7, 8): u = i * .285; d = float(F(u, 3.3 if abs(u) > .8 else 2.7)); W.relief(p(TOOTH), rect(u - .125, top(u) - .42, u + .125, top(u) + .1), d + .02, d - .25)
    def line(pts, r, col=LINE, d=.05):                                                                              # a painted line that follows the face
        for a, b in zip(pts, pts[1:]): W.relief(p(col), LineString([a, b]).buffer(r, quad_segs=1).simplify(.005), on(d), on(-.15), N)
    for e in (-1, 1):
        k = .35 if e > 0 else 0.0                                                                                    # the two cheeks are not alike: one fold lifts
        line([(e * .72, 3.55), (e * 1.3, 3.6), (e * 1.85, 3.72 + k), (e * 2.45, 3.74 + k), (e * 2.98, 3.72), (e * 3.22, 3.35), (e * 3.28, 2.5), (e * 3.25, 1.5)], .055)
        line([(e * .95, 4.35), (e * 1.6, 4.45), (e * 2.3, 4.28), (e * 2.85, 4.02)], .06, '#8d8a8c', .04); line([(e * 3.62, 3.6), (e * 3.72, 2.8), (e * 3.66, 1.9)], .04)
        line([(e * .58, 5.05), (e * .62, 5.6), (e * 1.0, 6.18), (e * 1.5, 6.42), (e * 2.1, 6.32), (e * 2.6, 6.02)], .04)
        line([(e * 2.55, 4.98), (e * 3.1, 5.02), (e * 3.5, 4.85), (e * 3.82, 4.4)], .035); line([(e * 2.6, 5.3), (e * 3.15, 5.55)], .03, '#8d8a8c'); line([(e * 2.65, 5.2), (e * 3.3, 5.3)], .03, '#8d8a8c')
        for w in (7.0, 7.35): line([(e * .2, w), (e * .55, w + .1), (e * .9, w + .08)], .018, '#8d8a8c', .04)
        line([(e * .14, 5.9), (e * .3, 6.5)], .05, '#b9b2a6', .04)
        W.relief(p(LINE), Polygon([(e * .6, 6.12), (e * 1.0, 6.72), (e * 1.5, 7.08), (e * 1.72, 7.1), (e * 2.15, 6.8), (e * 2.62, 6.2), (e * 2.15, 6.58), (e * 1.72, 6.78), (e * 1.45, 6.74), (e * 1.02, 6.5)]), on(.07), on(-.15), N)
        line([(e * .42, 6.0), (e * .92, 6.8), (e * 1.45, 7.2), (e * 1.75, 7.24), (e * 2.25, 6.92), (e * 2.82, 6.1)], .055, '#c9c6c0', .1)
        W.relief(p('#565b6c', SMOOTH), Polygon([(e * 4.1, -.9), (e * 3.72, -.9), (e * 3.85, 1.5), (e * 3.95, 3.6), (e * 4.1, 4.9)]), on(.05), on(-.15), N)
        c = e * 1.62; d0, d1 = float(F(c - .8, 5.2)), float(F(c + .8, 5.2)); E = lambda z: (lambda u, w: d0 + (d1 - d0) * (np.asarray(u) - c + .8) / 1.6 + .12 + z)
        W.relief(p(LINE), Polygon([(c - .95, 5.2), (c - .5, 5.36), (c, 5.5), (c + .5, 5.36), (c + .95, 5.2), (c + .5, 5.0), (c, 4.92), (c - .5, 5.0)]), E(-.03), E(-.5)); W.relief(p('#fbfaf2', LIT), Polygon([(c - .46, 5.2), (c - .28, 5.4), (c, 5.47), (c + .28, 5.4), (c + .46, 5.2), (c + .28, 5.02), (c, 4.95), (c - .28, 5.02)]), E(.03), E(-.3))
        W.relief(p('#2c69b4', LIT), ellipse(c, 5.22, .22, .22, 14), E(.08), E(-.1)); W.relief(p('#0c0c10'), ellipse(c, 5.22, .1, .1, 10), E(.12), E(-.1))
        line([(c - .98, 5.16), (c - .5, 5.48), (c, 5.62), (c + .5, 5.48), (c + .98, 5.16)], .05, '#cfc8b8', .1)
    for u in np.arange(-2.6, 2.61, .32): W.box(p(LINE), u - .025, u + .025, 0, 1.5, -1.6, -1.55)
    W.box(p(LINE), -2.7, 2.7, 1.35, 1.42, -1.62, -1.53)
    return p.models('Luna Park')


def scenic_railway():
    """Two laps of timber trestle, painted white, and the cream wall they stand behind."""
    K = park(); p = Paint(seen=1.3); out, inner = scenic_laps(); wood, rail, bulb = p(TIMBER, DARK), p('#8b8f92', DARK), p(BULB, LIT); W = Wall(144.9767798, -37.8672451, FACING, G).moved(d=-BACK)
    near = lambda P: (np.abs((P - W.O) @ W.U) < SPACING / 2 + 2.6) & ((P - W.O) @ W.N > -12)
    for P, off in ((out, near(out)), (inner, (np.abs((inner - W.O) @ W.U) < 4.4) & ((inner - W.O) @ W.N > -12))):
        track(rail, wood, P, 1.0, .1, 1, closed=True); sweep(wood, P, 1.7, .22, 0, -.3, True)
        for k in (-1, 1):
            sweep(wood, P, .1, .1, k * 1.1, 1.0, True)
            if P is out: sweep(bulb, P, .05, .05, k * 1.1, 1.09, True)
        n = len(P); i0 = np.where(off)[0]                                                                        # the trestle stops either side of the gate, which carries the track through itself
        run = P if not len(i0) else np.roll(P, -(i0[-1] + 1), axis=0)[:n - len(i0)]
        trestle(wood, run, G, 2.2, 3.3, .22, closed=not len(i0), both=False)
    wall = p('#eae0c8'); q = K.way['wall']
    for a, b in zip(q, q[1:]):
        A = wall_of(a, b, G); c = (np.r_[(a + b) / 2, G] - W.O); u, d = c @ W.U, c @ W.N
        if abs(u) < SPACING / 2 + 1.2 and d > -12: continue
        A.box(wall, -A.half, A.half, -1, 5.3, -.15, .15); A.box(p('#c9bb9a'), -A.half, A.half, 5.3, 5.45, -.2, .2)
    i = int(np.argmin(np.hypot(*(out[:, :2] - K.at(-15, -24)).T))); e, s, u = sides(out, True)                       # a train on the climb
    for j in range(3):
        at = out[i] - e[i] * 2.6 * j; F = Floor(*at[:2], math.degrees(math.atan2(e[i][0], e[i][1])))
        for b in (-.75, 0, .75): z = at[2] + e[i][2] / np.hypot(*e[i][:2]) * b; rings(p('#c43c22'), [F.P(np.array([-.5, .5, .5, -.5]), b + np.array([-.33, -.33, .33, .33]), z + h) for h in (.25, .95)])
    return p.models('The Great Scenic Railway')


def buildings():
    K = park(); Z = lambda h: G + h; out = []
    # the carousel's pavilion: eight arched sides under a scalloped parapet, a low roof, and the carousel of 1913 within
    p = Paint(seen=1.3); P = K.poly('carousel'); c = np.array(P.centroid.coords[0]); R = 12.3; cream = p('#e9e7e4')
    for W, h in walls(P, G):
        arch = Polygon([(-h + .9, -1), (h - .9, -1), (h - .9, 2.6)] + [((h - .9) * math.cos(t), 2.6 + 1.5 * math.sin(t)) for t in np.linspace(0, np.pi, 11)] + [(-h + .9, 2.6)])
        top = [(-h, 5.5), (-h + .5, 5.9), (-h + 1.0, 5.5), (-h + 2.0, 5.6), (-1.4, 6.5), (0, 6.8), (1.4, 6.5), (h - 2.0, 5.6), (h - 1.0, 5.5), (h - .5, 5.9), (h, 5.5)]
        W.relief(cream, Polygon([(-h, -1), (h, -1)] + top[::-1]).difference(arch).simplify(.001), 0, -.35)
        for a, b in zip(top, top[1:]): rod(p(BULB, LIT), W.P(*a, .03), W.P(*b, .03), .07)
        for u in (-h + .35, h - .35): rod(p('#d9a9bd'), W.P(u, 2.4, .2), W.P(u, 7.6, .2), .13)
        for u in (-2.4, -.9, .9, 2.4): W.box(p('#fff2d0', LIT), u - .18, u + .18, 4.55, 5.15, 0, .16)
        q = [((h - .9) * math.cos(t), 2.6 + 1.5 * math.sin(t)) for t in np.linspace(0, np.pi, 11)]
        for a, b in zip(q, q[1:]): rod(p(BULB, LIT), W.P(*a, .04), W.P(*b, .04), .06)
    spire(p('#a9aba9', DARK), np.array(P.buffer(-.4, join_style='mitre').exterior.coords)[:-1], Z(5.2), Z(7.9), .28); turned(p('#a9aba9', DARK), c, [(3.3, Z(7.8)), (3.3, Z(8.6)), (.1, Z(9.9))], 8)
    turned(p('#77675a', DARK), c, [(8.1, G - .5), (8.1, Z(.5))], 24); turned(p('#e8c873', LIT), c, [(7.7, Z(3.6)), (7.9, Z(4.3))], 24); turned(p('#d8c49a'), c, [(2.2, Z(.5)), (2.2, Z(4.0))], 12); from cities.sydney_luna_park import horse
    for r, n in ((7.3, 20), (6.1, 18), (4.9, 16), (3.7, 12)):
        for k in range(n): t = k * 2 * np.pi / n; horse(p, c + r * np.array([math.cos(t), math.sin(t)]), Z(1.1 + .22 * (k % 3)), math.degrees(-t), ('#e9e0d0', '#7d4f33', '#35302e', '#b58a5c')[(k + n) % 4], Z(3.7))
    out += p.models('Carousel')
    # the Luna Palace: a white castle of 1927 over the dodgems
    p = Paint(seen=1.3); P = K.poly('luna_palace'); white = p('#ecebe6'); slab(white, P, G - 1, Z(8.0)); slab(p('#b4b7b6', DARK), P.buffer(-.5, join_style='mitre'), Z(7.9), Z(8.1)); hats = ('#a8282a', '#9fb8ad', '#e0d3b0', '#3f5f4e')
    for W, h in walls(P, G):
        W.box(white, -h, h, 8.0, 8.5, -.35, 0); W.box(p('#8e2a2c'), -h, h, 3.9, 4.0, 0, .12)
        if h < 2.4: continue
        n = max(1, int(round(2 * h / 4.4))); b = 2 * h / n
        for i in range(n):
            u = -h + (i + .5) * b; W.relief(p('#39434c', GLASS), gothic(u, 4.5, 7.5, min(1.5, b * .36)), .05, -.1); W.relief(white, gothic(u, 4.4, 7.75, min(1.5, b * .36) + .18).difference(gothic(u, 4.3, 7.5, min(1.5, b * .36))).simplify(.001), .14, -.1); W.box(white, u - .05, u + .05, 4.5, 7.3, 0, .1); W.relief(p('#33282a', DARK), round_head(u, -.5, 3.1, min(1.5, b * .36)), .06, -.1)
        for i in range(n + 1): v = W.P(-h + i * b, 0, .1)[:2]; turned(white, v, [(.1, Z(5.0)), (.5, Z(5.8)), (.5, Z(9.5)), (.62, Z(9.7))], 8); turned(p(hats[i % 4]), v, [(.62, Z(9.7)), (.03, Z(11.5))], 8)
    c = K.at(-30.0, -122.0); c = np.array(P.exterior.coords)[int(np.argmin(np.hypot(*(np.array(P.exterior.coords) - K.at(-15, -99)).T)))]; turned(white, c, [(2.3, G - 1), (2.3, Z(9.6)), (2.6, Z(10.0)), (2.6, Z(10.9))], 14); turned(p('#a8282a'), c, [(2.3, Z(10.9)), (.05, Z(14.8))], 14)
    out += p.models('Luna Palace')
    # the railway's station: cream and orange under silver domes, minarets along its front
    p = Paint(seen=1.3); P = K.poly('station'); slab(p('#e6dfcd'), P, G - 1, Z(5.0)); slab(p('#c96f3a'), P.buffer(.12, join_style='mitre'), Z(5.0), Z(5.35)); slab(p('#a9aba9', DARK), P.buffer(-.3, join_style='mitre'), Z(5.3), Z(5.5))
    for W, h in walls(P, G):
        W.box(p('#8c2f2f'), -h, h, 3.1, 3.5, 0, .1)
        if h > 3:
            n = int(h / 1.5)
            for i in range(n): u = -h + (i + .5) * 2 * h / n; W.relief(p('#4a3a44', DARK), round_head(u, .1, 2.8, .85), .05, -.1); turned(p('#cf8a3c'), W.P(u - h / n, 0, .2)[:2], [(.22, G), (.22, Z(5.9)), (.1, Z(6.2)), (.1, Z(7.0)), (.25, Z(7.3)), (.03, Z(8.0))], 6)
    for x, y in ((-41.9, -103.0), (-47.0, -115.5)):
        c = K.at(x, y); turned(p('#e6dfcd'), c, [(2.7, Z(5.3)), (2.7, Z(7.3))], 12); turned(p('#c96f3a'), c, [(2.85, Z(7.3)), (2.85, Z(7.5))], 12)
        t = np.arange(12); gores([p('#c3c6c9'), p('#aeb2b6')], c, [(2.45, Z(7.5)), (2.75, Z(8.3)), (2.5, Z(9.3)), (1.6, Z(10.2)), (.5, Z(10.8)), (.05, Z(11.3))], 16)
    out += p.models('Scenic Railway station')
    p = Paint(seen=1.3); P = K.poly('ghost_train'); slab(p('#4b4360', DARK), P, G - 1, Z(5.6)); slab(p('#35304a', DARK), P.buffer(.2, join_style='mitre'), Z(5.6), Z(5.9)); slab(p('#a9aba9', DARK), P.buffer(-.1, join_style='mitre'), Z(5.8), Z(6.0))
    for W, h in walls(P, G):
        if W.N[0] > .6 and h > 2: W.box(p('#6f5a3c'), -h, h, 5.6, 7.2, -.3, .1); W.relief(p('#1a1620', DARK), gothic(-h * .5, -.5, 3.4, 1.1), .08, -.1); W.relief(p('#1a1620', DARK), gothic(h * .5, -.5, 3.4, 1.1), .08, -.1); strokes(W, p('#b9f08a', LIT), CAPS, 'GHOST TRAIN', -2.95, 5.95, .85, .38, .16, .055, .2, 0)
    out += p.models('Ghost Train')
    p = Paint(seen=1.3)
    for n, h, col, trim in (('cafe', 5.2, '#e5d7b4', '#8c2f2f'), ('gift', 3.9, '#d9c38c', '#35518f'), ('tickets', 3.3, '#7a5ba0', '#d8502c')):
        P = K.poly(n); slab(p(col), P, G - 1, Z(h)); slab(p(trim), P.buffer(.25, join_style='mitre'), Z(h), Z(h + .25)); slab(p('#a9aba9', DARK), P.buffer(.05, join_style='mitre'), Z(h + .2), Z(h + .35))
        for W, a in walls(P, G):
            if a > 1.6 and W.N[0] > -.3:
                m = max(1, int(a / 1.2))
                for i in range(m): u = -a + (i + .5) * 2 * a / m; W.box(p('#3a4450', GLASS), u - .65, u + .65, .9, 2.5, -.1, .05)
                W.relief(p(trim), rect(-a, 2.75, a, 2.9), .9, 0)
    out += p.models('Luna Park cafe and shops')
    p = Paint(seen=1.3); P = K.poly('food'); q = np.array(P.minimum_rotated_rectangle.exterior.coords); i = int(np.argmax(np.hypot(*(q[1:3] - q[:2]).T))); ax = q[i + 1] - q[i]; F = Floor(*np.array(P.centroid.coords[0]), math.degrees(math.atan2(*ax)))   # an old green and cream tram, serving food
    F.relief(p('#2f6b45'), rect(-1.15, -4.5, 1.15, 4.5), Z(1.5), Z(.4)); F.relief(p('#e9dca6'), rect(-1.15, -4.5, 1.15, 4.5), Z(2.9), Z(2.4)); F.relief(p('#39434c', GLASS), rect(-1.1, -4.4, 1.1, 4.4), Z(2.4), Z(1.5)); F.relief(p('#8d8f8c', DARK), rect(-1.0, -4.4, 1.0, 4.4), Z(3.15), Z(2.9))
    for w in np.arange(-4.4, 4.5, 1.1): F.relief(p('#e9dca6'), rect(-1.15, w - .07, 1.15, w + .07), Z(2.4), Z(1.5))
    for w in (-2.2, 2.2): F.relief(p('#2b2b2b', DARK), rect(-.9, w - .8, .9, w + .8), Z(.5), G - .1)
    return out + p.models('Luna Park tram')


def rides():
    K = park(); Z = lambda h: G + h; out = []; mid = lambda n: np.array(K.poly(n).centroid.coords[0]); around = lambda c, r, n, ph=0.0: [(c + r * np.array([math.cos(t), math.sin(t)]), math.degrees(-t)) for t in ph + np.arange(n) * 2 * np.pi / n]
    steel = '#e4e3de'
    def block(m, c, a, b, bearing, z0, z1, k=1.0): R = square(c, a, bearing, b); rings(m, [np.column_stack([np.asarray(c) + (R - c) * s, np.full(4, z)]) for s, z in ((1, z0), (k, z1))])
    p = Paint(seen=1.3); W = Wall(0, 0, 0, G).moved(turn=60); W.O = np.array([*K.at(22.8, -80.5), G]); hues = ('#c43a34', '#e6c02f', '#2f68ae', '#3f9a58')
    def car(q, k): turned(p(hues[k % 4]), q[:2], [(.5, q[2] - 1.9), (.8, q[2] - 1.6), (.8, q[2] - 1.0)], 8); turned(p('#efe9da'), q[:2], [(.95, q[2] - .1), (.1, q[2] + .25)], 8); rod(p(steel), pt(q, q[2] - 1.1), pt(q, q[2]), .08)
    big_wheel(W, 7.4, 9.0, 12, p(steel), p(BULB, LIT), car, half=.8, rings_at=(1.0, .7))
    for d in (-1.3, 1.3):
        for u in (-4, 4): rod(p('#b5342c'), W.P(u, -.5, d * 1.5), W.P(0, 9.0, d), .3)
    block(p('#8d9093', DARK), W.O[:2], 5.5, 2.6, 120, G - .5, Z(.5)); out += p.models('Sky Rider')
    p = Paint(seen=1.3); c = K.at(-46.3, -131.0); lattice(p('#3a7ab8'), c, G - .4, Z(14.2), .55, 1.5, .16, .08); turned(p('#e6c02f'), c, [(.9, Z(14.2)), (1.1, Z(14.7)), (.1, Z(15.6))], 10); block(p('#c43a34'), c, 1.5, 1.5, 20, Z(1.0), Z(2.2)); turned(p('#8d9093', DARK), c, [(2.6, G - .4), (2.6, Z(.4))], 12); out += p.models('Coney Island Drop')
    p = Paint(seen=1.3); c = mid('enterprise'); turned(p('#77706a', DARK), c, [(9.3, G - .5), (9.3, Z(.35))], 24); turned(p('#3c4a9a'), c, [(1.3, Z(.4)), (1.1, Z(2.4)), (.3, Z(2.9))], 12)   # lying flat, as it does between rides
    for i, (q, b) in enumerate(around(c, 7.7, 20)):
        rod(p('#d9dce2'), pt(c, Z(1.9)), pt(q, Z(1.9)), .16); block(p(('#c8343a', '#e8b72e', '#4c8ac4')[i % 3]), q, .95, .8, b, Z(.8), Z(2.1), .85); rod(p(BULB, LIT), pt(c + (q - c) * .25, Z(2.05)), pt(c + (q - c) * .85, Z(2.05)), .06)
    out += p.models('Enterprise')
    p = Paint(seen=1.3); c = mid('spider'); turned(p('#77706a', DARK), c, [(8.6, G - .5), (8.6, Z(.3))], 24); turned(p('#26282c'), c, [(1.5, Z(.3)), (1.1, Z(2.4)), (1.5, Z(3.2)), (.2, Z(4.0))], 12)
    for i, (q, b) in enumerate(around(c, 6.3, 8)):
        z = Z(1.6 + 1.3 * (1 + math.sin(i * 1.57)) / 2 + .6); k = c + (q - c) * .55; rod(p('#26282c'), pt(c, Z(2.7)), pt(k, z + 1.4), .3); rod(p('#26282c'), pt(k, z + 1.4), pt(q, z + .4), .24); turned(p(('#c8343a', '#4aa05a')[i % 2]), q, [(.5, z - 1.0), (1.0, z - .6), (1.0, z), (.85, z + .1)], 10)
    out += p.models('Spider')
    p = Paint(seen=1.3); P = K.poly('dragon'); q = np.array(P.minimum_rotated_rectangle.exterior.coords); i = int(np.argmax(np.hypot(*(q[1:3] - q[:2]).T))); ax = q[i + 1] - q[i]; L = np.hypot(*ax); c = mid('dragon'); F = Floor(*c, math.degrees(math.atan2(*ax)))   # a boat hung from a pair of frames
    sec = lambda w, half, z0, z1: F.P(np.array([-half * .4, half * .4, half, -half]), w, np.array([z0, z0, z1, z1])); H = [sec(w, 1.25 * (1 - .75 * abs(w / 5.2) ** 2.5), Z(1.2 + 2.6 * abs(w / 5.2) ** 2.2), Z(2.5 + 3.0 * abs(w / 5.2) ** 2.4)) for w in np.linspace(-5.2, 5.2, 11)]; rings(p('#3d8a4f'), H)
    for w in (-5.3, 5.3): s = np.sign(w); rod(p('#3d8a4f'), F.P(0, w, Z(5.0)), F.P(0, w + s * .5, Z(6.6)), .4); rod(p('#d6a52c'), F.P(0, w + s * .5, Z(6.6)), F.P(0, w + s * 1.3, Z(6.5)), .5)
    for w in np.linspace(-3.4, 3.4, 7): F.relief(p('#c8343a'), rect(-.95, w - .2, .95, w + .2), Z(3.1 + 1.0 * abs(w / 5.2) ** 2), Z(2.4))
    for u in (-1.9, 1.9):
        for w in (-3.9, 3.9): rod(p('#d6a52c'), F.P(u, w, G - .4), F.P(u, 0, Z(8.6)), .34)
    rod(p('#d6a52c'), F.P(-2.0, 0, Z(8.6)), F.P(2.0, 0, Z(8.6)), .4)
    for w in (-3.6, 3.6): rod(p(steel), F.P(0, 0, Z(8.6)), F.P(0, w, Z(3.6)), .2)
    F.relief(p('#8a7a5c', DARK), rect(-2.6, -L / 2, 2.6, L / 2), Z(.4), G - .4); out += p.models('Twin Dragon')
    p = Paint(seen=1.3); c = mid('arabian'); turned(p('#8a7a6a', DARK), c, [(7.0, G - .5), (7.0, Z(.3))], 24); turned(p('#e8b9c6'), c, [(1.1, Z(.3)), (.9, Z(2.6))], 10); gores([p('#3f86c4'), p('#e08a34')], c, [(1.6, Z(2.6)), (1.9, Z(3.2)), (1.4, Z(4.0)), (.05, Z(5.0))], 12)
    for i, (q, b) in enumerate(around(c, 5.2, 10)): z = Z(.7 + .8 * (i % 2)); rod(p('#d9dce2'), pt(c, Z(1.4)), pt(q, z), .14); block(p(('#e7a9bb', '#a9d3e4')[i % 2]), q, .8, 1.0, b, z, z + .8); block(p(('#a9d3e4', '#e7a9bb')[i % 2]), q, .95, 1.1, b, z + 1.9, z + 2.0); [rod(p('#eeeeea'), pt(v, z + .8), pt(v, z + 1.9), .06) for v in square(q, .7, b, .9)]
    k = K.at(-19.5, -90.0); turned(p('#d8c48c'), k, [(1.5, G - .3), (1.5, Z(2.7))], 8, .39); turned(p('#a8442c'), k, [(1.7, Z(2.7)), (1.7, Z(2.95))], 8, .39); gores([p('#3f86c4'), p('#e0782c')], k, [(1.75, Z(2.95)), (2.15, Z(3.6)), (2.0, Z(4.4)), (1.2, Z(5.2)), (.35, Z(5.8)), (.05, Z(6.2))], 12); rod(p('#d6a52c'), pt(k, Z(6.1)), pt(k, Z(6.9)), .1)
    out += p.models('Arabian Merry')
    p = Paint(seen=1.3); c = mid('surge'); turned(p('#77706a', DARK), c, [(6.0, G - .5), (6.0, Z(.4))], 16); rod(p('#2c3f8c'), pt(c + (2.6, 0), Z(.3)), pt(c + (.9, 0), Z(6.4)), 1.0); a = np.array([math.cos(.4), math.sin(.4)]); rod(p('#2c3f8c'), pt(c + (.9, 0), Z(6.4)), pt(c + (-1.2, 0), Z(6.9)), .9); hub = pt(c + (-1.2, 0), Z(6.9))   # an arm, and six spokes of seats on its turning head
    for i in range(6): t = i * np.pi / 3; tip = hub + [-.3, 4.0 * math.cos(t), 4.0 * math.sin(t)]; rod(p('#e8b72e'), hub, tip, .3); v = tip[:2]; block(p(('#c8343a', '#e8b72e')[i % 2]), v, .45, .95, 0, tip[2] - 1.1, tip[2] + .1)
    out += p.models('The Power Surge')
    p = Paint(seen=1.3); c = mid('supernova'); turned(p('#77706a', DARK), c, [(5.3, G - .5), (5.3, Z(.5))], 20); F = Floor(*c, 25.0)                       # a pendulum between two frames
    for u in (-2.2, 2.2):
        for w in (-3.6, 3.6): rod(p('#3d3f8f'), F.P(u, w, G), F.P(u * .7, 0, Z(9.0)), .42)
    rod(p('#3d3f8f'), F.P(-1.7, 0, Z(9.0)), F.P(1.7, 0, Z(9.0)), .5); rod(p('#d9dce2'), pt(c, Z(2.4)), pt(c, Z(9.0)), .45); rod(p('#d9dce2'), pt(c, Z(9.0)), pt(c, Z(12.5)), .55); turned(p('#c8343a'), c, [(.9, Z(12.2)), (.9, Z(13.3))], 10)
    for i, (q, b) in enumerate(around(c, 2.3, 10)): rod(p('#3d3f8f'), pt(c, Z(2.2)), pt(q, Z(2.2)), .14); block(p(('#c8343a', '#2f68ae')[i % 2]), q, .4, .35, b, Z(1.1), Z(2.5))
    out += p.models('Supernova')
    p = Paint(seen=1.3); P = K.poly('pharaoh'); q = np.array(P.minimum_rotated_rectangle.exterior.coords); i = int(np.argmax(np.hypot(*(q[1:3] - q[:2]).T))); ax = q[i + 1] - q[i]; c = mid('pharaoh'); bear = math.degrees(math.atan2(*ax)); W = Wall(0, 0, 0, G).moved(turn=bear + 90); W.O = np.array([*c, G])   # Pharaoh's Curse: two double arms on a mast, each with a counterweight and a car of riders
    W.box(p('#ece9e2'), -.5, .5, -.5, 10.0, -.4, .4); W.box(p('#3f7fb8'), -1.0, 1.0, 10.0, 11.6, -1.2, 1.2)
    for d, t in ((1.5, math.radians(-18)), (-1.5, math.radians(198))):
        v = np.array([math.cos(t), math.sin(t)]); far = (v[0] * 7.6, 10.8 + v[1] * 7.6); near = (-v[0] * 8.6, 10.8 - v[1] * 8.6); rod(p('#ece9e2'), W.P(*near, d), W.P(*far, d), .8, .6); s = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        rings(p('#2f4f86'), [W.P(near[0] + .75 * np.cos(s), near[1] + .75 * np.sin(s), d + x) for x in (-.5, .5)]); rings(p('#c8343a'), [W.P(near[0] + .55 * np.cos(s), near[1] + .55 * np.sin(s), d + x) for x in (-.55, .55)])
        o = np.sign(far[0]); lean = .22 * o; hull = [(far[0] + o * 1.1 + lean * z - .0, far[1] + z) for z in np.linspace(-4.4, 4.4, 9)]
        rings(p('#ece9e2'), [W.P(np.array([x - .35, x + .35, x + .35, x - .35]) + o * .6 * (abs(z - far[1]) / 4.4) ** 2 * -1, z, d + np.array([-.9, -.9, .9, .9])) for x, z in hull])
        for x, z in hull[1:-1]: W.box(p('#c2242c'), *sorted((x - o * .25, x - o * 1.0)), z - .35, z + .35, d - .8, d + .8)
    F = Floor(*c, bear); W2 = np.array([-W.N[0], -W.N[1]])
    for x, r, h in ((-4.6, 2.6, 4.0), (3.0, 3.2, 5.0), (.2, 1.8, 2.6)): spire(p('#b3996a'), square(c + W.U[:2] * x + W2 * 3.4, r, bear), G - .3, Z(h))
    slab(p('#b5a27c', DARK), P, G - .4, Z(.9)); out += p.models("Pharaoh's Curse")
    p = Paint(seen=1.3); q, d, T = spaced(K.line('beetle_a', 'beetle_b'), 1.1, True); k = T * .45; P = np.column_stack([q, G + heights(d, [(0, 1.4), (T * .16, 1.5), (T * .34, 3.6), (T * .52, 1.7), (T * .68, 2.9), (T * .84, 3.9), (T, 1.4)])]); track(p('#63a83c'), p('#8fc066'), P, .8, .1, 2, p('#63a83c'), closed=True, deep=.28); posts(p('#63a83c'), P, G, 4, .16, closed=True, foot=.3)
    for j in range(5): t = P[j]; block(p(('#c8343a', '#e6c02f', '#3f86c4')[j % 3]), t[:2], .45, .5, math.degrees(math.atan2(*(P[j + 1] - P[j])[:2])), t[2] + .1, t[2] + .9, .8)
    return out + p.models('Speedy Beetle')


def luna_park(): return luna_gate() + scenic_railway() + buildings() + rides()
