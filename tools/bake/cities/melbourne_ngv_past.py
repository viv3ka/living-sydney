"""The National Gallery of Victoria's plot and building in earlier years, for the years slider (tools/years/melbourne_ngv.py). Today's model is cities/melbourne_ngv.py;
what the gallery has kept since 1968 is the same triangles in every state.

  1911  Wirth's Park, a circus and pleasure ground. The University of Melbourne's aerial survey of 1945 (1945.melbourne), laid on the map's own grid,
        shows a long hall on the gallery's plot, beside and parallel to St Kilda Road: 21 by 70 m, a ridge down its middle, a paler building 15 by 25 m against its
        south end, and a court of pale ground to the north-west. That mosaic is good to about 10 m here. A bird's-eye drawing of the park (about 1910) gives
        the hall a gabled front with arches, turned to the entrance court, and a raised light along its ridge. The brothers took the ground in 1907 and had built a hippodrome and a
        skating rink by 1911; which of these the hall was is not known. GUESS: its heights, its colours, its year, and that it stood until the fire of 27 December 1953.
  1954  The ground cleared; a car park until about 1961, from an aerial photograph of about 1960 (seen at the Museum of Lost Things). Dug by then (BUIL002243).
        In every state before 1968 the old ground is laid over the moat, which is today's in the map.
  1963  The basement dug, its columns standing. From the gallery's photographs of 1962-63 (BUIL002234, BUIL002235): precast columns on the 24-foot grid,
        each with a collar of steel for the floor to come, and the concrete walls of one basement room. GUESS: which columns stood.
  1965  The first floor's steel beams on the columns, and the outer walls begun, from a photograph of 1963-64 (BUIL002241).
  1967  The concrete shell, before its stone, glass and roof, from photographs of 1966-67 (BUIL001989, BUIL001990, BUIL001138): walls at their full height,
        the middle court's folded walls, the great arch. GUESS: that no roof stood yet; the Great Hall's steel did by the end of the year. A tower crane stood in the middle court.
  1968  Finished and opened: three courts open to the sky, the roof whole, the glass at the entrance a metre further in than now, a low folded block
        in the moat on the garden side. GUESS: that the block stood until the rebuilding. It is in Sievers' photographs of 1968 and is gone today.
  1969  The art school behind, and its link (Grounds; dated 1968 to 1969).
  2003  Today's. The gallery closed in 1999 and reopened on 4 December 2003.
"""
import math
import numpy as np
from cities.classical import gon
from cities.painted import DARK, DRESSED
from cities.melbourne_ngv import Kit, ngv, A, B, COURTS, COURT, FL, TOP, ARCH, FT

NAME = 'National Gallery of Victoria'; G = 24 * FT          # the columns' grid


def ground(k, colour):
    """The ground as it lay before the moat was dug: over the water the map draws today."""
    m = k.c(colour); k.F.block(m, (-45.8, 46.4, -89.8, 15.0), 5.2, 8.9); k.F.block(m, (-45.8, 33.0, 15.0, 84.0), 5.2, 8.9); k.F.block(m, (33.0, 46.9, 15.0, 92.5), 5.2, 8.9)


def wirths():
    k = Kit(); F, c = k.F, k.c; ground(k, '#a39a82'); wall, trim, roof, lamp, dark, pale = c('#8d8273'), c('#c2b79f'), c('#6c6a68'), c('#b9b7ae'), c('#2e2c2a'), c('#a7a194')
    b0, b1, a0, a1 = -16.5, 4.5, -62.5, 7.0; z0, ze, zr = 8.4, 14.0, 18.6; bm = (b0 + b1) / 2; h = (b1 - b0) / 2
    F.block(wall, (b0, b1, a0, a1), z0, ze)
    for e in (-1, 1): q = [(bm + e * (h + .5), a0 - .3, ze - .25), (bm + e * (h + .5), a1 + .1, ze - .25), (bm, a1 + .1, zr), (bm, a0 - .3, zr)]; k.hexa(roof, [(b, a, z - .3) for b, a, z in q], q)
    k.hexa(wall, [(b0, a0, ze - .1), (b1, a0, ze - .1), (b1, a1, ze - .1), (b0, a1, ze - .1)], [(bm - .1, a0, zr - .3), (bm + .1, a0, zr - .3), (bm + .1, a1, zr - .3), (bm - .1, a1, zr - .3)])
    F.block(lamp, (bm - 1.6, bm + 1.6, a0 + 6, a1 - 8), zr - 1.2, zr + .7); F.hip(roof, (bm - 2.0, bm + 2.0, a0 + 5.6, a1 - 7.6), zr + .7, zr + 1.5)
    N = F.wall(bm, a1, 'N'); N.box(trim, -h - .3, h + .3, z0, ze + 1.2, -.1, .5); N.prism(trim, [(-h - .3, .5), (h + .3, .5), (h + .3, -.1), (-h - .3, -.1)], ze + 1.2, ze + 1.5)
    v = [(-h, ze + 1.5), (h, ze + 1.5), (0, zr + 1.6)]
    from shapely.geometry import Polygon
    N.relief(trim, Polygon(v), .42, -.1)
    for i in range(5): u = -8.2 + 4.1 * i; N.box(dark, u - 1.2, u + 1.2, z0 + .6, z0 + 4.6, .3, .56); N.box(wall, u + 1.75, u + 2.3, z0, ze + .9, .4, .7) if i < 4 else None
    for side, V in (('E', F.wall(b1, (a0 + a1) / 2, 'E')), ('W', F.wall(b0, (a0 + a1) / 2, 'W'))):
        for i in range(14): u = -32.5 + 5 * i; V.box(dark, u - .9, u + .9, ze - 2.6, ze - .9, -.2, .06); V.box(trim, u + 2.3, u + 2.7, z0, ze - .4, -.1, .18) if i < 13 else None
    F.block(pale, (-7.5, 7.5, -87.5, -62.9), z0, 13.0); F.hip(pale, (-8.0, 8.0, -88.0, -62.7), 13.0, 15.4)          # the paler building at its south end
    F.block(c('#b3aa96'), (-24, 6, 8.5, 44), 7.0, 8.96)                                                                   # the pale court before it
    return k.p.models(NAME)


def carpark():
    """Pale ground with lines of parked cars, as an aerial photograph of about 1960 shows it. GUESS: each car's place."""
    import random
    k = Kit(); F, c = k.F, k.c; ground(k, '#a49b88'); rnd = random.Random(1954); glass = c('#2e3236'); paints = [c(h) for h in ('#3b4a5a', '#7d2f2a', '#c9c3b2', '#4f5d4c', '#26282b', '#8a9aa0', '#a98f62')]
    for b in (-34, -22, -17, -5, 0, 12, 17, 29):
        for i in range(50):
            a = -74 + 2.9 * i
            if rnd.random() < .22 or (abs(a + 30) < 4 or abs(a - 26) < 4): continue
            x, e = b + rnd.uniform(-.25, .25), rnd.choice((-1, 1)); F.block(rnd.choice(paints), (x - 2.15, x + 2.15, a - .84, a + .84), 9.12, 9.78); F.plan(glass, [(x - 1.25 + .25 * e, a - .74), (x + 1.25 + .25 * e, a - .74), (x + 1.25 + .25 * e, a + .74), (x - 1.25 + .25 * e, a + .74)], 9.78, 10.35, taper=.78); F.block(glass, (x - 1.6, x + 1.6, a - .8, a + .8), 8.85, 9.14)
    return k.p.models(NAME)


def columns(k, up):
    F, c = k.F, k.c; conc, rust = c('#b3afa6'), c('#6b3f33'); ground(k, '#8c7f6c')          # bare earth at the map's ground: the dig itself lay 3 m lower
    for i in range(-10, 11):
        for j in range(-4, 5):
            b, a = (j + .0) * G, i * G
            if abs(b) > B - 1 or any(abs(a - ca) < COURT - 1 and abs(b) < COURT - 1 for ca in COURTS): continue
            if up == 0 and (i * 7 + j * 3) % 5 == 0: continue
            F.block(conc, (b - .25, b + .25, a - .25, a + .25), 5.4, 12.6); F.block(rust, (b - .6, b + .6, a - .6, a + .6), 11.9, 12.25)
    for q in ((-30, -10, 30, 30.4), (-30, -10, 48, 48.4), (-30, -29.6, 30.4, 48), (-10.4, -10, 30.4, 48)): F.block(conc, q, 5.4, 9.7)
    return conc, rust


def piles(): k = Kit(); columns(k, 0); return k.p.models(NAME)


def steel():
    k = Kit(); F = k.F; conc, rust = columns(k, 1); form = k.c('#7a5a44')
    for j in range(-4, 5):
        b = j * G
        for ca in (COURTS if abs(b) < COURT - 1 else ()): pass
        runs = [(-A + 2, A - 2)] if abs(b) >= COURT - 1 else [(-A + 2, COURTS[0] - COURT), (COURTS[0] + COURT, -COURT), (COURT, COURTS[2] - COURT), (COURTS[2] + COURT, A - 2)]
        for a0, a1 in runs: F.block(rust, (b - .2, b + .2, a0, a1), 12.3, 13.1)
    for i in range(-10, 11):
        for b0, b1 in ((-4 * G, -2 * G), (2 * G, 4 * G)): F.block(rust, (b0, b1, i * G - .15, i * G + .15), 12.45, 13.0)
    for q in ((B - 1.75, B, -A, -18), (B - 1.75, B, 18, A), (-B, -B + 1.75, -A, A), (-B + 1.75, B - 1.75, -A, -A + 1.75), (-B + 1.75, B - 1.75, A - 1.75, A)): F.block(conc, q, 5.4, 9.6); g = tuple(x + e for x, e in zip(q, (-.2, .2, -.2, .2))); F.block(form, g, 8.0, 9.4)
    return k.p.models(NAME)


def shell():
    from shapely.geometry import Polygon
    k = Kit(); F, c = k.F, k.c; raw, raw2, form, rust, crane = c('#a9a59b'), c('#98948a'), c('#8a6c50'), c('#5a3b33'), c('#8a3a2c'); top = TOP - .2; ground(k, '#8c7f6c')
    E = F.wall(B, 0, 'E'); E.box(raw, -A, -8.2, 6.4, top, -1.6, 0); E.box(raw, 8.2, A, 6.4, top, -1.6, 0); E.box(raw, -8.2, 8.2, 17.2, top, -1.6, 0); R = ARCH + .1
    for s in (-1, 1): o = [(8.2, 6.4), (8.2, 17.2), (0, 17.2)] + [(R * math.sin(t), 9 + R * math.cos(t)) for t in np.linspace(0, math.pi / 2, 17)] + [(R, 6.4)]; E.relief(raw, Polygon([(s * u, w) for u, w in o]), 0, -1.6)
    F.block(raw, (-B, -B + 1.6, -A, A), 6.4, top); F.block(raw, (-B + 1.6, B - 1.6, -A, -A + 1.6), 6.4, top)
    for q in ((-B + 1.6, -2.8), (2.8, B - 1.6)): F.block(raw, (*q, A - 1.6, A), 6.4, top)
    F.block(raw, (-2.8, 2.8, A - 1.6, A), 12.6, top); W = F.wall(-B, 0, 'W'); W.box(raw2, -30, 30, 16.1, top, 0, 2.0)
    for z in (12.3, 15.7, 19.1):                                                                  # the floors about the courts
        for q in ((COURT, B - 1.6, -A + 1.6, A - 1.6), (-B + 1.6, -COURT, -A + 1.6, -30), (-B + 1.6, -COURT, 30, A - 1.6), (-COURT, COURT, COURTS[0] + COURT, -COURT), (-COURT, COURT, COURT, COURTS[2] - COURT), (-COURT, COURT, -A + 1.6, COURTS[0] - COURT), (-COURT, COURT, COURTS[2] + COURT, A - 1.6)): F.block(raw2, q, z - .35, z)
    for ca in COURTS:
        for b in (-COURT, COURT): F.block(raw, (b - .2, b + .2, ca - COURT, ca + COURT), 8.5, top) if ca else None
        for a in (ca - COURT, ca + COURT): F.block(raw, (-COURT, COURT, a - .2, a + .2), 8.5, top)
    w = 2 * COURT / 7
    for a, side in ((-COURT, 'N'), (COURT, 'S')):
        V = F.wall(0, a, side)
        for i in range(7): u = -COURT + (i + .5) * w; V.prism(raw, [(u - w / 2, .15), (u - w / 2 + .02, .25), (u, 1.75), (u + w / 2 - .02, .25), (u + w / 2, .15)], 8.5, top + (.5 if i % 2 else 0))
    for b in (-COURT, COURT):
        for i in range(1, 7): a = -COURT + i * w; F.block(raw, (b - .3, b + .3, a - .3, a + .3), 8.8, top)
    for j in (-4, -3, 3, 4):                                                                       # columns through the floors
        for i in range(-9, 10): F.block(raw, (j * G * .97 - .25, j * G * .97 + .25, i * G - .25, i * G + .25), FL, top)
    for V, h in ((E, A), (F.wall(0, -A, 'S'), B)):                                                     # scaffold on the road's side
        for z in (11, 14, 17, 20):
            for u0, u1 in (((-h + 2, -10), (10, h - 2)) if h > 50 else ((-h + 2, h - 2),)): V.box(form, u0, u1, z, z + .12, .35, 1.5)
        for i in range(int(2 * h / 4)):
            u = -h + 2 + 4 * i
            if h > 50 and abs(u) < 10: continue
            V.box(rust, u - .05, u + .05, 8.0, 22.4, 1.4, 1.5)
    for s, t in ((-1, -1), (-1, 1), (1, -1), (1, 1)): F.block(crane, (1.0 * s - .09, 1.0 * s + .09, t - .09, t + .09), FL, 39)
    for z in range(10, 39, 3): F.block(crane, (-1.05, 1.05, -1.05, 1.05), z, z + .12)
    F.block(crane, (-.45, .45, -12, 34), 39, 39.9); F.block(raw2, (-1, 1, -12, -8.5), 37.6, 39); F.block(crane, (-.3, .3, -.3, .3), 39.9, 44); F.block(crane, (-.9, .9, .9, 2.4), 37.4, 39)
    return k.p.models(NAME)


def opened(): return ngv(1968)
def with_school(): return ngv(1975)


PAST = [(1911, 1954, wirths, "Wirth's Park: a long hall on the gallery's plot"), (1954, 1963, carpark, 'a car park'), (1963, 1965, piles, 'the basement and its columns'), (1965, 1967, steel, "the first floor's steel"), (1967, 1968, shell, 'the concrete shell'),
        (1968, 1969, opened, 'the gallery as it opened, its three courts open to the sky'), (1969, 2003, with_school, 'with the art school behind')]
