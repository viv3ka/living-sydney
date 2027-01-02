"""The Mutual Store, 256 Flinders Street, on the corner of Degraves Street (Reed, Smart and Tappin, the store of 1872 rebuilt in 1891, as its front says): red brick and cream
render in five storeys over the shops, two broad bays of four lights under open pediments either side of a canted bay, and over all a
seated woman with a staff, on a block above a round window.

Sources: cities/melbourne_flinders.py has them for the whole street. This front is read off "Heritage building at 258 Flinders Street, Melbourne
(52096155055)", its camera solved from the survey's corners and cornices (they come back within 0.1 m) and the front flattened to
scale; the crest off "Mutual Store Building Flinders Street". Levels and places good to about 0.1 m on the wall's plane. Estimated: how far
each part stands out, the Degraves Street side (no photograph here is square to it), and the roof's glass storeys behind, which the council's
tiers give and which are drawn with the flats of 2006 (empire.py). The friezes' scrolls are blocked out as raised panels with bosses, the lions' heads and the crest's fruits as rounded masses.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from cities.flinders.kit import Kit, DARK, GLASS, FOOT, Mesh, LIT
from cities.painted import ENGLISHBRICK
from cities.classical import gon

B, A0, A1 = -47.35, 0.0, 20.3
CREAM, SHADOW, BRICK, GREEN = '#cfc3a4', '#b5a888', '#96473a', '#22443a'
# the lights of the left bay; the right one's are theirs mirrored about the middle
MID, LIGHTS, PILASTERS = 10.1, [(1.17, 2.2), (2.72, 3.72), (4.22, 5.25), (5.82, 6.92)], [(0, .8), (7.1, 7.86)]
mirror = lambda q: sorted((2 * MID - b, 2 * MID - a) for a, b in q)


def mutual():
    K = Kit(); W = K.front(B); cream, shadow, green = K.c(CREAM), K.c(SHADOW), K.c(GREEN); brick = K.c(BRICK, .42, ENGLISHBRICK); stone = K.c('#8f887b'); glass = K.glass
    K.block(K.c('#a8917a'), -93.9, B - .5, A0 + .05, A1 - .45, FOOT, 29.5); K.roof(K.lead, -93.6, B - .8, A0 + .3, A1 - .6, 29.5)
    F4, F3, F2, F1 = (26.1, 27.95), (21.75, 24.25), (16.5, 19.6), (11.65, 14.95)            # each storey's lights, sill to crown
    bays = [(.8, 7.1, LIGHTS), (MID * 2 - 7.1, MID * 2 - .8, mirror(LIGHTS))]
    for u0, u1, L in bays:
        in_ = [(a, b) for a, b in L]; big = (L[1][0], L[2][1])
        # the first floor: a great arch between two small ones
        K.pierced(W, brick, u0, u1, 11.6, 15.55, [(*L[0], *F1), (*big, *F1), (*L[3], *F1)], -.04, -.5)
        for (a, b), sp in ((L[0], 14.43), (big, 13.68), (L[3], 14.43)):
            c, r = (a + b) / 2, (b - a) / 2; K.head(W, brick, a, b, sp, 14.95, -.04); K.ring(W, cream, c, sp, r, .27, .1, legs=max(0, sp - 13.84))
            W.relief(cream, Polygon([(c - .12, 14.9), (c + .12, 14.9), (c + .17, 15.5), (c - .17, 15.5)]), .24, -.05)
            K.sash(W, green, a, b, *F1, [c] if r > .8 else [], [13.72] + ([] if r < .8 else []))
            if r > .8:
                for x in (c - .62, c + .62): W.box(green, x - .035, x + .035, 13.74, 14.7, -.34, -.22)
        for a, b in ((u0, L[0][0]), (L[0][1], big[0]), (big[1], L[3][0]), (L[3][1], u1)):
            if b - a > .05: W.box(cream, a - .05, b + .05, 13.52, 13.84, -.45, .09); W.box(cream, a - .04, b + .04, 11.6, 11.84, -.45, .07)
        for x in ((L[0][1] + big[0]) / 2, (big[1] + L[3][0]) / 2): W.relief(cream, Polygon([(x - .19, 15.5), (x - .19, 15.2), (x, 15.06), (x + .19, 15.2), (x + .19, 15.5)]), .2, -.05)
        K.course(W, cream, u0, u1, [(15.5, 15.6, .1), (15.6, 15.74, .17)], (0, 0))
        # the second: four shouldered lights between brick piers banded in cream, and the scrolled frieze over them
        K.pierced(W, brick, u0, u1, 15.74, 19.3, [(a, b, 16.5, 19.3) for a, b in L], -.04, -.5); W.box(cream, u0, u1, 16.36, 16.54, -.5, .1)
        K.pierced(W, cream, u0, u1, 19.3, 21.0, [(a, b, 19.3, 19.6) for a, b in L], .0, -.5)
        for a, b in L: K.head(W, cream, a, b, 19.3, 19.6, 0, flat=True); K.sash(W, green, a, b, *F2, [], [17.4, 18.35])
        ends = [(u0, L[0][0])] + [(L[i][1], L[i + 1][0]) for i in range(3)] + [(L[3][1], u1)]
        for i, (a, b) in enumerate(ends):
            W.box(cream, a - .03, b + .03, 18.38, 18.74, -.45, .07)
            if 0 < i < 4: c = (a + b) / 2; W.box(cream, c - .17, c + .17, 16.75, 17.2, -.04, .12); W.box(cream, c - .2, c + .2, 17.2, 17.4, -.04, .22); W.prism(cream, [(c + .11 * x, .1 + .1 * y) for x, y in ((-1, 0), (1, 0), (.6, 1), (-.6, 1))], 16.85, 17.1)
        m0, m1 = L[1][0] - .55, L[2][1] + .35; W.box(cream, m0, m1, 19.72, 21.0, -.1, .08); W.box(shadow, m0 + .05, m1 - .05, 20.62, 21.0, 0, .1)
        frieze(W, cream, m0 + .1, m1 - .1, 20.81, .15)
        # the third: round heads on leafy capitals
        K.pierced(W, brick, u0, u1, 21.4, 25.05, [(a, b, *F3) for a, b in L], -.04, -.5)
        for a, b in L:
            c = (a + b) / 2; r = (b - a) / 2; K.head(W, brick, a, b, 23.74, 24.25, -.04); K.ring(W, cream, c, 23.76, r, .24, .1)
            W.relief(cream, Polygon([(c - .1, 24.2), (c + .1, 24.2), (c + .15, 24.78), (c - .15, 24.78)]), .24, -.05); K.sash(W, green, a, b, *F3, [], [22.75, 23.72])
        for i, (a, b) in enumerate(ends): W.relief(cream, Polygon([(a + .03, 23.42), (b - .03, 23.42), (b + .1, 23.64), (b + .1, 23.78), (a - .1, 23.78), (a - .1, 23.64)]), .16, -.45)
        K.course(W, cream, u0, u1, [(25.05, 25.3, .1), (25.3, 25.42, .22), (25.42, 25.6, .36)], (0, 0))
        c = (L[1][0] + L[2][1]) / 2 - .05; W.relief(cream, Polygon([(c - 1.95, 25.6), (c + 1.95, 25.6), (c, 26.42)]), .14, -.1); K.raking(W, cream, c, 2.0, 25.58, .82, .17, .4)
        W.prism(cream, [(c + x, .14 + y) for x, y in ((-.26, 0), (.26, 0), (.18, .16), (-.18, .16))], 25.72, 26.12)
        for e in (-1, 1): W.relief(cream, Polygon([(c + e * .32, 25.68), (c + e * 1.1, 25.68), (c + e * .8, 25.86), (c + e * .36, 26.0)]), .22, 0)
        for x, e in ((L[1][0] - .1, 1), (L[2][1] + .1, -1)): scroll(W, cream, x - e * .4, 21.42, e)
        # the fourth: square lights between brick piers
        K.pierced(W, brick, u0, u1, 25.6, 27.95, [(a, b, *F4) for a, b in L], -.04, -.5)
        for a, b in L: K.sash(W, green, a, b, *F4, [], [27.0]); W.box(cream, a - .08, b + .08, 26.0, 26.1, -.3, .06)
        for a, b in ends: W.box(cream, a - .04, b + .04, 28.0, 28.28, -.45, .1)
        W.box(cream, u0, u1, 27.95, 29.2, -.5, .0); K.course(W, cream, u0, u1, [(28.28, 28.4, .14)], (0, 0))
        # the open pediment over it, its broken rakes, a laden block between them and a pedestal
        c = (u0 + u1) / 2 + (-.05 if u0 < 5 else .05); W.box(cream, u0 - .7, u1 + .7, 29.75, 30.3, -.75, -.05)
        W.relief(cream, Polygon([(c - 4.35, 29.85), (c + 4.35, 29.85), (c + 1.25, 31.5), (c + .6, 31.75), (c - .6, 31.75), (c - 1.25, 31.5)]), -.02, -.7)
        for e in (-1, 1):
            W.relief(cream, Polygon([(c + e * 4.6, 29.83), (c + e * 1.2, 31.5), (c + e * 1.2, 31.74), (c + e * 4.72, 29.98)]), .8, -.1); W.relief(cream, Polygon([(c + e * 4.1, 29.86), (c + e * 1.25, 31.28), (c + e * 1.25, 31.5), (c + e * 4.5, 29.88)]), .5, -.1)
            for t in (.18, .4, .62, .84): x = 4.3 - 3.0 * t; z = 29.83 + 1.67 * (4.6 - x) / 3.4; W.relief(cream, Polygon([(c + e * (x + .13), z - .33 - .06), (c + e * (x - .13), z - .33 + .06), (c + e * (x - .13), z - .02), (c + e * (x + .13), z - .14)]), .68, .0)
        K.brackets(W, cream, [c - .75, c + .75], .1, 30.95, 31.5, .4)
        W.box(cream, c - .95, c + .95, 29.85, 30.1, 0, .32); fruit(K, W, cream, c, 30.1)
        W.box(cream, c - .33, c + .33, 31.5, 32.45, -.5, .06); W.box(cream, c - .42, c + .42, 32.3, 32.45, -.55, .14)
        W.prism(cream, [(c + .3 * math.cos(t), -.2 + .24 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], 32.45, 32.72, 1.1)
        for e in (-1, 1): W.moved(u=c + e * .2, w=32.72, d=-.2).relief(cream, Polygon([(.17 * math.cos(t), .17 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]), .22, -.22)
    for c in (.45, A1 - .45): W.box(cream, c - .42, c + .42, 29.8, 31.35, -.7, .02); W.box(cream, c - .5, c + .5, 31.2, 31.4, -.78, .1)
    # giant pilasters of painted brick, their consoles, scrolled capitals and fluted blocks
    for a, b in PILASTERS + mirror(PILASTERS):
        W.box(cream, a, b, FOOT + 7.7, 29.2, -.5, .12); c = (a + b) / 2
        W.box(cream, a - .05, b + .05, 13.8, 13.95, 0, .22); W.box(cream, a - .05, b + .05, 11.55, 11.7, 0, .3)
        for x in (a + .2, b - .2): o = W.moved(u=x); K.scrolled(cream, o, .15, 11.75, 13.1, .34)
        for e in (-1, 1): W.moved(u=c + e * .33, w=20.02, d=.1).relief(cream, Polygon([(.15 * math.cos(t), .15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]), .16, 0)
        W.relief(cream, Polygon([(c - .33, 20.02), (c - .2, 19.86), (c, 19.8), (c + .2, 19.86), (c + .33, 20.02)]), .24, .05); W.box(cream, a - .07, b + .07, 20.15, 20.3, 0, .24)
        K.row(W, cream, a + .04, b - .04, .125, 20.52, 20.95, .19, .6); W.box(cream, a - .04, b + .04, 20.4, 20.5, 0, .2)
        K.course(W, cream, a - .03, b + .03, [(25.05, 25.3, .2), (25.3, 25.42, .32), (25.42, 25.6, .46)], (1, 1), 0)
        K.brackets(W, cream, [c - .28, c + .28], .1, 28.5, 29.28, .62)
    # the two cornices that run the whole front, breaking forward over the pilasters
    K.course(W, cream, A0, A1, [(20.98, 21.08, .2), (21.2, 21.3, .74), (21.3, 21.4, .84)], (.4, .4)); K.row(W, cream, A0 + .1, A1 - .1, .56, 21.06, 21.2, .6, .42)
    K.course(W, cream, A0, A1, [(28.96, 29.08, .16), (29.32, 29.46, .8), (29.46, 29.72, .9), (29.72, 29.82, .98)], (.5, .5))
    repeat_brackets(K, W, cream, .95, 6.95); repeat_brackets(K, W, cream, 8.05, 12.15); repeat_brackets(K, W, cream, 13.25, 19.25)
    # the plinth over the awning
    K.course(W, cream, A0, A1, [(10.3, 10.55, .26), (10.55, 11.4, .14), (11.4, 11.6, .24)], (.3, .3), -.5)
    bay(K, W, cream, shadow, brick, green); entrance(K, W, cream, stone, green); crest(K, W, cream, green)
    # shops under the awnings: the bank's black one, the door's glass arch, a grey one that runs on round the corner
    K.shops(W, A0, 8.3, 9.6, stone, 2, d=.02); K.shops(W, 11.9, A1, 9.6, stone, 2, d=.02)
    K.awning(W, A0, 8.55, 9.95, K.c('#1f2023')); K.awning(W, 11.75, A1 + 1.2, 9.85, K.c('#7e8b92'), t=.35)
    # Degraves Street: painted brick, a window to each light well and floor
    E = K.east(A1); cols = [(x, x + 1.2) for x in np.arange(50.6, 92, 3.45)]; rows = [(11.7, 14.2), (16.4, 18.9), (21.6, 24.0), (26.0, 27.9)]
    K.grid(E, K.c('#b9ad95'), green, 47.85, 93.9, FOOT, 29.75, cols, rows, sill=cream); E.box(cream, 47.3, 93.9, 29.5, 29.95, -.46, .1); E.box(cream, 47.3, 93.9, 21.1, 21.35, -.1, .14)
    N = K.back(-93.9); N.box(K.c('#a59a86'), -A1, -A0, FOOT, 29.75, -.1, .05)
    return K.p.models('The Mutual Store')


def glass_storeys(K):
    """The flats' two floors on its roof, which belong to the Empire Apartments (empire.py)."""
    # the glass storeys added in 2006, set back behind the crest
    steel, pane = K.c('#3f4a52'), K.p('#33474f', GLASS); K.block(steel, -93.1, -52.55, .8, 18.45, 29.5, 34.9); K.roof(K.lead, -93.3, -52.2, .6, 18.7, 34.9); K.block(K.zinc, -86.4, -56.1, 5.7, 10.7, 34.9, 36.0)
    K.block(steel, -52.6, -49.5, 4.45, 15.15, 29.5, 34.8); K.block(K.lead, -52.5, -49.3, 4.3, 15.3, 34.8, 34.98)
    G = K.front(-49.5); G.box(pane, 4.6, 15.0, 30.1, 33.0, -.1, .08); G.box(K.dark, 4.5, 15.1, 33.0, 34.75, -.1, .06)
    for x in np.linspace(4.6, 15.0, 8): G.box(steel, x - .05, x + .05, 29.9, 34.75, 0, .15)
    for W2, r in ((K.east(18.45), (53, 92.5)), (K.west(.8), (-92.5, -53))):
        W2.box(pane, *r, 31.0, 34.2, -.1, .08)
        for x in np.linspace(*r, 16): W2.box(steel, x - .05, x + .05, 30.2, 34.8, 0, .15)


def repeat_brackets(K, W, m, u0, u1):
    from cities.flinders.kit import repeat
    repeat(m, W, u0, u1, .53, lambda t, w, st: K.scrolled(t, w, .1, 28.5, 29.3, .6))


def frieze(W, m, u0, u1, w, h):
    """Scrolling leaves either side of a boss, in low relief."""
    c = (u0 + u1) / 2; W.relief(m, Polygon([(c + .17 * math.cos(t), w + h * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]), .2, 0); n = round((c - .25 - u0) / .36); st = (c - .25 - u0) / n
    for e in (-1, 1):
        for i in range(n):
            x = c + e * (.25 + (i + .5) * st); k = 1 if i % 2 else -1
            W.relief(m, Polygon([(x - e * st * .5, w - k * h * .6), (x - e * st * .1, w - k * h), (x + e * st * .4, w - k * h * .3), (x + e * st * .3, w + k * h * .75), (x - e * st * .15, w + k * h * .8), (x, w + k * .1 * h), (x - e * st * .2, w - k * h * .2)]), .165, 0)


def scroll(W, m, u, w, e):
    """One of the two volutes that lie on the main cornice, its curl toward the middle."""
    W.relief(m, Polygon([(u - e * .55, w), (u + e * .75, w), (u + e * .85, w + .2), (u + e * .72, w + .42), (u + e * .5, w + .46), (u + e * .15, w + .22), (u - e * .3, w + .1)]), .5, .12)
    W.moved(u=u + e * .6, w=w + .25).relief(m, Polygon([(.12 * math.cos(t), .12 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]), .58, .4)


def fruit(K, W, m, c, w):
    """The basket heaped with fruit under each pediment."""
    for x, y, r in ((0, .2, .26), (-.3, .16, .2), (.3, .16, .2), (-.55, .12, .15), (.55, .12, .15), (0, .5, .17), (-.18, .42, .14), (.18, .42, .14)):
        K.blob(W, m, c + x, w + y, .12, r)


def bay(K, W, cream, shadow, brick, green):
    """The canted bay up the middle, three storeys high, on a wall of its own behind."""
    c, hw, side, out = MID, 1.06, 1.62, .72; u0, u1 = 7.86, 2 * MID - 7.86
    outer = lambda g: [(c - side - g * .6, -.3), (c - side - g * .6, -.02), (c - hw - g * .5, out + g), (c + hw + g * .5, out + g), (c + side + g * .6, -.02), (c + side + g * .6, -.3)]
    def band(z0, z1, g, m=None): W.prism(m or cream, outer(g), z0, z1)
    for z0, z1, m in ((11.6, 15.55, brick), (15.74, 19.3, brick), (19.3, 21.0, cream), (21.4, 25.05, brick), (25.6, 27.95, brick), (27.95, 29.2, cream)):
        if z0 > 25: continue
        for a, b in ((u0, c - side + .05), (c + side - .05, u1)): W.box(m, a, b, z0, z1, -.5, -.02)
    ang = math.degrees(math.atan2(side - hw, out)) ; length = math.hypot(side - hw, out); turn = 90 - ang
    L = W.moved(u=c - (side + hw) / 2, d=out / 2, turn=turn); R = W.moved(u=c + (side + hw) / 2, d=out / 2, turn=-turn); Fr = W.moved(u=c, d=out)
    for Q, h, lw in ((L, length / 2, .27), (Fr, hw, .55), (R, length / 2, .27)):
        for z0, z1, sp, cr, m in ((11.6, 15.55, 14.43 if lw < .5 else 14.5, 14.95 if lw < .5 else 15.02, brick), (15.74, 19.9, 19.35, 19.62, brick), (21.4, 25.15, 24.0, 24.27 if lw < .5 else 24.5, brick)):
            sill = {11.6: 11.7, 15.74: 16.62, 21.4: 21.85}[z0]; K.pierced(Q, m, -h, h, z0, z1, [(-lw, lw, sill, cr)], 0, -.3)
            K.head(Q, m, -lw, lw, sp, cr, 0, -.3, 5, flat=z0 == 15.74)
            K.sash(Q, green, -lw, lw, sill, cr, [], [13.72] if z0 == 11.6 else [17.4, 18.5] if z0 == 15.74 else [22.8, 23.9], d=-.16, t=.06)
            if z0 != 15.74:
                K.ring(Q, cream, 0, sp, lw, .2, .08, 0, 9, rise=cr - sp); Q.relief(cream, Polygon([(-.09, cr - .05), (.09, cr - .05), (.13, cr + .45), (-.13, cr + .45)]), .17, 0)
            for a, b in ((-h, -lw), (lw, h)):
                lv = {11.6: (13.55, 13.84), 15.74: (18.45, 18.8), 21.4: (23.66, 23.98)}[z0]; Q.box(cream, a, b, *lv, -.1, .07)
    W.prism(K.c('#5d6a66', light=GLASS), [(c - side + .35, -.24), (c - hw + .1, out - .5), (c + hw - .1, out - .5), (c + side - .35, -.24)], 11.6, 25)
    for z0, z1, g in ((11.5, 11.72, .1), (15.5, 15.62, .1), (15.62, 15.76, .17), (16.5, 16.62, .08), (19.72, 20.2, .02), (20.2, 20.3, .07), (20.3, 21.0, .04), (21.0, 21.08, .18), (21.2, 21.3, .6), (21.3, 21.42, .72), (25.05, 25.3, .1), (25.3, 25.42, .24), (25.42, 25.62, .36), (25.62, 26.25, -.08)): band(z0, z1, g)
    Fr.box(shadow, -.92, .92, 20.52, 20.9, 0, .07)
    for x in np.linspace(-.78, .78, 7): Fr.box(cream, x - .05, x + .05, 20.6, 20.82, .05, .1)                 # REBUILT 1891, too small to read
    for x in (-.8, -.27, .27, .8): Fr.box(cream, x - .12, x + .12, 21.07, 21.2, 0, .55)
    # the top floor's three lights, in the wall's own plane
    lights = [(8.12, 9.16), (9.58, 10.62), (11.04, 12.08)]; lights = [(a, b) for a, b in lights]
    K.pierced(W, brick, u0, u1, 25.0, 27.95, [(a, b, 26.15, 27.95) for a, b in lights], -.04, -.5); W.box(cream, u0, u1, 27.95, 29.2, -.5, 0); K.course(W, cream, u0, u1, [(28.28, 28.4, .14)], (0, 0))
    for a, b in lights: K.sash(W, green, a, b, 26.15, 27.95, [], [27.0])
    for a, b in ((u0, 8.12), (9.16, 9.58), (10.62, 11.04), (12.08, u1)): W.box(cream, a - .04, b + .04, 28.0, 28.28, -.45, .1)


def entrance(K, W, cream, stone, green):
    """The door's arch under a broken pediment with 1872 between its scrolls, and the glass arch of its canopy."""
    c = MID; W.box(stone, 8.25, 8.72, FOOT, 9.9, -.5, .06); W.box(stone, 11.48, 11.95, FOOT, 9.9, -.5, .06)
    K.pierced(W, stone, 8.72, 11.48, FOOT, 10.35, [(8.95, 11.25, FOOT, 9.85)], .02, -.5); K.head(W, stone, 8.95, 11.25, 8.7, 9.85, .02); K.ring(W, cream, c, 8.7, 1.15, .22, .12, legs=3.2)
    W.box(K.p('#c9a35a', GLASS), 8.9, 11.3, 8.0, 9.85, -.5, -.36); W.box(K.shop, 8.9, 11.3, FOOT, 8.0, -.5, -.36)
    for x in (9.5, 10.1, 10.7): W.box(K.dark, x - .04, x + .04, FOOT, 8.0, -.4, -.3)
    K.raking(W, cream, c, 3.0, 10.38, 1.1, .22, .62, gap=1.35, curved=True, n=6); W.box(cream, 9.35, 10.85, 10.55, 11.35, 0, .3); W.box(K.c(GREEN), 9.78, 10.42, 10.86, 11.1, .28, .34)
    for e in (-1, 1):
        W.moved(u=c + e * 1.25, w=11.28).relief(cream, Polygon([(.3 * math.cos(t), .3 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]]), .66, 0)
        W.moved(u=c + e * 1.25, w=11.28).relief(cream, Polygon([(.13 * math.cos(t), .13 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]), .74, .6)
        W.relief(cream, Polygon([(c + e * .9, 10.5), (c + e * 2.3, 10.5), (c + e * 1.9, 10.95), (c + e * 1.45, 11.05), (c + e * .95, 10.9)]), .36, .05)
    pane = K.p('#5d7377', GLASS); t = np.linspace(math.radians(28), math.radians(152), 8); R = 1.95; cz = 8.62
    for a, b in zip(t, t[1:]): W.relief(pane, Polygon([(c + R * math.cos(x), cz + (R + k) * math.sin(x) * .98 - .0) for x, k in ((a, 0), (b, 0), (b, .05), (a, .05))]), 3.2, .1)
    for d in (.3, 1.25, 2.2, 3.15): W.relief(K.c('#5f6c70'), Polygon([(c + R * math.cos(x), cz + R * .98 * math.sin(x) - .1) for x in t] + [(c + R * math.cos(x), cz + R * .98 * math.sin(x) - .02) for x in t[::-1]]), d + .06, d)


def crest(K, W, cream, green):
    """The round window between two piers, its block, and the seated figure."""
    c = MID; zc = 30.95; r = 1.08
    K.pierced(W, cream, 8.72, 11.48, 29.8, 33.1, [(c - r, c + r, 29.8, zc + r)], -.05, -.7); K.head(W, cream, c - r, c + r, zc, zc + r, -.05, -.7, 9)
    K.ring(W, cream, c, zc, r, .3, .16, -.1, 17, legs=.55)
    for q in np.linspace(-.3, math.pi + .3, 15): o = (c + 1.24 * math.cos(q), zc + 1.24 * math.sin(q)); e = np.array([math.cos(q), math.sin(q)]); n = np.array([-e[1], e[0]]); W.relief(cream, Polygon([tuple(np.array(o) + e * i * .17 + n * j * .07) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), .22, .1)
    W.box(K.glass, c - r, c + r, 29.82, zc + r, -.69, -.5)
    for x in (-.36, .36): W.box(green, c + x - .04, c + x + .04, 29.8, zc + 1.0, -.52, -.42)
    W.box(green, c - r, c + r, zc + .1, zc + .2, -.52, -.43); K.ring(W, green, c, zc, r - .1, .1, -.4, -.52, 13)
    for e in (-1, 1):
        a, b = sorted((c + e * 1.38, c + e * 2.3)); W.box(cream, a, b, 29.8, 32.9, -.75, .1); W.box(shadow_(K), a + .24, b - .24, 31.5, 32.45, .09, .12); W.box(cream, a - .06, b + .06, 31.0, 31.16, -.75, .2)
        x = c + e * 2.3; W.relief(cream, Polygon([(x, 30.0), (x + e * .95, 30.0), (x + e * .98, 30.6), (x + e * .7, 30.95), (x + e * .3, 31.1), (x + e * .08, 31.6), (x, 32.2)]), -.05, -.55)
        W.moved(u=x + e * .55, w=30.65).relief(cream, Polygon([(.26 * math.cos(t), .26 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]), .04, -.3)
        K.course(W, cream, a, b, [(32.9, 33.05, .2), (33.05, 33.25, .36)], (1, 1), -.8); K.brackets(W, cream, [a + .2, b - .2], .09, 32.5, 32.95, .24)
        W.relief(cream, Polygon([(c + e * 2.55, 33.25), (c + e * 1.35, 33.25), (c + e * 1.35, 33.9), (c + e * 1.6, 33.95), (c + e * 1.75, 33.7), (c + e * 2.1, 33.42)]), .2, -.5)
        lion(K, W, cream, c + e * 1.17, 32.28)
    K.course(W, cream, c - 1.38, c + 1.38, [(32.85, 33.0, .08), (33.0, 33.15, .24), (33.15, 33.28, .34)], (0, 0), -.75); K.row(W, cream, c - 1.3, c + 1.3, .44, 32.62, 32.85, .18, .4)
    W.relief(cream, Polygon([(c - .15, 32.0), (c + .15, 32.0), (c + .22, 32.6), (c - .22, 32.6)]), .3, -.05); W.box(cream, c - .55, c + .55, 33.2, 33.36, -.5, .42)
    W.relief(cream, Polygon([(c + .24 * math.cos(t), 33.36 + .36 * math.sin(t)) for t in np.linspace(0, math.pi, 8)]), .2, -.1); W.relief(K.dark, Polygon([(c + .1 * math.cos(t), 33.42 + .13 * math.sin(t)) for t in np.linspace(0, math.pi, 6)]), .23, .1)
    W.box(cream, c - 1.28, c + 1.28, 33.28, 33.75, -1.0, -.02); W.relief(cream, Polygon([(c - 1.25, 33.75), (c + 1.25, 33.75), (c + 1.16, 34.5), (c - 1.16, 34.5)]), -.06, -.95)
    figure(K, W, cream, c, 34.5)


def shadow_(K): return K.c(SHADOW)


def lion(K, W, m, u, w):
    L = lambda r, z: [tuple(W.P(u + r * math.cos(t), w + r * 1.05 * math.sin(t), z)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
    from cities.melbourne_forum import loft
    loft(m, [[np.array(p) for p in L(r, z)] for r, z in ((.24, -.05), (.24, .06), (.19, .14), (.1, .2), (.07, .29))])


def figure(K, W, m, c, w):
    """A woman seated square to the street, her head turned to her left, that arm out to a tall staff; fruits and sheaves heaped on her right."""
    from cities.melbourne_forum import loft
    d0 = -.5
    def body(rings, n=8): loft(m, [[np.array(W.P(u + x * math.cos(t), z, d + y * math.sin(t))) for t in np.arange(n) * 2 * math.pi / n] for u, z, d, x, y in rings])
    W.prism(m, [(c - .95, d0 - .35), (c + .95, d0 - .35), (c + .85, d0 + .42), (c - .85, d0 + .42)], w, w + .12, .96)
    body([(c - .02, w + .1, d0, .5, .36), (c - .02, w + .42, d0 - .02, .44, .34), (c - .02, w + .62, d0 - .08, .3, .24), (c - .02, w + .92, d0 - .1, .27, .19), (c - .01, w + 1.14, d0 - .1, .3, .17), (c, w + 1.24, d0 - .1, .09, .09), (c, w + 1.34, d0 - .1, .08, .08)])           # her lap and breast
    body([(c, w + 1.32, d0 - .08, .07, .08), (c + .01, w + 1.42, d0 - .07, .125, .14), (c + .01, w + 1.54, d0 - .08, .13, .15), (c, w + 1.64, d0 - .1, .1, .11), (c, w + 1.72, d0 - .1, .05, .05)])   # her head, hair gathered up
    for e, foot in ((-1, .28), (1, .42)):            # knees and the fall of the skirt to her feet
        x = c + e * .2; body([(x + e * .06, w + .1, d0 + foot, .2, .13), (x + e * .04, w + .36, d0 + foot - .03, .17, .14), (x, w + .58, d0 + .3, .15, .13), (x - e * .03, w + .66, d0 + .12, .14, .16), (x - e * .04, w + .62, d0 - .05, .1, .1)])
    def limb(p, q, r0, r1, n=6):
        p, q = (np.array(W.P(*x)) for x in (p, q)); v = q - p; v = v / np.linalg.norm(v); a = np.cross(v, [0.31, .2, .93]); a /= np.linalg.norm(a); b = np.cross(v, a)
        from cities.sydney_landmarks import wind_outward
        t = np.arange(n) * 2 * math.pi / n; V = np.array([p + (a * math.cos(x) + b * math.sin(x)) * r0 for x in t] + [q + (a * math.cos(x) + b * math.sin(x)) * r1 for x in t] + [p, q]); f = []
        for i in range(n): j = (i + 1) % n; f += [(i, j, n + j), (i, n + j, n + i), (2 * n, j, i), (2 * n + 1, n + i, n + j)]
        m.add(V, wind_outward(V, np.array(f)))
    limb((c + .25, w + 1.08, d0 - .08), (c + .56, w + .98, d0 + .05), .09, .075); limb((c + .54, w + .97, d0 + .05), (c + .8, w + 1.38, d0 + .1), .075, .055); limb((c + .8, w + 1.36, d0 + .1), (c + .83, w + 1.5, d0 + .1), .07, .05)
    limb((c + .66, w + .1, d0 + .1), (c + .9, w + 2.3, d0 + .1), .028, .018)
    limb((c - .28, w + 1.08, d0 - .08), (c - .48, w + .72, d0 + .02), .09, .075); limb((c - .48, w + .73, d0 + .02), (c - .3, w + .6, d0 + .28), .075, .06)
    for x, y, z, r in ((-.72, .2, 0, .2), (-.95, .14, .05, .15), (-.62, .42, -.08, .15), (-.8, .38, -.1, .13), (.7, .18, .1, .16), (.92, .13, .05, .12), (-.5, .16, .25, .13)):
        K.blob(W, m, c + x, w + y, d0 + z, r)
