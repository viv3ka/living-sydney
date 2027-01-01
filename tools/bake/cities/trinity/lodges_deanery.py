"""The Deanery (lodges.py), in the college's frame: b east, a north, m AHD.

Seen in two photographs only, at the right edge of Peter Clarke's pictures of the Gateway Building from the lawn (2016; archello.com, educationsnapshots.com), about 100 pixels of it:
its east side and the roof. They show coursed, rough-faced buff sandstone, pale dressed windows with stone mullions, an old slate roof, the east gable and the flat-roofed bay.
Their camera, solved from seven surveyed points, puts the windows there to about 0.4 m. The rest is the 2018 point cloud, read in slices 1.5 m thick (planes good to about 0.15 m).
  walls     b 13.35 to 24.50, a -114.25 to -101.85, eaves 44.2; on to Tin Alley at a -117.0
  roof      one ridge, north to south, at b 18.90 and 48.45 m, its slopes 37 degrees, with an upright gable at each end: not hipped
  west      a broad cross gable, ridge a -109.05 at 48.05, its south eave at 46.1, its north slope flattening in a sweep to 46.0 at a -105
  east      a smaller slate-hung gable set back to b 23.25, ridge a -108.45 at 47.95, eaves 46.7 at a -110.2 and -106.7, its dark pediment standing out over three white lights (a -109.45 to -107.42, 45.4 to 46.65);
            a flat-roofed bay, b 24.5 to 26.2, a -106.1 to -101.95, its south-east corner canted, with a parapet and pale coping at 44.65 and a mullioned window
  south     two hipped wings to the street (b 13.35 to 17.5 and 20.5 to 24.5; eaves 44.15, ridges 45.2) with a lower lean-to between (44.35 falling to 42.9)
  chimneys  b 15.8 to 16.55, a -105.2 to -104.25, top 48.9; b 16.35 to 17.25, a -111.2 to -110.3, top 48.95; a slim one on the north gable, b 22.0 to 22.5, top 48.1
  wall      pale blockwork along Tin Alley from the house to b 36.5 at 44.1, then 42.5 to b 39 (seen at its east end in Kane Constructions' night picture of the Gateway)
Openings: (photo) as above; (cloud) where the cloud has a gap with grey or white points in the buff; (guess) neither. Sizes are guesses except on the photographed side.
  north     ground b 16.1, 19.2, 23.3, gable 18.9 (cloud)
  east      a -116.2, two lights, head 43.25 (photo); -113.8 and -109.2 (cloud; a wattle hides them in the photographs); the bay's (photo); downpipe -112.5 (photo)
  west      ground a -103.4 (cloud); under the gable, above and below (guess: a tree hides it)
  south     a door to the street at b 19.95 (cloud); the street walls otherwise unbroken; gable 18.9 (guess)
"""
from shapely.geometry import Polygon
from cities.trinity.lodges_parts import pane, skin, beam


def deanery(k):
    F = k.F; stone, dress, street, slate, cap = k.c('#b09a70'), k.c('#ddd3bb'), k.c('#dad7ca'), k.c('#857d78'), k.c('#a39c92'); hung, white, black, lead = k.c('#55545a'), k.c('#e6e6e2'), k.c('#333338'), k.c('#c9ccca'); G = 38.6; S, E = F.wall(0, -114.25, 'S'), F.wall(24.5, 0, 'E')
    def roof(W, line, d0, d1, t=.16): W.relief(slate, skin(line, t), d1, d0)
    # ---- the house: a gabled body and its roof, black gutters at the eaves
    S.relief(stone, Polygon([(13.35, G), (24.5, G), (24.5, 44.1), (18.9, 48.3), (13.35, 44.1)]), 0, -12.4); roof(S, [(13.05, 44.0), (18.9, 48.45), (24.8, 44.0)], -12.52, .12); beam(cap, k.P(18.9, -114.37, 48.43), k.P(18.9, -101.73, 48.43), .14, .08)
    F.block(black, (24.72, 24.86, -117.15, -106.2), 43.86, 43.98); F.block(black, (12.98, 13.12, -117.15, -111.75), 43.86, 43.98); F.block(black, (12.98, 13.12, -104.75, -101.8), 43.86, 43.98); E.box(black, -112.56, -112.45, G, 43.9, 0, .12)
    # ---- the cross gables
    W = F.wall(13.25, 0, 'W'); w = lambda q: [(-a, z) for a, z in q]
    W.relief(stone, Polygon(w([(-111.4, G), (-111.4, 46.0), (-109.05, 47.9), (-107.5, 46.9), (-106.3, 46.2), (-105.0, 45.8), (-105.0, G)])), 0, -5.6)
    roof(W, w([(-111.7, 45.92), (-109.05, 48.05), (-107.5, 47.05), (-106.3, 46.36), (-104.8, 45.98)]), -5.6, .15); beam(cap, k.P(13.1, -109.05, 48.03), k.P(18.6, -109.05, 48.03), .12, .07)
    R = F.wall(23.1, 0, 'E'); R.relief(hung, Polygon([(-109.95, 44.4), (-106.95, 44.4), (-106.95, 46.72), (-108.45, 47.72), (-109.95, 46.72)]), 0, -4.2); roof(R, [(-110.22, 46.70), (-108.45, 47.95), (-106.68, 46.70)], -4.2, .36, .13); beam(cap, k.P(23.4, -108.45, 47.93), k.P(19.3, -108.45, 47.93), .12, .07)
    R.relief(hung, Polygon([(-109.95, 46.72), (-106.95, 46.72), (-108.45, 47.76)]), .24, -.05); R.box(black, -110.0, -106.9, 46.66, 46.74, -.05, .26)
    for e in (-1, 1): R.relief(white, Polygon([(-108.45 + e * 1.79, 46.55), (-108.45, 47.79), (-108.45, 47.92), (-108.45 + e * 1.79, 46.68)][::e]), .38, .3)            # the bargeboards
    pane(R, k.gl, white, -109.45, -107.42, 45.42, 46.66, d=.04, posts=(-108.77, -108.10), f=.1)
    # ---- the flat-roofed bay, and the wings and lean-to on Tin Alley
    bay = Polygon([(24.3, -106.1), (25.4, -106.1), (26.2, -105.0), (26.2, -101.95), (24.3, -101.95)]); F.extrude(stone, bay, G, 44.5); F.extrude(cap, bay.buffer(.07, join_style='mitre'), 44.5, 44.66); F.extrude(lead, bay.buffer(-.3, join_style='mitre'), 44.6, 44.69); F.extrude(black, bay.buffer(.06, join_style='mitre'), 43.9, 44.0)
    for b0, b1, r, m in ((13.35, 17.5, 15.25, 0), (20.5, 24.5, 22.6, 1)):
        F.block(stone if m else street, (b0, b1, -116.9, -114.0), G, 44.1); F.block(street, (b0 - .02, b1 + .02, -117.02, -116.75), G, 44.08); F.frustum(slate, (b0 - .28, b1 + (.3 if m else .18), -117.2, -114.2), (r - .05, r + .05, -115.1, -114.2), 44.0, 45.2)
    F.block(street, (17.3, 20.7, -116.95, -114.0), G, 42.85); F.wall(20.6, 0, 'E').relief(slate, Polygon([(-117.15, 42.88), (-117.15, 42.74), (-114.2, 44.2), (-114.2, 44.35)]), 0, -3.2)
    # ---- chimneys
    for q, z0, z1, pots in (((15.8, 16.55, -105.2, -104.25), 45.0, 48.5, 2), ((16.35, 17.25, -111.2, -110.3), 45.0, 48.55, 2), ((22.0, 22.5, -102.15, -101.7), G, 47.75, 1)):
        F.block(stone, q, z0, z1); F.block(dress, q, z1 - .32, z1 - .22, .05); F.block(dress, q, z1, z1 + .14, .07)
        for i in range(pots): b, a = (q[0] + q[1]) / 2, q[2] + (q[3] - q[2]) * (i + .5) / pots; k.turned(k.c('#b0765a'), b, a, [(.12, z1 + .1), (.1, z1 + .3), (.13, z1 + .33), (.12, z1 + .4)], 6)
    # ---- openings: leaded lights between stone mullions, in a dressed surround with a sill
    def win(V, u, w0, w1, hw, n=2, sill=True):
        x = [u - hw + 2 * hw * i / n for i in range(n + 1)]; V.box(k.gl, u - hw, u + hw, w0, w1, -.1, .03); V.box(dress, u - hw - .16, u + hw + .16, w1, w1 + .18, -.1, .1)
        for i, v in enumerate(x): h = .09 if 0 < i < n else .1; o = 0 if 0 < i < n else (-.08 if i == 0 else .08); V.box(dress, v + o - h, v + o + h, w0, w1, -.1, .09)
        if sill: V.box(dress, u - hw - .22, u + hw + .22, w0 - .14, w0, -.1, .16)
    N = F.wall(0, -101.85, 'N'); [win(N, -b, *q) for b, *q in ((16.1, 41.75, 43.15, .95, 3), (19.2, 41.15, 43.15, .9, 2, False), (23.3, 41.75, 43.0, .5, 1), (18.9, 45.2, 46.4, .85, 3))]
    win(E, -116.2, 41.75, 43.25, .58); [win(E, a, 41.75, 43.25, .68) for a in (-113.8, -109.2)]
    win(F.wall(26.2, 0, 'E'), -103.3, 41.3, 43.25, .95, 3); win(W, 109.05, 45.3, 46.5, .8, 3); win(W, 109.05, 41.6, 43.1, 1.0, 3); win(F.wall(13.35, 0, 'W'), 103.4, 41.7, 43.1, .75); win(S, 18.9, 45.4, 46.45, .7)
    T = F.wall(0, -116.95, 'S'); T.box(dress, 19.38, 20.52, 39.5, 42.12, -.05, .05); T.box(k.c('#4a3a30'), 19.5, 20.4, 39.5, 42.0, 0, .1)
    F.plan(street, [(24.3, -117.3), (36.5, -117.62), (36.5, -117.27), (24.3, -116.95)], G, 44.1); F.plan(street, [(36.5, -117.6), (39.0, -117.68), (39.0, -117.33), (36.5, -117.25)], G, 42.5)
