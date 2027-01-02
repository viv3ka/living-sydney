"""Polly Woodside, in Duke & Orr's Dry Dock at South Wharf: the three-masted iron barque that Workman, Clark & Co launched at Belfast on
7 November 1885. She carried coal out to South America and nitrate and wheat home, sailed in the New Zealand trade as the Rona, was cut down
to a coal hulk in 1923, and was given back her masts and her name by the National Trust's volunteers, who worked some 60,000 hours on her.

She lies with her bow to the river, painted as a merchantman: red below, grey above, a white band of painted gunports, black bulwarks. Fore and
main masts cross five yards each, course, lower and upper topsail, topgallant and royal; the mizzen carries a boom alone. Masts and yards
are brown, white where one mast is doubled on the next and at the ends of every spar. A white net hangs under the bowsprit.

Sources, and what each gave:
  City of Melbourne 3D Point Cloud 2018 (CC BY 4.0): where she lies and which way she heads; her length on deck, 66 m, and beam, 9.2 m; the
    sheer of her rail (5.2 m AHD amidships, 7.2 at the bow, 5.9 at the stern); the forecastle and the poop, the deckhouses, the gangways, the
    lower end of the bowsprit and its slope; the fore and main masts' places and the height of their lowest yards. Good to 0.25 m.
  Wikipedia (from the heritage registers): hull 192.2 ft (58.6 m) between perpendiculars and 30.15 ft (9.19 m) in the beam.
  Photographs on Wikimedia Commons: "Polly Woodside S Melbourne 12-07-2016", whose camera was solved against the surveyed hull: every level up
    the masts, the yards' lengths and the bowsprit's end, good to about a metre at the mastheads. "Polly-Woodside-3" (broadside): the same
    levels again, the ports and the bands of paint. "Polly-Woodside-5": the stern, its lettering, the mizzen. "Melbourne - Flickr -
    odako1 (2)" and "Polly Woodside (21371129260)": the bow, its name, the net, the figurehead. "PXL 20241003 030358039 Polly Woodside"
    (two, 2024): the boat on its skids, the poop's rails and awning. Only measurements and colours were taken.

Estimated: the hull below the water and its lines between the surveyed rail and the waterline; the mizzen's place, to a metre; the fittings on deck,
which are of the right kind and in the right part of the ship; the figurehead, a woman in white, whose face and dress no photograph found shows closely;
how she is lit at night, which no photograph found shows, so she is left dark. Left out: most of the running rigging.
"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from cities.classical import Frame
from cities.painted import Paint, DARK
from cities.sydney_landmarks import UP, wind_outward

# the ship's own frame: a forward from amidships, b to starboard, z metres AHD; the cloud's rails are the same distance either side of it
PLACE = (144.95337825, -37.82468382, 303.5)
RED, GREY, BLACK, WHITE, LETTER = '#553a3a', '#97a9ad', '#1d1e22', '#e9e7df', '#f0eee6'
SPAR, MAST, CAP, TAR, ROPE, CANVAS = '#b87a55', '#a76545', '#eceae2', '#2b2724', '#c9bfa8', '#d5cebd'
PLANK, HOUSE, ROOF, DOOR, TARP, AWNING, BRASS = '#b39a7a', '#e6e3d8', '#8c8f8c', '#6d3f2c', '#5d6b58', '#d9d2b8', '#b08d4a'
WATER = .1

_c = lambda pts: PchipInterpolator(*np.array(pts, 'f8').T)
RAIL = _c([(-34.5, 5.95), (-28, 5.65), (-20, 5.35), (-10, 5.18), (-3, 5.15), (6, 5.3), (14, 5.72), (21, 6.2), (27, 6.75), (33, 7.35)])
AFT = _c([(-3, -27.3), (.1, -27.5), (1.5, -28.2), (2.8, -30.2), (3.9, -33.1), (4.6, -34.1), (6, -34.5)])          # where the hull ends at each level
FORE = _c([(-3, 30.0), (.1, 30.6), (2.6, 30.8), (4.5, 31.1), (5.6, 31.6), (6.5, 32.3), (7.4, 33.2)])
# half her breadth, at the waterline and at the rail, by how far along from stern to stem
LOW = _c([(0, .1), (.05, .75), (.12, 2.1), (.2, 3.4), (.3, 4.25), (.42, 4.5), (.62, 4.5), (.74, 4.0), (.84, 2.85), (.92, 1.5), (.97, .6), (1, .08)])
HIGH = _c([(0, .25), (.004, 1.1), (.015, 1.9), (.04, 2.75), (.09, 3.5), (.17, 4.1), (.27, 4.5), (.4, 4.62), (.58, 4.6), (.7, 4.42), (.8, 3.95), (.88, 3.1), (.94, 2.0), (.98, .95), (1, .09)])
UNDER = _c([(-2.8, .5), (-1.6, .88), (.1, 1)])
T = np.r_[0, .004, .015, .04, np.linspace(.085, .9, 21), .92, .937, .953, .967, .979, .99, 1.]


def half(a, z):
    """Half the hull's breadth at a along it and at level z."""
    n = float(np.clip((a - AFT(z)) / (FORE(z) - AFT(z)), 0, 1)); lo, hi = float(LOW(n)), float(HIGH(n))
    if z <= WATER: return lo * float(UNDER(max(z, -2.8)))
    k = min(1, (z - WATER) / (float(RAIL(a)) - WATER)); return lo + (hi - lo) * k ** (1.0 if n > .5 else 1.25)


def along(t, z):
    """The point a fraction t from stern to stem at the level z(a): (a, half breadth, z)."""
    a = -30 + 62 * t
    for _ in range(4): q = float(z(a)); a = float(AFT(q) + t * (FORE(q) - AFT(q)))
    q = float(z(a)); return a, half(a, q), q


class Ship(Frame):
    def at(s, a, b, z): return s.O + s.A * a + s.B * b + UP * z
    def quads(s, m, rows, ring=False):
        """A closed solid from rows of (a, b, z), all of one length, each joined to the next and the last to the first; every row's ends are capped."""
        r = [np.array([s.at(*p) for p in row]) for row in rows]; n, k = len(r), len(r[0]); v = np.concatenate(r); f = []
        for i in range(n):
            j = (i + 1) % n
            for c in range(k if ring else k - 1): d = (c + 1) % k; f += [(i * k + c, j * k + c, j * k + d), (i * k + c, j * k + d, i * k + d)]
        if not ring:
            for c in (0, k - 1): f += [(c, i * k + c, (i + 1) * k + c) for i in range(1, n - 1)]
        m.add(v, wind_outward(v, np.array(f)))
    def band(s, m, lo, hi, out=0.0, cut=T):
        """The hull between the levels lo(a) and hi(a), solid, `out` metres proud of its side."""
        L, H = [along(t, lo) for t in cut], [along(t, hi) for t in cut]
        s.quads(m, [[(a, e * (b + out), z) for a, b, z in q] for q, e in ((L, 1), (H, 1), (H, -1), (L, -1))])
    def wall(s, *k, **w): return Frame.wall(s, *k, **w)
    def bulwark(s, m, lo, hi, thick, cut=T, out=0.0):
        """The side alone between two levels, `thick` metres through, open to the sky."""
        def loop(z, d):
            q = [along(t, z) for t in cut]; q = [(min(max(a, q[0][0] + d), q[-1][0] - d), max(b - d, .02), h) for a, b, h in q]
            return q + [(a, -b, h) for a, b, h in q[::-1]]
        s.quads(m, [loop(lo, -out), loop(hi, -out), loop(hi, thick), loop(lo, thick)], ring=True)
    def deck(s, m, a0, a1, z, inset, thick=.1, n=12):
        """Planking from a0 to a1 at the level z(a)."""
        A = np.linspace(a0, a1, n); B = [max(.05, half(a, float(z(a))) - inset) for a in A]
        s.quads(m, [[(a, e * b, float(z(a)) + d) for a, b in zip(A, B)] for e, d in ((1, -thick), (1, 0), (-1, 0), (-1, -thick))])
    def tube(s, m, p, q, r0, r1=None, n=3):
        """A round bar from p to q, (a, b, z) each, with n sides. A rope is laid in lengths short enough (under 6.4 m, and
        under .8 m across or up) for lod.py to drop from two kilometres: whole, her rigging would stand there as a black web."""
        r1 = r0 if r1 is None else r1; L = math.dist(p, q); k = math.ceil(max(L / 6.2, min(math.dist(p[:2], q[:2]), abs(q[2] - p[2])) / .7))
        if r0 < .05 and n < 5 and k > 1:
            w = [[x + (y - x) * i / k for x, y in zip(p, q)] for i in range(k + 1)]
            for a, b in zip(w, w[1:]): s.tube(m, a, b, r0, r0, n)
            return
        p, q = s.at(*p), s.at(*q); e = (q - p) / np.linalg.norm(q - p)
        x = np.cross(e, UP if abs(e[2]) < .9 else s.A); x /= np.linalg.norm(x); y = np.cross(e, x); t = np.arange(n) * 2 * math.pi / n
        c = np.cos(t)[:, None] * x + np.sin(t)[:, None] * y; i = np.arange(n); j = (i + 1) % n
        v = np.concatenate([p + c * r0, q + c * r1]); f = np.column_stack([i, j, n + j, i, n + j, n + i]).reshape(-1, 3)
        f = np.concatenate([f, [(0, k + 1, k) for k in range(1, n - 1)], [(n, n + k, n + k + 1) for k in range(1, n - 1)]]); m.add(v, f)
    def turned(s, m, pts, n=8):
        """One solid through rings of (a, b, z, radius along a, radius along b), lowest first."""
        t = np.arange(n) * 2 * math.pi / n
        s.quads(m, [[(a + ra * math.cos(q), b + rb * math.sin(q), z) for a, b, z, ra, rb in pts] for q in t])
    def heart(s, m, p, q, r):
        """A square bar inside a spar, out of sight, for its form at two kilometres: one long plain solid, which lod.py keeps."""
        s.tube(m, p, q, r, r, 4)
    def line(s, m, p, q, r=.028, sag=0.0, n=5):
        """A rope, hanging `sag` metres at its middle."""
        if not sag: return s.tube(m, p, q, r)
        p, q = np.array(p, 'f8'), np.array(q, 'f8'); w = [p + (q - p) * u - [0, 0, 4 * sag * u * (1 - u)] for u in np.linspace(0, 1, n + 1)]
        for a, b in zip(w, w[1:]): s.tube(m, a, b, r)
    def box(s, m, a0, a1, b0, b1, z0, z1): s.block(m, (b0, b1, a0, a1), z0, z1)


# the letters of her name, as strokes on a grid 4 wide and 6 high
GLYPH = {'P': [(0, 0, 0, 6), (0, 6, 3.4, 6), (3.4, 6, 3.4, 3), (3.4, 3, 0, 3)], 'O': [(0, 0, 0, 6), (0, 6, 3.6, 6), (3.6, 6, 3.6, 0), (3.6, 0, 0, 0)],
         'L': [(0, 6, 0, 0), (0, 0, 3.2, 0)], 'Y': [(0, 6, 1.8, 3), (3.6, 6, 1.8, 3), (1.8, 3, 1.8, 0)], 'W': [(0, 6, 1, 0), (1, 0, 2, 4.4), (2, 4.4, 3, 0), (3, 0, 4, 6)],
         'D': [(0, 0, 0, 6), (0, 6, 2.4, 6), (2.4, 6, 3.5, 4.6), (3.5, 4.6, 3.5, 1.4), (3.5, 1.4, 2.4, 0), (2.4, 0, 0, 0)], 'I': [(1, 0, 1, 6)],
         'S': [(3.3, 6, 0, 6), (0, 6, 0, 3), (0, 3, 3.3, 3), (3.3, 3, 3.3, 0), (3.3, 0, 0, 0)], 'E': [(0, 0, 0, 6), (0, 6, 3.2, 6), (0, 3, 2.7, 3), (0, 0, 3.2, 0)],
         'B': [(0, 0, 0, 6), (0, 6, 2.9, 6), (2.9, 6, 2.9, 3), (0, 3, 3.4, 3), (3.4, 3, 3.4, 0), (3.4, 0, 0, 0)], 'F': [(0, 0, 0, 6), (0, 6, 3.2, 6), (0, 3, 2.7, 3)],
         'A': [(0, 0, 1.8, 6), (1.8, 6, 3.6, 0), (.7, 2.2, 2.9, 2.2)], 'T': [(0, 6, 3.6, 6), (1.8, 6, 1.8, 0)]}
WIDE = {'I': 2.0, ' ': 2.6, 'W': 4.2}


def gangway(p):
    """The height of her gangways at points (east, north) along them, for the walkers' network (cities/melbourne.py)."""
    S = Ship(*PLACE); return np.interp(np.abs((np.asarray(p, 'f8')[:, :2] - S.O[:2]) @ S.B[:2]), [4.5, 13.3], [5.45, 2.75])


def polly_woodside():
    S = Ship(*PLACE); p = Paint(seen=1.3); c = lambda k: p(k, DARK)
    red, grey, black, white, spar, mast, cap, tar, rope = (c(k) for k in (RED, GREY, BLACK, WHITE, SPAR, MAST, CAP, TAR, ROPE))
    lowest, boot = (lambda a: -2.8), (lambda a: 1.0 + .004 * (a + 3) * (a > -3))
    band0 = _c([(-34.5, 3.75), (-20, 2.85), (-3, 2.6), (14, 3.0), (33, 4.55)]); band1 = _c([(-34.5, 3.83), (-31.5, 3.9), (-27, 3.98), (-20, 3.9), (-3, 3.65), (14, 4.15), (33, 6.0)])
    main = lambda a: float(RAIL(a)) - 1.1; POOP, HEAD = -20.9, 19.6                    # the main deck, and where the raised decks begin
    # ---- the hull, a solid for each colour; the bulwarks stand up round the decks
    S.band(red, lowest, lambda a: -1.0); S.band(red, lambda a: -1.0, boot); waist = lambda a: (boot(a) + float(band0(a))) / 2; S.band(grey, boot, waist); S.band(grey, waist, band0); S.band(white, band0, band1); S.band(black, band1, main)
    S.bulwark(black, main, RAIL, .16); S.bulwark(black, lambda a: float(band0(a)) - .05, lambda a: float(band0(a)) + .05, .3, out=.05)
    S.bulwark(c('#5b4a3c'), RAIL, lambda a: float(RAIL(a)) + .09, .3, out=.04)           # the rail along the top
    S.deck(c(PLANK), POOP, HEAD, lambda a: main(a) + .09, .2, n=16)
    for a0, a1 in ((-34.0, POOP), (HEAD, 32.3)): S.deck(c(PLANK), a0, a1, lambda a: float(RAIL(a)) + .04, .3, .18)
    for a, d in ((POOP, 1), (HEAD, -1)):                                                 # the fronts of the raised decks
        w, z0, z1 = half(a, float(RAIL(a))) - .2, main(a), float(RAIL(a)) - .12; S.box(c(HOUSE), a - .08, a + .08, -w, w, z0, z1)
        for e in (-1, 1): S.box(c(DOOR), a + d * .06, a + d * .16, e * 1.9 - .42, e * 1.9 + .42, z0 + .12, z1 - .1)
    def plate(m, a0, a1, z0, z1, e, out=.07):
        """A flat piece laid on the hull's side: a port, a letter's stroke."""
        q = [(a, e * (half(a, z) + o), z) for o in (-.1, out) for a, z in ((a0, z0(a0)), (a1, z0(a1)), (a1, z1(a1)), (a0, z1(a0)))]
        v = np.array([S.at(*t) for t in q]); m.add(v, wind_outward(v, np.array([(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])))
    for e in (-1, 1):
        for a in np.arange(-25.75, 28, 4.45): plate(black, a - .55, a + .55, lambda x: float(band0(x)) + .1, lambda x: float(band1(x)) - .0, e, .05)
    # ---- her name, on both bows and across the stern over her port
    def write(text, h, put):
        u = 0; k = h / 6
        for ch in text:
            for x0, y0, x1, y1 in GLYPH.get(ch, ()): put((u + x0) * k, y0 * k, (u + x1) * k, y1 * k)
            u += WIDE.get(ch, 3.6) + 1.5
        return u * k
    size = lambda text, h: sum(WIDE.get(ch, 3.6) + 1.5 for ch in text) * h / 6 - 1.5 * h / 6
    def bow(e):
        n = size('POLLY WOODSIDE', .34); a0 = 29.6 if e < 0 else 29.6 - n                      # read from forward on the port side, from aft on the starboard
        def put(x0, y0, x1, y1):
            q = []
            for x, y in ((x0, y0), (x1, y1)):
                a = a0 - x if e < 0 else a0 + x; z = float(RAIL(a)) - .86 + y; q.append((a, e * (half(a, z) + .05), z))
            S.tube(c(LETTER), q[0], q[1], .038, n=4)
        write('POLLY WOODSIDE', .34, put)
    bow(-1); bow(1)
    def stern(text, h, top):
        n = size(text, h)
        def put(x0, y0, x1, y1):                                                               # on the round of the counter, read from astern: starboard is to the right
            q = []
            for x, y in ((x0, y0), (x1, y1)):
                b = x - n / 2; z = top + y; A = np.linspace(-34.6, -29, 90); w = np.array([half(a, z) if a > AFT(z) else 0 for a in A]); a = float(A[np.argmax(w >= abs(b))]); q.append((a - .05, b, z))
            S.tube(c(LETTER), q[0], q[1], .035, n=4)
        write(text, h, put)
    stern('POLLY WOODSIDE', .27, 5.36); stern('BELFAST', .22, 4.95)
    # ---- rails on the raised decks
    def rails(cut, h=.95, every=2):
        q = [along(t, RAIL) for t in cut]
        for e in (-1, 1):
            r = [(a, e * max(b - .12, .05), z + .06) for a, b, z in q]
            for i, (a, b, z) in enumerate(r):
                if i % every == 0: S.tube(white, (a, b, z), (a, b, z + h), .032, n=4)
            for u in (.5, 1.): [S.tube(white, (*x[:2], x[2] + h * u), (*y[:2], y[2] + h * u), .024) for x, y in zip(r, r[1:])]
    rails(np.r_[0, .006, .02, .05, np.linspace(.08, .2, 7)], 1.0, 1); rails(np.linspace(.79, .965, 8), .9, 1)
    for a, w in ((POOP + .15, 3.7), (HEAD - .05, 3.8)):                                       # and across the breaks of the decks, with a gap for the ladders
        z = float(RAIL(a)) + .06
        for u in (.5, 1.): [S.tube(white, (a, e * 1.2, z + .95 * u), (a, e * w, z + .95 * u), .024) for e in (-1, 1)]
        for b in (1.2, 2.4): [S.tube(white, (a, e * b, z), (a, e * b, z + .95), .032, n=4) for e in (-1, 1)]
    # ---- what stands on deck
    def house(a0, a1, w, h, ports):
        z = main((a0 + a1) / 2); S.box(c(HOUSE), a0, a1, -w, w, z - .25, z + h); S.box(c(ROOF), a0 - .15, a1 + .15, -w - .15, w + .15, z + h, z + h + .12)
        for e in (-1, 1):
            for a in np.linspace(a0 + 1, a1 - 1, ports): S.turned(black, [(a, e * (w + .03), z + h * .62 + d, r, .05) for d, r in ((-.2, .03), (-.12, .17), (0, .21), (.12, .17), (.2, .03))], 6)
            S.box(c(DOOR), a0 - .06, a0 + .05, e * w * .5 - .36, e * w * .5 + .36, z + .1, z + h - .15)
    house(3.6, 10.9, 2.35, 1.95, 4); house(-15.6, -10.0, 1.9, 1.75, 3)
    for a0, a1, w in ((-5.2, -.4, 1.7), (13.9, 16.6, 1.2)):                                    # the hatches, battened down under canvas
        z = main((a0 + a1) / 2); S.box(c(HOUSE), a0, a1, -w, w, z - .2, z + .5); S.box(c(TARP), a0 - .06, a1 + .06, -w - .06, w + .06, z + .4, z + .62)
    def boat(a0, a1, b, z, m, cover):
        """A double-ended ship's boat, covered."""
        t = np.linspace(0, 1, 9); w = .95 * np.sin(np.pi * np.clip(t, .02, .98)) ** .6; A = a0 + (a1 - a0) * t; up = .28 * (2 * t - 1) ** 2
        S.quads(m, [[(a, b + x * k, z + d + y) for a, k, y in zip(A, w, up)] for x, d in ((1, .95), (.8, .4), (.12, 0), (-.12, 0), (-.8, .4), (-1, .95))])
        S.quads(cover, [[(a, b + x * k, z + d + y) for a, k, y in zip(A, w * 1.04, up)] for x, d in ((1, .9), (1, 1.0), (.0, 1.22), (-1, 1.0), (-1, .9))])
    boat(-18.6, -11.6, -3.35, 5.15, white, c(TARP))
    for a in (-17.2, -13.0):
        S.box(white, a - .09, a + .09, -4.5, -2.1, 4.96, 5.15)
        S.box(white, a - .08, a + .08, -2.35, -2.15, 4.1, 5.0)
        k = [(a, -4.55, 5.1), (a, -4.6, 6.9), (a, -4.35, 7.35), (a, -3.9, 7.5), (a, -3.45, 7.35)]                      # the davits' crooks
        for x, y in zip(k, k[1:]): S.tube(white, x, y, .07, n=5)
    z = float(RAIL(-27)) + .1
    S.box(c(DOOR), -25.6, -23.6, -.9, .9, z - .1, z + .75); S.box(c(HOUSE), -25.7, -23.5, -1, 1, z + .75, z + .87)          # the saloon's skylight
    S.turned(c(BRASS), [(-27.4, 0, z - .1, .22, .22), (-27.4, 0, z + .9, .2, .2), (-27.4, 0, z + 1.1, .26, .26), (-27.4, 0, z + 1.35, .08, .08)])        # the binnacle
    w = [(-29.35, .72 * math.sin(t), z + .95 + .72 * math.cos(t)) for t in np.arange(8) * math.pi / 4]                     # the wheel
    for i in range(8): S.tube(c(DOOR), w[i], w[(i + 1) % 8], .05, n=4); S.tube(c(DOOR), (-29.35, 0, z + .95), [x + (x - y) * .25 for x, y in zip(w[i], (-29.35, 0, z + .95))], .03)
    S.box(c(DOOR), -30.6, -29.45, -.35, .35, z - .1, z + 1.0)
    z = float(RAIL(25)) + .05; S.turned(c('#3a3c3e'), [(24.6, 0, z - .1, .55, .55), (24.6, 0, z + .15, .5, .5), (24.6, 0, z + .5, .3, .3), (24.6, 0, z + .85, .42, .42), (24.6, 0, z + 1.0, .36, .36)])     # the capstan
    S.quads(c(AWNING), [[(a, b, 7.95 - .2 * abs(b) ** 1.2 / 2 + d + .12 * math.cos((a + 22) * 2.1) ** 2) for a in np.linspace(-32.8, -22, 9)] for b, d in ((-2.9, 0), (0, 0), (2.9, 0), (2.9, -.06), (0, -.06), (-2.9, -.06))])       # the awning, over the boom
    for a in (-32.8, -29.2, -25.6, -22): [S.tube(white, (a, e * min(2.85, half(a, float(RAIL(a))) - .15), float(RAIL(a))), (a, e * 2.85, 7.3), .035, n=4) for e in (-1, 1)]
    # ---- the bowsprit, its net, and the woman under it
    spr = lambda a: 7.35 + (a - 31.0) * .315
    S.tube(spar, (28.6, 0, spr(28.6)), (44.1, 0, spr(44.1)), .33, .2, 10); S.tube(cap, (44.1, 0, spr(44.1)), (45.6, 0, spr(45.6)), .2, .15, 8)
    for a in (34.5, 38.2, 42.0, 44.1): S.tube(tar, (a - .08, 0, spr(a - .08)), (a + .08, 0, spr(a + .08)), .37 - (a - 34) * .012, None, 10)
    S.tube(cap, (38.3, 0, spr(38.3) - .2), (39.0, 0, spr(38.3) - 2.6), .09, .06, 6)                                        # the dolphin striker
    for q0, q1 in (((31.3, 0, 4.9), (38.95, 0, spr(38.3) - 2.5)), ((38.95, 0, spr(38.3) - 2.5), (44.1, 0, spr(44.1) - .15)), ((31.0, 0, 3.4), (37.9, 0, spr(37.9) - .2))): S.tube(cap, q0, q1, .045, n=4)
    edge = lambda u, e: (32.6 + 11.3 * u, e * (1.75 - 1.5 * u), spr(32.6 + 11.3 * u) + .75 - .55 * u); keel = lambda u: (32.6 + 11.3 * u, 0, spr(32.6 + 11.3 * u) - .95 + .7 * u)
    def net(u, x, e): h, k = np.array(edge(u, e)), np.array(keel(u)); q = k + (h - k) * x; q[2] -= .32 * (1 - u) * math.sin(math.pi * x); return q           # hung slack from its ropes to under the spar
    N, R = 16, 4
    for e in (-1, 1):
        for i in range(N): S.tube(cap, edge(i / N, e), edge((i + 1) / N, e), .025)
        for i in range(N):
            for j in range(R): S.tube(cap, net(i / N, j / R, e), net((i + 1) / N, (j + 1) / R, e), .014); S.tube(cap, net(i / N, (j + 1) / R, e), net((i + 1) / N, j / R, e), .014)
        w = half(30.4, 7.0); S.line(cap, (30.0, e * w, 7.0), edge(0, e), .03); S.line(cap, edge(0, e), (30.6, e * 1.1, 7.9), .025)
        S.quads(c(WHITE), [[(a, e * b, z0 + d) for a, b, z0 in ((30.3, half(30.3, 6.2) + .05, 6.15), (31.2, half(31.2, 6.3) + .07, 6.3), (32.0, .42, 6.45), (33.0, .2, 6.75))] for b_, d in ((0, 0), (0, .42))]
                + [[(a, e * b, z0 + d) for a, b, z0 in ((30.3, half(30.3, 6.2) - .1, 6.15), (31.2, half(31.2, 6.3) - .1, 6.3), (32.0, .2, 6.45), (33.0, .05, 6.75))] for d in (.42, 0)])        # the trailboards
    F = [(32.35, 5.35, .26, .3), (32.7, 5.75, .36, .38), (32.95, 6.15, .33, .33), (33.15, 6.45, .22, .25), (33.3, 6.72, .26, .33), (33.42, 6.95, .22, .36), (33.5, 7.06, .1, .13), (33.54, 7.15, .15, .15), (33.58, 7.3, .18, .18), (33.55, 7.44, .1, .11)]
    S.turned(white, [(a, 0, z, ra, rb) for a, z, ra, rb in F], 10)                            # skirt, waist, shoulders and head, leaning out with the stem
    for e in (-1, 1): S.tube(white, (33.4, e * .33, 6.92), (33.5, e * .42, 6.5), .09, .07, 6); S.tube(white, (33.5, e * .42, 6.5), (33.66, e * .12, 6.62), .07, .05, 6)
    for e in (-1, 1):                                                                          # hawse pipes, catheads, anchors and a bight of chain
        a, z = 28.9, 5.2; b = half(a, z); S.turned(black, [(a, e * (b + .02), z + d, r, .1) for d, r in ((-.34, .05), (-.24, .24), (0, .34), (.24, .24), (.34, .05))], 8)
        a = 25.6; b = half(a, float(RAIL(a))); S.tube(black, (a - .2, e * (b - .6), float(RAIL(a)) + .1), (a + .3, e * (b + 1.0), float(RAIL(a)) + .35), .13, .11, 4)
        y = e * (b + .75); x = a + .25; S.tube(black, (x, y, float(RAIL(a)) + .3), (x, y, 4.75), .07, n=5); S.tube(black, (x - .75, y, 6.1), (x + .75, y, 6.1), .05, n=4)
        for d in (-1, 1): S.tube(black, (x, y, 4.75), (x + d * .55, y, 5.15), .08, .05, 4)
        S.line(tar, (28.9, e * (half(28.9, 5.2) + .1), 5.0), (x, y, 6.2), .045, .75, 6)
    # ---- the masts, each of two poles doubled on the one below, and the yards
    FOREM, MAINM, MIZ = 12.0, -7.0, -19.8; lean = .014                                        # they rake aft a little
    at = lambda a, z, f=0.0: (a + f - lean * (z - 5), 0, z)
    def pole(m, a, f, z0, z1, r0, r1, n=10): S.tube(m, at(a, z0, f), at(a, z1, f), r0, r1, n)
    def top(a, z, w, l):
        """A platform on its brackets, round in front."""
        k = at(a, z); q = [(k[0] - l * .5, -w), (k[0] - l * .5, w)] + [(k[0] - l * .1 + l * .62 * math.cos(t), w * math.sin(t)) for t in np.linspace(math.pi / 2, -math.pi / 2, 9)]
        S.quads(cap, [[(x, y, z + d) for d in (-.07, .07)] for x, y in q])
        for e in (-1, 1): S.tube(cap, at(a, z - 1.1), (k[0], e * w * .8, z - .08), .07, n=4)
    def trees(a, z, w):
        k = at(a, z)[0]; [S.box(cap, k + d - .07, k + d + .07, -w, w, z - .07, z + .07) for d in (-.35, .55)]; [S.box(cap, k - .6, k + .8, e * .28 - .07, e * .28 + .07, z - .19, z - .05) for e in (-1, 1)]
    LEVEL = dict(course=(15.0, 11.8, .235), lower=(20.2, 10.1, .2), upper=(21.45, 9.35, .19), gallant=(29.9, 6.9, .15), royal=(34.2, 5.2, .115))
    def square(a):
        """A mast with its five yards."""
        for m, f, z0, z1, r in ((mast, 0, 3.7, 16.4, .2), (cap, 0, 16.6, 20.6, .2), (mast, .5, 16.8, 29.6, .1), (mast, .9, 27.1, 37.8, .07)): S.heart(m, at(a, z0, f), at(a, z1, f), r)
        pole(mast, a, 0, 3.6, 16.5, .34, .31, 12); pole(cap, a, 0, 16.5, 20.7, .31, .26, 12); pole(cap, a, .5, 16.7, 20.9, .22, .22, 8); pole(mast, a, .5, 20.9, 26.9, .22, .18, 8); pole(cap, a, .5, 26.9, 29.7, .18, .15, 8)
        pole(cap, a, .9, 27.0, 29.8, .14, .14, 8); pole(mast, a, .9, 29.8, 37.9, .14, .09, 8); pole(cap, a, .9, 37.9, 39.3, .09, .05, 6); pole(tar, a, .9, 37.8, 38.0, .13, .13, 8)
        top(a, 16.75, 1.75, 2.6); trees(a, 27.1, 1.45)
        for z, f in ((20.75, .25), (29.75, .7)): k = at(a, z, f); S.box(cap, k[0] - .55, k[0] + .5, -.3, .3, z - .12, z + .12)
        for name, (z, L, r) in LEVEL.items():
            x = at(a, z, {'course': .75, 'lower': .78, 'upper': 1.0, 'gallant': 1.3, 'royal': 1.2}[name])[0]; t = min(1.35, L * .13); S.heart(spar, (x, t - L, z), (x, L - t, z), r * .45)
            for e in (-1, 1):
                S.tube(spar, (x, 0, z), (x, e * L * .45, z), r, r * .88, 8); S.tube(spar, (x, e * L * .45, z), (x, e * (L - t), z), r * .88, r * .56, 8); S.tube(cap, (x, e * (L - t), z), (x, e * L, z), r * .6, r * .42, 8)
                S.line(tar, (x - .1, e * (L - t), z), (x - .1, e * .5, z), .02, .75 if L > 8 else .5, 5)                                                      # the foot rope
                S.line(tar, (x, e * (L - t), z + .1), at(a, {'course': 20.7, 'lower': 20.7, 'upper': 27.1, 'gallant': 34.0, 'royal': 37.8}[name], .5), .02)               # the lift
            S.box(tar, x - .3, x + .18, -.2, .2, z - .2, z + .2)
    square(FOREM); square(MAINM)
    x = at(FOREM, 15, .75)[0]; t = np.linspace(-1, 1, 23); lump = .24 + .07 * np.sin(t * 19) * np.cos(t * 7) + .1 * (1 - np.abs(t))                                     # the one sail bent, furled along the top of the fore course yard
    S.quads(c(CANVAS), [[(x + .05 + k * math.cos(q), 10.5 * u, 15.26 + k * math.sin(q) * (1 if abs(u) < .96 else 1.5) - .28 * (abs(u) > .97)) for u, k in zip(t, lump)] for q in np.arange(7) * 2 * math.pi / 7])
    S.heart(mast, at(MIZ, 3.7), at(MIZ, 14.1), .17); S.heart(cap, at(MIZ, 11.0), at(MIZ, 18.5), .13); S.heart(mast, at(MIZ, 15.7, .42), at(MIZ, 29.6, .42), .08); S.heart(spar, (28.8, 0, spr(28.8)), (44.0, 0, spr(44.0)), .15)
    pole(mast, MIZ, 0, 3.6, 14.2, .29, .26, 10); pole(cap, MIZ, 0, 14.2, 18.6, .26, .2, 10); pole(cap, MIZ, .42, 15.6, 18.8, .17, .17, 8); pole(mast, MIZ, .42, 18.8, 29.7, .17, .1, 8); pole(cap, MIZ, .42, 29.7, 31.0, .1, .05, 6); pole(tar, MIZ, .42, 29.55, 29.75, .14, .14, 8)
    trees(MIZ, 15.7, 1.35); k = at(MIZ, 18.65, .2); S.box(cap, k[0] - .45, k[0] + .42, -.25, .25, 18.55, 18.77)
    S.tube(spar, (MIZ - .4, 0, 8.05), (-32.4, 0, 8.45), .17, .12, 8); S.tube(cap, (-32.4, 0, 8.45), (-33.4, 0, 8.48), .12, .09, 6); S.line(rope, (-32.6, 0, 8.55), at(MIZ, 18.6), .022)
    # ---- the standing rigging: shrouds with their ratlines, backstays, and the stays that lead forward
    def shrouds(a, z, n, step, t0, t1, w=None, foot=None, rows=12, aft=.5):
        """n shrouds a side from the mast at z down to the rail, or to a platform's edge w out at `foot`; rungs from level t0 to t1."""
        for e in (-1, 1):
            L = []
            for i in range(n):
                x = a - aft - i * step + (.6 if w else 0); f = (x, e * (half(x, float(RAIL(x))) + .06), float(RAIL(x)) + .12) if w is None else (x, e * w, foot); L.append((np.array(f), np.array(at(a, z)) + [0, e * .12, 0])); S.tube(tar, f, L[-1][1], .03)
                if w is None: S.turned(cap, [(x, f[1], f[2] + d, r, r) for d, r in ((0, .05), (.1, .13), (.3, .13), (.4, .05))], 6); S.turned(cap, [(f[0], f[1] - e * .08, f[2] + d, r, r) for d, r in ((.7, .05), (.8, .12), (.98, .12), (1.08, .05))], 6)
            for q in np.linspace(t0, t1, rows):
                k = [p0 + (p1 - p0) * (q - p0[2]) / (p1[2] - p0[2]) for p0, p1 in L]; S.tube(tar, k[0], k[-1], .02)
    for a in (FOREM, MAINM):
        shrouds(a, 16.6, 5, .85, 7.4, 15.9, rows=17); shrouds(a, 27.0, 3, .75, 17.7, 26.2, 1.65, 16.85, 14); shrouds(a, 34.0, 2, .8, 27.9, 33.0, 1.35, 27.15, 8)
        for z, d in ((26.9, 5.0), (29.6, 5.6), (33.9, 6.2), (37.8, 6.8)): x = a - d; [S.tube(tar, (x, e * (half(x, float(RAIL(x))) + .05), float(RAIL(x)) + .1), at(a, z, .5), .025) for e in (-1, 1)]
    shrouds(MIZ, 15.5, 4, .8, 7.6, 14.8, rows=14); shrouds(MIZ, 29.5, 2, .7, 16.6, 27.0, 1.25, 15.8, 14)
    for z, d in ((18.4, 4.2), (29.4, 4.9)): x = MIZ - d; [S.tube(tar, (x, e * (half(x, float(RAIL(x))) + .05), float(RAIL(x)) + .1), at(MIZ, z, .3), .025) for e in (-1, 1)]
    for p0, z1, m, r in (((31.6, 0, spr(31.6) + .3), 16.6, FOREM, .045), ((34.5, 0, spr(34.5) + .3), 26.9, FOREM, .035), ((38.2, 0, spr(38.2) + .25), 27.2, FOREM, .03), ((42.0, 0, spr(42) + .25), 33.9, FOREM, .028), ((44.1, 0, spr(44.1) + .2), 37.8, FOREM, .028)): S.tube(tar if r > .03 else rope, p0, at(m, z1, .3), r)
    for p0, z1, m, r in (((11.0, 0, main(11) + .1), 16.6, MAINM, .045), (at(FOREM, 16.9), 26.9, MAINM, .035), (at(FOREM, 20.9), 29.6, MAINM, .03), (at(FOREM, 27.2), 33.9, MAINM, .028), (at(FOREM, 33.9), 37.8, MAINM, .025),
                         ((-8.3, 0, main(-8) + .2), 15.5, MIZ, .04), (at(MAINM, 16.9), 18.5, MIZ, .03), (at(MAINM, 20.9), 29.4, MIZ, .028)): S.tube(tar, p0, at(m, z1, .2), r)
    for a, to in ((FOREM, MAINM), (MAINM, MIZ)):                                                # braces, from the yards' ends to the mast behind or the rail
        for name, z in (('course', None), ('lower', 15.6 if to == MIZ else 16.2), ('upper', 17.6), ('gallant', 18.4 if to == MIZ else 26.4), ('royal', 28.5)):
            y, L, _ = LEVEL[name]; x = at(a, y, .8)[0]
            for e in (-1, 1):
                end = (to + 1.5, e * 4.5, float(RAIL(to)) + .1) if z is None else at(to, z); S.tube(rope, (x, e * (L - 1), y - .1), end, .02)
    # ---- her gangways, from the quay up to either rail, and the lines that hold her
    for e, far, z0 in ((1, 13.2, 2.75), (-1, 13.4, 2.75)):
        a0, a1, zt = .45, 2.05, 5.45; near = half(1.2, 5.2) - .1
        S.quads(c('#8d9193'), [[(a, e * b, z + d) for b, z in ((near, zt), (far, z0))] for a, d in ((a0, 0), (a1, 0), (a1, -.16), (a0, -.16))])
        for a in (a0, a1): S.quads(white, [[(a + k, e * b, z + d) for b, z in ((near, zt), (far, z0))] for k, d in ((-.05, .03), (.05, .03), (.05, 1.08), (-.05, 1.08))])
    for a, b, z, x, y in ((31.2, .5, 5.0, 41.6, 11.6), (31.2, -.5, 5.0, 43.0, -13.6), (-33.2, 1.7, 5.5, -43.0, 11.6), (-33.2, -1.7, 5.5, -43.5, -12.6)): S.line(rope, (a, b, z), (x, y, 2.9), .045, 1.1, 8)
    return p.models('Polly Woodside')
