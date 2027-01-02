"""The building site over Town Hall Station, between Young & Jackson's and the Nicholas Building, and through to Flinders Street where Port Phillip Arcade stood until the Metro Tunnel
took it. The station below opened on 30 November 2025; of the building to come over it only the lowest storey stands: a frame of pale concrete, one tall floor of columns under deep
beams, its deck edged with blue netting, bars standing up for the columns of the next. On the street are a black hoarding and a white gantry over the footpath.

Drawn as it was on 27 September 2026, from "2089 at Federation Square, Swanston St" on Wikimedia Commons, which looks up Swanston Street along it: the deck stands about 7.5 m above the footpath, its
rail 8.5 m and the gantry's floor 3.2 m, measured against the tram in front and good to about half a metre. The plot is what the council's footprints leave between the buildings round it. Estimated: the
columns' spacing, how far back the frame reaches, and the whole Flinders Street side, which no photograph of 2026 found here shows and which is taken to match. The planned building is not drawn: in July 2026 its
height was still being argued over (The Melburnian, 8 July 2026). Redraw this when it rises. The builders' offices that the council surveyed on Swanston Street in 2023 (900434 and 901135) are
gone in that photograph, so this stands in their place.
"""
import numpy as np
from shapely.geometry import Polygon
from cities.flinders.kit import Kit, DARK, LIT, FOOT, repeat

E1, SOUTH, NORTH = 140.4, -66.0, -115.3                     # the wall line on Swanston Street, and its two ends
B, W0, W1 = -47.6, 80.9, 99.9                               # the plot's front on Flinders Street
WEST = 90.0                                                 # Cocker Alley and the lanes beyond it are kept clear
DECK, BEAM = 15.7, 14.65                                    # m AHD


def townhall():
    K = Kit(); conc, pale, dark = K.c('#b9b6ae'), K.c('#cbc8c0'), K.c('#4a4a4b'); blue, violet, tube = K.c('#2f7dbd', .3), K.c('#6a5bb0', .3), K.c('#c3c7c9'); rust = K.c('#7d4a35'); black, white = K.c('#1e1f21'), K.c('#d9dad8')
    plan = Polygon([(SOUTH, E1), (NORTH, E1), (NORTH, WEST), (SOUTH + 5, WEST), (SOUTH + 5, W0), (B, W0), (B, W1), (SOUTH, W1)])
    K.F.extrude(dark, plan.buffer(-4.5, join_style=2), FOOT, BEAM + .3); K.F.extrude(conc, plan.buffer(-.9, join_style=2), BEAM + .25, DECK - .02)
    S, F = K.east(E1), K.front(B)
    for X, u0, u1, foot in ((S, -SOUTH, -NORTH, 6.5), (F, W0, W1, 4.2)):
        n = round((u1 - u0) / 8.3); s = (u1 - u0) / n
        X.box(pale, u0, u1, BEAM, DECK, -1.0, 0); X.box(pale, u0, u1, DECK - .02, DECK + .22, -.35, 0)
        for i in range(n + 1): x = min(max(u0 + i * s, u0 + .45), u1 - .45); X.box(conc, x - .42, x + .42, foot, BEAM, -1.25, -.25)
        for i in range(n): a = u0 + i * s; X.box(conc, a + s / 2 - .2, a + s / 2 + .2, BEAM - .35, BEAM + .1, -5.0, -1.0)
        edge(K, X, u0, u1, blue, violet, tube)
        for i in range(n + 1):                               # bars for the next storey's columns
            x = min(max(u0 + i * s, u0 + .6), u1 - .6)
            for p in (-.28, 0, .28):
                for d in (-.5, -1.0): X.box(rust, x + p - .025, x + p + .025, DECK, DECK + 1.5, d - .025, d + .025)
        # the hoarding, and a rail of mesh at the gantry's level
        g = lambda u: float(np.interp(u, [66, 115], [8.25, 9.0])) if X is S else 4.35 + (u - 62) * .053
        k = round((u1 - u0) / 4)
        for i in range(k):
            a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k; z = g((a + b) / 2)
            X.box(black, a, b, foot, z + 2.75, -.3, .05); X.box(white, a, b, z + 3.05, z + 3.5, 2.95, 3.1); X.box(conc, a, b, z + 3.0, z + 3.2, .05, 2.95); X.box(black, a, b, z + 3.5, z + 3.85, 2.98, 3.06); X.box(K.c('#6e7376'), a, b, z + 3.85, z + 4.55, 3.0, 3.04)
            x = (a + b) / 2
            if i % 2 == 0: X.box(white, x - .11, x + .11, z + .9, z + 3.0, 2.65, 2.87); X.box(pale, x - .4, x + .4, z - .6, z + .95, 2.4, 3.1); X.box(K.p('#fff1d8', LIT), x - .5, x + .5, z + 2.93, z + 2.98, 1.4, 1.55)
            for y in (a, x): X.box(tube, y - .03, y + .03, z + 3.5, z + 4.65, 2.96, 3.08)
    for X, u0, u1 in ((K.back(NORTH), -E1, -WEST), (K.west(WEST), NORTH, SOUTH + 5), (K.front(SOUTH), W1, E1)): X.box(pale, u0 + .3, u1 - .3, BEAM, DECK, -1.0, -.02); edge(K, X, u0 + .3, u1 - .3, blue, violet, tube)
    for X, u0, u1 in ((K.west(W0), SOUTH + 5, B), (K.east(W1), -B, -SOUTH)): X.box(pale, u0 + .3, u1 - .3, BEAM, DECK, -1.0, -.02); edge(K, X, u0 + .3, u1 - .3, blue, violet, tube)
    for a in np.arange(WEST + 4, E1 - 6, 8.3):                 # the same bars across the deck, and what lies about on it
        for b in np.arange(SOUTH - 9, NORTH + 5, -8.3): K.block(rust, b - .28, b + .28, a - .28, a + .28, DECK - .1, DECK + 1.3)
    K.plant([(-80, -77.6, 104, 110, DECK - .1, DECK + 2.5), (-92, -89.5, 120, 126, DECK - .1, DECK + 2.5)], white); K.plant([(-100, -96, 100, 103, DECK - .1, DECK + .7), (-72, -69, 128, 132, DECK - .1, DECK + .6), (-104, -101, 128, 134, DECK - .1, DECK + .5)], K.c('#8a6a45'))
    return K.p.models('Town Hall Station building site')


def edge(K, X, u0, u1, blue, violet, tube):
    """The rail round the deck: netting in lengths between posts, and four tubes."""
    n = round((u1 - u0) / 2.4); s = (u1 - u0) / n
    for i in range(n): X.box(violet if i % 11 in (6, 7) else blue, u0 + i * s + .05, u0 + (i + 1) * s - .05, DECK + .12, DECK + 1.05, -.3, -.26)
    repeat(tube, X, u0, u1, 2.4, lambda t, w, st: w.box(t, -.03, .03, DECK, DECK + 1.2, -.24, -.17))
    for z in (.3, .6, .9, 1.16): X.box(tube, u0, u1, DECK + z - .025, DECK + z + .025, -.24, -.19)
