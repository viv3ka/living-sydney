"""The Brickpit Ring, Sydney Olympic Park (Durbach Block Architects with Arup, 2005): a round walkway 550 m about, held over the flooded
pit of the State Brickworks on 26 pairs of crossed steel legs, so that people may look at the green and golden bell frogs without
treading on them. Its outer side is a leaning screen of coloured panels, its inner side a low balustrade; four stretches are roofed,
two lime-green boxes stand out from it for looking, and two trussed bridges join it to the pit's rim.

Sources
  OpenStreetMap (22 December 2026, ODbL): the ring (way 287001201, a circle to within 0.2 m), the two bridges (526598894, 526598895).
  NSW Spatial Services' imagery (CC BY 4.0), unrolled about the ring's centre: the deck's 2.5 m width, its slabs, 18 to a span and light
    and dark by turns, where the roofs begin and end, their 24 panels and their straight inner edge, the viewing boxes, the bridges' width.
  "Homebush Bay Brick Pit.JPG" (Wikimedia Commons, CC BY 3.0), whose camera was fitted to the ring (to 2 pixels over 13 points): the
    screen's height, the tie 6.2 m under the deck, the water 22 m under it, the struts and rods, the northern bridge's climb, and the
    colours of the panels that face it (spans 9 to 16) or stand across the ring from it (22 to 1, and 4).
  "Brickpit Ring Walk Bicentenial Park (401739071).jpg" (Wikimedia Commons): the screen, slabs and balustrade close up.
  The architects' section and plan, as published on Landezine: the legs' slope and crossed plates, the screen's lean, the boxes'
    outline, one pair of legs at each roof's ends and middle, two at each bridge. Their published photographs: how the rods run.
  NSW's 5 m ground model (CC BY 4.0): the ground under the legs, and the rim.

Estimated
  The deck's level, 3.0 m above the sea: the rim at the western bridge is about 3 m there, and the water's level gives 2.7 to 3.2.
  The order of colours where no photograph above shows it (spans 5 to 8, 17 to 21, and part of 2 and 3): made up in the same manner.
  The roofs' height, taken as the screen's; which spans carry rods to the ground (every second one: three are seen); the steel's sizes.
Left out: the exhibition's words, pictures and sound, the perforations, the telescopes. At night it is closed, and stands dark."""
import math
import numpy as np
from geo import fwd
from cities.painted import CLEAR, DARK, Paint
from cities.sydney_landmarks import UP

RING_WAY, WEST_WAY, NORTH_WAY = 287001201, 526598894, 526598895
CENTRE = (151.0716073, -33.8406658)
O = np.array([float(x) for x in fwd(*CENTRE)])
DECK = 3.0
A0, SPANS, SLABS = 7.9, 26, 18                  # the first pair of legs' bearing; pairs of legs round the ring; slabs (and screen panels) from one to the next
N = SPANS * SLABS
OUT, IN, MID, HEAD = 88.97, 86.52, 87.75, 2.16  # radii of the deck's edges and of the tie; the screen's height
TIE, SPLAY = -6.2, .205                         # the tie's level from the deck, and how far a leg leans for each metre below it
WEST_END, NORTH_END = (151.0704947, -33.8411353), (151.0718126, -33.8394402)
NORTH_RISE = 3.5
# the ground under each pair of legs (metres above the sea), from the State's model
GROUND = [-12, -12, -13, -14, -15, -19, -19, -19, -18, -18, -17, -19, -19, -19, -19, -19, -16, -12, -11, -9, -12, -13, -13, -12, -13, -12]
ROOFS = (2, 7, 12, 20)                          # each from this pair of legs to the next but one
BOX_OUT, BOX_IN, DOORS = (177, 180), (307, 310), {467, 0, 305, 306}
# The screen's panels, span by span from the northern bridge clockwise: Yellow, Orange, Red, Green, Blue, Violet, White, N clear glass
SCREEN = ('WYBYBYBYNYWYWWYGNY' 'GYGYGNYYOYOOYYYRYR' 'NWORYORNRVNYNRRORN' 'YNYRORRRROYNOYOYOW' 'ROYONYYYNWYWYWYGYG' 'WYGWGBNWBBYBWBYBVB' 'YBVBNYVYGYNYGYWGYN'
          'WYWGYNGYWBWYBYWBNB' 'BYBBWBVYWBYGBVBVGN' 'YBYNWBYNBYBYVNYVYV' 'VYVYRYNRNYOYRNNYOY' 'ONYGYGYGNYGYGYWYWY' 'WYWGYGYNGONGGWNGGN' 'GGNGGWNGONNYGYGWYW'
          'NYGYGYGBGBGBGBGBNG' 'YGNYGOWYWYWOYYNOYR' 'RONRBVBVBBWNOORYON' 'YOYNYWYGYWYGYNYWYV' 'NWYWYBBYWGYGYYWYBW' 'YGYWBYWOYRROVBVBVB' 'VBGYGBYGYGNVGYBGYN'
          'GYNBGWYGBVYBBYVGBG' 'WBYVYNVYVYBYBGBGBY' 'WNYWYWYWGYWYGBNGYG' 'NOYOYOYOYONBYRYRNY' 'RYVYVYVYVNYBYBYBYB')
COLOUR = dict(Y='#e3ab35', O='#e07f2c', R='#d8553a', G='#a5c22f', B='#74b3d6', V='#9d86c0', W='#dcdccb')
STEEL, DARKSTEEL, SILVER, LIME, MESH, PANE = '#8f9aa6', '#5d666f', '#c3c8cc', '#cbdc2e', '#777476', '#9fb4bb'
SLAB = ('#cdbfae', '#a7a19a')
assert len(SCREEN) == N


def at(i, r, z):
    """The point at slab i (fractions between), radius r and height z over the deck. The ring is drawn with a corner at every third slab, so
    that what stands between two corners lies flat."""
    j = math.floor(i / 3 + 1e-9); f = i / 3 - j; a, b = (math.radians(A0 + k * 1080 / N) for k in (j, j + 1))
    return np.array([*(O + r * ((1 - f) * np.array([math.sin(a), math.cos(a)]) + f * np.array([math.sin(b), math.cos(b)]))), DECK + z])


def radial(i): q = at(i, 1, 0)[:2] - O; return np.array([*q / np.linalg.norm(q), 0.])


def solid(m, ends):
    """The closed solid between two outlines of as many points each, both open to view from their first point, wound to face out."""
    k = len(ends[0]); v = np.concatenate(ends); f = [(0, a + 1, a) for a in range(1, k - 1)] + [(k, k + a, k + a + 1) for a in range(1, k - 1)]
    for a in range(k): b = (a + 1) % k; f += [(a, b, k + b), (a, k + b, k + a)]
    f = np.array(f); t = v[f] - v.mean(0); m.add(v, f if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) > 0 else f[:, ::-1])


def piece(m, i0, i1, outline): solid(m, [[at(i, r, z) for r, z in outline] for i in (i0, i1)])


def hoop(m, outline, step=3, i0=0, i1=N):
    """One extrusion of an outline in (radius, height) round the ring, or along it from slab i0 to i1."""
    full = i1 - i0 >= N; at_ = [i0] + [i for i in range(math.ceil((i0 + 1e-6) / step) * step, math.ceil(i1 / step) * step, step)] + ([] if full else [i1])
    k, n = len(outline), len(at_); v = np.array([at(i, r, z) for i in at_ for r, z in outline]); f = []
    for a in range(n if full else n - 1):
        for b in range(k): p, q, c, d = a * k + b, a * k + (b + 1) % k, (a + 1) % n * k + (b + 1) % k, (a + 1) % n * k + b; f += [(p, q, c), (p, c, d)]
    if not full: f += [(0, b + 1, b) for b in range(1, k - 1)] + [((n - 1) * k, (n - 1) * k + b, (n - 1) * k + b + 1) for b in range(1, k - 1)]
    r, z = np.array(outline).T; ccw = (r * np.roll(z, -1) - np.roll(r, -1) * z).sum() > 0          # anticlockwise in (r, z) is outward, going clockwise round the ring
    m.add(v, np.array(f) if ccw else np.array(f)[:, ::-1])


def crossed(m, a, b, side, w=.26, t=.05):
    """A bar of two flat plates that cross, as the ring's legs are."""
    q = np.cross(np.asarray(b, 'f8') - a, side); q = q / np.linalg.norm(q); m.beam(a, b, side, w, t); m.beam(a, b, side, t, w)


# ------------------------------------------------------------------ the steel
def legs(p):
    m = p(STEEL, DARK); rod = p(SILVER, DARK)
    for k in range(SPANS):
        i = k * SLABS; R = radial(i); T = np.array([R[1], -R[0], 0.]); foot = GROUND[k] - 6 - DECK; node = at(i, MID, TIE)
        for off in ((-1., 1.) if k in (0, 17) else (0.,)):                                              # two pairs where a bridge comes in
            for s in (-1, 1): crossed(m, at(i, MID + s * (OUT - IN) / 2, -.5) + T * off, node + T * off + R * -s * SPLAY * (TIE - foot) + UP * (foot - TIE), T, .3)
        if k in (0, 17): m.beam(node - T * 1.1, node + T * 1.1, UP, .2, .2)
        for j in (6, 12):                                                                               # the struts between, two to a span
            for r in (IN + .08, OUT - .08): crossed(m, at(i + j, r, -.5), at(i + j, MID, TIE), T, .2)
        for j in (0, 6, 12):                                                                            # and the rods from each foot to the next head
            for r in (IN + .08, OUT - .08):
                rod.beam(at(i + j, MID, TIE), at(i + j + 6, r, -.45), UP, .05, .05); rod.beam(at(i + j + 6, MID, TIE), at(i + j, r, -.45), UP, .05, .05)
        if k % 2:
            g = min(GROUND[k], GROUND[(k + 1) % SPANS]) - 6 - DECK
            for a, b in ((6, 14.6), (12, 3.4)):
                for s in (-1, 1): rod.beam(at(i + a, MID, TIE), at(i + b, MID + s * 1.6, g), UP, .05, .05)
    w, t = .13, .03; hoop(m, [(MID + r, TIE + z) for r, z in ((t, -w), (t, -t), (w, -t), (w, t), (t, t), (t, w), (-t, w), (-t, t), (-w, t), (-w, -t), (-t, -t), (-t, -w))], 6)     # the tie, a cross in section


def deck(p):
    m = p(STEEL, DARK)
    for r in (IN + .08, OUT - .08): hoop(m, [(r - .085, -.51), (r + .085, -.51), (r + .085, -.15), (r - .085, -.15)])
    for i in range(0, N, 3): m.beam(at(i, IN + .15, -.33), at(i, OUT - .15, -.33), UP, .3, .1)
    for i in range(N): piece(p(SLAB[i % 2], DARK), i, i + 1, [(IN, -.15), (OUT, -.15), (OUT, 0), (IN, 0)])


# ------------------------------------------------------------------ its two sides
def lean(z): return OUT + .03 + .45 * z / HEAD


def screen(p):
    post, gap = p(SILVER, DARK), DOORS | set(range(*BOX_OUT))
    for i, c in enumerate(SCREEN):
        if i in gap: continue
        lo, hi = .06, HEAD - .05
        if c == 'N': piece(p(PANE, CLEAR), i + .05, i + .95, [(lean(lo) - .02, lo), (lean(lo) + .02, lo), (lean(hi) + .02, hi), (lean(hi) - .02, hi)])
        else: piece(p(COLOUR[c], DARK), i + .04, i + .96, [(lean(lo) - .02, lo), (lean(lo) + .02, lo), (lean(hi) + .02, hi), (lean(hi) - .02, hi)])
    for i in range(N):
        if i in gap and (i - 1) % N in gap: continue
        w = .045 if i % 3 else .06; d = .05 if i % 3 else .1; a, b = at(i, lean(-.3), -.3), at(i, lean(HEAD - .02), HEAD - .02); R = radial(i)
        post.beam(a + R * (d / 2 - .03), b + R * (d / 2 - .03), np.array([R[1], -R[0], 0.]), w * 1.6, d)
    for a, b in ((1, 177), (180, 305), (307, 467)):
        hoop(post, [(lean(HEAD) - .07, HEAD - .05), (lean(HEAD) + .11, HEAD - .05), (lean(HEAD) + .11, HEAD + .03), (lean(HEAD) - .07, HEAD + .03)], 3, a, b); hoop(post, [(OUT - .05, 0), (OUT + .06, 0), (OUT + .06, .07), (OUT - .05, .07)], 3, a, b)


def balustrade(p):
    post, solid_, mesh = p(SILVER, DARK), p(DARKSTEEL, DARK), p(PANE, CLEAR); r0, r1, top = IN - .03, IN - .17, 1.02
    f = lambda z: r0 + (r1 - r0) * z / top
    for i in range(N):
        if BOX_IN[0] < i < BOX_IN[1]: continue
        R = radial(i); post.beam(at(i, f(-.3), -.3), at(i, f(top), top), np.array([R[1], -R[0], 0.]), .05, .08)
        if i != BOX_IN[0]: piece(mesh if i % 2 else solid_, i + .04, i + .96, [(f(.1) - .015, .1), (f(.1) + .015, .1), (f(.9) + .015, .9), (f(.9) - .015, .9)])
    a, b = BOX_IN[1], BOX_IN[0] + N
    hoop(post, [(r1 - .1, top), (r1 + .1, top), (r1 + .1, top + .05), (r1 - .1, top + .05)], 3, a, b); hoop(post, [(r1 + .2, .9), (r1 + .245, .9), (r1 + .245, .945), (r1 + .2, .945)], 3, a, b)      # the flat rail, and the round one in front of it


def roofs(p):
    """Each roof runs over two spans, from the screen in to a straight edge that leaves the deck at the ends open to the sky."""
    rib, edge = p('#aeb4b8', DARK), p(DARKSTEEL, DARK); z0, z1 = HEAD + .06, HEAD + .16; half = math.radians(360 / SPANS)
    for n, k in enumerate(ROOFS):
        i0 = k * SLABS; inner = lambda i: 88.45 * math.cos(half) / math.cos(math.radians((i - i0 - SLABS) * 360 / N))
        for q in range(24):
            a, b = i0 + q * 1.5, i0 + (q + 1) * 1.5; c = '#3a3f46' if (q * 7 + n * 3) % 5 else '#6b6b68'
            solid(p(c, DARK), [[at(i, r, z) for r, z in ((inner(i), z0), (89.72, z0), (89.72, z1), (inner(i), z1))] for i in (a, b)])
        for q in range(25): i = i0 + q * 1.5; rib.beam(at(i, inner(i), z1 + .02), at(i, 89.72, z1 + .02), UP, .06, .07)
        edge.beam(at(i0, 88.45, z0 - .08), at(i0 + 36, 88.45, z0 - .08), UP, .3, .12)
        for i in range(i0 + 9, i0 + 28, 6): r = max(inner(i), IN + .05); p(SILVER, DARK).beam(at(i, r, 0), at(i, r, z0), radial(i), .07, .07)


# ------------------------------------------------------------------ what stands out from it
def box(p, i0, i1, inward):
    """A viewing box: a floor beyond the ring's edge between two lime fins, a deep frame to look through, glass under its sill."""
    lime, steel = p(LIME, DARK), p(SILVER, DARK); s = -1 if inward else 1; E = IN if inward else OUT; mid = (i0 + i1) / 2; R = radial(mid) * s; T = np.array([-R[1], R[0], 0.]); w = 1.78
    base = at(mid, E, 0); q = lambda u, d, z: base + T * u + R * d + UP * z
    slab = lambda m, u0, u1, d0, d1, a, b: solid(m, [[q(u, d, z) for d, z in ((d0, a), (d1, a), (d1, b), (d0, b))] for u in (u0, u1)])
    slab(p(SLAB[0], DARK), -w + .1, w - .1, 0, 2.0, -.15, 0); slab(lime, -w + .1, w - .1, .1, 2.0, -.5, -.16)
    for u in (-w, w - .1): solid(lime, [[q(x, d, z) for d, z in ((1.52, 2.33), (.19, 0), (.04, -.5), (2.02, -.5), (2.02, 1.06), (2.27, 2.33))] for x in (u, u + .1)])
    slab(lime, -w, w, 1.5, 2.3, 2.34, 2.44); slab(lime, -w + .1, w - .1, 1.9, 2.1, 1.02, 1.1); slab(lime, -.05, .05, 1.93, 2.0, 0, 1.02); slab(lime, -.02, .02, 1.95, 1.99, 1.1, 2.34)
    for a, b in ((-w + .12, -.08), (.08, w - .12)): slab(p(PANE, CLEAR), a, b, 1.95, 1.98, .06, 1.0)
    for u in (-w + .2, w - .25):
        slab(steel, u, u + .05, .05, 1.9, .98, 1.03)
        for d in np.arange(.15, 1.85, .13): slab(steel, u + .012, u + .037, d, d + .025, 0, .98)


def bridge(p, i, end, rise, bays, crown):
    """A bridge from the ring's edge at slab i to the rim: a slab between two trusses, walled with grey mesh. crown: how much higher the
    trusses' top bar stands at the middle than at the ends."""
    a = at(i, OUT, 0); b = np.array([*(float(x) for x in fwd(*end)), DECK + rise]); e = b - a; T = np.array([e[1], -e[0], 0.]); T /= np.linalg.norm(T); w = 1.05; steel, wall = p(STEEL, DARK), p(MESH, DARK)
    q = lambda t, s, z, o=0.: a + e * t + T * s * (w + o) + UP * z
    solid(p(SLAB[0], DARK), [[a + e * t + T * s + UP * z for s, z in ((-w, -.15), (w, -.15), (w, 0), (-w, 0))] for t in (0, 1)])
    top = lambda t: HEAD + crown * (1 - abs(2 * t - 1)); out = lambda z: .06 + .2 * z / HEAD
    for s in (-1, 1):
        for c, d in ((0, .5), (.5, 1)) if crown else ((0, 1),): steel.beam(q(c, s, top(c), out(top(c))), q(d, s, top(d), out(top(d))), UP, .14, .14)
        steel.beam(q(0, s, -.2, .06), q(1, s, -.2, .06), UP, .3, .14)
        solid(wall, [[q(t, s, z, o) for o, z in ((.0, .05), (.04, .05), (.04 + .18 * .9, 1.95), (.18 * .9, 1.95))] for t in (0, 1)])
        for k in range(bays + 1):
            t = k / bays; steel.beam(q(t, s, -.2, .1), q(t, s, top(t), out(top(t))), e / np.linalg.norm(e), .1, .1)
            if k < bays:
                u = (k + 1) / bays; lo, hi = (u, t) if t >= .5 - 1e-6 else (t, u); steel.beam(q(lo, s, -.1, .1), q(hi, s, top(hi) - .05, out(top(hi))), e / np.linalg.norm(e), .08, .08)      # each leans in toward the middle


def deck_level(way, p):
    """The walkway's height along the three ways the model draws, for the people on them; None for any other."""
    if way == RING_WAY: return np.full(len(p), DECK)
    if way not in (WEST_WAY, NORTH_WAY): return None
    end, rise = (WEST_END, 0.) if way == WEST_WAY else (NORTH_END, NORTH_RISE); e = np.array([float(x) for x in fwd(*end)]); L = np.linalg.norm(e - O) - OUT
    return DECK + rise * np.clip(1 - np.hypot(*(np.asarray(p, 'f8')[:, :2] - e).T) / L, 0, 1)


def brickpit_ring():
    p = Paint(1.3); legs(p); deck(p); screen(p); balustrade(p); roofs(p); box(p, *BOX_OUT, False); box(p, *BOX_IN, True)
    bridge(p, 0, NORTH_END, NORTH_RISE, 20, 0.); bridge(p, 306, WEST_END, 0., 10, 1.25)
    return p.models('Brickpit Ring', 'Bridge')
