"""The Deanery (lodges.py), in the college's frame: b east, a north, m AHD.

Built in 1935, "shortly" after the Dean married late that year (Fleur-de-Lys, November 1936), or in the first weeks of 1936; its architect was not found.
Three photographs: Trinity College Archives MM 002838, 1937, its whole north front from 150 m (found by the history session; 47 pixels to the metre in its enlargement, scaled from the surveyed ridge and walls,
good to about 0.2 m), and the right edges of Peter Clarke's two of the Gateway Building, 2016 (archello.com, educationsnapshots.com), its east side and roof. They show coursed, rough-faced buff
sandstone, pale dressed windows with stone mullions, an old slate roof, three stacks with pale caps, the east gable and the flat-roofed bay. The 2016 camera, solved from surveyed points, puts the windows
there to about 0.4 m. The rest is the 2018 point cloud, read in slices 1.5 m thick (planes good to about 0.15 m).
  walls     b 13.35 to 24.50, a -114.25 to -101.85, eaves 44.2; on to Tin Alley at a -117.0
  roof      one ridge, north to south, at b 18.90 and 48.45 m, its slopes 37 degrees, with an upright gable at each end: not hipped
  west      a broad cross gable, ridge a -109.05 at 48.05, its south eave at 46.1, its north slope flattening in a sweep to 46.0 at a -105
  east      a smaller slate-hung gable set back to b 23.25, ridge a -108.45 at 47.95, eaves 46.7 at a -110.2 and -106.7, its dark pediment standing out over three white lights (a -109.45 to -107.42, 45.4 to 46.65);
            a flat-roofed bay, b 24.5 to 26.2, a -106.1 to -101.95, its south-east corner canted, with a parapet and pale coping at 44.65 and a mullioned window
  south     two hipped wings to the street (b 13.35 to 17.5 and 20.5 to 24.5; eaves 44.15, ridges 45.2, their outer slopes the main roof's carried on) with a lower lean-to between (44.35 falling to 42.9)
  chimneys  b 15.8 to 16.6, a -105.2 to -104.25; b 16.35 to 17.3, a -111.2 to -110.3; on the north gable b 21.5 to 22.45; tops about 48.95, as in 1937 (the cloud has few points
            on the last and none of them above 48.1, so its top may have been lowered since)
  garage    structure 815046, b 29 to 36, a -117.6 to -111.5, stone, its roof falling from 44.4 at the street to 43.5; its door to the north at b 33.1 to 35.5 (1937)
  wall      pale blockwork along Tin Alley from the house to the garage at 44.05, and on to b 39 at 42.55 (its east end is in Kane Constructions' night picture of the Gateway)
Openings: (1937) and (2016) from the photographs; (cloud) where the cloud has a gap with grey or white points in the buff; (guess) neither, and its size a guess.
  north     four lights in the gable, b 17.55 to 19.9, 45.4 to 46.55; the porch b 17.8 to 19.8 under a flat lintel at 43.4; two lights b 15.05 to 16.25 and one 22.95 to 23.5, 41.9 to 43.4; its slopes end in plain slate, not copings; a slit under the apex, a downpipe at b 22.7, a kneeler at the west gable's foot (1937)
  east      a -116.2, two lights, head 43.25 (2016); -113.8 and -109.2 (cloud; a wattle hides them in the photographs); the bay's (2016); downpipe -112.5 (2016)
  west      ground a -103.4 (cloud); under the gable, above and below (guess: a tree hides it)
  south     a door to the street at b 19.95 (cloud); the street walls otherwise unbroken; gable 18.9 (guess)
"""
from shapely.geometry import Polygon
from shapely.geometry import box as rect
from cities.trinity.lodges_parts import pane, skin, beam
from cities.trinity.lodges_stone import rubble, stack, paints, between


def deanery(k, first=False):
    """first: with its porch open and its garage slated, as in the photograph of 1937, for lodges_past.py."""
    F = k.F; stone, dress, street, slate, cap = k.c('#a18f6c'), k.c('#ddd3bb'), k.c('#dad7ca'), k.c('#7b746f'), k.c('#99928a'); hung, white, black, lead = k.c('#55545a'), k.c('#e6e6e2'), k.c('#333338'), k.c('#c9ccca'); pale = k.c('#d6d5cf'); G = 38.6; S, E = F.wall(0, -114.25, 'S'), F.wall(24.5, 0, 'E')
    tones = paints(k, ('#b5a079', '#ab966d', '#bba681', '#a6916a', '#b19a6f')); holes = {}
    def roof(W, line, d0, d1, t=.16):                                                        # a slope at a time, each of four sides, which the coarser levels keep as it is (lod.py)
        for p, q in zip(line, line[1:]): W.relief(slate, skin((p, q), t), d1, d0)
    # ---- the house: a gabled body and its roof, black gutters at the eaves
    S.box(stone, 13.35, 24.5, G, 44.1, -12.4, 0); S.relief(stone, Polygon([(13.35, 44.1), (24.5, 44.1), (18.9, 48.3)]), 0, -12.4); roof(S, [(13.05, 44.0), (18.9, 48.45), (24.8, 44.0)], -8.2, .12); roof(S, [(13.05, 44.0), (18.9, 48.45), (24.1, 44.53)], -12.52, -8.2); beam(cap, k.P(18.9, -114.37, 48.43), k.P(18.9, -101.73, 48.43), .14, .08)
    F.block(black, (24.72, 24.86, -117.15, -106.05), 43.86, 43.98); F.block(black, (12.98, 13.12, -117.15, -111.75), 43.86, 43.98); F.block(black, (12.98, 13.12, -104.75, -101.8), 43.86, 43.98); E.box(black, -112.56, -112.45, G, 43.9, 0, .12)
    # ---- the cross gables
    W = F.wall(13.35, 0, 'W'); w = lambda q: [(-a, z) for a, z in q]
    W.box(stone, 105.0, 111.4, G, 45.8, -5.6, 0); top = [(-111.4, 46.0), (-109.05, 47.9), (-107.5, 46.9), (-106.3, 46.2), (-105.0, 45.8)]
    for (p, y), (q, z) in zip(top, top[1:]): W.relief(stone, Polygon(w([(p, 45.8), (q, 45.8), (q, z), (p, y)][:4 if z > 45.8 else 2] + [(p, y)] * (z == 45.8))), 0, -5.6)
    W.relief(slate, Polygon(w([(-111.3, 45.75), (-106.1, 45.75), (-109.05, 47.8)])), -.1, -5.5)            # inside the gable: its roof from beyond 6.4 km, where slopes this narrow drop out
    roof(W, w([(-111.7, 45.92), (-109.05, 48.05), (-107.5, 47.05), (-106.3, 46.36), (-104.8, 45.98)]), -5.6, .15); beam(cap, k.P(13.1, -109.05, 48.03), k.P(18.6, -109.05, 48.03), .12, .07)
    R = F.wall(23.1, 0, 'E'); R.relief(hung, Polygon([(-109.95, 44.4), (-106.95, 44.4), (-106.95, 46.72), (-108.45, 47.72), (-109.95, 46.72)]), 0, -4.2); roof(R, [(-110.22, 46.70), (-108.45, 47.95), (-106.68, 46.70)], -4.2, .36, .13); beam(cap, k.P(23.4, -108.45, 47.93), k.P(19.3, -108.45, 47.93), .12, .07)
    at = lambda z, e=1: 18.9 + e * (48.45 - z) / .757                                       # the valleys, in lead: pale lines in 1937
    for g in (-110.22, -106.68): beam(lead, k.P(at(47.95), -108.45, 47.96), k.P(at(46.7), g, 46.71), .1, .05)
    for g, z in ((-111.7, 45.92), (-107.5, 47.05)): beam(lead, k.P(at(48.05, -1), -109.05, 48.06), k.P(at(z, -1), g, z + .01), .1, .05)
    R.relief(hung, Polygon([(-109.95, 46.72), (-106.95, 46.72), (-108.45, 47.76)]), .24, -.05); R.box(black, -110.0, -106.9, 46.66, 46.74, -.05, .26)
    for e in (-1, 1): R.relief(white, Polygon([(-108.45 + e * 1.79, 46.55), (-108.45, 47.79), (-108.45, 47.92), (-108.45 + e * 1.79, 46.68)][::e]), .38, .3)            # the bargeboards
    pane(R, k.gl, white, -109.45, -107.42, 45.42, 46.66, d=.04, posts=(-108.77, -108.10), f=.1)
    # ---- the flat-roofed bay, and the wings and lean-to on Tin Alley
    bay = Polygon([(23.9, -106.1), (25.4, -106.1), (26.2, -105.0), (26.2, -101.85), (23.9, -101.85)]); F.extrude(stone, bay, G, 44.5); F.extrude(cap, bay.buffer(.07, join_style='mitre'), 44.5, 44.66); F.extrude(lead, bay.buffer(-.3, join_style='mitre'), 44.6, 44.69); F.extrude(black, bay.buffer(.06, join_style='mitre').intersection(rect(24.52, -107, 27, -101)), 43.9, 44.0)
    for b0, b1, r, m in ((13.35, 17.5, 14.61, 0), (20.5, 24.5, 23.19, 1)):
        F.block(stone if m else street, (b0, b1, -116.9, -114.22), G, 44.02); F.block(street, (b0 - .02, b1 + .02, -117.02, -116.75), G, 44.02); F.frustum(slate, (20.3 if m else 13.05, 24.8 if m else 17.68, -117.2, -114.2), (r - .05, r + .05, -115.1, -114.2), 44.0, 45.2)
    F.block(street, (17.3, 20.7, -116.95, -114.0), G, 42.85); F.wall(20.6, 0, 'E').relief(slate, Polygon([(-117.15, 42.88), (-117.15, 42.74), (-114.2, 44.2), (-114.2, 44.35)]), 0, -3.2)
    # ---- chimneys
    for q, z0, z1 in (((15.8, 16.6, -105.2, -104.25), 45.0, 48.92), ((16.35, 17.3, -111.2, -110.3), 45.0, 48.96), ((21.5, 22.45, -102.25, -101.78), 44.95, 48.92)):
        F.block(stone, tuple(v + e * .05 for v, e in zip(q, (1, -1, 1, -1))), z0, z1 - .3); stack(F, tones, q, z0, z1 - .34); F.block(dress, q, z1 - .34, z1, .06); F.block(k.dark, tuple(v + e * .2 for v, e in zip(q, (1, -1, .8, -.8))), z1 - .05, z1 + .02)
    # ---- openings: leaded lights between stone mullions, in a dressed surround with a sill
    def win(V, u, w0, w1, hw, n=2, sill=True, on=None):
        holes.setdefault(on, []).append((u - hw - .16, u + hw + .16, w0 - .22, w1 + .18))
        x = [u - hw + 2 * hw * i / n for i in range(n + 1)]; V.box(k.gl, u - hw, u + hw, w0, w1, -.1, .03); V.box(dress, u - hw - .16, u + hw + .16, w1, w1 + .18, -.1, .1)
        for i, v in enumerate(x): h = .09 if 0 < i < n else .1; o = 0 if 0 < i < n else (-.08 if i == 0 else .08); V.box(dress, v + o - h, v + o + h, w0, w1, -.1, .09)
        if sill: V.box(dress, u - hw - .2, u + hw + .2, w0 - .22, w0, -.1, .15)
    N = F.wall(0, -101.85, 'N'); win(N, -18.72, 45.41, 46.54, 1.17, 4, on='N'); win(N, -15.65, 41.9, 43.4, .6, on='N'); win(N, -23.24, 41.9, 43.2, .27, 1, on='N')
    N.box(k.dark if first else k.gl, -19.8, -17.8, 40.6, 43.38, -.1, .03); N.box(dress, -20.02, -17.58, 43.38, 43.74, -.1, .1)                                               # the porch, its flat lintel; glazed doors now, by the cloud
    for u in () if first else (-19.75, -18.8, -17.85): N.box(k.c('#5b4031'), u - .06, u + .06, 40.6, 43.38, -.1, .1)
    if not first: N.box(k.c('#5b4031'), -19.8, -17.8, 42.75, 42.85, -.1, .09)
    win(E, -116.2, 41.75, 43.25, .58, on='E'); [win(E, a, 41.75, 43.25, .68, on='E') for a in (-113.8, -109.2)]
    win(F.wall(26.2, 0, 'E'), -103.3, 41.3, 43.25, .95, 3, on='bay'); win(W, 109.05, 45.3, 46.5, .8, 3, on='W'); win(W, 109.05, 41.6, 43.1, 1.0, 3, on='W'); win(F.wall(13.35, 0, 'W'), 103.4, 41.7, 43.1, .75, on='NW'); win(S, 18.9, 45.4, 46.45, .7, on='S')
    N.box(k.dark, -18.7, -18.52, 47.3, 47.95, -.05, .035); N.box(dress, -13.62, -13.2, 43.72, 43.95, -.3, .1); F.block(dress, (13.2, 13.58, -105.3, -104.88), 44.7, 45.85)          # the slit under the apex, the eave's corbel, the west gable's kneeler
    # ---- the walls' stones
    K = lambda z: (48.22 - z) / .758
    N.box(black, -22.68, -22.59, G, 44.9, 0, .13)
    rubble(N, tones, Polygon([(-26.2, 39.9), (-13.35, 39.9), (-13.35, 43.99), (-13.33, 43.99), (-18.9, 48.22), (-24.45, 43.99), (-24.45, 43.88), (-26.2, 43.88)]), holes['N'] + [(-19.84, -17.76, 40.58, 43.4), (-20.02, -17.58, 43.38, 43.74), (-22.47, -21.48, 44.95, 49), (-18.72, -18.5, 47.28, 47.97)], (0, 0))
    rubble(N, tones, rect(-26.2, 44.0, -24.15, 44.5), (), (0, None))
    rubble(S, tones, Polygon([(18.9 - K(44.2), 44.2), (18.9 + K(44.2), 44.2), (18.9, 48.22)]), holes['S'])
    rubble(E, tones, rect(-116.74, 39.9, -106.1, 43.86), holes['E'] + [(-112.6, -112.4, 39, 44)])
    rubble(F.wall(26.2, 0, 'E'), tones, rect(-105.0, 39.9, -101.85, 43.88), holes['bay'], (None, 1)); rubble(F.wall(26.2, 0, 'E'), tones, rect(-105.0, 44.0, -101.85, 44.5), (), (None, 1))
    for p, q, c in (((24.5, -106.1), (25.4, -106.1), (None, None)), ((25.4, -106.1), (26.2, -105.0), (None, None))):
        V, n = between(F, p, q); rubble(V, tones, rect(0, 39.9, n, 43.9), (), c); rubble(V, tones, rect(0, 44.0, n, 44.5), (), c)
    rubble(W, tones, Polygon([(101.85, 39.9), (113.98, 39.9), (113.98, 43.86), (111.4, 43.86), (111.4, 45.95), (109.05, 47.8), (107.5, 46.8), (106.3, 46.12), (105.0, 45.72), (105.0, 43.86), (101.85, 43.86)]), holes['W'] + holes['NW'], (1, None))
    rubble(F.wall(0, -111.4, 'S'), tones, Polygon([(13.35, 44.25), (13.35, 45.9), (15.45, 45.9)]))
    rubble(F.wall(0, -105.0, 'N'), tones, Polygon([(-13.58, 44.45), (-13.58, 45.78), (-15.35, 45.78)]))
    for p, q, c, z, h in (((28.8, -117.0), (29.0, -113.0), (None, 1), 43.4, ()), ((36.05, -117.3), (36.2, -111.48), (None, 1), 43.4, ()), ((32.4, -113.08), (29.0, -113.0), (None, 0), 43.4, ()), ((36.2, -111.48), (32.4, -111.38), (0, 0), 43.35, ((.55, 3.35, 40, 43.22),)), ((32.4, -111.38), (32.4, -113.08), (1, None), 43.4, ())):
        p, q = (q, p) if p[0] < 30 and q[1] > p[1] else (p, q); V, n = between(F, p, q); rubble(V, tones, rect(0, 39.9, n, z), h, c if p[1] < q[1] or p[0] > q[0] + 1 else c[::-1])
    T = F.wall(0, -116.95, 'S'); T.box(dress, 19.38, 20.52, 39.5, 42.12, -.05, .05); T.box(k.c('#4a3a30'), 19.5, 20.4, 39.5, 42.0, 0, .1)
    # ---- the garden wall on Tin Alley and the garage, which stands 0.1 m outside the council's plain block of it (structure 815046) and so covers it
    F.plan(street, [(24.3, -117.3), (29.0, -117.42), (29.0, -117.07), (24.3, -116.95)], G, 44.05); F.plan(street, [(36.0, -117.62), (39.0, -117.68), (39.0, -117.33), (36.0, -117.27)], G, 42.55)
    g = Polygon([(28.8, -117.45), (36.05, -117.72), (36.2, -111.48), (32.4, -111.38), (32.4, -113.08), (29.0, -113.0)]); F.extrude(stone, g, G, 43.5); F.extrude(street, Polygon([(28.78, -117.47), (36.07, -117.74), (36.07, -117.4), (28.78, -117.13)]), G, 44.2)
    for b0, b1, a1 in ((28.75, 32.45, -112.9), (32.38, 36.3, -111.2)):
        V = F.wall(b1, 0, 'E'); z = lambda a: 44.40 - .145 * (a + 117.55); V.relief(stone, Polygon([(-117.3, 43.4), (a1 - .2, 43.4), (a1 - .2, z(a1 - .2) - .08), (-117.3, z(-117.3) - .08)]), -.12, -(b1 - b0) + .12)
    V = F.wall(36.3, 0, 'E'); z = lambda a: 44.40 - .145 * (a + 117.55)                                                           # the garage's roof, one plane
    for p, q, n in ((-117.6, -112.9, 7.55), (-112.9, -111.2, 3.92)): V.relief(slate if first else pale, Polygon([(p, z(p) - .1), (q, z(q) - .1), (q, z(q)), (p, z(p))]), 0, -n)
    D = F.wall(0, -111.42, 'N'); D.box(k.c('#4b4742'), -35.5, -33.1, 40.3, 43.0, -.05, .1); D.box(dress, -35.7, -32.9, 43.0, 43.2, -.05, .14)
