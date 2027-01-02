"""The Manchester Unity Building (Marcus Barlow, 1932), on the north-west corner of Collins and Swanston Streets: hand-built as painted
pieces (cities/painted.py).

An office block of a dozen storeys cased in biscuit-coloured terracotta faience, in the upright commercial Gothic that Chicago's Tribune Tower made
the fashion, and built to the city's old limit of 132 ft with an ornamental tower above it. Canted piers stand 3.81 m apart (12 ft 6 in) up both
fronts, with two fins between each pair; the piers end in a ring of ribs about a green dome and the fins curl over. On the corner the bays change
to two lights, three and two between closer piers. That corner steps in above the roof to an octagon with a pier at each angle, and again to a
lantern, tied to the eight piers by flying arches, and again to a crown and a flagpole. The lantern's windows carry the letters M U. At the second
floor each ordinary bay has a canted oriel over a wide segmental arch. The corner's own oriels, one to each street, run three storeys and carry
Orlando Dutton's groups of Faith, Hope and Charity about the arms of the Manchester Unity Independent Order of Oddfellows.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls' lines, every pier's place on both fronts, the roof deck at 50.9 m AHD, the lantern's
    top at 69.75 and the crown's at 74, the blocks on the roof, the awning's reach. It misses the octagon's eight piers above their parapet, but
    for a few stray points at 64 m, and the flagpole.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 809639: the plan, with the light well on its west side.
  Wikimedia Commons, for measurement only. The cameras of the first three were solved together, from the piers the cloud places, and agree
    about the levels to 0.3 m; each front was then flattened to scale and read.
    "Manchester Unity Building Collins Street.jpg" (2017, CC BY 4.0): the Collins Street front, every sill and head, the awning with its lettering and shields.
    "Manchester Unity Building east facade.jpg" (2009, CC BY-SA 3.0): the Swanston Street front above the fifth floor, the tower's stages.
    "Manchester Unity Building against grey skies, Melbourne.jpg" (2024, CC BY-SA 2.0): the tower from the south-east, its panels.
    "Manchester Unity Building east facade detail.jpg" (2009, CC BY-SA 3.0): the oriels, the arches, the fins' feet, the faceted tiles.
    "Manchester Unity Building spire.jpg" and "... spire detail buttress.jpg" (2009, CC BY-SA 3.0): the letters, trefoils, arches, and the piers' caps.
    "Melbourne Top of Manchester Unity Building seen from the northeast.jpg" (2024, CC BY-SA 4.0): the lantern and crown nearly square on.
    "Manchester Unity building facade, 220 Collins St, Melbourne, Australia.jpg" (2011, CC BY 2.0): the colour in sun.
    "Dutton sculpture Manchester Unity.jpg" (1931, CC BY-SA 4.0): the sculpture, close to.
    "Melbourne's Manchester Unity Building at night.jpg" (2017, CC BY 2.0): what is lit.
  Victorian Heritage Database, place 728, and Wikipedia, as quoted in search results: the architect, the date, the builder (Walter Cooper), the 132 ft
    limit, the terracotta by Wunderlich.

How sure. Measured to about 0.1 m: the piers' places. To about 0.3 m: levels up to the parapet; to 0.5 m, the lantern's and the crown's. Read from
photographs and not surveyed: how far things stand out, the widths of ribs and lights, the awning's height. Likely: that the lantern's north
and west faces carry the letters as its south and east do; that the tower's two inner sides are dressed as its outer ones. A guess: the shops
under the awning, and the walls to the lanes. Dutton's figures are blocked out from one photograph of one group; the same group is drawn on both
streets, which the photographs bear out only as far as its outline. The shield on the left of its base could not be read and is left
blank. Left out: the joints between the faience panels, air conditioners, the roof garden, flags, the pole's stays, and the shops' signs.

At night the crown, the arches round the lantern and the faces behind them are lit gold and the lantern's letters purple, as in the photograph
of 2017; the fronts below stand in the dark, their windows lit room by room (web/src/engine/glass.ts). The lantern's slant faces glowed violet too
that night, and are left with their own lamps.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.painted import Paint, linear, rgb, LIT, LAMPLIT, DARK, GLASS, BEAM
from cities.classical import Frame, gon
from cities.sydney_landmarks import UP, wind_outward

AT = (144.966128, -37.815282); AXIS = 339.92          # +a up Swanston Street, +b toward it: Collins Street's front faces -a
EAST, SOUTH, NORTH, WEST = 10.4, -19.1, 16.9, -9.05     # the planes of the spandrels on the two streets, and the party walls
TB, TA, HALF, OFF = 6.07, -14.77, 4.33, 1.86          # the tower: its middle, half its width, and how far either side of it the octagon's piers stand
SILLS = [21.25, 24.2, 27.2, 30.17, 33.14, 36.11, 39.08, 42.05, 45.02, 47.99]; LIGHT = 2.13   # the floors' sills and a window's height
DECK, PAR, TOWER, OCT = 50.95, 51.3, 54.6, 58.6       # the roof, and the copings of the parapet, the tower's square and its octagon
PIER, FIN = .39, .115                                   # a pier's middle to its face, its ribs standing .05 further, and half a fin
JAMB = .12                                             # the strip of faience between a pier and the first window
# the piers up Swanston Street north of the tower, 3.82 m apart, and west of it on Collins Street
ORDINARY_E = [-6.62 + 3.82 * i for i in range(7)]; ORDINARY_S = [-2.2, -6.15, -8.7]


def loft(m, rings):
    """One closed solid through rings of as many points each, from the foot up."""
    R = [np.asarray(r, 'f8') for r in rings]; n = len(R[0]); v = np.concatenate(R); k = (len(R) - 1) * n; f = [(0, j + 1, j) for j in range(1, n - 1)] + [(k, k + j, k + j + 1) for j in range(1, n - 1)]
    for i in range(len(R) - 1):
        for j in range(n): p, q = i * n + j, i * n + (j + 1) % n; f += [(p, q, q + n), (p, q + n, p + n)]
    m.add(v, wind_outward(v, np.array(f)))


def octo(b, a, ap): return gon(b, a, ap / math.cos(math.pi / 8), 8)      # eight sides by the distance to a side
def stroke(p, q, w):
    """A strip w wide from p to q."""
    p, q = np.array(p, 'f8'), np.array(q, 'f8'); t = (q - p) / np.hypot(*(q - p)); n = np.array([-t[1], t[0]]) * w / 2; return Polygon([p - n, q - n, q + n, p + n])
def segment(u, w0, spring, crown, hw, n=9):
    """An opening under a flat arch: upright to `spring`, then one arc to its crown."""
    r = crown - spring; R = (hw * hw + r * r) / (2 * r); t = math.asin(min(1, hw / R)); q = np.linspace(t, -t, n)
    return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + R * math.sin(x), crown - R + R * math.cos(x)) for x in q])
def lancet(u, w0, w1, hw, n=4):
    """A pointed light: each side an arc about the other's foot."""
    s = w1 - hw * math.sqrt(3); t = np.linspace(0, math.pi / 3, n); right = [(u - hw + 2 * hw * math.cos(x), s + 2 * hw * math.sin(x)) for x in t]
    return Polygon([(u - hw, w0), (u + hw, w0)] + right + [(2 * u - x, y) for x, y in right[-2::-1]])
def trefoil(u, w, r):
    """Three lobes about a point, one to the left and two to the right, as the lantern's panels have them."""
    c = [(u + r * .52 * math.cos(math.radians(t)), w + r * .52 * math.sin(math.radians(t))) for t in (180, 52, -52)]
    return unary_union([Polygon(gon(x, y, r * .5, 8)) for x, y in c]).simplify(.004)


def manchester_unity():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3)
    fa, fin_, span, pale, trim = p('#b59b88', DARK), p('#bca28e', DARK), p('#8b7264', DARK), p('#a88f7d', DARK), p('#a18877', DARK)      # greyer than the photographs have it: the app's sun is warm
    lit, litd = p('#b59b88', LAMPLIT), p(linear(rgb('#a8743c'), .8), LIT)                                       # the faience the lamps reach, and the walls behind it that they stand against
    dome, glass, navy, blind, bar, sillc = p('#7f9c86', DARK), p('#3a444e', GLASS), p('#1c2530', GLASS), p('#8e9a97', DARK), p('#6a5648', DARK), p('#cfbda4', DARK)
    letter, render, roof, hut, cream, stone, shop, inkc, rod = p('#8a3cff', BEAM), p('#b3a796', DARK), p('#85807a', DARK), p('#c9c3b6', DARK), p('#d3c4ae', DARK), p('#9c8c80', DARK), p('#2b3138', GLASS), p('#7d6a58', DARK), p('#d6d0c4', DARK)
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    eight = lambda m, b, a, prof: loft(m, [[at(x, y, z) for x, y in octo(b, a, r)] for r, z in prof])
    WS, WE = F.wall(0, SOUTH, 'S'), F.wall(EAST, 0, 'E')                                                     # u is b on Collins Street, a on Swanston

    # ---- the pieces both fronts are made of
    def pier(b, a, z0, top, ribs, faces=range(8), m=None):
        """A canted pier: eight sides, a rib on each angle above `ribs`, and the cap, where the ribs stand clear about a green dome and a trident
        hangs on each face between them."""
        m = m or fa; body = top - .42; eight(m, b, a, [(PIER, z0), (PIER, body)]); eight(trim, b, a, [(PIER + .035, body - .1), (PIER + .035, body + .04)])
        eight(dome, b, a, [(.36, body), (.35, top - .2), (.25, top - .06), (.09, top)])
        for i in range(8):
            t = (i + .5) * math.pi / 4; n, k = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); c = np.array([b, a]) + n * PIER / math.cos(math.pi / 8)
            if i in faces or (i + 1) % 8 in faces: F.plan(m, [c + k * .055 + n * .05, c - k * .055 + n * .05, c - k * .055 - n * .1, c + k * .055 - n * .1], ribs if i in faces and (i + 1) % 8 in faces else max(ribs, z0), top - .22)
        for i in faces:
            t = i * math.pi / 4; W = F.wall(b + PIER * math.cos(t), a + PIER * math.sin(t), 90 - math.degrees(t)); z = body - .1; k = .75                     # the trident
            W.relief(trim, Polygon([(x * k, z + y * k) for x, y in ((-.03, 0), (.03, 0), (.045, -.2), (.05, -.46), (0, -.54), (-.05, -.46), (-.045, -.2))]), .08, -.02)
            for e in (-1, 1): W.relief(trim, Polygon([(e * x * k, z + y * k) for x, y in ((.05, -.27), (.1, -.24), (.14, -.14), (.145, 0), (.11, 0), (.1, -.11), (.05, -.19))]), .055, -.02)
    def fin(W, u, z0, top, d=.35, half=FIN, foot=True, m=None):
        """A fin: its foot scooped back to the wall, its front upright, its head curled over toward the roof."""
        h = d / .35; s = [(-.1, z0 + .02), (0, z0), (.03, z0 + .06), (.16, z0 + .18), (.3, z0 + .36), (.35, z0 + .5)] if foot else [(-.1, z0), (.35, z0)]
        q = s + [(.35, top - .14), (.325, top - .05), (.26, top), (.18, top - .015), (.1, top - .09), (.03, top - .2), (-.1, top - .27)]
        W.moved(u=u, turn=90).relief(m or fin_, Polygon([(x * h, z) for x, z in q]), half, -half)
    def split(c0, c1, n, half=FIN):
        """The lights between two piers, (middle, width), and the fins that part them."""
        w = (c1 - c0 - 2 * half * (n - 1)) / n; s = w + 2 * half; return [(c0 + w / 2 + i * s, w) for i in range(n)], [c0 + w + half + i * s for i in range(n - 1)]
    def jambs(W, c0, c1, z0, z1):
        for a, b in ((c0 - JAMB - .05, c0 + .01), (c1 - .01, c1 + JAMB + .05)): W.box(fa, a, b, z0, z1, -.4, .05)
    def tiles(W, u, w, z0, z1, seed):
        """A spandrel's tiles, two by two to a light, each faceted across in four like a cut stone."""
        h, k = (z1 - z0) / 2, w / 2
        for i in range(2):
            for j in range(2):
                x0, y0, t = u - w / 2 + i * k, z0 + j * h, (seed + i + 2 * j) % 4; c = [(x0 + .02, y0 + .02), (x0 + k - .02, y0 + .02), (x0 + k - .02, y0 + h - .02), (x0 + .02, y0 + h - .02)]; mid = (x0 + k / 2, y0 + h / 2)
                W.relief(pale, Polygon([c[t], c[(t + 1) % 4], mid]), .045, -.02)
    def frieze(W, u, w, z0, z1):
        """The band under the top floor's sills: pairs of hollow-sided gables with a stem in each."""
        h = z1 - z0
        for e in (-1, 1):
            x, g = u + e * w / 4, w / 4 - .025
            W.relief(pale, Polygon([(x - g, z0), (x - g * .55, z0), (x - g * .2, z0 + h * .34), (x, z0 + h * .7), (x + g * .2, z0 + h * .34), (x + g * .55, z0), (x + g, z0), (x + g * .5, z0 + h * .32), (x + g * .22, z0 + h * .68), (x, z1), (x - g * .22, z0 + h * .68), (x - g * .5, z0 + h * .32)]), .08, -.02)
            W.relief(pale, rect(x - .02, z0, x + .02, z0 + h * .5), .05, -.02)
    def vee(W, u, w, z0, z1, m=None, d=.08):
        """A panel crossed by two bars that fall from its corners to the foot of a post, with a cusp on each."""
        m = m or pale; x = w / 2 - .03; W.box(m, u - .035, u + .035, z0, z1, -.02, d + .03)
        for e in (-1, 1):
            W.relief(m, stroke((u + e * x, z1 - .02), (u + e * .06, z0 + .05), .07), d, -.02)
            for s in (.34, .68): q = np.array([u + e * (x + (.06 - x) * s), z1 - .02 + (z0 + .07 - z1) * s]); W.relief(m, Polygon([q, q + [e * .1, -.05], q + [e * .03, -.11]]) if s < .5 else Polygon([q, q + [-e * .02, .12], q + [-e * .09, .06]]), d - .03, -.02)
    def heads(W, ls, c0, c1, crown, top, kind=vee):
        """A row of flat-arched window heads, a hood over each, and the panels above them up to a coping at `top`."""
        for u, w in ls:
            hole = segment(u, crown - .6, crown - .13, crown, w / 2 - .02); W.relief(fa, rect(u - w / 2 - .01, crown - .42, u + w / 2 + .01, crown + .36).difference(hole), .03, -.25)
            hood = segment(u, crown - .6, crown - .05, crown + .1, w / 2, 7).difference(segment(u, crown - .7, crown - .13, crown - .01, w / 2 - .02, 7)).intersection(rect(u - w / 2, crown - .13, u + w / 2, crown + .2)); W.relief(trim, hood, .13, .0)
            kind(W, u, w, crown + .36, top - .15)
        W.box(span, c0, c1, crown + .3, top - .1, -.85, 0); W.box(trim, c0, c1, crown + .29, crown + .36, -.1, .1); W.box(trim, c0 - .02, c1 + .02, top - .15, top, -.3, .14)
    def floors(W, ls, c0, c1, sills, seed=0, friezes=(47.99,), vees=()):
        """The storeys of one bay: below each sill a spandrel, and the steel windows' bars."""
        for i, z in enumerate(sills):
            lo = z - 2.97 + LIGHT + (.0 if z > 24.5 else .0)
            W.box(span, c0, c1, lo, z - .1, -.85, 0); W.box(trim, c0 - .02, c1 + .02, z - .12, z, -.3, .08); W.box(trim, c0, c1, lo - .03, lo + .05, -.3, .04)
            for j, (u, w) in enumerate(ls):
                if z in friezes: frieze(W, u, w, lo + .12, z - .14)
                elif z in vees: vee(W, u, w, lo + .1, z - .14)
                else: tiles(W, u, w, lo + .05, z - .12, seed + i + j)
            for t in (.55, 1.08, 1.6): W.box(bar, c0, c1, z + t - .02, z + t + .02, -.18, -.1)
    def panes(W, ls, z0, z1):
        for u, w in ls: W.box(glass, u - max(w, .8) / 2, u + max(w, .8) / 2, z0, z1, -.62, -.15); W.box(bar, u - .02, u + .02, z0, z1, -.18, -.095)
    def street(W, c0, c1, n):
        """The foot of a bay: shops below the awning, a pale sill, and the first floor's wide window under its flat arch."""
        W.box(shop, c0 - .1, c1 + .1, 9.0, 13.5, -.6, -.15); W.box(inkc, c0 - .1, c1 + .1, 13.5, 15.1, -.6, -.05); W.box(fa, c0 - .05, c1 + .05, 15.1, 16.9, -.6, 0)
        W.box(sillc, c0 - .05, c1 + .05, 16.9, 17.1, -.3, .16); W.box(sillc, c0 - .05, c1 + .05, 17.1, 17.35, -.3, .26)
        u, hw = (c0 + c1) / 2, (c1 - c0) / 2; r, sp = (.11, 19.35) if n == 3 else (.16, 19.1); crown = 19.8 if n == 3 else 19.55; hole = segment(u, 17.3, sp, crown, hw - r, 13)
        W.box(glass, c0, c1, 17.3, 20.3, -.62, -.15); W.relief(fa, rect(c0 - .05, 17.35, c1 + .05, 20.42).difference(hole), .02, -.3)
        ring = segment(u, sp - .01, sp + .02, crown + .17, hw - .005, 13).difference(segment(u, sp - .6, sp, crown + .02, hw - r + .02, 13)).intersection(rect(c0, sp, c1, 21)); W.relief(trim, ring, .13, 0)
        for x in ((u - hw + r + .22, u + hw - r - .22) if n == 3 else ()): W.box(bar, x - .03, x + .03, 17.35, sp + .25, -.18, -.08)
    def facets(hw, side, front, back):
        """An oriel's plan, (u, d), and its three faces: (the middle of each, its half length, its turn)."""
        P = [(-hw, back), (-side, front), (side, front), (hw, back)]; out = []
        for (u0, d0), (u1, d1) in zip(P, P[1:]): out.append(((u0 + u1) / 2, (d0 + d1) / 2, math.hypot(u1 - u0, d1 - d0) / 2, math.degrees(math.atan2(d1 - d0, u1 - u0))))
        return P, out
    def oriel(W, u, hw, tiers, top, front):
        """A canted bay on a stepped corbel: a panel of vees, arched lights with a pilaster at each angle, and a pierced parapet with its pinnacles.
        tiers: the sills of its floors; top: its coping."""
        W = W.moved(u=u); side = hw * .5; P, fs = facets(hw, side, front, .1); R = lambda g: [(-hw, -.3)] + [(x * (1 + g / hw), d + g) for x, d in P] + [(hw, -.3)]
        for z0, z1, g in ((20.2, 20.3, -.24), (20.3, 20.4, -.14), (20.4, 20.52, 0)): W.prism(trim, R(g), z0, z1)
        W.prism(span, R(-.1), 20.5, top - .12); W.prism(trim, R(.06), top - .15, top)
        for z in tiers: W.prism(trim, R(.06), z - .13, z)
        for k, (x, d, h, turn) in enumerate(fs):
            X = W.moved(u=x, d=d, turn=turn); w = h - .13
            for i, z in enumerate(tiers):
                last = i == len(tiers) - 1; X.box(glass, -w, w, z, z + 2.1, -.5, -.07); X.box(bar, -.02, .02, z, z + 2.05, -.1, -.03)
                for t in (.5, 1.0, 1.5): X.box(bar, -w, w, z + t - .02, z + t + .02, -.1, -.035)
                if i == 0 or last:                                                                                                                         # arched lights below and at the top
                    X.relief(fa, rect(-w, z + 1.75, w, z + 2.38).difference(segment(0, z + 1, z + 1.93, z + 2.06, w - .03, 7)), 0, -.3)
                    X.relief(trim, segment(0, z + 1.93, z + 1.98, z + 2.16, w, 7).difference(segment(0, z + 1, z + 1.93, z + 2.06, w - .03, 7)).intersection(rect(-w, z + 1.93, w, z + 3)), .08, -.1)
                lo = z + (2.38 if i == 0 or last else LIGHT)
                if not last:
                    X.box(fa, -w, w, lo - .02, tiers[i + 1] - .1, -.3, -.02)
                    (vee if i == 0 else frieze)(X, 0, 2 * w, lo + .12, tiers[i + 1] - .16)
            X.box(fa, -w, w, 20.5, tiers[0] - .1, -.3, -.04); vee(X, 0, 2 * w, 20.53, tiers[0] - .14)
            if len(tiers) == 1: z = tiers[0] + 2.38; X.box(fa, -w, w, z - .02, top - .1, -.3, -.04); X.box(trim, -w, w, z - .02, z + .1, -.2, .08); vee(X, 0, 2 * w, z + .13, top - .16)
        for x, d in P:
            x, d = x * .97, d + (0 if abs(x) < hw - .01 else .06); q = lambda r: [W.P(x + i * r, 0, d + j * r) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; r = .135
            W.prism(fa, [(x - r, d - r), (x + r, d - r), (x + r, d + r), (x - r, d + r)], 20.52, top)
            if len(tiers) == 1: loft(fa, [[c + UP * z for c in q(k)] for k, z in ((r, top), (r, top + .22), (r + .03, top + .24), (.09, top + .34), (.02, top + .46))])
        return W, fs

    # ---- the ordinary bays, and the two streets' piers
    def bay(W, u0, u1, n, seed):
        c0, c1 = u0 + PIER + JAMB, u1 - PIER - JAMB; ls, fs = split(c0, c1, n); jambs(W, c0, c1, 20.3, PAR - .1); street(W, c0, c1, n)
        panes(W, ls, 21.2 if n == 2 else 24.1, 50.2); heads(W, ls, c0, c1, SILLS[-1] + LIGHT, PAR)
        floors(W, ls, c0, c1, SILLS[2:] if n == 3 else SILLS, seed, vees=SILLS[:2])
        for u in fs: fin(W, u, 26.3 if n == 3 else 20.4, PAR + .42)
        if n == 2: W.box(fa, c0, c1, 20.35, 21.1, -.3, 0); return
        for u in fs:                                                                                                                                    # the third floor's mullions, with a tile's facets up them
            W.box(pale, u - FIN, u + FIN, 24.0, 26.36, -.3, 0)
            for i in range(5): W.relief(span, Polygon([(u - FIN + .05, 24.2 + .43 * i), (u + FIN - .05, 24.2 + .43 * i), (u + FIN - .05, 24.5 + .43 * i)]), .045, -.02)
        for t in (.55, 1.08, 1.6): W.box(bar, c0, c1, 24.2 + t - .02, 24.2 + t + .02, -.18, -.1)
        W.box(span, c0, c1, 20.35, 24.25, -.3, -.02); oriel(W, (u0 + u1) / 2, (c1 - c0) / 2 - .02, [SILLS[0]], 24.55, .78)
    south = [(ORDINARY_S[2], ORDINARY_S[1], 2), (ORDINARY_S[1], ORDINARY_S[0], 3), (ORDINARY_S[0], TB - HALF, 3)]; east = list(zip([TA + HALF] + ORDINARY_E[:-1], ORDINARY_E, [3] * 7))
    for i, (u0, u1, n) in enumerate(south): bay(WS, u0, u1, n, i)
    for i, (u0, u1, n) in enumerate(east): bay(WE, u0, u1, n, i + 3)
    for b in ORDINARY_S: pier(b, SOUTH - .02, 9.0, 52.6, 44.4, (5, 6, 7))
    for a in ORDINARY_E: pier(EAST + .02, a, 9.0, 52.6, 44.4, (7, 0, 1))
    WE.box(fa, ORDINARY_E[-1] + .3, NORTH - .05, 15.1, PAR, -.5, 0); WS.box(fa, WEST, ORDINARY_S[-1] - .3, 15.1, PAR, -.5, 0)

    # ---- the corner tower
    def side(W, low):
        """One side of the tower's square and the octagon's face over it: two lights, three and two."""
        z0 = 9.0 if low else DECK
        for e in (-1, 1):
            c0, c1 = sorted((e * (OFF + PIER + JAMB), e * (HALF - PIER - JAMB))); ls, fs = split(c0, c1, 2); jambs(W, c0, c1, 20.3 if low else DECK, TOWER - .1); panes(W, ls, 21.2 if low else 51.3, 53.5); heads(W, ls, c0, c1, 53.4, TOWER)
            for t in (.55, 1.08, 1.6): W.box(bar, c0, c1, 51.35 + t - .02, 51.35 + t + .02, -.18, -.1)
            for u in fs: fin(W, u, 20.4 if low else DECK, TOWER + .4, foot=low)
            if low: street(W, c0, c1, 2); W.box(fa, c0, c1, 20.35, 21.1, -.3, 0); heads(W, ls, c0, c1, SILLS[-1] + LIGHT, 51.35); floors(W, ls, c0, c1, SILLS, 1, (27.2, 47.99), SILLS[:2])
        c1 = OFF - PIER - JAMB; c0 = -c1; ls, fs = split(c0, c1, 3); jambs(W, c0, c1, 20.3 if low else DECK, OCT - .1); panes(W, ls, 32.5 if low else 51.3, 57.55); heads(W, ls, c0, c1, 57.5, OCT, kind=arcade)
        W.box(blind, c0, c1, 54.15, 54.5, -.3, -.11)
        for t in (.9, 1.85, 4.2, 5.2): W.box(bar, c0, c1, 51.35 + t - .02, 51.35 + t + .02, -.18, -.1)
        for u in fs: fin(W, u, 32.35 if low else DECK, OCT + .45, foot=low)
        if not low: return
        street(W, c0, c1, 3); heads(W, ls, c0, c1, SILLS[-1] + LIGHT, 51.35); floors(W, ls, c0, c1, SILLS[5:], 2); W.box(span, c0, c1, 32.05, 33.14, -.3, 0); W.box(trim, c0, c1, 32.02, 32.16, -.3, .1); W.box(trim, c0 - .02, c1 + .02, 33.02, 33.14, -.3, .08)
        for t in (.55, 1.08, 1.6): W.box(bar, c0, c1, 33.14 + t - .02, 33.14 + t + .02, -.18, -.1)
        W.box(span, c0 - .02, c1 + .02, 20.35, 32.05, -.3, -.02); X, _ = oriel(W, 0, c1 - .02, SILLS[:3], 30.1, .98); group(X)
    def arcade(W, u, w, z0, z1, m=None, n=3, gl=None):
        """A band of little pointed lights, their mullions crossing in the heads."""
        m = m or pale; W.box(gl or blind, u - w / 2, u + w / 2, z0, z1, -.2, .03); k = w / n; hole = [lancet(u - w / 2 + (i + .5) * k, z0 - .2, z1 - .06, k / 2 - .03) for i in range(n)]
        W.relief(m, rect(u - w / 2, z0, u + w / 2, z1).difference(unary_union(hole)), .09, -.1)
    def group(X):
        """Orlando Dutton's group on the oriel's head: the Order's shield under its globe and open hand, a mother with her child and a second woman standing
        either side of it, and two kneeling at the ends, one holding a cross. The base's middle rises in a double curve over a relief."""
        g, z = stone, 30.1; top = Polygon([(-.72, z - .05), (.72, z - .05), (.72, z + .1), (.5, z + .13), (.3, z + .27), (0, z + .34), (-.3, z + .27), (-.5, z + .13), (-.72, z + .1)]); X.relief(trim, top, 1.1, .3)
        B = X.moved(d=1.03); B.box(fa, -.6, .6, 29.58, 29.96, -.2, .0)
        for x, h in ((-.44, .2), (-.35, .26), (-.26, .18)): B.relief(g, Polygon([(x - .04, 29.66), (x + .05, 29.66), (x + .03, 29.66 + h), (x - .02, 29.66 + h)]), .05, -.02)                        # a ship's sails,
        for x, h in ((-.1, .22), (.02, .28), (.17, .28)): B.relief(g, Polygon([(x - .05, 29.62), (x + .05, 29.62), (x + .035, 29.62 + h * .75), (x + .025, 29.62 + h), (x - .025, 29.62 + h), (x - .035, 29.62 + h * .75)]), .06, -.02)   # three figures,
        B.relief(g, Polygon(gon(.33, 29.72, .1, 10)).difference(Polygon(gon(.33, 29.72, .065, 10))), .05, -.02); B.relief(g, Polygon([(.47, 29.62), (.53, 29.62), (.51, 29.74), (.56, 29.88), (.44, 29.88), (.49, 29.74)]), .05, -.02)   # a wheel and a sheaf
        def woman(u, d, h, turn=0, lean=0.0):
            """A standing figure in a long gown, h tall: one body from hem to crown, gathered in folds to the waist, a mantle behind and two arms."""
            W = X.moved(u=u, w=z + .1, d=d, turn=turn); s = h / 1.75; prof = ((.25, 0, .0), (.23, .35, .0), (.2, .8, .01), (.17, 1.02, .02), (.19, 1.2, .03), (.21, 1.38, .02), (.1, 1.46, .02), (.075, 1.5, .03), (.105, 1.6, .05), (.1, 1.7, .05), (.04, 1.76, .04))
            loft(g, [[W.P((r * (1 - .12 * (i % 2) * (y < 1))) * math.cos(t) * s + lean * y, y * s, (r * .75 * (1 - .12 * (i % 2) * (y < 1))) * math.sin(t) * s + q) for i, t in enumerate(np.arange(10) * math.pi / 5)] for r, y, q in prof])
            W.relief(g, Polygon([(-.3 * s, 0), (.3 * s, 0), (.27 * s, .8 * s), (.2 * s, 1.4 * s), (-.2 * s, 1.4 * s), (-.27 * s, .8 * s)]), -.08, -.2); return W, s
        def limb(W, a, b, r=.05):
            a, b = W.P(*a), W.P(*b); t = (b - a) / np.linalg.norm(b - a); n = np.cross(t, UP); n /= np.linalg.norm(n); k = np.cross(n, t); loft(g, [[c + (n * math.cos(q) + k * math.sin(q)) * s for q in np.arange(6) * math.pi / 3] for c, s in ((a, r * 1.15), ((a + b) / 2, r), (b, r * .8))])
        W, s = woman(-.55, .7, 1.62, -12); limb(W, (-.2, 1.25, .02), (-.16, .98, .22)); limb(W, (-.16, .98, .22), (.06, 1.0, .24)); limb(W, (.2, 1.25, .02), (.16, 1.08, .2))                            # Charity, the child on her arm
        loft(g, [[W.P(.1 + r * math.cos(t), y, .2 + r * math.sin(t)) for t in np.arange(7) * 2 * math.pi / 7] for r, y in ((.05, .98), (.09, 1.06), (.085, 1.2), (.04, 1.3), (.065, 1.36), (.06, 1.44), (.02, 1.48))])
        W, s = woman(.52, .72, 1.78, 10); limb(W, (-.2, 1.38, .02), (-.2, 1.1, .2)); limb(W, (-.2, 1.1, .2), (.02, 1.02, .24)); limb(W, (.2, 1.38, .02), (.24, 1.05, .08)); limb(W, (.24, 1.05, .08), (.25, .8, .12), .045); W.box(g, .2, .3, .55, .82, .06, .14)
        for e in (-1, 1):                                                                                                                                # the two who kneel, their skirts spread behind them
            W = X.moved(u=e * 1.02, w=z - .02, d=.5, turn=e * 38)
            loft(g, [[W.P(r * math.cos(t) * k + x, y, r * math.sin(t) + q) for t in np.arange(9) * 2 * math.pi / 9] for r, k, y, x, q in ((.27, 1.3, 0, e * .03, -.02), (.25, 1.15, .25, e * .02, 0), (.2, 1, .5, 0, .03), (.15, 1, .68, 0, .05), (.17, 1.1, .88, 0, .06), (.08, 1, 1.0, 0, .08), (.1, 1, 1.1, -e * .02, .1), (.09, 1, 1.2, -e * .02, .1), (.03, 1, 1.25, -e * .02, .09))])
            limb(W, (e * .15, .9, .05), (e * .13, .66, .22), .045); limb(W, (-e * .15, .9, .05), (-e * .1, .62, .24), .045)
            if e > 0: W.box(g, .16, .19, .3, 1.16, .24, .27); W.box(g, .05, .3, .98, 1.01, .24, .27)
            S = X.moved(u=e * 1.0, w=29.5, d=.62, turn=e * 52)                                                                                             # a shield on each cant of the base: the royal arms on the right, crowned and quartered
            S.relief(g, Polygon([(-.15, .4), (.15, .4), (.16, .2), (.09, .06), (0, 0), (-.09, .06), (-.16, .2)]), .13, .0)
            if e > 0: S.box(g, -.012, .012, .05, .39, .12, .18); S.box(g, -.15, .15, .2, .224, .12, .18); S.relief(g, Polygon([(-.08, .41), (.08, .41), (.1, .5), (.05, .47), (0, .53), (-.05, .47), (-.1, .5)]), .14, .0)
        S = X.moved(d=.72); k = z + .34; shield = [(-.3, k + .95), (-.16, k + .9), (0, k + .98), (.16, k + .9), (.3, k + .95), (.31, k + .4), (.24, k + .12), (0, k - .02), (-.24, k + .12), (-.31, k + .4)]; S.relief(g, Polygon(shield), .12, -.1)
        S.box(g, -.015, .015, k + .1, k + .9, .12, .17); S.box(g, -.28, .28, k + .44, k + .47, .12, .17); S.relief(g, Polygon([(-.1, k + .62), (.1, k + .62), (.1, k + .42), (0, k + .28), (-.1, k + .42)]), .2, .1)                        # quartered, a small shield over all
        for e in (-1, 1): S.relief(g, stroke((.08 if e < 0 else .24, k + .58), (.24 if e < 0 else .08, k + .78), .025), .16, .1)                                 # crossed keys
        S.relief(g, Polygon([(.07, k + .2), (.11, k + .2), (.12, k + .28), (.18, k + .28), (.19, k + .2), (.23, k + .2), (.23, k + .36), (.27, k + .38), (.24, k + .42), (.1, k + .37)]), .17, .1)          # the lamb
        S.relief(g, Polygon([(-.25, k + .2), (-.07, k + .2), (-.09, k + .32), (-.16, k + .4), (-.23, k + .32)]), .17, .1)                                        # the beehive
        S.relief(g, Polygon([(-.46, k - .06), (-.2, k + .0), (.2, k + .0), (.46, k - .06), (.46, k + .08), (.2, k + .14), (-.2, k + .14), (-.46, k + .08)]), .3, .1)   # the scroll of the motto
        c = lambda r, y: [S.P(r * math.cos(t), y, r * math.sin(t)) for t in np.arange(10) * math.pi / 5]; loft(g, [c(r * .24, k + 1.2 + y * .24) for r, y in ((.35, -.94), (.8, -.6), (1, 0), (.8, .6), (.35, .94))])           # the globe, and on it the open hand
        S.relief(g, Polygon([(-.05, k + 1.4), (.05, k + 1.4), (.065, k + 1.52), (.1, k + 1.6), (.08, k + 1.62), (.055, k + 1.58), (.05, k + 1.72), (.02, k + 1.76), (-.03, k + 1.75), (-.055, k + 1.7), (-.06, k + 1.52)]), .035, -.035)

    walls = [F.wall(TB, TA - HALF, 'S'), F.wall(TB + HALF, TA, 'E'), F.wall(TB, TA + HALF, 'N'), F.wall(TB - HALF, TA, 'W')]
    for i, W in enumerate(walls): side(W, i < 2)
    for i, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        near = ((5, 6, 7, 0, 1), (7, 0, 1), (), (5, 6, 7))[i]; pier(TB + x * (HALF + .02), TA + y * (HALF + .02), 9.0 if near else DECK, 55.8, 21.0, range(8))
    corners = []
    for x, y in ((-1, -1), (1, -1)): corners.append((x * OFF, y * (HALF + .02), 9.0))
    for x, y in ((1, -1), (1, 1)): corners.append((x * (HALF + .02), y * OFF, 9.0))
    for x, y in ((1, 1), (-1, 1)): corners.append((x * OFF, y * (HALF + .02), DECK))
    for x, y in ((-1, 1), (-1, -1)): corners.append((x * (HALF + .02), y * OFF, DECK))
    for b, a, z0 in corners: pier(TB + b, TA + a, z0, 64.9, 21.0, range(8))
    half = (HALF - OFF) / math.sqrt(2); reach = (HALF + OFF) / 2                                                                                                   # the octagon's four slant faces, above the square
    for i, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        W = F.wall(TB + x * reach, TA + y * reach, (135, 45, 315, 225)[i]); c1 = half - PIER - JAMB; ls, fs = split(-c1, c1, 3); jambs(W, -c1, c1, 54.3, OCT - .1); panes(W, ls, 54.3, 57.55); heads(W, ls, -c1, c1, 57.5, OCT, kind=arcade)
        for u in fs: fin(W, u, 54.3, OCT + .45, foot=False)
        for t in (55.2, 56.2): W.box(bar, -c1, c1, t - .02, t + .02, -.18, -.1)

    # ---- the lantern, tied to the eight piers, and the crown
    AP, CR = 2.62, 1.62
    def capped(b, a, ap, z0, z1, top, m):
        """An eight-sided shaft with a collar of drooping gables and a green cap."""
        eight(m, b, a, [(ap, z0), (ap, z1)]); eight(trim, b, a, [(ap, z1 - .02), (ap * 1.06, z1 + .06), (ap * 1.16, z1 + .2), (ap * 1.1, z1 + .44)]); eight(dome, b, a, [(ap * 1.02, z1 + .42), (ap * 1.02, top - .31), (ap * .16, top)])
        for i in range(8):
            t = i * math.pi / 4; W = F.wall(b + ap * 1.13 * math.cos(t), a + ap * 1.13 * math.sin(t), 90 - math.degrees(t)); h = ap * .5
            W.relief(trim, Polygon([(-h, z1 + .1), (-h * .6, z1 + .1), (0, z1 + .3), (h * .6, z1 + .1), (h, z1 + .1), (0, z1 + .44)]), .06, -.1)
    def ogee(W, u, w, z0, z1):
        """The crown's tracery: a double-curved gable on two cusped legs, its point run up as a stem to a bar across."""
        x, h = w / 2 - .01, z1 - z0; q = [(x, z0), (x * .92, z0 + h * .22), (x * .55, z0 + h * .5), (x * .2, z0 + h * .68), (.035, z0 + h)]; i = [(.0, z0 + h * .52), (x * .3, z0 + h * .36), (x * .36, z0 + h * .22), (x * .55, z0 + h * .2), (x * .62, z0)]
        for e in (-1, 1): W.relief(lit, Polygon([(u + e * a, b) for a, b in q] + [(u, z0 + h)] + [(u + e * a, b) for a, b in i]), .07, -.05); W.relief(lit, stroke((u + e * .03, z0 + h * .86), (u + e * x, z0 + h * .78), .05), .05, -.05)
    for i in range(8):
        t = i * math.pi / 4; cs, sn = math.cos(t), math.sin(t); W = F.wall(TB + AP * cs, TA + AP * sn, 90 - math.degrees(t)); h = AP * math.tan(math.pi / 8); c = h - .3; ls, fs = split(-c, c, 2, .065)
        W.box(span, -c - .1, c + .1, OCT - .3, 68.1, -.45, -.06)
        for j, (u, w) in enumerate(ls):
            W.box(glass, u - w / 2, u + w / 2, 58.7, 60.95, -.4, .0); W.box(lit, u - w / 2, u + w / 2, 60.95, 63.05, -.4, .04)
            W.box(blind, u - .2, u + .2, 61.5, 62.9, 0, .08); [W.relief(lit, rect(u - .22, 61.5 + .35 * k, u + .22, 61.85 + .35 * k).difference(trefoil(u, 61.675 + .35 * k, .155)), .13, .0) for k in range(4)]
            W.box(navy, u - w / 2, u + w / 2, 63.2, 65.4, -.4, .0); W.relief(fa, rect(u - w / 2, 64.95, u + w / 2, 65.6).difference(segment(u, 64, 65.1, 65.25, w / 2 - .01, 7)), .07, -.1)
            for z in (63.7, 64.2, 64.7): W.box(bar, u - w / 2, u + w / 2, z - .015, z + .015, -.1, .045 if i % 2 else .04)
            if i % 2 == 0:                                                                                                                                # M to the left of the fin and U to its right, in white glass
                a0, a1, y0, y1 = u - w / 2 + .05, u + w / 2 - .05, 63.24, 64.9; q = .13
                if j == 0: L = Polygon([(a0, y0), (a0 + q, y0), (a0 + q, y1 - .62), (u, y0 + .55), (a1 - q, y1 - .62), (a1 - q, y0), (a1, y0), (a1, y1), (a1 - q, y1), (u, y1 - .72), (a0 + q, y1), (a0, y1)])
                else: n = [(u - (w / 2 - .05) * math.cos(x), y0 + .25 - .25 * math.sin(x)) for x in np.linspace(0, math.pi, 7)]; k = [(u - (w / 2 - .05 - q) * math.cos(x), y0 + .3 - .17 * math.sin(x)) for x in np.linspace(math.pi, 0, 7)]; L = Polygon([(a0, y1)] + n + [(a1, y1), (a1 - q, y1)] + k + [(a0 + q, y1)])
                W.relief(letter, L, .085, -.05)
            else: W.box(bar, u - .015, u + .015, 63.2, 65.1, -.1, .045)
            W.box(blind, u - w / 2, u + w / 2, 65.6, 68.0, -.3, .0); W.box(trim, u - w / 2, u + w / 2, 67.22, 67.42, -.1, .12)
            for k in range(5): x = u - w / 2 + .03 + k * (w - .06) / 4; W.box(pale, x - .025, x + .025, 65.6, 67.22, -.05, .08); W.box(pale, x - .045, x + .045, 66.9, 66.98, -.05, .11); W.box(pale, x - .045, x + .045, 65.95, 66.03, -.05, .11)
            arcade(W, u, w, 67.42, 68.06, n=4); W.relief(trim, Polygon([(u - w * .36, 67.42), (u + w * .36, 67.42), (u, 67.56)]), .15, .05)
        W.box(lit, -c, c, 60.92, 61.3, -.1, .11); W.box(trim, -c, c, 63.03, 63.2, -.1, .12); W.box(trim, -c - .05, c + .05, 68.05, 68.2, -.5, .15)
        fin(W, 0, 58.5, 68.95, d=.3, half=.065, foot=False, m=fa); b, a = (TB + (AP / math.cos(math.pi / 8)) * math.cos(t + math.pi / 8) * .985, TA + (AP / math.cos(math.pi / 8)) * math.sin(t + math.pi / 8) * .985); capped(b, a, .29, 58.5, 68.6, 69.75, fa)
        # the crown's face over it: a pair of small windows, slatted heads, tracery
        W = F.wall(TB + CR * cs, TA + CR * sn, 90 - math.degrees(t)); c = CR * math.tan(math.pi / 8) - .24; ls, _ = split(-c, c, 2, .05); W.box(litd, -c - .08, c + .08, 68.0, 72.1, -.35, -.05)
        for u, w in ls:
            W.box(navy, u - w / 2, u + w / 2, 68.2, 68.95, -.2, .0); W.box(navy, u - w / 2, u + w / 2, 68.95, 70.15, -.2, .0)
            W.relief(lit, rect(u - w / 2, 68.85, u + w / 2, 69.2).difference(lancet(u, 68.4, 69.1, w / 2 - .02)), .06, -.1)
            for k in range(4): z = 69.25 + k * .2; W.relief(lit, Polygon([(u - w / 2, z), (u, z + .1), (u + w / 2, z), (u + w / 2, z + .09), (u, z + .19), (u - w / 2, z + .09)]), .06, -.05)
            W.box(lit, u - .02, u + .02, 69.15, 70.15, -.05, .075); W.box(lit, u - w / 2, u + w / 2, 70.12, 71.3, -.2, .05); W.box(litd, u - w / 2, u + w / 2, 71.3, 72.06, -.2, .0); ogee(W, u, w, 71.34, 72.04)
        W.box(trim, -c, c, 71.14, 71.3, -.1, .11); W.box(trim, -c - .04, c + .04, 72.05, 72.2, -.4, .1); fin(W, 0, 68.0, 72.9, d=.26, half=.05, foot=False, m=lit)
        r = CR / math.cos(math.pi / 8) * .985; capped(TB + r * math.cos(t + math.pi / 8), TA + r * math.sin(t + math.pi / 8), .235, 67.9, 72.75, 73.85, lit)
    eight(roof, TB, TA, [(2.3, 67.9), (2.3, 68.12)]); loft(dome, [[at(x, y, z) for x, y in gon(TB, TA, r, 12)] for r, z in ((1.3, 72.1), (1.28, 72.3), (.7, 72.55), (.3, 72.75), (.3, 72.9), (.12, 73.0))])
    loft(rod, [[at(x, y, z) for x, y in gon(TB, TA, r, 8)] for r, z in ((.1, 72.9), (.1, 78.4), (.07, 78.5), (.055, 83.45), (.17, 83.47), (.17, 83.62), (.05, 83.7))])
    for i in range(8):                                                                                                                                       # the flying arches: a quarter arch, three lights over it, a rail
        b0, a0 = corners[i][0], corners[i][1]; t = math.atan2(a0, b0); k = round((math.degrees(t) - 22.5) / 45) * 45 + 22.5; r = AP / math.cos(math.pi / 8) * .985; b1, a1 = r * math.cos(math.radians(k)), r * math.sin(math.radians(k))
        dx, dy = b0 - b1, a0 - a1; L = math.hypot(dx, dy); W = F.wall(TB + b1, TA + a1, 90 - math.degrees(math.atan2(dy, dx)) - 90); W = W if float(W.U @ (F.B * dx + F.A * dy)) > 0 else F.wall(TB + b1, TA + a1, 90 - math.degrees(math.atan2(dy, dx)) + 90)
        u0, u1 = .24, L - PIER + .05; low = lambda u: 60.75 + 1.0 * math.sqrt(max(0, 1 - ((u1 - u) / (u1 - u0)) ** 2)); us = np.linspace(u0, u1, 9)
        W.relief(lit, Polygon([(u, low(u)) for u in us] + [(u, low(u) + .34) for u in us[::-1]]).simplify(.001), .2, -.2); W.box(lit, u0, u1, 63.35, 63.62, -.17, .17); W.box(trim, u0, u1, 63.6, 63.75, -.21, .21)
        n = 3; w = (u1 - u0 - .1) / n
        for j in range(n + 1): x = u0 + .05 + j * w; W.box(lit, x - .055, x + .055, low(max(u0, min(u1, x))) + .2, 63.4, -.14, .14)
        for j in range(n): x = u0 + .05 + (j + .5) * w; h = w / 2 - .05; W.relief(lit, rect(x - h, 63.05, x + h, 63.4).difference(lancet(x, 62.9, 63.34, h - .02, 3)), .1, -.1)

    # ---- the body behind it all, the roofs and the awning
    plan = Polygon([(10.15, NORTH), (-12.3, NORTH), (-12.3, 16.6), (-15.9, 16.6), (-15.9, 8.6), (-9.3, 8.6), (-9.3, 1.4), (-6.8, 1.4), (-6.8, .9), (-3.5, .9), (-3.5, -5.9), (-9.0, -5.9), (-9.0, SOUTH + .25), (10.15, SOUTH + .25)])
    F.extrude(render, plan, 9.0, DECK); F.extrude(roof, plan.buffer(-.3, join_style='mitre').simplify(.01), DECK - .1, DECK + .06); F.block(render, (WEST + .02, WEST + .3, SOUTH + .55, -5.9), DECK - .1, PAR); F.block(render, (WEST, 9.85, NORTH - .3, NORTH), DECK - .1, PAR)
    far = p('#8a7668', DARK)                                                                                                                                 # plain slabs and cores of four sides, all that is left of it from far off, where only what is over 4 m wide or 32 m long is drawn
    F.block(far, (9.5, 10.2, SOUTH + .3, NORTH - .1), 15.0, DECK - .15); F.block(far, (WEST + .1, 10.1, SOUTH + .2, SOUTH + .9), 15.0, DECK - .15)
    for h, z0, z1 in ((2.85, DECK, OCT - .25), (1.75, 35.0, 68.0), (.98, 38.0, 72.1)): F.block(far, (TB - h, TB + h, TA - h, TA + h), z0, z1)
    F.block(span, (TB - HALF + .25, TB + HALF - .25, TA - HALF + .25, TA + HALF - .25), DECK - .3, TOWER - .2); F.block(roof, (TB - HALF + .3, TB + HALF - .3, TA - HALF + .3, TA + HALF - .3), TOWER - .3, TOWER - .12)
    o = HALF - .25; q = OFF - .1; ring = [(TB + x, TA + y) for x, y in ((-q, -o), (q, -o), (o, -q), (o, q), (q, o), (-q, o), (-o, q), (-o, -q))]; F.plan(span, ring, TOWER - .4, OCT - .2); F.plan(roof, [(TB + (b - TB) * .97, TA + (a - TA) * .97) for b, a in ring], OCT - .3, OCT - .1)
    for box4, z in (((-3.5, 5.1, -8.4, 8.4), 55.3), ((-9.3, -3.52, 1.45, 8.9), 55.0), ((-6.7, 1.6, 9.7, 16.85), 61.5), ((-15.85, -12.35, 11.8, 16.55), 53.7), ((-12.3, -6.75, 8.95, 12.0), 55.2), ((1.65, 6.9, 8.45, 13.6), 53.2)):
        F.block(hut, box4, DECK - .1, z); F.block(roof, box4, z - .1, z + .08, -.25)
    outer = Polygon([(WEST, NORTH), (WEST, -23.4)] + [(10.44 + 4.56 * math.cos(x), -17.85 + 5.55 * math.sin(x)) for x in np.linspace(-math.pi / 2, 0, 11)] + [(15.0, NORTH)])
    foot = rect(WEST - 1, SOUTH, EAST, NORTH + 1); hood = outer.difference(foot); F.extrude(p('#a58d7e', DARK), hood.buffer(-.1, join_style='mitre'), 15.5, 15.75)
    F.extrude(cream, outer.difference(outer.buffer(-.14, join_style='mitre')).difference(rect(WEST - 1, SOUTH - .6, EAST + .6, NORTH + 1)).simplify(.004), 15.42, 16.2)
    A, E = F.wall(0, -23.4, 'S', .33), F.wall(15.0, 0, 'E', .33)
    def badge(W, u):
        """The Order's MU on a stepped shield, its head and foot cut in fingers."""
        for k, h, lo in ((-2, .32, .32), (-1, .46, .46), (0, .56, .56), (1, .46, .46), (2, .32, .32)): W.box(sillc, u + k * .13 - .055, u + k * .13 + .055, 15.5 - lo - .2, 15.5 + h + .2, .05, .18)
        W.box(sillc, u - .33, u + .33, 15.14, 15.86, .02, .14); W.relief(inkc, Polygon([(u - .2, 15.24), (u - .13, 15.24), (u - .13, 15.55), (u, 15.35), (u + .13, 15.55), (u + .13, 15.24), (u + .2, 15.24), (u + .2, 15.78), (u + .13, 15.78), (u, 15.52), (u - .13, 15.78), (u - .2, 15.78)]), .22, .1)
    def text(W, m, s, u, z, h, d0, d1):
        """Plain capitals, h high, about u."""
        w = h * .62; gap = h * .22; t = h * .15; x = u - (sum(w * (.45 if c == ' ' else 1) + gap for c in s) - gap) / 2
        for c in s:
            if c == ' ': x += w * .45 + gap; continue
            H = lambda y, a=0., b=1.: rect(x + a * w, z + y * (h - t), x + b * w, z + y * (h - t) + t); V = lambda a, lo=0., hi=1.: rect(x + a * (w - t), z + lo * h, x + a * (w - t) + t, z + hi * h); D = lambda a, b: stroke((x + a[0] * w, z + a[1] * h), (x + b[0] * w, z + b[1] * h), t)
            g = {'M': lambda: [V(0), V(1), D((.1, .95), (.5, .35)), D((.9, .95), (.5, .35))], 'A': lambda: [D((.08, 0), (.5, .97)), D((.92, 0), (.5, .97)), H(.32, .2, .8)], 'N': lambda: [V(0), V(1), D((.1, .95), (.9, .05))], 'C': lambda: [V(0), H(0), H(1)], 'H': lambda: [V(0), V(1), H(.5)],
                 'E': lambda: [V(0), H(0), H(.5, 0, .85), H(1)], 'S': lambda: [H(0), H(.5), H(1), V(0, .5, 1), V(1, 0, .5)], 'T': lambda: [V(.5), H(1)], 'R': lambda: [V(0), H(1), H(.5), V(1, .5, 1), D((.45, .5), (.92, .02))], 'U': lambda: [V(0), V(1), H(0)], 'I': lambda: [V(.5)],
                 'Y': lambda: [V(.5, 0, .5), D((.08, .97), (.5, .48)), D((.92, .97), (.5, .48))], 'D': lambda: [V(0), H(0, 0, .85), H(1, 0, .85), V(1, .08, .92)], 'O': lambda: [V(0), V(1), H(0), H(1)], 'L': lambda: [V(0), H(0)], '2': lambda: [H(0), H(.5), H(1), V(1, .5, 1), V(0, 0, .5)], '0': lambda: [V(0), V(1), H(0), H(1)], 'W': lambda: [V(0), V(1), D((.1, .05), (.5, .65)), D((.9, .05), (.5, .65))]}[c]()
            W.relief(m, unary_union(g).intersection(rect(x, z, x + w, z + h)).simplify(.004), d1, d0); x += w + gap
    sign = Polygon([(-4.8, 15.02), (-.5, 15.02), (-.5, 16.12), (-1.65, 16.12), (-1.85, 16.3), (-2.2, 16.42), (-3.1, 16.42), (-3.45, 16.3), (-3.65, 16.12), (-4.8, 16.12)]); A.relief(cream, sign, .1, -.1)
    text(A, sillc, 'MANCHESTER', -2.65, 15.62, .36, .08, .17); text(A, sillc, 'UNITY ARCADE', -2.65, 15.14, .36, .08, .17)
    for u in (-5.25, .35):
        for q, c, d in ((.24, inkc, .03), (.17, cream, .08), (.08, inkc, .13)): A.box(c, u - q, u + q, 15.5 - q, 15.5 + q, -.05, d)
    for u in (1.6, 4.22, 7.94, 10.44): badge(A, u)
    text(A, inkc, '220 COLLINS STREET', 6.08, 15.38, .22, -.02, .05)
    for u in (-17.85, -4.06): badge(E, u)
    text(E, inkc, 'SWANSTON STREET', -14.45, 15.38, .22, -.02, .05)
    for W, d, us in ((WS, 4.1, ORDINARY_S[:2] + [TB - HALF, TB - OFF, TB + OFF]), (WE, 4.4, [TA - OFF, TA + OFF, TA + HALF] + ORDINARY_E[:-1])):                       # the rods that hang it from the piers
        for u in us:
            a, b = W.P(u, 19.0, .5), W.P(u, 16.15, d); t = (b - a) / np.linalg.norm(b - a); n = W.U * .025; k = np.cross(t, W.U) * .025; loft(rod, [[c + n + k, c - n + k, c - n - k, c + n - k] for c in (a, b)])
    return p.models('Manchester Unity Building')
