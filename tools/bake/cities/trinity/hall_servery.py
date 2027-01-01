"""The servery of 2025 in Sharwood Court: a timber and glass box under a flat roof, behind a two-tier screen of green glazed terracotta rods hung from round steel posts."""
import numpy as np
from cities.sydney_landmarks import wind_outward
from cities.trinity.hall_parts import solid

FRONT, E0, W0, G = 57.0, 73.35, 61.05, 42.2                                                       # the glass front, and the box's east and west sides


def rod(W, m, u0, u1, z, r=.03):
    """A six-sided rod along a wall from u0 to u1."""
    t = np.arange(6) * np.pi / 3; v = np.vstack([W.P(np.full(6, u), z + r * np.sin(t), r * np.cos(t)) for u in (u0, u1)]); f = [(0, i, i + 1) for i in range(1, 5)] + [(6, 7 + i, 6 + i) for i in range(1, 5)]
    for i in range(6): j = (i + 1) % 6; f += [(i, 6 + i, 6 + j), (i, 6 + j, j)]
    m.add(v, wind_outward(v, np.array(f)))


def servery(k):
    F = k.F; oak, board, steel, zinc = k.c('#8a6543'), k.c('#5f4a39'), k.c('#34383d'), k.c('#5b5f64'); greens = [k.c(h, .1) for h in ('#6d8640', '#4f6336', '#78924a')]; brown = k.c('#6e5a50')
    N = F.wall(0, FRONT, 'N')
    # ---- the box: boarded sides, a dark roof edge, and the lower roofs round it
    F.block(board, (W0, E0, 46.4, FRONT - .42), G, 48.7); F.block(steel, (W0 - .08, E0 + .08, 46.35, FRONT + .1), 48.7, 48.95); F.block(zinc, (W0 + .25, E0 - .25, 46.7, FRONT - .3), 48.9, 49.03)
    for side, b, e in (('E', E0, 1), ('W', W0, -1)): k.row(F.wall(b, 0, side), [e * (46.7 + .6 * i) for i in range(18)], lambda X: X.box(oak, -.24, .24, G + .8, 48.68, -.05, .08))
    F.block(zinc, (59.0, 76.48, 40.42, 46.45), G, 46.5); F.block(steel, (75.3, 76.48, 41.7, 56.1), G, 47.06); F.block(steel, (E0 - .1, 75.55, 41.7, 55.2), G, 47.75); F.block(zinc, (E0 - .1, 75.6, 41.6, 55.25), 47.75, 47.93)
    X = F.wall(74.28, 56.2, 'N'); X.box(steel, -.9, .9, 46.1, 47.2, -1.2, 0); X.box(k.gl, -.9, .9, G, 46.12, -.3, -.2); [X.box(steel, u - .05, u + .05, G, 46.1, -.3, -.1) for u in (-.85, -.3, .3, .85)]; X.box(k.c('#b9bcbb'), -.85, .85, 44.05, 44.13, -.25, -.14)
    # ---- the front: doors and glass between oak posts, a beam, a row of lights, then boards up to the roof
    N.box(k.gl, -73.2, -61.2, 43.25, 46.07, -.35, -.25); N.box(k.gl, -73.2, -61.2, 46.5, 47.27, -.35, -.25); N.box(oak, -E0, -W0, 46.05, 46.5, -.45, -.02); N.box(board, -E0, -W0, 47.25, 48.72, -.45, -.12); N.box(k.c('#66696b'), -E0, -W0, G, 43.06, -.45, .1); N.box(oak, -E0, -W0, 43.05, 43.25, -.45, -.1); N.box(k.c('#b9bcbb'), -73.2, -61.2, 44.02, 44.12, -.3, -.2)
    k.row(N, [-73.2 + 2 * i for i in range(7)], lambda X: [X.box(oak, u - .075, u + .075, G, 48.7, -.45, .06) for u in (-.1, .1)]); k.row(N, [-72.2 + 2 * i for i in range(6)], lambda X: X.box(oak, -.09, .09, G, 47.3, -.45, .02))
    k.row(N, [-72.95 + .5 * i for i in range(24)], lambda X: X.box(oak, -.03, .03, 47.3, 48.7, -.2, -.04))
    # ---- the screen
    F.block(steel, (61.12, 73.2, FRONT, 58.5), 48.72, 48.84)
    for b in (73.0, 69.25, 65.35, 61.4): k.turned(steel, b, 58.4, [(.085, G), (.085, 48.72)], 8)
    def tier(a, b0, b1, z0, n, pitch=.102, bays=6):
        """n rods from z0 up, between pairs of flat uprights, with a rail at the foot."""
        R = F.wall(0, a, 'N'); u0, u1 = -b1, -b0; top = z0 + n * pitch; w = (u1 - u0) / bays
        for i in range(n):
            rod(R, greens[(i * 5 + n) % 3], u0 + .02, u1 - .02, z0 + (i + .5) * pitch)
        R.box(steel, u0 - .045, u1 + .045, z0 - .07, z0 - .01, -.05, .05); R.box(steel, u0 - .045, u1 + .045, top + .005, top + .05, -.04, .04)
        k.row(R, [u0 + w * i for i in range(bays + 1)], lambda X: [X.box(steel, u - .018, u + .018, z0 - .09, top + .06, -.08, .08) for u in (-.035, .035)])
        for b in (73.0, 69.25, 65.35, 61.4): [F.block(steel, (b - .04, b + .04, 58.4, a), z, z + .08) for z in (z0 - .05, top - .12)]
    tier(59.08, 61.12, 73.2, 46.39, 25); tier(58.78, 61.35, 73.19, 45.51, 8, .1)
    for b in (73.0, 69.25, 65.35, 61.4): solid(k, steel, [(b - .03, 58.45, 48.0), (b + .03, 58.45, 48.0), (b + .03, 59.0, 46.45), (b - .03, 59.0, 46.45)], .1)
    # ---- what stands on the roof: plant behind brown rods, and a riser clad in slate against Bishops' east wall
    F.block(k.c('#4b4d4f'), (62.7, 72.1, 46.9, 50.15), 48.9, 51.4); q = (62.45, 72.35, 46.65, 50.4)
    for s, W, h in F.faces(q): [rod(W, brown, -h, h, 49.15 + .19 * i) for i in range(15)]; k.row(W, [-h, 0, h], lambda X: X.box(steel, -.03, .03, 48.9, 51.9, -.09, -.03))
    tile = k.c('#77737a'); F.frustum(tile, (59.3, 61.95, 44.0, 46.25), (59.55, 61.75, 44.2, 46.15), 46.4, 52.95); F.frustum(tile, (59.55, 61.75, 44.2, 46.15), (59.7, 61.0, 44.3, 46.1), 52.94, 53.85); F.block(steel, (59.65, 61.05, 44.25, 46.15), 53.8, 53.95)
