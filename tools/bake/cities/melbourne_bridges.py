"""Melbourne's bridges over the Yarra from Docklands to the Botanic Gardens, for the bake: Webb, Seafarers, Queens, Sandridge,
Evan Walker and Morell here, Princes in cities/melbourne_princes_bridge.py. (The West Gate and the Bolte, high and far down the
river, are in cities/melbourne_landmarks.py.) And, last, what the bake asks of them all: the decks' heights and approaches.

Each stands on OpenStreetMap's outline of it (ODbL) in the frame bridge_parts.Bridge makes, its height tied to the highest point
the City of Melbourne's 2023 footprints give it (CC BY 4.0; metres AHD). What is published is said with each. The rest, the
sections of members, the levels between, the ornament and the colours, is read off photographs on Wikimedia Commons and good to
a few tenths of a metre on the old bridges and about half a metre on the arches and hoops of the new. The photographs are named
with each bridge. Spencer Street, Kings, Charles Grimes, Swan Street and Hoddle bridges are not modelled: the bake draws them.
"""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, box as rect, Point
import shapely
from cities.bridge_parts import Bridge, Paint, LIT, DARK, arc, ring, turn, bar, tube, ellipse
from cities.melbourne_princes_bridge import princes_bridge, BRIDGE as PRINCES

STEEL = '#c9cdce'
order = lambda a, b: (min(a, b), max(a, b))


# ------------------------------------------------------------------ Queens Bridge (1889)
# Five spans of wrought-iron plate girders, flat arches so shallow they read as one long bow, on four rows of eight iron
# cylinders; 96 m by 30 m (Wikipedia; Victorian Heritage Register H1448's summary in search results, its page unread). Highest
# point 5.5 m AHD (structure 809752). Photographs: "Queens Bridge Yarra River 2010-11-22", "Queens Bridge Melbourne".
QUEENS = Bridge('Queens Bridge', (-151.4, -714.3), (-150.2, -810.3), 15.25, [(0, 3.15), (48, 4.3), (96, 3.35)], skew=-.28, reach=(14, 55),
                ways=(455680171, 455680172, 1041364231, 208652070, 722365716, 722365719))


def queens_bridge():
    p = Paint(); B = QUEENS; L = B.len; iron, light, shade, stone, cap = '#b3bdc5', '#c9d1d7', '#8f9ba5', '#8d8577', '#a59c8b'; n = 5; s = L / n
    under = lambda t: B.deck(t) - 1.0 - .75 * np.abs(2 * ((np.asarray(t) / s) % 1) - 1)**2       # each girder deepens to its columns
    for i in range(n):
        ts = np.linspace(i * s + 1e-6, (i + 1) * s - 1e-6, 9)
        for w in np.linspace(-14.3, 14.3, 8): B.run(p(shade), ts, w - .2, w + .2, under, lambda t: B.deck(t) - .3)
        for k in (-1, 1):
            W = lambda a, b: (k * a, k * b)
            B.run(p(iron), ts, *W(14.7, 15.0), under, lambda t: B.deck(t) - .1); B.run(p(light), ts, *W(15.0, 15.14), lambda t: under(t), lambda t: under(t) + .16)
            B.run(p(light), ts, *W(14.7, 15.4), lambda t: B.deck(t) - .14, lambda t: B.deck(t) + .14); B.run(p(light), ts, *W(14.95, 15.28), lambda t: B.deck(t) + 1.0, lambda t: B.deck(t) + 1.14)
            m = 10
            for j in range(m):                                          # the balustrade: panels of pierced iron between posts
                a, b = (i * s + s * (j + q) / m for q in (0, 1)); c = (a + b) / 2; z = float(B.deck(c)); w = k * 15.1
                B.block(p(iron), a - .13, a + .13, *W(14.94, 15.3), z + .1, z + 1.2); B.block(p(shade), a - .1, a + .1, *W(15.0, 15.2), z - .75, z - .14)
                for q in (.2, .4, .6, .8): B.post(p(iron), a + (b - a) * q, w, .16, .1, z + .14, z + 1.0)
    B.run(p(shade, DARK), np.linspace(0, L, 13), -14.7, 14.7, lambda t: B.deck(t) - .45, lambda t: B.deck(t) - .16)
    for i in range(1, n):
        t = i * s; top = float(under(t))
        for w in np.linspace(-14.3, 14.3, 8): B.turned(p(light if abs(w) > 14 else iron), t, w, [(.72, -3), (.72, .7), (.86, .74), (.86, .95), (.66, 1.0), (.66, top - .4), (.84, top - .25), (.84, top)], 10)
        B.block(p(shade), t - .16, t + .16, -14.3, 14.3, top - .5, top - .1)
    for e, d, back in ((0, -1, 14), (L, 1, 55)):
        ts = np.linspace(*order(e, e + d * back), 4); B.run(p(stone), ts, -15.0, 15.0, -2, lambda t: B.deck(t) - .35); B.block(p(stone), *order(e - d * .1, e + d * 1.4), -15.3, 15.3, -3, float(B.deck(e)) - .3)
        for k in (-1, 1):
            z = float(B.deck(e)); c = e + d * .9; W = lambda a, b: (k * a, k * b)                 # stone pedestals at the corners
            B.block(p(stone), c - 1.0, c + 1.0, *W(14.4, 16.1), -2, z + 1.25); B.block(p(cap), c - 1.2, c + 1.2, *W(14.2, 16.3), z + 1.25, z + 1.5); B.frustum(p(cap), [(c - 1.1, k * 15.25 - .95), (c + 1.1, k * 15.25 - .95), (c + 1.1, k * 15.25 + .95), (c - 1.1, k * 15.25 + .95)], [(c - .3, k * 15.25 - .3), (c + .3, k * 15.25 - .3), (c + .3, k * 15.25 + .3), (c - .3, k * 15.25 + .3)], z + 1.5, z + 1.95)
            B.run(p(stone), ts, *W(14.8, 15.2), 0, lambda t: B.deck(t) + .95)
    return p.models('Queens Bridge', 'Bridge')


# ------------------------------------------------------------------ Sandridge Bridge (1888) and The Travellers (2006)
# The railway to Port Melbourne, across the river at 33 degrees: steel plate girders 2.74 m deep on rows of iron columns, spans
# from the south bank of 36.9, 36.6, 36.3, 36.9 and 31.7 m, 178.4 m by 17 m (Wikipedia). Highest point 7.0 m AHD (structure
# 800304): the outer girders' tops, which stand above the walk as its parapet. The eastern half is the walk, behind glass
# panels naming where Melburnians came from; along its middle stand Nadim Karam's Travellers, stainless-steel figures of the
# ages of arrival. Nine stand on the bridge (Gayip, the tenth, is on the south bank and is not drawn). They move across it in
# turn; here they stand at even paces. Their heights are not published where this file could read them: 6.5 to 8 m is read off
# photographs against the girders. Each figure is a likeness, a leaning lattice with limbs, not that sculpture's own outline.
# Photographs: "Melbourne (AU), Sandridge Bridge -- 2019 -- 1447", "Sandridge Bridge August 2022", "AUS Melbourne, Sandridge
# Bridge 004", "Sandridge Bridge Melbourne, Victoria".
SANDRIDGE = Bridge('Sandridge Bridge', (39.4, -662.75), (-82.4, -793.1), 8.4, [(0, 5.9), (89, 5.95), (178.4, 5.9)], skew=1.54, reach=(20, 47), ways=(10587499,), fall=.1)
SANDRIDGE_SPANS = (31.7, 36.9, 36.3, 36.6, 36.9)
#           lean, height, waist, arms: (from, reach along, reach up), head
TRAVELLERS = [(.9, 6.8, .8, ((.75, 1.8, .9), (.6, -1.5, 1.2)), 1), (-.6, 7.6, 1.0, ((.9, 1.4, 1.2), (.9, -1.4, 1.2)), 0), (.4, 6.5, 1.3, ((.55, 2.2, .3), (.8, -1.2, .8)), 1),
              (1.4, 7.2, .7, ((.8, 1.6, 1.4), (.45, -1.8, .2)), 1), (0, 8.0, .9, ((.7, 1.9, 1.5), (.7, -1.9, 1.5)), 0), (-1.2, 7.0, 1.1, ((.85, -2.0, .4), (.6, 1.5, 1.0)), 1),
              (.7, 7.5, .8, ((.95, 1.2, .9), (.5, -2.1, .6)), 0), (-.3, 6.6, 1.2, ((.8, 2.0, .7), (.8, -1.6, 1.3)), 1), (1.0, 7.8, .9, ((.65, -1.7, 1.6), (.9, 1.7, .5)), 0)]


def traveller(m, B, t, w, z, lean, tall, waist, arms, head):
    """A figure of bent steel, two lattice faces .5 m apart, striding along the bridge."""
    at = lambda f: lean * f; wide = lambda f: waist * (.75 + .5 * math.sin(math.pi * min(f * 1.1, 1))); P = lambda x, h, d=0: B.P(t + x, w + d, z + h) - np.array([*(B.skew * d * B.u), 0.])
    fs = np.linspace(.32, 1, 6)
    for d in (-.28, .28):
        edge = [[P(at(f) + s * wide(f) / 1, f * tall, d) for f in fs] for s in (-1, 1)]
        for e in edge: tube(m, e, .13)
        for i in range(5): bar(m, edge[i % 2][i], edge[1 - i % 2][i + 1], .09)
        for i in (2, 5): bar(m, edge[0][i], edge[1][i], .09)
        for s, e in ((-1, edge[0]), (1, edge[1])): tube(m, [e[0], P(s * (waist + .35) * .9, .16 * tall, d), P(s * (waist + .1) * 1.1, 0, d)], .13)       # its legs
        for f, dx, up in arms: s = 1 if dx > 0 else -1; q = at(f) + s * wide(f); tube(m, [P(q, f * tall, d), P(q + dx * .55, f * tall + up * .2, d), P(q + dx, f * tall + up, d)], .11)
        if head: c = at(1); tube(m, [P(c + .45 * math.cos(a), tall + .5 + .5 * math.sin(a), d) for a in np.arange(6) * math.pi / 3], .11, closed=True)
        else: tube(m, [P(at(1) - .5, tall, d), P(at(1) - .1, tall + .7, d), P(at(1) + .8, tall + .9, d)], .11)
    for f in (.32, .6, 1): bar(m, P(at(f) - wide(f), f * tall, -.28), P(at(f) - wide(f), f * tall, .28), .08)


def sandridge_bridge():
    p = Paint(); B = SANDRIDGE; L = 178.4; blue, light, shade, stone = '#7f90a6', '#97a6b9', '#5f6f84', '#6d645b'; top, bot = 7.0, 4.26
    supports = np.concatenate([[0], np.cumsum(SANDRIDGE_SPANS)]); W = 8.2
    # each line of girders ends where its own bank is, so its t runs along the river's slant: the skew is the frame's
    for w in (-W, -2.75, 2.75, W):
        outer = abs(w) == W; hi = top if outer else 5.55
        B.block(p(blue), 0, L, w - .1, w + .1, bot, hi)
        for z in (bot, hi - .09): B.block(p(light if outer else blue), 0, L, w - .32, w + .32, z, z + .09)
        if outer:
            for t in np.arange(1.5, L, 1.52): B.block(p(shade), t - .05, t + .05, w - .27, w + .27, bot + .09, hi - .09)      # stiffeners
    B.block(p(shade, DARK), 0, L, -W, W, 4.95, 5.2)
    B.run(p('#a49d92'), np.linspace(0, L, 5), .3, W - .1, 5.2, lambda t: B.deck(t) - .1)                                            # the walk
    B.block(p('#6f675f'), 0, L, -W + .1, .1, 5.2, 5.4)                                                                              # the closed half
    for i, t in enumerate(supports[1:-1]):
        for w in (-W, -2.75, 2.75, W):
            B.turned(p(blue), t, w, [(1.18, -3), (1.18, .5), (1.0, .6), (.98, 3.0), (1.16, 3.15), (1.16, 3.4), (1.3, 3.55), (1.3, 3.85), (.9, bot)], 12)
        for a, b in ((-W, -2.75), (-2.75, 2.75), (2.75, W)):              # iron arches from column to column
            q = arc((b - a) / 2 - .9, 1.5, 6); tube(p(shade), B.P(t, (a + b) / 2 + q[:, 0], 2.3 + q[:, 1]), .3, .22); B.block(p(shade), t - .15, t + .15, a, b, 3.85, bot)
        for k in (-1, 1):                                               # an arched niche stands on each outer column
            F = B.face(k); u = float(B.at(k, t)); niche = lambda r, z1: rect(u - r, bot, u + r, z1).union(ellipse(u, z1, r, r * .8, 12))
            F.relief(p(blue), niche(.85, 7.15), W + .55, W - .45); F.relief(p(light), niche(.98, 7.15).difference(niche(.8, 7.15)), W + .65, W - .5); F.relief(p(shade), niche(.45, 6.3), W + .6, W + .55)
    for t, d in ((0, -1), (L, 1)):
        B.block(p(stone), *order(t - d * .4, t + d * 3), -W - .5, W + .5, -2, bot); B.block(p(stone), *order(t, t + d * 1.2), -W - .3, W + .3, bot, 5.3)
        if d > 0:                                                       # the south bank's rock-faced buttress, taller than the girders
            for i in range(9): B.block(p(stone if i % 2 else '#7b7267'), t - .2, t + 2.6 - .1 * (i % 2), W - .5 + .1 * (i % 2), W + 1.7 - .1 * (i % 2), i * .95 - .3, (i + 1) * .95 - .3)
            B.block(p('#857b6e'), t - .4, t + 2.8, W - .7, W + 1.9, 8.25, 8.7)
        B.run(p(stone), np.linspace(*order(t + d, t + d * (47 if d > 0 else 20)), 4), .2, W, 0, lambda x: B.deck(x) - .3)
    for i, t in enumerate(np.linspace(8, L - 8, 24)):                    # glass along the walk's inner side
        B.block(p('#a9c3c8'), t - 3.1, t + 3.1, .28, .34, 6.1, 8.0); B.block(p('#5b6570'), t - 3.36, t - 3.24, .22, .4, 5.9, 8.2)
        if i % 3 == 1: c = t - 3.3; B.block(p('#4d5763'), c - .1, c + .1, .1, .3, 5.9, 10.4); B.block(p('#4d5763'), c - .1, c + .1, .1, 3.3, 10.2, 10.4); B.block(p('#fff3d6', LIT), c - .08, c + .08, 1.6, 3.2, 10.16, 10.2)
    for i, q in enumerate(TRAVELLERS): t = 14 + i * (L - 28) / 8; B.block(p('#4d5763'), t - 1.4, t + 1.4, -1.75, -.55, 5.4, 5.8); traveller(p(STEEL), B, t, -1.15, 5.8, *q)
    return p.models('Sandridge Bridge', 'Bridge')


# ------------------------------------------------------------------ Evan Walker Bridge (1990)
# The footbridge from Flinders Street Station to Southgate: a jetty from each bank square to it, a walk between them on the
# slant, and one white steel arch thrown across that on a slant of its own, springing beside the walk at the north jetty and
# coming down on its other side at the island in the south; the longest span 45 m (Wikipedia). The deck's highest rail is 7.0 m AHD
# (structure 802351). Deck outline: OpenStreetMap's (way 22664500). The arch's height, 13 m over the walk, is read off
# "Footbridge, Melbourne AUS" and "Melbourne (AU), Yarra River -- 2019 -- 1419"; its line off the view from Eureka Tower, 1463.
EVAN = Bridge('Evan Walker Bridge', (182.2, -623.9), (173.3, -728.1), 9, [(0, 3.4), (16, 5.6), (62, 5.85), (82, 5.4), (104.6, 1.9)], ways=(452006729,))
EVAN_DECK = [(178.5, -624.7), (179.4, -628.0), (182.7, -639.8), (179.7, -638.2), (173.0, -687.0), (170.7, -686.8), (170.5, -688.2), (168.5, -688.7), (169.2, -691.2), (162.5, -692.8), (164.5, -700.0), (170.0, -729.1),
             (174.2, -728.1), (177.4, -727.2), (169.4, -699.7), (173.2, -697.6), (175.8, -695.4), (177.8, -693.3), (179.3, -690.3), (180.2, -687.6), (179.5, -687.6), (185.0, -648.0), (186.4, -652.5), (190.5, -652.1), (186.2, -623.0), (182.1, -623.7)]
EVAN_ARCH = ((186.3, -645.5), (171.6, -689.5), 13.2)       # its feet, north and south, and its height above the walk


def evan_walker_bridge():
    p = Paint(); B = EVAN; white, grey, timber, stone = '#eceae3', '#8d9396', '#8b7b69', '#6f6a63'; deck = Polygon(EVAN_DECK).buffer(0)
    z = lambda q: B.deck(B.local(q[:, 0], q[:, 1])[0])
    import mapbox_earcut as earcut
    for t in np.arange(0, B.len, 5.0):                                   # the walk's boards, cut across every 5 m so that it can rise
        c = [B.a + B.u * a + B.w * b for a, b in ((t, -30), (t + 5, -30), (t + 5, 30), (t, 30))]
        for g in getattr(deck.intersection(Polygon(c)), 'geoms', [deck.intersection(Polygon(c))]):
            if g.geom_type != 'Polygon' or g.area < .05: continue
            q = shapely.get_coordinates(shapely.geometry.polygon.orient(g))[:-1]; k = len(q); f = earcut.triangulate_float64(q, np.array([k], 'u4')).reshape(-1, 3); e = q[f]
            f = np.where((((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) < 0)[:, None], f[:, ::-1], f); i = np.arange(k); j = (i + 1) % k; h = z(q)
            for col, lo, hi in ((timber, -.25, -.08), (grey, -.75, -.25)): p(col).add(np.vstack([np.column_stack([q, h + lo]), np.column_stack([q, h + hi])]), np.concatenate([f[:, ::-1], f + k, np.column_stack([i, j, k + j, i, k + j, k + i]).reshape(-1, 3)]))
    # its rails: along the whole edge but the two landings
    q = np.array(EVAN_DECK); rim = LineString(np.vstack([q[:12]])), LineString(q[14:-1]); d = 2.4
    for g in rim:
        s = np.arange(0, g.length, d); c = shapely.get_coordinates(shapely.line_interpolate_point(g, np.append(s, g.length))); h = z(c)
        for a, b, ha, hb in zip(c, c[1:], h, h[1:]):
            if np.hypot(*(b - a)) < .2: continue
            for up, w in ((1.1, .1), (.6, .05), (.2, .05)): bar(p(grey), [*a, ha + up], [*b, hb + up], w)
            bar(p(grey), [*a, ha - .1], [*a, ha + 1.1], .08)
    (n, s, tall) = EVAN_ARCH; n, s = np.array(n), np.array(s); ln = float(np.hypot(*(s - n))); u = (s - n) / ln; zd = 5.8
    q = arc(ln / 2, tall, 18); q = np.column_stack([ln / 2 * np.sin(np.linspace(-1, 1, 19) * math.pi / 2), tall * np.cos(np.linspace(-1, 1, 19) * math.pi / 2)**.8]); pts = np.column_stack([n + u * (q[:, 0] + ln / 2)[:, None], zd - .3 + q[:, 1]])
    tube(p(white), pts, 1.0 + .5 * np.abs(np.linspace(-1, 1, 19)), .8)
    side = np.array([-u[1], u[0]]); mid = (n + s) / 2; crown = np.array([*mid, zd + tall - .5])
    for f in (.36, .64):                                                 # the steel triangle that holds up the middle of the walk
        c = n + u * ln * f; hz = float(np.interp(f * ln, q[:, 0] + ln / 2, q[:, 1])) + zd - .4
        for k in (-1, 1): bar(p(white), [*c, hz], [*(mid + side * k * 4.0), float(z(mid[None])[0]) - .3], .22)
    bar(p(white), [*(mid - side * 4.2), float(z(mid[None])[0]) - .4], [*(mid + side * 4.2), float(z(mid[None])[0]) - .4], .35)
    # the bluestone island in the south, with the bar on it (the bake draws the pontoon under the north jetty: it is mapped as a pier)
    hull = lambda c, l, w: [(c[0] + l * x, c[1] + w * y) for x, y in ((-1, 0), (-.6, .8), (0, 1), (.6, .8), (1, 0), (.6, -.8), (0, -1), (-.6, -.8))]
    level = Bridge('', (0, 0), (1, 0), 1, [(0, 0), (1, 0)])
    level.frustum(p(stone), hull((168.5, -693), 15, 6.0), hull((168.5, -693), 14.5, 5.8), -3, 2.3); level.frustum(p('#8a847b'), hull((168.5, -693), 14.7, 5.9), hull((168.5, -693), 14.7, 5.9), 2.3, 2.7)
    for c in ((184.3, -636), (186, -646), (170.5, -690), (176, -689), (167.5, -700), (171, -716)): zc = float(z(np.array([c]))[0]) - .7; turn(p(stone), *c, [(.7, -3), (.7, zc)], 8)
    return p.models('Evan Walker Bridge', 'Bridge')


# ------------------------------------------------------------------ Seafarers Bridge (2009)
# From Docklands to South Wharf: a slight hump of a deck hung from two fans of white elliptical arches, three at the north pier
# and four at the south, each leaning its own way over the walk like the ribs of a ship, tied to each other and to the deck;
# 75 m between the piers (Wikipedia). Highest point 14.5 m AHD (structure 808884), taken for the tallest arch of the south
# fan. The arches' leans and lengths are read off "Seafarers Bridge December 2012", "South Wharf Foot Bridge" and "Looking
# south on Seafarers Bridge December 2012". Colour at night, blue under the deck and white on the arches, from the second.
SEAFARERS = Bridge('Seafarers Bridge', (-999.0, -1065.6), (-955.4, -1185.6), 4.2, [(0, 2.05), (25, 3.5), (64, 4.4), (101, 3.5), (127.7, 1.85)], ways=(442878508,))
SEAFARERS_FANS = ((25.5, 8.6, (-52, -2, 46)), (100.5, 10.6, (-58, -22, 14, 52)))      # each pier's t, its arches' length, and their leans along the bridge in degrees


def seafarers_bridge():
    p = Paint(); B = SEAFARERS; L = B.len; white, deck, glass = '#f0efea', '#b9bcbb', '#a9c6c8'
    ts = np.linspace(0, L, 25); B.run(p(deck), ts, -4.0, 4.0, lambda t: B.deck(t) - .5, lambda t: B.deck(t) - .1); B.run(p('#8f9698'), ts, -1.6, 1.6, lambda t: B.deck(t) - 1.0, lambda t: B.deck(t) - .5)
    for k in (-1, 1):
        B.run(p('#e9ebea'), ts, *order(k * 3.95, k * 4.25), lambda t: B.deck(t) - .55, lambda t: B.deck(t) + .02); B.run(p('#3f62d0', LIT), ts[1:-1], *order(k * 3.6, k * 3.9), lambda t: B.deck(t) - .62, lambda t: B.deck(t) - .5)
        B.run(p(glass), ts, *order(k * 4.05, k * 4.11), lambda t: B.deck(t) + .1, lambda t: B.deck(t) + 1.1); B.run(p(STEEL), ts, *order(k * 4.0, k * 4.14), lambda t: B.deck(t) + 1.1, lambda t: B.deck(t) + 1.18)
    for t0, tall, leans in SEAFARERS_FANS:
        z0 = 2.4; B.frustum(p(deck), [(t0 - 3.4, -2.4), (t0 + 3.4, -2.4), (t0 + 3.4, 2.4), (t0 - 3.4, 2.4)], [(t0 - 2.2, -2.0), (t0 + 2.2, -2.0), (t0 + 2.2, 2.0), (t0 - 2.2, 2.0)], -3, .9)
        B.frustum(p(deck), [(t0 - 1.0, -1.5), (t0 + 1.0, -1.5), (t0 + 1.0, 1.5), (t0 - 1.0, 1.5)], [(t0 - 1.5, -4.9), (t0 + 1.5, -4.9), (t0 + 1.5, 4.9), (t0 - 1.5, 4.9)], .9, z0 + .4)
        heads = []
        for lean in leans:
            a = math.radians(lean); r = tall * (1.0 if abs(lean) < 30 else 1.12); th = np.linspace(0, math.pi, 17); x, y = 4.75 * np.cos(th), r * np.sin(th)**.85
            tube(p(white), B.P(t0 + y * math.sin(a), x, z0 + y * math.cos(a)), .5, .36); heads.append((t0 + r * math.sin(a), z0 + r * math.cos(a), lean))
        for w in (-1.5, 1.5):                                              # ties from head to head, and down to the deck past the outer two
            for (ta, za, _), (tb, zb, _) in zip(heads, heads[1:]): bar(p(STEEL), B.P(ta, w, za), B.P(tb, w, zb), .09)
            for (ta, za, lean), d in ((heads[0], -1), (heads[-1], 1)):
                for j in range(4): tb = float(np.clip(ta + d * (3.5 + 3.8 * j), 1, L - 1)); bar(p(STEEL), B.P(ta, w, za), B.P(tb, math.copysign(4.0, w), float(B.deck(tb))), .08)
    return p.models('Seafarers Bridge', 'Bridge')


# ------------------------------------------------------------------ Webb Bridge (2003)
# Robert Owen's and Denton Corker Marshall's: five spans of the Webb Dock railway bridge, 145 m, and a new ramp of 80 m that
# coils down to the south bank, all threaded through hoops of flat steel, 5 to 8.7 m wide and 4 to 8.9 m high, few and far
# apart from the north and crowding into a basket as the ramp turns: it calls up the Koorie eel traps once laid in this river
# (e-architect; Building, 2004; hoops 15 by 150 mm, tied by straps 150 mm wide). Highest point 9.5 m AHD (structure 819011).
# The line is OpenStreetMap's (way 6010115), 188 m. The hoops' spacing and the straps' stagger are read off "Web Bridge in
# Docklands", "Webb Bridge", "Webb Bridge Melbourne 05" and "Docklands and Webb Bridge (15396739824)"; flats are drawn
# thicker than they are, or they would not show.
WEBB_LINE = [(-1409.1, -1005.8), (-1398.4, -1050.7), (-1394.2, -1069.3), (-1391.7, -1080.6), (-1390.6, -1088.7), (-1389.8, -1096.9), (-1389.3, -1111.8), (-1389.9, -1118.9), (-1390.8, -1125.4), (-1392.2, -1129.1), (-1394.7, -1133.2), (-1396.7, -1135.9),
             (-1398.2, -1138.1), (-1399.6, -1140.6), (-1400.4, -1142.8), (-1400.7, -1144.6), (-1400.3, -1146.8), (-1399.1, -1148.7), (-1397.4, -1150.1), (-1395.1, -1150.6), (-1392.3, -1150.3), (-1390.5, -1149.2), (-1389.0, -1147.7), (-1388.0, -1145.7),
             (-1386.9, -1140.6), (-1385.8, -1136.3), (-1384.6, -1133.4), (-1383.1, -1131.8), (-1381.1, -1131.0), (-1378.8, -1130.7), (-1375.8, -1131.1), (-1372.4, -1131.8)]
WEBB_WAYS = frozenset((6010115,)); WEBB_DECK = ((0, 2.1), (14, 3.3), (75, 3.6), (128, 3.5), (165, 2.9), (188, 2.4))


def webb_line(step):
    g = LineString(WEBB_LINE); s = np.linspace(0, g.length, int(g.length / step) + 1); p = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); q = shapely.get_coordinates(shapely.line_interpolate_point(g, np.minimum(s + 1.2, g.length))) - shapely.get_coordinates(shapely.line_interpolate_point(g, np.maximum(s - 1.2, 0)))
    q /= np.hypot(*q.T)[:, None]; return s, p, np.column_stack([-q[:, 1], q[:, 0]])


def webb_deck(s): return np.interp(s, *zip(*WEBB_DECK))


def webb_bridge():
    p = Paint(); steel, skin, deck, conc = '#c3c7c6', '#dadcd9', '#8c8a86', '#a8a49b'
    s, c, nm = webb_line(3.0); z = webb_deck(s); k = len(s); half = 2.3
    def strip(m, w0, z0, w1, z1, th):                                    # a ribbon along the bridge between two offsets, th thick
        a, b = np.column_stack([c + nm * w0, z + z0]), np.column_stack([c + nm * w1, z + z1]); e = np.cross(b - a, np.gradient(np.column_stack([c, z]), axis=0)); e /= np.linalg.norm(e, axis=1, keepdims=True)
        r = np.vstack([a, b, b + e * th, a + e * th]); i = np.arange(k - 1); f = [np.column_stack([x * k + i, y * k + i, y * k + i + 1, x * k + i, y * k + i + 1, x * k + i + 1]).reshape(-1, 3) for x, y in ((0, 1), (1, 2), (2, 3), (3, 0))]
        l = k - 1; f = np.concatenate(f + [np.array([[0, 2 * k, k], [0, 3 * k, 2 * k], [l, k + l, 2 * k + l], [l, 2 * k + l, 3 * k + l]])]); t = r[f] - r.mean(0)
        m.add(r, f if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) > 0 else f[:, ::-1])
    strip(p(deck), -half, -.12, half, -.12, .1); strip(p(conc), -1.7, -.9, 1.7, -.9, .7)
    for d in (-1, 1): strip(p(skin), d * 1.7, -1.0, d * 3.1, -.15, .08); strip(p(skin), d * 3.1, -.15, d * 3.35, 1.1, .08)              # the perforated skin, up to the hand
    # hoops, by how far along the line they stand: the gaps close from 9 m to 1.6 and the hoops swell round the coil
    at, x = [], 4.0
    while x < s[-1] - .5: at.append(x); x += 9 if x < 62 else 4.5 if x < 88 else 2.4 if x < 108 else 1.75
    at = np.array(at); C = np.column_stack([np.interp(at, s, c[:, i]) for i in (0, 1)]); N = np.column_stack([np.interp(at, s, nm[:, i]) for i in (0, 1)]); N /= np.hypot(*N.T)[:, None]; H = webb_deck(at)
    wide = np.interp(at, [0, 60, 110, 135, 160, 188], [6.7, 6.6, 7.0, 8.4, 7.6, 5.4]); tall = np.interp(at, [0, 12, 60, 100, 135, 165, 188], [6.8, 6.2, 5.6, 6.2, 7.2, 6.6, 5.0]); m = 14
    th = np.arange(m) * 2 * math.pi / m; R = np.stack([np.column_stack([C[i] + N[i] * (wide[i] / 2 * np.cos(th))[:, None], H[i] + tall[i] / 2 * np.sin(th) - 1.25 + tall[i] / 2]) for i in range(len(at))])
    for r in R: tube(p(steel), r, .1, .2, closed=True)
    first = int(np.searchsorted(at, 84))                                 # straps from hoop to hoop, each row half a bay on from the last
    for i in range(first, len(at) - 1):
        for j in range(m):
            if (j + i) % 2 == 0 and j not in (10, 11): bar(p(steel), R[i][j], R[i + 1][j], .2, .1)
    for q in (18, 50, 82, 112, 136, 160):                               # the old railway bridge's piers, and the ramp's
        o = np.array([np.interp(q, s, c[:, i]) for i in (0, 1)]); w = np.array([np.interp(q, s, nm[:, i]) for i in (0, 1)]); level = Bridge('', o, o + [w[1], -w[0]], 3, [(0, 0), (1, 0)]); zt = float(webb_deck(q)) - .9
        level.block(p(conc), -1.4, 1.4, -4.2, 4.2, -3, .8); level.block(p(conc), -.7, .7, -2.6, 2.6, .8, zt)
    return p.models('Webb Bridge', 'Bridge')


# ------------------------------------------------------------------ Morell Bridge (1899)
# John Monash's first arched bridge, with J. T. N. Anderson, to W. J. Baltzer's design: three flat arches of reinforced concrete
# on Monier's system, among the first in Australia, now for walkers and riders. Dragons in relief in the spandrels, iron rails,
# and clustered lamps on the piers (Wikipedia). 101 m by 9.4 m; highest point 9.0 m AHD (structure 805194), taken for the rail
# over the crown. Photographs: "Morell Bridge à Melbourne", "Morrell bridge". The dragons are a likeness, coiled as they coil.
MORELL = Bridge('Morell Bridge', (1934.5, -1512.2), (1919.4, -1611.6), 4.7, [(0, 7.05), (50.3, 7.85), (100.5, 7.05)], reach=(16, 16), ways=(253912678,))
MORELL_PIERS = (3.4, 34.6, 65.9, 97.1)


def dragon(F, m, cu, z, s, w, h, d):
    """A dragon coiled in a spandrel w long and h high at its deep end, its head toward the pier and its tail to the crown."""
    x = np.linspace(0, 1, 22); body = np.column_stack([cu + s * w * x, z - h * .42 * (1 - x) + h * .30 * (1 - x)**.7 * np.sin(x * 15)])
    out = LineString(body).buffer(.10, 3, cap_style='flat'); thick = np.interp(x, [0, .15, .5, 1], [.13, .2, .12, .03])
    out = shapely.union_all([Point(q).buffer(t, 2) for q, t in zip(body, thick)] + [LineString(body).buffer(.05, 2)])
    head = Polygon([(cu - s * .1, z - h * .2), (cu - s * .42, z - h * .38), (cu - s * .3, z - h * .52), (cu + s * .15, z - h * .5)]); wing = Polygon([(cu + s * w * .18, z - h * .25), (cu + s * w * .1, z + h * .05), (cu + s * w * .3, z - h * .02), (cu + s * w * .42, z + h * .04), (cu + s * w * .36, z - h * .22)])
    F.relief(m, shapely.union_all([out, head, wing]).simplify(.03), d + .1, d)


def morell_bridge():
    p = Paint(); B = MORELL; cream, light, shade, iron = '#d9cab1', '#e8dcc7', '#bdae95', '#23262b'; fc = 4.45; spring, crown = 4.0, 6.55; L = B.len; pt = .85
    for i, (a, b) in enumerate(zip(MORELL_PIERS, MORELL_PIERS[1:])):
        a, b = a + pt, b - pt; c, h = (a + b) / 2, (b - a) / 2; q = arc(h, crown - spring, 16); R = (h * h + (crown - spring)**2) / (2 * (crown - spring)); zc = crown - R; sof = lambda t: np.interp(t, c + q[:, 0], spring + q[:, 1])
        B.run(p(shade), c + q[:, 0], -fc + .2, fc - .2, sof, lambda t: np.minimum(sof(t) + .5, B.deck(t) - .3)); B.run(p(shade), np.linspace(a, b, 5), -fc + .1, fc - .1, lambda t: B.deck(t) - .5, lambda t: B.deck(t) - .12)
        for side in (-1, 1):
            F = B.face(side); cu = float(B.at(side, c)); top = float(B.deck(c)) - .42; disc = lambda k: Point(cu, zc).buffer(R + k, 90); body = rect(cu - h, spring - .4, cu + h, top)
            F.relief(p(cream), body.difference(disc(0)), fc, fc - .35); F.relief(p(light), body.intersection(disc(.62)).difference(disc(0)), fc + .1, fc)
            for g in getattr(rect(cu - h + .3, spring, cu + h - .3, top - .12).difference(disc(.85)), 'geoms', []):
                s = 1 if g.centroid.x < cu else -1; e = g.bounds[0] if s > 0 else g.bounds[2]; g = g.intersection(rect(*order(e, e + s * h * .62)[:1], 0, max(e, e + s * h * .62), 99))
                F.relief(p(light), g.difference(g.buffer(-.09)), fc + .07, fc); F.relief(p(shade), g.buffer(-.09), fc + .015, fc); hh = g.bounds[3] - g.bounds[1]; dragon(F, p(light), e + s * .75, (g.bounds[3]) - .22, s, h * .42, hh * .8, fc)
            if i == 1: F.box(p('#eef0ee'), cu - 1.1, cu + 1.1, crown + .5, crown + 1.05, fc + .1, fc + .22); [F.box(p('#2b2d30', DARK), cu - .85 + .19 * j, cu - .72 + .19 * j, crown + .72, crown + .86, fc + .22, fc + .235) for j in range(9)]
            ts = np.linspace(a, b, 7); W = lambda x, y: (side * x, side * y)
            B.run(p(light), ts, *W(fc - .3, fc + .25), lambda t: B.deck(t) - .42, lambda t: B.deck(t) + .02)
            for z0, z1 in ((1.05, 1.13), (.72, .76), (.1, .16)): B.run(p(iron), ts, *W(fc - .04, fc + .04), lambda t: B.deck(t) + z0, lambda t: B.deck(t) + z1)
            n = 16; P = lambda t, z: B.P(t, side * fc, float(B.deck(t)) + z)
            for j in range(n + 1): t = a + (b - a) * j / n; B.post(p(iron), t, side * fc, .08, .08, float(B.deck(t)), float(B.deck(t)) + 1.13)
            for j in range(n * 2): t0, t1 = a + (b - a) * j / n / 2, a + (b - a) * (j + 1) / n / 2; bar(p(iron), P(t0, .14), P(t1, .74), .03); bar(p(iron), P(t0, .74), P(t1, .14), .03)
    for i, t in enumerate(MORELL_PIERS):
        river = i in (1, 2); e = fc + .55; lo = -3 if river else 0
        plan = lambda k, x: [(t - k, -x), (t - k * .5, -x - .55), (t + k * .5, -x - .55), (t + k, -x), (t + k, x), (t + k * .5, x + .55), (t - k * .5, x + .55), (t - k, x)]
        B.frustum(p(cream), plan(1.25, e), plan(1.05, e - .1), lo, 3.3); B.frustum(p(light), plan(1.15, e), plan(1.0, e - .15), 3.3, 3.75); B.block(p(cream), t - pt, t + pt, -fc - .3, fc + .3, 3.75, lambda x: B.deck(x) - .12)
        for side in (-1, 1):
            W = lambda x, y: (side * x, side * y); z = float(B.deck(t)); B.block(p(light), t - pt - .15, t + pt + .15, *W(fc - .35, fc + .5), z - .5, z + .05); w = side * (fc + .05)
            B.frustum(p(iron), [(t - .5, w - .4), (t + .5, w - .4), (t + .5, w + .4), (t - .5, w + .4)], [(t - .38, w - .3), (t + .38, w - .3), (t + .38, w + .3), (t - .38, w + .3)], z + .05, z + .95)
            B.turned(p(iron), t, w, [(.34, z + .95), (.12, z + 1.25), (.09, z + 1.5), (.13, z + 1.7), (.07, z + 1.9), (.06, z + 3.2), (.1, z + 3.3)], 6)
            for j in range(4):                                         # three lanterns round the post, and one over it
                o = np.array([.5 * math.cos(j * 2.094), .5 * math.sin(j * 2.094)]) if j < 3 else np.zeros(2); zl = z + (3.05 if j < 3 else 3.55); c0 = B.xy(t, w) + o
                if j < 3: tube(p(iron), [[*B.xy(t, w), z + 2.6], [*(B.xy(t, w) + o * .7), z + 2.62], [*c0, zl]], .05)
                turn(p('#fff1cf', LIT), *c0, [(.09, zl), (.15, zl + .34)], 5); turn(p(iron), *c0, [(.19, zl + .34), (.08, zl + .5), (.01, zl + .66)], 5)
    for e, d in ((0, -1), (L, 1)):
        ts = np.linspace(*order(e, e + d * 16), 4); B.run(p(shade), np.linspace(*order(e + 3.2 * -d, e + d * 16), 5), -fc, fc, 1.0, lambda t: B.deck(t) - .3)
        for k in (-1, 1): B.run(p(cream), ts, *order(k * (fc - .1), k * (fc + .25)), 1.0, lambda t: B.deck(t) + .85); B.run(p(light), ts, *order(k * (fc - .2), k * (fc + .35)), lambda t: B.deck(t) + .85, lambda t: B.deck(t) + 1.0)
    return p.models('Morell Bridge', 'Bridge')


# ------------------------------------------------------------------ for the bake
MODELS = (princes_bridge, queens_bridge, sandridge_bridge, evan_walker_bridge, seafarers_bridge, webb_bridge, morell_bridge)
BRIDGES = (PRINCES, QUEENS, SANDRIDGE, EVAN, SEAFARERS, MORELL)


def bridges(): return [e for f in MODELS for e in f()]


def carried(p):
    """The modelled bridge whose deck a line on the map runs along ('webb' for Webb Bridge), or None."""
    p = np.asarray(p, 'f8')[:, :2]
    for B in BRIDGES:
        if B.follows(p, over=True) or B is EVAN and B.on(p[:, 0], p[:, 1], .8).mean() > .5: return B
    return 'webb' if (shapely.distance(LineString(WEBB_LINE), shapely.points(p)) < 3.6).mean() > .8 else None


def deck_level(way, cl, p, z, zg):
    """bake.py's hook: the heights of a deck a model carries, the model's own; past the bridge's ends, its approach's."""
    B = carried(p)
    if B is None: return None
    if B == 'webb': return webb_deck(shapely.line_locate_point(LineString(WEBB_LINE), shapely.points(p)))
    t, w = B.local(p[:, 0], p[:, 1]); q = t - B.skew * w; return np.where((q >= 0) & (q <= B.len), B.deck(q), np.maximum(B.deck(q), zg))


def approaches():
    """bake.py's hook: [(the ground an approach covers, whether a line there is on it, its height given the ground's)]."""
    def of(B, z):
        def on(c):       # by the part of it that lies there: a street may turn once it is off the bridge
            q = [shapely.get_coordinates(g) for g in shapely.get_parts(shapely.intersection(z, shapely.linestrings(np.asarray(c, 'f8')[:, :2]))) if g.geom_type == 'LineString' and g.length > .1]
            return bool(q) and B.follows(max(q, key=lambda c: np.hypot(*np.diff(c, axis=0).T).sum()))
        return z, on, B.lift
    return [of(B, z) for B in BRIDGES for z in (B.zone(0), B.zone(1)) if z is not None]
