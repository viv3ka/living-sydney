"""South Wharf's cargo sheds, Melbourne: the last of the river port's wharf sheds, round Duke & Orr's Dry Dock where the Polly Woodside lies.

  Shed 4 (1929-31), now the Boatbuilders Yard: a small gabled shed on the river's edge, white corrugated iron over a dark base, a louvred monitor
    along its ridge, with black flat-roofed pavilions (Six Degrees) in the yard between it and the dock.
  Shed 2 (1891), moved to the dockside: a low curved roof of iron over cream walls framed in brown, doors down its dock side and two shade sails.
  Sheds 5 to 9 (Shed 9 of 1889, the rest of 1929-31, rebuilt and raised about 2010): 228 m end to end, bending with the river under one long
    gabled roof, a canopy all along the promenade, pale iron gables with dark red trim.

Sources, and what each gave:
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): every ridge, eave and canopy, the curve of Shed 2's roof, the bend of Sheds 5 to 9. Good to 0.25 m.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 805462 to 805466 and 809643: the plans.
  "The Boatbuilders Yard", Heritage Council of Victoria's case study: dates, plan, and photographs of Shed 4 from the river and along its front.
  Photographs on Wikimedia Commons: "Melbourne - Flickr - odako1 (2)" (Shed 2), "Melbourne Conference Centre December 2012", "Looking south on
    Seafarers Bridge December 2012" and "Melbourne, Australia - panoramio (115)" (Sheds 5 to 9), "Melbourne Convention Centre" (Shed 4).

Estimated: the doors and windows of Sheds 5 to 9 under their canopy, the sheds' backs, Shed 4's southern side, the pavilions' posts, the quay's rails.
Left out: signs, umbrellas, tables and the crane.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.melbourne_convention_centre import Fold
from cities.painted import Paint, DARK, GLASS, LIT

IRON, ROOF, BASE, TRIM, DOOR, CREAM, BROWN, BLACK, TIMBER, SAIL = '#dcdcd6', '#c3c8ca', '#3b3a3a', '#5d2f2b', '#4a3a33', '#d8c79c', '#54382c', '#26262a', '#a87e50', '#d9d6df'
GREY, RAIL, WARM = '#bcbfbe', '#a9aeb0', '#33302a'


def gable(F, m, a0, a1, b0, bm, b1, z0, z1, z2, over=0.0, thick=.14):
    """Two slopes of iron from the ridge bm at z1 down to eaves at b0 (z0) and b1 (z2)."""
    F.along(m, [(b0, z0), (bm, z1), (b1, z2), (b1, z2 - thick), (bm, z1 - thick * 1.3), (b0, z0 - thick)], a0 - over, a1 + over)


def posts(F, m, pts, z0, z1, w=.09):
    for b, a in pts: F.block(m, (b - w, b + w, a - w, a + w), z0, z1)


def canopy(F, c, ring, z, posts_at=None):
    """A black flat roof with timber under it, on posts at its corners."""
    P = Polygon(ring); F.extrude(c(BLACK), P, z - .38, z); F.extrude(c(TIMBER), P.buffer(-.25, join_style='mitre'), z - .46, z - .36)
    x = np.array(P.buffer(-.5, join_style='mitre').exterior.coords)[:-1]; posts(F, c(BLACK), posts_at or [tuple(q) for q in x], 1.8, z - .4)


def shed_four():
    F = Fold(144.9529789, -37.8241346, 88.6); p = Paint(seen=1.2); c = lambda k, l=DARK: p(k, l); L, N, S = 16.15, -5.05, 5.05       # +a east, +b south
    F.along(c(IRON), [(N, 2.0), (S, 2.0), (S, 5.95), (0, 8.35), (N, 5.95)], -L, L)
    gable(F, c(ROOF), -L, L, N - .75, 0, S + .75, 5.72, 8.55, 5.72, .6); F.block(c(BASE), (N - .06, S + .06, -L - .06, L + .06), 1.6, 3.15)
    m0, m1 = L - .76 * 2 * L, L - .2 * 2 * L                                                   # the monitor, along the middle of the ridge
    F.block(c('#4a4c4e'), (-1.15, 1.15, m0, m1), 7.9, 8.78); gable(F, c(ROOF), m0, m1, -1.6, 0, 1.6, 8.72, 9.18, 8.72, .35)
    for a in np.linspace(m0, m1, 6): F.block(c(TRIM), (-1.2, 1.2, a - .08, a + .08), 7.9, 8.8)
    for e in (-1, 1):
        for b0, b1, z0, z1 in ((N - .8, 0, 5.6, 8.44), (0, S + .8, 8.44, 5.6)): F.hexa(c(TRIM), [(b0, e * (L + .5), z0), (b1, e * (L + .5), z1), (b1, e * (L + .66), z1), (b0, e * (L + .66), z0)], [(b0, e * (L + .5), z0 + .2), (b1, e * (L + .5), z1 + .2), (b1, e * (L + .66), z1 + .2), (b0, e * (L + .66), z0 + .2)])
    at = lambda f: L - f * 2 * L                                                                # along the front as the river sees it, its eastern end at 0
    def hole(f0, f1, z0, z1, k, side=N, light=DARK, d=.09):
        a1, a0 = at(f0), at(f1); o = -1 if side < 0 else 1; F.block(c(k, light), (*sorted((side - o * .1, side + o * d)), a0, a1), z0, z1)
        for q in (a0, a1): F.block(c(TRIM), (*sorted((side - o * .1, side + o * .15)), q - .09, q + .09), z0, z1 + .1)
        F.block(c(TRIM), (*sorted((side - o * .1, side + o * .15)), a0, a1), z1, z1 + .14)
    for s in (N, S):
        hole(.02, .07, 4.0, 4.9, WARM, s, GLASS); hole(.145, .2, 2.5, 4.9, BLACK, s); hole(.225, .265, 3.5, 5.0, WARM, s, GLASS); hole(.29, .47, 2.5, 5.3, WARM, s, GLASS); hole(.65, .8, 2.5, 5.3, '#e8e8e4', s); hole(.89, .93, 3.5, 5.0, WARM, s, GLASS); hole(.95, .985, 2.5, 4.7, BLACK, s)
    for q in (.335, .38, .425): F.block(c(TRIM), (N - .13, N, at(q) - .05, at(q) + .05), 2.5, 5.3)
    F.block(c('#7a4436'), (N - .3, N - .02, at(.48), at(.28)), 5.25, 5.75)                       # the shutter, rolled up over the wide door
    # the yard's pavilions, in the same frame
    canopy(F, c, [(-4.9, L + .7), (4.6, L + .7), (4.6, 27.6), (-4.9, 27.6)], 5.5); F.block(c(WARM, GLASS), (-4.0, -3.9, L + 1.2, 27), 2.4, 5.0)
    canopy(F, c, [(5.9, -15.9), (8.2, -15.9), (8.2, 0), (5.9, 0)], 5.95); canopy(F, c, [(5.9, .4), (8.0, .4), (8.0, 15.9), (5.9, 15.9)], 6.05); canopy(F, c, [(7.9, 3.4), (15.3, 3.4), (15.3, 10.1), (7.9, 10.1)], 5.95)
    F.block(c(BLACK), (9.5, 14.8, 4.2, 9.2), 2.0, 5.4); canopy(F, c, [(7.3, 20.8), (11.0, 20.8), (11.0, 27.4), (7.3, 27.4)], 5.9); canopy(F, c, [(-6.8, 30.3), (-.8, 30.3), (-.8, 36.4), (-6.8, 36.4)], 5.9)
    # the two that stand askew, on the council's own outlines: the bar by the dock, and the long one over the stores beside Shed 2
    G = Fold(144.9535, -37.8244, 0); canopy(G, c, [(-14.4, 5.9), (-16.3, 11.3), (-28.9, 6.9), (-27.1, 1.6)], 4.9); G.extrude(c(BLACK), Polygon([(-16.2, 6.5), (-17.5, 10.0), (-27.2, 6.7), (-26.0, 3.1)]), 1.8, 3.1)
    far = [(-2.8, 26.1), (-4.1, 23.5), (-4.5, 23.7), (-7.8, 17.4), (6.9, 9.7), (6.5, 8.9), (15.4, 4.4), (16.4, 6.3), (20.1, 4.4), (22.0, 5.7), (16.5, 12.0), (16.8, 12.6), (17.5, 12.2), (18.8, 14.8)]
    canopy(G, c, far, 6.0, [(-3.0, 25.0), (-7.0, 17.9), (-.5, 14.3), (4.2, 21.5), (11.0, 18.0)]); G.extrude(c(BLACK), Polygon([(7.5, 10.2), (15.0, 6.3), (17.6, 11.2), (9.9, 15.2)]), 1.8, 5.6)
    return p.models('Boatbuilders Yard, Cargo Shed 4')


def shed_two():
    F = Fold(144.9535608, -37.8244743, 131.7); p = Paint(seen=1.2); c = lambda k, l=DARK: p(k, l); M, H, A0, A1 = -.55, 5.75, -23.3, 23.3       # +a up the dock, +b to the dock
    arc = [(M + x * H, 6.05 + 2.45 * (1 - abs(x) ** 2.1)) for x in np.linspace(-1, 1, 15)]
    F.along(c(CREAM), [(M - H + .25, 1.6), (M + H - .25, 1.6), *[(b + (M - b) * .03, z - .12) for b, z in arc[::-1]]], A0, A1)
    F.sheet(c(ROOF), [(M - H - .45, 5.72), *arc, (M + H + .45, 5.72)], A0 - .7, A1 + .7, .12)
    for e, a in ((-1, A0 - .72), (1, A1 + .6)): F.along(c(BROWN), [(b, z + .05) for b, z in arc] + [(b, z - .3) for b, z in arc[::-1]], a, a + .12)
    for s, o in ((M + H - .25, 1), (M - H + .25, -1)):
        for a in np.linspace(A0 + .1, A1 - .1, 12): F.block(c(BROWN), (*sorted((s - o * .1, s + o * .14)), a - .11, a + .11), 1.6, 5.75)
        F.block(c(BROWN), (*sorted((s - o * .1, s + o * .1)), A0, A1), 4.75, 4.9); F.block(c(BROWN), (*sorted((s - o * .1, s + o * .2)), A0, A1), 1.6, 2.5)
        w = (A1 - A0 - .2) / 11
        for i in (1, 3, 5, 6, 8, 10): a = A0 + .1 + i * w; F.block(c('#5b2c26'), (*sorted((s - o * .1, s + o * .07)), a + .35, a + w - .35), 2.5, 4.72)
        for i in (0, 2, 7): a = A0 + .1 + i * w; F.block(c(WARM, GLASS), (*sorted((s - o * .1, s + o * .08)), a + 1.1, a + w - 1.1), 5.0, 5.5)
    for a in (A0 - .08, A1): F.block(c(BROWN), (M - 1.9, M + 1.9, a, a + .08), 2.0, 5.2); F.block(c(BROWN), (M - H + .3, M + H - .3, a, a + .08), 5.55, 5.72)
    def sail(pts):
        """A shade sail: a thin sheet between its corners."""
        F.hexa(c(SAIL), [(b, a, z - .05) for b, a, z in pts], pts); [F.bar(c(BLACK), (b, a, 1.8), (b, a, z + .1), .12) for b, a, z in pts[1:3]]
    sail([(5.3, -16.5, 5.6), (10.2, -18.0, 4.9), (9.6, -11.5, 5.9), (5.3, -9.0, 5.5)]); sail([(5.3, 1.6, 5.5), (8.6, 2.0, 4.9), (8.4, 8.6, 5.7), (5.3, 9.4, 5.6)])
    return p.models('Cargo Shed 2')


def sheds_five_to_nine():
    F = Fold(144.9507234, -37.8241731, 94.3); p = Paint(seen=1.2); c = lambda k, l=DARK: p(k, l)                                          # +a east, +b away from the river
    ridge = lambda a: float(np.interp(a, [-114, -89, -62, -35, -17, -8, 10, 28, 46, 64, 82, 100, 114], [-2.9, -1.6, .2, 1.5, 1.6, 1.3, .5, -.3, -1.0, -1.9, -2.6, -3.2, -3.6]))
    ends = [-113.6, -68.5, -23.5, 21.5, 66.5, 113.4]; cut = lambda a0, a1: np.linspace(a0, a1, 4)
    def run(m, pts, a0, a1): F.skin(m, [[(ridge(a) + b, a, z) for b, z in pts] for a in cut(a0, a1)])        # a section drawn along the bend
    for i, (a0, a1) in enumerate(zip(ends, ends[1:])):
        a0, a1 = a0 + (.06 if i else 0), a1 - (.06 if i < 4 else 0)
        run(c(GREY), [(-8.2, 1.9), (9.0, 1.9), (9.0, 6.75), (0, 11.55), (-8.2, 7.1)], a0, a1)
        run(c(ROOF), [(-8.95, 6.95), (-8.95, 7.1), (0, 12.0), (9.7, 6.6), (9.7, 6.45), (0, 11.8)], a0 - (.7 if i == 0 else 0), a1 + (.7 if i == 4 else 0))
        run(c('#4a4c4e'), [(-1.0, 11.2), (1.0, 11.2), (1.0, 12.15), (-1.0, 12.15)], a0 + 7, a1 - 7); run(c(ROOF), [(-1.5, 12.1), (1.5, 12.1), (0, 12.55)], a0 + 6.6, a1 - 6.6)
        run(c('#c9cccb'), [(-11.6, 5.62), (-11.6, 5.78), (-8.1, 6.3), (-8.1, 6.14)], a0, a1); run(c(TRIM), [(-11.75, 5.5), (-11.75, 5.82), (-11.6, 5.82), (-11.6, 5.5)], a0, a1)      # the canopy over the promenade
        run(c(WARM, GLASS), [(-8.32, 3.15), (-8.32, 5.5), (-8.15, 5.5), (-8.15, 3.15)], a0 + 1.2, a1 - 1.2); run(c(BASE), [(-8.3, 1.9), (-8.3, 3.1), (-8.1, 3.1), (-8.1, 1.9)], a0, a1)
        run(c(WARM, GLASS), [(8.95, 3.2), (9.1, 3.2), (9.1, 5.4), (8.95, 5.4)], a0 + 5, a1 - 5)
        n = 10
        for j in range(n + 1):
            a = a0 + .2 + (a1 - a0 - .4) * j / n; r = ridge(a); F.block(c(BROWN), (r - 11.55, r - 11.37, a - .09, a + .09), 2.0, 5.6); F.block(c(BROWN), (r - 8.45, r - 8.2, a - .12, a + .12), 2.0, 6.6); F.block(c(BROWN), (r + 9.0, r + 9.18, a - .1, a + .1), 2.0, 6.55)
            if j < n: q = a + (a1 - a0 - .4) / n / 2; r = ridge(q); F.block(c(BROWN), (r - 8.4, r - 8.25, q - .06, q + .06), 3.1, 5.5)
    for a, e in ((ends[0], -1), (ends[-1], 1)):                                                    # the gables: pale iron, dark red boards along their edges, doors
        r = ridge(a); q = a + e * .72
        for s in (-1, 1): w, z = (8.95, 7.02) if s < 0 else (9.7, 6.5); F.hexa(c(TRIM), [(r, q, 11.72), (r + s * w, q, z - .2), (r + s * w, q + e * .1, z - .2), (r, q + e * .1, 11.72)], [(r, q, 12.06), (r + s * w, q, z + .1), (r + s * w, q + e * .1, z + .1), (r, q + e * .1, 12.06)])
        o = sorted((a - e * .1, a + e * .1)); F.block(c(BASE), (r - 8.1, r + 8.9, *o), 1.9, 2.9); F.block(c(TRIM), (r - 8.1, r + 8.9, *sorted((a - e * .1, a + e * .16))), 6.45, 6.65)
        for b0, b1 in ((-5.2, -2.6), (3.0, 5.6)): F.block(c(WARM, GLASS), (r + b0, r + b1, *sorted((a - e * .1, a + e * .14))), 2.9, 5.9)
    return p.models('Cargo Sheds 5 to 9')


def quay():
    """The steel rails at the dock's edge, along its north-eastern side and across its head, broken for the gangway."""
    F = Fold(144.95339, -37.82467, 304); p = Paint(seen=1.2); m = p(RAIL, DARK)
    def rail(q0, q1):
        q0, q1 = np.array(q0, 'f8'), np.array(q1, 'f8'); n = max(1, round(np.hypot(*(q1 - q0)) / 2.2)); P = [q0 + (q1 - q0) * i / n for i in range(n + 1)]
        for q in P: F.bar(m, (*q, 1.7), (*q, 3.55), .07)
        for z in (2.75, 3.15, 3.55): F.bar(m, (*q0, z), (*q1, z), .05)
    rail((11.2, 43), (11.2, 3.2)); rail((11.2, -.4), (11.2, -46.9)); rail((11.2, -46.9), (-15.0, -46.9))
    return p.models("Duke and Orr's Dry Dock")


def south_wharf(): return shed_four() + shed_two() + sheds_five_to_nine() + quay()
