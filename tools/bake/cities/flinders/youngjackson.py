"""Young & Jackson's (the Princes Bridge Hotel), Flinders and Swanston Streets: a bluestone house of 1853, a hotel since 1861 and grown along the street by taking in its
neighbours, which is why its front is four fronts: two plain three-storey houses, each with its own cornice; one between them lettered HOTEL;
and the corner of 1875 with its arches, cut corner, quoined windows in pairs and green iron balconettes. Maroon tiles round its foot, and over its
roof the curved advertising screen the corner has carried in one form or another for decades.

Read off "IMG 6338 Young and Jackson, Melbourne, Australia", its camera solved from the survey's corners and the tower behind (within 0.1 m but for the corner, 0.3), with both streets'
fronts flattened to scale; "Flinders Street Young and Jacksons 2015-04-12" and "Young and Jacksons Melbourne" for the corner, square on. Plan: the council's footprint (815722) and the point
cloud, which has the parapets (18.6 to 19.1 m AHD), the cut corner and the screen (20 to 22.9). Estimated: how the Swanston Street part beyond the
corner block is glazed, the back, and the roof's plant. The iron's pattern is simplified to bars and hoops; the screen, whose advertisements change,
says LIVING MELBOURNE in light, as the drum of Sydney Tower says LIVING SYDNEY (flinders/pixelify.py).
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, GLASS, LIT, FOOT, PAINT, letters, repeat, AWNING
from cities.painted import Wall
from cities.flinders.pixelify import pixels, length, LIGHT

B, A0, A1 = -47.6, 110.45, 139.5
E1, CUT = 141.2, -49.55                                    # the Swanston Street wall, and where the cut corner meets it
STONE, DEEP, MAROON, TILE, GREEN, GOLD = '#c9ab95', '#ab8f7b', '#3f2029', '#58241f', '#7bb299', '#d9a94a'


def youngjackson():
    K = Kit(); W = K.front(B); st, deep, mar, tile, green, band = K.c(STONE, .22, PAINT), K.c(DEEP, .22, PAINT), K.c(MAROON, .15, PAINT), K.c(TILE, .45, PAINT), K.c(GREEN, .28, PAINT), K.c('#c9a06a', .1, PAINT); gold = K.p(GOLD, PAINT); leaf = K.c('#23423a')
    plan = Polygon([(B - .5, A0), (B - .5, A1 - .2), (CUT - .2, E1 - .5), (-65.3, E1 - .5), (-65.3, A0)]); K.F.extrude(deep, plan, FOOT, 17.9); K.F.extrude(K.lead, plan.buffer(-.25, join_style=2), 17.9, 18.05)
    flat = lambda c, hw, z0, z1: (c - hw, c + hw, z0, z1)
    def light(W, h, arched=False): K.sash(W, green, *h, [], [(h[2] + h[3]) / 2], -.2); W.box(st, h[0] - .1, h[1] + .1, h[2] - .14, h[2], -.3, .12)
    def tiles(W, u0, u1, holes):
        """The tiled foot under the sills: maroon, with its figured band."""
        K.pierced(W, tile, u0, u1, 5.5, 10.25, [(a + .04, b - .04, z0 + .04, z1) for a, b, z0, z1 in holes], .07, -.1); K.pierced(W, band, u0, u1, 9.55, 9.78, [(a + .08, b - .08, z0, z1) for a, b, z0, z1 in holes], .12, 0)
    # ---- the house next the Dangerfield shop
    u0, u1 = A0, 120.35; up = [flat(c, .46, 15.72, 17.1) for c in (112.75, 115.35, 117.95)]; mid = [flat(c, .46, 11.75, 13.65) for c in (112.75, 115.35, 117.95)]; shop = [(111.6, 115.0, 5.5, 10.0), (117.0, 119.9, 5.5, 10.0)]
    K.pierced(W, st, u0, u1, FOOT, 18.35, up + mid + shop); [light(W, h) for h in up + mid]
    K.course(W, st, u0, u1, [(17.35, 17.45, .12), (17.62, 17.74, .42), (17.74, 17.85, .5)], (0, .0)); K.row(W, st, u0 + .1, u1 - .1, .3, 17.45, 17.62, .3, .5); W.box(st, u0, u1, 18.3, 18.85, -.5, .0); W.box(st, u0, u1, 18.75, 18.92, -.55, .12)
    for a, b in ((u0, 112.1), (113.4, 114.7), (116.0, 117.3), (118.6, u1)): W.box(st, a, b, 13.0, 13.12, 0, .12); K.row(W, st, a, b, .24, 12.86, 13.0, .1, .5)
    for h in mid: W.box(st, h[0] - .16, h[0], 11.75, 13.75, 0, .1); W.box(st, h[1], h[1] + .16, 11.75, 13.75, 0, .1); K.course(W, st, h[0] - .2, h[1] + .2, [(13.65, 13.85, .12), (13.95, 14.05, .3)], (.3, .3)); K.row(W, st, h[0] - .2, h[1] + .2, .2, 13.85, 13.95, .2, .5)
    W.box(K.shop, 111.6, 115.0, 7.2, 10.0, -.45, -.3); W.box(K.dark, 111.6, 115.0, 5.5, 7.5, -.45, -.25); W.box(K.shop, 117.0, 119.9, 6.9, 10.0, -.45, -.34); W.box(leaf, 118.2, 118.7, 6.9, 10.0, -.4, -.22)
    for a, b in ((u0, 111.6), (115.0, 116.7), (120.1, u1)): tiles(W, a, b, [])
    for a, b in ((116.7, 117.0), (119.9, 120.2)): W.box(tile, a, b, 5.5, 11.4, -.1, .2)
    W.box(tile, 116.6, 120.3, 10.0, 11.3, -.1, .22); W.box(tile, 116.5, 120.4, 11.3, 11.42, -.1, .3); W.box(mar, 116.95, 119.95, 10.45, 11.15, .2, .25); letters(W, gold, 'YOUNG & JACKSON', 118.45, 10.62, .36, .28, .24, length=2.7)
    # ---- HOTEL
    u0, u1 = 120.35, 126.3; cs = (121.45, 123.35, 125.25); up = [flat(c, .43, 14.75, 16.25) for c in cs]; mid = [flat(c, .43, 12.02, 13.9) for c in cs]; lo = [flat(c, .46, 8.1, 11.15) for c in cs]
    K.pierced(W, st, u0, u1, FOOT, 18.2, up + mid + lo, .05); [light(W, h) for h in up + mid]; [K.sash(W, leaf, *h, [], [10.0], -.22) for h in lo]
    K.course(W, st, u0 + .15, u1 - .15, [(16.85, 16.95, .16), (17.1, 17.2, .5), (17.2, 17.34, .6)], (0, 0)); K.row(W, st, u0 + .4, u1 - .4, .3, 16.95, 17.1, .36, .5); K.brackets(W, st, [u0 + .25, u1 - .25], .12, 16.45, 17.1, .5)
    W.box(mar, u0 + .1, u1 - .1, 17.62, 18.15, 0, .14); letters(W, gold, 'HOTEL', 123.3, 17.75, .28, .2, .12, length=1.75); W.box(mar, u0 + .05, u1 - .05, 11.5, 11.88, 0, .14); letters(W, gold, 'YOUNG & JACKSON', 123.3, 11.59, .22, .2, .12, length=4.9)
    tiles(W, u0, u1, lo); rail(K, W, st, u0, u1, 3)
    # ---- the third house
    u0, u1 = 126.3, 132.45; cs = (127.6, 129.65, 131.6); up = [flat(c, .46, 15.95, 17.3) for c in cs]; mid = [flat(c, .46, 12.75, 14.65) for c in cs]; lo = [flat(c, .46, 8.3, 11.3) for c in cs]
    K.pierced(W, st, u0, u1, FOOT, 18.2, up + mid + lo); [light(W, h) for h in up + mid]; [K.sash(W, leaf, *h, [], [10.15], -.22) for h in lo]
    for h in mid: K.course(W, st, h[0] - .1, h[1] + .1, [(14.98, 15.08, .16), (15.08, 15.18, .3)], (.15, .15))
    for h in up: W.box(st, h[0] - .15, h[1] + .15, 17.3, 17.45, 0, .1); [W.box(st, x, x + .15, 15.95, 17.3, 0, .1) for x in (h[0] - .15, h[1])]
    W.box(mar, u0 + .1, u1 - .1, 17.72, 18.12, 0, .12); letters(W, gold, 'YOUNG AND JACKSON', 129.4, 17.81, .23, .18, .1, length=5.4); K.course(W, st, u0, u1, [(12.0, 12.14, .1), (12.56, 12.68, .1)], (0, 0)); tiles(W, u0, u1, lo); rail(K, W, st, u0, u1, 3)
    W.box(st, u1 - .18, u1 - .04, 8, 18.2, 0, .14)                                  # its downpipe
    # ---- the corner block: Flinders Street, the cut corner, Swanston Street
    p, q = (B, A1), (CUT, E1); L = math.hypot(E1 - A1, CUT - B); C = K.F.wall((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 90 - math.degrees(math.atan2(B - CUT, E1 - A1)))
    S = K.east(E1)
    corner(K, W, st, mar, green, leaf, tile, band, 132.45, A1, [134.3, 137.55], .52, [133.95, 135.95, 137.95], .56); corner(K, C, st, mar, green, leaf, tile, band, -L / 2, L / 2, [0], .74, [0], .78)
    corner(K, S, st, mar, green, leaf, tile, band, -CUT, 57.2, [51.0, 54.7], .56, [50.45, 51.98, 53.5, 55.02, 56.45], .5)
    letters(W, gold, 'YOUNG & JACKSON', 136.0, 12.84, .27, .2, .12, length=5.0); letters(S, gold, "PRINCE'S BRIDGE HOTEL", 53.3, 12.84, .27, .2, .12, length=6.6)
    for W2, x, t in ((W, 135.75, 'EST'), (W, 138.95, '1875'), (S, 49.95, 'YOUNG'), (S, 52.9, 'AND'), (S, 56.4, 'JACKSON')):
        n = len(t) * .1 + .1; W2.box(mar, x - n, x + n, 17.74, 18.1, 0, .12); letters(W2, gold, t, x, 17.82, .2, .17, .1, length=2 * n - .18)
    for e in (-1, 1): C.relief(gold, Polygon([(e * .2, 12.97), (e * .45, 13.05), (e * .62, 12.99), (e * .78, 13.05), (e * .9, 12.97), (e * .78, 12.9), (e * .62, 12.95), (e * .45, 12.89)]), .2, .12)
    letters(C, gold, 'Y', 0, 12.84, .26, .2, .12)
    # ---- the taller part up Swanston Street, with its scrolled gable
    u0, u1 = 57.2, 65.3; K.pierced(S, st, u0, u1, FOOT, 20.0, [(58.5, 60.0, 14.2, 16.3), (62.4, 63.9, 14.2, 16.3), (58.5, 60.0, 17.0, 18.6), (62.4, 63.9, 17.0, 18.6), (57.9, 60.5, 8, 12.3), (61.9, 64.5, 8, 12.3)], .05)
    for c in (59.25, 63.15):
        for z0, z1 in ((14.2, 16.3), (17.0, 18.6)): K.sash(S, green, c - .75, c + .75, z0, z1, [c], [z0 + 1.4], -.2); S.box(st, c - .9, c + .9, z0 - .15, z0, -.2, .18)
        K.head(S, st, c - 1.3, c + 1.3, 11.0, 12.3, .05); K.ring(S, st, c, 11.0, 1.3, .22, .16); S.box(K.shop, c - 1.3, c + 1.3, 8, 12.3, -.5, -.3); S.box(leaf, c - .05, c + .05, 8, 12.3, -.35, -.22)
    for x in (57.45, 61.2, 65.05): S.box(st, x - .25, x + .25, 13.3, 20.0, 0, .2)
    K.course(S, st, u0, u1, [(13.15, 13.3, .25), (13.3, 13.42, .4), (16.55, 16.75, .2), (19.1, 19.25, .3), (19.25, 19.4, .46)], (0, 0)); S.relief(st, Polygon([(u0, 20.0), (u1, 20.0), (u1, 20.3), (64.3, 20.45), (63.3, 21.0), (62.2, 21.35), (60.3, 21.35), (59.2, 21.0), (58.2, 20.45), (u0, 20.3)]), .05, -.4)
    screen(K, W)
    K.plant([(-62.5, -54.8, 118, 134, 18.05, 19.6), (-53.8, -50.5, 112, 117, 18.05, 19.3), (-63.5, -56, 134.5, 139.5, 18.05, 18.9)]); K.plant([(-61 + i * 2.1, -59.4 + i * 2.1, a, a + 1.7, 19.6, 20.8) for i in range(3) for a in (119, 122, 125, 128, 131)], K.c('#b9bcbd'))
    X = K.back(-65.3); X.box(K.c('#8b5b4c'), -E1 + .4, -A0, FOOT, 18.6, -.3, .02)
    return K.p.models("Young and Jackson's")


def rail(K, W, st, u0, u1, n):
    """A length of the parapet's balustrade over its cornice."""
    K.course(W, st, u0, u1, [(18.15, 18.25, .18), (18.25, 18.38, .34)], (0, 0)); W.box(st, u0, u1, 18.38, 18.55, -.4, .08); W.box(st, u0, u1, 18.94, 19.1, -.42, .14); k = (u1 - u0) / n
    for i in range(n + 1): x = min(max(u0 + i * k, u0 + .18), u1 - .18); W.box(st, x - .18, x + .18, 18.5, 19.0, -.38, .1)
    for i in range(n): repeat(st, W, u0 + i * k + .24, u0 + (i + 1) * k - .24, .2, lambda t, w, s: w.box(t, -.055, .055, 18.55, 18.94, -.22, -.08))


def corner(K, W, st, mar, green, leaf, tile, band, u0, u1, lights, hw, arches, ahw):
    up = [(c - hw, c + hw, 15.75, 17.4) for c in lights]; mid = [(c - hw, c + hw, 13.45, 15.25) for c in lights]; doors = [(c - ahw, c + ahw, 7.6, 12.2) for c in arches]
    K.pierced(W, st, u0, u1, 13.4, 18.2, up + mid, 0, -.5); K.pierced(W, st, u0, u1, FOOT, 12.7, doors, .1, -.5); W.box(st, u0, u1, 12.7, 13.4, -.5, .1)
    for h in up:
        c = (h[0] + h[1]) / 2; K.sash(W, green, *h, [c], [], -.24, t=.08); r = (hw - .1) / 2
        for e in (-1, 1): x = c + e * hw / 2; K.ring(W, green, x, 17.02, r, .07, -.08, -.3, 9); [W.relief(green, Polygon([(x + k * (r + .06), 17.05), (x + k * (r + .06), 17.4), (x, 17.4), (x + k * r * .75, 17.02 + r * .75)]), -.12, -.3) for k in (-1, 1)]
        W.box(st, h[0] - .1, h[1] + .1, 17.45, 17.55, 0, .14); iron(K, W, green, h[0] - .06, h[1] + .06, 15.75, .46, .1)
    for h in mid: c = (h[0] + h[1]) / 2; K.sash(W, green, *h, [c], [], -.24, t=.11); W.box(st, h[0] - .1, h[1] + .1, 15.32, 15.44, 0, .14); iron(K, W, green, h[0] - .2, h[1] + .2, 13.42, .5, .36)
    for h in up + mid:                                                             # quoins, long and short by turns
        n = 6; s = (h[3] - h[2]) / n
        for i in range(n):
            k = .3 if i % 2 else .18; W.box(st, h[0] - k, h[0] - .0, h[2] + i * s + .01, h[2] + (i + 1) * s - .01, 0, .05); W.box(st, h[1] + .0, h[1] + k, h[2] + i * s + .01, h[2] + (i + 1) * s - .01, 0, .05)
    W.box(mar, u0 - .04, u1 + .04, 12.72, 13.14, 0, .14); K.course(W, st, u0, u1, [(13.14, 13.22, .24), (13.22, 13.36, .42)], (0, 0)); W.box(st, u0, u1, 12.6, 12.7, 0, .2)
    for c in arches:
        K.head(W, st, c - ahw, c + ahw, 12.2 - ahw, 12.2, .1); K.ring(W, st, c, 12.2 - ahw, ahw, .17, .2, .05, 11); W.relief(st, Polygon([(c - .07, 12.16), (c + .07, 12.16), (c + .1, 12.58), (c - .1, 12.58)]), .27, .05)
        W.box(K.shop, c - ahw, c + ahw, 7.6, 12.2, -.45, -.3); K.ring(W, leaf, c, 12.2 - ahw, ahw - .09, .09, -.14, -.32, 9); W.box(leaf, c - ahw, c + ahw, 11.45, 11.55, -.34, -.16); W.box(leaf, c - ahw, c + ahw, 7.6, 9.35, -.34, -.18)
        for e in (-1, 1): W.box(leaf, c + e * (ahw - .05) - .05, c + e * (ahw - .05) + .05, 7.6, 12.2 - ahw, -.34, -.14)
    ends = [u0] + [x for c in arches for x in (c - ahw, c + ahw)] + [u1]
    for a, b in zip(ends[::2], ends[1::2]):
        if b - a < .08: continue
        W.box(st, a, b, 11.3, 11.36, 0, .2); K.row(W, st, a, b, .13, 11.36, 11.46, .2, .55); W.box(st, a, b, 11.46, 11.6, 0, .26); a, b = a - .04, b + .04; W.box(tile, a, b, 5.5, 10.3, -.1, .17); W.box(band, a - .04, b + .04, 9.55, 9.78, -.05, .21); W.box(tile, a, b, 5.5, 8.5, 0, .22)
    rail(K, W, st, u0, u1, max(1, round((u1 - u0) / 2.4)))
    for c in lights: W.relief(st, Polygon([(c - 1.0, 18.38), (c + 1.0, 18.38), (c, 18.86)]), .2, 0); K.raking(W, st, c, 1.05, 18.36, .5, .15, .42)


def iron(K, W, m, a, b, z, h, d):
    W.box(m, a, b, z, z + .05, 0, d + .04); W.box(m, a, b, z + h - .05, z + h, d, d + .04)
    repeat(m, W, a, b, .17, lambda t, w, s: w.box(t, -.014, .014, z, z + h + .07, d + .005, d + .03)); repeat(m, W, a, b, .34, lambda t, w, s: K.ring(w, t, 0, z + h * .5, .075, .03, d + .035, d, 7))
    for x in (a, b): W.box(m, x - .02, x + .02, z, z + h, 0, d + .04)


class Bend:
    """The screen's face as one wall that turns the corner, for `pixels`: u runs along it from its west end, straight to a = ca, round a quarter circle
    of radius r, and straight again up Swanston Street to b = end."""
    def __init__(s, F, b, a, ca, r, end): s.F, s.b, s.a, s.ca, s.r, s.flat, s.arc = F, b, a, ca, r, ca - a, r * math.pi / 2; s.long = s.flat + s.arc + (b - r - end)

    def at(s, u, d):
        if u <= s.flat: return s.b + d, s.a + u
        x = min((u - s.flat) / s.r, math.pi / 2); return s.b - s.r + (s.r + d) * math.cos(x) - max(0, u - s.flat - s.arc), s.ca + (s.r + d) * math.sin(x)

    def box(s, m, u0, u1, w0, w1, d0, d1):
        """A bar of a letter, bent with the face: it turns every tenth of a metre on the curve, and is straight off it."""
        lo, hi = max(u0, s.flat), min(u1, s.flat + s.arc); turns = np.linspace(lo, hi, math.ceil((hi - lo) / .1) + 1) if hi > lo + 1e-6 else []
        us = [u0] + [u for u in turns if u0 + .02 < u < u1 - .02] + [u1]
        s.F.extrude(m, Polygon([s.at(u, d1) for u in us] + [s.at(u, d0) for u in us[::-1]]), w0, w1)


def screen(K, W):
    """The curved screen on its steel frame, set back from the parapet and bent round the corner."""
    from cities.flinders.kit import Mesh
    t = np.radians(np.linspace(0, 90, 9)); r = 3.6; cb, ca = -48.15 - r, 139.3 - r + .9
    path = [(-48.15, 116.6)] + [(cb + r * math.cos(x), ca + r * math.sin(x)) for x in t] + [(-56.8, ca + r)]; inner = [(-48.55, 116.6)] + [(cb + (r - .4) * math.cos(x), ca + (r - .4) * math.sin(x)) for x in t] + [(-56.8, ca + r - .4)]
    K.F.extrude(K.c('#26282b'), Polygon(path + inner[::-1]), 20.05, 22.9)
    face = K.c('#15181c'); out = [(-48.09, 117.0)] + [(cb + (r + .06) * math.cos(x), ca + (r + .06) * math.sin(x)) for x in t] + [(-56.4, ca + r + .06)]
    K.F.extrude(face, Polygon(out + [(p[0], p[1]) for p in ([(-48.2, 117.0)] + [(cb + (r - .05) * math.cos(x), ca + (r - .05) * math.sin(x)) for x in t] + [(-56.4, ca + r - .05)])[::-1]]), 20.35, 22.65)
    # this map's name, where the real one sells things: along Flinders Street and round the corner, ending where the curve does, 4 m short of the far end
    bend = Bend(K.F, -48.09, 117.0, ca, r + .06, -56.4); pixels(bend, K.p(LIGHT, LIT), 'LIVING MELBOURNE', bend.long - 4 - length('LIVING MELBOURNE') * .1875 / 2, 21.5, .1875, .06, -.1)
    steel = K.c('#3b3d40')
    for a in np.arange(117, 138, 2.1): K.block(steel, -48.5, -48.35, a - .06, a + .06, 18, 20.1); K.block(steel, -50.2, -50.05, a - .06, a + .06, 18, 21.5); K.block(steel, -50.1, -48.5, a - .05, a + .05, 21.3, 21.42)
    for b in (-52, -54.3, -56.5): K.block(steel, b - .06, b + .06, ca + r - .3, ca + r - .15, 18, 20.1)
