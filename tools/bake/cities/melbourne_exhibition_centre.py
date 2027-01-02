"""Melbourne Exhibition Centre, South Wharf ("Jeff's Shed"): Denton Corker Marshall, 1996. One hall 360 m long beside the river under a single low vault,
and along the whole of its river side a raking verandah 450 m long, where you walk between rows of steel columns that lean out to carry a louvred edge.
At the Clarendon Street end the line breaks into pieces: a green glass box, a grey metal wall standing by itself, and the blade, a flat slab that
tilts up out of the verandah and hangs 30 m over the street on yellow poles, with the building's name along its edge.

Sources, and what each gave:
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): the section of the verandah and the vault, the same to 0.3 m from end to end; every roof level
    at the north end; the blade, 16 m wide, from 18 m AHD at its foot to 32 at its tip. Good to 0.25 m.
  City of Melbourne, 2023 building footprints (CC BY 4.0), structures 805197 and 815363: the plan.
  Photographs on Wikimedia Commons: "PXL 20241003 032103471.MP Orrs Walk" (2024), the verandah from under it: the columns in two rows, about 4.5 m
    apart by their perspective, the louvres, the steps, the blade's poles and the letters, which read from the street; "42 Docklands city skyline
    in Melbourne", the north end from the river: the green glass, the grey wall, the blade; "Melbourne Exhibition Centre-Spencer Street view", that end from the street: the turquoise glass, the letters, the poles; "Polly-Woodside-3" and "-5", the two roofs one over the other
    and the dark band between them.

Estimated: the inner row of columns and the glass behind it, the back of the hall, the floors behind the green glass, the poles' feet.
"MelbourneExhibitionCentre-side" shows the verandah at night, white under a row of lamps; the rest is left dark. Left out: the shops and doors under the verandah.
"""
import math
import numpy as np
from shapely.geometry import Polygon
from cities.classical import Frame
from cities.painted import Paint, DARK, GLASS, LIT
from cities.sydney_landmarks import wind_outward

# a along the verandah's edge, north-east toward Clarendon Street; b inland from that edge; z metres AHD
PLACE = (144.95190973, -37.82622076, 52.237)
ROOF, FASCIA, SOFFIT, STEEL, LOUVRE, CONCRETE, WALL = '#b9bcc0', '#c9ccce', '#8d8f8e', '#9a9da0', '#b4b7b6', '#8f8c86', '#a9aaa8'
YELLOW, GREY, LETTER, DIM, GREEN = '#dcc46a', '#a5a9a8', '#e6e1d2', '#1f262b', '#5fa79c'
A0, A1, END = -7.0, 369.0, 446.0
VAULT = [(13.5, 17.0), (17, 18.4), (23, 20.3), (32, 22.0), (44, 22.95), (56, 22.8), (68, 22.3), (80, 21.5), (92, 20.5), (104, 18.9), (116, 17.7), (121, 17.3)]
GLYPH = {'M': [(0, 0, 0, 6), (0, 6, 2, 2.5), (2, 2.5, 4, 6), (4, 6, 4, 0)], 'E': [(0, 0, 0, 6), (0, 6, 3.2, 6), (0, 3, 2.7, 3), (0, 0, 3.2, 0)], 'L': [(0, 6, 0, 0), (0, 0, 3.2, 0)],
         'B': [(0, 0, 0, 6), (0, 6, 2.9, 6), (2.9, 6, 2.9, 3), (0, 3, 3.4, 3), (3.4, 3, 3.4, 0), (3.4, 0, 0, 0)], 'O': [(0, 0, 0, 6), (0, 6, 3.6, 6), (3.6, 6, 3.6, 0), (3.6, 0, 0, 0)],
         'U': [(0, 6, 0, 0), (0, 0, 3.6, 0), (3.6, 0, 3.6, 6)], 'R': [(0, 0, 0, 6), (0, 6, 3.4, 6), (3.4, 6, 3.4, 3), (3.4, 3, 0, 3), (1.6, 3, 3.5, 0)], 'N': [(0, 0, 0, 6), (0, 6, 3.6, 0), (3.6, 0, 3.6, 6)],
         'X': [(0, 0, 3.6, 6), (0, 6, 3.6, 0)], 'H': [(0, 0, 0, 6), (3.6, 0, 3.6, 6), (0, 3, 3.6, 3)], 'I': [(.6, 0, .6, 6)], 'T': [(0, 6, 3.6, 6), (1.8, 6, 1.8, 0)],
         'C': [(3.4, 6, 0, 6), (0, 6, 0, 0), (0, 0, 3.4, 0)], 'S': [(3.3, 6, 0, 6), (0, 6, 0, 3), (0, 3, 3.3, 3), (3.3, 3, 3.3, 0), (3.3, 0, 0, 0)]}
WIDE = {'I': 1.2, ' ': 2.4, 'M': 4.0}


class Hall(Frame):
    def at(s, b, a, z): return s.O + s.B * b + s.A * a + np.array([0, 0, 1.]) * z
    def along(s, m, pts, a0, a1):
        """The outline pts, (b, z), drawn out from a0 to a1."""
        s.wall(0, a0, 'S').relief(m, Polygon(pts), 0, -(a1 - a0))
    def sheet(s, m, line, a0, a1, thick):
        """A roof on the line (b, z), `thick` metres deep."""
        s.along(m, line + [(b, z - thick) for b, z in line[::-1]], a0, a1)
    def bar(s, m, p, q, w, d=None, side=None):
        """A square bar between two points (b, a, z)."""
        p, q = s.at(*p), s.at(*q); m.beam(p, q, s.A if side is None else side, w, d or w)
    def hexa(s, m, lo, hi):
        """A solid between two rings of (b, a, z) with as many corners."""
        v = np.array([s.at(*x) for x in [*lo, *hi]]); k = len(lo); i = np.arange(k); j = (i + 1) % k
        f = np.concatenate([np.column_stack([i, j, k + j, i, k + j, k + i]).reshape(-1, 3), [(0, x + 1, x) for x in range(1, k - 1)], [(k, k + x, k + x + 1) for x in range(1, k - 1)]])
        m.add(v, wind_outward(v, f))


def exhibition_centre():
    F = Hall(*PLACE); p = Paint(seen=1.2); c = lambda k, l=DARK: p(k, l)
    # ---- the vaulted hall, and the dark band that parts its roof from the verandah's
    F.sheet(c(ROOF), VAULT, A0 - .6, A1 + .4, .55)
    F.along(c(WALL), [(15.6, 1.5), (118.4, 1.5), (118.4, 16.9), (104, 18.2), (92, 19.8), (80, 20.8), (68, 21.6), (56, 22.1), (44, 22.25), (32, 21.3), (23, 19.6), (17.6, 17.75), (15.6, 16.9)], A0, A1)
    F.block(c(DIM, GLASS), (15.3, 15.7, A0 + .3, A1 - .3), 13.9, 16.8)
    for a in np.arange(A0 + 7, A1, 9.0):                                                    # the struts under the upper eave
        F.hexa(c(FASCIA), [(15.4, a - .14, 14.2), (13.7, a - .14, 16.45), (15.4, a - .14, 16.45)], [(15.4, a + .14, 14.2), (13.7, a + .14, 16.45), (15.4, a + .14, 16.45)])
    for a in np.arange(A0 + 9, A1 - 8, 18.0):                                               # the trucks' doors down the back, one to a bay
        F.block(c('#5c6064'), (118.3, 118.65, a - 3.2, a + 3.2), 2.0, 7.4); F.block(c(FASCIA), (118.3, 121.2, a - 4.4, a + 4.4), 8.2, 8.5)
    F.along(c('#7d8082'), [(118.3, 1.5), (118.52, 1.5), (118.52, 2.9), (118.3, 2.9)], A0, A1)
    # ---- the verandah: a floor up four steps, glass behind, two rows of leaning columns, and the roof over all with its louvred edge
    V0, V1 = -13.0, END - 4.0
    F.along(c(CONCRETE), [(-1.3, 1.5), (16, 1.5), (16, 3.95), (.65, 3.95), (.65, 3.62), (0, 3.62), (0, 3.29), (-.65, 3.29), (-.65, 2.96), (-1.3, 2.96)], V0, V1)
    F.sheet(c(ROOF), [(2.7, 12.62), (8, 13.25), (12.5, 13.65), (16, 13.75)], V0, V1, .3)
    F.along(c(SOFFIT), [(2.9, 12.1), (15.6, 12.5), (15.6, 12.75), (2.9, 12.35)], V0 + .2, V1 - .2)
    F.along(c(STEEL), [(2.45, 11.95), (2.75, 11.95), (2.75, 12.6), (2.45, 12.6)], V0, V1)
    for b in np.linspace(.12, 2.1, 6): F.along(c(LOUVRE), [(b, 11.98 + b * .2), (b + .22, 12.1 + b * .2), (b + .2, 12.16 + b * .2), (b - .02, 12.04 + b * .2)], V0, V1)
    for a in np.arange(V0 + .5, V1, 2.25): F.hexa(c(STEEL), [(-.1, a - .05, 11.85), (2.5, a - .05, 12.3), (2.5, a - .05, 12.45), (-.1, a - .05, 11.97)], [(-.1, a + .05, 11.85), (2.5, a + .05, 12.3), (2.5, a + .05, 12.45), (-.1, a + .05, 11.97)])
    F.along(c(DIM, GLASS), [(9.0, 3.9), (9.25, 3.9), (9.25, 12.35), (9.0, 12.35)], V0 + .5, V1 - .5)
    for a in np.arange(V0 + 2.25, V1 - 1, 2.25): F.block(c('#6f757a'), (8.86, 9.05, a - .05, a + .05), 3.9, 12.3)
    for z in (6.6, 9.3): F.block(c('#6f757a'), (8.9, 9.05, V0 + .5, V1 - .5), z - .05, z + .05)
    for a in np.arange(V0 + 2, V1 - 1, 4.5):
        F.bar(c(STEEL), (3.9, a, 3.9), (1.9, a, 12.3), .2); F.bar(c(STEEL), (6.4, a + 1.1, 3.9), (4.3, a + 1.1, 12.25), .17)
    for a in np.arange(V0 + 4.5, V1 - 1, 9.0): F.block(c('#ffe2b0', LIT), (5.2, 5.5, a - .15, a + .15), 12.02, 12.16)          # the lamps in its soffit
    F.block(c(WALL), (1.5, 15.4, V0 + .1, V0 + .5), 3.9, 12.5)
    # ---- the north end: the green glass box behind, cut by its courts, and the grey wall before it
    plan = Polygon([(67.2, 426.4), (65.0, 428.7), (26.5, 440.9), (41.7, 393.8), (37.3, 392.3), (29.1, 418.3), (17.5, 414.6), (22.7, 375.6), (25.9, 383.2), (33.0, 360.9), (60.8, 369.5), (83.3, 376.6), (76.4, 397.7), (69.0, 420.9)])
    keep = plan.difference(Polygon([(15, 300), (130, 300), (130, 369.6), (15, 369.6)])).difference(Polygon([(15, 373), (25.5, 373), (25.5, 398), (15, 398)]))        # where the hall already stands, and behind the grey wall
    F.extrude(c(CONCRETE), keep.buffer(-.15), 1.3, 8.4); F.extrude(c(GREEN, GLASS), keep.buffer(-.25, join_style='mitre'), 8.4, 24.9); F.extrude(c(ROOF), keep, 24.9, 25.3)
    for z in (8.4, 13.6, 19.2): F.extrude(c(FASCIA), keep.difference(keep.buffer(-.6, join_style='mitre')), z, z + .28)
    ring = list(keep.geoms if hasattr(keep, 'geoms') else [keep])[0].exterior
    for s in np.arange(1, ring.length, 2.4): q = ring.interpolate(s); F.block(c('#8cc4ba'), (q.x - .06, q.x + .06, q.y - .06, q.y + .06), 8.7, 24.9)
    F.extrude(c(GREY), Polygon([(21.7, 396.3), (22.7, 375.6), (25.9, 383.2), (26.2, 384.0), (31.1, 385.6), (29.3, 391.3), (30.5, 393.9)]).buffer(0), 3.9, 31.0)
    # ---- the blade: a slab tilted up over the street, its name along the edge above Clarendon Street, and the poles it hangs on
    P, Q = np.array([25.1, 438.2]), np.array([-12.0, 458.1]); L = 43.5; e = (Q - P) / np.linalg.norm(Q - P); n = np.array([-e[1], e[0]])                     # e runs up the blade; n across it
    n = n if n[1] > 0 else -n                                                                # toward the street's side
    z = lambda s: 17.6 + .374 * s; at = lambda s, d: tuple(P + e * s + n * d)
    def slab(m, s0, s1, d0, d1, lo, hi, tip=1.0): F.hexa(m, [(*at(s0, d0), z(s0) + lo), (*at(s0, d1), z(s0) + lo), (*at(s1, d1), z(s1) + lo * tip), (*at(s1, d0), z(s1) + lo * tip)], [(*at(s0, d0), z(s0) + hi), (*at(s0, d1), z(s0) + hi), (*at(s1, d1), z(s1) + hi), (*at(s1, d0), z(s1) + hi)])
    slab(c('#cfd0cc'), -6, 40, -8, 8, -1.5, 0, .25); slab(c(FASCIA), -6, 40.3, 7.95, 8.35, -1.1, .35, .4); slab(c(FASCIA), -6, 40.3, -8.35, -7.95, -1.1, .35, .4)
    text = 'MELBOURNE EXHIBITION CENTRE'; w = sum(WIDE.get(ch, 3.6) + 1.3 for ch in text); k = 41.0 / w; u = 0.0; H = .30
    for ch in text:                                                                            # read from the street: low end first
        for x0, y0, x1, y1 in GLYPH.get(ch, ()):
            s0, s1 = -2.5 + (u + x0) * k, -2.5 + (u + x1) * k; F.bar(c(LETTER), (*at(s0, 7.3), z(s0) + .55 + y0 * H), (*at(s1, 7.3), z(s1) + .55 + y1 * H), .2, .16, F.B * n[0] + F.A * n[1])
        u += WIDE.get(ch, 3.6) + 1.3
    slab(c(STEEL), -3, 40, 7.1, 7.2, .1, .5)
    for d in (-3.2, 3.2):                                                                      # each pole passes through the slab and on above it
        s = 23.0; top, foot = (*at(s + 9.5, d), z(s) + 9.5), (*at(s - 13.5, d), 3.0); F.bar(c(YELLOW), foot, top, .55)
    return p.models('Melbourne Exhibition Centre')
