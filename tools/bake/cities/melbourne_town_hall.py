"""Melbourne Town Hall, Swanston and Collins Streets (Reed and Barnes, 1867 to 1870; the portico 1887): hand-built as painted pieces (cities/painted.py).

A French Renaissance palace on a corner. Over a basement of rock-faced bluestone one giant Corinthian order runs along both streets, fluted columns where the wall
falls back and square pilasters where it comes forward, with two floors of windows between them: plain below, and above under round arches with a
shell in each. At the corner stands the clock tower, its corners cut off, twin columns at each of them round the dials, and a scaled dome with a
lantern. On Swanston Street a great portico stands out over the footpath. In its pediment are the city's arms: a shield quartered by a cross, and a
kangaroo over it, among scrolls and flowers. Behind rise two mansards with iron crests and the long gabled roof of the main hall.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): every wall plane, the cornices, the tower's width by level to the ball at 52.2 m AHD, the mansards, the
    hall's roof (ridge 40.4) and the setbacks over Collins Street.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 818838: the plan.
  Wikimedia Commons, for measurement only, each through a camera solved with the survey's points (rms 4 to 11 pixels in 4,000).
    "AUS Melbourne, Central Business District, Melbourne Town Hall 008.jpg" (CC BY-SA 4.0), square on: the portico, the bays and every level; the arms and swags are traced from it.
    "... 009.jpg" (CC BY-SA 4.0): the north pavilion, the portico's side. "... 007.jpg" (CC BY-SA 4.0): Collins Street. "... 002.jpg" (CC BY-SA 4.0): the tower's pavilion, near.
    "Melb City Town Hall (Clock Tower).jpg" (public domain): the tower's stages and dials. "Melbourne Town Hall (December 2014).jpg" (CC BY-SA 4.0): at night, under coloured light for a festival.
  The architect and dates are as commonly given (Victorian Heritage Database, place 797), not checked against the register itself.

How sure. Measured to about 0.1 m: Swanston Street and the portico. To about 0.2 m: the tower. To about 0.4 m: the bays of Collins Street, which one oblique photograph shows, set out evenly about their middle as it shows
them. Likely: the last eleven metres of Collins Street, half hidden by a tram, drawn with two arched bays; the crest over each pavilion's window, which carries a shield whose charge cannot be read and is left plain. A guess:
the walls that face the lanes, drawn plain; an ordinary night, with the stone in the dark and the windows lit. The dials stand at ten past ten. Left out: the words under the arms, which cannot be read; the iron railings and
area on Collins Street; flower boxes. The council's offices to the north (1908, structure 804893) are a building of their own, which no photograph to hand shows clear of its trees, and stay as the council's survey has them.

Not yet drawn: the town hall before its portico, and before the fire of 1925 that took the main hall.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from cities.painted import Paint, ASHLAR, ROUGH, DENTILS, FLUTED, DARK, GLASS, LIT
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, segment
from cities.melbourne_gpo import arch, rim
from cities.sydney_landmarks import UP

AT = (144.96685, -37.81505); AXIS = 339.5                              # +a up Swanston Street, whose front faces -b; Collins Street's faces -a
TB, TA, MID, C0 = -20.12, -17.52, 6.07, -1.45                          # the tower's middle; the portico's, along Swanston Street; Collins Street's
PLAN = [(-23.5, -21.05), (-16.75, -21.05), (-16.75, -20.35), (13.85, -20.35), (13.85, -21.05), (20.85, -21.05), (20.85, -20.35), (31.9, -20.35), (31.9, 33.4), (-23.5, 33.4), (-23.5, 25.25), (-22.45, 25.25), (-22.45, -13.95), (-23.5, -13.95)]
PORCH = [(-30.55, -.95), (-22.2, -.95), (-22.2, 13.1), (-30.55, 13.1)]
ARCHED_W = (-3.5, -7.0, -10.5, 15.9, 19.35, 22.9)                       # Swanston Street's arched bays, and the columns between them
COLS_W = (-1.75, -5.25, -8.7, -12.15, 17.35, 20.85, 24.4)
BL = (14.3, 13.87, 13.44, 13.01, 12.58, 12.15, 11.72)                    # the bluestone's beds


def town_hall():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3)
    st, wallc, pale, teeth = p('#cdbf9f', DARK), p('#c9bb9b', ASHLAR), p('#d5cbb4', DARK), p('#cdbf9f', DENTILS)
    fl, cap_, carve, scale = p('#cdbf9f', FLUTED), p('#9f917a', DARK), p('#85796a', DARK), p('#8d8068', DARK)
    blue, rough, flute, dark = p('#4c4c4f', DARK), p('#56565a', ROUGH), p('#515154', DENTILS), p('#3a3a3c', DARK)
    glass, frame, door, bronze, iron, slate, slate2, brown, lead = p('#343c42', GLASS), p('#4b2428', DARK), p('#4a2022', DARK), p('#6b4f33', DARK), p('#33423f', DARK), p('#666a7c', DARK), p('#5d5151', DARK), p('#8b6f5e', DARK), p('#9b9a96', DARK)
    dial, ink, lampg, gold, ceil = p('#eef0e4', LIT), p('#26282a', DARK), p('#fbf3dc', LIT), p('#c08a3a', DARK), p('#b9b3a2', DARK)
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z

    def belt(m, plan, prof, skip=()):
        """A moulding round a plan, an edge at a time, mitred: prof, four (out, level) points going round."""
        n = len(plan); nor = []
        for i in range(n): (x0, y0), (x1, y1) = plan[i], plan[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); nor.append(((y1 - y0) / L, (x0 - x1) / L))
        R = [[at(plan[i][0] + (nor[i - 1][0] + nor[i][0]) * o, plan[i][1] + (nor[i - 1][1] + nor[i][1]) * o, z) for o, z in prof] for i in range(n)]
        for i in range(n):
            if i not in skip: loft(m, [R[i], R[(i + 1) % n]])
    band = lambda z0, z1, o0, o1=None, i=-.3: [(i, z0), (o0, z0), (o0 if o1 is None else o1, z1), (i, z1)]
    def run(W, m, u0, u1, prof, e0=0, e1=0): loft(m, [[W.P(u0 - e0 * max(o, 0), z, o) for o, z in prof], [W.P(u1 + e1 * max(o, 0), z, o) for o, z in prof]])
    def tier(W, m, u, prof, back=-.05):
        """A block about u whose half width and reach change with its height: prof, (half width, out, level)."""
        loft(m, [[W.P(u - h, z, back), W.P(u + h, z, back), W.P(u + h, z, d), W.P(u - h, z, d)] for h, d, z in prof])
    def wall(W, m, u0, u1, z0, z1, rows, d=0.0, deep=.5):
        """A wall in blocks round its openings. rows, from the foot up: (the openings' middles, sill, head, half width)."""
        z = z0
        for us, lo, hi, hw in rows:
            if lo > z + .01: W.box(m, u0, u1, z, lo, d - deep, d)
            x = u0
            for u in sorted(us): W.box(m, x, u - hw, lo, hi, d - deep, d); x = u + hw
            W.box(m, x, u1, lo, hi, d - deep, d); z = hi
        if z1 > z + .01: W.box(m, u0, u1, z, z1, d - deep, d)
    def light(W, u, hw, z0, z1, d, tr=True):
        """A pair of casements in dark red timber, with a light over them."""
        W.box(glass, u - max(hw, .41), u + max(hw, .41), z0, z1, d - .4, d)
        for a, b, c, e in ((u - hw, u - hw + .1, z0, z1), (u + hw - .1, u + hw, z0, z1), (u - hw + .1, u + hw - .1, z1 - .1, z1), (u - hw + .1, u + hw - .1, z0, z0 + .12), (u - .06, u + .06, z0 + .12, z1 - .1)): W.box(frame, a, b, c, e, d - .1, d + .07)
        if tr: W.box(frame, u - hw + .1, u + hw - .1, z1 - .55, z1 - .42, d - .1, d + .09)
    def balusters(W, u0, u1, z0, z1, d, m=None, pitch=.27):
        n = max(1, round((u1 - u0) / pitch)); h = z1 - z0
        for i in range(n): u = u0 + (i + .5) * (u1 - u0) / n; loft(m or st, [[W.P(u + x * r, z0 + h * t, d + y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t, r in ((0, .07), (.35, .085), (.72, .04), (1, .07))])
    def leaves(ring, z, r0, r1, h, m=None):
        """A row of leaves round a capital: ring(reach, tooth) gives the points."""
        loft(m or cap_, [ring(r0, .02, z), ring(r0 + .02, .05, z + h * .7), ring(r1, .09, z + h)])
    def capital(b, a, r, square, z=23.44, h=1.02, k=1.0):
        """A Corinthian capital on a round shaft or a square pier, in two rows of leaves with scrolls at its corners."""
        if square:
            t = [(x, y) for s in range(4) for x, y in [((-1 + i / 4), -1) for i in range(8)]]; rot = lambda s, x, y: ((x, y), (-y, x), (-x, -y), (y, -x))[s]
            pts = [(rot(i // 8, *q), i % 2) for i, q in enumerate(t)]; ring = lambda q, g, z_: [at(b + x * (q - g * o), a + y * (q - g * o), z_) for (x, y), o in pts]
        else: ring = lambda q, g, z_: [at(b + (q - g * (i % 2)) * math.cos(i * math.pi / 8), a + (q - g * (i % 2)) * math.sin(i * math.pi / 8), z_) for i in range(16)]
        F.block(cap_, (b - r * .8, b + r * .8, a - r * .8, a + r * .8), z + .02, z + h * .9) if square else loft(cap_, [[at(x, y, q) for x, y in gon(b, a, s, 10)] for s, q in ((r * .9, z), (r * .95, z + h * .9))])
        leaves(ring, z + .04, r * 1.02, r * 1.3, h * .4); leaves(ring, z + h * .38, r * 1.04, r * 1.42, h * .36)
        for i in (-1, 1):
            for j in (-1, 1):
                x, y = b + i * r * 1.18, a + j * r * 1.18; q = .13 * r / .46; loft(cap_, [[at(x + i * o + u * q, y + j * o + v * q, z + h * w) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o, w in ((-.16, .66), (.02, .8), (.05, .9))])
        for s, z0, z1 in ((1.3, z + h * .88, z + h * .94), (1.42, z + h * .94, z + h)): F.block(cap_, (b - r * s, b + r * s, a - r * s, a + r * s), z0, z1)
    def column(b, a, r=.46, z0=16.54):
        """A giant fluted column on its base."""
        R = lambda q, z, n=14: [at(x, y, z) for x, y in gon(b, a, q, n)]
        F.block(st, (b - r * 1.38, b + r * 1.38, a - r * 1.38, a + r * 1.38), z0, z0 + .1); loft(st, [R(r * s, z0 + h, 12) for s, h in ((1.36, .1), (1.38, .17), (1.2, .22), (1.26, .27), (1.06, .33))]); loft(fl, [R(r * s, z) for s, z in ((1, z0 + .31), (.99, 19.2), (.87, 23.46))]); capital(b, a, r * .88, False)
    def pier(b, a, r=.47, m=None, z0=16.54):
        """A giant square pier."""
        for s, h0, h1 in ((1.3, 0, .1), (1.22, .1, .2), (1.1, .2, .3)): F.block(m or st, (b - r * s, b + r * s, a - r * s, a + r * s), z0 + h0, z0 + h1)
        loft(m or st, [[at(b + x * q, a + y * q, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, z in ((r, z0 + .28), (r * .93, 23.46))]); capital(b, a, r * .93, True)
    def shell(W, u, z, d):
        """The shell in its ring, with a scroll to each side, in the arch over a window."""
        W.relief(st, Polygon(gon(u, z + .33, .37, 14)).difference(Polygon(gon(u, z + .33, .29, 14))), d + .09, d - .05)
        for t in (-60, -30, 0, 30, 60): q = math.radians(t - 90); W.relief(st, Polygon([(u + .03 * math.cos(q + 1.57), z + .5), (u + .27 * math.cos(q + .17), z + .5 + .36 * math.sin(q + .17) * .95), (u + .27 * math.cos(q - .17), z + .5 + .36 * math.sin(q - .17) * .95), (u + .03 * math.cos(q - 1.57), z + .5 - .01)]).buffer(0), d + .06, d - .05)
        for e in (-1, 1): W.relief(st, Polygon(gon(u + e * .55, z + .15, .13, 8)).difference(Polygon(gon(u + e * .55, z + .15, .06, 8))), d + .05, d - .05)
    def bay(W, u, half=1.3, low=True):
        """One arched bay between two giant columns: two windows with their own small order, a balustrade, the arch and its shell."""
        wall(W, wallc, u - half, u + half, 16.5, 22.87, ([([u], 16.6, 18.5, .78)] if low else [([u], 16.55, 18.6, .8)]) + [([u], 20.07, 21.97, .78)], 0, .5)
        W.relief(wallc, rect(u - half, 22.87, u + half, 24.5).difference(arch(u, 22, 22.86, .82, 11)), 0, -.5); W.box(st, u - .9, u + .9, 22.8, 23.8, -.55, -.38); shell(W, u, 22.9, -.38)
        light(W, u, .78, 16.6, 18.5, -.3); light(W, u, .78, 20.07, 21.97, -.3)
        for e in (-1, 1):
            a, b = sorted((u + e * .82, u + e * 1.24)); W.box(st, a, b, 16.5, 18.72, -.1, .1); W.box(st, a - .03, b + .03, 18.6, 18.72, -.1, .14); W.box(st, a, b, 20.07, 22.0, -.1, .1); W.box(cap_, a - .04, b + .04, 21.95, 22.24, -.1, .16); W.box(st, a - .03, b + .03, 20.0, 20.12, -.1, .15); W.box(st, a - .02, b + .02, 19.36, 20.0, -.1, .24)
        for z0, z1, o in ((18.72, 19.0, .12), (19.14, 19.24, .32), (19.24, 19.36, .36), (19.9, 20.02, .27)): W.box(st, u - half, u + half, z0, z1, -.1, o)
        W.box(teeth, u - half, u + half, 19.0, 19.14, -.1, .17); balusters(W, u - .78, u + .78, 19.38, 19.9, .13)
        W.box(st, u - half, u + half, 22.24, 22.5, -.12, .12); W.box(teeth, u - half, u + half, 22.5, 22.62, -.1, .17); W.box(st, u - half, u + half, 22.62, 22.72, -.1, .28); W.box(st, u - half, u + half, 22.72, 22.86, -.1, .33)
        W.relief(st, rim(u, 22.87, .84, 1.1, 13), .09, -.1); W.relief(st, Polygon([(u - .11, 23.66), (u + .11, 23.66), (u + .19, 24.48), (u - .19, 24.48)]), .24, -.1)
    def bluestone(W, u0, u1, wins=(), d=0.0, e0=0, e1=0, hw=.57, sill=12.12, head=13.72, foot=10.4, doors=()):
        """The basement: rock-faced courses with channels between, under a fluted band and a string."""
        cut = [(u, hw, sill, head) for u in wins] + list(doors); W.box(blue, u0, u1, 14.27, 14.72, -.5, d - .03); W.box(flute, u0, u1, 14.34, 14.68, -.4, d)
        for lo, hi in zip(BL[1:] + (foot,), BL):
            if hi <= foot + .05: continue
            lo = max(lo, foot)
            o = .1 if hi < 11.8 else 0; x = u0 - o * e0
            for u, w, s, h in sorted(cut):
                if s < hi - .1 and h > lo + .1: W.box(rough, x, u - w, lo + (.035 if not o else 0), hi, -.5, d + o); x = u + w
            W.box(rough, x, u1 + o * e1, lo + (.035 if not o else 0), hi, -.5, d + o)
        x = u0
        for u, w, s, h in sorted(cut): W.box(dark, x, u - w - .02, foot, 14.3, -.55, d - .07); [W.box(dark, u - w - .02, u + w + .02, h, 14.3, -.55, d - .07)] if h < 14.25 else None; W.box(dark, u - w - .02, u + w + .02, foot, s, -.55, d - .07) if s > foot + .1 else None; x = u + w + .02
        W.box(dark, x, u1, foot, 14.3, -.55, d - .07)
        for u in wins: light(W, u, hw, sill, head, d - .32, False); W.box(blue, u - hw - .1, u + hw + .1, sill - .2, sill, -.4, d + .1); W.relief(blue, Polygon([(u - .16, head - .05), (u + .16, head - .05), (u + .27, 14.3), (u - .27, 14.3)]), d + .1, -.3)
        for pr in (band(14.68, 14.76, d + .1), band(14.76, 14.86, d + .22, d + .16)): run(W, blue, u0, u1, pr, e0, e1)
    def pedestal(W, u0, u1, posts, rails, d=0.0, e0=0, e1=0):
        """The stone band the giant order stands on: plain below, then balustrades between the columns' pedestals."""
        W.box(st, u0, u1, 14.82, 15.62, -.7, d); run(W, st, u0, u1, band(15.55, 15.66, d + .05), e0, e1); run(W, st, u0, u1, band(16.36, 16.54, d + .06, d + .12, -.7), e0, e1); W.box(st, u0, u1, 15.6, 16.4, -.75, d - .5)
        x = u0
        for a, b in sorted(rails): W.box(st, x, a, 15.62, 16.38, -.7, d); balusters(W, a, b, 15.64, 16.37, d - .18); x = b
        W.box(st, x, u1, 15.62, 16.38, -.7, d)
        for u in posts: W.box(st, u - .64, u + .64, 14.84, 16.38, -.3, d + .2); W.relief(st, rect(u - .44, 15.72, u + .44, 16.24).difference(rect(u - .36, 15.8, u + .36, 16.16)), d + .225, d); tier(W, st, u, ((.68, d + .25, 16.36), (.74, d + .31, 16.5), (.74, d + .31, 16.56)))
    def lamp(W, u, d):
        """A street lamp on a scrolled iron bracket."""
        W.box(iron, u - .2, u + .2, 15.0, 15.7, d - .1, d + .05); W.moved(u=u, d=d, turn=90).relief(iron, Polygon([(0, 15.05), (.3, 15.15), (.52, 15.45), (.52, 15.95), (.4, 15.95), (.38, 15.55), (.22, 15.38), (0, 15.4)]), .06, -.06)
        R = lambda q, z: [W.P(u + q * math.cos(x), z, d + .46 + q * math.sin(x)) for x in np.arange(8) * math.pi / 4]; loft(iron, [R(.1, 15.9), R(.16, 16.02), R(.13, 16.08)]); loft(lampg, [R(.13, 16.08), R(.22, 16.35), R(.2, 16.58)]); loft(iron, [R(.24, 16.56), R(.2, 16.66), R(.07, 16.8), R(.09, 16.86), R(.02, 17.0)])
    def grand(W, u, crown, doorway=False):
        """A pavilion's middle: a window between panelled piers, and over it one with twin colonnettes under a pediment and a crest."""
        wall(W, wallc, u - 3.0, u + 3.0, 16.5, 24.5, [([u], 16.7, 18.7, .78), ([u], 20.15, 22.25, .78)], 0, .5); light(W, u, .78, 16.7, 18.7, -.34); light(W, u, .78, 20.15, 22.25, -.34)
        for e in (-1, 1):
            a, b = sorted((u + e * .86, u + e * 1.5)); W.box(st, a, b, 16.5, 18.85, -.1, .16); W.relief(st, rect(a + .07, 16.75, b - .07, 18.55).difference(rect(a + .15, 16.83, b - .15, 18.47)), .2, .05); W.box(st, a - .04, b + .04, 16.5, 16.66, -.1, .22); W.box(st, a, b, 19.5, 20.18, -.1, .3)
            for x in (.98, 1.34): loft(st, [[W.P(u + e * x + q * math.cos(t), z, .2 + q * math.sin(t)) for t in np.arange(8) * math.pi / 4] for q, z in ((.15, 20.18), (.11, 20.3), (.1, 22.0), (.16, 22.28))])
            tier(W, cap_, u + e * 1.16, ((.34, .32, 22.06), (.38, .37, 22.3)), -.1)
        for z0, z1, o, h in ((18.85, 19.1, .18, 3.0), (19.25, 19.36, .36, 3.0), (19.36, 19.5, .42, 3.0), (20.08, 20.2, .34, 1.55), (22.3, 22.62, .3, 1.55), (22.76, 22.95, .48, 1.75)): W.box(st, u - h, u + h, z0, z1, -.1, o)
        W.box(teeth, u - 3.0, u + 3.0, 19.1, 19.25, -.1, .22); W.box(teeth, u - 1.55, u + 1.55, 22.62, 22.76, -.1, .34); W.box(st, u - 3.0, u + 3.0, 22.62, 22.92, -.1, .14); balusters(W, u - .8, u + .8, 19.52, 20.08, .2)
        T = Polygon([(u - 1.78, 22.95), (u + 1.78, 22.95), (u, 23.96)]); W.relief(st, T, .3, -.1); W.relief(st, T.difference(Polygon([(u - 1.2, 23.06), (u + 1.2, 23.06), (u, 23.74)])), .48, .2); W.box(st, u - 1.5, u + 1.5, 23.0, 23.62, -.1, .12); W.box(st, u - 1.6, u + 1.6, 23.62, 23.74, -.1, .22)
        W.relief(st, Polygon([(u - .3, 23.9), (u - .36, 24.3), (u - .2, 24.45), (u - .12, 24.62), (u + .12, 24.62), (u + .2, 24.45), (u + .36, 24.3), (u + .3, 23.9), (u, 23.78)]), .34, -.05)
        for e in (-1, 1): W.relief(st, Polygon([(u + e * x, z) for x, z in ((.3, 23.74), (.34, 24.1), (.55, 24.22), (.72, 24.05), (.9, 24.0), (1.1, 23.9), (1.4, 23.86), (1.5, 23.74))]), .24, -.05); W.relief(cap_, Polygon(gon(u + e * .55, 24.0, .09, 7)), .27, .1)
    def dormer(W, u, d=0.0):
        """A round-headed window breaking the parapet under a half-round hood with scrolls."""
        W.relief(st, rect(u - 1.05, 26.6, u + 1.05, 27.95).union(arch(u, 27.9, 27.95, 1.0, 13)).difference(arch(u, 26, 27.55, .4, 9)), d + .1, d - .5); W.box(glass, u - .42, u + .42, 26.9, 28.0, d - .8, d - .3); W.relief(st, rim(u, 27.95, .88, 1.05, 13), d + .22, d - .55); W.relief(st, rim(u, 27.55, .42, .58, 9), d + .15, d); W.relief(st, Polygon([(u - .09, 27.9), (u + .09, 27.9), (u + .13, 28.86), (u - .13, 28.86)]), d + .2, d)
        for e in (-1, 1): W.relief(st, Polygon(gon(u + e * 1.2, 28.12, .2, 9)), d + .16, d - .3); W.relief(cap_, Polygon(gon(u + e * 1.2, 28.12, .09, 7)), d + .2, d)
    def parapet(W, u0, u1, ds, d=0.0):
        x = u0
        for u in sorted(ds): W.box(st, x, u - 1.0, 26.5, 27.86, d - .5, d); dormer(W, u, d); x = u + 1.0
        W.box(st, x, u1, 26.5, 27.86, d - .5, d); x = u0
        for u in sorted(ds) + [None]:
            e = u1 if u is None else u - 1.0
            if e > x + .1: W.box(st, x, e, 27.86, 28.02, d - .55, d + .1); W.box(st, x, e, 26.6, 26.85, d - .3, d + .06)
            if e > x + .8: W.relief(st, rect(x + .15, 27.0, e - .15, 27.72).difference(rect(x + .25, 27.1, e - .25, 27.62)), d + .05, d - .1)
            x = 0 if u is None else u + 1.0
    def attic(W, half, u, d=0.0):
        """A pavilion's attic front: an arched window between panels under a pediment."""
        wall(W, wallc, u - half, u + half, 26.5, 30.0, [([u], 27.0, 28.9, .36)], d, .5); W.relief(st, rect(u - .37, 28.5, u + .37, 28.91).difference(arch(u, 28, 28.55, .35, 9)), d, d - .5); W.box(glass, u - .42, u + .42, 27.0, 28.95, d - .8, d - .3); W.relief(st, rim(u, 28.55, .37, .62, 9), d + .1, d - .05); W.relief(st, Polygon([(u - .09, 28.85), (u + .09, 28.85), (u + .14, 29.6), (u - .14, 29.6)]), d + .22, d)
        for e in (-1, 1):
            a, b = sorted((u + e * .5, u + e * 1.5)); W.box(st, a, b, 26.9, 28.4, d - .1, d + .1); W.box(st, a, b, 28.4, 28.52, d - .1, d + .17); W.box(st, *sorted((u + e * half, u + e * (half - .75))), 26.6, 29.95, d - .1, d + .12); W.box(st, *sorted((u + e * .95, u + e * 1.35)), 28.5, 30.0, d - .1, d + .1)
        T = Polygon([(u - 1.75, 30.3), (u + 1.75, 30.3), (u, 31.32)]); W.relief(st, T, d + .12, d - .3); W.relief(st, T.difference(Polygon([(u - 1.15, 30.4), (u + 1.15, 30.4), (u, 31.08)])), d + .42, d)

    # ---- the plain bodies
    F.block(wallc, (-20.9, 31.6, -18.9, 33.1), 10.4, 26.4); F.block(wallc, (-22.55, -17.2, -20.1, -14.6), 10.4, 26.4); F.block(wallc, (-22.5, -20.5, 26.0, 33.1), 10.4, 26.4); F.block(wallc, (14.6, 20.2, -20.2, -18.5), 10.4, 26.4)
    # the entablature: each of the plan's rectangles as a frieze, and the mouldings round them
    for r in ((-22.45, 31.9, -20.35, 33.4), (-23.5, -16.75, -21.05, -13.95), (13.85, 20.85, -21.05, -20.0), (-23.5, -20.0, 25.25, 33.4)): F.block(st, r, 24.46, 26.2)
    F.block(st, (-30.55, -22.2, -.95, 13.1), 25.0, 26.1)
    for plan, skip, k in ((PLAN, (), 0), (PORCH, (1,), -.2)):                                                                        # k: the portico's cornice is the lower
        for pr in (band(24.46, 24.66, .03), band(24.66, 24.86, .07), band(24.86, 25.02, .1, .2), band(25.5, 25.62, .05, .1)): belt(st, plan, pr, skip)
        belt(teeth, plan, band(25.62, 25.8, .2), skip); belt(st, plan, band(25.8, 25.9, .26), skip); belt(st, plan, band(26.14 + k, 26.34 + k, .78), skip); belt(st, plan, band(26.34 + k, 26.6 + k, .8, .98), skip)
        for i, (x0, y0) in enumerate(plan):                                                                                          # the brackets under the cornice
            x1, y1 = plan[(i + 1) % len(plan)]; ln = math.hypot(x1 - x0, y1 - y0); n = round(ln / .72)
            if i in skip or (plan is PLAN and i in (7, 8)) or n < 1: continue
            dx, dy = (x1 - x0) / ln, (y1 - y0) / ln; nx, ny = dy, -dx
            for j in range(n): t = (j + .5) * ln / n; c = (x0 + dx * t, y0 + dy * t); loft(cap_, [[at(c[0] + dx * s * .12 + nx * o, c[1] + dy * s * .12 + ny * o, z) for s, o in ((-1, -.1), (1, -.1), (1, e), (-1, e))] for e, z in ((.3, 25.84), (.68, 26.03 + k * .7), (.7, 26.15 + k))])

    # ---- Swanston Street
    W, B = F.wall(-21.75, 0, 'W'), F.wall(-22.3, 0, 'W'); G = F.wall(-22.42, 0, 'W'); PW, PB, PG = F.wall(-23.3, 0, 'W'), F.wall(-23.85, 0, 'W'), F.wall(-23.5, 0, 'W')          # u is -a
    for a in ARCHED_W: bay(W, -a)
    for a in COLS_W: column(-22.02, a); W.box(wallc, -a - .5, -a + .5, 16.5, 24.5, -.5, .02)
    wall(W, wallc, -14.3, .6, 16.5, 24.5, [([-MID, -MID - 4.65, -MID + 4.65], 18.95, 23.0, .85)])                                     # behind the portico, the loggia's doors
    for u in (-MID - 4.65, -MID, -MID + 4.65): light(W, u, .85, 18.95, 21.9, -.3); W.box(st, u - .85, u + .85, 21.9, 22.2, -.45, -.1); W.box(glass, u - .85, u + .85, 22.2, 23.0, -.7, -.3); W.relief(st, rim(u, 23.0, .87, 1.12, 11), .08, -.05)
    for u0, u1, cols, win in ((-25.3, -13.1, COLS_W[4:], ARCHED_W[3:]), (.9, 14.0, COLS_W[:4], ARCHED_W[:3])):
        bluestone(B, u0, u1, [-a for a in win]); pedestal(G, u0, u1, [-a for a in cols], [(-a - .72, -a + .72) for a in win])
        for a in cols[1:3] if u0 > 0 else cols[:2]: lamp(G, -a, .2)
        parapet(F.wall(-21.95, 0, 'W'), u0 - .2, u1 + .3, [-a for a in win])
    # the north pavilion, with its great door, and the tower's pavilion on both streets
    u = -29.25; grand(PW, u, 24.9); wall(PW, wallc, -33.4, u - 2.9, 16.5, 24.5, []); wall(PW, wallc, u + 2.9, -25.25, 16.5, 24.5, [])
    for a in (32.3, 26.1): pier(-23.06, a)
    bluestone(PB, -33.5, -25.15, (), 0, 1, 1, doors=((u, 1.4, 10.4, 14.35),)); wall(PG, st, -33.4, -25.25, 14.82, 16.4, [([u], 14.85, 16.39, 1.9)], .1, .6); PG.relief(st, rect(u - 1.91, 14.84, u + 1.91, 16.41).difference(segment(u, 14, 14.95, 16.1, 1.6, 13)), .1, -.5); PG.box(wallc, u - 1.8, u + 1.8, 14.82, 16.4, -.6, -.3); PG.relief(st, segment(u, 14.86, 14.98, 16.34, 1.88, 13).difference(segment(u, 14, 14.95, 16.1, 1.6, 13)), .2, 0)
    run(PG, st, -33.4, -25.25, band(16.36, 16.54, .12, .2, -.7), 1, 1); PB.box(door, u - 1.4, u + 1.4, 10.4, 14.35, -.7, -.4)
    for i in range(4):
        for z0, z1 in ((10.8, 11.5), (11.65, 12.9), (13.05, 13.3), (13.45, 14.2)): x = u - 1.4 + .7 * i; PB.box(frame, x + .08, x + .62, z0, z1, -.45, -.34)
    PG.box(st, -32.94, -31.66, 14.84, 16.38, 0, .28); PG.box(st, -26.74, -25.46, 14.84, 16.38, 0, .28); lamp(PG, -32.3, .28); lamp(PG, -26.1, .28)
    for X, Y, Z, u, e in ((PW, PB, PG, 17.42, 1), (F.wall(0, -20.85, 'S'), F.wall(0, -21.4, 'S'), F.wall(0, -21.05, 'S'), TB, -1)):
        u0, u1 = u - 3.4, u + 3.35; grand(X, u, 24.9); bluestone(Y, u0 - .15, u1 + .2, [u - 1.9, u, u + 1.9], 0, 1, 1, hw=.42); pedestal(Z, u0, u1, [u - 2.85, u + 2.85], [(u - .75, u + .75)], 0, 1, 1); lamp(Z, u - 2.85, .2); lamp(Z, u + 2.85, .2)
    for b, a in ((-23.06, -14.6), (-23.06, -20.6), (-17.3, -20.6)): pier(b, a)
    for X, u0, u1 in ((F.wall(0, -13.95, 'N'), 21.5, 23.45), (F.wall(0, 25.25, 'S'), -23.45, -21.5), (F.wall(-16.75, 0, 'E'), -21.0, -19.5)): X.box(wallc, u0, u1, 14.8, 24.5, -.5, -.05); X.box(blue, u0 - (.35 if X.N @ F.B < .5 else .3), u1, 10.4, 14.82, -.5, .1)
    F.wall(0, 33.4, 'N').box(wallc, -31.9, 23.35, 14.8, 24.5, -.5, -.03); F.wall(0, 33.4, 'N').box(blue, -31.9, 23.35, 10.4, 14.8, -.5, .1)

    # ---- the portico: its bluestone piers, the arches, the giant order, the loggia and the pediment
    Q, QS, QN = F.wall(-30.95, 0, 'W'), F.wall(0, -1.35, 'S'), F.wall(0, 13.5, 'N'); V = F.wall(-30.55, 0, 'W'); m = -MID                                  # Q: the front, u = -a
    for e in (-1, 1):                                                                                                               # the pair of piers beside the middle arch, each with a niche under a pediment
        u = m + e * 2.46; a, b = u - 1.38, u + 1.38; bluestone(Q, a, b, (), 0, 1, 1, doors=((u, .36, 12.4, 13.9),)); Q.box(rough, u - .4, u + .4, 12.3, 14.0, -.6, -.3); F.block(dark, (-30.5, -28.9, -b, -a), 10.4, 14.8); F.block(blue, (-31.05, -28.85, -b - .1, -a + .1), 14.7, 14.84)
        T = Polygon([(u - .95, 14.82), (u + .95, 14.82), (u, 15.34)]); Q.relief(blue, T, .2, -.3); Q.relief(blue, T.difference(Polygon([(u - .6, 14.9), (u + .6, 14.9), (u, 15.2)])), .34, .1)
        F.block(pale, (-30.85, -28.95, -b + .06, -a - .06), 14.82, 16.3); F.block(st, (-30.97, -28.9, -b - .04, -a + .04), 16.28, 16.54)
        for x in (-.62, .62):                                                                                                          # the swag between its rings, with ribbons and two drops
            V.relief(carve, Polygon(gon(u + x, 15.9, .09, 9)).difference(Polygon(gon(u + x, 15.9, .04, 9))), .36, .25)
            for i, r in enumerate((.05, .065, .06, .075, .05)): V.relief(carve, Polygon(gon(u + x, 15.74 - i * .13, r, 7)), .36, .25)
            s = 1 if x > 0 else -1; V.relief(carve, Polygon([(u + x + s * q, z) for q, z in ((.08, 15.93), (.34, 15.95), (.44, 15.88), (.36, 15.72), (.42, 15.58), (.34, 15.56), (.28, 15.72), (.34, 15.86), (.08, 15.87))]), .34, .25); V.relief(carve, Polygon([(u + x - s * q, z) for q, z in ((.08, 15.93), (.3, 15.9), (.42, 15.84), (.46, 15.74), (.34, 15.78), (.08, 15.87))]), .34, .25)
        V.relief(carve, Polygon([(u - .55, 15.8), (u - .36, 15.64), (u, 15.6), (u + .36, 15.64), (u + .55, 15.8), (u + .44, 15.55), (u + .22, 15.41), (u, 15.37), (u - .22, 15.41), (u - .44, 15.55)]), .38, .25)
        pier(-30.08, -(m + e * 3.1), m=pale); column(-30.08, -(m + e * 1.84)); o = m + e * 6.6; F.block(dark, (-30.5, -29.2, -o - 1.05, -o + 1.05), 10.4, 14.8)                                  # the corner piers
        a, b = o - 1.12, o + 1.12; bluestone(Q, a, b, (), 0, 1, 1); side = QN if e < 0 else QS; c = -1 if e < 0 else 1
        for bb in (-29.9, -26.2): w = (bb - 1.05, bb + 1.05) if bb < -28 else (bb - .85, bb + .85); r = sorted((side.N @ F.A * 0 + (c * x if c > 0 else -x) for x in w)); bluestone(side, r[0], r[1], (), 0, 1, 1); F.block(dark, (w[0] + .12, w[1] - .12, 11.3 if e < 0 else -1.3, 13.4 if e < 0 else .8), 10.4, 14.8); F.block(pale, (w[0] + .1, w[1] - .1, 11.55 if e < 0 else -1.05, 13.2 if e < 0 else .6), 14.82, 16.3); F.block(st, (w[0], w[1], 11.45 if e < 0 else -1.15, 13.3 if e < 0 else .7), 16.28, 16.54)
        y = 12.62 if e < 0 else -.48; pier(-30.08, y, m=pale); pier(-26.2, y, m=pale); W.box(pale, -y - .47, -y + .47, 14.8, 24.5, -.1, 1.2)
        lamp(Q, o, -.1); S_ = side.moved(d=-.35); lamp(S_, (-29.9 if c > 0 else 29.9), .25); lamp(S_, (-26.2 if c > 0 else 26.2), .25)
        # the side's two arches, with their lintels and balconies
        for bb, hw in ((-28.15, .98), (-24.35, .98)):
            u_ = bb if c > 0 else -bb; X = F.wall(0, y + (.3 if e < 0 else -.3), 'N' if e < 0 else 'S'); X.relief(pale, rect(u_ - 1.5, 16.5, u_ + 1.5, 18.9).difference(arch(u_, 15, 16.5, hw, 13)), 0, -.6); X.box(st, u_ - 1.2, u_ + 1.2, 15.65, 15.98, -.5, .05); X.relief(bronze, arch(u_, 15.98, 16.5, hw, 13).difference(arch(u_, 15.9, 16.5, hw - .08, 13)), -.2, -.3)
            for t in range(1, 8): q = math.pi * t / 8; X.relief(bronze, LineString([(u_ + .25 * math.cos(q), 16.1 + .25 * math.sin(q)), (u_ + (hw - .04) * math.cos(q), 16.45 + (hw - .04) * math.sin(q))]).buffer(.022, cap_style='flat'), -.22, -.28)
            balcony = X; 
            for z0, z1, o_ in ((18.72, 18.84, .5), (18.84, 19.02, .66), (19.62, 19.76, .6)): X.box(st, u_ - 1.25, u_ + 1.25, z0, z1, -.3, o_)
            balusters(X, u_ - 1.0, u_ + 1.0, 19.02, 19.62, .5)
            for s in (-1, 1): X.box(st, *sorted((u_ + s * 1.02, u_ + s * 1.24)), 19.02, 19.62, .34, .6); X.moved(u=u_ + s * .95, turn=90).relief(st, Polygon([(0, 18.1), (.12, 18.15), (.2, 18.4), (.48, 18.55), (.48, 18.74), (0, 18.74)]), .12, -.12)
    for e in (-1, 1): V.box(pale, *sorted((m + e * 1.3, m + e * 3.4)), 16.3, 18.9, -1.0, -.16); V.box(pale, *sorted((m + e * 5.9, m + e * 6.7)), 16.3, 18.9, -1.0, -.16)                  # the wall behind the giant order
    for u_, hw, sp in ((m, 1.14, 16.28), (m - 4.65, 1.0, 16.26), (m + 4.65, 1.0, 16.26)):                                                   # the front's three arches
        X = V.moved(d=-.15); X.relief(pale, rect(u_ - 1.45, sp, u_ + 1.45, 18.9).difference(arch(u_, 15, sp, hw, 15)), 0, -.9); X.relief(st, Polygon([(u_ - .12, sp + hw - .04), (u_ + .12, sp + hw - .04), (u_ + .19, 18.15), (u_ - .19, 18.15)]), .16, -.2)
        if u_ != m:
            X.box(st, u_ - 1.1, u_ + 1.1, 15.65, 15.98, -.7, .05); X.relief(bronze, arch(u_, 15.98, sp, hw, 13).difference(arch(u_, 15.9, sp, hw - .08, 13)), -.2, -.3)
            for t in range(1, 8): q = math.pi * t / 8; X.relief(bronze, LineString([(u_ + .25 * math.cos(q), 16.0 + .25 * math.sin(q)), (u_ + (hw - .04) * math.cos(q), sp - .05 + (hw - .04) * math.sin(q))]).buffer(.022, cap_style='flat'), -.22, -.28)
        for z0, z1, o_ in ((18.72, 18.84, .55), (18.84, 19.02, .72), (19.62, 19.76, .66)): X.box(st, u_ - 1.2, u_ + 1.2, z0, z1, -.3, o_)
        balusters(X, u_ - .95, u_ + .95, 19.02, 19.62, .56)
        for s in (-1, 1): X.box(st, *sorted((u_ + s * .97, u_ + s * 1.19)), 19.02, 19.62, .4, .66)
        for s in (-.9, 0, .9): X.moved(u=u_ + s, turn=90).relief(st, Polygon([(0, 18.05), (.12, 18.1), (.2, 18.38), (.52, 18.55), (.52, 18.74), (0, 18.74)]), .12, -.12)
    F.block(ceil, (-30.2, -21.9, -.7, 12.9), 18.6, 18.92); F.block(ceil, (-29.9, -22.1, -.5, 12.7), 24.9, 25.05)                                       # the loggia's floor and its ceiling, coffered
    for r in ((-30.53, -29.63, -.93, 13.08), (-30.5, -22.3, -.93, -.03), (-30.5, -22.3, 12.18, 13.08)): F.block(st, r, 24.46, 25.1)
    for a in (2.3, 9.85): F.block(ceil, (-29.7, -22.2, a - .18, a + .18), 24.62, 24.95)
    F.block(ceil, (-26.35, -26.05, -.1, 12.2), 24.62, 24.95)
    B2 = F.wall(-22.4, 0, 'W'); B2.box(blue, -13.3, 1.0, 10.4, 14.8, -.4, .02); B2.box(ceil, -13.3, 1.0, 14.8, 18.7, -.4, 0)                          # within: the doors under a wide arch
    B2.relief(st, rim(m, 15.2, 1.75, 2.15, 13), .12, -.05); B2.relief(glass, arch(m, 14.95, 15.2, 1.72, 13), .05, -.1); B2.box(bronze, m - 1.75, m + 1.75, 14.75, 14.95, -.1, .12)
    for i in range(4): x = m - 1.72 + .86 * i; B2.box(bronze, x, x + .86, 11.7, 14.75, -.1, .08); B2.box(glass, x + .1, x + .76, 12.5, 14.6, 0, .1)
    F.steps(blue, -30.3, -28.2, -.3, 12.4, 10.6, 11.7, 7, 'W', 10.2); F.block(blue, (-28.2, -22.2, -.6, 12.7), 10.2, 11.7)
    ap, lo = 29.78, 26.38; h = 7.98; roof = lambda o: [(MID - h - o * 0, lo), (MID, ap), (MID + h, lo)]                                         # the pediment, its roof running back to the front's parapet
    V.relief(wallc, Polygon([(m - 6.9, 26.3), (m + 6.9, 26.3), (m, 29.3)]), -.1, -.5)
    for o0, o1, k0, k1, mat in ((0, .2, .98, .98, st), (.2, .36, .78, .78, st), (.6, .78, .2, .2, teeth), (.78, .92, .1, .1, st)):
        V.relief(mat, Polygon([(m - h - .0, lo - o0 * 1.02), (m, ap - o0 * 1.04), (m + h, lo - o0 * 1.02), (m + h, lo - o1 * 1.02), (m, ap - o1 * 1.04), (m - h, lo - o1 * 1.02)]).intersection(rect(m - h, 26.38, m + h, 30)), k0, -.3)
    for s in (-1, 1):
        for i in range(10): t = (i + .6) / 10.4; x = m + s * (h - .7) * (1 - t); z = lo + (ap - lo) * (1 - abs(x - m) / h) - .4; V.relief(cap_, Polygon([(x - .12, z - .24 - s * -.045), (x + .12, z - .24 - s * .045), (x + .12, z - s * .045), (x - .12, z + s * .045)]), .7, 0)
    for e in (-1, 1): loft(lead, [[at(b, MID + e * y, z) for y, z in ((h, lo - .02), (h, lo + .06), (0, ap + .06), (0, ap - .05))] for b in (-31.45, -21.9)])
    F.extrude(wallc, rect(-22.6, MID - 6.8, -21.9, MID + 6.8), 26.5, 27.9)
    # the city's arms in the pediment, traced: crop pixels to metres about the shield's middle
    A = V.moved(u=m); q = lambda x, y: ((x - 943) / 335, 27.04 + (521 - y) / 270); pg = lambda pts: Polygon([q(*v) for v in pts]); flip = lambda pts: [(1886 - x, y) for x, y in pts]; ring = lambda x, y, r0, r1, n=10: Polygon([q(x + r1 * math.cos(t), y + r1 * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]).difference(Polygon([q(x + r0 * math.cos(t), y + r0 * math.sin(t)) for t in np.arange(n) * 2 * math.pi / n]))
    oval = [(943 + 98 * math.cos(t), 395 + 104 * math.sin(t)) for t in np.arange(18) * math.pi / 9]; A.relief(carve, Polygon([q(943 + 1.14 * (x - 943), 395 + 1.14 * (y - 395)) for x, y in oval]), .1, -.15); A.relief(cap_, pg(oval), .17, 0); A.relief(carve, pg([(930, 295), (956, 295), (956, 498), (930, 498)]), .21, .1); A.relief(carve, pg([(848, 384), (1038, 384), (1038, 402), (848, 402)]), .205, .1)
    for pts in ([(872, 335), (905, 322), (918, 338), (905, 356), (878, 360)], [(972, 330), (1015, 335), (1022, 350), (990, 352)], [(872, 425), (912, 418), (918, 440), (885, 450)], [(965, 436), (985, 418), (1012, 420), (1020, 440), (970, 446)]): A.relief(carve, pg(pts), .21, .12)   # fleece, bull, whale and ship, as lumps: no more can be seen
    A.relief(carve, pg([(888, 130), (900, 118), (928, 112), (936, 90), (944, 102), (952, 86), (960, 112), (958, 140), (972, 170), (975, 222), (895, 228), (905, 195), (925, 172), (922, 150), (900, 146)]), .22, -.1); A.relief(carve, pg([(780, 292), (850, 262), (880, 236), (940, 226), (1000, 236), (1030, 262), (1085, 285), (1040, 300), (990, 282), (943, 290), (895, 282), (840, 302)]), .2, -.1)
    for f in (lambda v: v, flip):
        A.relief(carve, pg(f([(370, 385), (440, 368), (520, 372), (590, 345), (650, 352), (690, 385), (720, 440), (700, 520), (600, 520), (560, 430), (480, 405), (400, 415)])), .07, -.15); A.relief(carve, pg(f([(108, 490), (200, 470), (230, 445), (262, 470), (300, 430), (380, 430), (470, 470), (560, 505), (700, 500), (840, 480), (850, 521), (108, 521)])), .06, -.15); A.relief(carve, pg(f([(730, 300), (790, 290), (850, 340), (840, 420), (800, 470), (740, 520), (700, 520), (760, 440), (720, 380)])), .1, -.15)
        for x, y, r in ((318, 475, 50), (560, 462, 62), (708, 338, 36), (778, 405, 36)): A.relief(carve, ring(*f([(x, y)])[0], r * .55, r), .14, 0); A.relief(cap_, Polygon([q(f([(x, y)])[0][0] + r * .3 * math.cos(t), y + r * .3 * math.sin(t)) for t in np.arange(7) * 2 * math.pi / 7]), .15, 0)

    # ---- Collins Street: a door and small windows between piers in the middle, two arched bays to each side, then the east pavilion
    C, CB, CG = F.wall(0, -19.75, 'S'), F.wall(0, -20.6, 'S'), F.wall(0, -20.5, 'S'); D = lambda o: (C0 - o, C0 + o)
    for o in (9.17, 12.62): [bay(C, u) for u in D(o)]
    for o in (7.45, 10.9, 14.35): [(column(u, -20.02), C.box(wallc, u - .5, u + .5, 16.5, 24.5, -.5, .02)) for u in D(o)]
    for o in (2.2, 3.5, 6.0):
        for u in D(o): pier(u, -20.02, .45)
    wall(C, wallc, C0 - 7.0, C0 + 7.0, 16.5, 24.5, [([C0], 16.5, 17.62, 1.05), ([C0], 20.07, 21.97, .78), ([C0 - 4.75, C0 + 4.75], 22.0, 22.01, .1)]); u = C0
    C.relief(st, rect(u - 1.06, 16.5, u + 1.06, 17.63).difference(arch(u, 15, 16.55, 1.03, 13)), 0, -.5); C.box(door, u - 1.05, u + 1.05, 14.9, 17.6, -.8, -.4); C.relief(st, rim(u, 16.55, 1.05, 1.35, 13), .1, -.05); light(C, u, .78, 20.07, 21.97, -.3); C.relief(st, rim(u, 22.9, .84, 1.1, 13), .09, -.1); shell(C, u, 22.92, 0); C.box(st, u - 1.5, u + 1.5, 22.3, 22.86, -.1, .26); C.box(st, u - 1.5, u + 1.5, 19.2, 20.0, -.1, .3); balusters(C, u - .78, u + .78, 19.4, 19.95, .2)
    for u in D(4.75):
        for z0, z1 in ((16.8, 18.5), (20.3, 21.9)): light(C, u, .45, z0, z1, .05, False); C.box(st, u - .62, u + .62, z1, z1 + .28, -.1, .22); C.box(st, u - .62, u + .62, z0 - .3, z0, -.1, .2); [C.box(st, *sorted((u + e * .46, u + e * .62)), z0, z1, -.1, .16) for e in (-1, 1)]
    run(C, st, C0 - 7.0, C0 + 7.0, band(19.14, 19.36, .2, .3)); u0, u1 = -16.75, 13.85
    bluestone(CB, u0, u1, [C0 + s * o for s in (-1, 1) for o in (9.17, 12.62)], 0, hw=.5, foot=11.0, sill=12.9, head=13.8); pedestal(CG, u0, u1, [C0 + s * o for s in (-1, 1) for o in (2.2, 3.5, 6.0, 7.45, 10.9)], [(C0 + s * o - .6, C0 + s * o + .6) for s in (-1, 1) for o in (4.75, 9.17, 12.62)] + [(C0 - .9, C0 + .9)])
    E, EB, EG = F.wall(0, -20.85, 'S'), F.wall(0, -21.4, 'S'), F.wall(0, -21.05, 'S'); u = 17.35; grand(E, u, 24.9); wall(E, wallc, 13.9, u - 2.9, 16.5, 24.5, []); wall(E, wallc, u + 2.9, 20.8, 16.5, 24.5, []); [pier(b, -20.6) for b in (14.5, 20.2)]
    bluestone(EB, 13.7, 21.0, [], 0, 1, 1, foot=11.5); pedestal(EG, 13.85, 20.85, [14.5, 20.2], [(u - .75, u + .75)], 0, 1, 1)
    for b in (22.95, 26.55): bay(C, b, 1.35)
    for b in (21.3, 24.75, 28.2): column(b, -20.02); C.box(wallc, b - .5, b + .5, 16.5, 24.5, -.5, .02)
    C.box(wallc, 28.0, 31.9, 14.8, 24.5, -.5, 0); [pier(b, -20.05) for b in (29.5, 31.35)]; bluestone(CB, 20.9, 31.9, [], 0, 0, 1, foot=12.0); pedestal(CG, 20.85, 31.9, [21.5, 24.75, 28.2], [(22.3, 23.6), (25.9, 27.2)], 0, 0, 1)
    T = F.wall(0, -19.9, 'S')                                                                                                          # the attic over Collins Street, its windows between paired strips
    for u0, u1, ws in ((-16.6, 13.9, [C0 - 9.17, C0 - 4.75, C0, C0 + 4.75, C0 + 9.17]), (20.8, 31.8, [22.95, 26.55])):
        wall(T, wallc, u0, u1, 26.5, 29.5, [(ws, 27.1, 28.85, .36)])
        for u in ws: T.relief(st, rect(u - .37, 28.4, u + .37, 28.86).difference(arch(u, 28, 28.5, .35, 9)), 0, -.5); T.box(glass, u - .42, u + .42, 27.1, 28.9, -.8, -.3); T.relief(st, rim(u, 28.5, .37, .6, 9), .09, -.05); [(T.box(st, *sorted((u + e * .55, u + e * 1.1)), 26.6, 28.5, -.1, .07), T.box(st, *sorted((u + e * 1.5, u + e * 2.0)), 26.6, 29.5, -.1, .1)) for e in (-1, 1)]
        run(T, st, u0, u1, band(29.3, 29.42, .1)); run(T, st, u0, u1, band(29.42, 29.66, .28, .36, -.5)); T.box(st, u0, u1, 30.16, 30.28, -.35, -.05); balusters(T, u0, u1, 29.66, 30.16, -.2, pitch=.4)
        for u in [x + e * 1.75 for x in ws for e in (-1, 1)]: T.box(st, u - .3, u + .3, 29.6, 30.34, -.42, .05)
    TE = F.wall(0, -20.75, 'S'); attic(TE, 3.3, 17.35); F.block(wallc, (14.1, 20.6, -20.3, -15.5), 26.4, 30.0)
    for o, z0, z1 in ((.12, 29.95, 30.08), (.36, 30.08, 30.3)): F.block(st, (14.05 - o, 20.65 + o, -20.75 - o, -15.4), z0, z1)

    # ---- the north pavilion's attic and its mansard, and the larger mansard behind the portico
    def crest(b0, b1, a0, a1, z, hgt=.95):
        """An iron cresting round a flat top."""
        for X, u0, u1 in ((F.wall(b0, 0, 'W'), -a1, -a0), (F.wall(b1, 0, 'E'), a0, a1), (F.wall(0, a0, 'S'), b0, b1), (F.wall(0, a1, 'N'), -b1, -b0)):
            X.box(iron, u0, u1, z + .08, z + .12, -.02, .02); X.box(iron, u0, u1, z + hgt * .62, z + hgt * .66, -.02, .02); n = max(2, round((u1 - u0) / .6))
            for i in range(n + 1): u = u0 + i * (u1 - u0) / n; X.relief(iron, Polygon([(u - .02, z), (u + .02, z), (u + .03, z + hgt * .7), (u + .07, z + hgt * .78), (u, z + hgt), (u - .07, z + hgt * .78), (u - .03, z + hgt * .7)]), .02, -.02)
            for i in range(n): u = u0 + (i + .5) * (u1 - u0) / n; X.relief(iron, Polygon(gon(u, z + .36, .2, 8)).difference(Polygon(gon(u, z + .36, .16, 8))), .015, -.015)
    def mansard(m, cb, ca, prof):
        for (hb, ha, z), (jb, ja, y) in zip(prof, prof[1:]): F.frustum(m, (cb - hb, cb + hb, ca - ha, ca + ha), (cb - jb, cb + jb, ca - ja, ca + ja), z, y)
    attic(F.wall(-22.95, 0, 'W'), 3.5, -29.25); F.block(wallc, (-22.5, -15.4, 25.85, 32.7), 26.4, 30.0)
    for o, z0, z1 in ((.12, 29.95, 30.08), (.36, 30.08, 30.3)): F.block(st, (-22.95 - o, -15.3 + o, 25.75 - o, 32.75 + o), z0, z1)
    NA = F.wall(-22.75, 0, 'W'); [NA.box(st, a, b, 30.3, 31.05, -.5, 0) for a, b in ((-32.7, -31.9), (-26.6, -25.8))]; [balusters(NA, a, b, 30.35, 30.9, -.25) for a, b in ((-31.9, -31.0), (-27.5, -26.6))]; [NA.box(st, a, b, 30.9, 31.05, -.4, -.1) for a, b in ((-31.9, -31.0), (-27.5, -26.6))]
    mansard(slate, -19.1, 29.25, [(3.3, 3.15, 30.25), (3.2, 3.05, 31.4), (2.95, 2.8, 32.3), (2.5, 2.35, 33.15), (1.9, 1.75, 33.9)]); crest(-21.0, -17.2, 27.5, 31.0, 33.9)
    for X, u in ((F.wall(-22.1, 0, 'W'), -29.25), (F.wall(0, 26.35, 'S'), -19.1)): X.relief(iron, Polygon(gon(u, 32.0, .34, 10)).difference(Polygon(gon(u, 32.0, .2, 10))), .1, -.5); X.relief(dark, Polygon(gon(u, 32.0, .21, 8)), .02, -.4)
    F.block(wallc, (-21.0, -11.6, -1.1, 12.9), 26.4, 30.1); F.block(st, (-21.3, -11.3, -1.4, 13.2), 30.05, 30.35)
    mansard(slate2, -16.4, 5.95, [(4.9, 7.15, 30.35), (4.6, 6.8, 32.0), (4.0, 6.0, 33.6), (3.2, 4.6, 34.9), (2.7, 3.4, 35.55)]); crest(-19.1, -13.7, 2.6, 9.3, 35.55)
    for a in (2.4, 5.95, 9.5): X = F.wall(-20.75, 0, 'W'); X.relief(iron, Polygon(gon(-a, 32.4, .36, 10)).difference(Polygon(gon(-a, 32.4, .22, 10))), .15, -.7); X.relief(dark, Polygon(gon(-a, 32.4, .23, 8)), .05, -.6)

    # ---- the roofs behind, and the main hall's long gable
    F.frustum(slate2, (-21.4, -2.0, -13.5, 25.6), (-16.9, -16.5, -12.0, 24.5), 26.4, 30.1); F.block(slate2, (-18.2, -14.8, 15.0, 24.6), 28.5, 31.35); F.block(lead, (-16.7, 31.5, -19.5, 33.0), 26.3, 28.6); F.block(wallc, (-10.5, -2.0, 14.5, 23.9), 28.5, 31.3)
    HW = p('#b9b1a0', DARK); F.block(HW, (-7.0, 31.8, -16.0, -12.5), 28.5, 33.0); F.block(HW, (-7.2, 32.0, -16.25, -12.3), 32.8, 33.1); F.block(HW, (-1.9, 31.9, -12.5, 33.3), 28.5, 34.3); S_ = F.wall(0, -16.0, 'S'); S_.box(iron, -7.0, 31.8, 33.95, 34.0, -.02, .02); [S_.box(iron, x - .02, x + .02, 33.1, 34.0, -.02, .02) for x in np.linspace(-7, 31.8, 18)]
    loft(HW, [[at(b, a, z) for b, z in ((-1.9, 34.25), (31.9, 34.25), (31.9, 34.45), (15.1, 40.15), (-1.9, 34.45))] for a in (-12.5, 20.7)]); loft(brown, [[at(b, a, z) for b, z in ((-2.3, 34.42), (-2.3, 34.58), (15.1, 40.42), (15.1, 40.2))] for a in (-12.7, 20.9)]); loft(brown, [[at(b, a, z) for b, z in ((32.3, 34.42), (15.1, 40.2), (15.1, 40.42), (32.3, 34.58))] for a in (-12.7, 20.9)])

    # ---- the clock tower
    sq = lambda m, h, z0, z1, c=0.0: F.plan(m, [(TB + x, TA + y) for x, y in ([(-h, -h), (h, -h), (h, h), (-h, h)] if not c else [(-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c)])], z0, z1)
    oct_ = lambda m, prof: loft(m, [[at(TB + x, TA + y, z) for x, y in [(-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c)]] for h, c, z in prof])
    sq(wallc, 1.9, 26.4, 44.0); sq(st, 2.7, 26.4, 29.9); sq(st, 3.3, 26.4, 26.9)
    for i in (-1, 1):
        for j in (-1, 1):
            for h, c, k, z0, z1 in ((2.84, .6, 1.7, 29.9, 35.4), (2.6, .6, 1.7, 36.3, 42.2)): F.plan(wallc, [(TB + i * x, TA + j * y) for x, y in ((k, k), (h, k), (h, h - c), (h - c, h), (k, h))][::i * j], z0, z1)
    for o, z0, z1 in ((3.5, 29.5, 29.62), (3.72, 29.62, 29.95)): sq(st, o, z0, z1)
    for s in 'SWNE':
        X = F.wall(TB, TA, s); K = X.moved(d=3.35)                                                                                       # the storey it stands on
        wall(K, wallc, -3.35, 3.35, 26.5, 29.5, [([0], 27.2, 28.9, .36)], 0, .7); K.relief(st, rect(-.37, 28.4, .37, 28.91).difference(arch(0, 28, 28.55, .35, 9)), 0, -.5); K.box(glass, -.42, .42, 27.2, 28.95, -.8, -.3); K.relief(st, rim(0, 28.55, .37, .6, 9), .09, -.05)
        for e in (-1, 1): K.box(st, *sorted((e * 2.55, e * 3.45)), 26.6, 29.55, -.1, .12); K.box(st, *sorted((e * .5, e * 1.5)), 26.8, 28.4, -.1, .1); K.box(st, *sorted((e * .5, e * 1.55)), 28.4, 28.52, -.1, .18)
        G_ = Polygon([(-1.75, 29.95), (1.75, 29.95), (0, 30.95)]); K.relief(st, G_, .1, -.5); K.relief(st, G_.difference(Polygon([(-1.15, 30.05), (1.15, 30.05), (0, 30.72)])), .36, 0); [K.box(st, *sorted((e * 2.5, e * 3.4)), 29.95, 30.3, -.9, .05) for e in (-1, 1)]
        Y = X.moved(d=2.9); wall(Y, wallc, -2.3, 2.3, 29.9, 35.4, [([0], 31.4, 34.1, .52)], -.1, .5); Y.relief(st, rect(-.53, 33.5, .53, 34.11).difference(arch(0, 33, 33.58, .5, 11)), -.1, -.5); Y.box(glass, -.52, .52, 31.4, 34.1, -.9, -.45); Y.box(frame, -.5, .5, 32.7, 32.78, -.5, -.4); Y.relief(st, rim(0, 33.58, .53, .84, 11), .02, -.15); Y.relief(st, Polygon([(-.1, 34.0), (.1, 34.0), (.16, 34.75), (-.16, 34.75)]), .14, -.1)   # the belfry
        Y.box(st, -.85, .85, 30.75, 30.95, -.2, .1); Y.box(st, -.85, .85, 31.36, 31.48, -.2, .1); balusters(Y, -.75, .75, 30.95, 31.36, -.02)
        for e in (-1, 1): Y.box(st, *sorted((e * 1.78, e * 2.3)), 30.0, 34.6, -.3, .06); Y.box(st, *sorted((e * 1.74, e * 2.34)), 30.0, 30.3, -.3, .12); tier(Y, cap_, e * 2.04, ((.28, .08, 34.55), (.3, .12, 34.8), (.38, .2, 35.1)), -.2); Y.box(st, *sorted((e * .6, e * 1.74)), 33.4, 33.58, -.2, .02); Y.relief(st, rect(*sorted((e * .95, e * 1.6))[:1], 31.6, sorted((e * .95, e * 1.6))[1], 33.1).difference(rect(sorted((e * 1.05, e * 1.5))[0], 31.7, sorted((e * 1.05, e * 1.5))[1], 33.0)), -.05, -.15)
        # the clock: its dial sunk in a moulded ring, the hours as strokes
        Z = X.moved(d=2.55); Z.relief(wallc, rect(-1.75, 37.3, 1.75, 42.1).difference(Polygon(gon(0, 39.5, 1.2, 20))), .05, -.4); Z.relief(dial, Polygon(gon(0, 39.5, 1.24, 20)), -.12, -.5); O = lambda a, b, n=20: Polygon(gon(0, 39.5, b, n)).difference(Polygon(gon(0, 39.5, a, n)))
        Z.relief(st, O(1.2, 1.48), .17, -.15); Z.relief(st, O(1.34, 1.48), .24, .05); Z.relief(ink, O(1.1, 1.15), -.09, -.2); Z.relief(ink, O(.66, .7), -.09, -.2)
        for i in range(12): t = math.radians(30 * i); c_, s_ = math.sin(t), math.cos(t); Z.relief(ink, Polygon([(r * c_ + w * s_, 39.5 + r * s_ - w * c_) for r, w in ((.74, -.045), (1.06, -.07), (1.06, .07), (.74, .045))]), -.08, -.2)
        for t, ln, w in ((305, .62, .055), (60, .98, .04)): t = math.radians(t); c_, s_ = math.sin(t), math.cos(t); Z.relief(ink, Polygon([(r * c_ + k * s_, 39.5 + r * s_ - k * c_) for r, k in ((-.18, -w), (ln * .8, -w), (ln, 0), (ln * .8, w), (-.18, w))]), -.04, -.2)
        Z.relief(st, Polygon([(-.13, 40.85), (.13, 40.85), (.2, 41.75), (-.2, 41.75)]), .28, 0); Z.box(st, -1.75, 1.75, 41.9, 42.12, -.2, .1); Z.box(st, -1.75, 1.75, 37.3, 37.72, -.2, .12)
        for e in (-1, 1):                                                                                                              # a column at each end of each face, its entablature round above it
            R = lambda r, z, n=10: [Z.P(e * 2.0 + r * math.cos(t), z, .12 + r * math.sin(t)) for t in (np.arange(n) + .5) * 2 * math.pi / n]
            loft(st, [R(.33, 36.7), R(.33, 37.5), R(.42, 37.6), R(.42, 37.74), R(.3, 37.86)]); loft(st, [R(.25, 37.84), R(.245, 39.2), R(.21, 41.5)]); loft(cap_, [R(.22, 41.48), R(.27, 41.7), R(.24, 41.76), R(.33, 42.05), R(.33, 42.12)]); loft(st, [R(.25, 42.1), R(.25, 42.62), R(.32, 42.68)]); loft(cap_, [R(.34, 42.68), R(.5, 42.84), R(.62, 42.94), R(.62, 43.1), R(.5, 43.16)])
            loft(st, [R(.2, 43.14), R(.25, 43.5), R(.16, 43.9), R(.3, 44.02), R(.3, 44.16), R(.1, 44.26)])
    for h, c, z0, z1 in ((3.0, .62, 35.1, 35.45), (3.08, .64, 35.45, 35.65), (3.3, .68, 35.95, 36.12), (2.75, .6, 36.3, 37.35), (2.72, .6, 42.1, 42.66), (3.02, .66, 42.9, 43.14), (2.62, .6, 43.1, 44.0), (2.74, .62, 44.0, 44.15)): sq(st, h, z0, z1, c)
    sq(teeth, 3.16, 35.63, 35.8, .66); oct_(st, [(3.18, .66, 35.8), (3.2, .66, 35.96)]); oct_(st, [(3.34, .7, 36.1), (3.46, .72, 36.32)]); sq(teeth, 2.82, 42.64, 42.8, .62); sq(st, 2.9, 42.78, 42.92, .64)
    oct_(scale, [(2.46, .55, 44.1), (2.45, .55, 44.7), (2.36, .53, 45.3), (2.18, .5, 45.9), (1.92, .46, 46.6), (1.6, .41, 47.3), (1.28, .36, 48.0), (1.08, .32, 48.6)])
    for s in 'SWNE': X = F.wall(TB, TA, s).moved(d=2.3); X.relief(st, rect(-.5, 44.1, .5, 44.9).union(arch(0, 44.8, 44.9, .5, 9)).difference(arch(0, 44, 44.85, .3, 9)), .15, -.5); X.relief(dark, arch(0, 44.1, 44.85, .32, 9), 0, -.4); X.relief(st, rim(0, 44.9, .46, .62, 9), .22, -.5)
    oct_(st, [(1.22, .36, 48.55), (1.26, .37, 48.72), (1.0, .3, 48.86)])
    oct_(dark, [(.5, .15, 48.8), (.5, .15, 50.2)]); [F.block(st, (TB + i * x - .11, TB + i * x + .11, TA + j * y - .11, TA + j * y + .11), 48.8, 50.2) for i in (-1, 1) for j in (-1, 1) for x, y in ((.72, .42), (.42, .72))]
    oct_(st, [(.84, .25, 50.1), (.86, .26, 50.3), (1.02, .3, 50.42), (1.04, .3, 50.6)]); oct_(scale, [(.84, .25, 50.58), (.8, .24, 50.9), (.64, .19, 51.3), (.38, .11, 51.68), (.16, .05, 51.88)])
    loft(iron, [[at(x, y, z) for x, y in gon(TB, TA, r, 8)] for r, z in ((.14, 51.84), (.25, 51.96), (.27, 52.08), (.2, 52.2), (.07, 52.3), (.06, 55.5), (.035, 58.7))]); F.ball(gold, TB, TA, 58.78, .09)
    return p.models('Melbourne Town Hall')
