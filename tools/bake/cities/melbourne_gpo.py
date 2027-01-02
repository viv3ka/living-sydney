"""The former General Post Office (A. E. Johnson, 1859-67; its third order and the tower raised 1887-90), on the corner of Bourke and
Elizabeth Streets: hand-built as painted pieces (cities/painted.py).

Three orders stand one on another along both streets, in pale freestone on a bluestone plinth: Tuscan columns with triglyphs over an open
arcade, Ionic over arched windows with shells in their heads, and Corinthian between windows under pediments pointed and curved by turns,
an attic above them. The columns go in pairs between the bays. On the corner a square tower carries the orders up with its own fluted columns,
then a belfry, a stage of paired windows, four clocks in blue and white behind balconies, a ribbed stone dome, a lantern and a second dome. A
pavilion of three columned bays between two narrow ones stands forward on Elizabeth Street, and one the tower's own width closes Bourke
Street; both have tall curved roofs of zinc with round lights and iron cresting. North of the pavilion the front keeps two storeys.

Sources
  City of Melbourne, 3D Point Cloud 2018 (CC BY 4.0): the walls' lines, how far each pavilion stands forward, the tower's stages (a shaft
    7.85 m square, cornices at 44 and 51.5 m AHD, the lantern 4.3 m across, the upper dome's rim at 65.4), the roofs and the new block behind.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structure 813516: the plan, 96 m by 37.
  Wikimedia Commons, for measurement only. The first photograph's camera was solved from the tower's surveyed stages, and each front flattened to scale.
    "Melbourne GPO 2020.jpg" (2020, CC BY-SA 4.0): both fronts and the tower, every level and the bays.
    "GPO (6077752538).jpg" (2011, CC BY-SA 2.0): a Bourke Street bay square enough to trace: arches, shells, pediments, consoles; the end pavilion.
    "GPO Clocktower (6077749154).jpg" and "(6077750162).jpg" (2011, CC BY-SA 2.0): the clocks, the domes, the lantern, the balconies' brackets.
    "Melbourne General Post Office building as seen from Myers.jpg" (2017, CC BY-SA 4.0): the tower's inner sides and the roofs from behind.
    "Melbourne GPO (11546609565).jpg" (2013, CC BY 2.0) and "Melbourne General Post Office-1.jpg" (2017, CC BY-SA 4.0): the Elizabeth Street pavilion.
    "GPO Melbourne.jpg" (2011, CC BY-SA 4.0): the arcade inside. "Melbourne GPO early evening.jpg" (2011, CC BY-SA 2.0): what is lit.
  Wikipedia and the Victorian Heritage Database, as quoted in search results: Johnson's design and its beginning in 1859, and the work of 1887. The
    years the building was finished, and the tower, are from general knowledge and not checked.

How sure. Measured to about 0.25 m: the plan, the tower's widths and its cornices. To about 0.3 m: the levels of the orders, and the bays' spacing (3.97 m on
Elizabeth Street, 4.03 on Bourke). Read from photographs: depths, columns' girths, the ornament. Estimated: the flagstaff's height. A guess: the walls to the
lanes, and the shops inside the arcade. The heads carved on the keystones of the tower's and pavilions' arches are blocked out only, since no
photograph shows whose they are. The stone's joints, the dentils, the flutes and the zinc's seams are the app's own paints (painted.ASHLAR and the four
after it): courses 0.47 m high, counted on the tower's shaft. They
run level round every corner, but the paint cannot make a corner stone long on one face and short on the next, as the real ones are. The roofs' cresting is crossed bars where the iron has rings. Left out: the red hangings, flags, lamps and signs, and the flutes of the smallest columns.

At night the arcades glow from within and the clocks are lit, as in the evening photograph; the rest stands in the dark with a few windows lit.
"""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from cities.painted import Paint, ASHLAR, DENTILS, SEAMED, FLUTED, LAMPLIT, LIT, DARK, GLASS
from cities.classical import Frame, gon
from cities.melbourne_manchester_unity import loft, octo, stroke, segment, lancet
from cities.sydney_landmarks import UP

AT = (144.96335, -37.813752); AXIS = 339.46           # +a up Elizabeth Street, whose front faces -b; Bourke Street's faces -a
WEST, SOUTH = -16.75, -28.9                            # the long fronts' wall planes; their columns stand .55 further
TB, TA, H = -13.65, -25.8, 3.92                        # the tower: its middle, and half its width from the street to the clocks
EB, EH = 15.15, 3.35                                    # the Bourke Street pavilion: its middle, half its width
PB, PA = -17.5, 17.0                                   # the Elizabeth Street pavilion: its plane, its middle
FLOOR, E1, E2, E3 = 10.1, 15.35, 22.95, 31.35          # the arcade's floor, and the foot of each entablature
T1, T2, T3 = 16.95, 24.9, 32.75                        # and the top of each


def arch(u, w0, spring, hw, n=9): t = np.linspace(0, math.pi, n); return Polygon([(u - hw, w0), (u + hw, w0)] + [(u + hw * math.cos(q), spring + hw * math.sin(q)) for q in t])
def rim(u, spring, r0, r1, n=9):
    """Half a ring."""
    t = np.linspace(0, math.pi, n); return Polygon([(u + r1 * math.cos(q), spring + r1 * math.sin(q)) for q in t] + [(u + r0 * math.cos(q), spring + r0 * math.sin(q)) for q in t[::-1]])


def former_gpo():
    F = Frame(*AT, AXIS); p = Paint(seen=1.3)
    st, up, sh, dk = p('#cfc6b7', ASHLAR), p('#c3b6a4', ASHLAR), p('#a39786', DARK), p('#8b7f70', DARK)           # the stone below and above, its shaded faces, the cornices' dark tops
    trim, rib, brown = p('#d2c9ba', DARK), p('#7c6959', DARK), p('#958270', DARK)
    blue, glass, green, zinc, seam, iron, warm = p('#837873', DARK), p('#343e46', GLASS), p('#a3b09a', DARK), p('#757e88', SEAMED), p('#8c949c', DARK), p('#33403d', DARK), p('#b9a98e', LAMPLIT)
    dial, ring, hand, render, roof, teal = p('#f4f0da', LIT), p('#2b3f86', DARK), p('#15181d', DARK), p('#c4bcae', DARK), p('#8b9095', DARK), p('#6e8f95', GLASS); shop = p('#2b3138', GLASS)
    teeth_, flute, fluteu, shaft, shaftu = p('#bcb1a1', DENTILS), p('#cfc6b7', FLUTED), p('#c3b6a4', FLUTED), p('#cfc6b7', DARK), p('#c3b6a4', DARK)
    at = lambda b, a, z: F.O + F.B * b + F.A * a + UP * z
    turned = lambda m, b, a, prof, n=12: loft(m, [[at(x, y, z) for x, y in gon(b, a, r, n)] for r, z in prof])
    square = lambda m, b, a, prof: loft(m, [[at(b + i * r, a + j * r, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in prof])

    # ---- the orders
    def column(W, u, d, r, z0, z1, kind, m=None, flutes=False):
        """A column on its base with a swelling shaft: 'T' Tuscan, 'I' Ionic, 'C' Corinthian."""
        body = (fluteu if m is up else flute) if flutes else (shaftu if m is up else shaft); m = body if not flutes else (shaftu if m is up else shaft); n = 12 if flutes else 10; cap = {'T': .34, 'I': .36, 'C': .58}[kind] * r / .28; h = z1 - z0; t = (np.arange(n) + .5) * 2 * math.pi / n
        R = lambda q, z: [W.P(u + q * math.cos(x), z, d + q * math.sin(x)) for x in t]
        W.box(m, u - r * 1.38, u + r * 1.38, z0, z0 + .12, d - r * 1.38, d + r * 1.38)
        loft(m, [R(r * 1.36, z0 + .12), R(r * 1.34, z0 + .22)] + [R(r * k, z0 + .32 + (h - cap - .32) * s) for s, k in ((0, 1), (.4, .985), (1, .85))]) if not flutes else [loft(m, [R(r * 1.36, z0 + .12), R(r * 1.34, z0 + .22), R(r * 1.02, z0 + .33)]), loft(body, [R(r * k, z0 + .32 + (h - cap - .32) * s) for s, k in ((0, 1), (.4, .985), (1, .85))])]
        W.box(m, u - r * 1.28, u + r * 1.28, z1 - .09, z1, d - r * 1.28, d + r * 1.28)
        if kind == 'T': loft(m, [R(r * .86, z1 - cap), R(r * .86, z1 - .2), R(r * 1.18, z1 - .09)]); return
        if kind == 'I':
            loft(m, [R(r * .88, z1 - cap), R(r * .9, z1 - .2), R(r * 1.1, z1 - .09)])
            for e in (-1, 1): W.relief(m, Polygon(gon(u + e * r * 1.12, z1 - .23, r * .46, 8)), d + r * 1.16, d - r * 1.16); W.relief(sh, Polygon(gon(u + e * r * 1.12, z1 - .23, r * .16, 6)), d + r * 1.24, d + r * 1.1)
            return
        leaf = lambda q, k, z: [W.P(u + q * (1 if (i % 2) == 0 else k) * math.cos(x), z, d + q * (1 if (i % 2) == 0 else k) * math.sin(x)) for i, x in enumerate(np.arange(10) * math.pi / 5)]
        loft(m, [leaf(r * .88, 1, z1 - cap), leaf(r * 1.14, .84, z1 - cap * .6), leaf(r * .97, .95, z1 - cap * .56), leaf(r * 1.36, .8, z1 - .08)])
    def pilaster(W, u, hw, z0, z1, d0, d1, kind='T', m=None):
        """A flat pier with a base and the order's cap."""
        m = m or st; W.box(m, u - hw, u + hw, z0, z1, d0, d1); W.box(m, u - hw - .05, u + hw + .05, z0, z0 + .3, d0, d1 + .05); c = {'T': .3, 'I': .34, 'C': .55}[kind]
        W.box(m, u - hw - .06, u + hw + .06, z1 - .1, z1, d0, d1 + .07); W.box(m, u - hw - .03, u + hw + .03, z1 - c, z1 - c + .06, d0, d1 + .04)
        if kind == 'I': [W.relief(m, Polygon(gon(u + e * hw, z1 - .22, .1, 8)), d1 + .08, d0) for e in (-1, 1)]
        if kind == 'C':
            k = max(2, round(hw * 2 / .2))
            for z, o in ((z1 - c + .06, .05), (z1 - c * .52, .08)):                                                                                                    # a row of leaves, one outline
                q = [(u - hw + (i + g) * 2 * hw / k, z + y) for i in range(k) for g, y in ((.04, .15), (.5, .23), (.96, .15))]; W.relief(m, Polygon([(u - hw + .02, z), (u + hw - .02, z)] + q[::-1]), d1 + o, d0)
    def entablature(W, u0, u1, k, d=0.0, e0=0, e1=0, back=-.6):
        """One floor's entablature from u0 to u1 with its frieze d out: k 1 has triglyphs and dentils, 2 dentils and modillions, 3 modillions alone.
        e0, e1: 1 where the end is a corner that the mouldings turn, so each runs on by its own projection and meets the next side's."""
        z = (E1, E2, E3)[k - 1]; m = up if k == 3 else st
        def band(mm, z0, z1, o): W.box(mm, u0 - (o if e0 else 0), u1 + (o if e1 else 0), z0, z1, back, d + o)
        def teeth(z0, z1, o0, o1, w, pitch):
            n = max(1, round((u1 - u0) / pitch)); s = (u1 - u0) / n
            for i in range(n): x = u0 + (i + .5) * s; W.box(trim, x - w / 2, x + w / 2, z0, z1, d + o0 - .05, d + o1)
        if k == 1:
            band(m, z, z + .3, .0); band(m, z + .3, z + .36, .05); band(m, z + .36, z + .88, .0); band(m, z + .88, z + 1.0, .1); band(teeth_, z + 1.0, z + 1.12, .2); band(m, z + 1.12, z + 1.38, .5); band(dk, z + 1.38, z + 1.6, .6)
            n = max(1, round((u1 - u0) / 1.0)); s = (u1 - u0) / n
            for i in range(n):
                x = u0 + (i + .5) * s
                for j in (-1, 0, 1): W.box(trim, x + j * .13 - .045, x + j * .13 + .045, z + .36, z + .88, d - .05, d + .05)
        elif k == 2:
            band(m, z, z + .28, .0); band(m, z + .28, z + .36, .05); band(m, z + .36, z + .88, .0); band(m, z + .88, z + 1.02, .08); band(teeth_, z + 1.02, z + 1.16, .2); teeth(z + 1.16, z + 1.4, .12, .52, .2, .44); band(sh, z + 1.16, z + 1.42, .14); band(m, z + 1.42, z + 1.66, .62); band(dk, z + 1.66, z + 1.95, .74)
        else:
            band(m, z, z + .3, .0); band(m, z + .3, z + .7, -.04); band(m, z + .7, z + .82, .14); band(m, z + .82, z + 1.12, .42); band(dk, z + 1.12, z + 1.4, .56)
    def balusters(W, u0, u1, z0, z1, d, pitch=.29):
        """Turned balusters, each one solid of four sides, between a kerb and a rail."""
        n = max(1, round((u1 - u0) / pitch)); s = (u1 - u0) / n; h = z1 - z0; W.box(st, u0, u1, z0, z0 + .1, d - .11, d + .11); W.box(st, u0 - .03, u1 + .03, z1 - .13, z1, d - .15, d + .15)
        for i in range(n): x = u0 + (i + .5) * s; loft(trim, [[W.P(x + a * r, z, d + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((.05, z0 + .1), (.085, z0 + .1 + h * .28), (.04, z0 + h * .62), (.065, z1 - .13))])
    def pedestal(W, u, hw, z0, z1, d, m=None, back=-.5):
        m = m or st; W.box(m, u - hw, u + hw, z0, z1 - .14, back, d); W.box(m, u - hw - .06, u + hw + .06, z0, z0 + .16, back, d + .06); W.box(m, u - hw - .07, u + hw + .07, z1 - .14, z1, back, d + .07)
        k = max(1, round(hw / .4))
        for i in range(k): x = u - hw + (i + .5) * 2 * hw / k; q = hw / k - .1; W.relief(trim, rect(x - q, z0 + .28, x + q, z1 - .26).difference(rect(x - q + .07, z0 + .35, x + q - .07, z1 - .33)), d + .045, d - .02)
    def keystone(W, u, z0, z1, d, head=False):
        W.relief(trim, Polygon([(u - .12, z0), (u + .12, z0), (u + .17, z1), (u - .17, z1)]), d, -.2)
        if head: P = lambda r, y, o: [W.P(u + r * math.cos(t), y, d + o + r * .7 * math.sin(t)) for t in np.arange(8) * math.pi / 4]; h = z1 - z0; loft(trim, [P(.05, z0 - .02, -.02), P(.12, z0 + h * .25, 0), P(.15, z0 + h * .55, .01), P(.13, z0 + h * .8, 0), P(.05, z0 + h * .92, -.02)])
    def urn(b, a, z, h=1.5, m=None):
        """The parapets' finial: a square foot with a curl each side, a bulb, a neck and a point."""
        m = m or sh; square(m, b, a, [(.2 * h / 1.5, z), (.17 * h / 1.5, z + .2 * h), (.24 * h / 1.5, z + .24 * h), (.1 * h / 1.5, z + .36 * h)]); turned(m, b, a, [(.1 * h / 1.5, z + .34 * h), (.19 * h / 1.5, z + .48 * h), (.17 * h / 1.5, z + .58 * h), (.07 * h / 1.5, z + .72 * h), (.1 * h / 1.5, z + .78 * h), (.03 * h / 1.5, z + h)], 6)
    def shell(W, u, spring, hw, d):
        """The fan in a first-floor window's head: nine ribs from a boss, scalloped at the rim."""
        W.relief(green, Polygon([(u - hw, spring)] + [(u + hw * math.cos(t), spring + hw * math.sin(t)) for t in np.linspace(0, math.pi, 9)]), d, d - .2); W.relief(trim, Polygon(gon(u, spring + .03, hw * .2, 8)).intersection(rect(u - 1, spring, u + 1, spring + 1)), d + .1, d - .05)
        for i in range(9): t = math.pi * (i + .5) / 9; c, s = math.cos(t), math.sin(t); W.relief(trim, Polygon([(u + hw * .22 * c - .012 * s, spring + hw * .22 * s + .012 * c), (u + hw * .78 * c - .05 * s, spring + hw * .78 * s + .05 * c), (u + hw * .92 * c, spring + hw * .92 * s), (u + hw * .78 * c + .05 * s, spring + hw * .78 * s - .05 * c), (u + hw * .22 * c + .012 * s, spring + hw * .22 * s - .012 * c)]), d + .06, d - .05)
    def sash(W, u, hw, z0, z1, d, bars=True):
        """A double-hung window: glass that runs on behind its frame, the stiles and the meeting rail."""
        W.box(glass, u - max(hw, .42), u + max(hw, .42), z0, z1, d - .4, d)
        for e in (-1, 1): W.box(green, u + e * hw - .05, u + e * hw + .05, z0, z1, d - .1, d + .06)
        W.box(green, u - hw, u + hw, (z0 + z1) / 2 - .04, (z0 + z1) / 2 + .04, d - .1, d + .07); W.box(green, u - hw, u + hw, z0, z0 + .09, d - .1, d + .07); W.box(green, u - hw, u + hw, z1 - .07, z1, d - .1, d + .065)
        if bars: W.box(green, u - .02, u + .02, z0, z1, d - .1, d + .05)
    def pediment(W, u, hw, z, curved, d, rise=.52, m=None):
        """A small pediment over a window: its bed, and a raking or a curved cornice round a sunk field."""
        m = m or up; W.box(m, u - hw, u + hw, z, z + .14, -.2, d)
        if curved: o, i = segment(u, z + .13, z + .14, z + .14 + rise * .9, hw, 9), segment(u, z + .13, z + .135, z + rise * .9 - .02, hw - .22, 9); W.relief(m, i, d - .2, -.2); W.relief(m, o.difference(i), d, -.2)
        else:
            W.relief(m, Polygon([(u - hw + .15, z + .14), (u + hw - .15, z + .14), (u, z + rise + .05)]), d - .2, -.2)
            for e in (-1, 1): W.relief(m, Polygon([(u + e * hw, z + .14), (u + e * (hw - .3), z + .14), (u, z + rise), (u, z + rise + .18), (u + e * hw, z + .25)]), d, -.2)

    # ---- one bay of each floor: the wall round its opening, in blocks
    def arcade(W, u, s, hw=1.0, deep=True, head=False, d=0.0, lintel=None, spring=13.8):
        """An open arch of the arcade between u - s and u + s, on moulded imposts."""
        t = -.75 + d
        for e in (-1, 1): a, b = sorted((u + e * hw, u + e * s)); W.box(st, a, b, FLOOR, spring, t, d); i0, i1 = sorted((u + e * (hw - .07), u + e * (hw + .42))); W.box(trim, i0, i1, spring - .28, spring, t - .05, d + .12); W.box(st, *sorted((u + e * hw, u + e * (hw + .36))), FLOOR, spring - .28, t, d + .06)
        W.relief(st, rect(u - s, spring, u + s, E1).difference(arch(u, spring - 1, spring, hw)), d, t); W.relief(trim, rim(u, spring, hw, hw + .3), d + .1, d - .1); keystone(W, u, spring + hw - .05, E1, d + .3, head)
    def first(W, u, s, d=0.0, balcony=.35, head=False, colonnettes=False):
        """The first floor's arched window with its shell, in pilasters under a moulded arch, behind a balustrade."""
        hw, spring = .62, 21.62; z0 = T1
        for e in (-1, 1): a, b = sorted((u + e * (hw + .02), u + e * s)); W.box(st, a, b, z0, spring, -.9 + d, d); W.box(st, *sorted((u + e * hw, u + e * (hw + .34))), T1 + 1.3, spring, -.9 + d, d + .1); W.box(trim, *sorted((u + e * (hw - .05), u + e * (hw + .4))), spring - .2, spring, d - .5, d + .17)
        W.relief(st, rect(u - s, spring, u + s, E2).difference(arch(u, spring - 1, spring, hw)), d, -.9 + d); W.relief(trim, rim(u, spring, hw, hw + .32), d + .12, d - .1); keystone(W, u, spring + hw - .02, E2, d + .28, head)
        W.box(st, u - hw, u + hw, z0, 18.35, -.9 + d, -.02 + d); sash(W, u, hw, 18.35, 21.3, d - .38); W.box(green, u - hw, u + hw, 21.3, spring, d - .8, d - .3); shell(W, u, spring, hw, d - .36)
        if colonnettes: [column(W, u + e * (hw + .3), d + .2, .15, 18.35, spring - .2, 'I') for e in (-1, 1)]
        if balcony: balusters(W, u - s + .62, u + s - .62, T1 + .1, T1 + 1.28, balcony + d)
    def second(W, u, s, curved, d=0.0):
        """The second floor's window under its pediment, and the attic's small one between consoles."""
        hw = .6
        for e in (-1, 1):
            a, b = sorted((u + e * (hw + .02), u + e * s)); W.box(up, a, b, T2, E3, -.9 + d, d); pilaster(W, u + e * (hw + .2), .15, T2 + .1, 27.85, d - .3, d + .16, 'I', up)
            C = W.moved(u=u + e * .78, turn=90); C.relief(up, Polygon([(d - .1, 29.95), (d + .1, 29.95), (d + .13, 30.3), (d + .1, 30.6), (d + .24, 30.95), (d + .3, 31.2), (d + .3, E3), (d - .1, E3)]), .13, -.13)                         # a console in profile
        W.box(up, u - hw, u + hw, T2, 25.3, -.9 + d, d - .02); sash(W, u, hw, 25.3, 27.8, d - .35, False); W.box(up, u - hw, u + hw, 27.8, 30.15, -.9 + d, d); W.box(up, u - hw - .4, u + hw + .4, 27.85, 28.15, -.3, d + .2)
        pediment(W, u, hw + .55, 28.15, curved, d + .42); sash(W, u, .45, 30.15, 31.02, d - .3, False); [W.box(up, *sorted((u + e * .45, u + e * (hw + .02))), 30.15, 31.02, -.9 + d, d) for e in (-1, 1)]
        W.box(up, u - hw, u + hw, 31.02, E3, -.9 + d, d); W.relief(up, rect(u - .58, 30.02, u + .58, 31.15).difference(rect(u - .45, 30.15, u + .45, 31.02)), d + .1, -.1)
    def pairs(W, us, kinds, flutes=False, d=.3, attic=True, r=.27, off=.34):
        """Two columns to each pier on every floor, the pedestals between them, and the broken entablature the top pair carries."""
        for u, es in us:
            lo, hi = u + min(es) * off - .42, u + max(es) * off + .42; c, hw = (lo + hi) / 2, (hi - lo) / 2
            W.box(st, lo, hi, FLOOR, FLOOR + .6, -.3, d + .42); pedestal(W, c, hw, T1, T1 + 1.33, d + .36)
            for e in es: column(W, u + e * off, d, r + .03, FLOOR + .6, E1, 'T', flutes=flutes); column(W, u + e * off, d, r, T1 + 1.33, E2, 'I', flutes=flutes)
            if not attic: continue
            W.box(up, lo, hi, T2, T2 + .4, -.3, d + .36)
            for e in es: column(W, u + e * off, d, r - .01, T2 + .4, 28.85, 'C', up)
            W.box(up, lo, hi, 28.85, 29.3, -.3, d + .3); W.box(up, lo - .06, hi + .06, 29.3, 29.45, -.3, d + .42); W.box(dk, lo - .1, hi + .1, 29.45, 29.68, -.3, d + .52); W.box(up, lo + .12, hi - .12, 29.9, 31.2, -.3, .1); W.relief(trim, rect(lo + .26, 30.05, hi - .26, 31.05).difference(rect(lo + .36, 30.15, hi - .36, 30.95)), .16, .0)

    # ---- the long fronts: seven bays up Elizabeth Street and five along Bourke Street
    WW, WS = F.wall(WEST, 0, 'W'), F.wall(0, SOUTH, 'S')                                  # u is -a on Elizabeth Street and b on Bourke Street
    def long(W, u0, u1, n):
        s = (u1 - u0) / n
        for i in range(n): c = u0 + (i + .5) * s; arcade(W, c, s / 2); first(W, c, s / 2); second(W, c, s / 2, i % 2 == 1)
        pairs(W, [(u0 + i * s, (1,) if i == 0 else (-1,) if i == n else (-1, 1)) for i in range(n + 1)], 'TIC')
        entablature(W, u0, u1, 1, .56); entablature(W, u0, u1, 2, .52); entablature(W, u0, u1, 3, .06); W.box(blue, u0, u1, 8.2, FLOOR - .02, -.6, .8)
        for i in range(n + 1):
            c = u0 + i * s; lo, hi = max(u0, c - .5), min(u1, c + .5); W.box(up, lo, hi, T3, T3 + 1.0, -.3, .32); W.box(dk, lo - (.06 if i else 0), hi + (.06 if i < n else 0), T3 + 1.0, T3 + 1.14, -.36, .4)
            if i < n: balusters(W, hi, c + s - .5, T3 + .04, T3 + 1.02, .05)
            if 0 < i: lucarne(W, c - s / 2, T3 + 1.45, -1.05, .27)
        # the strip of zinc behind the balustrade, its seams, and the cresting
        W.moved(u=u0, turn=90).relief(zinc, Polygon([(-3.2, T3 - .2), (-.55, T3 - .2), (-.62, T3 + .5), (-1.15, T3 + 1.9), (-1.35, T3 + 2.35), (-3.2, T3 + 2.35)]), 0, -(u1 - u0))
        W.box(seam, u0, u1, T3 + 2.3, T3 + 2.45, -1.7, -1.28); crest(W, u0, u1, T3 + 2.45, -1.5, s)
    def lucarne(W, u, z, d, r):
        """A round light in a zinc roof, in a deep moulded collar."""
        W.relief(iron, Polygon(gon(u, z, r, 12)).difference(Polygon(gon(u, z, r * .62, 12))), d + .32, d - .5); W.relief(glass, Polygon(gon(u, z, r * .62, 12)), d + .1, d - .5)
    def crest(W, u0, u1, z, d, post):
        """Iron cresting: a rail, a run of crossed bars that read as its rings do, and a knobbed post at every bay."""
        W.box(iron, u0, u1, z, z + .06, d - .03, d + .03); n = max(1, round((u1 - u0) / .42)); s = (u1 - u0) / n
        for i in range(n):
            x = u0 + (i + .5) * s
            for e in (-1, 1): W.relief(iron, Polygon([(x - e * s * .5, z + .04), (x - e * s * .5 + .07, z + .04), (x + e * s * .5, z + .42), (x + e * s * .5 - .07, z + .42)]), d + (.03 if e > 0 else -.0), d - (.0 if e > 0 else .03))
        k = max(1, round((u1 - u0) / post))
        for i in range(k + 1): x = u0 + (u1 - u0) * i / k; loft(iron, [[W.P(x + a * r, y, d + b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, y in ((.08, z), (.06, z + .45), (.13, z + .55), (.1, z + .68), (.02, z + .85))])
    u0, u1 = -6.55, -(TA + H) - .0
    long(WW, u0, u1, 7); long(WS, TB + H, EB - EH, 5)

    # ---- the corner blocks: the tower's foot, and the pavilion at the end of Bourke Street
    def block(W, half, sides):
        """A street face of the tower's foot or of the end pavilion, half its width either side of u = 0: a cluster of pilasters at each corner, a fluted
        column within it, an arch on each floor."""
        k = half / H; cu, pu = 2.5 * k, half - .34; d = .36; r = .33 * (.94 if k < 1 else 1)
        arcade(W, 0, cu - .05, 1.28 * (.86 if k < 1 else 1), head=True, spring=13.55); first(W, 0, cu - .05, balcony=.38, head=True, colonnettes=True)
        for e in (-1, 1):
            a, b = sorted((e * (cu - .05), e * half)); W.box(st, a, b, FLOOR, E2, -.9, 0); W.box(up, a, b, T2, E3, -.9, 0)
            for z0, z1, kind, m in ((FLOOR + .6, E1, 'T', st), (T1 + 1.33, E2, 'I', st), (26.95, E3, 'C', up)):
                column(W, e * cu, d, r, z0, z1, kind, m, True); pilaster(W, e * pu, .3, z0, z1, -.1, .2, kind, m); pilaster(W, e * (cu + .1), .36, z0, z1, -.1, .08, kind, m)
            x0, x1 = sorted((e * (cu - .46), e * (half + .1)))
            W.box(st, x0, x1, FLOOR, FLOOR + .6, -.4, d + .46); pedestal(W, e * cu, .46, T1, T1 + 1.33, d + .42); pedestal(W, e * pu, .36, T1, T1 + 1.33, .28); W.box(up, e * cu - .44, e * cu + .44, T2, T2 + .5, -.3, d + .44); pedestal(W, e * cu, .42, T2 + .5, 26.95, d + .4, up); pedestal(W, e * pu, .35, T2 + .2, 26.95, .26, up)
        # the second floor: a pedimented window in a tall arch, over a small square light
        q = cu - .05; hw = .55; R = 1.25 * (.9 if k < 1 else 1); sp = E3 - .28 - R
        for e in (-1, 1): a, b = sorted((e * R, e * q)); W.box(up, a, b, T2, sp, -.9, 0); W.box(up, *sorted((e * (hw + .02), e * (R + .02))), T2, sp, -.9, -.22); pilaster(W, e * (hw + .17), .14, 27.05, 29.25, -.3, -.06, 'C', up); W.box(trim, *sorted((e * (R - .04), e * (R + .3))), sp - .18, sp, -.4, .1)
        W.relief(up, rect(-q, sp, q, E3).difference(arch(0, sp - 1, sp, R)), 0, -.9); W.relief(up, arch(0, sp - .02, sp, R), -.22, -.9); W.relief(trim, rim(0, sp, R, R + .26), .1, -.1); keystone(W, 0, sp + R - .05, E3, .26)
        W.box(up, -hw, hw, T2, 25.25, -.9, -.22); sash(W, 0, .5, 25.25, 26.25, -.5, False); W.box(up, -hw, hw, 26.25, 27.05, -.9, -.22); W.box(trim, -R, R, 26.75, 27.0, -.4, .08); W.relief(trim, rect(-.72, 25.1, .72, 26.45).difference(rect(-.5, 25.25, .5, 26.25)), -.1, -.3)
        sash(W, 0, hw, 27.05, 29.2, -.5, False); W.box(up, -hw, hw, 29.2, sp, -.9, -.22); W.box(up, -hw - .34, hw + .34, 29.25, 29.5, -.3, -.02); pediment(W, 0, hw + .48, 29.5, False, .12, .56)
        W.box(blue, -half - .2, half + .2, 8.2, FLOOR - .02, -.6, .9)
        for kk in (1, 2, 3):
            entablature(W, -half, half, kk, .12, *sides)                                                                                                        # and broken forward over each column
            for e in (-1, 1): entablature(W, e * cu - .4, e * cu + .4, kk, d + .3, 1, 1, back=.0)
        for e in (-1, 1): a, b = sorted((e * (cu - .5), e * (cu + .5))); W.box(up, a, b, T3, T3 + 1.3, -.2, .78); W.box(dk, a - .08, b + .08, T3 + 1.3, T3 + 1.46, -.2, .86); W.box(up, *sorted((e * (half - .7), e * (half + .1))), T3, T3 + 1.2, -.6, .32)
        balusters(W, -cu + .5, cu - .5, T3 + .05, T3 + 1.2, .3)
        for e in (-1, 1): P = W.P(e * cu, 0, .42) - F.O; urn(float(P @ F.B), float(P @ F.A), T3 + 1.46)
    block(F.wall(TB - H, TA, 'W'), H, (0, 1)); block(F.wall(TB, TA - H, 'S'), H, (1, 0)); block(F.wall(EB, -29.75, 'S'), EH, (1, 1))
    for W, x0, x1 in ((F.wall(TB + H, TA, 'E'), -H, SOUTH - TA), (F.wall(TB, TA + H, 'N'), WEST - TB + .0, H)):                                                       # the short returns to the long fronts
        for z0, z1, m in ((FLOOR, E1, st), (T1, E2, st), (T2, E3, up)): W.box(m, *( (x0, x1) if W.N @ F.B > .5 else (TB - WEST, H)), z0, z1, -.9, 0)
        for k in (1, 2, 3): entablature(W, *((x0, x1 + .3) if W.N @ F.B > .5 else (TB - WEST - .3, H)), k, .12, *((1, 0) if W.N @ F.B > .5 else (0, 1)))
    for side, lo, hi in (('W', 0, 29.75 + SOUTH), ('E', -29.75 - SOUTH, 0)):
        W = F.wall(EB - EH if side == 'W' else EB + EH, -29.75, side); a, b = (-.85, 0) if side == 'W' else (0, 8.0)
        W.box(st, *((0, .85) if side == 'W' else (0, 1)), FLOOR, E2, -.9, 0) if side == 'W' else None

    # ---- the tower above the roofs
    sq = lambda m, h, z0, z1: F.block(m, (TB - h, TB + h, TA - h, TA + h), z0, z1)
    sq(st, H - .95, FLOOR + 5.2, 45.0); sq(up, H, T3 - .05, 34.15); sq(dk, H + .12, 34.15, 34.3)
    faces = [F.wall(TB, TA - H, 'S'), F.wall(TB - H, TA, 'W'), F.wall(TB, TA + H, 'N'), F.wall(TB + H, TA, 'E')]
    for W in faces:
        # the belfry: louvres in an arch between fluted columns under a pediment
        hw, sp = .98, 37.05
        for e in (-1, 1):
            W.box(st, *sorted((e * hw, e * H)), 34.15, sp, -.6, 0); pilaster(W, e * (H - .55), .42, 34.3, 38.3, -.1, .14, 'T'); column(W, e * 1.62, .26, .23, 34.75, 38.25, 'C', flutes=True); W.box(st, e * 1.62 - .36, e * 1.62 + .36, 34.15, 34.75, -.1, .6); pilaster(W, e * 2.28, .24, 34.75, 38.25, -.1, .12, 'C')
            W.relief(trim, rect(e * (H - .55) - .3, 34.8, e * (H - .55) + .3, 37.8).difference(rect(e * (H - .55) - .22, 34.88, e * (H - .55) + .22, 37.72)), .19, .1)
        W.relief(st, rect(-H, sp, H, 38.3).difference(arch(0, sp - 1, sp, hw)), 0, -.6); W.relief(trim, rim(0, sp, hw, hw + .26), .12, -.1); keystone(W, 0, sp + hw - .04, 38.3, .3); W.box(dk, -hw, hw, 34.15, 38.2, -.7, -.5)
        for i in range(12): z = 34.35 + i * .3; W.moved(w=z, d=-.28).relief(iron, rect(-hw, 0, hw, .07), .2, -.2)
        W.box(st, -H, H, 38.3, 38.75, -.6, .1); W.box(st, -2.65, 2.65, 38.25, 38.72, -.1, .5); W.box(dk, -2.8, 2.8, 38.72, 38.95, -.1, .66); W.box(dk, -H - .22, H + .22, 38.75, 38.95, -.6, .22)
        pediment(W, 0, 2.05, 38.95, False, .6, 1.0, st)
        # the stage of paired windows
        W.box(st, -H, H, 38.95, 40.55, -.6, 0); W.box(st, -1.75, 1.75, 40.0, 40.55, -.1, .1); W.box(trim, -1.85, 1.85, 40.5, 40.68, -.1, .28); W.relief(trim, Polygon(gon(0, 40.25, .17, 10)).difference(Polygon(gon(0, 40.25, .1, 10))), .15, 0)
        for e in (-1, 1): W.relief(trim, rect(e * .95 - .45, 40.1, e * .95 + .45, 40.4).difference(rect(e * .95 - .38, 40.16, e * .95 + .38, 40.34)), .15, 0)
        for a, b in ((-H, -1.28), (-.52, .52), (1.28, H)): W.box(st, a, b, 40.55, 43.75, -.6, 0)
        for e in (-1, 1):
            c = e * .9; W.relief(st, rect(c - .39, 42.25, c + .39, 43.75).difference(arch(c, 41, 42.3, .37)), 0, -.6); W.box(glass, c - .45, c + .45, 40.55, 42.7, -.9, -.45); W.box(green, c - .38, c + .38, 41.5, 41.57, -.5, -.38); W.relief(trim, rim(c, 42.3, .37, .58, 7), .1, -.05); keystone(W, c, 42.62, 43.1, .2)
            for g in (-1, 1): W.box(trim, c + g * .5 - .12, c + g * .5 + .12, 40.68, 42.3, -.1, .12)
            W.box(trim, c - .82, c + .82, 43.1, 43.3, -.1, .2); W.box(dk, c - .88, c + .88, 43.3, 43.42, -.1, .3)
            x = e * (H - .62); W.relief(trim, rect(x - .46, 39.1, x + .46, 42.85).difference(rect(x - .34, 39.25, x + .34, 42.7)), .09, -.05); W.box(trim, x - .5, x + .5, 42.85, 42.98, -.1, .14); W.box(teeth_, x - .46, x + .46, 42.98, 43.1, -.1, .12)
            W.box(trim, x - .54, x + .54, 43.1, 43.22, -.1, .2)
        # the clocks' balcony, on brackets
        W.box(st, -H - .1, H + .1, 43.75, 44.05, -.6, .1); W.box(st, -H, H, 44.05, 45.0, -.6, 0); W.box(dk, -H - .42, H + .42, 44.95, 45.15, -.6, .42); W.box(st, -H - .55, H + .55, 45.15, 45.35, -.6, .55); W.box(dk, -H - .66, H + .66, 45.35, 45.52, -.6, .66); W.box(st, -2.6, 2.6, 45.1, 45.52, .0, 1.02); W.box(dk, -2.72, 2.72, 45.52, 45.68, .0, 1.14)
        for u in (-2.2, 0, 2.2): W.moved(u=u, turn=90).relief(trim, Polygon([(-.05, 44.1), (.12, 44.12), (.24, 44.3), (.28, 44.55), (.46, 44.72), (.82, 44.86), (.92, 45.1), (-.05, 45.1)]), .2, -.2)
        n = 20
        for i in range(n): u = -H - .1 + (i + .5) * (2 * H + .2) / n; W.box(trim, u - .08, u + .08, 44.78, 44.96, -.1, .34)
        for u, hw in ((-2.25, .36), (0, .22), (2.25, .36)): pedestal(W, u, hw, 45.68, 46.95, .9, back=.45)
        balusters(W, -1.89, -.22, 45.7, 46.9, .72); balusters(W, .22, 1.89, 45.7, 46.9, .72)
        for e in (-1, 1): pedestal(W, e * (H - .42), .42, 45.5, 46.75, .2)
        # the clock
        for e in (-1, 1): [pilaster(W, e * u, .31, 46.75, 51.1, -.3, .12, 'I') for u in (2.4, H - .34)]; W.box(st, *sorted((e * 2.05, e * H)), 45.5, 51.15, -.6, 0)
        W.box(st, -2.06, 2.06, 45.5, 51.15, -.6, -.22); c, R = 49.05, 2.04                                                                                              # the dark disc is in halves, so that from far off it drops and leaves the wall
        [W.relief(hand, Polygon(gon(0, c, R, 32)).intersection(rect(*q)), .0, -.3) for q in ((-3, c, 3, c + 3), (-3, c - 3, 3, c))]; W.relief(ring, Polygon(gon(0, c, R * .9, 32)), .06, -.1); W.relief(dial, Polygon(gon(0, c, R * .68, 28)), .1, -.1)
        for i in range(48): t = (i + .5) * math.pi / 24; a, b = math.sin(t), math.cos(t); W.relief(dial, Polygon([(R * .915 * a - .055 * b, c + R * .915 * b + .055 * a), (R * .985 * a - .06 * b, c + R * .985 * b + .06 * a), (R * .985 * a + .06 * b, c + R * .985 * b - .06 * a), (R * .915 * a + .055 * b, c + R * .915 * b - .055 * a)]), .05, -.05)
        for i in range(12): t = i * math.pi / 6; W.relief(dial, Polygon(gon(R * .79 * math.sin(t), c + R * .79 * math.cos(t), R * .07, 8)), .11, .0)
        for e in (-1, 1):                                                                                                                                                # the dial's glazing bars, crossing on the slant
            for o in (-.68, 0, .68): h = math.sqrt((R * .67) ** 2 - o * o); q = math.sqrt(.5); W.relief(hand, stroke((q * (-h) - e * q * o * -1, c + e * q * (-h) + q * o), (q * h - e * q * o * -1, c + e * q * h + q * o), .045), .13, .05)
        for deg, ln, k in ((305, .46, .075), (60, .82, .05)):
            a, b = math.sin(math.radians(deg)), math.cos(math.radians(deg)); k *= R; L = ln * R; W.relief(hand, Polygon([(-k * .6 * b, c + k * .6 * a), (L * .7 * a - k * b, c + L * .7 * b + k * a), (L * a, c + L * b), (L * .7 * a + k * b, c + L * .7 * b - k * a), (k * .6 * b, c - k * .6 * a)]), .19, .12)
        W.relief(hand, Polygon(gon(0, c, .16, 10)), .23, .12)
        # its entablature
        W.box(st, -H, H, 51.15, 51.45, -.6, .08); W.box(st, -H, H, 51.45, 51.75, -.6, .04); W.box(st, -H - .2, H + .2, 51.75, 51.88, -.6, .2); n = 26
        for i in range(n): u = -H + (i + .5) * 2 * H / n; W.box(trim, u - .07, u + .07, 51.88, 52.04, -.1, .42)
        W.box(sh, -H - .2, H + .2, 51.86, 52.05, -.6, .22); W.box(st, -H - .52, H + .52, 52.05, 52.22, -.6, .52); W.box(dk, -H - .64, H + .64, 52.22, 52.42, -.6, .64)
        for e in (-1, 1): P = W.P(e * (H - 1.1), 0, .15) - F.O; urn(float(P @ F.B), float(P @ F.A), 52.42, 1.15, brown)
    for x in (-1, 1):
        for y in (-1, 1): urn(TB + x * (H + .15), TA + y * (H + .15), 52.42, 1.25, brown)
    sq(st, H - .5, 45.0, 52.3); sq(st, 1.4, 20.0, 60.0); sq(brown, .95, 30.0, 65.0)                                                                                   # the cores are what is left of the lantern and its dome from far off
    # the lower dome: square on plan, four curved sides with flat ribs, a small arched light in each
    prof = [(3.62, 52.42), (3.55, 52.9), (3.32, 53.4), (2.95, 53.85), (2.5, 54.2)]; square(brown, TB, TA, prof)
    for W0 in range(4):
        W = F.wall(TB, TA, 'SWNE'[W0])
        for t in (-.92, -.62, -.3, .3, .62, .92):                                                                                                                         # each rib follows the curve and closes in toward the top
            loft(rib, [[W.P(t * h + e * .13 * h / 3.6, z + k * .0, h + o) for e, o, k in ((-1, -.15, 0), (1, -.15, 0), (1, .07, 1), (-1, .07, 1))] for h, z in prof])
        W.relief(trim, arch(0, 52.45, 53.35, .46).union(rect(-.62, 52.42, .62, 52.7)).difference(arch(0, 52.72, 53.3, .24)), 3.66, 2.6); W.relief(glass, arch(0, 52.6, 53.3, .25), 3.4, 2.6); W.relief(trim, segment(0, 53.6, 53.74, 53.95, .52, 7), 3.74, 2.6)
    # the lantern: a pier and a column at each corner, a round drum between, an arched window to each side
    square(st, TB, TA, [(2.5, 54.1), (2.5, 54.25), (2.28, 54.32), (2.28, 54.95), (2.4, 55.0), (2.4, 55.12)]); square(st, TB, TA, [(1.5, 55.1), (1.5, 59.5)]); turned(st, TB, TA, [(1.72, 55.1), (1.72, 59.5)], 20)
    for W0 in range(4):
        W = F.wall(TB, TA, 'SWNE'[W0]); W.box(glass, -.5, .5, 55.45, 58.2, 1.2, 1.76); W.relief(glass, arch(0, 58.0, 58.2, .44), 1.76, 1.2)
        for e in (-1, 1): W.box(st, *sorted((e * .46, e * .74)), 55.12, 58.2, 1.3, 1.94); W.box(trim, *sorted((e * .44, e * .8)), 58.05, 58.2, 1.3, 2.0); column(W, e * 1.18, 1.94, .15, 55.12, 59.45, 'C')
        W.relief(st, rect(-.74, 58.2, .74, 59.4).difference(arch(0, 57, 58.2, .46)), 1.9, 1.3); W.relief(trim, rim(0, 58.2, .46, .68, 7), 1.97, 1.4); keystone(W, 0, 58.62, 59.4, 2.1); W.box(green, -.44, .44, 56.8, 56.88, 1.5, 1.82)
        W.relief(trim, Polygon(gon(0, 54.62, .2, 10)).difference(Polygon(gon(0, 54.62, .12, 10))), 2.34, 2.2)
        for e in (-1, 1): W.relief(trim, rect(e * 1.55 - .5, 54.45, e * 1.55 + .5, 54.8).difference(rect(e * 1.55 - .42, 54.52, e * 1.55 + .42, 54.73)), 2.34, 2.2)
    for x in (-1, 1):
        for y in (-1, 1):
            b, a = TB + x * 1.84, TA + y * 1.84; square(st, b, a, [(.27, 55.1), (.27, 59.45)]); square(trim, b, a, [(.3, 58.95), (.36, 59.4)]); F.block(st, (b - .46, b + .4, a - .46, a + .4) if x < 0 and y < 0 else (b - .46, b + .46, a - .46, a + .46), 59.45, 60.0); square(dk, b, a, [(.5, 60.0), (.7, 60.2), (.72, 60.4)]); urn(b, a, 60.4, 1.75, brown)
    turned(st, TB, TA, [(1.95, 59.45), (1.95, 59.95), (2.05, 60.0), (2.3, 60.2), (2.32, 60.38), (1.9, 60.42)], 24)
    # the upper dome, ribbed, with a round eye at the head of each panel, its gallery and the flagstaff
    up2 = [(1.86, 60.4), (1.85, 61.2), (1.72, 62.0), (1.5, 62.8), (1.22, 63.6), (1.02, 64.15)]; turned(brown, TB, TA, up2, 24)
    for i in range(12):
        t = i * math.pi / 6; W = F.wall(TB, TA, math.degrees(t)); loft(rib, [[W.P(e * .11 * r / 1.8, z, r + o) for e, o in ((-1, -.12), (1, -.12), (1, .05), (-1, .05))] for r, z in up2])
        W = F.wall(TB, TA, math.degrees(t) + 15); W.relief(hand, Polygon(gon(0, 63.62, .13, 8)), 1.3, 1.0)
        a, b = math.cos(t), math.sin(t); square(brown, TB + .9 * a, TA + .9 * b, [(.1, 64.4), (.1, 65.2)])
    turned(brown, TB, TA, [(1.02, 64.1), (1.16, 64.2), (1.16, 64.42), (.98, 64.46)], 24); turned(brown, TB, TA, [(.72, 64.4), (.72, 65.2)], 16); turned(brown, TB, TA, [(1.02, 65.16), (1.14, 65.25), (1.14, 65.45), (.3, 65.5)], 24)
    turned(p('#d9d6cc', DARK), TB, TA, [(.09, 65.4), (.05, 72.0), (.12, 72.05), (.12, 72.2), (.02, 72.3)], 8)

    # ---- the curved zinc roofs of the two pavilions
    def mansard(q, top, z0, z1, rows, posts):
        """A tall roof with swelling sides from the rectangle q at z0 in to `top` at z1: standing seams, round lights, and iron cresting about its flat."""
        ks = ((0, 0), (.06, .28), (.2, .55), (.48, .8), (1, 1)); R = [[q[i] + (top[i] - q[i]) * k for i in range(4)] + [z0 + (z1 - z0) * h] for k, h in ks]
        loft(zinc, [[at(b, a, r[4]) for b, a in ((r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3]))] for r in R]); F.block(seam, top, z1 - .05, z1 + .14, .1)
        for side in 'WSEN':
            i = {'W': 0, 'E': 1, 'S': 2, 'N': 3}[side]; lo, hi = (2, 3) if side in 'WE' else (0, 1); L0, L1 = q[hi] - q[lo], top[hi] - top[lo]
            W = F.wall((q[0] + q[1]) / 2 if side in 'NS' else R[3][i], (q[2] + q[3]) / 2 if side in 'WE' else R[3][i], side); m = rows[side in 'NS']
            for j in range(m): lucarne(W, (j + .5 - m / 2) * (L0 * .8) / m, z0 + (z1 - z0) * .74, -.1 + .35 * (1 if i < 9 else 0), .36)
            C = F.wall((top[0] + top[1]) / 2 if side in 'NS' else top[i], (top[2] + top[3]) / 2 if side in 'WE' else top[i], side); crest(C, -L1 / 2, L1 / 2, z1 + .14, -.05, posts)
    def dormer(W, u, z, d, hw=.5):
        """An arched stone dormer with a finial, standing against the zinc."""
        W.relief(st, rect(u - hw - .32, z, u + hw + .32, z + 1.75).difference(rect(u - hw + .08, z + .1, u + hw - .08, z + 1.74)), d, d - 1.2); W.relief(st, rim(u, z + 1.75, hw - .08, hw + .22), d, d - 1.2); W.relief(trim, rim(u, z + 1.75, hw + .2, hw + .4), d + .15, d - 1.0); W.relief(glass, arch(u, z + .1, z + 1.75, hw - .06), d - .3, d - 1.2)
        for e in (-1, 1): W.relief(st, Polygon([(u + e * (hw + .3), z), (u + e * (hw + .62), z), (u + e * (hw + .55), z + .3), (u + e * (hw + .36), z + .6), (u + e * (hw + .42), z + .95), (u + e * (hw + .3), z + 1.1)]), d - .1, d - .5)
        P = W.P(u, 0, d - .1) - F.O; urn(float(P @ F.B), float(P @ F.A), z + 1.75 + hw + .36, .7, st)

    # ---- the pavilion on Elizabeth Street
    WP = F.wall(PB, PA, 'W'); s = 4.0; L = 7.1
    for i in (-1, 0, 1):
        c = i * s; arcade(WP, c, s / 2); first(WP, c, s / 2); hw, sp = .66, 30.2
        for e in (-1, 1): W_ = WP.box(up, *sorted((c + e * (hw + .02), c + e * s / 2)), T2, sp, -.9, 0); WP.box(up, *sorted((c + e * hw, c + e * (hw + .3))), 27.2, sp, -.5, .1); WP.box(trim, *sorted((c + e * (hw - .04), c + e * (hw + .36))), sp - .16, sp, -.5, .15)
        WP.relief(up, rect(c - s / 2, sp, c + s / 2, E3).difference(arch(c, 29, sp, hw)), 0, -.9); WP.relief(trim, rim(c, sp, hw, hw + .28), .12, -.1); keystone(WP, c, sp + hw - .03, E3, .28)
        WP.box(up, c - hw, c + hw, T2, 27.2, -.9, -.05); WP.box(trim, c - 1.1, c + 1.1, 27.0, 27.2, -.2, .18); sash(WP, c, hw, 27.2, 30.2, -.45, False); WP.relief(glass, arch(c, 30.1, 30.2, hw), -.45, -.9); WP.box(glass, c - .5, c + .5, 25.5, 26.4, -.3, .0); WP.relief(trim, rect(c - .66, 25.35, c + .66, 26.55).difference(rect(c - .5, 25.5, c + .5, 26.4)), .08, -.1)
        WP.box(up, c - s / 2, c + s / 2, T3 + .02, 35.2, -.6, -.1); WP.box(glass, c - .45, c + .45, 33.95, 34.85, -.5, -.06); WP.relief(trim, rect(c - .62, 33.8, c + .62, 35.0).difference(rect(c - .45, 33.95, c + .45, 34.85)), .03, -.2)
        balusters(WP, c - s / 2 + .6, c + s / 2 - .6, T3 + .04, T3 + 1.05, .28)
    for c, es in ((-6.0, (-1, 1)), (-2, (-1, 1)), (2, (-1, 1)), (6.0, (-1, 1))):
        pairs(WP, [(c, es)], 'TIC', True, .34, False, .29, .36); pedestal(WP, c, .78, T2, 27.35, .7, up); WP.box(up, c - .8, c + .8, 27.3, 27.5, -.2, .78)
        for e in es: column(WP, c + e * .36, .34, .27, 27.5, E3, 'C', up, True)
        for e in (-1, 1): WP.moved(u=c + e * 1.0, turn=90).relief(up, Polygon([(.0, 25.0), (.95, 25.0), (1.06, 25.2), (1.0, 25.5), (.78, 25.62), (.62, 25.85), (.58, 26.3), (.42, 26.75), (.1, 27.0), (.0, 27.0)]), .17, -.17)                 # the scrolls that prop each pair's pedestal
        WP.box(up, c - .62, c + .62, T3, T3 + 1.08, -.3, .42); WP.box(dk, c - .7, c + .7, T3 + 1.08, T3 + 1.22, -.3, .5); pilaster(WP, c, .5, T3 + 1.2, 35.2, -.3, .06, 'T', up)
    for e in (-1, 1): WP.box(st, *sorted((e * 6.0, e * L)), FLOOR, E2, -.9, 0); WP.box(up, *sorted((e * 6.0, e * L)), T2, 35.2, -.9, 0)
    for k in (1, 2, 3): entablature(WP, -L, L, k, .62 if k < 3 else .58, 1, 1, back=-.9)
    WP.box(blue, -L - .1, L + .1, 8.2, FLOOR - .02, -.6, 1.0); WP.box(up, -L, L, 35.2, 35.5, -.9, .12); WP.box(dk, -L - .1, L + .1, 35.5, 35.68, -.9, .26)
    for a in (8.22, 25.72):                                                                                                                                     # its narrow side bays
        W = F.wall(WEST - .05, a, 'W'); h = 1.68
        W.box(st, -h, h, FLOOR, E1, -.9, 0); W.relief(trim, rect(-.62, FLOOR + .5, .62, 13.3).difference(rect(-.44, FLOOR + .68, .44, 13.12)), .1, -.05); W.box(trim, -.8, .8, 13.45, 13.65, -.1, .22); W.relief(trim, rect(-.5, 14.0, .5, 15.0).difference(rect(-.38, 14.12, .38, 14.88)), .1, -.05)
        for e in (-1, 1): W.box(st, *sorted((e * .55, e * h)), T1, E2, -.9, 0)
        W.box(st, -.55, .55, T1, 18.5, -.9, 0); W.box(st, -.55, .55, 21.3, E2, -.9, 0); sash(W, 0, .52, 18.5, 21.3, -.4, False); W.relief(trim, rect(-.72, 18.4, .72, 21.55).difference(rect(-.52, 18.5, .52, 21.3)), .1, -.05); W.box(trim, -.85, .85, 21.55, 21.72, -.1, .24); W.relief(trim, rect(-.6, 21.95, .6, 22.75).difference(rect(-.5, 22.05, .5, 22.65)), .1, -.05)
        hw, sp = .56, 30.2
        for e in (-1, 1): W.box(up, *sorted((e * (hw + .01), e * h)), T2, sp, -.9, 0)
        W.relief(up, rect(-h, sp, h, E3).difference(arch(0, 29, sp, hw)), 0, -.9); W.relief(trim, rim(0, sp, hw, hw + .26), .1, -.1); W.box(up, -hw, hw, T2, 27.4, -.9, 0); sash(W, 0, hw, 27.4, 30.2, -.4, False); W.relief(glass, arch(0, 30.1, 30.2, hw), -.4, -.9); W.box(trim, -h, h, 27.1, 27.35, -.1, .14)
        for e in (-1, 1):
            for z0, z1, kind, m in ((FLOOR + .6, E1, 'T', st), (T1 + 1.33, E2, 'I', st), (27.35, E3, 'C', up)): pilaster(W, e * 1.25, .27, z0, z1, -.1, .2, kind, m)
            pedestal(W, e * 1.25, .33, T1, T1 + 1.33, .28); pedestal(W, e * 1.25, .33, T2, 27.35, .28, up)
        for k in (1, 2, 3): entablature(W, -h, h, k, .22, 1 if a > 20 else 0, 0)
        W.box(up, -h, h, T3, 35.1, -.9, -.1); balusters(W, -h + .3, h - .3, T3 + .04, T3 + 1.05, .1); W.box(blue, -h, h, 8.2, FLOOR - .02, -.6, .6)
    F.block(up, (-16.7, -7.9, 9.9, 24.1), T3 - .2, 35.3); mansard((-16.55, -7.95, 10.45, 23.3), (-15.0, -9.4, 12.0, 21.8), 35.3, 42.4, (3, 2), 2.45)
    for i in (-1, 0, 1): dormer(WP, i * s * .92, 35.68, -.25)
    dormer(F.wall(-12.3, 10.2, 'S'), 0, 35.3, .35); F.block(st, (-9.6, -8.4, 9.9, 10.9), 35.2, 38.6); F.block(dk, (-9.8, -8.2, 9.7, 11.1), 38.6, 38.9)

    # ---- the pavilion's roof on Bourke Street
    W = F.wall(EB, -29.75, 'S'); W.box(up, -EH, EH, T3, 35.0, -1.2, -.35); W.box(dk, -EH - .1, EH + .1, 35.0, 35.22, -1.3, -.2); W.box(glass, -.42, .42, 33.7, 34.5, -.9, -.31); W.relief(trim, rect(-.6, 33.55, .6, 34.65).difference(rect(-.42, 33.7, .42, 34.5)), -.2, -.5); W.relief(up, segment(0, 34.9, 35.0, 35.55, 1.1, 7), -.15, -1.0)
    F.block(up, (EB - EH + .1, EB + EH - .1, -28.9, -22.9), T3 - .2, 35.1); mansard((EB - EH + .2, EB + EH - .2, -28.7, -23.0), (EB - 1.95, EB + 1.95, -27.3, -24.4), 35.1, 41.2, (2, 2), 1.95); F.block(st, (EB - EH + .1, EB - EH + 1.0, -27.3, -25.9), 35.0, 38.2); F.block(dk, (EB - EH - .05, EB - EH + 1.15, -27.45, -25.75), 38.2, 38.5)

    # ---- the two-storey front north of the pavilion
    W = F.wall(-16.6, 0, 'W'); u0, u1, n = -48.75, -27.4, 5; s = (u1 - u0) / n
    for i in range(n): c = u0 + (i + .5) * s; arcade(W, c, s / 2); first(W, c, s / 2)
    pairs(W, [(u0 + i * s, (1,) if i == 0 else (-1,) if i == n else (-1, 1)) for i in range(n + 1)], 'TI', attic=False)
    for k in (1, 2): entablature(W, u0, u1, k, .54, 1, 0)
    W.box(blue, u0, u1, 8.2, FLOOR - .02, -.6, .8)

    # ---- the arcade inside, the steps, and the body behind
    walk = 3.6; inner = Polygon([(WEST + walk, SOUTH + walk), (18.3, SOUTH + walk), (18.3, -22.9), (13.3, -22.9), (16.0, -15.5), (16.0, 30.9), (-12.1, 30.9), (-12.1, 48.6), (WEST + walk, 48.6)])
    F.extrude(render, inner.buffer(0), 8.5, 24.0); upper = rect(WEST + .85, SOUTH + .85, 16.0, 30.9).union(rect(12, SOUTH + .6, 18.3, -22.9)).difference(rect(-4.2, -16.4, 6.4, 14.3)); F.extrude(render, upper, E1 - .1, T3); F.extrude(render, rect(WEST + .85, 30.8, -12.0, 48.6), E1 - .1, 24.0)
    F.extrude(blue, rect(WEST, SOUTH, 18.3, 48.6), 8.3, FLOOR); F.block(st, (17.6, EB + EH, -29.7, -22.9), FLOOR, E1); F.block(blue, (17.6, EB + EH + .04, -29.74, -22.86), 8.2, FLOOR - .02)
    for W, a, b in ((F.wall(WEST + walk, 0, 'W'), -48.6, -SOUTH - walk), (F.wall(0, SOUTH + walk, 'S'), WEST + walk, 18.3)):                                                 # its inner wall: a shopfront in each bay, lit
        n = round((b - a) / 4.0); s = (b - a) / n; W.box(warm, a, b, FLOOR, E1 - .1, -.3, .06)
        for i in range(n): c = a + (i + .5) * s; W.relief(shop, arch(c, FLOOR + .1, 13.4, .95, 7), .1, -.2); W.relief(trim, rim(c, 13.4, .95, 1.2, 7), .16, .0); W.box(trim, c + s / 2 - .3, c + s / 2 + .3, FLOOR, E1 - .1, 0, .22)
    F.block(warm, (WEST + .8, WEST + walk + .1, SOUTH + .8, 48.5), E1 - .3, E1 - .05); F.block(warm, (WEST + .8, 17.6, SOUTH + .8, SOUTH + walk + .1), E1 - .32, E1 - .07)
    for W, a, b in ((F.wall(WEST - .8, 0, 'W'), -6.4, 21.6), (F.wall(0, SOUTH - .8, 'S'), TB + H, EB - EH), (F.wall(TB - H - .9, TA, 'W'), -2.0, 2.0), (F.wall(TB, TA - H - .9, 'S'), -2.0, 2.0)):
        for i in range(8): W.box(blue, a, b, 8.2, FLOOR - .02 - .165 * i, -.2, .32 * i + .05)
    # roofs: the court's glass, the slopes behind the fronts, the council's new block to the north
    F.block(p('#8fa0a6', GLASS), (-4.2, 6.4, -16.4, 14.3), 24.0, 27.5); F.block(seam, (-4.3, 6.5, -16.5, 14.4), 27.3, 27.6)
    for q in ((WEST + 3.2, -7.0, -21.5, 9.9), (-9.5, 11.5, SOUTH + 3.2, -16.5), (-7.0, 15.9, 14.4, 30.8), (6.5, 15.9, -16.4, 14.4)): F.block(roof, q, T3 - .1, T3 + 1.2)
    F.block(roof, (WEST + 1.5, -12.0, 27.4, 48.5), 23.8, 24.15); F.block(up, (-7.9, 1.0, 24.1, 27.3), T3 - .1, 33.2)
    north = Polygon([(15.5, 30.9), (15.5, 47.0), (18.2, 47.0), (18.3, 64.5), (-15.9, 64.6), (-12.1, 49.2), (-12.0, 30.9)]); F.extrude(teal, north, 15.2, 28.7); F.extrude(blue, north.buffer(-.5), 8.3, 15.3); F.extrude(roof, north, 28.7, 28.9)
    low = Polygon([(15.5, 47.0), (18.2, 47.0), (18.3, 64.5), (-15.9, 64.6), (-9.1, 43.3), (8.8, 43.3), (8.8, 47.0)]); F.extrude(teal, low, 28.8, 34.9); F.extrude(roof, low, 34.9, 35.1); F.block(render, (-8.0, 15.5, 47.5, 56.6), 35.0, 37.8); F.block(roof, (-8.1, 15.6, 47.4, 56.7), 37.8, 37.95)
    for i in range(1, 5): F.extrude(seam, north.buffer(.06, join_style='mitre').difference(north.buffer(-.3, join_style='mitre')), 15.2 + 2.7 * i, 15.2 + 2.7 * i + .18)
    return p.models('General Post Office')
